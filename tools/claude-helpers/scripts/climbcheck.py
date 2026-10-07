import pickle, sys
from collections import deque, defaultdict
from boxview import block, _cache
_cache.clear()
X0, X1, Z0, Z1, Y0, Y1 = -200, -118, 78, 140, 55, 115
G = {(x, z): [block(x, y, z)[0] for y in range(Y0, Y1 + 1)] for x in range(X0, X1 + 1) for z in range(Z0, Z1 + 1)}
src = open("keeltraps.py").read()
hdr = src.split("start = (-9, 71, 185)")[0].split("def kind(b):", 1)[1]
exec("def kind(b):" + hdr)
_m = moves
def moves(n):
    out = _m(n); x, y, z = n
    for dx, dz in ((1,0),(-1,0),(0,1),(0,-1)):
        mx, mz, tx, tz = x + dx, z + dz, x + 2 * dx, z + 2 * dz
        if all(open_(mx, yy, mz) for yy in (y, y + 1, y + 2)) and open_(x, y + 2, z):
            for ty in (y, y - 1):
                if open_(tx, ty, tz) and open_(tx, ty + 1, tz) and K(tx, ty - 1, tz) == "solid":
                    out.append(("node", (tx, ty, tz))); break
    return out
start = (-135, 65, 129)     # just outside the gate
assert open_(*start), K(*start)
fwd = {start}; q = deque([start]); radj = defaultdict(list); exits = set()
while q:
    n = q.popleft()
    for k, m in moves(n):
        if k in ("death", "void"): exits.add(n); continue
        radj[m].append(n)
        if m not in fwd: fwd.add(m); q.append(m)
# leaving the area counts as a way home (the rest of Keel was checked from spawn)
edge = {n for n in fwd if n[0] <= X0 + 1 or n[0] >= X1 - 1 or n[2] <= Z0 + 1 or n[2] >= Z1 - 1}
back = set(exits) | {start} | edge; q = deque(back)
while q:
    m = q.popleft()
    for p in radj[m]:
        if p not in back: back.add(p); q.append(p)
trap = fwd - back
print("reachable from the gate:", len(fwd), "| trapped:", len(trap), sorted(trap)[:12])
good = fwd & back
for name, p in (("catwalk by the door", (-143,72,111)), ("balcony", (-145,72,111)), ("stair start", (-145,72,109)),
                ("stair, north", (-165,None,86)), ("stair, west", (-185,None,106)), ("stair, south", (-165,None,126)),
                ("dome walkway foot", (-149,None,115)), ("summit, by the vault", (-164,108,106)), ("summit bench row", (-165,None,111))):
    near = [c for c in good if abs(c[0]-p[0]) <= 1 and abs(c[2]-p[2]) <= 1 and (p[1] is None or abs(c[1]-p[1]) <= 2)]
    print(f"  {name:22s} {'ok' if near else 'NOT REACHED'} {sorted(near, key=lambda c: -c[1])[:1]}")
