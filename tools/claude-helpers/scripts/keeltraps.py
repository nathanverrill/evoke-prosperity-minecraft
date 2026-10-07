import pickle
from collections import deque, defaultdict
X0, X1, Z0, Z1, Y0, Y1, G = pickle.load(open("keelgrid.pkl", "rb"))
def kind(b):
    if b in ("air", "cave_air", "void_air"): return "pass"
    if b in ("water", "ladder", "vine", "scaffolding", "bubble_column", "kelp", "seagrass"): return "climb"
    if b.startswith("iron_door") or b == "iron_trapdoor": return "solid"
    if b.endswith("_fence") or b.endswith("_wall") or b == "iron_bars" or b.endswith("glass_pane"): return "tall"
    if b.endswith("_fence_gate") or b.endswith("_door") or b.endswith("_trapdoor"): return "pass"
    for suf in ("_carpet", "_sign", "_button", "_pressure_plate", "torch", "rail", "lantern", "chain", "short_grass",
                "tall_grass", "fern", "dead_bush", "wheat", "redstone_wire", "tripwire", "tripwire_hook", "lever",
                "end_rod", "candle", "cobweb", "repeater", "comparator", "flower", "poppy", "dandelion"):
        if b.endswith(suf) or b == suf: return "pass"
    return "solid"
def K(x, y, z):
    if y < Y0: return "void"
    if y > Y1: return "pass"
    c = G.get((x, z))
    return "solid" if c is None else kind(c[y - Y0])
def open_(x, y, z): return K(x, y, z) in ("pass", "climb")
def supported(x, y, z):
    return K(x, y, z) == "climb" or K(x, y - 1, z) in ("solid",) or K(x, y - 1, z) == "climb" and K(x, y, z) == "climb"
def fall(x, y, z):
    """from an open cell, fall to the first supported cell; ('void', dist) if it leaves the grid, ('death', d) if fatal"""
    y0 = y
    while True:
        if K(x, y, z) == "climb" or K(x, y - 1, z) in ("solid", "tall"):
            if K(x, y - 1, z) == "tall":
                return ("node", (x, y, z)) if open_(x, y, z) else None
            d = y0 - y
            if d >= 24 and K(x, y, z) != "climb": return ("death", None)
            return ("node", (x, y, z))
        y -= 1
        if y < Y0: return ("void", None)
        if not open_(x, y, z) and K(x, y, z) != "tall": return None
def moves(n):
    x, y, z = n
    out = []
    head2 = open_(x, y + 2, z)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, nz = x + dx, z + dz
        if not (X0 <= nx <= X1 and Z0 <= nz <= Z1): continue
        if open_(nx, y, nz) and open_(nx, y + 1, nz):
            r = fall(nx, y, nz)
            if r: out.append(r)
        if head2 and K(nx, y, nz) == "solid" and open_(nx, y + 1, nz) and open_(nx, y + 2, nz):
            out.append(("node", (nx, y + 1, nz)))
    if K(x, y, z) == "climb" and (open_(x, y + 1, z)) :
        if K(x, y + 1, z) == "climb" or open_(x, y + 2, z):
            out.append(("node", (x, y + 1, z)))
    return out
start = (-9, 71, 185)
assert open_(*start) and supported(*start), (K(-9, 70, 185), K(-9, 71, 185))
fwd = {start}; q = deque([start]); radj = defaultdict(list); exits = set()
while q:
    n = q.popleft()
    for kind_, m in moves(n):
        if kind_ in ("death", "void"):
            exits.add(n); continue
        radj[m].append(n)
        if m not in fwd: fwd.add(m); q.append(m)
back = set(exits) | {start}; q = deque(back)
while q:
    m = q.popleft()
    for p in radj[m]:
        if p not in back: back.add(p); q.append(p)
trap = fwd - back
print("reachable cells:", len(fwd), "| can't get back:", len(trap), "| fatal/void exits:", len(exits))
# cluster traps
seen = set(); clusters = []
for t in trap:
    if t in seen: continue
    comp = []; st = [t]; seen.add(t)
    while st:
        a = st.pop(); comp.append(a)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    b = (a[0] + dx, a[1] + dy, a[2] + dz)
                    if b in trap and b not in seen: seen.add(b); st.append(b)
    clusters.append(comp)
clusters.sort(key=len, reverse=True)
def inkeel(x, z): return -160 <= x <= 30 and 130 <= z <= 240 or -84 <= x <= -52 and 227 <= z <= 257
for c in clusters:
    xs = [a[0] for a in c]; ys = [a[1] for a in c]; zs = [a[2] for a in c]
    floor = {G[(a[0], a[2])][a[1] - 1 - Y0] for a in c}
    print(f"  {len(c):5d} cells  x{min(xs)}..{max(xs)} y{min(ys)}..{max(ys)} z{min(zs)}..{max(zs)}  {'KEEL' if any(inkeel(a[0],a[2]) for a in c) else 'outside'}  floor:{sorted(floor)[:4]}")
pickle.dump((fwd, back, trap, clusters), open("keeltraps.pkl", "wb"))
