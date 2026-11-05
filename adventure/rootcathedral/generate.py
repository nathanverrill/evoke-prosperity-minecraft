"""The Root Cathedral (2026-11-04, airier rework): writes cavern:rootcathedral/build_N.

A grove far above has sent its roots down through the rock to water, and
where they found it they gathered into a nave. The visitor comes in from
the north through a short squeeze (3 wide, 4 high) that flares at once
into the narthex, a mouth of roots climbing its walls, and sees one thing:
the taproot standing in its glowing spring at the far end, framed by the
nave's root arches. The path is the top of a great root lying along the
floor, five wide, level door to door, with pools either side. It runs
south down the nave (four bays, catenary arches of root, lichen lines
drawn on their undersides), skirts the north and east of the spring, and
leaves east, three wide, through a corridor of four root arches that fall
in height (15, 12, 9, 7.5) to a short squeeze at the east door, where gold
fruit hangs low. West and south of the spring a free field of a few thin
roots stands in stepped rimstone pools under a high rock sky, lit violet
from under the water, seen across the spring and not walked.

After the user walked v1 ("needs to be a little bit more airy"): the
secondary growth is thinned (strands, limbs, narthex roots, field roots,
vault tangles and hanging roots, all counted in the constants below), the
upper half of the vault is left open, the narthex is a flared mouth
rather than a low knot, the crossing dome and the field ceiling are
raised, the path root is wider, and the light is lifted (lichen on the
lower arches, lamps in the pools at the path root's foot, a brighter
spring, more violet in the field) while the crown stays dark. Polish: the
two taproot fingers on the nave side dive under the water near the trunk,
each field root stands over a violet light with lichen on its side facing
the crossing, the last east-arm arch is 7.5 high, and the spring's
surface stands one block below the path top (the pools step up from it),
so the lit water shows as the path reaches the crossing. The east arm's
lower arches are wider than the brief's rise-twice-span so the 3 x 4
route clears them (ARM_CLEAR).

Built to adventure/rootcathedral/BRIEF.md (Gaudi and Cole), 1 m = 1 block,
and WORLD_CONFIG.md (passages at least 3 wide and 4 high; about five main
blocks). Builders: pearl (the root sculpture: spine curves, bulk by radius
profile, knots at each branching), synn0 (one focal point, squeeze and
release, hidden living light, dark crown), scar (carving by catenary
sections with a rough ceiling, rock value by height).

Palette: deepslate and tuff (rock, split by a smooth value: pale low and
near the spring, dark toward the crown), calcite (rims and the spring
bed), dark oak wood (wet, low, the path root's sides) and pale oak wood
(dry, high, the path's walking top). Decoration: moss carpet, mangrove
roots, hanging roots, and the living light.

Light: only living things glow. Cyan-green in the water (sea pickles,
verdant froglights at the taproot's foot, the brightest point), pale
lichen on arch undersides and the wet faces of columns and on the path
root's wet sides, graded bright low to nothing above 22 blocks over the
floor, gold glow berries at the apex of each arch (thickest in the east
arm, where the arches carry little cyan), violet (pearlescent froglights)
in the field. The crown stays unlit.

Checks run on every build (assertions): a level walkable route from door
to door (BFS), a 3-wide, 4-high passage door to door (BFS of a 3 x 3
footprint with four clear cells over it), the door mouths and two blocks
in from each air, 3 wide and 4 high, the path never crossing the spring,
every water cell held by water or solid on its sides and below, nothing
outside the box, no loose cell touching the room, no lichen on rock or in
the crown, at least three pool levels in the field, every accent colour
in two parts of the room, and no busy 4-block window on more than 2% of
the surface.

Keeps clear of: everything outside the box x -200..-120, z 290..360,
y -52..-5 (the surveyed box; no command writes outside it). The tunnels
that arrive at the doors are not touched; this generator carves the door
cells themselves, 3 wide and 4 high (feet y -40..-37): north
x -161..-159 at z 290, east z 324..326 at x -120. Every carved surface
sits in a one-block shell of rock, so no aquifer water, gravel or lava
touches the room, and lava within three blocks of the room or a root is
cooled to rock. Water is placed as still source blocks in sealed bowls
(asserted).

Over v1: v1 is deployed, and v1_footprint.json (its open cells and its
growth, read from the deployed function) lets this build run over it.
The function first takes v1's growth off (bottom-supported growth, then
hanging growth from the bottom up, so nothing drops as an item), and
fills with rock every cell v1 opened that this build does not. On an
untouched world the same function is still correct: every v1 cell it
clears is rewritten later in the same run.

Inputs: adventure/rootcathedral/site.json (survey.py) and
v1_footprint.json. Run with the box force-loaded (chunks x -13..-8,
z 18..22):
    /forceload add -200 290 -120 360
    /function cavern:rootcathedral/build_0 .. build_N
    /forceload remove -200 290 -120 360
Then protect it: yawp region `rootcathedral` over the box.

    python3 adventure/rootcathedral/generate.py [--blockout] [--dump route_light.json]

--blockout writes the same cells in placeholder blocks by role, so the
massing can be checked in game before the palette run.
"""
import collections, json, math, pathlib, random, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "server/datapacks/cavern/data/cavern/function/rootcathedral"
OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob("*.mcfunction"):
    f.unlink()
BLOCKOUT = "--blockout" in sys.argv
rng = random.Random(4004)

SITE = json.loads((pathlib.Path(__file__).parent / "site.json").read_text())
LOOSE = {(x, y, z): b for x, y, z, b in SITE["loose"]}

X0, X1, Z0, Z1, YMIN, YMAX = -200, -120, 290, 360, -52, -5     # the surveyed box (site.json)
FT = -41                         # top of the path root; feet at -40
OX, OZ = -200, 290               # local u = x - OX (0..80 east), v = z - OZ (0..70 south)
CU, CV = 40.0, 35.0              # the spring and the taproot, on both door axes
NORTH_DOOR, EAST_DOOR = (-160, -40, 290), (-120, -40, 325)     # centre cells of the doors
DOOR_H = 4                       # doors and the route: 3 wide, 4 high, to meet the 3 x 4 tunnels
DOOR_CELLS = {(NORTH_DOOR[0] + k, NORTH_DOOR[2]) for k in (-1, 0, 1)} | \
             {(EAST_DOOR[0], EAST_DOOR[2] + k) for k in (-1, 0, 1)}
SPRING_R = 7.4                   # 15 across
SPRING_L = -42                   # the spring's surface, one below the path top; every pool stands above it
SPRING_BED = -51                 # 10 below the floor
SHELF_R, DEEP_R = 5.2, 6.6       # the spring: lit shelf at the foot, deep ring, outer shelf
DOME_R = 15.0                    # the crossing dome's radius at the floor (35 to the crown)
FIELD_H = 19.0                   # the field's ceiling, before it rises toward the crossing

# restraint: counts a review can turn
N_FIELD_ROOTS = 8
N_FIELD_PROPS = 2                # mangrove prop roots at each field root's foot
FIELD_ROOT_GAP = 9.0             # least spacing between field roots
N_NARTHEX_ROOTS = 4
N_STRANDS = 2                    # fine strands from the vault into each nave column's knots
N_BUNDLE_LIMBS = 1               # limbs splaying from each crossing bundle into the vault
N_NAVE_VINES = 3
N_SPRING_FROGLIGHTS = 16
FIELD_LICHEN_TOP = 8              # lichen on the field roots' crossing-facing side, up to this height
N_LOW_FINGERS = 2                # taproot fingers kept low and thin on the approach side
N_FIELD_FROGLIGHTS = 26
FIELD_LIGHT_GAP = 5.0
N_NEAR_VIOLET = 3                # violet at the field's near edge, across the spring
N_SPORE_BLOSSOMS = 0
P_HANGING_ROOTS = 0.03           # hanging roots from the rock overhead, low half
P_HANGING_HIGH = 0.006           # the same in the upper half: the vault stays open
P_ROOT_TANGLE = 0.005            # mangrove tangles breaking through, low half only
P_UNDER_ROOTS = 0.012            # hanging roots under a root limb
HANG_TOP = 17.0                  # above this (half the crown) the vault is left open
LICHEN_TOP = 22.0                # no lichen higher than this above the floor
LICHEN_DENSITY = 0.95            # share of an arch's low intrados drawn in lichen
ARM_LICHEN = 0.4                 # the same, scaled, on the east arm's arches (gold there, not cyan)
BERRY_TOP = 18.0                 # no fruit higher than this above the floor
PATH_DOT_GAP = 2                 # a lichen dot on the path root every this many blocks
EDGE_PICKLE_REACH = 5.0           # how far from the path centre the edge pickles may sit
EDGE_PICKLE_GAP = 2.5            # pickles in the pools beside the path root, this far apart
FLANK_LICHEN = 0.35             # noise threshold for the lichen lines on the path root's sides (lower = more)
NAVE_VINE_FOOT = 7               # the nave's fruit hangs down to this many blocks over the path


def n(a, b, k, f=0.13):
    """Smooth noise in -1..1."""
    return (math.sin(a * f + k * 1.7 + b * f * 0.37) * 0.5
            + math.sin(b * f * 1.13 - a * f * 0.41 + k * 2.3) * 0.5)


def n3(a, y, b, k, f=0.18):
    return (n(a + y * 0.7, b - y * 0.3, k, f) + math.sin(y * f * 1.3 + k) * 0.4) / 1.4


def clamp(t, lo=0.0, hi=1.0):
    return max(lo, min(hi, t))


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- catenaries
_A = {}


def cat_a(H, w):
    """a for the inverted catenary of rise H over half-span w."""
    key = (round(H, 4), round(w, 4))
    if key not in _A:
        ratio, lo, hi = H / w, 1e-4, 40.0
        for _ in range(80):
            t = (lo + hi) / 2
            if (math.cosh(t) - 1) / t < ratio:
                lo = t
            else:
                hi = t
        _A[key] = w / t
    return _A[key]


def cat(d, H, w):
    """Height of the arch at lateral offset d; -1 outside it."""
    d = abs(d)
    if d >= w:
        return -1.0
    a = cat_a(H, w)
    return H - a * (math.cosh(d / a) - 1)


def cat_hw(h, H, w):
    """Half-width of the arch at height h."""
    if h >= H:
        return 0.0
    a = cat_a(H, w)
    return min(w, a * math.acosh(1 + (H - h) / a))


# ---------------------------------------------------------------- plan
NAVE_U = (32.5, 47.5)            # column lines: nave 15 wide
AISLE_C = (28.75, 51.25)         # aisle centres: 7.5 wide each
BAY_LINES = (5.5, 12.5, 20.0)    # column lines across the nave
KNOT1, KNOT2 = 14.5, 27.0        # where each column branches: the aisle vault (15), the nave vault (30)
BAYS = ((5.5, 12.5), (12.5, 20.0), (20.0, 27.5))
BUNDLES = [(28.6, 23.6), (51.4, 23.6), (28.6, 45.8), (51.0, 46.0)]
ARM = [(54.0, 15.0), (61.0, 12.0), (68.0, 9.0), (75.0, 7.5)]   # east arm arches: u, height
SQUEEZE_U = 77.0
ARM_CLEAR = 1.3                  # least gap from the route's centre line to an arm arch's inner face at 4.3 up


def arm_height(u):
    pts = [(48.0, 18.0)] + [(a, h + 1.0) for a, h in ARM] + [(SQUEEZE_U - 0.5, 4.8), (80.5, 4.4)]
    for (a, ha), (b, hb) in zip(pts, pts[1:]):
        if a <= u <= b:
            return ha + (hb - ha) * (u - a) / (b - a)
    return -1.0


_HW = {}


def arm_hw(H):
    """Half-span of an east-arm arch: rise twice the span where it can be, wider where the low
    arches must still clear the 3-wide, 4-high route under them."""
    if H not in _HW:
        w, r0 = H / 4.0, 0.6 + 0.04 * H
        while cat_hw(DOOR_H + 0.3, H, w) - 0.3 - r0 < ARM_CLEAR:
            w += 0.05
        _HW[H] = w
    return _HW[H]


def field_f(u, v):
    """Inside-ness of the free field west and south of the spring (> 0 inside)."""
    f = max(1 - ((u - 30) / 26.0) ** 2 - ((v - 49) / 16.5) ** 2,
            1 - ((u - 13) / 11.0) ** 2 - ((v - 36) / 17.0) ** 2,
            1 - ((u - 48) / 9.0) ** 2 - ((v - 56) / 9.5) ** 2)
    return f + 0.12 * n(u, v, 41, 0.17)


def ceiling(u, v):
    """Height of the highest air cell above the floor top, -1 if none."""
    hs = [-1.0]
    # narthex: a short squeeze at the door (3 x 4), then a mouth that flares up and out into the nave
    if 0.5 <= v <= 7.0:
        hw = 2.4 + 4.2 * smooth((v - 1.5) / 4.5)
        du = abs(u - CU)
        if du <= hw:
            hc = 4.6 + 5.5 * smooth((v - 1.5) / 5.0)
            hs.append(hc * (1 - 0.45 * (du / hw) ** 2) + 0.4 * n(u, v, 1, 0.6))
    # nave and aisles, closed at the north by a curved hood over the narthex
    if 3.0 <= v <= 31.0:
        ve = v - 3.5 - 4.0 * ((u - CU) / 15.0) ** 2 + 0.4 * n(u, v, 8, 0.4)    # the north end curves back
        e = clamp(ve / 2.2) ** 0.45
        wob = 1.1 * n(v, u, 9, 0.21)                                          # aisle walls waver in plan
        parts = [cat(u - CU, 30.0, 7.5), cat(u - AISLE_C[0] + wob, 15.0, 3.75), cat(u - AISLE_C[1] - wob, 15.0, 3.75)]
        for cu in NAVE_U:
            if abs(u - cu) <= 2.6:
                for b0, b1 in BAYS:
                    if b0 <= v <= b1:
                        parts.append(cat(v - (b0 + b1) / 2, 15.0, (b1 - b0) / 2))
        h = max(parts)
        if h > 0:
            hs.append(h * e)
    # the crossing: a catenary dome over the spring, 35 to the crown
    r = math.hypot(u - CU, v - CV)
    hs.append(cat(r, 35.0, DOME_R))
    # the east arm: a corridor whose section falls with its arches
    if u >= 46.0:
        H = arm_height(u)
        if H > 0:
            if u >= SQUEEZE_U:
                if abs(v - CV) <= 1.6:
                    hs.append(H)
            else:
                bay = min(abs(u - a) for a, _ in ARM)
                bulge = 1.1 * smooth(bay / 3.75) if u > ARM[0][0] - 1 else 0.6
                wob = 0.7 * n(u, v, 12, 0.35)
                hs.append(cat(v - CV + wob * smooth((u - 50) / 4), H + 0.6 * bulge, arm_hw(H) + 0.25 + bulge))
    # the free field
    f = field_f(u, v)
    if f > 0 and 2 <= u <= 60 and 2 <= v <= 68:
        rs = math.hypot(u - CU, v - CV)
        hf = FIELD_H + 4.0 * n(u, v, 21, 0.09) + 9.0 * clamp(1 - rs / 26)
        hs.append(hf * clamp(f / 0.22) ** 0.4)
    h = max(hs)
    if h <= 0:
        return -1.0
    if u < SQUEEZE_U - 1 and v > 1.5:
        h += 0.8 * n(u, v, 3, 0.31) * clamp(h / 8)      # rough, never dressed
    return h


# ---------------------------------------------------------------- the path: the top of a great root
def catmull(pts, step=0.1):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        L = math.dist(p1, p2)
        k = max(2, int(L / step))
        for j in range(k):
            t = j / k
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[d]) + (-p0[d] + p2[d]) * t + (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * t2
                                    + (-p0[d] + 3 * p1[d] - 3 * p2[d] + p3[d]) * t3) for d in range(len(p1))))
    out.append(pts[-1])
    return out


PATH_PTS = [(40.0, -0.5), (40.0, 8.0), (40.0, 16.0), (40.6, 21.4), (42.8, 24.6), (46.2, 26.2),
            (48.9, 28.8), (50.4, 31.6), (51.4, 33.8), (53.0, 34.9), (56.0, 35.0), (60.0, 35.0), (70.0, 35.0),
            (80.5, 35.0)]
CENTRE = catmull(PATH_PTS)
_bucket = collections.defaultdict(list)
for i, (pu, pv) in enumerate(CENTRE):
    _bucket[(int(pu // 3), int(pv // 3))].append(i)


def path_d(u, v):
    best, bi = 99.0, -1
    for du in (-1, 0, 1):
        for dv in (-1, 0, 1):
            for i in _bucket.get((int(u // 3) + du, int(v // 3) + dv), ()):
                d = math.dist((u, v), CENTRE[i])
                if d < best:
                    best, bi = d, i
    return best, bi


def path_half(u, v):
    """Half-width of the walk: three at the doors and through the east arm's arches, five down the
    nave and round the spring."""
    if u >= ARM[0][0] - 2.0 or v <= 2.5:
        return 1.5
    if v <= 5.0:
        return 2.0
    return 2.5


AIR, WATER = set(), set()
SET = {}                         # cell -> block or role, placed before the carve
ROLE = {}                        # shell cell -> role
COL = {}                         # (x, z) -> column record
KEEP = set()                     # the route's clearance: nothing grows here

for x in range(X0, X1 + 1):
    for z in range(Z0, Z1 + 1):
        u, v = x - OX, z - OZ
        door = (x, z) in DOOR_CELLS
        if not door and not (X0 < x < X1 and Z0 < z < Z1):
            continue
        d, _ = path_d(u, v)
        hw = path_half(u, v)
        kind = "core" if d <= hw else ("flank" if d <= hw + 1.1 else None)
        h = ceiling(u, v)
        if door:
            h, kind = float(DOOR_H), "core"
        if kind == "core":
            h = max(h, float(DOOR_H))
        if h < 1:
            continue
        COL[(x, z)] = dict(u=u, v=v, h=h, kind=kind, top=min(YMAX - 1, FT + int(round(h))))

# ---------------------------------------------------------------- floor levels: rimstone pools step down to the spring
for (x, z), c in COL.items():
    u, v = c["u"], c["v"]
    r = math.hypot(u - CU, v - CV)
    c["r"] = r
    if c["kind"] == "core":
        c["surf"], c["type"] = FT, "solid"
        continue
    if c["kind"] == "flank":
        c["surf"], c["type"] = FT - 1, "solid"
        continue
    if v <= 4.2:                                  # narthex floor beside the root
        c["surf"], c["type"] = FT, "solid"
        continue
    if r < SPRING_R + 0.45 * n(u, v, 5, 0.5):
        c["surf"], c["type"] = SPRING_L, "spring"
        continue
    d = r - SPRING_R
    if 25 <= u <= 55 and v <= 27.5:               # nave and aisles
        step, cap = (9.0, -41) if abs(u - CU) < 7.5 else (7.0, -40)
    elif u >= 50 and abs(v - CV) < 8:             # the east arm
        step, cap = 8.0, -41
    else:                                         # the field
        step, cap = 4.6, -39
    g = d / step + 0.55 * n(u, v, 6, 0.16) + 0.35
    c["surf"] = min(cap, SPRING_L + 1 + max(0, int(g)))
    c["type"] = "pool"


def surf_of(xz):
    c = COL.get(xz)
    return c["surf"] if c else 99


for (x, z), c in COL.items():
    if c["type"] != "pool":
        continue
    l = c["surf"]
    if c["top"] < l + 1:
        c["type"] = "solid"
        continue
    lower = any(surf_of((x + dx, z + dz)) < l for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    c["type"] = "rim" if lower else "water"

# ---------------------------------------------------------------- columns -> cells
for (x, z), c in COL.items():
    u, v, l, top = c["u"], c["v"], c["surf"], c["top"]
    if c["type"] in ("water", "spring"):
        if c["type"] == "spring":
            r = c["r"]
            if r < SHELF_R:
                depth = 2                         # a shallow shelf at the taproot's foot
            elif r < DEEP_R:
                depth = SPRING_L - SPRING_BED     # the deep ring
            else:
                depth = 2
        else:
            depth = 1 + (n(u, v, 31, 0.3) > 0.2)
        bed = l - depth
        c["bed"] = bed
        for y in range(bed + 1, l + 1):
            WATER.add((x, y, z))
        air0 = l + 1
    else:
        air0 = l + 1
    for y in range(air0, top + 1):
        AIR.add((x, y, z))
    if c["kind"] == "core":
        for y in range(FT + 1, FT + 1 + DOOR_H):
            KEEP.add((x, y, z))

# the doors and two blocks in from each: 3 wide, 4 high, open
DOOR_CLEAR = {(x, y, z + k) for x, z in DOOR_CELLS if z == NORTH_DOOR[2] for k in range(3)
              for y in range(FT + 1, FT + 1 + DOOR_H)} | \
             {(x - k, y, z) for x, z in DOOR_CELLS if x == EAST_DOOR[0] for k in range(3)
              for y in range(FT + 1, FT + 1 + DOOR_H)}
for c in DOOR_CLEAR:
    assert c in AIR, ("door cell not carved", c)

# ---------------------------------------------------------------- roots
RCELL = {}                        # cell -> (value 0 dark/wet .. 1 dry/pale, kind)


def inbox(c):
    return X0 <= c[0] <= X1 and Z0 <= c[2] <= Z1 and YMIN <= c[1] <= YMAX


NOTCHED = collections.Counter()   # root cells refused because the route's clearance holds them


def put_root(c, val, kind="wood"):
    if c in KEEP:
        NOTCHED[(c[0], c[2])] += 1
        return
    if not inbox(c):
        return
    if c[0] in (X0, X1) or c[2] in (Z0, Z1):
        return                    # the box faces stay rock
    if kind == "mangrove" and c not in AIR and c not in WATER:
        return                    # prop roots grow in the open, never into the bed
    old = RCELL.get(c)
    if old is None or val < old[0]:
        RCELL[c] = (val, kind)


def tube(pts, radii, val_fn, step=0.25, kind="wood"):
    """Sweep a sphere of varying radius along a smooth curve through world points (x, y, z)."""
    curve = catmull(pts, step)
    L = len(curve)
    for i, p in enumerate(curve):
        t = i / max(1, L - 1)
        k = t * (len(radii) - 1)
        j = min(int(k), len(radii) - 2)
        r = radii[j] + (radii[j + 1] - radii[j]) * (k - j)
        R = int(math.ceil(r))
        for dx in range(-R, R + 1):
            for dy in range(-R, R + 1):
                for dz in range(-R, R + 1):
                    c = (round(p[0]) + dx, round(p[1]) + dy, round(p[2]) + dz)
                    if math.dist(c, p) <= r + 0.05:
                        put_root(c, val_fn(c, t), kind)
    return curve


def W(u, h, v):
    """Local (u, height above floor, v) to world (x, y, z)."""
    return (u + OX, FT + h, v + OZ)


def bark(c, t, base=0.45):
    """Value for a root cell: darker low and where water runs, furrowed by smooth noise."""
    x, y, z = c
    hgt = (y - FT) / 35.0
    return clamp(base + 0.35 * hgt + 0.18 * n3(x, y, z, 50, 0.45) - 0.12 * (1 - t))


# the taproot: 6 across at the crown, unbranched, standing in the spring
TX, TZ = CU + OX, CV + OZ
for y in range(SPRING_BED, YMAX + 1):
    sway = 0.45 * math.sin((y + 20) * 0.11)
    ax, az = TX + sway * 0.6, TZ + sway * 0.4
    r = 3.0 + 0.4 * smooth((-12 - y) / 26.0)                  # 3.0 at the crown, 3.4 low
    if y >= -9:
        r += (y + 9) * 0.4                                    # it spreads into the rock of the crown
    if SPRING_L <= y <= -39:
        r += 0.2                                              # the foot swells before it splits
    if y < SPRING_L:
        r -= 0.8                                              # under the water only the core goes on down
    for x in range(int(ax - r - 2), int(ax + r + 3)):
        for z in range(int(az - r - 2), int(az + r + 3)):
            th = math.atan2(z - az, x - ax)
            ridge = math.cos(9 * th + 0.08 * y + 0.8 * n(x, y, 51, 0.3))
            if math.hypot(x - ax, z - az) <= r + 0.35 * ridge:
                furrow = ridge < -0.25
                val = clamp(0.30 + 0.30 * clamp((y + 41) / 30) + (-0.25 if furrow else 0.1)
                            + 0.08 * n3(x, y, z, 52, 0.5))
                put_root((x, y, z), val, "tap")

# its foot: seven fingers that grip the spring's rim and dive into it
FINGERS = []
TH0 = [2 * math.pi * k / 7 + 0.35 + rng.uniform(-0.15, 0.15) for k in range(7)]
# the two fingers between the nave and the spring lie low and thin, so the lit water shows on the approach
VIEW_TH = math.atan2(-1.0, 0.35)                  # from the taproot back toward the nave, a little east
LOW = set(sorted(range(7), key=lambda k: abs(math.remainder(TH0[k] - VIEW_TH, 2 * math.pi)))[:N_LOW_FINGERS])
for k in range(7):
    th0 = TH0[k]
    pts, prof = [], [(2.4, -38.6), (4.6, -40.4), (6.5, -41.5), (7.85, -42.0), (7.7, -44.6), (6.7, -48.2)]
    if k in LOW:
        prof = [(2.6, -42.0), (4.2, -43.6), (5.8, -44.6), (7.3, -45.4), (7.5, -46.8), (6.7, -48.6)]   # under the water
    for j, (rr, yy) in enumerate(prof):
        th = th0 + 0.07 * math.sin(j * 1.3 + k)
        pts.append((TX + rr * math.cos(th), yy, TZ + rr * math.sin(th)))
    radii = [1.3, 1.1, 0.95, 0.85, 0.75, 0.6] if k not in LOW else [0.8, 0.65, 0.6, 0.55, 0.5, 0.5]
    FINGERS.append(tube(pts, radii, lambda c, t: clamp(0.15 + 0.2 * t), kind="tap"))


def column(cu, cv, side):
    """A nave column: one trunk from the floor, a knot at 15 where the aisle and arcade arches leave,
    a second knot near 30 where the nave arch meets the vault, fine strands up into the vault."""
    for h in range(-4, 15):
        r = 1.35 - 0.2 * clamp(h / 12)
        for x in range(int(cu + OX - 3), int(cu + OX + 4)):
            for z in range(int(cv + OZ - 3), int(cv + OZ + 4)):
                th = math.atan2(z - cv - OZ, x - cu - OX)
                rr = r + 0.25 * math.cos(6 * th + 0.3 * h)
                if math.hypot(x - cu - OX, z - cv - OZ) <= rr:
                    put_root((x, FT + h, z), bark((x, FT + h, z), 0.5 + 0.5 * h / 14))
    k1 = W(cu + 0.5 * side, KNOT1, cv)
    tube([k1, k1], [2.0, 2.0], lambda c, t: bark(c, 1.0, 0.4))
    k2u = CU - side * (cat_hw(KNOT2, 30.0, 7.5) - 0.7)
    k2 = W(k2u, KNOT2, cv)
    tube([k2, k2], [1.5, 1.5], lambda c, t: bark(c, 1.0, 0.45))
    # strands from the vault gather into the knots
    for i in range(N_STRANDS):
        hi = i % 2 == 0
        knot = k2 if hi else k1
        du = side * rng.uniform(-1.5, 4.5) if hi else -side * rng.uniform(1.0, 4.0)
        dv = rng.uniform(-3.5, 3.5)
        tu, tv = (knot[0] - OX) + du, cv + dv
        hc = ceiling(tu, tv)
        if hc < 0:
            continue
        top = W(tu, hc + 0.3, tv)
        mid = ((knot[0] + top[0]) / 2 + rng.uniform(-1, 1), (knot[1] + top[1]) / 2 - 1.0,
               (knot[2] + top[2]) / 2 + rng.uniform(-1, 1))
        tube([top, mid, knot], [0.5, 0.6, 0.9], lambda c, t: clamp(0.75 - 0.3 * t + 0.1 * n3(*c, 53)))


RIBS = []                         # (curve, inward-unit function) for the lichen lines


def rib(points, radii, centre, base=0.35, lit=1.0):
    """An arch of root; centre is the point on the floor under its middle (its inside is toward it).
    lit scales the lichen drawn on its underside."""
    curve = tube(points, radii, lambda c, t: bark(c, 1.0, base))
    RIBS.append((curve, centre, lit))
    return curve


# nave columns and transverse arches
for vb in BAY_LINES:
    for side, cu in ((1, NAVE_U[0]), (-1, NAVE_U[1])):
        column(cu, vb, side)
    pts = []
    for h in [10, 13, 16, 19, 22, 25, 27.5, 29.2]:
        pts.append(W(CU - (cat_hw(h, 30.0, 7.5) - 0.55), h, vb))
    pts += [W(CU + (q[0] - OX - CU) * -1, q[1] - FT, vb) for q in reversed(pts[:-1])]
    rib(pts, [1.0, 0.95, 0.85, 0.8, 0.8, 0.85, 0.95, 1.0], W(CU, 0, vb))
    # aisle arches: the outer leg is the outer column, leaning in along the thrust
    for side, ac in ((1, AISLE_C[0]), (-1, AISLE_C[1])):
        pts = [W(ac - side * (cat_hw(h, 15.0, 3.75) - 0.75), h, vb) for h in (-3, 0, 3, 6, 9, 12, 14.3)]
        pts += [W(ac + side * (cat_hw(h, 15.0, 3.75) - 0.6), h, vb) for h in (12, 10)]
        rib(pts, [1.35, 1.25, 1.0, 0.85, 0.75, 0.8, 0.9], W(ac, 0, vb))

# arcade arches along the column lines
for cu in NAVE_U:
    for b0, b1 in BAYS:
        mid, hw = (b0 + b1) / 2, (b1 - b0) / 2
        pts = [W(cu, h, mid - (cat_hw(h, 15.0, hw) - 0.6)) for h in (9, 12, 14.3)]
        pts += [W(cu, h, mid + (cat_hw(h, 15.0, hw) - 0.6)) for h in (12, 9)]
        if b1 > 21:
            pts = pts[:3] + [W(cu + (1.5 if cu < CU else -1.5), 12, mid + 3.0)]
        rib(pts, [0.85, 0.75, 0.7, 0.8], W(cu, 0, mid))

# four great bundles framing the crossing: braided sub-trunks that splay into the dome
for bi, (bu, bv) in enumerate(BUNDLES):
    for s in range(4):
        pts = []
        for h in range(-4, 18, 2):
            ph = s * math.pi / 2 + 0.09 * h + bi
            pts.append(W(bu + 1.15 * math.cos(ph), h, bv + 1.15 * math.sin(ph)))
        tube(pts, [1.1, 1.0, 0.95], lambda c, t: bark(c, t, 0.35))
    knot = W(bu, 16.5, bv)
    tube([knot, knot], [2.3, 2.3], lambda c, t: bark(c, 1.0, 0.35))
    # the crossing rib: up the dome's intrados toward the crown, stopping short of the taproot
    ang = math.atan2(bv - CV, bu - CU)
    pts = [knot]
    for rho in (11.2, 10.0, 8.6, 7.0, 5.6):
        hh = cat(rho, 35.0, DOME_R) - 0.6 + 0.4 * math.sin(rho + bi)
        pts.append(W(CU + rho * math.cos(ang + 0.05 * bi), hh, CV + rho * math.sin(ang + 0.05 * bi)))
    rib(pts, [1.3, 1.1, 0.95, 0.85, 0.75, 0.6], W(CU, 0, CV), base=0.4)
    # thinner limbs splaying outward into the vault
    for j in range(N_BUNDLE_LIMBS):
        a = ang + rng.uniform(-1.6, 1.6)
        tu, tv = bu + 5.5 * math.cos(a), bv + 5.5 * math.sin(a)
        hc = ceiling(tu, tv)
        if hc < 18:
            continue
        top = W(tu, hc + 0.3, tv)
        mid = ((knot[0] + top[0]) / 2, (knot[1] + top[1]) / 2 + 1.5, (knot[2] + top[2]) / 2)
        tube([knot, mid, top], [1.0, 0.8, 0.5], lambda c, t: clamp(0.5 + 0.3 * t))

# the east arm: four root arches falling in height
ARM_RIBS = []
for au, H in ARM:
    hw = arm_hw(H)
    hs = [-1.5, 0, H * 0.3, H * 0.55, H * 0.75, H * 0.9, H - 0.6]
    pts = [W(au, h, CV - (cat_hw(h, H, hw) - 0.3)) for h in hs]
    pts += [W(au, h, CV + (cat_hw(h, H, hw) - 0.3)) for h in reversed(hs[:-1])]
    r0 = 0.6 + 0.04 * H
    ARM_RIBS.append(rib(pts, [r0 + 0.3, r0, r0 * 0.85, r0 * 0.8, r0 * 0.85, r0, r0 + 0.3], W(au, 0, CV), base=0.3,
                        lit=ARM_LICHEN))

# the narthex: a few roots climbing its walls into the hood, the middle left open
for i in range(N_NARTHEX_ROOTS):
    v0 = 3.6 + 2.8 * (i // 2) / max(1, (N_NARTHEX_ROOTS - 1) // 2) + rng.uniform(-0.3, 0.3)
    side = 1 if i % 2 else -1
    hwn = 2.4 + 4.2 * smooth((v0 - 1.5) / 4.5)
    hc = 4.6 + 5.5 * smooth((v0 - 1.5) / 5.0)
    a = W(CU + side * (hwn - 0.4), -0.5, v0)
    b = W(CU + side * (hwn - 0.9), hc * 0.55, v0 + rng.uniform(-0.6, 0.6))
    c2 = W(CU + side * hwn * 0.55, hc * 0.86 + 0.4, v0 + rng.uniform(0.0, 1.2))
    tube([a, b, c2], [0.9, 0.75, 0.55], lambda c, t: clamp(0.2 + 0.25 * t + 0.1 * n3(*c, 54)))
# the path root itself: walked on at its top, its sides the path's edge
for (x, z), c in COL.items():
    if c["kind"] == "core":
        for y in range(FT - 3, FT + 1):
            put_root((x, y, z), clamp(0.42 + 0.14 * n(x, z, 55, 0.5) + (0.08 if y == FT else -0.1)), "path")
    elif c["kind"] == "flank":
        for y in range(FT - 3, FT):
            put_root((x, y, z), clamp(0.28 + 0.12 * n(x, z, 56, 0.5)), "path")

# the free field: thin roots standing in the pools
FIELD_COLS = [xz for xz, c in COL.items() if c["type"] in ("water", "rim") and field_f(c["u"], c["v"]) > 0.15
              and c["r"] > SPRING_R + 3 and c["top"] - c["surf"] >= 7]
rng.shuffle(FIELD_COLS)
field_roots = []
_before_field = set(RCELL)
for (x, z) in FIELD_COLS:
    if len(field_roots) >= N_FIELD_ROOTS:
        break
    if any(math.hypot(x - a, z - b) < FIELD_ROOT_GAP for a, b in field_roots):
        continue
    c = COL[(x, z)]
    lean = rng.uniform(0, 2 * math.pi)
    L = rng.uniform(1.0, 3.0)
    top = (x + L * math.cos(lean), c["top"] + 0.4, z + L * math.sin(lean))
    foot = (x, c["surf"] - 1.5, z)
    mid = ((top[0] + x) / 2 + rng.uniform(-0.8, 0.8), (top[1] + foot[1]) / 2, (top[2] + z) / 2 + rng.uniform(-0.8, 0.8))
    rr = rng.choice([0.55, 0.7, 0.9])
    tube([top, mid, foot], [rr * 0.7, rr, rr * 1.2], lambda cc, t: clamp(0.55 - 0.25 * t + 0.1 * n3(*cc, 57)))
    field_roots.append((x, z))
    # prop roots: mangrove roots splaying into the water at the foot
    for j in range(N_FIELD_PROPS):
        a = lean + j * 2.1 + rng.uniform(-0.4, 0.4)
        p0 = (x + 0.0, c["surf"] + 1.5, z + 0.0)
        p1 = (x + 2.2 * math.cos(a), c["surf"] - 0.5, z + 2.2 * math.sin(a))
        tube([p0, p1], [0.5, 0.5], lambda cc, t: 0.2, kind="mangrove")

FIELD_RCELL = {c for c in set(RCELL) - _before_field if RCELL[c][1] != "mangrove"}

# refine, as a hand would: drop floating single cells, fill single-cell pits between roots
NB6 = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
specks = [c for c, (val, kind) in RCELL.items() if kind != "mangrove"
          and not any((c[0] + d[0], c[1] + d[1], c[2] + d[2]) in RCELL for d in NB6)
          and all((c[0] + d[0], c[1] + d[1], c[2] + d[2]) in AIR or (c[0] + d[0], c[1] + d[1], c[2] + d[2]) in WATER
                  for d in NB6)]
for c in specks:
    del RCELL[c]
pits = [c for c in AIR if c not in KEEP and c not in RCELL
        and sum((c[0] + d[0], c[1] + d[1], c[2] + d[2]) in RCELL for d in NB6) >= 5]
for c in pits:
    RCELL[c] = (0.4, "wood")

# roots never stand in the route or out of the box; the door cells stay air
for c in list(RCELL):
    if c in KEEP:
        del RCELL[c]
for c in DOOR_CLEAR:
    RCELL.pop(c, None)

# the palette: five main blocks (deepslate, tuff, calcite, dark oak and pale oak wood) plus moss
# carpet, mangrove and hanging roots, and the living light. Wood is two tones split by a smooth value, never mixed cell by cell.
WET_DRY = 0.44                    # root value below this reads wet and dark


def root_block(c, val, kind):
    if BLOCKOUT:
        return {"tap": "lapis_block", "path": "gold_block", "mangrove": "emerald_block"}.get(kind, "iron_block")
    if kind == "mangrove":
        return "mangrove_roots[waterlogged=true]" if c in WATER else "mangrove_roots"
    if kind == "path":
        return "pale_oak_wood" if c[1] == FT else "dark_oak_wood"
    return "dark_oak_wood" if val < WET_DRY else "pale_oak_wood"


for c, (val, kind) in RCELL.items():
    SET[c] = root_block(c, val, kind)
    AIR.discard(c)
    if kind != "mangrove":
        WATER.discard(c)

# ---------------------------------------------------------------- the shell
NB = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
OPEN = AIR | WATER
DOORS_OUT = {(NORTH_DOOR[0], y, NORTH_DOOR[2] - 1) for y in range(-41, -36)} | \
            {(EAST_DOOR[0] + 1, y, EAST_DOOR[2]) for y in range(-41, -36)}
for (x, y, z) in OPEN:
    for dx, dy, dz in NB:
        c = (x + dx, y + dy, z + dz)
        if c in OPEN or c in SET or c in ROLE or not inbox(c):
            continue
        ROLE[c] = dy

def rock_value(c, dy):
    """Pale low and near the spring, dark toward the crown, in broad blotches (low-frequency noise)."""
    x, y, z = c
    u, v = x - OX, z - OZ
    hgt = clamp((y - FT) / 34.0)
    rs = math.hypot(u - CU, v - CV)
    near = clamp(1 - rs / 30.0)
    return clamp(0.62 - 0.75 * hgt + 0.2 * near + 0.22 * n3(x, y * 0.6, z, 61, 0.1) - (0.1 if dy == 1 else 0))


for c, dy in ROLE.items():
    x, y, z = c
    col = COL.get((x, z))
    if BLOCKOUT:
        SET[c] = "white_concrete" if dy == -1 else "light_gray_concrete"
        continue
    if dy == -1 and col and col["type"] == "rim" and y == col["surf"]:
        SET[c] = "calcite"
    elif dy == -1 and col and col["type"] in ("water", "spring") and y == col["bed"]:
        SET[c] = "calcite" if col["type"] == "spring" or col["r"] < SPRING_R + 5 else "tuff"
    elif dy == -1 and col and y == col["surf"]:
        SET[c] = "tuff"
    else:
        SET[c] = "tuff" if rock_value(c, dy) > 0.42 else "deepslate"

# lava near the room or a root is cooled; any loose cell left touching the room is made rock
cooled = 0
for c, b in LOOSE.items():
    if b != "lava" or c in SET or not inbox(c):
        continue
    x, y, z = c
    if any((x + i, y + j, z + k) in OPEN or (x + i, y + j, z + k) in RCELL
           for i in range(-3, 4) for j in range(-3, 4) for k in range(-3, 4)):
        SET[c] = "tuff"
        cooled += 1
for c, b in LOOSE.items():
    if c in SET or c in OPEN or not inbox(c):
        continue
    x, y, z = c
    if any((x + dx, y + dy, z + dz) in OPEN for dx, dy, dz in NB):
        SET[c] = "tuff"

# building over the deployed v1: every cell v1 opened that this build does not open is filled with rock
V1 = json.loads((pathlib.Path(__file__).parent / "v1_footprint.json").read_text())
V1_OPEN = {(x, y, z) for x, z, y0, y1 in V1["open"] for y in range(y0, y1 + 1)}
refilled = 0
for c in V1_OPEN:
    if c in OPEN or c in SET:
        continue
    assert inbox(c), ("v1 cell outside the box", c)
    SET[c] = "tuff" if rock_value(c, 0) > 0.42 else "deepslate"
    refilled += 1

# ---------------------------------------------------------------- living light and growth
DECO = {}


def free(c):
    return c in AIR and c not in SET and c not in DECO


def open_for_vine(c):
    """Fruit takes precedence over lichen at the low point of an arch."""
    return c in AIR and c not in SET and (c not in DECO or DECO[c].startswith("glow_lichen"))


def solid(c):
    b = SET.get(c)
    if b is not None:
        return not b.startswith("mangrove_roots")
    return c not in OPEN and c not in DECO


FACE = {(0, 1, 0): "up", (0, -1, 0): "down", (0, 0, -1): "north", (0, 0, 1): "south",
        (1, 0, 0): "east", (-1, 0, 0): "west"}


def lichen(c, faces):
    if not faces or c in KEEP and "down" not in faces:
        return
    wl = ",waterlogged=true" if c in WATER else ""
    DECO[c] = "glow_lichen[" + ",".join(f"{f}=true" for f in sorted(faces)) + wl + "]"


def root_faces(c):
    return {FACE[d] for d in FACE if (c[0] + d[0], c[1] + d[1], c[2] + d[2]) in RCELL
            and not SET[(c[0] + d[0], c[1] + d[1], c[2] + d[2])].startswith("mangrove")}


# lichen lines on the undersides of every arch, dense low and fading upward
for curve, centre, lit in RIBS:
    for i, p in enumerate(curve):
        h = p[1] - FT
        dens = clamp(1.0 - h / LICHEN_TOP) ** 0.8
        if dens <= 0:
            continue
        dp = math.dist(p, centre)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    c = (round(p[0]) + dx, round(p[1]) + dy, round(p[2]) + dz)
                    if not free(c) or math.dist(c, centre) > dp - 0.4:
                        continue                  # only the inside of the arch: where the drip runs
                    faces = root_faces(c)
                    if not faces:
                        continue
                    if n3(c[0], c[1], c[2], 70, 0.45) * 0.5 + 0.5 > dens * LICHEN_DENSITY * lit:
                        continue
                    lichen(c, faces)

# streaks on the wet faces of the trunks, columns and the taproot's lower half
for c, (val, kind) in list(RCELL.items()):
    if kind not in ("tap", "wood"):
        continue
    if c[0] - OX > ARM[0][0] + 2:
        continue                                    # the east arm is gold: its arches carry little cyan
    h = c[1] - FT
    if h > LICHEN_TOP or h < 1 or c[2] - OZ < 3:
        continue                                    # the squeeze at the door stays dark: only the thread underfoot
    for d, fname in FACE.items():
        if d[1] != 0:
            continue
        a = (c[0] - d[0], c[1], c[2] - d[2])           # the air cell beside the face
        if not free(a):
            continue
        streak = n3(c[0] * 1.7, c[1] * 0.15, c[2] * 1.7, 71, 0.6)
        dens = clamp(1.0 - h / LICHEN_TOP) ** 1.5
        thresh = 0.6 - (0.25 if kind == "tap" else 0)
        if streak > thresh + (1 - dens) * 0.5:
            lichen(a, root_faces(a))

# the field's roots catch light on the side that faces the crossing, low down where the water runs
for c in sorted(FIELD_RCELL):
    if c not in RCELL or not -1 <= c[1] - FT <= FIELD_LICHEN_TOP:
        continue
    tx, tz = TX - c[0], TZ - c[2]
    tl = math.hypot(tx, tz) or 1.0
    for d in FACE:
        if d[1] != 0 or (d[0] * tx + d[2] * tz) / tl > -0.5:
            continue
        a = (c[0] - d[0], c[1], c[2] - d[2])
        if free(a) and a not in WATER and n3(*a, 85, 0.5) > -0.25:
            lichen(a, root_faces(a))

# the lit thread underfoot: one faint dot of lichen every few blocks, on alternating edges of the root
ARC = [0.0]
for (pa, pb) in zip(CENTRE, CENTRE[1:]):
    ARC.append(ARC[-1] + math.dist(pa, pb))
for (x, z), c in COL.items():
    if c["kind"] != "core":
        continue
    d, i = path_d(c["u"], c["v"])
    j = min(i + 1, len(CENTRE) - 1)
    tu, tv = CENTRE[j][0] - CENTRE[max(0, j - 1)][0], CENTRE[j][1] - CENTRE[max(0, j - 1)][1]
    side = 1 if (c["u"] - CENTRE[i][0]) * tv - (c["v"] - CENTRE[i][1]) * tu > 0 else -1
    hw = path_half(c["u"], c["v"])
    gap = PATH_DOT_GAP + (1 if c["v"] < 3 or c["u"] > SQUEEZE_U - 1 else 0)
    k = int(ARC[i] // gap)
    feet = (x, FT + 1, z)
    if int(ARC[i]) % gap or feet in DECO or feet in DOOR_CLEAR or (x, FT, z) not in RCELL:
        continue
    if d >= hw - 1.0 and side == (1 if k % 2 else -1):
        DECO[feet] = "glow_lichen[down=true]"

# the wet sides of the path root, where it meets the pools: broken lines of lichen down both edges
for (x, z), c in COL.items():
    a = (x, FT, z)
    if c["kind"] != "flank" or not free(a) or a in WATER or a in DOOR_CLEAR:
        continue
    if n(x, z, 84, 0.45) > FLANK_LICHEN:
        lichen(a, root_faces(a))

# a pair of dots just inside each door, past the open 3 x 4 mouth, so the first step in is lit
for c in [(NORTH_DOOR[0] + k, FT + 1, NORTH_DOOR[2] + 3) for k in (-1, 1)] + \
         [(EAST_DOOR[0] - 3, FT + 1, EAST_DOOR[2] + k) for k in (-1, 1)]:
    assert (c[0], FT, c[2]) in RCELL and c not in DOOR_CLEAR
    DECO[c] = "glow_lichen[down=true]"

# soft mats: moss carpet on the flank tops and the dry edges of the root
for (x, z), c in COL.items():
    if c["kind"] == "flank":
        a = (x, FT, z)
        if free(a) and a not in WATER and solid((x, FT - 1, z)) and n(x, z, 73, 0.4) > -0.2:
            DECO[a] = "moss_carpet"
    elif c["kind"] == "core" and c["v"] > 3:
        d, _ = path_d(c["u"], c["v"])
        a = (x, FT + 1, z)
        if d >= path_half(c["u"], c["v"]) - 0.6 and a not in DECO and a not in DOOR_CLEAR and n(x, z, 74, 0.35) > 0.45:
            DECO[a] = "moss_carpet"

# light in the water
WCOL = collections.defaultdict(list)
for (x, y, z) in WATER:
    WCOL[(x, z)].append(y)


def pickle(x, z, cnt):
    c = COL[(x, z)]
    if "bed" not in c:
        return False
    cell = (x, c["bed"] + 1, z)
    if cell not in WATER or cell in SET or cell in DECO or not solid((x, c["bed"], z)):
        return False
    if SET.get((x, c["bed"], z), "").startswith("mangrove"):
        return False                       # a pickle needs a full top face under it
    DECO[cell] = f"sea_pickle[pickles={cnt},waterlogged=true]"
    return True


spring_cols = [xz for xz, c in COL.items() if c["type"] == "spring"]
nave_cols = [xz for xz, c in COL.items() if c["type"] == "water" and 25 <= c["u"] <= 55 and c["v"] <= 28]
arm_cols = [xz for xz, c in COL.items() if c["type"] == "water" and c["u"] > 50 and abs(c["v"] - CV) < 8]
field_cols = [xz for xz, c in COL.items() if c["type"] == "water" and field_f(c["u"], c["v"]) > 0.05
              and c["r"] > SPRING_R + 2 and not (25 <= c["u"] <= 55 and c["v"] <= 28)]
# the spring: froglights in the shelf at the taproot's foot, pickles on the outer shelf
shelf = [xz for xz in spring_cols if 3.7 < COL[xz]["r"] < SHELF_R and (xz[0], COL[xz]["bed"], xz[1]) not in RCELL
         and (xz[0], COL[xz]["bed"] + 1, xz[1]) in WATER and (xz[0], COL[xz]["bed"] + 1, xz[1]) not in RCELL]
bins = {}
for (x, z) in sorted(shelf, key=lambda xz: n(xz[0], xz[1], 76, 0.9)):
    k = int((math.atan2(z - TZ, x - TX) + math.pi) / (2 * math.pi) * N_SPRING_FROGLIGHTS) % N_SPRING_FROGLIGHTS
    bins.setdefault(k, (x, z))
for (x, z) in bins.values():
    SET[(x, COL[(x, z)]["bed"], z)] = "verdant_froglight"
for (x, z) in spring_cols:
    c = COL[(x, z)]
    if (c["r"] >= DEEP_R or c["r"] < SHELF_R) and n(x, z, 77, 0.8) > -0.1:
        pickle(x, z, 4)
# the nave pools: cyan points, more toward the spring
for (x, z) in nave_cols:
    c = COL[(x, z)]
    p = 0.05 + 0.18 * clamp(1 - (c["r"] - SPRING_R) / 20)
    if n(x, z, 78, 0.45) > 0.35 and rng.random() < p * 3:
        pickle(x, z, 1 if c["r"] > 16 else 2)
for (x, z) in [xz for xz, c in COL.items() if c["type"] == "water" and c["v"] > CV + 3 and c["r"] < SPRING_R + 6]:
    if n(x, z, 82, 0.5) > 0.2:
        pickle(x, z, 2)
for (x, z) in arm_cols:
    if n(x, z, 79, 0.5) > 0.5 and rng.random() < 0.25:
        pickle(x, z, 1)
# the walk's own lamps: pickles in the pools at the foot of the path root, every few blocks a side
_coarse = CENTRE[::4]                             # path_d only looks about three blocks out
edge = sorted(xz for xz, c in COL.items() if c["type"] == "water" and c["v"] > 4
              and min(math.dist((c["u"], c["v"]), p) for p in _coarse) <= path_half(c["u"], c["v"]) + EDGE_PICKLE_REACH)
lit_edge = []
for (x, z) in edge:
    if any(math.hypot(x - a, z - b) < EDGE_PICKLE_GAP for a, b in lit_edge):
        continue
    if pickle(x, z, 4):
        lit_edge.append((x, z))
# the far field: violet under the water, few and half hidden
ff = sorted(field_cols, key=lambda xz: -COL[xz]["r"] + 6 * n(xz[0], xz[1], 80, 0.4))
placed = []
for (x, z) in ff:
    if len(placed) >= N_FIELD_FROGLIGHTS:
        break
    c = COL[(x, z)]
    if any(math.hypot(x - a, z - b) < FIELD_LIGHT_GAP for a, b in placed) or (x, c["bed"], z) in RCELL:
        continue
    SET[(x, c["bed"], z)] = "pearlescent_froglight"
    placed.append((x, z))
# each field root stands over a violet light, so its foot and its wet side catch the glow
root_lit = 0
for (rx, rz) in field_roots:
    cand = [xz for xz in field_cols if 1.0 <= math.hypot(xz[0] - rx, xz[1] - rz) <= 2.6
            and (xz[0], COL[xz]["bed"], xz[1]) not in RCELL and (xz[0], COL[xz]["bed"] + 1, xz[1]) not in RCELL]
    cand.sort(key=lambda xz: (math.hypot(xz[0] - TX, xz[1] - TZ), xz))     # the side facing the crossing
    if cand and not any(math.hypot(cand[0][0] - a, cand[0][1] - b) < 3 for a, b in placed):
        x, z = cand[0]
        SET[(x, COL[(x, z)]["bed"], z)] = "pearlescent_froglight"
        placed.append((x, z))
        root_lit += 1
# and a few at the field's near edge, just across the spring, so the violet leads the eye out to it
near = [xz for xz in field_cols if COL[xz]["r"] < 14.5 and (COL[xz]["v"] > CV + 2 or COL[xz]["u"] < CU - 2)]
for (x, z) in sorted(near, key=lambda xz: n(xz[0], xz[1], 83, 0.5)):
    if sum(1 for a, b in placed if math.hypot(a - TX, b - TZ) < 14.5) >= N_NEAR_VIOLET:
        break
    c = COL[(x, z)]
    if any(math.hypot(x - a, z - b) < FIELD_LIGHT_GAP for a, b in placed) or (x, c["bed"], z) in RCELL:
        continue
    SET[(x, c["bed"], z)] = "pearlescent_froglight"
    placed.append((x, z))

# fruit: glow berries hang from the apex of every arch, at the low point of the hanging chain
def vine(top_cell, bottom_y, berry_from, tip=2):
    """Cave vines from just under top_cell down to bottom_y; berries on the last `tip` cells below berry_from."""
    x, y0, z = top_cell
    cells = []
    for y in range(y0 - 1, bottom_y - 1, -1):
        c = (x, y, z)
        if not open_for_vine(c) or c in WATER or c in KEEP:
            break
        cells.append(c)
    if not cells:
        return 0
    for i, c in enumerate(cells):
        berries = "true" if c[1] <= berry_from and i >= len(cells) - tip else "false"
        last = i == len(cells) - 1
        DECO[c] = f"cave_vines[age=25,berries={berries}]" if last else f"cave_vines_plant[berries={berries}]"
    return len(cells)


def undersides(curve, hmin, hmax):
    """Root cells of a rib with open air under them, between two heights above the floor."""
    out = set()
    for p in curve:
        if not hmin <= p[1] - FT <= hmax:
            continue
        for dx in (-1, 0, 1):
            for dy in (-2, -1, 0, 1):
                for dz in (-1, 0, 1):
                    c = (round(p[0]) + dx, round(p[1]) + dy, round(p[2]) + dz)
                    if c in RCELL and open_for_vine((c[0], c[1] - 1, c[2])) and hmin <= c[1] - FT <= hmax:
                        out.add(c)
    return sorted(out, key=lambda c: (-c[1], c))


n_vines = 0
# the nave: vines at each transverse arch's apex, a row of lamps on the centreline
for curve, centre, _ in RIBS[:len(BAY_LINES) * 3:3]:
    cells = [c for c in undersides(curve, 24, 31) if abs(c[0] - TX) <= 1]
    for c in sorted(cells, key=lambda c: (abs(c[0] - TX), -c[1]))[:N_NAVE_VINES]:
        n_vines += vine(c, FT + NAVE_VINE_FOOT + (c[0] + c[2]) % 3, FT + BERRY_TOP) > 0
# the aisles: shorter vines from the aisle arches' apex
for curve, centre, _ in [r for i, r in enumerate(RIBS[:len(BAY_LINES) * 3]) if i % 3]:
    for c in undersides(curve, 12.5, 15.5)[:1]:
        n_vines += vine(c, FT + 6, FT + 11) > 0
# the east arm: the gold thickens; fruit to head height under every arch
for (au, H), curve in zip(ARM, ARM_RIBS):
    cells = undersides(curve, H * 0.5, H + 1)
    keep = [c for c in cells if c[1] - FT >= H - 1.5] + [c for c in cells if c[1] - FT < H - 1.5 and rng.random() < 0.5]
    for c in keep:
        n_vines += vine(c, FT + 4 + (0 if abs(c[2] - TZ) < 2 else rng.randint(0, 2)), FT + BERRY_TOP, tip=4) > 0
# the crossing: a few vines from the crossing ribs, cyan and gold together
for curve, centre, _ in RIBS:
    if centre == W(CU, 0, CV):
        for c in undersides(curve, 17, 24)[:2]:
            n_vines += vine(c, FT + 7, FT + BERRY_TOP) > 0

# the vault: dry, dark, pale hair roots; nothing glows
for (x, z), c in COL.items():
    y = c["top"]
    cell = (x, y, z)
    if not free(cell) or not solid((x, y + 1, z)) or cell in KEEP:
        continue
    h = y - FT
    r = rng.random()
    if 8 < h <= HANG_TOP and r < P_ROOT_TANGLE:
        for i in range(rng.randint(1, 3)):          # a tangle of fine roots breaking through
            cc = (x, y - i, z)
            if not free(cc) or cc in KEEP:
                break
            SET[cc] = "mangrove_roots"
            AIR.discard(cc)
    elif r < (P_HANGING_ROOTS if h <= HANG_TOP else P_HANGING_HIGH):
        DECO[cell] = "hanging_roots"
# mist over the spring: a few spore blossoms tucked under the crossing ribs
sb = 0
for c in sorted(RCELL, key=lambda c: n3(*c, 81, 0.7)):
    if sb >= N_SPORE_BLOSSOMS:
        break
    h = c[1] - FT
    r = math.hypot(c[0] - TX, c[2] - TZ)
    below = (c[0], c[1] - 1, c[2])
    if 20 < h < 27 and 6 < r < 11 and free(below) and RCELL[c][1] == "wood":
        DECO[below] = "spore_blossom"
        sb += 1
# a few hanging roots under the lower limbs
for c, (val, kind) in RCELL.items():
    below = (c[0], c[1] - 1, c[2])
    if kind == "wood" and free(below) and below not in KEEP and 5 < (c[1] - FT) <= HANG_TOP \
            and rng.random() < P_UNDER_ROOTS:
        DECO[below] = "hanging_roots"

# ---------------------------------------------------------------- checks
def walkable(c):
    x, y, z = c
    def clear(q):
        if q in WATER:
            return False
        b = SET.get(q)
        if b is not None:
            return False
        return q in AIR
    return clear(c) and clear((x, y + 1, z)) and solid((x, y - 1, z)) and (x, y - 1, z) not in WATER


def bfs(start, goal, level=False):
    seen = {start: None}
    q = collections.deque([start])
    while q:
        c = q.popleft()
        if c == goal:
            break
        x, y, z = c
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in ((0,) if level else (0, 1, -1)):
                nc = (x + dx, y + dy, z + dz)
                if nc in seen or not inbox(nc) or not walkable(nc):
                    continue
                if dy == 1 and not (x, y + 2, z) in AIR:
                    continue
                if dy == -1 and not (x + dx, y + 1, z + dz) in AIR:
                    continue
                seen[nc] = c
                q.append(nc)
                break
    if goal not in seen:
        return None
    path, c = [], goal
    while c:
        path.append(c)
        c = seen[c]
    return path[::-1]


for c in DOOR_CLEAR:
    assert c in AIR and c not in SET and c not in DECO, ("door mouth must be air, 3 wide and 4 high", c)


def roomy(c):
    """A 3 x 3 footprint of floor with four clear cells over each: a comfortable passage cell."""
    x, y, z = c
    for i in (-1, 0, 1):
        for k in (-1, 0, 1):
            q = (x + i, y, z + k)
            if not solid((q[0], y - 1, q[2])) or (q[0], y - 1, q[2]) in WATER:
                return False
            for j in range(DOOR_H):
                r = (q[0], y + j, q[2])
                if r not in AIR or r in SET or r in WATER:
                    return False
    return True


def bfs_roomy(start, goal):
    seen, q = {start}, collections.deque([(start, 0)])
    while q:
        c, dist = q.popleft()
        if c == goal:
            return dist
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nc = (c[0] + dx, c[1], c[2] + dz)
            if nc not in seen and roomy(nc):
                seen.add(nc)
                q.append((nc, dist + 1))
    return None
assert all(COL[xz]["r"] > SPRING_R + 0.5 for xz, c in COL.items() if c["kind"] == "core"), "the path crosses the spring"
ROUTE = bfs(NORTH_DOOR, EAST_DOOR, level=True)
assert ROUTE, "no level walkable route from the north door to the east door"
ANY = bfs(NORTH_DOOR, EAST_DOOR)
assert ANY
# the same walk for a 3-wide, 4-high body, from one block inside each door
ROOMY = bfs_roomy((NORTH_DOOR[0], FT + 1, NORTH_DOOR[2] + 1), (EAST_DOOR[0] - 1, FT + 1, EAST_DOOR[2]))
assert ROOMY, "no 3-wide, 4-high passage from door to door"

# still water: every water cell is held by water or solid on its four sides and below
WL = {c for c, b in DECO.items() if "waterlogged=true" in b} | {c for c, b in SET.items() if "waterlogged=true" in b}
for (x, y, z) in WATER:
    if (x, y, z) in SET and (x, y, z) not in WL:
        continue
    for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
        c = (x + dx, y + dy, z + dz)
        ok = c in WATER or solid(c) or c in WL or c in SET
        assert ok, ("water would flow", (x, y, z), "into", c, SET.get(c), DECO.get(c), c in AIR)
for c, b in DECO.items():
    if "waterlogged=true" not in b:
        assert c not in WATER, ("dry decoration placed in water", c, b)

# nothing outside the box; no loose cell touches the room
allcells = set(SET) | AIR | WATER | set(DECO)
assert all(inbox(c) for c in allcells), "a cell outside the box"
for c, b in LOOSE.items():
    if c in SET or c in OPEN:
        continue
    x, y, z = c
    assert not any((x + dx, y + dy, z + dz) in OPEN for dx, dy, dz in NB), ("loose cell touching the room", c, b)

# no glow above the lower two thirds; lichen only on roots, never on dry rock
for c, b in DECO.items():
    if b.startswith("glow_lichen"):
        assert c[1] - FT <= LICHEN_TOP + 1 or "down=true" in b, ("lichen in the crown", c)
        assert any((c[0] + d[0], c[1] + d[1], c[2] + d[2]) in RCELL for d in NB6) or "down=true" in b, ("lichen on rock", c)
    if "berries=true" in b:
        assert c[1] - FT <= BERRY_TOP, ("fruit in the crown", c)

# real changes of level: the pools step down toward the spring, which is lowest
levels = collections.Counter(c["surf"] for c in COL.values() if c["type"] in ("water", "rim", "spring"))
field_levels = {c["surf"] for c in COL.values() if c["type"] in ("water", "rim") and field_f(c["u"], c["v"]) > 0.1}
assert len(field_levels) >= 3, field_levels
assert min(levels) == SPRING_L and all(COL[xz]["surf"] == SPRING_L for xz in spring_cols)
assert all(c["surf"] > SPRING_L for c in COL.values() if c["type"] in ("water", "rim")), "a pool as low as the spring"


def region(c):
    u, v = c[0] - OX, c[2] - OZ
    if v < 5.5:
        return "narthex"
    if u > 52 and abs(v - CV) < 9:
        return "arm"
    if math.hypot(u - CU, v - CV) < 15:
        return "crossing"
    if 25 <= u <= 55 and v < 26:
        return "nave"
    return "field"


# no trapped colour: every accent shows in at least two parts of the room
ACCENT = {"cyan": ("sea_pickle", "glow_lichen", "verdant_froglight"), "gold": ("cave_vines",),
          "violet": ("pearlescent_froglight", "spore_blossom"), "pale rim": ("calcite",),
          "moss": ("moss_block", "moss_carpet")}
acc = {}
for name, prefixes in ACCENT.items():
    where = {region(c) for c, b in list(DECO.items()) + list(SET.items())
             if b.startswith(prefixes) and ("berries=true" in b or not b.startswith("cave_vines"))}
    acc[name] = sorted(where)
    assert BLOCKOUT or len(where) >= 2, ("trapped colour", name, where)

# busy check: along every row of visible surface, no 4-block window holds more than three blocks
busy, windows = 0, 0
surf = {c: b.split("[")[0] for c, b in SET.items() if any((c[0] + d[0], c[1] + d[1], c[2] + d[2]) in AIR for d in NB6)}
for ax in (0, 2):
    rows = collections.defaultdict(list)
    for c, b in surf.items():
        rows[(c[1], c[2 - ax])].append((c[ax], b))
    for row in rows.values():
        row.sort()
        for i in range(len(row) - 3):
            if row[i + 3][0] - row[i][0] != 3:
                continue
            windows += 1
            busy += len({b for _, b in row[i:i + 4]}) > 3
BUSY = busy / max(1, windows)
assert BUSY < 0.02, ("block vomit", BUSY)

# light: block light by flood, to check the thread along the route and the dark crown
EMIT = {"glow_lichen": 7, "cave_vines": 14, "verdant_froglight": 15, "pearlescent_froglight": 15}


def emit(b):
    if b.startswith("sea_pickle"):
        k = int(b.split("pickles=")[1][0])
        return 3 + 3 * k
    if b.startswith(("cave_vines", "cave_vines_plant")):
        return 14 if "berries=true" in b else 0
    for k, v in EMIT.items():
        if b.startswith(k):
            return v
    return 0


LIGHT = collections.defaultdict(int)
q = collections.deque()
for c, b in list(DECO.items()) + list(SET.items()):
    e = emit(b)
    if e and e > LIGHT[c]:
        LIGHT[c] = e
        q.append(c)
while q:
    c = q.popleft()
    L = LIGHT[c]
    for dx, dy, dz in NB:
        nc = (c[0] + dx, c[1] + dy, c[2] + dz)
        if nc not in OPEN or (nc in SET and not SET[nc].startswith("mangrove")):
            continue
        nl = L - 1
        if nl > LIGHT[nc]:
            LIGHT[nc] = nl
            q.append(nc)

# ---------------------------------------------------------------- emit
def boxes(cells):
    """Merge cells of one block into fill boxes: runs in y, then x, then z."""
    by = collections.defaultdict(list)
    for (x, y, z) in cells:
        by[(x, z)].append(y)
    runs = collections.defaultdict(list)          # (z, y0, y1) -> xs
    for (x, z), ys in by.items():
        ys.sort()
        i = 0
        while i < len(ys):
            j = i
            while j + 1 < len(ys) and ys[j + 1] == ys[j] + 1:
                j += 1
            runs[(z, ys[i], ys[j])].append(x)
            i = j + 1
    xr = collections.defaultdict(list)            # (x0, x1, y0, y1) -> zs
    for (z, y0, y1), xs in runs.items():
        xs.sort()
        i = 0
        while i < len(xs):
            j = i
            while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1 and (xs[j + 1] - xs[i] + 1) * (y1 - y0 + 1) <= 4096:
                j += 1
            xr[(xs[i], xs[j], y0, y1)].append(z)
            i = j + 1
    out = []
    for (x0, x1, y0, y1), zs in xr.items():
        zs.sort()
        i = 0
        while i < len(zs):
            j = i
            vol = (x1 - x0 + 1) * (y1 - y0 + 1)
            while j + 1 < len(zs) and zs[j + 1] == zs[j] + 1 and vol * (zs[j + 1] - zs[i] + 1) <= 32768:
                j += 1
            out.append((x0, y0, zs[i], x1, y1, zs[j]))
            i = j + 1
    return out


def fills(cellmap):
    grp = collections.defaultdict(list)
    for c, b in cellmap.items():
        grp[b].append(c)
    out = []
    for b in sorted(grp):
        for (x0, y0, z0, x1, y1, z1) in sorted(boxes(grp[b]), key=lambda t: (t[1], t[0], t[2])):
            if (x0, y0, z0) == (x1, y1, z1):
                out.append(f"setblock {x0} {y0} {z0} minecraft:{b}")
            else:
                out.append(f"fill {x0} {y0} {z0} {x1} {y1} {z1} minecraft:{b}")
    return out


HANG = ("cave_vines", "hanging_roots", "spore_blossom")
solids = fills({c: b for c, b in SET.items() if c not in WATER or "waterlogged=true" not in b})
carve = fills({c: "air" for c in AIR if c not in SET})
water = fills({c: "water" for c in WATER if c not in SET})
wl_set = [f"setblock {c[0]} {c[1]} {c[2]} minecraft:{b}" for c, b in sorted(SET.items(), key=lambda kv: kv[0][1])
          if c in WATER and "waterlogged=true" in b]
cmd = lambda c, b: f"setblock {c[0]} {c[1]} {c[2]} minecraft:{b}"
up = [cmd(c, b) for c, b in sorted(DECO.items(), key=lambda kv: (kv[0][1], kv[0])) if not b.startswith(HANG)]
down = [cmd(c, b) for c, b in sorted(DECO.items(), key=lambda kv: (-kv[0][1], kv[0])) if b.startswith(HANG)]
# v1's growth comes off first, in an order that never leaves a vine, lichen or pickle without its support
# (a block that loses its support drops as an item); waterlogged growth gives way to water
v1_flat = [g for g in V1["growth"] if not g[3].startswith(HANG) and not g[3].startswith("mangrove_roots")]
v1_hang = sorted((g for g in V1["growth"] if g[3].startswith(HANG)), key=lambda g: (g[1], g[0], g[2]))
clear_v1 = [cmd(g[:3], "water" if "waterlogged=true" in g[3] else "air") for g in v1_flat] + \
           [cmd(g[:3], "air") for g in v1_hang]
lines = (["# rootcathedral: the Root Cathedral (adventure/rootcathedral/generate.py)",
          "# clear the v1 build's growth"] + clear_v1 + ["# shell, rims and roots"]
         + solids + ["# the carve"] + carve + ["# the water"] + water + wl_set
         + ["# growth and living light, bottom up"] + up + ["# hanging growth, top down"] + down)
CHUNK = 30000
files = [lines[i:i + CHUNK] for i in range(0, len(lines), CHUNK)]
for i, part in enumerate(files):
    (OUT / f"build_{i}.mcfunction").write_text("\n".join(part) + "\n")

route_light = [LIGHT.get(c, 0) for c in ROUTE]
dark_run, run = 0, 0
for L in route_light:
    run = run + 1 if L < 3 else 0
    dark_run = max(dark_run, run)
crown = [LIGHT.get(c, 0) for c in AIR if c[1] - FT > 24]
counts = collections.Counter(b.split("[")[0] for b in DECO.values())
counts.update(b.split("[")[0] for b in SET.values() if "froglight" in b)
chunks = sorted({(x >> 4, z >> 4) for (x, y, z) in allcells})
print(f"{len(lines)} commands in {len(files)} files ({', '.join(str(len(p)) for p in files)}): solids {len(solids)}, "
      f"carve {len(carve)}, water {len(water) + len(wl_set)}, growth {len(up) + len(down)}")
print(f"over v1: {len(clear_v1)} growth cells cleared first, {refilled} v1-open cells refilled with rock")
print(f"air {len(AIR)}, water {len(WATER)}, roots {len(RCELL)}, shell {len(ROLE)}, lava cooled {cooled}, "
      f"vines {n_vines}, field roots {len(field_roots)}")
walk = [LIGHT.get((x, FT + 1, z), 0) for (x, z), c in COL.items() if c["kind"] == "core"]
print(f"3-wide 4-high BFS door to door: {ROOMY} steps; light over the whole walk ({len(walk)} cells): "
      f"min {min(walk)}, mean {sum(walk) / len(walk):.1f}; air above the floor's half height (h > 17): "
      f"{sum(1 for c in AIR if c[1] - FT > 17)}")
print(f"route {len(ROUTE)} cells level door to door (any-step BFS {len(ANY)}); light along it min {min(route_light)}, "
      f"mean {sum(route_light) / len(route_light):.1f}, longest run under 3: {dark_run}; "
      f"crown cells lit: {sum(1 for L in crown if L > 0)}/{len(crown)}, max {max(crown) if crown else 0}")
print("growth:", dict(counts.most_common()))
print(f"field roots lit from below: {root_lit}/{len(field_roots)}; east arm half-spans:",
      {H: round(arm_hw(H), 2) for _, H in ARM}, "| low fingers:", sorted(LOW))
print(f"root cells held out of the route's 3 x 4 clearance: {sum(NOTCHED.values())} in {len(NOTCHED)} columns")
print("roots by kind:", dict(collections.Counter(k for _, k in RCELL.values()).most_common()),
      "| vault tangles:", sum(1 for c, b in SET.items() if b == "mangrove_roots" and c not in RCELL))
print("blocks placed:", dict(collections.Counter(b.split("[")[0] for b in list(SET.values()) + list(DECO.values())).most_common()))
print(f"review: pool levels {dict(sorted(levels.items()))}, field levels {sorted(field_levels)}; "
      f"accents {acc}; busy windows {busy}/{windows} ({BUSY:.2%}); specks dropped {len(specks)}, pits filled {len(pits)}")
print("chunks:", " ".join(f"{a},{b}" for a, b in chunks))
# a dump for the preview renderer and review (not part of the build)
dump = pathlib.Path(sys.argv[sys.argv.index("--dump") + 1]) if "--dump" in sys.argv else None
if dump:
    dump.write_text(json.dumps({"route": ROUTE, "light": {f"{c[0]},{c[1]},{c[2]}": L for c, L in LIGHT.items() if L}}))
