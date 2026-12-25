"""One Turn for the watch: writes faces/9-one-turn.

    python tools/turn/build.py      (needs numpy, pillow, imagequant; the satellite pictures are credited in CREDITS.md)
"""
import json, math, shutil, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import earth, digits
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "week"))
import build as k, icons, scenes
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "faces/9-one-turn"; k.IMG = IMG = OUT / "assets/trex3pro44"; M, PHASES, LEVELS, N, FPS = k.M, 16, 12, 20, 10; W = 466 * M; LAN = Image.LANCZOS
type_ = lambda z: ImageFont.truetype(str(ROOT / "tools/fonts/saira-condensed-latin-700-normal.woff2"), round(z * 1.34 * M)); k.s.f = type_   # the time's own family, a little wider for the small words
def word(t, size, color, w=None, h=None, an="mm", **_):
    """Every word leans like the time."""
    f = type_(size); w = w or math.ceil(f.getlength(t) / M) + 2; h = h or round(size * 1.12); m = Image.new("L", (w * M, h * M)); base = h / 2 * M - f.getbbox("H", anchor="ls")[1] / 2; ImageDraw.Draw(m).text((w * M / 2 if an == "mm" else 2 * M, base), t, font=f, fill=255, anchor="ms" if an == "mm" else "ls"); m = m.transform(m.size, Image.AFFINE, (1, digits.LEAN, -digits.LEAN * h * M / 2, 0, 1, 0), Image.BICUBIC); im = Image.new("RGBA", m.size, color); im.putalpha(m); return im.resize((w, h), Image.LANCZOS)
k.word, k.cell = word, lambda z: math.ceil(max(type_(z).getlength(str(i)) for i in range(10)) / M) + 1
save, clear, numbers = k.save, k.clear, k.numbers; TAU = 2 * math.pi
WEEK = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"); CAP, HC, PAD, HX, HY, MY = 128, 78, 22, 61, 93, 212   # the hours stand over the top of the minutes
SCAP, SC, SPAD, SX, SY = 34, 24, 6, 151, 348   # the seconds, speed lines behind them; the sun and the battery in one row below
EY = (128, 204, 280, 356); EX = [round(earth.CX - math.sqrt((earth.RAD - 46) ** 2 - (y - earth.CY) ** 2)) + 6 for y in EY]
ln = lambda t, z: type_(z).getlength(t) / M; C19 = k.cell(19); WW = math.ceil(max(ln(t, 19) for t in WEEK)) + 2; tot = WW + 7 + 2 * C19 + 7 + ln("DEC", 19); WX = round(233 - tot / 2); DX = round(WX + WW + 7); OX = DX + 2 * C19 + 7
SHIFT = [[round(233 - (WX + WW - ln(w, 19) + OX + ln(m, 19)) / 2) for w in WEEK] for m in k.MONTH]   # keeps every date in the middle, whatever its words
SAND, HOURS_D, MIN_D = "#a89c80", "#f2f4f6", "#9aa0a5"   # dim: white hours, grey minutes, everything small in sand (little blue: blue costs the most power)
EVENING = 39   # by day the dim screen shows this half hour of the Earth
RAMP = [(0, (62, 116, 176)), (.22, (90, 190, 232)), (.42, (238, 246, 250)), (.62, (255, 196, 84)), (.82, (255, 120, 60)), (1, (255, 66, 78))]
def ramp(u): return tuple(int(np.interp(u, [a for a, _ in RAMP], [c[i] for _, c in RAMP])) for i in range(3))
P = lambda i, r: (233 - r * math.sin((i + .5) / 96 * TAU), 233 + r * math.cos((i + .5) / 96 * TAU)); RX = [round(P(i, 217)[0]) - 16 for i in range(96)]; RY = [round(P(i, 217)[1]) - 16 for i in range(96)]
season = [355, 81, 172]; mid = [earth.sun(d, h / 2 + .25) for d in season for h in range(48)]
def key(s): c = earth.P @ s; return "night" if c[earth.r < 1].max() < -.23 else None
def globe(j): i, l = j; save(k.imagequant.quantize_pil_image(earth.picture(mid[i], l == "d"), dithering_level=.35, max_colors=220 if l == "n" else 110, min_quality=0, max_quality=100), f"earth_{l}/{i}")
def ring(l):
    for i in range(96):
        for v in range(LEVELS):
            im = Image.new("RGBA", (32 * M, 32 * M), (0, 0, 0, 0)); d = ImageDraw.Draw(im); L = 5 + 1.25 * v; (a, b), (e, f) = P(i, 229.5), P(i, 229.5 - L); c = ramp(v / (LEVELS - 1)) if l == "n" else tuple(int(np.interp(v / (LEVELS - 1), (.3, .85), z)) for z in ((70, 196), (63, 112), (48, 40))); q = [((x - RX[i]) * M, (y - RY[i]) * M) for x, y in ((a, b), (e, f))]; w = 5.4 * M; d.line(q, fill=c + (255,), width=round(w)); [d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=c + (255,)) for x, y in q]; save(im.resize((32, 32), LAN), f"ring_{l}/{i}_{v}")
def icon(im, n, x, y, z, c): im.paste(Image.new("RGBA", (z * M, z * M), c), (int((x - z / 2) * M), int((y - z / 2) * M)), scenes.b.icons(n, z).resize((z * M, z * M)))
def stars():
    """Stars only where the sky is open: not on the planet, the digits or the words."""
    g = np.random.default_rng(12); q = [(g.uniform(14, 452), g.uniform(14, 452), g.random() ** 2.5) for _ in range(420)]; return [(x, y, b) for x, y, b in q if math.hypot(x - earth.CX, y - earth.CY) > earth.RAD + 9 and math.hypot(x - 233, y - 233) < 200 and not (205 < x < 261 and (y < 50 or y > 416)) and not (HX - 8 < x < HX + 2 * HC + 12 and HY - 5 < y < MY + CAP + 52) and not (100 < x < 330 and (52 < y < 84 or y > 380))]
LEANX = lambda y: (SY + 14 - y) * digits.LEAN
def words(l):
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    if l == "n":
        yy, xx = np.mgrid[0:466, 0:466]; o = np.zeros((466, 466))
        for x, y, b in stars(): o = np.maximum(o, (.25 + .75 * b) * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (.35 + .8 * b)))
        im = Image.fromarray(np.dstack([np.full((466, 466, 3), (222, 232, 255)), o * 235]).astype("u1"), "RGBA").resize((W, W), LAN)
    d = ImageDraw.Draw(im); g = (150, 170, 188, 255) if l == "n" else (92, 86, 70, 255)
    for h in range(24):
        t = h / 24 * TAU; r1 = 224 if h % 6 else 218
        if h % 6: d.line([(M * (233 - r * math.sin(t)), M * (233 + r * math.cos(t))) for r in (231.5, 228.5)], fill=g, width=round(1.6 * M))
        elif h % 12 == 0: q = word({0: "24", 12: "12"}[h], 13, g); q = q.resize((q.width * M, q.height * M), LAN); im.alpha_composite(q, (round(M * 233 - q.width / 2), round(M * (233 + 199 * math.cos(t)) - q.height / 2))); d.line([(M * (233 - r * math.sin(t)), M * (233 + r * math.cos(t))) for r in (231.5, 226)], fill=g, width=round(2.4 * M))
    end, k = (SX - 7, 1) if l == "n" else (SX + 2 * SC, .7)   # no seconds in dim: the lines run on in their place
    for y, w in ((SY + 6, 40), (SY + 17, 56), (SY + 28, 46)):
        w += end - SX + 7
        for x in range(w * 2): d.line(((end - x / 2 - .6 + LEANX(y)) * M, y * M, (end - x / 2 + LEANX(y)) * M, y * M), fill=((240, 130, 48) if l == "n" else tuple(digits.hx(MIN_D))) + (int(255 * k * (1 - x / 2 / w) ** 1.2),), width=2 * M)
    for n, y, x, c in (("heart", EY[1], EX[1], "#ff5d6c"), ("spo2", EY[2], EX[2], "#7fd6ff"), ("shoe", EY[3], EX[3], "#ffb04d")): icon(im, n, x, y - 23, 22, tuple(digits.hx(c if l == "n" else SAND)))
    e = Image.new("RGBA", (W, W), (0, 0, 0, 0)); ImageDraw.Draw(e).rounded_rectangle((249 * M, 392 * M, 265 * M, 417 * M), 6 * M, fill=(3, 7, 14, 235)); im.alpha_composite(e.filter(ImageFilter.GaussianBlur(2.2 * M)))   # the battery stands on the planet's bright edge
    d.rounded_rectangle((252 * M, 397 * M, 262 * M, 414 * M), 3 * M, fill="#05090f", outline=SAND if l == "d" else "#eef4f8", width=round(1.4 * M)); d.rounded_rectangle((255 * M, 394.6 * M, 259 * M, 396.6 * M), M, fill=SAND if l == "d" else "#eef4f8"); save(clear(im.resize((466, 466), LAN)), f"words_{l}")
def dot(l): im = Image.new("RGBA", (10 * M, 10 * M), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((2.2 * M, 2.2 * M, 7.8 * M, 7.8 * M), fill="#ffffff" if l == "n" else "#9aa4ac"); save(im.resize((10, 10), LAN), f"home_{l}")
def big():
    for i in range(10):
        p = lambda *a, **k: digits.picture(i, HC, CAP, PAD, *a, **k); sun = ("#ffe08a", "#f0701e")
        save(p("#ffffff", "#ffffff", edge=3.0), f"hour_n/{i}"); save(p(HOURS_D, HOURS_D, edge=3.0), f"hour_d/{i}"); save(p(*sun, speed=True), f"min_n/{i}"); a = np.array(p(*sun, speed=True)); a[..., :3] = digits.hx(MIN_D); save(Image.fromarray(a, "RGBA"), f"min_d/{i}"); save(digits.picture(i, SC, SCAP, SPAD, "#ffffff", "#ffffff", m=2), f"sec/{i}")
def texts(l):
    c, a = ("#ffffff", 1) if l == "n" else (SAND, .6); words(l); dot(l); [numbers(f"n{z}_{l}", z, c) for z in (21, 19, 17)]
    for i, t in enumerate(WEEK): q = word(t, 19, "#ffb04d" if l == "n" else SAND, h=24); e = Image.new("RGBA", (WW, 24), (0, 0, 0, 0)); e.paste(q, (e.width - q.width, 0)); save(e, f"week_{l}/{i}")
    for i, t in enumerate(k.MONTH): save(word(t, 19, c, 52, 24, an="lm"), f"month_{l}/{i}")
    for i in range(12): im = Image.new("RGBA", (6 * M, 13 * M), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 13 * M * (1 - (i + 1) / 12), 6 * M - 1, 13 * M - 1), 1 * M, fill=("#ff6b6b" if i < 2 else "#ffb84d" if i < 4 else "#ffffff" if l == "n" else SAND)); save(im.resize((6, 13), LAN), f"battery_{l}/{i}")
    for n, u in (("rise", -1), ("set", 1)):   # the sun over the horizon, and which way it goes
        im = Image.new("RGBA", (22 * M, 20 * M), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = "#ffbe50" if l == "n" else SAND; d.pieslice((5 * M, 9 * M, 17 * M, 21 * M), 180, 360, fill=o); d.line((1 * M, 16 * M, 21 * M, 16 * M), fill=o, width=round(1.8 * M)); y = 3.5 * M; d.polygon([(7.5 * M, y - 2.6 * u * M), (14.5 * M, y - 2.6 * u * M), (11 * M, y + 2.6 * u * M)], fill=o); save(im.resize((22, 20), LAN), f"edge_{l}/{n}")
    dimmed = lambda im: im if l == "n" else Image.fromarray((np.array(im, float) * np.array([.55, .55, .55, 1])).astype("u1"), "RGBA")
    for n in ["sun"] + list(range(PHASES)):   # where the day is now, on the ring: the sun, or tonight's Moon, with dark around it
        im = Image.new("RGBA", (28 * M, 28 * M), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((1 * M, 1 * M, 27 * M, 27 * M), fill=(0, 0, 0, 255)); q = icons.make(3 if n == "sun" else 28, .5 if n == "sun" else (n + .02) / PHASES); b = q.getbbox(); z = 28; q = q.resize((z * M, z * M), LAN); e = Image.new("RGBA", im.size, (0, 0, 0, 0)); e.paste(q, ((28 - z) * M // 2, (28 - z) * M // 2)); im.alpha_composite(e); save(dimmed(im.resize((28, 28), LAN)), f"now_{l}/{n}")
    if l == "n": big(); save(Image.new("RGBA", (8, 8), (0, 0, 0, 0)), "none")
def weather(j):
    i, l, ph = j; im = icons.make(i, ((ph + .02) / PHASES) if ph is not None else .5).resize((46, 46), LAN); a = np.array(im, float); a[..., :3] *= 1 if l == "n" else .6; save(clear(Image.fromarray(a.astype("u1"), "RGBA")), f"weather_{l}/{i}" if ph is None else f"moon_{l}/{ph}_{i}")
def moving(_):
    yy, xx = np.mgrid[0:466, 0:466].astype(float); hx, hy = earth.place(*earth.HOME); fr = []; st = sorted(stars(), key=lambda s: -s[2])[:34]
    for n in range(N):
        t = n / N; o = np.zeros((466, 466))
        for i, (x, y, b) in enumerate(st): v = max(0, math.sin(TAU * (t * (1 + i % 2) + i * .37))) ** 3; o = np.maximum(o, v * (np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 2.2) + .45 * np.exp(-np.abs(xx - x) / 2.6 - ((yy - y) / .6) ** 2) + .45 * np.exp(-np.abs(yy - y) / 2.6 - ((xx - x) / .6) ** 2)))
        a = math.radians(236 - 112 * t); sx, sy = earth.CX + 150 * math.cos(a), earth.CY + 150 * math.sin(a); tx, ty = math.sin(a), -math.cos(a); al = (xx - sx) * tx + (yy - sy) * ty; ac = (xx - sx) * -ty + (yy - sy) * tx; f = math.sin(math.pi * min(1, max(0, t * 1.04))) ** .5; o = np.maximum(o, f * (np.exp(-(al ** 2 + ac ** 2) / 3.4) * 1.3 + .55 * np.exp(-(ac / 1.) ** 2) * np.exp(np.minimum(al, 0) / 20) * (al < 1)))
        r = np.hypot(xx - hx, yy - hy); u = (t * 2) % 1; o = np.maximum(o, (1 - u) ** 1.4 * .9 * np.exp(-((r - 3 - 15 * u) / 1.1) ** 2)); fr.append(Image.fromarray(np.dstack([np.full((466, 466, 3), (238, 244, 255)), o.clip(0, 1) * 255]).astype("u1"), "RGBA"))
    bx = [f.getchannel("A").point(lambda v: 255 * (v > 3)).getbbox() for f in fr]; bx = (min(b[0] for b in bx), min(b[1] for b in bx), max(b[2] for b in bx), max(b[3] for b in bx)); [save(clear(f.crop(bx), 0), f"move/f_{i}") for i, f in enumerate(fr)]; return bx
SATS = [(.16 + .72 * i / 7) for i in range(8)]; SAT = lambda t: (lambda a: (earth.CX + 150 * math.cos(a), earth.CY + 150 * math.sin(a), a))(math.radians(236 - 112 * t))
def satellite(i):   # dim: the satellite stands still and goes one step on every quarter of an hour
    x, y, a = SAT(SATS[i]); yy, xx = np.mgrid[0:80, 0:80].astype(float); xx += round(x) - 40 - x; yy += round(y) - 40 - y; tx, ty = math.sin(a), -math.cos(a); al = xx * tx + yy * ty; ac = xx * -ty + yy * tx; o = np.exp(-(al ** 2 + ac ** 2) / 3.4) * 1.3 + .6 * np.exp(-ac ** 2) * np.exp(np.minimum(al, 0) / 14) * (al < 1); save(Image.fromarray(np.dstack([np.full((80, 80, 3), (214, 208, 190)), o.clip(0, 1) * 235]).astype("u1"), "RGBA"), f"sat/{i}")
def run(j): return j[0](j[1])
if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True); IMG.mkdir(parents=True); first = None; FR = []
    for i, s in enumerate(mid):   # the hours without any daylight in sight share one picture
        n = key(s); first = i if n and first is None else first; FR.append(first if n else i)
    J = [(moving, 0)] + [(satellite, i) for i in range(8)] + [(globe, (i, l)) for i in sorted(set(FR)) for l in "nd" if l == "n" or not 15 < i % 48 < 35 or i not in FR] + [(f, l) for f in (texts, ring) for l in "nd"] + [(weather, (i, l, None)) for l in "nd" for i in range(26)] + [(weather, (i, l, p)) for l in "nd" for i in (26, 27, 28) for p in range(PHASES)]
    with Pool(4) as q: R = q.map(run, J, 2)
    src = ROOT / "faces/2-red-slash"; shutil.copy(src / "app.js", OUT); shutil.copytree(src / "shared", OUT / "shared"); d = json.loads((src / "app.json").read_text()); d["app"].update(appId=1048109, version=dict(code=1, name="1.0.0"), appName="One Turn", description="The Earth over India, lit by the real sun, and your heart rate through the day around the edge"); d["i18n"]["en-US"]["appName"] = "One Turn"; (OUT / "app.json").write_text(json.dumps(d, indent=2) + "\n"); js = (Path(__file__).parent / "index.template.js").read_text(); bx = R[0]
    js = js.replace("@RINGX[i]", "RINGX[i]").replace("@RINGY[i]", "RINGY[i]").replace("const every", f"const RINGX = {RX}\nconst RINGY = {RY}\nconst every", 1)
    for a, v in (("@FRAMES", json.dumps([FR[i * 48:i * 48 + 48] for i in range(3)])), ("@EVENING", EVENING), ("@SAT", [[round(SAT(t)[0]) - 40, round(SAT(t)[1]) - 40] for t in SATS]), ("@LEVELS", LEVELS), ("@PHASES", PHASES), ("@X0", earth.X0), ("@SX", SX - SPAD // 2), ("@SY", SY), ("@SPACE", -PAD), ("@SSPACE", -SPAD), ("@OY", round(earth.place(*earth.HOME)[1]) - 5), ("@PX", round(earth.place(*earth.HOME)[0]) - 5), ("@HX", HX - PAD // 2), ("@HY", HY - 6), ("@MY", MY - 6), ("@EX", EX), ("@EY", EY and list(EY)), ("@SHIFT", json.dumps(SHIFT)), ("@WX", WX), ("@DX", DX), ("@OX", OX), ("@AX", bx[0]), ("@AY", bx[1]), ("@FPS", FPS), ("@SIZE", N)): js = js.replace(a, str(v))
    (OUT / "watchface").mkdir(); (OUT / "watchface/index.js").write_text(js); fs = list(IMG.rglob("*.png")); print(len(fs), "pictures", sum(f.stat().st_size for f in fs) // 1024, "KB; earths", len(set(FR)), "time", HX, HC, bx)
