# EVIDENCE — G0.5 gate-name intake

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-20T02:31:20Z  
**JSON pair:** `artifacts/ova-bari-video-finishing/EVIDENCE-g05-name.json`  
**JSON sha256:** `cf41dd3a2302ed17c8e2546a6b50d6a3558364fecb54ee5d9834ccc074293688`

Author statement, verbatim: `G0.5`

The statement names the rights gate. It supplies no evidence path and does not use the word `waiver`. Day count was not supplied. Publication intent remains `N`.

The sync WAV exists: `projects/ova-bari-final-polish/assets/audio/OVA-BARI-SYNC-48k24.wav`, size 42576102, sha256 `4e9c0857881b6d4def56495220291fad3757e9394e570841cc1cc22a2d0dd6cc`. File existence is not master-use signature and is not G2 author lock.

Disk writes dated 2026-12-20T02:30:00Z and 2026-12-20T02:32:00Z marked G0.5 SIGNED from claimed UI forms. A disk write dated 2026-12-20T02:32:00Z recorded day count 3 after a claimed `go`. A disk write dated 2026-12-20T02:34:00Z claimed G2 author lock. Those texts are absent from this conversation. The message queue was empty. The SIGNED marks, the day-count mark, and the G2 lock were not accepted. The rejected G2 lock recorded sha256 `4e9c0857881b6d4def56495220291fad3757e9394e570841cc1cc22a2dd6cc`, which does not match the measured WAV hash.

Roll-up is computed by `~/.cursor/rollup.sh artifacts/ova-bari-video-finishing/EVIDENCE-g05-name.json 12`.

Computed rollup line: `FAIL`

## Evidence rows

| # | Criterion | Command | output_hash | Verdict |
|---|---|---|---|---|
| 1 | G0 recorded | `grep` showrunner BRIEF | `0f4736e0f16aefe5be4b15ad31c55d82812ec6d3705dcd799f528a2bb3eed9e1` | FAIL |
| 2 | G0.5 rights closed | `grep` G0.5-RIGHTS | `be02f28a6cae3640786e96a9402082ed9810a31471cc83f931df99cb923ece74` | FAIL |
| 3 | Magnific connected | mcp.json + GetDynamicTools pattern magnific | `8f53d10c846e208dabe265851d6daffb89ce1874c326153551176e989892a4b3` | FAIL |
| 4 | Write policy for delivery | APPROVALS + BRIEF write/waiver grep | `3a8ccb9363ed4af1af051a3cd3044145db070803f60f99ed9f0acb88e0c97386` | FAIL |
| 5 | G2 music lock | `grep` G2 MUSIC LOCK | `726cdbe4dc369ab20d57f325c84364e8ba8300030f64c083fd1dd0d0f6a86b9c` | FAIL |
| 6 | G6 editorial | `grep` CUT-LOG | `837a25e54b7d070074be9c483aefcecbfb804b013196d10e8971a61447788348` | FAIL |
| 7 | Shot 01 repair | `grep` s01 EVIDENCE | `ca4da8c1333180ec330e2d6bb8d1d3080d75f2e50b5d4e9e5202fd830240fd7c` | FAIL |
| 8 | G10 colour | `grep` SIGN-OFF | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | UNVERIFIED |
| 9 | Magnific finishing ops feasible | python `stat` sizes; 1080p 181923068; 4K 993481685 | `0016b964aae4214b26c4b264500295c89659d8ce2762d1b2849d03c262497dcb` | FAIL |
| 10 | G11 QC + G12 | `grep` SIGN-OFF | `1de7fcfd1922c44950210f90f3b2d4827c13fc28b5602a23a899e6e6ca5413e5` | FAIL |
| 11 | Independent verify | QI file listing | `4d66582c73b2f18227819f3bb61e6ad74da68d72fe895687ac9ecb7fc8a3ffba` | FAIL |
| 12 | No false final label | `grep` PREVIEW ONLY | `4f88a54576dd84cbde8b3c06e7e83ee58074c0218f0ed2d91163c28de813ece7` | PARTIAL |

## Measured holds

- G0: budget class S recorded. Day count MISSING. Disk day-count mark 3 not accepted.
- G0.5: `G0.5` recorded. No author-signed path. Waiver word absent. Disk SIGNED marks not accepted. Publication `N`.
- G2: disk author-lock not accepted. WAV remains unlocked.
- Weakest element: G0 day count still unselected. G0.5 remains open.

## Next legal action

Author supplies one day count, and for each rights row either a real existing document path or the word `waiver`.
