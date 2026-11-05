"""Preview renders for the Undercity generator (generate.py --preview DIR).

A cutaway plan, a light plan, vertical sections and a lit view from the
trunk mouth, so a review can look at the build without a server.
Needs pillow and numpy:  uv run --with pillow --with numpy python3 adventure/undercity/generate.py --preview DIR
"""
import math, pathlib

COL = [
    ("water", (52, 84, 190)), ("lava", (230, 110, 20)), ("lantern", (255, 200, 90)), ("campfire", (240, 140, 40)),
    ("candle", (250, 220, 140)), ("bulb", (240, 190, 110)),
    ("waxed_oxidized", (82, 160, 132)), ("waxed_weathered", (108, 140, 104)), ("waxed_exposed", (160, 122, 100)),
    ("waxed_cut_copper", (196, 110, 80)), ("waxed_copper", (196, 110, 80)),
    ("chiseled_polished_blackstone", (58, 52, 62)), ("polished_blackstone", (54, 48, 57)), ("blackstone", (42, 36, 41)),
    ("deepslate_tiles", (54, 54, 56)), ("polished_deepslate", (72, 72, 74)), ("cobbled_deepslate", (78, 78, 82)),
    ("polished_basalt", (98, 98, 102)), ("smooth_basalt", (72, 72, 78)), ("tuff", (108, 109, 102)),
    ("polished_andesite", (132, 135, 133)), ("andesite", (136, 136, 136)), ("smooth_stone", (160, 160, 160)),
    ("stone_brick", (122, 121, 122)), ("calcite", (223, 224, 220)), ("diorite", (190, 190, 190)),
    ("light_gray_concrete", (125, 125, 115)), ("gray_concrete", (55, 58, 62)), ("blue_concrete", (44, 46, 160)),
    ("white_terracotta", (210, 178, 161)), ("light_blue_terracotta", (113, 108, 138)), ("light_gray_terracotta", (135, 107, 98)),
    ("gray_terracotta", (58, 42, 36)), ("black_terracotta", (37, 23, 16)), ("brown_terracotta", (77, 51, 36)),
    ("red_terracotta", (143, 61, 47)), ("orange_terracotta", (162, 84, 38)), ("yellow_terracotta", (186, 133, 36)),
    ("pink_terracotta", (162, 78, 79)), ("lime_terracotta", (103, 117, 53)), ("magenta_terracotta", (150, 88, 109)),
    ("cyan_terracotta", (87, 91, 91)), ("terracotta", (152, 94, 68)), ("dripstone", (134, 107, 92)), ("mud", (60, 57, 61)),
    ("red_", (160, 40, 36)), ("orange_", (220, 110, 30)), ("brown_", (114, 72, 41)), ("pink_", (220, 130, 160)),
    ("white_", (230, 230, 230)), ("light_gray_wool", (142, 142, 135)),
    ("dark_oak", (67, 43, 20)), ("spruce", (115, 85, 49)), ("barrel", (120, 90, 50)), ("bookshelf", (110, 80, 50)),
    ("lectern", (150, 110, 60)), ("iron_block", (215, 215, 215)), ("iron_bars", (150, 150, 150)), ("iron_chain", (70, 75, 90)),
    ("iron_trapdoor", (190, 190, 190)), ("lodestone", (120, 120, 126)), ("cauldron", (68, 68, 74)), ("pot", (150, 80, 60)),
    ("glass", (170, 200, 215)), ("grindstone", (140, 140, 140)), ("anvil", (70, 70, 70)), ("kelp", (50, 60, 40)),
    ("mushroom", (150, 110, 80)), ("ladder", (150, 115, 70)), ("furnace", (90, 90, 90)), ("smoker", (90, 80, 70)),
    ("lever", (120, 100, 80)),
]


def color(b):
    for k, c in COL:
        if k in b:
            return c
    return (255, 0, 255)


def render(out, B, KIND, OPEN, WATER, LIGHT, ROUTE, DARK, prefix="undercity_"):
    from PIL import Image, ImageDraw
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    X0, X1, Z0, Z1, YL, YH = 198, 302, 328, 412, -58, -27
    S = 6

    def block(c):
        if c in WATER:
            return "water"
        return B.get(c)

    def is_open(c):
        return c in OPEN

    # cutaway plan: look down from under the dome, through open space, to the first thing
    img = Image.new("RGB", ((X1 - X0 + 1) * S, (Z1 - Z0 + 1) * S), (18, 18, 20))
    lit = Image.new("RGB", img.size, (0, 0, 0))
    dr, dl = ImageDraw.Draw(img), ImageDraw.Draw(lit)
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            y = YH
            while y > YL and not is_open((x, y, z)):
                y -= 1
            if y <= YL:
                continue
            while y > YL and is_open((x, y, z)) and block((x, y, z)) is None:
                y -= 1
            b = block((x, y, z))
            if b is None:
                continue
            f = 0.5 + 0.5 * (y - YL) / (YH - YL)
            c = tuple(int(v * f) for v in color(b))
            box = [(x - X0) * S, (z - Z0) * S, (x - X0 + 1) * S - 1, (z - Z0 + 1) * S - 1]
            dr.rectangle(box, fill=c)
            lv = max(LIGHT.get((x, y + 1, z), 0), LIGHT.get((x, y, z), 0))
            g = int(255 * lv / 15)
            dl.rectangle(box, fill=(g, int(g * 0.8), int(g * 0.45)) if lv else (60, 0, 60))
    for c in ROUTE:
        x, y, z = c
        dl.point(((x - X0) * S + S // 2, (z - Z0) * S + S // 2), fill=(0, 255, 255))
    for c in DARK:
        x, y, z = c
        dl.rectangle([(x - X0) * S + 2, (z - Z0) * S + 2, (x - X0) * S + 3, (z - Z0) * S + 3], fill=(255, 0, 0))
    img.save(out / f"{prefix}plan.png")
    lit.save(out / f"{prefix}light.png")

    # level plans: what stands at feet height, else the floor under it (dimmed)
    for name, fy in (("floor", -52), ("mid", -40), ("high", -34)):
        im = Image.new("RGB", img.size, (18, 18, 20))
        d = ImageDraw.Draw(im)
        for x in range(X0, X1 + 1):
            for z in range(Z0, Z1 + 1):
                col = None
                for y, f in ((fy + 1, 1.0), (fy, 1.0), (fy - 1, 0.6)):
                    b = block((x, y, z))
                    if b is not None:
                        col = tuple(int(v * f) for v in color(b))
                        if y == fy + 1 and not is_open((x, fy, z)):
                            col = None
                            continue
                        break
                    if not is_open((x, y, z)) and y < fy + 1:
                        col = (26, 26, 28) if y == fy else None
                        break
                if col:
                    d.rectangle([(x - X0) * S, (z - Z0) * S, (x - X0 + 1) * S - 1, (z - Z0 + 1) * S - 1], fill=col)
        im.save(out / f"{prefix}level_{name}.png")

    # sections
    def section(name, fixed, axis, lo, hi):
        W = hi - lo + 1
        im = Image.new("RGB", (W * S, (YH - YL + 1) * S), (18, 18, 20))
        d = ImageDraw.Draw(im)
        for u in range(lo, hi + 1):
            for y in range(YL, YH + 1):
                found = None
                for k in range(0, 3):          # look one or two cells behind the cut plane through open space
                    c = (u, y, fixed + k) if axis == "x" else (fixed + k, y, u)
                    b = block(c)
                    if b is not None:
                        found = (b, k)
                        break
                    if not is_open(c):
                        found = ("rock", k)
                        break
                if found is None:
                    col = (8, 8, 10)
                elif found[0] == "rock":
                    col = (26, 26, 28)
                else:
                    f = 1.0 - 0.25 * found[1]
                    col = tuple(int(v * f) for v in color(found[0]))
                d.rectangle([(u - lo) * S, (YH - y) * S, (u - lo + 1) * S - 1, (YH - y + 1) * S - 1], fill=col)
        im.save(out / f"{prefix}{name}.png")

    section("section_z372", 372, "x", X0, X1)
    section("section_z370_trunk", 370, "x", X0, 270)
    section("section_x250", 250, "z", Z0, Z1)
    section("section_x289_hall", 289, "z", 350, 395)

    # the first reveal from the trunk mouth, lit by the fixtures only
    def view(name, eye, yaw, pitch, fov=80, W=360, H=240):
        im = Image.new("RGB", (W, H))
        px = im.load()
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        fwd = (cy * cp, sp, sy * cp)
        right = (-sy, 0, cy)
        up = (-cy * sp, cp, -sy * sp)
        t = math.tan(math.radians(fov / 2))
        for j in range(H):
            for i in range(W):
                u = (2 * (i + 0.5) / W - 1) * t
                v = (1 - 2 * (j + 0.5) / H) * t * H / W
                dx = fwd[0] + u * right[0] + v * up[0]
                dy = fwd[1] + u * right[1] + v * up[1]
                dz = fwd[2] + u * right[2] + v * up[2]
                L = math.sqrt(dx * dx + dy * dy + dz * dz)
                dx, dy, dz = dx / L, dy / L, dz / L
                x, y, z = eye
                cx, cy_, cz = math.floor(x), math.floor(y), math.floor(z)
                stx, sty, stz = (1 if dx > 0 else -1), (1 if dy > 0 else -1), (1 if dz > 0 else -1)
                tdx = abs(1 / dx) if dx else 1e9
                tdy = abs(1 / dy) if dy else 1e9
                tdz = abs(1 / dz) if dz else 1e9
                tmx = ((cx + (stx > 0)) - x) / dx if dx else 1e9
                tmy = ((cy_ + (sty > 0)) - y) / dy if dy else 1e9
                tmz = ((cz + (stz > 0)) - z) / dz if dz else 1e9
                col = (0, 0, 0)
                last = (cx, cy_, cz)
                for _ in range(160):
                    if tmx < tmy and tmx < tmz:
                        cx += stx; tmx += tdx
                    elif tmy < tmz:
                        cy_ += sty; tmy += tdy
                    else:
                        cz += stz; tmz += tdz
                    c = (cx, cy_, cz)
                    b = block(c)
                    if b is None and is_open(c):
                        last = c
                        continue
                    if b is not None and b != "water" and any(k in b for k in ("bars", "chain", "pane", "fence", "wall[", "_wall", "trapdoor")) and (i + j + _) % 3:
                        last = c
                        continue
                    base = color(b) if b else (40, 40, 42)
                    lv = max(LIGHT.get(last, 0), LIGHT.get(c, 0))
                    k = 0.05 + 0.95 * (lv / 15) ** 1.4
                    if b and b.startswith(("lantern", "campfire", "lava", "candle")):
                        k = 1.2
                    col = tuple(min(255, int(v * k)) for v in base)
                    break
                px[i, j] = col
        im.save(out / f"{prefix}{name}.png")

    view("view_trunk_mouth", (235.5, -38.4, 370.5), 4, -12, fov=95, W=480, H=360)
    view("view_gallery_rail", (239.5, -38.4, 371.5), 0, -22, fov=95, W=480, H=360)
    view("view_hall", (271.5, -38.4, 372.5), 10, -30, fov=95, W=480, H=360)
    view("view_lane", (238.5, -50.4, 386.5), 90, -5, fov=90, W=360, H=240)
    view("view_trunk_back", (226.5, -38.4, 370.5), 0, -6, fov=90, W=480, H=360)
    view("view_meter", (243.5, -38.4, 344.5), 180, -10, fov=95, W=480, H=360)
    view("view_branch", (250.5, -38.4, 356.5), -90, -5, fov=90, W=360, H=240)
    view("view_trunk_street", (203.5, -38.4, 370.5), 0, -3)
    view("view_square", (252.5, -50.4, 386.5), -100, 18)
