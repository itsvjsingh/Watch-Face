"""The seven landscapes: the still picture of each day, its dim version and its moving loop (N pictures, FPS a second)."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "akash"))
import scene2 as b
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = Path(__file__).resolve().parent; F = H.parent / "fonts"; M = 3; W = 466 * M; Z = 466; N = 20; FPS = 10; TAU = 2 * math.pi
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
OR, RED, CY, GR, VI = "#ff9f43", "#ff5d6c", "#5fc8f5", "#6fe3a1", "#a99bff"
ZONES = ("#5fd0f5", "#6fe3a1", "#ffd84d", "#ff9f43", "#ff5d6c")   # the heart: at rest, from 100, 120, 140 and 160 beats
STRIPS = ((300, OR, "shoe"), (331, GR, "pin"), (362, RED, "flame"), (393, VI, "sun"))
f = lambda z, n="saira-condensed-latin-700": ImageFont.truetype(str(next(F.glob(n + "-normal.woff*"))), round(z * M))
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
yy, xx = np.mgrid[0:W, 0:W] / M; rr = np.hypot(xx - 233, yy - 233); ang = np.degrees(np.arctan2(yy - 233, xx - 233)) % 360
Y, X = np.mgrid[0:Z, 0:Z].astype(float)
sm = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1))
bl = lambda m, r: np.array(Image.fromarray((m * 255).clip(0, 255).astype("u1")).filter(ImageFilter.GaussianBlur(r)), float) / 255
lum = lambda p: p @ np.array([.3, .59, .11])
small = lambda a: np.array(Image.fromarray(a.clip(0, 255).astype("u1")).resize((Z, Z), Image.LANCZOS), float)
def mask(draw): m = Image.new("L", (W, W)); draw(ImageDraw.Draw(m)); return np.array(m, float)[..., None] / 255
# ---------- the edge of the panel: it leans in, and swells round the time ----------
ex = 242 - .05 * (yy - 233) - 86 * np.exp(-(np.abs(yy - 233) / 52) ** 6); edge = np.clip((xx - ex) + .5, 0, 1)[..., None]
def segments(a0, a1, n, r0=222, th=6): t = (ang - a0) / (a1 - a0); s = (t * n) % 1; return np.clip(th / 2 + .5 - abs(rr - r0), 0, 1) * ((t >= 0) & (t <= 1)) * ((s > .12) & (s < .88)), t, np.floor(t * n)
STEPS, BATT = (292, 349, 16), (171, 111, 16)
def photo(day): o = np.zeros((W, W, 3)); q = np.array(Image.open(H / f"render/{DAYS[day].lower()}.jpg").convert("RGB"), float); o[:, :262 * M] = q; return o
def dimmed(a):
    """Only what catches the light stays: the same share of every photo, the rest is truly black (an OLED dot that is off)."""
    p = a[:, :262 * M]; l = lum(p); near = np.array(Image.fromarray(l.astype("u1")).filter(ImageFilter.GaussianBlur(22 * M)), float); k = (l - near) / 255 * 2.2 + (l - l.min()) / (np.ptp(l) + 1) * .55   # stands out from what is round it, or bright by itself
    lo, hi = np.percentile(k, (62, 99.3)); t = np.clip((k - lo) / (hi - lo), 0, 1) ** 1.25; c = np.clip(p * 1.55 - l[..., None] * .55, 0, None); c = c / np.maximum(c.max(2, keepdims=True), 1); o = np.zeros_like(a); o[:, :262 * M] = c * (t * 135)[..., None]; return o
def still(day, dim):
    """The day's picture with panel, strips, icons and empty gauges; also the bare photo as it is shown (for the movement)."""
    raw = photo(day); ph = 255 * (raw / 255) ** .78 if day == 1 else raw.copy()
    if dim: ph = dimmed(ph)
    ph = ph * (1 - .62 * np.clip((yy - 300) / 120, 0, 1))[..., None]; ph = ph * (1 - .45 * np.exp(-((yy - 240) / 42) ** 2 - ((xx - 80) / 90) ** 2))[..., None]
    g = np.clip((yy - 20) / 430, 0, 1)[..., None]; pan = hx("#1b242c") * (1 - g) + hx("#0c1115") * g if not dim else np.zeros(3); sh = np.clip(1 - (ex - xx) / 16, 0, 1)[..., None] * .55; a = ph * (1 - sh) * (1 - edge) + pan * edge
    ed = np.exp(-((xx - ex) / .9) ** 2)[..., None] * .5; a = a * (1 - ed) + hx("#8fa6b6") * ed * (.6 if dim else 1)
    if not dim: c = mask(lambda d: d.rounded_rectangle((164 * M, 186 * M, 470 * M, 280 * M), 44 * M, fill=255)); a = a * (1 - c) + (hx("#26323c") * (1 - g) + hx("#1b252d") * g) * c
    for y, c, _ in STRIPS: a = a + mask(lambda d: d.rounded_rectangle((250 * M, (y - 13) * M, 470 * M, (y + 13) * M), 13 * M, fill=255)) * np.clip(1 - (xx - 250) / 200, 0, 1)[..., None] * hx(c) * (.10 if dim else .30)
    for q in (STEPS, BATT): r = segments(*q)[0][..., None]; a = a * (1 - r) + hx("#1c2329" if dim else "#3a4650") * r
    im = Image.fromarray(a.clip(0, 255).astype("u1")); d = ImageDraw.Draw(im); gr = "#88949e" if dim else "#aebcc6"
    T = lambda x, y, t, z, c, an="mm": d.text((x * M, y * M), t, font=f(z), fill=c, anchor=an)
    I = lambda k, x, y, z, c: im.paste(Image.new("RGB", (z * M, z * M), c), (int((x - z / 2) * M), int((y - z / 2) * M)), b.icons(k, z).resize((z * M, z * M)))
    L = lambda x0, y0, x1, y1, c, w: d.line((x0 * M, y0 * M, x1 * M, y1 * M), fill=c, width=round(w * M))
    T(TIME[0], 233, ":", 84, "#ffffff"); L(262, 106, 396, 106, "#20282e" if dim else "#3a4954", 1)
    for x, c, e in ((268, RED, 1), (324, CY, -1)): d.polygon([((x - 5) * M, (126 + 4.2 * e) * M), ((x + 5) * M, (126 + 4.2 * e) * M), (x * M, (126 - 4.2 * e) * M)], fill=c)
    T(262, 151, "UV", 15, gr, "lm"); I("spo2", 326, 151, 17, CY); I("heart", 405, 122, 20, RED if dim else ZONES[0]); I("bolt", 150, 396, 20, GR)
    for y, c, k in STRIPS:
        d.ellipse((250 * M, (y - 13) * M, 276 * M, (y + 13) * M), fill=None if dim else c, outline=c, width=M); i = c if dim else "#0c1115"
        if k == "pin": d.ellipse((257.5 * M, (y - 8) * M, 268.5 * M, (y + 3) * M), fill=i); d.polygon([(258.5 * M, y * M), (267.5 * M, y * M), (263 * M, (y + 8.5) * M)], fill=i); d.ellipse((261 * M, (y - 4.5) * M, 265 * M, (y - .5) * M), fill="#000000" if dim else c)
        elif k == "sun": d.pieslice((256 * M, (y - 5) * M, 270 * M, (y + 9) * M), 180, 360, fill=i); L(254, y + 5, 272, y + 5, i, 1.6); [L(263 + 8.5 * math.cos(q), y + 2 - 8.5 * math.sin(q), 263 + 11 * math.cos(q), y + 2 - 11 * math.sin(q), i, 1.5) for q in (.5, 1.57, 2.64)]
        else: I(k, 263, y, 19, i)
    return np.array(im, float), raw, ph
def night(day):
    """The dim screen at night: the dimmed landscape, the colon, a heart and a bolt in grey, and the two empty lines at the edge."""
    ph = dimmed(photo(day)) * .85; ed = np.exp(-((xx - ex) / .9) ** 2)[..., None] * .26; a = ph * (1 - np.clip(1 - (ex - xx) / 16, 0, 1)[..., None] * .55) * (1 - edge); a = a * (1 - ed) + hx("#8fa6b6") * ed
    for q in (STEPS, BATT): r = segments(*q)[0][..., None]; a = a * (1 - r) + hx("#20272c") * r   # the heart line on the right, the battery line on the left
    im = Image.fromarray(a.clip(0, 255).astype("u1")); d = ImageDraw.Draw(im); d.text((TIME[0] * M, 233 * M), ":", font=f(84), fill=SOFT, anchor="mm")
    for k, x, y, z, c in (("heart", 405, 122, 20, GREY), ("bolt", 150, 396, 20, GREY)): im.paste(Image.new("RGB", (z * M, z * M), c), (int((x - z / 2) * M), int((y - z / 2) * M)), b.icons(k, z).resize((z * M, z * M)))
    return np.array(im, float)
GREY = "#8b949b"
SOFT = "#b6bdc3"                                # the time at night
TIME = [292]                                    # where the colon stands; build.py sets it
# ---------- movement ----------
def warp(p, dx, dy): x = np.clip(X - dx, 0, Z - 1.001); y = np.clip(Y - dy, 0, Z - 1.001); i, j = y.astype(int), x.astype(int); u, v = (y - i)[..., None], (x - j)[..., None]; return (p[i, j] * (1 - v) + p[i, j + 1] * v) * (1 - u) + (p[i + 1, j] * (1 - v) + p[i + 1, j + 1] * v) * u
def flow(p, vx, vy, t, m):
    """Endless drift: two copies half a loop apart, each faded out before it jumps back."""
    o = 0
    for k in (0, .5): s = (t + k) % 1; o = o + (.5 - .5 * math.cos(TAU * s)) * warp(p, vx * (s - .5) * m, vy * (s - .5) * m)
    return p * (1 - m[..., None]) + o * m[..., None]
def water(p, t, m, y0, amp=2.2, wave=9):
    """Ripples that grow towards the eye."""
    q = np.clip((Y - y0) / (Z - y0), 0, 1); k = np.log1p(q * 9) * wave; a = amp * (.25 + q) * m; dx = a * np.sin(TAU * (k * 1.7 - t) + X * .045) + a * .6 * np.sin(TAU * (k * 2.9 - 2 * t) - X * .08); dy = a * .55 * np.sin(TAU * (k * 2.3 - t) + X * .03); g = np.sin(TAU * (k * 3.1 - t) + X * .11 + 2 * np.sin(X * .05)) * np.sin(TAU * (k * 1.3 - t) - X * .07); return warp(p, dx, dy) * (1 + .17 * g * m)[..., None]
def mist(p, a, c): a = a[..., None]; return p * (1 - a) + np.array(c, float) * a
def move(day, p, t):
    l = lum(p)
    if day == 0: return flow(p, 46, -6, t, bl(((l > 122) & (Y < 205) & ~((np.abs(X - 120) < 75 * (Y - 85) / 110) & (Y > 88))).astype(float), 5))
    if day == 1: x = X / 262 * TAU; return mist(water(p, t, sm((Y - 318) / 14), 312, 2.6), np.exp(-((Y - 262 - 3 * np.sin(X * .03 + TAU * t)) / 17) ** 2) * (.5 + .28 * np.sin(x - TAU * t) + .22 * np.sin(x * 2 - TAU * t + 1.3 + Y * .05)) * .42, (214, 178, 162))
    if day == 2: m = bl(((l > 92) & (p[..., 2] > p[..., 0] - 8) & (Y > 268)).astype(float), 2.5) * sm((Y - 262) / 25); return flow(p, -5 * np.sin(Y * .05), 26, t, m) * (1 + .07 * np.sin(TAU * (Y * .03 - t)) * m)[..., None]
    if day == 3: return mist(flow(p, 42, -3, t, sm((205 - Y) / 30)), (np.exp(-((Y - 292) / 26) ** 2) + .8 * np.exp(-((Y - 352) / 22) ** 2)) * (.5 + .3 * np.sin(X / 262 * TAU - TAU * t + Y * .03) + .2 * np.sin(X / 131 * TAU + TAU * t)) * .40, (255, 214, 214))
    if day == 4: p = flow(p, 26, -4, t, bl(((Y < 160) & (l > 45)).astype(float), 6) * sm((165 - Y) / 25)); return water(p, t, bl(((p[..., 2] > p[..., 0] + 4) & (Y > 262)).astype(float), 2) * sm((Y - 258) / 10), 250, 3.)
    if day == 5: p = warp(p, 0 * X, (13 * (.5 - .5 * math.cos(TAU * t)) - 6) * sm((Y - 150) / 70) * sm((445 - Y) / 60)); p = flow(p, 3, 12, t, sm((Y - 60) / 60) * sm((290 - Y) / 70) * .8); return water(p, t, sm((300 - Y) / 60) * .6, -200, 2.4, 7)
    p = flow(p, 24, -3, t, bl(((Y < 165) & ~((np.abs(X - 188) < 36) & (Y > 70))).astype(float), 5)); p = water(p, t, bl(((Y > 188) & (Y < 262) & (p[..., 2] > p[..., 0] - 14) & (X < 172)).astype(float), 2), 180, 3., 14)
    q = np.hypot(X - 187, Y - 127); ray = np.exp(-((Y - 127) / (3 + .10 * np.abs(X - 187))) ** 2) * np.exp(-np.abs(X - 187) / 90) * .55; return mist(p, np.clip(np.exp(-(q / 9) ** 2) + np.exp(-q / 26) * .42 + ray, 0, 1) * (.12 + .88 * max(0, math.cos(TAU * t)) ** 3), (255, 240, 190))
RAIN_N = 16
def rain(heavy):
    """Falling rain over the photo, as clear pictures that repeat without a jump."""
    fr = []; clip = 1 - np.array(Image.fromarray((edge[..., 0] * 255).astype("u1")).resize((Z, Z), Image.LANCZOS), float)[:, :262] / 255
    for i in range(RAIN_N):
        r = np.random.default_rng(3); t = i / RAIN_N; im = Image.new("L", (Z * 2, Z * 2)); d = ImageDraw.Draw(im)
        for _ in range(230 if heavy else 120):
            q = r.random(); l = (62 if heavy else 44) * (.5 + q); y = ((r.random() + t * (2 + (q > .6))) % 1) * (Z + 2 * l) - l; x = r.random() * 360 - 10 - .13 * y; w = int(255 * (.72 if heavy else .62) * (.35 + .65 * q))
            for k in range(5): d.line(((x - .13 * l * k / 5) * 2, (y + l * k / 5) * 2, (x - .13 * l * (k + 1) / 5) * 2, (y + l * (k + 1) / 5) * 2), fill=int(w * (.3 + .7 * k / 4)), width=2 + (q > .75))
        a = np.array(im.resize((Z, Z), Image.LANCZOS), float)[:, :262] * clip; fr.append(Image.fromarray(np.dstack([np.full(a.shape + (3,), [222, 236, 248.]), a]).astype("u1"), "RGBA"))
    return fr
def glass(heavy):
    """Rain on the glass in front of the photo: a grey veil and round drops, dark above and bright below as real ones are."""
    r = np.random.default_rng(12); w, h = 262 * M, W; col = np.zeros((h, w, 3)) + [38, 50, 64.]; al = np.full((h, w), .26 if heavy else .18); y, x = np.mgrid[0:h, 0:w] / M; spots = []
    for _ in range(3000):
        q = 1.1 + 5.2 * r.random() ** 4; px, py = r.random() * 262, r.random() * Z
        if len(spots) < (170 if heavy else 120) and all(math.hypot(px - a, py - b_) > (q + c) * 1.5 for a, b_, c in spots) and not (abs(px - 84) < 72 and abs(py - 238) < 34): spots.append((px, py, q))
    for px, py, q in spots:
        i0, i1, j0, j1 = max(0, int((py - 2 * q) * M)), int((py + 2 * q) * M), max(0, int((px - 2 * q) * M)), int((px + 2 * q) * M); u, v = (x[i0:i1, j0:j1] - px) / q, (y[i0:i1, j0:j1] - py) / (q * 1.15); d = np.hypot(u, v); m = np.clip((1 - d) * q * 1.3 + .5, 0, 1)
        lo = sm(v * .75 + .35); c = np.array([18, 26, 36.]) * (1 - lo[..., None]) + np.array([226, 238, 248.]) * lo[..., None]; o = .62 * (1 - lo) * (.35 + .65 * d ** 2) + .58 * lo * (.25 + .75 * d ** 3); s = np.exp(-((u + .30) ** 2 + (v + .42) ** 2) / .035); c = c * (1 - s[..., None]) + 255 * s[..., None]; o = np.maximum(o, s * .95)
        col[i0:i1, j0:j1] = col[i0:i1, j0:j1] * (1 - m[..., None]) + c * m[..., None]; al[i0:i1, j0:j1] = al[i0:i1, j0:j1] * (1 - m) + np.clip(o, 0, 1) * m
    return Image.fromarray(np.dstack([col, al * (1 - edge[:, :w, 0]) * 255]).clip(0, 255).astype("u1"), "RGBA").resize((262, Z), Image.LANCZOS)
def loop(day):
    """The N pictures of a day: where the photo moves, clear everywhere else. Returns the box they cover and the pictures (RGBA)."""
    a, raw, ph = still(day, False); a, raw, ph = small(a), small(raw), small(ph); g = np.clip((ph + 2) / (raw + 2), 0, 1.6); d = np.abs(a - ph).max(2); op = np.clip((bl((d < 9).astype(float), 1.6) - .5) * 2, 0, 1) * sm((262 - X) / 6) * (np.hypot(X - 232.5, Y - 232.5) < 232)
    fr = [(a + (move(day, raw, i / N) - raw) * g * op[..., None]).clip(0, 255) for i in range(N)]; mv = np.max([np.abs(q - a).max(2) for q in fr], 0) > 4; mv = np.array(Image.fromarray((mv * 255).astype("u1")).filter(ImageFilter.MaxFilter(5))) > 0
    ys, xs = np.where(mv); bx = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1); return bx, [Image.fromarray(np.dstack([q, mv * 255.]).astype("u1"), "RGBA").crop(bx) for q in fr]
