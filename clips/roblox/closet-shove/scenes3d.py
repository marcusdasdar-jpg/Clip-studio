"""Closet shove (TOBY'S CRAZY WORLD #9, SHOVE) – 3D scenes (Agent 2, Animator). Shot list with times: ANIMATOR.md.

World layout (studs, +z up). Most cameras look +y.
  H   the Christmas HALLWAY  x -10..10, y -14..8, ceiling z 12.5. Back wall (y 8), left to right: stair LANDING (x -10..-5, z 6.3,
      the Dancer dances up there), HALL TABLE (x -4..-0.6, top z 2.8) with a lamp and AUNT PAM'S RED PRESENT, the white HALL CLOSET
      DOOR (opening x 0.8..4.8, hinge on the left, opens toward -y), a small lit TREE in the back-right corner (8.6, 6.6).
      Left wall: STAIRS (x -10..-6.2) rising toward the back, garland on the rail. Right wall (x 10): FRONT DOOR y -5.2..-0.8 (wreath),
      outside (x > 10.2): snowy porch + yard on a blue Christmas evening.
  CL  INSIDE THE CLOSET  x -1.4..7.0, y 8.2..14.2, ceiling 9.6 (same coordinates, behind the back wall): coats on a rod (left),
      box stack + the present (back right), drum set (right), the Dancer's corner (centre back: rug, lamp, framed picture, pillow).
  BR  Toby's BEDROOM  x = 200 (bed, desk + homework, window: the Dancer dances in the snow outside).
Fixed cast (cast.py): Toby ("I"), Dancer (always dancing somewhere). Extras: Mom (teal, broom), AUNT PAM (new:
berry sweater, curly ginger hair, pearls, long red coat), cousins Ben + Ruby (air-mattress looks + winter beanies, scale 0.82).

SYSTEMS (all in this file, no engine changes except the new `sideeye` face):
  ClosetDoor  slab mesh (14 x 22 grid) re-shaped every frame: BULGE = the panel bows toward the hall like a pillow (one step per SHOVE),
              grooved panels drawn in the material from object x/z (they follow the bulge), brass knob (+ jiggle + motion marks),
              hinges (+ creak marks), light strip + the Dancer's neon shoes under the door, things poking out of the gap
              (sock, drumstick, pillow, coat sleeve, sled runner, red coat sleeve).
  Slams       every SHOVE ends in a SLAM: door shut, bulge step + wobble, camera jolt, puff of dust + confetti from the seam.
  POV         both open palms (green sleeves, white cuffs) in camera space push the thing in / press the door; one reaching arm
              for refrain 5; Toby's own shoulder for the POV shoulder slam.
"""
from blox import *
from cast import Toby, Dancer, dance
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

D = {}
GREEN, GREEN_D, MUSTARD, SKIN = "#2F7A47", "#24613A", "#E0A526", "#F5CDA6"
SNOW = "#EEF3F8"
BRASS = "#D9A93A"
DOORC, GROOVE = "#F6F0E4", "#CDBF9F"
PRED, PGOLD = "#D41E2A", "#F4C23C"
CZ = 12.5                                  # hall ceiling
WY = 8.0                                   # back wall (closet wall)
HX0, HX1 = 0.8, 4.8                        # closet door opening
DW, DH, DT, DZ = 4.0, 8.0, 0.24, 0.3       # door leaf width / height / thickness / bottom gap
DY = WY - 0.12                             # door leaf centre plane
DFRONT = DY - DT / 2                       # door front face (flat)
CX0, CX1, CY0, CY1, CH = -1.4, 7.0, 8.2, 14.2, 9.6
LAND_Z = 6.3
TREE = (8.6, 6.6)
PRES_TABLE = Vector((-2.3, 7.25, 2.8))
PRES_CL = Vector((5.8, 13.2, 3.0))
BRX = 200.0
FD_Y0, FD_Y1 = -5.2, -0.8                  # front door (right wall x 10)
PANELS = ((0.42, 1.82, 0.75, 3.55), (2.18, 3.58, 0.75, 3.55), (0.42, 1.82, 4.35, 7.35), (2.18, 3.58, 4.35, 7.35))


# =============================================================================== small helpers
def bx(x0, x1, y0, y1, z0, z1, m, bev=0.0, name="b"):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bev, name=name)


def uniq(hexcol, rough=0.45, emit=0.0):
    return mat(hexcol, rough, emit=emit).copy()


def set_emit(m, e):
    b = m.node_tree.nodes["Principled BSDF"]
    if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = e


def mesh_obj(verts, faces, m, name):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat(m) if isinstance(m, str) else m)
    return o


def recenter(o, c):
    c = Vector(c); o.data.transform(Matrix.Translation(o.location - c)); o.location = c
    return o


def grp(name, parts):
    """Empty parent with the given objects as children (keeps their world placement relative to the origin)."""
    p = empty((0, 0, 0), name=name)
    for o in parts: o.parent = p
    return p


def gable(xc, yc, w, d, z0, rh, m, name="roof"):
    hw, hd = w / 2, d / 2
    v = [(xc - hw, yc - hd, z0), (xc + hw, yc - hd, z0), (xc + hw, yc + hd, z0), (xc - hw, yc + hd, z0),
         (xc - hw, yc, z0 + rh), (xc + hw, yc, z0 + rh)]
    f = [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
    return mesh_obj(v, f, m, name)


def wall_x(y, x0, x1, h, holes, col, name="wall", th=0.4):
    """Wall along x at y. holes = [(hx0, hx1, hz0, hz1)]."""
    xs = sorted({x0, x1} | {v for hx0, hx1, _, _ in holes for v in (hx0, hx1)})
    P = []
    for xa, xb in zip(xs, xs[1:]):
        cuts = sorted([(hz0, hz1) for hx0, hx1, hz0, hz1 in holes if hx0 <= xa and xb <= hx1])
        zs = [0.0]
        for hz0, hz1 in cuts: zs += [hz0, hz1]
        zs.append(h)
        for za, zb in zip(zs[0::2], zs[1::2]):
            if zb - za > 1e-3: P.append(bx(xa, xb, y - th / 2, y + th / 2, za, zb, col))
    return join(P, name)


def wall_y(x, y0, y1, h, holes, col, name="wall", th=0.4):
    ys = sorted({y0, y1} | {v for hy0, hy1, _, _ in holes for v in (hy0, hy1)})
    P = []
    for ya, yb in zip(ys, ys[1:]):
        cuts = sorted([(hz0, hz1) for hy0, hy1, hz0, hz1 in holes if hy0 <= ya and yb <= hy1])
        zs = [0.0]
        for hz0, hz1 in cuts: zs += [hz0, hz1]
        zs.append(h)
        for za, zb in zip(zs[0::2], zs[1::2]):
            if zb - za > 1e-3: P.append(bx(x - th / 2, x + th / 2, ya, yb, za, zb, col))
    return join(P, name)


def star_mesh(R, r, th, m, name, points=5):
    n = points * 2; ring = []
    for i in range(n):
        a = math.pi / 2 + i * math.pi / points
        rr = R if i % 2 == 0 else r
        ring.append((rr * math.cos(a), rr * math.sin(a)))
    verts = [(x, -th / 2, z) for x, z in ring] + [(x, th / 2, z) for x, z in ring] + [(0, -th, 0), (0, th, 0)]
    cf, cb = 2 * n, 2 * n + 1
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces += [(cf, j, i), (cb, n + i, n + j), (i, j, n + j, n + i)]
    return mesh_obj(verts, faces, m, name)


def world_sky():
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
    D["skym"] = (ins[0], ins[1])


def bloom():
    try:
        sc = bpy.context.scene
        ng = bpy.data.node_groups.new("bloom", "CompositorNodeTree")
        sc.compositing_node_group = ng
        N = ng.nodes; L = ng.links
        rl = N.new("CompositorNodeRLayers"); gl = N.new("CompositorNodeGlare"); out = N.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        gl.inputs["Type"].default_value = "Bloom"
        gl.inputs["Threshold"].default_value = 1.0
        gl.inputs["Strength"].default_value = 0.5
        gl.inputs["Size"].default_value = 0.5
        L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], out.inputs[0])
        sc.render.use_compositing = True
    except Exception as e:
        print("[closet-shove] no bloom:", e)


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy)); return l


# =============================================================================== camera
ROOMS = {"H": ((-9.6, 9.6), (-13.6, 7.55), (0.4, 12.1)),
         "CL": ((CX0 + 0.35, CX1 - 0.35), (7.2, CY1 - 0.35), (0.4, CH - 0.3)),
         "BR": ((BRX - 7.6, BRX + 7.6), (-30.0, 7.6), (0.5, 10.6))}


def C(S, p, g, lens=30, roll=0.0, shake=0.0, t=0.0):
    p = Vector(p)
    r = ROOMS.get(D.get("room"))
    if r:
        p.x = clamp(p.x, *r[0]); p.y = clamp(p.y, *r[1]); p.z = clamp(p.z, *r[2])
    S.cam(p, Vector(g), lens, roll=roll, shake=shake, t=t)
    D["tgt"] = Vector(g)
    D["camargs"] = (p, Vector(g), lens, roll, shake, t)


def cam(S, t, t0, t1, p0, p1, g0, g1=None, lens=30, lens1=None, shake=0.0, roll=0.0, roll1=None):
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = 0.5 * u + 0.5 * ease(u)
    p = Vector(p0).lerp(Vector(p1), u); g = Vector(g0).lerp(Vector(g0 if g1 is None else g1), u)
    C(S, p, g, lerp(lens, lens1 or lens, u), lerp(roll, roll if roll1 is None else roll1, u), shake, t)


def cam_face(S, t, c, dist, lens=40, t0=0.0, t1=1.0, push=0.0, up=0.15, side=0.0, dz=-0.35, shake=0.0, roll=0.0):
    hp = c.head_pos(); fd = c.face_dir(); fd.z = 0
    if fd.length < 1e-3: fd = Vector((0, -1, 0))
    fd.normalize()
    sv = fd.cross(Vector((0, 0, 1)))
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = 0.5 * u + 0.5 * ease(u)
    d = dist - push * u
    C(S, hp + fd * d + Vector((0, 0, up)) + sv * side, hp + Vector((0, 0, dz)) + sv * side * 0.35, lens, roll, shake, t)


def bump(t, t0, k=9.0, a=0.06):
    return a * math.exp(-max(0.0, t - t0) * k) * (t >= t0)


def kick(t, t0, a=0.1):
    D["kick"] = max(D.get("kick", 0.0), bump(t, t0, 13, a))


def apply_kick(S):
    k = D.get("kick", 0.0)
    if not k or not D.get("camargs"): return
    p, g, lens, roll, shake, t = D["camargs"]
    f = (g - p).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    p = p + r * (0.5 * k * math.sin(t * 90)) + u * (0.9 * k * math.cos(t * 77)) + f * 1.0 * k
    S.cam(p, g, lens, roll=roll + 30 * k * math.sin(t * 61), shake=shake, t=t)


def yaw_to(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))


def fvec(yaw):
    a = math.radians(yaw); return Vector((math.sin(a), -math.cos(a), 0.0))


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


def body(c, loc):
    """World point from a figure's hip-local coordinates (-y = forward)."""
    return c._chain(c.root, c.hip) @ Vector(loc)


def hand_c(c, side):
    sh = c.shR if side == "R" else c.shL
    return c._chain(c.root, c.hip, sh) @ Vector((0, 0, -1.68))


def nod(t, t0, a=14, dur=0.45):
    return a * math.sin(math.pi * clamp((t - t0) / dur)) if t >= t0 else 0.0


def face_cam(o, S, p, spin=0.0):
    d = S.camera.matrix_basis.translation - Vector(p)
    if d.length < 1e-4: return
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), spin)


# =============================================================================== the CLOSET DOOR
def door_mat():
    """Cream door with four grooved panels drawn from object x/z (they follow the bulge, which only moves y)."""
    m = bpy.data.materials.new("cdoor_m"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.38
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    X, Z = sep.outputs["X"], sep.outputs["Z"]

    def op(kind, a, b_=None, v=None):
        n = N.new("ShaderNodeMath"); n.operation = kind
        L.new(a, n.inputs[0])
        if b_ is not None: L.new(b_, n.inputs[1])
        else: n.inputs[1].default_value = v
        return n.outputs[0]

    def rect(x0, x1, z0, z1):
        a = op('MULTIPLY', op('GREATER_THAN', X, v=x0), op('LESS_THAN', X, v=x1))
        b2 = op('MULTIPLY', op('GREATER_THAN', Z, v=z0), op('LESS_THAN', Z, v=z1))
        return op('MULTIPLY', a, b2)

    tot = None; inner = None
    for (x0, x1, z0, z1) in PANELS:
        g = op('SUBTRACT', rect(x0, x1, z0, z1), rect(x0 + 0.13, x1 - 0.13, z0 + 0.13, z1 - 0.13))
        tot = g if tot is None else op('ADD', tot, g)
        ii = rect(x0 + 0.13, x1 - 0.13, z0 + 0.13, z1 - 0.13)
        inner = ii if inner is None else op('ADD', inner, ii)
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    ins = [i for i in mx.inputs if i.type == 'RGBA']
    ins[0].default_value = (*srgb(DOORC), 1); ins[1].default_value = (*srgb(GROOVE), 1)
    L.new(tot, mx.inputs[0])
    mx2 = N.new("ShaderNodeMix"); mx2.data_type = 'RGBA'
    ins2 = [i for i in mx2.inputs if i.type == 'RGBA']
    L.new([o for o in mx.outputs if o.type == 'RGBA'][0], ins2[0]); ins2[1].default_value = (*srgb("#EFE6D3"), 1)
    L.new(op('MULTIPLY', inner, v=0.6), mx2.inputs[0])
    L.new([o for o in mx2.outputs if o.type == 'RGBA'][0], b.inputs["Base Color"])
    bm_ = N.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.6; bm_.inputs["Distance"].default_value = 0.05
    L.new(op('MULTIPLY', tot, v=-1.0), bm_.inputs["Height"]); L.new(bm_.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*srgb(DOORC), 1)
    return m


class ClosetDoor:
    def __init__(self):
        self.b = 0.0; self.ang = 0.0          # defaults so a render part can start mid-clip
        nx, nz = 14, 22
        xs = np.linspace(0, DW, nx + 1); zs = np.linspace(0, DH, nz + 1)
        verts, faces = [], []

        def idx(f, i, k): return f * (nx + 1) * (nz + 1) + i * (nz + 1) + k
        for f, y in ((0, -DT / 2), (1, DT / 2)):
            for x in xs:
                for z in zs:
                    verts.append((x, y, z))
        for i in range(nx):
            for k in range(nz):
                faces.append((idx(0, i, k), idx(0, i + 1, k), idx(0, i + 1, k + 1), idx(0, i, k + 1)))
                faces.append((idx(1, i, k), idx(1, i, k + 1), idx(1, i + 1, k + 1), idx(1, i + 1, k)))
        loop = [(i, 0) for i in range(nx)] + [(nx, k) for k in range(nz)] + [(i, nz) for i in range(nx, 0, -1)] + [(0, k) for k in range(nz, 0, -1)]
        for j in range(len(loop)):
            i0, k0 = loop[j]; i1, k1 = loop[(j + 1) % len(loop)]
            faces.append((idx(0, i0, k0), idx(1, i0, k0), idx(1, i1, k1), idx(0, i1, k1)))
        me = bpy.data.meshes.new("cdoor"); me.from_pydata(verts, [], faces); me.update()
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        self.me = me
        self.piv = empty((HX0, DY, DZ), name="cdoor_piv"); self.piv.rotation_mode = 'XYZ'
        self.o = bpy.data.objects.new("cdoor", me); bpy.context.collection.objects.link(self.o)
        self.o.data.materials.append(door_mat()); self.o.parent = self.piv
        U = np.array(verts, dtype=np.float64); self.U = U
        px = np.sin(np.pi * np.clip(U[:, 0] / DW, 0, 1)) ** 0.8
        pz = np.sin(np.pi * np.clip(U[:, 2] / DH, 0, 1)) ** 0.8
        self.prof = px * pz
        self.front = U[:, 1] < 0
        # knob (rose, shaft, ball) – a group that can jiggle
        self.knob = empty((DW - 0.48, -DT / 2, 3.75), self.piv, "cknob"); self.knob.rotation_mode = 'XYZ'
        bm_ = D["brass_m"]
        cyl(0.3, 0.06, (0, -0.03, 0), bm_, 20, 0.01, rot=(math.pi / 2, 0, 0), parent=self.knob)
        cyl(0.08, 0.3, (0, -0.18, 0), bm_, 10, 0.0, rot=(math.pi / 2, 0, 0), parent=self.knob)
        ball(0.27, (0, -0.4, 0), bm_, parent=self.knob)
        self.hinges = []
        for z in (1.2, 4.0, 6.8):
            h = box((0.22, 0.08, 0.75), (0.06, -DT / 2 - 0.04, z), bm_, 0.02, parent=self.piv, name="chinge")
            self.hinges.append(h)
        # motion / creak marks (white dashes)
        self.marks = [box((0.08, 0.04, 0.42), (0, 0, -80), mat("#FFFFFF", 0.4, emit=1.2), 0.03, name=f"cmark{i}") for i in range(6)]
        for o in self.marks: o.rotation_mode = 'XYZ'

    def disp(self, b, x, z):
        px = math.sin(math.pi * clamp(x / DW)) ** 0.8; pz = math.sin(math.pi * clamp(z / DH)) ** 0.8
        return b * px * pz

    def set(self, ang, b):
        self.piv.rotation_euler = (0, 0, -math.radians(ang))
        V = self.U.copy()
        V[:, 1] -= b * self.prof * np.where(self.front, 1.0, 0.82)
        self.me.vertices.foreach_set("co", V.astype(np.float32).ravel()); self.me.update()
        kz = 3.75
        self.knob.location = (DW - 0.48, -DT / 2 - self.disp(b, DW - 0.48, kz), kz)
        self.b = b; self.ang = ang

    def to_world(self, lx, ly, lz):
        return self.piv.matrix_basis @ Vector((lx, ly, lz))

    def front_pt(self, x, z, off=0.0):
        """World point on the (bulged) front face at door-local x, z (+off toward the hall)."""
        return self.to_world(x, -DT / 2 - self.disp(self.b, x, z) - off, z - 0.0)


# =============================================================================== POV (hands, arm, shoulder)
def build_pov():
    """Push hands: palm facing AWAY from the camera (local -z), fingers up (local +y), sleeve back toward the camera (+z)."""
    D["pov"] = {}
    for sd in ("L", "R"):
        sx = 1 if sd == "R" else -1
        h = empty((0, 0, -80), name="povo_" + sd); h.rotation_mode = 'QUATERNION'
        box((0.72, 0.66, 0.26), (0, 0, 0.0), SKIN, 0.08, parent=h)                                       # palm / back of the hand
        for k in range(4):                                                                                 # fingers (up)
            box((0.15, 0.5 - 0.07 * abs(k - 1.5), 0.2), (-0.26 + k * 0.173, 0.55 - 0.035 * abs(k - 1.5), -0.02), SKIN, 0.05, parent=h)
        box((0.2, 0.42, 0.2), (-sx * 0.47, 0.12, -0.02), SKIN, 0.05, rot=(0, 0, sx * 0.6), parent=h)    # thumb (inner side)
        box((0.8, 0.74, 0.16), (0, -0.12, 0.3), "#FFFFFF", 0.03, parent=h)                                # cuff stripe
        box((0.7, 0.66, 6.0), (0, -0.12, 3.38), GREEN, 0.06, parent=h)                                    # sleeve
        D["pov"][sd] = h
    sh = empty((0, 0, -80), name="povshoulder"); sh.rotation_mode = 'QUATERNION'
    box((2.2, 1.0, 1.1), (0, 0, 0), GREEN, 0.18, parent=sh)                       # hoodie shoulder block
    box((0.36, 1.04, 1.14), (0.5, 0, 0), "#FFFFFF", 0.04, parent=sh)              # the white hoodie stripe
    D["povsh"] = sh
    for p in list(D["pov"].values()) + [sh]: show(p, False)


def show_pov(on):
    for p in list(D["pov"].values()) + [D["povsh"]]: show(p, on)


def pov_open(S, side, palm, spread=1.4, down=2.5, back=0.6, tilt=0.0):
    """POV push hand with its palm centre at `palm`, sleeve back to an off-frame shoulder."""
    M = S.camera.matrix_basis
    sh = M @ Vector(((-spread if side == "L" else spread), -down, back))
    palm = Vector(palm)
    z = (sh - palm).normalized()
    up = M.to_3x3() @ Vector((math.sin(tilt) * (1 if side == "R" else -1), math.cos(tilt), 0))
    y = (up - z * up.dot(z)).normalized()
    x = y.cross(z)
    h = D["pov"][side]; show(h, True)
    h.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion(); h.location = palm
    return palm


def pov_shoulder(S, P):
    """Toby's own shoulder (green hoodie) in the lower-right corner, centred at P (world)."""
    M = S.camera.matrix_basis
    o = D["povsh"]; show(o, True)
    o.rotation_quaternion = M.to_quaternion() @ Quaternion((0, 0, 1), math.radians(-12))
    o.location = Vector(P)


def cam_pt(S, x, y, d):
    """World point at camera-space (x right, y up) at depth d."""
    return S.camera.matrix_basis @ Vector((x, y, -d))


# =============================================================================== PUFF (dust + confetti from the door seam)
def build_puff(n=26):
    rs = random.Random(9)
    cols = ("#EFE4CC", "#FFFFFF", "#E8DCC0", "#FF5A5A", "#FFD34A", "#5AC8FF", "#7CE07C", "#C77DFF")
    D["puff"] = []
    for i in range(n):
        c = cols[i % len(cols)]
        if i % 8 < 3:
            o = ball(rs.uniform(0.1, 0.16), (0, 0, -80), mat(c, 0.7, emit=0.3), name=f"dust{i}")
        else:
            o = box((0.2, 0.04, 0.26), (0, 0, -80), mat(c, 0.4), 0.0, name=f"conf{i}")
        o.rotation_mode = 'XYZ'
        v = Vector((rs.uniform(-1, 1), rs.uniform(-1.2, -0.2), rs.uniform(-0.6, 1)))
        D["puff"].append((o, v, rs.uniform(0, 6.28), rs.uniform(0, 1)))
        o.hide_render = True


def puff_at(t, t0, line0, line1, out=Vector((0, -1, 0)), dur=0.42, s=1.0):
    """Burst from the seam between line0 and line1 (world points), flying toward `out` (+ sideways)."""
    u = (t - t0) / dur
    if not (0 <= u < 1): return
    out = Vector(out).normalized()
    side = out.cross(Vector((0, 0, 1))).normalized()
    for o, v, ph, a in D["puff"]:
        base = Vector(line0).lerp(Vector(line1), a)
        d = out * (0.4 + 1.4 * abs(v.y)) + side * v.x * 0.9 + Vector((0, 0, v.z * 0.7))
        o.location = base + d * (eout(u) * 2.2 * s) + Vector((0, 0, -1.6 * u * u))
        o.rotation_euler = (ph + u * 8, ph * 2 + u * 6, u * 4)
        k = (1 - u) * s
        o.scale = (max(0.05, k), max(0.05, k), max(0.05, k))
        o.hide_render = False


# =============================================================================== SETS
def snowy_pine(x, y, s, P):
    P.append(cyl(0.45 * s, 2.0 * s, (x, y, 1.0 * s), "#5A3A22", 8, 0.0))
    for r, z in ((2.8, 3.0), (2.1, 5.0), (1.3, 6.8)):
        P.append(cone(r * s, 0.0, 2.6 * s, (x, y, z * s), "#24503A", 10))
        P.append(cone(r * s * 0.72, 0.0, 0.9 * s, (x, y, (z + 0.75) * s), SNOW, 10))


def wreath(loc, face=-1, name="wreath", s=1.0):
    p = empty(loc, name=name)
    rx = math.pi / 2
    torus(0.95 * s, 0.32 * s, (0, 0, 0), "#2F6B3A", rot=(rx, 0, 0), parent=p, seg=24, mseg=8)
    torus(0.8 * s, 0.16 * s, (0, face * 0.18 * s, 0), "#3E8A4A", rot=(rx, 0, 0), parent=p, seg=24, mseg=6)
    for i in range(10):
        a = i * 0.628 + 0.3
        ball(0.11 * s, (math.cos(a) * 0.98 * s, face * 0.3 * s, math.sin(a) * 0.98 * s), "#E21B2B", parent=p)
    for sx in (-1, 1):
        box((0.6 * s, 0.12, 0.36 * s), (sx * 0.32 * s, face * 0.35 * s, -0.82 * s), "#D8262A", 0.08, rot=(0, sx * 0.35, 0), parent=p)
    box((0.24 * s, 0.14, 0.24 * s), (0, face * 0.38 * s, -0.82 * s), "#B3141F", 0.06, parent=p)
    return p


def garland(p0, p1, n, sag, y_out=0.0, P=None, bows=True):
    P = [] if P is None else P
    p0, p1 = Vector(p0), Vector(p1)
    for i in range(n):
        u = i / (n - 1)
        q = p0.lerp(p1, u) + Vector((0, 0, -sag * math.sin(math.pi * u)))
        P.append(ball(0.3, q, "#2F6B3A" if i % 2 else "#3E8A4A"))
        if i % 3 == 1: P.append(ball(0.12, q + Vector((0, y_out, -0.2)), mat(("#FFD34A", "#FF6B6B", "#6BD1FF")[i % 3], 0.3, emit=3.0)))
    if bows:
        for q in (p0, p1):
            P.append(box((0.55, 0.14, 0.34), q + Vector((0, y_out, 0)), "#D8262A", 0.08))
    return P


def stair_top(y):
    return clamp((y + 3.6) / 0.85 + 1, 0, 9) * 0.7


def build_hall():
    WALL, WAIN, TRIM, EXT = "#F3E2C0", "#3E6B55", "#FFFFFF", "#BCCDE0"
    floor((20.4, 22.4), (0, -3.0, 0.03), planks("#C99A62", "#B9874F"))
    floor((400, 400), (0, 0, -0.02), mat(SNOW, 0.85))
    bx(-2.4, 6.2, -9.0, 5.4, 0.03, 0.09, "#B5473A", 0.02, name="runner")
    bx(-2.0, 5.8, -8.6, 5.0, 0.09, 0.1, "#C95B4A", 0.0, name="runner_in")
    wall_x(WY, -10.2, 10.2, CZ, [(HX0, HX1, 0.0, 8.4)], WALL, "wall_hback")
    wall_y(10.0, -14.2, WY + 0.2, CZ, [(FD_Y0, FD_Y1, 0.0, 8.2)], WALL, "wall_hr")
    bx(-10.2, -9.8, -14.2, WY + 0.2, 0, CZ, WALL, name="wall_hl")
    bx(-10.2, 10.2, -14.4, -14.0, 0, CZ, WALL, name="wall_hfront")
    bx(-10.4, 10.4, -14.4, WY + 0.4, CZ, CZ + 0.3, "#FFF6E6", name="ceil_h")
    P = [bx(-5.0, HX0 - 0.3, WY - 0.36, WY - 0.2, 0, 3.0, WAIN), bx(HX1 + 0.3, 9.8, WY - 0.36, WY - 0.2, 0, 3.0, WAIN),
         bx(9.64, 9.8, -14, FD_Y0 - 0.3, 0, 3.0, WAIN), bx(9.64, 9.8, FD_Y1 + 0.3, WY - 0.2, 0, 3.0, WAIN),
         bx(-5.0, HX0 - 0.3, WY - 0.42, WY - 0.2, 3.0, 3.2, TRIM), bx(HX1 + 0.3, 9.8, WY - 0.42, WY - 0.2, 3.0, 3.2, TRIM),
         bx(9.58, 9.8, -14, FD_Y0 - 0.3, 3.0, 3.2, TRIM), bx(9.58, 9.8, FD_Y1 + 0.3, WY - 0.2, 3.0, 3.2, TRIM)]
    join(P, "wainscot")
    # closet door frame (white trim) + garland over it
    join([bx(HX0 - 0.32, HX0, WY - 0.36, WY - 0.1, 0, 8.7, TRIM, 0.03), bx(HX1, HX1 + 0.32, WY - 0.36, WY - 0.1, 0, 8.7, TRIM, 0.03),
          bx(HX0 - 0.32, HX1 + 0.32, WY - 0.36, WY - 0.1, 8.4, 8.72, TRIM, 0.03)], "cframe")
    join(garland((HX0 - 0.3, WY - 0.5, 9.2), (HX1 + 0.3, WY - 0.5, 9.2), 13, 0.7, -0.25), "cgarland")
    # stairs + landing on the left
    P = []
    for k in range(9):
        y0 = -3.6 + k * 0.85
        P.append(bx(-9.8, -6.2, y0, 4.0, 0, (k + 1) * 0.7 - 0.12, "#F2EEE6"))
        P.append(bx(-9.8, -6.1, y0 - 0.06, 4.0, (k + 1) * 0.7 - 0.12, (k + 1) * 0.7, "#A8743F", 0.02))
    P.append(bx(-9.8, -5.0, 4.0, WY - 0.2, 0, LAND_Z - 0.12, "#F2EEE6"))
    P.append(bx(-9.8, -4.9, 3.9, WY - 0.2, LAND_Z - 0.12, LAND_Z, "#A8743F", 0.02))
    P.append(bx(-5.1, -4.95, 4.0, WY - 0.2, 0, 3.0, WAIN))
    join(P, "stairs")
    R = [bx(-6.45, -6.05, -3.95, -3.55, 0, 3.4, "#7A4A2A", 0.05), ball(0.3, (-6.25, -3.75, 3.55), "#A8743F")]
    for k in range(9):
        y = -3.6 + k * 0.85 + 0.42
        zt = (k + 1) * 0.7
        R.append(cyl(0.07, 2.6, (-6.25, y, zt + 1.3), "#FFFFFF", 6, 0.0))
    for y in np.arange(4.3, 7.8, 0.75):
        R.append(cyl(0.07, 2.6, (-5.1, y, LAND_Z + 1.3), "#FFFFFF", 6, 0.0))
    R.append(bx(-5.25, -4.95, 3.9, WY - 0.2, LAND_Z + 2.55, LAND_Z + 2.8, "#7A4A2A", 0.04))
    join(R, "balusters")
    hr = cyl(1, 1, (0, 0, 0), "#7A4A2A", 12, 0.0, name="rail")
    place_between(hr, (-6.25, -3.75, 3.4), (-6.25, 4.0, LAND_Z + 2.7), 0.14)
    G = garland((-6.25, -3.4, 3.7), (-6.25, 4.0, LAND_Z + 2.9), 16, 0.5, 0.0, bows=True)
    G = garland((-5.1, 4.1, LAND_Z + 3.0), (-5.1, 7.6, LAND_Z + 3.0), 6, 0.35, 0.0, G, bows=False)
    join(G, "stairgarland")
    # hall table + lamp + bowl (present placed per frame)
    join([bx(-4.0, -0.6, 6.85, 7.75, 2.55, 2.8, "#8A5A34", 0.04)] +
         [bx(x - 0.12, x + 0.12, y - 0.12, y + 0.12, 0, 2.55, "#6B4426") for x in (-3.8, -0.8) for y in (7.0, 7.6)] +
         [bx(-3.9, -0.7, 6.95, 7.65, 1.0, 1.12, "#7A4A2A")], "htable")
    join([cyl(0.32, 0.2, (-3.55, 7.35, 2.9), "#C8653A", 14, 0.03), cyl(0.06, 1.1, (-3.55, 7.35, 3.5), "#3A3A3A", 6, 0.0),
          cone(0.62, 0.36, 0.75, (-3.55, 7.35, 4.35), mat("#FFE2A8", 0.5, emit=1.6), 20)], "tlamp")
    addlight("H", point_light((-3.4, 6.8, 4.1), "#FFC77A", 120, 0.4))
    # mirror/picture over the table
    join([bx(-3.7, -1.0, WY - 0.3, WY - 0.2, 5.0, 7.6, "#E8C26A", 0.03), bx(-3.45, -1.25, WY - 0.33, WY - 0.29, 5.25, 7.35, "#9CC8F0")], "hpic")
    # small Christmas tree in the back-right corner + lights + star + presents (blue/green/yellow only)
    TX, TY = TREE
    P = [cyl(0.3, 1.0, (TX, TY, 0.5), "#5A3A22", 8, 0.0), cyl(1.6, 0.1, (TX, TY, 0.08), "#E8E0D0", 20, 0.02)]
    for r, z, h in ((1.45, 1.8, 2.4), (1.15, 3.3, 2.1), (0.8, 4.6, 1.7)):
        P.append(cone(r, 0.0, h, (TX, TY, z), "#1F5E3A", 12))
    rs = random.Random(3)
    for i in range(9):
        z = rs.uniform(1.2, 4.8); rr = 1.45 * (1 - (z - 0.6) / 4.9) * 0.95
        a = rs.uniform(math.pi * 0.7, math.pi * 1.9)
        P.append(ball(0.17, (TX + rr * math.cos(a), TY + rr * math.sin(a), z), ("#E8B640", "#3B82F6", "#F2F2F2")[i % 3]))
    for (dx, dy, sz, c, rib) in ((-1.0, -1.3, 0.8, "#3B82F6", "#FFFFFF"), (0.5, -1.5, 0.65, "#22B573", "#F2C230")):
        P += [box((sz, sz, sz * 0.8), (TX + dx, TY + dy, sz * 0.4 + 0.05), c, 0.05),
              box((sz + 0.04, 0.14, sz * 0.8 + 0.04), (TX + dx, TY + dy, sz * 0.4 + 0.05), rib, 0.0)]
    join(P, "xtree")
    bulbs = []
    for i in range(22):
        z = 1.0 + i * 0.18; rr = 1.45 * (1 - (z - 0.6) / 4.9) * 0.98
        a = i * 1.1 + math.pi
        bulbs.append(ball(0.09, (TX + rr * math.cos(a), TY + rr * math.sin(a), z), mat(("#FFD34A", "#FF6B6B", "#6BD1FF", "#9BE36B")[i % 4], 0.3, emit=4.5)))
    join(bulbs, "treelights")
    s5 = star_mesh(0.45, 0.2, 0.15, mat("#FFD34A", 0.3, emit=6.0), "treestar", 5); s5.location = (TX, TY, 5.7)
    addlight("TREE", point_light((TX - 1.6, TY - 2.0, 3.6), "#FFB060", 420, 1.0))
    # front door (right wall), wreath inside, sidelight panel
    join([bx(9.6, 9.95, FD_Y0 - 0.3, FD_Y0, 0, 8.5, TRIM, 0.03), bx(9.6, 9.95, FD_Y1, FD_Y1 + 0.3, 0, 8.5, TRIM, 0.03),
          bx(9.6, 9.95, FD_Y0 - 0.3, FD_Y1 + 0.3, 8.2, 8.5, TRIM, 0.03)], "fdframe")
    fp = empty((10.0, FD_Y1, 0), name="fdoor"); fp.rotation_mode = 'XYZ'
    L_ = FD_Y1 - FD_Y0
    bx(-0.12, 0.12, -L_, 0, 0, 8.2, "#8E2B2B", 0.04).parent = fp
    for (y0, y1, z0, z1) in ((0.4, 2.0, 0.7, 3.4), (2.4, 4.0, 0.7, 3.4)):
        bx(-0.18, -0.12, y0 - L_, y1 - L_, z0, z1, "#7A2424", 0.02).parent = fp
    w = wreath((0, 0, 0), -1, "fwreath", 0.95); w.parent = fp; w.location = (-0.35, -2.2, 5.6); w.rotation_euler = (0, 0, -math.pi / 2)
    ball(0.24, (-0.32, -3.9, 3.7), D["brass_m"], parent=fp)
    D["fdoor"] = fp
    garland((9.5, FD_Y0 - 0.3, 9.0), (9.5, FD_Y1 + 0.3, 9.0), 12, 0.6, 0.0, P := [], bows=True)
    join(P, "fdgarland")
    # ceiling lamp
    cyl(0.05, 1.0, (1.0, -7.0, CZ - 0.5), "#222222", 6, 0.0)
    cone(1.1, 0.35, 0.8, (1.0, -7.0, CZ - 1.3), "#E0A526")
    ball(0.32, (1.0, -7.0, CZ - 1.7), mat("#FFE7A0", 0.3, emit=5.0))
    # front wall: picture + coat hooks (rarely seen)
    join([bx(-6.0, -2.0, -13.98, -13.9, 5.0, 8.0, "#E8C26A", 0.03), bx(-5.7, -2.3, -13.92, -13.86, 5.3, 7.7, "#F28B82")], "fpic")
    addlight("H", area_light((0.5, -3.0, CZ - 0.3), (0.5, 1.0, 0), 3200, 12, "#FFE2C0"))
    addlight("H", point_light((1.0, -7.0, CZ - 2.2), "#FFC27A", 380, 0.8))
    addlight("H", area_light((0.0, -12.5, 8.0), (1.5, 2.0, 3.0), 1100, 10, "#FFE6CC"))
    addlight("H", area_light((2.8, 2.0, CZ - 0.4), (2.8, WY, 3.0), 900, 6, "#FFEAD0"))
    addlight("H", point_light((-7.5, 3.0, LAND_Z + 5.2), "#FFD9A0", 260, 0.8))
    # OUTSIDE the front door: porch, snowy yard, pines, a house, porch lamp
    P = [bx(10.2, 15.0, -7.5, 1.5, 0, 0.35, "#B9B2A6", 0.03), bx(15.0, 40, -4.4, -1.6, 0, 0.08, "#C9CCD2")]
    for (x, y, s) in ((18, -12, 1.2), (21, 6, 1.4), (30, -9, 1.3), (34, 7, 1.2), (45, -2, 1.6)):
        snowy_pine(x, y, s, P)
    P += [box((10, 14, 9), (58, -3, 4.5), "#F2B8A0", 0.05), gable(58, -3, 11.6, 15.2, 8.7, 3.2, SNOW, "fh_roof")]
    P += [ball(1.1, (12.0, y, 0.8), "#3F7A44", sx=0.9, sz=0.8) for y in (-7.0, 1.0)] + [ball(0.95, (12.0, y, 1.2), SNOW, sx=0.85, sz=0.45) for y in (-7.0, 1.0)]
    join(P, "outside")
    join([box((0.3, 2.4, 2.2), (52.9, y, 5.0), mat("#FFE3A0", 0.3, emit=2.0), 0.03) for y in (-6.0, 0.0)], "fh_wins")
    join([box((0.4, 0.45, 0.7), (10.45, FD_Y0 - 0.9, 6.2), mat("#FFE6B0", 0.3, emit=4.0), 0.06)], "porchlamp")
    addlight("OUT", area_light((18, -3, 16), (13, -3, 0), 2600, 18, "#A8BCFF"))
    addlight("OUT", point_light((11.6, FD_Y0 - 1.0, 6.4), "#FFC98A", 280, 0.8))


def puffy_coat(cx, cy, col, P, w=1.2):
    """A puffy coat hanging on the rod (x ~ -0.5), quilted bands."""
    for i in range(5):
        z = 2.9 + i * 0.86
        P.append(box((0.95 - 0.04 * (i == 4), w, 0.9), (cx, cy, z), col, 0.32))
    P.append(box((0.5, w * 0.55, 0.5), (cx - 0.1, cy, 7.45), col, 0.18))
    P.append(box((0.08, 0.08, 0.6), (cx, cy, 7.8), "#5A5A5A", 0.02))


def build_closet():
    IN, TRIMC = "#EAD3A6", "#FFFFFF"
    floor((CX1 - CX0, CY1 - CY0), ((CX0 + CX1) / 2, (CY0 + CY1) / 2, 0.035), planks("#B98A55", "#A8794A"))
    bx(CX0 - 0.2, CX0, CY0, CY1 + 0.2, 0, CH, IN, name="wall_cl")
    bx(CX1, CX1 + 0.2, CY0, CY1 + 0.2, 0, CH, IN, name="wall_cr")
    bx(CX0 - 0.2, CX1 + 0.2, CY1, CY1 + 0.2, 0, CH, IN, name="wall_cback")
    bx(CX0 - 0.2, CX1 + 0.2, CY0 - 0.2, CY1 + 0.2, CH, CH + 0.2, "#F6EAD0", name="c_ceil")
    # inner face of the hall's back wall (closet side) is covered by the wall itself (y 7.8..8.2)
    join([bx(CX0, CX1, CY1 - 0.9, CY1, 7.9, 8.1, "#C9A26A", 0.03)], "c_shelf")
    cyl(0.07, CY1 - CY0 - 0.6, (-0.45, (CY0 + CY1) / 2, 7.85), "#9A9AA2", 8, 0.0, rot=(math.pi / 2, 0, 0), name="c_rod")
    ball(0.25, (2.8, 11.2, CH - 0.3), mat("#FFE7A0", 0.3, emit=5.0), name="c_bulb")
    addlight("CL", point_light((2.8, 11.0, CH - 0.9), "#FFD49A", 650, 0.6))
    addlight("CL", area_light((2.8, 8.6, CH - 0.4), (2.8, 12.0, 2.0), 500, 4, "#FFE6C8"))
    # base contents: 4 puffy coats on the rod, boxes, stuff on the shelf
    P = []
    for cy, col in ((9.1, "#3B82F6"), (10.3, "#F2C230"), (11.5, "#22B573"), (12.7, "#FF8A3D")):
        puffy_coat(-0.45, cy, col, P)
    D["cl_coats"] = join(P, "cl_coats")
    P = [bx(4.8, 6.8, 12.3, 14.1, 0, 1.6, "#C9A26A", 0.05), bx(4.95, 6.65, 12.45, 13.95, 1.6, 3.0, "#D4AE78", 0.05),
         bx(4.8, 6.8, 13.1, 13.3, 1.58, 1.62, "#B98A50"), bx(4.95, 6.65, 13.1, 13.3, 2.98, 3.02, "#B98A50"),
         bx(0.3, 1.7, 12.7, 14.1, 0, 1.4, "#C9A26A", 0.05), bx(0.3, 1.7, 13.3, 13.5, 1.38, 1.42, "#B98A50")]
    P += [bx(0.0 + i * 1.3, 1.1 + i * 1.3, CY1 - 0.8, CY1 - 0.1, 8.1, 9.0, c, 0.06) for i, c in enumerate(("#E8463A", "#5AC8FF", "#C9A26A", "#7CE07C", "#F25CA2"))]
    D["cl_base"] = join(P, "cl_boxes")
    # after refrain 1: laundry heap, sneakers, pizza box, pillow (front left)
    P = [box((1.0, 0.9, 0.45), (0.3 + 0.35 * i, 8.9 + 0.25 * (i % 2), 0.25 + 0.28 * i), c, 0.15, rot=(0, 0, 0.4 * i))
         for i, c in enumerate(("#3B82F6", "#F2F2F2", "#E8463A", "#F2C230"))]
    P += [box((1.6, 1.6, 0.22), (1.0, 10.3, 0.15), "#D9B27A", 0.03, rot=(0, 0, 0.3)), box((1.6, 1.0, 0.5), (-0.3, 10.0, 1.4), "#F4F0FA", 0.22, rot=(0.3, 0, 0.5))]
    D["cl_r1"] = join(P, "cl_r1")
    # after refrain 2: laundry basket + homework (the drum set group is shown separately)
    P = [bx(0.9, 2.2, 9.4, 10.6, 0, 1.4, "#C9A26A", 0.12)] + [box((1.2, 0.2, 0.9), (1.55, 9.8 + 0.2 * k, 1.2 + 0.15 * k), "#FFFFFF", 0.02, rot=(0.5, 0.2 * k, 0.3 * k)) for k in range(3)]
    D["cl_r2"] = join(P, "cl_r2")
    # the Dancer's corner: rug, lamp on the left box, framed picture, purple pillow
    P = [cyl(1.7, 0.05, (2.3, 12.0, 0.06), "#7B2FF7", 32, 0.0), cyl(1.3, 0.06, (2.3, 12.0, 0.07), "#39FF88", 32, 0.0),
         cyl(1.0, 0.07, (2.3, 12.0, 0.08), "#7B2FF7", 32, 0.0)]
    P += [cyl(0.32, 0.2, (1.0, 13.5, 1.5), "#3A3A3A", 14, 0.03), cyl(0.06, 1.2, (1.0, 13.5, 2.2), "#3A3A3A", 6, 0.0)]
    P += [bx(1.9, 3.7, CY1 - 0.12, CY1, 5.4, 6.9, "#E8C26A", 0.03), bx(2.05, 3.55, CY1 - 0.15, CY1 - 0.1, 5.55, 6.75, "#8EC5FF"),
          bx(2.05, 3.55, CY1 - 0.16, CY1 - 0.11, 5.55, 5.95, "#7CE07C"), ball(0.22, (3.1, CY1 - 0.17, 6.4), "#FFD34A", sy=0.3)]
    P += [box((1.3, 0.9, 0.5), (1.0, 12.4, 0.3), "#9B6CF2", 0.2, rot=(0, 0, 0.3))]
    D["cl_dj"] = join(P, "cl_dj")
    D["cl_shade"] = cone(0.6, 0.34, 0.7, (1.0, 13.5, 3.1), mat("#FFD27A", 0.5, emit=3.0), 20, name="cl_shade")
    D["djlamp"] = addlight("LAMP", point_light((1.3, 12.8, 3.0), "#FFC870", 260, 0.4))
    # after refrain 4: suitcase, backpack, sled (on the heap), fruitcake tin, gift bag
    P = [bx(5.0, 6.7, 8.4, 9.0, 0, 2.4, "#2EA0A8", 0.12), bx(5.6, 6.1, 8.55, 8.85, 2.4, 2.75, "#1E6E74", 0.04)]
    P += [box((1.2, 0.7, 1.4), (-0.4, 8.9, 1.9), "#2E8A4E", 0.2, rot=(0.2, 0, 0.3))]
    P += [cyl(0.55, 0.45, (2.0, 8.9, 0.25), "#C8102E", 20, 0.03), cyl(0.57, 0.1, (2.0, 8.9, 0.42), PGOLD, 20, 0.02)]
    P += [box((1.1, 0.8, 1.4), (3.4, 8.8, 0.7), "#22B573", 0.06)]
    sl = [box((0.75, 2.4, 0.12), (1.0, 9.9, 2.5), "#B9874F", 0.03, rot=(0.9, 0, 0.6))]
    D["cl_r4"] = join(P + sl, "cl_r4")


def build_bedroom():
    X = BRX
    WALL, TRIM = "#CFE0F2", "#FFFFFF"
    floor((16.4, 16.4), (X, 0.0, 0.03), planks("#C99A62", "#B9874F"))
    wall_x(8.0, X - 8.2, X + 8.2, 11.0, [(X - 3.5, X + 3.5, 3.0, 8.6)], WALL, "wall_bback")
    bx(X - 8.2, X - 7.8, -8.2, 8.2, 0, 11, WALL, name="wall_bl")
    bx(X + 7.8, X + 8.2, -8.2, 8.2, 0, 11, WALL, name="wall_br")
    bx(X - 8.4, X + 8.4, -8.4, 8.4, 11, 11.3, "#FFFFFF", name="ceil_b")
    join([bx(X - 3.8, X + 3.8, 7.6, 8.25, 2.7, 3.0, TRIM, 0.03), bx(X - 3.8, X - 3.5, 7.7, 8.2, 3.0, 8.9, TRIM), bx(X + 3.5, X + 3.8, 7.7, 8.2, 3.0, 8.9, TRIM),
          bx(X - 3.8, X + 3.8, 7.7, 8.2, 8.6, 8.9, TRIM), bx(X - 0.08, X + 0.08, 7.9, 8.0, 3.0, 8.6, TRIM)], "b_winframe")
    join([bx(X - 7.6, X - 3.2, 0.0, 7.6, 0.3, 1.6, "#8A5A34", 0.06), bx(X - 7.7, X - 3.1, 7.4, 7.8, 0, 4.0, "#8A5A34", 0.1),
          bx(X - 7.5, X - 3.3, 0.1, 7.3, 1.6, 2.4, "#2E8A4E", 0.3), box((3.6, 1.1, 0.8), (X - 5.4, 6.6, 2.6), "#FFFFFF", 0.3)], "b_bed")
    DX0, DX1, DY0, DY1 = X + 1.6, X + 6.2, 1.6, 3.4           # free-standing desk, Toby stands behind it (y ~ 5)
    join([bx(DX0, DX1, DY0, DY1, 2.55, 2.8, "#C9A26A", 0.04)] + [bx(x - 0.12, x + 0.12, y - 0.12, y + 0.12, 0, 2.55, "#8A5A34")
                                                               for x in (DX0 + 0.2, DX1 - 0.2) for y in (DY0 + 0.2, DY1 - 0.2)] +
         [bx(DX0, DX1, DY0 - 0.02, DY0 + 0.1, 1.2, 2.55, "#B98A50", 0.02),
          cyl(0.3, 0.2, (DX1 - 0.5, DY1 - 0.4, 2.9), "#3A3A3A", 12, 0.02), cyl(0.06, 1.0, (DX1 - 0.5, DY1 - 0.4, 3.4), "#3A3A3A", 6, 0.0),
          cone(0.55, 0.3, 0.6, (DX1 - 0.5, DY1 - 0.4, 4.1), mat("#FFD27A", 0.5, emit=2.5), 16)], "b_desk")
    join([bx(X - 7.78, X - 7.72, -4.0, -1.0, 4.5, 8.0, "#F25CA2", 0.02), bx(X - 7.8, X - 7.7, -3.4, -1.6, 5.4, 6.4, "#FFD34A", 0.02),
          bx(X - 6.0, X + 2.0, -3.0, 3.0, 0.03, 0.08, "#5A8BD6", 0.02)], "b_decor")
    P = []
    for (x, y, s) in ((X - 9, 18, 1.2), (X + 9, 20, 1.3), (X - 2, 30, 1.5)):
        snowy_pine(x, y, s, P)
    P += [bx(X - 40, X + 40, 24, 24.3, 0, 3.2, "#B98A5A")]
    join(P, "b_out")
    addlight("BR", area_light((X, -3, 10.7), (X, 1, 0), 3000, 12, "#FFE6CC"))
    addlight("BR", point_light((X + 5.4, 2.4, 4.6), "#FFC27A", 220, 0.5))
    addlight("BR", area_light((X, 16, 9), (X, 4, 3), 1500, 8, "#C9D6FF"))
    addlight("BR", area_light((X, 14, 14), (X, 18, 0), 1800, 12, "#DDE6FF"))


# =============================================================================== CAST + PROPS
def build_cast():
    toby = Toby(); dj = Dancer()
    mom = Blox("mom", skin="tan", shirt="#2E8B87", pants="#2F4A7A", shoes="#F2E6D8", arms="#2E8B87",
               hair=("bun", "#5A3A22"), extras=[("hands",), ("stripe", "#F2E6D8")], face="happy")
    pam = Blox("pam", skin="light", shirt="#B03A6F", pants="#3A3A55", shoes="#4A2A3A", arms="#B03A6F",
               hair=("curly", "#C9772E"), extras=[("hands",), ("pearls", "#F6EBD0")], face="happy")
    ben = Blox("ben", skin="light", shirt="#6FA3F0", pants="#6FA3F0", shoes="#FFFFFF", arms="#6FA3F0",
               hair=("short", "#2A1A10"), hat=("beanie", "#2E6FD8", "#FFFFFF"), extras=[("hands",), ("plaid", "#3F6FC4")], face="happy", scale=0.82)
    ruby = Blox("ruby", skin="dark", shirt="#F48FB8", pants="#F48FB8", shoes="#FFFFFF", arms="#F48FB8",
                hair=("ponytail", "#D9A441"), hat=("beanie", "#8E5CF2", "#FFFFFF"), extras=[("hands",), ("stripe", "#FFFFFF")], face="happy", scale=0.82)
    D.update(toby=toby, dj=dj, mom=mom, pam=pam, ben=ben, ruby=ruby)
    D["cast"] = [toby, dj.c, mom, pam, ben, ruby]
    D["defface"] = {c.name: c.head.data.materials[0].name.split("_")[1] for c in D["cast"]}


def sock_obj(name, col="#F4F0E6"):
    P = [bx(-0.22, 0.22, -0.11, 0.11, -0.2, 0.62, col, 0.08), bx(-0.22, 0.58, -0.11, 0.11, -0.52, -0.16, col, 0.08),
         bx(-0.235, 0.235, -0.125, 0.125, 0.38, 0.5, "#D8262A", 0.03)]
    o = join(P, name); recenter(o, (0, 0, 0)); o.rotation_mode = 'XYZ'
    return o


def make_present():
    p = empty((0, 0, -80), name="present"); p.rotation_mode = 'XYZ'
    box((1.4, 1.2, 1.05), (0, 0, 0.525), mat(PRED, 0.32), 0.06, parent=p)
    gm = mat(PGOLD, 0.25, metal=0.6)
    box((1.44, 0.24, 1.09), (0, 0, 0.525), gm, 0.02, parent=p)
    box((0.24, 1.24, 1.09), (0, 0, 0.525), gm, 0.02, parent=p)
    for sx in (-1, 1):
        t = torus(0.3, 0.1, (sx * 0.3, 0, 1.25), gm, rot=(math.pi / 2, sx * 0.5, 0), parent=p, seg=20, mseg=8)
        t.scale = (1.0, 1.0, 0.75)
        box((0.16, 0.06, 0.5), (sx * 0.16, -0.35, 0.95), gm, 0.02, rot=(0.3, sx * 0.5, 0), parent=p)
    ball(0.15, (0, 0, 1.12), gm, parent=p)
    tag = empty((0.42, -0.61, 0.55), p, "ptag")
    box((0.62, 0.04, 0.4), (0, 0, 0), "#FFFFFF", 0.02, parent=tag)
    cyl(0.03, 0.4, (-0.24, 0.02, 0.32), gm, 6, 0.0, rot=(0, 0.5, 0), parent=tag)
    text3d("PAM", (0, -0.035, -0.09), 0.27, mat("#B3141F", 0.4), 0.02, parent=tag, name="pamtext")
    return p


def make_laundry(name="laundry"):
    p = empty((0, 0, -80), name=name); p.rotation_mode = 'XYZ'
    for i, (c, dx, dz, r) in enumerate((("#3B82F6", 0.0, 0.0, 0.0), ("#F2F2F2", 0.15, 0.36, 0.3), ("#E8463A", -0.1, 0.68, -0.25),
                                        ("#F2C230", 0.1, 0.98, 0.4), ("#7CE07C", -0.05, 1.22, 0.1))):
        box((1.5 - 0.12 * i, 1.0, 0.36), (dx, 0, dz), c, 0.14, rot=(0, 0, r), parent=p)
    box((0.18, 0.5, 0.9), (0.72, -0.3, 0.1), "#F4F0E6", 0.06, rot=(0, 0.3, 0), parent=p)       # dangling sleeve/sock
    return p


def make_sneakers():
    p = empty((0, 0, -80), name="sneakers"); p.rotation_mode = 'XYZ'
    for sx in (-1, 1):
        box((0.55, 1.2, 0.45), (sx * 0.38, 0, 0.22), "#FFFFFF", 0.14, parent=p)
        box((0.57, 0.5, 0.2), (sx * 0.38, -0.28, 0.4), "#E8463A", 0.06, parent=p)
        box((0.57, 1.22, 0.12), (sx * 0.38, 0, 0.06), "#3A3A3A", 0.04, parent=p)
    return p


def make_pizzabox():
    p = empty((0, 0, -80), name="pizzabox"); p.rotation_mode = 'XYZ'
    box((1.7, 1.7, 0.24), (0, 0, 0.12), "#D9B27A", 0.03, parent=p)
    box((1.1, 0.1, 0.02), (0, -0.2, 0.25), "#C8473A", 0.0, parent=p)
    box((1.1, 0.1, 0.02), (0, 0.15, 0.25), "#C8473A", 0.0, parent=p)
    return p


def make_pillow(name, col="#FFFFFF"):
    p = empty((0, 0, -80), name=name); p.rotation_mode = 'XYZ'
    box((1.6, 1.1, 0.5), (0, 0, 0.25), col, 0.24, parent=p)
    return p


def make_basket():
    p = empty((0, 0, -80), name="basket"); p.rotation_mode = 'XYZ'
    box((1.6, 1.3, 1.9), (0, 0, 0.95), "#C9A26A", 0.12, parent=p)
    for z in (0.5, 1.0, 1.5):
        box((1.64, 1.34, 0.08), (0, 0, z), "#B08850", 0.02, parent=p)
    for i, c in enumerate(("#3B82F6", "#E8463A", "#F2F2F2", "#F2C230")):
        box((0.7, 0.6, 0.5), (-0.35 + 0.35 * (i % 3), -0.2 + 0.3 * (i % 2), 1.95 + 0.2 * (i // 2)), c, 0.15, rot=(0.3 * i, 0.2, 0.5 * i), parent=p)
    return p


def make_homework():
    p = empty((0, 0, -80), name="homework"); p.rotation_mode = 'XYZ'
    for k in range(7):
        box((1.1, 1.4, 0.05), (0.03 * (k % 3), 0.02 * k, 0.03 + 0.06 * k), "#FFFFFF", 0.0, rot=(0, 0, 0.06 * (k % 4) - 0.1), parent=p)
    for k in range(3):
        box((0.7, 0.04, 0.03), (0.0, -0.3 + 0.2 * k, 0.45), "#5A8BD6", 0.0, parent=p)
    return p


def drum_parts(p, with_stool=True):
    """Red drum set (no brand) in a group: bass drum facing -y, two toms, snare, cymbal on a stand, stool."""
    RED_D, RIM = "#D8262A", "#D8DCE3"
    cyl(1.05, 1.0, (0, 0, 1.1), RED_D, 32, 0.04, rot=(math.pi / 2, 0, 0), parent=p)
    cyl(0.98, 1.04, (0, 0, 1.1), "#FFFFFF", 32, 0.02, rot=(math.pi / 2, 0, 0), parent=p)
    for y in (-0.52, 0.52):
        torus(1.05, 0.07, (0, y, 1.1), RIM, rot=(math.pi / 2, 0, 0), parent=p, seg=32, mseg=8)
    for sx in (-1, 1):
        cyl(0.45, 0.5, (sx * 0.5, 0.05, 2.5), RED_D, 24, 0.03, rot=(0.35, 0, sx * 0.2), parent=p)
        cyl(0.42, 0.52, (sx * 0.5, 0.05, 2.5), "#FFFFFF", 24, 0.02, rot=(0.35, 0, sx * 0.2), parent=p)
    cyl(0.04, 0.9, (0, 0.1, 2.05), RIM, 8, 0.0, parent=p)
    cyl(0.55, 0.4, (1.5, -0.4, 1.9), RED_D, 24, 0.03, parent=p)
    cyl(0.04, 1.7, (1.5, -0.4, 0.85), RIM, 8, 0.0, parent=p)
    cyl(0.04, 3.4, (-1.5, 0.2, 1.7), RIM, 8, 0.0, parent=p)
    cym = cyl(0.85, 0.05, (-1.5, 0.2, 3.45), mat("#E8B640", 0.22, metal=0.8), 32, 0.01, rot=(0.15, 0, 0), parent=p, name="cym")
    cone(0.22, 0.0, 0.12, (-1.5, 0.2, 3.52), mat("#E8B640", 0.22, metal=0.8), 16, parent=p)
    if with_stool:
        cyl(0.5, 0.25, (0.2, 1.4, 1.5), "#26262C", 20, 0.05, parent=p)
        cyl(0.05, 1.4, (0.2, 1.4, 0.7), RIM, 8, 0.0, parent=p)
    for k in range(2):
        cyl(0.04, 1.4, (0.9 + 0.12 * k, -0.9, 2.95), "#E8C891", 8, 0.0, rot=(0.0, 0.9, 0.3), parent=p)
    return cym


def make_drumset():
    p = empty((0, 0, -80), name="drumset"); p.rotation_mode = 'XYZ'
    D["cym"] = drum_parts(p)
    dl = empty((0, 0, -80), name="dolly"); dl.rotation_mode = 'XYZ'
    box((4.2, 3.4, 0.2), (0, 0.4, 0.3), "#7A5232", 0.04, parent=dl)
    for sx in (-1.8, 1.8):
        for sy in (-1.0, 1.8):
            cyl(0.2, 0.15, (sx, sy, 0.2), "#3A3A3A", 12, 0.02, rot=(0, math.pi / 2, 0), parent=dl)
    D["dolly"] = dl
    return p


def make_bass():
    p = empty((0, 0, -80), name="pov_bass"); p.rotation_mode = 'XYZ'
    cyl(1.05, 1.0, (0, 0, 0), "#D8262A", 32, 0.04, rot=(math.pi / 2, 0, 0), parent=p)
    cyl(0.98, 1.04, (0, 0, 0), "#FFFFFF", 32, 0.02, rot=(math.pi / 2, 0, 0), parent=p)
    for y in (-0.52, 0.52):
        torus(1.05, 0.07, (0, y, 0), "#D8DCE3", rot=(math.pi / 2, 0, 0), parent=p, seg=32, mseg=8)
    return p


def make_cymbal():
    p = empty((0, 0, -80), name="pov_cym"); p.rotation_mode = 'XYZ'
    cyl(0.95, 0.05, (0, 0, 0), mat("#E8B640", 0.22, metal=0.8), 32, 0.01, parent=p)
    cone(0.25, 0.0, 0.14, (0, 0, 0.08), mat("#E8B640", 0.22, metal=0.8), 16, parent=p)
    cyl(0.04, 1.6, (0, 0, -0.8), "#D8DCE3", 8, 0.0, parent=p)
    return p


def make_stool():
    p = empty((0, 0, -80), name="pov_stool"); p.rotation_mode = 'XYZ'
    cyl(0.6, 0.3, (0, 0, 1.6), "#26262C", 20, 0.06, parent=p)
    for a in range(3):
        ang = a * 2.094
        cyl(0.05, 1.7, (0.35 * math.cos(ang), 0.35 * math.sin(ang), 0.75), "#D8DCE3", 8, 0.0, rot=(0.25 * math.sin(ang), -0.25 * math.cos(ang), 0), parent=p)
    return p


def make_broom():
    p = empty((0, 0, -80), name="broom"); p.rotation_mode = 'QUATERNION'
    cyl(0.08, 5.0, (0, 0, 2.6), "#B9874F", 8, 0.0, parent=p)
    box((1.3, 0.35, 0.3), (0, 0, 0.35), "#D8262A", 0.06, parent=p)
    box((1.4, 0.4, 0.4), (0, 0, 0.0), "#E8C25A", 0.06, parent=p)
    return p


def make_duster():
    p = empty((0, 0, -80), name="duster"); p.rotation_mode = 'XYZ'
    cyl(0.07, 1.6, (0, 0, -0.8), "#7A4A2A", 8, 0.0, parent=p)
    for i in range(7):
        a = i * 0.9
        ball(0.32, (0.25 * math.cos(a), 0.25 * math.sin(a), -1.75 - 0.15 * (i % 2)), ("#F25CA2", "#FFFFFF", "#8E5CF2")[i % 3], parent=p, sz=1.4)
    return p


def make_redcoat():
    p = empty((0, 0, -80), name="redcoat"); p.rotation_mode = 'XYZ'
    box((0.4, 1.1, 2.6), (0, 0, -1.1), mat("#C8102E", 0.5), 0.14, parent=p)
    box((0.46, 1.15, 0.3), (0, 0, 0.15), mat("#A80E26", 0.5), 0.1, parent=p)
    for z in (-0.5, -1.2, -1.9):
        ball(0.07, (-0.22, -0.3, z), PGOLD, parent=p)
    return p


def make_suitcase():
    p = empty((0, 0, -80), name="suitcase"); p.rotation_mode = 'XYZ'
    box((1.7, 0.6, 2.3), (0, 0, -1.4), "#2EA0A8", 0.12, parent=p)
    box((1.72, 0.62, 0.1), (0, 0, -1.4), "#1E6E74", 0.02, parent=p)
    box((0.5, 0.25, 0.35), (0, 0, -0.1), "#1E6E74", 0.06, parent=p)
    return p


def make_backpack():
    p = empty((0, 0, -80), name="backpack"); p.rotation_mode = 'XYZ'
    box((1.2, 0.7, 1.5), (0, 0, -0.9), "#2E8A4E", 0.2, parent=p)
    box((0.9, 0.3, 0.6), (0, -0.45, -1.2), "#3FA862", 0.12, parent=p)
    box((0.3, 0.1, 0.4), (0, 0, -0.05), "#1E5E36", 0.04, parent=p)
    return p


def make_giftbag():
    p = empty((0, 0, -80), name="giftbag"); p.rotation_mode = 'XYZ'
    box((1.2, 0.85, 1.5), (0, 0, -1.2), "#22B573", 0.05, parent=p)
    torus(0.3, 0.04, (0, 0, -0.35), "#F2C230", rot=(math.pi / 2, 0, 0), parent=p, seg=16, mseg=6)
    for i in range(3):
        box((0.6, 0.05, 0.6), (-0.3 + 0.3 * i, 0, -0.35), "#FFFFFF", 0.0, rot=(0, 0.4 * (i - 1), 0.3 * i), parent=p)
    return p


def make_sled():
    p = empty((0, 0, -80), name="sled"); p.rotation_mode = 'XYZ'
    for k in range(4):
        box((1.2, 0.5, 0.1), (0, -1.0 + 0.62 * k, 0.4), "#C9874F", 0.03, parent=p)
    for sx in (-1, 1):
        box((0.1, 2.6, 0.14), (sx * 0.5, 0, 0.05), "#D8262A", 0.03, parent=p)
        cyl(0.25, 0.1, (sx * 0.5, -1.35, 0.3), "#D8262A", 16, 0.0, rot=(0, math.pi / 2, 0), parent=p)
        for y in (-0.8, 0.8):
            box((0.08, 0.08, 0.3), (sx * 0.5, y, 0.22), "#D8262A", 0.0, parent=p)
    return p


def make_tin():
    p = empty((0, 0, -80), name="tin"); p.rotation_mode = 'XYZ'
    cyl(0.6, 0.5, (0, 0, 0.25), "#C8102E", 24, 0.04, parent=p)
    cyl(0.62, 0.1, (0, 0, 0.47), PGOLD, 24, 0.02, parent=p)
    cyl(0.62, 0.08, (0, 0, 0.12), "#2E8A4E", 24, 0.02, parent=p)
    return p


def build_props():
    D["present"] = make_present()
    D["curl"] = join([torus(0.16, 0.045, (0, 0, 0), mat(PGOLD, 0.25, metal=0.6), seg=16, mseg=6),
                      torus(0.12, 0.04, (0.18, 0.05, 0.03), mat(PGOLD, 0.25, metal=0.6), rot=(0.5, 0, 0), seg=16, mseg=6),
                      box((0.4, 0.06, 0.03), (0.32, -0.1, 0.0), mat(PGOLD, 0.25, metal=0.6), 0.01, rot=(0, 0, -0.5))], "curl")
    D["curl"].rotation_mode = 'XYZ'; D["curl"].data.transform(Matrix.Diagonal((1.9, 1.9, 1.9, 1)))
    D["laundry"] = make_laundry(); D["sneakers"] = make_sneakers(); D["pizza"] = make_pizzabox()
    D["pillow1"] = make_pillow("pillow1", "#FFFFFF"); D["pillow2"] = make_pillow("pillow2", "#5FC4C0")
    D["basket"] = make_basket(); D["homework"] = make_homework()
    D["sheets"] = [box((1.0, 1.3, 0.04), (0, 0, -80), "#FFFFFF", 0.0, name=f"sheet{i}") for i in range(5)]
    for o in D["sheets"]: o.rotation_mode = 'XYZ'
    D["drumset"] = make_drumset(); D["bass"] = make_bass(); D["pcym"] = make_cymbal(); D["stool"] = make_stool()
    D["broom"] = make_broom(); D["duster"] = make_duster(); D["redcoat"] = make_redcoat()
    D["suitcase"] = make_suitcase(); D["backpack"] = make_backpack(); D["giftbag"] = make_giftbag()
    D["sled"] = make_sled(); D["tin"] = make_tin()
    # things poking out of the closet gap (world placed per frame)
    D["p_sock"] = sock_obj("p_sock", "#F4F0E6")
    D["p_stick"] = cyl(0.09, 1.0, (0, 0, -80), "#E8C891", 8, 0.0, name="p_stick"); D["p_stick"].rotation_mode = 'QUATERNION'
    D["p_pillow"] = box((1.5, 1.1, 1.3), (0, 0, -80), "#F4F0FA", 0.4, name="p_pillow"); D["p_pillow"].rotation_mode = 'XYZ'
    D["p_sleeve"] = box((0.75, 1.6, 0.75), (0, 0, -80), "#3B82F6", 0.22, name="p_sleeve"); D["p_sleeve"].rotation_mode = 'XYZ'
    D["p_box"] = box((1.1, 0.9, 1.0), (0, 0, -80), "#C9A26A", 0.06, name="p_box"); D["p_box"].rotation_mode = 'XYZ'
    D["p_runner"] = join([box((0.14, 1.7, 0.16), (0, -0.85, 0), "#D8262A", 0.04), cyl(0.3, 0.14, (0, -1.7, 0.28), "#D8262A", 16, 0.0, rot=(0, math.pi / 2, 0))], "p_runner")
    D["p_runner"].rotation_mode = 'XYZ'
    D["p_red"] = join([box((0.7, 1.5, 0.7), (0, -0.55, 0), mat("#C8102E", 0.5), 0.2), box((0.74, 0.25, 0.74), (0, -1.3, 0), mat("#A80E26", 0.5), 0.1)], "p_red")
    D["p_red"].rotation_mode = 'XYZ'
    D["glowstrip"] = bx(HX0 + 0.1, HX1 - 0.1, DY - 0.02, WY + 0.15, 0.01, DZ - 0.03, mat("#FFD88A", 0.4, emit=4.0), 0.0, name="glowstrip")
    D["neon"] = [box((0.75, 0.9, 0.32), (0, 0, -80), mat("#39FF88", 0.3, emit=3.5), 0.06, name=f"neon{i}") for i in range(2)]
    D["pokers"] = ["p_sock", "p_stick", "p_pillow", "p_sleeve", "p_box", "p_runner", "p_red"]
    D["props"] = ["present", "curl", "laundry", "sneakers", "pizza", "pillow1", "pillow2", "basket", "homework", "drumset", "dolly",
                  "bass", "pcym", "stool", "broom", "duster", "redcoat", "suitcase", "backpack", "giftbag", "sled", "tin"] + D["pokers"]


# =============================================================================== build
def build(S):
    global D
    D = S.data
    D.update(lights={}, skym=None)
    sun, area = lighting("warm")
    sun.data.energy = 0.0; area.data.energy = 0.0
    D["sun"] = sun
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    world_sky()
    bpy.context.scene.camera.data.clip_start = 0.05
    D["brass_m"] = mat(BRASS, 0.28, metal=0.75)
    D["T"] = times(S)
    build_hall(); build_closet(); build_bedroom()
    D["door"] = ClosetDoor()
    build_cast(); build_props(); build_pov(); build_puff()
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    bloom()
    build_timelines()
    D["shots"] = make_shots(S)
    print(f"[closet-shove] objects: {len(bpy.data.objects)}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}  shots: {len(D['shots'])}", flush=True)


def words(S, b):
    for sc in S.scenes:
        if sc["beat"] == b: return [x["s"] for x in sc["words"]]
    return []


def times(S):
    T = {sc["beat"]: words(S, sc["beat"]) for sc in S.scenes}
    for i in range(1, 6): T[f"r{i}"] = T.get(f"refrain{i}", [])
    T["span"] = {sc["beat"]: (sc["start"], sc["end"]) for sc in S.scenes}
    return T


def first_frame(t0, fps=12):
    return math.ceil(t0 * fps - 1e-6) / fps


def refrain_cuts(T, k):
    """[(start, end, slam_time)] for the 5 SHOVEs of refrain k."""
    r = T[f"r{k}"]; sp = T["span"][f"refrain{k}"]
    st = [x - 0.02 for x in r]
    ends = st[1:] + [sp[1]]
    if k == 1:
        st[4] = st[3] + 0.25; ends[3] = st[4]
    if k == 3:
        ends[4] = sp[1] + 0.15
    if k == 4:
        ends[4] = sp[1] + 0.02
    out = []
    for i, (a, b) in enumerate(zip(st, ends)):
        nfr = 2 if (k, i) in ((1, 3), (3, 4)) else 1
        out.append((a, b, first_frame(a) + (nfr - 1) / 12 + 0.042))
    return out


BULGE = {2: (0.15, 0.28, 0.40, 0.50, 0.60), 3: (0.78, 0.94, 1.08, 1.20, 1.32), 4: (1.42, 1.52, 1.60, 1.68, 1.75)}


def build_timelines():
    T = D["T"]
    ev = [(-10.0, 0.0)]
    T["cuts"] = {k: refrain_cuts(T, k) for k in (1, 2, 3, 4)}
    T["slams"] = []
    for k in (1, 2, 3, 4):
        for i, (a, b, sl) in enumerate(T["cuts"][k]):
            T["slams"].append(sl)
            ev.append((sl, BULGE[k][i] if k in BULGE else 0.0))
    sp = T["span"]
    T["click"] = sp["fell"][0] + 0.75            # Toby slides the present out, the door clicks shut
    T["loopslam"] = sp["loop"][0] + 0.55
    ev += [(T["click"], 0.42), (T["loopslam"], 0.55)]
    T["slams"] += [T["click"], T["loopslam"]]
    D["bev"] = sorted(ev)
    T["shoes0"] = T["cuts"][3][4][2]
    T["djin"] = T["cuts"][3][4][2]
    T["stick0"] = T["cuts"][2][4][2]
    T["runner0"] = T["cuts"][4][4][2]
    T["open5"] = sp["turn"][0] + 1.05            # Toby opens the door a hand's width


def bulge_at(t):
    v = 0.0; ts = -10.0
    for (te, b) in D["bev"]:
        if t >= te: v, ts = b, te
        else: break
    dt = t - ts
    return v + (0.14 * math.exp(-dt * 8) * math.sin(dt * 46) if 0 <= dt < 1.0 and ts > 0 else 0.0)


def last_slam(t, win=0.45):
    best = None
    for x in D["T"]["slams"]:
        if 0 <= t - x < win: best = x
    return best


# =============================================================================== moods / key light
MOODS = {
    # bg col, bg str, sky low, sky top, light groups, key power, key col
    "hall": ("#5A6890", 0.35, "#8FA4E6", "#3550A8", {"H": 1.0, "TREE": 1.0, "CL": 1.0, "OUT": 1.0, "LAMP": 1.0}, 110, "#FFE8D0"),
    "arrive": ("#5A6890", 0.4, "#8FA4E6", "#3550A8", {"H": 1.0, "TREE": 1.0, "CL": 1.0, "OUT": 1.7, "LAMP": 1.0}, 125, "#FFE8D0"),
    "closet": ("#6A5A50", 0.3, "#8FA4E6", "#3550A8", {"H": 0.8, "TREE": 0.6, "CL": 1.25, "LAMP": 1.4}, 95, "#FFE2C2"),
    "bed": ("#7A8AB0", 0.4, "#A8BCEE", "#4562B8", {"BR": 1.0}, 110, "#FFF0E0"),
}


def setmood(key): D["mood"] = key


def apply_mood(t):
    bg, bgs, low, top, groups, kp, kc = MOODS[D["mood"]]
    D["bg"].inputs[0].default_value = (*srgb(bg), 1); D["bg"].inputs[1].default_value = bgs
    a, b = D["skym"]
    a.default_value = (*srgb(low), 1); b.default_value = (*srgb(top), 1)
    dj_home = t >= D["T"]["djin"]
    for k, lst in D["lights"].items():
        g = groups.get(k, 0.0)
        if k == "LAMP" and not dj_home: g = 0.0
        for (l, e) in lst:
            l.data.energy = e * g
    D["keyp"] = D.get("keyp_override") or kp
    D["key"].data.color = srgb(kc)


def apply_key():
    k = D["key"]
    cm = bpy.context.scene.camera
    tg = D.get("tgt")
    p = cm.location.copy()
    if tg is None: k.data.energy = 0; return
    dvec = tg - p; dist = dvec.length
    if dist > 45: k.data.energy = 0; return
    f = dvec.normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    lp = p - r * dist * 0.35 + u * dist * 0.45 - f * dist * 0.05
    rm = ROOMS.get(D.get("room"))
    if rm:
        lp.x = clamp(lp.x, *rm[0]); lp.y = clamp(lp.y, *rm[1]); lp.z = clamp(lp.z, rm[2][0], rm[2][1] - 0.2)
    k.location = lp
    k.rotation_euler = (tg - lp).to_track_quat('-Z', 'Y').to_euler()
    k.data.size = max(2.0, dist * 0.5)
    k.data.energy = D["keyp"] * (max(dist, 5.0) / 10.0) ** 2


# =============================================================================== per-frame reset + state
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.root.rotation_mode = 'XYZ'
        c.at(1000 + i * 30, 1000, 0); c.pose(); c.face(D["defface"].get(c.name, "neutral")); show(c.root, True)
    for k in D["props"]:
        o = D[k]; o.parent = None; o.scale = (1, 1, 1); show(o, False)
        if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = (1, 0, 0, 0)
        else: o.rotation_euler = (0, 0, 0)
    for o in D["sheets"] + D["neon"] + D["door"].marks: o.hide_render = True
    D["glowstrip"].hide_render = True
    for o, *_ in D["puff"]: o.hide_render = True
    show_pov(False)
    D["fdoor"].rotation_euler = (0, 0, 0)
    D["door"].knob.rotation_euler = (0, 0, 0)
    D.update(kick=0.0, camargs=None, tgt=None, keyp_override=None, room=None, set=None, door_ang=0.0, bulge=None, pk={},
             glow=None, jiggle=0.0, creak=0.0, placed=set(), dj_closet=None)


def place(key, loc, rot=(0, 0, 0), parent=None, scale=None):
    o = D[key]; show(o, True); o.parent = parent; o.location = Vector(loc)
    if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = Euler(rot).to_quaternion()
    else: o.rotation_euler = Euler(rot)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    D["placed"].add(key)
    return o


def poker_default(t):
    T = D["T"]; sp = T["span"]
    pk = {}
    pk["p_sock"] = t < T["r1"][0] - 0.02
    pk["p_stick"] = T["stick0"] <= t < sp["door"][0]
    pk["p_runner"] = T["runner0"] <= t < T["open5"]
    pk["p_red"] = T["loopslam"] <= t
    return pk


def apply_door(t):
    dr = D["door"]; T = D["T"]
    b = D["bulge"] if D["bulge"] is not None else bulge_at(t)
    dr.set(D["door_ang"], b)
    pk = poker_default(t); pk.update(D["pk"])
    # sock dangling out of the latch seam
    if pk.get("p_sock"):
        o = D["p_sock"]; o.hide_render = False
        o.location = (HX1 - 0.15, DFRONT - 0.45, 3.4 + 0.03 * math.sin(t * 3)); o.rotation_euler = (0.25 * math.sin(t * 2.6), 0, -math.pi / 2)
        o.scale = (1.7, 1.7, 1.7)
    else: D["p_sock"].hide_render = True
    # drumstick poking out (taps the frame once on "do")
    if pk.get("p_stick"):
        tap = 0.0
        tt = T["drums"][-1] if T.get("drums") else 1e9
        tap = 0.55 * math.sin(math.pi * clamp((t - tt + 0.05) / 0.25)) if t >= tt - 0.05 else 0.0
        a = Vector((HX1 - 0.35, WY + 0.4, 7.0)); d = Vector((0.55 + tap * 0.9, -1.0, 0.32 - tap * 0.25)).normalized()
        place_between(D["p_stick"], a, a + d * 2.3, 1.0); D["p_stick"].hide_render = False
    else: D["p_stick"].hide_render = True
    # pillow squeezing out of the gap when the door is open (door beat)
    pv = pk.get("p_pillow")
    if pv:
        e = dr.to_world(DW, -DT / 2, 3.3); j = Vector((HX1, DY, 3.3))
        m = (e + j) / 2 + Vector((0, -0.35 * pv, 0))
        o = D["p_pillow"]; o.hide_render = False; o.location = m; o.rotation_euler = (0.2, 0.15, 0.3)
        o.scale = (0.6 + 0.4 * pv, 0.8 + 0.3 * pv, 0.9)
    else: D["p_pillow"].hide_render = True
    for key, z, col in (("p_sleeve", 2.3, None), ("p_box", 5.6, None)):
        v = pk.get(key)
        if v:
            e = dr.to_world(DW, -DT / 2, z); j = Vector((HX1, DY, z))
            o = D[key]; o.hide_render = False
            o.location = (e + j) / 2 + Vector((0, -0.5 * v, 0)); o.rotation_euler = (0.1, 0.0, 0.5 if key == "p_sleeve" else -0.3)
        else: D[key].hide_render = True
    if pk.get("p_runner"):
        o = D["p_runner"]; o.hide_render = False
        o.location = (HX1 - 0.12, DFRONT + 0.35, 1.0 + 0.04 * math.sin(t * 9)); o.rotation_euler = (0.12, 0, 0)
    else: D["p_runner"].hide_render = True
    if pk.get("p_red"):
        o = D["p_red"]; o.hide_render = False
        o.location = (HX0 + 0.12, DFRONT + 0.3, 6.9); o.rotation_euler = (-0.25, 0.1, -0.2)
    else: D["p_red"].hide_render = True
    # light strip + the Dancer's neon shoes under the door
    glow = D["glow"] if D["glow"] is not None else ((T["shoes0"] <= t < T["open5"] or t >= T["click"]) and D.get("set") != "CL"
                                                     and D["door_ang"] < 1.0)
    D["glowstrip"].hide_render = not glow
    for i, o in enumerate(D["neon"]):
        o.hide_render = not glow
        if glow:
            k = math.sin(t * 2 * math.pi * 2.0 + i * math.pi)
            o.location = (2.2 + 1.2 * i + 0.2 * k, DY - 0.05, 0.15 + 0.02 * max(0, k))
            o.scale = (1.0, 1.0, 0.75)
    # knob jiggle + motion marks, hinge creak marks
    j = D["jiggle"]
    if j:
        dr.knob.rotation_euler = (0, math.radians(25 * math.sin(t * 50)), 0)
        dr.knob.location.x += 0.06 * math.sin(t * 43) * j
    marks = dr.marks
    if j:
        kp = dr.knob.matrix_world.translation if False else dr.to_world(DW - 0.48, -DT / 2 - dr.disp(b, DW - 0.48, 3.75) - 0.4, 3.75)
        for i in range(3):
            o = marks[i]; o.hide_render = (int(t * 12) + i) % 3 == 0
            a = -0.6 + 0.6 * i
            o.location = kp + Vector((0.65 * math.cos(a) + 0.05, -0.1, 0.65 * math.sin(a)))
            o.rotation_euler = (0, -a, 0)
    if D["creak"]:
        for i in range(3):
            o = marks[3 + i]; o.hide_render = (int(t * 12) + i) % 3 == 1
            hz = (1.2, 4.0, 6.8)[i]
            o.location = dr.to_world(-0.35, -DT / 2 - 0.2, hz + 0.2); o.rotation_euler = (0, 0.5, 0)


def apply_closet(t):
    T = D["T"]
    cuts = T["cuts"]
    D["cl_r1"].hide_render = t < cuts[1][4][2]
    D["cl_r2"].hide_render = t < cuts[2][4][2]
    D["cl_r4"].hide_render = t < cuts[4][4][2]
    dj = t >= T["djin"]
    D["cl_dj"].hide_render = not dj; D["cl_shade"].hide_render = not dj
    if "drumset" not in D["placed"] and t >= cuts[2][2][2]:
        place("drumset", (5.75, 10.4, 0.0), (0, 0, math.radians(8)))
        D["placed"].discard("drumset")
    if "present" not in D["placed"]:
        if t < cuts[1][3][2]:
            place("present", PRES_TABLE, (0, 0, math.radians(-8)))
        elif t < T["span"]["fell"][0] + 0.1:
            place("present", PRES_CL, (0, 0, math.radians(-25)))
        D["placed"].discard("present")
    if "curl" not in D["placed"] and cuts[1][3][2] <= t < T["span"]["gone"][1]:
        place("curl", (-2.0, 7.15, 2.84), (0, 0, 0.4)); D["placed"].discard("curl")


# =============================================================================== pose helpers
def dancer_at(t, x, y, yaw=0, z=0.0, speed=1.0, amt=1.0, style=None):
    dj = D["dj"]; dj.at(x, y, yaw, z); dj.dance(t, style=style, speed=speed, amt=amt)
    return dj.c


def stand(c, x, y, yaw, face=None, t=0.0, seed=0, amt=0.25, **kw):
    c.at(x, y, yaw); c.idle(t, seed, amt, **kw)
    if face: c.face(face)
    return c


def carry(c, key, fwd=1.55, up=1.0, rot=(0, 0, 0), spread=0.85, aim=True):
    """Hold a prop in front of the chest with both hands (prop parented to the hip)."""
    o = place(key, (0, -fwd, up), rot, parent=c.hip)
    if aim:
        aim_arm(c, "L", body(c, (-spread, -fwd + 0.15, up + 0.35)))
        aim_arm(c, "R", body(c, (spread, -fwd + 0.15, up + 0.35)))
    return o


def hold1(c, key, side="R", off=(0, 0, -2.05), rot=(0, 0, 0)):
    o = place(key, off, rot, parent=(c.shR if side == "R" else c.shL))
    return o


def sweep(c, t, x, y, yaw, amp=0.8, face="happy", seed=0, look=(0, 14, 0)):
    c.at(x, y, yaw)
    s = math.sin(t * 5.2 + seed)
    c.idle(t, seed, 0.15, lean=7, head=look, twist=6 * s)
    if face: c.face(face)
    R = c.root.matrix_basis
    B = R @ Vector((1.3 + amp * s, -2.5, 0.2)); P = R @ Vector((1.7, -1.0, 3.9))
    o = D["broom"]; show(o, True); o.location = B
    o.rotation_quaternion = (P - B).to_track_quat('Z', 'Y')
    aim_arm(c, "L", B + (P - B) * 0.62); aim_arm(c, "R", B + (P - B) * 0.4)
    return c


def dust(c, t, x, y, yaw, target, face="happy", seed=1, z=0.0):
    c.at(x, y, yaw, z)
    c.idle(t, seed, 0.2, armL=(10, 8), head=(0, -10, 0))
    if face: c.face(face)
    tg = Vector(target) + Vector((0.35 * math.sin(t * 9), 0, 0.2 * math.cos(t * 9)))
    aim_arm(c, "R", tg)
    hold1(c, "duster", "R", (0, 0, -1.95), (0.0, 0, 0))
    return c


def toby_pile(t, x, y, yaw, face="neutral", head=(0, 0, 0), seed=0):
    """Toby carrying the laundry pile (deadpan)."""
    c = D["toby"]; c.at(x, y, yaw); c.idle(t, seed, 0.18, head=head); c.face(face)
    carry(c, "laundry", 1.45, 0.55, (0, 0, 0.1), 0.95)
    return c


def lean_door(c, x, y, yaw, tilt, face="neutral", t=0.0, **kw):
    c.at(x, y, yaw, tilt=(0, tilt)); c.idle(t, 0, 0.15, **kw); c.face(face)
    return c


# =============================================================================== sets per shot
def hall(t, mood="hall", dancer="landing"):
    setmood(mood); D["set"] = "H"; D["room"] = "H"
    if dancer == "landing": dancer_at(t, -7.4, 5.3, 12, z=LAND_Z, amt=0.85)


def closet(t, dj=(2.3, 12.0), amt=0.6):
    setmood("closet"); D["set"] = "CL"; D["room"] = "CL"
    if dj: dancer_at(t, dj[0], dj[1], 0, amt=amt, speed=1.0)


def bedroom(t):
    setmood("bed"); D["set"] = "BR"; D["room"] = "BR"
    dancer_at(t, BRX + 2.2, 15.5, -10)


def mess_floor():
    """Frame-0 mess still on the floor (Toby holds the laundry)."""
    place("sneakers", (3.6, 4.6, 0.03), (0, 0, 0.5))
    place("pizza", (4.6, 0.4, 0.04), (0, 0, -0.3))
    place("pillow1", (-1.6, 4.4, 0.04), (0, 0, 0.35))
    place("pillow2", (2.6, 1.4, 0.04), (0.0, 0, -0.6))


def cam_axes(S):
    M = S.camera.matrix_basis.to_3x3()
    return M @ Vector((1, 0, 0)), M @ Vector((0, 1, 0)), M @ Vector((0, 0, -1))


def pov_on_item(S, P, w=0.75, back=0.55, up=0.05):
    """Both POV hands pushing an item centred at P."""
    R, U, F = cam_axes(S)
    pov_open(S, "L", Vector(P) - R * w - F * back + U * up, 2.3, 3.4, 0.4, 0.15)
    pov_open(S, "R", Vector(P) + R * w - F * back + U * up, 2.3, 3.4, 0.4, 0.15)


def pov_on_door(S, x0=1.6, x1=3.2, z=3.6):
    dr = D["door"]
    pov_open(S, "L", dr.front_pt(x0, z, 0.2), 2.3, 3.4, 0.4, 0.1)
    pov_open(S, "R", dr.front_pt(x1, z + 0.3, 0.2), 2.3, 3.4, 0.4, 0.1)


def slam_fx(t, sl, s=1.0):
    kick(t, sl, 0.12 * s)
    puff_at(t, sl, (HX1 - 0.15, DFRONT - 0.15, 0.6), (HX1 - 0.15, DFRONT - 0.15, 7.6), Vector((0.35, -1, 0)), 0.42, s)


# =============================================================================== shots
def make_shots(S):
    T = D["T"]; sp = T["span"]
    shots = []

    def shot(t0, fn): shots.append((t0, fn))

    toby, mom, pam, ben, ruby = D["toby"], D["mom"], D["pam"], D["ben"], D["ruby"]
    dr = D["door"]
    W = lambda b: T.get(b, [])
    h = W("hook")

    # ================= HOOK (frame 0 designed first)
    F0P0, F0P1, F0G = Vector((2.6, -10.2, 5.5)), Vector((2.6, -9.5, 5.4)), Vector((2.4, 6.0, 4.3))

    def frame0(S, t, u, loopcam=False):
        """Clean, decorated Christmas hall. Toby deadpan in front, holding a pile of laundry on his way to the closet;
        Mom sweeps behind him; the closet door already has a sock sticking out; Aunt Pam's red present on the table."""
        hall(t)
        c = toby_pile(t, 1.7, -2.2, -8, "neutral", head=(-4, -2, 0))
        sweep(mom, t, 6.0, 2.4, -35, 0.8, "happy", look=(0, 6, 0))
        mess_floor()
        D["pk"]["p_sock"] = True
        D["bulge"] = 0.0
        C(S, F0P0.lerp(F0P1, u), F0G, 24, 0, 0.0, t)

    shot(0.0, lambda S, t: frame0(S, t, clamp(t / 0.8)))

    def h1(S, t):                                   # CU Mom sweeping, happy; the Dancer on the landing behind her
        hall(t)
        sweep(mom, t, 6.0, 2.4, -35, 0.8, "happy", look=(0, 4, 0))
        mess_floor()
        cam_face(S, t, mom, 5.6, 30, 0.8, 1.8, 0.6, 0.7, -0.6, -0.1)
    shot(0.80, h1)

    def h2(S, t):                                   # CU the red present (gold bow, PAM tag) on the hall table
        hall(t)
        sweep(mom, t, 5.6, 2.6, -35, 0.8, "happy")
        P = PRES_TABLE + Vector((0, 0, 0.6))
        cam(S, t, 1.78, 2.44, P + Vector((1.5, -3.8, 1.9)), P + Vector((1.1, -3.2, 1.7)), P + Vector((0.1, 0, 1.0)), lens=32)
    shot(1.78, h2)

    def h3(S, t):                                   # CU Toby deadpan with the pile next to the closet; eyes slide to the door on "shove"
        hall(t)
        sv = h[-1] if h else 2.97
        c = toby_pile(t, 6.3, 4.9, -28, "sideeye" if t >= sv - 0.1 else "neutral", head=(-8 if t < sv - 0.1 else 18, 0, 0))
        D["pk"]["p_sock"] = True; D["bulge"] = 0.0
        D["door_ang"] = 22 * ease(clamp((t - sv - 0.15) / 0.4))
        if D["door_ang"] > 1: D["creak"] = 1
        hp = c.head_pos()
        cam(S, t, 2.42, 3.7, hp + Vector((-3.6, -5.6, 0.4)), hp + Vector((-3.1, -4.8, 0.3)), hp + Vector((-0.2, 0.3, -0.6)), lens=28)
    shot(2.42, h3)

    # ================= REFRAIN 1: POV both hands, one thing in per SHOVE + SLAM (laundry, sneakers, pizza box, PRESENT, pillow)
    POVV = [(-0.3, -4), (0.4, 3), (-0.2, -2), (0.25, 3), (0.0, 0)]

    def pov_cut(S, t, k, i, item, zc, rot=(0, 0, 0), var=None, flutter=False, ang=72):
        hall(t, dancer=None)
        a, b, sl = T["cuts"][k][i]
        dx, roll = var or POVV[i]
        E = Vector((3.2 + dx, 1.4, 5.3)); G = Vector((3.0, 8.6, 3.3))
        C(S, E, G, 22, roll, 0.0, t)
        if t < sl:
            u = clamp((t - a) / max(0.05, sl - a))
            D["door_ang"] = ang
            P = Vector((3.0, 6.8 + 1.1 * u, zc))
            if item: place(item, P - Vector((0, 0, 0.5)) if item in ("present",) else P, rot)
            pov_on_item(S, P + Vector((0, 0, 0.3)), 0.8)
            if flutter:
                for j, o in enumerate(D["sheets"]):
                    o.hide_render = False
                    o.location = P + Vector((-1.0 + 0.5 * j, -0.4 * (j % 2), 0.7 + 0.35 * j + 0.5 * u))
                    o.rotation_euler = (0.6 * j + t * 9, 0.4 * j, 0.5 * j + t * 6)
        else:
            D["door_ang"] = 0.0
            pov_on_door(S)
            slam_fx(t, sl)

    items1 = [("laundry", 3.0, (0, 0, 0.1)), ("sneakers", 3.0, (0.4, 0, 0.3)), ("pizza", 3.0, (math.pi / 2 - 0.2, 0, 0.1)),
              ("present", 3.3, (0, 0, math.radians(-12))), ("pillow1", 3.1, (0.3, 0, 0.2))]
    for i, (a, b, sl) in enumerate(T["cuts"][1]):
        it = items1[i]
        shot(a, lambda S, t, i=i, it=it: pov_cut(S, t, 1, i, it[0], it[1], it[2]))

    # ================= SIGHT: flat neat door, floor spotless; Mom walks in, impressed; Toby dusts his hands
    sw = W("sight")

    def s1(S, t):
        hall(t)
        a = sp["sight"][0]
        u = clamp((t - a) / 1.1)
        mom.at(lerp(0.4, 1.6, u), 1.6, 70); mom.walk(t * 1.6, 0.5, head=(-30, 12, 0)); mom.face("happy")
        mb = D["broom"]; show(mb, True); mb.parent = mom.shR; mb.location = (0, 0, -2.0); mb.rotation_quaternion = Euler((0.0, 0, 0)).to_quaternion()
        clap = abs(math.sin(t * 14))
        c = stand(toby, 6.0, 6.0, -25, "neutral", t, 2, 0.1, armL=(55, -20 - 12 * clap), armR=(55, -20 - 12 * clap))
        D["bulge"] = 0.0
        cam(S, t, a, sp["sight"][1], (3.4, -5.2, 5.4), (3.4, -4.6, 5.3), (3.6, 7.0, 3.8), lens=22)
    shot(sp["sight"][0] - 0.005, s1)

    # ================= SHOVED: bedroom laundry basket -> desk homework -> hallway drum set
    shw = W("shoved")

    def b1(S, t):
        bedroom(t)
        a = sp["shoved"][0]; u = clamp((t - a) / 1.3)
        c = toby; c.at(BRX - 1.0, lerp(3.6, 0.4, u), 6); c.walk(t * 1.4, 0.45, arms=False, head=(0, -4, 0)); c.face("neutral")
        carry(c, "basket", 1.5, -0.3, (0, 0, 0.1), 0.9)
        cam(S, t, a, a + 1.3, (BRX + 1.4, -7.0, 5.2), (BRX + 1.2, -6.2, 5.1), (BRX + 0.2, 3.0, 4.0), lens=24)
    shot(sp["shoved"][0] - 0.005, b1)

    t_hw = (shw[3] - 0.1) if len(shw) > 3 else 7.12

    def b2(S, t):
        bedroom(t)
        u = clamp((t - t_hw) / 0.5)
        c = stand(toby, BRX + 3.9, 4.9, 0, "neutral", t, 1, 0.1)
        aim_arm(c, "R", Vector((BRX + lerp(5.4, 4.2, u), lerp(2.4, 3.6, u), 2.9 + 0.4 * u)))
        aim_arm(c, "L", Vector((BRX + 3.0, 2.8, 3.0)))
        place("homework", (BRX + lerp(4.9, 4.0, u), lerp(2.5, 3.4, u), 2.82 + 0.5 * u), (0, 0, 0.1 + 0.3 * u))
        cam(S, t, t_hw, t_hw + 0.8, (BRX + 3.4, -3.0, 6.2), (BRX + 3.5, -2.6, 6.0), (BRX + 4.0, 3.6, 3.4), lens=30)
    shot(t_hw, b2)

    t_dr = (shw[4] - 0.1) if len(shw) > 4 else 7.9

    def b3(S, t):                                   # reverse from the closet door: Toby rolls the whole red drum set at us
        hall(t)
        u = clamp((t - t_dr) / 1.2)
        y = lerp(-1.0, 1.4, u)
        ds = place("drumset", (3.0, y, 0.3), (0, 0, math.radians(180)))
        place("dolly", (3.0, y, 0.0), (0, 0, math.radians(180)))
        D["cym"].rotation_euler = (0.15 + 0.15 * math.sin(t * 22), 0.12 * math.cos(t * 19), 0)
        c = toby; c.at(3.0, y - 2.9, 180); c.walk(t * 1.2, 0.35, arms=False); c.face("neutral")
        aim_arm(c, "L", Vector((2.0, y - 1.6, 3.0))); aim_arm(c, "R", Vector((4.0, y - 1.6, 3.0)))
        cam(S, t, t_dr, t_dr + 1.2, (7.6, 5.6, 5.0), (7.4, 5.8, 4.9), (2.6, -1.2, 2.8), lens=24)
    shot(t_dr, b3)

    # ================= REFRAIN 2: basket / homework (flutter) / bass drum / cymbal / stool; the door starts to bow
    items2 = [("basket", 1.6, (0, 0, 0.2), False), ("homework", 3.2, (0.4, 0, 0.2), True), ("bass", 2.6, (0, 0, 0.3), False),
              ("pcym", 3.6, (0.5, 0.2, 0.0), False), ("stool", 1.2, (0, 0, 0.4), False)]
    POV2 = [(0.35, 3), (-0.3, -3), (0.2, 2), (-0.2, -4), (0.0, 0)]
    for i, (a, b, sl) in enumerate(T["cuts"][2]):
        it = items2[i]
        shot(a, lambda S, t, i=i, it=it: pov_cut(S, t, 2, i, it[0], it[1], it[2], POV2[i], it[3]))

    # ================= DRUMS: Mom puzzled + Toby deadpan, the drumstick poking out behind them -> drumstick taps by itself
    dw = W("drums")
    t_now = (dw[4] - 0.1) if len(dw) > 4 else 11.4

    def d1(S, t):
        hall(t)
        stand(mom, 1.2, 4.4, 34, "curious", t, 3, 0.2, head=(28, 0, 6))
        stand(toby, 5.0, 4.2, -34, "neutral", t, 1, 0.15, head=(-24, 0, 0))
        cam(S, t, sp["drums"][0], t_now, (3.2, -4.0, 5.6), (3.2, -3.4, 5.5), (3.1, 6.0, 4.6), lens=26)
    shot(sp["drums"][0] - 0.005, d1)

    def d2(S, t):
        hall(t)
        stand(toby, 5.8, 4.6, -40, "neutral", t, 1, 0.1, head=(-35, 0, 0))
        cam(S, t, t_now, sp["drums"][1], (2.6, -1.6, 6.6), (2.9, -1.1, 6.5), (5.2, 7.0, 5.0), lens=26)
    shot(t_now, d2)

    # ================= DOOR: creaks open by itself, a pillow bulges out -> Toby lowers his shoulder
    ow = W("door")
    t_e2 = sp["door"][0] + 0.9
    t_e3 = (ow[4] - 0.08) if len(ow) > 4 else 13.9

    def door_open_by_itself(t):
        a = sp["door"][0] + 0.15
        D["door_ang"] = 18 * ease(clamp((t - a) / 1.2)) + 0.6 * math.sin(t * 13) * (t > a + 0.3)
        D["creak"] = 1 if t < a + 1.6 else 0
        v = clamp((t - a - 0.4) / 0.8)
        D["pk"].update(p_pillow=v, p_sleeve=0.6 * v, p_box=0.5 * v)

    def e1(S, t):
        hall(t)
        door_open_by_itself(t)
        stand(toby, 6.4, 5.2, -30, "neutral", t, 1, 0.1, head=(-30, 0, 0))
        cam(S, t, sp["door"][0], t_e2, (3.0, -4.2, 5.6), (3.2, -3.4, 5.4), (4.2, 7.0, 4.0), lens=24)
    shot(sp["door"][0] - 0.005, e1)

    def e2(S, t):
        hall(t)
        door_open_by_itself(t)
        cam(S, t, t_e2, t_e3, (2.2, 3.4, 2.0), (2.4, 3.8, 2.1), (4.6, 7.4, 3.2), lens=26)
    shot(t_e2, e2)

    def toby_shoulder(t, tilt, face="determined", yaw=90):
        b = D["bulge"] if D["bulge"] is not None else bulge_at(t)
        y = DFRONT - dr.disp(b, 2.4, 4.0) - 2.05 - 0.15 * math.sin(math.radians(max(0, D["door_ang"]))) * 6
        c = toby; c.at(3.2, y, yaw, tilt=(0, tilt)); c.idle(t, 2, 0.1, armL=(25, 8), armR=(15, 30), head=(0, 6, 0)); c.face(face)
        return c

    def e3(S, t):
        hall(t)
        u = ease(clamp((t - t_e3) / 0.5))
        D["door_ang"] = 18 * (1 - 0.4 * u); D["pk"].update(p_pillow=1.0, p_sleeve=0.6, p_box=0.5)
        c = toby_shoulder(t, 9 * u, "neutral" if u < 0.5 else "determined", lerp(0, 90, u))
        cam(S, t, t_e3, sp["door"][1], (8.4, 0.6, 5.0), (8.0, 1.0, 4.9), (3.4, 5.6, 4.2), lens=28)
    shot(t_e3, e3)

    # ================= REFRAIN 3: shoulder slams, the door bulges like a pillow; the Dancer dances in himself; SLAM; neon shoes
    c3 = T["cuts"][3]

    def slam3(t, i):
        a, b, sl = c3[i]
        pre = t < sl
        D["door_ang"] = 7.0 if pre else 0.0
        if not pre: slam_fx(t, sl, 0.9)
        return pre, sl

    def r3_0(S, t):
        hall(t, dancer=None)
        pre, sl = slam3(t, 0)
        D["pk"]["p_pillow"] = 0.5 if pre else 0.0
        toby_shoulder(t, 9 if pre else 15)
        C(S, (9.4, 5.2, 4.8), (1.8, 7.2, 3.9), 24, 2, 0.0, t)
    shot(c3[0][0], r3_0)

    def r3_1(S, t):
        hall(t, dancer=None)
        pre, sl = slam3(t, 1)
        D["jiggle"] = 1
        toby_shoulder(t, 9 if pre else 15)
        kp = dr.to_world(DW - 0.48, -DT / 2 - 0.6, 3.75)
        C(S, kp + Vector((1.6, -3.2, 0.8)), kp + Vector((0, 0.4, 0)), 32, -4, 0.0, t)
    shot(c3[1][0], r3_1)

    def r3_2(S, t):                                 # POV: Toby's own shoulder hits the bulging door
        hall(t, dancer=None)
        pre, sl = slam3(t, 2)
        toby_shoulder(t, 9 if pre else 16)
        C(S, (-0.6, 3.4, 1.6), (3.0, 7.6, 4.4), 22, -6, 0.0, t)
    shot(c3[2][0], r3_2)

    def r3_3(S, t):                                 # low: a coat sleeve gets pulled back in
        hall(t, dancer=None)
        pre, sl = slam3(t, 3)
        a, b, _ = c3[3]
        D["door_ang"] = 9.0 if pre else 0.0
        D["pk"]["p_sleeve"] = (1.0 - 0.8 * clamp((t - a) / 0.1)) if pre else 0.0
        C(S, (6.2, 4.6, 1.5), (4.4, 7.6, 2.4), 24, 3, 0.0, t)
    shot(c3[3][0], r3_3)

    def r3_4(S, t):                                 # the Dancer dance-steps INTO the closet on his own, smiling -> SLAM, neon shoes
        hall(t, dancer=None)
        a, b, sl = c3[4]
        pre = t < sl
        C(S, (3.6, -3.6, 5.6), (3.4, 7.4, 3.4), 22, 0, 0.0, t)
        if pre:
            D["door_ang"] = 62
            u = clamp((t - a) / max(0.05, sl - a))
            dj = D["dj"].c; dj.at(2.8, lerp(7.2, 8.6, u), 0); k_ = math.sin(t * 12.6)
            dj.pose(armL=(160 + 12 * k_, -7), armR=(160 - 12 * k_, -7), legL=12 * k_, legR=-12 * k_, head=(0, -6, 8 * k_), bob=0.12 * abs(k_)); dj.face("grin")
            stand(toby, 5.0, 3.8, -30, "neutral", t, 1, 0.1, head=(-40, 0, 0))
        else:
            D["door_ang"] = 0.0; slam_fx(t, sl, 1.0); D["glow"] = True
            closet_dancer(t)
            stand(toby, 5.0, 3.8, -30, "neutral", t, 1, 0.1, head=(-10, 0, 0))
    shot(c3[4][0], r3_4)

    # ================= INSIDE (camera inside the closet): coats -> boxes + drums -> the Dancer under his lamp
    iw = W("inside")
    t_i2 = (iw[4] - 0.1) if len(iw) > 4 else 17.6
    t_i3 = (iw[5] - 0.05) if len(iw) > 5 else 18.5

    def toby_gap(t, ang=18, face="neutral"):
        D["door_ang"] = ang
        e = dr.to_world(DW, 0, 4.6)
        stand(toby, e.x + 0.9, e.y - 1.2, 200, face, t, 1, 0.08, head=(18, 4, 0))
        aim_arm(toby, "L", dr.to_world(DW - 0.3, -0.3, 4.0))

    def i1(S, t):
        closet(t, amt=0.3)
        toby_gap(t)
        D["room"] = None
        cam(S, t, sp["inside"][0], t_i2, (4.5, 7.7, 5.2), (4.3, 8.1, 5.1), (-0.4, 10.6, 4.6), (-0.4, 11.0, 4.5), lens=24)
    shot(c3[4][1], i1)

    def i2(S, t):
        closet(t)
        toby_gap(t)
        closet(t, amt=0.35)
        cam(S, t, t_i2, t_i3, (4.0, 8.4, 5.8), (4.2, 8.5, 5.7), (6.0, 12.4, 2.4), (6.1, 12.6, 2.8), lens=24)
    shot(t_i2, i2)

    def i3(S, t):
        closet(t)
        toby_gap(t)
        cam(S, t, t_i3, sp["inside"][1], (2.2, 7.6, 5.4), (2.25, 8.0, 5.3), (2.3, 12.0, 3.8), lens=24)
    shot(t_i3, i3)

    # ================= LIVES: CU the Dancer at home (picture, rug, lamp) -> reverse: Toby deadpan closes the door
    lw = W("lives")
    t_l2 = (lw[3] + 0.18) if len(lw) > 3 else 20.5

    def l1(S, t):
        closet(t)
        toby_gap(t)
        hp = D["dj"].c.head_pos()
        cam(S, t, sp["lives"][0], t_l2, hp + Vector((0.8, -3.6, 0.5)), hp + Vector((0.6, -3.1, 0.4)), hp + Vector((0.0, 0.4, -0.3)), lens=30)
    shot(sp["lives"][0] - 0.005, l1)

    def l2(S, t):
        hall(t, dancer=None)
        closet_dancer(t)
        u = clamp((t - t_l2) / 0.5)
        D["door_ang"] = 20 * (1 - 0.7 * ease(u))
        c = stand(toby, 5.9, 5.3, -60, "neutral", t, 1, 0.04, head=(-12, 0, 0))
        aim_arm(c, "L", dr.to_world(DW - 0.2, -0.9, 4.1))
        cam(S, t, t_l2, sp["lives"][1], (3.0, 0.6, 5.4), (3.1, 0.9, 5.35), (5.0, 6.4, 4.3), lens=26)
    shot(t_l2, l2)

    # ================= BAGS: Aunt Pam comes in from the snowy evening, cousins behind -> arms full of bags
    bw = W("bags")
    t_g2 = (bw[4] - 0.12) if len(bw) > 4 else 22.4

    def pam_bags(c, t, face="happy", suit=True, coat=True):
        if suit: hold1(c, "suitcase", "R", (0, 0, -1.9), (0, 0, 0))
        if coat:
            c.pose(armL=(38, 10), armR=(8, 6))
            place("redcoat", (0.0, -0.6, -1.55), (math.radians(38), 0, 0), parent=c.shL)
        c.face(face)

    def ben_bags(c, t):
        hold1(c, "backpack", "R", (0, 0, -1.9)); hold1(c, "giftbag", "L", (0, 0, -1.95))

    def ruby_bags(c, t):
        hold1(c, "sled", "R", (0, -0.2, -2.0), (math.radians(90), 0, 0)); hold1(c, "tin", "L", (0, -0.6, -1.85), (math.radians(90), 0, 0))

    def g1(S, t):
        hall(t, "arrive")
        a = sp["bags"][0]
        D["fdoor"].rotation_euler = (0, 0, math.radians(-100 * ease(clamp((t - a) / 0.45))))
        u = clamp((t - a - 0.2) / 1.0)
        pam.at(lerp(13.6, 7.6, ease(u)), -3.0, -90); pam.walk(t * 1.5, 0.5 * (u < 1)); pam_bags(pam, t)
        pam.pose(armL=(38, 2), armR=(8, 2), head=(-20, 0, 0), legL=20 * math.sin(t * 9) * (u < 1), legR=-20 * math.sin(t * 9) * (u < 1))
        ben.at(lerp(17.0, 13.0, ease(u)), -0.6, -100); ben.walk(t * 1.5, 0.4); ben_bags(ben, t); ben.face("grin")
        ruby.at(lerp(17.6, 13.4, ease(u)), -5.2, -80); ruby.walk(t * 1.5 + 0.5, 0.4); ruby_bags(ruby, t); ruby.face("happy")
        cam(S, t, a, t_g2, (3.6, -7.6, 5.4), (4.2, -7.0, 5.3), (9.6, -2.6, 4.4), lens=26)
    shot(sp["bags"][0] - 0.005, g1)

    def lineup(t, faces=("grin", "happy", "happy"), dancer=None):
        stand(ben, 3.0, -2.0, 6, faces[1], t, 4, 0.2); ben_bags(ben, t)
        stand(pam, 5.6, -3.2, 0, faces[0], t, 5, 0.2); pam_bags(pam, t)
        stand(ruby, 8.2, -2.0, -6, faces[2], t, 6, 0.2); ruby_bags(ruby, t)

    def g2(S, t):
        hall(t, "arrive")
        D["fdoor"].rotation_euler = (0, 0, math.radians(-100))
        lineup(t, ("happy", "grin", "happy"))
        cam(S, t, t_g2, sp["bags"][1], (5.6, -12.0, 5.8), (5.6, -11.2, 5.6), (5.6, -2.4, 3.6), lens=26)
    shot(t_g2, g2)

    # ================= REFRAIN 4: one bag per SHOVE, straight out of somebody's hands (gently), door slams, bulges round
    c4 = T["cuts"][4]
    who4 = [("pam", "suitcase", 1.6), ("ben", "backpack", 2.6), ("ruby", "sled", 2.4), ("ruby", "tin", 3.0), ("ben", "giftbag", 2.4)]

    def r4_cut(S, t, i):
        hall(t, dancer=None)
        a, b, sl = c4[i]
        nm, item, zc = who4[i]
        c = D[nm]
        E = Vector((3.2, 0.6, 5.0)); C(S, E, (5.0, 7.4, 3.8), 20, (-3, 3, -2, 2, 0)[i], 0.0, t)
        pre = t < sl
        stand(c, 6.3, 5.5, -62, "shocked" if pre else ("sleepy" if nm == "ruby" else "shocked"), t, 3, 0.05,
              armL=(55, 10), armR=(55, 10), head=(-10, 0, 0))
        if pre:
            u = clamp((t - a) / max(0.05, sl - a))
            D["door_ang"] = 76
            P = Vector((lerp(5.2, 4.0, u), lerp(6.6, 7.7, u), zc))
            place(item, P + (Vector((0, 0, 1.2)) if item in ("suitcase", "backpack", "giftbag") else Vector((0, 0, 0))),
                  (0, 0, 0.3) if item != "sled" else (math.radians(70), 0, 0.4))
            pov_on_item(S, P + Vector((0, 0, 0.2)), 0.75, 0.5)
        else:
            D["door_ang"] = 0.0; slam_fx(t, sl)
            pov_on_door(S, 2.6, 3.5, 3.4)
            if i == 4: D["jiggle"] = 1
    for i, (a, b, sl) in enumerate(c4):
        shot(a, lambda S, t, i=i: r4_cut(S, t, i))

    # ================= COAT: CU Aunt Pam smiling, coat over her arm, walks to the closet -> her hand on the jiggling knob; Toby's eyes slide
    kw = W("coat")
    t_k2 = (kw[4] - 0.12) if len(kw) > 4 else 25.8

    def k1(S, t):
        hall(t, dancer=None)
        a = sp["coat"][0]; u = clamp((t - a) / 1.4)
        pam.at(lerp(4.4, 4.0, u), lerp(0.2, 3.0, u), 180 + 8); pam.walk(t * 1.5, 0.45); pam_bags(pam, t, "happy", suit=False)
        pam.pose(armL=(38, 10), armR=(10 + 20 * math.sin(t * 9), 6), head=(0, -4, 0),
                 legL=18 * math.sin(t * 9), legR=-18 * math.sin(t * 9))
        stand(ben, 0.6, -3.4, 10, "happy", t, 4, 0.2); stand(ruby, 8.0, -3.0, -20, "happy", t, 6, 0.2)
        hp = pam.head_pos()
        C(S, hp + Vector((-0.8, 3.6, 0.4)), hp + Vector((0, 0, -0.25)), 30, 0, 0.0, t)
    shot(sp["coat"][0] - 0.005, k1)

    def k2(S, t):
        hall(t, dancer=None)
        u = clamp((t - t_k2) / 0.5)
        D["jiggle"] = 1; D["creak"] = 1
        p = pam; p.at(2.8, 5.0, 175); p.idle(t, 5, 0.04, head=(-10, 6, 0)); p.face("happy")
        kp = dr.to_world(DW - 0.48, -DT / 2 - dr.disp(bulge_at(t), DW - 0.48, 3.75) - 0.45, 3.75)
        aim_arm(p, "L", body(p, (-1.6, -0.4, -0.8)).lerp(kp, ease(u)))
        p.shR.rotation_euler = (math.radians(-38), math.radians(-10), 0)
        place("redcoat", (0.0, -0.6, -1.55), (math.radians(38), 0, 0), parent=p.shR)
        stand(toby, 7.0, 4.5, -30, "sideeye", t, 1, 0.04, head=(-14, 0, 0))
        cam(S, t, t_k2, sp["coat"][1], (3.8, -3.4, 5.6), (3.9, -2.8, 5.5), (4.3, 7.0, 4.3), lens=24)
    shot(t_k2, k2)

    # ================= GONE: Mom reaches for the present -> only the gold ribbon curl; CU Mom gasps holding it up
    gw = W("gone")
    t_n2 = (gw[3] - 0.12) if len(gw) > 3 else 27.6

    def n1(S, t):
        hall(t)
        u = clamp((t - sp["gone"][0]) / 0.6)
        stand(mom, -2.2, 4.8, 165, "curious", t, 3, 0.05, head=(0, 12, 0))
        aim_arm(mom, "R", Vector((-2.0 + 0.3 * u, 7.1, 3.0 + 0.2 * (1 - u))))
        cam(S, t, sp["gone"][0], t_n2, (0.6, 4.0, 5.4), (0.4, 4.3, 5.3), (-2.0, 7.2, 3.2), lens=28)
    shot(sp["gone"][0] - 0.005, n1)

    def n2(S, t):
        hall(t)
        D["placed"].add("curl")
        c = stand(mom, -2.2, 4.6, 18, "shocked", t, 3, 0.05, armL=(30, 10), head=(0, -4, 0))
        aim_arm(c, "R", c.head_pos() + Vector((1.2, -1.8, -0.3)))
        place("curl", (0, -0.1, -2.1), (math.pi / 2, 0, 0), parent=c.shR)
        cam_face(S, t, c, 5.0, 30, t_n2, t_n2 + 0.9, 0.6, 0.2, 0.9)
    shot(t_n2, n2)

    # ================= LOOKED: all four turn and stare at Toby -> reverse CU Toby
    ow_ = W("looked")
    t_o2 = (ow_[2] - 0.12) if len(ow_) > 2 else 29.3
    TBY = (2.6, -4.6)

    def group_stare(t, t0, faces=("shocked", "curious", "shocked", "curious")):
        k = ease(clamp((t - t0) / 0.25))
        for c, (x, y), f, base in ((mom, (-0.1, 5.5), faces[0], 180), (pam, (4.9, 5.2), faces[1], 180),
                                   (ben, (0.75, 2.6), faces[2], 180), (ruby, (4.05, 2.4), faces[3], 180)):
            yw = yaw_to(x, y, *TBY)
            stand(c, x, y, lerp(base, yw, k) if abs(base - yw) < 180 else lerp(base - 360, yw, k), f if k > 0.5 else "neutral", t, 5, 0.05)
        place("redcoat", (0.0, -0.6, -1.55), (math.radians(38), 0, 0), parent=pam.shL); pam.shL.rotation_euler = (math.radians(-38), math.radians(10), 0)

    def o1(S, t):
        hall(t, dancer=None)
        group_stare(t, sp["looked"][0])
        cam(S, t, sp["looked"][0], t_o2, (2.4, -5.2, 6.4), (2.3, -4.7, 6.3), (2.1, 4.6, 4.0), lens=22)
    shot(sp["looked"][0] - 0.005, o1)

    def o2(S, t):
        hall(t, dancer=None)
        c = stand(toby, TBY[0], TBY[1], 175, "neutral", t, 1, 0.05)
        cam_face(S, t, c, 4.4, 32, t_o2, sp["looked"][1], 0.4, 0.15, -0.5)
    shot(t_o2, o2)

    # ================= TURN: CU Toby, one small nod -> hand flat on the bulging door, opens it a hand's width
    tw = W("turn")
    t_t2 = (tw[2] - 0.12) if len(tw) > 2 else 30.8

    def t1(S, t):
        hall(t, dancer=None)
        c = stand(toby, TBY[0], TBY[1], 175, "neutral", t, 1, 0.05, head=(0, nod(t, tw[1] if len(tw) > 1 else 30.27), 0))
        cam_face(S, t, c, 3.6, 34, sp["turn"][0], t_t2, 0.3, 0.1, 0.4)
    shot(sp["turn"][0] - 0.005, t1)

    def t2(S, t):
        hall(t, dancer=None)
        u = clamp((t - t_t2) / 0.35); v = clamp((t - T["open5"]) / 0.3)
        D["door_ang"] = 12 * ease(v)
        c = toby; c.at(lerp(6.6, 6.0, u), lerp(3.0, 5.2, u), -140); c.walk(t * 1.6, 0.4 * (u < 1)); c.face("neutral")
        aim_arm(c, "L", dr.front_pt(3.3, 4.2, 0.1))
        if t >= T["open5"]: aim_arm(c, "L", dr.to_world(DW - 0.1, -0.3, 4.2))
        cam(S, t, t_t2, sp["turn"][1], (2.6, -2.6, 5.6), (2.8, -2.1, 5.5), (5.2, 6.2, 4.0), lens=22)
    shot(t_t2, t2)

    # ================= REFRAIN 5 (inside, POV): Toby's arm shoves deeper per word: coats / drums / sled / past the Dancer / the gold bow
    r5 = W("r5")
    c5 = [x - 0.02 for x in r5] if len(r5) == 5 else [31.81, 31.98, 32.15, 32.32, 32.48]
    t_fam = c5[4] + 0.18
    R5 = [((3.6, 8.0, 5.4), (0.4, 10.6, 3.8), (0.7, 10.2, 4.2)),
          ((4.2, 8.0, 5.6), (5.4, 10.6, 3.2), (4.8, 10.0, 4.2)),
          ((3.4, 8.0, 4.8), (1.0, 10.2, 2.2), (1.5, 9.7, 3.0)),
          ((3.8, 8.0, 5.2), (2.4, 11.6, 4.2), (3.7, 11.2, 4.4)),
          ((4.4, 8.2, 5.8), (5.8, 13.2, 3.8), (5.75, 13.05, 4.15))]

    def r5_cut(S, t, i):
        closet(t, dj=(1.9, 11.6) if i >= 3 else (2.8, 11.6))
        D["door_ang"] = 12
        if i >= 3: D["dj"].c.face("grin")
        E, G, H = R5[i]
        a = c5[i]; u = clamp((t - a) / 0.15)
        C(S, Vector(E) + Vector((0, 0.15 * u, 0)), G, 22, (2, -3, 3, -2, 0)[i], 0.0, t)
        hp = Vector(H) + (Vector(G) - Vector(E)).normalized() * (0.35 * u - 0.2)
        pov_open(S, "R", hp, 0.9, 2.2, 0.8, 0.5)
        if i == 1: D["cym"].rotation_euler = (0.15 + 0.12 * math.sin(t * 60), 0.08 * math.cos(t * 55), 0)
    for i in range(5):
        shot(c5[i], lambda S, t, i=i: r5_cut(S, t, i))

    def fam(S, t):                                  # cut-in from outside: the family leans in, holding their breath
        hall(t, dancer=None)
        D["door_ang"] = 12
        for c, (x, y), yw in ((mom, (1.3, 0.9), 175), (pam, (3.7, -0.5), 185), (ben, (2.4, -2.5), 180)):
            stand(c, x, y, yw, "puff", t, 2, 0.04, head=(0, -8, 0)); c.pose(lean=10, head=(0, -8, 0), armL=(10, 8), armR=(10, 8))
            c.head.scale = (1.15, 1.0, 1.04)
        place("redcoat", (0.0, -0.6, -1.55), (math.radians(38), 0, 0), parent=pam.shL); pam.shL.rotation_euler = (math.radians(-38), math.radians(10), 0)
        C(S, (2.5, 5.0, 5.6), (2.5, -0.6, 4.5), 24, 0, 0.0, t)
    shot(t_fam, fam)

    # ================= FELL: the present slides out, the door clicks shut -> the floor: nothing on it -> Mom + cousins cheer
    fw = W("fell")
    t_f2 = (fw[2] - 0.1) if len(fw) > 2 else 33.8
    t_f3 = t_f2 + 0.55

    def f1(S, t):
        hall(t, dancer=None)
        a = sp["fell"][0] + 0.16
        u = clamp((t - a) / 0.5)
        D["door_ang"] = 12 * (1 - ease(clamp((t - T["click"] + 0.15) / 0.15)))
        c = toby; c.at(5.5, 4.6, -140); c.idle(t, 1, 0.05); c.face("neutral")
        P = Vector((lerp(4.6, 5.0, ease(u)), lerp(7.6, 3.4, ease(u)), 3.1))
        place("present", P, (0, 0, math.radians(-40)))
        aim_arm(c, "L", P + Vector((-0.6, 0.2, 0.6))); aim_arm(c, "R", P + Vector((0.6, 0.2, 0.6)))
        cam(S, t, a, t_f2, (1.2, 0.0, 5.4), (1.4, 0.3, 5.3), (4.8, 6.2, 3.8), lens=24)
    shot(sp["fell"][0] + 0.16, f1)

    def f2(S, t):                                   # low wide: the floor in front of the closet is perfectly clean
        hall(t, dancer=None)
        cam(S, t, t_f2, t_f3, (3.6, -1.6, 1.0), (3.4, -1.0, 0.95), (3.0, 7.8, 1.4), lens=22)
    shot(t_f2, f2)

    def f3(S, t):
        hall(t, dancer=None)
        u = clamp((t - t_f3) / 0.25)
        stand(mom, 2.4, 1.8, 180, "shocked" if u < 0.5 else "happy", t, 3, 0.0, armL=(30, 35), armR=(30, 35), head=(0, -4, 0))
        cam(S, t, t_f3, sp["fell"][1], (2.4, 5.8, 4.4), (2.4, 5.5, 4.4), (2.4, -0.4, 4.0), lens=22)
    shot(t_f3, f3)

    # ================= HUG: Aunt Pam's side hug, present in Toby's hands (love) -> she hands him her red coat (wink)
    uw = W("hug")
    t_u2 = (uw[4] - 0.1) if len(uw) > 4 else 36.2
    t_take = (uw[8] - 0.1) if len(uw) > 8 else 36.8
    TH = (4.4, 2.6)

    def u1(S, t):
        hall(t, dancer=None)
        c = stand(toby, TH[0], TH[1], -6, "neutral", t, 1, 0.05)
        carry(c, "present", 1.45, 0.55, (0, 0, 0.1), 0.85)
        p = pam; p.at(TH[0] - 3.0, TH[1] + 0.95, 12); p.idle(t, 5, 0.05, head=(16, 0, -10)); p.face("love")
        place("redcoat", (0.0, -0.6, -1.55), (math.radians(38), 0, 0), parent=p.shL); p.shL.rotation_euler = (math.radians(-38), math.radians(10), 0)
        aim_arm(p, "R", Vector((TH[0] + 1.1, TH[1] + 1.05, 4.35)))
        cam(S, t, sp["hug"][0], t_u2, (3.0, -5.2, 5.4), (3.0, -4.6, 5.3), (3.0, 3.0, 4.3), lens=26)
    shot(sp["hug"][0] - 0.005, u1)

    def u2(S, t):
        hall(t, dancer=None)
        took = t >= t_take
        c = stand(toby, TH[0], TH[1], -55, "neutral", t, 1, 0.05)
        carry(c, "present", 1.45, 0.55, (0, 0, 0.1), 0.85) if not took else None
        if took:
            c.pose(armL=(38, 10), armR=(10, 4)); place("redcoat", (0.0, -0.6, -1.55), (math.radians(38), 0, 0), parent=c.shL)
            place("present", (TH[0] + 1.6, TH[1] - 0.2, 0.03), (0, 0, 0.3))
        p = pam; p.at(TH[0] - 4.4, TH[1] - 0.2, 60); p.idle(t, 5, 0.05, head=(0, 0, 0)); p.face("wink")
        if not took:
            place("redcoat", (0.0, -0.5, -1.9), (math.radians(90), 0, 0), parent=p.shR)
            aim_arm(p, "R", Vector((TH[0] - 2.8, TH[1] - 0.6, 3.7)))
        hp = p.head_pos()
        cam(S, t, t_u2, sp["hug"][1], (2.6, -5.4, 5.6), (2.6, -4.8, 5.5), (2.4, 2.6, 4.0), lens=26)
    shot(t_u2, u2)

    # ================= LOOP: the red coat in, Mom hip-slams with him -> all backs on the door, deadpan -> frame 0
    pw = W("loop")
    t_p2 = (pw[3] - 0.12) if len(pw) > 3 else 38.7
    t_p3 = (pw[-1] - 0.02) if pw else 39.4

    def p1(S, t):
        hall(t, dancer=None)
        sl = T["loopslam"]; pre = t < sl
        u = clamp((t - sp["loop"][0]) / max(0.1, sl - sp["loop"][0]))
        D["door_ang"] = 38 * (1 - ease(u)) if pre else 0.0
        if pre:
            c = stand(toby, 3.8, 4.6, 180, "neutral", t, 1, 0.05)
            place("redcoat", (lerp(3.6, 3.0, u), lerp(6.4, 8.4, u), 4.6), (0.3, 0, 0))
            aim_arm(c, "L", Vector((3.0, 7.6, 4.2))); aim_arm(c, "R", Vector((3.9, 7.6, 4.0)))
            stand(mom, 0.0, 4.0, 60, "neutral", t, 3, 0.1)
        else:
            slam_fx(t, sl, 0.8)
            lean_door(toby, 3.9, 5.5, 0, 0, "neutral", t)
            lean_door(mom, -0.2, 5.5, 0, 0, "neutral", t)
            toby.at(3.9, 5.5, 0, tilt=(-6 * (1 - bump(t, sl, 6, 1)), 0)); mom.at(-0.2, 5.5, 0, tilt=(-6, -3))
        cam(S, t, sp["loop"][0], t_p2, (2.6, -3.6, 5.6), (2.6, -3.0, 5.5), (2.6, 6.4, 4.2), lens=24)
    shot(sp["loop"][0] - 0.005, p1)

    t_p3 = S.total - 0.3                            # loop whip only in the last 0.3 s (after the word-less tail)
    t_p2b = (pw[7] - 0.1) if len(pw) > 7 else t_p2 + 0.6

    def family_door(t):
        """PAYOFF: the whole family, backs flat against the shut closet, arms crossed, deadpan like Toby.
        Red coat sleeve in the top seam, the Dancer's neon shoes glowing under the door, the tree lit."""
        hall(t, dancer=None)
        for c, x, y in ((mom, -1.0, 5.55), (toby, 2.8, 5.55), (pam, 6.6, 5.55), (ben, 0.9, 2.9), (ruby, 4.6, 2.9)):
            c.at(x, y, 0, tilt=(-5, 0)); c.idle(t, 2, 0.03, armL=(76, -46), armR=(68, -46)); c.face("neutral")
        D["pk"]["p_red"] = True; D["glow"] = True

    def p2(S, t):
        family_door(t)
        cam(S, t, t_p2, t_p2b, (8.6, -2.6, 5.8), (8.2, -2.2, 5.7), (3.2, 5.6, 4.1), lens=22)
    shot(t_p2, p2)

    t_p2c = (pw[-1] + 0.45) if pw else t_p2b + 0.9

    def p2b(S, t):                                  # front: the whole line-up, closed closet, garland, tree
        family_door(t)
        cam(S, t, t_p2b, t_p2c, (2.4, -6.4, 6.2), (2.4, -5.4, 6.0), (2.4, 5.6, 4.6), (2.4, 5.6, 4.7), lens=22)
    shot(t_p2b, p2b)

    def p2c(S, t):                                  # word-less tail: slow push on Toby, deadpan, one side-eye to camera
        family_door(t)
        toby.face("sideeye" if t > t_p2c + 0.5 else "neutral")
        hp = toby.head_pos()
        cam(S, t, t_p2c, t_p3, hp + Vector((0.4, -4.8, 1.9)), hp + Vector((0.3, -4.0, 1.7)), hp + Vector((0.0, 0, -0.6)), lens=28)
    shot(t_p2c, p2c)

    def p3(S, t):                                   # loop whip into frame 0 (camera swings in fast with a roll)
        D["bulge"] = 0.0
        u = clamp((t - t_p3) / 0.3)
        frame0(S, t, 0.0)
        D["pk"]["p_red"] = False; D["glow"] = False
        k = 1.0 - eout(u)
        C(S, F0P0 + Vector((6.0 * k, 2.0 * k, 0.8 * k)), F0G + Vector((7.0 * k, 0, 0)), 24, -25 * k, 0.0, t)
    shot(t_p3, p3)

    shots.sort(key=lambda x: x[0])
    return shots


def closet_dancer(t, x=2.3, y=12.0):
    """The Dancer at home inside the closet (hidden from the hall when the door is shut)."""
    return dancer_at(t, x, y, 0, amt=0.7)


# =============================================================================== frame
def frame(S, t):
    reset(S, t)
    fn = D["shots"][0][1]
    for t0, f in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    if D.get("set") in ("H", "CL"):
        apply_closet(t)
        if D.get("set") == "H" and t >= D["T"]["djin"] and D["dj"].c.root.location.x > 500 and D["door_ang"] > 0.5:
            closet_dancer(t)
    apply_door(t)
    apply_mood(t)
    apply_key()
    apply_kick(S)
