#!/usr/bin/env python3
"""Generates the starter-cavern datapack (server/datapacks/cavern).

Two ellipsoid chambers under the mines, entered by a staircase from a
mine-room floor at (-104..-101, y27, -92..-89) — a spot verified air-
above/solid-below on the live world. Everything stays at x >= -106:
basin_qol's void-rescue box ends at x -107, and anything west of that
gets teleported out from y -30..5.

Run once per world: /function cavern:carve then /function cavern:build
(forceload the area first — see NOTES). The world keeps the result;
the pack can be removed afterwards.
"""
import math, random, pathlib

random.seed(227290)  # the world's own seed, for reproducible decor

OUT = pathlib.Path(__file__).resolve().parents[2] / "server/datapacks/cavern"
FN = OUT / "data/cavern/function"
FN.mkdir(parents=True, exist_ok=True)
(OUT / "pack.mcmeta").write_text(
    '{\n  "pack": {\n    "pack_format": 48,\n'
    '    "description": "The starter cavern: generated once by '
    'cavern:carve + cavern:build (adventure/cavern/generate.py)"\n  }\n}\n')

HALL = ((-55, -24, -80), (40, 17, 35))   # center, radii
GARDEN = ((-45, -22, -15), (28, 15, 32))

def inside(c, r, x, y, z):
    (cx, cy, cz), (rx, ry, rz) = c, r
    return ((x-cx)/rx)**2 + ((y-cy)/ry)**2 + ((z-cz)/rz)**2 <= 1.0

def ceil_floor(c, r, x, z):
    (cx, cy, cz), (rx, ry, rz) = c, r
    t = 1 - ((x-cx)/rx)**2 - ((z-cz)/rz)**2
    if t <= 0: return None
    h = ry * math.sqrt(t)
    return (int(cy + h), int(cy - h))  # ceiling y, floor y

carve, build = [], []

# --- chambers: per (y,z) row spans of air -----------------------------
for (c, r) in (HALL, GARDEN):
    (cx, cy, cz), (rx, ry, rz) = c, r
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / ry
        s = 1 - dy*dy
        if s <= 0: continue
        for z in range(cz - rz, cz + rz + 1):
            dz = (z - cz) / rz
            t = s - dz*dz
            if t <= 0: continue
            hw = int(rx * math.sqrt(t))
            if hw < 1: continue
            carve.append(f"fill {cx-hw} {y} {z} {cx+hw} {y} {z} minecraft:air")

# --- connecting arch between the chambers (tube along z) --------------
for z in range(-56, -34):
    for y in range(-30, -17):
        dy = (y + 24) / 6.5
        t = 1 - dy*dy
        if t <= 0: continue
        hw = int(7 * math.sqrt(t))
        carve.append(f"fill {-48-hw} {y} {z} {-48+hw} {y} {z} minecraft:air")

# --- entrance: hole in the mine-room floor + staircase east ----------
# steps: y = 27 - (x + 104), from x -104 (y27) to x -41 (y -36)
for x in range(-104, -40):
    y = 27 - (x + 104)
    if y < -36: break
    # air slot above the step (tunnel portion gets a 4-high bore)
    carve.append(f"fill {x} {y+1} -92 {x} {y+4} -89 minecraft:air")
    build.append(f"fill {x} {y} -92 {x} {y} -89 minecraft:polished_deepslate_stairs[facing=west]")
    build.append(f"fill {x} {y-1} -92 {x} {max(y-3,-39)} -89 minecraft:polished_deepslate")
    if x < -70 and (x + 104) % 6 == 3:  # tunnel wall lights
        build.append(f"setblock {x} {y+2} -93 minecraft:sea_lantern")
        build.append(f"setblock {x} {y+2} -88 minecraft:sea_lantern")
# rim + corner glow at the hole mouth
build.append("fill -105 27 -93 -100 27 -88 minecraft:polished_deepslate replace minecraft:stone")
for (gx, gz) in ((-105,-93),(-105,-88),(-100,-93),(-100,-88)):
    build.append(f"setblock {gx} 28 {gz} minecraft:glowstone")

# --- lake in the hall floor (clear of the stair line) -----------------
LC, LRX, LRZ = (-70, -70), 14, 12
for z in range(LC[1]-LRZ, LC[1]+LRZ+1):
    dz = (z - LC[1]) / LRZ
    t = 1 - dz*dz
    if t <= 0: continue
    hw = int(LRX * math.sqrt(t))
    build.append(f"fill {LC[0]-hw} -44 {z} {LC[0]+hw} -41 {z} minecraft:air")
    build.append(f"fill {LC[0]-hw} -45 {z} {LC[0]+hw} -45 {z} minecraft:deepslate")
    build.append(f"fill {LC[0]-hw} -43 {z} {LC[0]+hw} -41 {z} minecraft:water")
for _ in range(16):  # glowing lake bed
    lx = LC[0] + random.randint(-LRX+2, LRX-2)
    lz = LC[1] + random.randint(-LRZ+2, LRZ-2)
    build.append(f"setblock {lx} -44 {lz} minecraft:sea_lantern")

# --- the Heart: island + grand crystal in the lake --------------------
build.append("fill -73 -44 -73 -67 -40 -67 minecraft:calcite")
for y in range(-40, -13):
    # industrial shaft (reskinned 2026-10-05): deepslate with copper bands;
    # the amethyst crown above stays as built.
    blk = "exposed_copper" if y % 5 == 0 else "polished_deepslate"
    build.append(f"fill -71 {y} -71 -69 {y} -69 minecraft:{blk}")
build.append("fill -71 -13 -71 -69 -13 -69 minecraft:budding_amethyst")
for (ax, az) in ((-71,-70),(-69,-70),(-70,-71),(-70,-69)):
    build.append(f"setblock {ax} -12 {az} minecraft:amethyst_cluster")

# --- crystal spires in the garden -------------------------------------
spires = [(-60,-30,11),(-30,-28,9),(-55,2,13),(-33,-2,8),(-45,-14,16),(-64,-8,7)]
for (sx, sz, h) in spires:
    cf = ceil_floor(*GARDEN, sx, sz)
    if not cf: continue
    fy = cf[1]
    # industrial spires (reskinned 2026-10-05): deepslate with copper
    # bands, amethyst caps kept -- matching the Heart shaft.
    for yy in range(fy, fy+h+1):
        blk = "exposed_copper" if yy % 5 == 0 else "polished_deepslate"
        build.append(f"fill {sx-1} {yy} {sz-1} {sx+1} {yy} {sz+1} minecraft:{blk}")
    build.append(f"setblock {sx} {fy+h+1} {sz} minecraft:budding_amethyst")
    build.append(f"setblock {sx} {fy+h+2} {sz} minecraft:amethyst_cluster")
    build.append(f"setblock {sx} {fy+h//2} {sz} minecraft:ochre_froglight")
    build.append(f"setblock {sx-1} {fy+h-2} {sz} minecraft:verdant_froglight")
    # moss ring at the base
    build.append(f"fill {sx-3} {fy-1} {sz-3} {sx+3} {fy-1} {sz+3} minecraft:moss_block replace minecraft:deepslate")

# --- dripstone forest, hall south-east quadrant -----------------------
for _ in range(26):
    dx = random.randint(-45, -24)
    dz = random.randint(-74, -52)
    cf = ceil_floor(*HALL, dx, dz)
    if not cf: continue
    cy_, fy = cf
    h = random.randint(1, 4)
    build.append(f"fill {dx} {fy} {dz} {dx} {fy+h-1} {dz} minecraft:dripstone_block")
    build.append(f"setblock {dx} {fy+h} {dz} minecraft:pointed_dripstone[vertical_direction=up]")
    if random.random() < 0.7:
        build.append(f"setblock {dx} {cy_-1} {dz} minecraft:pointed_dripstone[vertical_direction=down]")

# --- ceiling light: shroomlight clusters + lichen ---------------------
for (c, r, n) in ((HALL, None, 22), (GARDEN, None, 16)):
    (cx, cy, cz), (rx, ry, rz) = c
    for _ in range(n):
        px = cx + random.randint(-rx+6, rx-6)
        pz = cz + random.randint(-rz+6, rz-6)
        cf = ceil_floor(*c, px, pz)
        if not cf: continue
        cy_ = cf[0]
        if random.random() < 0.55:
            build.append(f"fill {px} {cy_} {pz} {px+1} {cy_} {pz+1} minecraft:shroomlight")
        else:
            build.append(f"setblock {px} {cy_-1} {pz} minecraft:glow_lichen[up=true]")

# --- moss gardens on the hall floor -----------------------------------
for (mx, mz, mr) in ((-40,-95,5),(-75,-52,4),(-88,-78,4),(-52,-62,6)):
    for z in range(mz-mr, mz+mr+1):
        hw = int(math.sqrt(max(mr*mr - (z-mz)**2, 0)))
        if hw < 1: continue
        cf = ceil_floor(*HALL, mx, z)
        if not cf: continue
        fy = cf[1]
        build.append(f"fill {mx-hw} {fy-1} {z} {mx+hw} {fy-1} {z} minecraft:moss_block")
for (az_, ax_) in ((-94,-42),(-60,-50),(-78,-87)):
    cf = ceil_floor(*HALL, ax_, az_)
    if cf:
        build.append(f"setblock {ax_} {cf[1]} {az_} minecraft:flowering_azalea")

(FN/"carve.mcfunction").write_text("\n".join(carve) + "\n")
(FN/"build.mcfunction").write_text("\n".join(build) + "\n")
print(f"carve: {len(carve)} commands, build: {len(build)} commands")

# ======================================================================
# v2 — the industrial layer (2026-10-05): brine terraces, water spine,
# worker spaces, side tunnels, ore veins. Hard-sci-fi rule: everything
# fantastical gets a maintenance explanation. Emitted as carve2/build2
# so a world that already ran v1 only runs the additions.
# ======================================================================
carve2, build2 = [], []

BRINE = ((-70, -28, 45), (30, 13, 28))   # the Salt Works chamber

# --- carve the Salt Works ---------------------------------------------
(cx, cy, cz), (rx, ry, rz) = BRINE
for y in range(cy - ry, cy + ry + 1):
    dy = (y - cy) / ry
    s = 1 - dy*dy
    if s <= 0: continue
    for z in range(cz - rz, cz + rz + 1):
        dz = (z - cz) / rz
        t = s - dz*dz
        if t <= 0: continue
        hw = int(rx * math.sqrt(t))
        if hw < 1: continue
        carve2.append(f"fill {cx-hw} {y} {z} {cx+hw} {y} {z} minecraft:air")

# garden -> salt works tunnel
for z in range(8, 26):
    for y in range(-30, -19):
        dy = (y + 25) / 5.5
        t = 1 - dy*dy
        if t <= 0: continue
        hw = int(5 * math.sqrt(t))
        carve2.append(f"fill {-62-hw} {y} {z} {-62+hw} {y} {z} minecraft:air")

def brine_floor(x, z):
    cf = ceil_floor(*BRINE, x, z)
    return cf[1] if cf else None

# --- brine terraces: three milky evaporation pools, stepped ----------
# floor: light blue + white concrete + calcite under 1 block of water =
# the milky glacial look; rims smooth quartz = salt crust; snow = salt.
terraces = [((-78, 40), 9, -33), ((-66, 52), 8, -30), ((-57, 38), 6, -27)]
for (tc, tr, ty) in terraces:
    tx, tz = tc
    for z in range(tz-tr, tz+tr+1):
        hw = int(math.sqrt(max(tr*tr - (z-tz)**2, 0)))
        if hw < 1: continue
        build2.append(f"fill {tx-hw} {ty-2} {z} {tx+hw} {ty+2} {z} minecraft:air")
        build2.append(f"fill {tx-hw} {ty-2} {z} {tx+hw} {ty-2} {z} minecraft:light_blue_concrete")
        build2.append(f"fill {tx-hw} {ty-1} {z} {tx+hw} {ty-1} {z} minecraft:water")
    # pool shell + salt-crust rim one block out
    r2 = tr + 1
    for z in range(tz-r2, tz+r2+1):
        hw = int(math.sqrt(max(r2*r2 - (z-tz)**2, 0)))
        if hw < 1: continue
        build2.append(f"fill {tx-hw} {ty-3} {z} {tx+hw} {ty-3} {z} minecraft:calcite")
        build2.append(f"fill {tx-hw} {ty-1} {z} {tx+hw} {ty-1} {z} minecraft:smooth_quartz replace minecraft:air")
    build2.append(f"fill {tx-2} {ty-2} {tz-2} {tx+2} {ty-2} {tz+2} minecraft:white_concrete")
    build2.append(f"fill {tx-1} {ty-2} {tz-1} {tx+1} {ty-2} {tz+1} minecraft:calcite")
    # salt crystals and crust on the rim
    for _ in range(5):
        a = random.uniform(0, 6.28)
        sx = tx + int((tr+1) * math.cos(a)); sz = tz + int((tr+1) * math.sin(a))
        build2.append(f"setblock {sx} {ty} {sz} minecraft:snow[layers={random.randint(1,3)}] keep")
    # steam: fumarole pits with campfires sunk at the rim
    for a in (0.8, 2.9, 4.6):
        sx = tx + int((tr+2) * math.cos(a)); sz = tz + int((tr+2) * math.sin(a))
        build2.append(f"fill {sx} {ty-3} {sz} {sx} {ty-1} {sz} minecraft:air")
        fire = "soul_campfire" if random.random() < 0.3 else "campfire"
        build2.append(f"setblock {sx} {ty-3} {sz} minecraft:{fire}")
# roiling pool: bubble column bed in the deepest terrace
build2.append("fill -80 -36 38 -77 -36 41 minecraft:soul_sand")
build2.append("fill -80 -35 38 -77 -34 41 minecraft:water")
# soft invisible light over the pools
for (tc, tr, ty) in terraces:
    build2.append(f"setblock {tc[0]} {ty+4} {tc[1]} minecraft:light[level=12]")

# --- the water spine: copper pipe run along the hall's west wall ------
for z in range(-100, -50):
    build2.append(f"fill -93 -28 {z} -92 -27 {z} minecraft:copper_block")
    if z % 8 == 0:
        build2.append(f"setblock -92 -26 {z} minecraft:lightning_rod")
        build2.append(f"fill -92 -26 {z+4} -92 -24 {z+4} minecraft:iron_chain")
# the riser: pipe turns and disappears up a bored shaft toward Keel
carve2.append("fill -94 -26 -57 -89 20 -52 minecraft:air")
build2.append("fill -93 -27 -56 -92 20 -55 minecraft:copper_block")
build2.append("fill -94 -8 -57 -89 -8 -52 minecraft:iron_bars")  # viewing grate
build2.append("setblock -91 -7 -54 minecraft:light[level=10]")
# one thin line visibly feeds Keel; the big conduits go up and away
build2.append("fill -92 -27 -50 -92 -27 -46 minecraft:cut_copper")
build2.append("setblock -92 -26 -46 minecraft:lever[face=floor]")

# --- pump station, carved into the west wall --------------------------
carve2.append("fill -102 -32 -78 -93 -25 -67 minecraft:air")
build2.append("fill -102 -33 -78 -93 -33 -67 minecraft:polished_deepslate")
build2.append("fill -102 -32 -78 -102 -25 -67 minecraft:oxidized_copper")
# machinery: pistons as pump heads, observers as sensors, a glass tank
for pz in (-76, -73, -70):
    build2.append(f"setblock -101 -32 {pz} minecraft:piston[facing=up]")
    build2.append(f"setblock -101 -31 {pz} minecraft:observer[facing=up]")
build2.append("fill -96 -32 -77 -94 -27 -75 minecraft:glass")
build2.append("fill -95 -32 -76 -95 -32 -76 minecraft:soul_sand")
build2.append("fill -95 -31 -76 -95 -28 -76 minecraft:water")
# the status board: a lamp wall that says everything is fine
build2.append("fill -100 -29 -68 -95 -28 -68 minecraft:weathered_copper")
for lx in range(-99, -95):
    build2.append(f"setblock {lx} -29 -68 minecraft:redstone_lamp")
    build2.append(f"setblock {lx} -29 -67 minecraft:redstone_block")
build2.append("setblock -97 -27 -68 minecraft:amethyst_cluster")
build2.append("setblock -98 -32 -70 minecraft:grindstone[face=floor]")
build2.append("setblock -96 -32 -70 minecraft:anvil")
build2.append("setblock -99 -25 -72 minecraft:light[level=9]")

# --- worker niche off the stair tunnel --------------------------------
carve2.append("fill -84 8 -100 -77 12 -94 minecraft:air")
carve2.append("fill -82 8 -93 -81 11 -93 minecraft:air")   # doorway
build2.append("fill -84 7 -100 -77 7 -94 minecraft:polished_deepslate")
build2.append("setblock -83 8 -99 minecraft:red_bed[part=foot,facing=north]")
build2.append("setblock -83 8 -100 minecraft:red_bed[part=head,facing=north]")
build2.append("setblock -78 8 -99 minecraft:cyan_bed[part=foot,facing=north]")
build2.append("setblock -78 8 -100 minecraft:cyan_bed[part=head,facing=north]")
build2.append("setblock -80 8 -100 minecraft:barrel")
build2.append("setblock -79 8 -95 minecraft:crafting_table")
build2.append("setblock -80 8 -95 minecraft:smoker[facing=south]")
build2.append("setblock -84 11 -97 minecraft:lantern[hanging=false]")
build2.append("setblock -77 12 -94 minecraft:cobweb")
build2.append("setblock -84 12 -100 minecraft:cobweb")

# --- abandoned gallery: dead concession off the stair -----------------
for z in range(-130, -93):
    carve2.append(f"fill -77 -1 {z} -73 3 {z} minecraft:air")
build2.append("fill -77 -2 -130 -73 -2 -94 minecraft:gravel")
for z in range(-128, -96, 2):
    build2.append(f"setblock -75 -1 {z} minecraft:rail")
for z in range(-126, -98, 7):
    build2.append(f"fill -77 -1 {z} -77 2 {z} minecraft:dark_oak_fence")
    build2.append(f"fill -73 -1 {z} -73 2 {z} minecraft:dark_oak_fence")
    build2.append(f"fill -77 3 {z} -73 3 {z} minecraft:dark_oak_planks")
build2.append("setblock -74 -1 -104 minecraft:cobweb")
build2.append("setblock -76 2 -117 minecraft:cobweb")
build2.append("setblock -75 -1 -122 minecraft:cauldron")
build2.append("setblock -76 -1 -126 minecraft:anvil[facing=east]")
# the collapse that ends it
build2.append("fill -77 -1 -130 -73 3 -128 minecraft:cobbled_deepslate")
build2.append("fill -76 -1 -127 -74 0 -127 minecraft:gravel")
build2.append("summon minecraft:chest_minecart -75.5 0.1 -112.5")
build2.append("setblock -75 4 -110 minecraft:light[level=7]")

# --- drowned maintenance level, below the hall's NE floor -------------
carve2.append("fill -38 -50 -104 -30 -38 -98 minecraft:air")   # stairwell pit
carve2.append("fill -60 -50 -104 -30 -46 -98 minecraft:air")   # corridor
build2.append("fill -60 -51 -104 -30 -51 -98 minecraft:polished_deepslate")
build2.append("fill -60 -50 -104 -45 -47 -98 minecraft:water")
build2.append("fill -47 -50 -101 -45 -48 -101 minecraft:air")  # air pocket
build2.append("fill -60 -45 -104 -60 -45 -98 minecraft:iron_bars")
build2.append("setblock -59 -49 -101 minecraft:iron_door[half=lower,facing=east]")
build2.append("setblock -59 -48 -101 minecraft:iron_door[half=upper,facing=east]")
build2.append("setblock -58 -49 -100 minecraft:lever[face=wall,facing=east]")
build2.append("setblock -50 -50 -100 minecraft:soul_sand")
build2.append("setblock -35 -44 -100 minecraft:glow_lichen[up=true]")
build2.append("setblock -44 -46 -101 minecraft:light[level=8]")

# --- side tunnel to an ore grotto, east off the garden ----------------
path, px, py, pz = [], -18, -24, -5
for i in range(46):
    px += 1
    py += random.choice((0, 0, 0, -1))
    pz += random.choice((-1, 0, 0, 1))
    path.append((px, py, pz))
    carve2.append(f"fill {px-1} {py} {pz-1} {px+1} {py+3} {pz+1} minecraft:air")
    if i % 9 == 4:
        build2.append(f"setblock {px} {py+4} {pz} minecraft:light[level=8]")
gx, gy, gz = path[-1]
for y in range(gy-4, gy+5):
    dy = (y - gy) / 4.5
    s = 1 - dy*dy
    if s <= 0: continue
    for z in range(gz-5, gz+6):
        t = s - ((z-gz)/5.5)**2
        if t <= 0: continue
        hw = int(6 * math.sqrt(t))
        if hw < 1: continue
        carve2.append(f"fill {gx-hw} {y} {z} {gx+hw} {y} {z} minecraft:air")
build2.append(f"setblock {gx} {gy+3} {gz} minecraft:light[level=11]")
build2.append(f"setblock {gx} {gy-3} {gz} minecraft:budding_amethyst")

# --- ore veins: the reason to bring a pickaxe -------------------------
ORES = ["coal_ore"]*6 + ["iron_ore"]*6 + ["copper_ore"]*5 + \
       ["redstone_ore"]*4 + ["gold_ore"]*3 + ["emerald_ore"]*2
def vein(c, r, n):
    (cx, cy, cz), (rx, ry, rz) = c, r
    out = []
    for _ in range(n):
        a = random.uniform(0, 6.28); b = random.uniform(-0.9, 0.3)
        vx = cx + int((rx+1) * math.cos(a) * math.cos(b))
        vy = cy + int((ry+1) * math.sin(b))
        vz = cz + int((rz+1) * math.sin(a) * math.cos(b))
        ore = random.choice(ORES)
        name = ("deepslate_" + ore) if vy < -8 else ore
        out.append(f"fill {vx-1} {vy} {vz-1} {vx+1} {vy+1} {vz+1} "
                   f"minecraft:{name} replace minecraft:deepslate")
        out.append(f"fill {vx-1} {vy} {vz-1} {vx+1} {vy+1} {vz+1} "
                   f"minecraft:{ore} replace minecraft:stone")
    return out
build2 += vein(*HALL, 26) + vein(*GARDEN, 18) + vein(*BRINE, 16)
for (vx, vy, vz) in [p for i, p in enumerate(path) if i % 7 == 3]:
    ore = random.choice(ORES)
    build2.append(f"fill {vx-1} {vy-1} {vz-1} {vx+1} {vy} {vz+1} "
                  f"minecraft:deepslate_{ore} replace minecraft:deepslate")
# the grotto walls are rich
for _ in range(14):
    ox = gx + random.randint(-6, 6); oy = gy + random.randint(-4, 3)
    oz = gz + random.randint(-5, 5)
    ore = random.choice(ORES + ["emerald_ore", "gold_ore"])
    build2.append(f"fill {ox-1} {oy} {oz-1} {ox+1} {oy} {oz+1} "
                  f"minecraft:deepslate_{ore} replace minecraft:deepslate")

# --- more moss, spore blossoms, natural light everywhere --------------
for (c, n) in ((HALL, 20), (GARDEN, 14), (BRINE, 12)):
    (ccx, ccy, ccz), (crx, cry, crz) = c
    for _ in range(n):
        mx = ccx + random.randint(-crx+5, crx-5)
        mz = ccz + random.randint(-crz+5, crz-5)
        cf = ceil_floor(*c, mx, mz)
        if not cf: continue
        cy_, fy = cf
        roll = random.random()
        if roll < 0.4:
            build2.append(f"fill {mx-2} {fy-1} {mz-2} {mx+2} {fy-1} {mz+2} "
                          "minecraft:moss_block replace minecraft:deepslate")
            build2.append(f"setblock {mx} {fy} {mz} minecraft:moss_carpet keep")
        elif roll < 0.65:
            build2.append(f"setblock {mx} {cy_-1} {mz} minecraft:spore_blossom keep")
        elif roll < 0.85:
            build2.append(f"setblock {mx} {fy+5} {mz} minecraft:light[level=9] keep")
        else:
            build2.append(f"setblock {mx} {fy} {mz} minecraft:amethyst_cluster keep")
# tuff veining for geology
for _ in range(10):
    tx = random.randint(-95, -20); tz = random.randint(-110, 60)
    ty = random.randint(-42, -12)
    build2.append(f"fill {tx-4} {ty} {tz} {tx+4} {ty+1} {tz+1} "
                  "minecraft:tuff replace minecraft:deepslate")

(FN/"carve2.mcfunction").write_text("\n".join(carve2) + "\n")
(FN/"build2.mcfunction").write_text("\n".join(build2) + "\n")
print(f"carve2: {len(carve2)} commands, build2: {len(build2)} commands")

# ======================================================================
# v3 — the ore line (rebuilt 2026-10-05): the WEST-dipping cart branch
# at (-91, 62, 160..161) — the one that visibly dives under the street
# and dead-ends — becomes real. It curves north and descends along
# x -91 (clear of the rescue box, the cavity, the stair supports), goes
# flat at y -1, doglegs east along z95 and merges into the deep run at
# (-81, -1, 90), reusing the long powered flat and the gallery curve.
# One-way down; the mines lift is the return.
# ======================================================================
build3 = []

def rail_y2(z):          # descent along x -91: y61 at z159, 1 per block
    return 62 - (160 - z)

# --- descent, z159 down to z97 (y -1) ---------------------------------
for z in range(159, 96, -1):
    ry = max(rail_y2(z), -1)
    top = min(ry + (4 if z <= 157 else 2), 63)   # tall bore, ducked at the lip
    build3.append(f"fill -92 {ry} {z} -90 {top} {z} minecraft:air")
    build3.append(f"fill -92 {ry-1} {z} -90 {ry-1} {z} minecraft:cobbled_deepslate")
    build3.append(f"setblock -91 {ry} {z} minecraft:rail")
    if z % 8 == 3:
        build3.append(f"setblock -93 {ry+1} {z} minecraft:sea_lantern")
# portal: log posts floor-to-lintel, plank lintel, cobble cap above --
# a doorway, not a floating table (learned live).
build3.append("fill -92 60 159 -92 63 159 minecraft:dark_oak_log[axis=y]")
build3.append("fill -90 60 159 -90 63 159 minecraft:dark_oak_log[axis=y]")
build3.append("fill -92 64 159 -90 64 159 minecraft:dark_oak_planks")
build3.append("fill -92 65 159 -90 65 159 minecraft:cobblestone replace minecraft:air")

# --- flat corner piece then east dogleg along z95 ---------------------
for z in (96, 95):
    build3.append(f"fill -92 -1 {z} -90 1 {z} minecraft:air")
    build3.append(f"fill -92 -2 {z} -90 -2 {z} minecraft:cobbled_deepslate")
build3.append("setblock -91 -1 96 minecraft:rail")
build3.append("setblock -91 -1 95 minecraft:rail")
for x in range(-90, -80, 1):
    build3.append(f"fill {x} -1 94 {x} 1 96 minecraft:air")
    build3.append(f"fill {x} -2 94 {x} -2 96 minecraft:cobbled_deepslate")
    if x % 8 == 5:
        build3.append(f"setblock {x} -2 95 minecraft:redstone_block")
        build3.append(f"setblock {x} -1 95 minecraft:powered_rail")
    else:
        build3.append(f"setblock {x} -1 95 minecraft:rail")

# --- north leg x -81, z94 to the merge at z90 -------------------------
for z in range(94, 89, -1):
    build3.append(f"fill -82 -1 {z} -80 1 {z} minecraft:air")
    build3.append(f"fill -82 -2 {z} -80 -2 {z} minecraft:cobbled_deepslate")
    build3.append(f"setblock -81 -1 {z} minecraft:rail")

# --- the long flat run under the mines, z89 to z-95 at x -81 ----------
for z in range(89, -96, -1):
    # 5-high bore, except ducking under the grand stair and the old bore
    top = 1 if (-92 <= z <= -89 or 90 <= z <= 94) else 3
    build3.append(f"fill -82 -1 {z} -80 {top} {z} minecraft:air")
    build3.append(f"fill -82 -2 {z} -80 -2 {z} minecraft:cobbled_deepslate")
    if z % 8 == 3:
        build3.append(f"setblock -81 -2 {z} minecraft:redstone_block")
        build3.append(f"setblock -81 -1 {z} minecraft:powered_rail")
    else:
        build3.append(f"setblock -81 -1 {z} minecraft:rail")
    if z % 14 == 7:
        build3.append(f"setblock -82 -1 {z} minecraft:dark_oak_fence")
        build3.append(f"setblock -80 -1 {z} minecraft:dark_oak_fence")
        build3.append(f"fill -82 1 {z} -80 1 {z} minecraft:dark_oak_planks")
    if z % 8 == 1:
        build3.append(f"setblock -83 0 {z} minecraft:sea_lantern")

# --- the curve west into the gallery mouth ----------------------------
for x in range(-80, -74, 1):
    build3.append(f"fill {x} -1 -97 {x} 1 -95 minecraft:air")
    build3.append(f"fill {x} -2 -97 {x} -2 -95 minecraft:cobbled_deepslate")
for x in range(-81, -74, 1):
    build3.append(f"setblock {x} -1 -96 minecraft:rail")
build3.append("setblock -76 0 -95 minecraft:lantern[hanging=false] keep")
build3.append("setblock -74 -1 -96 minecraft:dark_oak_fence")   # buffer: the line ends at the gallery ledge

# --- station dressing + carts at the dip ------------------------------
build3.append("setblock -88 64 160 minecraft:lantern[hanging=false] keep")
build3.append("summon minecraft:minecart -85.5 65 161.5")
build3.append("summon minecraft:minecart -83.5 65 161.5")

# retired by v9: build3 is kept as the record of what was built, never emitted

# ======================================================================
# v4 — crafting, loot and the emerald economy (2026-10-05). Coordinates
# are the live-verified ground spots (placed with air-over-solid
# detection, then frozen here). Vaults give PER-PLAYER loot and take an
# emerald as the key — the reason mined emeralds matter. No elytra, by
# decision. Loot table: data/cavern/loot_table/vault_reward.json.
# ======================================================================
build4 = []
VAULT = ('minecraft:vault{config:{key_item:{id:"minecraft:emerald",count:1},'
         'loot_table:"cavern:vault_reward"}}')
for (x,y,z) in [(-34,-37,-88),(-68,-39,-72),(25,-41,2),(-98,-32,-74),
                (-103,61,153),(555,65,280)]:
    build4.append(f"setblock {x} {y} {z} minecraft:crafting_table")
for (x,y,z) in [(-67,-39,-68),(30,-40,-5),(-82,-38,35),(558,65,280)]:
    build4.append(f"setblock {x} {y} {z} {VAULT}")
build4.append('setblock -74 1 -127 minecraft:vault{config:{key_item:{id:"minecraft:emerald",count:1},loot_table:"minecraft:chests/abandoned_mineshaft"}}')
build4.append('setblock 37 147 503 minecraft:vault{config:{key_item:{id:"minecraft:emerald",count:1},loot_table:"cavern:vault_reward"}}')
build4.append('setblock -58 -50 -103 minecraft:vault{config:{key_item:{id:"minecraft:emerald",count:1},loot_table:"cavern:drowned_reward"}}')
(FN/"build4.mcfunction").write_text("\n".join(build4) + "\n")
print(f"build4: {len(build4)} commands")

# ======================================================================
# v5 — the Heart spiral (2026-10-05): the froglight rings become a
# 27-step parkour spiral around the pillar (8 positions per revolution,
# +1y per step), a 1-deep splash ring on the island so falls land in
# water, and a crown vault (emerald key, cavern:heart_reward) on the
# pillar top between the clusters.
# ======================================================================
build5 = []
for y in (-37,-31,-25,-19):
    for (x,z) in ((-72,-70),(-68,-70),(-70,-72),(-70,-68)):
        build5.append(f"setblock {x} {y} {z} minecraft:air")
dirs = [(3,0),(2,2),(0,3),(-2,2),(-3,0),(-2,-2),(0,-3),(2,-2)]
for i in range(27):
    ox, oz = dirs[i % 8]
    build5.append(f"setblock {-70+ox} {-39+i} {-70+oz} minecraft:ochre_froglight")
for x in range(-72,-67):
    for z in range(-72,-67):
        if -71 <= x <= -69 and -71 <= z <= -69: continue
        if (x,z) == (-68,-72): continue
        build5.append(f"setblock {x} -40 {z} minecraft:water")
build5.append('setblock -70 -12 -70 minecraft:vault{config:{key_item:{id:"minecraft:emerald",count:1},loot_table:"cavern:heart_reward"}}')
(FN/"build5.mcfunction").write_text("\n".join(build5) + "\n")
print(f"build5: {len(build5)} commands")

# ======================================================================
# v6 — the long conduit (2026-10-05): a secret water main from under
# the Oasis reservoir to the ghost town, ~900 blocks at y25. THIS is
# why the eastern town is green. Emitted as segments (pipe_seg0..N)
# so world-prep can forceload a stretch at a time. Ends: a sealed
# riser under the Oasis (grate at y127, just below the protection
# floor) and a pump room + well house on the ghost town square.
# ======================================================================
S = (84, 1008)    # under the Oasis edge
E = (542, 292)    # under the ghost town
Y = 25            # corridor rail level
steps = []
dz = E[1] - S[1]; dx = E[0] - S[0]
n = abs(dz)
for i in range(n + 1):
    t = i / n
    steps.append((round(S[0] + dx*t), round(S[1] + dz*t)))

SEG = 150
seg_cmds = []
for si in range(0, len(steps), SEG):
    cmds = []
    for j, (x, z) in enumerate(steps[si:si+SEG]):
        i = si + j
        cmds.append(f"fill {x-1} {Y-1} {z} {x+1} {Y+3} {z} minecraft:air")
        cmds.append(f"fill {x-1} {Y-2} {z} {x+1} {Y-2} {z} minecraft:polished_deepslate")
        cmds.append(f"fill {x-1} {Y} {z} {x} {Y+1} {z} minecraft:copper_block")
        if i % 12 == 5:
            cmds.append(f"setblock {x+1} {Y+2} {z} minecraft:ochre_froglight")
        if i % 16 == 9:
            cmds.append(f"setblock {x} {Y+2} {z} minecraft:lightning_rod")
        if i % 48 == 24:   # sight-glass: water visible inside the main
            cmds.append(f"setblock {x} {Y} {z} minecraft:water")
            cmds.append(f"setblock {x+1} {Y} {z} minecraft:glass")
    seg_cmds.append(cmds)
# valve rooms at the third points
for frac in (0.33, 0.66):
    i = int(n * frac)
    x, z = steps[i]
    seg_cmds[-1] += [
      f"fill {x-3} {Y-1} {z-3} {x+3} {Y+3} {z+3} minecraft:air",
      f"fill {x-3} {Y-2} {z-3} {x+3} {Y-2} {z+3} minecraft:polished_deepslate",
      f"setblock {x+2} {Y-1} {z+2} minecraft:lever[face=floor]",
      f"setblock {x-2} {Y} {z-2} minecraft:redstone_lamp",
      f"setblock {x-2} {Y-1} {z-2} minecraft:redstone_block",
      f"setblock {x} {Y+3} {z} minecraft:light[level=10]",
    ]
ends = []
# Oasis riser: pipe climbs from the corridor to a grate at y127 --
# sealed just below the protection floor; find it by mining.
ox, oz = S
ends.append(f"fill {ox-2} {Y} {oz-2} {ox+1} 126 {oz+1} minecraft:air")
for y in range(Y, 127):
    ends.append(f"fill {ox-1} {y} {oz-1} {ox} {y} {oz} minecraft:copper_block")
ends.append(f"fill {ox-2} 127 {oz-2} {ox+1} 127 {oz+1} minecraft:iron_bars")
ends.append(f"setblock {ox+1} 60 {oz+1} minecraft:light[level=8]")
ends.append(f"setblock {ox+1} 100 {oz+1} minecraft:light[level=8]")
# Ghost town end: pump room, ladder shaft, well house on the square
gx, gz = E
ends += [
  f"fill {gx-3} {Y-1} {gz-4} {gx+3} {Y+3} {gz+2} minecraft:air",
  f"fill {gx-3} {Y-2} {gz-4} {gx+3} {Y-2} {gz+2} minecraft:polished_deepslate",
  f"setblock {gx-2} {Y-1} {gz-3} minecraft:piston[facing=up]",
  f"setblock {gx-2} {Y} {gz-3} minecraft:observer[facing=up]",
  f"setblock {gx+2} {Y-1} {gz+1} minecraft:grindstone[face=floor]",
  f"setblock {gx} {Y+3} {gz-1} minecraft:light[level=10]",
]
WELL = (545, 285)
ends.append(f"fill {WELL[0]} {Y-1} {WELL[1]} {WELL[0]+1} 64 {WELL[1]+1} minecraft:air")
for y in range(Y-1, 65):
    ends.append(f"setblock {WELL[0]} {y} {WELL[1]} minecraft:ladder[facing=west] keep")
# connect pump room to shaft bottom
ends.append(f"fill {gx} {Y} {gz} {WELL[0]} {Y+2} {WELL[1]} minecraft:air")
# the well house
ends += [
  f"fill {WELL[0]-1} 64 {WELL[1]-1} {WELL[0]+2} 64 {WELL[1]+2} minecraft:cobblestone",
  f"fill {WELL[0]} 64 {WELL[1]} {WELL[0]+1} 64 {WELL[1]+1} minecraft:air",
  f"fill {WELL[0]-1} 65 {WELL[1]-1} {WELL[0]+2} 67 {WELL[1]-1} minecraft:cobblestone",
  f"fill {WELL[0]-1} 65 {WELL[1]+2} {WELL[0]+2} 67 {WELL[1]+2} minecraft:cobblestone",
  f"fill {WELL[0]-1} 65 {WELL[1]} {WELL[0]-1} 67 {WELL[1]+1} minecraft:cobblestone",
  f"fill {WELL[0]+2} 65 {WELL[1]} {WELL[0]+2} 67 {WELL[1]+1} minecraft:air",
  f"fill {WELL[0]-1} 68 {WELL[1]-1} {WELL[0]+2} 68 {WELL[1]+2} minecraft:cut_copper",
  f"setblock {WELL[0]} 64 {WELL[1]} minecraft:oak_trapdoor[half=top,facing=east]",
  f"setblock {WELL[0]} 66 {WELL[1]+1} minecraft:lantern[hanging=false] keep",
]
seg_cmds.append(ends)
for i, cmds in enumerate(seg_cmds):
    (FN/f"pipe_seg{i}.mcfunction").write_text("\n".join(cmds) + "\n")
print(f"pipe segments: {len(seg_cmds)}, total {sum(len(c) for c in seg_cmds)} commands")

# ======================================================================
# v7 — the mines cart line (2026-10-06): replaces the lift teleport
# with a real, TWO-WAY ride. From the old lift at the west gate
# (-141, 65, 166) the line drops 1:1 to y32, runs north under the town
# and the workings, turns east above the great cavity, and dips to a
# station beside the SITE 6 sign and the cavern stair. The slope is
# fully powered so carts climb home as readily as they descend.
# Route stays at x -141 (west of the rescue box) and y32 (above the
# cavity ceiling) until the final dip.
# ======================================================================
build7 = []
def seg(x, ry, z, powered):
    build7.append(f"fill {x-1} {ry} {z} {x+1} {ry+3} {z} minecraft:air")
    build7.append(f"fill {x-1} {ry-1} {z} {x+1} {ry-1} {z} minecraft:cobbled_deepslate")
    if powered:
        build7.append(f"setblock {x} {ry-1} {z} minecraft:redstone_block")
        build7.append(f"setblock {x} {ry} {z} minecraft:powered_rail")
    else:
        build7.append(f"setblock {x} {ry} {z} minecraft:rail")

# descent: z166 (y65) down to z133 (y32), every slope rail powered
for i, z in enumerate(range(166, 132, -1)):
    ry = 65 - i
    seg(-141, max(ry, 32), z, True)
    if z % 8 == 3:
        build7.append(f"setblock -143 {max(ry,32)+1} {z} minecraft:sea_lantern")
# flat north run at y32, powered every 8
for z in range(132, -86, -1):
    seg(-141, 32, z, z % 8 == 3)
    if z % 14 == 7:
        build7.append(f"setblock -142 32 {z} minecraft:dark_oak_fence")
        build7.append(f"setblock -140 32 {z} minecraft:dark_oak_fence")
        build7.append(f"fill -142 34 {z} -140 34 {z} minecraft:dark_oak_planks")
    if z % 8 == 1:
        build7.append(f"setblock -143 33 {z} minecraft:sea_lantern")
# corner: the flat run ends at z -85 and the east leg starts at x -140
build7.append("fill -142 32 -87 -141 35 -86 minecraft:air")
build7.append("fill -142 31 -87 -141 31 -86 minecraft:cobbled_deepslate")
build7.append("setblock -141 32 -86 minecraft:rail")
# east leg at z -86, y32
for x in range(-140, -105):
    build7.append(f"fill {x} 32 -87 {x} 35 -85 minecraft:air")
    build7.append(f"fill {x} 31 -87 {x} 31 -85 minecraft:cobbled_deepslate")
    if x % 8 == 5:
        build7.append(f"setblock {x} 31 -86 minecraft:redstone_block")
        build7.append(f"setblock {x} 32 -86 minecraft:powered_rail")
    else:
        build7.append(f"setblock {x} 32 -86 minecraft:rail")
    if x % 8 == 1:
        build7.append(f"setblock {x} 34 -88 minecraft:sea_lantern")
# final dip to the Site 6 station, powered
for i, x in enumerate(range(-105, -100)):
    ry = 32 - (i + 1)
    seg_x = x
    build7.append(f"fill {seg_x} {ry} -87 {seg_x} {ry+3} -85 minecraft:air")
    build7.append(f"fill {seg_x} {ry-1} -87 {seg_x} {ry-1} -85 minecraft:cobbled_deepslate")
    build7.append(f"setblock {seg_x} {ry-1} -86 minecraft:redstone_block")
    build7.append(f"setblock {seg_x} {ry} -86 minecraft:powered_rail")
# station: buffer, lights, carts at both ends
build7.append("setblock -100 26 -86 minecraft:cobbled_deepslate")
build7.append("setblock -100 27 -86 minecraft:rail")
build7.append("setblock -99 27 -86 minecraft:cobbled_deepslate")
build7.append("setblock -99 28 -86 minecraft:lantern[hanging=false] keep")
build7.append("setblock -142 65 167 minecraft:lantern[hanging=false] keep")
# buffer at the top: plain end rail (a powered one relaunches a resting
# cart downhill) against a timber post
build7.append("setblock -141 64 166 minecraft:cobbled_deepslate")
build7.append("setblock -141 65 166 minecraft:rail")
build7.append("setblock -141 65 167 minecraft:dark_oak_fence")
(FN/"build7.mcfunction").write_text("\n".join(build7) + "\n")
print(f"build7: {len(build7)} commands")

# ======================================================================
# v8 — the sign pass + world border (2026-10-06): lore and direction
# signs at the sights, placed with live ground detection and frozen
# here; the border keeps play inside the built regions.
# ======================================================================
build8 = []
build8.append("worldborder center 285 375")
build8.append("worldborder set 1700")
build8.append("setblock -20 65 189 minecraft:oak_sign[rotation=12]{front_text:{messages:[\"KEEL\",\"preserved town\",\"dig below it\",\"build beyond it\"]}}")   # trailhead
build8.append("setblock -143 65 169 minecraft:oak_sign[rotation=4]{front_text:{messages:[\"SITE 6 LINE\",\"two-way carts\",\"ride down,\",\"ride home\"]}}")   # mines line
build8.append("setblock 550 68 278 minecraft:oak_sign[rotation=12]{front_text:{messages:[\"THE KEEL THAT\",\"COULD BE\",\"another future.\",\"what changed?\"]}}")   # ghost town
build8.append("setblock 60 149 1092 minecraft:oak_sign[rotation=0]{front_text:{messages:[\"THE SUMMIT\",\"a monument now\",\"the view is yours\",\"build below\"]}}")   # summit
build8.append("setblock -70 -38 30 minecraft:oak_sign[rotation=0]{front_text:{messages:[\"THE SALT WORKS\",\"still steaming\",\"after all these\",\"years. don't drink\"]}}")   # salt works
build8.append("setblock 45 147 501 minecraft:oak_sign[rotation=8]{front_text:{messages:[\"the old shrine\",\"miners left\",\"offerings here\",\"once\"]}}")   # shrine
# directional arrow signs at choice points (2026-10-06)
build8.append('setblock -95 -31 -76 minecraft:oak_sign[rotation=0]{front_text:{messages:["OPEN","KEEL WATER","while it","lasts"]}}')
build8.append('setblock -99 28 -88 minecraft:oak_sign[rotation=12]{front_text:{messages:["<-- CAVERN STAIR","glowing corners","CARTS HOME -->","rooms: ahead"]}}')
build8.append('setblock -36 -37 -87 minecraft:oak_sign[rotation=4]{front_text:{messages:["<-- LAKE &","    HEART","GARDEN & -->","SALT WORKS"]}}')
# the spawn signpost (simulation framing)
build8.append('setblock -7 65 184 minecraft:oak_sign[rotation=8]{front_text:{messages:["","Keel Market","",""]}}')
build8.append('setblock -6 64 184 minecraft:oak_sign[rotation=8]{front_text:{messages:["Find Alex\'s","home. Or make","your own way.",""]}}')
(FN/"build8.mcfunction").write_text("\n".join(build8) + "\n")
print(f"build8: {len(build8)} commands")

# ======================================================================
# v9 — the ore line retired (2026-10-06): one way down from Keel is the
# mines line. Every ore-line rail comes up (street spur, descent, dogleg,
# hall bridge, gallery curve) with the redstone under its powered rails;
# the street portal is boarded shut. Tunnels and the bridge stay as
# walkable structure. build3 above is history: never run it again.
# ======================================================================
build9 = []
for a, b in (((-91, 60, 147), (-81, 65, 161)),     # street spur + dip
             ((-92, -1, 95), (-90, 62, 160)),      # descent
             ((-90, -1, 94), (-81, -1, 96)),       # dogleg + north leg
             ((-81, -1, -96), (-81, -1, 94)),      # hall bridge
             ((-80, -1, -96), (-75, -1, -96))):    # gallery curve
    build9.append(f"fill {a[0]} {a[1]} {a[2]} {b[0]} {b[1]} {b[2]} minecraft:air replace #minecraft:rails")
build9.append("fill -81 -2 -96 -81 -2 94 minecraft:cobbled_deepslate replace minecraft:redstone_block")
build9.append("fill -90 -2 95 -81 -2 95 minecraft:cobbled_deepslate replace minecraft:redstone_block")
build9.append("setblock -74 -1 -96 minecraft:air")                       # end buffer
build9.append("fill -91 60 159 -91 63 159 minecraft:dark_oak_planks")    # board up the portal
build9.append("setblock -82 65 159 minecraft:air")                       # ORE LINE sign
build9.append("kill @e[type=minecraft:minecart,x=-92,y=60,z=145,dx=12,dy=8,dz=18]")
(FN/"build9.mcfunction").write_text("\n".join(build9) + "\n")
print(f"build9: {len(build9)} commands")

# ======================================================================
# v10 — the Site 6 branch, and launch buttons (2026-10-06). The branch
# leaves a deck beside the Site 6 buffer, curves south, and rides a
# powered trestle down x -97 to the cavern floor at z -47. No switch:
# riders step from the mines-line cart to the branch cart.
#
# Every terminus is a plain end rail against a buffer block, with a
# button beside it. The transit pack reads the buttons and runs ONE
# cart per line (transit:station/*): a parked cart at each end would
# throw every arriving rider back up the line.
# ======================================================================
build10 = []
# --- deck beside the station, and the branch top -----------------------
build10.append("fill -100 26 -88 -96 26 -85 minecraft:polished_deepslate")
build10.append("setblock -98 27 -86 minecraft:rail")                    # station
build10.append("setblock -97 27 -86 minecraft:rail")                    # curve south
build10.append("setblock -97 27 -85 minecraft:rail")
build10.append("setblock -98 27 -87 minecraft:stone_button[face=floor]")
build10.append("fill -96 27 -88 -96 27 -86 minecraft:dark_oak_fence")
build10.append("fill -99 27 -88 -97 27 -88 minecraft:dark_oak_fence")
build10.append("setblock -96 28 -88 minecraft:lantern[hanging=false]")
# --- the trestle: z -84 (y26) down to z -51 (y -7), all powered --------
for i, z in enumerate(range(-84, -50)):
    y = 26 - i
    build10.append(f"setblock -97 {y-1} {z} minecraft:{'redstone_block' if i % 8 == 0 else 'polished_deepslate'}")
    build10.append(f"setblock -97 {y} {z} minecraft:powered_rail")
    build10.append(f"setblock -98 {y} {z} minecraft:dark_oak_fence")
    build10.append(f"setblock -96 {y} {z} minecraft:dark_oak_fence")
    if i % 8 == 4:
        build10.append(f"setblock -96 {y+1} {z} minecraft:lantern[hanging=false]")
# --- floor terminus: plain run, launch rail, buffer, button -------------
for z in (-50, -49, -48):
    build10.append(f"setblock -97 -7 {z} minecraft:rail")
build10.append("setblock -97 -7 -47 minecraft:rail")                     # station
build10.append("setblock -97 -7 -46 minecraft:polished_deepslate")       # buffer
build10.append("setblock -96 -7 -47 minecraft:stone_button[face=floor]")
build10.append("setblock -97 -6 -46 minecraft:lantern[hanging=false]")
# --- launch stations on the mines line ----------------------------------
# top: the slope's last rail goes plain, the end rail becomes the launch
build10.append("setblock -141 63 165 minecraft:cobbled_deepslate")
build10.append("setblock -141 64 165 minecraft:rail")
build10.append("setblock -141 65 166 minecraft:rail")
build10.append("setblock -141 65 167 minecraft:dark_oak_log")            # buffer
build10.append("setblock -142 65 166 minecraft:stone_button[face=floor]")
# Site 6: the dip's last rail goes plain, the station rail is the launch
build10.append("setblock -101 26 -86 minecraft:cobbled_deepslate")
build10.append("setblock -101 27 -86 minecraft:rail")
build10.append("setblock -100 27 -86 minecraft:rail")
build10.append("setblock -100 27 -85 minecraft:stone_button[face=floor]")
# --- signs --------------------------------------------------------------
build10.append('setblock -99 27 -87 minecraft:oak_sign[rotation=0]{front_text:{messages:["BRANCH LINE","down to the","cavern floor","button: go"]}}')
build10.append('setblock -95 -7 -47 minecraft:oak_sign[rotation=4]{front_text:{messages:["BRANCH LINE","up to Site 6","","button: go"]}}')
(FN/"build10.mcfunction").write_text("\n".join(build10) + "\n")
print(f"build10: {len(build10)} commands")

# ======================================================================
# v11 — the abandoned gallery rebuilt (2026-10-06). v2 carved it assuming
# rock, but it hangs in the open void above the cavern floor: its gravel
# floor fell long ago and left frames floating. Now a plank deck on log
# posts, railed both sides, with a stair down to the floor at z -100 and
# the old bridge tying in from the west at z -96.
# ======================================================================
build11 = []
build11.append("kill @e[type=minecraft:chest_minecart,x=-80,y=-9,z=-120,dx=10,dy=12,dz=30]")
build11.append("fill -75 -1 -126 -75 -1 -124 minecraft:air replace #minecraft:rails")
build11.append("fill -77 -2 -127 -73 -2 -94 minecraft:dark_oak_planks")
for z in range(-126, -97, 7):
    for x in (-77, -73):
        build11.append(f"fill {x} -6 {z} {x} -3 {z} minecraft:dark_oak_log replace minecraft:air")
    build11.append(f"setblock -75 2 {z} minecraft:lantern[hanging=true]")
build11.append("fill -73 -1 -127 -73 -1 -94 minecraft:dark_oak_fence replace minecraft:air")
build11.append("fill -77 -1 -127 -77 -1 -102 minecraft:dark_oak_fence replace minecraft:air")
build11.append("fill -77 -1 -99 -77 -1 -98 minecraft:dark_oak_fence replace minecraft:air")
build11.append("fill -77 -1 -94 -77 -1 -94 minecraft:dark_oak_fence replace minecraft:air")
build11.append("fill -76 -1 -94 -74 -1 -94 minecraft:dark_oak_fence replace minecraft:air")
# stair down to the cavern floor, two wide, through the opening at z -101..-100
build11.append("fill -78 -2 -101 -78 -2 -100 minecraft:dark_oak_planks")
for i, x in enumerate(range(-79, -84, -1)):
    build11.append(f"fill {x} {-3-i} -101 {x} {-3-i} -100 minecraft:dark_oak_stairs[facing=east]")
build11.append('summon minecraft:chest_minecart -74.5 -1.0 -112.5')
build11.append('setblock -74 -1 -116 minecraft:vault[facing=west]{config:{key_item:{id:"minecraft:emerald",count:1},loot_table:"minecraft:chests/abandoned_mineshaft"}}')
(FN/"build11.mcfunction").write_text("\n".join(build11) + "\n")
print(f"build11: {len(build11)} commands")

# ======================================================================
# v12 — the reveal (2026-10-06). The ride stays narrow and dark from Keel
# to the Hall, then bursts out high on the Hall's west wall over the lake
# and the Heart. The mines line's open bridge across the old void is
# walled and roofed; the branch chute down x -97 is enclosed, U-turns on
# the void floor, drops through rock along x -95, runs a short tunnel
# east, and breaks out at (-86, -18, -62) onto an open trestle that
# descends over the lake to a deck on the Hall floor. Ground heights for
# the trestle posts are the live-measured ones, frozen here.
# ======================================================================
build12 = []
WALL, ROOF = "minecraft:polished_deepslate", "minecraft:polished_deepslate"
# --- retire the first branch terminus on the void floor -----------------
for p in ((-97,-7,-50),(-97,-7,-49),(-97,-7,-48),(-97,-7,-47),(-97,-7,-46),
          (-96,-7,-47),(-97,-6,-46),(-95,-7,-47)):
    build12.append(f"setblock {p[0]} {p[1]} {p[2]} minecraft:air")
# --- the enclosed run: chute (exists), U-turn, north leg, tunnel --------
chute = [(-97, 26 - i, z) for i, z in enumerate(range(-84, -50))]
uturn = [(-97, -7, -50), (-96, -7, -50), (-95, -7, -50)]
north = [(-95, -8 - i, z) for i, z in enumerate(range(-51, -62, -1))]
corner = [(-95, -18, -62)]
tunnel = [(x, -18, -62) for x in range(-94, -86)]
enclosed = chute + uturn + north + corner + tunnel
path_xz = {(x, z) for x, y, z in enclosed}
# never wall in the deck at Site 6 or the burst opening into the Hall
keep_open = path_xz | {(-86, -62)} | {(x, z) for x in range(-100, -95) for z in range(-88, -84)}
for x, y, z in chute:                      # old railing and lamps go
    build12.append(f"setblock -98 {y} {z} minecraft:air")
    build12.append(f"setblock -96 {y} {z} minecraft:air")
    build12.append(f"setblock -96 {y+1} {z} minecraft:air")
for x, y, z in enclosed:                   # loose fill above a tunnel falls onto rails
    build12.append(f"fill {x-1} {y-1} {z-1} {x+1} {y+5} {z+1} minecraft:cobbled_deepslate replace minecraft:gravel")
    build12.append(f"fill {x-1} {y-1} {z-1} {x+1} {y+5} {z+1} minecraft:cobbled_deepslate replace minecraft:sand")
for x, y, z in uturn + north + corner + tunnel:
    build12.append(f"fill {x} {y} {z} {x} {y+2} {z} minecraft:air")
    build12.append(f"setblock {x} {y-1} {z} {WALL} replace")
for i, (x, y, z) in enumerate(enclosed):
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if (x+dx, z+dz) in keep_open: continue
            build12.append(f"fill {x+dx} {y-1} {z+dz} {x+dx} {y+3} {z+dz} {WALL} replace minecraft:air")
    build12.append(f"setblock {x} {y+3} {z} {ROOF} keep")
    if i % 8 == 4:                          # a few warm glows in the dark
        side = (x+1, z) if (x+1, z) not in path_xz else (x, z+1)
        build12.append(f"setblock {side[0]} {y+1} {side[1]} minecraft:ochre_froglight")
# rails: U-turn plain (curves), north leg and tunnel powered
for x, y, z in uturn + corner:
    build12.append(f"setblock {x} {y} {z} minecraft:rail")
for i, (x, y, z) in enumerate(north):
    if i % 8 == 0: build12.append(f"setblock {x} {y-1} {z} minecraft:redstone_block")
    build12.append(f"setblock {x} {y} {z} minecraft:powered_rail")
for i, (x, y, z) in enumerate(tunnel):
    if i % 4 == 2:
        build12.append(f"setblock {x} {y-1} {z} minecraft:redstone_block")
        build12.append(f"setblock {x} {y} {z} minecraft:powered_rail")
    else:
        build12.append(f"setblock {x} {y} {z} minecraft:rail")
# --- the burst: open trestle over the lake --------------------------------
GROUND = {-85:-32,-84:-32,-83:-33,-82:-33,-81:-34,-80:-34,-79:-35,-78:-35,-77:-36,
          -76:-36,-75:-36,-74:-41,-73:-41,-72:-41,-71:-41,-70:-41,-69:-38,-68:-38,-67:-39}
build12.append("fill -86 -17 -62 -86 -15 -62 minecraft:air")
build12.append("setblock -86 -19 -62 minecraft:polished_deepslate")
build12.append("setblock -86 -18 -62 minecraft:rail")
for i, x in enumerate(range(-85, -66)):
    y = -19 - i
    build12.append(f"fill {x} {y+1} -62 {x} {y+3} -62 minecraft:air")
    build12.append(f"setblock {x} {y-1} -62 minecraft:{'redstone_block' if i % 8 == 0 else 'polished_deepslate'}")
    build12.append(f"setblock {x} {y} -62 minecraft:powered_rail")
    build12.append(f"setblock {x} {y} -63 minecraft:dark_oak_fence keep")
    build12.append(f"setblock {x} {y} -61 minecraft:dark_oak_fence keep")
    if i % 4 == 1 and GROUND[x] < y - 2:
        build12.append(f"fill {x} {GROUND[x]+1} -62 {x} {y-2} -62 minecraft:dark_oak_log replace minecraft:air")
    if i % 6 == 3:
        build12.append(f"setblock {x} {y+1} -61 minecraft:lantern[hanging=false] keep")
# --- terminus deck on the Hall floor --------------------------------------
build12.append("fill -66 -38 -63 -58 -38 -61 minecraft:polished_deepslate replace minecraft:air")
for x in range(-66, -61):
    build12.append(f"setblock {x} -37 -62 minecraft:rail")
build12.append("setblock -61 -37 -62 minecraft:rail")                         # station
build12.append("setblock -60 -37 -62 minecraft:polished_deepslate")           # buffer
build12.append("setblock -61 -37 -63 minecraft:stone_button[face=floor]")
build12.append("setblock -60 -36 -62 minecraft:lantern[hanging=false]")
build12.append('setblock -59 -37 -63 minecraft:oak_sign[rotation=4]{front_text:{messages:["BRANCH LINE","up to Site 6","","button: go"]}}')
build12.append('setblock -59 -37 -61 minecraft:oak_sign[rotation=4]{front_text:{messages:["","BUILD HERE","a better Keel",""]}}')
build12.append('setblock -99 27 -87 minecraft:oak_sign[rotation=0]{front_text:{messages:["BRANCH LINE","down to the","great Hall","button: go"]}}')
# --- the mines line's bridge across the void, walled and roofed -----------
build12.append("fill -137 31 -88 -106 35 -88 minecraft:polished_deepslate replace minecraft:air")
build12.append("fill -137 31 -84 -106 35 -84 minecraft:polished_deepslate replace minecraft:air")
build12.append("fill -137 36 -88 -106 36 -84 minecraft:polished_deepslate replace minecraft:air")
(FN/"build12.mcfunction").write_text("\n".join(build12) + "\n")
print(f"build12: {len(build12)} commands")

# ======================================================================
# v13 — wayfinding into the mines (2026-10-06). The line's top station
# sits inside the old lift house, whose only opening was a one-block
# gap in the front fence: players climbed the wall and landed beside the
# track. The gap becomes a doorway, a sign hangs outside, and the walk
# from the door to the cart is cleared.
# ======================================================================
build13 = [
  "setblock -142 66 172 minecraft:air",                       # door, under the old lintel
  'setblock -143 66 173 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["MINE CARTS","to Site 6","",""]}}',
  "fill -142 65 170 -142 66 170 minecraft:air",               # hanging chain ends in the walk
  "setblock -142 65 167 minecraft:air",                       # lantern off the floor...
  "setblock -141 66 167 minecraft:lantern[hanging=false]",    # ...onto the buffer post
]
(FN/"build13.mcfunction").write_text("\n".join(build13) + "\n")
print(f"build13: {len(build13)} commands")

# ======================================================================
# v14 — the Salt Works line (2026-10-06): the short way into the caverns.
# From the west side of the lift house it drops beside the main slope,
# runs east under the town, and bursts out of the Salt Works' south tip
# at (-70, -28, 72), stopping on the floor at the foot of the brine
# terraces. One cart, run by the transit pack like the other lines.
# The route was surveyed: natural rock except the lift house footing and
# the dead lift redstone under it, which it cuts through.
# ======================================================================
build14 = []
def bore_z(x, y, z):      # tunnel running along z
    build14.append(f"fill {x-1} {y} {z} {x+1} {y+3} {z} minecraft:air")
    build14.append(f"fill {x-1} {y-1} {z} {x+1} {y-1} {z} minecraft:cobbled_deepslate")
def bore_x(x, y, z):      # tunnel running along x
    build14.append(f"fill {x} {y} {z-1} {x} {y+3} {z+1} minecraft:air")
    build14.append(f"fill {x} {y-1} {z-1} {x} {y-1} {z+1} minecraft:cobbled_deepslate")
track = []               # (x, y, z, kind)  kind: plain | powered | power_here
for z in range(170, 166, -1):
    track.append((-144, 65, z, "plain"))                       # station + flat in the house
build14.append("fill -144 64 170 -144 64 167 minecraft:polished_deepslate")   # the house floor is slabs; rails need a full block
build14.append("setblock -143 64 170 minecraft:polished_deepslate")
for i, z in enumerate(range(166, 89, -1)):
    track.append((-144, 64 - i, z, "power_here" if i % 8 == 0 else "powered"))
track.append((-144, -12, 89, "plain"))                         # corner east
for i, x in enumerate(range(-143, -127)):
    track.append((x, -13 - i, 89, "power_here" if i % 8 == 0 else "powered"))
for x in range(-127, -70):
    track.append((x, -28, 89, "power_here" if x % 8 == 0 else "plain"))
track.append((-70, -28, 89, "plain"))                          # corner north
for z in range(88, 72, -1):
    track.append((-70, -28, z, "power_here" if z % 8 == 0 else "plain"))
burst = (-70, -28, 72)
track.append((-70, -28, 72, "plain"))
for i, z in enumerate(range(71, 62, -1)):
    track.append((-70, -29 - i, z, "power_here" if i % 8 == 0 else "powered"))
track.append((-70, -37, 62, "plain"))
track.append((-70, -37, 61, "plain"))                          # station on the floor
# carve: house + slope + runs are tunnels; inside the Salt Works only headroom
for x, y, z, k in track:
    if z >= 72 and not (x == -144 and z >= 167):
        (bore_x if z == 89 and x > -144 else bore_z)(x, y, z)
    elif z < 72:
        build14.append(f"fill {x} {y+1} {z} {x} {y+3} {z} minecraft:air")
        build14.append(f"setblock {x} {y-1} {z} minecraft:polished_deepslate keep")
for i, (x, y, z, k) in enumerate(track):
    if k == "power_here":
        build14.append(f"setblock {x} {y-1} {z} minecraft:redstone_block")
    build14.append(f"setblock {x} {y} {z} minecraft:{'rail' if k == 'plain' else 'powered_rail'}")
    if i % 12 == 6 and z > 72 and not (x == -144 and z >= 160):
        side = f"{x+2} {y+1} {z}" if z != 89 or x == -144 else f"{x} {y+1} {z+2}"
        build14.append(f"setblock {side} minecraft:ochre_froglight")
# trestle posts under the Salt Works descent
for x, y, z, k in track:
    if z < 72 and z % 3 == 0:
        build14.append(f"fill {x} {y-2} {z} {x} -40 {z} minecraft:dark_oak_log replace minecraft:air")
# ends: buffers, buttons, signs
build14.append("setblock -144 65 171 minecraft:polished_deepslate")
build14.append("setblock -143 65 170 minecraft:stone_button[face=floor]")
build14.append('setblock -144 66 171 minecraft:oak_wall_sign[facing=east]{front_text:{messages:["SALT WORKS","short ride to","the caverns","button: go"]}}')
build14.append('setblock -143 65 169 minecraft:oak_sign[rotation=0]{front_text:{messages:["SITE 6 LINE","long ride to","the great Hall","button: go"]}}')
build14.append("setblock -70 -37 60 minecraft:polished_deepslate keep")
build14.append("setblock -71 -38 61 minecraft:polished_deepslate keep")
build14.append("setblock -71 -37 61 minecraft:stone_button[face=floor]")
build14.append('setblock -69 -37 61 minecraft:oak_sign[rotation=0]{front_text:{messages:["SALT WORKS LINE","up to Keel","","button: go"]}}')
(FN/"build14.mcfunction").write_text("\n".join(build14) + "\n")
print(f"build14: {len(build14)} commands, {len(track)} rails")

# v15 — the lake vault (2026-10-06): on the Hall lake bed beside the
# Heart island; emerald key, a full diving kit for each player once.
build15 = ['setblock -75 -44 -70 minecraft:vault[facing=east]{config:{key_item:{id:"minecraft:emerald",count:1},loot_table:"cavern:lake_reward"}}']
(FN/"build15.mcfunction").write_text("\n".join(build15) + "\n")

# v16 — a guide lectern at the foot of the cavern stair (2026-10-06):
# "Down Here", what to do now that you're in the caverns. The story
# pack's tick puts the book back if a reader takes it.
GUIDE_CONTENT = '{title:"Down Here",author:"Keel miners",pages:["YOU MADE IT DOWN.\\n\\nThis is the Hall. Everything down here is yours to explore, mine and build in.","THE MAIN PUMP\\n\\nSomewhere in the Hall, the old pump room still glows.\\n\\nFind the lever marked OPEN KEEL WATER. Pull it.","GETTING HOME\\n\\n- Salt Works cart: straight up to Keel.\\n- Branch cart, by the lake: up to the Site 6 station, then the long cart line.\\n\\nPress the button by a cart to call it or to go."]}'
build16 = [
  'setblock -46 -39 -91 minecraft:lectern[facing=west,has_book=true]{Book:{id:"minecraft:written_book",count:1,'
  'components:{"minecraft:written_book_content":' + GUIDE_CONTENT + '}},Page:0}',
]
(FN/"build16.mcfunction").write_text("\n".join(build16) + "\n")

# v17 — the pump room glows (2026-10-06). The Hall floor rises right up
# to the pump room's wall, which had only a one-block slot. Two blocks
# come out to make a doorway, and a bright froglight frame, a band above
# it and lanterns down the slope make it something you notice from the
# lake rather than something you are told about.
build17 = [
  "fill -92 -31 -73 -91 -30 -72 minecraft:air",          # doorway level with the Hall slope
  "fill -93 -32 -73 -93 -32 -72 minecraft:polished_deepslate_stairs[facing=east]",   # one stair up from the room floor
  "fill -92 -31 -74 -92 -28 -74 minecraft:pearlescent_froglight",
  "fill -92 -31 -71 -92 -28 -71 minecraft:pearlescent_froglight",
  "fill -92 -28 -73 -92 -28 -72 minecraft:pearlescent_froglight",
  "fill -92 -27 -75 -92 -27 -70 minecraft:pearlescent_froglight",
  'setblock -91 -28 -73 minecraft:oak_wall_sign[facing=east]{front_text:{messages:["","SITE 6","",""]}}',
]
for x, y, z in ((-90, -31, -75), (-90, -30, -70), (-88, -32, -73), (-86, -33, -76), (-85, -34, -70), (-83, -35, -74)):
    build17.append(f"setblock {x} {y} {z} minecraft:lantern[hanging=false] keep")
(FN/"build17.mcfunction").write_text("\n".join(build17) + "\n")

# v18 — the service lift (2026-10-06): pump room <-> Halyard. Nothing in
# the caverns lies under Halyard, so this is a lift in name and feel: a
# copper booth at each end, the pads themselves in the transit pack. Up
# from the pump room's back corner, arriving facing the Assembly Plant's
# copper doors; down from a booth beside the plant, arriving facing the
# START MAIN PUMP lever.
build18 = [
  # pump room booth, back corner
  "fill -101 -33 -78 -100 -33 -77 minecraft:waxed_copper_grate",
  "fill -102 -31 -78 -102 -30 -78 minecraft:waxed_copper_bulb[lit=true]",
  "fill -102 -31 -76 -102 -30 -76 minecraft:waxed_copper_bulb[lit=true]",
  'setblock -101 -30 -77 minecraft:oak_wall_sign[facing=east]{front_text:{messages:["","HALYARD \u2191","",""]}}',
  # Halyard booth beside the Assembly Plant
  "fill 60 92 95 61 92 96 minecraft:waxed_copper_grate",
  "fill 59 93 94 59 95 94 minecraft:iron_bars",
  "fill 62 93 94 62 95 94 minecraft:iron_bars",
  "fill 59 93 97 59 95 97 minecraft:iron_bars",
  "fill 62 93 97 62 95 97 minecraft:iron_bars",
  "fill 59 96 94 62 96 97 minecraft:waxed_cut_copper_slab",
  "setblock 60 95 95 minecraft:lantern[hanging=true]",
  "setblock 61 95 96 minecraft:lantern[hanging=true]",
  'setblock 62 93 95 minecraft:oak_sign[rotation=4]{front_text:{messages:["SERVICE LIFT","down to","the pumps",""]}}',
]
(FN/"build18.mcfunction").write_text("\n".join(build18) + "\n")

# v19 — arriving in Halyard (2026-10-06): a HALYARD sign in front of the
# lift's landing and a lectern with one page of lore that nudges toward
# the Assembly Plant without spelling it out. The story tick refills the
# book; a one-block yawp region keeps the lectern itself.
HALYARD_CONTENT = ('{title:"Halyard",author:"posted notice",pages:["HALYARD\\n\\nThe city that builds.\\n\\n'
                   'The Assembly Plant has stood silent since the water stopped coming. Its copper lights went dark with it.\\n\\n'
                   'Someone could wake it."]}')
build19 = [
  'setblock 54 93 94 minecraft:oak_sign[rotation=0]{front_text:{messages:["","HALYARD","",""]}}',
  'setblock 52 93 96 minecraft:lectern[facing=east,has_book=true]{Book:{id:"minecraft:written_book",count:1,'
  'components:{"minecraft:written_book_content":' + HALYARD_CONTENT + '}},Page:0}',
]
(FN/"build19.mcfunction").write_text("\n".join(build19) + "\n")

# v20 — the Assembly Plant lever (2026-10-06): stop 2. The lever itself is
# re-placed by story:plant_end at every load; this adds its sign. The show
# lives in the story pack (generated by adventure/shows/plant.py).
build20 = ['setblock 54 97 92 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["START","ASSEMBLY LINE","",""]}}']
(FN/"build20.mcfunction").write_text("\n".join(build20) + "\n")

# v21 — Halyard as the supply city, and the ways between Halyard, Freetown
# and the Oasis (2026-10-06). All positions surveyed live first.
build21 = [
  # the Assembly Plant as a workshop (no anvil: the free-text guard blocks them)
  "setblock 56 95 84 minecraft:stonecutter[facing=south]",
  "setblock 57 95 84 minecraft:smithing_table",
  "setblock 58 95 84 minecraft:loom[facing=south]",
  "setblock 59 95 84 minecraft:cartography_table",
  "setblock 60 95 84 minecraft:grindstone[face=floor,facing=south]",
  "setblock 61 95 84 minecraft:crafting_table",
  # the drop: a 2x2 hole in Halyard, through the rock and the dark, into a pool
  "fill 74 26 95 75 92 96 minecraft:air",
  "fill 73 93 94 73 93 94 minecraft:dark_oak_fence",
  "fill 73 93 97 73 93 97 minecraft:dark_oak_fence",
  "fill 76 93 94 76 93 97 minecraft:dark_oak_fence",
  "fill 74 93 94 75 93 94 minecraft:dark_oak_fence",
  "fill 74 93 97 75 93 97 minecraft:dark_oak_fence",
  'setblock 72 93 96 minecraft:oak_sign[rotation=4]{front_text:{messages:["","FREETOWN","below",""]}}',
  "fill 73 -51 93 78 -42 98 minecraft:air",
  "fill 72 -52 92 79 -52 99 minecraft:deepslate_bricks",
  "fill 72 -51 92 79 -48 92 minecraft:deepslate_bricks",
  "fill 72 -51 99 79 -48 99 minecraft:deepslate_bricks",
  "fill 72 -51 93 72 -48 98 minecraft:deepslate_bricks",
  "fill 79 -51 93 79 -48 98 minecraft:deepslate_bricks",
  "fill 73 -51 93 78 -49 98 minecraft:water",
  "fill 73 -51 93 73 -48 93 minecraft:ladder[facing=east]",
  "fill 78 -51 98 78 -48 98 minecraft:ladder[facing=west]",
  # the way up: a bubble column in a glass tube, from the floor to Halyard
  "fill 69 -48 94 71 26 96 minecraft:glass replace minecraft:air",
  "setblock 70 -48 95 minecraft:soul_sand",
  "fill 70 -47 95 70 92 95 minecraft:water",
  "setblock 69 -47 95 minecraft:oak_door[facing=east,half=lower,hinge=left]",
  "setblock 69 -46 95 minecraft:oak_door[facing=east,half=upper,hinge=left]",
  'setblock 68 -47 93 minecraft:oak_sign[rotation=4]{front_text:{messages:["","HALYARD","up",""]}}',
  "setblock 68 -47 97 minecraft:lantern[hanging=false] keep",
  # Freetown <-> Oasis lift booths (pads in the transit pack)
  "fill 63 -46 52 64 -46 53 minecraft:waxed_copper_grate",
  "fill 62 -45 51 62 -43 51 minecraft:iron_bars",
  "fill 65 -45 51 65 -43 51 minecraft:iron_bars",
  "fill 62 -45 54 62 -43 54 minecraft:iron_bars",
  "fill 65 -45 54 65 -43 54 minecraft:iron_bars",
  "fill 62 -42 51 65 -42 54 minecraft:waxed_cut_copper_slab",
  "setblock 63 -43 52 minecraft:lantern[hanging=true]",
  'setblock 61 -45 52 minecraft:oak_sign[rotation=4]{front_text:{messages:["OASIS LIFT","up to","the summit",""]}}',
  "fill 78 135 1018 79 135 1019 minecraft:waxed_copper_grate",
  "fill 77 136 1017 77 138 1017 minecraft:iron_bars",
  "fill 80 136 1017 80 138 1017 minecraft:iron_bars",
  "fill 77 136 1020 77 138 1020 minecraft:iron_bars",
  "fill 80 136 1020 80 138 1020 minecraft:iron_bars",
  "fill 77 139 1017 80 139 1020 minecraft:waxed_cut_copper_slab",
  "setblock 78 138 1018 minecraft:lantern[hanging=true]",
  'setblock 78 136 1021 minecraft:oak_sign[rotation=0]{front_text:{messages:["FREETOWN LIFT","down to","Freetown",""]}}',
]
(FN/"build21.mcfunction").write_text("\n".join(build21) + "\n")

# v22 — the great valve (stop 3) and Freetown's lantern posts (2026-10-06).
# The Oasis riser sits under a brook-crossed plug beside the Freetown lift;
# a copper aqueduct leaves the tower's quartz wall at y185 and turns down
# over the plug, and a copper rim around the plug holds the waterfall's
# splash. The show itself is story:valve_*; the lever is re-placed by
# story:valve_end at load. Lantern posts: one lantern per player per post.
build22 = [
  "fill 84 185 1007 91 186 1008 minecraft:copper_block",
  "fill 85 185 1007 85 186 1008 minecraft:waxed_cut_copper",
  "fill 88 185 1007 88 186 1008 minecraft:waxed_cut_copper",
  "fill 83 177 1007 84 186 1008 minecraft:copper_block",
  "fill 83 177 1007 84 177 1008 minecraft:waxed_copper_grate",
  "fill 81 136 1005 86 136 1005 minecraft:waxed_cut_copper",
  "fill 81 136 1010 86 136 1010 minecraft:waxed_cut_copper",
  "fill 81 136 1006 81 136 1009 minecraft:waxed_cut_copper",
  "fill 86 136 1006 86 136 1009 minecraft:waxed_cut_copper",
  "setblock 79 136 1010 minecraft:polished_deepslate",
  'setblock 78 136 1010 minecraft:oak_sign[rotation=4]{front_text:{messages:["OPEN THE","GREAT VALVE","",""]}}',
  # lantern post by the ruin
  "fill 66 -45 43 66 -44 43 minecraft:dark_oak_fence",
  "setblock 66 -43 43 minecraft:lantern[hanging=false]",
  "setblock 65 -45 43 minecraft:polished_deepslate",
  "setblock 65 -44 43 minecraft:stone_button[face=floor]",
  'setblock 65 -45 44 minecraft:oak_sign[rotation=4]{front_text:{messages:["MINER\'S LAMPS","take one","",""]}}',
  # lantern post by the drop pool
  "fill 67 -46 90 67 -45 90 minecraft:dark_oak_fence",
  "setblock 67 -44 90 minecraft:lantern[hanging=false]",
  "setblock 66 -46 90 minecraft:polished_deepslate",
  "setblock 66 -45 90 minecraft:stone_button[face=floor]",
  'setblock 66 -46 91 minecraft:oak_sign[rotation=4]{front_text:{messages:["MINER\'S LAMPS","take one","",""]}}',
]
(FN/"build22.mcfunction").write_text("\n".join(build22) + "\n")

# v23 — the finale and the last paths (2026-10-06). Ghost Keel: iron
# plinths for the finale's beacons, a bell post outside the well house
# (its button rings the bell and starts story:final_*), and a KEEL LIFT
# home. The Oasis: a CONDUIT LIFT down into the water main beside the
# riser, with its return pad in the riser shaft. Pads: transit pack.
build23 = [
  "fill 532 64 276 534 64 278 minecraft:iron_block",
  "fill 558 64 276 560 64 278 minecraft:iron_block",
  "fill 556 64 283 558 64 285 minecraft:iron_block",
  "fill 530 64 289 532 64 291 minecraft:iron_block",
  "setblock 549 65 285 minecraft:polished_deepslate",
  "setblock 549 66 285 minecraft:stone_button[face=floor]",
  "setblock 549 65 286 minecraft:bell[attachment=floor,facing=west]",
  'setblock 550 65 284 minecraft:oak_sign[rotation=4]{front_text:{messages:["","RING","THE BELL",""]}}',
  "fill 539 64 283 540 64 284 minecraft:waxed_copper_grate",
  "setblock 538 65 285 minecraft:lantern[hanging=false] keep",
  'setblock 541 65 285 minecraft:oak_sign[rotation=0]{front_text:{messages:["KEEL LIFT","back to","Keel",""]}}',
  "fill 88 135 1012 89 135 1013 minecraft:waxed_copper_grate",
  'setblock 90 136 1012 minecraft:oak_sign[rotation=12]{front_text:{messages:["CONDUIT LIFT","down to","the water main",""]}}',
  'setblock 82 25 1007 minecraft:oak_sign[rotation=8]{front_text:{messages:["","UP TO","THE OASIS",""]}}',
  "setblock 82 24 1006 minecraft:waxed_copper_grate",
]
(FN/"build23.mcfunction").write_text("\n".join(build23) + "\n")

