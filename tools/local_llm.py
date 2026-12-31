#!/usr/bin/env python3
"""Drafts code or text with the local Qwen model, so Claude spends fewer tokens writing it.

    python tools/local_llm.py status
    python tools/local_llm.py start
    python tools/local_llm.py ask --task "..." --context game/world/goblin.gd --out imp.gd
    python tools/local_llm.py stop

`ask` reads the context files itself and saves the answer in out/local_llm/, never in game/.
It prints a short summary, not the answer. A .gd draft is parsed by Godot, and the model gets the
errors back once if that fails. Parsing is not testing: run tools/run_tests.py after moving a draft.

The model and llama.cpp live in C:/AI/local-llm (set LOCAL_LLM_HOME to move them).
"""
import argparse, json, os, re, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get("LOCAL_LLM_HOME", "C:/AI/local-llm"))
SERVER = HOME / "llama.cpp/llama-server.exe"
MODEL = HOME / "models/Qwen3.8-27B-UD-IQ3_S.gguf"
PID = HOME / "server.pid"
PORT = 8199
URL = f"http://127.0.0.1:{PORT}"
CONTEXT = 16384
NEED_MIB = 14000  # weights plus working memory; below this the start is refused
IDLE_SECONDS = 600  # after this the model leaves the graphics card until the next question
GODOT = "C:/Program Files (x86)/Steam/steamapps/common/Godot Engine/godot.windows.opt.tools.64.exe"
OUT = ROOT / "out/local_llm"

SYSTEM = """You write code and data for a 2D side-view pixel-art game in Godot 4.8.
Use typed GDScript 2.0 and Godot 4 APIs only: @export, @onready, CharacterBody2D, velocity with
move_and_slide() taking no arguments, signal.connect(callable), await. Never Godot 3 syntax.
Indent with tabs. Start every script with a ## comment saying what it does. Follow the style of the
context files and use only functions and fields that appear in them or in Godot itself.
Reply with exactly one fenced code block holding the complete file, and nothing else."""


def healthy() -> bool:
    try:
        with urllib.request.urlopen(URL + "/health", timeout=3) as r:
            return r.status == 200
    except (urllib.error.URLError, OSError):
        return False


def free_mib() -> int:
    run = subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True)
    return int(run.stdout.split()[0])


def our_pid() -> int:
    """The server this script started, or 0. Checks the program name, since Windows reuses ids."""
    if not PID.exists():
        return 0
    pid = int(PID.read_text())
    run = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"], capture_output=True, text=True)
    return pid if "llama-server.exe" in run.stdout else 0


def start(_args) -> int:
    if healthy():
        print("already running")
        return 0
    if our_pid():
        print("still loading; try again shortly")
        return 1
    if not MODEL.exists():
        print(f"model missing: {MODEL}")
        return 1
    free = free_mib()
    if free < NEED_MIB:
        print(f"not started: {free} MiB of video memory free, {NEED_MIB} needed. "
              "Another program is using the graphics card. Don't close it; write the code yourself or ask Jade.")
        return 2
    cmd = [str(SERVER), "-m", str(MODEL), "--host", "127.0.0.1", "--port", str(PORT), "-ngl", "all", "-fit", "off",
           "-c", str(CONTEXT), "-np", "1", "-fa", "on", "-ctk", "q8_0", "-ctv", "q8_0",
           "--sleep-idle-seconds", str(IDLE_SECONDS)]
    with open(HOME / "server.log", "w") as log:
        proc = subprocess.Popen(cmd, stdout=log, stderr=log, stdin=subprocess.DEVNULL,
                                creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP)
    PID.write_text(str(proc.pid))
    for _ in range(180):
        if healthy():
            print(f"ready on {URL}")
            return 0
        if proc.poll() is not None:
            break
        time.sleep(1)
    print(f"did not start; see {HOME / 'server.log'}")
    if proc.poll() is None:
        proc.terminate()
    PID.unlink(missing_ok=True)
    return 1


def stop(_args) -> int:
    pid = our_pid()
    if pid:
        subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
    PID.unlink(missing_ok=True)
    print("stopped" if pid else "was not running")
    return 0


def status(_args) -> int:
    print(f"server: {'running' if healthy() else 'stopped'}; video memory free: {free_mib()} MiB; "
          f"model file: {'present' if MODEL.exists() else 'missing'}")
    return 0


def chat(messages: list, max_tokens: int, think: bool) -> dict:
    body = {"messages": messages, "max_tokens": max_tokens, "top_k": 20, "min_p": 0.0,
            "temperature": 1.0 if think else 0.7, "top_p": 0.95 if think else 0.8,
            "chat_template_kwargs": {"enable_thinking": think}}
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        return json.load(r)


def parse_errors(path: Path, godot: str) -> list:
    """Godot's parse errors for a draft.

    Checks a copy without `class_name`, which would clash with the file the draft replaces. Only
    "Parse Error" counts: the `Game` autoload isn't loaded here, so good scripts give compile errors.
    """
    copy = path.with_name("_check.gd")
    copy.write_text(re.sub(r"(?m)^class_name ", "# class_name ", path.read_text(encoding="utf-8")), encoding="utf-8")
    try:
        run = subprocess.run([godot, "--headless", "--path", str(ROOT), "--check-only", "--script",
                              "res://" + copy.relative_to(ROOT).as_posix()],
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
    finally:
        copy.unlink()
    lines = (run.stdout + run.stderr).splitlines()
    return [f"{l.strip()} {lines[i + 1].strip() if i + 1 < len(lines) else ''}"
            for i, l in enumerate(lines) if "Parse Error" in l]


def ask(args) -> int:
    if not healthy():
        print("server not running: python tools/local_llm.py start")
        return 1
    task = Path(args.task_file).read_text(encoding="utf-8") if args.task_file else args.task
    if not task:
        print("give --task or --task-file")
        return 1
    out = (OUT / args.out).resolve()
    if OUT.resolve() not in out.parents:
        print("--out must stay inside out/local_llm/")
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    (ROOT / "out/.gdignore").touch()  # keeps drafts out of the Godot editor
    parts = [f"File {c}:\n```\n{(ROOT / c).read_text(encoding='utf-8')}\n```" for c in args.context]
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": "\n\n".join(parts + [f"Task: {task}\nWrite the file {out.name}."])}]
    began, errors, tokens = time.time(), [], 0
    for attempt in (1, 2):
        try:
            reply = chat(messages, args.max_tokens, args.think)
        except urllib.error.HTTPError as e:
            print(f"model error {e.code}: {e.read().decode(errors='replace')[:300]}")
            return 1
        choice = reply["choices"][0]
        text = choice["message"].get("content") or ""
        tokens += reply["usage"]["completion_tokens"]
        if choice["finish_reason"] == "length":
            print(f"cut off at {args.max_tokens} tokens; ask for something smaller or raise --max-tokens")
            return 1
        block = re.search(r"```[^\n]*\n(.*?)```", text, re.S)
        out.write_text((block[1] if block else text).rstrip() + "\n", encoding="utf-8")
        errors = parse_errors(out, args.godot) if out.suffix == ".gd" else []
        if out.suffix == ".json":
            try:
                json.loads(out.read_text(encoding="utf-8"))
            except ValueError as e:
                errors = [f"invalid JSON: {e}"]
        if not errors:
            break
        messages += [{"role": "assistant", "content": text},
                     {"role": "user", "content": "It has these errors. Reply with the whole corrected file.\n"
                      + "\n".join(errors[:10])}]
    lines = len(out.read_text(encoding="utf-8").splitlines())
    checked = "parses" if out.suffix in (".gd", ".json") else "not checked"
    print(f"{'FAIL' if errors else 'ok'} {out.relative_to(ROOT).as_posix()}: {lines} lines, "
          f"{'errors remain' if errors else checked}, tries {attempt}, {tokens} tokens, {time.time() - began:.0f}s")
    for e in errors[:5]:
        print("     " + e[:200])
    return 1 if errors else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("start", start), ("stop", stop), ("status", status)):
        sub.add_parser(name).set_defaults(fn=fn)
    p = sub.add_parser("ask")
    p.set_defaults(fn=ask)
    p.add_argument("--task", default="")
    p.add_argument("--task-file", default="")
    p.add_argument("--context", nargs="*", default=[], help="project files the model should read")
    p.add_argument("--out", required=True, help="file name inside out/local_llm/")
    p.add_argument("--max-tokens", type=int, default=6000)
    p.add_argument("--think", action="store_true", help="slower; for tasks with some logic")
    p.add_argument("--godot", default=GODOT)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
