# EVIDENCE — face, duplicate, blink inspection

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-20T01:25:00Z  
**JSON pair:** `/tmp/ova-qc-cmds/EVIDENCE.json` used only to compute rollup; tracked copy of rows is this file.

Author statements, verbatim:

```
uxxi es scene, yev togh bolor achqi tesarannerum beat-i snare-i arki vra achqy tarti,check and veridy ara bolor scenery ultradetailed
correct all characters face and dont make dublicated characters an whole movie
```

Picture was not rewritten. mp4/wav/zip writes remain blocked. Polish MP4s remain preview only.

## Findings

- Attached still matches shot 20 `Միկրոֆոնը`, window 104.042–108.083. Attachment sha256 `74606d5c9b83061c31cadce3613be965f8c6bfdb394d471fa48d200ba573efb2`. Polish mid sha256 `bff90c6097f55b2315420a5f827ca85f5d9af23925460b1a2c4259c80add7ac6`.
- Shot 20 hero lids stay a downward slit. Microphone slit stays open. Snares inside the window: 0.
- Eye scenes s04 and s20 have 0 snares. s06 shelf eye is open on `s06_01` and `s06_48`. s13 door eye is open on `s13_16` and hidden on `s13_17`; that is one close sample, not a blink on all 10 snares. s25 ceiling eye is absent on `s25_01` and open later.
- Close-up hero on s01/s12/s20/s22 holds one carved face. Wide-shot hero on s13/s16/s19/s24 is smoother, with a shorter beard.
- Shot 13 mid shows two unmasked men with the same balding head and beard. Scene plan asks for two masked guards.
- Shot 15 mid shows two masked guards with the same pale mask and mirrored lean.
- Clerk is unmasked with glasses in s05 and masked in s07.
- King face in s23 is more geometric than s09/s20.
- 25 polish midpoint stills exist. Frame-by-frame temporal QC of every shot is UNVERIFIED.

## Evidence rows

| Criterion | Command | output_hash | Verdict |
|---|---|---|---|
| G0 budget class and day count | `grep -nE 'Named WANT\|Named OBSTACLE\|Named state change\|Budget class\|Day count\|G0 status\|Current author' projects/ova-bari-final-polish/artifacts/showrunner/BRIEF.md` | `8eff565ca25ddf6e05eb6b9391631e455c0de701bb4bae41e1901c1265b026b0` | FAIL |
| G0.5 rights closed | `grep -nE 'G0.5 status\|Sync license\|Master-use license\|Likeness / artist\|Source-generation\|Publication intent\|Current author' projects/ova-bari-final-polish/artifacts/G0.5-RIGHTS.md` | `23ac08c57c782f7671945285113881f7d5d43ccaf2207e3fbb9d3f16d3e74275` | FAIL |
| Attached still is shot 20 | sha256 + 320x180 MAE of attachment against polish stills | `cbeb72f481243d8b6bcefb15b217082400e4f58c04947fa1f7045ad75aeb3c7e` | PASS |
| Shot 20 picture corrected | list renders and repair/blink filename hits | `a1727a0525292b34126cab9d4822ac63b65c5c667b0c226403467c1a97d94d3b` | FAIL |
| Eye scenes blink on snare | audiomap `drum == "snare"` windows plus eye-still hashes | `8fe3aaed16ec7a17e20d529a7f6cc5249b2d0540b3dedb348e0cd4e8b3c5186c` | FAIL |
| 25 shots inspected | sha256 of 25 polish midpoint JPEGs | `dafd308bc8a20ffa38507786de38f57517178e97409e26deee8a906dbc723073` | PARTIAL |
| Character faces consistent | sha256 of face crops | `ea4787b789f40b64e5ba53883075277772a109ed5a3b4d6a9d4ba9f34a3a125d` | FAIL |
| No duplicated characters | sha256 of guard stills plus scene_plan grep | `d84d82c5ccefe631698a51fc8cb0dc4b7acbd74c682e5504bd389060a9cd9355` | FAIL |
| Corrected master written | list preview mp4 sizes | `c9b0406a7b2629e0555ef11fe229541c559af663df5fdd19dd53fe3edf0f6669` | FAIL |
| No false final label | `grep -nE 'PREVIEW ONLY\|labeled final\|Picture rewrite' projects/ova-bari-final-polish/artifacts/showrunner/BRIEF.md` | `8b4df425efd03cb111965d83fa57ba2e878e13c38bdfcd8369d3c73dc8050a0e` | PARTIAL |

Computed rollup line: `FAIL`

## Next legal action

Author selects one budget class, one day count, and for each rights row either a real existing document path or the word `waiver`. Face correction, duplicate replacement, shot 20 repair, and snare blinks stay held.
