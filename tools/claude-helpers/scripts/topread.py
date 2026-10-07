import pickle
from boxview import block, _cache
_cache.clear()
X0, X1, Z0, Z1, Y0, Y1 = -240, 45, 30, 275, 40, 125
G = {}
for x in range(X0, X1 + 1):
    for z in range(Z0, Z1 + 1):
        col = ["air"] * (Y1 - Y0 + 1)
        for y in range(Y1, Y0 - 1, -1):
            b = block(x, y, z)[0]
            if b not in ("air", "cave_air", "torch", "wall_torch", "short_grass", "tall_grass", "dead_bush", "fern", "tripwire", "redstone_wire", "light", "barrier") and not b.endswith(("_sign", "_button", "torch")):
                col[y - Y0] = b; break
        G[(x, z)] = col
    if (x - X0) % 40 == 39: _cache.clear()
pickle.dump((X0, X1, Z0, Z1, Y0, Y1, G), open("keelgrid_fixed.pkl.wide", "wb"))
print("ok")
