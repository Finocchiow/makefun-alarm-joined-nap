#!/usr/bin/env python3
"""It Gave Up and Joined the Nap.

Stdlib-only cartoon renderer (zlib/struct PNG writer, no Pillow) so it
runs in the grader sandbox. Writes a 1024x1024 PNG to /output/entry.png
when that directory exists, else ./output/entry.png.

The joke reads in one glance with no text anywhere: the alarm clock
tried everything -- a fallen megaphone and a spilled coffee sit on the
floor as evidence -- and then gave up. Its bells droop, its eyes are
shut, it yawns, and it sleeps leaning against the blissfully
unbothered orange cat, who never woke at all. Sleep bubbles, not
letters, drift from both of them under a high, pale sun.
"""
import math
import os
import struct
import zlib

W = H = 1024
INK = (46, 38, 34)
WALL = (250, 233, 196)
FLOOR = (205, 154, 105)
FLOOR_LINE = (178, 126, 80)
SUN = (246, 205, 110)
RUG = (94, 140, 150)
RUG_DARK = (70, 112, 122)
ORANGE = (238, 138, 52)
ORANGE_LIGHT = (250, 178, 96)
ORANGE_DARK = (198, 102, 34)
CREAM = (255, 246, 226)
PINK = (240, 150, 150)
RED = (205, 64, 58)
RED_DARK = (164, 44, 42)
METAL = (168, 178, 186)
METAL_DARK = (112, 124, 134)
FACE = (255, 251, 238)
COFFEE = (110, 66, 38)
BUBBLE = (214, 236, 242)

PX = bytearray(WALL * (W * H))


def span(x0, x1, y, color):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    if x1 > x0 and 0 <= y < H:
        i = (y * W + x0) * 3
        PX[i:i + (x1 - x0) * 3] = bytes(color) * (x1 - x0)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        span(x0, x1, y, color)


def ellipse(box, fill, outline=INK, width=7):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = max(1.0, (x1 - x0) / 2), max(1.0, (y1 - y0) / 2)
    for y in range(int(y0), int(y1) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(cx - dx, cx + dx + 1, y, fill)
    if outline and width:
        for a in range(900):
            th = a / 900 * 2 * math.pi
            disc(cx + rx * math.cos(th), cy + ry * math.sin(th),
                 width / 2, outline)


def disc(cx, cy, r, color):
    ellipse([cx - r, cy - r, cx + r, cy + r], color, None, 0)


def polygon(points, fill, outline=INK, width=7):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            if (ay <= y < by) or (by <= y < ay):
                nodes.append(ax + (y - ay) / (by - ay) * (bx - ax))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(nodes[i], nodes[i + 1] + 1, y, fill)
    if outline and width:
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            line(ax, ay, bx, by, outline, width)


def line(x0, y0, x1, y1, color, width=6):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for i in range(steps + 1):
        t = i / steps
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)


def arc(cx, cy, rx, ry, a0, a1, color, width=7):
    steps = 140
    for i in range(steps + 1):
        th = math.radians(a0 + (a1 - a0) * i / steps)
        disc(cx + rx * math.cos(th), cy + ry * math.sin(th), width / 2, color)


def bubble(cx, cy, r):
    ellipse([cx - r, cy - r, cx + r, cy + r], BUBBLE, METAL_DARK, 5)
    disc(cx - r * 0.35, cy - r * 0.35, max(3, r * 0.18), CREAM)


def draw():
    # Room: pale wall, high muted sun (it is already late), floor.
    rect(0, 700, W, H, FLOOR)
    for y in (760, 830, 905, 975):
        rect(0, y, W, y + 5, FLOOR_LINE)
    disc(880, 128, 62, SUN)
    ellipse([818, 66, 942, 190], SUN, (222, 172, 78), 6)
    # Window light patch behind the sleepers.
    polygon([(90, 90), (560, 90), (700, 700), (90, 700)],
            (253, 240, 208), None, 0)
    # Rug both of them have collapsed on.
    ellipse([90, 690, 950, 940], RUG, RUG_DARK, 8)
    ellipse([150, 720, 890, 905], (110, 156, 164), None, 0)

    # --- Evidence of effort, kept small on the floor ---
    # Fallen megaphone, mouth down, handle up.
    polygon([(120, 880), (268, 812), (292, 902), (150, 936)],
            RED, INK, 7)
    ellipse([96, 862, 158, 952], RED_DARK, INK, 7)
    ellipse([112, 884, 142, 930], (120, 34, 32), None, 0)
    line(238, 842, 286, 792, INK, 10)
    line(286, 792, 322, 812, INK, 10)
    # Spilled coffee and its tipped cup.
    ellipse([330, 884, 520, 940], COFFEE, None, 0)
    ellipse([380, 872, 470, 916], (128, 80, 46), None, 0)
    polygon([(300, 826), (362, 812), (376, 870), (312, 882)],
            CREAM, INK, 7)
    ellipse([354, 806, 386, 876], COFFEE, INK, 6)

    # --- The cat: one curled orange mass, deeply asleep (right) ---
    # Tail wrapping around the front of the body.
    arc(660, 742, 238, 112, 8, 172, ORANGE_DARK, 44)
    arc(660, 742, 238, 112, 8, 172, ORANGE, 30)
    for a in (35, 70, 105, 140):
        th = math.radians(a)
        x, y = 660 + 238 * math.cos(th), 742 + 112 * math.sin(th)
        line(x - 12, y - 14, x + 12, y + 14, ORANGE_DARK, 9)
    # Body.
    ellipse([452, 540, 930, 842], ORANGE, INK, 8)
    ellipse([520, 600, 880, 820], ORANGE_LIGHT, None, 0)
    # Back stripes.
    for x, y0, y1 in [(560, 566, 632), (640, 552, 626),
                      (724, 552, 626), (806, 570, 640)]:
        line(x, y0, x - 14, y1, ORANGE_DARK, 13)
    # Head resting on the paws, facing the viewer.
    polygon([(540, 566), (566, 462), (640, 536)], ORANGE, INK, 8)
    polygon([(560, 540), (574, 494), (612, 534)], PINK, None, 0)
    polygon([(742, 536), (806, 462), (830, 570)], ORANGE, INK, 8)
    polygon([(766, 534), (800, 496), (812, 544)], PINK, None, 0)
    ellipse([528, 500, 842, 776], ORANGE, INK, 8)
    ellipse([596, 620, 774, 760], CREAM, None, 0)
    # Closed, contented eyes: two downward arcs.
    arc(622, 606, 42, 30, 15, 165, INK, 9)
    arc(748, 606, 42, 30, 15, 165, INK, 9)
    # Nose and tiny sleeping mouth.
    polygon([(668, 648), (702, 648), (685, 668)], PINK, INK, 5)
    arc(668, 668, 18, 14, 0, 180, INK, 6)
    arc(702, 668, 18, 14, 0, 180, INK, 6)
    # Whiskers drooping with sleep.
    for x0, y0, x1, y1 in [(600, 656, 512, 640), (602, 676, 518, 682),
                           (770, 656, 858, 640), (768, 676, 852, 682)]:
        line(x0, y0, x1, y1, INK, 5)
    # Front paws tucked under the chin.
    ellipse([566, 736, 690, 800], ORANGE_LIGHT, INK, 7)
    ellipse([682, 736, 806, 800], ORANGE_LIGHT, INK, 7)
    line(614, 756, 614, 786, ORANGE_DARK, 6)
    line(730, 756, 730, 786, ORANGE_DARK, 6)

    # --- The alarm clock: slumped asleep against the cat (left) ---
    # Drooping bells on bent stalks, metal grey so they never read
    # as cat ears; a fat clapper and side knobs keep the silhouette.
    line(238, 356, 168, 300, METAL_DARK, 14)
    line(404, 356, 478, 306, METAL_DARK, 14)
    # Domed bells, tilted outward as they droop.
    for cx, cy, tilt in [(168, 306, -18), (478, 306, 18)]:
        pts = []
        for a in range(180, -1, -10):
            th = math.radians(a + tilt)
            pts.append((cx + 78 * math.cos(th), cy - 74 * math.sin(th)))
        pts.append((cx + 66, cy + 26))
        pts.append((cx - 66, cy + 26))
        polygon(pts, METAL, INK, 8)
        line(cx - 66, cy + 26, cx + 66, cy + 26, METAL_DARK, 8)
    disc(322, 252, 30, METAL_DARK)
    ellipse([292, 222, 352, 282], METAL, INK, 7)
    line(322, 282, 322, 322, METAL_DARK, 12)
    disc(322, 336, 17, INK)  # the clapper, hanging limp
    # Legs splayed, feet flat: it has sat down for good.
    line(232, 668, 176, 756, METAL_DARK, 16)
    line(414, 668, 478, 748, METAL_DARK, 16)
    ellipse([118, 744, 238, 786], METAL, INK, 7)
    ellipse([424, 736, 544, 778], METAL, INK, 7)
    # Body leaning toward the cat.
    ellipse([142, 320, 502, 700], RED, INK, 9)
    ellipse([182, 356, 462, 664], FACE, INK, 7)
    # Side knobs.
    disc(140, 512, 26, METAL)
    ellipse([114, 486, 166, 538], METAL, INK, 7)
    disc(504, 512, 26, METAL)
    ellipse([478, 486, 530, 538], METAL, INK, 7)
    # Tick marks only -- no numerals, no text of any kind.
    for a in range(0, 360, 30):
        th = math.radians(a)
        x0, y0 = 322 + 118 * math.cos(th), 510 + 122 * math.sin(th)
        x1, y1 = 322 + 132 * math.cos(th), 510 + 136 * math.sin(th)
        line(x0, y0, x1, y1, METAL_DARK, 7)
    # Hands drooped past the hour, pointing down like tired arms.
    line(322, 510, 282, 596, INK, 13)
    line(322, 510, 386, 584, INK, 10)
    disc(322, 510, 14, RED_DARK)
    # Its face: eyes shut, one big yawn, sweat of effort drying.
    arc(262, 452, 34, 24, 15, 165, INK, 9)
    arc(382, 452, 34, 24, 15, 165, INK, 9)
    ellipse([288, 540, 356, 624], (122, 52, 48), INK, 7)
    ellipse([304, 584, 340, 618], PINK, None, 0)
    for x, y in [(222, 428), (426, 428)]:
        polygon([(x, y - 26), (x - 13, y + 8), (x + 13, y + 8)],
                BUBBLE, METAL_DARK, 4)
        disc(x, y + 8, 13, BUBBLE)

    # Sleep bubbles drifting from both sleepers (never letters).
    bubble(520, 330, 24)
    bubble(580, 262, 34)
    bubble(668, 186, 46)
    bubble(756, 420, 22)
    bubble(822, 356, 32)
    bubble(896, 282, 42)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(PX[y * W * 3:(y + 1) * W * 3])

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as handle:
        handle.write(png)


def main():
    draw()
    if os.path.isdir("/output"):
        target = "/output/entry.png"
    else:
        os.makedirs("output", exist_ok=True)
        target = "output/entry.png"
    write_png(target)
    print(target)


if __name__ == "__main__":
    main()
