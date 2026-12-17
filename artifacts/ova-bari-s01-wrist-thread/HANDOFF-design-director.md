# HANDOFF → design-director

**Task ID:** `ova-bari-s01-wrist-thread`  
**Contract:** `artifacts/ova-bari-s01-wrist-thread/BRIEF.md` (criteria 2–5 remain open)  
**Routing:** `artifacts/ova-bari-s01-wrist-thread/ROUTING-studio-director.md`  
**Frozen reference:** `artifacts/ova-bari-s01-wrist-thread/EVIDENCE-cameraman.md`

## Context

Engineering-lead completed two repair attempts (`BUILD-LOG.md`). Criteria **2, 3, 5** are **second-FAIL**. Studio-director **stopped** further `repair_s01_thread.py` iteration. Current outputs:

- `projects/ova-bari-final-polish/assets/images/s01-repair/f0000.jpg`, `f0048.jpg`, `f0096.jpg`
- `projects/ova-bari-final-polish/assets/images/s01-repair/qc/f0000_wrist.png`, `f0048_wrist.png`, `f0096_wrist.png`

Visual SELF-CHECK (parent + studio-director): large smeared inpaint on wrist/hand, short diagonal join, small socket; not accepted continuity.

Measured (parent): post-repair hole neighborhood elevated luma (~64) vs source hole (~19); not invisible integration.

## Ask

1. **Repair modality** — Choose the next production path that is **not** a third engineering script loop (e.g. tight manual masks, per-frame plate paint, FLUX.2 i2i with preservation prompts, or hybrid). Name tools and who executes (may require a **new** HANDOFF to a build seat, not engineering-lead respawn).
2. **Acceptance overlay** — Document pass/fail visual for wrist QC: single socket on carve line `(~615,834)` zone per cameraman; shot 12 socket **grammar** (scale, hue, clear-air thread); **forbid** smear patches and dual attachment reads.
3. **PROP/DESIGN continuity** — Update or append `DESIGN-BOOK.md` / `PROP-LIST.csv` only if modality changes prop rules; do not claim master fixed.
4. **Hand back** — Either publish `HANDOFF-<build-seat>.md` with numbered criteria, or recommend **user hold** if no automated path meets G11 without mp4 extract.

## Hard limits

- No mp4/zip/wav write or probe.
- No V6/Seedance.
- No recut, no audio.
- Formal G8 false; publication closed.
- Do not invoke engineering-lead for attempt 3 on the same script iteration track.

## Deliver

- `artifacts/ova-bari-s01-wrist-thread/DESIGN-REPAIR-PLAN.md` (modality + acceptance + next seat)
- Optional: annotated reference still paths under `artifacts/ova-bari-s01-wrist-thread/` (PNGs only)

## Verify

Parent may launch Quality Inspector separately; design-director does not issue PASS.