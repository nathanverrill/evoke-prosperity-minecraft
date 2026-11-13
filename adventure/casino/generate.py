"""THE LAST CHANCE: Keel's closed casino, an exterior-only landmark.

Writes cavern:build24 (the building, run once) and story:casino/flicker
(a few marquee bulbs blink while someone is near). The building is solid
all the way through: there is no interior to reach, and the yawp region
`casino` covers it from bedrock to sky. The bouncer and his trades are
npc_talk's (lines.json, "bouncer").

Lot: open soul-soil ground at Keel's south-west edge, chosen after a
survey (no structures, nothing underground, walkable from spawn). The
front faces north, toward the town.
"""
import pathlib, random

random.seed(4418)
ROOT = pathlib.Path(__file__).resolve().parents[2]
BUILD = ROOT / "server/datapacks/cavern/data/cavern/function/build24.mcfunction"
FLICK = ROOT / "server/datapacks/story/data/story/function/casino/flicker.mcfunction"

X0, X1 = -82, -54          # facade x span; centre x -68
ZF, ZB = 241, 255          # front face, back face
Y0, YT = 65, 80            # ground floor, roofline
C = []

def fill(a, b, block, mode=""):
    C.append(f"fill {a[0]} {a[1]} {a[2]} {b[0]} {b[1]} {b[2]} minecraft:{block}{(' ' + mode) if mode else ''}")
def setb(x, y, z, block):
    C.append(f"setblock {x} {y} {z} minecraft:{block}")
def mx(x):
    """Front faces north: a viewer in town has east on their left, so text runs from +x to -x."""
    return -136 - x

BULB_ON, BULB_OFF = "waxed_copper_bulb[lit=true]", "waxed_copper_bulb[lit=false]"
marquee = []      # every marquee bulb, so the flicker can pick from them

# ground: foundation, a checkerboard forecourt, room to stand
fill((X0 - 1, 58, 228), (X1 + 1, 63, ZB + 1), "stone")
fill((X0 - 1, 65, 228), (X1 + 1, 72, ZF - 1), "air")
for x in range(-78, -57):
    for z in range(229, ZF):
        setb(x, 64, z, "polished_blackstone" if (x + z) % 2 else "smooth_quartz")
fill((-70, 64, 229), (-70, 64, ZF - 1), "gold_block")
fill((-66, 64, 229), (-66, 64, ZF - 1), "gold_block")
fill((-69, 65, 229), (-67, 65, ZF - 1), "red_carpet")

# the block: solid red through and through, then the skin
fill((X0, Y0, ZF), (X1, YT, ZB), "red_concrete")
fill((X0, Y0, ZF), (X1, Y0, ZB), "polished_blackstone", "outline")
fill((X0, 70, ZF), (X1, 70, ZB), "gold_block", "outline")
fill((X0, 78, ZF), (X1, 78, ZB), "gold_block", "outline")
fill((X0, YT, ZF), (X1, YT, ZB), "polished_blackstone")
for x in (X0, X0 + 4, -74, -62, X1 - 4, X1):
    fill((x, Y0, ZF), (x, 79, ZF), "quartz_pillar")
for x in (X0, X1):
    fill((x, Y0, ZB), (x, 79, ZB), "quartz_pillar")
fill((X0, 79, ZF - 1), (X1, 79, ZF - 1), "gold_block")              # cornice overhang

# roofline marquee: bulbs between gold, a few long dead
for i, x in enumerate(range(X0, X1 + 1)):
    lit = random.random() > 0.15
    b = BULB_ON if lit else BULB_OFF
    if i % 2 == 0:
        setb(x, 80, ZF - 1, b); marquee.append((x, 80, ZF - 1))
    else:
        setb(x, 80, ZF - 1, "gold_block")

# windows: upper row dark glass in gold, two boarded; lower row boarded
for xs in ((-81, -79), (-77, -75), (-61, -59), (-57, -55)):
    fill((xs[0], 71, ZF), (xs[1], 76, ZF), "gold_block")
    boarded = xs[0] in (-77, -57)
    fill((xs[0], 72, ZF), (xs[1], 75, ZF), "dark_oak_planks" if boarded else "black_stained_glass")
    if boarded:
        fill((xs[0], 73, ZF), (xs[1], 73, ZF), "stripped_dark_oak_log[axis=x]")
    else:
        setb(xs[1], 75, ZF, "tinted_glass")                         # a cracked pane
for xs in ((-81, -79), (-57, -55)):
    fill((xs[0], 66, ZF), (xs[1], 68, ZF), "spruce_planks")
    fill((xs[0], 67, ZF), (xs[1], 67, ZF), "stripped_spruce_log[axis=x]")

# 777 over the doors, ringed with bulbs
SEVEN = ["###", "..#", ".#.", ".#.", ".#."]
for k, x0 in enumerate((-73, -69, -65)):
    for r, row in enumerate(SEVEN):
        for c, ch in enumerate(row):
            if ch == "#":
                setb(mx(x0 + c), 76 - r, ZF - 1, "gold_block" if (k, r) != (2, 0) else "yellow_terracotta")
for x in range(-73, -62, 2):
    setb(x, 77, ZF - 1, BULB_ON); marquee.append((x, 77, ZF - 1))

# the doors: iron, flush, solid wall behind
for x in (-69, -68, -67):
    setb(x, 65, ZF, f"iron_door[facing=north,half=lower,hinge={'left' if x < -68 else 'right'}]")
    setb(x, 66, ZF, f"iron_door[facing=north,half=upper,hinge={'left' if x < -68 else 'right'}]")
fill((-70, 67, ZF), (-66, 67, ZF), "gold_block")
setb(-68, 67, ZF - 1, 'oak_wall_sign[facing=north]{front_text:{messages:["CLOSED","by order of","management",""]}}')

# canopy: striped, gold-edged, bulbs underneath, quartz posts
for x in range(-74, -61):
    for z in range(236, ZF):
        setb(x, 70, z, "red_concrete" if x % 2 else "white_concrete")
fill((-74, 70, 236), (-62, 70, 236), "gold_block")
for x in range(-73, -62, 2):
    setb(x, 69, 236, BULB_ON); marquee.append((x, 69, 236))
setb(-71, 69, 236, BULB_OFF)                                        # a dead one
for x in (-74, -62):
    fill((x, 65, 236), (x, 69, 236), "quartz_pillar")
setb(-73, 69, 240, "cobweb"); setb(-63, 69, 237, "cobweb")

# peeling poster
setb(-80, 66, ZF - 1, 'oak_wall_sign[facing=north]{front_text:{color:"gray",messages:["TONIGHT ONLY","DOUBLE","OR NOTHING",""]}}')

# wear: stains and faded trim
for _ in range(14):
    x, y = random.randint(X0 + 1, X1 - 1), random.randint(66, 77)
    C.append(f"fill {x} {y} {ZF} {x} {y} {ZF} minecraft:red_terracotta replace minecraft:red_concrete")
for _ in range(6):
    x, y = random.randint(X0, X1), random.choice((70, 78))
    C.append(f"fill {x} {y} {ZF} {x} {y} {ZF} minecraft:yellow_terracotta replace minecraft:gold_block")

# corner columns on the roof: gold, a lantern, a spike of light
for x in (X0, X1):
    fill((x, 81, ZF), (x, 85, ZF), "gold_block")
    setb(x, 86, ZF, "sea_lantern"); setb(x, 87, ZF, "end_rod[facing=up]")

# the sign: a black board on the roof, glowing letters, a bulb frame
FONT = {
 "T": ["###", ".#.", ".#.", ".#.", ".#."], "H": ["#.#", "#.#", "###", "#.#", "#.#"],
 "E": ["###", "#..", "##.", "#..", "###"], "L": ["#..", "#..", "#..", "#..", "###"],
 "A": [".#.", "#.#", "###", "#.#", "#.#"], "S": ["###", "#..", "###", "..#", "###"],
 "C": ["###", "#..", "#..", "#..", "###"], "N": ["#.#", "###", "###", "#.#", "#.#"],
}
BZ = 246
fill((-81, 81, BZ), (-55, 104, BZ), "black_concrete")
fill((-81, 81, BZ + 1), (-55, 104, BZ + 1), "polished_blackstone")
for i, x in enumerate(range(-81, -54)):
    for y in (81, 104):
        b = BULB_ON if (i % 2 == 0 and random.random() > 0.12) else ("gold_block" if i % 2 else BULB_OFF)
        setb(x, y, BZ - 1, b)
        if "bulb" in b: marquee.append((x, y, BZ - 1))
for y in range(82, 104):
    for x in (-81, -55):
        b = BULB_ON if y % 2 == 0 else "gold_block"
        setb(x, y, BZ - 1, b)
        if y % 2 == 0: marquee.append((x, y, BZ - 1))
dead = {("CHANCE", 2, 1), ("CHANCE", 2, 3), ("LAST", 3, 0)}      # (word, letter, row): burned out
def word(text, y_top, lit, dim):
    w = len(text) * 4 - 1
    x0 = -68 - w // 2
    for i, ch in enumerate(text):
        for r, row in enumerate(FONT[ch]):
            for c, cell in enumerate(row):
                if cell == "#":
                    b = dim if (text, i, r) in dead else lit
                    setb(mx(x0 + i * 4 + c), y_top - r, BZ - 1, b)
word("THE", 101, "ochre_froglight", "yellow_terracotta")
word("LAST", 94, "ochre_froglight", "yellow_terracotta")
word("CHANCE", 87, "pearlescent_froglight", "pink_terracotta")

# two giant dice flanking the forecourt (removed 2026-11-13, see below)
DIE = {1: [(1, 1)], 2: [(0, 0), (2, 2)], 3: [(0, 0), (1, 1), (2, 2)], 4: [(0, 0), (0, 2), (2, 0), (2, 2)],
       5: [(0, 0), (0, 2), (1, 1), (2, 0), (2, 2)], 6: [(0, 0), (1, 0), (2, 0), (0, 2), (1, 2), (2, 2)]}
def die(x0, z0, front, top, side, side_x):
    fill((x0, 65, z0), (x0 + 2, 67, z0 + 2), "white_concrete")
    for a, b in DIE[front]: setb(x0 + a, 65 + b, z0, "black_concrete")
    for a, b in DIE[top]:   setb(x0 + a, 67, z0 + b, "black_concrete")
    for a, b in DIE[side]:  setb(side_x, 65 + b, z0 + a, "black_concrete")
# The dice were removed on 2026-11-13 (cavern:build71); build24 as deployed still has them.
# die(-80, 231, 5, 1, 3, -80)
# die(-58, 231, 6, 2, 4, -56)

# a few bulbs that blink (story:casino/flicker), only while someone is near
random.shuffle(marquee)
flick = marquee[:8]
for x, y, z in flick:
    setb(x, y, z, BULB_ON)

GLYPHS = [c for c in C if c.startswith("setblock") and int(c.split()[3]) in (ZF - 1, BZ - 1)
          and any(m in c for m in ("froglight", "terracotta", "gold_block")) and (" 245 " in c and 82 <= int(c.split()[2]) <= 103 or " 240 " in c and 72 <= int(c.split()[2]) <= 76 and -73 <= int(c.split()[1]) <= -63)]
FIX = ["# v26: The Last Chance lettering mirrored to read from town (adventure/casino/generate.py)",
       f"fill -80 82 {BZ - 1} -56 103 {BZ - 1} minecraft:air",
       "fill -73 72 240 -63 76 240 minecraft:air"] + GLYPHS
(ROOT / "server/datapacks/cavern/data/cavern/function/build26.mcfunction").write_text("\n".join(FIX) + "\n")
BUILD.write_text("# v24: THE LAST CHANCE, Keel's closed casino (adventure/casino/generate.py)\n" + "\n".join(C) + "\n")
F = ["# a few marquee bulbs blink while someone is near the casino (called from story:tick)",
     "execute store result score #cas story_state run random value 1..48"]
for i, (x, y, z) in enumerate(flick):
    F.append(f"execute if score #cas story_state matches {i + 1} run setblock {x} {y} {z} minecraft:{BULB_OFF}")
    F.append(f"execute if score #cas story_state matches {i + 17} run setblock {x} {y} {z} minecraft:{BULB_ON}")
    F.append(f"execute if score #cas story_state matches {i + 25} run setblock {x} {y} {z} minecraft:{BULB_ON}")
FLICK.write_text("\n".join(F) + "\n")
print("build24:", len(C), "commands; flicker bulbs:", len(flick))
