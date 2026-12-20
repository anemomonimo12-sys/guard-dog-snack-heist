#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

One wordless cartoon, drawn with the Python standard library only.
A huge, dopey guard dog beams at the viewer and gives a thumbs-up
while holding its other paw out as a step so a tiny raccoon can
stand on it and raid the cookie jar on the kitchen counter.
No words, letters, numerals or labels appear anywhere.

Rendered at 2x and box-downsampled to 1024x1024, written as a PNG
to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""
import math
import os
import struct
import zlib

S = 2
W = H = 1024
CW, CH = W * S, H * S
px = bytearray(CW * CH * 3)

INK = (66, 42, 34)
WALL_T = (255, 238, 205)
WALL_B = (255, 214, 165)
TILE = (242, 199, 150)
FLOOR = (196, 128, 76)
FLOOR_D = (168, 102, 56)
NIGHT = (52, 74, 122)
MOON = (255, 232, 150)
FRAME = (255, 250, 238)
COUNTER = (150, 92, 52)
COUNTER_T = (196, 132, 74)
CABINET = (62, 140, 138)
CABINET_D = (46, 112, 112)
DOG = (242, 168, 74)
DOG_D = (214, 128, 44)
CREAM = (255, 238, 204)
PINK = (250, 140, 150)
TONGUE = (244, 110, 128)
CAP = (52, 78, 140)
CAP_D = (38, 58, 108)
GOLD = (255, 200, 60)
COLLAR = (204, 58, 58)
RAC = (150, 156, 168)
RAC_D = (96, 102, 118)
RAC_L = (232, 234, 240)
GLASS = (196, 230, 238)
COOKIE = (214, 150, 82)
COOKIE_D = (150, 92, 44)
CHOC = (96, 56, 36)
SACK = (178, 84, 84)
SACK_D = (146, 62, 62)
CHEESE = (255, 196, 64)
WHITE = (255, 255, 255)
HEART = (244, 96, 116)


def _put(x, y, c):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(CH, y1)):
        i = (y * CW + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    co, si = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * co + dy * si) / rx
            v = (-dx * si + dy * co) / ry
            if u * u + v * v <= 1.0:
                _put(x, y, c)


def ell_o(cx, cy, rx, ry, c, rot=0.0, ow=5):
    ellipse(cx, cy, rx + ow, ry + ow, INK, rot)
    ellipse(cx, cy, rx, ry, c, rot)


def poly(pts, c):
    pts = [(x * S, y * S) for x, y in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(int(a), int(b) + 1):
                _put(x, y, c)


def poly_o(pts, c, ow=5):
    poly(pts, c)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        capsule(x1, y1, x2, y2, ow / 2, INK)


def capsule(x1, y1, x2, y2, r, c):
    x1, y1, x2, y2, r = x1 * S, y1 * S, x2 * S, y2 * S, r * S
    dx, dy = x2 - x1, y2 - y1
    ln2 = dx * dx + dy * dy or 1.0
    for y in range(int(min(y1, y2) - r - 1), int(max(y1, y2) + r + 2)):
        for x in range(int(min(x1, x2) - r - 1), int(max(x1, x2) + r + 2)):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / ln2))
            if (x - x1 - t * dx) ** 2 + (y - y1 - t * dy) ** 2 <= r * r:
                _put(x, y, c)


def limb(x1, y1, x2, y2, r, c):
    capsule(x1, y1, x2, y2, r + 5, INK)
    capsule(x1, y1, x2, y2, r, c)


def arc(cx, cy, rx, ry, a0, a1, r, c):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], r, c)
        prev = p


def cookie(cx, cy, r, rot=0.0):
    ell_o(cx, cy, r, r * 0.92, COOKIE, rot, 4)
    for dx, dy in ((-0.4, -0.3), (0.25, -0.45), (0.45, 0.25),
                   (-0.15, 0.35), (0.05, -0.05)):
        ellipse(cx + dx * r, cy + dy * r, r * 0.14, r * 0.14, CHOC)


def heart(cx, cy, r, c=HEART):
    ellipse(cx - r * 0.45, cy - r * 0.25, r * 0.55, r * 0.55, c)
    ellipse(cx + r * 0.45, cy - r * 0.25, r * 0.55, r * 0.55, c)
    poly([(cx - r * 0.95, cy), (cx + r * 0.95, cy), (cx, cy + r * 1.15)], c)


def sparkle(cx, cy, r, c=GOLD):
    poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
          (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
          (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
          (cx - r * 0.28, cy - r * 0.28)], c)


def paw_print(cx, cy, r, c, rot=0.0):
    ellipse(cx, cy, r, r * 0.8, c, rot)
    for a in (-0.9, -0.3, 0.3, 0.9):
        ellipse(cx + math.sin(a + rot) * r * 1.35,
                cy - math.cos(a) * r * 1.15, r * 0.42, r * 0.55, c, rot)


# ------------------------------------------------------------- background
for y in range(H):
    t = y / H
    c = tuple(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t) for i in range(3))
    rect(0, y, W, y + 1, c)
for gx in range(0, W + 1, 128):          # faint wall tiles
    rect(gx, 0, gx + 3, 880, TILE)
for gy in range(0, 881, 128):
    rect(0, gy, W, gy + 3, TILE)
rect(0, 880, W, H, FLOOR)
for gx in range(-200, W + 200, 170):
    capsule(gx, H, gx + 90, 880, 3, FLOOR_D)
rect(0, 876, W, 886, INK)

# window, top left: night outside, the way the intruder came in
rect(56, 56, 316, 316, INK)
rect(70, 70, 302, 302, NIGHT)
ellipse(248, 128, 36, 36, MOON)
ellipse(232, 118, 32, 32, NIGHT)
for sx, sy in ((110, 110), (160, 180), (105, 245), (255, 240), (200, 95)):
    sparkle(sx, sy, 11, (255, 244, 190))
rect(178, 70, 190, 302, FRAME)
rect(70, 178, 302, 190, FRAME)
rect(44, 310, 328, 330, FRAME)
rect(44, 310, 328, 316, INK)
paw_print(120, 352, 13, (196, 150, 104), 0.4)
paw_print(205, 392, 13, (196, 150, 104), 0.2)
paw_print(300, 420, 13, (196, 150, 104), -0.1)

# ------------------------------------------------------------- counter
rect(508, 512, W, 884, CABINET)
rect(508, 512, W, 884, CABINET)
for dx in (660, 838):                    # cabinet doors
    rect(dx, 548, dx + 150, 848, CABINET_D)
    rect(dx + 12, 560, dx + 138, 836, CABINET)
    ellipse(dx + 128, 700, 11, 11, GOLD)
rect(520, 548, 640, 848, CABINET_D)
rect(532, 560, 628, 836, CABINET)
ellipse(618, 700, 11, 11, GOLD)
rect(478, 470, W, 516, COUNTER)
rect(478, 470, W, 488, COUNTER_T)
rect(478, 470, W, 476, INK)
rect(478, 508, W, 516, INK)
rect(478, 470, 486, 516, INK)

# snacks already looted onto the counter
cookie(560, 452, 30)
cookie(612, 458, 26, 0.5)
ell_o(930, 450, 44, 22, PINK)            # donut
ellipse(930, 450, 15, 8, COUNTER_T)
for sx, sy in ((905, 442), (945, 438), (960, 452), (918, 458)):
    capsule(sx, sy, sx + 12, sy + 5, 3.5, WHITE)
poly_o([(520, 468), (575, 420), (578, 468)], CHEESE)   # cheese wedge
ellipse(552, 452, 8, 8, (232, 164, 40))
ellipse(540, 462, 6, 6, (232, 164, 40))

# ------------------------------------------------------------- the dog
# wagging tail with motion arcs, behind the body
arc(150, 760, 105, 150, math.radians(150), math.radians(255), 6, DOG_D)
arc(150, 760, 140, 190, math.radians(155), math.radians(245), 6, DOG_D)
limb(235, 790, 120, 665, 34, DOG)
ell_o(112, 652, 40, 34, CREAM, -0.6)

# legs and big feet
limb(300, 800, 285, 905, 52, DOG)
limb(445, 800, 465, 905, 52, DOG)
ell_o(268, 928, 82, 36, DOG)
ell_o(492, 928, 82, 36, DOG)
for tx in (225, 268, 312, 450, 493, 536):
    capsule(tx, 905, tx, 932, 4, INK)

# body and belly
ell_o(375, 665, 175, 235, DOG, 0.06)
ellipse(385, 710, 118, 170, CREAM, 0.05)

# left arm: big thumbs-up to the viewer
limb(245, 620, 145, 555, 44, DOG)
capsule(148, 522, 120, 448, 25, INK)     # thumb, held high and clear
capsule(148, 522, 120, 448, 19, DOG)
ell_o(118, 440, 21, 24, DOG, -0.25)
ell_o(132, 532, 54, 58, DOG, -0.2)
for fx in (112, 142):                    # curled fingers
    arc(fx, 522, 15, 18, math.radians(210), math.radians(480), 4, INK)

# right arm stretched out: an upturned paw used as the raccoon's step
limb(500, 600, 648, 505, 42, DOG)
ell_o(678, 492, 62, 30, DOG, -0.08)
for tx in (640, 678, 716):
    capsule(tx, 470, tx + 4, 492, 4, INK)
ellipse(678, 488, 34, 15, PINK)          # paw pad

# head: huge, beaming, utterly proud of itself
ell_o(190, 330, 58, 118, DOG_D, 0.35)    # floppy ears
ell_o(540, 320, 54, 108, DOG_D, -0.4)
ell_o(365, 335, 195, 172, DOG)
ellipse(365, 415, 128, 92, CREAM)        # muzzle
ellipse(300, 380, 34, 20, PINK)          # rosy cheeks
ellipse(432, 380, 34, 20, PINK)
# closed, blissful eyes and raised brows
arc(292, 322, 42, 34, math.radians(195), math.radians(345), 8, INK)
arc(440, 322, 42, 34, math.radians(195), math.radians(345), 8, INK)
arc(292, 272, 40, 22, math.radians(205), math.radians(335), 6, DOG_D)
arc(440, 272, 40, 22, math.radians(205), math.radians(335), 6, DOG_D)
# nose and enormous open grin with tongue lolling out
ell_o(365, 378, 40, 28, INK)
ellipse(352, 368, 13, 8, (140, 120, 115))
arc(365, 400, 92, 78, math.radians(15), math.radians(165), 9, INK)
poly([(300, 448), (432, 448), (408, 512), (326, 512)], (128, 52, 52))
arc(365, 400, 92, 78, math.radians(15), math.radians(165), 9, INK)
ell_o(392, 505, 34, 52, TONGUE, 0.25)    # tongue
capsule(398, 472, 408, 532, 4, (214, 84, 104))
for tx in (322, 356, 390):               # two silly front teeth
    rect(tx, 452, tx + 26, 482, WHITE)
    rect(tx, 452, tx + 26, 457, INK)
    rect(tx, 452, tx + 4, 482, INK)
    rect(tx + 22, 452, tx + 26, 482, INK)
    rect(tx, 478, tx + 26, 482, INK)

# guard cap, worn at a jaunty angle, and spiked collar with a badge
poly_o([(238, 238), (268, 140), (452, 118), (505, 215), (430, 252),
        (300, 262)], CAP)
poly([(238, 238), (300, 262), (430, 252), (505, 215), (498, 248),
      (420, 285), (295, 292), (232, 268)], CAP_D)
ellipse(368, 205, 30, 24, GOLD)          # cap badge (no lettering)
sparkle(368, 205, 15, (255, 236, 160))
arc(375, 520, 150, 62, math.radians(8), math.radians(172), 17, INK)
arc(375, 520, 150, 62, math.radians(8), math.radians(172), 12, COLLAR)
for a in (35, 65, 90, 115, 145):
    sx = 375 + 150 * math.cos(math.radians(a))
    sy = 520 + 62 * math.sin(math.radians(a))
    ellipse(sx, sy, 8, 8, GOLD)
ell_o(375, 598, 30, 34, GOLD)            # dangling badge
sparkle(375, 598, 17, (255, 240, 175))

heart(62, 560, 20)
heart(585, 300, 17)
sparkle(600, 395, 20)
sparkle(140, 300, 16)

# ------------------------------------------------------------- cookie jar
# big glass jar on the counter, lid knocked aside, cookies inside
rect(838, 300, 992, 472, INK)
rect(848, 310, 982, 462, GLASS)
cookie(895, 420, 42)
cookie(950, 385, 38, 0.4)
cookie(900, 350, 36, 0.9)
rect(848, 310, 880, 462, (224, 244, 248))
capsule(862, 330, 862, 440, 6, WHITE)
ell_o(948, 278, 54, 19, COLLAR, 0.45)     # lid flying off
ellipse(968, 256, 14, 14, GOLD)

# ------------------------------------------------------------- raccoon
# standing on the dog's paw, leaning into the jar, sack over its back
limb(700, 470, 742, 408, 20, RAC)        # legs braced on the paw
limb(655, 468, 688, 410, 20, RAC)
ell_o(648, 472, 30, 14, RAC_D)
ell_o(708, 474, 30, 14, RAC_D)
# striped tail curling up behind
arc(612, 420, 58, 92, math.radians(95), math.radians(300), 27, INK)
arc(612, 420, 58, 92, math.radians(95), math.radians(300), 21, RAC)
for a in (130, 180, 230, 275):
    tx = 612 + 58 * math.cos(math.radians(a))
    ty = 420 + 92 * math.sin(math.radians(a))
    capsule(tx - 14, ty, tx + 14, ty, 9, RAC_D)
# loot sack bulging with cookies, slung on its back
ell_o(606, 348, 68, 80, SACK, 0.3)
arc(606, 348, 68, 80, math.radians(200), math.radians(330), 5, SACK_D)
cookie(600, 262, 27)
cookie(652, 252, 24, 0.6)
capsule(668, 300, 712, 345, 9, SACK_D)   # sack strap
# body leaning toward the jar
ell_o(725, 375, 72, 82, RAC, -0.35)
ellipse(742, 398, 44, 54, RAC_L, -0.35)
# one arm deep in the jar, the other clutching a cookie
limb(778, 350, 895, 338, 17, RAC)
limb(752, 415, 800, 448, 17, RAC)
cookie(822, 452, 30, 0.3)
# head: mask, stuffed cheeks, gleeful sideways grin
poly_o([(668, 268), (682, 205), (724, 248)], RAC)       # ears
poly_o([(742, 240), (788, 196), (792, 262)], RAC)
poly([(682, 252), (690, 222), (712, 246)], PINK)
poly([(756, 240), (782, 216), (782, 250)], PINK)
ell_o(732, 292, 74, 64, RAC, -0.1)
ellipse(700, 330, 34, 26, RAC_L)         # stuffed cheeks
ellipse(772, 326, 32, 25, RAC_L)
ellipse(732, 300, 72, 30, (70, 76, 92), -0.08)  # bandit mask
ellipse(706, 296, 17, 19, WHITE)         # eyes, glancing at the jar
ellipse(762, 292, 17, 19, WHITE)
ellipse(714, 296, 8, 10, INK)
ellipse(770, 292, 8, 10, INK)
ellipse(717, 291, 3, 4, WHITE)
ellipse(773, 287, 3, 4, WHITE)
ell_o(738, 330, 15, 11, INK)             # nose
arc(738, 336, 34, 24, math.radians(10), math.radians(150), 6, INK)
cookie(786, 348, 21, 0.4)                # cookie clamped in its teeth

# crumbs and a dropped cookie trail
for cx, cy, r in ((520, 492, 7), (660, 498, 6), (830, 490, 8),
                  (905, 498, 6), (430, 930, 7), (560, 905, 6)):
    ellipse(cx, cy, r, r * 0.8, COOKIE_D)
cookie(585, 945, 30, 0.7)
paw_print(700, 955, 15, (150, 92, 52), 0.3)
paw_print(810, 925, 15, (150, 92, 52), 0.1)

# ------------------------------------------------------------- output
def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(S):
                base = ((y * S + dy) * CW + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    acc[0] += px[i]
                    acc[1] += px[i + 1]
                    acc[2] += px[i + 2]
            j = (y * W + x) * 3
            n = S * S
            out[j] = acc[0] // n
            out[j + 1] = acc[1] // n
            out[j + 2] = acc[2] // n
    return out


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def write_png(path):
    raw = downsample()
    scan = bytearray()
    for y in range(H):
        scan.append(0)
        scan += raw[y * W * 3:(y + 1) * W * 3]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(scan), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        size = write_png(path)
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.png")
        size = write_png(path)
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
