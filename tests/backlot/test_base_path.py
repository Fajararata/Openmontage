"""Base-path support tests for deploying Backlot behind a path prefix."""

from __future__ import annotations

import io
import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backlot import server as server_mod
from backlot import state as state_mod


@pytest.fixture
def projects_root(tmp_path, monkeypatch):
    root = tmp_path / "projects"
    root.mkdir()
    monkeypatch.setattr(state_mod, "PROJECTS_DIR", root)
    monkeypatch.setattr(server_mod, "PROJECTS_DIR", root)
    monkeypatch.setattr(server_mod, "_summary_cache", {})
    monkeypatch.setattr(server_mod, "_PROJECTS_ROOT_STR", os.path.normcase(str(root.resolve())))
    monkeypatch.setattr(server_mod, "THUMB_CACHE_DIR", tmp_path / "thumbs")
    return root


@pytest.fixture
def make_client(projects_root, monkeypatch):
    async def no_watch():
        return None

    monkeypatch.setattr(server_mod, "_watch_projects", no_watch)

    def _make(base_path=None):
        return TestClient(server_mod.create_app(base_path=base_path), base_url="http://127.0.0.1:4750")

    return _make


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def _write_png(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (24, 16), (200, 40, 80))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    path.write_bytes(buf.getvalue())


def _make_project(root: Path, project_id: str = "film") -> Path:
    project = root / project_id
    (project / "artifacts").mkdir(parents=True)
    (project / "assets" / "images").mkdir(parents=True)
    (project / "renders").mkdir(parents=True)
    _write_json(
        project / "project.json",
        {
            "project_id": project_id,
            "title": "Film",
            "pipeline_type": "cinematic",
            "created_at": "2026-07-02T00:00:00Z",
        },
    )
    _write_json(
        project / "checkpoint_script.json",
        {
            "version": "1.0",
            "project_id": project_id,
            "pipeline_type": "cinematic",
            "stage": "script",
            "status": "awaiting_human",
            "timestamp": "2026-07-02T00:01:00Z",
            "artifacts": {},
        },
    )
    return project


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, ""),
        ("", ""),
        ("/", ""),
        ("/openmontage", "/openmontage"),
        ("/openmontage/", "/openmontage"),
        ("openmontage", "/openmontage"),
        ("  /openmontage/  ", "/openmontage"),
    ],
)
def test_normalize_base_path(value, expected):
    assert server_mod.normalize_base_path(value) == expected


def test_default_root_deployment_keeps_root_urls(make_client):
    with make_client() as client:
        page = client.get("/")
        assert page.status_code == 200
        assert '<meta name="backlot-base-path" content="">' in page.text
        assert "href=\"/ui/board.css?" in page.text
        assert "src=\"/ui/library.js?" in page.text
        assert "href=\"/\"" in page.text

        library_js = client.get("/ui/library.js")
        assert library_js.status_code == 200
        assert 'from "./lib.js"' in library_js.text
        assert client.get("/api/health").status_code == 200


def test_prefixed_pages_render_prefixed_assets(make_client, projects_root):
    _make_project(projects_root)

    with make_client("/openmontage/") as client:
        library = client.get("/openmontage/")
        assert library.status_code == 200
        assert '<meta name="backlot-base-path" content="/openmontage">' in library.text
        assert "href=\"/openmontage/ui/board.css?" in library.text
        assert "src=\"/openmontage/ui/library.js?" in library.text
        assert "href=\"/openmontage/\"" in library.text

        board = client.get("/openmontage/p/film")
        assert board.status_code == 200
        assert "href=\"/openmontage/ui/board.css?" in board.text
        assert "src=\"/openmontage/ui/board.js?" in board.text

        for asset in ("board.css", "board.js", "library.js", "lib.js"):
            assert client.get(f"/openmontage/ui/{asset}").status_code == 200


def test_prefixed_api_media_and_project_state(make_client, projects_root):
    project = _make_project(projects_root)
    _write_png(project / "assets" / "images" / "sc1.png")
    (project / "artifacts" / "note.txt").write_text("hello", encoding="utf-8")

    with make_client("/openmontage") as client:
        assert client.get("/openmontage/api/health").json() == {"ok": True, "app": "backlot"}
        projects = client.get("/openmontage/api/projects")
        assert projects.status_code == 200
        assert projects.json()[0]["project_id"] == "film"

        state = client.get("/openmontage/api/project/film/state")
        assert state.status_code == 200
        assert state.json()["project_id"] == "film"

        media = client.get("/openmontage/media/film/artifacts/note.txt")
        assert media.status_code == 200
        assert media.content == b"hello"

        thumb = client.get("/openmontage/thumb/film/assets/images/sc1.png?w=320")
        assert thumb.status_code == 200
        assert thumb.headers["content-type"] == "image/jpeg"

        board = client.get("/openmontage/p/film")
        assert board.status_code == 200


def test_proxy_stripped_routes_still_work(make_client):
    """A proxy may strip the prefix before forwarding; keep root routes usable."""

    with make_client("/openmontage") as client:
        assert client.get("/api/health").status_code == 200
        assert client.get("/").status_code == 200
        assert client.get("/ui/library.js").status_code == 200
        assert client.get("/openmontage/api/health").status_code == 200


def test_environment_variable_sets_base_path(make_client, monkeypatch):
    monkeypatch.setenv("BACKLOT_BASE_PATH", "/montage")
    with make_client(None) as client:
        page = client.get("/montage/")
        assert page.status_code == 200
        assert '<meta name="backlot-base-path" content="/montage">' in page.text
        assert client.get("/montage/api/health").status_code == 200


def test_foreign_host_is_rejected_under_prefix(make_client):
    with make_client("/openmontage") as client:
        response = client.get("/openmontage/api/health", headers={"Host": "attacker.example"})
        assert response.status_code == 400
