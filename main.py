"""Caught on the keyboard, denying everything.

Pure-stdlib flat illustration: span fills at 2x, box-downsampled. The screen
shows abstract gibberish blocks and squiggles only -- no readable text.
Deterministic. Writes /output/entry.png (OUTPUT_DIR overrides locally).
"""
import math
import os
import struct
import zlib

S = 2
W = H = 1024
CW = CH = W * S
buf = bytearray(CW * CH * 3)


def C(h):
    return bytes.fromhex(h)


WALL = C("26324d")
WALL2 = C("2e3c5c")
DESK = C("8a5a3b")
DESK_D = C("6f4529")
INK = C("191927")
SCREEN = C("b8f1ff")
SCREEN_D = C("7fd4ea")
GIB = C("14586e")
GIB2 = C("ff5d8f")
CAT = C("f59e42")
CAT_D = C("d97b26")
CAT_L = C("ffc078")
CREAM = C("fff3d6")
PINK = C("ff8fab")
KEY = C("e8e6df")
KEY_D = C("c9c5b8")
BOARD = C("34344a")
RED = C("ef476f")
TEAL = C("2ec4b6")
WHITE = C("ffffff")
GLOW = C("ffe066")


def span(y, x0, x1, col):
    if 0 <= y < CH:
        x0, x1 = max(0, x0), min(CW - 1, x1)
        if x1 >= x0:
            i = (y * CW + x0) * 3
            buf[i:i + (x1 - x0 + 1) * 3] = col * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, int(x * S), int((x + w) * S) - 1, col)


def ellipse(cx, cy, rx, ry, col, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry)
    for yy in range(int((cy - ext) * S), int((cy + ext) * S) + 1):
        py = yy / S - cy
        a = (cr / rx) ** 2 + (sr / ry) ** 2
        b = 2 * py * cr * sr * (1 / rx ** 2 - 1 / ry ** 2)
        c = (py * sr / rx) ** 2 + (py * cr / ry) ** 2 - 1
        disc = b * b - 4 * a * c
        if disc >= 0:
            root = math.sqrt(disc)
            span(yy, int((cx + (-b - root) / (2 * a)) * S),
                 int((cx + (-b + root) / (2 * a)) * S), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def ring(cx, cy, r, thick, col, a0=0.0, a1=2 * math.pi):
    steps = max(24, int(r * abs(a1 - a0) / 3))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), thick / 2, col)


def line(x0, y0, x1, y1, thick, col):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, col)


def poly(points, col):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        py, xs, n = yy / S, [], len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= py < y1) or (y1 <= py < y0):
                xs.append(x0 + (py - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, int(xs[i] * S), int(xs[i + 1] * S), col)


def draw():
    rect(0, 0, W, 720, WALL)
    for i in range(8):
        if i % 2:
            rect(i * 128, 0, 64, 720, WALL2)
    rect(0, 720, W, H - 720, DESK)
    rect(0, 720, W, 16, DESK_D)

    # monitor behind, glowing with gibberish
    rect(212, 52, 600, 420, INK)
    rect(232, 72, 560, 380, SCREEN)
    rect(232, 72, 560, 120, SCREEN_D)
    # gibberish: rows of abstract blocks, squiggles, symbols -- no letters
    rows = [(118, [70, 34, 96, 26, 58]), (168, [44, 88, 30, 72]),
            (218, [102, 26, 52, 80, 34]), (268, [58, 40, 118, 28]),
            (318, [84, 62, 36, 94]), (368, [30, 110, 48, 66])]
    for ri, (ry, widths) in enumerate(rows):
        x = 272
        for wi, wdt in enumerate(widths):
            col = GIB2 if (ri + wi) % 5 == 3 else GIB
            rect(x, ry, wdt, 24, col)
            x += wdt + 26
    for sx, sy in ((706, 130), (300, 420), (724, 392)):   # stray symbols
        ring(sx, sy, 17, 8, GIB2)
    line(640, 424, 700, 404, 9, GIB2)
    line(700, 404, 736, 430, 9, GIB2)
    rect(472, 472, 80, 66, INK)                            # stand
    ellipse(512, 552, 130, 22, INK)

    # keyboard in perspective across the desk, tucked under the cat
    poly([(96, 772), (928, 772), (986, 986), (38, 986)], BOARD)
    poly([(116, 788), (908, 788), (956, 968), (68, 968)], C("3f3f5c"))
    for r in range(3):
        y = 804 + r * 44
        inset = 128 - r * 14
        for k in range(11):
            x = inset + k * 72 + (r % 2) * 18
            rect(x, y, 58, 32, KEY if (r + k) % 7 else KEY_D)
    rect(330, 952, 364, 0, KEY)  # (spacebar drawn below, after the cat)

    # tail curling around the right side, tip up
    ring(806, 800, 118, 46, CAT_D, math.radians(-70), math.radians(120))
    ring(806, 800, 118, 16, CAT, math.radians(-40), math.radians(30))
    circle(846, 692, 30, CAT_L)

    # ---- the cat, sitting squarely on the keys ----
    ellipse(512, 742, 196, 158, CAT)               # body
    ellipse(512, 786, 140, 104, CAT_L)             # belly
    for sx, sy, rot in ((368, 700, .5), (656, 700, -.5),
                        (392, 786, .8), (632, 786, -.8)):
        ellipse(sx, sy, 15, 48, CAT_D, rot)
    # hind paws splayed on the keyboard
    ellipse(356, 884, 76, 38, CAT_L, .25)
    ellipse(668, 884, 76, 38, CAT_L, -.25)
    for px in (326, 356, 386, 638, 668, 698):
        line(px, 866, px, 892, 7, CAT_D)

    # head: big, tilted, innocent
    circle(512, 472, 172, CAT)
    poly([(386, 400), (404, 262), (492, 356)], CAT)
    poly([(548, 352), (644, 258), (652, 402)], CAT)
    poly([(408, 378), (420, 306), (464, 362)], PINK)
    poly([(574, 356), (626, 304), (630, 380)], PINK)
    for sx in (462, 512, 562):
        ellipse(sx, 350, 11, 38, CAT_D)
    ellipse(512, 548, 104, 74, CAT_L)              # muzzle
    # huge innocent eyes looking up at the viewer
    for ex in (442, 582):
        circle(ex, 468, 44, WHITE)
        circle(ex, 452, 27, INK)
        circle(ex - 10, 440, 10, WHITE)
        circle(ex + 12, 464, 6, WHITE)
    # raised brows: who, me?
    ring(442, 420, 40, 10, CAT_D, math.radians(205), math.radians(325))
    ring(582, 420, 40, 10, CAT_D, math.radians(215), math.radians(335))
    poly([(494, 530), (530, 530), (512, 550)], PINK)
    ring(492, 556, 22, 9, INK, math.radians(15), math.radians(150))
    ring(534, 556, 22, 9, INK, math.radians(30), math.radians(165))
    ellipse(398, 548, 34, 19, PINK)
    ellipse(626, 548, 34, 19, PINK)
    for dy in (-16, 4, 24):
        line(424, 542 + dy // 2, 318, 532 + dy, 7, CREAM)
        line(602, 542 + dy // 2, 708, 532 + dy, 7, CREAM)
    # twist: a popped-off keycap stuck to its forehead, blank side out
    poly([(472, 306), (548, 288), (568, 352), (490, 370)], KEY_D)
    poly([(472, 306), (548, 288), (560, 330), (484, 348)], KEY)
    poly([(490, 314), (536, 303), (544, 330), (498, 341)], WHITE)

    # left paw raised: wasn't me
    line(392, 700, 300, 566, 62, CAT)
    ellipse(288, 540, 52, 62, CAT_L, -.3)
    for px, py in ((254, 492), (288, 478), (322, 490)):
        circle(px, py, 19, CAT_L)
    ellipse(288, 548, 22, 28, PINK)
    # right paw planted on a glowing, depressed key, key still visible
    line(630, 706, 700, 820, 62, CAT)
    rect(664, 844, 118, 44, GLOW)                  # the pressed key, lit
    rect(664, 844, 118, 13, WHITE)
    ellipse(706, 840, 54, 38, CAT_L, .3)
    for px, py in ((676, 816), (708, 806), (740, 818)):
        circle(px, py, 17, CAT_L)
    for r in (92, 128):                            # glow arcs off the key
        ring(724, 858, r, 9, GLOW, math.radians(215), math.radians(325))

    # spacebar in front, untouched and innocent
    rect(352, 936, 320, 30, KEY)
    rect(352, 936, 320, 9, WHITE)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        r0, r1, o = 2 * y * CW * 3, (2 * y + 1) * CW * 3, y * W * 3
        for x in range(W):
            i0, i1, j = r0 + 6 * x, r1 + 6 * x, o + 3 * x
            for k in range(3):
                out[j + k] = (buf[i0 + k] + buf[i0 + 3 + k] +
                              buf[i1 + k] + buf[i1 + 3 + k] + 2) >> 2
    return bytes(out)


def png_bytes(rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw()
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(downsample())
    assert len(data) <= 1024 * 1024
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
