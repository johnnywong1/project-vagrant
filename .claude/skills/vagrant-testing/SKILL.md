---
name: vagrant-testing
description: How to run and extend Project Vagrant's headless tests. Use after any change under game/ or art/ and before reporting results.
---

# Project Vagrant: testing

`python tools/run_tests.py --godot <godot 4.8>`. Details in `docs/TESTING.md`.

- Data or a rule: add a `check(...)` in `game/tests/unit_tests.gd`.
- Anything a player does or an enemy does: add steps to `game/tests/play_tests.gd`.
- Specific messages, for example "goblin has 2 health, expected 1".
