# HANDOFF — human plate painter (shot 01 frames 0–96)

**From:** studio-director  
**To:** human operator (not an agent seat)  
**Task ID:** `ova-bari-s01-wrist-thread` (parallel to `ova-bari-g12-verdict`)  
**Authority:** `artifacts/ova-bari-s01-wrist-thread/ROUTING-studio-director.md`  
**Status:** HOLD → recommended path; **does not** clear G12 or authorize verified-final MP4

## Problem

Automated repair exhausted: engineering **2× FAIL**; design paint **1× FAIL smear**. BRIEF criteria **2, 3, 5 FAIL**.

## Frozen geometry (do not retarget)

- **Camera-left rail wrist** (anatomically performer’s **right** arm)  
- Wine thread terminates at **articulated wooden wrist joint**, not dorsal hand  
- Wrist carve anchors (native 1920×1080): `(615,834)` frame 0, `(615,829)` frame 48, `(612,802)` frame 96  
- Shot 12 (`assets/images/shot-verify/s12_in_1381.jpg`) = **socket grammar only**, not screen retarget

## Start plates (not failed repair outputs)

Prefer:

- `projects/ova-bari-final-polish/assets/images/shot-verify/s01_in_0000.jpg`  
- `projects/ova-bari-final-polish/assets/images/shot-verify/s01_mid_0048.jpg`  
- `projects/ova-bari-final-polish/assets/images/shot-verify/s01_out_0096.jpg`  

Or `s01-repair/source-plates/*_source.jpg` if present.

**Do not** iterate `repair_s01_thread.py` or `paint_s01_source_plates.py`.

## Paint goals (BRIEF 2–5)

1. Remove dorsal-hand / discrete-hole read; **one continuous wine line** from clear air into carved socket  
2. **Integrated wood grain** — no gray/brown flat clone, no black circular flat socket  
3. Match shot-12 oval scale (~21×26 px reference), seam-aware heal  
4. Extend to **all frames 0–96** when policy allows frame export; minimum deliverable: **0, 48, 96** QC-clean

## Deliver back to repo (still/jpeg only unless policy waived)

Write repaired stills to a **new folder** named by operator, e.g.  
`projects/ova-bari-final-polish/assets/images/s01-repair-human/`  
with `f####.jpg` and `qc/f####_wrist.png` crops.

Include `README-HUMAN-PAINT.txt`: tools used, layer approach, frames touched.

## Downstream

After human plates accepted by **design seat self-check** (one review pass only):

- Editorial may consider **still splice** into shot 01 — **only** if G8 scope amended + author OK  
- **No** claim that polish MP4 is verified final until full gate chain + QI

## Not authorized

- Mp4/wav/zip write without policy change  
- Magnific/FLUX without keys  
- Recut for BEATGRID (separate G6 authorization)  
- Third engineering script run