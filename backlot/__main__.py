"""Backlot CLI.

    python -m backlot open [project-id]   # start server if needed, open browser
    python -m backlot serve [--port N]    # run the server in the foreground

Both commands accept ``--base-path /prefix`` (or the BACKLOT_BASE_PATH environment
variable) when the board is mounted below a path prefix by a reverse proxy.

``open`` is idempotent and non-fatal by design: agents call it at pipeline
initialization and must continue the production even if it fails.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
import urllib.request
import webbrowser

from backlot import DEFAULT_PORT


def _port() -> int:
    try:
        return int(os.environ.get("BACKLOT_PORT", DEFAULT_PORT))
    except ValueError:
        return DEFAULT_PORT


def _base_path(value: str | None) -> str:
    raw = (value if value is not None else os.environ.get("BACKLOT_BASE_PATH", "")).strip()
    if not raw or raw == "/":
        return ""
    if not raw.startswith("/"):
        raw = "/" + raw
    if "?" in raw or "#" in raw:
        raise SystemExit("backlot: base path must be a URL path without query or fragment")
    return raw.rstrip("/")


def _server_alive(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=1.5) as resp:
            return resp.status == 200
    except Exception:
        return False


def _spawn_server(port: int, base_path: str = "") -> None:
    """Start the server as a detached background process."""
    cmd = [sys.executable, "-m", "backlot", "serve", "--port", str(port), "--base-path", base_path]
    kwargs: dict = {
        "stdout": subprocess.DEVNULL,
        "stderr": subprocess.DEVNULL,
        "stdin": subprocess.DEVNULL,
    }
    if os.name == "nt":
        kwargs["creationflags"] = (
            subprocess.CREATE_NEW_PROCESS_GROUP | getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
        )
    else:
        kwargs["start_new_session"] = True
    subprocess.Popen(cmd, **kwargs)


def cmd_open(project_id: str | None, base_path: str | None = None) -> int:
    port = _port()
    base = _base_path(base_path)
    if not _server_alive(port):
        try:
            _spawn_server(port, base)
        except Exception as exc:
            print(f"backlot: could not start server ({exc}) — continuing without the board")
            return 1
        deadline = time.time() + 15
        while time.time() < deadline:
            if _server_alive(port):
                break
            time.sleep(0.4)
        else:
            print("backlot: server did not come up in time — continuing without the board")
            return 1
    url = f"http://127.0.0.1:{port}{base}/"
    if project_id:
        url = f"http://127.0.0.1:{port}{base}/p/{project_id}"
    try:
        webbrowser.open(url)
    except Exception:
        pass
    print(f"backlot: {url}")
    return 0


def cmd_serve(port: int, base_path: str | None = None) -> int:
    import uvicorn

    from backlot.server import create_app

    uvicorn.run(create_app(base_path=_base_path(base_path)), host="127.0.0.1", port=port, log_level="warning")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="backlot", description=__doc__)
    sub = parser.add_subparsers(dest="command")

    p_open = sub.add_parser("open", help="open the board in the browser (starts server if needed)")
    p_open.add_argument("project_id", nargs="?", default=None)
    p_open.add_argument("--base-path", default=None, metavar="/prefix")

    p_serve = sub.add_parser("serve", help="run the Backlot server in the foreground")
    p_serve.add_argument("--port", type=int, default=_port())
    p_serve.add_argument("--base-path", default=None, metavar="/prefix")

    args = parser.parse_args(argv)
    if args.command == "open":
        return cmd_open(args.project_id, args.base_path)
    if args.command == "serve":
        return cmd_serve(args.port, args.base_path)
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
