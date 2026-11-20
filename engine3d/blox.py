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
EXPRESSIONS = ("neutral", "happy", "grin", "sad", "angry", "determined", "shocked", "smug", "worried", "sleepy", "talk", "cry", "love")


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
        elif kind == "logo_free_star":   # simple generic shirt badge
            ball(0.22, (0.45, -0.52, 1.5), col, sy=0.3, parent=self.hip)

    # -- control --
    def face(self, expr):
        if expr not in EXPRESSIONS: expr = "neutral"
        m = head_mat(self.skin, expr)
        if self.head.data.materials: self.head.data.materials[0] = m
        else: self.head.data.materials.append(m)
        return self

    def at(self, x, y, yaw=None, z=0.0):
        self.root.location = (x, y, z)
        if yaw is not None: self.root.rotation_euler = (0, 0, math.radians(yaw))
        return self

    def pose(self, armL=(0, 0), armR=(0, 0), legL=0, legR=0, head=(0, 0, 0), lean=0, twist=0, bob=0.0, squash=1.0):
        """armX=(forward deg, sideways deg), legX = forward deg, head=(yaw, pitch(+down), roll)."""
        r = math.radians
        self.shL.rotation_euler = (r(armL[0]), r(-armL[1]), 0)
        self.shR.rotation_euler = (r(armR[0]), r(armR[1]), 0)
        self.lgL.rotation_euler = (r(legL), 0, 0)
        self.lgR.rotation_euler = (r(legR), 0, 0)
        self.headpiv.rotation_euler = (r(-head[1]), r(head[2]), r(head[0]))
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


def chair(loc, yaw=0, m="#8A5A34"):
    p = empty(loc, name="chair"); p.rotation_euler = (0, 0, math.radians(yaw))
    box((1.8, 1.8, 0.25), (0, 0, 1.8), m, 0.05, parent=p)
    box((1.8, 0.25, 2.2), (0, 0.8, 3.0), m, 0.05, parent=p)
    for sx in (-0.75, 0.75):
        for sy in (-0.75, 0.75):
            box((0.25, 0.25, 1.8), (sx, sy, 0.9), m, 0.03, parent=p)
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


def confetti(center, n=60, spread=6, seed=1, cols=("#FF5A5A", "#FFD34A", "#5AC8FF", "#7CE07C", "#C77DFF")):
    rs = random.Random(seed)
    bits = []
    for i in range(n):
        o = box((0.18, 0.04, 0.3), center, cols[i % len(cols)], 0.0, name="confetti")
        bits.append((o, Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(0.3, 1))) * spread, rs.uniform(0, 6.28)))
    return bits


def confetti_at(bits, center, u):
    """u: 0..1 burst progress (falls with gravity)."""
    for o, v, ph in bits:
        o.location = Vector(center) + v * u + Vector((0, 0, -9 * u * u))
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
