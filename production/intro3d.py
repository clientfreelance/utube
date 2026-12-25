"""3D channel intro with an original family cast (Blender as a Python module: pip install bpy).

Usage: python intro3d.py --out DIR [--still FRAME] [--samples N]
"""
import argparse, math, random
from pathlib import Path
import bpy
from mathutils import Vector

FPS, FRAMES = 24, 192
MATS = {}


def mat(rgb, rough=.55, glow=0.0):
    key = (rgb, rough, glow)
    if key not in MATS:
        m = bpy.data.materials.new("m"); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        lin = [(c / 255) ** 2.2 for c in rgb] + [1]
        b.inputs["Base Color"].default_value = lin
        b.inputs["Roughness"].default_value = rough
        if glow:
            b.inputs["Emission Color"].default_value = lin
            b.inputs["Emission Strength"].default_value = glow
        MATS[key] = m
    return MATS[key]


def finish(o, rgb, parent, loc, scale, rot, **kw):
    o.data.materials.append(mat(rgb, **kw))
    o.parent, o.location, o.scale, o.rotation_euler = parent, loc, scale, rot
    return o


MESH = {}


def shared(kind):
    if kind not in MESH:
        if kind == "ball":
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16)
            bpy.ops.object.shade_smooth()
        elif kind == "cyl":
            bpy.ops.mesh.primitive_cylinder_add(vertices=32)
        elif kind == "cone":
            bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=1, radius2=.55)
        elif kind == "roof":
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1, radius2=0)
        else:
            bpy.ops.mesh.primitive_cube_add()
        o = bpy.context.object
        MESH[kind] = o.data
        bpy.data.objects.remove(o)
    return MESH[kind]


def obj(kind, rgb, loc=(0, 0, 0), scale=(1, 1, 1), parent=None, rot=(0, 0, 0), bevel=0, **kw):
    o = bpy.data.objects.new(kind, shared(kind).copy())
    bpy.context.collection.objects.link(o)
    o.data.materials.clear()
    if bevel:
        mod = o.modifiers.new("b", "BEVEL"); mod.width, mod.segments = bevel, 4
    return finish(o, rgb, parent, loc, scale, rot, **kw)


def empty(loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new("e", None)
    bpy.context.collection.objects.link(o)
    o.parent, o.location = parent, loc
    return o


def curve(points, radius, rgb, parent=None):
    c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "3D"; c.bevel_depth = radius; c.use_fill_caps = True
    s = c.splines.new("BEZIER"); s.bezier_points.add(len(points) - 1)
    for p, co in zip(s.bezier_points, points):
        p.co = co; p.handle_left_type = p.handle_right_type = "AUTO"
    o = bpy.data.objects.new("c", c)
    bpy.context.collection.objects.link(o)
    c.materials.append(mat(rgb)); o.parent = parent
    return o


SKIN = (232, 176, 132)


def person(name, height, shirt, legs, hair, style, dress=False, glasses=False, moustache=False):
    """Toy-like person standing on z=0, facing the camera (-Y). Returns handles for animation."""
    root = empty()
    root.scale = (height,) * 3
    body = empty((0, 0, 0), root)
    hips = []
    for s in (-1, 1):
        hip = empty((s * .2, 0, .72), body)
        obj("cyl", legs, (0, 0, -.3), (.13, .13, .3), hip)
        obj("ball", (70, 50, 60), (0, -.07, -.62), (.17, .25, .11), hip)
        hips.append(hip)
    if dress:
        obj("cone", shirt, (0, 0, 1.02), (.55, .45, .45), body, bevel=.05)
    else:
        obj("cube", shirt, (0, 0, 1.08), (.37, .27, .39), body, bevel=.22)
    obj("ball", shirt, (0, 0, 1.33), (.39, .29, .24), body)
    arms = []
    for s in (-1, 1):
        shoulder = empty((s * .41, 0, 1.36), body)
        obj("cyl", shirt, (0, 0, -.2), (.11, .11, .2), shoulder)
        obj("ball", shirt, (0, 0, 0), (.13, .13, .13), shoulder)
        obj("cyl", SKIN, (0, 0, -.46), (.085, .085, .12), shoulder)
        obj("ball", SKIN, (0, 0, -.62), (.13, .11, .14), shoulder)
        arms.append(shoulder)
    head = empty((0, 0, 1.55), body)
    h = empty((0, 0, .46), head)
    obj("ball", SKIN, (0, 0, 0), (.55, .5, .52), h)
    for s in (-1, 1):
        obj("ball", SKIN, (s * .54, 0, -.02), (.1, .08, .13), h)
    eyes = []
    for s in (-1, 1):
        eye = empty((s * .18, -.455, .05), h)
        obj("ball", (255, 255, 255), (0, 0, 0), (.115, .06, .135), eye, rough=.2)
        obj("ball", (50, 30, 35), (-s * .008, -.045, -.008), (.072, .035, .09), eye, rough=.1)
        obj("ball", (255, 255, 255), (.02, -.078, .025), (.022, .012, .022), eye, glow=1.0)
        curve([(s * .08, -.485, .23), (s * .18, -.51, .265), (s * .29, -.465, .23)], .018, hair if style != "bald" else (200, 200, 205), h)
        obj("ball", (235, 130, 125), (s * .31, -.405, -.14), (.09, .035, .055), h)
    obj("ball", (222, 160, 120), (0, -.5, -.07), (.065, .065, .055), h)
    curve([(-.15, -.462, -.19), (0, -.485, -.265), (.15, -.462, -.19)], .027, (150, 50, 65), h)
    if moustache:
        curve([(-.17, -.49, -.17), (0, -.525, -.125), (.17, -.49, -.17)], .032, hair, h)
    if glasses:
        for s in (-1, 1):
            ring = [(s * .18 + .14 * math.cos(a), -.55, .05 + .14 * math.sin(a)) for a in [i * math.pi / 6 for i in range(13)]]
            curve(ring, .016, (60, 60, 75), h)
        curve([(-.05, -.55, .08), (0, -.56, .1), (.05, -.55, .08)], .014, (60, 60, 75), h)
    if style == "bald":
        for s in (-1, 1):
            obj("ball", hair, (s * .43, .08, .12), (.19, .3, .22), h)
        obj("ball", hair, (0, .3, .02), (.45, .28, .3), h)
    else:
        obj("ball", hair, (0, .09, .14), (.58, .53, .47), h)
        for x, z, sx in () if style == "cap" else ((-.27, .4, .25), (.02, .45, .28), (.3, .38, .22)):
            obj("ball", hair, (x, -.24, z), (sx, .2, .15), h)
    if style == "bun":
        obj("ball", hair, (0, .2, .63), (.25, .25, .22), h)
    if style == "pigtails":
        for s in (-1, 1):
            obj("ball", hair, (s * .66, .08, .1), (.2, .2, .27), h)
            obj("ball", (255, 80, 150), (s * .53, .05, .28), (.1, .1, .1), h)
    if style == "cap":
        obj("ball", (40, 130, 235), (0, .03, .36), (.56, .52, .3), h)
        obj("ball", (40, 130, 235), (0, -.45, .42), (.3, .25, .045), h)
        obj("ball", (255, 210, 50), (0, .03, .66), (.09, .09, .07), h)
    return dict(name=name, root=root, body=body, head=head, arms=arms, legs=hips, eyes=eyes)


def scenery():
    rnd = random.Random(4)
    obj("cube", (112, 205, 80), (0, 20, -1), (60, 45, 1), rough=.9)
    for x, y, s in ((-14, 26, 7), (2, 34, 10), (17, 27, 8)):
        obj("ball", (135, 215, 90), (x, y, -s * .35), (s * 1.5, s, s * .7), rough=.9)
    for x, y in ((-7.6, 6), (7.8, 6.5), (-10.5, 12), (11, 13)):
        obj("cyl", (150, 100, 65), (x, y, 1.1), (.3, .3, 1.1))
        for dx, dz, s in ((0, 3.0, 1.45), (-.9, 2.4, 1.0), (.95, 2.45, 1.05)):
            obj("ball", (60, 165, 70), (x + dx, y, dz), (s, s, s))
    obj("cube", (255, 215, 150), (-5.9, 13, 1.5), (2.1, 1.5, 1.5), bevel=.08)
    obj("roof", (230, 85, 75), (-5.9, 13, 3.75), (3.2, 2.4, .75), rot=(0, 0, math.radians(45)))
    obj("cube", (120, 80, 60), (-5.9, 11.45, .8), (.45, .06, .8), bevel=.05)
    for x in (-7.0, -4.8):
        obj("cube", (140, 205, 255), (x, 11.45, 1.75), (.4, .06, .4), bevel=.05)
    for _ in range(90):
        x, y = rnd.uniform(-9, 9), rnd.choice((rnd.uniform(-3.4, -1.6), rnd.uniform(2.2, 9)))
        c = rnd.choice(((255, 90, 140), (255, 205, 40), (170, 110, 255), (255, 135, 40), (255, 255, 255)))
        obj("cyl", (60, 150, 60), (x, y, .12), (.02, .02, .12))
        obj("ball", c, (x, y, .27), (.11, .11, .06))
        obj("ball", (255, 235, 120), (x, y - .02, .31), (.045, .045, .04))
    clouds = []
    for x, z in ((-13, 9.5), (-2, 11), (10, 9), (18, 11.5)):
        c = empty((x, 24, z))
        for dx, dz, s in ((0, 0, 1.3), (1.3, -.2, 1.0), (-1.3, -.25, .95), (.5, .5, .9)):
            obj("ball", (255, 255, 255), (dx, 0, dz), (s, s * .6, s * .75), c, glow=.25)
        clouds.append(c)
    balloons = []
    for i, c in enumerate(((235, 70, 80), (255, 200, 40), (60, 150, 240), (170, 100, 230), (255, 120, 170), (60, 190, 130))):
        side = -1 if i % 2 else 1
        b = empty((side * (4.6 + .6 * (i // 2)), 1.5 + i * .35, 0))
        obj("ball", c, (0, 0, 0), (.36, .36, .45), b, rough=.2)
        curve([(0, 0, -.45), (.06, 0, -.95), (-.03, 0, -1.45)], .01, (250, 250, 250), b)
        balloons.append(b)
    return clouds, balloons


def title():
    out = []
    word = "Tinkumelon"
    x, made = 0, []
    font = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf")
    for ch in word:
        pivot = empty((0, .6, 3.75))
        for depth, offset, rgb, ext in ((0, .0, (255, 214, 40), .09), (1, .12, (90, 40, 110), .05)):
            c = bpy.data.curves.new("t", "FONT"); c.body = ch; c.font = font
            c.size, c.extrude, c.bevel_depth, c.bevel_resolution = 1.05, ext, .018 + depth * .04, 3
            c.offset = depth * .012
            c.align_x, c.align_y = "CENTER", "CENTER"
            o = bpy.data.objects.new("t", c)
            bpy.context.collection.objects.link(o)
            c.materials.append(mat(rgb, .3, .12 if not depth else 0))
            o.parent, o.location, o.rotation_euler = pivot, (0, offset, -depth * .03), (math.radians(90), 0, 0)
        out.append(pivot)
        bpy.context.view_layer.update()
        width = pivot.children[0].dimensions.x
        made.append((pivot, x + width / 2))
        x += width + .09
    for pivot, centre in made:
        pivot.location.x = centre - (x - .09) / 2
    return out


def confetti():
    rnd = random.Random(9)
    colours = ((255, 90, 140), (255, 205, 40), (80, 180, 255), (170, 110, 255), (90, 210, 100))
    return [(obj("cube", rnd.choice(colours), (rnd.uniform(-6, 6), rnd.uniform(-1.5, 3), 8), (.07, .008, .12), glow=.3),
             rnd.uniform(0, 2.2), rnd.uniform(1.6, 2.8), rnd.uniform(2, 6)) for _ in range(160)]


def back_out(u):
    u = min(1, max(0, u)) - 1
    return 1 + 2.7 * u ** 3 + 1.7 * u ** 2


def animate(cast, homes, clouds, balloons, letters, bits, cam, frame):
    t = frame / FPS
    for i, (p, (x, y, enter)) in enumerate(zip(cast, homes)):
        u = min(1, max(0, (t - enter) / 1.1))
        start = x + (8 if x > 0 else -8)
        walking = u < 1
        px = start + (x - start) * (1 - (1 - u) ** 2)
        dancing = t > 4.0
        beat = abs(math.sin(math.pi * (t * 2 + (i % 2) * .5)))
        hop = beat * (.3 if walking else .28 if dancing else .07)
        p["root"].location = (px, y, hop)
        h = p["root"].scale.x
        p["body"].scale = (1 + .06 * (1 - beat), 1 + .06 * (1 - beat), 1 - .07 * (1 - beat))
        p["body"].rotation_euler = (0, .1 * math.sin(t * math.pi * 2 + i) * (1 if dancing else .4), 0)
        p["head"].rotation_euler = (0, .12 * math.sin(t * math.pi + i * 1.7), .14 * math.sin(t * 1.6 + i))
        for k, (s, arm) in enumerate(zip((-1, 1), p["arms"])):
            if walking:
                arm.rotation_euler = (s * .7 * math.sin(t * 11), -s * .25, 0)
            elif dancing:
                arm.rotation_euler = (0, -s * (2.35 + .45 * math.sin(t * math.pi * 4 + i + k * 2)), 0)
            elif s == (1 if x > 0 else -1):
                arm.rotation_euler = (0, -s * (2.45 + .4 * math.sin(t * 12)), 0)
            else:
                arm.rotation_euler = (0, -s * .3, 0)
        for s, leg in zip((-1, 1), p["legs"]):
            leg.rotation_euler = (s * .65 * math.sin(t * 11) if walking else 0, -s * .12 * beat if dancing else 0, 0)
        shut = (t + i * .53) % 2.7 < .12
        for e in p["eyes"]:
            e.scale = (1, 1, .12 if shut else 1)
    for k, c in enumerate(clouds):
        c.location.x = (-13, -2, 10, 18)[k] + t * (.35 + .1 * k)
    for i, b in enumerate(balloons):
        b.location.z = .6 + max(0, t - .5 - i * .35) * .62 + i * .22
        b.rotation_euler = (0, .12 * math.sin(t * 2 + i), 0)
    for i, pivot in enumerate(letters):
        grow = back_out((t - 2.4 - i * .11) / .5)
        pivot.scale = (max(.001, grow),) * 3
        pivot.location.z = 3.75 + (.12 * math.sin(t * 6 - i * .7) if t > 4 else 0)
    for o, delay, fall, spin in bits:
        a = t - 4.0 - delay
        o.location.z = 6.5 - fall * a if a > 0 else 9
        o.rotation_euler = (a * spin, a * spin * .7, a * 2)
    ease = 1 - (1 - min(1, t / 6)) ** 2
    cam.location = (.5 * math.sin(t * .55), -14.4 + 1.9 * ease, 3.3 - .35 * ease)


def stage():
    """Sky, lights and camera."""
    scene = bpy.context.scene
    world = bpy.data.worlds.new("w"); scene.world = world; world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    coord, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0, .35
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (.6, .85, 1, 1), (.07, .36, .95, 1)
    nt.links.new(coord.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = .75
    for name, energy, angle, rot, colour in (("sun", 2.6, 20, (48, 0, -30), (1, .95, .85)), ("fill", .9, 60, (65, 0, 45), (.8, .88, 1))):
        light = bpy.data.lights.new(name, "SUN"); light.energy, light.angle, light.color = energy, math.radians(angle), colour
        o = bpy.data.objects.new(name, light); scene.collection.objects.link(o)
        o.rotation_euler = [math.radians(a) for a in rot]
    camera = bpy.data.cameras.new("cam"); camera.lens = 46
    cam = bpy.data.objects.new("cam", camera); scene.collection.objects.link(cam); scene.camera = cam
    cam.rotation_euler = (math.radians(87), 0, 0)
    return scene, cam


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(); MESH.clear()
    cast = [
        person("Dada", 1.12, (245, 245, 235), (170, 150, 120), (235, 235, 240), "bald", glasses=True, moustache=True),
        person("Dad", 1.22, (45, 130, 210), (60, 75, 110), (55, 35, 30), "short"),
        person("Pinku", .82, (255, 95, 150), (255, 200, 60), (50, 30, 30), "pigtails", dress=True),
        person("Tinku", .82, (250, 140, 40), (50, 90, 180), (50, 30, 30), "cap"),
        person("Mum", 1.15, (30, 170, 150), (110, 60, 130), (60, 35, 30), "bun", dress=True),
        person("Dadi", 1.05, (150, 80, 190), (240, 190, 70), (220, 220, 228), "bun", dress=True, glasses=True),
    ]
    homes = [(-4.0, .9, .7), (-2.45, .6, .4), (-.75, -.5, .1), (.75, -.5, .25), (2.4, .6, .55), (3.95, .9, .85)]
    clouds, balloons = scenery()
    letters, bits = title(), confetti()
    scene, cam = stage()
    return scene, (cast, homes, clouds, balloons, letters, bits, cam)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--still", type=int)
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--start", type=int, default=0)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    scene, rig = build()
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = a.samples, True, 4
    scene.render.use_persistent_data = True
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.view_settings.view_transform = "Standard"
    for f in ([a.still] if a.still is not None else range(a.start, FRAMES)):
        animate(*rig, f)
        scene.render.filepath = str(a.out / f"f{f:04}.png")
        bpy.ops.render.render(write_still=True)
