"""3D workspace: Bani codes at night, then turns around to wave."""
from lib3d import *
from person import build_head

M["tee"] = mat("tee", "#1B1D25", .9, sheen=.5)
M["skin"] = mat("skin", "#D79F88", .5, sss=.2)
M["pants"] = mat("pants", "#4A5578", .9, sheen=.3)
M["chair"] = mat("chair", "#8C95BE", .6)
H = .168  # head scale
root = empty((.0, -.12, 0))            # chair + engineer swivel around this
body = empty((0, 0, 0), root)
head = empty((0, -.03, 1.352), body)
rig = empty((0, 0, 0), head)
rig.scale = (H,) * 3
build_head(rig)
# headphones
tube([(-.93, .10, .05), (-1.04, .10, .85), (-.50, .10, 1.50), (.50, .10, 1.50), (1.04, .10, .85), (.93, .10, .05)], .055, M["white"], rig)
for s in (-1, 1):
    cyl(.27, .20, (s * .92, .10, -.10), M["white"], rig, (0, math.pi / 2, 0), .06)
    cyl(.16, .03, (s * 1.03, .10, -.10), M["jglow"], rig, (0, math.pi / 2, 0), .01)


def hoodie(p):
    d = su(ell(p, (0, .02, .74), (.205, .155, .26)), ell(p, (0, .01, .98), (.225, .15, .20)), .08)
    d = su(d, cap(p, (-.17, .01, 1.09), (.17, .01, 1.09), .082), .06)
    for s in (-1, 1):
        d = su(d, cap(p, (s * .19, .01, 1.075), (s * .305, -.025, .945), .090, .086), .04)
    ring = np.sqrt((np.hypot(p[..., 0] / 1.15, (p[..., 1] - .01)) - .098) ** 2 + ((p[..., 2] - 1.140 - .30 * (p[..., 1] - .02))) ** 2) - .016
    d = su(d, ring, .035)
    fold = .004 * np.sin(p[..., 2] * 70 + 12 * p[..., 0]) * np.clip((.85 - p[..., 2]) * 4, 0, 1)
    return d + fold


mesh(hoodie, (-.42, -.24, .42), (.42, .28, 1.30), .008, M["tee"], body)


def hand(p):
    d = ell(p, (0, -.055, 0), (.042, .055, .022))
    for i, x in enumerate((-.031, -.0105, .0105, .031)):
        d = su(d, cap(p, (x, -.09, 0), (x * 1.25, -.150 + abs(i - 1.4) * .008, -.012 * 1), .0125, .0105), .010)
    return su(d, cap(p, (-.030, -.03, 0), (-.070, -.085, -.006), .0145, .012), .014)


arms, hands = {}, {}
for s in (-1, 1):
    arms[s] = tube([(s * .19, .01, 1.09), (s * .29, .0, 1.0), (s * .33, -.08, .80), (s * .22, -.28, .80), (s * .15, -.38, .80)], .054, M["skin"], body, [.7, .82, .96, .84, .62])
    hands[s] = mesh(hand, (-.1, -.19, -.05), (.1, .03, .05), .004, M["skin"], body)
    hands[s].scale = (-s, 1, 1)
    tube([(s * .10, .02, .56), (s * .13, -.2, .57), (s * .14, -.43, .60), (s * .14, -.46, .45), (s * .14, -.40, .12)], .083, M["pants"], body, [1.2, 1.1, 1, .85, .7])
    ball(.075, (s * .14, -.46, .055), M["shoe"], body, (.75, 1.55, .72))

# chair
box((.52, .50, .09), (0, .02, .47), M["chair"], root, .04)
box((.48, .08, .62), (0, .27, .86), M["chair"], root, .04, (-.12, 0, 0))
box((.30, .085, .10), (0, .262, .98), M["jade"], root, .03, (-.12, 0, 0))
cyl(.03, .34, (0, .02, .27), M["metal"], root)
for i in range(5):
    a = i * math.tau / 5
    tube([(0, .02, .10), (.28 * math.cos(a), .02 + .28 * math.sin(a), .07)], .02, M["metal"], root)
    ball(.035, (.28 * math.cos(a), .02 + .28 * math.sin(a), .035), M["dark"], root)

# ---------- room ----------
box((16, 12, .1), (0, -3, -.05), M["floor"], bevel=0)
box((16, .1, 7), (0, 1.35, 3), M["wall"], bevel=0)
cyl(1.35, .025, (.15, -.35, .0125), M["rug"])
WX, WZ, WW, WH = -2.2, 1.62, 2.1, 1.45
box((WW, .02, WH), (WX, 1.295, WZ), M["sky"], bevel=0)
ball(.13, (WX + .62, 1.27, WZ + .42), M["moon"], scale=(1, .1, 1))
x = WX - WW / 2 + .05
while x < WX + WW / 2 - .15:
    w, h = random.uniform(.16, .28), random.uniform(.35, .95)
    w = min(w, WX + WW / 2 - .02 - x)
    box((w, .012, h), (x + w / 2, 1.28, WZ - WH / 2 + h / 2), M["bld"], bevel=0)
    for a in np.arange(x + .035, x + w - .02, .05):
        for b in np.arange(WZ - WH / 2 + .06, WZ - WH / 2 + h - .04, .075):
            if random.random() < .38:
                box((.018, .004, .03), (a, 1.272, b), M["win"], bevel=0)
    x += w + .015
for dx in (-WW / 2, 0, WW / 2):
    box((.05, .07, WH + .05), (WX + dx, 1.27, WZ), M["white"])
for dz in (-WH / 2, WH / 2):
    box((WW + .1, .09, .05), (WX, 1.26, WZ + dz), M["white"])

# desk
box((2.75, .74, .05), (.05, .82, .735), M["desk"], bevel=.018)
box((2.70, .015, .012), (.05, .455, .705), M["jglow"], bevel=0)
for sx in (-1.22, 1.32):
    box((.05, .60, .71), (sx, .82, .355), M["white"])
box((.50, .16, .018), (0, .50, .772), M["white"], bevel=.008)
for r in range(4):
    for c in range(13):
        box((.029, .026, .012), (-.216 + c * .036, .447 + r * .034, .786), M["jade"] if (r, c) in ((3, 0), (0, 12)) else M["dark"], bevel=.004)
ball(.036, (.36, .50, .772), M["white"], scale=(.8, 1.25, .55))


def screen(w, h, loc, rz, px):
    e = empty(loc)
    e.rotation_euler = (0, 0, rz)
    box((w + .03, .03, h + .03), (0, .018, 0), M["dark"], e, .012)
    me = bpy.data.meshes.new("scr")
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    m = bpy.data.materials.new("scr")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tex, em, out = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    im = bpy.data.images.new("scr", *px)
    tex.image = im
    em.inputs["Strength"].default_value = 1.7
    nt.links.new(tex.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    link(bpy.data.objects.new("scr", me), m, e)
    box((.05, .03, .22), (0, .05, -h / 2 - .06), M["metal"], e)
    box((.24, .16, .014), (0, .04, .767 - loc[2]), M["metal"], e)
    return tex


S1 = screen(.80, .46, (0, .93, 1.14), 0, (800, 460))
S2 = screen(.62, .40, (-.76, .80, 1.10), .42, (620, 400))
S3 = screen(.62, .40, (.76, .80, 1.10), -.42, (620, 400))
FONT = lambda s: ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", s)
F20, F17 = FONT(23), FONT(20)


def put(tex, pil):
    # always a fresh datablock, never freed: persistent render data caches pixels by address
    img = tex.image = bpy.data.images.new("scr", *pil.size)
    a = np.asarray(pil.convert("RGBA"), np.float32)[::-1] / 255
    img.pixels.foreach_set(a.ravel())
    img.update()


CODE = ["class Transformer(nn.Module):", "  def forward(self, x):", "    q, k, v = self.qkv(x)", "    a = q @ k.mT * self.scale", "    a = a.softmax(-1)", "    return self.out(a @ v)", "",
        "for x, y in loader:", "  loss = criterion(model(x), y)", "  loss.backward()", "  optimizer.step()"]


def screens(t):
    im = Image.new("RGB", (800, 460), "#0A0E1A")
    d = ImageDraw.Draw(im)
    left = int(min(1, t * 1.25) * sum(map(len, CODE)))
    y = 22
    for i, l in enumerate(CODE):
        s = l[:left]
        left -= len(l)
        d.text((26, y), f"{i + 1:2}", font=F20, fill="#465077")
        x = 72
        for tok in s.replace("(", " \0(").split(" "):
            tok = tok.replace("\0", "")
            c = "#8FA0FF" if tok in ("class", "def", "return", "for", "in") else "#62D2B0" if tok[:1].isupper() or tok.endswith(("forward", "step", "backward")) else "#DDE3F5"
            if tok.startswith("("):
                x -= 13 * 1
            d.text((x, y), tok, font=F20, fill=c)
            x += 12.65 * (len(tok) + 1)
        if 0 <= left + len(l) <= len(l) and int(t * 16) % 2 == 0:
            d.rectangle((x - 8, y, x + 2, y + 24), fill="#62D2B0")
        y += 38
    put(S1, im)
    im = Image.new("RGB", (620, 400), "#0A0E1A")
    d = ImageDraw.Draw(im)
    for g in range(5):
        d.line((50, 60 + g * 70, 590, 60 + g * 70), fill="#1C2440", width=2)
    k = int(12 + min(1, t * 1.2) * 88)
    for amp, fl, c, sd in ((250, 335, "#62D2B0", 1), (220, 300, "#8FA0FF", 2)):
        rn = np.random.RandomState(sd).normal(0, 7, 101)
        d.line([(55 + i * 5.3, fl - amp * math.exp(-i / 22) + rn[i] * math.exp(-i / 70)) for i in range(k)], fill=c, width=6, joint="curve")
    d.text((440, 20), "train", font=F17, fill="#62D2B0")
    d.text((520, 20), "val", font=F17, fill="#8FA0FF")
    d.text((50, 20), "loss", font=F17, fill="#AAB3D0")
    put(S3, im)
    im = Image.new("RGB", (620, 400), "#0A0E1A")
    d = ImageDraw.Draw(im)
    rn = np.random.RandomState(3)
    base = rn.rand(8, 12)
    ph = rn.rand(8, 12) * 6.28
    for r in range(8):
        for c in range(12):
            v = .5 + .5 * math.sin(math.tau * t * 2 + ph[r, c])
            v = (base[r, c] * .5 + v * .5) * (1.0 if abs(r * 1.5 - c) < 3 else .45)
            a, b = np.array([28, 36, 72]), np.array([98, 210, 176])
            d.rounded_rectangle((36 + c * 46, 26 + r * 44, 76 + c * 46, 64 + r * 44), 7, fill=tuple(int(q) for q in a + (b - a) * v))
    put(S2, im)


# hologram: brain-shaped neural net above a projector
holo = empty((1.27, .92, 1.36))
cyl(.11, .035, (1.27, .92, .778), M["dark"])
cyl(.075, .012, (1.27, .92, .798), M["jglow"])
pts = []
while len(pts) < 95:
    p = np.random.normal(size=3)
    p = p / np.linalg.norm(p) * random.uniform(.72, 1)
    if p[2] < -.55 or abs(p[0]) < .10:
        continue
    pts.append(p * np.array([.20, .26, .19]))
pts = np.array(pts)
HG = [mat(f"h{i}", JADE if i % 2 else "#A9B5FF", .4, emit=3) for i in range(8)]
for i, p in enumerate(pts):
    ball(random.choice([.008, .011, .014]), tuple(p), HG[i % 8], holo)
edge = mat("edge", PERI, .5, emit=1.1)
for i, p in enumerate(pts):
    for j in np.argsort(np.linalg.norm(pts - p, axis=1))[1:4]:
        if j > i:
            tube([tuple(p), tuple(pts[j])], .0016, edge, holo).data.bevel_resolution = 1

# GPU tower on the floor, right
tw = empty((1.86, .78, 0))
box((.36, .62, .80), (0, 0, .42), M["dark"], tw, .025)
fans = []
for z in (.62, .24):
    bpy.ops.mesh.primitive_torus_add(major_radius=.135, minor_radius=.011, location=(0, -.315, z), rotation=(math.pi / 2, 0, 0), major_segments=64)
    t = bpy.context.object
    t.data.materials.append(M["jglow"])
    t.parent = tw
    f = empty((0, -.318, z), tw)
    for i in range(7):
        a = i * math.tau / 7
        box((.105, .004, .045), (.068 * math.cos(a), 0, .068 * math.sin(a)), M["peri"], f, .002, (.5, -a, 0))
    ball(.028, (0, -.004, 0), M["white"], f, (1, .4, 1))
    fans.append(f)

# shelf
box((1.35, .24, .04), (1.62, 1.18, 1.80), M["desk"])
bx = 1.03
for i in range(9):
    w, h = random.uniform(.035, .06), random.uniform(.2, .31)
    box((w, .17, h), (bx + w / 2, 1.18, 1.82 + h / 2), random.choice([M["peri"], M["jade"], M["white"], M["hoodie"], M["dark"]]), bevel=.005)
    bx += w + .004
cyl(.075, .13, (1.86, 1.18, 1.885), M["white"])
for i in range(11):
    a, l = i * 2.4, random.uniform(.14, .26)
    tube([(1.86, 1.18, 1.94), (1.86 + math.cos(a) * l * .4, 1.16 + math.sin(a) * l * .25, 1.94 + l), (1.86 + math.cos(a) * l * .95, 1.14 + math.sin(a) * l * .45, 1.90 + l * .8)], .017, M["leaf"], None, [.5, 1.3, .1])
box((.24, .03, .24), (2.14, 1.2, 1.95), M["peri"], bevel=.01)

# mug, robot, plant
cyl(.042, .095, (-.40, .56, .808), M["jade"])
bpy.ops.mesh.primitive_torus_add(major_radius=.028, minor_radius=.007, location=(-.445, .56, .81), rotation=(math.pi / 2, 0, 0))
bpy.context.object.data.materials.append(M["jade"])
rb = empty((-1.12, .62, .76))
box((.15, .12, .13), (0, 0, .085), M["white"], rb, .035)
box((.07, .01, .04), (0, -.06, .09), M["jglow"], rb, .008)
rh = empty((0, 0, .165), rb)
box((.21, .16, .145), (0, 0, .08), M["white"], rh, .05)
box((.165, .02, .095), (0, -.074, .08), M["dark"], rh, .03)
reyes = [ball(.018, (s * .036, -.086, .083), M["jglow"], rh, (1, .4, 1.25)) for s in (-1, 1)]
cyl(.005, .06, (0, 0, .18), M["metal"], rh)
ball(.017, (0, 0, .215), M["pglow"], rh)

# cat asleep on the rug
ct = empty((.98, .60, .76))
ct.rotation_euler = (0, 0, .5)
ct.scale = (.72,) * 3


def cat(p):
    d = ell(p, (0, 0, .10), (.21, .15, .115))
    d = su(d, ell(p, (-.17, -.10, .085), (.085, .078, .072)), .04)
    for s in (-1, 1):
        d = su(d, cap(p, (-.19 + s * .038, -.095 + s * .02, .135), (-.20 + s * .052, -.095 + s * .026, .182), .021, .005), .012)
    a = np.array([(.18, .06, .04), (.17, -.10, .035), (.02, -.19, .035), (-.12, -.19, .032)])
    for q, r in zip(a, a[1:]):
        d = su(d, cap(p, q, r, .026), .02)
    return d


kitty = mesh(cat, (-.32, -.26, -.02), (.26, .2, .24), .007, M["cat"], ct)



# ---------- light and camera ----------
area((3.2, -2.6, 3.6), (0, 0, .9), 2.2, 190, "#FFF1DC")
area((-3.6, -1.6, 2.8), (0, .2, 1), 2.4, 120, "#8FA0FF")
area((0, .1, 3.4), (0, .7, .7), 1.4, 45, "#DDE6FF")
area((1.27, .75, 1.38), (.3, -.1, 1.1), .3, 4, JADE)
world("#1A2140", .55)
co = camera(54, 1200, 580)
cam = co.data


def pose(f):
    t = f / N
    tau = math.tau
    turn = ease(t, .50, .60) * (1 - ease(t, .88, .98))       # 0 = typing, 1 = facing the viewer
    look = ease(t, .47, .57) * (1 - ease(t, .86, .95))
    root.rotation_euler = (0, 0, math.pi - turn * 2.12)
    body.location = (0, 0, .004 * math.sin(tau * t * 3))
    head.rotation_euler = (.07 * (1 - look) - .03 * look + .03 * math.sin(tau * t * 6) * (1 - look), .06 * look * math.sin(tau * t * 2), -look * .42)
    for s in (-1, 1):
        k = math.sin(tau * t * 16 + s) * .010 * (1 - turn)
        typ = [(s * .19, .01, 1.09), (s * .29, .0, 1.0), (s * .33, -.12, .84), (s * .21, -.40, .84), (s * .13, -.50, .825 + k)]
        rest = [(s * .19, .01, 1.09), (s * .29, .0, 1.0), (s * .33, -.02, .78), (s * .24, -.22, .70), (s * .15, -.32, .69)]
        rot, rrot = Euler((.1 + k * 6, 0, -s * .12)), Euler((.05, 0, -s * .4))
        if s == -1:
            wv = math.sin(tau * t * 9) * turn
            rest = [(s * .19, .01, 1.09), (s * .30, -.02, .99), (s * .38, -.12, .86), (s * .42, -.22, 1.06), (s * .42 + wv * .045, -.24, 1.27)]
            rrot = Euler((-math.pi / 2, wv * .35, 0))
        pts = mix(typ, rest, turn)
        bend(arms[s], pts)
        hands[s].location = pts[-1]
        hands[s].rotation_mode = "QUATERNION"
        hands[s].rotation_quaternion = rot.to_quaternion().slerp(rrot.to_quaternion(), turn)
    holo.rotation_euler = (.12, 0, tau * t)
    holo.location.z = 1.36 + .015 * math.sin(tau * t)
    for i, m in enumerate(HG):
        glow(m, 1.2 + 7 * max(0, math.sin(tau * (t * 3 - i / 8))) ** 3)
    for f2 in fans:
        f2.rotation_euler = (0, tau * t * 8 + .0, 0)
    rh.rotation_euler = (.0, .10 * math.sin(tau * t * 2), .45 * look + .25 * math.sin(tau * t))
    bl = .1 if (f % 48) in (20, 21) else 1
    for e in reyes:
        e.scale.z = 1.25 * bl
    kitty.scale = (1, 1, 1 + .035 * math.sin(tau * t * 2))
    a = -.0 + .035 * math.sin(tau * t)
    base = Vector((3.05, -4.75, 2.45))
    co.location = Matrix.Rotation(a, 3, "Z") @ base
    co.rotation_euler = (Vector((.16, .3, 1.0)) - co.location).to_track_quat("-Z", "Y").to_euler()
    screens(t)
    if "close" in sys.argv:
        h = head.matrix_world.translation if bpy.context.view_layer.update() is None else 0
        cam.lens = 120
        co.location = h + Vector((1.1, -2.6, .25))
        co.rotation_euler = (h - co.location).to_track_quat("-Z", "Y").to_euler()


run(pose)
