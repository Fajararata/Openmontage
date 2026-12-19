# OVA BARI — Higgsfield generation inventory (2026-12-20)

**Workspace:** `933f9b8c-0977-4b13-b20d-63bf982441b9` (Private, selected via MCP)  
**Shot map (authoritative):** `/Users/roland/Documents/Codex/2026-12-03/https-higgsfield-ai-asset-video-https/work/job-manifest.json` — keys `1`…`27` → `job_id` + `result_url`  
**Locked local plates:** `…/outputs/OVA-BARI-ASTRA/OVA-BARI-G3/Originals/shot-01.mp4` … `shot-27.mp4`

## Counts

| Category | Found (Higgsfield / logs) | Already local | Downloaded this pass |
|----------|---------------------------|---------------|----------------------|
| Seedance dailies (locked G3 originals) | 27 job IDs in `job-manifest.json` | 27/27 files on disk | 0 |
| MAGI-2 correction batch (2026-12-03 ~20:03–20:18 UTC) | 29 completed `magi_2` videos on `show_generations` page 1 | 0 matching paths under Codex tree (grep) | 0 — **blocked before first byte** |
| MAGI-2 repair (2026-12-15) | `f28b364c-c9b6-414c-b918-1aa83e08c699` | 0 | 0 — **blocked** |
| **Total OVA-relevant video jobs inventoried** | **57** (27 + 29 + 1) | **27** (originals only) | **0** |

## Local verification (tool output)

- All 27 originals: `local_exists: true` — see `artifacts/ova-bari-higgsfield-inventory/originals-manifest-match.json`
- Example (shot 01): size `3154864` bytes, sha256 `e34699cc375a33e79f44a904dc47c3d2f04b2fe8a2c1bcb68215580bdc363a54`
- Polish watchable master (pre-repair): exists, size `181923068` bytes — path `projects/ova-bari-final-polish/renders/OVA-BARI-POLISH-1080p.mp4` (Python `stat`; compose checkpoint reports same size)

Byte identity vs CloudFront URLs was **not** checked (would require download or ranged fetch; download path forbidden).

## Higgsfield API notes

- `show_generations` page 1 (`type=video`, `size=100`) spans through 2026-12-03 16:26 UTC; includes entire Dec 3 evening `magi_2` batch (29 jobs). Parsed list: `show_generations-page1-magi2.json`
- Higgsfield lists manifest job IDs as `seedance_2_5` in history UI; `job-manifest.json` still holds correct URLs for those 27 ids
- `job_status` on `f28b364c-c9b6-414c-b918-1aa83e08c699`: `completed`, `job_set_type: magi_2`, URL `hf_20261215_042204_f28b364c…mp4` — **prompt / SHOT number not returned** in normalized or raw payload; **OVA repair classification UNVERIFIED**

## Excluded (not inventoried as OVA BARI clip)

| Reason | Examples |
|--------|----------|
| Not courtroom MAGI/seedance dailies | Same-day `cinematic_studio_*`, extra `seedance_2_5` jobs outside `job-manifest` keys |
| Full account history | Jobs before 2026-12-03 16:26 on page 1; November and unrelated work |
| Policy / safety | nsfw, `ip_detected` with null URL (per brief) |
| Wrong project | `projects/ova-bari-higgsfield-montage` — not cut/rendered |

## MAGI shot mapping

- Request templates: `work/correction-pass/final-motion-magi.json` (+ batches 1–4) — `index` 1–27 with `SHOT NN` in prompt text
- **No local file** found pairing correction-batch `job_id` UUIDs to shot numbers (batch response logs absent in Codex tree). Temporal order of the 29 `magi_2` jobs may include 2 non-shot retries; treat as **29 takes**, shot index **UNVERIFIED** per job until batch log surfaces

## Downloads / destinations

- Intended: `projects/ova-bari-final-polish/assets/video/higgsfield-generations/` (directory does not exist)
- `track_generation_download`: **not called** (no successful download)

## Blink repair (watcher brass eyelid)

- Method: `/Users/roland/Documents/Codex/2026-12-03/https-higgsfield-ai-asset-video-https/work/ova2/blink/blinkfx.py` + `lens.npz`
- Beat centers in `blinkfx` include frame `1574` (author: shot 13 blinks at 1:05.57) and `566` among others; macro cue `386`
- User-flagged gap: watcher eye static around shot 07 / ~0:28–0:33
- **No new master written** — same studio hook blocks mp4 (and `touch` probe on `.mp4`)
- Existing watchable outputs unchanged: `renders/OVA-BARI-POLISH-1080p.mp4`, `renders/OVA-BARI-POLISH-4K.mp4`

## Studio seats (this pass)

| Seat | Ran? | Notes |
|------|------|-------|
| studio-director | Yes | Inventory, policy stop, artifacts |
| showrunner | Read-only | G0/G0.5 still BLOCKED per `artifacts/ova-bari-video-finishing/BRIEF.md` |
| production / engineering-lead | No | HANDOFF withheld — write block |
| editorial / colour-finishing | No | Gate + mp4 write block |
| quality-inspector | No | No BUILD-LOG for blink/master |
| swarm / animated-drawing / new agents | No | Out of scope per gate order |

## Gates waiting on author

- G0 / G0.5 intake and rights (`artifacts/showrunner/APPROVALS.md`)
- G8 formal picture lock; publication false; author watch/listen open
- `ova-bari-higgsfield-montage` proposal `awaiting_human`, `human_approved: false`
- Publish approval explicitly withheld

## Policy block (exact)

```text
Blocked by studio policy: write of mp4/zip/wav
```

## Browser / computer-use

No browser or desktop player verification in this session; Higgsfield inventory via MCP only.