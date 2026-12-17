# ROUTING — studio-director (invocation stack 2026-12-17T16:02:00Z)

**Task IDs:** `ova-bari-video-finishing`, `ova-bari-g12-verdict`, `ova-bari-s01-wrist-thread`  
**Project:** `projects/ova-bari-final-polish`  
**Branch:** `cursor/ova-bari-final-polish`  
**Verdict language:** SELF-CHECK — not PASS  
**Seat:** studio-director — routing only; no media probe/write; no QI; no production spawn

## Author invocations classified

### This message (verbatim stack)

| Invocation | Classification | Authorized now? |
|------------|----------------|-----------------|
| `/studio-director` | MV gate routing for finishing ask | **Yes** — this document only |
| `/swarm-orchestration` (×2) | Parallel production mesh | **No** — G0/G0.5 BLOCKED; hooks gap; write ban; s01 repair FAIL |
| `/executing-plans` | Superpowers plan runner | **Repo code plan only** — see **executing-plans ruling** below; **does not** authorize OVA BARI media finish |
| `/video-edit` | Local FFmpeg/FFprobe executor | **No** — task policy blocks mp4/wav/zip; no gate-legal HANDOFF for delivery writes |

### Earlier session stack (no G0/G0.5 fields supplied; diagnosing intake unanswered)

| Invocation | Classification | Authorized now? |
|------------|----------------|-----------------|
| `/using-superpowers` | Skill discipline | Acknowledged — does not bypass gates or write policy |
| `/video-finishing` (×2) | Magnific + segment finish **documentation** | **No** BUILD — criteria 1–4, 7 blocked |
| `/openai-developers-agents` | ElevenLabs/voice agents platform | **Out of scope** unless separate voice-agent task |
| `/cameraman` | ORCH-C shot 01 wrist | **No new spawn** — `EVIDENCE-cameraman.md` frozen **G3 HOLD**; optional **human plate painter** only under s01 HANDOFF |
| `/architect-branches-versions-merge` | Git/branch workflow skill | **Out of scope** for MV finish unless explicit merge/ADR task |
| `/architect-agent-memory` | Agent memory patterns | **Out of scope** for MV finish |
| `/diagnosing-superpowers` | Diagnostic skill | **DEFERRED** — intake question unanswered; **do not diagnose** this turn |
| `video-finishing-orchestrator` (agent, parent seat) | Non-seat finish coordinator | **No run** — G0/G0.5 + write policy + s01 block finishing chain |

## executing-plans ruling

| Question | Answer |
|----------|--------|
| What does `/executing-plans` attach to here? | Primary visible plan: `docs/superpowers/plans/2026-12-17-video-finishing-orchestrator.md` |
| Is Task 1 **already landed**? | **Yes** — `.cursor/agents/video-finishing-orchestrator.md` exists on disk with full contract (INTAKE→REPORT, QI prerequisites, write bans). Parent cited commit `1f902e1 add video finishing orchestrator agent`. |
| Are plan checkboxes stale? | **Yes** — plan still shows `- [ ]` for Steps 1–5; treat as **tracking debt**, not evidence that the agent file is missing. |
| Is `/executing-plans` a request to **re-implement** that plan? | **No** — unless author opens a new **engineering-lead** task to run remaining plan steps (static verify, plan checkbox hygiene, follow-on tasks). Studio-director **does not** implement code. |
| Does `/executing-plans` authorize orchestrator **media** work on Ով ա բարի? | **No** — orchestrator agent presence ≠ gate clearance. Finishing orchestration **BLOCKED** at G0/G0.5 and studio mp4/wav/zip policy. |
| Remaining **legal** work from that plan | Optional **engineering** pass: run plan Step 3 Python contract assert, confirm diff scope, update plan checkboxes — **not** blocking author G0/G0.5. |

## Disk re-verify (this pass)

| Check | Result |
|-------|--------|
| `~/.cursor/mcp.json` Magnific | **Absent** — servers: logic-pro, ace-studio, audio-mixing-mastering, local-fleet only |
| G0 showrunner BRIEF | **BLOCKED** — five author fields MISSING (`projects/ova-bari-final-polish/artifacts/showrunner/BRIEF.md`) |
| G0.5 RIGHTS | **BLOCKED** — OPEN/UNVERIFIED rows (`G0.5-RIGHTS.md`) |
| Polish MP4 | **PREVIEW ONLY** — not verified final (`ova-bari-g12-verdict/BRIEF.md`) |
| Shot 01 wrist | **G3 HOLD** — repair **NOT ACCEPTED** (`EVIDENCE-cameraman.md`) |
| Showrunner BUILD-LOG | Intake recorded; finishing **HELD** (`BUILD-LOG-showrunner.md`) |

## Gate table (macro)

| Gate | State | Notes |
|------|--------|------|
| G0 BRIEF | **BLOCKED** | WANT, OBSTACLE, A→B, budget class, day count not author-supplied |
| G0.5 RIGHTS | **BLOCKED** | Sync, master-use, likeness, AI distribution, publication OPEN/UNVERIFIED |
| G1 TREATMENT | **LEGACY ASTRA** | Does not close current G0 intake |
| G1r | **UNVERIFIED** | No fresh red-team record this pass |
| G2 MUSIC | **OPEN** | WAV not author-locked as final; BEATGRID chain not re-opened for verified delivery |
| G3 CINEMATOGRAPHY | **HOLD** | Shot 01 wrist target defined; repair FAIL-intent |
| G4 BOARD | **OPEN** | ANIMATIC / author G4 not closed |
| G5–G5e | **MIXED** | s01 design STOP; production elsewhere — no second seat |
| G6 EDITORIAL | **BLOCKED** | Hero 16.602 s / 147.833 s recut not authorized (G0/G0.5 + writes) |
| G7 | **NOT ROUTED** | Downstream |
| G8 PICTURE LOCK | **false** | Formal lock false; s01 exception was stills only |
| G9 SOUND | **OUT OF SCOPE** this stack | No audio-touch HANDOFF |
| G10 COLOUR | **BLOCKED** | No delivery-grade G10 on polish MP4 as lock |
| G11 QC | **OPEN** | s01 remediation incomplete |
| G12 SIGN-OFF | **CLOSED** | No verified final; QI not authorized from studio-director |

## Per-seat authorization summary

| Seat / tool path | May start now? |
|------------------|----------------|
| showrunner | **Intake markdown only** (G0/G0.5) — already HANDOFF; awaits author text |
| human plate painter (external) | **Parallel optional** — s01 scope only |
| swarm production mesh | **No** |
| video-edit | **No** |
| video-finishing (Magnific skill) | **No** |
| video-finishing-orchestrator | **No** |
| editorial / colour-finishing / music-sound build | **No** |
| cameraman (new work) | **No** |
| engineering (s01 repair script) | **No** — second-FAIL stop |
| design (second paint) | **No** |
| Magnific MCP wiring | **Parent/engineering tooling** — parallel; criterion 3 only |
| Quality Inspector | **Not invoked** — forbidden from this seat |

## Single next legal action (unchanged)

**Author → showrunner:** supply G0 fields and G0.5 signed rights with evidence paths (`artifacts/ova-bari-video-finishing/HANDOFF-showrunner.md`). **Parallel only:** human plate painter for shot 01 (`artifacts/ova-bari-g12-verdict/HANDOFF-human-plate-painter.md`). **`/executing-plans` does not replace this step.** Do not label polish MP4 verified final. Do not spawn swarm, video-edit, or finishing-orchestrator media runs until G0, G0.5, write policy, and s01 path are addressed per `artifacts/ova-bari-video-finishing/BRIEF.md`.

## Parent return tuple

```
swarm_may_start: no
video_edit_may_start: no
video_finishing_may_start: no
executing_plans: landed_agent_file; plan_checkboxes_stale; no_media_authorization
unblocked_seats: showrunner intake (markdown) + optional human plate painter (s01)
verdict_source: SELF-CHECK — not PASS
```