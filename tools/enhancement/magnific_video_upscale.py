"""Cloud video upscaling via the Magnific REST API."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from tools.base_tool import (
    Determinism,
    ResourceProfile,
)
from tools.magnific_client import (
    COMMON_TOOL_INPUT_KEYS,
    RESERVED_MEDIA_INPUT_KEYS,
    VIDEO_UPLOAD_MIME_TYPES,
    MagnificBaseTool,
    MagnificClient,
    PreparedSubmission,
    get_base_url,
    get_route_contract,
    merge_provider_params,
    resolve_input_source,
    sanitize_filename_component,
    validate_route_payload,
    validate_upload_file,
)

VIDEO_MODE_ROUTES: dict[str, str] = {
    "standard": "video_standard",
    "turbo": "video_turbo",
    "precision": "video_precision",
    "topaz": "video_topaz",
}

# Route-specific required defaults populated before caller inputs / provider_params.
VIDEO_MODE_DEFAULTS: dict[str, dict[str, Any]] = {
    "topaz": {"enhancement_model": "starlight_precise_2_5"},
}

PENDING_UPLOAD_PLACEHOLDER_URL = "https://uploads.magnific.local/pending-upload"


class MagnificVideoUpscale(MagnificBaseTool):
    name = "magnific_video_upscale"
    version = "0.1.0"
    determinism = Determinism.STOCHASTIC
    default_poll_timeout = 900.0

    capabilities = ["video_upscale"]
    supports = {
        "video_upscale": True,
        "image_upscale": False,
        "local_file_input": True,
        "url_input": True,
        "native_upload": True,
        "prores_output": True,
        "frame_interpolation": True,
        "resume_from_checkpoint": True,
    }
    best_for = [
        "cloud video upscaling to 720p, 1K, 2K, or 4K without a local GPU",
        "H.264 and Apple ProRes 422 HQ video mastering via Standard, Turbo, or Precision",
        "non-generative archival/documentary restoration (Precision) and Topaz Starlight AI frame interpolation",
    ]
    not_good_for = [
        "still images (use magnific_image_upscale or upscale)",
        "offline runs without internet access",
    ]
    resource_profile = ResourceProfile(
        cpu_cores=1, ram_mb=512, vram_mb=0, disk_mb=2000, network_required=True
    )
    side_effects = [
        "uploads local video clips to Magnific storage when input_path is provided",
        "submits a paid Magnific video upscale job",
        "writes upscaled video output(s) to output_path and optional job checkpoint",
    ]
    user_visible_verification = [
        "Inspect upscaled video for temporal consistency, sharpness, and compression artifacts",
    ]

    input_schema = {
        "type": "object",
        "properties": {
            "input_path": {
                "type": "string",
                "description": (
                    "Local video file path (mp4, webm, or mov up to 1 GiB, uploaded automatically "
                    "via Magnific's native Upload Files API). Mutually exclusive with input_url."
                ),
            },
            "input_url": {
                "type": "string",
                "description": "Public HTTPS video URL. Mutually exclusive with input_path.",
            },
            "output_path": {
                "type": "string",
                "description": "Destination file path for the primary upscaled video.",
            },
            "mode": {
                "type": "string",
                "enum": ["standard", "turbo", "precision", "topaz"],
                "default": "standard",
                "description": (
                    "Magnific video upscaler mode: 'standard', 'turbo', 'precision' "
                    "(non-generative diffusion with strength blending), or 'topaz' (Starlight)."
                ),
            },
            "resolution": {
                "type": "string",
                "enum": ["720p", "1k", "2k", "4k"],
                "default": "2k",
                "description": "All modes: target output resolution (720p, 1k, 2k, or 4k; default 2k).",
            },
            "creativity": {
                "type": "integer",
                "minimum": 0,
                "maximum": 100,
                "default": 0,
                "description": "Standard and turbo modes only: creativity intensity (0..100, default 0).",
            },
            "fps_boost": {
                "type": "boolean",
                "default": False,
                "description": "Standard, turbo, and precision modes only: enable frame-rate boost (default false).",
            },
            "sharpen": {
                "type": "integer",
                "minimum": 0,
                "maximum": 100,
                "default": 0,
                "description": "Standard, turbo, and precision modes only: sharpening intensity (0..100, default 0).",
            },
            "smart_grain": {
                "type": "integer",
                "minimum": 0,
                "maximum": 100,
                "default": 0,
                "description": "Standard, turbo, and precision modes only: smart grain intensity (0..100, default 0).",
            },
            "strength": {
                "type": "integer",
                "minimum": 0,
                "maximum": 100,
                "default": 60,
                "description": (
                    "Precision mode only: blend between original (0) and fully upscaled (100); "
                    "ignored by the API when fps_boost is enabled."
                ),
            },
            "flavor": {
                "type": "string",
                "enum": ["vivid", "natural"],
                "default": "vivid",
                "description": "Standard and turbo modes only: detail/color flavor ('vivid' or 'natural').",
            },
            "output_format": {
                "type": "string",
                "enum": ["h264", "prores_422_hq"],
                "default": "h264",
                "description": (
                    "Standard, turbo, and precision modes only: output format ('h264' or 'prores_422_hq'). "
                    "Unsupported in topaz mode."
                ),
            },
            "enhancement_model": {
                "type": "string",
                "enum": ["starlight_precise_2_5", "starlight_fast_2"],
                "default": "starlight_precise_2_5",
                "description": "Topaz mode only: Starlight enhancement model.",
            },
            "target_fps": {
                "type": "integer",
                "minimum": 1,
                "maximum": 60,
                "description": (
                    "Topaz mode only: target frame rate (1-60; frame interpolation requires "
                    "at least 15 fps). Omit to preserve source frame rate."
                ),
            },
            "frame_interpolation": {
                "type": "string",
                "enum": ["apollo", "chronos"],
                "default": "apollo",
                "description": "Topaz mode only: AI frame interpolation model.",
            },
            "noise": {
                "type": "number",
                "minimum": 0,
                "maximum": 1,
                "default": 0,
                "description": "Topaz mode only: noise control slider (0-1).",
            },
            "webhook_url": {
                "type": "string",
                "description": "Optional HTTPS callback URL notified when the task completes.",
            },
            "provider_params": {
                "type": "object",
                "description": "Validated route-specific Magnific API fields (such as webhook_url).",
            },
            "job_path": {
                "type": "string",
                "description": "Optional JSON file path to checkpoint task coordinates right after submission.",
            },
            "resume_job": {
                "type": ["object", "string"],
                "description": "Checkpoint dict or path to a saved checkpoint JSON file to resume without re-uploading or resubmitting.",
            },
            "poll_timeout": {"type": "number", "minimum": 0.001, "default": 900},
            "poll_interval": {"type": "number", "minimum": 0.001, "default": 1.0},
            "dry_run": {"type": "boolean", "default": False},
        },
    }

    def estimate_runtime(self, inputs: dict[str, Any]) -> float:
        mode = (inputs or {}).get("mode") or "standard"
        if mode == "turbo":
            return 120.0
        if mode == "topaz":
            return 360.0
        return 240.0

    def _prepare_submission(
        self, inputs: dict[str, Any], *, dry_run: bool = False
    ) -> PreparedSubmission:
        mode = inputs.get("mode") or "standard"
        if mode not in VIDEO_MODE_ROUTES:
            supported = ", ".join(sorted(VIDEO_MODE_ROUTES))
            raise ValueError(f"Unsupported mode {mode!r}; expected one of: {supported}")
        route_key = VIDEO_MODE_ROUTES[mode]
        contract = get_route_contract(route_key)
        base_url = get_base_url()

        local_path, input_url = resolve_input_source(inputs)
        requires_upload = local_path is not None
        if local_path is not None:
            validate_upload_file(local_path, allowed_content_types=VIDEO_UPLOAD_MIME_TYPES)
            video_value = PENDING_UPLOAD_PLACEHOLDER_URL
        else:
            video_value = input_url

        payload: dict[str, Any] = {"video": video_value}
        for key, default_val in VIDEO_MODE_DEFAULTS.get(mode, {}).items():
            payload[key] = default_val
        for key, value in inputs.items():
            if key in COMMON_TOOL_INPUT_KEYS or value is None:
                continue
            if key in RESERVED_MEDIA_INPUT_KEYS:
                raise ValueError(
                    f"Do not pass {key!r} directly; use input_path or input_url instead"
                )
            payload[key] = value

        payload = merge_provider_params(payload, inputs.get("provider_params"))
        validate_route_payload(route_key, payload)

        output_format = payload.get("output_format")
        return PreparedSubmission(
            mode=mode,
            route_key=route_key,
            submit_url=f"{base_url}{contract['call']['path']}",
            status_url_template=f"{base_url}{contract['poll']['path']}",
            payload=payload,
            requires_upload=requires_upload,
            output_format=str(output_format) if isinstance(output_format, str) else None,
            local_input_path=local_path,
        )

    def _prepare_upload_if_needed(
        self,
        client: MagnificClient,
        plan: PreparedSubmission,
    ) -> PreparedSubmission:
        if not plan.requires_upload:
            return plan
        if plan.local_input_path is None:
            raise ValueError("Upload requested without a local input_path")
        uploaded = client.upload_file(
            plan.local_input_path,
            allowed_content_types=VIDEO_UPLOAD_MIME_TYPES,
        )
        updated_payload = dict(plan.payload)
        updated_payload["video"] = uploaded.asset_url
        validate_route_payload(plan.route_key, updated_payload)
        return PreparedSubmission(
            mode=plan.mode,
            route_key=plan.route_key,
            submit_url=plan.submit_url,
            status_url_template=plan.status_url_template,
            payload=updated_payload,
            requires_upload=False,
            output_format=plan.output_format,
            local_input_path=plan.local_input_path,
        )

    def _default_output_path(
        self,
        inputs: dict[str, Any],
        *,
        mode: str,
        task_id: str,
        output_format: str | None = None,
    ) -> Path:
        suffix = ".mov" if output_format == "prores_422_hq" else ".mp4"
        raw_input_path = inputs.get("input_path")
        if raw_input_path:
            src = Path(str(raw_input_path))
            return src.with_name(f"{src.stem}_upscaled{suffix}")
        safe_mode = sanitize_filename_component(mode, fallback="default")
        safe_task_id = sanitize_filename_component(task_id, fallback="task")
        return Path(f"magnific_{safe_mode}_{safe_task_id}{suffix}")

    def _postprocess_result_data(
        self,
        data: dict[str, Any],
        *,
        output_path: Path,
        job: dict[str, Any],
    ) -> dict[str, Any]:
        from tools.video._shared import probe_output

        probed = probe_output(output_path)
        return {**data, "type": "video", **probed}
