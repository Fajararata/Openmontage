# G3 Evidence — Shot 01 Wrist Thread

Seat: cinematography  
Gate: G3 look lock  
Scope: source/repair stills for shot 01, with shot 12 as optical continuity reference  
Status: **HOLD — SELF-CHECK, not PASS**

## G3-01 — Wrist target and socket placement

- Deterministic measurement: the repair script finds legacy holes at `(652,874)`, `(654,865)`, `(654,824)` and places replacement sockets at `(630,850)`, `(632,841)`, `(632,800)`: a fixed `(-22,-24)` offset.
- Crop evidence shows the cleaned old hand hole remains visible below the new socket in all three frames.
- Finding: the repair produces two attachment cues and does not reproduce shot 12’s single socket centered on the wrist articulation seam.
- Status: **HOLD / not accepted**.
- Evidence hashes: script `74f8f6cc...d255b86`; wrist crops `153ede7f...9267a`, `d0e6fa77...8cf0`, `8f98e0f0...fc9f`.

## G3-02 — Line weight and hue

- Measured repair line weight: median `3 px` on frames 0000/0048/0096.
- Shot 12 measured clear-air line weight: approximately `2–3 px` in the cleanest sampled frames.
- Measured repair median RGB: `(110–112,49–50,60–62)`.
- Measured shot 12 core RGB: approximately `(50–53,3–5,2–3)`.
- Finding: line weight is in family; hue/value is not. The repair reads brighter and more magenta than the deep oxblood/near-black shot 12 thread.
- Status: **PARTIAL / hue hold**.

## G3-03 — Occlusion and optical integration

- The repair script draws a single vertical line from frame top to the socket after inpainting.
- Head crops show that line continuously over hair and ear in frames 0000/0048/0096.
- Shot 12’s thread runs through clear air and does not establish this foreground-over-face behavior.
- Finding: missing depth-aware occlusion makes the repair read as a painted overlay.
- Status: **HOLD / not accepted**.
- Evidence hashes: `fd9fb549...aef3`, `5a44a17c...fa9`, `cab56a7e...f392`.

## G3-04 — Card completeness

- Lookbook, scoped shot list, LUT report, lighting-source logic, and ratio table are present.
- Focal length, stop, shutter, ACEScct/show-LUT provenance, and numerical lighting ratio are not available from the supplied stills and remain explicitly **UNVERIFIED**.
- No G3 PASS is issued by this seat.

## Required next repair

Use one wrist-seam socket at shot 12 scale, remove the legacy hand hole completely, grade the thread to shot 12’s dark oxblood value, and composite it with depth-aware hair/ear occlusion. Re-submit frames 0000/0048/0096 and matching wrist/head crops for independent QI.
