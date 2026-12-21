#!/usr/bin/env python3
"""One Image: Rain Starts the Second the Laundry Goes Out.

Flat cartoon scene, pure stdlib (zlib+struct PNG encoder, tiny
rasterizer): sun shining on the left half, one fat storm cloud parked
exactly over the fresh laundry on the right, first fat raindrops
spotting a white shirt, owner frozen with laundry basket, palm up,
mouth open in betrayal. Writes /output/entry.png (1024x1024).
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)
INK = (28, 38, 64)


def set_px(x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def blend_px(x, y, c, a):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def circle(cx, cy, r, c, alpha=1.0):
    r = int(r)
    for y in range(int(cy) - r, int(cy) + r + 1):
        dy = y - cy
        if abs(dy) > r:
            continue
        dx = int((r * r - dy * dy) ** 0.5)
        for x in range(int(cx) - dx, int(cx) + dx + 1):
            set_px(x, y, c) if alpha >= 1 else blend_px(x, y, c, alpha)


def ellipse(cx, cy, rx, ry, c, alpha=1.0):
    for y in range(int(cy) - int(ry), int(cy) + int(ry) + 1):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = int(rx * (1 - dy * dy) ** 0.5)
        for x in range(int(cx) - dx, int(cx) + dx + 1):
            set_px(x, y, c) if alpha >= 1 else blend_px(x, y, c, alpha)


def rect(x0, y0, x1, y1, c, alpha=1.0):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            set_px(x, y, c) if alpha >= 1 else blend_px(x, y, c, alpha)


def poly(points, c):
    ys = [p[1] for p in points]
    n = len(points)
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) / (y1 - y0) * (x1 - x0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                set_px(x, y, c)


def line(x0, y0, x1, y1, c, w):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def outline_poly(points, c, w):
    for i in range(len(points)):
        x0, y0 = points[i]
        x1, y1 = points[(i + 1) % len(points)]
        line(x0, y0, x1, y1, c, w)


def drop(cx, cy, s, c=(35, 130, 235)):
    """Fat teardrop: round bottom, pointy top, white glint."""
    poly([(cx, cy - s * 1.7), (cx - s * 0.72, cy + s * 0.25),
          (cx + s * 0.72, cy + s * 0.25)], c)
    circle(cx, cy + s * 0.3, s * 0.72, c)
    circle(cx - s * 0.28, cy + s * 0.42, s * 0.2, (255, 255, 255))


# ---------- sky: sunny left, grey creeping in from the right ----------
for y in range(H):
    t = y / (H - 1)
    top = (64, 170, 245)
    bot = (190, 232, 255)
    row = bytes(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
    buf[y * W * 3:(y + 1) * W * 3] = row * W
# grey wash over right half (the cloud brought its own weather)
for y in range(0, 830):
    for x in range(470, W):
        a = 0.42 * (x - 470) / (W - 470)
        blend_px(x, y, (105, 118, 140), a)

# sun, top-left, still shining smugly
for ang in range(0, 360, 30):
    a = math.radians(ang)
    line(150 + 92 * math.cos(a), 150 + 92 * math.sin(a),
         150 + 138 * math.cos(a), 150 + 138 * math.sin(a), (255, 190, 40), 15)
circle(150, 150, 88, (255, 190, 40))
circle(150, 150, 76, (255, 214, 64))
circle(124, 138, 10, INK)
circle(178, 138, 10, INK)
for i in range(41):  # grin
    a = math.radians(25 + i * 3.25)
    circle(150 + 42 * math.cos(a), 152 + 34 * math.sin(a), 6, INK)

# small innocent white clouds, far left only
for (cx, cy, s) in [(330, 120, 1.0), (120, 330, 0.8)]:
    for (dx, dy, r) in [(-55, 8, 38), (0, -14, 50), (55, 8, 40), (0, 14, 44)]:
        circle(cx + dx * s, cy + dy * s, r * s, (255, 255, 255))

# ---------- the one fat storm cloud, parked over the laundry ----------
CLOUD_D, CLOUD = (62, 72, 96), (84, 96, 122)
for (cx, cy, r) in [(560, 215, 105), (680, 160, 135), (815, 185, 120),
                    (920, 235, 88), (640, 245, 110), (790, 250, 105),
                    (500, 262, 58), (955, 268, 52), (715, 268, 78)]:
    circle(cx, cy, r + 7, CLOUD_D)
rect(500, 215, 960, 292, CLOUD_D)
for (cx, cy, r) in [(560, 215, 105), (680, 160, 135), (815, 185, 120),
                    (920, 235, 88), (640, 245, 110), (790, 250, 105),
                    (500, 262, 58), (955, 268, 52), (715, 268, 78)]:
    circle(cx, cy, r, CLOUD)
rect(507, 215, 953, 285, CLOUD)
ellipse(655, 118, 70, 26, (150, 165, 190), alpha=0.35)  # soft top sheen
# grumpy cloud face: it waited for this
line(648, 205, 692, 222, INK, 11)                    # brows slanted in
line(792, 205, 748, 222, INK, 11)
circle(672, 240, 13, (255, 255, 255))
circle(768, 240, 13, (255, 255, 255))
circle(676, 246, 7, INK)
circle(764, 246, 7, INK)
line(692, 282, 748, 282, INK, 10)                    # flat smug mouth

# ---------- ground ----------
rect(0, 828, W, H, (74, 176, 84))
rect(0, 828, W, 852, (96, 200, 104))
for gx in range(30, W, 64):                          # grass tufts
    line(gx, 1010, gx - 10, 972, (52, 150, 66), 7)
    line(gx + 16, 1012, gx + 26, 976, (52, 150, 66), 7)
ellipse(640, 952, 150, 20, (120, 180, 225), alpha=0.75)   # first puddle
ellipse(640, 948, 150, 18, (165, 212, 245), alpha=0.8)

# ---------- clothesline ----------
POLE = (120, 82, 52)
rect(66, 330, 92, 850, POLE)
rect(932, 330, 958, 850, POLE)
line(54, 356, 104, 356, POLE, 14)
line(920, 356, 970, 356, POLE, 14)
# sagging line
prev = None
for i in range(101):
    t = i / 100
    x = 79 + t * 866
    y = 352 + 46 * math.sin(math.pi * t)
    if prev:
        line(prev[0], prev[1], x, y, INK, 6)
    prev = (x, y)


def line_y(x):
    return 352 + 46 * math.sin(math.pi * (x - 79) / 866)


def pin(x):
    y = line_y(x)
    rect(x - 7, y - 16, x + 7, y + 22, (245, 180, 60))
    rect(x - 7, y - 16, x + 7, y - 6, (220, 140, 30))


def shirt(cx, top, w, h, c, stripe=None):
    pts = [(cx - w * 0.32, top), (cx - w * 0.58, top + h * 0.16),
           (cx - w * 0.44, top + h * 0.38), (cx - w * 0.34, top + h * 0.30),
           (cx - w * 0.34, top + h), (cx + w * 0.34, top + h),
           (cx + w * 0.34, top + h * 0.30), (cx + w * 0.44, top + h * 0.38),
           (cx + w * 0.58, top + h * 0.16), (cx + w * 0.32, top),
           (cx + w * 0.14, top + h * 0.10), (cx - w * 0.14, top + h * 0.10)]
    poly(pts, c)
    if stripe:
        rect(cx - w * 0.34, top + h * 0.55, cx + w * 0.34, top + h * 0.72, stripe)
    outline_poly(pts, INK, 7)
    pin(cx - w * 0.26)
    pin(cx + w * 0.26)
    return pts


# laundry, left (dry, sunny) to right (doomed)
shirt(215, line_y(215) + 6, 190, 215, (255, 120, 60))            # orange tee
# striped towel
tx, ty = 372, line_y(372) + 6
rect(tx - 62, ty, tx + 62, ty + 240, (255, 255, 255))
for i, c in enumerate([(240, 70, 90), (255, 190, 40), (60, 170, 220)]):
    rect(tx - 62, ty + 26 + i * 66, tx + 62, ty + 62 + i * 66, c)
outline_poly([(tx - 62, ty), (tx + 62, ty), (tx + 62, ty + 240),
              (tx - 62, ty + 240)], INK, 7)
pin(tx - 44)
pin(tx + 44)
# THE white shirt, first to be spotted
shirt(548, line_y(548) + 6, 205, 230, (255, 255, 255))
for (sx, sy, sr) in [(512, 452, 26), (572, 500, 34), (530, 556, 22),
                     (596, 438, 18), (492, 512, 16)]:
    ellipse(sx, sy, sr, sr * 0.8, (150, 180, 215), alpha=0.85)
# blue pants (shorter, so the legs read clear of the owner's head)
pxx, py = 700, line_y(700) + 6
pants = [(pxx - 62, py), (pxx + 62, py), (pxx + 54, py + 205),
         (pxx + 13, py + 205), (pxx, py + 95), (pxx - 13, py + 205),
         (pxx - 54, py + 205)]
poly(pants, (52, 102, 200))
rect(pxx - 62, py, pxx + 62, py + 30, (38, 76, 160))
outline_poly(pants, INK, 7)
pin(pxx - 48)
pin(pxx + 48)
# socks pair
for sx in (828, 884):
    sy = line_y(sx) + 6
    sock = [(sx - 24, sy), (sx + 24, sy), (sx + 24, sy + 92),
            (sx + 48, sy + 128), (sx + 40, sy + 162), (sx - 6, sy + 158),
            (sx - 24, sy + 130)]
    poly(sock, (255, 90, 140))
    rect(sx - 24, sy, sx + 24, sy + 24, (255, 255, 255))
    outline_poly(sock, INK, 6)
    pin(sx)

# ---------- first raindrops: ONLY under the cloud, on the laundry ----------
for (dx, dy, s) in [(470, 345, 17), (548, 330, 20), (625, 352, 16),
                    (700, 335, 19), (778, 350, 16), (855, 340, 18),
                    (928, 360, 15), (505, 415, 14), (660, 425, 15),
                    (815, 420, 14), (590, 395, 13), (745, 400, 13)]:
    drop(dx, dy, s)
# drip falling off the spotted shirt hem + splash crowns in the puddle
drop(548, 668, 13)
drop(700, 632, 11)
for (sx, sy) in [(640, 940), (560, 958), (730, 955)]:
    for a in (-50, -18, 18, 50):
        r = math.radians(a - 90)
        line(sx, sy, sx + 26 * math.cos(r), sy + 26 * math.sin(r),
             (35, 130, 235), 6)

# ---------- owner: frozen mid-step, palm up, betrayed ----------
SKIN, HAIR, TOP, BOTTOM = (255, 196, 150), (70, 44, 30), (30, 180, 170), (240, 90, 70)
# legs mid-stride (one forward, one back) + shoes
line(742, 852, 688, 962, BOTTOM, 46)
line(786, 852, 852, 950, BOTTOM, 46)
ellipse(672, 972, 42, 17, INK)
ellipse(868, 960, 42, 17, INK)
# torso leaning back
torso = [(700, 716), (828, 716), (848, 872), (682, 872)]
poly(torso, TOP)
outline_poly(torso, INK, 8)
# left arm down holding the empty basket
line(706, 742, 618, 842, SKIN, 34)
circle(612, 850, 22, SKIN)
# basket (empty -- the laundry is already out, that's the tragedy)
bask = [(528, 856), (700, 856), (678, 958), (550, 958)]
poly(bask, (196, 140, 80))
for i in range(4):
    line(536 + i * 4, 880 + i * 22, 692 - i * 4, 880 + i * 22, (150, 102, 54), 7)
for i in range(6):
    line(552 + i * 24, 858, 562 + i * 20, 956, (150, 102, 54), 6)
outline_poly(bask, INK, 7)
ellipse(614, 856, 86, 16, (226, 176, 112))
ellipse(614, 856, 86, 16, (226, 176, 112))
line(560, 856, 612, 838, INK, 7)      # handle to hand
line(668, 856, 612, 838, INK, 7)
# right arm raised, palm up catching the first drop
line(824, 740, 912, 648, SKIN, 34)
ellipse(928, 640, 34, 15, SKIN)       # open palm
for fx in (904, 922, 940, 956):
    line(fx, 636, fx + 4, 608, SKIN, 11)
drop(930, 580, 23)                    # the drop, about to land on the palm
# head, tilted up at the cloud
circle(764, 628, 92, INK)
circle(764, 624, 84, SKIN)
# hair cap (thin, high hairline so the raised brows show)
for i in range(61):
    a = math.radians(185 + i * 2.83)
    circle(764 + 82 * math.cos(a), 622 + 80 * math.sin(a), 17, HAIR)
circle(764, 540, 27, HAIR)            # bun
# wide eyes looking UP at the cloud
for ex in (730, 800):
    ellipse(ex, 618, 21, 26, (255, 255, 255))
    circle(ex, 604, 10, INK)
    circle(ex - 4, 600, 4, (255, 255, 255))
line(704, 588, 750, 578, HAIR, 12)    # brows shot up
line(826, 588, 780, 578, HAIR, 12)
line(764, 632, 758, 652, (214, 140, 100), 7)   # nose
ellipse(764, 682, 20, 26, (120, 40, 40))       # open O mouth
ellipse(764, 694, 13, 12, (240, 120, 130))
circle(700, 662, 16, (255, 150, 140), alpha=0.55)   # cheeks
circle(828, 662, 16, (255, 150, 140), alpha=0.55)
# sweat / shock marks
for (mx, my) in [(648, 556), (884, 548)]:
    line(mx, my, mx - 14, my - 34, INK, 8)
    line(mx + 22, my - 6, mx + 30, my - 40, INK, 8)

# ---------- cat fleeing left, tail up ----------
CAT = (90, 90, 105)
ellipse(300, 932, 78, 40, CAT)
circle(222, 906, 36, CAT)
poly([(198, 884), (192, 848), (220, 872)], CAT)
poly([(232, 878), (240, 844), (254, 876)], CAT)
circle(212, 902, 6, (255, 255, 255))
line(372, 920, 428, 856, CAT, 20)     # tail straight up
line(262, 962, 232, 992, CAT, 18)
line(338, 962, 368, 990, CAT, 18)

# ---------- PNG encode ----------
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


raw = bytearray()
for y in range(H):
    raw.append(0)
    raw += buf[y * W * 3:(y + 1) * W * 3]
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += chunk(b"IEND", b"")

os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
print("wrote /output/entry.png", len(png), "bytes,", W, "x", H)
