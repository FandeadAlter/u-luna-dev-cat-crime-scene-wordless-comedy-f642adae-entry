#!/usr/bin/env python3
"""Wordless comedy: proud orange tabby beside an overturned flowerpot.
Deterministic PIL drawing, 1024x1024, no text anywhere."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
random.seed(642)

def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def main():
    img = Image.new("RGB", (W, H), (246, 231, 199))
    d = ImageDraw.Draw(img, "RGBA")
    # warm wall gradient + skirting + floorboards
    for y in range(700):
        d.line([(0, y), (W, y)], fill=lerp((250, 238, 210), (240, 214, 170), y / 700))
    d.rectangle([0, 690, W, 724], fill=(255, 250, 238))
    for y in range(724, H):
        d.line([(0, y), (W, y)], fill=lerp((196, 140, 92), (158, 104, 62), (y - 724) / 300))
    for i, y in enumerate(range(760, H, 52)):
        d.line([(0, y), (W, y)], fill=(140, 92, 54), width=3)
        for x in range((i * 173) % 300, W, 340):
            d.line([(x, y - 52), (x, y)], fill=(140, 92, 54), width=3)
    # sunny window glow, left (no letters, just light)
    d.rounded_rectangle([70, 80, 330, 420], 18, fill=(255, 252, 230), outline=(196, 156, 104), width=14)
    d.line([(200, 80), (200, 420)], fill=(196, 156, 104), width=10)
    d.line([(70, 250), (330, 250)], fill=(196, 156, 104), width=10)
    d.ellipse([105, 110, 175, 180], fill=(255, 214, 92))
    # soft shadows
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.ellipse([120, 790, 560, 900], fill=(70, 40, 20, 70))
    sd.ellipse([540, 800, 940, 930], fill=(70, 40, 20, 80))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(18))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- overturned terracotta pot, lying on its side, mouth facing right ----
    # body: tapered shape rotated visually via polygon
    d.polygon([(205, 700), (215, 835), (430, 800), (435, 665)], fill=(196, 96, 58), outline=(138, 60, 34))
    d.polygon([(205, 700), (215, 835), (300, 822), (300, 688)], fill=(214, 116, 72))
    # rim at mouth (right end)
    d.ellipse([395, 640, 480, 825], fill=(222, 124, 78), outline=(138, 60, 34), width=6)
    d.ellipse([412, 662, 462, 803], fill=(92, 58, 36))
    # base disc (left end)
    d.ellipse([175, 688, 245, 848], fill=(176, 82, 48), outline=(138, 60, 34), width=5)
    # cracks
    d.line([(280, 700), (310, 740), (295, 775), (330, 800)], fill=(120, 52, 30), width=4)
    d.line([(310, 740), (355, 725)], fill=(120, 52, 30), width=3)
    # fallen plant: stem + leaves sprawling from mouth
    d.line([(450, 735), (545, 760), (610, 735)], fill=(62, 128, 62), width=10)
    for cx, cy, ang, s in [(520, 720, -30, 46), (565, 775, 25, 52), (610, 710, -45, 44), (495, 785, 40, 38)]:
        pts = []
        for t in range(0, 361, 20):
            r = s * (0.35 + 0.65 * abs(math.sin(math.radians(t / 2))))
            pts.append((cx + r * math.cos(math.radians(t + ang)), cy + r * 0.45 * math.sin(math.radians(t + ang))))
        d.polygon(pts, fill=(84, 160, 78), outline=(46, 104, 50))
    # soil spill pouring from mouth toward centre
    d.polygon([(440, 760), (640, 800), (700, 865), (520, 885), (420, 840)], fill=(84, 56, 36))
    d.ellipse([400, 790, 720, 900], fill=(96, 64, 40))
    for _ in range(140):
        x = random.gauss(545, 105); y = random.gauss(845, 32)
        r = random.uniform(3, 10)
        d.ellipse([x - r, y - r * .6, x + r, y + r * .6],
                  fill=random.choice([(66, 42, 26), (116, 80, 50), (140, 102, 66)]))

    # terracotta shards scattered from the pot
    for pts in [[(350, 880), (410, 865), (395, 905)], [(250, 905), (305, 890), (295, 925)],
                [(470, 905), (520, 895), (500, 930)]]:
        d.polygon(pts, fill=(206, 106, 64), outline=(138, 60, 34))
    # ---- soil pawprint trail: from the spill, curving straight to the cat ----
    def pawprint(cx, cy, s, ang, alpha):
        col = (70, 46, 28, alpha)
        ca, sa = math.cos(ang), math.sin(ang)
        def rot(dx, dy): return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)
        # main pad
        pts = [rot(s * math.cos(t), s * 0.78 * math.sin(t)) for t in
               [i * math.pi / 12 for i in range(24)]]
        d.polygon(pts, fill=col)
        for dx, dy in [(-0.95, -0.95), (-0.34, -1.25), (0.34, -1.25), (0.95, -0.95)]:
            tx, ty = rot(dx * s, dy * s)
            d.ellipse([tx - s * .34, ty - s * .42, tx + s * .34, ty + s * .42], fill=col)
    # alternating left/right prints, fading as they leave the soil
    trail = [(585, 888, 20, -0.5, 235), (640, 862, 19, -0.35, 225),
             (690, 902, 19, -0.2, 215), (740, 868, 18, -0.1, 205)]
    # note: last prints land beside the planted paw; raised paw completes story
    for cx, cy, s, ang, al in trail:
        pawprint(cx, cy, s, ang, al)
    # stray soil crumbs along the trail
    for _ in range(46):
        t = random.random(); x = 520 + t * 230 + random.gauss(0, 16)
        y = 865 + 28 * math.sin(t * 5.2) + random.gauss(0, 12); r = random.uniform(2, 6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(88, 60, 38, 200))

    # ---- proud orange tabby sitting right, chest out ----
    orange, dark, cream = (240, 144, 52), (196, 100, 30), (255, 238, 214)
    # tail curled around front, striped, tip up proudly
    d.arc([560, 760, 940, 950], 300, 150, fill=orange, width=52)
    for a in range(315, 500, 36):
        x = 750 + 185 * math.cos(math.radians(a)); y = 855 + 92 * math.sin(math.radians(a))
        d.line([(x - 8, y - 20), (x + 8, y + 20)], fill=dark, width=10)
    # haunches + body (upright, regal)
    d.ellipse([600, 690, 900, 920], fill=orange)
    d.ellipse([640, 430, 865, 830], fill=orange)
    d.ellipse([690, 520, 820, 820], fill=cream)  # chest bib
    # body stripes
    for i, y in enumerate(range(500, 760, 52)):
        d.arc([645, y, 770, y + 70], 95, 200, fill=dark, width=11)
        d.arc([745, y, 862, y + 70], -20, 85, fill=dark, width=11)
    # front leg planted straight (left), paw on floor
    d.rounded_rectangle([665, 640, 725, 875], 28, fill=orange)
    d.ellipse([650, 845, 745, 905], fill=orange, outline=dark, width=3)
    for x in (678, 700, 722):
        d.line([(x, 862), (x, 892)], fill=dark, width=4)
    # head
    d.ellipse([625, 245, 885, 505], fill=orange)
    # ears, tall and unrepentant
    d.polygon([(650, 320), (645, 165), (760, 255)], fill=orange, outline=dark)
    d.polygon([(855, 320), (865, 165), (750, 255)], fill=orange, outline=dark)
    d.polygon([(672, 300), (670, 205), (728, 262)], fill=(248, 170, 160))
    d.polygon([(833, 300), (838, 205), (780, 262)], fill=(248, 170, 160))
    # raised right paw, held up like a suspect showing clean hands — it is NOT clean
    d.line([(830, 640), (905, 520)], fill=orange, width=58)
    d.ellipse([855, 430, 960, 545], fill=orange, outline=dark, width=4)
    # paw pads facing viewer, caked in soil
    d.ellipse([885, 478, 932, 525], fill=(120, 76, 48))
    for cx, cy in [(878, 458), (905, 448), (932, 458), (948, 482)]:
        d.ellipse([cx - 13, cy - 16, cx + 13, cy + 16], fill=(96, 62, 38))
    for _ in range(26):  # soil dust on raised paw + foreleg
        x = random.gauss(905, 34); y = random.gauss(500, 52); r = random.uniform(2, 7)
        d.ellipse([x - r, y - r, x + r, y + r], fill=random.choice([(70, 46, 28), (116, 80, 50)]))
    # forehead tabby stripes
    for x in (715, 755, 795):
        d.line([(x, 268), (x - 6, 322)], fill=dark, width=11)
    d.line([(665, 330), (712, 348)], fill=dark, width=9)
    d.line([(845, 330), (798, 348)], fill=dark, width=9)
    # muzzle
    d.ellipse([685, 395, 825, 505], fill=cream)
    # innocent side-eye: big eyes glancing AWAY from the pot (to the right/up)
    for cx in (700, 810):
        d.ellipse([cx - 42, 330, cx + 42, 420], fill=(255, 255, 252), outline=dark, width=4)
        d.ellipse([cx + 6, 348, cx + 40, 402], fill=(52, 122, 64))   # iris pushed right
        d.ellipse([cx + 19, 356, cx + 29, 394], fill=(20, 20, 20))   # pupil
        d.ellipse([cx + 24, 358, cx + 34, 370], fill=(255, 255, 255))
    # raised innocent brows
    d.arc([655, 300, 745, 350], 200, 335, fill=dark, width=8)
    d.arc([765, 300, 855, 350], 205, 340, fill=dark, width=8)
    # tiny nose + smug little mouth, one fang of pride
    d.polygon([(738, 425), (772, 425), (755, 447)], fill=(232, 110, 120), outline=(180, 70, 84))
    d.arc([718, 432, 757, 478], 15, 150, fill=(120, 60, 40), width=5)
    d.arc([753, 432, 792, 478], 30, 165, fill=(120, 60, 40), width=5)
    d.polygon([(726, 462), (738, 462), (731, 484)], fill=(255, 255, 255), outline=(190, 170, 150))
    # whiskers, one bent from the incident
    for sx, sy, ex, ey in [(700, 440, 590, 420), (700, 458, 595, 465), (810, 440, 920, 415),
                           (810, 458, 915, 462)]:
        d.line([(sx, sy), (ex, ey)], fill=(255, 252, 245), width=5)
    d.line([(700, 476), (648, 505), (600, 488)], fill=(255, 252, 245), width=5)  # bent
    # soil smudge on cheek + chin — evidence on the face itself
    for _ in range(18):
        x = random.gauss(668, 18); y = random.gauss(452, 22); r = random.uniform(2, 6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(88, 60, 38, 190))
    # single green leaf perched on head, stem up — the crowning alibi failure
    leaf = [(755 + 88 * math.sin(t) * math.cos(0.5), 238 - 62 * math.cos(t) + 30 * math.sin(t))
            for t in [i * math.pi / 16 for i in range(33)]]
    d.polygon(leaf, fill=(92, 172, 84), outline=(46, 104, 50))
    d.line([(712, 262), (800, 205)], fill=(46, 104, 50), width=5)
    d.line([(712, 262), (698, 292)], fill=(62, 128, 62), width=6)
    # gentle vignette so the crime scene reads first
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0)); vd = ImageDraw.Draw(vig)
    vd.ellipse([-260, -200, W + 260, H + 240], outline=(90, 55, 25, 90), width=220)
    img = Image.alpha_composite(img.convert("RGBA"), vig.filter(ImageFilter.GaussianBlur(90))).convert("RGB")
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png")

if __name__ == "__main__":
    main()
