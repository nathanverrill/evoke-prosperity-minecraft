import pickle
exec(open("keeltraps.py").read().split("start = (-9, 71, 185)")[0])
fwd, back, trap, clusters = pickle.load(open("keeltraps.pkl", "rb"))
def edge(c): return any(a[0] in (X0, X1) or a[2] in (Z0, Z1) or a[0] in (X0+1, X1-1) or a[2] in (Z0+1, Z1-1) for a in c)
real = [c for c in clusters if not edge(c)]
out = []
for ci, c in enumerate(real):
    cs = set(c); ent = {}
    for n in fwd - trap:
        x, y, z = n
        for dx, dz in ((1,0),(-1,0),(0,1),(0,-1)):
            nx, nz = x+dx, z+dz
            if open_(nx, y, nz) and open_(nx, y+1, nz):
                r = fall(nx, y, nz)
                if r and r[0] == "node" and r[1] in cs:
                    ent[(nx, nz)] = (y, r[1][1], G[(nx, nz)][r[1][1]-1-Y0])
    xs=[a[0] for a in c]; zs=[a[2] for a in c]; ys=[a[1] for a in c]
    print(f"cluster {ci}: {len(c)} cells x{min(xs)}..{max(xs)} y{min(ys)}..{max(ys)} z{min(zs)}..{max(zs)}; entries (col: from y -> lands y on block):")
    for k, v in sorted(ent.items()): print("   ", k, v)
    out.append((c, ent))
pickle.dump(out, open("keelentries.pkl", "wb"))
