"""I shoveled the snow day – 3D scenes (Agent 2, Animator). Shot list with times: ANIMATOR.md.

World layout (studs, +z up). Most cameras look +y (toward the far side of the street).
  A  Neighbourhood   x = 0     main road y 15..25 along x, near sidewalk y 13..15, far sidewalk y 25..27.
                               Near side (fronts at y = 2, facing +y): Toby's house x -6..6, his GARAGE x 6.5..15.5 + driveway x 8..14,
                               Jay's house x = -24 (party yard in front). Far side (fronts at y = 29, facing -y): the DANCER'S HOUSE
                               at x = 4 with a big lit picture window (he dances in it). Cross roads x = -60 / 62, back roads y = -40 / 70
                               and a ring of cheap houses = the town for the aerial. Snow layers are toggled per shot (setsnow).
  R  Bedroom         x = 0     a diorama floating in Toby's front yard at "upstairs" height (shown only in the bedroom shot),
                               its window looks out on the real street.
  C  School front    x = 400   school building (front y = 30), steps, double door, sign board (blank -> OPEN), yard, road y -34..-26,
                               the SNOW MOUNTAIN (summit (400, 24, 26)) with the sled run down its front.
  H  Hallway         x = 800   lockers, STAFF door, OFFICE door (the "mad" shots).
Fixed cast from cast.py: Toby (hero "I"), Jay, Dancer (ALWAYS dancing somewhere). Principal, plow driver, 2 teachers, 8 townies = extras.
"""
from blox import *
from cast import Toby, Jay, Dancer, Townie, dance
import bpy, math, random
from mathutils import Vector, Matrix, Euler

D = {}
GREEN, MUSTARD, SKIN = "#2F7A47", "#E0A526", "#F5CDA6"
SNOW = "#EEF3FA"
ASPH = "#3B3F4A"
CONC = "#B9B7B1"
RED = "#D8342C"
RYC = 20.0                 # main road centre line (road y 15..25)
FAR = 29.0                 # far-side house fronts
DJW = (4.0, 31.3, 5.2)     # Dancer in his lit upstairs window room
JX = -24.0                 # Jay's house x
CX = 400.0                 # school set
SF = 30.0                  # school front
HX = 800.0                 # hallway set
SH_LH, SH_BL = 2.7, 1.5    # shovel: handle length (grip -> collar), blade length
TIP = Vector((0, 1.5 * math.sin(0.5), -SH_LH - 1.5 * math.cos(0.5)))   # blade edge in shovel space


# =============================================================================== small helpers
def bake(o, M=None):
    M = M if M is not None else Matrix.Identity(4)
    o.data.transform(M @ o.matrix_basis); o.matrix_basis = Matrix.Identity(4)
    return o


def bx(x0, x1, y0, y1, z0, z1, m, bev=0.0, name="b"):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bev, name=name)


def uniq(hexcol, rough=0.45, emit=0.0):
    return mat(hexcol, rough, emit=emit).copy()


def set_mat_col(m, hexcol, emit=None):
    b = m.node_tree.nodes["Principled BSDF"]
    c = (*srgb(hexcol), 1)
    b.inputs["Base Color"].default_value = c
    if "Emission Color" in b.inputs: b.inputs["Emission Color"].default_value = c
    if emit is not None and "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = emit


def set_emit(m, e):
    b = m.node_tree.nodes["Principled BSDF"]
    if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = e


def mesh_obj(verts, faces, m, name):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat(m) if isinstance(m, str) else m)
    return o


def gable(xc, yc, w, d, z0, rh, m, name="roof"):
    """Solid gable roof (ridge along x)."""
    hw, hd = w / 2, d / 2
    v = [(xc - hw, yc - hd, z0), (xc + hw, yc - hd, z0), (xc + hw, yc + hd, z0), (xc - hw, yc + hd, z0),
         (xc - hw, yc, z0 + rh), (xc + hw, yc, z0 + rh)]
    f = [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
    return mesh_obj(v, f, m, name)


def roof_caps(xc, yc, w, d, z0, rh, m, th=0.4):
    """Two thick rounded snow slabs lying on a gable roof (same numbers as gable())."""
    hd = d / 2
    L = math.hypot(hd, rh); a = math.atan2(rh, hd)
    out = []
    for sg in (-1, 1):
        n = Vector((0, sg * math.sin(a), math.cos(a)))
        c = Vector((xc, yc + sg * hd / 2, z0 + rh / 2)) + n * (th / 2)
        out.append(box((w + 0.3, L + 0.3, th), c, m, 0.18, rot=(-sg * a, 0, 0)))
    return out


def world_sky():
    """Gradient sky seen by the camera only (no hard edges anywhere); lighting still uses the mood colour."""
    W = bpy.context.scene.world; nt = W.node_tree; N = nt.nodes; L = nt.links
    bg = N["Background"]; out = N["World Output"]
    sky = N.new("ShaderNodeBackground"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ")
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.02; mr.inputs["From Max"].default_value = 0.6
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    L.new(tc.outputs["Generated"], sp.inputs[0]); L.new(sp.outputs["Z"], mr.inputs["Value"]); L.new(mr.outputs["Result"], mix.inputs[0])
    ins = [i for i in mix.inputs if i.type == 'RGBA']
    L.new([o for o in mix.outputs if o.type == 'RGBA'][0], sky.inputs["Color"])
    sky.inputs["Strength"].default_value = 1.0
    lp = N.new("ShaderNodeLightPath"); ms = N.new("ShaderNodeMixShader")
    L.new(lp.outputs["Is Camera Ray"], ms.inputs[0]); L.new(bg.outputs[0], ms.inputs[1]); L.new(sky.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs["Surface"])
    D["skym"].append((ins[0], ins[1]))


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy))
    return l


def cam(S, t, t0, t1, p0, p1, g0, g1=None, lens=30, lens1=None, shake=0.0, roll=0.0, roll1=None):
    u = clamp((t - t0) / max(1e-3, t1 - t0))
    u = 0.5 * u + 0.5 * ease(u)
    p = Vector(p0).lerp(Vector(p1), u); g = Vector(g0).lerp(Vector(g0 if g1 is None else g1), u)
    C(S, p, g, lerp(lens, lens1 or lens, u), lerp(roll, roll if roll1 is None else roll1, u), shake, t)


def C(S, p, g, lens=30, roll=0.0, shake=0.0, t=0.0):
    S.cam(Vector(p), Vector(g), lens, roll=roll, shake=shake, t=t)
    D["tgt"] = Vector(g)


def cam_face(S, t, c, dist, lens=42, t0=0.0, t1=1.0, push=0.0, up=0.15, side=0.0, dz=-0.3, shake=0.015, roll=0.0):
    hp = c.head_pos(); fd = c.face_dir(); fd.z = 0; fd.normalize()
    sv = fd.cross(Vector((0, 0, 1)))
    u = clamp((t - t0) / max(1e-3, t1 - t0))
    d = dist - push * u
    C(S, hp + fd * d + Vector((0, 0, up)) + sv * side, hp + Vector((0, 0, dz)) + sv * side * 0.35, lens, roll, shake, t)


def keyed(t, keys):
    if t <= keys[0][0]: return Vector(keys[0][1])
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t <= tb:
            u = (t - ta) / (tb - ta); u = 0.5 * u + 0.5 * ease(u)
            return Vector(a).lerp(Vector(b), u)
    return Vector(keys[-1][1])


def pop_u(t, t0, dur=0.18):
    return pop((t - t0) / dur) if t >= t0 else 0.0


# =============================================================================== props (generic)
def make_shovel(name, blade=RED):
    """Snow shovel: grip at the origin, handle along -z, blade bent forward (+y side = the scoop face)."""
    parts = [cyl(0.1, SH_LH, (0, 0, -SH_LH / 2), "#B98250", 12, 0.0),
             box((0.66, 0.18, 0.16), (0, 0, 0.44), "#2A2A2A", 0.05),
             box((0.13, 0.18, 0.52), (-0.28, 0, 0.18), "#2A2A2A", 0.03), box((0.13, 0.18, 0.52), (0.28, 0, 0.18), "#2A2A2A", 0.03),
             cyl(0.15, 0.45, (0, 0, -SH_LH + 0.15), "#8E959E", 12, 0.02)]
    R = Matrix.Translation((0, 0, -SH_LH)) @ Matrix.Rotation(0.5, 4, 'X')
    blade_p = [box((2.0, 0.1, SH_BL), (0, 0, -SH_BL / 2), blade, 0.03),
               box((2.0, 0.42, 0.16), (0, 0.2, -0.06), blade, 0.03),
               box((0.1, 0.34, SH_BL), (-0.97, 0.14, -SH_BL / 2), blade, 0.02),
               box((0.1, 0.34, SH_BL), (0.97, 0.14, -SH_BL / 2), blade, 0.02),
               box((2.0, 0.14, 0.12), (0, 0, -SH_BL + 0.02), "#A9AFB8", 0.01)]
    for p in parts: bake(p)
    for b in blade_p: bake(b, R)
    o = join(parts + blade_p, name)
    o.rotation_mode = 'QUATERNION'
    return o


def make_sled(col, name):
    """Plain plastic sled, long axis along y, front curl at -y. Origin at the base centre."""
    parts = [box((1.7, 3.2, 0.16), (0, 0.1, 0.08), col, 0.06),
             box((1.7, 0.9, 0.16), (0, -1.75, 0.38), col, 0.06, rot=(math.radians(-50), 0, 0)),
             box((0.14, 3.0, 0.32), (-0.84, 0.15, 0.22), col, 0.05), box((0.14, 3.0, 0.32), (0.84, 0.15, 0.22), col, 0.05),
             torus(0.32, 0.04, (0, -2.05, 0.62), "#F2F2F2", rot=(0, math.pi / 2, 0))]
    for p in parts: bake(p)
    o = join(parts, name)
    return o


def make_scoop(name):
    """The giant cartoon shovel that carries a whole party. Origin = blade centre (bottom). Handle along +y."""
    parts = [box((9.0, 7.0, 0.4), (0, 0, 0.2), RED, 0.12), box((9.0, 0.6, 1.4), (0, 3.4, 0.7), RED, 0.1),
             box((0.5, 7.0, 1.0), (-4.5, 0, 0.5), RED, 0.1), box((0.5, 7.0, 1.0), (4.5, 0, 0.5), RED, 0.1),
             box((9.0, 0.5, 0.3), (0, -3.5, 0.15), "#A9AFB8", 0.04),
             cyl(0.38, 8.0, (0, 7.7, 1.0), "#B98250", 16, 0.02, rot=(math.pi / 2, 0, 0)),
             box((1.8, 0.5, 0.45), (0, 12.0, 1.0), "#2A2A2A", 0.1)]
    for p in parts: bake(p)
    return join(parts, name)


class Spray:
    """Chunks thrown by the shovel (snow / leaves / sand / dust). Two recolourable materials."""

    def __init__(self, n=16, seed=4):
        rs = random.Random(seed)
        self.ma, self.mb = uniq("#FFFFFF", 0.55), uniq("#DCE6FA", 0.55)
        self.bits = []
        for i in range(n):
            o = box((1, 1, 1), (0, 0, -60), self.ma if i % 2 else self.mb, 0.25, name="spray")
            self.bits.append((o, Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-0.4, 1))), rs.uniform(0, 6.28),
                              rs.uniform(0.6, 1.25), rs.uniform(0.85, 1.15)))
        self.hide()

    def colors(self, a, b):
        set_mat_col(self.ma, a); set_mat_col(self.mb, b)

    def hide(self):
        for o, *_ in self.bits: o.hide_render = True

    def at(self, t, t0, origin, vel, spread=1.5, g=9.0, life=0.9, size=0.35, n=None):
        u = t - t0
        for i, (o, r, ph, sz, sp) in enumerate(self.bits):
            if n is not None and i >= n: o.hide_render = True; continue
            uu = u * sp
            if uu < 0 or uu > life: o.hide_render = True; continue
            o.hide_render = False
            v = Vector(vel) + r * spread
            o.location = Vector(origin) + v * uu + Vector((0, 0, -0.5 * g * uu * uu))
            s = size * sz * (1 - 0.3 * uu / life)
            o.scale = (s, s * 0.85, s * 0.7)
            o.rotation_euler = (ph + uu * 7, ph * 2 + uu * 5, uu * 3)


class Flakes:
    """Endless falling snow in a box volume: ONE mesh, tiled twice, slides down and wraps."""

    def __init__(self, n=90, size=(36, 22, 16), seed=3, name="flakes"):
        rs = random.Random(seed)
        w, d, h = size; self.h = h
        self.root = empty((0, 0, -80), name=name)
        m = uniq("#FFFFFF", 0.5, emit=0.6); D["flake_m"] = m
        parts = []
        for i in range(n):
            x, y, z = rs.uniform(-w / 2, w / 2), rs.uniform(-d / 2, d / 2), rs.uniform(0, h)
            s = rs.uniform(0.11, 0.2)
            for k in (0, 1):
                parts.append(box((s, s, s), (x, y, z + k * h), m, 0.0, rot=(rs.uniform(0, 3), rs.uniform(0, 3), rs.uniform(0, 3))))
        self.mesh = join(parts, name + "_mesh"); self.mesh.parent = self.root
        self.on(False)

    def on(self, v):
        self.mesh.hide_render = not v

    def at(self, t, center, speed=1.4, scale=1.0):
        self.on(True)
        self.root.scale = (scale, scale, 1.0)
        self.root.location = Vector(center) - Vector((0, 0, (t * speed) % self.h))
        self.root.rotation_euler = (0, 0, 0.2 * math.sin(t * 0.6))


# =============================================================================== build
def build(S):
    global D
    D = S.data
    D["skym"] = []
    D["lights"] = {}
    sun, area = lighting("night")
    area.data.energy = 0.0
    D["sun"] = sun
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    world_sky()
    bpy.context.scene.camera.data.clip_start = 0.05
    D["snow_m"] = mat(SNOW, 0.6)
    D["win_m"] = uniq("#FFE3A0", 0.3, emit=2.0)
    D["lamp_m"] = uniq("#FFE2B0", 0.3, emit=3.0)
    build_town(); build_bedroom(); build_school(); build_hall()
    build_cast(); build_props(); build_pov()
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    D["shots"] = make_shots(S)
    n = len(bpy.data.objects)
    print(f"[snow-shovel] objects: {n}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}", flush=True)


# ------------------------------------------------------------------------------- A: the neighbourhood + town
def home(xc, yf, w, h, wall, roof, face, P, W, Cp, d=8.0, door="#5A3A22", wins=True):
    """House in world coords. face=-1: front at yf facing -y; face=+1: front at yf facing +y."""
    yc = yf - face * d / 2
    P.append(box((w, d, h), (xc, yc, h / 2), wall, 0.05))
    P.append(gable(xc, yc, w + 1.2, d + 1.6, h - 0.3, 3.2, roof))
    Cp.extend(roof_caps(xc, yc, w + 1.2, d + 1.6, h - 0.3, 3.2, D["snow_m"]))
    fy = yf + face * 0.08
    P.append(box((2.0, 0.3, 3.6), (xc, fy, 1.8), door, 0.05))
    if wins:
        for sx in (-1, 1):
            W.append(box((2.3, 0.25, 2.0), (xc + sx * w * 0.3, fy, h * 0.55), D["win_m"], 0.03))
            P.append(box((2.7, 0.4, 0.25), (xc + sx * w * 0.3, fy + face * 0.06, h * 0.55 - 1.1), "#FFFFFF", 0.03))


def build_town():
    sm = D["snow_m"]
    # grounds: bare grass + a snow sheet (toggled)
    D["g_grass"] = floor((360, 420), (0, 10, 0.0), "#6F8A4E")
    D["g_snow"] = floor((360, 420), (0, 10, 0.08), sm)
    # roads (top z 0.14) + sidewalks + driveway
    R = [bx(-200, 200, 15, 25, 0, 0.14, ASPH), bx(-65, -55, -200, 200, 0, 0.14, ASPH), bx(57, 67, -200, 200, 0, 0.14, ASPH),
         bx(-200, 200, -45, -35, 0, 0.14, ASPH), bx(-200, 200, 65, 75, 0, 0.14, ASPH)]
    join(R, "roads")
    dash = [box((2.4, 0.3, 0.03), (x, RYC, 0.15), "#F2D45C", 0.0) for x in range(-150, 151, 6) if not (-66 < x < -54 or 56 < x < 68)]
    join(dash, "dashes")
    sw = [bx(-200, 200, 13, 15, 0, 0.13, CONC), bx(-200, 200, 25, 27, 0, 0.13, CONC)]
    join(sw, "sidewalks")
    D["drive"] = bx(8, 14, 2, 13, 0, 0.12, CONC, name="driveway")
    bx(-1.0, 1.0, 2, 13, 0, 0.11, CONC, name="path")
    # houses
    P, W, Cp = [], [], []
    far = [(-58, "#F28B82", "#7A3B3B"), (-40, "#8EC5FF", "#2F4A7A"), (-22, "#FFE08A", "#A0522D"), (22, "#B7E4A0", "#3E6B3A"),
           (40, "#FFC48A", "#8A4A2A"), (76, "#9EE6E0", "#2F6A6A")]
    for x, w_, r_ in far:
        home(x, FAR, 12, 9, w_, r_, -1, P, W, Cp)
    near = [(0, "#F2E3C6", "#7A3B3B"), (JX, "#9EC9F5", "#34507A"), (-44, "#FFC48A", "#8A4A2A"), (30, "#D7B5FF", "#5A3A7A"),
            (46, "#F28B82", "#7A3B3B"), (78, "#FFE08A", "#A0522D")]
    for x, w_, r_ in near:
        home(x, 2.0, 12, 9, w_, r_, 1, P, W, Cp)
    # the Dancer's house (far side, x = 4): front wall with a big window hole, a lit room behind it
    xa, xb, y0 = -2.5, 10.5, FAR
    wall, roof = "#D7B5FF", "#5A3A7A"
    P += [bx(xa, 1.0, y0, y0 + 0.4, 0, 10, wall), bx(7.0, xb, y0, y0 + 0.4, 0, 10, wall),
          bx(1.0, 7.0, y0, y0 + 0.4, 0, 5.0, wall), bx(1.0, 7.0, y0, y0 + 0.4, 9.2, 10, wall),
          bx(1.0, 7.0, y0 + 0.4, y0 + 4.4, 0, 4.9, wall),
          bx(xa, 1.0, y0 + 0.4, y0 + 4.4, 0, 10, wall), bx(7.0, xb, y0 + 0.4, y0 + 4.4, 0, 10, wall),
          bx(1.0, 7.0, y0 + 0.4, y0 + 4.4, 9.6, 10, wall), bx(xa, xb, y0 + 4.4, y0 + 8, 0, 10, wall),
          gable(4.0, y0 + 4, 14.2, 9.6, 9.7, 3.2, roof), box((2.0, 0.3, 3.6), (-0.8, y0 - 0.08, 1.8), "#5A3A22", 0.05)]
    Cp.extend(roof_caps(4.0, y0 + 4, 14.2, 9.6, 9.7, 3.2, sm))
    P += [bx(0.6, 7.4, y0 - 0.25, y0 + 0.05, 4.7, 5.05, "#FFFFFF", 0.03), bx(0.6, 7.4, y0 - 0.25, y0 + 0.05, 9.15, 9.5, "#FFFFFF", 0.03),
          bx(0.6, 1.0, y0 - 0.25, y0 + 0.05, 4.7, 9.5, "#FFFFFF", 0.03), bx(7.0, 7.4, y0 - 0.25, y0 + 0.05, 4.7, 9.5, "#FFFFFF", 0.03)]
    for wx in (2.2, 5.8):
        W.append(box((2.0, 0.25, 1.8), (wx, y0 - 0.08, 2.6), D["win_m"], 0.03))
    room = [bx(1.0, 7.0, y0 + 0.4, y0 + 4.4, 4.9, 5.2, "#C99A62"),
            bx(1.05, 1.9, y0 + 0.45, y0 + 0.8, 5.2, 9.0, "#C77DFF", 0.1), bx(6.1, 6.95, y0 + 0.45, y0 + 0.8, 5.2, 9.0, "#C77DFF", 0.1)]
    join(room, "djroom")
    bx(1.0, 7.0, y0 + 4.2, y0 + 4.4, 5.2, 9.6, uniq("#FFD8A8", 0.5, emit=0.25), name="djroom_back")
    # garage (open, facing +y) next to Toby's house
    gw = "#E9DCC2"
    P += [bx(6.5, 15.5, -5.0, -4.6, 0, 7.0, gw), bx(6.5, 6.9, -5.0, 2.0, 0, 7.0, gw), bx(15.1, 15.5, -5.0, 2.0, 0, 7.0, gw),
          bx(6.5, 15.5, 1.6, 2.0, 5.6, 7.0, gw), bx(6.3, 15.7, -5.2, 2.3, 7.0, 7.5, "#7A3B3B"),
          bx(6.9, 15.1, -5.0, 2.0, 0, 0.1, "#9E9C97"), bx(7.0, 15.0, -3.0, 1.5, 5.15, 5.55, "#FFFFFF", 0.03)]
    Cp.append(bx(6.3, 15.7, -5.2, 2.3, 7.5, 8.0, sm, 0.2))
    rack = [bx(8.0, 14.0, -4.55, -4.45, 2.0, 4.6, "#8A5A34")]
    for i, x in enumerate((9.0, 11.0, 13.0)):
        rack += [cyl(0.09, 2.6, (x, -4.3, 3.6), "#B98250", 8, 0.0), box((1.3, 0.12, 1.1), (x, -4.3, 1.8), ("#3B82F6", "#F2C230", "#22B573")[i], 0.03)]
    rack += [bx(13.6, 15.0, -4.5, -1.5, 0, 2.6, "#8A5A34", 0.04)]
    join(rack, "rack")
    D["houses"] = join(P, "houses")
    D["wins"] = join(W, "windows")
    D["caps"] = Cp
    # cheap town for the aerial (rows along the back roads)
    TP, TW, TC = [], [], []
    cols = ("#F28B82", "#8EC5FF", "#FFE08A", "#B7E4A0", "#D7B5FF", "#FFC48A", "#9EE6E0")
    k = 0
    for yf, face in ((-31, -1), (-49, 1), (61, 1), (79, -1)):
        for x in range(-150, 151, 19):
            if -72 < x < -48 or 50 < x < 74: continue
            c = cols[k % 7]; k += 1
            home(x, yf, 11, 8 + (k % 3), c, "#6B4A3A", -face, TP, TW, TC, wins=True)
    for xr in (-60, 62):
        for y in (-20, 48, 90, -60):
            for sx in (-1, 1):
                c = cols[k % 7]; k += 1
                TP.append(box((8, 10, 8), (xr + sx * 13, y, 4), c, 0.05))
                TC.append(box((9.2, 11.2, 1.0), (xr + sx * 13, y, 8.4), sm, 0.3))
    join(TP, "town"); join(TW, "town_wins")
    D["caps"] += TC
    D["caps"] = join(D["caps"], "roof_snow")
    # snowy pines
    trees, tcaps = [], []
    for (x, y, s) in ((-12, -9, 1.2), (19, -8, 1.0), (-35, -10, 1.3), (-50, 34, 1.1), (14, 40, 1.3), (32, 38, 1.0), (-14, 40, 1.2),
                      (64, 30, 1.2), (-70, 8, 1.4), (88, 10, 1.2), (-90, 40, 1.3), (100, -20, 1.4), (-100, -15, 1.3)):
        trees.append(cyl(0.45 * s, 2.0 * s, (x, y, 1.0 * s), "#6B4A2E", 10, 0.0))
        for j, (r, z) in enumerate(((2.6, 3.0), (2.0, 5.0), (1.3, 6.8))):
            trees.append(cone(r * s, 0.0, 2.6 * s, (x, y, z * s), "#2F6B45", 12))
            tcaps.append(cone(r * s * 0.62, 0.0, 1.3 * s, (x, y, (z + 0.75) * s), sm, 12))
    join(trees, "pines"); D["tree_caps"] = join(tcaps, "pine_snow")
    # street lamps (one mesh + bulbs) + point lights
    lp, lb = [], []
    D["lamps"] = [(-36, 13.6), (-12, 13.6), (20, 13.6), (44, 13.6), (-28, 26.4), (-4, 26.4), (30, 26.4), (56, 26.4)]
    for (x, y) in D["lamps"]:
        sg = 1 if y < RYC else -1
        lp += [cyl(0.2, 9.0, (x, y, 4.5), "#2E3440", 8, 0.0), box((0.25, 1.6, 0.25), (x, y + sg * 0.7, 8.9), "#2E3440", 0.03),
               box((1.0, 1.0, 0.45), (x, y + sg * 1.4, 8.8), "#2E3440", 0.06)]
        lb.append(box((0.8, 0.8, 0.12), (x, y + sg * 1.4, 8.55), D["lamp_m"], 0.02))
        addlight("lamps", point_light((x, y + sg * 1.4, 8.1), "#FFC98A", 1100, 0.8))
    join(lp, "lamp_posts"); join(lb, "lamp_bulbs")
    # parked cars (far side) + their snow lumps
    D["cars"] = []
    cs = []
    for x, col in ((-14, "#E8463A"), (32, "#3B82F6")):
        parts = [box((4.6, 2.1, 1.3), (x, 23.2, 1.05), col, 0.25), box((2.8, 1.9, 1.1), (x + 0.2, 23.2, 2.2), col, 0.25),
                 box((2.6, 1.95, 0.8), (x + 0.2, 23.2, 2.25), uniq("#9FC7E8", 0.2, 0.15), 0.2)]
        for sx in (-1.5, 1.5):
            for sy in (-1.0, 1.0):
                parts.append(cyl(0.5, 0.35, (x + sx, 23.2 + sy, 0.5), "#1E1E22", 16, 0.05, rot=(math.pi / 2, 0, 0)))
        D["cars"].append(join(parts, f"car{x}"))
        cs += [box((5.0, 2.6, 1.6), (x, 23.2, 2.3), sm, 0.7), box((3.2, 2.4, 1.4), (x + 0.2, 23.2, 3.0), sm, 0.6)]
    D["car_snow"] = bake(join(cs, "car_snow"))
    # lawn lumps (snow state), deep snow on roads/driveway, banks (cleared state)
    lumps = []
    rs = random.Random(8)
    for (x0, x1, y0, y1) in ((-60, 6, 3, 12.5), (16, 56, 3, 12.5), (-60, 60, 27.5, 28.6)):
        x = x0
        while x < x1:
            r = rs.uniform(2.2, 3.4)
            if not (7 < x < 15) and not (-1.5 < x < 1.5 and y1 < 20):
                lumps.append(ball(r, (x, rs.uniform(y0 + 1, y1 - 1), 0.0), sm, sx=1.3, sy=0.9, sz=0.32))
            x += r * 1.8
    D["lawn"] = bake(join(lumps, "lawn_snow"))
    deep = [bx(-200, 200, 13, 27, 0, 1.25, sm, 0.35), bx(-65, -55, -200, 200, 0, 1.25, sm, 0.35), bx(57, 67, -200, 200, 0, 1.25, sm, 0.35),
            bx(-200, 200, -45, -35, 0, 1.25, sm, 0.35), bx(-200, 200, 65, 75, 0, 1.25, sm, 0.35), bx(8, 14, 2, 13, 0, 1.15, sm, 0.35)]
    D["deep"] = bake(join(deep, "deep_snow"))
    banks = []
    for (y, gaps) in ((14.2, ((7, 15), (-1.5, 1.5))), (25.8, ())):
        xs = [-150] + [v for g in gaps for v in g] + [150]
        xs = sorted(xs)
        for xa, xb_ in zip(xs[0::2], xs[1::2]):
            for (ra, rb) in ((xa, min(xb_, -66)), (max(xa, -54), min(xb_, 56)), (max(xa, 68), xb_)):
                if rb - ra > 1:
                    banks.append(box((rb - ra, 2.0, 1.5), ((ra + rb) / 2, y, 0.55), sm, 0.7))
    for xr in (-60, 62):
        for sx in (-1, 1):
            banks.append(box((2.0, 300, 1.5), (xr + sx * 5.8, 10, 0.55), sm, 0.7))
    D["banks"] = join(banks, "banks")
    # leaf pile + sandbox (November training)
    lv = [ball(1.5, (-1.0, 8.2, 0.0), "#B5652A", sx=1.4, sy=1.1, sz=0.55)]
    for i in range(22):
        a = i * 2.4; r = 0.4 + (i % 5) * 0.28
        lv.append(box((0.45, 0.35, 0.06), (-1.0 + math.cos(a) * r * 1.4, 8.2 + math.sin(a) * r, 0.55 + (4 - i % 5) * 0.07),
                      ("#E8761E", "#D8452B", "#F2C230", "#B5652A")[i % 4], 0.0, rot=(0.2 * i, 0.3, a)))
    D["leaves"] = join(lv, "leafpile")
    sb = [bx(-15.0, -9.0, 6.5, 11.5, 0, 0.7, "#B5703A", 0.08), bx(-14.6, -9.4, 6.9, 11.1, 0, 0.75, "#E8D08A", 0.1)]
    D["sandbox"] = join(sb, "sandbox")
    # sky backdrops
    # lights
    addlight("fillA", area_light((0, -6, 42), (6, 18, 0), 26000, 70, "#AFC2FF"))
    addlight("djw", point_light((4.0, 32.4, 9.0), "#FFC27A", 450, 1.0))
    addlight("djw", area_light((4.0, 29.9, 8.6), (4.0, 31.5, 8.4), 160, 2.0, "#FFD7B0"))
    addlight("garage", point_light((11.0, -1.0, 6.0), "#FFD08A", 350, 0.4))
    D["flakes"] = Flakes(110, (34, 26, 18), name="flakes")


# ------------------------------------------------------------------------------- R: bedroom diorama (front yard, upstairs height)
def build_bedroom():
    p = empty((0, 0, 0), name="bedroom")
    z0, Y0, Y1 = 4.0, 4.6, 12.0
    wl, wood = "#3E4F86", "#8A5A34"
    parts = [bx(-7, 7, Y0, Y1, z0 - 0.3, z0, "#7A5A44"),
             bx(-7, -3.2, Y1, Y1 + 0.4, z0, z0 + 7.5, wl), bx(3.2, 7, Y1, Y1 + 0.4, z0, z0 + 7.5, wl),
             bx(-3.2, 3.2, Y1, Y1 + 0.4, z0, z0 + 0.5, wl), bx(-3.2, 3.2, Y1, Y1 + 0.4, z0 + 5.8, z0 + 7.5, wl),
             bx(-7.4, -7.0, Y0, Y1 + 0.4, z0, z0 + 7.5, wl), bx(7.0, 7.4, Y0, Y1 + 0.4, z0, z0 + 7.5, wl),
             bx(-7.4, 7.4, Y0, Y1 + 0.4, z0 + 7.5, z0 + 7.8, "#34436F")]
    fr = [bx(-3.4, 3.4, Y1 - 0.15, Y1 + 0.1, z0 + 0.3, z0 + 0.6, "#FFFFFF", 0.03), bx(-3.4, 3.4, Y1 - 0.15, Y1 + 0.1, z0 + 5.7, z0 + 6.0, "#FFFFFF", 0.03),
          bx(-3.4, -3.1, Y1 - 0.15, Y1 + 0.1, z0 + 0.3, z0 + 6.0, "#FFFFFF", 0.03), bx(3.1, 3.4, Y1 - 0.15, Y1 + 0.1, z0 + 0.3, z0 + 6.0, "#FFFFFF", 0.03),
          bx(-4.6, -3.3, Y1 - 0.45, Y1 - 0.15, z0 + 0.2, z0 + 6.4, "#E0A526", 0.12), bx(3.3, 4.6, Y1 - 0.45, Y1 - 0.15, z0 + 0.2, z0 + 6.4, "#E0A526", 0.12)]
    bed = [bx(-1.9, 1.9, 6.0, 11.9, z0, z0 + 1.0, wood, 0.08), bx(-1.75, 1.75, 6.1, 11.8, z0 + 1.0, z0 + 1.5, "#F2F2F2", 0.15),
           bx(-2.0, 2.0, 11.7, 11.95, z0, z0 + 2.3, wood, 0.06), bx(-1.3, 1.3, 10.7, 11.65, z0 + 1.45, z0 + 1.95, "#FFFFFF", 0.25)]
    D["blanket"] = bx(-1.95, 1.95, 5.9, 8.7, z0 + 1.3, z0 + 2.6, "#4A7BD0", 0.35, name="blanket")
    for o in parts + fr + bed: o.parent = p
    D["blanket"].parent = p
    D["bedroom"] = p
    addlight("R", area_light((2.5, 11.0, z0 + 6.8), (0.0, 9.0, z0 + 4.2), 260, 3, "#A9BCFF"))
    addlight("R", point_light((-2.5, 6.0, z0 + 6.0), "#6F86D8", 80, 1.0))
    D["bed_z"] = z0


# ------------------------------------------------------------------------------- C: school front
def build_school():
    sm = D["snow_m"]
    X = CX
    floor((320, 380), (X, 0, 0.0), sm)
    parts = [bx(X - 160, X + 160, -34, -26, 0, 0.14, ASPH), bx(X - 3.5, X + 3.5, -26, SF - 6, 0, 0.12, CONC),
             bx(X - 70, X + 70, -3.5, 3.5, 0, 0.14, ASPH)]
    parts += [box((2.4, 0.3, 0.03), (x, -30, 0.15), "#F2D45C", 0.0) for x in range(int(X - 120), int(X + 121), 6)]
    join(parts, "c_roads")
    banks = [box((300, 2.0, 1.5), (X, -24.8, 0.55), sm, 0.7), box((300, 2.0, 1.5), (X, -35.2, 0.55), sm, 0.7)]
    join(banks, "c_banks")
    brick, trim = "#C2553F", "#F2E6CE"
    B = [bx(X - 24, X + 24, SF, SF + 16, 0, 14, brick), bx(X - 24.3, X + 24.3, SF - 0.3, SF + 16.3, 13.4, 14.6, trim, 0.04),
         bx(X - 24.3, X + 24.3, SF - 0.3, SF, 6.6, 7.1, trim, 0.02),
         bx(X - 7, X + 7, SF - 2.5, SF, 0, 16.5, trim, 0.06), bx(X - 7.3, X + 7.3, SF - 2.8, SF, 16.2, 17.0, brick, 0.05),
         bx(X - 4.2, X + 4.2, SF - 2.7, SF - 2.4, 0, 8.2, "#7A3B3B", 0.04)]
    for i in range(4):
        B.append(bx(X - 7.5, X + 7.5, SF - 2.5 - (i + 1) * 1.6, SF - 2.5 - i * 1.6, 0, 1.6 - i * 0.4 + 0.0, "#D9D2C3", 0.03))
    D["sdoors"] = [bx(X - 4.0, X - 0.05, SF - 2.9, SF - 2.6, 0.1, 7.8, "#2F5FA8", 0.05), bx(X + 0.05, X + 4.0, SF - 2.9, SF - 2.6, 0.1, 7.8, "#2F5FA8", 0.05)]
    W = []
    for row, z in ((0, 3.6), (1, 10.2)):
        for xo in (-20.5, -15.5, -10.5, 10.5, 15.5, 20.5):
            W.append(bx(X + xo - 1.6, X + xo + 1.6, SF - 0.15, SF + 0.1, z - 1.6, z + 1.6, D["win_m"], 0.03))
            B.append(bx(X + xo - 1.9, X + xo + 1.9, SF - 0.35, SF, z - 1.95, z - 1.6, trim, 0.03))
    for sx in (-1, 1):
        W.append(bx(X + sx * 2.0 - 1.2, X + sx * 2.0 + 1.2, SF - 3.0, SF - 2.8, 4.6, 7.0, D["win_m"], 0.02))
    join(B, "school"); join(W, "school_wins")
    text3d("SCHOOL", (X, SF - 2.9, 12.6), 2.6, "#7A3B3B", 0.12, name="school_txt")
    bx(X - 25, X + 25, SF - 0.6, SF + 16.6, 14.6, 15.4, sm, 0.3, name="school_roofsnow")
    bx(X - 7.6, X + 7.6, SF - 3.1, SF + 0.2, 17.0, 17.7, sm, 0.3, name="portal_snow")
    # sign board (header + flip panel)
    sp = empty((X - 15, -9.0, 0), name="sign")
    for sx in (-2.6, 2.6): cyl(0.22, 7.6, (sx, 0, 3.8), "#5A3A22", 10, 0.02, parent=sp)
    box((6.4, 0.5, 1.6), (0, 0, 6.6), "#2F5FA8", 0.08, parent=sp)
    text3d("SCHOOL", (0, -0.3, 6.6), 1.0, "#FFFFFF", 0.05, parent=sp)
    fp = empty((0, 0, 3.7), sp, "sign_flip")
    box((5.6, 0.3, 3.2), (0, 0, 0), "#FFFFFF", 0.08, parent=fp)
    text3d("OPEN", (0, 0.2, 0), 2.1, "#1F9D55", 0.06, rot=(-math.pi / 2, 0, 0), parent=fp)
    D["sign"] = sp; D["sign_flip"] = fp
    # pines + a fence of snowy bushes
    trees, tc = [], []
    for (x, y, s) in ((X - 34, 16, 1.4), (X + 34, 14, 1.5), (X - 42, -8, 1.2), (X + 44, -12, 1.3), (X - 60, 30, 1.6), (X + 62, 28, 1.6)):
        trees.append(cyl(0.45 * s, 2.0 * s, (x, y, 1.0 * s), "#6B4A2E", 10, 0.0))
        for (r, z) in ((2.6, 3.0), (2.0, 5.0), (1.3, 6.8)):
            trees.append(cone(r * s, 0.0, 2.6 * s, (x, y, z * s), "#2F6B45", 12))
            tc.append(cone(r * s * 0.62, 0.0, 1.3 * s, (x, y, (z + 0.75) * s), sm, 12))
    join(trees, "c_pines"); join(tc, "c_pinesnow")
    hz = []
    for i, x in enumerate(range(int(X - 150), int(X + 151), 22)):
        if abs(x - X) < 30: continue
        hz.append(box((14, 9, 9 + (i % 3) * 2), (x, -52, 4.5), ("#F28B82", "#8EC5FF", "#FFE08A", "#B7E4A0")[i % 4], 0.05))
        hz.append(box((15, 10, 1.2), (x, -52, 9.6 + (i % 3) * 2), sm, 0.4))
    join(hz, "c_houses")
    # buses (generic yellow, no text)
    D["buses"] = []
    for i in range(2):
        b = empty((0, 0, -80), name=f"bus{i}")
        parts = [box((11.0, 3.2, 3.6), (0, 0, 2.4), "#F2B705", 0.25), box((11.1, 3.3, 0.35), (0, 0, 1.1), "#222222", 0.05),
                 box((9.4, 3.3, 1.1), (-0.4, 0, 3.2), uniq("#2E3A4A", 0.25, 0.0), 0.08), box((0.3, 3.0, 1.4), (5.55, 0, 3.1), uniq("#9FC7E8", 0.2, 0.2), 0.05)]
        for sx in (-3.6, 3.4):
            for sy in (-1.6, 1.6):
                parts.append(cyl(0.75, 0.4, (sx, sy, 0.75), "#1E1E22", 16, 0.05, rot=(math.pi / 2, 0, 0)))
        o = bake(join(parts, f"bus{i}_mesh")); o.parent = b
        D["buses"].append(b)
    # the snow mountain (hidden until the "mountain" beat)
    mt = [ball(1.0, (X, 24, 0), sm, sx=21, sy=15, sz=26), ball(1.0, (X, 8, 0), sm, sx=15, sy=22, sz=12),
          ball(1.0, (X - 14, 16, 0), sm, sx=9, sy=9, sz=10), ball(1.0, (X + 14, 18, 0), sm, sx=10, sy=9, sz=12),
          ball(1.0, (X - 8, -8, 0), sm, sx=7, sy=6, sz=4), ball(1.0, (X + 9, -6, 0), sm, sx=6, sy=7, sz=4.5)]
    D["mountain"] = join(mt, "mountain")
    # sky
    # lights
    addlight("C", area_light((X - 30, -50, 34), (X, 10, 6), 20000, 50, "#FFF0DC"))
    addlight("Cn", area_light((X, -40, 40), (X, 10, 8), 26000, 70, "#AFC2FF"))
    addlight("Cn", point_light((X - 6, SF - 4, 9), "#FFC98A", 900, 1.0))
    addlight("Cn", point_light((X + 6, SF - 4, 9), "#FFC98A", 900, 1.0))
    addlight("Cn", area_light((X + 6, -18, 6), (X, -10, 4), 1600, 10, "#FFD7A8"))


# ------------------------------------------------------------------------------- H: hallway
def build_hall():
    X = HX
    floor((80, 30), (X + 10, 0, 0.0), "#D8D2C4")
    tl = [box((3.8, 3.8, 0.03), (X - 20 + i * 4, -10 + j * 4, 0.015), "#C4BCAA", 0.0) for i in range(15) for j in range(6) if (i + j) % 2]
    join(tl, "hall_tiles")
    P = [bx(X - 30, X + 50, 10, 10.5, 0, 16, "#F2E6C9"), bx(X - 30, X + 50, 9.8, 10.0, 0, 5.0, "#3E7FC2"),
         bx(X - 30, X + 50, 9.7, 9.9, 4.9, 5.3, "#FFFFFF")]
    for i in range(10):
        x = X - 13 + i * 2.1
        P += [bx(x - 1.0, x + 1.0, 8.6, 9.8, 0, 7.2, ("#3B82F6", "#2F6FD8")[i % 2], 0.05),
              bx(x - 0.6, x + 0.6, 8.55, 8.6, 5.6, 6.4, "#1E4FA8", 0.0), bx(x + 0.55, x + 0.7, 8.5, 8.6, 3.2, 4.2, "#C9CCD2", 0.0)]
    for (x, label, col) in ((X + 8, "STAFF", "#8A5A34"), (X + 19, "OFFICE", "#7A3B3B")):
        P += [bx(x - 2.2, x + 2.2, 9.5, 9.8, 0, 8.4, "#FFFFFF", 0.03), bx(x - 1.9, x + 1.9, 9.3, 9.6, 0, 8.0, col, 0.05),
              bx(x - 1.3, x + 1.3, 9.2, 9.35, 5.2, 7.0, uniq("#BFE0FF", 0.2, 0.3), 0.02)]
        text3d(label, (x, 9.15, 9.3), 0.9, "#2A2A2A", 0.04, name="lbl_" + label)
        bx(x - 2.0, x + 2.0, 9.4, 9.6, 8.7, 9.9, "#FFFFFF", 0.04)
    P += [bx(X + 26, X + 33, 9.6, 9.8, 2.6, 7.6, "#C9A46A", 0.05)]
    for i, c in enumerate(("#FF5A5A", "#FFD34A", "#5AC8FF", "#7CE07C")):
        P.append(bx(X + 26.6 + i * 1.6, X + 27.8 + i * 1.6, 9.5, 9.6, 4.6 + (i % 2), 6.4 + (i % 2), c, 0.0))
    join(P, "hall")
    addlight("H", area_light((X + 8, -6, 14), (X + 8, 8, 3), 9000, 30, "#FFF0DA"))
    addlight("H", area_light((X - 6, 2, 15), (X - 6, 8, 2), 2500, 12, "#FFE8C8"))
    addlight("H", area_light((X + 22, 2, 15), (X + 22, 8, 2), 2500, 12, "#FFE8C8"))


# ------------------------------------------------------------------------------- cast + props
def build_cast():
    toby = Toby(); jay = Jay(); dj = Dancer()
    principal = Blox("principal", skin="light", shirt="#26346A", pants="#3A3A4A", shoes="#2A2A2A", arms="#26346A",
                     hair=("long", "#B9B9C2"), extras=[("placket", "#F2E6CE"), ("glasses", "#D8262A"), ("hands",)], face="sad", scale=1.06)
    box((0.08, 0.06, 1.1), (-0.3, -0.53, 1.45), "#D8262A", 0.0, parent=principal.hip)
    box((0.08, 0.06, 1.1), (0.3, -0.53, 1.45), "#D8262A", 0.0, parent=principal.hip)
    box((0.55, 0.06, 0.7), (0, -0.56, 0.75), "#FFFFFF", 0.03, parent=principal.hip)
    driver = Blox("driver", skin="tan", shirt="#FF7A1A", pants="#2B3A67", shoes="#2A2A2A", arms="#FF7A1A",
                  hair=("short", "#3A2414"), extras=[("stripe", "#E9F23A"), ("hands",)], face="neutral")
    for sx in (-1, 1): ball(0.38, (sx * 0.72, 0.0, 0.75), "#D8262A", sx=0.6, parent=driver.headpiv)
    box((1.6, 0.25, 0.22), (0, 0.0, 1.42), "#222222", 0.08, parent=driver.headpiv)
    t1 = Blox("teach1", skin="tan", shirt="#6E9A5A", pants="#4A4A6A", shoes="#2A2A2A", arms="#6E9A5A",
              hair=("bun", "#3A2A1A"), extras=[("placket", "#F2E3C6"), ("roundglasses", "#222222"), ("hands",)], face="angry")
    t2 = Blox("teach2", skin="brown", shirt="#5A6B8C", pants="#3A3A3A", shoes="#2A2A2A", arms="#5A6B8C",
              hair=("short", "#1E140E"), extras=[("tie", "#B03A3A"), ("mustache", "#1E140E"), ("hands",)], face="angry", scale=1.04)
    crowd = [Townie(i, party=False) for i in range(8)]
    for i, col in ((0, "#3B82F6"), (3, "#E8463A"), (5, "#22B573")):
        crowd[i]._hat("beanie", col, "#FFFFFF")
    for i, col in ((1, "#F25CA2"), (4, "#F2C230"), (6, "#2EC4D6"), (7, "#E8463A")):
        crowd[i]._extra("scarf", col)
    c2 = crowd[2]; red = mat("#E8463A").name
    for o in (c2.torso, c2.armL, c2.armR): o.data.materials[0] = mat("#2EC4D6")
    for o in c2.headpiv.children:
        if o.data and o.data.materials and o.data.materials[0].name == red: o.data.materials[0] = mat("#F2C230")
    D["phats"] = []
    for i, col in ((1, "#FF5A5A"), (2, "#5AC8FF"), (4, "#7CE07C")):
        D["phats"].append(cone(0.5, 0.0, 1.0, (0.1, 0, 1.75), col, rot=(0, 0.15, 0), parent=crowd[i].headpiv))
    D.update(toby=toby, jay=jay, dj=dj, principal=principal, driver=driver, t1=t1, t2=t2, crowd=crowd)
    D["cast"] = [toby, jay, dj.c, principal, driver, t1, t2] + crowd
    D["defface"] = {c.name: c.head.data.materials[0].name.split("_")[1] for c in D["cast"]}


def build_props():
    D["shovel"] = make_shovel("shovel")
    D["bigshovel"] = D["shovel"].copy(); bpy.context.collection.objects.link(D["bigshovel"])
    D["bigshovel"].scale = (1.75, 1.75, 1.75)
    D["scoop"] = make_scoop("scoop")
    cols = ("#3B82F6", "#E8463A", "#22B573", "#F25CA2", "#8E5CF2", "#FF8A3D", "#2EC4D6", "#E8463A", "#3B82F6", "#22B573")
    D["sleds"] = [make_sled(c, f"sled{i}") for i, c in enumerate(cols)]
    ps = make_sled("#FFD000", "psled")
    tg = empty((0.5, -1.9, 0.75), name="tagpiv"); tg.parent = ps
    cyl(0.02, 0.7, (0, 0, -0.35), "#FFFFFF", 6, 0.0, parent=tg)
    box((0.55, 0.05, 0.8), (0, 0, -0.95), "#FFFFFF", 0.03, parent=tg)
    text3d("$", (0, -0.04, -0.95), 0.5, "#D8262A", 0.02, rot=(math.pi / 2, 0, 0), parent=tg)
    D["psled"] = ps; D["tag"] = tg
    D["mugs"] = [cyl(0.22, 0.45, (0, 0, -80), c, 16, 0.04) for c in ("#FFFFFF", "#E8463A")]
    nb = empty((0, 0, -80), name="notebook")
    box((0.7, 0.9, 0.12), (0, 0, 0), "#2F5FA8", 0.03, parent=nb); box((0.62, 0.82, 0.05), (0, 0, 0.08), "#FFFFFF", 0.0, parent=nb)
    D["notebook"] = nb
    gl = [box((1.6, 0.08, 0.16), (0, 0, 0), uniq("#FFFFFF", 0.3, emit=6.0), 0.0), box((0.16, 0.08, 1.6), (0, 0, 0), uniq("#FFFFFF", 0.3, emit=6.0), 0.0)]
    D["glint"] = join(gl, "glint")
    D["pencil"] = cyl(0.05, 0.8, (0, 0, -80), "#F2C230", 6, 0.0)
    # the party (pivot moves from Jay's yard to Toby's yard / onto the giant scoop)
    p = empty((0, 0, 0), name="party")
    for sx in (-6.5, 6.5):
        cyl(0.18, 7.5, (sx, 3.0, 3.75), "#3A3A44", 8, 0.0, parent=p)
    st = light_strand((-6.5, 3.0, 7.3), (6.5, 3.0, 7.3), n=14, sag=1.1, name="pstrand"); st.parent = p
    st2 = light_strand((-6.5, 3.0, 7.3), (0, -4.0, 6.8), n=8, sag=0.7, name="pstrand2"); st2.parent = p
    tp, top = folding_table((0, -0.8, 0), 4.2, 2.0, 2.6, top="#E8463A", legs="#7D838C"); tp.parent = p
    sn = [cyl(0.55, 0.35, (-1.2, -0.8, top + 0.18), "#F2F2F2", 16, 0.04), ball(0.45, (-1.2, -0.8, top + 0.35), "#F2C230", sz=0.5),
          cyl(0.5, 0.9, (1.1, -0.8, top + 0.45), "#8E5CF2", 16, 0.05), box((0.9, 0.9, 0.5), (0.0, -0.6, top + 0.25), "#FFFFFF", 0.08)]
    sno = join(sn, "snacks"); sno.parent = p
    sp, cones = speaker((-5.0, -1.8, 0), 0.8, 15); sp.parent = p
    D["party_cones"] = cones
    addlight("party", point_light((-3, -3, 6), "#FF4FD8", 700, 1.0)).parent = p
    addlight("party", point_light((3, -2, 6), "#4FD8FF", 700, 1.0)).parent = p
    D["party"] = p
    D["spray"] = Spray(16)
    D["bladesnow"] = ball(0.75, (0, 0, 0), D["snow_m"], sx=1.15, sy=0.55, sz=0.95, name="bladesnow")
    D["bladesnow"].parent = D["shovel"]; D["bladesnow"].location = (0, 0.75, -SH_LH - 0.75)
    D["ball"] = join([ball(1.0, (0, 0, 0), D["snow_m"])] + [ball(0.28, (math.cos(a) * 0.95, math.sin(a) * 0.3, math.sin(a * 2) * 0.3), D["snow_m"])
                                                          for a in (0.3, 1.5, 2.6, 3.9, 5.1)], "snowball")
    D["heap"] = ball(1.0, (0, 0, -80), D["snow_m"], sx=1.25, sy=1.0, sz=0.75, name="heap")
    # the snowplow (faces -y in its own space; yaw 90 = drives +x)
    pl = empty((0, 0, -80), name="plow")
    O = "#FF7A1A"
    body = [box((3.4, 9.0, 1.0), (0, 0.6, 1.4), "#2A2A2A", 0.05), box((3.4, 4.6, 2.4), (0, 3.0, 3.1), O, 0.15),
            box((3.4, 0.3, 4.5), (0, -0.3, 4.15), O, 0.05), box((3.6, 3.4, 0.35), (0, -1.7, 6.55), O, 0.08),
            box((0.25, 3.2, 4.5), (1.6, -1.7, 4.15), O, 0.05),
            box((0.25, 3.2, 1.0), (-1.6, -1.7, 2.4), O, 0.05), box((0.25, 0.3, 3.6), (-1.6, -3.15, 4.7), O, 0.03),
            box((3.0, 0.15, 2.4), (0, -3.25, 4.6), uniq("#9FC7E8", 0.2, 0.15), 0.03), box((3.4, 0.25, 1.4), (0, -3.2, 2.6), O, 0.05),
            box((3.2, 1.8, 1.7), (0, -4.2, 2.75), O, 0.2),
            box((7.0, 0.5, 2.4), (0, -6.6, 1.3), "#F2C230", 0.1, rot=(0, 0, math.radians(14))),
            box((7.0, 0.3, 0.25), (0, -6.85, 0.25), "#2A2A2A", 0.02, rot=(0, 0, math.radians(14))),
            box((0.5, 2.2, 0.5), (0, -5.2, 1.3), "#2A2A2A", 0.05)]
    for sx in (-1.5, 1.5):
        for sy in (-1.8, 3.6):
            body.append(cyl(0.95, 0.7, (sx, sy, 0.95), "#1E1E22", 18, 0.05, rot=(0, math.pi / 2, 0)))
    bo = join(body, "plow_mesh"); bo.parent = pl
    bc = box((0.7, 0.7, 0.45), (1.0, -2.8, 6.95), uniq("#FFB020", 0.3, emit=4.0), 0.1, name="beacon"); bc.parent = pl
    addlight("plow", point_light((1.0, -2.8, 7.8), "#FFB020", 300, 0.4)).parent = pl
    D["plow"] = pl


def build_pov():
    D["pov_arm"] = {}
    for sd in ("L", "R"):
        p = empty((0, 0, 0), name="pov_" + sd); p.rotation_mode = 'QUATERNION'; p.scale = (0.72, 0.72, 1.0)
        box((1.0, 1.0, 2.5), (0, 0, -1.15), GREEN, 0.08, parent=p)
        box((1.04, 1.04, 0.14), (0, 0, -2.38), "#FFFFFF", 0.03, parent=p)
        box((1.02, 1.02, 0.62), (0, 0, -2.75), SKIN, 0.09, parent=p)
        D["pov_arm"][sd] = p


# =============================================================================== shovel / arm helpers
def aim_arm(c, side, P):
    """Point a figure's arm (from its shoulder) at world point P."""
    M = c._chain(c.root, c.hip)
    sh = c.shL if side == "L" else c.shR
    S0 = M @ sh.location
    d = M.to_3x3().inverted() @ (Vector(P) - S0)
    if d.length < 1e-4: return
    d.normalize()
    f = math.atan2(-d.y, -d.z)
    if side == "L":
        s = math.asin(clamp(-d.x, -1, 1)); sh.rotation_euler = (-f, s, 0)
    else:
        s = math.asin(clamp(d.x, -1, 1)); sh.rotation_euler = (-f, -s, 0)


def place_shovel(o, grip, d, side=(1, 0, 0)):
    """Grip at `grip`, handle pointing along d (toward the blade). `side` = which way the blade's width runs."""
    d = Vector(d).normalized(); z = -d
    sv = Vector(side)
    x = sv - z * sv.dot(z)
    if x.length < 1e-4: x = Vector((0, 1, 0)) - z * z.y
    x.normalize(); y = z.cross(x)
    R = Matrix((x, y, z)).transposed()
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = R.to_quaternion()
    o.location = Vector(grip)
    show(o, True)
    if o is D.get("shovel"): show(D["bladesnow"], False)
    return R


def shovel_tip(o):
    s = o.scale[0]
    return o.location + o.rotation_quaternion.to_matrix() @ (TIP * s)


def shovel_point(o, u):
    """World point u (0 grip .. 1 collar) along the handle."""
    s = o.scale[0]
    return o.location + o.rotation_quaternion.to_matrix() @ Vector((0, 0, -SH_LH * u * s))


def ground_dir(grip, heading, ground=0.06, s=1.0):
    """Handle direction that puts the blade edge on the ground (heading = horizontal unit vector)."""
    h = Vector(heading); h.z = 0; h.normalize()
    a, b = -TIP.z * s, TIP.y * s
    Rr = math.hypot(a, b); al = math.atan2(b, a)
    gz = Vector(grip).z - ground
    phi = math.asin(clamp(gz / Rr, -1, 1)) + al
    return h * math.cos(phi) + Vector((0, 0, -math.sin(phi)))


def right_of(h):
    h = Vector(h); h.z = 0; h.normalize()
    return Vector((-h.y, h.x, 0)) * -1 if False else Vector((h.y, -h.x, 0))


def fwd_of(c):
    fd = c.face_dir(); fd.z = 0
    return fd.normalized()


def toby_dig(c, t, ph, throw_dir=None, sh=None, ground=0.06):
    """Toby scoops (ph 0..0.45), lifts and throws over his shoulder (0.45..0.72), recovers (0.72..1).
    Returns (blade tip, phase-in-throw u or None)."""
    sh = sh or D["shovel"]
    f = fwd_of(c); r = right_of(f)
    if ph < 0.45:
        u = ph / 0.45
        c.idle(t, 1, 0.2, armR=(lerp(28, 48, u), -6), armL=(50, -20), head=(0, 14, 0), lean=lerp(4, 12, u))
        grip = c.hand("R", 1.95)
        place_shovel(sh, grip, ground_dir(grip, f, ground, sh.scale[0]), r)
        thr = None
    else:
        u = clamp((ph - 0.45) / 0.27) if ph < 0.72 else 1 - clamp((ph - 0.72) / 0.28)
        e = ease(u)
        c.idle(t, 1, 0.2, armR=(lerp(48, 95, e), lerp(-6, 62, e)), armL=(lerp(50, 70, e), lerp(-20, -5, e)), head=(lerp(0, -12, e), lerp(14, 0, e), 0),
               lean=lerp(12, -4, e))
        grip = c.hand("R", 1.95)
        g = ground_dir(grip, f, ground, sh.scale[0])
        up = (throw_dir or (-f * 0.45 + Vector((0, 0, 1.0)) + r * 0.75)).normalized()
        place_shovel(sh, grip, g.lerp(up, e).normalized(), r)
        thr = u if ph < 0.72 else None
    if ph < 0.5 or ph > 0.9:
        aim_arm(c, "L", shovel_point(sh, 0.55))
    if thr is not None and thr > 0.15: show(D["bladesnow"], sh is D["shovel"] and D.get("dig_snow", False) and thr < 0.6)
    return shovel_tip(sh), thr


def shovel_stand(c, sh=None, side="R", lean=0.12):
    """Shovel standing on its blade beside Toby, his hand on the handle."""
    sh = sh or D["shovel"]
    f = fwd_of(c); r = right_of(f)
    hand = c.hand(side, 1.95)
    d = (Vector((0, 0, -1)) + f * lean + r * 0.08 * (1 if side == "R" else -1)).normalized()
    place_shovel(sh, hand, d, r)
    tz = shovel_tip(sh).z
    if abs(d.z) > 1e-3:
        sh.location += d * ((0.06 - tz) / d.z)
    return sh


# =============================================================================== per-frame state
MOODS = {
    # sun E, sun col, sun rot, bg col, bg str, sky top, sky low, window emit, lamp emit, light groups, key power
    "dusk": (0.7, "#C7B8FF", (60, 0, 35), "#46508F", 0.55, "#28306E", "#D58FA8", 2.2, 3.0,
             {"lamps": 1.0, "fillA": 0.55, "djw": 1.0, "garage": 1.0}, 260),
    "party": (0.7, "#C7B8FF", (60, 0, 35), "#46508F", 0.55, "#28306E", "#D58FA8", 2.2, 3.0,
              {"lamps": 1.0, "fillA": 0.6, "djw": 1.0, "garage": 1.0, "party": 1.0}, 240),
    "gold": (3.0, "#FFD29A", (66, 0, -40), "#A9C2E6", 0.7, "#79A6E2", "#FFD7A0", 0.35, 0.0, {"djw": 0.8}, 120),
    "night": (0.6, "#8FA6FF", (55, 0, 30), "#2C3A78", 0.5, "#141E4A", "#3A4C8F", 2.4, 3.5,
              {"lamps": 1.0, "fillA": 1.0, "djw": 1.0, "garage": 1.0}, 300),
    "bed": (0.4, "#8FA6FF", (55, 0, 30), "#2C3A78", 0.4, "#141E4A", "#3A4C8F", 2.4, 3.5,
            {"lamps": 1.0, "fillA": 0.8, "djw": 1.0, "R": 1.0}, 160),
    "predawn": (2.2, "#D2BFFF", (70, 0, -40), "#6E7CC4", 0.8, "#3A4898", "#F3A9A2", 1.6, 2.5,
                {"lamps": 0.7, "fillA": 1.0, "djw": 1.0, "plow": 1.0}, 220),
    "sunrise": (2.6, "#FFBE86", (76, 0, -58), "#E9B9A8", 0.6, "#6C8FE0", "#FFB27A", 1.0, 0.0, {"C": 0.7}, 140),
    "morning": (3.4, "#FFF3E0", (50, 0, -30), "#BFD8F2", 0.8, "#5FA6EE", "#D6ECFF", 0.3, 0.0, {"C": 0.55}, 110),
    "cnight": (0.6, "#8FA6FF", (55, 0, 30), "#2C3A78", 0.5, "#141E4A", "#3A4C8F", 2.0, 3.0, {"Cn": 1.0}, 300),
    "hall": (0.0, "#FFFFFF", (50, 0, 0), "#F0E2C8", 0.6, "#F0E2C8", "#F0E2C8", 0.5, 0.0, {"H": 1.0}, 140),
}


def setmood(key): D["mood"] = key


def apply_mood():
    E, sc, sr, bg, bgs, top, low, we, le, groups, kp = MOODS[D["mood"]]
    s = D["sun"]; s.data.energy = E; s.data.color = srgb(sc)
    s.rotation_euler = tuple(math.radians(a) for a in sr)
    D["bg"].inputs[0].default_value = (*srgb(bg), 1); D["bg"].inputs[1].default_value = bgs
    for a, b in D["skym"]:
        a.default_value = (*srgb(low), 1); b.default_value = (*srgb(top), 1)
    set_emit(D["win_m"], we); set_emit(D["lamp_m"], le)
    for k, lst in D["lights"].items():
        for (l, e) in lst:
            l.data.energy = e * groups.get(k, 0.0)
    D["keyp"] = D.get("keyp_override") or kp


def apply_key():
    """Soft key from slightly left/above the camera, aimed at the camera target (faces read on a phone)."""
    k = D["key"]
    cm = bpy.context.scene.camera
    tg = D.get("tgt")
    p = cm.location.copy()
    if tg is None: k.data.energy = 0; return
    dvec = tg - p; dist = dvec.length
    if dist > 45 or D.get("nokey"): k.data.energy = 0; return
    f = dvec.normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    lp = p - r * dist * 0.35 + u * dist * 0.45 - f * dist * 0.05
    k.location = lp
    k.rotation_euler = (tg - lp).to_track_quat('-Z', 'Y').to_euler()
    k.data.size = max(2.0, dist * 0.5)
    k.data.energy = D["keyp"] * (max(dist, 5.0) / 10.0) ** 2


def setsnow(kind, u=1.0):
    """bare | deep | grow (u 0..1) | clear (banks) | gone (no banks, lawns white)."""
    bare = kind == "bare"
    for k in ("g_snow", "lawn", "caps", "car_snow", "tree_caps"):
        show(D[k], not bare)
    show(D["g_grass"], bare)
    show(D["deep"], kind in ("deep", "grow"))
    show(D["banks"], kind == "clear")
    show(D["leaves"], bare)
    for k in ("deep", "lawn", "car_snow"):
        D[k].scale = (1, 1, 1)
    if kind == "grow":
        D["deep"].scale.z = max(0.02, u); D["lawn"].scale.z = max(0.05, u); D["car_snow"].scale.z = max(0.02, 0.4 + 0.6 * u)


def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.at(1000 + i * 30, 1000, 0); c.pose(); c.face(D["defface"].get(c.name, "neutral")); show(c.root, True)
    for k in ("shovel", "bigshovel", "scoop", "bladesnow", "glint", "psled", "notebook", "pencil", "heap", "ball", "mountain", "bedroom"):
        show(D[k], False)
    for o in D["sleds"] + D["mugs"] + D["phats"]: show(o, False)
    for p in D["pov_arm"].values(): show(p, False)
    D["spray"].hide()
    D["flakes"].on(False)
    D["party"].location = (0, 0, -80); D["party"].scale = (1, 1, 1); D["party"].rotation_euler = (0, 0, 0)
    D["plow"].location = (0, 0, -80)
    for b in D["buses"]: b.location = (0, 0, -80)
    D["sign_flip"].rotation_euler = (0, 0, 0)
    D["tgt"] = None; D["nokey"] = False; D["keyp_override"] = None; D["dig_snow"] = False
    s = 1 + 0.08 * abs(math.sin(t * 6.28))
    for c in D["party_cones"]: c.scale = (s, s, 1)
    D["tag"].rotation_euler = (0, 0, 0)
    setsnow("bare")


# =============================================================================== layout helpers
def dancer_at(t, x, y, yaw=0, z=0.0, speed=1.0, style=None):
    dj = D["dj"]; dj.at(x, y, yaw, z); dj.dance(t, style=style, speed=speed)


def dj_window(t):
    dancer_at(t, DJW[0], DJW[1], 0, z=DJW[2])


def sled_on(i, loc, rot=(0, 0, 0), sled=None):
    o = sled or D["sleds"][i]; show(o, True)
    o.rotation_mode = 'XYZ'
    o.location = Vector(loc); o.rotation_euler = Euler(rot)
    return o


def sled_overhead(c, i, t, lift=0.0):
    """Arms up, sled held flat over the head (long axis sideways)."""
    hp = c.head_pos()
    yaw = c.root.rotation_euler.z
    sled_on(i, hp + Vector((0, 0, 1.55 + lift)), (math.radians(4 * math.sin(t * 5 + i)), 0, yaw + math.pi / 2))


def hug_sled(c, i, sled=None, up=0.0):
    """Sled held upright against the chest (curl on top)."""
    f = fwd_of(c)
    s = c.root.scale[0]
    loc = Vector(c.root.location) + f * 1.0 * s + Vector((0, 0, (1.75 + up) * s))
    yaw = math.atan2(f.y, f.x) + math.pi / 2
    o = sled_on(i, loc, (math.radians(-80), 0, yaw), sled)
    return o


NEIGH = (1, 2, 3, 4, 5)


def neighbours_march(t, y=18.2, x0=19.0, v=0.9, lift_t=None, big=False):
    """Jay + 5 neighbours parade past holding new sleds over their heads."""
    people = [D["jay"]] + [D["crowd"][i] for i in NEIGH]
    for k, c in enumerate(people):
        x = x0 + v * t - k * 2.9
        yy = y + (0.9 if k % 2 else -0.4)
        c.at(x, yy, 50 + 8 * math.sin(k))
        ph = t * 1.4 + k * 0.37
        s = math.sin(ph * 2 * math.pi)
        lift = 0.0
        if lift_t is not None and t >= lift_t:
            lift = 0.7 * pop_u(t, lift_t + 0.03 * k, 0.25) * max(0, 1 - (t - lift_t - 0.03 * k) * 1.2)
        c.face("grin" if k % 2 == 0 else "happy")
        bob = abs(math.cos(ph * 2 * math.pi)) * 0.12
        if lift_t is not None and t >= lift_t - 0.04 * k:
            c.pose(armL=(168, 14), armR=(168, 14), legL=22 * s, legR=-22 * s, head=(0, -6, 0), bob=bob)
            sled_overhead(c, k, t, lift)
        else:
            c.pose(armL=(32, -22), armR=(32, -22), legL=22 * s, legR=-22 * s, head=(0, -2, 0), bob=bob)
            hug_sled(c, k)


def toby_at(x, y, yaw=0, face="neutral"):
    c = D["toby"]; c.at(x, y, yaw); c.face(face); return c


def jay_wave(t, c=None):
    c = c or D["jay"]
    c.idle(t, 3, 0.8, armR=(165 + 12 * math.sin(t * 9), 20 + 15 * math.sin(t * 9)), armL=(15, 6), head=(0, -4, 6 * math.sin(t * 3)))


# =============================================================================== POV shovel
def pov_place(S, side, end):
    M = S.camera.matrix_basis
    sh = M @ Vector(((-2.4 if side == "L" else 2.9), -3.0, -0.2))
    end = Vector(end)
    d = (end - sh).normalized()
    a = D["pov_arm"][side]; show(a, True)
    a.rotation_quaternion = d.to_track_quat('-Z', 'Y')
    a.location = end - d * 2.75


def pov_shovel(S, t, t_hit, ground=0.06, mode="scrape", heading=None, center=False):
    """POV: shovel from the camera's right hand to the ground ahead. Push on t_hit (a SCRAPE). Returns blade tip."""
    M = S.camera.matrix_basis
    tau = t - t_hit
    push = eout(tau / 0.16) if tau > 0 else 0.0
    if mode == "throw" and tau > 0.12:
        lift = ease((tau - 0.12) / 0.16)
    else:
        lift = 0.0
    grip = M @ Vector((1.15, -1.75 + 0.35 * lift, -1.5 - 0.9 * push))
    f = heading or (M.to_3x3() @ Vector((0, 0, -1)))
    f = Vector(f); f.z = 0; f.normalize(); r = right_of(f)
    if center: f = (f * 3.0 - r * 1.15).normalized(); r = right_of(f)
    d = ground_dir(grip, f, ground)
    if lift > 0:
        d = d.lerp((f * 0.6 + Vector((0, 0, 0.7)) - r * 0.3).normalized(), lift * 0.75).normalized()
    sh = D["shovel"]; sh.scale = (1, 1, 1)
    place_shovel(sh, grip, d, r)
    if mode == "throw": show(D["bladesnow"], 0.02 < tau < 0.32)
    pov_place(S, "R", grip + d * 0.1)
    pov_place(S, "L", shovel_point(sh, 0.62))
    return shovel_tip(sh)


def pov_cam(S, t, t_hit, pos, look, lens=22, roll=0.0, kick=0.5):
    """Camera that lurches forward with each push + a short shake burst."""
    tau = t - t_hit
    f = (Vector(look) - Vector(pos)); f.z = 0; f.normalize()
    push = eout(tau / 0.16) if tau > 0 else 0.0
    p = Vector(pos) + f * kick * push
    sh = 0.03 + (0.16 * math.exp(-max(0, tau) * 9) if tau > 0.0 else 0.0)
    C(S, p, Vector(look) + f * kick * push, lens, roll, sh, t * 3.0)


# =============================================================================== shots
def make_shots(S):
    W = S.wt
    sp = S.span
    shots = []

    def shot(t0, fn): shots.append((t0, fn))

    def w(word, n=1, beat=None): return W(word, n, beat)

    def scene_A(t, mood="dusk", snow="bare", flakes=False, fl_center=(10, 18, 0), fl_speed=1.3, dj=True):
        setmood(mood); setsnow(snow)
        if flakes: D["flakes"].at(t, fl_center, fl_speed)
        if dj: dj_window(t)

    # ---------------- HOOK 0.00-2.42 (driveway at dusk, first flakes)
    def toby_hook(t, big=False, yaw=-10):
        c = toby_at(10.4, 11.6, yaw)
        c.idle(t, 1, 0.35, armR=(6, 10), armL=(4, 4), head=(0, 3, 0))
        sh = D["bigshovel"] if big else D["shovel"]
        shovel_stand(c, sh, "R", 0.1)
        return c

    def hook_wide(S, t, tau, big=False):
        scene_A(t, "dusk", "bare", flakes=True, fl_center=(10, 14, 0))
        neighbours_march(tau, lift_t=w("sled") - 0.12 if tau >= 0 else None)
        toby_hook(t, big)
        u = clamp((tau + 1.6) / (1.76 + 1.6))
        p = Vector((8.0, 2.6, 7.4)).lerp(Vector((8.4, 4.6, 7.0)), u)
        C(S, p, Vector((9.0, 18.0, 3.6)), 23, 0, 0.02, tau + 40)
    shot(0.0, lambda S, t: hook_wide(S, t, t))

    def hook_cu(S, t, t0, t1, big=False, tl=None):
        scene_A(t, "dusk", "bare", flakes=True, fl_center=(10, 14, 0))
        neighbours_march(t - (S.total if big else 0.0), lift_t=None if big else w("sled") - 0.12)
        c = toby_at(10.4, 11.6, -10)
        tl = tl if tl is not None else w("shovel", 1, "hook") - 0.1
        r = eout((t - tl) / 0.25)
        sh = D["bigshovel"] if big else D["shovel"]
        c.idle(t, 1, 0.15, armR=(lerp(6, 120, r), lerp(10, -12, r)), armL=(lerp(4, 30, r), 4), head=(0, lerp(3, -4, r), 0))
        f = fwd_of(c); rr = right_of(f)
        hand = c.hand("R", 1.95)
        if r <= 0:
            shovel_stand(c, sh, "R", 0.1)
        else:
            d = Vector((0, 0, -1)).lerp((Vector((0, 0, 1)) + f * 0.25 + rr * 0.12).normalized(), r).normalized()
            hold = lerp(0.0, 0.9, r) * SH_LH * sh.scale[0]
            place_shovel(sh, hand - d * hold, d, rr)
        hp = c.head_pos()
        cam(S, t, t0, t1, hp + Vector((0.9, -6.4, -2.2)), hp + Vector((0.8, -5.4, -2.0)), hp + Vector((0.2, 0, 0.5)), lens=30 if not big else 26, shake=0.02)
    shot(w("i", 1, "hook") - 0.02, lambda S, t: hook_cu(S, t, w("i", 1, "hook"), sp("hook")[1]))

    # ---------------- REFRAIN 1: POV scrapes on the bare driveway / garage floor
    r1 = [x["s"] for x in S.scenes[1]["words"]]
    cuts1 = [sp("refrain1")[0]] + r1[1:]
    R1 = [((11.0, 3.4, 4.8), (11.2, 6.2, 0.0), 20, -7), ((10.4, 5.4, 4.8), (10.9, 8.2, 0.0), 19, 8),
          None, ((11.6, 7.2, 4.7), (11.0, 9.9, 0.0), 19, -9), ((10.8, 9.0, 4.9), (11.2, 11.8, 0.0), 20, 5)]

    def rf1(S, t, k):
        scene_A(t, "dusk", "bare")
        neighbours_march(t, x0=-6.0)
        D["spray"].colors("#FFD34A", "#FF9A3D")
        if R1[k] is None:
            c = toby_at(11.0, 8.6 + 0.8 * eout((t - r1[k]) / 0.2), 180, "determined")
            tip, thr = toby_dig(c, t, 0.4, ground=0.12)
            D["spray"].at(t, r1[k] + 0.05, tip + Vector((0, 0.3, 0.15)), (0, 2.5, 2.2), spread=2.2, g=7, life=0.45, size=0.16, n=12)
            hp = c.head_pos()
            C(S, Vector((12.4, 15.2, 1.3)) + Vector((-0.2, -0.3, 0.1)) * clamp((t - cuts1[2]) / 0.3), hp + Vector((0.2, 0, -0.6)), 24, 6, 0.08, t)
            return
        pos, look, ln, rl = R1[k]
        pov_cam(S, t, r1[k], pos, look, ln + 3, rl, kick=0.6)
        tip = pov_shovel(S, t, r1[k], ground=0.12, center=True)
        D["spray"].at(t, r1[k] + 0.06, tip + Vector((0, 0, 0.15)), (0, 0, 2.6), spread=2.4, g=7, life=0.4, size=0.16, n=12)
        D["keyp_override"] = 140
    for k in range(5):
        shot(cuts1[k], lambda S, t, k=k: rf1(S, t, k))

    # ---------------- JAY1 3.95-6.02
    def j1(S, t):
        scene_A(t, "dusk", "bare")
        j = D["jay"]; j.at(0.6, 16.8, 6)
        j.idle(t, 3, 0.4, armL=(30, -22), armR=(30, -22), head=(0, -28, 4 * math.sin(t * 2)))
        j.face("grin")
        hug_sled(j, 0)
        cam(S, t, sp("jay1")[0], w("i", 1, "jay1"), (1.6, 10.2, 3.2), (1.4, 11.2, 3.3), (0.4, 16.8, 5.0), lens=34, shake=0.015)
    shot(sp("jay1")[0], j1)

    def j2(S, t):
        scene_A(t, "dusk", "bare")
        c = toby_at(11.0, 10.4, -6, "determined")
        c.idle(t, 1, 0.2, armR=(95, 22), armL=(8, 6), head=(24, 4, 0))
        f = fwd_of(c); rr = right_of(f)
        hand = c.hand("R", 1.95)
        sh = D["shovel"]
        d = (Vector((0, 0, 1)) + f * 0.08 + rr * 0.3).normalized()
        place_shovel(sh, hand - d * 0.92 * SH_LH, d, f)
        tip = shovel_tip(sh)
        g = pop_u(t, w("shovel", 1, "jay1") - 0.05, 0.2) * max(0.0, 1 - (t - w("shovel", 1, "jay1")) * 2.5)
        gl = D["glint"]; show(gl, g > 0.02); gl.location = tip - f * 0.3; gl.scale = (g, g, g); gl.rotation_euler = (math.pi / 2, t * 3, 0)
        cam_face(S, t, c, 7.6, 32, w("i", 1, "jay1"), sp("jay1")[1], push=0.6, up=0.4, side=0.5, dz=0.7)
    shot(w("i", 1, "jay1") - 0.02, j2)

    # ---------------- TRAIN 6.02-8.89
    def leaves(S, t):
        scene_A(t, "gold", "bare")
        c = toby_at(-1.0, 10.6, 8, "determined")
        t0 = sp("train")[0]
        ph = ((t - t0 + 0.25) / 1.05) % 1.0
        tip, thr = toby_dig(c, t, ph)
        D["leaves"].scale = (1, 1, 1)
        D["spray"].colors("#E8761E", "#D8452B")
        tt = t0 - 0.25 + 1.05 * (math.floor((t - t0 + 0.25) / 1.05)) + 0.62 * 1.05
        f = fwd_of(c)
        D["spray"].at(t, tt, tip, -f * 3.5 + Vector((0.5, 0, 6.5)), spread=2.2, g=5.0, life=1.1, size=0.42)
        cam(S, t, t0, w("i", 2, "train"), (2.6, 3.0, 3.6), (2.0, 3.8, 3.6), (-0.8, 12.0, 3.4), lens=27, shake=0.015)
    shot(sp("train")[0], leaves)

    def sand(S, t):
        scene_A(t, "gold", "bare")
        dancer_at(t, -18.5, 26.2, 15)
        c = toby_at(-12.0, 12.6, -6, "determined")
        t0 = w("i", 2, "train")
        ph = ((t - t0 + 0.3) / 0.8) % 1.0
        tip, thr = toby_dig(c, t, ph, ground=0.75)
        D["spray"].colors("#E8D08A", "#D9B86A")
        tt = t0 - 0.3 + 0.62 * 0.8
        f = fwd_of(c)
        D["spray"].at(t, tt, tip, -f * 3.0 + Vector((1.5, 0, 7.0)), spread=1.6, g=8.0, life=0.9, size=0.3)
        cam(S, t, t0, w("i", 3, "train"), (-7.2, 4.6, 3.4), (-7.8, 5.4, 3.4), (-12.6, 13.0, 3.0), lens=28, shake=0.015)
    shot(w("i", 2, "train") - 0.02, sand)

    def scoop(S, t):
        scene_A(t, "party", "bare")
        t0 = w("i", 3, "train")
        rise = eout((t - t0) / 0.35)
        sc = D["scoop"]; show(sc, True)
        bz = 0.2 + 1.6 * rise
        sc.location = (JX + 1.0, 8.6, bz); sc.rotation_euler = (math.radians(-4 * rise), math.radians(3 * math.sin(t * 4)), math.radians(-90))
        pz = bz + 0.4
        p = D["party"]; p.location = (JX + 1.0, 8.4, pz); p.scale = (0.5, 0.5, 0.5); p.rotation_euler = (0, 0, 0)
        for j, (i, dx, dy) in enumerate(((1, -2.8, 1.0), (2, 2.6, 1.4), (4, -0.8, 2.0))):
            c = D["crowd"][i]; c.at(JX + 1.0 + dx, 8.6 + dy, 175 - 20 * j, z=pz)
            dance(c, t * (0.9 + 0.05 * i) + i * 0.4, style=(i + 1) % 3, amt=0.7); show(D["phats"][j], True)
        dancer_at(t, JX + 3.4, 10.4, 185, z=pz)
        j = D["jay"]; j.at(JX - 2.6, 7.0, 160, z=pz); jay_wave(t, j); j.face("grin")
        c = toby_at(JX + 13.8, 8.6, -125, "neutral")
        hz = bz + 1.0
        c.idle(t, 1, 0.2, head=(-10, 6, 0))
        aim_arm(c, "R", Vector((JX + 12.4, 8.6, hz))); aim_arm(c, "L", Vector((JX + 11.6, 8.6, hz)))
        cam(S, t, t0, sp("train")[1] + 0.05, (JX + 7.4, 26.6, 9.0), (JX + 7.2, 25.6, 8.6), (JX + 6.6, 8.0, 3.6), lens=18, shake=0.02)
    shot(w("i", 3, "train") - 0.02, scoop)

    # ---------------- PARTY 8.95-10.37: the party is now in Toby's yard
    def party_yard(S, t):
        scene_A(t, "party", "bare", dj=False)
        show(D["leaves"], False)
        p = D["party"]; p.location = (0.0, 7.4, 0.0); p.scale = (1, 1, 1); p.rotation_euler = (0, 0, math.pi)
        spots = [(-4.6, 9.4, 170), (4.4, 10.4, 190), (-6.4, 6.2, 160), (6.8, 6.4, 200), (2.6, 5.4, 180)]
        for j, i in enumerate((1, 2, 4, 6, 7)):
            c = D["crowd"][i]; x, y, yw = spots[j]; c.at(x, y, yw)
            dance(c, t * (0.9 + 0.05 * i) + i * 0.4, style=(i + int(t * 0.5)) % 3, amt=0.65)
            if j < 3: show(D["phats"][j], True)
        dancer_at(t, -0.4, 8.0, 180, z=2.78)
        j = D["jay"]; j.at(-1.8, 11.4, 195); jay_wave(t, j); j.face("grin")
        c = toby_at(1.6, 11.0, 180, "neutral")
        c.idle(t, 1, 0.2, armR=(10, 8), armL=(4, 4), head=(0, 2, 0))
        shovel_stand(c, D["shovel"], "R", 0.05)
        cam(S, t, w("party", 2) - 0.05, sp("party")[1], (2.4, 22.5, 6.2), (2.2, 25.5, 7.2), (0.6, 8.0, 3.8), (0.4, 6.0, 4.8), lens=26, lens1=24, shake=0.02)
    shot(w("party", 2) - 0.05, party_yard)

    # ---------------- SNOW 10.37-11.28: bedroom, the street fills up behind the window, eyes open
    def bedroom(S, t):
        t0, t1 = sp("snow")
        u = clamp((t - t0 + 0.2) / (t1 - t0 + 0.2))
        scene_A(t, "bed", "grow", flakes=True, fl_center=(2, 20, 0), fl_speed=5.5)
        setsnow("grow", 0.15 + 0.85 * u)
        show(D["bedroom"], True)
        z0 = D["bed_z"]
        c = D["toby"]
        su = eout((t - (w("all", 1, "snow") - 0.14)) / 0.2)
        c.sit(0.0, 9.0, 0, seat=z0 + 1.5)
        c.pose(armL=(lerp(0, 22, su), 8), armR=(lerp(0, 22, su), 8), legL=88 * su, legR=88 * su, lean=-86 * (1 - su),
               head=(0, lerp(-8, 2, su), 0))
        c.face("sleepy" if t < w("night", 1, "snow") - 0.08 else "determined")
        C(S, Vector((0.5, 4.3, z0 + 4.7)) + Vector((0, 0.5, 0)) * u, Vector((0.3, 9.4, z0 + 3.7)), 27, 0, 0.01, t)
    shot(sp("snow")[0], bedroom)

    # ---------------- REFRAIN 2: POV through deep snow at night (5 cuts, one third-person)
    r2 = [x["s"] for x in S.scenes[6]["words"]]
    cuts2 = [sp("refrain2")[0]] + r2[1:]
    R2 = [((14.0, 17.0, 6.0), (24.0, 18.6, 2.4), 22, -5), ((17.0, 19.2, 6.0), (27.0, 20.6, 2.4), 21, 6),
          ((20.0, 17.6, 6.0), (30.0, 19.4, 2.4), 22, -7), None, ((23.0, 18.6, 6.0), (33.0, 20.2, 2.4), 21, 4)]

    def rf2(S, t, k):
        scene_A(t, "night", "deep", flakes=True, fl_center=(24, 20, 0), fl_speed=1.6)
        dancer_at(t, 33.0, 23.2, 200, z=3.7)
        D["spray"].colors("#FFFFFF", "#DCE6FA")
        if R2[k] is None:
            D["dig_snow"] = True
            c = toby_at(21.5, 16.2, 6, "determined")
            ph = ((t - r2[k] + 0.35) / 0.6) % 1.0
            tip, thr = toby_dig(c, t, ph, ground=0.2)
            tt = r2[k] - 0.35 + 0.62 * 0.6
            f = fwd_of(c)
            D["spray"].at(t, tt, tip, -f * 2.0 + Vector((3.5, 0, 7.5)), spread=1.8, g=7.0, life=1.0, size=0.55)
            cam(S, t, cuts2[k], cuts2[k + 1], (23.6, 8.2, 3.6), (23.4, 8.8, 3.7), (21.0, 16.4, 4.0), lens=28, shake=0.05, roll=-4)
            return
        pos, look, ln, rl = R2[k]
        pov_cam(S, t, r2[k], pos, look, ln + 3, rl, kick=0.7)
        tip = pov_shovel(S, t, r2[k], ground=1.25, mode="throw")
        tau = t - r2[k]
        M = S.camera.matrix_basis
        fwd = M.to_3x3() @ Vector((0, 0, -1)); fwd.z = 0; fwd.normalize()
        D["spray"].at(t, r2[k] + 0.12, tip + Vector((0, 0, 1.0)), fwd * 2.5 + Vector((0, 0, 8.0)) + right_of(fwd) * -2.0,
                      spread=2.2, g=9.0, life=0.7, size=0.6)
    for k in range(5):
        shot(cuts2[k], lambda S, t, k=k: rf2(S, t, k))

    # ---------------- TOWN 12.79-14.57: one crane from the clean driveway to the whole clean town
    def town(S, t):
        scene_A(t, "predawn", "clear")
        dancer_at(t, 16.4, 14.2, 200, z=1.15)
        c = toby_at(11.0, 12.4 + 2.2 * clamp((t - sp("town")[0]) / 1.8), 0, "determined")
        c.root.rotation_euler.z = math.radians(180)
        ph = ((t - sp("town")[0]) / 0.6) % 1.0
        c.walk(ph * 0.5, 0.35)
        sh = D["shovel"]; f = fwd_of(c)
        grip = c.hand("R", 1.95); place_shovel(sh, grip, ground_dir(grip, f, 0.14), right_of(f)); aim_arm(c, "L", shovel_point(sh, 0.55))
        aim_arm(c, "R", grip)
        k = [(sp("town")[0], (11.6, 4.4, 3.6)), (w("street", 1, "town"), (9.0, -6.0, 17.0)), (w("whole", 1, "town"), (10.0, -8.0, 60.0)),
             (sp("town")[1], (10.5, -14.0, 150.0))]
        g = [(sp("town")[0], (11.2, 13.0, 1.6)), (w("street", 1, "town"), (11.0, 18.0, 1.0)), (w("whole", 1, "town"), (11.0, 20.0, 0.0)),
             (sp("town")[1], (11.0, 22.0, 0.0))]
        pos = keyed(t, k); tg = keyed(t, g)
        C(S, pos, tg, 24 - 5 * ease((t - w("whole", 1, "town")) / 0.5), 0, 0.02, t)
        D["keyp_override"] = 200
    shot(sp("town")[0], town)

    # ---------------- PLOW 14.57-16.07: the snowplow follows Toby, taking notes
    def plow(S, t):
        scene_A(t, "predawn", "clear")
        t0 = sp("plow")[0]
        xt = -6.0 + 1.6 * (t - t0)
        c = toby_at(xt, 18.0, 90, "determined")
        ph = ((t - t0) / 0.7) % 1.0
        c.walk(ph * 0.5, 0.4)
        sh = D["shovel"]; f = fwd_of(c)
        grip = c.hand("R", 1.95); place_shovel(sh, grip, ground_dir(grip, f, 0.14), right_of(f)); aim_arm(c, "L", shovel_point(sh, 0.55))
        aim_arm(c, "R", grip)
        pl = D["plow"]; xp = xt - 10.5
        pl.location = (xp, 18.6, 0.0); pl.rotation_euler = (0, 0, math.radians(90))
        dr = D["driver"]
        dr.root.rotation_mode = 'XYZ'
        dr.at(xp + 1.6, 17.7, 90, z=1.0, tilt=(0, -18))
        dr.pose(armL=(70, -30), armR=(80, -10 + 8 * math.sin(t * 14)), head=(-35, 18, 0), legL=80, legR=80)
        dr.face("talk" if (t - t0) % 0.5 < 0.25 else "neutral")
        show(D["notebook"], True); show(D["pencil"], True)
        nbp = dr.hand("L", 2.1)
        D["notebook"].location = nbp; D["notebook"].rotation_euler = (math.radians(60), 0, math.radians(90))
        D["pencil"].location = dr.hand("R", 2.2); D["pencil"].rotation_euler = (0.6, 0.2, 0)
        dancer_at(t, xp - 0.4, 18.6, -60, z=6.72)
        cam(S, t, t0, sp("plow")[1], (xt + 4.0, 7.2, 8.6), (xt + 4.4, 8.0, 8.3), (xt - 3.8, 18.6, 5.4), (xt - 3.4, 18.6, 5.4), lens=23, shake=0.02)
    shot(sp("plow")[0], plow)

    # ---------------- OPEN 16.07-17.62: sunrise at school, the sign flips to OPEN, buses roll up
    def school_base(t, mood="morning"):
        setmood(mood)

    def open_(S, t):
        school_base(t, "sunrise")
        t0 = sp("open")[0]
        for i, b in enumerate(D["buses"]):
            ts = t0 + 0.25 * i
            u = eout((t - ts + 0.2) / 1.3)
            b.location = (CX - 62 + 52 * u + 14 * i, 0.0, 0); b.rotation_euler = (0, 0, 0)
        to = w("open", 1, "open") - 0.05
        fu = clamp((t - to) / 0.2)
        D["sign_flip"].rotation_euler = (math.pi * ease(fu) + 0.25 * math.sin(fu * math.pi * 3) * (fu > 0) * (1 - fu), 0, 0)
        dancer_at(t, CX - 9.6, -8.2, -15)
        cam(S, t, t0, sp("open")[1], (CX - 22.0, -32.0, 6.6), (CX - 19.5, -27.0, 6.3), (CX - 8.0, 10.0, 6.2), lens=26, shake=0.015)
    shot(sp("open")[0], open_)

    # ---------------- JAY2 17.62-19.96: school steps
    def steps(t, jay_face="sad", turn=1.0):
        school_base(t, "morning")
        D["sign_flip"].rotation_euler = (math.pi, 0, 0)
        j = D["jay"]; j.at(CX - 2.0, 18.2, 0)
        j.idle(t, 3, 0.3, armL=(40, -30), armR=(6, 4), head=(lerp(0, 52, turn), 4, 0))
        j.face(jay_face)
        f = fwd_of(j); rr = right_of(f)
        sled_on(0, Vector(j.root.location) + rr * -1.4 + Vector((0, 0, 2.2)), (0, math.radians(90), 0))
        c = toby_at(CX + 2.0, 18.2, -8)
        c.idle(t, 1, 0.2, armR=(150, -20), armL=(8, 4))
        hand = c.hand("R", 1.95); fc = fwd_of(c)
        d = (-fc * 0.9 + Vector((0, 0, 0.25)) + right_of(fc) * 0.3).normalized()
        place_shovel(D["shovel"], hand - d * 0.5 * SH_LH, d, right_of(fc))
        dancer_at(t, CX + 0.2, 26.6, 0, z=1.6)
        return j, c

    def j2a(S, t):
        t0 = sp("jay2")[0]
        j, c = steps(t, "sad", ease((t - t0) / 0.9))
        c.face("neutral")
        cam(S, t, t0, w("i", 1, "jay2"), (CX + 1.2, 6.4, 4.6), (CX + 1.2, 7.6, 4.5), (CX + 1.8, 18.4, 4.3), lens=24, shake=0.015)
    shot(sp("jay2")[0], j2a)

    def j2b(S, t):
        t0 = w("i", 1, "jay2")
        j, c = steps(t, "sad", 1.0)
        g = w("shoveled", 1, "jay2") + 0.1
        gl = clamp((t - g) / 0.2) * (1 - clamp((t - g - 0.55) / 0.2))
        c.idle(t, 1, 0.15, armR=(150, -20), armL=(8, 4), head=(10 * gl, 22 * gl, 0))
        hand = c.hand("R", 1.95); fc = fwd_of(c)
        d = (-fc * 0.9 + Vector((0, 0, 0.25)) + right_of(fc) * 0.3).normalized()
        place_shovel(D["shovel"], hand - d * 0.5 * SH_LH, d, right_of(fc))
        c.face("worried" if gl > 0.3 else "neutral")
        cam_face(S, t, c, 6.4, 38, t0, sp("jay2")[1], push=0.6, up=0.3, dz=-0.1, side=-0.8)
    shot(w("i", 1, "jay2") - 0.02, j2b)

    # ---------------- MAD 19.96-23.48: hallway
    def hall(t):
        setmood("hall")

    def m1(S, t):
        hall(t)
        for j, i in enumerate((0, 3, 5, 2, 6)):
            c = D["crowd"][i]; c.at(HX - 10.5 + j * 2.6, 6.4 + 0.5 * (j % 2), (j - 2) * 5)
            c.idle(t, i, 0.4, armL=(78, -46), armR=(70, -46), head=(0, -2, 0)); c.face("angry")
        dancer_at(t, HX + 1.6, 8.0, -10)
        cam(S, t, sp("mad")[0], w("the", 1, "mad"), (HX - 4.0, -9.6, 5.4), (HX - 4.0, -8.0, 5.2), (HX - 4.2, 8.0, 4.0), lens=25, shake=0.015)
    shot(sp("mad")[0], m1)

    def m2(S, t):
        hall(t)
        for c, x, mi in ((D["t1"], HX + 6.6, 0), (D["t2"], HX + 9.8, 1)):
            c.at(x, 7.0, (x - HX - 8) * -4)
            c.idle(t, 7 + mi, 0.3, armL=(78, -46), armR=(62, -20), head=(0, -2, 0)); c.face("angry")
            m = D["mugs"][mi]; show(m, True); m.location = c.hand("R", 2.25) + Vector((0, -0.2, 0.5)); m.rotation_euler = (0, 0, 0)
        dancer_at(t, HX + 14.2, 7.6, -10)
        cam(S, t, w("the", 1, "mad"), w("the", 2, "mad"), (HX + 10.6, -7.4, 5.4), (HX + 10.4, -6.0, 5.2), (HX + 10.2, 8.0, 4.4), lens=26, shake=0.015)
    shot(w("the", 1, "mad") - 0.03, m2)

    def m3(S, t):
        hall(t)
        pr = D["principal"]; pr.at(HX + 19.0, 7.2, 0)
        pr.idle(t, 9, 0.3, armL=(32, -24), armR=(32, -24), head=(0, 8, 4 * math.sin(t * 2)))
        pr.face("sad")
        hug_sled(pr, 0, D["psled"], up=0.0)
        D["tag"].rotation_euler = (0.2 * math.sin(t * 3), 0, 0)
        dancer_at(t, HX + 22.6, 8.8, -12)
        hp = pr.head_pos()
        cam(S, t, w("the", 2, "mad"), sp("mad")[1], hp + Vector((2.0, -10.0, -0.6)), hp + Vector((1.8, -7.8, -0.8)), hp + Vector((1.6, 0, -1.4)), lens=28, shake=0.012)
    shot(w("the", 2, "mad") - 0.03, m3)

    # ---------------- REFRAIN 3: POV, the banks go back onto one heap (night, empty town)
    r3 = [x["s"] for x in S.scenes[12]["words"]]
    cuts3 = [sp("refrain3")[0]] + r3[1:]
    HEAP = Vector((10.0, 20.2, 0.0))

    def heap_r(t):
        n = sum(1 for x in r3 if t >= x + 0.25)
        return 1.6 + 0.45 * n + 0.45 * clamp((t - max([x for x in r3 if x <= t] or [0]) - 0.25) / 0.15) * (n < 5)

    def rf3(S, t, k):
        scene_A(t, "night", "clear")
        hr = heap_r(t)
        hp_ = D["heap"]; show(hp_, True); hp_.location = HEAP; hp_.scale = (hr * 1.25, hr, hr * 0.8)
        dancer_at(t, HEAP.x, HEAP.y, 200, z=hr * 0.8 - 0.1)
        D["spray"].colors("#FFFFFF", "#DCE6FA")
        if k == 3:
            D["spray"].at(t, r3[k] - 0.1, HEAP + Vector((-6.5, 1.0, 7.5)), Vector((9.0, -1.0, 2.0)), spread=1.0, g=12.0, life=0.6, size=0.7)
            top = HEAP + Vector((0, 0, hr * 0.8 + 2.6))
            cam(S, t, cuts3[3], cuts3[4], (17.0, 10.6, 2.0), (16.4, 11.4, 2.2), top, lens=26, shake=0.05, roll=5)
            return
        x0 = -6.0 + 2.0 * k
        pos = (x0, 23.0, 4.9); look = (x0 + 8.6, 23.6, 0.8)
        rl = (-6, 5, -4, 0, 6)[k]
        pov_cam(S, t, r3[k], pos, look, 24, rl, kick=0.5)
        tip = pov_shovel(S, t, r3[k], ground=0.5, mode="throw")
        dd = (HEAP + Vector((0, 0, hr)) - tip); dd.z = 0
        D["spray"].at(t, r3[k] + 0.2, tip + Vector((0, 0, 0.8)), dd * 1.3 + Vector((0, 0, 6.0)), spread=1.0, g=9.0, life=0.9, size=0.55)
    for k in range(5):
        shot(cuts3[k], lambda S, t, k=k: rf3(S, t, k))

    # ---------------- MOUNTAIN 25.46-28.74
    def snowball(S, t):
        scene_A(t, "night", "gone")
        t0 = sp("mountain")[0]
        r = 4.6
        xb = -14.0 + 4.2 * (t - t0)
        b = D["ball"]; show(b, True); b.location = (xb, RYC, r); b.scale = (r, r, r)
        b.rotation_euler = (0, (xb + 14) / r, 0)
        dj = D["dj"]; dancer_at(t, xb, RYC, -30, z=2 * r - 0.15, speed=1.3)
        c = toby_at(xb - r - 1.0, RYC - 2.6, 75, "determined")
        c.idle(t, 1, 0.3, armL=(88, 4), armR=(88, 4), lean=18 + 4 * math.sin(t * 6))
        c.walk(((t - t0) / 0.55) % 1.0, 0.5, arms=False, lean=18)
        c.pose(armL=(85, 0), armR=(85, 0), legL=c.lgL.rotation_euler.x * -57.3, legR=c.lgR.rotation_euler.x * -57.3, lean=18)
        cam(S, t, t0, w("one", 1, "mountain") - 0.05, (xb + 15.0, 7.0, 3.4), (xb + 13.0, 8.0, 3.8), (xb - 1.5, RYC, 5.6), lens=24, shake=0.02)
    shot(sp("mountain")[0], snowball)

    def tilt(S, t):
        setmood("cnight")
        show(D["mountain"], True)
        dancer_at(t, CX, 23.0, 0, z=25.6)
        c = toby_at(CX + 3.0, -14.5, -6, "neutral")
        c.idle(t, 1, 0.25, armR=(8, 8))
        shovel_stand(c, D["shovel"], "R", 0.05)
        t0 = w("right", 1, "mountain") - 0.12; t1 = w("door", 1, "mountain") + 0.05
        u = ease((t - t0) / (t1 - t0))
        hold = clamp((t - w("one", 1, "mountain")) / 0.6)
        p = Vector((CX + 3.6, -24.6 - 1.2 * hold, 3.4)).lerp(Vector((CX + 3.0, -36.0, 6.0)), u)
        g = Vector((CX + 2.8, -14.0, 2.2)).lerp(Vector((CX, 23.0, 26.5)), u)
        C(S, p, g, lerp(30, 28, u) + 34 * ease((t - (t1 - 0.55)) / 0.55), 0, 0.015, t)
        D["keyp_override"] = 260 if u < 0.5 else 60
    shot(w("one", 1, "mountain") - 0.05, tilt)

    # ---------------- JAY3 28.74-30.91
    def morning_c(t):
        setmood("morning")
        show(D["mountain"], True)
        D["sign_flip"].rotation_euler = (math.pi, 0, 0)

    def j3a(S, t):
        morning_c(t)
        dancer_at(t, CX, 23.0, 0, z=25.6)
        j = D["jay"]; j.at(CX - 2.0, -18.0, 180)
        j.idle(t, 3, 0.3, armL=(30, 8), armR=(30, 8), head=(0, -32, 0))
        hug_sled(j, 0) if t < sp("jay3")[0] + 0.3 else sled_on(0, (CX - 2.6, -16.6, 0.1), (0, 0, 0.3))
        c = toby_at(CX + 2.0, -18.0, 180)
        c.idle(t, 1, 0.2, armR=(8, 8), head=(0, -20, 0))
        shovel_stand(c, D["shovel"], "R", 0.05)
        cam(S, t, sp("jay3")[0], w("snow", 1, "jay3"), (CX + 0.4, -31.0, 3.0), (CX + 0.4, -29.0, 3.4), (CX, 10.0, 15.0), lens=22, shake=0.015)
        D["keyp_override"] = 60
    shot(sp("jay3")[0], j3a)

    def j3b(S, t):
        morning_c(t)
        dancer_at(t, CX, 23.0, 0, z=25.6)
        j = D["jay"]; j.at(CX - 2.0, -18.0, 180)
        j.idle(t, 3, 0.25, armL=(14, 10), armR=(14, 10), head=(0, -28, 0))
        j.face("shocked")
        sled_on(0, (CX - 2.8, -16.2, 0.1), (0, 0, 0.3))
        tn = w("snow", 2, "jay3")
        nod = math.sin(clamp((t - tn) / 0.35) * math.pi) * 16
        c = toby_at(CX + 2.0, -18.0, 180)
        c.idle(t, 1, 0.12, armR=(8, 8), head=(-18, -8 + nod, 0))
        shovel_stand(c, D["shovel"], "R", 0.05)
        cam(S, t, w("snow", 1, "jay3"), sp("jay3")[1], (CX + 0.2, -9.6, 9.6), (CX + 0.2, -10.6, 9.0), (CX + 0.0, -18.0, 4.4), lens=28, shake=0.015)
    shot(w("snow", 1, "jay3") - 0.03, j3b)

    # ---------------- HILL 30.91-32.59: everybody sledding, Dancer on the summit
    def surf(dx, y):
        a = 26 * math.sqrt(max(0.0, 1 - (dx / 21) ** 2 - ((y - 24) / 15) ** 2))
        b = 12 * math.sqrt(max(0.0, 1 - (dx / 15) ** 2 - ((y - 8) / 22) ** 2))
        return max(a, b, 0.0)

    def sled_ride(c, i, dx, s, t, sled=None, arms_up=True, face="grin"):
        """s 0..1 down the run (y 20 -> -24)."""
        y = lerp(19.0, -24.0, ease(s) * 0.4 + s * 0.6)
        z = surf(dx, y) + 0.05
        z2 = surf(dx, y - 0.5)
        pitch = math.degrees(math.atan2(z - z2, 0.5))
        o = sled_on(i, (CX + dx, y, z), (math.radians(pitch), 0, 0), sled)
        c.root.rotation_mode = 'XYZ'
        c.sit(CX + dx, y + 0.3, 0, seat=z + 0.05)
        c.root.rotation_euler = (math.radians(pitch), 0, 0)
        c.pose(armL=(150, 55), armR=(150, 55), legL=80, legR=80, head=(0, -10, 0)) if arms_up else c.pose(armL=(60, 10), armR=(60, 10), legL=80, legR=80)
        c.face(face)
        return o

    def hill(S, t):
        morning_c(t)
        dancer_at(t, CX, 23.0, 0, z=25.6)
        riders = [D["jay"]] + [D["crowd"][i] for i in (0, 1, 2, 3, 4, 5, 6)]
        lanes = (-6.0, 4.0, -1.5, 8.0, -9.0, 1.5, 6.0, -3.5)
        for k, c in enumerate(riders):
            s = ((t - 29.6) * 0.42 + k * 0.137) % 1.0
            sled_ride(c, k, lanes[k], s, t, face=("grin", "happy")[k % 2])
        c = toby_at(CX + 11.0, -21.0, -20, "happy")
        c.idle(t, 1, 0.2, armR=(10, 8), head=(-10, -6, 0))
        shovel_stand(c, D["shovel"], "R", 0.05)
        cam(S, t, sp("hill")[0], sp("hill")[1], (CX + 20.0, -34.0, 6.5), (CX + 18.0, -31.0, 6.5), (CX + 1.0, 4.0, 11.0), (CX + 2.0, 0.0, 9.0), lens=23, shake=0.015)
        D["keyp_override"] = 60
    shot(sp("hill")[0], hill)

    def principal(S, t):
        morning_c(t)
        dancer_at(t, CX, 23.0, 0, z=25.6)
        t0, t1 = sp("principal")
        s = 0.18 + 0.62 * clamp((t - t0 + 0.1) / (t1 - t0 + 0.3))
        pr = D["principal"]
        o = sled_ride(pr, 0, -2.0, s, t, sled=D["psled"], face="grin")
        show(D["psled"], True)
        D["tag"].rotation_euler = (math.radians(-70 + 25 * math.sin(t * 30)), 0, math.radians(15 * math.sin(t * 23)))
        for k, i in enumerate((3, 5)):
            sled_ride(D["crowd"][i], 1 + k, 6.0 + 4 * k, (s + 0.25 + 0.2 * k) % 1.0, t)
        hp = pr.head_pos()
        C(S, hp + Vector((4.6, -8.6, 1.0)), hp + Vector((0.2, -0.6, -0.6)), 28, -6, 0.04, t)
    shot(sp("principal")[0], principal)

    # ---------------- LOOP 33.84-37.29: next snow tonight, a bigger shovel
    def lp1(S, t):
        scene_A(t, "dusk", "bare", flakes=True, fl_center=(10, 16, 0))
        neighbours_march(t, x0=-25.0)
        c = toby_hook(t, big=True, yaw=160)
        dancer_at(t, 15.6, 13.4, 170)
        cam(S, t, sp("loop")[0], w("i", 1, "loop"), (14.0, 31.0, 13.0), (13.4, 29.8, 12.2), (8.0, 11.0, 2.6), lens=24, shake=0.015)
    shot(sp("loop")[0], lp1)

    def lp2(S, t):
        hook_cu(S, t, w("i", 1, "loop"), w("shovel", 1, "loop") + 0.4, big=True, tl=w("bigger", 1, "loop") - 0.12)
    shot(w("i", 1, "loop") - 0.02, lp2)

    shot(w("shovel", 1, "loop") + 0.4, lambda S, t: hook_wide(S, t, t - S.total, big=True))

    shots.sort(key=lambda x: x[0])
    return shots


def frame(S, t):
    reset(S, t)
    fn = D["shots"][0][1]
    for t0, f in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    apply_mood()
    apply_key()
