# DESIGN-REPAIR-PLAN — Shot 01 wrist thread

**Task ID:** `ova-bari-s01-wrist-thread`  
**Seat:** design-director  
**Date:** 2026-12-17  
**Verdict language:** SELF-CHECK — not PASS  
**QI:** not invoked by this seat  
**PASS issued:** no

This plan chooses the next repair modality after engineering-lead second-FAIL on BRIEF criteria 2, 3, and 5. It does not repair stills and does not claim the polish master fixed.

---

## 1. Frozen target (do not retarget)

Operational “left wrist” remains the **camera-left / screen-left rail arm** in shot 01. Cameraman ruling: that visible arm is **anatomically the performer’s right arm**. Attachment is the articulated wooden **wrist joint** on the transverse carve line immediately proximal to the hand, not the knuckle plane, dorsal hand, or legacy hand hole.

Representative frame-0 carve center from `EVIDENCE-cameraman.md`: native `(615, 834)`, zone about `x=608–616, y=831–835`. Engineering remeasure (BUILD-LOG): frame 0 darkest carve `(615, 834)`; frame 48 `(615, 829)`; frame 96 `(612, 802)`. Shot 12 (`s12_in_1381.jpg`) supplies **socket grammar only** (joint-relative landing, single oval, clear-air thread). It does not supply shot 01 screen coordinates or the same anatomical limb.

---

## 2. Current visual SELF-CHECK (not accepted)

Inspected this seat, 2026-12-17:

| Path | Read |
|------|------|
| `s01-repair/f0000.jpg` + `qc/f0000_wrist.png` | Large smeared inpaint rectangle over wrist/hand; short diagonal join; undersized socket; no clean wood. |
| `s01-repair/f0048.jpg` + `qc/f0048_wrist.png` | Same smear patch and diagonal join. |
| `s01-repair/f0096.jpg` + `qc/f0096_wrist.png` | Same smear; BUILD-LOG notes join x locked to `612` instead of the source thread column near `655`. |
| Source `shot-verify/s01_in_0000.jpg` (and mid/out 0048/0096) | Intact carved wood; one wine thread still landing on the **dorsal hand**. These are the repair plates. |
| Grammar `shot-verify/s12_in_1381.jpg` | One dark oval socket on the wrist carve; thread lands at socket center; clear-air run. |

Parent/studio-director measured post-repair hole neighborhood luma ~64 vs source hole ~19. Luma fill without wood integration is not acceptance.

`DESIGN-BOOK.md`, `PROP-LIST.csv`, and `CONT-TRACK.csv` still describe the earlier residual dorsal-hole state. Attempt-2 smear is the live defect. Prop **rules** are unchanged (see §7).

---

## 3. Tool verification (this machine, this seat)

Registry discover via `.venv/bin/python` on 2026-12-17:

| Capability | Result |
|------------|--------|
| `flux_image` | Tool **exists**. Status **UNAVAILABLE** (`FAL_KEY` unset). Schema is **text-to-image** (`flux-pro/v1.1`, `flux/dev`, `flux-pro`). **No i2i / inpaint / mask**. |
| FLUX.2 i2i | **Not present** as a registry tool. Not claimed runnable. |
| Magnific MCP | **Not connected**. `~/.cursor/mcp.json` servers: `ace-studio`, `audio-mixing-mastering`, `local-fleet`, `logic-pro`. No Magnific key in environment. |
| Other `image_edit` providers (`openai_image`, `ideogram_*`, `gemini_*`, `grok_image`, `qwen_image_21`, `atlas_*`, …) | All **UNAVAILABLE**. |
| `image_selector` / `image_gen` | **UNAVAILABLE**. |
| Local raster | `.venv` OpenCV 5.1.0 + PIL 13.0.0 **available**. No Photoshop / Krita / GIMP / Affinity in `/Applications`. Preview.app present (markup only). CapCut present — **out of scope** (recut forbidden). |

Credits: **not spent**. Generative i2i is **not** a start-now path.

---

## 4. Chosen modality

**Name:** source-plate local paint (tight masks + clone/heal + drawn socket).  
**Class:** per-frame plate paint on existing stills.  
**Rejected as next path:** third `repair_s01_thread.py` loop; FLUX.2 i2i; Magnific; any paid image_edit; V6/Seedance; full-frame regenerate.

### Why this path

Two automated mask/inpaint regenerations produced smear, a short diagonal join, and a small socket. Generative editors are either missing, T2I-only, or unkeyed. Source plates `s01_in_0000.jpg`, `s01_mid_0048.jpg`, `s01_out_0096.jpg` still hold intact wood grain and the original clear-air thread. The defect is local: dorsal-hand hole + lower thread landing. Repair must start from those **source** stills.

### Who executes

**design** (G5c/d) — new HANDOFF, not engineering-lead respawn.  
See `artifacts/ova-bari-s01-wrist-thread/HANDOFF-design.md`.

### Tools design may use

- Copy source still → working plate under `projects/ova-bari-final-polish/assets/images/s01-repair/` **without** running `repair_s01_thread.py`.
- Hand-authored binary mask PNGs (wrist/hand local only).
- OpenCV / PIL clone from neighboring wood, seam-aware heal, socket oval, thread join.
- QC crops with the same wrist-crop origins already used (`f0000` origin `(550,760)` per cameraman).

### Tools / methods design must refuse

- `repair_s01_thread.py` and any third engineering script iteration.
- Broad wine-threshold masks over warm wood/skin (attempt-2 failure mode).
- Large-radius `cv2.inpaint` that flattens grain into a gray/brown rectangle.
- `flux_image`, Magnific, any image_edit API, GenerateImage full-frame remake.
- Mp4/zip/wav write or probe; V6/Seedance; recut; audio; publication; formal G8 true.
- Retargeting to camera-right or claiming anatomical “left” without the cameraman qualification.

### Build-now scope

| Item | Start now? |
|------|------------|
| Frames **0, 48, 96** from existing `shot-verify` source stills | **Yes** — plates on disk; local OpenCV/PIL; zero credits. |
| Every frame **0–96** (BRIEF criterion 4) | **No** — polish mp4 extract is policy-blocked. UNVERIFIED. |
| Master splice (criterion 6) | **No** — editorial/mp4 write blocked. |

This is **not** a full user-hold of the spot-still repair. Criterion 4 remains a **partial hold** until extract policy changes. If design cannot restore wood grain without smear, design stops and studio-director holds for a **human plate painter** in an external raster app (none installed here).

---

## 5. Repair procedure (binding for design)

1. **Plate in:** `shot-verify/s01_in_0000.jpg`, `s01_mid_0048.jpg`, `s01_out_0096.jpg`. Do not start from smeared `s01-repair/f0000.jpg` / `f0048.jpg` / `f0096.jpg`.
2. **Keep** the source clear-air thread column and hair-adjacent occlusion already on the source plate. Do not redraw a brighter overlay down the face.
3. **Mask A (tight):** legacy dorsal-hand hole + short hand-bound thread only. Stay off sleeve, rail, fingers silhouette, and uninvolved grain.
4. **Restore wood** in mask A by cloning neighboring source grain and carve lines. Healed hand must read as carved wood, not a flat patch.
5. **Mask B (tight):** last centimeters of thread as it approaches the hand, only as needed to re-land on the wrist.
6. **Socket:** one dark oval centered on the **per-frame wrist carve** (cameraman zone on frame 0; measured carve on 48/96). Scale to shot 12 grammar (BUILD-LOG shot 12 oval bbox about `21×26` px). Forbidden: 12×8 px token ellipse.
7. **Join:** continuous wine thread from the preserved clear-air column into that socket center. Forbidden: short diagonal stub, dual lines, landing distal to the carve.
8. **Hue/weight:** keep source / shot-12 oxblood family. Source frame-0 clear-air median BGR `(66, 88, 136)` (BUILD-LOG). Shot 12 core previously measured about RGB `(50–53, 3–5, 2–3)`. Forbidden: bright magenta overlay `(110–112, 49–50, 60–62)`. Line weight 2–3 px at 1920×1080.
9. **Write** repaired stills to `s01-repair/f0000.jpg`, `f0048.jpg`, `f0096.jpg` and QC `qc/f0000_wrist.png`, `qc/f0048_wrist.png`, `qc/f0096_wrist.png`, plus matching head crops. Record commands in a **new** design BUILD-LOG (do not append a third engineering attempt).
10. Stop after **one** design paint attempt per criterion. Second FAIL → studio-director. Design does not issue PASS.

---

## 6. Acceptance overlay — wrist QC

Deciders remain cameraman + QI (parent). Design and design-director issue **SELF-CHECK only**.

Apply to full stills `f0000.jpg` / `f0048.jpg` / `f0096.jpg` **and** QC crops `qc/f0000_wrist.png` / `qc/f0048_wrist.png` / `qc/f0096_wrist.png`.

### PASS-intent (all required)

1. **Single attachment:** exactly one wine thread and exactly one socket. No second dark cue on the dorsal hand or knuckle plane.
2. **Landing:** socket center sits on the camera-left wooden **wrist carve** immediately proximal to the hand. Frame 0 zone ~ native `x=608–616, y=831–835` (center `(615,834)`). Frames 48 and 96 use that frame’s carve, not a fixed offset from the old hole.
3. **Shot 12 grammar:** oval socket large enough to read as the shot 12 wrist socket (order of ~21×26 px, not a 12×8 speck); thread meets the socket **center**; seam continues into the joint.
4. **Join continuity:** thread arrives as one continuous run from clear air into the socket. No short diagonal spur from a remaining vertical hand column.
5. **Wood integration:** former hole neighborhood matches surrounding carved grain, value, and lighting. No rectangular smear, no elevated flat luma patch, no plastic blur.
6. **Thread look:** 2–3 px clear-air weight; dark oxblood / wine, not bright magenta; subordinate to wood and practicals.
7. **Occlusion:** source hair/ear adjacency preserved. No new constant overlay painted across face or hair.
8. **Scope:** only shot 01 stills in the authorized set; wardrobe, rail, mic, hall unchanged.

### FAIL-intent (any one fails the crop)

- Smear / inpaint patch on wrist or hand.
- Dual attachment read (wrist socket **and** hand hole, or two threads).
- Socket on dorsal hand, knuckle, or `(630,850)`-class hand-plane offset.
- Undersized socket, floating socket, or socket that does not sit on the carve.
- Short diagonal join; broken thread; thread ending in air above the joint.
- Residual hole, dark speck, or luma-only fill that does not restore wood.
- Bright magenta thread or weight outside 2–3 px family.
- Any edit that retargets camera-left / anatomical-right ruling.

Luma-only “hole gone” without the overlay above is **FAIL**.

Head crops remain part of optical QC: `qc/f0000_head.png` and siblings must keep source occlusion.

---

## 7. PROP / DESIGN continuity

**Prop rules unchanged.** Modality does not alter dramatic function or grammar:

- One wine-red control thread.
- One wrist-joint socket on the camera-left rail wrist carve.
- No dorsal-hand hole.
- Shot 12 = socket grammar, not mirrored laterality.

`DESIGN-BOOK.md` and `PROP-LIST.csv` were **not** rewritten this seat. Design updates **current_state / continuity_status** after new plates exist. Do not write “master fixed.”

---

## 8. Hand-back

| Field | Ruling |
|-------|--------|
| Next seat | **design** (G5c/d) |
| HANDOFF | `artifacts/ova-bari-s01-wrist-thread/HANDOFF-design.md` |
| Build start now | **Yes**, frames 0 / 48 / 96 only |
| User hold | **Partial:** full 0–96 extract and master splice stay held. Full user-hold only if design cannot paint grain without smear. |
| engineering-lead | remains **BLOCKED** |
| production | **IN FLIGHT elsewhere** — do not spawn |
| QI | parent may launch after design BUILD-LOG; this seat does not |
| Formal G8 | **false** |
| Publication | **closed** |

**SELF-CHECK — not PASS**
