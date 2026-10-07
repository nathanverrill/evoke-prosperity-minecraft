import pickle, sys
from collections import deque, defaultdict
from boxview import block
REGIONS = [  # (name, x0, z0, x1, z1): protected boxes, y 48..320
  ("keel", -160, 130, 30, 240), ("casino", -84, 227, -52, 257), ("halyard", -45, 50, 115, 195),
  ("keelnorth", -186, 84, -125, 129), ("keelwest", -226, 134, -161, 207), ("keelsw", -226, 225, -161, 260),
  ("keelsouth", -175, 241, -140, 262), ("keelse", -53, 241, -43, 252)]
def protected(x, z): return any(x0 <= x <= x1 and z0 <= z <= z1 for _, x0, z0, x1, z1 in REGIONS)
X0, X1, Z0, Z1, Y0, Y1 = -240, 45, 30, 275, 40, 125
if sys.argv[1:] == ["read"]:
    G = {(x, z): [block(x, y, z)[0] for y in range(Y0, Y1 + 1)] for x in range(X0, X1 + 1) for z in range(Z0, Z1 + 1)}
    pickle.dump(G, open("keelgrid_wide2.pkl", "wb")); print("read", len(G)); sys.exit()
G = pickle.load(open("keelgrid_wide2.pkl", "rb"))
import os
if os.path.exists("keelwide_fills.pkl"):
    for x, y, z, b in pickle.load(open("keelwide_fills.pkl", "rb")): G[(x, z)][y - Y0] = b
src = open("keeltraps.py").read()
hdr = src.split("start = (-9, 71, 185)")[0].split("def kind(b):", 1)[1]
exec("def kind(b):" + hdr)
start = (-9, 71, 185)
_moves = moves
def moves(n):
    out = _moves(n)
    x, y, z = n
    for dx, dz in ((1,0),(-1,0),(0,1),(0,-1)):       # a running jump over a 1-block gap, same level or one down
        mx, mz, tx, tz = x + dx, z + dz, x + 2 * dx, z + 2 * dz
        if all(open_(mx, yy, mz) for yy in (y, y + 1, y + 2)) and open_(x, y + 2, z):
            for ty in (y, y - 1):
                if open_(tx, ty, tz) and open_(tx, ty + 1, tz) and K(tx, ty - 1, tz) == "solid":
                    out.append(("node", (tx, ty, tz))); break
    return out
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
def edge(a): return a[0] <= X0 + 1 or a[0] >= X1 - 1 or a[2] <= Z0 + 1 or a[2] >= Z1 - 1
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
# a trap is real only if every cell is protected (an unprotected cell means the player can dig out) and it is not a grid-edge artifact
real = [c for c in clusters if all(protected(a[0], a[2]) for a in c) and not any(edge(a) for a in c)]
print("reachable", len(fwd), "| trapped", len(trap), "| real traps in protected boxes:", len(real))
out = []
for c in sorted(real, key=len, reverse=True):
    cs = set(c); ent = {}
    for n in fwd - trap:
        x, y, z = n
        for dx, dz in ((1,0),(-1,0),(0,1),(0,-1)):
            nx, nz = x + dx, z + dz
            if open_(nx, y, nz) and open_(nx, y + 1, nz):
                r = fall(nx, y, nz)
                if r and r[0] == "node" and r[1] in cs: ent[(nx, nz)] = (y, r[1][1], G[(nx, nz)][r[1][1] - 1 - Y0])
    xs = [a[0] for a in c]; ys = [a[1] for a in c]; zs = [a[2] for a in c]
    print(f"  {len(c):4d} cells x{min(xs)}..{max(xs)} y{min(ys)}..{max(ys)} z{min(zs)}..{max(zs)}  entries {len(ent)}  floor {sorted({G[(a[0],a[2])][a[1]-1-Y0] for a in c})[:3]}")
    out.append((c, ent))
pickle.dump((out, fwd, back), open("keelclimb_traps.pkl", "wb"))
