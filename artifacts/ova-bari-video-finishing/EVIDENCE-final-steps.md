# EVIDENCE — final-steps request

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-20T01:35:00Z

Author statement, verbatim: `go final steps and sow me`

This statement does not close G0 or G0.5. Final steps stay held. Existing polish renders may be shown only as preview.

A this-turn shell probe of the preview files was rejected: `Blocked by studio policy: write of mp4/zip/wav`. Current size and sha256 are UNVERIFIED this turn.

## Evidence rows

| # | Criterion | Command | output_hash | Verdict |
|---|---|---|---|---|
| 1 | G0 recorded | `grep` showrunner BRIEF | `cc054233b9a967a0a2787a5aa4375d0ce5c85b5e46c2b99d2d3a83a2b1cde044` | FAIL |
| 2 | G0.5 rights closed | `grep` G0.5-RIGHTS | `838f1c5116b9a2431d652a306356e1a44f60f5bcb5038a26a95121089c7910e2` | FAIL |
| 3 | Magnific connected | mcp.json + GetDynamicTools pattern magnific | `f01fb418bb170b9dff075cd2a7f0adaef7ec08c691884d4b4ef03868587cb627` | FAIL |
| 4 | Write policy for delivery | policy probe rejection + no named write waiver | `040e2baef660ce062efbbdfbe372a8a4557efb5b31c567c0a85885826b8ce38d` | FAIL |
| 5 | G2 music lock | `grep` G2 MUSIC LOCK | `a23fece6373bc2f24ad80e8d93e242a4e311e673496b7bdb3a769c247e8942e5` | FAIL |
| 6 | G6 editorial | `grep` CUT-LOG | `837a25e54b7d070074be9c483aefcecbfb804b013196d10e8971a61447788348` | FAIL |
| 7 | Shot 01 repair | `grep` s01 EVIDENCE | `5423f246ec5b1047af1750c1cfbdb8172ec5c3f36861c1686367660c47f297a4` | FAIL |
| 8 | G10 colour | `grep` SIGN-OFF | `c2f596e75606d9f4f744ee2cf6da2cc3dc5e2f24e4b460fc34ae92508ff75191` | UNVERIFIED |
| 9 | Magnific finishing ops feasible | BRIEF plan grep; sizes not remeasured | `898f3a6c036b17e6005a20d81046d7af9a9ae7eb287914800fcba17d4b51a3ad` | UNVERIFIED |
| 10 | G11 QC + G12 | `grep` showrunner APPROVALS | `cd93db69d70db32b3af64adc898c70a13609ba43da2f841fadb6d1cc988f20d0` | FAIL |
| 11 | Independent verify | QI evidence listing | `3048af42d1efb1eb2540c596d5054f3ba9067d3f946ce0f243a16d84741d7430` | FAIL |
| 12 | No false final label | `grep` PREVIEW ONLY | `d250f34cc2f42264f8a51c181b6d4a0708c5c78e7b65f97a483341babe2d05e9` | PARTIAL |

Computed rollup line: `FAIL`

## Next legal action

Author selects one budget class, one day count, and for each rights row either a real existing document path or the word `waiver`.
