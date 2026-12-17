# G3 Lookbook — Shot 01 Wrist Thread

Scope: still-only review of shot 01 source/repair frames `0000`, `0048`, `0096`, using shot 12 frames `1381`, `1452`, `1524` as the continuity reference. No motion, edit, or audio judgment is made.

## Locked visual grammar

- **Target anatomy:** the visible wooden wrist articulation on the camera-left arm, proximal to the hand. The socket belongs on the transverse carve/seam where wrist meets hand, not on the dorsal hand/knuckle plane.
- **Shot 12 reference:** one socket centered on that articulation seam; the seam reads through/into the socket; the taut thread lands at the socket center.
- **Line weight:** 2–3 px at 1920×1080 on clear-air sections. The current repair measures 3 px and is within this optical family.
- **Hue/value:** deep oxblood/near-black red, subordinate to the wood and practical-lit courtroom. Measured clear-air core in shot 12 is approximately RGB `(50–53, 3–5, 2–3)`; current repair is approximately RGB `(110–112, 49–50, 60–62)`, materially brighter and more magenta.
- **Occlusion:** thread must respect subject depth. It may not read as a constant overlay painted continuously across hair and ear.
- **Socket:** one socket only, sized to shot 12 and integrated into the wrist seam. No residual dorsal-hand hole or inpaint smear.

## Current repair read

`f0000`, `f0048`, and `f0096` preserve a compatible 3 px line weight, but do not lock the look. The script places a second 12×8 px ellipse only `(-22, -24)` px from the detected hand hole, while the cleaned frames retain the original dark hand-hole residue. The new line also remains continuously visible over hair and ear. Hue, occlusion, socket scale, and single-socket anatomy therefore remain outside the shot 12 optical grammar.

## G3 status

**HOLD — SELF-CHECK, not PASS.** Independent verification is required after a new still repair removes the old hole, relocates/scales the socket to the wrist seam, matches shot 12 value/hue, and restores depth-aware occlusion.
