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
      "tp @e[type=minecraft:copper_golem,sort=nearest,limit=1,x=-101.5,y=65,z=150.5,distance=..30] -102.5 65 150.5 90 0"]
C.append("# pits that became traps once all of Keel was protected (basin_trap_check.py, filled until it found none)")
C += [l for l in (pathlib.Path(__file__).parent / "basin_trap_fills.txt").read_text().split("\n") if l.startswith("fill")]
(ROOT / "server/datapacks/cavern/data/cavern/function/build38.mcfunction").write_text("\n".join(C) + "\n")
print("build38:", len(C), "commands")
