"""The four passages of the underground set: cavern:undertunnels/build_N.

    python3 adventure/undertunnels/generate.py <region dir> [--dump cells.pkl]

<region dir> is a COPY of the pre-build region files (r.-1.0.mca, r.0.0.mca
...), read only to refuse a path that would cut a built block. --dump writes
the cell map for adventure/undertunnels/preview.py.

Each passage is 3 wide and 4 high on a smooth centreline (a Catmull-Rom
curve through the waypoints, sampled every 0.1 block): every cell within
1.45 of the line is carved, so a diagonal is a smooth band, never a
staircase. The floor follows a smooth height profile quantised to half
blocks, so every step across the width is a bottom slab and the walk never
needs a jump. Each end is a level, straight 3 x 4 threshold on the door
axis. The story beats are in adventure/undertunnels/STORY.md: each is one
object or change placed at a share of the walk, with quiet stretches
between, and a lit thread (light 4 or more on every walk cell) throughout.

  root way       waterworks gallery (-41..-39, -16, 184) -> Root Cathedral north door (-161..-159, -40, 290)
  company cut    Root Cathedral east door (-120, -40, 324..326) -> the Hoard west door (0, -38, 329..331)
  old pipe       the Hoard east door (90, -38, 329..331) -> the Undercity west door (200, -40, 369..371)
  miners' crawl  the Undercity north door (249..251, -40, 330) -> the Glitter Drop hall (187..189, -50, 281)
  keeper's way   the Hoard's south door (44..46, -38, 360) -> the Aquarium north door (44..46, -38, 410)

Keeps clear of: the gallery (nothing written at z <= 183), the Glitter Drop
hall (nothing at z <= 280), and the four cavern boxes (the Aquarium's is
x -5..95, z 410..505). The Cathedral and
the Undercity carve their own 3 x 4 doors; a passage stops one block outside
their faces and writes nothing inside their boxes. The Hoard is not rebuilt:
its door faces (x 0 and x 90) held a 1 x 3 door in front of its 3 x 4
thresholds (x 1..3 and 87..89), so this generator opens those two faces to
3 x 4 (z 329..331, y -38..-35) and lines the face cells round them, and
writes nothing else in the Hoard. Its south wall at x 44..46, z 360 closes
the Hoard's 3 x 4 south spur and threshold (z 357..359); the keeper's way
opens it 3 x 4, with the threshold's plank floor carried out onto the step.
Rerunning cavern:hoard closes all three doors again; run this after it. At the hall the crawl opens the south wall (z 281) and
nothing north of it.

Every carved cell is wrapped in a one-block shell (the rock holds aquifer
water and lava); still water is placed only where every neighbour is solid;
a cell is refused if the region copy shows a built block there. The first
tunnels (2026-11-04, one wide) are backfilled: their open cells are listed in
v1_open.txt, and those the new passages do not reuse are filled with
deepslate.

Force-load: every chunk printed at the end. Not protected by a region yet.
"""
import gzip, math, pathlib, pickle, random, struct, sys, zlib
from collections import deque

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parents[1] / "server/datapacks/cavern/data/cavern/function/undertunnels"
argv = sys.argv[1:]
DUMP = None
if "--dump" in argv:
    i = argv.index("--dump"); DUMP = argv[i + 1]; del argv[i:i + 2]
REGION = pathlib.Path(argv[0]) if argv else None

R0 = 1.45            # half-width of the walk: 3 wide on an axis, a smooth band on a diagonal
H0 = 4               # clear height
DOOR_RUN = 4.5       # the straight, level, exact 3 x 4 threshold at each end
MAX_CMDS = 30000     # commands per function file
MIN_LIGHT = 4

# cavern boxes (x0, x1, z0, z1): nothing is written inside them except the Hoard's door faces
BOXES = {"rootcathedral": (-200, -120, 290, 360), "hoard": (0, 90, 300, 360), "undercity": (200, 300, 330, 410),
         "aquarium": (-5, 95, 410, 505)}
HOARD_WE = {(x, y, z) for x in (0, 90) for z in range(328, 333) for y in range(-39, -33)}
HOARD_S = {(x, y, 360) for x in range(43, 48) for y in range(-39, -33)}    # the Hoard's south face round the keeper's door
HOARD_FACES = HOARD_WE | HOARD_S
GALLERY_LAMP = (-38, -14, 182)   # the gallery's sea lantern: the root way's first light


def in_box(c):
    return any(x0 <= c[0] <= x1 and z0 <= c[2] <= z1 for x0, x1, z0, z1 in BOXES.values())


def forbidden(c):
    """Cells never written: a cavern box (but the Hoard's door faces), the gallery, the hall."""
    x, y, z = c
    if c in HOARD_FACES:
        return False
    if in_box(c):
        return True
    if -60 <= x <= -20 and z <= 183:
        return True
    if 140 <= x <= 230 and z <= 280:
        return True
    return False


TUNNELS = {
    "root": dict(
        seed=11,
        pts=[(-40, 184), (-40, 191), (-46, 202), (-62, 216), (-84, 228), (-108, 238), (-130, 250),
             (-148, 264), (-158, 276), (-160, 283), (-160, 289)],
        keep=lambda x, z: 184 <= z <= 289,
        prof=[(0, -16), (0.07, -16), (0.64, -34), (0.76, -34), (0.97, -40), (1, -40)],
    ),
    "cut": dict(
        seed=2,
        pts=[(-119, 325), (-113, 325), (-105, 323), (-97, 326), (-90, 330), (-82, 330), (-60, 330),
             (-30, 330), (0, 330)],
        keep=lambda x, z: -119 <= x <= 0,
        prof=[(0, -40), (0.21, -40), (0.26, -39), (0.66, -39), (0.71, -38), (1, -38)],
    ),
    "pipe": dict(
        seed=3,
        pts=[(90, 330), (97, 330), (112, 330), (124, 333), (134, 340), (160, 362), (170, 368),
             (180, 370), (199, 370)],
        keep=lambda x, z: 90 <= x <= 199,
        prof=[(0, -38), (0.06, -38), (0.92, -40), (1, -40)],
    ),
    "keeper": dict(
        seed=7,
        pts=[(45, 360), (45, 366), (40, 372), (22, 374), (12, 381), (18, 388), (34, 387), (56, 387), (72, 390),
             (78, 397), (68, 402), (54, 401), (46, 404), (45, 409)],
        keep=lambda x, z: 360 <= z <= 409,
        prof=[(0, -38), (0.05, -38), (0.30, -39), (0.88, -39), (0.97, -38), (1, -38)],
    ),
    "crawl": dict(
        seed=5,
        pts=[(250, 329), (250, 323), (248, 314), (240, 305), (226, 298), (208, 293), (194, 290),
             (188, 286), (188, 281)],
        keep=lambda x, z: 281 <= z <= 329,
        prof=[(0, -40), (0.06, -40), (0.44, -45), (0.56, -45), (0.94, -50), (1, -50)],
    ),
}
ORDER = ["root", "cut", "pipe", "crawl", "keeper"]

NATURAL = set("""stone deepslate tuff granite diorite andesite calcite dirt gravel clay smooth_basalt cobbled_deepslate
coal_ore iron_ore copper_ore gold_ore redstone_ore lapis_ore diamond_ore emerald_ore deepslate_coal_ore deepslate_iron_ore
deepslate_copper_ore deepslate_gold_ore deepslate_redstone_ore deepslate_lapis_ore deepslate_diamond_ore deepslate_emerald_ore
bedrock dripstone_block pointed_dripstone moss_block moss_carpet glow_lichen infested_deepslate infested_stone raw_iron_block
raw_copper_block sand sandstone magma_block obsidian air cave_air water lava amethyst_block budding_amethyst sculk
sculk_vein rooted_dirt hanging_roots seagrass cave_vines cave_vines_plant""".split())


# ------------------------------------------------------------------ region copy (read only)
def nbt(b):
    p = [0]

    def rd(n):
        v = b[p[0]:p[0] + n]; p[0] += n; return v

    def s():
        return rd(struct.unpack(">H", rd(2))[0]).decode("utf-8", "replace")

    def pl(t):
        if t == 1: return struct.unpack(">b", rd(1))[0]
        if t == 2: return struct.unpack(">h", rd(2))[0]
        if t == 3: return struct.unpack(">i", rd(4))[0]
        if t == 4: return struct.unpack(">q", rd(8))[0]
        if t == 5: return struct.unpack(">f", rd(4))[0]
        if t == 6: return struct.unpack(">d", rd(8))[0]
        if t == 7: return rd(struct.unpack(">i", rd(4))[0])
        if t == 8: return s()
        if t == 9:
            et = rd(1)[0]; n = struct.unpack(">i", rd(4))[0]
            return [pl(et) for _ in range(n)]
        if t == 10:
            d = {}
            while True:
                tt = rd(1)[0]
                if tt == 0: return d
                k = s(); d[k] = pl(tt)
        if t == 11:
            n = struct.unpack(">i", rd(4))[0]; return struct.unpack(">%di" % n, rd(4 * n))
        if t == 12:
            n = struct.unpack(">i", rd(4))[0]; return struct.unpack(">%dq" % n, rd(8 * n))
        raise ValueError(t)
    t = rd(1)[0]; s(); return pl(t)


_files, _chunks = {}, {}


def world(x, y, z):
    if REGION is None:
        return "deepslate"
    k = (x >> 4, z >> 4)
    if k not in _chunks:
        path = REGION / f"r.{x >> 9}.{z >> 9}.mca"
        if path not in _files:
            _files[path] = path.read_bytes()
        f = _files[path]; i = 4 * ((k[0] & 31) + (k[1] & 31) * 32)
        off = int.from_bytes(f[i:i + 3], "big"); secs = {}
        if off:
            o = off * 4096; ln = struct.unpack(">i", f[o:o + 4])[0]; d = f[o + 5:o + 4 + ln]
            c = nbt(zlib.decompress(d) if f[o + 4] == 2 else gzip.decompress(d))
            for sec in c.get("sections", []):
                bs = sec.get("block_states")
                if bs:
                    secs[sec["Y"]] = ([e["Name"].replace("minecraft:", "") for e in bs["palette"]], bs.get("data"))
        _chunks[k] = secs
    secs = _chunks[k]
    if (y >> 4) not in secs:
        return "air"
    names, data = secs[y >> 4]
    if data is None:
        return names[0]
    i = ((y & 15) << 8) | ((z & 15) << 4) | (x & 15)
    bits = max(4, (len(names) - 1).bit_length()); per = 64 // bits
    v = data[i // per]
    if v < 0:
        v += 1 << 64
    return names[(v >> ((i % per) * bits)) & ((1 << bits) - 1)]


# ------------------------------------------------------------------ smooth noise
class Noise:
    """Sums of low-frequency sines with seeded directions and phases: blotches, not speckle."""

    def __init__(self, seed, n=4):
        r = random.Random(seed)
        self.w = []
        for _ in range(n):
            a, b = r.uniform(0, 2 * math.pi), r.uniform(-1, 1)
            m = math.sqrt(1 - b * b)
            self.w.append((math.cos(a) * m, b, math.sin(a) * m, r.uniform(0.7, 1.4), r.uniform(0, 2 * math.pi)))

    def __call__(self, x, y=0.0, z=0.0, f=0.15):
        return sum(math.sin(f * k * (dx * x + dy * y + dz * z) + p) for dx, dy, dz, k, p in self.w) / len(self.w) * 1.6


def n1(seed, f):
    r = random.Random(seed)
    ph = [(r.uniform(0.6, 1.5), r.uniform(0, 6.3)) for _ in range(3)]
    return lambda s: sum(math.sin(f * k * s + p) for k, p in ph) / 3 * 1.5


def smooth(a):
    a = min(1.0, max(0.0, a))
    return a * a * (3 - 2 * a)


# ------------------------------------------------------------------ centreline
def catmull(pts, per=120):
    """Centripetal Catmull-Rom through the waypoints; the ends are extended straight."""
    P = list(pts)
    P = [(2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1])] + P + [(2 * P[-1][0] - P[-2][0], 2 * P[-1][1] - P[-2][1])]
    out = []

    def tj(ti, a, b):
        return ti + max(1e-6, math.hypot(b[0] - a[0], b[1] - a[1])) ** 0.5

    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        t0 = 0.0; t1 = tj(t0, p0, p1); t2 = tj(t1, p1, p2); t3 = tj(t2, p2, p3)
        for j in range(per):
            t = t1 + (t2 - t1) * j / per

            def lerp(a, b, ta, tb):
                return tuple(((tb - t) * a[k] + (t - ta) * b[k]) / (tb - ta) for k in (0, 1))
            A1 = lerp(p0, p1, t0, t1); A2 = lerp(p1, p2, t1, t2); A3 = lerp(p2, p3, t2, t3)
            B1 = lerp(A1, A2, t0, t2); B2 = lerp(A2, A3, t1, t3)
            out.append(lerp(B1, B2, t1, t2))
    out.append(tuple(map(float, pts[-1])))
    return out


def resample(raw, ds=0.1):
    acc = [0.0]
    for a, b in zip(raw, raw[1:]):
        acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    L = acc[-1]; out = []; j = 0
    n = int(L / ds)
    for i in range(n + 1):
        s = L * i / n
        while j < len(acc) - 2 and acc[j + 1] < s:
            j += 1
        u = (s - acc[j]) / max(1e-9, acc[j + 1] - acc[j])
        out.append((raw[j][0] + (raw[j + 1][0] - raw[j][0]) * u, raw[j][1] + (raw[j + 1][1] - raw[j][1]) * u, s))
    return out, L


def profile(ctrl, L):
    """Feet height at arc length s: smoothstep between control points, each control a level landing."""
    def h(s):
        u = s / L
        for (u0, h0), (u1, h1) in zip(ctrl, ctrl[1:]):
            if u <= u1:
                return h0 + (h1 - h0) * smooth((u - u0) / max(1e-9, u1 - u0))
        return ctrl[-1][1]
    return h


# ------------------------------------------------------------------ geometry
COLS = {}        # (x, z) -> dict(t, s, d, dist, q, H, kind, i, base)
KEEP_CH = (0.40, 0.84)          # the keeper's way: the runnel's share of the walk
GEO = {}


def make_widths(name, L, nl, nr):
    def widths(s):
        """Half-widths left and right of the line, and the clear height."""
        if s < DOOR_RUN or s > L - DOOR_RUN:
            return R0, R0, H0
        ramp = smooth(min(s - DOOR_RUN, L - DOOR_RUN - s) / 4.0)
        u = s / L
        Rl = Rr = R0; H = H0
        if name == "root":
            Rl += ramp * 0.55 * max(0.0, nl(s)); Rr += ramp * 0.55 * max(0.0, nr(s))
            if 4.0 <= s <= 11.0:                        # the first drop: a cup beside the path
                Rl = max(Rl, R0 + 1.1 * smooth((s - 4.0) / 2.0) * smooth((11.0 - s) / 2.0))
            pk = 1 - abs(u - 0.70) * L / 8.0            # the pocket where roots meet the pool
            if pk > 0:
                Rl = max(Rl, R0 + 2.2 * smooth(pk * 1.6)); Rr = max(Rr, R0 + 0.8 * smooth(pk * 1.6))
                H = H0 + (1 if pk > 0.3 else 0)
        elif name == "cut":
            if s < 24:                                  # the roots' fissure, before the survey line
                f = smooth((24 - s) / 6.0)
                Rl += f * 0.5 * max(0.0, nl(s)); Rr += f * 0.5 * max(0.0, nr(s))
            if 0.44 * L <= s <= 0.62 * L:                # the spring's channel, on the right
                Rr = R0 + 1.0
        elif name == "keeper":
            if 4.0 <= s - 0.24 * L <= 11.0:              # the leak: a cup on the left
                v = s - 0.24 * L
                Rl = R0 + 1.1 * smooth((v - 4.0) / 2.0) * smooth((11.0 - v) / 2.0)
            if KEEP_CH[0] * L <= s <= KEEP_CH[1] * L:   # the living runnel, on the right
                Rr = R0 + 1.0
        elif name == "crawl":
            Rr += ramp * 0.7 * max(0.0, nr(s)); Rl += ramp * 0.35 * max(0.0, nl(s))
            pk = 1 - abs(u - 0.50) * L / 5.0             # the rest: a niche on the right
            if pk > 0:
                Rr = max(Rr, R0 + 1.8 * smooth(pk * 2.0))
            if u > 0.76:                                 # the face: lamps set down on the right
                Rr = max(Rr, R0 + 0.9 * smooth((u - 0.76) * L / 3.0))
        return Rl, Rr, H
    return widths


for name in ORDER:
    T = TUNNELS[name]
    samples, L = resample(catmull(T["pts"]))
    h = profile(T["prof"], L)
    tang = []
    for i in range(len(samples)):
        a = samples[max(0, i - 3)]; b = samples[min(len(samples) - 1, i + 3)]
        dx, dz = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dz)
        tang.append((dx / m, dz / m))
    GEO[name] = dict(samples=samples, L=L, h=h, tang=tang)
    T["L"] = L
    widths = T["widths"] = make_widths(name, L, n1(T["seed"] * 7 + 1, 0.11), n1(T["seed"] * 7 + 2, 0.13))
    best = {}
    for i, (x, z, s) in enumerate(samples):
        for cx in range(math.floor(x - 4), math.ceil(x + 4) + 1):
            for cz in range(math.floor(z - 4), math.ceil(z + 4) + 1):
                dd = (cx - x) ** 2 + (cz - z) ** 2
                if dd < 16 and dd < best.get((cx, cz), (99.0,))[0]:
                    best[(cx, cz)] = (dd, i)
    for (cx, cz), (dd, i) in best.items():
        if not T["keep"](cx, cz):
            continue
        x, z, s = samples[i]
        tx, tz = tang[i]
        d = (cx - x) * (-tz) + (cz - z) * tx           # + is right of the direction of travel
        dist = math.sqrt(dd)
        Rl, Rr, H = widths(s)
        lim = Rr if d >= 0 else Rl
        shelf = name == "pipe" and DOOR_RUN + 1 < s < L - DOOR_RUN - 1 and dist <= 2.35
        if dist > lim + 1e-9 and not shelf:
            continue
        q = round(h(s) * 2) / 2
        kind = "walk" if dist <= R0 + 1e-9 else "side"
        if name == "pipe" and kind == "side":
            kind = "shelf"
        if name == "cut" and d > R0 and 0.44 * L <= s <= 0.62 * L:
            kind = "channel"
        if name == "keeper" and d > R0 and KEEP_CH[0] * L <= s <= KEEP_CH[1] * L:
            kind = "channel"
        if (cx, cz) in COLS:
            raise SystemExit(f"tunnels overlap at {(cx, cz)}")
        base = int(q) if q == int(q) else math.floor(q) + 1
        COLS[(cx, cz)] = dict(t=name, s=s, d=d, dist=dist, q=q, H=H, kind=kind, i=i, base=base)

# ------------------------------------------------------------------ carved volume
INTERIOR = {}    # cell -> "air", "SLAB" (resolved below) or "water"
SOLID = {}       # the shell, floors, ceilings
SEALS = {}       # hidden solids beyond the shell (round water and roots)
OWNER = {}       # carved cell -> column

for (x, z), c in COLS.items():
    base = c["base"]
    if c["kind"] == "shelf":
        for k in (1, 2):
            INTERIOR[(x, base + k, z)] = "air"; OWNER[(x, base + k, z)] = (x, z)
        continue
    if c["q"] != int(c["q"]):
        INTERIOR[(x, base - 1, z)] = "SLAB"; OWNER[(x, base - 1, z)] = (x, z)
    for k in range(c["H"]):
        INTERIOR[(x, base + k, z)] = "air"; OWNER[(x, base + k, z)] = (x, z)
    if c["kind"] == "channel":
        assert c["q"] == int(c["q"]), ("channel on a half step", x, z)
        INTERIOR[(x, base - 1, z)] = "water"; OWNER[(x, base - 1, z)] = (x, z)

DOOR_CELLS = {
    "keeper": ({(x, y, 360) for x in (44, 45, 46) for y in range(-38, -34)},
               {(x, y, 409) for x in (44, 45, 46) for y in range(-38, -34)}),
    "root": ({(x, y, 184) for x in (-41, -40, -39) for y in range(-16, -12)},
             {(x, y, 289) for x in (-161, -160, -159) for y in range(-40, -36)}),
    "cut": ({(-119, y, z) for z in (324, 325, 326) for y in range(-40, -36)},
            {(0, y, z) for z in (329, 330, 331) for y in range(-38, -34)}),
    "pipe": ({(90, y, z) for z in (329, 330, 331) for y in range(-38, -34)},
             {(199, y, z) for z in (369, 370, 371) for y in range(-40, -36)}),
    "crawl": ({(x, y, 329) for x in (249, 250, 251) for y in range(-40, -36)},
              {(x, y, 281) for x in (187, 188, 189) for y in range(-50, -46)}),
}
for name, ends in DOOR_CELLS.items():
    for cells in ends:
        zs = {c[2] for c in cells}
        if len(zs) == 1:
            plane = {c for c in INTERIOR if c[2] == next(iter(zs)) and COLS[(c[0], c[2])]["t"] == name}
        else:
            x0 = next(iter(cells))[0]
            plane = {c for c in INTERIOR if c[0] == x0 and COLS[(c[0], c[2])]["t"] == name}
        assert plane == cells and all(INTERIOR[c] == "air" for c in cells), \
            (name, "door plane is not exactly 3 x 4", sorted(plane ^ cells)[:8])

# ------------------------------------------------------------------ palettes
NZ = {name: [Noise(TUNNELS[name]["seed"] * 31 + k) for k in range(6)] for name in ORDER}
COPPER = [("waxed_exposed_copper", "waxed_exposed_cut_copper"),
          ("waxed_weathered_copper", "waxed_weathered_cut_copper"),
          ("waxed_oxidized_copper", "waxed_oxidized_cut_copper")]
FLANGE, RING0 = 6.0, 3.0        # a flange ring every 6 along the pipe, the first 3 from the Hoard
SET_EVERY = 5.0                 # timber sets in the crawl
DATUM_Y = -37                   # the cut's level line
SAW = 14.0                      # where the cut's dressed wall begins


def pipe_stage(s, L, x, y, z):
    """Copper age along the pipe, with a blotchy edge: 0 exposed, 1 weathered, 2 oxidized."""
    u = s / L + 0.035 * NZ["pipe"][0](x, y, z, 0.3)
    return 0 if u < 0.30 else 1 if u < 0.55 else 2


def col_of(c):
    for dx, dy, dz in ((0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
        n = (c[0] + dx, c[1] + dy, c[2] + dz)
        if n in OWNER:
            return OWNER[n]
    return None


def axis_across(col):
    t = GEO[col["t"]]["tang"][col["i"]]
    return "z" if abs(t[0]) >= abs(t[1]) else "x"


def axis_along(col):
    return "x" if axis_across(col) == "z" else "z"


def shell_block(c, where):
    """where: floor (carved above), ceil (carved below) or wall."""
    col = COLS[col_of(c)]
    name, s, L = col["t"], col["s"], TUNNELS[col["t"]]["L"]
    x, y, z = c
    k = y - col["base"]
    nz = NZ[name]
    u = s / L
    if name == "root":
        if where == "floor":
            if s < 3.2 + 0.8 * nz[0](x, 0, z, 0.9):
                return "polished_deepslate"                         # the gallery's floor, three steps in
            if col["d"] < -0.9 and s > 6:
                return "moss_block"                                 # the wet seam
            if col["dist"] < 0.8 and nz[1](x, y, z, 0.25) > -0.3:
                return "cobbled_deepslate"                          # the worn line of the walk
            return "tuff" if nz[2](x, y, z, 0.2) > 0.2 else "deepslate"
        if where == "ceil":
            roots = 0.0 if u < 0.38 else min(0.75, (u - 0.38) * 2.2)
            if nz[3](x, y, z, 0.3) * 0.5 + 0.5 < roots:
                return "rooted_dirt"
            return "tuff" if nz[2](x, y, z, 0.2) > 0.35 else "deepslate"
        if col["d"] < 0 and k <= 0 and s > 6:
            return "moss_block"
        v = nz[4](x, y, z, 0.18) + 0.35 * k
        return "cobbled_deepslate" if v < -0.4 else "deepslate" if v < 0.8 else "tuff"
    if name == "cut":
        if s < SAW + 1.5 * nz[0](x, y, z, 0.5):
            if where == "floor":
                return "tuff" if nz[2](x, y, z, 0.2) > 0.1 else "deepslate"
            if where == "ceil":
                return "rooted_dirt" if nz[3](x, y, z, 0.3) > 0.1 - 0.06 * (SAW - s) else "deepslate"
            return "deepslate" if nz[4](x, y, z, 0.18) + 0.3 * k < 0.6 else "tuff"
        if where == "floor":
            return "polished_deepslate"
        if where == "ceil":
            return "deepslate_tiles"
        if y == DATUM_Y:
            return f"polished_basalt[axis={axis_along(col)}]"
        if u > 0.92 or k <= 0:
            return "deepslate_tiles"
        return "cracked_deepslate_bricks" if nz[5](x, y, z, 0.35) > 0.85 else "deepslate_bricks"
    if name == "pipe":
        plain, cut = COPPER[pipe_stage(s, L, x, y, z)]
        ring = ((s - RING0) % FLANGE) < 1.0 and DOOR_RUN < s < L - DOOR_RUN
        return cut if where == "floor" or ring else plain
    if name == "keeper":
        if where == "floor":
            return "polished_tuff"
        if where == "ceil":
            return "stone_bricks"
        lv = s - 0.24 * L
        if 3.0 < lv < 12.0 + 2.0 * nz[0](x, y, z, 0.4) and col["d"] < 0:
            return "moss_block" if k <= 0 else "tuff"            # the lining failed where the water came in
        if k <= 0:
            return "tuff_bricks"
        moss = 0.0 if u < 0.24 else min(0.7, (u - 0.24) * 1.1)  # the wet takes the lining toward the show
        if nz[4](x, y, z, 0.3) * 0.5 + 0.5 < moss - 0.12 * k:
            return "mossy_stone_bricks"
        return "stone_bricks"
    # the crawl
    if where == "floor":
        if s > L - 3:
            return "cobbled_deepslate"
        return "gravel" if nz[1](x, y, z, 0.3) > 0.25 else "cobbled_deepslate"
    if where == "ceil":
        return "deepslate" if nz[2](x, y, z, 0.2) > -0.5 else "cobbled_deepslate"
    if u > 0.75:
        return "cobbled_deepslate" if nz[4](x, y, z, 0.3) > -0.2 else "deepslate"
    v = nz[4](x, y, z, 0.18) + 0.25 * k
    return "cobbled_deepslate" if v < -0.3 else "deepslate" if v < 0.7 else "tuff"


SLAB_OF = {"polished_deepslate": "polished_deepslate_slab", "cobbled_deepslate": "cobbled_deepslate_slab",
           "tuff": "tuff_slab", "deepslate": "cobbled_deepslate_slab", "moss_block": "cobbled_deepslate_slab",
           "gravel": "cobbled_deepslate_slab", "polished_tuff": "polished_tuff_slab"}
N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def wrap(cells):
    """Shell every face neighbour of the given carved cells that is not carved, not yet set, not forbidden."""
    for (x, y, z) in cells:
        for dx, dy, dz in N6:
            c = (x + dx, y + dy, z + dz)
            if c in INTERIOR or c in SOLID or forbidden(c):
                continue
            above, below = (c[0], c[1] + 1, c[2]), (c[0], c[1] - 1, c[2])
            where = "floor" if above in INTERIOR else "ceil" if below in INTERIOR else "wall"
            SOLID[c] = shell_block(c, where)


wrap(sorted(INTERIOR))

for c, b in list(INTERIOR.items()):
    if b == "SLAB":
        under = SOLID.get((c[0], c[1] - 1, c[2]), "cobbled_deepslate").split("[")[0]
        if COLS[(c[0], c[2])]["t"] == "pipe":
            INTERIOR[c] = under + "_slab[type=bottom,waterlogged=false]"
        else:
            INTERIOR[c] = SLAB_OF.get(under, "cobbled_deepslate_slab") + "[type=bottom,waterlogged=false]"

for c in list(SOLID):
    if c in HOARD_S:          # the Hoard's south face round the keeper's door
        SOLID[c] = "polished_tuff" if (c[0], c[1] + 1, c[2]) in INTERIOR else "tuff_bricks"
    elif c in HOARD_FACES:    # the Hoard's door faces in its own threshold mass
        SOLID[c] = "polished_deepslate" if (c[0], c[1] + 1, c[2]) in INTERIOR else \
            "deepslate_tiles" if (c[1] + c[2]) % 3 else "deepslate_bricks"
    elif c[2] in (281, 282) and COLS[col_of(c)]["t"] == "crawl":
        SOLID[c] = "cobbled_deepslate"        # the broken rim at the hall
for c, b in list(SOLID.items()):
    if b == "gravel":
        SEALS[(c[0], c[1] - 1, c[2])] = "deepslate"   # gravel always stands on rock

# ------------------------------------------------------------------ story beats
DECO = {}        # carved cell -> block, placed after the air
BEATS = []       # (tunnel, label, feet cell, tangent) for the previews


def cols_of(name, s0, s1, pred=lambda c: True):
    return sorted(((k, c) for k, c in COLS.items() if c["t"] == name and s0 <= c["s"] <= s1 and pred(c)),
                  key=lambda kc: (kc[1]["s"], kc[1]["d"]))


def at(name, s, d=0.0, kinds=None):
    return min((abs(c["s"] - s) + abs(c["d"] - d), k) for k, c in COLS.items()
               if c["t"] == name and (kinds is None or c["kind"] in kinds))[1]


def beat(name, label, s):
    k = at(name, s, 0.0, ("walk",))
    BEATS.append((name, label, (k[0], COLS[k]["base"], k[1]), GEO[name]["tang"][COLS[k]["i"]], COLS[k]["s"]))


def wall_beside(cell, side, key):
    """The shell cell beside a carved cell on one side (-1 left, +1 right), and the face it shows."""
    col = COLS[key]
    tx, tz = GEO[col["t"]]["tang"][col["i"]]
    nx, nz_ = -tz, tx
    best = None
    for dx, dz, face in ((1, 0, "east"), (-1, 0, "west"), (0, 1, "south"), (0, -1, "north")):
        n = (cell[0] + dx, cell[1], cell[2] + dz)
        if n in SOLID and n not in INTERIOR:
            dot = (dx * nx + dz * nz_) * side
            if dot > 0.3 and (best is None or dot > best[0]):
                best = (dot, n, face)
    return best


def water_at(c, bottom):
    """Still water in a carved cell, every neighbour sealed."""
    SOLID.pop(c, None)
    INTERIOR[c] = "water"; OWNER[c] = col_of(c) or OWNER.get(c)
    for dx, dy, dz in N6:
        n = (c[0] + dx, c[1] + dy, c[2] + dz)
        if n in INTERIOR or n in SOLID or n in SEALS:
            continue
        if dy == -1:
            SOLID[n] = bottom
        else:
            SEALS[n] = "deepslate"


def lichen_line(name, s0, s1, side, gate=-2.0):
    for key, col in cols_of(name, s0, s1, lambda c: c["kind"] in ("walk", "side")):
        cell = (key[0], col["base"], key[1])
        if INTERIOR.get(cell) != "air" or cell in DECO:
            continue
        w = wall_beside(cell, side, key)
        if w and NZ[name][5](cell[0], cell[1], cell[2], 0.5) >= gate:
            DECO[cell] = f"glow_lichen[{w[2]}=true,waterlogged=false]"


# --- the root way
L = TUNNELS["root"]["L"]
beat("root", "1 the made ends", 3.0)
lichen_line("root", 6.0, L - 1.0, -1)
cup = [k for k, c in cols_of("root", 5.5, 9.5) if c["d"] < -1.6 and c["q"] == int(c["q"])]
assert cup, "no room for the first drop"
for key in cup:
    water_at((key[0], COLS[key]["base"] - 1, key[1]), "clay")
drip = cup[len(cup) // 2]
top = COLS[drip]["base"] + COLS[drip]["H"] - 1
DECO[(drip[0], top, drip[1])] = "pointed_dripstone[vertical_direction=down,thickness=frustum,waterlogged=false]"
DECO[(drip[0], top - 1, drip[1])] = "pointed_dripstone[vertical_direction=down,thickness=tip,waterlogged=false]"
SOLID[(drip[0], top + 1, drip[1])] = "deepslate"
SEALS[(drip[0], top + 2, drip[1])] = "water"           # the seep that feeds the drip
for dx, dy, dz in N6:
    n = (drip[0] + dx, top + 2 + dy, drip[1] + dz)
    if n not in SOLID and n not in INTERIOR:
        SEALS[n] = "deepslate"
beat("root", "2 the first drop", COLS[drip]["s"])

for key, col in cols_of("root", 0.40 * L, L - 1):
    top = (key[0], col["base"] + col["H"] - 1, key[1])
    if INTERIOR.get(top) != "air" or top in DECO or SOLID.get((top[0], top[1] + 1, top[2])) != "rooted_dirt":
        continue
    dens = min(0.55, 0.12 + (col["s"] / L - 0.40) * 1.2)
    if random.Random(hash(top)).random() < dens and col["dist"] > 0.5:
        DECO[top] = "hanging_roots[waterlogged=false]"
for key, col in cols_of("root", 0.42 * L, L - DOOR_RUN):
    if col["dist"] < 0.55 or (col["s"] / L > 0.8 and col["dist"] < 1.2 and NZ["root"][0](key[0], 0, key[1], 0.4) > 0.3):
        c = (key[0], col["base"] + col["H"], key[1])
        if c in SOLID:
            SOLID[c] = "mangrove_roots[waterlogged=false]"      # a root along the crown, the way the water goes
            if (c[0], c[1] + 1, c[2]) not in SOLID:
                SEALS[(c[0], c[1] + 1, c[2])] = "rooted_dirt"
beat("root", "3 the roots arrive", 0.42 * L)

pool = [k for k, c in cols_of("root", 0.66 * L, 0.74 * L) if c["d"] < -2.0 and c["q"] == int(c["q"])]
assert len(pool) >= 4, pool
for key in pool:
    water_at((key[0], COLS[key]["base"] - 1, key[1]), "clay")
for key, col in cols_of("root", 0.62 * L, 0.78 * L):
    c = (key[0], col["base"] - 1, key[1])
    if c in SOLID and any(INTERIOR.get((c[0] + dx, c[1], c[2] + dz)) == "water" for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        SOLID[c] = "calcite"                                     # the pale rim
for key in pool[1::max(1, len(pool) // 3)][:3]:
    col = COLS[key]
    for y in range(col["base"] - 1, col["base"] + col["H"]):
        if (key[0], y, key[1]) in INTERIOR:
            DECO[(key[0], y, key[1])] = "mangrove_roots[waterlogged=%s]" % ("true" if y == col["base"] - 1 else "false")
    SOLID[(key[0], col["base"] + col["H"], key[1])] = "rooted_dirt"
lichen_line("root", 0.62 * L, 0.78 * L, +1, gate=-0.6)
beat("root", "4 where they meet", 0.70 * L)

fruit = [k for k, c in cols_of("root", 0.90 * L, L - DOOR_RUN - 0.5) if 0.9 < c["dist"] <= R0]
random.Random(55).shuffle(fruit)
placed = []
for key in fruit:
    if len(placed) >= 4 or any(abs(COLS[key]["s"] - COLS[p]["s"]) < 3 for p in placed):
        continue
    col = COLS[key]; top = col["base"] + col["H"] - 1
    if (key[0], top + 1, key[1]) not in SOLID or (key[0], top, key[1]) in DECO:
        continue
    SOLID[(key[0], top + 1, key[1])] = "rooted_dirt"
    if len(placed) % 2 == 0:
        DECO[(key[0], top, key[1])] = "cave_vines_plant[berries=false]"
        DECO[(key[0], top - 1, key[1])] = "cave_vines[age=25,berries=true]"
    else:
        DECO[(key[0], top, key[1])] = "cave_vines[age=25,berries=true]"
    placed.append(key)
beat("root", "5 the fruit", 0.93 * L)

# --- the company cut
L = TUNNELS["cut"]["L"]
lichen_line("cut", 0.0, SAW, -1, gate=-0.6)
lichen_line("cut", 8.0, SAW, +1, gate=0.3)
for key, col in cols_of("cut", 0.0, SAW + 0.4):
    if col["dist"] < 0.55:
        c = (key[0], col["base"] + col["H"], key[1])
        if c in SOLID:
            SOLID[c] = (f"stripped_mangrove_log[axis={axis_along(col)}]" if col["s"] > SAW - 0.6
                        else "mangrove_roots[waterlogged=false]")
            if (c[0], c[1] + 1, c[2]) not in SOLID:
                SEALS[(c[0], c[1] + 1, c[2])] = "rooted_dirt"
beat("cut", "1 the roots cut off", SAW - 2)
beat("cut", "2 the level line", 0.32 * L)
s = SAW + 1.0
while s < L - 1.5:
    key = at("cut", s, 0.0, ("walk",))
    col = COLS[key]
    DECO[(key[0], col["base"] + col["H"] - 1, key[1])] = "soul_lantern[hanging=true,waterlogged=false]"
    s += 5.0 if s < 0.90 * L else 3.0
ch = cols_of("cut", 0, L, lambda c: c["kind"] == "channel")
ch_s0 = min(c["s"] for k, c in ch); ch_s1 = max(c["s"] for k, c in ch)
for key, col in ch:
    if col["s"] < ch_s0 + 5.0:
        cell = (key[0], col["base"], key[1])
        w = wall_beside(cell, +1, key)
        if w and random.Random(hash(cell)).random() < 0.9 - (col["s"] - ch_s0) * 0.16:
            DECO[cell] = f"glow_lichen[{w[2]}=true,waterlogged=false]"
for key, col in ch:
    if col["s"] < ch_s1 - 0.6:
        continue
    n = (key[0] + 1, col["base"] - 1, key[1])                 # the culvert carries the water on east, into the rock
    assert n in SOLID and (n[0], n[2]) not in COLS, n
    water_at(n, "deepslate_tiles")
    for y in (col["base"], col["base"] + 1):
        SOLID[(n[0], y, n[2])] = "iron_bars[waterlogged=false]"
        SEALS[(n[0] + 1, y, n[2])] = "deepslate_tiles"
    top = col["base"] + col["H"] - 1
    DECO[(key[0], top, key[1])] = "iron_chain[axis=y,waterlogged=false]"
    DECO[(key[0], top - 1, key[1])] = "iron_chain[axis=y,waterlogged=false]"
beat("cut", "3 the spring led away", ch_s0 + 2)
beat("cut", "3 the grate", ch_s1 - 3)
beat("cut", "4 the threshold", L - 7)

# --- the old pipe
L = TUNNELS["pipe"]["L"]
LIGHTS_CHANGE = 0.55 * L
rings = []
s = RING0
while s < L - 2:
    rings.append(s); s += FLANGE
first_lamp = None
for j, rs_ in enumerate(rings):
    for side in (-1, +1):
        key = at("pipe", rs_ + 0.5, side * 2.0)
        col = COLS[key]
        if col["kind"] == "shelf":
            bulb = (key[0], col["base"] + 3, key[1])          # the shoulder over the shelf
            lamp = (key[0], col["base"] + 2, key[1])
        else:
            key = at("pipe", rs_ + 0.5, side * 1.0, ("walk",))
            col = COLS[key]
            bulb = (key[0], col["base"] + col["H"], key[1])   # the crown, near the doors
            lamp = (key[0], col["base"] + col["H"] - 1, key[1])
        if bulb not in SOLID:
            continue
        if rs_ < LIGHTS_CHANGE:
            SOLID[bulb] = "waxed_exposed_copper_bulb[lit=true,powered=false]"   # the bulbs go on burning
        else:
            SOLID[bulb] = "waxed_oxidized_copper_bulb[lit=false,powered=false]"
            if (side == -1) == (j % 2 == 0):
                DECO[lamp] = "lantern[hanging=true,waterlogged=false]"
                first_lamp = first_lamp or rs_


def tap(s, lamp):
    key = at("pipe", s, 2.0, ("shelf",))
    col = COLS[key]
    DECO[(key[0], col["base"] + 1, key[1])] = "water_cauldron[level=3]"
    DECO[(key[0], col["base"] + 2, key[1])] = "lightning_rod[facing=down,powered=false,waterlogged=false]"
    if lamp:
        k2 = at("pipe", s + 1.5, 2.0, ("shelf",))
        DECO[(k2[0], COLS[k2]["base"] + 2, k2[1])] = "lantern[hanging=true,waterlogged=false]"


tap(RING0 + 2 * FLANGE + 3, False)
beat("pipe", "1 the meter", RING0 + 2 * FLANGE + 3)
beat("pipe", "2 the pipe ages", 0.40 * L)
beat("pipe", "3 the light changes hands", first_lamp)
tap(0.75 * L, True)
beat("pipe", "4 the tap", 0.75 * L)
for key, col in cols_of("pipe", 0.92 * L + 1, L - 0.5):
    if col["dist"] < 0.55 and col["q"] == int(col["q"]) and NZ["pipe"][3](key[0], 0, key[1], 0.8) > -0.7:
        DECO[(key[0], col["base"], key[1])] = "red_carpet"
key = at("pipe", 0.88 * L, -2.0, ("shelf",))
DECO[(key[0], COLS[key]["base"] + 1, key[1])] = "barrel[facing=up,open=false]"
beat("pipe", "5 the doorstep", 0.95 * L)

# --- the miners' crawl
L = TUNNELS["crawl"]["L"]
LAST_SET = 0.75 * L
sets = []
s = 2.5
while s < LAST_SET:
    sets.append(s); s += SET_EVERY
for j, ss in enumerate(sets):
    slab = cols_of("crawl", ss - 0.5, ss + 0.5)
    for key, col in slab:
        cap = (key[0], col["base"] + col["H"], key[1])
        if cap in SOLID:
            SOLID[cap] = f"stripped_spruce_log[axis={axis_across(col)}]"
        for k in range(col["H"]):
            cell = (key[0], col["base"] + k, key[1])
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (cell[0] + dx, cell[1], cell[2] + dz)
                if n in SOLID and n not in INTERIOR and (n[0], n[2]) not in COLS:
                    SOLID[n] = "stripped_spruce_log[axis=y]"
    if j % 2 == 0:
        key = at("crawl", ss, 0.0, ("walk",))
        col = COLS[key]
        DECO[(key[0], col["base"] + col["H"] - 1, key[1])] = "lantern[hanging=true,waterlogged=false]"
beat("crawl", "1 the first set", sets[0] + 1)
beat("crawl", "2 the drift", 0.30 * L)
for key, col in cols_of("crawl", 4, LAST_SET):
    if col["d"] > R0 + 0.3 and abs(col["s"] - 0.5 * L) > 5 and (key[0], col["base"] - 1, key[1]) in SOLID:
        DECO[(key[0], col["base"], key[1])] = "gravel"            # spoil kicked to the wall foot
niche = sorted((k for k, c in cols_of("crawl", 0.46 * L, 0.54 * L) if c["d"] > 2.1 and c["q"] == int(c["q"])),
               key=lambda k: COLS[k]["s"])
assert len(niche) >= 3, niche
g, b_ = niche[len(niche) // 2 - 1], niche[len(niche) // 2 + 1]
DECO[(g[0], COLS[g]["base"], g[1])] = f"grindstone[face=floor,facing={'east' if axis_across(COLS[g]) == 'z' else 'south'}]"
DECO[(b_[0], COLS[b_]["base"], b_[1])] = "barrel[facing=up,open=false]"
DECO[(b_[0], COLS[b_]["base"] + 1, b_[1])] = "lantern[hanging=false,waterlogged=false]"
beat("crawl", "3 the rest", 0.50 * L)
s = LAST_SET + 3
while s < L - 2:
    cand = [k for k, c in cols_of("crawl", s - 2, s + 2) if c["kind"] == "side" and c["d"] > R0 + 0.3 and c["q"] == int(c["q"])]
    key = min(cand, key=lambda k: abs(COLS[k]["s"] - s) - COLS[k]["d"]) if cand else None
    if key:
        DECO[(key[0], COLS[key]["base"], key[1])] = "lantern[hanging=false,waterlogged=false]"   # set down by the face
    s += 6.0
BUDS = ["small_amethyst_bud", "medium_amethyst_bud", "large_amethyst_bud", "amethyst_cluster"]
FACE_OPP = {"east": "west", "west": "east", "south": "north", "north": "south"}
ra = random.Random(77)
for key, col in cols_of("crawl", LAST_SET + 1, L - 1.5):
    u = (col["s"] - LAST_SET) / (L - LAST_SET)
    for k in (1, 2, 3):
        if col["kind"] == "walk" and k < 3:
            continue
        cell = (key[0], col["base"] + k, key[1])
        if INTERIOR.get(cell) != "air" or cell in DECO:
            continue
        for side in (-1, +1):
            w = wall_beside(cell, side, key)
            if w and ra.random() < 0.10 + 0.30 * u:
                size = min(3, int(u * 3.2 + ra.random() * 1.2))
                if size >= 2 and ra.random() < 0.5:
                    SOLID[w[1]] = "amethyst_block"
                DECO[cell] = f"{BUDS[size]}[facing={FACE_OPP[w[2]]},waterlogged=false]"
                break
beat("crawl", "4 the sets give out", LAST_SET + 5)
beat("crawl", "5 the breakthrough", L - 3)

# --- the keeper's way
L = TUNNELS["keeper"]["L"]
for key, col in cols_of("keeper", 0.0, 2.6, lambda c: c["kind"] == "walk"):
    SOLID[(key[0], col["base"] - 1, key[1])] = "spruce_planks"        # the house's floor runs out onto the step
beat("keeper", "1 the keeper's door", 2.0)
LEAK = 0.24 * L
leak = [k for k, c in cols_of("keeper", LEAK + 5.5, LEAK + 9.5) if c["d"] < -1.6 and c["q"] == int(c["q"])]
assert leak, "no room for the leak"
for key in leak:
    water_at((key[0], COLS[key]["base"] - 1, key[1]), "clay")
    DECO[(key[0], COLS[key]["base"] - 1, key[1])] = "seagrass"
beat("keeper", "2 the leak", LEAK + 7.5)
ch = cols_of("keeper", 0, L, lambda c: c["kind"] == "channel")
for key, col in ch:
    SOLID[(key[0], col["base"] - 2, key[1])] = "clay"
rp = random.Random(91)
for key, col in ch:
    c = (key[0], col["base"] - 1, key[1])
    u = (col["s"] - KEEP_CH[0] * L) / ((KEEP_CH[1] - KEEP_CH[0]) * L)
    r = rp.random()
    if int(col["s"]) % 3 == 0 and c not in DECO and not any(DECO.get((c[0] + a, c[1], c[2] + b_), "").startswith("sea_pickle")
                                                           for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        DECO[c] = f"sea_pickle[pickles={2 + min(2, int(u * 2 + rp.random()))},waterlogged=true]"
    elif r < 0.7:
        DECO[c] = "seagrass"
head = (ch[1][0][0], COLS[ch[1][0]]["base"] - 1, ch[1][0][1])
DECO[head] = "sea_pickle[pickles=4,waterlogged=true]"           # where the water first shows, it glows
beat("keeper", "3 the water comes alive", KEEP_CH[0] * L + 4)
GLASS = (KEEP_CH[1] * L + 0.5, KEEP_CH[1] * L + 4.5)
for key, col in cols_of("keeper", *GLASS, lambda c: c["kind"] == "walk"):
    assert col["q"] == int(col["q"])
    f = (key[0], col["base"] - 1, key[1])
    SOLID[f] = "glass"
    w = (key[0], col["base"] - 2, key[1])
    water_at(w, "clay")
    DECO[w] = "sea_pickle[pickles=3,waterlogged=true]" if (key[0] + key[1]) % 3 == 0 else "seagrass"
beat("keeper", "4 over the water", sum(GLASS) / 2)
s = 6.0
while s < L - 1.5:
    if not (KEEP_CH[0] * L - 2 < s < GLASS[1] + 2):
        key = at("keeper", s, 0.0, ("walk",))
        col = COLS[key]
        DECO[(key[0], col["base"] + col["H"] - 1, key[1])] = "lantern[hanging=true,waterlogged=false]"
    s += 8.0
key = at("keeper", L - 2.5, 0.0, ("walk",))
DECO[(key[0], COLS[key]["base"] + COLS[key]["H"] - 1, key[1])] = "lantern[hanging=true,waterlogged=false]"

# --- where a fissure widens, the wet runs down both walls: lichen on the far wall foot until the thread holds
def rough_light():
    cells = dict(SOLID); cells.update(INTERIOR); cells.update(DECO)
    lt = {c: 7 for c, b in cells.items() if b.startswith("glow_lichen")}
    for c, b in cells.items():
        if b.startswith(("lantern", "cave_vines[")) and "berries=false" not in b:
            lt[c] = 15 if b.startswith("lantern") else 14
    for c in DOOR_CELLS["root"][0]:
        lt[c] = max(lt.get(c, 0), 15 - sum(abs(a - b) for a, b in zip(c, GALLERY_LAMP)))
    q = deque(lt)
    while q:
        c = q.popleft()
        for dx, dy, dz in N6:
            n = (c[0] + dx, c[1] + dy, c[2] + dz)
            if n in INTERIOR and INTERIOR[n] != "water" and lt[c] - 1 > lt.get(n, 0):
                lt[n] = lt[c] - 1; q.append(n)
    return lt


for _ in range(4):
    lt = rough_light()
    dark = [k for k, c in COLS.items() if (c["t"] == "root" or c["t"] == "cut" and c["s"] < SAW + 1) and c["kind"] == "walk"
            and lt.get((k[0], c["base"], k[1]), 0) < MIN_LIGHT]
    if not dark:
        break
    for key in dark:
        cell = (key[0], COLS[key]["base"], key[1])
        for side in (+1, -1):
            w = wall_beside(cell, side, key)
            if w and cell not in DECO:
                DECO[cell] = f"glow_lichen[{w[2]}=true,waterlogged=false]"
                break
        else:
            for k2, c2 in cols_of(COLS[key]["t"], COLS[key]["s"] - 1.5, COLS[key]["s"] + 1.5, lambda c: c["kind"] in ("walk", "side")):
                cl = (k2[0], c2["base"], k2[1])
                w = wall_beside(cl, +1, k2) or wall_beside(cl, -1, k2)
                if w and INTERIOR.get(cl) == "air" and cl not in DECO:
                    DECO[cl] = f"glow_lichen[{w[2]}=true,waterlogged=false]"
                    break

# ------------------------------------------------------------------ checks
PASSABLE = ("glow_lichen", "hanging_roots", "cave_vines", "red_carpet")
for c, b in DECO.items():
    assert c in INTERIOR, ("deco outside the carved volume", c)
    col = COLS[(c[0], c[2])]
    k = c[1] - col["base"]
    if col["kind"] == "walk" and 0 <= k <= 2 and not b.startswith(PASSABLE):
        raise SystemExit(f"{b} blocks the walk at {c} (k={k})")

ALL = {}
ALL.update(SEALS)
ALL.update(SOLID)
ALL.update(INTERIOR)
ALL.update(DECO)
for c in ALL:
    assert not forbidden(c), ("writes into a cavern, the gallery or the hall", c)
for c in (c for c in ALL if in_box(c)):
    assert c in HOARD_FACES, c
    if ALL[c] == "air":
        assert (c in HOARD_WE and 329 <= c[2] <= 331 and -38 <= c[1] <= -35) or \
            (c in HOARD_S and 44 <= c[0] <= 46 and -38 <= c[1] <= -35), ("Hoard face carved outside its door", c)

FLOWTHROUGH = ("air", "glow_lichen", "hanging_roots", "cave_vines", "red_carpet", "lantern", "soul_lantern",
               "iron_chain", "pointed_dripstone")
for c, b in ALL.items():
    if b == "water" or "waterlogged=true" in b or b == "seagrass":
        for dx, dy, dz in N6:
            if dy == 1:
                continue                                      # water never rises
            n = (c[0] + dx, c[1] + dy, c[2] + dz)
            nb = ALL.get(n)
            if nb is None:
                raise SystemExit(f"water at {c} has an unwritten neighbour {n}")
            if nb == "water" or "waterlogged=true" in nb or nb == "seagrass":
                continue
            if nb.startswith(FLOWTHROUGH):
                raise SystemExit(f"water at {c} would flow into {n} ({nb})")

for c, b in DECO.items():
    up, down = ALL.get((c[0], c[1] + 1, c[2]), "rock"), ALL.get((c[0], c[1] - 1, c[2]), "rock")
    if "hanging=true" in b or b.startswith(("hanging_roots", "cave_vines", "pointed_dripstone", "iron_chain")):
        assert up not in ("air", "water"), ("hangs from nothing", b, c, up)
    if b.startswith(("lantern[hanging=false", "barrel", "grindstone", "red_carpet", "water_cauldron", "gravel")):
        assert down not in ("air", "water") and "type=bottom" not in down, ("stands on nothing", b, c, down)
    if b.startswith("glow_lichen") or "amethyst" in b:
        face = b.split("[")[1].split("=")[0] if b.startswith("glow_lichen") else \
            {"east": "west", "west": "east", "north": "south", "south": "north"}[b.split("facing=")[1].split(",")[0]]
        d = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}[face]
        n = (c[0] + d[0], c[1], c[2] + d[1])
        assert n in SOLID, ("attached to nothing", b, c)

bad, natural_fluid, natural_air = [], 0, 0
for c in ALL:
    w = world(*c)
    natural_fluid += w in ("water", "lava")
    natural_air += w in ("air", "cave_air")
    if w not in NATURAL:
        bad.append((c, w))
assert not bad, ("would cut a built block", bad[:10])

# ------------------------------------------------------------------ light
SOURCE = {"lantern": 15, "soul_lantern": 10, "glow_lichen": 7, "cave_vines": 14, "cave_vines_plant": 14,
          "waxed_exposed_copper_bulb": 12, "waxed_weathered_copper_bulb": 8, "amethyst_cluster": 5,
          "large_amethyst_bud": 4, "medium_amethyst_bud": 2, "small_amethyst_bud": 1}


def emits(b):
    base = b.split("[")[0]
    if base.startswith("cave_vines") and "berries=true" not in b:
        return 0
    if "copper_bulb" in base and "lit=true" not in b:
        return 0
    if base == "sea_pickle":
        return {1: 6, 2: 9, 3: 12, 4: 15}[int(b.split("pickles=")[1].split(",")[0])] if "waterlogged=true" in b else 0
    return SOURCE.get(base, 0)


LIGHT = {}
dq = deque()
for c, b in ALL.items():
    e = emits(b)
    if e:
        LIGHT[c] = e; dq.append(c)
for c in DOOR_CELLS["root"][0]:                      # the gallery's lamp, through the gallery's air
    lv = 15 - sum(abs(a - b) for a, b in zip(c, GALLERY_LAMP))
    if lv > LIGHT.get(c, 0):
        LIGHT[c] = lv; dq.append(c)
while dq:
    c = dq.popleft(); lv = LIGHT[c] - 1
    for dx, dy, dz in N6:
        n = (c[0] + dx, c[1] + dy, c[2] + dz)
        if (n not in INTERIOR and ALL.get(n) != "glass") or ALL[n].startswith("barrel"):
            continue
        step = lv - (1 if ALL[n] in ("water", "seagrass") or "waterlogged=true" in ALL[n] else 0)
        if step > LIGHT.get(n, 0):
            LIGHT[n] = step; dq.append(n)

# ------------------------------------------------------------------ walk: BFS door to door, never a jump
WALK = {}
for key, col in COLS.items():
    if col["kind"] in ("shelf", "channel") or INTERIOR.get((key[0], col["base"] - 1, key[1])) == "water":
        continue
    if all(ALL.get((key[0], col["base"] + k, key[1]), "x").startswith(("air",) + PASSABLE) for k in (0, 1)):
        WALK[key] = col["q"]


def bfs(name, a, b):
    start = {(c[0], c[2]) for c in a}; goal = {(c[0], c[2]) for c in b}
    prev = {k: None for k in start}; q = deque(start)
    while q:
        k = q.popleft()
        if k in goal:
            n = 0
            while k:
                k = prev[k]; n += 1
            return n
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            m = (k[0] + dx, k[1] + dz)
            if m in WALK and m not in prev and COLS[m]["t"] == name and abs(WALK[m] - WALK[k]) <= 0.5:
                prev[m] = k; q.append(m)
    return None


REPORT = []
for name in ORDER:
    steps = bfs(name, *DOOR_CELLS[name])
    assert steps, f"{name}: no walk from door to door without a jump"
    band = [k for k, c in COLS.items() if c["t"] == name and c["kind"] == "walk" and k in WALK]
    lows = sorted((LIGHT.get((k[0], COLS[k]["base"], k[1]), 0), k) for k in band)
    under = [k for lv, k in lows if lv < MIN_LIGHT]
    jumps = sum(1 for k in band for dx, dz in ((1, 0), (0, 1)) if (k[0] + dx, k[1] + dz) in WALK
                and COLS[(k[0] + dx, k[1] + dz)]["t"] == name and abs(WALK[(k[0] + dx, k[1] + dz)] - WALK[k]) > 0.5)
    T = TUNNELS[name]
    REPORT.append(f"{name:6s} {T['L']:6.1f} long, feet {T['prof'][0][1]} -> {T['prof'][-1][1]}; door-to-door walk "
                  f"{steps} cells, no jump; light on the walk min {lows[0][0]} ({len(under)} cells under {MIN_LIGHT}); "
                  f"steps over half a block between walk cells: {jumps}")
    assert not under and not jumps, (REPORT[-1], sorted(round(COLS[k]["s"]) for k in under))

# ------------------------------------------------------------------ backfill the first tunnels
V1 = {tuple(map(int, line.split())) for line in (HERE / "v1_open.txt").read_text().split("\n") if line.strip()}
BACKFILL = {c: "deepslate" for c in V1 if c not in ALL and not forbidden(c)}
assert not any(in_box(c) for c in BACKFILL)


# ------------------------------------------------------------------ commands
def boxes(cells):
    """Merge {cell: block} into fill boxes: runs in x, stacked in z, then in y."""
    by = {}
    for c, b in cells.items():
        by.setdefault(b, set()).add(c)
    out = []
    for b, cs in by.items():
        runs, covered = [], set()
        for (x, y, z) in sorted(cs, key=lambda c: (c[1], c[2], c[0])):
            if (x, y, z) in covered:      # already in a run; a run capped at 32 restarts at the next cell
                continue
            x1 = x
            while (x1 + 1, y, z) in cs and x1 - x < 31:
                x1 += 1
            covered.update((xx, y, z) for xx in range(x, x1 + 1))
            runs.append((x, x1, y, z))
        rs = set(runs); used = set(); planes = []
        for r in sorted(runs, key=lambda r: (r[2], r[3], r[0])):
            if r in used:
                continue
            x0, x1, y, z = r; z1 = z; used.add(r)
            while (x0, x1, y, z1 + 1) in rs and (x0, x1, y, z1 + 1) not in used and z1 - z < 31:
                z1 += 1; used.add((x0, x1, y, z1))
            planes.append((x0, x1, y, z, z1))
        ps = set(planes); used = set()
        for p in sorted(planes, key=lambda p: (p[2], p[0], p[3])):
            if p in used:
                continue
            x0, x1, y, z0, z1 = p; y1 = y; used.add(p)
            while (x0, x1, y1 + 1, z0, z1) in ps and (x0, x1, y1 + 1, z0, z1) not in used:
                y1 += 1; used.add((x0, x1, y1, z0, z1))
            out.append((x0, y, z0, x1, y1, z1, b))
    return out


def cmd(bx):
    x0, y0, z0, x1, y1, z1, b = bx
    if (x0, y0, z0) == (x1, y1, z1):
        return f"setblock {x0} {y0} {z0} {b}"
    return f"fill {x0} {y0} {z0} {x1} {y1} {z1} {b}"


HANG = ("hanging=true", "hanging_roots", "cave_vines", "pointed_dripstone", "iron_chain", "lightning_rod")
solids = dict(BACKFILL)
solids.update({c: b for c, b in SEALS.items() if b != "water"})
solids.update(SOLID)
solids.update({c: b for c, b in INTERIOR.items() if "type=bottom" in b})
gravity = {c: b for c, b in solids.items() if b == "gravel"}
for c in gravity:
    del solids[c]
air = {c: "air" for c, b in INTERIOR.items() if b == "air"}
water = {c: "water" for c, b in list(INTERIOR.items()) + list(SEALS.items()) if b == "water"}
for c, b in DECO.items():
    if b == "seagrass" or b.startswith("sea_pickle"):
        water.pop(c, None)              # placed with the deco, as their own waterlogged blocks
stand = {c: b for c, b in DECO.items() if not any(h in b for h in HANG)}
hang = {c: b for c, b in DECO.items() if any(h in b for h in HANG)}

cmds = []
cmds += [cmd(b) for b in sorted(boxes(solids), key=lambda b: (b[1], b[0], b[2]))]
cmds += [cmd(b) for b in sorted(boxes(gravity), key=lambda b: b[1])]
cmds += [cmd(b) for b in boxes(air)]
cmds += [cmd(b) for b in sorted(boxes(water), key=lambda b: b[1])]
cmds += [f"setblock {x} {y} {z} {b}" for (x, y, z), b in sorted(stand.items(), key=lambda kv: kv[0][1])]
cmds += [f"setblock {x} {y} {z} {b}" for (x, y, z), b in sorted(hang.items(), key=lambda kv: -kv[0][1])]

# the commands, expanded, must write exactly the intended cells (last write wins)
want = {}
for layer in (solids, gravity, air, water, stand, hang):
    want.update(layer)
got = {}
for line in cmds:
    t = line.split()
    a = list(map(int, t[1:4] * 2 if t[0] == "setblock" else t[1:7]))
    for x in range(a[0], a[3] + 1):
        for y in range(a[1], a[4] + 1):
            for z in range(a[2], a[5] + 1):
                got[(x, y, z)] = t[-1]
assert got == want, ("commands do not write the intended cells", len(set(want) ^ set(got)),
                     sum(got.get(c) != b for c, b in want.items()))

OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob("build_*.mcfunction"):
    f.unlink()
parts = [cmds[i:i + MAX_CMDS] for i in range(0, len(cmds), MAX_CMDS)]
for i, p in enumerate(parts):
    (OUT / f"build_{i}.mcfunction").write_text("\n".join(p) + "\n")

chunks = sorted({(x >> 4, z >> 4) for (x, y, z) in list(ALL) + list(BACKFILL)})
print(f"{len(cmds)} commands in {len(parts)} file(s); {len(ALL)} cells written, {len(air)} carved air, "
      f"{len(DECO)} deco, {len(BACKFILL)} first-tunnel cells backfilled; {len(chunks)} chunks")
print(f"natural cave air / water or lava cells sealed over: {natural_air} / {natural_fluid}")
for r in REPORT:
    print(r)
for name, label, cell, t, s in BEATS:
    print(f"  {name:6s} {label:28s} s {s:6.1f}  feet {cell}")
print("chunks:", " ".join(f"{a},{b}" for a, b in chunks))

if DUMP:
    with open(DUMP, "wb") as f:
        pickle.dump(dict(ALL=ALL, INTERIOR=INTERIOR, LIGHT=LIGHT, COLS=COLS, BEATS=BEATS, ORDER=ORDER,
                         GEO={k: dict(samples=v["samples"][::5], L=v["L"]) for k, v in GEO.items()},
                         DOORS={k: (sorted(a), sorted(b)) for k, (a, b) in DOOR_CELLS.items()}), f)
