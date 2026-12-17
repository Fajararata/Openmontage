"""Shared Magnific API client and abstract base class for Magnific tools.

Encapsulates authentication resolution (`MAGNIFIC_API_KEY` with runtime fallback
to `FREEPIK_API_KEY`), base URL validation, checked-in OpenAPI schema validation,
isolated authenticated vs. unauthenticated HTTP transports, bounded monotonic
polling, and atomic checkpoint/resume orchestration.
"""

from __future__ import annotations

import json
import mimetypes
import os
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote, urljoin, urlparse

import requests
from jsonschema import Draft202012Validator
from requests.exceptions import ConnectionError as RequestsConnectionError
from requests.exceptions import RequestException, Timeout as RequestsTimeout

from tools.base_tool import (
    BaseTool,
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
    ):
        super().__init__(message)
        self.status_code = status_code
        self.request_id = request_id
        self.invalid_params = invalid_params
        self.retryable = retryable
        self.ambiguous_submit = ambiguous_submit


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


def validate_https_url(url: Any, *, field_name: str = "input_url") -> str:
    """Validate that a value is a non-empty HTTPS URL with a host."""
    if not isinstance(url, str) or not url.strip():
        raise ValueError(f"{field_name} must be a non-empty https:// URL")
    cleaned = url.strip()
    parsed = urlparse(cleaned)
    if parsed.scheme != "https" or not parsed.netloc:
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


def validate_route_payload(route_key: str, payload: dict[str, Any]) -> None:
    """Validate an outgoing Magnific payload locally using Draft 2020-12 JSON Schema."""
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
    full_message = f"{context} failed (HTTP {status_code}): {' | '.join(details)}"
    return MagnificAPIError(
        full_message,
        status_code=status_code,
        request_id=request_id,
        invalid_params=invalid_params,
        retryable=retryable,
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
            )
        except RequestException as exc:
            raise MagnificAPIError(
                f"Magnific submission request failed ({exc}). Do NOT automatically resubmit; "
                "check your Magnific dashboard to confirm whether the task was created before trying again.",
                retryable=False,
                ambiguous_submit=True,
            ) from exc

        status_code = int(getattr(response, "status_code", 0) or 0)
        if status_code >= 400:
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
        response = requests.request(
            "GET",
            status_url,
            headers=self._auth_headers(json_body=False),
            timeout=timeout,
        )
        status_code = int(getattr(response, "status_code", 0) or 0)
        if status_code >= 400:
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
        if poll_timeout <= 0 or poll_interval <= 0:
            raise ValueError("poll_timeout and poll_interval must be positive")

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
            except (RequestsConnectionError, RequestsTimeout) as exc:
                consecutive_errors += 1
                if consecutive_errors >= MAX_CONSECUTIVE_POLL_ERRORS:
                    raise MagnificAPIError(
                        f"Magnific polling aborted after {consecutive_errors} consecutive "
                        f"transport errors: {exc}",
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
                time.sleep(min(current_delay, remaining))
                current_delay = min(current_delay * 1.5, max_delay)
                continue
            except MagnificAPIError as exc:
                if exc.status_code is not None and 400 <= exc.status_code < 500:
                    raise
                consecutive_errors += 1
                if consecutive_errors >= MAX_CONSECUTIVE_POLL_ERRORS:
                    raise MagnificAPIError(
                        f"Magnific polling aborted after {consecutive_errors} consecutive "
                        f"server errors: {exc}",
                        status_code=exc.status_code,
                        request_id=exc.request_id,
                        retryable=True,
                    ) from exc
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise MagnificPollTimeoutError(
                        f"Magnific task {task_id} exceeded poll_timeout ({poll_timeout}s) "
                        f"during server polling errors (last status: {last_status}); "
                        "resume with resume_job instead of resubmitting.",
                        task_id=task_id,
                        last_status=last_status,
                    ) from exc
                time.sleep(min(current_delay, remaining))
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
        """Download a CDN output atomically using an unauthenticated transport.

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
                )
            except RequestException as exc:
                raise MagnificDownloadError(
                    f"Failed to download Magnific output from {current_url}: {exc}",
                    url=current_url,
                ) from exc

            status_code = int(getattr(response, "status_code", 0) or 0)
            if status_code in {301, 302, 303, 307, 308}:
                location = _header_ci(getattr(response, "headers", None), "Location")
                if not location:
                    raise MagnificDownloadError(
                        f"Redirect response (HTTP {status_code}) missing Location header",
                        url=current_url,
                    )
                next_url = urljoin(current_url, location)
                current_url = validate_https_url(next_url, field_name="redirect_url")
                continue
            break
        else:
            raise MagnificDownloadError(
                f"Too many redirects while downloading Magnific output ({url})",
                url=url,
            )

        status_code = int(getattr(response, "status_code", 0) or 0)
        if status_code >= 400:
            raise MagnificDownloadError(
                f"CDN download failed with HTTP {status_code} (output links expire after 30 minutes)",
                url=current_url,
            )

        content = getattr(response, "content", b"")
        if not content:
            raise MagnificDownloadError(
                "Magnific CDN returned an empty response body",
                url=current_url,
            )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = output_path.with_name(output_path.name + ".part")
        temp_path.write_bytes(content)
        temp_path.replace(output_path)

        content_type = _normalize_content_type(
            _header_ci(getattr(response, "headers", None), "Content-Type"),
            current_url,
            output_path,
        )
        return str(output_path), content_type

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
    default_poll_timeout: float = DEFAULT_POLL_TIMEOUT
    default_poll_interval: float = DEFAULT_POLL_INTERVAL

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
        base = super().dry_run(inputs)
        if inputs and inputs.get("resume_job"):
            try:
                job = load_job(inputs["resume_job"])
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
            plan = self._prepare_submission(inputs or {}, dry_run=True)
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
        validate_https_url(job.get("status_url"), field_name="resume_job.status_url")

    def execute(self, inputs: dict[str, Any]) -> ToolResult:
        started = time.monotonic()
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
        poll_timeout = float(inputs.get("poll_timeout", self.default_poll_timeout))
        poll_interval = float(inputs.get("poll_interval", self.default_poll_interval))
        job: dict[str, Any] | None = None

        try:
            if inputs.get("resume_job") is not None:
                candidate = load_job(inputs["resume_job"])
                self._validate_resume_job(candidate)
                if poll_timeout <= 0 or poll_interval <= 0:
                    raise ValueError("poll_timeout and poll_interval must be positive")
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
                if poll_timeout <= 0 or poll_interval <= 0:
                    raise ValueError("poll_timeout and poll_interval must be positive")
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
            assert job is not None
            job["status"] = exc.last_status
            save_job(job_path, job)
            data = {
                "provider": self.provider,
                "task_id": job["task_id"],
                "status": exc.last_status,
                "resume_job": job,
                "retryable": True,
            }
            if job_path:
                data["job_path"] = str(job_path)
            return ToolResult(
                success=False,
                error=str(exc),
                data=data,
                cost_usd=None,
                duration_seconds=round(max(0.0, time.monotonic() - started), 2),
            )
        except MagnificDownloadError as exc:
            data = {"provider": self.provider, "retryable": True}
            if job is not None:
                save_job(job_path, job)
                data["resume_job"] = job
                data["task_id"] = job["task_id"]
                data["status"] = job.get("status", "COMPLETED")
            if job_path:
                data["job_path"] = str(job_path)
            return ToolResult(
                success=False,
                error=str(exc),
                data=data,
                cost_usd=None if job is not None else 0.0,
                duration_seconds=round(max(0.0, time.monotonic() - started), 2),
            )
        except MagnificTaskFailedError as exc:
            data = {
                "provider": self.provider,
                "task_id": exc.task_id,
                "status": exc.status,
                "retryable": False,
            }
            if job is not None:
                job["status"] = exc.status
                save_job(job_path, job)
                data["resume_job"] = job
            if job_path:
                data["job_path"] = str(job_path)
            return ToolResult(
                success=False,
                error=str(exc),
                data=data,
                cost_usd=None,
                duration_seconds=round(max(0.0, time.monotonic() - started), 2),
            )
        except MagnificAPIError as exc:
            data: dict[str, Any] = {
                "provider": self.provider,
                "retryable": exc.retryable,
            }
            if exc.status_code is not None:
                data["status_code"] = exc.status_code
            if exc.request_id is not None:
                data["request_id"] = exc.request_id
            if exc.invalid_params is not None:
                data["invalid_params"] = exc.invalid_params
            if job is not None:
                save_job(job_path, job)
                data["resume_job"] = job
                data["task_id"] = job["task_id"]
            if job_path:
                data["job_path"] = str(job_path)
            incurred_unknown_cost = job is not None or exc.ambiguous_submit
            return ToolResult(
                success=False,
                error=str(exc),
                data=data,
                cost_usd=None if incurred_unknown_cost else 0.0,
                duration_seconds=round(max(0.0, time.monotonic() - started), 2),
            )
        except (ValueError, MagnificError) as exc:
            data = {"provider": self.provider}
            if job is not None:
                save_job(job_path, job)
                data["resume_job"] = job
                data["task_id"] = job["task_id"]
            if job_path:
                data["job_path"] = str(job_path)
            return ToolResult(
                success=False,
                error=str(exc),
                data=data,
                cost_usd=None if job is not None else 0.0,
                duration_seconds=round(max(0.0, time.monotonic() - started), 2),
            )
