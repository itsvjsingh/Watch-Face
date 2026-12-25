"""Runs Seven Days in the stand-in watch: a year of dates, left running, widest numbers, every weather; draws the previews."""
import os; os.environ["FACE"] = "7-seven-days"
import math, sys
import scenes, show, scene as a, scene3 as c, numpy as np
from datetime import datetime, timedelta
from PIL import Image, ImageDraw
st = lambda d: d.strftime("%Y-%m-%dT%H:%M"); bad = []; names = set(); t0 = datetime(2026, 12, 25)
Y = [t0 + timedelta(days=i // 4, hours=(i * 6 + i // 4 * 5) % 24, minutes=17) for i in range(366 * 4)]; off = 0
for s, t in zip(show.run([st(t) for t in Y]), Y):
    names |= show.pictures(s); bad += s["said"]; src = [w["o"].get("src", "") for w in s["widgets"]]; ist = t.replace(tzinfo=a.IST); alt = a.sun_alt(ist)
    if f"day/n{t.weekday()}.png" not in src or f"day/{'q' if t.hour >= 22 or t.hour < 6 else 'd'}{t.weekday()}.png" not in src: bad.append(("wrong day", t))
    aod = [w["o"].get("type") for w in s["widgets"] if w["o"].get("show_level") == "show.ONAL_AOD"]
    q = not 6 <= t.hour < 22
    if (q and sorted(filter(None, aod)) != ["type.BATTERY", "type.BATTERY", "type.HEART"]) or (not q and "type.STEP" not in aod): bad.append(("night screen", t, aod))
    if abs(alt + 5) > 1 and ("night.png" in src) != (alt < -5): bad.append(("night", t, alt))
    ty = {w["o"].get("type") for w in s["widgets"]}
    if abs(alt) > 1 and (f"type.SUN_{'SET' if alt > 0 else 'RISE'}" not in ty or f"type.SUN_{'RISE' if alt > 0 else 'SET'}" in ty): bad.append(("sun", t, alt))
bad += [n for n in names if not (show.IMG / n).exists()]; print("year:", len(names), "pictures used; not used:", sorted({str(p.relative_to(show.IMG)) for p in show.IMG.rglob("*.png")} - names)[:12])
w = show.run([st(t0 + timedelta(minutes=7 * i)) for i in range(206 * 15)], True); bad += w[-1]["said"]; n = {s["all"] for s in w}; print("left running 15 days:", len(w) - 1, "updates,", n, "items")
if any(x["anim"] not in ("anim.START", "anim.RESUME") for s in w[:-1] for x in s["widgets"] if x["type"] == "widget.IMG_ANIM"): bad.append("standing still when the wrist comes up")
if any(x["anim"] in ("anim.START", "anim.RESUME") for x in w[-1]["widgets"] if x["type"] == "widget.IMG_ANIM"): bad.append("never stops")
for i in (400, 1777, 3088): e = w[i]["time"]; f = show.run(["%04d-%02d-%02dT%02d:%02d" % tuple(e[k] for k in ("year", "month", "day", "hour", "minute"))])[0]; bad += [] if show.draw(f)[0].tobytes() == show.draw(w[i])[0].tobytes() else ["left running differs"]
# heart colours and rain, changing all the time while the face runs
RAIN = {1: 1, 5: 1, 7: 1, 12: 1, 19: 1, 27: 1, 10: 2, 15: 2, 18: 2, 20: 2, 21: 2, 24: 2}
vary = show.run([st(t0 + timedelta(minutes=11 * i)) for i in range(131 * 29)], True, VARY=1); bad += vary[-1]["said"]; seen = set()
for s in vary[:-1]:
    t = s["time"]; z = sum(t["last"] >= k for k in (100, 120, 140, 160)); r = RAIN.get(t["curAirIconIndex"], 0); names |= show.pictures(s); hs = [x["o"]["font_array"][0] for x in s["widgets"] if x["o"].get("type") == "type.HEART" and x["type"] == "widget.TEXT_IMG" and x["o"]["show_level"] == "show.ONLY_NORMAL"]; ic = [x["o"]["src"] for x in s["widgets"] if x["o"].get("src", "").startswith("heart/")]; an = [x["o"]["anim_path"] for x in s["widgets"] if x["type"] == "widget.IMG_ANIM"]; seen.add((z, r))
    if hs != [f"heart/{z}/0.png"] or ic != [f"heart/{z}.png"]: bad.append(("heart", t["last"], hs, ic))
    bl = [x["o"]["src"] for x in s["widgets"] if x["o"].get("src", "").startswith("beat_q/")]; want = [] if 6 <= t["hour"] < 22 else [f"beat_q/{max(0, min(15, math.floor((t['last'] - 40) / 140 * 16 + .5) - 1))}.png"]
    if bl != want: bad.append(("heart line", t["last"], bl, want))
    if len(an) != 1 or an[0].startswith("rain/") != (r > 0) or (r and an[0] != f"rain/{r}"): bad.append(("rain", t["curAirIconIndex"], an))
    if any(x["anim"] not in ("anim.START", "anim.RESUME") for x in s["widgets"] if x["type"] == "widget.IMG_ANIM"): bad.append("standing still after a change")
bad += [n for n in names if not (show.IMG / n).exists()]; print("heart colours x rain seen:", len(seen), "of 15")
V = show.VAL; big = dict(V, STEP=28888, HEART=188, CAL=2888, SPO2=100, BATTERY=100, WEATHER_CURRENT=-18, WEATHER_HIGH=38, WEATHER_LOW=-18, UVI=11, DISTANCE="28.88", SUN_SET="18:48", SUN_RISE="06:48", SEC=48, STEP_PART=1, BATTERY_PART=1); low = dict(V, BATTERY=12, BATTERY_PART=.12, WEATHER=5, STEP=640, STEP_PART=.06, DISTANCE="0.5", CAL=88); mid = dict(V, BATTERY=34, BATTERY_PART=.34)
S = [("Monday", "2026-12-28T10:08", 0, dict(V, WEATHER=0)), ("Tuesday", "2026-12-29T07:50", 0, V), ("Wednesday, rain", "2026-12-30T10:08", 0, dict(V, WEATHER=5, HEART=112)), ("Thursday", "2026-12-31T17:45", 0, V), ("Friday", "2026-12-25T16:20", 0, dict(V, WEATHER=4)), ("Saturday", "2026-12-26T10:08", 0, V), ("Sunday, thunderstorm", "2026-12-27T13:26", 0, dict(V, WEATHER=15, HEART=148)), ("Friday, night", "2026-12-25T21:45", 0, V),
     ("Saturday, night, half Moon", "2027-01-16T20:15", 0, V), ("Dim, Friday", "2026-12-25T21:45", 1, V), ("Dim, Saturday", "2026-12-26T10:08", 1, V), ("Dim, Sunday", "2026-12-27T19:30", 1, dict(V, WEATHER=0)), ("Longest numbers", "2026-12-30T20:48", 0, big), ("Battery low", "2026-12-28T10:08", 0, low), ("Dim, longest numbers", "2026-12-30T20:48", 1, big), ("Battery 34 %, crescent", "2027-01-11T19:20", 0, dict(mid, WEATHER=27, HEART=128))]
R = [show.run([x[1]], HEART=x[3]["HEART"], **({"WEATHER": x[3]["WEATHER"]} if "WEATHER" in x[3] else {}))[0] for x in S]; ims = [show.draw(s, "ONAL_AOD" if x[2] else "ONLY_NORMAL", 0, x[3])[0] for s, x in zip(R, S)]; c.sheet(ims[:12], [x[0] for x in S[:12]], 4, "seven-days-watch.png")
o = Image.new("RGB", (4 * 480, 480), "#2b2d31"); [o.paste(m, (i * 480 + 7, 7)) for i, m in enumerate(ims[12:])]; o.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/seven-extra.png")
for k, i in (("normal", 5), ("dim", 9)): q = ims[i].copy(); m = Image.new("L", (932, 932)); ImageDraw.Draw(m).ellipse((0, 0, 931, 931), fill=255); q.putalpha(m.resize((466, 466))); q.save(show.ROOT / f"previews/7-seven-days-{k}.png"); k == "normal" and q.resize((324, 324), Image.LANCZOS).save(show.IMG / "preview.png")
print("widest:", [e for e in show.draw(R[12], val=big)[1]]); print("dim: lit %, light sum", [(d, round(float((np.array(m.convert("L")) > 24).sum()) / 1705.54, 1), int(np.array(m.convert("L"), float).sum() / 255)) for d in range(7) for m in [show.draw(show.run([f"2026-12-{21 + d}T21:45"])[0], "ONAL_AOD")[0]]])
print("BAD", len(bad), bad[:6]) if bad else print("all ok")
