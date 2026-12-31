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
- Climbing up ends in `HANG`, and down plus toward the wall goes back to `CLIMB`. Hanging must stay much
  cheaper than climbing.
- A changed `body_size` also changes the hurtbox, but not the collision shape made in
  `Actor._ready`. Crouching must update both, and check for headroom before standing up.
- Ledge and wall checks need physics queries against layer 1; `Level` keeps no grid.
- New button: add it to the input map with keyboard and gamepad, using `godot_input_edit`. Add it to
  the controls table in `docs/GAMEPLAY.md` and the hint line in `game/ui/hud.gd`.
- A new pose is a row in `tools/moves.py` (grim-pixel-style), played by name from `player.gd`. Until it
  is drawn, use the closest animation and say so. Wall and ledge frames assume `HANDS` and the 10 px body.

- Every action has its own `..._NOISE` constant and emits `noise(at, radius)`; `sneaking` is true while walking silently on the ground.

## Check

Add a play test for each new move, including the case where it should NOT happen (a jump just
after the grace time, a grab with a tile above the ledge). Then run vagrant-testing.
