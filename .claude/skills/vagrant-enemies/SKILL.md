---
name: vagrant-enemies
description: Adding or changing an enemy in Project Vagrant - behaviour, attacks, senses, health, or giving one of the finished sprite sheets (hobgoblin, slime, bat, turtle and so on) a brain. Use for any request about monsters, enemy AI, detection or difficulty of a fight.
---

# Enemies

One script per kind in `game/world/`, extending `Enemy` (`enemy.gd`), which owns patrol, hearing, sight and
the ? and ! marks. Copy the closest one:
- `goblin.gd`: walks up and swings. Uses normal physics all the time.
- `wolf.gd`: has states, and attacks along a fixed arc taken from `motion` in `art/sprites.json`.

## Steps

1. Sheet: check its entry in `art/sprites.json`. Hobgoblin, slime, turtle, bat, flying_eye, deep_one,
   grave_warden, mecha_wolf and crawler have art and no behaviour.
2. Script: `setup(sheet, body_size, health)` in `_init`. `body_size` is the solid body, not the frame;
   measure it on the sprite.
3. `world.gd`: a letter in `KINDS` **and** the class in `spawn()`, which otherwise makes a Goblin.
   Avoid letters already in the level legend (`level.gd`).
4. Place it in a level, and add the letter to the legends in `level.gd` and
   `docs/ENGINEERING_GUIDE.md`.
5. Play test: its attack hits a player in reach, misses one out of reach, and it dies after the
   expected number of swings.
6. Update `docs/GAMEPLAY.md`.

## What the code expects

- `target` and `ai_on` come from `Enemy`. Set `patrol_range`, `patrol_speed`, `search_speed`, `sight` and
  `mark_height` in `_init`; `patrols = false` makes a standing guard.
- Fight only when `aware(delta)` is true, otherwise set `velocity.x = roam(delta)`. Let a swing already
  started finish.
- `_physics_process`: call `tick(delta)`, handle `dead`, act only when `in_control()`, move, animate.
- Attack frames: `sprite.frame in [1, 2]` with one `_has_hit` flag, so one swing hits once.
- To be parried, it must override `strike_in()` (seconds until it can hit, INF when not attacking), `attack_box()`
  and `parried(from_x, stun)` (leave the attack, then `super`); a perfect block calls it too, with a shorter stun. Use `attack_box()` for its own hit too.
- If it has an attack state, override `take_hit` to leave it when hit, as the wolf does.
- Animation names differ: wolf and wolf_grey have `run`, `bite` and `pounce`; the rest have `walk` and `attack`.
- Flyers must cancel the gravity that `tick` adds.

## Fairness

The player should die from carelessness, not surprise. Every attack needs a visible wind-up (the
first attack frame is 240 ms on most sheets) and a way to avoid it with current movement.
Never deal damage just from an enemy noticing the player.

The F3 view (`game/ui/senses_view.gd`) draws the `noise` signal, `Enemy.in_view()` and `Enemy.eyes()`.
Put any new sight rule in those, not only in `can_see()`, or the view will be wrong.

Senses live only in `Enemy`: a sight cone (`view_angle`, `alert_view_angle`, `sight`; walls block it)
and circular hearing through walls. Set the angles to 180 for a kind that sees all around.
Bodies are kept apart by `pushboxes.gd`, not physics, so an enemy that moves by script should step
relative to where it is (as the wolf's arc does), never jump to an absolute x. Light plays no part yet. Noise passes
through walls. A kind sleeps if `_init` sets `awake_for` (goblins do); the rules are in `enemy.gd`.
