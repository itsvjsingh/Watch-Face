"""Akash, second look: every season and festival has its own place, lettering and dim screen.

    python tools/akash/scene2.py [gif]     -> previews/akash2-*.png
"""
import math, random, sys
from datetime import date, timedelta
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import scene as a
from scene import Pen, lay, glow, mix, rgb, S, K, R, D, mf, moon_mask, sun_alt, moon_alt, span, moon_age, sky_colors
G = 262                                               # where the ground starts
C, N = math.cos, math.sin
Y1, MX, MD, RZ, RI, B2, J5, J7 = ("yatra-one-latin-400", "mountains-of-christmas-latin-700", "modak-latin-400", "rozha-one-latin-400",
                                  "righteous-latin-400", "baloo-2-latin-700", "jost-latin-500", "jost-latin-700")

class Art:
    """Paints the full picture, and keeps the outlines for the dim screen."""
    def __init__(s): s.im = None; s.lines = []
    def L(s, m, c, line=None, w=1.4):
        lay(s.im, m, c)
        if line: s.lines.append(((m.im if isinstance(m, Pen) else m).copy(), line, w))
def outline(m, w):
    e = m
    for _ in range(max(1, round(w * K / 2))): e = e.filter(ImageFilter.MinFilter(3))
    return ImageChops.subtract(m, e)

# ---------- small things used in several scenes ----------
def person(p, x, y, h, arms=((-60, 1), (60, 1)), step=.16, skirt=False):
    """y = feet; arms = (angle from straight up, length)."""
    hd = h * .1; sh = y - h * .74
    p.dot(x, y - h + hd, hd); p.line([(x, sh - h * .06), (x, y - h * .42)], h * .17)
    if skirt: p.poly([(x - h * .07, y - h * .5), (x + h * .07, y - h * .5), (x + h * .27, y), (x - h * .27, y)])
    else:
        for s in (-1, 1): p.line([(x + s * h * .04, y - h * .44), (x + s * h * step, y)], h * .1)
    for an, l in arms:
        e = (x + h * .2 * N(R(an)) * l, sh - h * .2 * C(R(an)) * l * .5 + h * .03); p.line([(x, sh), e, (x + h * .4 * N(R(an)) * l, sh - h * .4 * C(R(an)) * l)], h * .075)
    return x + h * .4 * N(R(arms[0][0])) * arms[0][1], sh - h * .4 * C(R(arms[0][0])) * arms[0][1]
def pine(A, x, y, h, c="#12583f", snow="#f4f9ff", line="#3f9a72"):
    for k in range(4):
        w, t = h * (.16 + .075 * k), y - h + h * .2 * k
        A.L(Pen().poly([(x, t), (x + w, t + h * .36), (x - w, t + h * .36)]), mix(c, "#000000", .08 * k), line)
        if snow: lay(A.im, Pen().poly([(x, t), (x + w * .42, t + h * .15), (x + w * .15, t + h * .12), (x - w * .1, t + h * .17), (x - w * .42, t + h * .15)]), snow)
def lights(A, pts, cols, r=1.8, g=8):
    for i, (x, y) in enumerate(pts): c = cols[i % len(cols)]; glow(A.im, x, y, g, c, .85); lay(A.im, Pen().dot(x, y, r), "#fffbe6"); A.lines.append((Pen().dot(x, y, r * .9).im, c, 9))
def tower(A, x, w, h, c, lit, seed, top=0, line="#5872a8"):
    A.L(Pen().box(x, G - h, x + w, G).poly([(x, G - h), (x + w / 2, G - h - top), (x + w, G - h)]) if top else Pen().box(x, G - h, x + w, G), c, line, 1.1)
    if lit:
        r = random.Random(seed); p = Pen()
        for yy in np.arange(G - h + 5, G - 4, 7):
            for xx in np.arange(x + 3, x + w - 3, 5.5):
                if r.random() < .55: p.box(xx, yy, xx + 2, yy + 3)
        lay(A.im, p, "#ffd98a", lit); A.lines.append((p.im, "#8a6a2c", 9)) if lit > .9 else 0
def toran(A, y0=30):
    p1, p2, lf = Pen(), Pen(), Pen(); ends = [(40, 98), (105, 50), (170, 27), (233, 20), (296, 27), (361, 50), (426, 98)]
    for (x0, y), (x1, y1) in zip(ends, ends[1:]):
        for i in range(8): k = i / 8; (p1 if i % 2 else p2).dot(x0 + (x1 - x0) * k, y + (y1 - y) * k + 24 * N(math.pi * k), 5.8)
    for x0, y in ends[1:-1]:
        lf.poly([(x0, y + 2), (x0 + 6, y + 16), (x0, y + 34), (x0 - 6, y + 16)]); (p1).dot(x0, y + 39, 4.6)
    A.L(lf, "#2f9e44", "#2c7a3c"); A.L(p1, "#ff8a00", "#b8690f"); A.L(p2, "#ffc400", "#b8901a")
def mandala(im, x, y, r, c, al):
    p = Pen()
    for q, n in ((.3, 8), (.52, 12), (.76, 18), (1, 26)):
        p.ring(x, y, r * q, 1)
        for i in range(n):
            t = 2 * math.pi * i / n; w = math.pi / n
            p.line([(x + r * q * C(t - w), y + r * q * N(t - w)), (x + r * (q + .15) * C(t), y + r * (q + .15) * N(t)), (x + r * q * C(t + w), y + r * q * N(t + w))], 1.1)
    lay(im, p, c, al)
def hillline(seed, base, high, rough=1.0):
    r = random.Random(seed); ph = [r.uniform(0, 6.3) for _ in range(5)]
    return [(x, base - high * (.5 + .28 * N(x / 61 + ph[0]) + .16 * N(x / 27 + ph[1]) + .07 * rough * N(x / 9 + ph[2]))) for x in range(0, 470, 4)]
def ground(q): return Pen().poly(q + [(466, G + 30), (0, G + 30)])
def cloud(p, x, y, s):
    for dx, dy, k in ((-1, .2, .55), (-.4, -.15, .75), (.35, -.25, .85), (1, .15, .6)): p.dot(x + dx * s, y + dy * s, k * s * .8)
def palm(A, bx, by, top, lean, s=1.0, c="#2b1c1a", leaf="#1d6b45", line="#6fa07c"):
    tr = [(bx + lean * (i / 9) ** 1.6, by + (top - by) * i / 9) for i in range(10)]; A.L(Pen().line(tr, 5 * s), c, line, 1)
    tx, ty = tr[-1]; p = Pen()
    for an in (-178, -150, -118, -88, -58, -28, 0):
        q = [(tx + 46 * s * u * C(R(an)), ty + 40 * s * u * N(R(an)) + 30 * s * u * u) for u in np.linspace(0, 1, 7)]
        p.poly(q + [(x, y + 8 * s * math.sin(math.pi * i / 6)) for i, (x, y) in list(enumerate(q))[::-1]])
    A.L(p, leaf, line, 1); lay(A.im, Pen().dot(tx - 4, ty + 5, 3.4 * s).dot(tx + 4, ty + 6, 3.4 * s), "#7a4a22")
def splash(im, x, y, r, c, seed):
    rr = random.Random(seed)
    for _ in range(6): glow(im, x + rr.uniform(-.25, .25) * r, y + rr.uniform(-.2, .2) * r, r * rr.uniform(.6, 1), c, .55)
    p = Pen()
    for i in range(46): t, d = rr.uniform(0, 6.28), r * rr.uniform(.35, 1.15); p.dot(x + d * C(t), y + d * N(t), rr.choice((.9, 1.4, 2.4)))
    lay(im, p, c)

# ---------- places ----------
def winter(A, t, dk, mv):
    for i, (sd, b, h, c) in enumerate(((3, 212, 74, "#7f93b8"), (8, 236, 66, "#56709c"), (5, 262, 62, "#34507c"))):
        A.L(ground(hillline(sd, b, h)), mix(c, "#0a1230", dk * .8), "#3d5488", 1.2)
        lay(A.im, Pen().poly([(0, b - 14), (466, b - 10), (466, b + 6), (0, b + 4)]), mix("#f3ecf5", "#5a6694", dk), .5, 7)
    f = Pen().poly([(206, 262), (246, 218), (272, 176), (296, 160), (384, 158), (404, 180), (430, 214), (470, 236), (470, 270), (206, 270)]); A.L(f, mix("#4a5a72", "#0c1430", dk * .8), "#4a679f")
    w = Pen().box(296, 146, 384, 162)
    for x in range(296, 384, 9): w.box(x, 141, x + 5, 147)
    for x in (292, 336, 384): w.box(x - 7, 134, x + 7, 164).poly([(x - 9, 135), (x, 124), (x + 9, 135)])
    A.L(w, mix("#6b4a3c", "#1a1428", dk * .8), "#c98d52"); A.L(Pen().poly([(337, 124), (337, 106), (356, 111), (337, 116)]), "#ff8a1f", "#ff8a1f")
    A.L(ground([(0, 250), (90, 244), (220, 254), (360, 248), (466, 256)]), mix("#3d4a3a", "#0b1018", dk * .85))
    A.L(Pen().poly([(96, 256), (126, 212), (156, 256)]), "#e0702c", "#e08a4a"); lay(A.im, Pen().poly([(118, 256), (126, 222), (134, 256)]), "#ffdd8a")
    glow(A.im, 186, 246, 46, "#ff9a2e", .75); A.L(Pen().poly([(178, 256), (182, 238), (187, 226), (191, 240), (196, 256)]), "#ffb52e", "#ffb52e"); lay(A.im, Pen().line([(174, 257), (200, 252)], 3).line([(174, 252), (200, 257)], 3), "#4a2a1a")
def summer(A, t, dk, mv):
    A.L(Pen().box(0, 206, 466, 300), mix("#1fa3b8", "#0b2146", dk)); lay(A.im, Pen().box(0, 206, 466, 212), "#d8fbff", .5, 2)
    for i in range(9): lay(A.im, Pen().line([(x, 216 + i * 4 + 1.4 * N(x / 11 + i * 1.7 + mv)) for x in range(0, 470, 5)], 1.1), "#ffffff", .3)
    A.L(Pen().poly([(196, 216), (270, 216), (256, 232), (208, 232)]), "#8c2f22", "#c9583e"); A.L(Pen().poly([(230, 212), (230, 146), (274, 206)]), "#fff4dc", "#d8c79a"); A.L(Pen().poly([(226, 212), (226, 156), (200, 206)]), "#ffb03a", "#d8923a")
    A.L(ground([(0, 236), (80, 240), (180, 252), (300, 254), (400, 242), (466, 232)]), mix("#f3d08a", "#3a3550", dk), "#b89a5c", 1)
    palm(A, 62, 252, 112, 36, 1.25); palm(A, 398, 250, 134, -26, 1.05); palm(A, 428, 250, 164, 10, .85)
    A.L(Pen().poly([(296, 252), (326, 238), (330, 244), (302, 257)]).line([(330, 244), (326, 256)], 2), "#e8453c", "#e8453c"); A.L(Pen().poly([(300, 224), (314, 206), (336, 200), (358, 206), (368, 222)]), "#ff5d73", "#e0566a"); lay(A.im, Pen().poly([(322, 214), (336, 200), (348, 212)]), "#fff3d6"); lay(A.im, Pen().line([(336, 200), (340, 256)], 2), "#fff3d6")
def monsoon(A, t, dk, mv):
    for sd, b, h, c in ((2, 206, 92, "#5d8f7a"), (6, 236, 86, "#2f7a55")): A.L(ground(hillline(sd, b, h, 2)), mix(c, "#06161a", dk * .85), "#3c8a66", 1.2)
    A.L(Pen().poly([(0, 270), (0, 120), (44, 108), (82, 128), (112, 180), (140, 270)]), mix("#1c6b42", "#041410", dk * .8), "#3c9a66")
    A.L(Pen().poly([(466, 270), (466, 104), (424, 96), (384, 122), (350, 190), (330, 270)]), mix("#1f7547", "#041410", dk * .8), "#3c9a66")
    for x, y, w in ((60, 120, 7), (76, 132, 3), (404, 114, 8), (422, 104, 3)):
        f = Pen().poly([(x, y), (x + w, y), (x + w * 1.8, 262), (x - w * .8, 262)]); A.L(f, "#e9f8ff", "#9fd0e8", 1); lay(A.im, Pen().dot(x + w / 2, 258, w * 3), "#e9f8ff", .6, 5)
    v = Pen().box(110, 214, 372, 262)                                         # a local train on its viaduct
    for x in range(118, 366, 31): v.box(x, 234, x + 23, 264, 0).dot(x + 11.5, 234, 11.5, 0)
    A.L(v, mix("#8a7f76", "#1c1f2a", dk * .75), "#8f8478"); q = Pen().box(130, 190, 346, 212).poly([(346, 190), (358, 198), (360, 212), (346, 212)]); A.L(q, "#7b2d8e", "#b05cc4")
    lay(A.im, Pen().box(130, 206, 359, 210), "#f2f2f2"); w = Pen(); [w.box(x, 194, x + 9, 202) for x in range(135, 342, 14)]; lay(A.im, w, "#ffe9a0")
    lay(A.im, Pen().dot(359, 206, 2.4), "#ffffff"); glow(A.im, 372, 206, 26, "#fff3c0", .8); lay(A.im, Pen().box(110, 212, 372, 215), "#4a4038")
    c = Pen(); [cloud(c, x, y, s) for x, y, s in ((60, 34, 46), (160, 20, 54), (262, 26, 50), (360, 24, 54), (430, 54, 40))]; lay(A.im, c, "#2a3745", .95, 2); lay(A.im, ImageChops.offset(c.im, 0, -12 * K), "#4a5b6a", .9, 3)
    b = Pen().line([(250, 58), (232, 98), (248, 98), (222, 146)], 2.8); glow(A.im, 238, 100, 80, "#dfe9ff", .45); A.L(b, "#fff7c9", "#fff2a8")
    r = random.Random(9); p = Pen(); [p.line([(x, y), (x - 5, y + 17)], 1.1) for x, y in ((r.uniform(0, 480), (r.uniform(40, 270) + mv * 90) % 262) for _ in range(120))]; lay(A.im, p, "#d9eef9", .7)
def autumn(A, t, dk, mv):
    r = random.Random(4); x = -4
    while x < 470: w, h = r.uniform(16, 30), r.uniform(28, 84); tower(A, x, w, h, mix("#93adc9", "#17224a", dk), dk * .8, x, line="#30406c"); x += w + 1
    x = 236
    while x < 460: w, h = r.uniform(18, 30), r.uniform(56, 128); tower(A, x, w, h, mix(r.choice(("#47678f", "#3a5a85", "#54789f")), "#0c1430", dk), dk, x, r.choice((0, 0, 16)), "#6f8cc8"); x += w + 5
    p = Pen().line([(118, G), (134, 84)], 5).line([(150, G), (134, 84)], 5).line([(134, 88), (134, 60)], 3).line([(118, 214), (150, 214)], 4); A.L(p, mix("#f3efe6", "#c9d3f0", dk), "#e8d9a8", 1.2)
    c = Pen()
    for i in range(13): c.line([(134, 88 + i * 5), (134 - 12 - i * 10.5, 240)], .9).line([(134, 88 + i * 5), (134 + 12 + i * 8.4, 240)], .9)
    lay(A.im, c, "#ffffff", .75); A.lines.append((c.im, "#8a7f5c", 9)); A.L(Pen().box(-4, 238, 250, 243), mix("#e8e2d4", "#8794bd", dk), "#e8d9a8")
    if dk > .3: lights(A, [(x, 236) for x in range(8, 250, 16)], ["#ffcf6b"], 1.3, 7)
def christmas(A, t, dk, mv):
    A.L(ground(hillline(12, 226, 60)), "#5c7fb4", "#4d6fa6", 1.2); A.L(ground(hillline(15, 244, 46)), "#a9c4e6", "#7f9ecb", 1.2)
    A.L(ground([(0, 236), (110, 226), (240, 244), (350, 230), (466, 240)]), "#eef5ff", "#b9cdea", 1.3)
    p = Pen().box(212, 178, 268, 246).box(196, 146, 220, 246); A.L(p, "#8c4a3a", "#d08a6a"); A.L(Pen().poly([(206, 180), (240, 154), (276, 180)]).poly([(192, 148), (208, 98), (224, 148)]), "#f6faff", "#dfe9fb"); A.L(Pen().line([(208, 100), (208, 82)], 2.4).line([(202, 88), (214, 88)], 2.4), "#ffd96a", "#ffd96a")
    w = Pen(); [w.box(x, 198, x + 9, 220).dot(x + 4.5, 198, 4.5) for x in (228, 246)]; w.dot(208, 166, 5).box(202, 216, 214, 246).dot(208, 216, 6); A.L(w, "#ffd267", "#ffc24a", 1); [glow(A.im, x, 212, 24, "#ffbf4a", .4) for x in (232, 250, 208)]
    for x, c in ((286, "#b5533c"), (54, "#3f6f8f")):
        A.L(Pen().box(x, 214, x + 46, 246), c, "#d08a6a"); A.L(Pen().poly([(x - 7, 216), (x + 23, 192), (x + 53, 216)]), "#f6faff", "#dfe9fb"); A.L(Pen().box(x + 7, 222, x + 18, 234).box(x + 27, 222, x + 38, 234), "#ffd267", "#ffc24a", 1); glow(A.im, x + 23, 228, 34, "#ffbf4a", .45)
    pine(A, 24, 250, 74); pine(A, 440, 250, 80); pine(A, 160, 252, 62); pine(A, 370, 262, 132)
    pts = [(370 + s * (8 + j * 9.4) * (1 if (j + i) % 2 else .45), 160 + j * 19 + i * 5) for j in range(5) for i, s in enumerate((-1, 1))]; lights(A, pts, ["#ff4d4d", "#ffd84a", "#4fd8ff", "#7dff8a"], 2.3, 11); a.star(A.im, 370, 128, 12, "#ffe27a"); glow(A.im, 370, 128, 34, "#ffe27a", .7); A.lines.append((Pen().dot(370, 128, 6).im, "#ffe27a", 4))
    A.L(Pen().dot(112, 246, 13), "#ffffff", "#dfe9fb"); A.L(Pen().dot(112, 227, 9), "#ffffff", "#dfe9fb"); A.L(Pen().box(104, 208, 120, 220).box(100, 218, 124, 221), "#26304a", "#7f9ecb", 1); lay(A.im, Pen().dot(109, 226, 1.3).dot(115, 226, 1.3).dot(112, 241, 1.3).dot(112, 247, 1.3), "#26304a"); lay(A.im, Pen().poly([(112, 228), (121, 230), (112, 231)]), "#ff8a2a"); lay(A.im, Pen().line([(103, 235), (121, 235)], 4), "#e23b3b")
    sx, sy = 104 + mv * 30 % 300, 96                                        # Santa
    q = Pen()
    for i in range(3): x, y = sx + 52 + i * 26, sy - 6 - i * 7; q.line([(x - 8, y), (x + 7, y - 2)], 6).line([(x + 7, y - 2), (x + 12, y - 10)], 3).dot(x + 14, y - 11, 3).line([(x + 13, y - 13), (x + 10, y - 21), (x + 15, y - 19)], 1.3).line([(x - 7, y), (x - 13, y + 9)], 1.8).line([(x + 6, y), (x + 13, y + 7)], 1.8).line([(x - 4, y), (x - 6, y + 10)], 1.8)
    q.poly([(sx - 6, sy - 8), (sx + 28, sy - 4), (sx + 32, sy + 7), (sx, sy + 9)]).line([(sx - 6, sy + 13), (sx + 32, sy + 12), (sx + 38, sy + 6)], 2).dot(sx + 6, sy - 12, 8).dot(sx + 15, sy - 14, 6).dot(sx + 16, sy - 22, 4).line([(sx + 28, sy - 3), (sx + 104, sy - 21)], 1)
    A.L(q, "#d8303a", "#e0525a", 1.2); r = random.Random(3); p = Pen()
    for i in range(110): x, y, s = r.uniform(0, S), r.uniform(0, 270), r.choice((1, 1.4, 1.9, 2.8)); p.dot(x + 6 * N(mv * 2 + i), (y + mv * 30 * s) % 268, s)
    lay(A.im, p, "#ffffff", .9)
def newyear(A, t, dk, mv):
    for x, y, r, c in ((84, 126, 46, "#ffd24a"), (384, 116, 50, "#ff5dc8"), (150, 62, 38, "#5be6ff"), (318, 52, 42, "#a6ff6a"), (238, 108, 58, "#ff7a4a")):
        a.firework(A.im, x, y, r, c, 22); p = Pen(); [p.line([(x + r * .4 * C(R(i)), y + r * .4 * N(R(i))), (x + r * C(R(i)), y + r * N(R(i)))], 1.2) for i in range(0, 360, 30)]; A.lines.append((p.im, mix(c, "#000000", .2), 9))
    r = random.Random(12); x = -4
    while x < 470: w, h = r.uniform(16, 26), r.uniform(34, 70); tower(A, x, w, h, "#26346a", .7, x, line="#2c3c70"); x += w + 1
    for x, w, h, tp in ((14, 26, 74, 0), (52, 30, 100, 14), (92, 24, 80, 0), (330, 26, 92, 0), (366, 30, 116, 18), (406, 26, 84, 0), (440, 24, 66, 0)): tower(A, x, w, h, "#111b42", 1, x, tp, "#5c78c0")
    s = f"{t.year if t.month == 1 else t.year + 1}"; m = big(s, 233, 184, 62, RI); lay(A.im, m, "#ff4fb8", .9, 9); lay(A.im, m, "#fff3b0"); A.lines.append((m, "#ffd24a", 1.6))
    p = Pen(); [person(p, x, G + 4, 30 + 6 * (i % 3), ((-28 - 9 * (i % 4), 1.1), (30 + 7 * (i % 3), 1.1))) for i, x in enumerate(range(10, 470, 19))]; A.L(p, "#050816", "#46568c", 1)
def kite(A, x, y, s, c, e, th, to):
    P = lambda u, v: (x + s * (u * C(th) - v * N(th)), y + s * (u * N(th) + v * C(th)))
    lay(A.im, Pen().line([(x + (to[0] - x) * k + 14 * N(math.pi * k), y + (to[1] - y) * k) for k in np.linspace(0, 1, 14)], .9), "#ffffff", .8)
    A.L(Pen().poly([P(0, -1), P(.82, 0), P(0, 1), P(-.82, 0)]), c, c, 1.6); lay(A.im, Pen().poly([P(0, -1), P(.82, 0), P(0, 0)]).poly([P(0, 1), P(-.82, 0), P(0, 0)]), e); A.L(Pen().poly([P(-.3, 1.4), P(0, 1), P(.3, 1.4)]), e, e, 1); lay(A.im, Pen().dot(*P(0, -.05), s * .17), "#ffffff")
def sankranti(A, t, dk, mv):
    x = -6; r = random.Random(21); cols = ("#e79a5b", "#d9735a", "#f0c06a", "#8fb7a8", "#c9866f")
    while x < 470:
        w, h = r.uniform(42, 64), r.uniform(26, 58); c = mix(r.choice(cols), "#141a38", dk * .8); A.L(Pen().box(x, G - h, x + w, G + 6), c, "#b08050", 1.1); lay(A.im, Pen().box(x - 2, G - h - 4, x + w + 2, G - h + 1), mix(c, "#ffffff", .35)); p = Pen()
        for wx in np.arange(x + 8, x + w - 8, 15): p.box(wx, G - h + 12, wx + 7, G - h + 23)
        lay(A.im, p, mix("#5a3a3a", "#ffd267", dk)); x += w + 1
    A.L(Pen().box(196, 196, 240, 208).dot(218, 188, 14).box(200, 208, 204, 226).box(232, 208, 236, 226), mix("#f7e3c4", "#2a2f55", dk), "#b08050", 1.1)
    p = Pen(); h1 = person(p, 96, 216, 48, ((38, 1), (-60, .8))); h2 = person(p, 322, 214, 50, ((-34, 1), (62, .8))); h3 = person(p, 398, 222, 42, ((-20, 1), (40, .8)), skirt=True); A.L(p, "#2a1830", "#d0a06a", 1.1)
    for k in ((150, 74, 34, "#ff2f57", "#ffd23f", .3, h1), (258, 98, 25, "#ffd23f", "#e8368f", -.25, h2), (342, 60, 36, "#12b886", "#fff3c4", .2, h2), (410, 132, 23, "#7a4bff", "#ffb703", -.3, h3), (70, 134, 20, "#ff8c1a", "#ffffff", .15, h1)): kite(A, *k)
def tricolour(A, t, dk, mv):
    for i, c in enumerate(("#ff9933", "#ffffff", "#19a03a")):                   # three jets
        q = [(x, 172 - .43 * x + .00025 * x * x + i * 17) for x in range(-5, 300 - i * 14, 6)]; lay(A.im, Pen().line(q, 11), c, .9, 1.6); x, y = q[-1]; A.L(Pen().poly([(x + 16, y - 7), (x - 5, y + 7), (x - 1, y), (x - 9, y - 5)]), "#28324a", c, 1.2); A.lines.append((Pen().line(q, 3).im, c, 9))
    f = mix("#b8452f", "#3a1626", dk * .7); w = Pen().box(0, 204, 466, 266)
    for x in range(0, 466, 12): w.box(x, 197, x + 7, 205)
    A.L(w, f, "#c9583e"); p = Pen(); [p.box(x, 226, x + 11, 262).dot(x + 5.5, 226, 5.5) for x in list(range(16, 150, 24)) + list(range(318, 452, 24))]; lay(A.im, p, mix(f, "#000000", .4))
    for x in (166, 300): A.L(Pen().poly([(x - 20, 266), (x - 17, 154), (x + 17, 154), (x + 20, 266)]), mix(f, "#ffffff", .08), "#e07a58"); A.L(Pen().box(x - 21, 148, x + 21, 156).box(x - 11, 132, x + 11, 148).dot(x, 130, 11), mix("#f4e3cf", "#6a5a78", dk * .6), "#f0d9b8")
    A.L(Pen().box(186, 176, 280, 266), mix(f, "#ffffff", .05), "#e07a58"); g = Pen().box(212, 214, 254, 266).dot(233, 214, 21); A.L(g, mix(f, "#000000", .55), "#e07a58"); d = Pen(); [d.box(x - 5, 168, x + 5, 176).dot(x, 167, 6) for x in range(194, 276, 13)]; A.L(d, "#f4e3cf", "#f0d9b8", 1)
    lay(A.im, Pen().line([(233, 166), (233, 56)], 2.6), "#f3f3f3")
    for i, c in enumerate(("#ff9933", "#ffffff", "#138808")):
        up = [(233 + x, 58 + i * 17 + 5 * N(x / 15 + mv * 5) * x / 90) for x in range(0, 94, 4)]; A.L(Pen().poly(up + [(x, y + 17) for x, y in up[::-1]]), c, c, 1.3)
    cx, cy = 280, 58 + 25.5 + 5 * N(47 / 15 + mv * 5) * .5; p = Pen().ring(cx, cy, 7.4, 1.3); [p.line([(cx, cy), (cx + 7 * C(R(i)), cy + 7 * N(R(i)))], .6) for i in range(0, 360, 15)]; A.L(p, "#1a2f9c", "#5a70e0", 9)
def holi(A, t, dk, mv):
    for i, (x, y, r, c) in enumerate(((66, 176, 92, "#ff1f8a"), (160, 92, 88, "#ffd400"), (262, 150, 96, "#00c9a7"), (356, 84, 90, "#8a3ffc"), (412, 188, 88, "#ff6a00"), (262, 38, 66, "#ff1f8a"), (78, 62, 62, "#2f9bff"), (330, 200, 60, "#ffd400"))): splash(A.im, x, y, r, c, i)
    for x, y, r, c in ((66, 150, 26, "#ff1f8a"), (160, 92, 30, "#ffd400"), (262, 120, 26, "#00c9a7"), (356, 84, 30, "#8a3ffc"), (412, 150, 24, "#ff6a00")):
        rr = random.Random(int(x)); p = Pen(); [p.dot(x + rr.gauss(0, r * .6), y + rr.gauss(0, r * .5), rr.choice((1, 1.6, 2.6))) for _ in range(34)]; A.lines.append((p.im, c, 9))
    A.L(ground([(0, 250), (233, 242), (466, 250)]), "#5a2a86"); cols = ("#ff2f92", "#ffb703", "#00b894", "#3f7bff", "#ff6a00", "#c04bff")
    for i, (x, h, ar, sk) in enumerate(((56, 74, ((-20, 1.1), (48, 1.1)), 0), (112, 82, ((30, 1.15), (-52, 1)), 1), (176, 78, ((-38, 1.1), (24, 1.2)), 0), (296, 82, ((-26, 1.15), (56, 1)), 1), (352, 76, ((16, 1.15), (-58, 1)), 0), (410, 72, ((-30, 1.1), (40, 1.1)), 1))):
        p = Pen(); hx, hy = person(p, x, 262, h, ar, skirt=sk); A.L(p, mix("#2a0f3a", cols[i], .28), cols[i], 1.3); splash(A.im, hx, hy - 8, 20, cols[(i + 2) % 6], i + 40)
    A.L(Pen().poly([(214, 226), (254, 226), (248, 262), (220, 262)]), "#c97b2d", "#ffb703"); lay(A.im, Pen().poly([(212, 226), (222, 214), (234, 208), (247, 214), (256, 226)]), "#ff1f8a")
def gudi(A, t, dk, mv):
    A.L(ground(hillline(7, 236, 52)), "#e79a62", "#a86a3a", 1); A.L(Pen().box(0, 150, 150, 270), "#f2c078", "#c98d4a"); A.L(Pen().poly([(0, 154), (0, 116), (126, 116), (172, 154)]), "#b5482f", "#d0603f"); p = Pen(); [p.line([(x, 118), (x * 1.32, 152)], 1.2) for x in range(6, 128, 12)]; lay(A.im, p, "#8a3220")
    A.L(Pen().box(36, 176, 92, 232), "#5a2f22", "#c98d4a"); lay(A.im, Pen().box(40, 180, 62, 228).box(66, 180, 88, 228), "#ffdf9a"); A.L(Pen().box(28, 232, 100, 238), "#8a3220", "#c98d4a")
    A.L(Pen().line([(128, 262), (246, 62)], 5), "#c9a050", "#c9a050"); cl = Pen().poly([(236, 80), (258, 82), (276, 130), (270, 168), (284, 206), (262, 198), (250, 212), (236, 196), (220, 204), (226, 160), (222, 122)]); A.L(cl, "#e8246c", "#ff5a92"); lay(A.im, Pen().poly([(262, 198), (284, 206), (277, 188), (266, 184)]).poly([(250, 212), (262, 198), (258, 186), (246, 196)]).poly([(236, 196), (220, 204), (222, 186), (238, 182)]), "#ffc62e"); lay(A.im, Pen().line([(244, 88), (242, 194)], 2).line([(256, 92), (260, 184)], 2), "#ffc62e")
    A.L(Pen().poly([(230, 74), (266, 74), (270, 56), (260, 44), (236, 44), (226, 56)]).box(236, 38, 260, 45), "#e8a52e", "#ffc24a"); g = Pen(); [g.dot(248 + 27 * C(R(i)) * .8, 84 + 26 * N(R(i)), 4.4) for i in range(0, 181, 18)]; A.L(g, "#ff8a00", "#ff8a00", 1.2); l = Pen(); [l.poly([(230 + 36 * u, 78), (230 + 36 * u + s * 9, 92), (230 + 36 * u + s * 3, 106)]) for u, s in ((0, -1), (0, 1), (1, 1), (1, -1))]; A.L(l, "#2f9e44", "#3fae54", 1)
    rangoli(A, 372, 244, 62)
def rangoli(A, x, y, r):
    for q, c, n in ((1, "#e8246c", 16), (.76, "#ffc62e", 12), (.52, "#12b886", 10), (.28, "#ffffff", 8)):
        p = Pen(); [p.d.ellipse([(x + r * q * C(R(360 * i / n)) - r * .15) * K, (y + r * q * .3 * N(R(360 * i / n)) - r * .06) * K, (x + r * q * C(R(360 * i / n)) + r * .15) * K, (y + r * q * .3 * N(R(360 * i / n)) + r * .06) * K], fill=255) for i in range(n)]; A.L(p, c, c, 1)
def rakhi(A, t, dk, mv):
    mandala(A.im, 233, 134, 190, "#ffffff", .22); x, y = 233, 134
    for w, c in ((9, "#a3123f"), (4, "#ffd24a")): A.L(Pen().line([(x + 236 * i / 20, y + 16 * N(i / 20 * 2.6)) for i in range(-20, 21)], w), c, c, 1.2)
    for i in (-1, 1):
        for k in range(3): A.L(Pen().dot(x + i * (114 + k * 22), y + i * 16 * N((114 + k * 22) / 236 * 2.6), 7), ("#12b886", "#ffffff", "#7a4bff")[k], "#ffd24a", 1)
    for n, r1, r2, c in ((18, 88, 14, "#ff2f7a"), (18, 72, 11, "#ffc53d"), (16, 56, 10, "#12b886"), (12, 41, 9, "#7a4bff")): p = Pen(); [p.dot(x + r1 * C(2 * math.pi * i / n), y + r1 * N(2 * math.pi * i / n), r2) for i in range(n)]; A.L(p, c, c, 1.3)
    A.L(Pen().dot(x, y, 36), "#8c1c4a", "#ff7aa8"); A.L(Pen().dot(x, y, 29), "#ffe08a", "#ffe08a"); p = Pen(); [p.dot(x + 21 * C(R(30 * i)), y + 21 * N(R(30 * i)), 2.9) for i in range(12)]; lay(A.im, p, "#ffffff"); A.L(Pen().dot(x, y, 13), "#e0245e", "#ff5a92"); lay(A.im, Pen().dot(x - 4, y - 4, 3.6), "#ffd0e0")
def ganesh(A, t, dk, mv):
    x, y = 233, 146; p = Pen()
    for i in range(24): p.poly([(x, y), (x + 260 * C(R(15 * i - 3.4)), y + 260 * N(R(15 * i - 3.4))), (x + 260 * C(R(15 * i + 3.4)), y + 260 * N(R(15 * i + 3.4)))])
    lay(A.im, p, "#ffd36b", .22); glow(A.im, x, y, 170, "#ffd36b", .6)
    for s in (-1, 1): cu = Pen().poly([(x + s * 236, 0), (x + s * 118, 0), (x + s * 128, 60), (x + s * 160, 120), (x + s * 172, 180), (x + s * 166, 270), (x + s * 236, 270)]); A.L(cu, "#a3123f", "#c93a62"); f = Pen(); [f.line([(x + s * (128 + i * 18), 0), (x + s * (150 + i * 14), 110), (x + s * (176 + i * 12), 270)], 2) for i in range(1, 6)]; lay(A.im, f, "#6e0a2a")
    A.L(Pen().ring(x, 112, 62, 5), "#ffc62e", "#ffc62e"); sk, ln = "#f29a5c", "#ffb27a"; e = lambda q, cx, cy, rx, ry: q.d.ellipse([(cx - rx) * K, (cy - ry) * K, (cx + rx) * K, (cy + ry) * K], fill=255)
    A.L(Pen().poly([(x - 74, 266), (x - 66, 240), (x + 66, 240), (x + 74, 266)]), "#c8881e", "#ffc62e")
    q = Pen(); e(q, x - 34, 232, 40, 17); e(q, x + 34, 232, 40, 17); A.L(q, "#e8246c", "#ff5a92"); q = Pen(); e(q, x, 200, 41, 42); A.L(q, sk, ln)
    for s in (-1, 1): A.L(Pen().line([(x + s * 34, 172), (x + s * 66, 160), (x + s * 68, 134)], 13), sk, ln); A.L(Pen().line([(x + s * 32, 186), (x + s * 56, 204), (x + s * 40, 218)], 14), sk, ln)
    A.L(Pen().line([(x - 68, 132), (x - 68, 108)], 3).poly([(x - 80, 116), (x - 56, 116), (x - 60, 104), (x - 76, 104)]), "#ffd24a", "#ffd24a"); lo = Pen(); [lo.poly([(x + 68, 130), (x + 68 + 15 * N(R(i - 16)), 130 - 26 * C(R(i - 16))), (x + 68 + 18 * N(R(i)), 130 - 32 * C(R(i))), (x + 68 + 15 * N(R(i + 16)), 130 - 26 * C(R(i + 16)))]) for i in (-50, -25, 0, 25, 50)]; A.L(lo, "#ff5a92", "#ff5a92", 1)
    for s in (-1, 1): q = Pen(); e(q, x + s * 42, 124, 25, 31); A.L(q, sk, ln); q = Pen(); e(q, x + s * 43, 125, 16, 22); lay(A.im, q, "#f7b98c")
    q = Pen(); e(q, x, 122, 33, 34); A.L(q, sk, ln)
    A.L(Pen().poly([(x - 34, 104), (x - 27, 78), (x - 15, 84), (x, 50), (x + 15, 84), (x + 27, 78), (x + 34, 104)]).dot(x, 48, 5), "#ffc62e", "#ffc62e"); lay(A.im, Pen().dot(x, 90, 5).dot(x - 17, 95, 3).dot(x + 17, 95, 3), "#e0245e"); lay(A.im, Pen().box(x - 33, 100, x + 33, 104), "#c8881e")
    tr = [(x, 126), (x + 1, 144), (x + 3, 162), (x, 180), (x - 12, 192), (x - 27, 191), (x - 32, 180), (x - 25, 172)]; t2 = Pen(); n = len(tr)
    sm = [(np.interp(u, range(n), [v[0] for v in tr]), np.interp(u, range(n), [v[1] for v in tr])) for u in np.linspace(0, n - 1, 60)]
    [t2.dot(px, py, 12.5 - 7.5 * i / 59) for i, (px, py) in enumerate(sm)]; lay(A.im, Pen().dot(x, 190, 1), sk); lay(A.im, t2, "#c46a34", .8, 1.6); A.L(t2, "#f6a66b", ln); r2 = Pen(); [r2.arc(px, py - 4, 10 - i * .09, 25, 155, 1) for i, (px, py) in list(enumerate(sm))[14:36:5]]; lay(A.im, r2, "#c46a34")
    ey = Pen(); [e(ey, x + s * 15, 122, 6, 3.8) for s in (-1, 1)]; lay(A.im, ey, "#ffffff"); lay(A.im, Pen().dot(x - 15, 122, 2.7).dot(x + 15, 122, 2.7), "#2a1010"); lay(A.im, Pen().line([(x - 23, 114), (x - 9, 115)], 1.8).line([(x + 9, 115), (x + 23, 114)], 1.8), "#7a3414"); lay(A.im, Pen().poly([(x + 14, 143), (x + 27, 150), (x + 15, 151)]).poly([(x - 14, 143), (x - 23, 149), (x - 15, 151)]), "#fffbe8"); lay(A.im, Pen().line([(x - 6, 106), (x - 5, 114), (x + 5, 114), (x + 6, 106)], 2), "#fff3c4"); lay(A.im, Pen().line([(x, 105), (x, 115)], 2.4), "#e0245e")
    g = Pen(); [g.dot(x + 38 * C(R(i)), 160 + 52 * N(R(i)), 4) for i in range(18, 163, 9)]; lay(A.im, g, "#ffc400"); [mk(A, x + dx, 252, .8) for dx in (-104, 104)]; a.diya(A.im, x - 136, 258, .9); a.diya(A.im, x + 136, 258, .9); toran(A)
def mk(A, x, y, s): A.L(Pen().poly([(x, y - 16 * s), (x + 6 * s, y - 3), (x + 12 * s, y + 7 * s), (x + 8 * s, y + 12 * s), (x - 8 * s, y + 12 * s), (x - 12 * s, y + 7 * s), (x - 6 * s, y - 3)]), "#fff3d6", "#e8d2a0", 1); lay(A.im, Pen().line([(x, y - 13 * s), (x, y + 11 * s)], 1).line([(x, y - 12 * s), (x + 6 * s, y + 10 * s)], 1).line([(x, y - 12 * s), (x - 6 * s, y + 10 * s)], 1), "#d9b98a")
def navratri(A, t, dk, mv):
    mandala(A.im, 233, 250, 210, "#ffd36b", .25); pts = []
    for y0, sag, x0, x1 in ((70, 40, 20, 233), (70, 40, 233, 446), (30, 34, 90, 376)): pts += [(x0 + (x1 - x0) * k, y0 + sag * N(math.pi * k)) for k in np.linspace(0, 1, 13)]
    lights(A, pts, ["#ff4fb8", "#ffd84a", "#4fe0ff", "#8dff7a"], 2.4, 12); p = Pen(); [p.dot(x, y, 2) for x, y in pts]; A.lines.append((p.im, "#d8a83a", 9))
    A.L(ground([(0, 252), (233, 246), (466, 252)]), "#4a1050"); A.L(Pen().dot(233, 214, 30).box(217, 180, 249, 192).poly([(212, 184), (254, 184), (258, 176), (208, 176)]), "#c95a2a", "#ff9a4a"); h = Pen(); [h.dot(233 + 19 * C(R(i)), 214 + 17 * N(R(i)), 2.8) for i in range(0, 360, 30)]; h.dot(233, 214, 5); lay(A.im, h, "#ffe27a"); glow(A.im, 233, 214, 60, "#ffb52e", .5); glow(A.im, 233, 166, 34, "#ffb52e", .8); A.L(Pen().poly([(233, 150), (240, 166), (233, 176), (226, 166)]), "#ffd24a", "#ffd24a")
    cols = ("#ff2f92", "#ffb703", "#12c99b", "#6f8bff", "#ff6a3a", "#c86bff")
    for i, (x, hh) in enumerate(((52, 92), (104, 84), (156, 90), (310, 90), (362, 84), (414, 92))):
        s = 1 if i % 2 else -1; p = Pen(); q = Pen(); person(p, x, 264, hh, ((s * 34, 1.1), (-s * 64, 1.05)), skirt=i % 2 == 0)
        for an, l in ((s * 34, 1.1), (-s * 64, 1.05)): hx, hy = x + hh * .4 * N(R(an)) * l, 264 - hh * .74 - hh * .4 * C(R(an)) * l; q.line([(hx - 5 * s, hy + 6), (hx + 10 * s, hy - 17)], 2.6)
        A.L(p, mix(cols[i], "#2a0830", .25), cols[i], 1.3); A.L(q, "#ffe27a", "#ffe27a", 1.2)
        if i % 2 == 0: b = Pen().line([(x - hh * .25, 260), (x + hh * .25, 260)], 3).line([(x - hh * .18, 248), (x + hh * .18, 248)], 1.6); lay(A.im, b, "#ffe27a")
def dussehra(A, t, dk, mv):
    x, y, b = 274, 124, G; glow(A.im, x, 170, 170, "#ff5a00", .7); r = random.Random(2 + int(mv * 9)); fl = Pen()
    for i in range(21): f = x - 78 + i * 7.8; h = 24 + 64 * N(math.pi * i / 20) + r.uniform(-14, 20); fl.poly([(f - 11, b), (f - 6, b - h * .55), (f + r.uniform(-7, 7), b - h), (f + 8, b - h * .5), (f + 11, b)])
    A.L(fl, "#ff6a00", "#ff7a1a"); B = Pen().poly([(x - 28, b), (x - 38, y + 32), (x + 38, y + 32), (x + 28, b)]).poly([(x - 38, y + 34), (x - 74, y + 66), (x - 64, y + 76), (x - 30, y + 54)]).poly([(x + 38, y + 34), (x + 78, y + 56), (x + 72, y + 68), (x + 30, y + 54)]).line([(x + 76, y + 92), (x + 76, y - 26)], 4.5)
    A.L(B, "#6b1420", "#d8543a"); lay(A.im, Pen().poly([(x - 38, y + 32), (x + 38, y + 32), (x + 36, y + 42), (x - 36, y + 42)]).line([(x - 28, y + 40), (x + 22, y + 100)], 3).line([(x + 28, y + 40), (x - 22, y + 100)], 3), "#ffc62e")
    for i in (-4, 4, -3, 3, -2, 2, -1, 1, 0):
        hx, q = x + i * 20.5, 13 if i else 22; A.L(Pen().dot(hx, y + (0 if i else 2), q), "#d98a4a" if i % 2 else "#c9763a", "#e8a05a", 1.2); A.L(Pen().poly([(hx - q, y - q * .3), (hx - q * .8, y - q * 1.5), (hx - q * .35, y - q), (hx, y - q * 2), (hx + q * .35, y - q), (hx + q * .8, y - q * 1.5), (hx + q, y - q * .3)]), "#ffc62e", "#ffc62e", 1.2)
        k = q / 13; lay(A.im, Pen().dot(hx - 4.6 * k, y + 1, 2.5 * k).dot(hx + 4.6 * k, y + 1, 2.5 * k), "#ffffff"); lay(A.im, Pen().dot(hx - 4.6 * k, y + 1, 1.2 * k).dot(hx + 4.6 * k, y + 1, 1.2 * k), "#220000"); lay(A.im, Pen().line([(hx - 8 * k, y + 6 * k), (hx - 4 * k, y + 8 * k), (hx, y + 6 * k), (hx + 4 * k, y + 8 * k), (hx + 8 * k, y + 6 * k)], 2 * k), "#1c0806")
    f2 = Pen(); [f2.poly([(f - 9, b), (f + r.uniform(-4, 4), b - 18 - r.uniform(0, 34)), (f + 9, b)]) for f in np.arange(x - 62, x + 66, 10)]; lay(A.im, f2, "#ffc21a"); em = Pen(); [em.dot(x + r.uniform(-150, 130), r.uniform(30, 230), r.choice((.9, 1.4, 2))) for _ in range(70)]; lay(A.im, em, "#ffb13d")
    p = Pen(); px, py = 74, 262; person(p, px, py, 96, ((78, 1.25), (-70, .7)), step=.22); p.poly([(px - 9, py - 95), (px, py - 112), (px + 9, py - 95)]).poly([(px - 14, py - 48), (px + 14, py - 48), (px + 20, py - 22), (px - 20, py - 22)]); A.L(p, "#1c2f6e", "#6f9bff"); hx, hy = px + 47, py - 81
    A.L(Pen().arc(hx - 20, hy, 34, -62, 62, 3.6), "#ffd24a", "#ffd24a", 9); lay(A.im, Pen().line([(hx - 20 + 34 * C(R(62)), hy - 34 * N(R(62))), (px - 18, hy + 2), (hx - 20 + 34 * C(R(62)), hy + 34 * N(R(62)))], 1), "#ffffff"); A.L(Pen().line([(px - 18, hy + 2), (166, hy - 14)], 2.4).poly([(180, hy - 17), (163, hy - 21), (166, hy - 7)]), "#fff3c4", "#fff3c4", 9); glow(A.im, 178, hy - 16, 26, "#fff3c4", .8)
def diwali(A, t, dk, mv):
    for x, y, r, c in ((84, 86, 44, "#ff5d8f"), (384, 84, 46, "#5be0ff"), (234, 44, 40, "#ffcf3f")): a.firework(A.im, x, y, r, c, 20)
    w = Pen().box(66, 176, 400, 266).box(150, 142, 316, 180); A.L(w, "#5a2350", "#7a4a2a")
    for x, y, r in ((233, 142, 34), (96, 176, 22), (370, 176, 22), (166, 142, 15), (300, 142, 15)): A.L(Pen().dot(x, y, r).poly([(x - r * .5, y - r * .8), (x, y - r * 1.6), (x + r * .5, y - r * .8)]), "#8a3a5c", "#c98a3a"); lay(A.im, Pen().line([(x, y - r * 1.5), (x, y - r * 1.95)], 2), "#ffd24a")
    ar = [(x, 266, 11, 58) for x in (88, 122, 156, 310, 344, 378)] + [(233, 266, 24, 78)] + [(x, 180, 7, 27) for x in (178, 206, 260, 288)]
    for x, y, q, h in ar: m = Pen().box(x - q, y - h + q, x + q, y).poly([(x - q, y - h + q), (x - q * .8, y - h + q * .3), (x, y - h - q * .4), (x + q * .8, y - h + q * .3), (x + q, y - h + q)]); A.L(m, "#ffb43a", "#e09a30", 1.2); glow(A.im, x, y - h / 2, h * .6, "#ffcf6b", .4)
    lights(A, [(x, 175) for x in range(68, 402, 11)] + [(x, 141) for x in range(152, 318, 11)] + [(233 + 35 * C(R(i)), 142 - 35 * N(R(i))) for i in range(15, 170, 15)], ["#ffd96a"], 1.6, 6)
    for x, l, c in ((44, 126, "#ff5a36"), (422, 126, "#e8368f"), (150, 70, "#ffb703"), (316, 70, "#12b886")):     # akash kandil
        lay(A.im, Pen().line([(x, 0), (x, l)], 1), "#ffe9b8"); glow(A.im, x, l + 14, 42, c, .8); st = Pen().poly([(x + (18 if i % 2 == 0 else 9) * N(math.pi * i / 6), l + 15 - (18 if i % 2 == 0 else 9) * C(math.pi * i / 6)) for i in range(12)]); A.L(st, c, c, 1.6); lay(A.im, Pen().dot(x, l + 15, 6), "#fff3c4"); q = Pen(); [q.line([(x + d, l + 30), (x + d * 1.5, l + 48)], 1.6) for d in (-5, 0, 5)]; A.L(q, c, c, 9)
    A.L(ground([(0, 258), (466, 258)]), "#2a0f35")
    for x in range(36, 440, 44): a.diya(A.im, x, 268, .82); A.lines.append((Pen().poly([(x - 9, 266)] + [(x - 9 * C(R(i)), 266 + 7 * N(R(i))) for i in range(0, 181, 20)]).im, "#c2602c", 1.2)); A.lines.append((Pen().poly([(x, 253), (x + 4, 261), (x, 265), (x - 4, 261)]).im, "#ffb52e", 9))

# name: place, lettering, colours of the digits (top to bottom, or one per digit), accent, ground, sky at night-time festivals, extra
T = {
 "winter": (winter, Y1, ("#ffffff", "#bcd4ff", "#7fa6ee"), "#ffc27a", "#1a2744"), "summer": (summer, RI, ("#fff6c9", "#ffd23f", "#ff8a1f"), "#7fe9ff", "#4a2f1c"),
 "monsoon": (monsoon, B2, ("#f2fff8", "#8fe8c6", "#2fb3a0"), "#a8f0c8", "#0c2a24"), "autumn": (autumn, RI, ("#ffffff", "#ffe3b0", "#ffb35c"), "#8fd0ff", "#122346"),
 "christmas": (christmas, B2, ("#ff8a7a", "#f23a45", "#c9152c"), "#7dffa0", "#22406e"), "newyear": (newyear, RI, ("#fff7c4", "#ffd24a", "#ff5dc8"), "#5be6ff", "#0c1030"),
 "sankranti": (sankranti, Y1, ["#ffd23f", "#ff5a7a", "#4fe0b0", "#ffa03a"], "#ffd23f", "#3a2030"), "tricolour": (tricolour, RZ, ("#ff9933", "#ffffff", "#2fc05a"), "#ffb45c", "#1c2440"),
 "holi": (holi, MD, ["#ff3f9a", "#ffd400", "#1fe0bd", "#b07aff"], "#ffd400", "#34104c"), "gudi": (gudi, Y1, ("#fff3c4", "#ffc62e", "#ff7a2a"), "#8dffa0", "#4a1a2c"),
 "rakhi": (rakhi, Y1, ("#ffffff", "#ffc9dc", "#ff5a92"), "#ffd24a", "#4a0c2c"), "ganesh": (ganesh, MD, ("#fff3c4", "#ffc62e", "#ff7a00"), "#ff9ac0", "#4a0a22"),
 "navratri": (navratri, Y1, ["#ff5aa8", "#ffd23f", "#4fe8c0", "#8fa6ff"], "#ffd23f", "#2c0838"), "dussehra": (dussehra, RZ, ("#fff3b0", "#ffb52e", "#ff4a1a"), "#ffd24a", "#2c0a10"),
 "diwali": (diwali, Y1, ("#fffbe0", "#ffd24a", "#f08a1a"), "#ff9ac0", "#2a0a34")}
SKY = {"rakhi": ("#c2255c", "#e8590c", "#ffc078"), "ganesh": ("#7a0f3a", "#c2410c", "#ffb347"), "navratri": ("#1c0636", "#5a1470", "#c22a7a"), "monsoon": a.KEYS["rain"], "holi": ("#7fd0ff", "#ffd6ec", "#fff0b8")}

def big(s, x, y, h, fnt, w=None):
    """Mask of a word centred on x."""
    m = mf.glyph(fnt, s, h, tail=.3 if "J" in s else 0); m = m.resize((round(m.width / mf.Q * K), round(m.height / mf.Q * K)), Image.LANCZOS)
    if w and m.width > w * K: m = m.resize((round(w * K), m.height), Image.LANCZOS)
    out = Image.new("L", (S * K, S * K), 0); out.paste(m, (round(x * K - m.width / 2), round(y * K))); return out
def clock(im, s, y, h, fnt, cols, dim, theme):
    ms = [big(c, 0, y, h, fnt) for c in "0123456789"]; cw = 61; xs = [233 - 13 - cw * 1.5, 233 - 13 - cw * .5, 233 + 13 + cw * .5, 233 + 13 + cw * 1.5]
    for i, (x, c) in enumerate(zip([*xs[:2], 233, *xs[2:]], s)):
        if c == ":":
            m = Pen().dot(233, y + h * .3, 5.6).dot(233, y + h * .74, 5.6).im
        else: m = big(c, x, y, h, fnt, cw - 1)
        k = i - (i > 2); col = cols[k % 4] if isinstance(cols, list) else cols
        if c == ":" and isinstance(cols, list): col = "#ffffff"
        if dim: lay(im, outline(m, 2.2), mix(col if isinstance(col, str) else col[1], "#000000", .12)); continue
        fat = m.filter(ImageFilter.MaxFilter(5)); lay(im, fat, "#000000", .75, 3.4); lay(im, fat, "#12060e", .85)
        if isinstance(col, str): col = (mix(col, "#ffffff", .55), col, mix(col, "#000000", .18))
        yy = np.arange(S * K) / K; f = np.interp(yy, [y, y + h * .5, y + h], [0, 1, 2]); q = np.array([rgb(v) for v in col], float); lo = np.clip(f.astype(int), 0, 1); row = q[lo] * (1 - (f - lo)[:, None]) + q[lo + 1] * (f - lo)[:, None]
        im.paste(Image.fromarray(np.repeat(row[:, None], S * K, 1).astype("uint8")), (0, 0), m)
        hi = ImageChops.subtract(m, ImageChops.offset(m, 1, 3)); lay(im, hi, "#ffffff", .65)                      # light on the top edge
        if theme == "christmas" and c != ":": cap = ImageChops.subtract(m, ImageChops.offset(m, 0, 5 * K)).filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 90 else 0); lay(im, cap, "#ffffff")
def icons(kind, s):
    if kind in ("uv", "spo2"):
        p = Image.new("L", (48 * 4, 48 * 4), 0); d = ImageDraw.Draw(p); q = lambda v: [(x * 4, y * 4) for x, y in v]
        if kind == "uv":
            d.pieslice([12, 16, 180, 184], 180, 360, fill=255); [d.ellipse([x * 4 - 28, 22 * 4, x * 4 + 28, 28 * 4], fill=0) for x in (10, 24, 38)]; d.line(q([(24, 22), (24, 40), (28, 44), (33, 41)]), fill=255, width=14, joint="curve")
        else: d.polygon(q([(22, 2), (36, 22), (8, 22)]), fill=255); d.ellipse([5 * 4, 14 * 4, 39 * 4, 46 * 4], fill=255); d.ellipse([15 * 4, 24 * 4, 27 * 4, 38 * 4], fill=0); d.ellipse([18 * 4, 27 * 4, 24 * 4, 35 * 4], fill=255)
        return p.resize((s * K, s * K), Image.LANCZOS)
    return mf.icon(kind, s).resize((s * K, s * K), Image.LANCZOS)
def word(im, s, x, y, h, c, fnt=J5, align="l"):
    m = mf.glyph(fnt, s, h, tail=.3 if "J" in s else 0); m = m.resize((round(m.width / mf.Q * K), round(m.height / mf.Q * K)), Image.LANCZOS); x0 = x * K - (m.width // 2 if align == "c" else 0); im.paste(rgb(c), (round(x0), round(y * K)), m); return m.width / K
def panel(im, t, theme, dim, wx, temp, hi, lo, note):
    _, fnt, cols, acc, gr = T[theme]; W, Q = ("#ffffff", "#c9cede") if not dim else ("#cfcfcf", "#808080"); ac = acc if not dim else mix(acc, "#000000", .35)
    clock(im, f"{t:%H:%M}", 271, 72, fnt, cols, dim, theme); y = 351
    word(im, f"{t:%a}".upper(), 58, y + 1, 15, W, J7); x = 58 + 60; x += word(im, f"{t:%d %b}".upper(), x, y, 17, ac, J7) + 14
    w = mf.weather(wx, 28, "#e6e9f2" if not dim else W, "#ffc53d" if not dim else W, "#6fc3ff" if not dim else W, 1.6 if dim else 0).resize((28 * K, 28 * K), Image.LANCZOS); im.paste(w, (222 * K, (y - 6) * K), w)
    word(im, f"{temp}°", 256, y, 17, W, J7); lay(im, Pen().poly([(312, y + 13), (317, y + 4), (322, y + 13)]), "#ff8a5c" if not dim else Q); word(im, f"{hi}", 326, y + 1, 15, W); lay(im, Pen().poly([(357, y + 4), (367, y + 4), (362, y + 13)]), "#6fc3ff" if not dim else Q); word(im, f"{lo}", 371, y + 1, 15, W)
    for i, (k, v, c) in enumerate((("shoe", "8034", "#8dff9a"), ("heart", "72", "#ff5c6c"), ("spo2", "98%", "#5cc8ff"), ("flame", "650", "#ff9a3a"), ("uv", "3", "#ffd84a"), ("bolt", "67%", "#8dff9a"))):
        x, yy = ((106, 208, 300), (118, 210, 280))[i // 3][i % 3], (380, 406)[i // 3]; im.paste(rgb(c if not dim else Q), (x * K, (yy - 2) * K), icons(k, 20)); word(im, v, x + 25, yy, 15, W)
    if note: word(im, note, 233, 432, 11, ac, J7, "c")
def finish(A, t, theme, dim, **k):
    im = A.im; a.rim(im, t, dim); panel(im, t, theme, dim, **k); return a.round_off(im)
def scene(theme, t, mv=0, wx=3, temp=26, hi=31, lo=18, note="", dim=False):
    A = Art(); c, dk = sky_colors(t); fn, _, _, _, gr = T[theme]
    if theme in SKY: c = SKY[theme]; dk = dk if theme == "monsoon" else 0
    if theme == "monsoon": c = tuple(mix(p, q, dk) for p, q in zip(a.KEYS["rain"], a.KEYS["rainnight"]))
    A.im = im = a.gradient(c); idle = theme in ("rakhi", "ganesh", "navratri")
    if dk > .3 and theme != "monsoon":
        p = Pen(); [p.dot(x, y, r) for x, y, r, _ in a.stars()]; lay(im, p, "#ffffff", min(1, dk) * .9)
    mk_, sk = span(moon_alt, t), span(sun_alt, t); age = moon_age(t); disc = []
    if not idle and theme != "monsoon":
        if mk_ is not None:
            x, y = a.path(mk_); y -= 6; lit = (1 - C(2 * math.pi * age)) / 2
            if dk > .4: glow(im, x, y, 90, "#cfd9ff", .45 * lit); lay(im, Pen().dot(x, y, 25), mix(c[1], "#5b6a9c", .3)) if dk > .5 else 0
            m = moon_mask(x, y, 25, age); lay(im, m, "#f6f1dc", .35 + .65 * min(1, dk * 1.4)); cr = Pen(); [cr.dot(x + u, y + v, r) for u, v, r in ((-8, -7, 5), (7, 2, 6.5), (-4, 10, 4), (10, -11, 3))]; cr = ImageChops.multiply(cr.im, m.im); lay(im, cr, "#d5ccab", .7 * min(1, dk + .3))
            if sk is None: disc = [(m.im, "#8f8b7c"), (cr, "#5f5c50"), (Pen().ring(x, y, 25, 1).im, "#77756a")]
        if sk is not None:
            x, y = a.path(sk); y -= 6; low = 1 - N(math.pi * sk); col = mix("#fff6cf", "#ff8a3c", low ** 2); [lay(im, Pen().dot(x, y, r), mix("#fff1b0", "#ffb06a", low), al) for r, al in ((120, .12), (84, .16), (56, .25))]; lay(im, Pen().dot(x, y, 30), col)
            p = Pen().ring(x, y, 17, 2); [p.line([(x + 23 * C(R(q)), y + 23 * N(R(q))), (x + 29 * C(R(q)), y + 29 * N(R(q)))], 1.8) for q in range(0, 360, 30)]; disc = [(p.im, "#d9932b")]
    fn(A, t, dk, mv)
    if dim:
        im = Image.new("RGB", (S * K, S * K))
        if sk is None: p = Pen(); [p.dot(x, y, max(.8, r * .8)) for x, y, r, _ in a.stars()[::4]]; lay(im, p, "#8f9ac0")
        for m, col in disc: lay(im, m, col)
        for m, col, w in A.lines: lay(im, m, "#000000"); lay(im, m if w > 8 else outline(m, w), mix(col, "#ffffff", .22))
        lay(im, Pen().box(0, G + 16, S, S), "#000000"); mm = Image.new("L", im.size, 0); A.im = im
    else:
        yy = np.arange(S * K) / K; g0, g1 = np.array(rgb(gr), float), np.array(rgb(mix(gr, "#000000", .72)), float); f = np.interp(yy, [G, S], [0, 1])[:, None]; row = g0 * (1 - f) + g1 * f; al = Image.fromarray(np.repeat(np.interp(yy, [G - 2, G + 12], [0, 255])[:, None], S * K, 1).astype("uint8")); im.paste(Image.fromarray(np.repeat(row[:, None], S * K, 1).astype("uint8")), (0, 0), al)
        if theme not in ("winter", "summer", "monsoon", "autumn", "christmas", "newyear"): n = im.copy(); mandala(n, 233, 372, 172, T[theme][3], .2); keep = Pen().box(0, G + 12, S, S).im; im.paste(n, (0, 0), keep)
        elif theme != "christmas": r = random.Random(8); p = Pen(); [p.line([(x, y), (x + r.uniform(12, 44), y)], .9) for x, y in ((r.uniform(0, 440), r.uniform(G + 14, 455)) for _ in range(46))]; lay(im, p, "#ffffff", .1)
        if theme == "diwali":
            for x in range(36, 440, 44): a.diya(im, x, 268, .82)
    return finish(A, t, theme, dim, wx=wx, temp=temp, hi=hi, lo=lo, note=note)

E = [("Winter, morning", "winter", D(2027, 2, 9, 8, 10), dict(temp=18, wx=13)), ("Summer", "summer", D(2027, 5, 12, 15, 30), dict(temp=34, hi=36, lo=27)), ("Monsoon", "monsoon", D(2027, 7, 14, 16, 45), dict(wx=10, temp=26, hi=29, lo=24)), ("After the rains, night", "autumn", D(2027, 11, 9, 20, 40), dict(wx=28, temp=25, hi=33, lo=22)),
     ("Christmas week", "christmas", D(2026, 12, 24, 21, 45), dict(wx=28, temp=20, note="1 DAY TO CHRISTMAS")), ("New Year week", "newyear", D(2026, 12, 31, 23, 52), dict(wx=28, temp=19, note="1 DAY TO 2027")), ("Makar Sankranti week", "sankranti", D(2027, 1, 12, 16, 10), dict(note="2 DAYS TO SANKRANTI")), ("Republic Day week", "tricolour", D(2027, 1, 26, 9, 30), dict(note="REPUBLIC DAY")),
     ("Holi week", "holi", D(2027, 3, 22, 10, 40), dict(temp=31, hi=34, lo=22, note="HAPPY HOLI")), ("Gudi Padwa week", "gudi", D(2027, 4, 7, 8, 25), dict(temp=27, hi=34, lo=24, note="GUDI PADWA")), ("Raksha Bandhan week", "rakhi", D(2027, 8, 17, 11, 10), dict(wx=0, note="RAKSHA BANDHAN")), ("Ganesh Chaturthi week", "ganesh", D(2027, 9, 2, 18, 32), dict(wx=5, note="2 DAYS TO GANPATI")),
     ("Navratri", "navratri", D(2027, 10, 3, 21, 5), dict(wx=28, note="6 DAYS TO DUSSEHRA")), ("Dussehra", "dussehra", D(2027, 10, 9, 19, 5), dict(wx=28, note="HAPPY DUSSEHRA")), ("Diwali week", "diwali", D(2027, 10, 28, 19, 45), dict(wx=28, note="1 DAY TO DIWALI"))]
SHOTS = [(n, th, t, k) for n, th, t, k in E]
def shot(i):
    n, th, t, k = E[i // 2]; return scene(th, t, dim=bool(i % 2), **k)
if __name__ == "__main__":
    only = [int(v) for v in sys.argv[1:] if v.isdigit()]; idx = [j for i in (only or range(len(E))) for j in (2 * i, 2 * i + 1)]
    with Pool(4) as pool: pics = pool.map(shot, idx, 1)
    f = mf.font(J7, 26 / mf.Q); m, dd = mf.mask(S, S); dd.ellipse((0, 0, S * 4 - 1, S * 4 - 1), fill=255); m = m.resize((S, S), Image.LANCZOS)
    for q, name in ((0, "normal"), (1, "dim")):
        sel = pics[q::2]; cols = 3; sh = Image.new("RGB", (cols * 490 + 24, -(-len(sel) // cols) * 530 + 24), "#2b2d31"); d = ImageDraw.Draw(sh)
        for i, im in enumerate(sel): x, y = 24 + i % cols * 490, 24 + i // cols * 530; sh.paste(im, (x, y), m); d.text((x + 233, y + 474), E[idx[2 * i] // 2][0], font=f, fill="white", anchor="mt")
        sh.save(a.ROOT / "previews" / f"akash2-{name}.png")
        if q: print("dim, lit %:", [round(float((np.array(p.convert("L")) > 40).sum()) / (math.pi * 233 ** 2) * 100, 1) for p in sel])
