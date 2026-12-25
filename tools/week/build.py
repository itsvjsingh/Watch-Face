"""Seven Days for the watch: writes faces/7-seven-days.

    python tools/week/build.py      (needs numpy, pillow, imagequant; the photos in render/ are credited in CREDITS.md)
"""
import json, math, os, shutil, sys
from multiprocessing import Pool
from pathlib import Path
os.environ["FACE"] = "7-seven-days"
import numpy as np
import scenes as s, icons
import imagequant
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "faces/7-seven-days"; IMG = OUT / "assets/trex3pro44"; M = s.M; PHASES = 16
MONTH = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
def save(im, name): q = IMG / f"{name}.png"; q.parent.mkdir(parents=True, exist_ok=True); im.save(q)
def clear(im, dither=1.): return imagequant.quantize_pil_image(im, dithering_level=dither, max_colors=256, min_quality=0, max_quality=100)
def opaque(im): x = np.array(im, float); r = np.random.default_rng(2).random((466, 466, 1)) - .5; st = np.array([8, 4, 8.]); return Image.fromarray(np.minimum(np.round((x + r * st) / st) * st, np.array([248, 252, 248])).clip(0, 255).astype("uint8"))
def word(t, size, color, w=None, h=None, dy=0, shade=0, an="mm"):
    """A text as a picture; shade = a soft shadow for words on the photo."""
    f = s.f(size); w = w or math.ceil(f.getlength(t) / M) + 1; h = h or round(size * 1.12); m = Image.new("L", (w * M, h * M)); ImageDraw.Draw(m).text((w * M / 2 if an == "mm" else 0, h * M / 2 + dy * M), t, font=f, fill=255, anchor=an); im = Image.new("RGBA", m.size, color); im.putalpha(m)
    if shade: b = Image.new("RGBA", m.size, "black"); b.putalpha(m.filter(ImageFilter.GaussianBlur(3 * M)).point(lambda v: int(v * shade))); b.alpha_composite(im); im = b
    return im.resize((w, h), Image.LANCZOS)
def cell(size): return math.ceil(max(s.f(size).getlength(str(i)) for i in range(10)) / M)
def numbers(name, size, color, shade=0):
    for i in range(10): save(word(str(i), size, color, cell(size), shade=shade), f"{name}/{i}")
    for k, t in (("none", "--"), ("neg", "-"), ("pct", "%"), ("colon", ":"), ("dot", "."), ("deg", "\u00b0")): save(word(t, size, color), f"{name}/{k}")
def day(j):
    d, dim = j; save(opaque(Image.fromarray((s.night(d) if dim == 2 else s.still(d, dim)[0]).astype("u1")).resize((466, 466), Image.LANCZOS)), f"day/{'ndq'[dim]}{d}")
def moving(d):
    bx, fr = s.loop(d); w, h = fr[0].size; tall = Image.new("RGBA", (w, h * len(fr))); [tall.paste(q, (0, i * h)) for i, q in enumerate(fr)]; tall = clear(tall, .45)   # one set of colours for the whole loop: no flicker
    for i in range(len(fr)): save(tall.crop((0, i * h, w, i * h + h)), f"move/{d}/f_{i}")
    return d, bx
def weather(j):
    i, l, ph = j; im = icons.make(i, ((ph + .02) / PHASES) if ph is not None else .5).resize((94 * M, 94 * M), Image.LANCZOS)
    if l == "d": a = np.array(im, float); a[..., :3] *= .44; im = Image.fromarray(a.astype("u1"), "RGBA")
    save(clear(im.resize((94, 94), Image.LANCZOS)), f"weather_{l}/{i}" if ph is None else f"moon_{l}/{ph}_{i}")
def small(l):
    dim = l == "d"; w, g = ("#c9d0d6", "#7d8892") if dim else ("#ffffff", "#aebcc6")
    for z in (46, 28, 24, 23, 20, 19): numbers(f"n{z}_{l}", z, w)
    numbers(f"n21_{l}", 21, g if dim else w, 0 if dim else .8)
    for i, t in enumerate(s.DAYS): save(word(t, 27, w, 150, 38, shade=0 if dim else .8), f"week_{l}/{i}")
    for i, t in enumerate(MONTH): save(word(t, 21, g if dim else w, shade=0 if dim else .8), f"month_{l}/{i}")
    for t in ("STEPS", "KM", "KCAL", "SUNSET", "SUNRISE"): save(word("  " + t, 14, g, h=round(24 * 1.12), dy=3), f"unit_{l}/{t}")
    if not dim: [save(word(str(i), 84, "#ffffff", TC, 78), f"time/{i}") for i in range(10)]; numbers("sec", SEC, s.OR); [numbers(f"heart/{i}", 28, c) for i, c in enumerate(s.ZONES)]
    for name, q, cs, (x, y, x1, y1) in (("steps", s.STEPS, ("#ff5d6c", "#ff9f43", "#ffd23f", "#5fc8f5"), (312, 22, 458, 194)), ("battery", s.BATT, None, (8, 262, 160, 446))):
        r, t, k = s.segments(*q); n = q[2]
        for i in range(n):
            c = cs or (("#ff8a8a", "#e23b4e") if i < 3 else ("#ffd98a", "#f0932b") if i < 6 else ("#8ff0b5", "#25b87a")); p = np.array([s.hx(v) for v in c]); u = t.clip(0, 1); rgb = np.dstack([np.interp(u, np.linspace(0, 1, len(p)), p[:, v]) for v in range(3)]) * (.68 if dim else 1)
            im = Image.fromarray(np.dstack([rgb, 255 * r * (k <= i)]).clip(0, 255).astype("u1"), "RGBA").crop((x * M, y * M, x1 * M, y1 * M)); save(clear(im.resize((x1 - x, y1 - y), Image.LANCZOS)), f"{name}_{l}/{i}")
def night(_):
    """The dim screen from 22:00 to 06:00: only the time, the heart rate and the battery over the dimmed photo."""
    for z in (28, 23): numbers(f"n{z}_q", z, "#99a2a9")
    for name, q, (x, y, x1, y1) in (("beat", s.STEPS, (312, 22, 458, 194)), ("battery", s.BATT, (8, 262, 160, 446))):
        r, t, k = s.segments(*q)
        for i in range(q[2]): im = Image.fromarray(np.dstack([np.zeros((s.W, s.W, 3)) + s.hx(s.GREY), 255 * r * (k <= i)]).clip(0, 255).astype("u1"), "RGBA").crop((x * M, y * M, x1 * M, y1 * M)); save(clear(im.resize((x1 - x, y1 - y), Image.LANCZOS)), f"{name}_q/{i}")
    [save(word(str(i), 84, s.SOFT, TC, 78), f"time_q/{i}") for i in range(10)]
def rain(k):
    fr = s.rain(k == 2); tall = Image.new("RGBA", (262, 466 * len(fr))); [tall.paste(q, (0, i * 466)) for i, q in enumerate(fr)]; tall = clear(tall, 0)
    for i in range(len(fr)): save(tall.crop((0, i * 466, 262, i * 466 + 466)), f"rain/{k}/f_{i}")
    save(clear(s.glass(k == 2)), f"glass/{k}")
def icon(k, c): m = s.b.icons(k, 20).resize((20 * M, 20 * M)); im = Image.new("RGBA", (24 * M, 24 * M), (0, 0, 0, 0)); im.paste(Image.new("RGB", m.size, c), (2 * M, 2 * M), m); return im.resize((24, 24), Image.LANCZOS)
def extra(_):
    a = (1 - s.edge[..., 0]) * .50; save(clear(Image.fromarray(np.dstack([np.full((s.W, s.W, 3), [6, 12, 34.]), a * 255]).astype("u1"), "RGBA").resize((466, 466), Image.LANCZOS).crop((0, 0, 262, 466))), "night"); save(Image.new("RGBA", (8, 8), (0, 0, 0, 0)), "tap")
    save(icon("bolt", s.GR), "bolt"); save(Image.new("RGBA", (262, 466), (0, 0, 0, 0)), "glass/0"); [save(icon("heart", c), f"heart/{i}") for i, c in enumerate(s.ZONES)]
SEC = 50; TC = cell(84); GAP = 19; HX = 292 - (4 * TC + GAP) // 2; MX = HX + 2 * TC + GAP; s.TIME[0] = HX + 2 * TC + GAP / 2
def run(j): return j[0](j[1])
if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True); IMG.mkdir(parents=True)
    J = [(moving, d) for d in range(7)] + [(day, (d, q)) for d in range(7) for q in (0, 1, 2)] + [(rain, 1), (rain, 2), (small, "n"), (small, "d"), (night, 0), (extra, 0)] + [(weather, (i, l, None)) for l in "nd" for i in range(29)] + [(weather, (i, l, p)) for l in "nd" for i in (26, 27, 28) for p in range(PHASES)]
    with Pool(4) as q: R = q.map(run, J, 1)
    src = ROOT / "faces/2-red-slash"; shutil.copy(src / "app.js", OUT); shutil.copytree(src / "shared", OUT / "shared"); d = json.loads((src / "app.json").read_text()); d["app"].update(appId=1048107, version=dict(code=4, name="1.2.0"), appName="Seven Days", description="A moving landscape for every day of the week"); d["i18n"]["en-US"]["appName"] = "Seven Days"; (OUT / "app.json").write_text(json.dumps(d, indent=2) + "\n")
    js = (Path(__file__).parent / "index.template.js").read_text(); boxes = [{"x": b[0], "y": b[1]} for _, b in R[:7]]
    for a, v in (("@BOXES", json.dumps(boxes)), ("@FRAMES", s.N), ("@FPS", s.FPS), ("@PHASES", PHASES), ("@HX", HX), ("@MX", MX), ("@TY", 194), ("@SX", 425 - cell(SEC)), ("@SY", 233 - round(SEC * 1.12) // 2), ("@RAINS", s.RAIN_N), ("@MOX", 54 + 2 * cell(21) + 5)): js = js.replace(a, str(v))
    (OUT / "watchface").mkdir(); (OUT / "watchface/index.js").write_text(js); fs = list(IMG.rglob("*.png")); print(len(fs), "pictures", sum(f.stat().st_size for f in fs) // 1024, "KB; time", HX, MX, TC, [b for _, b in R[:7]])
