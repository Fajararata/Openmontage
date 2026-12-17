# EVIDENCE — studio-director gate verdict (OVA BARI verified final)

**Seat:** studio-director  
**Task ID:** `ova-bari-g12-verdict`  
**Timestamp:** 2026-12-17  
**Verdict:** SELF-CHECK — not PASS (orchestration only; not Quality Inspector)

## Question answered

**Does a fully verified final master exist?** **No.**

## Watchable vs verified

| File | Role | Verified final? |
|------|------|-----------------|
| `renders/OVA-BARI-POLISH-1080p.mp4` | Polish encode; container/loudness in `FINAL-CHECK.md` | **No** — compose approval open; G6/G10/G12 open |
| `renders/OVA-BARI-POLISH-4K.mp4` | Polish encode | **No** — same |
| ASTRA R02 locks | Picture-lock lineage | **Technical** work master; formal G8 **false** per `APPROVALS.md` |

No seat evidence accepts polish MP4 as G12 verified final.

## Gate blocker table (evidence paths)

| Gate | Status | Primary evidence |
|------|--------|------------------|
| G0 | BLOCKED | `showrunner/BRIEF.md`, `showrunner/SIGN-OFF.md` — missing G0 fields |
| G0.5 | BLOCKED | `G0.5-RIGHTS.md` — OPEN rows |
| G1 | UNVERIFIED lock | `g1-g4-director/EVIDENCE.md` |
| G1r | Written, not lock | `REDTEAM-G1.md` |
| G2 | BLOCKED | `music-sound-s01-repair/EVIDENCE.md` |
| G3 | No project G3 pair | — |
| G4 | BLOCKED | No `ANIMATIC.mp4`; G4 OPEN in `APPROVALS.md` |
| G5 | N/A live; G5e BLOCKED | `SAFETY.md`, `g5e-production/EVIDENCE.md` |
| G6 | FAIL | `editorial/EVIDENCE.md`, `ASL-TABLE.csv` shot 01 `0–4.042s` START; grid at `16.602s` in `g2/BEATGRID.csv` |
| G7 | NOT READY | `editorial/EVIDENCE.md` |
| G8 | BLOCKED | `APPROVALS.md` formal picture lock false |
| G9 | BLOCKED | `music-sound-s01-repair/EVIDENCE.md` |
| G10 | NOT OPEN / no LUT | `colour-finishing-s01-repair/LUT-REPORT.md` |
| G11 | NOT REACHED | `EDL-VERT.xml` no 9:16 edit; captions absent in `qc-g11/FLASH-QC.md` |
| G12 | WITHHELD | `showrunner/SIGN-OFF.md` |

## Shot 01 thread

`artifacts/ova-bari-s01-wrist-thread/ROUTING-studio-director.md` — engineering STOP, design STOP; human paint or hold.

## Routing emitted this session

- `artifacts/ova-bari-g12-verdict/BRIEF.md`  
- `artifacts/ova-bari-g12-verdict/HANDOFF-showrunner-g0-g05.md`  
- `artifacts/ova-bari-g12-verdict/HANDOFF-human-plate-painter.md`  

**Not spawned:** editorial, colour-finishing, music-sound build, quality-inspector (criteria 1–8 not met for final master path).

## Single next legal action

Author completes **G0 + G0.5 intake** via showrunner HANDOFF. Parallel optional: **human plate painter** HANDOFF.

## Would fail

- Labeling `OVA-BARI-POLISH-*` as verified final  
- Routing G10/G11 on polish MP4 while G6 FAIL and G10 LUT absent  
- Studio-director issuing PASS