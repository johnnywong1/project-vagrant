#!/usr/bin/env python3
"""Regenerates every sprite sheet, tile and prop from the style scripts into art/, plus art/sprites.json.

    pip install pillow
    python tools/export_art.py
"""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
GEN = ROOT / ".claude" / "skills" / "grim-pixel-style" / "scripts"
sys.path.insert(0, str(GEN))
from ink import ink_sheet
HEROES = ["warrior", "rogue", "wizard", "base", "hood", "coif", "crow"]
ENEMIES = ["goblin", "hobgoblin", "slime", "wolf", "wolf_grey", "mecha_wolf", "turtle", "bat", "flying_eye", "deep_one", "grave_warden", "crawler"]
# frame size of each sheet; every sheet has one animation per row
FRAME = {"goblin": (56, 40), "hobgoblin": (100, 76), "slime": (64, 40), "wolf": (80, 56), "wolf_grey": (80, 56),
         "mecha_wolf": (88, 56), "turtle": (76, 44), "bat": (64, 48), "flying_eye": (80, 48), "deep_one": (100, 76),
         "grave_warden": (112, 92)}
TIMING = {"idle": [200] * 4, "walk": [120] * 4, "attack": [240, 60, 140, 180]}
WOLF_ROWS = [("idle", [260, 220, 260, 220]), ("run", [90] * 4), ("bite", [120, 240, 60, 90, 150, 200]),
             ("pounce", [140, 200, 240, 70, 90, 130, 80, 150, 170, 180])]

def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GRIM_OUT=tmp + os.sep)
        for script in ("rig.py", "enemies.py"):
            subprocess.run([sys.executable, str(GEN / script)], check=True, env=env, cwd=GEN)
        shutil.rmtree(GEN / "__pycache__", ignore_errors=True)
        import wolf_art
        wolf_art.export(tmp + os.sep)  # over the older wolf that enemies.py drew
        manifest = {}
        for name in HEROES + ENEMIES:
            folder = "characters" if name in HEROES else "enemies"
            path = ROOT / "art" / folder / f"{name}.png"
            w, h = FRAME.get(name, (60, 40))
            sheet = ink_sheet(Image.open(Path(tmp) / f"{name}_sheet.png").convert("RGBA"), w, h)
            rows = WOLF_ROWS if name.startswith("wolf") else list(TIMING.items())
            looping = {"idle", "walk", "run"}
            if name == "warrior":  # its move animations go in the rows underneath
                os.environ["GRIM_OUT"] = tmp + os.sep
                import moves
                extra = moves.build()
                wide = max(4, max(len(frames) for _, frames, _, _ in extra))
                full = Image.new("RGBA", (w * wide, h * (len(rows) + len(extra))))
                full.paste(sheet, (0, 0))
                for r, (anim, frames, ms, loop) in enumerate(extra, len(rows)):
                    for c, frame in enumerate(frames):
                        full.paste(frame, (c * w, r * h))
                    rows.append((anim, ms))
                    looping |= {anim} if loop else set()
                sheet = full
            sheet.save(path)
            solid = sheet.crop((0, 0, w, h)).getchannel("A").point(lambda a: 255 if a == 255 else 0).getbbox()
            # stand on the feet: centre x on the lowest rows (flyers use their whole body)
            foot = solid if name in ("bat", "flying_eye") else (
                sheet.crop((0, solid[3] - 5, w, solid[3])).getchannel("A").point(lambda a: 255 if a == 255 else 0).getbbox())
            manifest[name] = {
                "file": f"res://art/{folder}/{name}.png", "frame": [w, h],
                # the ground point inside a frame: the sprite is placed so this sits on the actor's feet
                "anchor": [(foot[0] + foot[2]) // 2, solid[3]],
                "anims": {anim: {"row": r, "ms": ms, "loop": anim in looping}
                          for r, (anim, ms) in enumerate(rows)},
            }
        motion = json.loads((Path(tmp) / "wolf_motion.json").read_text())["attack_motion"]
        for name in ("wolf", "wolf_grey"):
            manifest[name]["motion"] = motion
        zone = ROOT / "art" / "zone"
        zone.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, str(GEN / "zone.py")], check=True, env=dict(os.environ, GRIM_OUT=str(zone) + os.sep), cwd=GEN)
        shutil.rmtree(GEN / "__pycache__", ignore_errors=True)
    (ROOT / "art" / "sprites.json").write_text(json.dumps(manifest, indent=1) + "\n")
    import normal_maps, village_art
    village_art.build(ROOT / "art" / "village")
    normal_maps.build()
    print(f"{len(manifest)} sprite sheets written to art/")
    return 0

if __name__ == "__main__":
    sys.exit(main())
