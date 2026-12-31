"""Hero: an anamorphic sculpture. Thousands of floating blocks orbit past the camera and, from exactly one
angle, line up into Bani's portrait and name. Each block slides along its own line of sight, so the picture is
exact at the sweet spot and pure chaos everywhere else. Needs REF/key.png (keyart.py)."""
import os

from hero_text import NF, orbit
from lib3d import *

if sys.argv[2] == "all":
    FRAMES = range(NF)
key = Path(os.environ["REF"]).resolve() / "key.png"
art = np.asarray(Image.open(key), np.float32) / 255
AH, AW = art.shape[:2]
rn = np.random.default_rng(12)
D, FW = 10.0, 7.2                                   # camera distance, width of the picture plane at the focus
PXU = FW / AW
lum = art[..., :3] @ np.array([.3, .59, .11], np.float32)
det = np.abs(np.diff(lum, axis=0, append=0)) + np.abs(np.diff(lum, axis=1, append=0))

# ---------- cut the picture into blocks: small around eyes and mouth, large in calm areas
cells = []


def cut_(x, y, s):
    a = art[y:y + s, x:x + s, 3]
    if a.size == 0 or a.max() < .02:
        return
    face_ = 1846 - 330 < x < 1846 + 330 and 200 < y < 900
    big = 80 if not face_ else 40
    busy = det[y:y + s, x:x + s].mean() > (.020 if face_ else .05)
    edge = a.min() < .98
    if s > 20 and (s > big or ((busy or edge) and rn.random() < .93)):
        h = s // 2
        for i in (0, h):
            for j in (0, h):
                cut_(x + i, y + j, h)
        return
    cells.append((x, y, s, edge))


for y in range(0, AH, 160):
    for x in range(0, AW, 160):
        cut_(x, y, 160)
C = np.array([(x, y, s) for x, y, s, e in cells], float)
E_ = np.array([e for *_, e in cells])
print("blocks", len(C), "edge", int(E_.sum()))

# depth of each block along its line of sight: flowing waves plus scatter
cx, cy = (C[:, 0] + C[:, 2] / 2 - AW / 2) * PXU, -(C[:, 1] + C[:, 2] / 2 - AH / 2) * PXU
wave = np.sin(cx * 1.5 + cy * 1.1) * .5 + np.sin(cx * .7 - cy * 2.3 + 1) * .5
s = np.clip(1.03 + .20 * wave + rn.normal(0, .17, len(C)), .62, 1.55)
half = C[:, 2] / 2 * PXU * 1.012
cam0 = np.array([0, -D, 0])


def quadtex(m, emit):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    out = nt.nodes["Material Output"]
    tx, em, mx, tr, mx2 = (nt.nodes.new(k) for k in ("ShaderNodeTexImage", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader"))
    tx.image = IMG
    tx.extension = "EXTEND"
    # a glint that travels over the picture, block by block
    at, sub, mul, exp, add = (nt.nodes.new(k) for k in ("ShaderNodeAttribute", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath"))
    at.attribute_name = "sweep"
    sub.operation, mul.operation, exp.operation, add.operation = "SUBTRACT", "MULTIPLY", "POWER", "MULTIPLY_ADD"
    nt.links.new(at.outputs["Fac"], sub.inputs[0])
    nt.links.new(sub.outputs[0], mul.inputs[0])
    nt.links.new(sub.outputs[0], mul.inputs[1])
    exp.inputs[0].default_value = .0001
    k = nt.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    k.inputs[1].default_value = 34
    nt.links.new(mul.outputs[0], k.inputs[0])
    nt.links.new(k.outputs[0], exp.inputs[1])
    nt.links.new(exp.outputs[0], add.inputs[0])
    add.inputs[1].default_value, add.inputs[2].default_value = .30, emit
    nt.links.new(add.outputs[0], em.inputs["Strength"])
    nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    nt.links.new(tx.outputs["Alpha"], mx2.inputs[0])
    nt.links.new(tr.outputs[0], mx2.inputs[1])
    nt.links.new(em.outputs[0], mx2.inputs[2])
    nt.links.new(mx2.outputs[0], out.inputs[0])
    return sub


IMG = bpy.data.images.load(str(key))
FRONT = mat("front", "#FFFFFF")
SWEEP = quadtex(FRONT, 1.0)
SIDE = mat("side", "#FFFFFF", .42)
an = SIDE.node_tree.nodes.new("ShaderNodeAttribute")
an.attribute_name = "col"
bs = SIDE.node_tree.nodes["Principled BSDF"]
SIDE.node_tree.links.new(an.outputs["Color"], bs.inputs["Base Color"])
SIDE.node_tree.links.new(an.outputs["Color"], bs.inputs["Emission Color"])
bs.inputs["Emission Strength"].default_value = .28

V, FC, UV, MI, COL, SW = [], [], [], [], [], []
for i, (x, y, q) in enumerate(C):
    c = np.array([cx[i], 0, cy[i]])
    h, k = half[i], s[i]
    ctr = cam0 + (c - cam0) * k
    a = art[int(y):int(y + q), int(x):int(x + q)]
    w = a[..., 3:].sum() + 1e-6
    col = ((a[..., :3] * a[..., 3:]).sum((0, 1)) / w) ** 2.2
    dark = col.max() < .035
    col = col * 1.1 + (np.array(lin(PERI)[:3]) * .16 if dark else 0)
    o = len(V)
    dep = 0 if E_[i] else float(np.clip(h * 2 * rn.uniform(.5, 1.5), .03, .34))
    for yy in (0, dep):
        for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            v = ctr + np.array([dx * h * k, 0, dz * h * k])
            # the back of a block recedes along the line of sight, so its sides are hidden from the sweet spot
            V.append(v if yy == 0 else cam0 + (ctr + (v - ctr) * .97 - cam0) * (1 + yy / (D * k)))
        if not dep:
            break
    m = .006 * q
    u0, u1, v1, v0 = (x - m) / AW, (x + q + m) / AW, 1 - (y - m) / AH, 1 - (y + q + m) / AH
    fs = [(0, 1, 2, 3)]
    if dep:
        fs += [(1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0), (5, 4, 7, 6)]
    on_face = np.hypot((x + q / 2 - 1846) / 330, (y + q / 2 - 520) / 430) < 1
    sw = 99 if on_face else (x + .45 * y) / AW + rn.normal(0, .035)      # no glint on the face
    for j, f_ in enumerate(fs):
        FC.append([o + z for z in f_])
        MI.append(0 if j == 0 else 1)
        UV += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)] if j == 0 else [(0, 0)] * 4
        COL.append([*col, 1])
        SW.append(sw)
me = bpy.data.meshes.new("blocks")
me.from_pydata([tuple(v) for v in V], [], FC)
me.materials.append(FRONT)
me.materials.append(SIDE)
me.polygons.foreach_set("material_index", MI)
me.uv_layers.new().data.foreach_set("uv", np.array(UV, np.float32).ravel())
me.color_attributes.new("col", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.repeat(np.array(COL, np.float32), 4, 0).ravel())
me.attributes.new("sweep", "FLOAT", "FACE").data.foreach_set("value", np.array(SW, np.float32))
link(bpy.data.objects.new("blocks", me))

# faint dust, so the space has depth
dm = mat("dust", PERI, .5, emit=1.2)
dj = mat("dustj", JADE, .5, emit=1.6)
for i in range(110):
    p = rn.normal(size=3)
    p = p / np.linalg.norm(p) * rn.uniform(4.5, 8)
    q = p * [1, 1, .55] - cam0                       # keep dust off the portrait and the type at the sweet spot
    if q[1] > .1:
        u_, v_ = q[0] / q[1] * D / PXU + AW / 2, AH / 2 - q[2] / q[1] * D / PXU
        if np.hypot(u_ - 1846, v_ - 566) < 560 or (60 < u_ < 1340 and 170 < v_ < 1090):
            continue
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rn.uniform(.008, .022), location=tuple(p * [1, 1, .55]))
    bpy.context.object.data.materials.append(dj if i % 3 else dm)

area((5, -6, 6), (0, 0, 0), 5, 700, "#FFF4E4")
area((-6, 3, 3), (0, 0, 0), 5, 500, PERI)
area((3, 6, -2), (0, 0, 0), 5, 350, JADE)
world("#0A0D14", 1)
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = 0
sc.cycles.transparent_max_bounces = 24
co = camera(36 * D / FW, 1200, 560)
co.data.sensor_width = 36


def pose(f):
    t = f / NF
    u = orbit(f)
    a = math.tau * u
    lift = math.sin(math.pi * u) ** 2
    dist = D * (1 + .10 * lift)
    el = .38 * math.sin(math.pi * u) * math.sin(math.tau * u * .5 + .2) * (1 if 0 < u < 1 else 0)
    p = Vector((dist * math.sin(a) * math.cos(el), -dist * math.cos(a) * math.cos(el), dist * math.sin(el)))
    aim(co, p, (0, 0, 0))
    h = ((t + .25) % 1)                              # one glint crosses while the picture is together
    SWEEP.inputs[1].default_value = -.35 + 2.0 * np.clip((h - .06) / .36, 0, 1)


run(pose, frames=list(FRAMES))
