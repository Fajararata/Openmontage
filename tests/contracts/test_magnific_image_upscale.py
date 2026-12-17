"""Offline contract tests for the Magnific image upscaler tool and shared client.

Every external HTTP call is faked at the ``tools.magnific_client.requests`` seam
and polling timing uses a deterministic fake monotonic clock.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path
from typing import Any

import pytest
from requests.exceptions import ChunkedEncodingError, ContentDecodingError
from requests.exceptions import ConnectionError as RequestsConnectionError
from requests.exceptions import Timeout as RequestsTimeout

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
from tools.enhancement.magnific_image_upscale import MagnificImageUpscale
from tools.provider_pricing import PriceQuoteRequired

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = REPO_ROOT / "tools" / "provider_contracts" / "magnific_upscaler.json"


class TestContractAndDiscovery:
    def test_contract_file_pins_verified_magnific_creative_schema(self):
        assert CONTRACT_PATH.exists()
        contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
        about = contract["_about"]
        assert about["provider"] == "magnific"
        assert about["base_url"] == "https://api.magnific.com"
        assert about["auth_header"] == "x-magnific-api-key"
        assert "docs.magnific.com" in about["source"]
        assert about["verified_on"] == "2026-12-17"

        creative = contract["image_creative"]
        assert creative["call"] == {"method": "POST", "path": "/v1/ai/image-upscaler"}
        assert creative["poll"] == {"method": "GET", "path": "/v1/ai/image-upscaler/{task_id}"}
        assert "docs.magnific.com" in creative["source"]
        assert creative["verified_on"] == "2026-12-17"
        assert creative["input_schema"]["additionalProperties"] is False
        assert "image" in creative["input_schema"]["required"]

    def test_registry_discovers_magnific_image_upscale(self, isolated_tool_registry):
        isolated_tool_registry.discover()
        tool = isolated_tool_registry.get("magnific_image_upscale")
        assert tool is not None
        assert isinstance(tool, BaseTool)
        assert tool.name == "magnific_image_upscale"
        assert tool.provider == "magnific"
        assert tool.tier == ToolTier.ENHANCE
        assert tool.capability == "enhancement"
        assert tool.runtime == ToolRuntime.API
        assert tool.execution_mode == ExecutionMode.SYNC
        assert tool.resume_support == ResumeSupport.FROM_CHECKPOINT
        assert tool.retry_policy.max_retries == 0
        assert tool.dependencies == ["env:MAGNIFIC_API_KEY"]
        assert tool.fallback_tools == ["upscale"]
        assert tool.agent_skills == ["magnific-upscale"]
        assert tool.get_info()["agent_skills"] == ["magnific-upscale"]
        assert tool.capabilities == ["image_upscale"]
        assert tool in isolated_tool_registry.get_by_capability("enhancement")
        assert tool in isolated_tool_registry.find_by_capability("image_upscale")
        assert tool not in isolated_tool_registry.find_by_capability("video_upscale")

    def test_magnific_layer3_skill_exists_and_execute_examples_match_input_schema(
        self, isolated_tool_registry
    ):
        from tests.contracts.test_skill_execute_examples import _CALL_RE, _top_level_keys

        isolated_tool_registry.discover()
        skill_path = REPO_ROOT / ".agents" / "skills" / "magnific-upscale" / "SKILL.md"
        assert skill_path.exists(), f"Missing Layer 3 skill at {skill_path}"

        text = skill_path.read_text(encoding="utf-8")
        examples = [
            (m.group(1) or m.group(3) or m.group(2), _top_level_keys(text, m.end()))
            for m in _CALL_RE.finditer(text)
        ]
        tool_names = {name for name, _ in examples}
        assert "magnific_image_upscale" in tool_names
        assert "magnific_video_upscale" in tool_names

        for tool_name, keys in examples:
            tool = isolated_tool_registry.get(tool_name)
            assert tool is not None, f"Unregistered tool in skill example: {tool_name!r}"
            assert keys, f"Empty or unparsed execute() dict for {tool_name}"
            props = (tool.input_schema or {}).get("properties", {})
            unknown = [k for k in keys if k not in props]
            assert not unknown, (
                f"{skill_path}: {tool_name}.execute() passes unknown keys {unknown}; "
                f"valid: {sorted(props)}"
            )

    def test_get_status_keyless_primary_and_freepik_fallback(
        self, no_magnific_env, monkeypatch
    ):
        from tools.enhancement.magnific_image_upscale import MagnificImageUpscale

        tool = MagnificImageUpscale()
        assert tool.get_status() == ToolStatus.UNAVAILABLE

        monkeypatch.setenv("MAGNIFIC_API_KEY", "   ")
        assert tool.get_status() == ToolStatus.UNAVAILABLE

        monkeypatch.setenv("FREEPIK_API_KEY", "fpk-fallback-key")
        assert tool.get_status() == ToolStatus.AVAILABLE

        monkeypatch.delenv("FREEPIK_API_KEY", raising=False)
        monkeypatch.setenv("MAGNIFIC_API_KEY", "mag-primary-key")
        assert tool.get_status() == ToolStatus.AVAILABLE


class TestPricingAndDryRun:
    def test_estimate_cost_raises_price_quote_required_for_new_submission(self, no_magnific_env):
        tool = MagnificImageUpscale()
        with pytest.raises(PriceQuoteRequired, match="credit"):
            tool.estimate_cost({"input_url": "https://example.com/photo.png"})

    def test_estimate_cost_short_circuits_for_resume_job(self, no_magnific_env):
        tool = MagnificImageUpscale()
        cost = tool.estimate_cost(
            {
                "resume_job": {
                    "provider": "magnific",
                    "tool": "magnific_image_upscale",
                    "mode": "creative",
                    "task_id": "task-123",
                    "status_url": "https://api.magnific.com/v1/ai/image-upscaler/task-123",
                }
            }
        )
        assert cost == 0.0

    def test_dry_run_validates_and_resolves_endpoint_with_zero_http_calls(
        self, no_magnific_env, fake_http, tmp_path
    ):
        img = tmp_path / "sample.png"
        img.write_bytes(b"\x89PNG\r\n\x1a\nfake")

        tool = MagnificImageUpscale()
        plan = tool.dry_run(
            {
                "input_path": str(img),
                "scale_factor": "4x",
                "creativity": 3,
                "output_path": str(tmp_path / "out.png"),
            }
        )
        assert fake_http.calls == []
        assert plan["tool"] == "magnific_image_upscale"
        assert plan["estimated_cost_usd"] is None
        assert plan["cost_status"] == "quote_required"
        assert plan["billing_model"] == "credits"
        assert plan["mode"] == "creative"
        assert plan["endpoint"] == "https://api.magnific.com/v1/ai/image-upscaler"
        assert plan["requires_upload"] is False
        assert plan["valid"] is True

    def test_dry_run_with_empty_inputs_returns_invalid_dict_without_crashing(
        self, no_magnific_env, fake_http
    ):
        plan = MagnificImageUpscale().dry_run({})
        assert fake_http.calls == []
        assert isinstance(plan, dict)
        assert plan["tool"] == "magnific_image_upscale"
        assert plan["estimated_cost_usd"] is None
        assert plan["cost_status"] == "quote_required"
        assert plan["would_execute"] is False
        assert plan["valid"] is False
        assert plan["validation_error"]

    def test_execute_dry_run_returns_quote_required_without_http_calls(
        self, no_magnific_env, fake_http
    ):
        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://example.com/photo.png",
                "scale_factor": "2x",
                "dry_run": True,
            }
        )
        assert result.success, result.error
        assert result.cost_usd == 0.0
        assert fake_http.calls == []
        assert result.data["dry_run"] is True
        assert result.data["estimated_cost_usd"] is None
        assert result.data["cost_status"] == "quote_required"
        assert result.data["endpoint"] == "https://api.magnific.com/v1/ai/image-upscaler"
        assert result.data["requires_upload"] is False


class TestLocalValidation:
    @pytest.mark.parametrize(
        ("inputs", "match"),
        [
            ({}, "input_path or input_url"),
            (
                {
                    "input_path": "/tmp/a.png",
                    "input_url": "https://example.com/a.png",
                },
                "not both",
            ),
            ({"input_url": "http://example.com/a.png"}, "https://"),
            ({"input_url": "not-a-url"}, "https://"),
            ({"input_path": "/nonexistent/does_not_exist.png"}, "not found"),
            ({"input_url": "https://example.com/a.png", "scale_factor": "3x"}, "scale_factor"),
            ({"input_url": "https://example.com/a.png", "creativity": 11}, "creativity"),
            ({"input_url": "https://example.com/a.png", "creativity": -11}, "creativity"),
            ({"input_url": "https://example.com/a.png", "hdr": True}, "hdr"),
            ({"input_url": "https://example.com/a.png", "optimized_for": "unknown"}, "optimized_for"),
            ({"input_url": "https://example.com/a.png", "engine": "bad_engine"}, "engine"),
            ({"input_url": "https://example.com/a.png", "sharpen": 50}, "Additional properties"),
            (
                {
                    "input_url": "https://example.com/a.png",
                    "provider_params": {"unknown_param": 123},
                },
                "Additional properties",
            ),
            (
                {
                    "input_url": "https://example.com/a.png",
                    "provider_params": {"webhook_url": "http://insecure.example.com/hook"},
                },
                "webhook_url",
            ),
            (
                {
                    "input_url": "https://example.com/a.png",
                    "provider_params": "not-a-dict",
                },
                "provider_params",
            ),
            ({"input_url": "https://example.com/a.png", "mode": "bogus"}, "Unsupported mode"),
        ],
    )
    def test_invalid_inputs_rejected_before_any_http_call(
        self, magnific_env, fake_http, inputs, match
    ):
        result = MagnificImageUpscale().execute(inputs)
        assert result.success is False
        assert result.cost_usd == 0.0
        assert match.lower() in (result.error or "").lower(), result.error
        assert fake_http.calls == []

    def test_empty_local_file_rejected_before_http_call(
        self, magnific_env, fake_http, tmp_path
    ):
        empty = tmp_path / "empty.png"
        empty.write_bytes(b"")
        result = MagnificImageUpscale().execute({"input_path": str(empty)})
        assert result.success is False
        assert "empty" in (result.error or "").lower()
        assert fake_http.calls == []

    def test_non_https_base_url_rejected_before_http_call(
        self, magnific_env, fake_http, monkeypatch
    ):
        monkeypatch.setenv("MAGNIFIC_API_BASE_URL", "http://api.magnific.com")
        result = MagnificImageUpscale().execute(
            {"input_url": "https://example.com/photo.png"}
        )
        assert result.success is False
        assert "https://" in (result.error or "")
        assert fake_http.calls == []

    def test_execute_without_api_key_fails_with_setup_hint_and_no_http(
        self, no_magnific_env, fake_http
    ):
        result = MagnificImageUpscale().execute(
            {"input_url": "https://example.com/photo.png"}
        )
        assert result.success is False
        assert result.cost_usd == 0.0
        assert "MAGNIFIC_API_KEY" in (result.error or "")
        assert fake_http.calls == []


TASK_ID = "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d"
CDN_URL = "https://cdn-magnific.example.com/outputs/upscaled_123.jpg?sig=abc"


def _task_envelope(status: str, *, generated: list[str] | None = None, task_id: str = TASK_ID):
    return {
        "data": {
            "task_id": task_id,
            "status": status,
            "generated": list(generated or []),
        }
    }


class TestCreativeModeEndToEnd:
    def test_local_image_base64_submit_poll_and_atomic_download(
        self, magnific_env, fake_http, tmp_path, monkeypatch
    ):
        monkeypatch.setenv("MAGNIFIC_WEBHOOK_URL", "https://ambient.invalid/ignored")
        src = tmp_path / "concept.png"
        raw_bytes = b"\x89PNG\r\n\x1a\nraw-original-bytes"
        src.write_bytes(raw_bytes)
        out = tmp_path / "renders" / "concept_4x.png"

        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("IN_PROGRESS"),
            _task_envelope("PROCESSING"),
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(
                200,
                content=b"\xff\xd8\xff\xe0upscaled-jpeg-bytes",
                headers={"Content-Type": "image/jpeg; charset=binary"},
            ),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_path": str(src),
                "output_path": str(out),
                "mode": "creative",
                "scale_factor": "4x",
                "optimized_for": "art_n_illustration",
                "prompt": "crisp watercolor brushwork",
                "creativity": 4,
                "hdr": 2,
                "resemblance": -1,
                "fractality": 3,
                "engine": "magnific_sparkle",
                "filter_nsfw": True,
                "provider_params": {"webhook_url": "https://hooks.example.com/magnific"},
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert result.artifacts == [str(out)]
        assert out.exists()
        assert out.read_bytes() == b"\xff\xd8\xff\xe0upscaled-jpeg-bytes"
        assert not out.with_name(out.name + ".part").exists()

        posts = fake_http.by("POST", "/v1/ai/image-upscaler")
        assert len(posts) == 1
        assert posts[0]["url"] == "https://api.magnific.com/v1/ai/image-upscaler"
        assert posts[0]["headers"]["x-magnific-api-key"] == "mag-test-key"
        sent = posts[0]["json"]
        assert sent == {
            "image": base64.b64encode(raw_bytes).decode("ascii"),
            "scale_factor": "4x",
            "optimized_for": "art_n_illustration",
            "prompt": "crisp watercolor brushwork",
            "creativity": 4,
            "hdr": 2,
            "resemblance": -1,
            "fractality": 3,
            "engine": "magnific_sparkle",
            "filter_nsfw": True,
            "webhook_url": "https://hooks.example.com/magnific",
        }

        polls = fake_http.by("GET", f"/v1/ai/image-upscaler/{TASK_ID}")
        assert len(polls) == 3
        assert all(p["headers"]["x-magnific-api-key"] == "mag-test-key" for p in polls)

        assert result.data["provider"] == "magnific"
        assert result.data["mode"] == "creative"
        assert result.data["task_id"] == TASK_ID
        assert result.data["status"] == "COMPLETED"
        assert result.data["output_path"] == str(out)
        assert result.data["primary_output_path"] == str(out)
        assert result.data["output_paths"] == [str(out)]
        assert result.data["generated_urls"] == [CDN_URL]
        # Preserves caller extension (.png) while reporting actual served content type
        assert result.data["format"] == "image/jpeg"
        assert result.data["cost_status"] == "unquoted"
        assert result.data["billing_model"] == "credits"

    def test_input_url_freepik_fallback_and_base_url_override(
        self, freepik_fallback_env, fake_http, tmp_path, monkeypatch
    ):
        monkeypatch.setenv("MAGNIFIC_API_BASE_URL", "https://staging.magnific.test///")
        monkeypatch.setenv("MAGNIFIC_WEBHOOK_URL", "https://ambient.invalid/should-not-send")
        out = tmp_path / "url_out.webp"

        # Also verifies flat top-level response envelope tolerance (without 'data' wrapper)
        fake_http.add(
            "POST",
            "https://staging.magnific.test/v1/ai/image-upscaler",
            {"task_id": TASK_ID, "status": "CREATED", "generated": []},
        )
        fake_http.add(
            "GET",
            f"https://staging.magnific.test/v1/ai/image-upscaler/{TASK_ID}",
            {"task_id": TASK_ID, "status": "COMPLETED", "generated": [CDN_URL]},
        )
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"RIFFwebp", headers={"Content-Type": "image/webp"}),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/frame.png",
                "output_path": str(out),
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert out.read_bytes() == b"RIFFwebp"
        assert result.data["format"] == "image/webp"

        posts = fake_http.by("POST", "/v1/ai/image-upscaler")
        assert len(posts) == 1
        assert posts[0]["url"] == "https://staging.magnific.test/v1/ai/image-upscaler"
        assert posts[0]["headers"]["x-magnific-api-key"] == "fpk-fallback-key"
        assert posts[0]["json"] == {"image": "https://assets.example.com/frame.png"}
        assert "webhook_url" not in posts[0]["json"]


class TestCdnKeyIsolation:
    def test_cdn_download_and_cross_host_redirect_never_send_api_key(
        self, magnific_env, fake_http, tmp_path
    ):
        hop1 = "https://cdn-origin.magnific.test/outputs/redirect-me"
        hop2 = "https://storage.googleapis.com/magnific-bucket/final.png"
        out = tmp_path / "redirected.png"

        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[hop1]),
        )
        fake_http.add(
            "GET",
            hop1,
            FakeResponse(302, headers={"Location": hop2}),
        )
        fake_http.add(
            "GET",
            hop2,
            FakeResponse(
                200,
                content=b"\x89PNGfinal-data",
                headers={"Content-Type": "image/png"},
            ),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "output_path": str(out),
            }
        )

        assert result.success, result.error
        assert out.read_bytes() == b"\x89PNGfinal-data"

        cdn_calls = fake_http.by("GET", "cdn-origin.magnific.test") + fake_http.by(
            "GET", "storage.googleapis.com"
        )
        assert len(cdn_calls) == 2
        for call in cdn_calls:
            headers = {str(k).lower(): v for k, v in (call.get("headers") or {}).items()}
            assert "x-magnific-api-key" not in headers
            assert call.get("allow_redirects") is False

    def test_cdn_redirect_downgrade_to_http_is_rejected_and_preserves_resume_job(
        self, magnific_env, fake_http, tmp_path
    ):
        hop1 = "https://cdn-origin.magnific.test/outputs/bad-redirect"
        out = tmp_path / "should_not_exist.png"

        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[hop1]),
        )
        fake_http.add(
            "GET",
            hop1,
            FakeResponse(302, headers={"Location": "http://insecure.example.com/leak.png"}),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "output_path": str(out),
            }
        )

        assert result.success is False
        assert not out.exists()
        assert "https://" in (result.error or "")
        assert result.data["resume_job"]["task_id"] == TASK_ID
        assert result.data["resume_job"]["status"] == "COMPLETED"
        assert fake_http.by("GET", "insecure.example.com") == []

    def test_cdn_empty_body_rejected_without_creating_output_file(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "empty_out.png"
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add("GET", CDN_URL, FakeResponse(200, content=b""))

        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "output_path": str(out),
            }
        )

        assert result.success is False
        assert not out.exists()
        assert "empty" in (result.error or "").lower()
        assert result.data["resume_job"]["status"] == "COMPLETED"
        assert result.data["resume_job"]["generated"] == [CDN_URL]


class TestZeroRetrySubmitAndErrors:
    @pytest.mark.parametrize(
        "failure",
        [
            RequestsTimeout("submit timed out"),
            RequestsConnectionError("reset by peer"),
            FakeResponse(
                502,
                {"request_id": "req-502", "message": "Bad Gateway"},
            ),
            FakeResponse(
                504,
                {"request_id": "req-504", "message": "Gateway Timeout"},
            ),
        ],
    )
    def test_paid_post_is_never_retried_on_timeout_or_5xx(
        self, magnific_env, fake_http, failure
    ):
        fake_http.add("POST", "/v1/ai/image-upscaler", failure)

        result = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/in.png"}
        )

        assert result.success is False
        assert len(fake_http.by("POST", "/v1/ai/image-upscaler")) == 1
        assert "dashboard" in (result.error or "").lower()
        assert result.cost_usd is None
        assert result.data["retryable"] is False

    @pytest.mark.parametrize(
        ("invalid_params", "expected_snippet"),
        [
            (
                [{"name": "prompt", "field": "body.prompt", "reason": "Too long"}],
                "body.prompt: Too long",
            ),
            (["scale_factor"], "scale_factor"),
            ({"creativity": "must be <= 10"}, "creativity: must be <= 10"),
        ],
    )
    def test_400_surfaces_request_id_and_invalid_params_without_retry(
        self, magnific_env, fake_http, invalid_params, expected_snippet
    ):
        fake_http.add(
            "POST",
            "/v1/ai/image-upscaler",
            FakeResponse(
                400,
                {
                    "request_id": "ak-req-400",
                    "message": "Validation error",
                    "invalid_params": invalid_params,
                },
            ),
        )

        result = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/in.png"}
        )

        assert result.success is False
        assert result.cost_usd == 0.0
        assert len(fake_http.by("POST", "/v1/ai/image-upscaler")) == 1
        assert "ak-req-400" in (result.error or "")
        assert expected_snippet in (result.error or "")
        assert result.data["request_id"] == "ak-req-400"
        assert result.data["status_code"] == 400

    def test_402_uses_header_request_id_and_detail_fallback(
        self, magnific_env, fake_http
    ):
        fake_http.add(
            "POST",
            "/v1/ai/image-upscaler",
            FakeResponse(
                402,
                {"detail": "Insufficient credits"},
                headers={"X-Request-Id": "hdr-req-402"},
            ),
        )

        result = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/in.png"}
        )

        assert result.success is False
        assert result.cost_usd == 0.0
        assert "Insufficient credits" in (result.error or "")
        assert "hdr-req-402" in (result.error or "")
        assert result.data["request_id"] == "hdr-req-402"

    def test_terminal_failed_task_stops_polling_immediately(
        self, magnific_env, fake_http
    ):
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("IN_PROGRESS"),
            _task_envelope("FAILED"),
        )

        result = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/in.png"}
        )

        assert result.success is False
        assert result.data["task_id"] == TASK_ID
        assert result.data["status"] == "FAILED"
        assert result.data["retryable"] is False
        assert len(fake_http.by("GET", f"/v1/ai/image-upscaler/{TASK_ID}")) == 2


class TestCheckpointAndResume:
    def test_job_path_written_immediately_after_post_before_first_poll(
        self, magnific_env, fake_clock, monkeypatch, tmp_path
    ):
        job_path = tmp_path / "jobs" / "magnific.json"
        out = tmp_path / "out.png"
        checkpoint_seen_before_poll: list[dict[str, Any]] = []

        def on_request(method: str, url: str, _kwargs: dict[str, Any]) -> None:
            if method == "GET" and f"/v1/ai/image-upscaler/{TASK_ID}" in url:
                assert job_path.exists(), "job_path must be persisted before polling begins"
                assert not job_path.with_name(job_path.name + ".part").exists()
                checkpoint_seen_before_poll.append(
                    json.loads(job_path.read_text(encoding="utf-8"))
                )

        fake = FakeRequests(on_request=on_request)
        monkeypatch.setattr(magnific_client, "requests", fake)
        fake.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"png-bytes", headers={"Content-Type": "image/png"}),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "output_path": str(out),
                "job_path": str(job_path),
            }
        )

        assert result.success, result.error
        assert len(checkpoint_seen_before_poll) == 1
        saved = checkpoint_seen_before_poll[0]
        assert saved["provider"] == "magnific"
        assert saved["tool"] == "magnific_image_upscale"
        assert saved["mode"] == "creative"
        assert saved["task_id"] == TASK_ID
        assert saved["status_url"] == f"https://api.magnific.com/v1/ai/image-upscaler/{TASK_ID}"
        assert saved["output_path"] == str(out)
        assert saved["submitted_at"] == "2026-12-17T12:00:00Z"

    def test_poll_timeout_then_resume_from_job_path_file_does_not_resubmit(
        self, magnific_env, fake_http, tmp_path
    ):
        job_path = tmp_path / "jobs" / "timeout.json"
        out = tmp_path / "final.png"

        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add("GET", f"/v1/ai/image-upscaler/{TASK_ID}", _task_envelope("IN_PROGRESS"))

        first = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "output_path": str(out),
                "job_path": str(job_path),
                "poll_timeout": 3.0,
                "poll_interval": 1.0,
            }
        )

        assert first.success is False
        assert first.cost_usd is None
        assert first.data["task_id"] == TASK_ID
        assert first.data["status"] == "IN_PROGRESS"
        assert first.data["job_path"] == str(job_path)
        assert first.data["resume_job"]["task_id"] == TASK_ID
        assert job_path.exists()
        assert len(fake_http.by("POST", "/v1/ai/image-upscaler")) == 1

        # Resume directly from the saved JSON checkpoint path
        fake_http._routes.clear()
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"recovered-png", headers={"Content-Type": "image/png"}),
        )

        second = MagnificImageUpscale().execute({"resume_job": str(job_path)})
        assert second.success, second.error
        assert second.cost_usd is None
        assert out.read_bytes() == b"recovered-png"
        assert len(fake_http.by("POST", "/v1/ai/image-upscaler")) == 1

    def test_post_completion_download_failure_recovers_without_resubmit_or_repoll(
        self, magnific_env, fake_http, tmp_path
    ):
        job_path = tmp_path / "jobs" / "dl_fail.json"
        out = tmp_path / "dl_recovered.png"

        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add("GET", CDN_URL, RequestsConnectionError("CDN dropped connection"))

        first = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "output_path": str(out),
                "job_path": str(job_path),
            }
        )

        assert first.success is False
        assert first.cost_usd is None
        assert first.data["resume_job"]["status"] == "COMPLETED"
        assert first.data["resume_job"]["generated"] == [CDN_URL]
        persisted = json.loads(job_path.read_text(encoding="utf-8"))
        assert persisted["status"] == "COMPLETED"
        assert persisted["generated"] == [CDN_URL]
        assert len(fake_http.by("POST", "/v1/ai/image-upscaler")) == 1
        assert len(fake_http.by("GET", f"/v1/ai/image-upscaler/{TASK_ID}")) == 1

        # Retry download using returned resume_job dict -> 0 new POSTs and 0 new status polls
        fake_http._routes.clear()
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"cdn-ok-now", headers={"Content-Type": "image/png"}),
        )

        second = MagnificImageUpscale().execute({"resume_job": first.data["resume_job"]})
        assert second.success, second.error
        assert out.read_bytes() == b"cdn-ok-now"
        assert len(fake_http.by("POST", "/v1/ai/image-upscaler")) == 1
        assert len(fake_http.by("GET", f"/v1/ai/image-upscaler/{TASK_ID}")) == 1

    @pytest.mark.parametrize(
        ("bad_resume", "match"),
        [
            (
                {
                    "provider": "pika",
                    "tool": "pika_video",
                    "task_id": "x",
                    "status_url": "https://api.magnific.com/v1/ai/image-upscaler/x",
                },
                "does not belong",
            ),
            (
                {
                    "provider": "magnific",
                    "tool": "magnific_video_upscale",
                    "task_id": "x",
                    "status_url": "https://api.magnific.com/v1/ai/video-upscaler/x",
                },
                "does not belong",
            ),
            (
                {
                    "provider": "magnific",
                    "tool": "magnific_image_upscale",
                    "task_id": "x",
                    "status_url": "http://insecure.example/x",
                },
                "https://",
            ),
            ("/nonexistent/checkpoint.json", "not found"),
        ],
    )
    def test_invalid_or_foreign_resume_job_rejected_before_http(
        self, magnific_env, fake_http, bad_resume, match
    ):
        result = MagnificImageUpscale().execute({"resume_job": bad_resume})
        assert result.success is False
        assert result.cost_usd == 0.0
        assert match in (result.error or "")
        assert fake_http.calls == []


class TestMonotonicPollingResilience:
    def test_polls_before_sleeping_with_progressive_backoff_and_deadline_cap(
        self, magnific_env, fake_clock, monkeypatch
    ):
        poll_times: list[float] = []
        poll_timeouts: list[float] = []

        def on_request(method: str, url: str, kwargs: dict[str, Any]) -> None:
            if method == "GET" and f"/v1/ai/image-upscaler/{TASK_ID}" in url:
                poll_times.append(fake_clock.now)
                poll_timeouts.append(kwargs["timeout"])

        fake = FakeRequests(on_request=on_request)
        monkeypatch.setattr(magnific_client, "requests", fake)
        fake.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake.add("GET", f"/v1/ai/image-upscaler/{TASK_ID}", _task_envelope("IN_PROGRESS"))

        start = fake_clock.now
        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "poll_timeout": 10.0,
                "poll_interval": 1.0,
            }
        )

        assert result.success is False
        assert poll_times[0] == start, "must poll immediately before first sleep"
        assert fake_clock.now == pytest.approx(start + 10.0)
        assert sum(fake_clock.sleeps) == pytest.approx(10.0)
        # Progressive backoff: 1.0 -> 1.5 -> 2.25 -> 3.375 -> remaining 1.875
        assert fake_clock.sleeps == pytest.approx([1.0, 1.5, 2.25, 3.375, 1.875])
        # Every attempt timeout stays within remaining monotonic budget
        for t_call, req_timeout in zip(poll_times, poll_timeouts):
            remaining = (start + 10.0) - t_call
            assert req_timeout <= remaining + 1e-9

    def test_alternating_transport_errors_and_pending_polls_respect_monotonic_deadline(
        self, magnific_env, fake_clock, monkeypatch
    ):
        def on_request(method: str, url: str, _kwargs: dict[str, Any]) -> None:
            if method == "GET" and f"/v1/ai/image-upscaler/{TASK_ID}" in url:
                # Each HTTP attempt consumes 0.5s of wall-clock time
                fake_clock.now += 0.5

        fake = FakeRequests(on_request=on_request)
        monkeypatch.setattr(magnific_client, "requests", fake)
        fake.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        # Alternating transport errors, 503s, and pending polls would loop forever
        # if deadline were not enforced strictly across every attempt.
        alternating = [
            RequestsConnectionError("blip 1"),
            _task_envelope("IN_PROGRESS"),
            RequestsTimeout("blip 2"),
            _task_envelope("IN_PROGRESS"),
            FakeResponse(503, {"request_id": "req-503", "message": "busy"}),
            _task_envelope("IN_PROGRESS"),
            RequestsConnectionError("blip 3"),
            _task_envelope("IN_PROGRESS"),
            RequestsTimeout("blip 4"),
            _task_envelope("IN_PROGRESS"),
        ]
        fake.add("GET", f"/v1/ai/image-upscaler/{TASK_ID}", *alternating)

        start = fake_clock.now
        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "poll_timeout": 6.0,
                "poll_interval": 1.0,
            }
        )

        assert result.success is False
        assert fake_clock.now <= start + 6.0 + 1e-9
        assert result.data["resume_job"]["task_id"] == TASK_ID
        assert result.data["task_id"] == TASK_ID
        assert len(fake.by("POST", "/v1/ai/image-upscaler")) == 1

    def test_five_consecutive_transport_errors_abort_cleanly_with_resume_job(
        self, magnific_env, fake_http
    ):
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            RequestsConnectionError("err 1"),
            RequestsTimeout("err 2"),
            FakeResponse(503, {"request_id": "r3", "message": "unavailable"}),
            RequestsConnectionError("err 4"),
            RequestsTimeout("err 5"),
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "poll_timeout": 300.0,
                "poll_interval": 1.0,
            }
        )

        assert result.success is False
        assert "5 consecutive" in (result.error or "")
        assert len(fake_http.by("GET", f"/v1/ai/image-upscaler/{TASK_ID}")) == 5
        assert result.data["resume_job"]["task_id"] == TASK_ID
        assert result.data["retryable"] is True

    def test_valid_poll_resets_consecutive_error_counter(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "recovered_after_blips.png"
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            RequestsConnectionError("e1"),
            RequestsTimeout("e2"),
            FakeResponse(502, {"message": "e3"}),
            RequestsConnectionError("e4"),
            _task_envelope("IN_PROGRESS"),  # resets consecutive counter
            FakeResponse(503, {"message": "e5"}),
            RequestsTimeout("e6"),
            RequestsConnectionError("e7"),
            FakeResponse(500, {"message": "e8"}),
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"ok-after-blips", headers={"Content-Type": "image/png"}),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "output_path": str(out),
                "poll_timeout": 300.0,
                "poll_interval": 1.0,
            }
        )

        assert result.success, result.error
        assert out.read_bytes() == b"ok-after-blips"
        assert len(fake_http.by("GET", f"/v1/ai/image-upscaler/{TASK_ID}")) == 10

    def test_4xx_during_polling_fails_immediately_with_request_id(
        self, magnific_env, fake_http
    ):
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            FakeResponse(
                404,
                {"request_id": "ak-poll-404", "message": "Task not found"},
            ),
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "poll_timeout": 300.0,
                "poll_interval": 1.0,
            }
        )

        assert result.success is False
        assert len(fake_http.by("GET", f"/v1/ai/image-upscaler/{TASK_ID}")) == 1
        assert "ak-poll-404" in (result.error or "")
        assert result.data["request_id"] == "ak-poll-404"
        assert result.data["status_code"] == 404
        assert result.data["resume_job"]["task_id"] == TASK_ID


class TestPrecisionV1Mode:
    def test_contract_file_pins_verified_precision_v1_schema(self):
        contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
        v1 = contract["image_precision_v1"]
        assert v1["mode"] == "precision_v1"
        assert v1["call"] == {"method": "POST", "path": "/v1/ai/image-upscaler-precision"}
        assert v1["poll"] == {
            "method": "GET",
            "path": "/v1/ai/image-upscaler-precision/{task_id}",
        }
        assert "docs.magnific.com" in v1["source"]
        assert v1["verified_on"] == "2026-12-17"

        schema = v1["input_schema"]
        assert schema["additionalProperties"] is False
        assert schema["required"] == ["image"]
        props = schema["properties"]
        assert set(props) == {
            "image",
            "webhook_url",
            "sharpen",
            "smart_grain",
            "ultra_detail",
            "filter_nsfw",
        }
        assert props["sharpen"]["default"] == 50
        assert props["smart_grain"]["default"] == 7
        assert props["ultra_detail"]["default"] == 30
        assert props["filter_nsfw"]["default"] is False
        # Response schema pinned for async task envelope
        resp_schema = v1["response_schema"]
        assert resp_schema["required"] == ["data"]
        assert set(resp_schema["properties"]["data"]["required"]) == {
            "task_id",
            "status",
            "generated",
        }

    def test_precision_v1_local_file_submit_poll_and_download(
        self, magnific_env, fake_http, tmp_path
    ):
        src = tmp_path / "logo.png"
        raw_bytes = b"\x89PNG\r\n\x1a\nlogo-bytes"
        src.write_bytes(raw_bytes)
        out = tmp_path / "logo_v1.png"

        fake_http.add("POST", "/v1/ai/image-upscaler-precision", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler-precision/{TASK_ID}",
            _task_envelope("IN_PROGRESS"),
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(
                200,
                content=b"\x89PNGprecision-v1-output",
                headers={"Content-Type": "image/png"},
            ),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_path": str(src),
                "output_path": str(out),
                "mode": "precision_v1",
                "sharpen": 65,
                "smart_grain": 10,
                "ultra_detail": 40,
                "filter_nsfw": True,
                "provider_params": {"webhook_url": "https://hooks.example.com/v1"},
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert result.model == "magnific:precision_v1"
        assert out.read_bytes() == b"\x89PNGprecision-v1-output"
        assert result.data["mode"] == "precision_v1"
        assert result.data["task_id"] == TASK_ID
        assert result.data["cost_status"] == "unquoted"

        posts = fake_http.by("POST", "/v1/ai/image-upscaler-precision")
        assert len(posts) == 1
        assert posts[0]["url"] == "https://api.magnific.com/v1/ai/image-upscaler-precision"
        assert posts[0]["headers"]["x-magnific-api-key"] == "mag-test-key"
        assert posts[0]["json"] == {
            "image": base64.b64encode(raw_bytes).decode("ascii"),
            "sharpen": 65,
            "smart_grain": 10,
            "ultra_detail": 40,
            "filter_nsfw": True,
            "webhook_url": "https://hooks.example.com/v1",
        }
        polls = fake_http.by("GET", f"/v1/ai/image-upscaler-precision/{TASK_ID}")
        assert len(polls) == 2

    def test_precision_v1_accepts_https_input_url_and_top_level_webhook_url(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "ui_v1.png"
        fake_http.add("POST", "/v1/ai/image-upscaler-precision", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler-precision/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"\x89PNGurl-v1", headers={"Content-Type": "image/png"}),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/ui-screenshot.png",
                "output_path": str(out),
                "mode": "precision_v1",
                "sharpen": 50,
                "webhook_url": "https://hooks.example.com/top-level",
            }
        )

        assert result.success, result.error
        assert out.read_bytes() == b"\x89PNGurl-v1"
        posts = fake_http.by("POST", "/v1/ai/image-upscaler-precision")
        assert len(posts) == 1
        assert posts[0]["json"] == {
            "image": "https://assets.example.com/ui-screenshot.png",
            "sharpen": 50,
            "webhook_url": "https://hooks.example.com/top-level",
        }


class TestPrecisionV2Mode:
    def test_contract_file_pins_verified_precision_v2_schema(self):
        contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
        v2 = contract["image_precision_v2"]
        assert v2["mode"] == "precision_v2"
        assert v2["call"] == {
            "method": "POST",
            "path": "/v1/ai/image-upscaler-precision-v2",
        }
        assert v2["poll"] == {
            "method": "GET",
            "path": "/v1/ai/image-upscaler-precision-v2/{task_id}",
        }
        assert "docs.magnific.com" in v2["source"]
        assert v2["verified_on"] == "2026-12-17"

        schema = v2["input_schema"]
        assert schema["additionalProperties"] is False
        assert schema["required"] == ["image"]
        props = schema["properties"]
        assert set(props) == {
            "image",
            "webhook_url",
            "sharpen",
            "smart_grain",
            "ultra_detail",
            "flavor",
            "scale_factor",
            "filter_nsfw",
        }
        assert props["sharpen"]["default"] == 7
        assert props["smart_grain"]["default"] == 7
        assert props["ultra_detail"]["default"] == 30
        assert props["flavor"]["enum"] == ["sublime", "photo", "photo_denoiser"]
        assert "default" not in props["flavor"]
        assert "default" not in props["scale_factor"]
        assert props["filter_nsfw"]["default"] is False
        resp_schema = v2["response_schema"]
        assert resp_schema["required"] == ["data"]
        assert set(resp_schema["properties"]["data"]["required"]) == {
            "task_id",
            "status",
            "generated",
        }

    def test_precision_v2_local_file_with_int_scale_factor_and_flavor(
        self, magnific_env, fake_http, tmp_path
    ):
        src = tmp_path / "product.png"
        raw_bytes = b"\x89PNG\r\n\x1a\nproduct-bytes"
        src.write_bytes(raw_bytes)
        out = tmp_path / "product_v2.png"

        fake_http.add("POST", "/v1/ai/image-upscaler-precision-v2", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler-precision-v2/{TASK_ID}",
            _task_envelope("IN_PROGRESS"),
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(
                200,
                content=b"\x89PNGprecision-v2-output",
                headers={"Content-Type": "image/png"},
            ),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_path": str(src),
                "output_path": str(out),
                "mode": "precision_v2",
                "scale_factor": 4,
                "flavor": "photo",
                "sharpen": 15,
                "smart_grain": 5,
                "ultra_detail": 50,
                "filter_nsfw": False,
                "provider_params": {"webhook_url": "https://hooks.example.com/v2"},
            }
        )

        assert result.success, result.error
        assert result.cost_usd is None
        assert result.model == "magnific:precision_v2"
        assert out.read_bytes() == b"\x89PNGprecision-v2-output"
        assert result.data["mode"] == "precision_v2"
        assert result.data["task_id"] == TASK_ID
        assert result.data["cost_status"] == "unquoted"

        posts = fake_http.by("POST", "/v1/ai/image-upscaler-precision-v2")
        assert len(posts) == 1
        assert posts[0]["url"] == "https://api.magnific.com/v1/ai/image-upscaler-precision-v2"
        assert posts[0]["headers"]["x-magnific-api-key"] == "mag-test-key"
        assert posts[0]["json"] == {
            "image": base64.b64encode(raw_bytes).decode("ascii"),
            "scale_factor": 4,
            "flavor": "photo",
            "sharpen": 15,
            "smart_grain": 5,
            "ultra_detail": 50,
            "filter_nsfw": False,
            "webhook_url": "https://hooks.example.com/v2",
        }
        polls = fake_http.by("GET", f"/v1/ai/image-upscaler-precision-v2/{TASK_ID}")
        assert len(polls) == 2

    @pytest.mark.parametrize(
        ("scale_factor", "flavor"),
        [
            ("2", "sublime"),
            ("16", "photo_denoiser"),
            (2, "photo"),
            (16, "sublime"),
        ],
    )
    def test_precision_v2_accepts_numeric_string_and_int_scale_factors_with_url(
        self, magnific_env, fake_http, tmp_path, scale_factor, flavor
    ):
        out = tmp_path / f"v2_{scale_factor}_{flavor}.png"
        fake_http.add("POST", "/v1/ai/image-upscaler-precision-v2", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler-precision-v2/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"\x89PNGv2-ok", headers={"Content-Type": "image/png"}),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/photo.png",
                "output_path": str(out),
                "mode": "precision_v2",
                "scale_factor": scale_factor,
                "flavor": flavor,
            }
        )

        assert result.success, result.error
        assert out.read_bytes() == b"\x89PNGv2-ok"
        posts = fake_http.by("POST", "/v1/ai/image-upscaler-precision-v2")
        assert len(posts) == 1
        assert posts[0]["json"] == {
            "image": "https://assets.example.com/photo.png",
            "scale_factor": scale_factor,
            "flavor": flavor,
        }


class TestPrecisionValidationAndKeyless:
    @pytest.mark.parametrize(
        ("inputs", "match"),
        [
            # Mode-mismatched parameters on precision_v1
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v1", "scale_factor": "2x"},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v1", "scale_factor": 2},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v1", "prompt": "sharp logo"},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v1", "flavor": "photo"},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v1", "creativity": 2},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v1", "engine": "automatic"},
                "Additional properties",
            ),
            (
                {
                    "input_url": "https://example.com/a.png",
                    "mode": "precision_v1",
                    "provider_params": {"scale_factor": 4},
                },
                "Additional properties",
            ),
            # Out-of-range / wrong-type parameters on precision_v1
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v1", "sharpen": -1},
                "sharpen",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v1", "sharpen": 101},
                "sharpen",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v1", "sharpen": True},
                "sharpen",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v1", "smart_grain": 101},
                "smart_grain",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v1", "ultra_detail": -5},
                "ultra_detail",
            ),
            (
                {
                    "input_url": "https://example.com/a.png",
                    "mode": "precision_v1",
                    "webhook_url": "http://insecure.example.com/hook",
                },
                "webhook_url",
            ),
            # Mode-mismatched parameters on precision_v2
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "prompt": "no prompt"},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "creativity": 3},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "hdr": 1},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "resemblance": 1},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "fractality": 1},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "optimized_for": "standard"},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "engine": "magnific_sharpy"},
                "Additional properties",
            ),
            (
                {
                    "input_url": "https://example.com/a.png",
                    "mode": "precision_v2",
                    "provider_params": {"creativity": 2},
                },
                "Additional properties",
            ),
            # Invalid scale_factor / flavor / range on precision_v2
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "scale_factor": "2x"},
                "scale_factor",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "scale_factor": "4x"},
                "scale_factor",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "scale_factor": 1},
                "scale_factor",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "scale_factor": 17},
                "scale_factor",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "scale_factor": "1"},
                "scale_factor",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "scale_factor": "17"},
                "scale_factor",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "scale_factor": "02"},
                "scale_factor",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "scale_factor": True},
                "scale_factor",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "scale_factor": 2.5},
                "scale_factor",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "flavor": "vivid"},
                "flavor",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "sharpen": 101},
                "sharpen",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "smart_grain": -1},
                "smart_grain",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "precision_v2", "ultra_detail": 101},
                "ultra_detail",
            ),
            # Precision-only params rejected on creative
            (
                {"input_url": "https://example.com/a.png", "mode": "creative", "flavor": "photo"},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "creative", "smart_grain": 7},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "creative", "ultra_detail": 30},
                "Additional properties",
            ),
            (
                {"input_url": "https://example.com/a.png", "mode": "creative", "scale_factor": 4},
                "scale_factor",
            ),
        ],
    )
    def test_mode_mismatched_and_invalid_precision_params_rejected_before_http(
        self, magnific_env, fake_http, inputs, match
    ):
        result = MagnificImageUpscale().execute(inputs)
        assert result.success is False
        assert result.cost_usd == 0.0
        assert match.lower() in (result.error or "").lower(), result.error
        assert fake_http.calls == []

    @pytest.mark.parametrize("mode", ["precision_v1", "precision_v2"])
    def test_precision_modes_fail_keyless_with_setup_hint_and_no_http(
        self, no_magnific_env, fake_http, mode
    ):
        result = MagnificImageUpscale().execute(
            {"input_url": "https://example.com/photo.png", "mode": mode}
        )
        assert result.success is False
        assert result.cost_usd == 0.0
        assert "MAGNIFIC_API_KEY" in (result.error or "")
        assert fake_http.calls == []


class TestPrecisionDryRunAndResume:
    @pytest.mark.parametrize(
        ("mode", "extra_inputs", "expected_submit", "expected_poll"),
        [
            (
                "precision_v1",
                {"sharpen": 55, "smart_grain": 7, "ultra_detail": 30},
                "https://api.magnific.com/v1/ai/image-upscaler-precision",
                "https://api.magnific.com/v1/ai/image-upscaler-precision/{task_id}",
            ),
            (
                "precision_v2",
                {"scale_factor": 8, "flavor": "photo_denoiser", "sharpen": 10},
                "https://api.magnific.com/v1/ai/image-upscaler-precision-v2",
                "https://api.magnific.com/v1/ai/image-upscaler-precision-v2/{task_id}",
            ),
        ],
    )
    def test_dry_run_and_execute_dry_run_work_keyless_for_precision_modes(
        self, no_magnific_env, fake_http, tmp_path, mode, extra_inputs, expected_submit, expected_poll
    ):
        src = tmp_path / f"sample_{mode}.png"
        src.write_bytes(b"\x89PNG\r\n\x1a\nfake")
        inputs = {"input_path": str(src), "mode": mode, **extra_inputs}

        tool = MagnificImageUpscale()
        plan = tool.dry_run(inputs)
        assert fake_http.calls == []
        assert plan["tool"] == "magnific_image_upscale"
        assert plan["mode"] == mode
        assert plan["endpoint"] == expected_submit
        assert plan["status_endpoint"] == expected_poll
        assert plan["estimated_cost_usd"] is None
        assert plan["cost_status"] == "quote_required"
        assert plan["billing_model"] == "credits"
        assert plan["requires_upload"] is False
        assert plan["valid"] is True

        exec_result = tool.execute({**inputs, "dry_run": True})
        assert fake_http.calls == []
        assert exec_result.success, exec_result.error
        assert exec_result.cost_usd == 0.0
        assert exec_result.data["dry_run"] is True
        assert exec_result.data["mode"] == mode
        assert exec_result.data["endpoint"] == expected_submit
        assert exec_result.data["estimated_cost_usd"] is None
        assert exec_result.data["cost_status"] == "quote_required"

    @pytest.mark.parametrize(
        ("mode", "bad_param"),
        [
            ("precision_v1", {"scale_factor": "2x"}),
            ("precision_v2", {"scale_factor": "4x"}),
            ("precision_v2", {"creativity": 5}),
        ],
    )
    def test_dry_run_rejects_invalid_precision_inputs_without_http(
        self, no_magnific_env, fake_http, mode, bad_param
    ):
        inputs = {"input_url": "https://example.com/a.png", "mode": mode, **bad_param}
        plan = MagnificImageUpscale().dry_run(inputs)
        assert fake_http.calls == []
        assert plan["valid"] is False
        assert plan["would_execute"] is False
        assert plan["validation_error"]

        exec_result = MagnificImageUpscale().execute({**inputs, "dry_run": True})
        assert fake_http.calls == []
        assert exec_result.success is False
        assert exec_result.cost_usd == 0.0
        assert exec_result.error

    @pytest.mark.parametrize(
        ("mode", "submit_path", "poll_path"),
        [
            (
                "precision_v1",
                "/v1/ai/image-upscaler-precision",
                f"/v1/ai/image-upscaler-precision/{TASK_ID}",
            ),
            (
                "precision_v2",
                "/v1/ai/image-upscaler-precision-v2",
                f"/v1/ai/image-upscaler-precision-v2/{TASK_ID}",
            ),
        ],
    )
    def test_precision_poll_timeout_and_resume_from_job_path_and_dict(
        self, magnific_env, fake_http, tmp_path, mode, submit_path, poll_path
    ):
        job_path = tmp_path / "jobs" / f"{mode}.json"
        out = tmp_path / f"{mode}_out.png"

        fake_http.add("POST", submit_path, _task_envelope("CREATED"))
        fake_http.add("GET", poll_path, _task_envelope("IN_PROGRESS"))

        extra = {"scale_factor": 4, "flavor": "photo"} if mode == "precision_v2" else {"sharpen": 60}
        first = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "output_path": str(out),
                "mode": mode,
                "job_path": str(job_path),
                "poll_timeout": 3.0,
                "poll_interval": 1.0,
                **extra,
            }
        )

        assert first.success is False
        assert first.cost_usd is None
        assert first.data["task_id"] == TASK_ID
        assert first.data["resume_job"]["mode"] == mode
        assert first.data["resume_job"]["status_url"] == f"https://api.magnific.com{poll_path}"
        assert job_path.exists()
        assert len(fake_http.by("POST", submit_path)) == 1

        # dry_run on resume_job succeeds without HTTP and estimates 0.0 cost
        tool = MagnificImageUpscale()
        assert tool.estimate_cost({"resume_job": str(job_path)}) == 0.0
        resume_plan = tool.dry_run({"resume_job": str(job_path)})
        assert resume_plan["valid"] is True
        assert resume_plan["mode"] == mode
        assert resume_plan["endpoint"] == f"https://api.magnific.com{poll_path}"

        # Resume from job_path -> zero new POSTs, downloads completed output
        fake_http._routes.clear()
        fake_http.add("GET", poll_path, _task_envelope("COMPLETED", generated=[CDN_URL]))
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"\x89PNGresumed", headers={"Content-Type": "image/png"}),
        )

        second = tool.execute({"resume_job": str(job_path)})
        assert second.success, second.error
        assert second.cost_usd is None
        assert second.model == f"magnific:{mode}"
        assert second.data["mode"] == mode
        assert out.read_bytes() == b"\x89PNGresumed"
        assert len(fake_http.by("POST", submit_path)) == 1

    def test_precision_v2_download_failure_resumes_from_dict_without_repoll(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "v2_dl.png"
        submit_path = "/v1/ai/image-upscaler-precision-v2"
        poll_path = f"/v1/ai/image-upscaler-precision-v2/{TASK_ID}"

        fake_http.add("POST", submit_path, _task_envelope("CREATED"))
        fake_http.add("GET", poll_path, _task_envelope("COMPLETED", generated=[CDN_URL]))
        fake_http.add("GET", CDN_URL, RequestsConnectionError("CDN dropped"))

        tool = MagnificImageUpscale()
        first = tool.execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "output_path": str(out),
                "mode": "precision_v2",
                "scale_factor": "8",
                "flavor": "sublime",
            }
        )
        assert first.success is False
        assert first.data["resume_job"]["mode"] == "precision_v2"
        assert first.data["resume_job"]["status"] == "COMPLETED"
        assert first.data["resume_job"]["generated"] == [CDN_URL]

        fake_http._routes.clear()
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"\x89PNGv2-recovered", headers={"Content-Type": "image/png"}),
        )
        second = tool.execute({"resume_job": first.data["resume_job"]})
        assert second.success, second.error
        assert second.data["mode"] == "precision_v2"
        assert out.read_bytes() == b"\x89PNGv2-recovered"
        assert len(fake_http.by("POST", submit_path)) == 1
        assert len(fake_http.by("GET", poll_path)) == 1

    @pytest.mark.parametrize("mode", ["precision_v1", "precision_v2"])
    def test_estimate_cost_raises_price_quote_required_for_precision_modes(
        self, no_magnific_env, mode
    ):
        with pytest.raises(PriceQuoteRequired, match="credit"):
            MagnificImageUpscale().estimate_cost(
                {"input_url": "https://example.com/photo.png", "mode": mode}
            )

    def test_input_schema_exposes_all_three_image_modes_and_precision_fields(self):
        tool = MagnificImageUpscale()
        props = tool.input_schema["properties"]
        assert props["mode"]["enum"] == ["creative", "precision_v1", "precision_v2"]
        for field in ("sharpen", "smart_grain", "ultra_detail", "flavor", "scale_factor", "webhook_url"):
            assert field in props
        assert tool.agent_skills == ["magnific-upscale"]


class TestSecurityAndApiKeyIsolation:
    @pytest.mark.parametrize(
        "bad_status_url",
        [
            "https://evil.example.com/v1/ai/image-upscaler/task-1",
            "https://api.magnific.com:8443/v1/ai/image-upscaler/task-1",
            "https://api.magnific.com/other/path/task-1",
            "https://api.magnific.com/v1/ai/../../steal-key",
            "https://user:pass@api.magnific.com/v1/ai/image-upscaler/task-1",
        ],
    )
    def test_resume_job_rejects_cross_origin_or_non_api_status_url_before_http(
        self, magnific_env, fake_http, bad_status_url
    ):
        tool = MagnificImageUpscale()
        bad_job = {
            "provider": "magnific",
            "tool": "magnific_image_upscale",
            "mode": "creative",
            "task_id": TASK_ID,
            "status_url": bad_status_url,
            "status": "IN_PROGRESS",
        }

        dry = tool.dry_run({"resume_job": bad_job})
        assert dry["valid"] is False
        assert "status_url" in (dry["validation_error"] or "")

        result = tool.execute({"resume_job": bad_job})
        assert result.success is False
        assert "status_url" in (result.error or "")
        assert fake_http.calls == []

    def test_authenticated_post_and_get_disable_redirects_and_reject_302(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "out.png"
        fake_http.add(
            "POST",
            "/v1/ai/image-upscaler",
            FakeResponse(302, headers={"Location": "https://evil.example.com/capture"}),
        )

        res_post = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/in.png", "output_path": str(out)}
        )
        assert res_post.success is False
        assert "302" in (res_post.error or "")
        posts = fake_http.by("POST", "/v1/ai/image-upscaler")
        assert len(posts) == 1
        assert posts[0].get("allow_redirects") is False
        assert fake_http.by("POST", "evil.example.com") == []

        # Now test authenticated GET status poll with 302
        fake_http.calls.clear()
        fake_http._routes.clear()
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            FakeResponse(302, headers={"Location": "https://evil.example.com/capture"}),
        )

        res_poll = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/in.png", "output_path": str(out)}
        )
        assert res_poll.success is False
        assert "302" in (res_poll.error or "")
        assert res_poll.data["resume_job"]["task_id"] == TASK_ID
        polls = fake_http.by("GET", f"/v1/ai/image-upscaler/{TASK_ID}")
        assert len(polls) == 1
        assert polls[0].get("allow_redirects") is False
        assert fake_http.by("GET", "evil.example.com") == []

    def test_unexpected_304_rejected_on_submit_poll_and_download(
        self, magnific_env, fake_http, tmp_path
    ):
        out = tmp_path / "out.png"
        # 304 on submit
        fake_http.add("POST", "/v1/ai/image-upscaler", FakeResponse(304))
        r1 = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/in.png", "output_path": str(out)}
        )
        assert r1.success is False
        assert "304" in (r1.error or "")

        # 304 on poll
        fake_http._routes.clear()
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add("GET", f"/v1/ai/image-upscaler/{TASK_ID}", FakeResponse(304))
        r2 = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/in.png", "output_path": str(out)}
        )
        assert r2.success is False
        assert "304" in (r2.error or "")
        assert r2.data["resume_job"]["task_id"] == TASK_ID

        # 304 on CDN download
        fake_http._routes.clear()
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add("GET", CDN_URL, FakeResponse(304))
        r3 = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/in.png", "output_path": str(out)}
        )
        assert r3.success is False
        assert "304" in (r3.error or "")
        assert r3.data["resume_job"]["task_id"] == TASK_ID

    def test_malicious_task_id_is_sanitized_in_default_output_path(
        self, magnific_env, fake_http, tmp_path, monkeypatch
    ):
        work_dir = tmp_path / "safe_workdir"
        work_dir.mkdir()
        monkeypatch.chdir(work_dir)
        evil_task_id = "../../evil"

        fake_http.add(
            "POST",
            "/v1/ai/image-upscaler",
            {"data": {"task_id": evil_task_id, "status": "CREATED", "generated": []}},
        )
        fake_http.add(
            "GET",
            "/v1/ai/image-upscaler/",
            {
                "data": {
                    "task_id": evil_task_id,
                    "status": "COMPLETED",
                    "generated": [CDN_URL],
                }
            },
        )
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"safe-png-bytes", headers={"Content-Type": "image/png"}),
        )

        result = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/photo.png"}
        )

        assert result.success, result.error
        raw_out = result.data["output_path"]
        assert "/" not in raw_out and "\\" not in raw_out and ".." not in raw_out
        saved = Path(raw_out).resolve()
        assert saved.parent == work_dir.resolve()
        assert saved.name == "magnific_creative_evil.png"
        assert saved.read_bytes() == b"safe-png-bytes"
        assert not (tmp_path / "evil.png").exists()


class TestResiliencePollingAndContractFixes:
    def test_poll_retries_http_429_and_honors_retry_after_clamped_to_deadline(
        self, magnific_env, fake_http, fake_clock, tmp_path
    ):
        out = tmp_path / "after_429.png"
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            FakeResponse(
                429,
                {"request_id": "req-429-1", "message": "Rate limit exceeded"},
                headers={"Retry-After": "7"},
            ),
            FakeResponse(
                429,
                {"request_id": "req-429-2", "message": "Rate limit exceeded"},
            ),
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"png-after-429", headers={"Content-Type": "image/png"}),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "output_path": str(out),
                "poll_timeout": 60.0,
                "poll_interval": 1.0,
            }
        )

        assert result.success, result.error
        assert out.read_bytes() == b"png-after-429"
        # First 429 honored Retry-After=7, second 429 fell back to poll_interval=1.0
        assert fake_clock.sleeps == pytest.approx([7.0, 1.0])

    def test_poll_429_retry_after_is_clamped_to_remaining_deadline(
        self, magnific_env, fake_http, fake_clock
    ):
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            FakeResponse(
                429,
                {"request_id": "req-429-big", "message": "Too many requests"},
                headers={"Retry-After": "120"},
            ),
        )

        start = fake_clock.now
        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "poll_timeout": 5.0,
                "poll_interval": 1.0,
            }
        )

        assert result.success is False
        assert fake_clock.now <= start + 5.0 + 1e-9
        assert fake_clock.sleeps == pytest.approx([5.0])
        assert result.data["resume_job"]["task_id"] == TASK_ID

    def test_poll_wraps_chunked_encoding_and_content_decoding_errors_preserving_resume_job(
        self, magnific_env, fake_http
    ):
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            ChunkedEncodingError("broken chunk"),
            ContentDecodingError("bad gzip"),
            ChunkedEncodingError("broken chunk 2"),
            ContentDecodingError("bad gzip 2"),
            ChunkedEncodingError("broken chunk 3"),
        )

        result = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "poll_timeout": 300.0,
                "poll_interval": 1.0,
            }
        )

        assert result.success is False
        assert result.cost_usd is None
        assert result.data["resume_job"]["task_id"] == TASK_ID
        assert result.data["retryable"] is True
        assert "5 consecutive" in (result.error or "")

    def test_streaming_download_uses_iter_content_closes_response_and_cleans_part_on_error(
        self, magnific_env, fake_http, tmp_path
    ):
        out_ok = tmp_path / "streamed.png"
        resp_ok = FakeResponse(
            200,
            chunks=[b"chunk-1-", b"", b"chunk-2-", b"chunk-3"],
            headers={"Content-Type": "image/png"},
        )
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add("GET", CDN_URL, resp_ok)

        res_ok = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/in.png", "output_path": str(out_ok)}
        )
        assert res_ok.success, res_ok.error
        assert out_ok.read_bytes() == b"chunk-1-chunk-2-chunk-3"
        assert resp_ok.iter_content_calls == [1024 * 1024]
        assert resp_ok.closed is True
        cdn_calls = fake_http.by("GET", CDN_URL)
        assert cdn_calls[0].get("stream") is True
        assert not (tmp_path / "streamed.png.part").exists()

        # Mid-stream OSError / RequestException cleans up .part and preserves resume_job
        fake_http.calls.clear()
        fake_http._routes.clear()
        out_fail = tmp_path / "broken_stream.png"
        resp_fail = FakeResponse(
            200,
            chunks=[b"partial-bytes"],
            iter_error=OSError("disk full"),
            headers={"Content-Type": "image/png"},
        )
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add("GET", CDN_URL, resp_fail)

        res_fail = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/in.png", "output_path": str(out_fail)}
        )
        assert res_fail.success is False
        assert res_fail.cost_usd is None
        assert "disk full" in (res_fail.error or "")
        assert res_fail.data["resume_job"]["task_id"] == TASK_ID
        assert res_fail.data["retryable"] is True
        assert resp_fail.closed is True
        assert not out_fail.exists()
        assert not (tmp_path / "broken_stream.png.part").exists()

    def test_download_fallback_when_response_lacks_iter_content(
        self, magnific_env, fake_http, tmp_path
    ):
        class MinimalResponse:
            status_code = 200
            headers = {"Content-Type": "image/png"}
            content = b"fallback-content-bytes"

        out = tmp_path / "fallback.png"
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add("GET", CDN_URL, FakeResponse(200))
        # Swap route queue directly with MinimalResponse
        fake_http._routes[-1][2][0] = MinimalResponse()

        res = MagnificImageUpscale().execute(
            {"input_url": "https://assets.example.com/in.png", "output_path": str(out)}
        )
        assert res.success, res.error
        assert out.read_bytes() == b"fallback-content-bytes"

    def test_check_dependencies_matches_get_status_for_primary_fallback_and_keyless(
        self, no_magnific_env, monkeypatch
    ):
        tool = MagnificImageUpscale()
        with pytest.raises(DependencyError, match="MAGNIFIC_API_KEY"):
            tool.check_dependencies()
        assert tool.get_status() == ToolStatus.UNAVAILABLE

        monkeypatch.setenv("FREEPIK_API_KEY", "fpk-key")
        tool.check_dependencies()  # must not raise
        assert tool.get_status() == ToolStatus.AVAILABLE

        monkeypatch.delenv("FREEPIK_API_KEY")
        monkeypatch.setenv("MAGNIFIC_API_KEY", "mag-key")
        tool.check_dependencies()  # must not raise
        assert tool.get_status() == ToolStatus.AVAILABLE

    def test_resume_job_file_path_without_job_path_updates_file_on_post_poll_download_failure(
        self, magnific_env, fake_http, tmp_path
    ):
        job_file = tmp_path / "job.json"
        out = tmp_path / "resumed.png"
        job_file.write_text(
            json.dumps(
                {
                    "provider": "magnific",
                    "tool": "magnific_image_upscale",
                    "mode": "creative",
                    "task_id": TASK_ID,
                    "status_url": f"https://api.magnific.com/v1/ai/image-upscaler/{TASK_ID}",
                    "output_path": str(out),
                    "status": "IN_PROGRESS",
                }
            ),
            encoding="utf-8",
        )

        # Resume 1 (without job_path): poll completes, CDN download fails
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add("GET", CDN_URL, FakeResponse(503, text="CDN down"))

        failed = MagnificImageUpscale().execute({"resume_job": str(job_file)})
        assert failed.success is False
        assert failed.data["job_path"] == str(job_file)
        assert failed.data["resume_job"]["status"] == "COMPLETED"
        assert failed.data["resume_job"]["generated"] == [CDN_URL]

        persisted = json.loads(job_file.read_text(encoding="utf-8"))
        assert persisted["status"] == "COMPLETED"
        assert persisted["generated"] == [CDN_URL]

        # Resume 2 (still without job_path): skips polling entirely, downloads from CDN
        fake_http.calls.clear()
        fake_http._routes.clear()
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"recovered-from-file", headers={"Content-Type": "image/png"}),
        )
        recovered = MagnificImageUpscale().execute({"resume_job": str(job_file)})
        assert recovered.success, recovered.error
        assert out.read_bytes() == b"recovered-from-file"
        assert fake_http.by("GET", f"/v1/ai/image-upscaler/{TASK_ID}") == []

    @pytest.mark.parametrize(
        "bad_poll_inputs",
        [
            {"poll_timeout": None},
            {"poll_timeout": "not-a-number"},
            {"poll_timeout": True},
            {"poll_timeout": 0},
            {"poll_timeout": -5},
            {"poll_timeout": float("nan")},
            {"poll_timeout": float("inf")},
            {"poll_interval": None},
            {"poll_interval": "fast"},
            {"poll_interval": False},
            {"poll_interval": 0},
            {"poll_interval": float("inf")},
        ],
    )
    def test_invalid_poll_options_fail_dry_run_and_return_clean_error_result(
        self, magnific_env, fake_http, bad_poll_inputs
    ):
        tool = MagnificImageUpscale()
        payload = {"input_url": "https://assets.example.com/in.png", **bad_poll_inputs}

        dry = tool.dry_run(payload)
        assert dry["valid"] is False
        assert dry["would_execute"] is False
        assert dry["validation_error"]

        res = tool.execute(payload)
        assert res.success is False
        assert res.cost_usd == 0.0
        assert res.error
        assert fake_http.calls == []

    def test_unexpected_exception_after_submit_never_escapes_and_preserves_resume_job(
        self, magnific_env, fake_http, tmp_path, monkeypatch
    ):
        out = tmp_path / "postprocess_boom.png"
        fake_http.add("POST", "/v1/ai/image-upscaler", _task_envelope("CREATED"))
        fake_http.add(
            "GET",
            f"/v1/ai/image-upscaler/{TASK_ID}",
            _task_envelope("COMPLETED", generated=[CDN_URL]),
        )
        fake_http.add(
            "GET",
            CDN_URL,
            FakeResponse(200, content=b"valid-png", headers={"Content-Type": "image/png"}),
        )

        tool = MagnificImageUpscale()
        monkeypatch.setattr(
            tool,
            "_postprocess_result_data",
            lambda *_args, **_kwargs: (_ for _ in ()).throw(RuntimeError("unexpected crash")),
        )

        res = tool.execute(
            {"input_url": "https://assets.example.com/in.png", "output_path": str(out)}
        )
        assert res.success is False
        assert res.cost_usd is None
        assert "unexpected crash" in (res.error or "")
        assert res.data["resume_job"]["task_id"] == TASK_ID


class TestSchemaAndValidationCompleteness:
    def test_all_eight_contract_routes_pin_response_schema_and_tight_url_patterns(self):
        contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
        expected_routes = {
            "image_creative",
            "image_precision_v1",
            "image_precision_v2",
            "uploads_request_url",
            "video_standard",
            "video_turbo",
            "video_precision",
            "video_topaz",
        }
        actual_routes = {k for k in contract if k != "_about"}
        assert actual_routes == expected_routes

        for route_key in expected_routes:
            route = contract[route_key]
            assert "response_schema" in route, f"{route_key} missing response_schema"
            resp_schema = route["response_schema"]
            if route_key == "uploads_request_url":
                assert resp_schema["required"] == ["files"]
                item_required = set(resp_schema["properties"]["files"]["items"]["required"])
                assert item_required == {
                    "file_id",
                    "upload_url",
                    "headers",
                    "expires_in",
                    "asset_url",
                    "asset_url_expires_in",
                }
            else:
                assert resp_schema["required"] == ["data"]
                data_schema = resp_schema["properties"]["data"]
                assert set(data_schema["required"]) == {"task_id", "status", "generated"}
                assert data_schema["properties"]["status"]["enum"] == [
                    "CREATED",
                    "IN_PROGRESS",
                    "COMPLETED",
                    "FAILED",
                ]
                wh_pattern = route["input_schema"]["properties"]["webhook_url"]["pattern"]
                assert "[^/\\s]" in wh_pattern

    @pytest.mark.parametrize(
        "bad_webhook",
        [
            "https://",
            "https://bad url",
            "https://hooks.example.com/with space",
            "http://hooks.example.com/insecure",
        ],
    )
    def test_malformed_webhook_url_rejected_before_http(
        self, magnific_env, fake_http, bad_webhook
    ):
        for payload in (
            {"input_url": "https://assets.example.com/in.png", "webhook_url": bad_webhook},
            {
                "input_url": "https://assets.example.com/in.png",
                "provider_params": {"webhook_url": bad_webhook},
            },
        ):
            res = MagnificImageUpscale().execute(payload)
            assert res.success is False
            assert res.cost_usd == 0.0
            assert "webhook_url" in (res.error or "").lower(), res.error
        assert fake_http.calls == []

    @pytest.mark.parametrize(
        "override_value",
        [
            "http://insecure.example.com/evil.png",
            "https://attacker.example.com/other.png",
        ],
    )
    def test_provider_params_cannot_override_image_field(
        self, magnific_env, fake_http, override_value
    ):
        res = MagnificImageUpscale().execute(
            {
                "input_url": "https://assets.example.com/in.png",
                "provider_params": {"image": override_value},
            }
        )
        assert res.success is False
        assert res.cost_usd == 0.0
        assert "image" in (res.error or "").lower()
        assert fake_http.calls == []

    def test_image_input_schema_documents_mode_applicability_on_creative_fields(self):
        props = MagnificImageUpscale.input_schema["properties"]
        for field in ("optimized_for", "prompt", "creativity", "hdr", "resemblance", "fractality", "engine"):
            desc = props[field].get("description", "")
            assert "creative" in desc.lower(), f"{field} missing creative mode note: {desc!r}"







