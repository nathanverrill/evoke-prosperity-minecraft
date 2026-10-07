import pickle, sys, time
from collections import deque
from boxview import block, _cache
X0, X1, Z0, Z1, Y0, Y1 = -280, 50, 10, 305, 40, 130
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
_m = moves
def moves(n):
    out = _m(n); x, y, z = n
    if not open_(x, y + 2, z): return out
    for dx, dz in ((1,0),(-1,0),(0,1),(0,-1)):
        for gap in (1, 2, 3):                       # sprint jump over 1-3 open cells, landing level or lower
            mids = [(x + dx * i, z + dz * i) for i in range(1, gap + 1)]
            if not all(open_(mx, yy, mz) for mx, mz in mids for yy in (y, y + 1, y + 2)): break
            tx, tz = x + dx * (gap + 1), z + dz * (gap + 1)
            for ty in (y, y - 1, y - 2):
                if open_(tx, ty, tz) and open_(tx, ty + 1, tz) and K(tx, ty - 1, tz) == "solid":
                    out.append(("node", (tx, ty, tz))); break
    return out
plan, dist, outside, mm = pickle.load(open("rimplan.pkl", "rb"))
beyond = lambda x, z: (x, z) in outside and (x, z) not in dist
start = (-9, 71, 185)
prev = {start: None}; q = deque([start]); esc = []
while q:
    n = q.popleft()
    if n[1] >= 60 and beyond(n[0], n[2]):
        esc.append(n)
        if len(esc) >= 40: break
        continue
    for k, m in moves(n):
        if k == "node" and m not in prev: prev[m] = n; q.append(m)
print("reachable cells:", len(prev), "| escapes over the rim:", len(esc), flush=True)
seen_cols = set()
for e in esc:
    if any(abs(e[0]-c[0]) < 12 and abs(e[2]-c[1]) < 12 for c in seen_cols): continue
    seen_cols.add((e[0], e[2]))
    path = []; n = e
    while n: path.append(n); n = prev[n]
    path.reverse()
    cross = next((p for p in path if (p[0], p[2]) in dist), None)
    print("  escape at", e, "| crosses the rim at", cross, "| route tail:", path[-8:-3])
POI = {"Mateo's button": (-32,65,185), "Lucia's button": (-26,65,185), "Fredster's button": (-23,65,197), "Beth's button": (-46,70,159),
       "Jim's button": (-139,66,169), "mines cart button": (-142,65,166), "Salt Works button": (-143,65,170), "Adrian's lectern": (-92,65,149),
       "Bi11bot's button": (-102,66,150), "Vinnie's button": (-75,65,238), "works gate": (-135,65,127), "new quarry sign": (-199,65,228), "quarry floor": (-214,59,231)}
cols = {}
for n in prev: cols.setdefault((n[0], n[2]), []).append(n[1])
for k, (x, y, z) in POI.items():
    near = [(a, b, yy) for a in range(x-4, x+5) for b in range(z-4, z+5) for yy in cols.get((a, b), []) if abs(yy - y) <= 3]
    print(f"  {k:20s} {'reachable' if near else 'NOT REACHABLE'}")
# can someone who walks into the quarry get back out?
from collections import deque
q2 = deque([n for n in prev if -228 <= n[0] <= -201 and 226 <= n[2] <= 237])
inside = set(q2); radj = {}
for n in prev:
    for k2, m in moves(n):
        if k2 == "node": radj.setdefault(m, []).append(n)
back = {start}; q3 = deque([start])
while q3:
    m = q3.popleft()
    for p in radj.get(m, []):
        if p not in back: back.add(p); q3.append(p)
stuck = [n for n in inside if n not in back]
from collections import Counter; print("quarry heights reached:", sorted(Counter(n[1] for n in inside).items())); print("quarry cells reached:", len(inside), "| stuck (can't get back to spawn):", len(stuck), stuck[:5])
