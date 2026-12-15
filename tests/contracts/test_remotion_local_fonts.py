"""Bundled Remotion fonts must ship valid WOFF2 files covering latin and latin-ext."""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
LOCAL_FONTS_TS = REPO_ROOT / "remotion-composer" / "src" / "lib" / "localFonts.ts"


def _parse_unicode_ranges(ts_source: str) -> list[tuple[int, int]]:
    ranges: list[tuple[int, int]] = []
    for start_hex, end_hex in re.findall(r"U\+([0-9A-Fa-f]+)(?:-([0-9A-Fa-f]+))?", ts_source):
        start = int(start_hex, 16)
        end = int(end_hex, 16) if end_hex else start
        ranges.append((start, end))
    return ranges


def test_every_imported_woff2_exists_and_is_valid():
    source = LOCAL_FONTS_TS.read_text(encoding="utf-8")
    imports = re.findall(r'from\s+"([^"]+\.woff2)"', source)
    assert len(imports) >= 6, f"Expected latin + latin-ext WOFF2 imports, got {imports}"
    for rel_path in imports:
        font_file = (LOCAL_FONTS_TS.parent / rel_path).resolve()
        assert font_file.is_file(), f"Missing bundled font file: {font_file}"
        header = font_file.read_bytes()[:4]
        assert header == b"wOF2", f"Invalid WOFF2 header in {font_file.name}: {header!r}"


def test_bundled_unicode_ranges_cover_turkish_and_latin_ext():
    source = LOCAL_FONTS_TS.read_text(encoding="utf-8")
    ranges = _parse_unicode_ranges(source)
    required_chars = "ÇçĞğİıÖöŞşÜü₺ŁłČčŘřŐőŰű"
    missing = [
        ch for ch in required_chars if not any(lo <= ord(ch) <= hi for lo, hi in ranges)
    ]
    assert not missing, f"Missing Unicode coverage in localFonts.ts: {missing}"
