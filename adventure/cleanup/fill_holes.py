"""Fill Keel's stray holes level with the ground: writes cavern:build51.

Reads a COPY of the world's region files (r.-1.0, r.0.0). Inside the town
(x -251..13, z 26..272) every column whose top block is two or more below the
ground around it is a hole. Holes that are mostly copper pipe (the trench down
the hillside and along the Grove's edge) stay, and so does the ground
next to any copper; so do the mine mouth's stairs.
Everything else is filled: the old cart cutting, the fenced stone pit, the
small pits. Each hole is raised to the mean height of the soil and stone
around it (rounded up),
dirt underneath and the commonest neighbouring top block on top; only air
and plants are replaced.

The beacon on Adrian's roof gets yellow stained glass on top: a gold beam.

Usage: python3 adventure/cleanup/fill_holes.py <region dir>
"""
import sys, os, collections, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
os.environ["BASIN_REGION_DIR"] = sys.argv[1]
sys.path.insert(0, str(ROOT / "tools/world-tools")); sys.path.insert(0, str(ROOT / "tools/claude-helpers/scripts"))
from boxview import block, _cache

X0, X1, Z0, Z1 = -251, 13, 26, 272
SKIP = ("air", "cave_air", "void_air", "short_grass", "tall_grass", "fern", "large_fern", "dead_bush", "light", "barrier", "snow", "vine")
def surf(x, z):
    for y in range(110, -64, -1):
        b = block(x, y, z)[0]
        if b in SKIP or b.endswith(("_sign", "_button", "torch", "carpet", "rail", "lantern")): continue
        return y, b
    return -64, "void"

H = {}
for x in range(X0 - 1, X1 + 2):
    for z in range(Z0 - 1, Z1 + 2):
        H[(x, z)] = surf(x, z)
    if x % 32 == 31: _cache.clear()

N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
low = {p for p, (y, b) in H.items() if y <= 62 and X0 <= p[0] <= X1 and Z0 <= p[1] <= Z1}
seen, clusters = set(), []
for p in low:
    if p in seen: continue
    st, c = [p], []; seen.add(p)
    while st:
        q = st.pop(); c.append(q)
        for dx, dz in N4:
            n = (q[0] + dx, q[1] + dz)
            if n in low and n not in seen: seen.add(n); st.append(n)
    clusters.append(c)

def near(p, cells, r):
    return any((p[0] + dx, p[1] + dz) in cells for dx in range(-r, r + 1) for dz in range(-r, r + 1))

copper = {p for p, (y, b) in H.items() if "copper" in b}
MINE_MOUTH = (-222, -218, 229, 233)
GROUND = ("soil", "dirt", "terracotta", "mycelium", "stone", "sand", "gravel", "grass_block", "podzol", "andesite", "diorite", "granite", "ore")
BUILT = ("brick", "slab", "stair", "polished", "smooth", "chiseled", "cut_", "tile")
C = ["# v51: Keel's stray holes filled level; the copper pipe trenches and the mine mouth stay (adventure/cleanup/fill_holes.py). Forceload x -252..14, z 25..273 first.",
     "# the beacon on Adrian's roof: yellow glass on top, a gold beam",
     "setblock -99 72 234 minecraft:yellow_stained_glass"]
filled = 0
for c in clusters:
    cs = set(c)
    if sum(p in copper for p in cs) >= 0.05 * len(cs): continue   # a pipe trench: keep it whole
    if all(MINE_MOUTH[0] <= x <= MINE_MOUTH[1] and MINE_MOUTH[2] <= z <= MINE_MOUTH[3] for x, z in cs): continue
    # the ground around it: soil and stone only (fences, walls and posts are not ground), within reach of the street
    def ground(cells):
        return [H[p] for p in cells if p in H and any(k in H[p][1] for k in GROUND) and not any(k in H[p][1] for k in BUILT) and 60 <= H[p][0] <= 70]
    rim = {(x + dx, z + dz) for x, z in cs for dx, dz in N4} - cs
    g = ground(rim)
    if not g: continue
    target = -(-sum(y for y, b in g) // len(g))   # mean, rounded up: a cutting with a shoulder fills to the street
    # take in the hole's shallow shoulder (below the ground, beside it) so no step is left
    cs |= {p for p in rim if p in H and H[p][0] < target and p not in copper}
    rim = {(x + dx, z + dz) for x, z in cs for dx, dz in N4} - cs
    top = collections.Counter(b for y, b in ground(rim) if y == target).most_common(1)
    top = top[0][0] if top else "soul_soil"
    for x, z in sorted(cs):
        if near((x, z), copper, 3): continue   # where a pipe meets a filled cutting
        y = H[(x, z)][0]
        if y >= target: continue
        if y + 1 <= target - 1:
            C.append(f"fill {x} {y+1} {z} {x} {target-1} {z} minecraft:dirt replace #minecraft:replaceable")
        C.append(f"fill {x} {target} {z} {x} {target} {z} minecraft:{top} replace #minecraft:replaceable")
        filled += 1
    print(f"  fill x {min(p[0] for p in cs)}..{max(p[0] for p in cs)} z {min(p[1] for p in cs)}..{max(p[1] for p in cs)} to y {target} with {top}, {len(cs)} columns")
C.append("kill @e[type=minecraft:item,x=-252,y=50,z=25,dx=266,dy=30,dz=248]")
(ROOT / "server/datapacks/cavern/data/cavern/function/build51.mcfunction").write_text("\n".join(C) + "\n")
print(f"build51: {len(C)} commands, {filled} columns filled")
