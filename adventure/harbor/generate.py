"""The Freetown harbor (pilot district, 2026-10-25): writes cavern:harbor/build_N.

Freetown's corner under the arrival ledge, between the ledge stairs and the
x 110 canal, becomes a lit harbor: a lagoon with a glowing bed, a raised
promenade round it with lamp posts, piers and moored boats, a market row of
striped-awning stalls, cliff houses stacked in tiers into the two rock walls
that frame it (with stairs between the tiers), a white tower on an island, an
arched footbridge, glow-berry vines and lanterns hanging from the ceiling,
and teal-and-gold banners. Everything is placed from adventure/harbor/site.json
(a survey of the live world's floor and ceiling heights).

Keeps clear of: the canal corridor (x >= 105), the ledge stairs (x 63..73,
z 155..184), the gallery from the root chamber (z 179..184, x <= 68), and
Freetown's great columns (solid columns are skipped).

Run with chunks [2..6, 7..13] force-loaded:
    /function cavern:harbor/build_0 .. build_N
Then protect it: yawp region `harbor` (see builds/sandbox/NOTES.md).
"""
import json, math, random, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "server/datapacks/cavern/data/cavern/function/harbor"
OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob("*.mcfunction"):
    f.unlink()
rng = random.Random(2510)

SITE = {tuple(map(int, k.split(","))): v for k, v in json.loads((pathlib.Path(__file__).parent / "site.json").read_text())["cols"].items()}
def floor(x, z): return (SITE.get((x, z)) or [None, None])[0]
def ceil(x, z): return (SITE.get((x, z)) or [None, None])[1]
def rock(x, z):
    f = floor(x, z)
    return f is None or f > -30

WATER_TOP, BED, DECK = -48, -56, -47
C = []
a = C.append

def keepout(x, z):
    return x >= 104 or (63 <= x <= 73 and 155 <= z <= 184) or (x <= 70 and 177 <= z <= 186)

# ---------------------------------------------------------------- the lagoon
LX, LZ, RX, RZ = 88, 160, 12.5, 27.0
def _n(x, z):
    return math.sin(x * 0.37 + z * 0.11) * 0.5 + math.sin(z * 0.29 - x * 0.17) * 0.5
lagoon = set()
for x in range(70, 104):
    for z in range(128, 192):
        if keepout(x, z) or floor(x, z) is None or floor(x, z) > -36:
            continue
        r = math.hypot((x - LX) / RX, (z - LZ) / RZ)
        if r <= 1.0 + 0.10 * _n(x, z):
            lagoon.add((x, z))
ISLAND = {(x, z) for x in range(85, 94) for z in range(146, 155)}
lagoon -= ISLAND
def near(cells, x, z, d):
    return any((x + i, z + j) in cells for i in range(-d, d + 1) for j in range(-d, d + 1))

a("# v-harbor: the Freetown harbor, pilot district (adventure/harbor/generate.py)")
a("# the lagoon: bed, water, mounds and stalagmites in it cleared")
for x, z in sorted(lagoon):
    f = floor(x, z)
    a(f"setblock {x} {BED} {z} minecraft:{rng.choice(['gravel', 'sand', 'clay', 'gravel', 'mud'])}")
    a(f"fill {x} {BED + 1} {z} {x} {WATER_TOP} {z} minecraft:water")
    if f > WATER_TOP:
        a(f"fill {x} {WATER_TOP + 1} {z} {x} {min(f, (ceil(x, z) or f + 1) - 1)} {z} minecraft:air")
# a stone lip under the shore so the water stays in
shore = {(x, z) for x in range(66, 106) for z in range(124, 196)
         if (x, z) not in lagoon and (x, z) not in ISLAND and near(lagoon, x, z, 1) and floor(x, z) is not None}
for x, z in sorted(shore):
    a(f"fill {x} {BED} {z} {x} {WATER_TOP} {z} minecraft:stone_bricks replace #minecraft:replaceable")
    a(f"fill {x} {BED} {z} {x} {WATER_TOP} {z} minecraft:stone_bricks replace minecraft:water")

# ---------------------------------------------------------------- underwater life
a("# the bed: sea lanterns, sea pickles, seagrass, kelp")
for x, z in sorted(lagoon):
    r = rng.random()
    if r < 0.035:
        a(f"setblock {x} {BED} {z} minecraft:sea_lantern")
    elif r < 0.15:
        a(f"setblock {x} {BED + 1} {z} minecraft:sea_pickle[pickles={rng.randint(2, 4)},waterlogged=true]")
    elif r < 0.24:
        h = rng.randint(2, 6)
        if h > 1:
            a(f"fill {x} {BED + 1} {z} {x} {BED + h - 1} {z} minecraft:kelp_plant")
        a(f"setblock {x} {BED + h} {z} minecraft:kelp[age=25]")
    elif r < 0.55:
        a(f"setblock {x} {BED + 1} {z} minecraft:seagrass")

# ---------------------------------------------------------------- the promenade
prom = set()
for x in range(64, 106):
    for z in range(122, 196):
        if (x, z) in lagoon or (x, z) in ISLAND or keepout(x, z):
            continue
        f = floor(x, z)
        if f is None or f > -42 or not near(lagoon, x, z, 3):
            continue
        prom.add((x, z))
a("# the promenade: a spruce deck one above the water, round the lagoon")
for x, z in sorted(prom):
    f = floor(x, z)
    if f < DECK - 1:
        a(f"fill {x} {f + 1} {z} {x} {DECK - 1} {z} minecraft:stone_bricks")
    if f > DECK:
        a(f"fill {x} {DECK + 1} {z} {x} {f} {z} minecraft:air")
    a(f"setblock {x} {DECK} {z} minecraft:spruce_planks")
# a one-block overhang over the water's edge
edge = {(x, z) for x, z in lagoon if near(prom, x, z, 1)}
for x, z in sorted(edge):
    a(f"setblock {x} {DECK} {z} minecraft:spruce_slab[type=bottom]")
# lamp posts on the outer edge of the promenade
outer = sorted((x, z) for x, z in prom if not near(lagoon, x, z, 2))
posts = []
for x, z in outer:
    if all(abs(x - px) + abs(z - pz) >= 7 for px, pz in posts):
        posts.append((x, z))
for x, z in posts:
    a(f"fill {x} {DECK + 1} {z} {x} {DECK + 3} {z} minecraft:spruce_fence")
    a(f"setblock {x} {DECK + 4} {z} minecraft:lantern")

# ---------------------------------------------------------------- piers and boats
def lag_row_x(z):
    xs = [x for x, zz in lagoon if zz == z]
    return (min(xs), max(xs)) if xs else None
boats = []
def pier(z, from_west, length):
    row = lag_row_x(z)
    if not row:
        return
    x0 = row[0] if from_west else row[1]
    step = 1 if from_west else -1
    cells = [(x0 + step * i, zz) for i in range(length) for zz in (z - 1, z, z + 1)]
    cells = [c for c in cells if c in lagoon]
    for x, zz in cells:
        a(f"setblock {x} {DECK} {zz} minecraft:spruce_planks")
    for i in range(0, length, 3):
        for zz in (z - 1, z + 1):
            x = x0 + step * i
            if (x, zz) in lagoon:
                a(f"fill {x} {BED + 1} {zz} {x} {WATER_TOP} {zz} minecraft:stripped_spruce_log")
    xe = x0 + step * (length - 1)
    for zz in (z - 1, z + 1):
        if (xe, zz) in lagoon:
            a(f"fill {xe} {DECK + 1} {zz} {xe} {DECK + 2} {zz} minecraft:spruce_fence")
            a(f"setblock {xe} {DECK + 3} {zz} minecraft:lantern")
    boats.append((x0 + step * 2, z + 3, step))
a("# piers")
pier(138, True, 6)
pier(150, True, 9)        # to the tower island
pier(158, True, 7)
pier(176, True, 7)
pier(144, False, 6)
pier(170, False, 7)

def boat(x0, z0, step, sail):
    """A small wooden boat lying along x, three wide, six long, in the water."""
    cells = [(x0 + step * i, z0 + j) for i in range(6) for j in (-1, 0, 1)]
    if not all(c in lagoon for c in cells):
        return False
    for i in range(6):
        x = x0 + step * i
        for j in (-1, 0, 1):
            end = i in (0, 5)
            if end and j != 0:
                continue
            a(f"setblock {x} {WATER_TOP} {z0 + j} minecraft:spruce_planks")
            if j != 0 or end:
                a(f"setblock {x} {DECK} {z0 + j} minecraft:spruce_slab[type=bottom]")
    if sail:
        xm = x0 + step * 2
        a(f"fill {xm} {DECK} {z0} {xm} {DECK + 5} {z0} minecraft:spruce_fence")
        a(f"fill {xm + step} {DECK + 2} {z0} {xm + step} {DECK + 4} {z0} minecraft:white_wool")
        a(f"fill {xm + 2 * step} {DECK + 2} {z0} {xm + 2 * step} {DECK + 3} {z0} minecraft:white_wool")
    a(f"setblock {x0 + step * 4} {DECK} {z0} minecraft:lantern")
    return True
a("# moored boats beside the piers")
for i, (x, z, step) in enumerate(boats):
    boat(x, z, step, i % 2 == 0)

# ---------------------------------------------------------------- the tower
TX0, TZ0, TH = 86, 147, 26
a("# the tower: a stone island, a white tower with dark beams, a balcony, an orange roof")
for x, z in sorted(ISLAND):
    a(f"fill {x} {BED} {z} {x} {WATER_TOP} {z} minecraft:stone_bricks")
    a(f"setblock {x} {DECK} {z} minecraft:polished_andesite")
top = DECK + TH
a(f"fill {TX0} {DECK + 1} {TZ0} {TX0 + 6} {top} {TZ0 + 6} minecraft:calcite")
a(f"fill {TX0 + 1} {DECK + 1} {TZ0 + 1} {TX0 + 5} {top - 1} {TZ0 + 5} minecraft:air")
for cx, cz in ((TX0, TZ0), (TX0 + 6, TZ0), (TX0, TZ0 + 6), (TX0 + 6, TZ0 + 6)):
    a(f"fill {cx} {DECK + 1} {cz} {cx} {top} {cz} minecraft:stripped_dark_oak_log")
for y in range(DECK + 6, top, 6):
    a(f"fill {TX0} {y} {TZ0} {TX0 + 6} {y} {TZ0 + 6} minecraft:dark_oak_planks hollow")
    a(f"fill {TX0 + 1} {y} {TZ0 + 1} {TX0 + 5} {y} {TZ0 + 5} minecraft:dark_oak_planks")
    a(f"fill {TX0 + 3} {y} {TZ0 + 1} {TX0 + 3} {y} {TZ0 + 1} minecraft:air")
    for wx, wz in ((TX0, TZ0 + 3), (TX0 + 6, TZ0 + 3), (TX0 + 3, TZ0), (TX0 + 3, TZ0 + 6)):
        a(f"fill {wx} {y + 2} {wz} {wx} {y + 3} {wz} minecraft:glass_pane")
    a(f"setblock {TX0 + 4} {y + 4} {TZ0 + 4} minecraft:lantern[hanging=true]")
a(f"fill {TX0 + 3} {DECK + 1} {TZ0 + 1} {TX0 + 3} {top - 1} {TZ0 + 1} minecraft:ladder[facing=south]")
a(f"fill {TX0} {DECK + 1} {TZ0 + 3} {TX0} {DECK + 2} {TZ0 + 3} minecraft:air")
a(f"setblock {TX0 + 1} {DECK + 3} {TZ0 + 4} minecraft:lantern")
# balcony and roof
a(f"fill {TX0 - 1} {top} {TZ0 - 1} {TX0 + 7} {top} {TZ0 + 7} minecraft:dark_oak_slab[type=top]")
a(f"fill {TX0 + 1} {top} {TZ0 + 1} {TX0 + 5} {top} {TZ0 + 5} minecraft:dark_oak_planks")
a(f"setblock {TX0 + 3} {top} {TZ0 + 1} minecraft:air")
a(f"fill {TX0 - 1} {top + 1} {TZ0 - 1} {TX0 + 7} {top + 1} {TZ0 + 7} minecraft:dark_oak_fence hollow")
a(f"fill {TX0} {top + 1} {TZ0} {TX0 + 6} {top + 1} {TZ0 + 6} minecraft:air")
for (cx, cz) in ((TX0, TZ0), (TX0 + 6, TZ0), (TX0, TZ0 + 6), (TX0 + 6, TZ0 + 6)):
    a(f"fill {cx} {top + 1} {cz} {cx} {top + 3} {cz} minecraft:stripped_dark_oak_log")
for k in range(4):
    y = top + 4 + k
    x0, z0, x1, z1 = TX0 - 1 + k, TZ0 - 1 + k, TX0 + 7 - k, TZ0 + 7 - k
    if x0 > x1:
        break
    a(f"fill {x0} {y} {z0} {x1} {y} {z0} minecraft:acacia_stairs[facing=south]")
    a(f"fill {x0} {y} {z1} {x1} {y} {z1} minecraft:acacia_stairs[facing=north]")
    a(f"fill {x0} {y} {z0 + 1} {x0} {y} {z1 - 1} minecraft:acacia_stairs[facing=east]")
    a(f"fill {x1} {y} {z0 + 1} {x1} {y} {z1 - 1} minecraft:acacia_stairs[facing=west]")
    if x1 - x0 >= 2:
        a(f"fill {x0 + 1} {y} {z0 + 1} {x1 - 1} {y} {z1 - 1} minecraft:acacia_planks")
a(f"fill {TX0 + 3} {top + 8} {TZ0 + 3} {TX0 + 3} {top + 9} {TZ0 + 3} minecraft:acacia_planks")
a(f"setblock {TX0 + 3} {top + 10} {TZ0 + 3} minecraft:campfire[lit=true]")
a(f"setblock {TX0 + 3} {top + 3} {TZ0 + 3} minecraft:lantern[hanging=true]")
BANNER = '{patterns:[{pattern:"minecraft:circle",color:"yellow"},{pattern:"minecraft:border",color:"yellow"},{pattern:"minecraft:stripe_bottom",color:"light_blue"}]}'
for bx, bz, face in ((TX0 - 1, TZ0 + 2, "west"), (TX0 - 1, TZ0 + 4, "west"), (TX0 + 7, TZ0 + 3, "east"), (TX0 + 3, TZ0 + 7, "south")):
    a(f"setblock {bx} {DECK + 10} {bz} minecraft:cyan_wall_banner[facing={face}]{BANNER}")

# ---------------------------------------------------------------- the footbridge
BZ = 165
row = lag_row_x(BZ)
if row:
    xa, xb = row[0] - 1, row[1] + 1
    a(f"# the arched footbridge across the lagoon at z {BZ}")
    L = xb - xa
    for x in range(xa, xb + 1):
        t = (x - xa) / L
        y = DECK + round(4 * math.sin(math.pi * t))
        a(f"fill {x} {y} {BZ - 1} {x} {y} {BZ + 1} minecraft:spruce_planks")
        a(f"fill {x} {y + 1} {BZ - 1} {x} {y + 3} {BZ + 1} minecraft:air")
        a(f"setblock {x} {y + 1} {BZ - 1} minecraft:spruce_fence")
        a(f"setblock {x} {y + 1} {BZ + 1} minecraft:spruce_fence")
        prev_y = DECK + round(4 * math.sin(math.pi * max(0, (x - 1 - xa)) / L))
        if y > prev_y and x > xa:
            a(f"fill {x - 1} {y} {BZ} {x - 1} {y} {BZ} minecraft:spruce_stairs[facing=east]")
    xm = (xa + xb) // 2
    ym = DECK + 4
    for zz in (BZ - 1, BZ + 1):
        a(f"fill {xm} {ym + 1} {zz} {xm} {ym + 2} {zz} minecraft:spruce_fence")
        a(f"setblock {xm} {ym + 3} {zz} minecraft:lantern")

# ---------------------------------------------------------------- the market row
a("# the market row on the north shore: striped awnings over stalls facing the water")
AWN = [("red_wool", "white_wool"), ("blue_wool", "white_wool"), ("yellow_wool", "orange_wool"),
       ("green_wool", "white_wool"), ("purple_wool", "white_wool"), ("cyan_wool", "yellow_wool")]
GOODS = ["potted_red_tulip", "potted_orange_tulip", "potted_blue_orchid", "potted_azalea_bush", "potted_cornflower", "potted_poppy"]
mz = 126
stall = 0
for x0 in range(72, 101, 5):
    cells = [(x, z) for x in range(x0, x0 + 4) for z in range(mz - 2, mz + 2)]
    if any(keepout(x, z) or floor(x, z) is None or floor(x, z) > -42 or (x, z) in lagoon for x, z in cells):
        continue
    for x, z in cells:
        f = floor(x, z)
        if f < DECK - 1:
            a(f"fill {x} {f + 1} {z} {x} {DECK - 1} {z} minecraft:stone_bricks")
        a(f"fill {x} {DECK + 1} {z} {x} {max(f, DECK + 4)} {z} minecraft:air")
        a(f"setblock {x} {DECK} {z} minecraft:spruce_planks")
    c1, c2 = AWN[stall % len(AWN)]
    a(f"fill {x0} {DECK + 1} {mz - 2} {x0 + 3} {DECK + 3} {mz - 2} minecraft:spruce_planks")
    a(f"setblock {x0 + 1} {DECK + 2} {mz - 1} minecraft:barrel[facing=up]")
    a(f"setblock {x0 + 2} {DECK + 2} {mz - 1} minecraft:barrel[facing=up]")
    a(f"fill {x0} {DECK + 1} {mz + 1} {x0} {DECK + 3} {mz + 1} minecraft:spruce_fence")
    a(f"fill {x0 + 3} {DECK + 1} {mz + 1} {x0 + 3} {DECK + 3} {mz + 1} minecraft:spruce_fence")
    a(f"fill {x0 + 1} {DECK + 1} {mz + 1} {x0 + 2} {DECK + 1} {mz + 1} minecraft:spruce_slab[type=top]")
    a(f"setblock {x0 + 1} {DECK + 2} {mz + 1} minecraft:{rng.choice(GOODS)}")
    a(f"setblock {x0 + 2} {DECK + 2} {mz + 1} minecraft:{rng.choice(GOODS)}")
    for x in range(x0, x0 + 4):
        col = c1 if (x - x0) % 2 == 0 else c2
        a(f"fill {x} {DECK + 4} {mz - 2} {x} {DECK + 4} {mz + 2} minecraft:{col}")
    a(f"setblock {x0 + 1} {DECK + 3} {mz} minecraft:lantern[hanging=true]")
    a(f"setblock {x0 + 2} {DECK + 2} {mz - 3} minecraft:cyan_wall_banner[facing=north]{BANNER}")
    stall += 1

# ---------------------------------------------------------------- cliff houses
WALLS = [("calcite", "stripped_dark_oak_log"), ("white_terracotta", "stripped_spruce_log"), ("spruce_planks", "dark_oak_log"),
         ("bricks", "stripped_dark_oak_log"), ("mud_bricks", "stripped_spruce_log"), ("calcite", "spruce_log")]
ROOFS = [("acacia_stairs", "acacia_planks"), ("dark_oak_stairs", "dark_oak_planks"), ("mangrove_stairs", "mangrove_planks"),
         ("spruce_stairs", "spruce_planks"), ("brick_stairs", "bricks"), ("acacia_stairs", "acacia_planks")]

def cliff(slots, inward, out_face, in_face, along):
    """Tiered houses carved into a wall. inward: (dx, dz) into the rock; along: axis of the face ('z' or 'x').
    slots: list of (a0, a1, F) with the slot's span along the face and its face coordinate (first rock cell)."""
    dx, dz = inward
    for a0, a1, F in slots:
        T = rng.randint(2, 4)
        cap = DECK + 6 * (T - 1) + 9
        def P(o, s):                          # offset into the rock, position along the face -> (x, z)
            return (F + dx * o, s) if along == "z" else (s, F + dz * o)
        a(f"# cliff slot {along} {a0}..{a1}, face {F}, {T} tiers")
        # gravel and sand in the rock above would fall into the carving: turn them to stone first
        xa_, za_ = P(-4, a0 - 1); xb_, zb_ = P(6 * T - 1, a1 + 1)
        for fb in ("gravel", "sand", "red_sand"):
            a(f"fill {min(xa_, xb_)} {cap + 1} {min(za_, zb_)} {max(xa_, xb_)} {cap + 16} {max(za_, zb_)} minecraft:stone replace minecraft:{fb}")
        # a small plaza in front of the cliff, level with the promenade
        for o in range(-4, 0):
            for sp in range(a0, a1 + 2):
                x, z = P(o, sp)
                if (x, z) in lagoon or (x, z) in prom or keepout(x, z):
                    continue
                a(f"fill {x} {DECK - 6} {z} {x} {DECK} {z} minecraft:cobbled_deepslate replace #minecraft:replaceable")
                a(f"setblock {x} {DECK} {z} minecraft:deepslate_bricks")
                a(f"fill {x} {DECK + 1} {z} {x} {cap} {z} minecraft:air")
        # carve the stepped alcove, floor each tier
        for o in range(0, 6 * T):
            t = o // 6
            B = DECK + 6 * t
            x1, z1 = P(o, a0)
            x2, z2 = P(o, a1)
            a(f"fill {x1} {B - 6} {z1} {x2} {B} {z2} minecraft:cobbled_deepslate replace #minecraft:replaceable")
            a(f"fill {x1} {B} {z1} {x2} {B} {z2} minecraft:deepslate_bricks")
            a(f"fill {x1} {B + 1} {z1} {x2} {cap} {z2} minecraft:air")
        # a house on every tier
        for t in range(T):
            B = DECK + 6 * t
            wall, frame = rng.choice(WALLS)
            rst, rfull = rng.choice(ROOFS)
            o0, o1 = 6 * t + 1, 6 * t + 5
            for o in range(o0, o1 + 1):
                x1, z1 = P(o, a0); x2, z2 = P(o, a1)
                a(f"fill {x1} {B} {z1} {x2} {B} {z2} minecraft:spruce_planks")
            # walls: a shell, hollow inside
            x1, z1 = P(o0, a0); x2, z2 = P(o1, a1)
            a(f"fill {min(x1, x2)} {B + 1} {min(z1, z2)} {max(x1, x2)} {B + 4} {max(z1, z2)} minecraft:{wall} hollow")
            ix1, iz1 = P(o0 + 1, a0 + 1); ix2, iz2 = P(o1 - 1, a1 - 1)          # hollow fills the bottom face too: clear the room
            a(f"fill {min(ix1, ix2)} {B + 1} {min(iz1, iz2)} {max(ix1, ix2)} {B + 3} {max(iz1, iz2)} minecraft:air")
            for o in (o0, o1):
                for s in (a0, a1):
                    cx, cz = P(o, s)
                    a(f"fill {cx} {B + 1} {cz} {cx} {B + 4} {cz} minecraft:{frame}")
            # roof: a gable along the face
            for k, (orow_a, orow_b) in enumerate(((o0, o1), (o0 + 1, o1 - 1))):
                y = B + 5 + k
                for orow, fdir in ((orow_a, in_face), (orow_b, out_face)):
                    xa_, za_ = P(orow, a0); xb_, zb_ = P(orow, a1)
                    a(f"fill {xa_} {y} {za_} {xb_} {y} {zb_} minecraft:{rst}[facing={fdir}]")
            xa_, za_ = P(o0 + 2, a0); xb_, zb_ = P(o0 + 2, a1)
            a(f"fill {xa_} {B + 7} {za_} {xb_} {B + 7} {zb_} minecraft:{rfull}")
            for s in (a0, a1):                 # gable ends
                xa_, za_ = P(o0 + 1, s); xb_, zb_ = P(o1 - 1, s)
                a(f"fill {xa_} {B + 5} {za_} {xb_} {B + 6} {zb_} minecraft:{wall}")
            # the front: a door, windows, lamps, a banner, a lantern inside
            mid = (a0 + a1) // 2
            dx_, dz_ = P(o0, mid)
            a(f"fill {dx_} {B + 1} {dz_} {dx_} {B + 2} {dz_} minecraft:air")
            for s in (a0 + 1, a1 - 1):
                if s != mid:
                    wx, wz = P(o0, s)
                    a(f"fill {wx} {B + 2} {wz} {wx} {B + 3} {wz} minecraft:glass_pane")
            for s in (mid - 1, mid + 1):
                lx, lz = P(o0, s)
                if a0 < s < a1:
                    a(f"setblock {lx} {B + 4} {lz} minecraft:shroomlight")
            ix, iz = P(o0 + 2, mid)
            a(f"setblock {ix} {B + 4} {iz} minecraft:lantern[hanging=true]")
            if rng.random() < 0.5:
                bx, bz = P(o0 - 1, a0 + 1)
                a(f"setblock {bx} {B + 3} {bz} minecraft:cyan_wall_banner[facing={out_face}]{BANNER}")
            # a chimney with smoke on some
            if rng.random() < 0.6:
                cx, cz = P(o1 - 1, a1 - 1)
                a(f"fill {cx} {B + 5} {cz} {cx} {B + 8} {cz} minecraft:bricks")
                a(f"setblock {cx} {B + 9} {cz} minecraft:campfire[lit=true]")
            # a flower box under a window
            fx, fz = P(o0 - 1, a0 + 1)
            if t > 0:
                a(f"setblock {fx} {B + 1} {fz} minecraft:potted_{rng.choice(['red_tulip', 'azalea_bush', 'blue_orchid', 'poppy'])}")
        # stairs up the gap on the far side of the slot
        g = a1 + 1
        for o in range(0, 6 * (T - 1)):
            x, z = P(o, g)
            y = DECK + 1 + o
            a(f"fill {x} {DECK - 6} {z} {x} {y - 1} {z} minecraft:cobbled_deepslate")
            a(f"setblock {x} {y} {z} minecraft:deepslate_brick_stairs[facing={in_face}]")
            a(f"fill {x} {y + 1} {z} {x} {y + 3} {z} minecraft:air")
        x, z = P(6 * (T - 1), g)
        a(f"fill {x} {DECK + 6 * (T - 1) + 1} {z} {x} {DECK + 6 * (T - 1) + 3} {z} minecraft:air")
        # anything that fell into the carving
        xa_, za_ = P(-4, a0 - 1); xb_, zb_ = P(6 * T - 1, a1 + 1)
        for fb in ("gravel", "sand", "red_sand"):
            a(f"fill {min(xa_, xb_)} {DECK + 1} {min(za_, zb_)} {max(xa_, xb_)} {cap} {max(za_, zb_)} minecraft:air replace minecraft:{fb}")

def face_w(z):
    for x in range(62, 30, -1):            # starts clear of the ledge stairs (x 63..73)
        if all(rock(x - i, z) for i in range(5)):
            return x
    return None
def face_s(x):
    for z in range(176, 216):
        if all(rock(x, z + i) for i in range(5)):
            return z
    return None

west = []
for z0 in (146, 154, 162):
    fs = [face_w(z) for z in range(z0, z0 + 7)]
    if None not in fs:
        west.append((z0, z0 + 6, max(fs)))
south = []
for x0 in (74, 82, 90):
    fs = [face_s(x) for x in range(x0, x0 + 7)]
    if None not in fs:
        south.append((x0, x0 + 6, min(fs)))
a("# cliff houses: the wall beside the ledge stairs")
cliff(west, (-1, 0), "east", "west", "z")
a("# cliff houses: the wall at the far end of the lagoon")
cliff(south, (0, 1), "north", "south", "x")

# ---------------------------------------------------------------- the ceiling
a("# the ceiling: glow-berry vines and lanterns on chains over the water and the promenade")
open_cells = sorted(lagoon | prom)
for x, z in open_cells:
    c = ceil(x, z)
    f = floor(x, z)
    if c is None or abs(x - (TX0 + 3)) <= 5 and abs(z - (TZ0 + 3)) <= 5:
        continue
    span = c - DECK
    r = rng.random()
    if r < 0.07 and span > 18:
        L = rng.randint(5, min(22, span - 12))
        a(f"fill {x} {c - L + 1} {z} {x} {c - 1} {z} minecraft:cave_vines_plant[berries={'true' if rng.random() < 0.6 else 'false'}]")
        a(f"setblock {x} {c - L} {z} minecraft:cave_vines[berries=true]")
    elif r < 0.085 and span > 16:
        L = rng.randint(4, min(16, span - 10))
        a(f"fill {x} {c - L + 1} {z} {x} {c - 1} {z} minecraft:iron_chain")
        a(f"setblock {x} {c - L} {z} minecraft:lantern[hanging=true]")

# ---------------------------------------------------------------- glow squid
a("# glow squid in the lagoon, held still")
for _ in range(6):
    x, z = rng.choice(sorted(lagoon))
    a(f"summon minecraft:glow_squid {x + 0.5} {BED + 3} {z + 0.5} {{NoAI:1b,PersistenceRequired:1b,Invulnerable:1b,Silent:1b,Tags:[\"harbor_squid\"]}}")
a("kill @e[type=minecraft:item,x=30,y=-60,z=112,dx=80,dy=90,dz=104]")

head = ["kill @e[type=minecraft:glow_squid,tag=harbor_squid]"]
cmds = head + C
n = 0
for i in range(0, len(cmds), 3000):
    (OUT / f"build_{n}.mcfunction").write_text("\n".join(cmds[i:i + 3000]) + "\n")
    n += 1
print(f"harbor: {len(cmds)} commands in {n} files; lagoon {len(lagoon)} cells, promenade {len(prom)}, posts {len(posts)}, "
      f"boats {len(boats)}, stalls {stall}, cliff slots west {west} south {south}")
