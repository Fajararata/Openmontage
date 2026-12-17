"""Shared offline test fakes and fixtures for Magnific upscaler contract tests."""

from __future__ import annotations

import json
from collections import deque
from typing import Any, Iterable

import pytest

from tools import magnific_client


class FakeResponse:
    """Minimal HTTP response fake supporting JSON, streaming downloads, and close()."""

    def __init__(
        self,
        status_code: int = 200,
        json_data: Any = None,
        *,
        headers: dict[str, str] | None = None,
        text: str = "",
        content: bytes = b"",
        reason: str = "OK",
        chunks: Iterable[bytes] | None = None,
        iter_error: BaseException | None = None,
    ):
        self.status_code = status_code
        self._json = json_data
        self.headers = dict(headers or {})
        self.text = text or (json.dumps(json_data) if json_data is not None else "")
        self.content = content
        self.reason = reason
        self._chunks = list(chunks) if chunks is not None else None
        self._iter_error = iter_error
        self.closed = False
        self.iter_content_calls: list[int] = []

    def json(self) -> Any:
        if self._json is None:
            raise ValueError("no json body")
        return self._json

    def iter_content(self, chunk_size: int = 1024 * 1024):
        self.iter_content_calls.append(chunk_size)
        if self._chunks is not None:
            for chunk in self._chunks:
                yield chunk
        elif self.content:
            step = chunk_size if chunk_size and chunk_size > 0 else len(self.content)
            for idx in range(0, len(self.content), step):
                yield self.content[idx : idx + step]
        if self._iter_error is not None:
            raise self._iter_error

    def close(self) -> None:
        self.closed = True


class FakeRequests:
    """Routes (method, url-substring) to queued responses or exceptions and records calls."""

    def __init__(self, *, on_request=None):
        self.calls: list[dict[str, Any]] = []
        self._routes: list[tuple[str, str, deque]] = []
        self._on_request = on_request

    def add(self, method: str, contains: str, *items) -> None:
        wrapped = [
            item
            if isinstance(item, (FakeResponse, BaseException))
            else FakeResponse(200, item)
            for item in items
        ]
        self._routes.append((method.upper(), contains, deque(wrapped)))

    def _respond(self, method: str, url: str, **kwargs):
        record = {"method": method.upper(), "url": url, **kwargs}
        if "data" in record and hasattr(record["data"], "read"):
            stream = record["data"]
            record["data_is_stream"] = True
            pos = stream.tell() if hasattr(stream, "tell") else None
            total = 0
            preview = bytearray()
            while True:
                buf = stream.read(1024 * 1024)
                if not buf:
                    break
                total += len(buf)
                if len(preview) < 64 * 1024:
                    remaining = (64 * 1024) - len(preview)
                    preview.extend(buf[:remaining])
            if pos is not None and hasattr(stream, "seek"):
                stream.seek(pos)
            record["data_size"] = total
            # Keep full payload in record["data"] for small streams used by byte-equality checks.
            record["data"] = bytes(preview) if total <= 64 * 1024 else bytes(preview)
        elif "data" in record and isinstance(record["data"], (bytes, bytearray)):
            record["data_is_stream"] = False
            record["data_size"] = len(record["data"])
        self.calls.append(record)
        if self._on_request is not None:
            self._on_request(method.upper(), url, kwargs)
        for route_method, contains, queue in self._routes:
            if route_method == method.upper() and contains in url:
                if not queue:
                    raise AssertionError(f"No more fake responses for {method} {url}")
                item = queue.popleft() if len(queue) > 1 else queue[0]
                if isinstance(item, BaseException):
                    raise item
                return item
        raise AssertionError(f"Unexpected HTTP call: {method} {url}")

    def request(self, method: str, url: str, **kwargs):
        return self._respond(method, url, **kwargs)

    def get(self, url: str, **kwargs):
        return self._respond("GET", url, **kwargs)

    def put(self, url: str, **kwargs):
        return self._respond("PUT", url, **kwargs)

    def by(self, method: str, contains: str = "") -> list[dict[str, Any]]:
        return [
            c
            for c in self.calls
            if c["method"] == method.upper() and contains in c["url"]
        ]


class FakeClock:
    """Deterministic monotonic clock and sleep recorder."""

    def __init__(self, start: float = 100.0):
        self.now = start
        self.sleeps: list[float] = []

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += max(0.0, seconds)

    def time(self) -> float:
        return self.now

    def strftime(self, fmt: str, *_args) -> str:
        return "2026-12-17T12:00:00Z"

    def gmtime(self, *_args):
        return None


@pytest.fixture()
def fake_clock(monkeypatch):
    clock = FakeClock()
    monkeypatch.setattr(magnific_client, "time", clock)
    return clock


@pytest.fixture()
def fake_http(monkeypatch, fake_clock):
    fake = FakeRequests()
    monkeypatch.setattr(magnific_client, "requests", fake)
    return fake


@pytest.fixture()
def magnific_env(monkeypatch):
    monkeypatch.setenv("MAGNIFIC_API_KEY", "mag-test-key")
    monkeypatch.delenv("FREEPIK_API_KEY", raising=False)
    monkeypatch.delenv("MAGNIFIC_API_BASE_URL", raising=False)


@pytest.fixture()
def freepik_fallback_env(monkeypatch):
    monkeypatch.delenv("MAGNIFIC_API_KEY", raising=False)
    monkeypatch.setenv("FREEPIK_API_KEY", "fpk-fallback-key")
    monkeypatch.delenv("MAGNIFIC_API_BASE_URL", raising=False)


@pytest.fixture()
def no_magnific_env(monkeypatch):
    monkeypatch.delenv("MAGNIFIC_API_KEY", raising=False)
    monkeypatch.delenv("FREEPIK_API_KEY", raising=False)
    monkeypatch.delenv("MAGNIFIC_API_BASE_URL", raising=False)
