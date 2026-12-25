"""Runs Deep Sea in the stand-in watch: a year of dates, left running, widest numbers; draws previews/deep-sea-watch.png."""
import os; os.environ["FACE"] = "6-deep-sea"
import panel, show, scene3 as c, numpy as np
from datetime import datetime, timedelta
from PIL import Image
bad = []; names = set(); t0 = datetime(2026, 12, 25); T = [(t0 + timedelta(days=d, hours=(d * 5) % 24, minutes=17)).strftime("%Y-%m-%dT%H:%M") for d in range(366)]
for s, t in zip(show.run(T), T):
    names |= show.pictures(s); bad += s["said"]; wk = "".join(w["o"]["src"][-5] for w in s["widgets"] if w["o"].get("src", "").startswith("n13_n")); iso = datetime.fromisoformat(t).isocalendar()[1]
    if int(wk) != iso: bad.append((t, wk, iso))
bad += [n for n in names if not (show.IMG / n).exists()]
w = show.run([(t0 + timedelta(minutes=7 * i)).strftime("%Y-%m-%dT%H:%M") for i in range(1500)], True); bad += w[-1]["said"]; e = w[-2]["time"]; f = show.run(["%04d-%02d-%02dT%02d:%02d" % tuple(e[k] for k in ("year", "month", "day", "hour", "minute"))])[0]
if show.draw(f)[0].tobytes() != show.draw(w[-2])[0].tobytes(): bad.append("left running differs")
ph = [(s["time"]["hour"], s["time"]["minute"], next(x["o"]["src"] for x in s["widgets"] if x["o"].get("src", "").startswith("sea/"))) for s in w[:206]]; print("today:", [q for i, q in enumerate(ph) if i == 0 or q[2] != ph[i - 1][2]]); print("BAD", bad[:5]) if bad else print("all ok", len(names), "pictures")
S = [("Dawn", "2026-12-25T07:20", 0, show.VAL), ("Day", "2026-12-25T10:08", 0, show.VAL), ("Sunset", "2026-12-25T17:50", 0, show.VAL), ("Night", "2026-12-25T21:45", 0, show.VAL), ("Dim", "2026-12-25T21:45", 1, show.VAL), ("Longest numbers", "2026-12-28T20:48", 0, dict(show.VAL, STEP=28888, HEART=188, CAL=2888, SPO2=100, BATTERY=100, WEATHER_CURRENT=38, WEATHER_LOW=-8, UVI=11))]
ims = [show.draw(show.run([t])[0], "ONAL_AOD" if d else "ONLY_NORMAL", val=v)[0] for _, t, d, v in S]; c.sheet(ims, [x[0] for x in S], 3, "deep-sea-watch.png"); ims[4].save(show.ROOT / "previews/6-deep-sea-dim.png"); print("dim lit %", round(float((np.array(ims[4].convert("L")) > 24).sum()) / 170554 * 100, 1))
