# Project Vagrant

A grim dark-fantasy 2D action platformer in handcrafted-style pixel art, made in Godot 4.8. Quick to
pick up, easy to die in if careless. Not a roguelike: the goal is a persistent world with a skill tree.

Open the project in Godot and press Play. Move with A/D, jump with Space, attack with J or
left click, restart with R. A gamepad works too.

- How it plays today: `docs/GAMEPLAY.md`
- How the code is laid out: `docs/ENGINEERING_GUIDE.md`
- Art style and its status: `docs/ART_STYLE.md`
- Tests: `docs/TESTING.md` (`python tools/run_tests.py --godot /path/to/godot`)
- Play in the browser, without Steam or the editor: double-click `Play in browser.bat` (Windows, needs Python)

## Where things are

| Folder | What's in it |
|---|---|
| `game/menu/` | The title screen (the game's main scene) |
| `game/world/` | The game: level builder, actors, player, goblin, wolf |
| `game/combat/` | `hitboxes.gd`: every hit and hurt box |
| `game/data/levels/` | Levels as JSON grids |
| `game/ui/` | The HUD |
| `game/tests/` | Unit and play tests |
| `art/` | Sprite sheets, tiles and `sprites.json` |
| `tools/` | `run_tests.py`, `export_art.py` and `play_in_browser.py` |
| `addons/godot_mcp/` | The Godot MCP editor plugin (MIT, see its LICENSE) |
| `.claude/skills/` | Notes and scripts Claude reads when working on this project |
