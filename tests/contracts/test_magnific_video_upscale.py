"""Offline contract tests for Magnific native upload and video upscaler (all 4 modes).

Every external HTTP call is faked at the ``tools.magnific_client.requests`` seam
and polling timing uses a deterministic fake monotonic clock.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest
from requests.exceptions import ConnectionError as RequestsConnectionError

from tests.contracts._magnific_fakes import (
    FakeClock,
    FakeRequests,
    FakeResponse,
    fake_clock,
    fake_http,
    freepik_fallback_env,
    magnific_env,
    no_magnific_env,
)
from tools import magnific_client
from tools.base_tool import (
    BaseTool,
    DependencyError,
    ExecutionMode,
    ResumeSupport,
    ToolRuntime,
    ToolStatus,
    ToolTier,
)
from tools.enhancement.magnific_video_upscale import MagnificVideoUpscale
from tools.provider_pricing import PriceQuoteRequired

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = REPO_ROOT / "tools" / "provider_contracts" / "magnific_upscaler.json"


class TestVideoContractsAndDiscovery:
    def test_contract_file_pins_verified_upload_and_video_standard_turbo_schemas(self):
        contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))

        upload = contract["uploads_request_url"]
        assert upload["call"] == {"method": "POST", "path": "/v1/ai/uploads/request-url"}
        assert upload["verified_on"] == "2026-12-17"
        assert "docs.magnific.com" in upload["source"]
        assert upload["input_schema"]["additionalProperties"] is False
        assert upload["input_schema"]["required"] == ["files"]
        content_types = upload["input_schema"]["properties"]["files"]["items"]["properties"][
            "content_type"
        ]["enum"]
        assert {"video/mp4", "video/webm", "video/quicktime"}.issubset(set(content_types))

        standard = contract["video_standard"]
        assert standard["call"] == {"method": "POST", "path": "/v1/ai/video-upscaler"}
        assert standard["poll"] == {"method": "GET", "path": "/v1/ai/video-upscaler/{task_id}"}
        assert standard["verified_on"] == "2026-12-17"
        assert standard["input_schema"]["additionalProperties"] is False
        assert standard["input_schema"]["required"] == ["video"]
        std_props = standard["input_schema"]["properties"]
        assert std_props["resolution"]["enum"] == ["720p", "1k", "2k", "4k"]
        assert std_props["flavor"]["enum"] == ["vivid", "natural"]
        assert std_props["output_format"]["enum"] == ["h264", "prores_422_hq"]

        turbo = contract["video_turbo"]
        assert turbo["call"] == {"method": "POST", "path": "/v1/ai/video-upscaler/turbo"}
        assert turbo["poll"] == {"method": "GET", "path": "/v1/ai/video-upscaler/{task_id}"}
        assert turbo["verified_on"] == "2026-12-17"
        assert turbo["input_schema"]["additionalProperties"] is False
        assert turbo["input_schema"]["properties"]["output_format"]["enum"] == [
            "h264",
            "prores_422_hq",
        ]

    def test_registry_discovers_magnific_video_upscale_with_correct_metadata(
        self, isolated_tool_registry
    ):
        isolated_tool_registry.discover()
        tool = isolated_tool_registry.get("magnific_video_upscale")
        assert tool is not None
        assert isinstance(tool, BaseTool)
        assert tool.name == "magnific_video_upscale"
        assert tool.provider == "magnific"
        assert tool.tier == ToolTier.ENHANCE
        assert tool.capability == "enhancement"
        assert tool.runtime == ToolRuntime.API
        assert tool.execution_mode == ExecutionMode.SYNC
        assert tool.resume_support == ResumeSupport.FROM_CHECKPOINT
        assert tool.retry_policy.max_retries == 0
        assert tool.default_poll_timeout == 900.0
        assert tool.dependencies == ["env:MAGNIFIC_API_KEY"]
        assert tool.fallback_tools == ["upscale"]
        assert tool.agent_skills == ["magnific-upscale"]
        assert tool.get_info()["agent_skills"] == ["magnific-upscale"]
        assert tool.capabilities == ["video_upscale"]
        assert tool in isolated_tool_registry.get_by_capability("enhancement")
        assert tool in isolated_tool_registry.find_by_capability("video_upscale")
        assert tool not in isolated_tool_registry.find_by_capability("image_upscale")

    def test_get_status_and_pricing_contract(self, no_magnific_env, monkeypatch):
        tool = MagnificVideoUpscale()
        assert tool.get_status() == ToolStatus.UNAVAILABLE

        monkeypatch.setenv("FREEPIK_API_KEY", "fpk-key")
        assert tool.get_status() == ToolStatus.AVAILABLE

        with pytest.raises(PriceQuoteRequired, match="credit"):
            tool.estimate_cost({"input_url": "https://example.com/clip.mp4"})

        assert (
            tool.estimate_cost(
                {
                    "resume_job": {
                        "provider": "magnific",
                        "tool": "magnific_video_upscale",
                        "mode": "standard",
                        "task_id": "task-vid-1",
                        "status_url": "https://api.magnific.com/v1/ai/video-upscaler/task-vid-1",
                    }
                }
            )
            == 0.0
        )

    def test_dry_run_resolves_standard_turbo_and_upload_requirement_without_http(
        self, no_magnific_env, fake_http, tmp_path
    ):
        clip = tmp_path / "shot.mp4"
        clip.write_bytes(b"\x00\x00\x00\x18ftypmp42fake-mp4")

        tool = MagnificVideoUpscale()
        local_plan = tool.dry_run(
            {
                "input_path": str(clip),
                "mode": "turbo",
                "resolution": "4k",
                "output_format": "prores_422_hq",
            }
        )
        assert fake_http.calls == []
        assert local_plan["valid"] is True
        assert local_plan["estimated_cost_usd"] is None
        assert local_plan["cost_status"] == "quote_required"
        assert local_plan["mode"] == "turbo"
        assert local_plan["endpoint"] == "https://api.magnific.com/v1/ai/video-upscaler/turbo"
        assert (
            local_plan["status_endpoint"]
            == "https://api.magnific.com/v1/ai/video-upscaler/{task_id}"
        )
        assert local_plan["requires_upload"] is True

        url_result = tool.execute(
            {
                "input_url": "https://assets.example.com/clip.mp4",
                "mode": "standard",
                "resolution": "2k",
                "dry_run": True,
            }
        )
        assert fake_http.calls == []
        assert url_result.success, url_result.error
        assert url_result.cost_usd == 0.0
        assert url_result.data["dry_run"] is True
        assert url_result.data["estimated_cost_usd"] is None
        assert url_result.data["cost_status"] == "quote_required"
        assert url_result.data["endpoint"] == "https://api.magnific.com/v1/ai/video-upscaler"
        assert url_result.data["requires_upload"] is False


class TestVideoLocalValidation:
    @pytest.mark.parametrize(
        ("inputs", "match"),
        [
            ({}, "input_path or input_url"),
            (
                {
                    "input_path": "/tmp/a.mp4",
                    "input_url": "https://example.com/a.mp4",
                },
                "not both",
            ),
            ({"input_url": "http://example.com/a.mp4"}, "https://"),
            ({"input_path": "/nonexistent/clip.mp4"}, "not found"),
            ({"input_url": "https://example.com/a.mp4", "mode": "bogus"}, "Unsupported mode"),
            ({"input_url": "https://example.com/a.mp4", "resolution": "8k"}, "resolution"),
            ({"input_url": "https://example.com/a.mp4", "creativity": -1}, "creativity"),
            ({"input_url": "https://example.com/a.mp4", "creativity": 101}, "creativity"),
            ({"input_url": "https://example.com/a.mp4", "sharpen": 101}, "sharpen"),
            ({"input_url": "https://example.com/a.mp4", "smart_grain": -1}, "smart_grain"),
            ({"input_url": "https://example.com/a.mp4", "flavor": "sublime"}, "flavor"),
            ({"input_url": "https://example.com/a.mp4", "output_format": "mkv"}, "output_format"),
            (
                {"input_url": "https://example.com/a.mp4", "fps_boost": "yes"},
                "fps_boost",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "scale_factor": "2x"},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "strength": 50},
                "Additional properties",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "turbo",
                    "enhancement_model": "starlight_precise_2_5",
                },
                "Additional properties",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "provider_params": {"webhook_url": "http://insecure.example.com/hook"},
                },
                "webhook_url",
            ),
        ],
    )
    def test_invalid_inputs_rejected_locally_before_any_http_call(
        self, magnific_env, fake_http, inputs, match
    ):
        result = MagnificVideoUpscale().execute(inputs)
        assert result.success is False
        assert result.cost_usd == 0.0
        assert match.lower() in (result.error or "").lower(), result.error
        assert fake_http.calls == []

    @pytest.mark.parametrize("filename", ["clip.avi", "clip.mkv", "frame.png", "readme.txt"])
    def test_unsupported_local_video_mime_types_rejected_before_http(
        self, magnific_env, fake_http, tmp_path, filename
    ):
        bad_file = tmp_path / filename
        bad_file.write_bytes(b"not-a-supported-video")

        result = MagnificVideoUpscale().execute({"input_path": str(bad_file)})
        assert result.success is False
        assert result.cost_usd == 0.0
        assert "unsupported" in (result.error or "").lower()
        assert "video/mp4" in (result.error or "")
        assert fake_http.calls == []

        plan = MagnificVideoUpscale().dry_run({"input_path": str(bad_file)})
        assert plan["valid"] is False
        assert plan["would_execute"] is False
        assert fake_http.calls == []

    def test_empty_local_video_rejected_before_http(self, magnific_env, fake_http, tmp_path):
        empty = tmp_path / "empty.mp4"
        empty.write_bytes(b"")
        result = MagnificVideoUpscale().execute({"input_path": str(empty)})
        assert result.success is False
        assert result.cost_usd == 0.0
        assert "empty" in (result.error or "").lower()
        assert fake_http.calls == []

    def test_local_video_over_1gib_rejected_before_http_and_exact_1gib_passes_dry_run(
        self, magnific_env, fake_http, tmp_path
    ):
        oversized = tmp_path / "huge.mp4"
        oversized.write_bytes(b"")
        os.truncate(oversized, 1024**3 + 1)

        result = MagnificVideoUpscale().execute({"input_path": str(oversized)})
        assert result.success is False
        assert result.cost_usd == 0.0
        assert "1 gib" in (result.error or "").lower()
        assert fake_http.calls == []

        exact = tmp_path / "exact_1gib.mp4"
        exact.write_bytes(b"")
        os.truncate(exact, 1024**3)
        plan = MagnificVideoUpscale().dry_run({"input_path": str(exact)})
        assert plan["valid"] is True
        assert plan["requires_upload"] is True
        assert fake_http.calls == []


VIDEO_TASK_ID = "3fa85f64-5717-4562-b3fc-2c963f66afa6"
CDN_MP4_URL = "https://cdn-magnific.example.com/videos/upscaled_2k.mp4?sig=mp4sig"
CDN_MOV_URL = "https://cdn-magnific.example.com/videos/upscaled_2k_master.mov?sig=movsig"


def _task_envelope(
    status: str,
    *,
    generated: list[str] | None = None,
    task_id: str = VIDEO_TASK_ID,
):
    return {
        "data": {
            "task_id": task_id,
            "status": status,
            "generated": list(generated or []),
        }
    }


class TestStandardAndTurboUrlRouting:
    def test_standard_mode_url_submit_poll_and_download(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "out" / "standard_4k.mp4"
        fake_http.add("POST", "/v1/ai/video-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler/{VIDEO_TASK_ID}",
            _task_envelope("IN_PROGRESS"),
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(
                200,
                content=b"\x00\x00\x00\x20ftypisom-upscaled-mp4",
                headers={"Content-Type": "video/mp4"},
            ),
        )

        result = MagnificVideoUpscale().execute(
            {
                "input_url": "https://assets.example.com/source.mp4",
                "output_path": str(out),
                "mode": "standard",
                "resolution": "4k",
                "creativity": 25,
                "fps_boost": True,
                "sharpen": 40,
                "smart_grain": 10,
                "flavor": "natural",
                "output_format": "h264",
                "provider_params": {"webhook_url": "https://hooks.example.com/video"},
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert result.artifacts == [str(out)]
        assert out.read_bytes() == b"\x00\x00\x00\x20ftypisom-upscaled-mp4"

        # No upload calls when input_url is provided
        assert fake_http.by("POST", "/v1/ai/uploads/request-url") == []
        assert fake_http.by("PUT") == []

        posts = fake_http.by("POST", "/v1/ai/video-upscaler")
        assert len(posts) == 1
        assert posts[0]["url"] == "https://api.magnific.com/v1/ai/video-upscaler"
        assert posts[0]["headers"]["x-magnific-api-key"] == "mag-test-key"
        assert posts[0]["json"] == {
            "video": "https://assets.example.com/source.mp4",
            "resolution": "4k",
            "creativity": 25,
            "fps_boost": True,
            "sharpen": 40,
            "smart_grain": 10,
            "flavor": "natural",
            "output_format": "h264",
            "webhook_url": "https://hooks.example.com/video",
        }

        polls = fake_http.by("GET", f"/v1/ai/video-upscaler/{VIDEO_TASK_ID}")
        assert len(polls) == 2
        assert all(p["headers"]["x-magnific-api-key"] == "mag-test-key" for p in polls)

        assert result.data["provider"] == "magnific"
        assert result.data["mode"] == "standard"
        assert result.data["task_id"] == VIDEO_TASK_ID
        assert result.data["type"] == "video"
        assert result.data["format"] == "video/mp4"
        assert result.data["file_size_bytes"] == len(b"\x00\x00\x00\x20ftypisom-upscaled-mp4")
        assert result.data["cost_status"] == "unquoted"
        assert result.data["billing_model"] == "credits"
        assert result.data["primary_output_path"] == str(out)
        assert result.data["output_paths"] == [str(out)]
        assert result.data["generated_urls"] == [CDN_MP4_URL]

    def test_turbo_mode_submits_to_turbo_and_polls_shared_video_upscaler_status(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "turbo_2k.mp4"
        fake_http.add("POST", "/v1/ai/video-upscaler/turbo", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(
                200,
                content=b"turbo-mp4-bytes",
                headers={"Content-Type": "video/mp4"},
            ),
        )

        result = MagnificVideoUpscale().execute(
            {
                "input_url": "https://assets.example.com/clip.webm",
                "output_path": str(out),
                "mode": "turbo",
                "resolution": "2k",
                "flavor": "vivid",
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert out.read_bytes() == b"turbo-mp4-bytes"
        assert result.data["mode"] == "turbo"

        turbo_posts = fake_http.by("POST", "/v1/ai/video-upscaler/turbo")
        assert len(turbo_posts) == 1
        assert turbo_posts[0]["url"] == "https://api.magnific.com/v1/ai/video-upscaler/turbo"
        assert turbo_posts[0]["json"] == {
            "video": "https://assets.example.com/clip.webm",
            "resolution": "2k",
            "flavor": "vivid",
        }

        polls = fake_http.by("GET", "/v1/ai/video-upscaler/")
        assert len(polls) == 1
        assert polls[0]["url"] == f"https://api.magnific.com/v1/ai/video-upscaler/{VIDEO_TASK_ID}"
        assert "/turbo/" not in polls[0]["url"]


UPLOAD_PUT_URL = "https://storage.googleapis.com/magnific-uploads/upl_vid_001?X-Goog-Signature=signed"
UPLOAD_ASSET_URL = "https://storage.googleapis.com/magnific-assets/upl_vid_001.mp4?X-Goog-Signature=read"


def _upload_response(
    content_type: str,
    *,
    upload_url: str = UPLOAD_PUT_URL,
    asset_url: str = UPLOAD_ASSET_URL,
    extra_headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    headers = {
        "Content-Type": content_type,
        "x-goog-content-length-range": "0,1073741824",
    }
    if extra_headers:
        headers.update(extra_headers)
    # Verified Upload Files API response has NO 'data' wrapper
    return {
        "files": [
            {
                "file_id": "upl_vid_001",
                "upload_url": upload_url,
                "headers": headers,
                "expires_in": 120,
                "asset_url": asset_url,
                "asset_url_expires_in": 86400,
            }
        ]
    }


class TestNativeUploadAndKeyIsolation:
    @pytest.mark.parametrize(
        ("filename", "expected_mime"),
        [
            ("clip.mp4", "video/mp4"),
            ("clip.webm", "video/webm"),
            ("clip.mov", "video/quicktime"),
        ],
    )
    def test_local_video_upload_sends_exact_signed_headers_without_api_key(
        self, magnific_env, fake_http, tmp_path, filename, expected_mime
    ):
        src = tmp_path / filename
        raw_video = f"raw-binary-bytes-for-{filename}".encode("ascii")
        src.write_bytes(raw_video)
        out = tmp_path / "upscaled.mp4"

        fake_http.add(
            "POST",
            "/v1/ai/uploads/request-url",
            _upload_response(
                expected_mime,
                extra_headers={"x-custom-signed-header": "exact-value"},
            ),
        )
        fake_http.add("PUT", UPLOAD_PUT_URL, FakeResponse(200, content=b""))
        fake_http.add("POST", "/v1/ai/video-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"upscaled-video", headers={"Content-Type": "video/mp4"}),
        )

        result = MagnificVideoUpscale().execute(
            {
                "input_path": str(src),
                "output_path": str(out),
                "resolution": "2k",
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert out.read_bytes() == b"upscaled-video"

        req_url_calls = fake_http.by("POST", "/v1/ai/uploads/request-url")
        assert len(req_url_calls) == 1
        assert req_url_calls[0]["url"] == "https://api.magnific.com/v1/ai/uploads/request-url"
        assert req_url_calls[0]["headers"]["x-magnific-api-key"] == "mag-test-key"
        assert req_url_calls[0]["json"] == {"files": [{"content_type": expected_mime}]}

        put_calls = fake_http.by("PUT")
        assert len(put_calls) == 1
        assert put_calls[0]["url"] == UPLOAD_PUT_URL
        assert put_calls[0]["data"] == raw_video
        assert put_calls[0]["allow_redirects"] is False
        assert put_calls[0]["headers"] == {
            "Content-Type": expected_mime,
            "x-goog-content-length-range": "0,1073741824",
            "x-custom-signed-header": "exact-value",
        }
        lower_put_headers = {k.lower() for k in put_calls[0]["headers"]}
        assert "x-magnific-api-key" not in lower_put_headers

        submit_calls = fake_http.by("POST", "/v1/ai/video-upscaler")
        assert len(submit_calls) == 1
        assert submit_calls[0]["json"] == {
            "video": UPLOAD_ASSET_URL,
            "resolution": "2k",
        }

        cdn_calls = fake_http.by("GET", "cdn-magnific.example.com")
        assert len(cdn_calls) == 1
        assert "x-magnific-api-key" not in {k.lower() for k in (cdn_calls[0].get("headers") or {})}

    def test_upload_put_follows_https_307_redirect_without_leaking_api_key(
        self, magnific_env, fake_http, tmp_path
    ):
        src = tmp_path / "redirect_clip.mp4"
        src.write_bytes(b"mp4-body-for-redirect")
        out = tmp_path / "out.mp4"
        hop2 = "https://storage-alt.googleapis.com/magnific-uploads/hop2"

        fake_http.add(
            "POST",
            "/v1/ai/uploads/request-url",
            _upload_response(
                "video/mp4",
                extra_headers={"X-Magnific-Api-Key": "should-never-be-forwarded"},
            ),
        )
        fake_http.add("PUT", UPLOAD_PUT_URL, FakeResponse(307, headers={"Location": hop2}))
        fake_http.add("PUT", hop2, FakeResponse(200))
        fake_http.add("POST", "/v1/ai/video-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"final-video", headers={"Content-Type": "video/mp4"}),
        )

        result = MagnificVideoUpscale().execute(
            {"input_path": str(src), "output_path": str(out)}
        )

        assert result.success, result.error
        put_calls = fake_http.by("PUT")
        assert len(put_calls) == 2
        assert [c["url"] for c in put_calls] == [UPLOAD_PUT_URL, hop2]
        for call in put_calls:
            assert call["data"] == b"mp4-body-for-redirect"
            assert call["allow_redirects"] is False
            lower_headers = {k.lower(): v for k, v in call["headers"].items()}
            assert "x-magnific-api-key" not in lower_headers
            assert lower_headers["content-type"] == "video/mp4"
            assert lower_headers["x-goog-content-length-range"] == "0,1073741824"

    def test_upload_put_http_redirect_downgrade_aborts_before_paid_submit(
        self, magnific_env, fake_http, tmp_path
    ):
        src = tmp_path / "clip.mp4"
        src.write_bytes(b"mp4-bytes")

        fake_http.add("POST", "/v1/ai/uploads/request-url", _upload_response("video/mp4"))
        fake_http.add(
            "PUT",
            UPLOAD_PUT_URL,
            FakeResponse(307, headers={"Location": "http://insecure.example.com/upload"}),
        )

        result = MagnificVideoUpscale().execute({"input_path": str(src)})

        assert result.success is False
        assert result.cost_usd == 0.0
        assert "https://" in (result.error or "")
        assert fake_http.by("PUT", "insecure.example.com") == []
        assert fake_http.by("POST", "/v1/ai/video-upscaler") == []

    def test_upload_request_url_rejects_data_wrapped_or_malformed_response(
        self, magnific_env, fake_http, tmp_path
    ):
        src = tmp_path / "clip.mp4"
        src.write_bytes(b"mp4-bytes")

        # Incorrect 'data' wrapper instead of top-level 'files'
        fake_http.add(
            "POST",
            "/v1/ai/uploads/request-url",
            {"data": _upload_response("video/mp4")},
        )

        result = MagnificVideoUpscale().execute({"input_path": str(src)})

        assert result.success is False
        assert result.cost_usd == 0.0
        assert "files" in (result.error or "").lower()
        assert fake_http.by("PUT") == []
        assert fake_http.by("POST", "/v1/ai/video-upscaler") == []

    @pytest.mark.parametrize(
        "put_failure",
        [
            FakeResponse(403, text="SignatureDoesNotMatch"),
            RequestsConnectionError("upload socket reset"),
        ],
    )
    def test_upload_put_failure_aborts_with_zero_cost_and_no_upscale_submit(
        self, magnific_env, fake_http, tmp_path, put_failure
    ):
        src = tmp_path / "clip.mp4"
        src.write_bytes(b"mp4-bytes")

        fake_http.add("POST", "/v1/ai/uploads/request-url", _upload_response("video/mp4"))
        fake_http.add("PUT", UPLOAD_PUT_URL, put_failure)

        result = MagnificVideoUpscale().execute({"input_path": str(src)})

        assert result.success is False
        assert result.cost_usd == 0.0
        assert fake_http.by("POST", "/v1/ai/video-upscaler") == []


class TestMultiArtifactProResDelivery:
    def test_prores_422_hq_saves_mov_master_to_output_path_and_surfaces_all_artifacts(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "masters" / "scene_01.mov"
        # Intentionally place H.264 preview FIRST and ProRes .mov SECOND (order not guaranteed)
        generated = [CDN_MP4_URL, CDN_MOV_URL]

        fake_http.add("POST", "/v1/ai/video-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=generated),
        )
        fake_http.add(
            "GET",
            CDN_MOV_URL,
            FakeResponse(
                200,
                content=b"PRORES-422-HQ-MASTER-BYTES",
                headers={"Content-Type": "video/quicktime"},
            ),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(
                200,
                content=b"H264-PREVIEW-BYTES",
                headers={"Content-Type": "video/mp4"},
            ),
        )

        result = MagnificVideoUpscale().execute(
            {
                "input_url": "https://assets.example.com/raw.mov",
                "output_path": str(out),
                "mode": "standard",
                "resolution": "4k",
                "output_format": "prores_422_hq",
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert out.exists()
        assert out.read_bytes() == b"PRORES-422-HQ-MASTER-BYTES"
        assert not out.with_name(out.name + ".part").exists()

        assert len(result.data["output_paths"]) == 2
        companion = Path(result.data["output_paths"][1])
        assert companion.exists()
        assert companion.suffix == ".mp4"
        assert companion.read_bytes() == b"H264-PREVIEW-BYTES"
        assert not companion.with_name(companion.name + ".part").exists()

        assert result.data["output_path"] == str(out)
        assert result.data["primary_output_path"] == str(out)
        assert result.data["output_paths"] == [str(out), str(companion)]
        assert result.data["generated_urls"] == generated
        assert result.data["format"] == "video/quicktime"
        assert result.artifacts == [str(out), str(companion)]

        cdn_calls = fake_http.by("GET", "cdn-magnific.example.com")
        assert len(cdn_calls) == 2
        for call in cdn_calls:
            assert "x-magnific-api-key" not in {
                k.lower() for k in (call.get("headers") or {})
            }
            assert call.get("allow_redirects") is False

    def test_prores_422_hq_default_output_path_uses_mov_extension(
        self, magnific_env, fake_http, tmp_path
    ):
        src = tmp_path / "interview.mp4"
        src.write_bytes(b"source-mp4")

        fake_http.add("POST", "/v1/ai/uploads/request-url", _upload_response("video/mp4"))
        fake_http.add("PUT", UPLOAD_PUT_URL, FakeResponse(200))
        fake_http.add("POST", "/v1/ai/video-upscaler/turbo", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL, CDN_MOV_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MOV_URL,
            FakeResponse(200, content=b"prores-data", headers={"Content-Type": "video/quicktime"}),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"mp4-preview", headers={"Content-Type": "video/mp4"}),
        )

        result = MagnificVideoUpscale().execute(
            {
                "input_path": str(src),
                "mode": "turbo",
                "output_format": "prores_422_hq",
            }
        )

        assert result.success, result.error
        expected_primary = tmp_path / "interview_upscaled.mov"
        assert Path(result.data["primary_output_path"]) == expected_primary
        assert expected_primary.read_bytes() == b"prores-data"
        assert len(result.data["output_paths"]) == 2


class TestVideoCheckpointAndResume:
    def test_poll_timeout_resume_from_job_path_skips_upload_and_submit(
        self, magnific_env, fake_http, tmp_path
    ):
        src = tmp_path / "local_clip.mov"
        src.write_bytes(b"raw-quicktime-clip")
        out = tmp_path / "final_master.mov"
        job_path = tmp_path / "jobs" / "video_turbo.json"

        fake_http.add("POST", "/v1/ai/uploads/request-url", _upload_response("video/quicktime"))
        fake_http.add("PUT", UPLOAD_PUT_URL, FakeResponse(200))
        fake_http.add("POST", "/v1/ai/video-upscaler/turbo", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler/{VIDEO_TASK_ID}",
            _task_envelope("IN_PROGRESS"),
        )

        first = MagnificVideoUpscale().execute(
            {
                "input_path": str(src),
                "output_path": str(out),
                "mode": "turbo",
                "output_format": "prores_422_hq",
                "job_path": str(job_path),
                "poll_timeout": 3.0,
                "poll_interval": 1.0,
            }
        )

        assert first.success is False
        assert first.cost_usd is None
        assert job_path.exists()
        assert first.data["job_path"] == str(job_path)
        assert first.data["resume_job"]["task_id"] == VIDEO_TASK_ID
        assert first.data["resume_job"]["mode"] == "turbo"
        assert first.data["resume_job"]["output_format"] == "prores_422_hq"
        assert (
            first.data["resume_job"]["status_url"]
            == f"https://api.magnific.com/v1/ai/video-upscaler/{VIDEO_TASK_ID}"
        )

        # Resume from saved job_path: must skip BOTH upload and paid POST
        fake_http.calls.clear()
        fake_http._routes.clear()
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL, CDN_MOV_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MOV_URL,
            FakeResponse(200, content=b"resumed-prores-master", headers={"Content-Type": "video/quicktime"}),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"resumed-h264-preview", headers={"Content-Type": "video/mp4"}),
        )

        resumed = MagnificVideoUpscale().execute(
            {
                "input_path": str(src),
                "resume_job": str(job_path),
                "poll_timeout": 30.0,
            }
        )

        assert resumed.success, resumed.error
        assert resumed.cost_usd is None
        assert out.read_bytes() == b"resumed-prores-master"
        assert len(resumed.data["output_paths"]) == 2
        assert fake_http.by("POST") == []
        assert fake_http.by("PUT") == []
        assert len(fake_http.by("GET", f"/v1/ai/video-upscaler/{VIDEO_TASK_ID}")) == 1

    def test_download_failure_resume_recovers_multi_artifact_without_upload_post_or_poll(
        self, magnific_env, fake_http, tmp_path, monkeypatch
    ):
        src = tmp_path / "clip.mp4"
        src.write_bytes(b"source-video-bytes")
        out = tmp_path / "recovered.mov"
        job_path = tmp_path / "job.json"

        fake_http.add("POST", "/v1/ai/uploads/request-url", _upload_response("video/mp4"))
        fake_http.add("PUT", UPLOAD_PUT_URL, FakeResponse(200))
        fake_http.add("POST", "/v1/ai/video-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL, CDN_MOV_URL]),
        )
        fake_http.add("GET", CDN_MOV_URL, FakeResponse(503, text="CDN busy"))

        failed = MagnificVideoUpscale().execute(
            {
                "input_path": str(src),
                "output_path": str(out),
                "output_format": "prores_422_hq",
                "job_path": str(job_path),
            }
        )

        assert failed.success is False
        assert failed.cost_usd is None
        assert not out.exists()
        assert failed.data["resume_job"]["status"] == "COMPLETED"
        assert failed.data["resume_job"]["generated"] == [CDN_MP4_URL, CDN_MOV_URL]

        # Even without API key, download-only resume completes with zero API calls
        monkeypatch.delenv("MAGNIFIC_API_KEY", raising=False)
        fake_http.calls.clear()
        fake_http._routes.clear()
        fake_http.add(
            "GET",
            CDN_MOV_URL,
            FakeResponse(200, content=b"recovered-prores", headers={"Content-Type": "video/quicktime"}),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"recovered-mp4", headers={"Content-Type": "video/mp4"}),
        )

        recovered = MagnificVideoUpscale().execute({"resume_job": failed.data["resume_job"]})

        assert recovered.success, recovered.error
        assert out.read_bytes() == b"recovered-prores"
        assert len(recovered.data["output_paths"]) == 2
        assert fake_http.by("POST") == []
        assert fake_http.by("PUT") == []
        assert fake_http.by("GET", "/v1/ai/video-upscaler/") == []
        assert len(fake_http.by("GET", "cdn-magnific.example.com")) == 2

    def test_cross_tool_resume_job_rejected_without_http(
        self, magnific_env, fake_http
    ):
        result = MagnificVideoUpscale().execute(
            {
                "resume_job": {
                    "provider": "magnific",
                    "tool": "magnific_image_upscale",
                    "mode": "creative",
                    "task_id": VIDEO_TASK_ID,
                    "status_url": f"https://api.magnific.com/v1/ai/image-upscaler/{VIDEO_TASK_ID}",
                }
            }
        )
        assert result.success is False
        assert result.cost_usd == 0.0
        assert "does not belong" in (result.error or "")
        assert fake_http.calls == []


class TestVideoPrecisionMode:
    def test_contract_file_pins_verified_video_precision_schema(self):
        contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
        precision = contract["video_precision"]

        assert precision["mode"] == "precision"
        assert precision["call"] == {"method": "POST", "path": "/v1/ai/video-upscaler-precision"}
        assert precision["poll"] == {
            "method": "GET",
            "path": "/v1/ai/video-upscaler-precision/{task_id}",
        }
        assert precision["verified_on"] == "2026-12-17"
        assert "docs.magnific.com" in precision["source"]

        schema = precision["input_schema"]
        assert schema["additionalProperties"] is False
        assert schema["required"] == ["video"]
        props = schema["properties"]
        assert set(props.keys()) == {
            "video",
            "resolution",
            "fps_boost",
            "sharpen",
            "smart_grain",
            "strength",
            "output_format",
            "webhook_url",
        }
        assert props["resolution"]["enum"] == ["720p", "1k", "2k", "4k"]
        assert props["strength"] == {
            "type": "integer",
            "minimum": 0,
            "maximum": 100,
            "default": 60,
        }
        assert props["output_format"]["enum"] == ["h264", "prores_422_hq"]
        assert "creativity" not in props
        assert "flavor" not in props

    def test_precision_dry_run_resolves_endpoint_and_upload_requirement_without_http(
        self, no_magnific_env, fake_http, tmp_path
    ):
        clip = tmp_path / "archival.mov"
        clip.write_bytes(b"quicktime-bytes")
        tool = MagnificVideoUpscale()

        local_plan = tool.dry_run(
            {
                "input_path": str(clip),
                "mode": "precision",
                "resolution": "4k",
                "strength": 75,
                "output_format": "prores_422_hq",
            }
        )
        assert fake_http.calls == []
        assert local_plan["valid"] is True
        assert local_plan["estimated_cost_usd"] is None
        assert local_plan["cost_status"] == "quote_required"
        assert local_plan["mode"] == "precision"
        assert (
            local_plan["endpoint"]
            == "https://api.magnific.com/v1/ai/video-upscaler-precision"
        )
        assert (
            local_plan["status_endpoint"]
            == "https://api.magnific.com/v1/ai/video-upscaler-precision/{task_id}"
        )
        assert local_plan["requires_upload"] is True

        url_result = tool.execute(
            {
                "input_url": "https://assets.example.com/archival.mp4",
                "mode": "precision",
                "strength": 40,
                "dry_run": True,
            }
        )
        assert fake_http.calls == []
        assert url_result.success, url_result.error
        assert url_result.cost_usd == 0.0
        assert url_result.data["dry_run"] is True
        assert url_result.data["estimated_cost_usd"] is None
        assert url_result.data["cost_status"] == "quote_required"
        assert (
            url_result.data["endpoint"]
            == "https://api.magnific.com/v1/ai/video-upscaler-precision"
        )
        assert url_result.data["requires_upload"] is False

    def test_precision_mode_submits_polls_and_captures_x_frames_billed(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "out" / "precision_4k.mp4"
        job_path = tmp_path / "jobs" / "precision.json"

        fake_http.add(
            "POST",
            "/v1/ai/video-upscaler-precision",
            FakeResponse(
                200,
                _task_envelope("CREATED"),
                headers={"X-Frames-Billed": "192"},
            ),
        )
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler-precision/{VIDEO_TASK_ID}",
            _task_envelope("IN_PROGRESS"),
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(
                200,
                content=b"precision-upscaled-mp4",
                headers={"Content-Type": "video/mp4"},
            ),
        )

        result = MagnificVideoUpscale().execute(
            {
                "input_url": "https://assets.example.com/doc_clip.mp4",
                "output_path": str(out),
                "mode": "precision",
                "resolution": "4k",
                "fps_boost": True,
                "sharpen": 30,
                "smart_grain": 15,
                "strength": 80,
                "output_format": "h264",
                "provider_params": {"webhook_url": "https://hooks.example.com/precision"},
                "job_path": str(job_path),
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert out.read_bytes() == b"precision-upscaled-mp4"

        posts = fake_http.by("POST", "/v1/ai/video-upscaler-precision")
        assert len(posts) == 1
        assert posts[0]["url"] == "https://api.magnific.com/v1/ai/video-upscaler-precision"
        assert posts[0]["headers"]["x-magnific-api-key"] == "mag-test-key"
        assert posts[0]["json"] == {
            "video": "https://assets.example.com/doc_clip.mp4",
            "resolution": "4k",
            "fps_boost": True,
            "sharpen": 30,
            "smart_grain": 15,
            "strength": 80,
            "output_format": "h264",
            "webhook_url": "https://hooks.example.com/precision",
        }

        polls = fake_http.by("GET", f"/v1/ai/video-upscaler-precision/{VIDEO_TASK_ID}")
        assert len(polls) == 2

        assert result.data["mode"] == "precision"
        assert result.data["frames_billed"] == 192
        assert result.data["resume_job"]["frames_billed"] == 192
        assert result.data["cost_status"] == "unquoted"
        assert result.data["billing_model"] == "credits"
        assert result.model == "magnific:precision"

        saved_checkpoint = json.loads(job_path.read_text(encoding="utf-8"))
        assert saved_checkpoint["frames_billed"] == 192
        assert saved_checkpoint["mode"] == "precision"

    def test_precision_mode_omits_frames_billed_when_header_absent(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "precision_no_header.mp4"
        fake_http.add("POST", "/v1/ai/video-upscaler-precision", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler-precision/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"mp4-data", headers={"Content-Type": "video/mp4"}),
        )

        result = MagnificVideoUpscale().execute(
            {
                "input_url": "https://assets.example.com/clip.mp4",
                "output_path": str(out),
                "mode": "precision",
            }
        )

        assert result.success, result.error
        assert "frames_billed" not in result.data
        assert "frames_billed" not in result.data["resume_job"]

    def test_precision_local_upload_and_prores_multi_artifact_delivery(
        self, magnific_env, fake_http, tmp_path
    ):
        src = tmp_path / "archival_clip.mov"
        src.write_bytes(b"raw-archival-mov")
        out = tmp_path / "masters" / "archival_4k.mov"
        generated = [CDN_MP4_URL, CDN_MOV_URL]

        fake_http.add("POST", "/v1/ai/uploads/request-url", _upload_response("video/quicktime"))
        fake_http.add("PUT", UPLOAD_PUT_URL, FakeResponse(200))
        fake_http.add(
            "POST",
            "/v1/ai/video-upscaler-precision",
            FakeResponse(
                200,
                _task_envelope("CREATED"),
                headers={"x-frames-billed": "120"},
            ),
        )
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler-precision/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=generated),
        )
        fake_http.add(
            "GET",
            CDN_MOV_URL,
            FakeResponse(
                200,
                content=b"PRECISION-PRORES-MASTER",
                headers={"Content-Type": "video/quicktime"},
            ),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(
                200,
                content=b"PRECISION-H264-PREVIEW",
                headers={"Content-Type": "video/mp4"},
            ),
        )

        result = MagnificVideoUpscale().execute(
            {
                "input_path": str(src),
                "output_path": str(out),
                "mode": "precision",
                "resolution": "4k",
                "strength": 65,
                "output_format": "prores_422_hq",
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert out.read_bytes() == b"PRECISION-PRORES-MASTER"
        assert len(result.data["output_paths"]) == 2
        companion = Path(result.data["output_paths"][1])
        assert companion.suffix == ".mp4"
        assert companion.read_bytes() == b"PRECISION-H264-PREVIEW"
        assert result.data["primary_output_path"] == str(out)
        assert result.data["generated_urls"] == generated
        assert result.data["format"] == "video/quicktime"
        assert result.data["frames_billed"] == 120
        assert result.artifacts == [str(out), str(companion)]

        put_calls = fake_http.by("PUT")
        assert len(put_calls) == 1
        assert put_calls[0]["data"] == b"raw-archival-mov"
        assert "x-magnific-api-key" not in {k.lower() for k in put_calls[0]["headers"]}

        submit_calls = fake_http.by("POST", "/v1/ai/video-upscaler-precision")
        assert len(submit_calls) == 1
        assert submit_calls[0]["json"] == {
            "video": UPLOAD_ASSET_URL,
            "resolution": "4k",
            "strength": 65,
            "output_format": "prores_422_hq",
        }

    def test_precision_poll_timeout_and_resume_preserves_frames_billed_without_resubmit(
        self, magnific_env, fake_http, tmp_path
    ):
        src = tmp_path / "doc.mp4"
        src.write_bytes(b"doc-mp4-bytes")
        out = tmp_path / "doc_precision.mov"
        job_path = tmp_path / "jobs" / "precision_timeout.json"

        fake_http.add("POST", "/v1/ai/uploads/request-url", _upload_response("video/mp4"))
        fake_http.add("PUT", UPLOAD_PUT_URL, FakeResponse(200))
        fake_http.add(
            "POST",
            "/v1/ai/video-upscaler-precision",
            FakeResponse(
                200,
                _task_envelope("CREATED"),
                headers={"X-Frames-Billed": "240"},
            ),
        )
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler-precision/{VIDEO_TASK_ID}",
            _task_envelope("IN_PROGRESS"),
        )

        first = MagnificVideoUpscale().execute(
            {
                "input_path": str(src),
                "output_path": str(out),
                "mode": "precision",
                "output_format": "prores_422_hq",
                "job_path": str(job_path),
                "poll_timeout": 2.5,
                "poll_interval": 1.0,
            }
        )

        assert first.success is False
        assert first.cost_usd is None
        assert job_path.exists()
        assert first.data["frames_billed"] == 240
        assert first.data["resume_job"]["frames_billed"] == 240
        assert first.data["resume_job"]["mode"] == "precision"
        assert (
            first.data["resume_job"]["status_url"]
            == f"https://api.magnific.com/v1/ai/video-upscaler-precision/{VIDEO_TASK_ID}"
        )

        # Resume from saved job_path: no upload, no POST; frames_billed preserved on completion
        fake_http.calls.clear()
        fake_http._routes.clear()
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler-precision/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL, CDN_MOV_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MOV_URL,
            FakeResponse(200, content=b"resumed-precision-mov", headers={"Content-Type": "video/quicktime"}),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"resumed-precision-mp4", headers={"Content-Type": "video/mp4"}),
        )

        resumed = MagnificVideoUpscale().execute(
            {
                "resume_job": str(job_path),
                "poll_timeout": 30.0,
            }
        )

        assert resumed.success, resumed.error
        assert resumed.cost_usd is None
        assert out.read_bytes() == b"resumed-precision-mov"
        assert resumed.data["frames_billed"] == 240
        assert resumed.data["resume_job"]["frames_billed"] == 240
        assert len(resumed.data["output_paths"]) == 2
        assert fake_http.by("POST") == []
        assert fake_http.by("PUT") == []
        assert len(fake_http.by("GET", f"/v1/ai/video-upscaler-precision/{VIDEO_TASK_ID}")) == 1

    def test_precision_download_failure_resume_preserves_frames_billed_without_api_calls(
        self, magnific_env, fake_http, tmp_path, monkeypatch
    ):
        out = tmp_path / "precision_recovered.mp4"
        job_path = tmp_path / "precision_dl.json"

        fake_http.add(
            "POST",
            "/v1/ai/video-upscaler-precision",
            FakeResponse(
                200,
                _task_envelope("CREATED"),
                headers={"X-Frames-Billed": "96"},
            ),
        )
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler-precision/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL]),
        )
        fake_http.add("GET", CDN_MP4_URL, FakeResponse(503, text="CDN unavailable"))

        failed = MagnificVideoUpscale().execute(
            {
                "input_url": "https://assets.example.com/clip.mp4",
                "output_path": str(out),
                "mode": "precision",
                "job_path": str(job_path),
            }
        )

        assert failed.success is False
        assert failed.cost_usd is None
        assert failed.data["frames_billed"] == 96
        assert failed.data["resume_job"]["frames_billed"] == 96

        monkeypatch.delenv("MAGNIFIC_API_KEY", raising=False)
        fake_http.calls.clear()
        fake_http._routes.clear()
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"recovered-precision-mp4", headers={"Content-Type": "video/mp4"}),
        )

        recovered = MagnificVideoUpscale().execute({"resume_job": str(job_path)})

        assert recovered.success, recovered.error
        assert out.read_bytes() == b"recovered-precision-mp4"
        assert recovered.data["frames_billed"] == 96
        assert fake_http.by("POST") == []
        assert fake_http.by("PUT") == []
        assert fake_http.by("GET", "/v1/ai/video-upscaler-precision/") == []


class TestVideoTopazMode:
    def test_contract_file_pins_verified_video_topaz_schema(self):
        contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
        topaz = contract["video_topaz"]

        assert topaz["mode"] == "topaz"
        assert topaz["call"] == {"method": "POST", "path": "/v1/ai/video-upscaler-topaz"}
        assert topaz["poll"] == {
            "method": "GET",
            "path": "/v1/ai/video-upscaler-topaz/{task_id}",
        }
        assert topaz["verified_on"] == "2026-12-17"
        assert "docs.magnific.com" in topaz["source"]

        schema = topaz["input_schema"]
        assert schema["additionalProperties"] is False
        assert set(schema["required"]) == {"video", "enhancement_model"}
        props = schema["properties"]
        assert set(props.keys()) == {
            "video",
            "enhancement_model",
            "resolution",
            "target_fps",
            "frame_interpolation",
            "noise",
            "webhook_url",
        }
        assert props["enhancement_model"] == {
            "type": "string",
            "enum": ["starlight_precise_2_5", "starlight_fast_2"],
            "default": "starlight_precise_2_5",
        }
        assert props["resolution"]["enum"] == ["720p", "1k", "2k", "4k"]
        assert props["target_fps"] == {"type": "integer", "minimum": 1, "maximum": 60}
        assert props["frame_interpolation"] == {
            "type": "string",
            "enum": ["apollo", "chronos"],
            "default": "apollo",
        }
        assert props["noise"] == {
            "type": "number",
            "minimum": 0,
            "maximum": 1,
            "default": 0,
        }
        assert "output_format" not in props
        assert "creativity" not in props
        assert "flavor" not in props
        assert "strength" not in props

    def test_tool_input_schema_exposes_all_four_modes_and_mode_parameters(self):
        props = MagnificVideoUpscale().input_schema["properties"]
        assert props["mode"]["enum"] == ["standard", "turbo", "precision", "topaz"]
        assert "strength" in props
        assert "enhancement_model" in props
        assert "target_fps" in props
        assert "frame_interpolation" in props
        assert "noise" in props

    def test_topaz_dry_run_resolves_endpoint_and_upload_requirement_without_http(
        self, no_magnific_env, fake_http, tmp_path
    ):
        clip = tmp_path / "film_scan.mp4"
        clip.write_bytes(b"mp4-bytes")
        tool = MagnificVideoUpscale()

        local_plan = tool.dry_run(
            {
                "input_path": str(clip),
                "mode": "topaz",
                "resolution": "4k",
                "target_fps": 60,
                "frame_interpolation": "chronos",
                "noise": 0.25,
            }
        )
        assert fake_http.calls == []
        assert local_plan["valid"] is True
        assert local_plan["estimated_cost_usd"] is None
        assert local_plan["cost_status"] == "quote_required"
        assert local_plan["mode"] == "topaz"
        assert local_plan["endpoint"] == "https://api.magnific.com/v1/ai/video-upscaler-topaz"
        assert (
            local_plan["status_endpoint"]
            == "https://api.magnific.com/v1/ai/video-upscaler-topaz/{task_id}"
        )
        assert local_plan["requires_upload"] is True

        url_result = tool.execute(
            {
                "input_url": "https://assets.example.com/film_scan.mp4",
                "mode": "topaz",
                "enhancement_model": "starlight_fast_2",
                "dry_run": True,
            }
        )
        assert fake_http.calls == []
        assert url_result.success, url_result.error
        assert url_result.cost_usd == 0.0
        assert url_result.data["dry_run"] is True
        assert url_result.data["estimated_cost_usd"] is None
        assert url_result.data["cost_status"] == "quote_required"
        assert url_result.data["endpoint"] == "https://api.magnific.com/v1/ai/video-upscaler-topaz"
        assert url_result.data["requires_upload"] is False

    def test_topaz_mode_defaults_enhancement_model_to_starlight_precise_2_5(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "topaz_default.mp4"
        fake_http.add("POST", "/v1/ai/video-upscaler-topaz", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler-topaz/{VIDEO_TASK_ID}",
            _task_envelope("IN_PROGRESS"),
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"topaz-default-mp4", headers={"Content-Type": "video/mp4"}),
        )

        result = MagnificVideoUpscale().execute(
            {
                "input_url": "https://assets.example.com/scene.mp4",
                "output_path": str(out),
                "mode": "topaz",
                "resolution": "2k",
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert out.read_bytes() == b"topaz-default-mp4"
        assert result.data["mode"] == "topaz"
        assert result.model == "magnific:topaz"

        posts = fake_http.by("POST", "/v1/ai/video-upscaler-topaz")
        assert len(posts) == 1
        assert posts[0]["url"] == "https://api.magnific.com/v1/ai/video-upscaler-topaz"
        assert posts[0]["headers"]["x-magnific-api-key"] == "mag-test-key"
        assert posts[0]["json"] == {
            "video": "https://assets.example.com/scene.mp4",
            "enhancement_model": "starlight_precise_2_5",
            "resolution": "2k",
        }

        polls = fake_http.by("GET", f"/v1/ai/video-upscaler-topaz/{VIDEO_TASK_ID}")
        assert len(polls) == 2

    def test_topaz_mode_accepts_starlight_fast_2_fps_interpolation_noise_and_webhook(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "topaz_fast_60fps.mp4"
        fake_http.add("POST", "/v1/ai/video-upscaler-topaz", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler-topaz/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"topaz-fast-mp4", headers={"Content-Type": "video/mp4"}),
        )

        result = MagnificVideoUpscale().execute(
            {
                "input_url": "https://assets.example.com/raw_footage.mp4",
                "output_path": str(out),
                "mode": "topaz",
                "enhancement_model": "starlight_fast_2",
                "resolution": "4k",
                "target_fps": 60,
                "frame_interpolation": "chronos",
                "noise": 0.35,
                "provider_params": {"webhook_url": "https://hooks.example.com/topaz"},
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert out.read_bytes() == b"topaz-fast-mp4"

        posts = fake_http.by("POST", "/v1/ai/video-upscaler-topaz")
        assert len(posts) == 1
        assert posts[0]["json"] == {
            "video": "https://assets.example.com/raw_footage.mp4",
            "enhancement_model": "starlight_fast_2",
            "resolution": "4k",
            "target_fps": 60,
            "frame_interpolation": "chronos",
            "noise": 0.35,
            "webhook_url": "https://hooks.example.com/topaz",
        }

    def test_topaz_local_upload_and_provider_params_model_override(
        self, magnific_env, fake_http, tmp_path
    ):
        src = tmp_path / "vintage.webm"
        src.write_bytes(b"raw-webm-bytes")
        out = tmp_path / "vintage_starlight.mp4"

        fake_http.add("POST", "/v1/ai/uploads/request-url", _upload_response("video/webm"))
        fake_http.add("PUT", UPLOAD_PUT_URL, FakeResponse(200))
        fake_http.add("POST", "/v1/ai/video-upscaler-topaz", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler-topaz/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"starlight-output", headers={"Content-Type": "video/mp4"}),
        )

        result = MagnificVideoUpscale().execute(
            {
                "input_path": str(src),
                "output_path": str(out),
                "mode": "topaz",
                "resolution": "2k",
                "target_fps": 24,
                "frame_interpolation": "apollo",
                "noise": 1,
                "provider_params": {"enhancement_model": "starlight_fast_2"},
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert out.read_bytes() == b"starlight-output"

        put_calls = fake_http.by("PUT")
        assert len(put_calls) == 1
        assert put_calls[0]["data"] == b"raw-webm-bytes"
        assert "x-magnific-api-key" not in {k.lower() for k in put_calls[0]["headers"]}

        submit_calls = fake_http.by("POST", "/v1/ai/video-upscaler-topaz")
        assert len(submit_calls) == 1
        assert submit_calls[0]["json"] == {
            "video": UPLOAD_ASSET_URL,
            "enhancement_model": "starlight_fast_2",
            "resolution": "2k",
            "target_fps": 24,
            "frame_interpolation": "apollo",
            "noise": 1,
        }

    def test_topaz_poll_timeout_and_download_failure_resume_without_resubmit(
        self, magnific_env, fake_http, tmp_path, monkeypatch
    ):
        src = tmp_path / "topaz_clip.mp4"
        src.write_bytes(b"topaz-source-mp4")
        out = tmp_path / "topaz_final.mp4"
        job_path = tmp_path / "jobs" / "topaz_job.json"

        fake_http.add("POST", "/v1/ai/uploads/request-url", _upload_response("video/mp4"))
        fake_http.add("PUT", UPLOAD_PUT_URL, FakeResponse(200))
        fake_http.add("POST", "/v1/ai/video-upscaler-topaz", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler-topaz/{VIDEO_TASK_ID}",
            _task_envelope("IN_PROGRESS"),
        )

        timed_out = MagnificVideoUpscale().execute(
            {
                "input_path": str(src),
                "output_path": str(out),
                "mode": "topaz",
                "job_path": str(job_path),
                "poll_timeout": 2.5,
                "poll_interval": 1.0,
            }
        )

        assert timed_out.success is False
        assert timed_out.cost_usd is None
        assert job_path.exists()
        assert timed_out.data["resume_job"]["mode"] == "topaz"
        assert (
            timed_out.data["resume_job"]["status_url"]
            == f"https://api.magnific.com/v1/ai/video-upscaler-topaz/{VIDEO_TASK_ID}"
        )

        # Resume 1: task completes, CDN download fails -> checkpoint updated with COMPLETED + URLs
        fake_http.calls.clear()
        fake_http._routes.clear()
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler-topaz/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL]),
        )
        fake_http.add("GET", CDN_MP4_URL, FakeResponse(503, text="CDN transient error"))

        dl_failed = MagnificVideoUpscale().execute(
            {
                "resume_job": str(job_path),
                "job_path": str(job_path),
                "poll_timeout": 30.0,
            }
        )

        assert dl_failed.success is False
        assert dl_failed.cost_usd is None
        assert dl_failed.data["resume_job"]["status"] == "COMPLETED"
        assert dl_failed.data["resume_job"]["generated"] == [CDN_MP4_URL]
        assert fake_http.by("POST") == []
        assert fake_http.by("PUT") == []
        assert len(fake_http.by("GET", f"/v1/ai/video-upscaler-topaz/{VIDEO_TASK_ID}")) == 1

        # Resume 2: download-only recovery works even without API key
        monkeypatch.delenv("MAGNIFIC_API_KEY", raising=False)
        fake_http.calls.clear()
        fake_http._routes.clear()
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"topaz-recovered-mp4", headers={"Content-Type": "video/mp4"}),
        )

        recovered = MagnificVideoUpscale().execute({"resume_job": str(job_path)})

        assert recovered.success, recovered.error
        assert recovered.cost_usd is None
        assert out.read_bytes() == b"topaz-recovered-mp4"
        assert fake_http.by("POST") == []
        assert fake_http.by("PUT") == []
        assert fake_http.by("GET", "/v1/ai/video-upscaler-topaz/") == []


class TestCrossModeValidation:
    @pytest.mark.parametrize(
        ("inputs", "match"),
        [
            # Precision: reject Standard/Turbo-only and Topaz-only params
            (
                {"input_url": "https://example.com/a.mp4", "mode": "precision", "creativity": 10},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "precision", "flavor": "vivid"},
                "Additional properties",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "precision",
                    "enhancement_model": "starlight_precise_2_5",
                },
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "precision", "target_fps": 30},
                "Additional properties",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "precision",
                    "frame_interpolation": "apollo",
                },
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "precision", "noise": 0.2},
                "Additional properties",
            ),
            # Precision: bounds and type validation
            (
                {"input_url": "https://example.com/a.mp4", "mode": "precision", "strength": -1},
                "strength",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "precision", "strength": 101},
                "strength",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "precision", "strength": True},
                "strength",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "precision", "sharpen": 101},
                "sharpen",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "precision", "smart_grain": -1},
                "smart_grain",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "precision",
                    "output_format": "mkv",
                },
                "output_format",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "precision",
                    "provider_params": {"creativity": 20},
                },
                "Additional properties",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "precision",
                    "provider_params": {"webhook_url": "http://insecure.example.com/hook"},
                },
                "webhook_url",
            ),
            # Topaz: reject Standard/Turbo/Precision-only params (including output_format)
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "creativity": 10},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "flavor": "natural"},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "fps_boost": True},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "sharpen": 20},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "smart_grain": 10},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "strength": 60},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "output_format": "h264"},
                "Additional properties",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "topaz",
                    "output_format": "prores_422_hq",
                },
                "Additional properties",
            ),
            # Topaz: bounds, enum, and type validation
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "topaz",
                    "enhancement_model": "starlight_v99",
                },
                "enhancement_model",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "topaz",
                    "provider_params": {"enhancement_model": None},
                },
                "enhancement_model",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "resolution": "8k"},
                "resolution",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "target_fps": 0},
                "target_fps",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "target_fps": 61},
                "target_fps",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "target_fps": 29.97},
                "target_fps",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "target_fps": True},
                "target_fps",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "topaz",
                    "frame_interpolation": "optical_flow",
                },
                "frame_interpolation",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "noise": -0.01},
                "noise",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "noise": 1.01},
                "noise",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "noise": True},
                "noise",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "topaz", "noise": "0.5"},
                "noise",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "topaz",
                    "provider_params": {"webhook_url": "http://insecure.example.com/hook"},
                },
                "webhook_url",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "topaz",
                    "provider_params": {"video": "http://insecure.example.com/clip.mp4"},
                },
                "video",
            ),
            # Standard & Turbo: reject Precision-only and Topaz-only params
            (
                {"input_url": "https://example.com/a.mp4", "mode": "standard", "target_fps": 30},
                "Additional properties",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "standard",
                    "frame_interpolation": "apollo",
                },
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "standard", "noise": 0.1},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "turbo", "strength": 50},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "turbo", "target_fps": 60},
                "Additional properties",
            ),
            (
                {
                    "input_url": "https://example.com/a.mp4",
                    "mode": "turbo",
                    "frame_interpolation": "chronos",
                },
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.mp4", "mode": "turbo", "noise": 0.5},
                "Additional properties",
            ),
        ],
    )
    def test_mode_mismatched_and_out_of_range_params_rejected_before_http(
        self, magnific_env, fake_http, inputs, match
    ):
        result = MagnificVideoUpscale().execute(inputs)
        assert result.success is False
        assert result.cost_usd == 0.0
        assert match.lower() in (result.error or "").lower(), result.error
        assert fake_http.calls == []

    @pytest.mark.parametrize(
        "extra_inputs",
        [
            {"mode": "precision", "creativity": 15},
            {"mode": "precision", "flavor": "vivid"},
            {"mode": "precision", "enhancement_model": "starlight_precise_2_5"},
            {"mode": "topaz", "output_format": "prores_422_hq"},
            {"mode": "topaz", "strength": 50},
            {"mode": "topaz", "creativity": 10},
            {"mode": "standard", "enhancement_model": "starlight_fast_2"},
            {"mode": "turbo", "target_fps": 60},
        ],
    )
    def test_local_input_path_fails_cross_mode_validation_before_upload_or_submit(
        self, magnific_env, fake_http, tmp_path, extra_inputs
    ):
        clip = tmp_path / "local.mp4"
        clip.write_bytes(b"valid-local-mp4-bytes")

        result = MagnificVideoUpscale().execute({"input_path": str(clip), **extra_inputs})
        assert result.success is False
        assert result.cost_usd == 0.0
        assert "additional properties" in (result.error or "").lower(), result.error
        assert fake_http.calls == []


class TestVideoSecurityAndUploadIntegrity:
    def test_upload_init_disables_redirects_and_rejects_302_and_put_rejects_304(
        self, magnific_env, fake_http, tmp_path
    ):
        clip = tmp_path / "clip.mp4"
        clip.write_bytes(b"video-bytes")

        # 302 on authenticated upload init POST
        fake_http.add(
            "POST",
            "/v1/ai/uploads/request-url",
            FakeResponse(302, headers={"Location": "https://evil.example.com/leak"}),
        )
        r_init = MagnificVideoUpscale().execute({"input_path": str(clip)})
        assert r_init.success is False
        assert "302" in (r_init.error or "")
        inits = fake_http.by("POST", "/v1/ai/uploads/request-url")
        assert len(inits) == 1
        assert inits[0].get("allow_redirects") is False

        # 304 on unauthenticated PUT
        fake_http.calls.clear()
        fake_http._routes.clear()
        fake_http.add("POST", "/v1/ai/uploads/request-url", _upload_response("video/mp4"))
        fake_http.add("PUT", UPLOAD_PUT_URL, FakeResponse(304))
        r_put = MagnificVideoUpscale().execute({"input_path": str(clip)})
        assert r_put.success is False
        assert "304" in (r_put.error or "")
        assert fake_http.by("POST", "/v1/ai/video-upscaler") == []

    def test_video_default_output_path_sanitizes_traversal_task_id(
        self, magnific_env, fake_http, tmp_path, monkeypatch
    ):
        work_dir = tmp_path / "video_workdir"
        work_dir.mkdir()
        monkeypatch.chdir(work_dir)
        evil_id = "../../escaped_video"

        fake_http.add(
            "POST",
            "/v1/ai/video-upscaler",
            {"data": {"task_id": evil_id, "status": "CREATED", "generated": []}},
        )
        fake_http.add(
            "GET",
            "/v1/ai/video-upscaler/",
            {"data": {"task_id": evil_id, "status": "COMPLETED", "generated": [CDN_MP4_URL]}},
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"mp4-safe", headers={"Content-Type": "video/mp4"}),
        )

        result = MagnificVideoUpscale().execute(
            {"input_url": "https://assets.example.com/clip.mp4"}
        )
        assert result.success, result.error
        raw_out = result.data["output_path"]
        assert "/" not in raw_out and "\\" not in raw_out and ".." not in raw_out
        saved = Path(raw_out).resolve()
        assert saved.parent == work_dir.resolve()
        assert saved.name == "magnific_standard_escaped_video.mp4"
        assert saved.read_bytes() == b"mp4-safe"

    def test_keyless_video_execute_makes_zero_http_calls_with_api_key_hint(
        self, no_magnific_env, fake_http
    ):
        result = MagnificVideoUpscale().execute(
            {"input_url": "https://assets.example.com/clip.mp4"}
        )
        assert result.success is False
        assert result.cost_usd == 0.0
        assert "MAGNIFIC_API_KEY" in (result.error or "")
        assert fake_http.calls == []

    def test_video_check_dependencies_supports_freepik_fallback(
        self, no_magnific_env, monkeypatch
    ):
        tool = MagnificVideoUpscale()
        with pytest.raises(DependencyError, match="MAGNIFIC_API_KEY"):
            tool.check_dependencies()
        monkeypatch.setenv("FREEPIK_API_KEY", "fpk-video-key")
        tool.check_dependencies()
        assert tool.get_status() == ToolStatus.AVAILABLE

    def test_streaming_upload_branch_for_file_over_16_mib(
        self, magnific_env, fake_http, tmp_path
    ):
        large_clip = tmp_path / "large_sparse.mp4"
        size_bytes = magnific_client.UPLOAD_STREAM_THRESHOLD_BYTES + 1024
        with large_clip.open("wb") as fh:
            fh.truncate(size_bytes)

        out = tmp_path / "large_out.mp4"
        fake_http.add("POST", "/v1/ai/uploads/request-url", _upload_response("video/mp4"))
        fake_http.add("PUT", UPLOAD_PUT_URL, FakeResponse(200))
        fake_http.add("POST", "/v1/ai/video-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/video-upscaler/{VIDEO_TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_MP4_URL]),
        )
        fake_http.add(
            "GET",
            CDN_MP4_URL,
            FakeResponse(200, content=b"upscaled-large", headers={"Content-Type": "video/mp4"}),
        )

        result = MagnificVideoUpscale().execute(
            {"input_path": str(large_clip), "output_path": str(out)}
        )
        assert result.success, result.error
        puts = fake_http.by("PUT", UPLOAD_PUT_URL)
        assert len(puts) == 1
        assert puts[0]["data_is_stream"] is True
        assert puts[0]["data_size"] == size_bytes
        assert "x-magnific-api-key" not in {k.lower() for k in puts[0]["headers"]}

    def test_video_input_schema_includes_webhook_url_and_mode_applicability_notes(self):
        props = MagnificVideoUpscale.input_schema["properties"]
        assert "webhook_url" in props
        for field in ("creativity", "flavor"):
            desc = props[field].get("description", "")
            assert "standard" in desc.lower() and "turbo" in desc.lower(), (
                f"{field} missing mode note: {desc!r}"
            )
        for field in ("fps_boost", "sharpen", "smart_grain", "output_format"):
            desc = props[field].get("description", "")
            assert "precision" in desc.lower(), f"{field} missing mode note: {desc!r}"

    @pytest.mark.parametrize(
        "bad_webhook",
        ["https://", "https://bad url", "https://hooks.example.com/bad path"],
    )
    def test_video_malformed_webhook_url_rejected_before_http(
        self, magnific_env, fake_http, bad_webhook
    ):
        res = MagnificVideoUpscale().execute(
            {
                "input_url": "https://assets.example.com/clip.mp4",
                "webhook_url": bad_webhook,
            }
        )
        assert res.success is False
        assert res.cost_usd == 0.0
        assert "webhook_url" in (res.error or "").lower()
        assert fake_http.calls == []

    @pytest.mark.parametrize(
        "override_value",
        [
            "http://insecure.example.com/evil.mp4",
            "https://attacker.example.com/other.mp4",
        ],
    )
    def test_video_provider_params_cannot_override_video_field(
        self, magnific_env, fake_http, override_value
    ):
        res = MagnificVideoUpscale().execute(
            {
                "input_url": "https://assets.example.com/clip.mp4",
                "provider_params": {"video": override_value},
            }
        )
        assert res.success is False
        assert res.cost_usd == 0.0
        assert "video" in (res.error or "").lower()
        assert fake_http.calls == []













