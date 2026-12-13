"""Local LTX-2.3 (MLX, q4) video generation via the ltx-2-mlx CLI (Apple Silicon)."""

from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path
from typing import Any

from tools import local_mlx
from tools.base_tool import (
    BaseTool, Determinism, ExecutionMode, ResourceProfile, RetryPolicy,
    ToolResult, ToolRuntime, ToolStability, ToolStatus, ToolTier,
)


class LocalLTXVideo(BaseTool):
    name = "local_ltx_video"
    version = "0.1.0"
    tier = ToolTier.GENERATE
    capability = "video_generation"
    provider = "local_ltx_mlx"
    stability = ToolStability.EXPERIMENTAL
    execution_mode = ExecutionMode.SYNC
    determinism = Determinism.SEEDED
    runtime = ToolRuntime.LOCAL_GPU

    install_instructions = (
        "Install ltx-2-mlx (https://github.com/dgrauet/ltx-2-mlx) and put its CLI on PATH or set "
        "MLX_LTX_BIN. Set MLX_LTX_MODEL / MLX_LTX_GEMMA to local folders to avoid downloads."
    )
    fallback_tools = ["ltx_video_local", "wan_video"]
    agent_skills = ["ltx2"]

    capabilities = ["text_to_video", "image_to_video"]
    supports = {"reference_image": True, "offline": True, "native_audio": True, "local_gpu": True, "seed": True}
    best_for = ["free offline short clips on Apple Silicon", "image-to-video from a still"]
    not_good_for = ["long clips (a few seconds each)", "non-Apple hardware"]

    input_schema = {
        "type": "object",
        "required": ["prompt"],
        "properties": {
            "prompt": {"type": "string"},
            "operation": {"type": "string", "enum": ["text_to_video", "image_to_video"], "default": "text_to_video"},
            "reference_image_path": {"type": "string"},
            "width": {"type": "integer"},
            "height": {"type": "integer"},
            "num_frames": {"type": "integer", "default": 97, "description": "8k+1 (97 = ~4s at 24fps)"},
            "frame_rate": {"type": "integer", "default": 24},
            "seed": {"type": "integer"},
            "with_audio": {"type": "boolean", "default": False},
            "low_ram": {"type": "boolean", "default": False, "description": "Stream weights; for 16-32 GB Macs"},
            "output_path": {"type": "string"},
        },
    }
    resource_profile = ResourceProfile(cpu_cores=2, ram_mb=32000, vram_mb=0, disk_mb=20000, network_required=False)
    retry_policy = RetryPolicy(max_retries=0)
    idempotency_key_fields = ["prompt", "operation", "seed", "reference_image_path", "num_frames"]
    side_effects = ["writes video file to output_path"]
    user_visible_verification = ["Watch the clip for motion coherence and artifacts"]

    def get_status(self) -> ToolStatus:
        return ToolStatus.AVAILABLE if local_mlx.ltx_bin() else ToolStatus.UNAVAILABLE

    def estimate_cost(self, inputs: dict[str, Any]) -> float:
        return 0.0

    def estimate_runtime(self, inputs: dict[str, Any]) -> float:
        return 300.0

    def execute(self, inputs: dict[str, Any]) -> ToolResult:
        if self.get_status() != ToolStatus.AVAILABLE:
            return ToolResult(success=False, error="ltx-2-mlx not found. " + self.install_instructions)
        ref = inputs.get("reference_image_path")
        if inputs.get("operation") == "image_to_video" and not ref:
            return ToolResult(success=False, error="image_to_video needs reference_image_path")
        w0, h0 = local_mlx.ltx_size()
        out = Path(inputs.get("output_path", "generated_video.mp4"))
        out.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            local_mlx.ltx_bin(), "generate", "--distilled",
            "--model", local_mlx.ltx_model(), "--gemma", local_mlx.ltx_gemma(),
            "--prompt", inputs["prompt"],
            "-W", str(inputs.get("width", w0)), "-H", str(inputs.get("height", h0)),
            "-f", str(inputs.get("num_frames", 97)), "--frame-rate", str(inputs.get("frame_rate", 24)),
            "--output", str(out), "--quiet",
        ]
        if inputs.get("seed") is not None:
            cmd += ["--seed", str(inputs["seed"])]
        if not inputs.get("with_audio"):
            cmd.append("--no-audio")
        if inputs.get("low_ram"):
            cmd.append("--low-ram")
        if ref:
            cmd += ["--image", str(ref), "0", "1.0"]
        # Read weights eagerly (see tools/_mlx_eager) so a slow disk can't stall the GPU.
        eager = str(Path(__file__).resolve().parents[1] / "_mlx_eager")
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(filter(None, [eager, os.environ.get("PYTHONPATH")])))
        start = time.time()
        # macOS's Metal watchdog sometimes kills a run with "GPU Timeout" when the system is
        # busy. It is transient, so retry a couple of times before giving up.
        for _attempt in range(3):
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, env=env)
            except Exception as exc:
                return ToolResult(success=False, error=f"Local LTX failed: {exc}")
            if proc.returncode == 0 or "GPU Timeout" not in proc.stderr:
                break
        if proc.returncode != 0 or not out.exists():
            return ToolResult(success=False, error=f"ltx-2-mlx exit {proc.returncode}: {proc.stderr[-800:]}")
        return ToolResult(
            success=True,
            data={"provider": self.provider, "model": "ltx-2.3-mlx-q4", "output": str(out)},
            artifacts=[str(out)], cost_usd=0.0, duration_seconds=round(time.time() - start, 2),
            seed=inputs.get("seed"), model="ltx-2.3-mlx-q4",
        )
