"""Akash, the chosen look: Block numbers with a colon, each scene melting into its own pattern, a simpler dim screen.

    python tools/akash/scene6.py [gif]     -> previews/akash6-all.png, akash6-dim.png  or  akash6-day.gif
"""
import math, random, sys
from datetime import timedelta
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter
import scene as a, scene2 as b, scene3 as c, scene4 as s4, scene5 as s5
from scene import Pen, lay, mix, rgb, S, K, R, D
from scene2 import C, N
from scene3 import text, item, sky, hilo, V, Q
from scene4 import num, slant, SECOND, AN
SECOND.update(monsoon="#5fe0b0", autumn="#ffb35c", newyear="#ffd24a", sankranti="#ff8a3a", tricolour="#ff9933", holi="#ff4fa0", gudi="#ffb02e", rakhi="#ff6a9c", ganesh="#ffb02e", navratri="#ff5aa8", dussehra="#ff7a2a")
ACC = dict(sankranti="#5fe0c0", tricolour="#6fe08c", rakhi="#ffd24a", navratri="#ffd23f")

def pattern(im, theme, col, al):
    p = Pen(); r = random.Random(4)
    if theme in ("christmas", "winter", "summer"): return s5.pattern(im, theme, col, al)
    if theme == "monsoon":
        for x, y, q in ((80, 270, 46), (250, 300, 60), (400, 262, 44), (150, 390, 56), (340, 400, 60)):
            for k in (.3, .6, 1): p.line([(x + q * k * C(t), y + q * k * .42 * N(t)) for t in np.linspace(0, 6.29, 40)], 1.6)
    elif theme == "autumn":
        for j in range(17): p.line([(x, 226 + j * 15 + 3 * N(x / 34 + j)) for x in range(-4, 472, 4)], 1.5)
    elif theme == "newyear":
        for x, y, q in ((70, 280, 46), (236, 262, 40), (404, 290, 52), (150, 380, 50), (320, 390, 54)):
            for i in range(16): u, v = C(R(22.5 * i)), N(R(22.5 * i)); p.line([(x + q * .35 * u, y + q * .35 * v), (x + q * u, y + q * v)], 1.5)
    elif theme == "sankranti":
        for x, y, q, g in ((70, 276, 34, .3), (236, 262, 26, -.3), (404, 284, 36, .2), (150, 384, 34, -.2), (320, 388, 36, .35)):
            P = [(x + q * (u * C(g) - v * N(g)), y + q * (u * N(g) + v * C(g))) for u, v in ((0, -1), (.8, 0), (0, 1), (-.8, 0))]; p.line(P + P[:1], 1.7).line([P[0], P[2]], 1.4).line([P[1], P[3]], 1.4).line([P[2], (P[2][0] - 8, P[2][1] + 16), (P[2][0] + 6, P[2][1] + 28)], 1.4)
    elif theme == "tricolour":
        for q in (30, 150, 160): p.ring(233, 330, q, 1.8)
        for i in range(24): p.line([(233 + 30 * C(R(15 * i)), 330 + 30 * N(R(15 * i))), (233 + 150 * C(R(15 * i)), 330 + 150 * N(R(15 * i)))], 1.7)
    elif theme == "holi":
        for x, y, q, k in ((80, 290, 70, "#ff1f8a"), (240, 270, 60, "#ffd400"), (400, 300, 74, "#00c9a7"), (160, 400, 64, "#8a3ffc"), (320, 410, 64, "#ff6a00")):
            a.glow(im, x, y, q * 1.5, k, .3); m = Pen(); [m.dot(x + r.gauss(0, q * .6), y + r.gauss(0, q * .5), r.choice((1.2, 2, 3))) for _ in range(38)]; lay(im, m, k, .45)
        return
    else: return s5.pattern(im, theme, col, al)
    lay(im, p, col, al)
def backdrop(A, theme, dim, t):
    im = s4.backdrop(A, theme, dim); h = round(262 * K * Q); arr = np.array(im, float)
    if dim: arr[h + (13 * K if theme == "diwali" else 0):] = 0; return Image.fromarray(arr.astype("uint8"))
    # the ground colour comes from the sky of the hour, so top and bottom are one picture
    dk = b.sky_colors(t)[1]; sk = arr[70 * K:130 * K].reshape(-1, 3).mean(0); g = np.array(rgb("#0f5266" if theme == "summer" else b.T[theme][4]), float); g = g * .6 + sk * .4 * (.55 if dk < .5 else .9); H = S * K - h; f = np.linspace(0, 1, H)[:, None]
    low = Image.new("RGB", im.size); low.paste(Image.fromarray(np.repeat(np.clip(g * (.72 * (1 - f) + .2 * f), 0, 255)[:, None], S * K, 1).astype("uint8")), (0, h)); pattern(low, theme, mix(SECOND.get(theme, "#ffb02e"), "#ffffff", .35), .2); low = np.array(low, float)
    refl = arr[h:].copy(); u = (np.clip(1 - np.arange(H) / (70 * K), 0, 1) ** 1.3)[:, None, None]; low[h:] = low[h:] * (1 - .5 * u) + refl * .5 * u        # only a breath of the scene on the way down
    s0 = h - 26 * K; v = (np.linspace(0, 1, h - s0) ** 2)[:, None, None]; tone = low[h + 2 * K].mean(0); keep = arr[s0:h].copy(); arr[s0:h] = keep * (1 - .72 * v) + tone * .72 * v
    arr[h:] = low[h:]; e = arr[h - 1].copy(); n = 16 * K
    for i in range(n): w = (1 - i / n) ** 2; arr[h + i] = arr[h + i] * (1 - w) + e * w
    if theme == "diwali":
        z = np.array(A.im.resize((round(S * K * Q),) * 2, Image.LANCZOS), float); y0 = h - 10 * K; z = z[y0:h + 11 * K]; o = (S * K - z.shape[1]) // 2; q = arr[y0:h + 11 * K, o:o + z.shape[1]]; m = (z.max(2) > 110)[..., None]; arr[y0:h + 11 * K, o:o + z.shape[1]] = np.where(m, z, q)
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))
def panel(im, t, theme, dim, wx, temp, hi, lo, note):
    acc = ACC.get(theme, b.T[theme][3]); two = SECOND.get(theme, "#ffb02e"); W = "#ffffff" if not dim else "#e4e6ec"
    if dim: acc, two = mix(acc, "#000000", .1), mix(two, "#000000", .1)
    I = (lambda k: V[k][1]) if not dim else (lambda k: "#9a9da6"); H, day, dt = f"{t:%H%M}", f"{t:%a}".upper(), f"{t:%d %b}".upper()
    num(im, H[:2], [100, 170], 214, 112, AN, two, 70, dim, .14); num(im, H[2:], [288, 358], 214, 112, AN, W, 70, dim, .14)
    m = slant(Pen().box(221, 243, 237, 260).box(221, 285, 237, 302).im, .14); lay(im, m if not dim else b.outline(m, 2), W)
    def it(k, x, y, h): return item(im, k, V[k][0], x, y, h, I(k), W)
    if dim:                                             # at a glance: date, weather, steps, heart, battery
        text(im, dt, text(im, day, 82, 344, 24, W) + 8, 344, 24, acc); sky(im, wx, 246, 337, 38, dim); text(im, f"{temp}°", 292, 344, 24, W)
        for k, x in (("shoe", 98), ("heart", 196), ("bolt", 266)): it(k, x, 384, 23)
    else:
        text(im, dt, text(im, day, 76, 338, 20, W) + 8, 338, 20, acc); sky(im, wx, 202, 331, 34, dim); text(im, f"{temp}°", 241, 338, 20, W); hilo(im, hi, lo, 292, 338, 20, W, dim)
        for k, a0, a1, p in (("shoe", 172, 127, .8), ("bolt", 8, 53, .67)):
            pt = [(233 + 211 * C(R(z)), 233 + 211 * N(R(z))) for z in np.linspace(a1, a0, 40)]; lay(im, Pen().line(pt, 7), "#4a4d58"); lay(im, Pen().line(pt[:round(40 * p)], 7), I(k))
        for k, x in (("shoe", 108), ("heart", 204), ("bolt", 274)): it(k, x, 371, 23)
        for k, x in (("flame", 138), ("spo2", 204), ("uv", 280)): it(k, x, 405, 18)
    if note: text(im, note, 233, 435 if not dim else 428, 11 if not dim else 13, acc, c.BC, "c")
def finish(A, t, theme, dim, **k):
    im = backdrop(A, theme, dim, t); tx = Image.new("RGB", im.size); panel(tx, t, theme, dim, **k); x = np.array(tx, float); top = x.max(2)
    al = np.clip(top / (150 if dim else 225), 0, 1); al = al if dim else np.maximum(al, (top > 60) * 1.); sh = np.array(Image.fromarray((al * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(6)), float) / 255
    g = np.array(im, float) * (1 - .6 * np.clip(sh * 1.5, 0, 1))[..., None]; im = Image.fromarray(np.clip(g * (1 - al)[..., None] + x, 0, 255).astype("uint8")); a.rim(im, t, dim); return a.round_off(im)
def job(j):
    b.finish = finish; i, dim = j; n, th, t, k = b.E[i]; k = dict(k)
    if dim: t = t.replace(hour=21, minute=30) if th != "newyear" else t; k["wx"] = 10 if th == "monsoon" else 28
    return b.scene(th, t, dim=dim, **k)
NF = 60
def frame(i):
    b.finish = finish; t = D(2026, 12, 25, 0, 0) + timedelta(minutes=1440 / NF * i); hr = t.hour + t.minute / 60
    return b.scene("christmas", t, mv=i * .13, wx=3 if 7.1 < hr < 18.1 else 28, temp=round(25 + 6 * C((hr - 15) / 24 * 6.28)), hi=31, lo=18, note="MERRY CHRISTMAS").resize((360, 360), Image.LANCZOS)
if __name__ == "__main__":
    with Pool(4) as p:
        if "gif" in sys.argv:
            r = p.map(frame, range(NF), 2); r = [f.quantize(96, dither=Image.Dither.NONE) for f in r]; r[0].save(a.ROOT / "previews/akash6-day.gif", save_all=True, append_images=r[1:], duration=130, loop=0)
        else:
            r = p.map(job, [(i, d) for d in (False, True) for i in range(15)], 1); nm = [e[0] for e in b.E]; c.sheet(r[:15], nm, 3, "akash6-all.png"); c.sheet(r[15:], [n.split(",")[0] + ", dim" for n in nm], 3, "akash6-dim.png")
            print("dim lit %:", [round(float((np.array(q.convert("L")) > 40).sum()) / (math.pi * 233 ** 2) * 100, 1) for q in r[15:]])
