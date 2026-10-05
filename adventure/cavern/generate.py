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
    build.append(f"fill -71 {y} -71 -69 {y} -69 minecraft:amethyst_block")
    if (y + 40) % 6 == 3:
        for (fx, fz) in ((-72,-70),(-68,-70),(-70,-72),(-70,-68)):
            build.append(f"setblock {fx} {y} {fz} minecraft:pearlescent_froglight")
build.append("fill -71 -13 -71 -69 -13 -69 minecraft:budding_amethyst")
for (ax, az) in ((-71,-70),(-69,-70),(-70,-71),(-70,-69)):
    build.append(f"setblock {ax} -12 {az} minecraft:amethyst_cluster")

# --- crystal spires in the garden -------------------------------------
spires = [(-60,-30,11),(-30,-28,9),(-55,2,13),(-33,-2,8),(-45,-14,16),(-64,-8,7)]
for (sx, sz, h) in spires:
    cf = ceil_floor(*GARDEN, sx, sz)
    if not cf: continue
    fy = cf[1]
    build.append(f"fill {sx-1} {fy} {sz-1} {sx+1} {fy+h} {sz+1} minecraft:amethyst_block")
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
