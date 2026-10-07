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
start = (-15, 113, 125)
print('start ok:', open_(*start), K(start[0], start[1]-1, start[2]))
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
tops = [c for c in good if c[1] >= 118]
print("cells at the top (y>=118) reachable and leavable:", len(tops), sorted(tops)[:6])
print("highest reachable:", max(fwd, key=lambda c: c[1]))
inside = sorted([c for c in fwd if -16 <= c[0] <= 2 and 95 <= c[2] <= 131], key=lambda c: -c[1])[:5]
print("highest inside the tower:", inside)
