"""The quarry, moved to the basin's far south-west corner (cavern:build33).

The only unprotected ground in Keel (the keelall1..4 boxes cover the rest
of the basin, NOTES.md). A stepped pit: each ring is one block deeper than
the one outside it, so nobody needs to dig to get out. The old quarry west
of town (x -196..-155, z 205..225) is filled back to ground level and its
fences and sign removed.
"""
import pathlib, random
random.seed(4441)
ROOT = pathlib.Path(__file__).resolve().parents[2]
QX0, QX1, QZ0, QZ1 = -228, -201, 226, 237       # the pit
C = ["# v33: the quarry moves to the south-west corner (adventure/quarry/generate.py)"]
# old quarry: fill the pit and the holes beside it, take down fences and the sign
C.append("fill -196 50 205 -155 63 225 minecraft:soul_soil replace minecraft:air")
C.append("fill -196 50 205 -155 63 225 minecraft:soul_soil replace minecraft:cave_air")
C.append("fill -196 64 205 -155 64 225 minecraft:coarse_dirt replace minecraft:air")
for b in ("oak_fence", "oak_log", "oak_sign", "torch", "lantern"):
    C.append(f"fill -196 65 205 -155 70 225 minecraft:air replace minecraft:{b}")
# new pit: ring k deep k+1 (max 6), floor of exposed rock
for x in range(QX0, QX1 + 1):
    for z in range(QZ0, QZ1 + 1):
        k = min(x - QX0, QX1 - x, z - QZ0, QZ1 - z)
        depth = min(6, k + 1)
        top = 64 - depth
        C.append(f"fill {x} {top + 1} {z} {x} 72 {z} minecraft:air")
        C.append(f"setblock {x} {top} {z} minecraft:{random.choice(('stone', 'stone', 'andesite', 'gravel', 'cobblestone'))}")
# fence round the top, an entrance facing town (east), lanterns on the corner posts, the sign
# a flat "outline" fill fills the whole layer, so the ring is four edges
C.append(f"fill {QX0} 64 {QZ0} {QX1} 66 {QZ1} minecraft:air")
for y, b in ((64, "coarse_dirt"), (65, "oak_fence")):
    C.append(f"fill {QX0 - 1} {y} {QZ0 - 1} {QX1 + 1} {y} {QZ0 - 1} minecraft:{b}")
    C.append(f"fill {QX0 - 1} {y} {QZ1 + 1} {QX1 + 1} {y} {QZ1 + 1} minecraft:{b}")
    C.append(f"fill {QX0 - 1} {y} {QZ0} {QX0 - 1} {y} {QZ1} minecraft:{b}")
    C.append(f"fill {QX1 + 1} {y} {QZ0} {QX1 + 1} {y} {QZ1} minecraft:{b}")
C.append(f"fill {QX1 + 1} 65 230 {QX1 + 1} 65 233 minecraft:air")
for x, z in ((QX0 - 1, QZ0 - 1), (QX1 + 1, QZ0 - 1), (QX0 - 1, QZ1 + 1), (QX1 + 1, QZ1 + 1), (QX1 + 1, 229), (QX1 + 1, 234)):
    C.append(f"setblock {x} 65 {z} minecraft:oak_log"); C.append(f"setblock {x} 66 {z} minecraft:lantern")
C.append('setblock -199 65 228 minecraft:oak_sign[rotation=12]{front_text:{messages:["","QUARRY","",""]}}')
C.append("kill @e[type=minecraft:item,x=-240,y=40,z=200,dx=90,dy=40,dz=50]")
(ROOT / "server/datapacks/cavern/data/cavern/function/build33.mcfunction").write_text("\n".join(C) + "\n")
print("build33:", len(C), "commands")
