"""The big slanted digits of One Turn: solid hours over minutes that run out in speed lines."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
Q = 4; LEAN = .15; FONT = Path(__file__).resolve().parents[1] / "fonts/saira-extra-condensed-latin-800-normal.woff2"; hx = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
def digit(i, cell, cap, pad, m=6):
    """One leaning digit, cap high with m above and below, in a picture pad wider than its place: it may lean over its neighbour."""
    z = 20
    while -ImageFont.truetype(str(FONT), z * Q).getbbox("7", anchor="ls")[1] < cap * Q: z += 1
    f = ImageFont.truetype(str(FONT), z * Q); box = [f.getbbox(str(k)) for k in range(10)]; wd = max(b[2] - b[0] for b in box); im = Image.new("L", (int(wd) + 8 * Q, (cap + 2 * m) * Q)); ImageDraw.Draw(im).text((im.width / 2, m * Q - f.getbbox("7", anchor="ls")[1]), str(i), font=f, fill=255, anchor="ms"); k = min(1, (cell - 3) * Q / wd); im = im.resize((round(im.width * k), im.height), Image.LANCZOS); c = Image.new("L", ((cell + pad) * Q, im.height)); c.paste(im, ((c.width - im.width) // 2, 0)); return c.transform(c.size, Image.AFFINE, (1, LEAN, -LEAN * c.height / 2, 0, 1, 0), Image.BICUBIC)
def picture(i, cell, cap, pad, top, low, speed=False, edge=0, m=6):
    """top, low: the colours it fades between. speed: the lower half breaks into lines. edge: a black rim along the lower part."""
    g = digit(i, cell, cap, pad, m); a = np.array(g, float) / 255; v = (np.arange(a.shape[0]) / Q - m) / cap; col = np.stack([np.interp(v, (0, .5, 1), (t, (t + l) / 2 if not speed else n, l)) for t, n, l in zip(hx(top), hx("#ffb23f"), hx(low))], -1)[:, None, :] * np.ones((1, a.shape[1], 1))
    if speed:
        for k, y in enumerate(np.linspace(.54, .94, 6)): a *= 1 - np.clip(((.9 + .52 * k) / cap - np.abs(v - y)) * cap * Q + .5, 0, 1)[:, None]
    if edge: r = np.array(g.filter(ImageFilter.MaxFilter(2 * int(edge * Q) + 1)).filter(ImageFilter.GaussianBlur(1.5)), float) / 255 * np.clip((v - .62) / .1, 0, 1)[:, None]; o = np.maximum(a, r); col = col * (a / np.maximum(o, 1e-6))[..., None]; a = o
    return Image.fromarray(np.dstack([col.clip(0, 255), a * 255]).astype("u1"), "RGBA").resize((cell + pad, cap + 2 * m), Image.LANCZOS)
def outline(i, cell, cap, pad, color, line, lines=False, m=6):
    """The dim digit: an outline, black inside so that nothing shows through it. lines: the outline runs into solid speed lines below."""
    from scipy.ndimage import distance_transform_edt as far
    f = digit(i, cell, cap, pad, m); a = np.array(f, float) / 255; v = (np.arange(a.shape[0]) / Q - m) / cap; o = a * np.clip((line - far(a > .5) / Q) * Q + .5, 0, 1)
    if lines:
        c = np.ones(a.shape[0])
        for k, y in enumerate(np.linspace(.54, .94, 6)): c *= 1 - np.clip(((.9 + .52 * k) / cap - np.abs(v - y)) * cap * Q + .5, 0, 1)
        low = np.clip((v - .545) * cap * Q, 0, 1); body = o = np.maximum(o * (1 - low[:, None]), a * (c * low)[:, None])
    else: body = np.maximum(a, np.clip((3 - far(a <= .5) / Q) * Q + .5, 0, 1) * np.clip((v - .62) / .1, 0, 1)[:, None])
    return Image.fromarray(np.dstack([np.array(hx(color)) * (o / np.maximum(body, 1e-6))[..., None], body * 255]).clip(0, 255).astype("u1"), "RGBA").resize((cell + pad, cap + 2 * m), Image.LANCZOS)
