#!/usr/bin/env python3
"""Wordless comic: a proud cat beside the flowerpot it definitely knocked over.

Deterministic PIL illustration, no text anywhere. Writes /output/entry.png
(1024x1024) in the grader; falls back to ./entry.png when /output is absent.
"""
import math
import os
import random

from PIL import Image, ImageDraw

S = 2                      # supersample factor
W = H = 1024
OUT = (255, 243, 214)      # wall cream
INK = (74, 44, 32)         # warm dark outline
ORANGE = (244, 145, 52)
ORANGE_D = (214, 105, 32)
CREAM = (255, 236, 205)
PINK = (244, 140, 150)
TERRA = (196, 88, 52)
TERRA_D = (160, 64, 38)
SOIL = (96, 62, 38)
SOIL_D = (70, 42, 26)
GREEN = (74, 160, 82)
GREEN_D = (46, 120, 62)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def ellipse(d, b, fill, outline=INK, width=7):
    d.ellipse(box(*b), fill=fill, outline=outline, width=sc(width) if outline else 1)


def poly(d, seq, fill, outline=INK, width=7):
    d.polygon(pts(seq), fill=fill)
    if outline:
        d.line(pts(seq + [seq[0]]), fill=outline, width=sc(width), joint="curve")


def line(d, seq, fill, width=7):
    d.line(pts(seq), fill=fill, width=sc(width), joint="curve")
    for x, y in (seq[0], seq[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def thick_path(d, seq, fill, width):
    r = width / 2
    for x, y in seq:
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def bez(p0, p1, p2, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        out.append((x, y))
    return out


def leaf(d, cx, cy, length, angle_deg, fill=GREEN):
    """Pointed leaf centred at (cx,cy) pointing along angle."""
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    tip = (cx + ux * length / 2, cy + uy * length / 2)
    base = (cx - ux * length / 2, cy - uy * length / 2)
    w = length * 0.24
    left = bez(base, (cx + vx * w, cy + vy * w), tip, 24)
    right = bez(tip, (cx - vx * w, cy - vy * w), base, 24)
    poly(d, left + right, fill, width=6)
    line(d, [base, tip], GREEN_D, 4)


def pawprint(d, cx, cy, size, angle_deg, fill=SOIL_D):
    """Soil pawprint: main pad + four toes, rotated."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)

    def rot(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    pad = [rot(size * 0.52 * math.cos(t), size * 0.40 * math.sin(t) + size * 0.18)
           for t in [i * math.pi / 16 for i in range(33)]]
    d.polygon(pts(pad), fill=fill)
    for dx, dy, r in [(-0.46, -0.30, 0.16), (-0.16, -0.46, 0.17),
                      (0.16, -0.46, 0.17), (0.46, -0.30, 0.16)]:
        x, y = rot(dx * size, dy * size)
        rr = r * size
        d.ellipse(box(x - rr, y - rr, x + rr, y + rr), fill=fill)


def draw():
    img = Image.new("RGB", (sc(W), sc(H)), OUT)
    d = ImageDraw.Draw(img)
    rng = random.Random(7)

    # ---- room: wall, wainscot line, wooden floor, rug ----
    for y in range(0, 730, 4):                      # soft wall gradient
        t = y / 730
        c = tuple(int(OUT[i] + (246 - OUT[i]) * t) if i == 0 else
                  int(OUT[i] + (222 - OUT[i]) * t) if i == 1 else
                  int(OUT[i] + (182 - OUT[i]) * t) for i in range(3))
        d.rectangle(box(0, y, W, y + 4), fill=c)
    d.rectangle(box(0, 712, W, 742), fill=(232, 204, 164))          # baseboard
    line(d, [(0, 712), (W, 712)], (198, 164, 120), 5)
    d.rectangle(box(0, 742, W, H), fill=(196, 138, 88))            # floor
    for i, y in enumerate(range(742, H, 58)):
        line(d, [(0, y), (W, y)], (168, 110, 66), 5)
        for x in range((i % 2) * 180 + 60, W, 360):
            line(d, [(x, y), (x - 26, y + 58)], (168, 110, 66), 5)
    ellipse(d, (70, 800, 980, 1006), (122, 168, 178), outline=(92, 134, 146), width=8)
    ellipse(d, (118, 826, 932, 982), (146, 190, 198), outline=None)

    # picture frame on wall: plain sun disc, no lettering
    d.rounded_rectangle(box(84, 78, 316, 300), radius=sc(14),
                        fill=(255, 252, 240), outline=(150, 104, 66), width=sc(12))
    ellipse(d, (128, 116, 196, 184), (250, 196, 74), outline=None)
    poly(d, [(84, 300), (176, 204), (244, 266), (282, 228), (316, 254), (316, 300)],
         (140, 186, 140), outline=None)

    ellipse(d, (396, 128, 540, 272), (255, 252, 240), outline=(150, 104, 66), width=10)
    for ang in range(0, 360, 30):
        x1 = 468 + 56 * math.cos(math.radians(ang)); y1 = 200 + 56 * math.sin(math.radians(ang))
        x2 = 468 + 64 * math.cos(math.radians(ang)); y2 = 200 + 64 * math.sin(math.radians(ang))
        line(d, [(x1, y1), (x2, y2)], (150, 104, 66), 5)
    line(d, [(468, 200), (468, 158)], INK, 8)
    line(d, [(468, 200), (502, 216)], INK, 8)
    ellipse(d, (460, 192, 476, 208), TERRA, outline=None)

    # ---- soil spill (under everything on the floor) ----
    spill = [(180, 848), (244, 792), (368, 772), (492, 790), (574, 832),
             (584, 880), (512, 920), (384, 936), (252, 922), (182, 890)]
    poly(d, spill, SOIL, outline=SOIL_D, width=6)
    ellipse(d, (252, 800, 492, 892), (112, 74, 46), outline=None)
    for _ in range(90):                              # soil crumbs
        x, y = rng.uniform(170, 590), rng.uniform(780, 930)
        r = rng.uniform(3, 9)
        ellipse(d, (x - r, y - r * 0.7, x + r, y + r * 0.7),
                rng.choice([SOIL_D, SOIL, (128, 88, 54)]), outline=None)

    # ---- overturned flowerpot, lying on its side, mouth facing right ----
    # body: tapered tube from base (left) to rim (right), slightly tilted
    poly(d, [(140, 724), (330, 742), (330, 892), (140, 838)], TERRA, width=8)
    poly(d, [(140, 724), (330, 742), (330, 792), (140, 762)], (214, 110, 68), outline=None)
    ellipse(d, (102, 718, 178, 844), TERRA_D, width=8)               # base disc
    ellipse(d, (118, 740, 162, 822), (178, 76, 46), outline=None)
    # rim band + dark mouth with soil inside
    poly(d, [(318, 730), (392, 744), (392, 902), (318, 904)], TERRA_D, width=8)
    ellipse(d, (352, 740, 432, 906), (88, 52, 34), width=8)
    ellipse(d, (370, 762, 418, 884), SOIL_D, outline=None)
    # crack on the pot
    line(d, [(196, 756), (228, 792), (206, 824), (240, 856)], TERRA_D, 6)
    # a shard on the floor
    poly(d, [(470, 918), (528, 900), (544, 932), (496, 948)], TERRA, width=6)

    # ---- plant spilling out: bent stems, askew leaves, one droopy flower ----
    stems = [((398, 800), (500, 700), (612, 706)),
             ((398, 836), (520, 806), (636, 852)),
             ((390, 776), (452, 656), (540, 600))]
    for p0, p1, p2 in stems:
        line(d, bez(p0, p1, p2), GREEN_D, 9)
    leaf(d, 612, 700, 128, -18)
    leaf(d, 556, 648, 104, -58)
    leaf(d, 640, 856, 118, 22)
    leaf(d, 540, 600, 108, -96)
    leaf(d, 486, 736, 92, 128, fill=(92, 178, 96))
    leaf(d, 452, 884, 96, 48, fill=(92, 178, 96))
    # droopy flower at the end of the top stem
    for ang in range(0, 360, 60):
        fx = 548 + 30 * math.cos(math.radians(ang))
        fy = 566 + 30 * math.sin(math.radians(ang))
        ellipse(d, (fx - 24, fy - 24, fx + 24, fy + 24), (244, 120, 150), width=5)
    ellipse(d, (528, 546, 568, 586), (250, 200, 70), width=5)
    # loose leaves on the floor
    leaf(d, 596, 946, 84, 12)
    leaf(d, 300, 956, 78, -24, fill=(92, 178, 96))

    # ---- pawprint trail: from the spill, straight to the cat ----
    trail = [(446, 936, 38, 38), (530, 962, 39, 48), (612, 938, 40, 40),
             (688, 964, 40, 50)]
    for x, y, s, a in trail:
        pawprint(d, x, y, s, a)

    # ============================ THE CAT ============================
    # tail curling around the front, tip flicking up at the right
    tail = bez((872, 880), (980, 900), (966, 760)) + bez((966, 760), (960, 668), (902, 640))[1:]
    thick_path(d, tail, INK, 62)
    thick_path(d, tail, ORANGE, 46)
    ellipse(d, (872, 606, 936, 676), CREAM, width=7)  # pale tail tip

    # haunches + proud upright body (pear, chest out)
    ellipse(d, (596, 742, 748, 946), ORANGE, width=8)       # left haunch
    ellipse(d, (756, 742, 908, 946), ORANGE, width=8)       # right haunch
    body = (bez((640, 930), (606, 640), (700, 500)) +
            bez((700, 500), (752, 448), (806, 500))[1:] +
            bez((806, 500), (900, 640), (866, 930))[1:])
    poly(d, body, ORANGE, width=8)
    # cream chest bib, puffed out
    chest = (bez((700, 880), (678, 660), (716, 540)) +
             bez((716, 540), (753, 508), (790, 540))[1:] +
             bez((790, 540), (828, 660), (806, 880))[1:] +
             bez((806, 880), (753, 908), (700, 880))[1:])
    poly(d, chest, CREAM, outline=None)
    # body stripes
    for x, y, a in [(672, 640, -30), (666, 716, -18), (834, 640, 30), (840, 716, 18)]:
        dx, dy = 22 * math.cos(math.radians(a)), 22 * math.sin(math.radians(a))
        line(d, [(x - dx, y - dy), (x + dx, y + dy)], ORANGE_D, 13)

    # front legs: left planted straight, right RAISED and soil-dusted
    d.rounded_rectangle(box(688, 742, 740, 934), radius=sc(24),
                        fill=ORANGE, outline=INK, width=sc(7))
    ellipse(d, (678, 916, 752, 962), CREAM, width=7)        # planted paw
    for x in (700, 722):
        line(d, [(x, 928), (x, 950)], INK, 5)
    # raised foreleg, bent, paw held up like a tiny trophy
    leg = bez((800, 760), (872, 724), (876, 632))
    thick_path(d, leg, INK, 58)
    thick_path(d, leg, ORANGE, 42)
    ellipse(d, (832, 560, 922, 648), CREAM, width=7)        # raised paw
    for dx in (-26, 0, 26):                                  # toe beans
        ellipse(d, (877 + dx - 11, 576, 877 + dx + 11, 600), PINK, outline=None)
    ellipse(d, (860, 602, 894, 634), PINK, outline=None)
    for x, y, r in [(846, 606, 7), (906, 626, 8), (862, 640, 6)]:
        ellipse(d, (x - r, y - r, x + r, y + r), SOIL, outline=None)  # soil on paw

    # ---- head: big, chin lifted, eyes sliding away from the mess ----
    # ears first
    poly(d, [(636, 330), (612, 176), (736, 252)], ORANGE, width=8)
    poly(d, [(652, 306), (640, 216), (712, 262)], PINK, outline=None)
    poly(d, [(870, 330), (894, 176), (770, 252)], ORANGE, width=8)
    poly(d, [(854, 306), (866, 216), (794, 262)], PINK, outline=None)
    ellipse(d, (606, 238, 900, 548), ORANGE, width=9)       # head
    # forehead stripes
    for x in (706, 753, 800):
        line(d, [(x, 262), (x + (x - 753) // 6, 312)], ORANGE_D, 13)
    # cream muzzle
    ellipse(d, (678, 420, 828, 540), CREAM, outline=None)
    # eyes: half-lidded, pupils slid up-left, away from the pot
    for cx in (696, 810):
        ellipse(d, (cx - 42, 352, cx + 42, 428), (255, 255, 255), width=7)
        ellipse(d, (cx - 40, 380, cx - 2, 418), (58, 140, 92), outline=None)  # iris
        ellipse(d, (cx - 30, 386, cx - 14, 412), INK, outline=None)           # pupil
        ellipse(d, (cx - 34, 384, cx - 24, 394), (255, 255, 255), outline=None)
        # smug lowered lid
        d.pieslice(box(cx - 44, 344, cx + 44, 432), 180, 360, fill=ORANGE)
        line(d, [(cx - 44, 388), (cx + 44, 388)], INK, 8)
    # raised innocent brows
    line(d, bez((654, 322), (696, 296), (738, 320)), INK, 8)
    line(d, bez((768, 320), (810, 296), (852, 322)), INK, 8)
    # nose + tiny smug mouth
    poly(d, [(736, 442), (770, 442), (753, 466)], PINK, width=5)
    line(d, bez((753, 466), (753, 482), (730, 488)), INK, 6)
    line(d, bez((753, 466), (753, 482), (776, 488)), INK, 6)
    # whiskers
    for dy, tilt in [(-16, -14), (2, 0), (20, 14)]:
        line(d, [(664, 456 + dy), (540, 446 + dy + tilt)], (120, 92, 72), 5)
        line(d, [(842, 456 + dy), (966, 446 + dy + tilt)], (120, 92, 72), 5)
    # evidence: soil smudge on cheek + leaf stuck on head
    for x, y, r in [(648, 470, 11), (668, 492, 8), (634, 496, 7)]:
        ellipse(d, (x - r, y - r, x + r, y + r), SOIL_D, outline=None)
    leaf(d, 828, 238, 104, -38)

    # sparkle of innocence by the lifted chin (shapes only, no lettering)
    for cx, cy, r in [(586, 300, 26), (934, 420, 20)]:
        poly(d, [(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
                 (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
                 (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
                 (cx - r * 0.28, cy - r * 0.28)],
             (250, 206, 84), outline=None)

    return img.resize((W, H), Image.LANCZOS)


def main():
    img = draw()
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    if os.path.isdir("/output"):
        os.makedirs("/output", exist_ok=True)
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
