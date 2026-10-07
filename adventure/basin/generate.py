"""Keel's basin rim: an unclimbable face all the way round (cavern:build32).

Keel sat on open badlands; every rim was a walkable slope, so a player
could walk to Halyard and the world beyond. The survey (basin.py reads
surface heights; rim.py floods the low floor at y <= 72 from the market,
finds the outside ground within 3 blocks of it, and plans a raise to 7
above the neighbouring floor) is frozen in rim_plan.json. Each column is
filled with banded terracotta up to that height; the stream from Halyard
is dammed where it crosses the rim. The rim is protected (yawp rim_*
boxes, NOTES.md), so it cannot be dug or built up; the only ways out of
the basin are underground.
"""
import json, pathlib, random
random.seed(4431)
ROOT = pathlib.Path(__file__).resolve().parents[2]
P = json.loads((pathlib.Path(__file__).parent / "rim_plan.json").read_text())
STRATA = ["terracotta", "orange_terracotta", "terracotta", "white_terracotta", "terracotta", "brown_terracotta",
          "orange_terracotta", "terracotta", "red_terracotta", "terracotta", "light_gray_terracotta", "yellow_terracotta"]
C = ["# v32: the basin rim (adventure/basin/generate.py)"]
for x, z, h, t in P["raise"]:
    y = h
    while y < t:
        b = STRATA[y % len(STRATA)]
        y1 = y
        while y1 + 1 < t and STRATA[(y1 + 1) % len(STRATA)] == b: y1 += 1
        C.append(f"fill {x} {y} {z} {x} {y1} {z} minecraft:{b}")
        y = y1 + 1
    C.append(f"setblock {x} {t} {z} minecraft:air replace" if False else f"fill {x} {t} {z} {x} {t + 1} {z} minecraft:air replace #minecraft:replaceable")
for x, z, h, t in P.get("ruins", []):          # ruin stairs on the rim: built into the cliff
    C.append(f"fill {x} {h - 1} {z} {x} {t - 1} {z} minecraft:terracotta")
for x, z, y0, t in P.get("seal", []):          # caves and openings through the rim, at ground level
    for m in ("air", "cave_air"):
        C.append(f"fill {x} {y0} {z} {x} {t - 1} {z} minecraft:terracotta replace minecraft:{m}")
for x, z, h in P["water"]:
    t = max(h + 1, 0)
    C.append(f"fill {x} {h - 8} {z} {x} {h + 6} {z} minecraft:terracotta replace minecraft:water")
C.append("kill @e[type=minecraft:item,x=-280,y=40,z=10,dx=330,dy=90,dz=300]")
(ROOT / "server/datapacks/cavern/data/cavern/function/build32.mcfunction").write_text("\n".join(C) + "\n")
print("build32:", len(C), "commands;", len(P["raise"]), "rim columns raised;", len(P["water"]), "stream columns dammed")
