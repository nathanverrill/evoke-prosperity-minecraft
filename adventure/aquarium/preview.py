"""Previews of the Aquarium from the generator's cells (no world needed).

    uv run --with pillow --with numpy python3 adventure/aquarium/preview.py <out dir>

Writes aquarium_plan.png (the walk levels from above beside the lens from
above), aquarium_ns.png and aquarium_ew.png (sections through the shrine),
and views: aquarium_view_door.png (out of the tube, west under the roof
plate), aquarium_view_release.png (the first read from the balcony, on
axis), aquarium_view_up.png (from the sanctum, up through the crown and the
oculus), aquarium_view_glass.png (from the glass walk, up and out). Light
is the generator's block-light map run through Minecraft's brightness
curve; water is a dark medium the rays pass through, glass clear, stained
glass tinted. A *_nv.png twin of each view is lifted as if by the held
lantern's night vision.
"""
import sys, math, pathlib
import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import generate as G

OUT = pathlib.Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

COL = {
    "deepslate": (80, 80, 86), "cobbled_deepslate": (77, 77, 81), "polished_deepslate": (72, 72, 74),
    "glass": (205, 225, 220), "smooth_sandstone": (223, 214, 170), "cut_sandstone": (217, 206, 159),
    "smooth_sandstone_slab": (223, 214, 170), "cut_sandstone_slab": (217, 206, 159), "packed_mud": (142, 106, 79),
    "gold_block": (246, 208, 61), "raw_gold_block": (221, 169, 46), "dark_oak_planks": (66, 43, 20),
    "dark_oak_stairs": (66, 43, 20), "ochre_froglight": (251, 245, 207), "sea_lantern": (172, 199, 190),
    "pearlescent_froglight": (245, 220, 240), "sculk": (12, 29, 36), "kelp_plant": (87, 130, 42),
    "kelp": (87, 130, 42), "seagrass": (51, 128, 0), "tall_seagrass": (51, 128, 0),
    "tube_coral_block": (49, 87, 207), "bubble_coral_block": (165, 26, 162), "brain_coral_block": (207, 91, 159),
    "tube_coral_fan": (49, 87, 207), "bubble_coral_fan": (160, 30, 160), "brain_coral_fan": (207, 91, 159),
    "tube_coral": (49, 87, 207), "bubble_coral": (160, 30, 160), "brain_coral": (207, 91, 159),
    "sea_pickle": (90, 97, 39), "amethyst_cluster": (163, 126, 207), "large_amethyst_bud": (163, 126, 207),
    "light_blue_stained_glass": (102, 153, 216), "cyan_stained_glass": (76, 127, 153),
    "pink_stained_glass": (242, 127, 165), "light_blue_stained_glass_pane": (102, 153, 216),
    "pink_stained_glass_pane": (242, 127, 165), "water": (20, 40, 90), "air": (0, 0, 0),
}
AMBER_RGB = (255, 170, 70)
SEA_RGB = (150, 230, 235)


def key(b):
    return b.split("[")[0]


CELLS = dict(G.FINAL)
XA, YA, ZA = G.X0, G.YB, G.Z0
SH = (G.X1 - G.X0 + 1, G.YT - G.YB + 1, G.Z1 - G.Z0 + 1)
names = sorted({key(b) for b in CELLS.values()})
idx = {n: i for i, n in enumerate(names)}
KIND = np.zeros(SH, np.int16)
SLAB = np.zeros(SH, np.int8)
for c, b in CELLS.items():
    KIND[c[0] - XA, c[1] - YA, c[2] - ZA] = idx[key(b)]
    if "slab[type=bottom]" in b:
        SLAB[c[0] - XA, c[1] - YA, c[2] - ZA] = 1
    elif "slab[type=top]" in b:
        SLAB[c[0] - XA, c[1] - YA, c[2] - ZA] = 2
LIGHT = np.zeros(SH, np.float32)
for c, l in G.LIGHT.items():
    if c in CELLS:
        LIGHT[c[0] - XA, c[1] - YA, c[2] - ZA] = l
AIR_I, WATER_I = idx["air"], idx["water"]
emit_names = {"light"}
pal = np.array([COL.get(n, (200, 0, 200)) for n in names], float)
emit = np.array([0 if n == "light" else G.EMIT.get(n, 0) or (9 if n == "sea_pickle" else 0) for n in names], float)
pal[idx["ochre_froglight"]] = AMBER_RGB
pal[idx["sea_lantern"]] = SEA_RGB
clear = np.zeros(len(names), bool)
for n in names:
    if n in ("air", "water", "glass", "light"):
        clear[idx[n]] = True
tint = np.zeros(len(names), bool)
for n in names:
    if "stained_glass" in n:
        tint[idx[n]] = True
thin = np.array([any(t in n for t in ("pane", "kelp", "seagrass", "coral_fan", "_coral", "pickle", "amethyst", "bud"))
                 and not n.endswith("_block") for n in names])


def bright(l):
    f = l / 15.0
    return 0.035 + 0.965 * (f / (4 - 3 * f))


def scale(img, k):
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


# ---------------------------------------------------------------- plan and sections
def shade_cell(c, b):
    col = np.array(COL.get(key(b), (200, 0, 200)), float)
    if key(b) == "ochre_froglight":
        return np.array(AMBER_RGB, float)
    if key(b) in ("sea_lantern", "pearlescent_froglight"):
        return np.array(SEA_RGB, float)
    i = (c[0] - XA, c[1] - YA, c[2] - ZA)
    l = 0
    for d in ((0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
        j = (i[0] + d[0], i[1] + d[1], i[2] + d[2])
        if 0 <= j[0] < SH[0] and 0 <= j[1] < SH[1] and 0 <= j[2] < SH[2]:
            l = max(l, LIGHT[j])
    return col * (0.3 + 0.7 * bright(l))


def plan():
    W, H = G.X1 - G.X0 + 1, G.Z1 - G.Z0 + 1
    a = np.zeros((H, W, 3), np.uint8)
    b = np.zeros((H, W, 3), np.uint8)
    for x in range(G.X0, G.X1 + 1):
        for z in range(G.Z0, G.Z1 + 1):
            depth = 0
            for y in range(G.RY1, G.YB - 1, -1):
                blk = CELLS.get((x, y, z))
                if blk == "air" or blk.startswith("light["):
                    continue
                if blk == "water":
                    depth += 1
                    if depth < 4:
                        continue
                col = shade_cell((x, y, z), blk) * (0.55 + 0.45 * (y - G.YB) / 46)
                if depth:
                    col = col * 0.5 + np.array(COL["water"]) * 0.5
                a[z - G.Z0, x - G.X0] = np.clip(col, 0, 255)
                break
            for y in range(G.WTOP, G.YB - 1, -1):
                blk = CELLS.get((x, y, z))
                if blk in ("water", "air", "glass") or blk.startswith("light["):
                    continue
                col = shade_cell((x, y, z), blk) * (0.35 + 0.65 * (y - G.YB) / 67)
                b[z - G.Z0, x - G.X0] = np.clip(col, 0, 255)
                break
    img = np.concatenate([a, np.full((H, 3, 3), 255, np.uint8), b], axis=1)
    scale(Image.fromarray(img), 5).save(OUT / "aquarium_plan.png")


def section(axis, at, name):
    lo, hi = (G.X0, G.X1) if axis == "x" else (G.Z0, G.Z1)
    W, H = hi - lo + 1, G.YT - G.YB + 1
    a = np.zeros((H, W, 3), np.uint8)
    for u in range(lo, hi + 1):
        for y in range(G.YB, G.YT + 1):
            c = (u, y, at) if axis == "x" else (at, y, u)
            blk = CELLS.get(c)
            i = (c[0] - XA, c[1] - YA, c[2] - ZA)
            l = LIGHT[i]
            if blk == "air" or blk.startswith("light["):
                col = np.array([14, 15, 20]) + np.array([200, 190, 160]) * bright(l) * 0.5
            elif blk == "water":
                col = np.array([10, 22, 48]) + np.array([90, 180, 200]) * bright(l) * 0.6
            else:
                col = shade_cell(c, blk)
            a[G.YT - y, u - lo] = np.clip(col, 0, 255)
    scale(Image.fromarray(a), 6).save(OUT / name)


# ---------------------------------------------------------------- views
def view(eye, look, name, w=440, h=300, fov=80, nv=False, maxd=150.0):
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
    N = d.shape[0]
    p = np.tile(np.array(eye, float), (N, 1))
    col = np.zeros((N, 3))
    wgt = np.ones(N)
    alive = np.ones(N, bool)
    step = 0.1
    prev = np.floor(p).astype(int)
    floor_l = 0.35 if nv else 0.0
    for _ in range(int(maxd / step)):
        if not alive.any():
            break
        p[alive] += d[alive] * step
        c = np.floor(p).astype(int)
        cx, cy, cz = c[:, 0] - XA, c[:, 1] - YA, c[:, 2] - ZA
        inb = (cx >= 0) & (cx < SH[0]) & (cy >= 0) & (cy < SH[1]) & (cz >= 0) & (cz < SH[2])
        k = np.full(N, idx["deepslate"])
        k[inb] = KIND[cx[inb], cy[inb], cz[inb]]
        L = np.zeros(N)
        L[inb] = LIGHT[cx[inb], cy[inb], cz[inb]]
        br = np.maximum(bright(L), floor_l)
        # media: water glows faintly with the light it holds and swallows what is behind
        inw = alive & (k == WATER_I)
        if inw.any():
            g = (0.012 + 0.05 * br[inw]) * step
            col[inw] += (wgt[inw] * g)[:, None] * np.array([40, 120, 150])
            wgt[inw] *= math.exp(-0.035 * step)
        ina = alive & ((k == AIR_I) | (k == idx["light"]))
        if ina.any() and not nv:
            col[ina] += (wgt[ina] * 0.0025 * step * br[ina] * (1 + 2 * (p[ina, 1] < G.F + 3)))[:, None] * np.array([120, 160, 190])
        moved = np.any(c != prev, axis=1)
        tg = alive & moved & tint[k]
        if tg.any():
            e = emit[k[tg]] > 0
            col[tg] += (wgt[tg] * 0.35 * np.maximum(br[tg], 0.6))[:, None] * pal[k[tg]]
            wgt[tg] *= 0.55
        gl = alive & moved & (k == idx["glass"])
        if gl.any():
            col[gl] += (wgt[gl] * 0.04)[:, None] * np.array([150, 200, 190]) * br[gl, None]
            wgt[gl] *= 0.9
        solid = alive & ~clear[k] & ~tint[k]
        th = thin[k] & (np.abs(p[:, 0] % 1 - 0.5) > 0.3) & (np.abs(p[:, 2] % 1 - 0.5) > 0.3)
        solid &= ~th
        sl = np.zeros(N, np.int8)
        sl[inb] = SLAB[cx[inb], cy[inb], cz[inb]]
        fy = p[:, 1] % 1
        solid &= ~((sl == 1) & (fy > 0.5)) & ~((sl == 2) & (fy < 0.5))
        if solid.any():
            # light from the cell the ray came from; face shade by the axis crossed
            q = prev[solid]
            qx, qy, qz = q[:, 0] - XA, q[:, 1] - YA, q[:, 2] - ZA
            qin = (qx >= 0) & (qx < SH[0]) & (qy >= 0) & (qy < SH[1]) & (qz >= 0) & (qz < SH[2])
            Lq = np.zeros(solid.sum())
            Lq[qin] = LIGHT[qx[qin], qy[qin], qz[qin]]
            bq = np.maximum(bright(Lq), floor_l)
            axis = np.argmax(np.abs(c[solid] - q), axis=1)
            face = np.where(axis == 1, 1.0, np.where(axis == 0, 0.8, 0.65))
            ks = k[solid]
            e = emit[ks]
            shade = np.where(e > 0, 0.6 + 0.4 * e / 15.0, bq * face)
            col[solid] += (wgt[solid] * shade)[:, None] * pal[ks]
            alive[solid] = False
        prev = c
    img = np.clip(col.reshape(h, w, 3), 0, 255).astype(np.uint8)
    Image.fromarray(img).resize((w * 2, h * 2), Image.BILINEAR).save(OUT / name)


plan()
section("z", 45, "aquarium_ns.png")
section("x", 457, "aquarium_ew.png")
VIEWS = {
    "door": ((53.5, -36.4, 421.6), (-1, 0.02, 0.15)),
    "release": ((45.5, -36.4, 433.3), (0, 0.02, 1)),
    "plate": ((35.5, -46.4, 480.5), (0.45, 0.22, -1)),
    "shrine": ((45.5, -30.0, 432.0), (0, -0.12, 1)),
    "up": ((45.5, -55.4, 453.6), (0, 1, 0.12)),
    "glass": ((11.5, -56.4, 466.5), (-1, 0.32, -0.25)),
    "court": ((62.5, -56.4, 478.5), (-0.55, 0.28, -1)),
}
only = sys.argv[2:] or list(VIEWS)
for n in only:
    eye, look = VIEWS[n]
    view(eye, look, f"aquarium_view_{n}.png")
    view(eye, look, f"aquarium_view_{n}_nv.png", nv=True)
print("previews in", OUT)
