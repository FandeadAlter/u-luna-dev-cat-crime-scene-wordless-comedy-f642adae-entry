#!/usr/bin/env python3
"""The Pawprints End at the Cat.

A wordless comic illustration rendered with the Python standard library only.
A proud tabby sits beside an overturned flowerpot; a trail of muddy
pawprints leads straight from the spilled soil to the cat, which wears a
tilted halo and its most innocent expression. No text anywhere.

Output: /output/entry.png (1024x1024, well under 1 MiB).
Falls back to ./output/entry.png when /output is not writable.
"""

import math
import os
import struct
import zlib

# ---------------------------------------------------------------- canvas ---
SS = 2                      # supersampling factor for smooth edges
W = H = 1024                # final image size
CW, CH = W * SS, H * SS     # internal canvas size
buf = bytearray(CW * CH * 3)


def _put(x, y, rgb, alpha):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = rgb
        else:
            inv = 1.0 - alpha
            buf[i] = int(buf[i] * inv + rgb[0] * alpha)
            buf[i + 1] = int(buf[i + 1] * inv + rgb[1] * alpha)
            buf[i + 2] = int(buf[i + 2] * inv + rgb[2] * alpha)


def rect(x0, y0, x1, y1, rgb, alpha=1.0):
    x0, y0, x1, y1 = (int(v * SS) for v in (x0, y0, x1, y1))
    x0, x1 = max(0, x0), min(CW, x1)
    y0, y1 = max(0, y0), min(CH, y1)
    if alpha >= 1.0:
        row = bytes(rgb) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * CW + x0) * 3
            buf[i:i + len(row)] = row
    else:
        for y in range(y0, y1):
            for x in range(x0, x1):
                _put(x, y, rgb, alpha)


def ellipse(cx, cy, rx, ry, rgb, alpha=1.0, rot=0.0):
    """Filled ellipse, optionally rotated (radians)."""
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    reach = int(max(rx, ry)) + 2
    cosr, sinr = math.cos(-rot), math.sin(-rot)
    for y in range(int(cy) - reach, int(cy) + reach + 1):
        for x in range(int(cx) - reach, int(cx) + reach + 1):
            dx, dy = x - cx, y - cy
            u = dx * cosr - dy * sinr
            v = dx * sinr + dy * cosr
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                _put(x, y, rgb, alpha)


def circle(cx, cy, r, rgb, alpha=1.0):
    ellipse(cx, cy, r, r, rgb, alpha)


def ring(cx, cy, rx, ry, width, rgb, alpha=1.0, rot=0.0):
    """Ellipse outline: stamp small discs along the parametric curve."""
    steps = max(60, int(2 * math.pi * max(rx, ry)))
    cosr, sinr = math.cos(rot), math.sin(rot)
    for s in range(steps + 1):
        t = 2 * math.pi * s / steps
        u, v = rx * math.cos(t), ry * math.sin(t)
        x = cx + u * cosr - v * sinr
        y = cy + u * sinr + v * cosr
        circle(x, y, width / 2, rgb, alpha)


def polygon(points, rgb, alpha=1.0):
    pts = [(x * SS, y * SS) for x, y in points]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                _put(x, y, rgb, alpha)


def stroke(points, width, rgb, alpha=1.0):
    """Thick polyline with round joints/caps."""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(dist * 2))
        for s in range(steps + 1):
            t = s / steps
            circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, rgb, alpha)


def curve(p0, p1, p2, width, rgb, alpha=1.0):
    """Quadratic Bezier stroke."""
    pts = []
    for s in range(61):
        t = s / 60
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    stroke(pts, width, rgb, alpha)


# --------------------------------------------------------------- palette ---
WALL = (250, 233, 205)
WALL_SHADE = (243, 218, 182)
FLOOR = (196, 141, 92)
FLOOR_DARK = (170, 116, 70)
BASEBOARD = (255, 248, 235)
RUG = (94, 158, 152)
RUG_RING = (240, 226, 190)
TERRA = (198, 102, 66)
TERRA_DARK = (164, 76, 47)
TERRA_LIGHT = (219, 130, 90)
SOIL = (92, 62, 42)
SOIL_DARK = (70, 45, 30)
LEAF = (86, 160, 84)
LEAF_DARK = (58, 128, 66)
PETAL = (244, 130, 168)
FLOWER_CORE = (250, 199, 84)
FUR = (238, 156, 74)
FUR_DARK = (205, 116, 48)
CREAM = (255, 240, 218)
PINK = (242, 148, 158)
INK = (52, 38, 34)
EYE_GREEN = (88, 168, 96)
GOLD = (246, 196, 74)
SHADOW = (120, 80, 55)


# ----------------------------------------------------------------- scene ---
def draw_room():
    rect(0, 0, W, 618, WALL)
    # soft wall panels / picture-frame rectangles (blank, wordless)
    for x in (70,):
        rect(x, 90, x + 150, 300, WALL_SHADE)
        rect(x + 12, 102, x + 138, 288, (253, 242, 220))
    circle(145, 180, 42, (246, 205, 130))            # little sun in frame
    rect(0, 592, W, 624, BASEBOARD)
    rect(0, 618, W, 626, (222, 205, 180))
    rect(0, 626, W, H, FLOOR)
    for i, y in enumerate(range(690, H, 64)):        # floor planks
        rect(0, y, W, y + 5, FLOOR_DARK)
        offset = 180 if i % 2 else 620
        rect(offset, y - 59, offset + 5, y, FLOOR_DARK)
    # rug
    ellipse(512, 856, 448, 148, RUG)
    ring(512, 856, 448, 148, 10, RUG_RING)
    ring(512, 856, 392, 120, 6, RUG_RING, alpha=0.65)


def draw_pot_and_plant():
    ellipse(235, 800, 135, 22, SHADOW, alpha=0.22)
    # spilled soil mound + scattered crumbs, spilling to the right
    ellipse(392, 792, 118, 36, SOIL)
    ellipse(360, 776, 74, 28, SOIL_DARK)
    for x, y, r in [(486, 812, 9), (512, 782, 7), (452, 828, 8), (300, 824, 8),
                    (540, 816, 6), (418, 838, 7), (262, 798, 7), (500, 842, 6)]:
        circle(x, y, r, SOIL)
    # fallen plant: stem sprawling right, leaves, one pink flower face-up
    curve((318, 700), (420, 660), (492, 724), 11, LEAF_DARK)
    for cx, cy, rot in [(372, 664, -0.7), (420, 690, 0.5), (452, 660, -0.4),
                        (398, 716, 0.9), (470, 712, 0.2)]:
        ellipse(cx, cy, 42, 17, LEAF, rot=rot)
        ellipse(cx, cy, 30, 9, LEAF_DARK, alpha=0.55, rot=rot)
    for k in range(6):                                # petals
        a = k * math.pi / 3
        circle(508 + 30 * math.cos(a), 736 + 30 * math.sin(a), 24, PETAL)
    circle(508, 736, 20, FLOWER_CORE)
    # overturned pot, opening facing right
    polygon([(148, 650), (294, 608), (306, 770), (148, 754)], TERRA)
    polygon([(148, 650), (294, 608), (298, 656), (148, 690)], TERRA_LIGHT)
    stroke([(196, 640), (198, 760)], 11, TERRA_DARK, alpha=0.65)
    stroke([(252, 622), (258, 766)], 11, TERRA_DARK, alpha=0.65)
    stroke([(168, 700), (196, 722), (182, 748)], 5, TERRA_DARK, alpha=0.8)  # crack
    ellipse(148, 702, 19, 52, TERRA_DARK)             # base end
    ellipse(302, 687, 40, 90, TERRA_DARK)             # rim
    ellipse(306, 687, 27, 72, SOIL_DARK)              # soil inside rim
    ellipse(300, 660, 16, 34, SOIL)


def pawprint(cx, cy, angle, scale=1.0):
    """One muddy print: main pad + four toes, rotated to the walking line."""
    cosr, sinr = math.cos(angle), math.sin(angle)

    def place(u, v):
        return cx + (u * cosr - v * sinr) * scale, cy + (u * sinr + v * cosr) * scale

    x, y = place(0, 8)
    ellipse(x, y, 21 * scale, 16 * scale, SOIL_DARK, alpha=0.95, rot=angle)
    for u, v in [(-23, -14), (-8, -23), (8, -23), (23, -14)]:
        x, y = place(u, v)
        ellipse(x, y, 9 * scale, 11.5 * scale, SOIL_DARK, alpha=0.95, rot=angle)


def draw_trail():
    # S-curve of prints from the soil spill to the cat's front paws,
    # alternating left/right of the walking line like real steps.
    steps = [
        (398, 848), (462, 902), (538, 938), (612, 944), (672, 922),
    ]
    for i, (x, y) in enumerate(steps):
        nxt = steps[min(i + 1, len(steps) - 1)]
        prv = steps[max(i - 1, 0)]
        angle = math.atan2(nxt[1] - prv[1], nxt[0] - prv[0]) + math.pi / 2
        pawprint(x, y, angle, scale=0.98 + 0.04 * i)


def draw_cat():
    cx = 748
    ellipse(cx, 922, 195, 28, SHADOW, alpha=0.20)
    # haunches + pear-shaped sitting body
    ellipse(cx - 138, 812, 86, 108, FUR)
    ellipse(cx + 138, 812, 86, 108, FUR)
    ellipse(cx, 706, 168, 212, FUR)
    ellipse(cx, 742, 104, 158, CREAM)                 # chest/belly
    # body stripes peeking at the sides
    for side in (-1, 1):
        for y in (640, 706, 772):
            stroke([(cx + side * 150, y), (cx + side * 112, y + 16)],
                   17, FUR_DARK, alpha=0.85)
    # straight front legs, paws planted proudly side by side
    for side in (-1, 1):
        lx = cx + side * 56
        rect(lx - 30, 700, lx + 30, 892, FUR)
        ellipse(lx, 706, 30, 26, FUR)
        stroke([(lx - 30, 716), (lx - 30, 884)], 6, FUR_DARK, alpha=0.45)
        stroke([(lx + 30, 716), (lx + 30, 884)], 6, FUR_DARK, alpha=0.45)
        ellipse(lx, 902, 44, 26, CREAM)
        for toe in (-16, 0, 16):
            stroke([(lx + toe, 886), (lx + toe, 902)], 5, FUR_DARK, alpha=0.7)
    # tail curling out on the floor to the right, striped, cream tip
    curve((868, 812), (1032, 872), (918, 952), 48, FUR)
    for x, y in [(952, 896), (940, 932)]:
        stroke([(x - 20, y - 12), (x + 18, y + 14)], 14, FUR_DARK)
    ellipse(912, 952, 34, 22, CREAM)
    # muddy evidence on the left paw (the one that did it)
    ellipse(cx - 56, 910, 30, 15, SOIL, alpha=0.85)
    circle(cx - 84, 896, 9, SOIL)
    circle(cx - 30, 894, 8, SOIL)
    # ears
    for side in (-1, 1):
        polygon([(cx + side * 118, 372), (cx + side * 142, 238),
                 (cx + side * 34, 316)], FUR)
        polygon([(cx + side * 104, 348), (cx + side * 120, 272),
                 (cx + side * 56, 316)], PINK)
    # head, chin up
    circle(cx, 438, 148, FUR)
    ellipse(cx, 512, 92, 66, CREAM)                   # muzzle/chin
    # forehead + cheek stripes
    for dx in (-52, 0, 52):
        stroke([(cx + dx, 300), (cx + dx, 348)], 16, FUR_DARK, alpha=0.9)
    for side in (-1, 1):
        for y in (452, 492):
            stroke([(cx + side * 140, y), (cx + side * 104, y + 8)],
                   13, FUR_DARK, alpha=0.8)
    # wide innocent eyes, gazing slightly up at the viewer
    for side in (-1, 1):
        ex = cx + side * 58
        circle(ex, 436, 37, (255, 255, 255))
        circle(ex, 430, 27, EYE_GREEN)
        circle(ex, 428, 15, INK)
        circle(ex - 9, 416, 8, (255, 255, 255))
        circle(ex + 10, 444, 4, (255, 255, 255))
        curve((ex - 34, 396), (ex, 374), (ex + 34, 396), 8, FUR_DARK)  # raised brow
    # nose + tiny "who, me?" mouth
    polygon([(cx - 17, 492), (cx + 17, 492), (cx, 514)], PINK)
    curve((cx, 514), (cx - 4, 532), (cx - 26, 534), 7, INK)
    curve((cx, 514), (cx + 4, 532), (cx + 26, 534), 7, INK)
    # whiskers
    for side in (-1, 1):
        for dy, tilt in [(-14, -22), (2, 0), (18, 22)]:
            stroke([(cx + side * 62, 500 + dy),
                    (cx + side * 196, 500 + dy + tilt)], 5, (198, 162, 130),
                   alpha=0.95)
    # blush + a smudge of soil on one cheek
    ellipse(cx - 104, 512, 26, 15, PINK, alpha=0.55)
    ellipse(cx + 104, 512, 26, 15, PINK, alpha=0.55)
    ellipse(cx - 98, 532, 16, 10, SOIL, alpha=0.65, rot=-0.4)
    # a leaf stuck on the head, from the plant
    ellipse(cx - 96, 322, 40, 16, LEAF, rot=-0.6)
    stroke([(cx - 128, 338), (cx - 64, 306)], 5, LEAF_DARK)
    # tilted halo: clearly an angel, obviously innocent
    ring(cx + 6, 222, 96, 24, 15, GOLD, rot=-0.10)
    ring(cx + 6, 222, 96, 24, 6, (255, 226, 140), rot=-0.10)


# ------------------------------------------------------------------- png ---
def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    acc[0] += buf[i]
                    acc[1] += buf[i + 1]
                    acc[2] += buf[i + 2]
            o = (y * W + x) * 3
            n = SS * SS
            out[o], out[o + 1], out[o + 2] = acc[0] // n, acc[1] // n, acc[2] // n
    return bytes(out)


def write_png(path, pixels):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + pixels[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw_room()
    draw_pot_and_plant()
    draw_trail()
    draw_cat()
    pixels = downsample()
    try:
        size = write_png("/output/entry.png", pixels)
        print(f"wrote /output/entry.png ({W}x{H}, {size} bytes)")
    except OSError:
        size = write_png(os.path.join("output", "entry.png"), pixels)
        print(f"wrote output/entry.png ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()
