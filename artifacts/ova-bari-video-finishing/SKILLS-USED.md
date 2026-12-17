# SKILLS-USED — `/using-superpowers` pass

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-17T16:24:07Z  
**Author statement:** `/using-superpowers`

`docs/studio/SKILL-INDEX.md` is absent (`ls` exit recorded). Index was not rebuilt this pass.

| skill | path | section | artifact | check run | output | verdict |
|---|---|---|---|---|---|---|
| using-superpowers | `/Users/roland/.claude/skills/using-superpowers/SKILL.md` | The Rule — invoke relevant skills before any response | this pass | `shasum -a 256` of SKILL.md | `82c5c8866ad7f5dd4440ce66bd7806ba48a2f13771beae5cf112e53f08fe36ba` | SELF-CHECK — not PASS |
| brainstorming | `/Users/roland/.claude/skills/brainstorming/SKILL.md` | rejected | n/a | trigger check: author text is `/using-superpowers`, not “Let’s build X” | `NO_G0_OR_RIGHTS_TOKENS` | rejected |
| video-finishing | skill stack from prior BRIEF | rejected for BUILD | `artifacts/ova-bari-video-finishing/BRIEF.md` | G0/G0.5 grep | G0 BLOCKED; G0.5 BLOCKED | rejected |

Top-3 candidates and trigger words:

1. `using-superpowers` — trigger `/using-superpowers`
2. `brainstorming` — process skill named by using-superpowers for “Let’s build X”; rejected
3. `video-finishing` — prior finishing BRIEF; rejected because G0 and G0.5 remain BLOCKED

Chosen skill -> path -> section: `using-superpowers` -> `/Users/roland/.claude/skills/using-superpowers/SKILL.md` -> “Invoke relevant or requested skills BEFORE any response or action”
