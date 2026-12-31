---
name: local-coder
description: Drafting code or text with the free local Qwen model instead of writing it out yourself, to save Claude tokens. Use before writing any new self-contained file over about 80 lines in Project Vagrant, or bulk content such as enemy variants, test scaffolding, level or item data and dialogue.
---

# Project Vagrant: local coder

**Status 2026-12-31: not yet tested with the model loaded. Skip this skill until this line is gone.**

A Qwen model on this PC writes a draft; you check it. Output tokens are the expensive ones, so it
saves tokens only when the brief is much shorter than the file you get back.

## Use it for

- A new self-contained script that copies the pattern of an existing one
- Test scaffolding, data tables, JSON, item text, dialogue, name lists
- Small Python tools

## Write it yourself

- Edits to existing files. The model returns whole files; an Edit is cheaper.
- `player.gd`, `actor.gd`, `enemy.gd`, combat timing, or anything where several systems interact
- Art generators, debugging, design choices
- Anything under about 80 lines, or where the brief needs more than about 15 lines

## Steps

1. `python tools/local_llm.py status`, then `start`. If it refuses because the graphics card is busy,
   write the code yourself. Don't close other programs to make room.
2. Ask. Name the files it should copy from; the script reads them, so don't paste them or read them
   just for this.
   ```
   python tools/local_llm.py ask --task "An imp: like the goblin, but it hops back after each attack. 1 health." --context game/world/goblin.gd game/world/enemy.gd --out imp.gd
   ```
   Add `--think` when the task has some logic. It is slower.
3. The draft lands in `out/local_llm/`, which git and the Godot editor ignore. "parses" means only that
   Godot can read it. Read the draft once and check what the task asked for, invented functions, and
   missing types.
4. Copy it into `game/`, fix small things with Edit, then run `python tools/run_tests.py`.
5. Give it one attempt. If the draft is wrong in more than a few lines, write it yourself; a second
   round usually costs more than it saves.
6. `stop` when you finish. It also leaves the graphics card by itself after 10 idle minutes.

The model and llama.cpp are in `C:/AI/local-llm`, not in the repository. Never send it to a paid API.
