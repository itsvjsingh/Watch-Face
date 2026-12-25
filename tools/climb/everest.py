"""Everest as seen from above Pumori: real heights, a real satellite photo for the ground, and the light of the sun worked out."""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
R = Path(__file__).parent / "render"; J = json.loads((R / "place.json").read_text()); M = J["metres"]; N = 2 ** J["zoom"] * 256; W = 932
H = gaussian_filter(np.array(Image.open(R / "height.png"), float) / 10 + 3000, .8); G = (np.array(Image.open(R / "ground.jpg"), np.float32) / 255) ** 2 * 1.7; G = [G[..., k] for k in range(3)]
S_ = gaussian_filter(H, .7); gy, gx = np.gradient(S_, M); AO = np.clip(1 + (H - gaussian_filter(H, 9)) / 230, .35, 1.12) * np.clip(1 + (H - gaussian_filter(H, 35)) / 900, .45, 1.1)
def px(lon, lat): r = math.radians(lat); return (lon + 180) / 360 * N - J["x"], (1 - math.asinh(math.tan(r)) / math.pi) / 2 * N - J["y"]
def samp(A, x, y):
    x = np.clip(x, 0, A.shape[1] - 1.01); y = np.clip(y, 0, A.shape[0] - 1.01); i = x.astype(int); j = y.astype(int); u = x - i; v = y - j; return A[j, i] * (1 - u) * (1 - v) + A[j, i + 1] * u * (1 - v) + A[j + 1, i] * (1 - u) * v + A[j + 1, i + 1] * u * v
def direction(az, el): a, e = math.radians(az), math.radians(el); return np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])   # east, south, up
# where the eye stands and looks: lon, lat, metres
EYE, AIM, FOV, CX, CY = (86.8315, 28.0135, 7250), (86.925, 27.9882, 8300), 41, .5, .36
_e, _t = px(*EYE[:2]), px(*AIM[:2]); O = np.array([_e[0] * M, _e[1] * M, EYE[2]]); F = np.array([(_t[0] - _e[0]) * M, (_t[1] - _e[1]) * M, AIM[2] - EYE[2]]); F /= np.linalg.norm(F); RT = np.array([-F[1], F[0], 0]); RT /= np.linalg.norm(RT); UP = np.array([0, 0, 1.]) - F * F[2]; UP /= np.linalg.norm(UP); PX = 2 * math.tan(math.radians(FOV) / 2) / W
def march(near=300, far=26000):
    """For every dot of the picture: how far the ground is, and whether there is any."""
    X, Y = np.meshgrid((np.arange(W) + .5 - W * CX) * PX, (W * CY - np.arange(W) - .5) * PX); d = F + X[..., None] * RT + Y[..., None] * UP; d /= np.linalg.norm(d, axis=-1, keepdims=True); d = d.reshape(-1, 3); t = np.full(len(d), float(near)); hit = np.zeros(len(d), bool); act = np.arange(len(d)); prev = t.copy()
    while len(act):
        p = O + d[act] * t[act, None]; g = p[:, 2] - samp(H, p[:, 0] / M, p[:, 1] / M); h = g < 0; hit[act[h]] = True; a2 = act[~h]; g = g[~h]; prev[a2] = t[a2]; t[a2] += np.maximum(t[a2] * PX * 1.2, g * .35); act = a2[t[a2] < far]
    a, b = prev[hit], t[hit]
    for _ in range(9): m = (a + b) / 2; p = O + d[hit] * m[:, None]; g = p[:, 2] < samp(H, p[:, 0] / M, p[:, 1] / M); b = np.where(g, m, b); a = np.where(g, a, m)
    t[hit] = b; t[~hit] = np.inf; return t.reshape(W, W), d.reshape(W, W, 3), hit.reshape(W, W)
def project(x, y, h): v = np.array([x * M, y * M, h]) - O; k = v @ F; return v @ RT / k / PX + W * CX, W * CY - v @ UP / k / PX, float(np.linalg.norm(v))
def lit(t, d, hit, L):
    """The ground in the light of a sun in direction L."""
    p = O + d[hit] * t[hit][:, None]; x, y, h = p[:, 0] / M, p[:, 1] / M, p[:, 2]; n = np.stack([-samp(gx, x, y), -samp(gy, x, y), np.ones(len(x))], -1); n /= np.linalg.norm(n, axis=1, keepdims=True)
    a = np.stack([samp(q, x * 2 + .5, y * 2 + .5) for q in G], -1) / (.30 + .80 * np.clip(n @ direction(127, 69), 0, 1))[:, None]   # the photo's own sunlight taken out (26 April 2024, sun 69 degrees high)
    g = a.mean(-1, keepdims=True); a = np.clip(a, .02, 1.15) * .86; snow = np.clip((g - .35) / .35, 0, 1); r = g * (1 - snow) + snow * (.62 + .22 * np.clip(g, 0, 1.1)); a = r * (1 + (a / np.maximum(g, 1e-3) - 1) * (.38 * (1 - snow) + .06 * snow)) * (1 - .28 * (1 - snow))
    b = G[1]; bx = samp(b, x * 2 + 1.3, y * 2 + .5) - samp(b, x * 2 - .3, y * 2 + .5); by = samp(b, x * 2 + .5, y * 2 + 1.3) - samp(b, x * 2 + .5, y * 2 - .3); n = n + np.stack([-bx, -by, 0 * bx], -1) * .17; n /= np.linalg.norm(n, axis=1, keepdims=True); lam = np.clip(n @ L, 0, None); vis = np.ones(len(x)); q = p + n * 10; st = 28.
    for k in range(72): q = q + L * st; st *= 1.055; z = q[:, 2] - samp(H, q[:, 0] / M, q[:, 1] / M); vis = np.minimum(vis, np.clip(.5 + z / (st * k * .03 + 12), 0, 1))
    el = math.degrees(math.asin(L[2])); T = np.exp(-np.array([.05, .13, .34]) * min(11, 1 / max(.07, L[2] + .05)) * .55); day = np.clip((el + 5) / 12, 0, 1); sun = np.array([1., .96, .90]) * T * 3.3 * np.clip((el + 1.2) / 2., 0, 1); sky = np.array([.19, .32, .62]) * (.08 + .50 * day)
    c = a * (lam[:, None] * vis[:, None] * sun + sky * (.45 + .55 * n[:, 2:3]) * samp(AO, x, y)[:, None] + .08 * sun * np.clip(.7 - n[:, 2:3], 0, 1) * day); fog = 1 - np.exp(-t[hit][:, None] / np.array([75000, 52000, 32000.]) * np.clip(1.8 - h[:, None] / 8000, .35, 2)); return c * (1 - fog) + (np.array([.32, .46, .74]) * (.05 + .55 * day) + sun * .10 * max(0, 1 - el / 20)) * fog
def scene(geo, az, el, moon=None):
    """The whole view, 0 to 1. moon: 0 to 1, a night with that much moonlight."""
    t, d, hit = geo; im = np.zeros((W, W, 3)); L = direction(az, el); e = np.clip(d[..., 2], 0, 1)[..., None]; day = np.clip((el + 6) / 14, 0, 1); ca = np.clip(d @ L, 0, 1)[..., None]; warm = np.clip(1 - abs(el - 1) / 14, 0, 1) if moon is None else 0
    if moon is None: im += np.array([.10, .22, .55]) * day * np.exp(-e / .13) * .55 + np.array([1., .42, .13]) * warm * np.exp(-e / .055) * (.10 + 1.1 * ca ** 8) + np.array([1., .75, .5]) * warm * ca ** 90 * np.exp(-e / .05) * .5
    night = lit(t, d, hit, direction(235, 38)).mean(-1, keepdims=True) * np.array([.055, .075, .125]) if el < -1 or moon is not None else 0
    if moon is not None: im[hit] = night * (.20 + .42 * moon)
    else:
        k = np.clip((el + 6) / 5, 0, 1); im[hit] = lit(t, d, hit, L) * k + night * .35 * (1 - k); im *= np.interp(el, (-4, 8, 25), (1.25, 1.1, .74))
    return np.clip((im * (2.51 * im + .03)) / (im * (2.43 * im + .59) + .14), 0, 1) ** (1 / 2.2)
# the South Col route, roughly: from the icefall over the camps to the top
WAY = [(86.8620, 28.0010), (86.8700, 27.9930), (86.8765, 27.9880), (86.8880, 27.9835), (86.9010, 27.9800), (86.9120, 27.9745), (86.9190, 27.9705), (86.9245, 27.9715), (86.9300, 27.9735), (86.9287, 27.9790), (86.9268, 27.9850), (86.9252, 27.9880)]
CAMPS = [("CAMP 1", 86.8765, 27.988, 6065), ("CAMP 2", 86.901, 27.98, 6400), ("CAMP 3", 86.919, 27.9705, 7162), ("SOUTH COL", 86.93, 27.9735, 7906), ("SUMMIT", 86.9252, 27.988, 8849)]
def climb(t, n=480):
    """Dots along the route: x, y in the picture, in sight or not, and how much of the climb is done there (0 to 1). And each camp's x, y, part."""
    from scipy.interpolate import PchipInterpolator as I
    P = np.array([px(*q) for q in WAY]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, s[-1], n); x, y = I(s, P[:, 0])(u), I(s, P[:, 1])(u); h = samp(H, x, y); Q = []
    for a, b, c in zip(x, y, h): X, Y, k = project(a, b, c + 14); Q.append((X, Y, 0 <= X < W and 0 <= Y < W and k < t[int(Y), int(X)] + 130))
    # it starts where the round glass begins
    Q = np.array(Q); i = int(np.argmax(np.hypot(Q[:, 0] - W / 2, Q[:, 1] - W / 2) < W / 2 - 26)); part = (np.arange(n) - i) / (n - 1 - i); C = []
    for name, lo, la, m in CAMPS: a, b = px(lo, la); j = int(np.argmin((x - a) ** 2 + (y - b) ** 2)); C.append((name, *Q[j, :2], float(part[j]), m))
    return Q[i:], part[i:], C
