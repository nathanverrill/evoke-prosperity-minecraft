import pickle
from collections import deque, Counter
from boxview import block, _cache
H = pickle.load(open("basin_h.pkl","rb"))
floor = pickle.load(open("floor72.pkl","rb"))
X0, X1, Z0, Z1 = -275, 45, 15, 300
# outside = complement cells connected to the box edge (islands inside the floor are buildings/hills in town)
comp = {(x, z) for x in range(X0, X1 + 1) for z in range(Z0, Z1 + 1)} - floor
out = set(); q = deque()
for c in comp:
    if c[0] in (X0, X1) or c[1] in (Z0, Z1): out.add(c); q.append(c)
while q:
    x, z = q.popleft()
    for dx, dz in ((1,0),(-1,0),(0,1),(0,-1)):
        n = (x+dx, z+dz)
        if n in comp and n not in out: out.add(n); q.append(n)
# distance from the floor, out to 3
dist = {}; q = deque()
for c in floor:
    for dx, dz in ((1,0),(-1,0),(0,1),(0,-1)):
        n = (c[0]+dx, c[1]+dz)
        if n in out and n not in dist: dist[n] = 1; q.append(n)
while q:
    c = q.popleft()
    if dist[c] >= 3: continue
    for dx, dz in ((1,0),(-1,0),(0,1),(0,-1)):
        n = (c[0]+dx, c[1]+dz)
        if n in out and n not in dist: dist[n] = dist[c] + 1; q.append(n)
NAT = {"stone","dirt","coarse_dirt","soul_soil","terracotta","white_terracotta","andesite","diorite","granite","gravel","sand","grass_block","mycelium","red_terracotta","yellow_terracotta","orange_terracotta","brown_terracotta","light_gray_terracotta","podzol","rooted_dirt","red_sand","tuff","calcite","clay","sandstone","red_sandstone","coal_ore","iron_ore","copper_ore","packed_mud","mud","moss_block","pale_moss_block","snow_block","dripstone_block","deepslate"}
plan = []; manmade = Counter(); mm_cells = []
for c, dd in dist.items():
    fl = [H[(c[0]+a, c[1]+b)] for a in range(-3, 4) for b in range(-3, 4) if (c[0]+a, c[1]+b) in floor]
    T = max(fl) + 7
    h = H[c]
    if h >= T: continue
    top = block(c[0], h - 1, c[1])[0]
    if top not in NAT and not top.endswith(("_leaves", "_log")):
        manmade[top] += 1; mm_cells.append((c, h, top)); continue
    plan.append((c[0], c[1], h, T))
pickle.dump((plan, dist, out, mm_cells), open("rimplan.pkl", "wb"))
print("rim cells:", len(dist), "| to raise:", len(plan), "| blocks to place:", sum(T - h for _, _, h, T in plan))
print("rim cells topped with man-made blocks (left alone):", sum(manmade.values()), manmade.most_common(10))
xs = sorted({c[0][0] // 20 * 20 for c in mm_cells}); print("  man-made rim cells by area:", Counter((c[0][0]//25*25, c[0][1]//25*25) for c in mm_cells).most_common(12))
