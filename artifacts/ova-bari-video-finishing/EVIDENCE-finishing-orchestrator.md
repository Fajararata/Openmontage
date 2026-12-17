# EVIDENCE — video-finishing-orchestrator stalled HOLD

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-17T16:27:32Z  
**JSON pair:** `artifacts/ova-bari-video-finishing/EVIDENCE-finishing-orchestrator.json`  
**BUILD-LOG:** `artifacts/ova-bari-video-finishing/BUILD-LOG-finishing-orchestrator.md`

Author statement, verbatim: `/video-finishing /video-finishing-orchestrator`

This pass records INTAKE, CLASSIFY, and ROUTE only. It does not run a multi-step finish, dispatch forbidden seats, probe or write media, or label any polish or ASTRA file final.

Roll-up is computed by `~/.cursor/rollup.sh` against `EVIDENCE-finishing-orchestrator.json` with criteria count 12.

Computed rollup line: `FAIL`

## Evidence rows

| Criterion | Command | output_hash | Output | Verdict |
|---|---|---|---|---|
| 1 G0 recorded: WANT OBSTACLE A->B budget class day count | `grep -nE 'Named WANT\|Named OBSTACLE\|Named state change\|Budget class\|Day count\|G0 status\|Verbatim' projects/ova-bari-final-polish/artifacts/showrunner/BRIEF.md` | `0f2c70731951df6923df79f9f602b8b3d3fe7dae2830066365a90e1fab829c34` | WANT, OBSTACLE, A→B, budget class, day count MISSING; G0 BLOCKED | FAIL |
| 2 G0.5 rights closed | `grep -nE 'G0.5 status\|Sync license\|Master-use license\|Likeness / artist\|Source-generation\|Publication intent\|verbatim' projects/ova-bari-final-polish/artifacts/G0.5-RIGHTS.md` | `189505770c368c0681092dfe3ee1417a69302eedab6928b5a64b17caabb74654` | Sync, master-use, likeness, source-generation, publication OPEN; G0.5 BLOCKED | FAIL |
| 3 Magnific connected | mcp.json server list + GetDynamicTools pattern magnific | `d815d8d44a7c5c4e895c87dbe7861b3160ceb324ca8271d01d7b1526b0041350` | servers=ace-studio,audio-mixing-mastering,local-fleet,logic-pro; magnific_present=False; matches=[] | FAIL |
| 4 Write policy for delivery | APPROVALS waiver grep + BRIEF write-ban grep; this-turn mp4/wav/zip ban | `e48a262faa978bc26038809a4e09d3aa4295b911eabafd841388a253ba12f7dd` | waiver_grep_exit=1; BRIEF records write probe rejected; live media probe NOT_RUN | FAIL |
| 5 G2 music lock | `grep -nE 'G2 MUSIC LOCK\|Author has not separately locked' projects/ova-bari-final-polish/artifacts/APPROVALS.md` | `a23fece6373bc2f24ad80e8d93e242a4e311e673496b7bdb3a769c247e8942e5` | Author has not separately locked the WAV | FAIL |
| 6 G6 editorial cut-to-grid | `grep -nE 'Cut-to-grid\|UNTRACKED_PICKUP\|not ready\|BEATGRID' projects/ova-bari-final-polish/artifacts/editorial/CUT-LOG.md` | `837a25e54b7d070074be9c483aefcecbfb804b013196d10e8971a61447788348` | Cut-to-grid not ready; UNTRACKED_PICKUP; shot 01 START without BEATGRID citation | FAIL |
| 7 Shot 01 repair PASS or waiver | `grep -nE 'Evidence status\|PASS issued\|SELF-CHECK' artifacts/ova-bari-s01-wrist-thread/EVIDENCE.md` | `5423f246ec5b1047af1750c1cfbdb8172ec5c3f36861c1686367660c47f297a4` | Evidence status UNVERIFIED; PASS issued: no | FAIL |
| 8 G10 colour lock | `grep -nE 'G10\|show LUT\|ACEScct\|delivery' projects/ova-bari-final-polish/artifacts/showrunner/SIGN-OFF.md` | `c2f596e75606d9f4f744ee2cf6da2cc3dc5e2f24e4b460fc34ae92508ff75191` | signoff_g10_grep_exit=1; no G10 delivery lock row | UNVERIFIED |
| 9 Magnific finishing ops feasible | this-turn ban: Do NOT write or probe mp4/wav/zip | `0ea04e75a9f281ac85ba743fa57e4ab5cd8c5e467031d22a9eb78fd1e64cfda2` | sizes UNVERIFIED; Magnific namespace absent | UNVERIFIED |
| 10 G11 QC + G12 | SIGN-OFF grep; FFmpeg/FFprobe forbidden this turn | `236be73e1658a21b69a80365c1a0e75cbddf7f1eedd0ca9817509ac1feb3ed18` | G0/G0.5/G8/G12 BLOCKED; ffprobe FORBIDDEN | UNVERIFIED |
| 11 Independent QI verify | BUILD-LOG find + QI contract grep | `ae7d8c7b247ea832f1919fe2082ac352c6d157108fc9fc47c6b22134bf7c92e1` | named candidate master BUILD-LOG absent; QI FORBIDDEN | UNVERIFIED |
| 12 No false final label | preview-only / labeled-final grep | `7a4384d7c5a82d217bb76326232d8d40d8bc93c17eeec119ad81ba07b571a2c6` | polish MP4s remain preview-only; criterion 11 not met | PARTIAL |

Full command, output, and hashes for every row are in the JSON pair.

## Exclusions

No media probe or write occurred. No Quality Inspector was invoked. No production seat was dispatched. This is an orchestrator self-check and does not issue PASS.
