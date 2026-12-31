---
name: vagrant-testing
description: How to run, extend and look at Project Vagrant. Use after any change under game/ or art/, before reporting results, and when asked to playtest, run or screenshot the game.
---

# Project Vagrant: testing

## Automated tests

```
python tools/run_tests.py --godot "C:/Program Files (x86)/Steam/steamapps/common/Godot Engine/godot.windows.opt.tools.64.exe"
```

About 15 seconds, headless. Details in `docs/TESTING.md`. Script errors fail a suite even if every
check passed. Full logs are in `test_results/`.

- Data or a rule: add a `check(...)` in `game/tests/unit_tests.gd`. It runs without the `Game`
  autoload, so it can't load `Actor`, `Player` or enemies.
- Anything a player or enemy does: add steps to `_run()` in `game/tests/play_tests.gd`.
- Write messages that carry the number, for example "goblin has 2 health, expected 1".

In play tests:
- Drive the player with `want_dir`, `want_jump`, `want_attack`, `want_charge` (attack still held), `want_dash`, `want_block`, `want_sneak`, `want_sprint`,
  `want_up` and `want_down`; `scripted = true` turns the real input off. Give any new action one too.
- `want_jump`, `want_attack` and `want_dash` are presses; `want_dir` and the held ones stay set.
- Spawn enemies with `world.call("spawn", kind, at)` and set `ai_on = false` to hold them still.
- The steps share one world and run in order. The death check must stay last.

## Looking at the game

Tests can't judge feel or looks. With the `godot` MCP tools:
1. `godot_status`: the project must be project-vagrant. If it names another project, the session was
   started elsewhere. Don't write with those tools; start the session in this folder instead.
2. `godot_run_start` with scene `res://game/world/world.tscn` to skip the menu.
3. `godot_game_input` to play, `godot_game_screenshot` to look, `godot_run_output` with
   `errors: true`, then `godot_run_stop`.

A screenshot can't show whether movement feels good. Say so, and ask the owner to try it.
