"""Runs Tide in the stand-in watch: two years of dates, a week left running, the tide against tools/tide/tide.py, widest numbers; draws the previews.

    python tools/tide/show_tide.py [extra.png]
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "akash"), str(Path(__file__).resolve().parent)]
os.environ["FACE"] = "11-tide"
import scene as a, scene3 as c, show, tide
import numpy as np
from PIL import Image, ImageDraw
Y0, STEP, LEVELS, DSTEP = 100, 4, 55, 2; st = lambda d: d.strftime("%Y-%m-%dT%H:%M")
def should(t): return next(q for q in tide.turns(t, t + timedelta(hours=26), 1) if q[0] >= t)
if __name__ == "__main__":
    bad = []; names = set(); off = [0, 0, 0.]
    def check(s, t, nx):
        global names; names |= show.pictures(s); bad.extend(s["said"][:1]); up = a.sun_alt(t.replace(tzinfo=a.IST)); h = tide.height(t); lv = max(0, min(LEVELS - 1, ((632 - 88 * h) / 2 - Y0) / STEP))
        for l, sc in (("n", "ONLY_NORMAL"), ("d", "ONAL_AOD")):
            ws = [w["o"] for w in s["widgets"] if w["o"]["show_level"] == "show." + sc]; src = [o["src"] for o in ws if "src" in o]; ty = {o.get("type", "").split(".")[-1] for o in ws}; big = [o for o in ws if "hour_array" in o and not o["hour_array"][0].startswith("wet")]; under = [o for o in ws if "hour_array" in o and o["hour_array"][0].startswith("wet")]; sw = [x for x in src if x.startswith("wet_")]; bad.extend([("time under water", t)] if l == "n" and (len(under) + (len(sw) == 4) != 1 or (sw and "".join(x[:-4].split("_")[-1] for x in sw) != t.strftime("%H%M"))) else [])
            if len(big) != 1 or not {"HEART", "BATTERY", "WEATHER_CURRENT", "STEP"} | ({"SPO2"} if l == "n" else set()) <= ty: bad.append(("missing on the screen", l, t)); continue
            k = int(big[0]["hour_array"][0].split("/")[1].split("_")[0]) * (DSTEP if l == "d" else 1); off[0] = max(off[0], abs(k - lv)) if l == "n" else off[0]
            if int(big[0]["minute_array"][0].split("/")[1].split("_")[0]) * (DSTEP if l == "d" else 1) != k: bad.append(("hours and minutes at two heights", t))
            if abs(k - lv) > (1.6 if l == "d" else .55): bad.append(("water height", l, t, k, lv))
            num = "".join({"colon": ":", "dot": "."}.get(x.split("/")[1][:-4], x.split("/")[1][:-4]) for x in src if x.startswith("n27_")); T = datetime.strptime(num[:5], "%H:%M"); m = nx[0].hour * 60 + nx[0].minute; d = abs(T.hour * 60 + T.minute - m); d = min(d, 1440 - d); far = abs((nx[0] - t).total_seconds()) > 600; off[1] = max(off[1], d * far); off[2] = max(off[2], far * abs(float(num[5:-1]) - max(0, nx[1])))
            if d > 6 and abs((nx[0] - t).total_seconds()) > 600: bad.append(("next turn", t, num, nx))
            if (f"word_{l}/HIGH.png" in src) != (nx[2] == "HIGH") and (nx[0] - t).total_seconds() > 600: bad.append(("high or low", t))
            if l == "n" and abs(up) > 1 and ("SUN_SET" in ty) != (up > 0): bad.append(("sunset or sunrise", t))
        if min(w["o"].get("y", 0) for w in s["widgets"]) <= -110: bad.append(("a picture wholly off the screen", t))
    Y = [datetime(2026, 12, 25) + timedelta(days=i, hours=(i * 7) % 24, minutes=(i * 13) % 60) for i in range(731)]; L = [datetime(2026, 12, 25) + timedelta(minutes=7 * i) for i in range(206 * 7)]
    with ThreadPoolExecutor(3) as ex, ProcessPoolExecutor(4) as px:
        n = len(Y) // 2; q = [x.result() for x in [ex.submit(show.run, [st(t) for t in Y[:n]]), ex.submit(show.run, [st(t) for t in Y[n:]]), ex.submit(show.run, [st(t) for t in L], True, LATE=1)]]; nx = list(px.map(should, Y + L, chunksize=60))
    for s, t, z in zip(q[0] + q[1], Y, nx): check(s, t, z)
    for s, t, z in zip(q[2], L, nx[len(Y):]): check(s, t, z)
    if q[2][-1]["touched"] or q[2][-1]["threw"]: bad.append("changes the screen after it was put away")
    if any(x["anim"] not in ("anim.START", "anim.RESUME") for s in q[2][:-2] for x in s["widgets"] if x["type"] == "widget.IMG_ANIM"): bad.append("standing still when the wrist comes up")
    if any(x["anim"] in ("anim.START", "anim.RESUME") for x in q[2][-2]["widgets"] if x["type"] == "widget.IMG_ANIM"): bad.append("never stops")
    if any(sum(x["type"] == "widget.IMG_ANIM" for x in s["widgets"]) != 2 for q_ in q for s in q_ if "widgets" in s): bad.append("not two moving pictures")
    mv = show.run(["2026-12-26T10:24"], TICKS=140); fr = [[w["o"]["src"] for w in s["widgets"] if w["o"].get("src", "").startswith("wet_")] for s in mv]; print("sways", sum(map(bool, fr)), "pictures long")
    if [len(x) for x in fr] != [4] * 96 + [0] * 45 or any(m["said"] for m in mv): bad.append(("sway", [len(x) for x in fr], mv[-1]["said"]))
    def due(t): m = t.hour * 60 + t.minute; f = m // 4; return f % 3 if m % 4 == (f * 3 + f // 5) % 4 else None
    day = [datetime(2026, 12, 26) + timedelta(minutes=i) for i in range(1440)]; seen = {}; many = sum(due(t) is not None for t in day); bad.extend([("visits a day", many)] if many != 360 else [])
    T = [(t, ("orca", "turtle", "fish")[due(t)] if 12 <= t.hour < 14 else "flamingo" if t.hour == 17 else "none") if due(t) is not None else (t, "none") for t in day if (t.hour, t.minute) >= (17, 30) and t.hour == 17 or (12 <= t.hour < 14 and t.minute < 24) or (t.hour == 19 and t.minute < 12)] + [(datetime(2027, 8, 20, 8, m), "egret" if due(datetime(2027, 8, 20, 8, m)) is not None else "none") for m in range(12)]
    out = [show.run([st(t)], TICKS=140) for t, _ in T]
    for (t, want), run_ in zip(T, out):
        z = [[w["o"] for w in s["widgets"] if w["o"].get("src", "").startswith("life/")] for s in run_]; got = z[0][0]["src"].split("/")[1].split("_")[0] if z[0] else "none"; seen[got] = seen.get(got, 0) + 1
        if got != want or [len(x) for x in z] != ([1] * 128 + [0] * 13 if want != "none" else [0] * 141) or (z[0] and z[127][0]["x"] < 455) or any(q_["y"] + (82 if "fish" in q_["src"] else 112) > 346 for x in z for q_ in x) or run_[-1]["said"]: bad.append(("visitor", t, want, got))
    print("visitors in", len(T), "minutes:", seen); names |= {f"life/{q_}_{l}/{f}.png" for q_, n_ in (("fish", 12), ("turtle", 16), ("orca", 16)) for l in "dln" for f in range(n_)} | {f"life/{q_}_{l}/{f}.png" for q_ in ("flamingo", "egret") for l in "dl" for f in range(16)}
    names |= {f"wet_{w}/{f}_{n}.png" for w in ("hour", "min") for f in range(24) for n in range(10)}
    bad += [n for n in names if not (show.IMG / n).exists()]; print("items at most", max(s["all"] for s in q[2][:-1]), "; steps off", round(off[0], 2), "; next turn off by at most", off[1], "minutes,", round(off[2], 2), "m")
    V = lambda s, **k: dict(show.VAL, STEP=s, **k); hi = V(28888, HEART=188, BATTERY=100, WEATHER_CURRENT=-18, SPO2=100)
    S = [("Morning, tide coming in", "2026-12-26T10:24", 0, 3, 2875, 0), ("High water after midday", "2026-12-26T13:05", 0, 0, 5120, 0), ("Afternoon, going out", "2026-12-26T15:48", 0, 3, 6240, 0), ("Sunset, nearly out", "2026-12-26T17:42", 0, 3, 8034, 0), ("Evening, coming in", "2026-12-26T21:36", 0, 28, 9310, 0), ("Dawn, going out", "2026-12-27T06:42", 0, 28, 0, 0), ("Dim, 22:36", "2026-12-26T22:36", 1, 28, 9420, 0), ("Dim at high water", "2026-12-27T02:04", 1, 28, 0, 0), ("Longest", "2026-12-30T20:48", 0, 20, 28888, hi), ("Dim longest", "2026-12-30T20:48", 1, 19, 28888, hi), ("June noon", "2027-06-21T12:30", 0, 7, 4310, 0), ("New moon", "2027-01-07T23:20", 0, 28, 9900, 0), ("June sunset", "2027-06-21T19:05", 0, 3, 6800, 0), ("March", "2027-03-21T06:59", 0, 3, 100, 0), ("Low", "2026-12-25T18:39", 0, 28, 7000, 0), ("Dim low", "2026-12-25T18:39", 1, 28, 7000, 0)]
    R = [show.run([x[1]])[0] for x in S]; D = [show.draw(s, "ONAL_AOD" if x[2] else "ONLY_NORMAL", 9, dict(x[5] or V(x[4]), WEATHER=x[3])) for s, x in zip(R, S)]; ims = [d[0] for d in D]; c.sheet(ims[:8], [x[0] for x in S[:8]], 4, "tide-watch.png")
    o = Image.new("RGB", (4 * 480, 960), "#2b2d31"); [o.paste(m, (i % 4 * 480 + 7, i // 4 * 480 + 7)) for i, m in enumerate(ims[8:])]; o.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/tide-extra.png")
    for kk, i in (("normal", 0), ("dim", 6)): q = ims[i].copy(); m = Image.new("L", (932, 932)); ImageDraw.Draw(m).ellipse((0, 0, 931, 931), fill=255); q.putalpha(m.resize((466, 466))); q.save(show.ROOT / f"previews/11-tide-{kk}.png"); kk == "normal" and q.resize((324, 324), Image.LANCZOS).save(show.IMG / "preview.png")
    print("widest:", D[8][1]); P = lambda m: round(float((((np.array(m, float) / 255) ** 2.2) @ np.array([1, 1, 1.8])).sum() / 3.8 / 170554 * 100), 1); print("power, % of a white screen:", {S[i][0]: P(ims[i]) for i in range(16)})
    print("BAD", len(bad), bad[:6]) if bad else print("all ok")
