---
name: vagrant-movement
description: Changing or adding player movement in Project Vagrant - run, jump, ledge grab, climbing, crouch, sneaking, fall damage, or tuning how it feels. Use for any request about controls, jump feel, platforming or player speed.
---

# Player movement

All of it is in `game/world/player.gd`; gravity is `Actor.GRAVITY`, shared with every enemy.

## Measure before and after

```
godot --headless --fixed-fps 60 --path . res://game/tests/measure_movement.tscn
```

Baseline, December 2026: 80 px/s reached instantly, no slide, jump 39.7 px (2.48 tiles) high,
683 ms in the air, running jump 54.7 px (3.42 tiles). Report changes as these numbers.

Level geometry depends on them. If height or distance changes, update the reach table in
vagrant-levels and check that existing levels can still be finished.

## Rules

- Work from the feel you want to constants: with height `h` px and time to the top `t` s,
  gravity is `2h / t^2` and jump speed is `-2h / t`.
- For a different fall speed for the player only, scale gravity in `Player`. Changing
  `Actor.GRAVITY` changes enemy knockback as well.
- Run timers in seconds using `delta`, not frames.
- Read new input in the `if not scripted` block into a `want_...` variable. Held buttons need their
  own variable: `want_jump` only means "pressed this frame".
- Movement modes are the `State` enum (MOVE, CLIMB, HANG, PULL_UP, DASH, STAGGERED, COLLAPSED, SLAM). Add a new mode there, not as a
  boolean. Stamina times are constants in seconds per full bar. Decide for each state what being hit, attacking and dying do.
- Falling against a wall while pushing into it starts `CLIMB` (no button), except within `WALL_CLEAR` of the ground.
- Jumps are buffered: test `_jump_left > 0.0`, not `want_jump`, and set it to 0 when one happens. `_feel_walls()` opens the
  wall jump window near any wall. W counts as climb only while pushing toward the wall (`_climb_press`).
- An attack holds at the end of its wind-up while `want_charge` is set (`charging`). Anything that takes the player out
  of it must call `_stop_charge()`.
- Climbing up ends in `HANG`, and down plus toward the wall goes back to `CLIMB`. Hanging is free and silent;
  climbing drains stamina fast.
- A changed `body_size` also changes the hurtbox, but not the collision shape made in
  `Actor._ready`. Crouching must update both, and check for headroom before standing up.
- Ledge and wall checks need physics queries against layer 1; `Level` keeps no grid.
- New button: add it to the input map with keyboard and gamepad, using `godot_input_edit`. Add it to
  the controls table in `docs/GAMEPLAY.md` and the hint line in `game/ui/hud.gd`.
- A new pose is a row in `tools/moves.py` (grim-pixel-style), played by name from `player.gd`. Until it
  is drawn, use the closest animation and say so. Wall and ledge frames assume `HANDS` and the 10 px body.

- Every sound goes through `_sound(name, radius)`: `name` is what the person hears (GameAudio.VOLUME), `radius` how far enemies do, 0 for silent.
  `sneaking` and `sprinting` are true on the ground while doing so; a jump keeps `sprinting`.

## Check

Add a play test for each new move, including the case where it should NOT happen (a jump just
after the grace time, a grab with a tile above the ledge). Then run vagrant-testing.
