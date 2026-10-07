import pickle, sys, time
from collections import deque
from boxview import block, _cache
X0, X1, Z0, Z1, Y0, Y1 = -150, 5, -100, 200, -48, 75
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
def bfs(start):
    prev = {start: None}; q = deque([start])
    while q:
        n = q.popleft()
        for k, m in moves(n):
            if k == "node" and m not in prev: prev[m] = n; q.append(m)
    return prev
def near(prev, p, r=3, dy=3): return [c for c in prev if abs(c[0]-p[0]) <= r and abs(c[2]-p[2]) <= r and abs(c[1]-p[1]) <= dy]
down = bfs((-9, 71, 185))
for name, p in (("shaft foot", (-141, 33, 133)), ("ramp middle", (-118, 13, 42)), ("ramp end / tunnel top", (-95, -7, -48)),
                ("burst over the Hall", (-90, -17, -62)), ("Hall floor (old cart platform)", (-60, -36, -62)), ("Site 6 station", (-100, 28, -86)), ("old long tunnel past the seal", (-141, 33, 100))):
    print(f"  from spawn to {name:32s} {'yes' if near(down, p) else 'NO'}")
hall = [c for c in down if abs(c[0]+60) <= 3 and abs(c[2]+62) <= 3 and abs(c[1]+36) <= 3]
if hall:
    up = bfs(hall[0])
    print("  from the Hall floor back to spawn:", "yes" if near(up, (-9, 71, 185), 3, 3) else "NO", "| to the lift house:", "yes" if near(up, (-140, 65, 168)) else "NO")
