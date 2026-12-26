"""Runs Summit Day in the stand-in watch: two years of dates, a week left running with the steps growing, widest numbers; draws the previews.

    python tools/climb/show_climb.py [extra.png]
"""
import os; os.environ["FACE"] = "10-summit-day"
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "akash"), str(Path(__file__).resolve().parent)]
import runpy, scene as a, scene3 as c, show
import numpy as np
from PIL import Image, ImageDraw
JOBS = runpy.run_path(str(Path(__file__).parent / "build.py"))["JOBS"]; os.environ["FACE"] = "10-summit-day"   # the other build script sets its own
st = lambda d: d.strftime("%Y-%m-%dT%H:%M"); bad = []; names = set(); worst = 0
def check(s, t, steps):
    global names, worst; names |= show.pictures(s); bad.extend(s["said"][:1]); up = a.sun_alt(t.replace(tzinfo=a.IST)); want = min(100, steps // 100)
    for l, lv in (("n", "ONLY_NORMAL"), ("d", "ONAL_AOD")):
        ws = [w["o"] for w in s["widgets"] if w["o"]["show_level"] == "show." + lv]; src = [o["src"] for o in ws if "src" in o]; ty = {o.get("type", "").split(".")[-1] for o in ws}
        if f"route_{l}/{want}.png" not in src or f"high_{l}/{want}.png" not in src: bad.append(("climber", t, want, [x for x in src if x.startswith("route")]))
        if not {"HEART", "BATTERY", "WEATHER_CURRENT", "STEP"} | ({"SPO2"} if l == "n" else set()) <= ty or not any("hour_array" in o for o in ws): bad.append(("missing on the screen", l, t))
        if l == "n" and abs(up) > 1 and ("SUN_SET" in ty) != (up > 0): bad.append(("next", t))
        if l == "n":
            sky, mt = [int(x.split("/")[1][:-4]) for x in src if x.startswith(("sky/", "mountain/"))]; az, el, moon = JOBS[sky]
            if sky != mt: bad.append(("sky and mountain differ", t))
            if (moon is None) != (up > -6.8) and abs(up + 6.8) > .5: bad.append(("night or day", t, up))
            if moon is None: worst = max(worst, abs(el - up)); bad.append(("sun on the wrong side", t)) if abs(up) < 25 and (az < 180) != (t.hour < 12) else None
Y = [datetime(2026, 12, 25) + timedelta(days=i, hours=(i * 7) % 24, minutes=(i * 13) % 60) for i in range(731)]; L = [datetime(2026, 12, 25) + timedelta(minutes=7 * i) for i in range(206 * 6)]; E = (0, 99, 100, 4999, 9999, 10000, 28888)
with ThreadPoolExecutor(4) as ex:
    n = len(Y) // 2; p = [ex.submit(show.run, [st(t) for t in Y[:n]]), ex.submit(show.run, [st(t) for t in Y[n:]]), ex.submit(show.run, [st(t) for t in L], True, WALK=1)] + [ex.submit(show.run, [st(Y[9])], False, STEPS=e) for e in E]; q = [x.result() for x in p]
for s, t in zip(q[0] + q[1], Y): check(s, t, 8034)
for s, t in zip(q[2], L): check(s, t, round(max(0, t.hour * 60 + t.minute - 360) * 11.5))
for s, e in zip(q[3:], E): check(s[0], Y[9], e)
if any(x["anim"] not in ("anim.START", "anim.RESUME") for s in q[2][:-1] for x in s["widgets"] if x["type"] == "widget.IMG_ANIM"): bad.append("standing still when the wrist comes up")
if any(x["anim"] in ("anim.START", "anim.RESUME") for x in q[2][-1]["widgets"] if x["type"] == "widget.IMG_ANIM"): bad.append("never stops")
bad += [n for n in names if not (show.IMG / n).exists()]; late = show.run([st(Y[0]), st(Y[0] + timedelta(minutes=1))], True, LATE=1)[-1]; (late["touched"] or late["threw"]) and bad.append(("changes the screen after it was put away", late))
print("items at most", max(s["all"] for s in q[2]), "; the light against the real sun: at most", round(worst, 1), "degrees off")
V = lambda s, **k: dict(show.VAL, STEP=s, **k); hi = V(28888, HEART=188, BATTERY=100, WEATHER_CURRENT=-18, SPO2=100)
S = [("Before dawn", "2026-12-25T06:34", 0, 28, 0, 0), ("Sunrise", "2026-12-25T07:20", 0, 3, 640, 0), ("Morning", "2026-12-25T10:36", 0, 3, 2875, 0), ("Afternoon", "2026-12-25T15:36", 0, 0, 5460, 0), ("Sunset", "2026-12-25T17:50", 0, 3, 8034, 0), ("Evening", "2026-12-25T21:45", 0, 28, 10240, 0), ("Dim in the evening", "2026-12-25T19:08", 1, 1, 7210, 0), ("Dim at night", "2026-12-25T22:36", 1, 28, 10240, 0), ("Longest", "2026-12-30T20:48", 0, 20, 28888, hi), ("Dim longest", "2026-12-30T20:48", 1, 19, 28888, hi), ("June noon", "2027-06-21T12:30", 0, 7, 4310, 0), ("New moon", "2027-01-07T23:20", 0, 28, 9900, 0), ("Dusk", "2027-06-21T19:30", 0, 3, 6800, 0), ("March", "2027-03-21T06:50", 0, 3, 100, 0), ("Dim, new day", "2026-12-26T00:12", 1, 3, 0, 0), ("Noon", "2027-01-15T12:44", 0, 4, 5100, 0)]
R = [show.run([x[1]], STEPS=x[4])[0] for x in S]; D = [show.draw(s, "ONAL_AOD" if x[2] else "ONLY_NORMAL", 9, dict(x[5] or V(x[4]), WEATHER=x[3])) for s, x in zip(R, S)]; ims = [d[0] for d in D]; c.sheet(ims[:8], [x[0] for x in S[:8]], 4, "summit-day-watch.png")
o = Image.new("RGB", (4 * 480, 960), "#2b2d31"); [o.paste(m, (i % 4 * 480 + 7, i // 4 * 480 + 7)) for i, m in enumerate(ims[8:])]; o.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/summit-extra.png")
for k, i in (("normal", 4), ("dim", 7)): q = ims[i].copy(); m = Image.new("L", (932, 932)); ImageDraw.Draw(m).ellipse((0, 0, 931, 931), fill=255); q.putalpha(m.resize((466, 466))); q.save(show.ROOT / f"previews/10-summit-day-{k}.png"); k == "normal" and q.resize((324, 324), Image.LANCZOS).save(show.IMG / "preview.png")
print("widest:", D[8][1]); P = lambda m: round(float((((np.array(m, float) / 255) ** 2.2) @ np.array([1, 1, 1.8])).sum() / 3.8 / 170554 * 100), 1); print("power, % of a white screen:", {S[i][0]: P(ims[i]) for i in range(16)})
print("BAD", len(bad), bad[:6]) if bad else print("all ok")
