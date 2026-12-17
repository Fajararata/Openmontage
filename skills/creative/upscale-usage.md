# Upscaling Usage for OpenMontage

> Sources: Real-ESRGAN documentation, GFPGAN face enhancement docs, Real-ESRGAN paper
> (Wang et al., 2021), Magnific API documentation (`docs.magnific.com`), practical upscaling benchmarks

OpenMontage supports both **local GPU upscaling** (`upscale`, Real-ESRGAN) and **cloud API upscaling** (`magnific_image_upscale` and `magnific_video_upscale`, Magnific REST API).

## Choosing Local vs. Cloud Upscaling

| Tool | Runtime | Inputs & Scale / Resolution | Best For | Cost |
|------|---------|-----------------------------|----------|------|
| `upscale` (Real-ESRGAN) | Local GPU (CUDA / Apple MPS) | Local images & video; `2x` or `4x` | Offline runs, free batch frame upscaling, GFPGAN talking-head face enhancement | Free (local GPU) |
| `magnific_image_upscale` | Cloud API (`MAGNIFIC_API_KEY`) | Local image or HTTPS URL; up to `16x` | No local GPU, prompt-guided creative detail synthesis (`creative`), faithful logo/UI/photo super-resolution (`precision_v1`, `precision_v2`) | Credit-based API credits |
| `magnific_video_upscale` | Cloud API (`MAGNIFIC_API_KEY`) | Local `mp4`/`webm`/`mov` (up to 1 GiB, native upload) or HTTPS URL; `720p`, `1k`, `2k`, `4k` | No local GPU, ProRes 422 HQ mastering, fast cloud passes (`turbo`), non-generative restoration (`precision`), Topaz Starlight & AI frame-rate conversion (`topaz`) | Credit-based API credits |

Both Magnific tools declare `fallback_tools = ["upscale"]` when credentials are unavailable. For API key setup, billing details, and REST-vs-MCP guidance, see `docs/PROVIDERS.md` and `.agents/skills/magnific-upscale/SKILL.md`.

## Quick Reference Card

```
LOCAL (upscale / Real-ESRGAN):
  DEFAULT MODEL:    RealESRGAN_x4plus — real-world photos and video frames
  DEFAULT SCALE:    4x (480p→1080p, 720p→4K)
  ANIME MODEL:      RealESRGAN_x4plus_anime_6B — flat color areas, illustrations
  FACE ENHANCE:     Enable face_enhance for footage with people (uses GFPGAN)
  DENOISE:          0.5 default, raise to 0.8 for very noisy inputs

CLOUD (Magnific — no local GPU required):
  STILLS CREATIVE:  magnific_image_upscale mode="creative" (scale_factor "2x".."16x", max 25.3M px)
  STILLS FAITHFUL:  magnific_image_upscale mode="precision_v2" (scale_factor 2..16, no "x" suffix)
  VIDEO BALANCED:   magnific_video_upscale mode="standard" or "turbo" (720p/1k/2k/4k, h264 or prores_422_hq)
  VIDEO ARCHIVAL:   magnific_video_upscale mode="precision" (non-generative, strength 0..100)
  VIDEO TOPAZ/FPS:  magnific_video_upscale mode="topaz" (Starlight + apollo/chronos interpolation)
  CHECKPOINTS:      Pass job_path on video runs; resume timeouts/download errors via resume_job within 30 min
```

## When to Upscale

| Situation | Upscale? | Recommended Path |
|-----------|----------|------------------|
| User-provided footage is 480p or 720p, target is 1080p/4K | Yes | Local `upscale` (with GPU) or cloud `magnific_video_upscale` (`standard` / `turbo`) |
| Generated AI images (512–1024px) need crisp 2K–4K detail | Yes | `magnific_image_upscale` (`creative` for rich texture, `precision_v2` for fidelity) or local `upscale` |
| Logos, screenshots, UI captures, or Manim stills need sharp edges | Yes | `magnific_image_upscale` (`precision_v2` / `precision_v1`) or local `RealESRGAN_x4plus_anime_6B` |
| Archival or documentary video needs restoration without hallucination | Yes | `magnific_video_upscale` (`precision` with `strength`, or `topaz` for heavy restoration / FPS boost) |
| Source is already 1080p+ and target is 1080p | **No** | Wastes compute or credits, can introduce artifacts |
| Source is already 4K | **No** | Over-sharpening degrades quality |

---

## Cloud Upscaling with Magnific

### Image Modes (`magnific_image_upscale`)

| Mode | Best For | Scale & Key Controls |
|------|----------|----------------------|
| `creative` (default) | Concept art, stylized AI frames, cinematic stills needing synthesized micro-detail | `scale_factor` (`"2x"`, `"4x"`, `"8x"`, `"16x"`; 25.3M max output pixels), `optimized_for`, `prompt`, `engine`, and `-10..10` sliders (`creativity`, `hdr`, `resemblance`, `fractality`) |
| `precision_v2` | Logos, typography, UI assets, product photography requiring faithful scale control | `scale_factor` (integer `2..16` or numeric string `"2".."16"` without `"x"`), `flavor` (`sublime`, `photo`, `photo_denoiser`), `sharpen` (default `7`), `smart_grain` (`7`), `ultra_detail` (`30`) |
| `precision_v1` | Fixed-factor faithful super-resolution on the V1 model | Omit `scale_factor` and `flavor`; uses `sharpen` (default `50`), `smart_grain` (`7`), `ultra_detail` (`30`) |

```python
magnific_image_upscale.execute({
    "input_path": "assets/concept_frame.png",
    "output_path": "assets/concept_frame_4x.png",
    "mode": "creative",
    "scale_factor": "4x",
    "optimized_for": "films_n_photography",
    "prompt": "sharp cinematic grain, crisp natural detail",
    "creativity": 2,
    "resemblance": 3,
})

magnific_image_upscale.execute({
    "input_path": "assets/brand_logo.png",
    "output_path": "assets/brand_logo_4x.png",
    "mode": "precision_v2",
    "scale_factor": 4,
    "flavor": "sublime",
    "sharpen": 15,
    "ultra_detail": 30,
})
```

### Video Modes (`magnific_video_upscale`)

| Mode | Best For | Key Controls |
|------|----------|--------------|
| `standard` (default) | High-quality cloud upscaling (`720p`, `1k`, `2k`, `4k`) | `creativity` (`0..100`), `flavor` (`vivid`, `natural`), `sharpen`, `smart_grain`, `fps_boost`, `output_format` (`h264`, `prores_422_hq`) |
| `turbo` | Faster turnaround with the same controls as `standard` | Identical parameters to `standard` |
| `precision` | Non-generative archival or documentary footage | `strength` (`0..100`, default `60`, ignored by API when `fps_boost: true`), `sharpen`, `smart_grain`, `fps_boost`, `output_format`; returns `data["frames_billed"]` when provided |
| `topaz` | Generative restoration and AI frame-rate conversion | `enhancement_model` (`starlight_precise_2_5`, `starlight_fast_2`), `resolution`, `target_fps` (omit to keep source FPS, or `15..60` for interpolation), `frame_interpolation` (`apollo`, `chronos`), `noise` (`0..1`) |

```python
magnific_video_upscale.execute({
    "input_path": "clips/archival_clip.mp4",
    "output_path": "clips/archival_4k.mov",
    "mode": "precision",
    "resolution": "4k",
    "strength": 65,
    "output_format": "prores_422_hq",
    "job_path": "jobs/archival_upscale.json",
})
```

### Magnific Operational Rules

- **Validate offline first:** Run with `dry_run: true` to check mode-specific parameters and upload limits before spending credits.
- **Credit billing:** Magnific bills from your API credit balance (`cost_usd=None`, `cost_status="unquoted"`). Web "Unlimited" plans cover only the Magnific web app, not API calls.
- **30-minute output URL expiry:** Generated CDN links expire 30 minutes after completion and cannot be recovered once expired.
- **Checkpoint and resume:** Always set `job_path` for video jobs. On a polling timeout or download failure, pass the returned `data["resume_job"]` (or `job_path`) back as `resume_job` instead of resubmitting.
- **ProRes 422 HQ output:** Saves the ProRes `.mov` master to `output_path` and writes the companion H.264 `.mp4` preview beside it, exposing all saved paths in `data["output_paths"]`.

---

## Local Real-ESRGAN (`upscale`) Reference

### Model Selection

| Model | Best For | Notes |
|-------|----------|-------|
| `RealESRGAN_x4plus` | Real-world photos, video frames | Default choice |
| `RealESRGAN_x4plus_anime_6B` | Anime, illustrations, motion graphics | Preserves flat color areas |
| `RealESRNet_x4plus` | Fastest option, slightly lower quality | When speed matters |

### Scale Factor Guidance (Local Real-ESRGAN)

| Scale | Use Case | Example |
|-------|----------|---------|
| 4x | Standard upscale for low-res sources | 480p→1080p, 720p→4K |
| 2x | Moderate upscale when 4x is overkill | 720p→1080p |

- **4x** is the most common choice. Use it for 480p sources targeting 1080p, or 720p targeting 4K.
- **2x** is appropriate when the source is already 720p and the target is 1080p — avoids unnecessary processing and potential artifacts.
- **For local Real-ESRGAN, keep single-pass scaling at 2x or 4x.** When you need higher single-pass scale on stills (8x–16x), use cloud `magnific_image_upscale` instead.

### Face Enhancement

- Enable `face_enhance` when the video contains human faces
- Uses GFPGAN internally to enhance face regions while Real-ESRGAN handles the rest
- Particularly valuable for webcam footage and old video
- Do NOT enable for content without faces — adds processing time with no benefit

### Denoising Strength

| Source Quality | denoise_strength | Rationale |
|---------------|-----------------|-----------|
| Clean digital source | 0.5 (default) | Minimal denoising needed |
| Slight compression artifacts | 0.6 | Light cleanup without over-smoothing |
| Old/noisy footage | 0.7-0.8 | Aggressive denoising for archival content |
| Very noisy / low-light footage | 0.8 | Maximum practical denoising |

Do not exceed 0.8 — higher values destroy legitimate detail.

### Local Video Upscaling Notes

- Local video upscaling extracts frames, upscales each, and reassembles them
- This is **SLOW** — budget 5-10x real-time on GPU
- For long videos without a fast local GPU, prefer cloud `magnific_video_upscale` (`turbo` or `standard`) or upscale only key hero clips
- Audio is preserved from the original
- Output file size will be significantly larger (~16x for 4x upscale)

## Common Workflows

### Workflow 1 — User-Provided Low-Res Footage

```
1. Assess source resolution (e.g., 480p webcam recording)
2. With local GPU + people on screen: use upscale (4x for 480p→1080p, face_enhance=true, denoise_strength 0.6-0.8)
3. Without local GPU (or for 4K / ProRes mastering): use magnific_video_upscale (standard, turbo, or precision) with job_path set
4. Upscale → inspect output → proceed to compose stage
```

### Workflow 2 — AI-Generated Image Frames

```
1. Generate images at native model resolution (512-1024px)
2. Cloud: use magnific_image_upscale (creative for richer texture, precision_v2 for strict fidelity)
3. Local GPU: use upscale with RealESRGAN_x4plus and denoise_strength 0.5
4. Verify output sharpness before feeding frames into video generation or composition
```

### Workflow 3 — Manim / Motion Graphics / UI Assets

```
1. Render Manim or export UI/logo stills at default resolution
2. Cloud: use magnific_image_upscale with mode="precision_v2" and flavor="sublime" (no generative hallucinations)
3. Local GPU: use upscale with RealESRGAN_x4plus_anime_6B and denoise_strength 0.5
4. Verify text, typography, and flat color areas remain sharp
```

### Workflow 4 — Archival Footage Restoration

```
1. Assess noise level, frame rate, and target delivery format
2. Cloud faithful pass: magnific_video_upscale mode="precision" with strength 50-75 (or mode="topaz" with starlight_precise_2_5 + target_fps for frame-rate conversion)
3. Local GPU pass: upscale with RealESRGAN_x4plus at 4x, denoise_strength 0.7-0.8, and face_enhance=true for people
4. Carefully inspect output for temporal consistency and hallucinated details
```

## Quality Checklist

- [ ] Upscaled output is sharp without visible artifacts
- [ ] Faces look natural (no over-smoothing or distortion)
- [ ] Text/UI elements in screen recordings and logos remain readable
- [ ] No hallucinated details in flat color areas
- [ ] File size and delivery format (H.264 vs ProRes 422 HQ) match downstream editing needs

## Applying to OpenMontage

When using upscaling tools in the asset stage:

1. **Upscale BEFORE the compose stage** — it is an asset-prep step, not a post-processing step
2. **Match tool to hardware and fidelity** — use local `upscale` when you have a GPU and want free offline runs; use `magnific_image_upscale` / `magnific_video_upscale` when you need cloud execution, prompt-guided detail, faithful Precision V2 scaling, ProRes 422 HQ mastering, or Topaz Starlight frame interpolation
3. **Use `face_enhance=true` for local talking-head footage** — GFPGAN dramatically improves face quality in `upscale`
4. **Use `precision_v2` (cloud) or `RealESRGAN_x4plus_anime_6B` (local) for Manim, logos, and UI frames** — preserves clean edges and flat color areas
5. **For budget-conscious pipelines**, upscale only hero shots and thumbnails rather than every frame, and run Magnific with `dry_run: true` first
6. **Always pass `job_path` on cloud video upscales** so timed-out or interrupted runs can resume via `resume_job` within the 30-minute output URL window
7. **Check upscaled output for artifacts** — over-sharpening, hallucinated texture, face distortion, or temporal flicker
