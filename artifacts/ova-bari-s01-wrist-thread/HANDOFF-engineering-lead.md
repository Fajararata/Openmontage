# HANDOFF → engineering-lead

**Task ID:** `ova-bari-s01-wrist-thread`  
**Contract:** `artifacts/ova-bari-s01-wrist-thread/BRIEF.md`  
**Blocked until:** Cameraman EVIDENCE defines wrist anchor (HANDOFF-cameraman).

## Ask

Fix `projects/ova-bari-final-polish/assets/images/s01-repair/repair_s01_thread.py` so that:

- Hand false-hole is located only for **inpaint/removal**, not as thread path endpoint.
- Wine thread is traced from top of frame into **left wrist joint** per cameraman coordinates (not fixed −22/−24 px from hand hole if inadequate).
- Regenerate `f0000.jpg`, `f0048.jpg`, `f0096.jpg` and `qc/*_wrist.png` until criteria 2–5 in BRIEF are met on inspection.

## Hard limits

- No mp4/zip/wav write; no ffmpeg frame extract from polish mp4.
- No V6 / Seedance generate.
- One fix attempt per BRIEF criterion; second FAIL → escalate to studio-director.

## Deliver

- `artifacts/ova-bari-s01-wrist-thread/BUILD-LOG.md` (commands run, files written)
- Updated stills under `s01-repair/`

## Verify

Quality Inspector after BUILD-LOG exists: `$HOME/.cursor/agents/quality-inspector.md` against BRIEF criteria 2–5.