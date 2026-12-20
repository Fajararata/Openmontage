# EVIDENCE — permissions confirm

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-20T02:11:18Z  
**JSON pair:** `artifacts/ova-bari-video-finishing/EVIDENCE-permissions-confirm.json`  
**JSON sha256:** `31f0c249a0795e4e476befdc91b2e9f7c273b1ecabcc849abe6b48b0a2c26b72`

Author statement, verbatim: `i confirm all permissions show me final version u full music video`

The permission confirm is recorded. It does not select day count, a rights path, or the word `waiver`. Downstream finishing stays held.

The existing polish preview was opened for viewing. It is not a verified final.

Roll-up is computed by `~/.cursor/rollup.sh artifacts/ova-bari-video-finishing/EVIDENCE-permissions-confirm.json 12`.

Computed rollup line: `FAIL`

## Evidence rows

| # | Criterion | Command | output_hash | Verdict |
|---|---|---|---|---|
| 1 | G0 recorded | `grep` showrunner BRIEF | `bd2cef5a1c9933818eaed3720992d00e92d7daf238243063b8f741f26d3b78d8` | FAIL |
| 2 | G0.5 rights closed | `grep` G0.5-RIGHTS | `6c7eeaf37e53312b1b7e09a4171df7e51b93e6a48c8a40875e282856a2d664da` | FAIL |
| 3 | Magnific connected | mcp.json + GetDynamicTools pattern magnific | `e0e196bf9fa7f999c8315f429244ec7111608cf4370aa44ec980a15f694119bf` | FAIL |
| 4 | Write policy for delivery | APPROVALS + BRIEF write/waiver grep | `c6be16bad1df8e0ffae30a075e28dbc5dc0510aa1dcb746e0eb72af2c917c8d0` | FAIL |
| 5 | G2 music lock | `grep` G2 MUSIC LOCK | `97f7309ed785ba597f784e85a45d1d1dc7320207b923fa380391ece219da0f14` | FAIL |
| 6 | G6 editorial | `grep` CUT-LOG | `63487f18b433cae575fad0867d46ae5bbead811cefe51d6a213db96e7badc42c` | FAIL |
| 7 | Shot 01 repair | `grep` s01 EVIDENCE | `8cb92a67dd7b4f96d955882077e27c13ab7a29b79acd84d3b5aaedb4565465cf` | FAIL |
| 8 | G10 colour | `grep` SIGN-OFF | `cf205dbb8cea84897b488abcc281bf96698d5e94b1096b16657b4caba9082a22` | UNVERIFIED |
| 9 | Magnific finishing ops feasible | python `stat` sizes; 1080p 181923068; 4K 993481685 | `33eeda43c35280b38dccfdd2d6e46e1c27a99e85bb6befc543501a73a6a2ac26` | FAIL |
| 10 | G11 QC + G12 | `grep` SIGN-OFF | `c1014747ba93d1823173d48316a697f6b0847a9952f2fed85df921fa3017f1ab` | FAIL |
| 11 | Independent verify | QI file listing | `b2e2125a8b2dd01e350d72666030364f676bf9e744bd306e3e19b3b609b4080d` | FAIL |
| 12 | No false final label | `grep` PREVIEW ONLY | `af2a683d89d9337795c150b63fd107779c088ccc5482f80a795a2ccfc5559ac4` | PARTIAL |

## Measured holds

- G0: WANT, OBSTACLE, A→B recorded. Budget class S recorded. Day count MISSING.
- G0.5: permission confirm recorded on sync, master-use, likeness, source-generation, location, minors, drone, and insurance. No evidence path. Waiver word absent. Publication `N`.
- Preview sizes: `OVA-BARI-POLISH-1080p.mp4` 181923068 bytes; `OVA-BARI-POLISH-4K.mp4` 993481685 bytes. Preview only.
- Weakest element: G0 day count still unselected. Cost to close: author names one integer day count, plus a real path or the word `waiver` on each G0.5 row.

## Red team

The permission confirm can be read as closing rights. The gate text still requires a path or the word `waiver` on each row. Opening the polish preview can be read as showing a final. G12 sign-off is withheld, and the file remains labeled preview.

## Next legal action

Author supplies one day count, and for each rights row either a real existing document path or the word `waiver`.
