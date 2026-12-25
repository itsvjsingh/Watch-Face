"""Runs the finished face in the stand-in watch and draws its screens; checks pictures, errors and left-running changes.

    python tools/akash/show.py     -> previews/akash-watch.png, akash-watch.gif, and the checks
"""
import json, math, os, subprocess, sys
from datetime import datetime, timedelta
from pathlib import Path
from PIL import Image, ImageDraw
import scene as a, scene3 as c
ROOT = Path(__file__).resolve().parents[2]; IMG = ROOT / "faces" / os.environ.get("FACE", "5-akash") / "assets/trex3pro44"
VAL = dict(HUMIDITY=60, WEATHER_CURRENT=22, WEATHER_HIGH=31, WEATHER_LOW=18, STEP=8034, HEART=72, BATTERY=67, CAL=650, SPO2=98, UVI=3, SUN_RISE="07:09", SUN_SET="18:08", DISTANCE="6.2", SEC=36); PCT = dict(STEP=.8, BATTERY=.67)
cache = {}
def pic(n):
    if n not in cache: cache[n] = Image.open(IMG / n).convert("RGBA")
    return cache[n]
def run(times, walk=False, **env): return json.loads(subprocess.run(["node", str(ROOT / "tools/akash/watch.mjs"), json.dumps(times)] + (["walk"] if walk else []), cwd=ROOT, env=dict(os.environ, **{k: str(v) for k, v in env.items()}), capture_output=True, text=True, check=True).stdout)
def draw(s, level="ONLY_NORMAL", frame=5, val=VAL):
    im = Image.new("RGBA", (466, 466), "black"); t = s["time"]; night = not 7 <= t["hour"] < 18; end = []
    def put(n, x, y): p = pic(n); im.alpha_composite(p.crop((max(0, -x), max(0, -y), p.width, p.height)), (max(0, x), max(0, y))) if x > -p.width and y > -p.height else None; return p.width
    for w in s["widgets"]:
        o, k = w["o"], w["type"].split(".")[1]
        if o["show_level"] != "show." + level: continue
        ty = o.get("type", "").split(".")[-1]
        if k == "IMG": put(o["src"], o["x"], o["y"])
        elif k == "IMG_ANIM": put(f"{o['anim_path']}/{o['anim_prefix']}_{frame % o['anim_size']}.png", o["x"], o["y"])
        elif k == "IMG_TIME":
            for p in ("hour", "minute"):
                if p + "_startX" not in o: continue
                x = o[p + "_startX"]
                for ch in f"{t[p]:02d}": x += put(o[p + "_array"][int(ch)], x, o[p + "_startY"]) + o[p + "_space"]
            if "second_startX" in o: x = o["second_startX"]; [x := x + put(o["second_array"][int(ch)], x, o["second_startY"]) + o.get("second_space", 0) for ch in f"{val.get('SEC', 36):02d}"]
        elif k == "IMG_WEEK": put(o["week_en"][t["week"] - 1], o["x"], o["y"])
        elif k == "IMG_DATE":
            if "day_startX" in o:
                x = o["day_startX"]
                for ch in f"{t['day']:02d}": x += put(o["day_en_array"][int(ch)], x, o["day_startY"])
            else: put(o["month_en_array"][t["month"] - 1], o["month_startX"], o["month_startY"])
        elif k == "IMG_LEVEL": put(o["image_array"][val.get("WEATHER", 28 if night else 3) if ty == "WEATHER_CURRENT" else min(4, val["UVI"] // 3) if ty == "UVI" else max(0, math.ceil(val.get(ty + "_PART", PCT[ty]) * len(o["image_array"])) - 1)], o["x"], o["y"])
        elif k == "TEXT_IMG":
            x = o["x"]; tx = str(val[ty])
            if "w" in o: x += max(0, round((o["w"] - sum(pic(o["font_array"][0]).width for _ in tx) - (pic(o["unit_en"]).width if "unit_en" in o else 0)) / 2))
            for ch in tx: x += put(o["negative_image"] if ch == "-" else o["dot_image"] if ch in ":." else o["font_array"][int(ch)], x, o["y"])
            if "unit_en" in o: x += put(o["unit_en"], x, o["y"])
            end.append((ty, o["x"], x, o["y"]))
    m = Image.new("L", (466 * 2,) * 2); ImageDraw.Draw(m).ellipse((0, 0, 931, 931), fill=255); out = Image.new("RGB", (466, 466)); out.paste(im.convert("RGB"), (0, 0), m.resize((466, 466))); return out, end
def pictures(s):
    out = set()
    def f(v):
        if isinstance(v, str) and v.endswith(".png"): out.add(v)
        elif isinstance(v, list): [f(x) for x in v]
        elif isinstance(v, dict): [f(x) for x in v.values()]
    for w in s["widgets"]: f(w["o"]); o = w["o"]; [out.add(f"{o['anim_path']}/{o['anim_prefix']}_{i}.png") for i in range(o.get("anim_size", 0))]
    return out
if __name__ == "__main__":
    bad = []
    # 1. a year of days, four times a day: no errors, every picture there
    t0 = datetime(2026, 12, 18); yr = [(t0 + timedelta(days=d, hours=h, minutes=17)).strftime("%Y-%m-%dT%H:%M") for d in range(0, 366) for h in ((d * 5) % 24, (d * 5 + 12) % 24)]
    names, th = set(), {}
    for s, t in zip(run(yr), yr): names |= pictures(s); bad += s["said"]; th.setdefault(next(w["o"]["src"].split("/")[1].split("_")[0] for w in s["widgets"] if w["o"].get("src", "").startswith("sky/")), []).append(t[:10])
    bad += [n for n in names if not (IMG / n).exists()]; print("year:", {k: (min(v), max(v), len(v)) for k, v in th.items()}, len(names), "pictures")
    # 2. one face left running for 16 days, every 7 minutes, over both changes of scene
    w = run([(datetime(2026, 12, 24) + timedelta(minutes=7 * i)).strftime("%Y-%m-%dT%H:%M") for i in range(16 * 206)], True); bad += w[-1]["said"]; print("left running:", len(w) - 1, "updates,", {s["all"] for s in w}, "items; movement at the end:", [x["anim"] for x in w[-1]["widgets"] if x["type"] == "widget.IMG_ANIM"])
    f = run(["2027-01-08T21:40"])[0]; g = w[[s["time"]["day"] * 10000 + s["time"]["hour"] * 100 + s["time"]["minute"] for s in w].index(82140 if any(s["time"]["day"] == 8 and s["time"]["hour"] == 21 and s["time"]["minute"] == 40 for s in w) else w[-2]["time"]["day"] * 10000 + w[-2]["time"]["hour"] * 100 + w[-2]["time"]["minute"])]
    if g["time"]["minute"] == 40 and draw(f)[0].tobytes() != draw(g)[0].tobytes(): bad.append("left running shows another picture than a fresh start")
    # 3. against the drawing program's own sums
    off = 0
    for i in range(60):
        d = datetime(2026, 12, 18, 0, 0, tzinfo=a.IST) + timedelta(hours=37.3 * i); d = d.replace(second=0, microsecond=0); q = run([d.strftime("%Y-%m-%dT%H:%M")])[0] if i % 6 == 0 else None
        if not q: continue
        for nm, f in (("moon_n", a.moon_alt), ("moon_d", a.moon_alt), ("sun_h", a.sun_alt), ("sun_l", a.sun_alt)):
            for z in q["widgets"]:
                o = z["o"]
                if o.get("src", "").startswith(nm) and o["show_level"] == "show.ONLY_NORMAL": k = a.span(f, d); x = 62 + 342 * (k if k is not None else 0) - o["w"] / 2; off = max(off, abs(x - o["x"])); (bad.append("sky placed wrongly " + str(d)) if k is None or abs(x - o["x"]) > 3 else None)
    print("sun and moon against the drawing program: at most", round(off, 1), "dots apart")
    # 4. widest numbers stay apart
    big = dict(WEATHER_CURRENT=38, WEATHER_HIGH=39, WEATHER_LOW=28, STEP=28888, HEART=188, BATTERY=100, CAL=2888, SPO2=100, UVI=11); _, e = draw(run(["2026-12-24T22:48"])[0], val=big); print("widest:", e)
    if any(x["anim"] not in ("anim.START", "anim.RESUME") for s in w[:-1] for x in s["widgets"] if x["type"] == "widget.IMG_ANIM"): bad.append("standing still when the wrist comes up")
    print("BAD " + str(bad[:6]) if bad else "all ok")
    sh = [("Christmas, night", "2026-12-25T21:45", 0), ("Christmas, dawn", "2026-12-25T06:52", 0), ("Christmas, day", "2026-12-25T11:30", 0), ("Christmas, dim", "2026-12-25T21:45", 1), ("New Year, night", "2026-12-31T23:52", 0), ("New Year, dusk", "2026-12-28T18:28", 0), ("New Year, day", "2027-01-01T10:10", 0), ("New Year, dim", "2026-12-31T23:52", 1), ("Winter, night", "2027-01-17T20:30", 0), ("Winter, morning", "2027-01-12T07:40", 0), ("Winter, day", "2027-01-12T13:15", 0), ("Winter, dim", "2027-01-17T20:30", 1)]
    for nm, lv in (("normal", "ONLY_NORMAL"), ("dim", "ONAL_AOD")):
        im = draw(run([sh[0][1]])[0], lv, 9)[0]; mk = Image.new("L", (932, 932)); ImageDraw.Draw(mk).ellipse((0, 0, 931, 931), fill=255); im.putalpha(mk.resize((466, 466))); im.save(ROOT / f"previews/5-akash-{nm}.png")
    import numpy as np
    print("dim screen lit %:", [round(float((np.array(draw(s, "ONAL_AOD")[0].convert("L")) > 24).sum()) / (3.1416 * 233 ** 2) * 100, 1) for s in run([sh[i][1] for i in (3, 7, 11)])])
    r = run([x[1] for x in sh]); c.sheet([draw(s, "ONAL_AOD" if x[2] else "ONLY_NORMAL", 9)[0] for s, x in zip(r, sh)], [x[0] for x in sh], 4, "akash-watch.png")
