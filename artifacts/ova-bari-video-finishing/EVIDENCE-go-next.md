# EVIDENCE — go next

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-20T02:05:23Z  
**JSON pair:** `artifacts/ova-bari-video-finishing/EVIDENCE-go-next.json`  
**JSON sha256:** `500539e08049d0bf1d9d091492090b701af53c3f26debd9610e28fffcaf1ab90`

Author statement, verbatim: `go next`

`go next` records intake. It does not select budget class, day count, a rights path, or a waiver. Downstream finishing stays held.

Roll-up is computed by `~/.cursor/rollup.sh artifacts/ova-bari-video-finishing/EVIDENCE-go-next.json 12`.

Computed rollup line: `FAIL`

## Evidence rows

| # | Criterion | Command | output_hash | Verdict |
|---|---|---|---|---|
| 1 | G0 recorded | `grep` showrunner BRIEF | `0b629dea0dce4abfd36f55faaa2e11affe52e38e5cf8bb99c8454b30e631dfcc` | FAIL |
| 2 | G0.5 rights closed | `grep` G0.5-RIGHTS | `0dfd1b774e067b08a9337a6f3a3f7546bdb41b67f5ebac882f2a02dd1b561e6b` | FAIL |
| 3 | Magnific connected | mcp.json + GetDynamicTools pattern magnific | `6be5d611550738cc8a8ae814822db334b7c0d499b23afb993639eaa51830710f` | FAIL |
| 4 | Write policy for delivery | APPROVALS + BRIEF write/waiver grep | `936ee315d3c7b17f5b4fb4ed6ac3631bfa20b36e2051570d5159a90b7bae1600` | FAIL |
| 5 | G2 music lock | `grep` G2 MUSIC LOCK | `97f7309ed785ba597f784e85a45d1d1dc7320207b923fa380391ece219da0f14` | FAIL |
| 6 | G6 editorial | `grep` CUT-LOG | `63487f18b433cae575fad0867d46ae5bbead811cefe51d6a213db96e7badc42c` | FAIL |
| 7 | Shot 01 repair | `grep` s01 EVIDENCE | `8cb92a67dd7b4f96d955882077e27c13ab7a29b79acd84d3b5aaedb4565465cf` | FAIL |
| 8 | G10 colour | `grep` SIGN-OFF | `cf205dbb8cea84897b488abcc281bf96698d5e94b1096b16657b4caba9082a22` | UNVERIFIED |
| 9 | Magnific finishing ops feasible | python `stat` sizes; 1080p 181923068; 4K 993481685 | `33eeda43c35280b38dccfdd2d6e46e1c27a99e85bb6befc543501a73a6a2ac26` | FAIL |
| 10 | G11 QC + G12 | `grep` SIGN-OFF | `4d836f2957abf3062589327d8f4f77324d7391620263ff87ca08143d725f2571` | FAIL |
| 11 | Independent verify | QI file listing | `b2e2125a8b2dd01e350d72666030364f676bf9e744bd306e3e19b3b609b4080d` | FAIL |
| 12 | No false final label | `grep` PREVIEW ONLY | `59520a0c1286b74589de112a1ba7a44265f7ec69e6a050d9b27b52e473696ff0` | PARTIAL |

## Measured holds

- G0: WANT, OBSTACLE, A→B recorded. Budget class MISSING. Day count MISSING.
- G0.5: sync, master-use, likeness, source-generation OPEN on placeholder path. Location, minors, drone, insurance UNVERIFIED. Publication `N`.
- Preview sizes: `OVA-BARI-POLISH-1080p.mp4` 181923068 bytes; `OVA-BARI-POLISH-4K.mp4` 993481685 bytes. Preview only.
- Weakest element: G0 budget class and day count still unselected. Cost to close: author names one of `S` / `M` / `L` and one integer day count, plus a real path or the word `waiver` on each G0.5 row.

## Next legal action

Author selects one budget class, one day count, and for each rights row either a real existing document path or the word `waiver`.
