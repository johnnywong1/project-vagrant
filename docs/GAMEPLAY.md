# Gameplay

Early prototype: one test hall.

- **You** have 5 hearts. The sword hits just in front of you on the middle of the swing.
- **Sneaking** (hold walk) is slow and silent. Sneaking off an edge hangs from it.
- **Noise**: every other action carries its own distance; see the table below.
- **Ledges**: jump at one and push toward it to catch it, or hold down and walk or run off an edge to
  climb down into a hang. You stay there with nothing held. Jump or up pulls you up, down lets go.
  Down while pushing toward the wall climbs down it.
  Jump while pushing away from the wall leaps off, and dash always dashes away from it.
- **Dashing** covers 2.5 tiles in 0.18 s, with a 0.5 s rest between dashes. In the air it
  flies level, once per jump; catching a ledge or wall gives it back. It
  gives no protection: anything that touches you still hits. It costs no stamina and makes noise.
- **Blocking** (hold) stops hits from the front. You walk at under a third of running speed, still
  facing the way you raised it. Each point of damage stopped costs a third of the stamina bar,
  and stamina does not come back while the block is up.
- **Broken block**: a hit you lack the stamina for does no damage itself. A little short staggers you for
  0.7 s. Short by 30% of the bar or more collapses you: flat on the ground for 1.3 s, open to hits.
- **Perfect block**: raise it within 0.1 s before the hit and it costs nothing, even on an empty bar.
  It throws the enemy back as far as a parry does and ends its attack, but the enemy recovers in 0.3 s.
  The block must have been down for 0.25 s first, so tapping it does not work.
- **Parry**: swing so your blade meets an enemy's attack within 0.1 s of it starting to hit. Nobody is
  hurt, and the enemy stands open for 1 s, against 0.3 s for a perfect block. A dash can also cut the
  parrying swing short, with no wait after an earlier dash. A leaping wolf can be parried at any point in the air.
- **Climbing**: jump and push into a wall to grab it as you start to fall. Keep pushing to hold still, add up or down
  to climb, stop pushing to let go. At the top you hang; press up again to pull up.
  Jump kicks off the wall for 40% of the bar (Space; W climbs). It still works 0.1 s after you push away.
- **Jump slam**: down and attack in the air. You drop fast and do 2 damage to what is under or beside you,
  10 to an enemy with no mark. It is the loudest thing you can do, and holds you for 0.3 s after landing.
- **Stamina** shows beside you while it is not full. A full bar lasts 1.5 s climbing (3 tiles), 3 s
  holding still on a wall or 12 s on a ledge. It refills in 1 s, only on the ground. Empty means you fall.
  Jumping from the ground or a ledge costs none.
- **Enemies patrol** and rest at each end. **?** means one heard something: it goes to look, then
  gives up after about 4 s. **!** means it saw you, and it moves 0.3 s later. They see in a cone
  in front of them, not through walls, and the cone widens and reaches farther once they are after
  you. They hear in a circle, through walls.
  Out of sight, they search where they last saw you.
- **Bodies block.** You and an enemy can't stand inside each other: walking, dashing or pouncing
  into one stops there, and landing on one slides you off. Jumping over is fine.
- **Sneak attack**: a hit on an enemy with no mark does 3 damage instead of 1.
- **Goblins** (2 health) walk at you and rip their daggers upward when close.
- **Sleeping**: now and then a calm goblin dozes off on its feet for 8 to 16 s, with a skull in its snore
  bubble. It sees nothing. Only noise of 5 tiles or more (a running step upward) wakes it, and only within
  0.4 of the usual distance. Woken by noise, it takes 0.8 s before it looks. A hit wakes it at once,
  and counts as a sneak attack. Wolves don't sleep.
- **Sound**: music, cave ambience and effects. M, or the button top right, mutes.
- **Wolves** (3 health) run you down, bite when close and pounce in a long arc from farther off. Both wind up
  first (0.36 s for a bite, 0.58 s for a pounce) and leave the wolf open afterwards (0.35 s and 0.5 s).
  Back away from a bite; move out from under a pounce or dash beneath it. It lands in front of you, never on you.
- Falling to zero hearts restarts the hall.

## How far noise carries

| Action | Tiles |
|---|---|
| Sneak, hang, hold still on a wall | silent |
| Climb, catch a ledge, pull up | 2.5 |
| Jump, leap off a wall | 4 |
| Sword swing that misses | 4.5 |
| Running step | 5.5 |
| Dash, perfect block | 6 |
| Landing from two tiles or more | 7 |
| Sword hit | 7.5 |
| Block | 8 |
| Parry | 9 |
| Broken block | 10 |
| Jump slam | 12 |

## Controls

| Action | Keyboard / mouse | Gamepad |
|---|---|---|
| Move | A / D, arrows | Left stick |
| Jump | Space, W | A |
| Walk (sneak) | Shift, held | Left shoulder |
| Climb, pull up | W, up arrow | Left stick or D-pad up |
| Hang off an edge, climb down, let go | S, down arrow | Left stick or D-pad down |
| Attack, parry | J, left click | X |
| Block | K, right click, held | Right shoulder |
| Dash | L, C | B |
| Jump slam | Down + attack in the air | Down + X in the air |
| Restart | R | Start |
| Show sound and enemy sight | V, F3 or the button top right | |
| Mute | M or the button top right | |

In the F3 view, blue rings are your noises: an enemy hears one that reaches the dot at its feet.
Colored areas are what enemies see: green calm, yellow suspicious, red alert. You are seen when the
dot on your chest is inside one. No rings means you are silent. A sleeper's dot is violet, and it wakes
when a ring's violet inner circle reaches it.

## Not built yet

Hobgoblin, slime, turtle, bat, flying eye, Deep One and Grave Warden have art but no behaviour.
The other six heroes have art but cannot be chosen, and only the
warrior has move animations. No hurt or death frames.
