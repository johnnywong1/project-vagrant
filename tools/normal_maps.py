#!/usr/bin/env python3
"""Writes a normal map for every lit sprite, tile and prop into art/normals/, under the same file name.
A normal map tells the lights which way each pixel faces, so a lantern lights the side turned to it.

    python tools/normal_maps.py            # after any change to a PNG in art/; export_art.py runs it too

It only reads the finished art. Inked lines and outlines count as grooves and everything between them
swells up, in one or two hard steps so the light stays as blocky as the drawing.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "art" / "normals"
FOLDERS = ("characters", "enemies", "zone", "village")
UNLIT = ("far_", "fg_", "palette", "mist", "crow", "grass_tufts")
DARK = 22       # brightness below this is ink


def lum(c):
    return c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11


def distance(solid, w, h, cap, wrap):
    """How many pixels each solid pixel is from the nearest hole, up to cap."""
    d = [cap if s else 0 for s in solid]
    for step in range(1, cap):
        before = d[:]
        for i, v in enumerate(before):
            if v < cap:
                continue
            x, y = i % w, i // w
            for u, t in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if wrap:
                    u, t = u % w, t % h
                elif not (0 <= u < w and 0 <= t < h):
                    continue
                if before[t * w + u] == step - 1:
                    d[i] = step
                    break
    return d


def normal_map(im, body, wrap):
    """body: also round the whole silhouette, for characters."""
    w, h = im.size
    px = list(im.convert("RGBA").getdata())
    height = [float(v) for v in distance([c[3] == 255 and lum(c) >= DARK for c in px], w, h, 3, wrap)]
    if body:
        height = [a * 0.6 + b for a, b in zip(height, distance([c[3] == 255 for c in px], w, h, 7, wrap))]
    out = []
    for i, c in enumerate(px):
        if not c[3]:
            out.append((128, 128, 255, 0))
            continue
        x, y = i % w, i // w
        at = (lambda u, t: height[(t % h) * w + u % w]) if wrap else \
            (lambda u, t: height[min(h - 1, max(0, t)) * w + min(w - 1, max(0, u))])
        nx = (at(x - 1, y) - at(x + 1, y)) * 0.45
        up = (at(x, y + 1) - at(x, y - 1)) * 0.45
        n = (nx * nx + up * up + 1) ** 0.5
        out.append(tuple(round((v / n * 0.5 + 0.5) * 255) for v in (nx, up, 1)) + (255,))
    done = Image.new("RGBA", im.size)
    done.putdata(out)
    return done


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    count = 0
    for folder in FOLDERS:
        for path in sorted((ROOT / "art" / folder).glob("*.png")):
            if path.name.startswith(UNLIT) or path.stem.endswith("_glow"):
                continue
            wrap = path.stem.endswith(("_64", "_128"))
            normal_map(Image.open(path), folder in ("characters", "enemies"), wrap).save(OUT / path.name)
            count += 1
    print(f"{count} normal maps written to art/normals/")


if __name__ == "__main__":
    build()
