"""The way down is a walk: a ramp from Keel's lift house to the Hall (cavern:build42).

No carts. Every rail on the old lines (Site 6, branch, Salt Works) comes
out; under each sloped rail the support block becomes a stair facing up the
slope, so the old shaft and the branch's chute and trestle are staircases.
The route: the lift house shaft (stairs) -> a new ramp, 3 wide, half-block
slab steps, from the shaft's foot (-140.5, 32, 131) to the top of the
branch's tunnel (-95.5, -7, -47) -> that tunnel, out of the wall high over
the Hall -> down the trestle, railed -> the Hall floor. The long flat tunnel
to Site 6 is sealed where the ramp leaves it; Site 6 is reached from the
Hall by its chute stairs or the cavern stair. rails.json: every rail cell,
read from the world before the change.
"""
import json, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
R = {tuple(map(int, k.split(","))): v for k, v in json.loads((pathlib.Path(__file__).parent / "rails.json").read_text()).items()}
UP = {"ascending_north": "north", "ascending_south": "south", "ascending_east": "east", "ascending_west": "west"}
C = ["# v42: a walking ramp to the Hall; no carts, no rails (adventure/ramp/generate.py)",
     "kill @e[type=minecraft:minecart,tag=line_mines]", "kill @e[type=minecraft:minecart,tag=line_branch]",
     "kill @e[type=minecraft:minecart,tag=line_salt]",
     "# the cart buttons", "setblock -142 65 166 minecraft:air", "setblock -100 27 -85 minecraft:air",
     "setblock -98 27 -87 minecraft:air", "setblock -61 -37 -63 minecraft:air"]
C.append("# rails out; sloped rails leave a stair facing uphill")
for (x, y, z), (b, shape) in sorted(R.items()):
    if shape in UP:
        C.append(f"setblock {x} {y - 1} {z} minecraft:stone_brick_stairs[facing={UP[shape]}]")
        if (x == -141 and z > 131):                         # the shaft's walking lane beside the track
            C.append(f"fill -140 {y - 1} {z} -140 {y - 1} {z} minecraft:stone_brick_stairs[facing={UP[shape]}] replace minecraft:cobbled_deepslate")
    C.append(f"setblock {x} {y} {z} minecraft:air")
# the trestle (branch along z -62, x -95..-61): railings either side where open
C.append("# railings along the trestle")
for (x, y, z), (b, shape) in sorted(R.items()):
    if z == -62 and -94 <= x <= -62:
        for zz in (-63, -61):
            C.append(f"fill {x} {y} {zz} {x} {y} {zz} minecraft:iron_bars replace minecraft:air")
# the new ramp
A, B = (-140.5, 131.0, 32.0), (-95.5, -47.0, -7.0)      # (x, z, standing y)
L = math.hypot(B[0] - A[0], B[1] - A[1])
cells = {}
n = int(L * 4)
for i in range(n + 1):
    t = i / n
    cx, cz, h = A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, A[2] + (B[2] - A[2]) * t
    for x in range(math.floor(cx - 1.5), math.floor(cx + 1.5) + 1):
        for z in range(math.floor(cz - 1.5), math.floor(cz + 1.5) + 1):
            if math.hypot(x + 0.5 - cx, z + 0.5 - cz) <= 1.6:
                hh = round(h * 2)
                if (x, z) not in cells or abs(cells[(x, z)][1] - t) > 0: cells.setdefault((x, z), (hh, t))
C.append(f"# the ramp: {len(cells)} columns, {round(L)} blocks long, y 32 -> -7 in half steps")
for (x, z), (hh, t) in sorted(cells.items()):
    if hh % 2 == 0:
        fy = hh // 2 - 1
        C.append(f"setblock {x} {fy} {z} minecraft:polished_deepslate")
        C.append(f"fill {x} {fy + 1} {z} {x} {fy + 4} {z} minecraft:air")
    else:
        sy = (hh - 1) // 2
        C.append(f"setblock {x} {sy - 1} {z} minecraft:polished_deepslate")
        C.append(f"setblock {x} {sy} {z} minecraft:polished_deepslate_slab[type=bottom]")
        C.append(f"fill {x} {sy + 1} {z} {x} {sy + 4} {z} minecraft:air")
for i in range(0, n + 1, 56):                                # a lantern every ~14 blocks
    t = i / n
    cx, cz, h = A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, A[2] + (B[2] - A[2]) * t
    C.append(f"setblock {math.floor(cx)} {math.floor(h) + 4} {math.floor(cz)} minecraft:lantern[hanging=true]")
C += ["# the long flat tunnel to Site 6: sealed where the ramp leaves it",
      "fill -143 31 112 -139 36 113 minecraft:stone_bricks",
      "# signs: the way down, the way home",
      'setblock -143 66 173 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["THE MINES","the way down","is inside",""]}}',
      'setblock -99 28 -88 minecraft:oak_sign[rotation=12]{front_text:{messages:["<-- CAVERN STAIR","glowing corners","","rooms: ahead"]}}',
      'setblock -99 27 -87 minecraft:oak_sign[rotation=0]{front_text:{messages:["","DOWN TO","THE HALL",""]}}',
      'setblock -95 -7 -47 minecraft:oak_sign[rotation=4]{front_text:{messages:["","UP TO KEEL","the long ramp",""]}}',
      'setblock -59 -37 -63 minecraft:oak_sign[rotation=4]{front_text:{messages:["THE WAY UP","to Keel:","the stairs","above"]}}',
      "kill @e[type=minecraft:item,x=-150,y=-45,z=-100,dx=100,dy=115,dz=275]"]
(ROOT / "server/datapacks/cavern/data/cavern/function/build42.mcfunction").write_text("\n".join(C) + "\n")
print("build42:", len(C), "commands; ramp columns:", len(cells), "length", round(L))
