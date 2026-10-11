"""Remove three retired builds (cavern:build50), 2026-10-10.

The old mob arena (x 334..474, y 65..176, z 770..930), the "CEO office"
(x 122..150, y 64..84, z -234..-120) and the old villager pen with its
plots (x 286..334, y 66..148, z -260..-110). Every block in those boxes
that is not natural terrain goes: to stone where natural rock lies on top
of it (foundations under the ground), otherwise to air. Runs along y are
merged into fills. Reads the same offline audit as generate.py.

Usage: python3 adventure/cleanup/remove_legacy.py <audit dir>
"""
import sys, pathlib
AUD = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(AUD))
from blocks import block
from scan import NAT
ROOT = pathlib.Path(__file__).resolve().parents[2]
SOFT = {"air", "cave_air", "water", "lava", "short_grass", "tall_grass", "fern", "large_fern", "vine",
        "dead_bush", "snow", "glow_lichen", "moss_carpet", "leaf_litter", "wildflowers", "bush", "short_dry_grass", "tall_dry_grass"}
AREAS = {"arena": (330, 478, 60, 180, 766, 934, {"stone_bricks"}),
         "ceo":   (118, 154, 60, 88, -238, -116, set()),
         "pen":   (282, 338, 62, 152, -264, -106, {"stone_bricks", "cobblestone"})}
C = ["# v50: the old mob arena, the CEO office and the villager pen removed (adventure/cleanup/remove_legacy.py). Forceload the boxes first."]
total = 0
for name, (x0, x1, y0, y1, z0, z1, extra) in AREAS.items():
    C.append(f"# {name}")
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            col = [block(x, y, z) for y in range(y0, y1 + 2)]
            if col[0] is None:
                continue
            col = [b[10:] for b in col]
            run = None
            for i in range(len(col) - 1):
                y = y0 + i; b = col[i]
                built = b not in NAT or b in extra
                if built:
                    above = col[i + 1]
                    to = "stone" if (above in NAT and above not in SOFT and above not in extra) else "air"
                    total += 1
                    if run and run[2] == to and run[1] == y - 1:
                        run[1] = y
                    else:
                        if run: C.append(f"fill {x} {run[0]} {z} {x} {run[1]} {z} minecraft:{run[2]}")
                        run = [y, y, to]
                elif run:
                    C.append(f"fill {x} {run[0]} {z} {x} {run[1]} {z} minecraft:{run[2]}"); run = None
            if run: C.append(f"fill {x} {run[0]} {z} {x} {run[1]} {z} minecraft:{run[2]}")
    C.append(f"kill @e[type=!minecraft:player,x={x0},y={y0},z={z0},dx={x1-x0},dy={y1-y0},dz={z1-z0}]")
(ROOT / "server/datapacks/cavern/data/cavern/function/build50.mcfunction").write_text("\n".join(C) + "\n")
print(f"build50: {len(C)} commands, {total} blocks")
