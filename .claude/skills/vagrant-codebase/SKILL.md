---
name: vagrant-codebase
description: Map of the Project Vagrant Godot codebase, the game's direction and the traps in the code. Use before planning, changing or adding anything under game/, including new systems such as stealth, saving or skills.
---

# Project Vagrant: codebase guide

`docs/ENGINEERING_GUIDE.md` has the file map and conventions. This adds what the files don't say.

## Direction (from the owner)

Easy to pick up, in the spirit of Vagante and Spelunky: similar movement, stealth, and easy to die
if careless. **Not a roguelike**: the world is persistent and there is a skill tree. Don't add
random levels, run resets or permadeath. Look in `docs/` for design decisions made since.

## How it runs

`main_menu.tscn` -> `world.tscn`. Both scenes hold one scripted node; `world.gd` builds everything
in `_ready`: `Level`, `Player`, one actor per spawn letter, camera, HUD. So look for behaviour in
scripts, not in the scene tree.

`Actor` (CharacterBody2D) owns health, gravity, knockback and sprites. `Player` and `Enemy`
extend it, and `Goblin` and `Wolf` extend `Enemy`; each with its own `_physics_process` that must call `tick(delta)` first.
Damage is rectangle overlap (`HB.box` against `hurtbox()`), then `take_hit(damage, from_x)`.
There are no Area2D hitboxes. The level is on collision layer 1, actors on layer 2.

## Where the newer systems live

- `player.gd`: moves are `State` values plus the `attacking` and `blocking` flags; stamina; the `noise` signal.
  A ledge hang (`HANG`) and climbing (`CLIMB`) are separate states that lead into each other.
- `enemy.gd`: patrol, hearing, sight cones, ? and !, parry stun. A sneak attack is extra damage on an unmarked enemy.
  Enemies have no block; only the player blocks.
- `pushboxes.gd` stops bodies overlapping. `game/ui/` has the stamina bar, marks, clash spark and F3 view.
- Sound: `game/audio/game_audio.gd` tells actions apart by the `noise` radius (the `*_NOISE` constants), so a new
  noise with a new radius needs a case there. Headless runs play nothing but still fill `played`.
- Animations: rows in `art/sprites.json`, started by name in `player.gd` (`play` loops, `_once` restarts).
  Only the warrior has move rows (from `tools/moves.py`); `roll` is drawn but unused.

## Traps

- `world.gd spawn()` makes a Goblin for every kind that isn't "wolf". Adding a letter to `KINDS`
  is not enough: add the new class to `spawn()` too.
- Death, falling out, R and doors all call `reload_current_scene()`. Doors carry health over in `Game.carried_hp`. Anything stored in the world is lost;
  only the `Game` autoload survives, and nothing is written to disk.
- `Level` throws its grid away after building. Code that asks "is there a wall or ledge here?"
  needs a physics query, or `Level` has to keep the rows.
- Hits ignore walls: only the rectangles are compared.
- After being hurt the player can still jump and swing; only running, dashing and blocking are locked.
  A broken block (`State.STAGGERED`) locks everything.
- `Player.take_hit` returns true for a blocked hit too: it means the attack is spent, not that it hurt.
- `take_hit` replaces the whole velocity, so knockback overrides any movement state you add.
  The wolf and the player override `take_hit` to leave their attack or climb.
- Scripts that use `Game` can't load under `-s`. Rules for `unit_tests.gd` belong in static functions
  in scripts that don't touch `Game` (like `HB`) or extend `Actor`.

## Not in the code yet

Saving, skills or stats, items, traps, fall damage. Adding one of these is a new
system: agree on the design first, give it its own folder under `game/`, and add it to the file map.

## Finish

Run the tests (vagrant-testing). Update `docs/GAMEPLAY.md` if players can notice the change, and
this file if a trap or "not yet" above stops being true.

Narrower guides: vagrant-movement, vagrant-enemies, vagrant-levels, grim-pixel-style.
