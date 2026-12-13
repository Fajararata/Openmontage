"""Shared config for the local Apple-Silicon (MLX) model tools.

Tools using this: ``local_flux_image``, ``local_ltx_video``,
``local_kokoro_tts``, ``local_sa3_sfx``. Nothing here is machine specific:
every location comes from an environment variable (put them in ``.env``),
falling back to PATH lookups and Hugging Face repo ids.

    MLX_FLUX_MODEL     folder or HF id of FLUX.2 Klein 4B mflux q4
                       (default mflux-community/flux2-klein-4b-mflux-q4)
    MLX_FLUX_BIN       mflux-generate-flux2 (default: found on PATH)
    MLX_FLUX_EDIT_BIN  mflux-generate-flux2-edit (default: found on PATH)
    MLX_LTX_BIN        ltx-2-mlx executable (default: found on PATH)
    MLX_LTX_MODEL      folder or HF id of LTX-2.3 q4 (default dgrauet/ltx-2.3-mlx-q4)
    MLX_LTX_GEMMA      folder or HF id of the Gemma text encoder
                       (default mlx-community/gemma-3-12b-it-4bit)
    MLX_LTX_SIZE       WxH for clips (default 768x512)
    MLX_KOKORO_DIR     folder with kokoro-v1.0.onnx and voices-v1.0.bin
    MLX_AUDIO_PYTHON   python with kokoro-onnx + soundfile (default: this python)
    MLX_SA3_DIR        stable-audio-3/optimized/mlx checkout with its .venv
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


def env(name: str) -> str | None:
    value = os.environ.get(name, "").strip()
    return os.path.expanduser(value) if value else None


def _exe(var: str, command: str) -> str | None:
    explicit = env(var)
    if explicit:
        return explicit if Path(explicit).exists() else None
    return shutil.which(command)


def _model(var: str, default_repo: str) -> str:
    return env(var) or default_repo


def flux_bin() -> str | None:
    return _exe("MLX_FLUX_BIN", "mflux-generate-flux2")


def flux_edit_bin() -> str | None:
    return _exe("MLX_FLUX_EDIT_BIN", "mflux-generate-flux2-edit")


def flux_model() -> str:
    return _model("MLX_FLUX_MODEL", "mflux-community/flux2-klein-4b-mflux-q4")


def ltx_bin() -> str | None:
    return _exe("MLX_LTX_BIN", "ltx-2-mlx")


def ltx_model() -> str:
    return _model("MLX_LTX_MODEL", "dgrauet/ltx-2.3-mlx-q4")


def ltx_gemma() -> str:
    return _model("MLX_LTX_GEMMA", "mlx-community/gemma-3-12b-it-4bit")


def ltx_size() -> tuple[int, int]:
    raw = (env("MLX_LTX_SIZE") or "768x512").lower().replace(" ", "")
    try:
        w, h = raw.split("x")
        return int(w), int(h)
    except ValueError:
        return 768, 512


def kokoro_dir() -> Path | None:
    d = env("MLX_KOKORO_DIR")
    return Path(d) if d else None


def audio_python() -> str:
    return env("MLX_AUDIO_PYTHON") or sys.executable


def sa3_dir() -> Path | None:
    d = env("MLX_SA3_DIR")
    return Path(d) if d else None
