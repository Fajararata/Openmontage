"""Helpers for building FFmpeg filter expressions."""

from __future__ import annotations

from pathlib import Path


def subtitles_filter_path(path: str | Path) -> str:
    """Escape ``path`` for the single-quoted file name of ``subtitles='...'``.

    FFmpeg unquotes a filter description twice: once for the filtergraph and
    once for the filter's own options. A ``'`` cannot sit inside the quotes, so
    close them, add a backslash-escaped quote that survives both passes, and
    reopen them. ``\\`` becomes ``/`` and ``:`` is escaped for the option pass.
    """
    return (
        str(Path(path).resolve())
        .replace("\\", "/")
        .replace(":", "\\:")
        .replace("'", "'\\\\\\''")
    )
