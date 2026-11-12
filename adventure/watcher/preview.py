"""Previews of the Watcher's Hall from the generator's cells (no world needed).

    uv run --with pillow --with numpy python3 adventure/watcher/preview.py [out dir]

Writes into adventure/watcher/preview/ (or the given dir):
  watcher_door.png       the first read from the hall door (feet y -39, eye 1.6 up), perspective,
                         shaded by the generator's own sky and block light flood fill
  watcher_door_tunnel.png the same line from 8 back in the spur: the reveal from the bottom up
  watcher_door_bright.png the door view with the exposure raised (to read the dark)
  watcher_profile.png    an orthographic elevation of the bust from the door side (looking +z),
                         lit by the flood fill, beside the bare silhouette (dark on pale)
  watcher_profile_far.png the far side (looking -z), lit
  watcher_plan.png       the plan: floors at walk level shaded by light, route cells ringed,
                         hidden light blocks as dots, shaft footprints outlined
  watcher_section.png    a section through her gaze line (z 424): hall, shafts A, C and D
  watcher_ring.png       from the ring walk behind her, looking at the crown rim
  watcher_ledge.png      from the ledge at feet +24 (Vermette's view): face and rosette near eye level
  watcher_entry_wall.png from the basin steps back at the entry wall: the door, the stair door, the ledge
Every view uses Minecraft's face shading (top 1.0, sides 0.8 / 0.6, bottom 0.5) and light curve.
"""
import math, pathlib, sys
import numpy as np
from PIL import Image

sys.argv = sys.argv[:1] + sys.argv[1:]
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUTDIR = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else HERE / "preview"
_argv = sys.argv
sys.argv = [sys.argv[0]]
import generate as G
sys.argv = _argv
OUTDIR.mkdir(parents=True, exist_ok=True)

COL = {
    "brown_terracotta": (77, 51, 36), "terracotta": (152, 94, 68), "cut_red_sandstone": (189, 102, 33),
    "red_sandstone": (181, 98, 31), "cut_sandstone": (217, 206, 159), "smooth_sandstone": (223, 214, 170),
    "smooth_sandstone_slab": (223, 214, 170), "smooth_sandstone_stairs": (223, 214, 170),
    "sandstone_wall": (216, 203, 155),
    "polished_blackstone": (53, 48, 56), "polished_blackstone_slab": (53, 48, 56), "iron_block": (222, 222, 222),
    "iron_trapdoor": (206, 206, 206), "iron_chain": (150, 152, 160), "calcite": (223, 224, 220),
    "prismarine": (99, 156, 151), "red_sand": (190, 102, 33), "mud": (60, 57, 61), "glass": (235, 240, 240),
    "water": (20, 30, 50), "deepslate_tiles": (54, 54, 55), "polished_deepslate": (72, 72, 73),
    "polished_basalt": (99, 98, 100), "cauldron": (73, 72, 74), "pointed_dripstone": (130, 104, 90),
    "soul_lantern": (90, 200, 210), "deepslate_bricks": (70, 70, 70), "rock": (60, 46, 38),
}
XA, XB, YA, YB, ZA, ZB = -104, -26, -46, 67, 326, 453
SH = (XB - XA, YB - YA, ZB - ZA)

FINAL = G.FINAL
names = ["air", "rock"] + sorted({b for b in FINAL.values() if G.key(b) not in ("air",)})
idx = {n: i for i, n in enumerate(names)}
kind = np.full(SH, 1, np.int16)            # rock by default
for c, b in FINAL.items():
    if XA <= c[0] < XB and YA <= c[1] < YB and ZA <= c[2] < ZB:
        kind[c[0] - XA, c[1] - YA, c[2] - ZA] = 0 if G.key(b) == "air" else idx[b]
for c, b in G.CUT_INT.items():
    if XA <= c[0] < XB and YA <= c[1] < YB and ZA <= c[2] < ZB and b == "air":
        kind[c[0] - XA, c[1] - YA, c[2] - ZA] = 0
LIGHT = np.zeros(SH, np.int8)
for d in (G.SKYL, G.BLIGHT):
    for c, v in d.items():
        if XA <= c[0] < XB and YA <= c[1] < YB and ZA <= c[2] < ZB:
            i = (c[0] - XA, c[1] - YA, c[2] - ZA)
            LIGHT[i] = max(LIGHT[i], v)
SKYONLY = np.zeros(SH, np.int8)
for c, v in G.SKYL.items():
    if XA <= c[0] < XB and YA <= c[1] < YB and ZA <= c[2] < ZB:
        SKYONLY[c[0] - XA, c[1] - YA, c[2] - ZA] = v


def base_col(n):
    if n == "rock":
        return COL["rock"]
    k = G.key(n)
    return COL.get(k, (200, 60, 200))


PAL = np.array([base_col(n) if n != "air" else (0, 0, 0) for n in names], float)
NN = len(names)
# per-kind hit shapes: 0 full, 1 never (light), 2 bottom slab, 3 top slab, 4 chain y, 5 chain x,
# 6 trapdoor plate (by facing), 7 stairs (by facing/half), 8 thin (dripstone), 9 water surface
SHAPE = np.zeros(NN, np.int8)
PARAM = [None] * NN
for i, n in enumerate(names):
    k = G.key(n)
    if k == "light" or n == "air":
        SHAPE[i] = 1
    elif "slab[type=bottom" in n:
        SHAPE[i] = 2
    elif "slab[type=top" in n:
        SHAPE[i] = 3
    elif k == "iron_chain":
        SHAPE[i] = 4 if "axis=y" in n else 5
    elif k == "iron_trapdoor":
        SHAPE[i] = 6
        f = n.split("facing=")[1].split(",")[0]
        PARAM[i] = (f, "open=true" in n, "half=top" in n)
    elif k.endswith("_stairs"):
        SHAPE[i] = 7
        PARAM[i] = (n.split("facing=")[1].split(",")[0], n.split("half=")[1].split(",")[0])
    elif k in ("pointed_dripstone", "soul_lantern"):
        SHAPE[i] = 8
    elif k == "water":
        SHAPE[i] = 9


def curve(L):
    """Minecraft's light map at the default brightness: the dim curve, lifted halfway to its gamma."""
    f = np.asarray(L, float) / 15.0
    b = f / (4 - 3 * f)
    return b + ((1 - (1 - b) ** 4) - b) * 0.5


def hit_test(k, f):
    """f: fractional position (n,3) inside the cell; returns bool mask of rays that hit the shape."""
    s = SHAPE[k]
    hit = np.zeros(len(k), bool)
    m = s == 0
    hit |= m
    hit |= (s == 2) & (f[:, 1] < 0.5)
    hit |= (s == 3) & (f[:, 1] >= 0.5)
    hit |= (s == 4) & (np.abs(f[:, 0] - 0.5) < 0.12) & (np.abs(f[:, 2] - 0.5) < 0.12)
    hit |= (s == 5) & (np.abs(f[:, 1] - 0.5) < 0.12) & (np.abs(f[:, 2] - 0.5) < 0.12)
    hit |= (s == 8) & (np.abs(f[:, 0] - 0.5) < 0.2) & (np.abs(f[:, 2] - 0.5) < 0.2)
    hit |= (s == 9) & (f[:, 1] < 0.88)
    for i in np.unique(k[(s == 6) | (s == 7)]):
        sel = k == i
        p = PARAM[i]
        if SHAPE[i] == 6:
            fac, op, top = p
            t = 3 / 16
            if not op:
                h = (f[sel, 1] >= 1 - t) if top else (f[sel, 1] < t)
            elif fac == "north":
                h = f[sel, 2] >= 1 - t
            elif fac == "south":
                h = f[sel, 2] < t
            elif fac == "east":
                h = f[sel, 0] < t
            else:
                h = f[sel, 0] >= 1 - t
        else:
            fac, half = p
            low = f[sel, 1] < 0.5
            base = low if half == "bottom" else ~low
            if fac == "east":
                side = f[sel, 0] >= 0.5
            elif fac == "west":
                side = f[sel, 0] < 0.5
            elif fac == "south":
                side = f[sel, 2] >= 0.5
            else:
                side = f[sel, 2] < 0.5
            h = base | side
        hit[sel] = h
    return hit


def texture(k, f, normal_axis):
    """A small value texture so a disc, a token's holes and a course line read."""
    n = np.ones(len(k))
    nm = np.array([names[i] for i in k]) if len(k) else np.array([])
    u = np.where(normal_axis == 0, f[:, 2], f[:, 0])
    v = np.where(normal_axis == 1, f[:, 2], f[:, 1])
    is_tr = np.array([G.key(x) == "iron_trapdoor" for x in nm], bool) if len(k) else np.zeros(0, bool)
    holes = ((np.abs(((u * 4) % 2) - 1) < 0.35) & (np.abs(((v * 4) % 2) - 1) < 0.35))
    n = np.where(is_tr & holes, 0.18, n)
    is_iron = np.array([G.key(x) == "iron_block" for x in nm], bool) if len(k) else np.zeros(0, bool)
    rim = (np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) < 0.07)
    n = np.where(is_iron & rim, 0.72, n)
    is_cut = np.array([G.key(x) in ("cut_sandstone", "cut_red_sandstone") for x in nm], bool) if len(k) else np.zeros(0, bool)
    n = np.where(is_cut & (np.abs(v - 0.5) < 0.04), 0.85, n)
    return n


def march(origins, dirs, step=0.04, maxd=95.0, gain=1.0, sky_only=False, flat=False):
    p = origins.astype(float).copy()
    d = dirs / np.linalg.norm(dirs, axis=1, keepdims=True)
    N = len(p)
    col = np.zeros((N, 3))
    alive = np.ones(N, bool)
    wgt = np.ones(N)
    prev = np.floor(p).astype(int)
    LA = SKYONLY if sky_only else LIGHT
    if flat:
        LA = np.full(SH, 12, np.int8)
    for _ in range(int(maxd / step)):
        if not alive.any():
            break
        a = np.nonzero(alive)[0]
        p[a] += d[a] * step
        c = np.floor(p[a]).astype(int)
        cx, cy, cz = c[:, 0] - XA, c[:, 1] - YA, c[:, 2] - ZA
        inb = (cx >= 0) & (cx < SH[0]) & (cy >= 0) & (cy < SH[1]) & (cz >= 0) & (cz < SH[2])
        k = np.ones(len(a), int)
        k[inb] = kind[cx[inb], cy[inb], cz[inb]]
        f = p[a] - c
        cand = k != 0
        h = np.zeros(len(a), bool)
        if cand.any():
            h[cand] = hit_test(k[cand], f[cand])
        out = ~inb
        if out.any():
            col[a[out]] += 3 * wgt[a[out]][:, None]
            alive[a[out]] = False
        h &= inb
        if not h.any():
            prev[a] = c
            continue
        ah = a[h]
        ch = c[h]
        pv = prev[ah]
        diff = ch - pv
        axis = np.argmax(np.abs(diff), axis=1)
        axis = np.where(np.abs(diff).sum(axis=1) == 0, np.argmax(np.abs(d[ah]), axis=1), axis)
        sgn = np.where(np.abs(diff).sum(axis=1) == 0, -np.sign(d[ah][np.arange(len(ah)), axis]),
                       -np.sign(diff[np.arange(len(ah)), axis]))
        # light from the open cell the ray came from (or the cell itself for see-through shapes)
        lp = np.where(SHAPE[k[h]][:, None] == 0, pv, ch)
        lx, ly, lz = lp[:, 0] - XA, lp[:, 1] - YA, lp[:, 2] - ZA
        okl = (lx >= 0) & (lx < SH[0]) & (ly >= 0) & (ly < SH[1]) & (lz >= 0) & (lz < SH[2])
        L = np.zeros(len(ah))
        L[okl] = LA[lx[okl], ly[okl], lz[okl]]
        L = np.maximum(L, LA[np.clip(ch[:, 0] - XA, 0, SH[0] - 1), np.clip(ch[:, 1] - YA, 0, SH[1] - 1),
                             np.clip(ch[:, 2] - ZA, 0, SH[2] - 1)] * (SHAPE[k[h]] != 0))
        face = np.where(axis == 1, np.where(sgn > 0, 1.0, 0.5), np.where(axis == 2, 0.8, 0.6))
        br = 0.035 + 0.965 * curve(L)
        tex = texture(k[h], f[h], axis)
        isw = SHAPE[k[h]] == 9
        colh = PAL[k[h]] * (br * face * tex)[:, None]
        col[ah] += colh * wgt[ah][:, None] * np.where(isw, 0.6, 1.0)[:, None]
        # water: a dark mirror
        wa = ah[isw]
        if len(wa):
            wgt[wa] *= 0.35
            d[wa, 1] *= -1
            p[wa, 1] = np.floor(p[wa, 1]) + 0.9
        stop = ah[~isw]
        alive[stop] = False
        prev[a] = c
    return np.clip(col * gain, 0, 255)


def perspective(eye, look, name, w=720, h=480, fov=70, gain=1.0, sky_only=False):
    fwd = np.array(look, float); fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    t = math.tan(math.radians(fov / 2))
    ii, jj = np.meshgrid(np.arange(w), np.arange(h))
    px = (ii + 0.5) / w * 2 - 1
    py = 1 - (jj + 0.5) / h * 2
    dd = fwd[None, None] + px[..., None] * t * right + py[..., None] * t * (h / w) * up
    dd = dd.reshape(-1, 3)
    org = np.tile(np.array(eye, float), (len(dd), 1))
    img = march(org, dd, gain=gain, sky_only=sky_only).reshape(h, w, 3).astype(np.uint8)
    Image.fromarray(img).save(OUTDIR / name)


def ortho(x0, x1, y0, y1, zstart, dz, name, ppb=12, gain=1.0, flat=False):
    W, H = (x1 - x0) * ppb, (y1 - y0) * ppb
    ii, jj = np.meshgrid(np.arange(W), np.arange(H))
    X = x0 + (ii + 0.5) / ppb
    Y = y1 - (jj + 0.5) / ppb
    org = np.stack([X.ravel(), Y.ravel(), np.full(X.size, zstart)], 1)
    dd = np.tile(np.array([0.0, 0.0, dz]), (len(org), 1))
    img = march(org, dd, step=0.05, maxd=40, gain=gain, flat=flat).reshape(H, W, 3)
    if dz > 0:
        img = img[:, ::-1]          # looking +z, +x is on the viewer's left
    return img


def silhouette(x0, x1, y0, y1, ppb=12):
    W, H = (x1 - x0) * ppb, (y1 - y0) * ppb
    img = np.full((H, W, 3), 236, np.uint8)
    for (x, y, z) in G.STAT:
        for kk in range(1):
            pass
    ii, jj = np.meshgrid(np.arange(W), np.arange(H))
    X = x0 + (ii + 0.5) / ppb
    Y = y1 - (jj + 0.5) / ppb
    cx, cy = np.floor(X).astype(int), np.floor(Y).astype(int)
    fx, fy = X - cx, Y - cy
    shapes = {}
    for (x, y, z), b in G.STAT_BLOCK.items():
        shapes.setdefault((x, y), []).append(b)
    for (x, y, z), b in list(G.HANG.items()) + list(G.DECO.items()):
        if G.key(b) in ("iron_chain", "iron_trapdoor"):
            shapes.setdefault((x, y), []).append(b)
    mask = np.zeros((H, W), bool)
    for (x, y), bl in shapes.items():
        sel = (cx == x) & (cy == y)
        if not sel.any():
            continue
        m = np.zeros(sel.sum(), bool)
        for b in bl:
            fxs, fys = fx[sel], fy[sel]
            if "slab[type=bottom" in b:
                m |= fys < 0.5
            elif "slab[type=top" in b:
                m |= fys >= 0.5
            elif "_stairs" in b:
                fac = b.split("facing=")[1].split(",")[0]
                low = fys < 0.5
                base = low if "half=bottom" in b else ~low
                m |= base | ((fxs >= 0.5) if fac == "east" else (fxs < 0.5))
            elif G.key(b) == "iron_chain":
                m |= np.abs(fxs - 0.5) < 0.12
            elif G.key(b) == "iron_trapdoor":
                m |= np.ones_like(fxs, bool) if "open=true" in b and ("north" in b or "south" in b) else np.zeros_like(fxs, bool)
            else:
                m |= True
        mask[sel] = m
    img[mask] = (28, 24, 22)
    return img[:, ::-1]             # as the visitor sees it: +x on the left


def label_strip(img, ppb, y0, y1):
    """Tick marks every 5 rows on the left edge (y labels are the row heights)."""
    for y in range(y0, y1 + 1):
        r = (y1 - y) * ppb
        if 0 <= r < img.shape[0] and y % 5 == 0:
            img[r:r + 1, :10] = (255, 80, 60)
    return img


def plan():
    x0, x1, z0, z1 = -100, -30, 326, 450
    ppb = 6
    W, H = (x1 - x0 + 1) * ppb, (z1 - z0 + 1) * ppb
    img = np.zeros((H, W, 3), np.uint8)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            col = np.array(COL["rock"]) * 0.35
            for y in range(-36, -44, -1):
                c = (x, y, z)
                b = FINAL.get(c)
                if b is None:
                    if (x, y, z) in G.CUT_INT:
                        continue
                    break
                k = G.key(b)
                if k in ("air", "light"):
                    continue
                L = max(G.lvl((x, y + 1, z)), G.lvl(c) if k in ("water", "iron_chain") else 0)
                col = np.array(base_col(b), float) * (0.12 + 0.88 * curve(L))
                break
            img[(z - z0) * ppb:(z - z0 + 1) * ppb, (x - x0) * ppb:(x - x0 + 1) * ppb] = np.clip(col, 0, 255)
    for (x, y, z) in G.STAT:
        if y == -30:
            img[(z - z0) * ppb + 1:(z - z0 + 1) * ppb - 1, (x - x0) * ppb + 1:(x - x0 + 1) * ppb - 1] = (150, 140, 110)
    for c in G.ROUTE:
        x, z = c[0], c[2]
        img[(z - z0) * ppb + 2:(z - z0) * ppb + 4, (x - x0) * ppb + 2:(x - x0) * ppb + 4] = (90, 160, 90)
    for c in G.LIGHTS:
        x, z = c[0], c[2]
        img[(z - z0) * ppb + 1:(z - z0 + 1) * ppb - 1, (x - x0) * ppb + 1:(x - x0 + 1) * ppb - 1] = (255, 190, 80)
    for nm, (a0, a1, b0, b1) in G.SHAFTS.items():
        for x in range(a0, a1 + 1):
            for z in (b0, b1):
                img[(z - z0) * ppb:(z - z0 + 1) * ppb, (x - x0) * ppb:(x - x0 + 1) * ppb, 2] = 255
        for z in range(b0, b1 + 1):
            for x in (a0, a1):
                img[(z - z0) * ppb:(z - z0 + 1) * ppb, (x - x0) * ppb:(x - x0 + 1) * ppb, 2] = 255
    Image.fromarray(img).save(OUTDIR / "watcher_plan.png")


def section(zc, name, ppb=5):
    x0, x1, y0, y1 = -100, -30, -45, 66
    W, H = (x1 - x0 + 1) * ppb, (y1 - y0 + 1) * ppb
    img = np.zeros((H, W, 3), np.uint8)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            c = (x, y, zc)
            b = FINAL.get(c)
            if b is None:
                col = np.array(COL["rock"]) * 0.5
            elif G.key(b) in ("air", "light"):
                L = G.lvl(c)
                col = np.array([16, 14, 18]) + np.array([230, 215, 180]) * curve(L) * 0.7
            else:
                col = np.array(base_col(b), float) * (0.3 + 0.7 * curve(max([G.lvl((x + d[0], y + d[1], zc + d[2])) for d in G.N6] + [0])))
            img[(y1 - y) * ppb:(y1 - y + 1) * ppb, (x - x0) * ppb:(x - x0 + 1) * ppb] = np.clip(col, 0, 255)
    Image.fromarray(img).save(OUTDIR / name)


QUICK = "--quick" in sys.argv
EYE = (-64.5, -37.4, 384.3)
if QUICK:
    prof = ortho(-81, -46, -40, 5, 400.0, 1.0, None)
    sil = silhouette(-81, -46, -40, 5)
    both = np.concatenate([label_strip(prof.astype(np.uint8), 12, -40, 5), np.full((prof.shape[0], 8, 3), 255, np.uint8), sil], 1)
    Image.fromarray(both.astype(np.uint8)).save(OUTDIR / "watcher_profile.png")
    perspective(EYE, np.array([-63.0, -8.0, 424.0]) - np.array(EYE), "watcher_door_head.png", w=560, h=560, fov=40, gain=1.6)
    Image.fromarray(silhouette(-77, -49, -22, 4, ppb=20)).save(OUTDIR / "watcher_head_silhouette.png")
    hf = ortho(-77, -49, -22, 4, 405.0, 1.0, None, ppb=20, flat=True).astype(np.uint8)
    for k in range(0, hf.shape[1], 20):
        hf[:, k] = (hf[:, k] * 0.6 + np.array([90, 30, 30]) * 0.4).astype(np.uint8)
    for k in range(0, hf.shape[0], 20):
        hf[k, :] = (hf[k, :] * 0.6 + np.array([90, 30, 30]) * 0.4).astype(np.uint8)
    Image.fromarray(hf).save(OUTDIR / "watcher_head_flat.png")
    LEDGE_EYE = (-63.5, G.LEDGE_FEET + 1.6, 385.5)
    perspective(LEDGE_EYE, np.array([-61.0, -9.0, 424.0]) - np.array(LEDGE_EYE), "watcher_ledge.png", w=560, h=420, fov=62)
    sys.exit(0)
TARGET = np.array([-63.5, -14.0, 424.0])
perspective(EYE, TARGET - np.array(EYE), "watcher_door.png", fov=72)
perspective(EYE, TARGET - np.array(EYE), "watcher_door_bright.png", fov=72, gain=3.0)
perspective((-64.5, -37.4, 377.0), (0, 0.06, 1), "watcher_door_tunnel.png", fov=60)
perspective((-77.5, -39.4, 438.5), np.array([-64.0, -2.0, 424.0]) - np.array([-77.5, -39.4, 438.5]), "watcher_ring.png", fov=70)
LEDGE_EYE = (-63.5, G.LEDGE_FEET + 1.6, 385.5)
perspective(LEDGE_EYE, np.array([-61.0, -9.0, 424.0]) - np.array(LEDGE_EYE), "watcher_ledge.png", fov=62)
perspective((-62.0, -37.4, 404.0), np.array([-66.0, -24.0, 384.0]) - np.array([-62.0, -37.4, 404.0]), "watcher_entry_wall.png", fov=75, gain=2.0)
prof = ortho(-81, -46, -40, 5, 400.0, 1.0, None)
sil = silhouette(-81, -46, -40, 5)
both = np.concatenate([label_strip(prof.astype(np.uint8), 12, -40, 5), np.full((prof.shape[0], 8, 3), 255, np.uint8), sil], 1)
Image.fromarray(both.astype(np.uint8)).save(OUTDIR / "watcher_profile.png")
far = ortho(-81, -46, -40, 5, 448.0, -1.0, None)
Image.fromarray(far.astype(np.uint8)).save(OUTDIR / "watcher_profile_far.png")
plan()
section(424, "watcher_section.png")
print("previews in", OUTDIR)
