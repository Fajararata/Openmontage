# BUILD-LOG — design source-plate paint

**Task ID:** `ova-bari-s01-wrist-thread`  
**Seat:** design (G5c/d)  
**Date:** 2026-12-17  
**Lane:** G11 QC remediation; user-approved G8 exception for shot 01 still/plate repair only  
**Verdict language:** **SELF-CHECK — not PASS**

## Stop state

**STOPPED FOR SMEAR.** The single authorized design paint pass wrote the requested three stills, masks, and QC crops, but every wrist crop shows a non-integrated gray/brown clone patch in the former lower-thread / dorsal-hole neighborhood. No second design paint attempt was made. No third engineering loop was started.

## Source plates

The paint pass copied the untouched `shot-verify` JPEGs into:

- `projects/ova-bari-final-polish/assets/images/s01-repair/source-plates/f0000_source.jpg`
- `projects/ova-bari-final-polish/assets/images/s01-repair/source-plates/f0048_source.jpg`
- `projects/ova-bari-final-polish/assets/images/s01-repair/source-plates/f0096_source.jpg`

Python `hashlib.sha256` comparison reported `source_plate_exact_copy True` for all three copies. The copies were the paint inputs. The smeared engineering outputs were not inputs.

## Commands

```bash
# Source inspection only; wrote local PNG crops, no media probe.
.venv/bin/python - <<'PY'
# cv2.imread source stills; write wrist/head inspection crops
PY

# First launch stopped before opening or writing a plate because the source-root
# path was wrong. This was not a paint attempt.
.venv/bin/python projects/ova-bari-final-polish/assets/images/s01-repair/paint_s01_source_plates.py
# FileNotFoundError: .../assets/shot-verify/s01_in_0000.jpg

# Path corrected from parents[2] to parents[1], then the one paint pass ran.
.venv/bin/python projects/ova-bari-final-polish/assets/images/s01-repair/paint_s01_source_plates.py

# Read-only dimensions, source-copy equality, pixel equality, mask bounds, and hashes.
.venv/bin/python - <<'PY'
# hashlib + cv2 verification over the stills, masks, and QC crops
PY

git status --short
```

Not run: `repair_s01_thread.py`, ffmpeg, ffprobe, shasum, any mp4/zip/wav command, V6/Seedance, FLUX, Magnific, paid image edit, recut, audio, publication, Quality Inspector, engineering-lead, or production.

## Paint method and masks

One deterministic source-plate paint pass was implemented in:

`projects/ova-bari-final-polish/assets/images/s01-repair/paint_s01_source_plates.py`

Method:

- Mask A: tight legacy dorsal-hand socket plus hand-bound thread tail.
- Mask B: tight lower approach needed for the wrist re-land.
- Adjacent decoded source pixels were translated into the masks; no OpenCV inpaint was used.
- One cubic oxblood join was drawn from the preserved source column into one oval on each measured wrist carve.
- Head area was untouched.

Mask paths:

- `masks/f0000_mask_a_hole_thread.png` — 1,799 nonzero pixels; SHA-256 `7ac6550bfc4182b77fdcc4121adc7299e2540e79c2a041a2edb54493378e6d5f`
- `masks/f0000_mask_b_reland.png` — 858 nonzero pixels; SHA-256 `2f78b02ab0a2df66d790b2cb3fdbdec0af6ad6dd879de055fed9c185bd7910c4`
- `masks/f0048_mask_a_hole_thread.png` — 1,746 nonzero pixels; SHA-256 `602f13ec7bad4f0b92cab4ef65097aedb97b92391c32d87a8306666e21daa520`
- `masks/f0048_mask_b_reland.png` — 858 nonzero pixels; SHA-256 `cfbbc88522979fadaf12731c2b47efba0f67709b09cd15d6c83fbc12014eeaec`
- `masks/f0096_mask_a_hole_thread.png` — 1,563 nonzero pixels; SHA-256 `4ecc26829c6512435ffa46537d1bff1a27a8ba1577c43f49330e3e40d5723086`
- `masks/f0096_mask_b_reland.png` — 858 nonzero pixels; SHA-256 `0048ebba90b500832855fb6c716ac32e1a82121e576273ffb6e128413c9ec6ca`

## Files written

Repaired-still paths (failed self-check artifacts, not accepted masters):

- `s01-repair/f0000.jpg` — SHA-256 `e2fee9c6f60fe736a48c1dfdb22d9835e8b48eb08f9c2f74c7f82e40e4df34fd`
- `s01-repair/f0048.jpg` — SHA-256 `d563c4e266ddc9938e327348ef60f5f5eb8829158db3e48ceea888d4c99cf8ab`
- `s01-repair/f0096.jpg` — SHA-256 `d90aaf8a998108edd085e2d2f58379eba3e31e2fea6b7267404f8fc19d9a1708`

Wrist QC:

- `qc/f0000_wrist.png` — 180×170; origin `(550,760)`; SHA-256 `85dce3e2f7f3c246be795b546e25b30ea28bdc8300d31ed514694482faed4e3a`
- `qc/f0048_wrist.png` — 180×170; SHA-256 `4d1ec68f22413b226995935b7c183ea3b6fdf2fea0821fe429f03bd5bd962e53`
- `qc/f0096_wrist.png` — 180×170; SHA-256 `05f4c2c7b07156b4a613c2794a663e99a7993884496c37b620b49ee1e1de0307`

Head QC:

- `qc/f0000_head.png` — SHA-256 `fe402d75f6bb8423dd1e179a8c2d14eb3bfef39daa4bfc09211253e1b53b8c4f`
- `qc/f0048_head.png` — SHA-256 `2306a239dbf618b0a1f94e009b1720afabaabcd933903cc89331ea6758c1d097`
- `qc/f0096_head.png` — SHA-256 `47edf6332f9c344c6a16e52a41484925d213ddf59f06a2efb484c2adf86c3a72`

The read-only comparison reported `source_pixel_equal True` for all three 160×300 head crops against the decoded shot-verify source at origin `(560,0)`.

Updated current-state text only:

- `DESIGN-BOOK.md`
- `PROP-LIST.csv`
- `CONT-TRACK.csv`

Prop rules remain one wine-red thread, one wrist-joint socket, and no dorsal-hand hole. No master-fixed claim was written.

## Acceptance overlay SELF-CHECK

### FAIL-intent items first

1. **Smear / non-integrated patch — FAIL-intent.** `f0000_wrist.png`, `f0048_wrist.png`, and `f0096_wrist.png` each show conspicuous gray/brown clone shapes where the lower source thread and hand socket were removed.
2. **Wood integration — FAIL-intent.** The former-hole neighborhoods do not read as continuous carved grain, value, and lighting. Frame 96 also has a dark triangular discontinuity near the former attachment.
3. **Residual competing cue — FAIL-intent.** The discrete old hole is covered, but the visible clone artifact remains a competing surface cue; the single-attachment read is therefore not accepted.
4. **No-smear requirement — FAIL-intent and stop trigger.** The binding stop condition was met. Design stopped without a second paint pass.

### Remaining overlay items

1. **Landing intent:** one oval was placed at measured wrist anchors `(615,834)`, `(615,829)`, and `(612,802)`. This does not override the visual failures.
2. **Join intent:** each still shows one curved join from the preserved source column into the wrist oval; no bright magenta overlay was added.
3. **Hue intent:** paint-command output reported join BGR `(30,31,63)`, `(28,32,62)`, and `(31,33,65)`, within a dark oxblood family. Optical acceptance remains blocked by the clone patch.
4. **Occlusion intent:** all head crops were pixel-equal to decoded source, so source hair/ear adjacency was preserved.
5. **Scope intent:** only stills 0, 48, and 96, their masks/QC, the local paint script, and design current-state records were touched.
6. **Criterion 4:** full frames 0–96 remain **UNVERIFIED**. No master extraction was attempted.
7. **Master splice / criterion 6:** **UNVERIFIED** and untouched. Formal G8 remains false.

## Escalation

Root-cause hypothesis: a translated neighboring patch cannot reconstruct the mixed background/wood boundary and curved hand grain beneath the removed source thread/socket without producing visible tonal and shape discontinuities.

Next options:

1. **Human plate painter in a full raster editor** — best chance of seam-aware grain reconstruction; requires an external app/workflow not available in this seat.
2. **Hold the repair** — preserves the source and avoids another degrading automated loop; criteria 2, 3, 5, and full-set criterion 4 remain open.

Recommendation: option 1, routed by studio-director. Do not run another local script loop.

**SELF-CHECK — not PASS**
