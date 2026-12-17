"""Shared Magnific API client and abstract base class for Magnific tools.

Encapsulates authentication resolution (`MAGNIFIC_API_KEY` with runtime fallback
to `FREEPIK_API_KEY`), base URL validation, checked-in OpenAPI schema validation,
isolated authenticated vs. unauthenticated HTTP transports, bounded monotonic
polling, and atomic checkpoint/resume orchestration.
"""

from __future__ import annotations

import json
import math
import mimetypes
import os
import re
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote, urljoin, urlparse

import requests
from jsonschema import Draft202012Validator
from requests.exceptions import RequestException

from tools.base_tool import (
    BaseTool,
    DependencyError,
    ExecutionMode,
    ResumeSupport,
    RetryPolicy,
    ToolResult,
    ToolRuntime,
    ToolStability,
    ToolStatus,
    ToolTier,
)
from tools.provider_jobs import save_job
from tools.provider_pricing import PriceQuoteRequired

DEFAULT_BASE_URL = "https://api.magnific.com"
PRIMARY_API_KEY_ENV = "MAGNIFIC_API_KEY"
FALLBACK_API_KEY_ENV = "FREEPIK_API_KEY"
BASE_URL_ENV = "MAGNIFIC_API_BASE_URL"
API_KEY_HEADER = "x-magnific-api-key"

CONTRACT_PATH = (
    Path(__file__).resolve().parent / "provider_contracts" / "magnific_upscaler.json"
)

PENDING_STATUSES = frozenset({"CREATED", "IN_PROGRESS", "PROCESSING"})
SUCCESS_STATUSES = frozenset({"COMPLETED"})
FAILURE_STATUSES = frozenset({"FAILED", "CANCELLED", "CANCELED", "ERROR"})

DEFAULT_POLL_TIMEOUT = 300.0
DEFAULT_POLL_INTERVAL = 1.0
MAX_POLL_INTERVAL = 5.0
MAX_CONSECUTIVE_POLL_ERRORS = 5
SUBMIT_TIMEOUT = 60.0
POLL_REQUEST_TIMEOUT = 30.0
DOWNLOAD_TIMEOUT = 120.0
MAX_DOWNLOAD_REDIRECTS = 5
UPLOAD_TIMEOUT = 300.0
MAX_UPLOAD_REDIRECTS = 5
MAX_UPLOAD_FILE_SIZE_BYTES = 1024**3  # 1 GiB (1,073,741,824 bytes)
UPLOAD_STREAM_THRESHOLD_BYTES = 16 * 1024 * 1024

VIDEO_UPLOAD_MIME_TYPES = frozenset({"video/mp4", "video/webm", "video/quicktime"})
ALL_UPLOAD_MIME_TYPES = frozenset(
    {
        "image/png",
        "image/jpeg",
        "image/webp",
        "video/mp4",
        "video/webm",
        "video/quicktime",
        "audio/mpeg",
        "audio/wav",
        "audio/mp4",
        "audio/webm",
        "audio/ogg",
    }
)
_UPLOAD_EXT_TO_MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".mp4": "video/mp4",
    ".webm": "video/webm",
    ".mov": "video/quicktime",
    ".qt": "video/quicktime",
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".m4a": "audio/mp4",
    ".ogg": "audio/ogg",
}

COMMON_TOOL_INPUT_KEYS = frozenset(
    {
        "input_path",
        "input_url",
        "output_path",
        "mode",
        "provider_params",
        "job_path",
        "resume_job",
        "poll_timeout",
        "poll_interval",
        "dry_run",
    }
)

INSTALL_INSTRUCTIONS = (
    "Set MAGNIFIC_API_KEY to your Magnific API key (FREEPIK_API_KEY is also accepted "
    "as a runtime fallback).\n"
    "  1. Create an API key at https://docs.magnific.com/authentication\n"
    "  2. Provision API credits (web 'Unlimited' plans do not cover API calls).\n"
    "  Optional: MAGNIFIC_API_BASE_URL overrides https://api.magnific.com."
)


class MagnificError(RuntimeError):
    """Base error for Magnific client failures."""


class MagnificAPIError(MagnificError):
    """HTTP or API-level error returned by the Magnific API."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        request_id: str | None = None,
        invalid_params: Any = None,
        retryable: bool = False,
        ambiguous_submit: bool = False,
        retry_after: float | None = None,
    ):
        super().__init__(message)
        self.status_code = status_code
        self.request_id = request_id
        self.invalid_params = invalid_params
        self.retryable = retryable
        self.ambiguous_submit = ambiguous_submit
        self.retry_after = retry_after


class MagnificTaskFailedError(MagnificError):
    """Raised when a Magnific async task reaches a terminal failure state."""

    def __init__(self, message: str, *, task_id: str, status: str, payload: dict[str, Any]):
        super().__init__(message)
        self.task_id = task_id
        self.status = status
        self.payload = payload


class MagnificPollTimeoutError(TimeoutError):
    """Raised when polling exceeds the caller's monotonic deadline."""

    def __init__(self, message: str, *, task_id: str, last_status: str):
        super().__init__(message)
        self.task_id = task_id
        self.last_status = last_status


class MagnificDownloadError(MagnificError):
    """Raised when downloading a completed Magnific output fails."""

    def __init__(self, message: str, *, url: str):
        super().__init__(message)
        self.url = url


@dataclass(frozen=True)
class PreparedSubmission:
    """Validated submission plan resolved before any paid HTTP call."""

    mode: str
    route_key: str
    submit_url: str
    status_url_template: str
    payload: dict[str, Any]
    requires_upload: bool = False
    output_format: str | None = None
    local_input_path: Path | None = None


@dataclass(frozen=True)
class DownloadedOutputs:
    """Result of downloading one or more completed Magnific artifacts."""

    primary_output_path: str
    output_paths: list[str]
    generated_urls: list[str]
    primary_url: str
    format: str


@dataclass(frozen=True)
class UploadedAsset:
    """Result of uploading a local media file via Magnific's Upload Files API."""

    file_id: str
    asset_url: str
    content_type: str
    expires_in: int
    asset_url_expires_in: int


def get_api_key() -> str | None:
    """Return MAGNIFIC_API_KEY, falling back silently to FREEPIK_API_KEY."""
    for env_name in (PRIMARY_API_KEY_ENV, FALLBACK_API_KEY_ENV):
        value = os.environ.get(env_name, "").strip()
        if value:
            return value
    return None


def require_api_key() -> str:
    """Return the configured Magnific API key or raise a setup error."""
    key = get_api_key()
    if not key:
        raise ValueError(
            f"{PRIMARY_API_KEY_ENV} is not set (and {FALLBACK_API_KEY_ENV} fallback is unset). "
            f"{INSTALL_INSTRUCTIONS}"
        )
    return key


def sanitize_filename_component(value: Any, *, fallback: str = "unknown") -> str:
    """Sanitize a filename segment so untrusted IDs/modes cannot traverse directories."""
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", str(value or "")).strip("_")
    if not cleaned or cleaned in {".", ".."}:
        return fallback
    return cleaned


def validate_https_url(url: Any, *, field_name: str = "input_url") -> str:
    """Validate that a value is a non-empty HTTPS URL with a host and no whitespace."""
    if not isinstance(url, str) or not url.strip():
        raise ValueError(f"{field_name} must be a non-empty https:// URL")
    cleaned = url.strip()
    if any(ch.isspace() for ch in cleaned):
        raise ValueError(f"{field_name} must be a valid https:// URL without whitespace, got {cleaned!r}")
    parsed = urlparse(cleaned)
    if parsed.scheme != "https" or not parsed.netloc or not parsed.hostname:
        raise ValueError(f"{field_name} must be a valid https:// URL, got {cleaned!r}")
    return cleaned


def get_base_url() -> str:
    """Return the validated HTTPS Magnific API base URL with trailing slashes stripped."""
    raw = os.environ.get(BASE_URL_ENV, "").strip()
    if not raw:
        return DEFAULT_BASE_URL
    validated = validate_https_url(raw, field_name=BASE_URL_ENV)
    return validated.rstrip("/")


def load_contracts() -> dict[str, Any]:
    """Load the pinned Magnific OpenAPI contract definitions from disk."""
    return json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))


def get_route_contract(route_key: str) -> dict[str, Any]:
    """Return the checked-in contract definition for a Magnific route key."""
    contracts = load_contracts()
    if route_key not in contracts or route_key == "_about":
        raise ValueError(f"Unknown Magnific route contract: {route_key!r}")
    return contracts[route_key]


RESERVED_MEDIA_INPUT_KEYS = frozenset({"image", "video"})


def validate_route_payload(route_key: str, payload: dict[str, Any]) -> None:
    """Validate an outgoing Magnific payload locally using Draft 2020-12 JSON Schema."""
    if "webhook_url" in payload:
        validate_https_url(payload["webhook_url"], field_name="webhook_url")
    contract = get_route_contract(route_key)
    validator = Draft202012Validator(contract["input_schema"])
    errors = sorted(validator.iter_errors(payload), key=lambda err: list(err.path))
    if errors:
        err = errors[0]
        location = ".".join(str(part) for part in err.path)
        prefix = f"field '{location}': " if location else ""
        raise ValueError(
            f"Magnific payload validation failed for {route_key}: {prefix}{err.message}"
        )


def merge_provider_params(
    payload: dict[str, Any], provider_params: Any
) -> dict[str, Any]:
    """Merge optional provider_params into payload after type-checking."""
    if provider_params is None:
        return payload
    if not isinstance(provider_params, dict):
        raise ValueError("provider_params must be an object/dict")
    forbidden = sorted(RESERVED_MEDIA_INPUT_KEYS.intersection(provider_params.keys()))
    if forbidden:
        fields = ", ".join(forbidden)
        raise ValueError(
            f"provider_params cannot override media input field(s): {fields}; "
            "use input_path or input_url instead"
        )
    merged = dict(payload)
    merged.update(provider_params)
    return merged


def resolve_input_source(inputs: dict[str, Any]) -> tuple[Path | None, str | None]:
    """Enforce mutual exclusivity of input_path and input_url."""
    raw_path = inputs.get("input_path")
    raw_url = inputs.get("input_url")
    has_path = raw_path is not None and str(raw_path).strip() != ""
    has_url = raw_url is not None and str(raw_url).strip() != ""

    if has_path and has_url:
        raise ValueError("Provide either input_path or input_url, not both")
    if not has_path and not has_url:
        raise ValueError("Either input_path or input_url is required")

    if has_path:
        path = Path(str(raw_path))
        if not path.exists() or not path.is_file():
            raise ValueError(f"Input file not found: {path}")
        if path.stat().st_size == 0:
            raise ValueError(f"Input file is empty: {path}")
        return path, None

    return None, validate_https_url(raw_url, field_name="input_url")


def detect_upload_mime_type(path: Path) -> str | None:
    """Resolve the upload Content-Type for a local media file."""
    suffix = path.suffix.lower()
    if suffix in _UPLOAD_EXT_TO_MIME:
        return _UPLOAD_EXT_TO_MIME[suffix]
    guessed = mimetypes.guess_type(str(path))[0]
    return guessed.lower() if guessed else None


def validate_upload_file(
    path: Path,
    *,
    allowed_content_types: frozenset[str] = ALL_UPLOAD_MIME_TYPES,
) -> tuple[str, int]:
    """Validate local file existence, size <= 1 GiB, and allowed upload MIME type."""
    if not path.exists() or not path.is_file():
        raise ValueError(f"Input file not found: {path}")
    size = path.stat().st_size
    if size == 0:
        raise ValueError(f"Input file is empty: {path}")
    if size > MAX_UPLOAD_FILE_SIZE_BYTES:
        raise ValueError(
            f"Input file exceeds Magnific 1 GiB upload limit "
            f"({size} bytes > {MAX_UPLOAD_FILE_SIZE_BYTES} bytes): {path}"
        )
    content_type = detect_upload_mime_type(path)
    if not content_type or content_type not in allowed_content_types:
        supported = ", ".join(sorted(allowed_content_types))
        raise ValueError(
            f"Unsupported upload MIME type {content_type or path.suffix or 'unknown'!r} "
            f"for {path.name}; supported types: {supported}"
        )
    return content_type, size


def load_job(resume_job: Any) -> dict[str, Any]:
    """Load a Magnific checkpoint from either an in-memory dict or a JSON file path."""
    if isinstance(resume_job, dict):
        return dict(resume_job)
    if isinstance(resume_job, (str, Path)):
        path = Path(resume_job)
        if not path.exists() or not path.is_file():
            raise ValueError(f"Checkpoint file not found: {path}")
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            raise ValueError(f"Could not parse checkpoint file {path}: {exc}") from exc
        if not isinstance(loaded, dict):
            raise ValueError(f"Checkpoint file {path} must contain a JSON object")
        return loaded
    raise ValueError("resume_job must be a checkpoint dict or a path to a JSON file")


def _header_ci(headers: dict[str, Any] | None, name: str) -> str | None:
    if not headers:
        return None
    target = name.lower()
    for key, value in headers.items():
        if str(key).lower() == target and value is not None:
            return str(value)
    return None


def _format_invalid_params(invalid_params: Any) -> str:
    if not invalid_params:
        return ""
    if isinstance(invalid_params, list):
        parts: list[str] = []
        for item in invalid_params:
            if isinstance(item, dict):
                field = item.get("field") or item.get("name") or "param"
                reason = item.get("reason") or "invalid"
                parts.append(f"{field}: {reason}")
            else:
                parts.append(str(item))
        return "; ".join(parts)
    if isinstance(invalid_params, dict):
        return "; ".join(
            f"{k}: {v}" if v is not None else str(k) for k, v in invalid_params.items()
        )
    return str(invalid_params)


def _parse_retry_after(value: str | None) -> float | None:
    if not value:
        return None
    try:
        seconds = float(value.strip())
    except ValueError:
        return None
    if not math.isfinite(seconds) or seconds < 0:
        return None
    return seconds


def _parse_positive_float(
    inputs: dict[str, Any], field_name: str, default: float
) -> float:
    if field_name not in inputs:
        return default
    raw = inputs[field_name]
    if raw is None or isinstance(raw, bool):
        raise ValueError(f"{field_name} must be a positive finite number, got {raw!r}")
    try:
        value = float(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"{field_name} must be a positive finite number, got {raw!r}"
        ) from exc
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{field_name} must be a positive finite number, got {raw!r}")
    return value


def _close_response(response: Any) -> None:
    close_fn = getattr(response, "close", None)
    if callable(close_fn):
        try:
            close_fn()
        except Exception:
            pass


def format_api_error(response: Any, *, context: str = "Magnific API request") -> MagnificAPIError:
    """Convert a non-2xx Magnific HTTP response into a structured MagnificAPIError."""
    status_code = int(getattr(response, "status_code", 0) or 0)
    headers = getattr(response, "headers", None) or {}
    body: Any = None
    try:
        body = response.json()
    except Exception:
        body = None

    request_id = None
    message = None
    invalid_params = None
    if isinstance(body, dict):
        request_id = body.get("request_id")
        message = body.get("message") or body.get("detail") or body.get("error")
        invalid_params = body.get("invalid_params")

    if not request_id:
        request_id = _header_ci(headers, "X-Request-Id")

    if not message:
        raw_text = str(getattr(response, "text", "") or "").strip()
        message = raw_text[:300] if raw_text else str(getattr(response, "reason", "HTTP error"))

    details = [str(message)]
    formatted_invalid = _format_invalid_params(invalid_params)
    if formatted_invalid:
        details.append(f"invalid_params: {formatted_invalid}")
    if request_id:
        details.append(f"request_id={request_id}")

    retryable = status_code in {429, 500, 502, 503, 504}
    retry_after = _parse_retry_after(_header_ci(headers, "Retry-After")) if retryable else None
    full_message = f"{context} failed (HTTP {status_code}): {' | '.join(details)}"
    return MagnificAPIError(
        full_message,
        status_code=status_code,
        request_id=request_id,
        invalid_params=invalid_params,
        retryable=retryable,
        retry_after=retry_after,
    )


def parse_task_response(body: Any) -> dict[str, Any]:
    """Parse Magnific's standard {'data': {...}} task envelope (tolerating flat responses)."""
    if not isinstance(body, dict):
        raise MagnificError(f"Magnific API returned an unexpected payload: {str(body)[:200]}")
    inner = body.get("data") if isinstance(body.get("data"), dict) else body
    task_id = inner.get("task_id")
    if not task_id or not isinstance(task_id, str):
        raise MagnificError(f"Magnific response missing task_id: {str(body)[:200]}")
    status = str(inner.get("status") or "CREATED").strip().upper()
    raw_generated = inner.get("generated")
    generated = [str(u) for u in raw_generated if u] if isinstance(raw_generated, list) else []
    return {
        "task_id": task_id,
        "status": status,
        "generated": generated,
        "raw": inner,
    }


def parse_upload_response(body: Any) -> dict[str, Any]:
    """Parse Magnific's Upload Files API response (top-level 'files' array, no 'data' wrapper)."""
    if not isinstance(body, dict):
        raise MagnificError(
            f"Magnific upload response returned an unexpected payload: {str(body)[:200]}"
        )
    files = body.get("files")
    if not isinstance(files, list) or not files or not isinstance(files[0], dict):
        raise MagnificError(
            "Magnific upload response must include a non-empty top-level 'files' array"
        )
    item = files[0]

    file_id = item.get("file_id")
    if not isinstance(file_id, str) or not file_id.strip():
        raise MagnificError("Magnific upload response missing required 'file_id'")

    upload_url = validate_https_url(item.get("upload_url"), field_name="upload_url")
    asset_url = validate_https_url(item.get("asset_url"), field_name="asset_url")

    raw_headers = item.get("headers")
    if not isinstance(raw_headers, dict):
        raise MagnificError("Magnific upload response missing required signed 'headers' object")
    signed_headers = {
        str(k): str(v)
        for k, v in raw_headers.items()
        if v is not None and str(k).lower() != API_KEY_HEADER
    }

    expires_in = item.get("expires_in")
    if isinstance(expires_in, bool) or not isinstance(expires_in, int):
        raise MagnificError("Magnific upload response missing integer 'expires_in'")

    asset_url_expires_in = item.get("asset_url_expires_in")
    if isinstance(asset_url_expires_in, bool) or not isinstance(asset_url_expires_in, int):
        raise MagnificError("Magnific upload response missing integer 'asset_url_expires_in'")

    return {
        "file_id": file_id.strip(),
        "upload_url": upload_url,
        "headers": signed_headers,
        "expires_in": expires_in,
        "asset_url": asset_url,
        "asset_url_expires_in": asset_url_expires_in,
    }


def _normalize_content_type(header_value: str | None, url: str, output_path: Path) -> str:
    if header_value:
        mime = header_value.split(";", 1)[0].strip().lower()
        if mime:
            return mime
    guessed = mimetypes.guess_type(urlparse(url).path)[0]
    if guessed:
        return guessed.lower()
    guessed_out = mimetypes.guess_type(str(output_path))[0]
    return (guessed_out or "application/octet-stream").lower()


def _utc_now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


class MagnificClient:
    """Reusable HTTP client for Magnific authenticated API calls and unauthenticated I/O."""

    def __init__(self, api_key: str | None = None, base_url: str | None = None):
        self.api_key = api_key if api_key is not None else get_api_key()
        self.base_url = (
            validate_https_url(base_url, field_name="base_url").rstrip("/")
            if base_url is not None
            else get_base_url()
        )

    def _auth_headers(self, *, json_body: bool = False) -> dict[str, str]:
        key = self.api_key or require_api_key()
        headers = {API_KEY_HEADER: key}
        if json_body:
            headers["Content-Type"] = "application/json"
        return headers

    def upload_file(
        self,
        path: Path,
        *,
        allowed_content_types: frozenset[str] = ALL_UPLOAD_MIME_TYPES,
        timeout: float = UPLOAD_TIMEOUT,
    ) -> UploadedAsset:
        """Upload a local file via Magnific's native pre-signed Upload Files API.

        Step 1 requests a pre-signed URL via authenticated ``POST /v1/ai/uploads/request-url``.
        Step 2 executes an unauthenticated ``PUT`` with the exact returned signed headers
        and zero ``x-magnific-api-key`` header (including across HTTPS redirects).
        """
        content_type, size = validate_upload_file(
            path, allowed_content_types=allowed_content_types
        )
        contract = get_route_contract("uploads_request_url")
        request_payload = {"files": [{"content_type": content_type}]}
        validate_route_payload("uploads_request_url", request_payload)

        request_url = validate_https_url(
            f"{self.base_url}{contract['call']['path']}",
            field_name="upload_request_url",
        )
        try:
            init_response = requests.request(
                "POST",
                request_url,
                headers=self._auth_headers(json_body=True),
                json=request_payload,
                timeout=SUBMIT_TIMEOUT,
                allow_redirects=False,
            )
        except RequestException as exc:
            raise MagnificAPIError(
                f"Magnific upload URL request failed: {exc}",
                retryable=True,
                ambiguous_submit=False,
            ) from exc

        init_status = int(getattr(init_response, "status_code", 0) or 0)
        if not (200 <= init_status < 300):
            raise format_api_error(init_response, context="Magnific upload URL request")

        try:
            init_body = init_response.json()
        except Exception as exc:
            raise MagnificError(
                "Magnific upload URL request returned non-JSON body: "
                f"{str(getattr(init_response, 'text', ''))[:200]}"
            ) from exc

        upload_info = parse_upload_response(init_body)
        put_headers = dict(upload_info["headers"])
        current_url = upload_info["upload_url"]

        def _put_loop(body_obj: Any, *, rewindable: bool) -> Any:
            nonlocal current_url
            response = None
            for _ in range(MAX_UPLOAD_REDIRECTS + 1):
                if rewindable:
                    body_obj.seek(0)
                try:
                    response = requests.put(
                        current_url,
                        headers=put_headers,
                        data=body_obj,
                        timeout=timeout,
                        allow_redirects=False,
                    )
                except RequestException as exc:
                    raise MagnificAPIError(
                        f"Failed to upload file to Magnific pre-signed URL ({current_url}): {exc}",
                        retryable=True,
                        ambiguous_submit=False,
                    ) from exc

                status_code = int(getattr(response, "status_code", 0) or 0)
                if status_code in {307, 308}:
                    location = _header_ci(getattr(response, "headers", None), "Location")
                    if not location:
                        raise MagnificAPIError(
                            f"Upload redirect response (HTTP {status_code}) missing Location header",
                            status_code=status_code,
                            retryable=False,
                            ambiguous_submit=False,
                        )
                    next_url = urljoin(current_url, location)
                    current_url = validate_https_url(
                        next_url, field_name="upload_redirect_url"
                    )
                    continue
                if status_code in {301, 302, 303}:
                    raise MagnificAPIError(
                        f"Magnific pre-signed upload PUT received unsupported HTTP {status_code} redirect",
                        status_code=status_code,
                        retryable=False,
                        ambiguous_submit=False,
                    )
                return response

            raise MagnificAPIError(
                f"Too many redirects while uploading file to Magnific storage ({upload_info['upload_url']})",
                retryable=False,
                ambiguous_submit=False,
            )

        if size <= UPLOAD_STREAM_THRESHOLD_BYTES:
            put_response = _put_loop(path.read_bytes(), rewindable=False)
        else:
            with path.open("rb") as fh:
                put_response = _put_loop(fh, rewindable=True)

        put_status = int(getattr(put_response, "status_code", 0) or 0)
        if not (200 <= put_status < 300):
            raise format_api_error(put_response, context="Magnific file upload PUT")

        return UploadedAsset(
            file_id=upload_info["file_id"],
            asset_url=upload_info["asset_url"],
            content_type=content_type,
            expires_in=upload_info["expires_in"],
            asset_url_expires_in=upload_info["asset_url_expires_in"],
        )

    def submit_task(
        self, submit_url: str, payload: dict[str, Any], *, timeout: float = SUBMIT_TIMEOUT
    ) -> tuple[dict[str, Any], int | None]:
        """Submit a paid async task once (never retried automatically).

        Returns ``(parsed_task, frames_billed)``.
        """
        validate_https_url(submit_url, field_name="submit_url")
        try:
            response = requests.request(
                "POST",
                submit_url,
                headers=self._auth_headers(json_body=True),
                json=payload,
                timeout=timeout,
                allow_redirects=False,
            )
        except RequestException as exc:
            raise MagnificAPIError(
                f"Magnific submission request failed ({exc}). Do NOT automatically resubmit; "
                "check your Magnific dashboard to confirm whether the task was created before trying again.",
                retryable=False,
                ambiguous_submit=True,
            ) from exc

        status_code = int(getattr(response, "status_code", 0) or 0)
        if not (200 <= status_code < 300):
            err = format_api_error(response, context="Magnific submission")
            if status_code >= 500:
                raise MagnificAPIError(
                    f"{err}. Do NOT automatically resubmit; check your Magnific dashboard "
                    "to confirm whether the task was created before trying again.",
                    status_code=err.status_code,
                    request_id=err.request_id,
                    invalid_params=err.invalid_params,
                    retryable=False,
                    ambiguous_submit=True,
                )
            raise err

        try:
            body = response.json()
        except Exception as exc:
            raise MagnificError(
                f"Magnific submission returned non-JSON body: {str(getattr(response, 'text', ''))[:200]}"
            ) from exc

        parsed = parse_task_response(body)
        frames_billed = None
        raw_frames = _header_ci(getattr(response, "headers", None), "X-Frames-Billed")
        if raw_frames is not None:
            try:
                frames_billed = int(raw_frames.strip())
            except ValueError:
                frames_billed = None
        return parsed, frames_billed

    def get_task(self, status_url: str, *, timeout: float = POLL_REQUEST_TIMEOUT) -> dict[str, Any]:
        """Fetch current status for an existing Magnific task."""
        validate_https_url(status_url, field_name="status_url")
        try:
            response = requests.request(
                "GET",
                status_url,
                headers=self._auth_headers(json_body=False),
                timeout=timeout,
                allow_redirects=False,
            )
        except RequestException as exc:
            raise MagnificAPIError(
                f"Magnific status poll failed: {exc}",
                retryable=True,
            ) from exc
        status_code = int(getattr(response, "status_code", 0) or 0)
        if not (200 <= status_code < 300):
            raise format_api_error(response, context="Magnific status poll")
        try:
            body = response.json()
        except Exception as exc:
            raise MagnificError(
                f"Magnific poll returned non-JSON body: {str(getattr(response, 'text', ''))[:200]}"
            ) from exc
        return parse_task_response(body)

    def poll_task(
        self,
        status_url: str,
        *,
        task_id: str,
        poll_timeout: float = DEFAULT_POLL_TIMEOUT,
        poll_interval: float = DEFAULT_POLL_INTERVAL,
        initial_status: str = "CREATED",
    ) -> dict[str, Any]:
        """Poll a Magnific task until completion under a strict monotonic deadline."""
        if (
            not math.isfinite(poll_timeout)
            or not math.isfinite(poll_interval)
            or poll_timeout <= 0
            or poll_interval <= 0
        ):
            raise ValueError("poll_timeout and poll_interval must be positive finite numbers")

        deadline = time.monotonic() + float(poll_timeout)
        consecutive_errors = 0
        current_delay = float(poll_interval)
        max_delay = max(float(poll_interval), MAX_POLL_INTERVAL)
        last_status = initial_status

        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise MagnificPollTimeoutError(
                    f"Magnific task {task_id} still {last_status} after {poll_timeout}s; "
                    "resume with the returned resume_job instead of resubmitting.",
                    task_id=task_id,
                    last_status=last_status,
                )

            attempt_timeout = min(POLL_REQUEST_TIMEOUT, remaining)
            try:
                task = self.get_task(status_url, timeout=attempt_timeout)
            except MagnificAPIError as exc:
                if not exc.retryable:
                    raise
                consecutive_errors += 1
                if consecutive_errors >= MAX_CONSECUTIVE_POLL_ERRORS:
                    raise MagnificAPIError(
                        f"Magnific polling aborted after {consecutive_errors} consecutive "
                        f"errors: {exc}",
                        status_code=exc.status_code,
                        request_id=exc.request_id,
                        retryable=True,
                    ) from exc
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise MagnificPollTimeoutError(
                        f"Magnific task {task_id} exceeded poll_timeout ({poll_timeout}s) "
                        f"during transient polling errors (last status: {last_status}); "
                        "resume with resume_job instead of resubmitting.",
                        task_id=task_id,
                        last_status=last_status,
                    ) from exc
                wait_seconds = (
                    exc.retry_after if exc.retry_after is not None else current_delay
                )
                time.sleep(min(wait_seconds, remaining))
                if exc.retry_after is None:
                    current_delay = min(current_delay * 1.5, max_delay)
                continue

            consecutive_errors = 0
            status = task["status"]
            last_status = status

            if status in SUCCESS_STATUSES:
                return task
            if status in FAILURE_STATUSES:
                raise MagnificTaskFailedError(
                    f"Magnific task {task_id} ended with status {status}",
                    task_id=task_id,
                    status=status,
                    payload=task["raw"],
                )

            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise MagnificPollTimeoutError(
                    f"Magnific task {task_id} still {last_status} after {poll_timeout}s; "
                    "resume with the returned resume_job instead of resubmitting.",
                    task_id=task_id,
                    last_status=last_status,
                )
            time.sleep(min(current_delay, remaining))
            current_delay = min(current_delay * 1.5, max_delay)

    def download_file(
        self, url: str, output_path: Path, *, timeout: float = DOWNLOAD_TIMEOUT
    ) -> tuple[str, str]:
        """Download a CDN output atomically using a streaming unauthenticated transport.

        Explicitly handles HTTPS redirects so ``x-magnific-api-key`` is never sent
        to CDN hosts or across cross-host redirects.
        """
        current_url = validate_https_url(url, field_name="download_url")
        response = None
        for _ in range(MAX_DOWNLOAD_REDIRECTS + 1):
            try:
                response = requests.get(
                    current_url,
                    headers={},
                    timeout=timeout,
                    allow_redirects=False,
                    stream=True,
                )
            except RequestException as exc:
                raise MagnificDownloadError(
                    f"Failed to download Magnific output from {current_url}: {exc}",
                    url=current_url,
                ) from exc

            status_code = int(getattr(response, "status_code", 0) or 0)
            if status_code in {301, 302, 303, 307, 308}:
                location = _header_ci(getattr(response, "headers", None), "Location")
                _close_response(response)
                if not location:
                    raise MagnificDownloadError(
                        f"Redirect response (HTTP {status_code}) missing Location header",
                        url=current_url,
                    )
                next_url = urljoin(current_url, location)
                try:
                    current_url = validate_https_url(next_url, field_name="redirect_url")
                except ValueError as exc:
                    raise MagnificDownloadError(str(exc), url=next_url) from exc
                continue
            break
        else:
            raise MagnificDownloadError(
                f"Too many redirects while downloading Magnific output ({url})",
                url=url,
            )

        temp_path = output_path.with_name(output_path.name + ".part")
        try:
            status_code = int(getattr(response, "status_code", 0) or 0)
            if not (200 <= status_code < 300):
                raise MagnificDownloadError(
                    f"CDN download failed with HTTP {status_code} (output links expire after 30 minutes)",
                    url=current_url,
                )

            try:
                output_path.parent.mkdir(parents=True, exist_ok=True)
                bytes_written = 0
                iter_content = getattr(response, "iter_content", None)
                with temp_path.open("wb") as fh:
                    if callable(iter_content):
                        for chunk in iter_content(chunk_size=1024 * 1024):
                            if chunk:
                                fh.write(chunk)
                                bytes_written += len(chunk)
                    else:
                        content = getattr(response, "content", b"")
                        if content:
                            fh.write(content)
                            bytes_written = len(content)
            except (RequestException, OSError) as exc:
                raise MagnificDownloadError(
                    f"Failed while saving Magnific output to {output_path}: {exc}",
                    url=current_url,
                ) from exc

            if bytes_written == 0:
                raise MagnificDownloadError(
                    "Magnific CDN returned an empty response body",
                    url=current_url,
                )

            try:
                temp_path.replace(output_path)
            except OSError as exc:
                raise MagnificDownloadError(
                    f"Failed to finalize Magnific output at {output_path}: {exc}",
                    url=current_url,
                ) from exc

            content_type = _normalize_content_type(
                _header_ci(getattr(response, "headers", None), "Content-Type"),
                current_url,
                output_path,
            )
            return str(output_path), content_type
        except Exception:
            try:
                if temp_path.exists():
                    temp_path.unlink()
            except OSError:
                pass
            raise
        finally:
            _close_response(response)

    def download_outputs(
        self,
        urls: list[str],
        output_path: Path,
        *,
        output_format: str | None = None,
        timeout: float = DOWNLOAD_TIMEOUT,
    ) -> DownloadedOutputs:
        """Download one or more generated artifact URLs atomically."""
        if not urls:
            raise MagnificDownloadError(
                "Completed Magnific task returned no generated output URLs",
                url="",
            )

        primary_idx = self._select_primary_url_index(urls, output_format=output_format)
        primary_url = urls[primary_idx]
        primary_saved, primary_mime = self.download_file(
            primary_url, output_path, timeout=timeout
        )
        output_paths = [primary_saved]

        extra_idx = 0
        for idx, url in enumerate(urls):
            if idx == primary_idx:
                continue
            extra_idx += 1
            url_suffix = Path(urlparse(url).path).suffix.lower() or output_path.suffix or ".bin"
            companion = output_path.with_name(f"{output_path.stem}_alt{extra_idx}{url_suffix}")
            saved_extra, _ = self.download_file(url, companion, timeout=timeout)
            output_paths.append(saved_extra)

        return DownloadedOutputs(
            primary_output_path=primary_saved,
            output_paths=output_paths,
            generated_urls=list(urls),
            primary_url=primary_url,
            format=primary_mime,
        )

    @staticmethod
    def _select_primary_url_index(urls: list[str], *, output_format: str | None) -> int:
        if len(urls) == 1 or not output_format:
            return 0
        preferred_suffix = ".mov" if output_format == "prores_422_hq" else ".mp4"
        for idx, url in enumerate(urls):
            if urlparse(url).path.lower().endswith(preferred_suffix):
                return idx
        return 0


class MagnificBaseTool(BaseTool, ABC):
    """Abstract base class shared by Magnific enhancement tools."""

    tier = ToolTier.ENHANCE
    capability = "enhancement"
    provider = "magnific"
    stability = ToolStability.BETA
    execution_mode = ExecutionMode.SYNC
    runtime = ToolRuntime.API
    resume_support = ResumeSupport.FROM_CHECKPOINT
    retry_policy = RetryPolicy(max_retries=0)
    dependencies = [f"env:{PRIMARY_API_KEY_ENV}"]
    install_instructions = INSTALL_INSTRUCTIONS
    fallback_tools = ["upscale"]
    agent_skills = ["magnific-upscale"]
    default_poll_timeout: float = DEFAULT_POLL_TIMEOUT
    default_poll_interval: float = DEFAULT_POLL_INTERVAL

    def check_dependencies(self) -> None:
        """Verify MAGNIFIC_API_KEY (or FREEPIK_API_KEY fallback) is configured."""
        if not get_api_key():
            raise DependencyError(
                f"Environment variable {PRIMARY_API_KEY_ENV!r} not set "
                f"(and {FALLBACK_API_KEY_ENV!r} fallback is unset). {self.install_instructions}"
            )

    def get_status(self) -> ToolStatus:
        """Report AVAILABLE when either MAGNIFIC_API_KEY or FREEPIK_API_KEY is set."""
        return ToolStatus.AVAILABLE if get_api_key() else ToolStatus.UNAVAILABLE

    def estimate_cost(self, inputs: dict[str, Any]) -> float:
        """Raise PriceQuoteRequired for new submissions; return 0.0 when resuming."""
        if inputs and inputs.get("resume_job"):
            return 0.0
        raise PriceQuoteRequired(
            "Magnific bills from an account credit pool whose USD conversion depends on "
            "subscription tier and output pixel area or frame count; web 'Unlimited' plans "
            "do not cover API calls."
        )

    @abstractmethod
    def _prepare_submission(
        self, inputs: dict[str, Any], *, dry_run: bool = False
    ) -> PreparedSubmission:
        """Validate inputs and construct a schema-checked submission plan."""
        ...

    @abstractmethod
    def _default_output_path(
        self,
        inputs: dict[str, Any],
        *,
        mode: str,
        task_id: str,
        output_format: str | None = None,
    ) -> Path:
        """Resolve a sensible default output path when caller omits output_path."""
        ...

    def _prepare_upload_if_needed(
        self,
        client: MagnificClient,
        plan: PreparedSubmission,
    ) -> PreparedSubmission:
        """Hook for subclasses (e.g. video upscaler) that upload local files before submit."""
        return plan

    def _postprocess_result_data(
        self,
        data: dict[str, Any],
        *,
        output_path: Path,
        job: dict[str, Any],
    ) -> dict[str, Any]:
        """Hook for subclasses to attach media-specific metadata (e.g. ffprobe)."""
        return data

    def dry_run(self, inputs: dict[str, Any]) -> dict[str, Any]:
        """Validate inputs and resolve endpoint metadata without making any HTTP calls."""
        payload_inputs = inputs or {}
        base = super().dry_run(payload_inputs)
        try:
            _parse_positive_float(payload_inputs, "poll_timeout", self.default_poll_timeout)
            _parse_positive_float(payload_inputs, "poll_interval", self.default_poll_interval)
        except Exception as exc:
            return {
                **base,
                "provider": self.provider,
                "billing_model": "credits",
                "would_execute": False,
                "valid": False,
                "validation_error": str(exc),
            }
        if payload_inputs.get("resume_job") is not None:
            try:
                job = load_job(payload_inputs["resume_job"])
                self._validate_resume_job(job)
            except Exception as exc:
                return {
                    **base,
                    "provider": self.provider,
                    "billing_model": "credits",
                    "would_execute": False,
                    "valid": False,
                    "validation_error": str(exc),
                }
            return {
                **base,
                "provider": self.provider,
                "mode": job.get("mode"),
                "task_id": job.get("task_id"),
                "endpoint": job.get("status_url"),
                "billing_model": "credits",
                "requires_upload": False,
                "valid": True,
                "validation_error": None,
            }
        try:
            plan = self._prepare_submission(payload_inputs, dry_run=True)
        except Exception as exc:
            return {
                **base,
                "provider": self.provider,
                "billing_model": "credits",
                "would_execute": False,
                "valid": False,
                "validation_error": str(exc),
            }
        return {
            **base,
            "provider": self.provider,
            "mode": plan.mode,
            "endpoint": plan.submit_url,
            "status_endpoint": plan.status_url_template,
            "requires_upload": plan.requires_upload,
            "billing_model": "credits",
            "valid": True,
            "validation_error": None,
        }

    def _validate_resume_job(self, job: dict[str, Any]) -> None:
        if job.get("provider") and job.get("provider") != self.provider:
            raise ValueError(
                f"resume_job provider {job.get('provider')!r} does not belong to {self.name}"
            )
        if job.get("tool") and job.get("tool") != self.name:
            raise ValueError(
                f"resume_job tool {job.get('tool')!r} does not belong to {self.name}"
            )
        if not job.get("task_id") or not isinstance(job.get("task_id"), str):
            raise ValueError("resume_job must include a non-empty string 'task_id'")
        status_url = validate_https_url(job.get("status_url"), field_name="resume_job.status_url")
        parsed_status = urlparse(status_url)
        parsed_base = urlparse(get_base_url())
        if (
            parsed_status.username is not None
            or parsed_status.password is not None
            or parsed_status.scheme.lower() != parsed_base.scheme.lower()
            or parsed_status.netloc.lower() != parsed_base.netloc.lower()
        ):
            raise ValueError(
                f"resume_job.status_url origin does not match configured Magnific base URL ({get_base_url()})"
            )
        if not parsed_status.path.startswith("/v1/ai/") or ".." in parsed_status.path.split("/"):
            raise ValueError(
                "resume_job.status_url path must start with '/v1/ai/' and contain no '..' segments"
            )

    def _error_result(
        self,
        error: str,
        *,
        started: float,
        job: dict[str, Any] | None = None,
        job_path: Any = None,
        extra_data: dict[str, Any] | None = None,
        ambiguous_submit: bool = False,
        default_status: str | None = None,
    ) -> ToolResult:
        data: dict[str, Any] = {"provider": self.provider}
        if extra_data:
            data.update(extra_data)
        if job is not None:
            try:
                save_job(job_path, job)
            except Exception:
                pass
            data["resume_job"] = job
            if job.get("task_id"):
                data.setdefault("task_id", job["task_id"])
            status = job.get("status") or default_status
            if status:
                data.setdefault("status", status)
            if job.get("frames_billed") is not None:
                data["frames_billed"] = job["frames_billed"]
        if job_path:
            data["job_path"] = str(job_path)
        incurred_unknown_cost = job is not None or ambiguous_submit
        return ToolResult(
            success=False,
            error=error,
            data=data,
            cost_usd=None if incurred_unknown_cost else 0.0,
            duration_seconds=round(max(0.0, time.monotonic() - started), 2),
        )

    def execute(self, inputs: dict[str, Any]) -> ToolResult:
        started = time.monotonic()
        inputs = inputs or {}
        if inputs.get("dry_run"):
            plan_info = self.dry_run(inputs)
            if not plan_info.get("valid"):
                return ToolResult(
                    success=False,
                    error=plan_info.get("validation_error") or "Invalid Magnific inputs",
                    data={**plan_info, "dry_run": True},
                    cost_usd=0.0,
                    duration_seconds=round(max(0.0, time.monotonic() - started), 2),
                )
            return ToolResult(
                success=True,
                data={**plan_info, "dry_run": True},
                cost_usd=0.0,
                duration_seconds=round(max(0.0, time.monotonic() - started), 2),
            )

        job_path = inputs.get("job_path")
        job: dict[str, Any] | None = None

        try:
            poll_timeout = _parse_positive_float(
                inputs, "poll_timeout", self.default_poll_timeout
            )
            poll_interval = _parse_positive_float(
                inputs, "poll_interval", self.default_poll_interval
            )
            raw_resume_job = inputs.get("resume_job")
            if raw_resume_job is not None:
                candidate = load_job(raw_resume_job)
                self._validate_resume_job(candidate)
                if not job_path and isinstance(raw_resume_job, (str, Path)):
                    job_path = str(raw_resume_job)
                job = candidate

                needs_poll = (
                    str(job.get("status") or "").upper() not in SUCCESS_STATUSES
                    or not job.get("generated")
                )
                api_key = require_api_key() if needs_poll else get_api_key()
                client = MagnificClient(api_key=api_key)
                output_path = (
                    Path(str(inputs["output_path"]))
                    if inputs.get("output_path")
                    else Path(str(job["output_path"]))
                    if job.get("output_path")
                    else self._default_output_path(
                        inputs,
                        mode=str(job.get("mode") or "default"),
                        task_id=str(job["task_id"]),
                        output_format=job.get("output_format"),
                    )
                )
                job["output_path"] = str(output_path)
            else:
                plan = self._prepare_submission(inputs, dry_run=False)
                api_key = require_api_key()
                client = MagnificClient(api_key=api_key)
                plan = self._prepare_upload_if_needed(client, plan)

                submitted, frames_billed = client.submit_task(plan.submit_url, plan.payload)
                task_id = submitted["task_id"]
                status_url = plan.status_url_template.replace(
                    "{task_id}", quote(task_id, safe="")
                )
                output_path = (
                    Path(str(inputs["output_path"]))
                    if inputs.get("output_path")
                    else self._default_output_path(
                        inputs,
                        mode=plan.mode,
                        task_id=task_id,
                        output_format=plan.output_format,
                    )
                )
                job = {
                    "provider": self.provider,
                    "tool": self.name,
                    "mode": plan.mode,
                    "task_id": task_id,
                    "status_url": status_url,
                    "output_path": str(output_path),
                    "output_format": plan.output_format,
                    "submitted_at": _utc_now_iso(),
                    "status": submitted["status"],
                }
                if frames_billed is not None:
                    job["frames_billed"] = frames_billed
                if submitted["generated"]:
                    job["generated"] = submitted["generated"]
                save_job(job_path, job)

                if submitted["status"] in FAILURE_STATUSES:
                    raise MagnificTaskFailedError(
                        f"Magnific task {task_id} failed immediately with status {submitted['status']}",
                        task_id=task_id,
                        status=submitted["status"],
                        payload=submitted["raw"],
                    )

            # Poll unless already completed with generated output URLs
            if (
                str(job.get("status") or "").upper() in SUCCESS_STATUSES
                and isinstance(job.get("generated"), list)
                and job["generated"]
            ):
                generated_urls = [str(u) for u in job["generated"]]
            else:
                final_task = client.poll_task(
                    job["status_url"],
                    task_id=job["task_id"],
                    poll_timeout=poll_timeout,
                    poll_interval=poll_interval,
                    initial_status=str(job.get("status") or "CREATED"),
                )
                job["status"] = final_task["status"]
                job["generated"] = final_task["generated"]
                save_job(job_path, job)
                generated_urls = final_task["generated"]

            downloaded = client.download_outputs(
                generated_urls,
                output_path,
                output_format=job.get("output_format"),
            )

            data: dict[str, Any] = {
                "provider": self.provider,
                "mode": job.get("mode"),
                "task_id": job["task_id"],
                "status": "COMPLETED",
                "output": downloaded.primary_output_path,
                "output_path": downloaded.primary_output_path,
                "primary_output_path": downloaded.primary_output_path,
                "output_paths": downloaded.output_paths,
                "generated_urls": downloaded.generated_urls,
                "format": downloaded.format,
                "cost_status": "unquoted",
                "billing_model": "credits",
                "resume_job": job,
            }
            if job_path:
                data["job_path"] = str(job_path)
            if job.get("frames_billed") is not None:
                data["frames_billed"] = job["frames_billed"]
            data = self._postprocess_result_data(data, output_path=output_path, job=job)

            return ToolResult(
                success=True,
                data=data,
                artifacts=list(downloaded.output_paths),
                cost_usd=None,
                duration_seconds=round(max(0.0, time.monotonic() - started), 2),
                model=f"magnific:{job.get('mode')}",
            )

        except MagnificPollTimeoutError as exc:
            if job is not None:
                job["status"] = exc.last_status
            return self._error_result(
                str(exc),
                started=started,
                job=job,
                job_path=job_path,
                extra_data={
                    "task_id": exc.task_id,
                    "status": exc.last_status,
                    "retryable": True,
                },
            )
        except MagnificDownloadError as exc:
            return self._error_result(
                str(exc),
                started=started,
                job=job,
                job_path=job_path,
                extra_data={"retryable": True},
                default_status="COMPLETED",
            )
        except MagnificTaskFailedError as exc:
            if job is not None:
                job["status"] = exc.status
            return self._error_result(
                str(exc),
                started=started,
                job=job,
                job_path=job_path,
                extra_data={
                    "task_id": exc.task_id,
                    "status": exc.status,
                    "retryable": False,
                },
                ambiguous_submit=True,
            )
        except MagnificAPIError as exc:
            extra: dict[str, Any] = {"retryable": exc.retryable}
            if exc.status_code is not None:
                extra["status_code"] = exc.status_code
            if exc.request_id is not None:
                extra["request_id"] = exc.request_id
            if exc.invalid_params is not None:
                extra["invalid_params"] = exc.invalid_params
            return self._error_result(
                str(exc),
                started=started,
                job=job,
                job_path=job_path,
                extra_data=extra,
                ambiguous_submit=exc.ambiguous_submit,
            )
        except Exception as exc:
            return self._error_result(
                str(exc),
                started=started,
                job=job,
                job_path=job_path,
            )
