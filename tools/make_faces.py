"""Draws the four watch faces and writes their Zepp OS projects.

One layout per face (the face_* functions) makes the images, the watch code and
the preview pictures, so the previews cannot drift from the code.

    pip install pillow
    python tools/make_faces.py
"""
import json, math, shutil
from multiprocessing import Pool
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(__file__).resolve().parent / "fonts"
S = 466                      # screen of the T-Rex 3 Pro 44mm
Q = 4                        # drawn 4x, then scaled down
SOURCES = [10682624, 10682625, 10682627]   # T-Rex 3 Pro (44mm), Zepp's device list
WEEK = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
SAMPLE = dict(hour="08", minute="36", day="29", month="08", week=1, STEP="8034", CAL="650", HEART="108",
              BATTERY="80", DISTANCE="21.2", READINESS="68", ALTITUDE="800", WEATHER_CURRENT="22",
              SUN_RISE="06:12", SUN_SET="18:55")
# the widest values, drawn to see that nothing runs into anything else
WIDEST = dict(hour="24", minute="44", day="24", month="04", week=0, STEP="28444", CAL="4444", HEART="204",
              BATTERY="100", DISTANCE="44.44", READINESS="100", ALTITUDE="4444", WEATHER_CURRENT="-24",
              SUN_RISE="04:44", SUN_SET="20:44")
SAMPLE_PCT = dict(BATTERY=80, STEP=80)
SUNNY, CLEAR_NIGHT = 3, 28

# ---------- drawing ----------

def rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))

def mask(w, h):
    m = Image.new("L", (round(w * Q), round(h * Q)), 0)
    return m, ImageDraw.Draw(m)

def paint(m, color):
    """A 4x mask to a finished picture; color = one colour or (top, bottom)."""
    w, h = m.size[0] // Q, m.size[1] // Q
    a = m.resize((w, h), Image.LANCZOS)
    if isinstance(color, tuple):
        t, b = rgb(color[0]), rgb(color[1])
        im = Image.new("RGB", (1, h))
        for y in range(h):
            k = y / max(1, h - 1)
            im.putpixel((0, y), tuple(round(t[i] + (b[i] - t[i]) * k) for i in range(3)))
        im = im.resize((w, h))
    else:
        im = Image.new("RGB", (w, h), rgb(color))
    im.putalpha(a)
    return im

def font(name, size):
    return ImageFont.truetype(str(FONTS / f"{name}-normal.woff"), round(size * Q))

def fit(name, h):
    """The font at the size where a digit is h pixels high."""
    f = font(name, 100)
    b = f.getbbox("0")
    return font(name, 100 * h * Q / (b[3] - b[1]))

def glyph(name, text, h, w=None, sx=1.0, slant=0.0, outline=0, pad=1):
    """Mask of a text, digits h high; w = fixed cell width, sx = stretch, outline = line width."""
    f = fit(name, h)
    z = f.getbbox("0")
    top, base = z[1], z[3]
    x0, _, x1, _ = f.getbbox(text)
    tw, th = x1 - x0, base - top
    p = pad * Q
    m = Image.new("L", (tw + 2 * p, th + 2 * p), 0)
    ImageDraw.Draw(m).text((p - x0, p - top), text, font=f, fill=255)
    if sx != 1:
        m = m.resize((round(m.width * sx), m.height), Image.LANCZOS)
    if slant:
        extra = round(m.height * slant)
        m = m.transform((m.width + extra, m.height), Image.AFFINE, (1, slant, -extra, 0, 1, 0), Image.BICUBIC)
    if outline:
        m = hollow(m, outline)
    cw = math.ceil(m.width / Q) if w is None else w
    ink = m.getbbox()
    if ink and ink[2] - ink[0] > cw * Q + 2:
        raise ValueError(f"'{text}' is {(ink[2] - ink[0]) / Q:.0f} wide, its cell only {cw}: it would be cut off")
    out = Image.new("L", (cw * Q, (h + 2 * pad) * Q), 0)
    out.paste(m, ((out.width - m.width) // 2, 0))
    return out

def hollow(m, line):
    box = m.getbbox()
    if not box: return m
    inner = m.crop(box)
    pad = Image.new("L", (inner.width + 2, inner.height + 2), 0); pad.paste(inner, (1, 1))
    for _ in range(round(line * Q)):
        pad = pad.filter(ImageFilter.MinFilter(3))
    out = m.copy()
    out.paste(ImageChops.subtract(inner, pad.crop((1, 1, inner.width + 1, inner.height + 1))), box[:2])
    return out

def arc_pts(cx, cy, rx, ry, a0, a1, n=60):
    """Degrees, 0 = right, clockwise on screen."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def stroke(d, pts, width, fill=255):
    r = width * Q / 2
    p = [(x * Q, y * Q) for x, y in pts]
    for a, b in zip(p, p[1:]):
        n = math.dist(a, b)
        if n:
            ox, oy = -(b[1] - a[1]) / n * r, (b[0] - a[0]) / n * r
            d.polygon([(a[0] + ox, a[1] + oy), (b[0] + ox, b[1] + oy), (b[0] - ox, b[1] - oy), (a[0] - ox, a[1] - oy)], fill=fill)
    for x, y in p:
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

# skeletons for the double-line digits, in a box 100 wide and 150 high
def bones(n):
    A = arc_pts
    return {
        0: [A(50, 45, 32, 32, 180, 360) + A(50, 105, 32, 32, 0, 180) + [(18, 45)]],
        1: [[(28, 34), (56, 13), (56, 137)]],
        2: [A(50, 45, 32, 32, 190, 380) + [(20, 137), (84, 137)]],
        3: [[(20, 13), (80, 13), (48, 60)] + A(48, 98, 34, 38, -90, 150)],
        4: [[(64, 13), (16, 104), (86, 104)], [(66, 70), (66, 137)]],
        5: [[(78, 13), (28, 13), (24, 66)] + A(48, 95, 34, 42, -125, 145)],
        6: [[(64, 13), (22, 84)], A(50, 102, 34, 35, 0, 360)],
        7: [[(18, 13), (82, 13), (40, 137)]],
        8: [A(50, 43, 28, 30, 0, 360), A(50, 105, 34, 32, 0, 360)],
        9: [A(50, 48, 34, 35, 0, 360), [(78, 66), (36, 137)]],
    }[n]

def neon(n, w, h, line=5, gap=9):
    m, d = mask(w, h)
    kx, ky = w / 100, h / 150
    paths = [[(x * kx, y * ky) for x, y in p] for p in bones(n)]
    for p in paths:
        stroke(d, p, 2 * line + gap)
    for p in paths:
        stroke(d, p, gap, 0)
    return m

# ---------- icons (all in a 48 box, scaled) ----------

def icon(kind, size):
    m, d = mask(48, 48)
    def poly(p, f=255): d.polygon([(x * Q, y * Q) for x, y in p], fill=f)
    def dot(x, y, r, f=255): d.ellipse(((x - r) * Q, (y - r) * Q, (x + r) * Q, (y + r) * Q), fill=f)
    def box(a, b, c, e, r=0, f=255): d.rounded_rectangle((a * Q, b * Q, c * Q, e * Q), r * Q, fill=f)
    if kind == "bolt":
        poly([(30, 2), (9, 27), (22, 27), (16, 46), (39, 19), (26, 19)])
    elif kind == "flame":
        poly([(25, 2)] + [(34, 12), (40, 22)] + arc_pts(24, 31, 16, 15, -20, 200) + [(10, 20), (16, 13), (18, 21), (23, 14)])
        poly([(25, 24), (31, 32)] + arc_pts(24, 37, 7, 6, 0, 180) + [(18, 32)], 0)
    elif kind == "heart":
        dot(15.5, 17, 11); dot(32.5, 17, 11)
        poly([(5.5, 22), (42.5, 22), (24, 44)])
        poly([(6, 21), (24, 14), (42, 21), (24, 40)])
        stroke(d, [(2, 24), (16, 24), (20, 16), (26, 32), (30, 24), (46, 24)], 3, 0)
    elif kind == "shoe":
        poly([(5, 14), (12, 18), (19, 12), (31, 26), (43, 30), (46, 37), (5, 37)])
        box(4, 39, 46, 43, 2)
        for i in range(3): stroke(d, [(21 + i * 4.5, 23 + i * 4), (25 + i * 4.5, 19 + i * 4)], 2, 0)
    elif kind == "peak":
        poly([(2, 42), (18, 14), (25, 26), (30, 18), (46, 42)])
        poly([(18, 14), (24, 25), (19, 28), (15, 24), (12, 25)], 0)
    elif kind == "sunrise":
        poly(arc_pts(24, 34, 11, 11, 180, 360))
        for a in (180, 216, 252, 288, 324, 360):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            stroke(d, [(24 + 15.5 * c, 34 + 15.5 * s), (24 + 21 * c, 34 + 21 * s)], 3.4)
        box(2, 38, 46, 42, 2)
    elif kind == "moonrise":
        moon(d, 24, 19, 15)
        box(2, 38, 46, 42, 2)
    return m.resize((size * Q, size * Q), Image.LANCZOS)

def moon(d, x, y, r):
    d.ellipse(((x - r) * Q, (y - r) * Q, (x + r) * Q, (y + r) * Q), fill=255)
    x, y, k = x + r * .5, y - r * .32, r * .84
    d.ellipse(((x - k) * Q, (y - k) * Q, (x + k) * Q, (y + k) * Q), fill=0)

# Zepp's weather numbers 0-28
WX = ["cloud+sun", "rain1+sun", "snow1+sun", "sun", "cloud", "rain1", "snow1", "rain2", "snow2", "snow3", "rain3",
      "dust", "sleet", "fog", "haze", "storm", "snow3", "dust", "rain4", "hail", "storm+hail", "rain4", "dust",
      "dust", "rain4", "unknown", "cloud+moon", "rain1+moon", "moon"]

def weather(n, size, sky, sun, water, line=0):
    """line > 0 = thin outline shapes for the dim screen."""
    k = WX[n]
    layers = []
    def layer(draw, color, hol=True):
        m, d = mask(48, 48)
        draw(d)
        if line and hol: m = hollow(m, line * 48 / size)
        layers.append((m, color))
    def fsun(x, y, r):
        def f(d):
            d.ellipse(((x - r) * Q, (y - r) * Q, (x + r) * Q, (y + r) * Q), fill=255)
        def rays(d):
            for a in range(0, 360, 45):
                c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                stroke(d, [(x + (r + 4) * c, y + (r + 4) * s), (x + (r + 8.5) * c, y + (r + 8.5) * s)], 3)
        layer(f, sun); layer(rays, sun, False)
    def fmoon(x, y, r): layer(lambda d: moon(d, x, y, r), sun, r > 12)
    if k == "sun": fsun(24, 24, 11)
    elif k == "moon": fmoon(23, 24, 18)
    elif k == "unknown":
        m = glyph("jost-latin-700", "?", 34)
        c = Image.new("L", (48 * Q, 48 * Q), 0); c.paste(m, ((c.width - m.width) // 2, 6 * Q)); layers.append((c, sky))
    elif k in ("fog", "haze", "dust"):
        def f(d):
            for i, y in enumerate((11, 20, 29, 38)):
                off = (0, 6, 2, 9)[i]
                if k == "fog": stroke(d, [(5 + off, y), (36 + off * .7, y)], 3.4)
                else: stroke(d, [(x, y + 2.6 * math.sin(x / (4 if k == "haze" else 2.6))) for x in range(5 + off, 38 + off // 2)], 3)
        layer(f, sky, False)
    else:
        if "+sun" in k: fsun(33, 14, 7)
        if "+moon" in k: fmoon(34, 12, 10)
        low = k.startswith("cloud")
        dy = 6 if low else 0
        def cloud(d, g=0):
            for x, y, r in ((13, 22, 8), (24, 16, 11), (35, 22, 8)):
                d.ellipse(((x - r - g) * Q, (y + dy - r - g) * Q, (x + r + g) * Q, (y + dy + r + g) * Q), fill=255)
            d.rounded_rectangle(((5 - g) * Q, (18 + dy - g) * Q, (43 + g) * Q, (30 + dy + g) * Q), 6 * Q, fill=255)
        cut, d = mask(48, 48); cloud(d, 2.2)
        layers[:] = [(ImageChops.subtract(m, cut), c) for m, c in layers]
        layer(cloud, sky)
        def below(d):
            base = k.split("+")[0]
            if base.startswith("rain"):
                c = int(base[4]); xs = [24 + (i - (c - 1) / 2) * 9 for i in range(c)]
                for x in xs: stroke(d, [(x + 2, 34), (x - 2, 44)], 3.2)
            elif base.startswith("snow"):
                c = int(base[4]); xs = [24 + (i - (c - 1) / 2) * 12 for i in range(c)]
                for x in xs:
                    for a in (0, 60, 120):
                        q, s = 4.4 * math.cos(math.radians(a)), 4.4 * math.sin(math.radians(a))
                        stroke(d, [(x - q, 40 - s), (x + q, 40 + s)], 1.8)
            elif base in ("sleet", "hail"):
                stroke(d, [(16, 34), (12, 44)], 3.2); stroke(d, [(38, 34), (34, 44)], 3.2)
                stroke(d, [(25, 40), (25.1, 40)], 6 if base == "hail" else 5)
        layer(below, water, False)
        if k.startswith("storm"):
            layer(lambda d: d.polygon([(x * Q, y * Q) for x, y in
                  ((27, 28), (17, 39), (23, 39), (20, 48), (32, 36), (26, 36))], fill=255), sun, False)
            if "hail" in k: layer(lambda d: [stroke(d, [(x, 38), (x + .1, 38)], 5) for x in (11, 38)], water, False)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    for m, c in layers:
        out.alpha_composite(paint(m.resize((size * Q, size * Q), Image.LANCZOS), c))
    return out

# ---------- a face: pictures + widgets ----------

class Face:
    def __init__(self, key, title, about, app_id):
        self.key, self.title, self.about, self.app_id = key, title, about, app_id
        self.dir = ROOT / "faces" / key
        shutil.rmtree(self.dir, ignore_errors=True)
        self.img = self.dir / "assets" / "trex3pro44"
        self.img.mkdir(parents=True)
        self.sizes, self.pics = {}, {}
        self.widgets = []          # (level, kind, fields)
        self.level = "NORMAL"
        self.curve = None

    def save(self, name, im):
        p = self.img / f"{name}.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        im.save(p)
        self.pics[f"{name}.png"] = im
        return f"{name}.png"

    def digits(self, name, fnt, h, color, w=None, **kw):
        if w is None:             # every digit gets the room of the widest one
            w = max(math.ceil((b[2] - b[0]) / Q) for b in (glyph(fnt, str(i), h, **kw).getbbox() for i in range(10))) + 1
        return [self.save(f"{name}/{i}", paint(glyph(fnt, str(i), h, w, **kw), color)) for i in range(10)]

    def text(self, name, fnt, s, h, color, **kw):
        return self.save(name, paint(glyph(fnt, s, h, **kw), color))

    def add(self, kind, **f): self.widgets.append((self.level, kind, f))
    def image(self, src, x, y): self.add("IMG", x=x, y=y, src=src)
    def icon(self, kind, size, color, x, y):
        self.image(self.save(f"icons/{self.level.lower()}_{kind}", paint(icon(kind, size), color)), x, y)

    def time(self, hour, hx, hy, minute, mx, my, hs=0, ms=0, ampm=None):
        f = dict(hour_startX=hx, hour_startY=hy, hour_array=hour, hour_zero=1, hour_space=hs, hour_align="@align.LEFT",
                 minute_startX=mx, minute_startY=my, minute_array=minute, minute_zero=1, minute_space=ms,
                 minute_follow=0, minute_align="@align.LEFT")
        if ampm:
            am, pm, x, y = ampm
            for k, p in (("am", am), ("pm", pm)):
                f.update({f"{k}_x": x, f"{k}_y": y, f"{k}_sc_path": p, f"{k}_en_path": p})
        self.add("IMG_TIME", **f)

    def date(self, part, arr, x, y):
        self.add("IMG_DATE", **{f"{part}_startX": x, f"{part}_startY": y, f"{part}_sc_array": arr,
                 f"{part}_tc_array": arr, f"{part}_en_array": arr, f"{part}_zero": 1, f"{part}_space": 0,
                 f"{part}_align": "@align.LEFT", f"{part}_is_character": False})

    def week(self, name, fnt, h, color, x, y, suffix="", **kw):
        a = [self.text(f"{name}/{i}", fnt, d + suffix, h, color, **kw) for i, d in enumerate(WEEK)]
        self.add("IMG_WEEK", x=x, y=y, week_en=a, week_tc=a, week_sc=a)

    def value(self, typ, arr, x, y, extra, unit=None, **more):
        """A live number, left aligned. extra = the font's '-', ':' and '.' pictures."""
        f = dict(x=x, y=y, type=f"@data_type.{typ}", font_array=arr, h_space=0, align_h="@align.LEFT",
                 padding=typ in ("SUN_RISE", "SUN_SET"), invalid_image=extra["none"], negative_image=extra["neg"])
        if typ in ("SUN_RISE", "SUN_SET"): f["dot_image"] = extra["colon"]
        if typ == "DISTANCE": f["dot_image"] = extra["dot"]
        if unit: f.update(unit_sc=unit, unit_tc=unit, unit_en=unit)
        if more: f.update(more)
        self.add("TEXT_IMG", **f)

    def marks(self, name, fnt, h, color, **kw):
        out = dict(none=self.text(f"{name}/none", fnt, "--", h, color, **kw),
                   neg=self.text(f"{name}/neg", fnt, "-", h, color, **kw),
                   colon=self.text(f"{name}/colon", fnt, ":", h, color, **kw),
                   dot=self.text(f"{name}/dot", fnt, ".", h, color, **kw),
                   pct=self.text(f"{name}/pct", fnt, "%", h, color, **kw))
        m, d = mask(round(h * .42), h + 2)                       # degree ring
        r = h * .15; stroke(d, arc_pts(h * .21, h * .22, r, r, 0, 360), max(1.8, h * .085))
        out["deg"] = self.save(f"{name}/deg", paint(m, color))
        return out

    def wx(self, size, x, y, sky, sun, water, line=0):
        a = [self.save(f"weather_{self.level.lower()}/{i}", weather(i, size, sky, sun, water, line)) for i in range(29)]
        self.add("IMG_LEVEL", x=x, y=y, image_array=a, image_length=29, type="@data_type.WEATHER_CURRENT")

    def steps_of(self, typ, name, n, make, x=0, y=0):
        a = [self.save(f"{name}/{i}", make(i + 1)) for i in range(n)]
        self.add("IMG_LEVEL", x=x, y=y, image_array=a, image_length=n, type=f"@data_type.{typ}")

    # ----- preview -----
    def render(self, level, night=False, values=SAMPLE):
        im = Image.new("RGBA", (S, S), (0, 0, 0, 255))
        put = lambda src, x, y: im.alpha_composite(self.pics[src].convert("RGBA"), (round(x), round(y))) or self.pics[src].width
        for lv, kind, f in self.widgets:
            if lv != level or "instead" in f: continue
            f = {k: v for k, v in f.items() if k != "needs"}
            if kind == "IMG": put(f["src"], f["x"], f["y"])
            elif kind == "IMG_TIME":
                for p in ("hour", "minute"):
                    x = f[p + "_startX"]
                    for c in values[p]: x += put(f[p + "_array"][int(c)], x, f[p + "_startY"]) + f[p + "_space"]
                if "am_x" in f: put(f["pm_en_path" if night else "am_en_path"], f["am_x"], f["am_y"])
            elif kind == "IMG_DATE":
                p = "day" if "day_startX" in f else "month"
                x = f[p + "_startX"]
                for c in values[p]: x += put(f[p + "_en_array"][int(c)], x, f[p + "_startY"])
            elif kind == "IMG_WEEK": put(f["week_en"][values["week"]], f["x"], f["y"])
            elif kind == "IMG_LEVEL":
                t = f["type"].split(".")[1]
                i = (CLEAR_NIGHT if night else 0) if t == "WEATHER_CURRENT" else max(0, math.ceil(SAMPLE_PCT[t] * f["image_length"] / 100) - 1)
                put(f["image_array"][i], f["x"], f["y"])
            elif kind == "TEXT_IMG":
                x = f["x"]
                for c in values[f["type"].split(".")[1]]:
                    x += put(f["dot_image"] if c in ":." else f["negative_image"] if c == "-" else f["font_array"][int(c)], x, f["y"])
                if "unit_en" in f: put(f["unit_en"], x, f["y"])
        if self.curve and level == "NORMAL":
            x, y = self.curve_at((8 * 60 + 36 - 372) / (1135 - 372))
            put(self.curve["dot"], x, y)
        m, d = mask(S, S); d.ellipse((0, 0, S * Q - 1, S * Q - 1), fill=255)
        out = Image.new("RGBA", (S, S), (0, 0, 0, 0)); out.paste(im, (0, 0), m.resize((S, S), Image.LANCZOS))
        return out

    def curve_at(self, k):
        c = self.curve
        return round(c["x0"] + (c["x1"] - c["x0"]) * k - c["r"]), round(c["base"] - c["high"] * math.sin(math.pi * k) - c["r"])

    # ----- project -----
    def write(self):
        def js(v):
            if isinstance(v, str) and v.startswith("@"): return "hmUI." + v[1:]
            if isinstance(v, bool): return "true" if v else "false"
            if isinstance(v, list):
                stem = v[0].rsplit("/", 1)[0]
                if v == [f"{stem}/{i}.png" for i in range(len(v))]: return f"seq('{stem}', {len(v)})"
                return "[" + ", ".join(js(x) for x in v) + "]"
            return f"'{v}'" if isinstance(v, str) else str(v)
        body = []
        for lv, kind, f in self.widgets:
            f = dict(f); needs, instead = f.pop("needs", None), f.pop("instead", None)
            show = "hmUI.show_level." + ("ONLY_NORMAL" if lv == "NORMAL" else "ONAL_AOD")
            args = ", ".join(f"{k}: {js(v)}" for k, v in f.items())
            cond = ""
            if needs: cond = f"if (hmUI.data_type.{needs} !== undefined) "
            if instead: cond = f"if (hmUI.data_type.{instead} === undefined) "
            body.append(f"    {cond}add(hmUI.widget.{kind}, {{ {args}, show_level: {show} }})")
        sun = ""
        if self.curve:
            c = self.curve
            sun = f"""
    // the dot on the sun curve: where the day is between sunrise and sunset
    const time = hmSensor.createSensor(hmSensor.id.TIME)
    const dot = add(hmUI.widget.IMG, {{ x: 0, y: 0, src: '{c['dot']}', show_level: hmUI.show_level.ONLY_NORMAL }})
    const move = () => {{
      let rise = 6 * 60
      let set = 18 * 60
      try {{
        const day = hmSensor.createSensor(hmSensor.id.WEATHER).getForecastWeather().tideData.data[0]
        rise = day.sunrise.hour * 60 + day.sunrise.minute
        set = day.sunset.hour * 60 + day.sunset.minute
      }} catch (e) {{
        console.log('no sunrise data yet')
      }}
      const k = (time.hour * 60 + time.minute - rise) / (set - rise)
      const up = k >= 0 && k <= 1
      dot.setProperty(hmUI.prop.VISIBLE, up)
      if (up) {{
        dot.setProperty(hmUI.prop.MORE, {{
          x: Math.round({c['x0']} + {c['x1'] - c['x0']} * k - {c['r']}),
          y: Math.round({c['base']} - {c['high']} * Math.sin(Math.PI * k) - {c['r']})
        }})
      }}
    }}
    move()
    time.addEventListener(time.event.MINUTEEND, move)
    hmUI.createWidget(hmUI.widget.WIDGET_DELEGATE, {{ resume_call: move }})
"""
        code = f"""// {self.title}. Made by tools/make_faces.py: change the layout there, not here.
const seq = (dir, n) => Array.from({{ length: n }}, (_, i) => `${{dir}}/${{i}}.png`)

// one item the watch does not know must not leave the whole face black
const add = (type, options) => {{
  try {{
    return hmUI.createWidget(type, options)
  }} catch (e) {{
    console.log('item left out: ' + e)
  }}
}}

WatchFace({{
  onInit() {{}},

  build() {{
""" + "\n".join(body) + "\n" + (f"    try {{{sun}    }} catch (e) {{\n      console.log('sun curve left out: ' + e)\n    }}\n" if sun else "") + """  },

  onDestroy() {}
})
"""
        (self.dir / "watchface").mkdir()
        (self.dir / "watchface" / "index.js").write_text(code)
        shutil.copytree(Path(__file__).resolve().parent / "shared", self.dir / "shared")
        (self.dir / "app.js").write_text("import './shared/device-polyfill'\n\nApp({\n  globalData: {},\n  onCreate() {},\n  onDestroy() {}\n})\n")
        app = {
            "configVersion": "v3",
            "app": {"appId": self.app_id, "appName": self.title, "appType": "watchface", "version": {"code": 1, "name": "1.0.0"},
                    "icon": "preview.png", "vender": "personal", "description": self.about},
            "permissions": [],
            "runtime": {"apiVersion": {"compatible": "1.0.0", "target": "1.0.1", "minVersion": "1.0.0"}},
            "targets": {"trex3pro44": {
                "module": {"watchface": {"path": "watchface/index", "main": 1, "editable": 0, "lockscreen": 1}},
                "platforms": [{"name": "trex3pro44", "deviceSource": s} for s in SOURCES],
                "designWidth": S}},
            "i18n": {"en-US": {"appName": self.title}}, "defaultLanguage": "en-US", "debug": False}
        (self.dir / "app.json").write_text(json.dumps(app, indent=2) + "\n")
        self.render("NORMAL").resize((324, 324), Image.LANCZOS).save(self.img / "preview.png")
        aod = self.render("AOD").convert("L")
        lit = sum(aod.histogram()[40:]) / (math.pi * (S / 2) ** 2) * 100
        print(f"{self.title}: {len(self.pics)} pictures, dim screen lights {lit:.1f}% of the display")

def sun_pair(f, arr, ex, size, color_sun, color_moon, a, b, gap=6, dy=0):
    """Sunrise with the sun, sunset with the moon; a and b = where each starts."""
    for kind, typ, (x, y), c in (("sunrise", "SUN_RISE", a, color_sun), ("moonrise", "SUN_SET", b, color_moon)):
        f.icon(kind, size, c, x, y)
        f.value(typ, arr, x + size + gap, y + dy, ex)

# ---------- the four faces ----------

def face_block():
    f = Face("1-trail-block", "Trail Block", "Split white, grey, black and brown", 1048101)
    A = "anton-latin-400"; it = dict(sx=1.25, slant=.12)
    BROWN, ORANGE, INK = "#7a3d1c", "#f2a21d", "#1b1b1d"
    base = Image.new("RGB", (S * Q, S * Q), "#f3f3f1"); d = ImageDraw.Draw(base)
    def poly(p, c): d.polygon([(x * Q, y * Q) for x, y in p], fill=c)
    poly([(250, 0), (S, 0), (S, 160), (280, 160)], "#77797d")
    poly([(281, 166), (S, 166), (S, 291), (279, 291)], INK)
    poly([(278, 297), (S, 297), (S, S), (238, S)], BROWN)
    f.image(f.save("bg", base.resize((S, S), Image.LANCZOS)), 0, 0)
    def ring(n, col, back):
        m, dr = mask(S, S)
        stroke(dr, arc_pts(233, 233, 221, 221, 130, 130 + 105 * n / 10), 18)
        t, dt = mask(S, S)
        if back: stroke(dt, arc_pts(233, 233, 221, 221, 130, 235), 18)
        out = paint(t, "#d5d2cb") if back else Image.new("RGBA", (S, S), (0,) * 4)
        out.alpha_composite(paint(m, col))
        return out.crop((0, 0, 120, 430))
    f.steps_of("BATTERY", "ring", 10, lambda n: ring(n, ORANGE, True))
    big = f.digits("hour", A, 124, BROWN, sx=1.25, slant=.1)
    mid = f.digits("minute", A, 96, "#ffffff", sx=1.3, slant=.1)
    am, pm = (f.text(t.lower(), A, t, 25, "#4a4a4d", **it) for t in ("AM", "PM"))
    f.time(big, 82, 160, mid, 291, 180, ampm=(am, pm, 194, 122))
    f.date("day", f.digits("day", A, 38, "#ffffff", **it), 278, 58)
    f.week("week", A, 38, "#ffffff", 290, 108, **it)
    sm, ex = f.digits("small", A, 26, "#ffffff", **it), f.marks("small", A, 26, "#ffffff", **it)
    dk, dx = f.digits("dark", A, 22, "#3a2a20", **it), f.marks("dark", A, 22, "#3a2a20", **it)
    for k, t, x, y in (("shoe", "STEP", 289, 306), ("flame", "CAL", 283, 344), ("heart", "HEART", 276, 382)):
        f.icon(k, 27, ORANGE, x, y); f.value(t, sm, x + 34, y, ex)
    f.wx(50, 112, 62, "#5d6166", "#e88f0c", "#2f7fc4")
    f.value("WEATHER_CURRENT", dk, 168, 78, dx, dx["deg"])
    sun_pair(f, dk, dx, 27, "#e07c00", "#3d4a78", (84, 300), (104, 336), dy=2)
    f.icon("bolt", 25, BROWN, 122, 377); f.value("BATTERY", dk, 150, 378, dx, dx["pct"])

    f.level = "AOD"
    W, G = "#e8e8e8", "#a9a9a9"
    f.time(f.digits("hour_aod", A, 124, ORANGE, sx=1.25, slant=.1, outline=3), 82, 160,
           f.digits("minute_aod", A, 96, W, sx=1.3, slant=.1, outline=3), 291, 180)
    f.date("day", f.digits("day_aod", A, 38, W, outline=2, **it), 278, 58)
    f.week("week_aod", A, 38, W, 290, 108, outline=2, **it)
    m, dr = mask(S, S)
    for p in ([(251, 20), (281, 163), (279, 294), (240, 446)], [(284, 163), (440, 163)], [(282, 294), (440, 294)]): stroke(dr, p, 1.6)
    f.image(f.save("lines_aod", paint(m, "#6a6a6a")), 0, 0)
    a, ax = f.digits("small_aod", A, 22, G, **it), f.marks("small_aod", A, 22, G, **it)
    for k, t, x, y in (("shoe", "STEP", 289, 306), ("flame", "CAL", 283, 344), ("heart", "HEART", 276, 382)):
        f.icon(k, 25, G, x, y); f.value(t, a, x + 34, y + 2, ax)
    f.wx(50, 112, 62, W, W, W, 2); f.value("WEATHER_CURRENT", a, 168, 78, ax, ax["deg"])
    sun_pair(f, a, ax, 27, G, G, (84, 300), (104, 336), dy=2)
    f.icon("bolt", 25, G, 122, 377); f.value("BATTERY", a, 150, 378, ax, ax["pct"])
    return f

def battery_bar(f, name, w, h, frame, fill):
    def make(n):
        m, d = mask(w, h)
        d.rounded_rectangle((0, 0, (w - 4) * Q, h * Q - 1), 4 * Q, fill=255)
        d.rounded_rectangle((2 * Q, 2 * Q, (w - 6) * Q, (h - 2) * Q), 2 * Q, fill=0)
        d.rectangle(((w - 3) * Q, h * .3 * Q, w * Q, h * .7 * Q), fill=255)
        out = paint(m, frame)
        m, d = mask(w, h)
        d.rectangle((4 * Q, 4 * Q, (4 + (w - 12) * n / 10) * Q, (h - 4) * Q), fill=255)
        out.alpha_composite(paint(m, fill)); return out
    return lambda x, y: f.steps_of("BATTERY", name, 10, make, x, y)

def face_slash():
    f = Face("2-red-slash", "Red Slash", "Black with a red hour and a slash", 1048102)
    J, L = "jost-latin-700", "jost-latin-500"
    for lv, RED, W, G in (("NORMAL", "#ff3b2f", "#ffffff", "#c9c9cc"), ("AOD", "#d8362c", "#d8d8d8", "#a0a0a0")):
        f.level = lv; n = lv.lower(); o = dict(outline=3) if lv == "AOD" else {}
        if lv == "NORMAL":
            f.image(f.save("bg", Image.new("RGB", (S, S), "#000000")), 0, 0)
            def arc(k):
                m, d = mask(S, S); stroke(d, arc_pts(233, 233, 226, 226, -50, -50 + 100 * k / 10), 6)
                t, d2 = mask(S, S); stroke(d2, arc_pts(233, 233, 226, 226, -50, 50), 6)
                out = paint(t, "#333336"); out.alpha_composite(paint(m, W)); return out.crop((366, 40, S, 426))
            f.steps_of("STEP", "goal", 10, arc, 366, 40)
        m, d = mask(S, S); stroke(d, [(330, 129), (146, 321)], 3 if lv == "NORMAL" else 2)
        f.image(f.save(f"slash_{n}", paint(m, RED).crop((140, 120, 340, 330))), 140, 120)
        f.time(f.digits(f"hour_{n}", J, 104, RED, sx=.94, **o), 60, 106, f.digits(f"minute_{n}", J, 104, W, sx=.94, **o), 226, 246)
        s, ex = f.digits(f"small_{n}", L, 22, W), f.marks(f"small_{n}", L, 22, W)
        battery_bar(f, f"battery_{n}", 38, 20, G, W if lv == "NORMAL" else G)(180, 51)
        f.value("BATTERY", s, 226, 49, ex, ex["pct"])
        f.wx(42, 306, 82, G, "#ffb52e" if lv == "NORMAL" else W, "#5cb6ff" if lv == "NORMAL" else W, 0 if lv == "NORMAL" else 1.8)
        f.value("WEATHER_CURRENT", s, 350, 94, ex, ex["deg"])
        f.week(f"week_{n}", J, 26, W, 328, 142)
        dt, dx = f.digits(f"date_{n}", J, 26, RED), f.marks(f"date_{n}", J, 26, RED)
        f.date("month", dt, 312, 186); f.image(dx["neg"], 361, 186); f.date("day", dt, 374, 186)
        f.icon("shoe", 25, RED, 52, 236); f.value("STEP", s, 82, 237, ex)
        f.icon("heart", 25, RED, 64, 272); f.value("HEART", s, 94, 273, ex)
        sun_pair(f, s, ex, 27, "#ffb52e" if lv == "NORMAL" else G, "#aab8ff" if lv == "NORMAL" else G, (112, 370), (242, 370), dy=2)
        # height above the sea where the watch gives it to a face, else calories
        nm = f.save(f"icons/{n}_peak", paint(icon("peak", 25), G)); fl = f.save(f"icons/{n}_flame", paint(icon("flame", 25), RED))
        f.add("IMG", x=192, y=412, src=nm, needs="ALTITUDE"); f.value("ALTITUDE", s, 224, 412, ex, needs="ALTITUDE")
        f.add("IMG", x=192, y=412, src=fl, instead="ALTITUDE"); f.value("CAL", s, 224, 412, ex, instead="ALTITUDE")
    return f

def face_neon():
    f = Face("3-neon-line", "Neon Line", "Double-line hour in green to blue", 1048103)
    J, L = "jost-latin-700", "jost-latin-500"
    for lv, GR, CY, W, G in (("NORMAL", "#2bf07c", "#18c8ff", "#ffffff", "#d5d5d8"), ("AOD", "#1fae5b", "#1493bd", "#d8d8d8", "#a0a0a0")):
        f.level = lv; n = lv.lower(); N = lv == "NORMAL"
        if N:
            bg = Image.new("RGB", (S, S)); px = bg.load()
            for y in range(S):
                for x in range(S):
                    k = max(0, 1 - math.hypot(x - 233, (y - 215) * 1.25) / 170) ** 1.6
                    if k and x % 5 < 3 and y % 5 < 3: px[x, y] = (0, round(26 * k), round(95 * k))
            f.image(f.save("bg", bg), 0, 0)
        hr = [f.save(f"hour_{n}/{i}", paint(neon(i, 104, 144, *( (5, 9) if N else (2, 13))), (GR, CY))) for i in range(10)]
        f.time(hr, 126, 82, f.digits(f"minute_{n}", J, 76, W, sx=.95, **({} if N else dict(outline=3))), 250, 240)
        s, ex = f.digits(f"small_{n}", L, 22, W), f.marks(f"small_{n}", L, 22, W)
        battery_bar(f, f"battery_{n}", 38, 20, G, GR)(180, 46); f.value("BATTERY", s, 226, 44, ex, ex["pct"])
        f.wx(48, 358, 118, G, "#ffc83d" if N else W, "#4fc3ff" if N else W, 0 if N else 1.8)
        f.value("WEATHER_CURRENT", s, 362, 172, ex, ex["deg"])
        m, d = mask(S, S); stroke(d, [(230, 244), (208, 354)], 3)
        f.image(f.save(f"line_{n}", paint(m, GR).crop((200, 240, 236, 360))), 200, 240)
        for k, t, x, y in (("shoe", "STEP", 72, 246), ("flame", "CAL", 78, 286), ("heart", "HEART", 92, 326)):
            f.icon(k, 27, GR, x, y); f.value(t, s, x + 35, y + 1, ex)
        f.week(f"week_{n}", L, 24, W, 302, 334)
        f.date("day", f.digits(f"day_{n}", L, 24, CY), 252, 334)
        sun_pair(f, s, ex, 27, "#ffc83d" if N else G, "#9fb4ff" if N else G, (118, 382), (246, 382), dy=2)
        if N:
            m, d = mask(S, S)
            stroke(d, arc_pts(233, 233, 227, 227, 205, 332), 3); stroke(d, arc_pts(233, 233, 227, 227, 28, 155), 3)
            f.image(f.save("frame", paint(m, "#4a4d52")), 0, 0)
    return f

def face_log():
    f = Face("4-field-log", "Field Log", "Grey paper look with a list of the day", 1048104)
    I, C = "inter-latin-900", "courier-prime-latin-700"
    X0, X1, BASE, HIGH = 128, 338, 440, 42
    for lv, INK in (("NORMAL", "#0c0c0c"), ("AOD", "#a8a8a8")):
        f.level = lv; n = lv.lower(); N = lv == "NORMAL"
        if N:
            bg = Image.new("RGB", (S, S), "#bcbdbb"); d = ImageDraw.Draw(bg)
            for y in range(346, S, 7):
                for x in range(0, S, 7): d.rectangle((x, y, x + 2, y + 2), fill="#3b3b3b")
            d.rectangle((92, 354, 374, 386), fill="#bcbdbb")
            f.image(f.save("bg", bg), 0, 0)
        def arc(k):
            out = Image.new("RGBA", (S, S), (0,) * 4)
            for i in range(5):
                a = 228 + i * 17.4
                m, d = mask(S, S)
                p = arc_pts(233, 233, 216, 216, a, a + 14.4); q = arc_pts(233, 233, 207, 207, a + 14.4, a)
                d.polygon([(x * Q, y * Q) for x, y in p + q], fill=255)
                if i >= k: m = hollow(m, 2) if N else Image.new("L", m.size, 0)
                elif not N: m = hollow(m, 2)
                out.alpha_composite(paint(m, INK))
            return out.crop((80, 10, 386, 90))
        f.steps_of("BATTERY", f"battery_{n}", 5, arc, 80, 10)
        s, ex = f.digits(f"small_{n}", C, 22, INK, pad=2), f.marks(f"small_{n}", C, 22, INK, pad=2)
        f.icon("bolt", 24, INK, 196, 46); f.value("BATTERY", s, 222, 46, ex, ex["pct"])
        f.week(f"week_{n}", C, 22, INK, 64, 88, suffix=".", pad=2)
        f.date("day", s, 152, 88); f.image(ex["dot"], 191, 88); f.date("month", s, 206, 88)
        t = f.digits(f"time_{n}", I, 70, INK,  **({} if N else dict(outline=3)))
        f.time(t, 52, 125, t, 200, 125)
        m, d = mask(18, 78)
        for y in (24, 60): d.ellipse((1 * Q, (y - 8) * Q, 17 * Q, (y + 8) * Q), fill=255)
        f.image(f.save(f"colon_{n}", paint(m if N else hollow(m, 2), INK)), 182, 122)
        f.wx(52, 352, 110, "#2a2a2a" if N else INK, INK, INK, 0 if N else 1.8)
        f.value("WEATHER_CURRENT", s, 354, 170, ex, ex["deg"])
        unit = lambda u: f.text(f"unit_{n}_{u}", C, u, 22, INK, pad=2)
        rows = [("DISTANCE", "DISTANCE", unit("KM")), ("HEART RATE", "HEART", unit("BPM")), None, ("KCAL", "CAL", None)]
        for i, r in enumerate(rows):
            y = 214 + i * 32
            for lab, typ, u, k in ([(*r, {})] if r else [("READINESS", "READINESS", ex["pct"], dict(needs="READINESS")),
                                                      ("STEPS", "STEP", None, dict(instead="READINESS"))]):
                f.add("IMG", x=50, y=y, src=f.text(f"label_{n}_{typ}", C, lab, 22, INK, pad=2), **k)
                f.value(typ, s, 296, y, ex, u, **k)
        sun_pair(f, s, ex, 26, INK, INK, (98, 357), (238, 357), gap=4, dy=0)
        m, d = mask(S, S)
        stroke(d, [(X0 + (X1 - X0) * i / 80, BASE - HIGH * math.sin(math.pi * i / 80)) for i in range(81)], 4 if N else 2)
        f.image(f.save(f"curve_{n}", paint(m, INK).crop((110, 390, 356, 450))), 110, 390)
    m, d = mask(17, 17); d.ellipse((0, 0, 17 * Q, 17 * Q), fill=255); dot = paint(m, "#0c0c0c")
    m, d = mask(17, 17); d.ellipse((4 * Q, 4 * Q, 13 * Q, 13 * Q), fill=255); dot.alpha_composite(paint(m, "#ffffff"))
    f.curve = dict(dot=f.save("sun_dot", dot), x0=X0, x1=X1, base=BASE, high=HIGH, r=8)
    return f

def make(fn):
    f = fn()
    f.write()
    pics = [f.render(lv, night=lv == "AOD") for lv in ("NORMAL", "AOD")] + [f.render("NORMAL", values=WIDEST)]
    for im, name in zip(pics, ("normal", "dim")):
        im.save(ROOT / "previews" / f"{f.key}-{name}.png")
    return pics

if __name__ == "__main__":
    (ROOT / "previews").mkdir(exist_ok=True)
    with Pool(4) as pool:
        faces = pool.map(make, [face_block, face_slash, face_neon, face_log])
    sheet = Image.new("RGB", (4 * 490 + 24, 3 * 490 + 24), "#2b2d31")
    for i, pics in enumerate(faces):
        for j, im in enumerate(pics):
            sheet.paste(im, (24 + i * 490, 24 + j * 490), im)
    sheet.crop((0, 0, sheet.width, 2 * 490 + 24)).save(ROOT / "previews" / "all-faces.png")
    sheet.crop((0, 2 * 490, sheet.width, sheet.height)).save(ROOT / "previews" / "widest-values.png")
