"""Runs One Turn in the stand-in watch: two years of dates, left running, the day's record, widest numbers; draws the previews.

    python tools/turn/show_turn.py [extra.png]
"""
import os; os.environ["FACE"] = "9-one-turn"
import json, math, re, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "akash"), str(Path(__file__).resolve().parent)]
import scene as a, scene3 as c, show, earth
import numpy as np
from PIL import Image, ImageDraw
st = lambda d: d.strftime("%Y-%m-%dT%H:%M"); bad = []; names = set(); worst = 0; home = np.array([math.cos(math.radians(19.1)) * math.cos(math.radians(72.9)), math.cos(math.radians(19.1)) * math.sin(math.radians(72.9)), math.sin(math.radians(19.1))])
def check(s, t, rec):
    global names, worst; names |= show.pictures(s); bad.extend(s["said"][:1]); slot = (t.hour * 60 + t.minute) // 15; up = a.sun_alt(t.replace(tzinfo=a.IST)); f = {}
    for l, lv in (("n", "ONLY_NORMAL"), ("d", "ONAL_AOD")):
        ws = [w["o"] for w in s["widgets"] if w["o"]["show_level"] == "show." + lv]; src = [o["src"] for o in ws if "src" in o]; r = [int(x.split("/")[1].split("_")[0]) for x in src if x.startswith("ring_")]
        if r != (list(range(slot)) if l == "n" else []) and rec: bad.append(("ring", t, r[-3:]))
        if not rec and r: bad.append(("ring without a record", t))
        if abs(up) > 1 and ([x for x in src if x.startswith("now_")][0].endswith("sun.png")) != (up > 0): bad.append(("sun or moon", t))
        ty = {o.get("type", "").split(".")[-1] for o in ws}
        if abs(up) > 1 and ("SUN_SET" in ty) != (up > 0): bad.append(("next", t))
        if not {"HEART", "BATTERY", "WEATHER_CURRENT"} | ({"STEP", "SPO2"} if l == "n" else set()) <= ty or not any("hour_array" in o for o in ws): bad.append(("missing on the screen", l, t))
        f[l] = [x for x in src if x.startswith("earth_")][0]
    k = int(f["n"].split("/")[1][:-4]); sea = k // 48; h = (k % 48) / 2 + .25; m = [355, 81, 172][sea]; alt = math.degrees(math.asin(home @ earth.sun(m, h))); real = math.degrees(math.asin(home @ earth.sun(t.timetuple().tm_yday, t.hour + t.minute / 60)))
    if not (alt < -20 and real < -20): worst = max(worst, abs(alt - real))
Y = [datetime(2026, 12, 25) + timedelta(days=i, hours=(i * 7) % 24, minutes=(i * 13) % 60) for i in range(731)]; L = [datetime(2026, 12, 25) + timedelta(minutes=7 * i) for i in range(206 * 5)]
with ThreadPoolExecutor(4) as ex:
    n = len(Y) // 2; p = [ex.submit(show.run, [st(t) for t in Y[:n]], False, TODAY=1), ex.submit(show.run, [st(t) for t in Y[n:]], False, TODAY=1), ex.submit(show.run, [st(t) for t in L], True, TODAY=1), ex.submit(show.run, [st(t) for t in Y[:99]], False)]; q = [x.result() for x in p]
for s, t in zip(q[0] + q[1], Y): check(s, t, True)
for s, t in zip(q[2], L): check(s, t, True)
for s, t in zip(q[3], Y): check(s, t, False)
for e in (1, 5):   # the record by the minute or every five minutes: a whole day, each quarter of an hour just begun
    d = [datetime(2026, 12, 26) + timedelta(minutes=15 * i + i % 15) for i in range(96)]; [check(x, t, True) for x, t in zip(show.run([st(t) for t in d], False, TODAY=1, EVERY=e), d)]
if any(x["anim"] not in ("anim.START", "anim.RESUME") for s in q[2][:-1] for x in s["widgets"] if x["type"] == "widget.IMG_ANIM"): bad.append("standing still when the wrist comes up")
if any(x["anim"] in ("anim.START", "anim.RESUME") for x in q[2][-1]["widgets"] if x["type"] == "widget.IMG_ANIM"): bad.append("never stops")
bad += [n for n in names if not (show.IMG / n).exists()]; print("items at most", max(s["all"] for s in q[2]), "; the Earth's light against the real Sun at home: at most", round(worst, 1), "degrees off")
V = show.VAL; hi = dict(V, STEP=28888, HEART=188, BATTERY=100, WEATHER_CURRENT=-18)
S = [("Before dawn", "2026-12-25T05:58", 0, 28, V), ("Sunrise", "2026-12-25T07:20", 0, 3, V), ("Morning", "2026-12-25T10:36", 0, 3, V), ("Afternoon", "2026-12-25T15:36", 0, 0, V), ("Sunset", "2026-12-25T18:02", 0, 3, V), ("Evening", "2026-12-25T21:45", 0, 28, V), ("Dim by day", "2026-12-25T13:08", 1, 0, V), ("Dim at night", "2026-12-25T22:36", 1, 28, V), ("Longest", "2026-12-30T20:48", 0, 20, hi), ("Dim longest", "2026-12-30T20:48", 1, 19, hi), ("June noon", "2027-06-21T12:30", 0, 7, V), ("Just after midnight", "2027-06-21T00:20", 0, 28, V), ("June sunset", "2027-06-21T19:10", 0, 3, V), ("March sunrise", "2027-03-21T06:50", 0, 3, V), ("Dim sunset", "2026-12-25T18:02", 1, 3, V), ("Half moon", "2027-01-15T20:10", 0, 28, V)]
R = [show.run([x[1]], TODAY=1)[0] for x in S]; D = [show.draw(s, "ONAL_AOD" if x[2] else "ONLY_NORMAL", 9, dict(x[4], WEATHER=x[3])) for s, x in zip(R, S)]; ims = [d[0] for d in D]; c.sheet(ims[:8], [x[0] for x in S[:8]], 4, "one-turn-watch.png")
o = Image.new("RGB", (4 * 480, 960), "#2b2d31"); [o.paste(m, (i % 4 * 480 + 7, i // 4 * 480 + 7)) for i, m in enumerate(ims[8:])]; o.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/one-turn-extra.png")
for k, i in (("normal", 2), ("dim", 7)): q = ims[i].copy(); m = Image.new("L", (932, 932)); ImageDraw.Draw(m).ellipse((0, 0, 931, 931), fill=255); q.putalpha(m.resize((466, 466))); q.save(show.ROOT / f"previews/9-one-turn-{k}.png"); k == "normal" and q.resize((324, 324), Image.LANCZOS).save(show.IMG / "preview.png")
print("widest:", D[8][1]); P = lambda m: round(float((((np.array(m, float) / 255) ** 2.2) @ np.array([1, 1, 1.8])).sum() / 3.8 / 170554 * 100), 1); print("power, % of a white screen:", {S[i][0]: P(ims[i]) for i in range(16)})
print("BAD", len(bad), bad[:6]) if bad else print("all ok")
