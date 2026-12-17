# HANDOFF → design (G5c/d)

**Task ID:** `ova-bari-s01-wrist-thread`  
**Contract:** `artifacts/ova-bari-s01-wrist-thread/BRIEF.md` (criteria 2–5 open)  
**Plan:** `artifacts/ova-bari-s01-wrist-thread/DESIGN-REPAIR-PLAN.md`  
**Frozen wrist:** `artifacts/ova-bari-s01-wrist-thread/EVIDENCE-cameraman.md`  
**Prior fail log:** `artifacts/ova-bari-s01-wrist-thread/BUILD-LOG.md` (engineering; do not continue that script)

## Context

Engineering-lead is **stopped** after two `repair_s01_thread.py` FAILs. Current `s01-repair` stills show a smeared inpaint patch, a short diagonal join, and a small socket. Design-director chose **source-plate local paint**. You execute that paint on frames 0, 48, and 96. You do not issue PASS.

Frozen target: camera-left rail wrist joint. Cameraman: that visible arm is anatomically the performer’s **right** arm. Do not retarget.

## Ask (numbered)

1. **Plate in from source, not from smear.** Copy  
   `projects/ova-bari-final-polish/assets/images/shot-verify/s01_in_0000.jpg`,  
   `s01_mid_0048.jpg`,  
   `s01_out_0096.jpg`  
   into the repair working set. Do **not** run `repair_s01_thread.py`. Do **not** start from current smeared `s01-repair/f0000.jpg` / `f0048.jpg` / `f0096.jpg`.

2. **Tight masks only.** Author local mask PNGs for (A) dorsal-hand hole + hand-bound thread and (B) the short re-land onto the wrist carve. Keep sleeve, rail, fingers, and uninvolved grain outside the mask. No wine-threshold mask over warm wood/skin.

3. **Restore carved wood.** Clone neighboring **source** grain into mask A. Healed hand must read as wood with seams. A flat smear, gray/brown rectangle, or elevated luma patch is FAIL.

4. **One wrist socket.** Place a single dark oval on the per-frame wrist carve (frame 0 zone ~ native `(615,834)`, `x=608–616, y=831–835`; frames 48/96 on that frame’s carve). Scale to shot 12 grammar (`s12_in_1381.jpg`; prior oval bbox about `21×26` px). Land the thread at the socket **center**.

5. **Continuous join, source thread kept.** Preserve the source clear-air column and hair-adjacent occlusion. Join that run into the wrist socket. No short diagonal stub, no second thread, no bright magenta overlay. Weight 2–3 px. Hue in source/shot-12 oxblood family.

6. **Write stills + QC.** Output `s01-repair/f0000.jpg`, `f0048.jpg`, `f0096.jpg` and `qc/f0000_wrist.png`, `qc/f0048_wrist.png`, `qc/f0096_wrist.png` plus matching head crops. Wrist crops must show socket **and** former hole neighborhood.

7. **Books after plates.** Refresh `DESIGN-BOOK.md`, `PROP-LIST.csv`, `CONT-TRACK.csv` **current_state** only. Prop rules stay: one thread, one wrist socket, no hand hole. Do not claim master fixed.

8. **Log.** Write `artifacts/ova-bari-s01-wrist-thread/BUILD-LOG-design.md` with commands, mask paths, and SELF-CHECK against the acceptance overlay in `DESIGN-REPAIR-PLAN.md` §6. One paint attempt per criterion; second FAIL → stop and escalate.

## Acceptance overlay (SELF-CHECK; QI later)

PASS-intent requires **all** of: single socket on the wrist carve; shot 12 scale/hue/clear-air grammar; continuous join; wood grain restored; no smear; no dual attachment; source occlusion kept.

FAIL-intent if any crop shows smear, dorsal-hand hole, hand-plane socket, undersized socket, short diagonal join, dual thread, or magenta overlay.

## Hard limits

- No mp4/zip/wav write or probe. No extract of frames 0–96 from the polish master.
- No V6 / Seedance. No FLUX / Magnific / any paid image_edit (none of those paths are runnable or authorized). Do not spend credits.
- No recut, no audio, publication closed, formal G8 false.
- Do not invoke engineering-lead. Do not launch Quality Inspector. Do not issue PASS.
- Criterion 4 (every frame 0–96) stays **UNVERIFIED** until extract policy unblocks. Paint only the three source stills named above.
- Production seat is in flight elsewhere — do not spawn a second production seat.

## Deliver

- Repaired stills and QC crops listed in ask 6
- Mask PNGs under `projects/ova-bari-final-polish/assets/images/s01-repair/` (or `qc/`)
- `BUILD-LOG-design.md`
- Updated design books’ current_state only

## Verify

Parent may launch Quality Inspector against BRIEF criteria 2, 3, 5 and the overlay. Design verdict language: **SELF-CHECK — not PASS**.
