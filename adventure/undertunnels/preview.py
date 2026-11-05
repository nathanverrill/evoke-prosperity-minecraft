"""Previews of the passages, from generate.py --dump.

    uv run --with pillow --with numpy python adventure/undertunnels/preview.py cells.pkl <out prefix>

Writes <prefix>_plan_<tunnel>.png (top-down: the floor and what stands on it,
shaded by the block light at the feet, the beats ringed, and the floor
profile underneath) and <prefix>_view_<tunnel>_<n>.png (a walking view at
eye height from each beat, looking along the walk, lit by the block light).
"""
import math, pickle, sys
import numpy as np
from PIL import Image, ImageDraw

D = pickle.load(open(sys.argv[1], "rb"))
PRE = sys.argv[2]
ALL, LIGHT, COLS, BEATS, INTERIOR = D["ALL"], D["LIGHT"], D["COLS"], D["BEATS"], D["INTERIOR"]

C = {
    "deepslate": (78, 78, 84), "cobbled_deepslate": (84, 84, 88), "tuff": (108, 109, 101), "moss_block": (89, 110, 45),
    "rooted_dirt": (138, 100, 75), "polished_deepslate": (72, 72, 74), "deepslate_tiles": (56, 56, 58),
    "deepslate_bricks": (70, 70, 72), "cracked_deepslate_bricks": (64, 64, 66), "polished_basalt": (110, 110, 116),
    "mangrove_roots": (90, 70, 40), "stripped_mangrove_log": (180, 90, 80), "calcite": (222, 222, 216),
    "clay": (160, 166, 179), "water": (40, 70, 190), "glow_lichen": (112, 140, 120), "hanging_roots": (160, 110, 85),
    "pointed_dripstone": (130, 100, 85), "cave_vines": (230, 170, 40), "cave_vines_plant": (100, 120, 40),
    "soul_lantern": (90, 200, 220), "lantern": (250, 200, 90), "iron_chain": (60, 60, 70), "iron_bars": (110, 110, 110),
    "waxed_exposed_copper": (161, 125, 103), "waxed_exposed_cut_copper": (154, 121, 101),
    "waxed_weathered_copper": (108, 153, 110), "waxed_weathered_cut_copper": (109, 145, 107),
    "waxed_oxidized_copper": (82, 162, 132), "waxed_oxidized_cut_copper": (80, 153, 126),
    "waxed_exposed_copper_bulb": (250, 190, 120), "waxed_oxidized_copper_bulb": (70, 130, 110),
    "water_cauldron": (60, 60, 70), "lightning_rod": (200, 120, 90), "red_carpet": (160, 39, 34),
    "barrel": (130, 95, 55), "gravel": (131, 127, 126), "stripped_spruce_log": (115, 89, 52),
    "grindstone": (140, 140, 140), "amethyst_block": (133, 97, 191), "small_amethyst_bud": (160, 120, 220),
    "medium_amethyst_bud": (170, 130, 225), "large_amethyst_bud": (180, 140, 230), "amethyst_cluster": (200, 160, 240),
    "polished_tuff": (98, 104, 100), "tuff_bricks": (98, 102, 92), "stone_bricks": (122, 121, 122),
    "mossy_stone_bricks": (115, 121, 105), "spruce_planks": (114, 84, 48), "glass": (190, 220, 230),
    "seagrass": (50, 120, 40), "sea_pickle": (120, 200, 110), "polished_deepslate_slab": (72, 72, 74),
    "cobbled_deepslate_slab": (84, 84, 88), "tuff_slab": (108, 109, 101), "polished_tuff_slab": (98, 104, 100),
    "air": (0, 0, 0),
}
EMIT = ("lantern", "soul_lantern", "glow_lichen", "cave_vines", "waxed_exposed_copper_bulb", "sea_pickle", "amethyst_cluster")
ROCK = (40, 40, 44)


def base(b):
    return b.split("[")[0]


def col(b):
    n = base(b)
    if n in C:
        return C[n]
    if n.endswith("_slab"):
        return C.get(n[:-5], (120, 120, 120))
    return (200, 0, 200)


def shade(rgb, lv, emit=False):
    if emit:
        return tuple(min(255, int(v * 1.15)) for v in rgb)
    k = 0.08 + 0.92 * (max(0, lv) / 15) ** 1.4
    return tuple(int(v * k) for v in rgb)


# ------------------------------------------------------------------ plans
for name in D["ORDER"]:
    cols = {k: c for k, c in COLS.items() if c["t"] == name}
    xs = [k[0] for k in cols]; zs = [k[1] for k in cols]
    x0, x1, z0, z1 = min(xs) - 3, max(xs) + 3, min(zs) - 3, max(zs) + 3
    S = 6
    W, Hh = (x1 - x0 + 1) * S, (z1 - z0 + 1) * S
    prof_h = 120
    img = Image.new("RGB", (max(W, 600), Hh + prof_h + 20), (20, 20, 22))
    dr = ImageDraw.Draw(img)
    for (x, z), c in cols.items():
        b0 = c["base"]
        top = None
        for y in range(b0 - 2, b0 + 3):          # what you see looking down: the first thing above the floor
            b = ALL.get((x, y, z))
            if b and b != "air" and (x, y + 1, z) in INTERIOR:
                top = (y, b)
        for y in range(b0, b0 + 3):
            b = ALL.get((x, y, z))
            if b and b != "air" and not b.startswith(("glow_lichen",)):
                top = (y, b)
                break
        if top is None:
            top = (b0 - 1, ALL.get((x, b0 - 1, z), "deepslate"))
        lv = LIGHT.get((x, c["base"], z), LIGHT.get((x, c["base"] + 1, z), 0))
        rgb = shade(col(top[1]), 13, base(top[1]) in EMIT)
        dr.rectangle([(x - x0) * S, (z - z0) * S, (x - x0 + 1) * S - 1, (z - z0 + 1) * S - 1], fill=rgb)
    # walls seen from above: shell cells at feet height
    for (x, y, z), b in ALL.items():
        if x0 <= x <= x1 and z0 <= z <= z1 and (x, z) not in COLS:
            near = [COLS.get((x + a, z + e)) for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            near = [n for n in near if n and n["t"] == name]
            if near and y == near[0]["base"] + 1:
                rgb = shade(col(b), 7, base(b) in EMIT)
                dr.rectangle([(x - x0) * S + 1, (z - z0) * S + 1, (x - x0 + 1) * S - 2, (z - z0 + 1) * S - 2], fill=rgb)
    g = D["GEO"][name]["samples"]
    dr.line([((x - x0 + 0.5) * S, (z - z0 + 0.5) * S) for x, z, s in g], fill=(255, 255, 255), width=1)
    for (n, label, cell, t, s) in BEATS:
        if n != name:
            continue
        cx, cz = (cell[0] - x0 + 0.5) * S, (cell[2] - z0 + 0.5) * S
        dr.ellipse([cx - 10, cz - 10, cx + 10, cz + 10], outline=(255, 220, 0), width=2)
        dr.text((cx + 12, cz - 6), label, fill=(255, 220, 0))
    dr.text((4, 4), f"{name}: plan, north up, {S} px per block; x {x0}..{x1}, z {z0}..{z1}", fill=(230, 230, 230))
    # floor profile along the walk
    L = D["GEO"][name]["L"]
    centre = sorted((c["s"], c["q"]) for c in cols.values() if c["dist"] < 0.6)
    qs = [q for s, q in centre]
    qlo, qhi = min(qs) - 1, max(qs) + 5
    py0 = Hh + 10
    pw = img.width - 20

    def P(s, q):
        return 10 + s / L * pw, py0 + prof_h - (q - qlo) / (qhi - qlo) * prof_h

    dr.rectangle([10, py0, 10 + pw, py0 + prof_h], outline=(80, 80, 80))
    dr.line([P(s, q) for s, q in centre], fill=(200, 200, 200))
    dr.line([P(s, q + 4) for s, q in centre], fill=(120, 120, 120))
    for (n, label, cell, t, s) in BEATS:
        if n == name:
            px, _ = P(s, 0)
            dr.line([px, py0, px, py0 + prof_h], fill=(255, 220, 0))
    dr.text((14, py0 + 2), f"profile: floor and ceiling over {L:.0f} m, feet {qs[0]} -> {qs[-1]}", fill=(200, 200, 200))
    img.save(f"{PRE}_plan_{name}.png")


# ------------------------------------------------------------------ walking views
BOX = {   # partial blocks as (x0, y0, z0, x1, y1, z1) inside the cell
    "slab": (0, 0, 0, 1, 0.5, 1), "carpet": (0, 0, 0, 1, 0.07, 1), "lantern": (0.31, 0.06, 0.31, 0.69, 0.56, 0.69),
    "chain": (0.45, 0, 0.45, 0.55, 1, 0.55), "thin": (0.3, 0.1, 0.3, 0.7, 0.9, 0.7), "bud": (0.25, 0.25, 0.25, 0.75, 0.75, 0.75),
}


def shape(b):
    n = base(b)
    if n.endswith("_slab"):
        return BOX["slab"]
    if n.endswith("carpet"):
        return BOX["carpet"]
    if n in ("lantern", "soul_lantern"):
        return (0.31, 0.44, 0.31, 0.69, 1.0, 0.69) if "hanging=true" in b else BOX["lantern"]
    if n in ("iron_chain", "lightning_rod"):
        return BOX["chain"]
    if n in ("hanging_roots", "cave_vines", "cave_vines_plant", "pointed_dripstone", "seagrass", "sea_pickle"):
        return BOX["thin"]
    if "amethyst_bud" in n or n == "amethyst_cluster":
        return BOX["bud"]
    if n == "glow_lichen":
        f = b.split("[")[1].split("=")[0]
        return {"east": (0.93, 0, 0, 1, 1, 1), "west": (0, 0, 0, 0.07, 1, 1), "south": (0, 0, 0.93, 1, 1, 1),
                "north": (0, 0, 0, 1, 1, 0.07)}[f]
    return None


def cast(o, d, maxd=48.0):
    x, y, z = (math.floor(v) for v in o)
    step = [1 if v > 0 else -1 for v in d]
    tmax, tdel = [], []
    for i in range(3):
        if d[i] == 0:
            tmax.append(1e9); tdel.append(1e9)
        else:
            b = math.floor(o[i]) + (1 if d[i] > 0 else 0)
            tmax.append((b - o[i]) / d[i]); tdel.append(abs(1 / d[i]))
    t = 0.0; face = 1; prev = (x, y, z)
    while t < maxd:
        c = (x, y, z)
        b = ALL.get(c)
        if b is None:
            return ROCK, 0, face, prev, t
        if b not in ("air",):
            if base(b) == "water":
                return col(b), LIGHT.get(c, LIGHT.get(prev, 0)), face, prev, t
            sh = shape(b)
            if sh is None:
                return col(b), LIGHT.get(prev, 0), face, prev, t, base(b) in EMIT
            # ray against the partial box
            lo = [c[i] + sh[i] for i in range(3)]; hi = [c[i] + sh[i + 3] for i in range(3)]
            t0, t1 = -1e9, 1e9
            for i in range(3):
                if d[i] == 0:
                    if not lo[i] <= o[i] <= hi[i]:
                        t0 = 1e9
                    continue
                a, bb = (lo[i] - o[i]) / d[i], (hi[i] - o[i]) / d[i]
                t0, t1 = max(t0, min(a, bb)), min(t1, max(a, bb))
            if t0 <= t1 and t1 > 0:
                return col(b), max(LIGHT.get(c, 0), LIGHT.get(prev, 0)), face, prev, t0, base(b) in EMIT
        prev = c
        i = min(range(3), key=lambda k: tmax[k])
        t = tmax[i]; tmax[i] += tdel[i]
        if i == 0: x += step[0]
        elif i == 1: y += step[1]
        else: z += step[2]
        face = i
    return (0, 0, 0), 0, face, prev, t


W, H = 400, 240
FOV = math.radians(78)
for name in D["ORDER"]:
    nb = [b for b in BEATS if b[0] == name]
    for j, (n, label, cell, t, s) in enumerate(nb):
        ex, ey, ez = cell[0] + 0.5 - t[0] * 2.5, cell[1] + 1.62, cell[2] + 0.5 - t[1] * 2.5
        if ALL.get((math.floor(ex), math.floor(ey), math.floor(ez)), "x") not in ("air",) and \
                not str(ALL.get((math.floor(ex), math.floor(ey), math.floor(ez)), "x")).startswith(("glow", "hanging", "cave")):
            ex, ey, ez = cell[0] + 0.5, cell[1] + 1.62, cell[2] + 0.5
        fwd = np.array([t[0], -0.08, t[1]]); fwd /= np.linalg.norm(fwd)
        right = np.array([-t[1], 0, t[0]]); right /= np.linalg.norm(right)
        up = np.cross(right, fwd)
        img = np.zeros((H, W, 3), np.uint8)
        f = 0.5 * W / math.tan(FOV / 2)
        for py in range(H):
            for px in range(W):
                d = fwd * f + right * (px - W / 2) + up * (H / 2 - py)
                d = d / np.linalg.norm(d)
                r = cast((ex, ey, ez), tuple(d))
                rgb, lv, face = r[0], r[1], r[2]
                emit = len(r) > 5 and r[5]
                fk = (0.8, 1.0, 0.9)[face]
                img[py, px] = shade(tuple(v * fk for v in rgb), lv, emit)
        im = Image.fromarray(img)
        ImageDraw.Draw(im).text((4, 4), f"{name}: {label}", fill=(255, 220, 0))
        im.save(f"{PRE}_view_{name}_{j + 1}.png")
print("done")
