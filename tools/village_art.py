#!/usr/bin/env python3
"""Draws the village zone into art/village/: houses and props, the parallax layers and the foreground.
export_art.py calls it; `python tools/village_art.py` redraws only the village.

- Houses and props use the ramps of zone.py and light from the upper right. A house also gets
  <name>_glow.png: its lit window panes only, which the game draws at full brightness.
- The street tiles (street_64, edges_street) go to art/zone with the other tiles.
- The distant layers (far_*.png) are INDEX sheets: the red channel is a colour number, looked up at run
  time in palette.png, one row per time of day (see game/shaders/palette.gdshader).
"""
import math, os, random, sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("GRIM_OUT", str(ROOT / "out") + os.sep)
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "grim-pixel-style" / "scripts"))
from zone import R, INK, edges, hx, stones, wood  # noqa: E402

R = dict(R)
R["plaster"] = hx("1d181b 372d2b 54453a 6f5c48 88745a 9f8c6b b6a681")
R["clay"] = hx("170e12 2a171b 432224 5e2f2a 7a4133 95583e b07850")
R["slate"] = hx("0f1017 1a1c26 272b37 363c48 485059 5f6868 7b8278")
R["straw"] = hx("191214 2f211b 4a3524 67502f 84693d a08750 bba66b")
R["leaf"] = hx("0d1214 151d1b 1f2a22 2d3b2a 405033 58683d 77814c")
R["cloth"] = hx("1b0f15 341820 55232a 7a3330 9a4a3a b56e4c c99a68")
PANE = hx("7a3a1e b8642a e09a40 f6cf74")


def new(w, h):
    return Image.new("RGBA", (w, h))


def put(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((int(x), int(y)), tuple(c[:3]) + (255,))


def box(im, x0, y0, x1, y1, c):
    ImageDraw.Draw(im).rectangle((x0, y0, x1 - 1, y1 - 1), fill=tuple(c) + (255,))


def fill(im, tex, mask):
    """Paints a seamless texture through a mask given as f(x, y) -> bool."""
    for y in range(im.height):
        for x in range(im.width):
            if mask(x, y):
                im.putpixel((x, y), tex.getpixel((x % tex.width, y % tex.height))[:3] + (255,))


def shade(im, x0, y0, x1, y1, k):
    """Darkens an area, for the shadow under an eave or a jetty."""
    for y in range(max(0, y0), min(im.height, y1)):
        for x in range(max(0, x0), min(im.width, x1)):
            c = im.getpixel((x, y))
            if c[3]:
                im.putpixel((x, y), tuple(int(v * k) for v in c[:3]) + (255,))


def beam(im, x0, y0, x1, y1, r, k=3):
    """A squared timber: inked all round, lit on top and right, with a few long grain strokes."""
    w = R["wood"]
    box(im, x0 - 1, y0 - 1, x1 + 1, y1 + 1, INK)
    box(im, x0, y0, x1, y1, w[k])
    tall = y1 - y0 > x1 - x0
    for y in range(y0, y1):
        put(im, x1 - 1, y, w[k + 1])
        if tall and x1 - x0 > 2:
            put(im, x0, y, w[k - 1])
    for x in range(x0, x1):
        put(im, x, y0, w[k + 1])
    for _ in range(max(1, (x1 - x0 + y1 - y0) // 10)):
        x, y = r.randrange(x0, x1), r.randrange(y0, y1)
        for t in range(r.randrange(3, 8)):
            q = (x, y + t) if tall else (x + t, y)
            if x0 <= q[0] < x1 and y0 <= q[1] < y1:
                put(im, *q, w[k - 1])


def brace(im, a, b, r, k=3, thick=3):
    """A slanted timber."""
    w = R["wood"]
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
    for t in range(n + 1):
        x, y = a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n
        for i in range(-1, thick + 1):
            c = INK if i in (-1, thick) else w[k + 1] if i == thick - 1 else w[k]
            put(im, round(x) + i, round(y), c)


def roof_tiles(ramp, seed, S=64, row=6):
    """Seamless courses of round-ended clay or slate tiles, some slipped, some mossy."""
    r = random.Random(seed)
    im = Image.new("RGB", (S, S + 2), INK)
    H = (S + 2) // row
    im = Image.new("RGB", (S, H * row), INK)
    for n in range(H):
        for i in range(8):
            x0 = (i * 8 + (n % 2) * 4) % S
            k = r.choice([2, 3, 3, 3, 4])
            slip = 1 if r.random() < 0.12 else 0
            ramp_ = "leaf" if r.random() < 0.07 else ramp
            for x in range(7):
                low = row - 1 - (1 if x in (0, 6) else 0)
                for y in range(low + slip):
                    c = k + (1 if x >= 5 else 0) - (1 if x == 0 or y == 0 else 0) + (1 if y == low - 1 and x > 1 else 0)
                    im.putpixel(((x0 + x) % S, (n * row + y) % (H * row)), R[ramp_][max(1, min(6, c))])
    return im


def thatch(seed, S=64):
    r = random.Random(seed)
    im = Image.new("RGB", (S, 60), R["straw"][3])
    for n in range(4):                       # thick courses with a ragged, inked lower edge
        for x in range(S):
            end = 14 - (x * 7 + n * 3) % 3 - (1 if r.random() < 0.3 else 0)
            tone = r.choice([-1, 0, 0, 1])
            for y in range(15):
                k = 5 - y // 4 + tone
                c = INK if y == end + 1 else R["straw"][1] if y > end else R["straw"][max(1, min(6, k))]
                im.putpixel((x, n * 15 + y), c)
    return im


def ruined(tex, seed, ramp="plaster", spots=5):
    """Plaster: a flat coat with stains, cracks and places where it has fallen off the laths."""
    r = random.Random(seed)
    S = 64
    im = Image.new("RGB", (S, S), R[ramp][4])
    for _ in range(26):
        cx, cy, w, h, k = r.randrange(S), r.randrange(S), r.uniform(3, 9), r.uniform(2, 5), r.choice([3, 3, 3, 5])
        for x in range(int(-w), int(w) + 1):
            for y in range(int(-h), int(h) + 1):
                if (x / w) ** 2 + (y / h) ** 2 <= 1:
                    im.putpixel(((cx + x) % S, (cy + y) % S), R[ramp][k])
    for _ in range(spots):
        cx, cy, w, h = r.randrange(S), r.randrange(S), r.uniform(3, 7), r.uniform(2, 5)
        for x in range(int(-w) - 1, int(w) + 2):
            for y in range(int(-h) - 1, int(h) + 2):
                d = (x / w) ** 2 + (y / h) ** 2 + ((x * 5 + y * 3) % 4) * 0.08
                q = ((cx + x) % S, (cy + y) % S)
                if d < 1:
                    im.putpixel(q, tex.getpixel((q[0] % tex.width, q[1] % tex.height)))
                elif d < 1.4:
                    im.putpixel(q, R[ramp][2])
    for _ in range(4):
        x, y = r.randrange(S), r.randrange(S)
        for _ in range(r.randrange(6, 14)):
            im.putpixel((x % S, y % S), R[ramp][2])
            y += 1
            x += r.choice([-1, 0, 1])
    return im


ROUGH = stones("stone", 64, 7, 7, 13, 77, cracks=0.2)
WARM = stones("ember", 64, 7, 8, 14, 41, cracks=0.2)
PLANK = wood(64, 19)


def window(im, glow, x, y, w, h, r, lit=True, shutters=False, sill=True):
    W = R["wood"]
    if shutters:
        for sx in (x - 7, x + w + 2):
            box(im, sx - 1, y - 1, sx + 6, y + h + 1, INK)
            for i in range(5):
                for j in range(h):
                    put(im, sx + i, y + j, W[2 if i in (0, 2) or j % 6 == 5 else 4 if i == 4 else 3])
    box(im, x - 2, y - 2, x + w + 2, y + h + 2, INK)
    box(im, x - 1, y - 1, x + w + 1, y + h + 1, W[4])
    box(im, x, y, x + w, y + h, INK)
    for j in range(h):
        for i in range(w):
            if (i + 1) % 5 == 0 or (j + 1) % 6 == 0:
                continue
            if lit:
                d = abs(i - w / 2) / w + (1 - j / h) * 0.7
                c = PANE[3 if d < 0.3 else 2 if d < 0.62 else 1 if d < 0.95 else 0]
                if r.random() < 0.06:
                    c = PANE[1]
                put(im, x + i, y + j, c)
                put(glow, x + i, y + j, c)
            else:
                put(im, x + i, y + j, R["slate"][1 if (i + j) % 7 else 3])
    if sill:
        box(im, x - 3, y + h + 1, x + w + 3, y + h + 4, INK)
        box(im, x - 2, y + h + 2, x + w + 2, y + h + 3, W[5])


def door(im, cx, base, w, h, r, stone="stone", arch=True):
    """An arched plank door with cut stones around it and a step below."""
    s, W, rad = R[stone], R["wood"], w / 2
    for y in range(base - h - 5, base):
        for x in range(cx - w // 2 - 5, cx + w // 2 + 6):
            dx, top = x + 0.5 - cx, base - h + rad
            d = math.hypot(dx, y - top) if y < top and arch else abs(dx)
            if d < rad:
                k = 3 - (1 if (x - cx) % 5 == 0 else 0) + (1 if (x - cx) % 5 == 4 else 0)
                c = INK if (x - cx) % 5 == 0 else W[k - (1 if d > rad - 2 else 0)]
                put(im, x, y, c)
            elif d < rad + 1:
                put(im, x, y, INK)
            elif d < rad + 5:
                a = math.degrees(math.atan2(top - y, dx)) if y < top else y * 3.2
                joint = int(a // 24) != int((a + 5) // 24) if y < top else (y - base) % 8 == 0
                put(im, x, y, INK if joint else s[5 if dx > 0 else 3])
    for yy in (base - h + int(rad) + 1, base - 9):       # iron straps
        for x in range(cx - w // 2 + 1, cx + w // 2 - 2):
            put(im, x, yy, s[4])
            put(im, x, yy + 1, INK)
    put(im, cx + w // 2 - 4, base - h // 2, (190, 140, 70))


def ivy(im, x, y, n, r, down=True):
    """Ivy crawling over whatever is already drawn, in clumps that are lit on top."""
    L = R["leaf"]
    for _ in range(n):
        for i, j, k in ((0, 0, 4), (1, 0, 5), (-1, 0, 3), (0, 1, 3), (1, 1, 3), (0, -1, 5), (-1, 1, 1), (2, 1, 1), (0, 2, 1)):
            q = (x + i, y + j)
            if 0 <= q[0] < im.width and 0 <= q[1] < im.height and im.getpixel(q)[3]:
                put(im, *q, L[k])
        x += r.choice([-3, -2, -1, 1, 2, 3])
        y += r.choice([-1, 1, 2, 3]) if down else r.choice([-3, -2, -1, 1])


def outline(im):
    src = im.copy()
    a = src.load()
    for y in range(im.height):
        for x in range(im.width):
            if not a[x, y][3] and any(0 <= u < im.width and 0 <= v < im.height and a[u, v][3]
                                      for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
                im.putpixel((x, y), INK + (255,))
    return im


ROOFS = {"clay": roof_tiles("clay", 3), "slate": roof_tiles("slate", 5), "straw": thatch(8)}


def house(w, wall, upper, roof_h, roof, seed, gable=True, chimney=True, lit=(1, 1, 1), stone=ROUGH, stone_name="stone",
          shutters=False, door_at=0.3, jetty=4, ivy_at=()):
    """Front view: stone ground floor, timbered upper floor on a jetty, then a gable or a long roof."""
    r = random.Random(seed)
    m = 12                                             # room for eaves
    W, H = w + m * 2, roof_h + upper + wall + 14
    im, glow = new(W, H), new(W, H)
    base, top_wall = H - 1, H - 1 - wall
    top_upper = top_wall - upper
    coat = ruined(stone, seed)
    x0, x1 = m, m + w
    if chimney:
        cx = x0 + int(w * 0.72)
        fill(im, stone, lambda x, y: cx <= x < cx + 13 and 3 <= y < top_upper)
        box(im, cx - 2, 2, cx + 15, 6, R[stone_name][4])
        box(im, cx - 2, 5, cx + 15, 6, INK)
        shade(im, cx, 6, cx + 5, top_upper, 0.7)
    # ground floor
    fill(im, stone, lambda x, y: x0 <= x < x1 and top_wall <= y < base)
    d = x0 + int(w * door_at)
    door(im, d, base, 18, 30, r, stone_name)
    left = [x for x in range(x0 + 14, x1 - 22, 28) if abs(x + 7 - d) > 24]
    for i, x in enumerate(left):
        window(im, glow, x, base - 27, 14, 13, r, lit=bool(lit[i % len(lit)]))
    # upper floor
    u0, u1 = x0 - jetty, x1 + jetty
    if upper:
        fill(im, coat, lambda x, y: u0 <= x < u1 and top_upper <= y < top_wall)
        n = max(2, round((u1 - u0) / 30))
        step = (u1 - u0 - 4) / n
        for i in range(n):
            a, b = int(u0 + 2 + i * step), int(u0 + 2 + (i + 1) * step)
            if i % 2 == (seed % 2):
                window(im, glow, (a + b) // 2 - 6, top_upper + 9, 14, 17, r, lit=bool(lit[(i + 1) % len(lit)]), shutters=shutters)
            else:
                brace(im, (a + 3, top_wall - 3), (b - 4, top_upper + 5), r)
                if seed % 3 == 0:
                    brace(im, (a + 3, top_upper + 5), (b - 4, top_wall - 3), r)
        for i in range(n + 1):
            x = int(u0 + i * step)
            beam(im, x, top_upper, x + 4, top_wall, r)
        beam(im, u0, top_wall - 4, u1, top_wall, r)
        for x in range(u0 + 6, u1 - 4, 11):            # joist ends under the jetty
            box(im, x - 1, top_wall, x + 4, top_wall + 4, INK)
            box(im, x, top_wall, x + 3, top_wall + 3, R["wood"][4])
        shade(im, x0, top_wall + 1, x1, top_wall + 7, 0.62)
        beam(im, u0, top_upper, u1, top_upper + 3, r)
    # roof
    tex = ROOFS[roof]
    ry = top_upper + 2
    if gable:
        cx, half = (u0 + u1) / 2, (u1 - u0) / 2 + 6
        peak = ry - roof_h
        slope = roof_h / half
        inside = lambda x, y: y < ry and y > peak + abs(x + 0.5 - cx) * slope + 6
        fill(im, PLANK if seed % 2 else coat, lambda x, y: inside(x, y))
        if seed % 2 == 0:                               # timber web in the gable
            for off in (-half * 0.45, 0, half * 0.45):
                xx = int(cx + off)
                yy = int(peak + abs(off) * slope + 8)
                beam(im, xx - 1, yy, xx + 2, ry - 1, r)
            yy = int(peak + roof_h * 0.55)
            hw = int(half * 0.55) - 7
            beam(im, int(cx) - hw, yy, int(cx) + hw, yy + 3, r)
        if roof_h > 40:
            window(im, glow, int(cx) - 5, int(ry - 21), 10, 12, r, lit=bool(lit[-1]), sill=False)
        shade(im, 0, int(peak), W, ry, 0.88)
        for y in range(max(0, int(peak) - 2), ry + 6):  # roof edge seen from the front, thick and tiled
            for x in range(W):
                e = y - (peak + abs(x + 0.5 - cx) * slope)
                if -1 <= e < 8 and abs(x + 0.5 - cx) <= half + 1:
                    k = 5 if e < 1 else 4 if e < 3 else 3 if e < 5 else 1
                    if x < cx:
                        k -= 1
                    ramp = R[roof]
                    c = INK if e < 0 or e >= 7 or (int(abs(x - cx)) % 7 == 0 and e < 5) else ramp[max(1, k)]
                    put(im, x, y, c)
    else:
        lean = 0.35
        y0 = ry - roof_h
        fill(im, tex, lambda x, y: y0 <= y < ry + 5 and u0 - 7 + (ry - y) * lean <= x < u1 + 7 - (ry - y) * lean
             and y < ry + 5 - ((x * 7) % 3 if roof == "straw" else 0))
        for x in range(W):                              # lit ridge
            if u0 - 7 + roof_h * lean <= x < u1 + 7 - roof_h * lean:
                put(im, x, y0, R[roof][6 if x % 9 else 4])
                put(im, x, y0 + 1, R[roof][5])
                put(im, x, y0 + 2, INK)
        shade(im, u0, ry + 5, u1, ry + 10, 0.55)
        shade(im, 0, y0, W // 3, ry + 5, 0.86)
    for ax, ay, n in ivy_at:
        ivy(im, x0 + ax, base - ay, n, r)
    return outline(im), glow


def ascii_art(rows, key):
    rows = rows.strip("\n").split("\n")
    im = new(max(map(len, rows)) + 2, len(rows) + 2)
    for y, line in enumerate(rows):
        for x, ch in enumerate(line):
            if ch in key:
                put(im, x + 1, y + 1, key[ch])
    return outline(im)


def crate():
    r = random.Random(2)
    im = new(16, 16)
    W = R["wood"]
    box(im, 0, 0, 16, 16, INK)
    for n in range(3):
        for x in range(1, 15):
            for y in range(4):
                put(im, x, 1 + n * 5 + y, W[4 if y == 0 else 3 if y < 3 else 2])
    brace(im, (3, 13), (11, 2), r, 4, 2)
    for x in (1, 13):
        for y in range(1, 15):
            put(im, x, y, W[5 if x > 8 else 4])
            put(im, x + (1 if x < 8 else 0), y, W[4])
    box(im, 0, 0, 16, 1, W[6])
    for q in ((2, 2), (13, 2), (2, 13), (13, 13)):
        put(im, *q, R["stone"][5])
    box(im, 0, 15, 16, 16, INK)
    return im


def barrel():
    im = new(16, 21)
    W, s = R["wood"], R["stone"]
    for y in range(1, 20):
        half = 5.4 + 1.8 * math.sin((y - 1) / 18 * math.pi)
        for x in range(16):
            d = x + 0.5 - 8
            if abs(d) < half:
                k = 2 if d < -3.5 else 3 if d < 0 else 5 if 2 < d < 4.5 else 4
                put(im, x, y, W[k - (1 if x % 3 == 0 else 0)])
                if y in (4, 5, 14, 15):
                    put(im, x, y, s[max(1, k - (1 if y % 2 else 0))])
    for x in range(4, 12):
        put(im, x, 1, W[6])
    return outline(im)


def well():
    im = new(44, 56)
    r = random.Random(4)
    beam(im, 7, 14, 10, 42, r)
    beam(im, 34, 14, 37, 42, r)
    beam(im, 9, 22, 35, 24, r)
    for y in range(24, 33):
        put(im, 22, y, R["straw"][4])
    fill(im, PLANK, lambda x, y: 18 <= x < 27 and 32 <= y < 38)
    fill(im, WARM, lambda x, y: 4 <= x < 40 and 40 <= y < 55)
    box(im, 2, 38, 42, 42, INK)
    box(im, 3, 39, 41, 41, R["ember"][5])
    fill(im, ROOFS["clay"], lambda x, y: 2 <= y < 15 and abs(x - 21.5) < 8 + (y - 2) * 1.05)
    shade(im, 4, 42, 12, 55, 0.7)
    return outline(im)


def stall(ramp, seed):
    im = new(64, 50)
    r = random.Random(seed)
    for x in (5, 56):
        beam(im, x, 10, x + 3, 49, r)
    fill(im, PLANK, lambda x, y: 4 <= x < 60 and 32 <= y < 49)
    box(im, 2, 29, 62, 33, INK)
    box(im, 3, 30, 61, 32, R["wood"][5])
    for i in range(9):                                 # produce heaped on the counter
        cx, k = 9 + i * 5 + r.randrange(2), r.choice(["cloth", "straw", "leaf"])
        for x in range(-3, 4):
            for y in range(-3, 1):
                if x * x + y * y * 1.6 <= 9:
                    put(im, cx + x, 29 + y, R[k][5 if x > 0 and y < -1 else 3 if x > -2 else 2])
    for y in range(1, 17):                             # striped awning with a scalloped hem
        for x in range(64):
            hem = 13 + (2 if (x % 8) in (2, 3, 4, 5) else 0 if x % 8 in (0, 7) else 1)
            if 5 - y * 0.4 <= x < 59 + y * 0.4 and y < hem:
                a = (x // 8) % 2
                rp = R[ramp] if a else R["plaster"]
                put(im, x, y, rp[(4 if a else 4) - (1 if y > 10 else 0) + (1 if y < 3 else 0)])
    shade(im, 5, 16, 59, 22, 0.6)
    return outline(im)


def cart():
    im = new(58, 36)
    r = random.Random(6)
    for i in range(60):                                # hay
        x, h = r.randrange(8, 44), r.randrange(4, 12)
        for y in range(h):
            put(im, x + (y // 4) * r.choice([0, 1]), 16 - y, R["straw"][min(6, 2 + y // 3 + (x > 26))])
    fill(im, PLANK, lambda x, y: 6 <= x < 46 and 15 <= y < 25)
    beam(im, 4, 14, 48, 16, r)
    beam(im, 44, 21, 57, 23, r)
    for cx in (15, 37):
        for y in range(18, 36):
            for x in range(cx - 9, cx + 10):
                d = math.hypot(x - cx, y - 27)
                if 6 < d <= 8:
                    put(im, x, y, R["wood"][5 if x > cx else 3])
                elif d <= 1.7:
                    put(im, x, y, R["stone"][5])
                elif d <= 6 and (abs(x - cx) < 1 or abs(y - 27) < 1):
                    put(im, x, y, R["wood"][4])
    return outline(im)


def lamp_post():
    """The lantern hangs from the arm at x=16, y=8."""
    im = new(24, 62)
    r = random.Random(1)
    beam(im, 4, 6, 7, 61, r)
    beam(im, 2, 4, 20, 6, r)
    brace(im, (6, 16), (13, 7), r, 3, 2)
    return outline(im)


def lantern():
    key = {"i": R["stone"][3], "I": R["stone"][5], "a": PANE[1], "b": PANE[2], "c": PANE[3]}
    return ascii_art("...i...\n..iIi..\n.iiiIi.\n.iabbI.\n.ibccI.\n.ibccI.\n.iabbI.\n.iiiII.\n..iii..", key)


def sign(kind):
    """Swings from its two chains; the top row is the pivot."""
    im = new(24, 22)
    r = random.Random(3)
    for x in (4, 19):
        for y in range(5):
            put(im, x, y, R["stone"][5 if y % 2 else 3])
    box(im, 0, 5, 24, 21, INK)
    fill(im, PLANK, lambda x, y: 1 <= x < 23 and 6 <= y < 20)
    for x in range(1, 23):
        put(im, x, 6, R["wood"][6])
    c, d = R["straw"][6], R["straw"][4]
    shape = {"mug": ["..cccc..", ".cddddc.", ".dccccdd", ".dccccd.d", ".dccccd.d", ".dccccdd", ".dccccd.", "..dddd.."],
             "anvil": ["cccccccc.", "dccccccc.", ".ddcccd..", "...cc....", "...cc....", "..cccc...", ".dddddd.."],
             "loaf": ["..ccccc..", ".cdcdcdc.", "cccccccc.", "dcccccccd", ".ddddddd."]}[kind]
    for y, line in enumerate(shape):
        for x, ch in enumerate(line):
            if ch != ".":
                put(im, 8 + x, 9 + y, c if ch == "c" else d)
    return im


def banner(ramp):
    im = new(18, 44)
    r = random.Random(9)
    beam(im, 1, 1, 17, 3, r)
    for y in range(4, 43):
        for x in range(3, 15):
            if y < 42 - abs(x - 8.5) * 1.1 - (x * 5) % 3:
                k = 3 + (1 if x > 10 else 0) - (1 if x in (5, 9) else 0)
                put(im, x, y, R[ramp][k])
    for q in ((8, 14), (9, 14), (8, 15), (9, 15), (7, 17), (8, 17), (9, 17), (10, 17), (8, 18), (9, 18), (8, 19), (9, 19), (8, 20), (9, 20), (6, 13), (11, 13), (6, 14), (11, 14)):
        put(im, *q, R["straw"][5])
    return outline(im)


def laundry():
    im = new(70, 24)
    r = random.Random(12)
    for x in range(70):
        put(im, x, 1 + round(2.4 * math.sin(x / 69 * math.pi)), R["straw"][4])
    x = 6
    for w, h, ramp in ((12, 16, "plaster"), (9, 12, "cloth"), (14, 18, "slate"), (10, 13, "plaster")):
        for i in range(w):
            for y in range(3, 3 + h - (1 if (i * 3) % 5 == 0 else 0)):
                put(im, x + i, y, R[ramp][4 + (1 if i > w - 4 else 0) - (1 if i % 4 == 1 else 0)])
        x += w + 4
    return outline(im)


def scaffold(w, h):
    """Two legs and a cross under a plank walkway."""
    im = new(w, h)
    r = random.Random(w)
    if h > 40:
        brace(im, (7, h - 14), (w - 12, 6), r, 2, 2)
        brace(im, (7, 6), (w - 12, h - 14), r, 2, 2)
    for x in (2, w - 7):
        beam(im, x, 1, x + 5, h, r)
    beam(im, 1, 1, w - 1, 4, r, 2)
    return im


def ditch(w=48, h=64):
    """The earth at the back of a hole in the ground."""
    im = Image.open(ROOT / "art" / "zone" / "dirt_64.png").convert("RGBA").crop((0, 0, w, h))
    shade(im, 0, 0, w, h, 0.55)
    for x in range(w):
        for y in range(2 + (x * 5) % 3):
            put(im, x, y, R["moss"][2 if y else 3])
    return im


def bracket():
    im = new(18, 18)
    r = random.Random(1)
    brace(im, (1, 16), (13, 1), r, 3)
    beam(im, 1, 1, 17, 3, r)
    return im


def fence(w=64, h=24):
    im = new(w, h)
    r = random.Random(7)
    beam(im, 0, 9, w, 11, r, 3)
    beam(im, 0, 17, w, 19, r, 3)
    for x in range(3, w - 4, 9):
        top = r.randrange(1, 5)
        beam(im, x, top + 1, x + 4, h, r, 3)
        im.putpixel((x, top), (0, 0, 0, 0))
    return im


def grave(kind):
    im = new(16, 20)
    s = R["stone"]
    for y in range(20):
        for x in range(16):
            dx = x + 0.5 - 8
            solid = (abs(dx) < 5.5 and y > 6 - math.sqrt(max(0, 30 - dx * dx))) if kind == "slab" else \
                (abs(dx) < 1.8 and y > 0) or (abs(dx) < 6 and 5 <= y < 9)
            if solid and y > 0:
                put(im, x, y, s[5 if dx > 3 or y < 3 else 3 if dx < -2 else 4])
    for q in ((6, 9), (7, 9), (8, 9), (9, 9), (6, 12), (7, 12), (8, 12)):
        if kind == "slab":
            put(im, *q, s[1])
    for x in range(3, 13):
        if im.getpixel((x, 18))[3]:
            put(im, x, 19 - (x * 7) % 3, R["moss"][4])
    return outline(im)


def bare_tree(w, h, seed, ramp="wood", tone=2, leaves=0, art=None):
    """A gnarled tree grown by forking strokes. With art=(im, x, y, plot) it draws into something else."""
    r = random.Random(seed)
    im = new(w, h)
    tips = []

    def limb(x, y, a, n, t):
        while n > 0:
            for i in range(int(-t / 2) - 1, int(t / 2) + 2):
                edge = abs(i) > t / 2
                if not edge:
                    put(im, round(x) + i, round(y), R[ramp][min(6, tone + (2 if i > t / 4 else 0 if i > -t / 4 else -1))])
            x += math.cos(a)
            y += math.sin(a)
            a += r.uniform(-0.16, 0.16)
            n -= 1
            t = max(1, t * 0.985)
        return x, y, a, t

    def grow(x, y, a, n, t, deep):
        x, y, a, t = limb(x, y, a, n, t)
        tips.append((x, y))
        if deep:
            for s in (-1, 1) if r.random() < 0.85 else (r.choice([-1, 1]),):
                grow(x, y, a + s * r.uniform(0.3, 0.8), n * r.uniform(0.6, 0.85), t * 0.66, deep - 1)
    grow(w / 2, h - 1, -math.pi / 2 + r.uniform(-0.12, 0.12), h * 0.3, w / 11, 5)
    for x in range(-6, 7):                             # roots
        for y in range(max(0, 5 - abs(x))):
            put(im, w // 2 + x, h - 1 - y, R[ramp][tone if x < 2 else tone + 1])
    if leaves:
        for x, y in tips[2:]:
            for _ in range(leaves):
                cx, cy, rad = x + r.uniform(-9, 9), y + r.uniform(-7, 6), r.uniform(3, 6)
                for i in range(-6, 7):
                    for j in range(-6, 7):
                        d = math.hypot(i, j * 1.25) + ((i * 7 + j * 5) % 3) * 0.5
                        if d < rad:
                            k = 4 if i - j > 3 else 3 if i - j > -2 else 2
                            put(im, round(cx) + i, round(cy) + j, R["leaf"][k + (1 if (i * 3 + j * 5) % 11 == 0 else 0)])
    return outline(im)


def bush(w, h, seed, ramp="leaf"):
    r = random.Random(seed)
    im = new(w, h)
    for x in range(4, w - 4):                          # a solid middle, so the leaves never float
        for y in range(int(h - (h - 9 - h // 6) * math.sin(x / w * math.pi)), h):
            put(im, x, y, R[ramp][1])
    for _ in range(w // 2):
        cx = r.uniform(5, w - 5)
        cy = h - r.uniform(1, max(2, (h - 6) * math.sin(cx / w * math.pi)))
        rad = r.uniform(3, 5)
        for i in range(-5, 6):
            for j in range(-5, 6):
                if math.hypot(i, j * 1.2) + ((i * 7 + j * 5) % 3) * 0.4 < rad:
                    put(im, round(cx) + i, round(cy) + j, R[ramp][4 if i - j > 3 else 3 if i - j > -1 else 1])
    return outline(im)


def gatehouse():
    """The castle end of the village: a wall as high as the screen with an open, unlit gate at x 58 to 118 (centre 88)."""
    W, H = 190, 190
    im = new(W, H)
    big = stones("stone", 64, 6, 9, 15, 31)
    fill(im, big, lambda x, y: x >= 16 and y >= 26 or (x >= 10 and 14 <= y < 26 and (x // 12) % 2 == 0) or (10 <= x and 26 <= y < 34))
    fill(im, stones("stone", 64, 5, 10, 16, 8, mid=4), lambda x, y: 26 <= x < 42 and y > 60 or 134 <= x < 150 and y > 60)
    shade(im, 10, 34, W, 40, 0.55)
    shade(im, 42, 60, 46, H, 0.5)
    shade(im, 150, 60, 154, H, 0.5)
    shade(im, 16, 60, 26, H, 0.75)
    cx, rad = 88, 30
    for y in range(76, H):
        for x in range(cx - 40, cx + 41):
            top = 126
            d = math.hypot(x + 0.5 - cx, y - top) if y < top else abs(x + 0.5 - cx)
            if d < rad:
                c = (7, 6, 10) if d < rad - 6 else R["stone"][1]
                put(im, x, y, c)
                if y < 122 and x % 8 == 0:
                    put(im, x, y, R["stone"][4])
                    put(im, x + 1, y, INK)
                if y in (108, 116) and d < rad - 1:
                    put(im, x, y, R["stone"][3])
                if y in range(122, 126) and x % 8 in (0, 1) and y - 122 < 3:
                    put(im, x, y, R["stone"][5])
            elif d < rad + 1:
                put(im, x, y, INK)
            elif d < rad + 9:
                a = math.degrees(math.atan2(top - y, x + 0.5 - cx)) if y < top else 0
                joint = (int(a) % 18 < 2) if y < top else (y - top) % 12 == 0
                put(im, x, y, INK if joint else R["stone"][5 if x > cx else 4])
    for x in (64, 104):
        box(im, x, 52, x + 6, 70, INK)                  # arrow slits
        box(im, x + 5, 52, x + 6, 70, R["stone"][5])
    r = random.Random(5)
    for a, b, n in ((34, 40, 60), (140, 46, 70), (20, 100, 40), (170, 60, 50)):
        ivy(im, a, b, n, r)
    return outline(im)


def castle_door():
    """The way out of the castle, seen from inside: a stone arch, both leaves pushed open, and the night beyond.
    The opening is centred on x 23."""
    W, H, cx, rad = 46, 62, 23, 14
    im, glow = new(W, H), new(W, H)
    s, w = R["stone"], R["wood"]
    top = H - 34
    night = hx("0d1020 151a30 222a45 0a0b14 dc9a4c d8d4bc")
    for y in range(H):
        for x in range(W):
            dx = x + 0.5 - cx
            d = math.hypot(dx, y - top) if y < top else abs(dx)
            if d < rad:
                roof = 44 + abs(x - 27) * 0.7 if x > 17 else 47 + (x % 3 == 0)
                c = night[3] if y > roof or y > 54 else night[2] if y > 40 else night[1] if y > 30 else night[0]
                if math.hypot(x - 18, y - 25) < 3.2:
                    c = night[5]
                if x in (26, 28) and y in (49, 51):
                    c = night[4]
                put(im, x, y, c)
                put(glow, x, y, c)
            elif d < rad + 1:
                put(im, x, y, INK)
            elif d < rad + 7:
                a = math.degrees(math.atan2(top - y, dx)) if y < top else 0
                joint = int(a) % 24 < 3 if y < top else (y - top) % 9 == 0
                lit = 5 if d > rad + 5 or dx > 0 else 4
                put(im, x, y, INK if joint else s[lit])
    for x0, k in ((cx - rad, 2), (cx + rad - 5, 4)):     # the two leaves, seen nearly edge on
        for y in range(H):
            for x in range(x0, x0 + 5):
                d = math.hypot(x + 0.5 - cx, y - top) if y < top else abs(x + 0.5 - cx)
                if d < rad:
                    band = (y - top) in (2, 3, 22, 23)
                    inner = x == (x0 + 4 if x0 < cx else x0)
                    put(im, x, y, INK if inner else s[4] if band else w[k + (x % 2)])
                    glow.putpixel((x, y), (0, 0, 0, 0))
    for x in range(cx - rad - 7, cx + rad + 7):          # worn sill
        put(im, x, H - 2, s[5])
        put(im, x, H - 1, s[3])
        glow.putpixel((x, H - 2), (0, 0, 0, 0))
        glow.putpixel((x, H - 1), (0, 0, 0, 0))
    return outline(im), glow


# --- foreground: nearly black, only a thin lit edge, so it frames the view and never competes with it

def silhouette(im, lit=(46, 38, 50), dark=(12, 10, 16)):
    a = im.load()
    out = new(im.width, im.height)
    for y in range(im.height):
        for x in range(im.width):
            if a[x, y][3]:
                open_ = (y == 0 or not a[x, y - 1][3]) or (x + 1 < im.width and not a[x + 1, y][3])
                inner = sum(a[x, y][:3]) > 230 and (x + y) % 2 == 0
                out.putpixel((x, y), (lit if open_ else (20, 17, 25) if inner else dark) + (255,))
    return out


def reeds(w, h, seed):
    r = random.Random(seed)
    im = new(w, h)
    for _ in range(w // 2):
        x, n, lean = r.randrange(4, w - 4), r.randrange(h // 3, h), r.uniform(-0.25, 0.25)
        for t in range(n):
            for i in range(2 if t < n * 0.5 else 1):
                put(im, round(x + lean * t * t / h * 2) + i, h - 1 - t, (60, 60, 60))
    return im


def fg_pillar():
    """A column as high as the screen, close to the viewer."""
    im = new(30, 224)
    for y in range(224):
        cap = y < 16 or y > 200 or 104 <= y < 110
        half = 15 - (y % 4 == 3) if cap else 11
        for x in range(30):
            if abs(x - 14.5) < half:
                put(im, x, y, (90, 90, 90) if (x - 4) % 6 == 0 and not cap else (60, 60, 60))
    return im


def bough(w, h, seed):
    """Leaves hanging into the top of the screen."""
    r = random.Random(seed)
    im = new(w, h)
    for _ in range(w):
        cx = r.uniform(4, w - 4)
        cy = r.uniform(-4, (h - 8) * (0.35 + 0.65 * abs(math.sin(cx / w * 7 + seed))))
        for i in range(-4, 5):
            for j in range(-4, 5):
                if math.hypot(i, j * 1.3) + ((i * 7 + j * 5) % 3) * 0.6 < 4.2:
                    put(im, round(cx) + i, round(cy) + j, (60, 60, 60) if (i + j) % 4 else (120, 120, 120))
    return im


# --- distant layers: colour numbers, not colours

NAMES = ("none sky1 sky2 sky3 sky4 sky5 sky6 cloud cloud_lit moon star1 star2 far far_lit mid mid_dark mid_lit "
         "pane near near_dark near_lit haze haze2").split()
N = {n: i for i, n in enumerate(NAMES)}
TIMES = {
    "dusk": "000000 1f1c2e 2f2639 473246 684250 8e5650 b57a55 382b3e 9c5f58 d9b48c 1f1c2e 2f2639 4a3746 68494d "
            "2e2432 251d2a 463541 c98140 201a27 18141e 382c38 5a4149 45343f",
    "nightfall": "000000 131322 1b1b2e 27253b 383047 4e3e4d 6a5152 211f32 5a4552 dcc8a4 55566a 3a3a52 2b2839 413848 "
                 "1f1c2b 181623 322b3a d18a44 161420 100f18 282331 3a3142 2c2736",
    "night": "000000 090a14 0d0f1c 131626 1a1f32 232a3f 303850 10121f 2a3148 dcd9c0 9098a0 5a6278 181c2b 262d42 "
             "11131f 0c0d17 1e2335 dc9a4c 0b0c15 07080f 171b29 1e2438 151a2a",
}


def index(w, h):
    return Image.new("RGBA", (w, h))


def dot(im, x, y, name):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((int(x), int(y)), (N[name], 0, 0, 255))


def sky():
    im = index(384, 216)
    r = random.Random(11)
    edge = [0, 46, 84, 112, 134, 152, 400]
    for y in range(216):
        for x in range(384):
            b = next(i for i in range(6) if edge[i] <= y < edge[i + 1])
            # two dithered rows where bands meet
            if b < 5 and edge[b + 1] - y <= 3 and (x + y * 2) % 4 == 0 or b < 5 and edge[b + 1] - y == 1 and x % 2:
                b += 1
            dot(im, x, y, "sky%d" % (b + 1))
    for _ in range(60):
        x, y = r.randrange(384), r.randrange(80)
        dot(im, x, y, "star1" if y < 43 else "star2" if 46 <= y else "sky1")
    for y in range(-13, 14):                           # the moon, with a few seas
        for x in range(-13, 14):
            if math.hypot(x + 0.5, y + 0.5) < 12.5:
                sea = math.hypot(x + 4, y - 2) < 3.4 or math.hypot(x - 4, y - 6) < 2.4 or math.hypot(x - 2, y + 6) < 2
                dot(im, 286 + x, 52 + y, "cloud_lit" if sea and (x + y) % 2 == 0 else "moon")
    return im


def clouds():
    """Long torn streaks. 512 wide and seamless, so it can drift."""
    im = index(512, 130)
    r = random.Random(21)
    for _ in range(26):
        cx, cy, w = r.randrange(512), r.randrange(14, 118), r.randrange(30, 110)
        h = r.randrange(2, 6)
        for x in range(-w, w + 1):
            t = 1 - (x / w) ** 2
            up = round(h * t * (0.6 + 0.4 * math.sin(x * 0.21 + cx)))
            for y in range(-up, max(1, up // 2) + (up > 0)):
                if up:
                    dot(im, (cx + x) % 512, cy + y, "cloud_lit" if y >= up // 2 - 0 and cy > 60 else "cloud")
    return im


def spire(im, x, base, w, h, tip, body, lit):
    for y in range(base - h, base):
        for i in range(w):
            dot(im, x + i, y, lit if i >= w - 2 else body)
    for t in range(tip):
        half = (w / 2 + 2) * (1 - t / tip)
        for i in range(math.floor(-half), math.ceil(half)):
            dot(im, x + w // 2 + i, base - h - t, lit if i > half - 2 else body)


def far():
    """Hills, a church and the castle the player is walking towards."""
    im = index(576, 216)
    r = random.Random(5)
    for x in range(576):
        top = 146 + 9 * math.sin(x / 61) + 5 * math.sin(x / 23 + 1) - max(0, 30 - abs(x - 452) * 0.24)
        for y in range(int(top), 216):
            dot(im, x, y, "far_lit" if y < top + 1 else "far")
        if r.random() < 0.3 and abs(x - 452) > 80:     # pines on the ridge
            h = r.randrange(5, 12)
            for t in range(h):
                for i in range(-(t // 3), t // 3 + 1):
                    dot(im, x + i, int(top) - h + t, "far")
    spire(im, 120, 150, 16, 34, 34, "far", "far_lit")   # church
    for y in range(128, 152):
        for i in range(44):
            if y > 128 + abs(i - 22) * 0.35:
                dot(im, 134 + i, y, "far")
    for x, w, h, tip in ((398, 16, 44, 20), (418, 22, 66, 30), (446, 30, 58, 0), (470, 18, 84, 34), (496, 24, 50, 24), (430, 90, 30, 0)):
        spire(im, x, 126, w, h, tip or 1, "far", "far_lit")
        if not tip:
            for i in range(0, w, 6):
                for j in range(3):
                    for k in range(3):
                        dot(im, x + i + k, 126 - h - 1 - j, "far")
    for x, y in ((428, 78), (429, 78), (428, 79), (478, 60), (478, 61), (456, 88), (456, 89), (506, 92), (404, 98), (127, 126), (127, 127)):
        dot(im, x, y, "pane")
    return im


def roofs():
    """The next street over: roofs and chimneys, a few windows still lit."""
    im = index(800, 216)
    r = random.Random(33)
    x = -20
    while x < 800:
        w, h, roof = r.randrange(38, 78), r.randrange(44, 74), r.randrange(18, 40)
        top = 216 - h - 26
        for i in range(w):
            for y in range(top, 216):
                dot(im, x + i, y, "mid" if i < w - 2 else "mid_lit")
        if r.random() < 0.6:
            c = x + r.randrange(6, w - 12)
            for i in range(7):
                for y in range(top - roof - 8, top):
                    dot(im, c + i, y, "mid_lit" if i > 4 else "mid_dark")
            for i in range(-1, 8):
                dot(im, c + i, top - roof - 9, "mid_lit")
        front = r.random() < 0.55
        for t in range(roof):
            half = (w / 2 + 5) * (1 - t / roof) if front else w / 2 + 4 - t * 0.35
            for i in range(math.floor(-half), math.ceil(half)):
                edge = i > half - 2 or t == roof - 1
                tile = (t % 5 == 0 and (i + t) % 3) and not front
                dot(im, x + w // 2 + i, top - t, "mid_lit" if edge else "mid_dark" if tile or (front and i < 0 and i < -half + 3) else "mid")
        for j in range(r.randrange(1, 4)):
            wx, wy = x + r.randrange(5, w - 10), top + r.randrange(6, 30)
            on = r.random() < 0.55
            for i in range(5):
                for y in range(7):
                    if i != 2 and y != 3:
                        dot(im, wx + i, wy + y, "pane" if on else "mid_dark")
        x += w + r.choice([-6, 0, 4, 12])
    for x in range(800):                               # ground haze in stepped bands
        for y in range(160, 216):
            if y > 184 + 3 * math.sin(x / 31) or (y > 174 + 4 * math.sin(x / 47) and (x + y) % 2 == 0):
                dot(im, x, y, "haze")
    return im


def near():
    """Just behind the houses: garden walls, sheds and bare trees."""
    im = index(1088, 216)
    r = random.Random(8)

    def stamp(src, x0, y0):
        a = src.load()
        for y in range(src.height):
            for x in range(src.width):
                if a[x, y][3]:
                    lum = sum(a[x, y][:3])
                    dot(im, x0 + x, y0 + y, "near_lit" if lum > 210 else "near" if lum > 60 else "near_dark")
    x = 0
    while x < 1088:
        kind = r.choice(["tree", "tree", "shed", "bush", "gap"])
        if kind == "tree":
            h = r.randrange(96, 140)
            stamp(bare_tree(90, h, r.randrange(999)), x - 10, 190 - h)
            x += r.randrange(46, 80)
        elif kind == "shed":
            w, h, roof = r.randrange(50, 84), r.randrange(32, 44), r.randrange(20, 30)
            for i in range(w):
                for y in range(186 - h, 216):
                    dot(im, x + i, y, "near_dark" if i % 6 == 0 else "near_lit" if i > w - 3 else "near")
            for t in range(roof):
                half = (w / 2 + 6) * (1 - t / roof)
                for i in range(math.floor(-half), math.ceil(half)):
                    dot(im, x + w // 2 + i, 186 - h - t, "near_lit" if i > half - 2 else "near_dark" if t % 6 == 0 else "near")
            if r.random() < 0.6:
                for i in range(6):
                    for y in range(8):
                        if i != 3 and y != 4:
                            dot(im, x + w // 2 - 3 + i, 164 + y, "pane")
            x += w + 14
        elif kind == "bush":
            stamp(bush(60, 34, r.randrange(999)), x, 156)
            x += 44
        else:
            x += 34
    for x in range(1088):                              # a low rubble wall ties it together
        top = 178 + (x // 9 * 5) % 3
        for y in range(top, 216):
            joint = (y - 178) % 7 == 0 or (x + (y - 178) // 7 * 5) % 11 == 0
            dot(im, x, y, "near_lit" if y == top else "near_dark" if joint else "near")
        for y in range(166, 216):
            if y > 192 + 3 * math.sin(x / 37) or (y > 182 + 4 * math.sin(x / 53) and (x + y) % 2 == 0):
                dot(im, x, y, "haze2")
    return im


def mist():
    """A seamless dithered strip that drifts over the ground."""
    im = new(256, 24)
    for x in range(256):
        a = 2 * math.pi * x / 256
        h = 9 + 5 * math.sin(a * 2) + 4 * math.sin(a * 5 + 1)
        for y in range(24):
            d = 24 - y
            if d < h * 0.55 and (x + y) % 2 == 0 or d < h and (x + y * 2) % 4 == 0:
                im.putpixel((x, y), (150, 140, 160, 255))
    return im


def crow():
    """Two rows of four 16x12 frames: pecking and looking about, then flying."""
    k, g, b = (16, 14, 22), (58, 56, 74), (150, 120, 70)
    key = {"k": k, "g": g, "b": b, "e": (200, 190, 150)}
    frames = ["....kkk\n....kekbb\n..gkkkk\n.kgggk\nkkkkkk\nk..k.k", "....kkk\n....kekbb\n..gkkkk\n.kgggk\nkkkkkk\nk..k.k",
              "\n..kk\n.kggkkk\nkkkgkkek\nk.kkk.kbb\n..k.k.b", "...kkk\n.bbkek\n...kkkkg\n....kgggk\n....kkkkkk\n....k.k..k",
              "kk\n.kkk\n..kggkkk\n.kkkkkekbb\nkk..kk", "\n\n.kkgggkkk\nkkkkkkkekbb\nk.kk.kk",
              "\n\n..kkkkkk\nkkkgggkekbb\n...kgk\n...kk\n..kk", "\n\n.kkgggkkk\nkkkkkkkekbb\nk.kk.kk"]
    im = new(64, 24)
    for i, art in enumerate(frames):
        for y, line in enumerate(art.split("\n")):
            for x, ch in enumerate(line):
                if ch in key:
                    foot = 12 - len(art.split("\n")) if i < 4 else 2
                    put(im, (i % 4) * 16 + 2 + x, (i // 4) * 12 + foot + y, key[ch])
    return im


def paving(seed=61):
    return stones("ember", 64, 8, 7, 12, seed, mid=3, cracks=0.2, contrast=1)


def build(out: Path) -> None:
    """Everything above into `out`, and the street tiles beside the other tiles in art/zone."""
    zone = out.parent / "zone"
    paving().save(zone / "street_64.png")
    edges("ember", 88).save(zone / "edges_street.png")
    out.mkdir(parents=True, exist_ok=True)
    pics = {
        "crate": crate(), "barrel": barrel(), "well": well(), "stall": stall("cloth", 2), "stall_green": stall("leaf", 5),
        "cart": cart(), "lamp_post": lamp_post(), "lantern": lantern(), "sign_mug": sign("mug"), "sign_anvil": sign("anvil"),
        "sign_loaf": sign("loaf"), "banner": banner("cloth"), "laundry": laundry(), "fence": fence(), "scaffold": scaffold(74, 64), "scaffold_low": scaffold(92, 32), "bracket": bracket(), "ditch": ditch(),
        "grave_slab": grave("slab"), "grave_cross": grave("cross"), "gatehouse": gatehouse(),
        "tree_bare": bare_tree(110, 130, 31, tone=2), "tree_oak": bare_tree(130, 140, 31, tone=2, leaves=6),
        "bush": bush(44, 22, 3), "bush_small": bush(26, 14, 9),
        "fg_fence": silhouette(fence(96, 58)), "fg_reeds": silhouette(reeds(80, 66, 4), lit=(22, 19, 27)),
        "fg_bough": silhouette(bough(150, 46, 2)), "fg_bough_2": silhouette(bough(120, 36, 5)),
        "fg_barrels": None, "fg_pillar": silhouette(fg_pillar()), "mist": mist(), "crow": crow(),
    }
    b = new(52, 62)                                    # crates and a barrel piled in the corner of the view
    for q in ((0, 30), (16, 30), (0, 46), (16, 46), (32, 46), (5, 14)):
        b.alpha_composite(crate(), q)
    b.alpha_composite(barrel(), (33, 26))
    pics["fg_barrels"] = silhouette(b)
    pics["castle_door"], pics["castle_door_glow"] = castle_door()
    houses = {
        "cottage": dict(w=92, wall=42, upper=0, roof_h=40, roof="straw", seed=3, gable=False, lit=(1, 0, 1), stone=WARM, stone_name="ember", door_at=0.62, ivy_at=((4, 30, 30),)),
        "tavern": dict(w=150, wall=44, upper=40, roof_h=54, roof="clay", seed=4, lit=(1, 1, 1), shutters=True, door_at=0.24, ivy_at=((132, 80, 60), (140, 40, 30))),
        "house_slate": dict(w=88, wall=42, upper=38, roof_h=50, roof="slate", seed=7, lit=(0, 1, 0), door_at=0.7, ivy_at=((6, 60, 40),)),
        "house_clay": dict(w=104, wall=42, upper=38, roof_h=30, roof="clay", seed=6, gable=False, lit=(1, 0, 0), door_at=0.5),
        "smithy": dict(w=116, wall=46, upper=0, roof_h=38, roof="slate", seed=9, gable=False, lit=(1, 1, 0), door_at=0.36, ivy_at=((100, 34, 24),)),
    }
    for name, spec in houses.items():
        pics[name], pics[name + "_glow"] = house(**spec)
    for name, im in pics.items():
        im.save(out / f"{name}.png")
    for name, im in {"far_sky": sky(), "far_clouds": clouds(), "far_hills": far(), "far_roofs": roofs(), "far_near": near()}.items():
        im.save(out / f"{name}.png")
    pal = Image.new("RGB", (len(NAMES), len(TIMES)))
    for row, text in enumerate(TIMES.values()):
        for i, c in enumerate(hx(text)):
            pal.putpixel((i, row), c)
    pal.save(out / "palette.png")


if __name__ == "__main__":
    build(ROOT / "art" / "village")
