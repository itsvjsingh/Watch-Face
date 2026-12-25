"""Akash, third look: a smaller scene, a much bigger time, one modern font. Three layouts to choose from.

    python tools/akash/scene3.py     -> previews/akash3-layouts.png, akash3-all.png, akash3-night.png
"""
import math
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
import scene as a, scene2 as b
from scene import Pen, lay, mix, rgb, S, K, mf, D
Q = .8                                                # the scene's size against the second look
BC = "barlow-condensed-latin-600"
LAYOUT = "A"

def text(im, s, x, y, h, c, f=BC, al="l"):
    if s.endswith("°"):                                # the font's own sign stands above the line and gets cut
        x = text(im, s[:-1], x, y, h, c, f, al); lay(im, Pen().ring(x + h * .24, y + h * .17, h * .15, h * .09), c); return x + h * .42
    m = mf.glyph(f, s, h, tail=.3 if "J" in s else 0); m = m.resize((round(m.width / mf.Q * K), round(m.height / mf.Q * K)), Image.LANCZOS); w = m.width / K
    im.paste(rgb(c), (round((x - {"l": 0, "c": w / 2, "r": w}[al]) * K), round(y * K)), m); return x + w
def digits(im, s, xs, y, h, f, c, cw):
    for x, ch in zip(xs, s): lay(im, b.big(ch, x, y, h, f, cw), c)
def item(im, k, v, x, y, h, c, white, gap=6):
    n = round(h * 1.05); im.paste(rgb(c), (round(x * K), round((y - (n - h) / 2) * K)), b.icons(k, n)); return text(im, v, x + n + gap, y, h, white)
def sky(im, wx, x, y, n, dim):
    w = mf.weather(wx, n, "#e6e9f2" if not dim else "#c4c8d2", "#ffc53d" if not dim else "#c4c8d2", "#6fc3ff" if not dim else "#c4c8d2", 1.6 if dim else 0).resize((n * K, n * K), Image.LANCZOS); im.paste(w, (round(x * K), round(y * K)), w)
def hilo(im, hi, lo, x, y, h, W, dim):
    u, d = ("#ff8a5c", "#6fc3ff") if not dim else ("#8a8d96",) * 2
    lay(im, Pen().poly([(x, y + h * .8), (x + 5, y + h * .25), (x + 10, y + h * .8)]), u); x = text(im, f"{hi}", x + 14, y, h, W) + 9
    lay(im, Pen().poly([(x, y + h * .25), (x + 10, y + h * .25), (x + 5, y + h * .8)]), d); return text(im, f"{lo}", x + 14, y, h, W)
V = dict(shoe=("8034", "#8dff9a"), heart=("72", "#ff5c6c"), spo2=("98%", "#5cc8ff"), flame=("650", "#ff9a3a"), uv=("3", "#ffd84a"), bolt=("67%", "#8dff9a"))

def finish(A, t, theme, dim, wx, temp, hi, lo, note):
    acc, gr = b.T[theme][3], b.T[theme][4]; cut = 276 if theme == "diwali" else 262; src = A.im.crop((0, 0, S * K, cut * K)); w, h = round(S * K * Q), round(262 * K * Q)
    src = src.resize((w, round(cut * K * Q)), Image.LANCZOS); side = (S * K - w) // 2 + 1
    if theme in ("tricolour", "holi", "gudi", "navratri", "dussehra", "rakhi"):      # no half figures at the edge: carry the last column on
        ed = np.array(src); n = 40 if theme == "holi" else 1; L, Rr = (np.median(e, 1, keepdims=True).astype("uint8") for e in (ed[:, 3:3 + n], ed[:, -3 - n:-3])); wide = np.concatenate([np.repeat(L, side, 1), ed, np.repeat(Rr, side, 1)], 1); keep = Image.fromarray(wide).crop((side - (S * K - w) // 2, 0, side - (S * K - w) // 2 + S * K, src.height))
    else: keep = None
    top = Image.new("RGB", (S * K, src.height)); fl = src.transpose(Image.FLIP_LEFT_RIGHT); top.paste(fl.crop((w - side, 0, w, src.height)), (0, 0)); top.paste(fl.crop((0, 0, side, src.height)), (S * K - side, 0)); top.paste(src, ((S * K - w) // 2, 0)); top = keep or top
    base = np.zeros((S * K, S * K, 3)); hz = h / K
    if not dim:
        yy = np.arange(S * K) / K; f = np.interp(yy, [hz, hz + 70], [0, 1])[:, None]; base[:] = (np.array(rgb(mix(gr, "#000000", .45)), float) * (1 - f) + np.array(rgb(mix(gr, "#000000", .88)), float) * f)[:, None]
    im = Image.fromarray(base.astype("uint8")); im.paste(top.crop((0, 0, S * K, h)), (0, 0))
    if theme == "diwali":                              # the diyas stand on the edge
        d = top.crop((0, h, S * K, src.height)); im.paste(d, (0, h), d.convert("L").point(lambda v: 255 if v > 88 else 0))
    if dim: lay(im, Pen().line([(0, hz), (466, hz)], .9), mix(acc, "#000000", .55))
    else: lay(im, Pen().box(0, hz - .6, 466, hz + .8), acc, .55)
    a.rim(im, t, dim); W, M = ("#ffffff", acc) if not dim else ("#e4e6ec", mix(acc, "#000000", .12)); I = (lambda k: V[k][1]) if not dim else (lambda k: "#8a8d96"); H, day, dt = f"{t:%H%M}", f"{t:%a}".upper(), f"{t:%d %b}".upper()
    if LAYOUT == "A":
        f = "outfit-latin-200" if dim else "outfit-latin-600"; xs = [87, 171, 295, 379] if 0 else [88, 170, 296, 378]
        digits(im, H, xs, 221, 96, f, W, 80) if 0 else (digits(im, H[:2], xs[:2], 221, 96, f, W, 80), digits(im, H[2:], xs[2:], 221, 96, f, M, 80))
        lay(im, Pen().dot(233, 250, 6 if not dim else 3.4).dot(233, 288, 6 if not dim else 3.4), W)
        x = text(im, day, 62, 332, 20, W) + 8; text(im, dt, x, 332, 20, M); sky(im, wx, 196, 325, 34, dim); text(im, f"{temp}°", 236, 332, 20, W); hilo(im, hi, lo, 300, 332, 20, W, dim)
        for k, x, y in (("shoe", 90, 366), ("heart", 206, 366), ("spo2", 298, 366), ("flame", 107, 401), ("uv", 204, 401), ("bolt", 268, 401)): item(im, k, V[k][0], x, y, 22, I(k), W)
        if note: text(im, note, 233, 434, 12, M, BC, "c")
    elif LAYOUT == "B":
        f = "saira-condensed-latin-300" if dim else "saira-condensed-latin-700"; digits(im, H[:2], [104, 170], 222, 90, f, W, 64); digits(im, H[2:], [104, 170], 322, 90, f, M, 64); lay(im, Pen().line([(217, 226), (217, 408)], 1), "#ffffff", .25)
        x = text(im, day, 232, 226, 23, W) + 8; text(im, dt, x, 226, 23, M); sky(im, wx, 230, 258, 34, dim); x = text(im, f"{temp}°", 268, 264, 23, W); hilo(im, hi, lo, 320, 265, 20, W, dim)
        for i, (k, q) in enumerate((("shoe", "heart"), ("flame", "spo2"), ("bolt", "uv"))): item(im, k, V[k][0], 232, 306 + 37 * i, 22, I(k), W); item(im, q, V[q][0], 326, 306 + 37 * i, 22, I(q), W)
        if note: text(im, note, 233, 429, 13, M, BC, "c")
    else:
        f = f"saira-semi-condensed-latin-{200 if dim else 300}"; digits(im, H[:2], [106, 172], 219, 78, f, W, 62); digits(im, H[2:], [294, 360], 219, 78, f, M, 62); lay(im, Pen().dot(233, 243, 4).dot(233, 273, 4), W)
        x = text(im, day, 74, 308, 18, W) + 7; text(im, dt, x, 308, 18, M); sky(im, wx, 200, 302, 30, dim); text(im, f"{temp}°", 236, 308, 18, W); hilo(im, hi, lo, 298, 308, 18, W, dim)
        for x, k, p in ((125, "shoe", .8), (233, "heart", .45), (341, "bolt", .67)):
            g = Pen(); g.arc(x, 374, 37, -225, 45, 5 if not dim else 1.6); lay(im, g, "#ffffff", .16 if not dim else .3); g = Pen(); g.arc(x, 374, 37, -225, -225 + 270 * p, 5 if not dim else 2.4); lay(im, g, I(k)); im.paste(rgb(I(k)), (round((x - 8) * K), 345 * K), b.icons(k, 16)); text(im, V[k][0], x, 367, 20, W, BC, "c")
        for k, x in (("flame", 124), ("spo2", 200), ("uv", 284)): item(im, k, V[k][0], x, 416, 17, I(k), W, 5)
        if note: text(im, note, 233, 441, 9, M, BC, "c")
    return a.round_off(im)
b.finish = finish
def job(j):
    global LAYOUT
    LAYOUT, i, dim, night = j; n, th, t, k = b.E[i]; k = dict(k)
    if night: t = t.replace(hour=21, minute=30) if th != "newyear" else t; k["wx"] = 10 if th == "monsoon" else 28
    return b.scene(th, t, dim=dim, **k)
def sheet(pics, names, cols, out):
    f = mf.font("jost-latin-700", 26 / mf.Q); m, d = mf.mask(S, S); d.ellipse((0, 0, S * 4 - 1, S * 4 - 1), fill=255); m = m.resize((S, S), Image.LANCZOS)
    sh = Image.new("RGB", (cols * 490 + 24, -(-len(pics) // cols) * 530 + 24), "#2b2d31"); d = ImageDraw.Draw(sh)
    for i, (im, n) in enumerate(zip(pics, names)): x, y = 24 + i % cols * 490, 24 + i // cols * 530; sh.paste(im, (x, y), m); d.text((x + 233, y + 474), n, font=f, fill="white", anchor="mt")
    sh.save(a.ROOT / "previews" / out)
if __name__ == "__main__":
    lay3 = [(l, i, dm, dm) for l in "ABC" for i, dm in ((4, False), (1, False), (4, True))]; al, ng = [("A", i, False, False) for i in range(15)], [("A", i, True, True) for i in range(15)]
    with Pool(4) as p: r = p.map(job, lay3 + al + ng, 1)
    nm = [e[0].split(",")[0] for e in b.E]
    sheet(r[:9], [f"{l}: {w}" for l in "ABC" for w in ("Christmas", "summer", "dim at night")], 3, "akash3-layouts.png"); sheet(r[9:24], nm, 3, "akash3-all.png"); sheet(r[24:], [n + ", night" for n in nm], 3, "akash3-night.png")
    print("night dim, lit %:", [round(float((np.array(q.convert("L")) > 40).sum()) / (math.pi * 233 ** 2) * 100, 1) for q in r[24:]])
