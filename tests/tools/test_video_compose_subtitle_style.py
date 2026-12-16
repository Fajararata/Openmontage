"""video_compose must accept the schema-valid edit_decisions.subtitles shape."""

from __future__ import annotations

from tools.video.video_compose import VideoCompose


def test_schema_valid_string_style_does_not_crash_and_flat_fields_apply():
    ed = {
        "subtitles": {
            "enabled": True,
            "style": "word-by-word",          # schema: display-style string
            "font": "Montserrat",
            "font_size": 40,
            "color": "&H00FFFFFF",
            "outline_color": "&H00000000",
            "background": "#00000088",
            "position": "top-center",
        }
    }
    r = VideoCompose._resolve_subtitle_style(None, ed, None)
    assert r["font"] == "Montserrat"
    assert r["font_size"] == 40
    assert r["primary_color"] == "&H00FFFFFF"
    assert r["outline_color"] == "&H00000000"
    assert r["back_color"] == "#00000088"
    assert r["alignment"] == 8


def test_legacy_dict_style_still_applies():
    ed = {"subtitles": {"style": {"font": "Arial", "font_size": 30}}}
    r = VideoCompose._resolve_subtitle_style(None, ed, None)
    assert (r["font"], r["font_size"]) == ("Arial", 30)


def test_no_subtitles_block_keeps_defaults():
    r = VideoCompose._resolve_subtitle_style(None, {"cuts": []}, None)
    assert r["font"] == "Inter" and r["alignment"] == 2


def test_explicit_style_still_wins():
    ed = {"subtitles": {"style": "sentence", "font": "Montserrat"}}
    r = VideoCompose._resolve_subtitle_style({"font": "Roboto"}, ed, None)
    assert r["font"] == "Roboto"
