import pickle, sys, time
from collections import deque
from boxview import block, _cache
X0, X1, Z0, Z1, Y0, Y1 = -250, 20, 30, 280, -64, 120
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
start = (-9, 71, 185)
prev = {start: None}; q = deque([start]); entries = {}
while q:
    n = q.popleft()
    for k, m in moves(n):
        if k == "node" and m not in prev:
            prev[m] = n; q.append(m)
            if m[1] < 58 and n[1] >= 58: entries[(m[0] // 6, m[2] // 6)] = (n, m)
under = {c for c in prev if c[1] < 58}
seen = set(); comps = []
for c in under:
    if c in seen: continue
    st = [c]; seen.add(c); comp = []
    while st:
        a = st.pop(); comp.append(a)
        for dx in (-1,0,1):
            for dy in (-2,-1,0,1,2):
                for dz in (-1,0,1):
                    b = (a[0]+dx, a[1]+dy, a[2]+dz)
                    if b in under and b not in seen: seen.add(b); st.append(b)
    comps.append(comp)
from boxview import block as B
from collections import Counter
# can anyone reach the Salt Works track (x -144) without breaking the window, and is anyone stuck?
salt = [c for c in prev if c[0] in (-145, -144) and 100 <= c[2] <= 166 and c[1] < 64]
print("cells on the Salt Works side reachable from spawn:", len(salt), sorted(salt)[:4])
back = {start}; qq = deque([start]); radj = {}
for n in prev:
    for k2, m in moves(n):
        if k2 == "node" and m in prev: radj.setdefault(m, []).append(n)
while qq:
    m = qq.popleft()
    for p in radj.get(m, []):
        if p not in back: back.add(p); qq.append(p)
stuck = [c for c in prev if c not in back and c[1] >= 48 and not (-228 <= c[0] <= -201 and 226 <= c[2] <= 237)]
import collections; print("stuck anywhere in the basin (protected, y>=48):", len(stuck)); import json; json.dump(sorted(stuck), open("stuck.json", "w")); print("  groups:", collections.Counter((c[0]//8*8, c[1], c[2]//8*8) for c in stuck).most_common(20))
for comp in sorted(comps, key=len, reverse=True):
    xs=[c[0] for c in comp]; ys=[c[1] for c in comp]; zs=[c[2] for c in comp]
    ent = [m for k,(n,m) in entries.items() if m in set(comp)]
    floors = Counter(B(c[0], c[1]-1, c[2])[0] for c in comp[:400])
    print(f"{len(comp):6d} cells  x{min(xs)}..{max(xs)} y{min(ys)}..{max(ys)} z{min(zs)}..{max(zs)}  entries {ent[:4]}  floors {floors.most_common(4)}")
