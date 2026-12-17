# BRIEF — Video finishing + Magnific plugin path (Ո՞վ ա բարի)

**Task ID:** `ova-bari-video-finishing`  
**Project:** `projects/ova-bari-final-polish`  
**Branch:** `cursor/ova-bari-final-polish`  
**Studio director:** routing only — no PASS, no media write, no shell  
**Date:** 2026-12-17  
**Prior verdict chain:** `artifacts/ova-bari-g12-verdict/BRIEF.md` (criteria still binding)

## Ask (classified)

Author invoked `/video-finishing`, `/studio-director`, `/using-superpowers`, `/add-plugin` to advance polish toward a verified final. This is **not trivial** (gates, rights, policy blocks, external MCP, delivery masters).

## Creative targets still unrendered (author-approved intent, not PASS)

- Recut so hero lands on **16.602 s** BEATGRID hit; **runtime 147.833 s** unchanged.
- **Stronger show grade** (G10: one show LUT, ACEScct path).
- **Shot 01 wrist repair:** FAIL — needs **human plate painter** (`artifacts/ova-bari-g12-verdict/HANDOFF-human-plate-painter.md`).

## Watchable previews — not verified final

| Asset | Parent-measured size | Note |
|-------|----------------------|------|
| `renders/OVA-BARI-POLISH-1080p.mp4` | 181923068 bytes (~174 MB) | Under Magnific **200 MB** upload cap; still **not** G12-verified |
| `renders/OVA-BARI-POLISH-4K.mp4` | 993481685 bytes (~947 MB) | **Exceeds** 200 MB Magnific cap without segmenting or proxy |
| ASTRA 1080p / 4K | 235975147 / 1154944525 bytes | Reference only unless newly scoped |

Sync WAV (parent-measured, author **not** locked as final): 48 kHz 24-bit, 147.83 s, sha256 `4e9c0857881b6d4def56495220291fad3757e9394e570841cc1cc22a2d0dd6cc`, **-14.04 LUFS**, **TP -1.96 dBTP** (TP over -1.0 until re-master), mono check pass.

## Hard blocks today (do not invent away)

| Block | Status |
|-------|--------|
| G0 | **BLOCKED** — WANT, OBSTACLE, A→B, budget class, day count not author-supplied; “go” did not close G0 |
| G0.5 | **BLOCKED** — sync, master-use, source-generation, likeness open; minors unverified |
| Magnific MCP | **Absent** from tool catalog; `~/.cursor/mcp.json` has logic-pro, ace-studio, audio-mixing-mastering, local-fleet only |
| Studio media write | **Blocked** — mp4 / wav / zip write probe rejected by policy |
| Verified final master | **None** — do not label polish or ASTRA MP4 as verified final |

## Acceptance criteria (this finishing request)

Each criterion names the decision authority. Numbers from parent session are **parent-measured**, not studio-director PASS.

| # | Criterion | Pass requires | Decision command / evidence |
|---|-----------|---------------|------------------------------|
| 1 | G0 recorded | Author-attested WANT, OBSTACLE, A→B, budget class (S/M/L), day count in showrunner BRIEF + APPROVALS row | Human text → `projects/ova-bari-final-polish/artifacts/showrunner/BRIEF.md` |
| 2 | G0.5 rights closed | Sync, master-use (exact WAV name), likeness, source-generation/AI distribution, publication intent signed | `G0.5-RIGHTS.md` + `APPROVALS.md` |
| 3 | Magnific connected | Magnific MCP server in `~/.cursor/mcp.json` with valid credentials; tools discoverable in agent catalog | Parent `GetDynamicTools` lists magnific namespace OR documented health check |
| 4 | Write policy for delivery | Authorized path to write candidate masters (mp4/wav/zip) or signed studio waiver for a named build seat | Policy probe PASS or waiver in `APPROVALS.md` |
| 5 | G2 music lock | Author locks sync WAV as final; TP ≤ -1.0 dBTP; -14.0 LUFS ±0.5; BEATGRID from **this** master | Meter logs + `artifacts/g2/BEATGRID.csv` provenance |
| 6 | G6 editorial | Hero on 16.602 s hit; duration 147.833 s; cuts cite BEATGRID; shot 01 pre-grid rule satisfied or deviation filed | `ASL-TABLE.csv` vs BEATGRID; new assembly hash |
| 7 | Shot 01 repair | Human plate painter PASS on source plates OR formal hold/waiver in BRIEF | `artifacts/ova-bari-s01-wrist-thread/EVIDENCE.md` or waiver |
| 8 | G10 colour | Stronger show grade on **delivery** master: ACEScct, one show LUT, CDL, skin ΔE ≤ 3 | colour-finishing artifacts on delivery asset |
| 9 | Magnific / finishing ops feasible | 1080p full upload ≤200 MB; color/Magnific **20 s** segments planned for long-form; 4K uses proxy or segment strategy | Build plan doc + segment list |
| 10 | G11 QC + G12 | ffprobe, MANIFEST sha256, flash ≤3 Hz, 9:16, captions/waiver, AI-tells if applicable | `qc-g11/*`, `MANIFEST.md` |
| 11 | Independent verify | Quality Inspector PASS on candidate master | `quality-inspector` EVIDENCE PASS |
| 12 | No false final label | Polish MP4 not presented as verified final until criterion 11 | Author + APPROVALS |

**Criteria 1–4, 7 fail or block today.** Criteria 3 alone does **not** unblock 4–12.

## `/add-plugin` — what it can and cannot do

**Can unblock (prerequisite only):** registration of **Magnific MCP** (server command, env API key, Cursor reload) so finishing **tools exist** in catalog.

**Still blocks finishing after Magnific is connected:**

- G0 and G0.5 until author signs intake.
- Studio **mp4/wav/zip write ban** until policy or waiver — colour-finishing, editorial, and video-edit must not write masters while forbidden.
- G6 recut + G10 grade **not built**; hero hit and runtime fixes unrendered.
- Shot 01 wrist **FAIL** — Magnific does not replace human plate painter scope without new BRIEF.
- **4K polish** over Magnific upload cap; **~148 s** runtime over **20 s** color-tool cap — requires segment/proxy workflow before cloud finish.
- Sync WAV **not author-locked**; TP **-1.96 dBTP** fails G2 target until re-master.
- No G8 picture lock, G11 QC, G12 sign-off, or QI PASS.

## Seats **not** authorized now

- **colour-finishing** — G10 delivery write / grade lock while G0/G0.5 blocked and media writes forbidden.
- **editorial** — G6 master recut/splice while G0/G0.5 blocked and writes forbidden.
- **video-edit** — FFmpeg delivery while policy blocks mp4/wav/zip.
- **showrunner G12 sign-off** — until criteria 1–11 evidenced.
- **Quality Inspector PASS** — until BRIEF artifacts and BUILD-LOG exist for a **named candidate master**.

## Single next legal action (gate order)

**Author → showrunner:** supply G0 fields and G0.5 signed rights (contract: `HANDOFF-showrunner.md`). Parallel only: **human plate painter** for shot 01 (`HANDOFF-human-plate-painter.md`). `/add-plugin` for Magnific is **parallel tooling** by author/parent — does not replace criterion 1.