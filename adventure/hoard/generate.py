"""The Hoard (2026-11-04): writes cavern:hoard/build_N.

A company's reservoir cut in the rock between the Root Cathedral and the
Undercity (adventure/hoard/BRIEF.md). One floor of still water, 5 deep
(y -44..-40), under one order of stone: 13 by 7 bays of 6, columns of
polished andesite standing in the water, semicircular arches and shallow
sail domes, crowns at y -26. At the centre (45, 330) four faceted piers
carry great arches 18 across, pendentives in stepped carving and a
shallow dome whose crown is y -15, with a 3x3 oculus open to a daylight
shaft. Under the oculus a disc of open water floored in prismarine and
the gauge column, smooth stone double slabs whose seams mark every half
block. Four lesser 1x1 shafts light the bays at (21, 318), (21, 342),
(69, 318) and (69, 342), off the axis, so nothing lit stands between the
west threshold and the gauge; the field between stays dark.

The walk, feet y -38: the west threshold (x 0..3) from the door at
(0, -38, 330), a platform, a causeway on the axis to an octagonal ring
round the gauge (inner edge 5 from the centre), a causeway east, the east
platform and threshold to the door at (90, -38, 330), and a spur south
from the ring to the keeper's door (44..46, z 360): a causeway like the
others, 3 wide on x 44..46 between the column lines at x 42 and 48, across
the south aisle and its maintenance walk, then a level 3 x 4 threshold
(z 357..359) boarded in spruce. Headroom is 4 or more the whole way, feet
y -38. The servant ring:
low barrel-vaulted aisles along the north and south walls (crowns y -32)
with a one-wide maintenance walk round all four walls, two gauge houses
with one window each facing the gauge and a lantern on the desk (the only
lamps; the north house on the cross axis, the south one a bay east of the
spur, x 49..55, its window at x 52 looking past the column at (48, 351)), three north sluices (culverts under the walk, iron gates, a chain
on each), and the hoist tower in the north-east corner, where a chain
hangs into the well. Light: daylight down the shafts; the lit thread of
the walks is glow lichen on the water side of each walk, low and hidden.

Palettes run dark to light by value: tuff and mossy brick at the water
line (the stains stand 1.5 above the water: it has been higher), stone
bricks, smooth stone, white terracotta, polished diorite and calcite
toward the shafts (salt bloom under each one). Arches in white
terracotta, columns in polished andesite with a few old repairs.

Keeps clear of: everything outside x 0..90, z 300..360 except the five
shafts, which rise through the badlands floor (y 64, terracotta, no
building within 16, no protected region) and are capped flush with
glass under an iron trapdoor grate, inside a low lead-grey hood open to
the south. The tunnels (adventure/undertunnels) stop at x -1 and x 91;
this generator writes the door cells and nothing beyond them. The keeper's
way (adventure/undertunnels) opens the south face at x 44..46, z 360; this
generator leaves that face solid, so rerunning cavern:hoard closes it until
the tunnels run again. Inputs: adventure/hoard/site.json (survey.py) and
v1_open.txt, the cells the first deployed build (2026-11-04) left open: any
of them this build does not use is filled back to rock, and its decorations
are cleared first, top-down, so none drops as an item. Run with chunks x 0..5, z 18..22
force-loaded (x 0..95, z 288..367; the shaft tops are inside them):
    /function cavern:hoard/build_0 .. build_N
Then protect it: yawp region `hoard` over x 0..90, y -46..70, z 300..360.
Mist on the water (Fraser) needs particles or entities and is not built.
"""
import json, math, random, pathlib, zlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "server/datapacks/cavern/data/cavern/function/hoard"
SITE = json.loads((pathlib.Path(__file__).parent / "site.json").read_text())
SURF = {}
for cols in SITE["surface"].values():
    for k, v in cols.items():
        SURF[tuple(map(int, k.split(",")))] = v[0]

X0, X1, Z0, Z1 = 0, 90, 300, 360
CX, CZ = 45, 330
WBOT, WTOP, FLOOR = -44, -40, -45          # water cells, the reservoir floor
DECK, FEET = -39, -38                      # walk surface block, feet level
SPRING = -30.0                             # top of the capitals, 9 above the water
COLS_X = [6 + 6 * i for i in range(14)]
COLS_Z = [309 + 6 * j for j in range(8)]
DOME = (36, 54, 321, 339)
HALL = (4, 86, 303, 357)
FIELD_Z = (309, 351)
AISLES = {"n": (303, 308, 305.5), "s": (352, 357, 354.5)}
# the lesser shafts stand off the axis, over the bays 24 east and west of the
# centre and 12 north and south of the walk, so nothing lit stands between
# the threshold and the gauge
SHAFTS = {"oculus": (45, 330, 1), "nw": (21, 318, 0), "sw": (21, 342, 0),
          "ne": (69, 318, 0), "se": (69, 342, 0)}     # half-width of the shaft
SLUICES = (15, 45, 75)
SPUR_X = (44, 45, 46)       # the spur to the keeper's door, between the column lines at x 42 and 48
SPUR_Z = (338, 357)         # deck from the ring's outer edge across the south aisle
S_SILL = (358, 359)         # the threshold cut through the south wall; the face is z 360
S_DOOR = (45, -38, 360)
LICHEN_SPUR = 4
N_REPAIRS = 7               # columns with an old repair patch
LICHEN_EVERY = 4            # lit thread spacing on the causeways and ring
LICHEN_SERVANT = 7          # and on the maintenance walks

rng = random.Random(1188)


def n2(a, b, k, f=0.13):
    """Smooth noise in -1..1."""
    return (math.sin(a * f + k * 1.7 + b * f * 0.37) * 0.5
            + math.sin(b * f * 1.13 - a * f * 0.41 + k * 2.3) * 0.5)


def h01(*a):
    """Seeded hash in 0..1 for a cell (crc32: Python's own str hash changes every run)."""
    return random.Random(zlib.crc32(repr(a).encode())).random()


def in_dome(x, z):
    return DOME[0] <= x <= DOME[1] and DOME[2] <= z <= DOME[3]


def bay_d(v, c0):
    """Offset from the nearest bay centre on a 6 grid whose lines are at c0 + 6k: -3 on a line."""
    return ((v - c0 - 3 + 3) % 6) - 3


def ceiling(x, z):
    """Highest air cell over (x, z) in the hall, and which part of the vault is above it."""
    if in_dome(x, z):
        d = math.hypot(x - CX, z - CZ)
        edge = x in (DOME[0], DOME[1]) or z in (DOME[2], DOME[3])
        if d >= 9:
            h = SPRING + math.sqrt(max(0.0, 162 - d * d))
            part = "garch" if edge else "pend"
        else:
            h = -24.75 + math.sqrt(95.0625 - d * d)
            part = "dome"
        top = math.ceil(h - 0.5) - 1
        return (top - 2 if edge else top), part
    if FIELD_Z[0] <= z <= FIELD_Z[1]:
        dx, dz = bay_d(x, 6), bay_d(z, 309)
        h = SPRING + 0.25 + math.sqrt(max(0.0, 18.0625 - dx * dx - dz * dz))
        top = math.ceil(h - 0.5) - 1
        rib = dx == -3 or dz == -3
        return (top - 1 if rib else top), ("rib" if rib else "vault")
    for a, b, c in AISLES.values():
        if a <= z <= b:
            dz = z - c
            h = -35 + math.sqrt(max(0.0, 12.25 - dz * dz))
            top = math.ceil(h - 0.5) - 1
            rib = bay_d(x, 6) == -3
            return (top - 1 if rib else top), ("arib" if rib else "aisle")
    raise ValueError((x, z))


AIR, WATER = set(), set()
SOLID = {}          # cell -> block (structure); shell cells are added later
PART = {}           # (x, z) -> vault part over the hall
DECO = {}           # cell -> block, placed after the fluids
HANG = {}           # cell -> block, placed last, top-down


def solid(c, b):
    SOLID[c] = b
    AIR.discard(c); WATER.discard(c)


# ---------------------------------------------------------------- the hall
for x in range(HALL[0], HALL[1] + 1):
    for z in range(HALL[2], HALL[3] + 1):
        top, part = ceiling(x, z)
        PART[(x, z)] = part
        WATER.update((x, y, z) for y in range(WBOT, WTOP + 1))
        AIR.update((x, y, z) for y in range(DECK, top + 1))

# the thresholds: 4 deep, 3 wide, 4 high, behind a door one wide and three high
for sx, xs, door in ((1, (1, 2, 3), 0), (-1, (87, 88, 89), 90)):
    for x in xs:
        for z in (329, 330, 331):
            AIR.update((x, y, z) for y in range(FEET, FEET + 4))
    AIR.update((door, y, CZ) for y in range(FEET, FEET + 3))

# ---------------------------------------------------------------- the shafts
SHAFT_AIR, GLASS = set(), {}
for name, (sx, sz, hw) in SHAFTS.items():
    if name == "oculus":
        base = ceiling(sx, sz)[0] + 1          # the dome crown, y -15
    else:
        base = ceiling(sx, sz)[0] + 1          # a bay crown, y -26
    for x in range(sx - hw - 1, sx + hw + 2):
        for z in range(sz - hw - 1, sz + hw + 2):
            for y in (base, base + 1):         # the flared mouth
                SHAFT_AIR.add((x, y, z))
    for x in range(sx - hw, sx + hw + 1):
        for z in range(sz - hw, sz + hw + 1):
            top = SURF[(x, z)]
            for y in range(base + 2, top):
                SHAFT_AIR.add((x, y, z))
            GLASS[(x, top, z)] = "glass"
AIR |= SHAFT_AIR

# ---------------------------------------------------------------- structure
def column(x, z, kind):
    stain = -38 + (1 if h01("st", x, z) < 0.35 else 0)       # stains to 1.5 above the water
    for y in range(WBOT, -30):
        if y <= WTOP:
            b = "tuff" if y < WTOP else "polished_tuff"
        elif y <= stain:
            b = "mossy_stone_bricks" if y == DECK else "tuff_bricks"
        else:
            b = "polished_andesite"
        if kind == "gauge":
            b = "smooth_stone_slab[type=double]" if y > WTOP else "tuff"
        solid((x, y, z), b)
    solid((x, -31, z), "calcite" if kind == "gauge" else "smooth_stone")


PIERS = [(DOME[0], DOME[2]), (DOME[1], DOME[2]), (DOME[0], DOME[3]), (DOME[1], DOME[3])]
COLUMNS = []
for x in COLS_X:
    for z in COLS_Z:
        if in_dome(x, z):
            continue
        COLUMNS.append((x, z))
        column(x, z, "plain")
assert len(COLUMNS) == 14 * 8 - 16, len(COLUMNS)
column(CX, CZ, "gauge")

# old repairs on a few columns: a patch in plainer stone
for x, z in rng.sample([c for c in COLUMNS if abs(c[1] - CZ) <= 9 or c[0] < 30 or c[0] > 60], N_REPAIRS):
    y0 = rng.randint(-36, -33)
    b = rng.choice(["andesite", "stone", "andesite"])
    for y in range(y0, y0 + rng.choice([1, 2, 2])):
        SOLID[(x, y, z)] = b

# the four great piers: a faceted plus, limestone in a finer cut, rich capitals
for px, pz in PIERS:
    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        for y in range(WBOT, -32):
            b = ("polished_tuff" if y <= WTOP else "tuff_bricks" if y <= -38 else
                 "polished_diorite" if (dx, dz) != (0, 0) else "smooth_stone")
            solid((px + dx, y, pz + dz), b)
        solid((px + dx, -32, pz + dz), "chiseled_stone_bricks")
        solid((px + dx, -31, pz + dz), "polished_diorite" if (dx, dz) == (0, 0) else "chiseled_stone_bricks")
    for dx, dz, f in ((1, 1, "north"), (-1, 1, "north"), (1, -1, "south"), (-1, -1, "south")):
        solid((px + dx, -31, pz + dz), f"polished_diorite_stairs[facing={f},half=top,waterlogged=false]")

WALK = set()        # deck cells of the visitor's walk
KERB = set()


def deck(x, z, b="stone_bricks", band="tuff_bricks"):
    solid((x, DECK, z), b)
    solid((x, WTOP, z), band)
    WALK.add((x, z))


# causeways on low arches that keep the 6 rhythm
for xs in (range(8, 38), range(53, 83)):
    for x in xs:
        for z in (329, 330, 331):
            deck(x, z)
            near = min(abs(x - c) for c in COLS_X)
            if near == 0:
                for y in range(WBOT, WTOP):
                    solid((x, y, z), "tuff_bricks")
            elif near == 1:
                solid((x, WTOP - 1, z), "tuff_bricks")


def octd(dx, dz):
    return max(abs(dx), abs(dz), (abs(dx) + abs(dz)) * 0.7071)


RING = set()
for dx in range(-8, 9):
    for dz in range(-8, 9):
        o = octd(dx, dz)
        if 5 <= o < 7.9:
            x, z = CX + dx, CZ + dz
            RING.add((x, z))
            deck(x, z)
            if (dx == 0 or dz == 0) and max(abs(dx), abs(dz)) == 6 or abs(dx) == abs(dz) == 5:
                for y in range(WBOT, WTOP):
                    solid((x, y, z), "tuff_bricks")

# platforms in front of the thresholds
for xs in (range(4, 8), range(83, 87)):
    for x in xs:
        for z in range(328, 333):
            for y in range(WBOT, DECK + 1):
                solid((x, y, z), "tuff_bricks" if y < DECK else "stone_bricks")
            WALK.add((x, z))

# the spur to the keeper's door: the causeway's build, piers on the column lines
for z in range(SPUR_Z[0], SPUR_Z[1] + 1):
    for x in SPUR_X:
        deck(x, z)
        near = min(abs(z - c) for c in COLS_Z + [SPUR_Z[1]])
        if near == 0:
            for y in range(WBOT, WTOP):
                solid((x, y, z), "tuff_bricks")
        elif near == 1:
            solid((x, WTOP - 1, z), "tuff_bricks")
# its threshold through the south wall, level, 3 wide and 4 high, boarded like the keeper's way
for z in S_SILL:
    for x in SPUR_X:
        solid((x, DECK, z), "spruce_planks")
        for y in range(FEET, FEET + 4):
            AIR.add((x, y, z))

# the maintenance walks, one wide, against the walls
SERVANT = set()
for x in range(4, 81):
    SERVANT.add((x, 303))
for x in range(4, 87):
    SERVANT.add((x, 357))
for z in range(303, 358):
    SERVANT.add((4, z))
for z in range(309, 358):
    SERVANT.add((86, z))
for x, z in SERVANT:
    if (x, z) not in WALK:
        solid((x, DECK, z), "polished_tuff")

# the gauge houses: 5 by 4 inside, cut into the long walls; the north one on the
# cross axis, the south one a bay east of the spur so the keeper's way passes it
HOUSES = {"n": (45, 301, 304, 305, 300, 303, "south", "north"), "s": (52, 356, 359, 355, 360, 357, "north", "south")}
HOUSE_CELLS, HOUSE_SHELL, WINDOWS = set(), set(), {}
for key, (hx, za, zb, zf, zback, zwalk, out, inward) in HOUSES.items():
    zlo, zhi = min(za, zf), max(zb, zf)
    HOUSE_SHELL.update((x, zback) for x in range(hx - 3, hx + 4))
    for x in range(hx - 3, hx + 4):
        for z in range(zlo, zhi + 1):
            HOUSE_CELLS.add((x, z))
            inside = hx - 2 <= x <= hx + 2 and za <= z <= zb
            for y in range(WBOT, -34):
                c = (x, y, z)
                if inside and FEET <= y <= -36:
                    AIR.add(c); WATER.discard(c); SOLID.pop(c, None)
                elif y == DECK and inside:
                    solid(c, "spruce_planks")
                else:
                    solid(c, "tuff_bricks" if x in (hx - 3, hx + 3) or y < DECK else "polished_tuff")
            # above the roof the house is mass up to the aisle vault
            for y in range(-34, -28):
                if (x, y, z) in AIR:
                    AIR.discard((x, y, z))
                    SOLID[(x, y, z)] = "tuff_bricks" if y == -34 else "stone_bricks"
    for x in (hx - 3, hx + 3):               # doorways for the maintenance walk
        for y in (FEET, FEET + 1):
            c = (x, y, zwalk)
            SOLID.pop(c, None); AIR.add(c)
        SOLID[(x, DECK, zwalk)] = "polished_tuff"
    win = (hx, FEET + 1, zf)
    SOLID.pop(win, None); AIR.add(win)        # the window, 1 square, to the gauge
    WINDOWS[key] = win
    zd = za if key == "s" else zb             # desk row against the front wall
    for x in (hx - 1, hx, hx + 1):
        DECO[(x, FEET, zd)] = "spruce_slab[type=top]"
    DECO[(hx - 1, FEET + 1, zd)] = "lantern[hanging=false]"
    DECO[(hx + 2, FEET, zd)] = f"lectern[facing={inward}]"
    DECO[(hx - 2, FEET, za if key == "n" else zb)] = "barrel[facing=up]"

# the sluices: culverts under the north walk, gates of iron bars, a chain on each
for c in SLUICES:
    zmouth = 306 if c == 45 else 303
    zgate = 305 if c == 45 else 302
    for x in (c - 1, c, c + 1):
        for z in range(301, zmouth):
            for y in (WTOP - 1, WTOP):
                cell = (x, y, z)
                SOLID.pop(cell, None); AIR.discard(cell)
                if z == zgate:
                    DECO[cell] = ("iron_chain[axis=y,waterlogged=true]" if x == c
                                  else "iron_bars[waterlogged=true]")
                else:
                    WATER.add(cell)

# the hoist tower: 5 square inside, north-east corner, a chain into the well
TOWER = (82, 86, 303, 307)
for x in range(81, 87):
    for z in range(302, 309):
        inside = TOWER[0] <= x <= TOWER[1] and TOWER[2] <= z <= TOWER[3]
        for y in range(WBOT, -16):
            c = (x, y, z)
            if inside:
                if y <= WTOP:
                    WATER.add(c); AIR.discard(c); SOLID.pop(c, None)
                elif y <= -18:
                    AIR.add(c); WATER.discard(c); SOLID.pop(c, None)
                else:
                    solid(c, "stone_bricks")
            elif x == 81 or z == 308:
                solid(c, "tuff_bricks" if y <= -37 else "stone_bricks")
for x in range(82, 87):
    solid((x, DECK, 303), "polished_tuff")
for z in range(303, 308):
    solid((86, DECK, z), "polished_tuff")
for c in [(81, FEET, 303), (81, FEET + 1, 303), (86, FEET, 308), (86, FEET + 1, 308)]:
    SOLID.pop(c, None); AIR.add(c)
SOLID[(81, DECK, 303)] = "polished_tuff"
SOLID[(86, DECK, 308)] = "polished_tuff"
for y in range(-44, -41):                      # the well's outfall to the hall, under water
    c = (81, y, 305)
    SOLID.pop(c, None); WATER.add(c)
for x in range(82, 87):
    HANG[(x, -19, 305)] = "stripped_spruce_log[axis=x]"
for y in range(-38, -19):
    HANG[(84, y, 305)] = "iron_chain[axis=y]"
DECO[(84, DECK, 305)] = "cauldron"

# ---------------------------------------------------------------- the lit thread
def lichen(cell, toward):
    if cell in AIR and cell not in DECO:
        DECO[cell] = f"glow_lichen[{toward}=true]"


for x in list(range(9, 37, LICHEN_EVERY)) + [90 - x for x in range(9, 37, LICHEN_EVERY)]:
    side = (abs(x - CX) // LICHEN_EVERY) % 2
    lichen((x, DECK, 328 if side else 332), "south" if side else "north")
for z in range(SPUR_Z[0] + 3, SPUR_Z[1] - 1, LICHEN_SPUR):
    side = ((z - SPUR_Z[0]) // LICHEN_SPUR) % 2
    lichen((SPUR_X[0] - 1, DECK, z) if side else (SPUR_X[-1] + 1, DECK, z), "east" if side else "west")
for (x, z) in sorted(RING):
    dx, dz = x - CX, z - CZ
    if octd(dx, dz) >= 7 and (abs(dx) + abs(dz)) % 3 == 0:
        for ox, oz, f in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
            nx, nz = x + ox, z + oz
            if (nx, nz) not in RING and (nx, nz) not in WALK and octd(nx - CX, nz - CZ) > 7:
                lichen((nx, DECK, nz), f)
                break
for x, z in sorted(SERVANT):
    if (x + z) % LICHEN_SERVANT:
        continue
    if z == 303 and x < 81:
        lichen((x, DECK, 304), "north")
    elif z == 357:
        lichen((x, DECK, 356), "south")
    elif x == 4 and not 328 <= z <= 332:
        lichen((5, DECK, z), "west")
    elif x == 86 and not 328 <= z <= 332:
        lichen((85, DECK, z), "east")
lichen((85, DECK, 306), "east")

# one drip from the oculus edge: a stalactite under a sealed cup of water
DRIP = (43, -14, 328)
HANG[DRIP] = "pointed_dripstone[vertical_direction=down,thickness=tip]"
DRIP_WATER = (43, -12, 328)
assert DRIP in AIR and (43, -13, 328) not in AIR

# ---------------------------------------------------------------- the shell
INTERIOR = AIR | WATER | set(DECO) | set(HANG)
INTERIOR.discard(DRIP_WATER)
for c in list(HANG):
    INTERIOR.add(c)
SHELL = set()
N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
for (x, y, z) in INTERIOR:
    for dx, dy, dz in N6:
        c = (x + dx, y + dy, z + dz)
        if c in INTERIOR or c in SOLID or c in GLASS:
            continue
        if not (X0 <= c[0] <= X1):
            continue                       # beyond a door: the tunnel's own lining
        SHELL.add(c)
for dx, dy, dz in N6:                      # seal the drip's cup
    c = (DRIP_WATER[0] + dx, DRIP_WATER[1] + dy, DRIP_WATER[2] + dz)
    assert c not in INTERIOR, c
    if c not in SOLID:
        SHELL.add(c)


def light(x, y, z):
    """0..1: how near the cell is to a shaft's light."""
    best = 0.0
    for name, (sx, sz, hw) in SHAFTS.items():
        d = max(0.0, math.hypot(x - sx, z - sz) - hw - 0.5)
        if name == "oculus":
            best = max(best, math.exp(-d / 6.5))
        else:
            best = max(best, 0.55 * math.exp(-d / 3.0))
    return best


LIME = ["tuff_bricks", "stone_bricks", "smooth_stone", "white_terracotta", "polished_diorite", "calcite"]
RIB = ["white_terracotta", "white_terracotta", "white_terracotta", "white_terracotta", "calcite", "calcite"]
WALLP = ["tuff_bricks", "stone_bricks", "stone_bricks", "smooth_stone", "polished_diorite", "calcite"]


def pick(pal, v):
    return pal[max(0, min(len(pal) - 1, int(round(v))))]


def shell_block(c):
    x, y, z = c
    below_int = (x, y - 1, z) in INTERIOR
    above_int = (x, y + 1, z) in INTERIOR
    in_shaft = y > -14 or any(abs(x - sx) <= hw + 2 and abs(z - sz) <= hw + 2 and y >= ceiling(sx, sz)[0] + 1
                               for sx, sz, hw in SHAFTS.values())
    # the reservoir floor
    if above_int and (x, y + 1, z) in WATER:
        d = math.hypot(x - CX, z - CZ)
        if d < 3.2:
            return "prismarine"
        if d < 4.6:
            return "prismarine_bricks" if n2(x, z, 4, 0.9) > -0.3 else "prismarine"
        if d < 6:
            return "dark_prismarine"
        for name, (sx, sz, hw) in SHAFTS.items():
            if name != "oculus" and math.hypot(x - sx, z - sz) < 1.6:
                return "calcite" if math.hypot(x - sx, z - sz) < 0.7 else "diorite"
        return "mud" if n2(x, z, 5, 0.11) > 0.35 else "deepslate_tiles" if n2(x, z, 6, 0.2) > -0.2 else "tuff"
    # thresholds: servant mass in the company cut's deepslate, carried in from the tunnel
    if (x <= 3 or x >= 87) and 328 <= z <= 332 and y <= FEET + 4:
        if above_int:
            return "polished_deepslate"
        if x in (3, 87) and y == FEET + 4:
            return "chiseled_deepslate"
        return "deepslate_tiles" if (y + z) % 3 else "deepslate_bricks"
    # the keeper's threshold: the keeper's way's lining, carried in
    if SPUR_X[0] - 1 <= x <= SPUR_X[-1] + 1 and S_SILL[0] <= z <= S_DOOR[2] and FEET - 1 <= y <= FEET + 4:
        if above_int:
            return "spruce_planks"
        if below_int:
            return "stone_bricks"
        return "tuff_bricks" if y == FEET else "stone_bricks"
    # gauge houses and the hoist tower, inside
    if ((x, z) in HOUSE_CELLS or (x, z) in HOUSE_SHELL) and FEET - 1 <= y <= -34 or TOWER[0] - 1 <= x <= TOWER[1] + 1 and 302 <= z <= 308:
        if above_int:
            return "spruce_planks" if (x, z) in HOUSE_CELLS else "polished_tuff"
        return "polished_tuff" if below_int else "stone_bricks"
    # the shafts: lining courses, salt bloom at the mouth
    if in_shaft:
        sy = min(abs(y - (ceiling(sx, sz)[0] + 1)) for sx, sz, hw in SHAFTS.values())
        if sy <= 3:
            return "calcite"
        if y > 58:
            return "polished_andesite"
        return "smooth_stone" if (y // 3 + x + z) % 4 else "stone_bricks"
    L = light(x, y, z)
    part = PART.get((x, z))
    if below_int and part is not None and y > DECK:
        # vault surfaces
        if part in ("dome",):
            d = math.hypot(x - CX, z - CZ)
            return pick(LIME, 5.2 - d * 0.42 + 0.4 * n2(x + y, z, 7, 0.5))
        if part == "pend":
            return "chiseled_stone_bricks" if (x + z + y) % 3 == 0 else pick(LIME, 2.4 + 1.6 * L)
        if part == "garch":
            return pick(RIB, 2.6 + 1.6 * L)
        if part in ("rib", "arib"):
            v = 1.0 + 2.8 * L + (0.6 if part == "rib" else -0.6)
            return pick(RIB, v)
        hf = (y + 30) / 5.0
        v = 1.0 + 0.5 * hf + 3.3 * L + 0.45 * n2(x, z, 8, 0.17) - (0.7 if part == "aisle" else 0)
        b = pick(LIME, v)
        if b == "stone_bricks" and h01("crk", x // 2, y, z) < 0.12:
            b = "cracked_stone_bricks"
        return b
    # walls and faces
    if y <= WTOP:
        return "tuff" if y < WTOP else "polished_tuff"
    stain = -38 + (1 if n2(x + z, y, 9, 0.4) > 0.45 else 0)
    if y <= stain:
        return "mossy_stone_bricks" if y == DECK or n2(x, z, 10, 0.3) > 0.2 else "tuff_bricks"
    hf = (y + 38) / 12.0
    v = 1.0 + 1.1 * hf + 2.6 * L
    # sweating joints: dark streaks down from a course, ragged lengths
    k = x if z in (302, 358) else z
    if n2(k * 3.1, 0, 11, 0.7) > 0.7 and y < -31 - int(4 * h01("sw", k)):
        v -= 1.0
    b = pick(WALLP, v)
    if b == "stone_bricks" and h01("mos", k, y) < 0.06 and y < -34:
        b = "mossy_stone_bricks"
    return b


# dressed courses: each course laid in runs of 1 to 3, a run now and then in the
# stone's near neighbour, so a face never reads as one flat block
SIB = {"stone_bricks": "cracked_stone_bricks", "smooth_stone": "stone", "polished_diorite": "diorite",
       "tuff_bricks": "polished_tuff", "calcite": "polished_diorite", "white_terracotta": "smooth_stone"}
COURSE_P = 0.3


def coursed(c, b):
    if b not in SIB:
        return b
    x, y, z = c
    if (x, y - 1, z) in INTERIOR or (x, y + 1, z) in INTERIOR:
        u, course = x, z                   # ceilings and floors: courses run west to east
    elif (x + 1, y, z) in INTERIOR or (x - 1, y, z) in INTERIOR:
        u, course = z, y
    else:
        u, course = x, y
    run = (u + 2 * (course % 2)) // (1 + int(3 * h01("rl", course, x // 7, z // 7)) % 3 + 1)
    return SIB[b] if h01("run", course, run, x // 13, z // 13) < COURSE_P else b


for c in SHELL:
    SOLID[c] = shell_block(c)
for c, blk in list(SOLID.items()):
    if c[1] != DECK and c[1] > WTOP:
        SOLID[c] = coursed(c, blk)

# kerbs and walk surfaces: a kerb wherever the walk's edge meets open water
for x, z in WALK:
    if any((x + dx, DECK, z + dz) not in SOLID for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        KERB.add((x, z))
for x, z in WALK:
    SOLID[(x, DECK, z)] = "smooth_stone" if (x, z) in KERB else "stone_bricks"
for x, z in SERVANT:
    if (x, z) not in WALK and (x, DECK, z) in SOLID and (x, z) not in HOUSE_CELLS:
        SOLID[(x, DECK, z)] = "polished_tuff"

# the sluice straps: a band of basalt over each side gate, rust bleeding below it
for c in (15, 75):
    for x in (c - 1, c, c + 1):
        SOLID[(x, -36, 302)] = "smooth_basalt"
        for y in range(-38, -36):
            if h01("rust", x, y) < (0.8 if x == c else 0.4):
                SOLID[(x, y, 302)] = "brown_terracotta" if y == -37 else "light_gray_terracotta"
DRIPCUP = {DRIP_WATER: "water"}

# ---------------------------------------------------------------- the hoods, at the surface
HOOD = {}
for name, (sx, sz, hw) in SHAFTS.items():
    top = SURF[(sx, sz)]
    for x in range(sx - hw, sx + hw + 1):
        for z in range(sz - hw, sz + hw + 1):
            HOOD[(x, top + 1, z)] = "iron_trapdoor[facing=south,half=bottom,open=false]"
    r = hw + 1
    for x in range(sx - r, sx + r + 1):
        for z in range(sz - r, sz + r + 1):
            if max(abs(x - sx), abs(z - sz)) != r:
                continue
            HOOD[(x, top, z)] = "polished_deepslate"
            if z > sz and abs(x - sx) < r:
                continue                    # open to the south
            HOOD[(x, top + 1, z)] = "polished_deepslate" if z < sz else "polished_deepslate_slab[type=bottom]"
            if name == "oculus" and z == sz - r:
                HOOD[(x, top + 2, z)] = "polished_deepslate_slab[type=bottom]"
    # weathered rock round the hood, from the ground's own terracotta
    for x, z in [(sx - r - 1, sz - r), (sx + r + 1, sz - r + 1), (sx - r, sz - r - 1)]:
        if rng.random() < 0.8:
            HOOD[(x, top + 1, z)] = rng.choice(["terracotta", "white_terracotta", "smooth_basalt"])

# ---------------------------------------------------------------- checks
INTERIOR = AIR | WATER | set(DECO) | set(HANG)
assert not (AIR & WATER)
assert not (set(SOLID) & INTERIOR), list(set(SOLID) & INTERIOR)[:5]
for c in list(SOLID) + list(INTERIOR):
    x, y, z = c
    assert X0 <= x <= X1 and Z0 <= z <= Z1, c
    assert y <= -12 or c in SHAFT_AIR or c in SOLID and any(
        abs(x - sx) <= hw + 1 and abs(z - sz) <= hw + 1 for sx, sz, hw in SHAFTS.values()), c
for d in ((0, FEET, CZ), (90, FEET, CZ)):
    for k in range(3):
        assert (d[0], d[1] + k, d[2]) in AIR, ("door", d, k)

WATERLOGGED = {c for c, b in list(DECO.items()) + list(HANG.items()) if "waterlogged=true" in b}
HOLDS = set(SOLID) | WATERLOGGED | set(WATER)
for (x, y, z) in WATER:
    for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
        c = (x + dx, y + dy, z + dz)
        assert c in HOLDS, ("water would flow", (x, y, z), c)
for c in WATERLOGGED:
    for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
        n = (c[0] + dx, c[1] + dy, c[2] + dz)
        assert n in HOLDS, ("waterlogged cell leaks", c, n)
for c in (DRIP_WATER,):
    for dx, dy, dz in N6:
        assert (c[0] + dx, c[1] + dy, c[2] + dz) in SOLID, ("drip cup leaks", c)

# every loose or liquid cell of the survey that touches the interior is replaced
LOOSE = {tuple(l[:3]): l[3] for l in SITE["loose"] + SITE["shaft_loose"]}
for c, b in LOOSE.items():
    if c in INTERIOR or c in SOLID:
        continue
    for dx, dy, dz in N6:
        nb = (c[0] + dx, c[1] + dy, c[2] + dz)
        assert nb not in INTERIOR or not (X0 <= c[0] <= X1), ("unsealed", c, b, nb)


# ---------------------------------------------------------------- walkability
def passable(c):
    if c in AIR:
        return c not in DECO or DECO[c].startswith("glow_lichen")
    return c in DECO and DECO[c].startswith("glow_lichen")


def floor_ok(c):
    b = SOLID.get(c) or DECO.get(c)
    return b is not None and "water" not in b and c not in WATER


def walkable(c):
    x, y, z = c
    return passable(c) and passable((x, y + 1, z)) and floor_ok((x, y - 1, z))


def bfs(a, goal):
    seen = {a: None}
    q = [a]
    for c in q:
        if c == goal:
            break
        x, y, z = c
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (0, 1, -1):
                nb = (x + dx, y + dy, z + dz)
                if nb in seen or not walkable(nb):
                    continue
                if dy == 1 and not passable((x, y + 2, z)):
                    continue
                seen[nb] = c
                q.append(nb)
                break
    if goal not in seen:
        return None, len(seen)
    path, c = [], goal
    while c:
        path.append(c); c = seen[c]
    return path[::-1], len(seen)


W_DOOR, E_DOOR = (0, FEET, CZ), (90, FEET, CZ)
S_SILL_END = (S_DOOR[0], FEET, S_SILL[-1])
PATH, REACHED = bfs(W_DOOR, E_DOOR)
assert PATH, f"no walk from door to door ({REACHED} cells reached)"
SPATH, REACHED = bfs(W_DOOR, S_SILL_END)
assert SPATH, f"no walk from the west door to the keeper's door ({REACHED} cells reached)"
_, ALLREACH = bfs(W_DOOR, (-99, 0, 0))

# the spur: level, 3 wide, 4 clear from the ring to the face, nothing standing on it
for z in range(SPUR_Z[0], S_SILL[-1] + 1):
    for x in SPUR_X:
        assert floor_ok((x, DECK, z)), ("spur floor", x, z)
        for y in range(FEET, FEET + 4):
            assert (x, y, z) in AIR and (x, y, z) not in DECO and (x, y, z) not in HANG, ("spur headroom", x, y, z)
for x in SPUR_X:                             # the face the keeper's way opens stays solid here
    for y in range(FEET, FEET + 4):
        assert (x, y, S_DOOR[2]) in SOLID, ("south face", x, y)
assert not any((x, z) in HOUSE_CELLS for x in SPUR_X for z in range(SPUR_Z[0], S_SILL[-1] + 1))
assert not any(abs(c[0] - 45) <= 1 and c[2] >= SPUR_Z[0] for c in COLUMNS), "a column on the spur"


def sightline(a, b, y):
    """Cells crossed between two cells' centres at height y: all must be air."""
    n = int(4 * math.hypot(b[0] - a[0], b[1] - a[1]))
    cells = []
    for i in range(1, n):
        t = i / n
        x, z = a[0] + 0.5 + (b[0] - a[0]) * t, a[1] + 0.5 + (b[1] - a[1]) * t
        c = (math.floor(x), y, math.floor(z))
        if math.hypot(c[0] - CX, c[2] - CZ) < 1:
            break
        cells.append(c)
    return cells


for key, (wx, wy, wz) in WINDOWS.items():
    blocked = [c for c in sightline((wx, wz), (CX, CZ), wy) if c not in AIR]
    assert not blocked, ("gauge-house window does not see the gauge", key, blocked[:3])


def body_bfs(start, goals):
    """A 3-wide, 4-high body on the level walk: it moves along x or z with its width across the move,
    and turns only where a 3 x 3 square is clear."""
    def clear(x, z):
        return all(passable((x, y, z)) for y in range(FEET, FEET + 4)) and floor_ok((x, DECK, z))

    def fits(x, z, ax):
        return all(clear(x + (0 if ax == "x" else k), z + (k if ax == "x" else 0)) for k in (-1, 0, 1))

    seen = {start: None}
    q = [start]
    for st in q:
        x, z, ax = st
        nbs = [(x + 1, z, ax), (x - 1, z, ax)] if ax == "x" else [(x, z + 1, ax), (x, z - 1, ax)]
        other = "z" if ax == "x" else "x"
        if fits(x, z, other):
            nbs.append((x, z, other))
        for nb in nbs:
            if nb not in seen and fits(*nb):
                seen[nb] = st
                q.append(nb)
    return {g: g in seen for g in goals}, len(seen)


BODY_START = (1, CZ, "x")                    # the west door itself is 1 x 3 until the tunnels open it
BODY_GOALS = [(89, CZ, "x"), (S_DOOR[0], S_SILL[-1], "z")]
BODY, BODY_N = body_bfs(BODY_START, BODY_GOALS)
assert all(BODY.values()), ("no 3 x 4 walk", BODY)

# ---------------------------------------------------------------- over the deployed v1
V1_OPEN, V1_DECO = set(), {}
for line in (pathlib.Path(__file__).parent / "v1_open.txt").read_text().split("\n"):
    p = line.split()
    if not p or p[0].startswith("#"):
        continue
    x0, y0, z0, x1, y1, z1 = map(int, p[:6])
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                V1_OPEN.add((x, y, z))
                if p[6] == "deco":
                    V1_DECO[(x, y, z)] = p[7]
NEW_DECO = dict(DECO); NEW_DECO.update(HANG); NEW_DECO.update(HOOD)
WRITTEN = set(SOLID) | AIR | WATER | set(DECO) | set(HANG) | set(HOOD) | set(GLASS) | set(DRIPCUP)
BACKFILL = sorted(V1_OPEN - WRITTEN)
for c in BACKFILL:
    assert not any((c[0] + dx, c[1] + dy, c[2] + dz) in INTERIOR for dx, dy, dz in N6), ("backfill shows", c)
    SOLID[c] = "tuff"
PRECLEAR = sorted((c for c, b in V1_DECO.items() if NEW_DECO.get(c) != b), key=lambda c: -c[1])


# ---------------------------------------------------------------- emit
def boxes(cells):
    """Merge a {cell: block} map into (x0, y0, z0, x1, y1, z1, block) boxes: runs in y, then in x."""
    cols = {}
    for (x, y, z), b in cells.items():
        cols.setdefault((x, z, b), []).append(y)
    runs = []
    for (x, z, b), ys in cols.items():
        ys.sort()
        s = p = ys[0]
        for y in ys[1:] + [None]:
            if y is not None and y == p + 1:
                p = y
                continue
            runs.append((z, s, p, b, x))
            if y is not None:
                s = p = y
    runs.sort()
    out = []
    for r in runs:
        z, s, p, b, x = r
        if out and out[-1][2] == z and out[-1][1] == s and out[-1][4] == p and out[-1][6] == b and out[-1][3] == x - 1 \
                and (out[-1][3] - out[-1][0] + 2) * (p - s + 1) <= 32768:
            o = out[-1]
            out[-1] = (o[0], o[1], o[2], x, o[4], o[5], o[6])
        else:
            out.append((x, s, z, x, p, z, b))
    return out


def cmd(bx):
    x0, y0, z0, x1, y1, z1, b = bx
    if (x0, y0, z0) == (x1, y1, z1):
        return f"setblock {x0} {y0} {z0} {b}"
    return f"fill {x0} {y0} {z0} {x1} {y1} {z1} {b}"


ALL = {}
ALL.update({c: b for c, b in SOLID.items()})
ALL.update(GLASS)
CMDS = [f"setblock {x} {y} {z} air" for x, y, z in PRECLEAR]
CMDS += [cmd(b) for b in sorted(boxes(dict(SOLID)), key=lambda b: (b[1], b[0], b[2]))]
CMDS += [cmd(b) for b in sorted(boxes(dict(GLASS)), key=lambda b: b[1])]
CMDS += [cmd(b) for b in sorted(boxes({c: "air" for c in AIR}), key=lambda b: -b[4])]
CMDS += [cmd(b) for b in sorted(boxes({c: "water" for c in WATER} | DRIPCUP), key=lambda b: b[1])]
CMDS += [f"setblock {x} {y} {z} {b}" for (x, y, z), b in sorted(DECO.items(), key=lambda kv: kv[0][1])]
CMDS += [f"setblock {x} {y} {z} {b}" for (x, y, z), b in sorted(HANG.items(), key=lambda kv: -kv[0][1])]
CMDS += [f"setblock {x} {y} {z} {b}" for (x, y, z), b in sorted(HOOD.items(), key=lambda kv: kv[0][1])]
PER_FILE = 30000


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("*.mcfunction"):
        f.unlink()
    counts = []
    for i in range(0, len(CMDS), PER_FILE):
        part = CMDS[i:i + PER_FILE]
        (OUT / f"build_{i // PER_FILE}.mcfunction").write_text("\n".join(part) + "\n")
        counts.append(len(part))
    cells = list(SOLID) + list(AIR) + list(WATER) + list(DECO) + list(HANG) + list(HOOD) + list(GLASS)
    chunks = sorted({(x >> 4, z >> 4) for x, y, z in cells})
    print(f"{len(CMDS)} commands in {len(counts)} functions {counts}")
    print(f"{len(SOLID)} solid, {len(AIR)} air, {len(WATER)} water, {len(DECO) + len(HANG)} decoration, {len(HOOD) + len(GLASS)} at the surface")
    print(f"walk door to door: {len(PATH)} steps; west door to the keeper's threshold: {len(SPATH)} steps; "
          f"{ALLREACH} walkable cells reachable from the west door")
    print(f"3 x 4 body from the west threshold: {BODY} ({BODY_N} states)")
    print(f"over v1: {len(BACKFILL)} open cells filled back, {len(PRECLEAR)} decorations cleared first")
    print("chunks:", f"x {min(c[0] for c in chunks)}..{max(c[0] for c in chunks)}, z {min(c[1] for c in chunks)}..{max(c[1] for c in chunks)} ({len(chunks)})")


if __name__ == "__main__":
    main()
