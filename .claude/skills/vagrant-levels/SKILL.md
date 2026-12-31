---
name: vagrant-levels
description: Building or editing levels in Project Vagrant - JSON grids, new tiles, platforms, gaps, spawns, and whether a jump can be made. Use for any request about maps, rooms, areas, zones or level layout.
---

# Levels

A level is a JSON file in `game/data/levels/`: `name` and `rows`, one character per 16 px tile.
Copy `test_hall.json`. The legend is at the top of `game/world/level.gd`.

Rules the unit tests enforce: all rows the same width, exactly one `P`, no `.` in the bottom row.
Also keep a solid column on both sides, and make the level at least 24 x 14 tiles so it fills the screen.
A spawn letter stands on the bottom edge of its cell, so put solid ground right below it.

## What the player can reach

With the movement measured in vagrant-movement (jump 2.48 tiles high, 3.42 tiles long):

| | Comfortable | Not possible |
|---|---|---|
| Step up by jumping | 2 tiles | 3 tiles |
| Ledge caught from a jump | 3 tiles | 4 tiles |
| Wall climbed (jump, then a full bar) | 5 tiles | 7 tiles |
| Gap, same height | 3 tiles | 5 tiles |

Tested in the engine. A 4-tile gap only works from the last pixel or so of the edge: avoid it.
The body is 10 x 18 px, so passages must be 2 tiles high. Nothing hurts on a long fall.
A platform one tile thick can be caught by its edge but not climbed: climbing needs a face two tiles
high, from no more than 2 tiles above the floor. A pit deeper than 5 tiles needs steps out.

## Traps

- Keep the middle of `test_hall` open: a wall there blocked the wolf's pounce.
- Only `Game.level_path` is loaded. The game starts in `Game.START` (village); tests always use `test_hall`.
  `doors` link levels both ways (keys at the top of `level.gd`): each needs a partner in the other level that leads back.
  Without one the player starts at `P`. Going in and out is `Doors`.
- An unknown character is taken as a spawn letter and ignored without an error. Proofread the grid.
- Each tile is its own Sprite2D. Fine for a hall; for a large world, move to TileMapLayer first.
- Decoration goes in the optional `props` list: `{"art": "torch", "at": [x, y]}`, pixels of the top left
  corner. Art is `art/village/<art>.png` or `art/zone/prop_<art>.png`; a torch or lantern also gives light.
  `"foot": [x, y]` places the bottom left corner instead. All keys (`scene`, `front`, `crows`, `smoke`, `lights`) are at the top of `level.gd`.
- At most 16 lights reach one picture. Look and light: `docs/VISUAL_TECHNIQUES.md`.
- New tile: a `<name>_64.png` and `edges_<name>.png` in `art/zone/` via `zone.py`, then a letter in `TILES` and in both legends
  (`level.gd` and `docs/ENGINEERING_GUIDE.md`).

## Check

Run vagrant-testing, then look at the level in the running game. To try another level, change
`START` in `game/game.gd` and change it back afterwards.
