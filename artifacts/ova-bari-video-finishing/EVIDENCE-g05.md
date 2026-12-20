# EVIDENCE — GO.5 intake

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-20T02:26:29Z  
**JSON pair:** `artifacts/ova-bari-video-finishing/EVIDENCE-g05.json`  
**JSON sha256:** `febe8abc7ab9f2aa34a0d0266d500441b55e3363ab7da1921dbf8b49a16b6084`

Author statement, verbatim: `GO.5`

The statement names the rights gate. It supplies no evidence path and does not use the word `waiver`. Day count was not supplied. Publication intent remains `N`.

Filename search under `projects/ova-bari-final-polish` found three rights-named files. All three are intake notes. None is a signed license or release.

| Path | sha256 |
|---|---|
| `artifacts/showrunner/RIGHTS.md` | `acf1af0084d885efca6f9f7c27542d88f370169b58ca36fd1ecc88326b8fa5ed` |
| `artifacts/PERMITS.md` | `80c9f0995e61d43ed5a34c0afbbadc9e535a02e9af2d7a85e6177d5b5898415d` |

Roll-up is computed by `~/.cursor/rollup.sh artifacts/ova-bari-video-finishing/EVIDENCE-g05.json 12`.

Computed rollup line: `FAIL`

## Evidence rows

| # | Criterion | Command | output_hash | Verdict |
|---|---|---|---|---|
| 1 | G0 recorded | `grep` showrunner BRIEF | `8a619816ee63369c3e69599f39341d218b9c5cb7f96df682662a1e83ff4fb183` | FAIL |
| 2 | G0.5 rights closed | `grep` G0.5-RIGHTS | `ba3d67611720e065262d879b1f945fd91653d029adef5272aaf8d04666036e60` | FAIL |
| 3 | Magnific connected | mcp.json + GetDynamicTools pattern magnific | `f83a4eecdd45e1d4f22b0994ba94ebd049946939e8da2b6f4eece9658523618a` | FAIL |
| 4 | Write policy for delivery | APPROVALS + BRIEF write/waiver grep | `f6e84340ab2e0c0fd8b2c749effc22580de4d212a556d09efabdfc2d93ba40be` | FAIL |
| 5 | G2 music lock | `grep` G2 MUSIC LOCK | `a23fece6373bc2f24ad80e8d93e242a4e311e673496b7bdb3a769c247e8942e5` | FAIL |
| 6 | G6 editorial | `grep` CUT-LOG | `837a25e54b7d070074be9c483aefcecbfb804b013196d10e8971a61447788348` | FAIL |
| 7 | Shot 01 repair | `grep` s01 EVIDENCE | `ca4da8c1333180ec330e2d6bb8d1d3080d75f2e50b5d4e9e5202fd830240fd7c` | FAIL |
| 8 | G10 colour | `grep` SIGN-OFF | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | UNVERIFIED |
| 9 | Magnific finishing ops feasible | python `stat` sizes; 1080p 181923068; 4K 993481685 | `0016b964aae4214b26c4b264500295c89659d8ce2762d1b2849d03c262497dcb` | FAIL |
| 10 | G11 QC + G12 | `grep` SIGN-OFF | `70ff21b9294fbc6c45bfe24fb4e4627b2e7d1655aad1d33ddaad4321a8ae3363` | FAIL |
| 11 | Independent verify | QI file listing | `4d66582c73b2f18227819f3bb61e6ad74da68d72fe895687ac9ecb7fc8a3ffba` | FAIL |
| 12 | No false final label | `grep` PREVIEW ONLY | `d270ac204dee87e9bf485a941696bb5b5e6df15855f6774ebad9df4bf680f232` | PARTIAL |

## Measured holds

- G0: budget class S recorded. Day count MISSING. Gate order still requires G0 before later seats.
- G0.5: `GO.5` recorded. No evidence path. Waiver word absent. Publication `N`.
- Weakest element: G0 day count still unselected. G0.5 remains the rights hold named by this message.

## Next legal action

Author supplies one day count, and for each rights row either a real existing document path or the word `waiver`.
