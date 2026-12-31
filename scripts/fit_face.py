"""Measured face surface: fuse landmarks from several photos into R(theta, z) around the head's vertical axis,
and sample skin colour, stubble and brow density from the front photo.
Usage: fit_face.py REF_DIR   (reads lm.json + front.webp, writes face.npz; REF_DIR stays out of the repo)"""
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib.path import Path as Poly
from PIL import Image
from scipy import ndimage as ndi
from scipy.interpolate import RBFInterpolator

REF = Path(sys.argv[1])
lm = json.loads((REF / "lm.json").read_text())
PX = 303.0
raw = {k: np.array(lm[k]) for k in "1234"}
P = {k: np.stack([v[:, 0] * 1086 / PX, v[:, 2] * 1086 / PX, -v[:, 1] * 1448 / PX], 1) for k, v in raw.items()}

OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
EYE_R = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
EYE_L = [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466]
BROW_R = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46]
BROW_L = [300, 293, 334, 296, 336, 285, 295, 282, 283, 276]
LIPS = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]


def align(a, b, w):
    """Similarity transform taking a onto b."""
    w = w / w.sum()
    ca, cb = (w[:, None] * a).sum(0), (w[:, None] * b).sum(0)
    u, s, vt = np.linalg.svd(((a - ca) * w[:, None]).T @ (b - cb))
    d = np.diag([1, 1, np.sign(np.linalg.det(u @ vt))])
    r = u @ d @ vt
    k = (s * np.diag(d)).sum() / (w[:, None] * (a - ca) ** 2).sum()
    return (a - ca) @ r * k + cb


front = P["3"][:468]
w = np.ones(468)
fused = front.copy()
side = [align(P[k][:468], front, w) for k in "12"]
print("side-photo fit, rms:", [round(float(np.sqrt(((s - front) ** 2).sum(1).mean())), 3) for s in side])
# x and z come from the front photo; depth is averaged with the two turned views
fused[:, 1] = .4 * front[:, 1] + .3 * side[0][:, 1] + .3 * side[1][:, 1]
cx = (front[234, 0] + front[454, 0]) / 2
cz = -770 / PX - .10
fused[:, 0] -= cx
fused[:, 2] -= cz
yc = fused[[234, 454], 1].mean()
fused[:, 1] -= yc                      # ear line at y = 0
V = fused
print("nose tip y %.2f  forehead %.2f  chin %.2f / z %.2f  half-width %.2f" % (V[4, 1], V[10, 1], V[152, 1], V[152, 2], V[454, 0]))

NT, NZ = 361, 331
TH, ZZ = np.linspace(-np.pi, np.pi, NT), np.linspace(1.158, -1.95, NZ)
T, Z = np.meshgrid(TH, ZZ)
AY = .06                                # vertical axis position


def cyl(p):
    return np.arctan2(p[:, 0], -(p[:, 1] - AY)), np.hypot(p[:, 0], p[:, 1] - AY)


def cranium(t, z):
    """Radius of an ellipsoidal braincase in direction t."""
    c, r = np.array([0, .16, .36]), np.array([.765, .93, .80])
    q = 1 - ((z - c[2]) / r[2]) ** 2
    dx, dy = np.sin(t) / r[0], -np.cos(t) / r[1]
    oy = (AY - c[1]) / r[1]
    A, B, C = dx * dx + dy * dy, dy * oy, oy * oy - q
    D = B * B - A * C
    return np.where(D > 0, (-B + np.sqrt(np.maximum(D, 0))) / A, 0)


tl, rl = cyl(V)
pts, val = [np.stack([tl, V[:, 2]], 1)], [rl]
ta, za = [g.ravel() for g in np.meshgrid(np.radians(np.arange(-180, 180, 15)), np.arange(-.45, 1.12, .13))]
far = (np.abs(ta) > np.radians(104)) | (za > V[10, 2] + .16)
pts.append(np.stack([ta[far], za[far]], 1))
val.append(cranium(ta[far], za[far]))
pts, val = np.concatenate(pts), np.concatenate(val)
# periodic in theta
pts = np.concatenate([pts + [o, 0] for o in (-2 * np.pi, 0, 2 * np.pi)])
val = np.tile(val, 3)
keep = np.abs(pts[:, 0]) < np.pi + .8
rbf = RBFInterpolator(pts[keep], val[keep], neighbors=60, smoothing=2e-4, kernel="thin_plate_spline")
R = rbf(np.stack([T.ravel(), Z.ravel()], 1)).reshape(T.shape)
R = np.where(Z > .95, cranium(T, Z), R)
k = np.clip((Z - .80) / .15, 0, 1)
R = R * (1 - k) + cranium(T, np.minimum(Z, 1.155)) * k
# under the jaw line the surface turns in to the neck
ol = V[OVAL]
to, _ = cyl(ol)
low = ol[:, 2] < .1
o = np.argsort(to[low])
jz = np.interp(np.abs(T), [0, *np.sort(np.abs(to[low])), 2.0, 2.5, np.pi], [V[152, 2], *np.sort(ol[low, 2]), -.55, -.55, -.55])
jz = ndi.gaussian_filter(jz, (0, 5), mode="wrap")
ny = .16
neck = .56 + .10 * np.clip((-1.45 - Z) / .5, 0, 1)
dn = AY - ny
Rn = -(-np.cos(T) * dn) + np.sqrt(np.maximum(neck ** 2 - (np.sin(T) * dn) ** 2, .01))
b = np.clip((jz + .02 - Z) / .26, 0, 1)
b = b * b * (3 - 2 * b)
R = R * (1 - b) + Rn * b
inside = Poly(np.stack([to, ol[:, 2]], 1)).contains_points(np.stack([T.ravel(), Z.ravel()], 1), radius=.05).reshape(T.shape)
soft = ndi.gaussian_filter(inside.astype(float), 7)
R = ndi.gaussian_filter(R, .8, mode=("nearest", "wrap")) * soft + ndi.gaussian_filter(R, 3.0, mode=("nearest", "wrap")) * (1 - soft)

# ---------- appearance from the front photo ----------
im = np.asarray(Image.open(REF / "front.webp").convert("RGB").resize((1086, 1448), Image.LANCZOS), np.float32)
X, Y = R * np.sin(T), AY - R * np.cos(T)
qx, qy = (X + cx) * PX, (-(Z + cz)) * PX
smp = lambda a, s: ndi.map_coordinates(ndi.gaussian_filter(a, s), [qy, qx], order=1, mode="nearest")
lum = im @ np.array([.3, .59, .11], np.float32)
base = np.median(im[620:680, 470:640].reshape(-1, 3), 0)
print("skin tone", base, "centre px", cx * PX)
rgb = np.stack([smp(im[..., i], 5) for i in range(3)], -1)
fine = smp(lum, 2.0)
dark = np.clip((165 - smp(lum, 5)) / 95, 0, 1)
uv = np.stack([X.ravel(), Z.ravel()], 1)
facing = np.clip((np.cos(T) - .20) / .35, 0, 1)
poly = lambda ids, g=0: ndi.gaussian_filter(Poly(V[ids][:, [0, 2]]).contains_points(uv, radius=g).reshape(T.shape).astype(float), 1.0) * (np.cos(T) > 0)
np.savez(REF / "face.npz", TH=TH, ZZ=ZZ, R=R, X=X, Y=Y, rgb=rgb, base=base, dark=dark, facing=facing, lum=fine,
         brow=np.maximum(poly(BROW_R, .03), poly(BROW_L, .03)), lips=poly(LIPS), eyes=np.maximum(poly(EYE_R), poly(EYE_L)),
         eyeR=V[EYE_R], eyeL=V[EYE_L], irisR=P["3"][468:473] - [cx, yc, cz], irisL=P["3"][473:478] - [cx, yc, cz], V=V, inside=soft, AY=AY, cx=cx, cz=cz, jz=jz[0])

# painted skin texture, unrolled around the head: photo in front, matching skin tone and beard at the sides
K = 5
up = lambda g: ndi.zoom(g, K, order=1)
Xt, Zt, Tt, ft = up(X), up(Z), up(T), up(facing)
qx, qy = (Xt + cx) * PX, -(Zt + cz) * PX
g1, g6 = ndi.gaussian_filter(im, (1, 1, 0)), ndi.gaussian_filter(im, (6, 6, 0))
kk = np.clip((np.abs(g1 - g6).max(-1) - 9) / 16, 0, 1)[..., None]
im2 = g6 * (1 - kk) + g1 * kk
ph = np.stack([ndi.map_coordinates(im2[..., i], [qy, qx], order=1, mode="nearest") for i in range(3)], -1)
at = np.degrees(np.abs(Tt))
s01 = lambda v, a, b: (lambda c: c * c * (3 - 2 * c))(np.clip((v - a) / (b - a), 0, 1))
jt = np.interp(at.ravel(), np.degrees(np.abs(TH[180:])), jz[0, 180:]).reshape(at.shape)
beard = s01(np.interp(at, [0, 40, 62, 74, 88], [-.45, -.50, -.30, .10, .15]) - Zt, 0, .10) * (1 - s01(at, 84, 96)) * s01(Zt, jt - .12, jt + .06)
sd = base * .97 * (1 - beard[..., None] * .60) + np.array([58, 44, 38]) * beard[..., None] * .60
tex = sd * (1 - ft[..., None]) + ph * ft[..., None]
under = s01(jt - .02 - Zt, 0, .10)[..., None]                     # neck
tex = tex * (1 - under) + base * .90 * under
scalp = s01(Zt - np.interp(at, [0, 25, 38, 48, 58, 66, 74, 84, 90, 104, 120, 140, 180], [.76, .75, .70, .60, .46, .28, .16, .14, .16, .18, -.22, -.52, -.58]), 0, .06)[..., None]
tex = tex * (1 - scalp) + np.array([24, 18, 16]) * scalp             # dark under the hair
Image.fromarray(np.clip(tex, 0, 255).astype("uint8")).save(REF / "skin.png")
print("texture", tex.shape)

# clay preview from three angles
rows = []
for a in (-35, 0, 35):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    x, y = X * c - Y * s, X * s + Y * c
    W = 420
    img, zb = np.full((620, W), .12), np.full((620, W), 9.)
    f = [ndi.zoom(g, 5, order=1) for g in (x, y, Z)]
    q = np.stack([x, y, Z], -1)
    n = np.cross(np.gradient(q, axis=0), np.gradient(q, axis=1))
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    sh = ndi.zoom(np.clip(n @ np.array([-.45, -.75, .48]), 0, 1), 5, order=1)
    ix, iy = (W / 2 + f[0] * 215).astype(int).ravel(), (265 - f[2] * 215).astype(int).ravel()
    ok = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < 620)
    od = np.argsort(-f[1].ravel()[ok])
    img[iy[ok][od], ix[ok][od]] = sh.ravel()[ok][od]
    rows.append(img)
Image.fromarray((np.concatenate(rows, 1) * 255).astype("uint8")).save(REF / "clay.png")
