"""Akash, Block style: three contrast backgrounds under the time, each with its own way of showing the readings.

    python tools/akash/scene5.py     -> previews/akash5-block.png
"""
import math, random
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter
import scene as a, scene2 as b, scene3 as c, scene4 as s4
from scene import Pen, lay, mix, rgb, S, K, R, glow
from scene2 import C, N
from scene3 import text, item, sky, hilo, V
from scene4 import num, slant, SECOND, AN
KIND = "A"; INK = "#17110a"

def pattern(im, theme, col, al):
    p = Pen(); r = random.Random(5)
    if theme in ("christmas", "winter"):
        for x, y, q in ((60, 262, 26), (232, 236, 20), (410, 268, 30), (150, 330, 34), (322, 348, 30), (232, 410, 26), (70, 380, 20), (400, 392, 22)):
            for i in range(6):
                u, v = C(R(60 * i + 15)), N(R(60 * i + 15)); p.line([(x, y), (x + q * u, y + q * v)], 1.6)
                for d in (.5, .78):
                    for z in (-45, 45): e = R(60 * i + 15 + z); p.line([(x + q * d * u, y + q * d * v), (x + q * (d * u + .26 * C(e)), y + q * (d * v + .26 * N(e)))], 1.4)
    elif theme == "summer":
        for j in range(17): p.line([(x, 226 + j * 15 + 6 * N(x / 22 + j * 1.1)) for x in range(-4, 472, 4)], 1.8)
    else:
        for q, n in ((44, 10), (78, 16), (114, 22), (152, 28), (192, 34)):
            p.ring(233, 340, q, 1.4)
            for i in range(n): t = 2 * math.pi * i / n; w = math.pi / n; p.line([(233 + q * C(t - w), 340 + q * N(t - w)), (233 + (q + 24) * C(t), 340 + (q + 24) * N(t)), (233 + q * C(t + w), 340 + q * N(t + w))], 1.6)
    lay(im, p, col, al)
def backdrop(A, theme, dim):
    im = s4.backdrop(A, theme, dim); h = round(262 * K * c.Q); arr = np.array(im, float); H = S * K - h; g = "#0f5266" if theme == "summer" else b.T[theme][4]; two = SECOND.get(theme, "#ffb02e"); acc = b.T[theme][3]
    if dim: arr[h + (13 * K if theme == "diwali" else 0):] = 0; return Image.fromarray(arr.astype("uint8"))
    f = np.linspace(0, 1, H)[:, None]; hi, lo = (mix(g, "#000000", .1), mix(g, "#000000", .7)) if KIND != "B" else (mix(g, "#000000", .5), mix(g, "#000000", .82))
    low = Image.new("RGB", im.size); low.paste(Image.fromarray(np.repeat((np.array(rgb(hi), float) * (1 - f) + np.array(rgb(lo), float) * f)[:, None], S * K, 1).astype("uint8")), (0, h))
    if KIND == "A":
        for x, y, r, col, al in ((60, 300, 150, two, .42), (420, 260, 150, acc, .3), (330, 430, 140, two, .26), (120, 440, 110, acc, .2)): glow(low, x, y, r, col, al)
    elif KIND == "B":
        m = slant(Pen().box(-60, 180, 227, S + 10).im, .14); yy = np.linspace(0, 1, S * K)[:, None]; q = np.array(rgb(two), float) * (1 - .3 * yy); low.paste(Image.fromarray(np.repeat(q[:, None], S * K, 1).astype("uint8")), (0, 0), m)
        st = Pen(); [st.line([(x, 470), (x + 150, 200)], 3) for x in range(-160, 480, 11)]; lay(low, st, "#ffffff", .045)
    else: pattern(low, theme, mix(two, "#ffffff", .3), .2)
    low = np.array(low, float); edge = np.array(Image.fromarray(arr[h - 3 * K:h - 2 * K].mean(0, keepdims=True).astype("uint8")).filter(ImageFilter.GaussianBlur(9)), float)[0]; k = (30 if KIND != "B" else 12) * K; keep = arr[h:h + 14 * K].copy()
    for i in range(k): u = (1 - i / k) ** 2.2; low[h + i] = low[h + i] * (1 - u) + edge * u
    arr[h:] = low[h:]
    if theme == "diwali": z = np.array(A.im.resize((round(S * K * c.Q),) * 2, Image.LANCZOS), float)[h:h + 11 * K]; o = (S * K - z.shape[1]) // 2; t = arr[h:h + 11 * K, o:o + z.shape[1]]; m = (z.max(2) > 96)[..., None]; arr[h:h + 11 * K, o:o + z.shape[1]] = np.where(m, z, t)
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))
def panel(im, t, theme, dim, wx, temp, hi, lo, note):
    acc = b.T[theme][3]; two = SECOND.get(theme, "#ffb02e"); W = "#ffffff" if not dim else "#e4e6ec"
    if dim: acc, two = mix(acc, "#000000", .1), mix(two, "#000000", .1)
    I = (lambda k: V[k][1]) if not dim else (lambda k: "#9a9da6"); H, day, dt = f"{t:%H%M}", f"{t:%a}".upper(), f"{t:%d %b}".upper(); solid = KIND == "B" and not dim
    num(im, H[:2], [106, 176], 214, 112, AN, INK if solid else two, 70, dim, .14); num(im, H[2:], [282, 352], 214, 112, AN, W, 70, dim, .14)
    if not solid: lay(im, slant(Pen().box(227, 214, 230, 326 if KIND != "B" else 440).im, .14), W if KIND != "B" else two)
    def it(k, x, y, h, col=None): return item(im, k, V[k][0], x, y, h, col or I(k), col or W)
    if KIND == "B":
        d = INK if solid else None
        for k, x, y, h in (("shoe", 72, 340, 24), ("heart", 76, 375, 19), ("spo2", 138, 375, 19), ("flame", 102, 405, 21)): it(k, x, y, h, d)
        text(im, dt, text(im, day, 238, 340, 24, W) + 8, 340, 24, acc); sky(im, wx, 232, 367, 32, dim); text(im, f"{temp}°", 268, 373, 21, W); hilo(im, hi, lo, 318, 374, 19, W, dim); it("bolt", 230, 405, 20); it("uv", 314, 405, 20)
        if note: text(im, note, 219, 433, 10, acc, c.BC)
        return
    dx = 0 if KIND == "A" else 8
    text(im, dt, text(im, day, 68 + dx, 338, 20, W) + 8, 338, 20, acc); sky(im, wx, 202, 331, 34, dim); text(im, f"{temp}°", 241, 338, 20, W); hilo(im, hi, lo, 300 - dx, 338, 20, W, dim)
    if KIND == "A":
        for k, x, p in (("shoe", 84, .8), ("heart", 188, .45), ("bolt", 292, .67)):
            it(k, x, 370, 23); lay(im, Pen().line([(x, 401), (x + 90, 401)], 4 if not dim else 1.4), "#4a4d58" if not dim else "#3a3a3a"); lay(im, Pen().line([(x, 401), (x + 90 * p, 401)], 4 if not dim else 1.8), I(k))
        for k, x in (("flame", 126), ("spo2", 204), ("uv", 292)): it(k, x, 411, 17)
    else:
        for k, a0, a1, p in (("shoe", 172, 127, .8), ("bolt", 8, 53, .67)):
            q = [(a0 + (a1 - a0) * u) for u in np.linspace(0, 1, 40)]; q = q[::-1]; pt = [(233 + 211 * C(R(z)), 233 + 211 * N(R(z))) for z in q]
            lay(im, Pen().line(pt, 8 if not dim else 1.4), "#4a4d58" if not dim else "#3a3a3a"); lay(im, Pen().line(pt[:max(2, round(40 * p))], 8 if not dim else 2.4), I(k))
        for k, x in (("shoe", 108), ("heart", 204), ("bolt", 274)): it(k, x, 371, 23)
        for k, x in (("flame", 138), ("spo2", 204), ("uv", 280)): it(k, x, 405, 18)
    if note: text(im, note, 233, 435, 11, acc, c.BC, "c")
def finish(A, t, theme, dim, **k):
    im = backdrop(A, theme, dim); tx = Image.new("RGB", im.size); m = Image.new("RGB", im.size); panel(tx, t, theme, dim, **k)
    if KIND == "B" and not dim: panel(im, t, theme, dim, **k)                      # strong contrast already: straight onto the block
    else:
        al = np.clip(np.array(tx).max(2).astype(float) / (225 if not dim else 150), 0, 1); al = np.maximum(al, (np.array(tx).max(2) > 60) * 1.) if not dim else al
        sh = np.array(Image.fromarray((al * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(5)), float) / 255; g = np.array(im, float) * (1 - .55 * np.clip(sh * 1.5, 0, 1))[..., None]; im = Image.fromarray(np.clip(g * (1 - al)[..., None] + np.array(tx, float), 0, 255).astype("uint8"))
    a.rim(im, t, dim); return a.round_off(im)
def job(j):
    global KIND
    b.finish = finish; KIND, i, dim = j; n, th, t, k = b.E[i]; k = dict(k)
    if dim: t = t.replace(hour=21, minute=30); k["wx"] = 28
    return b.scene(th, t, dim=dim, **k)
if __name__ == "__main__":
    sh = [(s, i, d) for s in "ABC" for i, d in ((4, False), (1, False), (14, False), (4, True))]
    with Pool(4) as p: r = p.map(job, sh, 1)
    c.sheet(r, [f"{s} {n}: {w}" for s, n in zip("ABC", ("Glow", "Two-tone", "Pattern")) for w in ("Christmas", "summer", "Diwali", "dim")], 4, "akash5-block.png")
    print("dim lit %:", [round(float((np.array(q.convert("L")) > 40).sum()) / (math.pi * 233 ** 2) * 100, 1) for q in r[3::4]])
