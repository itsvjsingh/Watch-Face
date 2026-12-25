"""Live Sky: the ten skies (still, dim and moving) and everything that stands still on top of them."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "week"))
import scenes as w, icons
from scenes import M, W, Z, X, Y, TAU, xx, yy, f, hx, sm, bl, lum, small, mask, warp, flow, water, b
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = Path(__file__).resolve().parent; F = H.parent / "fonts"; N = 20; FPS = 10
NAMES = ("sunny", "sunrise", "sunset", "cloudy", "rain", "storm", "fog", "snow", "clear-night", "cloudy-night")
HO, RED, CY, GR, YE, SOFT, GREY = "#ffb04d", "#ff6f7d", "#7fd6ff", "#6fe3a1", "#ffd23f", w.SOFT, w.GREY
PANELS = ((-40, 196, 290, 350, 20), (296, 112, 432, 350, 24), (56, 360, 410, 410, 18)); box = lambda x0, y0, x1, y1, q: mask(lambda d: d.rounded_rectangle((x0 * M, y0 * M, x1 * M, y1 * M), q * M, fill=255))
anton = lambda z: ImageFont.truetype(str(next(F.glob("anton-latin-400-normal.woff*"))), round(z * M))
def photo(k): return Image.open(H / f"render/{NAMES[k]}.jpg").convert("RGB")
def shown(k):
    """The photo; the cloudy night has its clouds put in (they move on the watch)."""
    if k != 9: return photo(k)
    r = np.array(photo(k), float); d = move(k, small(r), 0) - small(r); return Image.fromarray((r + np.dstack([np.array(Image.fromarray(d[..., i].astype("f4")).resize((W, W), Image.BICUBIC)) for i in range(3)])).clip(0, 255).astype("u1"))
def graded(im): a = np.array(im, float); return a * (1 - .50 * np.clip((yy - 330) / 110, 0, 1))[..., None] * (1 - .25 * np.exp(-(yy / 40) ** 2))[..., None]
def still(k, im=None):
    """The sky with its three panels of smoked glass; the words come on top on the watch."""
    im = im or shown(k); a = graded(im); soft = np.array(im.filter(ImageFilter.GaussianBlur(9 * M)), float); glass = soft * np.clip(74 / np.maximum(lum(soft), 1), .16, .62)[..., None] + np.array([4, 9, 14])
    for p in PANELS: m = box(*p)[..., 0]; inner = np.array(Image.fromarray((m * 255).astype("u1")).filter(ImageFilter.GaussianBlur(.8 * M)), float) / 255; e = (m * (1 - inner) * 2.2).clip(0, 1)[..., None]; a = a * (1 - m[..., None] * .88) + glass * m[..., None] * .88; a = a * (1 - e * .5) + np.array([235, 242, 248.]) * e * .30
    return a
def dim(k, quiet=False):
    """Only what catches the light in the open part of the picture; true black behind the numbers."""
    p = np.array(shown(k), float); l = lum(p); top = yy < 200; near = np.array(Image.fromarray(l.astype("u1")).filter(ImageFilter.GaussianBlur(22 * M)), float); q = (l - near) / 255 * 2.2 + (l - l.min()) / (np.ptp(l) + 1) * .55
    if k == 1: q = np.array(Image.fromarray(l.astype("u1")).filter(ImageFilter.GaussianBlur(2 * M)), float) * (1 - .25 * sm((yy - 110) / 60))   # the glare of the rising sun: only its light, no edges
    lo, hi = np.percentile(q[top], (45 if k == 1 else 52, 99.3)); t = np.clip((q - lo) / (hi - lo), 0, 1) ** 1.25; c = np.clip(p * 1.55 - l[..., None] * .55, 0, None); c = c / np.maximum(c.max(2, keepdims=True), 1)
    keep = (1 - sm((yy - 150) / 60)) * (1 - .92 * sm((xx - 270) / 40) * sm((yy - 80) / 40)); return c * (t * keep * (120 if quiet else 135))[..., None]
def words(l):
    """What never changes, on clear ground. l: n the normal screen, d the dim one, q the one at night, with less on it."""
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); gr, li = ("#d5dfe6", "#8b9aa5") if l == "n" else ("#7d8892", "#222b32")
    T = lambda x, y, t, z, c, an="mm": d.text((x * M, y * M), t, font=f(z), fill=c, anchor=an)
    I = lambda k, x, y, z, c: im.paste(Image.new("RGBA", (z * M, z * M), c), (int((x - z / 2) * M), int((y - z / 2) * M)), b.icons(k, z).resize((z * M, z * M)))
    L = lambda x0, y0, x1, y1, c=li, q=1: d.line((x0 * M, y0 * M, x1 * M, y1 * M), fill=c, width=round(q * M))
    g = gr; d.rounded_rectangle((186 * M, 421 * M, 226 * M, 438 * M), 4 * M, outline=g, width=round(1.4 * M)); d.rounded_rectangle((227 * M, 426 * M, 230 * M, 433 * M), M, fill=g)
    for y in (215, 247): L(308, y, 420, y)
    if l == "q": I("heart", 164, 378, 18, "#d9606d"); return im
    for y, c, e in ((216, "#ff7a86", 1), (241, "#7fd6ff", -1)): d.polygon([(173 * M, (y + 4.2 * e) * M), (183 * M, (y + 4.2 * e) * M), (178 * M, (y - 4.2 * e) * M)], fill=c)
    T(225, 216, "UV", 11.5, gr, "lm"); L(30, 259, 276, 259); L(38, 327, 264, 327, "#a9b6c0" if l == "n" else "#2b353c", 1.1)
    for x, k, c, u in ((102, "shoe", HO, "STEPS"), (190, "heart", RED, "BPM"), (276, "flame", YE, "KCAL"), (362, "spo2", CY, "SPO2")):
        if k != "heart" or l == "d": I(k, x - 26 - 6 * (k == "shoe"), 378, 18, c)
        T(x, 398, u, 12, gr)
    for x in (147, 232, 318): L(x, 368, x, 402)
    return im
def arc(u, night, dim_):
    """The sun's way from sunrise to sunset, or the night from sunset to sunrise, u of it gone. Box 40..262 x 264..336."""
    x0, y0 = 40, 264; im = Image.new("RGBA", (222 * M, 72 * M), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = lambda u: ((60 + u * 182 - x0) * M, (327 - 50 * math.sin(math.pi * u) - y0) * M); lit, off = ("#b9c9e6" if night else "#ffc24a"), ("#a9b6c0" if not dim_ else "#2b353c"); k = .72 if dim_ else 1; lit = tuple(int(v * k) for v in hx(lit)) + (255,)
    line = lambda a, z, c, q: z > a and d.line([P(a + (z - a) * i / 60) for i in range(61)], fill=c, width=round(q * M), joint="curve"); line(u, 1, off, 1.4); line(0, u, lit, 2.4); x, y = P(u); h, wd = np.mgrid[0:72 * M, 0:222 * M]; g = np.exp(-(np.hypot(wd - x, h - y) / (8 * M)) ** 2) * 150 * k; glow = Image.fromarray(np.dstack([np.full(g.shape + (3,), hx("#c4d6ff" if night else "#ffb52e")), g]).astype("u1"), "RGBA"); im = Image.alpha_composite(glow, im); r = 4.8 * M; ImageDraw.Draw(im).ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(v * k) for v in hx("#eef3ff" if night else "#ffd45e")) + (255,)); return im
# ---------- movement ----------
def streaks(t, n, L, a, seed=3, k=2, slant=.13):
    r = np.random.default_rng(seed); o = Image.new("L", (Z * 2, Z * 2)); d = ImageDraw.Draw(o)
    for _ in range(n): q = r.random(); l = L * (.5 + q); y = ((r.random() + t * (k + (q > .6))) % 1) * (Z + 2 * L) - L; x = r.random() * (Z + 80) - 10 - slant * y * .4; d.line((x * 2, y * 2, (x - slant * l) * 2, (y + l) * 2), fill=int(255 * a * (.35 + .65 * q)), width=2 + (q > .75))
    return np.array(o.resize((Z, Z), Image.LANCZOS), float) / 255
def flakes(t, n, seed=2):
    r = np.random.default_rng(seed); o = np.zeros((Z, Z))
    for rad, sp, c, bk in ((1.3, 1, n, .5), (2.1, 1, n // 2, 1.), (3.6, 2, n // 7, 2.2)):
        im = Image.new("L", (Z * 2, Z * 2)); d = ImageDraw.Draw(im)
        for _ in range(c): x = r.random() * Z + 9 * math.sin(TAU * (t + r.random())); y = ((r.random() + t * sp) % 1) * (Z + 20) - 10; q = rad * r.uniform(.7, 1.2); d.ellipse(((x - q) * 2, (y - q) * 2, (x + q) * 2, (y + q) * 2), fill=235)
        o = np.maximum(o, np.array(im.resize((Z, Z), Image.LANCZOS).filter(ImageFilter.GaussianBlur(bk * .45)), float) / 255)
    return o
def runner(p, x0, y, rad, trail):
    """A drop sliding down the glass: the view upside down inside it, a light on top, a wet track behind."""
    x = x0 + 1.6 * np.sin(Y * .06 + x0); dx = X - x; q = rad * (.30 + .25 * np.clip((y - Y) / trail, 0, 1)); fade = np.clip(1 - (y - Y) / trail, 0, 1); tr = np.clip(1 - np.abs(dx) / q, 0, 1) * (Y < y) * fade; o = p * (1 - tr[..., None] * .30) + warp(p, dx * 1.5, 0 * X) * tr[..., None] * .30 + 26 * (np.clip(1 - np.abs(dx + q * .5) / 1.2, 0, 1) * (tr > 0) * fade)[..., None]
    x = x0 + 1.6 * math.sin(y * .06 + x0); u, v = (X - x) / rad, (Y - y) / (rad * 1.25); v = np.where(v < 0, v * .72, v); q = np.hypot(u, v); m = np.clip((1 - q) * rad / 1.1 + .5, 0, 1)[..., None]; s = (.62 + .55 * np.clip(v * .6 + .45, 0, 1))[..., None]; hi = np.exp(-((u + .32) ** 2 + (v + .42) ** 2) / .05)[..., None] * 200; return o * (1 - m) + (warp(p, 5 * (X - x), 5 * (Y - y)) * s * (1 - .45 * np.clip(q, 0, 1) ** 4)[..., None] + hi) * m
def bolt():
    r = np.random.default_rng(11); o = Image.new("L", (Z * 3, Z * 3)); d = ImageDraw.Draw(o)
    def run(x, y, x1, y1, wd, k=16):
        q = [(x + (x1 - x) * s + (r.uniform(-7, 7) if 0 < s < 1 else 0), y + (y1 - y) * s) for s in np.linspace(0, 1, k)]
        for i in range(k - 1): d.line([(a * 3, c * 3) for a, c in q[i:i + 2]], fill=255, width=max(2, round(wd * 3 * (1 - .6 * i / k))))
        return q
    q = run(118, 20, 84, 212, 2.2); run(*q[5], 52, 120, 1.3, 9); run(*q[8], 150, 176, 1.2, 9); run(*q[11], 58, 196, 1, 6); return np.array(o.resize((Z, Z), Image.LANCZOS), float) / 255
FLASH = (0, 0, 0, 0, 0, 0, 0, 0, 1., .35, .85, .45, .18, .06, 0, 0, 0, 0, 0, 0)
RUNS = ((96, .35, 7.6), (236, .05, 7.2), (330, .55, 7), (180, .5, 8), (400, .0, 6), (52, .1, 5.2), (131, .62, 6.4), (205, .30, 5), (262, .85, 6.8), (286, .45, 4.6), (428, .7, 5.2), (158, .95, 4.4), (446, .2, 4.6))
def move(k, p, t):
    n = NAMES[k]; l = lum(p); S = math.sin(TAU * t); mix = lambda p, a, c: p * (1 - a[..., None]) + np.array(c, float) * a[..., None]
    if n == "sunny":   # clouds over the mountains, and the sea glitters
        m = bl(((p[..., 2] > p[..., 0] + 22) & (Y > 158)).astype(float), 2) * sm((Y - 156) / 10); p = water(flow(p, 52, -3, t, sm((150 - Y) / 25)), t, m, 150, 3.6, 13); r = np.random.default_rng(4); g = np.zeros((Z, Z))
        for _ in range(230): x, y, q = r.random() * Z, 162 + 190 * r.random() ** 1.3, r.random(); s_ = max(0, math.sin(TAU * (t * (1 + (q > .5)) + q * 9))) ** 4; g = np.maximum(g, s_ * np.exp(-((X - x) / (1.5 + 2.2 * q)) ** 2 - ((Y - y) / .8) ** 2))
        return mix(p, g * m * .9, (250, 252, 255))
    if n == "sunrise": p = flow(p, 40, -3, t, sm((205 - Y) / 30)); q = np.hypot(X - 90, Y - 150); th = np.arctan2(Y - 150, X - 90); r = (.5 + .5 * np.sin(th * 9 + S * .9)) * (.5 + .5 * np.sin(th * 14 - S * 1.1)); return mix(p, (.14 + .13 * S) * np.exp(-q / 110) + r * .34 * np.exp(-q / 170), (255, 232, 150))
    if n == "sunset": return flow(p, 44, -4, t, sm((195 - Y) / 30))
    if n == "cloudy": return flow(p, 30, -3, t, sm((165 - Y) / 30) * sm((230 - np.abs(X - 233) * .35 - Y) / 40))
    if n == "rain":
        o = mix(p, np.maximum(streaks(t, 170, 46, .62), .9 * streaks(t, 60, 70, .75, 9, 3)), (226, 240, 250))
        for x, y0, rad in RUNS: u = (t + y0) % 1; u += .055 * math.sin(TAU * 2 * u); o = runner(o, x, u * (Z + 190) - 20, rad, 120)
        return o
    if n == "storm":
        s = bl(((p[..., 2] > p[..., 0] - 6) & (Y < 330)).astype(float), 4); p = flow(p, 30, -3, t, s); fl = FLASH[round(t * N) % N]
        if fl: c = bolt(); p = p * (1 + 1.1 * fl * s[..., None]) + np.array([40, 48, 66.]) * fl * s[..., None]; p = mix(p, c * fl, (244, 246, 255)) + np.array([90, 110, 190.]) * np.clip(bl(c, 7) * 2.2, 0, 1)[..., None] * fl * s[..., None]
        return mix(p, streaks(t, 120, 42, .50, 5, 2, .22), (205, 222, 240))
    if n == "fog":
        a = 0
        for y, h, c, q, v in ((150, 34, .62, 1, 1), (215, 38, .55, -1, 1), (300, 48, .50, 1, 2)): a = 1 - (1 - a) * (1 - c * np.exp(-((Y - y - 8 * np.sin(X / Z * TAU * v + TAU * t * q + y)) / h) ** 2) * (.5 + .3 * np.sin(X / Z * TAU * v - TAU * t * q + y) + .2 * np.sin(X / Z * TAU * 3 - TAU * t * q * 2 + Y * .03)))
        return mix(p, a, (222, 224, 228))
    if n == "snow": return mix(flow(p, 24, -2, t, bl(((p[..., 2] > p[..., 0] + 14) & (Y < 165)).astype(float), 6)), flakes(t, 120), (250, 252, 255))
    if n == "clear-night":
        r = np.random.default_rng(6); s = np.clip((l - bl(l / 255, 4) * 255 - 14) / 40, 0, 1) * (Y < 262); ph = np.asarray(Image.fromarray(r.random((60, 60)).astype("float32")).resize((Z, Z), Image.BICUBIC)); o = p * (1 + s * (1.3 * np.sin(TAU * (2 * t + ph * 3))))[..., None]
        for _ in range(26): x, y, q = r.random() * Z, r.random() * 235, r.random(); k_ = (.5 + .5 * math.sin(TAU * (t * (1 + (q > .5)) + q * 7))) ** 2; d = np.hypot(X - x, Y - y); o = o + (255 * k_ * np.exp(-(d / (.8 + q * .8)) ** 2) + 90 * k_ * q * np.exp(-np.abs(X - x) / 3.5) * np.exp(-((Y - y) / .6) ** 2) + 90 * k_ * q * np.exp(-np.abs(Y - y) / 3.5) * np.exp(-((X - x) / .6) ** 2))[..., None]
        if .30 < t < .62: u = (t - .30) / .32; h, v = 120 + 190 * u, 42 + 62 * u; al = (X - h) * .951 + (Y - v) * .310; ac = -(X - h) * .310 + (Y - v) * .951; o = o + (np.exp(-(ac / 1.1) ** 2) * np.exp(np.minimum(al, 1) / 34) * (al < 1) * math.sin(math.pi * u) * 255)[..., None]
        return o
    for wd, h, y, k_, a_ in ((420, 95, 70, 1, .55), (330, 70, 135, 1, .42)):   # the moonlit clouds over the lake
        c = CLOUD().resize((wd, h), Image.LANCZOS); lay = Image.new("RGBA", (Z, Z)); lay.paste(c, (int(20 + .2 * (y > 100) * Z + 26 * S * k_), y - h // 2)); q = np.array(lay, float); a = (q[..., 3:] / 255 * a_) * sm((225 - Y) / 30)[..., None]; p = p * (1 - a) + q[..., :3] * np.array([.42, .55, .85]) * a
    return p
_c = None
def CLOUD():
    global _c
    if _c is None: _c = icons.cloud("night", .98, .5, .5, 1); _c = _c.crop(_c.getbbox())
    return _c
def loop(k):
    """The N moving pictures of a sky: the open part above the panels, clear where nothing moves. Returns the box they cover and the pictures (RGBA)."""
    a, raw, ph = small(still(k, photo(k))), small(np.array(photo(k), float)), small(graded(photo(k))); g = np.clip((ph + 2) / (raw + 2), 0, 1.6); pan = np.max([np.array(Image.fromarray((box(*p)[..., 0] * 255).astype("u1")).resize((Z, Z), Image.LANCZOS), float) for p in PANELS], 0) / 255; op = (1 - np.clip(bl(pan, 1.2) * 2.4, 0, 1)) * (np.hypot(X - 232.5, Y - 232.5) < 233) * ((1 - sm((Y - 180) / 26) * (X > 288)) * (Y < 208) if k else Y < 354)
    fr = [(a + (move(k, raw, i / N) - raw) * g * op[..., None]).clip(0, 255) for i in range(N)]; mv = np.max([np.abs(q - a).max(2) for q in fr], 0) > 4; mv = np.array(Image.fromarray((mv * 255).astype("u1")).filter(ImageFilter.MaxFilter(5))) > 0; ys, xs = np.where(mv); bx = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1); return bx, [Image.fromarray(np.dstack([q, mv * 255.]).astype("u1"), "RGBA").crop(bx) for q in fr]
