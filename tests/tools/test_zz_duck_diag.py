"""TEMPORARY diagnostic for the flaky ducking comparison; removed before merge."""
import math
import shutil
import subprocess

import pytest

from tests.tools.test_audio_mixer_ducking_timing import _execute, _samples

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="FFmpeg required")


def _ref(tmp, speech, music, attack, release):
    out = tmp / f"ref_{attack}_{release}.wav"
    graph = (
        "[0:a]asplit=2[voice][key_raw];[key_raw]apad[key];[1:a]apad[music];"
        f"[music][key]sidechaincompress=threshold=0.02:ratio=9:attack={attack}:release={release}:"
        "level_sc=1:mix=0.9,atrim=duration=2,volume=0.45[bed];"
        "[voice][bed]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=1:level=0[out]"
    )
    subprocess.run(["ffmpeg", "-y", "-i", str(speech), "-i", str(music), "-filter_complex", graph,
                    "-map", "[out]", str(out)], capture_output=True, check=True, timeout=15)
    return _samples(out)[0]


def _win(s, rate, w=0.01):
    n = int(w * rate)
    return [math.sqrt(sum(v * v for v in s[i:i + n]) / n) for i in range(int(0.05 * rate), int(1.1 * rate) - n + 1, n)]


def test_zz_duck_diag(tmp_path):
    lines = []
    for i in range(60):
        d = tmp_path / str(i)
        d.mkdir()
        out, speech, music = _execute(d, "full_mix", {"attack_ms": 200, "release_ms": 500})
        a, rate = _samples(out)
        e = _ref(d, speech, music, 200, 500)
        s, t = int(0.05 * rate), int(1.1 * rate)
        diffs = [abs(x - y) for x, y in zip(a[s:t], e[s:t])]
        m = max(diffs)
        wa, we = _win(a, rate), _win(e, rate)
        wd = [abs(x - y) for x, y in zip(wa, we)]
        k = max(range(len(wd)), key=wd.__getitem__)
        first = next((j for j, v in enumerate(diffs) if v > 1), None)
        lines.append(f"run{i}: maxdiff={m} first>1 at t={None if first is None else round((s + first) / rate, 4)} "
                     f"win_absmax={wd[k]:.1f} at t={0.05 + k * 0.01:.2f} (ref {we[k]:.1f}, act {wa[k]:.1f}) len={len(a)}/{len(e)}")
    if True:
        b = _ref(tmp_path, speech, music, 0.2, 0.5)
        wb = _win(b, rate)
        bd = [abs(x - y) for x, y in zip(wa, wb)]
        kb = max(range(len(bd)), key=bd.__getitem__)
        lines.append(f"oldbug: win_absmax={bd[kb]:.1f} at t={0.05 + kb * 0.01:.2f} (ref {wb[kb]:.1f}, act {wa[kb]:.1f})")
    pytest.fail("DIAG\n" + "\n".join(lines))
