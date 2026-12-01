"""Static zap – 3D scenes (Agent 2, Animator). Shot list with times: ANIMATOR.md.

World layout (studs, +z up). Most cameras look +y.
  H   Toby's front HALLWAY  x = 0      inside x -10..10, y -12..6, ceiling z 11. Back wall (y 6): FRONT DOOR x -2.2..2.2 (wreath + brass
                                       knob on both faces), sidelight x 2.8..3.8, window x 5..9 (snowy yard + Dancer). Left: stairs with a
                                       METAL RAIL (newel post at y -5.6). Right wall: COAT HOOKS (y -8.5..-3.5) over a bench + laundry basket,
                                       CLOSET door (y 0.2..3.8). Long RED runner rug x -2.1..2.1.
      Outside (y > 6.25): snowy yard, MAILBOX (6, 16.6), sidewalk y 18..21, road y 21..31, houses across (fronts y 37, NEIGHBOUR x -14).
  SC  SCHOOL  x = 200                  classroom x 188..212, y -10..8 (chalkboard, desks, doorway x 203..207 in the back wall);
                                       corridor behind it y 8..15 with lockers on y 15 (Jay poses there, the Dancer dances in it).
  LR  LIVING ROOM  x = -200            x -212..-188, y -10..10. Christmas tree (-192.5, 6.5), presents, couch on the left wall,
                                       big GREEN rug x -206..-194, y -5..5 (the glitter lands here), back window x -209..-201.
Fixed cast (cast.py): Toby ("I"), Jay, Dancer (ALWAYS dancing somewhere). Mom, Dad and 6 townies are this clip's extras.

SYSTEMS (all in this file, no engine changes):
  Spark      blue emissive zigzag bolt (+ branches, contact star, blue lamp) from a FINGERTIP to a knob / rail / hook / mailbox /
             ear / high-five hand only. 0.27 s = 3-4 frames. Never near sockets, cables, appliances or the tree lights.
  HairUp     hair spikes under the hat; the hat rides on top (Toby, Jay, Dad, Mom's bun). Toby's lift follows one global timeline.
  Flakes     one mesh of many small emissive glitter flakes (gold/silver/red) moved every frame: the wave from the jar, resting on the rug,
             swirling round the broom, jumping onto rolling Toby, puffs at the high fives.
  glitter_mat  sparkly version of any colour (voronoi speckles that twinkle, amount 0..1) for Toby's clothes after the roll.
  Spots      mirror-ball light spots: emissive discs on walls/ceiling/floor, rays from Toby's chest, slowly spinning.
"""
from blox import *
from cast import Toby, Jay, Dancer, Townie, dance
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

D = {}
GREEN, GREEN_D, MUSTARD, SKIN = "#2F7A47", "#24613A", "#E0A526", "#F5CDA6"
ASPH, CONC, SNOW = "#3B3F4A", "#B9B7B1", "#EEF3F8"
RUGRED, RUGGREEN = "#C42F2F", "#2E8A4E"
SPARKC = "#55C8FF"
BRASS = "#D9A93A"
LX, SX = -200.0, 200.0
KNOB = Vector((1.5, 5.62, 3.6))          # front doorknob (inside face)
KNOB_OUT = Vector((1.5, 6.62, 3.6))
CLOSET_KNOB = Vector((9.5, 3.3, 3.6))
MAILBOX = Vector((6.0, 16.6, 0.0))
NB_KNOB = Vector((-13.0, 36.6, 3.6))     # neighbour's doorknob (across the street, door faces -y)
HOOKS_Y = (-8.0, -6.8, -5.6, -4.4)
HOOK_Z = 5.5
BASKET = Vector((9.05, -7.3, 2.9))
RUG = (LX - 6.0, LX + 6.0, -5.0, 5.0)   # green rug x0 x1 y0 y1
NSTRIP = 12
ROLL_Y = 0.0


def rail_z(y):
    """Height of the stair handrail (x = -5.8) at y."""
    return 3.6 + (y + 5.6) * (7.0 / 10.5)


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


def gable(xc, yc, w, d, z0, rh, m, name="roof"):
    hw, hd = w / 2, d / 2
    v = [(xc - hw, yc - hd, z0), (xc + hw, yc - hd, z0), (xc + hw, yc + hd, z0), (xc - hw, yc + hd, z0),
         (xc - hw, yc, z0 + rh), (xc + hw, yc, z0 + rh)]
    f = [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
    return mesh_obj(v, f, m, name)


def wall_holes(y, x0, x1, h, holes, cin, cout, inward=-1, name="wall"):
    """Wall at y between x0..x1, inner skin on the `inward` side. holes = [(hx0, hx1, hz0, hz1)]."""
    xs = sorted({x0, x1} | {v for hx0, hx1, _, _ in holes for v in (hx0, hx1)})
    pin, pout = [], []
    for xa, xb in zip(xs, xs[1:]):
        cuts = sorted([(hz0, hz1) for hx0, hx1, hz0, hz1 in holes if hx0 <= xa and xb <= hx1])
        zs = [0.0]
        for hz0, hz1 in cuts: zs += [hz0, hz1]
        zs.append(h)
        for za, zb in zip(zs[0::2], zs[1::2]):
            if zb - za < 1e-3: continue
            pin.append(box((xb - xa, 0.25, zb - za), ((xa + xb) / 2, y + inward * 0.125, (za + zb) / 2), cin, 0.0))
            pout.append(box((xb - xa, 0.25, zb - za), ((xa + xb) / 2, y - inward * 0.125, (za + zb) / 2), cout, 0.0))
    return join(pin, name + "_in"), join(pout, name + "_out")


def frame_hole(x0, x1, z0, z1, y, col="#FFFFFF", th=0.3, cross=False, name="wframe"):
    p = [bx(x0 - th, x1 + th, y - 0.3, y + 0.3, z0 - th, z0, col, 0.03), bx(x0 - th, x1 + th, y - 0.3, y + 0.3, z1, z1 + th, col, 0.03),
         bx(x0 - th, x0, y - 0.3, y + 0.3, z0, z1, col, 0.03), bx(x1, x1 + th, y - 0.3, y + 0.3, z0, z1, col, 0.03)]
    if cross:
        xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
        p += [bx(xm - 0.08, xm + 0.08, y - 0.1, y + 0.1, z0, z1, col, 0.0), bx(x0, x1, y - 0.1, y + 0.1, zm - 0.08, zm + 0.08, col, 0.0)]
    return join(p, name)


def wmat(o):
    m = o.matrix_basis.copy(); p = o.parent
    while p is not None:
        m = p.matrix_basis @ m; p = p.parent
    return m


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
    D["skym"].append((ins[0], ins[1]))


def bloom():
    """Compositor glare (bloom): sparks, glitter, tree lights and spots glow. Falls back silently."""
    try:
        sc = bpy.context.scene
        ng = bpy.data.node_groups.new("bloom", "CompositorNodeTree")
        sc.compositing_node_group = ng
        N = ng.nodes; L = ng.links
        rl = N.new("CompositorNodeRLayers"); gl = N.new("CompositorNodeGlare"); out = N.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        gl.inputs["Type"].default_value = "Bloom"
        gl.inputs["Threshold"].default_value = 1.0
        gl.inputs["Strength"].default_value = 0.7
        gl.inputs["Size"].default_value = 0.55
        L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], out.inputs[0])
        sc.render.use_compositing = True
    except Exception as e:
        print("[static-zap] no bloom:", e)


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy)); return l


ROOMS = {"H": ((-9.4, 9.4), (-11.4, 5.4), (0.5, 10.4)),
         "SC": ((SX - 11.4, SX + 11.4), (-30.0, 7.4), (0.5, 10.4)),
         "COR": ((SX - 11.4, SX + 25.4), (8.4, 14.4), (0.5, 10.4)),
         "LR": ((LX - 11.4, LX + 11.4), (-9.4, 9.4), (0.5, 10.4))}


def C(S, p, g, lens=30, roll=0.0, shake=0.0, t=0.0):
    p = Vector(p)
    r = ROOMS.get(D.get("room"))
    if r:
        p.x = clamp(p.x, *r[0]); p.y = clamp(p.y, *r[1]); p.z = clamp(p.z, *r[2])
    S.cam(p, Vector(g), lens, roll=roll, shake=shake, t=t)
    D["tgt"] = Vector(g)
    D["camargs"] = (p, Vector(g), lens, roll, shake, t)


def apply_kick(S):
    """Camera jolt of this frame's ZAPs (applied after the shot, so the POV hand jolts with the frame)."""
    k = D.get("kick", 0.0)
    if not k or not D.get("camargs"): return
    p, g, lens, roll, shake, t = D["camargs"]
    f = (g - p).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    p = p + r * (0.9 * k * math.sin(t * 90)) + u * (0.7 * k * math.cos(t * 77)) + f * 1.2 * k
    S.cam(p, g, lens, roll=roll + 55 * k * math.sin(t * 61), shake=shake, t=t)


def cam(S, t, t0, t1, p0, p1, g0, g1=None, lens=30, lens1=None, shake=0.0, roll=0.0, roll1=None):
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = 0.5 * u + 0.5 * ease(u)
    p = Vector(p0).lerp(Vector(p1), u); g = Vector(g0).lerp(Vector(g0 if g1 is None else g1), u)
    C(S, p, g, lerp(lens, lens1 or lens, u), lerp(roll, roll if roll1 is None else roll1, u), shake, t)


def cam_face(S, t, c, dist, lens=40, t0=0.0, t1=1.0, push=0.0, up=0.15, side=0.0, dz=-0.35, shake=0.015, roll=0.0):
    hp = c.head_pos(); fd = c.face_dir(); fd.z = 0; fd.normalize()
    sv = fd.cross(Vector((0, 0, 1)))
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = 0.5 * u + 0.5 * ease(u)
    d = dist - push * u
    C(S, hp + fd * d + Vector((0, 0, up)) + sv * side, hp + Vector((0, 0, dz)) + sv * side * 0.35, lens, roll, shake, t)


def bump(t, t0, k=9.0, a=0.06):
    return a * math.exp(-max(0.0, t - t0) * k) * (t >= t0)


def kick(t, t0, a=0.12):
    """Small camera jolt on a ZAP (decays in ~0.25 s)."""
    D["kick"] = max(D.get("kick", 0.0), bump(t, t0, 14, a))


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


def tip(c, side="R", along=2.37):
    sh = c.shR if side == "R" else c.shL
    return c._chain(c.root, c.hip, sh) @ Vector((0, 0, -along))


def stand_reach(c, side, P, yaw, gap=0.4, along=2.37):
    """Place figure c (facing yaw) so that its straight arm points at P with the fingertip `gap` short of it."""
    P = Vector(P)
    dz = 3.95 - P.z
    dh = math.sqrt(max(0.3, (along + gap) ** 2 - dz * dz))
    f = fvec(yaw)
    sx = 1.5 if side == "R" else -1.5
    a = math.radians(yaw)
    off = Vector((sx * math.cos(a), sx * math.sin(a), 0))
    root = Vector((P.x, P.y, 0)) - f * dh - off
    c.at(root.x, root.y, yaw)
    return root


def star_mesh(R, r, th, m, name, points=4):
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


def face_cam(o, S, p, extra_rot=0.0):
    camp = S.camera.matrix_basis.translation
    d = camp - Vector(p)
    if d.length < 1e-4: return
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('-Y', 'Z') @ Quaternion((0, 1, 0), extra_rot)


# =============================================================================== SPARKS
class Spark:
    """Blue cartoon spark: zigzag bolt + 2 branches + contact star + blue lamp. New zigzag every frame."""
    NS = 7

    def __init__(self, name):
        m = D["spark_m"]; mc = D["sparkcore_m"]
        self.main = [cyl(1, 1, (0, 0, -80), m, 6, 0.0, name=f"{name}_s{i}") for i in range(self.NS)]
        self.br = [cyl(1, 1, (0, 0, -80), m, 6, 0.0, name=f"{name}_b{i}") for i in range(6)]
        self.star = star_mesh(1.0, 0.2, 0.03, mc, f"{name}_star", 4)
        self.star2 = star_mesh(0.7, 0.16, 0.03, mc, f"{name}_star2", 4)
        self.lamp = point_light((0, 0, -80), "#6FCBFF", 0, 0.2)
        self.hide()

    def hide(self):
        for o in self.main + self.br + [self.star, self.star2]: o.hide_render = True
        self.lamp.data.energy = 0.0

    def set(self, S, p0, p1, age, size=1.0, dur=0.27, seed=0):
        if not (0.0 <= age < dur):
            self.hide(); return
        p0, p1 = Vector(p0), Vector(p1)
        fr = int((age + 1e-4) * 12)
        rs = random.Random(seed * 131 + fr * 17)
        camp = S.camera.matrix_basis.translation
        d = p1 - p0; L = max(0.05, d.length)
        side = d.cross(camp - p0)
        if side.length < 1e-4: side = d.cross(Vector((0, 0, 1)))
        side.normalize()
        k = 1.0 if age < dur * 0.6 else 1.0 - (age - dur * 0.6) / (dur * 0.4)
        amp = min(0.55, 0.22 * L + 0.08) * size
        pts = [p0]
        for i in range(1, self.NS):
            u = i / self.NS
            pts.append(p0.lerp(p1, u) + side * amp * (1 if i % 2 else -1) * rs.uniform(0.5, 1.0)
                       + d.cross(side).normalized() * amp * 0.4 * rs.uniform(-1, 1))
        pts.append(p1)
        th = 0.085 * size * (0.6 + 0.4 * k)
        for i, s in enumerate(self.main):
            place_between(s, pts[i], pts[i + 1], th); s.hide_render = False
        # cartoon burst: three kinked rays out of the contact point, in the screen plane
        n2 = (camp - p1).cross(side).normalized()
        a0 = rs.uniform(0, 6.28)
        for b in range(3):
            a = a0 + b * 2.09 + rs.uniform(-0.3, 0.3)
            dr = side * math.cos(a) + n2 * math.sin(a)
            dr2 = side * math.cos(a + 0.6) + n2 * math.sin(a + 0.6)
            q0 = p1 + dr * 0.12 * size; q1 = q0 + dr * 0.38 * size; q2 = q1 + dr2 * 0.3 * size
            for j, (qa, qb) in enumerate(((q0, q1), (q1, q2))):
                o = self.br[b * 2 + j]; place_between(o, qa, qb, th * 0.8); o.hide_render = False
        s = (0.28 + 0.3 * size) * (0.7 + 0.3 * math.sin(fr * 2.1)) * k
        self.star.location = p1 + (camp - p1).normalized() * 0.2
        face_cam(self.star, S, p1, fr * 0.7); self.star.scale = (s, s, s); self.star.hide_render = False
        s2 = s * 0.6
        self.star2.location = p0 + (camp - p0).normalized() * 0.15
        face_cam(self.star2, S, p0, -fr * 0.9); self.star2.scale = (s2, s2, s2); self.star2.hide_render = False
        self.lamp.location = p0.lerp(p1, 0.5) + (camp - p1).normalized() * 0.4
        self.lamp.data.energy = 45 * size * k


def zap(S, t, t_zap, p0, p1, size=1.0, slot=0, cam_kick=0.12, text=False, dur=0.27):
    """One ZAP: spark from p0 (fingertip) to p1 (target) at t_zap, + camera kick, + optional 3D 'ZAP!'."""
    age = t - t_zap
    if 0 <= age < dur:
        D["zapq"].append((slot, Vector(p0), Vector(p1), age, size, dur, int(t_zap * 100)))
    if cam_kick: kick(t, t_zap, cam_kick)
    if text and age >= -0.01 and t_zap >= D.get("zaptext", -9):
        D["zaptext"] = t_zap; D["zaptext_p"] = Vector(p1); D["zaptext_s"] = 0.15 * max(1.0, size / 1.5)


def apply_zaptext(S, t):
    t0 = D.get("zaptext", -9)
    o = D["ztxt"]
    u = (t - t0) / 0.12
    if t0 < -1 or not (0 <= t - t0 < 0.55):
        show(o, False); return
    show(o, True)
    cm = S.camera; M = cm.matrix_basis
    P = D["zaptext_p"]; cp = M.translation
    d = (P - cp).length
    hfr = d * 18.0 / cm.data.lens
    up = M.to_3x3() @ Vector((0, 1, 0)); right = M.to_3x3() @ Vector((1, 0, 0))
    o.location = P + up * (0.3 * hfr) - right * (0.22 * hfr) + (cp - P).normalized() * 1.0
    o.rotation_mode = 'XYZ'; o.rotation_euler = cm.rotation_euler.copy()
    o.rotation_euler.rotate_axis('Z', math.radians(-8 + 4 * math.sin(t * 30)))
    s = D.get("zaptext_s", 0.15) * hfr * (0.55 + 0.45 * back(u) if u < 1 else 1.0)
    o.scale = (s, s, s)


# =============================================================================== HAIR STANDING UP
class HairUp:
    """Spiky hair column under the hat; the hat rides on top. lift 0 = normal."""

    def __init__(self, c, col, lift_pred, n=3, base=1.15):
        hp = c.headpiv
        self.c = c
        self.lifted = [o for o in hp.children if o is not c.head and lift_pred(o)]
        self.base = {o.name: o.location.z for o in self.lifted}
        parts = []
        for i in range(n):
            for j in range(n):
                x = (i - (n - 1) / 2) * 0.42; y = (j - (n - 1) / 2) * 0.4
                parts.append(cone(0.31, 0.02, 1.0, (x, y, 0.5), col, 6, rot=(0.14 * (j - 1), -0.14 * (i - 1), 0.4 * i + j)))
        o = join(parts, c.name + "_spikes")
        recenter(o, (0, 0, 0)); o.parent = hp; o.location = (0, 0.02, base)
        self.spk = o; self.set(0.0)

    def set(self, lift, t=0.0):
        lift = max(0.0, lift)
        jit = 0.04 * math.sin(t * 47) if lift > 0.3 else 0.0
        for o in self.lifted:
            o.location.z = self.base[o.name] + lift + jit
        show(self.spk, lift > 0.05)
        self.spk.scale = (1.0 + 0.08 * min(1, lift), 1.0, max(0.05, lift + 0.25 + jit))


# =============================================================================== GLITTER
def glitter_mat(base_hex, name, dens=0.24, emit=7.0):
    """Original colour + gold/silver twinkling speckles. D['gl_amt'][name] = (threshold node, mix node); D['gl_w'] = W inputs."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.28; b.inputs["Metallic"].default_value = 0.35
    tc = N.new("ShaderNodeTexCoord")
    vo = N.new("ShaderNodeTexVoronoi"); vo.voronoi_dimensions = '4D'
    vo.inputs["Scale"].default_value = 7.5
    L.new(tc.outputs["Object"], vo.inputs["Vector"])
    lt = N.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = dens
    L.new(vo.outputs["Distance"], lt.inputs[0])
    gt = N.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.45
    sepc = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], sepc.inputs[0]); L.new(sepc.outputs[0], gt.inputs[0])
    mx_s = N.new("ShaderNodeMix"); mx_s.data_type = 'RGBA'
    ins = [i for i in mx_s.inputs if i.type == 'RGBA']
    ins[0].default_value = (*srgb("#E8EEF8"), 1); ins[1].default_value = (*srgb("#FFC531"), 1)
    L.new(gt.outputs[0], mx_s.inputs[0])
    speck = [o for o in mx_s.outputs if o.type == 'RGBA'][0]
    # base: original colour, slightly gold tinted (amount node)
    mx_b = N.new("ShaderNodeMix"); mx_b.data_type = 'RGBA'
    ib = [i for i in mx_b.inputs if i.type == 'RGBA']
    ib[0].default_value = (*srgb(base_hex), 1); ib[1].default_value = (*srgb("#E8B640"), 1)
    mx_b.inputs[0].default_value = 0.0
    mx_c = N.new("ShaderNodeMix"); mx_c.data_type = 'RGBA'
    ic = [i for i in mx_c.inputs if i.type == 'RGBA']
    L.new([o for o in mx_b.outputs if o.type == 'RGBA'][0], ic[0]); L.new(speck, ic[1]); L.new(lt.outputs[0], mx_c.inputs[0])
    L.new([o for o in mx_c.outputs if o.type == 'RGBA'][0], b.inputs["Base Color"])
    L.new(speck, b.inputs["Emission Color"])
    em = N.new("ShaderNodeMath"); em.operation = 'MULTIPLY'; em.inputs[1].default_value = emit
    L.new(lt.outputs[0], em.inputs[0]); L.new(em.outputs[0], b.inputs["Emission Strength"])
    m.diffuse_color = (*srgb(base_hex), 1)
    D["gl_amt"][name] = (lt, mx_b, dens)
    D["gl_w"].append(vo.inputs["W"])
    return m


def gl_set(m, amt):
    lt, mx_b, dens = D["gl_amt"][m.name]
    lt.inputs[1].default_value = dens * clamp(amt)
    mx_b.inputs[0].default_value = 0.3 * clamp(amt)


class Glitterable:
    """Swap the materials of some objects to their glitter versions (amount 0..1)."""

    def __init__(self, objs, key, dens=0.24, emit=7.0):
        self.items = []
        for i, o in enumerate(objs):
            if o.type != 'MESH' or not o.data.materials: continue
            m0 = o.data.materials[0]
            h = "#%02X%02X%02X" % tuple(int(round(_tos(v) * 255)) for v in m0.diffuse_color[:3])
            gm_ = glitter_mat(h, f"gl_{key}_{i}", dens, emit)
            self.items.append((o, m0, gm_))

    def set(self, amt):
        for o, m0, gm_ in self.items:
            if amt <= 0.01:
                o.data.materials[0] = m0
            else:
                o.data.materials[0] = gm_; gl_set(gm_, amt)


def disco_mat(name="disco", scale=5.5):
    """Mirror-ball tiles: square silver tiles (a few gold), dark grout, every tile flashes now and then (D['disco_t'] drives it)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Metallic"].default_value = 0.85; b.inputs["Roughness"].default_value = 0.14
    tc = N.new("ShaderNodeTexCoord")
    vo = N.new("ShaderNodeTexVoronoi"); vo.distance = 'CHEBYCHEV'; vo.inputs["Scale"].default_value = scale
    vo.inputs["Randomness"].default_value = 0.0
    L.new(tc.outputs["Object"], vo.inputs["Vector"])
    ve = N.new("ShaderNodeTexVoronoi"); ve.distance = 'CHEBYCHEV'; ve.feature = 'DISTANCE_TO_EDGE'
    ve.inputs["Scale"].default_value = scale; ve.inputs["Randomness"].default_value = 0.0
    L.new(tc.outputs["Object"], ve.inputs["Vector"])
    sep = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], sep.inputs[0])
    # tile colour: silver light..bright, ~15 % gold
    mxs = N.new("ShaderNodeMix"); mxs.data_type = 'RGBA'
    i_s = [i for i in mxs.inputs if i.type == 'RGBA']
    i_s[0].default_value = (*srgb("#AEB8C8"), 1); i_s[1].default_value = (*srgb("#F6F9FF"), 1)
    L.new(sep.outputs[0], mxs.inputs[0])
    gold = N.new("ShaderNodeMath"); gold.operation = 'GREATER_THAN'; gold.inputs[1].default_value = 0.85
    L.new(sep.outputs[1], gold.inputs[0])
    mxg = N.new("ShaderNodeMix"); mxg.data_type = 'RGBA'
    i_g = [i for i in mxg.inputs if i.type == 'RGBA']
    L.new([o for o in mxs.outputs if o.type == 'RGBA'][0], i_g[0]); i_g[1].default_value = (*srgb("#FFD45A"), 1)
    L.new(gold.outputs[0], mxg.inputs[0])
    tile = [o for o in mxg.outputs if o.type == 'RGBA'][0]
    # grout
    gr = N.new("ShaderNodeMath"); gr.operation = 'LESS_THAN'; gr.inputs[1].default_value = 0.07
    L.new(ve.outputs["Distance"], gr.inputs[0])
    mxk = N.new("ShaderNodeMix"); mxk.data_type = 'RGBA'
    i_k = [i for i in mxk.inputs if i.type == 'RGBA']
    L.new(tile, i_k[0]); i_k[1].default_value = (*srgb("#3A3E48"), 1); L.new(gr.outputs[0], mxk.inputs[0])
    L.new([o for o in mxk.outputs if o.type == 'RGBA'][0], b.inputs["Base Color"])
    # flashing tiles: fract(blue + t) > 0.88
    add = N.new("ShaderNodeMath"); add.operation = 'ADD'; L.new(sep.outputs[2], add.inputs[0])
    fr = N.new("ShaderNodeMath"); fr.operation = 'FRACT'; L.new(add.outputs[0], fr.inputs[0])
    fl = N.new("ShaderNodeMath"); fl.operation = 'GREATER_THAN'; fl.inputs[1].default_value = 0.86
    L.new(fr.outputs[0], fl.inputs[0])
    ng = N.new("ShaderNodeMath"); ng.operation = 'SUBTRACT'; ng.inputs[0].default_value = 1.0; L.new(gr.outputs[0], ng.inputs[1])
    fl2 = N.new("ShaderNodeMath"); fl2.operation = 'MULTIPLY'; L.new(fl.outputs[0], fl2.inputs[0]); L.new(ng.outputs[0], fl2.inputs[1])
    es = N.new("ShaderNodeMath"); es.operation = 'MULTIPLY_ADD'; es.inputs[1].default_value = 9.0; es.inputs[2].default_value = 0.45
    L.new(fl2.outputs[0], es.inputs[0])
    L.new(es.outputs[0], b.inputs["Emission Strength"])
    L.new(tile, b.inputs["Emission Color"])
    m.diffuse_color = (*srgb("#DDE3EE"), 1)
    D["disco_t"].append(add.inputs[1])
    return m


class DiscoSkin:
    """Swap objects to the mirror-tile material (on) or leave them alone (off)."""

    def __init__(self, objs, m):
        self.objs = [o for o in objs if o.type == 'MESH' and o.data.materials]; self.m = m

    def set(self, on):
        if on:
            for o in self.objs: o.data.materials[0] = self.m


def _tos(x):
    x = max(0.0, min(1.0, x)); return x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055


class Flakes:
    """n tiny emissive quads (gold/silver/red) in ONE mesh; set(P) moves them (P = (n,3) array, NaN rows = hidden)."""

    def __init__(self, n, name, size=0.13, seed=3):
        rs = np.random.RandomState(seed)
        self.n = n; self.size = size
        u = rs.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]
        v = np.cross(u, rs.normal(size=(n, 3))); v /= np.linalg.norm(v, axis=1)[:, None]
        self.u, self.v = u, v
        self.ph = rs.uniform(0, 6.28, n); self.spin = rs.uniform(4, 11, n) * rs.choice([-1, 1], n)
        self.r = rs.uniform(0, 1, (n, 4))          # free randoms for the motion functions
        verts = np.zeros((n * 4, 3)); faces = [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]
        me = bpy.data.meshes.new(name); me.from_pydata(verts.tolist(), [], faces); me.update()
        for m in (D["fl_gold"], D["fl_silver"], D["fl_red"]): me.materials.append(m)
        mi = np.where(self.r[:, 0] < 0.5, 0, np.where(self.r[:, 0] < 0.85, 1, 2))
        me.polygons.foreach_set("material_index", mi.astype(np.int32)); me.update()
        self.me = me
        self.o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(self.o)
        self.hide()

    def hide(self):
        self.o.hide_render = True

    def set(self, P, t, scale=1.0):
        P = np.asarray(P, dtype=np.float64)
        hid = np.isnan(P[:, 0])
        if hid.all():
            self.hide(); return
        P = np.where(hid[:, None], np.array([0, 0, -80.0]), P)
        a = self.ph + self.spin * t
        ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]
        e1 = (ca * self.u + sa * self.v) * self.size * scale
        e2 = (-sa * self.u + ca * self.v) * self.size * scale * 0.8
        V = np.stack([P + e1, P + e2, P - e1, P - e2], axis=1).reshape(-1, 3)
        self.me.vertices.foreach_set("co", V.astype(np.float32).ravel()); self.me.update()
        self.o.hide_render = False


# =============================================================================== MIRROR-BALL SPOTS
SPOT_BOX = {"H": ((-9.85, 9.85), (-11.85, 5.85), (0.04, 10.95)), "LR": ((LX - 11.85, LX + 11.85), (-9.85, 9.85), (0.04, 10.95))}


def build_spots(n=70):
    cols = [uniq(c, 0.3, 4.0) for c in ("#FFC830", "#FFFFFF", "#FF5AC0", "#40B8FF", "#A070FF")]
    rs = random.Random(9)
    D["spots"] = []
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n; r = math.sqrt(1 - z * z); a = ga * i
        d = Vector((r * math.cos(a), r * math.sin(a), z * 0.85 + 0.15)).normalized()
        o = cyl(1.0, 0.02, (0, 0, -80), cols[i % len(cols)], 12, 0.0, name=f"spot{i}")
        o.rotation_mode = 'QUATERNION'
        D["spots"].append((o, d, rs.uniform(0.34, 0.55)))
    hide_spots()


def hide_spots():
    for o, d, r in D["spots"]: o.hide_render = True


def apply_spots(centre, t, key, amt=1.0):
    (x0, x1), (y0, y1), (z0, z1) = SPOT_BOX[key]
    rot = Matrix.Rotation(t * 0.55, 3, 'Z') @ Matrix.Rotation(0.18 * math.sin(t * 0.7), 3, 'X')
    c = Vector(centre)
    for o, d0, r in D["spots"]:
        d = rot @ d0
        best = None
        for ax, lo, hi in ((0, x0, x1), (1, y0, y1), (2, z0, z1)):
            if abs(d[ax]) < 1e-4: continue
            for plane in (lo, hi):
                s = (plane - c[ax]) / d[ax]
                if s <= 0.3: continue
                q = c + d * s
                ok = all((lo2 - 1e-3 <= q[a2] <= hi2 + 1e-3) for a2, (lo2, hi2) in enumerate(((x0, x1), (y0, y1), (z0, z1))) if a2 != ax)
                if ok and (best is None or s < best[0]):
                    n = Vector((0, 0, 0)); n[ax] = 1.0
                    best = (s, q, n)
        if best is None or amt <= 0.01:
            o.hide_render = True; continue
        s, q, n = best
        o.location = q; o.rotation_quaternion = n.to_track_quat('Z', 'Y')
        rr = r * (0.6 + 0.08 * s) * amt
        o.scale = (rr, rr * (1.0 + 0.25 * abs(d.z)), 1.0); o.hide_render = False


# =============================================================================== POV hands (green hoodie sleeve, real fingers)
def build_pov():
    """Pivot = FINGERTIP (point hand) / palm centre (open hand). Sleeve runs along +z toward the shoulder (off-frame)."""
    D["pov"] = {}
    for sd in ("L", "R"):
        sx = 1 if sd == "R" else -1
        # pointing hand: index finger out along -z, other fingers curled under (-y), thumb on the inside
        p = empty((0, 0, -80), name="povp_" + sd); p.rotation_mode = 'QUATERNION'
        box((0.17, 0.17, 0.46), (0, 0, 0.23), SKIN, 0.05, parent=p)                     # index finger
        box((0.6, 0.3, 0.62), (sx * 0.2, 0.02, 0.72), SKIN, 0.09, parent=p)            # palm
        box((0.44, 0.26, 0.3), (sx * 0.27, -0.2, 0.52), SKIN, 0.08, parent=p)          # curled fingers
        box((0.17, 0.17, 0.4), (sx * -0.12, -0.12, 0.66), SKIN, 0.05, rot=(0.0, sx * 0.5, 0), parent=p)   # thumb
        box((0.7, 0.42, 0.14), (sx * 0.2, 0.0, 1.08), "#FFFFFF", 0.03, parent=p)       # cuff stripe
        box((0.72, 0.46, 6.0), (sx * 0.2, 0.0, 4.15), GREEN, 0.06, parent=p)           # sleeve
        D["pov"]["p" + sd] = p
        # open hand for high fives: palm in the local x/z plane, fingers along -z
        h = empty((0, 0, -80), name="povo_" + sd); h.rotation_mode = 'QUATERNION'
        box((0.66, 0.24, 0.6), (0, 0, 0.0), SKIN, 0.08, parent=h)
        for k in range(4):
            box((0.14, 0.2, 0.42 - 0.05 * abs(k - 1.5)), (-0.24 + k * 0.16, 0, -0.48), SKIN, 0.05, parent=h)
        box((0.16, 0.2, 0.36), (sx * 0.42, 0, -0.08), SKIN, 0.05, rot=(0, sx * -0.7, 0), parent=h)
        box((0.74, 0.3, 0.14), (0, 0, 0.42), "#FFFFFF", 0.03, parent=h)
        box((0.76, 0.5, 6.0), (0, 0, 3.5), GREEN, 0.06, parent=h)
        D["pov"]["o" + sd] = h
    sl = [o for p in D["pov"].values() for o in p.children if o.data.materials[0] is mat(GREEN)]
    D["pov_gl"] = Glitterable(sl, "pov")
    D["pov_disco"] = DiscoSkin(sl, D["disco_m"])
    show_pov(False)


def show_pov(on):
    for p in D["pov"].values(): show(p, on)


def pov_point(S, side, fingertip, spread=1.6, down=2.6, back=0.0):
    """Pointing POV hand with its fingertip at `fingertip`."""
    M = S.camera.matrix_basis
    sh = M @ Vector(((-spread if side == "L" else spread), -down, back))
    end = Vector(fingertip)
    d = (sh - end).normalized()
    a = D["pov"]["p" + side]; show(a, True)
    a.rotation_quaternion = d.to_track_quat('Z', 'Y')
    a.location = end
    return end


def pov_open(S, side, palm, spread=1.3, down=2.4):
    """Open POV hand (high five), palm facing away from the camera."""
    M = S.camera.matrix_basis
    sh = M @ Vector(((-spread if side == "L" else spread), -down, 0.6))
    palm = Vector(palm)
    z = (sh - palm).normalized()
    x = (M.to_3x3() @ Vector((1, 0, 0))); x = (x - z * x.dot(z)).normalized()
    y = z.cross(x)
    R = Matrix((x, y, z)).transposed()
    h = D["pov"]["o" + side]; show(h, True)
    h.rotation_quaternion = R.to_quaternion(); h.location = palm
    return palm


# =============================================================================== build
def build(S):
    global D
    D = S.data
    D.update(skym=[], lights={}, gl_amt={}, gl_w=[], pops=[], disco_t=[])
    sun, area = lighting("day")
    area.data.energy = 0.0
    D["sun"] = sun
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    world_sky()
    bpy.context.scene.camera.data.clip_start = 0.05
    D["spark_m"] = mat("#1E9BFF", 0.3, emit=4.5)
    D["sparkcore_m"] = mat("#4FB8FF", 0.3, emit=5.0)
    D["fl_gold"] = mat("#FFC531", 0.25, emit=7.0, metal=0.5)
    D["fl_silver"] = mat("#EEF4FF", 0.25, emit=6.0, metal=0.5)
    D["fl_red"] = mat("#FF3B3B", 0.25, emit=5.0)
    D["brass_m"] = mat(BRASS, 0.28, metal=0.75)
    D["T"] = times(S)
    build_outside(); build_hall(); build_school(); build_lroom()
    build_cast(); build_props(S); build_pov(); build_spots()
    D["sparks"] = [Spark(f"spark{i}") for i in range(3)]
    D["flakes"] = Flakes(900, "flakes", 0.13, 3)
    D["puff"] = Flakes(80, "puff", 0.12, 7)
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    bloom()
    D["shots"] = make_shots(S)
    n = len(bpy.data.objects)
    print(f"[static-zap] objects: {n}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}  shots: {len(D['shots'])}", flush=True)


def words(S, b):
    return [x["s"] for x in next(sc for sc in S.scenes if sc["beat"] == b)["words"]]


def times(S):
    T = {f"r{i}": words(S, f"refrain{i}") for i in range(1, 6)}
    for b in ("hook", "charge", "zapped", "jayhair", "stuck", "school", "dad", "ban", "bite", "glitter", "tries", "socks",
              "clean", "mom", "loop"):
        T[b] = words(S, b)
    T["span"] = {sc["beat"]: (sc["start"], sc["end"]) for sc in S.scenes}
    r4 = T["r4"]
    T["roll0"], T["roll1"] = r4[2] - 0.02, r4[4] + 0.3
    T["wave0"] = T["glitter"][3] + 0.22          # "dropped" + 0.22: the lid pops, the wave flies
    T["stick"] = T["r2"][4] + 0.02
    return T


# ------------------------------------------------------------------------------- outside (snowy street in front of the hall)
def snowy_pine(x, y, s, P):
    P.append(cyl(0.45 * s, 2.0 * s, (x, y, 1.0 * s), "#5A3A22", 8, 0.0))
    for r, z in ((2.8, 3.0), (2.1, 5.0), (1.3, 6.8)):
        P.append(cone(r * s, 0.0, 2.6 * s, (x, y, z * s), "#24503A", 10))
        P.append(cone(r * s * 0.72, 0.0, 0.9 * s, (x, y, (z + 0.75) * s), SNOW, 10))


def far_home(xc, yf, w, h, wall, roof, P, Wn, door_h=7.0, door="#3E6B8A"):
    """House across the street, front at yf facing -y, tall door (figure scale) at xc."""
    d = 10.0
    P.append(box((w, d, h), (xc, yf + d / 2, h / 2), wall, 0.05))
    P.append(gable(xc, yf + d / 2, w + 1.2, d + 1.6, h - 0.3, 3.6, "#F2F5FA"))
    P.append(bx(xc - 1.3, xc + 1.3, yf - 0.25, yf + 0.02, 0, door_h, door, 0.04))
    P.append(bx(xc - 1.6, xc + 1.6, yf - 0.3, yf - 0.1, door_h, door_h + 0.3, "#FFFFFF", 0.02))
    P.append(bx(xc - 2.6, xc + 2.6, yf - 2.2, yf, 0, 0.4, "#B9B2A6", 0.03))
    for sx in (-1, 1):
        Wn.append(box((2.6, 0.25, 2.4), (xc + sx * w * 0.3, yf - 0.08, h * 0.55), D["win_m"], 0.03))
        P.append(box((3.0, 0.4, 0.25), (xc + sx * w * 0.3, yf - 0.14, h * 0.55 - 1.3), "#FFFFFF", 0.03))
    # small wreath on every door
    P.append(torus(0.6, 0.2, (xc, yf - 0.32, door_h * 0.68), "#2F6B3A", rot=(math.pi / 2, 0, 0)))


def build_outside():
    D["win_m"] = uniq("#FFE3A0", 0.3, emit=1.6)
    floor((280, 150), (0, 40, 0.0), mat(SNOW, 0.8))
    G = [bx(-140, 140, 18.0, 20.6, 0, 0.12, "#C9CCD2"), bx(-140, 140, 21.2, 30.8, 0, 0.1, ASPH),
         bx(-140, 140, 20.6, 21.2, 0, 0.45, SNOW, 0.1), bx(-140, 140, 30.8, 31.4, 0, 0.45, SNOW, 0.1),
         bx(-140, 140, 31.4, 34.0, 0, 0.12, "#C9CCD2"), bx(-1.6, 1.6, 6.25, 18.0, 0, 0.07, "#C9CCD2"),
         bx(-3.2, 3.2, 6.25, 8.6, 0, 0.42, "#B9B2A6", 0.03)]
    G += [box((2.4, 0.3, 0.03), (x, 26.0, 0.11), "#F2D45C", 0.0) for x in range(-130, 131, 6)]
    join(G, "street")
    # Toby's house front (outside skin of the hall's back wall is in build_hall) + roof + porch lights
    EXT = "#BCCDE0"
    P = [bx(-16, -10.25, 6.0, 6.25, 0, 11.3, EXT), bx(10.25, 16, 6.0, 6.25, 0, 11.3, EXT),
         gable(0, -3.0, 33.0, 19.6, 11.3, 5.4, "#F2F5FA"), bx(-16.4, 16.4, 6.25, 6.7, 10.9, 11.4, "#FFFFFF", 0.03)]
    for x in (-13.0, 13.0):
        P += [bx(x - 1.6, x + 1.6, 6.25, 6.5, 3.4, 7.8, "#FFFFFF", 0.03)]
    join(P, "t_house")
    join([box((2.6, 0.22, 3.8), (x, 6.45, 5.6), D["win_m"], 0.03) for x in (-13.0, 13.0)], "t_wins")
    join([box((0.45, 0.4, 0.7), (x, 6.5, 6.2), mat("#FFE6B0", 0.3, emit=4.0), 0.06) for x in (-3.0, 3.0)], "porchlamps")
    # houses across the street (x = -14: the NEIGHBOUR)
    P, Wn = [], []
    for i, (x, w_) in enumerate(((-42, "#F28B82"), (-28, "#FFE08A"), (-14, "#B7E4A0"), (0, "#8EC5FF"), (14, "#D7B5FF"),
                                 (28, "#FFC48A"), (42, "#9EE6E0"))):
        far_home(x, 37.0, 12.0, 9.5 + (i % 2), w_, None, P, Wn)
    join(P, "far_houses"); join(Wn, "far_wins")
    D["nb_knob"] = ball(0.24, NB_KNOB, D["brass_m"], name="nb_knob")
    # trees + bushes + snowman + back rows
    P = []
    for (x, y, s) in ((-22, 12, 1.2), (19, 11, 1.0), (-34, 14, 1.3), (33, 13, 1.1), (-8, 44, 1.4), (8, 46, 1.2), (24, 45, 1.5),
                      (-26, 47, 1.3), (-40, 44, 1.2), (40, 47, 1.4)):
        snowy_pine(x, y, s, P)
    for x in (-9.0, -6.0, 9.4):
        P += [ball(1.2, (x, 7.6, 0.8), "#3F7A44", sx=1.2, sz=0.8), ball(1.05, (x, 7.6, 1.25), SNOW, sx=1.15, sz=0.45)]
    # snowman in the yard
    P += [ball(1.5, (-7.0, 13.0, 1.4), SNOW), ball(1.1, (-7.0, 13.0, 3.6), SNOW), ball(0.8, (-7.0, 13.0, 5.1), SNOW),
          cone(0.13, 0.0, 0.8, (-7.0, 12.0, 5.1), "#F08A24", 8, rot=(math.pi / 2, 0, 0)),
          torus(0.78, 0.18, (-7.0, 13.0, 4.45), "#D8262A"), ball(0.08, (-7.25, 12.3, 5.35), "#222222"), ball(0.08, (-6.75, 12.3, 5.35), "#222222")]
    for x in range(-130, 131, 26):
        if abs(x) < 50: continue
        P += [box((14, 10, 9), (x, 42, 4.5), "#8A96B8", 0.05), gable(x, 42, 15.2, 11.6, 8.7, 3.2, "#F2F5FA")]
    join(P, "out_props")
    # mailbox (6, 16.6): post, body, rounded top, red flag (pivot), snow cap
    M = [bx(5.85, 6.15, 16.45, 16.75, 0, 2.85, "#6B4A2E"), bx(5.5, 6.5, 15.8, 17.4, 2.85, 3.6, "#4A6A8C", 0.08),
         cyl(0.5, 1.6, (6.0, 16.6, 3.6), "#4A6A8C", 20, 0.03, rot=(math.pi / 2, 0, 0)),
         bx(5.45, 6.55, 17.38, 17.48, 2.85, 3.65, "#3E5A78", 0.03)]
    join(M, "mailbox")
    fp = empty((6.56, 16.95, 3.25), name="mb_flag"); fp.rotation_mode = 'XYZ'
    box((0.06, 0.16, 1.0), (0.0, 0.0, 0.45), "#D8262A", 0.02, parent=fp)
    box((0.06, 0.45, 0.32), (0.0, 0.2, 0.85), "#D8262A", 0.02, parent=fp)
    D["mb_flag"] = fp
    D["mb_snow"] = box((1.05, 1.7, 0.3), (6.0, 16.6, 4.2), SNOW, 0.12, name="mb_snow")
    D["puffs"] = [ball(0.35, (0, 0, -80), SNOW, name=f"puff{i}") for i in range(7)]
    addlight("Hout", area_light((0, -10, 40), (0, 22, 0), 9000, 70, "#DCE6FF"))


# ------------------------------------------------------------------------------- H: the hallway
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
        box((0.18 * s, 0.1, 0.55 * s), (sx * 0.15 * s, face * 0.33 * s, -1.2 * s), "#D8262A", 0.04, rot=(0, sx * 0.25, 0), parent=p)
    box((0.24 * s, 0.14, 0.24 * s), (0, face * 0.38 * s, -0.82 * s), "#B3141F", 0.06, parent=p)
    return p


def build_hall():
    WIN, EXT, WAIN = "#F3E2C0", "#BCCDE0", "#3E6B55"
    floor((20.4, 18.4), (0, -3.0, 0.03), planks("#C99A62", "#B9874F"))
    bx(-2.1, 2.1, -11.7, 5.3, 0.03, 0.1, RUGRED, 0.02, name="runner")
    join([bx(-1.85, -1.7, -11.4, 5.0, 0.1, 0.11, "#E8C26A"), bx(1.7, 1.85, -11.4, 5.0, 0.1, 0.11, "#E8C26A")], "runner_b")
    wall_holes(6.0, -10.25, 10.25, 11.0, [(-2.2, 2.2, 0.0, 8.2), (2.8, 3.8, 1.2, 7.6), (5.0, 9.0, 3.0, 8.2)], WIN, EXT, -1, "wall_hback")
    wall_holes(-12.0, -10.25, 10.25, 11.0, [(3.0, 7.0, 0.0, 8.0)], WIN, EXT, 1, "wall_hfront")
    bx(-10.25, -10.0, -12.0, 6.0, 0, 11.0, WIN, name="wall_hl")
    bx(10.0, 10.25, -12.0, 6.0, 0, 11.0, WIN, name="wall_hr")
    bx(-10.3, 10.3, -12.3, 6.3, 11.0, 11.3, "#FFF6E6", name="ceil_h")
    P = [bx(-10.0, -9.86, -12.0, 6.0, 0, 3.0, WAIN), bx(9.86, 10.0, -12.0, 6.0, 0, 3.0, WAIN),
         bx(-10.0, -2.5, 5.62, 5.76, 0, 3.0, WAIN), bx(4.1, 10.0, 5.62, 5.76, 0, 3.0, WAIN),
         bx(-10.0, 2.7, -11.76, -11.62, 0, 3.0, WAIN), bx(7.3, 10.0, -11.76, -11.62, 0, 3.0, WAIN)]
    P += [bx(-10.0, -9.8, -12.0, 6.0, 3.0, 3.2, "#FFFFFF"), bx(9.8, 10.0, -12.0, 6.0, 3.0, 3.2, "#FFFFFF"),
          bx(-10.0, -2.5, 5.56, 5.76, 3.0, 3.2, "#FFFFFF"), bx(4.1, 10.0, 5.56, 5.76, 3.0, 3.2, "#FFFFFF")]
    join(P, "wainscot")
    # glimpse of the warm living room behind the front-wall doorway
    join([bx(2.5, 7.5, -16.5, -12.25, 0.0, 0.03, "#B9874F"), bx(2.0, 8.0, -16.8, -16.5, 0, 11, "#F2D0A0"),
          bx(2.0, 2.3, -16.8, -12.25, 0, 11, "#F2D0A0"), bx(7.7, 8.0, -16.8, -12.25, 0, 11, "#F2D0A0"),
          bx(3.2, 6.8, -16.4, -14.6, 0, 2.4, "#B5473A", 0.15)], "glimpse")
    addlight("H", point_light((5.0, -14.5, 6.0), "#FFC27A", 300, 1.0))
    # front door (closed), panels, frame, wreath + knob on BOTH faces
    bx(-2.2, 2.2, 5.86, 6.14, 0, 8.2, "#8E2B2B", 0.04, name="door")
    P = []
    for fy in (5.8, 6.14):
        for (x0, x1, z0, z1) in ((-1.75, -0.2, 0.7, 3.2), (0.2, 1.75, 0.7, 3.2), (-1.75, -0.2, 6.6, 7.7), (0.2, 1.75, 6.6, 7.7)):
            P.append(bx(x0, x1, fy, fy + 0.06, z0, z1, "#7A2424", 0.02))
    join(P, "door_panels")
    frame_hole(-2.2, 2.2, 0.0, 8.2, 6.0, "#FFFFFF", name="doorframe")
    frame_hole(2.8, 3.8, 1.2, 7.6, 6.0, "#FFFFFF", name="sideframe")
    frame_hole(5.0, 9.0, 3.0, 8.2, 6.0, "#FFFFFF", cross=True, name="winframe")
    bx(4.8, 9.2, 5.3, 5.8, 2.75, 3.0, "#FFFFFF", 0.03, name="sill")
    D["wreath_in"] = wreath((0, 5.5, 5.15), -1, "wreath_in")
    D["wreath_out"] = wreath((0, 6.5, 5.15), 1, "wreath_out")
    for y, sg in ((5.83, -1), (6.17, 1)):
        cyl(0.36, 0.06, (1.5, y, 3.6), D["brass_m"], 20, 0.01, rot=(math.pi / 2, 0, 0))
        cyl(0.09, 0.3, (1.5, y + sg * 0.15, 3.6), D["brass_m"], 10, 0.0, rot=(math.pi / 2, 0, 0))
    D["knob"] = ball(0.28, KNOB, D["brass_m"], name="knob")
    ball(0.28, KNOB_OUT, D["brass_m"], name="knob_out")
    # the knob's cartoon face (bite beat)
    kf = empty(KNOB, name="knobface")
    for sx in (-1, 1):
        ball(0.095, (sx * 0.1, -0.24, 0.08), "#FFFFFF", parent=kf, sy=0.5)
        ball(0.05, (sx * 0.1 + 0.02, -0.29, 0.07), "#111111", parent=kf, sy=0.5)
        box((0.13, 0.03, 0.03), (sx * 0.1, -0.27, 0.19), "#111111", 0.0, rot=(0, sx * -0.35, 0), parent=kf)
    box((0.2, 0.03, 0.035), (0.03, -0.27, -0.1), "#111111", 0.0, rot=(0, 0.3, 0), parent=kf)
    D["knobface"] = kf
    # garland over the door (no lights)
    G = []
    for i in range(15):
        u = i / 14
        G.append(ball(0.32, (-3.2 + 6.4 * u, 5.55, 9.2 - 0.8 * math.sin(math.pi * u)), "#2F6B3A" if i % 2 else "#3E8A4A"))
    G += [ball(0.22, (x, 5.4, 9.2), "#D8262A") for x in (-3.2, 3.2)]
    join(G, "garland")
    # stairs + METAL RAIL on the left
    P = []
    for k in range(10):
        y0 = -5.0 + k * 1.05
        P.append(bx(-10.0, -6.1, y0, 5.75, 0, (k + 1) * 0.7 - 0.12, "#F2EEE6"))
        P.append(bx(-10.0, -6.0, y0 - 0.06, 5.75, (k + 1) * 0.7 - 0.12, (k + 1) * 0.7, "#A8743F", 0.02))
    join(P, "stairs")
    R = [bx(-6.05, -5.55, -5.85, -5.35, 0, 3.75, "#3A3A44", 0.05)]
    R.append(ball(0.32, (-5.8, -5.6, 3.9), D["brass_m"]))
    for k in range(10):
        y = -5.0 + k * 1.05 + 0.52
        R.append(cyl(0.055, 3.6, (-5.8, y, (k + 1) * 0.7 + (rail_z(y) - (k + 1) * 0.7) / 2), "#3A3A44", 6, 0.0))
    join(R, "balusters")
    hr = cyl(1, 1, (0, 0, 0), mat("#C9CED6", 0.22, metal=0.9), 16, 0.0, name="rail")
    place_between(hr, (-5.8, -5.6, rail_z(-5.6)), (-5.8, 5.0, rail_z(5.0)), 0.13)
    # coat hooks + bench + laundry basket (right wall)
    P = [bx(9.62, 9.88, -8.8, -3.6, 5.1, 5.9, "#8A5A34", 0.04)]
    for y in HOOKS_Y:
        P.append(cyl(0.08, 0.55, (9.35, y, HOOK_Z), D["brass_m"], 10, 0.0, rot=(0, math.pi / 2, 0)))
        P.append(ball(0.12, (9.08, y, HOOK_Z + 0.06), D["brass_m"]))
    join(P, "hooks")
    join([bx(8.75, 9.55, -8.5, -7.5, 1.9, 5.35, "#C0533A", 0.25), bx(8.8, 9.55, -6.1, -5.1, 2.2, 5.35, "#3B6FB6", 0.25),
          bx(9.2, 9.5, -6.2, -5.0, 0.9, 5.4, "#F2C230", 0.08)], "coats")
    join([bx(7.9, 9.95, -9.0, -3.3, 0, 1.6, "#8A5A34", 0.05), bx(7.8, 9.95, -9.1, -3.2, 1.6, 1.8, "#A8743F", 0.04)], "bench")
    join([bx(8.4, 9.7, -4.7, -3.5, 1.8, 2.9, "#C9A26A", 0.12)] +
         [box((0.4, 0.2, 0.7), (8.7 + 0.3 * i, -4.1 + 0.15 * i, 3.0 + 0.1 * (i % 2)), "#EDE3CF", 0.06, rot=(0.3, 0.4 * i, 0)) for i in range(3)],
         "basket")
    # closet door + knob (right wall)
    bx(9.76, 9.92, 0.2, 3.8, 0, 8.0, "#E8DCC6", 0.04, name="closet")
    join([bx(9.7, 9.95, -0.1, 0.2, 0, 8.3, "#FFFFFF", 0.02), bx(9.7, 9.95, 3.8, 4.1, 0, 8.3, "#FFFFFF", 0.02),
          bx(9.7, 9.95, -0.1, 4.1, 8.0, 8.3, "#FFFFFF", 0.02)], "closetframe")
    ball(0.24, CLOSET_KNOB, D["brass_m"], name="closetknob")
    # side table + poinsettia under the window, picture on the left wall, ceiling lamp
    join([bx(6.0, 8.0, 4.0, 5.5, 2.2, 2.45, "#8A5A34", 0.04)] + [bx(x - 0.1, x + 0.1, y - 0.1, y + 0.1, 0, 2.2, "#6B4426")
                                                               for x in (6.2, 7.8) for y in (4.2, 5.3)] +
         [cyl(0.45, 0.6, (7.0, 4.75, 2.75), "#C8653A", 12, 0.03)] +
         [box((0.7, 0.12, 0.3), (7.0 + 0.4 * math.cos(a), 4.75 + 0.4 * math.sin(a), 3.25), "#D8262A", 0.06, rot=(0, 0.3, a)) for a in
          [i * 1.05 for i in range(6)]], "sidetable")
    join([bx(-9.95, -9.85, -9.5, -6.0, 5.0, 7.8, "#E8C26A", 0.03), bx(-9.86, -9.8, -9.2, -6.3, 5.3, 7.5, "#7FB6E8")], "picture")
    cyl(0.05, 1.0, (0, -3.0, 10.5), "#222222", 6, 0.0)
    cone(1.1, 0.35, 0.8, (0, -3.0, 9.7), "#E0A526")
    ball(0.32, (0, -3.0, 9.3), mat("#FFE7A0", 0.3, emit=5.0))
    addlight("H", area_light((0, -5, 10.6), (0, 1, 2), 2600, 10, "#FFE2C0"))
    addlight("H", point_light((0, -3.0, 8.8), "#FFC27A", 450, 0.8))
    addlight("H", area_light((-3, -10, 8), (2, 0, 3), 900, 6, "#FFE6CC"))
    addlight("Hday", area_light((7, 10, 7), (3, 1, 4), 900, 5, "#DDE6FF"))
    addlight("Hnight", area_light((7, 10, 7), (3, 1, 4), 500, 5, "#7F9CFF"))


# ------------------------------------------------------------------------------- SC: classroom + corridor
def build_school():
    X = SX
    floor((60, 60), (X + 5, 2.0, 0.02), mat("#D8D2C4", 0.55))
    floor((80, 60), (X, 40, 0.0), mat(SNOW, 0.8))
    WALL, COR = "#F2E6C9", "#CFDCE8"
    wall_holes(8.0, X - 12.25, X + 12.25, 11.0, [(X + 3.0, X + 7.0, 0.0, 8.0)], WALL, COR, -1, "wall_sback")
    bx(X - 12.25, X - 12.0, -12.0, 8.0, 0, 11.0, WALL, name="wall_sl")
    bx(X + 12.0, X + 12.25, -12.0, 8.0, 0, 11.0, WALL, name="wall_sr")
    bx(X - 14, X + 28, -12.3, 15.3, 11.0, 11.3, "#FFFFFF", name="ceil_s")
    frame_hole(X + 3.0, X + 7.0, 0.0, 8.0, 8.0, "#8A5A34", name="s_doorframe")
    # fake bright windows on the left wall + posters on the right
    join([bx(X - 11.98, X - 11.9, y0, y0 + 4.0, 3.2, 8.2, mat("#E6F0FF", 0.3, emit=1.4)) for y0 in (-9.0, -3.0, 3.0)] +
         [bx(X - 11.95, X - 11.75, y0 - 0.2, y0 + 4.2, 3.0, 3.2, "#FFFFFF") for y0 in (-9.0, -3.0, 3.0)], "s_windows")
    join([bx(X + 11.8, X + 11.95, y, y + 2.4, 4.0, 7.0, c, 0.03) for y, c in ((-8.0, "#F2C230"), (-3.6, "#22B573"), (1.0, "#F25CA2"))],
         "s_posters")
    # chalkboard
    P = [bx(X - 10.6, X + 0.6, 7.6, 7.85, 2.8, 7.6, "#8A5A34", 0.04), bx(X - 10.3, X + 0.3, 7.52, 7.62, 3.1, 7.3, "#2F4F3F")]
    rs = random.Random(5)
    for i in range(7):
        x0 = X - 9.6 + rs.uniform(0, 5); z = 6.8 - i * 0.55
        P.append(bx(x0, x0 + rs.uniform(1.2, 3.8), 7.48, 7.52, z, z + 0.08, "#EDEDED"))
    P.append(bx(X - 10.3, X + 0.3, 7.3, 7.6, 2.95, 3.1, "#8A5A34"))
    join(P, "chalkboard")
    # desks (kids stand behind them)
    join([bx(x - 1.2, x + 1.2, 0.2, 1.6, 2.1, 2.35, "#C9A26A", 0.04) for x in (X - 8.5, X - 4.5, X - 0.5, X + 9.5)] +
         [bx(x + dx - 0.1, x + dx + 0.1, 0.3, 1.5, 0, 2.1, "#7D838C") for x in (X - 8.5, X - 4.5, X - 0.5, X + 9.5) for dx in (-1.0, 1.0)],
         "desks")
    bx(X - 7.0, X - 3.0, 5.0, 6.6, 0, 2.8, "#8A5A34", 0.05, name="teacherdesk")
    # corridor + lockers
    bx(X - 14, X + 28, 15.0, 15.25, 0, 11.0, COR, name="wall_cback")
    bx(X - 14.25, X - 14.0, 8.0, 15.0, 0, 11.0, COR, name="wall_cl")
    bx(X + 28.0, X + 28.25, 8.0, 15.0, 0, 11.0, COR, name="wall_cr")
    L = []
    x = X - 13.6
    i = 0
    while x < X + 27.0:
        col = ("#E8463A", "#3B82F6", "#3B82F6")[i % 3]
        L.append(bx(x, x + 1.3, 14.2, 14.98, 0.5, 7.4, col, 0.04))
        L += [bx(x + 0.3, x + 1.0, 14.16, 14.2, z, z + 0.06, "#1E2A44") for z in (6.4, 6.7, 7.0)]
        L.append(bx(x + 1.0, x + 1.15, 14.1, 14.2, 3.6, 4.4, "#C9CCD2"))
        x += 1.38; i += 1
    join(L, "lockers")
    join([bx(X - 14, X + 28, 14.9, 15.0, 0, 0.5, "#6B7A8C")], "lockerbase")
    addlight("S", area_light((X, -3, 10.6), (X, 2, 2), 3200, 14, "#FFF4E6"))
    addlight("S", area_light((X - 10, -2, 7), (X, 0, 3), 1400, 8, "#E6F0FF"))
    addlight("S", area_light((X + 8, 11.5, 10.6), (X + 8, 13, 2), 2200, 16, "#FFF2E0"))


# ------------------------------------------------------------------------------- LR: living room + tree + green rug
def build_lroom():
    X = LX
    WALL, WAIN, EXT = "#EAD7B5", "#8E3A33", "#BCCDE0"
    floor((24.4, 20.4), (X, 0.0, 0.03), planks("#B98A55", "#A8794A"))
    floor((90, 60), (X, 40, 0.0), mat(SNOW, 0.8))
    wall_holes(10.0, X - 12.25, X + 12.25, 11.0, [(X - 9.0, X - 1.0, 3.0, 8.4)], WALL, EXT, -1, "wall_lback")
    wall_holes(-10.0, X - 12.25, X + 12.25, 11.0, [(X - 10.5, X - 6.5, 0.0, 8.0)], WALL, EXT, 1, "wall_lfront")
    bx(X - 12.25, X - 12.0, -10.0, 10.0, 0, 11.0, WALL, name="wall_ll")
    bx(X + 12.0, X + 12.25, -10.0, 10.0, 0, 11.0, WALL, name="wall_lr")
    bx(X - 12.3, X + 12.3, -10.3, 10.3, 11.0, 11.3, "#FFF6E6", name="ceil_l")
    P = [bx(X - 12.0, X - 11.86, -10, 10, 0, 2.8, WAIN), bx(X + 11.86, X + 12.0, -10, 10, 0, 2.8, WAIN),
         bx(X - 12.0, X + 12.0, 9.62, 9.76, 0, 2.8, WAIN), bx(X - 6.5, X + 12.0, -9.76, -9.62, 0, 2.8, WAIN),
         bx(X - 12.0, X - 11.8, -10, 10, 2.8, 3.0, "#FFFFFF"), bx(X + 11.8, X + 12.0, -10, 10, 2.8, 3.0, "#FFFFFF"),
         bx(X - 12.0, X + 12.0, 9.56, 9.76, 2.8, 3.0, "#FFFFFF")]
    join(P, "l_wainscot")
    frame_hole(X - 9.0, X - 1.0, 3.0, 8.4, 10.0, "#FFFFFF", cross=True, name="l_winframe")
    bx(X - 9.2, X - 0.8, 9.3, 9.8, 2.75, 3.0, "#FFFFFF", 0.03, name="l_sill")
    frame_hole(X - 10.5, X - 6.5, 0.0, 8.0, -10.0, "#FFFFFF", name="l_doorframe")
    # backyard through the window: fence + pines + a house
    P = [bx(X - 40, X + 40, 24.0, 24.3, 0, 3.6, "#B98A5A")]
    for x in range(int(X - 40), int(X + 41), 2):
        P.append(bx(x - 0.35, x + 0.35, 23.9, 24.0, 0, 4.2, "#C99A62"))
    for (x, y, s) in ((X - 14, 30, 1.3), (X - 2, 33, 1.5), (X + 9, 29, 1.2), (X - 24, 34, 1.4), (X + 20, 33, 1.3)):
        snowy_pine(x, y, s, P)
    P += [box((14, 10, 9), (X + 4, 42, 4.5), "#F2B8A0", 0.05), gable(X + 4, 42, 15.2, 11.6, 8.7, 3.2, "#F2F5FA")]
    join(P, "l_backyard")
    D["moon"] = ball(5.0, (X - 30, 160, 70), mat("#FFF4D6", 0.4, emit=4.0), name="moon")
    # couch on the left wall (faces +x)
    CO, CO2 = "#B5473A", "#C85A48"
    P = [bx(X - 11.9, X - 8.4, -6.5, 1.5, 0.15, 1.8, CO, 0.15), bx(X - 11.9, X - 10.9, -6.5, 1.5, 1.8, 4.6, CO, 0.25),
         bx(X - 11.9, X - 8.4, -6.9, -6.0, 1.8, 3.3, CO, 0.25), bx(X - 11.9, X - 8.4, 1.0, 1.9, 1.8, 3.3, CO, 0.25)]
    P += [bx(X - 10.8, X - 8.5, -5.9 + i * 2.3, -5.9 + (i + 1) * 2.3 - 0.06, 1.8, 2.35, CO2, 0.18) for i in range(3)]
    P += [box((1.4, 0.5, 1.4), (X - 10.4, -3.6, 3.2), "#F2C230", 0.25, rot=(0, 0, 0.1)), box((1.4, 0.5, 1.4), (X - 10.4, -0.4, 3.2), "#22B573", 0.25)]
    join(P, "couch")
    # side table + pictures + ceiling lamp
    join([bx(X - 11.6, X - 9.8, 3.0, 4.8, 2.2, 2.45, "#8A5A34", 0.04)] + [bx(x - 0.1, x + 0.1, y - 0.1, y + 0.1, 0, 2.2, "#6B4426")
                                                                         for x in (X - 11.4, X - 10.0) for y in (3.2, 4.6)] +
         [cyl(0.3, 0.35, (X - 10.7, 3.9, 2.62), "#FFFFFF", 12, 0.02), cyl(0.5, 0.5, (X - 10.7, 3.9, 3.05), mat("#C8102E", 0.4), 12, 0.02)],
         "l_sidetable")
    join([bx(X + 11.85, X + 11.95, -6.0, -1.5, 4.5, 7.4, "#E8C26A", 0.03), bx(X + 11.8, X + 11.86, -5.7, -1.8, 4.8, 7.1, "#F28B82"),
          bx(X - 11.95, X - 11.85, -5.0, -1.0, 5.2, 7.6, "#E8C26A", 0.03), bx(X - 11.86, X - 11.8, -4.7, -1.3, 5.5, 7.3, "#7FB6E8")], "l_pictures")
    cyl(0.05, 1.0, (X, -1.0, 10.5), "#222222", 6, 0.0)
    cone(1.1, 0.35, 0.8, (X, -1.0, 9.7), "#E0A526")
    D["l_lampbulb"] = ball(0.32, (X, -1.0, 9.3), uniq("#FFE7A0", 0.3, emit=5.0))
    # green rug (+ lighter border) and the gold glitter strips on it
    x0, x1, y0, y1 = RUG
    bx(x0, x1, y0, y1, 0.03, 0.08, "#4CAF6A", 0.02, name="rug")
    bx(x0 + 0.5, x1 - 0.5, y0 + 0.5, y1 - 0.5, 0.08, 0.095, RUGGREEN, 0.0, name="rug_in")
    rugm = glitter_mat("#D9A62E", "gl_rug", 0.42, 6.0); gl_set(rugm, 1.0)
    w = (x1 - x0) / NSTRIP
    D["strips"] = [bx(x0 + k * w + 0.02, x0 + (k + 1) * w - 0.02, y0 + 0.08, y1 - 0.08, 0.095, 0.12, rugm, 0.0, name=f"rugglit{k}")
                   for k in range(NSTRIP)]
    # Christmas tree (right back corner) + ornaments + its OWN lights (nothing ever zaps near them) + star + presents
    TX, TY = X + 8.0, 6.2
    P = [cyl(0.4, 1.6, (TX, TY, 0.8), "#5A3A22", 8, 0.0), cyl(2.6, 0.12, (TX, TY, 0.1), "#B3141F", 24, 0.02)]
    for r, z, h in ((3.0, 2.6, 3.2), (2.4, 4.6, 2.9), (1.8, 6.4, 2.6), (1.1, 8.0, 2.0)):
        P.append(cone(r, 0.0, h, (TX, TY, z), "#1F5E3A", 14))
    join(P, "xtree")
    rs = random.Random(11)
    orn, bulbs = [], []
    for i in range(18):
        z = rs.uniform(1.6, 8.0); rr = 3.0 * (1 - (z - 1.0) / 8.6) * 0.92
        a = rs.uniform(math.pi * 0.6, math.pi * 1.9)
        orn.append(ball(0.26, (TX + rr * math.cos(a), TY + rr * math.sin(a), z), ("#D8262A", "#E8B640", "#3B82F6", "#F2F2F2")[i % 4]))
    join(orn, "ornaments")
    for i in range(34):
        z = 1.5 + i * 0.2; rr = 3.0 * (1 - (z - 1.0) / 8.6) * 0.97
        a = i * 1.1 + math.pi
        bulbs.append(ball(0.11, (TX + rr * math.cos(a), TY + rr * math.sin(a), z),
                          mat(("#FFD34A", "#FF6B6B", "#6BD1FF", "#9BE36B")[i % 4], 0.3, emit=4.0)))
    join(bulbs, "treelights")
    st = star_mesh(0.7, 0.3, 0.2, mat("#FFD34A", 0.3, emit=6.0), "treestar", 5)
    st.location = (TX, TY, 9.65)
    P = []
    for (dx, dy, sz, c, rib) in ((-2.4, -2.2, 1.2, "#3B82F6", "#FFFFFF"), (1.6, -2.6, 1.0, "#F2C230", "#D8262A"), (2.6, -0.6, 1.4, "#D8262A", "#E8B640"),
                                 (-0.4, -3.0, 0.9, "#F25CA2", "#FFFFFF")):
        P += [box((sz, sz, sz * 0.8), (TX + dx, TY + dy, sz * 0.4 + 0.05), c, 0.05),
              box((sz + 0.04, 0.18, sz * 0.8 + 0.04), (TX + dx, TY + dy, sz * 0.4 + 0.05), rib, 0.0),
              box((0.18, sz + 0.04, sz * 0.8 + 0.04), (TX + dx, TY + dy, sz * 0.4 + 0.05), rib, 0.0)]
    join(P, "presents")
    addlight("Ltree", point_light((TX - 1.5, TY - 3.0, 4.5), "#FFB868", 500, 1.5))
    addlight("L", area_light((X, -6, 10.6), (X, 1, 1), 3000, 12, "#FFE2C0"))
    addlight("L", point_light((X, -1.0, 8.8), "#FFC27A", 400, 0.8))
    addlight("L", area_light((X - 6, -9, 8), (X - 2, 0, 3), 1200, 8, "#FFE6CC"))
    addlight("Lday", area_light((X - 5, 14, 8), (X - 4, 2, 3), 1300, 7, "#DDE6FF"))
    addlight("Leve", area_light((X - 5, 14, 8), (X - 4, 2, 3), 500, 7, "#7F9CFF"))
    addlight("Leve", point_light((X + 3.0, -3.0, 7.5), "#FFB070", 500, 1.5))


# ------------------------------------------------------------------------------- cast + props
def sock_obj(name, col="#EDE3CF", emit=0.0):
    m = uniq(col, 0.8, emit) if emit else col
    P = [bx(-0.22, 0.22, -0.11, 0.11, -0.2, 0.62, m, 0.08), bx(-0.22, 0.58, -0.11, 0.11, -0.52, -0.16, m, 0.08),
         bx(-0.235, 0.235, -0.125, 0.125, 0.38, 0.5, "#D8262A", 0.03)]
    o = join(P, name); recenter(o, (0, 0, 0)); o.rotation_mode = 'XYZ'
    return o


def build_cast():
    toby = Toby(); jay = Jay(); dj = Dancer()
    mom = Blox("mom", skin="tan", shirt="#2E8B87", pants="#2F4A7A", shoes="#F2E6D8", arms="#2E8B87",
               hair=("bun", "#5A3A22"), extras=[("hands",), ("stripe", "#F2E6D8")], face="happy")
    dad = Blox("dad", skin="light", shirt="#3B6FB6", pants="#6B5A45", shoes="#2A2A2A", arms="#3B6FB6",
               hair=("short", "#4A3020"), extras=[("roundglasses", "#222222"), ("hands",)], face="neutral")
    crowd = [Townie(i, party=False) for i in range(8)]
    D.update(toby=toby, jay=jay, dj=dj, mom=mom, dad=dad, crowd=crowd)
    D["cast"] = [toby, jay, dj.c, mom, dad] + crowd
    D["defface"] = {c.name: c.head.data.materials[0].name.split("_")[1] for c in D["cast"]}
    # Toby: index fingers (fingertip = 2.37 down the arm), feet (wool socks / thin socks), hair that stands up
    D["tfinger"] = {sd: box((0.24, 0.24, 0.5), (0, -0.08, -2.12), SKIN, 0.05, parent=sh, name=f"tfinger{sd}")
                    for sd, sh in (("L", toby.shL), ("R", toby.shR))}
    D["shoes"] = [o for lg in (toby.lgL, toby.lgR) for o in lg.children if "shoe" in o.name]
    D["wool"], D["thin"] = [], []
    for lg in (toby.lgL, toby.lgR):
        D["wool"].append(box((1.05, 1.1, 0.62), (0, -0.03, -1.71), "#EDE3CF", 0.1, parent=lg, name="woolsock"))
        D["wool"].append(box((1.07, 1.12, 0.14), (0, -0.03, -1.47), "#D8262A", 0.03, parent=lg, name="woolstripe"))
        D["thin"].append(box((1.02, 1.08, 0.4), (0, -0.03, -1.81), "#FAFAFA", 0.08, parent=lg, name="thinsock"))
    D["thair"] = HairUp(toby, "#5A3A22", lambda o: o.type == 'MESH' and o.data.materials and o.data.materials[0] is mat(MUSTARD))
    D["jhair"] = HairUp(jay, "#1E140E", lambda o: o.type == 'MESH' and o.data.materials and o.data.materials[0] is mat("#D8262A"))
    D["dhair"] = HairUp(dad, "#4A3020", lambda o: False)
    D["mhair"] = HairUp(mom, "#5A3A22", lambda o: o.location.z > 1.5, n=2)
    # Dad: tie (normal), long stretched tie (school), coat (packing), glasses (sparkle)
    D["dadtie"] = join([box((0.28, 0.06, 1.2), (0, -0.53, 1.25), "#C8102E", 0.03), box((0.36, 0.1, 0.26), (0, -0.55, 1.88), "#A80E26", 0.04)], "dadtie")
    D["dadtie"].parent = dad.hip
    D["longtie"] = box((0.32, 0.05, 1.0), (0, 0, -80), "#C8102E", 0.02, name="longtie")
    D["coat"] = [box((2.2, 1.18, 2.15), (0, 0, 0.95), "#7A5232", 0.1, parent=dad.hip, name="dadcoat")]
    D["coat"] += [box((1.06, 1.06, 1.7), (0, 0, -0.75), "#7A5232", 0.08, parent=sh, name="dadsleeve") for sh in (dad.shL, dad.shR)]
    D["dglasses"] = [o for o in dad.headpiv.children if o.type == 'MESH' and o.data.materials and o.data.materials[0] is mat("#222222")]
    D["glass_gold"] = mat("#FFD34A", 0.25, emit=6.0, metal=0.6)
    # glitter versions
    tob = [toby.torso, toby.armL, toby.armR, toby.legL, toby.legR] + [o for o in toby.hip.children if o.type == 'MESH' and o is not toby.torso]
    tob += D["thair"].lifted + D["wool"]
    D["g_toby"] = Glitterable(tob, "toby", 0.26, 7.0)
    D["disco_m"] = disco_mat()
    D["d_toby"] = DiscoSkin(tob, D["disco_m"])
    D["glints"] = [star_mesh(1.0, 0.12, 0.02, mat("#FFFFFF", 0.3, emit=9.0), f"glint{i}", 4) for i in range(9)]
    for o in D["glints"]: o.hide_render = True
    D["g_jay"] = Glitterable([jay.torso, jay.armL, jay.armR] + D["jhair"].lifted, "jay", 0.2, 6.0)
    D["g_dad"] = Glitterable([dad.torso, dad.armL, dad.armR], "dad", 0.2, 6.0)
    D["g_mom"] = Glitterable([mom.torso, mom.armL, mom.armR], "mom", 0.2, 6.0)
    D["g_dj"] = Glitterable([dj.c.torso, dj.c.armL, dj.c.armR], "dj", 0.22, 6.0)
    D["aura"] = point_light((0, 0, -80), "#6FCBFF", 0, 1.2)


def build_props(S):
    D["socks"] = [sock_obj(f"sock{i}") for i in range(12)]
    D["psocks"] = [sock_obj(f"psock{i}", "#F2E9D6", 0.6) for i in range(2)]
    # balloon
    b = [ball(0.72, (0, 0, 0), mat("#E8262A", 0.18), sz=1.15), cone(0.14, 0.04, 0.22, (0, 0, -0.88), "#C81E24", 8),
         cyl(0.02, 1.4, (0, 0, -1.65), "#EEEEEE", 4, 0.0)]
    D["balloon"] = join(b, "balloon")
    # Dad's props
    mg = [cyl(0.32, 0.65, (0, 0, 0), "#FFFFFF", 16, 0.04), torus(0.2, 0.06, (0.38, 0, 0), "#FFFFFF", rot=(math.pi / 2, 0, 0)),
          cyl(0.27, 0.05, (0, 0, 0.31), "#7A4A2A", 16, 0.0)]
    D["mug"] = join(mg, "mug")
    D["brief"] = join([box((1.5, 0.45, 1.1), (0, 0, 0), "#5A3A22", 0.08), torus(0.25, 0.06, (0, 0, 0.62), "#2A1A10", rot=(math.pi / 2, 0, 0)),
                       box((0.2, 0.5, 0.15), (0.4, 0, 0.3), BRASS, 0.02)], "brief")
    D["case"] = join([box((2.1, 0.8, 1.5), (0, 0, 0.75), "#3B4A6B", 0.12), box((2.14, 0.84, 0.06), (0, 0, 1.2), "#C9CCD2", 0.0),
                      torus(0.3, 0.07, (0, 0, 1.6), "#1E2433", rot=(math.pi / 2, 0, 0))], "case")
    D["case2"] = join([box((1.5, 0.6, 1.1), (0, 0, 0.55), "#9B5CF2", 0.12), torus(0.24, 0.06, (0, 0, 1.15), "#39FF88", rot=(math.pi / 2, 0, 0))], "case2")
    D["pillow"] = box((1.6, 1.0, 0.45), (0, 0, 0), "#F4F1EA", 0.2, name="pillow")
    # broom (origin = bottom of the bristles, handle along +z) + tape strip
    D["broom"] = join([box((1.5, 0.4, 0.55), (0, 0, 0.28), "#D9B25A", 0.06), box((1.3, 0.45, 0.18), (0, 0, 0.62), "#B3141F", 0.03),
                       cyl(0.08, 5.0, (0, 0, 3.1), "#8A5A34", 8, 0.0)], "broom")
    D["broom_gl"] = Glitterable([D["broom"]], "broom", 0.3, 7.0)
    D["tape"] = box((0.6, 0.03, 1.0), (0, 0, -80), "#F2F0E6", 0.0, name="tape")
    D["tape_gl"] = Glitterable([D["tape"]], "tape", 0.18, 6.0)
    # the glitter jar + lid
    jm = glitter_mat("#E0B030", "gl_jar", 0.4, 6.0); gl_set(jm, 1.0)
    D["jar"] = join([cyl(0.72, 1.5, (0, 0, 0), jm, 20, 0.04), cyl(0.76, 0.22, (0, 0, -0.62), "#F2F2F2", 20, 0.03),
                     cyl(0.74, 0.2, (0, 0, 0.62), "#F2F2F2", 20, 0.02)], "jar")
    D["jarlid"] = cyl(0.8, 0.3, (0, 0, -80), "#D8262A", 20, 0.05, name="jarlid")
    # the present (green paper, red bow): base + lid group; socks inside glow
    pr = empty((0, 0, -80), name="present")
    box((1.7, 1.3, 0.95), (0, 0, 0.48), "#1F8A4A", 0.04, parent=pr)
    box((1.72, 0.2, 0.97), (0, 0, 0.48), "#D8262A", 0.0, parent=pr); box((0.2, 1.32, 0.97), (0, 0, 0.48), "#D8262A", 0.0, parent=pr)
    lid = empty((0, 0, 0.95), pr, "plid")
    box((1.8, 1.4, 0.25), (0, 0, 0.12), "#1F8A4A", 0.04, parent=lid)
    box((1.82, 0.22, 0.27), (0, 0, 0.12), "#D8262A", 0.0, parent=lid); box((0.22, 1.42, 0.27), (0, 0, 0.12), "#D8262A", 0.0, parent=lid)
    for sx in (-1, 1):
        box((0.6, 0.18, 0.4), (sx * 0.3, 0, 0.45), "#D8262A", 0.08, rot=(0, sx * 0.5, 0), parent=lid)
    D["present"], D["plid"] = pr, lid
    D["pglow"] = point_light((0, 0, -80), "#FFE2A0", 0, 0.4)
    # camera-parented 3D "ZAP!"
    zt = empty((0, 0, -80), None, "zaptext")
    text3d("ZAP!", (0, 0, 0), 1.0, mat("#FFD21F", 0.3, emit=2.5), 0.1, rot=(0, 0, 0), parent=zt, name="zap_y")
    text3d("ZAP!", (0.07, -0.08, -0.06), 1.0, "#16213A", 0.1, rot=(0, 0, 0), parent=zt, name="zap_k")
    D["ztxt"] = zt
    # white speed streaks behind the shuffling socks (not sparks)
    D["streaks"] = [box((0.05, 1.0, 0.05), (0, 0, -80), mat("#EAF6FF", 0.3, emit=1.5), 0.0, name=f"streak{i}") for i in range(6)]


# =============================================================================== moods / key light
MOODS = {
    # sun E, sun col, sun rot, bg col, bg str, sky low, sky top, light groups, key power, key col
    "hall": (2.6, "#FFE6C8", (58, 0, 25), "#C9D6EA", 0.6, "#F6E6D8", "#8FB4E0", {"H": 1.0, "Hday": 1.0, "Hout": 1.0}, 125, "#FFF0E0"),
    "hall_eve": (0.45, "#9DB4FF", (52, 0, 160), "#22305E", 0.3, "#3A4A8A", "#0E1640", {"H": 1.15, "Hnight": 1.0}, 125, "#FFE8D0"),
    "yard": (3.2, "#FFE8CC", (55, 0, 25), "#C9D6EA", 0.75, "#F6E6D8", "#7FA8DC", {"Hout": 1.0}, 140, "#FFF4E8"),
    "school": (2.6, "#FFF3E0", (55, 0, 25), "#C9D6EA", 0.7, "#F6E6D8", "#7FA8DC", {"S": 1.0}, 120, "#FFF6EC"),
    "lr_day": (2.6, "#FFE8CC", (55, 0, 200), "#C9D6EA", 0.6, "#F6E6D8", "#8FB4E0", {"L": 1.0, "Lday": 1.0, "Ltree": 0.6}, 120, "#FFF0E0"),
    "lr_eve": (0.45, "#9DB4FF", (52, 0, 160), "#22305E", 0.3, "#3A4A8A", "#0E1640", {"L": 1.1, "Leve": 1.0, "Ltree": 1.0}, 125, "#FFE6CC"),
    "disco": (0.3, "#9DB4FF", (52, 0, 160), "#1A2350", 0.22, "#2E3A78", "#0A1030", {"L": 0.38, "Leve": 0.7, "Ltree": 1.0}, 120, "#FFE6F2"),
    "hall_disco": (0.45, "#9DB4FF", (52, 0, 160), "#22305E", 0.3, "#3A4A8A", "#0E1640", {"H": 0.5, "Hnight": 1.0}, 120, "#FFE6F2"),
}


def setmood(key): D["mood"] = key


def apply_mood():
    E, sc, sr, bg, bgs, low, top, groups, kp, kc = MOODS[D["mood"]]
    s = D["sun"]; s.data.energy = E; s.data.color = srgb(sc)
    s.rotation_euler = tuple(math.radians(a) for a in sr)
    D["bg"].inputs[0].default_value = (*srgb(bg), 1); D["bg"].inputs[1].default_value = bgs
    for a, b in D["skym"]:
        a.default_value = (*srgb(low), 1); b.default_value = (*srgb(top), 1)
    for k, lst in D["lights"].items():
        for (l, e) in lst:
            l.data.energy = e * groups.get(k, 0.0)
    D["keyp"] = D.get("keyp_override") or kp
    D["key"].data.color = srgb(kc)
    set_emit(D["win_m"], 1.6 if D["mood"] in ("hall", "yard", "school", "lr_day") else 2.4)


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


# =============================================================================== global timelines (hair, feet, stuck things, glitter)
def ev_value(ev, t):
    """ev = [(t, value, dur)] sorted. Snappy (back-ease) when dur <= 0.2, smooth otherwise."""
    prev = 0.0
    for i, (te, v, du) in enumerate(ev):
        if t < te:
            return prev
        nxt = ev[i + 1][0] if i + 1 < len(ev) else 1e9
        if t < nxt:
            u = (t - te) / max(1e-3, du)
            k = (back(u) if du <= 0.2 else ease(u)) if u < 1 else 1.0
            return prev + (v - prev) * k
        prev = v
    return prev


def build_timelines():
    T = D["T"]; h = T["hook"]; Q = 0.16
    ev = [(-1.0, 0.0, Q), (h[6], 0.6, 0.3), (h[10], 1.05, Q)]
    ev += [(x, 0.75 + 0.15 * k, Q) for k, x in enumerate(T["r1"])]
    ev += [(T["zapped"][3], 1.4, Q), (T["zapped"][5] + 0.12, 1.45, Q)]
    ev += [(x, 1.3 + 0.1 * k + 0.1 * (k == 4), Q) for k, x in enumerate(T["r2"])]
    ev += [(T["span"]["stuck"][0], 1.6, 0.4), (T["span"]["school"][0], 1.4, 0.3), (T["ban"][1], 0.25, 1.0)]
    ev += [(x, (0.4, 0.32, 0.25, 0.15, 1.5)[k], Q) for k, x in enumerate(T["r3"])]
    ev += [(T["span"]["glitter"][0], 0.0, 0.1), (T["r4"][0], 0.9, Q), (T["r4"][1], 1.6, Q), (T["clean"][4], 1.3, 0.3)]
    ev += [(x, 1.4 + 0.08 * k, Q) for k, x in enumerate(T["r5"])]
    ev += [(T["span"]["loop"][0], 1.2, 0.3)]
    D["tlift_ev"] = sorted(ev)
    D["jlift_ev"] = sorted([(-1.0, 0.0, Q), (T["zapped"][7], 1.1, Q), (T["r2"][1], 1.5, Q), (T["r2"][2], 1.65, Q),
                            (T["span"]["glitter"][0], 1.3, 0.1), (T["r4"][1], 1.7, Q), (T["r5"][0], 1.9, Q)])
    D["dlift_ev"] = [(-1.0, 0.0, Q), (T["r5"][1], 1.0, Q)]
    D["mlift_ev"] = [(-1.0, 0.0, Q), (T["r5"][2], 1.1, Q)]


def feet_kind(t):
    T = D["T"]; sp = T["span"]
    if sp["school"][0] <= t < sp["ban"][0]: return "shoe"
    if sp["ban"][0] <= t < T["r4"][0] - 0.03: return "thin"
    return "wool"


def apply_feet(kind):
    for o in D["shoes"]: o.hide_render = kind != "shoe"
    for o in D["wool"]: o.hide_render = kind != "wool"
    for o in D["thin"]: o.hide_render = kind != "thin"


SLOTS = [("hip", (-0.45, -0.62, 1.5), (0, 0.5, 0)), ("hip", (0.5, -0.62, 0.55), (0, -0.9, 0)), ("hip", (0.42, -0.62, 1.55), (0, 2.3, 0)),
         ("hip", (-0.1, 0.62, 0.55), (0, 1.2, 0)), ("shL", (-0.6, 0.0, -1.0), (0.3, 0, math.pi / 2)), ("shR", (0.6, 0.0, -0.85), (-0.4, 0, math.pi / 2)),
         ("lgL", (0.0, -0.6, -0.75), (0, 0.3, 0)), ("lgR", (0.0, -0.6, -1.05), (0, -0.6, 0)), ("hip", (-0.62, -0.62, 0.42), (0, 1.6, 0))]


def chains(c):
    M = c._chain(c.root, c.hip)
    return {"hip": M, "shL": M @ c.shL.matrix_basis, "shR": M @ c.shR.matrix_basis, "lgL": M @ c.lgL.matrix_basis,
            "lgR": M @ c.lgR.matrix_basis, "head": M @ c.neck.matrix_basis @ c.headpiv.matrix_basis}


def lm(loc, rot):
    return Matrix.Translation(Vector(loc)) @ Euler(rot).to_matrix().to_4x4()


def apply_items(t):
    T = D["T"]; c = D["toby"]
    socks = D["socks"]
    for o in socks[:9] + [D["balloon"]]: o.hide_render = True
    if D.get("toby_hidden", True):
        return
    ch = chains(c)
    ts = T["stick"]; r3 = T["r3"]
    drops = [r3[0]] * 3 + [r3[1]] * 3 + [r3[3]] * 3
    for i in range(9):
        o = socks[i]
        tf = ts + 0.2 + 0.025 * i
        if t < ts or t >= drops[i] + 0.7: continue
        part, loc, rot = SLOTS[i]
        loc = Vector(loc)
        if i == 5 and D.get("sock_pull"):
            loc = loc + Vector((D["sock_pull"], 0, 0))
        M = ch[part] @ lm(loc, rot)
        o.hide_render = False
        if t < tf:
            u = ease((t - ts) / (tf - ts))
            p0 = BASKET + Vector((0.3 * (i % 3) - 0.3, 0.2 * i - 0.8, 0.4))
            p = p0.lerp(M.translation, u) + Vector((0, 0, 1.4 * math.sin(math.pi * u)))
            o.matrix_basis = Matrix.Translation(p) @ Euler((u * 6 + i, u * 4, i)).to_matrix().to_4x4()
        elif t < drops[i]:
            o.matrix_basis = M
        else:
            a = t - drops[i]
            p = M.translation + Vector((0.4 * (i % 2 - 0.5) * a, -0.5 * a, -9.0 * a * a))
            p.z = max(0.2, p.z)
            o.matrix_basis = Matrix.Translation(p) @ M.to_3x3().to_4x4() @ Euler((a * 5, 0, a * 3)).to_matrix().to_4x4()
    # balloon on top of the beanie
    b = D["balloon"]
    if ts <= t < r3[2] + 1.2:
        lift = D["thair_now"]
        top = ch["head"] @ Vector((0.0, 0.1, 1.69 + lift + 1.0 + 0.05 * math.sin(t * 3)))
        b.hide_render = False
        tf = ts + 0.25
        if t < tf:
            u = ease((t - ts) / 0.25)
            b.location = Vector((0.0, 5.0, 9.0)).lerp(top, u)
        elif t < r3[2]:
            b.location = top
        else:
            a = t - r3[2]; b.location = top + Vector((0.3 * a, 0.2 * a, 3.5 * a + 2 * a * a))
        b.rotation_euler = (0.1 * math.sin(t * 2.3), 0.12 * math.sin(t * 1.7), 0)
    # Dad's tie flat on my back (school .. refrain3)
    tie = D.get("tbtie")
    if tie is None:
        tie = D["tbtie"] = join([box((0.3, 0.05, 1.25), (0, 0, 0), "#C8102E", 0.02), box((0.38, 0.07, 0.26), (0, 0, 0.65), "#A80E26", 0.03)], "tbtie")
    tie.hide_render = True
    t0, t1 = T["span"]["school"][0], r3[3]
    if t0 <= t < t1 + 0.7:
        M = ch["hip"] @ lm((0.0, 0.56, 1.25), (0, 0, 0))
        tie.hide_render = False
        if t < t1:
            tie.matrix_basis = M
        else:
            a = t - t1; p = M.translation + Vector((0, 0.4 * a, -9.0 * a * a)); p.z = max(0.2, p.z)
            tie.matrix_basis = Matrix.Translation(p) @ M.to_3x3().to_4x4() @ Euler((a * 3, 0, 0)).to_matrix().to_4x4()


def toby_glit(t):
    T = D["T"]
    return clamp((t - T["roll0"]) / (T["roll1"] - T["roll0"]))


def roll_x(t):
    T = D["T"]
    u = clamp((t - T["roll0"]) / (T["roll1"] - T["roll0"]))
    return lerp(LX - 5.6, LX + 5.0, u)


def apply_flakes(t):
    """The glitter flakes in the living room: wave from the jar -> resting on the rug -> jumping onto rolling Toby."""
    T = D["T"]; F = D["flakes"]; n = F.n; r = F.r
    x0, x1, y0, y1 = RUG
    if "rest" not in D:
        D["rest"] = np.stack([x0 + 0.3 + (x1 - x0 - 0.6) * r[:, 1], y0 + 0.3 + (y1 - y0 - 0.6) * r[:, 2], 0.14 + 0.04 * r[:, 3]], axis=1)
    R = D["rest"]
    if t < T["wave0"] or t > T["roll1"] + 0.6:
        F.hide(); return
    P = np.full((n, 3), np.nan)
    # wave
    J = np.array([LX - 5.4, -3.6, 2.6])
    launch = T["wave0"] + 0.45 * r[:, 3]
    u = (t - launch) / 0.85
    fly = (u >= 0) & (u < 1)
    uu = np.clip(u, 0, 1)[:, None]
    arc = (3.2 * np.sin(np.pi * uu)) * np.array([0, 0, 1.0])
    Pw = J + (R - J) * uu + arc
    P[fly] = Pw[fly]
    rest = u >= 1
    P[rest] = R[rest]
    # broom swirl
    if D.get("broom_head") is not None:
        B = np.array(D["broom_head"])
        sel = rest & (r[:, 0] < 0.3)
        a = F.ph[sel] + t * 7.0
        rad = 0.5 + 1.6 * r[sel, 2]
        z = 0.2 + 3.2 * ((t * 1.3 + r[sel, 1]) % 1.0)
        P[sel] = np.stack([B[0] + np.cos(a) * rad, B[1] + np.sin(a) * rad, z], axis=1)
    # jump onto Toby while he rolls
    xa, xb = LX - 5.6, LX + 5.0
    jt = T["roll0"] + np.clip((R[:, 0] - xa) / (xb - xa), 0, 1) * (T["roll1"] - T["roll0"]) - 0.05
    ju = (t - jt) / 0.24
    jumping = (ju >= 0) & (ju < 1) & rest
    gone = (ju >= 1) & rest
    if jumping.any():
        body = np.array(D.get("toby_chest", (roll_x(t), ROLL_Y, 1.0)))
        off = np.stack([np.cos(F.ph), np.sin(F.ph), r[:, 3] - 0.5], axis=1) * 0.9
        k = np.clip(ju, 0, 1)[:, None]
        k2 = k * k * (3 - 2 * k)
        Pj = R + (body + off - R) * k2 + np.array([0, 0, 1.6]) * np.sin(np.pi * k)
        P[jumping] = Pj[jumping]
    P[gone] = np.nan
    F.set(P, t)
    # the gold strips on the rug
    w = (x1 - x0) / NSTRIP
    for k, o in enumerate(D["strips"]):
        xc = x0 + (k + 0.5) * w
        on_t = T["wave0"] + 0.25 + 0.75 * (k + 0.5) / NSTRIP
        off_t = T["roll0"] + clamp((xc - xa) / (xb - xa)) * (T["roll1"] - T["roll0"]) + 0.04
        o.hide_render = not (on_t <= t < off_t)


def apply_puff(t):
    ev = D.get("puff_ev")
    F = D["puff"]
    if not ev: F.hide(); return
    tp, P0 = ev
    u = (t - tp) / 0.5
    if not (0 <= u < 1): F.hide(); return
    d = np.stack([np.cos(F.ph) * F.r[:, 1], np.sin(F.ph) * F.r[:, 1], F.r[:, 2] - 0.3], axis=1) * 2.2
    P = np.array(P0) + d * u - np.array([0, 0, 2.5]) * u * u
    F.set(P, t, 1.0 - 0.5 * u)


def strips_hide():
    for o in D["strips"]: o.hide_render = True


# =============================================================================== per-frame reset
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.at(1000 + i * 30, 1000, 0); c.pose(); c.face(D["defface"].get(c.name, "neutral")); show(c.root, True)
    D["toby_hidden"] = True
    for o in D["tfinger"].values(): o.hide_render = True
    D["kick"] = 0.0; D["zaptext"] = -9; D["zapq"] = []; D["camargs"] = None; D["tgt"] = None; D["keyp_override"] = None
    D["room"] = None; D["set"] = None; D["spot_on"] = None; D["puff_ev"] = None; D["broom_head"] = None
    D["sock_pull"] = 0.0; D["tlift"] = None; D["feet"] = None
    for sp_ in D["sparks"]: sp_.hide()
    show_pov(False); hide_spots(); D["flakes"].hide(); D["puff"].hide(); strips_hide()
    for k in ("jar", "jarlid", "broom", "tape", "case", "case2", "pillow", "mug", "brief", "longtie"):
        D[k].hide_render = True
    show(D["present"], False); D["plid"].location = (0, 0, 0.95); D["plid"].rotation_euler = (0, 0, 0); D["pglow"].data.energy = 0
    for o in D["psocks"] + D["socks"][9:]: o.hide_render = True
    show(D["knobface"], False)
    D["mb_flag"].rotation_euler = (math.radians(-90), 0, 0)
    D["mb_snow"].location = (6.0, 16.6, 4.2); D["mb_snow"].hide_render = False
    for o in D["puffs"]: o.hide_render = True
    for w in (D["wreath_in"], D["wreath_out"]):
        w.scale = (1, 1, 1); w.location.z = 5.15; w.rotation_euler = (0, 0, 0)
    show(D["dadtie"], True)
    for o in D["coat"]: o.hide_render = True
    for o in D["streaks"]: o.hide_render = True
    D["aura"].data.energy = 0.0
    for o in D["dglasses"]: o.data.materials[0] = mat("#222222")


# ---- cast helpers
def toby_at(x, y, yaw=0, face="neutral"):
    c = D["toby"]; c.at(x, y, yaw); c.face(face); D["toby_hidden"] = False; return c


def finger(side, on=True):
    D["tfinger"][side].hide_render = not on


def touch(c, side, P, yaw, gap=0.4, t=0.0, seed=0, idle=0.2, other=(8, 6), head=(0, 0, 0)):
    """Figure c reaches its straight arm toward P (fingertip `gap` short). Returns the fingertip."""
    if side == "R": c.idle(t, seed, idle, armL=other, head=head)
    else: c.idle(t, seed, idle, armR=other, head=head)
    along = 2.37 if c is D["toby"] else 1.95
    stand_reach(c, side, P, yaw, gap, along)
    aim_arm(c, side, P)
    if c is D["toby"]: finger(side)
    return tip(c, side, along)


def dancer_at(t, x, y, yaw=0, speed=1.0, style=None):
    dj = D["dj"]; dj.at(x, y, yaw); dj.dance(t, style=style, speed=speed)
    return dj.c


def carry(o, p, rot=(0, 0, 0)):
    o.hide_render = False; o.parent = None; o.location = Vector(p); o.rotation_mode = 'XYZ'; o.rotation_euler = rot


def nod(t, t0, a=14):
    return a * math.sin(math.pi * clamp((t - t0) / 0.45)) if t >= t0 else 0.0


def arms_crossed(c, t, seed=0, head=(0, 0, 0), bob=0.0):
    c.idle(t, seed, 0.25, armL=(76, -46), armR=(68, -46), head=head, bob=bob)


def jerk(c, t, tz, side="R", base=(70, 0), face="shocked"):
    """After a zap: the arm snaps back, body jolts."""
    a = t - tz
    if a < 0: return False
    k = math.exp(-a * 5)
    arm = (base[0] * 0.3 + 20 * k, base[1] - 10)
    if side == "R": c.pose(armR=(arm[0] + 30, -20 - 30 * k), armL=(10, 8), head=(0, -8 * k, 6 * k), lean=-6 * k, bob=0.1 * k)
    else: c.pose(armL=(arm[0] + 30, -20 - 30 * k), armR=(10, 8), head=(0, -8 * k, -6 * k), lean=-6 * k, bob=0.1 * k)
    c.face(face)
    return True


# ---- sets
def hall(t, mood="hall", dancer="win"):
    setmood(mood); D["set"] = "H"; D["room"] = "H"
    if dancer == "win": dancer_at(t, 7.2, 12.4, 0)
    elif dancer == "side": dancer_at(t, 3.6, 11.2, 0)


def yard(t, dancer=(-8.5, 19.6)):
    setmood("yard"); D["set"] = "Y"; D["room"] = None
    if dancer: dancer_at(t, dancer[0], dancer[1], yaw_to(dancer[0], dancer[1], 3, 10))


def school(t, room="SC"):
    setmood("school"); D["set"] = "SC"; D["room"] = room
    dancer_at(t, SX + 5.0, 11.6, 0) if room == "SC" else dancer_at(t, SX + 10.5, 11.6, -30)


def lroom(t, mood="lr_eve", dancer="tree"):
    setmood(mood); D["set"] = "LR"; D["room"] = "LR"
    if dancer == "win": dancer_at(t, LX - 4.5, 14.5, 0)
    elif dancer == "tree": dancer_at(t, LX + 8.6, 0.0, yaw_to(LX + 8.6, 0.0, LX, -4))
    elif isinstance(dancer, tuple): dancer_at(t, dancer[0], dancer[1], dancer[2] if len(dancer) > 2 else 0)


def present_under_tree():
    pr = D["present"]; show(pr, True); pr.location = (LX + 5.3, 3.4, 0.03); pr.rotation_euler = (0, 0, 0.3)


# =============================================================================== shots
def make_shots(S):
    T = D["T"]; sp = T["span"]
    build_timelines()
    shots = []

    def shot(t0, fn): shots.append((t0, fn))

    h, r1, r2, r3, r4, r5 = T["hook"], T["r1"], T["r2"], T["r3"], T["r4"], T["r5"]
    toby = D["toby"]; jay = D["jay"]; mom = D["mom"]; dad = D["dad"]; cr = D["crowd"]
    LKN = Vector((0.0, 2.87, 0.0))      # where Toby stands for a left-hand touch of the front knob

    def cuts(r, beat):
        return [sp[beat][0] - 0.005] + [x - 0.02 for x in r[1:]]

    # ================= HOOK
    def pov_knob(S, t, tz, cam_p=(0.2, 0.2, 5.3), cam_g=(0.9, 5.6, 4.1), lens=22, approach=None, size=1.8, text=True, mood="hall", roll=-3):
        hall(t, mood)
        C(S, cam_p, cam_g, lens, roll, 0.012, t)
        ft = KNOB + Vector((-0.06, -0.6, -0.04))
        if approach is not None:          # (t0, t1): hand travels in from the lower right
            u = ease(clamp((t - approach[0]) / (approach[1] - approach[0])))
            ft = (KNOB + Vector((0.9, -2.4, -1.4))).lerp(ft, u)
        else:
            rec = 0.25 * math.exp(-max(0.0, t - tz - 0.05) * 6) * (t > tz + 0.05)
            ft = ft + Vector((0.05, -rec, -rec * 0.4))
        pov_point(S, "R", ft, spread=1.3, down=2.3)
        if approach is None or t >= approach[1]:
            zap(S, t, tz, ft, KNOB + Vector((0, -0.24, 0)), size, 0, 0.16, text)
        return ft

    shot(0.0, lambda S, t: pov_knob(S, t, 0.0, size=2.6) and None)

    def h2(S, t):                                   # the neighbour across the street
        yard(t, dancer=(-17.0, 33.4))
        nb = cr[6]; tz = h[4] + 0.02
        nb.at(NB_KNOB.x, NB_KNOB.y - 3.8, 90)
        nb.idle(t, 6, 0.3, armL=(40 + 30 * math.sin(t * 9), 30), head=(-10, 0, 0))
        aim_arm(nb, "R", NB_KNOB)
        ft = tip(nb, "R", 1.95)
        if t >= tz:
            k = math.exp(-(t - tz) * 5)
            nb.pose(armR=(20, 40 + 30 * k), armL=(30, 12), head=(-45 * ramp(t, tz, tz + 0.15), -6, 0), lean=-6 * k, bob=0.12 * k)
            nb.face("shocked")
        else:
            nb.face("happy")
        zap(S, t, tz, ft, NB_KNOB + Vector((0, -0.24, 0)), 1.2, 0, 0.1, True)
        cam(S, t, h[3] - 0.05, h[6], (-6.2, 29.4, 5.2), (-6.6, 29.9, 5.1), (-12.2, 35.0, 4.0), (-12.3, 35.0, 4.1), lens=26, shake=0.012)
    shot(h[3] - 0.05, h2)

    def h3(S, t):                                   # Mom at the closet knob
        hall(t, dancer=None)
        tz = h[5] + 0.1
        ft = touch(mom, "R", CLOSET_KNOB, 90, 0.38, t, 3)
        mom.face("happy")
        if t >= tz:
            jerk(mom, t, tz, "R")
            mom.pose(armR=(25, 35), armL=(15, 8), head=(40 * ramp(t, tz, tz + 0.2), -4, 0), lean=-6 * math.exp(-(t - tz) * 4))
            mom.face("shocked")
        zap(S, t, tz, ft, CLOSET_KNOB + Vector((-0.2, 0, 0)), 1.1, 0, 0.1, True)
        dancer_at(t, 5.0, -14.6, 0)
        cam(S, t, h[5] - 0.05, h[6], (9.3, 5.3, 5.2), (9.2, 5.0, 5.1), (7.2, 1.2, 3.9), (7.3, 1.3, 4.0), lens=26, shake=0.012)
    shot(h[5] - 0.05, h3)

    def h4(S, t):                                   # "Except me." CU, hair rises under the beanie
        hall(t)
        c = toby_at(0.0, 1.0, 0, "neutral")
        c.idle(t, 1, 0.25, armL=(6, 6), armR=(6, 6), head=(0, 2, 0))
        cam_face(S, t, c, 8.4, lens=40, t0=h[6] - 0.05, t1=h[8], push=1.6, up=0.6, side=0.3, dz=0.15)
    shot(h[6] - 0.05, h4)

    def toby_knob(t, tz, side="L", size=1.4, face="neutral", gap=0.4, slot=0, text=False, kick_a=0.14, rev=False, head=(0, 0, 0)):
        c = toby_at(0, 0, 180, face)
        ft = touch(c, side, KNOB, 180, gap, t, 1, head=head)
        p0, p1 = (KNOB + Vector((0, -0.25, 0)), ft) if rev else (ft, KNOB + Vector((0, -0.25, 0)))
        zap(S, t, tz, p0, p1, size, slot, kick_a, text)
        return c, ft

    def h5(S, t):                                   # "I bite back": Toby zaps the knob, deadpan
        hall(t)
        c, ft = toby_knob(t, h[10], "R", 1.5, text=True, head=(-62, 4, 0))
        cam(S, t, h[8] - 0.04, sp["hook"][1], (8.6, 5.3, 5.4), (8.0, 5.2, 5.2), (2.0, 3.6, 4.0), (2.1, 3.7, 4.1), lens=26, shake=0.012)
    shot(h[8] - 0.04, h5)

    # ================= REFRAIN 1: training montage in the hallway (POV knob / rail / POV rail / hooks / knob CU)
    c1 = cuts(r1, "refrain1")

    def rail_pt(y): return Vector((-5.67, y, rail_z(y)))

    def r1_0(S, t):
        pov_knob(S, t, r1[0], (0.2, 1.9, 4.9), (1.5, 5.6, 3.8), 26, size=1.3, text=False, roll=4)
    shot(c1[0], r1_0)

    def r1_1(S, t):
        hall(t)
        c = toby_at(0, 0, -50); P = rail_pt(-4.0)
        ft = touch(c, "L", P, -50, 0.4, t, 2)
        zap(S, t, r1[1], ft, P, 1.3, 0, 0.14)
        hp = c.head_pos()
        C(S, hp + Vector((-1.4, -6.8, 0.4)), hp + Vector((-1.4, 0.4, -0.9)), 30, -3, 0.012, t)
    shot(c1[1], r1_1)

    def r1_2(S, t):
        hall(t)
        P = rail_pt(-3.2)
        C(S, (-2.7, -5.6, 4.9), P + Vector((0.4, 0.6, -0.3)), 26, 6, 0.012, t)
        ft = P + Vector((0.42, -0.12, -0.05))
        pov_point(S, "R", ft, 1.3, 2.2)
        zap(S, t, r1[2], ft, P + Vector((0.12, 0, 0)), 1.3, 0, 0.14)
    shot(c1[2], r1_2)

    def r1_3(S, t):
        hall(t)
        c = toby_at(0, 0, 90); P = Vector((9.08, -4.4, HOOK_Z + 0.06))
        ft = touch(c, "L", P, 90, 0.4, t, 3)
        zap(S, t, r1[3], ft, P, 1.3, 0, 0.14)
        C(S, (9.2, 0.9, 5.4), (7.3, -5.0, 4.6), 28, 2, 0.012, t)
    shot(c1[3], r1_3)

    def r1_4(S, t):
        hall(t)
        c, ft = toby_knob(t, r1[4], "L", 1.6, head=(55, 4, 0))
        C(S, (-5.6, 4.9, 5.4), (0.9, 3.8, 4.2), 28, 0, 0.012, t)
    shot(c1[4], r1_4)

    # ================= CHARGE: socks shuffle (insert) -> CU Toby glowing, one nod
    ch = T["charge"]

    def ch1(S, t):
        hall(t)
        u = clamp((t - sp["charge"][0]) / (ch[2] - sp["charge"][0]))
        y = lerp(2.0, -4.2, u)
        c = toby_at(0.2 * math.sin(t * 9), y, 0, "neutral")
        ph = t * 2.6
        c.walk(ph, 1.2, head=(0, 6, 0), lean=12)
        s = math.sin(ph * 2 * math.pi)
        c.pose(armL=(-s * 40, 28), armR=(s * 40, 28), legL=s * 30, legR=-s * 30, lean=14, twist=12 * s, bob=0.08 * abs(s))
        for i, o in enumerate(D["streaks"]):
            lg = c.lgL if i % 2 == 0 else c.lgR
            fp = c._chain(c.root, c.hip, lg) @ Vector((0, 0, -1.9))
            o.hide_render = False
            o.location = fp + Vector((0.25 * (i // 2 - 1), 0.9 + 0.5 * (i // 2), 0.05 + 0.08 * (i // 2)))
            o.scale = (1, 1.0 + 0.5 * (i // 2), 1)
        C(S, (1.3, -9.8, 1.1), (0.1, y, 0.9), 30, -2, 0.02, t)
    shot(sp["charge"][0] - 0.005, ch1)

    def ch2(S, t):
        hall(t)
        c = toby_at(0.0, -5.2, -8, "neutral")
        c.idle(t, 2, 0.2, armL=(6, 10), armR=(6, 10), head=(0, 2 + nod(t, ch[3]), 0))
        D["aura"].data.energy = 260; D["aura"].location = c.head_pos() + Vector((0.6, 1.6, -1.2))
        cam_face(S, t, c, 7.0, lens=36, t0=ch[2] - 0.08, t1=sp["charge"][1], push=1.4, up=0.3, side=-0.8, dz=-0.7)
    shot(ch[2] - 0.08, ch2)

    # ================= ZAPPED: knob (wreath jumps) / mailbox (flag + snow) / Jay's ear
    z = T["zapped"]

    def wreath_jump(t, tz, w):
        a = t - tz
        if a >= 0:
            k = math.exp(-a * 7) * math.sin(a * 30)
            w.location.z = 5.15 + 0.25 * abs(k); w.rotation_euler = (0, 0.12 * k, 0); s = 1 + 0.08 * abs(k); w.scale = (s, s, s)

    def z1(S, t):                                   # "I zapped": frontal CU, reaching for the knob
        hall(t)
        c, ft = toby_knob(t, z[3], "R", 1.4)
        hp = c.head_pos()
        cam(S, t, z[1] - 0.06, z[3] - 0.07, hp + Vector((1.0, 2.5, 0.3)), hp + Vector((0.9, 2.3, 0.25)), hp + Vector((-0.6, 0, -0.5)), lens=24, shake=0.012)
    shot(z[1] - 0.06, z1)

    def z1b(S, t):                                  # "the doorknob": over the shoulder, spark + the wreath jumps
        hall(t)
        c, ft = toby_knob(t, z[3], "R", 1.5, text=True)
        wreath_jump(t, z[3], D["wreath_in"])
        cam(S, t, z[3] - 0.07, z[4], (-3.2, -1.6, 6.2), (-2.9, -0.9, 6.0), (1.2, 5.4, 4.3), lens=26, shake=0.012)
    shot(z[3] - 0.07, z1b)

    def mailbox_fx(t, tz):
        a = t - tz
        if a >= 0:
            D["mb_flag"].rotation_euler = (math.radians(-90 + 90 * clamp(back(a / 0.18))), 0, 0)
            D["mb_snow"].location = (6.0, 16.6, 4.2 + 1.8 * a - 6 * a * a if a < 0.3 else -80)
            for i, o in enumerate(D["puffs"]):
                if a < 0.6:
                    ang = i * 0.9; o.hide_render = False
                    o.location = (6.0 + math.cos(ang) * 1.6 * a * 2, 16.6 + math.sin(ang) * 1.2 * a * 2, 4.3 + 2.4 * a - 3 * a * a)
                    s_ = 1.0 + 1.5 * a; o.scale = (s_, s_, s_)

    MBP = Vector((5.45, 16.2, 3.3))

    def z2(S, t):
        yard(t, dancer=(-0.8, 19.8))
        tz = z[5] + 0.12
        c = toby_at(0, 0, 90)
        ft = touch(c, "R", MBP, 90, 0.4, t, 4)
        zap(S, t, tz, ft, MBP, 1.3, 0, 0.12, True)
        mailbox_fx(t, tz)
        cam(S, t, z[4] - 0.02, z[6], (9.4, 11.2, 5.4), (8.9, 11.6, 5.2), (4.3, 15.4, 3.9), (4.4, 15.5, 3.9), lens=28, shake=0.012)
    shot(z[4] - 0.02, z2)

    def ear_pt():
        return jay._chain(jay.root, jay.hip, jay.neck, jay.headpiv) @ Vector((0.78, 0, 0.9))

    def ear_yaw():
        """Reach the ear from Jay's front-right (60 deg off his side), so my arm passes in front of his shoulder."""
        a = jay.root.rotation_euler.z
        right = Vector((math.cos(a), math.sin(a), 0)); fwd = Vector((math.sin(a), -math.cos(a), 0))
        d = (right * 0.5 + fwd * 0.87).normalized()
        return math.degrees(math.atan2(-d.x, d.y))

    def z3(S, t):
        yard(t)
        tz = z[7] + 0.05
        jay.at(2.0, 19.6, 15)
        jay.idle(t, 3, 0.6, armL=(40 + 15 * math.sin(t * 5), -10), armR=(4, 2), head=(10, 0, -16))
        jay.face("talk" if t < tz else "shocked")
        c = toby_at(0, 0, -90)
        ft = touch(c, "L", ear_pt(), ear_yaw(), 0.75, t, 5)
        zap(S, t, tz, ft, ear_pt(), 0.7, 0, 0.08)
        cam(S, t, z[6] - 0.04, sp["zapped"][1], (-1.8, 12.8, 5.2), (-1.4, 13.4, 5.1), (3.0, 18.6, 4.4), lens=28, shake=0.012)
    shot(z[6] - 0.04, z3)

    # ================= JAYHAIR: CU Jay (tall hair, cap on top, grin) -> Jay posing at his locker, two kids copy
    jh = T["jayhair"]

    def j1(S, t):
        yard(t, dancer=(0.6, 32.6))
        jay.at(2.0, 19.6, 10)
        jay.idle(t, 3, 0.4, armL=(10, 6), armR=(10, 6), head=(0, -4, 4 * math.sin(t * 2)))
        jay.face("grin")
        cam_face(S, t, jay, 7.2, lens=36, t0=sp["jayhair"][0], t1=jh[5], push=1.5, up=0.6, side=0.6, dz=0.0)
    shot(sp["jayhair"][0] - 0.005, j1)

    def j2(S, t):
        school(t, "COR")
        camp = Vector((SX - 12.6, 10.0, 5.4))
        jx, jy = SX - 6.4, 12.1
        jay.at(jx, jy, yaw_to(jx, jy, camp.x, camp.y) + 20)
        sw = math.sin(t * 3)
        jay.pose(armL=(160, 40), armR=(20, 30), head=(-10 + 6 * sw, -6, 10), lean=-4, twist=10, bob=0.05 * sw)
        jay.face("grin")
        for k, (x, i) in enumerate(((SX - 2.4, 3), (SX + 1.6, 1))):
            cc = cr[i]; cc.at(x, 12.0, yaw_to(x, 12.0, camp.x, camp.y))
            cc.pose(armL=(150, 30), armR=(20, 30), head=(0, -6, 6), bob=0.04 * math.sin(t * 4 + k))
            cc.face("happy")
        dancer_at(t, SX + 12.0, 11.8, yaw_to(SX + 12.0, 11.8, camp.x, camp.y))
        cam(S, t, jh[5] - 0.04, sp["jayhair"][1], camp, camp + Vector((0.6, 0.1, -0.1)), (SX - 2.0, 12.6, 4.0), lens=26, shake=0.012)
    shot(jh[5] - 0.04, j2)

    # ================= REFRAIN 2: POV mailbox / Jay's ear / POV high five Jay / POV hook + flying sock / knob + EVERYTHING sticks
    c2 = cuts(r2, "refrain2")

    def r2_0(S, t):
        yard(t, dancer=(-0.8, 19.8))
        C(S, (3.4, 14.4, 4.8), MBP + Vector((0.2, 0.3, 0.1)), 26, -4, 0.012, t)
        ft = MBP + Vector((-0.4, -0.12, 0.0))
        pov_point(S, "R", ft, 1.3, 2.2)
        zap(S, t, r2[0], ft, MBP, 1.3, 0, 0.14)
        D["mb_flag"].rotation_euler = (0, 0, 0)
        mailbox_fx(t, r2[0] + 10)
    shot(c2[0], r2_0)

    def r2_1(S, t):
        yard(t)
        jay.at(2.0, 19.6, 15)
        jay.idle(t, 3, 0.3, armL=(10, 6), armR=(4, 2), head=(0, 0, -16)); jay.face("grin")
        c = toby_at(0, 0, -90)
        ft = touch(c, "L", ear_pt(), ear_yaw(), 0.75, t, 5)
        zap(S, t, r2[1], ft, ear_pt(), 0.8, 0, 0.12)
        hp = jay.head_pos()
        C(S, hp + Vector((-3.0, -5.4, 0.3)), hp + Vector((1.0, 0, -0.6)), 30, 4, 0.012, t)
    shot(c2[1], r2_1)

    def r2_2(S, t):
        yard(t)
        jay.at(2.4, 19.8, 0)
        camp = Vector((2.7, 14.6, 4.7))
        jay.idle(t, 3, 0.2, armL=(10, 6)); jay.face("grin")
        Cpt = jay._chain(jay.root, jay.hip) @ jay.shR.location + Vector((0.1, -2.0, 0.5))
        aim_arm(jay, "R", Cpt)
        hand = tip(jay, "R", 1.95)
        C(S, camp, jay.head_pos().lerp(hand, 0.5) + Vector((0, 0, -0.4)), 24, -5, 0.012, t)
        palm = hand + (camp - hand).normalized() * 0.42
        pov_open(S, "R", palm)
        zap(S, t, r2[2], palm, hand, 1.0, 0, 0.14)
    shot(c2[2], r2_2)

    def r2_3(S, t):
        hall(t)
        P = Vector((9.08, -6.8, HOOK_Z + 0.06))
        C(S, (6.6, -4.8, 4.9), P + Vector((-0.2, 0.4, -0.4)), 26, 5, 0.012, t)
        ft = P + Vector((-0.42, 0.1, -0.08))
        pov_point(S, "R", ft, 1.3, 2.2)
        zap(S, t, r2[3], ft, P, 1.3, 0, 0.14)
        # a sock flies out of the basket onto my sleeve
        o = D["socks"][9]; o.hide_render = False
        sl = D["pov"]["pR"].matrix_basis @ Vector((0.2, 0.35, 2.0))
        u = ease(clamp((t - r2[3]) / 0.15))
        o.location = (BASKET + Vector((0, 3.4, 0.4))).lerp(sl, u); o.rotation_euler = (1.2, 0.4 + u * 3, 0.3)
    shot(c2[3], r2_3)

    def r2_4(S, t):
        hall(t)
        c, ft = toby_knob(t, r2[4], "L", 1.7, head=(55, 4, 0))
        D["aura"].data.energy = 220; D["aura"].location = c.head_pos() + Vector((0.6, 1.6, -1.2))
        cam(S, t, c2[4], sp["refrain2"][1], (-6.0, 4.6, 5.8), (-5.8, 4.5, 5.7), (1.6, 1.6, 3.4), lens=20, shake=0.012)
    shot(c2[4], r2_4)

    # ================= STUCK: Toby covered (socks + balloon) -> pulls a sock off his arm, it snaps back
    st = T["stuck"]

    def s1(S, t):
        hall(t)
        c = toby_at(0.4, -2.4, 6, "neutral")
        c.idle(t, 2, 0.25, armL=(6, 14), armR=(6, 14))
        D["aura"].data.energy = 140; D["aura"].location = c.head_pos() + Vector((0.6, 1.6, -1.2))
        cam(S, t, sp["stuck"][0], st[2], (-1.6, -11.2, 5.2), (-1.2, -10.2, 5.0), (0.9, -2.4, 3.6), (0.9, -2.4, 3.8), lens=30, shake=0.012)
    shot(sp["stuck"][0] - 0.005, s1)

    def s2(S, t):
        hall(t)
        c = toby_at(0.4, -2.4, 6, "neutral")
        rel = st[3] + 0.02
        pull = 0.9 * ease(clamp((t - (st[2] - 0.1)) / 0.3)) if t < rel else 0.9 * math.exp(-(t - rel) * 18) * math.cos((t - rel) * 40)
        D["sock_pull"] = max(-0.05, pull)
        c.pose(armR=(14, 34), armL=(62, -48 + 10 * (pull > 0.1)), head=(28, 12, 0))
        cam_face(S, t, c, 6.0, lens=34, t0=st[2] - 0.04, t1=sp["stuck"][1], push=0.8, up=-0.2, side=1.2, dz=-1.1)
    shot(st[2] - 0.04, s2)

    # ================= SCHOOL: classroom. Front (nine socks) -> balloon -> his back (Dad's tie)
    scw = T["school"]
    KIDS = [(SX - 8.5, 2.4, 0), (SX - 4.5, 2.4, 1), (SX - 0.5, 2.4, 7), (SX + 9.5, 2.4, 5)]

    def classroom(t, look=None, jay_wave=True):
        school(t)
        lk = look or (SX + 5.0, -3.0)
        for (x, y, i) in KIDS:
            cc = cr[i]; cc.at(x, y, yaw_to(x, y, *lk))
            cc.idle(t, i, 0.3, armL=(10, 6), armR=(10, 6), head=(0, 4, 0)); cc.face("shocked" if i % 2 == 0 else "worried")
        j = jay; jx, jy = SX + 3.5, 2.6
        j.at(jx, jy, yaw_to(jx, jy, *lk))
        if jay_wave: j.idle(t, 3, 0.3, armL=(10, 6), armR=(165, 25 + 20 * math.sin(t * 9)))
        else: j.idle(t, 3, 0.3, armL=(10, 6), armR=(10, 6))
        j.face("grin")
        te = cr[4]; te.at(SX - 1.6, 6.2, yaw_to(SX - 1.6, 6.2, *lk)); te.idle(t, 4, 0.3, armR=(40, 10)); te.face("shocked")

    def walk_toby(t, t0, x0, x1, dur, y=-3.0):
        u = clamp((t - t0) / dur)
        x = lerp(x0, x1, u)
        c = toby_at(x, y, -90, "neutral")
        if u < 1: c.walk(t * 1.6, 0.8, head=(0, 2, 0))
        else: c.idle(t, 1, 0.25, armL=(6, 8), armR=(6, 8))
        return c, x

    def sc1(S, t):
        classroom(t)
        c, x = walk_toby(t, sp["school"][0], SX + 9.5, SX + 5.5, 0.9)
        cam(S, t, sp["school"][0], scw[2], (SX - 0.8, -8.4, 5.0), (SX - 0.2, -7.6, 4.8), (SX + 5.6, -3.0, 3.3), (SX + 5.5, -3.0, 3.5), lens=28, shake=0.012)
    shot(sp["school"][0] - 0.005, sc1)

    def sc2(S, t):
        classroom(t)
        c = toby_at(SX + 5.5, -3.0, -90, "neutral")
        c.idle(t, 1, 0.25, armL=(6, 8), armR=(6, 8), head=(0, -6, 0))
        hp = c.head_pos()
        cam(S, t, scw[2] - 0.03, scw[4], hp + Vector((-5.0, -3.2, -1.2)), hp + Vector((-4.6, -2.8, -0.4)), hp + Vector((0, 0, 0.6)), hp + Vector((0, 0, 1.6)),
            lens=32, shake=0.012)
    shot(scw[2] - 0.03, sc2)

    def dad_tied(t, x_toby, y=-3.0, walk=True, wave_t=None):
        """Dad attached to my back by his tie, 3.7 behind me (+x), facing my back, mug + briefcase."""
        d = dad; dx = x_toby + 3.7
        d.at(dx, y, -90)
        if walk: d.walk(t * 1.6 + 0.5, 0.6, head=(0, 0, 0), lean=-6)
        else: d.idle(t, 5, 0.25, armL=(14, 8), armR=(30, 6))
        if wave_t is not None and t >= wave_t:
            w = ease((t - wave_t) / 0.2)
            d.pose(armL=(lerp(14, 150, w), lerp(8, 30, w) + 15 * math.sin((t - wave_t) * 14) * w), armR=(30, 6), lean=-6, head=(35 * w, 0, 0))
        d.face("neutral")
        show(D["dadtie"], False)
        a = d._chain(d.root, d.hip) @ Vector((0, -0.56, 1.85))
        b = toby._chain(toby.root, toby.hip) @ Vector((0, 0.56, 1.85))
        lt = D["longtie"]; lt.hide_render = False
        place_between(lt, a, b); lt.location.z -= 0.05
        carry(D["mug"], d.hand("R", 2.1) + Vector((0, 0, 0.35)), (0, 0, math.radians(-90)))
        carry(D["brief"], d.hand("L", 2.25) + Vector((0, 0, -0.5)), (0, 0, math.radians(-90)))
        return d

    def sc3(S, t):
        classroom(t, jay_wave=False)
        c = toby_at(SX + 5.5, -3.0, -90, "neutral")
        c.idle(t, 1, 0.25, armL=(6, 8), armR=(6, 8))
        dad_tied(t, SX + 5.5, walk=False)
        cam(S, t, scw[4] - 0.03, sp["school"][1], (SX + 8.4, -9.0, 4.6), (SX + 8.0, -8.4, 4.6), (SX + 6.4, -3.0, 3.4), lens=30, shake=0.012)
    shot(scw[4] - 0.03, sc3)

    dw = T["dad"]

    def d1(S, t):
        classroom(t, look=(SX + 7.0, -3.0))
        c, x = walk_toby(t, sp["dad"][0], SX + 5.5, SX + 3.0, 1.2)
        dad_tied(t, x, walk=t < sp["dad"][0] + 1.2)
        cam(S, t, sp["dad"][0], dw[3], (SX + 6.0, -14.5, 5.4), (SX + 6.2, -13.6, 5.2), (SX + 6.0, -2.5, 3.6), lens=26, shake=0.012)
    shot(sp["dad"][0] - 0.005, d1)

    def d2(S, t):
        classroom(t, look=(SX + 7.0, -3.0))
        c = toby_at(SX + 3.0, -3.0, -90, "neutral"); c.idle(t, 1, 0.2)
        d = dad_tied(t, SX + 3.0, walk=False, wave_t=dw[3])
        hp = d.head_pos()
        cam(S, t, dw[3] - 0.03, sp["dad"][1], hp + Vector((-2.6, -7.0, 0.3)), hp + Vector((-2.3, -6.3, 0.2)), hp + Vector((0, 0, -0.8)), lens=30, shake=0.012)
    shot(dw[3] - 0.03, d2)

    # ================= BAN (living room, day): Mom pinches the socks -> wraps them, present under the tree
    bn = T["ban"]

    def b1(S, t):
        lroom(t, "lr_day", "win")
        m = mom; m.at(LX - 1.0, 1.0, -20)
        m.idle(t, 3, 0.2, armR=(95, 6), armL=(10, 6), head=(-14, 4, 0)); m.face("angry" if t >= bn[1] else "neutral")
        hd = m.hand("R", 2.05)
        for k, o in enumerate(D["socks"][10:12]):
            o.hide_render = False; o.location = hd + Vector((0.18 * k - 0.09, -0.05, -0.75 - 0.1 * k)); o.rotation_euler = (0, 0.1 * k, 0.2 + 0.4 * k)
        cam_face(S, t, m, 6.4, lens=34, t0=sp["ban"][0], t1=bn[2], push=1.0, up=0.0, side=1.2, dz=-1.0)
    shot(sp["ban"][0] - 0.005, b1)

    def b2(S, t):
        lroom(t, "lr_day", "win")
        u = ease(clamp((t - (bn[2] - 0.05)) / 0.5))
        m = mom; m.at(LX + 2.8, 0.4, yaw_to(LX + 2.8, 0.4, LX + 5.3, 3.4))
        m.pose(armL=(60 + 25 * u, 6), armR=(60 + 25 * u, 6), lean=22 * u, head=(0, 14 * u, 0)); m.face("determined")
        pr = D["present"]; show(pr, True)
        hd = (m.hand("L", 2.2) + m.hand("R", 2.2)) / 2
        pr.location = hd.lerp(Vector((LX + 5.3, 3.4, 0.03)), u) + Vector((0, 0, -0.45 * (1 - u)))
        pr.rotation_euler = (0, 0, 0.3)
        c = toby_at(LX - 2.6, -2.0, yaw_to(LX - 2.6, -2.0, LX + 4.0, 2.0), "neutral")
        c.idle(t, 2, 0.2, armL=(6, 14), armR=(6, 14))
        cam(S, t, bn[2] - 0.05, sp["ban"][1], (LX - 6.0, -8.6, 5.4), (LX - 5.4, -8.2, 5.2), (LX + 1.0, 1.0, 3.2), lens=24, shake=0.012)
    shot(bn[2] - 0.05, b2)

    # ================= REFRAIN 3: thin socks. Sparks shrink, one stuck thing falls per ZAP; ZAP 5: the knob zaps ME
    c3 = [sp["refrain3"][0] - 0.005, r3[4] - 0.02]

    def r3a(S, t):
        hall(t)
        c = toby_at(0, 0, 180, "neutral")
        ft = touch(c, "L", KNOB, 180, 0.42, t, 1, head=(50, 4, 0))
        for i, x in enumerate(r3[:4]):
            zap(S, t, x, ft, KNOB + Vector((0, -0.25, 0)), (1.0, 0.6, 0.35, 0.18)[i], i % 3, (0.1, 0.07, 0.05, 0.03)[i])
        cam(S, t, c3[0], c3[1], (-5.0, 5.0, 6.0), (-4.8, 4.9, 5.9), (0.6, 3.2, 3.0), lens=22, shake=0.012)
    shot(c3[0], r3a)

    def r3b(S, t):
        hall(t)
        c, ft = toby_knob(t, r3[4], "L", 1.8, rev=True, kick_a=0.2, head=(55, 4, 0))
        C(S, (-4.4, 4.9, 5.0), (0.8, 3.7, 4.4), 34, -3, 0.012, t)
    shot(c3[1], r3b)

    # ================= BITE: CU Toby staring at the knob -> the knob grins (cartoon eyes) for a second
    bt = T["bite"]

    def bi1(S, t):
        hall(t, dancer="side")
        c = toby_at(0.4, 2.6, 192, "neutral")
        c.idle(t, 2, 0.15, armL=(6, 8), armR=(6, 8), head=(-14, 16, 0))
        hp = c.head_pos()
        cam(S, t, sp["bite"][0], bt[3], hp + Vector((2.2, 3.4, 0.2)), hp + Vector((1.8, 2.9, 0.1)), hp + Vector((0, 0, -0.4)), lens=34, shake=0.012)
    shot(sp["bite"][0] - 0.005, bi1)

    def bi2(S, t):
        hall(t, dancer="side")
        on = bt[3] <= t < bt[3] + 0.75
        kf = D["knobface"]; show(kf, on)
        if on: s_ = 1.0 + 0.15 * math.exp(-(t - bt[3]) * 10); kf.scale = (s_, s_, s_)
        cam(S, t, bt[3] - 0.06, sp["bite"][1], (0.4, 3.4, 4.0), (0.6, 3.9, 3.9), KNOB + Vector((0.5, 0, 0.6)), lens=32, shake=0.01)
    shot(bt[3] - 0.06, bi2)

    # ================= GLITTER (Christmas Eve): Jay carries the jar, trips on the rug corner -> slow-mo wave -> gold rug, family in a row
    gw = T["glitter"]
    t_trip = gw[3]
    JAYP0, JAYP1 = Vector((LX - 6.0, -8.6)), Vector((LX - 5.0, -5.4))

    def family_couch(t, face="happy"):
        mom.sit(LX - 9.7, -4.7, 90, seat=2.225, legL=78, legR=78, armL=(14, 6), armR=(22, 8), head=(-20 + 3 * math.sin(t), 4, 0))
        mom.face(face)
        dad.sit(LX - 9.7, 0.0, 90, seat=2.225, legL=78, legR=78, armL=(14, 6), armR=(22, 8), head=(-30 + 3 * math.sin(t * 1.2), 6, 0))
        dad.face("neutral")

    def jay_jar(t):
        u = clamp((t - sp["glitter"][0]) / (t_trip - sp["glitter"][0]))
        p = JAYP0.lerp(JAYP1, u)
        yw = yaw_to(JAYP0.x, JAYP0.y, JAYP1.x, JAYP1.y)
        jay.at(p.x, p.y, yw)
        if t < t_trip:
            jay.walk(t * 1.7, 0.5, arms=False); jay.pose(armL=(70, -12), armR=(70, -12), legL=20 * math.sin(t * 10), legR=-20 * math.sin(t * 10), head=(0, 10, 0))
            jay.face("happy")
            hp = (jay.hand("L", 2.1) + jay.hand("R", 2.1)) / 2 + Vector((0, 0, 0.55))
            carry(D["jar"], hp, (0, 0, math.radians(yw)))
            carry(D["jarlid"], hp + Vector((0, 0, 0.92)))
        return yw

    def g1(S, t):
        lroom(t, "lr_eve", "tree")
        family_couch(t)
        c = toby_at(LX - 2.0, 5.6, yaw_to(LX - 2.0, 5.6, LX - 6, -5), "neutral"); c.idle(t, 1, 0.25)
        jay_jar(t)
        cam(S, t, sp["glitter"][0], t_trip - 0.05, (LX + 3.4, -9.2, 6.2), (LX + 2.8, -9.0, 6.0), (LX - 5.0, -2.4, 3.0), lens=20, shake=0.012)
    shot(sp["glitter"][0] - 0.005, g1)

    def jar_fly(t):
        a = (t - t_trip) * 0.45                       # slow motion
        J0 = Vector((LX - 5.0, -4.6, 3.8))
        p = J0 + Vector((1.6 * a * 3, 1.4 * a * 3, 2.0 * a * 3 - 5.0 * (a * 3) ** 2 * 0.25))
        carry(D["jar"], p, (0.6 + a * 6, 0.3, 0.6))
        D["jarlid"].hide_render = False
        D["jarlid"].location = p + Vector((-0.6 - 2.0 * a, 0.6 + 1.0 * a, 1.0 + 2.5 * a)); D["jarlid"].rotation_euler = (a * 9, a * 5, 0)

    def jay_fall(t):
        yw = yaw_to(JAYP0.x, JAYP0.y, JAYP1.x, JAYP1.y)
        k = ease(clamp((t - t_trip) / 0.25))
        jay.at(JAYP1.x, JAYP1.y, yw, z=0.0, tilt=(38 * k, 0))
        jay.pose(armL=(120 * k + 40, 20), armR=(120 * k + 40, 20), legL=-30 * k, legR=25 * k, head=(0, -16 * k, 0))
        jay.face("shocked")

    def g2(S, t):
        lroom(t, "lr_eve", "tree")
        family_couch(t, "shocked")
        jay_fall(t); jar_fly(t)
        c = toby_at(LX - 2.0, 5.6, yaw_to(LX - 2.0, 5.6, LX - 6, -5), "shocked"); c.idle(t, 1, 0.1)
        cam(S, t, t_trip - 0.06, gw[6], (LX - 1.6, 1.2, 3.4), (LX - 1.9, 0.8, 3.3), (LX - 4.8, -4.4, 3.2), (LX - 4.4, -3.6, 2.8), lens=22, shake=0.012)
    shot(t_trip - 0.06, g2)

    def row(t, look_down=34, faces=("neutral", "neutral", "neutral")):
        for k, (who, x) in enumerate(((mom, LX - 4.3), (dad, LX), (jay, LX + 4.3))):
            who.at(x, -6.9, 180)
            who.idle(t, k, 0.15, armL=(6, 6), armR=(6, 6), head=(0, look_down, 0)); who.face(faces[k])

    def g3(S, t):
        lroom(t, "lr_eve", "tree")
        row(t)
        carry(D["jar"], (LX - 2.6, 1.4, 0.75), (math.pi / 2, 0, 0.7)); carry(D["jarlid"], (LX + 0.8, 3.2, 0.2), (0.2, 0, 0))
        c = toby_at(LX - 8.6, 5.8, yaw_to(LX - 8.6, 5.8, LX, 0), "neutral"); c.idle(t, 1, 0.2, head=(0, 20, 0))
        cam(S, t, gw[6] - 0.05, sp["glitter"][1], (LX + 0.4, 4.0, 9.6), (LX + 0.2, 3.4, 9.4), (LX + 0.0, -5.2, 2.6), (LX, -5.4, 2.8), lens=20, shake=0.01)
    shot(gw[6] - 0.05, g3)

    # ================= TRIES: broom (glitter swirls, broom sparkles) / tape (Dad's glasses sparkle) / Dad packing in the hallway
    tw = T["tries"]

    def tr1(S, t):
        lroom(t, "lr_eve", "tree")
        m = mom; mx, my = LX - 2.2, -1.6
        m.at(mx, my, 90)
        sw = math.sin(t * 9)
        m.pose(armL=(50, -10), armR=(40, -20), twist=10 * sw, head=(0, 22, 0), lean=10); m.face("determined")
        hR = m.hand("R", 2.0)
        B0 = Vector((mx + 2.6, my + 1.2 * sw, 0.1))
        bm = D["broom"]; bm.hide_render = False; bm.rotation_mode = 'QUATERNION'
        d = (hR - B0).normalized(); bm.rotation_quaternion = d.to_track_quat('Z', 'Y'); bm.location = B0
        D["broom_head"] = (B0.x, B0.y, 0.3)
        D["broom_gl"].set(ramp(t, tw[0], tw[0] + 0.4))
        c = toby_at(LX + 4.6, 2.6, yaw_to(LX + 4.6, 2.6, mx, my), "neutral"); c.idle(t, 2, 0.2)
        cam(S, t, sp["tries"][0], tw[1], (LX + 1.6, -8.6, 5.0), (LX + 1.0, -8.0, 4.8), (LX - 1.0, -1.0, 2.6), lens=26, shake=0.012)
    shot(sp["tries"][0] - 0.005, tr1)

    def tr2(S, t):
        lroom(t, "lr_eve", "tree")
        d = dad; d.at(LX + 2.4, -6.2, 180, z=-1.42)
        lift = ease(clamp((t - (tw[1] + 0.25)) / 0.25))
        d.pose(legL=-82, legR=-82, lean=22 - 16 * lift, armL=(70 + 40 * lift, -6), armR=(70 + 40 * lift, -6), head=(0, 6 - 12 * lift, 0))
        d.face("neutral")
        a, b = d.hand("L", 2.1), d.hand("R", 2.1)
        tp = D["tape"]; tp.hide_render = False; place_between(tp, a, b); tp.scale = (1.0, 1.0, (a - b).length)
        D["tape_gl"].set(0.6 * lift)
        if lift > 0.5:
            for o in D["dglasses"]: o.data.materials[0] = D["glass_gold"]
        cam(S, t, tw[1] - 0.04, tw[2], (LX + 3.6, -0.6, 3.2), (LX + 3.4, -1.2, 3.1), d.head_pos() + Vector((0, 0, -0.9)), lens=28, shake=0.012)
    shot(tw[1] - 0.04, tr2)

    def tr3(S, t):
        hall(t, "hall_eve", "win")
        d = dad; d.at(-3.2, 1.4, 25)
        for o in D["coat"]: o.hide_render = False
        zp = math.sin(clamp((t - tw[3]) / 0.6) * math.pi)
        d.pose(armL=(58, -10), armR=(48 + 20 * zp, 10 - 30 * zp), head=(0, 26, 0), lean=12); d.face("neutral")
        cs = D["case"]; carry(cs, (-3.2 + 1.0, 1.4 - 2.6, 0.03), (0, 0, math.radians(25)))
        cam(S, t, tw[2] - 0.05, sp["tries"][1], (-5.8, -6.4, 5.2), (-5.2, -5.4, 5.0), (-2.4, 0.4, 3.2), lens=28, shake=0.012)
    shot(tw[2] - 0.05, tr3)

    # ================= SOCKS: Mom gives the present -> the wool socks glow in the box -> Mom nods
    sw_ = T["socks"]
    PX = LX - 0.6

    def mom_toby(t):
        """Mom hands the present over on "unbanned": her arms go down while mine come up. Returns the present position."""
        u = ease(clamp((t - sw_[1]) / 0.35))
        m = mom; m.at(LX + 1.8, -2.2, -60); m.idle(t, 3, 0.2, armL=(lerp(62, 12, u), -10), armR=(lerp(62, 12, u), -10)); m.face("neutral")
        c = toby_at(LX - 3.0, -2.2, 60, "neutral"); c.idle(t, 1, 0.15, armL=(lerp(12, 62, u), -10), armR=(lerp(12, 62, u), -10))
        mh = (m.hand("L", 2.2) + m.hand("R", 2.2)) / 2; th = (c.hand("L", 2.2) + c.hand("R", 2.2)) / 2
        return m, c, mh.lerp(th, u) + Vector((0, 0, -0.45))

    def so1(S, t):
        lroom(t, "lr_eve", "tree")
        m, c, pp = mom_toby(t)
        pr = D["present"]; show(pr, True)
        pr.location = pp; pr.rotation_euler = (0, 0, 0)
        cam(S, t, sp["socks"][0], sw_[2], (LX - 0.6, -9.2, 4.9), (LX - 0.6, -8.8, 4.8), (LX - 0.6, -2.2, 3.9), lens=30, shake=0.012)
    shot(sp["socks"][0] - 0.005, so1)

    def so2(S, t):
        lroom(t, "lr_eve", "tree")
        m, c, pp = mom_toby(t)
        c.pose(armL=(62, -10), armR=(62, -10), head=(0, 20 - 24 * ramp(t, sw_[3] + 0.1, sw_[3] + 0.35), 0))
        pp = (c.hand("L", 2.2) + c.hand("R", 2.2)) / 2 + Vector((0, 0, -0.45))
        pr = D["present"]; show(pr, True); pr.location = pp; pr.rotation_euler = (0, 0, math.radians(60))
        u = ease(clamp((t - sw_[2]) / 0.25))
        D["plid"].location = (0, -0.6 * u, 0.95 + 0.9 * u); D["plid"].rotation_euler = (-1.4 * u, 0, 0)
        for k, o in enumerate(D["psocks"]):
            o.hide_render = False; o.location = pp + Vector((-0.3 + 0.6 * k, 0.1 * k, 0.5)); o.rotation_euler = (math.pi / 2, 0, 0.3 - 0.6 * k)
        D["pglow"].data.energy = 160 * u; D["pglow"].location = pp + Vector((0, -0.6, 1.3))
        hp = c.head_pos()
        cam(S, t, sw_[2] - 0.04, sw_[3] + 0.4, pp + Vector((1.6, -4.4, 4.0)), pp + Vector((1.4, -4.0, 3.8)), pp.lerp(hp, 0.55), lens=28, shake=0.012)
    shot(sw_[2] - 0.04, so2)

    def so3(S, t):
        lroom(t, "lr_eve", "tree")
        m, c, pp = mom_toby(t)
        m.idle(t, 3, 0.15, armL=(12, -10), armR=(12, -10), head=(0, nod(t, sw_[3] + 0.42, 18), 0)); m.face("smug")
        cam_face(S, t, m, 6.0, lens=36, t0=sw_[3] + 0.38, t1=sp["socks"][1], push=0.7, up=0.1, side=-0.8, dz=-0.5)
    shot(sw_[3] + 0.38, so3)

    # ================= REFRAIN 4: knob (charge) / high five Jay / dive + roll / POV roll / top shot, glitter jumps onto me
    c4 = cuts(r4, "refrain4")

    def r4_0(S, t):
        hall(t, "hall_eve")
        c, ft = toby_knob(t, r4[0], "R", 1.7, head=(-62, 4, 0))
        C(S, (8.2, 5.3, 5.3), (2.1, 3.7, 4.1), 26, 3, 0.012, t)
    shot(c4[0], r4_0)

    def r4_1(S, t):
        lroom(t, "lr_eve", "tree")
        family_watch(t)
        c = toby_at(LX - 7.7, -7.2, 90, "neutral"); jay.at(LX - 4.0, -7.2, -90); jay.face("grin")
        M = (c._chain(c.root, c.hip) @ c.shR.location + jay._chain(jay.root, jay.hip) @ jay.shL.location) / 2 + Vector((0, 0, 1.6))
        c.idle(t, 1, 0.1); jay.idle(t, 3, 0.1)
        aim_arm(c, "R", M + Vector((-0.45, 0, 0))); aim_arm(jay, "L", M + Vector((0.45, 0, 0)))
        a, b = tip(c, "R", 1.95), tip(jay, "L", 1.95)
        zap(S, t, r4[1], a, b, 1.2, 0, 0.14)
        C(S, (LX - 5.9, 3.6, 5.4), M + Vector((0, 0, -1.0)), 22, -4, 0.012, t)
    shot(c4[1], r4_1)

    def family_watch(t, look=None):
        for k, (who, x, y) in enumerate(((mom, LX - 9.6, 5.8), (dad, LX - 5.4, 7.4))):
            lk = look or (roll_x(t), 0.0)
            who.at(x, y, yaw_to(x, y, *lk)); who.idle(t, k, 0.2, armL=(8, 6), armR=(8, 6)); who.face("shocked" if t > T["roll0"] else "neutral")

    def rolling(t):
        c = D["toby"]; D["toby_hidden"] = False; c.face("neutral")
        x = roll_x(t)
        if t < T["roll0"]:
            k = ease(clamp((t - (T["roll0"] - 0.18)) / 0.18))
            c.at(LX - 6.6 + 0.8 * k, 0.0, 90, tilt=(70 * k, 0))
            c.pose(armL=(170 * k, 10), armR=(170 * k, 10), legL=-10 * k, legR=-10 * k)
            return c
        phi = (x - (LX - 5.6)) / 0.78
        fd = Vector((math.sin(phi), 0.0, math.cos(phi)))
        hgt = 0.55 + 0.45 * abs(math.sin(phi))
        c.pose(armL=(178, 6), armR=(178, 6), head=(0, 0, 0))
        c.orient((0, 1, 0), fd, head_at=(x, ROLL_Y + 2.3, hgt + 0.08))
        D["toby_chest"] = (x, ROLL_Y, hgt + 0.1)
        return c

    def r4_2(S, t):
        lroom(t, "lr_eve", "tree")
        family_watch(t)
        jay.at(LX - 4.6, -7.4, 0); jay.idle(t, 3, 0.2); jay.face("shocked")
        rolling(t)
        cam(S, t, c4[2], c4[3], (LX - 1.0, -9.2, 9.6), (LX - 0.8, -9.2, 9.4), (LX - 2.4, 0.6, 0.4), lens=22, shake=0.012)
    shot(c4[2], r4_2)

    def r4_3(S, t):
        lroom(t, "lr_eve", "tree")
        family_watch(t)
        c = rolling(t); show(c.root, False); D["toby_hidden"] = True
        x = roll_x(t); phi = (x - (LX - 5.6)) / 0.78
        C(S, (x + 0.5, -0.6, 1.2), (x + 6.0, 0.6, 0.4), 18, math.degrees(phi) * 0.35, 0.02, t)
    shot(c4[3], r4_3)

    def r4_4(S, t):
        lroom(t, "lr_eve", "tree")
        family_watch(t)
        jay.at(LX - 4.6, -7.4, 0); jay.idle(t, 3, 0.2); jay.face("shocked")
        rolling(t)
        C(S, (LX + 1.6, -6.8, 10.2), (LX + 2.2, 0.2, 0.2), 20, 0, 0.012, t)
    shot(c4[4], r4_4)

    # ================= CLEAN: rug clean, Dad drops his suitcase -> Toby gold, deadpan -> "disco ball": spots spin
    cw = T["clean"]
    TS = (LX + 5.0, 0.0)

    def toby_gold(t, face="neutral", yaw=None):
        c = toby_at(TS[0], TS[1], yaw if yaw is not None else yaw_to(TS[0], TS[1], LX - 2, -6), face)
        c.idle(t, 1, 0.2, armL=(6, 10), armR=(6, 10))
        return c

    def dad_case(t, drop_t=None, look=None, face=None):
        d = dad; x, y = LX - 5.4, 7.4
        d.at(x, y, yaw_to(x, y, *(look or TS)))
        for o in D["coat"]: o.hide_render = False
        d.idle(t, 5, 0.2, armR=(10, 8), armL=(10, 8)); d.face(face or ("shocked" if drop_t is not None and t >= drop_t else "neutral"))
        if drop_t is None or t < drop_t:
            carry(D["case"], d.hand("R", 2.0) + Vector((0, 0, -1.7)), (0, 0, d.root.rotation_euler.z))
        else:
            a = t - drop_t; p = d.hand("R", 2.0) + Vector((0, 0, -1.7)); p.z = max(0.03, p.z - 12 * a * a)
            carry(D["case"], p, (0, 0, d.root.rotation_euler.z))
        return d

    def cl1(S, t):
        lroom(t, "lr_eve", "tree")
        dad_case(t, cw[3])
        mom.at(LX - 9.6, 5.8, yaw_to(LX - 9.6, 5.8, *TS)); mom.idle(t, 3, 0.2); mom.face("shocked")
        jay.at(LX - 4.6, -7.4, 10); jay.idle(t, 3, 0.2); jay.face("shocked")
        rolling(t)
        cam(S, t, sp["clean"][0], cw[4], (LX - 2.0, -9.2, 10.2), (LX - 2.0, -9.0, 9.8), (LX - 1.6, 1.0, 0.4), lens=22, shake=0.012)
    shot(sp["clean"][0] - 0.005, cl1)

    def cl2(S, t):
        lroom(t, "lr_eve", "tree")
        c = toby_gold(t)
        k = ease(clamp((t - cw[4] + 0.05) / 0.25)); c.pose(armL=(6, 10), armR=(6, 10), bob=-0.6 * (1 - k), squash=1 - 0.15 * (1 - k))
        cam(S, t, cw[4] - 0.03, cw[7], (LX + 2.2, -6.2, 5.0), (LX + 2.6, -5.4, 4.9), (TS[0], TS[1], 3.8), lens=30, shake=0.012)
    shot(cw[4] - 0.03, cl2)

    def disco(t, mood="disco", key="LR"):
        D["spot_on"] = (key, ramp(t, cw[7] - 0.05, cw[7] + 0.2))
        if t >= cw[7] - 0.05: setmood(mood)

    def cl3(S, t):
        lroom(t, "lr_eve", (LX - 0.4, 1.8, yaw_to(LX - 0.4, 1.8, LX + 1.2, -5.0)))
        c = toby_gold(t); disco(t)
        mom.at(LX - 6.0, -4.6, yaw_to(LX - 6.0, -4.6, *TS)); mom.idle(t, 3, 0.2); mom.face("shocked")
        cam(S, t, cw[7] - 0.04, sp["clean"][1], (LX + 1.2, -5.0, 2.6), (LX + 1.5, -4.6, 2.5), (LX + 4.6, 0.6, 5.2), lens=20, shake=0.012)
    shot(cw[7] - 0.04, cl3)

    # ================= MOM: CU arms crossed, nod on "fully charged" (gold spot on her face) -> Toby's tiny smile, the others dance
    mw = T["mom"]
    MP = (LX - 2.6, -3.4)

    def bg_dance(t):
        dancer_at(t, LX + 8.6, -1.2, yaw_to(LX + 8.6, -1.2, LX - 2, -4))
        dance(jay, t * 1.05 + 0.4, style=1, amt=0.7); jay.at(LX + 7.6, -4.8, yaw_to(LX + 7.6, -4.8, LX - 2, -4))
        dance(dad, t * 0.95 + 0.2, style=0, amt=0.6); dad.at(LX + 4.0, 4.8, yaw_to(LX + 4.0, 4.8, LX - 2, -4))
        jay.face("grin"); dad.face("happy")

    def m1(S, t):
        lroom(t, "lr_eve", None); disco(t)
        bg_dance(t)
        toby_gold(t, yaw=yaw_to(TS[0], TS[1], *MP))
        m = mom; m.at(MP[0], MP[1], yaw_to(MP[0], MP[1], *TS))
        arms_crossed(m, t, 3, head=(0, nod(t, mw[2] + 0.05, 16), 0)); m.face("neutral" if t < mw[2] else "smug")
        cam_face(S, t, m, 6.4, lens=34, t0=sp["mom"][0], t1=mw[3] + 0.3, push=0.8, up=0.9, side=0.9, dz=-0.4)
    shot(sp["mom"][0] - 0.005, m1)

    def m2(S, t):
        lroom(t, "lr_eve", None); disco(t)
        bg_dance(t)
        c = toby_gold(t, "happy" if t > mw[3] + 0.15 else "neutral", yaw=yaw_to(TS[0], TS[1], *MP))
        mom.at(MP[0], MP[1], yaw_to(MP[0], MP[1], *TS)); arms_crossed(mom, t, 3)
        cam_face(S, t, c, 6.4, lens=34, t0=mw[3] - 0.03, t1=sp["mom"][1], push=0.8, up=0.2, side=-0.9, dz=-0.7)
    shot(mw[3] - 0.03, m2)

    # ================= REFRAIN 5: POV high fives in the spots (Jay / Dad / Mom / Dancer), 5th: the front doorknob
    c5 = cuts(r5, "refrain5")
    TP = Vector((LX + 1.0, -2.6, 0.0))

    def hi5(S, t, who, k, yaw_off=0.0, dancing=False):
        lroom(t, "lr_eve", None); disco(t)
        D["spot_on"] = ("LR", 1.0)
        ang = math.radians(-35 + 25 * k)
        pos = TP + Vector((math.sin(ang) * 4.2, math.cos(ang) * 4.2, 0))
        camp = TP + Vector((0, 0, 4.7))
        yw = yaw_to(pos.x, pos.y, TP.x, TP.y)
        if who is D["dj"].c:
            dancer_at(t, pos.x, pos.y, yw)
        else:
            bk = pos + (pos - TP).normalized() * 4.6
            dancer_at(t, clamp(bk.x, LX - 9.0, LX + 9.0), clamp(bk.y, -7.0, 7.0), yaw_to(bk.x, bk.y, TP.x, TP.y))
            who.at(pos.x, pos.y, yw); who.idle(t, k, 0.2, armL=(10, 6)); who.face("grin")
        Cpt = who._chain(who.root, who.hip) @ who.shR.location + (camp - pos).normalized() * 1.9 + Vector((0, 0, 0.45))
        aim_arm(who, "R", Cpt)
        hand = tip(who, "R", 1.95)
        C(S, camp, who.head_pos().lerp(hand, 0.5) + Vector((0, 0, -0.5)), 22, (-4, 5, -3, 4)[k], 0.012, t)
        palm = hand + (camp - hand).normalized() * 0.42
        pov_open(S, "R", palm)
        zap(S, t, r5[k], palm, hand, 1.1, 0, 0.14)
        D["puff_ev"] = (r5[k], tuple(hand))
        D["pov_gl"].set(1.0)

    shot(c5[0], lambda S, t: hi5(S, t, jay, 0))
    shot(c5[1], lambda S, t: hi5(S, t, dad, 1))
    shot(c5[2], lambda S, t: hi5(S, t, mom, 2))
    shot(c5[3], lambda S, t: hi5(S, t, D["dj"].c, 3))

    def r5_4(S, t):
        hall(t, "hall_disco")
        c, ft = toby_knob(t, r5[4], "R", 1.9, head=(-62, 4, 0))
        D["spot_on"] = ("H", 1.0)
        a = t - r5[4]
        if a >= 0:
            s_ = 1 + 0.12 * math.exp(-a * 5) * abs(math.sin(a * 25)); D["wreath_in"].scale = (s_, s_, s_)
        C(S, (7.4, 5.2, 5.5), (2.0, 3.9, 4.3), 28, 0, 0.012, t)
    shot(c5[4], r5_4)

    # ================= LOOP: the hook again, sparkling (day). Ends on the POV hand going to the knob = frame 0
    lw = T["loop"]

    def lp_toby(t, face="neutral"):
        c = toby_at(0.0, 1.0, 0, face); c.idle(t, 1, 0.25, armL=(6, 6), armR=(6, 6), head=(0, 2, 0))
        D["spot_on"] = ("H", 0.8)
        return c

    def l1(S, t):
        hall(t)
        c = lp_toby(t)
        cam(S, t, sp["loop"][0], lw[5], (1.0, -9.0, 5.0), (0.8, -8.0, 4.9), (0.0, 1.0, 3.4), (0.0, 1.0, 3.6), lens=28, shake=0.012)
    shot(sp["loop"][0] - 0.005, l1)

    def l2(S, t):
        hall(t)
        c = lp_toby(t)
        cam_face(S, t, c, 6.4, lens=38, t0=lw[5] - 0.04, t1=lw[8], push=1.4, up=0.25, side=0.4, dz=-0.45)
    shot(lw[5] - 0.04, l2)

    def l3(S, t):
        hall(t)
        u = ease(clamp((t - lw[8]) / 0.4))
        c = toby_at(lerp(0.0, 3.0, u), lerp(1.0, 2.37, u), lerp(0, 180, u), "neutral")
        D["spot_on"] = ("H", 0.8)
        if u < 1: c.walk(t * 1.6, 0.6)
        else:
            touch(c, "R", KNOB, 180, 0.9, t, 1)
        cam(S, t, lw[8] - 0.03, sp["loop"][1], (6.3, 5.2, 5.0), (5.8, 5.0, 4.9), (2.4, 2.4, 4.2), (2.6, 2.6, 4.3), lens=30, shake=0.012)
    shot(lw[8] - 0.03, l3)

    def l4(S, t):
        D["spot_on"] = ("H", 0.8)
        pov_knob(S, t, 1e9, approach=(lw[9] + 0.45, S.total + 0.02), size=1.8, text=False)
        D["pov_gl"].set(1.0)
    shot(lw[9] + 0.45, l4)

    shots.sort(key=lambda x: x[0])
    return shots


# =============================================================================== frame
GLINT_PTS = [("hip", (-0.6, -0.56, 1.6)), ("hip", (0.55, -0.56, 0.5)), ("hip", (0.1, -0.56, 1.1)), ("hip", (0.75, -0.56, 1.75)),
             ("shL", (-0.5, -0.3, -1.0)), ("shR", (0.5, -0.3, -0.7)), ("lgL", (-0.2, -0.52, -0.8)), ("lgR", (0.25, -0.52, -1.3)),
             ("head", (0.45, -0.3, 1.5))]


def apply_glints(S, t, on):
    G = D["glints"]
    if not on or D.get("toby_hidden", True):
        for o in G: o.hide_render = True
        return
    c = D["toby"]; ch = chains(c)
    camp = S.camera.matrix_basis.translation
    lift = D.get("thair_now", 0.0)
    for i, (o, (part, loc)) in enumerate(zip(G, GLINT_PTS)):
        l = Vector(loc)
        if part == "head": l.z += lift
        p = ch[part] @ l
        ph = (t * 5.5 + i * 0.71) % 1.0
        k = max(0.0, math.sin(ph * math.pi)) ** 4
        if k < 0.05: o.hide_render = True; continue
        d = (camp - p)
        o.location = p + d.normalized() * 0.3
        face_cam(o, S, o.location, t * 3 + i)
        sc = 0.5 * k * min(2.0, max(0.6, d.length / 7.0))
        o.scale = (sc, sc, sc); o.hide_render = False


def apply_state(S, t):
    T = D["T"]
    c = D["toby"]
    lift = D["tlift"] if D.get("tlift") is not None else ev_value(D["tlift_ev"], t)
    D["thair_now"] = lift
    D["thair"].set(lift, t)
    D["jhair"].set(ev_value(D["jlift_ev"], t), t)
    D["dhair"].set(ev_value(D["dlift_ev"], t), t)
    D["mhair"].set(ev_value(D["mlift_ev"], t), t)
    apply_feet(D.get("feet") or feet_kind(t))
    apply_items(t)
    g = toby_glit(t)
    D["g_toby"].set(g)
    disco_on = t >= T["roll1"]
    D["d_toby"].set(disco_on); D["pov_disco"].set(disco_on)
    for w in D["disco_t"]: w.default_value = math.floor(t * 12) * 0.137
    apply_glints(S, t, disco_on)
    r5 = T["r5"]
    D["g_jay"].set(1.0 if t >= r5[0] else 0.0)
    D["g_dad"].set(1.0 if t >= r5[1] else 0.0)
    D["g_mom"].set(1.0 if t >= r5[2] else 0.0)
    D["g_dj"].set(1.0 if t >= r5[3] else 0.0)
    if t >= r5[1]:
        for o in D["dglasses"]: o.data.materials[0] = D["glass_gold"]
    for w in D["gl_w"]: w.default_value = t * 2.2
    if not D.get("toby_hidden"):
        D["toby_chest"] = tuple(c._chain(c.root, c.hip) @ Vector((0, 0, 1.0)))
    if D.get("set") == "LR":
        apply_flakes(t)
        if T["wave0"] - 2 < t < T["r4"][0] and D["present"].hide_render and T["span"]["ban"][1] <= t:
            present_under_tree()
    apply_puff(t)
    so = D.get("spot_on")
    if so and so[1] > 0.01:
        apply_spots(D["toby_chest"] if not D.get("toby_hidden") else (D["camargs"][0] if D.get("camargs") else (0, 0, 4)), t, so[0], so[1])


def frame(S, t):
    reset(S, t)
    D["pov_gl"].set(toby_glit(t))
    fn = D["shots"][0][1]
    for t0, f in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    for (slot, p0, p1, age, size, dur, seed) in D["zapq"]:
        D["sparks"][slot].set(S, p0, p1, age, size, dur, seed)
    apply_state(S, t)
    apply_mood()
    apply_key()
    apply_kick(S)
    apply_zaptext(S, t)
