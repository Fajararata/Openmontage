"""Explicit paid generation tools. Resume interrupted jobs by ID."""
from pathlib import Path
from urllib.parse import urlsplit

from tools.base_tool import (
    BaseTool, Determinism, ResourceProfile, ResumeSupport, ToolResult, ToolRuntime, ToolTier,
)
from tools.pixeldojo_client import PixelDojo
from tools.provider_pricing import PriceQuoteRequired


def schema(video):
    properties = {
        "prompt": {"type": "string", "minLength": 1},
        "image_url": {"type": "string", "pattern": "^https://"},
        "aspect_ratio": {"enum": ["16:9", "9:16", "1:1", "4:3", "3:4"]},
        "output_path": {"type": "string", "minLength": 1},
        "job_id": {"type": "string", "pattern": "^job_[a-zA-Z0-9_-]+$"},
    }
    if video:
        properties["duration"] = {"type": "integer", "minimum": 1, "maximum": 20}
        properties["resolution"] = {"enum": ["720p", "1080p"]}
    return {"type": "object", "properties": properties, "additionalProperties": False,
            "oneOf": [{"required": ["prompt"]}, {"required": ["job_id"]}]}


class PixelDojoImage(BaseTool):
    name = "pixeldojo_image"
    provider = "pixeldojo"
    capability = "image_generation"
    capabilities = ["text_to_image", "image_edit"]
    supports = {"image_edit": True}
    tier = ToolTier.GENERATE
    runtime = ToolRuntime.API
    determinism = Determinism.STOCHASTIC
    resource_profile = ResourceProfile(network_required=True)
    resume_support = ResumeSupport.FROM_CHECKPOINT
    dependencies = ["env:PIXELDOJO_API_KEY"]
    install_instructions = "Set PIXELDOJO_API_KEY from https://pixeldojo.ai/api-platform."
    side_effects = ["Uses PixelDojo credits on submission", "Writes the output file"]
    input_schema = schema(False)
    output_schema = {"type": "object", "properties": {
        "output": {"type": "string"}, "job_id": {"type": "string"}}}

    def estimate_cost(self, inputs):
        if inputs.get("job_id"):
            return 0.0
        raise PriceQuoteRequired("Check PixelDojo credits before generation.")

    def execute(self, inputs):
        from jsonschema import Draft202012Validator

        routing = {"preferred_tool", "preferred_provider", "hosting_provider", "allowed_providers",
                   "task_context", "preferred_provider_gap", "scene_id", "project_dir"}
        inputs = {k: v for k, v in inputs.items() if k not in routing}
        video = self.capability == "video_generation"
        job_id = inputs.get("job_id")
        if not Draft202012Validator(self.input_schema).is_valid(inputs):
            return ToolResult(success=False, error="Check the PixelDojo tool schema.")
        path = Path(inputs.get("output_path") or ("pixeldojo.mp4" if video else "pixeldojo.jpg"))
        if path.exists():
            return ToolResult(success=False, error="Choose a new output path.")
        try:
            api = PixelDojo()
            path.parent.mkdir(parents=True, exist_ok=True)
            if job_id:
                job = api.status(job_id)
                allowed = ["p-video"] if video else ["p-image", "p-image-edit"]
                if job.get("apiId") not in allowed:
                    return ToolResult(success=False, error="Wrong job type.")
            else:
                image = inputs.get("image_url")
                if image and not urlsplit(image).hostname:
                    return ToolResult(success=False, error="Invalid reference URL.")
                params = dict(prompt=inputs["prompt"], aspect_ratio=inputs.get("aspect_ratio", "16:9"))
                if video:
                    params.update(duration=inputs.get("duration", 5), resolution=inputs.get("resolution", "720p"))
                    if image:
                        params["image"] = image
                elif image:
                    params["images"] = [image]
                model = "p-video" if video else "p-image-edit" if image else "p-image"
                job = api.submit(model, **params)
                job_id = job["jobId"]
            api.download(api.wait(job), path)
            return ToolResult(success=True, data={"job_id": job_id, "output": str(path)},
                              artifacts=[str(path)], cost_usd=job.get("priceUsd"))
        except (OSError, ValueError, KeyError, RuntimeError):
            return ToolResult(success=False, error="Check PixelDojo activity before retrying.",
                              data={"job_id": job_id}, cost_usd=None)


class PixelDojoVideo(PixelDojoImage):
    name = "pixeldojo_video"
    capability = "video_generation"
    capabilities = ["text_to_video", "image_to_video"]
    supports = {"text_to_video": True, "image_to_video": True}
    input_schema = schema(True)
