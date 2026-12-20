# EVIDENCE — G0.5 waiver-word intake

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-20T02:33:20Z  
**JSON pair:** `artifacts/ova-bari-video-finishing/EVIDENCE-g05-waiver.json`  
**JSON sha256:** `faa1e83f25a000e892516f9dbc15b7dd3fe9942a5a886fe88c41f41364aaea1c`

Author statement, verbatim: `waiver`

The G0.5 template requires, for each row, SIGNED Y/N plus a document path or waiver. This statement does not name the rows and does not supply SIGNED Y/N. Master-use still requires the exact WAV filename. Day count was not supplied. Publication intent remains `N`.

A single unbound `waiver` is not applied to every row. It is not a studio mp4/wav/zip write waiver. It is not a G2 master lock.

The sync WAV exists: `projects/ova-bari-final-polish/assets/audio/OVA-BARI-SYNC-48k24.wav`, size 42576102, sha256 `4e9c0857881b6d4def56495220291fad3757e9394e570841cc1cc22a2d0dd6cc`. File existence is not master-use signature.

Roll-up is computed by `~/.cursor/rollup.sh artifacts/ova-bari-video-finishing/EVIDENCE-g05-waiver.json 12`.

Computed rollup line: `FAIL`

## Evidence rows

| # | Criterion | Command | output_hash | Verdict |
|---|---|---|---|---|
| 1 | G0 recorded | `grep` showrunner BRIEF | `a040836a15da3651818f04faf4e3b5cc8360f8a084a066d75b7c859a59b4cb1d` | FAIL |
| 2 | G0.5 rights closed | `grep` G0.5-RIGHTS | `775c85dbdf511fe5bf0a2592d72d2e9f476c8198ca1934de362c6077cea4baa9` | FAIL |
| 3 | Magnific connected | mcp.json + GetDynamicTools pattern magnific | `8f53d10c846e208dabe265851d6daffb89ce1874c326153551176e989892a4b3` | FAIL |
| 4 | Write policy for delivery | APPROVALS + BRIEF write/waiver grep | `3a8ccb9363ed4af1af051a3cd3044145db070803f60f99ed9f0acb88e0c97386` | FAIL |
| 5 | G2 music lock | `grep` G2 MUSIC LOCK | `726cdbe4dc369ab20d57f325c84364e8ba8300030f64c083fd1dd0d0f6a86b9c` | FAIL |
| 6 | G6 editorial | `grep` CUT-LOG | `837a25e54b7d070074be9c483aefcecbfb804b013196d10e8971a61447788348` | FAIL |
| 7 | Shot 01 repair | `grep` s01 EVIDENCE | `ca4da8c1333180ec330e2d6bb8d1d3080d75f2e50b5d4e9e5202fd830240fd7c` | FAIL |
| 8 | G10 colour | `grep` SIGN-OFF | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | UNVERIFIED |
| 9 | Magnific finishing ops feasible | python `stat` sizes; 1080p 181923068; 4K 993481685 | `0016b964aae4214b26c4b264500295c89659d8ce2762d1b2849d03c262497dcb` | FAIL |
| 10 | G11 QC + G12 | `grep` SIGN-OFF | `05027d51a8e1d4532288fcbbf4d1f1c2cce38b948a4418b59317835078ad0f0f` | FAIL |
| 11 | Independent verify | QI file listing | `4d66582c73b2f18227819f3bb61e6ad74da68d72fe895687ac9ecb7fc8a3ffba` | FAIL |
| 12 | No false final label | `grep` PREVIEW ONLY | `56d32d6675b98554761e3bb80a36ffd14cf653611954752ac3f5fa363554112d` | PARTIAL |

## Measured holds

- G0: budget class S recorded. Day count MISSING.
- G0.5: `waiver` recorded. Rows not named. SIGNED Y/N absent. Master-use WAV filename absent. Publication `N`.
- Weakest element: G0 day count still unselected. G0.5 remains open.

## Next legal action

Author supplies one day count, and for each G0.5 row supplies SIGNED Y/N plus a real existing document path or a per-row waiver. Master-use must name the exact WAV file.
