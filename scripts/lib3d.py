"""Shared Blender (bpy + Cycles) toolkit. Scene scripts take: OUT_DIR [frame,frame,...|all] [samples] [scale]"""
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from PIL import Image, ImageDraw, ImageFont
from skimage.measure import marching_cubes

from head import cap, ell, face, skull, ss, su  # noqa: F401 (re-exported)

OUTDIR = Path(sys.argv[1])
OUTDIR.mkdir(parents=True, exist_ok=True)
N = 96
FRAMES = [int(f) for f in sys.argv[2].split(",")] if len(sys.argv) > 2 and sys.argv[2] != "all" else range(N)
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 48
SCALE = int(sys.argv[4]) if len(sys.argv) > 4 else 100
random.seed(5)
np.random.seed(5)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def lin(h, a=1):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c] + [a]


JADE, PERI = "#62D2B0", "#7F8FE6"


def mat(name, color, rough=.6, metal=0, emit=0, sheen=0, sss=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (.02, .008, .004)
    b.inputs["Emission Color"].default_value = lin(color)
    b.inputs["Emission Strength"].default_value = emit
    return m


def glow(m, v):
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v


M = dict(
    wall=mat("wall", "#2A3148", .9), floor=mat("floor", "#30364C", .55), desk=mat("desk", "#C9C3B8", .45),
    dark=mat("dark", "#161A26", .4), metal=mat("metal", "#8E97AD", .3, .8), white=mat("white", "#E6E9F0", .4),
    skin=mat("skin", "#C98F6E", .5, sss=.25), hair=mat("hair", "#2A1C16", .6, sheen=.15), hoodie=mat("hoodie", "#39457F", .85, sheen=.4),
    pants=mat("pants", "#1E2333", .85), shoe=mat("shoe", "#E6E9F0", .5), eye=mat("eye", "#F4F4F2", .15), iris=mat("iris", "#24150D", .1),
    lip=mat("lip", "#A8634F", .5), jade=mat("jade", JADE, .5), peri=mat("peri", PERI, .5), jglow=mat("jglow", JADE, .5, emit=5),
    pglow=mat("pglow", PERI, .5, emit=4), leaf=mat("leaf", "#3F8F76", .6), cat=mat("cat", "#A5A9BC", .9, sheen=.6), rug=mat("rug", "#4A5486", .95, sheen=.5),
    win=mat("win", "#F0E3C0", .5, emit=2.2), bld=mat("bld", "#1A2040", .9), sky=mat("sky", "#2C3872", 1, emit=.55), moon=mat("moon", "#F6F1E2", 1, emit=4),
)


def link(o, m=None, parent=None):
    sc.collection.objects.link(o)
    if m:
        o.data.materials.append(m)
    if parent:
        o.parent = parent
    return o


def empty(loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new("e", None)
    o.location = loc
    return link(o, None, parent)


def box(size, loc, m, parent=None, bevel=.012, rot=(0, 0, 0)):
    x, y, z = (s / 2 for s in size)
    me = bpy.data.meshes.new("b")
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = link(bpy.data.objects.new("b", me), m, parent)
    o.location, o.rotation_euler = loc, rot
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = min(bevel, min(size) * .45), 4
        for p in me.polygons:
            p.use_smooth = True
        o.modifiers.new("w", "WEIGHTED_NORMAL")
    return o


def ball(r, loc, m, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=r, location=loc)
    o = bpy.context.object
    o.scale = scale
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    o.parent = parent
    return o


def cyl(r, h, loc, m, parent=None, rot=(0, 0, 0), bevel=.006):
    bpy.ops.mesh.primitive_cylinder_add(vertices=56, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    o.data.materials.append(m)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = bevel, 3
    bpy.ops.object.shade_auto_smooth(angle=.6) if hasattr(bpy.ops.object, "shade_auto_smooth") else bpy.ops.object.shade_smooth()
    o.parent = parent
    return o


def tube(pts, r, m, parent=None, radii=None):
    c = bpy.data.curves.new("t", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r, 8, True
    s = c.splines.new("NURBS")
    s.points.add(len(pts) - 1)
    s.use_endpoint_u, s.order_u, s.resolution_u = True, min(4, len(pts)), 16
    o = link(bpy.data.objects.new("t", c), m, parent)
    bend(o, pts)
    for i, k in enumerate(radii or []):
        s.points[i].radius = k
    return o


def bend(o, pts):
    for p, q in zip(o.data.splines[0].points, pts):
        p.co = (*q, 1)


# ---------- signed distance sculpting ----------
def mesh(f, lo, hi, step, m, parent=None):
    ax = [np.arange(l, h + step, step) for l, h in zip(lo, hi)]
    p = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    v, t, _, _ = marching_cubes(f(p), 0, spacing=(step,) * 3)
    me = bpy.data.meshes.new("s")
    me.from_pydata((v + np.array(lo)).tolist(), [], t[:, ::-1].tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = link(bpy.data.objects.new("s", me), m, parent)
    s = o.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = .5, 3
    return o


# ---------- light and camera ----------
def area(loc, target, size, power, color):
    l = bpy.data.lights.new("a", "AREA")
    l.size, l.energy, l.color = size, power, lin(color)[:3]
    o = link(bpy.data.objects.new("a", l))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


r = sc.render
r.engine = "CYCLES"
pref = bpy.context.preferences.addons["cycles"].preferences
pref.compute_device_type = "OPTIX"
pref.get_devices()
for d in pref.devices:
    d.use = d.type == "OPTIX"
sc.cycles.device, sc.cycles.samples = "GPU", SAMPLES
sc.cycles.use_denoising, sc.cycles.denoiser = True, "OPTIX"
sc.cycles.max_bounces = 5
r.use_persistent_data = True
r.resolution_percentage = SCALE
r.image_settings.file_format = "PNG"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = .35


def ease(t, a, b):
    t = min(1, max(0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mix(a, b, k):
    return [tuple(p + (q - p) * k for p, q in zip(u, v)) for u, v in zip(a, b)]


def world(color, strength):
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = lin(color)
    w.node_tree.nodes["Background"].inputs[1].default_value = strength


def camera(lens, w, h):
    cam = bpy.data.cameras.new("c")
    cam.lens = lens
    o = link(bpy.data.objects.new("c", cam))
    sc.camera = o
    r.resolution_x, r.resolution_y = w, h
    return o


def aim(o, loc, target):
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def run(pose, out=None, frames=None):
    out = out or OUTDIR
    for f in frames or FRAMES:
        pose(f)
        r.filepath = str(out / f"{f:03}.png")
        bpy.ops.render.render(write_still=True)
        print("frame", f, flush=True)
