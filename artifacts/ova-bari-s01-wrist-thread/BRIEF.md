# BRIEF — Shot 01 left-wrist thread continuity (Ով ա բարի / ova-bari-final-polish)

**Task ID:** `ova-bari-s01-wrist-thread`  
**Branch:** `cursor/ova-bari-final-polish`  
**Class:** five-stage (approved exception repair on watchable ASTRA polish; formal G8 picture lock **false**)  
**Scope:** Shot 01 only, frames **0–96** (inclusive). User-approved: reattach wine thread to **left wrist** on all shot 01 frames.  
**Out of scope:** Recut, audio re-encode, mp4/zip/wav write (studio policy block), V6 Seedance generate (paused), publish, PR.

## Intake

Continuity defect on frame 0 (and shot 01): vertical wine thread sockets into a hole on the **back of the left hand** on the rail, not the articulated **left wrist** joint. V6 shot 01 requires one red LEFT wrist line on the visible wooden wrist. Shot 12 (`assets/images/shot-verify/s12_in_1381.jpg`) is the continuity reference for wrist socket grammar.

Repair stills live under `projects/ova-bari-final-polish/assets/images/s01-repair/` (script: `repair_s01_thread.py`). **Master polish mp4 is not claimed fixed** until editorial splice is allowed and measured.

## Gate

| Item | State |
|------|--------|
| Watchable lock | ASTRA polish 16:9, 24 fps, 3548 frames — **UNVERIFIED** (no ffprobe this seat) |
| Formal G8 picture lock | **false** |
| G0.5 rights | **OPEN** (publish closed) |
| This work sits in | **G11 QC remediation** with **user-approved G8 exception** for shot 01 still/plate repair only (no new cut grammar) |

**Unblocked (this task):** — **none** — updated 2026-12-17 studio-director HOLD (`ROUTING-studio-director.md`; design paint smear STOP)

| Seat | Status |
|------|--------|
| **Human plate painter** (external) | **HOLD — preferred unblock** — full raster editor; seam-aware grain + wrist socket on frames 0/48/96 from `shot-verify` or `source-plates/`; see `DESIGN-REPAIR-PLAN.md` §6. **Or** hold repair entirely (user choice). |
| **engineering-lead** | **BLOCKED** — second-FAIL stop in `BUILD-LOG.md`; **no third script iteration**. |
| **design** (G5c/d) | **STOPPED** — one authorized paint pass FAIL (smear); **no second paint loop** (`BUILD-LOG-design.md`). |
| **design-director** | **HOLD** — local/automated modality exhausted; human painter HANDOFF only if user assigns external paint. |
| **cameraman** (ORCH-C) | **HOLD** — `EVIDENCE-cameraman.md` frozen; camera-left rail wrist, anatomically right arm; no retarget. |
| **production** (G5e) | **IN FLIGHT** elsewhere — do not spawn a second production seat. |
| **editorial** | **BLOCKED** — criteria 2–5 FAIL; mp4 splice (criterion 6) deferred. |
| **colour-finishing** | **BLOCKED** — downstream of editorial. |
| **music-sound** | **OUT OF SCOPE** — no audio touch. |
| **V6 / Seedance** | **Paused** — repair + credits gate. |
| **publication / G0.5** | **Closed**. |
| **director / showrunner G8** | **Not unblocked** — formal G8 **false**; exception was shot-01 still repair only. |
| **quality-inspector** | **Not spawned** from studio-director; parent may run; `QI-VERDICT.md` missing; expect FAIL 2/3/5 until human plates. |

Hollywood macro: watchable polish assumed upstream; **active lane = G11 QC remediation** with user-approved **G8 exception** (still/plate only). **G0.5 OPEN** → publication closed. **G12** closed until G0.5 + evidence chain.

**Would fail:**

- Thread still on dorsal hand or false hand hole visible on any inspected wrist QC crop (0, 48, 96).
- Any edit outside frames 0–96 or any audio touch.
- Claiming polish master fixed without mp4-safe splice evidence.
- V6 generation before Seedance Unlimited zero-credits confirmation.
- Studio-director or repair author issuing PASS.

## Acceptance criteria

Each criterion names the decider. Numbers from tools only; else UNVERIFIED.

1. **Wrist target defined (cameraman)** — Written ruling: in shot 01 rail framing, “left wrist” = camera-left arm, socket on the **wooden wrist joint** at the rail (proximal to hand), matching shot 12 reference and V6; not knuckle/dorsal hand. Decider: `HANDOFF-cameraman.md` EVIDENCE section.

2. **Frame 0 wrist attachment (visual)** — On `s01-repair/qc/f0000_wrist.png` (and full `f0000.jpg`): single wine thread enters **wrist joint**; **no** thread termination or dark socket on back of hand; inpainted hand surface has no legacy hole. Decider: cameraman + QI pixel review of those paths.

3. **Frames 48 and 96 (visual)** — Same as (2) on `qc/f0048_wrist.png`, `qc/f0096_wrist.png`. Decider: cameraman + QI.

4. **Full shot 01 set** — When per-frame sources exist for 0–96, repair outputs cover **every** frame in range with stable wrist socket (no hand hole). Decider: `python3 projects/ova-bari-final-polish/assets/images/s01-repair/repair_s01_thread.py` exit 0 + directory listing of outputs; QI spot-check ≥3 frames (0, mid, 96).

5. **Script geometry** — Repair must anchor path termination to **wrist joint coordinates**, not `find_hole()` hand socket as line endpoint; hand hole inpainted fully. Decider: engineering-lead diff review of `repair_s01_thread.py` + criterion (2) crops.

6. **Master splice (deferred)** — Polish mp4 frames 0–96 replaced, duration ±1 frame, audio stream untouched. Decider: editorial log + ffprobe when policy unblocks (otherwise **UNVERIFIED**, not PASS).

7. **No scope creep** — No changes outside shot 01 frames; no new dependencies without approval. Decider: `git diff --stat` on branch.

## References

- Source verify: `projects/ova-bari-final-polish/assets/images/shot-verify/s01_in_0000.jpg`, `s01_mid_0048.jpg`, `s01_out_0096.jpg`
- Continuity: `projects/ova-bari-final-polish/assets/images/shot-verify/s12_in_1381.jpg`
- Repair: `projects/ova-bari-final-polish/assets/images/s01-repair/f0000.jpg`, `qc/f0000_wrist.png`