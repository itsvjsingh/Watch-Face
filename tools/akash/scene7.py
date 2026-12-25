"""Akash, grown-up look: light, mist and silhouettes instead of cartoons; one accent colour per scene.

    python tools/akash/scene7.py     -> previews/akash7-mature.png
"""
import math
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import scene as a, scene2 as b, scene3 as c, scene6 as s6
from scene import Pen, lay, mix, rgb, S, K, R, D
from scene2 import C, N
Z = S * K; HZ = 214
ACCENT = {"christmas": "#e9c891", "diwali": "#ffb35c", "holi": "#ff86b3", "monsoon": "#9fdcc4"}

def noise(rng, h, w, cell, oct=5, asp=1.0):
    out = np.zeros((h, w)); amp = 1; tot = 0
    for _ in range(oct):
        g = rng.random((max(2, int(h / cell) + 2), max(2, int(w / (cell * asp)) + 2))); out += amp * np.array(Image.fromarray((g * 255).astype("float32")).resize((w, h), Image.BICUBIC)) / 255; tot += amp; amp *= .52; cell = max(2, cell / 2)
    return out / tot
def col(h): return np.array(rgb(h), float)
def grad(stops):
    y = np.arange(Z) / K; return np.stack([np.interp(y, [s[0] for s in stops], [col(s[1])[i] for s in stops]) for i in range(3)], 1)[:, None].repeat(Z, 1)
def ridge(rng, base, high, rough=1.0):
    x = np.arange(Z) / Z; y = np.zeros(Z)
    for o in range(8): n = 3 * 2 ** o; p = rng.random(n + 3); y += np.interp(x * n + .5, np.arange(n + 3), p) * (.5 ** (o * (1.05 - .12 * rough))) * .5
    y = (y - y.min()) / (y.max() - y.min()); return base - high * y
def layer(im, ys, top, bot, depth=70):
    yy = np.arange(Z)[:, None] / K; m = np.clip((yy - ys[None]) * K, 0, 1); f = np.clip((yy - ys[None]) / depth, 0, 1); cc = col(top) * (1 - f[..., None]) + col(bot) * f[..., None]; return im * (1 - m[..., None]) + cc * m[..., None]
def light(im, x, y, r, c_, al):
    yy, xx = np.mgrid[0:Z, 0:Z] / K; d = np.hypot(xx - x, yy - y) / r; return im + col(c_) * (al * np.exp(-d * d * 2.4))[..., None]
def moon(im, rng, x, y, r, age, al=1.0, haze="#c9d6ff"):
    lit = (1 - C(2 * math.pi * age)) / 2; im = light(im, x, y, r * 5.5, haze, .26 * lit); im = light(im, x, y, r * 2.2, haze, .3 * lit); n = noise(rng, Z, Z, 13 * K, 5); m = np.array(a.moon_mask(x, y, r, age).im.filter(ImageFilter.GaussianBlur(1.2)), float) / 255
    yy, xx = np.mgrid[0:Z, 0:Z] / K; d = np.clip(np.hypot(xx - x, yy - y) / r, 0, 1); v = (.98 - .27 * np.clip((n - .46) * 3.4, 0, 1)) * (1 - .3 * d ** 4); return im * (1 - m[..., None] * al) + (col("#fbf6e6") * v[..., None]) * m[..., None] * al
def pines(im, rng, base, lo, hi, step, color, dens=1.0, line=None):
    m = Image.new("L", (Z, Z), 0); d = ImageDraw.Draw(m); x = -10.
    while x < 476:
        h = rng.uniform(lo, hi) * (1.25 if rng.random() < .18 else 1); y = base(x) + 3; w = h * rng.uniform(.15, .2); n = int(h / 2.6) + 4; L, Rr = [], []
        for i in range(n):
            u = i / n; ww = w * u ** .85
            for side, arr in ((-1, L), (1, Rr)): j = rng.uniform(.65, 1.15); arr += [((x + side * ww * j) * K, (y - h + h * u + h * .035) * K), ((x + side * ww * .42) * K, (y - h + h * (u + .45 / n)) * K)]
        d.polygon([(x * K, (y - h - 2) * K)] + Rr + [((x + 1) * K, (y + 60) * K), ((x - 1) * K, (y + 60) * K)] + L[::-1], fill=255); x += rng.uniform(.6, 1.4) * step / dens
    if line is not None: line.append(m)
    q = np.array(m.filter(ImageFilter.GaussianBlur(.6)), float)[..., None] / 255; return im * (1 - q) + col(color) * q
def mist(im, rng, y, h, c_, al):
    yy = np.arange(Z)[:, None] / K; n = noise(rng, Z, Z, 46 * K, 4, 3.2); m = np.exp(-((yy - y) / h) ** 2) * np.clip((n - .3) * 2.2, 0, 1) * al; return im * (1 - m[..., None]) + col(c_) * m[..., None]
def flakes(im, rng):
    for cnt, r, bl, al in ((170, .8, .5, .6), (70, 1.5, 1.2, .7), (16, 3.6, 4.2, .5)):
        p = Pen(); [p.dot(rng.uniform(0, 466), rng.uniform(0, 300) ** 1, r * rng.uniform(.7, 1.3)) for _ in range(cnt)]; m = np.array(p.im.filter(ImageFilter.GaussianBlur(bl * K / 2)), float)[..., None] / 255 * al; im = im * (1 - m) + col("#f4f7ff") * m
    return im
def diya(im, x, y, s, flame_only=False):
    yy, xx = np.mgrid[0:Z, 0:Z] / K; u, v = (xx - x) / s, (yy - y) / s
    if not flame_only:
        im = light(im, x, y - 14 * s, 95 * s, "#ff8a2a", .34); im = light(im, x, y - 14 * s, 34 * s, "#ffc36a", .5)
        bowl = np.clip((1 - np.hypot(u / 27, v / 15)) * 14 * s, 0, 1) * (v > -.2); sh = .3 + .7 * np.exp(-((u + 4) / 15) ** 2) * np.clip(1 - v / 17, 0, 1); im = im * (1 - bowl[..., None]) + (col("#b4582c") * sh[..., None]) * bowl[..., None]
        rim = np.clip((1 - np.hypot(u / 27, v / 4.6)) * 16 * s, 0, 1); im = im * (1 - rim[..., None]) + (col("#ffb868") * (.35 + .65 * np.exp(-(u / 12) ** 2))[..., None]) * rim[..., None]
        oil = np.clip((1 - np.hypot(u / 22, (v - .6) / 3)) * 12 * s, 0, 1); im = im * (1 - oil[..., None]) + (col("#7a3410") + col("#d98a30") * np.exp(-(u / 7) ** 2)[..., None]).clip(0, 255) * oil[..., None]
    t = (v + 2) / -30; w = np.where((t > 0) & (t < 1), 6.6 * np.sqrt(np.clip(t, 0, 1)) * (1 - np.clip(t, 0, 1)) ** .75 * 1.75, 1e-3); q = np.clip(1 - np.abs(u) / w, 0, 1) * ((t > 0) & (t < 1)); e = np.clip(q * 2.2, 0, 1); core = np.clip(q * 1.5, 0, 1) * np.clip(1 - np.abs(t - .34) / .5, 0, 1)
    fc = col("#ff8a1e") * (1 - core[..., None]) + col("#fff6d2") * core[..., None]; return im * (1 - e[..., None]) + fc * e[..., None]

def christmas(rng, t, dim, ln):
    im = grad([(0, "#050a1c"), (110, "#13244a"), (200, "#3c5580"), (260, "#3c5580")]); p = Pen(); [p.dot(rng.uniform(0, 466), rng.uniform(0, 150), rng.uniform(.4, 1)) for _ in range(120)]; im += col("#dfe8ff") * (np.array(p.im, float)[..., None] / 255) * .75
    im = moon(im, rng, 142, 84, 24, a.moon_age(t)); ys = [ridge(rng, 196, 92, 1.4), ridge(rng, 212, 58)]
    im = layer(im, ys[0], "#8ea6cc", "#50688f", 60); s = noise(rng, Z, Z, 9 * K, 5, .5); yy = np.arange(Z)[:, None] / K; d = yy - ys[0][None]; sl = np.gradient(ys[0]); sl = np.convolve(sl, np.ones(9 * K) / (9 * K), "same"); sn = np.clip((s - .44 - d / 190 + .10 * np.sign(sl)[None] * -1) * 7, 0, 1) * (d > 0) * (d < 80); im = im * (1 - .62 * sn[..., None]) + col("#e6eefc") * .62 * sn[..., None]
    im = mist(im, rng, 190, 16, "#7f98c2", .8); im = layer(im, ys[1], "#33496f", "#22355a", 40); im = pines(im, rng, lambda x: ys[1][int(np.clip(x * K, 0, Z - 1))] + 8, 12, 22, 5, "#1f3153", line=ln); im = mist(im, rng, 208, 12, "#6f88b4", .7)
    f = lambda x: 222 + 5 * N(x / 60) - 22 * abs(x / 233 - 1) ** 2; im = pines(im, rng, f, 24, 52, 11, "#0a1428", line=ln)
    q = Pen().poly([(210, 192), (228, 176), (246, 192)]).box(213, 191, 243, 210); im = im * (1 - np.array(q.im, float)[..., None] / 255) + col("#0c1220") * (np.array(q.im, float)[..., None] / 255); r = Pen().poly([(207, 193), (228, 174), (249, 193), (245, 193), (228, 179), (211, 193)]); im = im * (1 - np.array(r.im, float)[..., None] / 255) + col("#dfe8fa") * (np.array(r.im, float)[..., None] / 255)
    im = light(im, 228, 199, 38, "#ff9c3c", .55); w = Pen().box(219, 195, 225, 203).box(231, 195, 237, 203); im = im * (1 - np.array(w.im, float)[..., None] / 255) + col("#ffd98f") * (np.array(w.im, float)[..., None] / 255); ln += [r.im, w.im]
    return flakes(im, rng), ys, "#0b1730"
def monsoon(rng, t, dim, ln):
    im = grad([(0, "#1b262c"), (90, "#4d6268"), (190, "#a3b7b2"), (260, "#8fa6a0")]); n = noise(rng, Z, Z, 70 * K, 6, 2.4); yy = np.arange(Z)[:, None] / K; m = np.clip((n - .42) * 3.4, 0, 1) * np.clip(1 - yy / 135, 0, 1); im = im * (1 - .85 * m[..., None]) + col("#131c22") * .85 * m[..., None]; ys = []
    for i, (bs, hi, c1, c2) in enumerate(((178, 80, "#8aa39f", "#a4b8b2"), (196, 78, "#567672", "#86a29a"), (212, 70, "#2c4f49", "#5b7d73"), (232, 60, "#12302b", "#1c4038"))):
        y = ridge(rng, bs, hi, .8); y = y if i != 3 else y + 30 * np.exp(-((np.arange(Z) / K - 233) / 90) ** 2); ys.append(y); im = layer(im, y, c1, c2, 62); im = mist(im, rng, bs - 6, 15, "#c3d2cc", .75 - .12 * i) if i < 3 else im
    for x, w in ((118, 2.0), (330, 1.4)):
        y0 = ys[2][int(x * K)] + 3; p = Pen().poly([(x, y0), (x + w, y0), (x + w * 2.4, 216), (x - w * 1.4, 216)]); q = np.array(p.im.filter(ImageFilter.GaussianBlur(1.4)), float)[..., None] / 255 * .85; im = im * (1 - q) + col("#eef6f4") * q; ln.append(p.im)
    im = pines(im, rng, lambda x: ys[3][int(np.clip(x * K, 0, Z - 1))] + 7, 7, 16, 6, "#0b221e", line=ln)
    for cnt, l, w, al in ((330, 14, .7, .28), (60, 30, 1.2, .3)):
        p = Pen(); [p.line([(x, y), (x - l * .16, y + l)], w) for x, y in ((rng.uniform(0, 480), rng.uniform(-10, 270)) for _ in range(cnt))]; q = np.array(p.im, float)[..., None] / 255 * al; im = im * (1 - q) + col("#eaf4f4") * q
    return im, ys[1:], "#0b1f1c"
def diwali(rng, t, dim, ln):
    im = grad([(0, "#0a0510"), (120, "#1d0c1c"), (215, "#2e1418"), (260, "#1c0c10")]); yy, xx = np.mgrid[0:Z, 0:Z] / K
    for i in range(46):                                                                        # lights of the street, out of focus
        x, y = rng.uniform(0, 466), rng.triangular(26, 128, 176); r = rng.uniform(6, 17); d = np.hypot(xx - x, yy - y) / r; m = np.clip((1 - d) * r / 1.6, 0, 1) * (.55 + .45 * np.clip(d, 0, 1) ** 3) * rng.uniform(.10, .42); im += col(rng.choice(["#ffb04a", "#ff8a30", "#ffd48a", "#ff6a4a", "#d9608a"], p=[.4, .25, .2, .1, .05])) * m[..., None]
    fl = np.clip((yy - 176) / 40, 0, 1)[..., None]; im = im * (1 - .55 * fl) + col("#160a0c") * .55 * fl; pts = [(40, 182, .62), (136, 189, .92), (233, 193, 1.22), (330, 189, .92), (426, 182, .62)]
    for x, y, s in pts[:2] + pts[3:] + [pts[2]]: im = diya(im, x, y, s) if not dim else im
    ln.append(pts); return im, [], "#1f0d10"
def holi(rng, t, dim, ln):
    im = grad([(0, "#07060c"), (260, "#0d0912")]); yy, xx = np.mgrid[0:Z, 0:Z] / K; wx, wy = (noise(rng, Z, Z, 60 * K, 5) - .5) * 190, (noise(rng, Z, Z, 60 * K, 5) - .5) * 170
    for x, y, r, h in ((84, 150, 96, "#e8246f"), (196, 92, 88, "#f6a312"), (296, 116, 88, "#12a89a"), (392, 146, 92, "#7b3fe0"), (240, 176, 78, "#f0347c"), (150, 190, 60, "#f7c22b"), (340, 196, 62, "#ef5a24")):
        d = np.hypot(xx - x + wx, (yy - y + wy) * 1.05) / r; f = noise(rng, Z, Z, 26 * K, 6); m = np.clip(1.15 - d, 0, 1) ** 1.25 * np.clip((f - .27) * 2.6, 0, 1.15); sh = .45 + .95 * np.clip(f * 1.5 - .25, 0, 1); im = im * (1 - np.clip(m, 0, 1)[..., None]) + (col(h) * sh[..., None]).clip(0, 255) * np.clip(m, 0, 1)[..., None]
    for h in ("#ff5c97", "#ffc64a", "#3ad6c2", "#a77bff"):
        p = Pen(); [p.dot(rng.normal(233, 125), rng.normal(130, 52), abs(rng.normal(0, .8)) + .35) for _ in range(230)]; q = np.array(p.im, float)[..., None] / 255 * .85; im = im * (1 - q) + col(h) * q; k = Pen(); [k.dot(rng.normal(233, 120), rng.normal(118, 46), abs(rng.normal(0, .7)) + .6) for _ in range(75)]; ln.append((k.im, h))
    return im, [], "#130b16"
FN = dict(christmas=christmas, monsoon=monsoon, diwali=diwali, holi=holi)

def make(theme, t, dim, **kw):
    rng = np.random.default_rng({"christmas": 21, "monsoon": 5, "diwali": 9, "holi": 14}[theme]); ln = []; acc = ACCENT[theme]; im, ys, g = FN[theme](rng, t, dim, ln)
    if dim:
        out = np.zeros((Z, Z, 3))
        if theme in ("christmas", "monsoon"):
            if theme == "christmas": out = moon(out, np.random.default_rng(3), 142, 84, 24, a.moon_age(t), .62) * .8; yy, xx = np.mgrid[0:Z, 0:Z] / K; out[np.hypot(xx - 142, yy - 84) > 24.5] = 0
            pic = Image.fromarray(out.clip(0, 255).astype("uint8"))
            for y, h in zip(ys, ("#5f7394", "#46597c", "#3f6a60") if theme == "christmas" else ("#4f6f69", "#5d8a7e", "#7db3a2")): lay(pic, Pen().poly([(x / K, y[x]) for x in range(0, Z, 2)] + [(466, 300), (0, 300)]), "#000000"); lay(pic, Pen().line([(x / K, y[x]) for x in range(0, Z, 2)], 1.3), h)
            for m in ln[1:-2] if theme == "christmas" else []: lay(pic, m, "#000000"); lay(pic, b.outline(m, 1), "#4d6488" if theme == "christmas" else "#3d6a5e")
            for m, h in zip(ln[-2:] if theme == "christmas" else ln[:2], ("#aeb9cf", "#ffc56a") if theme == "christmas" else ("#b9d4cc",) * 2): lay(pic, m, h)
            if theme == "christmas": p = Pen(); [p.dot(rng.uniform(10, 456), rng.uniform(14, 200), rng.uniform(.6, 1.5)) for _ in range(46)]; lay(pic, p, "#c9d3e6")
        elif theme == "diwali":
            for x, y, s in ln[0]: out = diya(out, x, y, s, True); out = light(out, x, y - 14 * s, 26 * s, "#b85a18", .2)
            pic = Image.fromarray(out.clip(0, 255).astype("uint8"))
            for x, y, s in ln[0]: lay(pic, Pen().line([(x + 27 * s * C(R(q)), y + 15 * s * N(R(q))) for q in range(0, 181, 9)], 1.4), "#a8582c"); lay(pic, Pen().line([(x + 27 * s * C(R(q)), y + 4.6 * s * N(R(q))) for q in range(0, 361, 12)], 1.1), "#7d4424")
        else:
            pic = Image.fromarray(out.astype("uint8")); [lay(pic, m, h) for m, h in ln]
        z = np.array(pic); z[round(HZ + (6 if theme == "diwali" else 0)) * K + (12 * K if theme == "diwali" else 0):] = 0; pic = Image.fromarray(z)
    else:
        yy = np.arange(Z)[:, None, None] / K; f = np.clip((yy - 186) / 50, 0, 1) if theme != "diwali" else np.clip((yy - 212) / 34, 0, 1); f = f * f * (3 - 2 * f); base = col(g) * (1 - np.clip((yy - 214) / 330, 0, .72)); im = im * (1 - f) + base * f; pat = Image.fromarray(np.zeros((Z, Z, 3), "uint8"))
        s6.pattern(pat, "winter" if theme == "christmas" else "monsoon" if theme == "monsoon" else "diwali", acc, .085); im = im + np.array(pat, float) * f; im += np.random.default_rng(1).normal(0, 2.0, (Z, Z, 1)); pic = Image.fromarray(im.clip(0, 255).astype("uint8"))
    # one accent, quiet icons
    for k in list(c.V): c.V[k] = (c.V[k][0], acc)
    s6.SECOND[theme] = acc; s6.ACC[theme] = acc; s6.sky = lambda i, w, x, y, n, d: c.sky(i, w, x, y, n, True); s6.hilo = lambda i, h, l, x, y, n, W, d: c.hilo(i, h, l, x, y, n, W, True)
    tx = Image.new("RGB", pic.size); s6.panel(tx, t, theme, dim, **kw); x = np.array(tx, float); top = x.max(2); al = np.clip(top / (150 if dim else 225), 0, 1); al = al if dim else np.maximum(al, (top > 60) * 1.); sh = np.array(Image.fromarray((al * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(7)), float) / 255
    pic = Image.fromarray(np.clip(np.array(pic, float) * (1 - .6 * np.clip(sh * 1.5, 0, 1))[..., None] * (1 - al)[..., None] + x, 0, 255).astype("uint8")); ring = pic.copy(); a.rim(ring, t, dim); pic = Image.blend(pic, ring, .55 if not dim else 1); return a.round_off(pic)
J = [("christmas", D(2026, 12, 24, 21, 45), dict(wx=28, temp=20, hi=31, lo=18, note="1 DAY TO CHRISTMAS")), ("monsoon", D(2027, 7, 14, 16, 45), dict(wx=10, temp=26, hi=29, lo=24, note="")), ("diwali", D(2027, 10, 28, 19, 45), dict(wx=28, temp=26, hi=33, lo=22, note="1 DAY TO DIWALI")), ("holi", D(2027, 3, 22, 10, 40), dict(wx=3, temp=31, hi=34, lo=22, note="HAPPY HOLI"))]
def job(j): th, t, k = J[j % 4]; return make(th, t, j > 3, **k)
if __name__ == "__main__":
    with Pool(4) as p: r = p.map(job, range(8), 1)
    c.sheet(r, [n + e for e in ("", ", dim") for n in ("Christmas", "Monsoon", "Diwali", "Holi")], 4, "akash7-mature.png")
    print("dim lit %:", [round(float((np.array(q.convert("L")) > 40).sum()) / (math.pi * 233 ** 2) * 100, 1) for q in r[4:]])
