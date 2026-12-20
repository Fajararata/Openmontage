# BRIEF — Video finishing + Magnific plugin path (Ո՞վ ա բարի)

**Task ID:** `ova-bari-video-finishing`  
**Project:** `projects/ova-bari-final-polish`  
**Branch:** `cursor/ova-bari-final-polish`  
**Studio director:** routing only — no PASS, no media write, no shell  
**Date:** 2026-12-17  
**Prior verdict chain:** `artifacts/ova-bari-g12-verdict/BRIEF.md` (criteria still binding)

## Ask (classified)

Author invoked a **stack** in one message: `/swarm-orchestration`, `/video-finishing` (×2), `/using-superpowers`, `/autopilot`, `/video-edit`, `/studio-director`, `/agents`, `/video-director`. All are routed under the **fixed music-video gate order** (G0 → G0.5 → G1 … G12) for **Ո՞վ ա բարի** on `cursor/ova-bari-final-polish`. This is **not trivial** (gates, rights, policy blocks, swarm tooling gap, Magnific absent, delivery masters).

**Class:** five-stage — INTAKE blocked at G0/G0.5; BUILD/VERIFY for delivery masters **not authorized** today.

### Skill / slash routing (this message)

| Invocation | Role in this task | Authorized now? |
|------------|-------------------|-----------------|
| `/studio-director` | Orchestration — this pass | Yes (routing only) |
| `/swarm-orchestration` | Parallel production mesh | **No** — see swarm ruling; hooks not present |
| `/video-finishing` | Magnific cloud pipeline (metadata → cut ≤20 s → grade → upscale → deliver) | **No** — G0/G0.5, Magnific MCP, writes blocked; **plan only** below |
| `/video-edit` | Local ffprobe/ffmpeg | **No** — studio mp4/wav/zip write ban; gate seats **video-edit** / **editorial** not handed off |
| `/video-director` | Concept/edit **outside** gate order | **Deferred** — MV inside gate order; lead remains **showrunner** until G0/G0.5; video-director does not replace G0 intake |
| `video-finishing-orchestrator` (parent seat) | Multi-step finishing + QC remediation when gates allow | **No** — parent may spawn **after** criteria 1–2 + write policy; not before showrunner intake |
| `/autopilot` | PR merge-ready loop (`gh pr`) | **Out of scope** — no PR merge task in this finishing ask |
| `/agents` | ElevenLabs voice agents platform | **Out of scope** — unless author scopes a separate voice-agent deliverable |
| `/using-superpowers` | Skill discipline | Acknowledged — finishing skills **document** future BUILD; they do not bypass blocks |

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

Sync WAV (parent-measured, author **not** locked as final): 48 kHz 24-bit, 147.83 s, sha256 `4e9c0857881b6d4def56495220291fad3757e9394e570841cc1cc22a2d0dd6cc`, **-14.04 LUFS**, **TP -1.96 dBTP** (TP ≤ -1.0 dBTP per D12 — **parent-measured compliant**; G2 still **unlocked** until author locks this WAV as final), mono check pass.

## Hard blocks today (do not invent away)

| Block | Status |
|-------|--------|
| G0 | **BLOCKED** — WANT, OBSTACLE, A→B and budget class `S` are recorded; day count is still missing; a disk day-count mark of 3 was not accepted |
| G0.5 | **BLOCKED** — author text `G0.5` names the gate; path and waiver word still absent; later disk SIGNED marks were not accepted |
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
| 5 | G2 music lock | Author **locks** sync WAV as final master; -14.0 LUFS ±0.5; BEATGRID from **this** master (TP -1.96 dBTP parent-measured — does **not** block peak rule; lock is the gate) | Author attestation + meter logs + `artifacts/g2/BEATGRID.csv` provenance |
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
- Sync WAV **not author-locked** (G2 unlock is **lock**, not TP — parent TP -1.96 dBTP is within ≤ -1.0 dBTP ceiling).
- No G8 picture lock, G11 QC, G12 sign-off, or QI PASS.

## `/swarm-orchestration` — ruling (this invocation)

| Question | Ruling |
|----------|--------|
| May swarm spawn **parallel production seats** now (editorial, colour-finishing, video-edit, music-sound build, etc.)? | **No** |
| Why | G0 and G0.5 **BLOCKED**; gate order is **fixed** — no mesh may skip intake/rights or advance G2–G12 builds while blocked; studio policy forbids **mp4/wav/zip** writes; shot 01 wrist repair **FAIL** (human plate painter only). |
| Is swarm **initialized** because skill was invoked? | **No** — parent checked `npx agentic-flow` v3.5.5; `hooks swarm-init`, `hooks agent-spawn`, and `hooks task-orchestrate` are **absent** from hooks help. Available hooks include `route`, federation, workers. Missing skill commands are **not** evidence of a running swarm. |
| What parallelism **is** legal now | (1) **showrunner** markdown intake G0/G0.5 only; (2) **human plate painter** shot 01 in parallel; (3) author/parent **Magnific MCP** wiring (`/add-plugin`) — tooling only, criterion 3. |
| May swarm route seats **after** G0+G0.5? | Only when showrunner issues a new HANDOFF following gate order, write policy (criterion 4) is clear, and orchestration tooling actually exists — not today. |

## Deferred Magnific pipeline (`/video-finishing` skill — BUILD when criteria 1–4+7 pass)

**Not executable today.** When authorized, order on **delivery** master (after G6 recut + G8 lock), per `video-finishing` skill:

1. **Read source** — `video_metadata` on polish candidate; confirm duration **147.833 s**, fps, audio.
2. **Segment** — `video_cut` (free) into **≤20 s** parts for `video_color_grade` / `video_color_transfer` (200 MB cap: 1080p polish ~174 MB whole-file OK for upload; 4K ~947 MB requires proxy or segment strategy).
3. **Content fixes** — shot 01 wrist via **human plate painter** first; only then optional `video_modify` with preservation list (no likeness swaps without G0.5).
4. **Edit** — hero **16.602 s** hit is **G6 editorial** (timeline/BEATGRID), not Magnific substitute.
5. **Grade** — `video_luts_list` → `video_color_grade` (stronger show LUT + intensity); frame check via `video_extract_frames` before upscale; match cuts per skill.
6. **Upscale** — `video_upscale` last; `simulate_cost` once per segment; 4K via `topaz` / `magnific_precision` per shot approval.
7. **9:16** — separate edit (D12); `video_crop` if in catalog else approved reframe path.
8. **Deliver** — `creations_deliver` (e.g. `prores_422hq` editorial, `h264` review) only after all steps complete; provenance in reply.

Local **`/video-edit`** (ffmpeg) remains **secondary** to gate seats and write policy — concat/trim proxies only when criterion 4 allows and HANDOFF names paths.

## Seats **not** authorized now

- **colour-finishing** — G10 delivery write / grade lock while G0/G0.5 blocked and media writes forbidden.
- **editorial** — G6 master recut/splice while G0/G0.5 blocked and writes forbidden.
- **video-edit** — FFmpeg delivery while policy blocks mp4/wav/zip.
- **music-sound** — G2 BEATGRID lock build until G0/G0.5 closed and author locks WAV (intake may **document** parent-measured meters only).
- **director / cinematography / production / design** — no G1+ seats until G0/G0.5 recorded.
- **Swarm mesh of production seats** — forbidden until criteria 1–2 pass and gate-order HANDOFFs exist.
- **video-director** — no parallel creative chain that skips G0/G0.5 or presents polish MP4 as final.
- **video-finishing-orchestrator** (parent) — no multi-step finish run until intake + rights + write path documented by showrunner.
- **showrunner G12 sign-off** — until criteria 1–11 evidenced.
- **Quality Inspector PASS** — until BRIEF artifacts and BUILD-LOG exist for a **named candidate master**.

## Video finishing may start?

**No.** Finishing (G6 recut, G10 grade, Magnific segments, delivery writes, G11–G12) stays **held** until at minimum criteria **1, 2, 4, 7** and author WAV lock for G2 chain — see HANDOFF.

## Single next legal action (gate order)

**Author → showrunner:** supply G0 fields and G0.5 signed rights (contract: `HANDOFF-showrunner.md`). Parallel only: **human plate painter** for shot 01 (`artifacts/ova-bari-g12-verdict/HANDOFF-human-plate-painter.md`). `/add-plugin` for Magnific is **parallel tooling** by author/parent — does not replace criterion 1. **Do not** run `/swarm-orchestration` as a substitute for G0/G0.5 or as authorization to render masters.