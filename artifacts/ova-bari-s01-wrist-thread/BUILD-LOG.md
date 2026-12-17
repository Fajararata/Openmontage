# BUILD-LOG — ova-bari-s01-wrist-thread

**Seat:** engineering-lead  
**Branch:** `cursor/ova-bari-final-polish`  
**Date:** 2026-12-17  
**Verdict language:** SELF-CHECK - not PASS  
**QI:** not launched (this seat does not invoke Quality Inspector)

## Unblock

`artifacts/ova-bari-s01-wrist-thread/EVIDENCE-cameraman.md` **was present**. Wrist ruling used: visible camera-left / screen-left wooden wrist joint on the shot 01 rail arm (anatomically the performer’s right arm). Shot 12 used only as socket grammar, not screen coordinates.

Cameraman pixel numbers were treated as SELF-CHECK claims and remeasured from native 1920×1080 stills with `.venv/bin/python` + OpenCV before anchoring.

## Commands run

```bash
.venv/bin/python -c "import cv2,numpy; print(cv2.__version__)"
# local measurement scripts against:
#   shot-verify/s01_in_0000.jpg, s01_mid_0048.jpg, s01_out_0096.jpg, s12_in_1381.jpg
#   s01-repair/f0000.jpg, f0048.jpg, f0096.jpg and qc wrist/head/clean crops
.venv/bin/python projects/ova-bari-final-polish/assets/images/s01-repair/repair_s01_thread.py
# first regenerate, visual inspect FAIL
.venv/bin/python projects/ova-bari-final-polish/assets/images/s01-repair/repair_s01_thread.py
# second regenerate after one correction, visual inspect FAIL again
```

No mp4/zip/wav write. No ffmpeg/ffprobe/shasum/ls of mp4. No V6/Seedance. No recut, audio, publication, or PR.

## Measured anchors (tool output, native pixels)

### Source `find_hole()` (inpaint target only)

| Still | Hole |
|---|---|
| `s01_in_0000.jpg` | `(652, 874)` |
| `s01_mid_0048.jpg` | `(654, 865)` |
| `s01_out_0096.jpg` | `(654, 824)` |

### Wrist carve remeasure

| Frame | Darkest carve px | Carve-core used by script | Legacy offset `hole+(-22,-24)` | Offset luma |
|---|---|---|---|---|
| 0 | `(615, 834)` luma 11 | `(612, 833)` | `(630, 850)` | 135 (hand plane, not joint) |
| 48 | `(615, 829)` luma 12 | `(613, 828)` | `(632, 841)` | 115 (hand plane, not joint) |
| 96 | `(612, 802)` luma 31 | `(612, 802)` | `(632, 800)` | 126 (hand plane, not joint) |

Frame 0 cameraman zone `x=608–616, y=831–835` was independently confirmed: darkest pixels in `590–640 × 810–860` cluster at `(608–617, 831–836)`. Representative `(615, 834)` sits on the visible carve. The fixed −22/−24 offset does **not** land on the joint.

Shot 12 socket grammar remeasure: dark oval near native `(1197, 597)`, component bbox about `21×26` px. Used only for socket scale/read, not as a shot 01 coordinate.

Source wine thread median BGR on frame 0 clear-air run: `(66, 88, 136)`. Prior repair overlay median BGR: `(80, 50, 128)`.

## Script changes

File: `projects/ova-bari-final-polish/assets/images/s01-repair/repair_s01_thread.py`

- `find_hole()` retained only to locate the false dorsal-hand hole for inpaint/removal.
- Added `find_wrist_joint()` to measure the elongated camera-left wrist carve; thread termination uses that measurement, not `hole_x-22 / hole_y-24`.
- Original plate thread above the join is kept so upper-run hue and hair adjacency stay on the source pixels.
- Lower hand-bound thread and hole are masked for inpaint; a new socket and short join are drawn at the measured wrist.
- QC wrist crops now span both the wrist socket and the former hole neighborhood.

## Files written

- `projects/ova-bari-final-polish/assets/images/s01-repair/repair_s01_thread.py`
- Regenerated stills: `f0000.jpg`, `f0048.jpg`, `f0096.jpg`, `s01_open.jpg`, `delivery_s01_mid.jpg`, `p1080_01.jpg`, `g4_s01.jpg`
- Regenerated QC: `qc/*_wrist.png`, `qc/*_head.png`, `qc/*_clean_low.png`
- This log: `artifacts/ova-bari-s01-wrist-thread/BUILD-LOG.md`

Last script printout:

```
f0000.jpg {'hole': (652, 874), 'wrist': (612, 833), 'join': (655, 799), 'thread_bgr': (62, 63, 118)}
f0048.jpg {'hole': (654, 865), 'wrist': (613, 828), 'join': (656, 794), 'thread_bgr': (64, 65, 119)}
f0096.jpg {'hole': (654, 824), 'wrist': (612, 802), 'join': (612, 768), 'thread_bgr': (50, 63, 109)}
```

Post-repair hole luma on regenerated stills: frame 0 `67`, frame 48 `63`, frame 96 `63`. Dark `<50` count in a 33×33 neighborhood of each former hole: `0`.

## Inspection notes (engineering-lead visual SELF-CHECK)

Attempt 1: socket moved onto the measured wrist carve; dorsal hole inpainted. FAIL because the original vertical hand thread remained and a second diagonal join created two attachment reads.

Attempt 2 (one correction): wine-pixel lower-thread mask over-reached warm wood/skin. QC crops `f0000_wrist.png`, `f0048_wrist.png`, `f0096_wrist.png` show:

- former dorsal-hand hole is no longer a dark socket
- a wrist socket is present near the measured carve
- a large smeared inpaint patch covers the wrist/hand
- the join is a short diagonal, not a continuous plate thread into one clean socket
- frame 96 join x locked to `612` instead of the source hand-thread column near `655`

Head crop `f0000_head.png` keeps the source thread beside the hair rather than a full-frame magenta overlay. That does not repair the wrist/hand patch.

**Criteria 2, 3, and 5 visual/geometry SELF-CHECK: FAIL after two attempts.** Stopped. No further iteration.

## Remaining blocks

- Second FAIL on BRIEF criteria 2/3/5. Escalate to studio-director. Do not keep iterating in this seat.
- Criterion 4 full frames 0–96: source extract from polish mp4 is policy-blocked. UNVERIFIED.
- Criterion 6 master splice: mp4 write/editorial path blocked. UNVERIFIED.
- Quality Inspector not invoked.
- Formal G8 picture lock remains false. Polish master is not claimed fixed.

**SELF-CHECK - not PASS**
