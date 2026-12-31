# Testing

```
python tools/run_tests.py --godot /path/to/godot
python tools/run_tests.py --godot /path/to/godot --only unit
```

On the PC the Steam editor binary works:
`C:\Program Files (x86)\Steam\steamapps\common\Godot Engine\godot.windows.opt.tools.64.exe`

| Suite | What it covers | On its own |
|---|---|---|
| unit | Sheet sizes match `art/sprites.json`, level files are well formed, hitboxes | `godot --headless --path . -s res://game/tests/unit_tests.gd` |
| play | The real game: walk, jump, climb, stealth, sword hits, the wolf's pounce, death | `godot --headless --fixed-fps 60 --path . -- --play-test` |

To compare movement before and after tuning (prints numbers, no pass or fail):
`godot --headless --fixed-fps 60 --path . res://game/tests/measure_movement.tscn`

A fresh clone needs one `godot --headless --path . --import` before running a suite on its own;
`run_tests.py` does that for you. Logs land in `test_results/`.
