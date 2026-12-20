# EVIDENCE — autopilot next

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-20T02:18:08Z  
**JSON pair:** `artifacts/ova-bari-video-finishing/EVIDENCE-autopilot-next.json`  
**JSON sha256:** `56824a4fff2e9302be02177e51b123c44b9b06f3035bc9b8cdd5d76dba23b4ea`

Author statement, verbatim: `next /autopilot @artifacts/ova-bari-video-finishing/EVIDENCE-superpowers.md`

The cited file `EVIDENCE-superpowers.md` sha256 is `37dd036d42da1901388e11944affa7a26efaeed2357c0cd239969b491da4447e`. Its JSON pair rollup is `FAIL`.

Autopilot live state: open pull request list for this head returned `[]`. `gh auth status` reported no GitHub login. `git push` exited 128 because the username could not be read.

Roll-up is computed by `~/.cursor/rollup.sh artifacts/ova-bari-video-finishing/EVIDENCE-autopilot-next.json 12`.

Computed rollup line: `FAIL`

## Evidence rows

| # | Criterion | Command | output_hash | Verdict |
|---|---|---|---|---|
| 1 | G0 recorded | `grep` showrunner BRIEF | `809259b2fbca7b8e93b89a22ecae4dfa75b657af561c289c234e99288ce6d809` | FAIL |
| 2 | G0.5 rights closed | `grep` G0.5-RIGHTS | `aa10b5b51981534146c2b7e2f40118dd6969212cd90b537b085434ef904ecf2d` | FAIL |
| 3 | Magnific connected | mcp.json + GetDynamicTools pattern magnific | `e0e196bf9fa7f999c8315f429244ec7111608cf4370aa44ec980a15f694119bf` | FAIL |
| 4 | Write policy for delivery | APPROVALS + BRIEF write/waiver grep | `7fabb9f786cbac8844019df49b6521b330de5234c4f252d9ab8135b7844a26e9` | FAIL |
| 5 | G2 music lock | `grep` G2 MUSIC LOCK | `97f7309ed785ba597f784e85a45d1d1dc7320207b923fa380391ece219da0f14` | FAIL |
| 6 | G6 editorial | `grep` CUT-LOG | `63487f18b433cae575fad0867d46ae5bbead811cefe51d6a213db96e7badc42c` | FAIL |
| 7 | Shot 01 repair | `grep` s01 EVIDENCE | `8cb92a67dd7b4f96d955882077e27c13ab7a29b79acd84d3b5aaedb4565465cf` | FAIL |
| 8 | G10 colour | `grep` SIGN-OFF | `cf205dbb8cea84897b488abcc281bf96698d5e94b1096b16657b4caba9082a22` | UNVERIFIED |
| 9 | Magnific finishing ops feasible | python `stat` sizes; 1080p 181923068; 4K 993481685 | `33eeda43c35280b38dccfdd2d6e46e1c27a99e85bb6befc543501a73a6a2ac26` | FAIL |
| 10 | G11 QC + G12 | `grep` SIGN-OFF | `5d852c427253f1d4c2894388de6e9d447f2bcfb3b63df41ca3f9f527b1941f71` | FAIL |
| 11 | Independent verify | QI file listing | `b2e2125a8b2dd01e350d72666030364f676bf9e744bd306e3e19b3b609b4080d` | FAIL |
| 12 | No false final label | `grep` PREVIEW ONLY | `37414a013448f4cfb541d72d3f9c875999b5fda2629b4abe597e537042e6aec3` | PARTIAL |

## Measured holds

- G0: budget class S recorded. Day count MISSING.
- G0.5: next/autopilot request recorded. No evidence path. Waiver word absent. Publication `N`.
- Weakest element: G0 day count still unselected.
- Autopilot blocker: no open pull request, and push cannot authenticate.

## Next legal action

Author supplies one day count, and for each rights row either a real existing document path or the word `waiver`. A pull request can be opened only after GitHub push credentials work.
