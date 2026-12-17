"""Cloud image upscaling via the Magnific REST API."""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from tools.base_tool import (
    Determinism,
    ResourceProfile,
)
from tools.magnific_client import (
    COMMON_TOOL_INPUT_KEYS,
    RESERVED_MEDIA_INPUT_KEYS,
    MagnificBaseTool,
    PreparedSubmission,
    get_base_url,
    get_route_contract,
    merge_provider_params,
    resolve_input_source,
    sanitize_filename_component,
    validate_route_payload,
)

IMAGE_MODE_ROUTES = {
    "creative": "image_creative",
    "precision_v1": "image_precision_v1",
    "precision_v2": "image_precision_v2",
}

KNOWN_IMAGE_SUFFIXES = frozenset({".png", ".jpg", ".jpeg", ".webp"})


class MagnificImageUpscale(MagnificBaseTool):
    name = "magnific_image_upscale"
    version = "0.1.0"
    determinism = Determinism.STOCHASTIC

    capabilities = ["image_upscale"]
    supports = {
        "image_upscale": True,
        "video_upscale": False,
        "creative_upscale": True,
        "precision_upscale": True,
        "local_file_input": True,
        "url_input": True,
        "resume_from_checkpoint": True,
    }
    best_for = [
        "cloud image upscaling without a local GPU",
        "prompt-guided creative detail synthesis up to 16x",
        "faithful non-hallucinating precision upscaling for logos, screenshots, UI assets, and photography",
    ]
    not_good_for = [
        "video clips (use magnific_video_upscale or upscale)",
        "offline runs without internet access",
    ]
    resource_profile = ResourceProfile(
        cpu_cores=1, ram_mb=512, vram_mb=0, disk_mb=500, network_required=True
    )
    side_effects = [
        "submits a paid Magnific image upscale job",
        "writes upscaled image to output_path and optional job checkpoint",
    ]
    user_visible_verification = [
        "Inspect upscaled image for sharpness, texture fidelity, and artifacts",
    ]

    input_schema = {
        "type": "object",
        "properties": {
            "input_path": {
                "type": "string",
                "description": "Local image file path (raw bytes sent as base64). Mutually exclusive with input_url.",
            },
            "input_url": {
                "type": "string",
                "description": "Public HTTPS image URL. Mutually exclusive with input_path.",
            },
            "output_path": {
                "type": "string",
                "description": "Destination file path for the upscaled image.",
            },
            "mode": {
                "type": "string",
                "enum": ["creative", "precision_v1", "precision_v2"],
                "default": "creative",
                "description": "Magnific image upscaler mode.",
            },
            "scale_factor": {
                "type": ["string", "integer"],
                "description": (
                    "Upscale factor: '2x', '4x', '8x', or '16x' for creative mode; "
                    "integer 2..16 or numeric string '2'..'16' (without 'x') for precision_v2; "
                    "not accepted in precision_v1."
                ),
            },
            "optimized_for": {
                "type": "string",
                "enum": [
                    "standard",
                    "soft_portraits",
                    "hard_portraits",
                    "art_n_illustration",
                    "videogame_assets",
                    "nature_n_landscapes",
                    "films_n_photography",
                    "3d_renders",
                    "science_fiction_n_horror",
                ],
                "default": "standard",
                "description": "Creative mode only: content optimization preset.",
            },
            "prompt": {
                "type": "string",
                "description": "Creative mode only: optional prompt guiding synthesized texture details.",
            },
            "creativity": {
                "type": "integer",
                "minimum": -10,
                "maximum": 10,
                "default": 0,
                "description": "Creative mode only: creativity slider (-10..10, default 0).",
            },
            "hdr": {
                "type": "integer",
                "minimum": -10,
                "maximum": 10,
                "default": 0,
                "description": "Creative mode only: HDR detail intensity (-10..10, default 0).",
            },
            "resemblance": {
                "type": "integer",
                "minimum": -10,
                "maximum": 10,
                "default": 0,
                "description": "Creative mode only: resemblance to source image (-10..10, default 0).",
            },
            "fractality": {
                "type": "integer",
                "minimum": -10,
                "maximum": 10,
                "default": 0,
                "description": "Creative mode only: fractality detail complexity (-10..10, default 0).",
            },
            "engine": {
                "type": "string",
                "enum": [
                    "automatic",
                    "magnific_illusio",
                    "magnific_sharpy",
                    "magnific_sparkle",
                ],
                "default": "automatic",
                "description": "Creative mode only: upscaling engine variant.",
            },
            "sharpen": {
                "type": "integer",
                "minimum": 0,
                "maximum": 100,
                "description": "Sharpening intensity 0..100 for precision modes (precision_v1 default 50, precision_v2 default 7).",
            },
            "smart_grain": {
                "type": "integer",
                "minimum": 0,
                "maximum": 100,
                "description": "Smart grain intensity 0..100 for precision modes (default 7).",
            },
            "ultra_detail": {
                "type": "integer",
                "minimum": 0,
                "maximum": 100,
                "description": "Ultra detail intensity 0..100 for precision modes (default 30).",
            },
            "flavor": {
                "type": "string",
                "enum": ["sublime", "photo", "photo_denoiser"],
                "description": "Upscaling flavor for precision_v2 mode only.",
            },
            "filter_nsfw": {"type": "boolean", "default": False},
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
                "description": "Checkpoint dict or path to a saved checkpoint JSON file to resume without resubmitting.",
            },
            "poll_timeout": {"type": "number", "minimum": 0.001, "default": 300},
            "poll_interval": {"type": "number", "minimum": 0.001, "default": 1.0},
            "dry_run": {"type": "boolean", "default": False},
        },
    }

    def estimate_runtime(self, inputs: dict[str, Any]) -> float:
        return 30.0

    def _prepare_submission(
        self, inputs: dict[str, Any], *, dry_run: bool = False
    ) -> PreparedSubmission:
        mode = inputs.get("mode") or "creative"
        if mode not in IMAGE_MODE_ROUTES:
            supported = ", ".join(sorted(IMAGE_MODE_ROUTES))
            raise ValueError(f"Unsupported mode {mode!r}; expected one of: {supported}")
        route_key = IMAGE_MODE_ROUTES[mode]
        contract = get_route_contract(route_key)
        base_url = get_base_url()

        local_path, input_url = resolve_input_source(inputs)
        if local_path is not None:
            image_value = (
                "<local-file-base64>"
                if dry_run
                else base64.b64encode(local_path.read_bytes()).decode("ascii")
            )
        else:
            image_value = input_url

        payload: dict[str, Any] = {"image": image_value}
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

        return PreparedSubmission(
            mode=mode,
            route_key=route_key,
            submit_url=f"{base_url}{contract['call']['path']}",
            status_url_template=f"{base_url}{contract['poll']['path']}",
            payload=payload,
            requires_upload=False,
            output_format=None,
            local_input_path=local_path,
        )

    def _default_output_path(
        self,
        inputs: dict[str, Any],
        *,
        mode: str,
        task_id: str,
        output_format: str | None = None,
    ) -> Path:
        raw_input_path = inputs.get("input_path")
        if raw_input_path:
            src = Path(str(raw_input_path))
            suffix = src.suffix if src.suffix.lower() in KNOWN_IMAGE_SUFFIXES else ".png"
            return src.with_name(f"{src.stem}_upscaled{suffix}")

        raw_url = inputs.get("input_url")
        suffix = ".png"
        if isinstance(raw_url, str) and raw_url:
            url_suffix = Path(urlparse(raw_url).path).suffix.lower()
            if url_suffix in KNOWN_IMAGE_SUFFIXES:
                suffix = url_suffix
        safe_mode = sanitize_filename_component(mode, fallback="default")
        safe_task_id = sanitize_filename_component(task_id, fallback="task")
        return Path(f"magnific_{safe_mode}_{safe_task_id}{suffix}")
