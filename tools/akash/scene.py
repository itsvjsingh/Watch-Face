"""Akash: the living sky face, drawn as pictures to agree the look before it goes on the watch.

    python tools/akash/scene.py        -> previews/akash-*.png and akash-day.gif
"""
import math, random, sys
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import make_faces as mf

ROOT = mf.ROOT
S, K, HZ = 466, 2, 268                    # screen, drawn at 2x, horizon
IST = timezone(timedelta(hours=5, minutes=30))
LAT, LON = 19.2, 73.1                     # the Mumbai region
rgb = mf.rgb

# ---------- sun and moon (low-precision formulas, good to a few minutes) ----------
R = math.radians
def _days(t): return (t.timestamp() - 946728000) / 86400
def _alt(t, ra, dec):
    st = R(280.16 + 360.9856235 * _days(t) + LON)
    return math.degrees(math.asin(math.sin(R(LAT)) * math.sin(dec) + math.cos(R(LAT)) * math.cos(dec) * math.cos(st - ra)))
def _eq(l, b):
    e = R(23.44)
    return (math.atan2(math.sin(l) * math.cos(e) - math.tan(b) * math.sin(e), math.cos(l)),
            math.asin(math.sin(b) * math.cos(e) + math.cos(b) * math.sin(e) * math.sin(l)))
def _sunl(t):
    d = _days(t); m = R(357.5291 + .98560028 * d)
    return m + R(1.9148 * math.sin(m) + .02 * math.sin(2 * m)) + R(102.9372) + math.pi
def _moonl(t):
    d = _days(t); return (R(218.316 + 13.176396 * d) + R(6.289) * math.sin(R(134.963 + 13.064993 * d)),
                          R(5.128) * math.sin(R(93.272 + 13.22935 * d)))
def sun_alt(t): return _alt(t, *_eq(_sunl(t), 0)) + .83
def moon_alt(t): return _alt(t, *_eq(*_moonl(t))) - .1
def moon_age(t): return ((_moonl(t)[0] - _sunl(t)) / (2 * math.pi)) % 1      # 0 new, .5 full
def span(alt, t):
    """How far along its way across the sky (0-1), or None when it is down."""
    if alt(t) < 0: return None
    a = b = t; st = timedelta(minutes=2)
    while alt(a) > 0: a -= st
    while alt(b) > 0: b += st
    return (t - a) / (b - a)
def sun_times(t):
    noon = t.replace(hour=12, minute=36, second=0); a = b = noon; st = timedelta(minutes=1)
    while sun_alt(a) > 0: a -= st
    while sun_alt(b) > 0: b += st
    return a, b

# ---------- drawing help ----------
class Pen:
    def __init__(s): s.im = Image.new("L", (S * K, S * K), 0); s.d = ImageDraw.Draw(s.im)
    def poly(s, p, f=255): s.d.polygon([(x * K, y * K) for x, y in p], fill=f); return s
    def line(s, p, w=1.5, f=255): s.d.line([(x * K, y * K) for x, y in p], fill=f, width=max(1, round(w * K)), joint="curve"); return s
    def dot(s, x, y, r, f=255): s.d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=f); return s
    def ring(s, x, y, r, w=1.5, f=255): s.d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], outline=f, width=round(w * K)); return s
    def box(s, a, b, c, e, f=255): s.d.rectangle([a * K, b * K, c * K, e * K], fill=f); return s
    def arc(s, x, y, r, a0, a1, w, f=255): s.d.arc([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], a0, a1, fill=f, width=round(w * K)); return s

def lay(im, m, color, a=1.0, blur=0):
    m = m.im if isinstance(m, Pen) else m
    if blur: m = m.filter(ImageFilter.GaussianBlur(blur * K))
    if a < 1: m = m.point(lambda v: int(v * a))
    im.paste(rgb(color), (0, 0), m)
def glow(im, x, y, r, color, a):
    """Soft light around a point."""
    yy, xx = np.ogrid[:S * K, :S * K]
    v = np.clip(1 - np.hypot(xx - x * K, yy - y * K) / (r * K), 0, 1) ** 2 * 255 * a
    im.paste(rgb(color), (0, 0), Image.fromarray(v.astype("uint8")))
def mix(a, b, k):
    a, b = rgb(a), rgb(b); return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3))

# ---------- sky ----------
KEYS = {"night": ("#040716", "#0b1336", "#1d2a5c"), "dawn": ("#2c2a63", "#b4587f", "#ffb07c"),
        "morning": ("#3a8bd0", "#84c3ea", "#ffe2b4"), "noon": ("#1a6fc6", "#50aae6", "#bfe6f5"),
        "gold": ("#37508f", "#ee9257", "#ffd070"), "dusk": ("#1b1a4a", "#8c3a72", "#ff7a4e"),
        "rain": ("#2c3a48", "#4d6070", "#8497a3"), "rainnight": ("#0a0f1a", "#172231", "#2b3b4c")}
def sky_colors(t):
    sr, ss = sun_times(t); m = lambda x: x.hour * 60 + x.minute + x.second / 60
    n, r, s = m(t), m(sr), m(ss)
    pts = [(r - 75, "night"), (r - 5, "dawn"), (r + 80, "morning"), ((r + s) / 2, "noon"), (s - 110, "noon"), (s - 15, "gold"), (s + 18, "dusk"), (s + 75, "night")]
    if n <= pts[0][0] or n >= pts[-1][0]: return KEYS["night"], 1.0
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if a <= n <= b:
            k = (n - a) / (b - a)
            dark = {"night": 1, "dusk": .45, "dawn": .4}
            return tuple(mix(p, q, k) for p, q in zip(KEYS[x], KEYS[y])), dark.get(x, 0) * (1 - k) + dark.get(y, 0) * k
def gradient(c):
    y = np.arange(S * K) / K
    up = np.interp(y, [0, 130, HZ], [0, 1, 2]); down = np.interp(y, [HZ, S], [2, .2])
    v = np.where(y < HZ, up, down); cols = np.array([rgb(x) for x in c], float)
    lo = np.clip(np.floor(v).astype(int), 0, 1); f = (v - lo)[:, None]
    row = cols[lo] * (1 - f) + cols[lo + 1] * f
    shade = np.where(y < HZ, 1, np.interp(y, [HZ, HZ + 30, S], [.62, .42, .22]))[:, None]
    return Image.fromarray(np.repeat((row * shade)[:, None, :], S * K, 1).astype("uint8"))
@lru_cache
def stars():
    r = random.Random(7); return [(r.uniform(15, 451), r.uniform(12, 235), r.choice((.6, .7, .9, 1.3)), r.uniform(.35, 1)) for _ in range(95)]
def path(k): return 62 + 342 * k, HZ - 8 - 178 * math.sin(math.pi * k)

def moon_mask(x, y, r, age, line=0):
    """The lit part; India sees the waxing moon lit from the lower west side, so it is tilted."""
    pts = []; c = math.cos(2 * math.pi * age); side = 1 if age < .5 else -1
    for i in range(61):
        a = -math.pi / 2 + math.pi * i / 60; pts.append((side * math.cos(a), math.sin(a)))
    for i in range(61):
        a = math.pi / 2 - math.pi * i / 60; pts.append((side * c * math.cos(a), math.sin(a)))
    th = R(35) * (1 if age < .5 else -1)
    p = Pen(); q = [(x + r * (u * math.cos(th) - v * math.sin(th)), y + r * (u * math.sin(th) + v * math.cos(th))) for u, v in pts]
    return p.line(q + q[:1], line) if line else p.poly(q)

# ---------- the skyline ----------
HILLS = [(0, 262), (30, 238), (58, 226), (74, 206), (96, 204), (108, 222), (140, 236), (170, 214), (186, 198), (204, 196), (216, 214), (250, 232),
         (286, 222), (318, 204), (330, 184), (338, 182), (346, 200), (372, 214), (398, 206), (430, 228), (466, 244)]
def shapes(line=False):
    """Front skyline: Sea Link, temple, Gateway, palms. line = thin strokes for the dim screen."""
    p = Pen()
    f = (lambda q, w=1.5: p.line(q + q[:1], w)) if line else (lambda q, w=0: p.poly(q))
    # Sea Link
    p.line([(8, 259), (196, 257)], 1.5 if line else 3)
    for cx, h in ((62, 60), (138, 60)):
        p.line([(cx - 7, HZ), (cx - 4, 240), (cx, 258 - h), (cx + 4, 240), (cx + 7, HZ)], 1.5 if line else 2.6)
        for i in range(1, 4 if line else 7):
            w = i * (11 if line else 5.7)
            for s in (-1, 1): p.line([(cx, 200 + i * (4 if line else 2.4)), (cx + s * w, 258)], .8 if line else .7)
    # temple
    x = 226
    sh = [(x - 17, HZ), (x - 17, 244), (x - 13, 230), (x - 9, 214), (x - 4, 203), (x, 200), (x + 4, 203), (x + 9, 214), (x + 13, 230), (x + 17, 244), (x + 17, HZ)]
    f(sh); f([(x + 17, HZ), (x + 17, 250), (x + 24, 241), (x + 31, 250), (x + 31, HZ)])
    p.line([(x, 200), (x, 184)], 1.4); p.poly([(x, 184), (x + 13, 188), (x, 192)])
    # Gateway of India
    g = 306
    if line:
        p.line([(g - 38, HZ), (g - 38, 226), (g + 38, 226), (g + 38, HZ)], 1.5)
        for a, w, h in ((g, 9, 24), (g - 26, 5, 15), (g + 26, 5, 15)):
            p.line([(a - w, HZ), (a - w, HZ - h + w)] + [(a - w * math.cos(R(i)), HZ - h + w - w * math.sin(R(i))) for i in range(0, 181, 15)] + [(a + w, HZ)], 1.2)
    else:
        p.box(g - 38, 226, g + 38, HZ); p.box(g - 41, 223, g + 41, 227)
        for a, w, h in ((g, 9, 27), (g - 26, 5, 16), (g + 26, 5, 16)): p.box(a - w, HZ - h + w, a + w, HZ, 0); p.dot(a, HZ - h + w, w, 0)
    for a in (g - 36, g - 14, g + 14, g + 36):
        f([(a - 4, 226), (a - 4, 212), (a, 203), (a + 4, 212), (a + 4, 226)])
    # palms
    for bx, top, lean in ((372, 206, 8), (392, 220, -6), (420, 200, 9)):
        tr = [(bx + lean * (i / 8) ** 2, HZ + (top - HZ) * i / 8) for i in range(9)]; p.line(tr, 1.5 if line else 2.6)
        tx, ty = tr[-1]
        for a in (-170, -140, -100, -60, -25, 5) if not line else (-165, -120, -60, -15):
            q = [(tx + 19 * u * math.cos(R(a)), ty + 19 * u * math.sin(R(a)) + 13 * u * u) for u in (0, .25, .5, .75, 1)]
            p.line(q, 1.2 if line else 2.4)
    return p
@lru_cache
def skyline(line=False): return shapes(line).im
@lru_cache
def hills(line=False):
    p = Pen(); return (p.line(HILLS, 1.3) if line else p.poly(HILLS + [(466, HZ), (0, HZ)])).im

# ---------- festivals and seasons ----------
def firework(im, x, y, r, c, n=16, a=1.0):
    p, q = Pen(), Pen()
    for i in range(n):
        th = 2 * math.pi * i / n
        p.line([(x + r * .35 * math.cos(th), y + r * .35 * math.sin(th)), (x + r * .9 * math.cos(th), y + r * .9 * math.sin(th) + r * .08)], 1.3)
        q.dot(x + r * math.cos(th), y + r * math.sin(th) + r * .1, 1.8)
    glow(im, x, y, r * 1.3, c, .35 * a); lay(im, p, c, a); lay(im, q, "#fff6d8", a)
def diya(im, x, y, s, flick=0):
    glow(im, x, y - 6 * s, 26 * s, "#ffa928", .75)
    lay(im, Pen().poly([(x - 11 * s, y - 2 * s)] + [(x - 11 * s * math.cos(R(i)), y - 2 * s + 9 * s * math.sin(R(i))) for i in range(0, 181, 15)]), "#b4512a")
    lay(im, Pen().line([(x - 11 * s, y - 2 * s), (x + 11 * s, y - 2 * s)], 1.6 * s), "#ffce6a")
    lay(im, Pen().poly([(x + flick, y - 17 * s), (x + 4 * s, y - 7 * s), (x, y - 2 * s), (x - 4 * s, y - 7 * s)]), "#ffd24a")
    lay(im, Pen().poly([(x, y - 10 * s), (x + 2 * s, y - 5 * s), (x, y - 2 * s), (x - 2 * s, y - 5 * s)]), "#fffbe0")
def snow(im, t=0):
    r = random.Random(3); p, q = Pen(), Pen()
    for i in range(90):
        x, y, s = r.uniform(0, S), r.uniform(0, 290), r.choice((1, 1.4, 1.9, 2.8))
        y = (y + t * 30 * s) % 285; x += 6 * math.sin(t * 2 + i)
        (p if s < 2.5 else q).dot(x, y, s)
    lay(im, p, "#ffffff", .85); lay(im, q, "#ffffff", .8, .7)
def before(im, fest, t=0):
    """Behind the skyline."""
    if fest == "diwali":
        for x, y, r, c in ((118, 92, 46, "#ff5d8f"), (330, 74, 54, "#ffcf3f"), (226, 134, 34, "#5be0ff"), (400, 150, 26, "#8dff7a")): firework(im, x, y, r, c)
    if fest == "newyear":
        for x, y, r, c in ((92, 122, 40, "#ffd24a"), (366, 108, 46, "#ff6ad5"), (160, 62, 32, "#63e6ff"), (302, 56, 34, "#fff2b0")): firework(im, x, y, r, c, 20)
    if fest == "holi":
        r = random.Random(5)
        for x, y, w, c in ((70, 190, 95, "#ff2f92"), (160, 120, 90, "#ffd400"), (268, 165, 100, "#00c2a8"), (370, 110, 95, "#8a3ffc"), (410, 215, 80, "#ff6a00"), (300, 60, 70, "#ff2f92"), (60, 90, 65, "#2f9bff")):
            for _ in range(7): glow(im, x + r.uniform(-24, 24), y + r.uniform(-18, 18), w * r.uniform(.45, .9), c, .5)
            p = Pen()
            for _ in range(38):
                a, d = r.uniform(0, 6.28), w * r.uniform(.3, 1); p.dot(x + d * math.cos(a), min(255, y + d * math.sin(a) * .8), r.choice((.8, 1.2, 2)))
            lay(im, p, c)
    if fest == "sankranti":
        for x, y, s, c, e, th in ((112, 100, 25, "#ff3d5a", "#ffd23f", .3), (236, 58, 20, "#ffd23f", "#e8368f", -.25), (346, 112, 28, "#12b886", "#ffffff", .2), (404, 176, 17, "#7a4bff", "#ffb703", -.3), (56, 172, 15, "#ff8c1a", "#ffffff", .1)):
            P = lambda u, v: (x + s * (u * math.cos(th) - v * math.sin(th)), y + s * (u * math.sin(th) + v * math.cos(th)))
            string = [(x + (233 - x) * k * k * .6, y + (HZ - y) * k) for k in [i / 12 for i in range(13)]]
            lay(im, Pen().line(string, .8), "#ffffff", .7)
            lay(im, Pen().poly([P(0, -1), P(.8, 0), P(0, 1), P(-.8, 0)]), c); lay(im, Pen().poly([P(0, -1), P(.8, 0), P(0, 0)]), e)
            lay(im, Pen().poly([P(-.28, 1.35), P(0, 1), P(.28, 1.35)]), e); lay(im, Pen().line([P(0, -1), P(0, 1)], 1), "#3a2a20")
    if fest == "tricolour":
        for i, c in enumerate(("#ff9933", "#ffffff", "#138808")):
            q = [(x, 128 + i * 15 - .00125 * (x - 60) ** 2 * .55 + 5 * math.sin(x / 38)) for x in range(20, 402, 6)]
            lay(im, Pen().line(q, 13), c, .95 if i != 1 else 1)
            x, y = q[-1]; lay(im, Pen().poly([(x, y - 5), (x + 20, y - 3), (x + 2, y + 3)]), "#28324a")
        cx, cy = 210, 128 + 15 - .0006875 * 150 ** 2 + 5 * math.sin(210 / 38)
        p = Pen().ring(cx, cy, 23, 2.6).dot(cx, cy, 3.4)
        for i in range(24): p.line([(cx, cy), (cx + 22 * math.cos(R(15 * i)), cy + 22 * math.sin(R(15 * i)))], .9)
        lay(im, Pen().dot(cx, cy, 25), "#ffffff"); lay(im, p, "#1a2f9c")
    if fest == "eid":
        lay(im, ImageChops.subtract(Pen().dot(236, 92, 44).im, Pen().dot(254, 82, 37).im), "#ffe9a8"); glow(im, 236, 92, 90, "#ffe9a8", .25)
        star(im, 270, 90, 10, "#ffe9a8")
        for x, l in ((86, 104), (136, 76), (340, 80), (392, 118)):
            glow(im, x, l + 14, 34, "#ffb84a", .6)
            lay(im, Pen().line([(x, 0), (x, l)], 1).poly([(x, l - 6), (x + 9, l + 4), (x - 9, l + 4)]).poly([(x - 9, l + 4), (x + 9, l + 4), (x + 12, l + 14), (x + 7, l + 27), (x - 7, l + 27), (x - 12, l + 14)]), "#c98a2b")
            lay(im, Pen().poly([(x - 5, l + 8), (x + 5, l + 8), (x + 7, l + 14), (x + 4, l + 23), (x - 4, l + 23), (x - 7, l + 14)]), "#fff0b8")
    if fest == "christmas":
        star(im, 233, 74, 17, "#fff3c4", 8); glow(im, 233, 74, 80, "#fff0b0", .4)
        lay(im, Pen().poly([(230, 88), (236, 88), (233.6, 190), (232.4, 190)]), "#fff3c4", .35, .6)
def star(im, x, y, r, c, n=5):
    lay(im, Pen().poly([(x + (r if i % 2 == 0 else r * (.4 if n == 5 else .26)) * math.sin(math.pi * i / n), y - (r if i % 2 == 0 else r * (.4 if n == 5 else .26)) * math.cos(math.pi * i / n)) for i in range(2 * n)]), c)
def after(im, fest, t=0):
    """In front of the skyline."""
    if fest == "christmas":
        for x, h in ((186, 56), (270, 34), (352, 48)):
            for k in (0, 1, 2): lay(im, Pen().poly([(x, HZ - h + k * h * .24), (x + h * (.17 + .07 * k), HZ - h * .62 + k * h * .3), (x - h * (.17 + .07 * k), HZ - h * .62 + k * h * .3)]), "#0f5a3c")
            r = random.Random(x)
            for i in range(9):
                yy = r.uniform(.2, .92); xx = x + (yy * .28 * h) * r.uniform(-.8, .8); c = ("#ff4d4d", "#ffd84a", "#7fe0ff")[i % 3]
                glow(im, xx, HZ - h + yy * h, 5, c, .8); lay(im, Pen().dot(xx, HZ - h + yy * h, 1.4), c)
            star(im, x, HZ - h - 2, 5.5, "#ffe27a")
        cap = ImageChops.subtract(skyline(), ImageChops.offset(skyline(), 0, 2 * K)); cap.paste(0, (0, (HZ - 5) * K, S * K, S * K)); lay(im, cap, "#ffffff", .9)
        snow(im, t)
    if fest == "diwali":
        for x in range(28, 446, 19): glow(im, x, HZ, 9, "#ffb52e", .85); lay(im, Pen().dot(x, HZ - 1, 1.7), "#fff2b8")
        for x, y, s in ((88, 408, .8), (378, 408, .8), (150, 432, .75), (316, 432, .75), (233, 442, .9)): pass
        for x, y, s in ((60, 306, .9), (406, 306, .9), (44, 340, .7), (422, 340, .7)): diya(im, x, y, s)
    if fest == "dussehra":
        x, b = 186, HZ
        glow(im, x, 190, 95, "#ff5a00", .75); glow(im, x, 235, 60, "#ffc400", .6)
        fl = Pen(); r = random.Random(2)
        for i in range(15):
            a = x - 38 + i * 5.4; h = 26 + 34 * math.sin(math.pi * i / 14) + r.uniform(-12, 16)
            fl.poly([(a - 8, b), (a - 5, b - h * .55), (a + r.uniform(-6, 6), b - h), (a + 6, b - h * .5), (a + 8, b)])
        lay(im, fl, "#ff6a00")
        y = 158
        body = Pen().poly([(x - 20, b), (x - 27, y + 22), (x + 27, y + 22), (x + 20, b)]).poly([(x - 27, y + 24), (x - 52, y + 50), (x - 45, y + 56), (x - 22, y + 36)]).poly([(x + 27, y + 24), (x + 56, y + 40), (x + 52, y + 48), (x + 22, y + 36)]).line([(x + 54, y + 62), (x + 54, y - 14)], 3)
        for i in [-4, 4, -3, 3, -2, 2, -1, 1, 0]:
            hx, q = x + i * 14.5, 9 if i else 15
            body.dot(hx, y, q).poly([(hx - q * .8, y - q * .6), (hx - q * .5, y - q * 1.7), (hx, y - q * 1.25), (hx, y - q * 2.1), (hx, y - q * 1.25), (hx + q * .5, y - q * 1.7), (hx + q * .8, y - q * .6)])
        lay(im, body, "#25090d")
        face, trim = Pen(), Pen()
        for i in range(-4, 5):
            hx, q = x + i * 14.5, 1 if i else 1.7
            face.dot(hx - 3 * q, y - 1, 1.3 * q).dot(hx + 3 * q, y - 1, 1.3 * q); trim.line([(hx - 4 * q, y + 4 * q), (hx, y + 2.6 * q), (hx + 4 * q, y + 4 * q)], 1.5)
        trim.line([(x - 26, y + 25), (x + 26, y + 25)], 2).line([(x - 20, y + 28), (x + 14, y + 74)], 1.6).line([(x + 20, y + 28), (x - 14, y + 74)], 1.6)
        lay(im, face, "#ffe27a"); lay(im, trim, "#d98a1f"); fl2 = Pen()
        for i in range(9): a = x - 26 + i * 6.5; h = 22 + r.uniform(0, 22); fl2.poly([(a - 6, b), (a, b - h), (a + 6, b)])
        lay(im, fl2, "#ffc21a")
        em = Pen(); [em.dot(x + r.uniform(-70, 90), r.uniform(60, 200), r.choice((.8, 1.2, 1.7))) for _ in range(45)]; lay(im, em, "#ffb13d")
        lay(im, Pen().line([(400, 76), (268, 134)], 2).poly([(250, 142), (270, 127), (274, 140)]).line([(400, 76), (412, 64)], 2).line([(396, 78), (412, 78)], 2), "#fff0c2"); glow(im, 254, 140, 24, "#fff0c2", .7)
    if fest == "ganesh":
        p1, p2, lf = Pen(), Pen(), Pen(); ends = [(40, 96), (105, 48), (170, 26), (233, 20), (296, 26), (361, 48), (426, 96)]
        for (x0, y0), (x1, y1) in zip(ends, ends[1:]):
            for i in range(8):
                k = i / 8; xx = x0 + (x1 - x0) * k; yy = y0 + (y1 - y0) * k + 26 * math.sin(math.pi * k); (p1 if i % 2 else p2).dot(xx, yy, 5.6)
        for x0, y0 in ends[1:-1]:
            lf.poly([(x0, y0 + 2), (x0 + 6, y0 + 16), (x0, y0 + 34), (x0 - 6, y0 + 16)])
            for i in range(3): (p1 if i % 2 else p2).dot(x0, y0 + 38 + i * 9, 4.4)
        lay(im, lf, "#2f9e44"); lay(im, p1, "#ff8a00"); lay(im, p2, "#ffc400")
        for x, y, s in ((350, 240, 1.25), (381, 240, 1.25), (366, 214, 1.25)):     # modaks
            lay(im, Pen().poly([(x, y - 14 * s), (x + 6 * s, y - 2), (x + 11 * s, y + 9 * s), (x + 7 * s, y + 14 * s), (x - 7 * s, y + 14 * s), (x - 11 * s, y + 9 * s), (x - 6 * s, y - 2)]), "#fff3d6")
            lay(im, Pen().line([(x, y - 12 * s), (x, y + 12 * s)], .9).line([(x, y - 12 * s), (x + 5 * s, y + 12 * s)], .9).line([(x, y - 12 * s), (x - 5 * s, y + 12 * s)], .9), "#d9b98a")
        lay(im, Pen().poly([(330, 258), (402, 258), (390, HZ), (342, HZ)]), "#d69a2d"); diya(im, 420, 262, .7); diya(im, 312, 262, .7)
    if fest == "rakhi":
        x, y = 233, 104
        lay(im, Pen().line([(x + 220 * i / 20, y + 22 * math.sin(i / 20 * 1.6)) for i in range(-20, 21)], 4), "#e0245e"); lay(im, Pen().line([(x + 220 * i / 20, y + 22 * math.sin(i / 20 * 1.6)) for i in range(-20, 21)], 1.4), "#ffd24a")
        for n, r1, r2, c in ((16, 50, 9, "#e0245e"), (16, 41, 7, "#ffc53d"), (12, 31, 6, "#12b886")):
            p = Pen(); [p.dot(x + r1 * math.cos(2 * math.pi * i / n), y + r1 * math.sin(2 * math.pi * i / n), r2) for i in range(n)]; lay(im, p, c)
        lay(im, Pen().dot(x, y, 25), "#8c1c4a"); lay(im, Pen().dot(x, y, 20), "#ffe08a"); lay(im, Pen().dot(x, y, 9), "#e0245e")
        p = Pen(); [p.dot(x + 15 * math.cos(R(45 * i)), y + 15 * math.sin(R(45 * i)), 2.3) for i in range(8)]; lay(im, p, "#ffffff")
def season(im, s, t=0):
    if s == "monsoon":
        r = random.Random(9); c = Pen()
        for x, y, w in ((40, 40, 60), (110, 24, 66), (190, 38, 62), (270, 22, 70), (350, 40, 64), (430, 34, 60)):
            for dx, dy, k in ((-30, 10, .5), (0, 0, .7), (32, 12, .5)): c.dot(x + dx, y + dy, w * k)
        lay(im, c, "#232f3b", .92, 2); lay(im, ImageChops.offset(c.im, 0, -14 * K), "#3a4a58", .9, 3)
        lay(im, Pen().line([(326, 78), (308, 118), (324, 118), (300, 166)], 2.6), "#fff7c9"); glow(im, 314, 116, 70, "#dfe9ff", .4)
        p = Pen(); [p.line([(x, y), (x - 5, y + 17)], 1.1) for x, y in ((r.uniform(0, 480), (r.uniform(50, 280) + t * 90) % 262) for _ in range(120))]; lay(im, p, "#cfe6f5", .75)
    if s == "winter":
        for y, h, a in ((HZ - 14, 9, .5), (HZ - 34, 7, .35), (HZ - 2, 6, .55)):
            p = Pen(); [p.d.ellipse([(x - 75) * K, (y - h) * K, (x + 75) * K, (y + h) * K], fill=255) for x in range(20, 480, 92)]; lay(im, p, "#e8e4f0", a, 6)
    if s == "summer":
        for i in range(4): lay(im, Pen().line([(x, HZ - 12 - i * 13 + 2.4 * math.sin(x / 13 + i * 2)) for x in range(0, 470, 5)], 2.5), "#fff1c4", .28, 1)
        g = Pen(); r = random.Random(4)                                       # amaltas blossom
        for x0, l in ((52, 156), (80, 120), (112, 92), (354, 92), (386, 120), (414, 156)):
            for i in range(9): g.dot(x0 + r.uniform(-7, 7), l - 60 + i * 8, 6 - i * .42)
        lay(im, g, "#ffc81f")

# ---------- numbers ----------
def text(im, s, x, y, h, color, fnt="jost-latin-500", align="l", outline=0, a=1.0):
    m = mf.glyph(fnt, s, h, outline=outline, tail=.3 if "J" in s else 0); m = m.resize((round(m.width / mf.Q * K), round(m.height / mf.Q * K)), Image.LANCZOS)
    x = x * K - (m.width if align == "r" else m.width // 2 if align == "c" else 0)
    if a < 1: m = m.point(lambda v: int(v * a))
    im.paste(rgb(color), (round(x), round(y * K)), m); return m.width / K
def ico(im, kind, x, y, s, color):
    m = mf.icon(kind, s).resize((s * K, s * K), Image.LANCZOS); im.paste(rgb(color), (round(x * K), round(y * K)), m)
def numbers(im, t, dim=False, wx=3, temp=26, accent="#ffc53d"):
    W, G = ("#ffffff", "#e6e9f2") if not dim else ("#d6d6d6", "#8f8f8f")
    T = f"{t:%H:%M}"
    if not dim:
        m = Image.new("L", im.size, 0); text_layer = Image.new("RGB", im.size); text(text_layer, T, 233, 294, 74, "#ffffff", "jost-latin-700", "c")
        lay(im, text_layer.convert("L"), "#000000", .55, 4)
    text(im, T, 233, 294, 74, W, "jost-latin-700", "c", outline=2.4 if dim else 0)
    text(im, f"{t:%a %d %b}".upper(), 173, 381, 18, accent if not dim else "#b98d2c", "jost-latin-700", "c")
    w = mf.weather(wx, 28, G, "#ffc53d" if not dim else W, "#6fc3ff" if not dim else W, 1.6 if dim else 0)
    w = w.resize((28 * K, 28 * K), Image.LANCZOS); im.paste(w, (265 * K, 377 * K), w); text(im, f"{temp}°", 298, 382, 17, W)
    ico(im, "shoe", 108, 409, 20, G); text(im, "8034", 132, 410, 16, W)
    ico(im, "heart", 199, 409, 20, "#ff5c6c" if not dim else G); text(im, "72", 223, 410, 16, W)
    ico(im, "bolt", 266, 409, 19, "#7be08a" if not dim else G); text(im, "80%", 287, 410, 16, W)
def rim(im, t, dim=False):
    """24 hours round the edge: noon at the top, midnight at the bottom, like the sun's own way."""
    ang = lambda m: 90 + m / 4
    sr, ss = sun_times(t); m = lambda x: x.hour * 60 + x.minute; n = m(t)
    if not dim:
        for a, b, c in ((0, m(sr), "#5a6bd8"), (m(sr), m(ss), "#ffc53d"), (m(ss), 1440, "#5a6bd8")):
            lay(im, Pen().arc(233, 233, 230, ang(a) + .6, ang(b) - .6, 4.5), c, .3)
            if n > a: lay(im, Pen().arc(233, 233, 230, ang(a) + .6, ang(min(b, n)), 4.5), c)
    a = R(ang(n)); x, y = 233 + 227 * math.cos(a), 233 + 227 * math.sin(a)
    if not dim: glow(im, x, y, 16, "#ffffff", .7)
    lay(im, Pen().dot(x, y, 4.6 if not dim else 3), "#ffffff")

# ---------- whole pictures ----------
def round_off(im):
    im = im.resize((S, S), Image.LANCZOS); m, d = mf.mask(S, S); d.ellipse((0, 0, S * mf.Q - 1, S * mf.Q - 1), fill=255)
    out = Image.new("RGB", (S, S)); out.paste(im, (0, 0), m.resize((S, S), Image.LANCZOS)); return out
def scene(t, fest=None, seas=None, move=0, wx=None, temp=26):
    c, dark = sky_colors(t)
    if seas == "monsoon": c = tuple(mix(p, q, dark) for p, q in zip(KEYS["rain"], KEYS["rainnight"]))
    if seas == "summer" and dark < .3: c = tuple(mix(p, q, .3) for p, q in zip(c, ("#e88f2a", "#ffc766", "#fff0c0")))
    im = gradient(c)
    if dark > .3 and seas != "monsoon":
        for x, y, r, a in stars(): lay(im, Pen().dot(x, y, r), "#ffffff", a * (dark - .3) / .7) if r > 1 else im.paste(rgb("#dfe6ff"), (int(x * K), int(y * K), int(x * K) + 2, int(y * K) + 2), Image.new("L", (2, 2), int(255 * a * (dark - .3) / .7)))
    age, mk, sk = moon_age(t), span(moon_alt, t), span(sun_alt, t); body = None
    if mk is not None and seas != "monsoon":
        x, y = path(mk); vis = .35 + .65 * min(1, dark * 1.4); lit = (1 - math.cos(2 * math.pi * age)) / 2
        if dark > .4 and lit > .03: glow(im, x, y, 80, "#cfd9ff", .4 * lit); body = (x, "#dbe4ff", .5 * lit)
        if dark > .5: lay(im, Pen().dot(x, y, 25), mix(c[1], "#5b6a9c", .3))
        mm = moon_mask(x, y, 25, age); lay(im, mm, "#f6f1dc", vis)
        cr = Pen(); [cr.dot(x + a, y + b, r) for a, b, r in ((-8, -7, 5), (7, 2, 6.5), (-4, 10, 4), (10, -11, 3))]; lay(im, ImageChops.multiply(cr.im, mm.im), "#d5ccab", vis * .7)
    if sk is not None and seas != "monsoon":
        x, y = path(sk); low = 1 - math.sin(math.pi * sk); col = mix("#fff6cf", "#ff8a3c", low ** 2)
        for r, a in ((120, .12), (84, .16), (56, .25)): lay(im, Pen().dot(x, y, r), mix("#fff1b0", "#ffb06a", low), a)
        lay(im, Pen().dot(x, y, 30), col); body = (x, col, .75)
    before(im, fest, move)
    lay(im, hills(), mix(mix(c[2], "#25406b", .55), "#0c1430", dark * .85))
    sil = mix("#123149", "#050914", min(1, dark * 1.2)); lay(im, skyline(), sil)
    if dark > .35:
        p = Pen(); [p.dot(x, y, 1.3) for x, y in ((226, 236), (226, 224), (250, 258), (62, 206), (138, 206), (270, 217), (292, 217), (320, 217), (342, 217))]; [p.dot(x, 257, .9) for x in range(14, 196, 12)]
        lay(im, p, "#ffd36b", dark); [glow(im, a, HZ - 6, 14, "#ffb347", .6 * dark) for a in (280, 306, 332)]
    season(im, seas, move); after(im, fest, move)
    # the water: covers what hangs below the horizon, then light on it
    keep = gradient(c).crop((0, HZ * K, S * K, S * K)); im.paste(keep, (0, HZ * K))
    refl = im.crop((0, (HZ - 90) * K, S * K, HZ * K)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(3)); h = refl.height
    ramp = Image.fromarray(np.repeat((np.linspace(120, 0, h))[:, None], S * K, 1).astype("uint8")); im.paste(refl, (0, HZ * K), ramp)
    if body:
        p = Pen(); r = random.Random(1)
        for i in range(15): w = 26 - i * .9 + r.uniform(-7, 9); y = HZ + 3 + i * 6.4; p.line([(body[0] - w, y), (body[0] + w, y)], 1.7, 255 - i * 13)
        lay(im, p, body[1], body[2])
    p = Pen(); r = random.Random(8); [p.line([(x, y), (x + r.uniform(12, 44), y)], .9) for x, y in ((r.uniform(0, 440), r.uniform(HZ + 4, 455)) for _ in range(42))]; lay(im, p, "#ffffff", .1)
    if fest == "diwali":
        for x, y, s in ((52, 300, .95), (414, 300, .95), (40, 336, .75), (426, 336, .75), (62, 368, .7), (404, 368, .7)): diya(im, x, y, s)
    numbers(im, t, wx=wx if wx is not None else (28 if dark > .6 else 3), temp=temp, accent="#ffc53d"); rim(im, t)
    return round_off(im)
def dim(t, fest=None, temp=20):
    im = Image.new("RGB", (S * K, S * K)); sk, mk, age = span(sun_alt, t), span(moon_alt, t), moon_age(t)
    lay(im, hills(True), "#2c3a66"); lay(im, Pen().im, "#000000")
    fill = skyline(); lay(im, fill, "#000000"); lay(im, skyline(True), "#8a7442" if fest != "christmas" else "#7f8fae")
    lay(im, Pen().line([(8, HZ), (458, HZ)], 1.2), "#c9a24a")
    if sk is None:
        for x, y, r, a in stars()[::4]: lay(im, Pen().dot(x, y, max(.8, r * .8)), "#aab4d8", a)
    if mk is not None and sk is None:
        x, y = path(mk); mm = moon_mask(x, y, 24, age); lay(im, mm, "#8f8b7c"); cr = Pen(); [cr.dot(x + a, y + b, r) for a, b, r in ((-8, -7, 5), (7, 2, 6.5), (-4, 10, 4))]; lay(im, ImageChops.multiply(cr.im, mm.im), "#5f5c50")
        lay(im, Pen().ring(x, y, 24, 1), "#77756a")
    if sk is not None:
        x, y = path(sk); p = Pen().ring(x, y, 17, 2); [p.line([(x + 23 * math.cos(R(a)), y + 23 * math.sin(R(a))), (x + 29 * math.cos(R(a)), y + 29 * math.sin(R(a)))], 1.8) for a in range(0, 360, 30)]; lay(im, p, "#d9932b")
    if fest == "diwali":
        x, y = 233, 128; lay(im, Pen().line([(x - 34, y)] + [(x - 34 * math.cos(R(i)), y + 25 * math.sin(R(i))) for i in range(0, 181, 12)] + [(x - 34, y)], 2), "#c2602c")
        lay(im, Pen().line([(x, y - 46), (x + 11, y - 18), (x, y - 3), (x - 11, y - 18), (x, y - 46)], 2), "#ffb52e"); lay(im, Pen().line([(x, y - 26), (x + 4, y - 14), (x, y - 6), (x - 4, y - 14), (x, y - 26)], 1.4), "#fff0b8")
    if fest == "christmas":
        p = Pen()
        for x, y, r in ((92, 84, 13), (372, 74, 16), (158, 140, 9), (306, 150, 8), (420, 160, 8), (52, 160, 8)):
            for a in (0, 60, 120):
                p.line([(x - r * math.cos(R(a)), y - r * math.sin(R(a))), (x + r * math.cos(R(a)), y + r * math.sin(R(a)))], 1.2)
                for s in (-1, 1):
                    for b in (-40, 40): q = (x + s * r * .55 * math.cos(R(a)), y + s * r * .55 * math.sin(R(a))); p.line([q, (q[0] + s * r * .35 * math.cos(R(a + b)), q[1] + s * r * .35 * math.sin(R(a + b)))], 1)
        lay(im, p, "#b9cdea")
    lay(im, Pen().box(0, HZ + 1, S, S), "#000000"); numbers(im, t, True, 28 if sk is None else 3, temp); rim(im, t, True)
    out = round_off(im); return out

D = lambda y, mo, d, h, mi: datetime(y, mo, d, h, mi, tzinfo=IST)
SHOTS = [("Dawn", scene, D(2027, 1, 19, 7, 24), dict(seas="winter", temp=18)), ("Noon", scene, D(2027, 2, 9, 11, 20), {}), ("Dusk", scene, D(2027, 2, 9, 18, 14), {}), ("Night, half moon", scene, D(2027, 2, 14, 20, 40), {}),
         ("Summer", scene, D(2027, 5, 12, 15, 30), dict(seas="summer", temp=35)), ("Monsoon", scene, D(2027, 7, 14, 16, 45), dict(seas="monsoon", wx=10)), ("Christmas", scene, D(2026, 12, 25, 21, 15), dict(fest="christmas", temp=20)), ("New Year", scene, D(2027, 1, 1, 0, 5), dict(fest="newyear", temp=19)),
         ("Makar Sankranti", scene, D(2027, 1, 14, 16, 10), dict(fest="sankranti")), ("Republic / Independence Day", scene, D(2027, 1, 26, 9, 30), dict(fest="tricolour")), ("Holi", scene, D(2027, 3, 22, 10, 40), dict(fest="holi", temp=31)), ("Eid", scene, D(2027, 3, 10, 20, 5), dict(fest="eid")),
         ("Raksha Bandhan", scene, D(2027, 8, 17, 11, 10), dict(fest="rakhi")), ("Ganesh Chaturthi", scene, D(2027, 9, 4, 18, 32), dict(fest="ganesh")), ("Dussehra", scene, D(2027, 10, 9, 19, 5), dict(fest="dussehra")), ("Diwali", scene, D(2027, 10, 29, 19, 45), dict(fest="diwali")),
         ("Dim: night", dim, D(2027, 2, 14, 20, 40), {}), ("Dim: day", dim, D(2027, 2, 9, 9, 30), dict(temp=27)), ("Dim: Christmas", dim, D(2026, 12, 25, 21, 15), dict(fest="christmas")), ("Dim: Diwali", dim, D(2027, 10, 29, 19, 45), dict(fest="diwali"))]
def shot(i): n, f, t, k = SHOTS[i]; return f(t, **k)
def day(i): return scene(D(2026, 12, 25, 0, 0) + timedelta(minutes=20 * i), "christmas", move=i * .35, temp=22).resize((360, 360), Image.LANCZOS)

if __name__ == "__main__":
    out = ROOT / "previews"
    with Pool(4) as pool:
        pics = pool.map(shot, range(len(SHOTS)), 1); frames = pool.map(day, range(72), 2) if "gif" in sys.argv else []
    from PIL import ImageFont
    f = mf.font("jost-latin-700", 26 / mf.Q); sheet = Image.new("RGB", (4 * 490 + 24, 5 * 530 + 24), "#2b2d31"); d = ImageDraw.Draw(sheet)
    for i, im in enumerate(pics):
        x, y = 24 + i % 4 * 490, 24 + i // 4 * 530; m, dd = mf.mask(S, S); dd.ellipse((0, 0, S * 4 - 1, S * 4 - 1), fill=255); sheet.paste(im, (x, y), m.resize((S, S)))
        d.text((x + 233, y + 474), SHOTS[i][0], font=f, fill="white", anchor="mt")
        if SHOTS[i][1] is dim: a = np.array(im.convert("L")); print(SHOTS[i][0], f"{(a > 40).sum() / (math.pi * 233 ** 2) * 100:.1f}% lit")
    sheet.save(out / "akash-all.png")
    if frames: frames[0].save(out / "akash-day.gif", save_all=True, append_images=frames[1:], duration=130, loop=0)
    a, b = sun_times(D(2026, 12, 25, 12, 0)); t = D(2026, 12, 25, 12, 0)
    print("25 Dec 2026: sun", f"{a:%H:%M} {b:%H:%M}", "moon age", round(moon_age(t) * 29.53, 1), "rise", next(f"{t + timedelta(minutes=k):%H:%M}" for k in range(1440) if moon_alt(t + timedelta(minutes=k)) > 0 > moon_alt(t + timedelta(minutes=k - 1))))
