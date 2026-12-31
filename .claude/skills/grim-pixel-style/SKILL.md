---
name: grim-pixel-style
description: Make pixel art in this game's grim dark style. Use for any new or changed character, NPC, enemy, weapon, armor, tile, platform, prop or zone, even if the request does not mention style.
---

# Grim pixel style

`reference.gif` is the ONLY style reference for characters. View it first. Anything that
looks stiff, upright, front-on or flat-shaded next to it is wrong: redo it.

## Characters
- Build every humanoid with `scripts/rig.py`: add a `SPEC` entry and a headgear grid. Never draw a
  separate standing sprite.
- 60x40 frame, side view facing right, soles at y=35.
- Big head or headgear (about 14 wide), stubby legs, crouched weight, gear trailing behind.
- Heads are NEVER detached. Every head sits on a neck drawn as one shape with the torso;
  `joined()` in `rig.py` stops the build if a head barely touches the body. Never remove this check.
  Call it for new enemies too, then look at every frame.
- Head tilts slightly forward and down, like the rogue's. Set `tilt` in `SPEC` if a head looks upright.
- Weapon swings from the rear hand. Shield or off-hand is always the top layer.
- Neighbouring pixels vary in shade and hue. Light from the upper right.
- `ink.py` finishes every sheet at export: speckle merged into clusters, near-black outline lit on the
  upper right, no grey halo. The generators still draw a rim; ink.py removes it.
- Leave room in the frame: no weapon, wing or cloak may touch the frame edge.
- Idle, walk and attack, 4 frames each. Attack: coil, lunge, impact, recover.
- Non-humanoids follow the same rules: big head, low heavy pose, parts that move (see `crawler_frame`).

## View and weapon grips
- Heroes: side view. Goblin, hobgoblin and larger armed enemies: turned three-quarter view so both
  shoulders, both legs and the weapon hand read clearly.
- A weapon is held in a closed fist drawn OVER the grip: pommel or handle end showing below or behind
  the fist, crossguard above it, business end coming out of the thumb side.
- The attack follows the grip. A low-held dagger rips upward; a raised club smashes down.
- Never let a weapon sit behind the body where the grip cannot be seen.

## Move animations (warrior only): `tools/moves.py`
- Each `add(name, frames, ms, loop)` there becomes a row under idle, walk and attack in `warrior.png`,
  listed by name in `art/sprites.json`. `export_art.py` builds it in; the game plays rows by name.
- A new pose needs both the row and a `play`/`_once` call in `player.gd`.
- Wall face is at x=27 and ledge top at y=20 in the frame.

## Enemies
`scripts/enemies.py`: goblin (human-sized), hobgoblin (about 2.3x the hero), both three-quarter view,
wolf, slime, deep thing. Heroes reuse `rig.py`; new beasts follow these functions.
Large surfaces use irregular patches, never repeating stripes.

## Large enemies and beasts: `scripts/brutes.py`
Wolf, hobgoblin, grave warden. This is the bar for detail on anything big.
- Paint deliberate light and shadow PLANES (muscle, plate, fold, fur clump). Grain is light; never
  let random mottling stand in for form.
- Grim, near-black base colours with small ember or bone accents.
- One strap, one pauldron, on the near shoulder. The far shoulder and arm sit behind the chest, darker.
- Canines need: erect triangular ears, long muzzle with a black nose, deep chest and tucked waist,
  a hock in the hind leg, a brush tail, and a head clearly separate from the back line.
- Eyes face the way the body faces: light pixel behind, dark pupil in front (`Art.eye`).
- Keep animal heads simple and small. Detail goes into silhouette and movement, not the face.
- Original designs: use references for mood and anatomy, never copy a known character.

## Wolf and other beasts: keep them SIMPLE (`tools/wolf_art.py`)
- One shaggy mass, small low head with almost no face (one eye pixel, nose, a fang or two),
  short thick legs, big J-shaped tail. Brown and grey colorways.
- It must sit beside the heroes: warm earthy colors, varied neighbouring pixels, stubby proportions.
  Always preview a new creature next to the warrior on the same ground line.
- Design lessons came from Duelyst's CC0 Spirit Wolf (github.com/open-duelyst/duelyst). Draw originals.
- Attacks: a lunging `bite` and a long arcing `pounce`, both drawn by `tools/wolf_art.py`, which replaces the older
  `scripts/wolf.py`. Movement per frame ends up under `motion` in `art/sprites.json`.
- `mecha_wolf` (the older detailed violet wolf) is reserved for a mechanical variant.
- If a head looks mechanical or mask-like, remove detail from it.

## Still in the old stiff look
Zone mockups have not been rebuilt. Do not use older zone images as references.

## Tiles
`scripts/zone.py` writes `art/zone`: 64x64 seamless materials (cut 4x4 into 16 px tiles), 16 edge overlays x 4
variants per material, backdrop and props. `scripts/tiles.py` is the old set, no longer exported.
`tools/village_art.py` draws houses, village props, parallax layers (as colour numbers) and foreground shapes.
After changing any picture run `python tools/normal_maps.py`, or lamps light the old shape.

## Run
`pip install pillow`, then `python tools/export_art.py` from the project folder.

## Check before delivering
View the new art beside the reference at the same scale. Check connected limbs, nothing clipped
at the frame edge, and no shimmer in the animation.
