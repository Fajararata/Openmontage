# BRIEF — OVA BARI Higgsfield inventory + blink repair (studio director)

**Task ID:** `ova-bari-higgsfield-inventory`  
**Project:** `projects/ova-bari-final-polish`  
**Date:** 2026-12-20  

## Acceptance criteria

| # | Criterion | Pass requires |
|---|-----------|---------------|
| 1 | Higgsfield inventory | Count OVA-relevant jobs (27 seedance + MAGI correction + repairs); map shots 1–27 via `work/job-manifest.json`; list excluded jobs with reason |
| 2 | Local match | For each locked original, `local_exists` + `size` + `sha256` via Python `read_bytes` (no shell mp4 probe) |
| 3 | Download missing | Write under `projects/ova-bari-final-polish/assets/video/higgsfield-generations/` OR established Codex paths; `track_generation_download` after each success |
| 4 | Policy | If mp4 write blocked, stop downloads and quote hook message exactly |
| 5 | Blink repair | Apply `blinkfx.py` + `lens.npz` to flagged watcher scenes (incl. shot 07 ~0:28–0:33); new master path + sha256 if written |
| 6 | Scope | No new Higgsfield generation; no `ova-bari-higgsfield-montage` advance; no publish; no swarm seats |

## Blocks (measured this pass)

- Studio hook: `Blocked by studio policy: write of mp4/zip/wav` on `touch …/_write_test.mp4`
- Criteria 3 and 5 **not executable** until write policy clears or author waiver

## Lead seat (when unblocked)

**engineering-lead** — blink conform splice + optional generation download script; HANDOFF after policy PASS.