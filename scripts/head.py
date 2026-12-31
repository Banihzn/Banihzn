"""Signed distance sculpt of the head. Units: 1 = 303 px in the reference photo; z up, face toward -y."""
import numpy as np


def ell(p, c, r):
    q = (p - np.array(c)) / np.array(r)
    k0 = np.linalg.norm(q, axis=-1)
    return k0 * (k0 - 1) / np.maximum(np.linalg.norm(q / np.array(r), axis=-1), 1e-6)


def cap(p, a, b, ra, rb=None):
    a, b = np.array(a, float), np.array(b, float)
    rb = ra if rb is None else rb
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1) - (ra + (rb - ra) * t)


def su(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def ss(a, b, k):
    return -su(-a, b, k)


EX, EZ = .335, .10          # eye position


def skull(p):
    d = ell(p, (0, .12, .42), (.75, .90, .72))
    d = su(d, ell(p, (0, -.16, -.14), (.71, .64, .72)), .16)
    d = su(d, ell(p, (0, -.22, -.66), (.60, .50, .38)), .18)
    d = su(d, ell(p, (0, -.52, -.90), (.27, .22, .19)), .16)
    d = su(d, ell(p, (0, -.58, -.55), (.32, .22, .26)), .14)
    for s in (-1, 1):
        d = su(d, ell(p, (s * .40, -.46, -.20), (.24, .22, .22)), .14)
        d = su(d, ell(p, (s * .52, -.02, -.60), (.16, .30, .22)), .14)
    return d


def face(p, lids=True):
    d = skull(p)
    for s in (-1, 1):
        d = ss(d, ell(p, (s * EX, -.88, EZ), (.21, .17, .12)), .09)
        d = su(d, ell(p, (s * .33, -.70, .275), (.25, .075, .065)), .09)
        if lids:
            c = (s * EX, -.585, EZ)
            d = su(d, np.maximum(ell(p, c, (.185, .172, .170)), EZ + .034 - p[..., 2] - .10 * (s * p[..., 0] - EX) ** 2), .015)
            d = su(d, np.maximum(ell(p, c, (.180, .165, .165)), p[..., 2] - EZ + .062), .02)
        d = su(d, ell(p, (s * .125, -.86, -.235), (.085, .10, .072)), .05)
        ear = ss(ell(p, (s * .76, .10, -.14), (.075, .17, .26)), ell(p, (s * .85, .06, -.12), (.06, .09, .16)), .03)
        d = su(d, ear, .05)
    d = su(d, cap(p, (0, -.72, .20), (0, -.935, -.185), .070, .122), .08)
    for s in (-1, 1):
        d = ss(d, ell(p, (s * .062, -.95, -.325), (.036, .05, .035)), .02)
    d = su(d, ell(p, (0, -.775, -.520), (.225, .085, .050)), .025)
    d = su(d, ell(p, (0, -.765, -.630), (.200, .090, .062)), .025)
    d = ss(d, cap(p, (-.20, -.86, -.578), (.20, -.86, -.578), .012), .02)
    return su(d, cap(p, (0, .14, -.75), (0, .22, -1.75), .50, .56), .12)
