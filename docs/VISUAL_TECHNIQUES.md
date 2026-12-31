# Visual techniques: what we found and what the game uses

Researched 2026-12-31 for Godot 4.8, the Compatibility renderer, 384x216, and the browser build.
"Tested" means tried in Godot 4.8 for this project. "Reported" means a source says so and we did not check.
Code is in `game/scenery/`, art generators are `tools/village_art.py` and `tools/normal_maps.py`.

## Parallax scrolling: used

- `Parallax2D` replaces the older ParallaxBackground and ParallaxLayer
  ([docs](https://docs.godotengine.org/en/stable/tutorials/2d/2d_parallax.html)).
- `scroll_scale` 0 sticks to the screen, 1 moves with the level, above 1 is nearer than the player.
  The village uses sky 0, clouds 0.05 (drifting), hills and castle 0.15, roofs 0.35, trees and sheds 0.6. The castle's back wall is 0.8.
- Farther layers get less contrast, less detail and a hue nearer the sky
  ([SLYNYRD](https://www.slynyrd.com/blog/2026/5/27/pixelblog-62-landscape-backgrounds)).
- Keep the layers on the main canvas and order them by `z_index`. Lights and `CanvasModulate` don't reach other CanvasLayers.
- Reported: a camera on a half pixel can shift things by 1 px ([issue 93712](https://github.com/godotengine/godot/issues/93712)).

## Foreground layers: used

- Nearly black shapes at 1.25: fences, reeds, boughs, crates, pillars, chains. List them under `front` in a level file.
- They fade to 30% while the player or an enemy is behind them, so nothing dangerous can hide there.
- We found no good source for the numbers 1.25 and 30%. They are guesses to tune by playing.

## Dynamic light and "pixel heat maps": used

- What was asked for as heat maps is most likely a **normal map**: a second picture that says which way each pixel faces, so a
  lamp lights the side turned to it. (A height map is the step before it: how far each pixel sticks out.)
- `tools/normal_maps.py` makes one for every sprite, tile and prop from the finished art. Ink lines count as grooves and the
  shapes between them swell up. Building height from outlines works better on pixel art than building it from
  brightness, and hand painting is better still ([study](https://ar5iv.labs.arxiv.org/html/2212.09692)).
- Tested: normal maps work through sprite frames, and mirroring a sprite with `flip_h` mirrors its light correctly. Green points up.
- Tested: **at most 16 lights reach one item**. The 17th is ignored. Keep big pictures split and lamps small.
- A map whose size no longer matches its sheet is ignored. Rerun the tool after changing a sheet.

## Shadows: used

- Tiles block lamps; characters block only the light on the walls behind, so they never darken themselves.
- Tested trap: an item only shows a shadow if its own `light_mask` also matches the light's `shadow_item_cull_mask`.
- Unfiltered shadows are the cheapest and suit pixel art
  ([docs](https://docs.godotengine.org/en/stable/tutorials/2d/2d_lights_and_shadows.html)).
- A small dark patch under the feet shows where a jump will land. That is drawn, not lit.

## Animated surroundings: used

- Wind: `sway.gdshader` slides one end of a sprite by whole pixels, 7 times a second. Grass, signs, banners, washing.
- Smoke, embers, leaves, fireflies and dust use CPUParticles2D. Users report trouble with GPUParticles2D in this renderer and
  the browser ([forum](https://forum.godotengine.org/t/gpuparticles-not-cached-after-first-run-in-web-build-shader-cache-is-enabled/137991)).
- Flames change brightness in hard steps from a short table, each lamp out of step with the next.
- Mist is two dithered strips. Crows peck, and fly off unless you sneak.
- Everything is created while the screen is still dark, because a browser can stutter the first time an effect is drawn.

## Palette swapping: used for the distance, not for characters

- The distant layers store colour numbers. `palette.gdshader` looks them up in `palette.png`, one row per time of day, so the
  village goes from dusk at the start to night at the gate. A new mood (dawn, ruined, burning) is one new row in `TIMES`.
- Houses reuse one drawing routine with different colour ramps, swapped when the art is generated.
- Left out for characters: their sheets hold many nearly equal colours, so a run-time swap would need them redrawn as numbers.
  For an enemy variant, let the generator write a second sheet, as it does for the grey wolf.

## Left out

- **Water reflections**, as in two of the reference pictures: they need a copy of the screen every frame, and there is no water yet.
- **Smooth, blurred light**: it fights the pixel look.
- **Whole-screen colour grading**: it would tint the hearts and buttons too, and the palette and ambient light already set the mood.
