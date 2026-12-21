#!/usr/bin/env python3
"""One image: the exact second rain starts on just-hung laundry.

Stdlib-only painter. Draws at 2x and box-downsamples for smooth edges,
then writes a 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png (or /output).
The gag, readable at thumbnail size: the sun still shines on the left half
of the yard, but one black cloud has parked exactly over the clothesline.
The owner still holds the last clothespin, face turned up in betrayal,
while the first fat drops spot the white shirt she just hung.
"""
import math
import os
import random
import struct
import zlib

S = 2
W = H = 1024 * S
px = bytearray(W * H * 3)
rng = random.Random(20261221)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = int(px[i] * (1 - a) + c[0] * a)
        px[i + 1] = int(px[i + 1] * (1 - a) + c[1] * a)
        px[i + 2] = int(px[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = [int(v * S) for v in (x0, y0, x1, y1)]
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, a=1.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        if a >= 1.0:
            row = bytes(c) * int(2 * dx)
            i = (y * W + int(cx - dx)) * 3
            if 0 <= y < H:
                px[i:i + len(row)] = row
        else:
            for x in range(int(cx - dx), int(cx + dx) + 1):
                blend(x, y, c, a)


def poly(points, c, a=1.0):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            if a >= 1.0:
                row = bytes(c) * int(xs[i + 1] - xs[i])
                j = (y * W + int(xs[i])) * 3
                if 0 <= y < H:
                    px[j:j + len(row)] = row
            else:
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    blend(x, y, c, a)


def line(x1, y1, x2, y2, w, c, a=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, c, a)


def outline(points, w, c):
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        line(x1, y1, x2, y2, w, c)


INK = (38, 34, 52)
# ---- sky: sunny left, storm creeping from the right -----------------------
for y in range(760):
    t = y / 760
    rect(0, y, 1024, y + 1, (int(96 + 70 * t), int(178 + 40 * t), 238))
# grey wash over the right two thirds, deepening toward the cloud
for x in range(240, 1024):
    a = 0.52 * ((x - 240) / 784) ** 1.7
    # cheap vertical blend column, fading in so no hard seam
    for y in range(0, 762):
        blend(x * S, y * S, (66, 78, 106), a)
        blend(x * S + 1, y * S, (66, 78, 106), a)
        blend(x * S, y * S + 1, (66, 78, 106), a)
        blend(x * S + 1, y * S + 1, (66, 78, 106), a)

# sun, still shining on the dry half
for ang in range(0, 360, 30):
    r1, r2 = 86, 128
    line(138 + r1 * math.cos(math.radians(ang)), 138 + r1 * math.sin(math.radians(ang)),
         138 + r2 * math.cos(math.radians(ang)), 138 + r2 * math.sin(math.radians(ang)),
         13, (255, 196, 44))
ellipse(138, 138, 82, 82, (255, 214, 64))
ellipse(138, 138, 66, 66, (255, 226, 110))
ellipse(116, 124, 9, 13, INK)
ellipse(162, 124, 9, 13, INK)
for i in range(21):  # sun's smug little smile: it knows
    t = i / 20
    ellipse(112 + 52 * t, 150 + 16 * math.sin(math.pi * t), 5, 5, INK)
ellipse(96, 148, 13, 8, (255, 170, 90))
ellipse(182, 148, 13, 8, (255, 170, 90))
# two innocent white clouds on the sunny side
for cx, cy, r in [(300, 96, 44), (348, 84, 56), (396, 100, 40), (238, 210, 34), (282, 200, 42)]:
    ellipse(cx, cy, r, r * 0.62, (255, 255, 255))
    ellipse(cx, cy + 8, r * 0.9, r * 0.5, (232, 244, 255))

# ---- the villain: one black cloud parked exactly over the line ------------
cloud = [(468, 218), (470, 150), (540, 104), (636, 84), (742, 76), (852, 92),
         (944, 128), (986, 188), (972, 246), (884, 272), (756, 282),
         (626, 278), (524, 258)]
for cx, cy, r in [(540, 176, 92), (650, 140, 116), (772, 132, 124),
                  (884, 162, 104), (952, 206, 70), (600, 214, 96),
                  (730, 208, 112), (852, 216, 96)]:
    ellipse(cx, cy, r, r * 0.72, (52, 58, 82))
for cx, cy, r in [(560, 150, 70), (676, 116, 88), (792, 108, 92), (892, 140, 74)]:
    ellipse(cx, cy, r, r * 0.66, (74, 82, 112))
for cx, cy, r in [(610, 232, 86), (742, 238, 100), (864, 234, 82)]:
    ellipse(cx, cy, r, r * 0.6, (40, 45, 66))
# cloud's guilty face, peeking down at its target
ellipse(688, 196, 13, 17, (240, 244, 255))
ellipse(748, 196, 13, 17, (240, 244, 255))
ellipse(692, 206, 7, 9, INK)
ellipse(744, 206, 7, 9, INK)
line(660, 168, 706, 182, 9, (30, 34, 50))
line(776, 168, 730, 182, 9, (30, 34, 50))
for i in range(17):  # flat, caught-in-the-act mouth
    ellipse(694 + 3.2 * i, 240 + 4 * math.sin(i), 4.5, 4.5, (30, 34, 50))

# ---- yard ------------------------------------------------------------------
rect(0, 756, 1024, 1024, (86, 168, 84))
poly([(0, 756), (1024, 724), (1024, 1024), (0, 1024)], (96, 182, 88))
poly([(330, 1024), (700, 1024), (880, 760), (560, 756)], (214, 190, 140))  # path
for _ in range(900):  # grass texture
    x, y = rng.uniform(0, 1024), rng.uniform(748, 1024)
    line(x, y, x + rng.uniform(-4, 4), y - rng.uniform(7, 16), 3,
         rng.choice([(62, 146, 66), (118, 204, 96), (74, 162, 74)]))
for _ in range(46):  # little flowers on the sunny side only
    x, y = rng.uniform(16, 420), rng.uniform(790, 1000)
    for dx, dy in [(0, -7), (7, 0), (0, 7), (-7, 0)]:
        ellipse(x + dx, y + dy, 6, 6, rng.choice([(255, 240, 250), (255, 214, 90), (255, 150, 170)]))
    ellipse(x, y, 4, 4, (255, 180, 40))
# fence + house corner, dry side
for x in range(8, 330, 46):
    rect(x, 640, x + 30, 800, (238, 226, 200))
    poly([(x, 640), (x + 15, 612), (x + 30, 640)], (238, 226, 200))
rect(0, 686, 340, 706, (222, 206, 176))
rect(0, 752, 340, 772, (222, 206, 176))

# ---- clothesline ------------------------------------------------------------
line(88, 470, 952, 398, 7, INK)          # the line itself, sagging slightly
line(88, 470, 520, 446, 5, (70, 64, 84))
line(520, 446, 952, 398, 5, (70, 64, 84))
for x, top in [(88, 452), (952, 380)]:   # T-poles
    rect(x - 9, top, x + 9, 872, (104, 74, 52))
    rect(x - 52, top - 6, x + 52, top + 12, (122, 88, 60))


def peg(x, y, c=(255, 170, 40)):
    rect(x - 6, y - 16, x + 6, y + 22, c)
    rect(x - 6, y - 16, x + 6, y - 6, (214, 128, 24))


def shirt(x, y, w, h, body, trim):
    pts = [(x, y), (x - w * 0.34, y + h * 0.10), (x - w * 0.52, y + h * 0.38),
           (x - w * 0.26, y + h * 0.46), (x - w * 0.24, y + h),
           (x + w * 0.24, y + h), (x + w * 0.26, y + h * 0.46),
           (x + w * 0.52, y + h * 0.38), (x + w * 0.34, y + h * 0.10),
           (x, y)]
    poly(pts, body)
    outline(pts, 6, INK)
    ellipse(x, y + 4, w * 0.17, h * 0.09, trim)          # collar
    line(x - w * 0.24, y + h * 0.88, x + w * 0.24, y + h * 0.88, 5, trim)
    peg(x - w * 0.20, y - 2)
    peg(x + w * 0.20, y - 2)
    return pts


def dress(x, y, w, h, body, dot):
    pts = [(x - w * 0.20, y), (x + w * 0.20, y), (x + w * 0.30, y + h * 0.42),
           (x + w * 0.52, y + h), (x - w * 0.52, y + h), (x - w * 0.30, y + h * 0.42)]
    poly(pts, body)
    outline(pts, 6, INK)
    for _ in range(26):
        fy = rng.uniform(0.16, 0.94)
        half = w * (0.20 + 0.30 * fy) - 14
        ellipse(x + rng.uniform(-half, half), y + h * fy, 9, 9, dot)
    peg(x - w * 0.17, y - 2)
    peg(x + w * 0.17, y - 2)


def pants(x, y, w, h, body):
    pts = [(x - w / 2, y), (x + w / 2, y), (x + w * 0.40, y + h),
           (x + w * 0.08, y + h), (x, y + h * 0.42), (x - w * 0.08, y + h),
           (x - w * 0.40, y + h)]
    poly(pts, body)
    outline(pts, 6, INK)
    rect(x - w / 2, y, x + w / 2, y + 20, tuple(max(0, v - 34) for v in body))
    peg(x - w * 0.38, y - 2)
    peg(x + w * 0.38, y - 2)


def towel(x, y, w, h, base, stripe):
    pts = [(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 8, y + h), (x - w / 2 + 8, y + h)]
    poly(pts, base)
    outline(pts, 6, INK)
    for i, f in enumerate((0.16, 0.34, 0.52, 0.70, 0.88)):
        line(x - w / 2 + 8, y + h * f, x + w / 2 - 8, y + h * f, 13,
             stripe if i % 2 == 0 else base)
    peg(x - w * 0.38, y - 2)
    peg(x + w * 0.38, y - 2)


# laundry, left (still dry) to right (under the cloud)
shirt(196, 458, 168, 196, (255, 214, 64), (232, 160, 30))       # yellow tee, sunny
towel(348, 448, 132, 226, (250, 250, 246), (66, 160, 220))      # striped towel
dress(492, 440, 176, 262, (232, 62, 92), (255, 220, 228))       # red dress
shirt(656, 428, 216, 248, (252, 252, 250), (190, 200, 216))    # THE white shirt
pants(824, 414, 150, 252, (52, 96, 168))                        # jeans
# socks at the far end
for sx, sc in [(918, (255, 140, 60)), (952, (120, 210, 120))]:
    poly([(sx - 15, 402), (sx + 15, 402), (sx + 15, 478), (sx + 34, 500),
          (sx + 30, 528), (sx - 8, 528), (sx - 15, 500)], sc)
    peg(sx, 400)

# wet spots already blooming on the white shirt and jeans: the evidence
for cx, cy, r in [(606, 492, 30), (688, 540, 38), (640, 606, 26), (716, 466, 20),
                  (578, 566, 18), (664, 640, 22)]:
    ellipse(cx, cy, r, r * 0.78, (168, 196, 224))
    ellipse(cx, cy, r * 0.62, r * 0.48, (140, 176, 212))
for cx, cy, r in [(796, 500, 24), (852, 574, 28), (820, 636, 18)]:
    ellipse(cx, cy, r, r * 0.8, (36, 70, 128))
ellipse(520, 560, 24, 18, (188, 44, 72))   # first spot on the red dress too

# ---- first fat raindrops, ONLY under the cloud ------------------------------
for _ in range(64):  # the FIRST drops only, sparse and fat
    x = rng.uniform(470, 990)
    y = rng.uniform(286, 720)
    ln = rng.uniform(30, 56)
    line(x, y, x - ln * 0.28, y + ln, rng.uniform(6, 9), (120, 190, 248), 0.92)
for _ in range(20):  # hero drops with splash crowns on the laundry
    x, y = rng.uniform(500, 940), rng.uniform(430, 690)
    ellipse(x, y, 10, 15, (96, 176, 246))
    ellipse(x - 3, y - 5, 3.5, 5, (220, 242, 255))
for cx, cy in [(606, 470), (688, 516), (824, 474), (520, 536), (918, 392)]:
    for ang in (-50, -25, 0, 25, 50):   # splash crown
        line(cx, cy, cx + 26 * math.sin(math.radians(ang)),
             cy - 26 * math.cos(math.radians(ang)), 5, (150, 210, 252))
    ellipse(cx, cy, 12, 5, (150, 210, 252))
# puddle forming under the line, ripples; dry grass beyond
ellipse(720, 934, 268, 44, (110, 176, 226))
ellipse(720, 930, 238, 36, (140, 198, 240))
for rx in (60, 110, 168):
    for i in range(41):
        t = i / 40 * 2 * math.pi
        ellipse(720 + rx * math.cos(t), 932 + rx * 0.16 * math.sin(t), 4, 3, (220, 242, 255))

# ---- the owner: last peg still in hand, betrayal dawning --------------------
ox, oy = 596, 700           # head centre; she stands under her white shirt
# legs mid-sprint-away that hasn't happened yet
line(ox - 6, 902, ox - 74, 986, 34, (240, 176, 132))
line(ox + 22, 902, ox + 96, 972, 34, (240, 176, 132))
ellipse(ox - 88, 992, 34, 15, (232, 62, 92))     # shoes
ellipse(ox + 112, 978, 34, 15, (232, 62, 92))
# skirt + blouse
poly([(ox - 66, 806), (ox + 74, 806), (ox + 104, 926), (ox - 96, 926)], (24, 150, 150))
outline([(ox - 66, 806), (ox + 74, 806), (ox + 104, 926), (ox - 96, 926)], 6, INK)
poly([(ox - 58, 726), (ox + 62, 726), (ox + 74, 820), (ox - 66, 820)], (255, 140, 60))
outline([(ox - 58, 726), (ox + 62, 726), (ox + 74, 820), (ox - 66, 820)], 6, INK)
# raised arm, still pinning the last peg to the white shirt hem
line(ox + 52, 748, ox + 128, 664, 30, (240, 176, 132))
line(ox + 128, 664, 724, 668, 26, (240, 176, 132))
ellipse(728, 668, 17, 15, (240, 176, 132))
peg(742, 652, (255, 90, 90))
# other arm flung out in disbelief
line(ox - 52, 752, ox - 142, 806, 30, (240, 176, 132))
ellipse(ox - 152, 812, 17, 15, (240, 176, 132))
# head, tilted up at the cloud
ellipse(ox, oy, 74, 80, (248, 192, 148))
ellipse(ox, oy - 52, 78, 48, (74, 44, 30))                    # hair cap
ellipse(ox - 70, oy - 6, 20, 52, (74, 44, 30))
ellipse(ox + 70, oy - 6, 20, 52, (74, 44, 30))
ellipse(ox, oy - 108, 30, 28, (74, 44, 30))                   # bun
peg(ox + 26, oy - 112, (255, 90, 90))                         # spare peg in her bun!
# face: eyes locked upward, brows betrayed, mouth a small O
ellipse(ox - 28, oy - 6, 15, 18, (255, 255, 255))
ellipse(ox + 30, oy - 6, 15, 18, (255, 255, 255))
ellipse(ox - 26, oy - 16, 8, 10, INK)
ellipse(ox + 32, oy - 16, 8, 10, INK)
line(ox - 48, oy - 40, ox - 12, oy - 26, 8, INK)              # brows slanting up-in
line(ox + 50, oy - 40, ox + 14, oy - 26, 8, INK)
ellipse(ox + 2, oy + 40, 14, 18, (122, 44, 44))               # the O
ellipse(ox + 2, oy + 48, 9, 8, (196, 96, 96))
ellipse(ox - 52, oy + 26, 15, 9, (246, 150, 130))
ellipse(ox + 56, oy + 26, 15, 9, (246, 150, 130))
# one fat drop has just landed on her forehead
ellipse(ox - 6, oy - 34, 11, 16, (96, 176, 246))
ellipse(ox - 10, oy - 40, 4, 6, (220, 242, 255))
line(ox - 6, oy - 18, ox - 2, oy + 2, 5, (150, 210, 252))

# empty laundry basket tipped at her feet: job done three seconds ago
poly([(356, 918), (500, 918), (478, 1006), (378, 1006)], (196, 140, 84))
outline([(356, 918), (500, 918), (478, 1006), (378, 1006)], 6, INK)
for f in (0.25, 0.5, 0.75):
    line(356 + 22 * f + 6, 918 + 88 * f, 500 - 22 * f - 6, 918 + 88 * f, 6, (160, 108, 60))
for i in range(6):
    line(376 + i * 21, 922, 390 + i * 16, 1002, 6, (160, 108, 60))
rect(348, 904, 508, 924, (214, 160, 100))
outline([(348, 904), (508, 904), (508, 924), (348, 924)], 5, INK)
# a cat already sheltering under the dripping jeans, unimpressed
ellipse(862, 946, 58, 34, (58, 54, 72))
ellipse(812, 922, 30, 28, (58, 54, 72))
poly([(790, 906), (796, 876), (814, 900)], (58, 54, 72))
poly([(816, 898), (832, 874), (838, 904)], (58, 54, 72))
ellipse(802, 920, 5, 7, (255, 214, 64))
ellipse(824, 920, 5, 7, (255, 214, 64))
line(916, 940, 966, 896, 13, (58, 54, 72))

# grain for a painted feel
for _ in range(2600):
    x, y = rng.uniform(0, 1024), rng.uniform(0, 1024)
    blend(int(x * S), int(y * S), rng.choice([(255, 255, 255), (30, 30, 50)]), 0.05)


def write_png(path):
    out = bytearray()
    for y in range(1024):
        out.append(0)
        for x in range(1024):
            r = g = b = 0
            for dy in (0, 1):
                base = ((2 * y + dy) * W + 2 * x) * 3
                r += px[base] + px[base + 3]
                g += px[base + 1] + px[base + 4]
                b += px[base + 2] + px[base + 5]
            out += bytes((r // 4, g // 4, b // 4))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(out), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    dest = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(dest, exist_ok=True)
    write_png(os.path.join(dest, "entry.png"))
