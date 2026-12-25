"""The Earth from orbit, over India, lit by the real Sun: satellite pictures put on a ball and lit for any moment."""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
R0 = Path(__file__).resolve().parent / "render"; S = 2; X0 = 176; W, H = (466 - X0) * S, 466 * S; RAD, CX, CY = 262, 477, 258; LON, LAT, ROLL = 103, 14, math.radians(-6); HOME = (72.9, 19.1); rad = np.radians
im = lambda n, m="RGB": np.array(Image.open(R0 / n).convert(m), np.float32) / 255
def tex(a, lon, lat):
    h, w = a.shape[:2]; x = (lon / 360 + .5) * w - .5; y = np.clip((.5 - lat / 180) * h - .5, 0, h - 1.01); x0 = np.floor(x).astype(int); y0 = y.astype(int); fx, fy = x - x0, y - y0
    if a.ndim == 3: fx, fy = fx[..., None], fy[..., None]
    g = lambda i, j: a[np.minimum(y0 + j, h - 1), (x0 + i) % w]; return (g(0, 0) * (1 - fx) + g(1, 0) * fx) * (1 - fy) + (g(0, 1) * (1 - fx) + g(1, 1) * fx) * fy
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); px, py = ((xx + .5) / S + X0 - CX) / RAD, -((yy + .5) / S - CY) / RAD; r = np.hypot(px, py); on = np.clip((1 - r) * RAD * S + .5, 0, 1); q = np.minimum(r, .9995); k = q / np.maximum(r, 1e-6); vx, vy = px * k, py * k; vz = np.sqrt(1 - q * q); RC, RS = math.cos(ROLL), math.sin(ROLL); vx, vy = vx * RC + vy * RS, -vx * RS + vy * RC
la, lo = rad(LAT), rad(LON); east = np.array([-math.sin(lo), math.cos(lo), 0]); out = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]); north = np.cross(out, east)
P = vx[..., None] * east + vy[..., None] * north + vz[..., None] * out; plat = np.degrees(np.arcsin(P[..., 2].clip(-1, 1))); plon = np.degrees(np.arctan2(P[..., 1], P[..., 0]))
def place(lon, lat): a, b = rad(lon), rad(lat); v = np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)]); x, y = v @ east, v @ north; return CX + RAD * (x * RC - y * RS), CY - RAD * (x * RS + y * RC)
def sun(day, hour):
    """Where the Sun stands (a unit vector) on a day of the year and an hour of Indian time."""
    b = 2 * math.pi * (day - 81) / 365; eq = 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b); d = rad(23.44 * math.sin(b)); l = rad(-15 * (hour - 5.5 - 12 + eq / 60)); return np.array([math.cos(d) * math.cos(l), math.cos(d) * math.sin(l), math.sin(d)])
def lights():
    """Only the lamps of the night picture: bare land and sea are blue in it, so their red part is dark."""
    a = np.array(Image.open(R0 / "night.jpg").convert("RGB").filter(ImageFilter.GaussianBlur(.6)), np.float32) / 255; return np.clip(a[..., 0] - .012 - .30 * a[..., 2], 0, 1) * 1.9
_m = None
def maps():
    global _m
    if _m is None:
        day, night, cl, wat = tex(im("day.jpg"), plon, plat), tex(lights(), plon, plat), tex(im("clouds.jpg", "L"), plon, plat), tex(im("water.png", "L"), plon, plat); t = np.array(Image.open(R0 / "height.png").convert("L").filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255
        gx = tex(np.roll(t, -1, 1) - np.roll(t, 1, 1), plon, plat); gy = tex(np.roll(t, 1, 0) - np.roll(t, -1, 0), plon, plat); E = np.stack([-np.sin(rad(plon)), np.cos(rad(plon)), 0 * plon], -1); N = np.cross(P, E); n = P - E * (gx * 5.5)[..., None] - N * (gy * 5.5)[..., None]; n /= np.linalg.norm(n, axis=-1, keepdims=True); _m = day ** 2.2, night, np.clip((cl - .10) / .8, 0, 1) ** 1.15, wat, n
    return _m
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def picture(s, dim=False):
    """RGBA, from X0 to the right edge; clear around the planet, so the time stands behind it. Darker along the edge, where the numbers are."""
    day, night, cl, wat, n = maps(); c = P @ s; lit = np.clip(n @ s, 0, 1); lit = lit * sm(-.02, .12, c); air = np.array([.30, .56, 1.]); warm = np.exp(-((c - .02) / .055) ** 2)[..., None]; sunc = np.array([1, .96, .9]) * (1 - warm * np.array([0, .42, .72])); path = (1 - vz) ** 2.2
    ground = day * np.array([1.0, 1.0, .98]) * 1.55; ca = cl[..., None] * .92 * .8; ground = ground * (1 - wat[..., None] * .25) + wat[..., None] * np.array([.004, .018, .055]); half = s + out; half = half / np.linalg.norm(half); glint = np.clip(P @ half, 0, 1) ** 220 * wat * .22
    o = ground * lit[..., None] * sunc * 1.5 + glint[..., None] * sunc * sm(0, .2, c)[..., None]; cs = np.clip(c * 1.15 + .02, 0, 1) ** .8; o = o * (1 - ca) + ca * (cs[..., None] * sunc * 1.15 + .0035); dark = sm(.06, -.12, c)[..., None]; l = night[..., None]; city = l ** 1.1 * np.array([1, .60, .22]) * 2.3 + l ** 3 * np.array([1.6, 1.5, 1.2]) * 2.2; o = o + city * dark * (1 - ca * .75) + (np.array([.0016, .0032, .0085]) + (1 - wat[..., None]) * np.array([.0040, .0052, .0072])) * dark
    haze = sm(-.03, .36, c); o = o * (1 - path[..., None] * .55 * haze[..., None]) + air * (path * haze * .95)[..., None] + np.array([1, .34, .04]) * (warm[..., 0] * path * .16)[..., None]
    h = np.maximum(r - 1, 0) * RAD; al = np.stack([sm(-.20, .30, c)] * 3, -1) * air + warm * np.array([.95, .28, .02]) * .7 + np.array([.012, .030, .075]) * 1.4; glow = (np.exp(-h / 2.6) * .9 + np.exp(-h / 8) * .16)[..., None] * al
    o = o * (1 - (.62 if not dim else .5) * sm(118, 62, (1 - r) * RAD) * sm(0, 14, (1 - r) * RAD))[..., None]
    if dim:
        g = np.clip(o - .07, 0, 1); o = g * .11 * (1 - dark) + city * dark * 1.0 * (1 - ca * .75); edge = np.exp(-((1 - r) * RAD / 2.4) ** 2)[..., None] * al * .8; o = o + edge; glow = np.exp(-h / 2.2)[..., None] * al * .55
    tone = (lambda v: np.clip(v, 0, 1) ** (1 / 2.2)) if dim else (lambda v: (1 - np.exp(-v * 1.25)) ** (1 / 2.2)); g = tone(glow) * (1 - on)[..., None]; a = np.clip(on + g.max(-1), 0, 1); o = np.minimum(tone(np.maximum(o, 0)) * on[..., None] + g, 1)   # light times cover
    z = lambda v: np.array(Image.fromarray(v.astype(np.float32)).resize((W // S, H // S), Image.LANCZOS)); a = z(a).clip(0, 1); o = np.stack([z(o[..., i]) for i in range(3)], -1) / np.maximum(a, 1 / 255)[..., None]; im = Image.fromarray((o.clip(0, 1) * 255).astype("u1")); im = im if dim else im.filter(ImageFilter.UnsharpMask(1.2, 60, 2)); im.putalpha(Image.fromarray((a * 255).astype("u1"))); return im
if __name__ == "__main__":
    import sys; from multiprocessing import Pool
    J = [(355, h, d) for d in (0, 1) for h in (3, 6.7, 7.6, 9.5, 13, 16.6, 18.2, 19.5)]
    with Pool(4) as p: A = p.starmap(picture, [(sun(d, h), m) for d, h, m in J])
    o = Image.new("RGB", (8 * 300, 2 * 470)); [o.paste(a, (i % 8 * 300, i // 8 * 470), a) for i, a in enumerate(A)]; o.save(sys.argv[1]); print(place(*HOME))
