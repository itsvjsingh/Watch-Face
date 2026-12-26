"""Tide for the watch: writes faces/11-tide.

    python tools/tide/build.py [quick]      (needs numpy, pillow, imagequant, scipy; quick keeps the pictures of the sea already made)
"""
import json, math, shutil, sys
from multiprocessing import Pool
from pathlib import Path
import imagequant, numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import life, sea, signs, tide
sys.path.insert(0, str(HERE.parent / "week")); import build as k, icons
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
ROOT = HERE.parents[1]; OUT = ROOT / "faces/11-tide"; k.IMG = IMG = OUT / "assets/trex3pro44"; W = sea.W; LAN = Image.LANCZOS; save, clear = k.save, k.clear; M = 4; PHASES, N, FPS, SWAY, TICK, SEAS = 16, 24, 8, 24, 62, 24
F = ROOT / "tools/fonts"; info = lambda z: ImageFont.truetype(str(F / "sofia-sans-extra-condensed-latin-800-normal.woff2"), round(z)); BIG = ImageFont.truetype(str(F / "league-gothic-latin-wdth-normal.woff2"), 720); BIG.set_variation_by_axes([75])
WHITE, YEL, SAND, SEA = (255, 255, 255), (255, 212, 64), (176, 164, 134), (120, 225, 240)
# the big digits, in dots of 932: tops, height, width of a place; and in dots of the watch
CAP0, CAP, CW, GAP = 146, 506, 148, 92; HX, MX, DY, DH = 62, 256, 68, 262
STEP, Y0, LEVELS = 4, 100, 55                     # the water stands at Y0 + STEP * level, 0 the highest
DSTEP = 2                                         # in dim every second level
metres = lambda y: (632 - 2 * y) / 88
BAND, SKY, WATER = 110, 330, 375                  # the sky above the line and the water below it, in bands
ELS, HIGH, NIGHTS = (-6, -4, -2, -.5, 1, 3, 5.5, 9), (14, 22, 34, 50, 70), (.05, .5, .95)
def sun(day, h):
    D = math.pi / 180; d = (day - 1 + 9861) + (h - 5.5) / 24 - .5; m = (357.5291 + .98560028 * d) * D; l = m + (1.9148 * math.sin(m) + .02 * math.sin(2 * m)) * D + 102.9372 * D + math.pi; e = 23.44 * D; ra = math.atan2(math.sin(l) * math.cos(e), math.cos(l)); dc = math.asin(math.sin(e) * math.sin(l)); H = (280.16 + 360.9856235 * d + 73.1) * D - ra; la = 19.2 * D
    al = math.asin(math.sin(la) * math.sin(dc) + math.cos(la) * math.cos(dc) * math.cos(H)); az = math.atan2(-math.sin(H) * math.cos(dc), math.sin(dc) * math.cos(la) - math.cos(dc) * math.sin(la) * math.cos(H)); return al / D + .83 * (al < .2), math.degrees(az) % 360
SKIES = [(e, 95, None) for e in ELS] + [(e, 180, None) for e in HIGH]; PICS = []   # the view looks west: only the evening shows where the sun stands
for day in (355, 81, 172):
    tr = [(h / 20, *sun(day, h / 20)) for h in range(240, 480)]; at = lambda e: min(tr, key=lambda q: abs(q[1] - e))[2]; first = len(SKIES); SKIES += [(e, at(e), None) for e in ELS]
    PICS.append([[[e, i, i] for i, e in enumerate(ELS + HIGH)], [[e, first + i, i] for i, e in enumerate(ELS)] + [[e, len(ELS) + i, len(ELS) + i] for i, e in enumerate(HIGH)]])
NIGHT = len(SKIES); SKIES += [(-20, 272, m) for m in NIGHTS]; WATERS = [(e, None) for e in ELS + HIGH] + [(-20, m) for m in NIGHTS]; NWATER = len(ELS + HIGH)
FAR = [len(ELS) if len(ELS) <= i < len(ELS + HIGH) else i for i in range(len(SKIES))]   # under a high sun the sea looks the same
half = lambda a, box=None: Image.fromarray(np.clip(a, 0, 255).astype("u1")).resize((466, a.shape[0] // 2), LAN)
grain = np.random.default_rng(1).random((466, 466, 1)) - .5
def sky(i):
    el, az, moon = SKIES[i]; Y = 2 * SKY; up = sea.scene(Y, 3., az, el, moon)[0]; im = sea.aces(up * (.80 if el > 12 else 1)) * 255; g = np.array(half(im[:Y + 24]), float)
    if el < -2: # stars, more of them the darker it is
        r = np.random.default_rng(4); yy, xx = np.mgrid[0:g.shape[0], 0:466]; s = np.zeros(g.shape[:2])
        for _ in range(170): x, y, b = r.uniform(4, 462), r.uniform(0, 262), r.random() ** 3; s = np.maximum(s, (.2 + .8 * b) * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (.35 + .7 * b)))
        g = np.maximum(g, s[..., None] * np.array([205, 215, 235]) * (min(1, (-2 - el) / 4) if moon is None else 1 - .45 * moon))
    im = Image.fromarray((g + grain[:len(g)] * 1.6).clip(0, 255).astype("u1")).convert("RGBA"); a = np.array(im); e = np.clip(2 * SKY + sea.wave(np.arange(W)) + .5 - np.arange(2 * im.height)[:, None], 0, 1); a[..., 3] = np.array(half(np.repeat(e[..., None] * 255, 3, 2)))[..., 0]; im = clear(Image.fromarray(a, "RGBA"), .6)   # its lower side is the edge of the water
    for b in range(3): save(im.crop((0, b * BAND, 466, (b + 1) * BAND if b < 2 else im.height)), f"sky/{i}_{b}")
def crest(x, still, t):
    q = lambda c, s, p: 2 * math.pi * c * x / 466 - s * t + p; roll = 26 - 4.6 * np.sin(q(2.6, 1, 0) + .5 * np.sin(q(2.6, 1, .6))) - 2.6 * np.sin(q(4.7, 1, 2)) - 1.2 * np.sin(q(8.3, 2, 4)); return still - 1 - np.logaddexp(0, (still - 1 - roll) / 1.6) * 1.6
def waves(i, tint, rim):
    """The water rolling along the glass, in front of the time. Comes round again without a jump.
    The crests only rise over the still edge, where the digits change, so that edge never shows dry."""
    w, h = 466, 52; yy = np.mgrid[0:h, 0:w][0].astype(float); x = np.arange(w)
    still = 32 + sea.wave(x * 2.) / 2
    for n in range(N):
        t = 2 * math.pi * n / N; edge = crest(x, still, t); e = yy - edge
        body = np.clip(e + .5, 0, 1) * np.clip(still[None] + 2 - yy + .5, 0, 1) * .60    # the raised water, clear enough to read the time through
        steep = np.clip(.75 - np.gradient(edge) * 1.6, .35, 1.25); line = np.exp(-((e - .9) / 1.25) ** 2) * .85 * steep; sheen = np.exp(-((e - 5) / 3.2) ** 2) * (e > 0) * .22 * steep; shade = np.exp(-((e + 1.8) / 1.5) ** 2) * .22 * (e < 0)
        al = np.zeros((h, w)); col = np.zeros((h, w, 3))
        for q_, c in ((shade, np.zeros(3)), (body, tint * 1.12), (sheen, rim), (line, np.minimum(rim * 1.15, 255))): z = q_ + al * (1 - q_); col = (c * q_[..., None] + col * (al * (1 - q_))[..., None]) / np.maximum(z, 1e-4)[..., None]; al = z
        save(clear(Image.fromarray(np.dstack([col, al * 255]).clip(0, 255).astype("u1"), "RGBA"), 0), f"move/{i}/f_{n}")
def far(f):
    """The sea between the horizon and the glass, moving: one moment of it in every light."""
    sea.O = sea.ocean(t=sea.LOOP * f / SEAS); Y = 2 * SKY; a, b = Y - 64, Y + 14; t = 2 * math.pi * f / SEAS; x = np.arange(W) / 2; still = 32 + sea.wave(x * 2.) / 2
    # the swell of the edge goes on into the sea behind it, slanting away and getting lower towards the horizon
    row = np.arange(a, b)[:, None].astype(float); near = np.clip((row - (Y - 60)) / 60, 0, 1); lift = lambda q: 2 * np.clip(still - 1 - crest(x, still, t + q), 0, None); swell = np.zeros((b - a, W)); back = (Y - row[:, 0]) / 60 * 2.6
    for r_ in range(b - a): swell[r_] = lift(back[r_])
    move = swell * near ** 1.25; slope = np.gradient(swell, axis=1) * near; e = np.clip(Y + sea.wave(np.arange(W)) + .5 - np.arange(a, b)[:, None], 0, 1)
    for i, (el, az, moon) in enumerate(SKIES):
        if FAR[i] != i: continue
        raw = sea.scene(Y, 3., az, el, moon, rows=(a, b + 26)) * (.80 if el > 12 else 1); at = [np.arange(b - a)[:, None] + move, np.broadcast_to(np.arange(W), move.shape)]; im = np.stack([sea.map_coordinates(raw[..., c], at, order=1, mode="nearest") for c in range(3)], -1); im = sea.aces(im * np.clip(1 - 1.9 * slope, .55, 1.7)[..., None]) * 255; save(imagequant.quantize_pil_image(half(np.dstack([im, e * 255])), dithering_level=0, max_colors=24, min_quality=0, max_quality=100), f"far/{i}/f_{f}")
def water(i):
    """The water from the edge down; the sky, drawn over it, gives it its edge."""
    el, moon = WATERS[i]; Y = 40; un, line = sea.scene(Y, 3., 200, el, moon)[1:]; im = np.dstack([sea.aces(un) * 255, np.full((W, W), 255.)])[Y - 20:Y - 20 + 2 * WATER]; g = np.array(half(im), float); g[..., :3] += grain[:WATER] * 1.6; q = clear(Image.fromarray(g.clip(0, 255).astype("u1"), "RGBA"), .6)
    for b in range(3): save(q.crop((0, b * 125, 466, (b + 1) * 125)), f"water/{i}_{b}")
    # the bright rim where the water meets the glass, in front of the time
    day = np.clip((el + 7) / 14, 0, 1) if moon is None else 0; e = np.arange(-24, 40)[:, None] - sea.wave(np.arange(W))[None]; band = np.exp(-((e - 3) / 3.2) ** 2) * .70 + np.exp(-((e - 13) / 8) ** 2) * .16; sh = np.exp(-((e + 5) / 3.5) ** 2) * .30; c = np.array([.80, .97, 1.]) * (.35 + .65 * day) + np.array([.2, -.05, -.2]) * np.clip(1 - abs(el - 1) / 8, 0, 1) * (moon is None); al = 1 - (1 - band) * (1 - sh); rgb = c * (band / np.maximum(al, 1e-4))[..., None]
    save(clear(half(np.dstack([rgb * 255, al * 255 * .45])), 0), f"rim/{i}"); waves(i, np.array(half(im), float)[14:40, :, :3].mean((0, 1)), c * 255)
def fixed(_):
    y = np.arange(466)[:, None]; g = lambda a, n: save(Image.fromarray(np.dstack([np.zeros((len(a), 466, 3)), np.broadcast_to(a * 255, (len(a), 466))]).round().astype("u1"), "RGBA"), n)
    g(.42 * np.clip((95 - y[:96]) / 95, 0, 1), "head"); g(.80 * np.clip((y[294:] - 295) / 85, 0, 1), "foot"); save(Image.new("RGBA", (8, 8), (0, 0, 0, 0)), "none")
    e = np.arange(-24, 40)[:, None] - sea.wave(np.arange(W))[None]; v = np.exp(-(e / 2.6) ** 2) + .20 * np.exp(-np.clip(e, 0, None) / 12) * (e > 0) * np.clip((38 - np.arange(-24, 40)[:, None]) / 14, 0, 1); save(clear(half(np.dstack([np.broadcast_to(np.array([.42, .80, .92]) * 255, v.shape + (3,)), v.clip(0, 1) * 255])), 0), "rim/dim")
def animal(j): kind, light, f = j; save(imagequant.quantize_pil_image(Image.fromarray((life.picture(kind, light, f) * 255).round().astype("u1"), "RGBA"), dithering_level=.4, max_colors=96, min_quality=0, max_quality=100), f"life/{kind}_{light}/{f}")
def big(ch):
    m = Image.new("L", (600, 1000)); d = ImageDraw.Draw(m); d.text((300, 900), ch, font=BIG, fill=255, anchor="ms"); b = d.textbbox((300, 900), ch if ch == "1" else "0", font=BIG, anchor="ms"); z = BIG.getbbox("0", anchor="ms"); w = round((CW - 22) * (b[2] - b[0]) / (z[2] - z[0])) if ch == "1" else CW - 22; g = m.crop((b[0], 900 + z[1], b[2], 900 + z[3])).resize((w, CAP), LAN); c = Image.new("L", (CW, 2 * DH)); c.paste(g, ((CW - w) // 2, CAP0 - 2 * DY)); return np.array(c, float) / 255
def digits(j):
    """One digit at every height of the water: what stands in the air; in dim the outline above and below."""
    n, who, dim = j; m = big(str(n)); xs = np.arange(CW); yy = np.arange(2 * DH)[:, None] + 2 * DY; x0 = 2 * (HX if who == "hour" else MX); full = xs + x0; ring = np.array(ImageChops.subtract(Image.fromarray((m * 255).astype("u1")), Image.fromarray((m * 255).astype("u1")).filter(ImageFilter.MinFilter(11))), float) / 255
    for lv in range(0, LEVELS, DSTEP if dim else 1):
        dy = yy - (2 * (Y0 + STEP * lv) + sea.wave(full, 0) + 6. * np.sin((x0 + CW) / 118 + 1.2))[None]; s = np.clip(dy + .5, 0, 1); a, b = ((238, 242, 245), (84, 158, 188)) if who == "hour" else ((226, 184, 52), (156, 140, 58))
        if dim: al = ring * (1 - np.exp(-(dy / 7) ** 2)); c = np.array(a) * (1 - s[..., None]) + np.array(b) * s[..., None]
        else: al = m * (1 - s); c = np.broadcast_to(np.array(WHITE if who == "hour" else YEL), m.shape + (3,))
        im = Image.fromarray(np.dstack([c, al * 255]).clip(0, 255).astype("u1"), "RGBA").resize((CW // 2, DH), LAN); save(clear(im, 0), f"{who}_{'d' if dim else 'n'}/{lv // (DSTEP if dim else 1)}_{n}")
def wet(j):
    """A digit as it looks through the water, swaying; the sky is drawn over what stands out of it."""
    n, who = j; m = big(str(n)); xs = np.arange(CW); yy = np.arange(2 * DH)[:, None] + 2 * DY; full = xs + 2 * (HX if who == "hour" else MX)
    for f in range(SWAY):
        t = 2 * math.pi * f / SWAY; at = [np.broadcast_to((yy * .62 + 16 * math.sin(t)) % 1024, m.shape), np.broadcast_to((full * .62 + 16 * math.cos(t)) % 1024, m.shape)]; ca = sea.gaussian_filter(sea.map_coordinates(sea.CA, at, order=1, mode="grid-wrap"), 2.2)
        off = 5.2 * np.sin(2 * math.pi * yy / 205 - t) + 1.9 * np.sin(2 * math.pi * yy / 88 - 2 * t + 1) + .8 * np.sin(full / 40 + t); q = sea.map_coordinates(m, [yy + 1.4 * np.sin(full / 27 + yy / 33 + t) - 2 * DY, xs + off], order=1); al = q * (.84 + .11 * np.clip(ca - .8, -.4, 1.3))
        c = np.broadcast_to(np.array((184, 241, 255) if who == "hour" else (252, 224, 66)), m.shape + (3,)); save(clear(Image.fromarray(np.dstack([c, al * 255]).clip(0, 255).astype("u1"), "RGBA").resize((CW // 2, DH), LAN), 0), f"wet_{who}/{f}_{n}")
def scale(j):
    """The metres between hours and minutes, and the float that carries the seconds."""
    lv, dim = j; Y = 2 * (Y0 + STEP * lv); im = Image.new("RGBA", (84 * 2, 2 * DH * 2)); d = ImageDraw.Draw(im); T = lambda y: (y - 2 * DY) * 2; cx = 84
    for q in range(20):
        h = q / 4; y = 632 - 88 * h; up = y < Y
        if abs(y - Y) < (44 if q % 4 == 0 else 40): continue
        if q % 4 == 0: f = info(60); d.text((cx, T(y) - f.getbbox("H", anchor="ls")[1] / 2), str(q // 4), font=f, fill=(120, 112, 92) if dim else WHITE if up else (170, 222, 235), anchor="ms")
        else: w = 18 if q % 4 == 2 else 10; d.rounded_rectangle((cx - w, T(y) - 3, cx + w, T(y) + 3), 3, fill=(84, 78, 64) if dim else (255, 255, 255, 170) if up else (150, 205, 220, 150))
    if abs(192 - Y) > 44: f = info(60); d.text((cx, T(192) - f.getbbox("H", anchor="ls")[1] / 2), "5M", font=f, fill=(120, 112, 92) if dim else WHITE, anchor="ms")
    if dim: d.ellipse((cx - 20, T(Y) - 24, cx + 20, T(Y) + 16), fill=(255, 206, 60))
    else: d.rounded_rectangle((cx - 76, T(Y) - 56, cx + 76, T(Y) + 56), 56, fill=(9, 20, 30), outline=YEL, width=10)
    save(clear(im.resize((42, DH), LAN), 0), f"scale_{'d' if dim else 'n'}/{lv // (DSTEP if dim else 1)}")
def word(t, z, c, w=None, an="m"):
    f = info(z * M); w = w or math.ceil(f.getlength(t) / M) + 1; h = round(z * 1.1); im = Image.new("RGBA", (w * M, h * M), tuple(c) + (0,)); ImageDraw.Draw(im).text(({"m": w * M / 2, "l": 0, "r": w * M}[an], h / 2 * M - f.getbbox("H", anchor="ls")[1] / 2), t, font=f, fill=tuple(c), anchor=an + "s"); return im.resize((w, h), LAN)
ln = lambda t, z: info(z * M).getlength(t) / M; cell = lambda z: math.ceil(max(ln(str(i), z) for i in range(10)))
DAYS = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"); DZ = 23; C_ = cell(DZ); WW = math.ceil(max(ln(w, DZ) for w in DAYS)) + 2; DG = 5
DATE = [[(lambda l: [round(l + ln(w, DZ)) - WW, round(l + ln(w, DZ) + DG), round(l + ln(w, DZ) + 2 * DG + 2 * C_)])(233 - (ln(w, DZ) + 2 * DG + 2 * C_ + ln(m, DZ)) / 2) for w in DAYS] for m in k.MONTH]
wide = lambda t, z: math.ceil(ln(t, z)) + 1
WIDE = dict(n=cell(27), colon=wide(":", 27), dot=wide(".", 27), m=wide("m", 27), HIGH=wide("HIGH", 27), LOW=wide("LOW", 27), place=wide("MUMBAI", 15))
def texts(l):
    dim = l == "d"; c = SAND if dim else WHITE; ic = lambda q: tuple(SAND if dim else q) + (255,)
    for z in (27, 23, 19):
        for i in range(10): save(word(str(i), z, c, cell(z)), f"n{z}_{l}/{i}")
        for n, t in (("none", "--"), ("neg", "-"), ("pct", "%"), ("colon", ":"), ("deg", "\u00b0"), ("dot", "."), ("m", "m")): save(word(t, z, c), f"n{z}_{l}/{n}")
    for i, t in enumerate(DAYS): save(word(t, DZ, SAND if dim else YEL, WW, "r"), f"week_{l}/{i}")
    for i, t in enumerate(k.MONTH): save(word(t, DZ, c, 46, "l"), f"month_{l}/{i}")
    for t in ("HIGH", "LOW"): save(word(t, 27, c), f"word_{l}/{t}")
    save(word("MUMBAI", 15, SAND if dim else SEA), f"word_{l}/place"); [save(word(t, 19, c), f"word_{l}/{t}") for t in ("SUNSET", "SUNRISE", "SpO2")]
    for i in range(12): save(signs.sign("batt", 22, ic((255, 107, 107) if i < 2 else WHITE), (i + 1) / 12), f"batt_{l}/{i}")
    for n, q in (("heart", (255, 98, 110)), ("foot", YEL), ("up", SEA), ("down", SEA)): save(signs.sign(n, 22, ic(q)), f"sign_{l}/{n}")
    for i in range(10): l == "n" and save(word(str(i), 21, WHITE, 10), f"sec/{i}")
def weather(j): i, l, ph = j; im = icons.make(i, ((ph + .02) / PHASES) if ph is not None else .55).resize((40, 40), LAN); a = np.array(im, float); a[..., :3] *= 1 if l == "n" else .6; save(clear(Image.fromarray(a.astype("u1"), "RGBA")), f"weather_{l}/{i}" if ph is None else f"moon_{l}/{ph}_{i}")
def run(j): return j[0](j[1])
if __name__ == "__main__":
    quick = "quick" in sys.argv; old = {str(f.relative_to(IMG)): f.read_bytes() for d in ("sky", "water", "rim", "move", "far") for f in (IMG / d).rglob("*.png")} if quick else {}
    shutil.rmtree(OUT, ignore_errors=True); IMG.mkdir(parents=True); [((IMG / n).parent.mkdir(parents=True, exist_ok=True), (IMG / n).write_bytes(b)) for n, b in old.items()]
    J = ([] if quick else [(sky, i) for i in range(len(SKIES))] + [(water, i) for i in range(len(WATERS))] + [(far, f) for f in range(SEAS)]) + [(fixed, 0)] + [(digits, (n, w, d)) for n in range(10) for w in ("hour", "min") for d in (0, 1)] + [(animal, (q, l, f)) for q in life.KINDS for l in life.LIGHT if not (q in life.FLOCK and l == "n") for f in range(life.KINDS[q][2])] + [(wet, (n, w)) for n in range(10) for w in ("hour", "min")] + [(scale, (i, 0)) for i in range(LEVELS)] + [(scale, (i, 1)) for i in range(0, LEVELS, DSTEP)] + [(texts, l) for l in "nd"] + [(weather, (i, l, None)) for l in "nd" for i in range(26)] + [(weather, (i, l, p)) for l in "nd" for i in (26, 27, 28) for p in range(PHASES)]
    with Pool(4) as q: q.map(run, J, 1)
    src = ROOT / "faces/2-red-slash"; shutil.copy(src / "app.js", OUT); shutil.copytree(src / "shared", OUT / "shared"); d = json.loads((src / "app.json").read_text()); d["app"].update(appId=1048111, version=dict(code=3, name="1.0.2"), appName="Tide", description="The time stands in the sea, and the water rises and falls over it with the tide at Mumbai"); d["i18n"]["en-US"]["appName"] = "Tide"; (OUT / "app.json").write_text(json.dumps(d, indent=2) + "\n"); js = (HERE / "index.template.js").read_text()
    waves = [[tide.SP[n], *[round(v, 4) for v in tide.C[n]], n] for n in ("M2", "S2", "N2", "K2", "K1", "O1", "P1", "Q1")]
    for a, v in (("@WAVES", json.dumps(waves)), ("@Z0", tide.Z0), ("@PICS", json.dumps(PICS)), ("@NIGHTSKY", NIGHT), ("@NIGHTWATER", NWATER), ("@DATE", json.dumps(DATE)), ("@WIDE", json.dumps(WIDE)), ("@PHASES", PHASES), ("@LEVELS", LEVELS), ("@DSTEP", DSTEP), ("@STEP", STEP), ("@Y0", Y0), ("@HX", HX), ("@MX", MX), ("@DY", DY), ("@BAND", BAND), ("@SKY", SKY), ("@FPS", FPS), ("@SWAY", SWAY), ("@TICK", TICK), ("@KINDS", json.dumps(life.KINDS)), ("@LIGHTS", json.dumps(["l" if e < 2 else "d" for e in ELS + HIGH] + ["n"] * len(NIGHTS))), ("@SEAS", SEAS), ("@FAR", FAR), ("@SEAFPS", round(SEAS / sea.LOOP)), ("@CELL", CW // 2), ("@SIZE", N)): js = js.replace(a, str(v))
    (OUT / "watchface").mkdir(); (OUT / "watchface/index.js").write_text(js); fs = list(IMG.rglob("*.png")); print(len(fs), "pictures", sum(f.stat().st_size for f in fs) // 1024, "KB; skies", len(SKIES), "waters", len(WATERS))
