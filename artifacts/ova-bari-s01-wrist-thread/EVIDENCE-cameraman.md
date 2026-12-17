# Cameraman / Cinematography Evidence — Shot 01 Wrist Thread

## Wrist target definition

The approved target is the **visible wooden wrist articulation on the camera-left arm**, on the transverse carve/seam immediately proximal to the hand. It is not the dorsal hand or knuckle plane. The thread must terminate at one socket centered on that wrist seam.

## Shot 12 alignment

`s12_in_1381.jpg`, `s12_mid_1452.jpg`, and `s12_out_1524.jpg` establish the continuity grammar: one comparatively broad oval socket sits on the wrist articulation seam and a dark oxblood thread lands at its center. The line runs through clear air and does not cross the head.

## Per-crop intent

- **Criterion 1 — target anatomy, `f0000_wrist.png`: NOT ACCEPTED.** The script’s replacement socket is offset only `(-22, -24)` px from the detected hand hole (`652,874 → 630,850`) and remains distal to the required wrist-line landing. A second dark hand-hole residue is still visible.
- **Criterion 2 — shot 12 continuity, `f0048_wrist.png`: NOT ACCEPTED.** The replacement ellipse is 12×8 px by script geometry, visibly smaller than the shot 12 socket, and the original hand-hole residue remains as a second attachment cue.
- **Criterion 3 — repair persistence, `f0096_wrist.png`: NOT ACCEPTED.** The same double-socket/hand-plane read persists through frame 96.
- **Line weight:** ACCEPTABLE INTENT ONLY. Current clear-air thread measures 3 px; shot 12 reads approximately 2–3 px.
- **Hue:** NOT ACCEPTED. Repair median is approximately RGB `(110–112,49–50,60–62)` versus shot 12 core approximately `(50–53,3–5,2–3)`.
- **Occlusion:** NOT ACCEPTED. `f0000_head.png`, `f0048_head.png`, and `f0096_head.png` show a continuous vertical overlay across hair and ear; shot 12’s line occupies clear air.
- **Optical match:** NOT ACCEPTED. Bright magenta value, undersized added socket, residual legacy hole, and missing depth occlusion prevent invisible integration.

## Status

**G3 HOLD. SELF-CHECK — not PASS.** QI must independently verify a subsequent repair. No mp4, recut, or audio work was performed.
# EVIDENCE — Cameraman wrist ruling

**Task:** `ova-bari-s01-wrist-thread`  
**Seat:** ORCH-C / cameraman  
**Scope:** Shot 01 stills and wrist crops only; no mp4, ffmpeg, splice, or master claim.

## Wrist target definition

For this task, retain the user-approved production wording **“left wrist”** for the visible shot 01 rail arm. The still itself establishes an important laterality qualification: that arm is **camera-left / screen-left but anatomically the performer’s right arm**. The intended attachment is the articulated wooden wrist joint immediately proximal to the hand, on the visible wrist-to-hand carve line—not the knuckle plane, dorsal hand, or the pre-existing hand hole. On native 1920×1080 frame 0, pixel inspection places the source hand hole at `(652,874)` and the current scripted socket at `(630,850)`. In `qc/f0000_wrist.png` (148×154; crop origin `(550,760)`), the visible dark carve-line cluster is around local `x=58–66, y=71–75`, giving a visually justified target zone of approximately native `x=608–616, y=831–835` (representative center `(615,834)`). This target is a visual socket-placement ruling, not a final verification.

## Shot 12 alignment

`s12_in_1381.jpg` supplies the correct **socket grammar**: one wine thread terminates in one dark socket centered visually near native `(1200,598)` on the transverse wooden wrist carve line, immediately proximal to the hand. It does not supply identical screen-side laterality: shot 12’s raised arm is camera-right / screen-right and anatomically left, whereas shot 01’s visible rail arm is camera-left / screen-left and anatomically right. Therefore “matching shot 12” means matching the joint-relative landing and single-socket read, not mirroring its screen coordinate or claiming the same anatomical limb.

## Criteria 1–3 intent

| BRIEF criterion | Cameraman intent | Evidence |
|---|---|---|
| 1 — Wrist target defined | **PASS-intent only** | The operational target is the camera-left visible wrist joint at the carve line proximal to the hand, with the anatomical-laterality qualification above. This is not a QI verdict. |
| 2 — Frame 0 wrist attachment | **FAIL-intent** | `f0000.jpg` and `qc/f0000_wrist.png` show the wine thread/socket around measured `(630,850)`, on the dorsal-hand side of the visible carve line rather than in the target zone near `(615,834)`. A separate dark residual remains in the legacy-hole neighborhood; pixels below luma 80 form a measured native bbox `(654,864)–(662,870)`. The crop therefore reads as a new hand socket plus a remaining old hand mark, not one clean wrist socket. |
| 3 — Frames 48 and 96 | **FAIL-intent** | Frame 48 uses source hand hole `(654,865)` and scripted socket `(632,841)`; the rendered wine/socket pixels extend to about `y=845`, while a separate dark residual remains at measured bbox `(655,855)–(664,863)`. Frame 96 uses source hand hole `(654,824)` and scripted socket `(632,800)`; a dark residual remains at bbox `(644,814)–(664,822)`. Both crops retain the dorsal-hand/legacy-hole read instead of a single socket on the wrist joint. |

## Geometry read

`repair_s01_thread.py` detects the false hand hole with `find_hole()`, then derives `wrist_x = hole_x - 22` and `wrist_y = hole_y - 24`. The redraw technically ends at that offset rather than at `find_hole()` itself, but the fixed offset is not anchored to the visible wrist carve line and still lands on the hand plane in the inspected frames. The inpaint mask also does not produce a clean hand surface in the three QC crops.

## Ruling

The approved target is the visible **camera-left wooden wrist joint** in shot 01, using shot 12’s joint-relative socket grammar. The current frame 0/48/96 repair still reads as hand attachment with legacy dark-hole residue and is **not accepted for downstream verification**.

**SELF-CHECK - not PASS**
