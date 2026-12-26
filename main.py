#!/usr/bin/env python3
"""Wordless comedy picture: a tiny hamster hauling a giant croissant.

Pure PIL, deterministic, offline. Drawn at 2x supersample, saved 1024x1024.
No text, captions or sound-effect lettering anywhere in the picture.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

S = 2
W = H = 1024 * S

def sc(v):
    return v * S

def pts(seq):
    return [(x * S, y * S) for x, y in seq]

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def vgrad(size, top, bottom):
    w, h = size
    img = Image.new("RGB", (1, h))
    for y in range(h):
        img.putpixel((0, y), lerp(top, bottom, y / max(1, h - 1)))
    return img.resize((w, h))

def smooth(points, closed=True, samples=14):
    """Catmull-Rom spline through points."""
    if len(points) < 3:
        return points
    p = list(points)
    if closed:
        ext = [p[-1]] + p + [p[0], p[1]]
    else:
        ext = [p[0]] + p + [p[-1]]
    out = []
    n = len(p) if closed else len(p) - 1
    for i in range(n):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    if not closed:
        out.append(p[-1])
    return out

def shape(draw, points, fill, outline=None, width=5):
    sp = pts(smooth(points, closed=True))
    draw.polygon(sp, fill=fill)
    if outline:
        draw.line(sp + [sp[0]], fill=outline, width=int(width * S), joint="curve")

def line(draw, points, fill, width=5, closed=False):
    sp = pts(smooth(points, closed=closed))
    if closed:
        sp = sp + [sp[0]]
    draw.line(sp, fill=fill, width=int(width * S), joint="curve")
    # round caps
    r = width * S / 2
    for (x, y) in (sp[0], sp[-1]):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)

def ell(draw, box, fill, outline=None, width=5):
    b = [v * S for v in box]
    draw.ellipse(b, fill=fill, outline=outline, width=int(width * S) if outline else 1)

def rrect(draw, box, rad, fill, outline=None, width=5):
    b = [v * S for v in box]
    draw.rounded_rectangle(b, radius=rad * S, fill=fill, outline=outline,
                           width=int(width * S) if outline else 1)

def rot_ellipse(base, cx, cy, rx, ry, angle, fill, outline=None, width=5):
    pad = int(max(rx, ry) * S + width * S * 2 + 8)
    layer = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([pad - rx * S, pad - ry * S, pad + rx * S, pad + ry * S],
              fill=fill + (255,) if len(fill) == 3 else fill,
              outline=(outline + (255,)) if outline else None,
              width=int(width * S) if outline else 1)
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    base.alpha_composite(layer, (int(cx * S - pad), int(cy * S - pad)))

OUTLINE = (92, 52, 32)

def main():
    img = vgrad((W, H), (255, 238, 205), (250, 214, 170)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")

    # ---- warm window light, top right ----
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(pts([(560, -260), (1180, 360)]), fill=(255, 246, 200, 120))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60 * S)))
    d = ImageDraw.Draw(img, "RGBA")

    # window frame
    rrect(d, (648, 52, 968, 356), 26, (255, 252, 238), OUTLINE, 6)
    rrect(d, (672, 76, 944, 332), 16, (186, 226, 232))
    # sky sun + hills in window
    ell(d, (830, 96, 916, 182), (255, 214, 92))
    shape(d, [(672, 300), (760, 226), (850, 286), (944, 238), (944, 332), (672, 332)],
          (150, 196, 140))
    shape(d, [(672, 332), (790, 262), (900, 316), (944, 300), (944, 332)],
          (116, 176, 118))
    d.line(pts([(808, 76), (808, 332)]), fill=(255, 252, 238), width=14 * S)
    d.line(pts([(672, 204), (944, 204)]), fill=(255, 252, 238), width=14 * S)
    rrect(d, (648, 52, 968, 356), 26, None, OUTLINE, 6)
    # little plant on sill
    shape(d, [(690, 302), (742, 302), (732, 348), (700, 348)], (196, 96, 64), OUTLINE, 4)
    for (x, y, a) in [(700, 278, -40), (716, 264, -8), (734, 280, 34)]:
        rot_ellipse(img, x, y, 12, 30, a, (86, 160, 92), (52, 110, 62), 3)
    d = ImageDraw.Draw(img, "RGBA")

    # shelf with jars, left middle
    rrect(d, (52, 336, 430, 360), 8, (176, 116, 70), OUTLINE, 4)
    for (x, col, lid) in [(86, (244, 178, 96), (196, 96, 64)),
                          (196, (250, 232, 190), (120, 168, 150)),
                          (306, (232, 120, 110), (150, 80, 60))]:
        rrect(d, (x, 248, x + 84, 338), 14, col, OUTLINE, 4)
        rrect(d, (x + 8, 232, x + 76, 254), 8, lid, OUTLINE, 4)
        ell(d, (x + 18, 278, x + 34, 306), (255, 242, 218))

    # ---- tiled backsplash ----
    d.rectangle(pts([(0, 452), (1024, 648)]), fill=(168, 205, 190))
    for row in range(3):
        y0 = 452 + row * 66
        off = 64 if row % 2 else 0
        for col in range(-1, 9):
            x0 = col * 128 + off
            tile = lerp((178, 214, 198), (152, 196, 178), ((row + col) % 3) / 2)
            rrect(d, (x0 + 5, y0 + 5, x0 + 123, y0 + 61), 10, tile)
    d.line(pts([(0, 452), (1024, 452)]), fill=(120, 164, 148), width=5 * S)

    # ---- wooden counter ----
    counter = vgrad((W, int(376 * S)), (214, 150, 92), (168, 104, 58))
    img.paste(counter, (0, int(648 * S)))
    d = ImageDraw.Draw(img, "RGBA")
    # plank seams converging slightly
    for i, x in enumerate([-120, 120, 360, 600, 840, 1080]):
        d.line(pts([(x + 90, 648), (x - 40, 1024)]), fill=(140, 84, 44, 160), width=4 * S)
    for y in (736, 842, 946):
        d.line(pts([(0, y), (1024, y)]), fill=(146, 90, 48, 120), width=3 * S)
    # wood grain strokes
    grain = [(60, 700, 210), (700, 700, 880), (120, 900, 330), (760, 920, 960),
             (420, 790, 560), (60, 800, 170)]
    for (x0, y, x1) in grain:
        line(d, [(x0, y), ((x0 + x1) / 2, y + 7), (x1, y)], (150, 94, 52, 110), 4)
    d.line(pts([(0, 648), (1024, 648)]), fill=(120, 72, 38), width=6 * S)
    # soft light pool on counter
    pool = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pool)
    pd.ellipse(pts([(180, 640), (1020, 940)]), fill=(255, 236, 180, 70))
    img.alpha_composite(pool.filter(ImageFilter.GaussianBlur(50 * S)))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- checkered tea towel trailing under the croissant ----
    towel = [(505, 815), (700, 780), (940, 795), (985, 855),
             (800, 905), (560, 895), (490, 855)]
    d.polygon(pts(towel), fill=(250, 244, 228))
    towel_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(towel_mask).polygon(pts(towel), fill=255)
    checks = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(checks)
    for x in range(520, 990, 64):
        cd.line(pts([(x, 770), (x - 26, 915)]), fill=(224, 110, 96, 150), width=15 * S)
    for y in (818, 862):
        cd.line(pts([(480, y + 16), (995, y - 8)]), fill=(224, 110, 96, 130), width=13 * S)
    checks.putalpha(Image.composite(checks.split()[3], Image.new("L", (W, H), 0), towel_mask))
    img.alpha_composite(checks)
    d = ImageDraw.Draw(img, "RGBA")
    d.line(pts(towel + [towel[0]]), fill=(150, 110, 80), width=4 * S, joint='curve')

    # ---- hamster house (the destination), far left ----
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse(pts([(30, 792), (300, 862)]), fill=(150, 96, 54, 70))
    sd.ellipse(pts([(210, 812), (560, 892)]), fill=(150, 96, 54, 75))
    sd.ellipse(pts([(540, 772), (980, 884)]), fill=(150, 96, 54, 80))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10 * S)))
    d = ImageDraw.Draw(img, "RGBA")

    # cardboard house
    shape(d, [(58, 828), (58, 640), (150, 560), (242, 640), (242, 828)],
          (222, 172, 112), OUTLINE, 6)
    shape(d, [(40, 648), (150, 544), (260, 648), (232, 648), (150, 576), (68, 648)],
          (196, 96, 64), OUTLINE, 5)
    # round door, dark inside, warm rim
    ell(d, (102, 688, 198, 822), (74, 44, 30), (150, 96, 52), 7)
    ell(d, (118, 706, 182, 820), (52, 32, 22))
    # tiny round window with glow
    ell(d, (176, 612, 222, 658), (255, 220, 130), OUTLINE, 4)
    d.line(pts([(199, 612), (199, 658)]), fill=OUTLINE, width=3 * S)
    d.line(pts([(176, 635), (222, 635)]), fill=OUTLINE, width=3 * S)
    # heart over door (wordless welcome)
    hx, hy = 92, 640
    shape(d, [(hx, hy + 22), (hx - 20, hy - 2), (hx - 10, hy - 20), (hx, hy - 8),
              (hx + 10, hy - 20), (hx + 20, hy - 2)], (232, 110, 110), (160, 66, 66), 3)

    # flour paw-print trail from house to hamster
    for (x, y) in [(266, 856), (304, 838), (266, 818), (308, 800)]:
        ell(d, (x, y, x + 24, y + 14), (252, 240, 218))

    # skid marks where feet slip
    for (x0, y0, x1, y1) in [(300, 862, 392, 850), (330, 884, 430, 872)]:
        line(d, [(x0, y0), ((x0 + x1) / 2, y0 - 4), (x1, y1)], (110, 66, 34, 150), 6)

    # ================= CROISSANT (giant, right) =================
    # centerline: left tip at the hamster's paws, sweeping up and over
    # to a right tip that droops toward the counter (classic crescent)
    spine_ctrl = [(556, 708), (612, 606), (706, 532), (818, 512),
                  (906, 566), (952, 664), (944, 762)]
    center = smooth(spine_ctrl, closed=False, samples=10)
    steps = len(center) - 1
    widths = []
    for i in range(steps + 1):
        t = i / steps
        widths.append(15 + 90 * (math.sin(math.pi * min(1.0, t * 1.04)) ** 0.8))
    left_side, right_side = [], []
    for i, (x, y) in enumerate(center):
        j = min(i + 1, steps)
        k = max(i - 1, 0)
        dx, dy = center[j][0] - center[k][0], center[j][1] - center[k][1]
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n
        wdt = widths[i]
        left_side.append((x + nx * wdt, y + ny * wdt))
        right_side.append((x - nx * wdt, y - ny * wdt))
    body_pts = left_side + right_side[::-1]

    # gradient-filled body via mask
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.polygon(pts(body_pts), fill=255)
    grad = vgrad((W, H), (246, 178, 92), (196, 110, 44)).convert("RGBA")
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.line(pts(body_pts + [body_pts[0]]), fill=(122, 66, 28), width=7 * S, joint="curve")

    # segment bands across the body (the flaky layers)
    for t in (0.14, 0.30, 0.46, 0.62, 0.78, 0.90):
        i = int(t * steps)
        x, y = center[i]
        j = min(i + 1, steps)
        dx, dy = center[j][0] - center[i - 1][0], center[j][1] - center[i - 1][1]
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n
        wdt = widths[i] * 0.98
        # curved band: bow it along the body direction
        bx, by = dx / n, dy / n
        band = [(x + nx * wdt, y + ny * wdt),
                (x + bx * 15, y + by * 15),
                (x - nx * wdt, y - ny * wdt)]
        line(d, band, (164, 96, 42), 7)
        band2 = [(px + bx * 11, py + by * 11) for (px, py) in band]
        line(d, band2, (252, 212, 144), 5)

    # toasted spots + flaky highlights, clipped to body
    deco = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    spots = [(640, 590, 34, 16), (745, 535, 46, 20), (850, 560, 40, 18),
             (918, 645, 30, 15), (685, 605, 34, 15), (805, 590, 40, 16),
             (588, 660, 20, 10), (940, 730, 17, 9)]
    for (x, y, rx, ry) in spots:
        dd.ellipse(pts([(x - rx, y - ry), (x + rx, y + ry)]), fill=(172, 92, 36, 62))
    for (x, y, rx, ry) in [(675, 552, 46, 13), (800, 520, 56, 15), (892, 585, 40, 12)]:
        dd.ellipse(pts([(x - rx, y - ry), (x + rx, y + ry)]), fill=(255, 226, 160, 88))
    deco.putalpha(Image.composite(deco.split()[3], Image.new("L", (W, H), 0), mask))
    img.alpha_composite(deco)
    d = ImageDraw.Draw(img, "RGBA")
    d.line(pts(body_pts + [body_pts[0]]), fill=(122, 66, 28), width=7 * S, joint="curve")

    # contact shadows where the pastry meets towel and counter
    contact = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    kd = ImageDraw.Draw(contact)
    kd.ellipse(pts([(855, 752), (985, 800)]), fill=(150, 96, 54, 90))
    img.alpha_composite(contact.filter(ImageFilter.GaussianBlur(8 * S)))
    d = ImageDraw.Draw(img, "RGBA")

    # crumbs scattered along the drag path
    crumbs = [(520, 852, 13), (578, 876, 10), (640, 858, 12), (712, 884, 9),
              (492, 824, 8), (800, 872, 11), (880, 850, 9), (455, 866, 8)]
    for (x, y, r) in crumbs:
        shape(d, [(x - r, y), (x - r // 2, y - r), (x + r // 2, y - r + 2),
                  (x + r, y + 2), (x, y + r - 2)], (222, 156, 80), (150, 92, 40), 3)

    # ================= HAMSTER (tiny, straining) =================
    # tail
    ell(d, (258, 766, 306, 812), (250, 240, 226), OUTLINE, 4)
    # back foot braced, pink sole toward viewer
    rot_ellipse(img, 330, 842, 50, 25, 18, (250, 214, 188), OUTLINE, 5)
    d = ImageDraw.Draw(img, "RGBA")
    for dx in (-26, 0, 26):
        ell(d, (330 + dx - 10, 828, 330 + dx + 10, 850), (244, 160, 150), (190, 104, 96), 3)
    # front foot dug in
    rot_ellipse(img, 424, 848, 48, 24, -14, (250, 214, 188), OUTLINE, 5)
    d = ImageDraw.Draw(img, "RGBA")
    for dx in (-24, 2, 26):
        ell(d, (424 + dx - 9, 834, 424 + dx + 9, 854), (244, 160, 150), (190, 104, 96), 3)

    # body leaning back (head up-right, rump low-left)
    body = [(300, 800), (282, 716), (318, 640), (392, 592), (466, 606),
            (506, 664), (492, 744), (440, 812), (362, 836)]
    shape(d, body, (244, 176, 104), OUTLINE, 6)
    # cream belly / cheek patch
    shape(d, [(330, 806), (322, 726), (356, 662), (420, 636), (470, 676),
              (458, 756), (410, 814)], (255, 240, 216))
    # orange back patch
    shape(d, [(300, 740), (300, 668), (348, 616), (404, 600), (396, 656),
              (348, 700), (322, 752)], (226, 138, 72))
    # fur tuft strokes
    for (x, y) in [(322, 650), (306, 700), (330, 618)]:
        line(d, [(x, y), (x - 16, y + 16)], (196, 112, 56), 5)

    # ear (back) + ear (front)
    ell(d, (352, 548, 420, 622), (226, 138, 72), OUTLINE, 5)
    ell(d, (370, 566, 404, 606), (248, 178, 168))
    ell(d, (420, 556, 486, 626), (244, 176, 104), OUTLINE, 5)
    ell(d, (438, 574, 470, 610), (248, 178, 168))

    # muzzle reaching right to the croissant tip
    shape(d, [(446, 640), (512, 648), (540, 686), (522, 728), (462, 738), (436, 692)],
          (255, 240, 216), OUTLINE, 5)
    # puffed cheek
    ell(d, (404, 668, 492, 752), (255, 232, 200))
    # nose pressed to the pastry tip
    ell(d, (516, 668, 548, 696), (238, 120, 128), (176, 74, 84), 4)
    ell(d, (524, 672, 536, 682), (255, 190, 194))
    # mouth gripping: little teeth on the tip
    shape(d, [(500, 700), (534, 698), (530, 726), (504, 726)], (255, 255, 250), OUTLINE, 3)
    d.line(pts([(517, 699), (516, 725)]), fill=OUTLINE, width=3 * S)
    # squeezed-shut determined eye + raised brow
    line(d, [(464, 644), (440, 658), (464, 672)], (70, 42, 28), 9)
    # blush
    ell(d, (410, 700, 452, 728), (250, 178, 156))

    # arms stretched forward, paws gripping the croissant tip
    line(d, [(452, 730), (502, 714), (540, 718)], (244, 176, 104), 34)
    line(d, [(452, 730), (500, 716), (536, 724)], OUTLINE, 3)
    ell(d, (518, 694, 572, 744), (255, 240, 216), OUTLINE, 5)
    for dx in (0, 14, 28):
        line(d, [(534 + dx, 706), (538 + dx, 724)], (190, 140, 96), 4)
    line(d, [(438, 762), (488, 752), (524, 754)], (238, 164, 92), 30)
    ell(d, (504, 734, 552, 780), (255, 240, 216), OUTLINE, 5)
    for dx in (0, 13, 26):
        line(d, [(516 + dx, 748), (520 + dx, 764)], (190, 140, 96), 4)

    # sweat drops flying off (effort, wordless)
    for (x, y, r, a) in [(330, 540, 16, -30), (282, 600, 12, -50), (500, 548, 12, 10)]:
        shape(d, [(x, y - r * 1.5), (x + r, y + r * 0.6), (x, y + r), (x - r, y + r * 0.6)],
              (140, 205, 240), (84, 150, 196), 4)
        ell(d, (x - r // 2, y, x - r // 6, y + r // 2), (225, 245, 255))
    # dust motes in the light
    for (x, y, r) in [(620, 300, 5), (700, 380, 4), (560, 420, 4), (780, 300, 5), (660, 180, 4)]:
        ell(d, (x - r, y - r, x + r, y + r), (255, 250, 220, 170))

    # gentle vignette
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse(pts([(-260, -260), (1284, 1284)]), fill=(0, 0, 0, 0))
    # darken corners by inverting: draw dark then blur a ring mask
    ring = Image.new("L", (W, H), 0)
    rd = ImageDraw.Draw(ring)
    rd.rectangle([0, 0, W, H], fill=70)
    rd.ellipse(pts([(-200, -200), (1224, 1224)]), fill=0)
    ring = ring.filter(ImageFilter.GaussianBlur(90 * S))
    dark = Image.new("RGBA", (W, H), (80, 44, 20, 255))
    dark.putalpha(ring)
    img.alpha_composite(dark)

    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    dest = "/output/entry.png" if os.path.isdir("/output") else "./entry.png"
    out.save(dest, "PNG", optimize=True)
    print(dest, out.size, os.path.getsize(dest))

if __name__ == "__main__":
    main()
