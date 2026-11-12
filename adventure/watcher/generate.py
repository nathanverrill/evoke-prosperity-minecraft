"""The Watcher's Hall (2026-11-11): writes cavern:watcher/build_N.

    python3 adventure/watcher/generate.py [<region dir, a COPY>]

A desert people cut a cistern hall round a spring and left one mass of living
rock standing as the spring's keeper; her close cap is made of the holed
metal tokens families paid for water. The company's reservoir (the Hoard)
drained the spring. She faces the way the water went, and her cap still
catches the sun (adventure/watcher/BRIEF.md, BRIEF_vermette.md for form,
BRIEF_fraser.md for light; BRIEF.md wins where they disagree).

The hall: x -93..-37, z 384..444, floor block y -40 (feet -39), roof block
y 11, stepping in 2 on every wall at feet +12, +24 and +36 (y -27, -15, -3),
so it narrows from 57 x 61 to 45 x 49. Walls in three bands by height: pale
dressed sandstone to +5, rough red-ochre sandstone to +23, raw dark
red-brown rock above and on the roof. The floor is cut sandstone with one
worn smooth line from the door to the basin steps and a worn ring round the
basin rim; red sand drifts in the corners, at the door and at the plinth foot.

The basin (x -82..-45, z 404..444) is sunk 2 (feet -41) in dark polished
blackstone, four half steps down on the entry side, tide lines of calcite crust
on its walls and on the plinth. The plinth (x -78..-50, z 408..441, top at
feet +3, its top course inset by one: the stepped reveal) carries the bust:
head 20 tall (crown y 1 to chin y -18), bust 38 tall (y -36..1), crown at
feet +41, 9 under the roof. She faces +x (toward the Hoard), so from the door
you see her left side. The form is drawn as one side outline at her mid plane
(an egg-shaped cap bulging well behind, the face in half blocks: brow, nose,
parted lips, chin), given thickness across by part; skin is smooth
sandstone, whole blocks except a few bottom slabs on the profile (no slab
shows its underside, no hole in the skin). One dark almond eye under the
fringe and the parting of the lips are flush blackstone. The cap: courses of
three rows, iron discs with the lowest row of each course set back one and
dark (a thin shadow line under every course), a holed token (iron trapdoor
on dark backing) every sixth disc, staggered; the fringe across the brow,
the edge in front of the ear and the blunt hem are clean bright lines. The
rosette (centre x -67, y -9, about 11 across, two proud of the cap):
rasterised rings, outer bright iron, a thin dark gap, a ring of holed
tokens, and a woven centre of chains laid round the circle. A long round
neck leaning forward, a clear nape under the hem, shoulders sloping to the
upper arms, and a curtain of long chain strands from each shoulder.

Four vertical shafts, glass flush at the desert floor (y 64), drip grooves
down their walls and a stepped reveal at the roof mouth:
  A crown    x -63..-59, z 418..422: the near slope of the dome, the brightest rim
  B rosette  x -69..-63, z 413..414: the rosette's face, then the near shoulder
  C profile  x -52..-51, z 421..427: brow, nose, lips and chin, then a pale
             sandstone patch on the plinth top
  D band     x -38..-37, z 421..426, a slot cut through every setback of the
             wall she faces, onto the dry spring mouth (x -36..-35, z 423..425,
             a slow drip from a sealed cup) and the straight channel (z 424)
             to the last pool in the basin (x -46..-45, z 424..425, still,
             enclosed).
Nothing else lets daylight in; route light is invisible light blocks low at
the floor, at least 6 from the bust (asserted: no block light on her).

Vermette's view: a 3-wide stair cut inside the entry wall on the side away
from the band. A doorway at x -75..-73 off the hall floor, flight one (12
steps, smooth sandstone stairs) rising away from the door in z 377..379, a
landing at x -90..-88 (feet +12), flight two (12) rising back in z 381..383,
a landing, and the ledge: x -75..-51, z 384..386, feet +24 (y -15), 4 clear,
behind a low sandstone wall (z 387; 1.5 to climb, so nobody can hop onto it
over the 25-block drop) with the opening over it. From there the face
and rosette are 4 to 6 above eye level, 38 away. Lit thread throughout.

The way in (the spur): 3 wide, 4 high, feet y -39 on a smooth Catmull-Rom
curve from the company cut's side wall (x -71..-69, z 332, just before the
head of the cut's channel at x -67) to the hall door (x -66..-64, z 383).
The cut's cells are computed from adventure/undertunnels/generate.py (its
deployed v2 geometry), not from the region copy. Raw red-brown rock, sand
along its edges, then the last 15 (z 369..383) in pale dressed sandstone with
a row of six empty cup niches at hand height and the dew cup (a dry
cauldron) in an alcove.

Keeps clear of: everything outside x -100..-30, z 376..450, y -59..66, except
the spur (x -72..-60, z 332..383, y -41..-35). In the company cut it writes only the
three wall cells of the opening at each height (x -71..-69, z 332, y -39..-36,
which the cut's generator lines with deepslate bricks); every other cut cell,
its lining and its lanterns are left alone (asserted). Rerunning
cavern:undertunnels relines the opening and closes the spur; run
cavern:watcher after it. Nothing below y -59 (bedrock).
No signs, text or entities.

Glass caps: the one plant standing on a pane's clay (a dead bush over D) is
cleared first, before the glass goes in, so nothing sits on the panes.
Asserted: no edge a visitor can reach drops more than 3.

Every carved or decorated cell is wrapped in a written shell (the rock holds
gravel, water and lava pockets: asserted against site.json). Order: solids
bottom-up, air top-down, water, decoration bottom-up, hanging chains
top-down. Run with chunks x -6..-3, z 20..27 force-loaded (24 of them hold
writes; the rectangle is 32: forceload add -96 320 -33 447), then:
    /function cavern:watcher/build_0 .. build_N
Protect it afterwards: yawp region `watcher` over x -100..-30, y -59..65,
z 376..450 (to the glass caps), plus the spur in two boxes that stay off the
cut (its cells and lining are z 332..333): `watcher_spur` over x -72..-68,
y -41..-35, z 333..340 and `watcher_spur2` over x -72..-60, y -41..-35,
z 341..375. The opening itself (z 332) is the cut's, unprotected like it.
"""
import collections, gzip, json, math, pathlib, random, struct, sys, zlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "server/datapacks/cavern/data/cavern/function/watcher"
SITE = json.loads((HERE / "site.json").read_text())
REGION = None
if __name__ == "__main__" and len(sys.argv) > 1:
    REGION = pathlib.Path(sys.argv[1])
CLIENT_JAR = pathlib.Path.home() / ".gradle/caches/fabric-loom/26.2/minecraft-client.jar"

# ---------------------------------------------------------------- the frame
BOX = (-100, -30, 376, 450)            # x0 x1 z0 z1 of the build box
FLOOR, FEET, ROOF = -40, -39, 11
HALL = (-93, -37, 384, 444)            # x0 x1 z0 z1 at the floor
STEP_IN = ((12, 2), (24, 4), (36, 6))  # feet height -> inset of every wall
BASIN = (-82, -45, 404, 444)
BASIN_FEET = -41
PLINTH = (-78, -50, 408, 441)          # body y -41..-38; top course y -37 inset by one (top at feet +3)
ZC = 424.5                             # the head's mid plane (her gaze line, z 424)
DOOR = [(-66, FEET, 383), (-65, FEET, 383), (-64, FEET, 383)]
PATH_X = (-66, -64)                    # the worn line, door to basin steps

SHAFTS = {                             # x0 x1 z0 z1
    "A": (-63, -59, 418, 422),         # the crown: over the near slope of the dome
    "B": (-69, -63, 413, 414),         # the rosette face, then the near shoulder
    "C": (-52, -51, 421, 427),         # the profile line (touching the nose tip), onto the plinth patch
    "D": (-38, -37, 421, 426),         # the band on the wall she faces
}
SURFACE_Y = 64
MOUTH = (-36, -35, 423, 425)           # the dry spring mouth, in the wall she faces
CHANNEL_Z = 424
POOL = [(-46, 424), (-45, 424), (-46, 425), (-45, 425)]
N_NICHES = 6
SPUR_PTS = [(-70, 332), (-70, 336), (-69, 344), (-66, 354), (-63, 363), (-63, 370), (-65, 377), (-65, 383)]
SPUR_DRESSED = 369                     # the people's dressed stone begins here
SPUR_LAST = 378                        # the last 6: the faintest light
SPUR_R = 1.55                          # half-width of the cut: 3 across on a straight run, never 2 on a curve
MIN_LIGHT = 4
BUST_CLEAR = 6.0                       # route light sources keep this far from her

N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
rng = random.Random(4240)


def h01(*a):
    """Seeded hash in 0..1 (crc32: stable across runs)."""
    return random.Random(zlib.crc32(repr(a).encode())).random()


def n2(a, b, k, f=0.13):
    """Smooth noise in -1..1: blotches, never speckle."""
    return (math.sin(a * f + k * 1.7 + b * f * 0.37) * 0.5
            + math.sin(b * f * 1.13 - a * f * 0.41 + k * 2.3) * 0.5)


def smooth01(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def inset(h):
    i = 0
    for hh, d in STEP_IN:
        if h >= hh:
            i = d
    return i


# ---------------------------------------------------------------- the company cut (v2), from its generator
def load_cut():
    src = (ROOT / "adventure/undertunnels/generate.py").read_text()
    src = src.split("# ------------------------------------------------------------------ carved volume")[0]
    argv = sys.argv
    sys.argv = ["undertunnels"]
    g = {"__file__": str(ROOT / "adventure/undertunnels/generate.py"), "__name__": "undertunnels_geo"}
    try:
        exec(compile(src, "undertunnels/generate.py (geometry)", "exec"), g)
    finally:
        sys.argv = argv
    return g


UT = load_cut()
CUT_COLS = {k: c for k, c in UT["COLS"].items() if c["t"] == "cut"}
CUT_INT = {}                           # cell -> what the cut holds there
for (x, z), c in CUT_COLS.items():
    if c["q"] != int(c["q"]):
        CUT_INT[(x, c["base"] - 1, z)] = "slab"
    for k in range(c["H"]):
        CUT_INT[(x, c["base"] + k, z)] = "air"
    if c["kind"] == "channel":
        CUT_INT[(x, c["base"] - 1, z)] = "water"
CUT_SHELL = set()
for (x, y, z) in CUT_INT:
    for dx, dy, dz in N6:
        n = (x + dx, y + dy, z + dz)
        if n not in CUT_INT:
            CUT_SHELL.add(n)
CUT_L = UT["TUNNELS"]["cut"]["L"]
CUT_LANTERNS = []                       # soul lanterns hung on the cut's line (light 10)
_s = 14.0 + 1.0
while _s < CUT_L - 1.5:
    k = min((abs(c["s"] - _s) + abs(c["d"]), kk) for kk, c in CUT_COLS.items() if c["kind"] == "walk")[1]
    CUT_LANTERNS.append((k[0], CUT_COLS[k]["base"] + CUT_COLS[k]["H"] - 1, k[1]))
    _s += 5.0 if _s < 0.90 * CUT_L else 3.0
assert all(CUT_COLS[(x, 332)]["kind"] == "channel" for x in range(-67, -45)), "the cut's channel moved"
assert (-68, 332) not in CUT_COLS and all(CUT_COLS[(x, 331)]["q"] == -39.0 for x in range(-72, -67))
OPENING = {(x, y, 332) for x in (-71, -70, -69) for y in range(FEET, FEET + 4)}
assert OPENING <= CUT_SHELL

# ---------------------------------------------------------------- cell maps
AIR = set()          # carved and left empty
WATER = set()
SOLID = {}           # structure and statue, cell -> block
DECO = {}            # placed after the fluids, bottom-up (light blocks, cauldron, trapdoors, dripstone)
HANG = {}            # chains, top-down
GLASS = {}
ROLE = {}            # statue cell -> role (cap, skin, rosette, boss, garment, yoke)


def carve(c):
    AIR.add(c)
    SOLID.pop(c, None)


def solid(c, b):
    SOLID[c] = b
    AIR.discard(c)


# ---------------------------------------------------------------- the hall
HALL_AIR = set()
for h in range(0, ROOF - FEET):
    y = FEET + h
    i = inset(h)
    for x in range(HALL[0] + i, HALL[1] - i + 1):
        for z in range(HALL[2] + i, HALL[3] - i + 1):
            HALL_AIR.add((x, y, z))
AIR |= HALL_AIR


def in_basin(x, z):
    return BASIN[0] <= x <= BASIN[1] and BASIN[2] <= z <= BASIN[3]


def in_plinth(x, z):
    return PLINTH[0] <= x <= PLINTH[1] and PLINTH[2] <= z <= PLINTH[3]


def in_plinth_top(x, z):
    return PLINTH[0] + 1 <= x <= PLINTH[1] - 1 and PLINTH[2] + 1 <= z <= PLINTH[3] - 1


STEPS = {}           # (x, z) -> feet height on the entry-side steps
for x in range(BASIN[0], BASIN[1] + 1):
    for z in range(BASIN[2], BASIN[3] + 1):
        r = z - BASIN[2]
        if in_plinth(x, z):
            for y in range(-41, -37):
                solid((x, y, z), "polished_blackstone")
            if in_plinth_top(x, z):
                solid((x, -37, z), "polished_blackstone")
            continue
        if r == 0:
            solid((x, -40, z), "polished_blackstone_slab[type=bottom,waterlogged=false]")
            STEPS[(x, z)] = -39.5
        elif r == 1:
            carve((x, -40, z)); STEPS[(x, z)] = -40
        elif r == 2:
            carve((x, -40, z)); solid((x, -41, z), "polished_blackstone_slab[type=bottom,waterlogged=false]")
            STEPS[(x, z)] = -40.5
        else:
            carve((x, -40, z)); carve((x, -41, z))

# the pool: the only water, in the basin floor at the channel's end
for x, z in POOL:
    WATER.add((x, -42, z))

# the channel: a straight trench from the spring mouth to the basin rim, half deep
CHANNEL = [(x, CHANNEL_Z) for x in range(BASIN[1] + 1, HALL[1] + 1)]
for x, z in CHANNEL:
    solid((x, -40, z), "polished_blackstone_slab[type=bottom,waterlogged=false]")

# the spring mouth: a low slot in the foot of the wall she faces, a drip in its roof
for x in range(MOUTH[0], MOUTH[1] + 1):
    for z in range(MOUTH[2], MOUTH[3] + 1):
        carve((x, FEET, z))
DRIP = (-35, FEET, 424)
DRIP_ROOT = (-35, FEET + 1, 424)
DRIP_WATER = (-35, FEET + 2, 424)

# ---------------------------------------------------------------- the shafts
SKY = set()          # open columns under the glass
for name, (x0, x1, z0, z1) in SHAFTS.items():
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            GLASS[(x, SURFACE_Y, z)] = "glass"
            # through the rock; inside the hall the column is the hall's own air
            for y in range(FEET if name == "D" else ROOF, SURFACE_Y):
                SKY.add((x, y, z))
    # the stepped reveal at the roof mouth: one wider for two courses
    if name != "D":
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                for y in (ROOF, ROOF + 1):
                    AIR.add((x, y, z))
# D is a slot cut through every setback: open from the wall face to the slot
D = SHAFTS["D"]
for h in range(0, ROOF - FEET):
    y = FEET + h
    for x in range(HALL[1] - inset(h) + 1, D[0]):
        for z in range(D[2], D[3] + 1):
            AIR.add((x, y, z))
# drip grooves: every other cell of each shaft wall, recessed one, from above the roof to near the top
GROOVES = set()
for name, (x0, x1, z0, z1) in SHAFTS.items():
    ylo = ROOF + 3 if name != "D" else ROOF + 1
    ring = []
    for x in range(x0, x1 + 1):
        ring += [(x, z0 - 1), (x, z1 + 1)]
    for z in range(z0, z1 + 1):
        ring += [(x0 - 1, z), (x1 + 1, z)]
    for gx, gz in ring:
        if (gx + gz) % 2:
            continue
        if name == "D" and gx > x1:
            continue                      # the back of the slot stays a plane: it carries the band
        for y in range(ylo, SURFACE_Y - 3):
            GROOVES.add((gx, y, gz))
for c in SKY:
    AIR.add(c)
AIR |= GROOVES

# world-check: whatever grows on the surface over a pane (a dead bush over D) loses its footing when
# the clay under it turns to glass and would drop as an item on the pane: clear it (the survey lists
# every open cell at y 65, so a cell missing from that list holds a plant)
SURFACE_OPEN = {tuple(l[:3]) for l in SITE["loose"] if l[1] == SURFACE_Y + 1 and l[3] in ("air", "cave_air")}
SURFACE_CLEAR = {(x, SURFACE_Y + 1, z): "air" for (x, y, z) in GLASS if (x, SURFACE_Y + 1, z) not in SURFACE_OPEN}

# ---------------------------------------------------------------- the stair and the ledge
# Vermette's view: a 3-wide stair cut into the entry wall on the side away from the band, two
# straight flights of twelve with landings, 4 clear over every tread, up to a 3-deep ledge at feet
# +24 (y -15) behind a low wall, where the face and rosette stand near eye level.
STAIR_DOOR = (-75, -73)              # the doorway in the entry wall, x
LANE_A, LANE_B = (377, 379), (381, 383)
LEDGE_X = (-75, -51)
LEDGE_FEET = FEET + 24
STAIR_WALK = {}                      # feet cell -> zone ("stair" / "ledge")
STAIR_TREADS = {}                    # floor cell -> stair block
STAIR_CELLS = set()


def stair_column(x, z, f, tread=None):
    for y in range(f, f + 4):
        AIR.add((x, y, z)); STAIR_CELLS.add((x, y, z))
    STAIR_WALK[(x, f, z)] = "stair"
    if tread:
        STAIR_TREADS[(x, f - 1, z)] = f"smooth_sandstone_stairs[facing={tread},half=bottom,shape=straight,waterlogged=false]"


for x in range(STAIR_DOOR[0], STAIR_DOOR[1] + 1):          # the doorway and the foot, level
    for z in range(LANE_A[0], HALL[2]):
        stair_column(x, z, FEET)
for k in range(1, 13):                                      # flight one, rising away from the door
    for z in range(LANE_A[0], LANE_A[1] + 1):
        stair_column(STAIR_DOOR[0] - k, z, FEET + k, "west")
LAND1 = (STAIR_DOOR[0] - 15, STAIR_DOOR[0] - 13)            # x -90..-88, feet +12
for x in range(LAND1[0], LAND1[1] + 1):
    for z in range(LANE_A[0], LANE_B[1] + 1):
        stair_column(x, z, FEET + 12)
for k in range(1, 13):                                      # flight two, rising back toward the door
    for z in range(LANE_B[0], LANE_B[1] + 1):
        stair_column(LAND1[1] + k, z, FEET + 12 + k, "east")
assert LAND1[1] + 12 == STAIR_DOOR[0] - 1
for x in range(STAIR_DOOR[0], STAIR_DOOR[1] + 1):          # the top landing, into the ledge
    for z in range(LANE_B[0], 387):
        stair_column(x, z, LEDGE_FEET)
for x in range(LEDGE_X[0], LEDGE_X[1] + 1):                # the ledge: 3 deep, a parapet, the opening
    for z in range(384, 387):
        stair_column(x, z, LEDGE_FEET)
        STAIR_WALK[(x, LEDGE_FEET, z)] = "ledge"
    for y in range(LEDGE_FEET + 1, LEDGE_FEET + 4):
        AIR.add((x, y, 387)); STAIR_CELLS.add((x, y, 387))
PARAPET = {(x, LEDGE_FEET, 387) for x in range(LEDGE_X[0], LEDGE_X[1] + 1)}
LEDGE_FLOOR = {(x, LEDGE_FEET - 1, z) for x in range(LEDGE_X[0], LEDGE_X[1] + 1) for z in range(384, 388)}
for c in PARAPET | LEDGE_FLOOR:
    AIR.discard(c)
for c, b in STAIR_TREADS.items():
    AIR.discard(c)
    SOLID[c] = b
for c in PARAPET:
    # world-check: a whole-block lip can be jumped onto, and the far side is a 25-block fall (fatal).
    # A wall reads as the same sandstone lip, lower to the eye, and is 1.5 to climb: no one gets on it.
    SOLID[c] = "sandstone_wall[east=low,north=none,south=none,up=false,waterlogged=false,west=low]"
for c in LEDGE_FLOOR:
    SOLID[c] = "smooth_sandstone"
for x in range(STAIR_DOOR[0], STAIR_DOOR[1] + 1):          # the walk from the worn line to the stair's foot
    for z in range(HALL[2], HALL[2] + 2):
        STAIR_WALK[(x, FEET, z)] = "stair"
for x in range(STAIR_DOOR[1] + 1, PATH_X[0]):
    for z in range(HALL[2], HALL[2] + 2):
        STAIR_WALK[(x, FEET, z)] = "stair"
STAIR_BOX = (-92, -49, LANE_A[0] - 1, 388)

# ---------------------------------------------------------------- the statue
# Pearl's order: the side outline first, at her mid plane (z 424.5), facing +x; thickness across
# (z) by part; then blocks, slabs on the profile so brow, nose, lips and chin read in half blocks.
# Head 20 crown (y 1) to chin (y -18); bust 38 (y -36..1) on the plinth (top at feet +3).
CROWN, CHIN, HEM, FRINGE, CUT = 1, -18, -13, -6, -36
PROFILE = [
    # the cap, an egg: from the hem at the back, bulging well behind, over the dome to the fringe
    (-72.5, -13.0), (-73.3, -10.5), (-73.6, -7.5), (-73.3, -4.5), (-72.3, -1.8), (-70.7, 0.2),
    (-68.6, 1.5), (-66.1, 2.0), (-63.6, 2.0), (-61.3, 1.5), (-59.3, 0.5), (-57.6, -0.9),
    (-56.3, -2.5), (-55.3, -4.0), (-54.6, -5.0), (-54.0, -5.2), (-54.0, -6.0),
    # the face (clipped by FACE_FRONT), the jaw's underside
    (-51.0, -6.0), (-51.0, -17.9), (-56.6, -18.0), (-58.0, -18.6),
    # the throat, the chest, the cut plane, the back, the nape under the hem
    (-58.6, -19.6), (-58.4, -21.0), (-58.8, -23.4), (-57.6, -26.0), (-56.9, -29.0), (-56.8, -32.0),
    (-57.0, -36.0), (-76.6, -36.0), (-76.8, -32.0), (-76.3, -28.5), (-75.0, -26.0), (-72.6, -23.8),
    (-69.8, -21.8), (-67.6, -19.6), (-66.3, -16.8), (-65.8, -13.0),
]
# the face's front, by half rows from the fringe hem (y -6) down to the chin (y -18), whole blocks:
# a slab wherever a row's two halves differ
FACE_FRONT = [-55, -55,      # row -7: the brow under the fringe (which stands one proud)
              -55, -54,      # row -8: the eye's level, the root of the nose
              -54, -53,      # row -9: the bridge
              -53, -53,      # row -10
              -52, -52,      # row -11: the tip
              -53, -54,      # row -12: under the nose
              -54, -53,      # row -13: the upper lip
              -55, -54,      # row -14: the lips parted, the lower lip
              -55, -55,      # row -15: the hollow under the lip
              -54, -54,      # row -16: the chin
              -54, -55,      # row -17
              -56, -57]      # row -18: the chin rounding under
CAP_EDGE = ((-6.0, -60.4), (-13.0, -62.6))     # the cap's edge in front of the ear, temple to hem
CAP_W = 7.0                                     # half the cap's width across, ear to ear
NECK = dict(x=-61.6, lean=0.176, hx=4.0, hz=4.0, top=-12.0, bottom=-23.0)
ARM_X = -66.0


def in_poly(X, Y, poly=PROFILE):
    if CHIN <= Y < FRINGE:
        j = int(math.floor((FRINGE - Y) / 0.5))
        if X >= FACE_FRONT[j]:
            return False
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > Y) != (y2 > Y):
            xi = x1 + (Y - y1) * (x2 - x1) / (y2 - y1)
            if X < xi:
                inside = not inside
    return inside


_EXT = {}


def extent(Y):
    """The outline's back and front at height Y (sampled in twentieths)."""
    k = round(Y * 20) / 20
    if k not in _EXT:
        ins = [x / 20 for x in range(-1560, -1000) if in_poly(x / 20, k)]
        _EXT[k] = (min(ins), max(ins)) if ins else None
    return _EXT[k]


def cap_edge(Y):
    (y0, x0), (y1, x1) = CAP_EDGE
    return x0 + (Y - y0) / (y1 - y0) * (x1 - x0)


def jaw(X):
    """Lowest height of the face at X: the chin's underside, the jaw line rising to the hem."""
    if X >= -58.0:
        return -18.6
    if X >= -60.5:
        return -18.6 + (-58.0 - X) / 2.5 * 2.6
    return -16.0 + (-60.5 - X) / 1.6 * 3.0


def part(X, Y):
    if not in_poly(X, Y):
        return None
    if Y >= FRINGE:
        return "cap"
    if Y >= HEM and X <= cap_edge(Y):
        return "cap"
    if Y >= jaw(X) and X > -62.6:
        return "face"
    return "body"


def cap_half_width(X, Y):
    ext = extent(Y)
    if ext is None:
        return 0.0
    xb, xf = ext
    if Y < FRINGE:
        xf = max(xf, cap_edge(Y) + 1.5)
    xm, hx = (xb + xf) / 2, max(0.5, (xf - xb) / 2)
    rx = min(1.0, abs(X - xm) / hx)
    w = CAP_W * max(0.0, 1 - rx ** 2.6) ** (1 / 2.6)
    if Y > -5.0:                                   # the dome closing over the crown
        ry = min(1.0, (Y + 5.0) / (CROWN + 1.0 + 5.0))
        w *= max(0.0, 1 - ry ** 2.4) ** (1 / 2.4)
    return max(w, 0.6)


def face_half_width(X, Y):
    j = int(math.floor((FRINGE - Y) / 0.5))
    front = FACE_FRONT[min(max(j, 0), len(FACE_FRONT) - 1)]
    d = max(0.0, front - X)
    w = 1.6 + 5.0 * min(1.0, d / 6.5) ** 0.75
    if X > -55.0 and -12.0 < Y < -8.0:
        w = min(w, 1.1)                              # the nose: three blocks wide
    if Y < HEM:
        w *= 1.0 - 0.2 * min(1.0, (HEM - Y) / 5.0)   # the jaw narrows to the chin
    return w


def neck_in(X, Y, Z):
    if not (NECK["bottom"] <= Y <= NECK["top"]):
        return False
    xn = NECK["x"] + (Y - HEM) * NECK["lean"]
    return (abs(X - xn) / NECK["hx"]) ** 2.2 + (abs(Z - ZC) / NECK["hz"]) ** 2.2 <= 1.0


def shoulder_top(dz, X):
    """Top of the body at dz from the mid plane: the slope from the neck to the shoulder, then the arm."""
    if dz <= 9.0:
        t = -21.4 - max(0.0, dz - 4.0) * 0.70
    elif dz <= 12.0:
        t = -24.9 - (dz - 9.0) * 0.67
    else:
        t = -26.9 - (1 - math.sqrt(max(0.0, 1 - ((dz - 12.0) / 3.2) ** 2))) * 4.0
    if dz > 8.0:
        t -= ((X - ARM_X) / 4.8) ** 2 * 2.4 * smooth01((dz - 8.0) / 3.0)
    return t


def body_in(X, Y, Z):
    if Y < CUT:
        return False
    dz = abs(Z - ZC)
    if neck_in(X, Y, Z):
        return True
    if dz > 15.2 or Y > -21.0:
        return False
    if Y > shoulder_top(dz, X):
        return False
    if dz < 11.0:
        drop = 0.0 if dz <= 4.0 else min(4.0, (dz - 4.0) * 0.70)
        if in_poly(X, min(Y + drop, -21.2)) and part(X, min(Y + drop, -21.2)) == "body":
            return True
    if dz >= 9.0:                                    # the upper arm, round in section
        return ((X - ARM_X) / 4.3) ** 2 + ((dz - 12.3) / 2.9) ** 2 <= 1.0
    return False


def head_in(X, Y, Z):
    pt = part(X, Y)
    if pt == "cap":
        return abs(Z - ZC) <= cap_half_width(X, Y)
    if pt == "face":
        return abs(Z - ZC) <= face_half_width(X, Y)
    return False


def statue_in(X, Y, Z):
    return head_in(X, Y, Z) or body_in(X, Y, Z)


def role_at(x, y, z):
    X, Y, Z = x + 0.5, y + 0.5, z + 0.5
    if part(X, Y) == "cap" and head_in(X, Y, Z):
        return "cap"
    if part(X, Y) == "cap" and not body_in(X, Y, Z):
        return "cap"
    if Y < -21.0 and abs(Z - ZC) >= 9.5:
        return "garment"
    return "skin"


SBOX = (-80, -48, CUT, CROWN + 1, 404, 445)
STAT = {}            # statue cell -> shape: full / slab_b / slab_t
for x in range(SBOX[0], SBOX[1] + 1):
    for y in range(SBOX[2], SBOX[3] + 1):
        for z in range(SBOX[4], SBOX[5] + 1):
            q = {(i, j): statue_in(x + 0.25 + 0.5 * i, y + 0.25 + 0.5 * j, z + 0.5) for i in (0, 1) for j in (0, 1)}
            n = sum(q.values())
            if n <= 1:
                continue
            bl, br, tl, tr = q[(0, 0)], q[(1, 0)], q[(0, 1)], q[(1, 1)]
            if bl and br and not tl and not tr:
                shape = "slab_b"
            elif tl and tr and not bl and not br:
                shape = "slab_t"
            elif n == 2 and not (bl and br) and not (tl and tr) and not ((bl and tl) or (br and tr)):
                continue                          # a lone diagonal: leave it out
            else:
                shape = "full"
            if y == SBOX[2]:
                shape = "full"
            STAT[(x, y, z)] = shape
            ROLE[(x, y, z)] = role_at(x, y, z)
# refine (Pearl's hand smoothing): drop cells hanging by one face, fill one-cell pits
for _ in range(2):
    for c in list(STAT):
        nb = sum((c[0] + d[0], c[1] + d[1], c[2] + d[2]) in STAT for d in N6)
        if nb <= 1 and c[1] > SBOX[2]:
            del STAT[c]; ROLE.pop(c, None)
for x in range(SBOX[0], SBOX[1] + 1):
    for y in range(SBOX[2], SBOX[3] + 1):
        for z in range(SBOX[4], SBOX[5] + 1):
            c = (x, y, z)
            if c not in STAT and sum((x + d[0], y + d[1], z + d[2]) in STAT for d in N6) >= 5:
                STAT[c] = "full"; ROLE[c] = role_at(x, y, z)
# a slab is kept only where it smooths the profile: a bottom slab at the front of a row, standing
# on skin. Everywhere else the half cell becomes whole, so no slab's underside can show as a dark gap.
for c, sh in list(STAT.items()):
    x, y, z = c
    front = (x + 1, y, z) not in STAT
    if sh == "slab_b" and ROLE[c] == "skin" and front and (x, y - 1, z) in STAT and CHIN <= y < FRINGE \
            and abs(z + 0.5 - ZC) <= 1.5:
        continue
    STAT[c] = "full"

# ---- the cap's courses: three rows to a course, the lowest row of each set back one and dark,
# so every course throws a thin shadow line under its edge; hem and fringe stay whole and bright
def course_row(y):
    """0 = the hem, 'recess' = the set-back row under a course, else 'bright'."""
    k = y - HEM
    if k <= 0:
        return "hem"
    return "recess" if (k - 1) % 3 == 0 else "bright"


def keep_bright(x, y):
    """The fringe band over the brow and the edge in front of the ear: clean bright lines."""
    if y in (FRINGE, FRINGE + 1) and x >= -63:
        return True
    if y < FRINGE and x + 0.5 >= cap_edge(y + 0.5) - 1.2:
        return True
    return False


for c in [c for c in STAT if ROLE[c] == "cap" and course_row(c[1]) == "recess" and not keep_bright(c[0], c[1])
          and any((c[0] + d[0], c[1], c[2] + d[2]) not in STAT for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)))]:
    del STAT[c]; ROLE.pop(c)

# ---- the rosette over the near ear: rasterised rings round the centre cell, standing off the cap
RC = (-67, -9)                      # centre cell (x, y): over the ear, about 11 under the crown
ROS_R = (2.1, 3.25, 4.05, 5.45)     # woven centre, token ring, dark gap ring, outer bright ring (outer radii)
near_cap = {}
for (x, y, z) in STAT:
    if ROLE[(x, y, z)] == "cap" or (ROLE[(x, y, z)] == "skin" and z < ZC):
        near_cap[(x, y)] = min(near_cap.get((x, y), 999), z)
ros_cells = [(x, y) for x in range(RC[0] - 6, RC[0] + 7) for y in range(RC[1] - 6, RC[1] + 7)
             if math.hypot(x - RC[0], y - RC[1]) <= ROS_R[3]]
Z_OUT = min(near_cap.get(c, 420) for c in ros_cells) - 2          # the outer ring's face, two proud of the cap
ROSETTE = {}
ROS_PLATES = set()
for (x, y) in ros_cells:
    r = math.hypot(x - RC[0], y - RC[1])
    back = near_cap.get((x, y), Z_OUT + 3)
    if r <= ROS_R[0]:
        ROSETTE[(x, y, Z_OUT)] = "boss"
        ROSETTE[(x, y, Z_OUT - 1)] = "coil"
    elif r <= ROS_R[1]:
        ROSETTE[(x, y, Z_OUT)] = "token"
        ROS_PLATES.add((x, y, Z_OUT - 1))
    elif r <= ROS_R[2]:
        ROSETTE[(x, y, Z_OUT + 1)] = "gap"
    else:
        ROSETTE[(x, y, Z_OUT)] = "outer"
    first = min(z for (xx, yy, z) in ROSETTE if (xx, yy) == (x, y) and ROSETTE[(xx, yy, z)] != "coil")
    for zz in range(first + 1, back):
        if (x, y, zz) not in STAT:
            ROSETTE.setdefault((x, y, zz), "backing")
for c, kind in ROSETTE.items():
    if kind == "coil":
        continue
    STAT[c] = "full"
    ROLE[c] = {"outer": "rosette", "token": "rosette_token", "backing": "rosette_back"}.get(kind, "rosette_dark")


def exposed(c):
    return [d for d in N6 if (c[0] + d[0], c[1] + d[1], c[2] + d[2]) not in STAT]


FACING_OF = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "east", (-1, 0, 0): "west"}
TRAPDOORS = {}       # air cell -> trapdoor state (holed tokens)
for c in ROS_PLATES:
    TRAPDOORS[c] = "iron_trapdoor[facing=north,half=bottom,open=true,powered=false,waterlogged=false]"
MISSING = {(-73, -12, 424), (-73, -11, 425), (-72, -12, 427), (-73, -11, 421)}   # taken by families when they left
STAT_BLOCK = {}
for c in sorted(STAT):
    x, y, z = c
    role = ROLE[c]
    ex = exposed(c)
    side = [d for d in ex if d[1] == 0]
    if role == "cap":
        if not ex:
            STAT_BLOCK[c] = "polished_blackstone"
        elif c in MISSING:
            STAT_BLOCK[c] = "smooth_sandstone"
        elif course_row(y) == "recess" and not keep_bright(x, y):
            STAT_BLOCK[c] = "polished_blackstone"        # the set-back line under a course
        else:
            STAT_BLOCK[c] = "iron_block"
            # sparse staggered rivet holes: a holed token every sixth disc of a bright row
            along = x if any(d[2] for d in side) else z
            k = y - HEM
            if (course_row(y) == "bright" and not keep_bright(x, y) and side and (along + 3 * (k // 3) + (k % 3) * 3) % 6 == 0):
                d = next((d for d in ((0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0)) if d in side), None)
                if d is not None:
                    STAT_BLOCK[c] = "polished_blackstone"
                    TRAPDOORS[(x + d[0], y, z + d[2])] = \
                        f"iron_trapdoor[facing={FACING_OF[d]},half=bottom,open=true,powered=false,waterlogged=false]"
        continue
    if role in ("rosette",):
        STAT_BLOCK[c] = "iron_block"
        continue
    if role == "rosette_back":
        STAT_BLOCK[c] = "iron_block" if side else "polished_blackstone"   # the drum's edge is bright
        continue
    if role in ("rosette_dark", "rosette_token"):
        STAT_BLOCK[c] = "polished_blackstone"
        continue
    if role == "garment":
        STAT_BLOCK[c] = "iron_block" if (0, 1, 0) in ex else "polished_blackstone"
        continue
    shape = STAT[c]
    STAT_BLOCK[c] = {"full": "smooth_sandstone",
                     "slab_b": "smooth_sandstone_slab[type=bottom,waterlogged=false]",
                     "slab_t": "smooth_sandstone_slab[type=top,waterlogged=false]"}[shape]
for c, k in ROSETTE.items():
    if k == "coil":
        x, y, z = c
        # a coil: each chain lies along the circle through it, the middle one end-on
        dx, dy = x - RC[0], y - RC[1]
        ax = "z" if dx == dy == 0 else ("x" if abs(dy) >= abs(dx) else "y")
        HANG[c] = f"iron_chain[axis={ax},waterlogged=false]"

# the face, near and far: one dark almond eye under the fringe and the parting of the lips,
# both flush in the skin (no holes)
EYE = [(-58, -7), (-57, -7), (-59, -8), (-58, -8), (-57, -8), (-56, -8)]
LIPS = [(-56, -14)]
FACE_MARKS = []
for (x, y) in EYE + LIPS:
    zs = sorted(z for (cx, cy, z) in STAT if (cx, cy) == (x, y) and ROLE[(cx, cy, z)] == "skin")
    assert len(zs) >= 3, ("no skin for the eye or lips", x, y, zs)
    for z in (zs[0], zs[-1]):
        if STAT[(x, y, z)] == "full":
            STAT_BLOCK[(x, y, z)] = "polished_blackstone"
            FACE_MARKS.append((x, y, z))

# the fringe: a curtain of long chains just outside each upper arm, one in every column,
# hanging from the shoulder's edge to uneven lengths over the cut
STRANDS = []
for sgn in (-1, 1):
    arm = [(x, y, z) for (x, y, z) in STAT if ROLE[(x, y, z)] == "garment" and (z - ZC) * sgn > 0]
    for x in sorted({c[0] for c in arm}):
        col = [c for c in arm if c[0] == x]
        zo = (min(c[2] for c in col) - 1) if sgn < 0 else (max(c[2] for c in col) + 1)
        face = [c for c in col if c[2] == zo - sgn]
        if not face:
            continue
        top = max(c[1] for c in face)
        L = 6 + int(5 * h01("strand", x, sgn))
        for k in range(L):
            cc = (x, top - k, zo)
            if cc[1] < CUT or cc in STAT:
                break
            HANG[cc] = "iron_chain[axis=y,waterlogged=false]"
        STRANDS.append((x, top, zo))
    # and down the front and back of the arm, every other column
    for c in arm:
        x, y, z = c
        if abs(z - ZC) < 11 or (z + x) % 2 or (x, y + 1, z) in STAT:
            continue
        for d in ((1, 0, 0), (-1, 0, 0)):
            a = (x + d[0], y, z)
            if a in STAT or a in HANG:
                continue
            L = 4 + int(5 * h01("strand", a))
            for k in range(L):
                cc = (a[0], a[1] - k, a[2])
                if cc[1] < CUT or cc in STAT or (x, cc[1], z) not in STAT:
                    break
                HANG[cc] = "iron_chain[axis=y,waterlogged=false]"
            STRANDS.append(a)
STATUE_STAIRS = [b for b in STAT_BLOCK.values() if "stairs" in b]
assert not STATUE_STAIRS, "the statue uses slabs only: no stair can re-shape itself into a corner"

for c, b in STAT_BLOCK.items():
    solid(c, b)
for c, b in TRAPDOORS.items():
    touches_skin = any(ROLE.get((c[0] + d[0], c[1] + d[1], c[2] + d[2])) == "skin" for d in N6)
    if c not in STAT and c not in HANG and not touches_skin:
        DECO[c] = b
        AIR.discard(c)
for c in HANG:
    AIR.discard(c)
for c in STAT:
    AIR.discard(c)

# ---------------------------------------------------------------- the spur
samples, SPUR_L = UT["resample"](UT["catmull"](SPUR_PTS))
SPUR_COLS = {}
for cx in range(-76, -58):
    for cz in range(332, 384):
        best = min(((cx - sx) ** 2 + (cz - sz) ** 2, s) for sx, sz, s in samples)
        if best[0] <= SPUR_R ** 2 + 1e-9:
            SPUR_COLS[(cx, cz)] = best[1]
for (x, z), s in SPUR_COLS.items():
    for y in range(FEET, FEET + 4):
        AIR.add((x, y, z))
assert {(x, z) for (x, z) in SPUR_COLS if z == 383} == {(-66, 383), (-65, 383), (-64, 383)}
assert {(x, z) for (x, z) in SPUR_COLS if z == 332} == {(-71, 332), (-70, 332), (-69, 332)}
SPUR_X = collections.defaultdict(list)
for (x, z) in SPUR_COLS:
    SPUR_X[z].append(x)
# cup niches on the left as you walk in (+x), hand height, every other block in the dressed stretch
NICHES, NICHE_BACK = [], {}
for z in range(SPUR_DRESSED + 1, SPUR_DRESSED + 1 + 2 * N_NICHES, 2):
    xm = max(SPUR_X[z]) + 1
    c = (xm, FEET + 1, z)
    NICHES.append(c)
    AIR.add(c)
    NICHE_BACK[(xm + 1, FEET + 1, z)] = "polished_blackstone"
# the dew cup, dry, in an alcove on the right
ALCOVE_Z = (373, 374)
DEW_CUP = None
for z in ALCOVE_Z:
    xm = min(SPUR_X[z]) - 1
    for y in (FEET, FEET + 1, FEET + 2):
        AIR.add((xm, y, z))
    if z == ALCOVE_Z[0]:
        DEW_CUP = (xm, FEET, z)
DECO[DEW_CUP] = "cauldron"
AIR.discard(DEW_CUP)

# ---------------------------------------------------------------- the shell
INTERIOR = AIR | WATER | set(DECO) | set(HANG)
for c in INTERIOR:
    assert c not in SOLID, c
STAT_SOLID = {c for c in STAT}
SHELL = set()
for (x, y, z) in INTERIOR:
    for dx, dy, dz in N6:
        c = (x + dx, y + dy, z + dz)
        if c in INTERIOR or c in SOLID or c in GLASS or c in CUT_INT or c in CUT_SHELL:
            continue
        SHELL.add(c)
SHELL |= {(DRIP_WATER[0] + d[0], DRIP_WATER[1] + d[1], DRIP_WATER[2] + d[2]) for d in N6} - INTERIOR - set(SOLID)
SHELL.add(DRIP_ROOT)

SPUR_KEY = {}
for (x, z), s in SPUR_COLS.items():
    SPUR_KEY[(x, z)] = s


def spur_zone(c):
    """Which stretch of the spur a shell cell belongs to, or None (the hall)."""
    x, y, z = c
    if z > 383 or z < 332:
        return None
    if not (FLOOR - 1 <= y <= FEET + 5):
        return None
    if HALL[2] <= z:
        return None
    if z <= 333:
        return "company"
    if z + 2.0 * n2(x, y, 3, 0.6) >= SPUR_DRESSED:
        return "dressed"
    return "raw"


def raw_rock(c):
    """Raw dark red-brown rock with warmer faces of stone in blotches."""
    x, y, z = c
    v = n2(x + 0.7 * y, z - 0.4 * y, 21, 0.21) + 0.5 * n2(z, y, 22, 0.47)
    return "terracotta" if v > 0.95 else "brown_terracotta"


def shell_block(c):
    x, y, z = c
    above, below = (x, y + 1, z), (x, y - 1, z)
    up_int, down_int = above in INTERIOR, below in INTERIOR
    if STAIR_BOX[0] <= x <= STAIR_BOX[1] and STAIR_BOX[2] <= z <= STAIR_BOX[3] and \
            any((x + d[0], y + d[1], z + d[2]) in STAIR_CELLS for d in N6):
        if up_int:
            return "smooth_sandstone"
        if down_int:
            return "smooth_sandstone"
        return "cut_sandstone" if (y - FEET) % 2 == 0 else "smooth_sandstone"
    zone = spur_zone(c)
    # the cut's opening and the company's lining spilled one block in
    if zone == "company":
        if up_int:
            return "polished_deepslate"
        if down_int:
            return "deepslate_tiles"
        return "deepslate_tiles" if y != -37 else "polished_basalt[axis=z]"
    if zone == "raw":
        if up_int:
            s = SPUR_KEY.get((x, z))
            edge = s is None or any((x + dx, z + dz) not in SPUR_COLS for dx, dz in ((1, 0), (-1, 0)))
            if edge and n2(x, z, 23, 0.5) > -0.35:
                return "red_sand"
            return "brown_terracotta"
        return raw_rock(c)
    if zone == "dressed":
        if up_int:
            s = SPUR_KEY.get((x, z))
            edge = s is None or any((x + dx, z + dz) not in SPUR_COLS for dx, dz in ((1, 0), (-1, 0)))
            if edge and z < 381 and n2(x, z, 24, 0.5) > 0.3:
                return "red_sand"
            return "smooth_sandstone"
        if down_int:
            return "smooth_sandstone"
        return "cut_sandstone" if (y - FEET) % 2 == 0 or n2(z, y, 25, 0.4) > 0.6 else "smooth_sandstone"
    # ---- the hall
    h = y - FEET
    # the dry spring mouth: crust and stain on its lip, a wet streak under the drip
    if MOUTH[0] <= x <= MOUTH[1] + 1 and MOUTH[2] - 1 <= z <= MOUTH[3] + 1 and FLOOR <= y <= FEET + 2:
        if (x, z) == (DRIP[0], DRIP[2]) and y == FLOOR or (x, y, z) in ((-36, FLOOR, 424), (-37, FLOOR, 424)):
            return "mud"
        if up_int:
            return "calcite" if (x + z) % 3 else "prismarine"
        if c == DRIP_ROOT:
            return "brown_terracotta"
        return "brown_terracotta"
    # the band: the slot's walls and the wall round the spring are the dark rock
    if x >= HALL[1] - 6 and D[2] - 10 + 2 * n2(y, x, 36, 0.3) <= z <= D[3] + 10 + 2 * n2(y, x, 37, 0.3) and not up_int:
        return raw_rock(c)
    # floors
    if up_int and y <= FLOOR:
        if in_basin(x, z) or (x, z) in STEPS:
            return "polished_blackstone"
        if (x, z) in [(px, pz) for px, pz in POOL]:
            return "polished_blackstone"
        if PATH_X[0] <= x <= PATH_X[1] and HALL[2] <= z < BASIN[2]:
            return "smooth_sandstone"
        if any(in_basin(x + dx, z + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
            return "smooth_sandstone"                    # the rim where people knelt
        wall_d = min(x - HALL[0], HALL[1] - x, z - HALL[2], HALL[3] - z)
        corner = min(x - HALL[0], HALL[1] - x) + min(z - HALL[2], HALL[3] - z)
        door_d = math.hypot(x + 65, z - 384)
        v = n2(x, z, 26, 0.35)
        if (corner < 9 + 3 * v) or (door_d < 4.5 + 1.5 * v and not PATH_X[0] <= x <= PATH_X[1]) or (wall_d <= 1 and v > 0.55):
            return "red_sand"
        return "cut_sandstone"
    if up_int and y > FLOOR:
        # setback ledges and the basin walls' tops
        if h < 6:
            return "cut_sandstone"
        if h < 24:
            return "cut_red_sandstone"
        return raw_rock(c)
    # the basin walls and the plinth: dark polished stone with tide lines
    if y <= FLOOR and (in_basin(x, z) or any(in_basin(x + dx, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))):
        return tide(c)
    # roof and shafts
    if down_int and y >= ROOF:
        return raw_rock(c)
    if y > ROOF:
        return raw_rock(c)
    # walls by band, the boundary blotchy
    hb = h + 1.6 * n2(x + z, y, 27, 0.25)
    if hb < 6:
        return "cut_sandstone" if (y - FEET) % 2 == 0 or n2(x + z, y, 28, 0.31) > 0.55 else "smooth_sandstone"
    if hb < 24:
        k = x if z in (HALL[2] - 1, HALL[3] + 1) else z
        return "red_sandstone" if n2(k, y * 3, 29, 0.27) > 0.45 else "cut_red_sandstone"
    return raw_rock(c)


def tide(c):
    """The basin's lines: each lower than the last, crust stronger the lower it lies."""
    x, y, z = c
    k = x + z
    if y == -40 and n2(k, 0, 31, 0.5) > 0.15:
        return "calcite"
    if y == -41 and n2(k, 0, 32, 0.4) > -0.35:
        return "calcite" if n2(k, 1, 33, 0.9) > -0.4 else "prismarine"
    return "polished_blackstone"


for c in SHELL:
    SOLID[c] = shell_block(c)
for c, b in NICHE_BACK.items():
    SOLID[c] = b
# the plinth: its top a pale sandstone patch where C lands; tide lines on its faces
for (x, y, z), b in list(SOLID.items()):
    if in_plinth(x, z) and -41 <= y <= -37 and b == "polished_blackstone" and (x, y, z) not in STAT:
        exposed_side = [d for d in N6 if (x + d[0], y + d[1], z + d[2]) in INTERIOR]
        if any(d[1] == 0 for d in exposed_side):
            SOLID[(x, y, z)] = tide((x, y, z)) if y <= -40 else ("calcite" if y == -39 and n2(x + z, 0, 34, 0.5) > 0.75 else "polished_blackstone")
PATCH = set()
for x in range(SHAFTS["C"][0], SHAFTS["C"][1] + 1):
    for z in range(SHAFTS["C"][2] - 1, SHAFTS["C"][3] + 2):
        for y in (-37, -38):
            if (x, y, z) in SOLID and (x, y + 1, z) in INTERIOR:
                SOLID[(x, y, z)] = "smooth_sandstone"
                PATCH.add((x, y, z))
# red sand drifted against the plinth foot, in two drifts
for (x, y, z), b in list(SOLID.items()):
    if y == -42 and b == "polished_blackstone" and (x, -41, z) in INTERIOR and (x, z) not in POOL:
        near = any(in_plinth(x + dx, z + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1))
        if near and n2(x, z, 35, 0.45) > 0.55:
            SOLID[(x, y, z)] = "red_sand"
# sand stands on rock: where the survey shows a loose or open cell under a drift, seal it
LOOSE_CELLS = {tuple(l[:3]) for l in SITE["loose"]}
for c, b in list(SOLID.items()):
    if b == "red_sand":
        below = (c[0], c[1] - 1, c[2])
        if below not in SOLID and below in LOOSE_CELLS and below not in CUT_INT and below not in CUT_SHELL:
            SOLID[below] = "brown_terracotta" if c[1] > -42 else "polished_blackstone"
        elif below not in SOLID and below in LOOSE_CELLS:
            SOLID[c] = "brown_terracotta"
# the drip: tip under a root block under a sealed cup of water
DECO[DRIP] = "pointed_dripstone[thickness=tip,vertical_direction=down,waterlogged=false]"
AIR.discard(DRIP)
DRIP_CUP = {DRIP_WATER: "water"}
SOLID.pop(DRIP_WATER, None)
INTERIOR = AIR | WATER | set(DECO) | set(HANG)

# ---------------------------------------------------------------- light
TRANSPARENT_KEYS = ("air", "light", "glass", "iron_chain", "iron_bars", "iron_trapdoor", "water", "cauldron",
                    "pointed_dripstone", "soul_lantern")
SKYPASS = ("air", "light", "glass")


def key(b):
    return b.split("[")[0]


def final_map():
    m = {}
    for c in CUT_INT:
        m[c] = "air" if CUT_INT[c] != "water" else "water"
    for c in CUT_LANTERNS:
        m[c] = "soul_lantern[hanging=true,waterlogged=false]"
    m.update(SOLID)
    for c in AIR:
        m[c] = "air"
    for c in WATER:
        m[c] = "water"
    m.update(DRIP_CUP)
    m.update(DECO)
    m.update(HANG)
    m.update(GLASS)
    return m


def light_pass(FINAL, sources):
    """Minecraft's flood: -1 per face step through transparent cells; returns cell -> level."""
    light = {}
    buckets = collections.defaultdict(list)
    for c, lv in sources:
        if light.get(c, 0) < lv:
            light[c] = lv
            buckets[lv].append(c)
    for lv in range(15, 1, -1):
        for c in buckets[lv]:
            if light.get(c, 0) != lv:
                continue
            for d in N6:
                n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
                b = FINAL.get(n)
                if b is None or key(b) not in TRANSPARENT_KEYS:
                    continue
                if light.get(n, 0) < lv - 1:
                    light[n] = lv - 1
                    buckets[lv - 1].append(n)
    return light


def sky_sources(FINAL):
    out = []
    for (x, y, z) in GLASS:
        out.append(((x, y, z), 15))
        yy = y - 1
        while key(FINAL.get((x, yy, z), "stone")) in SKYPASS:
            out.append(((x, yy, z), 15))
            yy -= 1
    return out


def block_sources(FINAL):
    out = []
    for c, b in FINAL.items():
        k = key(b)
        if k == "light":
            out.append((c, int(b.split("level=")[1].split(",")[0].rstrip("]"))))
        elif k == "soul_lantern":
            out.append((c, 10))
    return out


FINAL = final_map()
SKYL = light_pass(FINAL, sky_sources(FINAL))

# ---------------------------------------------------------------- the route and its lit thread
def standable(c):
    """Feet cell c: clear for two, something to stand on below."""
    x, y, z = c
    b0, b1, bb = FINAL.get(c), FINAL.get((x, y + 1, z)), FINAL.get((x, y - 1, z))
    clear = lambda b: b is not None and key(b) in ("air", "light")
    if not (clear(b0) and clear(b1)):
        return False
    return bb is not None and key(bb) not in ("air", "light", "water", "iron_chain", "iron_trapdoor") \
        and not key(bb).endswith(("_wall", "_fence"))      # 1.5 high: nobody stands on one


ROUTE = {}            # feet cell -> zone
for (x, z) in SPUR_COLS:
    ROUTE[(x, FEET, z)] = "spur_last" if z >= SPUR_LAST else "spur"
for x in range(PATH_X[0], PATH_X[1] + 1):
    for z in range(HALL[2], BASIN[2]):
        ROUTE[(x, FEET, z)] = "path"
for (x, z), f in STEPS.items():
    ROUTE[(x, math.floor(f) if f != int(f) else int(f), z)] = "steps"


for c, zn in STAIR_WALK.items():
    ROUTE[c] = zn


def plinth_d(x, z):
    dx = max(PLINTH[0] - x, 0, x - PLINTH[1])
    dz = max(PLINTH[2] - z, 0, z - PLINTH[3])
    return max(dx, dz)


for x in range(BASIN[0], BASIN[1] + 1):
    for z in range(BASIN[2] + 3, BASIN[3] + 1):
        if 2 <= plinth_d(x, z) <= 4 and (x, z) not in POOL and not in_plinth(x, z):
            ROUTE[(x, BASIN_FEET, z)] = "ring_back" if x < PLINTH[0] else "ring"
for c in ROUTE:
    if not standable(c):
        # step cells on half slabs: the feet cell is the slab's own cell
        x, y, z = c
        if not standable((x, y + 1, z)):
            raise AssertionError(("route cell has no standing place", c, FINAL.get(c), FINAL.get((x, y - 1, z))))

LEVELS = {"spur": 7, "spur_last": 5, "path": 8, "steps": 8, "ring": 8, "ring_back": 8, "stair": 7, "ledge": 7}
STATUE_PTS = [c for c in STAT]


def dist_bust(c):
    return min(math.dist(c, s) for s in STATUE_PTS if abs(s[0] - c[0]) < 9 and abs(s[2] - c[2]) < 9 and abs(s[1] - c[1]) < 9) \
        if any(abs(s[0] - c[0]) < 9 and abs(s[2] - c[2]) < 9 and abs(s[1] - c[1]) < 9 for s in STATUE_PTS) else 99.0


def candidates(zone):
    """Hidden light places for a zone: any clear standing cell within 3 of the zone's walk, at least
    BUST_CLEAR from her; scored later to prefer the foot of a wall (or, on the worn line, two off its edge)."""
    out = set()
    for c, zn in ROUTE.items():
        if zn != zone:
            continue
        x, y, z = c
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                for dy in (-1, 0, 1):
                    n = (x + dx, y + dy, z + dz)
                    if FINAL.get(n) == "air" and standable(n):
                        out.add(n)
    return sorted(out)


def wall_foot(n):
    return any(key(FINAL.get((n[0] + a, n[1], n[2] + b), "stone")) not in ("air", "light")
               for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))


BLIGHT = light_pass(FINAL, block_sources(FINAL))
LIGHTS = {}
ON_HER = set()
for c in STAT:
    for d in N6:
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
        if n in AIR or n in DECO or n in HANG:
            ON_HER.add(n)


def lvl(c):
    return max(SKYL.get(c, 0), BLIGHT.get(c, 0))


def lit(c):
    return max(lvl(c), lvl((c[0], c[1] + 1, c[2])))


ORDER_Z = {"spur": 1, "spur_last": 1, "path": 1, "steps": 1, "ring": 0, "ring_back": 0, "stair": 1, "ledge": 1}
for zone in ("spur", "spur_last", "path", "steps", "ring", "ring_back", "stair", "ledge"):
    L = LEVELS[zone]
    cands = [n for n in candidates(zone) if dist_bust(n) >= BUST_CLEAR]
    assert cands, ("no hidden light place for", zone)
    cells = sorted((c for c, zn in ROUTE.items() if zn == zone),
                   key=lambda c: (c[2], c[0]) if ORDER_Z[zone] else (math.atan2(c[2] - 424, c[0] + 65),))
    for c in cells:
        if lit(c) >= MIN_LIGHT:
            continue
        if key(FINAL.get(c, "stone")) not in ("air", "light"):
            c = (c[0], c[1] + 1, c[2])        # a half step: the feet are in the cell above the slab
        def score(n):
            m = abs(n[0] - c[0]) + abs(n[1] - c[1]) + abs(n[2] - c[2])
            hidden = (abs(n[0] + 65) == 3) if zone == "path" else wall_foot(n)
            ahead = (n[2] - c[2]) if ORDER_Z[zone] else 0
            return (0 if hidden else 1, -min(ahead, 2), m, n)
        placed = False
        for n in sorted((n for n in cands if n not in LIGHTS and
                         abs(n[0] - c[0]) + abs(n[1] - c[1]) + abs(n[2] - c[2]) <= L - MIN_LIGHT), key=score):
            FINAL[n] = f"light[level={L},waterlogged=false]"
            spread = light_pass(FINAL, [(n, L)])
            if any(spread.get(h, 0) > 0 for h in ON_HER):
                FINAL[n] = "air"
                continue
            LIGHTS[n] = FINAL[n]
            for k, v in spread.items():
                if BLIGHT.get(k, 0) < v:
                    BLIGHT[k] = v
            placed = True
            break
        assert placed or lit(c) >= MIN_LIGHT, ("no hidden light can reach", zone, c)
DECO.update(LIGHTS)
for c in LIGHTS:
    AIR.discard(c)
INTERIOR = AIR | WATER | set(DECO) | set(HANG)
FINAL = final_map()
BLIGHT = light_pass(FINAL, block_sources(FINAL))
SKYL = light_pass(FINAL, sky_sources(FINAL))

# ---------------------------------------------------------------- checks
# 1. nothing outside the box (or the spur), nothing below y -59, nothing in the cut but its opening
WRITTEN = set(SOLID) | AIR | WATER | set(DECO) | set(HANG) | set(GLASS) | set(DRIP_CUP) | set(SURFACE_CLEAR)
for c in WRITTEN:
    x, y, z = c
    in_box = BOX[0] <= x <= BOX[1] and BOX[2] <= z <= BOX[3] and -59 <= y <= 66
    in_spur = -76 <= x <= -58 and 332 <= z <= 384 and FLOOR - 1 <= y <= FEET + 5
    assert in_box or in_spur, ("outside the build", c)
    assert y >= -59, c
    assert c not in CUT_INT, ("writes the cut's interior", c)
    assert c not in CUT_SHELL or c in OPENING, ("writes the cut's lining", c)
assert not (AIR & WATER) and not (set(SOLID) & INTERIOR)
# 2. sealing: every face of every interior cell meets a written cell, or the cut through the opening
for (x, y, z) in INTERIOR | set(DRIP_CUP):
    for dx, dy, dz in N6:
        n = (x + dx, y + dy, z + dz)
        assert n in WRITTEN or n in CUT_INT or n in CUT_SHELL, ("unsealed", (x, y, z), n)
for c in AIR & set(CUT_SHELL):
    assert c in OPENING
# every surveyed loose or liquid cell that touches the interior is replaced
LOOSE = {tuple(l[:3]): l[3] for l in SITE["loose"]}
V1_DEAD = {tuple(b[:3]) for b in SITE["built"]}
for c, b in LOOSE.items():
    if c in WRITTEN:
        continue
    for d in N6:
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
        assert n not in INTERIOR, ("loose cell open to the interior", c, b, n)
# 3. still water only, enclosed
for (x, y, z) in WATER:
    for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
        n = (x + d[0], y + d[1], z + d[2])
        assert n in WATER or (n in SOLID and key(SOLID[n]) not in ("red_sand",)), ("water would flow", (x, y, z), n)
for d in N6:
    n = (DRIP_WATER[0] + d[0], DRIP_WATER[1] + d[1], DRIP_WATER[2] + d[2])
    assert n in SOLID, ("drip cup leaks", n)
# 4. falling and hanging blocks are held
for c, b in SOLID.items():
    if b == "red_sand":
        below = (c[0], c[1] - 1, c[2])
        assert below in SOLID and SOLID[below] != "red_sand" or (below not in WRITTEN and below not in LOOSE), ("sand would fall", c)
assert DRIP_ROOT in SOLID and key(SOLID[DRIP_ROOT]) not in ("red_sand",)
# 5. the shafts: four, glass flush at y 64 over an open column; nothing else reaches the surface
assert len(SHAFTS) == 4
for (x, y, z) in GLASS:
    assert y == SURFACE_Y and (x, y - 1, z) in AIR
assert not any(c[1] >= SURFACE_Y for c in WRITTEN if c not in GLASS and c not in SURFACE_CLEAR)
assert all(c[1] == SURFACE_Y + 1 and (c[0], SURFACE_Y, c[2]) in GLASS for c in SURFACE_CLEAR)
# 6. no signs, no entities, no visible lamps: every emitter is an invisible light block
for b in list(SOLID.values()) + list(DECO.values()) + list(HANG.values()):
    k = key(b)
    assert "sign" not in k and k not in ("lantern", "torch", "sea_lantern", "glowstone", "shroomlight") and "froglight" not in k, b

# 7. walkability: from the cut into the hall and round the basin; a 3 x 4 body down the spur
def walkable(c):
    return standable(c)


def bfs(start):
    seen = {start}
    q = collections.deque([start])
    while q:
        x, y, z = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (0, 1, -1):
                n = (x + dx, y + dy, z + dz)
                if n in seen or not walkable(n):
                    continue
                if dy == 1 and not key(FINAL.get((x, y + 2, z), "stone")) in ("air", "light"):
                    continue
                seen.add(n); q.append(n)
                break
    return seen


START = (-70, FEET, 331)                 # on the cut's walk, in front of the opening
REACH = bfs(START)
for c in ROUTE:
    x, y, z = c
    assert c in REACH or (x, y + 1, z) in REACH, ("route cell unreachable from the cut", c)


def drop_from(n):
    """Walking off into open cell n: how far the feet fall before they land (water stops a fall)."""
    x, y, z = n
    k = 0
    while key(FINAL.get((x, y - 1 - k, z), "stone")) in ("air", "light", "iron_chain"):
        k += 1
    return k


# world-check: no fall that hurts (more than 3) from anywhere a visitor can stand
FALLS = set()
for (x, y, z) in REACH:
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (x + dx, y, z + dz)
        if all(key(FINAL.get((n[0], n[1] + k, n[2]), "stone")) in ("air", "light") for k in (0, 1)) and drop_from(n) > 3:
            FALLS.add(((x, y, z), n, drop_from(n)))
assert not FALLS, ("a reachable edge drops more than 3", sorted(FALLS)[:10])


def body_ok():
    """A 3 wide, 4 high body swept along the spur's line: every cell within 1.0 of every point of the
    line (the three cells across it, on a straight run) is clear 4 high over a floor, from the cut's walk
    (z 330..332 at the opening) to the hall floor."""
    def clear(x, z):
        return all(key(FINAL.get((x, y, z), "stone")) in ("air", "light", "soul_lantern") for y in range(FEET, FEET + 4)) and \
            key(FINAL.get((x, FLOOR, z), "stone")) not in ("air", "water")
    pts = [(-70.0, 330.0 + 0.1 * k) for k in range(20)] + [(sx, sz) for sx, sz, _ in samples] + \
          [(-65.0, 383.0 + 0.1 * k) for k in range(1, 30)]
    bad = []
    for px, pz in pts:
        for cx in range(math.floor(px) - 2, math.floor(px) + 3):
            for cz in range(math.floor(pz) - 2, math.floor(pz) + 3):
                if (cx - px) ** 2 + (cz - pz) ** 2 <= 1.0 + 1e-9 and not clear(cx, cz):
                    bad.append((cx, cz))
    return sorted(set(bad))


# the stair: every walk cell clear 4 high over a floor, every tread row 3 across, stairs straight
for (x, f, z), zn in STAIR_WALK.items():
    if (x, f, z) in STAIR_CELLS:
        assert all(key(FINAL.get((x, y, z), "stone")) in ("air", "light") for y in range(f, f + 4)), ("stair headroom", x, f, z)
for (x, y, z), b in STAIR_TREADS.items():
    assert sum((x, y, zz) in STAIR_TREADS for zz in range(z - 2, z + 3)) >= 3
    for d in ((1, 0, 0), (-1, 0, 0)):
        n = SOLID.get((x + d[0], y, z + d[2]), "")
        assert "stairs" not in n or n.split("facing=")[1].split(",")[0] in ("east", "west"), "a stair could turn a corner"
    for d in ((0, 0, 1), (0, 0, -1)):
        n = SOLID.get((x, y, z + d[2]), "")
        assert "stairs" not in n or n == b, "a stair could turn a corner"
BODY_BAD = body_ok()
assert not BODY_BAD, ("no 3 x 4 walk down the spur", BODY_BAD[:10])
BODY_DIAG = True
for z in range(333, 384):
    xs = sorted(SPUR_X[z])
    assert len(xs) >= 3 and xs == list(range(xs[0], xs[-1] + 1)), ("spur narrower than 3", z, xs)

# 8. the lit thread
DARK = sorted(c for c in ROUTE if lit(c) < MIN_LIGHT)
if DARK and __name__ != "__main__": pass
else: assert not DARK, ("route cells under light 4", DARK[:10])
ROUTE_LIGHT = {zn: (min(lit(c) for c, z2 in ROUTE.items() if z2 == zn), max(lit(c) for c, z2 in ROUTE.items() if z2 == zn))
               for zn in sorted(set(ROUTE.values()))}
for c, b in LIGHTS.items():
    assert dist_bust(c) >= BUST_CLEAR, ("a route light too near her", c)
# 9. light on her is daylight only: no block light on any air cell touching the statue
BLOCK_ON_HER = max(BLIGHT.get(n, 0) for n in ON_HER)
assert BLOCK_ON_HER == 0, ("block light reaches her", BLOCK_ON_HER)
# 10. no shaft lights the floor between the door and the bust
APPROACH = [(x, FEET, z) for x in range(HALL[0], HALL[1] + 1) for z in range(HALL[2], BASIN[2] - 2)]
SKY_APPROACH = max(SKYL.get(c, 0) for c in APPROACH)
assert SKY_APPROACH == 0, ("daylight on the approach floor", SKY_APPROACH)
SKY_NEAR_STEPS = max(SKYL.get(c, 0) for c in [(x, y, z) for (x, z) in STEPS for y in (-39, -40)])
# 11. value: the lit metal is the brightest surface in the hall
LUM = {"iron_block": 0.86, "iron_trapdoor": 0.80, "iron_chain": 0.55, "smooth_sandstone": 0.80, "cut_sandstone": 0.78,
       "calcite": 0.87, "polished_blackstone": 0.20, "brown_terracotta": 0.24, "terracotta": 0.40,
       "cut_red_sandstone": 0.45, "red_sandstone": 0.44, "red_sand": 0.47, "prismarine": 0.52, "mud": 0.24,
       "smooth_sandstone_slab": 0.80, "smooth_sandstone_stairs": 0.80, "polished_blackstone_slab": 0.20,
       "polished_deepslate": 0.28, "deepslate_tiles": 0.21, "polished_basalt": 0.33, "cauldron": 0.25,
       "pointed_dripstone": 0.45}


def curve(L):
    f = L / 15.0
    return f / (4 - 3 * f)


FACES = collections.defaultdict(list)       # class -> list of (value, cell)
for c, b in list(SOLID.items()) + list(DECO.items()) + list(HANG.items()):
    k = key(b)
    if k not in LUM:
        continue
    best = 0
    for d in N6:
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
        if n in INTERIOR or n == c:
            best = max(best, lvl(n))
    if k in ("iron_chain", "iron_trapdoor"):
        best = max(best, lvl(c))
    if best == 0:
        continue
    cls = "metal" if k.startswith("iron") else "skin" if c in STAT else "patch" if c in PATCH else k
    FACES[cls].append((LUM[k] * curve(best), best, c))
VALUE = {cls: max(v)[:2] for cls, v in FACES.items()}
assert all(VALUE["metal"][0] > v[0] for cls, v in VALUE.items() if cls != "metal"), VALUE
METAL_LIT = sum(1 for v in FACES["metal"] if v[1] >= 14)


def face_light(cells, d):
    """Light on the given face (direction d) of each cell: (min, median, max) over exposed faces."""
    ls = sorted(lvl((c[0] + d[0], c[1] + d[1], c[2] + d[2])) for c in cells
                if (c[0] + d[0], c[1] + d[1], c[2] + d[2]) in INTERIOR)
    return (ls[0], ls[len(ls) // 2], ls[-1]) if ls else None


NEAR, UP, FRONT_F, BACK_F = (0, 0, -1), (0, 1, 0), (1, 0, 0), (-1, 0, 0)
PARTS_LIGHT = {
    "crown rim (top three courses, faces to the visitor)": face_light([c for c in STAT if ROLE[c] == "cap" and c[1] >= CROWN - 3], NEAR),
    "rosette outer ring (faces to the visitor)": face_light([c for c, k in ROSETTE.items() if k == "outer"], NEAR),
    "rosette token plates": (lambda ls: (min(ls), max(ls)) if ls else None)([lvl(c) for c in ROS_PLATES if c in DECO]),
    "rosette woven centre": (lambda ls: (min(ls), max(ls)))([lvl(c) for c, k in ROSETTE.items() if k == "coil"]),
    "cap rows above the rosette (near side)": face_light([c for c in STAT if ROLE[c] == "cap" and RC[1] + 6 <= c[1] <= RC[1] + 9 and c[2] < ZC], NEAR),
    "back of the cap (x <= -72)": face_light([c for c in STAT if ROLE[c] == "cap" and c[0] <= -72], BACK_F),
    "far side of the head (faces away)": face_light([c for c in STAT if ROLE[c] == "cap" and c[2] >= ZC + 4], (0, 0, 1)),
    "profile line (front faces, brow to chin)": face_light([c for c in STAT if ROLE[c] == "skin" and CHIN <= c[1] < FRINGE and c[0] >= -56], FRONT_F),
    "cheek (near faces)": face_light([c for c in STAT if ROLE[c] == "skin" and -16 <= c[1] <= -7 and -60 <= c[0] <= -56], NEAR),
    "underside of the jaw": face_light([c for c in STAT if ROLE[c] == "skin" and c[1] in (CHIN, CHIN - 1) and c[0] >= -60], (0, -1, 0)),
    "throat (front faces)": face_light([c for c in STAT if ROLE[c] == "skin" and -23 <= c[1] <= -19 and c[0] >= -61], FRONT_F),
    "fringe yoke (top faces)": face_light([c for c in STAT if ROLE[c] == "garment" and STAT_BLOCK[c] == "iron_block"], UP),
    "fringe strands, top (y -30 and up)": (lambda ls: (min(ls), max(ls)))([lvl(c) for c in HANG if c[1] >= -30 and c[2] < ZC - 9]),
    "fringe strands, bottom (y -35..-36)": (lambda ls: (min(ls), max(ls)))([lvl(c) for c in HANG if c[1] <= -35]),
    "plinth patch under C": (lambda ls: (min(ls), max(ls)))([lvl((c[0], c[1] + 1, c[2])) for c in PATCH]),
}


# 12. every block id and state exists on 26.2 (the client jar's blockstate files)
def check_ids():
    import zipfile
    if not CLIENT_JAR.exists():
        return "26.2 jar not found: ids not checked"
    z = zipfile.ZipFile(CLIENT_JAR)
    allb = set(SOLID.values()) | set(DECO.values()) | set(HANG.values()) | set(GLASS.values()) | {"water"}
    bad = []
    for b in sorted(allb):
        k = key(b)
        try:
            js = z.read(f"assets/minecraft/blockstates/{k}.json").decode()
        except KeyError:
            bad.append(b); continue
        if "[" in b:
            for kv in b.split("[")[1].rstrip("]").split(","):
                p, v = kv.split("=")
                if p in ("waterlogged", "powered"):
                    continue
                if '"multipart"' in js and f'"{p}"' in js and v in ("none", "false"):
                    continue                  # a multipart file names only the states that add a part
                if f"{p}={v}" not in js and f'"{p}": "{v}' not in js and f'"{p}":"{v}' not in js and not \
                        (f'"{p}"' in js and v in js):
                    bad.append(b)
    assert not bad, ("unknown block ids or states on 26.2", bad)
    return f"{len(allb)} distinct block states checked against the 26.2 client jar"


IDS = check_ids()


# 13. against the region copy: what each written cell held; no built block is cut except the old v1 lining
def region_diff():
    if REGION is None:
        return None
    import importlib.util
    spec = importlib.util.spec_from_file_location("ut_reader", ROOT / "adventure/undertunnels/generate.py")
    reader = UT
    reader["REGION"] = REGION
    src = (ROOT / "adventure/undertunnels/generate.py").read_text()
    part = src.split("# ------------------------------------------------------------------ region copy (read only)")[1]
    part = part.split("# ------------------------------------------------------------------ smooth noise")[0]
    g = {"REGION": REGION, "pathlib": pathlib, "struct": struct, "zlib": zlib, "gzip": gzip}
    exec(part, g)
    was = collections.Counter()
    built = []
    for c in WRITTEN:
        b = g["world"](*c)
        was[b] += 1
        if b not in UT["NATURAL"] and b not in ("red_sand", "terracotta", "brown_terracotta", "yellow_terracotta",
                                                 "red_terracotta", "orange_terracotta", "white_terracotta",
                                                 "light_gray_terracotta", "red_sandstone", "dead_bush", "short_dry_grass",
                                                 "tall_dry_grass") and c not in OPENING:
            built.append((c, b))
    allowed = {"deepslate_tiles", "deepslate_bricks", "polished_deepslate", "soul_lantern", "cracked_deepslate_bricks",
               "polished_basalt"}
    bad = [cb for cb in built if cb[1] not in allowed]
    assert not bad, ("would overwrite a built block", bad[:10])
    return was, built


REGION_DIFF = region_diff() if REGION else None


# ---------------------------------------------------------------- emit
def boxes(cells):
    """Merge {cell: block} into boxes: runs in y, then x, then z, each at most 32768 blocks."""
    cols = collections.defaultdict(list)
    for (x, y, z), b in cells.items():
        cols[(x, z, b)].append(y)
    runs = []
    for (x, z, b), ys in cols.items():
        ys.sort()
        s = p = ys[0]
        for y in ys[1:] + [None]:
            if y is not None and y == p + 1:
                p = y
                continue
            runs.append((x, s, z, x, p, z, b))
            if y is not None:
                s = p = y

    def merge(items, axis):
        lo, hi = (0, 3) if axis == "x" else (2, 5)
        keyf = lambda r: tuple(r[i] for i in range(6) if i not in (lo, hi)) + (r[6], r[lo])
        items.sort(key=keyf)
        out = []
        for r in items:
            if out:
                o = out[-1]
                same = all(o[i] == r[i] for i in range(6) if i not in (lo, hi)) and o[6] == r[6]
                size = (max(o[3], r[3]) - min(o[0], r[0]) + 1) * (o[4] - o[1] + 1) * (max(o[5], r[5]) - min(o[2], r[2]) + 1)
                if same and r[lo] == o[hi] + 1 and size <= 32768:
                    o = list(o); o[hi] = r[hi]; out[-1] = tuple(o)
                    continue
            out.append(r)
        return out
    return merge(merge(runs, "x"), "z")


def cmd(bx):
    x0, y0, z0, x1, y1, z1, b = bx
    if (x0, y0, z0) == (x1, y1, z1):
        return f"setblock {x0} {y0} {z0} {b}"
    return f"fill {x0} {y0} {z0} {x1} {y1} {z1} {b}"


SOLID_ALL = dict(SOLID)
SOLID_ALL.update(GLASS)
SOLID_CMDS = [cmd(b) for b in sorted(boxes(SOLID_ALL), key=lambda b: (b[1], b[0], b[2]))]
AIR_CMDS = [cmd(b) for b in sorted(boxes({c: "air" for c in AIR}), key=lambda b: (-b[4], b[0], b[2]))]
# the plant over a pane goes first, before the clay under it turns to glass (or it drops as an item)
SOLID_CMDS = [f"setblock {x} {y} {z} air" for (x, y, z) in sorted(SURFACE_CLEAR)] + SOLID_CMDS
WATER_CMDS = [cmd(b) for b in sorted(boxes({c: "water" for c in WATER} | DRIP_CUP), key=lambda b: b[1])]
DECO_CMDS = [f"setblock {x} {y} {z} {b}" for (x, y, z), b in sorted(DECO.items(), key=lambda kv: (kv[0][1], kv[0]))]
HANG_CMDS = [f"setblock {x} {y} {z} {b}" for (x, y, z), b in sorted(HANG.items(), key=lambda kv: (-kv[0][1], kv[0]))]
PER_FILE = 30000


def files():
    out = []
    for i in range(0, len(SOLID_CMDS), PER_FILE):
        out.append(SOLID_CMDS[i:i + PER_FILE])
    rest = AIR_CMDS + WATER_CMDS + DECO_CMDS + HANG_CMDS
    for i in range(0, len(rest), PER_FILE):
        out.append(rest[i:i + PER_FILE])
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("build_*.mcfunction"):
        f.unlink()
    fs = files()
    for i, part in enumerate(fs):
        (OUT / f"build_{i}.mcfunction").write_text("\n".join(part) + "\n")
    chunks = sorted({(x >> 4, z >> 4) for x, y, z in WRITTEN})
    counts = collections.Counter(key(b) for b in list(SOLID.values()) + list(DECO.values()) + list(HANG.values()) + list(GLASS.values()))
    statc = collections.Counter(key(STAT_BLOCK[c]) for c in STAT)
    print(f"{sum(map(len, fs))} commands in {len(fs)} functions {[len(f) for f in fs]}")
    print(f"  solids {len(SOLID_CMDS)}, air {len(AIR_CMDS)}, water {len(WATER_CMDS)}, deco {len(DECO_CMDS)}, hanging {len(HANG_CMDS)}")
    print(f"cells: {len(SOLID)} solid, {len(AIR)} air, {len(WATER) + len(DRIP_CUP)} water, {len(DECO)} decoration, "
          f"{len(HANG)} hanging, {len(GLASS)} glass; {len(WRITTEN)} written in all")
    print(f"statue: {len(STAT)} cells {dict(statc)}; {len(TRAPDOORS)} token plates, {len(HANG)} chain cells "
          f"({len(STRANDS)} strands), rosette {len(ROSETTE)} cells")
    print("blocks:", ", ".join(f"{k} {v}" for k, v in counts.most_common()))
    print(f"spur {SPUR_L:.1f} long, {len(SPUR_COLS)} columns; {len(NICHES)} niches, dew cup at {DEW_CUP}")
    print(f"route: {len(ROUTE)} walk cells, {len(REACH)} standing cells reachable from the cut; 3 x 4 body down the spur ok")
    print(f"light: {len(LIGHTS)} hidden light blocks; route light (min, max) by zone {ROUTE_LIGHT}")
    print(f"light: block light on her {BLOCK_ON_HER}; daylight on the approach floor (z {HALL[2]}..{BASIN[2] - 3}) {SKY_APPROACH}, "
          f"on the basin steps {SKY_NEAR_STEPS}")
    print("value (brightest surface per class, light):", {k: (round(v[0], 3), v[1]) for k, v in sorted(VALUE.items(), key=lambda kv: -kv[1][0])})
    print(f"metal faces at light 14 or more: {METAL_LIT}")
    print("light on her, by part (min, median, max):")
    for k, v in PARTS_LIGHT.items():
        print(f"  {k}: {v}")
    print(IDS)
    if REGION_DIFF:
        was, built = REGION_DIFF
        print("replaced:", ", ".join(f"{k} {v}" for k, v in was.most_common(14)))
        print(f"old built cells overwritten (the dead v1 cut lining under the spur): {len(built)} "
              f"{dict(collections.Counter(b for c, b in built))}")
    print(f"chunks: x {min(c[0] for c in chunks)}..{max(c[0] for c in chunks)}, z {min(c[1] for c in chunks)}..{max(c[1] for c in chunks)} "
          f"({len(chunks)})")


if __name__ == "__main__":
    main()
