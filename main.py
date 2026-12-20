#!/usr/bin/env python3
"""Draw the entry image to /output/entry.png (1024x1024, deterministic).

Entry for the make.fun bounty "One Image: The Last Slice of Pizza"
($2, https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-last-slice-of-pizza-b909bf19),
by @piratedyan-02. Python 3 stdlib only: a tiny rasterizer (circles,
ellipses, polygons, thick lines, arcs) plus a zlib PNG encoder.
Scene: four diners frozen in a polite standoff over the last slice,
every hand hovering, every eye locked on the prize.
"""
import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha == 255:
            px[i:i + 3] = bytes(color)
        else:
            a = alpha / 255.0
            px[i] = int(px[i] * (1 - a) + color[0] * a)
            px[i + 1] = int(px[i + 1] * (1 - a) + color[1] * a)
            px[i + 2] = int(px[i + 2] * (1 - a) + color[2] * a)


def fill_rect(x0, y0, x1, y1, color, alpha=255):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=255):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=255):
    ellipse(cx, cy, r, r, color, alpha)


def ring(cx, cy, r, width, color, alpha=255, a0=0.0, a1=360.0, dash=None):
    for y in range(int(cy - r - width), int(cy + r + width) + 1):
        for x in range(int(cx - r - width), int(cx + r + width) + 1):
            d = math.hypot(x - cx, y - cy)
            if abs(d - r) <= width / 2:
                ang = math.degrees(math.atan2(y - cy, x - cx)) % 360
                rel = (ang - a0) % 360
                if rel <= (a1 - a0) % 360 or a1 - a0 >= 360:
                    if dash and int(rel // dash) % 2:
                        continue
                    blend(x, y, color, alpha)


def polygon(points, color, alpha=255):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    n = len(points)
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        for x in range(max(0, int(min(xs))), min(W, int(max(xs)) + 1)):
            inside = False
            j = n - 1
            for i in range(n):
                xi, yi = points[i]
                xj, yj = points[j]
                if (yi > y) != (yj > y) and \
                        x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                blend(x, y, color, alpha)


def thick_line(x0, y0, x1, y1, width, color, alpha=255):
    r = width / 2
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1
    for y in range(int(min(y0, y1) - r), int(max(y0, y1) + r) + 1):
        for x in range(int(min(x0, x1) - r), int(max(x0, x1) + r) + 1):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
            if math.hypot(x - (x0 + t * dx), y - (y0 + t * dy)) <= r:
                blend(x, y, color, alpha)


def sparkle(cx, cy, r, color):
    polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22),
             (cx + r, cy), (cx + r * 0.22, cy + r * 0.22),
             (cx, cy + r), (cx - r * 0.22, cy + r * 0.22),
             (cx - r, cy), (cx - r * 0.22, cy - r * 0.22)], color)


# palette
INK = (43, 32, 38)
CREAM = (255, 243, 214)
GOLD = (255, 190, 60)
CHEESE = (255, 201, 71)
CRUST = (214, 138, 62)
PEP = (190, 52, 48)


def background():
    for y in range(H):
        t = y / H
        color = (int(122 + 60 * t), int(62 + 34 * t), int(74 + 20 * t))
        fill_rect(0, y, W, y + 1, color)
    # wall picture frames, kept simple
    fill_rect(70, 60, 300, 210, (90, 48, 62))
    fill_rect(86, 76, 284, 194, (238, 205, 160))
    circle(185, 135, 42, CHEESE)
    polygon([(185, 100), (150, 160), (220, 160)], PEP)
    fill_rect(724, 60, 954, 210, (90, 48, 62))
    fill_rect(740, 76, 938, 194, (238, 205, 160))
    ellipse(839, 140, 70, 34, (150, 90, 60))
    circle(800, 118, 16, PEP)
    circle(855, 112, 16, PEP)
    circle(880, 132, 16, PEP)


def table():
    ellipse(512, 600, 500, 380, (96, 54, 34))
    ellipse(512, 585, 500, 380, (150, 92, 52))
    ellipse(512, 575, 455, 338, (172, 110, 64))
    # spotlight on the prize
    circle(512, 520, 275, (255, 226, 150), alpha=70)
    circle(512, 520, 215, (255, 236, 180), alpha=70)


def empty_plate(cx, cy):
    ellipse(cx, cy, 92, 58, (210, 205, 200))
    ellipse(cx, cy - 4, 92, 58, CREAM)
    ellipse(cx, cy - 4, 62, 38, (240, 226, 196))
    for dx, dy in ((-30, 6), (18, -12), (36, 14), (-6, 18)):
        circle(cx + dx, cy + dy, 5, CRUST)
    circle(cx + 8, cy - 2, 7, (200, 90, 50), alpha=160)


def pizza_pan():
    circle(512, 528, 198, (70, 70, 82))
    circle(512, 520, 198, (105, 108, 122))
    circle(512, 520, 176, (196, 198, 205))
    circle(512, 520, 164, (222, 222, 226))
    # grease ghosts of slices past
    for ang in (200, 255, 310, 20, 130):
        x = 512 + 105 * math.cos(math.radians(ang))
        y = 520 + 105 * math.sin(math.radians(ang))
        ellipse(x, y, 52, 34, (214, 180, 120), alpha=110)
    for dx, dy in ((-120, -40), (90, -110), (130, 60), (-90, 110), (30, 140)):
        circle(512 + dx, 520 + dy, 6, CRUST)
    ring(512, 520, 232, 7, GOLD, alpha=220, dash=14)
    # THE slice: tip up, crust arc down
    polygon([(512, 392), (428, 596), (596, 596)], CHEESE)
    ellipse(512, 596, 86, 40, CHEESE)
    # cheese drips
    for x, ln in ((470, 46), (512, 62), (552, 40)):
        thick_line(x, 560, x, 560 + ln, 17, CHEESE)
        circle(x, 560 + ln, 10, CHEESE)
    # crust
    ring(512, 528, 108, 32, CRUST, a0=39, a1=141)
    ring(512, 528, 108, 12, (232, 168, 92), a0=45, a1=135)
    # slice edges
    thick_line(512, 392, 432, 592, 7, (232, 168, 60))
    thick_line(512, 392, 592, 592, 7, (232, 168, 60))
    # pepperoni + basil
    for x, y, r in ((512, 470, 27), (472, 548, 24), (552, 548, 24)):
        circle(x, y, r, PEP)
        circle(x, y, r - 6, (205, 72, 62))
        circle(x - 7, y - 7, 5, (235, 130, 110))
    for x, y in ((486, 508), (540, 505), (512, 585)):
        ellipse(x, y, 13, 8, (62, 140, 72))
    sparkle(512, 348, 34, (255, 240, 170))
    sparkle(330, 430, 22, (255, 240, 170))
    sparkle(700, 440, 26, (255, 240, 170))
    sparkle(655, 640, 18, (255, 240, 170))


def hand(cx, cy, skin, angle_deg):
    """Hovering hand: palm + four reaching fingers toward angle."""
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    for i, (off, ln) in enumerate(((-27, 52), (-9, 64), (9, 60), (27, 46))):
        sx, sy = cx + vx * off, cy + vy * off
        thick_line(sx, sy, sx + ux * ln, sy + uy * ln, 17, skin)
        circle(sx + ux * ln, sy + uy * ln, 9, skin)
    # thumb
    sx, sy = cx + vx * 34, cy + vy * 34
    thick_line(sx, sy, sx + ux * 34 + vx * 16, sy + uy * 34 + vy * 16, 16, skin)
    ellipse(cx, cy, 40, 34, skin)


def arm(sx, sy, hx, hy, shirt, skin, angle_deg):
    mx, my = sx + (hx - sx) * 0.45, sy + (hy - sy) * 0.45
    thick_line(sx, sy, mx, my, 62, shirt)
    thick_line(mx, my, hx, hy, 40, skin)
    hand(hx, hy, skin, angle_deg)


def face(cx, cy, r, skin, look_dx, look_dy, mouth, glasses=False):
    circle(cx, cy, r, skin)
    # ears
    circle(cx - r, cy + 6, r * 0.2, skin)
    circle(cx + r, cy + 6, r * 0.2, skin)
    # nose
    thick_line(cx, cy + r * 0.08, cx - r * 0.08, cy + r * 0.3, 7,
               tuple(max(0, c - 45) for c in skin))
    # eyes locked on the slice
    for sgn in (-1, 1):
        ex, ey = cx + sgn * r * 0.36, cy - r * 0.12
        ellipse(ex, ey, r * 0.21, r * 0.24, (255, 255, 255))
        circle(ex + look_dx, ey + look_dy, r * 0.1, INK)
        circle(ex + look_dx + 4, ey + look_dy - 4, r * 0.035, (255, 255, 255))
        # raised eyebrow
        thick_line(ex - r * 0.2, ey - r * 0.42, ex + r * 0.2,
                   ey - r * 0.48, 9, INK)
        if glasses:
            ring(ex, ey, r * 0.3, 7, INK)
    if glasses:
        thick_line(cx - r * 0.1, cy - r * 0.14, cx + r * 0.1,
                   cy - r * 0.14, 7, INK)
    # blush / tension cheeks
    ellipse(cx - r * 0.55, cy + r * 0.32, r * 0.2, r * 0.12,
             (240, 130, 110), alpha=110)
    ellipse(cx + r * 0.55, cy + r * 0.32, r * 0.2, r * 0.12,
             (240, 130, 110), alpha=110)
    my = cy + r * 0.52
    if mouth == "grin":  # fake-casual teeth
        fill_rect(int(cx - r * 0.34), int(my - r * 0.1),
                  int(cx + r * 0.34), int(my + r * 0.16), (255, 255, 255))
        ring(cx, my - r * 0.28, r * 0.42, 7, INK, a0=25, a1=155)
        for i in range(-2, 3):
            thick_line(cx + i * r * 0.14, my - r * 0.08,
                       cx + i * r * 0.14, my + r * 0.14, 4, (190, 190, 190))
    elif mouth == "o":
        ellipse(cx, my, r * 0.14, r * 0.18, (120, 50, 55))
    elif mouth == "tight":
        thick_line(cx - r * 0.3, my, cx + r * 0.3, my - r * 0.05, 8, INK)
        thick_line(cx + r * 0.3, my - r * 0.05, cx + r * 0.4,
                   my - r * 0.16, 8, INK)
    else:  # wobble
        for i in range(24):
            x = cx - r * 0.32 + i * r * 0.028
            y = my + math.sin(i * 1.4) * r * 0.05
            circle(x, y, 5, INK)
def sweat(cx, cy, r):
    sx, sy = cx + r * 0.98, cy - r * 0.5
    polygon([(sx, sy - 26), (sx - 13, sy + 8), (sx + 13, sy + 8)],
             (130, 200, 245))
    circle(sx, sy + 10, 13, (130, 200, 245))
    circle(sx - 4, sy + 4, 4, (220, 245, 255))


def characters():
    # top-left: bun hair, grin
    face(185, 235, 98, (244, 194, 150), 13, 9, "grin")
    ring(185, 225, 100, 44, (46, 34, 40), a0=180, a1=360)
    circle(185, 118, 38, (46, 34, 40))
    sweat(185, 235, 98)
    # top-right: curly hair, tight mouth
    face(845, 235, 98, (166, 106, 72), -13, 9, "tight")
    for dx, dy, r in ((-80, -55, 42), (-40, -85, 46), (10, -92, 48),
                      (58, -80, 44), (88, -45, 40), (-95, -10, 34),
                      (98, -5, 34)):
        circle(845 + dx, 235 + dy, r, (38, 28, 26))
    sweat(845, 235, 98)
    # arms reaching over the table, hands frozen short of the pan
    arm(255, 430, 352, 408, (52, 130, 150), (244, 194, 150), 18)
    arm(770, 430, 672, 398, (196, 84, 64), (166, 106, 72), 162)
    # fork poised in top-right hand
    thick_line(668, 392, 606, 448, 9, (200, 205, 215))
    for off in (-12, 0, 12):
        thick_line(606 + off * 0.4, 448 + off * 0.4,
                   578 + off * 0.4, 472 + off * 0.4, 6, (200, 205, 215))
    # bottom foreground diners (backs of shoulders + turned faces)
    ellipse(150, 1010, 210, 190, (92, 74, 160))    # purple, bottom-left
    ellipse(880, 1010, 210, 190, (64, 150, 92))    # green, bottom-right
    face(168, 812, 104, (250, 214, 178), 13, -11, "o")
    # blonde bob
    ring(168, 800, 106, 40, (238, 190, 84), a0=170, a1=370)
    ellipse(66, 830, 30, 78, (238, 190, 84))
    ellipse(272, 830, 30, 78, (238, 190, 84))
    sweat(168, 812, 104)
    face(862, 812, 104, (198, 138, 96), -13, -11, "wobble", glasses=True)
    # bald shine + side hair
    ellipse(830, 738, 34, 16, (232, 188, 150), alpha=200)
    ellipse(758, 820, 24, 62, (90, 80, 78))
    ellipse(966, 820, 24, 62, (90, 80, 78))
    sweat(862, 812, 104)
    # creeping foreground hands
    arm(245, 905, 362, 682, (92, 74, 160), (250, 214, 178), -38)
    arm(790, 905, 668, 688, (64, 150, 92), (198, 138, 96), 218)


def draw():
    background()
    # bodies first, then table over them: redraw order handled in parts
    ellipse(185, 470, 150, 190, (52, 130, 150))
    ellipse(845, 470, 150, 190, (196, 84, 64))
    table()
    empty_plate(215, 585)
    empty_plate(810, 585)
    empty_plate(300, 845)
    empty_plate(725, 850)
    pizza_pan()
    characters()


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    Path(path).write_bytes(png)


def main():
    draw()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    write_png(out_dir / "entry.png")


if __name__ == "__main__":
    main()
