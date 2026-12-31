"""3D project cards. Usage: cards3d.py OUT_DIR frames|all samples scale NAME"""
import os

from lib3d import *

NC = 60
NAME = sys.argv[5]
tau = math.tau
co = camera(70, 760, 440)
world("#1A2140", .5)
area((3.5, -4, 5.5), (0, 0, .3), 3, 330, "#FFF1DC")
area((-4.5, -1.5, 3.5), (0, 0, .4), 3, 230, "#8FA0FF")
area((0, 4, 3.5), (0, 0, .5), 3, 120, "#C9D3FF")
box((60, 60, .1), (0, 0, -.05 if NAME != "space" else -9), mat("ground", "#1B2340", .55), bevel=0)
M["slab"] = mat("slab", "#2A3352", .5)
M["pale"] = mat("pale", "#C9D0E8", .45)
sc.view_settings.exposure = .5


def view(loc, target, lens=70):
    sc.camera.data.lens = lens * .70
    sc.camera.data.shift_y = -.085       # leaves room for the caption
    aim(sc.camera, loc, target)


def pulse(t, a, b, c, d):
    return ease(t, a, b) * (1 - ease(t, c, d))


def grow(o, k):
    """Scale from the local origin; hide at zero."""
    o.scale = (max(k, 1e-3),) * 3


def rag():
    view((0, -9.2, 4.6), (.05, 0, .74), 80)
    # document
    doc = empty((-1.95, 0, .78))
    doc.rotation_euler = (-.28, 0, .30)
    box((1.0, .05, 1.36), (0, 0, 0), M["white"], doc, .03)
    for i, w in enumerate((.5, .74, .62, .78, .46, .72, .58)):
        box((w, .02, .055), (-.40 + w / 2, -.03, .48 - i * .155), M["jade"] if i == 3 else M["pale"], doc, .01)
    scan = box((1.12, .03, .025), (0, -.06, 0), M["pglow"], doc, .005)
    # embedding space
    sp = empty((0, 0, .95))
    rn = np.random.default_rng(6)
    cs = [(-.45, .2, .35), (.5, -.1, .4), (-.4, -.2, -.4), (.45, .3, -.38), (0, 0, 0)]
    pts = np.concatenate([rn.normal(c, .13 if any(c) else .24, (11, 3)) for c in cs])
    near = np.argsort(np.linalg.norm(pts, axis=1))[1:6]
    hit = mat("hit", PERI, .4, emit=.6)
    for i, p in enumerate(pts):
        ball(.065 if i in near else .045, tuple(p), hit if i in near else M["peri"], sp)
    links = [tube([(0, 0, 0), tuple(pts[i])], .012, M["jglow"], sp) for i in near]
    q = ball(.09, (0, 0, 0), mat("q", "#F4F7FF", .3, emit=3), sp)
    cube = []
    for a in (-.85, .85):
        for b in (-.75, .75):
            cube += [((a, b, -.75), (a, b, .75)), ((a, -.75, b), (a, .75, b)), ((-.85, a / .85 * .75, b), (.85, a / .85 * .75, b))]
    for a, b in cube:
        tube([a, b], .007, M["pale"], sp)
    # answer
    an = empty((1.95, 0, .78))
    an.rotation_euler = (-.28, 0, -.30)
    box((1.15, .05, 1.1), (0, 0, 0), M["slab"], an, .05)
    rows = []
    for i, w in enumerate((.84, .72, .88, .5)):
        e = empty((-.44, -.04, .36 - i * .16), an)
        box((w, .02, .06), (w / 2, 0, 0), M["white"], e, .01)
        rows.append(e)
    chip = empty((-.12, -.05, -.34), an)
    box((.64, .04, .2), (0, 0, 0), M["jglow"], chip, .04)
    tx = bpy.data.curves.new("tx", "FONT")
    tx.font = bpy.data.fonts.load(os.path.join(os.environ["FONT_TTF"], "jb700.ttf"))
    tx.body, tx.size, tx.align_x, tx.align_y, tx.extrude = "page 12", .125, "CENTER", "CENTER", .004
    to = link(bpy.data.objects.new("tx", tx), M["dark"], chip)
    to.location, to.rotation_euler = (0, -.03, 0), (math.pi / 2, 0, 0)
    glow(M["jglow"], 1.2)

    def pose(t):
        scan.location.z = .55 * math.cos(tau * t * 2)
        sp.rotation_euler = (0, 0, tau * t / 4 * 0 + .45 * math.sin(tau * t))
        k = ease(t, .04, .28)
        out = ease(t, .93, 1)
        q.location = (-1.5 * (1 - k), -.4 * math.sin(math.pi * k), .55 * math.sin(math.pi * k))
        grow(q, ease(t, 0, .06) * (1 - out))
        h = pulse(t, .30, .36, .92, .98)
        c = np.array(lin(PERI)) * (1 - h) + np.array(lin(JADE)) * h
        n = hit.node_tree.nodes["Principled BSDF"]
        n.inputs["Base Color"].default_value = n.inputs["Emission Color"].default_value = c.tolist()
        glow(hit, .5 + 2.5 * h)
        for i, l in enumerate(links):
            grow(l, pulse(t, .29 + i * .01, .36 + i * .01, .92, .97))
        for i, r_ in enumerate(rows):
            r_.scale = (max(1e-3, pulse(t, .42 + i * .07, .50 + i * .07, .92, .98)), 1, 1)
        grow(chip, pulse(t, .72, .77, .92, .97) * (1 + .12 * pulse(t, .74, .77, .77, .82)))
    return pose


def gait():
    view((3.2, -8.4, 2.7), (.45, 0, 1.42), 64)
    box((3.3, 1.15, .16), (0, 0, .10), M["dark"], bevel=.06)
    belt = [box((.035, .86, .012), (0, 0, .186), M["peri"], bevel=.003) for _ in range(12)]
    for y in (-.62, .62):
        box((3.3, .07, .22), (0, y, .14), M["pale"], bevel=.03)
        tube([(-1.35, y, .2), (-1.35, y, 1.75), (-.3, y, 1.75)], .035, M["metal"])
    tube([(-1.35, -.62, 1.75), (-1.35, .62, 1.75)], .035, M["metal"])
    hipf = lambda u: 9 + 23 * math.cos(tau * u)
    kneef = lambda u: 22 - 6 * math.cos(tau * u) - 14 * math.cos(2 * tau * u - .9) + 17 * math.cos(tau * (u - .74))
    pel = empty((0, 0, 1.52))
    ball(.24, (0, 0, .05), M["pants"], pel, (.85, 1.1, .75))
    ball(.27, (.02, 0, .50), M["white"], pel, (.78, 1.12, 1.35))
    ball(.17, (.05, 0, 1.06), M["skin"], pel)
    ball(.178, (.025, 0, 1.10), M["hair"], pel, (1, 1, .9))
    legs = []
    for s in (-1, 1):
        h = empty((0, s * .17, 0), pel)
        tube([(0, 0, 0), (0, 0, -.32), (0, 0, -.64)], .115, M["pants"], h, [1.1, 1, .8])
        box((.07, .05, .60), (0, s * .15, -.32), M["jade"], h, .02)
        cyl(.10, .08, (0, s * .16, 0), M["jglow"], h, (math.pi / 2, 0, 0), .02)
        k = empty((0, 0, -.66), h)
        tube([(0, 0, 0), (0, 0, -.30), (0, 0, -.58)], .09, M["pants"], k, [1, .95, .65])
        box((.06, .045, .52), (0, s * .14, -.28), M["jade"], k, .02)
        cyl(.085, .08, (0, s * .15, 0), M["jglow"], k, (math.pi / 2, 0, 0), .02)
        ball(.10, (.07, 0, -.64), M["white"], k, (1.7, .85, .62))
        legs.append((h, k, s))
    glow(M["jglow"], 1.6)
    # joint-angle signal as a ribbon behind the walker: measured (lavender) then forecast (jade)
    past = tube([(0, 0, 0)] * 34, .028, M["pglow"])
    fut = tube([(0, 0, 0)] * 12, .034, M["jglow"])
    glow(M["pglow"], 1.4)
    now = ball(.075, (0, 0, 0), mat("now", "#F4F7FF", .3, emit=4))

    def pose(t):
        u = t * 3
        sig = lambda x: (x, 1.5, 1.75 + (kneef(u + (x - 1.45) / 1.35) - 22) * .017)
        bend(past, [sig(x) for x in np.linspace(-2.1, 1.45, 34)])
        bend(fut, [sig(x) for x in np.linspace(1.45, 2.35, 12)])
        now.location = sig(1.45)
        pel.location.z = 1.50 + .025 * math.cos(2 * tau * u)
        for h, k, s in legs:
            v = u + (.5 if s > 0 else 0)
            h.rotation_euler = (0, math.radians(-hipf(v)), 0)
            k.rotation_euler = (0, math.radians(kneef(v)), 0)
        for i, b in enumerate(belt):
            b.location.x = 1.6 - ((i / 12 + t * 2) % 1) * 3.2
    return pose


def car(m, parent):
    e = empty((0, 0, 0), parent)
    box((.50, 1.02, .20), (0, 0, .21), m, e, .09)
    box((.42, .56, .20), (0, .03, .38), M["dark"], e, .08)
    box((.36, .44, .03), (0, .03, .478), m, e, .012)
    for x in (-.235, .235):
        for y in (-.32, .32):
            cyl(.105, .07, (x, y, .11), M["dark"], e, (0, math.pi / 2, 0), .02)
        ball(.035, (x * .75, -.505, .23), M["win"], e, (1, .4, .7))
    return e


def parking():
    view((3.6, -8.2, 7.2), (0, .05, .1), 80)
    box((6.4, 4.1, .06), (0, 0, .0), mat("asph", "#29314A", .8), bevel=.03)
    rn = random.Random(12)
    slots = []
    paints = [M["white"], M["pale"], mat("c1", "#5B6BC0", .3), mat("c2", "#8F98B5", .3), mat("c3", "#3C4872", .3)]
    for row, y in enumerate((1.28, -1.28)):
        for i in range(8):
            x = -2.62 + i * .75
            full = rn.random() < .62
            if i < 7 or True:
                box((.03, 1.2, .012), (x - .375, y, .036), M["white"], bevel=0)
            if full:
                c = car(rn.choice(paints), None)
                c.location = (x, y, .03)
                c.rotation_euler = (0, 0, math.pi if row else 0)
            fr = empty((x, y, .06))
            m = M["pglow"] if full else M["jglow"]
            for a, b, sz in ((0, .55, (.66, .035, .035)), (0, -.55, (.66, .035, .035)), (.33, 0, (.035, 1.13, .035)), (-.33, 0, (.035, 1.13, .035))):
                box(sz, (a, b, 0), m, fr, .01)
            slots.append((fr, x, full))
        box((.03, 1.2, .012), (-2.62 + 8 * .75 - .375, y, .036), M["white"], bevel=0)
    for i in range(9):
        box((.36, .04, .012), (-2.8 + i * .7, 0, .036), M["pale"], bevel=0)
    glow(M["pglow"], 1.6)
    glow(M["jglow"], 2.4)
    beam = empty((0, 0, 0))
    curtain = bpy.data.materials.new("curtain")
    curtain.use_nodes = True
    nt = curtain.node_tree
    nt.nodes.clear()
    a_, b_, mx, o_ = (nt.nodes.new(n) for n in ("ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    b_.inputs[0].default_value = lin("#B3BDF4")
    b_.inputs[1].default_value = 1.5
    mx.inputs[0].default_value = .22
    nt.links.new(a_.outputs[0], mx.inputs[1])
    nt.links.new(b_.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o_.inputs[0])
    box((.02, 4.0, 1.0), (0, 0, .53), curtain, beam, 0)
    box((.05, 4.1, .04), (0, 0, 1.05), M["white"], beam, .01)
    mover = car(M["white"], None)
    mover.rotation_euler = (0, 0, math.pi / 2)

    def pose(t):
        bx = -3.5 + 7.0 * ease(t, .02, .48) if t < .5 else 9
        beam.location.x = bx
        for i, (f, x, full) in enumerate(slots):
            on = ease(t, .02, .48) * 7 - 3.5 > x if t < .5 else True
            k = float(on) * (1 - ease(t, .92, .99))
            f.location.z = .06 + (.05 * math.sin(tau * t * 2 + i) + .07) * (0 if full else 1) * k
            grow(f, k)
        mover.location = (-5.5 + 11 * ease(t, .5, .98), 0, .03)
    return pose


def ensemble():
    view((5.0, -8.6, 6.4), (.45, .1, .35), 72)
    cells = []
    rn = random.Random(3)
    for c in range(6):
        for r_ in range(4):
            e = empty((-2.75 + c * .60, -.95 + r_ * .64, .0))
            m = mat("cell", "#33406E", .45)
            box((.48, .52, .20), (0, 0, .13), m, e, .05)
            for lx, ny in ((-.14, 3), (0, 4), (.14, 2)):
                for j in range(ny):
                    ball(.030, (lx, (j - (ny - 1) / 2) * .11, .245), M["pale"], e)
            cells.append((e, m, c, r_))
    hub = (1.45, 0, .62)
    beads = []
    for r_ in range(4):
        y = -.95 + r_ * .64
        path = [(.55, y, .3), (.95, y, .45), (1.1, y * .3, .62), hub]
        tube(path, .022, M["pale"])
        beads.append((ball(.065, (0, 0, 0), M["jglow"]), path))
    core = ball(.24, hub, mat("core", JADE, .25, emit=1.2))
    bars = []
    vals = [.30, .42, .22, 1.45, .36, .28]
    for i, v in enumerate(vals):
        e = empty((2.15 + i * .0, -.95 + i * .37, .04))
        box((.26, .26, 1), (0, 0, .5), M["jglow"] if i == 3 else M["peri"], e, .03)
        bars.append((e, v, rn.random()))
    tube([hub, (1.8, 0, .62)], .022, M["pale"])
    glow(M["jglow"], 1.1)

    def pose(t):
        for e, m, c, r_ in cells:
            w_ = pulse((t - (c + r_) * .022) % 1, .02, .08, .12, .30)
            e.location.z = .16 * w_
            n = m.node_tree.nodes["Principled BSDF"]
            col = np.array(lin("#33406E")) * (1 - w_) + np.array(lin(JADE)) * w_
            n.inputs["Base Color"].default_value = n.inputs["Emission Color"].default_value = col.tolist()
            glow(m, .9 * w_)
        k = ease(t, .30, .48)
        for b, p in beads:
            b.location = np.sum([np.array(q) * w for q, w in zip(p, ((1 - k) ** 3, 3 * k * (1 - k) ** 2, 3 * k * k * (1 - k), k ** 3))], 0).tolist()
            grow(b, pulse(t, .27, .31, .46, .49))
        core.scale = (1 + .28 * pulse(t, .46, .50, .50, .60),) * 3
        s = pulse(t, .48, .62, .93, 1)
        for i, (e, v, ph) in enumerate(bars):
            idle = .30 + .12 * math.sin(tau * (t * 2 + ph))
            e.scale = (1, 1, idle * (1 - s) + v * s)
    return pose


def space():
    view((0, -10.5, 1.6), (.0, 0, 1.0), 80)
    noise = mat("sun", "#F2D08A", .8, emit=1)
    nt = noise.node_tree
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.noise_dimensions = "4D"
    n.inputs["Scale"].default_value = 3.2
    n.inputs["Detail"].default_value = 8
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .36, .66
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = lin("#7A4A12"), lin("#FFDC96")
    crd = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(crd.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], ramp.inputs[0])
    b = nt.nodes["Principled BSDF"]
    nt.links.new(ramp.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .62
    sun = ball(1.35, (-2.75, .4, 1.0), noise)
    flare = mat("flare", "#FFE3A3", .5, emit=5)
    loops = [tube([(0, 0, 0)] * 5, .03, flare) for _ in range(3)]
    ew = mat("ocean", "#3D55C4", .25)
    earth = empty((2.35, 0, 1.0))
    earth.rotation_euler = (.0, .4, 0)
    spin = empty((0, 0, 0), earth)
    ball(.52, (0, 0, 0), ew, spin)
    rn = np.random.default_rng(8)
    seeds = [(rn.normal(size=3), rn.uniform(.14, .26)) for _ in range(9)]
    seeds = [(v / np.linalg.norm(v), r_) for v, r_ in seeds]

    def land(p):
        d = np.linalg.norm(p, axis=-1)
        u = p / np.maximum(d, 1e-6)[..., None]
        k = np.full(d.shape, 9.)
        for v, r_ in seeds:
            k = su(k, np.linalg.norm(u - v, axis=-1) - 2.0 * r_ - .05 * np.sin(u[..., 0] * 17 + u[..., 2] * 13), .08)
        return np.maximum(np.maximum(d - .545, .48 - d), k * .5)
    mesh(land, (-.6,) * 3, (.6,) * 3, .02, M["jade"], spin)
    shield = []
    for i, r_ in enumerate((.80, 1.02, 1.26)):
        for a in (-50, 0, 50):
            pts = [(-r_ * math.cos(v) * (1.0 if math.cos(v) > 0 else 1.7), 0, r_ * math.sin(v)) for v in np.linspace(-2.1, 2.1, 15)]
            e = empty((0, 0, 0), None)
            e.location = (2.35, 0, 1.0)
            e.rotation_euler = (math.radians(a), 0, 0)
            shield.append((tube(pts, .012, M["pglow"], e), i))
    glow(M["pglow"], 2.2)
    wind = [(ball(rn.uniform(.018, .04), (0, 0, 0), flare), rn.random(), rn.normal(0, .5), rn.normal(0, .42)) for _ in range(75)]
    star = mat("star", "#E9ECF2", 1, emit=3)
    for _ in range(70):
        ball(rn.uniform(.008, .02), (rn.uniform(-6, 6), rn.uniform(4, 7), rn.uniform(.2, 5)), star)

    def pose(t):
        n.inputs["W"].default_value = 0
        sun.rotation_euler = (0, 0, tau * t)
        for i, l in enumerate(loops):
            a = (-.25, .35, .85)[i]
            k = .35 + .65 * (.5 + .5 * math.sin(tau * (t + i / 3)))
            c, u = np.array([-2.75, .0, 1.0]), lambda x, r_: np.array([math.cos(x), -.25, math.sin(x)]) * r_
            bend(l, [tuple(c + u(a - .16, 1.28)), tuple(c + u(a - .22, 1.4 + .5 * k)), tuple(c + u(a, 1.45 + .75 * k)), tuple(c + u(a + .22, 1.4 + .5 * k)), tuple(c + u(a + .16, 1.28))])
        spin.rotation_euler = (0, 0, tau * t)
        for o, p, dy, dz in wind:
            u = (p + t * 2) % 1
            x = -1.5 + u * 3.6
            near = ease(u, .55, 1)
            o.location = (x + near * .5, dy * (1 + near * 1.2), 1.0 + dz * (1 + near * 1.9))
            grow(o, min(1, u * 8) * (1 - ease(u, .85, 1)))
        for l, i in shield:
            l.scale.x = 1 - .07 * (1 + math.sin(tau * (t * 2 - i * .15)))
    return pose


def hobby():
    view((0, -10, 3.6), (0, 0, .98), 80)
    # the engine's real method weights, as a skyline behind the pair
    wts = [.06, .07, .10, .12, .25, .10, .10, .08, .06, .06]
    bars = []
    for i, v in enumerate(wts):
        e = empty((-2.7 + i * .6, 1.5, 0))
        box((.40, .40, 1), (0, 0, .5), M["jglow"] if v == .25 else M["slab"] if i % 2 else M["peri"], e, .04)
        bars.append((e, v * 6.2))
    glow(M["jglow"], .8)

    def person(shirt, hair_m, long):
        e = empty()
        cyl(.62, .10, (0, 0, .05), M["dark"], e, bevel=.03)
        ball(.42, (0, 0, .48), shirt, e, (1, .72, 1.05))
        h = empty((0, 0, 1.18), e)
        ball(.36, (0, 0, 0), M["skin"], h)
        ball(.385, (0, .05, .09), hair_m, h, (1, 1, .92))
        if long:
            ball(.33, (0, .14, -.20), hair_m, h, (1.18, .8, 1.25))
        for s in (-1, 1):
            ball(.042, (s * .12, -.335, -.02), M["dark"], h, (1, .6, 1.3))
            ball(.05, (s * .21, -.29, -.11), mat("blush", "#D98D80", .6), h, (1, .3, .6))
        tube([(-.07, -.345, -.12), (0, -.36, -.155), (.07, -.345, -.12)], .014, M["dark"], h)
        return e, h
    a, ah = person(M["jade"], mat("h1", "#1E1614", .6), False)
    b, bh = person(M["peri"], mat("h2", "#4A2F24", .6), True)

    def heart(p):
        x, z, y = p[..., 0] / .30, (p[..., 2]) / .30, p[..., 1] / .30
        return ((x * x + 2.0 * y * y + z * z - 1) ** 3 - x * x * z ** 3 - .1 * y * y * z ** 3) * .1
    ht = mesh(heart, (-.45, -.32, -.42), (.45, .32, .45), .013, mat("heart", "#E58FA0", .25, emit=.5))
    sparks = [(ball(.035, (0, 0, 0), M["win"]), i * tau / 10) for i in range(10)]

    def pose(t):
        k = pulse(t, .06, .34, .88, .99)
        x = 1.75 - .92 * k
        hop = abs(math.sin(tau * t * 4)) * .10 * pulse(t, .36, .42, .84, .90)
        a.location, b.location = (-x, 0, hop), (x, 0, abs(math.sin(tau * t * 4 + .6)) * hop)
        ah.rotation_euler = (0, .10 * k, .62 * k)
        bh.rotation_euler = (0, -.10 * k, -.62 * k)
        s = pulse(t, .34, .42, .86, .92)
        ht.location = (0, -.15, 1.72 + .06 * math.sin(tau * t * 2))
        ht.rotation_euler = (0, 0, .5 * math.sin(tau * t * 2))
        grow(ht, s * (1.15 + .12 * abs(math.sin(tau * t * 4))))
        for o, an_ in sparks:
            q = ease(t, .37, .56)
            o.location = (math.cos(an_) * 1.0 * q, -.15, 1.72 + math.sin(an_) * .75 * q)
            grow(o, math.sin(math.pi * q) if 0 < q < 1 else 0)
        for i, (e, v) in enumerate(bars):
            e.scale = (1, 1, .12 + (v - .12) * pulse(t, .10 + i * .025, .26 + i * .025, .88, .98))
    return pose


INFO = {
    "rag": ("Local RAG Application", "Chat with your own PDF and DOCX files", "Cites its sources. No cloud API."),
    "gait": ("Lokomat Gait Analysis", "Predicts joint angles 50 ms ahead", "0.336° mean error, explained with SHAP"),
    "parking": ("Parking Occupancy Detection", "Classical computer vision, no deep learning", "0.90 balanced accuracy on 85K spaces"),
    "ensemble": ("Tabular MLP Ensemble", "24 PyTorch networks, custom Muon optimizer", "0.8539 macro-F1 on Kaggle"),
    "space": ("Space Weather Command Center", "LSTM sunspot forecasts, local LLM risk alerts", "Built at the TUA Astro Hackathon"),
    "hobby": ("HobbyMatch", "Matches people by what they love", "10 ML methods, one match score"),
}

if __name__ == "__main__":
    M["skin"] = mat("skin", "#DDA98B", .5, sss=.15)
    M["pants"] = mat("pants", "#4A5578", .8)
    p = {"rag": rag, "gait": gait, "parking": parking, "ensemble": ensemble, "space": space, "hobby": hobby}[NAME]()
    fr = range(NC) if sys.argv[2] == "all" else [int(f) for f in sys.argv[2].split(",")]
    run(lambda f: p(f / NC), OUTDIR, fr)
