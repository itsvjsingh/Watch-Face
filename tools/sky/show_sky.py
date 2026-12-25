"""Runs Live Sky in the stand-in watch: a year of dates, every weather, left running, widest numbers; draws the previews.

    python tools/sky/show_sky.py [extra.png]
"""
import os; os.environ["FACE"] = "8-live-sky"
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "akash"))
import scene as a, scene3 as c, show
import numpy as np
from PIL import Image, ImageDraw
st = lambda d: d.strftime("%Y-%m-%dT%H:%M"); bad = []; names = set(); t0 = datetime(2026, 12, 25); DARK, SKIES = {4, 5, 6, 7}, 10
KIND = {**{i: 5 for i in (15, 20)}, **{i: 4 for i in (1, 5, 7, 10, 12, 18, 19, 21, 24, 27)}, **{i: 7 for i in (2, 6, 8, 9, 16)}, **{i: 6 for i in (11, 13, 14, 17, 22, 23)}}
def want(i, alt, h):
    if i in KIND: return KIND[i]
    if alt < -5: return 9 if i in (0, 4, 26) else 8
    if i == 4: return 3
    if alt <= 8: return 1 if h < 12 else 2
    return 3 if i in (0, 26) else 0
def cross(t, up, step):
    while (a.sun_alt(t) > 0) == up: t += timedelta(minutes=step)
    return t
def check(s, t, i, deep=False):
    """One screen against its own sums. i = the weather the watch tells, or -1."""
    global names; names |= show.pictures(s); ws = s["widgets"]; alt = a.sun_alt(t.replace(tzinfo=a.IST)); quiet = t.hour >= 22 or t.hour < 6; edge = min(abs(alt + 5), abs(alt - 8)) < .6
    lv = {w["o"]["show_level"]: w["o"]["image_array"] for w in ws if w["type"] == "widget.IMG_LEVEL" and w["o"]["image_array"][0].startswith("sky_")}; l = "q" if quiet else "d"
    if not edge and (lv["show.ONLY_NORMAL"] != [f"sky_n/{want(k, alt, t.hour)}.png" for k in range(29)] or lv["show.ONAL_AOD"] != [f"sky_{l}/{want(k, alt, t.hour)}.png" for k in range(29)]): bad.append(("sky", t))
    an = [w["o"]["anim_path"] for w in ws if w["type"] == "widget.IMG_ANIM"]
    if not edge and an != ([f"move/{want(i, alt, t.hour)}"] if i >= 0 else []): bad.append(("moving", t, i, an))
    ni = [w["o"]["image_array"] for w in ws if w["type"] == "widget.IMG_LEVEL" and "night.png" in w["o"]["image_array"]]
    if abs(alt + 5) > .6 and ([[("night.png" if want(k, alt, t.hour) in DARK else "none.png") for k in range(29)]] if alt < -5 else []) != ni: bad.append(("night", t))
    aod = sorted(w["o"]["type"] for w in ws if w["type"] == "widget.TEXT_IMG" and w["o"]["show_level"] == "show.ONAL_AOD")
    if (aod == ["type.BATTERY", "type.HEART", "type.WEATHER_CURRENT"]) != quiet: bad.append(("night screen", t, aod))
    if deep and abs(alt) > 1:
        z = t.replace(tzinfo=a.IST); up = alt > 0; p = cross(z, up, -1); q = cross(z, up, 1); u = (z - p) / (q - p) * 25; ar = [w["o"]["src"] for w in ws if w["o"].get("src", "").startswith("arc_n/") and "_" in w["o"]["src"][6:]]; k = int(ar[0].split("_")[2][:-4])
        if ("day" in ar[0]) != up or abs(k + .5 - u) > .62: bad.append(("way", t, ar, u))
Y = [t0 + timedelta(days=i // 4, hours=(i * 6 + i // 4 * 5) % 24, minutes=17) for i in range(366 * 4)]; G = [(k, datetime(2026, 12, 25, h, 10)) for k in range(29) for h in (3, 7, 12, 17, 20, 23)]; L = [t0 + timedelta(minutes=7 * i) for i in range(206 * 15)]; VA = [t0 + timedelta(minutes=11 * i) for i in range(131 * 29)]
with ThreadPoolExecutor(4) as ex:
    jy, jl, jv = ex.submit(show.run, [st(t) for t in Y], False, WEATHER=3), ex.submit(show.run, [st(t) for t in L], True), ex.submit(show.run, [st(t) for t in VA], True, VARY=1); jg = [ex.submit(show.run, [st(t) for k, t in G if k == i], False, WEATHER=i) for i in range(29)]
year, left, vary, grid = jy.result(), jl.result(), jv.result(), [j.result() for j in jg]
for n, (s, t) in enumerate(zip(year, Y)): check(s, t, 3, n % 7 == 0); bad += s["said"]
for i, r in enumerate(grid):
    for s, (k, t) in zip(r, [g for g in G if g[0] == i]): check(s, t, i); bad += s["said"]
bad += left[-1]["said"] + vary[-1]["said"]
for s, t in zip(left, L): check(s, t, -1)
seen = set()
for s, t in zip(vary, VA):
    m = s["time"]; check(s, t, m["curAirIconIndex"]); z = sum(m["last"] >= k for k in (100, 120, 140, 160)); hs = [x["o"]["font_array"][0] for x in s["widgets"] if x["o"].get("type") == "type.HEART" and x["type"] == "widget.TEXT_IMG" and x["o"]["show_level"] == "show.ONLY_NORMAL"]; ic = [x["o"]["src"] for x in s["widgets"] if x["o"].get("src", "").startswith("heart/")]; seen.add((z, m["curAirIconIndex"]))
    if hs != [f"heart/{z}/0.png"] or ic != [f"heart/{z}.png"]: bad.append(("heart", m["last"], hs, ic))
    if any(x["anim"] not in ("anim.START", "anim.RESUME") for x in s["widgets"] if x["type"] == "widget.IMG_ANIM"): bad.append(("standing still when the wrist comes up", t))
if any(x["anim"] in ("anim.START", "anim.RESUME") for x in vary[-1]["widgets"] if x["type"] == "widget.IMG_ANIM"): bad.append("never stops")
bad += [n for n in names if not (show.IMG / n).exists()]; print("pictures used:", len(names), "of", len(list(show.IMG.rglob("*.png"))), "; heart x weather seen:", len(seen), "of 145; items", {s["all"] for s in left} | {s["all"] for s in vary})
V = show.VAL; hi = dict(V, STEP=28888, HEART=188, CAL=2888, SPO2=100, BATTERY=100, WEATHER_CURRENT=-18, WEATHER_HIGH=38, WEATHER_LOW=-18, UVI=11, HUMIDITY=100, SUN_SET="18:48", SUN_RISE="06:48", BATTERY_PART=1)
S = [("Sunrise", "2026-12-25T07:24", 0, 3, V), ("Sunny", "2026-12-25T10:08", 0, 3, V), ("Cloudy", "2026-12-25T12:20", 0, 0, dict(V, HEART=112)), ("Rain", "2026-12-25T14:36", 0, 7, V), ("Thunderstorm", "2026-12-25T15:50", 0, 15, dict(V, HEART=148)), ("Sunset", "2026-12-25T17:52", 0, 3, V), ("Fog", "2026-12-25T08:45", 0, 13, V), ("Snow", "2026-12-25T11:30", 0, 8, V), ("Clear night", "2026-12-25T21:45", 0, 28, V), ("Cloudy night", "2026-12-25T23:00", 0, 26, V), ("Dim, cloudy", "2026-12-25T12:20", 1, 0, V), ("Dim, after 22:00", "2026-12-25T23:20", 1, 28, V),
     ("Longest", "2026-12-30T20:48", 0, 20, hi), ("Dim longest", "2026-12-30T20:48", 1, 19, hi), ("Rain at night", "2026-12-28T20:08", 0, 24, dict(V, HEART=128)), ("Snow at night", "2027-01-11T19:20", 0, 16, dict(V, BATTERY=34, BATTERY_PART=.34, HEART=168)), ("Dim sunrise", "2026-12-28T07:20", 1, 3, V), ("Dim rain", "2026-12-28T15:20", 1, 7, V), ("Dim night, longest", "2026-12-28T22:48", 1, 26, hi), ("No weather yet", "2026-12-28T12:00", 0, 25, dict(V, BATTERY=12, BATTERY_PART=.12, STEP=64, CAL=8))]
R = [show.run([x[1]], HEART=x[4]["HEART"], WEATHER=x[3])[0] for x in S]; D = [show.draw(s, "ONAL_AOD" if x[2] else "ONLY_NORMAL", 9, dict(x[4], WEATHER=x[3])) for s, x in zip(R, S)]; ims = [d[0] for d in D]; c.sheet(ims[:12], [x[0] for x in S[:12]], 4, "live-sky-watch.png")
o = Image.new("RGB", (4 * 480, 960), "#2b2d31"); [o.paste(m, (i % 4 * 480 + 7, i // 4 * 480 + 7)) for i, m in enumerate(ims[12:])]; o.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/live-sky-extra.png")
for k, i in (("normal", 1), ("dim", 10)): q = ims[i].copy(); m = Image.new("L", (932, 932)); ImageDraw.Draw(m).ellipse((0, 0, 931, 931), fill=255); q.putalpha(m.resize((466, 466))); q.save(show.ROOT / f"previews/8-live-sky-{k}.png"); k == "normal" and q.resize((324, 324), Image.LANCZOS).save(show.IMG / "preview.png")
print("widest:", D[12][1]); P = lambda m: round(float((((np.array(m, float) / 255) ** 2.2) @ np.array([1, 1, 1.8])).sum() / 3.8 / 170554 * 100), 1); print("power, % of a white screen:", {S[i][0]: P(ims[i]) for i in range(20)})
print("BAD", len(bad), bad[:6]) if bad else print("all ok")
