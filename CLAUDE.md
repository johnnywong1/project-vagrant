# Project Vagrant: notes for Claude

Godot 4.8, typed GDScript. Read `docs/ENGINEERING_GUIDE.md` before changing anything under `game/`.

- Run `python tools/run_tests.py --godot <godot>` after any change under `game/` or `art/`, and
  before reporting results.
- For any art, use the `grim-pixel-style` skill. Never hand-edit files in `art/`: change the
  generator scripts and run `python tools/export_art.py`.
- Preview every new creature next to the warrior on the same ground line before showing it.
- For a new self-contained file over about 80 lines, or bulk data and text, use the `local-coder` skill:
  a free local model drafts it and you check it. It saves tokens.
- Commit and push only when asked.
