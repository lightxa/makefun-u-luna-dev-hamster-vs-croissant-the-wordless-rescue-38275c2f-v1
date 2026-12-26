#!/usr/bin/env python3
"""Wordless rescue: a tiny hamster drags a giant croissant home.

PIL only, deterministic, offline. Writes /output/entry.png with a
./entry.png fallback. No text is drawn anywhere in the image.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 2
W = H = 1024


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def ellipse(d, xy, **kw):
    d.ellipse(box(*xy), **kw)


def line(d, seq, fill, width=4):
    d.line(pts(seq), fill=fill, width=sc(width), joint="curve")


def arc(d, xy, start, end, fill, width=4):
    d.arc(box(*xy), start, end, fill=fill, width=sc(width))


def poly(d, seq, **kw):
    d.polygon(pts(seq), **kw)


def rrect(d, xy, radius, **kw):
    d.rounded_rectangle(box(*xy), radius=sc(radius), **kw)


def draw_kitchen(d):
    # Mint backsplash wall.
    d.rectangle(box(0, 0, W, 690), fill=(178, 222, 205))
    for x in range(0, W + 1, 128):
        line(d, [(x, 0), (x, 690)], (150, 201, 184), 3)
    for y in range(0, 691, 92):
        line(d, [(0, y), (W, y)], (150, 201, 184), 3)
    # Warm morning glow.
    ellipse(d, (-260, -300, 560, 420), fill=(255, 238, 190))
    d.rectangle(box(0, 0, W, 690), fill=(178, 222, 205))
    for x in range(0, W + 1, 128):
        line(d, [(x, 0), (x, 690)], (152, 203, 186), 3)
    for y in range(0, 691, 92):
        line(d, [(0, y), (W, y)], (152, 203, 186), 3)

    # Morning window, top right.
    rrect(d, (690, 54, 968, 330), 18, fill=(255, 244, 196),
          outline=(126, 84, 52), width=sc(12))
    ellipse(d, (806, 92, 892, 178), fill=(255, 196, 86))
    poly(d, [(690, 286), (790, 210), (880, 262), (968, 214), (968, 330),
             (690, 330)], fill=(174, 214, 166))
    line(d, [(829, 54), (829, 330)], (126, 84, 52), 9)
    line(d, [(690, 192), (968, 192)], (126, 84, 52), 9)
    # Curtains.
    poly(d, [(690, 54), (752, 54), (724, 250), (690, 286)],
         fill=(244, 145, 130))
    poly(d, [(968, 54), (906, 54), (934, 250), (968, 286)],
         fill=(244, 145, 130))

    # Jar shelf, top left.
    rrect(d, (56, 238, 430, 262), 8, fill=(146, 96, 58))
    jars = [(82, 150, 150, 238, (248, 214, 150)),
            (172, 126, 252, 238, (236, 164, 120)),
            (274, 158, 344, 238, (196, 224, 178)),
            (362, 140, 420, 238, (248, 196, 196))]
    for x0, y0, x1, y1, fill in jars:
        rrect(d, (x0, y0, x1, y1), 14, fill=fill,
              outline=(120, 82, 54), width=sc(5))
        rrect(d, (x0 - 4, y0 - 18, x1 + 4, y0 + 4), 8,
              fill=(146, 96, 58))
        ellipse(d, (x0 + 12, y0 + 22, x0 + 30, y1 - 28),
                fill=(255, 255, 255))

    # Hanging utensils.
    for x in (500, 566, 632):
        line(d, [(x, 70), (x, 150)], (110, 76, 50), 6)
        ellipse(d, (x - 24, 150, x + 24, 214), fill=(205, 214, 218),
                outline=(110, 120, 126), width=sc(5))

    # Wooden counter.
    d.rectangle(box(0, 690, W, H), fill=(176, 116, 70))
    d.rectangle(box(0, 690, W, 724), fill=(205, 144, 92))
    for y in (760, 836, 916, 982):
        line(d, [(0, y), (W, y)], (146, 92, 54), 5)
    for x, y in [(120, 800), (360, 884), (700, 796), (920, 900),
                 (540, 962)]:
        arc(d, (x, y, x + 90, y + 28), 0, 180, (150, 96, 56), 4)

    # Checkered towel under the rescue route.
    poly(d, [(150, 842), (986, 842), (1024, 968), (104, 968)],
         fill=(250, 246, 232))
    for i in range(9):
        x = 150 + i * 104
        line(d, [(x, 842), (x - 18, 968)], (232, 122, 112), 10)
    for y in (884, 926):
        line(d, [(128, y), (1006, y)], (232, 122, 112), 10)


def draw_house(d):
    # Shadow and little wooden house at left, the destination.
    ellipse(d, (42, 806, 300, 862), fill=(128, 80, 48))
    rrect(d, (72, 612, 262, 828), 16, fill=(238, 196, 140),
          outline=(126, 84, 52), width=sc(7))
    poly(d, [(46, 626), (167, 500), (288, 626)], fill=(196, 92, 76),
         outline=(126, 62, 50))
    for x, y in [(104, 592), (140, 562), (176, 548), (212, 566)]:
        line(d, [(x, y), (x + 20, y - 34)], (168, 72, 60), 6)
    # Round door, open and welcoming.
    ellipse(d, (124, 676, 220, 826), fill=(112, 70, 44),
            outline=(90, 56, 36), width=sc(7))
    ellipse(d, (140, 694, 204, 812), fill=(66, 42, 30))
    ellipse(d, (198, 744, 214, 760), fill=(255, 205, 92))
    # Round window with warm light.
    ellipse(d, (86, 626, 132, 672), fill=(255, 226, 150),
            outline=(126, 84, 52), width=sc(6))
    line(d, [(109, 626), (109, 672)], (126, 84, 52), 5)
    # Tiny welcome mat and crumbs by the door.
    poly(d, [(104, 828), (244, 828), (268, 862), (82, 862)],
         fill=(214, 112, 96))


def draw_croissant(d):
    # Flour and crumb trail on the towel, showing how far it has come.
    for x, y, r in [(560, 884, 16), (650, 906, 12), (742, 886, 18),
                    (838, 910, 13), (930, 888, 16), (606, 932, 10),
                    (792, 936, 11), (890, 934, 9)]:
        ellipse(d, (x, y, x + r * 2, y + r), fill=(255, 252, 240))
    for x, y in [(590, 866), (688, 884), (770, 862), (864, 884),
                 (950, 862), (720, 922), (826, 924)]:
        ellipse(d, (x, y, x + 18, y + 11), fill=(214, 150, 82))
    # Soft shadow, kept light so the towel stays visible.
    ellipse(d, (540, 796, 1006, 856), fill=(154, 102, 62))
    # Giant crescent built from overlapping golden segments, tip at left
    # where the hamster pulls, fat body sweeping to the right and
    # tapering again at the far end.
    segments = [
        (492, 700, 596, 782, (232, 164, 84)),
        (556, 640, 700, 800, (240, 178, 92)),
        (648, 598, 824, 810, (246, 190, 100)),
        (756, 606, 916, 802, (240, 178, 92)),
        (848, 646, 986, 790, (232, 164, 84)),
        (916, 694, 1016, 772, (222, 150, 76)),
    ]
    for x0, y0, x1, y1, fill in segments:
        ellipse(d, (x0, y0, x1, y1), fill=fill,
                outline=(176, 108, 48), width=sc(7))
    # Layered pastry ridges, leaning with the drag direction.
    ridges = [(584, 656, 646, 792), (688, 616, 762, 808),
              (800, 622, 870, 800), (894, 662, 948, 784)]
    for xy in ridges:
        arc(d, xy, 300, 80, (196, 124, 56), 9)
        arc(d, (xy[0] + 16, xy[1] + 14, xy[2] - 8, xy[3] - 12),
            300, 80, (255, 216, 142), 7)
    # Toasted speckles and glossy highlights.
    for x, y in [(640, 680), (730, 646), (826, 664), (906, 700),
                 (700, 726), (790, 716), (880, 738)]:
        ellipse(d, (x, y, x + 26, y + 12), fill=(204, 132, 62))
    for x, y in [(676, 632), (776, 620), (866, 646)]:
        arc(d, (x, y, x + 74, y + 40), 190, 330, (255, 232, 170), 9)


def draw_hamster(d):
    # Skid marks where the feet keep slipping on the counter.
    for x, y in [(318, 856), (430, 866)]:
        arc(d, (x, y, x + 120, y + 26), 0, 180, (146, 92, 54), 6)
        arc(d, (x + 18, y + 12, x + 108, y + 34), 0, 180,
            (250, 246, 232), 5)
    # Shadow.
    ellipse(d, (306, 806, 556, 856), fill=(154, 102, 62))
    # Braced feet, heels dug in.
    ellipse(d, (330, 806, 424, 850), fill=(250, 214, 184),
            outline=(150, 96, 64), width=sc(6))
    ellipse(d, (420, 818, 520, 858), fill=(250, 214, 184),
            outline=(150, 96, 64), width=sc(6))
    for x in (356, 382, 452, 480):
        line(d, [(x, 830), (x - 8, 848)], (190, 128, 92), 5)
    # Body leaning left, away from the croissant.
    ellipse(d, (322, 612, 540, 838), fill=(244, 184, 120),
            outline=(150, 96, 64), width=sc(7))
    ellipse(d, (356, 680, 500, 832), fill=(255, 232, 204))
    # Ears.
    ellipse(d, (344, 560, 416, 640), fill=(244, 184, 120),
            outline=(150, 96, 64), width=sc(6))
    ellipse(d, (362, 580, 398, 622), fill=(248, 170, 164))
    ellipse(d, (452, 548, 526, 630), fill=(244, 184, 120),
            outline=(150, 96, 64), width=sc(6))
    ellipse(d, (470, 568, 508, 612), fill=(248, 170, 164))
    # Head with puffed cheeks.
    ellipse(d, (330, 566, 548, 752), fill=(248, 196, 138),
            outline=(150, 96, 64), width=sc(7))
    ellipse(d, (326, 640, 438, 740), fill=(255, 226, 196))
    ellipse(d, (452, 640, 556, 738), fill=(255, 226, 196))
    ellipse(d, (352, 676, 408, 716), fill=(248, 168, 156))
    ellipse(d, (482, 676, 536, 714), fill=(248, 168, 156))
    # Closed determined eyes, squeezed shut.
    arc(d, (372, 626, 424, 664), 15, 165, (90, 56, 40), 8)
    arc(d, (466, 626, 518, 664), 15, 165, (90, 56, 40), 8)
    # Brows angled steeply with effort.
    line(d, [(366, 612), (424, 632)], (120, 76, 48), 9)
    line(d, [(524, 612), (466, 632)], (120, 76, 48), 9)
    # Nose and gritted teeth.
    ellipse(d, (430, 666, 458, 690), fill=(232, 116, 116))
    rrect(d, (408, 696, 482, 724), 10, fill=(255, 255, 255),
          outline=(90, 56, 40), width=sc(6))
    for x in (426, 445, 464):
        line(d, [(x, 698), (x, 722)], (190, 160, 140), 4)
    line(d, [(410, 710), (480, 710)], (190, 160, 140), 4)
    # Arms stretched right and straining, tapered, paws on the tip.
    poly(d, [(470, 676), (566, 706), (580, 742), (478, 724)],
         fill=(244, 184, 120), outline=(150, 96, 64))
    poly(d, [(462, 730), (558, 748), (570, 784), (470, 776)],
         fill=(238, 172, 108), outline=(150, 96, 64))
    ellipse(d, (548, 706, 606, 758), fill=(250, 214, 184),
            outline=(150, 96, 64), width=sc(6))
    ellipse(d, (540, 744, 598, 794), fill=(250, 214, 184),
            outline=(150, 96, 64), width=sc(6))
    for x, y in [(572, 720), (588, 734), (566, 760), (584, 774)]:
        line(d, [(x, y), (x + 16, y + 10)], (190, 128, 92), 5)
    # Sweat drops flying off with the effort.
    for x, y, r in [(300, 560, 17), (262, 618, 13), (560, 548, 15),
                    (596, 606, 11), (330, 500, 12)]:
        poly(d, [(x, y - r * 2), (x - r, y + r), (x + r, y + r)],
             fill=(140, 205, 240))
        ellipse(d, (x - r, y, x + r, y + r * 2), fill=(140, 205, 240))
        ellipse(d, (x - r // 2, y + 4, x, y + r), fill=(220, 242, 252))
    # Short strain lines above the back, clear of the house.
    for x, y in [(356, 520), (420, 502), (486, 516)]:
        line(d, [(x, y), (x - 30, y - 26)], (120, 170, 158), 7)
    # Little tail.
    ellipse(d, (306, 764, 356, 812), fill=(255, 226, 196),
            outline=(150, 96, 64), width=sc(5))


def main():
    img = Image.new("RGB", (W * S, H * S), (178, 222, 205))
    d = ImageDraw.Draw(img, "RGBA")
    draw_kitchen(d)
    draw_house(d)
    draw_croissant(d)
    draw_hamster(d)
    img = img.resize((W, H), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60,
                                               threshold=2))
    out = "/output/entry.png"
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        img.save(out, optimize=True)
    except OSError:
        out = "./entry.png"
        img.save(out, optimize=True)
    size = os.path.getsize(out)
    assert img.size == (1024, 1024), img.size
    assert size < 1024 * 1024, size
    print(out, img.size, size)


if __name__ == "__main__":
    main()
