"""World cleanup from the 2026-10-10 audit (cavern:build49).

One-time. Reads an audit of the live save (entities and block entities
parsed straight from the region files, plus a block reader) and writes
the commands that remove what is left over from retired builds:

- signs that narrate, point at retired routes, or belong to old games
  (the mob arena, the admin board, the lift house, the old mine rooms);
- every command block except the shrine offering (x 35..39, y 147..150,
  z 501), and every structure block: each becomes the most common solid
  block around it, so no hole is left;
- buttons and levers beside those command blocks that no datapack reads;
- the lit End portal frame at (145..147, 65, 440..442) and a second
  beacon on Adrian's roof;
- posts under three signs in Freetown and the Hall that hung in the air.

Usage: python3 adventure/cleanup/generate.py <audit dir with dump.json, blocks.py, w/region>
"""
import sys, json, collections, pathlib
AUD = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(AUD))
from blocks import block, state
ROOT = pathlib.Path(__file__).resolve().parents[2]
d = json.load(open(AUD / "dump.json")); B = d["bes"]
AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air"}
NOT_SOLID = ("air", "sign", "button", "lever", "torch", "lantern", "water", "lava", "command_block",
             "structure_block", "rail", "carpet", "repeater", "redstone", "comparator", "observer", "piston", "hopper", "slab", "stairs", "fence", "wall", "pressure_plate", "glass_pane", "bars", "ladder", "vine")

SIGNS = {(-150,66,166),(-149,65,166),(-141,66,141),(-137,66,167),(-137,66,170),(-120,65,162),
         (-136,70,128),(-135,70,128),(-83,68,136),(-83,68,137),(-80,66,240),(-76,65,238),(-75,65,238),(-75,66,252),
         (-41,65,191),(-41,65,192),(-31,68,183),(-5,63,184),(-4,62,184),(-3,60,184),
         (-196,41,-119),(-129,42,-114),(-129,42,-83),(-102,42,-113),(-102,42,-82),
         (32,93,57),(93,94,114),(94,94,129),(94,94,131),(75,67,147),(79,67,147),(54,93,94),
         (-12,138,17),(-10,136,33),(138,68,-137),(324,125,-129),(325,125,-129),
         (503,66,243),(595,65,295),(613,68,285),(632,138,119),(634,136,135),(664,94,159),(671,94,160),(676,94,159)}
for b in B:   # the mob arena's and the admin board's signs
    if b["id"] in ("minecraft:sign", "minecraft:hanging_sign"):
        x, z = b["x"], b["z"]
        if (360 <= x <= 480 and 760 <= z <= 940) or (570 <= x <= 585 and 108 <= z <= 126):
            SIGNS.add((x, b["y"], z))

def shrine(x, y, z): return 35 <= x <= 39 and 147 <= y <= 150 and z == 501
def fill_for(x, y, z):
    c = collections.Counter()
    for a, b_, e in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
        n = block(x+a, y+b_, z+e)
        if n and not any(t in n for t in NOT_SOLID): c[n] += 1
    return c.most_common(1)[0][0] if c else "minecraft:air"

C = ["# v49: world cleanup from the 2026-10-10 audit (adventure/cleanup/generate.py). Run with the chunks loaded."]
removed = []
for b in sorted(B, key=lambda b: (b["x"], b["y"], b["z"])):
    x, y, z = b["x"], b["y"], b["z"]
    if b["id"] in ("minecraft:command_block", "minecraft:structure_block") and not shrine(x, y, z):
        removed.append((x, y, z))
        C.append(f"setblock {x} {y} {z} {fill_for(x, y, z)}")
live = {tuple(map(int, l.split(","))) for l in open(AUD / "live_buttons.txt") if l.strip()}
seen = set()
for x, y, z in removed:
    for a in range(-2, 3):
        for b_ in range(-2, 3):
            for e in range(-2, 3):
                p = (x+a, y+b_, z+e)
                n = block(*p) or ""
                if p not in seen and p not in live and ("button" in n or n.endswith(":lever")):
                    seen.add(p); C.append(f"setblock {p[0]} {p[1]} {p[2]} minecraft:air")
for x, y, z in sorted(SIGNS):
    C.append(f"setblock {x} {y} {z} minecraft:air")
C.append("fill 145 65 440 147 65 442 minecraft:air replace minecraft:end_portal")
C.append(f"setblock -100 71 232 {fill_for(-100, 71, 232)}")
# signposts under the floating signs
C += ["fill 79 -48 57 79 -46 57 minecraft:dark_oak_fence", "setblock 76 -45 184 minecraft:dark_oak_fence",
      "setblock -36 -38 -87 minecraft:dark_oak_fence"]
# the Freetown sign by the gallery said "the pipe up to the well house"; the well house is gone
C.append('setblock 76 -44 184 minecraft:oak_sign[rotation=4]{front_text:{messages:["","\\u2190 THE GALLERY","to the pool and","the pipe up"]}}')
(ROOT / "server/datapacks/cavern/data/cavern/function/build49.mcfunction").write_text("\n".join(C) + "\n")
print(f"build49: {len(C)} commands, {len(removed)} command/structure blocks, {len(seen)} buttons/levers, {len(SIGNS)} signs")
