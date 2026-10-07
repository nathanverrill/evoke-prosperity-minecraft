import pickle, time, sys
from boxview import block
X0, X1, Z0, Z1, Y0, Y1 = -175, 45, 85, 265, 40, 125
t = time.time()
G = {}
for x in range(X0, X1 + 1):
    for z in range(Z0, Z1 + 1):
        G[(x, z)] = [block(x, y, z)[0] for y in range(Y0, Y1 + 1)]
pickle.dump((X0, X1, Z0, Z1, Y0, Y1, G), open("keelgrid.pkl", "wb"))
print("grid", len(G), "columns in", round(time.time() - t), "s")
