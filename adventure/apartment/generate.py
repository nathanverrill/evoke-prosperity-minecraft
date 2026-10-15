"""Adrian's apartment, bigger and open (2026-10-15): writes cavern:build61 and cavern:build62.

- The bookshelf wall between the living room and Bi11bot's room loses its iron
  door, lever and inside button: a three-wide archway (x -97, z 231..233).
- The building grows from x -108..-92, z 228..236 (17 x 9) back into the yard
  to z 223 (17 x 14, about 55% more), in the same smooth and cut sandstone.
  The new back room holds a staircase (two wide, rising toward Bi11bot's end);
  two archways in the old back wall lead to it, one from each room.
- A second floor, y 70..73, over the whole footprint: Adrian's study, with
  windows, lanterns, bookshelves and a vault (build62) for a trial key.
- The roof moves up to y 74; the beacon (3x3 iron, yellow glass) moves onto it.

build62 is the study vault alone, so story:reset and the full reset can
re-place it (a vault forgets who it paid when re-placed).
Run with chunks [-7,13], [-7,14], [-6,13], [-6,14] force-loaded.
"""
import pathlib
OUT = pathlib.Path(__file__).resolve().parents[2] / "server/datapacks/cavern/data/cavern/function"
X0, X1, Z0, Z1 = -108, -92, 223, 236        # outer walls, new footprint
C = ["# v61: Adrian's apartment bigger and open: no bookshelf door, a back room with stairs, a second floor (Adrian's study), the beacon on the new roof (adventure/apartment/generate.py). Force-load chunks [-7,13] [-7,14] [-6,13] [-6,14] first."]
a = C.append
a("# the bookshelf wall: door, lever and button out, a three-wide archway")
a("fill -97 65 231 -97 67 233 minecraft:air")
a("setblock -96 67 232 minecraft:air")
a("setblock -98 66 231 minecraft:air")
a("# the old beacon and its base off the old roof")
for b in ("beacon", "yellow_stained_glass", "iron_block"):
    a(f"fill -103 70 229 -95 72 237 minecraft:air replace minecraft:{b}")
a("# the back room: clear the yard strip, ground, floor, walls")
a(f"fill {X0} 64 {Z0} {X1} 73 227 minecraft:air")
a(f"fill {X0} 63 {Z0} {X1} 63 227 minecraft:dirt replace #minecraft:replaceable")
a(f"fill {X0+1} 64 {Z0+1} {X1-1} 64 227 minecraft:spruce_planks")
a(f"fill {X0} 64 {Z0} {X1} 69 {Z0} minecraft:smooth_sandstone")
a(f"fill {X0} 64 {Z0} {X0} 69 227 minecraft:smooth_sandstone")
a(f"fill {X1} 64 {Z0} {X1} 69 227 minecraft:smooth_sandstone")
a(f"fill {X0} 64 {Z0} {X1} 64 {Z0} minecraft:cut_sandstone")
a(f"fill {X0} 69 {Z0} {X1} 69 {Z0} minecraft:cut_sandstone")
a("# archways in the old back wall: from the living room and from Bi11bot's room")
a("fill -95 65 228 -93 67 228 minecraft:air")
a("fill -104 65 228 -102 67 228 minecraft:air")
a("# the second floor: planks over both floors' ceilings")
a(f"fill {X0+1} 69 {Z0+1} {X1-1} 69 {Z1-1} minecraft:spruce_planks")
a("# the stairs: two wide along the back wall, rising toward Bi11bot's end; solid under each step")
for i, x in enumerate((-94, -95, -96, -97)):
    y = 65 + i
    if y > 65: a(f"fill {x} 65 224 {x} {y-1} 225 minecraft:spruce_planks")
    a(f"fill {x} {y} 224 {x} {y} 225 minecraft:spruce_stairs[facing=west]")
a("fill -97 69 224 -94 69 225 minecraft:air")   # open over all four steps: headroom the whole way up
a("# second floor walls, windows, the new roof")
a(f"fill {X0} 70 {Z0} {X1} 73 {Z0} minecraft:smooth_sandstone")
a(f"fill {X0} 70 {Z1} {X1} 73 {Z1} minecraft:smooth_sandstone")
a(f"fill {X0} 70 {Z0} {X0} 73 {Z1} minecraft:smooth_sandstone")
a(f"fill {X1} 70 {Z0} {X1} 73 {Z1} minecraft:smooth_sandstone")
a(f"fill {X0} 73 {Z0} {X1} 73 {Z0} minecraft:cut_sandstone")
a(f"fill {X0} 73 {Z1} {X1} 73 {Z1} minecraft:cut_sandstone")
a(f"fill {X0} 73 {Z0} {X0} 73 {Z1} minecraft:cut_sandstone")
a(f"fill {X1} 73 {Z0} {X1} 73 {Z1} minecraft:cut_sandstone")
for x in (-105, -104, -100, -99, -96, -95):
    a(f"fill {x} 71 {Z0} {x} 72 {Z0} minecraft:glass_pane")
    a(f"fill {x} 71 {Z1} {x} 72 {Z1} minecraft:glass_pane")
for z in (226, 227, 231, 232, 233):
    a(f"fill {X0} 71 {z} {X0} 72 {z} minecraft:glass_pane")
    a(f"fill {X1} 71 {z} {X1} 72 {z} minecraft:glass_pane")
a(f"fill {X0} 74 {Z0} {X1} 74 {Z1} minecraft:cut_sandstone")
a("# the beacon on the new roof: 3x3 iron, the beacon, yellow glass for a gold beam")
a("fill -101 75 229 -99 75 231 minecraft:iron_block")
a("setblock -100 76 230 minecraft:beacon")
a("setblock -100 77 230 minecraft:yellow_stained_glass")
a("# the study: a rail round the stairwell, a rug, lanterns, Adrian's books, his vault")
a("fill -97 70 226 -94 70 226 minecraft:spruce_fence")
a("fill -93 70 224 -93 70 225 minecraft:spruce_fence")
a(f"fill {X0+1} 70 227 {X1-1} 70 {Z1-1} minecraft:brown_carpet replace minecraft:air")
a("fill -107 70 224 -98 70 226 minecraft:brown_carpet replace minecraft:air")
for x, z in ((-104, 226), (-100, 226), (-104, 231), (-100, 231), (-96, 231), (-104, 234), (-96, 234)):
    a(f"setblock {x} 73 {z} minecraft:lantern[hanging=true]")
a("fill -107 70 229 -107 72 235 minecraft:bookshelf")
a("fill -93 70 229 -93 72 235 minecraft:bookshelf")
a("setblock -107 71 225 minecraft:oak_wall_sign[facing=east]{front_text:{messages:[\"\",\"ADRIAN'S\",\"STUDY\",\"\"]}}")
a("# the red bed from the living room, upstairs against the front wall")
a("fill -93 65 229 -93 65 230 minecraft:air replace minecraft:red_bed")
a("setblock -101 70 234 minecraft:red_bed[facing=south,part=foot]")
a("setblock -101 70 235 minecraft:red_bed[facing=south,part=head]")
a("function cavern:build62")
a(f"kill @e[type=minecraft:item,x={X0-2},y=60,z={Z0-2},dx=22,dy=20,dz=18]")
(OUT / "build61.mcfunction").write_text("\n".join(C) + "\n")
(OUT / "build62.mcfunction").write_text(
    "# v62: the vault in Adrian's study (second floor of the apartment): a trial key (Bi11bot gives three), once per player. Re-placing it forgets who it paid. Force-load chunk [-7,14] first.\n"
    "setblock -106 70 225 minecraft:air\n"
    "setblock -106 70 225 minecraft:vault[facing=east]{config:{key_item:{id:\"minecraft:trial_key\",count:1},loot_table:\"cavern:adrian_study\"}}\n")
print("build61:", len(C), "commands")
