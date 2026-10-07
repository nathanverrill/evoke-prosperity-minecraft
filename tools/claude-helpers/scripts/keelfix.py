import pickle, math, random
from collections import deque, defaultdict
src = open("keeltraps.py").read()
exec(src.split("start = (-9, 71, 185)")[0])
out = pickle.load(open("keelentries.pkl", "rb"))
def protected(x, z): return (-160 <= x <= 30 and 130 <= z <= 240) or (-84 <= x <= -52 and 227 <= z <= 257)
fills = []                       # (x, y, z, block)
for c, ent in out:
    if not any(protected(a[0], a[2]) for a in c): continue
    if len(c) > 40:              # a cave or courtyard: close the place people drop in
        for (x, z), (fy, ly, fb) in ent.items():
            for y in range(ly, fy):
                fills.append((x, y, z, fb if fb not in ("coal_ore", "copper_ore", "iron_ore") else "stone"))
    else:                        # a small pit: raise its floor to the rim
        for (x, y, z) in c:
            fb = G[(x, z)][y - 1 - Y0]
            fills.append((x, y, z, fb if fb not in ("coal_ore", "copper_ore", "iron_ore") else "stone"))
for x, y, z, b in fills:
    G[(x, z)][y - Y0] = b
print("fills:", len(fills))
start = (-9, 71, 185)
def analyse():
    fwd = {start}; q = deque([start]); radj = defaultdict(list); exits = set()
    while q:
        n = q.popleft()
        for k, m in moves(n):
            if k in ("death", "void"): exits.add(n); continue
            radj[m].append(n)
            if m not in fwd: fwd.add(m); q.append(m)
    back = set(exits) | {start}; q = deque(back)
    while q:
        m = q.popleft()
        for p in radj[m]:
            if p not in back: back.add(p); q.append(p)
    return fwd, back
fwd, back = analyse()
trap = fwd - back
pt = [t for t in trap if protected(t[0], t[2])]
print("after fixes: reachable", len(fwd), "| trapped cells inside protected areas:", len(pt), sorted(pt)[:10])
good = fwd & back
# loot spots: dead-end nooks, open air, solid floor, away from story places
AVOID = [(-9, 185, 22), (-27, 190, 14), (-96, 150, 14), (-141, 167, 10), (-68, 241, 20), (-49, 207, 6), (-137, 109, 8)]
def nook(n):
    x, y, z = n
    if not protected(x, z) or not (-155 <= x <= 25 and 135 <= z <= 236): return None
    if any(math.hypot(x - ax, z - az) < r for ax, az, r in AVOID): return None
    if G[(x, z)][y - Y0] != "air" or G[(x, z)][y + 1 - Y0] != "air": return None
    if K(x, y - 1, z) != "solid": return None
    opens = []
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        m = (x + dx, y, z + dz)
        if m in good: opens.append((dx, dz))
        elif K(x + dx, y, z + dz) != "solid": return None
    if len(opens) != 1: return None
    covered = K(x, y + 2, z) == "solid" or K(x, y + 3, z) == "solid"
    return opens[0], covered
cands = []
for n in good:
    r = nook(n)
    if r: cands.append((n, r[0], r[1]))
print("nook candidates:", len(cands), "covered:", sum(1 for c in cands if c[2]))
random.seed(7)
cands.sort(key=lambda c: (not c[2], c[0]))
chosen = []
pool = cands[:]
first = max(pool, key=lambda c: math.hypot(c[0][0] + 9, c[0][2] - 185))
chosen.append(first)
while len(chosen) < 17 and pool:
    best = max(pool, key=lambda c: (min(math.hypot(c[0][0] - d[0][0], c[0][2] - d[0][2]) for d in chosen) + (6 if c[2] else 0)))
    chosen.append(best); pool.remove(best)
FACE = {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}
spots = [(c[0], FACE[c[1]], c[2]) for c in chosen]
for s in spots: print("  ", s)
pickle.dump((fills, spots), open("keelplan.pkl", "wb"))
pickle.dump((X0, X1, Z0, Z1, Y0, Y1, G), open("keelgrid_fixed.pkl", "wb"))
