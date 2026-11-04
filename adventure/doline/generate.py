"""The Wellspring doline (2026-11-04): writes cavern:doline/build_N.

Under the field east of Wellspring, a skylit cavern: a spring on the
surface runs a few blocks and pours through a hole in the field, 50 blocks
down into a sunlit pool. Around the pool a jungle grows in the light; a
creek runs from the pool to a grotto in the south wall, where the water
ends at a glowing wall (the cave within the cave). The way in is the
pump room at the bottom of Wellspring's well: a tunnel bends east, goes
dark, narrows to a crawl and opens on a ledge high in the cavern's west
wall, looking at the light; stairs lead down to the floor. A player who
jumps into the hole from the field lands in the pool.

Built after synn0 (docs/BUILD_TECHNIQUES.md): one focal point (the shaft
of light on the pool), squeeze and release on the way in, walls shaded
by value from the light (tuff low and far, calcite high and near), airy
custom trees, hidden light (glow berries, glow lichen) at the edges,
quiet paths.

Keeps clear of: the pump room and the water main (x <= 545), Wellspring's
buildings (the rim stays south of z 320, the cavern 15+ blocks below the
surface outside the shaft). Inputs: adventure/doline/site.json
(survey.py). Run with x 544..655, z 284..356 force-loaded:
    /function cavern:doline/build_0 .. build_N
Then protect it: yawp region `doline` (see builds/sandbox/NOTES.md).
"""
import json, math, random, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "server/datapacks/cavern/data/cavern/function/doline"
OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob("*.mcfunction"):
    f.unlink()
rng = random.Random(1104)

SITE = json.loads((pathlib.Path(__file__).parent / "site.json").read_text())
TOP = {tuple(map(int, k.split(","))): v[0] for k, v in SITE["top"].items()}
LOOSE = {(x, y, z): b for x, y, z, b in SITE["loose"]}

CX, CZ, RX, RZ = 618, 326, 24, 18      # the cavern
SX, SZ = 628, 332                      # the shaft's axis
FLOOR0, DOME = 16, 34                  # floor top at the centre, dome height
WATER = 16                             # pool and creek surface
R_TOP, R_JUNCTION = 4.5, 9.5           # shaft radius at the surface, at the cavern
WALK = 24                              # tunnel and ledge: feet level


def n(x, z, k, f=0.13):
    """Smooth noise in -1..1."""
    return (math.sin(x * f + k * 1.7 + z * f * 0.37) * 0.5
            + math.sin(z * f * 1.13 - x * f * 0.41 + k * 2.3) * 0.5)


def n3(x, y, z, k, f=0.18):
    return (n(x + y * 0.7, z - y * 0.3, k, f) + math.sin(y * f * 1.3 + k) * 0.4) / 1.4


AIR = set()        # cells carved to air
SET = {}           # cell -> block, placed after the shell
FLOOR, CEIL = {}, {}

# ---------------------------------------------------------------- the cavern
for x in range(CX - RX - 3, CX + RX + 4):
    for z in range(CZ - RZ - 3, CZ + RZ + 4):
        r = math.hypot((x - CX) / RX, (z - CZ) / RZ) * (1 + 0.07 * n(x, z, 1, 0.09))
        if r >= 1:
            continue
        f = max(FLOOR0, FLOOR0 + round(4 * r * r + 1.2 * (n(x, z, 2) + 1) / 2))
        c = FLOOR0 + round(DOME * (1 - r * r) ** 0.6 + 2.5 * n(x, z, 3, 0.2))
        if c - f < 3:
            continue
        FLOOR[(x, z)], CEIL[(x, z)] = f, c
        AIR.update((x, y, z) for y in range(f + 1, c + 1))


def shaft_r(y, x, z):
    top = TOP.get((x, z), 64)
    t = min(1, max(0, (y - 40) / (top - 40)))
    return (R_JUNCTION - (R_JUNCTION - R_TOP) * t ** 0.7) * (1 + 0.1 * n3(x, y, z, 4))


# ---------------------------------------------------------------- the shaft
OPENING = set()
for x in range(SX - 12, SX + 13):
    for z in range(SZ - 12, SZ + 13):
        top = TOP.get((x, z), 64)
        d = math.hypot(x - SX, z - SZ)
        for y in range(36, top + 3):
            if d < shaft_r(y, x, z):
                AIR.add((x, y, z))
                if y == top:
                    OPENING.add((x, z))

# ---------------------------------------------------------------- the pool and the creek
POOL = set()
for (x, z), f in FLOOR.items():
    if math.hypot(x - SX, z - SZ) < 7.6 * (1 + 0.1 * n(x, z, 5)):
        POOL.add((x, z))
assert all(c in POOL for c in OPENING), "the opening must sit over the pool"
for x, z in POOL:
    for y in range(13, WATER + 1):
        AIR.discard((x, y, z)); SET[(x, y, z)] = "water"
    for y in range(WATER + 1, FLOOR[(x, z)] + 1):
        AIR.add((x, y, z))
    SET[(x, 12, z)] = rng.choice(["sand", "gravel", "clay", "sand", "mud"])
    FLOOR[(x, z)] = 12

GROTTO_C, GROTTO_R = (617, 345), (5.0, 4.2)
CREEK = [(SX - 3, SZ + 5), (624, 338), (620, 340), (617, 342), (617, 345)]


def polyline(pts, step=0.25):
    out = []
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, bz - az)
        for i in range(int(L / step) + 1):
            t = i * step / L
            out.append((ax + (bx - ax) * t, az + (bz - az) * t))
    return out


CREEKCELLS = set()
for px, pz in polyline(CREEK):
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            x, z = round(px + dx * 0.6), round(pz + dz * 0.6)
            if (x, z) not in POOL:
                CREEKCELLS.add((x, z))

# ---------------------------------------------------------------- the grotto
GROTTO = set()
for x in range(612, 623):
    for z in range(338, 351):
        r = math.hypot((x - GROTTO_C[0]) / GROTTO_R[0], (z - GROTTO_C[1]) / GROTTO_R[1])
        if r < 1 + 0.08 * n(x, z, 6):
            GROTTO.add((x, z))
            c = WATER + 6 - round(2 * r * r)
            FLOOR[(x, z)] = WATER
            CEIL[(x, z)] = max(c, CEIL.get((x, z), 0))
            for y in range(WATER + 1, CEIL[(x, z)] + 1):
                AIR.add((x, y, z))
for x, z in CREEKCELLS:
    f = FLOOR.get((x, z))
    if f is None:
        continue
    for y in range(WATER + 1, max(f, WATER) + 3):
        AIR.add((x, y, z))
    SET[(x, WATER, z)] = "water"
    SET[(x, WATER - 1, z)] = "gravel"
    AIR.discard((x, WATER, z))
    FLOOR[(x, z)] = WATER - 1
# the spring basin in front of the glowing wall
GW_Z = 349                              # the glass layer of the glowing wall
for x in range(614, 621):
    for z in range(345, 348):
        if (x, z) in GROTTO:
            AIR.discard((x, WATER, z)); SET[(x, WATER, z)] = "water"
            SET[(x, WATER - 1, z)] = "sand"
            FLOOR[(x, z)] = WATER - 1

# the glowing wall: light layer, a gap, glass; bright in the centre, dark at the rim
GWX, GWY = 617, 19
for x in range(GWX - 3, GWX + 4):
    for y in range(GWY - 2, GWY + 3):
        d = math.hypot((x - GWX) / 3.5, (y - GWY) / 2.6)
        SET[(x, y, GW_Z + 2)] = ("sea_lantern" if d < 0.45 else "white_concrete" if d < 0.7
                                 else "diorite" if d < 0.88 else "light_gray_concrete")
        AIR.add((x, y, GW_Z + 1))
        SET[(x, y, GW_Z)] = ("cyan_stained_glass" if d < 0.4 else "light_blue_stained_glass" if d < 0.62
                             else "blue_stained_glass" if d < 0.82 else "black_stained_glass")
        AIR.discard((x, y, GW_Z))
for z in range(345, GW_Z):
    for x in range(GWX - 3, GWX + 4):
        for y in range(WATER + 1, GWY + 3):
            AIR.add((x, y, z))

# ---------------------------------------------------------------- the way in
PUMP_EXIT = (546, 291)
LEDGE_X = None
for x in range(CX - RX, CX):
    if (x, WALK, CZ) in AIR and (x, WALK + 2, CZ) in AIR:
        LEDGE_X = x
        break
assert LEDGE_X, "no wall at walk height on the west side"
TUNNEL = [PUMP_EXIT, (560, 293), (571, 304), (581, 317), (LEDGE_X - 9, CZ), (LEDGE_X, CZ)]
path = polyline(TUNNEL)
crawl_from = len(path) - int(9 / 0.25)
TUNNELFLOOR = []
for i, (px, pz) in enumerate(path):
    crawl = i >= crawl_from
    w = [0] if crawl else [-0.5, 0.5]
    for o in w:
        # offset across the direction of travel
        j = min(i + 1, len(path) - 1)
        ax, az = path[j][0] - path[max(j - 1, 0)][0], path[j][1] - path[max(j - 1, 0)][1]
        L = math.hypot(ax, az) or 1
        x, z = round(px - az / L * o), round(pz + ax / L * o)
        for y in range(WALK, WALK + (2 if crawl else 3)):
            AIR.add((x, y, z))
        TUNNELFLOOR.append((x, z, crawl))
for i, (x, z, crawl) in enumerate(TUNNELFLOOR):
    SET[(x, WALK - 1, z)] = "cobblestone" if (x + z) % 3 else "mossy_cobblestone"
for k, (px, pz) in enumerate(path[: crawl_from - 50 : 48]):
    if k:
        SET[(round(px), WALK + 2, round(pz))] = "lantern[hanging=true]"

# the ledge, built out from the wall, and stairs down to the floor
for x in range(LEDGE_X, LEDGE_X + 3):
    for z in range(CZ - 1, CZ + 2):
        SET[(x, WALK - 1, z)] = "mossy_cobblestone" if (x * 7 + z) % 4 == 0 else "cobblestone"
        for y in range(WALK, WALK + 3):
            AIR.add((x, y, z))
STAIRFOOT = None
for k in range(1, 12):
    x = LEDGE_X + 2 + k
    h = WALK - 1 - k                     # the stair's own y
    f = max(FLOOR.get((x, CZ), 0), FLOOR.get((x, CZ + 1), 0))
    if h <= f:
        STAIRFOOT = (x, CZ)
        break
    for z in (CZ, CZ + 1):
        SET[(x, h, z)] = "cobblestone_stairs[facing=west,half=bottom]"
        for y in range(FLOOR.get((x, z), h - 1) + 1, h):
            SET[(x, y, z)] = "cobblestone"
            AIR.discard((x, y, z))
        for y in range(h + 1, h + 4):
            AIR.add((x, y, z))
STAIRFOOT = STAIRFOOT or (LEDGE_X + 13, CZ)

# a quiet path from the stair foot to the pool's edge
PATH = set()
for px, pz in polyline([STAIRFOOT, (610, 327), (619, 330)]):
    for dz in (0, 1):
        c = (round(px), round(pz) + dz)
        if c in FLOOR and c not in POOL and c not in CREEKCELLS:
            PATH.add(c)

# ---------------------------------------------------------------- the shell
def solid(c):
    if c in AIR:
        return False
    b = SET.get(c)
    if b is not None:
        return b != "water" and not b.startswith(("lantern", "cobblestone_stairs"))
    return True


def sky(x, y, z):
    """How much the shaft's light reaches this cell, 0..1."""
    d = math.hypot(x - SX, z - SZ)
    return max(0.0, 1 - d / 22) * (0.6 + 0.4 * min(1, max(0, (y - 14) / 30)))


VALUE = ["cobbled_deepslate", "tuff", "tuff", "andesite", "stone", "stone", "diorite", "calcite"]
SHELL = {}
nb = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
for (x, y, z) in AIR:
    for dx, dy, dz in nb:
        c = (x + dx, y + dy, z + dz)
        if c in SHELL or c in AIR or c in SET or c[0] <= 545:
            continue
        SHELL[c] = dy  # -1: floor under air, 1: ceiling over air, 0: wall
# water must sit in rock, not loose fill
for (x, y, z), b in list(SET.items()):
    if b != "water":
        continue
    for dx, dy, dz in nb:
        c = (x + dx, y + dy, z + dz)
        if c not in AIR and c not in SET and c not in SHELL and c[0] > 545:
            SHELL[c] = dy

JUNGLE_R = 16
for c, dy in SHELL.items():
    x, y, z = c
    top = TOP.get((x, z), 64)
    if y >= top - 3:
        SET[c] = "rooted_dirt" if n3(x, y, z, 7) > 0.2 else ("moss_block" if n3(x, y, z, 8) > 0 else "dirt")
        continue
    if dy == -1 and (x, z) in FLOOR and y == FLOOR[(x, z)]:
        d = math.hypot(x - SX, z - SZ)
        if (x, z) in PATH:
            edge = (x, z + 1) not in PATH or (x, z - 1) not in PATH
            SET[c] = "mossy_cobblestone" if edge else "cobblestone"
        elif (x, z) in GROTTO:
            SET[c] = "moss_block" if n(x, z, 9, 0.4) > -0.2 else "clay"
        elif d < JUNGLE_R + 3 * n(x, z, 10):
            v = n(x, z, 11, 0.25)
            SET[c] = "grass_block" if v > -0.2 else ("moss_block" if v > -0.6 else "rooted_dirt")
            if d > JUNGLE_R - 3 and n(x, z, 12, 0.3) > 0.4:
                SET[c] = "podzol"
        else:
            v = n(x, z, 13, 0.22)
            SET[c] = ("moss_block" if v > 0.55 else "gravel" if v < -0.6 and (x, y - 1, z) not in AIR
                      else "tuff" if v < -0.2 else "stone")
        continue
    v = 0.35 * min(1, max(0, (y - 14) / 36)) + 0.55 * sky(x, y, z) + 0.22 * n3(x, y, z, 14)
    b = VALUE[min(7, max(0, int(v * 8)))]
    if n3(x, y, z, 15, 0.22) > 0.62 and dy == 0:
        b = "dripstone_block"
    if n3(x, y, z, 16, 0.2) > 0.5 and (sky(x, y, z) > 0.45 or y < WATER + 4):
        b = "moss_block"
    SET[c] = b
# loose fill that survived next to the carve (gravel over a ceiling, aquifer water, lava)
for c, b in LOOSE.items():
    if c in AIR or c in SET:
        continue
    x, y, z = c
    if any((x + dx, y + dy, z + dz) in AIR or SET.get((x + dx, y + dy, z + dz)) == "water"
           for dx, dy, dz in nb + [(0, -2, 0)]):
        SET[c] = "tuff" if b == "gravel" else "stone"

# ---------------------------------------------------------------- trees
LEAF = set()
TREECELLS = set()
FALL = {(x, z) for (x, z) in FLOOR if math.hypot(x - SX, z - SZ) < R_TOP + 1.8}


def leafable(c):
    return c in AIR and c not in TREECELLS and (c[0], c[2]) not in FALL and c not in LEAF


def leaf(c, kind):
    x, y, z = c
    if not leafable(c):
        return
    if any((x + dx, y + dy, z + dz) in LEAF for dx, dy, dz in nb) and rng.random() > 0.3:
        return                                   # synn0's rule, loosened: mostly diagonal contact
    LEAF.add(c)
    SET[c] = kind


def wood(c, block):
    if c in AIR and (c[0], c[2]) not in FALL:
        TREECELLS.add(c)
        SET[c] = block
        return True
    return False


def crown(cx, cy, cz, rx, ry):
    cells = [(cx + i, cy + j, cz + k)
             for i in range(-int(rx) - 1, int(rx) + 2)
             for j in range(-int(ry) - 1, int(ry) + 2)
             for k in range(-int(rx) - 1, int(rx) + 2)
             if (i / rx) ** 2 + (j / ry) ** 2 + (k / rx) ** 2 <= 1 + 0.15 * n3(cx + i, cy + j, cz + k, 17)]
    rng.shuffle(cells)
    for c in cells:
        under = c[1] < cy
        r = rng.random()
        kind = ("azalea_leaves[persistent=true]" if under and r < 0.5
                else "flowering_azalea_leaves[persistent=true]" if r < 0.08
                else "jungle_leaves[persistent=true]")
        leaf(c, kind)


DIRS = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}
OPP = {"east": "west", "west": "east", "south": "north", "north": "south"}


def tree(x, z, h, big):
    base = FLOOR[(x, z)]
    w = 2 if big else 1
    trunk = [(x + i, z + k) for i in range(w) for k in range(w)]
    if any(FLOOR.get(c) != base for c in trunk):
        return False
    for y in range(base + 1, base + h + 1):
        for tx, tz in trunk:
            if not wood((tx, y, tz), "jungle_log[axis=y]"):
                return False
    if big:  # buttress roots
        for tx, tz in trunk:
            for dname, (ddx, ddz) in DIRS.items():
                c = (tx + ddx, base + 1, tz + ddz)
                if (c[0], c[2]) not in trunk and FLOOR.get((c[0], c[2])) == base and rng.random() < 0.55:
                    wood(c, "jungle_wood[axis=y]")
    tops = [(x + (w - 1) / 2, base + h + 1, z + (w - 1) / 2)]
    for i in range(5 if big else rng.choice([2, 3])):
        a = i * 2 * math.pi / (5 if big else 3) + rng.uniform(-0.5, 0.5)
        lx, ly, lz = x + (w - 1) / 2, base + h * rng.uniform(0.6, 0.9), z + (w - 1) / 2
        L = rng.randint(5, 8) if big else rng.randint(2, 4)
        for s in range(L):
            lx += math.cos(a); lz += math.sin(a)
            if rng.random() < 0.55:
                ly += 1
            c = (round(lx), round(ly), round(lz))
            block = "jungle_wood[axis=y]" if s < L - 1 else "jungle_fence"
            if not wood(c, block):
                break
        tops.append((lx, ly + 1, lz))
    for cx, cy, cz in tops:
        crown(round(cx), round(cy), round(cz), 4.2 if big else 2.8, 2.2 if big else 1.8)
    # vines and cocoa on the trunk faces
    for y in range(base + 2, base + h):
        for tx, tz in trunk:
            for dname, (ddx, ddz) in DIRS.items():
                c = (tx + ddx, y, tz + ddz)
                if (c[0], c[2]) in trunk or c not in AIR or c in SET:
                    continue
                r = rng.random()
                if r < 0.18:
                    SET[c] = f"vine[{OPP[dname]}=true]"
                elif r < 0.21 and y < base + h - 2:
                    SET[c] = f"cocoa[age=2,facing={OPP[dname]}]"
    return True


def ok_site(x, z, w):
    return all((x + i, z + k) in FLOOR and (x + i, z + k) not in POOL and (x + i, z + k) not in CREEKCELLS
               and (x + i, z + k) not in PATH and (x + i, z + k) not in GROTTO
               for i in range(-1, w + 1) for k in range(-1, w + 1))


assert tree(625, 321, 21, True), "the big tree does not fit"
placed = [(625, 321)]
tries = 0
while len(placed) < 7 and tries < 400:
    tries += 1
    a = rng.uniform(0, 2 * math.pi)
    d = rng.uniform(9, 16)
    x, z = round(SX + math.cos(a) * d), round(SZ + math.sin(a) * d)
    if not ok_site(x, z, 1) or any(math.hypot(x - px, z - pz) < 6 for px, pz in placed):
        continue
    if tree(x, z, rng.randint(9, 14), False):
        placed.append((x, z))

# ---------------------------------------------------------------- plants
def free(c):
    return c in AIR and c not in SET


for (x, z), f in FLOOR.items():
    top_c = (x, f, z)
    above = (x, f + 1, z)
    ground = SET.get(top_c, "")
    if not free(above) or (x, z) in PATH:
        continue
    d = math.hypot(x - SX, z - SZ)
    if ground in ("grass_block", "moss_block", "podzol", "rooted_dirt"):
        r = rng.random()
        near_pool = (x, z) not in POOL and any((x + i, z + k) in POOL for i in (-1, 0, 1) for k in (-1, 0, 1))
        if near_pool and r < 0.3 and free((x, f + 2, z)):
            SET[above] = "big_dripleaf[facing=north,tilt=none]"
        elif r < 0.28:
            SET[above] = "short_grass"
        elif r < 0.40:
            SET[above] = "fern"
        elif r < 0.46 and free((x, f + 2, z)):
            SET[above] = "large_fern[half=lower]"; SET[(x, f + 2, z)] = "large_fern[half=upper]"
        elif r < 0.48:
            SET[above] = rng.choice(["azalea", "flowering_azalea"])
        elif r < 0.53:
            SET[above] = "moss_carpet"
        elif r < 0.545 and d > 10:
            SET[above] = "blue_orchid"         # muffled: it sits among the ferns
    elif ground in ("stone", "tuff") and rng.random() < 0.02:
        L = rng.randint(1, 3)
        states = {1: ["tip"], 2: ["frustum", "tip"], 3: ["base", "frustum", "tip"]}[L]
        for i, s in enumerate(states):
            c = (x, f + 1 + i, z)
            if not free(c):
                break
            SET[c] = f"pointed_dripstone[thickness={s},vertical_direction=up]"
    elif (x, z) in GROTTO and ground == "moss_block" and rng.random() < 0.2:
        SET[above] = "moss_carpet"

# lily pads and seagrass in the pool, clear of the fall
for x, z in POOL:
    d = math.hypot(x - SX, z - SZ)
    if d > R_TOP + 2 and rng.random() < 0.14 and free((x, WATER + 1, z)):
        SET[(x, WATER + 1, z)] = "lily_pad"
    r = rng.random()
    if r < 0.25:
        SET[(x, 13, z)] = "seagrass"
    elif r < 0.29:
        SET[(x, 13, z)] = "sea_pickle[pickles=3,waterlogged=true]"

# ---------------------------------------------------------------- the ceiling
for (x, z), c in CEIL.items():
    cell = (x, c, z)
    if cell not in AIR or (x, c + 1, z) in AIR:
        continue
    d = math.hypot(x - SX, z - SZ)
    r = rng.random()
    if d > 11 and r < 0.035:
        L = rng.randint(1, 4)
        states = {1: ["tip"], 2: ["frustum", "tip"], 3: ["base", "frustum", "tip"],
                  4: ["base", "middle", "frustum", "tip"]}[L]
        for i, s in enumerate(states):
            cc = (x, c - i, z)
            if not free(cc):
                break
            SET[cc] = f"pointed_dripstone[thickness={s},vertical_direction=down]"
    elif d > 8 and r < 0.055:
        L = rng.randint(3, 10)
        for i in range(L):
            cc = (x, c - i, z)
            if not free(cc) or not free((x, c - i - 1, z)):
                break
            last = i == L - 1
            berries = "true" if rng.random() < 0.45 else "false"
            SET[cc] = f"cave_vines[age=25,berries={berries}]" if last else f"cave_vines_plant[berries={berries}]"
    elif 6 < d < 14 and r < 0.075:
        SET[cell] = "spore_blossom"

# vines down the shaft walls, hanging roots under the rim's overhang
for c, dy in SHELL.items():
    x, y, z = c
    top = TOP.get((x, z), 64)
    if dy == 0 and math.hypot(x - SX, z - SZ) < 12 and top - 8 <= y <= top - 1 and rng.random() < 0.3:
        for dname, (ddx, ddz) in DIRS.items():
            v = (x - ddx, y, z - ddz)
            if free(v):
                for i in range(rng.randint(3, 12)):
                    vc = (v[0], y - i, v[2])
                    wall = (x, y - i, z)
                    if not free(vc) or solid(wall) is False or wall in AIR:
                        break
                    SET[vc] = f"vine[{dname}=true]"
                break
    if dy == 1 and math.hypot(x - SX, z - SZ) < 12 and y >= 44 and free((x, y - 1, z)) and rng.random() < 0.25:
        SET[(x, y - 1, z)] = "hanging_roots"

# glow lichen beside the path and along the creek
for x, z in PATH:
    f = FLOOR[(x, z)]
    for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        c = (x + dx, z + dz)
        if c in FLOOR and c not in PATH and c not in POOL and c not in CREEKCELLS and rng.random() < 0.3:
            cell = (c[0], FLOOR[c] + 1, c[1])
            if free(cell):
                SET[cell] = "glow_lichen[down=true]"

# ---------------------------------------------------------------- the rim and the spring
RIM = []
for (x, z), top in TOP.items():
    d = math.hypot(x - SX, z - SZ)
    if (x, z) in OPENING or d > R_TOP + 6:
        continue
    if (x, top + 1, z) in AIR or (x, top, z) in AIR:
        continue
    RIM.append((x, z, top, d))
    v = n(x, z, 18, 0.35)
    SET[(x, top, z)] = "moss_block" if v > 0.3 else "coarse_dirt" if v < -0.45 else "grass_block"
    r = rng.random()
    if d < R_TOP + 1.5 and r < 0.35:
        SET[(x, top + 1, z)] = "azalea_leaves[persistent=true]"
    elif r < 0.25:
        SET[(x, top + 1, z)] = "fern"
    elif r < 0.33:
        SET[(x, top + 1, z)] = "tall_grass[half=lower]"; SET[(x, top + 2, z)] = "tall_grass[half=upper]"
    elif r < 0.36:
        SET[(x, top + 1, z)] = "azalea"
# boulders on the rim
for bx, bz in ((SX + 7, SZ - 4), (SX - 6, SZ + 6), (SX + 3, SZ + 8)):
    top = TOP.get((bx, bz), 64)
    for i in range(-1, 2):
        for k in range(-1, 2):
            for j in range(0, 2):
                if abs(i) + abs(k) + j > 2 or rng.random() < 0.2:
                    continue
                c = (bx + i, top + 1 + j, bz + k)
                if (c[0], c[2]) in OPENING:
                    continue
                SET[c] = "mossy_cobblestone" if j else rng.choice(["andesite", "stone", "mossy_cobblestone"])
# the spring: rises under a mossy rock east of the hole and runs west into it
sprx = SX + 9
top = TOP.get((sprx, SZ), 64)
SET[(sprx + 1, top + 1, SZ)] = "mossy_cobblestone"
SET[(sprx + 1, top + 1, SZ + 1)] = "mossy_cobblestone"
SET[(sprx + 1, top + 2, SZ)] = "moss_block"
for x in range(SX, sprx + 1):
    if (x, SZ) in OPENING:
        continue
    if TOP.get((x, SZ), top) != top:
        break
    SET[(x, top, SZ)] = "water"
    SET[(x, top - 1, SZ)] = "stone"
    for dz in (-1, 1):
        if SET.get((x, top, SZ + dz)) not in ("water",):
            SET[(x, top, SZ + dz)] = "mossy_cobblestone" if rng.random() < 0.3 else "moss_block"
        if SET.get((x, top + 1, SZ + dz), "").startswith(("azalea_leaves", "tall_grass")):
            SET[(x, top + 1, SZ + dz)] = "fern"
            SET.pop((x, top + 2, SZ + dz), None)

# the spring's fall stays clear all the way down
for x in range(SX, sprx + 1):
    if (x, SZ) in OPENING:
        for y in range(WATER + 1, top):
            if SET.get((x, y, SZ), "water") != "water":
                SET.pop((x, y, SZ))

# ---------------------------------------------------------------- emit
DECO_PREFIX = ("short_grass", "fern", "large_fern", "tall_grass", "azalea", "flowering_azalea",
               "moss_carpet", "blue_orchid", "big_dripleaf", "lily_pad", "seagrass", "sea_pickle",
               "pointed_dripstone", "cave_vines", "spore_blossom", "vine[", "hanging_roots",
               "glow_lichen", "cocoa", "lantern", "jungle_leaves", "flowering_azalea_leaves",
               "jungle_fence", "jungle_log", "jungle_wood", "cobblestone_stairs")
WOOD = ("jungle_log", "jungle_wood", "jungle_fence", "cobblestone_stairs", "lantern")
HANG = ("cave_vines", "vine[", "spore_blossom", "hanging_roots")


def is_deco(b):
    return b.startswith(DECO_PREFIX)


def runs(cells):
    """Vertical runs of one block in a column -> fill commands."""
    cols = {}
    for (x, y, z), b in cells.items():
        cols.setdefault((x, z), []).append((y, b))
    out = []
    for (x, z), ys in sorted(cols.items()):
        ys.sort()
        i = 0
        while i < len(ys):
            j = i
            while j + 1 < len(ys) and ys[j + 1][0] == ys[j][0] + 1 and ys[j + 1][1] == ys[i][1]:
                j += 1
            y0, y1, b = ys[i][0], ys[j][0], ys[i][1]
            out.append(f"fill {x} {y0} {z} {x} {y1} {z} minecraft:{b}" if y1 > y0
                       else f"setblock {x} {y0} {z} minecraft:{b}")
            i = j + 1
    return out


for x in range(SX, sprx + 1):          # nothing grows in the spring's channel
    if SET.get((x, top, SZ)) == "water":
        SET.pop((x, top + 1, SZ), None); SET.pop((x, top + 2, SZ), None)

# the shell and placed solids go first, so nothing loose falls when the carve opens
shell = runs({c: b for c, b in SET.items() if b != "water" and not is_deco(b)})
carve = runs({c: "air" for c in AIR if c not in SET})
water = [f"setblock {x} {y} {z} minecraft:water" for (x, y, z), b in sorted(SET.items()) if b == "water"]
decos = [(c, b) for c, b in SET.items() if is_deco(b)]
cmd = lambda c, b: f"setblock {c[0]} {c[1]} {c[2]} minecraft:{b}"
wood = [cmd(c, b) for c, b in sorted(decos, key=lambda cb: cb[0][1]) if b.startswith(WOOD)]
leaves = [cmd(c, b) for c, b in decos if "leaves" in b]
hang = [cmd(c, b) for c, b in sorted(decos, key=lambda cb: -cb[0][1])
        if b.startswith(HANG) or "vertical_direction=down" in b]
ground = [cmd(c, b) for c, b in sorted(decos, key=lambda cb: cb[0][1])
          if not b.startswith(WOOD) and "leaves" not in b and not b.startswith(HANG)
          and "vertical_direction=down" not in b]
deco = wood + leaves + ground + hang
lines = (["# v-doline: the Wellspring doline (adventure/doline/generate.py)", "# the shell"] + shell
         + ["# the carve"] + carve + ["# the water"] + water + ["# trees, plants, vines, light"] + deco)
CHUNK = 20000
files = [lines[i:i + CHUNK] for i in range(0, len(lines), CHUNK)]
for i, part in enumerate(files):
    (OUT / f"build_{i}.mcfunction").write_text("\n".join(part) + "\n")
print(f"{len(lines)} commands in {len(files)} files: shell {len(shell)}, carve {len(carve)}, "
      f"water {len(water)}, deco {len(deco)}; air {len(AIR)}, trees {len(placed)}, "
      f"ledge x {LEDGE_X}, stair foot {STAIRFOOT}, opening {len(OPENING)} cells, pool {len(POOL)}")
