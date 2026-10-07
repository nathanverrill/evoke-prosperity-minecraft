"""KEEL FUEL WORKS: the old factory on the train-station lot (cavern:build28).

Replaces the retired train station, its command blocks and admin chests,
and the cobble-lidded hollow beside it, on the keelnorth lot (x -186..-126,
z 85..128; yawp keelnorth covers it from y 48). Everything stays above
y 55: the Site 6 cart line runs under the lot at y 32 and below.

Layout:
- South Hall (gate faces town): presses, a gantry crane, a conveyor, a
  catwalk (vault behind barrels), stairs down to a pump cellar (vault).
- North Hall: three boilers (vault inside one, through a gap at its back),
  pipes over to the tank. A covered passage joins the halls.
- The tank: 37 across, walls to y 100 under a shallow dome. The only way
  in is a 1-wide tunnel from the South Hall that runs along the outside
  and turns into the tank at the end; a dead-end spur off it holds a vault.
- Two chimneys with campfire smoke, visible from town.
Vaults: emerald key, once per player (story:keel_vault).
"""
import math, pathlib, random
random.seed(4421)
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "server/datapacks/cavern/data/cavern/function/build28.mcfunction"
FX0, FX1, FZ0, FZ1 = -186, -126, 85, 128
C = []
def fill(x0, y0, z0, x1, y1, z1, b, mode=""):
    C.append(f"fill {x0} {y0} {z0} {x1} {y1} {z1} minecraft:{b}{(' ' + mode) if mode else ''}")
def setb(x, y, z, b): C.append(f"setblock {x} {y} {z} minecraft:{b}")
VAULT = 'vault[facing={f}]{{config:{{key_item:{{id:"minecraft:emerald",count:1}},loot_table:"story:keel_vault"}}}}'
vaults = []

# --- clear the lot, solid foundation, yard ground -------------------------------
for y0, y1 in ((65, 76), (77, 88), (89, 100), (101, 112)):
    fill(FX0, y0, FZ0, FX1, y1, FZ1, "air")
fill(FX0, 55, FZ0, FX1, 63, FZ1, "stone")
fill(FX0, 64, FZ0, FX1, 64, FZ1, "coarse_dirt")
for _ in range(90):
    x, z = random.randint(FX0, FX1), random.randint(FZ0, FZ1)
    setb(x, 64, z, random.choice(("gravel", "packed_mud", "tuff")))

# --- the tank ----------------------------------------------------------------------
TX, TZ, R = -165, 106, 18
def d(x, z): return math.hypot(x - TX, z - TZ)
cells = [(x, z) for x in range(TX - R - 1, TX + R + 2) for z in range(TZ - R - 1, TZ + R + 2)]
shell = [(x, z) for x, z in cells if R - 1.5 <= d(x, z) < R + 0.5]
inner = [(x, z) for x, z in cells if d(x, z) < R - 1.5]
for x, z in shell:
    fill(x, 64, z, x, 100, z, "light_gray_concrete")
    for y in (70, 76, 82, 88, 94, 100):
        setb(x, y, z, "smooth_stone")
    setb(x, 64, z, "polished_deepslate"); setb(x, 65, z, "polished_deepslate")
for k in range(12):                                     # ribs
    a = k * math.pi / 6
    x, z = round(TX + (R - 0.2) * math.cos(a)), round(TZ + (R - 0.2) * math.sin(a))
    fill(x, 66, z, x, 99, z, "iron_block")
for _ in range(26):                                      # rust streaks
    x, z = random.choice(shell); y = random.randint(68, 96)
    fill(x, y - random.randint(2, 7), z, x, y, z, random.choice(("waxed_weathered_copper", "waxed_oxidized_copper", "waxed_exposed_copper")), "replace minecraft:light_gray_concrete")
# dome: shallow, 7 layers; each layer is hollow only under the next one's
# ring, so the roof has no gaps between rings for anyone walking on it
RO = [R * math.sqrt(max(0.0, 1 - ((i + 1) / 7.5) ** 2)) for i in range(7)]
def dome(C_):
    for i in range(7):
        y = 101 + i
        for z in range(TZ - R, TZ + R + 1):
            xs = [x for x in range(TX - R, TX + R + 1) if d(x, z) < RO[i] + 0.5]
            if xs: C_.append(f"fill {min(xs)} {y} {z} {max(xs)} {y} {z} minecraft:{'light_gray_concrete' if i % 3 else 'smooth_stone'}")
            xa = [x for x in range(TX - R, TX + R + 1) if i < 6 and d(x, z) < RO[i + 1] - 1.5]
            if xa: C_.append(f"fill {min(xa)} {y} {z} {max(xa)} {y} {z} minecraft:air")
dome(C)
# interior: dry floor, rings, a drain at the centre
for z in range(TZ - R, TZ + R + 1):
    xs = [x for x, zz in inner if zz == z]
    if not xs: continue
    fill(min(xs), 65, z, max(xs), 100, z, "air")
    fill(min(xs), 64, z, max(xs), 64, z, "polished_deepslate")
for x, z in inner:
    if abs(d(x, z) - 6) < 0.5 or abs(d(x, z) - 12) < 0.5: setb(x, 64, z, "smooth_stone")
fill(TX - 1, 64, TZ - 1, TX + 1, 64, TZ + 1, "waxed_copper_grate")
for k in range(12):                                      # wall lights, two rings
    a = k * math.pi / 6 + math.pi / 12
    x, z = round(TX + (R - 1.6) * math.cos(a)), round(TZ + (R - 1.6) * math.sin(a))
    for y in (72, 88):
        setb(x, y, z, "sea_lantern")
for k in range(8):                                       # lanterns hung from the dome
    a = k * math.pi / 4
    x, z = round(TX + 9 * math.cos(a)), round(TZ + 9 * math.sin(a))
    fill(x, 93, z, x, 104, z, "iron_chain")
    setb(x, 92, z, "lantern[hanging=true]")
fill(TX, 85, TZ, TX, 106, TZ, "iron_chain")
setb(TX, 84, TZ, "lantern[hanging=true]")

# --- halls -------------------------------------------------------------------------
HX0, HX1 = -144, -127
def hall(z0, z1):
    fill(HX0, 64, z0, HX1, 80, z1, "bricks", "hollow")
    fill(HX0 + 1, 64, z0 + 1, HX1 - 1, 64, z1 - 1, "polished_andesite")
    fill(HX0, 80, z0, HX1, 80, z1, "waxed_weathered_cut_copper")
    for z in range(z0 + 2, z1 - 1, 4):                   # skylights
        fill(HX0 + 2, 80, z, HX1 - 2, 80, z, "glass")
    for x in (HX0, HX1):
        for z in range(z0 + 2, z1 - 1, 4):
            fill(x, 73, z, x, 77, z + 1, "glass_pane" if random.random() > .25 else "tinted_glass")
    for z in (z0, z1):
        for x in range(HX0 + 2, HX1 - 1, 4):
            fill(x, 73, z, x + 1, 77, z, "glass_pane" if random.random() > .25 else "tinted_glass")
    for y in (70, 79):                                    # trim
        fill(HX0, y, z0, HX1, y, z1, "waxed_oxidized_cut_copper", "outline")
    for _ in range(40):                                   # grime
        x = random.choice((HX0, HX1)); z = random.randint(z0, z1); y = random.randint(65, 78)
        C.append(f"fill {x} {y} {z} {x} {y} {z} minecraft:{random.choice(('mud_bricks', 'packed_mud', 'brown_terracotta'))} replace minecraft:bricks")
    for x in range(HX0 + 3, HX1 - 1, 5):                  # hanging lights
        for z in range(z0 + 3, z1 - 1, 6):
            fill(x, 75, z, x, 79, z, "iron_chain"); setb(x, 74, z, "lantern[hanging=true]")
hall(110, 127)          # South Hall
hall(86, 104)           # North Hall
# covered passage between the halls
fill(-140, 64, 104, -131, 69, 110, "bricks", "hollow")
fill(-139, 64, 105, -132, 64, 109, "polished_andesite")
fill(-136, 65, 104, -135, 67, 110, "air")
fill(-139, 65, 105, -132, 68, 109, "air")
setb(-136, 68, 107, "lantern[hanging=false]") if False else None
setb(-135, 68, 107, "lantern[hanging=true]")
setb(-136, 69, 107, "bricks")

# South Hall: gate, presses, crane, conveyor, catwalk, cellar
fill(-137, 65, 127, -134, 68, 127, "air")                 # the gate, facing town
fill(-138, 69, 127, -133, 69, 127, "waxed_oxidized_cut_copper")
setb(-136, 70, 128, 'oak_wall_sign[facing=south]{front_text:{messages:["KEEL","FUEL WORKS","closed",""]}}')
setb(-135, 70, 128, 'oak_wall_sign[facing=south]{front_text:{messages:["","since","the merger",""]}}')
for x in (-141, -138):                                     # presses
    for z in (116, 121):
        fill(x, 65, z, x + 1, 66, z + 1, "smooth_stone")
        fill(x, 67, z, x + 1, 68, z + 1, "piston[facing=down]")
        fill(x, 69, z, x + 1, 69, z + 1, "iron_block")
fill(-142, 65, 125, -142, 65, 125, "anvil"); setb(-139, 65, 125, "grindstone[face=floor,facing=north]")
setb(-131, 65, 125, "blast_furnace[facing=south]"); setb(-130, 65, 125, "blast_furnace[facing=south]")
fill(-143, 77, 118, -128, 77, 119, "iron_block")          # gantry crane
fill(-135, 71, 118, -135, 76, 118, "iron_chain"); setb(-135, 70, 118, "tripwire_hook[facing=north]")
fill(-143, 64, 119, -129, 64, 119, "smooth_stone")        # conveyor
fill(-143, 65, 119, -129, 65, 119, "rail[shape=east_west]")
# catwalk along the north wall, ladder up at the east end; a vault behind barrels at the west end
fill(-143, 71, 111, -128, 71, 113, "spruce_slab[type=top]")
fill(-128, 65, 114, -128, 71, 114, "air")
fill(-128, 65, 115, -128, 72, 115, "bricks")
fill(-128, 65, 114, -128, 72, 114, "ladder[facing=north]")
fill(-128, 64, 115, -128, 64, 115, "polished_andesite")
fill(-142, 72, 113, -142, 73, 113, "barrel[facing=up]")
fill(-141, 72, 113, -141, 72, 113, "barrel[facing=up]")
setb(-143, 72, 113, VAULT.format(f="north")); vaults.append(((-143, 72, 113), "catwalk, behind the barrels"))
# pump cellar: stairs down at the east end, vault at the far west end
fill(-142, 57, 112, -129, 61, 126, "stone")
fill(-141, 58, 113, -130, 60, 125, "air")
fill(-141, 57, 113, -130, 57, 125, "polished_deepslate")
for i in range(6):                                          # 2-wide stair, z 121 (top) -> z 116 (bottom)
    y = 63 - i; z = 121 - i
    fill(-130, y, z, -129, y, z, "stone_brick_stairs[facing=south]")
    fill(-130, y + 1, z, -129, 66, z, "air")
fill(-130, 58, 115, -129, 60, 115, "air"); fill(-130, 57, 115, -129, 57, 115, "polished_deepslate")
fill(-131, 64, 122, -128, 64, 122, "polished_andesite")
fill(-131, 63, 116, -131, 63, 121, "stone_bricks"); fill(-128, 63, 116, -128, 63, 121, "stone_bricks")
fill(-131, 65, 116, -131, 65, 121, "iron_bars"); fill(-128, 65, 116, -128, 65, 121, "iron_bars")
for x in (-138, -134):
    fill(x, 58, 113, x, 60, 113, "waxed_copper_block"); fill(x, 61, 113, x, 61, 125, "waxed_exposed_cut_copper")
setb(-136, 58, 124, "lantern"); setb(-140, 58, 116, "lantern")
fill(-142, 58, 118, -142, 60, 120, "air"); fill(-143, 57, 117, -143, 61, 121, "stone")
setb(-142, 58, 119, VAULT.format(f="east")); vaults.append(((-142, 58, 119), "pump cellar, far end"))

# North Hall: three boilers; one has a gap at its back and a vault inside
for bx in (-140, -135, -130):
    bz = 96
    for x in range(bx - 2, bx + 3):
        for z in range(bz - 2, bz + 3):
            if math.hypot(x - bx, z - bz) <= 2.6:
                fill(x, 65, z, x, 75, z, "waxed_copper_block" if (x + z) % 3 else "iron_block")
    fill(bx, 76, bz, bx, 79, bz, "waxed_copper_block")
    fill(bx, 78, bz, bx, 78, 104, "waxed_exposed_copper")
fill(-141, 65, 95, -139, 72, 97, "air")                    # boiler -140 hollow
fill(-140, 65, 93, -140, 66, 94, "air")                    # the gap, at its back (north)
setb(-140, 65, 97, VAULT.format(f="north")); vaults.append(((-140, 65, 97), "inside the west boiler, through the gap at its back"))
fill(-140, 68, 96, -140, 72, 96, "iron_chain"); setb(-140, 67, 96, "lantern[hanging=true]")
# pipes from the halls to the tank, over the tunnel
for z in (92, 100, 116):
    fill(-147, 78, z, -145, 78, z, "waxed_weathered_copper")
fill(-147, 78, 116, -144, 78, 116, "waxed_weathered_copper")

# --- the tunnel: South Hall -> along the tank -> turn left -> the tank ---------------
fill(-146, 64, 104, -145, 68, 126, "deepslate_tiles")
fill(-145, 65, 107, -145, 66, 124, "air")                   # the long straight, north
fill(-144, 65, 124, -144, 66, 124, "air")                   # door from the South Hall
fill(-146, 65, 106, -145, 66, 106, "air")                   # the corner, then west
fill(-145, 65, 106, -145, 66, 106, "air")
fill(-147, 65, 106, -148, 66, 106, "air")                   # through the tank wall
fill(-147, 64, 106, -148, 64, 106, "polished_deepslate")
for z in (121, 113):
    setb(-145, 66, z, "soul_wall_torch[facing=east]")
# a dead-end spur off the tunnel, with a vault
fill(-149, 64, 113, -146, 67, 117, "deepslate_tiles", "replace minecraft:air")
fill(-149, 64, 113, -146, 67, 117, "deepslate_tiles", "replace minecraft:coarse_dirt")
fill(-147, 65, 115, -146, 66, 115, "air")
setb(-148, 65, 115, VAULT.format(f="east")); vaults.append(((-148, 65, 115), "dead-end spur off the tank tunnel"))

# --- tidy: anything the clearing knocked loose drops as items; remove them
C.append("kill @e[type=minecraft:item,x=-210,y=40,z=20,dx=100,dy=90,dz=120]")

# --- chimneys ------------------------------------------------------------------------
for cx in (-141, -131):
    fill(cx - 1, 81, 88, cx + 1, 108, 90, "bricks")
    fill(cx - 1, 96, 88, cx + 1, 96, 90, "waxed_oxidized_cut_copper")
    setb(cx, 108, 89, "hay_block"); setb(cx, 109, 89, "campfire[lit=true]")

# --- the old train line: a fake tunnel painted black, and the track bed ------------
# The station's train "left" through a stone-brick portal into the hill
# north of the lot, its inside lined with black concrete so it read as an
# endless tunnel. Fill it back into the hillside; clear the track to ground.
MANMADE = ("stone_bricks", "stone_brick_stairs", "stone_brick_slab", "black_concrete", "glowstone",
           "oak_trapdoor", "spruce_log", "stone_slab", "soul_sand", "cobblestone_slab")
for x in range(-163, -141):
    for z in range(34, 53):
        taper = max(0.0, abs(x + 152.5) - 5) * 1.3
        h = round(64 + (53 - z) * 1.1 - taper)
        if h >= 64:
            fill(x, 64, z, x, min(h, 84), z, "terracotta")
            setb(x, min(h, 84), z, random.choice(("coarse_dirt", "terracotta", "orange_terracotta", "brown_terracotta")))
        for m in MANMADE:
            C.append(f"fill {x} {max(h, 64) + 1} {z} {x} 90 {z} minecraft:air replace minecraft:{m}")
fill(-160, 65, 52, -146, 76, 84, "air")
fill(-160, 64, 52, -146, 64, 84, "coarse_dirt")
for _ in range(40):
    x, z = random.randint(-160, -146), random.randint(52, 84)
    setb(x, 64, z, random.choice(("gravel", "dead_bush", "coarse_dirt")) if False else random.choice(("gravel", "packed_mud", "coarse_dirt")))

# === v29: the climb. Catwalk door -> balcony -> jump -> stair around the tank -> dome -> top ===
C29 = ["# v29: Keel Fuel Works climb, dome fix, strays (adventure/works/generate.py)"]
def s29(x, y, z, b): C29.append(f"setblock {x} {y} {z} minecraft:{b}")
def f29(x0, y0, z0, x1, y1, z1, b, mode=""): C29.append(f"fill {x0} {y0} {z0} {x1} {y1} {z1} minecraft:{b}{(' ' + mode) if mode else ''}")
# strays found by the sweep
for x, y, z in ((-194, 83, 140), (-191, 83, 140), (-114, 69, 40)): s29(x, y, z, "air")
f29(-128, 65, 115, -128, 72, 115, "bricks")
f29(-140, 68, 96, -140, 72, 96, "iron_chain")
# the catwalk vault moves one block to free the way to the door; still behind barrels
s29(-143, 72, 111, "air"); f29(-142, 72, 112, -142, 73, 112, "air")
f29(-142, 72, 113, -142, 73, 113, "barrel[facing=up]"); s29(-141, 72, 113, "barrel[facing=up]")
C29.append(f"setblock -143 72 113 minecraft:{VAULT.format(f='north')}")
# dome rebuilt without ring gaps; the hanging chains put back
dome(C29)
for k in range(8):
    a = k * math.pi / 4
    x, z = round(TX + 9 * math.cos(a)), round(TZ + 9 * math.sin(a))
    f29(x, 93, z, x, 104, z, "iron_chain", "replace minecraft:air")
f29(TX, 85, TZ, TX, 106, TZ, "iron_chain", "replace minecraft:air")
# door from the catwalk's west end, a balcony outside it
f29(-144, 72, 111, -144, 73, 111, "air")
f29(-145, 71, 111, -145, 71, 112, "spruce_slab[type=top]")
f29(-146, 72, 111, -146, 73, 112, "iron_bars"); f29(-145, 72, 113, -145, 73, 113, "iron_bars")
# the stair: one turn, 2 wide against the tank wall, rising y 72 -> 102 in half steps
TH0, WIN = 0.16, 0.30                      # start angle (just north of the balcony), the gap's width
PMAX = 2 * math.pi - WIN
def prog(x, z):
    th = math.atan2(z - TZ, x - TX)
    return (TH0 - th) % (2 * math.pi)
def S(p): return 144 + int(p / PMAX * 60)  # surface height in half blocks
band = [(x, z) for x in range(TX - 22, TX + 23) for z in range(TZ - 22, TZ + 23) if 18.5 <= d(x, z) < 20.5 and prog(x, z) <= PMAX]
rail = [(x, z) for x in range(TX - 22, TX + 23) for z in range(TZ - 22, TZ + 23) if 20.5 <= d(x, z) < 21.5 and prog(x, z) <= PMAX]
for x, z in band:
    s = S(prog(x, z))
    if s % 2 == 0: s29(x, s // 2 - 1, z, "smooth_stone")
    else: s29(x, (s - 1) // 2, z, "smooth_stone_slab[type=bottom]")
    f29(x, (s + 1) // 2, z, x, (s + 1) // 2 + 2, z, "air")
for x, z in rail:
    s = S(prog(x, z)); fy = s // 2
    f29(x, fy, z, x, fy + 1, z, "iron_bars", "keep")
for k in range(0, 360, 20):               # brackets under the outer edge
    a = TH0 - math.radians(k)
    x, z = round(TX + 20 * math.cos(a)), round(TZ + 20 * math.sin(a))
    if prog(x, z) <= PMAX:
        s = S(prog(x, z)); top = (s // 2 - 2) if s % 2 == 0 else ((s - 1) // 2 - 1)
        f29(x, top - 1, z, x, top, z, "iron_chain", "keep")
# up the dome: a stepped walkway from the stair's top inward to the summit
def top_at(dd):
    h = 101 if dd < 18.5 else 0
    for i in range(7):
        if dd < RO[i] + 0.5: h = 102 + i
    return h
TH1 = TH0 + WIN + 0.02
path = []
for k in range(0, 40):
    dd = 19.5 - k * 0.5
    if dd < 4: break
    c = (round(TX + dd * math.cos(TH1)), round(TZ + dd * math.sin(TH1)))
    if path and abs(c[0] - path[-1][0]) + abs(c[1] - path[-1][1]) == 2: path.append((c[0], path[-1][1]))
    if not path or c != path[-1]: path.append(c)
need = [max(top_at(d(x, z)), 102) for x, z in path]
w = need[:]
for k in range(len(w) - 2, -1, -1): w[k] = max(w[k], w[k + 1] - 1)
for k in range(1, len(w)): w[k] = max(w[k], w[k - 1])
for k, (x, z) in enumerate(path):
    base = top_at(d(x, z))
    if w[k] - 1 > base - 1 or base == 0:
        f29(x, max(base, 101), z, x, w[k] - 1, z, "polished_andesite")
    if k and w[k] > w[k - 1]:
        dx, dz = x - path[k - 1][0], z - path[k - 1][1]
        face = {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[(dx, dz)]
        s29(x, w[k] - 1, z, f"polished_andesite_stairs[facing={face}]")
    f29(x, w[k], z, x, w[k] + 2, z, "air")
# the summit: a vault of its own, a bell, a bench facing Keel, a weathervane
s29(TX, 108, TZ, 'vault[facing=east]{config:{key_item:{id:"minecraft:emerald",count:1},loot_table:"story:tank_top"}}')
s29(TX + 2, 108, TZ + 2, "bell[attachment=floor,facing=east]")
f29(TX - 1, 108, TZ + 4, TX + 1, 108, TZ + 4, "spruce_stairs[facing=north]")
s29(TX - 2, 108, TZ - 2, "lightning_rod"); s29(TX - 2, 109, TZ - 2, "lightning_rod")
C29.append("kill @e[type=minecraft:item,x=-210,y=40,z=20,dx=100,dy=90,dz=120]")
(ROOT / "server/datapacks/cavern/data/cavern/function/build31.mcfunction").write_text(
    "# v31: the South Hall catwalk without its railing (adventure/works/generate.py)\n"
    "fill -143 72 114 -129 72 114 minecraft:air replace minecraft:iron_bars\n"
    "# a pocket between the tank wall and the tunnel, under the balcony: filled to the tunnel roof\n"
    "fill -147 65 111 -147 68 112 minecraft:deepslate_tiles replace minecraft:air\n")
(ROOT / "server/datapacks/cavern/data/cavern/function/build29.mcfunction").write_text("\n".join(C29) + "\n")
print("build29:", len(C29), "commands; stair cells", len(band), "rail", len(rail), "dome path", list(zip(path, w)))

OUT.write_text("# v28: KEEL FUEL WORKS (adventure/works/generate.py)\n" + "\n".join(C) + "\n")
print("build28:", len(C), "commands; vaults:", vaults)
