"""Live Sky for the watch: writes faces/8-live-sky.

    python tools/sky/build.py      (needs numpy, pillow, imagequant; the photos in render/ are credited in CREDITS.md)
"""
import json, math, os, shutil, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import sky as s
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "week"))
import build as k, icons
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "faces/8-live-sky"; k.IMG = IMG = OUT / "assets/trex3pro44"; M, W, PHASES = s.M, s.W, 16
save, clear, opaque, word, numbers, cell = k.save, k.clear, k.opaque, k.word, k.numbers, k.cell; LAN = Image.LANCZOS
NAME = ("CLOUDY", "SHOWERS", "SNOW SHOWERS", "SUNNY", "OVERCAST", "LIGHT RAIN", "LIGHT SNOW", "RAIN", "SNOW", "HEAVY SNOW", "HEAVY RAIN", "SANDSTORM", "RAIN AND SNOW", "FOG", "HAZE", "THUNDERSTORM", "SNOWSTORM", "DUST", "HEAVY RAIN", "RAIN AND HAIL", "THUNDER AND HAIL", "HEAVY RAIN", "DUST", "SANDSTORM", "RAINSTORM", "", "CLOUDY NIGHT", "SHOWERS", "CLEAR NIGHT")
WEEK = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"); small = lambda a: Image.fromarray(a.clip(0, 255).astype("u1")).resize((466, 466), LAN)
AC = math.ceil(max(s.anton(82).getlength(str(i)) for i in range(10)) / M); TX = 364 - AC
def sky(j): i, l = j; save(opaque(small(s.still(i) if l == "n" else s.dim(i, l == "q"))), f"sky_{l}/{i}")
def moving(i):
    bx, fr = s.loop(i); w, h = fr[0].size; tall = Image.new("RGBA", (w, h * len(fr))); [tall.paste(q, (0, n * h)) for n, q in enumerate(fr)]; tall = clear(tall, .3)   # one set of colours for the whole loop: no flicker
    for n in range(len(fr)): save(tall.crop((0, n * h, w, n * h + h)), f"move/{i}/f_{n}")
    return i, bx
def weather(j):
    i, l, ph = j; z = 106; im = icons.make(i, ((ph + .02) / PHASES) if ph is not None else .5).resize((z * M, z * M), LAN)
    if l == "d": a = np.array(im, float); a[..., :3] *= .44; im = Image.fromarray(a.astype("u1"), "RGBA")
    save(clear(im.resize((z, z), LAN)), f"weather_{l}/{i}" if ph is None else f"moon_{l}/{ph}_{i}")
def chip(t, l):
    im = Image.new("RGBA", (200 * M, 30 * M), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = s.f(15); t_ = g.getlength(t) / 2 + 14 * M
    if t and l == "n": d.rounded_rectangle((100 * M - t_, -20 * M, 100 * M + t_, 29 * M), 12 * M, fill="#0b1116")
    d.text((100 * M, 17 * M), t, font=g, fill="#ffa54a" if l == "n" else "#7d8892", anchor="mm"); return im.resize((200, 30), LAN)
def big(name, c):
    for i in range(10): h = 96; m = Image.new("L", (AC * M, h * M)); ImageDraw.Draw(m).text((AC * M / 2, h * M / 2), str(i), font=s.anton(82), fill=255, anchor="mm"); im = Image.new("RGBA", m.size, c); im.putalpha(m); save(im.resize((AC, h), LAN), f"{name}/{i}")
def texts(l):
    c, g = {"n": ("#ffffff", "#d5dfe6"), "d": ("#c9d0d6", "#7d8892"), "q": ("#c9d0d6", "#7d8892")}[l]; save(clear(s.words(l).resize((466, 466), LAN)), f"words_{l}")
    for z in (38, 23, 21) if l == "q" else (38, 23, 21, 20, 17, 16): numbers(f"n{z}_{l}", z, c)
    for i in range(16): im = Image.new("RGBA", (34 * M, 11 * M), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, 34 * M * (i + 1) / 16 - 1, 11 * M - 1), 2 * M, fill="#ff6b6b" if i < 3 else "#ffb84d" if i < 6 else s.GR if l == "n" else "#4fa377"); save(im.resize((34, 11), LAN), f"battery_{l}/{i}")
    for i, t in enumerate(WEEK): save(word(t, 23, s.HO if l == "n" else "#b87f3a", 46, 26, an="lm"), f"week_{l}/{i}")
    for i, t in enumerate(k.MONTH): save(word(t, 21, c, 40, round(21 * 1.12), an="lm"), f"month_{l}/{i}")
    if l == "q": return
    for i, t in enumerate(NAME): save(chip(t, l), f"name_{l}/{i}")
    save(chip("SUNRISE", l), f"name_{l}/rise"); save(chip("SUNSET", l), f"name_{l}/set"); save(word("HUM", 11.5, g, 24, 13, an="lm"), f"hum_{l}")
    for q, t in (("day", "SUNRISE  \u00b7  SUNSET"), ("night", "SUNSET  \u00b7  SUNRISE")):
        save(word(t, 11.5, g, 100, 16), f"arc_{l}/{q}"); [save(clear(s.arc((i + .5) / 25, q == "night", l == "d").resize((222, 72), LAN)), f"arc_{l}/{q}_{i}") for i in range(25)]
    if l == "n":
        big("time_n", "#ffffff"); big("min_n", s.HO); save(Image.new("RGBA", (8, 8), (0, 0, 0, 0)), "none")
        n = Image.new("RGBA", (466, 466), (6, 11, 30, 140)); save(n, "night")
        for i, c in enumerate(s.w.ZONES): numbers(f"heart/{i}", 23, c); m = s.b.icons("heart", 18).resize((18 * M, 18 * M)); im = Image.new("RGBA", (22 * M, 22 * M), (0, 0, 0, 0)); im.paste(Image.new("RGB", m.size, c), (2 * M, 2 * M), m); save(im.resize((22, 22), LAN), f"heart/{i}")
def run(j): return j[0](j[1])
if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True); IMG.mkdir(parents=True)
    J = [(moving, i) for i in range(10)] + [(sky, (i, l)) for i in range(10) for l in "ndq"] + [(texts, l) for l in "ndq"] + [(weather, (i, l, None)) for l in "nd" for i in range(26)] + [(weather, (i, l, p)) for l in "nd" for i in (26, 27, 28) for p in range(PHASES)]
    with Pool(4) as q: R = q.map(run, J, 1)
    src = ROOT / "faces/2-red-slash"; shutil.copy(src / "app.js", OUT); shutil.copytree(src / "shared", OUT / "shared"); d = json.loads((src / "app.json").read_text()); d["app"].update(appId=1048108, version=dict(code=1, name="1.0.0"), appName="Live Sky", description="The sky outside, moving, with the weather, the sun's way and the Moon"); d["i18n"]["en-US"]["appName"] = "Live Sky"; (OUT / "app.json").write_text(json.dumps(d, indent=2) + "\n")
    js = (Path(__file__).parent / "index.template.js").read_text()
    for a, v in (("@BOXES", json.dumps([{"x": b[0], "y": b[1]} for _, b in R[:10]])), ("@SKIES", json.dumps(s.NAMES)), ("@FRAMES", s.N), ("@FPS", s.FPS), ("@PHASES", PHASES), ("@TX", TX), ("@HY", 161 - 48), ("@MY", 301 - 48), ("@DX", 376 - 2 * cell(21))): js = js.replace(a, str(v))
    (OUT / "watchface").mkdir(); (OUT / "watchface/index.js").write_text(js); fs = list(IMG.rglob("*.png")); sz = lambda p: sum(f.stat().st_size for f in IMG.glob(p)) // 1024; print(len(fs), "pictures", sz("**/*.png"), "KB; moving", [sz(f"move/{i}/*.png") for i in range(10)], "time cell", AC, TX)
