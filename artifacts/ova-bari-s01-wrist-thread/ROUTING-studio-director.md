# ROUTING — studio-director escalation (engineering second FAIL)

**Task ID:** `ova-bari-s01-wrist-thread`  
**Date:** 2026-12-17  
**Verdict language:** SELF-CHECK — not PASS  
**QI:** not invoked by this seat (parent may launch separately)

## Escalation trigger

`HANDOFF-engineering-lead.md` and `BUILD-LOG.md` record **two** full repair regenerations after cameraman `EVIDENCE-cameraman.md`. Both failed visual QC on the same wrist crops and full frames 0/48/96. Per contract: second FAIL on a BRIEF criterion → studio-director; **default: stop repair iteration in engineering-lead**. No waiver recorded; **no third engineering-lead iteration authorized**.

## Second-FAIL ruling (BRIEF criteria)

| Criterion | Subject | Second-FAIL? | Rationale |
|-----------|---------|--------------|-----------|
| **1** | Wrist target defined (cameraman) | **No** | Written target and carve zone in `EVIDENCE-cameraman.md`; intent PASS-only. Not an engineering repair criterion. |
| **2** | Frame 0 wrist attachment (visual) | **Yes** | Attempt 1: dorsal offset + legacy hole. Attempt 2: smeared inpaint patch, short diagonal join, socket on hand plane; parent + seat visual SELF-CHECK FAIL. |
| **3** | Frames 48 and 96 (visual) | **Yes** | Same failure mode on `qc/f0048_wrist.png`, `qc/f0096_wrist.png` across both attempts; frame 96 join column drift noted in BUILD-LOG. |
| **4** | Full shot 01 set 0–96 | **No** (blocked) | Mp4 extract policy-blocked; UNVERIFIED. Not exhausted via two repair FAILs on 0/48/96 spot set. |
| **5** | Script geometry + crops | **Yes** | Attempt 1: fixed offset / dual-read thread. Attempt 2: `find_wrist_joint()` anchored but mask/inpaint smear and join grammar still fail decider (script review + criterion 2 crops). |
| **6** | Master splice | **No** (deferred) | Editorial/mp4 write blocked; UNVERIFIED. |
| **7** | No scope creep | **No second-FAIL** | Engineering scope stayed in s01-repair; no escalation on creep (SELF-CHECK only until QI/git decider). |

**Parent remeasure (accepted as measured):** source hole `(652,874)` luma 19.3; carve darkest `(615,834)` luma 12.0; legacy offset `(630,850)` luma 130.0. Post–attempt-2 repair hole neighborhood luma 64.3, min 55.7, count luma&lt;50 = 0 — hole darkened but **flat smear**, not invisible wood integration.

## Repair iteration

| Lane | Ruling |
|------|--------|
| **engineering-lead** (`repair_s01_thread.py` loop) | **STOP** — criteria 2/3/5 second-FAIL; do not authorize attempt 3. |
| Alternative repair (manual plate, FLUX i2i, smaller masks, external paint) | **Not blocked** — must be a **new seat / new HANDOFF**, not continuation of the same engineering iteration counter. |

## Unblocked next

| Seat | Status |
|------|--------|
| **design-director** | **RUN NOW** — see `HANDOFF-design-director.md`. Own prop/socket grammar, acceptable integration (no smear patch), and repair **modality** after script path exhaustion. |
| **engineering-lead** | **BLOCKED** — second-FAIL stop; no respawn without studio-director waiver + new BRIEF criteria. |
| **cameraman** | **HOLD** — wrist definition frozen unless design-director requests a narrow clarification (no remeasure unless new plates). |
| **design** (G5c/d) | **BLOCKED** until design-director publishes modality + acceptance overlay. |
| **editorial** | **BLOCKED** — criteria 2–5 not met; no splice. |
| **colour-finishing** | **BLOCKED** — downstream of editorial. |
| **quality-inspector** | **May run** when parent invokes — BUILD-LOG exists; expect formal FAIL on 2/3/5. |
| **production** | **IN FLIGHT elsewhere** — do not duplicate. |

## Would-fail (unchanged + active)

- Authorizing a **third** `repair_s01_thread.py` iteration without waiver and BRIEF update.
- Treating luma-only hole fill as PASS while wrist crops show smear, diagonal join, or hand-plane socket.
- Thread on dorsal hand or visible legacy hole on QC crops 0/48/96.
- Mp4/zip/wav write, V6/Seedance, recut, audio, or formal G8 true without user reopen.
- Studio-director or repair author issuing PASS.

## Residual risk

Automated inpaint + redraw on warm wood/skin may be the wrong modality; full-frame thread masking may be unavoidable for one continuous plate read. Frame 0–96 coverage remains UNVERIFIED until extract policy changes.

**SELF-CHECK — not PASS**