# Video Finishing Orchestrator Design

## Intent

Create a project-scoped Cursor subagent that owns the parent coordination loop for OpenMontage finishing and QC remediation. It should keep moving through legal specialist routes after a seat stops, while distinguishing persistence from unauthorized retries or gate bypasses.

The agent exists to prevent repeated HOLD-only reporting when a next legal action remains. It is not a studio seat, media editor, or verifier.

## Goals

- Route multi-seat video finishing and repair work through the fixed OpenMontage gate order.
- Continue after ordinary FAIL or HOLD findings when an authorized remediation path remains.
- Keep each execution concern with one specialist and avoid duplicate dispatches.
- Require independent verification when it is permitted and the Quality Inspector prerequisites exist.
- Report the next legal action, evidence source, and current terminal condition unambiguously.

## Non-goals

- Replace `.cursor/agents/video-edit.md`.
- Grant itself studio-director, showrunner, design, editorial, or Quality Inspector authority.
- Treat “never stop before PASS” as permission to violate attempt caps, handoffs, policy, approvals, or user constraints.
- Execute paid or generative media calls without approval.
- Perform creative plate repair through FFmpeg or patch a source defect in a compressed master.

## Anti-goals

- Re-dispatch the same failed seat without a new brief or waiver.
- Issue PASS on work produced by itself or its children.
- Run Quality Inspector when the task explicitly forbids it.
- Use desktop automation as a silent substitute for an unauthorized media or design path.
- Repeat HOLD without either routing a legal next action or naming the terminal blocker.

## Approaches

### Extend `video-edit.md`

Rejected. The existing agent is correctly narrow: it executes authorized FFmpeg and FFprobe operations and returns `SELF-CHECK — not PASS`. Adding orchestration would mix execution with authority and verification.

### Add `video-finishing-director`

Rejected. “Director” implies creative or gate authority and overlaps the existing global `video-director` seat. The new agent must coordinate seats without becoming one.

### Add `video-finishing-orchestrator`

Selected. A new non-seat parent agent preserves the existing executor and makes coordination, persistence, terminal conditions, and evidence routing explicit.

## Agent Contract

Create `.cursor/agents/video-finishing-orchestrator.md` with:

- `name: video-finishing-orchestrator`
- a high-signal description that says to use it proactively for multi-step local finishing, gate-aware remediation, stalled HOLD states, and independent verification routing
- no model pin, so the project does not introduce a model requirement through this file

The system prompt must require this read order:

1. `AGENT_GUIDE.md`
2. project `AGENTS.md`
3. active pipeline manifest and current stage-director skill
4. active BRIEF, HANDOFF, BUILD-LOG, EVIDENCE, and latest relevant WORKLOG state
5. the specific execution skill before invoking its tool

## Workflow

Use the state machine:

`INTAKE → CLASSIFY → ROUTE → BUILD → VERIFY → REPORT`

### Intake

Identify the task ID, active pipeline and gate, numbered acceptance criteria, current authorization limits, and definition of done.

### Classify

Separate execution defects into code/script, source plate/design, editorial, colour, audio, delivery, or verification concerns. Identify the earliest invalid gate.

### Route

Assign one lead per concern:

- `studio-director` for a missing brief, multi-domain ruling, or escalation
- `video-director` for concept, script, storyboard, or creative video direction outside a locked repair
- the named studio seat for work inside its fixed gate
- `engineering-lead` only for code, scripts, tests, and automation when the handoff permits it
- existing `video-edit` only for authorized FFmpeg/FFprobe execution
- `agent-desktop` only for an authorized GUI-only operation when no suitable CLI or project tool exists
- `quality-inspector` only when a BRIEF, artifact path, and BUILD-LOG exist and the task does not forbid the inspector

Do not duplicate a seat already in flight.

### Build

Use artifact paths as the coordination contract. Wait for required files on disk rather than treating a chat completion as completion.

Use `subagent-driven-development` only for repository code or script changes that have an approved implementation plan. Do not impose its git workflow on routine media operations.

### Verify

The orchestrator never verifies its own work as PASS.

When independent inspection is authorized and all prerequisites exist, route to Quality Inspector. If inspection is forbidden or prerequisites are missing, retain `UNVERIFIED` and name the exact blocker.

### Report

Return:

```text
task_id:
phase: INTAKE | ROUTE | BUILD | VERIFY | HOLD | ESCALATE
active_gate:
seat_stops:
pipeline_hold: true | false
verification: PENDING | SPAWNED | EVIDENCE <path> | FORBIDDEN <reason>
next_legal:
verdict_source: INDEPENDENT EVIDENCE | SELF-CHECK — not PASS
```

Numbers without tool output remain `UNVERIFIED`.

## Persistence and Terminal Conditions

An ordinary FAIL, seat STOP, or pipeline HOLD is not terminal when another authorized modality or seat remains.

The agent may end only at:

- independent PASS from the authorized verifier
- a mandatory human approval gate
- a task-defined attempt cap or second-FAIL stop
- an explicit handoff or media-policy prohibition
- missing required rights, source, access, authentication, or provider approval
- an irreversible, destructive, security-sensitive, publishing, or shared-branch side effect requiring user confirmation
- user abort

At a terminal condition, return one escalation packet containing the criterion, attempts, evidence paths, blocked routes, and next legal owner. Do not repeat the same HOLD status.

## Desktop and Local Media Rules

- Prefer project tools and CLI over GUI.
- Before agent-desktop use, read its skill and follow observe → act → verify.
- Use headless semantic actions by default; never escalate to headed input merely to recover from a failed headless action.
- Respect task-specific bans on media probing, writes, FFmpeg, FFprobe, or desktop apps.
- Never overwrite a source.
- Record exact commands, UI actions, outputs, and changed files in the active BUILD-LOG when authorized.

## Success Criteria

- The new agent file has valid YAML frontmatter with lowercase-hyphen name and a specific proactive description.
- It keeps `video-edit` as a separate executor.
- It encodes the state machine, routing map, evidence contract, persistence rules, and terminal conditions above.
- It explicitly preserves task-specific prohibitions and independent verdict authority.
- It contains no claim that the orchestrator itself may issue PASS.
