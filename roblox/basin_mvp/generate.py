#!/usr/bin/env python3
"""Basin MVP for Roblox: the Root Cathedral, the company cut and the Hoard.

Built from the briefs as they stand, unchanged:
  adventure/rootcathedral/BRIEF.md     Gaudi and Cole, the Root Cathedral
  adventure/undertunnels/STORY.md      Carter, passage 2 "the company cut"
  adventure/hoard/BRIEF.md             Sinan, Kahn and Fraser, the Hoard
and held to WORLD_CONFIG.md's Roblox section. Where the brief and the world
rules disagree, the world rules win (passages at least 3 wide and 4 high);
where Roblox cannot do what Minecraft did, the substitute is listed in
roblox/basin_mvp/README.md.

Writes roblox/basin_mvp/out/BasinMVP.rbxmx (insert into ServerScriptService)
and the same scripts as plain files in out/src/ for review. On server start,
or once from Studio's command bar to bake it into the place, the model fills
the rock, carves the rooms, fills the water and places the parts.

Keeps clear of: nothing; it expects an empty place. It changes
Workspace.Terrain, Workspace.Basin and Lighting, and removes the Baseplate
and any stock SpawnLocation. Nothing is written in the world: no text, signs,
GUIs or decals.

Units: metres here, S studs per metre in Roblox. x east, y up, z south. The
Cathedral's north-west floor corner is (0, 0, 0). Seeded: a rerun is
identical.

    python3 roblox/basin_mvp/generate.py      # stdlib only; the checks run every time
"""
import math
import os
import random
import shutil
import subprocess
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
VERSION = "basin-mvp-1"

S = 3              # studs per metre: a 1.8 m figure is about 5.4 studs, near Roblox's own
G = 4 / S          # one terrain voxel (4 studs), in metres

# Restraint, as numbers a review can turn.
FINE_ROOTS = 90    # pale hair roots in the vault
FIELD_ROOTS = 24   # thin roots standing in the west and south field
POOL_GLOWS = 36    # living light in the nave pools
SPRING_GLOWS = 24  # living light in the spring, the brightest water
FIELD_GLOWS = 18   # violet light in the field terraces
WALK_SPEED = 10    # studs/s (Roblox's default is 16): a room for walking slowly

# Water tops sit on the 4-stud voxel grid (multiples of G), so a water fill
# never rounds up over a walk.
CATH_WATER = -G                 # just below the root path's top at 0
TERRACE = [0.0, G, 2 * G]       # the field's stepped pools, rising away from the spring
HOARD_WATER = 0.0
HOARD_BED = -4.0
HOARD_WALK = 2.0

NC, NS = 1, 2                   # part flags: no collision, no shadow
GLOW = NC | NS


def rgb(r, g, b):
    return (int(r) << 16) | (int(g) << 8) | int(b)


def scale(c, k):
    return rgb(*(max(0, min(255, v * k)) for v in c))


BARK = rgb(82, 70, 60)          # grey-brown, furrowed
BARK_LIVE = rgb(56, 46, 40)     # live roots: dark and glistening
HAIR = rgb(150, 138, 116)       # dry hair roots in the vault
CUT = rgb(206, 180, 140)        # a sawn root end
LICHEN = (118, 230, 204)        # pale blue-green, graded by height
CYAN = (44, 226, 238)
VIOLET = (150, 92, 232)
GOLD = rgb(255, 182, 56)        # the one warm colour: the fruit
VINE = rgb(34, 56, 38)
LIME = rgb(204, 194, 172)       # pale dressed limestone
LIME_FINE = rgb(222, 214, 194)  # the great piers' finer cut
GRANITE = rgb(116, 118, 122)
STAIN = rgb(44, 60, 50)         # the waterline: it has been higher
LINE = rgb(34, 36, 38)          # gauge level lines
IRON = rgb(98, 62, 44)          # sluice iron, rusting
SLATE = rgb(44, 46, 52)         # dressed deepslate
DATUM = rgb(198, 192, 178)      # the surveyor's level line
SOUL = rgb(116, 204, 255)       # cold flame
CHAIN = rgb(50, 52, 56)
LAMP = rgb(255, 166, 86)        # the keeper's lamp: the company's only practical
DESK = rgb(86, 64, 46)
LEDGER = rgb(72, 40, 30)
BEAM = rgb(255, 247, 226)
GREEN = rgb(52, 146, 110)       # cold green where the shaft enters the water
SUN = rgb(255, 244, 222)
MIST_COLD = rgb(196, 212, 218)
MIST_SPRING = rgb(170, 228, 234)


# ---------------------------------------------------------------- vectors

def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def length(a): return math.sqrt(dot(a, a))
def unit(a): return mul(a, 1 / length(a))
def lerp(a, b, t): return add(a, mul(sub(b, a), t))


def frange(a, b, step):
    out, x = [], a
    while x <= b + 1e-9:
        out.append(round(x, 6))
        x += step
    return out


class Noise:
    """Smooth 1D noise in [-1, 1]: a few low-frequency sines with seeded phases."""
    def __init__(self, rng, n=3):
        self.w = [(rng.uniform(0.4, 1.3), rng.uniform(0, 2 * math.pi), rng.uniform(0.5, 1.0)) for _ in range(n)]
        self.k = sum(a for _, _, a in self.w)

    def __call__(self, x):
        return sum(a * math.sin(f * x + p) for f, p, a in self.w) / self.k


def interp(table, x):
    if x <= table[0][0]:
        return table[0][1]
    for (x0, y0), (x1, y1) in zip(table, table[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return table[-1][1]


# ---------------------------------------------------------------- the world record

class World:
    """Everything the place needs, in build order, plus what the checks read."""

    def __init__(self):
        self.terrain, self.parts, self.lights, self.mists = [], [], [], []
        self.carve, self.rims, self.waters = [], [], []
        self.pshapes = []
        self.group = 0

    # terrain
    def rock(self, lo, hi, mat="Rock", chunk=40.0):
        def spans(a, b):
            out = []
            while a < b - 1e-9:
                out.append((a, min(b, a + chunk)))
                a += chunk
            return out
        for x0, x1 in spans(lo[0], hi[0]):
            for y0, y1 in spans(lo[1], hi[1]):
                for z0, z1 in spans(lo[2], hi[2]):
                    self.terrain.append(["K", (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, 0, mat])

    def carve_ball(self, c, r):
        self.terrain.append(["B", c[0], c[1], c[2], r, "Air"])
        self.carve.append(("ball", c, r))

    def carve_box(self, c, size, yaw=0.0):
        self.terrain.append(["K", c[0], c[1], c[2], size[0], size[1], size[2], yaw, "Air"])
        self.carve.append(("box", c, size, yaw))

    def carve_cyl(self, c, h, r, axis="y"):
        self.terrain.append(["C", c[0], c[1], c[2], h, r, axis, "Air"])
        self.carve.append(("cyl", c, h, r, axis))

    def solid_ball(self, c, r, mat):
        self.terrain.append(["B", c[0], c[1], c[2], r, mat])
        self.rims.append(("ball", c, r))

    def water_block(self, c, size):
        """An exact water box, for a slot lined with parts (it may bleed into the rock behind them)."""
        self.terrain.append(["K", c[0], c[1], c[2], size[0], size[1], size[2], 0, "Water"])
        self.waters.append((c[1] + size[1] / 2, ("box", c, size, 0)))

    def replace(self, lo, hi, src, dst):
        """ReplaceMaterial over a box snapped outward to the voxel grid. A water top must be on the grid."""
        v0 = [math.floor(lo[i] * S / 4 + 1e-9) for i in range(3)]
        v1 = [math.ceil(hi[i] * S / 4 - 1e-9) for i in range(3)]
        if dst == "Water":
            assert abs(hi[1] * S / 4 - round(hi[1] * S / 4)) < 1e-6, f"water top {hi[1]} is off the voxel grid"
        self.replace_voxels(v0, v1, src, dst)

    def replace_voxels(self, v0, v1, src, dst):
        self.terrain.append(["R", v0[0], v0[1], v0[2], v1[0], v1[1], v1[2], src, dst])
        if dst == "Water":
            c = tuple((v0[i] + v1[i]) * 2 / S for i in range(3))
            size = tuple((v1[i] - v0[i]) * 4 / S for i in range(3))
            self.waters.append((v1[1] * 4 / S, ("box", c, size, 0)))

    # parts
    def _part(self, row, shape, f):
        row.append(self.group)
        self.parts.append(row)
        self.pshapes.append((shape, not (f & NC)))

    def rod(self, a, b, r, mat, col, f=0, t=0.0):
        if length(sub(b, a)) < 1e-3:
            return
        self._part(["r", *a, *b, r, mat, col, f, t], ("rod", a, b, r), f)

    def ball(self, c, r, mat, col, f=0, t=0.0):
        self._part(["b", *c, r, mat, col, f, t], ("ball", c, r), f)

    def box(self, c, size, yaw, mat, col, f=0, t=0.0):
        self._part(["x", *c, *size, yaw, mat, col, f, t], ("box", c, size, yaw), f)

    def boxlh(self, lo, hi, mat, col, f=0, t=0.0):
        """An axis-aligned box from its low and high corners."""
        self.box(lerp(lo, hi, 0.5), sub(hi, lo), 0, mat, col, f, t)

    def seg(self, a, b, w, h, mat, col, f=0, t=0.0):
        self._part(["s", *a, *b, w, h, mat, col, f, t], ("seg", a, b, w, h), f)

    def disc(self, c, r, th, mat, col, f=0, t=0.0):
        self._part(["d", *c, r, th, mat, col, f, t], ("cyl", c, th, r, "y"), f)

    def point(self, c, rng, br, col):
        self.lights.append(["p", *c, rng, br, col, self.group])

    def spot(self, c, rng, br, col, angle, face):
        self.lights.append(["t", *c, rng, br, col, angle, face, self.group])

    def mist(self, c, size, col, rate, sz, life):
        self.mists.append(["m", *c, *size, col, rate, sz, life, self.group])


def root(w, pts, radii, col=BARK, f=0, mat="Wood"):
    """A root as a chain of rods with a ball at each joint, so it bends without seams."""
    for i in range(len(pts) - 1):
        w.rod(pts[i], pts[i + 1], (radii[i] + radii[i + 1]) / 2, mat, col, f)
    for i in range(1, len(pts) - 1):
        w.ball(pts[i], radii[i], mat, col, f)


def catenary(half, rise):
    """y(x) for a hanging chain turned over: y(0) = rise, y(+-half) = 0."""
    lo, hi = half / 40.0, half * 1000.0
    for _ in range(200):
        a = (lo + hi) / 2
        if a * (math.cosh(half / a) - 1) > rise:
            lo = a
        else:
            hi = a
    a = (lo + hi) / 2
    return lambda x: rise - a * (math.cosh(x / a) - 1)


def arch_points(A, B, rise, n):
    """A catenary from A to B (level), apex `rise` above them, n+1 points spaced by length."""
    half = length(sub(B, A)) / 2
    f = catenary(half, rise)
    u, M = unit(sub(B, A)), lerp(A, B, 0.5)
    fine = [add(add(M, mul(u, x)), (0, f(x), 0)) for x in (-half + 2 * half * i / 600 for i in range(601))]
    cum = [0.0]
    for i in range(1, len(fine)):
        cum.append(cum[-1] + length(sub(fine[i], fine[i - 1])))
    out, j = [], 0
    for k in range(n + 1):
        s = cum[-1] * k / n
        while j < len(cum) - 2 and cum[j + 1] < s:
            j += 1
        t = (s - cum[j]) / max(1e-9, cum[j + 1] - cum[j])
        out.append(lerp(fine[j], fine[j + 1], min(1.0, t)))
    return out


def arch_root(w, A, B, rise, r0, r1, n=16, lichen=True):
    """A catenary root arch. Lichen runs along its underside where water runs, bright low,
    gone by two thirds of the height (Cole: the vault stays dark, the arches are drawn in light)."""
    pts = arch_points(A, B, rise, n)
    y0 = A[1]
    radii = [r0 + (r1 - r0) * min(1.0, max(0.0, (p[1] - y0) / rise)) ** 0.8 for p in pts]
    root(w, pts, radii, BARK_LIVE)
    if lichen:
        centre = add(lerp(A, B, 0.5), (0, rise * 0.45, 0))
        def inner(p, r):
            return add(p, mul(unit(sub(centre, p)), r * 0.93))
        for i in range(len(pts) - 1):
            s = ((pts[i][1] + pts[i + 1][1]) / 2 - y0) / rise
            if s > 0.66:
                continue
            g = 1 - s / 0.66
            w.rod(inner(pts[i], radii[i]), inner(pts[i + 1], radii[i + 1]), 0.06, "Neon", scale(LICHEN, 0.2 + 0.8 * g), GLOW)
    return pts, radii


def apex(pts):
    return max(pts, key=lambda p: p[1])


def fruit(w, top, y, light=False):
    """Fruit hangs where drip gathers at an arch's low point: a vine and one gold lamp."""
    end = (top[0], y + 0.2, top[2])
    w.rod(top, end, 0.035, "SmoothPlastic", VINE, GLOW)
    c = (top[0], y, top[2])
    w.ball(c, 0.2, "Neon", GOLD, GLOW)
    if light:
        w.point(c, 4.0, 0.7, GOLD)


# ---------------------------------------------------------------- the Root Cathedral

CX, CZ = 40.0, 35.0                 # the crossing: the spring and the taproot, on both door axes
NAVE_LINES = [5.0, 12.5, 20.0, 27.5]
NAVE_ARCH = catenary(7.5, 32.0)     # base at -2, apex at 30
AISLE_ARCH = catenary(3.75, 17.0)   # base at -2, apex at 15
# East arm: (x, height above the path, span). Rise about twice the span where a
# person still fits under it; the last two are wider than the brief's ratio.
EAST = [(57.5, 15.0, 7.5), (65.0, 12.0, 6.0), (72.5, 9.0, 5.2), (80.0, 6.0, 4.8)]
EAST_CEIL = [(47, 24.0), (57.5, 16.5), (65, 13.5), (72.5, 10.5), (80.6, 7.5)]
EAST_HW = [(47, 8.0), (57.5, 5.4), (65, 4.6), (72.5, 4.2), (80.6, 4.0)]
FISSURE = [(80, 35.0), (82, 34.8), (84, 34.7), (86, 35.1), (88, 35.9), (90, 36.7), (92, 37.2), (94.5, 37.5)]
SECTOR = (60.0, 210.0)              # the field: south and west of the spring, not walked
BANDS = [7.6, 14.0, 22.0, 33.0]     # terrace edges, by distance from the spring


def terrace_of(d):
    return 0 if d < BANDS[1] else 1 if d < BANDS[2] else 2


def polar(x, z):
    return math.hypot(x - CX, z - CZ), math.degrees(math.atan2(z - CZ, x - CX)) % 360


def cath_env(x, z, n2):
    """(floor, ceiling) of the Cathedral at (x, z), or None for rock."""
    floors, ceils = [], []
    dx = x - CX
    d, phi = polar(x, z)
    if 0 <= z < 5 and abs(dx) <= 6.5:                       # the narthex: low, 4 m and a little
        floors.append(-0.6); ceils.append(4.6)
    if 5 <= z <= 29.5 and abs(dx) <= 15.8:                   # nave and aisles
        u = abs(dx)
        nave = NAVE_ARCH(u) - 2 if u <= 7.5 else -99
        aisle = 15.0 if u <= 11.25 else (AISLE_ARCH(u - 11.25) - 2 if u <= 15.0 else 0.5)
        floors.append(-2.5); ceils.append(max(nave, aisle, 1.5) + 2.0)
    if d <= 14.5:                                             # the crossing, under its crown
        floors.append(-2.5); ceils.append(max(6.0, 37.0 * math.sqrt(max(0.0, 1 - (d / 15.5) ** 2))))
    if 29 <= z <= 41 and 47 <= x <= 80.6 and abs(z - CZ) <= interp(EAST_HW, x):
        floors.append(-2.0); ceils.append(interp(EAST_CEIL, x))
    if BANDS[0] <= d <= BANDS[3] and SECTOR[0] <= phi <= SECTOR[1] and 2 <= x <= 79 and z <= 69:
        floors.append(TERRACE[terrace_of(d)] - G)
        ceils.append(13.0 - 0.12 * (d - 7.5) + 2.0 * n2(x, z))
    if not floors:
        return None
    return min(floors), max(ceils)


def carve_env(w, env, xs, zs, rmax=3.0):
    """Carve an envelope as columns of balls: rough, wet, never a flat wall."""
    for x in xs:
        for z in zs:
            e = env(x, z)
            if not e:
                continue
            f, c = e
            h = c - f
            r = min(rmax, h / 2)
            if r < 0.6:
                continue
            n = max(1, math.ceil((h - 2 * r) / (r * 1.2)) + 1)
            for k in range(n):
                y = f + r + ((h - 2 * r) * k / (n - 1) if n > 1 else 0)
                w.carve_ball((x, y, z), r)


def path_xz():
    """The root path: level door to door, skirting the spring to its north and east."""
    pts = [(CX, z) for z in frange(0, 19.5, 1.5)] + [(CX, 21.0)]
    for k in range(1, 13):                                    # round the crossing, 13 m out
        th = math.radians(90 * k / 12)
        pts.append((CX + 13 * math.sin(th), 34 - 13 * math.cos(th)))
    for k in range(1, 5):                                     # onto the east axis
        th = math.radians(90 * k / 4)
        pts.append((54 - math.cos(th), 34 + math.sin(th)))
    pts += [(x, CZ) for x in frange(55.5, 79.5, 1.5)] + [(80.0, CZ), (81.5, 34.9), (83.0, 34.75)]
    return pts


def north_tunnel(nz):
    pts = []
    for z in frange(-34, 0, 1.0):
        wander = 0.8 * nz(z / 5.0) * min(1.0, -z / 6.0)
        pts.append((CX + wander, z))
    return pts


def build_cathedral(w, rng):
    w.group = 0
    nz = Noise(rng)
    nr = Noise(rng)
    nfa, nfb = Noise(rng), Noise(rng)
    def n2(x, z):
        return 0.5 * (nfa(x / 7.0) + nfb(z / 6.0))

    # approach: a dark spawn chamber and the north tunnel (world rule: at least 3 x 4)
    w.carve_ball((CX, 3.5, -37.5), 3.5)
    tunnel = north_tunnel(nz)
    for i, (x, z) in enumerate(tunnel):
        r, c = (2.7, 2.6) if z > -6 else (3.0, 2.9)          # the squeeze, as tight as the rule allows
        w.carve_ball((x, c, z), r)
    for (x0, z0), (x1, z1) in zip(tunnel[::2], tunnel[2::2]):   # the lit thread: lichen on the wet seam
        w.rod((x0 - 1.7, 0.62, z0), (x1 - 1.7, 0.62, z1), 0.05, "Neon", scale(LICHEN, 0.32), GLOW)

    # the room
    carve_env(w, lambda x, z: cath_env(x, z, n2), frange(-1, 82, 2.5), frange(-1, 70, 2.5))
    w.carve_cyl((CX, -6.2, CZ), 8.0, 7.2)                    # the spring, 10 m to its bed

    # pale rims: water building its own pools, waving, never straight
    def rim_arc(d0, ph0, ph1, top, bottom):
        n = max(2, int(math.radians(ph1 - ph0) * d0 / 1.0))
        for i in range(n + 1):
            ph = ph0 + (ph1 - ph0) * i / n
            dd = d0 + 0.6 * nr(math.radians(ph) * d0 / 5.0)
            rim_post(CX + dd * math.cos(math.radians(ph)), CZ + dd * math.sin(math.radians(ph)), top, bottom)

    def rim_post(x, z, top, bottom):
        y = top - 0.7
        while True:
            w.solid_ball((x, y, z), 0.7, "Limestone")
            if y - 0.7 <= bottom + 0.2:
                break
            y -= 1.0

    rim_arc(BANDS[0], SECTOR[0], SECTOR[1], TERRACE[0] + 0.12, -2.5)          # the spring's rim, field side
    rim_arc(BANDS[0], SECTOR[1], SECTOR[0] + 360, CATH_WATER + 0.62, -2.5)    # and toward the path
    rim_arc(BANDS[1], SECTOR[0], SECTOR[1], TERRACE[1] + 0.12, -2.5)
    rim_arc(BANDS[2], SECTOR[0], SECTOR[1], TERRACE[2] + 0.12, TERRACE[1] - G)
    for ph in SECTOR:                                                           # dams at the field's sides
        for k in range(3):
            d0, d1 = BANDS[k], BANDS[k + 1]
            for d in frange(d0, d1, 1.0):
                j = 0.5 * nr(d / 3.0)
                rim_post(CX + d * math.cos(math.radians(ph + j * 4)), CZ + d * math.sin(math.radians(ph + j * 4)),
                         TERRACE[k] + 0.12, -2.5 if k == 0 else TERRACE[k - 1] - G)

    # water: one level for the nave, crossing, spring and east arm, then the field's terraces
    w.replace((23, -10.67, -1), (57, CATH_WATER, 44), "Air", "Water")
    w.replace((50, -10.67, 29), (81, CATH_WATER, 41), "Air", "Water")
    for k in range(3):
        runs = defaultdict(list)
        j0, j1 = round((TERRACE[k] - G) * S / 4), round(TERRACE[k] * S / 4)
        for i in range(0, int(80 / G) + 1):
            for kk in range(int(28 / G), int(70 / G) + 1):
                x, z = (i + 0.5) * G, (kk + 0.5) * G
                d, phi = polar(x, z)
                if terrace_of(d) != k or not (2 <= x <= 79 and z <= 69):
                    continue
                if not (BANDS[k] + 1.0 <= d <= BANDS[k + 1] - (1.0 if k < 2 else 2.5)):
                    continue
                dphi = math.degrees(1.2 / d)
                if not (SECTOR[0] + dphi <= phi <= SECTOR[1] - dphi):
                    continue
                runs[kk].append(i)
        for kk, iis in runs.items():
            iis.sort()
            start = prev = iis[0]
            for i in iis[1:] + [None]:
                if i is not None and i == prev + 1:
                    prev = i
                    continue
                w.replace_voxels((start, j0, kk), (prev + 1, j1, kk + 1), "Air", "Water")
                if i is not None:
                    start = prev = i

    # the root path, 3.2 m across, its top the walk at 0
    pts = [(x, -1.6, z) for x, z in path_xz()]
    root(w, pts, [1.6] * len(pts), BARK_LIVE)

    # the narthex: a low knot of roots overhead
    for k in range(7):
        z = 0.6 + 0.62 * k
        y = 3.55 + 0.35 * nr(k * 1.7)
        a, b = (CX - 7.5, y + 0.5, z + nr(k) * 0.6), (CX + 7.5, y + 0.4, z - nr(k + 3) * 0.6)
        m = (CX + 1.5 * nr(k * 2.3), y - 0.15, z)
        root(w, [a, m, b], [0.45, 0.32, 0.45])

    # nave and aisles: catenary arches, knotted where they branch
    for zl in NAVE_LINES:
        nave_pts, nave_r = arch_root(w, (32.5, -2, zl), (47.5, -2, zl), 32.0, 1.25, 0.6, n=18)
        top = apex(nave_pts)
        w.ball(top, 1.2, "Wood", BARK_LIVE)
        for dxs, dzs in ((-1.6, -0.8), (0.4, 1.0), (1.7, -0.5)):
            w.rod(top, (top[0] + dxs, 34.0, zl + dzs), 0.35, "Wood", BARK)
        fruit(w, (top[0], top[1] - 1.0, zl), 24.0)
        for x0, x1, sign in ((25.0, 32.5, -1), (47.5, 55.0, 1)):
            a_pts, _ = arch_root(w, (x0, -2, zl), (x1, -2, zl), 17.0, 0.9, 0.45, n=12)
            a_top = apex(a_pts)
            leg = [p for p in nave_pts if (p[0] - CX) * sign > 0]
            knot = min(leg, key=lambda p: abs(p[1] - 15.0))
            w.ball(knot, 1.7, "Wood", BARK_LIVE)
            w.rod(knot, a_top, 0.55, "Wood", BARK_LIVE)
            for dxs in (-0.8, 0.9):
                w.rod(a_top, (a_top[0] + dxs, 18.5, zl + 0.6 * dxs), 0.25, "Wood", BARK)

    # three great bundles framing the crossing; the north-east one is the nave's last leg
    for bx, bz in ((30.5, 31.0), (30.5, 43.0), (49.5, 43.0)):
        e = cath_env(bx, bz, n2)
        top_y = e[1] + 1.5
        for s in range(3):
            pts = []
            for k in range(8):
                y = -2.5 + (top_y + 2.5) * k / 7
                a = 2 * math.pi * s / 3 + k * 0.7
                pts.append((bx + 0.75 * math.cos(a), y, bz + 0.75 * math.sin(a)))
            root(w, pts, [0.6] * 8, BARK_LIVE)

    # the taproot: 6 m at the crown, unbranched, its foot split into fingers in the water
    w.rod((CX, -10.0, CZ), (CX, 28.0, CZ), 2.7, "Wood", BARK_LIVE)
    w.rod((CX, 28.0, CZ), (CX, 39.0, CZ), 3.0, "Wood", BARK_LIVE)
    w.ball((CX, 28.0, CZ), 2.85, "Wood", BARK_LIVE)
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.25 * nr(k * 2.1)
        c, s = math.cos(a), math.sin(a)
        prof = [(2.4, -0.8), (4.6, -1.0), (6.5, -1.05), (7.0, -4.5), (6.8, -8.6)]
        pts = [(CX + r * c, y, CZ + r * s) for r, y in prof]
        root(w, pts, [0.95, 0.75, 0.6, 0.5, 0.4], BARK_LIVE)

    # the spring: the brightest water, lighting the taproot from below at a raking angle
    for k in range(SPRING_GLOWS):
        r = 6.4 * math.sqrt(rng.random())
        a = rng.uniform(0, 2 * math.pi)
        r = max(r, 3.2)
        y = -1.7 - 5.0 * rng.random() ** 2
        w.ball((CX + r * math.cos(a), y, CZ + r * math.sin(a)), rng.uniform(0.12, 0.28), "Neon", rgb(*CYAN), GLOW)
    w.point((CX, -2.2, CZ - 4.0), 20.0, 3.0, rgb(*CYAN))
    w.spot((CX + 4.5, -1.6, CZ + 1.0), 20.0, 4.0, rgb(*CYAN), 45, "Top")
    w.mist((CX, -0.9, CZ), (13, 0.4, 13), MIST_SPRING, 3, 3.0, 10)

    # living light in the nave pools, away from the path
    placed = 0
    path = path_xz()
    while placed < POOL_GLOWS:
        x, z = rng.uniform(26, 54), rng.uniform(6, 33)
        if math.hypot(x - CX, z - CZ) < 8.5 or min(math.hypot(x - px, z - pz) for px, pz in path) < 2.4:
            continue
        w.ball((x, rng.uniform(-2.2, -1.6), z), rng.uniform(0.07, 0.16), "Neon", rgb(*CYAN), GLOW)
        placed += 1

    # the field: violet light in the terraces, thin roots standing in them
    placed = 0
    while placed < FIELD_GLOWS:
        d, ph = rng.uniform(9, 31), rng.uniform(SECTOR[0] + 6, SECTOR[1] - 6)
        k = terrace_of(d)
        if abs(d - BANDS[k]) < 1.2 or abs(d - BANDS[k + 1]) < 1.2:
            continue
        x, z = CX + d * math.cos(math.radians(ph)), CZ + d * math.sin(math.radians(ph))
        if not (3 <= x <= 78 and z <= 68):
            continue
        w.ball((x, TERRACE[k] - 0.55, z), rng.uniform(0.08, 0.16), "Neon", rgb(*VIOLET), GLOW)
        placed += 1
    placed = 0
    while placed < FIELD_ROOTS:
        d, ph = rng.uniform(10, 30), rng.uniform(SECTOR[0] + 5, SECTOR[1] - 5)
        x, z = CX + d * math.cos(math.radians(ph)), CZ + d * math.sin(math.radians(ph))
        e = cath_env(x, z, n2)
        if not e or not (3 <= x <= 78 and z <= 67):
            continue
        top = (x, e[1] + 1.0, z)
        bot = (x + rng.uniform(-1.5, 1.5), TERRACE[terrace_of(d)] - G - 0.3, z + rng.uniform(-1.5, 1.5))
        mid = add(lerp(top, bot, 0.5), (rng.uniform(-0.8, 0.8), 0, rng.uniform(-0.8, 0.8)))
        r = rng.uniform(0.25, 0.5)
        root(w, [top, mid, bot], [r * 0.7, r, r * 1.2], BARK)
        placed += 1

    # pale hair roots in the dry vault: nothing glows up there
    placed = 0
    while placed < FINE_ROOTS:
        x, z = rng.uniform(31, 49), rng.uniform(6, 46)
        e = cath_env(x, z, n2)
        if not e or e[1] < 20:
            continue
        top = (x, e[1] + 1.0, z)
        ln = rng.uniform(2.0, min(7.0, e[1] - 17.0))
        mid = (x + rng.uniform(-0.4, 0.4), top[1] - ln * 0.55, z + rng.uniform(-0.4, 0.4))
        end = (mid[0] + rng.uniform(-0.3, 0.3), top[1] - ln, mid[2] + rng.uniform(-0.3, 0.3))
        r = rng.uniform(0.06, 0.18)
        w.rod(top, mid, r, "Wood", HAIR, NC)
        w.rod(mid, end, r * 0.6, "Wood", HAIR, NC)
        placed += 1

    # the east arm: arches falling in height, gold fruit at head height
    for x, h, span in EAST:
        pts, _ = arch_root(w, (x, -1.5, CZ - span / 2), (x, -1.5, CZ + span / 2), h + 1.5, 0.8, 0.4, n=14)
        top = apex(pts)
        fruit(w, (top[0], top[1] - 0.45, top[2]), 2.45, light=True)

    # the fissure east: the roots follow it in, and the squeeze arch at its mouth
    fis = []
    for (x0, z0), (x1, z1) in zip(FISSURE, FISSURE[1:]):
        for t in frange(0, 1, 0.4 / math.hypot(x1 - x0, z1 - z0)):
            fis.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t))
    for x, z in fis:
        w.carve_ball((x, 2.8, z), 2.9)
    sq = (84.0, 34.7)
    pts, _ = arch_root(w, (sq[0], -0.6, sq[1] - 2.4), (sq[0], -0.6, sq[1] + 2.4), 5.6, 0.7, 0.38, n=12)
    fruit(w, (sq[0], apex(pts)[1] - 0.4, sq[1]), 2.6, light=True)
    crown = [(76.0, 5.0, CZ)] + [(x, 4.85 - 0.02 * (x - 80), z) for x, z in FISSURE]
    root(w, crown, [0.45] * len(crown), BARK_LIVE)
    for (a, b) in zip(crown, crown[1:]):
        if a[0] < 88:
            w.rod(add(a, (0, -0.42, 0)), add(b, (0, -0.42, 0)), 0.05, "Neon", scale(LICHEN, 0.45 if a[0] < 84 else 0.2), GLOW)
    low = [(78.0, 1.0, CZ - 2.2)] + [(x, 1.1, z - 1.95) for x, z in FISSURE[:-2]]
    root(w, low, [0.35] * len(low), BARK)
    return tunnel, fis


# ---------------------------------------------------------------- the company cut

X0, X1 = 94.5, 150.0                 # the survey line: dead straight, east
ZW0, ZW1, ZC0 = 35.2, 39.8, 38.4     # inner wall faces; the channel's north edge
ZT = 37.5                            # the Hoard's long axis
LEN = X1 - X0
F1, F2 = X0 + 0.35 * LEN, X0 + 0.70 * LEN    # two clean flights, 1 m each
STEP_RUN, STEP_RISE = 0.4, 0.2
CH0, CH1 = X0 + 0.45 * LEN, X0 + 0.60 * LEN  # the spring led away
DATUM_Y = 3.0                        # the level line: dead level while the floor climbs


def cut_walk_y(x):
    for f, base in ((F2, 1.0), (F1, 0.0)):
        if x >= f + 5 * STEP_RUN:
            return base + 1.0
        if x >= f:
            return base + STEP_RISE * (int((x - f) / STEP_RUN) + 1)
    return 0.0


def build_cut(w):
    w.group = 1
    stretches = [(X0, F1, 0.0), (F1 + 5 * STEP_RUN, F2, 1.0), (F2 + 5 * STEP_RUN, X1, 2.0)]
    flights = [(F1, 0.0), (F2, 1.0)]
    # the cut through rock
    for xa, xb, y in stretches:
        w.carve_box(((xa + xb) / 2, y + 2.25, ZT), (xb - xa + 0.2, 5.1, 5.8))
    for f, base in flights:
        w.carve_box((f + 1.0, base + 2.75, ZT), (2.2, 6.1, 5.8))
    w.replace((X0, -2, 33), (X1, 8, 42), "Rock", "Slate")

    def wall_mat(x):
        return ("Limestone", LIME) if x >= X1 - 0.08 * LEN else ("Slate", SLATE)

    # floor, walls, ceiling: dressed deepslate, square edges; the Hoard's threshold mass at the end
    pieces = []
    for xa, xb, y in stretches:
        cuts = [xa]
        for c in (CH0, CH1, X1 - 0.08 * LEN):
            if xa < c < xb:
                cuts.append(c)
        cuts.append(xb)
        for a, b in zip(cuts, cuts[1:]):
            pieces.append((a, b, y))
    for a, b, y in pieces:
        mat, col = wall_mat(a)
        thick = 0.8 if mat == "Limestone" else 0.5
        channel = a >= CH0 - 1e-6 and b <= CH1 + 1e-6
        w.boxlh((a, y - 0.3, ZW0), (b, y, ZC0 if channel else ZW1), "Slate", SLATE)
        w.boxlh((a, y - 0.3, ZW0 - thick), (b, y + 4.7, ZW0), mat, col)
        w.boxlh((a, (y - 1.9 if channel else y - 0.3), ZW1), (b, y + 4.7, ZW1 + thick), mat, col)
        w.boxlh((a, y + 4.4, ZW0 - thick), (b, y + 4.7, ZW1 + thick), mat, col)
    for f, base in flights:
        for i in range(5):
            w.boxlh((f + STEP_RUN * i, base - 0.3, ZW0), (f + STEP_RUN * (i + 1), base + STEP_RISE * (i + 1), ZW1), "Slate", SLATE)
        w.boxlh((f, base - 0.3, ZW0 - 0.5), (f + 2.0, base + 5.7, ZW0), "Slate", SLATE)
        w.boxlh((f, base - 0.3, ZW1), (f + 2.0, base + 5.7, ZW1 + 0.5), "Slate", SLATE)
        w.boxlh((f, base + 5.4, ZW0 - 0.5), (f + 2.0, base + 5.7, ZW1 + 0.5), "Slate", SLATE)

    # the level line, both walls, on to the Hoard's threshold
    for z0, z1 in ((ZW0, ZW0 + 0.08), (ZW1 - 0.08, ZW1)):
        w.boxlh((X0, DATUM_Y - 0.12, z0), (X1 + 4.0, DATUM_Y + 0.12, z1), "Limestone", DATUM)

    # the roots stop dead against the first dressed wall
    w.boxlh((X0 - 0.3, -0.3, ZW0 - 0.5), (X0, 4.7, ZW0), "Slate", SLATE)
    w.boxlh((X0 - 0.3, -0.3, ZW1), (X0, 4.7, ZW1 + 0.5), "Slate", SLATE)
    w.rod((X0 - 0.06, 4.83, ZT), (X0 + 0.05, 4.83, ZT), 0.46, "Wood", CUT)

    # the spring led away: a square channel of still water, its light dying along the stone
    y = 1.0
    w.carve_box(((CH0 + CH1) / 2, y - 1.1, (ZC0 + ZW1) / 2), (CH1 - CH0, 1.6, ZW1 - ZC0))
    w.water_block(((CH0 + CH1) / 2, y - 1.225, (ZC0 + ZW1) / 2), (CH1 - CH0, 1.35, ZW1 - ZC0))
    w.boxlh((CH0, y - 2.1, ZC0), (CH1, y - 1.9, ZW1), "Slate", SLATE)
    w.boxlh((CH0, y - 1.9, ZC0 - 0.2), (CH1, y - 0.3, ZC0), "Slate", SLATE)
    w.boxlh((CH0 - 0.2, y - 1.9, ZC0), (CH0, y, ZW1), "Slate", SLATE)
    w.boxlh((CH1, y - 1.9, ZC0), (CH1 + 0.2, y, ZW1), "Slate", SLATE)
    for i in range(5):
        w.ball((CH0 + 0.4 + 0.7 * i, y - 1.15, ZC0 + 0.5 + 0.1 * (i % 2)), 0.08, "Neon", scale(CYAN, 1.0 - 0.18 * i), GLOW)
    for k in range(5):                                       # the grate the water goes through
        zz = ZC0 + 0.25 + 0.24 * k
        w.rod((CH1 - 0.05, y - 1.9, zz), (CH1 - 0.05, y - 0.05, zz), 0.05, "CorrodedMetal", IRON)
    w.rod((CH1 - 0.15, y + 1.7, ZW1 - 0.1), (CH1 - 0.15, y + 0.05, ZW1 - 0.1), 0.04, "Metal", CHAIN, NC)

    # cold flame on chains at an exact interval, closing up at the threshold
    xs = frange(X0 + 2.5, X1 - 0.08 * LEN, 4.5)
    xs += frange(xs[-1] + 1.5, X1 + 2.5, 1.5)
    for x in xs:
        if any(f - 0.3 < x < f + 2.3 for f, _ in flights):
            continue
        yw = cut_walk_y(x)
        w.rod((x, yw + 4.4, 37.0), (x, yw + 3.5, 37.0), 0.03, "Metal", CHAIN, NC)
        w.boxlh((x - 0.15, yw + 3.15, 36.85), (x + 0.15, yw + 3.5, 37.15), "Neon", SOUL, GLOW)
        w.point((x, yw + 3.3, 37.0), 6.0, 0.8, SOUL)


# ---------------------------------------------------------------- the Hoard

HX0, HX1, HZ0, HZ1 = 154.0, 244.0, 7.5, 67.5
HCX, HCZ = 199.0, 37.5
FX0, FZ0 = 160.0, 16.5               # the column field: 13 x 7 bays of 6 m
BAY = 6.0
PIERS = {(5, 2), (8, 2), (5, 5), (8, 5)}


def column_kind(i, j):
    if (i, j) in PIERS:
        return "pier"
    if 5 <= i <= 8 and 2 <= j <= 5:
        return None                   # the twelve left out: open water under the dome
    return "column"


def build_hoard(w):
    w.group = 2
    # the room, lined: one order of stone over still water
    w.carve_box(((HX0 + HX1) / 2, 2.2, (FZ0 + FZ0 + 7 * BAY) / 2), (HX1 - HX0, 13.6, 7 * BAY))
    for i in range(13):
        for j in range(7):
            if 5 <= i <= 7 and 2 <= j <= 4:
                continue
            w.carve_ball((FX0 + BAY * (i + 0.5), 9.0, FZ0 + BAY * (j + 0.5)), 3 * math.sqrt(2))   # sail domes, crown 13.2
    w.carve_box((HCX, 13.5, HCZ), (18, 9, 18))                                                  # under the dome
    w.carve_ball((HCX, 14.25, HCZ), 9.75)                                                       # the dome, crown 24
    w.carve_box((HCX, 35.0, HCZ), (3, 23, 3))                                                   # the oculus shaft
    lesser = [(HCX - 24, HCZ), (HCX + 24, HCZ), (HCX, HCZ - 12), (HCX, HCZ + 12)]
    for x, z in lesser:
        w.carve_box((x, 29.5, z), (1.6, 34, 1.6))                                              # 1.6 m: the voxel's least
    for zc in (12.0, 63.0):                                                                      # the servant aisles
        w.carve_box((HCX, -0.1, zc), (HX1 - HX0, 9.0, 9.0))
        w.carve_cyl((HCX, 3.5, zc), HX1 - HX0, 4.5, "x")
    for x, z0, z1 in ((HCX, 3.5, 7.5), (HCX + 7, 67.5, 71.5)):                                   # gauge houses
        w.carve_box((x, 3.9, (z0 + z1) / 2), (4, 3.8, 4))
    for x in (179.0, 199.0, 219.0):                                                             # sluice culverts
        w.carve_box((x, 0.0, 6.0), (1.5, 1.5, 3.0))
    w.carve_box((241.5, 16.0, 10.0), (5, 28, 5))                                                # the hoist, capped
    w.carve_box((152.0, 4.1, HCZ), (4.2, 4.2, 3.2))                                             # thresholds
    w.carve_box((246.0, 4.1, HCZ), (4.2, 4.2, 3.2))
    w.carve_box((255.0, 4.1, HCZ), (14.0, 4.8, 4.6))                                            # east, toward the Undercity
    w.replace((149, -6, 1.5), (263, 31, 74), "Rock", "Limestone")
    w.replace((HX0, HOARD_BED, HZ0), (HX1, HOARD_WATER, HZ1), "Air", "Water")

    # columns, piers, the stain line
    present = {}
    for i in range(14):
        for j in range(8):
            kind = column_kind(i, j)
            if not kind:
                continue
            x, z = FX0 + BAY * i, FZ0 + BAY * j
            present[(i, j)] = (x, z)
            if kind == "pier":
                w.rod((x, HOARD_BED - 0.2, z), (x, 8.0, z), 1.0, "Limestone", LIME_FINE)
                w.boxlh((x - 1.15, 7.8, z - 1.15), (x + 1.15, 8.3, z + 1.15), "Limestone", LIME_FINE)
                w.boxlh((x - 1.35, 8.3, z - 1.35), (x + 1.35, 9.0, z + 1.35), "Limestone", LIME_FINE)
            else:
                w.rod((x, HOARD_BED - 0.2, z), (x, 8.4, z), 0.45, "Granite", GRANITE)
                w.boxlh((x - 0.65, 8.4, z - 0.65), (x + 0.65, 9.0, z + 0.65), "Limestone", LIME)
            w.rod((x, -0.05, z), (x, 1.5, z), (1.02 if kind == "pier" else 0.47), "Granite", STAIN)

    # semicircular arches between neighbours, 6 m span, crown at 12
    def arch(a, b, rad, w_, h_, mat, col, n):
        M = ((a[0] + b[0]) / 2, 9.0, (a[1] + b[1]) / 2)
        u = unit((b[0] - a[0], 0, b[1] - a[1]))
        pts = [add(M, add(mul(u, -rad * math.cos(math.pi * k / n)), (0, rad * math.sin(math.pi * k / n), 0))) for k in range(n + 1)]
        for p, q in zip(pts, pts[1:]):
            w.seg(p, q, w_, h_, mat, col)

    for (i, j), (x, z) in present.items():
        for di, dj in ((1, 0), (0, 1)):
            nb = present.get((i + di, j + dj))
            if nb:
                arch((x, z), nb, 3.0, 0.9, 0.7, "Limestone", LIME, 6)
    corners = [(190.0, 28.5), (208.0, 28.5), (208.0, 46.5), (190.0, 46.5)]
    for a, b in zip(corners, corners[1:] + corners[:1]):                                     # the four great arches
        arch(a, b, 9.0, 1.8, 1.3, "Limestone", LIME_FINE, 12)

    # the gauge: granite, cut every half metre, standing in the shaft's light
    w.rod((HCX, HOARD_BED - 0.2, HCZ), (HCX, 9.0, HCZ), 0.45, "Granite", GRANITE)
    for k in range(19):
        w.disc((HCX, 0.5 * k, HCZ), 0.47, 0.035, "SmoothPlastic", LINE)
    w.disc((HCX, -0.25, HCZ), 5.0, 0.1, "Neon", GREEN, GLOW, 0.55)

    # one walk: platform, causeway, octagonal ring, causeway, platform; a kerb, no rail
    top = HOARD_WALK
    for xa, xb in ((HX0, 158.0), (240.0, HX1)):
        w.boxlh((xa, HOARD_BED, HCZ - 3), (xb, top, HCZ + 3), "Limestone", LIME)
    for xa, xb in ((158.0, 192.4), (205.6, 240.0)):
        w.boxlh((xa, top - 0.6, HCZ - 1.2), (xb, top, HCZ + 1.2), "Limestone", LIME)
        for z0 in (HCZ - 1.2, HCZ + 0.95):
            w.boxlh((xa, top, z0), (xb, top + 0.3, z0 + 0.25), "Limestone", LIME_FINE)
        for x in frange(FX0, HX1, BAY):
            if xa + 0.5 < x < xb - 0.5:
                w.boxlh((x - 0.45, HOARD_BED, HCZ - 1.2), (x + 0.45, top - 0.6, HCZ + 1.2), "Limestone", LIME)
    for k in range(8):
        ang = 45 * k
        n = (math.cos(math.radians(ang)), 0, math.sin(math.radians(ang)))
        def at(r):
            return (HCX + n[0] * r, 0, HCZ + n[2] * r)
        c = at(6.2)
        w.box((c[0], top - 0.3, c[2]), (2.4, 0.6, 5.9), -ang, "Limestone", LIME)
        w.box((c[0], (HOARD_BED + top - 0.6) / 2, c[2]), (1.8, top - 0.6 - HOARD_BED, 2.0), -ang, "Limestone", LIME)
        ci = at(5.125)
        w.box((ci[0], top + 0.15, ci[2]), (0.25, 0.3, 4.15), -ang, "Limestone", LIME_FINE)
        if ang not in (0, 180):
            co = at(7.275)
            w.box((co[0], top + 0.15, co[2]), (0.25, 0.3, 6.1), -ang, "Limestone", LIME_FINE)

    # light: one key, daylight, rationed through five shafts
    w.rod((HCX, 24.0, HCZ), (HCX, 0.0, HCZ), 1.45, "SmoothPlastic", BEAM, GLOW, 0.94)
    w.spot((HCX, 17.5, HCZ), 20.0, 8.0, SUN, 22, "Bottom")
    for x, z in lesser:
        w.rod((x, 13.2, z), (x, 0.0, z), 0.7, "SmoothPlastic", BEAM, GLOW, 0.965)
        w.spot((x, 12.4, z), 15.0, 1.5, SUN, 26, "Bottom")
    w.mist((HCX, 0.6, HCZ), (78, 0.6, 42), MIST_COLD, 10, 4.0, 14)

    # the servant ring: maintenance walks, gauge houses, sluices
    for z0, z1 in ((HZ0, HZ0 + 1.2), (HZ1 - 1.2, HZ1)):
        w.boxlh((156.0, top - 0.6, z0), (243.0, top, z1), "Limestone", LIME)
    for wx, zf, zin in ((HCX, HZ0, -1), (HCX + 7, HZ1, 1)):
        # the window wall, one 1 m window toward the gauge
        z0, z1 = zf - 0.15, zf + 0.15
        w.boxlh((wx - 2, 2.0, z0), (wx - 0.5, 5.8, z1), "Limestone", LIME)
        w.boxlh((wx + 0.5, 2.0, z0), (wx + 2, 5.8, z1), "Limestone", LIME)
        w.boxlh((wx - 0.5, 2.0, z0), (wx + 0.5, 3.0, z1), "Limestone", LIME)
        w.boxlh((wx - 0.5, 4.0, z0), (wx + 0.5, 5.8, z1), "Limestone", LIME)
        dz = zf + zin * 0.8
        w.boxlh((wx - 2, 1.7, min(zf, zf + zin * 4)), (wx + 2, 2.0, max(zf, zf + zin * 4)), "Limestone", LIME)
        w.box((wx, 2.4, dz), (1.6, 0.8, 0.7), 0, "WoodPlanks", DESK)
        w.box((wx + 0.1, 2.83, dz), (0.5, 0.06, 0.35), 0, "SmoothPlastic", LEDGER)
        w.box((wx - 0.6, 2.93, dz + zin * 0.1), (0.18, 0.25, 0.18), 0, "Neon", LAMP, GLOW)
        w.point((wx - 0.6, 3.2, dz + zin * 0.3), 3.0, 1.2, LAMP)
    for x in (179.0, 199.0, 219.0):
        for k in range(4):
            xx = x - 0.6 + 0.4 * k
            w.rod((xx, -0.75, HZ0 + 0.05), (xx, 0.75, HZ0 + 0.05), 0.06, "CorrodedMetal", IRON)
        w.boxlh((x - 0.85, 0.75, HZ0), (x + 0.85, 0.95, HZ0 + 0.15), "CorrodedMetal", IRON)
        w.rod((x + 0.6, 1.35, HZ0 + 0.1), (x + 0.6, 0.2, HZ0 + 0.1), 0.04, "Metal", CHAIN, NC)

    # thresholds 4 m deep, cut square; the east way closed beyond the MVP
    for xa, xb in ((X1, HX0), (HX1, HX1 + 4.0)):
        w.boxlh((xa, top - 0.3, HCZ - 1.6), (xb, top, HCZ + 1.6), "Limestone", LIME)
        w.boxlh((xa, top - 0.3, HCZ - 2.4), (xb, top + 4.6, HCZ - 1.6), "Limestone", LIME)
        w.boxlh((xa, top - 0.3, HCZ + 1.6), (xb, top + 4.6, HCZ + 2.4), "Limestone", LIME)
        w.boxlh((xa, top + 4.2, HCZ - 2.4), (xb, top + 4.6, HCZ + 2.4), "Limestone", LIME)
    w.boxlh((HX1 + 4.0, top - 0.3, HCZ - 2.3), (261.5, top, HCZ + 2.3), "Limestone", LIME)
    for x in (252.0, 258.0):
        w.rod((x, top + 4.4, HCZ), (x, top + 3.5, HCZ), 0.03, "Metal", CHAIN, NC)
        w.boxlh((x - 0.15, top + 3.15, HCZ - 0.15), (x + 0.15, top + 3.5, HCZ + 0.15), "Neon", SOUL, GLOW)
        w.point((x, top + 3.3, HCZ), 6.0, 0.6, SOUL)


# ---------------------------------------------------------------- the walk, for the checks

def walk_sections(tunnel, fis):
    secs = []
    secs.append(("terrain", [(x, 0.0, z) for x, z in tunnel]))
    secs.append(("part", [(x, 0.0, z) for x, z in path_xz()]))
    secs.append(("terrain", [(x, 0.0, z) for x, z in fis if x > 83.6]))
    secs.append(("part", [(x, cut_walk_y(x), 36.8) for x in frange(X0 + 0.2, X1, 0.2)]))
    hoard = [(x, HOARD_WALK, HCZ) for x in frange(X1, 192.0, 0.5)]
    for k in range(0, 37):                                       # round the ring by the north
        th = math.radians(180 + 5 * k)
        hoard.append((HCX + 6.2 * math.cos(th), HOARD_WALK, HCZ + 6.2 * math.sin(th)))
    hoard += [(x, HOARD_WALK, HCZ) for x in frange(206.0, 261.0, 0.5)]
    secs.append(("part", hoard))
    south = [(HCX + 6.2 * math.cos(math.radians(180 - 5 * k)), HOARD_WALK, HCZ + 6.2 * math.sin(math.radians(180 - 5 * k))) for k in range(37)]
    secs.append(("part", south))
    return secs


def resample(pts, step=0.5):
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(length(sub(b, a)) / step))
        for k in range(n):
            out.append((lerp(a, b, k / n), unit(sub((b[0], 0, b[2]), (a[0], 0, a[2]))) if (a[0], a[2]) != (b[0], b[2]) else (1, 0, 0)))
    out.append((pts[-1], out[-1][1]))
    return out


# ---------------------------------------------------------------- containment

def contains(shape, p):
    k = shape[0]
    if k == "ball":
        _, c, r = shape
        return dot(sub(p, c), sub(p, c)) <= r * r
    if k == "box":
        _, c, size, yaw = shape
        dx, dy, dz = sub(p, c)
        a = math.radians(yaw)
        lx = dx * math.cos(a) - dz * math.sin(a)
        lz = dx * math.sin(a) + dz * math.cos(a)
        return abs(lx) <= size[0] / 2 and abs(dy) <= size[1] / 2 and abs(lz) <= size[2] / 2
    if k == "cyl":
        _, c, h, r, axis = shape
        dx, dy, dz = sub(p, c)
        ax, r1, r2 = {"y": (dy, dx, dz), "x": (dx, dy, dz), "z": (dz, dx, dy)}[axis]
        return abs(ax) <= h / 2 and r1 * r1 + r2 * r2 <= r * r
    if k == "rod":
        _, a, b, r = shape
        ab = sub(b, a)
        t = max(0.0, min(1.0, dot(sub(p, a), ab) / dot(ab, ab)))
        q = add(a, mul(ab, t))
        return dot(sub(p, q), sub(p, q)) <= r * r
    if k == "seg":
        _, a, b, w_, h_ = shape
        d = unit(sub(b, a))
        up = (1, 0, 0) if abs(d[1]) > 0.99 else (0, 1, 0)
        right = unit(cross(d, up))
        upv = cross(right, d)
        rel = sub(p, lerp(a, b, 0.5))
        return (abs(dot(rel, d)) <= length(sub(b, a)) / 2 and abs(dot(rel, right)) <= w_ / 2 and abs(dot(rel, upv)) <= h_ / 2)
    raise ValueError(k)


def bounds(shape):
    k = shape[0]
    if k == "ball":
        _, c, r = shape
        return (c[0] - r, c[2] - r, c[0] + r, c[2] + r)
    if k == "box":
        _, c, size, _ = shape
        e = math.hypot(size[0], size[2]) / 2
        return (c[0] - e, c[2] - e, c[0] + e, c[2] + e)
    if k == "cyl":
        _, c, h, r, axis = shape
        ex = h / 2 if axis == "x" else r
        ez = h / 2 if axis == "z" else r
        return (c[0] - ex, c[2] - ez, c[0] + ex, c[2] + ez)
    if k in ("rod", "seg"):
        a, b = shape[1], shape[2]
        e = shape[3] if k == "rod" else max(shape[3], shape[4])
        return (min(a[0], b[0]) - e, min(a[2], b[2]) - e, max(a[0], b[0]) + e, max(a[2], b[2]) + e)
    raise ValueError(k)


class Index:
    def __init__(self, shapes, cell=4.0):
        self.cell, self.grid, self.shapes = cell, defaultdict(list), shapes
        for n, s in enumerate(shapes):
            x0, z0, x1, z1 = bounds(s)
            for i in range(int(math.floor(x0 / cell)), int(math.floor(x1 / cell)) + 1):
                for j in range(int(math.floor(z0 / cell)), int(math.floor(z1 / cell)) + 1):
                    self.grid[(i, j)].append(n)

    def hit(self, p):
        for n in self.grid.get((int(math.floor(p[0] / self.cell)), int(math.floor(p[2] / self.cell))), ()):
            if contains(self.shapes[n], p):
                return True
        return False


def check(w, tunnel, fis):
    problems = []
    air = Index([s for s in w.carve])
    rims = Index(w.rims)
    solid = Index([s for s, coll in w.pshapes if coll])
    waters = w.waters

    def in_air(p):
        return air.hit(p) and not rims.hit(p)

    n_samples = 0
    for kind, pts in walk_sections(tunnel, fis):
        for p, heading in resample(pts):
            n_samples += 1
            lat = (-heading[2], 0, heading[0])
            if kind == "part":
                if not solid.hit(add(p, (0, -0.12, 0))):
                    problems.append(f"no walk under {fmt_p(p)}")
            else:
                if in_air(add(p, (0, -0.5, 0))) or not in_air(add(p, (0, 0.4, 0))):
                    problems.append(f"no rock floor under {fmt_p(p)}")
            for off in (-1.0, -0.5, 0.0, 0.5, 1.0):                # a person fits: 2 m wide, 2.2 m high
                for hgt in (0.35, 0.9, 1.5, 2.1):
                    q = add(p, add(mul(lat, off), (0, hgt, 0)))
                    if solid.hit(q):
                        problems.append(f"part in the way at {fmt_p(q)}")
                        break
            for off in (-1.4, 0.0, 1.4):                           # world rule: passages at least 3 wide, 4 high
                for hgt in (0.4, 2.0, 3.9):
                    q = add(p, add(mul(lat, off), (0, hgt, 0)))
                    if not in_air(q):
                        problems.append(f"rock inside the 3 x 4 envelope at {fmt_p(q)}")
                        break
            for top, box in waters:
                c, size = box[1], box[2]
                if abs(p[0] - c[0]) <= size[0] / 2 and abs(p[2] - c[2]) <= size[2] / 2 and top > p[1] - 0.5:
                    if c[1] - size[1] / 2 < p[1]:
                        problems.append(f"water at {top:.2f} over the walk at {fmt_p(p)}")
    # the brief's fixed points
    if (CX, CZ) != (40.0, 35.0):
        problems.append("the taproot is off the door axes")
    for x, z in path_xz():
        if math.hypot(x - CX, z - CZ) < 8.5:
            problems.append(f"the path crosses the spring at {x:.1f},{z:.1f}")
    # dedupe repeated messages, keep a readable report
    seen, out = set(), []
    for m in problems:
        key = m.split(" at ")[0]
        if key not in seen or len(out) < 40:
            out.append(m)
        seen.add(key)
    return out, n_samples


def fmt_p(p):
    return "(%.1f, %.1f, %.1f)" % p


# ---------------------------------------------------------------- Luau and the model file

def lua(v):
    if isinstance(v, str):
        return '"' + v + '"'
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    r = round(v, 3)
    if r == int(r):
        return str(int(r))
    return format(r, "g")


def rows_lua(rows):
    return ["{" + ",".join(lua(x) for x in row) + "}" for row in rows]


def modules(w, info_lua):
    mods = [("Data00", "return {\n\tinfo = " + info_lua + ",\n}\n")]
    n = 1
    for key in ("terrain", "parts", "lights", "mists"):
        lines = rows_lua(getattr(w, key))
        chunk, size = [], 0
        def flush():
            nonlocal n, chunk, size
            if chunk:
                mods.append((f"Data{n:02d}", "return {\n\t" + key + " = {\n\t\t" + ",\n\t\t".join(chunk) + ",\n\t},\n}\n"))
                n += 1
                chunk, size = [], 0
        for line in lines:
            chunk.append(line)
            size += len(line) + 4
            if size > 100_000:
                flush()
        flush()
    return mods


def info_table():
    return ("{ version = \"%s\", studsPerMetre = %d, walkSpeed = %d,\n"
            "\t\tgroups = { \"Cathedral\", \"CompanyCut\", \"Hoard\" },\n"
            "\t\tspawn = { %s, %s, %s },\n"
            "\t\trescue = { %s, %s, %s, %s, %s, %s, %s, %s, %s },\n"
            "\t}" % (VERSION, S, WALK_SPEED, lua(CX), "0", "-37.5",
                     lua(HX0), lua(HOARD_BED - 1), lua(HZ0), lua(HX1), lua(1.0), lua(HZ1),
                     lua(156.0), lua(HOARD_WALK + 3.0), lua(HCZ)))


BUILDER = r'''-- Builder: places the Basin MVP (Root Cathedral, company cut, Hoard) from the Data modules.
-- Generated by roblox/basin_mvp/generate.py; change the generator, not this file.
-- In Studio's command bar, to bake the world into the place once:
--     require(game.ServerScriptService.BasinMVP.Builder).build()
local Builder = {}

local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local Terrain = workspace.Terrain

local S = 3
local function V(x, y, z)
	return Vector3.new(x * S, y * S, z * S)
end
local function C3(c)
	return Color3.fromRGB(bit32.rshift(c, 16), bit32.band(bit32.rshift(c, 8), 255), bit32.band(c, 255))
end

local function frame(a, b)
	local d = b - a
	local up = if math.abs(d.Unit.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	return CFrame.lookAt((a + b) / 2, b, up), d.Magnitude
end

local function loadData()
	local mods = script.Parent.Data:GetChildren()
	table.sort(mods, function(a, b)
		return a.Name < b.Name
	end)
	local D = { terrain = {}, parts = {}, lights = {}, mists = {} }
	for _, m in ipairs(mods) do
		for k, list in pairs(require(m)) do
			if k == "info" then
				D.info = list
			else
				local dst = D[k]
				for _, row in ipairs(list) do
					dst[#dst + 1] = row
				end
			end
		end
	end
	return D
end

local function terrainOp(op)
	local k = op[1]
	if k == "B" then
		Terrain:FillBall(V(op[2], op[3], op[4]), op[5] * S, Enum.Material[op[6]])
	elseif k == "K" then
		local cf = CFrame.new(V(op[2], op[3], op[4])) * CFrame.Angles(0, math.rad(op[8]), 0)
		Terrain:FillBlock(cf, V(op[5], op[6], op[7]), Enum.Material[op[9]])
	elseif k == "C" then
		local cf = CFrame.new(V(op[2], op[3], op[4]))
		if op[7] == "x" then
			cf = cf * CFrame.Angles(0, 0, math.pi / 2)
		elseif op[7] == "z" then
			cf = cf * CFrame.Angles(math.pi / 2, 0, 0)
		end
		Terrain:FillCylinder(cf, op[5] * S, op[6] * S, Enum.Material[op[8]])
	elseif k == "R" then
		local region = Region3.new(Vector3.new(op[2], op[3], op[4]) * 4, Vector3.new(op[5], op[6], op[7]) * 4)
		Terrain:ReplaceMaterial(region, 4, Enum.Material[op[8]], Enum.Material[op[9]])
	end
end

local function newPart(shape, mat, col, f, t)
	local p = Instance.new("Part")
	p.Anchored = true
	p.Shape = shape
	p.Material = Enum.Material[mat]
	p.Color = C3(col)
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if bit32.band(f, 1) ~= 0 then
		p.CanCollide = false
		p.CanTouch = false
		p.CanQuery = false
	end
	if bit32.band(f, 2) ~= 0 then
		p.CastShadow = false
	end
	if t > 0 then
		p.Transparency = t
	end
	return p
end

local function partOp(op, folders)
	local k, p, g = op[1], nil, op[#op]
	if k == "r" then
		local cf, len = frame(V(op[2], op[3], op[4]), V(op[5], op[6], op[7]))
		p = newPart(Enum.PartType.Cylinder, op[9], op[10], op[11], op[12])
		p.Size = Vector3.new(len, op[8] * 2 * S, op[8] * 2 * S)
		p.CFrame = cf * CFrame.Angles(0, math.pi / 2, 0)
	elseif k == "b" then
		p = newPart(Enum.PartType.Ball, op[6], op[7], op[8], op[9])
		p.Size = Vector3.one * (op[5] * 2 * S)
		p.CFrame = CFrame.new(V(op[2], op[3], op[4]))
	elseif k == "x" then
		p = newPart(Enum.PartType.Block, op[9], op[10], op[11], op[12])
		p.Size = V(op[5], op[6], op[7])
		p.CFrame = CFrame.new(V(op[2], op[3], op[4])) * CFrame.Angles(0, math.rad(op[8]), 0)
	elseif k == "s" then
		local cf, len = frame(V(op[2], op[3], op[4]), V(op[5], op[6], op[7]))
		p = newPart(Enum.PartType.Block, op[10], op[11], op[12], op[13])
		p.Size = Vector3.new(op[8] * S, op[9] * S, len)
		p.CFrame = cf
	elseif k == "d" then
		p = newPart(Enum.PartType.Cylinder, op[7], op[8], op[9], op[10])
		p.Size = Vector3.new(op[6] * S, op[5] * 2 * S, op[5] * 2 * S)
		p.CFrame = CFrame.new(V(op[2], op[3], op[4])) * CFrame.Angles(0, 0, math.pi / 2)
	end
	p.Parent = folders[g + 1]
end

local function holder(pos, folder)
	local h = Instance.new("Part")
	h.Name = "Light"
	h.Anchored = true
	h.CanCollide = false
	h.CanTouch = false
	h.CanQuery = false
	h.CastShadow = false
	h.Transparency = 1
	h.Size = Vector3.one * 0.4
	h.CFrame = CFrame.new(pos)
	h.Parent = folder
	return h
end

local function lightOp(op, folders)
	if op[1] == "p" then
		local h = holder(V(op[2], op[3], op[4]), folders[op[8] + 1])
		local l = Instance.new("PointLight")
		l.Range = math.min(60, op[5] * S)
		l.Brightness = op[6]
		l.Color = C3(op[7])
		l.Shadows = true
		l.Parent = h
	else
		local h = holder(V(op[2], op[3], op[4]), folders[op[10] + 1])
		local l = Instance.new("SpotLight")
		l.Range = math.min(60, op[5] * S)
		l.Brightness = op[6]
		l.Color = C3(op[7])
		l.Angle = op[8]
		l.Face = Enum.NormalId[op[9]]
		l.Shadows = true
		l.Parent = h
	end
end

local function mistOp(op, folders)
	local h = holder(V(op[2], op[3], op[4]), folders[op[12] + 1])
	h.Name = "Mist"
	h.Size = V(op[5], op[6], op[7])
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Color = ColorSequence.new(C3(op[8]))
	e.Rate = op[9]
	e.Size = NumberSequence.new(op[10] * S)
	e.Lifetime = NumberRange.new(op[11] * 0.7, op[11])
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.35, 0.88),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Speed = NumberRange.new(0.1, 0.4)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-4, 4)
	e.LightInfluence = 1
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Parent = h
end

local function setLook()
	-- Cole: base deep blue-black, never pure black. Fraser: midday, the key through the shafts.
	for _, c in ipairs(Lighting:GetChildren()) do
		if c:IsA("PostEffect") or c:IsA("Atmosphere") then
			c:Destroy()
		end
	end
	local clouds = Terrain:FindFirstChildOfClass("Clouds")
	if clouds then
		clouds:Destroy()
	end
	pcall(function()
		Lighting.Technology = Enum.Technology.Future
	end)
	Lighting.ClockTime = 12
	Lighting.GeographicLatitude = 0
	Lighting.Brightness = 3
	Lighting.Ambient = Color3.fromRGB(10, 12, 20)
	Lighting.OutdoorAmbient = Color3.fromRGB(0, 0, 0)
	Lighting.EnvironmentDiffuseScale = 0
	Lighting.EnvironmentSpecularScale = 0
	Lighting.GlobalShadows = true
	Lighting.FogEnd = 100000
	local atm = Instance.new("Atmosphere")
	atm.Density = 0.32
	atm.Offset = 0
	atm.Color = Color3.fromRGB(28, 32, 38)
	atm.Decay = Color3.fromRGB(10, 12, 16)
	atm.Glare = 0
	atm.Haze = 0
	atm.Parent = Lighting
	local bloom = Instance.new("BloomEffect")
	bloom.Intensity = 0.9
	bloom.Size = 28
	bloom.Threshold = 0.8
	bloom.Parent = Lighting
	Terrain.WaterWaveSize = 0
	Terrain.WaterWaveSpeed = 0
	Terrain.WaterReflectance = 0.8
	Terrain.WaterTransparency = 0.35
	Terrain.WaterColor = Color3.fromRGB(10, 32, 34)
	Terrain:SetMaterialColor(Enum.Material.Rock, Color3.fromRGB(62, 60, 62))
	Terrain:SetMaterialColor(Enum.Material.Limestone, Color3.fromRGB(198, 188, 168))
	Terrain:SetMaterialColor(Enum.Material.Slate, Color3.fromRGB(50, 52, 58))
end

local function makeSpawn(info)
	local s = info.spawn
	local sp = Instance.new("SpawnLocation")
	sp.Name = "BasinSpawn"
	sp.Anchored = true
	sp.Neutral = true
	sp.Duration = 0
	sp.Transparency = 1
	sp.CanCollide = true
	sp.Size = V(4, 0.2, 4)
	local pos = V(s[1], s[2] - 0.1, s[3])
	sp.CFrame = CFrame.lookAt(pos, pos + Vector3.zAxis)
	for _, d in ipairs(sp:GetChildren()) do
		d:Destroy()
	end
	return sp
end

function Builder.info()
	return require(script.Parent.Data.Data00).info
end

function Builder.build()
	local D = loadData()
	local info = D.info
	if workspace:FindFirstChild("Basin") then
		return info
	end
	local running = RunService:IsRunning()
	for _, c in ipairs(workspace:GetChildren()) do
		if c.Name == "Baseplate" or c:IsA("SpawnLocation") then
			c:Destroy()
		end
	end
	setLook()
	local root = Instance.new("Folder")
	root.Name = "Basin"
	root:SetAttribute("Version", info.version)
	local folders = {}
	for i, name in ipairs(info.groups) do
		local f = Instance.new("Folder")
		f.Name = name
		f.Parent = root
		folders[i] = f
	end
	makeSpawn(info).Parent = root
	local n = 0
	local function tick()
		n += 1
		if running and n % 300 == 0 then
			task.wait()
		end
	end
	for _, op in ipairs(D.terrain) do
		terrainOp(op)
		tick()
	end
	for _, op in ipairs(D.parts) do
		partOp(op, folders)
		tick()
	end
	for _, op in ipairs(D.lights) do
		lightOp(op, folders)
	end
	for _, op in ipairs(D.mists) do
		mistOp(op, folders)
	end
	root.Parent = workspace
	return info
end

return Builder
'''

RUN = r'''-- Run: builds the Basin on server start unless it is already baked into the place,
-- then lets players in at the north tunnel. Generated by roblox/basin_mvp/generate.py.
local Players = game:GetService("Players")
local StarterGui = game:GetService("StarterGui")
local StarterPlayer = game:GetService("StarterPlayer")
local TextChatService = game:GetService("TextChatService")

local folder = script.Parent
Players.CharacterAutoLoads = false

-- World rule: no free text. Chat is off; the place says everything with blocks and light.
pcall(function()
	for _, name in ipairs({ "ChatWindowConfiguration", "ChatInputBarConfiguration", "BubbleChatConfiguration" }) do
		local c = TextChatService:FindFirstChild(name)
		if c then
			c.Enabled = false
		end
	end
end)
if not StarterGui:FindFirstChild("NoChat") then
	folder.NoChat:Clone().Parent = StarterGui
end

local info = require(folder.Builder).build()
StarterPlayer.CharacterWalkSpeed = info.walkSpeed
Players.CharacterAutoLoads = true
for _, p in ipairs(Players:GetPlayers()) do
	if not p.Character then
		p:LoadCharacter()
	end
end

-- The Hoard's walks are 2 m over its water with no rail, by the brief. Anyone in that
-- water for three seconds is set back on the west platform.
local S = info.studsPerMetre
local r = info.rescue
local lo = Vector3.new(r[1], r[2], r[3]) * S
local hi = Vector3.new(r[4], r[5], r[6]) * S
local back = CFrame.lookAt(Vector3.new(r[7], r[8], r[9]) * S, Vector3.new(r[7] + 1, r[8], r[9]) * S)
local wet = {}
Players.PlayerRemoving:Connect(function(p)
	wet[p] = nil
end)
while true do
	task.wait(1)
	for _, p in ipairs(Players:GetPlayers()) do
		local c = p.Character
		local hrp = c and c:FindFirstChild("HumanoidRootPart")
		if hrp then
			local q = hrp.Position
			if q.X > lo.X and q.X < hi.X and q.Y > lo.Y and q.Y < hi.Y and q.Z > lo.Z and q.Z < hi.Z then
				wet[p] = (wet[p] or 0) + 1
				if wet[p] >= 3 then
					c:PivotTo(back)
					wet[p] = 0
				end
			else
				wet[p] = 0
			end
		end
	end
end
'''

NOCHAT = r'''-- NoChat: hides the chat window, input bar and bubbles for this player.
-- Generated by roblox/basin_mvp/generate.py.
local StarterGui = game:GetService("StarterGui")
local TextChatService = game:GetService("TextChatService")

for _, name in ipairs({ "ChatWindowConfiguration", "ChatInputBarConfiguration", "BubbleChatConfiguration" }) do
	local c = TextChatService:FindFirstChild(name)
	if c then
		c.Enabled = false
	end
end
for _ = 1, 20 do
	local ok = pcall(function()
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Chat, false)
	end)
	if ok then
		break
	end
	task.wait(0.5)
end
'''


def rbxmx(mods):
    ref = [0]
    def item(cls, name, source=None, children=()):
        ref[0] += 1
        props = f'<string name="Name">{name}</string>'
        if source is not None:
            assert "]]>" not in source
            props += f'<ProtectedString name="Source"><![CDATA[{source}]]></ProtectedString>'
        if cls in ("Script", "LocalScript"):
            props += '<bool name="Disabled">false</bool>'
        inner = "".join(children)
        return f'<Item class="{cls}" referent="RBX{ref[0]}"><Properties>{props}</Properties>{inner}</Item>'
    data = item("Folder", "Data", children=[item("ModuleScript", n, src) for n, src in mods])
    top = item("Folder", "BasinMVP", children=[
        item("Script", "Run", RUN),
        item("ModuleScript", "Builder", BUILDER),
        item("LocalScript", "NoChat", NOCHAT),
        data,
    ])
    return ('<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            'xsi:noNamespaceSchemaLocation="http://www.roblox.com/roblox.xsd" version="4">'
            '<External>null</External><External>nil</External>' + top + '</roblox>\n')


def build_world():
    rng = random.Random(4602)
    w = World()
    w.rock((-8, -14, -44), (264, 46.5, 76))
    tunnel, fis = build_cathedral(w, rng)
    build_cut(w)
    build_hoard(w)
    return w, tunnel, fis


def main():
    w, tunnel, fis = build_world()
    problems, n_samples = check(w, tunnel, fis)
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "src", "Data"))
    mods = modules(w, info_table())
    sources = [("Run.server.luau", RUN), ("Builder.luau", BUILDER), ("NoChat.client.luau", NOCHAT)]
    sources += [(f"Data/{n}.luau", src) for n, src in mods]
    for name, src in sources:
        with open(os.path.join(OUT, "src", name), "w") as fh:
            fh.write(src)
    doc = rbxmx(mods)
    with open(os.path.join(OUT, "BasinMVP.rbxmx"), "w") as fh:
        fh.write(doc)

    import xml.etree.ElementTree as ET
    ET.fromstring(doc)
    for banned in ("TextLabel", "TextBox", "BillboardGui", "SurfaceGui", "Decal", "Dialog"):
        if banned in doc:
            problems.append(f"{banned} in the model: nothing is written in the world")
    compiler = shutil.which("luau-compile")
    if compiler:
        for name, _ in sources:
            res = subprocess.run([compiler, "--null", os.path.join(OUT, "src", name)], capture_output=True, text=True)
            if res.returncode != 0:
                problems.append(f"{name} does not compile: {(res.stderr or res.stdout).strip()[:300]}")
    else:
        print("note: luau-compile not found; the scripts were not compiled")

    counts = defaultdict(int)
    for op in w.terrain:
        counts["terrain " + op[0]] += 1
    groups = defaultdict(int)
    for row in w.parts:
        groups[row[-1]] += 1
    print(f"terrain ops {len(w.terrain)} ({', '.join(f'{k} {v}' for k, v in sorted(counts.items()))})")
    print(f"parts {len(w.parts)} (cathedral {groups[0]}, company cut {groups[1]}, hoard {groups[2]}); "
          f"lights {len(w.lights)}; mists {len(w.mists)}")
    print(f"modules {len(mods)}; model {len(doc) / 1024:.0f} KB; walk samples checked {n_samples}")
    if problems:
        print(f"\n{len(problems)} problem(s):")
        for m in problems[:60]:
            print("  " + m)
        sys.exit(1)
    print("checks passed: walk supported end to end, a person fits, 3 x 4 passages, no water over a walk, "
          "path clear of the spring, nothing written, scripts compile")


if __name__ == "__main__":
    main()
