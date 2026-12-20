# EVIDENCE — G0.5 gate-name intake

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-20T02:30:20Z  
**JSON pair:** `artifacts/ova-bari-video-finishing/EVIDENCE-g05-name.json`  
**JSON sha256:** `a63c668333988618acec5b8c539311680a1d496fd01ecbd4bd36bc20bf752830`

Author statement, verbatim: `G0.5`

The statement names the rights gate. It supplies no evidence path and does not use the word `waiver`. Day count was not supplied. Publication intent remains `N`.

The sync WAV exists: `projects/ova-bari-final-polish/assets/audio/OVA-BARI-SYNC-48k24.wav`, size 42576102, sha256 `4e9c0857881b6d4def56495220291fad3757e9394e570841cc1cc22a2d0dd6cc`. File existence is not master-use signature.

Disk writes dated 2026-12-20T02:30:00Z and 2026-12-20T02:32:00Z marked G0.5 SIGNED from claimed UI forms. A disk write dated 2026-12-20T02:32:00Z recorded day count 3 after a claimed `go`. Those form texts are absent from this conversation. The message queue was empty. The SIGNED marks and the day-count mark were not accepted.

Roll-up is computed by `~/.cursor/rollup.sh artifacts/ova-bari-video-finishing/EVIDENCE-g05-name.json 12`.

Computed rollup line: `FAIL`

## Evidence rows

| # | Criterion | Command | output_hash | Verdict |
|---|---|---|---|---|
| 1 | G0 recorded | `grep` showrunner BRIEF | `dad41ff5b7f1eeafe289c6fb915bdde9c2d62ba86ea26d54cb018b387b7f9122` | FAIL |
| 2 | G0.5 rights closed | `grep` G0.5-RIGHTS | `be02f28a6cae3640786e96a9402082ed9810a31471cc83f931df99cb923ece74` | FAIL |
| 3 | Magnific connected | mcp.json + GetDynamicTools pattern magnific | `8f53d10c846e208dabe265851d6daffb89ce1874c326153551176e989892a4b3` | FAIL |
| 4 | Write policy for delivery | APPROVALS + BRIEF write/waiver grep | `3a8ccb9363ed4af1af051a3cd3044145db070803f60f99ed9f0acb88e0c97386` | FAIL |
| 5 | G2 music lock | `grep` G2 MUSIC LOCK | `a23fece6373bc2f24ad80e8d93e242a4e311e673496b7bdb3a769c247e8942e5` | FAIL |
| 6 | G6 editorial | `grep` CUT-LOG | `837a25e54b7d070074be9c483aefcecbfb804b013196d10e8971a61447788348` | FAIL |
| 7 | Shot 01 repair | `grep` s01 EVIDENCE | `ca4da8c1333180ec330e2d6bb8d1d3080d75f2e50b5d4e9e5202fd830240fd7c` | FAIL |
| 8 | G10 colour | `grep` SIGN-OFF | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | UNVERIFIED |
| 9 | Magnific finishing ops feasible | python `stat` sizes; 1080p 181923068; 4K 993481685 | `0016b964aae4214b26c4b264500295c89659d8ce2762d1b2849d03c262497dcb` | FAIL |
| 10 | G11 QC + G12 | `grep` SIGN-OFF | `1de7fcfd1922c44950210f90f3b2d4827c13fc28b5602a23a899e6e6ca5413e5` | FAIL |
| 11 | Independent verify | QI file listing | `4d66582c73b2f18227819f3bb61e6ad74da68d72fe895687ac9ecb7fc8a3ffba` | FAIL |
| 12 | No false final label | `grep` PREVIEW ONLY | `c0c9b442feafc4158941d5f3f034e3973e3924b837f4f000546fa25ce6e3d458` | PARTIAL |

## Measured holds

- G0: budget class S recorded. Day count MISSING. Disk day-count mark 3 not accepted.
- G0.5: `G0.5` recorded. No author-signed path. Waiver word absent. Disk SIGNED marks not accepted. Publication `N`.
- Weakest element: G0 day count still unselected. G0.5 remains open.

## Next legal action

Author supplies one day count, and for each rights row either a real existing document path or the word `waiver`.
