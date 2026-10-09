"""Freetown is the hub (cavern:hub/*, 2026-10-08).

The way down from Keel is one drop, and the first thing underground is the
big cavern. Everything else hangs off it.

- KEEL WATERWORKS, a copper well house on the andesite lot east of spawn
  (x -5..5, z 208..216): a 3x3 drop shaft falls 110 blocks into a pool; a
  soul-sand bubble column beside it rises back to the lot. From the pool a
  lit gallery runs to Freetown's south-west shore.
- THE HALYARD PIPE, a glass pipe you swim: water two deep with air above,
  from the well house north under the hillside, then west, to a cistern
  under Halyard's west terrace. A bubble column rises into a copper kiosk
  on the terrace beside the plaza path; a drop shaft beside it falls back
  into the cistern. The pipe is the water infrastructure the story is
  about, with the player inside it.
- THREE MINING HALLS off Freetown's rim, outside every protected region,
  each entered by a short tunnel from the shore and signposted:
    the Copper Gallery (east)  -- copper and iron, some gold and redstone
    the Deep Seam (north)      -- coal, iron, lapis, redstone, gold
    the Glitter Drop (south)   -- diamond, emerald, lapis, an amethyst geode
  Carved like Freetown (noise-domed ellipses, pillars), ore in veins at the
  walls, floor and ceiling, a mother lode in each, lantern posts, pools,
  dripstone, a loaded chest minecart.

Run once per world, chunks loaded (see builds/sandbox/NOTES.md):
  /function cavern:hub/prep_0 .. prep_N     lava and water to stone
  /function cavern:hub/carve_0 .. carve_N
  /function cavern:hub/build_0 .. build_N
The traders that go with it are in adventure/npc_talk (lines.json).
"""
import math, random, pathlib
random.seed(7331)
OUT = pathlib.Path(__file__).resolve().parents[2] / "server/datapacks/cavern/data/cavern/function/hub"
OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob("*.mcfunction"):
    f.unlink()

# --- value noise (same as freetown) ----------------------------------------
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
    return 0.6*noise(x, z, 48, s) + 0.3*noise(x, z, 19, s+7) + 0.1*noise(x, z, 7, s+13)

prep, carve, build = [], [], []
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
# 1. KEEL WATERWORKS: the well house, the drop, the bubble column, the gallery
# ======================================================================
SX0, SX1, SZ0, SZ1 = -6, 6, 208, 216        # the lot (andesite, y64, open sky)
DROP = (-3, -1, 211, 213)                   # drop shaft x0 x1 z0 z1
UP = (-5, 212)                              # bubble column, a rock wall between it and the shaft
POOL_TOP, POOL_FLOOR = -47, -50             # pool water -49..-47: its surface sits below the gallery floor, so nothing leaks
build.append("# --- Keel Waterworks: the well house on the lot east of spawn ---")
build.append(f"fill {SX0} 65 {SZ0} {SX1} 72 {SZ1} minecraft:air")
build.append(f"fill {SX0} 64 {SZ0} {SX1} 64 {SZ1} minecraft:polished_deepslate")
build.append(f"fill {SX0+1} 64 {SZ0+1} {SX1-1} 64 {SZ1-1} minecraft:deepslate_tiles")
build.append(f"fill {DROP[0]} 64 {DROP[2]} {DROP[1]} 64 {DROP[3]} minecraft:air")
for (px, pz) in ((SX0, SZ0), (SX0, SZ1), (SX1, SZ0), (SX1, SZ1)):
    build.append(f"fill {px} 65 {pz} {px} 70 {pz} minecraft:waxed_oxidized_copper")
build.append(f"fill {SX0} 71 {SZ0} {SX1} 71 {SZ1} minecraft:waxed_cut_copper")
for (lx, lz) in ((SX0+1, SZ0+1), (SX1-1, SZ0+1), (SX0+1, SZ1-1), (SX1-1, SZ1-1)):
    build.append(f"setblock {lx} 70 {lz} minecraft:lantern[hanging=true]")
# the drop: a 3x3 shaft to a pool, lit every ten blocks, railed at the top
carve.append("# --- the drop shaft and its pool ---")
carve.append(f"fill {DROP[0]} {POOL_TOP+1} {DROP[2]} {DROP[1]} 64 {DROP[3]} minecraft:air")
build.append(f"fill {DROP[0]-1} {POOL_FLOOR} {DROP[2]-1} {DROP[1]+1} {POOL_FLOOR} {DROP[3]+1} minecraft:polished_deepslate")
build.append(f"fill {DROP[0]} {POOL_FLOOR+1} {DROP[2]} {DROP[1]} {POOL_TOP} {DROP[3]} minecraft:water")
for y in range(-40, 64, 10):
    build.append(f"setblock {DROP[0]-1} {y} 212 minecraft:sea_lantern")
    build.append(f"setblock {DROP[1]+1} {y} 212 minecraft:sea_lantern")
build.append(f"fill {DROP[0]-1} 65 {DROP[2]-1} {DROP[1]+1} 65 {DROP[2]-1} minecraft:iron_bars")
build.append(f"fill {DROP[0]-1} 65 {DROP[2]-1} {DROP[0]-1} 65 {DROP[3]+1} minecraft:iron_bars")
build.append(f"fill {DROP[1]+1} 65 {DROP[2]-1} {DROP[1]+1} 65 {DROP[3]+1} minecraft:iron_bars")
build.append(sign(DROP[1]+2, 65, DROP[3]+1, 12, ["FREETOWN", "↓ jump ↓", "deep water", "at the bottom"]))
# the bubble column: soul sand at the pool floor level, water to the lot, glass where it shows
build.append("# --- the bubble column back up ---")
build.append(f"setblock {UP[0]} {POOL_FLOOR+1} {UP[1]} minecraft:soul_sand")
build.append(f"fill {UP[0]} {POOL_FLOOR+2} {UP[1]} {UP[0]} 64 {UP[1]} minecraft:water")
for y in range(POOL_FLOOR+2, 64, 8):
    build.append(f"setblock {UP[0]} {y} {UP[1]-1} minecraft:sea_lantern")
build.append(f"fill {UP[0]-1} 65 {UP[1]-1} {UP[0]-1} 66 {UP[1]+1} minecraft:glass")
build.append(f"fill {UP[0]} 65 {UP[1]-1} {UP[0]} 66 {UP[1]-1} minecraft:glass")
build.append(f"fill {UP[0]} 65 {UP[1]+1} {UP[0]} 66 {UP[1]+1} minecraft:glass")
build.append(sign(UP[0], 65, UP[1]+2, 0, ["KEEL", "↑ up ↑", "step in,", "it lifts you"]))
# the pool's link to the column: the pool is x -3..-1, the column x -5; a water doorway through x -4 at pool level
build.append(f"fill {UP[0]+1} {POOL_FLOOR+2} {UP[1]} {UP[0]+1} {POOL_TOP} {UP[1]} minecraft:water")
# the gallery: pool -> Freetown's south-west shore, 3 wide, 3 high, rising 2
carve.append("# --- the gallery to Freetown ---")
A, B = (0, 213), (75, 183)
L = math.hypot(B[0]-A[0], B[1]-A[1]); n = int(L)
floors = []
for i in range(n + 1):
    t = i / n
    x, z = round(A[0] + (B[0]-A[0]) * t), round(A[1] + (B[1]-A[1]) * t)
    y = POOL_TOP + round(2 * t)                      # standing level
    carve.append(f"fill {x-1} {y} {z-1} {x+1} {y+2} {z+1} minecraft:air")
    floors.append((x, y, z, i))
for x, y, z, i in floors:
    blk = "minecraft:waxed_copper_grate" if i % 10 == 0 else "minecraft:polished_deepslate"
    build.append(f"fill {x-1} {y-1} {z-1} {x+1} {y-1} {z+1} {blk}")
for x, y, z, i in floors:
    if i % 8 == 4:
        build.append(f"setblock {x-1} {y+2} {z-1} minecraft:sea_lantern")
build.append(sign(1, POOL_TOP+1, 214, 8, ["FREETOWN", "this way →", "", ""]))
build.append(sign(B[0]+1, -44, B[1]+1, 4, ["KEEL", "← the pipe", "up to the", "well house"]))
prep_box(-6, POOL_FLOOR-2, 180, 80, -40, 218)
prep_box(-7, POOL_FLOOR-2, 209, 2, 60, 215)

# ======================================================================
# 2. THE HALYARD PIPE: swim north, then west, then rise
# ======================================================================
build.append("# --- the Halyard pipe: glass shell, water two deep, air above ---")
PY_FLOOR, PY_W0, PY_W1, PY_A1, PY_CEIL = 62, 63, 64, 66, 67
# north leg box: walls x 1 and 5, inner x 2..4; z 112..210 inner, south mouth at z 210
build.append(f"fill 1 {PY_FLOOR} 112 5 {PY_CEIL} 211 minecraft:glass")
# west leg box: walls z 112 and 118, inner z 113..117; inner x -26..4
build.append(f"fill -27 {PY_FLOOR} 112 5 {PY_CEIL} 118 minecraft:glass")
# interiors
build.append(f"fill 2 {PY_W0} 113 4 {PY_A1} 210 minecraft:air")
build.append(f"fill -26 {PY_W0} 113 4 {PY_A1} 117 minecraft:air")
# cistern under the Halyard end: four deep, so the drop lands soft
build.append(f"fill -27 59 112 -21 61 118 minecraft:glass")
build.append(f"fill -26 60 113 -22 61 117 minecraft:air")
# water
build.append(f"fill 2 {PY_W0} 113 4 {PY_W1} 210 minecraft:water")
build.append(f"fill -26 {PY_W0} 113 4 {PY_W1} 117 minecraft:water")
build.append(f"fill -26 60 113 -22 61 117 minecraft:water")
# the mouth at the well house: open the south wall above the water so you walk in and drop into it
build.append(f"fill 2 65 211 4 66 211 minecraft:air")
build.append(sign(3, 67, 212, 0, ["HALYARD", "swim the pipe", "two deep,", "air above"], wall="south"))
# lights in the floor every 8 blocks
for z in range(116, 209, 8):
    build.append(f"setblock 3 {PY_FLOOR} {z} minecraft:sea_lantern")
for x in range(-24, 1, 8):
    build.append(f"setblock {x} {PY_FLOOR} 115 minecraft:sea_lantern")
# the rise: soul sand at the cistern floor, water to the terrace, glass around it above the pipe
build.append("# --- the rise into Halyard, and the drop back ---")
build.append(f"setblock -24 60 114 minecraft:soul_sand")
build.append(f"fill -25 65 113 -23 91 115 minecraft:glass")
build.append(f"fill -24 61 114 -24 91 114 minecraft:water")
for y in range(70, 90, 8):
    build.append(f"setblock -25 {y} 113 minecraft:sea_lantern")
# drop shaft 2x2 at x -25..-24, z 116..117, from the kiosk floor to the cistern
build.append(f"fill -25 {PY_CEIL} 116 -24 91 117 minecraft:air")
build.append(f"fill -26 {PY_CEIL+1} 118 -23 91 118 minecraft:glass")
build.append(f"fill -26 {PY_CEIL+1} 116 -26 91 117 minecraft:glass")
build.append(f"fill -23 {PY_CEIL+1} 116 -23 91 117 minecraft:glass")
build.append(f"fill -26 {PY_CEIL+1} 115 -26 91 115 minecraft:glass")
# the kiosk on the terrace: floor y91 (stand 92), copper posts, slab roof, open to the path at x -20
build.append("# --- the terrace kiosk ---")
build.append(f"fill -27 92 111 -21 97 118 minecraft:air")
build.append(f"fill -27 85 111 -21 90 118 minecraft:terracotta replace minecraft:air")
build.append(f"fill -27 91 111 -21 91 118 minecraft:polished_deepslate")
build.append(f"fill -26 91 112 -22 91 117 minecraft:deepslate_tiles")
build.append(f"setblock -24 91 114 minecraft:water")
build.append(f"fill -25 91 116 -24 91 117 minecraft:air")
for (px, pz) in ((-27, 111), (-27, 118), (-21, 111), (-21, 118)):
    build.append(f"fill {px} 92 {pz} {px} 96 {pz} minecraft:waxed_oxidized_copper")
build.append(f"fill -27 97 111 -21 97 118 minecraft:waxed_cut_copper_slab[type=bottom]")
build.append(f"setblock -24 96 114 minecraft:lantern[hanging=true]")
build.append(f"fill -26 92 116 -26 92 117 minecraft:iron_bars")
build.append(f"fill -25 92 118 -24 92 118 minecraft:iron_bars")
build.append(f"setblock -23 92 117 minecraft:iron_bars")
build.append(sign(-23, 92, 116, 0, ["KEEL", "↓ jump ↓", "the cistern", "catches you"]))
build.append(sign(-24, 92, 112, 0, ["HALYARD", "↑ you are here", "the pipe lifts", "you out"]))
build.append(sign(-21, 92, 114, 12, ["WATERWORKS", "← pipe to Keel", "", ""]))

# ======================================================================
# 3. THE MINING HALLS
# ======================================================================
HALLS = {
    # name: (cx, cz, rx, rz, floor_base, ceil_max, entrance (x,z from shore -> hall edge, axis), ores weighted)
    "copper": dict(c=(340, 150), r=(38, 28), base=-47, cmax=-19, seed=11,
                   tunnel=(("x", 150, 283, 306), -43), title=["THE COPPER", "GALLERY", "copper, iron", "some gold"],
                   ores=[("copper", 9), ("iron", 6), ("gold", 2), ("redstone", 2), ("coal", 2)],
                   lode="copper"),
    "seam":   dict(c=(165, -45), r=(40, 30), base=-50, cmax=-25, seed=23,
                   tunnel=(("z", 160, 7, -17), -43), title=["THE DEEP", "SEAM", "coal, iron, lapis", "redstone, gold"],
                   ores=[("coal", 8), ("iron", 6), ("lapis", 3), ("redstone", 3), ("gold", 2), ("copper", 2)],
                   lode="iron"),
    "glitter": dict(c=(185, 255), r=(36, 26), base=-55, cmax=-31, seed=37,
                   tunnel=(("z", 180, 211, 231), -41), title=["THE GLITTER", "DROP", "diamond, emerald", "and a geode"],
                   ores=[("diamond", 4), ("emerald", 3), ("lapis", 3), ("gold", 2), ("redstone", 2), ("iron", 2)],
                   lode="diamond"),
}
ORE = {"copper": ("copper_ore", "deepslate_copper_ore"), "iron": ("iron_ore", "deepslate_iron_ore"),
       "gold": ("gold_ore", "deepslate_gold_ore"), "redstone": ("redstone_ore", "deepslate_redstone_ore"),
       "coal": ("coal_ore", "deepslate_coal_ore"), "lapis": ("lapis_ore", "deepslate_lapis_ore"),
       "diamond": ("diamond_ore", "deepslate_diamond_ore"), "emerald": ("emerald_ore", "deepslate_emerald_ore")}
def ore_fill(x0, y0, z0, x1, y1, z1, kind):
    st, ds = ORE[kind]
    return [f"fill {x0} {y0} {z0} {x1} {y1} {z1} minecraft:{ds} replace minecraft:deepslate",
            f"fill {x0} {y0} {z0} {x1} {y1} {z1} minecraft:{ds} replace minecraft:tuff",
            f"fill {x0} {y0} {z0} {x1} {y1} {z1} minecraft:{st} replace minecraft:stone"]
hall_decor = []
for name, H in HALLS.items():
    (cx, cz), (rx, rz), base, cmax, s = H["c"], H["r"], H["base"], H["cmax"], H["seed"]
    def rn(x, z):
        edge = 1.0 + 0.12 * (fbm(x, z, s) - 0.5) * 2
        return math.hypot((x - cx) / (rx * edge), (z - cz) / (rz * edge))
    def fl(x, z):
        r = rn(x, z)
        return round(base + 3 * (fbm(x, z, s + 1) - 0.5) * 2 + 6 * r * r)
    def ce(x, z):
        r = min(rn(x, z), 1.0)
        dome = 6 + 26 * math.sqrt(max(0.0, 1 - r * r))
        return min(cmax, round(fl(x, z) + dome * (0.8 + 0.4 * fbm(x, z, s + 2))))
    pillars = []
    for _ in range(3000):
        if len(pillars) >= 7: break
        px, pz = random.randint(cx - rx + 10, cx + rx - 10), random.randint(cz - rz + 8, cz + rz - 8)
        if rn(px, pz) < 0.75 and all(math.hypot(px - a, pz - b) > 14 for a, b in pillars):
            pillars.append((px, pz))
    cols = {}
    for x in range(cx - rx - 6, cx + rx + 7):
        for z in range(cz - rz - 6, cz + rz + 7):
            if rn(x, z) < 1.0 and all(math.hypot(x - a, z - b) > 2.5 for a, b in pillars):
                f, c = fl(x, z), ce(x, z)
                if c > f + 3: cols[(x, z)] = (f, c)
    xs = [x for x, z in cols]; zs = [z for x, z in cols]
    prep_box(min(xs) - 3, base - 10, min(zs) - 3, max(xs) + 3, cmax + 6, max(zs) + 3)
    carve.append(f"# --- {name}: {len(cols)} columns ---")
    carve += [f"fill {x} {f} {z} {x} {c} {z} minecraft:air" for (x, z), (f, c) in sorted(cols.items())]
    # entrance tunnel from the Freetown shore, 3 wide, 4 high, at the given standing y, sloping to the hall floor
    (axis, fixed, a0, a1), ty = H["tunnel"]
    steps = list(range(a0, a1 + (1 if a1 > a0 else -1), 1 if a1 > a0 else -1))
    for i, a in enumerate(steps):
        x, z = (a, fixed) if axis == "x" else (fixed, a)
        ex, ez = (a1, fixed) if axis == "x" else (fixed, a1)
        tgt = cols.get((ex, ez), (ty, ty))[0]
        y = round(ty + (tgt - ty) * i / max(1, len(steps) - 1))
        if axis == "x":
            carve.append(f"fill {x} {y} {z-1} {x} {y+3} {z+1} minecraft:air")
            build.append(f"fill {x} {y-1} {z-1} {x} {y-1} {z+1} minecraft:polished_deepslate")
        else:
            carve.append(f"fill {x-1} {y} {z} {x+1} {y+3} {z} minecraft:air")
            build.append(f"fill {x-1} {y-1} {z} {x+1} {y-1} {z} minecraft:polished_deepslate")
        if i % 6 == 3:
            build.append(f"setblock {x} {y+3} {z} minecraft:lantern[hanging=true] keep")
    # sign at the shore mouth
    mx, mz = (a0, fixed) if axis == "x" else (fixed, a0)
    rot = {"x": 12, "z": 0 if a1 < a0 else 8}[axis]
    build.append(sign(mx + (0 if axis == "x" else 2), ty, mz + (2 if axis == "x" else 0), rot, H["title"]))
    # ore veins: at the walls (r > .8), the floor and the ceiling
    kinds = [k for k, w in H["ores"] for _ in range(w)]
    placed = 0
    keys = list(cols.keys())
    while placed < 170:
        x, z = random.choice(keys); f, c = cols[(x, z)]
        r = rn(x, z); kind = random.choice(kinds)
        where = random.choice(("floor", "ceil", "wall", "wall"))
        if where == "wall" and r < 0.78: continue
        if where == "floor": y0, y1 = f - 3, f - 1
        elif where == "ceil": y0, y1 = c + 1, c + 3
        else: y0, y1 = random.randint(f + 1, max(f + 1, c - 3)), None; y1 = y0 + 2
        dx, dz = random.randint(1, 2), random.randint(1, 2)
        build += ore_fill(x - dx, y0, z - dz, x + dx, y1, z + dz, kind)
        placed += 1
    # the mother lode: a big exposed block of ore at a wall column
    for _ in range(200):
        x, z = random.choice(keys)
        if rn(x, z) > 0.85:
            f, c = cols[(x, z)]
            build += ore_fill(x - 3, f, z - 3, x + 3, f + 4, z + 3, H["lode"])
            build.append(f"setblock {x} {f+5} {z} minecraft:sea_lantern")
            break
    # decor: shroomlight in the ceiling, lantern posts, pools, dripstone, a chest minecart
    for _ in range(45):
        x, z = random.choice(keys); f, c = cols[(x, z)]
        build.append(f"fill {x} {c+1} {z} {x} {c+1} {z} minecraft:shroomlight replace minecraft:deepslate")
    posts = []
    for _ in range(300):
        if len(posts) >= 14: break
        x, z = random.choice(keys)
        if rn(x, z) < 0.9 and all(math.hypot(x - a, z - b) > 11 for a, b in posts):
            f, c = cols[(x, z)]; posts.append((x, z))
            build.append(f"fill {x} {f} {z} {x} {f+1} {z} minecraft:mossy_cobblestone_wall")
            build.append(f"setblock {x} {f+2} {z} minecraft:lantern[hanging=false]")
    for _ in range(3):
        x, z = random.choice(keys)
        if rn(x, z) < 0.6:
            f, c = cols[(x, z)]
            for dz in range(-3, 4):
                w = int(math.sqrt(max(0, 12 - dz * dz)))
                build.append(f"fill {x-w} {f-1} {z+dz} {x+w} {f-1} {z+dz} minecraft:water replace minecraft:polished_deepslate")
                build.append(f"fill {x-w} {f-1} {z+dz} {x+w} {f-1} {z+dz} minecraft:water replace minecraft:deepslate")
                build.append(f"fill {x-w} {f-1} {z+dz} {x+w} {f-1} {z+dz} minecraft:water replace minecraft:tuff")
    for _ in range(40):
        x, z = random.choice(keys); f, c = cols[(x, z)]
        if random.random() < 0.5:
            build.append(f"setblock {x} {c} {z} minecraft:pointed_dripstone[vertical_direction=down] keep")
        else:
            build.append(f"setblock {x} {f} {z} minecraft:pointed_dripstone[vertical_direction=up] keep")
    x, z = random.choice([k for k in keys if rn(*k) < 0.5]); f, c = cols[(x, z)]
    build.append(f"fill {x-3} {f-1} {z} {x+3} {f-1} {z} minecraft:rail")
    build.append(f'summon minecraft:chest_minecart {x+0.5} {f} {z+0.5} {{Tags:["hub_cart"],Items:[{{Slot:0b,id:"minecraft:torch",count:32}},{{Slot:1b,id:"minecraft:iron_pickaxe",count:1}},{{Slot:2b,id:"minecraft:bread",count:8}},{{Slot:3b,id:"minecraft:coal",count:16}}]}}')
    print(f"{name}: {len(cols)} columns, pillars {len(pillars)}, floor {min(f for f,c in cols.values())}..{max(f for f,c in cols.values())}, ceil to {max(c for f,c in cols.values())}")

# amethyst geode in the Glitter Drop: a hollow sphere at a wall, radius 7
H = HALLS["glitter"]; (cx, cz) = H["c"]
gx, gy, gz = cx + 26, -44, cz - 6
for dy in range(-7, 8):
    for dz in range(-7, 8):
        for (rad, blk) in ((7.0, "calcite"), (5.6, "amethyst_block"), (4.2, "air")):
            rr = rad * rad - dy * dy - dz * dz
            if rr <= 0: continue
            w = int(math.sqrt(rr))
            build.append(f"fill {gx-w} {gy+dy} {gz+dz} {gx+w} {gy+dy} {gz+dz} minecraft:{blk}")
for _ in range(14):
    ax, ay, az = gx + random.randint(-4, 4), gy + random.randint(-4, 4), gz + random.randint(-4, 4)
    build.append(f"fill {ax} {ay} {az} {ax} {ay} {az} minecraft:budding_amethyst replace minecraft:amethyst_block")
for (ax, ay, az, face) in ((gx, gy-4, gz, "up"), (gx+1, gy-4, gz+1, "up"), (gx-1, gy-4, gz-1, "up"), (gx, gy+4, gz, "down"), (gx+2, gy, gz-3, "south")):
    build.append(f"setblock {ax} {ay} {az} minecraft:amethyst_cluster[facing={face}]")
build.append(f"fill {gx-8} {gy-3} {gz} {gx-4} {gy-1} {gz} minecraft:air")   # a way in from the hall side

n_prep, n_carve, n_build = chunked(prep, 4000, "prep"), chunked(carve, 5000, "carve"), chunked(build, 4000, "build")
print(f"prep {len(prep)} cmds in {n_prep}, carve {len(carve)} in {n_carve}, build {len(build)} in {n_build}")
