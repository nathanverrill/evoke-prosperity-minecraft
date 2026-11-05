"""The Undercity, second pass (2026-11-04): writes cavern:undercity/build_N.

A water company cut a pumping plant into the rock to lift water from a
bore and sell it to the cave town above, then left; the town's poor moved
down into the pipes (adventure/undercity/BRIEF.md). The first pass read as
noise when walked. This pass keeps the plan and cuts the dressing: five
main blocks chosen by value carry every form, flat planes stay flat, and
shape and light do the rest. Story belongs in the tunnels; the place
itself stays calm. Metres are blocks, x = 200 + east, z = 330 + south,
feet y = -52 + height.

Palette. Five main blocks for all structure, dark to light plus one metal
and one accent:
  DARK    polished_blackstone        the company's iron: the Great Valve, pipe
                                     flanges, end plates, gallery, service ring,
                                     catwalk, pump casings, stairs, dome, ceilings
  MID     polished_tuff              cast concrete: drum, hall and Meter House
                                     walls, ribs, pump piers
  LIGHT   smooth_stone               every floor and deck, the sump basin
  METAL   waxed_exposed_cut_copper   the pipe shells (trunk, link, branch,
                                     lanes), motor housings, counters
  ACCENT  blue_concrete              the handwheel, and nowhere else
Shapes of those same materials (no new texture): polished_blackstone_stairs
(steps), polished_blackstone_wall (the tall lamp's post),
waxed_exposed_cut_copper_slab (the long table, the workshop bench).
Decoration, used sparingly: lantern, iron_chain, iron_bars (rails only),
red_wool (the one cloth), candle, potted_brown_mushroom (the one plant).

  Trunk Main     6 m copper main along z 370, deck feet -40, from the west
                 door to the drum: three stalls, a lamp in the crown of
                 every bay, a 3-wide clear way.
  Valve Chamber  the drum, 30 across, centre (250, 372), floor feet -52,
                 wall to -32, dome to -29. The gallery (feet -40) is cut
                 back in front of the trunk mouth, so the mouth looks
                 straight down on the valve's foot. Ribs carry the gallery;
                 the wall above it is bare. Service ring at feet -34 with
                 the lamp-keeper's ring of lamps and the bridge to the
                 bonnet. The company stair spirals the south half on six
                 iron posts.
  Great Valve    riser, valve body, bonnet, yoke, spindle and a 7-wide blue
                 handwheel at -31: the one focal point.
  The square     five things: the valve with candles at its wet foot, the
                 standpipe falling as one column into the flush sump, the
                 long table, the red hanging from the north gallery, the
                 one tall lamp. The rest is empty floor.
  North Branch   4 m copper main along x 250 from the drum to the north
                 door; windows and a door into the Meter House.
  Meter House    x 231..244, z 336..351, two storeys: a counter, a stair,
                 the passage from its upper floor to the service ring.
  East Link      6 m pipe to the Pump Hall catwalk.
  Pump Hall      x 271..294, z 356..388, roof raised to -33: four casings on
                 piers with a home in each, the crane, one bench, a stair
                 down the north wall.
  The Lanes      two 3.5 m drains at floor level: a still gutter, a lamp
                 per household, bedding in every other one.

Doors: west, cells x 200, z 369..371, feet -40..-37; north, cells z 330,
x 249..251, feet -40..-37 (3 wide, 4 high). They are left open and never
shelled on the outside face; the run fails unless 3x4 of air carries four
blocks in from each.

Keeps clear of: everything outside x 200..300, z 330..410 (the box in
adventure/undertunnels/SITES.md). Blocks written span x 200..295,
y -56..-28, z 330..407. Inputs: adventure/undercity/site.json (survey.py),
checked for no built blocks in the box; adventure/undercity/deployed_v1.json,
the open cells of the first pass already in the world: any of them this
pass leaves neither open nor placed is backfilled, so nothing of the first
pass survives in a hidden pocket. Run with x 192..303, z 320..415
force-loaded (chunks 12..18 x 20..25, 42 chunks):
    /function cavern:undercity/build_0 .. build_N
Protected by the yawp region `undercity` (200 -57 330 295 -27 407).

Order inside the function: the shell and every placed solid (so no aquifer
water, lava or gravel meets the carve), the carve, still water, decoration
bottom up, hanging decoration top down. The run fails if: a door, a level
or a lane end cannot be walked to from the west door; a walkable cell on
the way to any of them has block light under 4; a lantern hangs at head
or eye height over a walkable cell; any water but the spout's could flow; the
spout's fall is not one clean column into still water; a hanging or
standing block has nothing to hold it; the trunk's or branch's clear way
is blocked; loose fill or liquid from the survey still touches the
interior.

    python3 adventure/undercity/generate.py
    uv run --with pillow --with numpy python3 adventure/undercity/generate.py --preview DIR
"""
import json, math, pathlib, sys
from collections import deque, Counter

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "server/datapacks/cavern/data/cavern/function/undercity"

SITE = json.loads((HERE / "site.json").read_text())
LOOSE = {(x, y, z): b for x, y, z, b in SITE["loose"]}
assert not [c for c in SITE["built"] if 200 <= c[0] <= 300 and 330 <= c[2] <= 410 and -60 <= c[1] <= -28]
V1 = json.loads((HERE / "deployed_v1.json").read_text())
V1_OPEN = {tuple(c) for c in V1["cells"]}
for bx0, by0, bz0, bx1, by1, bz1 in V1["boxes"]:
    for x in range(bx0, bx1 + 1):
        for y in range(by0, by1 + 1):
            for z in range(bz0, bz1 + 1):
                V1_OPEN.add((x, y, z))

# ---- palette
DARK = "polished_blackstone"
MID = "polished_tuff"
LIGHT = "smooth_stone"
METAL = "waxed_exposed_cut_copper"
ACCENT = "blue_concrete"
DARK_STAIRS = "polished_blackstone_stairs"
DARK_POST = "polished_blackstone_wall"
METAL_TOP = "waxed_exposed_cut_copper_slab[type=top]"
LANTERN, HUNG, CHAIN = "lantern[hanging=false]", "lantern[hanging=true]", "iron_chain[axis=y]"
BARS, CLOTH, PLANT = "iron_bars", "red_wool", "potted_brown_mushroom"


def candle(n):
    return f"candle[candles={n},lit=true]"


# ---- restraint, as numbers a review can turn
TRUNK_STALLS = ((1, -1), (3, 1), (4, -1))      # (bay, side): three stalls on the 35 m street
RING_LAMPS = 12                                # the lamp-keeper's ring
CHAIN_LAMPS = (205, 240, 340)                  # angles: lamps on chains over the open floor, north half
UNDER_GALLERY_LAMPS = (25, 55)                 # angles: on chains from the gallery, four above the low stair
UNDER_STAIR_LAMPS = (80, 120, 150)             # angles: hung under the company stair, over the floor
FOOT_CANDLES = 6
LANE_BEDDING_EVERY = 12                        # lane length between bedding rolls

X0, X1, Z0, Z1, Y_LO, Y_HI = 200, 300, 330, 410, -60, -28     # the survey box
WRITE = (200, 295, -56, -28, 330, 407)                       # where blocks may be written
FLOOR, MID_F, HIGH = -52, -40, -34          # feet at 0 m, +12 m, +18 m
WEST_DOOR, NORTH_DOOR = (200, -40, 370), (250, -40, 330)
WEST_DOOR_CELLS = [(200, y, z) for y in range(-40, -36) for z in range(369, 372)]
NORTH_DOOR_CELLS = [(x, y, 330) for y in range(-40, -36) for x in range(249, 252)]
CX, CZ, R = 250, 372, 15                  # the drum
WALL_TOP = -32
GAL_Y, RING_Y = -41, -35                  # gallery deck, service ring deck
TRUNK = dict(z=370, yc=-38, r=3.6, x0=201, deck=-41)
LINK = dict(z=372, yc=-38, r=3.6, x0=264, x1=270, deck=-41)
NB = dict(x=250, yc=-39, r=2.6, z0=331, deck=-41)
LANE_YC, LANE_R, LANE_DECK = -51, 2.6, -53
LANES = {"sw": [(238, 380), (238, 398), (208, 398)], "se": [(255, 384), (255, 404), (292, 404)]}
HALL = (271, 294, 356, 388)               # interior x0 x1 z0 z1, floor feet -52, air to -34
HALL_TOP = -34
METER = (231, 244, 336, 351)              # interior, floors feet -40 and -36, roof -32
CASINGS = [360, 368, 376, 384]            # casing centres at x 289
CASE_X = 289
FLANGES_T = [206, 212, 218, 224, 230]
FLANGES_L = [267]
FLANGES_N = [340, 346, 352]
TRUNK_GAP = {(x, z) for x in (237, 238) for z in range(369, 372)}   # gallery cut back before the trunk mouth

DIRS = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}
NB6 = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


def dist(x, z):
    return math.hypot(x - CX, z - CZ)


def ang(x, z):
    return math.degrees(math.atan2(z - CZ, x - CX)) % 360


def adiff(a, b):
    return (a - b + 180) % 360 - 180


def card(vx, vz):
    if abs(vx) >= abs(vz):
        return "east" if vx > 0 else "west"
    return "south" if vz > 0 else "north"


def inbox(c):
    return X0 <= c[0] <= X1 and Z0 <= c[2] <= Z1 and Y_LO <= c[1] <= Y_HI


def inwrite(c):
    return WRITE[0] <= c[0] <= WRITE[1] and WRITE[2] <= c[1] <= WRITE[3] and WRITE[4] <= c[2] <= WRITE[5]


OPEN = {}        # carved cell -> zone
B = {}           # cell -> block
KIND = {}        # cell -> solid | deco | hang
WATER = set()
AXIS = {}        # pipe cell -> (zone, along-axis coordinate)


def carve(c, zone):
    if c not in OPEN:
        OPEN[c] = zone


def put(c, b, kind="solid"):
    B[c] = b
    KIND[c] = kind
    WATER.discard(c)


def wet(c):
    WATER.add(c)
    B.pop(c, None)
    KIND.pop(c, None)


def deco(c, b):
    put(c, b, "deco")


def hang(c, b):
    put(c, b, "hang")


def free(c):
    return c in OPEN and c not in B and c not in WATER


# ====================================================================== carve
for x in range(CX - R, CX + R + 1):
    for z in range(CZ - R, CZ + R + 1):
        d = dist(x, z)
        if d >= R:
            continue
        top = WALL_TOP + int(3.6 * (1 - (d / R) ** 2))
        for y in range(FLOOR, top + 1):
            carve((x, y, z), "drum" if y <= WALL_TOP else "dome")


def pipe_x(zone, zc, yc, r, x0, x1, deck):
    for x in range(x0, x1 + 1):
        for z in range(zc - 4, zc + 5):
            for y in range(int(yc) - 4, int(yc) + 5):
                if (z - zc) ** 2 + (y - yc) ** 2 >= r * r or (x, y, z) in OPEN or y <= deck:
                    continue
                carve((x, y, z), zone)
                AXIS[(x, y, z)] = (zone, x)


def pipe_z(zone, xc, yc, r, z0, z1, deck):
    for z in range(z0, z1 + 1):
        for x in range(xc - 4, xc + 5):
            for y in range(int(yc) - 4, int(yc) + 5):
                if (x - xc) ** 2 + (y - yc) ** 2 >= r * r or (x, y, z) in OPEN or y <= deck:
                    continue
                carve((x, y, z), zone)
                AXIS[(x, y, z)] = (zone, z)


pipe_x("trunk", TRUNK["z"], TRUNK["yc"], TRUNK["r"], TRUNK["x0"], 240, TRUNK["deck"])
pipe_x("link", LINK["z"], LINK["yc"], LINK["r"], LINK["x0"], LINK["x1"], LINK["deck"])
pipe_z("nb", NB["x"], NB["yc"], NB["r"], NB["z0"], 360, NB["deck"])
for c in WEST_DOOR_CELLS + NORTH_DOOR_CELLS:
    carve(c, "door")

# the Lanes: drains at floor level, deck at -53 with a gutter down the middle
LANE_CELLS = {}          # (x, z) on the axis -> (lane, s, direction)
for lane, pts in LANES.items():
    s = 0
    for i, ((ax, az), (bx, bz)) in enumerate(zip(pts, pts[1:])):
        dx, dz = (bx > ax) - (bx < ax), (bz > az) - (bz < az)
        L = abs(bx - ax) + abs(bz - az)
        ext0 = 2 if i > 0 else 0
        ext1 = 2 if i < len(pts) - 2 else 0
        for t in range(-ext0, L + ext1 + 1):
            px, pz = ax + dx * t, az + dz * t
            if 0 <= t <= L and (px, pz) not in LANE_CELLS:
                LANE_CELLS[(px, pz)] = (lane, s + t, (dx, dz))
            for off in range(-3, 4):
                cx_, cz_ = (px, pz + off) if dx else (px + off, pz)
                for y in range(-54, -47):
                    if off * off + (y - LANE_YC) ** 2 < LANE_R ** 2 and y > LANE_DECK:
                        if (cx_, y, cz_) not in OPEN:
                            carve((cx_, y, cz_), "lane_" + lane)
                            AXIS[(cx_, y, cz_)] = ("lane_" + lane, s + t)
        s += L

# the Meter House, its door and windows onto the branch, the passage up to the ring
mx0, mx1, mz0, mz1 = METER
for x in range(mx0, mx1 + 1):
    for z in range(mz0, mz1 + 1):
        for y in range(-40, -32):
            carve((x, y, z), "meter")
for x in range(245, 248):
    for y in (-40, -39, -38):
        carve((x, y, 344), "meterdoor")
    for z in (339, 341, 347, 349):
        carve((x, -39, z), "window")
PASSAGE = [(245, 350, -36), (245, 351, -36), (245, 352, -36), (245, 353, -35), (245, 354, -35),
           (245, 355, -34), (245, 356, -34), (245, 357, -34), (245, 358, -34)]
for x, z, f in PASSAGE:
    for y in range(f, f + 4):
        carve((x, y, z), "passage")

# the Pump Hall, roof raised to -33
hx0, hx1, hz0, hz1 = HALL
for x in range(hx0, hx1 + 1):
    for z in range(hz0, hz1 + 1):
        for y in range(FLOOR, HALL_TOP + 1):
            carve((x, y, z), "hall")

assert all(inbox(c) for c in OPEN), [c for c in OPEN if not inbox(c)][:5]
assert all(X0 < c[0] < X1 and Z0 < c[2] < Z1 for c in OPEN if OPEN[c] != "door"), "carve must stay one in from the box faces"

# ====================================================================== the drum
PIPE_ZONES = {"trunk", "link", "nb", "lane_sw", "lane_se"}


def near_pipe(c, reach=1):
    x, y, z = c
    for dx in range(-reach, reach + 1):
        for dz in range(-reach, reach + 1):
            for dy in (-1, 0, 1):
                if OPEN.get((x + dx, y + dy, z + dz)) in PIPE_ZONES:
                    return True
    return False


DRUM_FLOOR = {(x, z) for (x, y, z), zone in OPEN.items() if zone == "drum" and y == FLOOR}

# sixteen ribs carry the gallery; above it the wall is bare
RIB_ANGLES = [k * 22.5 for k in range(16)]
for (x, y, z), zone in list(OPEN.items()):
    if zone != "drum" or not FLOOR <= y < GAL_Y or dist(x, z) < 14:
        continue
    a, d = ang(x, z), dist(x, z)
    if min(abs(adiff(a, ra)) for ra in RIB_ANGLES) * math.pi / 180 * d < 0.62 and not near_pipe((x, y, z), 2):
        put((x, y, z), MID)
# ring beam at the wall top: the dome springs from it
for (x, y, z), zone in list(OPEN.items()):
    if zone == "drum" and y == WALL_TOP and dist(x, z) >= 14:
        put((x, y, z), DARK)

GALLERY, RING = set(), set()
for (x, y, z), zone in list(OPEN.items()):
    if zone != "drum" or not 12 <= dist(x, z) < 15:
        continue
    if y == GAL_Y and (x, z) not in TRUNK_GAP:
        GALLERY.add((x, z))
        put((x, y, z), DARK)
    if y == RING_Y:
        RING.add((x, z))
        put((x, y, z), DARK)
for x in range(253, 263):                      # the bridge from the ring to the bonnet
    put((x, RING_Y, 372), DARK)
hang((257, RING_Y - 1, 372), HUNG)             # the lamp-keeper's own lamp, under the bridge

# the company stair: the south half, gallery to floor, on posts
COMPANY_TOP = 170
COMPANY = {}
for (x, z) in DRUM_FLOOR:
    if 10 <= dist(x, z) < 12 and 10 <= ang(x, z) <= COMPANY_TOP:
        t = (COMPANY_TOP - ang(x, z)) / (COMPANY_TOP - 10)
        COMPANY[(x, z)] = MID_F - round(12 * t)
for (x, z), f in COMPANY.items():
    if f <= FLOOR:
        continue
    a = ang(x, z)
    tx, tz = -math.sin(math.radians(a)), math.cos(math.radians(a))
    higher = [(dx, dz) for dx, dz in DIRS.values() if COMPANY.get((x + dx, z + dz), -99) == f + 1]
    if higher:
        best = max(higher, key=lambda v: v[0] * tx + v[1] * tz)
        put((x, f - 1, z), f"{DARK_STAIRS}[facing={card(*best)},half=bottom]")
    else:
        put((x, f - 1, z), DARK)
POSTS = []
for a in (35, 60, 85, 110, 135, 158):
    cand = [(x, z) for (x, z) in COMPANY if 10 <= dist(x, z) < 10.9 and COMPANY[(x, z)] > FLOOR + 2]
    x, z = min(cand, key=lambda c: abs(adiff(ang(*c), a)))
    for y in range(FLOOR, COMPANY[(x, z)] - 1):
        put((x, y, z), DARK)
    POSTS.append((x, z))


def rails(deck, deck_y, drop_zone, skip=()):
    """Bars on every deck cell that stands at a drop."""
    for (x, z) in sorted(deck):
        c = (x, deck_y + 1, z)
        if (x, z) in skip or c in B or c not in OPEN:
            continue
        if any(OPEN.get((x + dx, deck_y, z + dz)) == drop_zone and (x + dx, deck_y, z + dz) not in B
               for dx, dz in DIRS.values()):
            deco(c, BARS)


rails(GALLERY, GAL_Y, "drum")
rails(RING, RING_Y, "drum")

# ====================================================================== the Great Valve
for x in range(CX - 5, CX + 6):
    for z in range(CZ - 5, CZ + 6):
        rho = math.hypot(x - CX, z - CZ)
        for y in range(-56, -34):
            solid = ((y <= -46 and rho < 2.3)                                   # the riser from the bore
                     or (y in (-45, -37) and rho < 3.3)                         # flanges
                     or (-44 <= y <= -38 and rho < 2.9 + 1.5 * math.sin(math.pi * (y + 44.5) / 7))   # valve body
                     or (y == -36 and rho < 2.6) or (y == -35 and rho < 2.9))  # bonnet
            if solid and ((x, y, z) in OPEN or y < FLOOR):
                put((x, y, z), DARK)
for y in range(-34, -31):                       # the yoke
    put((CX, y, CZ - 2), DARK)
    put((CX, y, CZ + 2), DARK)
for z in range(CZ - 2, CZ + 3):
    put((CX, -32, z), DARK)
for y in range(-34, -29):                       # the spindle
    put((CX, y, CZ), DARK)
WHEEL_Y = -31
for x in range(CX - 4, CX + 5):                  # the handwheel, the company's blue, 7 across
    for z in range(CZ - 4, CZ + 5):
        rho = math.hypot(x - CX, z - CZ)
        if 2.6 <= rho < 3.6:
            put((x, WHEEL_Y, z), ACCENT)
        elif 0 < rho < 2.6 and (x == CX or z == CZ):
            put((x, WHEEL_Y, z), DARK)            # spokes

# ====================================================================== the square
# the sump: a flush round basin west of the valve, the standpipe in it
SUMP_C = (241, 372)
for x in range(236, 247):
    for z in range(366, 379):
        rs = math.hypot(x - SUMP_C[0], z - SUMP_C[1])
        if rs < 2.3:
            for y in range(-55, -52):
                wet((x, y, z))
            put((x, -56, z), LIGHT)
        elif rs < 3.3:
            put((x, -53, z), DARK)                # the rim, flush with the floor
for y in range(-55, -47):
    put((SUMP_C[0], y, SUMP_C[1]), DARK)
# the tap: a source held on four sides by the nozzle, open only below, falling as one column
SPOUT = (SUMP_C[0] - 2, -49, SUMP_C[1])
for c in [(SPOUT[0] + 1, -48, SPOUT[2]), (SPOUT[0], -48, SPOUT[2]),
          (SPOUT[0] - 1, -49, SPOUT[2]), (SPOUT[0] + 1, -49, SPOUT[2]),
          (SPOUT[0], -49, SPOUT[2] - 1), (SPOUT[0], -49, SPOUT[2] + 1)]:
    put(c, DARK)
wet(SPOUT)
FALL = [(SPOUT[0], y, SPOUT[2]) for y in range(-50, -53, -1)]
# the riser foot: a dark band, then the wet ring that doubles the lamps
WET = set()
for (x, z) in sorted(DRUM_FLOOR):
    rho = math.hypot(x - CX, z - CZ)
    if 2.3 <= rho < 3.2:
        put((x, -53, z), DARK)
        put((x, -54, z), DARK)
    elif 3.2 <= rho < 4.9 and (x, -53, z) not in B:
        wet((x, -53, z))
        WET.add((x, z))
        put((x, -54, z), DARK)
BAND = [(x, z) for (x, z) in DRUM_FLOOR if 2.3 <= math.hypot(x - CX, z - CZ) < 3.2 and (x, FLOOR, z) not in B]
for k in range(FOOT_CANDLES):
    a = 30 + k * 360 / FOOT_CANDLES
    x, z = min(BAND, key=lambda c: abs(adiff(ang(*c), a)))
    deco((x, FLOOR, z), candle(4))
# the long table north of the valve
for x in range(246, 254):
    put((x, FLOOR, 363), METAL_TOP)
deco((247, FLOOR + 1, 363), candle(2))
deco((252, FLOOR + 1, 363), candle(2))
deco((249, FLOOR + 1, 363), PLANT)
# the one tall lamp by the table, the scale key
put((255, FLOOR, 363), DARK_POST)
put((255, FLOOR + 1, 363), DARK_POST)
deco((255, FLOOR + 2, 363), LANTERN)
# the hanging from the north gallery: one cloth, 8 deep
for (x, z) in GALLERY:
    if 285 <= ang(x, z) <= 315 and 12 <= dist(x, z) < 13:
        for y in range(-49, GAL_Y):
            put((x, y, z), CLOTH)
# lamps: on chains over the open floor, under the gallery over the low stair, the ring of lamps
INNER = sorted((x, z) for (x, z) in GALLERY if 12 <= dist(x, z) < 13)
for a in CHAIN_LAMPS:
    x, z = min(INNER, key=lambda c: abs(adiff(ang(*c), a)))
    for y in range(-47, GAL_Y):
        hang((x, y, z), CHAIN)
    hang((x, -48, z), HUNG)
for a in UNDER_GALLERY_LAMPS:
    x, z = min(INNER, key=lambda c: abs(adiff(ang(*c), a)))
    ly = min(GAL_Y - 1, max(f for (sx, sz), f in COMPANY.items() if abs(sx - x) + abs(sz - z) <= 2) + 4)
    for y in range(ly + 1, GAL_Y):
        hang((x, y, z), CHAIN)
    hang((x, ly, z), HUNG)
for a in UNDER_STAIR_LAMPS:
    x, z = min((c for c in COMPANY if 11 <= dist(*c) < 12 and c not in POSTS), key=lambda c: abs(adiff(ang(*c), a)))
    under = COMPANY[(x, z)] - 2
    assert under >= -49, (a, under)
    for y in range(-48, under + 1):
        hang((x, y, z), CHAIN)
    hang((x, -49, z), HUNG)
RING_INNER = sorted((x, z) for (x, z) in RING if 12 <= dist(x, z) < 13)
for k in range(RING_LAMPS):
    a = 22.5 + k * 360 / RING_LAMPS
    x, z = min(RING_INNER, key=lambda c: abs(adiff(ang(*c), a)))
    hang((x, RING_Y - 1, z), HUNG)

# ====================================================================== the Trunk Main
bays = [(a + 1, b - 1) for a, b in zip([200] + FLANGES_T, FLANGES_T + [236])]
for bi, side in TRUNK_STALLS:
    bx0, bx1 = bays[bi]
    z_st, z_wall = TRUNK["z"] + 2 * side, TRUNK["z"] + 3 * side
    for x in range(bx0 + 1, bx1):
        put((x, MID_F, z_st), DARK)                   # the counter: a salvaged valve body
    deco((bx0 + 1, MID_F + 1, z_st), LANTERN)
    deco((bx1 - 1, MID_F + 1, z_st), PLANT)
    for x in range(bx0, bx1 + 1):
        put((x, MID_F + 3, z_st), CLOTH)              # the awning, above head height
        put((x, MID_F + 3, z_wall), CLOTH)
for bx0, bx1 in bays:                                 # a lamp in the crown of every bay
    x = (bx0 + bx1) // 2
    hang((x, -35, TRUNK["z"]), CHAIN)
    hang((x, -36, TRUNK["z"]), HUNG)

# ====================================================================== the East Link and the Pump Hall
hang((268, -35, LINK["z"]), CHAIN)
hang((268, -36, LINK["z"]), HUNG)

CAT = set()                                   # catwalk at +12: east from the link, then north-south
for x in range(hx0, 285):
    for z in range(370, 375):
        CAT.add((x, z))
for x in range(281, 285):
    for z in range(hz0, hz1):
        CAT.add((x, z))
CAT_EXT = {(285, zc) for zc in CASINGS}
for (x, z) in CAT | CAT_EXT:
    put((x, GAL_Y, z), DARK)
# the stair down from the catwalk along the north wall, a solid concrete mass under it
HALL_STAIR = {}
for i, x in enumerate(range(280, hx0 - 1, -1)):
    for z in (hz0, hz0 + 1):
        HALL_STAIR[(x, z)] = -41 - i
for j, z in enumerate((hz0 + 2, hz0 + 3)):
    for x in (hx0, hx0 + 1):
        HALL_STAIR[(x, z)] = -51 - j
for (x, z), f in HALL_STAIR.items():
    if f > FLOOR:
        fac = "east" if z <= hz0 + 1 else "north"
        put((x, f - 1, z), f"{DARK_STAIRS}[facing={fac},half=bottom]")
        for y in range(FLOOR, f - 1):
            put((x, y, z), MID)
STAIR_TOP_NEIGH = {(x + dx, z + dz) for (x, z), f in HALL_STAIR.items() if f == -41 for dx, dz in DIRS.values()}
# crane rails on corbels along the long walls, the bridge on them, a lamp on the hook
for z in range(hz0, hz1 + 1):
    put((hx1, -36, z), DARK)
    if not 367 <= z <= 377:                     # clear of the link's mouth
        put((hx0, -36, z), DARK)
for x in range(hx0, hx1 + 1):
    for z in (364, 365):
        put((x, -35, z), DARK)
for y in range(-45, -35):
    hang((276, y, 364), CHAIN)
hang((276, -46, 364), HUNG)

# the four pump casings on their piers
CASE_CELLS = {}


def volute_r(x, z, zc):
    th = (math.degrees(math.atan2(z - zc, x - CASE_X)) + 90) % 360
    return 2.7 + 0.8 * th / 360


for ci, zc in enumerate(CASINGS):
    for x in range(CASE_X - 4, CASE_X + 5):
        for z in range(zc - 4, zc + 5):
            rho = math.hypot(x - CASE_X, z - zc)
            rv = volute_r(x, z, zc)
            if rho >= rv:
                continue
            for y in range(-42, -37):
                if rho < rv - 1.05 and -41 <= y <= -39:
                    continue
                put((x, y, z), DARK)
                CASE_CELLS[(x, y, z)] = ci
            if rho < 1.6:
                put((x, -37, z), METAL)               # the old motor housing
    door_x = min(x for x in range(CASE_X - 4, CASE_X) if (x, -41, zc) in CASE_CELLS)
    openings = [(door_x, y, zc) for y in (-41, -40, -39)]
    openings += [c for c in ((CASE_X + 3, -40, zc), (CASE_X + 1, -40, zc - 3), (CASE_X + 1, -40, zc + 3)) if c in CASE_CELLS]
    for c in openings:                                # the cut door and the portholes, left open
        B.pop(c, None); KIND.pop(c, None)
        OPEN[c] = "casing"
    for x in range(CASE_X - 3, CASE_X + 4):
        for z in range(zc - 3, zc + 4):
            for y in (-41, -40, -39):
                if (x, y, z) not in CASE_CELLS and math.hypot(x - CASE_X, z - zc) < volute_r(x, z, zc):
                    OPEN[(x, y, z)] = "casing"
                    B.pop((x, y, z), None); KIND.pop((x, y, z), None)
    for (px, pz) in ((CASE_X - 2, zc - 2), (CASE_X + 2, zc - 2), (CASE_X - 2, zc + 2), (CASE_X + 2, zc + 2)):
        for y in range(FLOOR, -42):
            put((px, y, pz), MID)
    for x in range(CASE_X - 1, CASE_X + 2):           # the suction pipe down to the bore
        for z in range(zc - 1, zc + 2):
            if abs(x - CASE_X) + abs(z - zc) <= 1:
                for y in range(-55, -42):
                    put((x, y, z), DARK)
    # the home inside: a lamp on the floor, bedding
    deco((CASE_X - 1, -41, zc - 1), LANTERN)
    put((CASE_X + 1, -41, zc + 1), CLOTH)
    # a lamp under the casing, over the workshop floor
    for y in range(-46, -42):
        hang((CASE_X + 1, y, zc + 1), CHAIN)
    hang((CASE_X + 1, -47, zc + 1), HUNG)
rails(CAT | CAT_EXT, GAL_Y, "hall", skip=STAIR_TOP_NEIGH | CAT_EXT)
for (x, z) in ((276, 370), (284, 364), (284, 380)):   # lamps standing in the catwalk's rail line
    assert B.get((x, MID_F, z)) == BARS
    deco((x, MID_F, z), LANTERN)
# the stair down the north wall: one lamp on a chain from the crane rail's corbel, one from the bridge
for y in range(-46, -36):
    hang((hx0, y, 360), CHAIN)
hang((hx0, -47, 360), HUNG)
for y in range(-41, -35):
    hang((279, y, 364), CHAIN)
hang((279, -42, 364), HUNG)
# one bench of plate, a lamp on it
for z in range(380, 385):
    put((272, FLOOR, z), METAL_TOP)
deco((272, FLOOR + 1, 382), LANTERN)
for (x, z) in ((276, 372), (281, 358), (283, 366), (283, 376)):   # lamps on chains under the catwalk, four above the floor
    for y in range(-47, GAL_Y):
        hang((x, y, z), CHAIN)
    hang((x, -48, z), HUNG)

# ====================================================================== the North Branch and the Meter House
for z in (335, 341, 347, 353):
    hang((NB["x"], -37, z), HUNG)
MID2 = -37                 # the Meter House's middle floor
WELL = {(x, z) for x in (mx0, mx0 + 1) for z in range(347, 351)}
for x in range(mx0, mx1 + 1):
    for z in range(mz0, mz1 + 1):
        if (x, z) not in WELL:
            put((x, MID2, z), LIGHT)
for i, z in enumerate(range(350, 345, -1)):      # stair to the upper floor along the west wall
    f = -40 + i
    for x in (mx0, mx0 + 1):
        if f > -40:
            put((x, f - 1, z), f"{DARK_STAIRS}[facing=north,half=bottom]")
        for y in range(-40, f - 1):
            put((x, y, z), MID)
for z in range(mz0, mz1 + 1):                    # the counter, a gap at its north end
    if z != mz0 + 1:
        put((238, -40, z), METAL)
deco((238, -39, 341), LANTERN)
deco((238, -39, 347), LANTERN)
for (x, z) in ((236, 340), (240, 348)):           # upper floor lamps, at the ceiling
    hang((x, -33, z), HUNG)
for k, (x, z, f) in enumerate(PASSAGE):
    nxt = [p for p in PASSAGE if p[1] == z + 1]
    if nxt and nxt[0][2] == f + 1:
        put((x, f - 1, z), f"{DARK_STAIRS}[facing=south,half=bottom]")
    else:
        put((x, f - 1, z), DARK)
    if k in (2, 7):
        hang((x, f + 3, z), HUNG)

# ====================================================================== the Lanes
LANE_FS = set()
LANE_LAMPS = 0
for lane, pts in LANES.items():
    axis_cells = sorted(((s, (x, z), dv) for (x, z), (ln, s, dv) in LANE_CELLS.items() if ln == lane))
    for s, (x, z), (dx, dz) in axis_cells:
        if (x, z) in DRUM_FLOOR or dist(x, z) < 15.5:
            continue
        side = (-dz, dx)
        for o in (-1, 0, 1):
            c = (x + side[0] * o, LANE_DECK, z + side[1] * o)
            if OPEN.get((c[0], -52, c[2]), "").startswith("lane"):
                if o == 0:
                    wet(c)                                  # the gutter, still
                else:
                    put(c, LIGHT)
        if s % 6 == 5:
            LANE_FS.add((lane, s))                          # a flange: one household's boundary
        if s % 6 == 2 and free((x, -49, z)):
            hang((x, -49, z), HUNG)
            LANE_LAMPS += 1
        if s % LANE_BEDDING_EVERY == 3:
            c = (x + side[0] * 2, -52, z + side[1] * 2)
            if free(c) and OPEN[c].startswith("lane"):
                put(c, CLOTH)

# ====================================================================== shell
def solid_at(c):
    return c in B and KIND.get(c) == "solid"


def is_open(c):
    if c in WATER:
        return True
    if c in OPEN:
        return not solid_at(c)
    return c in B and KIND.get(c) in ("deco", "hang")


OPEN_FINAL = {c for c in list(OPEN) + list(WATER) + [c for c in B if KIND[c] != "solid"] if is_open(c)}
SHELL = {}
for (x, y, z) in sorted(OPEN_FINAL):
    for dx, dy, dz in NB6:
        c = (x + dx, y + dy, z + dz)
        if c in OPEN_FINAL or c in B or c in SHELL or not inbox(c):
            continue
        SHELL[c] = OPEN.get((x, y, z)) or "drum"
assert all(inbox(c) for c in SHELL)


def flange(c, zone):
    x, y, z = c
    if zone == "trunk":
        return x in FLANGES_T
    if zone == "link":
        return x in FLANGES_L
    if zone == "nb":
        return z in FLANGES_N
    if zone.startswith("lane"):
        s = [AXIS[n][1] for n in ((x + a, y + b, z + e) for a, b, e in NB6) if n in AXIS and AXIS[n][0] == zone]
        return bool(s) and (zone[5:], s[0]) in LANE_FS
    return False


def paint(c, zone):
    """One block per part: floors light, walls mid or copper, ceilings and iron dark."""
    x, y, z = c
    floor = (x, y + 1, z) in OPEN_FINAL
    ceiling = not floor and (x, y - 1, z) in OPEN_FINAL
    if x == X0 or z == Z0:
        return LIGHT if floor else DARK                     # the end plates round the doors
    if floor:
        return LIGHT
    if zone in PIPE_ZONES:
        return DARK if flange(c, zone) else METAL
    if zone in ("dome", "casing") or ceiling:
        return DARK
    if zone == "drum":
        return DARK if y >= WALL_TOP else (LIGHT if y < FLOOR else MID)
    return MID


for c, zone in SHELL.items():
    put(c, paint(c, zone))

# the first pass's open cells that this pass leaves neither open nor placed: backfilled, out of sight
BACKFILL = [c for c in V1_OPEN if c not in OPEN_FINAL and c not in B]
assert all(not any((c[0] + dx, c[1] + dy, c[2] + dz) in OPEN_FINAL for dx, dy, dz in NB6) for c in BACKFILL)
for c in BACKFILL:
    put(c, MID)

# loose fill or liquid left touching the interior is an error: the shell must have taken it
for c, b in LOOSE.items():
    if c in B or c in OPEN_FINAL:
        continue
    assert not any((c[0] + dx, c[1] + dy, c[2] + dz) in OPEN_FINAL for dx, dy, dz in NB6), (c, b)

# ====================================================================== checks
THIN = ("slab", "stairs", "wall", "bars", "chain", "lantern", "candle", "pot")


def transparent(c):
    if c in WATER:
        return True
    b = B.get(c)
    if b is None:
        return c in OPEN_FINAL
    return any(k in b for k in THIN) and "slab[type=double]" not in b


def passable(c):
    if c in WATER:
        return True
    b = B.get(c)
    if b is None:
        return c in OPEN_FINAL
    return b.startswith("candle")


def support(c):
    if c in WATER:
        return True
    b = B.get(c)
    if b is None:
        return c not in OPEN_FINAL
    return not passable(c) and not b.startswith(("iron_bars", "iron_chain", "lantern"))


def walkable(c):
    x, y, z = c
    return passable(c) and passable((x, y + 1, z)) and support((x, y - 1, z))


def bfs(start):
    seen = {start: None}
    q = deque([start])
    while q:
        c = q.popleft()
        x, y, z = c
        for dx, dz in DIRS.values():
            for dy in (0, 1, -1):
                t = (x + dx, y + dy, z + dz)
                if not walkable(t) or t in seen or not inbox(t):
                    continue
                if dy == 1 and not passable((x, y + 2, z)):
                    continue
                if dy == -1 and not passable((x + dx, y + 1, z + dz)):
                    continue
                seen[t] = c
                q.append(t)
    return seen


REACH = bfs(WEST_DOOR)


def path_to(goal):
    if goal not in REACH:
        return None
    p = [goal]
    while REACH[p[-1]] is not None:
        p.append(REACH[p[-1]])
    return p[::-1]


GOALS = {
    "north door": NORTH_DOOR,
    "square floor": (244, FLOOR, 366),
    "valve foot": (245, FLOOR, 370),
    "gallery": (248, MID_F, 385),
    "service ring": (250, HIGH, 386),
    "bonnet top": (251, HIGH, 372),
    "meter house ground": (241, -40, 344),
    "meter house upper": (240, -36, 344),
    "pump hall catwalk": (282, MID_F, 380),
    "pump hall floor": (285, FLOOR, 376),
    "casing home": (CASE_X - 1, -41, 376),
}
for lane in LANES:
    cells = [k for k, v in LANE_CELLS.items() if v[0] == lane]
    for k in sorted(cells, key=lambda k: -LANE_CELLS[k][1]):
        side = LANE_CELLS[k][2]
        ok = [c for c in [(k[0] + (-side[1]) * o, FLOOR, k[1] + side[0] * o) for o in (-1, 0, 1)] if c in REACH]
        if ok:
            GOALS[f"{lane} lane end"] = ok[0]
            break
    else:
        GOALS[f"{lane} lane end"] = None
    far = max(cells, key=lambda k: LANE_CELLS[k][1])
    assert GOALS[f"{lane} lane end"] and math.dist(GOALS[f"{lane} lane end"][::2], far) <= 3, (lane, GOALS[f"{lane} lane end"], far)
for name, steps in (("company stair", COMPANY), ("hall stair", HALL_STAIR)):
    lost = [(x, f, z) for (x, z), f in steps.items() if f > FLOOR and (x, f, z) not in REACH]
    assert not lost, (name, lost[:5])
BFS_RESULT = {k: (v in REACH, len(path_to(v)) if v in REACH else None) for k, v in GOALS.items()}
missing = [k for k, (ok, _) in BFS_RESULT.items() if not ok]
assert not missing, f"not reachable from the west door: {missing} " + str({k: GOALS[k] for k in missing})

# the doors: 3 wide by 4 high of plain air, carried four blocks in
for k in range(4):
    for y in range(-40, -36):
        for w in (-1, 0, 1):
            for c in ((200 + k, y, 370 + w), (250 + w, y, 330 + k)):
                assert c in OPEN_FINAL and c not in B and c not in WATER, ("door clearance", c, B.get(c))
assert WEST_DOOR in REACH and NORTH_DOOR in REACH
for x in range(TRUNK["x0"], 236):
    for dz in (-1, 0, 1):
        for y in (-40, -39):
            assert passable((x, y, TRUNK["z"] + dz)), ("trunk clear way blocked", (x, y, TRUNK["z"] + dz), B.get((x, y, TRUNK["z"] + dz)))
for z in range(NB["z0"], 357):
    for dx in (-1, 0, 1):
        for y in (-40, -39):
            assert passable((NB["x"] + dx, y, z)), ("branch way blocked", (NB["x"] + dx, y, z))

# no lantern at head or eye height over a walkable cell
low = [(c, b) for c, b in B.items() if b.startswith("lantern") and ((c[0], c[1] - 1, c[2]) in REACH or (c[0], c[1] - 2, c[2]) in REACH)]
assert not low, low

# light: block light flood from every fixture
def emission(b):
    if b.startswith("candle"):
        return 3 * int(b.split("candles=")[1][0])
    return 15 if b.startswith("lantern") else 0


LIGHT = {}
q = deque()
for c, b in B.items():
    e = emission(b)
    if e:
        LIGHT[c] = e
        q.append(c)
while q:
    c = q.popleft()
    lv = LIGHT[c] - 1
    if lv <= 0:
        continue
    for dx, dy, dz in NB6:
        t = (c[0] + dx, c[1] + dy, c[2] + dz)
        if LIGHT.get(t, 0) >= lv or not transparent(t):
            continue
        LIGHT[t] = lv
        q.append(t)
ROUTE = []
for goal in ("square floor", "north door"):
    ROUTE += path_to(GOALS[goal])
route_light = [LIGHT.get(c, 0) for c in ROUTE]
dark_walk = [c for c in REACH if LIGHT.get(c, 0) == 0]
dark_route = [c for goal in GOALS.values() for c in path_to(goal) if LIGHT.get(c, 0) < 4]
assert not dark_route, ("route cells under light 4", dark_route[:5])

# still water: every placed water cell is held on its sides and below, but the spout
SIDES = [(1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)]


def held(t):
    return t in WATER or (t in B and KIND[t] == "solid" and not transparent(t)) or (t not in OPEN_FINAL and t not in OPEN)


for (x, y, z) in WATER:
    for dx, dy, dz in SIDES + ([] if (x, y, z) == SPOUT else [(0, -1, 0)]):
        t = (x + dx, y + dy, z + dz)
        assert held(t), ("water would flow", (x, y, z), t, B.get(t))
assert (SPOUT[0], SPOUT[1] - 1, SPOUT[2]) == FALL[0]
assert all(c in OPEN_FINAL and c not in B and c not in WATER for c in FALL), "the spout's fall must be open air"
assert (FALL[-1][0], FALL[-1][1] - 1, FALL[-1][2]) in WATER, "the fall must land in still water"

# every attached block has what it hangs from or stands on
def holder(c):
    b = B.get(c)
    if b is None:
        return c not in OPEN_FINAL
    return not transparent(c) or any(k in b for k in ("slab", "stairs", "chain", "wall", "lantern"))


unheld = []
for c, b in B.items():
    x, y, z = c
    need = None
    if b.startswith("lantern[hanging=true"):
        need = (x, y + 1, z)
    elif b.startswith(("lantern[hanging=false", "candle", "potted_")):
        need = (x, y - 1, z)
    if need and not holder(need):
        unheld.append((c, b, need, B.get(need)))
assert not unheld, unheld[:10]

# bars connect to bars and to full faces beside them
for c, b in list(B.items()):
    if b != BARS:
        continue
    x, y, z = c
    st = []
    for name, (dx, dz) in sorted(DIRS.items()):
        n = (x + dx, y, z + dz)
        nb = B.get(n, "")
        st.append(f"{name}={'true' if nb == BARS or nb.startswith(BARS + '[') or (KIND.get(n) == 'solid' and not transparent(n)) else 'false'}")
    B[c] = f"{BARS}[{','.join(st)}]"

# ====================================================================== emit
def cuboids(cells):
    """Greedy merge of same-block cells into boxes (x, then z, then y)."""
    by = {}
    for c, b in cells.items():
        by.setdefault(b, set()).add(c)
    out = []
    for b, S in sorted(by.items()):
        S = set(S)
        for c in sorted(S, key=lambda c: (c[1], c[2], c[0])):
            if c not in S:
                continue
            x, y, z = c
            x1 = x
            while (x1 + 1, y, z) in S:
                x1 += 1
            z1 = z
            while all((xx, y, z1 + 1) in S for xx in range(x, x1 + 1)):
                z1 += 1
            y1 = y
            while (x1 - x + 1) * (z1 - z + 1) * (y1 - y + 2) <= 32768 and all(
                    (xx, y1 + 1, zz) in S for xx in range(x, x1 + 1) for zz in range(z, z1 + 1)):
                y1 += 1
            for xx in range(x, x1 + 1):
                for zz in range(z, z1 + 1):
                    for yy in range(y, y1 + 1):
                        S.discard((xx, yy, zz))
            out.append(((x, y, z), (x1, y1, z1), b))
    return out


def cmd(box):
    (x, y, z), (x1, y1, z1), b = box
    if (x, y, z) == (x1, y1, z1):
        return f"setblock {x} {y} {z} minecraft:{b}"
    return f"fill {x} {y} {z} {x1} {y1} {z1} minecraft:{b}"


solids = {c: b for c, b in B.items() if KIND[c] == "solid"}
air = {c: "air" for c in OPEN_FINAL if c not in B and c not in WATER}
assert all(inwrite(c) for c in list(B) + list(air) + list(WATER)), "a write leaves x 200..295, y -56..-28, z 330..407"
shell_cmds = [cmd(b) for b in cuboids(solids)]
air_cmds = [cmd(b) for b in cuboids(air)]
water_cmds = [cmd(b) for b in cuboids({c: "water" for c in WATER})]
decos = sorted(((c, b) for c, b in B.items() if KIND[c] == "deco"), key=lambda cb: (cb[0][1], cb[0]))
hangs = sorted(((c, b) for c, b in B.items() if KIND[c] == "hang"), key=lambda cb: (-cb[0][1], cb[0]))
deco_cmds = [f"setblock {c[0]} {c[1]} {c[2]} minecraft:{b}" for c, b in decos]
hang_cmds = [f"setblock {c[0]} {c[1]} {c[2]} minecraft:{b}" for c, b in hangs]
lines = (["# the Undercity (adventure/undercity/generate.py): shell and placed solids"] + shell_cmds
         + ["# the carve"] + air_cmds + ["# still water, and the spout"] + water_cmds
         + ["# decoration, bottom up"] + deco_cmds + ["# hanging decoration, top down"] + hang_cmds)
CHUNK = 30000
OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob("*.mcfunction"):
    f.unlink()
files = [lines[i:i + CHUNK] for i in range(0, len(lines), CHUNK)]
for i, part in enumerate(files):
    (OUT / f"build_{i}.mcfunction").write_text("\n".join(part) + "\n")
chunks = sorted({(c[0] >> 4, c[2] >> 4) for c in list(solids) + list(air)})
ncmd = len(shell_cmds) + len(air_cmds) + len(water_cmds) + len(deco_cmds) + len(hang_cmds)


ids = Counter(b.split("[")[0] for c, b in B.items() if c not in BACKFILL)
print(f"{ncmd} commands in {len(files)} files: solids {len(shell_cmds)}, carve {len(air_cmds)}, "
      f"water {len(water_cmds)}, deco {len(deco_cmds)}, hanging {len(hang_cmds)}")
print(f"cells: solid {len(solids)} (backfill {len(BACKFILL)}), air {len(air)}, water {len(WATER)} "
      f"(+{len(FALL)} falling from the spout), deco {len(decos) + len(hangs)}, shell {len(SHELL)}")
print(f"chunks {len(chunks)}: x {min(c[0] for c in chunks)}..{max(c[0] for c in chunks)}, z {min(c[1] for c in chunks)}..{max(c[1] for c in chunks)}")
print("BFS from the west door:", ", ".join(f"{k} {'ok' if ok else 'NO'} ({n})" for k, (ok, n) in BFS_RESULT.items()))
print(f"reachable cells {len(REACH)}; unlit reachable {len(dark_walk)}; route cells {len(ROUTE)}, "
      f"route light min {min(route_light)} mean {sum(route_light) / len(route_light):.1f}, route cells under 4: {len(dark_route)}")
print(f"block ids {len(ids)} (backfill {MID} x{len(BACKFILL)} not counted):")
for b, n in sorted(ids.items(), key=lambda kv: -kv[1]):
    print(f"  {n:6d}  {b}")

if "--preview" in sys.argv:
    import importlib.util
    spec = importlib.util.spec_from_file_location("preview", HERE / "preview.py")
    pv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pv)
    pv.render(sys.argv[sys.argv.index("--preview") + 1], B, KIND, OPEN_FINAL, WATER, LIGHT, ROUTE, dark_walk,
              prefix="undercity2_")
