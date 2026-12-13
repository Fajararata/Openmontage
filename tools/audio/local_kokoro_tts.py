"""Local Kokoro v1.0 (ONNX, CPU) text-to-speech."""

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

_SCRIPT = (
    "import sys, soundfile as sf\n"
    "from kokoro_onnx import Kokoro\n"
    "model, voices, voice, speed, lang, out = sys.argv[1:7]\n"
    "text = sys.stdin.read()\n"
    "samples, sr = Kokoro(model, voices).create(text, voice=voice, speed=float(speed), lang=lang)\n"
    "sf.write(out, samples, sr)\n"
)


class LocalKokoroTTS(BaseTool):
    name = "local_kokoro_tts"
    version = "0.1.0"
    tier = ToolTier.VOICE
    capability = "tts"
    provider = "kokoro"
    stability = ToolStability.EXPERIMENTAL
    execution_mode = ExecutionMode.SYNC
    determinism = Determinism.DETERMINISTIC
    runtime = ToolRuntime.LOCAL

    install_instructions = (
        "pip install kokoro-onnx soundfile (Python 3.11-3.12 venv), set MLX_AUDIO_PYTHON to that "
        "python, and set MLX_KOKORO_DIR to the folder holding kokoro-v1.0.onnx and voices-v1.0.bin."
    )
    fallback_tools = ["piper_tts"]
    agent_skills = ["text-to-speech"]

    capabilities = ["text_to_speech", "offline_generation"]
    supports = {"voice_cloning": False, "multilingual": True, "offline": True, "native_audio": True}
    best_for = ["free offline narration with natural voices"]
    not_good_for = ["voice cloning"]

    input_schema = {
        "type": "object",
        "required": ["text"],
        "properties": {
            "text": {"type": "string"},
            "voice": {"type": "string", "default": "af_heart"},
            "speed": {"type": "number", "default": 1.0},
            "language": {"type": "string", "default": "en-us"},
            "output_path": {"type": "string"},
        },
    }
    resource_profile = ResourceProfile(cpu_cores=2, ram_mb=1000, vram_mb=0, disk_mb=350, network_required=False)
    retry_policy = RetryPolicy(max_retries=1)
    idempotency_key_fields = ["text", "voice", "speed", "language"]
    side_effects = ["writes audio file to output_path"]
    user_visible_verification = ["Listen to the narration for pronunciation and pacing"]

    def _files(self) -> tuple[Path, Path] | None:
        d = local_mlx.kokoro_dir()
        if d and (d / "kokoro-v1.0.onnx").exists() and (d / "voices-v1.0.bin").exists():
            return d / "kokoro-v1.0.onnx", d / "voices-v1.0.bin"
        return None

    def get_status(self) -> ToolStatus:
        if not self._files():
            return ToolStatus.UNAVAILABLE
        try:
            probe = subprocess.run(
                [local_mlx.audio_python(), "-c", "import kokoro_onnx, soundfile"],
                capture_output=True, timeout=60,
            )
        except Exception:
            return ToolStatus.UNAVAILABLE
        return ToolStatus.AVAILABLE if probe.returncode == 0 else ToolStatus.UNAVAILABLE

    def estimate_cost(self, inputs: dict[str, Any]) -> float:
        return 0.0

    def execute(self, inputs: dict[str, Any]) -> ToolResult:
        files = self._files()
        if not files or self.get_status() != ToolStatus.AVAILABLE:
            return ToolResult(success=False, error="Kokoro unavailable. " + self.install_instructions)
        out = Path(inputs.get("output_path", "tts_output.wav"))
        out.parent.mkdir(parents=True, exist_ok=True)
        start = time.time()
        proc = subprocess.run(
            [local_mlx.audio_python(), "-c", _SCRIPT, str(files[0]), str(files[1]),
             inputs.get("voice", "af_heart"), str(inputs.get("speed", 1.0)),
             inputs.get("language", "en-us"), str(out)],
            input=inputs["text"], capture_output=True, text=True, encoding="utf-8", timeout=600,
        )
        if proc.returncode != 0 or not out.exists():
            return ToolResult(success=False, error=f"Kokoro exit {proc.returncode}: {proc.stderr[-800:]}")
        return ToolResult(
            success=True,
            data={"provider": self.provider, "model": "kokoro-v1.0", "voice": inputs.get("voice", "af_heart"),
                  "output": str(out), "format": "wav"},
            artifacts=[str(out)], duration_seconds=round(time.time() - start, 2), model="kokoro-v1.0",
        )
