# BRIEF — Does a fully verified final master exist? (OVA BARI polish)

**Task ID:** `ova-bari-g12-verdict`  
**Project:** `projects/ova-bari-final-polish`  
**Studio director:** routing only — no PASS, no media write  
**Date:** 2026-12-17

## Question

Whether Hollywood gate order G0 → G12 permits calling any on-disk file the **fully verified final master**, and which file may **not** be presented as that version.

**Explicitly not verified final (watchable only):**

- `projects/ova-bari-final-polish/renders/OVA-BARI-POLISH-1080p.mp4`
- `projects/ova-bari-final-polish/renders/OVA-BARI-POLISH-4K.mp4`

## Acceptance criteria (decision commands)

| # | Criterion | Pass requires | Decision command / evidence |
|---|-----------|---------------|-----------------------------|
| 1 | G0 BRIEF complete | WANT, OBSTACLE, A→B, budget class, day count recorded in showrunner BRIEF without inference; author attested | Human-supplied fields in `projects/ova-bari-final-polish/artifacts/showrunner/BRIEF.md` + `APPROVALS.md` row |
| 2 | G0.5 rights closed | Sync, master-use, likeness/source-generation rows signed; publication policy stated | `projects/ova-bari-final-polish/artifacts/G0.5-RIGHTS.md` + `APPROVALS.md` |
| 3 | G2 music lock | Final MASTER provenance; -14.0 LUFS ±0.5; TP ≤ -1.0 dBTP; mono; BEATGRID from THIS master | Authorized meter logs + `artifacts/g2/BEATGRID.csv` provenance |
| 4 | G4 board lock | Timed G4; ANIMATIC on master screened or waiver with hash | `APPROVALS.md`; `ANIMATIC.mp4` or signed waiver |
| 5 | G6 assembly | Every cut cites BEATGRID; shot 01 not uncited silence before first grid hit | `projects/ova-bari-final-polish/artifacts/editorial/ASL-TABLE.csv` vs `artifacts/g2/BEATGRID.csv` first row `t_s=16.602` |
| 6 | G8 picture lock | Timed G1 + G4 + G8 in APPROVALS | `projects/ova-bari-final-polish/artifacts/APPROVALS.md` |
| 7 | G10 colour lock | ACEScct; one show LUT; CDL; skin ΔE ≤ 3 on deliverable | `colour-finishing` LUT/CDL/SKIN artifacts on **delivery** master, not repair sidecar only |
| 8 | G11 QC | ffprobe pasted; sha256 MANIFEST; flash ≤3 Hz; 9:16 from EDL-VERT; captions or waiver; AI-tells if applicable | `qc-g11/*`, `MANIFEST.md`, `EDL-VERT.xml` execution |
| 9 | G12 sign-off | Showrunner SIGN-OFF after independent QI PASS on candidate master | `showrunner/SIGN-OFF.md` + QI `EVIDENCE` PASS |
| 10 | Shot 01 repair | BRIEF criteria 2–5 pass or repair held; no unauthorized loops | `artifacts/ova-bari-s01-wrist-thread/EVIDENCE.md`, `ROUTING-studio-director.md` |
| 11 | Author does not accept polish MP4 as verified final | Compose checkpoint remains open; no author watch/listen sign-off as final | `checkpoint_compose.json`, `APPROVALS.md` author watch row |

Criterion 11 fails today if any stakeholder presents polish MP4 as the verified final.

## Current self-check summary (not PASS)

All criteria **1–10 FAIL or UNVERIFIED** as of evidence under `projects/ova-bari-final-polish/artifacts/` and `artifacts/ova-bari-s01-wrist-thread/`. Criterion **11** is the author’s standing demand.

## Single next legal action (gate order)

**Author → showrunner:** supply G0 fields and G0.5 signed rights rows (see `HANDOFF-showrunner-g0-g05.md`). No downstream seat may advance verified-final work until G0 and G0.5 are recorded.

Parallel (does not clear G12): **human plate painter** for shot 01 only (see `HANDOFF-human-plate-painter.md`).

## Seats not authorized without new BRIEF

- Second/third `repair_s01_thread.py` run  
- Second design `paint_s01_source_plates.py` pass  
- Editorial master splice / recut for G6 without G8 scope change + author authorization  
- Colour finish on polish MP4 as G10/G11 lock  
- Quality Inspector PASS before criteria 1–8 evidenced  
- Presenting `OVA-BARI-POLISH-*` as verified final