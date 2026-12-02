"""Air mattress (TOBY'S CRAZY WORLD #8, HUFF) – 3D scenes (Agent 2, Animator). Shot list with times: ANIMATOR.md.

World layout (studs, +z up). Most cameras look +y.
  LR  the LIVING ROOM = this year's sleepover room, x -14..14, y -24..10, ceiling z 15.
      Back wall (y 10): big WINDOW x -3.2..3.2 z 3..9.6 (moon, stars, snowy yard where the Dancer sleep-dances),
      string lights round it, WALL CLOCK (no numbers) above Ben's headboard, DOORWAY to the warm hallway x -11.6..-8.4.
      Ben's real bed x -6.6..-2.2, Ruby's real bed x 2.2..6.6 (headboards on the back wall, y 1.8..9.8),
      nightstand + glowing STAR NIGHTLIGHT between them, Christmas TREE in the back-right corner (the warm light source).
      Toby's AIR MATTRESS on the floor in front of the beds (flat: x -3.3..3.3, y -7.2..0.8) - it grows into a
      4-tier quilted tower (base 15.6 x 13.6) in the open middle of the room. Left wall: low window to the snowy sidewalk.
  OUT x = 300: backyard (fence, kiddie pool + giant ring float, red/yellow bouncy castle) - summer green or December snow;
      x = 420: Toby's front door (wreath, porch light) for the arrival.
Fixed cast (cast.py): Toby ("I"), Jay, Dancer. Extras: Ben + Ruby (cousins, pyjamas), Mom (teal sweater, plain camera).

SYSTEMS (all in this file):
  RoundBox   a rounded box mesh rebuilt every frame from (w, d, h, radius, sag, wrinkle) -> the mattress tiers.
  Mattress   global shape timeline: flat/wrinkled -> one clear step per HUFF -> sighs flat -> pops back every hour ->
             flat on the floor -> grows tier by tier while Toby sleep-huffs -> the tallest bed in the house.
  Hose       valve on the mattress -> two-segment hose through Toby's hands -> nozzle at the mouth. Air pulse + puff per HUFF.
  Hole       taped hole (patch flaps), white cartoon air wisp hissing out.
"""
from blox import *
from cast import Toby, Jay, Dancer, dance
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

D = {}
GREEN, GREEN_D, MUSTARD, SKIN = "#2F7A47", "#24613A", "#E0A526", "#F5CDA6"
SNOW = "#EEF3F8"
OX = 300.0          # backyard
AX = 420.0          # front door (arrival)
MBLUE, MLINE = "#5C9AEC", "#3B6FC4"


# =============================================================================== small helpers
def bx(x0, x1, y0, y1, z0, z1, m, bev=0.0, name="b"):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bev, name=name)


def uniq(hexcol, rough=0.45, emit=0.0):
    return mat(hexcol, rough, emit=emit).copy()


def set_emit(m, e):
    b = m.node_tree.nodes["Principled BSDF"]
    if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = e


def set_col(m, hexcol):
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(hexcol), 1); m.diffuse_color = (*srgb(hexcol), 1)


def mesh_obj(verts, faces, m, name):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat(m) if isinstance(m, str) else m)
    return o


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
    """Wall along y at x. holes = [(hy0, hy1, hz0, hz1)]."""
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


def frame_x(x0, x1, z0, z1, y, col="#FFFFFF", th=0.3, cross=False, name="wframe"):
    p = [bx(x0 - th, x1 + th, y - 0.3, y + 0.3, z0 - th, z0, col, 0.03), bx(x0 - th, x1 + th, y - 0.3, y + 0.3, z1, z1 + th, col, 0.03),
         bx(x0 - th, x0, y - 0.3, y + 0.3, z0, z1, col, 0.03), bx(x1, x1 + th, y - 0.3, y + 0.3, z0, z1, col, 0.03)]
    if cross:
        xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
        p += [bx(xm - 0.08, xm + 0.08, y - 0.1, y + 0.1, z0, z1, col), bx(x0, x1, y - 0.1, y + 0.1, zm - 0.08, zm + 0.08, col)]
    return join(p, name)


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


def face_cam(o, S, p):
    d = S.camera.matrix_basis.translation - Vector(p)
    if d.length < 1e-4: return
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy)); return l


def yaw_to(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))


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


def hand_c(c, side):
    """World centre of a figure's hand block."""
    sh = c.shR if side == "R" else c.shL
    return c._chain(c.root, c.hip, sh) @ Vector((0, 0, -1.68))


def bump(t, t0, k=9.0, a=0.06):
    return a * math.exp(-max(0.0, t - t0) * k) * (t >= t0)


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
        gl.inputs["Strength"].default_value = 0.55
        gl.inputs["Size"].default_value = 0.5
        L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], out.inputs[0])
        sc.render.use_compositing = True
    except Exception as e:
        print("[air-mattress] no bloom:", e)


# =============================================================================== camera
ROOMS = {"LR": ((-13.4, 13.4), (-23.4, 9.4), (0.4, 14.4))}


def C(S, p, g, lens=30, roll=0.0, shake=0.0, t=0.0):
    p = Vector(p)
    r = ROOMS.get(D.get("room"))
    if r:
        p.x = clamp(p.x, *r[0]); p.y = clamp(p.y, *r[1]); p.z = clamp(p.z, *r[2])
    S.cam(p, Vector(g), lens, roll=roll, shake=shake, t=t)
    D["tgt"] = Vector(g)


def cam(S, t, t0, t1, p0, p1, g0, g1=None, lens=30, lens1=None, shake=0.012, roll=0.0, roll1=None):
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = 0.5 * u + 0.5 * ease(u)
    p = Vector(p0).lerp(Vector(p1), u); g = Vector(g0).lerp(Vector(g0 if g1 is None else g1), u)
    C(S, p, g, lerp(lens, lens1 or lens, u), lerp(roll, roll if roll1 is None else roll1, u), shake, t)


def cam_face(S, t, c, dist, lens=40, t0=0.0, t1=1.0, push=0.0, up=0.15, side=0.0, dz=-0.35, shake=0.012, roll=0.0):
    hp = c.head_pos(); fd = c.face_dir(); fd.z = 0
    if fd.length < 1e-3: fd = Vector((0, -1, 0))
    fd.normalize()
    sv = fd.cross(Vector((0, 0, 1)))
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = 0.5 * u + 0.5 * ease(u)
    d = dist - push * u
    C(S, hp + fd * d + Vector((0, 0, up)) + sv * side, hp + Vector((0, 0, dz)) + sv * side * 0.35, lens, roll, shake, t)


# =============================================================================== ROUND BOX (mattress tiers)
def _axis_params(n_in):
    edge = [0.5 + 0.5 * k / 4 for k in range(1, 5)]
    inner = list(np.linspace(-0.5, 0.5, n_in + 1))
    return [-e for e in reversed(edge)] + inner + edge


class RoundBox:
    """Closed rounded box whose vertices are recomputed every frame: set(cx, cy, z0, w, d, h, r, sag, wrinkle)."""

    def __init__(self, name, m, nin=(14, 16, 3)):
        ax = [_axis_params(n) for n in nin]
        verts, faces = [], []
        for axis in range(3):
            a, b = [i for i in range(3) if i != axis]
            for sgn in (-1, 1):
                base = len(verts); ua, ub = ax[a], ax[b]; nb = len(ub)
                for x in ua:
                    for y in ub:
                        v = [0.0, 0.0, 0.0]; v[axis] = sgn; v[a] = x; v[b] = y; verts.append(v)
                for i in range(len(ua) - 1):
                    for j in range(nb - 1):
                        faces.append((base + i * nb + j, base + (i + 1) * nb + j, base + (i + 1) * nb + j + 1, base + i * nb + j + 1))
        me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        n = len(me.vertices); U = np.zeros(n * 3); me.vertices.foreach_get("co", U)
        self.U = U.reshape(n, 3); self.me = me
        self.o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(self.o)
        self.o.data.materials.append(m)

    def set(self, cx, cy, z0, w, d, h, r, sag=0.0, wrinkle=0.0, seed=0.0, sq=1.0):
        if h < 0.03:
            self.o.hide_render = True; return
        self.o.hide_render = False
        A = np.array([w / 2, d / 2, h / 2])
        r = min(r, 0.98 * A.min())
        U = self.U; s = np.sign(U); au = np.abs(U)
        core = s * np.minimum(au / 0.5, 1.0) * (A - r)
        e = s * np.maximum(0.0, (au - 0.5) / 0.5)
        nrm = e / np.maximum(1e-9, np.linalg.norm(e, axis=1, keepdims=True))
        P = core + r * nrm
        if sag or wrinkle:
            fx = np.clip(P[:, 0] / A[0], -1, 1); fy = np.clip(P[:, 1] / A[1], -1, 1)
            up = np.clip((P[:, 2] + A[2]) / (2 * A[2]), 0, 1)
            bowl = (1 - fx ** 2) * (1 - fy ** 2)
            P[:, 2] -= sag * h * 0.45 * bowl * up
            wr = wrinkle * 0.075 * (np.sin(fx * 11 + seed) * np.cos(fy * 8 + 1.3 * seed) + 0.55 * np.sin(fx * 23 - fy * 17 + seed))
            P[:, 2] += wr * up
            P[:, 0] += wrinkle * 0.06 * np.sin(fy * 13 + up * 5) * (np.abs(fx) > 0.85)
            P[:, 1] += wrinkle * 0.06 * np.sin(fx * 11 + up * 4) * (np.abs(fy) > 0.85)
        P[:, 0] *= 1.0 / math.sqrt(sq); P[:, 1] *= 1.0 / math.sqrt(sq); P[:, 2] = (P[:, 2] + A[2]) * sq - A[2]
        P += np.array([cx, cy, z0 + h / 2])
        self.me.vertices.foreach_set("co", P.astype(np.float32).ravel()); self.me.update()


def quilt_mat(name, base=MBLUE, line=MLINE, scale=0.42):
    """Vinyl air-mattress quilting: puffy square tiles (bump) with darker seams, plus a wrinkle bump D['wr_bump']."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.38
    if "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = 0.25
    tc = N.new("ShaderNodeTexCoord")
    ve = N.new("ShaderNodeTexVoronoi"); ve.distance = 'CHEBYCHEV'; ve.feature = 'DISTANCE_TO_EDGE'
    ve.inputs["Scale"].default_value = scale; ve.inputs["Randomness"].default_value = 0.0
    L.new(tc.outputs["Object"], ve.inputs["Vector"])
    seam = N.new("ShaderNodeMapRange"); seam.inputs["From Min"].default_value = 0.015; seam.inputs["From Max"].default_value = 0.05
    seam.inputs["To Min"].default_value = 1.0; seam.inputs["To Max"].default_value = 0.0
    L.new(ve.outputs["Distance"], seam.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    ins = [i for i in mx.inputs if i.type == 'RGBA']
    ins[0].default_value = (*srgb(base), 1); ins[1].default_value = (*srgb(line), 1)
    L.new(seam.outputs["Result"], mx.inputs[0])
    L.new([o for o in mx.outputs if o.type == 'RGBA'][0], b.inputs["Base Color"])
    puffy = N.new("ShaderNodeMapRange"); puffy.inputs["From Min"].default_value = 0.0; puffy.inputs["From Max"].default_value = 0.45
    L.new(ve.outputs["Distance"], puffy.inputs["Value"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6
    if "Detail" in nz.inputs: nz.inputs["Detail"].default_value = 3.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    b1 = N.new("ShaderNodeBump"); b1.inputs["Strength"].default_value = 0.0; b1.inputs["Distance"].default_value = 0.4
    L.new(nz.outputs["Fac"], b1.inputs["Height"])
    b2 = N.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = 0.55; b2.inputs["Distance"].default_value = 0.25
    L.new(puffy.outputs["Result"], b2.inputs["Height"]); L.new(b1.outputs["Normal"], b2.inputs["Normal"])
    L.new(b2.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*srgb(base), 1)
    D["wr_bump"].append(b1.inputs["Strength"])
    return m


# =============================================================================== MATTRESS SHAPES
GIANT = [(20.6, 13.6, -5.6, 2.55), (19.4, 12.0, -5.2, 2.25), (18.4, 10.8, -4.95, 2.1), (17.6, 10.0, -4.6, 2.15)]
XS = {"ben": -6.45, "toby": -2.15, "ruby": 2.15, "dj": 6.45}      # four side by side on top (4.3 apart)


def shp(t0, sag=0.0, wr=0.0, rest=None):
    """t0 = tier0 (w, d, cy, h); rest = heights of tiers 1-3 (dims from GIANT)."""
    v = np.zeros(18)
    v[0:4] = t0
    for i in range(1, 4):
        w, d, cy, _ = GIANT[i]
        v[4 * i:4 * i + 4] = (w, d, cy, (rest or (0, 0, 0))[i - 1])
    v[16], v[17] = sag, wr
    return v


FLAT = shp((6.6, 8.0, -3.2, 0.32), 0.5, 1.0)
R1STEPS = [shp((6.6 + 0.16 * k, 8.0 + 0.12 * k, -3.2 - 0.02 * k, h), 0.5 * (1 - k / 5), 1.0 - k / 5)
           for k, h in enumerate((0.32, 0.8, 1.25, 1.7, 2.1, 2.45))]
PLUMP = R1STEPS[5]
MID = shp((7.2, 8.4, -3.25, 1.7), 0.3, 0.3)
SAGGED = shp((7.0, 8.3, -3.2, 1.25), 0.6, 0.5)
FLOORFLAT = shp((6.6, 8.0, -3.2, 0.2), 0.25, 1.2)
R4STEPS = [shp((9.5, 9.6, -3.9, 1.6)), shp((13.5, 11.0, -4.6, 2.5)),
           shp((20.0, 12.4, -5.2, 2.6), rest=(2.3, 0, 0)), shp((20.4, 13.2, -5.5, 2.55), rest=(2.25, 2.1, 0)),
           shp(GIANT[0], rest=(GIANT[1][3], GIANT[2][3], GIANT[3][3]))]
GIANTV = R4STEPS[4]


def grown(k):
    v = GIANTV.copy()
    for i in range(4): v[4 * i + 3] *= (1 + 0.012 * k)
    for i in range(4): v[4 * i] += 0.08 * k; v[4 * i + 1] += 0.06 * k
    return v


def ev_vec(ev, t):
    """ev = [(t, vec, dur)] sorted. Snappy (back) when dur <= 0.12, smooth otherwise."""
    prev = ev[0][1]
    for i, (te, v, du) in enumerate(ev):
        if t < te: return prev
        nxt = ev[i + 1][0] if i + 1 < len(ev) else 1e9
        if t < nxt:
            u = (t - te) / max(1e-3, du)
            k = (back(u, 2.2) if du <= 0.12 else ease(u)) if u < 1 else 1.0
            return prev + (v - prev) * k
        prev = v
    return prev


def tiers(ms):
    """[(w, d, cy, h, z0)] of the visible tiers (stacked, slightly squeezed into each other)."""
    out = []; z = 0.0
    for i in range(4):
        w, d, cy, h = ms[4 * i:4 * i + 4]
        if h < 0.05: break
        out.append((w, d, cy, h, z)); z += h - 0.12
    return out


def mtop(x=0.0, y=None):
    ms = D["ms"]; T_ = tiers(ms)
    w, d, cy, h, z0 = T_[-1]
    if y is None: y = cy
    fx = clamp(x / (w / 2), -1, 1); fy = clamp((y - cy) / (d / 2), -1, 1)
    return z0 + h - ms[16] * h * 0.45 * (1 - fx * fx) * (1 - fy * fy)


def mback():
    w, d, cy, h, z0 = tiers(D["ms"])[-1]
    return cy + d / 2


# =============================================================================== POV hands (green hoodie sleeves, real fists)
def build_pov():
    D["pov"] = {}
    for sd in ("L", "R"):
        sx = 1 if sd == "R" else -1
        p = empty((0, 0, -80), name="povg_" + sd); p.rotation_mode = 'QUATERNION'
        box((0.62, 0.5, 0.62), (0, 0, 0.12), SKIN, 0.12, parent=p)                         # palm / fist
        for k in range(4):                                                                     # curled fingers (knuckles)
            box((0.15, 0.24, 0.3), (-0.23 + k * 0.155, -0.2, -0.24), SKIN, 0.05, parent=p)
        box((0.2, 0.22, 0.44), (-sx * 0.36, 0.12, -0.02), SKIN, 0.06, rot=(0.35, 0, 0), parent=p)   # thumb on the inner side
        box((0.72, 0.6, 0.16), (0, 0, 0.5), "#FFFFFF", 0.03, parent=p)                     # cuff stripe
        box((0.7, 0.6, 6.0), (0, 0, 3.58), GREEN, 0.06, parent=p)                           # sleeve
        D["pov"][sd] = p
    show_pov(False)


def show_pov(on):
    for p in D["pov"].values(): show(p, on)


def pov_hands(S, A):
    """Both POV fists on the hose in camera space (left lower-left, right a bit further, lower-right). Returns N, PL, PR."""
    M = S.camera.matrix_basis
    N = M @ Vector((0.0, -1.05, -0.35))
    PL = M @ Vector((-0.32, -1.25, -3.0)); PR = M @ Vector((0.3, -1.05, -3.95))
    pov_grip(S, "L", PL, 2.5, 2.3); pov_grip(S, "R", PR, 2.5, 2.3)
    return N, PL, PR


def pov_grip(S, side, P, spread=1.4, down=2.3):
    M = S.camera.matrix_basis
    sh = M @ Vector(((-spread if side == "L" else spread), -down, 0.5))
    P = Vector(P)
    z = (sh - P).normalized()
    x = M.to_3x3() @ Vector((1, 0, 0)); x = (x - z * x.dot(z)).normalized()
    y = z.cross(x)
    h = D["pov"][side]; show(h, True)
    h.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion(); h.location = P


# =============================================================================== build
def build(S):
    global D
    D = S.data
    D.update(lights={}, wr_bump=[], skym=None)
    sun, area = lighting("night")
    area.data.energy = 0.0
    D["sun"] = sun
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    world_sky()
    bpy.context.scene.camera.data.clip_start = 0.05
    D["T"] = times(S)
    D["ground_m"] = uniq(SNOW, 0.85)
    build_lr(); build_yard(); build_arrival()
    build_cast(); build_props(); build_pov()
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    bloom()
    build_timelines()
    D["shots"] = make_shots(S)
    print(f"[air-mattress] objects: {len(bpy.data.objects)}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}  shots: {len(D['shots'])}", flush=True)


def words(S, b):
    return [x["s"] for x in next(sc for sc in S.scenes if sc["beat"] == b)["words"]]


def times(S):
    T = {sc["beat"]: words(S, sc["beat"]) for sc in S.scenes}
    for i in range(1, 6): T[f"r{i}"] = T[f"refrain{i}"]
    T["span"] = {sc["beat"]: (sc["start"], sc["end"]) for sc in S.scenes}
    return T


# ------------------------------------------------------------------------------- LR: the living room / sleepover room
def snowy_pine(x, y, s, P, snow=True):
    P.append(cyl(0.45 * s, 2.0 * s, (x, y, 1.0 * s), "#5A3A22", 8, 0.0))
    for r, z in ((2.8, 3.0), (2.1, 5.0), (1.3, 6.8)):
        P.append(cone(r * s, 0.0, 2.6 * s, (x, y, z * s), "#24503A", 10))
        if snow: P.append(cone(r * s * 0.72, 0.0, 0.9 * s, (x, y, (z + 0.75) * s), SNOW, 10))


def bed(xc, duvet, duvet2, name):
    """Real bed, headboard on the back wall (y 9.8), foot at y 1.8. Mattress top z 2.5. Returns pillow-stack top."""
    x0, x1 = xc - 2.2, xc + 2.2
    P = [bx(x0, x1, 1.8, 9.6, 0.5, 1.5, "#B9874F", 0.08),                                    # frame
         bx(x0 - 0.15, x1 + 0.15, 9.4, 9.85, 0.0, 5.0, "#A8743F", 0.15),                     # headboard
         bx(x0 - 0.1, x1 + 0.1, 1.65, 2.0, 0.0, 2.2, "#A8743F", 0.1)]                        # low foot rail
    for x in (x0 + 0.2, x1 - 0.2):
        P.append(bx(x - 0.2, x + 0.2, 1.8, 2.2, 0, 0.6, "#8A5A34"))
    P.append(bx(x0 + 0.05, x1 - 0.05, 2.0, 9.4, 1.5, 2.5, "#F6F1E8", 0.25))                 # mattress + sheet
    join(P, name + "_bed")
    # thick duvet + folded top edge
    join([bx(x0 - 0.1, x1 + 0.1, 1.9, 7.0, 2.3, 3.45, duvet, 0.45), bx(x0 - 0.05, x1 + 0.05, 6.5, 7.35, 3.0, 3.75, duvet2, 0.3)],
         name + "_duvet")
    # three pillows, propped
    join([box((3.7, 1.2, 1.0), (xc, 9.0, 3.0), "#FFFFFF", 0.4, rot=(math.radians(-20), 0, 0)),
          box((3.5, 1.1, 0.95), (xc, 8.9, 3.85), "#F4F0FA", 0.4, rot=(math.radians(-32), 0, 0)),
          box((3.3, 1.0, 0.9), (xc, 8.85, 4.65), "#FFFFFF", 0.4, rot=(math.radians(-45), 0, 0))], name + "_pillows")


def build_lr():
    WALL, WAIN, TRIM = "#E7D3B2", "#3F6B58", "#FFFFFF"
    floor((28.4, 34.4), (0, -7.0, 0.02), planks("#B98A55", "#A8794A"))
    bx(-7.5, 7.5, -11.0, 1.4, 0.02, 0.07, "#B5473A", 0.02, name="rug")
    bx(-7.0, 7.0, -10.5, 0.9, 0.07, 0.08, "#C95B4A", 0.0, name="rug_in")
    floor((300, 300), (0, 0, -0.03), D["ground_m"])
    wall_x(10.0, -14.2, 14.2, 15.0, [(-3.2, 3.2, 3.0, 9.6), (-11.6, -8.4, 0.0, 8.2)], WALL, "wall_back")
    wall_y(-14.0, -24.2, 10.2, 15.0, [(-7.0, -1.0, 2.2, 8.6)], WALL, "wall_left")
    bx(13.8, 14.2, -24.2, 10.2, 0, 15, WALL, name="wall_right")
    bx(-14.2, 14.2, -24.4, -24.0, 0, 15, WALL, name="wall_front")
    bx(-14.4, 14.4, -24.4, 10.4, 15.0, 15.3, "#FFF6E6", name="ceil")
    P = [bx(-13.8, 13.8, 9.62, 9.8, 0, 2.6, WAIN), bx(-13.8, -13.62, -24, 9.8, 0, 2.6, WAIN), bx(13.62, 13.8, -24, 9.8, 0, 2.6, WAIN),
         bx(-13.8, 13.8, -23.8, -23.62, 0, 2.6, WAIN),
         bx(-13.8, 13.8, 9.56, 9.8, 2.6, 2.8, TRIM), bx(-13.8, -13.56, -24, 9.8, 2.6, 2.8, TRIM), bx(13.56, 13.8, -24, 9.8, 2.6, 2.8, TRIM)]
    join(P, "l_wainscot")
    frame_x(-3.2, 3.2, 3.0, 9.6, 10.0, TRIM, cross=True, name="l_winframe")
    bx(-3.5, 3.5, 9.3, 9.85, 2.75, 3.0, TRIM, 0.03, name="l_sill")
    frame_x(-11.6, -8.4, 0.0, 8.2, 10.0, TRIM, name="l_doorframe")
    # left window frame (on the x = -14 wall)
    P = [bx(-14.3, -13.7, -7.3, -1.0 + 0.3, 1.9, 2.2, TRIM), bx(-14.3, -13.7, -7.3, -0.7, 8.6, 8.9, TRIM),
         bx(-14.3, -13.7, -7.3, -7.0, 2.2, 8.6, TRIM), bx(-14.3, -13.7, -1.0, -0.7, 2.2, 8.6, TRIM),
         bx(-14.1, -13.9, -4.08, -3.92, 2.2, 8.6, TRIM)]
    join(P, "l_leftframe")
    # front wall: shelf with toys/books + picture (seen in the POV shots)
    P = [bx(-6.0, 6.0, -23.9, -22.6, 0.0, 3.4, "#8A5A34", 0.06)]
    for i, c in enumerate(("#E8463A", "#3B82F6", "#F2C230", "#22B573", "#F25CA2", "#8E5CF2", "#FF8A3D", "#2EC4D6")):
        P.append(bx(-5.6 + i * 0.7, -5.1 + i * 0.7, -23.6, -22.8, 3.4, 4.6 + 0.3 * (i % 3), c, 0.03))
    P += [bx(1.5, 5.5, -23.9, -23.7, 6.0, 9.0, "#E8C26A", 0.03), bx(1.8, 5.2, -23.75, -23.65, 6.3, 8.7, "#7FB6E8")]
    join(P, "l_front")
    # hallway behind the doorway (warm)
    floor((8.4, 7.4), (-10.0, 13.7, 0.03), planks("#C99A62", "#B9874F"))
    bx(-14.2, -5.8, 17.4, 17.8, 0, 12, "#F3E2C0", name="wall_hback")
    bx(-14.2, -13.8, 10.2, 17.8, 0, 12, "#F3E2C0", name="wall_hl")
    bx(-6.2, -5.8, 10.2, 17.8, 0, 12, "#F3E2C0", name="wall_hr")
    bx(-14.4, -5.6, 10.0, 18.0, 11.8, 12.1, "#FFF6E6", name="h_ceil")
    join([bx(-11.5, -8.5, 17.3, 17.4, 4.0, 7.0, "#E8C26A", 0.03), bx(-11.2, -8.8, 17.25, 17.32, 4.3, 6.7, "#F28B82")], "h_pic")
    addlight("Hall", point_light((-10.0, 14.0, 9.0), "#FFC27A", 700, 1.2))
    # beds + nightstand + star nightlight
    bed(-4.4, "#5B8DEF", "#FFFFFF", "ben")
    bed(4.4, "#F28DB2", "#FFFFFF", "ruby")
    join([bx(-1.8, 1.8, 8.4, 9.8, 0.0, 2.2, "#A8743F", 0.08), bx(-1.6, 1.6, 8.3, 8.4, 0.9, 1.4, "#8A5A34")], "nightstand")
    st = star_mesh(0.55, 0.24, 0.28, mat("#FFD86A", 0.3, emit=5.0), "nightlight", 5)
    st.location = (1.0, 9.1, 3.0)
    cyl(0.3, 0.3, (1.0, 9.1, 2.35), "#F2E6C9", 16, 0.03)
    addlight("Lnl", point_light((1.0, 8.0, 3.2), "#FFC870", 160, 0.4))
    # cookies-free nightstand clutter: a book
    bx(-1.2, -0.2, 8.6, 9.4, 2.2, 2.45, "#3B82F6", 0.03)
    # clock above Ben's headboard (tick marks only)
    D["clock"] = WallClock((-4.4, 9.62, 7.4), r=1.15)
    # string lights round the back window
    join([light_strand((-3.6, 9.5, 9.95), (3.6, 9.5, 9.95), 14, 0.5, r=0.15, emit=3.5),
          light_strand((-3.6, 9.5, 9.95), (-3.6, 9.5, 3.2), 9, 0.15, r=0.15, emit=3.5),
          light_strand((3.6, 9.5, 9.95), (3.6, 9.5, 3.2), 9, 0.15, r=0.15, emit=3.5)], "winlights")
    # Christmas tree (back-right corner) + lights + star + presents
    TX, TY = 10.4, 6.6
    P = [cyl(0.4, 1.6, (TX, TY, 0.8), "#5A3A22", 8, 0.0), cyl(2.7, 0.12, (TX, TY, 0.1), "#B3141F", 24, 0.02)]
    for r, z, h in ((3.0, 2.6, 3.2), (2.4, 4.6, 2.9), (1.8, 6.4, 2.6), (1.1, 8.0, 2.0)):
        P.append(cone(r, 0.0, h, (TX, TY, z), "#1F5E3A", 14))
    rs = random.Random(11)
    for i in range(18):
        z = rs.uniform(1.6, 8.0); rr = 3.0 * (1 - (z - 1.0) / 8.6) * 0.92
        a = rs.uniform(math.pi * 0.55, math.pi * 1.6)
        P.append(ball(0.26, (TX + rr * math.cos(a), TY + rr * math.sin(a), z), ("#D8262A", "#E8B640", "#3B82F6", "#F2F2F2")[i % 4]))
    D["xtree"] = [join(P, "xtree")]
    bulbs = []
    for i in range(34):
        z = 1.5 + i * 0.2; rr = 3.0 * (1 - (z - 1.0) / 8.6) * 0.97
        a = i * 1.1 + math.pi
        bulbs.append(ball(0.12, (TX + rr * math.cos(a), TY + rr * math.sin(a), z),
                          mat(("#FFD34A", "#FF6B6B", "#6BD1FF", "#9BE36B")[i % 4], 0.3, emit=4.5)))
    D["xtree"].append(join(bulbs, "treelights"))
    s5 = star_mesh(0.7, 0.3, 0.2, mat("#FFD34A", 0.3, emit=6.0), "treestar", 5); s5.location = (TX, TY, 9.65)
    D["xtree"].append(s5)
    P = []
    for (dx, dy, sz, c, rib) in ((-2.6, -2.2, 1.2, "#3B82F6", "#FFFFFF"), (1.4, -2.8, 1.0, "#F2C230", "#D8262A"), (-0.6, -3.2, 0.9, "#F25CA2", "#FFFFFF")):
        P += [box((sz, sz, sz * 0.8), (TX + dx, TY + dy, sz * 0.4 + 0.05), c, 0.05),
              box((sz + 0.04, 0.18, sz * 0.8 + 0.04), (TX + dx, TY + dy, sz * 0.4 + 0.05), rib, 0.0),
              box((0.18, sz + 0.04, sz * 0.8 + 0.04), (TX + dx, TY + dy, sz * 0.4 + 0.05), rib, 0.0)]
    D["xtree"].append(join(P, "presents"))
    addlight("Ltree", point_light((TX - 2.0, TY - 3.5, 5.0), "#FFB060", 900, 1.6))
    # ceiling lamp (on Christmas Eve / day)
    cyl(0.05, 1.0, (0, -6.0, 14.5), "#222222", 6, 0.0)
    cone(1.1, 0.35, 0.8, (0, -6.0, 13.7), "#E0A526")
    D["bulb"] = ball(0.32, (0, -6.0, 13.3), uniq("#FFE7A0", 0.3, emit=5.0))
    # outside the back window: snowy yard, pines, a house across, stars, moon
    P = []
    for (x, y, s) in ((-9, 26, 1.3), (8, 28, 1.5), (-16, 34, 1.2), (14, 36, 1.3), (2, 44, 1.4)):
        snowy_pine(x, y, s, P)
    P += [box((16, 10, 9), (-4, 52, 4.5), "#8A96B8", 0.05), gable(-4, 52, 17.2, 11.6, 8.7, 3.6, SNOW)]
    P += [bx(-60, 60, 18.5, 19.0, 0, 3.0, "#B98A5A")] + [bx(x - 0.3, x + 0.3, 18.4, 18.5, 0, 3.6, "#C99A62") for x in range(-40, 41, 2)]
    join(P, "out_back")
    join([box((2.4, 0.3, 2.0), (x, 46.9, 4.6), mat("#FFE3A0", 0.3, emit=2.0), 0.03) for x in (-8, 0)], "out_backwins")
    rs = random.Random(4)
    stars = [ball(rs.uniform(0.12, 0.24), (rs.uniform(-26, 26), 70, rs.uniform(9, 42)), mat("#FFF6D8", 0.3, emit=6.0)) for _ in range(36)]
    D["stars"] = join(stars, "stars")
    D["moon"] = ball(2.6, (0, 72, 20), mat("#FFF4D6", 0.4, emit=3.5), name="moon")
    addlight("Lout", area_light((0, 14, 16), (0, 24, 0), 2600, 16, "#C9D6FF"))
    addlight("Lout", point_light((2.0, 17.0, 6.5), "#E8ECFF", 450, 1.0))
    # outside the left window: sidewalk, houses
    P = [bx(-31, -25, -60, 40, 0, 0.1, "#C9CCD2"), bx(-60, -33, -60, 40, 0, 0.08, "#9AA2B0")]
    P += [box((10, 14, 9), (-44, -6, 4.5), "#F2B8A0", 0.05), gable(-44, -6, 11.6, 15.2, 8.7, 3.2, SNOW)]
    for (x, y, s) in ((-21, -14, 1.1), (-22, 6, 1.0)):
        snowy_pine(x, y, s, P, snow=False)
    D["leftout"] = join(P, "out_left")
    addlight("Lleft", area_light((-24, -3, 16), (-26, -3, 0), 3000, 20, "#F2F4FF"))
    # light groups
    addlight("Lceil", area_light((0, -6, 14.6), (0, -2, 0), 2800, 14, "#FFE2C0"))
    addlight("Lceil", point_light((0, -6.0, 12.8), "#FFC27A", 400, 0.8))
    addlight("Lmoon", area_light((0, 18, 11), (0, -4, 2), 2600, 10, "#8FA8FF"))
    addlight("Lfill", area_light((0, -21, 12), (0, 0, 3), 1700, 18, "#AFC0FF"))
    addlight("Lday", area_light((-22, -4, 8), (-6, -4, 3), 3500, 10, "#FFF6E8"))
    addlight("Lday", area_light((0, -20, 13), (0, 0, 2), 1800, 18, "#FFF4E8"))
    addlight("Ldawn", area_light((0, 20, 7), (0, -4, 3), 3600, 10, "#FFC890"))
    addlight("Ldawn", area_light((0, -21, 12), (0, 0, 3), 1500, 18, "#D8C8FF"))


# ------------------------------------------------------------------------------- OUT: backyard (summer / December)
def leafy_tree(x, y, s, P):
    P.append(cyl(0.5 * s, 3.0 * s, (x, y, 1.5 * s), "#6B4A2E", 8, 0.0))
    for (dx, dy, dz, r) in ((0, 0, 4.2, 2.3), (-1.2, 0.3, 3.6, 1.6), (1.2, -0.2, 3.7, 1.7), (0.2, 0.4, 5.6, 1.6)):
        P.append(ball(r * s, (x + dx * s, y + dy * s, dz * s), "#4FA04A", sz=0.9))


def build_yard():
    X = OX
    floor((360, 260), (360, 0, -0.03), D["ground_m"])
    P = [bx(X - 40, X + 40, 14.0, 14.4, 0, 3.0, "#C99A62", 0.03)] + [bx(x - 0.35, x + 0.35, 13.9, 14.0, 0, 3.6, "#D7AE76", 0.03)
                                                                    for x in np.arange(X - 40, X + 40.1, 1.6)]
    join(P, "fence")
    D["fence_snow"] = join([bx(X - 40, X + 40, 13.8, 14.6, 3.0, 3.3, SNOW, 0.1)] +
                           [ball(0.42, (x, 13.95, 3.65), SNOW, sz=0.55) for x in np.arange(X - 40, X + 40.1, 1.6)], "fence_snow")
    join([bx(X - 60, X + 60, 16.0, 19.0, 0, 0.1, "#C9CCD2"), bx(X - 60, X + 60, 19.0, 28.0, 0, 0.06, "#4A4E58")], "y_street")
    P = []
    for i, (x, c) in enumerate(((-30, "#F28B82"), (-15, "#FFE08A"), (0, "#8EC5FF"), (15, "#D7B5FF"), (30, "#B7E4A0"))):
        P += [box((12, 9, 9.5), (X + x, 34.5, 4.75), c, 0.05), gable(X + x, 34.5, 13.0, 10.4, 9.3, 3.4, "#C0463A")]
        P += [box((2.4, 0.3, 2.2), (X + x + sx * 3.2, 29.9, 5.2), "#FFF4C8", 0.03) for sx in (-1, 1)]
    join(P, "y_houses")
    D["y_roofsnow"] = join([gable(X + x, 34.5, 13.2, 10.6, 9.55, 3.4, SNOW) for x in (-30, -15, 0, 15, 30)], "y_roofsnow")
    P = []
    for (x, y, s) in ((-26, 6, 1.2), (24, 9, 1.3), (-34, -6, 1.1), (36, -2, 1.2)):
        leafy_tree(X + x, y, s, P)
    D["trees_sum"] = join(P, "trees_sum")
    P = []
    for (x, y, s) in ((-26, 6, 1.1), (24, 9, 1.2), (-34, -6, 1.0), (36, -2, 1.1)):
        snowy_pine(X + x, y, s, P)
    D["trees_win"] = join(P, "trees_win")
    # kiddie pool + giant yellow ring float
    PX, PY = X - 11.0, -1.0
    D["pool"] = join([cyl(3.6, 1.2, (PX, PY, 0.6), "#4AA8F0", 32, 0.05), torus(3.6, 0.45, (PX, PY, 1.2), "#2F86D6", seg=40),
                      cyl(3.35, 0.06, (PX, PY, 1.0), mat("#8FE0FF", 0.15), 32, 0.0)], "pool")
    D["pool_c"] = Vector((PX, PY, 1.0))
    fp = empty((PX, PY, 1.05), name="float"); D["float"] = fp
    torus(1.9, 0.9, (0, 0, 0), mat("#FFD21F", 0.25), parent=fp, seg=40, mseg=16)
    cyl(0.16, 0.5, (1.9, -0.75, 0.55), "#FFFFFF", 10, 0.02, parent=fp, name="float_valve")
    # bouncy castle (pivot body scales on z when it inflates; towers pop separately)
    CXc, CYc = X + 6.0, 4.0
    D["castle_c"] = Vector((CXc, CYc, 0))
    root = empty((CXc, CYc, 0), name="castle"); body = empty((0, 0, 0), root, "castle_body")
    RED, YEL = "#E0302A", "#FFC928"
    box((10, 8, 1.3), (0, 0, 0.65), RED, 0.45, parent=body)
    box((10, 0.9, 3.6), (0, 3.6, 2.6), YEL, 0.4, parent=body)
    for sx in (-1, 1):
        box((0.9, 8, 3.0), (sx * 4.55, 0, 2.3), YEL, 0.4, parent=body)
    box((10, 0.9, 1.6), (0, -3.6, 1.8), RED, 0.4, parent=body)
    for i in range(5):
        box((1.2, 0.95, 0.7), (-4 + i * 2, 3.6, 4.6), RED if i % 2 else YEL, 0.25, parent=body)
    cyl(0.32, 0.9, (-5.2, -4.2, 0.6), YEL, 12, 0.05, rot=(math.pi / 2, 0, 0), parent=body, name="castle_valve")
    D["castle"], D["castle_body"] = root, body
    D["towers"] = []
    for (sx, sy) in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        tp = empty((sx * 4.6, sy * 3.6, 0.0), root, "tower")
        cyl(1.0, 5.6, (0, 0, 2.8), RED, 20, 0.2, parent=tp)
        cone(1.25, 0.0, 1.8, (0, 0, 6.5), YEL, 20, parent=tp)
        ball(0.3, (0, 0, 7.5), YEL, parent=tp)
        D["towers"].append(tp)
    caps = [ball(1.15, (sx * 4.6, sy * 3.6, 6.2), SNOW, sz=0.35) for sx in (-1, 1) for sy in (-1, 1)]
    caps += [box((10.2, 1.1, 0.35), (0, 3.6, 5.05), SNOW, 0.15), box((1.1, 8.2, 0.3), (-4.55, 0, 3.9), SNOW, 0.12),
             box((1.1, 8.2, 0.3), (4.55, 0, 3.9), SNOW, 0.12), box((8.0, 6.0, 0.25), (-0.5, 0, 1.38), SNOW, 0.1)]
    D["castle_snow"] = join(caps, "castle_snow"); D["castle_snow"].parent = body
    D["snowpuffs"] = [ball(0.35, (0, 0, -80), SNOW, name=f"spuff{i}") for i in range(8)]
    addlight("Y", area_light((X - 10, -24, 22), (X, 4, 0), 9000, 40, "#FFF4E2"))


# ------------------------------------------------------------------------------- front door (arrival, snowy evening)
def wreath(loc, face=-1, name="wreath", s=1.0):
    p = empty(loc, name=name)
    rx = math.pi / 2
    torus(0.95 * s, 0.32 * s, (0, 0, 0), "#2F6B3A", rot=(rx, 0, 0), parent=p, seg=24, mseg=8)
    for i in range(10):
        a = i * 0.628 + 0.3
        ball(0.11 * s, (math.cos(a) * 0.98 * s, face * 0.3 * s, math.sin(a) * 0.98 * s), "#E21B2B", parent=p)
    for sx in (-1, 1):
        box((0.6 * s, 0.12, 0.36 * s), (sx * 0.32 * s, face * 0.35 * s, -0.82 * s), "#D8262A", 0.08, rot=(0, sx * 0.35, 0), parent=p)
    return p


def build_arrival():
    X = AX
    wall_x(6.0, X - 18, X + 18, 11.0, [(X - 1.6, X + 1.6, 0.0, 7.4)], "#BCCDE0", "wall_arr")
    join([gable(X, 11.0, 38.0, 11.0, 11.0, 4.5, SNOW), bx(X - 18, X - 4.2, 6.0, 16.0, 0, 11.0, "#BCCDE0"),
          bx(X + 4.2, X + 18, 6.0, 16.0, 0, 11.0, "#BCCDE0"), bx(X - 4.2, X + 4.2, 12.0, 16.0, 0, 11.0, "#BCCDE0"),
          bx(X - 4.2, X + 4.2, 6.0, 12.0, 9.0, 11.0, "#FFF6E6")], "arr_house")
    frame_x(X - 1.6, X + 1.6, 0.0, 7.4, 6.0, "#FFFFFF", name="arr_doorframe")
    dp = empty((X + 1.6, 6.1, 0), name="arr_door"); dp.rotation_euler = (0, 0, math.radians(100))
    bx(-3.2, 0, -0.12, 0.12, 0, 7.4, "#8E2B2B", 0.04).parent = dp
    w = wreath((0, 0, 0), -1, "arr_wreath", 0.9); w.parent = dp; w.location = (-1.6, -0.3, 5.0)
    # warm interior glimpse
    join([bx(X - 4, X + 4, 6.2, 12, 0, 0.1, "#B9874F"), bx(X - 4, X + 4, 11.8, 12.0, 0, 9, "#F3E2C0"),
          bx(X - 4.2, X - 4.0, 6.2, 12, 0, 9, "#F3E2C0"), bx(X + 4.0, X + 4.2, 6.2, 12, 0, 9, "#F3E2C0")], "arr_inside")
    addlight("A", point_light((X, 9.0, 6.0), "#FFC27A", 900, 1.0))
    P = [bx(X - 3.0, X + 3.0, 2.5, 6.0, 0, 0.45, "#B9B2A6", 0.04), bx(X - 1.4, X + 1.4, -30, 2.5, 0, 0.08, "#C9CCD2")]
    for x in (X - 7.0, X + 7.0):
        P += [box((2.4, 0.3, 2.6), (x, 5.75, 5.2), mat("#FFE3A0", 0.3, emit=1.8), 0.03), bx(x - 1.5, x + 1.5, 5.6, 5.9, 3.7, 3.9, "#FFFFFF")]
    for x in (X - 5.0, X + 5.0, X - 10.0, X + 10.0):
        P += [ball(1.2, (x, 3.6, 0.8), "#3F7A44", sx=1.2, sz=0.8), ball(1.05, (x, 3.6, 1.25), SNOW, sx=1.15, sz=0.45)]
    for (x, y, s) in ((X - 16, -6, 1.2), (X + 17, -4, 1.3), (X - 24, 8, 1.1), (X + 26, 10, 1.2)):
        snowy_pine(x, y, s, P)
    join(P, "arr_props")
    join([box((0.45, 0.4, 0.7), (x, 5.6, 6.2), mat("#FFE6B0", 0.3, emit=4.0), 0.06) for x in (X - 2.6, X + 2.6)], "arr_lamps")
    addlight("A", point_light((X, 3.0, 7.5), "#FFC98A", 600, 1.0))
    addlight("A", area_light((X, -16, 14), (X, 0, 2), 2600, 20, "#9FB2FF"))


# ------------------------------------------------------------------------------- cast + props
def build_cast():
    toby = Toby(); jay = Jay(); dj = Dancer()
    mom = Blox("mom", skin="tan", shirt="#2E8B87", pants="#2F4A7A", shoes="#F2E6D8", arms="#2E8B87",
               hair=("bun", "#5A3A22"), extras=[("hands",), ("stripe", "#F2E6D8")], face="happy")
    ben = Blox("ben", skin="light", shirt="#6FA3F0", pants="#6FA3F0", shoes="#FFFFFF", arms="#6FA3F0",
               hair=("short", "#2A1A10"), extras=[("hands",), ("plaid", "#3F6FC4")], face="happy")
    ruby = Blox("ruby", skin="dark", shirt="#F48FB8", pants="#F48FB8", shoes="#FFFFFF", arms="#F48FB8",
                hair=("ponytail", "#D9A441"), extras=[("hands",), ("stripe", "#FFFFFF")], face="happy")
    D.update(toby=toby, jay=jay, dj=dj, mom=mom, ben=ben, ruby=ruby)
    D["cast"] = [toby, jay, dj.c, mom, ben, ruby]
    D["defface"] = {c.name: c.head.data.materials[0].name.split("_")[1] for c in D["cast"]}
    D["djglasses"] = [o for o in dj.c.headpiv.children if o.type == 'MESH' and o.data.materials and o.data.materials[0] is mat("#111111")]
    # Jay's winter hat (over the cap) + backpacks for the cousins
    hp = jay.headpiv
    D["jayhat"] = join([box((1.6, 1.55, 0.75), (0, 0.02, 1.55), "#2E6FD8", 0.25), box((1.62, 1.57, 0.25), (0, 0.02, 1.25), "#FFFFFF", 0.1),
                        ball(0.28, (0, 0.02, 2.05), "#FFFFFF")], "jayhat")
    D["jayhat"].parent = hp
    D["packs"] = []
    for c, col in ((ben, "#2E8A4E"), (ruby, "#8E5CF2")):
        o = box((1.7, 0.7, 1.8), (0, 0.85, 1.0), col, 0.2, parent=c.hip, name=c.name + "_pack"); D["packs"].append(o)


def build_props():
    # mattress tiers + hose + valve + hole
    D["qm"] = quilt_mat("quilt")
    D["tiers"] = [RoundBox("mtier0", D["qm"], (22, 26, 3))] + [RoundBox(f"mtier{i}", D["qm"], (14, 14, 3)) for i in range(1, 4)]
    D["hose"] = [cyl(1, 1, (0, 0, -80), "#7FA6D8", 12, 0.0, name=f"hose{i}") for i in range(3)]
    D["nozzle"] = join([cyl(0.2, 0.42, (0, 0, 0), "#FFFFFF", 14, 0.03), cyl(0.24, 0.1, (0, 0, -0.2), "#3B6FC4", 14, 0.02)], "nozzle")
    D["nozzle"].rotation_mode = 'QUATERNION'
    D["valve"] = join([cyl(0.36, 0.22, (0, 0, 0.11), "#FFFFFF", 16, 0.04), cyl(0.2, 0.3, (0, 0, 0.3), "#E8EEF8", 12, 0.02)], "valve")
    D["pulse"] = ball(0.28, (0, 0, -80), "#9CC0EE", name="pulse")
    D["puffs"] = [ball(0.3, (0, 0, -80), mat("#FFFFFF", 0.6, emit=0.4), name=f"puff{i}") for i in range(6)]
    hp_ = empty((0, 0, -80), name="hole"); hp_.rotation_mode = 'QUATERNION'
    ball(0.26, (0, 0, 0), "#0E1426", sx=1.3, sz=0.03, parent=hp_)
    torus(0.3, 0.05, (0, 0, 0.01), "#2F5DAE", rot=(0, 0, 0), parent=hp_, seg=20, mseg=6).scale = (1.3, 1.0, 0.5)
    D["hole"] = hp_
    D["hole"].rotation_mode = 'QUATERNION'
    tp = empty((0, 0, -80), name="tape"); tp.rotation_mode = 'QUATERNION'
    tap = empty((0, 0, 0), tp, "tape_hinge")
    join([box((0.75, 0.55, 0.03), (0.37, 0, 0.0), "#E6E2D6", 0.01), box((0.06, 0.55, 0.04), (0.6, 0, 0.0), "#C8C2B2", 0.0)], "tape_mesh").parent = tap
    D["tape"], D["tape_hinge"] = tp, tap
    D["wisp"] = [ball(0.16, (0, 0, -80), mat("#EEF6FF", 0.5, emit=0.6), sx=1.0, sy=1.0, sz=1.0, name=f"wisp{i}") for i in range(6)]
    D["zs"] = [text3d("Z", (0, 0, -80), 1.0, mat("#DDE8FF", 0.3, emit=1.2), 0.08, rot=(0, 0, 0), name=f"z{i}") for i in range(2)]
    # pillows / blankets
    D["pil"] = {k: box((2.6, 1.5, 0.45), (0, 0, -80), c, 0.22, name="pil_" + k) for k, c in
                (("toby", "#FFFFFF"), ("ben", "#E8F0FF"), ("ruby", "#FFE8F2"), ("dj", "#9B6CF2"))}
    for o in D["pil"].values(): o.rotation_mode = 'XYZ'
    D["tblanket"] = box((4.6, 3.8, 0.4), (0, 0, -80), "#F2C230", 0.18, name="tblanket")
    D["bigblanket"] = RoundBox("bigblanket", quilt_mat("bbq", "#F4C542", "#D9912A", 0.8), (16, 8, 3))
    # plush bear
    bp = empty((0, 0, -80), name="bear")
    ball(0.5, (0, 0, 0), "#B07A48", sz=1.15, parent=bp); ball(0.42, (0, 0, 0.75), "#B07A48", parent=bp)
    for sx in (-1, 1): ball(0.16, (sx * 0.3, 0, 1.12), "#8A5A34", parent=bp)
    ball(0.16, (0, -0.36, 0.7), "#E8C9A0", parent=bp)
    for sx in (-1, 1): ball(0.05, (sx * 0.15, -0.38, 0.86), "#1E1A1A", parent=bp)
    D["bear"] = bp
    # cookies
    cp = empty((0, 0, -80), name="cookies")
    cyl(0.75, 0.08, (0, 0, 0), "#FFFFFF", 24, 0.02, parent=cp)
    for i, (x, y) in enumerate(((-0.3, -0.1), (0.25, 0.15), (0.0, 0.3), (0.2, -0.3))):
        cyl(0.28, 0.08, (x, y, 0.09 + 0.02 * i), "#C88A44", 16, 0.02, parent=cp)
    D["cookies"] = cp
    D["crumb"] = box((0.12, 0.05, 0.1), (0, 0, -80), "#B07A3A", 0.02, name="crumb")
    # Mom's plain camera (no logo) + flash
    mc = empty((0, 0, -80), name="momcam")
    box((1.0, 0.5, 0.7), (0, 0, 0), "#3A3E48", 0.08, parent=mc)
    cyl(0.26, 0.35, (0.1, -0.35, 0), "#20232A", 16, 0.02, rot=(math.pi / 2, 0, 0), parent=mc)
    D["flash"] = box((0.24, 0.06, 0.14), (-0.3, -0.27, 0.22), mat("#FFFFFF", 0.3, emit=0.0).copy(), 0.0, parent=mc, name="flash")
    D["momcam"] = mc
    D["flashlight"] = point_light((0, 0, -80), "#FFFFFF", 0, 0.3)
    # balloons
    D["dumbbell"] = join([ball(0.75, (0, 0, 0), mat("#E8262A", 0.18), sz=1.15), cone(0.14, 0.04, 0.22, (0, 0, -0.9), "#C81E24", 8)], "dumbbell")
    D["povballoon"] = join([ball(1.0, (0, 0, 0), mat("#3BA0FF", 0.18), sz=1.12), cone(0.16, 0.06, 0.3, (0, 0, -1.2), "#2A86E0", 10)], "povballoon")
    D["povballoon"].rotation_mode = 'QUATERNION'
    rs = random.Random(8); P = []
    cols = ("#E8262A", "#3BA0FF", "#FFD21F", "#2EC46A", "#F25CA2", "#8E5CF2", "#FF8A3D", "#FFFFFF")
    for i in range(170):
        x = rs.uniform(-13.2, 2.5); y = rs.uniform(-13.0, -0.5); z = rs.uniform(0.6, 14.3)
        hx, hy = -6.0, -6.4
        if (x - hx) ** 2 + (y - hy) ** 2 < 2.3 ** 2 and z > 3.2: continue
        if y < hy - 0.5 and abs(x - hx) < 1.9 and z > 4.0: continue
        P.append(ball(rs.uniform(0.85, 1.15), (x, y, z), mat(cols[i % len(cols)], 0.2), sz=1.12))
    for i, (x, z) in enumerate(((-8.6, 1.0), (-6.6, 0.9), (-4.6, 1.1), (-3.0, 1.0), (-8.0, 3.0), (-6.0, 2.9), (-4.0, 3.1), (-7.4, 4.9), (-4.6, 4.8))):
        P.append(ball(1.05, (x, -8.6 - 0.3 * (i % 2), z), mat(cols[(i * 3) % len(cols)], 0.2), sz=1.12))
    D["balloons"] = join(P, "balloons")
    for o in (D["dumbbell"], D["povballoon"], D["balloons"]): o.hide_render = True


# =============================================================================== moods / key light
MOODS = {
    # sun E, sun col, sun rot, bg col, bg str, sky low, sky top, light groups, key power, key col
    "night": (0.5, "#9DB4FF", (60, 0, 160), "#2A3A78", 0.55, "#5470C8", "#1E3484",
              {"Lmoon": 1.2, "Lfill": 1.5, "Ltree": 0.9, "Lnl": 1.0, "Hall": 0.8, "Lout": 1.0, "Lleft": 0.4}, 100, "#DCE4FF"),
    "eve": (0.4, "#9DB4FF", (60, 0, 160), "#2A3A78", 0.4, "#5470C8", "#1E3484",
            {"Lceil": 0.8, "Lmoon": 0.5, "Ltree": 1.2, "Lnl": 1.0, "Hall": 1.0, "Lout": 1.0, "Lfill": 0.3}, 120, "#FFE8CC"),
    "dawn": (1.6, "#FFD2A0", (75, 0, 175), "#B8A8D8", 0.55, "#FFC6A8", "#8AA8E8",
             {"Ldawn": 1.0, "Ltree": 0.7, "Lnl": 0.6, "Hall": 0.6, "Lout": 1.0, "Lleft": 0.6}, 115, "#FFF0E6"),
    "day": (1.6, "#FFF0DC", (55, 0, 25), "#C9D6EA", 0.5, "#DCEBFF", "#7FA8E0",
            {"Lday": 0.7, "Lceil": 0.5, "Ltree": 0.4, "Lleft": 0.35, "Lout": 1.0}, 120, "#FFF4E8"),
    "summer": (1.8, "#FFF0DC", (55, 0, 25), "#C9D6EA", 0.5, "#DCEFFF", "#6FA8EE",
               {"Lday": 0.8, "Lceil": 0.6, "Lleft": 0.4, "Lout": 1.0}, 125, "#FFF4E8"),
    "sum": (3.4, "#FFF0D8", (55, 0, 30), "#C9D6EA", 0.75, "#CFE6FF", "#5C9AEA", {"Y": 1.0}, 130, "#FFF6EC"),
    "snow": (1.7, "#F2F4FF", (50, 0, 30), "#B9C8E2", 0.55, "#D6E2F4", "#6F98D8", {"Y": 0.7}, 120, "#FFFFFF"),
    "snoweve": (1.0, "#AFC2FF", (40, 0, 200), "#3A4C90", 0.7, "#7F96DC", "#2E48A0", {"A": 1.6}, 140, "#FFE6CC"),
}


def setmood(key): D["mood"] = key


def apply_mood():
    E, sc, sr, bg, bgs, low, top, groups, kp, kc = MOODS[D["mood"]]
    s = D["sun"]; s.data.energy = E; s.data.color = srgb(sc)
    s.rotation_euler = tuple(math.radians(a) for a in sr)
    D["bg"].inputs[0].default_value = (*srgb(bg), 1); D["bg"].inputs[1].default_value = bgs
    a, b = D["skym"]
    a.default_value = (*srgb(low), 1); b.default_value = (*srgb(top), 1)
    for k, lst in D["lights"].items():
        for (l, e) in lst:
            l.data.energy = e * groups.get(k, 0.0)
    D["keyp"] = D.get("keyp_override") or kp
    D["key"].data.color = srgb(kc)
    night = D["mood"] in ("night", "eve")
    D["stars"].hide_render = not (night or D["mood"] == "snoweve")
    set_emit(D["bulb"].data.materials[0], 5.0 if D["mood"] in ("eve", "day", "summer") else 0.3)
    summer = D["mood"] in ("summer", "sum")
    set_col(D["ground_m"], "#6CC24A" if summer else "#E2EAF5")
    for o in D["xtree"]: o.hide_render = summer
    D["trees_sum"].hide_render = not summer; D["trees_win"].hide_render = summer
    D["fence_snow"].hide_render = summer; D["y_roofsnow"].hide_render = summer
    show(D["pool"], summer); show(D["float"], summer and not D.get("float_off"))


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


# =============================================================================== global timelines
def build_timelines():
    T = D["T"]; sp = T["span"]; r1, r3, r4, r5 = T["r1"], T["r3"], T["r4"], T["r5"]
    ev = [(-1.0, FLAT, 0.1)]
    ev += [(x + 0.09, R1STEPS[k + 1], 0.1) for k, x in enumerate(r1)]
    ev += [(T["flat"][0] + 0.05, FLAT, 0.6)]
    ev += [(sp["hourly"][0], FLAT, 0.0), (T["hourly"][3] - 0.04, MID, 0.0)]
    ev += [(sp["eve"][0], PLUMP, 0.0), (sp["floor"][0], FLOORFLAT, 0.0)]
    ev += [(T["habit"][3] + 0.1, shp((6.7, 8.1, -3.2, 0.5), 0.3, 0.8), 0.3)]
    ev += [(x + 0.09, R4STEPS[k], 0.1) for k, x in enumerate(r4)]
    ev += [(x + 0.09, grown(k + 1), 0.1) for k, x in enumerate(r5)]
    T["tailhuff"] = T["loop"][6] + 0.85
    ev += [(T["tailhuff"] + 0.09, grown(6), 0.12)]
    D["mev"] = sorted(ev, key=lambda e: e[0])
    D["huffs"] = [x for k in (1, 2, 3, 4, 5) for x in T[f"r{k}"]] + [T["tailhuff"]]


def mstate(t):
    T = D["T"]; r3 = T["r3"]; sp = T["span"]
    if sp["refrain3"][0] - 0.02 <= t < sp["eve"][0]:
        ks = [i for i in range(5) if t >= r3[i] - 0.02]
        if not ks:                      # frames between the refrain3 cut and the first huff
            return ev_vec(D["mev"], t)
        k = ks[-1]
        return PLUMP * 1.0 if t - r3[k] >= 0.09 else SAGGED
    return ev_vec(D["mev"], t)


def apply_mattress(t):
    ms = D["ms"]
    seed = 1.7
    T_ = tiers(ms)
    for i, rb in enumerate(D["tiers"]):
        if i < len(T_):
            w, d, cy, h, z0 = T_[i]
            sq = 1.0 + D.get("msq", 0.0)
            rb.set(0.0, cy, z0, w, d, h, min(0.9, 0.42 * h + 0.12), ms[16] if i == len(T_) - 1 else 0.0, ms[17] if i == 0 else 0.0, seed + i, sq)
        else:
            rb.o.hide_render = True
    for s in D["wr_bump"]: s.default_value = 0.35 * clamp(ms[17])
    # the taped hole on tier 0 (top surface while it is one tier, front face when it is a tower)
    w, d, cy, h, z0 = T_[0]
    if len(T_) == 1:
        x, y = 0.42 * w / 2, cy - 0.62 * d / 2
        fx, fy = 0.42, -0.62
        z = z0 + h - ms[16] * h * 0.45 * (1 - fx * fx) * (1 - fy * fy) + 0.01
        P, n = Vector((x, y, z)), Vector((0, 0, 1))
    else:
        P, n = Vector((0.42 * w / 2, cy - d / 2 - 0.01, z0 + 0.5 * h)), Vector((0, -1, 0))
    D["hole_p"], D["hole_n"] = P, n
    show_hole = D.get("hole_on", True)
    show(D["hole"], show_hole)
    D["hole"].location = P; D["hole"].rotation_quaternion = n.to_track_quat('Z', 'Y')
    tp = D["tape"]
    tape = D.get("tape_on", True) and show_hole
    show(tp, tape)
    if tape:
        tp.location = P + n * 0.02 + (Vector((-0.3, 0, 0)) if n.z > 0.5 else Vector((-0.3, 0, 0)))
        tp.rotation_quaternion = n.to_track_quat('Z', 'Y')
        flap = D.get("tape_flap", 0.0)
        D["tape_hinge"].rotation_euler = (0, -math.radians(flap), 0)
        drop = D.get("tape_drop")
        if drop is not None and drop > 0:
            tp.location = tp.location + Vector((0.3 * drop, -0.8 * drop, 0.6 * drop - 3.0 * drop * drop))
            tp.location.z = max(0.05, tp.location.z)
            D["tape_hinge"].rotation_euler = (drop * 3.0, -drop * 2.0, 0)
    # air wisp hissing out of the hole
    amt = D.get("wispa", 0.0)
    for i, o in enumerate(D["wisp"]):
        if amt <= 0.01 or not show_hole: o.hide_render = True; continue
        ph = (t * 1.8 + i / len(D["wisp"])) % 1.0
        side = Vector((1, 0, 0)) if n.z > 0.5 else Vector((0, 0, 1))
        q = P + n * (0.25 + 1.8 * ph) + side * (0.35 * math.sin(ph * 5.0 + i)) + Vector((0.2 * ph, -0.25 * ph, 0.0))
        dq = n * 1.8 + side * (0.35 * 5.0 * math.cos(ph * 5.0 + i)) + Vector((0.2, -0.25, 0))
        o.location = q
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = dq.to_track_quat('Z', 'Y')
        s = amt * (0.55 + 0.9 * ph) * (1.0 - ph) * 0.9
        o.scale = (s * 0.45, s * 0.45, s * 2.2)
        o.hide_render = s < 0.05


# =============================================================================== per-frame reset + helpers
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.at(1000 + i * 30, 1000, 0); c.pose(); c.face(D["defface"].get(c.name, "neutral")); show(c.root, True)
        c.head.scale = (1, 1, 1)
    D["jayhat"].hide_render = True
    for o in D["packs"]: o.hide_render = True
    D["tgt"] = None; D["keyp_override"] = None; D["room"] = None
    D["hole_on"] = True; D["tape_on"] = True; D["tape_flap"] = 0.0; D["tape_drop"] = None; D["wispa"] = 0.0; D["msq"] = 0.0
    D["float_off"] = False; D["mattress_on"] = True
    for o in list(D["pil"].values()) + [D["bear"], D["cookies"], D["momcam"], D["dumbbell"]]:
        o.parent = None; o.scale = (1, 1, 1)
    show_pov(False)
    for o in D["hose"] + [D["nozzle"], D["valve"], D["pulse"]] + D["puffs"] + D["zs"]: o.hide_render = True
    show(D["hole"], False)
    for o in D["pil"].values(): o.hide_render = True
    for k in ("tblanket", "crumb", "dumbbell", "povballoon", "balloons"): show(D[k], False)
    D["bigblanket"].o.hide_render = True
    for k in ("bear", "cookies", "momcam"): show(D[k], False)
    for o in D["bear"].children_recursive: o.hide_render = True
    D["flashlight"].data.energy = 0; set_emit(D["flash"].data.materials[0], 0.0)
    D["clock"].set(10.0)
    D["moon"].location = (-6, 72, 16)
    D["leftout"].hide_render = False
    for o in D["snowpuffs"]: o.hide_render = True
    # yard props default
    D["castle_body"].scale = (1, 1, 1); D["castle"].location = D["castle_c"]
    for tp in D["towers"]: tp.scale = (1, 1, 1)
    D["float"].scale = (1, 1, 1); D["float"].location = (D["pool_c"].x, D["pool_c"].y, 1.05)
    D["castle_snow"].hide_render = True


def puff_face(c, on=True, sleep=False):
    if on:
        c.face("sleeppuff" if sleep else "puff"); c.head.scale = (1.17, 1.0, 1.04)
    else:
        c.head.scale = (1, 1, 1)


def is_huff(t, win=0.2):
    """seconds since the latest HUFF if within win, else None."""
    best = None
    for x in D["huffs"]:
        if 0 <= t - x < win: best = t - x
    return best


def hose(N, A, H=None, pulse=None):
    """Hose from nozzle N (mouth) through H (hands) to the valve A on the mattress. pulse = 0..1 air bulge position."""
    N, A = Vector(N), Vector(A)
    pts = [N] + ([Vector(x) for x in H] if isinstance(H, list) else ([Vector(H)] if H is not None else [])) + [A]
    segs = list(zip(pts, pts[1:]))
    for o, (p, q) in zip(D["hose"], segs):
        place_between(o, p, q, 0.13); o.hide_render = False
    nz = D["nozzle"]; nz.hide_render = False; nz.location = N
    d = (pts[1] - N).normalized()
    nz.rotation_quaternion = (-d).to_track_quat('Z', 'Y')
    v = D["valve"]; v.hide_render = False; v.location = A; v.rotation_euler = (0, 0, 0)
    if pulse is not None and 0 <= pulse <= 1:
        L = [(p, q, (q - p).length) for p, q in segs]; tot = sum(l for _, _, l in L); s = pulse * tot
        for p, q, l in L:
            if s <= l:
                D["pulse"].location = p.lerp(q, s / max(1e-4, l)); D["pulse"].hide_render = False; break
            s -= l


def puff_at(t, t0, P, scale=1.0, up=(0, 0, 1)):
    """Small white air puff (balls flying out + shrinking) at P from t0 for 0.3 s."""
    u = (t - t0) / 0.3
    if not (0 <= u < 1): return
    up = Vector(up)
    for i, o in enumerate(D["puffs"]):
        a = i * 1.047 + 0.4
        d = Vector((math.cos(a), math.sin(a), 0.4)) + up * 0.6
        o.location = Vector(P) + d * (0.25 + 1.1 * eout(u)) * scale
        s = scale * (0.7 + 0.9 * u) * (1 - u) * 1.3
        o.scale = (s, s, s); o.hide_render = s < 0.05


def z_float(S, t, P, k=0):
    """A cartoon 'Z' drifting up from a sleeper."""
    o = D["zs"][k]
    ph = (t * 0.7 + 0.5 * k) % 1.0
    o.location = Vector(P) + Vector((0.5 + 0.4 * ph, 0, 0.4 + 1.6 * ph))
    face_cam(o, S, o.location)
    s = 0.7 * (0.5 + ph) * (1 - ph * 0.6)
    o.scale = (s, s, s); o.hide_render = False


def dancer_at(t, x, y, yaw=0, speed=1.0, style=None, z=0.0, amt=1.0):
    dj = D["dj"]; dj.at(x, y, yaw, z); dj.dance(t, style=style, speed=speed, amt=amt)
    return dj.c


def lie(c, head_at, head_dir, face_dir, arms=((8, 4), (8, 4)), legs=(0, 0)):
    c.pose(armL=arms[0], armR=arms[1], legL=legs[0], legR=legs[1])
    c.orient(head_dir, face_dir, head_at)
    return c


REC = 50   # recline of the cousins on their three pillows (deg from horizontal)


def cousin_in_bed(c, xc, t, face="happy", seed=0, sit=0.0, look=(0, 0)):
    """Propped up on three pillows under the duvet, face toward the room. sit 0..1 sits up (laughing/watching)."""
    a = math.radians(lerp(REC, 80, sit))
    hd = Vector((0, math.cos(a), math.sin(a))); fd = Vector((0, -math.sin(a), math.cos(a)))
    br = 0.03 * math.sin(t * 1.6 + seed)
    hz = lerp(4.55, 5.0, sit)
    c.pose(armL=(30 + 6 * sit, 8), armR=(30, 8), legL=lerp(REC - 10, 80, sit), legR=lerp(REC - 10, 80, sit),
           head=(look[0], look[1], 0), bob=br)
    c.orient(hd, fd, (xc, lerp(7.9, 7.4, sit), hz))
    c.face(face)
    return c


def toby_sit(t, x=0.0, y=-0.6, face="neutral", hold=True, puff=None, A=None):
    """Toby sits on the mattress facing -y, both hands on the hose, nozzle at his mouth."""
    c = D["toby"]
    top = mtop(x, y)
    c.sit(x, y, 0, seat=top - 0.125)
    c.idle(t, 1, 0.2, armL=(10, 6), armR=(10, 6), head=(0, 4, 0), legL=86, legR=86)
    c.face(face)
    if puff is not None: puff_face(c, True)
    if hold:
        hp = c.head_pos()
        tgt = hp + Vector((0, -1.75, -2.05))
        aim_arm(c, "L", tgt + Vector((-0.3, 0, 0.08))); aim_arm(c, "R", tgt + Vector((0.3, 0, -0.08)))
        H = (hand_c(c, "L") + hand_c(c, "R")) / 2
        N = c.head_pos(fwd=0.72, up=-0.32)
        if A is None: A = Vector((x - 0.4, y - 3.2, mtop(x - 0.4, y - 3.2)))
        pul = (puff / 0.12) if puff is not None else None
        hose(N, A, H, pul)
        if puff is not None: puff_at(t, t - puff + 0.06, A + Vector((0, 0, 0.3)), 0.9)
    return c


def toby_lie(t, x=0.0, face="sleepy", head_y=None, pillow=True, tilt=8, z_extra=0.0):
    """Toby asleep on his back on top of the mattress, head toward the beds (+y)."""
    c = D["toby"]
    x = x + XS["toby"] * clamp((D["ms"][0] - 13.5) / (20.0 - 13.5))
    hy = (mback() - 1.0) if head_y is None else head_y
    top = mtop(x, hy) + z_extra
    a = math.radians(tilt)
    hz = top + 0.62 + (0.35 if pillow else 0.0)
    br = 0.03 * math.sin(t * 1.8)
    lie(c, (x, hy, hz + br), (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a)), arms=((4, -3), (4, -3)))
    c.face(face)
    if pillow:
        p = D["pil"]["toby"]; p.hide_render = False; p.location = (x, hy + 0.35, top + 0.2); p.rotation_euler = (0, 0, 0)
    return c


def lie_on_top(c, x, t, face="happy", key="ben", seed=0):
    hy = mback() - 1.0
    top = mtop(x, hy)
    a = math.radians(8)
    br = 0.03 * math.sin(t * 1.7 + seed)
    lie(c, (x, hy, top + 0.97 + br), (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a)), arms=((4, -3), (4, -3)))
    c.face(face)
    p = D["pil"][key]; p.hide_render = False; p.location = (x, hy + 0.35, top + 0.2); p.rotation_euler = (0, 0, 0)
    return c


def dancer_lie(t, face="happy"):
    """The Dancer asleep on his back next to Ruby (own purple pillow), eyes closed + smile, neon feet still dancing."""
    c = lie_on_top(D["dj"].c, XS["dj"], t, face, "dj", 4)
    k = math.sin(t * 2 * math.pi * 2.0)
    c.lgL.rotation_euler = (math.radians(-(22 * max(0, k) + 4)), 0, 0); c.lgR.rotation_euler = (math.radians(-(22 * max(0, -k) + 4)), 0, 0)
    for o in D["djglasses"]: o.hide_render = True
    return c


def big_blanket(on=True):
    """One big soft quilt over Ben, Toby and Ruby (chest down), draped to the mattress."""
    rb = D["bigblanket"]
    if not on: rb.o.hide_render = True; return
    hy = mback() - 1.0
    rb.set(0.0, hy - 3.75, mtop(0, hy - 3.75) + 0.02, 17.4, 2.7, 1.25, 0.55)


def lr(t, mood="night", dancer="out", cousins="sleep"):
    setmood(mood); D["room"] = "LR"
    if dancer == "out": dancer_at(t, 2.2, 21.5, -10, speed=0.6, amt=0.8)
    elif dancer == "hall": dancer_at(t, -10.0, 14.0, -10, speed=0.6, amt=0.8)
    elif dancer == "left": dancer_at(t, -24.0, -2.0, 90, speed=0.8)
    if cousins == "sleep":
        cousin_in_bed(D["ben"], -4.4, t, "happy", 0); cousin_in_bed(D["ruby"], 4.4, t, "happy", 2)


def yard(t, mood="sum", dancer=(OX - 6.0, 16.6)):
    setmood(mood); D["room"] = None
    if dancer: dancer_at(t, dancer[0], dancer[1], yaw_to(dancer[0], dancer[1], OX, 0))


# =============================================================================== shots
def make_shots(S):
    T = D["T"]; sp = T["span"]
    shots = []

    def shot(t0, fn): shots.append((t0, fn))

    toby, jay, mom, ben, ruby = D["toby"], D["jay"], D["mom"], D["ben"], D["ruby"]
    h, r1, r2, r3, r4, r5 = T["hook"], T["r1"], T["r2"], T["r3"], T["r4"], T["r5"]

    def cuts(r, beat):
        return [sp[beat][0] - 0.005] + [x - 0.02 for x in r[1:]]

    # ================= HOOK (frame 0 designed first)
    F0P0, F0P1, F0G = Vector((0.5, -10.2, 4.5)), Vector((0.4, -9.6, 4.45)), Vector((0.0, 3.0, 3.55))

    def frame0(S, t, u):
        """Toby deadpan on the flat sad mattress, cheeks round, huffing; cousins snug in real beds behind; hiss from the hole."""
        lr(t, "night")
        ph = (t * 1.25) % 1.0
        c = toby_sit(t, 0.0, -0.6, "neutral", puff=0.05 + 0.02 * ph)
        puff_face(c, True)
        D["tape_flap"] = 18 + 14 * math.sin(t * 30)
        D["wispa"] = 1.0
        C(S, F0P0.lerp(F0P1, u), F0G, 26, 0, 0.0, t)

    shot(0.0, lambda S, t: frame0(S, t, clamp(t / 0.7)))

    def h2(S, t):                                   # CU Ben, snug, smiling asleep, three pillows
        lr(t, "night")
        cam(S, t, h[4] - 0.02, h[5], (-2.0, 2.2, 5.6), (-2.4, 3.0, 5.4), (-4.6, 8.0, 4.2), (-4.6, 8.0, 4.25), lens=34)
        toby_sit(t, hold=False)
    shot(h[4] - 0.02, h2)

    def h3(S, t):                                   # top shot: flat, wrinkled like a raisin, deadpan
        lr(t, "night")
        D["ms"] = FLAT
        c = toby_lie(t, 0.0, "neutral", head_y=-0.4, pillow=False, tilt=0)
        D["wispa"] = 0.8; D["tape_flap"] = 15 + 12 * math.sin(t * 30)
        cam(S, t, h[5] - 0.04, h[9], (0.5, -3.6, 11.0), (0.4, -3.4, 10.2), (0.0, -3.1, 0.3), (0.0, -3.1, 0.3), lens=30, roll=-6, roll1=-2)
    shot(h[5] - 0.04, h3)

    def h4(S, t):                                   # ECU the hole, tape patch flapping in the wisp
        lr(t, "night")
        D["ms"] = FLAT
        toby_lie(t, 0.0, "neutral", head_y=-0.4, pillow=False, tilt=0)
        D["wispa"] = 1.0; D["tape_flap"] = 25 + 20 * math.sin(t * 34)
        P = D["hole_p_est"] = Vector((0.42 * 3.3, -3.2 - 0.62 * 4.0, 0.3))
        cam(S, t, h[9] - 0.04, sp["hook"][1], P + Vector((0.9, -2.3, 1.7)), P + Vector((0.7, -2.0, 1.55)), P + Vector((-0.1, 0.9, 0.95)),
            P + Vector((-0.1, 0.9, 1.0)), lens=34)
    shot(h[9] - 0.04, h4)

    # ================= REFRAIN 1: first try, one clear step per HUFF (POV with both hands / side / cheeks / POV / wide)
    c1 = cuts(r1, "refrain1")

    def pov_mattress(S, t, k, var):
        lr(t, "night")
        ms = D["ms"]; D["ms"] = ev_vec(D["mev"], r1[k] - 0.01); top = mtop(0, -0.6); D["ms"] = ms
        off, roll = var
        E = Vector((0.0 + off, -0.9, top + 3.25))
        C(S, E, E + Vector((-off * 0.5, -6.0, -2.9)), 26, roll, 0.01, t)
        A = Vector((-0.4, -4.6, mtop(-0.4, -4.6)))
        N, PL, PR = pov_hands(S, A)
        a = t - r1[k]
        hose(N, A, [PL, PR], a / 0.12 if 0 <= a < 0.12 else None)
        puff_at(t, r1[k] + 0.06, A + Vector((0, 0, 0.3)), 0.9)
        D["wispa"] = 0.6

    shot(c1[0], lambda S, t: pov_mattress(S, t, 0, (0.0, -4)))

    def r1_1(S, t):
        lr(t, "night")
        toby_sit(t, puff=t - r1[1])
        C(S, (-9.0, -11.6, 3.0), (0.2, -1.6, 2.6), 30, 3, 0.01, t)
        D["wispa"] = 0.6
    shot(c1[1], r1_1)

    def r1_2(S, t):
        lr(t, "night")
        c = toby_sit(t, puff=t - r1[2])
        cam_face(S, t, c, 4.6, lens=38, up=0.0, side=0.3, dz=-0.3)
    shot(c1[2], r1_2)

    shot(c1[3], lambda S, t: pov_mattress(S, t, 3, (0.5, 5)))

    def r1_4(S, t):
        lr(t, "night")
        toby_sit(t, puff=t - r1[4])
        cam(S, t, c1[4], sp["refrain1"][1], (3.2, -15.0, 5.6), (3.0, -14.4, 5.5), (0.0, -2.0, 2.8), lens=28)
    shot(c1[4], r1_4)

    # ================= FLAT: sighs back down / trained my lungs (morning, balloon dumbbell)
    fw = T["flat"]

    def f1(S, t):
        lr(t, "night")
        c = toby_sit(t, hold=True, face="neutral")
        D["wispa"] = 1.0 + 0.6 * (fw[0] < t < fw[1] + 0.5); D["tape_flap"] = 20 + 25 * math.sin(t * 36)
        cam(S, t, sp["flat"][0], fw[2], (6.5, -12.0, 3.6), (6.1, -11.4, 3.5), (0.6, -2.8, 1.6), (0.6, -2.8, 1.4), lens=30)
    shot(sp["flat"][0] - 0.005, f1)

    def f2(S, t):
        lr(t, "day", dancer="left", cousins=None)
        c = toby_at_lr(-11.4, -4.0, 90, "determined")
        k = 0.5 + 0.5 * math.sin((t - fw[2]) * 5.2 - 1.5)
        c.idle(t, 1, 0.2, armL=(10, 8), armR=(25 + 95 * k, 10), head=(0, 2, 0))
        b = D["dumbbell"]; b.hide_render = False; c.hold(b, "R", (0, 0, -2.6), (math.pi, 0, 0))
        cam(S, t, fw[2] - 0.04, sp["flat"][1], (-2.6, -0.6, 4.6), (-3.2, -1.0, 4.7), (-12.0, -4.4, 4.2), lens=30)
    shot(fw[2] - 0.04, f2)

    # ================= BLEW: balloons fill the room / pool float / Jay's bouncy castle
    bw = T["blew"]

    def b1(S, t):
        lr(t, "summer", dancer="left", cousins=None)
        D["mattress_on"] = False
        show(D["balloons"], True)
        c = toby_at_lr(-6.0, -6.4, 0, "neutral")
        u = clamp((t - bw[3] + 0.05) / 0.25)
        c.at(-6.0, -6.4, 0, z=-1.6 + 1.6 * back(u) if u > 0 else -1.6)
        c.idle(t, 1, 0.15, armL=(8, 4), armR=(8, 4))
        cam(S, t, sp["blew"][0], bw[4], (-5.2, -16.5, 6.0), (-5.4, -15.4, 5.6), (-6.0, -6.0, 4.6), lens=34)
    shot(sp["blew"][0] - 0.005, b1)

    def float_scene(t, k_scale=1.0):
        f = D["float"]; f.scale = (k_scale,) * 3
        return f

    def b2(S, t):
        yard(t, "sum", dancer=(OX - 15.0, 16.8))
        float_scene(t)
        c = toby
        PX, PY = D["pool_c"].x, D["pool_c"].y
        bob = 0.08 * math.sin(t * 3.0)
        c.at(PX, PY + 0.4, 0, z=-0.55 + bob)
        c.pose(armL=(76, -46), armR=(68, -46), legL=80, legR=80, head=(0, 2, 0))
        c.face("neutral")
        cam(S, t, bw[4] - 0.04, bw[7], (PX + 3.0, PY - 9.0, 4.4), (PX + 2.6, PY - 8.2, 4.2), (PX, PY + 0.6, 2.6), lens=32)
    shot(bw[4] - 0.04, b2)

    def castle_state(t, inflate, towers=(1, 1, 1, 1), snow=False, wob=0.0):
        body = D["castle_body"]
        sz = lerp(0.07, 1.0, inflate)
        body.scale = (1 + 0.03 * wob, 1 + 0.03 * wob, sz * (1 - 0.04 * wob))
        for tp, k in zip(D["towers"], towers):
            tp.scale = (1 + 0.04 * wob, 1 + 0.04 * wob, max(0.001, k) * (1 - 0.05 * wob))
            show(tp, k > 0.01)
        D["castle_snow"].hide_render = not snow

    def b3a(S, t):
        yard(t, "sum")
        castle_state(t, 0.0, (0, 0, 0, 0))
        cc = D["castle_c"]
        V = cc + Vector((-5.2, -4.65, 0.6))
        c = toby; c.at(V.x - 2.5, V.y - 1.0, 62, 0)
        c.idle(t, 1, 0.2, armL=(60, -10), armR=(60, -10))
        c.face("neutral"); puff_face(c, True)
        hp = c.head_pos(); N = c.head_pos(fwd=0.72, up=-0.32)
        fd = c.face_dir(); sd = fd.cross(Vector((0, 0, 1)))
        aim_arm(c, "L", hp + fd * 1.3 + sd * 0.28 + Vector((0, 0, -1.1))); aim_arm(c, "R", hp + fd * 1.3 - sd * 0.28 + Vector((0, 0, -1.2)))
        H = (hand_c(c, "L") + hand_c(c, "R")) / 2
        hose(N, V + Vector((0, -0.3, 0)), H, ((t * 2.5) % 1.0))
        jay.at(V.x + 2.0, V.y - 2.2, yaw_to(V.x + 2.0, V.y - 2.2, V.x + 1.0, V.y - 11.0)); jay.idle(t, 3, 0.4, armL=(20, 6), armR=(20, 6)); jay.face("grin")
        cam(S, t, bw[7] - 0.04, bw[9], V + Vector((0.2, -15.5, 4.4)), V + Vector((0.0, -14.7, 4.3)), V + Vector((-0.4, -1.0, 3.0)), lens=30)
    shot(bw[7] - 0.04, b3a)

    def b3b(S, t):
        yard(t, "sum", dancer=(OX + 1.0, 16.8))
        u = clamp((t - bw[9]) / 0.6)
        castle_state(t, back(u) if u > 0 else 0.0, tuple(back(clamp((t - bw[9] - 0.2 - 0.06 * i) / 0.3)) for i in range(4)),
                     wob=math.sin(t * 14) * (1 - u) * (u > 0))
        cc = D["castle_c"]
        jay.at(cc.x - 3.0, cc.y - 9.0, -15); jay.idle(t, 3, 0.4, armL=(15, 8), armR=(150, 20)); jay.face("grin")
        cam(S, t, bw[9] - 0.06, sp["blew"][1], cc + Vector((-7.0, -23.0, 3.0)), cc + Vector((-6.6, -22.0, 3.2)), cc + Vector((-2.0, 0, 4.0)), lens=26)
    shot(bw[9] - 0.06, b3b)

    # ================= REFRAIN 2: training montage (POV balloon / POV float / POV castle valve / CU + Jay / wide castle)
    c2 = cuts(r2, "refrain2")

    def pov_yard(S, t, E, G, A, k, roll=0):
        yard(t, "sum")
        C(S, E, G, 26, roll, 0.01, t)
        N, PL, PR = pov_hands(S, A)
        a = t - r2[k]
        hose(N, A, [PL, PR], a / 0.12 if 0 <= a < 0.12 else None)
        D["valve"].hide_render = True
        return a

    def r2_0(S, t):                                 # POV: balloon grows a step
        E = Vector((OX - 2.0, -10.0, 4.6)); G = E + Vector((0.0, 5.0, -1.4))
        castle_state(t, 0.0, (0, 0, 0, 0))
        b = D["povballoon"]; b.hide_render = False
        a = t - r2[0]
        s = 0.75 if a < 0.09 else 0.75 + 0.3 * back(clamp((a - 0.09) / 0.1), 2.2)
        yard(t, "sum"); C(S, E, G, 26, 0, 0.01, t)
        M = S.camera.matrix_basis
        PR = M @ Vector((0.3, -1.05, -3.95))
        dirv = (M.to_3x3() @ Vector((0.05, 0.35, -1.0))).normalized()
        b.location = PR + dirv * (0.35 + 1.25 * s); b.scale = (s, s, s)
        b.rotation_quaternion = dirv.to_track_quat('Z', 'Y')
        pov_yard(S, t, E, G, PR + dirv * 0.3, 0)
        D["hose"][0].hide_render = True; D["nozzle"].hide_render = True
        for o in D["hose"]: o.hide_render = True
        M = S.camera.matrix_basis
        PL = M @ Vector((-0.32, -1.25, -3.0)); PR = M @ Vector((0.3, -1.05, -3.95))
        place_between(D["hose"][0], PL, PR, 0.1); D["hose"][0].hide_render = False
    shot(c2[0], r2_0)

    def r2_1(S, t):                                 # POV: the yellow float grows a step
        f = D["float"]; PX, PY = D["pool_c"].x, D["pool_c"].y
        a = t - r2[1]
        s = 0.7 if a < 0.09 else 0.7 + 0.22 * back(clamp((a - 0.09) / 0.1), 2.2)
        f.scale = (s, s, s)
        E = Vector((PX + 1.6, PY - 6.0, 4.4)); G = Vector((PX, PY, 1.0))
        A = f.location + Vector((1.9 * s, -0.75 * s, 0.8 * s))
        pov_yard(S, t, E, G, A, 1, 4)
        puff_at(t, r2[1] + 0.06, A, 0.7)
    shot(c2[1], r2_1)

    def r2_2(S, t):                                 # POV at the castle valve: the first tower pops up
        cc = D["castle_c"]
        a = t - r2[2]
        castle_state(t, 0.35, (0, 0, back(clamp((a - 0.09) / 0.1), 2.2) if a >= 0.09 else 0.0, 0))
        V = cc + Vector((-5.2, -4.65, 0.6 * 0.35 + 0.2))
        E = V + Vector((-1.2, -3.6, 4.0)); G = cc + Vector((-4.4, -3.0, 3.4))
        pov_yard(S, t, E, G, V, 2, -3)
        puff_at(t, r2[2] + 0.06, V, 0.6)
    shot(c2[2], r2_2)

    def r2_3(S, t):                                 # CU cheeks + Jay impressed beside me
        yard(t, "sum")
        castle_state(t, 0.6, (1, 1, 0, 0))
        cc = D["castle_c"]
        c = toby; c.at(cc.x - 8.0, cc.y - 9.0, 20); c.idle(t, 1, 0.2, armL=(60, -12), armR=(60, -12)); c.face("puff"); puff_face(c, True)
        jay.at(cc.x - 4.0, cc.y - 9.6, -20); jay.idle(t, 3, 0.3, armL=(10, 6), armR=(10, 6)); jay.face("shocked")
        cam_face(S, t, c, 6.5, lens=34, up=0.1, side=1.6, dz=-0.5)
    shot(c2[3], r2_3)

    def r2_4(S, t):                                 # wide: castle full size, towers up, Jay bouncing
        yard(t, "sum", dancer=(OX + 15.0, 16.8))
        castle_state(t, 1.0, wob=math.sin(t * 12))
        cc = D["castle_c"]
        bj = abs(math.sin((t - r2[4]) * 7.5))
        jay.at(cc.x + 0.5, cc.y - 0.5, -10, z=1.3 + 1.4 * bj)
        jay.pose(armL=(150, 25), armR=(150, 25), legL=10 * bj, legR=-10 * bj); jay.face("grin")
        cam(S, t, c2[4], sp["refrain2"][1], cc + Vector((-3.0, -21.0, 4.0)), cc + Vector((-2.6, -20.0, 4.2)), cc + Vector((-1.5, 0, 3.6)), lens=26)
    shot(c2[4], r2_4)

    # ================= MAY: same castle in the December snow, still bouncing (Jay + the Dancer)
    mw = T["may"]

    def m1(S, t):
        yard(t, "snow", dancer=(OX - 3.0, 16.8))
        castle_state(t, 1.0, snow=True, wob=0.3 * math.sin(t * 6))
        cc = D["castle_c"]
        cam(S, t, sp["may"][0], mw[4], cc + Vector((-12.0, -20.0, 6.5)), cc + Vector((-11.0, -19.0, 6.0)), cc + Vector((-1.0, 0, 3.4)), lens=28)
    shot(sp["may"][0] - 0.005, m1)

    def m2(S, t):
        yard(t, "snow", dancer=None)
        castle_state(t, 1.0, snow=True, wob=math.sin(t * 10))
        cc = D["castle_c"]
        bj = abs(math.sin((t - mw[4]) * 6.0))
        jay.at(cc.x - 3.0, cc.y - 1.0, -10, z=1.3 + 0.9 * bj)
        jay.pose(armL=(130, 20), armR=(130, 20), legL=8 * bj, legR=-8 * bj); jay.face("grin")
        D["jayhat"].hide_render = False
        dancer_at(t, cc.x + 3.0, cc.y - 0.6, 10, z=1.3 + 0.9 * abs(math.sin((t - mw[4]) * 6.0 + 1.2)))
        for i, o in enumerate(D["snowpuffs"]):
            ph = ((t - mw[4]) * 1.3 + i / 8) % 1.0
            tx, ty = ((-4.6, 3.6), (4.6, 3.6), (-4.6, -3.6), (4.6, -3.6))[i % 4]
            o.location = cc + Vector((tx + 0.6 * math.cos(i), ty + 0.6 * math.sin(i), 6.6 + 1.6 * ph - 2.5 * ph * ph))
            s = 1.0 - ph; o.scale = (s, s, s); o.hide_render = False
        cam(S, t, mw[4] - 0.04, sp["may"][1], cc + Vector((1.5, -13.5, 3.6)), cc + Vector((1.2, -12.6, 3.7)), cc + Vector((0, 0, 3.8)), lens=30)
    shot(mw[4] - 0.04, m2)

    # ================= HOURLY: cousins arrive (front door, snowy evening) / beds full, clock + moon
    hw = T["hourly"]

    def a1(S, t):
        setmood("snoweve"); D["room"] = None
        u = clamp((t - sp["hourly"][0]) / (hw[3] - sp["hourly"][0]))
        y = lerp(-6.5, -2.4, u)
        for c, x, ph in ((ben, AX - 2.3, 0.0), (ruby, AX + 2.3, 0.5)):
            c.at(x, y, 180); c.walk(t * 1.5 + ph, 0.6); c.face("happy")
            c.shL.rotation_euler = (math.radians(-55), math.radians(-12), 0)
        for o in D["packs"]: o.hide_render = False
        for c, k in ((ben, "ben"), (ruby, "ruby")):
            p = D["pil"][k]; p.hide_render = False; c.hold(p, "L", (0, -0.4, -2.0), (math.pi / 2, 0, 0))
        dj = dancer_at(t, AX + 0.0, y - 3.8, 180, speed=1.0, amt=0.9)
        p = D["pil"]["dj"]; p.hide_render = False; p.parent = None
        p.location = dj.root.location + Vector((0, 0, 7.4 + 0.2 * math.sin(t * 8))); p.rotation_euler = (0, 0, 0)
        mom.at(AX - 0.2, 4.6, yaw_to(AX - 0.2, 4.6, AX + 7.0, -8.0)); mom.idle(t, 4, 0.3, armL=(10, 6), armR=(140 + 20 * math.sin(t * 9), 30)); mom.face("happy")
        cam(S, t, sp["hourly"][0], hw[3], (AX + 12.5, -17.0, 6.6), (AX + 12.0, -16.2, 6.4), (AX - 0.4, -1.8, 3.5), lens=30)
    shot(sp["hourly"][0] - 0.005, a1)

    LOCKP, LOCKG = Vector((4.4, -10.8, 6.2)), Vector((-0.9, 3.0, 4.7))

    def a2(S, t):
        lr(t, "night")
        c = toby_sit(t, hold=True, face="neutral")
        D["clock"].set(22.0 - 12)
        D["moon"].location = (-9.0, 72, 14)
        cam(S, t, hw[3] - 0.04, sp["hourly"][1], LOCKP + Vector((0.9, -1.4, 0.3)), LOCKP, LOCKG, lens=27)
    shot(hw[3] - 0.04, a2)

    # ================= REFRAIN 3: locked camera, every HUFF = one hour (moon + clock jump, sag -> pops back)
    c3 = cuts(r3, "refrain3")

    def r3_k(S, t, k):
        lr(t, "night")
        a = t - r3[k]
        c = toby_sit(t, face="neutral", puff=a if a >= -0.03 else None)
        puff_face(c, True)
        D["clock"].set(11.0 + k)
        D["moon"].location = (-7.5 + 3.6 * (k + 1), 72, 15 + 3.2 * (k + 1))
        D["wispa"] = 0.7 if a < 0.09 else 0.3
        C(S, LOCKP, LOCKG, 27, 0, 0.0, t)
    for k in range(5):
        shot(c3[k], lambda S, t, k=k: r3_k(S, t, k))

    # ================= EVE: cookies + yawn (warm) / tucks in, eyes close
    ew = T["eve"]

    def e1(S, t):
        lr(t, "eve", cousins=None)
        D["hole_on"] = False
        c = toby_sit(t, 0.0, -0.6, "yawn", hold=False)
        k = clamp((t - sp["eve"][0]) / 0.5)
        c.idle(t, 1, 0.15, armL=(150 * ease(k), 30), armR=(35, 10), head=(0, -8 * ease(k), 0), legL=86, legR=86)
        cp = D["cookies"]; show(cp, True); c.hold(cp, "R", (0, 0, -2.1), (math.pi / 2, 0, 0))
        for cc, x, f in ((ben, -4.4, "happy"), (ruby, 4.4, "grin")):
            cc.sit(x + (1.2 if x < 0 else -1.2), 3.0, 0, seat=3.3); cc.idle(t, 2, 0.3, legL=88, legR=88); cc.face(f)
        mom.at(7.8, 1.0, -40); mom.idle(t, 4, 0.3); mom.face("happy")
        cam(S, t, sp["eve"][0], ew[2], (2.6, -9.6, 4.6), (2.2, -8.9, 4.5), (0.2, -0.6, 3.3), lens=32)
    shot(sp["eve"][0] - 0.005, e1)

    def e2(S, t):
        lr(t, "night")
        D["hole_on"] = False
        u = clamp((t - ew[2]) / 0.5)
        c = toby_lie(t, 0.0, "sleepy" if t > ew[4] + 0.1 else "neutral")
        bl = D["tblanket"]; show(bl, True)
        hy = mback() - 1.0
        bl.location = (0.0, lerp(hy - 4.8, hy - 2.8, ease(u)), mtop(0, hy - 3) + 1.05)
        cr = D["crumb"]; show(cr, True); cr.parent = c.headpiv; cr.location = (0.42, -0.64, 0.5)
        hose(Vector((2.6, -6.4, mtop(2.6, -6.4) + 0.15)), Vector((2.9, -5.6, mtop(2.9, -5.6))))
        hp = c.head_pos()
        cam(S, t, ew[2] - 0.04, sp["eve"][1], hp + Vector((1.4, -4.6, 3.6)), hp + Vector((1.1, -3.8, 3.2)), hp + Vector((0, -0.5, -0.2)), lens=34)
    shot(ew[2] - 0.04, e2)

    # ================= FLOOR: woke up flat / cousins laugh + Mom's photo / "Still flat." with the hole
    flw = T["floor"]

    def fl1(S, t):
        lr(t, "dawn")
        c = toby_lie(t, 0.0, "neutral" if t > flw[1] else "sleepy", head_y=-0.4, pillow=False, tilt=0)
        cam(S, t, sp["floor"][0], flw[5], (0.2, -3.3, 9.4), (0.2, -3.2, 8.6), (0.0, -3.0, 0.2), lens=30, roll=8, roll1=4)
    shot(sp["floor"][0] - 0.005, fl1)

    def fl2(S, t):
        lr(t, "dawn", dancer="hall", cousins=None)
        for cc, x, s in ((ben, -4.4, 0), (ruby, 4.4, 1)):
            cousin_in_bed(cc, x, t, "laugh", s, sit=1.0, look=(0, 8))
            aim_arm(cc, "R" if x < 0 else "L", Vector((0.0, -2.0, 0.6)))
        mom.at(-8.9, 4.4, yaw_to(-8.9, 4.4, 0, -3)); mom.idle(t, 4, 0.2, armL=(80, -20), armR=(80, -20)); mom.face("laugh")
        mc = D["momcam"]; show(mc, True); mom.hold(mc, "R", (0.45, -0.1, -2.15), (math.pi / 2, 0, 0))
        tf = flw[5] + 0.2
        if 0 <= t - tf < 0.12:
            set_emit(D["flash"].data.materials[0], 30.0)
            D["flashlight"].location = mom.hand("R") + Vector((0, -1.0, 0.5)); D["flashlight"].data.energy = 1800
        cam(S, t, flw[5] - 0.04, flw[6], (2.6, -3.2, 5.0), (2.2, -2.6, 5.0), (-5.6, 5.2, 4.4), lens=25)
    shot(flw[5] - 0.04, fl2)

    def fl3(S, t):
        lr(t, "dawn")
        c = toby_lie(t, 0.0, "neutral", head_y=-0.4, pillow=False, tilt=0)
        cousin_in_bed(ben, -4.4, t, "laugh", 0, sit=1.0); cousin_in_bed(ruby, 4.4, t, "laugh", 2, sit=1.0)
        D["wispa"] = 0.6 * (1 - clamp((t - flw[6]) / 0.6))
        u = clamp((t - flw[7]) / 0.6)
        D["tape_drop"] = u if t >= flw[7] else None
        P = Vector((0.42 * 3.3, -3.2 - 0.62 * 4.0, 0.2))
        cam(S, t, flw[6] - 0.06, sp["floor"][1], (1.8, -8.4, 4.4), (1.6, -8.0, 4.3), (0.4, -2.2, 0.4), lens=30)
    shot(flw[6] - 0.06, fl3)

    # ================= HABIT: asleep on the flat mattress, a Z, then the cheeks puff on their own / Ben peeks
    hbw = T["habit"]

    def hb1(S, t):
        lr(t, "night")
        c = toby_lie(t, 0.0, "sleepy")
        if t >= hbw[3] + 0.05: puff_face(c, True, sleep=True)
        else: z_float(S, t, c.head_pos(up=0.3))
        hp = c.head_pos()
        cam(S, t, sp["habit"][0], hbw[6] - 0.1, hp + Vector((1.2, -4.2, 3.4)), hp + Vector((0.9, -3.6, 3.0)), hp + Vector((0, -0.4, -0.1)), lens=34)
    shot(sp["habit"][0] - 0.005, hb1)

    def hb2(S, t):
        lr(t, "night", cousins=None)
        cousin_in_bed(ruby, 4.4, t, "happy", 2)
        lie(ben, (-4.0, 2.0, 3.55), (0, -1.0, 0.02), (0, 0, -1.0), arms=((160, 4), (160, 4)))
        ben.headpiv.rotation_euler = (math.radians(-72), 0, 0)
        ben.face("curious")
        c = toby_lie(t, 0.0, "sleeppuff"); puff_face(c, True, sleep=True)
        cam(S, t, hbw[6] - 0.1, sp["habit"][1], (-1.6, -3.4, 1.9), (-1.8, -3.0, 2.0), (-4.0, 1.9, 3.3), lens=32)
    shot(hbw[6] - 0.1, hb2)

    # ================= REFRAIN 4: THE TURN – asleep, every snore is a HUFF, the mattress grows past the beds
    c4 = cuts(r4, "refrain4")

    def sleeper(S, t, k, cous="sleep"):
        lr(t, "night", cousins=cous)
        a = t - r4[k]
        c = toby_lie(t, 0.0, "sleepy")
        if a >= -0.03: puff_face(c, True, sleep=True)
        mouth = c.head_pos(fwd=0.7, up=-0.3)
        N = mouth + Vector((0.95, -0.1, 0.1))
        hx = c.head_pos().x
        A = Vector((hx + 1.1, mback() - 0.3, mtop(hx + 1.1, mback() - 0.3)))
        hose(N, A, None, a / 0.12 if 0 <= a < 0.12 else None)
        puff_at(t, r4[k] - 0.02, N + Vector((0.25, 0, 0.1)), 0.3)
        return c

    def r4_0(S, t):
        sleeper(S, t, 0)
        C(S, (-3.8, -11.0, 4.6), (0.0, -2.0, 2.0), 30, -2, 0.01, t)
    shot(c4[0], r4_0)

    def r4_1(S, t):
        sleeper(S, t, 1)
        C(S, (-10.5, -10.5, 3.4), (-2.6, 0.5, 2.8), 28, 2, 0.01, t)
    shot(c4[1], r4_1)

    def r4_2(S, t):
        lr(t, "night", cousins=None)
        cousin_in_bed(ben, -4.4, t, "shocked", 0, sit=0.8, look=(15, -8)); cousin_in_bed(ruby, 4.4, t, "shocked", 2, sit=0.8, look=(-15, -8))
        sleeper(S, t, 2, cous=None)
        C(S, (9.5, -16.0, 9.0), (0.0, 0.5, 4.2), 26, 0, 0.01, t)
    shot(c4[2], r4_2)

    def r4_3(S, t):
        c = sleeper(S, t, 3)
        hp = c.head_pos()
        C(S, hp + Vector((1.2, -3.4, 3.0)), hp + Vector((0.1, -0.2, -0.1)), 36, -4, 0.01, t)
    shot(c4[3], r4_3)

    def r4_4(S, t):
        sleeper(S, t, 4)
        dancer_at(t, -2.0, 21.5, 0, speed=0.6, amt=0.8)
        cam(S, t, c4[4], sp["refrain4"][1], (-9.0, -14.5, 10.6), (-8.6, -14.0, 10.8), (-1.6, -1.6, 6.4), lens=30)
    shot(c4[4], r4_4)

    # ================= TALL: clock at three / the tower / Ruby pokes her thin mattress
    tw = T["tall"]

    def t1(S, t):
        lr(t, "night")
        D["clock"].set(3.0)
        D["moon"].location = (3.5, 72, 16.5)
        toby_lie(t, 0.0, "sleepy")
        cam(S, t, sp["tall"][0], tw[4], (-1.0, 2.4, 7.2), (-1.2, 2.9, 7.1), (-1.8, 10.0, 8.6), lens=30)
    shot(sp["tall"][0] - 0.005, t1)

    def t2(S, t):
        lr(t, "night")
        c = D["toby"]
        x, y = 0.0, -0.9
        c.sit(x, y, 180, seat=mtop(x, y) - 0.125)
        c.idle(t, 1, 0.2, armL=(10, 6), armR=(10, 6), head=(0, -8, 0), legL=86, legR=86)
        c.face("neutral")
        cam(S, t, tw[4] - 0.5, sp["tall"][1] - 0.6, (0.0, 7.5, 0.9), (0.0, 7.2, 0.95), (0.0, -2.0, 8.0), (0.0, -2.0, 8.6), lens=15)
    shot(tw[4] - 0.5, t2)

    def t3(S, t):
        lr(t, "night", cousins=None)
        cousin_in_bed(ben, -4.4, t, "happy", 0)
        u = clamp((t - (sp["tall"][1] - 0.6)) / 0.6)
        ruby.sit(4.6, 3.1, 0, seat=3.3)
        look = -35 * ease(clamp((u - 0.45) / 0.3))
        ruby.idle(t, 2, 0.2, legL=88, legR=88, head=(0, look, 0))
        if u < 0.5:
            aim_arm(ruby, "R", Vector((6.4, 2.4, 3.3 + 0.25 * abs(math.sin(t * 14)))))
        ruby.face("curious" if u < 0.5 else "shocked")
        toby_lie(t, 0.0, "sleepy")
        cam(S, t, sp["tall"][1] - 0.6, sp["tall"][1], (3.2, -0.8, mtop(3.2, -0.8) + 1.8), (3.3, -0.6, mtop(3.2, -0.8) + 1.7), (4.6, 3.0, 4.6), (4.6, 3.0, 4.8), lens=30)
    shot(sp["tall"][1] - 0.6, t3)

    # ================= CLIMB: Ben, then Ruby, then the Dancer – one per shot, calm, nobody on anybody
    cw = T["climb"]
    G = GIANT

    def ledge_path(side):
        """Root positions up the stepped side (x, z) – starts on tier 1."""
        sx = -1 if side == "L" else 1
        T_ = tiers(D["ms"]); zs = [z0 + h for (w, d, cy, h, z0) in T_]; xs = [w / 2 for (w, d, cy, h, z0) in T_]
        return [(sx * (xs[1] + 0.4), zs[0] - 0.05), (sx * (xs[2] + 0.35), zs[1] - 0.05), (sx * (xs[3] + 0.3), zs[2] - 0.05),
                (sx * (xs[3] - 1.6), zs[3] - 0.05)]

    def climber(c, t, t0, t1, side, x_lie, key, face_lie, extra=None):
        path = ledge_path(side)
        n = len(path) - 1
        u = clamp((t - t0) / (t1 - t0))
        yaw = 90 if side == "L" else -90
        y = mback() - 3.0
        if u < 1:
            yaw = 45 if side == "L" else -45
            f = u * n; i = min(n - 1, int(f)); a = f - i
            (xa, za), (xb, zb) = path[i], path[i + 1]
            x = lerp(xa, xb, ease(a)); z = lerp(za, zb, ease(a)) + 0.6 * math.sin(math.pi * a)
            c.at(x, y, yaw, z=z)
            s = math.sin(a * math.pi * 2)
            c.pose(armL=(50 + 22 * s, 12), armR=(50 - 22 * s, 12), legL=30 * s, legR=-30 * s, lean=8, head=(0, -18, 0))
            c.face("happy")
            if extra: extra(c, True)
            return False
        # flop down: blend from standing on the top to lying (0.3 s)
        k = clamp((t - t1) / 0.3)
        xs, zs = path[-1]
        c.at(xs, y, yaw, z=zs); Ms = c.root.matrix_basis.copy()
        lie_on_top(c, x_lie, t, face_lie, key)
        Ml = c.root.matrix_basis.copy()
        if k < 1:
            qs, ql = Ms.to_quaternion(), Ml.to_quaternion()
            c.root.rotation_mode = 'QUATERNION'
            c.root.rotation_quaternion = qs.slerp(ql, ease(k))
            c.root.location = Ms.translation.lerp(Ml.translation, ease(k)) + Vector((0, 0, 0.8 * math.sin(math.pi * k)))
        if extra: extra(c, False)
        return True

    def pillow_carry(c, moving):
        p = D["pil"]["ben"]; p.hide_render = False
        if moving: c.hold(p, "L", (0, -0.5, -2.0), (math.pi / 2, 0, 0))
        else: p.parent = None

    def bear_carry(c, moving):
        b = D["bear"]; show(b, True)
        if moving: c.hold(b, "R", (0, -0.4, -2.2), (math.pi, 0, 0))
        else:
            b.parent = None; hp = c.head_pos(); b.location = hp + Vector((1.3, -2.4, -0.3)); b.rotation_euler = (math.radians(-70), 0, 0)
            b.scale = (1, 1, 1)

    def climb_ben(t):
        climber(ben, t, sp["climb"][0] - 0.1, cw[2] + 0.12, "L", XS["ben"], "ben", "happy", pillow_carry)

    def climb_ruby(t):
        climber(ruby, t, cw[3] - 0.08, cw[4] + 0.35, "R", XS["ruby"], "ruby", "happy", bear_carry)

    def climb_dj(t):
        """Moonwalks up the front steps facing the camera, asleep, then lies down at the foot end."""
        T_ = tiers(D["ms"]); u = clamp((t - (cw[5] - 0.08)) / (cw[8] + 0.2 - (cw[5] - 0.08)))
        if u < 1:
            steps = [(cy - d / 2 - 0.55, z0 + h - 0.05) for (w, d, cy, h, z0) in T_]
            ys = [steps[0][0] - 1.6, steps[1][0], steps[2][0], steps[3][0], steps[3][0] + 1.4]
            zs = [0.0, steps[0][1], steps[1][1], steps[2][1], steps[3][1]]
            f = u * 4; i = min(3, int(f)); a = f - i
            y = lerp(ys[i], ys[i + 1], ease(a)); z = lerp(zs[i], zs[i + 1], ease(a)) + 0.5 * math.sin(math.pi * a)
            dancer_at(t, XS["dj"], y, 0, speed=1.0, z=z, amt=0.8); D["dj"].c.face("sleepy")
            p = D["pil"]["dj"]; p.hide_render = False; D["dj"].c.hold(p, "L", (0, -0.4, -2.0), (math.pi / 2, 0, 0))
        else:
            dj = D["dj"].c
            k = clamp((t - (cw[8] + 0.2)) / 0.3)
            st = [(cy - d / 2 - 0.55, z0 + h - 0.05) for (w, d, cy, h, z0) in T_][3]
            dj.at(XS["dj"], st[0] + 1.4, 0, z=st[1]); Ms = dj.root.matrix_basis.copy()
            D["pil"]["dj"].parent = None
            dancer_lie(t)
            Ml = dj.root.matrix_basis.copy()
            if k < 1:
                dj.root.rotation_mode = 'QUATERNION'
                dj.root.rotation_quaternion = Ms.to_quaternion().slerp(Ml.to_quaternion(), ease(k))
                dj.root.location = Ms.translation.lerp(Ml.translation, ease(k)) + Vector((0, 0, 0.8 * math.sin(math.pi * k)))

    def cl1(S, t):
        lr(t, "night", cousins=None)
        cousin_in_bed(ruby, 4.4, t, "happy", 2)
        toby_lie(t, 0.0, "sleepy")
        climb_ben(t)
        hp = ben.head_pos()
        if t < cw[2] + 0.12: C(S, Vector((hp.x - 3.0, -16.5, hp.z + 1.6)), hp + Vector((1.2, 0, -0.8)), 26, 0, 0.01, t)
        else: C(S, Vector((hp.x + 6.5, hp.y - 4.0, max(mtop(0, -1) + 3.2, hp.z + 3.0))), hp + Vector((0.4, 0, -0.6)), 24, 0, 0.01, t)
    shot(sp["climb"][0] - 0.005, cl1)

    def cl2(S, t):
        lr(t, "night", cousins=None)
        toby_lie(t, 0.0, "sleepy"); lie_on_top(ben, XS["ben"], t, "happy", "ben")
        climb_ruby(t)
        hp = ruby.head_pos()
        if t < cw[4] + 0.35: C(S, Vector((hp.x + 3.0, -16.5, hp.z + 1.6)), hp + Vector((-1.2, 0, -0.8)), 26, 0, 0.01, t)
        else: C(S, Vector((hp.x - 6.5, hp.y - 4.0, max(mtop(0, -1) + 3.2, hp.z + 3.0))), hp + Vector((-0.4, 0, -0.6)), 24, 0, 0.01, t)
    shot(cw[3] - 0.04, cl2)

    def cl3(S, t):
        lr(t, "night", dancer=None, cousins=None)
        toby_lie(t, 0.0, "sleepy"); lie_on_top(ben, XS["ben"], t, "happy", "ben"); lie_on_top(ruby, XS["ruby"], t, "happy", "ruby")
        bear_carry(ruby, False)
        climb_dj(t)
        cam(S, t, cw[5] - 0.04, sp["climb"][1], (9.5, -23.0, 5.4), (9.0, -22.0, 6.0), (5.4, -8.0, 5.0), (4.6, -5.0, 7.4), lens=26)
        hp = D["dj"].c.head_pos()
        C(S, Vector((hp.x + 2.6, hp.y - 11.0, hp.z + 2.2)), hp + Vector((0, 0, -1.4)), 24, 0, 0.01, t)
    shot(cw[5] - 0.04, cl3)

    # ================= REFRAIN 5: everyone asleep on top, each HUFF lifts the whole soft cloud one step
    c5 = cuts(r5, "refrain5")

    def finale(S, t, mood="night", tob_face=None):
        lr(t, mood, dancer=None, cousins=None)
        a = is_huff(t, 0.2)
        c = toby_lie(t, 0.0, tob_face or "sleepy")
        if a is not None and tob_face is None: puff_face(c, True, sleep=True)
        lie_on_top(ben, XS["ben"], t, "happy", "ben"); lie_on_top(ruby, XS["ruby"], t, "happy", "ruby", 2)
        bear_carry(ruby, False)
        dancer_lie(t)
        big_blanket(True)
        cw_ = T["cousin"]
        if cw_[0] - 0.1 <= t < sp["cousin"][1]:               # the cousins wake up a little and look at him, confused
            k = ease(clamp((t - cw_[0] + 0.1) / 0.25))
            for cc in (ben, ruby):
                cc.face("curious"); cc.headpiv.rotation_euler = (math.radians(-10 * k), 0, math.radians(32 * k))
        return c

    def r5_0(S, t):
        finale(S, t)
        C(S, (-2.0, -7.0, 14.4), (-1.4, -0.8, mtop(0, -1) + 0.3), 18, 0, 0.01, t)
    shot(c5[0], r5_0)

    def r5_1(S, t):
        finale(S, t)
        hp = ben.head_pos()
        C(S, hp + Vector((-1.6, -4.4, 3.2)), hp + Vector((0, 0, -0.3)), 36, 3, 0.01, t)
    shot(c5[1], r5_1)

    def r5_2(S, t):
        finale(S, t)
        hp = ruby.head_pos()
        C(S, hp + Vector((1.8, -4.4, 3.2)), hp + Vector((0.4, -0.6, -0.4)), 36, -3, 0.01, t)
    shot(c5[2], r5_2)

    def r5_3(S, t):
        finale(S, t)
        C(S, (-5.2, -5.6, 14.4), (1.4, -0.8, mtop(0, -1) + 0.5), 18, 0, 0.01, t)
    shot(c5[3], r5_3)

    def r5_4(S, t):                                 # CU the Dancer asleep at the foot end, neon feet dancing (into "He's not our cousin")
        finale(S, t)
        hp = D["dj"].c.head_pos()
        cam(S, t, c5[4], T["cousin"][3] + 0.1, hp + Vector((-2.2, -5.6, 4.8)), hp + Vector((-2.0, -5.2, 4.6)), hp + Vector((-2.15, -0.6, -0.3)), lens=26)
    shot(c5[4], r5_4)

    # ================= COUSIN: Toby opens one eye, looks at him, closes it again
    cow = T["cousin"]

    def co2(S, t):
        u = t - (cow[3] + 0.1)
        c = finale(S, t, tob_face="oneeye" if 0.12 < u < 0.6 else "sleepy")
        hp = c.head_pos()
        c.headpiv.rotation_euler = (math.radians(-14 * (0.12 < u < 0.6)), 0, math.radians(-10 * (0.12 < u < 0.6)))
        C(S, hp + Vector((0.9, -3.2, 3.4)), hp + Vector((0.0, -0.3, -0.1)), 34, 2, 0.01, t)
    shot(cow[3] + 0.1, co2)

    # ================= NOT FLAT: morning, Mom lowers her camera, impressed / the hole, no wisp
    nw = T["notflat"]

    def n1(S, t):
        finale(S, t, mood="dawn")
        u = clamp((t - nw[1]) / 0.6)
        mom.at(-9.8, 8.6, yaw_to(-9.8, 8.6, -2, -4))
        mom.idle(t, 4, 0.15, armL=(lerp(95, 30, ease(u)), -22), armR=(lerp(95, 30, ease(u)), -22), head=(0, -8, 0))
        mom.face("shocked" if u < 0.6 else "happy")
        mc = D["momcam"]; show(mc, True); mom.hold(mc, "R", (0.45, -0.1, -2.15), (math.pi / 2, 0, 0))
        if 0 <= t - (nw[0] + 0.02) < 0.1:
            set_emit(D["flash"].data.materials[0], 30.0)
            D["flashlight"].location = mom.hand("R") + Vector((1.0, -1.0, 0.5)); D["flashlight"].data.energy = 1800
        hp = mom.head_pos()
        cam(S, t, sp["notflat"][0], nw[1] + 0.12, (-4.6, 2.6, 7.4), (-4.9, 3.0, 7.2), hp + Vector((0, 0, -1.0)), lens=30)
    shot(sp["notflat"][0] - 0.005, n1)

    def n2(S, t):                                   # payoff: the tower tall and full, all four asleep side by side
        finale(S, t, mood="dawn")
        D["tape_on"] = False; D["wispa"] = 0.0
        cam(S, t, nw[1] + 0.12, sp["notflat"][1], (5.2, -5.6, 14.4), (4.8, -5.2, 14.4), (-1.4, -0.8, mtop(0, -1) + 0.6), (-1.6, -0.8, mtop(0, -1) + 0.7), lens=18)
    shot(nw[1] + 0.12, n2)

    # ================= LOOP: they all slept on mine -> CU Toby nods -> frame 0
    lw = T["loop"]

    def l1(S, t):                                   # payoff total: the tower, all four asleep on top, faces up
        finale(S, t, mood="dawn")
        top = mtop(0, -1.0)
        cam(S, t, sp["loop"][0], lw[4], (-7.4, -8.6, 14.4), (-7.0, -8.2, 14.4), (0.2, -1.8, top - 0.5), lens=16)
    shot(sp["loop"][0] - 0.005, l1)

    def l2(S, t):                                   # "slept on mine.": Toby awake, eyes open, dry look into the camera
        c = finale(S, t, mood="dawn", tob_face="neutral")
        n = math.sin(math.pi * clamp((t - lw[6]) / 0.35))
        c.headpiv.rotation_euler = (math.radians(12 * n), 0, 0)
        hp = c.head_pos()
        cam(S, t, lw[4] - 0.04, lw[6] + 0.5, hp + Vector((0.2, -4.4, 3.2)), hp + Vector((0.1, -3.6, 2.7)), hp + Vector((0.0, -0.3, -0.1)), lens=26)
    shot(lw[4] - 0.04, l2)

    def l3(S, t):                                   # wordless tail: eyes close, one last snore-HUFF lifts the whole tower, hold
        c = finale(S, t, mood="dawn")
        top = mtop(0, -1.0)
        cam(S, t, lw[6] + 0.5, S.total - 0.3, (6.0, -6.4, 14.4), (5.6, -6.0, 14.4), (-1.6, -0.8, top + 0.4), (-1.6, -0.8, top + 0.6), lens=17)
    shot(lw[6] + 0.5, l3)

    def l4(S, t):                                   # whip into frame 0 (beds full, flat mattress, the hiss): the video loops
        D["ms"] = FLAT
        frame0(S, t, 0.0)
        u = eout(clamp((t - (S.total - 0.3)) / 0.26))
        C(S, F0P0 + Vector((2.5, 0, 0.6)) * (1 - u), F0G + Vector((9.0, 0, 3.0)) * (1 - u), 26, 28 * (1 - u), 0.0, t)
    shot(S.total - 0.3, l4)

    shots.sort(key=lambda x: x[0])
    return shots


def toby_at_lr(x, y, yaw, face):
    c = D["toby"]; c.at(x, y, yaw); c.face(face); return c


# =============================================================================== frame
def frame(S, t):
    reset(S, t)
    D["ms"] = mstate(t)
    fn = D["shots"][0][1]
    for t0, f in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    if D.get("mattress_on", True) and D.get("room") == "LR":
        apply_mattress(t)
    else:
        for rb in D["tiers"]: rb.o.hide_render = True
        if D.get("room") != "LR" or not D.get("mattress_on", True):
            show(D["hole"], False); show(D["tape"], False)
            for o in D["wisp"]: o.hide_render = True
    apply_mood()
    apply_key()
