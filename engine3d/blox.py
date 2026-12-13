"""BLOX – Roblox-style 3D toolkit for CLIPS Studio (runs inside Blender's Python, `bpy`).

A clip's `scenes3d.py` does `from blox import *` and defines
    build(S)      – called once: build all sets/characters (each set at its own spot in the world)
    frame(S, t)   – called every frame: pose characters, move props, place the camera
S (a Stage) holds the timeline (beats + word timings) and helpers: S.beat(t), S.wt(word, nth), S.cam(...).

Look: blocky "R6" figures (1x1x2 legs/arms, 2x1x2 torso, rounded head) with a drawn face decal,
soft plastic materials, bevelled edges, warm soft light – rendered with Cycles (CPU).
Nothing here copies Roblox assets: generic shapes only, no logos.
"""
import bpy, math, os, random
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_PATH = os.path.join(ROOT, "assets", "fonts", "LilitaOne-Regular.ttf")
FACE_DIR = os.path.join(HERE, "faces")

# ----------------------------------------------------------------------------- math helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, u): return a + (b - a) * u
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u ** 3
def back(u, s=1.7): u = clamp(u); return 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2
def pop(u): return back(u) if u > 0 else 0.0
def ramp(t, t0, t1): return ease((t - t0) / max(1e-6, t1 - t0))
def wobble(t, f=1.0, a=1.0, seed=0): return a * math.sin(t * f * 6.283 + seed * 1.7) * 0.6 + a * math.sin(t * f * 2.71 * 6.283 + seed) * 0.4
def V(*a): return Vector(a if len(a) == 3 else a[0])


def srgb(h):
    """'#RRGGBB' -> linear RGB tuple (Blender works in linear)."""
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


# ----------------------------------------------------------------------------- materials
_MATS = {}


def mat(hexcol, rough=0.42, emit=0.0, metal=0.0, alpha=1.0):
    key = (hexcol, round(rough, 2), round(emit, 2), metal, alpha)
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new(f"m{len(_MATS)}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    col = (*srgb(hexcol), 1)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    _set(b, "Specular IOR Level", 0.4)
    _set(b, "Coat Weight", 0.15 if rough < 0.5 else 0.0)
    if emit > 0:
        _set(b, "Emission Color", col); _set(b, "Emission Strength", emit)
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    m.diffuse_color = col
    _MATS[key] = m
    return m


def _set(node, name, val):
    if name in node.inputs: node.inputs[name].default_value = val


# ----------------------------------------------------------------------------- primitives
def _finish(o, m, bevel, parent, rot, smooth=True):
    if bevel > 0:
        bv = o.modifiers.new("bev", "BEVEL"); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
    if m is not None:
        o.data.materials.append(mat(m) if isinstance(m, str) else m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    o.rotation_euler = Euler(rot)
    if parent is not None: o.parent = parent
    return o


def box(size, loc=(0, 0, 0), m="#CCCCCC", bevel=0.05, rot=(0, 0, 0), parent=None, name="box"):
    """Axis box of size (x,y,z) centred at loc. Bevelled = soft plastic toy edges."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name
    o.data.transform(Matrix.Diagonal((*size, 1)))
    return _finish(o, m, bevel, parent, rot)


def cyl(r, h, loc=(0, 0, 0), m="#CCCCCC", verts=32, bevel=0.03, rot=(0, 0, 0), parent=None, name="cyl"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    o = bpy.context.object; o.name = name
    return _finish(o, m, bevel, parent, rot)


def ball(r, loc=(0, 0, 0), m="#CCCCCC", rot=(0, 0, 0), parent=None, name="ball", sx=1, sy=1, sz=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=loc)
    o = bpy.context.object; o.name = name
    o.data.transform(Matrix.Diagonal((sx, sy, sz, 1)))
    return _finish(o, m, 0, parent, rot)


def cone(r1, r2, h, loc=(0, 0, 0), m="#CCCCCC", verts=32, rot=(0, 0, 0), parent=None, name="cone"):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=loc)
    o = bpy.context.object; o.name = name
    return _finish(o, m, 0.02, parent, rot)


def torus(R, r, loc=(0, 0, 0), m="#CCCCCC", rot=(0, 0, 0), parent=None, name="torus", seg=32, mseg=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=mseg, location=loc)
    o = bpy.context.object; o.name = name
    return _finish(o, m, 0, parent, rot)


def join(objs, name="joined"):
    """Merge several mesh objects (same parent space) into one object = cheaper scenes. Returns the merged object."""
    objs = [o for o in objs if o is not None]
    if len(objs) == 1: return objs[0]
    a = objs[0]
    with bpy.context.temp_override(active_object=a, object=a, selected_objects=objs, selected_editable_objects=objs):
        bpy.ops.object.join()
    a.name = name
    return a


def place_between(o, p0, p1, thick=None):
    """Stretch an object whose length runs along local z (size 1) between two world points (strings, sticks)."""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o.location = (p0 + p1) / 2
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.scale = (thick or o.scale[0], thick or o.scale[1], max(1e-4, d.length))
    return o


def empty(loc=(0, 0, 0), parent=None, name="pivot"):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent is not None: o.parent = parent
    return o


_FONT = None


def text3d(txt, loc=(0, 0, 0), size=1.0, m="#222222", depth=0.05, rot=(math.pi / 2, 0, 0), parent=None, align='CENTER', name="text"):
    """Extruded text (Lilita One). Default rotation faces the camera that looks along +y."""
    global _FONT
    if _FONT is None: _FONT = bpy.data.fonts.load(FONT_PATH)
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = txt; cu.font = _FONT
    cu.size = size; cu.extrude = depth; cu.align_x = align; cu.align_y = 'CENTER'
    cu.bevel_depth = depth * 0.3
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = Euler(rot)
    o.data.materials.append(mat(m) if isinstance(m, str) else m)
    if parent is not None: o.parent = parent
    return o


def show(o, on=True):
    """Hide/show an object (and its children) for this frame."""
    for x in [o] + list(o.children_recursive):
        x.hide_render = not on


# ----------------------------------------------------------------------------- faces
EXPRESSIONS = ("neutral", "happy", "grin", "sad", "angry", "determined", "shocked", "smug", "worried", "sleepy", "talk", "cry", "love", "wink",
               "puff", "sleeppuff", "yawn", "oneeye", "laugh", "curious", "sideeye", "tongue",
               "knowing", "knowingL")


def _ensure_faces():
    os.makedirs(FACE_DIR, exist_ok=True)
    if all(os.path.exists(os.path.join(FACE_DIR, e + ".png")) for e in EXPRESSIONS): return
    from faces import draw_all
    draw_all(FACE_DIR)


_HEADMATS = {}


def head_mat(skin, expr):
    """Skin material with the face decal on the front (-y) side only."""
    key = (skin, expr)
    if key in _HEADMATS: return _HEADMATS[key]
    _ensure_faces()
    m = bpy.data.materials.new(f"head_{expr}_{skin}")
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.5
    _set(b, "Specular IOR Level", 0.35)
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    # u = x/1.30 + 0.5 , v = z/1.25 + 0.5  (head is ~1.3 wide, 1.25 tall, centred on its origin)
    u = N.new("ShaderNodeMath"); u.operation = 'MULTIPLY_ADD'; u.inputs[1].default_value = 1 / 1.30; u.inputs[2].default_value = 0.5
    v = N.new("ShaderNodeMath"); v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = 1 / 1.25; v.inputs[2].default_value = 0.5
    L.new(sep.outputs["X"], u.inputs[0]); L.new(sep.outputs["Z"], v.inputs[0])
    comb = N.new("ShaderNodeCombineXYZ"); L.new(u.outputs[0], comb.inputs[0]); L.new(v.outputs[0], comb.inputs[1])
    img = N.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(os.path.join(FACE_DIR, expr + ".png"), check_existing=True)
    img.extension = 'CLIP'
    L.new(comb.outputs[0], img.inputs["Vector"])
    # front mask: object-space normal y < -0.5
    sepn = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], sepn.inputs[0])
    front = N.new("ShaderNodeMath"); front.operation = 'LESS_THAN'; front.inputs[1].default_value = -0.5
    L.new(sepn.outputs["Y"], front.inputs[0])
    fac = N.new("ShaderNodeMath"); fac.operation = 'MULTIPLY'
    L.new(img.outputs["Alpha"], fac.inputs[0]); L.new(front.outputs[0], fac.inputs[1])
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    ins = [i for i in mix.inputs if i.type == 'RGBA']
    ins[0].default_value = (*srgb(skin), 1)
    L.new(fac.outputs[0], mix.inputs[0]); L.new(img.outputs["Color"], ins[1])
    out = [o for o in mix.outputs if o.type == 'RGBA'][0]
    L.new(out, b.inputs["Base Color"])
    m.diffuse_color = (*srgb(skin), 1)
    _HEADMATS[key] = m
    return m


# ----------------------------------------------------------------------------- characters
SKINS = {"light": "#F5CDA6", "tan": "#D9A274", "brown": "#A8714A", "dark": "#6E4630", "yellow": "#F2C94C"}


class Blox:
    """A blocky R6-style figure. Units: 1 = one 'stud'. Total height ~5.3 (6 with hat). Origin = between the feet.

        c = Blox("hero", shirt="#F4F4F2", pants="#22305E", hat=("cap", "#D8262A"), hair=("short", "#5A3A22"))
        c.at(x, y, yaw_deg)               # place. yaw 0 = faces the camera side (-y); 180 = faces the back wall
        c.pose(armL=(fwd, side), armR=..., legL=..., legR=..., head=(yaw, pitch, roll), lean=0)
        c.walk(phase, amount=1)           # swing arms/legs
        c.face("angry")                   # expression for this frame (see EXPRESSIONS)
    Angles in degrees. Arm 'fwd' = raise forward (90 = straight ahead), 'side' = raise sideways.
    """

    def __init__(self, name, skin="light", shirt="#F4F4F2", pants="#22305E", shoes=None, arms=None,
                 hair=None, hat=None, extras=(), face="neutral", scale=1.0, loc=(0, 0, 0), yaw=0):
        skin = SKINS.get(skin, skin)
        self.skin = skin; self.name = name
        self.root = empty(loc, name=name)
        self.root.scale = (scale,) * 3
        self.root.rotation_euler = (0, 0, math.radians(yaw))
        self.hip = empty((0, 0, 2.0), self.root, name + "_hip")
        self.torso = box((2.0, 1.0, 2.0), (0, 0, 1.0), shirt, 0.07, parent=self.hip, name=name + "_torso")
        self.neck = empty((0, 0, 2.0), self.hip, name + "_neck")
        self.headpiv = empty((0, 0, 0.0), self.neck, name + "_headpiv")
        self.head = box((1.30, 1.25, 1.25), (0, 0, 0.66), None, 0.26, parent=self.headpiv, name=name + "_head")
        self._faces = {}
        self.face(face)
        armcol = arms or skin
        self.shL = empty((-1.5, 0, 1.95), self.hip, name + "_shL"); self.shR = empty((1.5, 0, 1.95), self.hip, name + "_shR")
        self.armL = box((0.96, 0.96, 2.0), (0, 0, -0.95), armcol, 0.07, parent=self.shL, name=name + "_armL")
        self.armR = box((0.96, 0.96, 2.0), (0, 0, -0.95), armcol, 0.07, parent=self.shR, name=name + "_armR")
        self.shL.rotation_mode = self.shR.rotation_mode = 'YXZ'   # sideways first, then forward: 'side' stays outward when the arm is raised
        self.lgL = empty((-0.5, 0, 0.02), self.hip, name + "_lgL"); self.lgR = empty((0.5, 0, 0.02), self.hip, name + "_lgR")
        self.legL = box((0.97, 0.97, 2.0), (0, 0, -1.0), pants, 0.06, parent=self.lgL, name=name + "_legL")
        self.legR = box((0.97, 0.97, 2.0), (0, 0, -1.0), pants, 0.06, parent=self.lgR, name=name + "_legR")
        if shoes:
            for p in (self.lgL, self.lgR):
                box((1.0, 1.05, 0.35), (0, -0.03, -1.83), shoes, 0.06, parent=p, name=name + "_shoe")
        if hair: self._hair(*hair)
        if hat: self._hat(*hat)
        for e in extras: self._extra(*e) if isinstance(e, (tuple, list)) else self._extra(e)
        self.pose()

    # -- accessories (all generic shapes) --
    def _hair(self, kind, col):
        hp = self.headpiv
        if kind == "short":
            box((1.40, 1.35, 0.42), (0, 0.04, 1.22), col, 0.15, parent=hp)
            box((1.40, 0.35, 1.0), (0, 0.55, 0.8), col, 0.12, parent=hp)
        elif kind == "spiky":
            box((1.40, 1.35, 0.4), (0, 0.04, 1.2), col, 0.12, parent=hp)
            for i, x in enumerate((-0.45, 0, 0.45)):
                cone(0.28, 0.0, 0.55, (x, 0.05 - 0.15 * (i % 2), 1.55), col, verts=4, parent=hp)
        elif kind == "long":
            box((1.42, 1.38, 0.42), (0, 0.04, 1.22), col, 0.15, parent=hp)
            box((1.46, 0.5, 1.7), (0, 0.5, 0.45), col, 0.15, parent=hp)
        elif kind == "bun":
            box((1.40, 1.35, 0.38), (0, 0.04, 1.2), col, 0.15, parent=hp)
            ball(0.42, (0, 0.35, 1.62), col, parent=hp)
        elif kind == "curly":
            for x in (-0.45, 0, 0.45):
                for y in (-0.35, 0.15, 0.6):
                    ball(0.36, (x, y, 1.25), col, parent=hp)
        elif kind == "ponytail":
            box((1.40, 1.35, 0.42), (0, 0.04, 1.22), col, 0.15, parent=hp)
            box((1.40, 0.35, 0.9), (0, 0.55, 0.85), col, 0.12, parent=hp)
            box((0.45, 0.45, 1.1), (0, 0.85, 0.55), col, 0.15, rot=(0.35, 0, 0), parent=hp)
        elif kind == "pigtails":
            box((1.40, 1.35, 0.42), (0, 0.04, 1.22), col, 0.15, parent=hp)
            box((1.40, 0.35, 0.9), (0, 0.55, 0.85), col, 0.12, parent=hp)
            for sx in (-1, 1):
                ball(0.3, (sx * 0.85, 0.25, 0.85), col, sz=1.3, parent=hp)
        elif kind == "bald":
            pass

    def _hat(self, kind, col, col2=None):
        hp = self.headpiv
        if kind == "cap":
            box((1.42, 1.40, 0.48), (0, 0.03, 1.36), col, 0.14, parent=hp)
            box((1.36, 0.85, 0.12), (0, -0.88, 1.17), col, 0.04, parent=hp)
        elif kind == "beanie":
            box((1.45, 1.42, 0.62), (0, 0.02, 1.38), col, 0.2, parent=hp)
            ball(0.22, (0, 0.02, 1.8), col2 or "#FFFFFF", parent=hp)
        elif kind == "party":
            cone(0.5, 0.0, 1.0, (0.1, 0, 1.75), col, rot=(0, 0.15, 0), parent=hp)
            ball(0.14, (0.18, 0, 2.27), col2 or "#FFFFFF", parent=hp)
        elif kind == "top":
            cyl(0.62, 1.1, (0, 0.05, 1.85), col, parent=hp)
            cyl(0.95, 0.1, (0, 0.05, 1.32), col, parent=hp)
            cyl(0.635, 0.18, (0, 0.05, 1.5), col2 or "#7A2BA8", parent=hp)
        elif kind == "chef":
            cyl(0.6, 0.7, (0, 0.03, 1.55), col or "#FFFFFF", parent=hp)
            ball(0.75, (0, 0.03, 2.05), col or "#FFFFFF", sz=0.6, parent=hp)
        elif kind == "pilgrim":
            cyl(0.6, 0.95, (0, 0.03, 1.75), col, parent=hp)
            cyl(1.0, 0.1, (0, 0.03, 1.3), col, parent=hp)
            box((0.5, 0.06, 0.32), (0, -0.62, 1.48), col2 or "#E5C04A", 0.03, parent=hp)

    def _extra(self, kind, col="#222222", col2=None):
        if kind == "glasses":
            for x in (-0.3, 0.3):
                cyl(0.22, 0.06, (x, -0.66, 0.78), col, verts=24, rot=(math.pi / 2, 0, 0), parent=self.headpiv)
            box((0.25, 0.05, 0.05), (0, -0.67, 0.8), col, 0.01, parent=self.headpiv)
        elif kind == "tie":
            box((0.28, 0.06, 1.2), (0, -0.53, 1.25), col, 0.03, parent=self.hip)
        elif kind == "apron":
            box((1.5, 0.08, 2.4), (0, -0.53, 0.55), col, 0.04, parent=self.hip)
        elif kind == "scarf":
            box((2.05, 1.1, 0.35), (0, 0, 1.92), col, 0.12, parent=self.hip)
            box((0.4, 0.1, 1.0), (0.5, -0.58, 1.4), col, 0.05, parent=self.hip)
        elif kind == "mustache":
            box((0.6, 0.06, 0.16), (0, -0.66, 0.5), col, 0.05, parent=self.headpiv)
        elif kind == "beard":
            box((1.1, 0.25, 0.55), (0, -0.55, 0.18), col, 0.12, parent=self.headpiv)
        elif kind == "stripe":           # shirt stripe band
            box((2.04, 1.04, 0.35), (0, 0, 1.2), col, 0.05, parent=self.hip)
        elif kind == "hands":            # skin-coloured hand blocks at the end of (sleeve-coloured) arms
            hc = self.skin if col in (None, "#222222") else col
            self.handL = box((1.0, 1.0, 0.55), (0, 0, -1.68), hc, 0.07, parent=self.shL, name=self.name + "_handL")
            self.handR = box((1.0, 1.0, 0.55), (0, 0, -1.68), hc, 0.07, parent=self.shR, name=self.name + "_handR")
        elif kind == "hood":             # bunched hood behind the neck
            box((1.7, 0.55, 0.45), (0, 0.42, 2.1), col, 0.15, parent=self.hip)
        elif kind == "roundglasses":     # ring glasses (torus lenses), sit on the drawn eyes
            for x in (-0.26, 0.26):
                torus(0.23, 0.045, (x, -0.68, 0.74), col, rot=(math.pi / 2, 0, 0), parent=self.headpiv)
            box((0.12, 0.05, 0.05), (0, -0.69, 0.76), col, 0.01, parent=self.headpiv)
        elif kind == "pearls":           # necklace: small balls in a U on the chest
            for i in range(9):
                a = (i / 8 - 0.5) * 2.2
                ball(0.09, (math.sin(a) * 0.55, -0.53, 1.88 - math.cos(a) * 0.35 + 0.35), col, parent=self.hip)
        elif kind == "placket":          # open cardigan: lighter blouse strip down the front
            box((0.6, 0.06, 1.96), (0, -0.51, 1.0), col, 0.02, parent=self.hip)
        elif kind == "plaid":            # flannel: dark bands across a coloured shirt
            for z in (0.55, 1.35):
                box((2.04, 1.04, 0.16), (0, 0, z), col, 0.03, parent=self.hip)
            for x in (-0.5, 0.5):
                box((0.16, 1.04, 2.02), (x, 0, 1.0), col, 0.03, parent=self.hip)
        elif kind == "headphones":       # resting round the neck
            torus(0.75, 0.1, (0, -0.05, 2.08), col, rot=(0.25, 0, 0), parent=self.hip)
            for x in (-0.62, 0.62):
                cyl(0.26, 0.22, (x, -0.35, 1.95), col2 or col, rot=(0, math.pi / 2, 0), parent=self.hip)
        elif kind == "logo_free_star":   # simple generic shirt badge
            ball(0.22, (0.45, -0.52, 1.5), col, sy=0.3, parent=self.hip)
        elif kind == "sash":             # diagonal sash (judge, pageant, mayor)
            box((0.55, 1.08, 2.7), (0, 0, 1.0), col, 0.04, rot=(0, math.radians(-38), 0), parent=self.hip)
        elif kind == "belly":            # round tummy pushing out of the shirt (colour = shirt)
            ball(0.9, (0, -0.36, 0.85), col, sx=1.0, sy=0.5, sz=0.85, parent=self.hip)
        elif kind == "glow":             # glow-stick necklace
            torus(0.78, 0.07, (0, -0.06, 2.0), mat(col, 0.3, emit=4.0), rot=(0.3, 0, 0), parent=self.hip)
        elif kind == "whistle":          # whistle on a cord
            box((0.05, 0.05, 0.75), (0, -0.53, 1.62), "#222222", 0.0, parent=self.hip)
            cyl(0.13, 0.32, (0, -0.6, 1.22), col, 16, 0.03, rot=(0, math.pi / 2, 0), parent=self.hip)
        elif kind == "bigmustache":      # big bushy moustache
            box((1.0, 0.16, 0.26), (0, -0.68, 0.46), col, 0.1, parent=self.headpiv)
            for sx in (-1, 1):
                box((0.32, 0.14, 0.2), (sx * 0.58, -0.67, 0.36), col, 0.08, rot=(0, sx * 0.5, 0), parent=self.headpiv)

    # -- control --
    def face(self, expr):
        if expr not in EXPRESSIONS: expr = "neutral"
        m = head_mat(self.skin, expr)
        if self.head.data.materials: self.head.data.materials[0] = m
        else: self.head.data.materials.append(m)
        return self

    def at(self, x, y, yaw=None, z=0.0, tilt=None):
        """tilt=(rx, ry) degrees: tip the whole figure (falls, flying)."""
        self.root.rotation_mode = 'XYZ'
        self.root.location = (x, y, z)
        if yaw is not None:
            tx, ty = tilt or (0, 0)
            self.root.rotation_euler = (math.radians(tx), math.radians(ty), math.radians(yaw))
        return self

    def sit(self, x, y, yaw=0, seat=1.3, **pose):
        """Sit on a seat whose top is at z=seat+0.125 (chair(..., seat=...)). Legs stick forward (R6 style)."""
        s = self.root.scale[0]
        pose.setdefault("legL", 88); pose.setdefault("legR", 88)
        self.at(x, y, yaw, z=seat + 0.125 - 1.515 * s)
        return self.pose(**pose)

    def idle(self, t, seed=0, amt=1.0, armL=(0, 0), armR=(0, 0), head=(0, 0, 0), bob=0.0, **kw):
        """pose() plus subtle life: breathing bob, small arm swing, head drift (amt scales it)."""
        a = amt
        b = 0.035 * a * math.sin(t * 2.4 + seed)
        sw = 3.5 * a * math.sin(t * 1.9 + seed * 1.3)
        hy = 4.0 * a * math.sin(t * 0.9 + seed * 2.1)
        hp = 2.0 * a * math.sin(t * 1.4 + seed * 0.7)
        return self.pose(armL=(armL[0] + sw, armL[1] + 2 * a), armR=(armR[0] - sw, armR[1] + 2 * a),
                         head=(head[0] + hy, head[1] + hp, head[2]), bob=bob + b, **kw)

    def _chain(self, *objs):
        m = Matrix.Identity(4)
        for o in objs:
            m = m @ o.matrix_basis
        return m

    def hand(self, side="R", along=1.95):
        """World position of the hand end of an arm (works without a depsgraph update)."""
        sh = self.shR if side == "R" else self.shL
        return self._chain(self.root, self.hip, sh) @ Vector((0, 0, -along))

    def head_pos(self, fwd=0.0, up=0.0):
        """World position of the head centre (+fwd along the face direction, +up along the head's up)."""
        return self._chain(self.root, self.hip, self.neck, self.headpiv) @ Vector((0, -fwd, 0.66 + up))

    def face_dir(self):
        m = self._chain(self.root, self.hip, self.neck, self.headpiv).to_3x3()
        return (m @ Vector((0, -1, 0))).normalized()

    def hold(self, obj, side="R", off=(0, 0, -2.05), rot=(0, 0, 0)):
        """Parent a prop to a hand (local: -z runs along the arm, beyond the hand)."""
        obj.parent = self.shR if side == "R" else self.shL
        obj.location = off; obj.rotation_euler = Euler(rot)
        return obj

    def orient(self, head_dir, face_dir, head_at=None):
        """Point the whole figure: head_dir = where the top of the head points, face_dir = where the face looks
        (made perpendicular). If head_at is given, the root is moved so the head centre lands there."""
        z = Vector(head_dir).normalized()
        f = Vector(face_dir); f = (f - z * f.dot(z)).normalized()
        y = -f; x = y.cross(z)
        R = Matrix((x, y, z)).transposed()
        self.root.rotation_mode = 'QUATERNION'
        self.root.rotation_quaternion = R.to_quaternion()
        if head_at is not None:
            s = self.root.scale[0]
            self.root.location = Vector(head_at) - R @ Vector((0, 0, 4.66 * s))
        return self

    def pose(self, armL=(0, 0), armR=(0, 0), legL=0, legR=0, head=(0, 0, 0), lean=0, twist=0, bob=0.0, squash=1.0):
        """armX=(forward deg, sideways deg), legX = forward deg, head=(yaw, pitch(+down), roll)."""
        r = math.radians
        # (signs fixed 20 Nov 2026: +fwd now really swings forward (-y), +side outward, +leg forward, +pitch looks down)
        self.shL.rotation_euler = (r(-armL[0]), r(armL[1]), 0)
        self.shR.rotation_euler = (r(-armR[0]), r(-armR[1]), 0)
        self.lgL.rotation_euler = (r(-legL), 0, 0)
        self.lgR.rotation_euler = (r(-legR), 0, 0)
        self.headpiv.rotation_euler = (r(head[1]), r(head[2]), r(head[0]))
        self.hip.rotation_euler = (r(lean), 0, r(twist))
        self.hip.location = (0, 0, 2.0 + bob)
        self.hip.scale = (1 / math.sqrt(squash), 1 / math.sqrt(squash), squash)
        return self

    def walk(self, phase, amount=1.0, arms=True, head=(0, 0, 0), lean=4):
        s = math.sin(phase * 2 * math.pi)
        a = 35 * amount
        bob = abs(math.cos(phase * 2 * math.pi)) * 0.12 * amount
        return self.pose(armL=(-s * a if arms else 0, 4), armR=(s * a if arms else 0, 4),
                         legL=s * a, legR=-s * a, head=head, lean=lean * amount, bob=bob)

    def look_at(self, x, y):
        d = Vector((x, y)) - Vector(self.root.location[:2])
        self.root.rotation_euler = (0, 0, math.atan2(d.x, -d.y))
        return self


# ----------------------------------------------------------------------------- set pieces (generic)
def planks(c1="#C99A62", c2="#B9874F", scale=0.6):
    """Wood-plank floor material (procedural bricks)."""
    key = ("planks", c1, c2, scale)
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new("planks"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.55
    tc = N.new("ShaderNodeTexCoord"); br = N.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*srgb(c1), 1); br.inputs["Color2"].default_value = (*srgb(c2), 1)
    br.inputs["Mortar"].default_value = (*srgb("#7A5534"), 1)
    br.inputs["Scale"].default_value = scale; br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Brick Width"].default_value = 4.0; br.inputs["Row Height"].default_value = 0.5
    L.new(tc.outputs["Object"], br.inputs["Vector"]); L.new(br.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*srgb(c1), 1)
    _MATS[key] = m
    return m


def floor(size=(40, 40), loc=(0, 0, 0), m="#C99A62", tiles=None):
    """m: colour hex, a material, or 'planks' for a wood floor."""
    if m == "planks": m = planks()
    o = box((size[0], size[1], 0.2), (loc[0], loc[1], loc[2] - 0.1), m, 0.0, name="floor")
    if tiles:
        c1, c2, n = tiles
        for i in range(-n, n):
            for j in range(-n, n):
                if (i + j) % 2:
                    box((2, 2, 0.02), (loc[0] + i * 2 + 1, loc[1] + j * 2 + 1, loc[2] + 0.01), c2, 0.0, name="tile")
    return o


def room(loc=(0, 0, 0), w=24, d=16, h=22, wall="#7FB6E8", floor_col="#C99A62", trim="#FFFFFF", window=None, side_walls=True):
    """Open-front room (camera looks in from -y). Back wall at y=loc.y+d/2."""
    x, y, z = loc
    floor((w + 2, d + 2), (x, y, z), floor_col)
    box((w, 0.4, h), (x, y + d / 2, z + h / 2), wall, 0.0, name="wall_back")
    box((w, 0.5, 0.5), (x, y + d / 2 - 0.3, z + 0.25), trim, 0.05, name="trim")
    if side_walls:
        box((0.4, d, h), (x - w / 2, y, z + h / 2), wall, 0.0, name="wall_l")
        box((0.4, d, h), (x + w / 2, y, z + h / 2), wall, 0.0, name="wall_r")
    if window:
        wx, wz, ww, wh, sky = window
        box((ww, 0.1, wh), (x + wx, y + d / 2 - 0.25, z + wz), mat(sky, 0.3, emit=0.6), 0.0, name="window")
        for dx in (-ww / 2, 0, ww / 2):
            box((0.25, 0.3, wh + 0.3), (x + wx + dx, y + d / 2 - 0.3, z + wz), trim, 0.04)
        for dz in (-wh / 2, wh / 2):
            box((ww + 0.3, 0.3, 0.25), (x + wx, y + d / 2 - 0.3, z + wz + dz), trim, 0.04)


def table(loc, size=(6, 3), h=2.6, top="#8A5A34", legs=None, cloth=None):
    x, y, z = loc
    box((size[0], size[1], 0.3), (x, y, z + h), top, 0.05, name="tabletop")
    if cloth:
        box((size[0] + 0.3, size[1] + 0.3, 0.06), (x, y, z + h + 0.18), cloth, 0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.35, 0.35, h), (x + sx * (size[0] / 2 - 0.4), y + sy * (size[1] / 2 - 0.4), z + h / 2), legs or top, 0.04)
    return z + h + 0.15


def chair(loc, yaw=0, m="#8A5A34", seat=1.8):
    """seat = height of the seat board centre (use Blox.sit(..., seat=same))."""
    p = empty(loc, name="chair"); p.rotation_euler = (0, 0, math.radians(yaw))
    box((1.8, 1.8, 0.25), (0, 0, seat), m, 0.05, parent=p)
    box((1.8, 0.25, 2.2), (0, 0.8, seat + 1.2), m, 0.05, parent=p)
    for sx in (-0.75, 0.75):
        for sy in (-0.75, 0.75):
            box((0.25, 0.25, seat), (sx, sy, seat / 2), m, 0.03, parent=p)
    return p


def plate(loc, r=0.55, m="#FFFFFF", parent=None):
    return cyl(r, 0.08, loc, m, parent=parent, name="plate")


def turkey(loc, s=1.0, parent=None):
    p = empty(loc, parent, name="turkey")
    cyl(1.0 * s, 0.1, (0, 0, 0.05), "#FFFFFF", parent=p)
    ball(0.75 * s, (0, 0, 0.55 * s), "#B86A2B", sx=1.25, sy=0.95, sz=0.75, parent=p)
    for sx in (-1, 1):
        cyl(0.13 * s, 0.6 * s, (sx * 0.45 * s, -0.75 * s, 0.6 * s), "#C47A38", rot=(1.2, 0, 0), parent=p)
        ball(0.15 * s, (sx * 0.45 * s, -1.0 * s, 0.75 * s), "#FFFFFF", parent=p)
    return p


def pie(loc, s=1.0, m="#D98A3A", parent=None):
    p = empty(loc, parent, name="pie")
    cyl(0.7 * s, 0.25 * s, (0, 0, 0.12 * s), "#E8C17A", parent=p)
    cyl(0.62 * s, 0.05 * s, (0, 0, 0.26 * s), m, parent=p)
    return p


def tree(loc, s=1.0, leaf="#4FA04A", trunk="#7A5032"):
    p = empty(loc, name="tree")
    box((0.8 * s, 0.8 * s, 3 * s), (0, 0, 1.5 * s), trunk, 0.05, parent=p)
    box((3.4 * s, 3.4 * s, 2.6 * s), (0, 0, 4.0 * s), leaf, 0.35, parent=p)
    box((2.4 * s, 2.4 * s, 1.6 * s), (0, 0, 5.8 * s), leaf, 0.3, parent=p)
    return p


def house(loc, w=10, h=8, wall="#F2E3C6", roof="#C0463A", door="#7A4A2A", yaw=0):
    p = empty(loc, name="house"); p.rotation_euler = (0, 0, math.radians(yaw))
    box((w, 8, h), (0, 0, h / 2), wall, 0.05, parent=p)
    r = box((w + 1, 8.8, 0.6), (0, 0, h + 1.2), roof, 0.08, parent=p); r.rotation_euler = (0, 0, 0)
    box((w + 1, 4.8, 0.6), (0, -2.2, h + 0.6), roof, 0.08, rot=(math.radians(28), 0, 0), parent=p)
    box((w + 1, 4.8, 0.6), (0, 2.2, h + 0.6), roof, 0.08, rot=(math.radians(-28), 0, 0), parent=p)
    box((2.0, 0.3, 3.6), (0, -4.05, 1.8), door, 0.05, parent=p)
    for sx in (-1, 1):
        box((2.0, 0.2, 1.8), (sx * w * 0.3, -4.05, h * 0.55), mat("#FFE9A8", 0.3, emit=0.8), 0.03, parent=p)
    return p


def string_lights(p0, p1, n=12, sag=0.8, cols=("#FFD34A", "#FF6B6B", "#6BD1FF", "#9BE36B"), parent=None):
    a, b = Vector(p0), Vector(p1)
    out = []
    for i in range(n + 1):
        u = i / n
        q = a.lerp(b, u); q.z -= sag * math.sin(math.pi * u)
        out.append(ball(0.16, q, mat(cols[i % len(cols)], 0.3, emit=3.0), parent=parent))
    return out


def confetti(center, n=60, spread=6, seed=1, cols=("#FF5A5A", "#FFD34A", "#5AC8FF", "#7CE07C", "#C77DFF"), size=(0.18, 0.04, 0.3), parent=None):
    rs = random.Random(seed)
    bits = []
    for i in range(n):
        o = box(size, center, cols[i % len(cols)], 0.0, parent=parent, name="confetti")
        bits.append((o, Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(0.3, 1))) * spread, rs.uniform(0, 6.28)))
    return bits


def confetti_at(bits, center, u, gravity=9.0, down=(0, 0, -1)):
    """u: 0..1 burst progress (falls with gravity along `down`, e.g. (0,-1,0) for bits parented to a camera)."""
    for o, v, ph in bits:
        o.location = Vector(center) + v * u + Vector(down) * gravity * u * u
        o.rotation_euler = (ph + u * 9, ph * 2 + u * 7, u * 5)
        o.hide_render = u <= 0 or u >= 1


# ----------------------------------------------------------------------------- lights, camera, render
def lighting(kind="day", strength=1.0, sun_dir=(50, 10, 25)):
    """'day' (bright soft sun + sky), 'warm' (cosy indoor), 'night' (blue moon + warm practicals)."""
    W = bpy.data.worlds.new("world"); bpy.context.scene.world = W; W.use_nodes = True
    bg = W.node_tree.nodes["Background"]
    sky = {"day": "#BFD8F2", "warm": "#DCE3F0", "night": "#2A3566"}[kind]
    bg.inputs[0].default_value = (*srgb(sky), 1)
    bg.inputs[1].default_value = {"day": 0.75, "warm": 0.6, "night": 0.35}[kind] * strength
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 30)); s = bpy.context.object
    s.data.energy = {"day": 3.5, "warm": 2.2, "night": 0.9}[kind] * strength
    s.data.angle = math.radians(14)
    s.data.color = srgb({"day": "#FFF4E2", "warm": "#FFE6C4", "night": "#9DB4FF"}[kind])
    s.rotation_euler = tuple(math.radians(a) for a in sun_dir)
    bpy.ops.object.light_add(type='AREA', location=(-8, -14, 12)); a = bpy.context.object
    a.data.energy = {"day": 1600, "warm": 1300, "night": 700}[kind] * strength
    a.data.size = 14; a.data.color = srgb("#FFFFFF" if kind != "night" else "#C9D6FF")
    a.rotation_euler = (math.radians(55), 0, math.radians(-30))
    return s, a


def point_light(loc, col="#FFC977", power=300, r=0.5):
    bpy.ops.object.light_add(type='POINT', location=loc); p = bpy.context.object
    p.data.energy = power; p.data.color = srgb(col); p.data.shadow_soft_size = r
    return p


class Stage:
    """Timeline + camera for a clip. Created by render3d.py."""

    def __init__(self, timeline):
        self.tl = timeline
        self.scenes = timeline["scenes"]
        self.total = timeline["total"]
        self.words = [w for s in self.scenes for w in s["words"]]
        sc = bpy.context.scene
        cd = bpy.data.cameras.new("cam"); self.camera = bpy.data.objects.new("cam", cd)
        sc.collection.objects.link(self.camera); sc.camera = self.camera
        cd.lens = 35; cd.clip_end = 500
        self.data = {}          # free storage for build() -> frame()

    # -- time helpers --
    def beat(self, t):
        """(index, beat_id, local_t, duration) of the beat playing at t."""
        for i, s in enumerate(self.scenes):
            if s["start"] <= t < s["end"]:
                return i, s["beat"], t - s["start"], s["end"] - s["start"]
        s = self.scenes[-1]
        return len(self.scenes) - 1, s["beat"], t - s["start"], s["end"] - s["start"]

    def span(self, beat_id):
        for s in self.scenes:
            if s["beat"] == beat_id: return s["start"], s["end"]
        raise KeyError(beat_id)

    def wt(self, word, nth=1, beat=None):
        """Start time of the nth occurrence of a spoken word (optionally inside one beat)."""
        k = 0
        for s in self.scenes:
            if beat and s["beat"] != beat: continue
            for w in s["words"]:
                if w["w"].strip(",.?!:;\"'").lower() == word.lower():
                    k += 1
                    if k == nth: return w["s"]
        raise KeyError(f"word {word!r} #{nth}")

    # -- camera --
    def cam(self, pos, target, lens=35, roll=0.0, shake=0.0, t=0.0):
        pos = Vector(pos)
        if shake:
            pos += Vector((wobble(t, 1.3, shake, 1), wobble(t, 1.1, shake * 0.5, 2), wobble(t, 1.7, shake, 3)))
        d = Vector(target) - pos
        q = d.to_track_quat('-Z', 'Y')
        self.camera.location = pos
        self.camera.rotation_euler = q.to_euler()
        self.camera.rotation_euler.rotate_axis('Z', math.radians(roll))
        self.camera.data.lens = lens


def setup_render(quality="final", res=50, samples=None, fps=12):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = res
    sc.render.fps = fps
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples or (10 if quality == "final" else 4)
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.06
    sc.cycles.light_sampling_threshold = 0.02
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1
    sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 4
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'


# ----------------------------------------------------------------------------- more generic props (20 Nov 2026)
def area_light(loc, target, power=800, size=6, col="#FFFFFF"):
    """Soft area light at loc aimed at target."""
    bpy.ops.object.light_add(type='AREA', location=loc); a = bpy.context.object
    a.data.energy = power; a.data.size = size; a.data.color = srgb(col)
    d = Vector(target) - Vector(loc)
    a.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return a


class Wishbone:
    """A generic wishbone (a V with a knob at the bottom) that can snap: big piece = knob + one arm (+stub), small = the other arm.
    Local frame: V in the x/z plane, knob at origin, tips at (+-0.5, 0, 1.0). Use .between(pA, pB) to hang it between two hands."""

    def __init__(self, loc=(0, 0, 0), s=1.0, m="#F1E1BE", parent=None, name="wishbone"):
        self.s = s
        self.root = empty(loc, parent, name)
        r = 0.075
        a1 = cyl(r, 1.12, (-0.25, 0, 0.5), m, 12, 0.0, rot=(0, -math.atan2(0.5, 1.0), 0), parent=self.root)
        kn = ball(0.16, (0, 0, -0.02), m, sx=1.3, sy=0.8, sz=0.9, parent=self.root)
        stub = cyl(r, 0.32, (0.07, 0, 0.14), m, 12, 0.0, rot=(0, math.atan2(0.5, 1.0), 0), parent=self.root)
        self.big = join([kn, a1, stub], name + "_big")
        # small piece pivots at the break point (on the right arm, 28% up)
        self.brk = empty((0.14, 0, 0.28), self.root, name + "_brk")
        self.small = cyl(r, 0.81, (0.18, 0, 0.36), m, 12, 0.0, rot=(0, math.atan2(0.5, 1.0), 0), parent=self.brk, name=name + "_small")
        for t in (-1, 1):
            ball(r * 1.25, (t * 0.5 - 0.14 * (t > 0), 0, 1.0 - 0.28 * (t > 0)), m, parent=self.brk if t > 0 else self.big)
        self.root.scale = (s, s, s)

    def snap(self, u, spin=1.0):
        """u = 0 whole, 0..1 bending (crack), >1 broken: small piece flies off along +x/up."""
        if u <= 1:
            self.brk.location = (0.14, 0, 0.28); self.brk.rotation_euler = (0, math.radians(-14 * u), 0)
        else:
            k = min(u - 1, 1.5)
            self.brk.location = (0.14 + 0.5 * k, 0, 0.28 + 0.25 * k - 0.3 * k * k)
            self.brk.rotation_euler = (0, math.radians(-14 - 70 * k * spin), math.radians(20 * k))

    def between(self, pA, pB, up=(0, 0, 1), lift=0.0):
        """Place so the left tip is at pA and the right tip at pB (scales to fit), V opening 'up'."""
        pA, pB = Vector(pA), Vector(pB)
        x = (pB - pA); L = max(0.2, x.length); x.normalize()
        z = Vector(up); z = (z - x * z.dot(x)).normalized(); y = z.cross(x)
        R = Matrix((x, y, z)).transposed()
        self.root.rotation_mode = 'QUATERNION'; self.root.rotation_quaternion = R.to_quaternion()
        sc = L / 1.0
        self.root.scale = (sc, sc, sc)
        self.root.location = (pA + pB) / 2 - R @ Vector((0, 0, 1.0 * sc)) + Vector((0, 0, lift))
        return self


def stick(length, r, m, loc=(0, 0, 0), axis="x", parent=None, name="stick", verts=12):
    """A rod (breadstick, celery, pretzel rod) along an axis, centred at loc."""
    rot = {"x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0), "z": (0, 0, 0)}[axis]
    return cyl(r, length, loc, m, verts, 0.02, rot=rot, parent=parent, name=name)


def fork(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), m="#D8DCE3"):
    """A fork along local -z (handle at origin, prongs at -z)."""
    p = empty(loc, parent, "fork"); p.rotation_euler = Euler(rot)
    parts = [box((0.1, 0.06, 1.0), (0, 0, -0.5), m, 0.01, parent=p),
             box((0.42, 0.06, 0.12), (0, 0, -1.05), m, 0.01, parent=p)]
    for x in (-0.16, 0, 0.16):
        parts.append(box((0.05, 0.05, 0.38), (x, 0, -1.28), m, 0.0, parent=p))
    join(parts, "fork_mesh")
    return p


def bowl(loc, r=1.0, h=0.7, m="#5A8BD6", fill="#F6EBD0", parent=None):
    """Bowl with a dome of food (mashed potatoes by default). Returns (pivot, food)."""
    p = empty(loc, parent, "bowl")
    cyl(r, h, (0, 0, h / 2), m, 32, 0.08, parent=p)
    cyl(r * 0.6, 0.12, (0, 0, 0.06), m, 24, 0.03, parent=p)
    food = ball(r * 0.92, (0, 0, h), fill, sz=0.45, parent=p)
    return p, food


def candle(loc, h=1.6, m="#FFF4DA", parent=None):
    """Returns (pivot, wax, flame). Burn down: wax.scale.z = h2; flame.location.z = h2 + 0.48."""
    p = empty(loc, parent, "candle")
    cyl(0.32, 0.18, (0, 0, 0.09), "#C9A227", 16, 0.03, parent=p)
    wax = cyl(0.17, 1.0, (0, 0, 0.18), m, 16, 0.0, parent=p)
    wax.data.transform(Matrix.Translation((0, 0, 0.5)))      # origin at the bottom: wax.scale.z = height
    wax.scale = (1, 1, h)
    flame = ball(0.11, (0, 0, h + 0.48), mat("#FFB347", 0.3, emit=6.0), sz=1.7, parent=p)
    return p, wax, flame


def pumpkin(loc, s=1.0, m="#E8761E", parent=None):
    p = empty(loc, parent, "pumpkin")
    ball(0.8 * s, (0, 0, 0.55 * s), m, sz=0.72, parent=p)
    cyl(0.1 * s, 0.35 * s, (0, 0, 1.15 * s), "#5C7A2E", 8, 0.02, parent=p)
    return p


class WallClock:
    """Round wall clock facing -y. set(hours) moves both hands (e.g. 7.0, 8.25)."""

    def __init__(self, loc, r=1.1, rim="#6B3A1E", face="#FFF8EA"):
        self.root = empty(loc, name="clock")
        cyl(r, 0.25, (0, 0, 0), face, 40, 0.03, rot=(math.pi / 2, 0, 0), parent=self.root)
        torus(r, 0.12, (0, -0.1, 0), rim, rot=(math.pi / 2, 0, 0), parent=self.root)
        ticks = []
        for i in range(12):
            a = i * math.pi / 6
            ticks.append(box((0.08, 0.04, 0.2 if i % 3 else 0.32), (math.sin(a) * r * 0.8, -0.14, math.cos(a) * r * 0.8), "#333333", 0.0,
                             rot=(0, a, 0), parent=self.root))
        join(ticks, "clock_ticks")
        self.hh = empty((0, -0.17, 0), self.root, "clock_h"); self.mh = empty((0, -0.2, 0), self.root, "clock_m")
        box((0.12, 0.04, r * 0.5), (0, 0, r * 0.22), "#222222", 0.0, parent=self.hh)
        box((0.08, 0.04, r * 0.75), (0, 0, r * 0.34), "#C0392B", 0.0, parent=self.mh)
        ball(0.09, (0, -0.22, 0), "#222222", parent=self.root)

    def set(self, hours):
        self.hh.rotation_euler = (0, math.radians((hours % 12) * 30), 0)
        self.mh.rotation_euler = (0, math.radians((hours % 1) * 360), 0)


class Dog:
    """Small blocky dog (generic). Faces -y at yaw 0. Origin between the feet."""

    def __init__(self, name="dog", fur="#C8913F", dark="#8A5A2B", collar="#D8262A", scale=1.0):
        self.root = empty((0, 0, 0), name=name); self.root.scale = (scale,) * 3
        self.body = empty((0, 0, 1.0), self.root, name + "_body")
        box((1.3, 2.4, 1.1), (0, 0, 0.45), fur, 0.18, parent=self.body)
        self.legs = []
        for sx in (-0.42, 0.42):
            for sy in (-0.85, 0.85):
                lp = empty((sx, sy, 0.2), self.body, name + "_lp")
                box((0.42, 0.42, 1.2), (0, 0, -0.6), fur, 0.08, parent=lp); self.legs.append(lp)
        self.neck = empty((0, -1.05, 1.0), self.body, name + "_neck")
        box((1.36, 0.3, 0.3), (0, 0.2, -0.35), collar, 0.06, parent=self.neck)
        self.headpiv = empty((0, 0, 0), self.neck, name + "_head")
        box((1.15, 1.05, 1.0), (0, -0.35, 0.35), fur, 0.2, parent=self.headpiv)
        box((0.66, 0.6, 0.48), (0, -1.05, 0.12), "#E0B070", 0.12, parent=self.headpiv)
        box((0.3, 0.14, 0.2), (0, -1.36, 0.28), "#1E1A1A", 0.05, parent=self.headpiv)
        self.eyes = [box((0.17, 0.06, 0.22), (sx, -0.88, 0.5), "#1E1A1A", 0.03, parent=self.headpiv) for sx in (-0.27, 0.27)]
        self.ears = []
        for sx in (-1, 1):
            ep = empty((sx * 0.58, -0.3, 0.75), self.headpiv, name + "_ear")
            box((0.22, 0.55, 0.8), (sx * 0.06, 0, -0.38), dark, 0.08, parent=ep); self.ears.append(ep)
        self.tail = empty((0, 1.15, 0.8), self.body, name + "_tail")
        box((0.25, 0.25, 0.9), (0, 0, 0.42), fur, 0.06, parent=self.tail)
        self.mouth = box((0.4, 0.05, 0.08), (0, -1.36, -0.02), "#5A2020", 0.0, parent=self.headpiv)

    def at(self, x, y, yaw=0, z=0.0):
        self.root.location = (x, y, z); self.root.rotation_euler = (0, 0, math.radians(yaw)); return self

    def pose(self, head=(0, 0), tail=0, ears=0, eyes="open", sit=0.0, squash=1.0, mouth=0.0):
        """head=(yaw, pitch +down), tail wag deg, ears flap deg, eyes open|sleepy|shut|wide, sit 0..1, mouth 0..1 open."""
        r = math.radians
        self.headpiv.rotation_euler = (r(head[1]), 0, r(head[0]))
        self.tail.rotation_euler = (r(-35 + 0), r(tail), 0)
        for i, e in enumerate(self.ears): e.rotation_euler = (0, r(ears * (1 if i else -1)), 0)
        k = {"open": 1.0, "sleepy": 0.25, "shut": 0.1, "wide": 1.5}[eyes]
        for e in self.eyes: e.scale = (1.0 if eyes != "wide" else 1.3, 1, k)
        self.body.rotation_euler = (r(-25 * sit), 0, 0)
        self.body.location = (0, 0.25 * sit, 1.0 - 0.25 * sit)
        for i, lp in enumerate(self.legs):
            lp.rotation_euler = (r(25 * sit) if i % 2 else r(-60 * sit), 0, 0)
        self.body.scale = (1 / math.sqrt(squash), 1 / math.sqrt(squash), squash)
        self.mouth.scale = (1, 1, 1 + 4 * mouth)
        return self


# ----------------------------------------------------------------------------- food + party props (24 Nov 2026, burrito-folder)
def prism(pts, thick, loc=(0, 0, 0), m="#CCCCCC", parent=None, name="prism", z0=0.0):
    """Flat extruded polygon: pts = [(x, y), ...] (convex, counter-clockwise) from z0 to z0+thick."""
    n = len(pts)
    verts = [(x, y, z0) for x, y in pts] + [(x, y, z0 + thick) for x, y in pts]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc
    o.data.materials.append(mat(m) if isinstance(m, str) else m)
    if parent is not None: o.parent = parent
    return o


TORTILLA = "#EFD49B"
TOAST = "#B98040"


def capsule(L, r, loc=(0, 0, 0), m=TORTILLA, axis="x", parent=None, name="capsule", spots=TOAST, seed=0):
    """Rounded cylinder lying along `axis` (a burrito). Optional toasted spots. Returns one joined object."""
    parts = [cyl(r, L, (0, 0, 0), m, 24, 0.0, rot=(0, math.pi / 2, 0)),
             ball(r, (-L / 2, 0, 0), m, sx=0.55), ball(r, (L / 2, 0, 0), m, sx=0.55)]
    if spots:
        rs = random.Random(seed)
        for i in range(7):
            a = rs.uniform(-0.3, 2.4); x = rs.uniform(-L * 0.42, L * 0.42)
            parts.append(ball(r * 0.16, (x, -math.cos(a) * r * 0.97, math.sin(a) * r * 0.97), spots, sx=1.4, sy=0.35, sz=0.9,
                              rot=(a, 0, 0)))
    parts.append(box((L * 0.95, r * 0.08, r * 0.08), (0, -r * 0.55, r * 0.82), "#D9B576", 0.0, rot=(math.radians(-35), 0, 0)))  # seam
    o = join(parts, name)
    for p in o.data.polygons: p.use_smooth = True
    o.location = loc
    if axis == "y": o.rotation_euler = (0, 0, math.pi / 2)
    if parent is not None: o.parent = parent
    return o


class Tortilla:
    """A flat tortilla (radius r) lying on a surface, that folds into a burrito in 4 moves:
        tt.fold(b=0..1, l=0..1, r=0..1, t=0..1)   bottom (-y) up, left in, right in, top over (each 0 = flat, 1 = folded)
        tt.wrap(u)                                 u>0: hide the flaps and pop the finished burrito in (squash & stretch)
        tt.flap_tip(k)                             world position of a flap's outer edge ('b','l','r','t') – for hands
    Local frame: lies in x/y, top surface at z = th. Origin = centre, on the surface it lies on."""

    def __init__(self, loc=(0, 0, 0), r=1.0, th=0.06, m=TORTILLA, fill=True, name="tortilla", parent=None, yaw=0.0):
        self.r = r; self.th = th; self.a = 0.72 * r
        self.root = empty(loc, parent, name); self.root.rotation_euler = (0, 0, math.radians(yaw))
        a = self.a; h = math.sqrt(max(1e-6, r * r - a * a))
        circ = [(r * math.cos(2 * math.pi * i / 96), r * math.sin(2 * math.pi * i / 96)) for i in range(96)]
        cen = []
        for x, y in circ:
            q = (clamp(x, -a, a), clamp(y, -a, a))
            if not cen or (abs(q[0] - cen[-1][0]) > 1e-4 or abs(q[1] - cen[-1][1]) > 1e-4): cen.append(q)
        self.center = prism(cen, th, (0, 0, 0), m, self.root, name + "_c")
        spots = []
        rs = random.Random(len(name))
        for i in range(6):
            spots.append(ball(r * 0.09, (rs.uniform(-a, a) * 0.8, rs.uniform(-a, a) * 0.8, th), TOAST, sz=0.15, parent=self.root))
        join(spots, name + "_spots")
        self.piv = {}
        arc = lambda cond: [(x, y) for x, y in circ if cond(x, y)]
        specs = {"r": ((a, 0), lambda x, y: x > a, (1, 0)), "l": ((-a, 0), lambda x, y: x < -a, (-1, 0)),
                 "t": ((0, a), lambda x, y: y > a, (0, 1)), "b": ((0, -a), lambda x, y: y < -a, (0, -1))}
        for k, ((px, py), cond, (dx, dy)) in specs.items():
            p = empty((px, py, th), self.root, name + "_p" + k)
            pts = arc(cond)
            if k in "rl":
                pts = [(px, -h)] + sorted(pts, key=lambda q: q[1] * (1 if k == "r" else -1)) + [(px, h)]
                if k == "l": pts = [(px, h)] + sorted(arc(cond), key=lambda q: -q[1]) + [(px, -h)]
            else:
                pts = [(h, py)] + sorted(pts, key=lambda q: -q[0]) + [(-h, py)] if k == "t" else \
                      [(-h, py)] + sorted(pts, key=lambda q: q[0]) + [(h, py)]
            prism([(x - px, y - py) for x, y in pts], th, (0, 0, 0), m, p, name + "_f" + k, z0=-th)
            self.piv[k] = p
        self.fillobj = None
        if fill:
            fl = [ball(a * 0.42, (0, 0.05 * a, th), "#F4EEDC", sx=1.55, sy=0.62, sz=0.42),      # rice
                  ball(a * 0.3, (0.05 * a, -0.2 * a, th + 0.04 * a), "#7A4126", sx=1.7, sy=0.55, sz=0.5)]   # beans
            for i, c in enumerate(("#7CC453", "#D9452B", "#7CC453", "#F2C94C")):
                fl.append(ball(a * 0.09, ((i - 1.5) * 0.32 * a, 0.18 * a * (1 if i % 2 else -1), th + 0.16 * a), c, sz=0.5))
            self.fillobj = join(fl, name + "_fill"); self.fillobj.parent = self.root
        self.burrito = capsule(2 * a * 0.95, a * 0.42, (0, 0, a * 0.42), parent=self.root, name=name + "_burrito", seed=len(name))
        self.u = dict(b=0, l=0, r=0, t=0)
        self.fold(); self.wrap(0)

    def _ang(self, k, u):
        return math.radians(178 * clamp(u))

    def fold(self, b=0.0, l=0.0, r=0.0, t=0.0):
        self.u = dict(b=b, l=l, r=r, t=t)
        A = self._ang
        for k, base in (("l", 1.0), ("r", 1.0), ("t", 2.0)):      # folded flaps stack on top of each other
            self.piv[k].location.z = self.th + base * self.th * clamp(self.u[k] * 3)
        self.piv["r"].rotation_euler = (0, -A("r", r), 0)
        self.piv["l"].rotation_euler = (0, A("l", l), 0)
        self.piv["t"].rotation_euler = (A("t", t), 0, 0)
        self.piv["b"].rotation_euler = (-A("b", b), 0, 0)
        return self

    def wrap(self, u):
        on = u > 0
        for o in [self.center] + list(self.piv.values()) + [x for x in self.root.children if x.name.endswith("_spots")]:
            show(o, not on)
        if self.fillobj: show(self.fillobj, not on)
        show(self.burrito, on)
        s = pop(u / 0.6) if on else 1.0
        self.burrito.scale = (s, 1 / max(0.3, math.sqrt(s)), 1 / max(0.3, math.sqrt(s)))
        return self

    def flap_tip(self, k, along=1.0):
        """World position of flap k's outer edge (along = 0 hinge .. 1 edge)."""
        d = {"r": (1, 0), "l": (-1, 0), "t": (0, 1), "b": (0, -1)}[k]
        L = (self.r - self.a) * along
        p = self.piv[k]
        m = self.root.matrix_basis @ p.matrix_basis
        if self.root.parent is not None: m = self.root.parent.matrix_world @ m
        return m @ Vector((d[0] * L, d[1] * L, 0))

    def at(self, x, y, z, yaw=None, s=None):
        self.root.location = (x, y, z)
        if yaw is not None: self.root.rotation_euler = (0, 0, math.radians(yaw))
        if s is not None: self.root.scale = (s, s, s)
        return self


def tortilla_disc(loc=(0, 0, 0), r=0.9, th=0.07, parent=None, name="tdisc"):
    """A simple single tortilla (one object) – for stacks and flying frisbees."""
    o = cyl(r, th, loc, TORTILLA, 32, 0.02, parent=parent, name=name)
    return o


def folding_table(loc=(0, 0, 0), w=4.6, d=2.2, h=2.6, top="#DADDE2", legs="#7D838C", name="ftable"):
    """Generic folding table (one mesh) on a pivot: returns (pivot, top_z). Tumble it by moving/rotating the pivot."""
    p = empty(loc, name=name)
    parts = [box((w, d, 0.16), (0, 0, h), top, 0.04)]
    for sx in (-1, 1):
        for a in (-1, 1):
            parts.append(box((0.12, 0.12, h * 1.04), (sx * (w / 2 - 0.5), a * d * 0.18, h / 2), legs, 0.0, rot=(a * 0.22, 0, 0)))
        parts.append(box((0.1, d * 0.7, 0.1), (sx * (w / 2 - 0.5), 0, h * 0.35), legs, 0.0))
    o = join(parts, name + "_mesh"); o.parent = p; o.location = (0, 0, 0)
    return p, h + 0.08


def potted_plant(loc, s=1.0, pot="#C8653A", leaf="#4F9A3A", parent=None, name="plant"):
    """Pot + a leaning bush. Returns (root, lean_pivot): lean_pivot.rotation_euler bends the plant (wind)."""
    p = empty(loc, parent, name)
    cyl(0.55 * s, 0.9 * s, (0, 0, 0.45 * s), pot, 20, 0.04, parent=p)
    cyl(0.62 * s, 0.16 * s, (0, 0, 0.85 * s), pot, 20, 0.03, parent=p)
    lp = empty((0, 0, 0.9 * s), p, name + "_lean")
    parts = [cyl(0.07 * s, 1.0 * s, (0, 0, 0.5 * s), "#3F6E2A", 8, 0.0)]
    for (x, y, z, r) in ((0, 0, 1.25, 0.55), (-0.35, 0.1, 0.95, 0.4), (0.35, -0.1, 1.0, 0.42), (0.05, 0.05, 1.7, 0.38)):
        parts.append(ball(r * s, (x * s, y * s, z * s), leaf, sz=0.85))
    o = join(parts, name + "_bush"); o.parent = lp
    return p, lp


def speaker(loc, s=1.0, yaw=0, m="#26262C"):
    """Generic party speaker (no logo). Returns (pivot, [cones]) – scale the cones for a pump effect."""
    p = empty(loc, name="speaker"); p.rotation_euler = (0, 0, math.radians(yaw))
    box((1.8 * s, 1.5 * s, 3.4 * s), (0, 0, 1.7 * s), m, 0.1, parent=p)
    cones = []
    for z, r in ((2.55, 0.55), (1.05, 0.7)):
        c = cyl(r * s, 0.12 * s, (0, -0.76 * s, z * s), "#4A4A55", 24, 0.03, rot=(math.pi / 2, 0, 0), parent=p)
        torus(r * s, 0.07 * s, (0, -0.8 * s, z * s), mat("#39FF88", 0.3, emit=2.5), rot=(math.pi / 2, 0, 0), parent=p)
        cones.append(c)
    return p, cones


def light_strand(p0, p1, n=12, sag=0.8, cols=("#FFD34A", "#FF6B6B", "#6BD1FF", "#9BE36B"), r=0.17, emit=3.0, wire="#2A2A2A", name="strand"):
    """string_lights() + a wire, joined into one object (cheap)."""
    a, b = Vector(p0), Vector(p1)
    parts = []
    pts = []
    for i in range(n + 1):
        u = i / n
        q = a.lerp(b, u); q.z -= sag * math.sin(math.pi * u); pts.append(q)
        parts.append(ball(r, q - Vector((0, 0, r * 0.9)), mat(cols[i % len(cols)], 0.3, emit=emit)))
    for q0, q1 in zip(pts, pts[1:]):
        w = cyl(1, 1, (0, 0, 0), wire, 6, 0.0); place_between(w, q0, q1, 0.03)
        parts.append(w)
    return join(parts, name)


class ConfettiRain:
    """Endless falling confetti in a box volume, as ONE mesh that slides down and wraps seamlessly (tiled twice).
        rain = ConfettiRain(center, size=(w, d, h), n=80);  rain.at(t, speed=1.5)"""

    def __init__(self, center, size=(20, 10, 12), n=80, seed=3, cols=("#FF5A5A", "#FFD34A", "#5AC8FF", "#7CE07C", "#C77DFF"), bit=(0.22, 0.05, 0.3), name="rain"):
        rs = random.Random(seed)
        w, d, h = size; self.h = h
        self.root = empty(center, name=name)
        parts = []
        for i in range(n):
            x, y, z = rs.uniform(-w / 2, w / 2), rs.uniform(-d / 2, d / 2), rs.uniform(0, h)
            for k in (0, 1):
                parts.append(box(bit, (x, y, z + k * h), cols[i % len(cols)], 0.0, rot=(rs.uniform(0, 3), rs.uniform(0, 3), rs.uniform(0, 3))))
        self.mesh = join(parts, name + "_mesh"); self.mesh.parent = self.root
        self.base = Vector(center)

    def at(self, t, speed=1.5, center=None):
        if center is not None: self.base = Vector(center)
        self.root.location = self.base - Vector((0, 0, (t * speed) % self.h))
        self.root.rotation_euler = (0, 0, 0.15 * math.sin(t * 0.7))
        return self


class WindFX:
    """Speed lines + flying bits parented to the camera (screen-space wind). wind.at(t, amount, dir=+1 (to the right) / -1)."""

    def __init__(self, camera, n=16, bits=12, seed=5, col="#FFFFFF"):
        rs = random.Random(seed)
        self.root = empty((0, 0, 0), camera, "windfx")
        self.lines = []
        m = mat(col, 0.3, emit=2.2)
        for i in range(n):
            z = -rs.uniform(3.0, 6.0)
            o = box((1.0, 0.025, 0.025), (0, 0, 0), m, 0.0, parent=self.root, name="wline")
            self.lines.append((o, rs.uniform(0, 1), rs.uniform(-1.0, 1.0), z, rs.uniform(0.8, 2.2), rs.uniform(0.7, 1.3)))
        self.bits = []
        cols = ("#FFFFFF", "#EFD49B", "#7CC453", "#F4F1E6")
        for i in range(bits):
            o = box((0.09, 0.09, 0.02), (0, 0, 0), cols[i % 4], 0.0, parent=self.root, name="wbit")
            self.bits.append((o, rs.uniform(0, 1), rs.uniform(-1.1, 1.1), -rs.uniform(2.5, 5.0), rs.uniform(0.6, 1.4)))
        show(self.root, False)

    def at(self, t, amount=1.0, d=1, tilt=0.12):
        on = amount > 0.01
        show(self.root, on)
        if not on: return self
        for o, ph, y, z, L, sp in self.lines:
            span = -z * 1.3
            u = (ph + t * 2.2 * sp * (0.5 + amount)) % 1.0
            o.location = (d * (u - 0.5) * 2 * span, y * -z * 0.9 + tilt * (u - 0.5) * span, z)
            o.scale = (L * amount * (-z) * 0.35, 1, 1)
        for o, ph, y, z, sp in self.bits:
            span = -z * 1.2
            u = (ph + t * 1.6 * sp) % 1.0
            o.location = (d * (u - 0.5) * 2 * span, y * -z * 0.8 + 0.3 * math.sin(t * 9 + ph * 6), z)
            o.rotation_euler = (t * 11 + ph * 5, t * 7, ph * 3)
        return self


def house_lite(loc, w=10, h=8, wall="#F2E3C6", roof="#C0463A", door="#7A4A2A", yaw=0, win="#FFE9A8", win_emit=0.9, name="house"):
    """house() joined into one mesh (cheap backdrop)."""
    p = house(loc, w, h, wall, roof, door, yaw)
    kids = list(p.children)
    for k in kids:
        if k.data.materials and k.data.materials[0].name.startswith("m") and k.location.z > h * 0.4 and abs(k.location.y + 4.05) < 0.01:
            k.data.materials[0] = mat(win, 0.3, emit=win_emit)
    o = join(kids, name); o.parent = p
    return p


# ----------------------------------------------------------------------------- weather + first-flake props (3 Dec 2026)
def _streaks_mesh(name, items, m):
    """items: [(x, y, z, length, width, dx)] thin vertical-ish streak prisms -> one mesh."""
    verts, faces = [], []
    for (x, y, z, L, w, dx) in items:
        b = len(verts); h = w / 2
        for (zz, ox) in ((z, 0.0), (z + L, dx)):
            verts += [(x - h + ox, y - h, zz), (x + h + ox, y - h, zz), (x + h + ox, y + h, zz), (x - h + ox, y + h, zz)]
        faces += [(b, b + 1, b + 2, b + 3), (b + 4, b + 7, b + 6, b + 5)]
        for i in range(4):
            j = (i + 1) % 4
            faces.append((b + i, b + j, b + 4 + j, b + 4 + i))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


class RainFX:
    """Falling rain as thin streaks: two layers (light / heavy), each ONE mesh tiled twice in z that slides down and wraps.
        rain = RainFX(size=(26, 30, 18));  rain.at(t, center, yaw_deg, amount)   # amount 0 off, <=0.5 light, >0.5 heavy
    Put `center` ~12-15 units in front of the camera and yaw = the camera's yaw so the volume stays in view."""

    def __init__(self, size=(26, 30, 18), n=(170, 260), seed=11, col="#D6E2F0", speed=26.0, name="rainfx"):
        rs = random.Random(seed)
        w, d, h = size; self.h = h; self.speed = speed
        self.root = empty((0, 0, -200), name=name)
        m = mat(col, 0.15, emit=0.55, alpha=0.75)
        self.layers = []
        for li, cnt in enumerate(n):
            items = []
            for i in range(cnt):
                x, y, z = rs.uniform(-w / 2, w / 2), rs.uniform(-d / 2, d / 2), rs.uniform(0, h)
                L = rs.uniform(0.7, 1.25); wd = rs.uniform(0.03, 0.05)
                for k in (0, 1):
                    items.append((x, y, z + k * h, L, wd, 0.12 * L))
            o = _streaks_mesh(f"{name}_{li}", items, m); o.parent = self.root
            self.layers.append(o)
        self.on(False)

    def on(self, v, amount=1.0):
        self.layers[0].hide_render = not v
        self.layers[1].hide_render = not (v and amount > 0.5)

    def at(self, t, center, yaw=0.0, amount=1.0):
        if amount <= 0.01: self.on(False); return self
        self.on(True, amount)
        self.root.location = Vector(center) - Vector((0, 0, (t * self.speed) % self.h))
        self.root.rotation_euler = (0, 0, math.radians(yaw))
        return self


class SnowFX:
    """Falling snowflakes (small flat 6-point stars + dots), two layers (light / heavy), one mesh each, tiled twice.
        snow = SnowFX();  snow.at(t, center, yaw_deg, amount, speed)"""

    def __init__(self, size=(28, 30, 18), n=(110, 260), seed=7, col="#FFFFFF", name="snowfx", flake=(0.07, 0.15)):
        rs = random.Random(seed)
        w, d, h = size; self.h = h
        self.root = empty((0, 0, -200), name=name)
        m = mat(col, 0.5, emit=0.6)
        self.layers = []
        for li, cnt in enumerate(n):
            verts, faces = [], []
            for i in range(cnt):
                x, y, z = rs.uniform(-w / 2, w / 2), rs.uniform(-d / 2, d / 2), rs.uniform(0, h)
                s = rs.uniform(*flake); a0 = rs.uniform(0, 3.14); tilt = rs.uniform(-0.6, 0.6)
                for k in (0, 1):
                    b = len(verts)
                    verts.append((x, y, z + k * h))
                    for j in range(12):            # flat 6-point star in a slightly tilted plane
                        a = a0 + j * math.pi / 6; r = s if j % 2 == 0 else s * 0.45
                        verts.append((x + r * math.cos(a), y + r * math.sin(a) * tilt, z + k * h + r * math.sin(a)))
                    for j in range(12):
                        faces.append((b, b + 1 + j, b + 1 + (j + 1) % 12))
            me = bpy.data.meshes.new(f"{name}_{li}"); me.from_pydata(verts, [], faces); me.update()
            o = bpy.data.objects.new(f"{name}_{li}", me); bpy.context.collection.objects.link(o)
            o.data.materials.append(m); o.parent = self.root
            self.layers.append(o)
        self.on(False)

    def on(self, v, amount=1.0):
        self.layers[0].hide_render = not v
        self.layers[1].hide_render = not (v and amount > 0.5)

    def at(self, t, center, yaw=0.0, amount=1.0, speed=1.3):
        if amount <= 0.01: self.on(False); return self
        self.on(True, amount)
        self.root.location = Vector(center) - Vector((0.4 * math.sin(t * 0.7), 0, (t * speed) % self.h))
        self.root.rotation_euler = (0, 0, math.radians(yaw) + 0.05 * math.sin(t * 0.5))
        return self


def _flat_parts(pieces, th, m, name):
    """pieces: list of convex 2D polygons [(x, z), ...] in the x/z plane -> one flat mesh of thickness th (along y)."""
    verts, faces = [], []
    for pts in pieces:
        n = len(pts); b = len(verts)
        verts += [(x, -th / 2, z) for x, z in pts] + [(x, th / 2, z) for x, z in pts]
        faces.append(tuple(b + i for i in range(n)))
        faces.append(tuple(b + n + i for i in range(n - 1, -1, -1)))
        for i in range(n):
            j = (i + 1) % n
            faces.append((b + i, b + n + i, b + n + j, b + j))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat(m) if isinstance(m, str) else m)
    return o


def _rect(cx, cz, L, w, ang):
    """Rectangle along direction ang (radians) from its start point (cx, cz), length L, width w."""
    dx, dz = math.cos(ang), math.sin(ang); nx, nz = -dz * w / 2, dx * w / 2
    return [(cx + nx, cz + nz), (cx - nx, cz - nz), (cx - nx + dx * L, cz - nz + dz * L), (cx + nx + dx * L, cz + nz + dz * L)]


def snowflake_hero(r=1.0, m=None, name="heroflake"):
    """A big, clearly SIX-POINTED crystal snowflake (flat, faces -y): 6 arms, 2 pairs of side branches each, a hexagon core.
    Readable on a phone. Origin = centre."""
    m = m or mat("#EAF6FF", 0.2, emit=1.6)
    P = [[(0.22 * r * math.cos(a), 0.22 * r * math.sin(a)) for a in [k * math.pi / 3 for k in range(6)]]]
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6
        P.append(_rect(0, 0, r, 0.11 * r, a))
        tip = (r * math.cos(a), r * math.sin(a))
        P.append([(tip[0] + 0.12 * r * math.cos(a), tip[1] + 0.12 * r * math.sin(a)),
                  (tip[0] + 0.07 * r * math.cos(a + 2.1), tip[1] + 0.07 * r * math.sin(a + 2.1)),
                  (tip[0] + 0.07 * r * math.cos(a - 2.1), tip[1] + 0.07 * r * math.sin(a - 2.1))])
        for u, L in ((0.42, 0.34), (0.7, 0.22)):
            bx_, bz = u * r * math.cos(a), u * r * math.sin(a)
            for s in (-1, 1):
                P.append(_rect(bx_, bz, L * r, 0.08 * r, a + s * math.radians(55)))
    return _flat_parts(P, 0.06 * r, m, name)


def paper_flake(r=1.0, m="#FBFBF7", crease="#C9CDD6", name="paperflake"):
    """A folded-and-cut PAPER snowflake (matte white, lacy hexagon with cut-outs, fold creases) - clearly not a real flake.
    Flat, faces -y. Origin = centre."""
    P = []
    for k in range(6):
        a0, a1 = k * math.pi / 3, (k + 1) * math.pi / 3
        am = (a0 + a1) / 2
        # outer rim piece (trapezoid between two corners), inner ring piece, spoke along the fold line
        P.append([(r * math.cos(a0), r * math.sin(a0)), (0.8 * r * math.cos(a0), 0.8 * r * math.sin(a0)),
                  (0.8 * r * math.cos(a1), 0.8 * r * math.sin(a1)), (r * math.cos(a1), r * math.sin(a1))])
        P.append([(0.5 * r * math.cos(a0), 0.5 * r * math.sin(a0)), (0.36 * r * math.cos(a0), 0.36 * r * math.sin(a0)),
                  (0.36 * r * math.cos(a1), 0.36 * r * math.sin(a1)), (0.5 * r * math.cos(a1), 0.5 * r * math.sin(a1))])
        P.append(_rect(0, 0, 0.82 * r, 0.12 * r, a0))
        P.append(_rect(0.48 * r * math.cos(am), 0.48 * r * math.sin(am), 0.33 * r, 0.1 * r, am))
    P.append([(0.16 * r * math.cos(k * math.pi / 3), 0.16 * r * math.sin(k * math.pi / 3)) for k in range(6)])
    o = _flat_parts(P, 0.035 * r, m, name)
    cr = [box((1.9 * r, 0.01, 0.02 * r), (0, -0.025 * r, 0), crease, 0.0, rot=(0, -k * math.pi / 3, 0)) for k in range(3)]
    c = join(cr, name + "_crease"); c.parent = o
    return o


def umbrella(col="#FFD21F", r=1.7, pole=2.6, handle="#6B4A2A", name="umbrella"):
    """Open umbrella. Pivot at the handle bottom, shaft along +z, canopy (8 panels) on top. Returns the pivot."""
    p = empty((0, 0, 0), name=name)
    parts = [cyl(0.05, pole, (0, 0, pole / 2), "#3A3A3A", 8, 0.0),
             cone(r, 0.05, 0.75, (0, 0, pole + 0.1), col, verts=8),
             ball(0.09, (0, 0, pole + 0.5), "#3A3A3A")]
    for k in range(8):
        a = k * math.pi / 4
        parts.append(ball(0.06, (r * math.cos(a), r * math.sin(a), pole - 0.27), "#3A3A3A"))
    parts.append(box((0.14, 0.14, 0.45), (0, 0, 0.0), handle, 0.05))
    parts.append(box((0.14, 0.14, 0.4), (0.18, 0, -0.2), handle, 0.05, rot=(0, 0.9, 0)))
    o = join(parts, name + "_mesh"); o.parent = p
    return p


def butterfly_net(L=3.2, r=0.55, depth=1.1, pole="#C98A4A", rim="#2E7DD1", bag="#F4F6FA", name="net"):
    """Butterfly net. Pivot at the handle end, pole along +z, hoop at the top facing +y... returns (pivot, hoop) –
    rotate hoop (rotation_euler.x) to make the bag droop."""
    p = empty((0, 0, 0), name=name)
    cyl(0.06, L, (0, 0, L / 2), pole, 10, 0.01, parent=p)
    hoop = empty((0, 0, L), p, name + "_hoop")
    torus(r, 0.05, (0, 0, r), rim, rot=(math.pi / 2, 0, 0), parent=hoop, seg=24, mseg=6)
    cone(r * 0.96, 0.12, depth, (0, depth / 2 + 0.02, r), mat(bag, 0.6, alpha=0.8), verts=16, rot=(-math.pi / 2, 0, 0), parent=hoop)
    return p, hoop


def cereal_bowl(loc=(0, 0, 0), r=0.8, col="#FFFFFF", parent=None, name="cbowl", seed=1):
    """Bowl of plain cereal (milk + little rings). Returns the pivot."""
    p = empty(loc, parent, name)
    parts = [cyl(r, 0.55, (0, 0, 0.275), col, 28, 0.06), cyl(r * 0.55, 0.1, (0, 0, 0.05), col, 20, 0.02),
             cyl(r * 0.92, 0.04, (0, 0, 0.5), "#FBF8F0", 28, 0.0)]
    rs = random.Random(seed)
    for i in range(14):
        a = rs.uniform(0, 6.28); d = rs.uniform(0, r * 0.72)
        parts.append(torus(0.11, 0.045, (d * math.cos(a), d * math.sin(a), 0.55), ("#E8A23A", "#F2C25A", "#D9822B")[i % 3],
                           rot=(rs.uniform(-0.5, 0.5), rs.uniform(-0.5, 0.5), 0), seg=10, mseg=5))
    o = join(parts, name + "_mesh"); o.parent = p
    return p


def cereal_box(loc=(0, 0, 0), size=(1.3, 0.55, 1.9), parent=None, name="cbox"):
    """Plain WHITE cereal box (no brand, no text) with a drawn bowl on the front (-y). Returns the pivot."""
    w, d, h = size
    p = empty(loc, parent, name)
    parts = [box((w, d, h), (0, 0, h / 2), "#F6F6F2", 0.03),
             box((w * 0.7, 0.02, h * 0.18), (0, -d / 2 - 0.01, h * 0.32), "#3F7FD6", 0.02),
             box((w * 0.5, 0.02, h * 0.08), (0, -d / 2 - 0.01, h * 0.21), "#3F7FD6", 0.01)]
    for i, x in enumerate((-0.3, -0.1, 0.1, 0.3)):
        parts.append(torus(0.07 * w / 1.3, 0.025, (x * w, -d / 2 - 0.03, h * 0.45 + 0.04 * (i % 2)), "#E8A23A", rot=(math.pi / 2, 0, 0), seg=10, mseg=5))
    o = join(parts, name + "_mesh"); o.parent = p
    return p
