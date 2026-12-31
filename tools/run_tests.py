#!/usr/bin/env python3
"""Runs Project Vagrant's tests and prints one summary.

    python tools/run_tests.py --godot /path/to/godot
    python tools/run_tests.py --godot /path/to/godot --only unit

Suites (headless, no window needed):
  unit   data and rules: sprite sheets match art/sprites.json, level files, hitboxes
  play   the real game is driven: walk, jump, climb, stealth, sword hits, the wolf's pounce, death

Logs go to test_results/. Exit code 1 if anything failed, or if a script printed an error.
"""
import argparse, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SUITES = {
    "unit": ["-s", "res://game/tests/unit_tests.gd"],
    "play": ["--fixed-fps", "60", "--", "--play-test"],  # fixed steps: same physics, no waiting on the clock
}

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--godot", required=True, help="the Godot 4.8 executable")
    ap.add_argument("--project", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--only", default="", help="comma-separated suites")
    args = ap.parse_args()
    out = Path(args.project) / "test_results"
    out.mkdir(exist_ok=True)
    # build the import cache and class list first, so a fresh clone works
    subprocess.run([args.godot, "--headless", "--path", args.project, "--import"], capture_output=True, timeout=300)
    def play(name: str) -> tuple[str, int]:
        cmd = [args.godot, "--headless", "--path", args.project, *SUITES[name]]
        try:
            run = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
            return run.stdout + run.stderr, run.returncode
        except subprocess.TimeoutExpired:
            return "timed out", 1

    failed = 0
    names = [s for s in args.only.split(",") if s] or list(SUITES)
    with ThreadPoolExecutor() as pool:
        results = list(pool.map(play, names))
    for name, (log, code) in zip(names, results):
        (out / f"{name}.txt").write_text(log, encoding="utf-8")
        score = re.search(r"RESULT (\d+)/(\d+)", log)
        errors = [l for l in log.splitlines() if l.startswith(("SCRIPT ERROR", "ERROR:"))]
        ok = code == 0 and score is not None and score[1] == score[2] and not errors
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name:<6} {score[1] + '/' + score[2] if score else 'no result'}")
        for line in [l for l in log.splitlines() if l.startswith("FAIL")] + errors[:10]:
            print("     " + line)
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
