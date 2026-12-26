"""Summit Day for the watch: writes faces/10-summit-day.

    python tools/climb/build.py [quick]      (needs numpy, pillow, imagequant, scipy; quick keeps the mountain pictures already made)
"""
import json, math, shutil, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import everest as ev, signs
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "week"))
import build as k, icons
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import distance_transform_edt as far
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "faces/10-summit-day"; k.IMG = IMG = OUT / "assets/trex3pro44"; W = ev.W; PHASES, LEVELS, N, FPS, M = 16, 100, 24, 8, 4; LAN = Image.LANCZOS; hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
F = ROOT / "tools/fonts"; big = lambda z: ImageFont.truetype(str(F / "saira-extra-condensed-latin-800-normal.woff2"), round(z)); mid = lambda z: ImageFont.truetype(str(F / "saira-condensed-latin-700-normal.woff2"), round(z * M)); save, clear = k.save, k.clear
SAND, ORANGE, DIM_MIN = "#a89c80", "#ffb04d", "#e08a30"
SKY_H, TOP, RX, RY, RW, RH = 270, 136, 204, 108, 248, 332   # how far the sky picture goes down, where the mountain picture starts, the box of the route
HX, MX, CELL, BASE, CAP, SX, SY = 63, 265, 69, 192, 119, 217, 88
WEEK = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"); D19 = 23; ln = lambda t, z: mid(z).getlength(t) / M; C_ = math.ceil(max(ln(str(i), D19) for i in range(10))); GAP = 5; tot = lambda w, m: ln(w, D19) + GAP + 2 * C_ + GAP + ln(m, D19); WW = math.ceil(max(ln(w, D19) for w in WEEK)) + 2
DATE = [[(lambda l: [round(l + ln(w, D19)) - WW, round(l + ln(w, D19) + GAP), round(l + ln(w, D19) + 2 * GAP + 2 * C_)])(233 - tot(w, m) / 2) for w in WEEK] for m in k.MONTH]   # x of weekday, day, month: every date in the middle
# ---------- the sun at home, as the face works it out ----------
def sun(day, h):
    D = math.pi / 180; d = (day - 1 + 9861) + (h - 5.5) / 24 - .5; m = (357.5291 + .98560028 * d) * D; l = m + (1.9148 * math.sin(m) + .02 * math.sin(2 * m)) * D + 102.9372 * D + math.pi; e = 23.44 * D; ra = math.atan2(math.sin(l) * math.cos(e), math.cos(l)); dc = math.asin(math.sin(e) * math.sin(l)); H = (280.16 + 360.9856235 * d + 73.1) * D - ra; la = 19.2 * D
    al = math.asin(math.sin(la) * math.sin(dc) + math.cos(la) * math.cos(dc) * math.cos(H)); az = math.atan2(-math.sin(H) * math.cos(dc), math.sin(dc) * math.cos(la) - math.cos(dc) * math.sin(la) * math.cos(H)); return al / D + .83 * (al < .2), math.degrees(az) % 360
HIGH = (-6, -4.5, -3, -1.5, 0, 1.5, 3.5, 6, 9, 13, 18, 24, 31, 39, 48, 58, 70, 84); PICS, JOBS = [[[], []] for _ in range(3)], []
for s, day in enumerate((355, 81, 172)):
    tr = [(h / 20, *sun(day, h / 20)) for h in range(480)]; noon = max(tr, key=lambda q: q[1])
    for half in (0, 1):
        T_ = [q for q in tr if (q[0] <= noon[0]) == (half == 0)]
        for e in [x for x in HIGH if x < noon[1] - 3] + ([round(noon[1], 1)] if half == 0 else []): q = min(T_, key=lambda q: abs(q[1] - e)); PICS[s][half].append([e, len(JOBS)]); JOBS.append((q[2], e, None))
        if half: PICS[s][1].append(PICS[s][0][-1])
MOONS = len(JOBS); JOBS += [(0, -30, .05), (0, -30, .5), (0, -30, 1.)]
GEO = None
def geo():
    global GEO
    if GEO is None: z = np.load("/tmp/summit-geo.npz"); GEO = z["t"], z["d"], z["h"]
    return GEO
half_ = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype("u1")).resize((466, 466), LAN)
def rim(): m = Image.new("L", (W * 2,) * 2); ImageDraw.Draw(m).ellipse((0, 0, W * 2 - 1, W * 2 - 1), fill=255); return np.array(m.resize((466, 466)), float)[..., None] / 255
def stars():
    g = np.random.default_rng(4); yy, xx = np.mgrid[0:466, 0:466]; o = np.zeros((466, 466))
    for _ in range(150): x, y, b = g.uniform(10, 456), g.uniform(8, 262), g.random() ** 3; o = np.maximum(o, (.22 + .78 * b) * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (.35 + .75 * b)))
    return o[..., None] * np.array([.86, .91, 1.])
def light(i):
    """One light: the sky, and the mountain cut out so that the time can stand between them."""
    az, el, moon = JOBS[i]; g = geo(); im = ev.scene(g, az, el, moon); hit = g[2]; yy = np.arange(W)[:, None, None] / W; f = (1 - np.clip((.30 - yy) / .3, 0, 1) * .45); sky = im * f; ink = im.copy()
    for _ in range(3): b = np.roll(ink, 1, 0); ink = np.where(hit[..., None], ink, np.roll(ink, -1, 0))   # the mountain's own colour just above its edge: no light seam
    ink = ink * (1 - np.clip((yy - .66) / .17, 0, 1) * .88); s = np.array(half_(sky), float); q = (max(0, 1 - max(0, el + 7) / 6) if moon is None else 1) * (1 - .45 * (moon or 0)); s = np.maximum(s, stars() * 235 * q) * rim()
    st = np.random.default_rng(1).random((466, 466, 1)) - .5; save(clear(Image.fromarray((s + st * 1.6).clip(0, 255).astype("u1")[:SKY_H]).convert("RGBA"), .5), f"sky/{i}")
    m = np.array(half_(ink), float); sh = Image.new("L", (466, 466)); ImageDraw.Draw(sh).rounded_rectangle((163, 306, 303, 371), 20, fill=165); m = m * (1 - np.array(sh.filter(ImageFilter.GaussianBlur(13)), float)[..., None] / 255) * rim(); a = np.array(Image.fromarray((hit * 255).astype("u1")).resize((466, 466), Image.BOX))
    a = np.where(np.arange(466)[:, None] > SKY_H - 2, 255, a); save(clear(Image.fromarray(np.dstack([m, a]).clip(0, 255).astype("u1")[TOP:], "RGBA"), .5), f"mountain/{i}")
def ridge(_):
    """Dim: black where the mountain is, and only its edges lit."""
    t, d, hit = geo(); l = np.log(np.where(np.isfinite(t), t, 60000.)); e = np.zeros((W, W)); e[:-1] = np.abs(np.diff(l, axis=0)); e[:, :-1] = np.maximum(e[:, :-1], np.abs(np.diff(l, axis=1))); r = hit.argmax(0); L = Image.new("L", (W, W)); ImageDraw.Draw(L).line([(x, int(r[x])) for x in range(W)], fill=255, width=4, joint="curve")
    m = np.maximum(np.array(L.filter(ImageFilter.GaussianBlur(.8)), float) / 255, np.clip((e - .035) * 14, 0, .55) * hit) * np.clip((.80 - np.arange(W)[:, None] / W) / .2, 0, 1); a = np.maximum(hit, m > .02); c = m[..., None] * np.array([128, 150, 176]); q = np.dstack([c, a * 255]).clip(0, 255).astype("u1"); im = np.array(Image.fromarray(q, "RGBA").resize((466, 466), LAN)); im[..., :3] = (im[..., :3] * rim()).astype("u1"); im[SKY_H:, :, 3] = 255; save(clear(Image.fromarray(im[TOP:], "RGBA"), 0), "ridge")
def route(j):
    i, l = j; Q, part, C = ROUTE; p = i / LEVELS; dim = l == "d"; n = int(np.argmax(part >= p - 1e-9)); done, todo = Q[:n + 1], Q[n + 1:]; o = Image.new("RGBA", (W, W), (0, 0, 0, 0)); s = Image.new("L", (W, W)); q = ImageDraw.Draw(s)
    for a, b in zip(done[:-1], done[1:]):
        if a[2] or b[2]: q.line((*a[:2], *b[:2]), fill=255, width=6)
    for blur, al in ((9, .35 if dim else .85), (.6, 1)): e = Image.new("RGBA", (W, W), (255, 140, 30, 0)); e.putalpha(s.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * al * (.9 if dim else 1)))); o.alpha_composite(e)
    d = ImageDraw.Draw(o)
    for x, y, v in todo[::7]:
        if v:
            if not dim: d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(20, 26, 36, 120))
            d.ellipse((x - 2.7, y - 2.7, x + 2.7, y + 2.7), fill=(120, 104, 80, 255) if dim else (255, 226, 180, 255))
    for name, x, y, f, m in C: d.ellipse((x - 8, y - 8, x + 8, y + 8), fill="#ff9a2e" if f <= p + 1e-6 else "#10151c", outline="#8a765a" if dim else "#ffe3bd", width=3)
    x, y = Q[n][:2]; e = Image.new("RGBA", (W, W), (255, 170, 60, 0)); h = Image.new("L", (W, W)); ImageDraw.Draw(h).ellipse((x - 20, y - 20, x + 20, y + 20), fill=230); e.putalpha(h.filter(ImageFilter.GaussianBlur(11))); o.alpha_composite(e); ImageDraw.Draw(o).ellipse((x - 9, y - 9, x + 9, y + 9), fill="#ffffff"); o = np.array(o.resize((466, 466), LAN)); o[..., 3] = (o[..., 3] * rim()[..., 0]).astype("u1"); save(clear(Image.fromarray(o[RY:RY + RH, RX:RX + RW], "RGBA"), 0), f"route_{l}/{i}")
    # how high that is, and the last camp passed
    al = np.interp(p, [max(0, c[3]) for c in C], [c[4] for c in C]); al = 8849 if i == LEVELS else al; name = [c[0] for c in C if c[3] <= p + 1e-6]; name = name[-1] + (" REACHED" if i == LEVELS else ""); im = Image.new("RGBA", (150 * M, 66 * M), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.text((75 * M, 9 * M), name, font=mid(19), fill=SAND if dim else ORANGE, anchor="mm"); d.text((75 * M, 41 * M), f"{round(al):,} m", font=mid(52), fill="#c9b78e" if dim else "#ffffff", anchor="mm"); save(im.resize((150, 66), LAN), f"high_{l}/{i}")
def glyph(i, z, cell, h, base):
    f = big(z * M); w = max(f.getlength(str(q)) for q in range(10)); m = Image.new("L", (math.ceil(w) + 8 * M, h * M)); ImageDraw.Draw(m).text((m.width / 2, base * M), str(i), font=f, fill=255, anchor="ms"); q = min(1, (cell - 3.2) * M / w); m = m.resize((round(m.width * q), m.height), LAN); c = Image.new("L", (cell * M, h * M)); c.paste(m, ((c.width - m.width) // 2, 0)); return c
def digits(_):
    z = 100 * CAP / -big(100 * M).getbbox("7", anchor="ls")[1] * M; h = CAP + 10; v = np.clip((np.arange(h * M) / M - 5) / CAP, 0, 1)[:, None, None]
    for i in range(10):
        g = glyph(i, z, CELL, h, CAP + 5); a = np.array(g, float) / 255; line = a * np.clip((3.6 - far(a > .5) / M) * M + .5, 0, 1)
        for n, al, c0, c1 in (("hour_n", a, "#ffffff", "#ffffff"), ("min_n", a, ORANGE, "#ff8a1f"), ("hour_d", line, "#eef2f5", "#eef2f5"), ("min_d", line, DIM_MIN, DIM_MIN)): save(Image.fromarray(np.dstack([np.broadcast_to(hx(c0) * (1 - v) + hx(c1) * v, a.shape + (3,)), al * 255]).astype("u1"), "RGBA").resize((CELL, h), LAN), f"{n}/{i}")
        s = glyph(i, 36, 16, 32, 28); c = Image.new("RGBA", s.size, "#ffd9a0"); c.putalpha(s); save(c.resize((16, 32), LAN), f"sec/{i}")
def word(t, z, c, w=None, an="mm"): f = mid(z); w = w or math.ceil(f.getlength(t) / M) + 1; h = round(z * 1.1); im = Image.new("RGBA", (w * M, h * M), tuple(int(v) for v in hx(c)) + (0,)); ImageDraw.Draw(im).text(({"m": w * M / 2, "l": 0, "r": w * M}[an[0]], h / 2 * M - f.getbbox("H", anchor="ls")[1] / 2), t, font=f, fill=c, anchor=an[0] + "s"); return im.resize((w, h), LAN)
def texts(l):
    dim = l == "d"; c = SAND if dim else "#ffffff"
    for z in (23, 20):
        cell = math.ceil(max(ln(str(i), z) for i in range(10)))
        for i in range(10): save(word(str(i), z, c, cell), f"n{z}_{l}/{i}")
        for n, t in (("none", "--"), ("neg", "-"), ("pct", "%"), ("colon", ":"), ("deg", "\u00b0")): save(word(t, z, c), f"n{z}_{l}/{n}")
    for i, t in enumerate(WEEK): save(word(t, D19, SAND if dim else ORANGE, WW, "rm"), f"week_{l}/{i}")
    for i, t in enumerate(k.MONTH): save(word(t, D19, c, 46, "lm"), f"month_{l}/{i}")
    for i in range(12): save(signs.draw("bottle", 28, "#ff6b6b" if i < 2 else "#ffb84d" if i < 4 else c, (i + 1) / 12), f"bottle_{l}/{i}")
    for n, q in (("heart", "#ff5d6c"), ("boot", ORANGE), ("drop", "#7fd6ff"), ("rise", ORANGE), ("set", ORANGE)): save(signs.draw(n, 28 if n in ("heart", "boot") else 24, SAND if dim else q), f"sign_{l}/{n}")
def weather(j): i, l, ph = j; im = icons.make(i, ((ph + .02) / PHASES) if ph is not None else .55).resize((40, 40), LAN); a = np.array(im, float); a[..., :3] *= 1 if l == "n" else .6; save(clear(Image.fromarray(a.astype("u1"), "RGBA")), f"weather_{l}/{i}" if ph is None else f"moon_{l}/{ph}_{i}")
def plume(_):
    """The wind that blows snow off the top: it comes round again without a jump."""
    w, h, L = 104, 44, 72; r = np.random.default_rng(9); yy, xx = np.mgrid[0:h, 0:w].astype(float); fr = []
    waves = [(int(r.integers(1, 7)), r.uniform(-.30, .30), r.uniform(0, 6.28), r.uniform(.5, 1)) for _ in range(26)]; tx, ty = w - 5, h - 9; dist = np.clip((tx - xx) / (tx), 0, 1)
    for n in range(N):
        u = xx + L * n / N; q = sum(a / kx ** .5 * np.sin(2 * math.pi * kx * u / L + ky * yy + p) for kx, ky, p, a in waves); q = 1 / (1 + np.exp(-q * .9)); c = ty - 15 * dist ** 1.1; wide = 1.6 + 8.5 * dist; o = np.exp(-((yy - c) / wide) ** 2) * (1 - dist) ** 1.1 * np.clip((tx - xx) / 4, 0, 1) * (.25 + .95 * q); fr.append(Image.fromarray(np.dstack([np.full((h, w, 3), (236, 242, 250)), (o * 205).clip(0, 255)]).astype("u1"), "RGBA"))
    for i, f in enumerate(fr): save(clear(f, 0), f"move/f_{i}")
    x, y = ROUTE[2][-1][1:3]; return round(x / 2) - tx, round(y / 2) - ty - 1
def run(j): return j[0](j[1])
if __name__ == "__main__":
    quick = "quick" in sys.argv; keep = IMG / "mountain"; old = {}
    if quick: old = {f"{d}/{f.name}": f.read_bytes() for d in ("sky", "mountain") for f in (IMG / d).glob("*.png")}
    g = ev.march(); np.savez("/tmp/summit-geo.npz", t=g[0], d=g[1], h=g[2]); ROUTE = ev.climb(g[0]); shutil.rmtree(OUT, ignore_errors=True); IMG.mkdir(parents=True); [((IMG / n).parent.mkdir(exist_ok=True), (IMG / n).write_bytes(b)) for n, b in old.items()]
    J = [(plume, 0), (ridge, 0), (digits, 0)] + [(texts, l) for l in "nd"] + [(route, (i, l)) for i in range(LEVELS + 1) for l in "nd"] + [(weather, (i, l, None)) for l in "nd" for i in range(26)] + [(weather, (i, l, p)) for l in "nd" for i in (26, 27, 28) for p in range(PHASES)] + ([] if quick else [(light, i) for i in range(len(JOBS))])
    with Pool(4) as q: R = q.map(run, J, 1)
    save(Image.new("RGBA", (8, 8), (0, 0, 0, 0)), "none"); src = ROOT / "faces/2-red-slash"; shutil.copy(src / "app.js", OUT); shutil.copytree(src / "shared", OUT / "shared"); d = json.loads((src / "app.json").read_text()); d["app"].update(appId=1048110, version=dict(code=2, name="1.0.1"), appName="Summit Day", description="Your steps climb Everest, in the light of the hour"); d["i18n"]["en-US"]["appName"] = "Summit Day"; (OUT / "app.json").write_text(json.dumps(d, indent=2) + "\n"); js = (Path(__file__).parent / "index.template.js").read_text()
    for a, v in (("@PICS", json.dumps(PICS)), ("@MOONS", MOONS), ("@DATE", json.dumps(DATE)), ("@PHASES", PHASES), ("@LEVELS", LEVELS), ("@TOP", TOP), ("@RX", RX), ("@RY", RY), ("@HX", HX), ("@MX", MX), ("@TY", BASE - CAP - 5), ("@SX", SX), ("@SY", SY), ("@AX", R[0][0]), ("@AY", R[0][1]), ("@FPS", FPS), ("@SIZE", N)): js = js.replace(a, str(v))
    (OUT / "watchface").mkdir(); (OUT / "watchface/index.js").write_text(js); fs = list(IMG.rglob("*.png")); print(len(fs), "pictures", sum(f.stat().st_size for f in fs) // 1024, "KB; lights", len(JOBS), "camps", [(c[0], round(c[3], 2)) for c in ROUTE[2]])
