"""Akash, fourth look: the scene fills the whole screen, four layouts in the spirit of the sports watches in the owner's photos.

    python tools/akash/scene4.py     -> previews/akash4-styles.png
"""
import math, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageChops, ImageFilter
import scene as a, scene2 as b, scene3 as c
from scene import Pen, lay, mix, rgb, S, K, mf
from scene3 import text, item, sky, hilo, V, Q
STYLE = "1"
OF, AN = "outfit-latin-700", "anton-latin-400"
SECOND = {"christmas": "#ff5a5a", "summer": "#ffb02e", "diwali": "#ffc53d", "winter": "#7fb0ff"}

def backdrop(A, theme, dim):
    """The scene on top; under it the same scene mirrored as in still water, ice or a polished floor. No line, no black half."""
    cut = 276 if theme == "diwali" else 262; src = A.im.crop((0, 0, S * K, cut * K)); w = round(S * K * Q); h = round(262 * K * Q)
    src = src.resize((w, round(cut * K * Q)), Image.LANCZOS); ed = np.array(src); side = (S * K - w) // 2 + 1
    if theme in ("tricolour", "holi", "gudi", "navratri", "dussehra", "rakhi"):
        n = 40 if theme == "holi" else 1; L, R = (np.median(e, 1, keepdims=True).astype("uint8") for e in (ed[:, 3:3 + n], ed[:, -3 - n:-3])); wide = np.concatenate([np.repeat(L, side, 1), ed, np.repeat(R, side, 1)], 1)
    else: wide = np.concatenate([ed[:, :side][:, ::-1], ed, ed[:, -side:][:, ::-1]], 1)
    o = (wide.shape[1] - S * K) // 2; wide = wide[:, o:o + S * K]; top = wide[:h]; H = S * K - h
    low = np.array(Image.fromarray(top[::-1]).resize((S * K, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2 if dim else 2.6)), float)
    yy, xx = np.mgrid[0:H, 0:S * K]; d = yy / H; sh = (np.sin(yy / (3.2 * K) + 5 * d) * (1.2 + 5 * d) * K + np.sin(yy / (1.3 * K)) * K * .8).astype(int); low = low[yy, np.clip(xx + sh, 0, S * K - 1)]
    g = np.array(rgb(b.T[theme][4]), float)
    if dim: low = low * (.3 - .16 * d)[..., None]
    else: low = (low * .62 + g * .3) * (.78 - .42 * d)[..., None]
    out = np.concatenate([top.astype(float), low]); k = 34 * K                      # soft shore, no hard edge
    if not dim:
        edge = np.array(Image.fromarray(out[h - 3 * K:h - 2 * K].mean(0, keepdims=True).astype("uint8")).filter(ImageFilter.GaussianBlur(9)), float)[0]
        for i in range(k): f = (1 - i / k) ** 2.2; out[h + i] = out[h + i] * (1 - f) + edge * f
    if theme == "diwali": z = wide[h:]; m = (z.max(2) > 96)[..., None]; out[h:h + len(z)] = np.where(m, z, out[h:h + len(z)])
    return Image.fromarray(np.clip(out, 0, 255).astype("uint8"))
def slant(m, k): return m.transform(m.size, Image.AFFINE, (1, k, -k * 260 * K, 0, 1, 0), Image.BICUBIC)
def num(im, s, xs, y, h, f, col, cw, dim, sl=0, col2=None, double=False):
    for x, ch in zip(xs, s):
        m = b.big(ch, x, y, h, f, cw); m = slant(m, sl) if sl else m
        if double:
            inner = m.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MinFilter(5 if dim else 7)); m = ImageChops.lighter(b.outline(m, 2.6 if dim else 4), b.outline(inner, 2.2 if dim else 3.2))
        elif dim: m = b.outline(m, 2)
        if col2:
            yy = np.interp(np.arange(S * K) / K, [y, y + h], [0, 1])[:, None]; q = np.array(rgb(col), float) * (1 - yy) + np.array(rgb(col2), float) * yy; im.paste(Image.fromarray(np.repeat(q[:, None], S * K, 1).astype("uint8")), (0, 0), m)
        else: lay(im, m, col)
def panel(im, t, theme, dim, wx, temp, hi, lo, note):
    acc = b.T[theme][3]; two = SECOND.get(theme, "#ffb02e"); W = "#ffffff" if not dim else "#e4e6ec"
    if dim: acc, two = mix(acc, "#000000", .1), mix(two, "#000000", .1)
    I = (lambda k: V[k][1]) if not dim else (lambda k: "#9a9da6"); H, day, dt = f"{t:%H%M}", f"{t:%a}".upper(), f"{t:%d %b}".upper()
    def right(x, ys, h):
        text(im, dt, text(im, day, x, ys[0], h, W, OF) + 7, ys[0], h, acc, OF); sky(im, wx, x - 2, ys[1] - 7, h + 14, dim); text(im, f"{temp}°", x + h + 18, ys[1], h, W, OF); hilo(im, hi, lo, x, ys[2], h - 2, W, dim)
    def left(ks, xs, ys, h): [item(im, k, V[k][0], x, y, h, I(k), W) for k, x, y in zip(ks, xs, ys)]
    if STYLE == "1":                                   # slash
        num(im, H[:2], [102, 174], 215, 88, OF, two, 70, dim); num(im, H[2:], [284, 356], 311, 88, OF, W, 70, dim)
        lay(im, Pen().line([(262, 214), (196, 400)], 2.6), two); right(272, (219, 249, 279), 18)
        left(("shoe", "heart", "spo2"), (70, 76, 86), (318, 347, 376), 19); left(("flame", "uv", "bolt"), (128, 206, 258), (412,) * 3, 17)
    elif STYLE == "2":                                 # neon
        num(im, H[:2], [112, 196], 213, 104, OF, acc, 82, dim, col2=two, double=True); num(im, H[2:], [266, 328], 326, 74, OF, W, 60, dim); right(256, (222, 254, 286), 18)
        lay(im, Pen().line([(224, 326), (208, 400)], 2.6), acc); left(("shoe", "heart", "spo2"), (74, 80, 90), (328, 355, 382), 18); left(("flame", "uv", "bolt"), (128, 206, 258), (412,) * 3, 17)
    elif STYLE == "3":                                 # block
        num(im, H[:2], [106, 176], 214, 112, AN, two, 70, dim, .14); num(im, H[2:], [282, 352], 214, 112, AN, W, 70, dim, .14); lay(im, slant(Pen().box(227, 214, 230, 326).im, .14), W)
        x = text(im, dt, text(im, day, 66, 340, 20, W) + 8, 340, 20, acc); sky(im, wx, 200, 333, 34, dim); text(im, f"{temp}°", 240, 340, 20, W); hilo(im, hi, lo, 302, 340, 20, W, dim)
        left(("shoe", "heart", "spo2"), (92, 206, 298), (373,) * 3, 22); left(("flame", "uv", "bolt"), (107, 204, 268), (405,) * 3, 21)
    else:                                              # clean
        num(im, H[:2], [86, 168], 217, 98, OF if not dim else "outfit-latin-200", W, 80, False); num(im, H[2:], [298, 380], 217, 98, OF if not dim else "outfit-latin-200", acc, 80, False); lay(im, Pen().dot(233, 247, 6 if not dim else 3.4).dot(233, 286, 6 if not dim else 3.4), W)
        text(im, dt, text(im, day, 54, 333, 15, W, OF) + 6, 333, 15, acc, OF); sky(im, wx, 202, 325, 31, dim); text(im, f"{temp}°", 238, 332, 17, W, OF); hilo(im, hi, lo, 298, 332, 17, W, dim)
        left(("shoe", "heart", "spo2"), (88, 208, 300), (366,) * 3, 21); left(("flame", "uv", "bolt"), (107, 204, 268), (401,) * 3, 21)
    if note: text(im, note, 233, 436, 11, acc, c.BC, "c")
def finish(A, t, theme, dim, **k):
    im = backdrop(A, theme, dim); tx = Image.new("RGB", im.size); panel(tx, t, theme, dim, **k); al = np.array(tx).max(2).astype(float); al = np.clip(al / (225 if not dim else 150), 0, 1)
    sh = np.array(Image.fromarray((al * 255).astype("uint8")).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(5 * K / 2)), float) / 255; g = np.array(im, float) * (1 - (.62 if not dim else .95) * np.clip(sh * 1.5, 0, 1))[..., None]
    im = Image.fromarray(np.clip(g * (1 - al)[..., None] + np.array(tx, float), 0, 255).astype("uint8")); a.rim(im, t, dim); return a.round_off(im)
def job(j):
    global STYLE
    b.finish = finish; STYLE, i, dim = j; n, th, t, k = b.E[i]; k = dict(k)
    if dim: t = t.replace(hour=21, minute=30); k["wx"] = 28
    return b.scene(th, t, dim=dim, **k)
if __name__ == "__main__":
    sh = [(s, i, d) for s in "1234" for i, d in ((4, False), (1, False), (14, False), (4, True))]
    with Pool(4) as p: r = p.map(job, sh, 1)
    c.sheet(r, [f"{s} {n}: {w}" for s, n in zip("1234", ("Slash", "Neon", "Block", "Clean")) for w in ("Christmas", "summer", "Diwali", "dim")], 4, "akash4-styles.png")
    print("dim lit %:", [round(float((np.array(q.convert("L")) > 40).sum()) / (math.pi * 233 ** 2) * 100, 1) for q in r[3::4]])
