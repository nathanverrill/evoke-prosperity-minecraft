#!/usr/bin/env python3
"""Plan and sections of the Basin MVP, drawn from the generator's own geometry.

Needs Pillow. Writes out/plan.png (from above: carved air, water, parts, the
walk) and out/sections.png (the Cathedral's nave looking south, the long
section through the company cut and the Hoard).

    python3 roblox/basin_mvp/preview.py
"""
import math
import os

from PIL import Image, ImageDraw

import generate as g

PX = 6  # pixels per metre


def colour(rgbint, k=1.0):
    return tuple(int(min(255, ((rgbint >> s) & 255) * k)) for s in (16, 8, 0))


def plan(w, tunnel, fis):
    x0, x1, z0, z1 = -10, 266, -46, 78
    img = Image.new("RGB", ((x1 - x0) * PX, (z1 - z0) * PX), (24, 24, 28))
    d = ImageDraw.Draw(img)
    P = lambda x, z: ((x - x0) * PX, (z - z0) * PX)
    for s in w.carve:                                          # carved air
        if s[0] == "ball":
            c, r = s[1], s[2]
            d.ellipse([P(c[0] - r, c[2] - r), P(c[0] + r, c[2] + r)], fill=(60, 58, 60))
        elif s[0] == "box":
            c, size, yaw = s[1], s[2], s[3]
            a = math.radians(yaw)
            pts = []
            for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                lx, lz = sx * size[0] / 2, sz * size[2] / 2
                pts.append(P(c[0] + lx * math.cos(a) + lz * math.sin(a), c[2] - lx * math.sin(a) + lz * math.cos(a)))
            d.polygon(pts, fill=(64, 62, 66))
        elif s[0] == "cyl":
            c, h, r, axis = s[1], s[2], s[3], s[4]
            if axis == "x":
                d.rectangle([P(c[0] - h / 2, c[2] - r), P(c[0] + h / 2, c[2] + r)], fill=(64, 62, 66))
            else:
                d.ellipse([P(c[0] - r, c[2] - r), P(c[0] + r, c[2] + r)], fill=(64, 62, 66))
    for top, box in w.waters:                                  # water
        c, size = box[1], box[2]
        d.rectangle([P(c[0] - size[0] / 2, c[2] - size[2] / 2), P(c[0] + size[0] / 2, c[2] + size[2] / 2)],
                    fill=(20, 52, 60) if top < 0.1 else (40, 70, 100))
    for s in w.rims:
        c, r = s[1], s[2]
        d.ellipse([P(c[0] - r, c[2] - r), P(c[0] + r, c[2] + r)], fill=(190, 182, 160))
    for row in w.parts:                                        # parts, by footprint
        k = row[0]
        if k == "r":
            a, b, r, col = row[1:4], row[4:7], row[7], row[9]
            d.line([P(a[0], a[2]), P(b[0], b[2])], fill=colour(col), width=max(1, int(2 * r * PX)))
        elif k == "b":
            c, r, col = row[1:4], row[4], row[6]
            d.ellipse([P(c[0] - r, c[2] - r), P(c[0] + r, c[2] + r)], fill=colour(col))
        elif k == "x":
            c, size, yaw, col = row[1:4], row[4:7], row[7], row[9]
            a = math.radians(yaw)
            pts = []
            for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                lx, lz = sx * size[0] / 2, sz * size[2] / 2
                pts.append(P(c[0] + lx * math.cos(a) + lz * math.sin(a), c[2] - lx * math.sin(a) + lz * math.cos(a)))
            d.polygon(pts, fill=colour(col, 0.8))
        elif k == "s":
            a, b, wd, col = row[1:4], row[4:7], row[7], row[10]
            d.line([P(a[0], a[2]), P(b[0], b[2])], fill=colour(col, 0.9), width=max(1, int(wd * PX)))
        elif k == "d":
            c, r, col = row[1:4], row[4], row[7]
            d.ellipse([P(c[0] - r, c[2] - r), P(c[0] + r, c[2] + r)], outline=colour(col))
    for row in w.lights:
        c = row[1:4]
        d.ellipse([P(c[0] - 0.6, c[2] - 0.6), P(c[0] + 0.6, c[2] + 0.6)], outline=(255, 220, 90), width=2)
    for _, pts in g.walk_sections(tunnel, fis):                # the walk
        d.line([P(p[0], p[2]) for p in pts], fill=(240, 70, 60), width=2)
    return img


def section_x(w, z_cut, x0, x1, y0, y1, pick):
    """Elevation looking along +z at the plane z = z_cut: carved air and parts crossing it."""
    img = Image.new("RGB", (int((x1 - x0) * PX), int((y1 - y0) * PX)), (24, 24, 28))
    d = ImageDraw.Draw(img)
    P = lambda x, y: ((x - x0) * PX, (y1 - y) * PX)
    for x in [x0 + i / PX for i in range(int((x1 - x0) * PX))]:
        for y in [y0 + j / 2 for j in range(int((y1 - y0) * 2))]:
            p = pick(x, y, z_cut)
            if p:
                d.rectangle([P(x, y + 0.5), P(x + 1 / PX, y)], fill=p)
    return img


def main():
    w, tunnel, fis = g.build_world()
    os.makedirs(g.OUT, exist_ok=True)
    plan(w, tunnel, fis).save(os.path.join(g.OUT, "plan.png"))
    air = g.Index(w.carve)
    rims = g.Index(w.rims)
    solid = g.Index([s for s, _ in w.pshapes])
    cols = [colour(r[-2] if r[0] in "rbxsd" and False else 0) for r in w.parts]

    def pick(x, y, z):
        p = (x, y, z)
        if solid.hit(p):
            return (170, 140, 110)
        if rims.hit(p):
            return (200, 190, 170)
        if air.hit(p):
            for top, box in w.waters:
                c, size = box[1], box[2]
                if abs(x - c[0]) <= size[0] / 2 and abs(z - c[2]) <= size[2] / 2 and c[1] - size[1] / 2 <= y <= top:
                    return (30, 70, 90)
            return (70, 68, 72)
        return None

    nave = section_x(w, 20.0, 18, 62, -12, 40, pick)            # across the nave at the third arch line
    import generate
    def pick_long(x, y, z):
        return pick(x, y, z)
    longs = Image.new("RGB", (int((266 - 76) * PX), int((48 + 12) * PX)), (24, 24, 28))
    dl = ImageDraw.Draw(longs)
    for xi in range(int((266 - 76) * PX)):
        x = 76 + xi / PX
        z = 37.5 if x > 94.5 else 35.0 + (x - 80) * 0.17
        for yj in range(int(60 * 2)):
            y = -12 + yj / 2
            c = pick(x, y, z)
            if c:
                dl.rectangle([xi, (48 - y - 0.5) * PX, xi + 1, (48 - y) * PX], fill=c)
    W = max(nave.width, longs.width)
    out = Image.new("RGB", (W, nave.height + longs.height + 20), (12, 12, 14))
    out.paste(nave, (0, 0))
    out.paste(longs, (0, nave.height + 20))
    out.save(os.path.join(g.OUT, "sections.png"))
    print("wrote out/plan.png and out/sections.png")


if __name__ == "__main__":
    main()
