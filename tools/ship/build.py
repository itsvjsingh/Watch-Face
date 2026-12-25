"""Deep Sea for the watch: puts the instrument panel on the ship pictures and writes faces/6-deep-sea.

    python tools/ship/build.py          (the ship pictures in render/ come from sea.py, run with Blender's bpy)
"""
import json, math, os, shutil, sys
from multiprocessing import Pool
from pathlib import Path
os.environ["FACE"] = "6-deep-sea"
import panel as p
import numpy as np
from PIL import Image, ImageDraw
from scene import mf
import imagequant
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "faces/6-deep-sea"; IMG = OUT / "assets/trex3pro44"; M = p.M
WEEK, MONTH = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"), ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
def save(im, name): q = IMG / f"{name}.png"; q.parent.mkdir(parents=True, exist_ok=True); im.save(q)
def clear(im): return imagequant.quantize_pil_image(im, dithering_level=1.0, max_colors=256, min_quality=0, max_quality=100)
def opaque(im):
    x = np.array(im.resize((466, 466), Image.LANCZOS), float); r = np.random.default_rng(2).random((466, 466, 1)) - .5; st = np.array([8, 4, 8.]); return Image.fromarray(np.minimum(np.round((x + r * st) / st) * st, np.array([248, 252, 248])).clip(0, 255).astype("uint8"))
def word(s, size, color, w=None, h=None, dy=0):
    """A text as a picture, all of one size on the same line."""
    f = p.f(size); w = w or math.ceil(f.getlength(s) / M) + 1; h = h or round(size * 1.12); m = Image.new("L", (w * M, h * M)); ImageDraw.Draw(m).text((w * M / 2, h * M / 2 + dy * M), s, font=f, fill=255, anchor="mm"); im = Image.new("RGBA", m.size, color); im.putalpha(m); return im.resize((w, h), Image.LANCZOS)
def cell(size): return math.ceil(max(p.f(size).getlength(str(i)) for i in range(10)) / M)
def numbers(name, size, color):
    for i in range(10): save(word(str(i), size, color, cell(size)), f"{name}/{i}")
    save(word("--", size, color), f"{name}/none"); save(word("-", size, color), f"{name}/neg"); save(word("%", size, color), f"{name}/pct"); save(word(":", size, color), f"{name}/colon"); save(word("\u00b0", size, color), f"{name}/deg")
def sea(ph): save(opaque(p.base(ph, ph == "dim", ph == "night")), f"sea/{ph}")
def gauges(l):
    for name, a0, a1, c0, c1, x in (("steps", 171, 117, "#ffcf6b", "#ff7a2f", 0), ("battery", 9, 63, "#8ff0b5", "#25b87a", 326)):
        for i in range(20): save(clear(p.arc(a0, a1, i + 1, c0, c1, l == "d").crop((x * M, 250 * M, (x + 140) * M, 440 * M)).resize((140, 190), Image.LANCZOS)), f"{name}_{l}/{i}")
def small(l):
    dim = l == "d"; w, g = ("#ffffff", "#b7cfdd") if not dim else ("#e9edf0", "#8e9ba6")
    for s, c in ((25, w), (26, w), (17, w), (16, w), (34, w), (22, w), (13, g), (14, g)): numbers(f"n{s}_{l}", s, c)
    for i, s in enumerate(WEEK): save(word(s, 25, p.OR), f"week_{l}/{i}")
    for i, s in enumerate(MONTH): save(word(s, 25, w), f"month_{l}/{i}")
    save(word("bpm", 12, g, h=round(26 * 1.12), dy=4), f"bpm_{l}")
    if not dim:
        for i in range(10): save(word(str(i), 91, "#ffffff", TC, 80), f"time/{i}")
    def cells(cols, n, wd, gap, h, name, upto):
        for i in range(n):
            im = Image.new("RGBA", ((n * (wd + gap)) * M, h * M)); d = ImageDraw.Draw(im)
            for j, c in enumerate(cols): on = j <= i if upto else j == i; d.rounded_rectangle((j * (wd + gap) * M, 0, (j * (wd + gap) + wd) * M - 1, h * M - 1), 2 * M, fill=c if on else tuple(int(v * (.22 if dim else .32)) for v in p.hx(c)))
            save(im.resize((im.width // M, h), Image.LANCZOS), f"{name}_{l}/{i}")
    five = ("#5fd0f5", "#6fe3a1", "#ffe066", "#ff9f43", "#ff5d6c"); cells(five, 5, 11, 2, 5, "zone", False); cells(five[1:2] + five[2:] + ("#c77dff",), 5, 6, 2, 9, "uv", True)
    for i in range(29): save(mf.weather(i, 44, *(("#dfe9f0", "#ffd23f", "#5fd0f5") if not dim else ("#cfd6dc", "#ffd23f", "#5fd0f5")), 2 if dim else 0), f"weather_{l}/{i}")
TC = cell(91) - 2; GAP = 22; TOT = 4 * TC + GAP; HX = 294 - TOT; MX = HX + 2 * TC + GAP; p.CO = HX + 2 * TC + GAP / 2
def run(j): j[0](j[1])
if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True); IMG.mkdir(parents=True)
    with Pool(4) as q: q.map(run, [(sea, x) for x in ("dawn", "day", "dusk", "night", "dim")] + [(gauges, "n"), (gauges, "d"), (small, "n"), (small, "d")], 1)
    src = ROOT / "faces/2-red-slash"; shutil.copy(src / "app.js", OUT); shutil.copytree(src / "shared", OUT / "shared"); d = json.loads((src / "app.json").read_text()); d["app"].update(appId=1048106, version=dict(code=2, name="1.0.1"), appName="Deep Sea", description="A container ship at sea, by dawn, day, sunset and night"); d["i18n"]["en-US"]["appName"] = "Deep Sea"; (OUT / "app.json").write_text(json.dumps(d, indent=2) + "\n")
    js = (Path(__file__).parent / "index.template.js").read_text(); wk = 318 + math.ceil(p.f(13).getlength("WEEK ") / M)
    for a, v in (("@HX", HX), ("@MX", MX), ("@TY", 213), ("@MOX", 318 + 2 * cell(25) + 6), ("@WX2", wk + cell(13)), ("@WX", wk)): js = js.replace(a, str(v))
    (OUT / "watchface").mkdir(); (OUT / "watchface/index.js").write_text(js); import show
    im = show.draw(show.run(["2026-12-25T10:08"])[0])[0]; k = Image.new("L", (1864, 1864)); ImageDraw.Draw(k).ellipse((0, 0, 1863, 1863), fill=255); im.putalpha(k.resize((466, 466), Image.LANCZOS)); im.save(ROOT / "previews/6-deep-sea-normal.png"); save(clear(im.resize((324, 324), Image.LANCZOS)), "preview")
    fs = list(IMG.rglob("*.png")); print(len(fs), "pictures", sum(f.stat().st_size for f in fs) // 1024, "KB", "time cell", TC, HX)
