import pickle, zlib, struct, base64
X0, X1, Z0, Z1, Y0, Y1, G = pickle.load(open("keelgrid_fixed.pkl.wide", "rb"))
SKIP = ("air", "torch", "wall_torch", "short_grass", "tall_grass", "dead_bush", "fern", "tripwire", "redstone_wire", "light", "barrier")
PAL = [("water", (64, 110, 190)), ("leaves", (78, 120, 60)), ("grass_block", (110, 150, 75)), ("moss", (110, 140, 80)),
  ("soul_soil", (92, 74, 60)), ("mycelium", (118, 100, 110)), ("coarse_dirt", (125, 92, 66)), ("dirt", (130, 95, 65)),
  ("podzol", (110, 80, 50)), ("farmland", (100, 70, 45)), ("sand", (214, 200, 150)), ("red_sand", (190, 105, 55)),
  ("white_terracotta", (205, 175, 155)), ("orange_terracotta", (160, 85, 40)), ("yellow_terracotta", (186, 135, 40)),
  ("red_terracotta", (145, 62, 48)), ("brown_terracotta", (78, 52, 36)), ("light_gray_terracotta", (135, 107, 97)),
  ("terracotta", (152, 94, 68)), ("sandstone", (216, 203, 155)), ("red_concrete", (142, 33, 33)), ("white_concrete", (205, 210, 212)),
  ("black", (30, 30, 34)), ("gold", (240, 200, 60)), ("froglight", (240, 210, 140)), ("quartz", (230, 225, 215)),
  ("copper", (90, 160, 140)), ("prismarine", (99, 160, 150)), ("spruce", (115, 85, 50)), ("dark_oak", (70, 48, 26)),
  ("oak", (160, 130, 80)), ("birch", (200, 185, 130)), ("acacia", (170, 90, 50)), ("jungle", (160, 115, 80)),
  ("pale_oak", (220, 205, 200)), ("mangrove", (120, 55, 50)), ("cherry", (220, 170, 165)),
  ("brick", (150, 85, 70)), ("deepslate", (75, 75, 80)), ("blackstone", (45, 40, 48)), ("cobble", (122, 122, 122)),
  ("andesite", (136, 136, 136)), ("diorite", (190, 190, 190)), ("granite", (150, 105, 85)), ("gravel", (130, 125, 122)),
  ("stone", (125, 125, 125)), ("glass", (175, 205, 215)), ("wool", (200, 200, 200)), ("carpet", (150, 60, 60)),
  ("iron", (210, 210, 210)), ("lava", (230, 100, 20)), ("hay", (190, 160, 40)), ("rail", (110, 100, 90))]
def col(b):
    for k, c in PAL:
        if k in b: return c
    return (140, 135, 125)
S = 3
W, H = (X1 - X0 + 1) * S, (Z1 - Z0 + 1) * S
rows = []
heights = {}
for z in range(Z0, Z1 + 1):
    line = bytearray()
    for x in range(X0, X1 + 1):
        c = G[(x, z)]
        y, b = Y0, "stone"
        for yy in range(Y1, Y0 - 1, -1):
            bb = c[yy - Y0]
            if bb not in SKIP and not bb.endswith(("_sign", "_button", "torch")): y, b = yy, bb; break
        heights[(x, z)] = y
        r, g, bl = col(b)
        f = max(0.62, min(1.25, 0.8 + (y - 64) / 70))
        line += bytes(int(max(0, min(255, v * f))) for v in (r, g, bl))
    rows.append(line)
# hill-shade: darken where the block to the north-west is higher
raw = bytearray()
for zi, z in enumerate(range(Z0, Z1 + 1)):
    px = bytearray()
    for xi, x in enumerate(range(X0, X1 + 1)):
        r, g, b = rows[zi][xi * 3: xi * 3 + 3]
        d = heights[(x, z)] - heights.get((x - 1, z - 1), heights[(x, z)])
        k = 1.12 if d > 0 else (0.82 if d < 0 else 1.0)
        px += bytes(int(max(0, min(255, v * k))) for v in (r, g, b)) * S
    for _ in range(S): raw += b"\x00" + px
def chunk(t, p): return struct.pack(">I", len(p)) + t + p + struct.pack(">I", zlib.crc32(t + p) & 0xFFFFFFFF)
png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
open("keelmap.png", "wb").write(png)
open("keelmap.b64", "w").write(base64.b64encode(png).decode())
print(W, H, len(png), "bytes")
