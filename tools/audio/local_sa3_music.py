"""Local Stable Audio 3 music generation via MLX (Apple Silicon).

``sm-music`` (small, SAME-S decoder) is the fast default; ``medium`` is slower and higher
quality (SAME-L decoder). Weights download automatically on first use of each model.
Uses the same MLX_SA3_DIR runtime as ``local_sa3_sfx``.
"""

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

_MODELS = {
    "sm-music": {"decoder": "same-s", "label": "sa3-sm-music"},
    "medium": {"decoder": "same-l", "label": "sa3-medium-arc"},
}


class LocalSA3Music(BaseTool):
    name = "local_sa3_music"
    version = "0.1.0"
    tier = ToolTier.GENERATE
    capability = "music_generation"
    provider = "local_sa3"
    stability = ToolStability.EXPERIMENTAL
    execution_mode = ExecutionMode.SYNC
    determinism = Determinism.SEEDED
    runtime = ToolRuntime.LOCAL_GPU

    install_instructions = (
        "Install Stable Audio 3 MLX (stable-audio-3/optimized/mlx, run its install.sh) and set "
        "MLX_SA3_DIR to that folder in .env. Music weights download on first use."
    )
    fallback_tools = ["music_gen", "suno_music"]
    agent_skills = ["music"]

    capabilities = ["generate_background_music"]
    supports = {"offline": True, "seed": True, "negative_prompt": True, "instrumental": True}
    best_for = ["free offline instrumental music beds", "ambient and cinematic backing tracks"]
    not_good_for = ["vocals or lyrics", "exact tempo or key control"]

    input_schema = {
        "type": "object",
        "required": ["prompt"],
        "properties": {
            "prompt": {"type": "string", "description": "Genre, mood, instruments, tempo"},
            "negative_prompt": {"type": "string", "description": "e.g. 'vocals, singing, speech'"},
            "duration_seconds": {"type": "number", "default": 30, "minimum": 3},
            "model": {"type": "string", "enum": list(_MODELS), "default": "sm-music"},
            "steps": {"type": "integer"},
            "seed": {"type": "integer"},
            "output_path": {"type": "string"},
        },
    }
    resource_profile = ResourceProfile(cpu_cores=2, ram_mb=10000, vram_mb=0, disk_mb=7000, network_required=False)
    retry_policy = RetryPolicy(max_retries=0)
    idempotency_key_fields = ["prompt", "duration_seconds", "model", "seed"]
    side_effects = ["writes audio file to output_path", "downloads model weights on first use"]
    user_visible_verification = ["Listen to the track under the narration for mood and level"]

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
        return 60.0 if inputs.get("model", "sm-music") == "sm-music" else 240.0

    def execute(self, inputs: dict[str, Any]) -> ToolResult:
        py = self._python()
        if not py:
            return ToolResult(success=False, error="Stable Audio 3 not found. " + self.install_instructions)
        model = inputs.get("model", "sm-music")
        if model not in _MODELS:
            return ToolResult(success=False, error=f"model must be one of {sorted(_MODELS)}")
        out = Path(inputs.get("output_path", "music.wav")).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        cmd = [str(py), "scripts/sa3_mlx.py", "--prompt", inputs["prompt"], "--dit", model,
               "--decoder", _MODELS[model]["decoder"],
               "--seconds", str(inputs.get("duration_seconds", 30)), "--out", str(out)]
        if inputs.get("negative_prompt"):
            cmd += ["--negative-prompt", inputs["negative_prompt"]]
        if inputs.get("steps"):
            cmd += ["--steps", str(inputs["steps"])]
        if inputs.get("seed") is not None:
            cmd += ["--seed", str(inputs["seed"])]
        start = time.time()
        try:
            proc = subprocess.run(cmd, cwd=str(local_mlx.sa3_dir()), capture_output=True, text=True, timeout=3600)
        except Exception as exc:
            return ToolResult(success=False, error=f"Stable Audio 3 music failed: {exc}")
        if proc.returncode != 0 or not out.exists():
            return ToolResult(success=False, error=f"sa3 exit {proc.returncode}: {proc.stderr[-800:]}")
        label = _MODELS[model]["label"]
        return ToolResult(
            success=True,
            data={"provider": self.provider, "model": label, "output": str(out), "format": "wav"},
            artifacts=[str(out)], duration_seconds=round(time.time() - start, 2),
            seed=inputs.get("seed"), model=label,
        )
