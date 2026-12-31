# Engineering guide

## Where things live

| Path | What |
|---|---|
| `game/game.gd` | `Game` autoload: reads `art/sprites.json`, builds `SpriteFrames`, command-line flags |
| `game/world/actor.gd` | Base for everything with feet and health. The node position is between the feet |
| `game/world/player.gd` | Input, movement, sneaking, climbing, stamina, dash, block, sword swing and parry; the `noise` signal |
| `game/world/enemy.gd` | Shared by all enemies: patrol, hearing, sight, awareness |
| `game/world/pushboxes.gd` | Keeps the player and enemies from overlapping |
| `game/audio/game_audio.gd`, `audio/` | Music and effects, driven by signals and state; licenses in `audio/CREDITS.md` (CC0 only) |
| `game/ui/snore_bubble.gd` | The bubble over a sleeping enemy |
| `game/ui/senses_view.gd` | V / F3 view of noises and enemy sight, drawn from the real rules |
| `game/ui/` | HUD, stamina bar, the ? and ! marks, the spark when a hit is stopped |
| `game/world/goblin.gd`, `wolf.gd` | Enemy behaviour |
| `game/world/level.gd` | Builds tiles, props, lamps, collision, spawns and doors from a level file |
| `game/scenery/` | Parallax, foreground, weather, lamps, shadows, normal maps, crows, shaders. Why: `docs/VISUAL_TECHNIQUES.md` |
| `game/world/world.gd` | The game screen: level, spawns, camera, HUD, restart, changing level |
| `game/world/doors.gd` | Going from level to level: walking into a door, stepping out of its partner, the E hint |
| `game/combat/hitboxes.gd` (`HB`) | Rectangles measured from the feet, mirrored by facing |
| `game/data/levels/*.json` | Levels as text grids |
| `game/tests/` | `unit_tests.gd`, `play_tests.gd`, and `measure_movement.tscn` (prints jump and speed numbers) |

## Screen

384 x 216, scaled by whole numbers only, nearest filtering, 16 px tiles, GL Compatibility.

## Conventions

- Typed GDScript. Type anything read out of a Dictionary or Array.
- Every script starts with a `##` header saying what it does; keep it true.
- Rules that need no scene go in small static functions so `unit_tests.gd` can call them.
- Enemy behaviour is a script per kind until there are enough kinds to make a data table pay off.

## How to add things

- **Level**: copy `game/data/levels/test_hall.json`. Legend: `#` cobble, `D` dwarf block, `G` grass,
  `d` dirt, `W` planks, `S` street, `X` crate, `|` unseen wall, `.` air, `P` player, `g` goblin, `w` wolf.
- **Enemy**: a script extending `Enemy`, a sheet in `art/sprites.json`, a letter in `world.gd` `KINDS`,
  its class in `spawn()`, and a check in `play_tests.gd`.
- **Art**: change the generator in `.claude/skills/grim-pixel-style/scripts/`, then run
  `python tools/export_art.py`. The warrior's move animations are in `tools/moves.py`, the wolf in `tools/wolf_art.py`,
  the village in `tools/village_art.py`. After changing any picture, `python tools/normal_maps.py` (the export runs it too).

## The three places

- GitHub `project-vagrant`: the shared copy. Work on a branch, open a pull request into `main`.
- The PC: `Documents\project-vagrant`, opened in the Godot editor.
- The Godot MCP server only reaches the project it was started for. Point it at this folder to let
  Claude edit and run Vagrant: from the folder, `npx -y @shin2344234/godot-mcp init` (Node.js 22+).

## Lessons carried over from Project Natto

- Run `godot_status` first. Close a scene before moving or deleting it.
- Never hand-edit `project.godot` while the editor is open.
- After autoload or many-file changes, use Project > Reload Current Project.
