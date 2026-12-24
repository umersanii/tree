#!/usr/bin/env python3
"""Grows an ASCII ginkgo from nothing but random numbers and a few curves, and bakes it
into the sheets the wallpaper shader plays. No image, video or other artwork goes in.

usage: grow_tree.py OUT_DIR [seed]     (needs numpy, scipy, pillow)
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_fill_holes, gaussian_filter

OUT = sys.argv[1]
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 7
rng = np.random.default_rng(SEED)
COLS, ROWS, FRAMES, TX, TY, FPS = 240, 100, 258, 17, 16, 20
CHARS = ".:-~*+/\\|!lrivxsecoauftyXYV08%#"
IX = {c: i for i, c in enumerate(CHARS)}
EMPTY = len(CHARS)
FOOT = (129.0, 86.5)      # column and row where the trunk meets the ground
SIZE = .72                # of the tree; the shapes below are drawn at 1
ASPECT = 2 / 3            # cell width / height; lengths below are in rows, y points up

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def field(sx, sy, seed, shape=(ROWS, COLS)):
    f = gaussian_filter(np.random.default_rng(seed).normal(size=shape), (sy, sx), mode="wrap")
    return (f - f.mean()) / f.std()

def curve(points, n):
    """Catmull-Rom through the points"""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for u in np.linspace(0, len(points) - 1 - 1e-6, n):
        i = int(u); t = u - i; a, b, c, d = p[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)

# --- Skeleton: a short, sturdy trunk, limbs that open like a hand, roots that grip the ground
segs = []                 # x0 y0 x1 y1 r0 r1 depth
def limb(points, r0, r1, depth, wobble=.6):
    n = 26
    c = curve(points, n) * SIZE; r0, r1 = r0 * SIZE, r1 * SIZE
    w = gaussian_filter(rng.normal(size=(n, 2)), (1.6, 0)) * wobble
    w[0] = 0
    c = c + w
    r = r0 + (r1 - r0) * np.linspace(0, 1, n) ** .8
    for i in range(n - 1):
        segs.append((*c[i], *c[i + 1], r[i], r[i + 1], depth))
    return c

limb([(0, -1), (.9, 6), (-.3, 12), (.8, 20)], 5.1, 4.1, 3, .12)
for pts, r0 in (([(-1, 14), (-7, 22), (-19, 28), (-34, 33)], 2.3), ([(-.5, 17), (-7, 28), (-15, 42), (-20, 56)], 2.4), ([(.8, 18), (2, 32), (-2, 48), (4, 64)], 2.6),
                ([(1.4, 17), (9, 27), (18, 40), (27, 52)], 2.4), ([(1.6, 13), (10, 20), (23, 25), (38, 32)], 2.1), ([(9, 20), (15, 25), (21, 27), (28, 27)], 1.0), ([(-9, 23), (-14, 24), (-21, 24), (-27, 25)], 1.0)):
    limb(pts, r0, .5, 2)
for x, h, r0 in ((-34, -2.2, 1.7), (-23, -5.0, 1.6), (-12, -7.6, 1.5), (-3, -8.6, 1.2), (6, -8.0, 1.3), (15, -6.4, 1.5), (27, -4.0, 1.7), (39, -1.6, 1.6)):
    q = np.sign(x)
    limb([(q * 1.2, 8), (q * 3.2 + x * .06, 3.6), (x * .5, .9 + h * .4), (x * .78, .2 + h * .75), (x, h)], r0 + .3, .35, 5, .45)
    limb([(x * .5, .9 + h * .4), (x * .62, h * .8 - .4), (x * .80, h - 1.6)], .8, .3, 5, .3)

# The crown: a great dome of billows, each one a heap of small clumps
def top(x):                                                           # height of the outline
    x = np.asarray(x, float)
    return 25 + 51 * np.sqrt(np.clip(1 - np.abs((x - 1) / 55) ** 2.15, 0, 1)) + 1.6 * np.sin(x * .19 + 2) + 1.2 * np.sin(x * .43)
def underside(x): return 21.5 + 7.5 * np.abs(x / 52) ** 2.2 + 1.8 * np.sin(x * .24 + 1) + 1.1 * np.sin(x * .55)
billows = []
for _ in range(9000):
    x, y = rng.uniform(-50, 52), rng.uniform(24, 74)
    a = rng.uniform(8, 12.5); b = a * rng.uniform(.62, .78)
    if y + b * .8 > top(x) + 1 or y - b * .55 < underside(x) or abs(x) + a * .7 > 57: continue
    if all(((x - p[0]) / 10.5) ** 2 + ((y - p[1]) / 7.2) ** 2 > 1 for p in billows): billows.append((x, y, a, b))
billows = np.array(billows)
clouds, home = [], []
for i, (bx, by, a, b) in enumerate(billows):
    for _ in range(24):
        t, u = rng.random() * 6.283, np.sqrt(rng.random())
        clouds.append((bx + np.cos(t) * u * a, by + np.sin(t) * u * b - .58 * b * (np.cos(t) * u) ** 2 - .05 * abs(bx + np.cos(t) * u * a), rng.uniform(2.6, 4.4), rng.uniform(2.0, 3.2))); home.append(i)
while len(clouds) < len(billows) * 24 + 260:                            # leaves deep inside, seen between the billows
    x, y = rng.uniform(-54, 56), rng.uniform(20, 76)
    if underside(x) + 2 < y < top(x) - 3: clouds.append((x, y, rng.uniform(3.5, 6), rng.uniform(2.6, 4))); home.append(-1)
clouds, home = np.array(clouds) * SIZE, np.array(home)
clouds[:, 2:] = np.maximum(clouds[:, 2:], (2.0, 1.5))
billows = billows * SIZE
full = underside
def underside(x): return full(np.asarray(x) / SIZE) * SIZE

# --- Everything below is painted on an oversized grid of cells
row, col = np.mgrid[0:ROWS, 0:COLS].astype(float)
X = (col + .5 - FOOT[0]) * ASPECT
Y = FOOT[1] - row - .5

glyph = np.full((ROWS, COLS), EMPTY); color = np.zeros((ROWS, COLS, 3)); depth = np.full((ROWS, COLS), -1.0)
grain = field(.5, 2.2, 21); fine = np.random.default_rng(5).random((ROWS, COLS)); pick = np.random.default_rng(6).random((ROWS, COLS))

# Wood
best = np.full((ROWS, COLS), -1.0)
for x0, y0, x1, y1, r0, r1, d in segs:
    vx, vy = x1 - x0, y1 - y0
    L = vx * vx + vy * vy + 1e-9
    t = np.clip(((X - x0) * vx + (Y - y0) * vy) / L, 0, 1)
    dx, dy = X - x0 - t * vx, Y - y0 - t * vy
    r = r0 + (r1 - r0) * t
    q = np.hypot(dx, dy) / np.maximum(r, .42)
    score = d + r * .3 + (1 - q) * .5
    m = (q < 1) & (score > best)
    side = np.where(m, (dx * .75 + dy * .5) / np.maximum(r, .42), 0)   # round, lit from the upper right
    lit = np.clip(.50 + .42 * side + .16 * grain, .1, 1.1)
    ang = np.degrees(np.arctan2(vy, vx)) % 180
    stroke = "-" if ang < 20 or ang > 160 else "/" if ang < 66 else "\\" if ang > 114 else "|"
    g = np.full((ROWS, COLS), IX[stroke])
    if r0 > .9:                                         # cracked bark on thick wood
        g = np.where(grain > .95, IX["!"], g); g = np.where(grain < -1.0, IX["l"], g)
        g = np.where((fine > .93), IX["i"], g); g = np.where(fine < .05, IX["r"], g)
        lit = lit * np.where(grain < -1.0, .6, 1)
    if d == 5: lit = lit * 1.25 + .12                    # roots catch the light
    c = np.stack([70 + 118 * lit, 46 + 84 * lit, 32 + 52 * lit], -1) * (.55 + .5 * lit)[..., None]
    glyph[m] = g[m]; color[m] = c[m]; best[m] = score[m]; depth[m] = d
wood = glyph != EMPTY

# Leaves: each cloud is a flattened heap of small clumps, bright on top, dark below
leaves = np.zeros((ROWS, COLS), bool); light = np.zeros((ROWS, COLS)); heap = np.zeros((ROWS, COLS), int) - 1
broad = field(3, 4, 55)
near = np.array([-1e3 if h < 0 else -billows[h, 1] + 9 * np.sin(h * 2.4) for h in home])   # whole billows overlap, lower ones in front
for n, k in enumerate(np.lexsort((-clouds[:, 1] + rng.normal(size=len(clouds)) * 2, near))):
    cx, cy, a, b = clouds[k]
    ex, ey = (X - cx) / a, (Y - cy) / b
    q = np.hypot(ex, ey) + .13 * field(1.0, .9, 300 + n % 40)
    m = (q < 1) & ~((q > .84) & (fine > .70))
    dome = (cy / SIZE - 46) / 30 * .5 + .14 * cx / SIZE / 50
    if home[k] < 0: l = .17 + .10 * dome + .08 * np.clip(ey, -1, 1)
    else:
        bx, by, ba, bb = billows[home[k]]
        puff = np.clip((Y - by) / bb * .85 + (X - bx) / ba * .38, -1.2, 1.2)      # round billow, light from the upper right
        l = .51 + .20 * dome + .31 * puff + .13 * np.clip(ey + ex * .3, -1, 1) + .05 * broad + .04 * rng.normal()
    l = np.broadcast_to(l, m.shape); light[m] = l[m]; leaves[m] = True; heap[m] = n
low = clouds[[abs(y - underside(x)) < 7 * SIZE for x, y in clouds[:, :2]]]    # clumps along the lower edge
# No dark leaves outside the billows: they would read as an outline
bright = gaussian_filter((leaves & (light > .30)).astype(float), (1.2, 1.8))
leaves &= ~((light <= .30) & (bright < .42) & (Y > 34 * SIZE))
leaves = binary_fill_holes(leaves)
# Drooping sprays: strands of leaves bend outwards over the billows and hang from their lower edges
def spray(x, y, length, out, l0, wide):
    for j in range(length):
        u = j / max(1, length - 1)
        xx = x + out * (1 - (1 - u) ** 2)                          # outwards first, then straight down
        r0, c0 = int(FOOT[1] - (y - j)), xx / ASPECT + FOOT[0]
        for w in range(-1, 2):
            if abs(w) > wide * (1 - u * .75): continue
            c1 = int(np.floor(c0 + w))
            if 0 <= r0 < ROWS and 0 <= c1 < COLS and rng.random() < (.97 if w == 0 else .80):
                l = l0 * (1 - .42 * u) - .07 * abs(w) + .05 * rng.normal()
                leaves[r0, c1] = True; light[r0, c1] = l
for bx, by, a, b in billows[np.argsort(-billows[:, 1])]:
    for t in np.linspace(-.95, .95, 9) + rng.normal(size=9) * .06:
        y = by - b * (.30 + .35 * (1 - t * t)) - .58 * b * t * t
        spray(bx + t * a, y, int(rng.integers(5, 9)), t * 1.7, .64 + .10 * (by / SIZE - 46) / 30 + .06 * t, 1)
for x in np.linspace(-52, 54, 54) * SIZE + rng.normal(size=54) * .7:         # the skirt
    y = underside(x) + 3.0 - .05 * abs(x)
    c0 = int(x / ASPECT + FOOT[0])
    col_leaves = np.nonzero(leaves[:, min(max(c0, 0), COLS - 1)])[0]
    if len(col_leaves) == 0 or abs(x) < 5: continue
    y = FOOT[1] - col_leaves.max() + 1.5                              # start inside the lowest leaves
    n = int(rng.integers(4, 11) + 3 * abs(x) / 38)
    if y - n < 5: n = int(max(2, y - 5 - rng.integers(0, 4)))
    spray(x, y, n, np.sign(x) * rng.uniform(.2, 1.4), rng.uniform(.40, .60), 1 if rng.random() < .6 else 0)
light = np.clip(light + .05 * field(.8, .6, 91), .04, 1.05)
front = wood & (depth >= 4) & (fine > .35) & (light < .55)      # front limbs pass before the lower leaves
leaves &= ~front

FAN = "YVYyvVY"                                             # ginkgo leaves are little fans
def leaf_glyphs(l, p):
    ramp = ["vcsoe", "aeyosu", "YVoaeyx", "YVXY0a", "YVX80Y", "8YX%V0", "#8%YX#"]
    lv = np.clip((l * len(ramp)).astype(int), 0, len(ramp) - 1)
    table = np.array([[IX[(r * 9)[j]] for j in range(18)] for r in ramp])
    return table[lv, (p * 18).astype(int)]
def gold(l):
    stops = np.array([0, .25, .5, .75, 1.05])
    pal = np.array([(58, 35, 18), (116, 76, 32), (184, 138, 54), (230, 196, 100), (255, 240, 184)], float)
    return np.stack([np.interp(l, stops, pal[:, i]) for i in range(3)], -1)

# Ground: fallen leaves lie on a normal curve around the trunk, thick and deep under the crown,
# a thin layer with grass at the sides. Bright on top, turning to soil further down.
SPREAD = 27               # standard deviation of that curve, in rows
def ground():
    g = np.full((ROWS, COLS), EMPTY); c = np.zeros((ROWS, COLS, 3))
    deep = -Y                                              # rows below the surface
    bell = np.exp(-.5 * (X / SPREAD) ** 2)
    top = .46 + .69 * bell                                 # how full the surface is, never bare
    reach = 3.4 + 7.1 * bell                               # how far down the leaves go
    dens = top * np.exp(-(np.clip(deep, 0, None) / reach) ** 2) * (1 + .14 * field(5, .8, 41))
    on = (deep > -.6 - 1.7 * bell ** 2 + .35 * field(3, 1, 43)) & (pick < dens)
    grass = fine > .97 - (.50 * (deep < 1) + .22 * (deep < 3)) * (1 - bell)
    blade = np.where(pick * 97 % 1 < .4, IX["/"], np.where(pick * 97 % 1 < .7, IX["\\"], IX["~"]))
    l = np.clip(.90 * np.exp(-np.clip(deep, 0, None) / 6.5) + .07 * field(4, .7, 47) + .22 * (fine - .5), .10, .98)
    lg = leaf_glyphs(l, (fine * 13) % 1)
    g[on] = np.where(grass, blade, lg)[on]
    # Grass is greener than any bark (g / r = .88): the shader tells them apart by that
    c[on] = np.where(grass[..., None], np.stack([150 * l, 132 * l, 62 * l], -1), gold(l * .92))[on]
    # Leaves lie on the roots too, near the surface
    over = on & ~grass & (np.abs(X) > 5.5) & (pick < 1.0 * bell * np.exp(-(np.clip(deep, 0, None) / 2.6) ** 2))
    return g, c, over
gg, gc, over = ground()

# --- Motion. Every wave repeats a whole number of times in the loop, so it has no seam
T = 2 * np.pi * np.arange(FRAMES) / FRAMES
high = smooth(18 * SIZE, 74 * SIZE, Y)
swayA, swayB, swayC = field(16, 9, 61), field(9, 5, 62), field(5, 3, 63)
flick = np.random.default_rng(64).random((ROWS, COLS))
fall = []
for i in range(150):
    cx, cy, a, b = low[rng.integers(len(low))]
    fall.append(dict(x=cx + rng.uniform(-1.1, 1.1) * a, y=cy - b * .5, t0=rng.random(), life=rng.uniform(.62, .97), amp=rng.uniform(1.2, 4.2),
        w=rng.integers(2, 6), ph=rng.random() * 6.28, wind=rng.uniform(-34, 16), ch=FAN[rng.integers(len(FAN))], l=rng.uniform(.5, 1.0)))

def frame(f):
    t = T[f]
    # Limbs lean a little together, clouds follow in their own time
    ox = high * (.55 * np.sin(t + .5 * swayA) + .50 * np.sin(2 * t + 1.7 * swayB) * (swayC > -.5))
    oy = high * .34 * np.sin(2 * t + 1.3 + 1.5 * swayB)
    sy = np.clip(np.rint(row + oy), 0, ROWS - 1).astype(int); sx = np.clip(np.rint(col + ox), 0, COLS - 1).astype(int)
    L = leaves[sy, sx]; l = light[sy, sx]; p = pick[sy, sx]
    l = np.clip(l + .055 * np.sin(2 * t + 2.2 * swayC + 6.28 * flick * .15) * high, .03, 1.05)
    g = np.full((ROWS, COLS), EMPTY); c = np.zeros((ROWS, COLS, 3))
    m = gg != EMPTY; g[m] = gg[m]; c[m] = gc[m]
    w = wood[sy, sx]
    g[w] = glyph[sy, sx][w]; c[w] = color[sy, sx][w] * (1 - .30 * smooth(16 * SIZE, 40 * SIZE, Y))[w][:, None]
    g[over] = gg[over]; c[over] = gc[over]
    g[L] = leaf_glyphs(l, p)[L]; c[L] = gold(l)[L]
    crown = L.copy()
    for q in fall:
        u = (f / FRAMES - q["t0"]) % 1 / q["life"]
        if u >= 1: continue
        yy = q["y"] * (1 - u) - .6 * u
        a = q["w"] * 6.283 * u + q["ph"]
        xx = q["x"] + q["amp"] * np.sin(a) * min(1, u * 5) + q["wind"] * u
        r, k = int(np.floor(FOOT[1] - yy)), int(np.floor(xx / ASPECT + FOOT[0]))
        if 0 <= r < ROWS and 0 <= k < COLS and not (crown[r, k]):
            turn = np.cos(a)
            g[r, k] = IX[q["ch"] if abs(turn) > .35 else "v" if q["ch"] in "VYv" else "y"]
            c[r, k] = gold(np.array(q["l"] * (.8 + .2 * turn)))
    lum = c * (crown[..., None] * 1.0 + .35 * (w & ~crown)[..., None] + .22 * (gg != EMPTY)[..., None]) / 255
    lum = lum ** 1.6
    glow = np.stack([gaussian_filter(lum[..., i], (1.3, 1.9)) for i in range(3)], -1) * .30
    glow = glow.reshape(ROWS // 2, 2, COLS // 2, 2, 3).mean((1, 3))
    return g.astype(np.uint8), np.clip(c, 0, 255).astype(np.uint8), (np.sqrt(np.clip(glow, 0, 1)) * 255).astype(np.uint8)

if __name__ == "__main__":
    from multiprocessing import Pool
    os.makedirs(OUT, exist_ok=True)
    G = np.full((TY * ROWS, TX * COLS), EMPTY, np.uint8); C = np.zeros((TY * ROWS, TX * COLS, 3), np.uint8); W = np.zeros((TY * ROWS // 2, TX * COLS // 2, 3), np.uint8)
    with Pool(8) as pool:
        for f, (g, c, w) in enumerate(pool.imap(frame, range(FRAMES), 8)):
            y, x = f // TX, f % TX
            G[y * ROWS:(y + 1) * ROWS, x * COLS:(x + 1) * COLS] = g; C[y * ROWS:(y + 1) * ROWS, x * COLS:(x + 1) * COLS] = c
            W[y * ROWS // 2:(y + 1) * ROWS // 2, x * COLS // 2:(x + 1) * COLS // 2] = w
    for n, a in (("glyph", G), ("color", C), ("glow", W)):
        Image.fromarray(a).save(f"{OUT}/{n}.png")
    from zlib import crc32
    json.dump(dict(version=crc32(C.tobytes(), crc32(G.tobytes())), cols=COLS, rows=ROWS, frames=FRAMES, fps=FPS, tilesX=TX, tilesY=TY, glyphs=len(CHARS)), open(f"{OUT}/meta.json", "w"))
    a = G.reshape(TY, ROWS, TX, COLS).transpose(0, 2, 1, 3).reshape(-1, ROWS, COLS)[:FRAMES]
    core = (a != EMPTY).mean(0) > .8; core[84:] = False
    print("letters changing per frame in the tree: %.3f" % (a[1:] != a[:-1])[:, core].mean(), "seam %.3f" % (a[0] != a[-1])[core].mean())
