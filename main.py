"""World's worst alarm clock vs. an orange cat who is not waking up.

Pure-stdlib flat illustration, drawn with span fills at 2x and box-downsampled
for clean edges. No text anywhere in the picture. Deterministic output.
Writes /output/entry.png (OUTPUT_DIR overrides the folder for local runs).
"""
import math
import os
import struct
import zlib

S = 2                      # supersampling factor
W = H = 1024
CW, CH = W * S, H * S
canvas = bytearray(CW * CH * 3)


def C(hex_color):
    return bytes.fromhex(hex_color)


# palette
WALL = C("1d3557")
WALL2 = C("24466e")
FLOOR = C("14273f")
RUG = C("e63946")
RUG2 = C("c92a38")
CREAM = C("fff3d6")
INK = C("1b1b2f")
CAT = C("f59e42")
CAT_D = C("d97b26")
CAT_L = C("ffc078")
PINK = C("ff8fab")
CLOCK = C("ffd166")
CLOCK_D = C("e8a93d")
RED = C("ef476f")
TEAL = C("2ec4b6")
WHITE = C("ffffff")
SWEAT = C("8ecae6")
MOON = C("ffe9a8")


def span(y, x0, x1, col):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = col * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, int(x * S), int((x + w) * S) - 1, col)


def ellipse(cx, cy, rx, ry, col, rot=0.0):
    """Filled ellipse, optionally rotated (radians)."""
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry)
    y0, y1 = int((cy - ext) * S), int((cy + ext) * S)
    for yy in range(y0, y1 + 1):
        py = yy / S - cy
        # solve for x range on this scanline in rotated frame
        # point (px,py); u=px*cr+py*sr, v=-px*sr+py*cr; (u/rx)^2+(v/ry)^2<=1
        a = (cr / rx) ** 2 + (sr / ry) ** 2
        b = 2 * py * (cr * sr / rx ** 2 - sr * cr / ry ** 2)
        c = (py * sr / rx) ** 2 + (py * cr / ry) ** 2 - 1
        disc = b * b - 4 * a * c
        if disc < 0:
            continue
        root = math.sqrt(disc)
        xa = cx + (-b - root) / (2 * a)
        xb = cx + (-b + root) / (2 * a)
        span(yy, int(xa * S), int(xb * S), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def ring(cx, cy, r, thick, col, a0=0.0, a1=2 * math.pi):
    steps = max(24, int(r * abs(a1 - a0) / 3))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), thick / 2, col)


def line(x0, y0, x1, y1, thick, col):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, col)


def poly(points, col):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        py = yy / S
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= py < y1) or (y1 <= py < y0):
                xs.append(x0 + (py - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, int(xs[i] * S), int(xs[i + 1] * S), col)


def arc_band(cx, cy, r, thick, col, a0, a1):
    ring(cx, cy, r, thick, col, a0, a1)


def draw():
    # room: night wall, floor, round rug
    rect(0, 0, W, 760, WALL)
    rect(0, 760, W, H - 760, FLOOR)
    for i in range(9):  # soft wall stripes
        if i % 2 == 0:
            rect(i * 128, 0, 64, 760, WALL2)
    ellipse(560, 880, 470, 120, RUG)
    ellipse(560, 880, 380, 92, RUG2)
    ellipse(560, 880, 290, 66, RUG)

    # window with moon, top-left corner, kept small
    rect(56, 56, 210, 250, INK)
    rect(70, 70, 182, 222, C("0e2a47"))
    circle(196, 140, 40, MOON)
    circle(216, 128, 34, C("0e2a47"))
    for sx, sy in ((104, 110), (128, 190), (96, 250), (222, 236)):
        circle(sx, sy, 5, WHITE)
    rect(152, 56, 10, 250, INK)
    rect(56, 172, 210, 10, INK)

    # ---- the cat: huge, curled on a cushion, right side ----
    ellipse(700, 800, 300, 92, TEAL)          # cushion
    ellipse(700, 786, 300, 92, C("35d6c4"))
    ellipse(712, 668, 272, 168, CAT)           # curled body
    ellipse(712, 700, 272, 140, CAT)
    # tail wrapping around the front
    arc_band(712, 690, 252, 42, CAT_D, math.radians(18), math.radians(158))
    arc_band(712, 690, 252, 15, CAT, math.radians(30), math.radians(70))
    # body stripes
    for sx, sy, rot in ((820, 560, .5), (880, 620, .7), (600, 540, -.4),
                        (540, 610, -.6)):
        ellipse(sx, sy, 16, 52, CAT_D, rot)
    # head resting on paws, facing viewer-left
    circle(618, 600, 148, CAT)
    poly([(512, 520), (548, 408), (614, 492)], CAT)     # left ear
    poly([(660, 478), (742, 396), (758, 516)], CAT)     # right ear
    poly([(534, 500), (554, 442), (592, 492)], PINK)
    poly([(682, 482), (726, 438), (734, 504)], PINK)
    ellipse(618, 652, 92, 66, CAT_L)                    # muzzle
    # blissfully closed eyes (downward arcs)
    arc_band(552, 596, 34, 11, INK, math.radians(15), math.radians(165))
    arc_band(686, 596, 34, 11, INK, math.radians(15), math.radians(165))
    # tiny nose + contented mouth
    poly([(604, 636), (632, 636), (618, 652)], PINK)
    arc_band(600, 656, 20, 8, INK, math.radians(20), math.radians(140))
    arc_band(638, 656, 20, 8, INK, math.radians(40), math.radians(160))
    # cheek blush + forehead stripes
    ellipse(516, 650, 30, 17, PINK)
    ellipse(724, 650, 30, 17, PINK)
    for sx in (578, 618, 658):
        ellipse(sx, 500, 10, 34, CAT_D)
    # whiskers
    for dy in (-14, 6, 26):
        line(540, 648 + dy // 2, 448, 640 + dy, 6, CREAM)
        line(700, 648 + dy // 2, 792, 640 + dy, 6, CREAM)
    # front paws tucked under chin
    ellipse(556, 744, 62, 34, CAT_L)
    ellipse(684, 744, 62, 34, CAT_L)
    for px in (536, 560, 664, 688):
        line(px, 726, px, 750, 6, CAT_D)
    # sleep bubbles drifting up
    for bx, by, br in ((800, 430, 17), (852, 368, 25), (920, 292, 36)):
        ring(bx, by, br, 7, SWEAT)

    # ---- the alarm clock: left, leaning in, screaming ----
    cx, cy = 300, 640
    # legs mid-stomp
    line(cx - 70, cy + 150, cx - 116, cy + 226, 26, INK)
    line(cx + 66, cy + 152, cx + 44, cy + 232, 26, INK)
    ellipse(cx - 128, cy + 234, 42, 17, RED)
    ellipse(cx + 40, cy + 240, 42, 17, RED)
    # bells, one drooping from exhaustion
    ellipse(cx - 128, cy - 168, 74, 48, RED, -0.7)
    ellipse(cx + 138, cy - 138, 74, 48, RED, 0.95)
    line(cx - 84, cy - 128, cx - 118, cy - 160, 16, INK)
    line(cx + 88, cy - 118, cx + 128, cy - 130, 16, INK)
    # hammer between bells, blurred mid-ring
    line(cx, cy - 158, cx + 52, cy - 216, 14, INK)
    circle(cx + 58, cy - 222, 21, INK)
    arc_band(cx, cy - 196, 84, 9, SWEAT, math.radians(200), math.radians(320))
    # body
    circle(cx, cy, 178, CLOCK_D)
    circle(cx, cy, 164, CLOCK)
    circle(cx, cy, 138, CREAM)
    # hour ticks, no numbers
    for i in range(12):
        a = i * math.pi / 6
        big = i % 3 == 0
        r0 = 112 if big else 122
        line(cx + r0 * math.cos(a), cy + r0 * math.sin(a),
             cx + 132 * math.cos(a), cy + 132 * math.sin(a),
             11 if big else 7, INK)
    # hands pointing at morning, kept clear of the squeezed eyes
    line(cx, cy, cx + 88, cy - 40, 15, INK)
    line(cx, cy, cx - 8, cy - 106, 11, RED)
    # screaming face: squeezed eyes + huge open mouth
    arc_band(cx - 56, cy - 34, 26, 10, INK, math.radians(180), math.radians(345))
    arc_band(cx + 58, cy - 34, 26, 10, INK, math.radians(195), math.radians(360))
    ellipse(cx, cy + 62, 52, 64, INK)
    ellipse(cx, cy + 96, 34, 30, RED)
    ellipse(cx - 96, cy + 30, 26, 15, PINK)
    ellipse(cx + 98, cy + 30, 26, 15, PINK)
    circle(cx, cy, 13, INK)
    # both arms flailing: it has tried everything
    line(cx + 148, cy + 56, cx + 216, cy + 6, 24, INK)
    circle(cx + 224, cy - 2, 21, WHITE)
    line(cx - 152, cy + 20, cx - 226, cy - 66, 24, INK)
    circle(cx - 232, cy - 74, 21, WHITE)
    # sweat drops flying off
    for dx, dy in ((-190, -210), (-238, -120), (196, -226), (238, -96)):
        ellipse(cx + dx, cy + dy, 15, 24, SWEAT, 0.4 if dx < 0 else -0.4)

    # ---- twist: the cat's paw, still asleep, presses the snooze button ----
    rect(cx - 36, cy - 200, 72, 28, RED)       # snooze button on the clock
    line(726, 536, 612, 436, 44, CAT)          # sleepy arm arches from the
    line(612, 436, 478, 404, 44, CAT)          # cat's back, over the clock,
    line(478, 404, 368, 432, 44, CAT)          # paw landing on the button
    ellipse(560, 416, 34, 13, CAT_D, 0.25)     # arm stripe
    ellipse(322, 440, 56, 38, CAT_L, -0.35)    # paw squashing the button
    for px, py in ((282, 426), (314, 414), (346, 420)):
        circle(px, py, 16, CAT_L)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * CW * 3
        r1 = (2 * y + 1) * CW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            for k in range(3):
                out[j + k] = (canvas[i0 + k] + canvas[i0 + 3 + k] +
                              canvas[i1 + k] + canvas[i1 + 3 + k] + 2) >> 2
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
