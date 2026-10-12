"""Floating junk to air: writes cavern:build52 from floatscan.py's JSON.

Removes the old arena's leftover rock, dirt and lava sheet (x 330..480,
z 760..940), the stray yellow glass over Keel from the old beacon, the sky
markers (2x2 glowstone, single glass), the old CEO office's water columns
and the glowstone clump near Wellspring. Keeps, as the user asked: the sky
pods and towers over Halyard, Oasis and Wellspring, the crafting factory
island, and the parkour steps on Halyard's hillside.

Usage: python3 adventure/cleanup/fill_floating.py <floating.json>
"""
import sys, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
G = json.load(open(sys.argv[1]))
def junk(g):
    x, y, z, b = g[0]
    if 330 <= x <= 480 and 760 <= z <= 940: return True                                  # the old arena
    return {c[3] for c in g} <= {"glowstone", "glass", "yellow_stained_glass", "water"}  # markers, stray glass, water
C = ["# v52: floating junk to air (adventure/cleanup/fill_floating.py). Forceload the areas first (builds/sandbox/NOTES.md)."]
for g in G:
    if junk(g): C += [f"setblock {x} {y} {z} minecraft:air" for x, y, z, b in g]
# flowing water left behind at the old CEO office's four columns, saved mid-update
C.append("fill 135 60 -158 148 75 -119 minecraft:air replace minecraft:water")
(ROOT / "server/datapacks/cavern/data/cavern/function/build52.mcfunction").write_text("\n".join(C) + "\n")
print(f"build52: {len(C) - 1} blocks to air")
