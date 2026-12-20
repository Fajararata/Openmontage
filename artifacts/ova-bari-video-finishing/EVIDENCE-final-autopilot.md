# EVIDENCE — final-show request + autopilot

Verdict: SELF-CHECK — not PASS

**Task ID:** `ova-bari-video-finishing`  
**Timestamp:** 2026-12-20T02:24:55Z  
**JSON pair:** `artifacts/ova-bari-video-finishing/EVIDENCE-final-autopilot.json`  
**JSON sha256:** `8a43b93b77004da21fe80226cf1c223d91afa8017d77e846a3d1ba479e5a4ae0`

Author statement, verbatim: `/autopilot`

Prior unanswered author statement, verbatim: `make final edited and polished all show me`

QuickTime holds `projects/ova-bari-final-polish/renders/OVA-BARI-POLISH-1080p.mp4` size 181923068. `lsof` matching-line sha256 `c3341de60378cde8d62ae27ebf48f735d47ec4342bb0a3777340a7841560c6f3`. Playback frames were not independently watched. The file is preview only.

Local HEAD before this evidence commit: `26bb68dcb59fc932e41db88483b739f26e689b57`. Origin: `7f02a698cc54c691a8b1138b96d8ae382b2e9968`. `gh auth status`: not logged in. Open PR: none. Autopilot conflict, comment, and CI checks are unmeasured because no open PR exists.

Day count, rights paths, and waivers were not supplied. No new master was written. Quality Inspector was not spawned.

Roll-up is computed by `~/.cursor/rollup.sh artifacts/ova-bari-video-finishing/EVIDENCE-final-autopilot.json 12`.

Computed rollup line: `FAIL`

## Evidence rows

| # | Criterion | Command | output_hash | Verdict |
|---|---|---|---|---|
| 1 | G0 recorded | `grep` showrunner BRIEF | `994d6338636b0393e3d4182ce6bf798673213db298950aefae293b08be4d404c` | FAIL |
| 2 | G0.5 rights closed | `grep` G0.5-RIGHTS | `440f1ad02683747625202aab005d7779619e4ef982f0b23786ae327c0eff3fce` | FAIL |
| 3 | Magnific connected | mcp.json + GetDynamicTools pattern magnific | `f83a4eecdd45e1d4f22b0994ba94ebd049946939e8da2b6f4eece9658523618a` | FAIL |
| 4 | Write policy for delivery | APPROVALS + BRIEF write/waiver grep | `8e58366af3abc04aa9d0f5ec07722aeb8a327abf58f76cc676a5a80b0ae85920` | FAIL |
| 5 | G2 music lock | `grep` G2 MUSIC LOCK | `a23fece6373bc2f24ad80e8d93e242a4e311e673496b7bdb3a769c247e8942e5` | FAIL |
| 6 | G6 editorial | `grep` CUT-LOG | `837a25e54b7d070074be9c483aefcecbfb804b013196d10e8971a61447788348` | FAIL |
| 7 | Shot 01 repair | `grep` s01 EVIDENCE | `ca4da8c1333180ec330e2d6bb8d1d3080d75f2e50b5d4e9e5202fd830240fd7c` | FAIL |
| 8 | G10 colour | `grep` SIGN-OFF | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | UNVERIFIED |
| 9 | Magnific finishing ops feasible | python `stat` sizes; 1080p 181923068; 4K 993481685 | `0016b964aae4214b26c4b264500295c89659d8ce2762d1b2849d03c262497dcb` | FAIL |
| 10 | G11 QC + G12 | `grep` SIGN-OFF | `8771d87ec29a1d7e5b395aed9c8ac5d88bb8a1c37b37f199688a26cb14c91725` | FAIL |
| 11 | Independent verify | QI file listing | `4d66582c73b2f18227819f3bb61e6ad74da68d72fe895687ac9ecb7fc8a3ffba` | FAIL |
| 12 | No false final label | `grep` PREVIEW ONLY | `98cc3b75bdce459ab7e20657dc52a57d9bd9b206128511f2a888592ed9a1ef07` | PARTIAL |

## Measured holds

- G0: budget class S recorded. Day count MISSING.
- G0.5: final-show and autopilot requests recorded. No evidence path. Waiver word absent. Publication `N`.
- Weakest element: G0 day count still unselected.
- Autopilot: no open PR; `gh` not logged in; local branch ahead of origin.

## Next legal action

Author supplies one day count, and for each rights row either a real existing document path or the word `waiver`.
