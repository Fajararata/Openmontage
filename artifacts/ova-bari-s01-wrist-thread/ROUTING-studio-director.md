# ROUTING — studio-director escalation (design paint smear STOP)

**Task ID:** `ova-bari-s01-wrist-thread`  
**Date:** 2026-12-17  
**Verdict language:** SELF-CHECK — not PASS  
**QI:** not invoked by this seat; `QI-VERDICT.md` still absent (prior Ask-mode could not write)

## Escalation trigger

Design seat (`813a1af1-4c40-4b4e-b757-255f299bb233`) completed the **one authorized** source-plate paint pass per `DESIGN-REPAIR-PLAN.md` §5 and **STOPPED FOR SMEAR** (`BUILD-LOG-design.md`, `EVIDENCE.md`). Per plan §4: if design cannot restore wood grain without smear, design stops → studio-director holds for a **human plate painter** or holds the repair. Per plan §5 and BRIEF contract: **one** paint attempt per criterion; **no second design paint loop**. Engineering already at **second-FAIL stop** — **no third engineering script loop**.

## Prior ladder (unchanged facts)

| Stage | Outcome |
|-------|---------|
| Engineering `repair_s01_thread.py` | Attempts 1–2 **FAIL** criteria 2/3/5 → **STOP** (see `BUILD-LOG.md`) |
| Design-director | Published `DESIGN-REPAIR-PLAN.md` → modality **source-plate local paint** |
| Design paint (`paint_s01_source_plates.py`) | **One pass** → **FAIL** criteria 2/3/5 → **STOP FOR SMEAR** |

## Studio-director visual SELF-CHECK (2026-12-17)

Inspected full stills and wrist QC crops. Parent independent check corroborates (not treated as PASS).

| Asset | SELF-CHECK read |
|-------|-----------------|
| `qc/f0000_wrist.png` | Large **flat black circular socket**; thread meets socket with **bent / non-continuous** join; **brown clone patch** on hand breaks carved grain; not shot-12 clear-air grammar into one integrated oval. |
| `qc/f0048_wrist.png` | Same failure mode: black socket + **smear/clone** on wrist–hand transition. |
| `qc/f0096_wrist.png` | Same smear patch; **dark triangular discontinuity** at former attachment; join does not read as one continuous wine line from clear air into wrist carve. |
| `f0000.jpg` / `f0048.jpg` / `f0096.jpg` | Scene otherwise stable; wrist repair neighborhood is the only visible defect at rail scale. |
| Source `s01_in_0000.jpg` | Intact wood; thread still on **dorsal hand** (defect to fix remains valid on source plates under `source-plates/`). |

**Parent remeasure (accepted as measured, not PASS):** source hole `(652,874)` luma **19.9**; repaired same px luma **156.8**; repair hole neighborhood 21×21 min/mean/max **67.9 / 126.3 / 173.1**, count luma&lt;50 = **0** vs source neighborhood min **19.9**, count&lt;50 = **85**. **Luma fill ≠ wood integration.**

**SHA-256 (parent check, matches `BUILD-LOG-design.md`):**  
`f0000.jpg` `e2fee9c6…`; `f0048.jpg` `d563c4e2…`; `f0096.jpg` `d90aaf8a…`; `qc/f0000_wrist.png` `85dce3e2…`; `BUILD-LOG-design.md` `186732b5…`.

## Design paint ruling

| Item | Ruling |
|------|--------|
| Authorized attempts | **1 of 1 consumed** |
| BRIEF criteria 2, 3, 5 | **FAIL** (visual + overlay §6 FAIL-intent: smear, non-integrated wood, competing surface cue) |
| BRIEF criterion 1 | **PASS-intent only** (cameraman frozen; do not retarget) |
| BRIEF criterion 4 | **UNVERIFIED** (mp4 extract policy-blocked) |
| BRIEF criterion 6 | **UNVERIFIED** (splice blocked) |
| Second design paint loop | **NOT AUTHORIZED** |
| Third engineering loop | **NOT AUTHORIZED** |

**Frozen laterality (binding):** camera-left rail wrist; cameraman: visible arm is **anatomically right**. Do not retarget.

## HOLD — unblocks nothing downstream

**Primary path:** **Human plate painter** in a **full raster editor** (Photoshop, Affinity, Krita, etc.) — seam-aware clone/heal, hand-authored socket on per-frame wrist carve `(615,834)` / `(615,829)` / `(612,802)`, continuous clear-air join, shot-12 oval scale (~21×26 px). Start plates from `shot-verify` or `s01-repair/source-plates/*_source.jpg`, **not** accepted repair outputs.

**Alternate path:** **Hold the repair** — preserve source stills; leave criteria 2–5 open; no further automated or local-script degradation.

**Not authorized without new BRIEF + user waiver:** second design paint pass; `paint_s01_source_plates.py` iteration; third `repair_s01_thread.py` run; FLUX/Magnific (were unavailable/unkeyed); mp4/zip/wav; V6/Seedance; editorial splice; formal G8 true; publication.

## Seat status (blocked)

| Seat | Status |
|------|--------|
| **engineering-lead** | **BLOCKED** — second-FAIL stop; **no attempt 3** |
| **design** (G5c/d) | **STOPPED** — smear stop; **no second paint loop** |
| **design-director** | **HOLD** — local/automated modality exhausted; only human-painter HANDOFF or hold |
| **cameraman** (ORCH-C) | **HOLD** — `EVIDENCE-cameraman.md` frozen; clarify only if human painter asks |
| **editorial** | **BLOCKED** — criteria 2–5 FAIL; **no master splice** (criterion 6) |
| **colour-finishing** | **BLOCKED** — downstream of editorial |
| **music-sound** | **OUT OF SCOPE** — no audio touch |
| **production** (G5e) | **IN FLIGHT elsewhere** — do not spawn duplicate |
| **director / showrunner G8** | **Not unblocked** — formal G8 **false** |
| **V6 / Seedance** | **Paused** — zero-credits + repair open |
| **publication / G0.5** | **Closed** |
| **quality-inspector** | **Not spawned this seat**; parent may run; expect FAIL 2/3/5 until human plates |

## BRIEF criteria snapshot

| # | Subject | Studio-director ruling |
|---|---------|------------------------|
| 1 | Wrist target | PASS-intent (frozen) |
| 2 | Frame 0 visual | **FAIL** |
| 3 | Frames 48/96 visual | **FAIL** |
| 4 | Full 0–96 set | **UNVERIFIED** (blocked) |
| 5 | Geometry + crops | **FAIL** |
| 6 | Master splice | **UNVERIFIED** (blocked) |
| 7 | Scope creep | No second-FAIL signal (SELF-CHECK only) |

## Would-fail (active)

- Authorizing **second design paint** or **third engineering** iteration without waiver + BRIEF update.
- Treating darkened luma / covered hole as PASS while crops show smear, black flat socket, clone patch, or broken join.
- Thread landing on dorsal hand or dual-attachment read on QC 0/48/96.
- Retargeting away from camera-left rail wrist / anatomical-right qualification.
- Mp4 probe/write, recut, audio, V6 generate, publication, or formal G8 true while hold active.
- Studio-director issuing **PASS**.

## Residual risk

Neither OpenCV inpaint nor translated-neighbor clone reproduced mixed boundary grain under the removed thread/socket. Human paint or hold is the only paths left without new generative keys or policy change on mp4 extract.

## Sign-off (studio-director)

**HOLD** for **human plate painter** (recommended) or **hold repair**. Pipeline downstream of still repair remains closed. Polish master **not** claimed fixed.

**SELF-CHECK — not PASS**