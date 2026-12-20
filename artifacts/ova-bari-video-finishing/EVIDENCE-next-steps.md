# EVIDENCE — next necessary steps request

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-20T02:04:00Z

Author statement, verbatim: `next ara bolor anhajesht qaylker i congirm`

The necessary legal step at this gate is showrunner intake. That intake is recorded. Budget class, day count, rights paths, and waivers were not supplied. Downstream finishing steps stay held.

## Evidence rows

| # | Criterion | Command | output_hash | Verdict |
|---|---|---|---|---|
| 1 | G0 recorded | `grep` showrunner BRIEF | `f00c2e787362071a0319988922e53f43b313da02e24710d50279e591159fc06e` | FAIL |
| 2 | G0.5 rights closed | `grep` G0.5-RIGHTS | `c080069acb5b1dae824ab2277697e31c01339a69f2f1ae41d07ed6c011d6865e` | FAIL |
| 3 | Magnific connected | mcp.json + GetDynamicTools pattern magnific | `31e904d0358feb9317af0e156c1f89cbf6d9c822d6e7492e2889d7351b8d10f1` | FAIL |
| 4 | Write policy for delivery | APPROVALS intake row + named write-waiver count 0 | `5ddf86c2c8876bbf785b2a370d100fb65a03f52890beb6bc50cb45c578e746be` | FAIL |
| 5 | G2 music lock | `grep` G2 MUSIC LOCK | `a23fece6373bc2f24ad80e8d93e242a4e311e673496b7bdb3a769c247e8942e5` | FAIL |
| 6 | G6 editorial | `grep` CUT-LOG | `837a25e54b7d070074be9c483aefcecbfb804b013196d10e8971a61447788348` | FAIL |
| 7 | Shot 01 repair | `grep` s01 EVIDENCE | `5423f246ec5b1047af1750c1cfbdb8172ec5c3f36861c1686367660c47f297a4` | FAIL |
| 8 | G10 colour | `grep` SIGN-OFF | `c2f596e75606d9f4f744ee2cf6da2cc3dc5e2f24e4b460fc34ae92508ff75191` | UNVERIFIED |
| 9 | Magnific finishing ops feasible | BUILD-LOG finishing hold; sizes not remeasured this turn | `3bc53efb9117ba42cbd6f0be9662f51fa10bf65e263719f1f3167ab98ad3ff54` | UNVERIFIED |
| 10 | G11 QC + G12 | `grep` showrunner APPROVALS | `154059cbc97817d48c2ff819351002881cfe17c219a379a15546bd9931cc6418` | FAIL |
| 11 | Independent verify | QI evidence listing | `3048af42d1efb1eb2540c596d5054f3ba9067d3f946ce0f243a16d84741d7430` | FAIL |
| 12 | No false final label | `grep` PREVIEW ONLY | `5eeb2deae9e2b0920c0d3bddef8c5776d2f32ddd98b2b2556992161583502f8f` | PARTIAL |

Computed rollup line: `FAIL`

## Next legal action

Author selects one budget class, one day count, and for each rights row either a real existing document path or the word `waiver`.
