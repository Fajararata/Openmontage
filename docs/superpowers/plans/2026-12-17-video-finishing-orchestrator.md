# Video Finishing Orchestrator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add one project-scoped Cursor subagent that persistently coordinates authorized OpenMontage finishing and QC remediation without absorbing execution-seat or verifier authority.

**Architecture:** Keep `.cursor/agents/video-edit.md` as the atomic local-media executor. Add `.cursor/agents/video-finishing-orchestrator.md` as a non-seat parent state machine that reads current governance and artifacts, routes one specialist per concern, and terminates only at independent verification or a named legal blocker.

**Tech Stack:** Cursor custom-agent Markdown, YAML frontmatter, OpenMontage pipeline and studio artifact contracts.

**Spec:** `docs/superpowers/specs/2026-12-17-video-finishing-orchestrator-design.md`

## Global Constraints

- Read `AGENT_GUIDE.md` before any action.
- Gate order remains `G0 G0.5 G1 G1r G2-G12`.
- Keep `.cursor/agents/video-edit.md` as a separate executor.
- The new agent is not a studio seat and may not issue PASS on work it or its children produced.
- Task-specific HANDOFF restrictions, attempt caps, media-policy limits, and explicit prohibitions override general persistence.
- Quality Inspector may be routed only when BRIEF, artifact path, and BUILD-LOG exist and the task does not forbid it.
- `subagent-driven-development` applies only to approved repository code or script plans, not routine media operations.
- `agent-desktop` applies only to authorized GUI-only operations when no suitable CLI or project tool exists.
- A number without tool output is `UNVERIFIED`.

## Review Focus

- A seat STOP with another authorized modality available must route onward rather than become a repeated HOLD.
- A task that explicitly forbids Quality Inspector must report verification as forbidden rather than dispatch it.
- A task that forbids FFmpeg, FFprobe, media writes, or desktop apps must not be bypassed through another tool.
- A task-defined second-FAIL or attempt cap must terminate that criterion without silently weakening it.
- An orchestrator-produced candidate must remain `SELF-CHECK — not PASS` until independent evidence exists.

---

### Task 1: Add the video finishing orchestrator agent

**Files:**
- Create: `.cursor/agents/video-finishing-orchestrator.md`
- Preserve unchanged: `.cursor/agents/video-edit.md`
- Test: static frontmatter and contract assertions run from the repository root

**Interfaces:**
- Consumes: `AGENT_GUIDE.md`, `AGENTS.md`, active pipeline manifests and stage skills, BRIEF/HANDOFF/BUILD-LOG/EVIDENCE artifacts, existing specialist subagents and skills.
- Produces: a discoverable Cursor custom agent named `video-finishing-orchestrator` with a deterministic status and escalation contract.

- [ ] **Step 1: Record the baseline**

Run:

```bash
git status --short --branch
git rev-parse HEAD
```

Expected: current feature branch is not `main` or `master`; no unrelated working-tree changes are staged by this task.

- [ ] **Step 2: Create the custom agent**

Create `.cursor/agents/video-finishing-orchestrator.md` with valid `name` and `description` YAML frontmatter.

The body must implement:

- identity as a non-seat parent orchestrator
- required read order
- `INTAKE → CLASSIFY → ROUTE → BUILD → VERIFY → REPORT`
- one-lead-per-concern routing to studio-director, video-director, studio seats, engineering-lead, existing video-edit, agent-desktop, and Quality Inspector
- explicit prerequisites and prohibition checks for Quality Inspector
- artifact-on-disk completion checks
- use of subagent-driven-development only for approved repository code or script plans
- authorized GUI-only agent-desktop use with observe → act → verify
- fixed status vocabulary for seat stop, pipeline hold, verification pending/forbidden, human gate, and unverified evidence
- persistence rules and the complete terminal-condition list from the spec
- the exact user-facing report fields from the spec
- `SELF-CHECK — not PASS`

- [ ] **Step 3: Run static contract verification**

Run:

```bash
python3 - <<'PY'
from pathlib import Path

agent = Path(".cursor/agents/video-finishing-orchestrator.md")
text = agent.read_text()
required = [
    "name: video-finishing-orchestrator",
    "description:",
    "use proactively",
    "AGENT_GUIDE.md",
    "INTAKE",
    "CLASSIFY",
    "ROUTE",
    "BUILD",
    "VERIFY",
    "REPORT",
    "video-edit",
    "agent-desktop",
    "subagent-driven-development",
    "quality-inspector",
    "BRIEF",
    "BUILD-LOG",
    "SELF-CHECK — not PASS",
    "UNVERIFIED",
    "next_legal",
]
missing = [item for item in required if item not in text]
assert text.startswith("---\n"), "missing YAML frontmatter opener"
assert "\n---\n" in text[4:], "missing YAML frontmatter closer"
assert not missing, f"missing required contract markers: {missing}"
print("video-finishing-orchestrator contract: OK")
PY
```

Expected: `video-finishing-orchestrator contract: OK`.

- [ ] **Step 4: Verify scope and safety language**

Run:

```bash
git diff --check
git diff --name-only
```

Expected: no whitespace errors; the implementation commit changes only `.cursor/agents/video-finishing-orchestrator.md`.

Read the new file and confirm each Review Focus case has an explicit instruction, especially that task-specific bans override persistence.

- [ ] **Step 5: Commit**

```bash
git add -- .cursor/agents/video-finishing-orchestrator.md
git commit -m "add video finishing orchestrator agent" -- .cursor/agents/video-finishing-orchestrator.md
```
