#!/usr/bin/env python3
"""Plays Project Vagrant in the browser, on this computer only. Close the window or press Ctrl+C to stop.

    python tools/play_in_browser.py             # rebuilds first if the game changed since the last build
    python tools/play_in_browser.py --no-build  # plays the last build, without touching Godot

The build goes to build/web/ (not in git). Godot is only used for the few seconds a rebuild takes.
"""
import argparse, functools, subprocess, webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "build" / "web"
GODOT = "C:/Program Files (x86)/Steam/steamapps/common/Godot Engine/godot.windows.opt.tools.64.exe"


class Handler(SimpleHTTPRequestHandler):
    # set here because Windows can have the wrong type for these in its registry
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".wasm": "application/wasm"}

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-cache")  # so a new build shows up on refresh
        super().end_headers()

    def log_message(self, *args: object) -> None:
        pass


def is_stale() -> bool:
    pack = WEB / "index.pck"
    if not pack.exists():
        return True
    built = pack.stat().st_mtime
    files = [ROOT / "project.godot", ROOT / "export_presets.cfg"]
    for folder in ("game", "art", "audio"):
        files += [f for f in (ROOT / folder).rglob("*") if f.is_file()]
    return any(f.stat().st_mtime > built for f in files)


def build(godot: str) -> bool:
    print("The game changed, building it (a few seconds)...", flush=True)
    WEB.mkdir(parents=True, exist_ok=True)
    pack = WEB / "index.pck"
    before = pack.stat().st_mtime if pack.exists() else 0.0
    try:
        run = subprocess.run([godot, "--headless", "--path", str(ROOT), "--export-release", "Web", str(WEB / "index.html")],
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"Build failed: {error}")
        return False
    if run.returncode == 0 and pack.exists() and pack.stat().st_mtime > before:
        return True
    print("Build failed:\n" + (run.stdout + run.stderr)[-1500:])
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--godot", default=GODOT)
    ap.add_argument("--port", type=int, default=8060)
    ap.add_argument("--no-build", action="store_true", help="play the last build as it is")
    ap.add_argument("--no-open", action="store_true", help="don't open a browser tab")
    args = ap.parse_args()
    if not args.no_build and is_stale() and not build(args.godot):
        return 1
    if not (WEB / "index.html").exists():
        print("There is no build yet. Run this without --no-build.")
        return 1
    url = f"http://localhost:{args.port}/"
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), functools.partial(Handler, directory=str(WEB)))
    except OSError:
        print(f"Port {args.port} is busy. If the game is already running, open {url}, or pass --port.")
        return 1
    print(f"Playing at {url}\nKeep this window open while you play. Close it to stop.", flush=True)
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
