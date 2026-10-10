"""The Keel mine (cavern:build47), replacing the quarry.

Under the town, x -230..-15, z 212..268, y -40..47, nothing is protected:
players dig anywhere in it. Keel's yawp boxes start at y 48, so the town
above is safe. A bedrock wall (sides and floor) separates the mine from
the cave builds: the root chamber, the gallery and the Halyard pipe under
the Grove, the old works toward the workshop end of town, Freetown below.
Bedrock cannot be broken in survival, so the wall needs no protection.

The way in is the old quarry site, filled level: a timber headframe over
a stair drift that runs down toward town to a timbered chamber at y 40.
The drift above y 48 is protected (keelall5 in adventure/quarry/keel_regions.txt).
"""
import pathlib, random

ROOT = pathlib.Path(__file__).resolve().parents[2]
X0, X1, Z0, Z1, YB, YT = -230, -15, 212, 268, -40, 47        # the mine
rng = random.Random(47)
C = ["# v47: the Keel mine replaces the quarry (adventure/mine/generate.py). Forceload x -232..-13, z 210..270 first."]

# --- the quarry, gone: pit filled, fence, posts, lanterns and sign down, ground level ---
C += ["fill -228 39 226 -201 63 237 minecraft:stone replace minecraft:air",
      "fill -229 64 225 -200 64 238 minecraft:soul_soil",
      "fill -229 65 225 -200 67 238 minecraft:air",
      "setblock -199 65 228 minecraft:air",
      "kill @e[type=minecraft:item,x=-232,y=55,z=222,dx=36,dy=20,dz=20]"]

# --- the wall: bedrock sides and floor ---
C += [f"fill {X0-1} {YB-1} {Z0-1} {X0-1} {YT} {Z1+1} minecraft:bedrock",
      f"fill {X1+1} {YB-1} {Z0-1} {X1+1} {YT} {Z1+1} minecraft:bedrock",
      f"fill {X0-1} {YB-1} {Z0-1} {X1+1} {YT} {Z0-1} minecraft:bedrock",
      f"fill {X0-1} {YB-1} {Z1+1} {X1+1} {YT} {Z1+1} minecraft:bedrock",
      f"fill {X0-1} {YB-1} {Z0-1} {X1+1} {YB-1} {Z1+1} minecraft:bedrock"]
# no lava in the mine
for x in range(X0, X1 + 1, 16):
    for z in range(Z0, Z1 + 1, 16):
        C.append(f"fill {x} {YB} {z} {min(x+15, X1)} {YT} {min(z+15, Z1)} minecraft:stone replace minecraft:lava")

# --- the stair drift: from the surface at x -222 down one block per step toward town, to y 40 ---
TOPX, ZC = -222, 231
steps = [(TOPX + i, 63 - i) for i in range(24)]          # (x, step block y), last step y 40
for x, y in steps:
    C.append(f"fill {x} {y+1} {ZC-1} {x} {y+4} {ZC+1} minecraft:air")
for i, (x, y) in enumerate(steps):
    C.append(f"fill {x} {y} {ZC-1} {x} {y} {ZC+1} minecraft:cobbled_deepslate_stairs[facing=west]")
    C.append(f"fill {x} {y-1} {ZC-1} {x} {y-1} {ZC+1} minecraft:cobbled_deepslate")
    if i % 4 == 2:                                        # a timber set: posts in the walls, a cap in the roof
        C.append(f"fill {x} {y+1} {ZC-2} {x} {y+3} {ZC-2} minecraft:dark_oak_log")
        C.append(f"fill {x} {y+1} {ZC+2} {x} {y+3} {ZC+2} minecraft:dark_oak_log")
        C.append(f"fill {x} {y+4} {ZC-2} {x} {y+4} {ZC+2} minecraft:dark_oak_planks")
        C.append(f"setblock {x} {y+3} {ZC} minecraft:lantern[hanging=true]")
# the mouth: a stone lip round the opening so nobody walks into it sideways
C.append(f"fill {TOPX-1} 64 {ZC-2} {TOPX+3} 64 {ZC-2} minecraft:cobblestone")
C.append(f"fill {TOPX-1} 64 {ZC+2} {TOPX+3} 64 {ZC+2} minecraft:cobblestone")
C.append(f"fill {TOPX-1} 64 {ZC-1} {TOPX-1} 64 {ZC+1} minecraft:cobblestone")

# --- the headframe over the mouth: four posts, a beam frame, the wheel's chain and lantern ---
for px in (TOPX - 2, TOPX + 4):
    for pz in (ZC - 3, ZC + 3):
        C.append(f"fill {px} 65 {pz} {px} 71 {pz} minecraft:dark_oak_log")
C += [f"fill {TOPX-2} 72 {ZC-3} {TOPX+4} 72 {ZC-3} minecraft:dark_oak_log[axis=x]",
      f"fill {TOPX-2} 72 {ZC+3} {TOPX+4} 72 {ZC+3} minecraft:dark_oak_log[axis=x]",
      f"fill {TOPX+1} 72 {ZC-2} {TOPX+1} 72 {ZC+2} minecraft:dark_oak_log[axis=z]",
      f"setblock {TOPX+1} 71 {ZC} minecraft:iron_chain",
      f"setblock {TOPX+1} 70 {ZC} minecraft:lantern[hanging=true]"]

# --- the first chamber at the bottom: timbered, lit, rails, ore showing in the walls ---
CX0, CX1, CZ0, CZ1, CY = -198, -186, 225, 237, 40
C.append(f"fill {CX0} {CY} {CZ0} {CX1} {CY+4} {CZ1} minecraft:air")
C.append(f"fill {CX0} {CY-1} {CZ0} {CX1} {CY-1} {CZ1} minecraft:cobbled_deepslate")
for px in (CX0, CX1):
    for pz in (CZ0, CZ1, (CZ0 + CZ1) // 2):
        C.append(f"fill {px} {CY} {pz} {px} {CY+3} {pz} minecraft:dark_oak_log")
        C.append(f"setblock {px} {CY+4} {pz} minecraft:dark_oak_planks")
for lx, lz in ((-195, 228), (-195, 234), (-189, 228), (-189, 234)):
    C.append(f"setblock {lx} {CY+4} {lz} minecraft:lantern[hanging=true]")
C.append(f"fill {CX0+1} {CY} {ZC} {CX1} {CY} {ZC} minecraft:rail")
C.append(f"setblock {CX1-1} {CY} {ZC} minecraft:minecart" if False else f"summon minecraft:minecart {CX1-1}.5 {CY} {ZC}.5")
# ore veins showing in the chamber walls and a little way in
wall = ([(x, z) for x in range(CX0 - 1, CX1 + 2) for z in (CZ0 - 1, CZ1 + 1)]
        + [(x, z) for x in (CX1 + 1,) for z in range(CZ0, CZ1 + 1)])
ores = ("coal_ore", "coal_ore", "iron_ore", "iron_ore", "copper_ore", "deepslate_gold_ore" if False else "gold_ore")
for _ in range(14):
    x, z = rng.choice(wall); y = rng.randint(CY, CY + 3); b = rng.choice(ores)
    for _ in range(rng.randint(3, 6)):
        C.append(f"setblock {x} {y} {z} minecraft:{b} replace")
        x += rng.choice((-1, 0, 1)) if z in (CZ0 - 1, CZ1 + 1) else 0
        z += rng.choice((-1, 0, 1)) if x == CX1 + 1 else 0
        y = max(CY, min(CY + 3, y + rng.choice((-1, 0, 1))))
        if CX0 <= x <= CX1 and CZ0 <= z <= CZ1:
            break
C.append(f"kill @e[type=minecraft:item,x={X0},y={YB},z={Z0},dx={X1-X0},dy={YT-YB+30},dz={Z1-Z0}]")
(ROOT / "server/datapacks/cavern/data/cavern/function/build47.mcfunction").write_text("\n".join(C) + "\n")
print("build47:", len(C), "commands")
