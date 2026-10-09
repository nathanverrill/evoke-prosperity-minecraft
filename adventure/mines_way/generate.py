"""One way into the mines, and Bi11bot points to it (cavern:build38).

- The old ore-line ramp beside Adrian's house (a pit south of it opens into
  a stair tunnel north under the house) is sealed at its mouth, so the lift
  house is the only way down from Keel.
- The lift house's two cart lines shared one shaft down to about z 129.
  The Salt Works side is closed: bars between the platforms, its sign and
  button gone, its cart removed (transit pack), and a two-block wall between
  the tracks the whole way down. Where they part (z 129..132) the wall is
  glass at a Site 6 rider's eye level: you see the other line fall away, and
  it is below Keel's protection, so you can break through.
- Bi11bot's booth: he stands in a copper pocket in front of his charging
  column with an iron-bar window; the button and his name sign are on the
  room side, like the market stalls.
partition.json: the shared shaft's rows, measured from the world.
basin_trap_fills.txt: single-block fills for pits that became traps under
the basin-wide protection, found by basin_trap_check.py (run from a scratch
world copy with the survey helpers).
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
P = json.loads((pathlib.Path(__file__).parent / "partition.json").read_text())
C = ["# v38: one way into the mines (adventure/mines_way/generate.py)",
     "# the old ore-line ramp by Adrian's house: sealed at its mouth",
     "fill -93 57 154 -89 63 157 minecraft:stone",
     "# a two-deep hollow north of the house, a trap since all of Keel is protected: filled level",
     "fill -92 62 123 -87 63 128 minecraft:soul_soil replace minecraft:air",
     "# lift house: the Salt Works platform barred off, its sign and button gone",
     "fill -143 65 166 -143 67 171 minecraft:iron_bars"]
C.append("# the shared shaft: a wall between the tracks; glass where they part")
for r in P:
    for x, y in r["cells"]:
        window = r["z"] <= 132 and r["mines"] + 1 <= y <= r["mines"] + 2
        C.append(f"setblock {x} {y} {r['z']} minecraft:{'glass' if window else 'stone_bricks'}")
C += ["# no more Salt Works rides: the bottom button and the cart",
      "setblock -71 -37 61 minecraft:air",
      "kill @e[type=minecraft:minecart,tag=line_salt]",
      "# Bi11bot's booth",
      "setblock -102 66 150 minecraft:air",
      "fill -102 65 149 -102 68 149 minecraft:waxed_cut_copper",
      "fill -102 65 151 -102 68 151 minecraft:waxed_cut_copper",
      "fill -101 65 149 -101 68 151 minecraft:waxed_cut_copper",
      "fill -101 65 150 -101 66 150 minecraft:iron_bars",
      "setblock -102 68 150 minecraft:waxed_cut_copper",
      "tp @e[type=minecraft:copper_golem,sort=nearest,limit=1,x=-101.5,y=65,z=150.5,distance=..30] -101.5 65 150.5 -90 0"]
C.append("# pits that became traps once all of Keel was protected (basin_trap_check.py, filled until it found none)")
C += [l for l in (pathlib.Path(__file__).parent / "basin_trap_fills.txt").read_text().split("\n") if l.startswith("fill")]
(ROOT / "server/datapacks/cavern/data/cavern/function/build38.mcfunction").write_text("\n".join(C) + "\n")
print("build38:", len(C), "commands")

# v39: the Freetown tunnel and the signs on the way down. The tunnel from the
# Salt Works (freetown/generate.py: z 44..47, standing y -34 at x -44 down to
# y -45 at x 59) had no roof of its own, and gravel above it slumped in and
# closed it near x -14..-3. Gravel and sand around and over it become tuff,
# the tunnel is opened again and its floor made solid.
D = ["# v39: the Freetown tunnel reopened and roofed; signs for the way down (adventure/mines_way/generate.py)"]
T0, T1, S0, S1 = -44, 59, -34, -45
for x in range(T0, T1 + 1):
    s = round(S0 + (S1 - S0) * (x - T0) / (T1 - T0))
    for loose in ("gravel", "sand", "red_sand", "suspicious_gravel", "suspicious_sand"):
        D.append(f"fill {x} {s - 1} 43 {x} {s + 9} 48 minecraft:tuff replace minecraft:{loose}")
    D.append(f"fill {x} {s} 44 {x} {s + 3} 47 minecraft:air")
    D.append(f"fill {x} {s - 1} 44 {x} {s - 1} 47 minecraft:cobbled_deepslate replace minecraft:air")
D += ['setblock -36 -37 -87 minecraft:oak_sign[rotation=4]{front_text:{messages:["<-- LAKE, HEART","GARDEN -->","SALT WORKS -->","FREETOWN -->"]}}',
      'setblock -144 66 171 minecraft:oak_wall_sign[facing=east]{front_text:{messages:["SALT WORKS","LINE","closed",""]}}',
      'setblock -69 -37 61 minecraft:oak_sign[rotation=0]{front_text:{messages:["SALT WORKS LINE","closed","",""]}}',
      "kill @e[type=minecraft:item,x=-50,y=-50,z=38,dx=115,dy=30,dz=15]"]
(ROOT / "server/datapacks/cavern/data/cavern/function/build39.mcfunction").write_text("\n".join(D) + "\n")
print("build39:", len(D), "commands")

# v40: Bi11bot back in his booth (v38 put him at x -102.5, inside the copper
# column, not in the booth's space at x -101.5); the two "Mines" signs by
# Adrian's house go (they pulled players past Bi11bot; the one further west,
# on the way to the lift house, stays); PHANTUM over the front door.
E = ["# v40: Bi11bot in his booth; the house's mine signs gone; PHANTUM over the door (adventure/mines_way/generate.py)",
     "tp @e[type=minecraft:copper_golem,sort=nearest,limit=1,x=-102,y=65,z=150,distance=..30] -101.5 65 150.5 -90 0",
     "setblock -94 65 173 minecraft:air", "setblock -73 65 157 minecraft:air",
     'setblock -91 67 155 minecraft:oak_wall_sign[facing=south]{front_text:{messages:["","PHANTUM","",""]}}']
(ROOT / "server/datapacks/cavern/data/cavern/function/build40.mcfunction").write_text("\n".join(E) + "\n")
print("build40:", len(E), "commands")

# v41: the holes by Adrian's house (the old ramp's pit and the dips beside
# it) filled to ground level; signs at the Hall's cart arrival toward the Salt
# Works and Freetown (east, then right/south up the rise).
H = ["# v41: holes by the house filled; Hall signs to the Salt Works and Freetown (adventure/mines_way/generate.py)",
     "fill -95 50 156 -80 63 164 minecraft:coarse_dirt replace minecraft:air",
     "fill -95 50 156 -80 63 164 minecraft:coarse_dirt replace minecraft:cave_air",
     "fill -95 64 156 -80 64 164 minecraft:soul_soil replace minecraft:air",
     'setblock -58 -37 -63 minecraft:oak_sign[rotation=4]{front_text:{messages:["SALT WORKS","& FREETOWN","ahead, then","right -->"]}}',
     'setblock -52 -37 -60 minecraft:oak_sign[rotation=4]{front_text:{messages:["SALT WORKS","& FREETOWN","turn right","-->"]}}',
     "kill @e[type=minecraft:item,x=-96,y=50,z=155,dx=17,dy=16,dz=10]"]
(ROOT / "server/datapacks/cavern/data/cavern/function/build41.mcfunction").write_text("\n".join(H) + "\n")
print("build41:", len(H), "commands")


# v43: Bi11bot's booth opened. The iron-bar window came from the market
# stalls, whose traders serve through one; Bi11bot trades nothing, and on
# him the bars read as a cell. He is NoAI and Invulnerable, so nothing
# needs to hold him: the window goes, and he stands in an open copper
# alcove in front of his charging column.
B = ["# v43: Bi11bot's booth opened: no bars (adventure/mines_way/generate.py)",
     "fill -101 65 150 -101 66 150 minecraft:air replace minecraft:iron_bars"]
(ROOT / "server/datapacks/cavern/data/cavern/function/build43.mcfunction").write_text("\n".join(B) + "\n")
print("build43:", len(B), "commands")

# v44: the lift house shaft closed (2026-10-08). Freetown is the hub and the
# Keel Waterworks drop is the one way down; the old shaft, ramp, mine rooms
# and cavern stair become unreachable ruins. Both lanes of the shared shaft
# are plugged at z 150..155 (rails there at y 48..54), ten blocks under the
# street, and a sign stands where the cart button was.
F = ["# v44: the lift house shaft is closed; the Waterworks is the only way down (adventure/mines_way/generate.py)",
     "# plug both lanes of the shared shaft, ten blocks under the street, six deep",
     "fill -145 46 150 -139 60 155 minecraft:stone_bricks",
     "fill -145 46 150 -139 46 155 minecraft:cobbled_deepslate",
     "# a sign where the cart button was",
     'setblock -142 65 166 minecraft:oak_sign[rotation=4]{front_text:{messages:["SHAFT CLOSED","the way down is","the WATERWORKS","past the market"]}} keep']
(ROOT / "server/datapacks/cavern/data/cavern/function/build44.mcfunction").write_text("\n".join(F) + "\n")
print("build44:", len(F), "commands")
