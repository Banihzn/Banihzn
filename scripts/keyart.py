"""Poster that the hero sculpture resolves into: relit portrait, disc and name on transparent ground.
Usage: keyart.py REF_DIR FONT_TTF_DIR   (writes REF_DIR/key.png, which stays out of the repo)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

REF, FD = Path(sys.argv[1]), Path(sys.argv[2])
W, H = 2400, 1120
JADE, PERI, ICE = (np.array(c, np.float32) for c in ((98, 210, 176), (127, 143, 230), (226, 232, 255)))
s01 = lambda v, a, b: (lambda c: c * c * (3 - 2 * c))(np.clip((v - a) / (b - a), 0, 1))

im = np.asarray(Image.open(REF / "front.webp").convert("RGB").resize((1086, 1448), Image.LANCZOS), np.float32)
lum = im @ np.array([.3, .59, .11], np.float32)
sat = im.max(-1) - im.min(-1)
fg = ndi.binary_opening(ndi.binary_fill_holes(ndi.binary_closing((lum < 160) | (sat > 24), iterations=3)), iterations=2)
lb, n = ndi.label(fg)
fg = lb == 1 + np.argmax(ndi.sum(fg, lb, range(1, n + 1)))
gy, gx = np.mgrid[0:1448, 0:1086].astype(np.float32)
core = ndi.binary_erosion(fg, iterations=7)
a = np.clip(ndi.gaussian_filter(ndi.binary_erosion(fg, iterations=2).astype(np.float32), 1.6), 0, 1)
wisps = s01(178 - lum, 0, 70) * ndi.binary_dilation(fg, iterations=16) * (gy < 760)
a = np.maximum(a, wisps * .9)
# colours near the outline come from just inside it, so no grey studio halo is left
idx = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True)
im = np.where(core[..., None], im, np.minimum(im, im[idx[0], idx[1]] * 1.05))

# relight with the measured surface: key from the upper left, jade kicker from the right
F = np.load(REF / "face.npz")
mid = float(F["cx"]) * 303
st = 3
px, py = np.meshgrid(np.arange(0, 1086, st), np.arange(0, 1448, st))
X, Z = (px - mid) / 303, .10 - (py - 770) / 303
fr = np.abs(F["TH"]) < 1.62
fx, fy = F["X"][:, fr].copy(), F["Y"][:, fr]
c = fx.shape[1] // 2
fx[:, c:] = np.maximum.accumulate(fx[:, c:], 1)
fx[:, :c + 1] = np.minimum.accumulate(fx[:, c::-1], 1)[:, ::-1]
ri = np.clip((F["ZZ"][0] - Z[:, 0]) / (F["ZZ"][0] - F["ZZ"][-1]) * (len(F["ZZ"]) - 1), 0, len(F["ZZ"]) - 1.001).astype(int)
dep = np.stack([np.interp(X[0], fx[i], fy[i]) for i in ri])
e2 = 1 - ((X / 2.15) ** 2 + ((Z + 2.12) / 1.04) ** 2)
dep = np.where(e2 > 0, np.minimum(dep, .22 - .62 * np.sqrt(np.maximum(e2, 0))), dep)
e3 = 1 - ((X / .84) ** 2 + ((Z - .50) / .77) ** 2)
dep = np.where((e3 > 0) & (Z > .55), np.minimum(dep, .14 - .95 * np.sqrt(np.maximum(e3, 0))), dep)
dep = ndi.gaussian_filter(dep, 5)
gz, gx_ = np.gradient(dep, 3 / 303)
nn = np.stack([gx_, -np.ones_like(gx_), -gz], -1)
nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
full = lambda g: ndi.map_coordinates(g, [gy / st, gx / st], order=1, mode="nearest")
key = full(ndi.gaussian_filter(np.clip(nn @ (np.array([-.55, -.68, .48])), 0, 1), 2))
edge = np.exp(-ndi.distance_transform_edt(fg) / 17)                 # rim follows the outline
right, left = s01(gx, mid + 60, mid + 330), s01(-gx, -mid + 60, -mid + 330)
v = im / 255
v = v ** 1.10
v = v * (.52 + .66 * key)[..., None]
v = np.clip(v, 0, 1)
v = v + (.20 * edge * right)[..., None] * JADE / 255 * 2.2 + (.16 * edge * left)[..., None] * PERI / 255 * 2.2
v = v + (np.clip(.10 - v.mean(-1), 0, 1) * .55)[..., None] * PERI / 255      # lift the black tee off the dark page
v = np.clip(v, 0, 1) * 255

art = np.zeros((H, W, 4), np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
CX, CY, RAD = 1846, 566, 496
d = np.hypot(xx - CX, yy - CY)
t = np.clip((yy - (CY - RAD)) / (2 * RAD), 0, 1)[..., None]
disc = (PERI * .92) * (1 - t) + JADE * .86 * t
ring = np.clip(RAD - d + .5, 0, 1)
art[..., :3], art[..., 3] = disc, ring
k = 1.0
ox, oy = int(CX - mid * k), H - 1448 + 30
y0, y1 = max(0, oy), min(H, oy + 1448)
sy = slice(y0 - oy, y1 - oy)
fa = a[sy][..., None]
reg = art[y0:y1, ox:ox + 1086]
reg[..., :3] = reg[..., :3] * (1 - fa) + v[sy] * fa
reg[..., 3] = np.maximum(reg[..., 3], fa[..., 0])
# the head breaks out of the disc, the shoulders are cut by it
art[..., 3] *= np.where(yy > CY, ring, 1)
nm = Image.new("L", (W, H), 0)
dr = ImageDraw.Draw(nm)
f = ImageFont.truetype(str(FD / "cp700.ttf"), 292)
for s, y in (("BANI", 420), ("HAZNEVI", 690)):
    dr.text((116, y), s, font=f, fill=255, anchor="ls")
m = np.asarray(nm, np.float32) / 255
art[..., :3] = art[..., :3] * (1 - m[..., None]) + np.array([236, 239, 246]) * m[..., None]
art[..., 3] = np.maximum(art[..., 3], m)
art[..., 3] *= 255
out = Image.fromarray(np.clip(art, 0, 255).astype("uint8"), "RGBA")
out.save(REF / "key.png")
bg = Image.new("RGBA", (W, H), "#0A0D14")
bg.alpha_composite(out)
bg.convert("RGB").resize((1500, 700), Image.LANCZOS).save(REF / "key_view.png")
