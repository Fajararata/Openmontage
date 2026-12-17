---
name: magnific-upscale
description: Upscale images or video in the cloud with Magnific (`magnific_image_upscale`, `magnific_video_upscale`). Use when selecting an upscale mode (creative, precision, turbo, Topaz Starlight), requesting ProRes 422 HQ, resuming a timed-out job via `resume_job`, or advising on Magnific credit billing and 30-minute output URL expiry.
---

# Magnific Cloud Upscaling

Use `magnific_image_upscale` for stills and `magnific_video_upscale` for video clips. Both tools validate payloads locally against checked-in OpenAPI schemas before any paid HTTP call.

## Preflight and Billing

- Run with `dry_run: true` first to validate parameters, route selection, and upload eligibility offline.
- Magnific deducts from an account credit pool; completed runs report `cost_usd=None` with `data["cost_status"] == "unquoted"`. Tell users that web "Unlimited" plans apply only inside the Magnific web app — API calls always consume API credits.
- For credential setup (`MAGNIFIC_API_KEY` / `FREEPIK_API_KEY`) and REST-vs-MCP guidance, see `docs/PROVIDERS.md`. For local Real-ESRGAN vs cloud tradeoffs, see `skills/creative/upscale-usage.md`.

## Image Upscaling (`magnific_image_upscale`)

Pick `mode` by fidelity goal; pass either a local `input_path` (encoded as raw bytes without re-encoding) or a public `https://` `input_url`.

| Mode | Best for | Key controls and gotchas |
|------|----------|--------------------------|
| `creative` (default) | Concept art, illustrations, stylized AI frames needing synthesized texture | `scale_factor` uses `'2x'`, `'4x'`, `'8x'`, or `'16x'` (max **25.3M** output pixels). Tune `prompt`, `optimized_for`, `engine`, and `-10..10` sliders (`creativity`, `hdr`, `resemblance`, `fractality`). |
| `precision_v2` | Logos, UI, text, screenshots, product photos needing faithful scale control | `scale_factor` is an integer `2..16` or numeric string `'2'..'16'` **without** `'x'`. Supports `flavor` (`sublime`, `photo`, `photo_denoiser`) and `0..100` sliders (`sharpen` default `7`, `smart_grain` `7`, `ultra_detail` `30`). |
| `precision_v1` | Fixed-factor faithful super-resolution on the V1 model | Omit `scale_factor` and `flavor` (rejected locally). Uses `0..100` sliders (`sharpen` default `50`, `smart_grain` `7`, `ultra_detail` `30`). |

```python
magnific_image_upscale.execute({
    "input_path": "frames/hero.png",
    "output_path": "frames/hero_4x.png",
    "mode": "creative",
    "scale_factor": "4x",
    "optimized_for": "films_n_photography",
    "prompt": "crisp cinematic film texture, natural skin detail",
    "creativity": 2,
    "resemblance": 3,
})

magnific_image_upscale.execute({
    "input_path": "assets/logo.png",
    "output_path": "assets/logo_4x.png",
    "mode": "precision_v2",
    "scale_factor": 4,
    "flavor": "sublime",
    "sharpen": 15,
    "ultra_detail": 30,
})
```

## Video Upscaling (`magnific_video_upscale`)

Pick `mode` by turnaround, fidelity, and frame-rate requirements. Pass a public `https://` `input_url` or a local `input_path` (`mp4`, `webm`, or `mov` up to 1 GiB, uploaded automatically via Magnific's native Upload Files API). Pass route-specific fields such as `webhook_url` inside `provider_params`.

| Mode | Best for | Key controls and gotchas |
|------|----------|--------------------------|
| `standard` (default) | High-quality 720p–4K video upscaling with full creative controls | `resolution` (`720p`/`1k`/`2k`/`4k`), `creativity` (`0..100`), `flavor` (`vivid`/`natural`), `sharpen`, `smart_grain`, `fps_boost`, `output_format`. |
| `turbo` | Faster turnaround on the same controls as `standard` | Accepts the same parameters as `standard` and polls the shared `/v1/ai/video-upscaler/{task_id}` endpoint. |
| `precision` | Non-generative archival or documentary restoration | `strength` (`0..100`, default `60`) blends original vs upscaled. Enabling `fps_boost: true` makes the API ignore `strength` and applies a 1.60x frame-billing multiplier (12-frame minimum, surfaced in `data["frames_billed"]`). |
| `topaz` | Generative restoration and AI frame-rate conversion | `enhancement_model` (`starlight_precise_2_5` default, `starlight_fast_2`), `frame_interpolation` (`apollo`/`chronos`), `noise` (`0..1`). Omit `target_fps` to keep source FPS, or set `15..60` for interpolation. `output_format` is unsupported on `topaz`. |

**ProRes 422 HQ multi-artifact output:** On `standard`, `turbo`, and `precision`, setting `output_format: "prores_422_hq"` returns both a ProRes `.mov` master and an H.264 `.mp4` preview. The tool saves the `.mov` master to `output_path`, writes the companion preview beside it (`*_alt1.mp4`), and returns every file in `data["output_paths"]` and `data["generated_urls"]`.

```python
magnific_video_upscale.execute({
    "input_path": "clips/interview.mp4",
    "output_path": "clips/interview_4k.mov",
    "mode": "precision",
    "resolution": "4k",
    "strength": 65,
    "output_format": "prores_422_hq",
    "job_path": "jobs/interview_upscale.json",
})

magnific_video_upscale.execute({
    "input_url": "https://cdn.example.com/archive.mp4",
    "output_path": "clips/archive_60fps.mp4",
    "mode": "topaz",
    "enhancement_model": "starlight_precise_2_5",
    "resolution": "2k",
    "target_fps": 60,
    "frame_interpolation": "apollo",
    "noise": 0.1,
    "job_path": "jobs/archive_topaz.json",
})
```

## Checkpointing, Recovery, and 30-Minute URL Expiry

- Set `job_path` on every video or multi-minute job so task coordinates persist right after submission.
- Completed output CDN links expire **30 minutes** after generation and cannot be recovered once expired. Download immediately and resume promptly after any timeout or CDN failure.
- When `execute(...)` returns `success=False` with `data["resume_job"]` (polling timeout or download error), resume that exact job by passing `resume_job` (dict or saved `job_path`) — this skips upload and `POST` completely:

```python
magnific_video_upscale.execute({
    "resume_job": "jobs/interview_upscale.json",
    "poll_timeout": 900,
})
```

- Paid submissions run with `max_retries = 0`. If `POST` fails without returning a `task_id`, check the Magnific dashboard to confirm whether the task was created before submitting a new request.
