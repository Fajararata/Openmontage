"""Local Stable Audio 3 (sm-sfx, same-s decoder) sound effects via MLX."""

from __future__ import annotations

import subprocess
import time
from pathlib import Path
from typing import Any

from tools import local_mlx
from tools.base_tool import (
    BaseTool, Determinism, ExecutionMode, ResourceProfile, RetryPolicy,
    ToolResult, ToolRuntime, ToolStability, ToolStatus, ToolTier,
)


class LocalSA3Sfx(BaseTool):
    name = "local_sa3_sfx"
    version = "0.1.0"
    tier = ToolTier.GENERATE
    capability = "sound_effects"
    provider = "local_sa3"
    stability = ToolStability.EXPERIMENTAL
    execution_mode = ExecutionMode.SYNC
    determinism = Determinism.SEEDED
    runtime = ToolRuntime.LOCAL_GPU

    install_instructions = (
        "Install Stable Audio 3 MLX (stable-audio-3/optimized/mlx, run its install.sh) and set "
        "MLX_SA3_DIR to that folder in .env."
    )
    fallback_tools = ["minicut_sfx"]
    agent_skills = ["sound-effects"]

    capabilities = ["generate_sfx"]
    supports = {"offline": True, "seed": True, "negative_prompt": True}
    best_for = ["free offline sound effects: hits, whooshes, ambiences"]
    not_good_for = ["music beds", "speech"]

    input_schema = {
        "type": "object",
        "required": ["prompt"],
        "properties": {
            "prompt": {"type": "string"},
            "negative_prompt": {"type": "string"},
            "duration_seconds": {"type": "number", "default": 5},
            "steps": {"type": "integer"},
            "seed": {"type": "integer"},
            "output_path": {"type": "string"},
        },
    }
    resource_profile = ResourceProfile(cpu_cores=2, ram_mb=8000, vram_mb=0, disk_mb=3000, network_required=False)
    retry_policy = RetryPolicy(max_retries=0)
    idempotency_key_fields = ["prompt", "duration_seconds", "seed"]
    side_effects = ["writes audio file to output_path"]
    user_visible_verification = ["Listen to the effect against the cut it is meant for"]

    def _python(self) -> Path | None:
        root = local_mlx.sa3_dir()
        if not root:
            return None
        py = root / ".venv" / "bin" / "python"
        return py if py.exists() and (root / "scripts" / "sa3_mlx.py").exists() else None

    def get_status(self) -> ToolStatus:
        return ToolStatus.AVAILABLE if self._python() else ToolStatus.UNAVAILABLE

    def estimate_cost(self, inputs: dict[str, Any]) -> float:
        return 0.0

    def estimate_runtime(self, inputs: dict[str, Any]) -> float:
        return 30.0

    def execute(self, inputs: dict[str, Any]) -> ToolResult:
        py = self._python()
        if not py:
            return ToolResult(success=False, error="Stable Audio 3 not found. " + self.install_instructions)
        out = Path(inputs.get("output_path", "sfx.wav")).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        cmd = [str(py), "scripts/sa3_mlx.py", "--prompt", inputs["prompt"], "--dit", "sm-sfx",
               "--decoder", "same-s", "--seconds", str(inputs.get("duration_seconds", 5)), "--out", str(out)]
        if inputs.get("negative_prompt"):
            cmd += ["--negative-prompt", inputs["negative_prompt"]]
        if inputs.get("steps"):
            cmd += ["--steps", str(inputs["steps"])]
        if inputs.get("seed") is not None:
            cmd += ["--seed", str(inputs["seed"])]
        start = time.time()
        try:
            proc = subprocess.run(cmd, cwd=str(local_mlx.sa3_dir()), capture_output=True, text=True, timeout=900)
        except Exception as exc:
            return ToolResult(success=False, error=f"Stable Audio 3 failed: {exc}")
        if proc.returncode != 0 or not out.exists():
            return ToolResult(success=False, error=f"sa3 exit {proc.returncode}: {proc.stderr[-800:]}")
        return ToolResult(
            success=True,
            data={"provider": self.provider, "model": "sa3-sm-sfx", "output": str(out), "format": "wav"},
            artifacts=[str(out)], duration_seconds=round(time.time() - start, 2),
            seed=inputs.get("seed"), model="sa3-sm-sfx",
        )
