# HANDOFF — showrunner (G0 + G0.5; finishing held)

**From:** studio-director  
**To:** showrunner seat  
**Task ID:** `ova-bari-video-finishing`  
**Contract:** `artifacts/ova-bari-video-finishing/BRIEF.md`  
**Verdict language:** SELF-CHECK — not PASS

## Scope

Record author intake and rights. **Assess** gate readiness for a future finishing chain. **Do not** route colour-finishing, editorial, or video-edit to **write** masters while G0/G0.5 are BLOCKED or studio policy forbids mp4/wav/zip writes.

## Read first

1. `artifacts/ova-bari-video-finishing/BRIEF.md`  
2. `artifacts/ova-bari-g12-verdict/BRIEF.md`  
3. `artifacts/ova-bari-g12-verdict/HANDOFF-showrunner-g0-g05.md` (same intake template)  
4. `projects/ova-bari-final-polish/artifacts/showrunner/BRIEF.md`, `G0.5-RIGHTS.md`, `APPROVALS.md`

## Deliverables (markdown only)

| Artifact | Action |
|----------|--------|
| `projects/ova-bari-final-polish/artifacts/showrunner/BRIEF.md` | G0 table from **author text only** |
| `projects/ova-bari-final-polish/artifacts/G0.5-RIGHTS.md` | OPEN → SIGNED with evidence paths |
| `projects/ova-bari-final-polish/artifacts/APPROVALS.md` | Timed G0 + G0.5 rows when author signs |
| `artifacts/ova-bari-video-finishing/BUILD-LOG-showrunner.md` | Create on first showrunner pass — what was recorded, what remains BLOCKED |

Emit `EVIDENCE.md` + `EVIDENCE.json` for this intake pass when showrunner completes work.

## Magnific / `/add-plugin` (parent or engineering — not showrunner build)

Showrunner **documents** in BUILD-LOG whether criterion 3 is met; **does not** claim PASS.

Parent must:

1. Add Magnific MCP server to `~/.cursor/mcp.json` (official Magnific MCP package / docs as of connect date).  
2. Provide API key via env or MCP config (no secrets in repo).  
3. Reload Cursor; confirm Magnific tools appear in dynamic tool catalog.

This clears **BRIEF criterion 3 only**. Finishing chain remains blocked on criteria 1, 2, 4, 5–12.

## Author must supply (unchanged)

```
G0 — confirm or correct:
  WANT:
  OBSTACLE:
  A→B:
  Budget class (S / M / L):
  Day count:

G0.5 — SIGNED Y/N + path each:
  Sync license:
  Master use (exact WAV filename):
  Likeness / artist:
  Source-generation / AI distribution:
  Publication intent:

Standing:
  OVA-BARI-POLISH-1080p.mp4 and OVA-BARI-POLISH-4K.mp4 are PREVIEW ONLY until G12 + QI.
  Lock or reject sync WAV as final master (TP currently -1.96 dBTP per parent measure).
```

## After G0 + G0.5 recorded (showrunner assess only)

Showrunner may **propose** next seat in gate order — typically **music-sound** (G2 lock + TP fix) before **editorial** (G6 recut) — but **must not** HANDOFF editorial/colour/video-edit for **master writes** until **criterion 4** (write policy) is satisfied and shot 01 path is chosen (repair vs hold).

## Refuse

- Presenting polish MP4 as verified final  
- Routing colour-finishing on polish MP4 as G10 lock today  
- Editorial hero recut render while writes forbidden  
- Closing G0 from director TREATMENT without author attestation  
- Quality Inspector before BUILD-LOG + candidate master path exists

## Returns

Showrunner return tuple: gate table, author owes list, whether **video-finishing may start** (expect: **no** until 1+2+4+7), whether polish MP4 may be labeled final (**no** — preview only).