#!/usr/bin/env python3
"""Freetown: the main free-build cavern, generated into the cavern pack.

A cave roughly 270 x 210 blocks and up to ~85 tall under the hills east
of the Salt Works, mostly dark, with stalagmites, stalactites, great
columns, a few lit platforms hanging from the ceiling (enough to show
the scale), dry canals with copper pipes above them, a ruined house at
the arrival, and a tunnel in from the Salt Works.

The canals flood while the Keel pump show runs: the flood functions are
written into the story pack and called from story:pump_*. Water is only
ever placed into the canal trenches (protected by yawp, so nothing is
built there) and is removed when the show ends, at load, and every 10 s
while resting (water left in chunks that unloaded mid-show is caught
the next time they load).

Run once per world, in order (forceload the area first, see NOTES):
  /function cavern:freetown/prep_0 .. prep_N   lava and water to stone
  /function cavern:freetown/carve_0 .. carve_N
  /function cavern:freetown/decor_0 .. decor_N
Site survey 2026-10-06: surface never below y65 over the footprint;
nothing built below y48 inside it.
"""
import math, random, pathlib

random.seed(4417)
OUT = pathlib.Path(__file__).resolve().parents[2] / "server/datapacks"
CF = OUT / "cavern/data/cavern/function/freetown"
SF = OUT / "story/data/story/function/flood"
for d in (CF, SF):
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*.mcfunction"):
        f.unlink()

CX, CZ = 165, 110          # centre of the footprint
RX, RZ = 135, 105          # radii
BASE = -50                 # floor level at the centre, and the canal rim
CEIL_MAX = 38              # never closer than ~27 blocks to the surface

# --- value noise ----------------------------------------------------------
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
    return (a*(1-tx) + b*tx)*(1-tz) + (c*(1-tx) + d*tx)*tz          # 0..1
def fbm(x, z, s):
    return 0.6*noise(x, z, 48, s) + 0.3*noise(x, z, 19, s+7) + 0.1*noise(x, z, 7, s+13)

# --- canals (dry trenches), arrival, platforms --------------------------
MAIN = ("x", 110, 60, 290)        # along x at z=110, x 60..290
BRANCHES = [("z", 110, 28, 192), ("z", 225, 40, 180)]   # along z at x=110 / x=225
CANALS = [MAIN] + BRANCHES
HALF = 2                          # canal is 5 wide (centre +/- 2)
ARRIVAL = (72, 46)                # ruin centre; floor flattened around it
ARRIVAL_FLOOR = -45

def in_canal_corridor(x, z, pad):
    for axis, c, a0, a1 in CANALS:
        if axis == "x" and a0 <= x <= a1 and abs(z - c) <= HALF + pad: return True
        if axis == "z" and a0 <= z <= a1 and abs(x - c) <= HALF + pad: return True
    return False

def rnorm(x, z):
    edge = 1.0 + 0.14 * (fbm(x, z, 3) - 0.5) * 2
    return math.hypot((x - CX) / (RX * edge), (z - CZ) / (RZ * edge))

def floor_y(x, z):
    r = rnorm(x, z)
    if math.hypot(x - ARRIVAL[0], z - ARRIVAL[1]) <= 13: return ARRIVAL_FLOOR
    if in_canal_corridor(x, z, 3): return BASE
    return round(BASE + 4 * (fbm(x, z, 1) - 0.5) * 2 + 7 * r * r)

def ceil_y(x, z):
    r = min(rnorm(x, z), 1.0)
    dome = 10 + 78 * math.sqrt(max(0.0, 1 - r * r))
    return min(CEIL_MAX, round(floor_y(x, z) + dome * (0.8 + 0.4 * fbm(x, z, 2))))

cols = {}
for x in range(CX - RX - 25, CX + RX + 26):
    for z in range(CZ - RZ - 25, CZ + RZ + 26):
        if rnorm(x, z) < 1.0:
            f, c = floor_y(x, z), ceil_y(x, z)
            if c > f + 3: cols[(x, z)] = (f, c)
X0 = min(x for x, z in cols) - 3; X1 = max(x for x, z in cols) + 3
Z0 = min(z for x, z in cols) - 3; Z1 = max(z for x, z in cols) + 3
YLO, YHI = BASE - 8, CEIL_MAX + 3

def chunked(cmds, size, prefix, folder=CF):
    n = 0
    for i in range(0, len(cmds), size):
        (folder / f"{prefix}_{n}.mcfunction").write_text("\n".join(cmds[i:i+size]) + "\n")
        n += 1
    return n

# --- prep: no lava or loose water may pour into the new space ------------
prep = []
for x in range(X0, X1 + 1, 16):
    for z in range(Z0, Z1 + 1, 16):
        for y in range(YLO, YHI + 1, 32):
            box = f"{x} {y} {z} {min(x+15,X1)} {min(y+31,YHI)} {min(z+15,Z1)}"
            prep.append(f"fill {box} minecraft:stone replace minecraft:lava")
            prep.append(f"fill {box} minecraft:stone replace minecraft:water")
n_prep = chunked(prep, 4000, "prep")

# --- carve ------------------------------------------------------------------
carve = [f"fill {x} {f} {z} {x} {c} {z} minecraft:air" for (x, z), (f, c) in sorted(cols.items())]
n_carve = chunked(carve, 6000, "carve")

# --- decor ------------------------------------------------------------------
decor = []
def ok_spot(x, z, pad):
    if (x, z) not in cols: return False
    if in_canal_corridor(x, z, pad): return False
    if math.hypot(x - ARRIVAL[0], z - ARRIVAL[1]) < 18 + pad: return False
    return rnorm(x, z) < 0.93
def disc(cx, y, cz, r, block):
    ri = int(r)
    for dz in range(-ri, ri + 1):
        w = int(math.sqrt(max(0, r*r - dz*dz)))
        decor.append(f"fill {cx-w} {y} {cz+dz} {cx+w} {y} {cz+dz} {block}")
MAT = ["minecraft:dripstone_block"] * 5 + ["minecraft:tuff", "minecraft:calcite"]
taken = []
def far(x, z, d): return all(math.hypot(x-a, z-b) >= d for a, b in taken)

# great columns, floor to ceiling
for _ in range(400):
    if len([t for t in taken]) >= 26: break
    x, z = random.randint(X0, X1), random.randint(Z0, Z1)
    R = random.uniform(4, 9)
    if not ok_spot(x, z, int(R) + 2) or not far(x, z, 28): continue
    f, c = cols[(x, z)]
    if c - f < 30: continue
    taken.append((x, z))
    for y in range(f, c + 1):
        t = (y - f) / max(1, c - f)
        flare = 1 + 0.9 * (max(0, 0.15 - t) + max(0, t - 0.85)) / 0.15
        disc(x, y, z, R * flare * (0.92 + 0.16 * noise(x, y, 5, 21)), random.choice(MAT))
# stalagmites (floor) and stalactites (ceiling)
def cone(x, z, R, H, up):
    f, c = cols[(x, z)]
    for i in range(H):
        r = R * (1 - i / H)
        y = f + i if up else c - i
        if r >= 0.7: disc(x, y, z, r, random.choice(MAT))
        else:
            decor.append(f"setblock {x} {y} {z} minecraft:pointed_dripstone[vertical_direction={'up' if up else 'down'},thickness=tip]")
            break
mites = tites = 0
for _ in range(40000):
    x, z = random.randint(X0, X1), random.randint(Z0, Z1)
    up = random.random() < 0.42
    R = random.choice([1, 1, 1.5, 2, 2, 2.5, 3, 3.5, 4.5, 6])
    if not ok_spot(x, z, int(R) + 1) or not far(x, z, 5 + R): continue
    f, c = cols[(x, z)]
    H = int(min(R * random.uniform(3.5, 7), (c - f) * 0.45))
    if H < 3: continue
    taken.append((x, z))
    cone(x, z, R, H, up)
    if up: mites += 1
    else: tites += 1
    if mites + tites >= 1100: break
# the canals: lined trenches, water level BASE-1, rim BASE
canal_cells = []
for axis, c0, a0, a1 in CANALS:
    for a in range(a0, a1 + 1):
        for d in range(-HALF - 1, HALF + 2):
            x, z = (a, c0 + d) if axis == "x" else (c0 + d, a)
            if abs(d) == HALF + 1:
                decor.append(f"fill {x} {BASE-4} {z} {x} {BASE-1} {z} minecraft:deepslate_bricks")
            else:
                decor.append(f"fill {x} {BASE-3} {z} {x} {BASE-1} {z} minecraft:air")
                decor.append(f"setblock {x} {BASE-4} {z} minecraft:deepslate_bricks")
                canal_cells.append((x, z))
    for a in (a0 - 1, a1 + 1):                   # end caps
        for d in range(-HALF - 1, HALF + 2):
            x, z = (a, c0 + d) if axis == "x" else (c0 + d, a)
            decor.append(f"fill {x} {BASE-4} {z} {x} {BASE-1} {z} minecraft:deepslate_bricks")
    for a in range(a0 + 25, a1, 40):           # stone footbridges
        for d in range(-HALF - 1, HALF + 2):
            x, z = (a, c0 + d) if axis == "x" else (c0 + d, a)
            for w in (-1, 0, 1):
                bx, bz = (x + w, z) if axis == "x" else (x, z + w)
                decor.append(f"setblock {bx} {BASE-1} {bz} minecraft:polished_deepslate_slab[type=top]")
# ladders out of the canals: every 10 blocks, alternating sides, on the
# inner face of the wall (water never touches a ladder that is not air)
for axis, c0, a0, a1 in CANALS:
    for k, a in enumerate(range(a0 + 4, a1 - 2, 10)):
        side = 1 if k % 2 == 0 else -1
        if axis == "x":
            x, z = a, c0 + side * HALF
            facing = "north" if side == 1 else "south"
        else:
            x, z = c0 + side * HALF, a
            facing = "west" if side == 1 else "east"
        decor.append(f"fill {x} {BASE-3} {z} {x} {BASE-1} {z} minecraft:ladder[facing={facing}]")
# copper pipes from the ceiling down over the canals; outlets recorded
outlets = []
for axis, c0, a0, a1 in CANALS:
    for a in range(a0 + 8, a1 - 4, 34):
        x, z = (a, c0) if axis == "x" else (c0, a)
        if (x, z) not in cols: continue
        f, c = cols[(x, z)]
        bottom = max(BASE + 14, c - 24)
        if c - bottom < 4: continue
        decor.append(f"fill {x} {bottom} {z} {x+1} {c} {z+1} minecraft:copper_block")
        decor.append(f"fill {x} {bottom} {z} {x+1} {bottom} {z+1} minecraft:waxed_copper_grate")
        for y in range(bottom + 4, c, 6):
            decor.append(f"fill {x} {y} {z} {x+1} {y} {z+1} minecraft:waxed_cut_copper")
        outlets.append((x, bottom - 1, z))
# hanging platforms: the only real light, high up, to show the scale
plats = []
for _ in range(3000):
    if len(plats) >= 14: break
    x, z = random.randint(X0 + 20, X1 - 20), random.randint(Z0 + 20, Z1 - 20)
    if (x, z) not in cols or rnorm(x, z) > 0.8: continue
    f, c = cols[(x, z)]
    if c - f < 45 or any(math.hypot(x-a, z-b) < 42 for a, b in plats): continue
    ok = all((x+dx, z+dz) in cols and cols[(x+dx, z+dz)][1] - 7 > cols[(x+dx, z+dz)][0] + 30
             for dx in (-4, 4) for dz in (-4, 4))
    if not ok: continue
    plats.append((x, z))
    y = c - 7
    decor.append(f"fill {x-4} {y} {z-4} {x+4} {y} {z+4} minecraft:spruce_planks")
    decor.append(f"fill {x-4} {y} {z-4} {x+4} {y} {z-4} minecraft:waxed_cut_copper")
    decor.append(f"fill {x-4} {y} {z+4} {x+4} {y} {z+4} minecraft:waxed_cut_copper")
    for dx, dz in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
        cy = cols.get((x+dx, z+dz), (0, c))[1]
        decor.append(f"fill {x+dx} {y+1} {z+dz} {x+dx} {cy} {z+dz} minecraft:iron_chain")
        decor.append(f"setblock {x+dx} {y-1} {z+dz} minecraft:lantern[hanging=true]")
    decor.append(f"fill {x-1} {y+1} {z-1} {x+1} {y+1} {z+1} minecraft:ochre_froglight")
    decor.append(f"setblock {x} {y+2} {z} minecraft:pearlescent_froglight")
# the arrival: a ruined house on flattened floor
ax, az, ay = ARRIVAL[0], ARRIVAL[1], ARRIVAL_FLOOR
decor += [
  f"fill {ax-5} {ay} {az-4} {ax+5} {ay} {az+4} minecraft:cobblestone",
  f"fill {ax-4} {ay} {az-3} {ax+4} {ay} {az+3} minecraft:spruce_planks",
]
WALLS = ["minecraft:mossy_cobblestone", "minecraft:cobblestone", "minecraft:cracked_stone_bricks", "minecraft:mossy_stone_bricks"]
for x in range(ax - 5, ax + 6):
    for z in (az - 4, az + 4):
        h = max(0, int(4 * noise(x, z, 3, 31) + random.randint(-1, 1)))
        for y in range(1, h + 1): decor.append(f"setblock {x} {ay+y} {z} {random.choice(WALLS)}")
for z in range(az - 3, az + 4):
    for x in (ax - 5, ax + 5):
        h = max(0, int(4 * noise(x, z, 3, 37) + random.randint(-1, 1)))
        if x == ax - 5 and abs(z - az) <= 1: h = 0       # the doorway faces the tunnel
        for y in range(1, h + 1): decor.append(f"setblock {x} {ay+y} {z} {random.choice(WALLS)}")
decor += [
  f"fill {ax+3} {ay+1} {az-3} {ax+4} {ay+7} {az-2} minecraft:bricks",           # chimney, still standing
  f"setblock {ax+3} {ay+8} {az-3} minecraft:campfire[lit=false]",
  f"setblock {ax-3} {ay+1} {az-3} minecraft:spruce_log[axis=x]",                 # fallen roof beams, on the floor
  f"setblock {ax-2} {ay+1} {az-1} minecraft:spruce_log[axis=x]",
  f"setblock {ax} {ay+1} {az} minecraft:spruce_log[axis=z]",
  f"setblock {ax-1} {ay+1} {az+1} minecraft:spruce_stairs[facing=east,half=bottom]",
  f"setblock {ax+2} {ay+1} {az+2} minecraft:cobweb",
  f"setblock {ax-4} {ay+1} {az-3} minecraft:cobweb",
  f"setblock {ax+1} {ay+1} {az-2} minecraft:lantern[hanging=false]",
  f"setblock {ax-3} {ay+1} {az+2} minecraft:flower_pot",
  f'setblock {ax-8} {ay} {az-3} minecraft:oak_sign[rotation=4]{{front_text:{{messages:["","FREETOWN","",""]}}}}',
]
# the tunnel in from the Salt Works: z=45, descending gently to the arrival
T0, T1 = -44, ax - 13              # the Salt Works floor stands at y-34 by x-44 (measured)
S0 = -34
for x in range(T0, T1 + 1):
    t = (x - T0) / (T1 - T0)
    s = round(S0 + (ay - S0) * t)      # standing level
    decor.append(f"fill {x} {s} 44 {x} {s+3} 47 minecraft:air")
    decor.append(f"fill {x} {s-1} 44 {x} {s-1} 47 minecraft:cobbled_deepslate replace minecraft:air")
    if (x - T0) % 18 == 9:
        decor.append(f"setblock {x} {s+2} 43 minecraft:lantern[hanging=false] keep")
# the tunnel mouth in the Salt Works: a name and a little light, nothing more
decor += [
  'setblock -43 -34 44 minecraft:oak_sign[rotation=4]{front_text:{messages:["","FREETOWN","",""]}}',
  "setblock -43 -34 47 minecraft:lantern[hanging=false] keep",
  "setblock -40 -33 44 minecraft:lantern[hanging=false] keep",
]
n_decor = chunked(decor, 6000, "decor")

# --- the flood (story pack): canals fill front-first, pipes pour ---------
segs = []
for axis, c0, a0, a1 in CANALS:
    for a in range(a0, a1 + 1, 12):
        b = min(a + 11, a1)
        if axis == "x": segs.append(f"{a} {BASE-3} {c0-HALF} {b} {BASE-1} {c0+HALF}")
        else:           segs.append(f"{c0-HALF} {BASE-3} {a} {c0+HALF} {BASE-1} {b}")
(SF / "open.mcfunction").write_text("\n".join(f"setblock {x} {y} {z} minecraft:water" for x, y, z in outlets) + "\n")
for i, box in enumerate(segs):
    (SF / f"seg_{i}.mcfunction").write_text(f"fill {box} minecraft:water replace minecraft:air\n")
(SF / "drain.mcfunction").write_text(
    "\n".join(f"setblock {x} {y} {z} minecraft:air replace" for x, y, z in outlets) + "\n" +
    "\n".join(f"fill {box} minecraft:air replace minecraft:water" for box in segs) + "\n")
step = ["# called each pump step with #flood = steps since the pump started"]
for i in range(len(segs)):
    step.append(f"execute if score #flood story_state matches {20 + i*2} run function story:flood/seg_{i}")
(SF / "step.mcfunction").write_text("\n".join(step) + "\n")

print(f"Freetown: {len(cols)} columns, box x{X0}..{X1} z{Z0}..{Z1}; "
      f"prep {n_prep}, carve {n_carve}, decor {n_decor} functions; "
      f"{len(taken)} formations ({mites} up, {tites} down), {len(plats)} platforms, "
      f"{len(outlets)} pipes, {len(segs)} canal segments, ruin at {ARRIVAL}")
