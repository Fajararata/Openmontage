"""Burning subtitles must work when the subtitle file or output directory has a quote."""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.video.remotion_caption_burn import RemotionCaptionBurn
from tools.video.video_compose import VideoCompose

SRT = "1\n00:00:00,000 --> 00:00:02,000\nHello there\n"


@unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg required")
class SubtitlesFilterQuotedPathTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / "source.mp4"
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
            "color=c=black:size=320x180:rate=10:duration=2",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", str(self.source),
        ], check=True, capture_output=True)

    def frame_digest(self, video):
        frame = subprocess.run([
            "ffmpeg", "-v", "error", "-i", str(video), "-frames:v", "1",
            "-f", "rawvideo", "-pix_fmt", "gray", "-",
        ], check=True, capture_output=True).stdout
        return hashlib.md5(frame).hexdigest()

    def assert_burned(self, output):
        self.assertTrue(output.is_file())
        self.assertNotEqual(self.frame_digest(output), self.frame_digest(self.source))

    def srt(self, directory):
        path = self.root / directory / "captions.srt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(SRT, encoding="utf-8")
        return path

    def test_burn_subtitles_with_apostrophe_in_subtitle_path(self):
        output = self.root / "burned.mp4"
        result = VideoCompose().execute({
            "operation": "burn_subtitles", "input_path": str(self.source),
            "subtitle_path": str(self.srt("Rudy's captions")), "output_path": str(output),
        })
        self.assertTrue(result.success, result.error)
        self.assert_burned(output)

    def test_compose_with_apostrophe_in_subtitle_path(self):
        output = self.root / "composed.mp4"
        result = VideoCompose().execute({
            "operation": "compose", "output_path": str(output),
            "subtitle_path": str(self.srt("Rudy's captions")),
            "edit_decisions": {
                "metadata": {"compose_target": {"width": 320, "height": 180}},
                "cuts": [{"source": str(self.source), "in_seconds": 0, "out_seconds": 2}],
            },
        })
        self.assertTrue(result.success, result.error)
        self.assert_burned(output)

    def test_caption_burn_ffmpeg_fallback_in_apostrophe_output_directory(self):
        output = self.root / "Rudy's edits" / "captioned.mp4"
        result = RemotionCaptionBurn().execute({
            "input_path": str(self.source), "output_path": str(output),
            "srt_path": str(self.srt("plain captions")), "force_ffmpeg": True,
        })
        self.assertTrue(result.success, result.error)
        self.assert_burned(output)

    def test_burn_subtitles_plain_path_still_works(self):
        output = self.root / "plain.mp4"
        result = VideoCompose().execute({
            "operation": "burn_subtitles", "input_path": str(self.source),
            "subtitle_path": str(self.srt("plain captions")), "output_path": str(output),
        })
        self.assertTrue(result.success, result.error)
        self.assert_burned(output)
