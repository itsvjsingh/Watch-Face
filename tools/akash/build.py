"""Akash for the watch: draws every picture and writes faces/5-akash.

    python tools/akash/build.py

Three scenes for now: Christmas (18-25 Dec), New Year (26 Dec - 1 Jan) and winter (every other day until the next ones are made).
Each scene has five skies (night, dawn, low sun, day, dusk). The sun and moon are separate pictures between sky and hills,
placed by the code on the watch (watchface/index.js, from tools/akash/index.template.js).
"""
import json, math, shutil, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter
import imagequant
import scene as a, scene2 as b, scene3 as c, scene7 as m
from scene import Pen, mix, rgb, S, K, R, mf
from scene2 import C, N
from scene7 import Z, noise, col, grad, ridge, layer, light, pines, mist
OUT = mf.ROOT / "faces" / "5-akash"; IMG = OUT / "assets" / "trex3pro44"
SKY_H, F0, F1 = 236, 56, 262                          # sky picture 0-236; hills 56-262; the rest below
THEMES = ("christmas", "newyear", "winter"); PHASES = ("night", "dawn", "low", "day", "dusk")
ACC = dict(christmas="#e9c891", newyear="#f3b7a4", winter="#a9c8f0")
GROUND = dict(christmas="#0b1730", newyear="#170f24", winter="#0c1828")
RING = (7 * 60 + 9, 18 * 60 + 14)                     # sunrise and sunset around these weeks
#            top        middle     horizon    haze       front      snow       far hills
P = dict(night=("#050a1c", "#13244a", "#3c5580", "#7088b4", "#0a1428", "#e6eefc", "#8ea6cc"), dawn=("#1c2450", "#75578a", "#e59a84", "#c79aa6", "#161a33", "#f5cdc4", "#9a8fb4"),
         low=("#3b6ea6", "#a9b3c4", "#ffcf94", "#e3bf9e", "#1a2a3a", "#ffe6c8", "#a7a9bd"), day=("#24609f", "#71a5cf", "#cfe2ee", "#b9d0e0", "#143038", "#ffffff", "#8aa4c0"),
         dusk=("#111740", "#533a74", "#cf6f72", "#9a6d8e", "#12142b", "#d9b6cc", "#84759f"))

def over(im, mask, color, al=1.0):
    q = (np.array(mask, float) / 255 * al)[..., None]; return im * (1 - q) + col(color) * q
def sky(theme, ph):
    p = P[ph]; rng = np.random.default_rng(8); im = grad([(0, p[0]), (110, p[1]), (205, p[2]), (260, p[2])])
    if theme == "newyear" and ph in ("night", "dusk"): im = grad([(0, "#07061a"), (110, "#1b1640" if ph == "night" else "#4a2f66"), (205, "#4a3566" if ph == "night" else "#c96f78"), (260, "#4a3566")])
    if ph in ("night", "dawn", "dusk"):
        q = Pen(); [q.dot(rng.uniform(0, 466), rng.uniform(0, 165), rng.uniform(.4, 1.05)) for _ in range(130)]; im += col("#dfe8ff") * (np.array(q.im, float)[..., None] / 255) * (.8 if ph == "night" else .28)
    if ph != "night" and theme != "newyear" or ph in ("low", "day"):                # thin high cloud
        n = noise(rng, Z, Z, 60 * K, 6, 3.4); yy = np.arange(Z)[:, None] / K; q = np.clip((n - .5) * 3.2, 0, 1) * np.clip(1 - abs(yy - 105) / 85, 0, 1) * .4; im = im * (1 - q[..., None]) + col(mix(p[2], "#ffffff", .35)) * q[..., None]
    return im
def snowcaps(im, rng, ys, p, k=.62):
    s = noise(rng, Z, Z, 9 * K, 5, .5); yy = np.arange(Z)[:, None] / K; d = yy - ys[None]; sl = np.convolve(np.gradient(ys), np.ones(9 * K) / (9 * K), "same"); sn = np.clip((s - .44 - d / 190 - .10 * np.sign(sl)[None]) * 7, 0, 1) * (d > 0) * (d < 80); return im * (1 - k * sn[..., None]) + col(p[5]) * k * sn[..., None]
def middle(x=None, a_=88, b_=165):
    """1 in the middle, 0 at the sides, where the sun and moon rise (left) and set (right): nothing tall may stand there."""
    x = np.arange(Z) / K if x is None else np.asarray(x, float); q = np.clip((233 - a_ + 5 - abs(x - 238)) / (b_ - a_), 0, 1); return q * q * (3 - 2 * q)
def low_ends(ys, floor, x0=None):
    """The ridge with its peak brought to the middle and its ends let down to the horizon."""
    if x0: ys = np.roll(ys, int(x0 * K) - int(np.argmin(ys)))
    return floor + (ys - floor) * middle() + 2.5 * np.sin(np.arange(Z) / K / 17) * (1 - middle())
def shift(pen, dx): pen.im = Image.fromarray(np.roll(np.array(pen.im), int(dx * K), 1)); return pen
def hills(theme, ph, im):
    """Everything in front of the sun and moon, painted over im. Same picture every time for the same scene."""
    p = P[ph]; haze, front = p[3], p[4]; T = lambda d: mix(front, haze, d); dark = ph in ("night", "dusk", "dawn"); ln = []
    if theme == "christmas":
        rng = np.random.default_rng(21); ys = [low_ends(ridge(rng, 196, 92, 1.4)[::-1], 203, 262), low_ends(ridge(rng, 212, 58)[::-1], 211)]
        im = layer(im, ys[0], p[6], T(.62), 60); im = snowcaps(im, rng, ys[0], p); im = mist(im, rng, 190, 16, haze, .75); im = layer(im, ys[1], T(.34), T(.22), 40)
        im = pines(im, rng, lambda x: ys[1][int(np.clip(x * K, 0, Z - 1))] + 8, 12, 22, 5, T(.2), line=ln); im = mist(im, rng, 208, 12, haze, .55)
        im = pines(im, rng, lambda x: 234 + 3 * N(x / 60) - 12 * float(middle(x)), 22, 44, 11, front, line=ln)
        wall = Pen().poly([(210, 192), (228, 176), (246, 192)]).box(213, 191, 243, 210).im; roof = Pen().poly([(207, 193), (228, 174), (249, 193), (245, 193), (228, 179), (211, 193)]).im; win = Pen().box(219, 195, 225, 203).box(231, 195, 237, 203).im
        im = over(im, wall, mix(front, "#3a2418", .45)); im = over(im, roof, p[5]); im = over(im, win, "#ffd98f" if dark else "#e9c98f")
        if dark: g = np.array(win.filter(ImageFilter.GaussianBlur(9 * K / 2)), float) / 255 * 1.5; im = im * (1 - g[..., None].clip(0, .7)) + col("#ff9c3c") * g[..., None].clip(0, .7)
        ln += [roof, win]
    elif theme == "newyear":
        rng = np.random.default_rng(33); ys = []
        for row, (base, lo, hi, d) in enumerate(((214, 22, 64, .55), (226, 26, 88, .16))):
            x = -6.; q = Pen(); w2 = Pen(); w3 = Pen()
            while x < 470:
                w = rng.uniform(13, 27); h = rng.uniform(lo, hi) * (1.35 if rng.random() < .14 else 1) * (.42 + .66 * float(middle(x + w / 2, 70, 190))); y = base - h; q.box(x, y, x + w, 300); kind = rng.integers(0, 6)
                if kind == 0: q.poly([(x, y), (x + w / 2, y - w * .7), (x + w, y)])
                elif kind == 1: q.box(x + w * .22, y - 6, x + w * .78, y); q.line([(x + w / 2, y - 6), (x + w / 2, y - 21)], .9)
                elif kind == 2: q.poly([(x, y), (x + w, y - 9), (x + w, y)])
                elif kind == 3: q.box(x + w * .15, y - 4, x + w * .85, y)
                for yy in np.arange(y + 4, base, 4.6):
                    for xx in np.arange(x + 2.4, x + w - 2.6, 3.7):
                        r = rng.random(); (w2 if r < .3 else w3 if r < .36 else Pen).box(xx, yy, xx + 1.5, yy + 2) if r < .36 else None
                x += w + rng.uniform(-.5, 2.5 if row else 0)
            im = over(im, q.im, T(d) if ph != "night" else mix("#0d0a1c", "#4a3a6a", d)); ln.append(q.im)
            if dark: im = over(im, w2.im, "#ffcf8a", (.85, .45)[1 - row] if ph != "dawn" else .4); im = over(im, w3.im, "#bcd6ff", .7 if row else .3); ln.append(w2.im)
            if not row: im = mist(im, rng, 204, 14, haze if ph != "night" else "#5a4478", .6)
    else:
        rng = np.random.default_rng(12); DX = -94; ys = [low_ends(ridge(rng, 176, 60, .8), 201), low_ends(ridge(rng, 196, 52, .8), 208)]; im = layer(im, ys[0], T(.8), T(.95), 55); im = mist(im, rng, 176, 14, haze, .7); im = layer(im, ys[1], T(.55), T(.8), 48); im = mist(im, rng, 194, 14, haze, .7)
        x = np.arange(Z) / K; edge = np.interp(x - DX, [94, 150, 205, 236, 262, 276, 392, 404, 425, 466, 500, 560], [262, 240, 206, 172, 150, 135, 133, 146, 172, 204, 236, 262]); r = np.random.default_rng(6); j = ridge(r, 0, 9, 1.6); hill = edge + j * np.clip(1 - np.exp(-abs(x - DX - 334) / 45), .12, 1) + 3
        im = layer(im, hill, T(.30), T(.52), 70); t = noise(rng, Z, Z, 14 * K, 6, .45); yy = np.arange(Z)[:, None] / K; d = yy - hill[None]; q = np.clip((t - .52) * 6, 0, 1) * (d > 1) * .35; im = im * (1 - q[..., None]) + col(T(.12)) * q[..., None]
        f = Pen().box(278, 118, 392, 140)                                         # the fort: worn walls, round bastions, a gate
        for xx in np.arange(278, 392, 6.2): f.box(xx, 114.6, xx + 3.6, 119)
        for xx, w, h in ((274, 15, 27), (322, 19, 33), (386, 15, 25)):
            f.poly([(xx - 1.6, 141), (xx, 139 - h), (xx + w, 139 - h), (xx + w + 1.6, 141)]); [f.box(z, 135 - h, z + 2.9, 140 - h) for z in np.arange(xx, xx + w - 1, 4.9)]
        f.box(344, 104, 366, 119).poly([(342, 105), (355, 97), (368, 105)]); shift(f, DX); im = over(im, f.im, T(.16)); sh = np.array(f.im, float) / 255 * np.clip((noise(rng, Z, Z, 5 * K, 4) - .45) * 5, 0, 1) * .3; im = im * (1 - sh[..., None]) + col(T(.42)) * sh[..., None]
        g = Pen().line([(331.5, 106), (331.5, 84)], .9).poly([(332, 84), (349, 88.5), (332, 93)]); shift(g, DX); im = over(im, g.im, mix("#e07a2a", front, .15 if not dark else .45)); wn = Pen().box(328.8, 116, 334.2, 124).box(299, 126, 301.6, 130.5).box(362, 109, 364.4, 113).box(349, 109, 351.4, 113); wn = shift(wn, DX).im
        im = over(im, wn, "#ffc46a" if dark else T(.02))
        if dark: gl = (np.array(wn.filter(ImageFilter.GaussianBlur(5 * K / 2)), float) / 255 * 1.6).clip(0, .6)[..., None]; im = im * (1 - gl) + col("#ff9130") * gl
        im = mist(im, rng, 206, 16, haze, .8); y3 = 226 - 10 * abs(x / 233 - 1) ** 2 + 4 * np.sin(x / 38); im = layer(im, y3, T(.05), front, 30); im = pines(im, rng, lambda v: y3[int(np.clip(v * K, 0, Z - 1))] + 6, 5, 17, 7, front, line=ln); ln = [f.im, g.im, wn]; ys = [ys[0], ys[1], hill]
    yy = np.arange(Z)[:, None, None] / K; f_ = np.clip((yy - 186) / 50, 0, 1); f_ = f_ * f_ * (3 - 2 * f_); return im * (1 - f_) + col(GROUND[theme]) * f_, ys, ln
def cut(im, y0, y1): return im[y0 * K:y1 * K]
def small(x): h, w = x.shape[:2]; return np.array(Image.fromarray(x.clip(0, 255).astype("uint8")).resize((w // K, h // K), Image.LANCZOS), float)
def opaque(x):
    """The watch keeps 5-6-5 bits: fine noise first, so a smooth sky shows no bands."""
    r = np.random.default_rng(2).random((*x.shape[:2], 1)) - .5; st = np.array([8, 4, 8.]); q = np.round((x + r * st) / st) * st; return Image.fromarray(np.minimum(q, np.array([248, 252, 248])).clip(0, 255).astype("uint8"))
def clear(x, colors=256): return imagequant.quantize_pil_image(Image.fromarray(x.clip(0, 255).astype("uint8"), "RGBA"), dithering_level=1.0, max_colors=colors, min_quality=0, max_quality=100)
def save(im, name): p = IMG / f"{name}.png"; p.parent.mkdir(parents=True, exist_ok=True); im.save(p); return f"{name}.png"
def rgba(color, al):
    out = np.zeros((*al.shape, 4)); out[..., :3] = col(color) if isinstance(color, str) else color; out[..., 3] = al; return out

def scene_job(j):
    th, ph = j; sk = sky(th, ph); save(opaque(small(cut(sk, 0, SKY_H))), f"sky/{th}_{ph}")
    k, ys, ln = hills(th, ph, np.zeros((Z, Z, 3))); w, _, _ = hills(th, ph, np.full((Z, Z, 3), 255.)); al = np.clip(1 - (w - k).mean(2) / 255, 0, 1); pre = small(np.concatenate([k], 2)[F0 * K:F1 * K]); A = small((al * 255)[F0 * K:F1 * K, :, None].repeat(3, 2))[..., 0]
    rgb_ = pre / np.maximum(A, 1)[..., None] * 255; A[A < 3] = 0; A[A > 251] = 255; save(clear(np.dstack([rgb_.clip(0, 255) * (A > 0)[..., None], A])), f"hills/{th}_{ph}")
    if ph == "night":
        yy = np.arange(Z)[:, None, None] / K; base = col(GROUND[th]) * (1 - np.clip((yy - 214) / 330, 0, .72)); base = np.repeat(base, Z, 1)          # under the numbers
        pat = Image.new("RGB", (Z, Z)); c_ = m.s6; c_.pattern(pat, th if th != "winter" else "autumn", ACC[th], .085); f = np.clip((yy - 214) / 40, 0, 1); base = base + np.array(pat, float) * f; low = small(cut(base, F1, S))
        k_ = small(cut(np.broadcast_to(col(GROUND[th]), (Z, Z, 3)), F1 - 2, F1))[0, 0]; n = 36; t = (np.arange(n) / n)[:, None, None]; low[:n] = k_ * (1 - t) + low[:n] * t; save(opaque(low), f"low/{th}")
        q = Image.new("RGBA", (Z, Z)); dim(q, th, ys, ln); d = np.array(q.crop((0, F0 * K, Z, 214 * K)).resize((S, 214 - F0), Image.LANCZOS), float); save(clear(d, 64), f"dim/{th}")
def dim(pic, th, ys, ln):
    """Line drawing; black under each line so the moon goes down behind it."""
    def put(mk, h, al=1.0): lay = Image.new("RGBA", pic.size, h); lay.putalpha(mk.point(lambda v: int(v * al)) if al < 1 else mk); pic.alpha_composite(lay)
    def rid(y, h): pts = [(x / K, y[x]) for x in range(0, Z, 2)]; put(Pen().poly(pts + [(466, 300), (0, 300)]).im, "#000000"); put(Pen().line(pts, 1.3).im, h)
    if th == "christmas":
        rid(ys[0], "#7186ab"); rid(ys[1], "#46597c"); put(ln[2], "#c3cde0"); put(ln[3], "#ffc56a")
    elif th == "newyear":
        put(ln[0], "#000000"); put(b.outline(ln[0], 1), "#4a4568"); put(ln[2], "#000000"); put(b.outline(ln[2], 1.1), "#8f7f9e"); put(ln[3], "#c79a5e", .75)
    else:
        rid(ys[0], "#44566f"); rid(ys[1], "#54698a"); rid(ys[2], "#7e98bd"); put(ln[0], "#000000"); put(b.outline(ln[0], 1.1), "#b7a078"); put(ln[1], "#d9803a"); put(ln[2], "#ffc56a")

# ---------- moon, sun ----------
def moons():
    r = 24; n = noise(np.random.default_rng(3), Z, Z, 13 * K, 5); yy, xx = np.mgrid[0:Z, 0:Z] / K; d = np.clip(np.hypot(xx - 100, yy - 100) / r, 0, 1); v = (.98 - .27 * np.clip((n - .46) * 3.4, 0, 1)) * (1 - .3 * d ** 4)
    for i in range(30):
        al = np.array(a.moon_mask(100, 100, r, (i + .001) / 30 if i else .004).im.filter(ImageFilter.GaussianBlur(1.1)), float); x = np.dstack([(col("#fbf6e6") * v[..., None]), al])[72 * K:128 * K, 72 * K:128 * K]
        im = Image.fromarray(x.clip(0, 255).astype("uint8"), "RGBA").resize((56, 56), Image.LANCZOS); q = np.array(im, float)
        for name, k, s in (("night", 1, 1), ("day", .5, 1), ("dim", 1, .55)): z = q.copy(); f = np.clip(24.5 - np.hypot(*(np.mgrid[0:56, 0:56] + .5 - 28)), 0, 1) * dict(night=.62, day=.10, dim=.5)[name] * 255; t = np.maximum(z[..., 3], f); w_ = (z[..., 3] / np.maximum(t, 1))[..., None]; z[..., :3] = z[..., :3] * w_ + col(dict(night='#26304e', day='#8fa9c6', dim='#20263a')[name]) / s * (1 - w_); z[..., 3] = t; z[..., :3] *= s; z[..., 3] *= k; save(clear(z, 128), f"moon_{name}/{i}")
    yy, xx = np.mgrid[0:220, 0:220] + .5; e = np.hypot(xx - 110, yy - 110)
    for i, k in enumerate((.25, .5, .8)): al = (.40 * np.exp(-(e / 62) ** 2 * 1.5) + .34 * np.exp(-(e / 36) ** 2)) * np.clip((108 - e) / 30, 0, 1) * k * 255; save(clear(rgba("#c9d6ff", al)), f"glow/{i}")
    for name, core, halo in (("high", "#fffdf2", "#fff0b8"), ("low", "#fff1cf", "#ffa24a")):
        al = (.55 * np.exp(-(e / 70) ** 2 * 1.6) + .5 * np.exp(-(e / 34) ** 2)) * np.clip((108 - e) / 30, 0, 1); disc = np.clip(23.5 - e, 0, 1); q = col(halo) * (1 - np.exp(-(e / 30) ** 4 * -0)[..., None] * 0); mixd = np.clip(1.5 - e / 30, 0, 1)[..., None]; z = np.zeros((220, 220, 4)); z[..., :3] = col(halo) * (1 - mixd) + col(core) * mixd; z[..., 3] = np.maximum(al.clip(0, .8), disc) * 255; save(clear(z), f"sun_{name}")
    p = Pen().ring(28, 28, 17, 1.6); save(paint_box(p.im, "#c99a52", 0, 0, 56, 56), "sun_dim")
def paint_box(mk, color, x, y, w, h):
    q = Image.new("RGBA", (w * K, h * K), color); q.putalpha(mk.crop((x * K, y * K, (x + w) * K, (y + h) * K))); return q.resize((w, h), Image.LANCZOS)

# ---------- movement ----------
def frames(kind, n, w, h, y0=0):
    rng = np.random.default_rng(17); out = []
    if kind == "snow":                                # each flake falls exactly one gap per round, so the loop has no jump
        fl = [(rng.uniform(4, w - 4), rng.uniform(0, 1), g, r, bl, al, rng.uniform(0, 6.3)) for cnt, g, r, bl, al in ((62, 58, .95, .7, .7), (26, 92, 1.7, 1.2, .8), (7, 150, 3.6, 4, .5)) for _ in range(cnt)]
        for i in range(n):
            tot = np.zeros((h * K, w * K))
            for r0 in (.95, 1.7, 3.6):
                p = Image.new("L", (w * K, h * K)); d = m.ImageDraw.Draw(p); bl = al = 0
                for x, f0, g, r, bl_, al_, ph in fl:
                    if r != r0: continue
                    bl, al = bl_, al_
                    for q in range(-1, int(h / g) + 2): y = (q + f0 + i / n) * g; xx = x + 3 * N(2 * math.pi * (i / n) + ph); d.ellipse([(xx - r) * K, (y - r) * K, (xx + r) * K, (y + r) * K], fill=255)
                tot = np.maximum(tot, np.array(p.filter(ImageFilter.GaussianBlur(bl)), float) * al)
            fade = np.clip((h - np.arange(h * K) / K) / 34, 0, 1)[:, None]; al = np.array(Image.fromarray((tot * fade).clip(0, 255).astype("uint8")).resize((w, h), Image.LANCZOS), float); out.append(rgba("#f4f7ff", al))
    elif kind == "fire":                              # five bursts, one after the other
        sh = [(112, 84, 62, "#ffd08a", 0), (330, 70, 70, "#f3a7a0", .22), (222, 58, 54, "#a9c4ff", .42), (70, 128, 44, "#e9b0ff", .6), (396, 120, 48, "#ffe0a8", .78)]; bursts = [(x, y, r, h_, t0, [(2 * math.pi * k / 46 + rng.normal(0, .06), rng.uniform(.72, 1.04)) for k in range(46)] + [(rng.uniform(0, 6.3), rng.uniform(.2, .6)) for _ in range(20)]) for x, y, r, h_, t0 in sh]
        for i in range(n):
            im = np.zeros((h, w, 3))
            for x, y, r, h_, t0, sp in bursts:
                u = ((i / n - t0) % 1) / .62
                if u > 1: continue
                p = Image.new("L", (w * K, h * K)); d = m.ImageDraw.Draw(p); pos = lambda q, an, v: ((x + r * v * (1 - (1 - q) ** 3) * C(an)) * K, (y + r * v * (1 - (1 - q) ** 3) * N(an) + 17 * q * q) * K)
                for an, v in sp:
                    pts = [pos(max(0, u - .26 * z / 6), an, v) for z in range(7)]
                    for z in range(6): d.line([pts[z], pts[z + 1]], fill=int(255 * (1 - z / 6) ** 1.4), width=max(1, round((1.5 - .7 * z / 6) * K)))
                    d.ellipse([pts[0][0] - 1.5 * K / 2, pts[0][1] - 1.5 * K / 2, pts[0][0] + 1.5 * K / 2, pts[0][1] + 1.5 * K / 2], fill=255)
                sharp = np.array(p.resize((w, h), Image.LANCZOS), float) / 255; gl = np.array(p.filter(ImageFilter.GaussianBlur(5)).resize((w, h)), float) / 255; f = np.clip((1 - u) * 1.9, 0, 1) * np.clip(u * 9, 0, 1); yy, xx = np.mgrid[0:h, 0:w]; fl = np.exp(-(np.hypot(xx - x, yy - y) / 24) ** 2) * max(0, 1 - u * 4)
                im += (col(h_) * (gl * 1.1 + fl * .8)[..., None] + (col(h_) * .45 + 140) * sharp[..., None]) * f
            al = im.max(2).clip(0, 255); out.append(np.dstack([(im / np.maximum(al, 1)[..., None] * 255).clip(0, 255), al]))
    elif kind == "torch":                             # the fort's lamps flicker
        yy, xx = np.mgrid[0:h, 0:w]; k = [.75 + .25 * N(2 * math.pi * i / n * 2 + 1) + .18 * N(2 * math.pi * i / n * 5) for i in range(n)]
        for i in range(n): al = sum(q * np.exp(-(np.hypot(xx - x, yy - y) / r) ** 2) for x, y, r, q in ((61.5, 50, 15, .75), (30.3, 58, 8, .5), (93, 41, 8, .5), (80, 41, 8, .45))) * k[i] * 200; out.append(rgba("#ffa040", al.clip(0, 255)))
    else:                                             # birds over the fort by day
        bs = [(20, 26, 1.0, 0), (42, 14, .8, .3), (60, 32, .9, .55), (84, 20, .7, .8), (100, 38, .75, .15)]
        for i in range(n):
            p = Image.new("L", (w * 4, h * 4)); d = m.ImageDraw.Draw(p)
            for x, y, s, ph in bs: fl = N(2 * math.pi * (i / n + ph)); y1 = y + 2 * C(2 * math.pi * (i / n + ph)); d.line([(4 * (x - 8 * s), 4 * (y1 - 4 * s * fl)), (4 * (x - 3.4 * s), 4 * (y1 - 2.4 * s * (fl * .5 + .4))), (4 * x, 4 * y1), (4 * (x + 3.4 * s), 4 * (y1 - 2.4 * s * (fl * .5 + .4))), (4 * (x + 8 * s), 4 * (y1 - 4 * s * fl))], fill=255, width=5, joint="curve")
            out.append(rgba("#1b2a3a", np.array(p.resize((w, h), Image.LANCZOS), float) * .85))
    for i, q in enumerate(out): save(clear(q, 64 if kind != "fire" else 160), f"move/{kind}/f_{i}")
def move_job(j): frames(*j)

# ---------- numbers and marks ----------
BC, AN = "barlow-condensed-latin-600", "anton-latin-400"
WEEK, MONTH = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"), ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
def word(s, h, color, w=None): return mf.paint(mf.glyph(BC, s, h, w, tail=.3 if "J" in s else 0), color)
def font_set(name, h, color):
    w = max(math.ceil((g[2] - g[0]) / mf.Q) for g in (mf.glyph(BC, str(i), h).getbbox() for i in range(10))) + 1
    for i in range(10): save(word(str(i), h, color, w), f"{name}/{i}")
    save(word("--", h, color), f"{name}/none"); save(word("-", h, color), f"{name}/neg"); save(word("%", h, color), f"{name}/pct"); p = Pen().ring(h * .24 + 1, h * .17 + 1, h * .15, h * .09); save(paint_box(p.im, color, 0, 0, round(h * .5), h + 2), f"{name}/deg")
def digit(ch, dimmed, color):
    q = m.s6.slant(b.big(ch, 100, 214, 112, AN, 70), .14); return paint_box(q, color, 54, 212, 92, 116)       # 92 wide on a 70 step
def theme_marks(th):
    acc = ACC[th]
    for lv, c1, c2, ic in (("n", acc, "#ffffff", acc), ("d", mix(acc, "#000000", .1), "#e4e6ec", "#9a9da6")):
        for i in range(10): save(digit(str(i), lv == "d", acc), f"{th}/hour_{lv}/{i}")
        h = 20 if lv == "n" else 24; font_set(f"{th}/date_{lv}", h, c1)
        for i, s in enumerate(MONTH): save(word(s, h, c1), f"{th}/month_{lv}/{i}")
    for k, s in (("shoe", 24), ("heart", 24), ("bolt", 24), ("flame", 19), ("spo2", 19), ("uv", 19)): q = Image.new("RGBA", (s * K, s * K), acc); q.putalpha(b.icons(k, s)); save(q.resize((s, s), Image.LANCZOS), f"{th}/icons/{k}")
    for k, a0, a1, x0 in (("steps", 172, 127, 0), ("battery", 8, 53, 346)):
        for i in range(10):
            pt = lambda z0, z1: [(233 + 211 * C(R(z)), 233 + 211 * N(R(z))) for z in np.linspace(z0, z1, 40)]; q = Image.new("RGBA", (Z, Z))
            for mk, cc in ((Pen().line(pt(a1, a0), 7).im, "#4a4d58"), (Pen().line(pt(a1, a1 + (a0 - a1) * (i + 1) / 10), 7).im, acc)): L = Image.new("RGBA", (Z, Z), cc); L.putalpha(mk); q.alpha_composite(L)
            save(q.crop((x0 * K, 256 * K, (x0 + 120) * K, 410 * K)).resize((120, 154), Image.LANCZOS), f"{th}/{k}/{i}")
    notes = [("MERRY CHRISTMAS" if i == 0 else f"{i} DAY{'S' * (i > 1)} TO CHRISTMAS") for i in range(8)] if th == "christmas" else [("HAPPY NEW YEAR" if i == 0 else f"{i} DAY{'S' * (i > 1)} TO NEW YEAR") for i in range(7)] if th == "newyear" else []
    for i, s in enumerate(notes): save(word(s, 11, acc), f"{th}/note_n/{i}"); save(word(s, 13, mix(acc, "#000000", .1)), f"{th}/note_d/{i}")
def common(_):
    moons()
    for lv, c2 in (("n", "#ffffff"), ("d", "#e4e6ec")):
        for i in range(10): save(digit(str(i), lv == "d", "#ffffff"), f"min_{lv}/{i}")
        q = m.s6.slant(Pen().box(221, 243, 237, 260).box(221, 285, 237, 302).im, .14); save(paint_box(q, c2, 210, 240, 36, 66), f"colon_{lv}"); h = 20 if lv == "n" else 24
        for i, s in enumerate(WEEK): save(word(s, h, c2), f"week_{lv}/{i}")
        for i in range(29): save(mf.weather(i, 34 if lv == "n" else 38, *("#c4c8d2",) * 3, 1.6), f"weather_{lv}/{i}")
        for s in ((21, 20, 18) if lv == "n" else (23, 24)): font_set(f"num{s}_{lv}", s, c2)
    for k in ("shoe", "heart", "bolt"): q = Image.new("RGBA", (24 * K, 24 * K), "#9a9da6"); q.putalpha(b.icons(k, 24)); save(q.resize((24, 24), Image.LANCZOS), f"icons_d/{k}")
    for n, p in (("up", [(1, 16), (6, 5), (11, 16)]), ("down", [(1, 5), (11, 5), (6, 16)])): save(paint_box(Pen().poly(p).im, "#8a8d96", 0, 0, 12, 20), n)
    q = Image.new("RGBA", (Z, Z)); an = lambda v: 90 + v / 4
    for x0, x1, h in ((0, RING[0], "#6473d0"), (RING[0], RING[1], "#e0b04a"), (RING[1], 1440, "#6473d0")): L = Image.new("RGBA", (Z, Z), h); L.putalpha(Pen().arc(233, 233, 230, an(x0) + .6, an(x1) - .6, 3.6).im.point(lambda v: int(v * .55))); q.alpha_composite(L)
    save(clear(np.array(q.resize((S, S), Image.LANCZOS), float), 64), "ring"); yy, xx = np.mgrid[0:28, 0:28] + .5; e = np.hypot(xx - 14, yy - 14); save(clear(rgba("#ffffff", np.maximum(np.clip(5 - e, 0, 1), .5 * np.exp(-(e / 7) ** 2)) * 255), 64), "now_n"); save(clear(rgba("#ffffff", np.clip(3.4 - e, 0, 1) * 255), 32), "now_d")
def run(j): f, x = j; f(x)
def write_app():
    src = mf.ROOT / "faces" / "2-red-slash"; shutil.copy(src / "app.js", OUT); shutil.copytree(src / "shared", OUT / "shared", dirs_exist_ok=True); d = json.loads((src / "app.json").read_text()); d["app"].update(appId=1048105, appName="Akash", description="A living sky: sun, moon, seasons and festivals"); d["app"]["version"] = {"code": 3, "name": "1.0.2"}; d["i18n"]["en-US"]["appName"] = "Akash"; (OUT / "app.json").write_text(json.dumps(d, indent=2) + "\n")
    (OUT / "watchface").mkdir(exist_ok=True); js = (mf.ROOT / "tools/akash/index.template.js").read_text(); at = {t: [[round(233 - Image.open(IMG / t / f"note_{l}/{i}.png").width / 2) for i in range(len(list((IMG / t / f"note_{l}").glob("*.png"))))] for l in "nd"] for t in THEMES if (IMG / t / "note_n").exists()}
    old = [l for l in js.splitlines() if l.startswith("const NOTE = {}")][0]; (OUT / "watchface/index.js").write_text(js.replace(old, "const NOTE = " + json.dumps(at)))
if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True); IMG.mkdir(parents=True)
    jobs = [(scene_job, (t, p)) for t in THEMES for p in PHASES] + [(move_job, j) for j in (("snow", 16, 466, 224), ("fire", 20, 466, 206), ("torch", 8, 120, 80), ("birds", 8, 116, 50))] + [(theme_marks, t) for t in THEMES] + [(common, 0)]
    with Pool(4) as p: p.map(run, jobs, 1)
    write_app(); import show                            # the thumbnail in the watch's list of faces: the real face on Christmas night
    pre = show.draw(show.run(["2026-12-25T21:45"])[0], frame=9)[0]; mk = Image.new("L", (S * 4, S * 4)); m.ImageDraw.Draw(mk).ellipse((0, 0, S * 4 - 1, S * 4 - 1), fill=255); pre.putalpha(mk.resize((S, S), Image.LANCZOS)); n = Image.open(mf.ROOT / "faces/2-red-slash/assets/trex3pro44/preview.png").size; save(clear(np.array(pre.resize(n, Image.LANCZOS), float)), "preview"); fs = list(IMG.rglob("*.png")); print(len(fs), "pictures", sum(f.stat().st_size for f in fs) // 1024, "KB")
