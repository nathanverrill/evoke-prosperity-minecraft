"""The Aquarium (2026-11-04): writes cavern:aquarium/build_N.

One great room cut inside a body of still water (adventure/aquarium/BRIEF.md),
glass on every side, a shrine at the centre over a spring. The brief's datum
maps to the world as x = -5 + E, z = 410 + S, y = -58 + H (feet on the room
floor are H0, y -58).

Compressed to fit the rock: bedrock lies at y -64 and nothing is written below
y -59, so the room floor is y -58 (the floor block y -59 is the bottom of the
build) and the fixed north door (x 44..46, z 410, feet y -38) is H20, not the
brief's H25. The terrace spiral therefore drops 20, not 25: the threshold
terrace at H20, seven plates at H17.5 .. H2.5 (each 270/7 degrees of arc)
and the last flight, eight drops of 2.5 in all, each a run of five bottom
slabs so the walk never needs a jump. The lens is 16 deep (y -8..7, the
brief's 18) so that the top shell stays at y 8. Everything else holds the
brief's metres: room 79 x 74 x 46 inside the glass (x 6..84, z 421..494,
y -58..-13), water band 9 to 10 deep on all four sides, lid y -12..-9 with
the oculus 30 x 24 glazed at its top and three stepped reveals under it,
shrine base 25 x 18 x 6, crest H30 on the north, crown 10 across.

Plan: ribs of deepslate (horizontal tool strokes) at 8 centres on the north
and south walls and 7 / 8 on the west and east (the brief's 7.5), 1 thick,
3 into the water and 1 into the room (2 at the foot), glass between and at
the four corners. The north door opens into a submerged tube that curves 8
east across the north band (one 3-cell glass slit at eye height on its east
side, a bell beyond it) and comes through the glass at x 52..54 onto the
east end of the threshold terrace, under its roof plate. Walk west in the
shade, turn south at x 45 onto the balcony: the shrine on axis. The spiral
runs west, south and east round the shrine (radius 22..32 from x 45.5,
z 458.0), plates on two tree columns each; the last flight runs inward on
the east axis to the court. Round the base to its south opening, into the
sanctum (dark oak to H5, the spring in polished deepslate, its slot lit
amber under water), out south to the glass walk, round, and back up.

Materials (five, by value): dark rock = deepslate / polished deepslate;
glass = glass; sand stone = smooth and cut sandstone and their slabs;
satin pale-gold metal = gold block, raw gold block in its shadows; oiled
dark wood = dark oak planks and stairs. Accent: ochre froglight, the amber
line under the inner parapet copings, along the threshold, at the foot of
the base and in the spring's slot. Beyond the glass only living things:
coral (tube, bubble, a little brain), kelp, seagrass, sea pickles, a sea
lantern buried in each bay's reef, faint amethyst and sculk on the stepped
back rock, and bells (sea lantern or pearlescent froglight cores in cyan,
light blue or a few pink stained glass caps, pane threads): 34 gathered in
the lens over the oculus, 18 in the band (one beyond the slit), at most
three lights to a bay.
The key: invisible light blocks (light[level=11..13]) hung off the north
leaf's upper face, so the crest is the lightest thing in the room and the
leaves fall dark fast below it; a loose net of weaker ones (level 7..9)
two above the court. No fixture shows; light is never under 4 on the walk
(checked against a block-light flood fill).

Keeps clear of: everything outside x -5..95, z 410..505, y -59..8. The tunnel
(adventure/undertunnels, keeper's way) stops at z 409; this writes the door
cells at z 410 and the tube inside the box. All water is source blocks,
enclosed: every water cell's neighbours are water, solid or waterlogged
(asserted). Every cell of the box is written, so every surveyed liquid and
gravel cell inside is replaced and the outer face of the box is one solid
shell. Passes: solids (build_0..), then all air in one function, then all
water in one function, then decoration bottom-up and hanging top-down. Run
them in order with chunks x -1..5, z 25..31 force-loaded:
    /function cavern:aquarium/build_0 .. build_N
then the creatures: /function cavern:aquarium/life (it runs life_clear first,
so a rerun does not double them). Entities are the one exception to the
build's no-entity habit: capped at N_LIFE (48: 22 tropical fish, 10 cod,
3 salmon, 13 glow squid), each in a water cell with water on every side,
none in the room's air, all PersistenceRequired and tagged aquarium_life;
cavern:aquarium/life_clear sends exactly those into the void. No
axolotls: they hunt the fish. Then protect it: yawp region `aquarium` over
the box.

Ambient (no tick or load tag is touched): cavern:aquarium/start makes the
aq_pulse score and schedules cavern:aquarium/ambient, which reschedules
itself every 2 s. Each run puts a few white_ash motes round each player in
the box (thicker near the floor: the haze) and steps a 90-step phase; over
the last 30 steps (one minute in three) the invisible light blocks over the
oculus glass and on the crest rise and fall a few levels (pulse_N, only on
the steps where a level changes, each setblock guarded by `execute if block
.. minecraft:light`, so water is never touched). cavern:aquarium/stop clears
the schedule and sets the resting levels back.

The court is a field of bottom slabs half a block up with the 1.25 m grid
(every 5 blocks) left as grooves at floor level. The tube's slit is three
cells of the east wall on its straight start (x 47, z 411..413); the tube is
lit by its own two amber points and the slit's bell (light 9 or more). Not
built: the moving net (the court's net of light blocks is held still) and
the 8 m silhouette (only an entity could carry it; skipped). Inputs:
adventure/aquarium/site.json (survey.py).
"""
import json, math, random, pathlib, collections, zlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "server/datapacks/cavern/data/cavern/function/aquarium"
SITE = json.loads((pathlib.Path(__file__).parent / "site.json").read_text())

X0, X1, Z0, Z1, YB, YT = -5, 95, 410, 505, -59, 8
F = -58                                   # feet on the room floor, H0
RX0, RX1, RZ0, RZ1, RY1 = 6, 84, 421, 494, -13   # room air inside the glass
GX0, GX1, GZ0, GZ1 = 5, 85, 420, 495            # the glass lines
LID0, LID1 = -12, -9
WTOP = 7                                  # top water layer of the lens
CX, CZ = 45.5, 458.0                      # shrine centre (continuous)
XRIBS = list(range(9, 82, 8))             # north and south walls
ZRIBS = [424, 431, 439, 446, 454, 461, 469, 476, 484, 491]   # west and east walls
DOOR_X = (44, 45, 46)
TUBE_END = 53                             # tube centre where it meets the glass
TH0, NPLATE = 21.0, 7
SPAN = 270.0 / NPLATE
R_IN, R_OUT, R_STAIR = 22.0, 32.5, 26.0
HU0 = 40                                  # threshold surface in half blocks (H20)
OCULUS = (15.0, 12.0)
AMBER_INNER, AMBER_OUTER = 2, 4           # lit thread spacing on parapets
SEAT_EVERY = 11
N_LENS_BELLS, N_BAND_BELLS, N_PINK = 34, 14, 3
N_AMETHYST = 40
LANTERN = "sea_lantern"
AMBER = "ochre_froglight"

rng = random.Random(4100)


def n2(a, b, k, f=0.13):
    return (math.sin(a * f + k * 1.7 + b * f * 0.37) * 0.5
            + math.sin(b * f * 1.13 - a * f * 0.41 + k * 2.3) * 0.5)


def h01(*a):
    """Seeded hash in 0..1, stable across processes (str hashes are salted)."""
    return random.Random(zlib.crc32(repr(a).encode())).random()


def polar(x, z):
    dx, dz = x + 0.5 - CX, z + 0.5 - CZ
    return math.hypot(dx, dz), math.degrees(math.atan2(-dx, -dz)) % 360


def hu_y(hu):
    """Cell holding the walking surface for a height in half blocks above the floor."""
    return F - 1 + (hu + 1) // 2


def in_room(x, z):
    return RX0 <= x <= RX1 and RZ0 <= z <= RZ1


BLK = {}            # cell -> block ("air", "water" or a block)
DECO = {}           # placed after the water, bottom-up
HANG = {}           # placed last, top-down

# ---------------------------------------------------------------- the volume
for x in range(X0, X1 + 1):
    for z in range(Z0, Z1 + 1):
        edge = x in (X0, X1) or z in (Z0, Z1)
        foot = GX0 <= x <= GX1 and GZ0 <= z <= GZ1
        glass_line = foot and (x in (GX0, GX1) or z in (GZ0, GZ1))
        for y in range(YB, YT + 1):
            c = (x, y, z)
            if edge or y in (YB, YT):
                BLK[c] = "SHELL"
            elif foot and y <= RY1:
                BLK[c] = "glass" if glass_line else "air"
            elif foot and y <= LID1:
                BLK[c] = "LID"
            else:
                BLK[c] = "water"

# ---------------------------------------------------------------- ribs
RIB = set()
for rx in XRIBS:
    for zg, s in ((GZ0, 1), (GZ1, -1)):
        for y in range(F, LID1 + 1):
            for k in range(-3, 3):
                z = zg + s * k
                if k > 0 and (y > RY1 or k > (2 if y <= -50 else 1)):
                    continue
                RIB.add((rx, y, z))
for rz in ZRIBS:
    for xg, s in ((GX0, 1), (GX1, -1)):
        for y in range(F, LID1 + 1):
            for k in range(-3, 3):
                x = xg + s * k
                if k > 0 and (y > RY1 or k > (2 if y <= -50 else 1)):
                    continue
                RIB.add((x, y, rz))
for c in RIB:
    if BLK[c] in ("water", "glass", "air", "LID"):
        axis = "z" if c[0] in XRIBS and (c[2] <= GZ0 + 2 or c[2] >= GZ1 - 2) else "x"
        BLK[c] = f"deepslate[axis={axis}]"

# ---------------------------------------------------------------- the tube
def tube_cx(z):
    t = min(1.0, max(0.0, (z - 413.6) / 5.9))
    return 45.5 + (TUBE_END + 0.5 - 45.5) * (t * t * (3 - 2 * t))


CURVE = [(tube_cx(410 + i * 0.05), 410 + i * 0.05) for i in range(int(11.0 / 0.05) + 1)]
TUBE = set()
for x in range(40, 60):
    for z in range(Z0, GZ0 + 1):
        d = min(math.hypot(x + 0.5 - px, z + 0.5 - pz) for px, pz in CURVE)
        if z == Z0 and x in DOOR_X or z > Z0 and d <= 1.45:
            TUBE.add((x, z))
assert {(x, z) for x, z in TUBE if z == GZ0} == {(52, GZ0), (53, GZ0), (54, GZ0)}, sorted(TUBE)
TUBE_AIR = {(x, y, z) for x, z in TUBE for y in range(-38, -34)}
for c in TUBE_AIR:
    BLK[c] = "air"
for (x, y, z) in TUBE_AIR:
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        n = (x + d[0], y + d[1], z + d[2])
        if n in TUBE_AIR or BLK.get(n) != "water":
            continue
        BLK[n] = "polished_deepslate" if d[1] == -1 else "deepslate[axis=z]"
for z in (412, 417):
    xw = min(x for x, zz in TUBE if zz == z) - 1
    BLK[(xw, -38, z)] = "ochre_froglight"
SLIT = []                                 # straight: three cells of the east wall on the tube's straight start
for z in (411, 412, 413):
    xe = max(x for x, zz in TUBE if zz == z) + 1
    assert xe == 47, (z, xe)
    BLK[(xe, -37, z)] = "glass"
    SLIT.append((xe, -37, z))

# ---------------------------------------------------------------- the spiral
SP = {}             # (x, z) -> walking surface, half blocks above the floor
PART = {}           # (x, z) -> "thr", plate index, "flight"
TH_END = TH0 + 270.0
for x in range(RX0, RX1 + 1):
    for z in range(RZ0, RZ1 + 1):
        r, th = polar(x, z)
        strip = 35 <= x <= 55 and 421 <= z <= 428
        balcony = 40 <= x <= 50 and 429 <= z <= 435
        ring = R_IN <= r < R_OUT
        if strip or balcony or ring and th < TH0 and x <= 39:
            SP[(x, z)], PART[(x, z)] = HU0, "thr"
            continue
        if ring and TH0 <= th < TH_END:
            k = int((th - TH0) // SPAN) + 1
            hu = HU0 - 5 * k
            d = math.radians(th - (TH0 + (k - 1) * SPAN)) * 29.5
            if r >= R_STAIR and d < 5:
                hu = HU0 - 5 * (k - 1) - 1 - int(d)
            SP[(x, z)], PART[(x, z)] = hu, k
            continue
        if 18.0 <= r < R_IN and math.cos(math.radians(th - 270)) > 0 and abs(r * math.sin(math.radians(th - 270))) <= 3.0:
            SP[(x, z)], PART[(x, z)] = int(r - 17.0), "flight"
for c in [c for c in SP if (c[0], hu_y(SP[c]), c[1]) in RIB or (c[0], hu_y(SP[c]) + 1, c[1]) in RIB]:
    del SP[c]


def neighbour_surface(n):
    if n in SP:
        return SP[n]
    if in_room(*n) and (n[0], F, n[1]) not in RIB:
        return 0
    return None


PARAPET = {}        # (x, z) -> "inner" | "outer" | "end" | "cheek" | "edge"
for (x, z), hu in SP.items():
    drops = []
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (x + dx, z + dz)
        hn = neighbour_surface(n)
        if hn is None:
            continue
        if hn < hu - 1:
            drops.append(n)
    if not drops:
        continue
    r, th = polar(x, z)
    part = PART[(x, z)]
    if part == "flight":
        kind = "cheek"
    elif part == "thr":
        kind = "inner" if z == 435 else "edge"
    elif any(n in SP and SP[n] < hu - 1 and PART[n] != part for n in drops) and r < R_STAIR:
        kind = "end"
    elif any(n in SP for n in drops) and r >= R_IN + 1 and r < R_OUT - 1:
        kind = "cheek"
    else:
        kind = "inner" if r < 27 else "outer"
    PARAPET[(x, z)] = kind

STAND = {}          # (x, z) -> hu of a walkable spiral column
CUT, SMOOTH = "cut_sandstone", "smooth_sandstone"


def plate_column(x, z, hu, parapet):
    ys = hu_y(hu)
    cells = {}
    if parapet:
        if hu % 2 == 0:
            cells[(x, ys, z)] = "cut_sandstone_slab[type=top]"
            cells[(x, ys + 1, z)] = CUT
            cells[(x, ys + 2, z)] = "smooth_sandstone_slab[type=bottom]"
        else:
            cells[(x, ys - 1, z)] = "cut_sandstone_slab[type=top]"
            cells[(x, ys, z)] = CUT
            cells[(x, ys + 1, z)] = SMOOTH
    else:
        if hu % 2 == 0:
            cells[(x, ys, z)] = CUT
        else:
            cells[(x, ys, z)] = "smooth_sandstone_slab[type=bottom]"
            if ys - 1 >= F:
                cells[(x, ys - 1, z)] = CUT
    return cells


PLATE_CELLS = {}
PLATE_BOTTOM = {}
for (x, z), hu in SP.items():
    cells = plate_column(x, z, hu, (x, z) in PARAPET)
    if PART[(x, z)] == "flight":
        lo = min(c[1] for c in cells)
        for y in range(F, lo):
            cells[(x, y, z)] = CUT
    PLATE_CELLS.update(cells)
    PLATE_BOTTOM[(x, z)] = min(c[1] for c in cells)
    if (x, z) not in PARAPET:
        STAND[(x, z)] = hu
for c, b in PLATE_CELLS.items():
    BLK[c] = b

# the threshold's roof plate, H24, reaching 8 from the north glass
for x in range(35, 56):
    for z in range(421, 429):
        c = (x, -34, z)
        if BLK[c] == "air":
            BLK[c] = "cut_sandstone_slab[type=top]" if z == 428 or x in (35, 55) else CUT


# the amber line and the seats, in arc order along each parapet run
def parapet_cells(kind):
    out = collections.defaultdict(list)
    for (x, z), k in PARAPET.items():
        if k == kind:
            r, th = polar(x, z)
            out[PART[(x, z)]].append((th if PART[(x, z)] != "thr" else x, x, z))
    for v in out.values():
        v.sort()
    return out


def body_cell(x, z):
    hu = SP[(x, z)]
    ys = hu_y(hu)
    return (x, ys + 1, z) if hu % 2 == 0 else (x, ys, z)


def card_out(x, z):
    dx, dz = x + 0.5 - CX, z + 0.5 - CZ
    if abs(dx) > abs(dz):
        return "east" if dx > 0 else "west"
    return "south" if dz > 0 else "north"


AMBER_CELLS, SEATS = [c for c, b in BLK.items() if b == AMBER], []
for kind, every in (("inner", AMBER_INNER), ("outer", AMBER_OUTER), ("edge", AMBER_INNER), ("end", 4), ("cheek", 3)):
    for part, run in parapet_cells(kind).items():
        for i, (_, x, z) in enumerate(run):
            if kind == "inner" and part not in ("flight", "thr") and i % SEAT_EVERY in (5, 6) and 3 < i < len(run) - 3:
                hu = SP[(x, z)]
                ys = hu_y(hu)
                seat = (x, ys + 1, z)
                DECO[seat] = f"dark_oak_stairs[facing={card_out(x, z)},half=bottom,waterlogged=false]"
                if hu % 2 == 0:
                    BLK[(x, ys + 2, z)] = "air"
                SEATS.append(seat)
                continue
            if i % every == every // 2 and not (part == "thr" and kind == "inner" and abs(x - 45) <= 2):
                c = body_cell(x, z)                   # (nothing lit on the axis of the first read)
                BLK[c] = AMBER
                AMBER_CELLS.append(c)

# tree columns: a 1-block stem flaring to a 5-wide disc under the plate
COLUMNS = []
for k in range(1, NPLATE + 1):
    for f in (0.25, 0.75):
        th = math.radians(TH0 + (k - 1 + f) * SPAN)
        COLUMNS.append((CX - 27 * math.sin(th), CZ - 27 * math.cos(th)))
COLUMNS += [(45.5, 432.5), (37.5, 431.5), (53.5, 425.5)]
for px, pz in COLUMNS:
    ax, az = math.floor(px), math.floor(pz)
    for x in range(ax - 3, ax + 4):
        for z in range(az - 3, az + 4):
            if (x, z) not in SP:
                continue
            d = math.hypot(x - ax, z - az)
            bottom = PLATE_BOTTOM[(x, z)]
            height = bottom - F
            flare = max(2.0, min(7.0, 0.4 * height))
            for y in range(F, bottom):
                below = bottom - y
                if below <= 1:
                    rad = 2.5
                else:
                    rad = 0.5 + 2.0 * max(0.0, 1 - (below - 1) / flare) ** 2
                if d <= rad and BLK[(x, y, z)] == "air":
                    BLK[(x, y, z)] = SMOOTH

# ---------------------------------------------------------------- the shrine
BASE = (33, 57, 449, 466)
BASE_TOP = -53                            # top course; the base top is H6


def in_oval(x, z):
    return ((x + 0.5 - CX) / 8.0) ** 2 + ((z + 0.5 - CZ) / 6.0) ** 2 <= 1.0


SANCTUM = set()
for x in range(BASE[0], BASE[1] + 1):
    for z in range(BASE[2], BASE[3] + 1):
        oval = in_oval(x, z)
        passage = x in (44, 45, 46) and z >= 459 and not oval
        for y in range(F, BASE_TOP + 1):
            c = (x, y, z)
            if oval:
                if y == F:
                    BLK[c] = SMOOTH
                else:
                    BLK[c] = "air"
                    SANCTUM.add((x, z))
            elif passage:
                if z >= 465:
                    BLK[c] = "air" if y <= -55 else (SMOOTH if y == BASE_TOP else CUT)
                elif z == 464:
                    BLK[c] = ("smooth_sandstone_slab[type=bottom]" if y == F else
                              "air" if y <= -54 else SMOOTH)
                else:
                    BLK[c] = CUT if y == F else "air" if y <= -54 else SMOOTH
            else:
                BLK[c] = SMOOTH if y == BASE_TOP else CUT
# the plinth at the base's foot: a slab ledge, the amber line in the base behind it
for x in range(BASE[0] - 1, BASE[1] + 2):
    for z in range(BASE[2] - 1, BASE[3] + 2):
        if BASE[0] <= x <= BASE[1] and BASE[2] <= z <= BASE[3]:
            continue
        if x in (44, 45, 46) and z == BASE[3] + 1:
            continue
        BLK[(x, F, z)] = "smooth_sandstone_slab[type=bottom]"
        per = (x - BASE[0]) if z in (BASE[2] - 1, BASE[3] + 1) else (z - BASE[2])
        if per % 4 == 2:
            ix = min(max(x, BASE[0]), BASE[1])
            iz = min(max(z, BASE[2]), BASE[3])
            if (ix, F, iz) != (x, F, z) and BLK[(ix, F, iz)] == CUT and not (ix in (44, 45, 46) and iz >= 464):
                BLK[(ix, F, iz)] = AMBER
                AMBER_CELLS.append((ix, F, iz))

# the court: a slab field half a block up, the 1.25 m grid scored in it as
# grooves every 5 blocks (4 units), quiet, the same stone
COURT = set()
for x in range(RX0, RX1 + 1):
    for z in range(RZ0, RZ1 + 1):
        r, th = polar(x, z)
        if r >= 17.5 or (x, z) in SP or BASE[0] - 1 <= x <= BASE[1] + 1 and BASE[2] - 1 <= z <= BASE[3] + 1:
            continue
        if BLK[(x, F, z)] != "air" or BLK[(x, F + 1, z)] != "air":
            continue
        if (x - 45) % 5 == 0 or (z - 458) % 5 == 0:
            continue
        BLK[(x, F, z)] = "cut_sandstone_slab[type=bottom]"
        COURT.add((x, z))

# the lining: dark oak to H5 on every face of the sanctum, seats against it
LINING = set()
for (x, z) in SANCTUM:
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (x + dx, z + dz)
        if n in SANCTUM or n[0] in (44, 45, 46) and n[1] >= 459:
            continue
        for y in range(-57, BASE_TOP):
            LINING.add((n[0], y, n[1]))
for c in LINING:
    DECO[c] = "dark_oak_planks"
for ang in (20, 60, 100, 140, 220, 260, 300, 340):
    a = math.radians(ang)
    best = None
    for (x, z) in SANCTUM:
        ux, uz = math.sin(a), -math.cos(a)
        dx, dz = x + 0.5 - CX, z + 0.5 - CZ
        along = dx * ux + dz * uz
        if abs(dx * uz - dz * ux) > 0.6:
            continue
        nxt = (x + (1 if ux > 0.7 else -1 if ux < -0.7 else 0), z + (1 if uz > 0.7 else -1 if uz < -0.7 else 0))
        if nxt in SANCTUM:
            continue
        if best is None or along > best[0]:
            best = (along, x, z)
    if best:
        _, x, z = best
        dx, dz = x + 0.5 - CX, z + 0.5 - CZ
        f = ("east" if dx > 0 else "west") if abs(dx) > abs(dz) else ("south" if dz > 0 else "north")
        DECO[(x, -57, z)] = f"dark_oak_stairs[facing={f},half=bottom,waterlogged=false]"
        SEATS.append((x, -57, z))

# the spring: a brimming basin of polished deepslate, a slot round it lit amber under water
SPRING_WATER = set()
for (x, z) in list(SANCTUM):
    r = math.hypot(x + 0.5 - CX, z + 0.5 - CZ)
    if r < 1.6:
        BLK[(x, -57, z)] = "water"; BLK[(x, F, z)] = "polished_deepslate"
        SPRING_WATER.add((x, -57, z))
    elif r < 2.55:
        BLK[(x, -57, z)] = "polished_deepslate"; BLK[(x, F, z)] = "polished_deepslate"
    elif r < 3.55:
        BLK[(x, F, z)] = "water"
        SPRING_WATER.add((x, F, z))
        a = math.degrees(math.atan2(x + 0.5 - CX, z + 0.5 - CZ)) % 360
        if int(a // 30) % 2 == 0:
            BLK[(x, YB, z)] = AMBER
            AMBER_CELLS.append((x, YB, z))
        else:
            BLK[(x, YB, z)] = "polished_deepslate"

# the shell: three taut leaves, crest H30 on the north, open crown 10 across
LEAVES = [(0.0, 66.0, 30.0, 19.0, 2.2), (115.0, 76.0, 22.0, 16.0, 1.9), (245.0, 76.0, 23.5, 16.5, 1.9)]
TWIST, R_TOP, LAP = 34.0, 5.6, 2.4
CREST_OFF = (-28.0, 34.0, 34.0)            # each leaf's point, toward its trailing edge: the turn


def r_oval(phi):
    ux, uz = math.sin(math.radians(phi)), -math.cos(math.radians(phi))
    return 1.0 / math.sqrt((ux / 8.0) ** 2 + (uz / 6.0) ** 2)


def wrap(a):
    return (a + 180) % 360 - 180


def leaf_top(i, rel):
    """Top edge of leaf i: rising slowly from its tucked lead edge to a point near
    its trailing edge, then falling fast to the lap, like a fin turning."""
    c, half, top_mid, top_edge, bulge = LEAVES[i]
    p = CREST_OFF[i]
    if rel <= p:
        return top_edge + (top_mid - top_edge) * ((rel + half) / (p + half)) ** 1.6
    return top_mid - (top_mid - top_edge) * ((rel - p) / (half - p)) ** 0.75


def leaf_at(i, h, phi):
    """Target radius of leaf i at height h (m above floor) and bearing phi, or None."""
    c, half, top_mid, top_edge, bulge = LEAVES[i]
    t = (h - 6.0) / (top_mid - 6.0)
    for _ in range(3):
        rel = wrap(phi - (c + TWIST * max(0.0, t)))
        if abs(rel) > half:
            return None
        top = leaf_top(i, rel)
        t = (h - 6.0) / (top - 6.0)
    if not 0.0 <= t <= 1.0:
        return None
    u = (rel + half) / (2 * half)
    flare = 1.2 * max(0.0, (t - 0.8) / 0.2) ** 2          # the lip turns out at the crown
    return ((1 - t) * (r_oval(phi) + 0.5) + t * R_TOP + bulge * math.sin(math.pi * t) + LAP * u + flare, t, u)


SHELL_METAL = {}
LEAF_CELLS = [{}, {}, {}]                 # per leaf: cell -> (target radius, t, u)
for x in range(26, 66):
    for z in range(440, 477):
        dx, dz = x + 0.5 - CX, z + 0.5 - CZ
        rho = math.hypot(dx, dz)
        phi = math.degrees(math.atan2(dx, -dz)) % 360
        for y in range(BASE_TOP + 1, -26):
            h = y + 0.5 - F
            for i in range(3):
                v = leaf_at(i, h, phi)
                if not v:
                    continue
                v2 = leaf_at(i, h + 0.5, phi) or leaf_at(i, h - 0.5, phi)
                slope = abs(v2[0] - v[0]) * 2 if v2 else 0.0
                thin = 1.0 - 0.2 * max(0.0, (v[1] - 0.75) / 0.25)    # the tips taper
                if abs(rho - v[0]) <= 0.62 * thin * math.sqrt(1 + slope * slope):
                    LEAF_CELLS[i][(x, y, z)] = (v[0], v[1], v[2])
# open laps: where two leaves touch, the inner one gives way, leaving a dark seam
OWNER = {}
for i, cells in enumerate(LEAF_CELLS):
    for c, v in cells.items():
        if c not in OWNER or v[0] > LEAF_CELLS[OWNER[c]][c][0]:
            OWNER[c] = i
DROP = set()
for c, i in OWNER.items():
    for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
        n = (c[0] + d[0], c[1], c[2] + d[2])
        j = OWNER.get(n)
        if j is not None and j != i and LEAF_CELLS[j][n][0] > LEAF_CELLS[i][c][0] + 0.8 \
                and c[1] > BASE_TOP + 2:
            DROP.add(c)
for c in DROP:
    del OWNER[c]
# refine (Pearl's hand smoothing): drop spurs with one face neighbour or none, twice
for _ in range(1):
    spur = [c for c in OWNER if sum((c[0] + d[0], c[1] + d[1], c[2] + d[2]) in OWNER for d in
                                    ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))) == 0]
    for c in spur:
        del OWNER[c]
for c, i in OWNER.items():
    tgt, t, u = LEAF_CELLS[i][c]
    lit = t + 0.08 * n2(c[0] * 0.2, c[1], i, 0.25) - (0.35 if u < 0.12 else 0.0)
    SHELL_METAL[c] = "gold_block" if lit > 0.3 else "raw_gold_block"
for c, b in SHELL_METAL.items():
    if BLK[c] == "air":
        BLK[c] = b
# The key: invisible light blocks hung where the oval's light would fall, so
# the crest takes it and it falls off fast down the leaves; and a loose net
# of weaker ones over the court (the caustic net, held still). No fixture shows.
KEY = []
for rel, lv in ((-28.0, 13), (-48.0, 12), (-4.0, 11)):
    top = leaf_top(0, rel)
    for dh, lv2 in ((-1.5, lv), (-6.0, lv - 3)):
        h = top + dh
        t = (h - 6) / (top - 6)
        phi = (LEAVES[0][0] + rel + TWIST * t) % 360
        target = leaf_at(0, h, phi)[0] + 2.2
        x = math.floor(CX + target * math.sin(math.radians(phi)))
        z = math.floor(CZ - target * math.cos(math.radians(phi)))
        y = math.floor(F + h)
        if BLK[(x, y, z)] == "air":
            DECO[(x, y, z)] = f"light[level={lv2},waterlogged=false]"
            KEY.append((x, y, z))
NET = []
for i in range(60):
    if len(NET) >= 14:
        break
    a_ = rng.uniform(0, 2 * math.pi); r_ = rng.uniform(13.5, 20.0)
    x = math.floor(CX + r_ * math.sin(a_)); z = math.floor(CZ - r_ * math.cos(a_))
    c = (x, F + 2, z)
    if BLK.get(c) == "air" and (x, z) not in SP and all(abs(x - n[0]) + abs(z - n[2]) >= 7 for n in NET):
        DECO[c] = f"light[level={rng.choice([7, 8, 9])},waterlogged=false]"
        NET.append(c)

# ---------------------------------------------------------------- the lid and the oculus
def oc(x, z, grow):
    a, b = OCULUS[0] + grow, OCULUS[1] + grow
    return ((x + 0.5 - CX) / a) ** 2 + ((z + 0.5 - CZ) / b) ** 2 <= 1.0


OCULUS_GLASS = set()
for x in range(GX0 + 1, GX1):
    for z in range(GZ0 + 1, GZ1):
        if oc(x, z, 0.0):
            BLK[(x, LID1, z)] = "glass"
            OCULUS_GLASS.add((x, LID1, z))
        for y, g in ((-10, 1.5), (-11, 3.0), (-12, 4.5)):
            if oc(x, z, g):
                BLK[(x, y, z)] = "air"
N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
for c in [c for c, b in BLK.items() if b == "LID"]:
    reveal = any(BLK.get((c[0] + d[0], c[1] + d[1], c[2] + d[2])) == "air" for d in N6)
    BLK[c] = "polished_deepslate" if reveal else "deepslate[axis=x]"

# ---------------------------------------------------------------- the back rock, stepped
def band_depth(x, z):
    """Distance from the nearest glass line outward into the band (1 = touching glass), or 0."""
    if GX0 <= x <= GX1 and GZ0 <= z <= GZ1:
        return 0
    dx = GX0 - x if x < GX0 else x - GX1 if x > GX1 else 0
    dz = GZ0 - z if z < GZ0 else z - GZ1 if z > GZ1 else 0
    return max(dx, dz)


RELIEF = set()
for x in range(X0 + 1, X1):
    for z in range(Z0 + 1, Z1):
        bd = min(x - X0, X1 - x, z - Z0, Z1 - z)        # 1 = against the back shell
        if bd > 3:
            continue
        u = z if (x - X0 <= 3 or X1 - x <= 3) else x
        for y in range(F, WTOP + 1):
            step = (y - F) // 4
            depth = max(0, min(3, round(1.3 + 1.5 * n2(u * 0.55 + step * 7.3, step * 2.1, 3, 0.35))))
            if y > LID1:
                depth = max(0, depth - 1)
            if 46 <= x <= 58 and z <= 416 and -42 <= y <= -32:
                depth = 0                         # the slit's view stays open water
            if bd <= depth and BLK[(x, y, z)] == "water":
                BLK[(x, y, z)] = "deepslate" if n2(u, y, 5, 0.3) > -0.4 else "cobbled_deepslate"
                RELIEF.add((x, y, z))

# ---------------------------------------------------------------- floors and the shell
for c, b in list(BLK.items()):
    if b != "SHELL":
        continue
    x, y, z = c
    if y == YB:
        if in_room(x, z):
            gd = min(x - RX0, RX1 - x, z - RZ0, RZ1 - z)
            BLK[c] = "packed_mud" if gd == 0 and n2(x + z, 0, 9, 0.45) > 0.55 else SMOOTH
        elif GX0 <= x <= GX1 and GZ0 <= z <= GZ1:
            BLK[c] = "polished_deepslate"
        else:
            BLK[c] = "deepslate"
    else:
        BLK[c] = "deepslate"

# sculk on the back rock's ledges, blotched; amethyst points, few
SCULK = set()
for c in sorted(RELIEF):
    x, y, z = c
    above = (x, y + 1, z)
    if BLK.get(above) == "water" and n2(x * 0.7 + z * 0.3, y, 11, 0.4) > 0.55:
        BLK[c] = "sculk"
        SCULK.add(c)
FACE = {(1, 0, 0): "east", (-1, 0, 0): "west", (0, 1, 0): "up", (0, -1, 0): "down", (0, 0, 1): "south", (0, 0, -1): "north"}
cand = []
for c in sorted(RELIEF | SCULK):
    for d in ((0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
        if BLK.get(n) == "water" and n not in DECO:
            cand.append((n, FACE[d]))
            break
rng.shuffle(cand)
AMETHYST = []
for n, f in cand:
    if len(AMETHYST) >= N_AMETHYST:
        break
    if any(abs(n[0] - a[0]) + abs(n[1] - a[1]) + abs(n[2] - a[2]) < 9 for a in AMETHYST):
        continue
    AMETHYST.append(n)
    kind = "amethyst_cluster" if h01("am", *n) < 0.45 else "large_amethyst_bud"
    DECO[n] = f"{kind}[facing={f},waterlogged=true]"


# ---------------------------------------------------------------- bays, reef, kelp, seagrass
def bays():
    """Each bay beyond the glass: (wall, along-range, outward unit, glass coordinate)."""
    out = []
    for wall, ribs, lo, hi in (("n", XRIBS, GX0 + 1, GX1 - 1), ("s", XRIBS, GX0 + 1, GX1 - 1),
                               ("w", ZRIBS, GZ0 + 1, GZ1 - 1), ("e", ZRIBS, GZ0 + 1, GZ1 - 1)):
        edges = [lo - 1] + ribs + [hi + 1]
        for a, b in zip(edges, edges[1:]):
            out.append((wall, a + 1, b - 1))
    return out


def band_cell(wall, along, depth, y):
    if wall == "n":
        return (along, y, GZ0 - depth)
    if wall == "s":
        return (along, y, GZ1 + depth)
    if wall == "w":
        return (GX0 - depth, y, along)
    return (GX1 + depth, y, along)


BAYS = bays()
REEF_LIGHTS, KELP = [], []
CORAL = [("tube", 0.62), ("bubble", 0.9), ("brain", 1.0)]


def coral_kind(c):
    v = 0.5 + 0.5 * n2(c[0] * 1.3 + c[1] * 0.7, c[2] * 1.3, 21, 0.45)
    for k, p in CORAL:
        if v < p:
            return k
    return "tube"


for bi, (wall, a, b) in enumerate(BAYS):
    mid = (a + b) / 2
    # reef: low mounds against the glass foot, mostly one block, a few two
    reef = []
    for along in range(a, b + 1):
        for depth in range(1, 5):
            v = 1.0 - abs(along - mid) / max(1.5, (b - a) / 2 + 0.5) - (depth - 1) / 3.0 + 0.45 * n2(along, depth, bi, 0.8)
            hgt = 0 if v < 0.4 else 1 if v < 0.85 else 2
            for k in range(hgt):
                c = band_cell(wall, along, depth, F + k)
                if BLK.get(c) == "water":
                    reef.append(c)
    reefset = set(reef)
    for c in reef:
        DECO[c] = f"{coral_kind(c)}_coral_block"
    # one light buried in the reef, facing the glass
    front = [c for c in reef if band_depth(c[0], c[2]) <= 2 and c[1] <= F + 1]
    if front:
        c = sorted(front, key=lambda c: (abs((c[0] if wall in "ns" else c[2]) - mid), c[1]))[0]
        DECO[c] = LANTERN
        REEF_LIGHTS.append(c)
    # fans and plants on top; a few pickles
    tops = [c for c in reef if (c[0], c[1] + 1, c[2]) not in reefset and BLK.get((c[0], c[1] + 1, c[2])) == "water"]
    rng.shuffle(tops)
    for i, c in enumerate(tops):
        t = (c[0], c[1] + 1, c[2])
        if i == 0 and wall in "we" and bi % 3 == 0 or i == 0 and wall in "ns" and bi % 4 == 1:
            DECO[t] = f"sea_pickle[pickles={rng.choice([2, 3])},waterlogged=true]"
            REEF_LIGHTS.append(t)
        elif h01("fan", *t) < 0.75:
            k = coral_kind(c)
            DECO[t] = f"{k}_coral_fan[waterlogged=true]" if h01("ft", *t) < 0.6 else f"{k}_coral[waterlogged=true]"
    # kelp in every second bay: two or three stalks swaying toward the lens
    if bi % 2 == 0:
        for s in range(rng.choice([2, 3])):
            for _ in range(20):
                along = rng.randint(a, b)
                depth = rng.randint(4, 7)
                base = band_cell(wall, along, depth, F)
                top = rng.randint(-34, -15)
                col = [(base[0], y, base[2]) for y in range(F, top + 1)]
                if all(BLK.get(c) == "water" and c not in DECO for c in col) and \
                        all(abs(base[0] - k[0]) + abs(base[2] - k[2]) > 1 for k in KELP):
                    for c in col[:-1]:
                        DECO[c] = "kelp_plant"
                    DECO[col[-1]] = "kelp[age=25]"
                    KELP.append(base)
                    break
    # seagrass between
    for along in range(a, b + 1):
        for depth in range(2, 9):
            c = band_cell(wall, along, depth, F)
            if BLK.get(c) != "water" or c in DECO or BLK.get((c[0], c[1] - 1, c[2])) in ("water", None):
                continue
            v = n2(along * 0.8, depth, 17 + bi, 0.5)
            if v > 0.45:
                up = (c[0], c[1] + 1, c[2])
                if v > 0.75 and BLK.get(up) == "water" and up not in DECO:
                    DECO[c] = "tall_seagrass[half=lower]"
                    DECO[up] = "tall_seagrass[half=upper]"
                else:
                    DECO[c] = "seagrass"

# ---------------------------------------------------------------- bells
BELLS = []          # (core cell, kind)


def free_water(c):
    return BLK.get(c) == "water" and c not in DECO and c not in HANG


def bell(x, y, z, kind):
    """Place a bell; returns False (placing nothing) if any cell is taken."""
    if kind == "pink":
        cells = {(x, y, z): "pearlescent_froglight", (x, y + 1, z): "pink_stained_glass"}
        threads = [((x, y - 1, z), 2)]
    elif kind == "small":
        cells = {(x, y, z): LANTERN, (x, y + 1, z): "light_blue_stained_glass"}
        threads = [((x, y - 1, z), rng.randint(2, 4))]
    else:
        cells = {(x, y, z): LANTERN, (x, y + 1, z): "light_blue_stained_glass"}
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cells[(x + dx, y, z + dz)] = "cyan_stained_glass"
        threads = [((x + dx, y - 1, z + dz), rng.randint(3, 7)) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))
                   if h01("th", x, z, dx, dz) < 0.6]
    th_cells = {}
    pane = "light_blue_stained_glass_pane" if kind != "pink" else "pink_stained_glass_pane"
    for (tx, ty, tz), ln in threads:
        for k in range(ln):
            th_cells[(tx, ty - k, tz)] = f"{pane}[waterlogged=true]"
    ring = set()
    for (cx, cy, cz) in list(cells) + list(th_cells):
        for d in N6 + ((1, 0, 1), (1, 0, -1), (-1, 0, 1), (-1, 0, -1)):
            ring.add((cx + d[0], cy + d[1], cz + d[2]))
    if not all(free_water(c) for c in list(cells) + list(th_cells) + list(ring - set(cells) - set(th_cells))):
        return False
    for c, b in cells.items():
        BLK[c] = b
    HANG.update(th_cells)
    BELLS.append(((x, y, z), kind))
    return True


def far_from_bells(c, d):
    return all(max(abs(c[0] - b[0][0]), abs(c[1] - b[0][1]), abs(c[2] - b[0][2])) >= d for b in BELLS)


# the lens: the gathering, densest over the oculus
tries = 0
while sum(1 for b in BELLS if b[0][1] > LID1) < N_LENS_BELLS and tries < 20000:
    tries += 1
    if rng.random() < 0.65:
        x = round(CX + rng.gauss(0, 9.0)); z = round(CZ + rng.gauss(0, 7.5))
    else:
        x = rng.randint(X0 + 3, X1 - 3); z = rng.randint(Z0 + 3, Z1 - 3)
    y = rng.randint(LID1 + 3, WTOP - 2)
    if not far_from_bells((x, y, z), 5):
        continue
    bell(x, y, z, "medium" if rng.random() < 0.45 else "small")
# the band: one bell to a bay at most, a few pink near the glass
used_bays = set()
tries = 0
while sum(1 for b in BELLS if b[0][1] <= LID1) < N_BAND_BELLS + N_PINK and tries < 20000:
    tries += 1
    bi = rng.randrange(len(BAYS))
    if bi in used_bays:
        continue
    wall, a, b = BAYS[bi]
    npink = sum(1 for b_ in BELLS if b_[1] == "pink")
    kind = "pink" if npink < N_PINK and rng.random() < 0.3 else ("medium" if rng.random() < 0.4 else "small")
    depth = rng.randint(1, 2) if kind == "pink" else rng.randint(3, 6)
    y = rng.randint(F + 8, RY1 - 3)
    c = band_cell(wall, rng.randint(a, b), depth, y)
    if not far_from_bells(c, 6):
        continue
    if bell(*c, kind):
        used_bays.add(bi)
# the bell beyond the tube's slit
sx, sy, sz = SLIT[1]
SLIT_BELL = None
for ddx in range(3, 9):
    for ddz in (0, 1, 2, 3):
        for ddy in (0, 1, -1, 2):
            if SLIT_BELL is None and bell(sx + ddx, sy + ddy, sz + ddz, "small"):
                SLIT_BELL = (sx + ddx, sy + ddy, sz + ddz)
assert SLIT_BELL, SLIT

# ---------------------------------------------------------------- the swell (cavern:aquarium/ambient)
# Waterlogged invisible light blocks just over the oculus glass, and the
# crest's key lights, are raised a few levels for a minute in every three and
# let down again by the ambient loop. Placed here at their resting level.
PULSE_LENS = []
for x in range(GX0 + 1, GX1):
    for z in range(GZ0 + 1, GZ1):
        c = (x, LID1 + 1, z)
        if len(PULSE_LENS) < 8 and oc(x, z, -4.0) and (x - 45) % 6 == 3 and (z - 458) % 6 == 3 and free_water(c):
            DECO[c] = "light[level=9,waterlogged=true]"
            PULSE_LENS.append(c)
PERIOD, SWELL, STEP_T = 90, 30, "2s"      # 90 steps of 2 s: three minutes, the last minute a swell


def pulse_levels(k):
    o = math.sin(math.pi * (k - (PERIOD - SWELL)) / SWELL) if k >= PERIOD - SWELL else 0.0
    out = {c: 9 + round(5 * o) for c in PULSE_LENS}
    for c in KEY:
        base = int(DECO[c].split("level=")[1].split(",")[0])
        out[c] = min(15, base + round(2 * o))
    return out


def pulse_cmds(levels):
    cmds = []
    for (x, y, z), lv in sorted(levels.items()):
        wl = "true" if (x, y, z) in PULSE_LENS else "false"
        cmds.append(f"execute if block {x} {y} {z} minecraft:light run setblock {x} {y} {z} "
                    f"minecraft:light[level={lv},waterlogged={wl}]")
    return cmds


PULSE_FUNCS = {}
prev = pulse_levels(PERIOD - 1)
for k in range(PERIOD):
    cur = pulse_levels(k)
    ch = {c: v for c, v in cur.items() if prev[c] != v}
    if ch:
        PULSE_FUNCS[k] = pulse_cmds(ch)
    prev = cur
BOXSEL = f"@a[x={X0},y={YB},z={Z0},dx={X1 - X0},dy={YT - YB},dz={Z1 - Z0},gamemode=!spectator]"
AMBIENT_CMDS = [
    "# haze: a few motes round each player in the box, thicker near the floor",
    f"execute as {BOXSEL} at @s run particle minecraft:white_ash ~ ~1 ~ 7 3 7 0 4",
    f"execute as {BOXSEL} at @s positioned ~ {F + 1} ~ run particle minecraft:white_ash ~ ~ ~ 7 0.6 7 0 5",
    "# the swell of the gathering above",
    "scoreboard players add #phase aq_pulse 1",
    f"execute if score #phase aq_pulse matches {PERIOD}.. run scoreboard players set #phase aq_pulse 0",
] + [f"execute if score #phase aq_pulse matches {k} run function cavern:aquarium/pulse_{k}" for k in sorted(PULSE_FUNCS)] + [
    f"schedule function cavern:aquarium/ambient {STEP_T} replace",
]
START_CMDS = ["scoreboard objectives add aq_pulse dummy",
              "scoreboard players set #phase aq_pulse 0",
              f"schedule function cavern:aquarium/ambient {STEP_T} replace"]
STOP_CMDS = ["schedule clear cavern:aquarium/ambient",
             "scoreboard players set #phase aq_pulse 0"] + pulse_cmds(pulse_levels(0))

# ---------------------------------------------------------------- the living (entities, the one exception)
# The build otherwise places no entities. These are capped: N_LIFE in all,
# every one in a water cell with water round it, none in the room's air,
# all PersistenceRequired and tagged aquarium_life so life_clear removes
# exactly them. Tropical fish Variant packs size | pattern << 8 |
# base colour << 16 | pattern colour << 24 (cool colours only, two magenta).
LIFE_TAG = "aquarium_life"
FISH_VARIANTS = [(0, 0, 9, 0), (0, 1, 11, 3), (0, 3, 3, 0), (1, 0, 9, 11), (1, 1, 15, 9), (1, 2, 7, 3),
                 (0, 4, 10, 9), (1, 3, 11, 0), (0, 5, 0, 9), (1, 4, 3, 11), (1, 5, 8, 9), (0, 2, 9, 10)]
MAGENTA_VARIANTS = [(0, 1, 2, 0), (1, 0, 10, 2)]
LIFE_PLAN = [  # (entity, count, region)
    ("tropical_fish", 22, "reef"), ("cod", 10, "band"), ("salmon", 3, "band"),
    ("glow_squid", 9, "lens"), ("glow_squid", 4, "band_high"),
]
N_LIFE = sum(n for _, n, _ in LIFE_PLAN)
lrng = random.Random(4117)


def roomy_water(c):
    return all(BLK.get((c[0] + d[0], c[1] + d[1], c[2] + d[2])) == "water" and
               (c[0] + d[0], c[1] + d[1], c[2] + d[2]) not in DECO and
               (c[0] + d[0], c[1] + d[1], c[2] + d[2]) not in HANG for d in ((0, 0, 0),) + N6)


def life_region(name):
    out = []
    for (x, y, z), b in BLK.items():
        if b != "water":
            continue
        bd = band_depth(x, z)
        if name == "reef" and 1 <= bd <= 5 and F + 1 <= y <= F + 10:
            out.append((x, y, z))
        elif name == "band" and 2 <= bd <= 8 and F + 6 <= y <= RY1 - 4:
            out.append((x, y, z))
        elif name == "band_high" and 2 <= bd <= 8 and -30 <= y <= RY1 - 2:
            out.append((x, y, z))
        elif name == "lens" and y >= LID1 + 2 and oc(x, z, 6.0):
            out.append((x, y, z))
    return sorted(out)


LIFE = []
for ent, count, region in LIFE_PLAN:
    pool = [c for c in life_region(region) if roomy_water(c)]
    lrng.shuffle(pool)
    placed = []
    for dmin in (14, 11, 8, 6, 4):
        for c in pool:
            if len(placed) >= count:
                break
            if all(max(abs(c[0] - p[0]), abs(c[2] - p[2])) + abs(c[1] - p[1]) // 2 >= dmin for p in placed + [l[1] for l in LIFE]):
                placed.append(c)
        if len(placed) >= count:
            break
    assert len(placed) == count, (ent, region, len(placed))
    for c in placed:
        LIFE.append((ent, c))
nmag = 0
LIFE_CMDS = ["function cavern:aquarium/life_clear"]
for ent, (x, y, z) in LIFE:
    nbt = f"PersistenceRequired:1b,Tags:[\"{LIFE_TAG}\"]"
    if ent == "tropical_fish":
        near_glass = band_depth(x, z) <= 2
        if near_glass and nmag < len(MAGENTA_VARIANTS):
            v = MAGENTA_VARIANTS[nmag]; nmag += 1
        else:
            v = FISH_VARIANTS[lrng.randrange(len(FISH_VARIANTS))]
        nbt = f"Variant:{v[0] | v[1] << 8 | v[2] << 16 | v[3] << 24}," + nbt
    LIFE_CMDS.append(f"summon minecraft:{ent} {x}.5 {y}.2 {z}.5 {{{nbt}}}")
CLEAR_CMDS = [f"execute as @e[tag={LIFE_TAG}] at @s run tp @s ~ -200 ~"]

# ---------------------------------------------------------------- checks
FINAL = dict(BLK)
FINAL.update(DECO)
FINAL.update(HANG)
for c, b in FINAL.items():
    assert b not in ("SHELL", "LID"), c
    assert X0 <= c[0] <= X1 and Z0 <= c[2] <= Z1 and YB <= c[1] <= YT, c
assert not {tuple(c) for c in SITE["bedrock"]} & set(FINAL)


WATER = {c for c, b in BLK.items() if b == "water"}
AIR = {c for c, b in BLK.items() if b == "air"}
for c in WATER:
    for d in N6[:2] + N6[3:]:                     # sideways and down: where water would flow
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
        nb = FINAL.get(n)
        assert nb is not None and nb != "air", ("water would flow", c, n, nb)
for c in AIR:
    for d in N6:
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
        if n not in FINAL:
            assert c[2] == Z0 and c[0] in DOOR_X and -38 <= c[1] <= -35, ("air at the edge", c)
for c, b in list(DECO.items()) + list(HANG.items()):
    if "waterlogged=true" in b or b.startswith(("kelp", "seagrass", "tall_seagrass", "sea_pickle")) or "coral" in b:
        assert BLK[c] == "water", ("wet decoration out of water", c, b)
# gravel and liquids just outside the box only ever meet the shell or the door
LOOSE = {tuple(l[:3]): l[3] for l in SITE["loose"]}
OUTSIDE_DOOR = []
for c, b in LOOSE.items():
    if c in FINAL:
        continue
    for d in N6:
        n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
        if n in FINAL and FINAL[n] in ("air", "water"):
            OUTSIDE_DOOR.append((c, b))
assert all(c[2] == Z0 - 1 for c, b in OUTSIDE_DOOR), OUTSIDE_DOOR


# ---------------------------------------------------------------- light
EMIT = {"sea_lantern": 15, "ochre_froglight": 15, "pearlescent_froglight": 15, "amethyst_cluster": 5,
        "large_amethyst_bud": 4}
TRANSP = ("air", "light[", "water", "glass", "pane", "slab", "stairs", "kelp", "seagrass", "coral[", "coral_fan",
          "sea_pickle", "amethyst", "lichen")


def emission(b):
    k = b.split("[")[0]
    if k == "light":
        return int(b.split("level=")[1].split(",")[0].rstrip("]"))
    if k == "sea_pickle":
        return 3 + 3 * int(b.split("pickles=")[1][0])
    return EMIT.get(k, 0)


def transparent(b):
    return any(t in b for t in TRANSP) and not b.endswith("_block") or b in ("glass",) or "stained_glass" in b


def compute_light():
    light = {}
    buckets = collections.defaultdict(list)
    for c, b in FINAL.items():
        e = emission(b)
        if e:
            light[c] = e
            buckets[e].append(c)
    for lv in range(15, 1, -1):
        for c in buckets[lv]:
            if light.get(c, 0) != lv:
                continue
            for d in N6:
                n = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
                b = FINAL.get(n)
                if b is None or not transparent(b):
                    continue
                if light.get(n, 0) < lv - 1:
                    light[n] = lv - 1
                    buckets[lv - 1].append(n)
    return light


LIGHT = compute_light()


# ---------------------------------------------------------------- walkability
def collider(b):
    if b is None:
        return True
    if b in ("air",):
        return False
    return True


def support_top(b, y):
    """Top of a block one can stand on, in blocks, or None."""
    if b is None or b in ("air", "water") or "waterlogged=true" in b or b.startswith(("kelp", "seagrass", "tall_seagrass")):
        return None
    if "slab[type=bottom]" in b:
        return y + 0.5
    if "pane" in b:
        return None
    return y + 1.0


COLS = collections.defaultdict(list)          # (x, z) -> list of hu where one can stand
WALK_XZ = {(x, z) for x in range(RX0 - 1, RX1 + 2) for z in range(Z0, RZ1 + 2)}
for (x, z) in WALK_XZ:
    for y in range(YB, RY1 + 1):
        b = FINAL.get((x, y, z))
        top = support_top(b, y)
        if top is None:
            continue
        if top == y + 0.5:
            need = [(x, y + 1, z), (x, y + 2, z)]
        else:
            need = [(x, y + 1, z), (x, y + 2, z)]
        if all(FINAL.get(n) == "air" or FINAL.get(n, "").startswith("light[") for n in need):
            COLS[(x, z)].append(round(2 * (top - F)))


def bfs(start, goals=()):
    seen = {start: None}
    q = collections.deque([start])
    while q:
        c = q.popleft()
        x, z, hu = c
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for hn in COLS.get((x + dx, z + dz), ()):
                if abs(hn - hu) <= 1:
                    n = (x + dx, z + dz, hn)
                    if n not in seen:
                        seen[n] = c
                        q.append(n)
    return seen


def path(seen, goal):
    if goal not in seen:
        return None
    out, c = [], goal
    while c:
        out.append(c)
        c = seen[c]
    return out[::-1]


def node(x, z, hu=None):
    hs = COLS.get((x, z), [])
    if hu is None:
        return (x, z, min(hs)) if hs else None
    return (x, z, hu) if hu in hs else None


DOOR = (45, Z0, 40)
SEEN = bfs(DOOR)
WAYPOINTS = {
    "release": node(45, 433, 40),
    "plate 4": None,
    "flight foot": node(62, 457),
    "spring": node(45, 453, 2),
    "glass walk west": node(8, 458, 0),
    "glass walk south": node(45, 492, 0),
    "glass walk east": node(82, 458, 0),
    "glass walk south-west": node(8, 492, 0),
    "glass walk north-west": node(8, 423, 0),
    "glass walk north-east": node(82, 423, 0),
    "glass walk south-east": node(82, 492, 0),
}
mid4 = math.radians(TH0 + 3.5 * SPAN)
p4 = (math.floor(CX - 24.5 * math.sin(mid4)), math.floor(CZ - 24.5 * math.cos(mid4)))
WAYPOINTS["plate 4"] = node(p4[0], p4[1], HU0 - 20)
for k, v in WAYPOINTS.items():
    assert v is not None, ("waypoint has no standing place", k)
    assert v in SEEN, ("unreachable from the door", k, v)
ROUTE = []
order = ["release", "plate 4", "flight foot", "spring", "glass walk south", "glass walk south-west", "glass walk west",
         "glass walk north-west", "glass walk north-east", "glass walk east", "glass walk south-east", "glass walk south"]
prev = DOOR
LEGS = {}
for k in order:
    s = bfs(prev)
    p = path(s, WAYPOINTS[k])
    assert p, k
    LEGS[k] = len(p)
    ROUTE += p
    prev = WAYPOINTS[k]
back = path(bfs(prev), DOOR)
LEGS["back to the door"] = len(back)
ROUTE += back


def feet_light(n):
    x, z, hu = n
    y = F + hu // 2
    return max(LIGHT.get((x, y, z), 0), LIGHT.get((x, y + 1, z), 0))


ROUTE_MIN = min(feet_light(n) for n in ROUTE)
SPIRAL_NODES = [n for n in SEEN if SP.get((n[0], n[1])) == n[2]]
SPIRAL_MIN = min(feet_light(n) for n in SPIRAL_NODES)
GLASS_WALK = [n for n in SEEN if n[2] == 0 and in_room(n[0], n[1]) and
              min(n[0] - RX0, RX1 - n[0], n[1] - RZ0, RZ1 - n[1]) <= 2]
GLASS_MIN = min(feet_light(n) for n in GLASS_WALK)
DARK = sorted({n for n in ROUTE if feet_light(n) < 4})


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
        key = lambda r: tuple(r[i] for i in range(6) if i not in (lo, hi)) + (r[6], r[lo])
        items.sort(key=key)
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


SOLID = {c: b for c, b in BLK.items() if b not in ("air", "water")}
SOLID_CMDS = [cmd(b) for b in sorted(boxes(SOLID), key=lambda b: (b[1], b[0], b[2]))]
AIR_CMDS = [cmd(b) for b in sorted(boxes({c: "air" for c in AIR}), key=lambda b: -b[4])]
WATER_CMDS = [cmd(b) for b in sorted(boxes({c: "water" for c in WATER}), key=lambda b: b[1])]
DECO_CMDS = [cmd(b) for b in sorted(boxes(DECO), key=lambda b: (b[1], b[0], b[2]))]
HANG_CMDS = [f"setblock {x} {y} {z} {b}" for (x, y, z), b in sorted(HANG.items(), key=lambda kv: -kv[0][1])]
PER_FILE = 30000
assert len(AIR_CMDS) <= PER_FILE and len(WATER_CMDS) <= PER_FILE, (len(AIR_CMDS), len(WATER_CMDS))


def chunks_of(cmds):
    return [cmds[i:i + PER_FILE] for i in range(0, len(cmds), PER_FILE)] or [[]]


FILES = chunks_of(SOLID_CMDS) + [AIR_CMDS, WATER_CMDS] + chunks_of(DECO_CMDS + HANG_CMDS)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("build_*.mcfunction"):
        f.unlink()
    for i, part in enumerate(FILES):
        (OUT / f"build_{i}.mcfunction").write_text("\n".join(part) + "\n")
    for f in OUT.glob("pulse_*.mcfunction"):
        f.unlink()
    for k, cmds in PULSE_FUNCS.items():
        (OUT / f"pulse_{k}.mcfunction").write_text("\n".join(cmds) + "\n")
    (OUT / "ambient.mcfunction").write_text("\n".join(AMBIENT_CMDS) + "\n")
    (OUT / "start.mcfunction").write_text("\n".join(START_CMDS) + "\n")
    (OUT / "stop.mcfunction").write_text("\n".join(STOP_CMDS) + "\n")
    print(f"ambient: {len(AMBIENT_CMDS)} lines every {STEP_T}; {len(PULSE_FUNCS)} pulse steps, "
          f"{max(map(len, PULSE_FUNCS.values()))} setblocks at most; {len(PULSE_LENS)} lens lights, {len(KEY)} key lights")
    (OUT / "life.mcfunction").write_text("\n".join(LIFE_CMDS) + "\n")
    (OUT / "life_clear.mcfunction").write_text("\n".join(CLEAR_CMDS) + "\n")
    counts = collections.Counter(b.split("[")[0] for b in FINAL.values())
    print(f"{sum(map(len, FILES))} commands in {len(FILES)} functions {[len(f) for f in FILES]}")
    print(f"  solids {len(SOLID_CMDS)}, air {len(AIR_CMDS)}, water {len(WATER_CMDS)}, deco {len(DECO_CMDS)}, hanging {len(HANG_CMDS)}")
    print(f"cells: {len(SOLID)} solid, {len(AIR)} air, {len(WATER)} water, {len(DECO)} decoration, {len(HANG)} hanging")
    print("blocks:", ", ".join(f"{k} {v}" for k, v in counts.most_common()))
    print(f"bells {len(BELLS)} ({collections.Counter(k for _, k in BELLS)}), lens {sum(1 for b in BELLS if b[0][1] > LID1)}; "
          f"reef lights {len(REEF_LIGHTS)}, kelp {len(KELP)}, amethyst {len(AMETHYST)}, amber {len(AMBER_CELLS)}, seats {len(SEATS)}")
    print(f"walk: {len(SEEN)} standing places reachable from the door; legs {LEGS}")
    print(f"light: route min {ROUTE_MIN}, spiral min {SPIRAL_MIN}, glass walk min {GLASS_MIN}; {len(DARK)} route cells under 4")
    chunks = sorted({(x >> 4, z >> 4) for x, y, z in FINAL})
    print(f"chunks x {min(c[0] for c in chunks)}..{max(c[0] for c in chunks)}, z {min(c[1] for c in chunks)}..{max(c[1] for c in chunks)} ({len(chunks)})")
    print(f"life: {N_LIFE} entities {dict(collections.Counter(e for e, _ in LIFE))}; {len(LIFE_CMDS)} + {len(CLEAR_CMDS)} commands")
    per_bay = []
    for wall, a_, b_ in BAYS:
        cells = {band_cell(wall, al, d, y) for al in range(a_, b_ + 1) for d in range(1, 10) for y in range(F, RY1 + 1)}
        per_bay.append(sum(1 for c in cells if FINAL.get(c, "").split("[")[0] in ("sea_lantern", "pearlescent_froglight", "sea_pickle")))
    print(f"lights per bay (lanterns, froglights, pickles): max {max(per_bay)}, {collections.Counter(per_bay)}")
    if OUTSIDE_DOOR:
        print("loose cells outside the door (the tunnel's to seal):", OUTSIDE_DOOR)


if __name__ == "__main__":
    main()
