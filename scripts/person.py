"""Bani's head: the surface measured from the photos (fit_face.py), painted skin, real hair strands.
Needs REF = folder with face.npz and skin.png; that folder is private and stays out of the repo."""
import os

from lib3d import *

RNG = np.random.default_rng(4)
REF = Path(os.environ["REF"]).resolve()
F = np.load(REF / "face.npz")
TH, ZZ, R, AY = F["TH"], F["ZZ"], F["R"], float(F["AY"])


def lerp(a, b, k):
    return a + (b - a) * k


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def radius(t, z):
    """Bilinear lookup of the measured surface."""
    u = np.clip((t + np.pi) / (2 * np.pi) * (len(TH) - 1), 0, len(TH) - 1.001)
    v = np.clip((ZZ[0] - z) / (ZZ[0] - ZZ[-1]) * (len(ZZ) - 1), 0, len(ZZ) - 1.001)
    i, j = v.astype(int), u.astype(int)
    a, b = v - i, u - j
    return (R[i, j] * (1 - b) + R[i, j + 1] * b) * (1 - a) + (R[i + 1, j] * (1 - b) + R[i + 1, j + 1] * b) * a


def outside(q):
    """Approximate distance above the scalp."""
    t = np.arctan2(q[..., 0], -(q[..., 1] - AY))
    side = np.hypot(q[..., 0], q[..., 1] - AY) - radius(t, q[..., 2])
    top = ell(q, (0, .16, .36), (.765, .93, .80))
    return np.where(q[..., 2] > .62, top, side)


def strands(pts, radius_, m, parent):
    n, k, _ = pts.shape
    hc = bpy.data.hair_curves.new("hair")
    hc.add_curves([k] * n)
    hc.position_data.foreach_set("vector", pts.astype(np.float32).ravel())
    at = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT")
    at.data.foreach_set("value", np.tile(np.linspace(1, .25, k) * radius_, n).astype(np.float32))
    return link(bpy.data.objects.new("hair", hc), m, parent)


def hair_mat(color, rough=.35):
    m = bpy.data.materials.new("strand")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    h, o = nt.nodes.new("ShaderNodeBsdfHairPrincipled"), nt.nodes.new("ShaderNodeOutputMaterial")
    h.inputs["Color"].default_value = lin(color)
    h.inputs["Roughness"].default_value = rough
    h.inputs["Random Roughness"].default_value = .3
    nt.links.new(h.outputs[0], o.inputs[0])
    return m


def head_mesh(rig):
    T, Z = np.meshgrid(TH, ZZ)
    r_ = R * (1 - .55 * smooth(-Z, 1.36, 1.62))                      # the neck narrows inside the collar, so a tilt never pokes through
    X, Y = r_ * np.sin(T), AY - r_ * np.cos(T)
    # a slight smile
    c = np.exp(-(((np.abs(X) - .24) / .10) ** 2 + ((Z + .56) / .10) ** 2)) * (np.cos(T) > .5)
    Z2 = Z + c * .035
    v = np.stack([X, Y, Z2], -1).reshape(-1, 3)
    nz, nt_ = T.shape
    i = np.arange(nz * nt_).reshape(nz, nt_)
    q = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4)
    top = len(v)
    v = np.concatenate([v, [[0, .16, 1.162]]])
    me = bpy.data.meshes.new("head")
    me.from_pydata(v.tolist(), [], q.tolist() + [[int(i[0, k]), int(i[0, k + 1]), top] for k in range(nt_ - 1)])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    uv = me.uv_layers.new()
    li = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", li)
    U = np.append(((T + np.pi) / (2 * np.pi)).ravel(), .5)
    V = np.append(((Z - ZZ[-1]) / (ZZ[0] - ZZ[-1])).ravel(), 1)
    uv.data.foreach_set("uv", np.stack([U[li], V[li]], 1).astype(np.float32).ravel())
    m = mat("face", "#D8A284", .52, sss=.10)
    nt = m.node_tree
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(str(REF / "skin.png"))
    nt.links.new(tx.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    link(bpy.data.objects.new("head", me), m, rig)
    n = np.empty(len(v) * 3, np.float32)
    me.vertices.foreach_get("normal", n)
    return v, n.reshape(-1, 3)


def build_head(rig, detail=1.0):
    v, nrm = head_mesh(rig)
    tone = "#%02X%02X%02X" % tuple(int(c * .97) for c in F["base"])
    for s in (-1, 1):
        mesh(lambda p: ss(ell(p, (s * .775, .07, -.10), (.07, .16, .25)), ell(p, (s * .85, .03, -.08), (.05, .085, .15)), .03),
             (min(s * .66, s * .90), -.14, -.40), (max(s * .66, s * .90), .28, .20), .014, mat("ear", tone, .5, sss=.1), rig)
    x, y, z = v.T
    th = np.degrees(np.arctan2(x, -(y - AY)))
    at = np.abs(th)
    line = np.interp(at, [0, 25, 38, 48, 58, 66, 74, 84, 90, 104, 120, 140, 180], [.70, .69, .64, .54, .40, .24, .14, .12, .14, .16, -.25, -.55, -.62])
    scalp = smooth(z - line, -.01, .07)
    dark = hair_mat("#1A120E")
    # ---- wavy hair, swept to one side: guide locks with children that converge on them
    area_w = np.append((np.maximum(R, .05)).ravel(), 0)            # equal density per surface area
    w = scalp * area_w * (z < 1.159) * np.where(z > .95, 1.6, 1)
    pick = lambda n, p: RNG.choice(len(v), n, p=p / p.sum())
    G, K = int(560 * detail), 12
    g = pick(G, w)
    p, nn = v[g].copy(), nrm[g]
    top = smooth(p[:, 2], .50, .95)
    front = smooth(-p[:, 1], .15, .6) * top
    length = lerp(.10, .52, top) * RNG.uniform(.85, 1.15, G)
    d = nn * .7 + np.stack([.25 * front, -.10 * front, .45 * front], 1)
    side = lerp(np.sign(p[:, 0]), 1.0, smooth(p[:, 0], -.55, -.25) * top)
    path = [p]
    for s in range(1, K):
        u = s / K
        flow = np.stack([side * lerp(.18, .95, top), lerp(.42, .30, top) - .10 * front, lerp(-.95, .15 - .80 * u, top)], 1)
        cur = path[-1]
        ph = p[:, 0] * 4 + p[:, 1] * 3
        curl = .62 * np.stack([np.sin(ph + u * 9), np.sin(ph * 1.3 + u * 8 + 1), np.sin(ph + u * 9 + 2)], 1) * top[:, None]
        d = d * .60 + (flow + curl) * .40
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        q = cur + d * (length / (K - 1))[:, None]
        lift = lerp(.022, .06 + .13 * math.sin(math.pi * min(1, u * 1.05)) ** .7, top)
        for _ in range(2):                                          # stay outside the scalp
            f0, e = outside(q), .02
            gr = np.stack([outside(q + np.eye(3)[a] * e) - f0 for a in range(3)], 1)
            gr /= np.linalg.norm(gr, axis=1, keepdims=True) + 1e-9
            most = lerp(.055, .23, smooth(q[:, 2], .55, 1.0))       # sides stay close to the head
            q = q + gr * (np.maximum(lift - f0, 0) - np.maximum(f0 - np.maximum(most, .03), 0))[:, None]
        path.append(q)
    guide = np.stack(path, 1)
    N2 = int(34000 * detail)
    r = pick(N2, w)
    order = np.empty(N2, int)
    for a in range(0, N2, 2000):
        order[a:a + 2000] = np.argmin(((v[r[a:a + 2000], None] - p[None]) ** 2).sum(-1), 1)
    off = v[r] - p[order] + RNG.normal(0, .008, (N2, 3))
    t = np.linspace(0, 1, K)[None, :, None]
    fuzz = RNG.normal(0, .010, (N2, 1, 3)) * t
    strands(guide[order] + off[:, None] * (1 - .62 * t ** .8) + fuzz, .0052, dark, rig)

    # ---- short stubble and brows on top of the painted ones, only for relief
    t3 = np.linspace(0, 1, 3)[None, :, None]
    jz = np.interp(at, np.abs(TH[180:]) * 180 / np.pi, F["jz"][180:])
    bm = smooth(np.interp(at, [0, 40, 62, 74, 88], [-.45, -.50, -.30, .10, .15]) - z, 0, .10) * (1 - smooth(at, 82, 92)) * smooth(z, jz - .06, jz + .06)
    dk, lips, brow = (np.append(F[k].ravel(), 0) for k in ("dark", "lips", "brow"))
    bm = bm * (1 - np.clip(lips * 2, 0, 1)) * np.where(at < 60, dk ** 1.5, .7)
    b = pick(int(6500 * detail), bm + 1e-12)
    dr = nrm[b] * .45 + np.array([0, -.05, -.85]) + RNG.normal(0, .22, (len(b), 3))
    dr /= np.linalg.norm(dr, axis=1, keepdims=True)
    strands(v[b][:, None] + RNG.normal(0, .006, (len(b), 1, 3)) + dr[:, None] * RNG.uniform(.02, .045, len(b))[:, None, None] * t3, .0024, dark, rig)
    b = pick(int(2600 * detail), brow * dk + 1e-12)
    k = smooth(np.abs(x[b]), .10, .30)
    dr = np.stack([np.sign(x[b]) * lerp(.5, 1, k), .22 + 0 * k, lerp(.7, -.12, k)], 1) + nrm[b] * .35 + RNG.normal(0, .10, (len(b), 3))
    dr /= np.linalg.norm(dr, axis=1, keepdims=True)
    strands(v[b][:, None] + dr[:, None] * RNG.uniform(.035, .065, len(b))[:, None, None] * t3, .0030, dark, rig)
