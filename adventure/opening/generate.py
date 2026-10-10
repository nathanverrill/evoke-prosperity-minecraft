"""The opening of Keel, re-sited (cavern:opening/*, 2026-10-09). Phases 1 to 3
and 6a of the Opening and Win Path doc.

- THE GROVE: Keel's centre becomes a piece of dried-out land: rises and
  hollows, a dry streambed, a dry basin, dead trees of every size (saplings
  that never grew, mid trees, one great split-trunk tree), roots at the
  surface, dead bushes, cracked mud. It stays dead.
- THE ROOT CHAMBER: under the Grove, the roots come through the ceiling of
  a cavern; its floor holds the funnel (7x7, 5x5, 3x3) down to the pool.
- THE LAST CHANCE opens: doors, a floor of tables, a bar, a back office with
  the chest of lost things and, under its rug, the trapdoor; a timbered mine
  tunnel runs from there to the root chamber. Vinnie moves to the bar.
- THE GALLERY runs from the pool to Freetown's ledge, narrowing, dressed as
  a mine; THE HALYARD PIPE starts at the pool: a bubble column rises into
  a swim-pipe under the streets to the cistern under Halyard's terrace.
- ADRIAN'S APARTMENT is cloned from the old house by the cart cutting to a
  lot facing the casino across a lane; a beacon on its roof. The old house
  is demolished. (clone.mcfunction, run after the rest.)
- The first version of the Waterworks on the lot east of spawn, its street
  pipes and the pipe's old legs are filled back (fix_lot.mcfunction).
- WELLSPRING: the same Grove, alive, around the well house at the mirror
  town's centre (+644, +102), masking the well house, the bell, the beacons,
  the lift pad, the pond and Hollis Dray.

Run per world, chunks loaded (see builds/sandbox/NOTES.md):
  /function cavern:opening/fix_lot        the old lot drop, pipes and well house back to rock
  /function cavern:opening/prep_0 .. N    lava and water to stone
  /function cavern:opening/carve_0 .. N
  /function cavern:opening/build_0 .. N
  /function cavern:opening/clone          Adrian's apartment, the beacon, the old house gone
  /function cavern:opening/wellspring_0 .. N
"""
import math, random, pathlib
random.seed(2409)
OUT = pathlib.Path(__file__).resolve().parents[2] / "server/datapacks/cavern/data/cavern/function/opening"
OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob("*.mcfunction"):
    f.unlink()

def _h(ix, iz, s):
    n = (ix * 374761393 + iz * 668265263 + s * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n & 0xFFFF) / 65535.0
def noise(x, z, scale, s):
    fx, fz = x / scale, z / scale
    ix, iz = math.floor(fx), math.floor(fz)
    tx, tz = fx - ix, fz - iz
    tx, tz = tx*tx*(3-2*tx), tz*tz*(3-2*tz)
    a, b = _h(ix, iz, s), _h(ix+1, iz, s)
    c, d = _h(ix, iz+1, s), _h(ix+1, iz+1, s)
    return (a*(1-tx) + b*tx)*(1-tz) + (c*(1-tx) + d*tx)*tz
def fbm(x, z, s):
    return 0.6*noise(x, z, 24, s) + 0.3*noise(x, z, 9, s+7) + 0.1*noise(x, z, 4, s+13)

prep, carve, build, wells = [], [], [], []
def chunked(cmds, size, prefix):
    n = 0
    for i in range(0, len(cmds), size):
        (OUT / f"{prefix}_{n}.mcfunction").write_text("\n".join(cmds[i:i+size]) + "\n")
        n += 1
    return n
def prep_box(x0, y0, z0, x1, y1, z1):
    for x in range(x0, x1 + 1, 16):
        for z in range(z0, z1 + 1, 16):
            for y in range(y0, y1 + 1, 32):
                box = f"{x} {y} {z} {min(x+15,x1)} {min(y+31,y1)} {min(z+15,z1)}"
                prep.append(f"fill {box} minecraft:stone replace minecraft:lava")
                prep.append(f"fill {box} minecraft:stone replace minecraft:water")
def sign(x, y, z, rot, lines, wall=None):
    msgs = ",".join(f'"{l}"' for l in (lines + ["", "", ""])[:4])
    if wall:
        return f'setblock {x} {y} {z} minecraft:oak_wall_sign[facing={wall}]{{front_text:{{messages:[{msgs}]}}}}'
    return f'setblock {x} {y} {z} minecraft:oak_sign[rotation={rot}]{{front_text:{{messages:[{msgs}]}}}}'

# ======================================================================
# THE GROVE (a generator used twice: dead at Keel, alive at Wellspring)
# ======================================================================
GCX, GCZ, GRX, GRZ, GY = -92, 183, 22, 19, 64      # Keel's centre; the ground's top block is y 64 (stand 65)
BASIN = (-92, 186)                                  # the dry basin
STREAM = [(-113, 171), (-104, 176), (-96, 180), (-90, 188), (-84, 193), (-76, 197), (-70, 202)]   # the streambed, a polyline
TREES = [  # (dx, dz, kind): kind = sapling | small | mid | great
    (-14, -9, "mid"), (-6, -14, "small"), (6, -11, "sapling"), (14, -6, "mid"), (-17, 2, "small"), (-9, 4, "great"),
    (3, 6, "small"), (11, 2, "mid"), (18, 6, "sapling"), (-4, 12, "mid"), (8, 13, "small"), (-15, 11, "sapling"),
    (16, 12, "small"), (0, -4, "sapling"), (-19, -4, "sapling"), (10, -2, "sapling")]
def grove(cmds, ox, oz, alive, mask):
    """ox, oz: offset from Keel's coordinates. mask(x, z) -> True where nothing may be placed."""
    cx, cz = GCX + ox, GCZ + oz
    def inside(x, z): return math.hypot((x - cx) / GRX, (z - cz) / GRZ) <= 1.0 + 0.1 * (fbm(x, z, 5) - 0.5)
    ground_top = "minecraft:moss_block" if alive else "minecraft:coarse_dirt"
    ground_alt = "minecraft:grass_block" if alive else "minecraft:packed_mud"
    ground_dry = "minecraft:rooted_dirt"
    cols = {}
    for x in range(cx - GRX - 2, cx + GRX + 3):
        for z in range(cz - GRZ - 2, cz + GRZ + 3):
            if not inside(x, z) or mask(x, z): continue
            h = round(3.5 * (fbm(x, z, 1) - 0.5))        # -2..+2 relief
            r = math.hypot((x - cx) / GRX, (z - cz) / GRZ)
            h = round(h * (1 - r * r * 0.6))              # flatter at the rim so it meets the streets
            cols[(x, z)] = GY + h
    # the streambed: a 2-wide trench, one deeper than the ground, following the polyline
    bed = set()
    pts = [(x + ox, z + oz) for x, z in STREAM]
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        n = int(math.hypot(bx - ax, bz - az))
        for i in range(n + 1):
            t = i / max(1, n); x, z = round(ax + (bx - ax) * t), round(az + (bz - az) * t)
            for dx in (0, 1):
                for dz in (0, 1):
                    bed.add((x + dx, z + dz))
    for (x, z), top in cols.items():
        if (x, z) in bed: top -= 1; cols[(x, z)] = top
        # clear the old surface above and lay the new ground: solid from top-3 up to top, air above to +6
        cmds.append(f"fill {x} {top+1} {z} {x} {GY+7} {z} minecraft:air")
        cmds.append(f"fill {x} {top-3} {z} {x} {top-1} {z} minecraft:dirt")
        if (x, z) in bed:
            cmds.append(f"setblock {x} {top} {z} {'minecraft:water' if alive else 'minecraft:gravel'}")
        else:
            v = fbm(x, z, 2)
            blk = ground_top if v < 0.55 else (ground_alt if v < 0.85 else ground_dry)
            cmds.append(f"setblock {x} {top} {z} {blk}")
    # the basin: a stone ring, a 3x3 pit two deep
    bx, bz = BASIN[0] + ox, BASIN[1] + oz
    bt = cols.get((bx, bz), GY)
    if mask(bx, bz): bx, bz = cx - 6, cz + 4; bt = cols.get((bx, bz), GY)
    cmds.append(f"fill {bx-2} {bt} {bz-2} {bx+2} {bt} {bz+2} minecraft:cobbled_deepslate")
    cmds.append(f"fill {bx-1} {bt-2} {bz-1} {bx+1} {bt-1} {bz+1} minecraft:polished_deepslate")
    cmds.append(f"fill {bx-1} {bt} {bz-1} {bx+1} {bt} {bz+1} {'minecraft:water' if alive else 'minecraft:packed_mud'}")
    cmds.append(f"fill {bx-1} {bt+1} {bz-1} {bx+1} {bt+1} {bz+1} minecraft:air")
    cmds.append(f"fill {bx-2} {bt+1} {bz-2} {bx+2} {bt+1} {bz+2} minecraft:cobbled_deepslate_wall replace minecraft:air")
    cmds.append(f"fill {bx-1} {bt+1} {bz-1} {bx+1} {bt+1} {bz+1} minecraft:air")
    # trees
    log = "minecraft:dark_oak_log" if alive else "minecraft:stripped_dark_oak_log"
    wood = "minecraft:dark_oak_wood" if alive else "minecraft:stripped_dark_oak_wood"
    branch = "minecraft:dark_oak_fence"
    leaves = "minecraft:dark_oak_leaves[persistent=true]"
    for dx, dz, kind in TREES:
        x, z = cx + dx, cz + dz
        if (x, z) not in cols or (x, z) in bed or math.hypot(x - bx, z - bz) < 5: continue
        g = cols[(x, z)]
        if kind == "sapling":
            cmds.append(f"setblock {x} {g+1} {z} {'minecraft:dark_oak_sapling' if alive else 'minecraft:dead_bush'}")
            continue
        h = {"small": 4, "mid": 7, "great": 12}[kind]
        if kind == "great":
            cmds.append(f"fill {x-1} {g+1} {z-1} {x+1} {g+3} {z+1} {wood}")           # a thick base
            cmds.append(f"fill {x-1} {g+4} {z-1} {x} {g+h-2} {z} {log}")               # the trunk splits in two
            cmds.append(f"fill {x+1} {g+4} {z+1} {x+1} {g+h} {z+1} {log}")
            cmds.append(f"fill {x-1} {g+h-1} {z-1} {x-1} {g+h+1} {z-1} {log}")
            for (ex, ez, ey, L) in ((-4, 0, h-3, 3), (4, 1, h-1, 3), (0, -4, h-2, 3), (1, 4, h, 3), (-3, 3, h-5, 2), (3, -3, h-4, 2)):
                sx = x + (1 if ex > 0 else -1); sz = z + (1 if ez > 0 else -1)
                cmds.append(f"fill {sx} {g+ey} {sz} {x+ex} {g+ey} {z+ez} {branch}")
                cmds.append(f"setblock {x+ex} {g+ey+1} {z+ez} {branch}")
            for (rx, rz) in ((-2, -2), (2, -2), (-2, 2), (2, 2), (-3, 0), (0, 3)):
                cmds.append(f"setblock {x+rx} {g+1} {z+rz} minecraft:mangrove_roots")
            if alive:
                cmds.append(f"fill {x-5} {g+h-2} {z-5} {x+5} {g+h+2} {z+5} {leaves} replace minecraft:air")
                cmds.append(f"fill {x-3} {g+h+3} {z-3} {x+3} {g+h+3} {z+3} {leaves} replace minecraft:air")
        else:
            cmds.append(f"fill {x} {g+1} {z} {x} {g+h} {z} {log}")
            arms = ((2, 0), (-2, 1), (0, -2), (1, 2)) if kind == "mid" else ((2, 0), (-1, -2))
            for i, (ex, ez) in enumerate(arms):
                ey = g + h - 1 - i
                cmds.append(f"fill {x + (1 if ex > 0 else -1 if ex < 0 else 0)} {ey} {z + (1 if ez > 0 else -1 if ez < 0 else 0)} {x+ex} {ey} {z+ez} {branch}")
                cmds.append(f"setblock {x+ex} {ey+1} {z+ez} {branch}")
            cmds.append(f"setblock {x+1} {g+1} {z} minecraft:mangrove_roots")
            cmds.append(f"setblock {x} {g+1} {z-1} minecraft:mangrove_roots")
            if alive:
                r = 3 if kind == "mid" else 2
                cmds.append(f"fill {x-r} {g+h-1} {z-r} {x+r} {g+h+1} {z+r} {leaves} replace minecraft:air")
    # dead bushes and roots, or grass and flowers
    keys = list(cols.keys())
    for _ in range(70):
        x, z = random.choice(keys)
        if (x, z) in bed or math.hypot(x - bx, z - bz) < 4: continue
        g = cols[(x, z)]
        if alive:
            cmds.append(f"setblock {x} {g+1} {z} {random.choice(['minecraft:short_grass','minecraft:short_grass','minecraft:tall_grass','minecraft:azure_bluet','minecraft:oxeye_daisy','minecraft:fern'])} keep")
        else:
            cmds.append(f"setblock {x} {g+1} {z} {random.choice(['minecraft:dead_bush','minecraft:dead_bush','minecraft:mangrove_roots','minecraft:hanging_roots'])} keep")
    return cols

# --- Keel: the dead Grove ----------------------------------------------------
build.append("# --- the Grove, dead ---")
keel_cols = grove(build, 0, 0, alive=False, mask=lambda x, z: False)

# ======================================================================
# THE ROOT CHAMBER, THE FUNNEL, THE POOL
# ======================================================================
RC = (-92, 47, 183); RR = (16, 9, 14)             # the chamber: centre, radii; y 38..56
def in_chamber(x, y, z):
    (cx, cy, cz), (rx, ry, rz) = RC, RR
    edge = 1.0 + 0.1 * (fbm(x, z, 8) - 0.5) * 2
    return ((x-cx)/(rx*edge))**2 + ((y-cy)/ry)**2 + ((z-cz)/(rz*edge))**2 <= 1.0
carve.append("# --- the root chamber under the Grove ---")
ch_cols = {}
for x in range(RC[0]-RR[0]-2, RC[0]+RR[0]+3):
    for z in range(RC[2]-RR[2]-2, RC[2]+RR[2]+3):
        ys = [y for y in range(RC[1]-RR[1], RC[1]+RR[1]+1) if in_chamber(x, y, z)]
        if len(ys) >= 3:
            ch_cols[(x, z)] = (min(ys), max(ys))
            carve.append(f"fill {x} {min(ys)} {z} {x} {max(ys)} {z} minecraft:air")
build.append("# --- the chamber: floor, lights, the roots through the ceiling ---")
for (x, z), (f, c) in ch_cols.items():
    build.append(f"setblock {x} {f-1} {z} minecraft:cobbled_deepslate")
for _ in range(30):
    x, z = random.choice(list(ch_cols)); f, c = ch_cols[(x, z)]
    build.append(f"fill {x} {c+1} {z} {x} {c+1} {z} minecraft:shroomlight replace minecraft:stone")
    build.append(f"fill {x} {c+1} {z} {x} {c+1} {z} minecraft:shroomlight replace minecraft:deepslate")
# roots: under every tree of the Grove, a root comes through the chamber ceiling; the great tree's are thick
for dx, dz, kind in TREES:
    x, z = GCX + dx, GCZ + dz
    near = [(k, v) for k, v in ch_cols.items() if abs(k[0]-x) <= 1 and abs(k[1]-z) <= 1]
    if not near or kind == "sapling": continue
    (rx, rz), (f, c) = near[0]
    L = {"small": 3, "mid": 6, "great": 11}[kind]
    if kind == "great":
        build.append(f"fill {rx-1} {c-L} {rz-1} {rx+1} {c} {rz+1} minecraft:stripped_dark_oak_wood")
        build.append(f"fill {rx} {c-L-3} {rz} {rx} {c-L-1} {rz} minecraft:stripped_dark_oak_log")
        for (ex, ez) in ((-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, 2)):
            build.append(f"fill {rx+ex} {c-L+2} {rz+ez} {rx+ex} {c} {rz+ez} minecraft:mangrove_roots")
            build.append(f"setblock {rx+ex} {c-L+1} {rz+ez} minecraft:hanging_roots")
    else:
        build.append(f"fill {rx} {c-L} {rz} {rx} {c} {rz} minecraft:stripped_dark_oak_log")
        build.append(f"setblock {rx+1} {c-L+1} {rz} minecraft:mangrove_roots")
        build.append(f"setblock {rx} {c-L+1} {rz+1} minecraft:mangrove_roots")
        build.append(f"setblock {rx} {c-L-1} {rz} minecraft:hanging_roots")
for _ in range(60):   # fine roots everywhere
    x, z = random.choice(list(ch_cols)); f, c = ch_cols[(x, z)]
    L = random.randint(1, 4)
    build.append(f"fill {x} {c-L+1} {z} {x} {c} {z} minecraft:mangrove_roots replace minecraft:air")
    build.append(f"setblock {x} {c-L} {z} minecraft:hanging_roots keep")
# the funnel from the chamber floor
MOUTH = [((-95, -89, 180, 186), 38, 24), ((-94, -90, 181, 185), 23, 8), ((-93, -91, 182, 184), 7, -10)]
POOL_TOP, POOL_FLOOR = -10, -13
carve.append("# --- the funnel ---")
for (x0, x1, z0, z1), ytop, ybot in MOUTH:
    carve.append(f"fill {x0} {ybot} {z0} {x1} {ytop} {z1} minecraft:air")
build.append("# --- the funnel's shelves, lights, the pool, the rail ---")
for k, ((x0, x1, z0, z1), ytop, ybot) in enumerate(MOUTH):
    if k + 1 < len(MOUTH):
        (nx0, nx1, nz0, nz1), _, _ = MOUTH[k + 1]
        build.append(f"fill {x0} {ybot-1} {z0} {x1} {ybot-1} {z1} minecraft:polished_deepslate")
        build.append(f"fill {nx0} {ybot-1} {nz0} {nx1} {ybot-1} {nz1} minecraft:air")
    for y in range(ybot + 4, ytop, 8):
        build.append(f"setblock {x0-1} {y} 183 minecraft:sea_lantern")
        build.append(f"setblock {x1+1} {y} 183 minecraft:sea_lantern")
fl = ch_cols.get((-92, 183), (38, 50))[0]
build.append(f"fill -96 {fl-1} 179 -88 {fl-1} 187 minecraft:polished_deepslate")
build.append(f"fill -95 {fl-1} 180 -89 {fl-1} 186 minecraft:air")
build.append(f"fill -95 {fl-1} 180 -89 38 186 minecraft:air")
build.append(f"fill -96 {fl} 179 -88 {fl} 179 minecraft:iron_bars")
build.append(f"fill -96 {fl} 179 -96 {fl} 187 minecraft:iron_bars")
build.append(f"fill -88 {fl} 179 -88 {fl} 187 minecraft:iron_bars")
build.append(sign(-87, fl, 188, 12, ["FREETOWN", "↓ jump ↓", "the narrow part", "ends in water"]))
build.append(f"fill -94 {POOL_FLOOR} 181 -90 {POOL_FLOOR} 185 minecraft:polished_deepslate")
build.append(f"fill -93 {POOL_FLOOR+1} 182 -91 {POOL_TOP} 184 minecraft:water")
prep_box(-110, POOL_FLOOR - 2, 165, -74, 60, 201)

# ======================================================================
# THE GALLERY: pool -> Freetown's ledge, narrowing, dressed as a mine
# ======================================================================
A, B = (-90, 183), (68, 181)
Y0, Y1 = -9, -30
n = int(math.hypot(B[0]-A[0], B[1]-A[1]))
steps = []
for i in range(n + 1):
    t = i / n
    x, z = round(A[0] + (B[0]-A[0]) * t), round(A[1] + (B[1]-A[1]) * t)
    y = Y0 + round((Y1 - Y0) * t)
    steps.append((x, y, z, i))
    if x >= 66: break
carve.append("# --- the gallery to the ledge ---")
prev = None
for x, y, z, i in steps:
    w, two = 0, 1                                   # two wide throughout: it still feels narrow, nothing can wedge
    carve.append(f"fill {x-w} {y} {z-w} {x+w+two} {y+2} {z+w+two} minecraft:air")
    if prev and prev[0] != x and prev[2] != z:
        carve.append(f"fill {prev[0]} {y} {z} {prev[0]} {y+2} {z} minecraft:air")
    prev = (x, y, z)
build.append("# --- the gallery's floor, timbers, lights, ore ---")
prev = None
for x, y, z, i in steps:
    w, two = 0, 1
    blk = "minecraft:dark_oak_planks" if i % 12 == 0 else "minecraft:polished_deepslate"
    build.append(f"fill {x-w} {y-1} {z-w} {x+w+two} {y-1} {z+w+two} {blk}")
    if prev and prev[0] != x and prev[2] != z:
        build.append(f"setblock {prev[0]} {y-1} {z} minecraft:polished_deepslate")
    if i % 12 == 0:    # a timber frame at the walls
        build.append(f"setblock {x-1} {y} {z-1} minecraft:dark_oak_fence"); build.append(f"setblock {x-1} {y+1} {z-1} minecraft:dark_oak_fence")
        build.append(f"setblock {x+1} {y} {z+1} minecraft:dark_oak_fence"); build.append(f"setblock {x+1} {y+1} {z+1} minecraft:dark_oak_fence")
    if i % 8 == 4:
        build.append(f"setblock {x} {y+2} {z} minecraft:sea_lantern")
    if i % 10 == 7:
        build.append(f"fill {x-w-1} {y} {z-w-1} {x-w-1} {y+1} {z-w-1} minecraft:deepslate_copper_ore replace minecraft:deepslate")
        build.append(f"fill {x-w-1} {y} {z-w-1} {x-w-1} {y+1} {z-w-1} minecraft:copper_ore replace minecraft:stone")
    prev = (x, y, z)
build.append(f"fill -88 -10 182 -86 -10 184 minecraft:polished_deepslate")      # the pool's lip onto the gallery floor
prep_box(-92, -34, 170, 70, -5, 190)

# ======================================================================
# THE HALYARD PIPE: a column from the pool, a swim-pipe under the streets
# ======================================================================
build.append("# --- the Halyard pipe: column from the pool, swim-pipe to the cistern ---")
COL = (-97, 183)
build.append(f"setblock {COL[0]} {POOL_FLOOR} {COL[1]} minecraft:soul_sand")
build.append(f"fill {COL[0]} {POOL_FLOOR+1} {COL[1]} {COL[0]} 57 {COL[1]} minecraft:water")
build.append(f"fill -96 {POOL_FLOOR+1} 183 -94 {POOL_TOP} 183 minecraft:water")                    # the doorway from the pool
for y in range(-6, 58, 8):
    build.append(f"setblock {COL[0]} {y} {COL[1]-1} minecraft:sea_lantern")
build.append(sign(-96, POOL_TOP+1, 185, 0, ["HALYARD", "↑ the column", "then swim", "the pipe"]))
# where the column crosses the root chamber it runs inside a glass tube
build.append(f"fill {COL[0]-1} 35 {COL[1]-1} {COL[0]+1} 58 {COL[1]+1} minecraft:glass")
build.append(f"fill {COL[0]} 35 {COL[1]} {COL[0]} 57 {COL[1]} minecraft:water")
# the pipe: floor 58, water 59..60, air 61..62, ceiling 63. Leg 1 along z 183 (inner z 182..184) from x -98 to -22; leg 2 along x -24 (inner -25..-23) from z 118 to 184
# floor 55, water 56..57, air 58..59, ceiling 60: always under the Grove's ground and the streets
build.append("fill -99 55 181 -21 60 185 minecraft:glass")
build.append("fill -26 55 116 -22 60 185 minecraft:glass")
build.append("fill -98 56 182 -22 59 184 minecraft:air")
build.append("fill -25 56 117 -23 59 184 minecraft:air")
build.append("fill -98 56 182 -22 57 184 minecraft:water")
build.append("fill -25 56 117 -23 57 184 minecraft:water")
build.append(f"fill {COL[0]} 58 {COL[1]} {COL[0]} 59 {COL[1]} minecraft:air")                      # the column pops into the air layer
# the pipe meets the cistern (water y 59..61) from below: a two-block swim up through its floor
build.append("fill -25 56 117 -23 61 118 minecraft:water")
for x in range(-94, -24, 8): build.append(f"setblock {x} 55 183 minecraft:sea_lantern")
for z in range(124, 182, 8): build.append(f"setblock -24 55 {z} minecraft:sea_lantern")
prep_box(-100, 53, 180, -20, 62, 186); prep_box(-27, 53, 115, -21, 62, 186)

# ======================================================================
# THE LAST CHANCE: the interior, the office, the chest, the trapdoor, the tunnel
# ======================================================================
build.append("# --- the Last Chance opens ---")
# the building: x -82..-54, z 241 (front) .. 255 (back), y 65..80; carve the ground floor interior
carve.append("# --- the casino interior ---")
carve.append("fill -80 66 243 -56 71 253 minecraft:air")
build.append("fill -80 65 243 -56 65 253 minecraft:dark_oak_planks")
build.append("fill -80 72 243 -56 72 253 minecraft:dark_oak_planks replace minecraft:air")
build.append("fill -80 65 243 -56 65 253 minecraft:red_carpet replace minecraft:air")
build.append("fill -79 66 244 -57 66 252 minecraft:red_carpet replace minecraft:air")
# the front doors, a double door in the middle of the front face, a step up from the lot
build.append("fill -69 66 241 -68 67 242 minecraft:air")
build.append("setblock -69 66 241 minecraft:dark_oak_door[facing=south,hinge=left,half=lower]")
build.append("setblock -69 67 241 minecraft:dark_oak_door[facing=south,hinge=left,half=upper]")
build.append("setblock -68 66 241 minecraft:dark_oak_door[facing=south,hinge=right,half=lower]")
build.append("setblock -68 67 241 minecraft:dark_oak_door[facing=south,hinge=right,half=upper]")
build.append("fill -69 65 240 -68 65 240 minecraft:dark_oak_stairs[facing=south]")
build.append("fill -69 66 242 -68 66 242 minecraft:red_carpet")
# tables: dark oak slabs on fence legs, with a bit of green felt
for (tx, tz) in ((-76, 246), (-70, 246), (-64, 246), (-76, 250), (-70, 250)):
    build.append(f"setblock {tx} 66 {tz} minecraft:dark_oak_fence")
    build.append(f"fill {tx-1} 67 {tz-1} {tx+1} 67 {tz+1} minecraft:dark_oak_slab[type=top]")
    build.append(f"fill {tx-1} 68 {tz-1} {tx+1} 68 {tz+1} minecraft:green_carpet")
    for (sx, sz) in ((tx-2, tz), (tx+2, tz), (tx, tz-2), (tx, tz+2)):
        build.append(f"setblock {sx} 66 {sz} minecraft:dark_oak_stairs[facing={'east' if sx < tx else 'west' if sx > tx else 'south' if sz < tz else 'north'}]")
# the bar along the back wall, Vinnie behind it
build.append("fill -66 66 251 -57 66 251 minecraft:dark_oak_slab[type=top]")
build.append("fill -66 66 252 -57 67 252 minecraft:air")
build.append("fill -66 67 253 -57 69 253 minecraft:dark_oak_planks replace minecraft:air")
for bx in (-65, -62, -59): build.append(f"setblock {bx} 68 253 minecraft:lantern[hanging=false]")
build.append("fill -66 68 253 -57 68 253 minecraft:dark_oak_slab[type=bottom] replace minecraft:dark_oak_planks")
# the marquee lights inside: copper bulbs in the ceiling
for (lx, lz) in ((-76, 245), (-70, 245), (-64, 245), (-58, 245), (-76, 251), (-70, 251)):
    build.append(f"setblock {lx} 72 {lz} minecraft:waxed_copper_bulb[lit=true]")
# the back office: the left end of the room, walled off, a door
build.append("fill -72 66 247 -72 71 253 minecraft:dark_oak_planks")
build.append("fill -72 66 249 -72 67 249 minecraft:air")
build.append("setblock -72 66 249 minecraft:spruce_door[facing=east,half=lower]")
build.append("setblock -72 67 249 minecraft:spruce_door[facing=east,half=upper]")
build.append("fill -80 66 248 -73 66 252 minecraft:brown_carpet replace minecraft:red_carpet")
build.append("setblock -79 66 252 minecraft:lectern[facing=east]")
build.append("setblock -79 66 248 minecraft:barrel")
build.append("setblock -73 69 250 minecraft:lantern[hanging=true]")
build.append('setblock -76 66 252 minecraft:chest[facing=north]{LootTable:"cavern:lost_things"}')
build.append(sign(-75, 66, 252, 0, ["LOST", "everything they", "left behind", "take what you like"], wall="south"))
# the trapdoor under the rug, and the shaft
build.append("setblock -78 65 250 minecraft:spruce_trapdoor[facing=north,half=top,open=false]")
build.append("fill -78 62 250 -78 64 250 minecraft:air")
build.append("fill -79 61 249 -77 61 251 minecraft:cobbled_deepslate")
build.append("fill -78 62 250 -78 64 250 minecraft:ladder[facing=south] replace minecraft:air")
build.append("setblock -78 65 251 minecraft:dark_oak_planks")
# the mine tunnel: from under the office (-78, 61, 250) to the chamber's edge, descending, timbered, a rail
T0, T1 = (-78, 61, 249), (-92, 44, 195)
carve.append("# --- the mine tunnel from the casino to the root chamber ---")
tn = int(math.hypot(T1[0]-T0[0], T1[2]-T0[2]))
tsteps = []
for i in range(tn + 1):
    t = i / tn
    x, z = round(T0[0] + (T1[0]-T0[0]) * t), round(T0[2] + (T1[2]-T0[2]) * t)
    y = round(T0[1] + (T1[1]-T0[1]) * t)
    tsteps.append((x, y, z, i))
prev = None
for x, y, z, i in tsteps:
    carve.append(f"fill {x-1} {y} {z-1} {x+1} {y+2} {z+1} minecraft:air")
    if prev and prev[0] != x and prev[2] != z:
        carve.append(f"fill {prev[0]} {y} {z} {prev[0]} {y+2} {z} minecraft:air")
    prev = (x, y, z)
prev = None
for x, y, z, i in tsteps:
    build.append(f"fill {x-1} {y-1} {z-1} {x+1} {y-1} {z+1} minecraft:cobbled_deepslate")
    if prev and prev[0] != x and prev[2] != z:
        build.append(f"setblock {prev[0]} {y-1} {z} minecraft:cobbled_deepslate")
    if i % 6 == 0:
        build.append(f"fill {x-1} {y} {z} {x-1} {y+1} {z} minecraft:dark_oak_fence replace minecraft:air")
        build.append(f"fill {x+1} {y} {z} {x+1} {y+1} {z} minecraft:dark_oak_fence replace minecraft:air")
    if i % 6 == 3:
        build.append(f"setblock {x} {y+2} {z} minecraft:lantern[hanging=true] keep")
    if i % 2 == 0:
        build.append(f"setblock {x} {y} {z} minecraft:rail keep")
    prev = (x, y, z)
prep_box(-96, 38, 192, -74, 66, 256)
# simplify (2026-10-10): the lintels placed by the first build come out; headroom is three blocks everywhere
simp = ["# opening/simplify: lintels out of the mine tunnel (one-off on a world that had them)"]
for x, y, z, i in tsteps:
    if i % 6 == 0:
        simp.append(f"fill {x-1} {y+2} {z} {x+1} {y+2} {z} minecraft:air replace minecraft:dark_oak_planks")
(OUT / "simplify.mcfunction").write_text("\n".join(simp) + "\n")

# ======================================================================
# ADRIAN'S APARTMENT: the clone, the beacon, the old house gone
# ======================================================================
DX, DZ = -4, 82
clone = ["# opening/clone: Adrian's apartment faces the casino across a lane; the beacon on its roof; the old house by the cutting is gone",
         "# source: the house and its hidden workshop, x -106..-86, y 63..71, z 144..157; destination corner (-110, 63, 226)",
         "fill -110 63 226 -90 71 239 minecraft:air",
         "fill -110 63 226 -90 63 239 minecraft:soul_soil",
         "clone -106 63 144 -86 71 157 -110 63 226 replace move",
         "# the golem, into the new booth",
         f"tp @e[type=minecraft:copper_golem,tag=keel_npc_billbot] {-101.5+DX} 65 {150.5+DZ} -90 0",
         f"tp @e[type=minecraft:copper_golem,x=-104,y=62,z=147,dx=8,dy=10,dz=8] {-101.5+DX} 65 {150.5+DZ} -90 0",
         "# the beacon: a 3x3 iron base in the roof, the beacon on top, open sky",
         f"fill {-96+DX} 70 {151+DZ} {-94+DX} 70 {153+DZ} minecraft:iron_block",
         f"setblock {-95+DX} 71 {152+DZ} minecraft:beacon",
         f"fill {-97+DX} 71 {150+DZ} {-93+DX} 71 {154+DZ} minecraft:air replace minecraft:stripped_dark_oak_log",
         "# the old site: ground level, nothing left",
         "fill -106 64 144 -86 71 157 minecraft:air",
         "fill -106 64 144 -86 64 157 minecraft:soul_soil",
         "fill -106 63 144 -86 63 157 minecraft:soul_soil replace minecraft:air",
         "kill @e[type=minecraft:item,x=-110,y=60,z=140,dx=25,dy=15,dz=20]",
         "# a lane of cobble between the door and the casino's front",
         f"fill {-92+DX} 64 {155+DZ} {-90+DX} 64 240 minecraft:cobblestone",
         sign(-95, 67, 237, 0, ["", "PHANTUM", "", ""], wall="south")]
(OUT / "clone.mcfunction").write_text("\n".join(clone) + "\n")

# ======================================================================
# FIX_LOT: the first Waterworks on the lot, the street pipes, the pipe's old legs
# ======================================================================
SURF = {184: 65, 186: 65, 188: 64, 190: 65, 192: 65, 194: 65, 196: 64, 198: 64, 200: 64, 202: 65, 204: 64, 206: 64}
fix = ["# opening/fix_lot: the lot east of spawn back to andesite; the funnel, pool, column and gallery there back to rock; the pipe's old legs filled, the cistern and the rise kept",
       "fill -10 65 208 6 72 216 minecraft:air", "fill -10 64 208 6 64 216 minecraft:andesite",
       "fill -6 -14 209 0 63 215 minecraft:stone", "fill -8 -14 211 -4 63 213 minecraft:stone",
       "kill @e[type=minecraft:item,x=-12,y=60,z=206,dx=20,dy=16,dz=12]"]
for z in range(186, 208):
    y = SURF.get(z, SURF.get(z - 1, 64))
    fix.append(f"setblock 0 {y} {z} minecraft:andesite"); fix.append(f"setblock 0 {y+1} {z} minecraft:air")
oa, ob = (-1, 212), (84, 174); on = int(math.hypot(ob[0]-oa[0], ob[1]-oa[1]))
for i in range(on + 1):
    t = i / on; x, z = round(oa[0] + (ob[0]-oa[0]) * t), round(oa[1] + (ob[1]-oa[1]) * t); y = -9 + round(-21 * t)
    if x > 66: break
    fix.append(f"fill {x-1} {y-1} {z-1} {x+1} {y+2} {z+1} minecraft:stone")
fix += ["# the pipe's old north leg and west leg, except the cistern, the rise and the drop",
        "fill 1 62 112 5 67 211 minecraft:stone", "fill -20 62 112 5 67 118 minecraft:stone",
        "fill -27 62 112 -21 67 118 minecraft:stone",
        "fill -25 65 113 -23 67 115 minecraft:glass", "fill -24 62 114 -24 67 114 minecraft:water",
        "fill -25 62 116 -24 67 117 minecraft:air", "fill -26 62 118 -23 62 118 minecraft:glass",
        "fill -27 59 112 -21 61 118 minecraft:glass", "fill -26 60 113 -22 61 117 minecraft:water", "setblock -24 60 114 minecraft:soul_sand",
        "fill -26 59 113 -22 59 117 minecraft:water",
        "fill -26 60 113 -22 61 117 minecraft:water"]
(OUT / "fix_lot.mcfunction").write_text("\n".join(fix) + "\n")

# ======================================================================
# WELLSPRING: the living Grove around the well house
# ======================================================================
WX, WZ = 644, 102
KEEP = [(540, 552, 279, 294), (550, 557, 276, 286), (531, 535, 275, 279), (557, 561, 275, 279), (555, 559, 282, 286), (529, 533, 288, 292), (538, 541, 282, 285), (546, 551, 290, 294)]
def wmask(x, z):
    return any(x0 <= x <= x1 and z0 <= z <= z1 for x0, x1, z0, z1 in KEEP)
wells.append("# --- Wellspring: the Grove, alive, around the well house ---")
grove(wells, WX, WZ, alive=True, mask=wmask)
wells.append("kill @e[type=minecraft:item,x=520,y=60,z=255,dx=70,dy=20,dz=60]")

n_prep, n_carve, n_build, n_well = chunked(prep, 4000, "prep"), chunked(carve, 5000, "carve"), chunked(build, 4000, "build"), chunked(wells, 4000, "wellspring")
print(f"grove cols {len(keel_cols)}, chamber cols {len(ch_cols)}, gallery steps {len(steps)}, tunnel steps {len(tsteps)}")
print(f"prep {len(prep)} in {n_prep}, carve {len(carve)} in {n_carve}, build {len(build)} in {n_build}, wellspring {len(wells)} in {n_well}")
