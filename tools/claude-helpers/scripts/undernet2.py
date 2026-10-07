import pickle, sys, time
from collections import deque
from boxview import block, _cache
X0, X1, Z0, Z1, Y0, Y1 = -160, 95, -140, 75, -60, 40
src = open("keeltraps.py").read()
kd = src.split("def kind(b):", 1)[1].split("def K(")[0]
exec("def kind(b):" + kd)
CODE = {"pass": 0, "climb": 1, "solid": 2, "tall": 3}
memo = {}
G = {}
t = time.time()
for x in range(X0, X1 + 1):
    for z in range(Z0, Z1 + 1):
        col = bytearray(Y1 - Y0 + 1)
        for y in range(Y0, Y1 + 1):
            n = block(x, y, z)[0]
            k = memo.get(n)
            if k is None: k = memo[n] = CODE[kind(n)]
            col[y - Y0] = k
        G[(x, z)] = col
    if (x - X0) % 30 == 29: _cache.clear()
print("read", len(G), "columns in", round(time.time() - t), "s", flush=True)
NAMES = {0: "pass", 1: "climb", 2: "solid", 3: "tall"}
def K(x, y, z):
    if y < Y0: return "void"
    if y > Y1: return "pass"
    c = G.get((x, z))
    return "solid" if c is None else NAMES[c[y - Y0]]
def open_(x, y, z): return K(x, y, z) in ("pass", "climb")
def fall(x, y, z):
    y0 = y
    while True:
        if K(x, y, z) == "climb" or K(x, y - 1, z) in ("solid", "tall"):
            if K(x, y - 1, z) == "tall": return ("node", (x, y, z)) if open_(x, y, z) else None
            if y0 - y >= 24 and K(x, y, z) != "climb": return ("death", None)
            return ("node", (x, y, z))
        y -= 1
        if y < Y0: return ("void", None)
        if not open_(x, y, z) and K(x, y, z) != "tall": return None
def moves(n):
    x, y, z = n; out = []
    head2 = open_(x, y + 2, z)
    for dx, dz in ((1,0),(-1,0),(0,1),(0,-1)):
        nx, nz = x + dx, z + dz
        if not (X0 <= nx <= X1 and Z0 <= nz <= Z1): continue
        if open_(nx, y, nz) and open_(nx, y + 1, nz):
            r = fall(nx, y, nz)
            if r: out.append(r)
        if head2 and K(nx, y, nz) == "solid" and open_(nx, y + 1, nz) and open_(nx, y + 2, nz):
            out.append(("node", (nx, y + 1, nz)))
    if K(x, y, z) == "climb" and open_(x, y + 1, z) and (K(x, y + 1, z) == "climb" or open_(x, y + 2, z)):
        out.append(("node", (x, y + 1, z)))
    return out
import sys
def bfs(start):
    prev = {start: None}; q = deque([start])
    while q:
        n = q.popleft()
        for k, m in moves(n):
            if k == "node" and m not in prev: prev[m] = n; q.append(m)
    return prev
def near(prev, p, r=4, dy=4):
    return [c for c in prev if abs(c[0]-p[0]) <= r and abs(c[2]-p[2]) <= r and abs(c[1]-p[1]) <= dy]
starts = {"Site 6 station": (-100, 27, -85), "Hall (guide lectern)": (-45, -39, -91)}
targets = {"Salt Works sign": (-70, -38, 30), "Salt Works bottom station": (-71, -37, 61), "Freetown tunnel mouth (Hall side)": (-43, -34, 44), "Freetown ruin": (64, -45, 43), "pump room lever": (-95, -31, -75)}
for sn, sp in starts.items():
    st = next((c for c in [(sp[0]+dx, sp[1]+dy, sp[2]+dz) for dy in (0, 1, -1, 2) for dx in (0, 1, -1) for dz in (0, 1, -1)] if open_(*c) and K(c[0], c[1]-1, c[2]) == "solid"), None)
    prev = bfs(st) if st else {}
    print(f"from {sn} {st}: reaches {len(prev)} cells")
    for tn, tp in targets.items():
        print(f"    {tn:34s} {'yes' if near(prev, tp) else 'NO'}")
    tun = [c for c in prev if 40 <= c[2] <= 50 and c[1] <= -25 and c[0] >= -50]
    far = max(tun, key=lambda c: c[0]) if tun else None
    print("    furthest east along the Freetown tunnel:", far)
    if far:
        x, y, z = far
        for xx in range(x - 1, x + 5):
            print("      x", xx, [ (yy, K(xx, yy, z)) for yy in range(y - 3, y + 3)])
    break
