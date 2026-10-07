import pickle, sys
from collections import deque, defaultdict
from boxview import block, _cache
_cache.clear()
X0, X1, Z0, Z1, Y0, Y1 = -30, 20, 80, 140, 85, 125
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
            for ty in (y + 1, y, y - 1):
                if ty == y + 1 and not (open_(x, y + 2, z) and all(open_(mx, yy, mz) for yy in (y + 3,))): continue
                if open_(tx, ty, tz) and open_(tx, ty + 1, tz) and K(tx, ty - 1, tz) == "solid":
                    out.append(("node", (tx, ty, tz))); break
    return out

import heapq, json
from collections import deque
PLAT = [(x, 119, z) for x in range(-10, -3) for z in range(122, 129)]
def succ(n): return [m for k, m in moves(n) if k == "node"]
seeds = [(0, 93, 91)] + PLAT + [(-15, 114, 125), (-16, 112, 125)]
seen = set(c for c in seeds if open_(*c)); q = deque(seen); radj = {}
while q:
    n = q.popleft()
    for m in succ(n):
        radj.setdefault(m, []).append(n)
        if m not in seen: seen.add(m); q.append(m)
good = set(c for c in PLAT if open_(*c)); q = deque(good)
while q:
    m = q.popleft()
    for p in radj.get(m, []):
        if p not in good: good.add(p); q.append(p)
print("cells that can walk to the finish:", len(good))
from collections import Counter
print("  where (x, y):", Counter((c[0], c[1]) for c in good).most_common(12))
print("  lowest:", sorted(good, key=lambda c: c[1])[:8])
def is_air(x, y, z): return K(x, y, z) == "pass"
start = (0, 93, 91)
dist = {start: 0}; prevp = {start: (None, None)}; pq = [(0, start)]; found = None
while pq:
    d, n = heapq.heappop(pq)
    if d > dist.get(n, 1e9): continue
    if n in good: found = n; break
    x, y, z = n
    for m in succ(n):
        if d < dist.get(m, 1e9): dist[m] = d; prevp[m] = (n, None); heapq.heappush(pq, (d, m))
    if d >= 40: continue
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for dy in (1, 0):
            bx, by, bz = x + 2 * dx, y - 1 + dy, z + 2 * dz
            mx, mz = x + dx, z + dz
            if not (-26 <= bx <= 8 and 86 <= bz <= 138): continue
            if not all(is_air(bx, by + k, bz) for k in range(4)): continue
            if not all(is_air(mx, yy, mz) for yy in (y, y + 1, y + 2)) or not is_air(x, y + 2, z): continue
            m = (bx, by + 1, bz)
            if d + 1 < dist.get(m, 1e9):
                dist[m] = d + 1; prevp[m] = (n, (bx, by, bz)); heapq.heappush(pq, (d + 1, m))
print("reached a cell that walks to the finish:", found, "| new blocks needed:", dist.get(found))
if found:
    blocks = []; n = found
    while n:
        p, b = prevp[n]
        if b: blocks.append(b)
        n = p
    blocks.reverse(); print(blocks); json.dump(blocks, open("upper_run.json", "w"))
    walk = []; n = found
    while n: walk.append(n); n = prevp[n][0]
    walk.reverse()
    from boxview import block as B
    for c in walk[-40:]: print("   ", c, "on", B(c[0], c[1] - 1, c[2])[0])
