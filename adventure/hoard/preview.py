"""Previews of the Hoard from the generator's cells (no world needed).

    uv run --with pillow --with numpy python3 adventure/hoard/preview.py <out dir> [prefix]

Writes hoard_plan.png (walk-level plan beside the reflected ceiling plan),
hoard_long.png (section along the walk, z 330), hoard_cross.png (section
through the dome, x 45) and hoard_view.png (the first read from the west
threshold, lit by a rough copy of Minecraft's sky and block light, with
the water as a mirror), hoard_spur_long.png (section down the spur, x 45),
hoard_view_spur.png (down the spur from the ring) and
hoard_view_keeper.png (from the keeper's threshold back to the gauge),
hoard_view_south_window.png (from the south gauge-house desk to the gauge).
Every name starts with the prefix, "hoard" by default.
"""
import sys, math, pathlib, collections
import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import generate as G

OUT = pathlib.Path(sys.argv[1])
PREFIX = sys.argv[2] if len(sys.argv) > 2 else "hoard"
OUT.mkdir(parents=True, exist_ok=True)

COL = {
    "tuff": (95, 96, 88), "polished_tuff": (98, 102, 96), "tuff_bricks": (92, 94, 86),
    "chiseled_tuff_bricks": (100, 102, 94), "stone_bricks": (122, 121, 122), "cracked_stone_bricks": (118, 117, 118),
    "mossy_stone_bricks": (105, 118, 94), "smooth_stone": (158, 158, 158), "white_terracotta": (210, 178, 161),
    "light_gray_terracotta": (135, 107, 98), "polished_diorite": (192, 193, 194), "calcite": (223, 224, 220),
    "polished_andesite": (132, 135, 134), "andesite": (136, 136, 136), "stone": (126, 126, 126),
    "chiseled_stone_bricks": (120, 119, 120), "smooth_stone_slab[type=double]": (168, 168, 168),
    "prismarine": (99, 156, 151), "prismarine_bricks": (99, 171, 158), "dark_prismarine": (51, 91, 75),
    "mud": (60, 57, 61), "deepslate_tiles": (54, 54, 55), "diorite": (188, 188, 188),
    "spruce_planks": (115, 85, 49), "polished_deepslate": (72, 72, 73), "smooth_basalt": (72, 72, 78),
    "brown_terracotta": (77, 51, 36), "terracotta": (152, 94, 68), "glass": (200, 220, 230), "water": (40, 60, 120),
    "air": (0, 0, 0),
}


def rgb(b):
    if b is None:
        return (30, 28, 26)
    k = b if b in COL else b.split("[")[0]
    if k in COL:
        return COL[k]
    if "stairs" in k:
        return COL.get(k.replace("_stairs", ""), (150, 150, 150))
    if "lichen" in k:
        return (110, 140, 110)
    if "lantern" in k:
        return (255, 200, 120)
    if "chain" in k or "bars" in k or "trapdoor" in k:
        return (70, 72, 76)
    return (180, 60, 180)


CELLS = {}
CELLS.update(G.SOLID)
CELLS.update(G.GLASS)
CELLS.update({c: "water" for c in G.WATER})
CELLS.update(G.DECO)
CELLS.update(G.HANG)
CELLS.update(G.HOOD)
CELLS.update(G.DRIPCUP)
AIR = G.AIR - set(G.DECO) - set(G.HANG)

# ---------------------------------------------------------------- light
XA, XB, YA, YB, ZA, ZB = -3, 94, -47, 70, 297, 364
SH = (XB - XA, YB - YA, ZB - ZA)
TRANSP = ("glass", "trapdoor", "bars", "chain", "lichen", "lantern", "air", "slab[type=top]", "dripstone",
          "lectern", "cauldron", "water")
opaque = np.ones(SH, bool)
wat = np.zeros(SH, bool)
for c in AIR:
    opaque[c[0] - XA, c[1] - YA, c[2] - ZA] = False
for c, b in CELLS.items():
    if not (XA <= c[0] < XB and YA <= c[1] < YB and ZA <= c[2] < ZB):
        continue
    i = (c[0] - XA, c[1] - YA, c[2] - ZA)
    if any(t in b for t in TRANSP):
        opaque[i] = False
    if b == "water" or "waterlogged=true" in b:
        wat[i] = True
lightv = np.zeros(SH, np.int8)
for (x, y, z), b in G.GLASS.items():
    for yy in range(y, YA, -1):
        i = (x - XA, yy - YA, z - ZA)
        if opaque[i]:
            break
        lightv[i] = 15
for c, b in CELLS.items():
    if "lantern" in b:
        lightv[c[0] - XA, c[1] - YA, c[2] - ZA] = 15
    elif "glow_lichen" in b:
        lightv[c[0] - XA, c[1] - YA, c[2] - ZA] = 7
lv = lightv.astype(np.int16)
for _ in range(15):
    m = lv.copy()
    for ax in range(3):
        for s in (1, -1):
            r = np.roll(lv, s, axis=ax) - 1
            m = np.maximum(m, r)
    m = np.where(opaque, 0, m)
    m = np.where(wat, np.maximum(m - 1, 0), m)
    lv = np.maximum(lv, np.minimum(m, 15))
LIGHT = lv


def bright(l):
    f = l / 15.0
    return 0.04 + 0.96 * (f / (4 - 3 * f))


def light_at(c):
    i = (c[0] - XA, c[1] - YA, c[2] - ZA)
    best = 0
    for dx, dy, dz in ((0, 0, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
        j = (i[0] + dx, i[1] + dy, i[2] + dz)
        if 0 <= j[0] < SH[0] and 0 <= j[1] < SH[1] and 0 <= j[2] < SH[2] and not opaque[j]:
            best = max(best, LIGHT[j])
    return best


# ---------------------------------------------------------------- plan and sections
def scale(img, k):
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


def plan():
    W, H = G.X1 - G.X0 + 1, G.Z1 - G.Z0 + 1
    a = np.zeros((H, W, 3), np.uint8)
    b = np.zeros((H, W, 3), np.uint8)
    for x in range(G.X0, G.X1 + 1):
        for z in range(G.Z0, G.Z1 + 1):
            for y in range(-35, -46, -1):
                c = (x, y, z)
                if c in AIR:
                    continue
                blk = CELLS.get(c)
                col = np.array(rgb(blk), float)
                if blk == "water":
                    col = col * 0.5 + np.array(rgb(CELLS.get((x, -45, z))), float) * 0.25
                a[z - G.Z0, x - G.X0] = np.clip(col * (0.35 + 0.65 * bright(light_at((x, y + 1, z)))), 0, 255)
                break
            for y in range(-38, -10):
                c = (x, y, z)
                if c in AIR:
                    continue
                blk = CELLS.get(c)
                if blk is None:
                    break
                shade = 0.5 + 0.5 * (y + 38) / 24
                b[z - G.Z0, x - G.X0] = np.clip(np.array(rgb(blk), float) * shade, 0, 255)
                break
    img = np.concatenate([a, np.full((H, 3, 3), 255, np.uint8), b], axis=1)
    scale(Image.fromarray(img), 6).save(OUT / f"{PREFIX}_plan.png")


def section(axis, at, name, lo, hi, ylo=-47, yhi=-8):
    W, H = hi - lo + 1, yhi - ylo + 1
    a = np.zeros((H, W, 3), np.uint8)
    for u in range(lo, hi + 1):
        for y in range(ylo, yhi + 1):
            c = (u, y, at) if axis == "x" else (at, y, u)
            if c in AIR:
                l = light_at(c)
                col = np.array([20, 22, 30]) + np.array([200, 200, 180]) * bright(l) * 0.6
            else:
                blk = CELLS.get(c)
                col = np.array(rgb(blk), float)
                if blk is not None:
                    col = col * (0.45 + 0.55 * bright(light_at(c)))
            a[yhi - y, u - lo] = np.clip(col, 0, 255)
    scale(Image.fromarray(a), 7).save(OUT / name.replace("hoard", PREFIX, 1))


# ---------------------------------------------------------------- the first read
def view(eye, look, name, w=480, h=300, fov=78, gain=1.0):
    occ = {}
    for c, b in CELLS.items():
        occ[c] = b
    keys = np.array(list(occ.keys()))
    kind = np.zeros(SH, np.int16)       # 0 air/unknown-rock handled below
    names = ["air"] + sorted(set(occ.values()))
    idx = {n: i for i, n in enumerate(names)}
    kind[:] = -1                         # rock
    for c in AIR:
        kind[c[0] - XA, c[1] - YA, c[2] - ZA] = 0
    for c, b in occ.items():
        if XA <= c[0] < XB and YA <= c[1] < YB and ZA <= c[2] < ZB:
            kind[c[0] - XA, c[1] - YA, c[2] - ZA] = idx[b]
    pal = np.array([rgb(n) for n in names] + [(30, 28, 26)], float)
    thin = np.array([any(t in n for t in ("lichen", "chain", "bars", "dripstone")) for n in names] + [False])
    iswat = np.array([n == "water" for n in names] + [False])
    fwd = np.array(look, float); fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    t = math.tan(math.radians(fov / 2))
    ii, jj = np.meshgrid(np.arange(w), np.arange(h))
    px = (ii + 0.5) / w * 2 - 1
    py = 1 - (jj + 0.5) / h * 2
    d = fwd[None, None] + px[..., None] * t * right + py[..., None] * t * (h / w) * up
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    d = d.reshape(-1, 3)
    p = np.tile(np.array(eye, float), (d.shape[0], 1))
    col = np.zeros((d.shape[0], 3))
    wgt = np.ones(d.shape[0])
    alive = np.ones(d.shape[0], bool)
    reflected = np.zeros(d.shape[0], bool)
    step = 0.07
    for _ in range(int(110 / step)):
        if not alive.any():
            break
        p[alive] += d[alive] * step
        c = np.floor(p).astype(int)
        cx, cy, cz = c[:, 0] - XA, c[:, 1] - YA, c[:, 2] - ZA
        inb = (cx >= 0) & (cx < SH[0]) & (cy >= 0) & (cy < SH[1]) & (cz >= 0) & (cz < SH[2])
        k = np.full(d.shape[0], len(names))
        k[inb] = kind[cx[inb], cy[inb], cz[inb]]
        k[k == -1] = len(names)
        hit = alive & (k != 0)
        hit &= ~(thin[np.minimum(k, len(names))] & ((p[:, 0] % 1 > 0.25) & (p[:, 0] % 1 < 0.75)))
        if not hit.any():
            continue
        L = np.zeros(d.shape[0])
        # light from the cell the ray came from
        q = np.floor(p - d * step).astype(int)
        qx, qy, qz = q[:, 0] - XA, q[:, 1] - YA, q[:, 2] - ZA
        qin = (qx >= 0) & (qx < SH[0]) & (qy >= 0) & (qy < SH[1]) & (qz >= 0) & (qz < SH[2])
        L[qin] = LIGHT[qx[qin], qy[qin], qz[qin]]
        fl = L / 15.0
        br = 0.03 + 0.97 * (fl / (4 - 3 * fl))
        w_ = hit & iswat[k] & ~reflected
        if w_.any():
            col[w_] += (wgt[w_] * 0.3 * br[w_])[:, None] * np.array([70, 125, 120])
            wgt[w_] *= 0.7
            d[w_, 1] *= -1
            p[w_, 1] = np.floor(p[w_, 1]) + 1.001
            reflected[w_] = True
        s_ = hit & ~w_
        if s_.any():
            col[s_] += (wgt[s_] * br[s_])[:, None] * pal[k[s_]]
            alive[s_] = False
    img = np.clip(col.reshape(h, w, 3) * gain, 0, 255).astype(np.uint8)
    Image.fromarray(img).resize((w * 2, h * 2), Image.BILINEAR).save(OUT / name.replace("hoard", PREFIX, 1))


plan()
section("x", 330, "hoard_long.png", 0, 90)
section("z", 45, "hoard_cross.png", 300, 360)
section("x", 318, "hoard_long_318.png", 0, 90)
view((2.5, -36.4, 330.5), (1, 0.05, 0), "hoard_view.png")
view((39.5, -36.4, 324.5), (0.5, 1.4, 0.6), "hoard_view_dome.png")
view((2.5, -36.4, 330.5), (1, 0.05, 0), "hoard_view_bright.png", gain=3.0)
view((15.5, -36.4, 330.5), (1, 0.12, 0.35), "hoard_view_field.png", gain=2.0)
view((45.5, -36.4, 306.0), (0, 0.0, 1), "hoard_view_gauge_house.png")
section("z", 45, "hoard_spur_long.png", 326, 360, yhi=-20)
view((45.5, -36.4, 336.5), (0, -0.02, 1), "hoard_view_spur.png", gain=2.0)
view((45.5, -36.4, 359.5), (0, 0.04, -1), "hoard_view_keeper.png", gain=2.0)
view((52.5, -36.5, 357.5), (-7, 0.3, -25), "hoard_view_south_window.png", fov=50, gain=2.0)
print("previews in", OUT)
