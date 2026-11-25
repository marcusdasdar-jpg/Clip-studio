"""Eleven coats – 3D scenes (Agent 2, Animator). Shot list with times: ANIMATOR.md.

World layout (studs, +z up). Most cameras look +y.
  H  Hallway (home)  x = 0      closed room x -12..12, y -10..6, ceiling z 11. Back wall (y 6): kitchen DOORWAY x -10.5..-7.5
                                (small kitchen behind it), COAT RACK x -4.8..5.2 with the 11 coats hanging, WINDOW x 6..10 (street + Dancer
                                outside). Front wall (y -10): window x 1..7 (Dancer outside). Side table + stopwatch at (-6, 4.8).
  B  Bus stop        x = 200    lawn (frost, no snow) y < 3, sidewalk y 3..9, road y 9..23 (bus lane y 13), far houses y 30.
                                Shelter at (191, 1.2). The bus (pivot, faces +x) has open side windows, seats and a folding door x 6..9 (local).
  S  School front    x = 400    brick school (front y 30), steps y 21..27.5, yard + path, frosty lawn. Hook + jay1 + loop.
  Y  Jay's backyard  x = -200   night: house back y 18 with deck, fence ring, string lights, generic PATIO HEATER (no flame) at (-192.5, 9.5).
Fixed cast (cast.py): Toby (hero "I"), Jay, Dancer (ALWAYS dancing somewhere). Mom + 9 townies (in T-shirts) are this clip's extras.

THE COATS: `Coats` adds puffer layers to any Blox (body = stack of squashed ellipsoids = puffer bands, two puffy sleeves, a collar ring).
Toby has 11 layers: each one wider/rounder, collar rings stack up into a rainbow neck (his head rides on top, beanie always visible),
arms are pushed outward, legs spread. Layer 3 = the quilted sleeping bag down to the ankles, layer 11 = a full ball.
Toby's layer count over time comes from the event list D["tev"] (pops on the PUFF words).
"""
from blox import *
from cast import Toby, Jay, Dancer, Townie, dance
import bpy, math, random
from mathutils import Vector, Matrix, Euler

D = {}
GREEN, MUSTARD, SKIN = "#2F7A47", "#E0A526", "#F5CDA6"
COATS = ("#E8463A", "#5AB0F0", "#D9772E", "#F2C230", "#F2F2F2", "#3FBF6A", "#8E5CF2", "#A8D93A", "#2EC4D6", "#F25CA2", "#2F5FD8")
CONC, ASPH = "#B9B7B1", "#3B3F4A"
HX = 0.0
BX = 200.0
SX, SF = 400.0, 30.0
YX = -200.0
BUS_REST = Vector((BX - 7.5, 13.0, 0.0))     # bus pivot when stopped (door centre at x = BX)
DOOR = Vector((BX, 9.8, 0.0))                # door opening (world) on the -y side of the bus
TY = (YX - 1.0, 3.0)                         # Toby in the backyard
HEATER = (YX + 7.5, 9.5)


# =============================================================================== small helpers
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


def recenter(o, c):
    """Move an object's origin to c (same world geometry; object must have no rotation/scale)."""
    c = Vector(c)
    o.data.transform(Matrix.Translation(o.location - c))
    o.location = c
    return o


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


def home(xc, yf, w, h, wall, roof, face, P, W, d=8.0, door="#5A3A22"):
    """House: face=-1 front at yf facing -y; face=+1 front at yf facing +y."""
    yc = yf - face * d / 2
    P.append(box((w, d, h), (xc, yc, h / 2), wall, 0.05))
    P.append(gable(xc, yc, w + 1.2, d + 1.6, h - 0.3, 3.2, roof))
    fy = yf + face * 0.08
    P.append(box((2.0, 0.3, 3.6), (xc, fy, 1.8), door, 0.05))
    for sx in (-1, 1):
        W.append(box((2.3, 0.25, 2.0), (xc + sx * w * 0.3, fy, h * 0.55), D["win_m"], 0.03))
        P.append(box((2.7, 0.4, 0.25), (xc + sx * w * 0.3, fy + face * 0.06, h * 0.55 - 1.1), "#FFFFFF", 0.03))


def wall_holes(y, x0, x1, h, holes, cin, cout, inward=-1, name="wall"):
    """Wall at y between x0..x1, inner skin on the `inward` side (-1 = toward -y). holes = [(hx0, hx1, hz0, hz1)]."""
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


def frame_hole(x0, x1, z0, z1, y, col="#FFFFFF", th=0.3, cross=True, name="wframe"):
    p = [bx(x0 - th, x1 + th, y - 0.3, y + 0.3, z0 - th, z0, col, 0.03), bx(x0 - th, x1 + th, y - 0.3, y + 0.3, z1, z1 + th, col, 0.03),
         bx(x0 - th, x0, y - 0.3, y + 0.3, z0, z1, col, 0.03), bx(x1, x1 + th, y - 0.3, y + 0.3, z0, z1, col, 0.03)]
    if cross:
        xm, zm = (x0 + x1) / 2, (z0 + z1) / 2
        p += [bx(xm - 0.08, xm + 0.08, y - 0.1, y + 0.1, z0, z1, col, 0.0), bx(x0, x1, y - 0.1, y + 0.1, zm - 0.08, zm + 0.08, col, 0.0)]
    return join(p, name)


def frost_mat(c1="#6A9163", c2="#BBD3D0", scale=1.6, mix=0.6, name="frost"):
    """Frosty grass: noise between green and pale ice blue (no snow)."""
    key = ("frost", c1, c2, scale, mix)
    if key in D.setdefault("fm", {}): return D["fm"][key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.75
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 4.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = mix - 0.2; cr.color_ramp.elements[0].color = (*srgb(c1), 1)
    cr.color_ramp.elements[1].position = mix + 0.25; cr.color_ramp.elements[1].color = (*srgb(c2), 1)
    L.new(nz.outputs["Fac"], cr.inputs["Fac"]); L.new(cr.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*srgb(c1), 1)
    D["fm"][key] = m
    return m


def world_sky():
    """Gradient sky seen by the camera only; lighting still uses the mood colour."""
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


def C(S, p, g, lens=30, roll=0.0, shake=0.0, t=0.0):
    S.cam(Vector(p), Vector(g), lens, roll=roll, shake=shake, t=t)
    D["tgt"] = Vector(g)


def cam(S, t, t0, t1, p0, p1, g0, g1=None, lens=30, lens1=None, shake=0.0, roll=0.0, roll1=None):
    u = clamp((t - t0) / max(1e-3, t1 - t0))
    u = 0.5 * u + 0.5 * ease(u)
    p = Vector(p0).lerp(Vector(p1), u); g = Vector(g0).lerp(Vector(g0 if g1 is None else g1), u)
    C(S, p, g, lerp(lens, lens1 or lens, u), lerp(roll, roll if roll1 is None else roll1, u), shake, t)


def cam_face(S, t, c, dist, lens=42, t0=0.0, t1=1.0, push=0.0, up=0.15, side=0.0, dz=-0.3, shake=0.015, roll=0.0):
    hp = c.head_pos(); fd = c.face_dir(); fd.z = 0; fd.normalize()
    sv = fd.cross(Vector((0, 0, 1)))
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = 0.5 * u + 0.5 * ease(u)
    d = dist - push * u
    C(S, hp + fd * d + Vector((0, 0, up)) + sv * side, hp + Vector((0, 0, dz)) + sv * side * 0.35, lens, roll, shake, t)


def pop_u(t, t0, dur=0.18):
    return pop((t - t0) / dur) if t >= t0 else 0.0


def yaw_to(x, y, tx, ty):
    """Blox yaw (deg) that makes a figure at (x, y) face (tx, ty)."""
    return math.degrees(math.atan2(tx - x, -(ty - y)))


# =============================================================================== the coats
def layer_dims(k):
    """Toby's coat layer k (1..11). w/d = width/depth, top/bot in hip space, rnd = roundness 0 (boxy) .. 1 (ellipse),
    nb = puffer bands, s/L = sleeve thickness/length."""
    if k == 11:
        return dict(w=6.0, d=6.0, top=4.5, bot=-1.5, zc=1.5, r=3.0, nb=7, sph=True, s=2.6, L=1.48, segs=3)
    f = (k - 1) / 9.0
    dm = dict(w=2.4 + 2.5 * f, d=1.5 + 2.85 * f, top=2.2 + 1.1 * f, bot=-0.15 - 1.0 * f, rnd=0.2 + 0.65 * f,
              nb=4 if k <= 2 else 5 if k <= 7 else 6, s=1.5 + 0.1 * k, L=1.62 - 0.012 * k, segs=2 if k <= 3 else 3)
    if k == 3:                      # the sleeping bag with sleeves: long, quilted, down to the ankles
        dm.update(bot=-1.78, nb=8, rnd=0.1, d=2.0)
    dm["zc"] = (dm["top"] + dm["bot"]) / 2
    return dm


def coat_prof(dm, z):
    if dm.get("sph"):
        e = clamp(abs(z - dm["zc"]) / dm["r"], 0, 0.98); return math.sqrt(1 - e * e)
    hh = (dm["top"] - dm["bot"]) / 2
    e = clamp(abs(z - dm["zc"]) / hh, 0, 0.97)
    return max(0.55, lerp(1.0, math.sqrt(1 - e * e), dm["rnd"]))


def shade(hexcol, k=0.8):
    h = hexcol.lstrip("#"); return "#%02X%02X%02X" % tuple(int(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))


def coat_body(dm, col, parent, name):
    if dm.get("sph"):
        r, zc = dm["r"], dm["zc"]
        parts = [ball(r, (0, 0, zc), col)]
        for zz in (-0.62, -0.2, 0.22, 0.62):
            parts.append(torus(r * math.sqrt(1 - zz * zz) * 0.995, 0.11, (0, 0, zc + zz * r), shade(col, 0.78), seg=40))
        parts.append(torus(r * 1.0, 0.07, (0, 0, zc), "#C9CCD2", rot=(0, math.pi / 2, 0), seg=48))
        o = join(parts, name); recenter(o, (0, 0, zc)); o.parent = parent
        return o
    hb = (dm["top"] - dm["bot"]) / dm["nb"]
    parts = []
    for i in range(dm["nb"]):
        z = dm["bot"] + hb * (i + 0.5)
        p = coat_prof(dm, z)
        parts.append(ball(1.0, (0, 0, z), col, sx=dm["w"] / 2 * p, sy=dm["d"] / 2 * p, sz=hb * 0.78))
    o = join(parts, name); recenter(o, (0, 0, dm["zc"])); o.parent = parent
    return o


def coat_sleeve(dm, col, parent, name):
    z0, z1 = 0.42, -dm["L"]
    sl = (z0 - z1) / dm["segs"]
    parts = [ball(1.0, (0, 0, z0 - sl * (j + 0.5)), col, sx=dm["s"] / 2, sy=dm["s"] / 2, sz=sl * 0.7) for j in range(dm["segs"])]
    o = join(parts, name); recenter(o, (0, 0, (z0 + z1) / 2)); o.parent = parent
    return o


class Coats:
    """Puffer layers on a Blox. apply(n, ...) every frame AFTER posing (it moves shoulders/neck/legs)."""

    def __init__(self, c, layers, name, show_inner=()):
        self.c = c; self.L = []
        self.bits = [o for o in c.hip.children if o.type == 'MESH'] + [c.armL, c.armR]
        self.bits += [o for sh in (c.shL, c.shR) for o in sh.children if o.name.startswith(c.name + "_tee")]
        self.show_inner = set(show_inner)
        for k, (dm, col) in enumerate(layers):
            body = coat_body(dm, col, c.hip, f"{name}_b{k}")
            sl = [coat_sleeve(dm, col, sh, f"{name}_s{k}{sd}") for sd, sh in (("L", c.shL), ("R", c.shR))]
            ring = torus(0.82, 0.19, (0, 0, dm["top"]), col, parent=c.hip, name=f"{name}_r{k}")
            self.L.append(dict(dm=dm, body=body, sl=sl, ring=ring))
        self.apply(0)

    def apply(self, n, u=None, inflate=1.0, nosleeve=(), ring_sp=0.11, drop=0.0, noarms=False, arms_free=False, pov=False):
        c = self.c
        n = max(0, min(int(n), len(self.L)))
        for k, Lr in enumerate(self.L):
            outer = k == n - 1
            on = k < n
            show(Lr["body"], on and (outer or (k + 1) in self.show_inner)); show(Lr["ring"], on)
            for s in Lr["sl"]: show(s, outer and (k + 1) not in nosleeve and not noarms); s.scale = (1, 1, 1)
            Lr["body"].scale = (1, 1, 1); Lr["ring"].scale = (1, 1, 1)
            Lr["body"].location = (0, 0, Lr["dm"]["zc"])
        for o in self.bits: o.hide_render = n >= 1
        sls = [s for Lr in self.L for s in Lr["sl"]]
        for o in (c.shL, c.shR):
            for ch in o.children_recursive:
                if ch not in sls and ch not in self.bits:
                    ch.hide_render = noarms
        if n == 0:
            c.shL.location = (-1.5, 0, 1.95); c.shR.location = (1.5, 0, 1.95)
            c.neck.location = (0, 0, 2.0)
            c.lgL.location = (-0.5, 0, 0.02); c.lgR.location = (0.5, 0, 0.02)
            return self
        Lo = self.L[n - 1]; dm = Lo["dm"]
        pk = 1.0 if (u is None or u < 0) else 0.7 + 0.3 * pop(u / 0.2)
        sx = inflate * pk; sz = lerp(1.0, sx, 0.6)
        Lo["body"].scale = (sx, sx, sz)
        Lo["body"].location = (0, 0, dm["zc"] + drop)
        for s in Lo["sl"]: s.scale = (lerp(1, sx, 0.8), lerp(1, sx, 0.8), 1.0)
        top = dm["zc"] + (dm["top"] - dm["zc"]) * sz + drop
        w = dm["w"] * inflate
        xs = max(1.5, dm["w"] / 2 * coat_prof(dm, 1.95) * inflate - 0.3)
        c.shL.location = (-xs, 0, 1.95); c.shR.location = (xs, 0, 1.95)
        for k in range(n):
            p = n - 1 - k
            r = self.L[k]["ring"]; r.location = (0, 0, top - 0.06 + p * ring_sp)
            s = (1 - 0.03 * p) * (pk if k == n - 1 else 1.0); r.scale = (s, s, s)
        c.neck.location = (0, 0, top - 0.06 + (n - 1) * ring_sp + 0.12)
        sm = 0.0 if arms_free else clamp((w - 3.0) / 3.0) * 58
        eL = c.shL.rotation_euler; eR = c.shR.rotation_euler
        eL.y = max(eL.y, math.radians(sm)); eR.y = min(eR.y, -math.radians(sm))
        sp_ = clamp((w - 3.6) / 2.4) * 0.45
        c.lgL.location = (-0.5 - sp_, 0, 0.02); c.lgR.location = (0.5 + sp_, 0, 0.02)
        if pov:
            for Lr in self.L: show(Lr["body"], False); show(Lr["ring"], False)
        return self


def jacket(col, name, big=False):
    """A loose coat (hanging on the rack / flying through the air). Origin = centre."""
    parts = []
    if big:
        parts.append(ball(1.6, (0, 0, 0), col, sy=0.85))
        for zz in (-0.5, 0.0, 0.5):
            parts.append(torus(1.6 * math.sqrt(1 - zz * zz), 0.08, (0, 0, zz * 1.6), shade(col, 0.78), seg=32))
        for sx in (-1, 1):
            parts.append(ball(1.0, (sx * 1.8, 0, 0.35), col, sx=0.8, sy=0.65, sz=0.55))
        parts.append(torus(0.55, 0.16, (0, 0, 1.3), col))
    else:
        for z in (-0.8, -0.08, 0.62):
            parts.append(ball(1.0, (0, 0, z), col, sx=1.15, sy=0.48, sz=0.46))
        for sx in (-1, 1):
            parts.append(ball(1.0, (sx * 1.25, 0, 0.05), col, sx=0.42, sy=0.4, sz=0.95, rot=(0, sx * 0.45, 0)))
        parts.append(torus(0.45, 0.14, (0, 0, 1.05), col))
    o = join(parts, name); recenter(o, (0, 0, 0))
    return o


# =============================================================================== small props
class Steam:
    """Cold breath: 3 puffs from a figure's mouth."""

    def __init__(self, name):
        self.b = [ball(0.5, (0, 0, -80), D["steam_m"], name=f"{name}{i}") for i in range(3)]

    def hide(self):
        for b in self.b: b.hide_render = True

    def at(self, t, c, period=1.5, phase=0.0, amt=1.0):
        mouth = c.head_pos(fwd=0.72, up=-0.32); fd = c.face_dir()
        for i, b in enumerate(self.b):
            u = (((t + phase) / period) % 1.0) - i * 0.08
            if u < 0 or u > 0.5:
                b.hide_render = True; continue
            v = u / 0.5
            b.hide_render = False
            sv = fd.cross(Vector((0, 0, 1))).normalized()
            b.location = mouth + fd * (0.7 + 0.6 * v) + sv * (0.7 + 1.3 * v) + Vector((0, 0, 0.1 * i + 0.5 * v))
            s = (0.16 + 0.42 * v) * (1 - 0.6 * v * v) * amt
            b.scale = (s, s, s * 0.8)


class Feathers:
    def __init__(self, n=18, seed=2):
        self.bits = confetti((0, 0, -80), n, 2.6, seed, ("#FFFFFF", "#F4EFE2", "#FFFFFF"), (0.2, 0.04, 0.12))

    def at(self, centre, u, scale=1.0):
        confetti_at(self.bits, centre, clamp(u, 0.0, 1.0) if 0 < u < 1 else u, gravity=1.6)
        for o, v, ph in self.bits: o.scale = (scale, scale, scale)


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
    D["win_m"] = uniq("#FFE3A0", 0.3, emit=2.0)
    D["lamp_m"] = uniq("#FFE2B0", 0.3, emit=3.0)
    D["steam_m"] = mat("#F4F8FF", 0.8, emit=0.35)
    D["frost_m"] = frost_mat()
    build_hall(); build_busstop(); build_school(); build_yard()
    build_cast(); build_props(S)
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    D["shots"] = make_shots(S)
    n = len(bpy.data.objects)
    print(f"[eleven-coats] objects: {n}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}", flush=True)


# ------------------------------------------------------------------------------- H: hallway at home
RACK_X = [-4.6 + (k - 1) * 0.78 for k in range(1, 11)] + [10.6]


def build_hall():
    X = HX
    # outside (lawn, sidewalks, far houses) – seen through the windows
    floor((120, 100), (X, 0, -0.06), D["frost_m"])
    P = [bx(X - 60, X + 60, 15, 18, -0.06, 0.08, CONC), bx(X - 60, X + 60, 18, 28, -0.06, 0.07, ASPH),
         bx(X - 60, X + 60, -22, -19, -0.06, 0.08, CONC)]
    join(P, "h_out")
    HP, HW = [], []
    for i, (x, w_, r_) in enumerate(((-14, "#F28B82", "#7A3B3B"), (2, "#8EC5FF", "#2F4A7A"), (18, "#FFE08A", "#A0522D"), (34, "#B7E4A0", "#3E6B3A"))):
        home(x, 33, 13, 9, w_, r_, -1, HP, HW)
        home(x + 6, -38, 13, 9, ("#D7B5FF", "#FFC48A", "#9EE6E0", "#F28B82")[i], "#6B4A3A", 1, HP, HW)
    join(HP, "h_houses"); join(HW, "h_wins")
    # room
    floor((24.4, 16.4), (X, -2, 0.0), planks("#C99A62", "#B9874F"))
    box((10, 5.5, 0.06), (X + 0.2, -0.5, 0.04), "#B5523B", 0.02, name="rug")
    box((9.2, 4.7, 0.07), (X + 0.2, -0.5, 0.05), "#E6B54A", 0.02, name="rug2")
    wall, wout = "#F3E2C0", "#8EB6D9"
    wall_holes(6.0, X - 12.2, X + 12.2, 11.2, [(X - 10.5, X - 7.5, 0.0, 8.6), (X + 5.0, X + 9.0, 3.0, 8.6)], wall, wout, -1, "hback")
    wall_holes(-10.0, X - 12.2, X + 12.2, 11.2, [(X + 1.0, X + 7.0, 3.0, 8.6)], wall, wout, 1, "hfront")
    sw = [bx(X - 12.4, X - 12.0, -10, 6, 0, 11.2, wall), bx(X + 12.0, X + 12.4, -10, 6, 0, 11.2, wall),
          bx(X - 12.4, X + 12.4, -10.4, 6.4, 11.2, 11.6, "#FFF6E6")]
    join(sw, "hsides")
    # wainscot + baseboards
    wn = [bx(X - 12, X - 10.5, 5.72, 5.88, 0, 2.8, "#7FA7C9"), bx(X - 7.5, X + 12, 5.72, 5.88, 0, 2.8, "#7FA7C9"),
          bx(X - 12, X + 12, -9.88, -9.72, 0, 2.8, "#7FA7C9"), bx(X - 11.9, X - 11.75, -10, 6, 0, 2.8, "#7FA7C9"),
          bx(X + 11.75, X + 11.9, -10, 6, 0, 2.8, "#7FA7C9"), bx(X - 12, X - 10.5, 5.65, 5.9, 2.7, 3.0, "#FFFFFF", 0.02),
          bx(X - 7.5, X + 12, 5.65, 5.9, 2.7, 3.0, "#FFFFFF", 0.02)]
    join(wn, "wainscot")
    frame_hole(X + 5.0, X + 9.0, 3.0, 8.6, 5.9, name="hwin_back")
    frame_hole(X + 1.0, X + 7.0, 3.0, 8.6, -9.9, name="hwin_front")
    frame_hole(X - 10.5, X - 7.5, 0.0, 8.6, 5.9, cross=False, name="kdoor")
    bx(X + 4.8, X + 9.2, 5.2, 5.9, 2.75, 3.0, "#FFFFFF", 0.03, name="sill")
    # kitchen (behind the doorway): warm, small
    K = [bx(X - 12.4, X - 6.0, 6.0, 13.0, -0.02, 0.02, "#E9E2D2"), bx(X - 12.4, X - 5.8, 13.0, 13.3, 0, 11.2, "#FFE7B8"),
         bx(X - 12.4, X - 12.0, 6, 13, 0, 11.2, "#FFE7B8"), bx(X - 6.2, X - 5.8, 6, 13, 0, 11.2, "#FFE7B8"),
         bx(X - 12.4, X - 5.8, 6, 13.3, 11.2, 11.6, "#FFF6E6"),
         bx(X - 12, X - 8.6, 11.0, 13.0, 0, 3.0, "#3E8FC2", 0.05), bx(X - 12, X - 8.4, 10.8, 13.0, 3.0, 3.3, "#EEE7D8", 0.04),
         bx(X - 8.0, X - 6.3, 11.2, 13.0, 0, 7.5, "#F3F3F3", 0.15), bx(X - 12, X - 8.6, 12.0, 13.0, 7.0, 9.8, "#3E8FC2", 0.05)]
    join(K, "kitchen")
    # coat rack: board + hooks, a bench, side table with the stopwatch
    R = [bx(X - 5.4, X + 4.2, 5.55, 5.85, 8.25, 8.95, "#8A5A34", 0.05), bx(X + 10.0, X + 11.2, 5.55, 5.85, 8.25, 8.95, "#8A5A34", 0.05)]
    for x in RACK_X:
        R.append(cyl(0.09, 0.6, (X + x, 5.35, 8.45), "#C9A24A", 8, 0.0, rot=(math.pi / 2, 0, 0)))
    R += [bx(X - 5.2, X + 4.0, 4.2, 5.8, 0, 1.7, "#8A5A34", 0.06), bx(X - 5.4, X + 4.2, 4.1, 5.85, 1.7, 1.95, "#A8743F", 0.05)]
    R += [box((1.1, 1.6, 0.6), (X - 4.0 + i * 2.4, 4.9, 2.25), c, 0.15) for i, c in enumerate(("#E8463A", "#3B82F6", "#222222", "#F2C230"))]
    R += [bx(X - 6.8, X - 5.2, 4.2, 5.6, 0, 3.0, "#5A6B8C", 0.05), bx(X - 7.0, X - 5.0, 4.0, 5.7, 3.0, 3.25, "#E8E3D8", 0.04)]
    join(R, "rack")
    sw_ = empty((X - 6.0, 4.75, 3.85), name="stopwatch")
    cyl(0.6, 0.3, (0, 0, 0), "#D8262A", 32, 0.04, rot=(math.pi / 2, 0, 0), parent=sw_)
    cyl(0.5, 0.05, (0, -0.16, 0), "#FFFFFF", 32, 0.0, rot=(math.pi / 2, 0, 0), parent=sw_)
    box((0.25, 0.2, 0.3), (0, 0, 0.72), "#B9B9B9", 0.03, parent=sw_)
    hp = empty((0, -0.2, 0), sw_, "sw_hand"); box((0.06, 0.04, 0.42), (0, 0, 0.18), "#222222", 0.0, parent=hp)
    D["sw_hand"] = hp
    cyl(0.12, 0.9, (X - 6.6, 4.8, 3.7), "#4F9A3A", 8, 0.0); ball(0.5, (X - 6.6, 4.8, 4.3), "#5FB04A", sz=0.8)
    # ceiling lamp
    cyl(0.05, 1.6, (X, -1.0, 10.4), "#222222", 6, 0.0)
    cone(1.1, 0.35, 0.8, (X, -1.0, 9.3), "#E0A526")
    ball(0.32, (X, -1.0, 8.9), mat("#FFE7A0", 0.3, emit=5.0))
    # lights
    addlight("H", area_light((X + 2, -6, 10.6), (X, 2, 2), 2600, 10, "#FFE2C0"))
    addlight("H", point_light((X, -1.0, 8.4), "#FFC27A", 500, 0.8))
    addlight("H", area_light((X + 7, 9.5, 7), (X + 2, 2, 4), 900, 5, "#C9D8FF"))        # cool dawn through the back window
    addlight("H", area_light((X - 9, 10, 9), (X - 9, 6, 3), 700, 4, "#FFD9A0"))        # kitchen glow
    addlight("H", area_light((X + 4, -13, 7), (X + 2, -6, 4), 700, 5, "#C9D8FF"))      # front window
    addlight("Hout", area_light((X, 12, 20), (X, 18, 0), 4000, 30, "#FFE0C8"))         # the street outside


# ------------------------------------------------------------------------------- B: bus stop + the bus
def build_busstop():
    X = BX
    floor((260, 160), (X, 0, -0.04), D["frost_m"])
    P = [bx(X - 130, X + 130, 3, 9, 0, 0.13, CONC), bx(X - 130, X + 130, 9, 23, 0, 0.12, ASPH), bx(X - 130, X + 130, 23, 26, 0, 0.13, CONC),
         bx(X - 130, X + 130, 8.8, 9.2, 0, 0.3, "#9A9893", 0.03)]
    P += [box((2.4, 0.3, 0.03), (x, 16.0, 0.13), "#F2D45C", 0.0) for x in range(int(X - 120), int(X + 121), 6)]
    join(P, "b_ground")
    HP, HW = [], []
    cols = (("#F28B82", "#7A3B3B"), ("#8EC5FF", "#2F4A7A"), ("#FFE08A", "#A0522D"), ("#B7E4A0", "#3E6B3A"), ("#D7B5FF", "#5A3A7A"),
            ("#FFC48A", "#8A4A2A"), ("#9EE6E0", "#2F6A6A"))
    for i, x in enumerate(range(int(X - 60), int(X + 75), 17)):
        w_, r_ = cols[i % len(cols)]
        home(x, 30, 12, 9 + (i % 3), w_, r_, -1, HP, HW)
    for i, x in enumerate(range(int(X - 52), int(X + 70), 19)):
        w_, r_ = cols[(i + 3) % len(cols)]
        home(x, -16, 12, 9, w_, r_, 1, HP, HW)
    join(HP, "b_houses"); join(HW, "b_wins")
    # bus shelter (generic) + sign pole with a blank bus plate
    sx0 = X - 9.0
    sh = [bx(sx0 - 4, sx0 + 4, -0.6, -0.3, 0.1, 8.2, uniq("#A8CFE8", 0.15, 0.05), 0.02), bx(sx0 - 4.3, sx0 + 4.3, -0.8, 3.6, 8.2, 8.7, "#2F4A7A", 0.1)]
    for x in (sx0 - 4, sx0 + 4):
        for y in (-0.5, 3.2):
            sh.append(cyl(0.16, 8.2, (x, y, 4.1), "#2F4A7A", 10, 0.0))
    sh += [bx(sx0 - 3, sx0 + 3, 0.0, 1.2, 1.6, 1.9, "#8A5A34", 0.04), bx(sx0 - 2.8, sx0 - 2.5, 0.2, 1.0, 0, 1.6, "#2F4A7A"),
           bx(sx0 + 2.5, sx0 + 2.8, 0.2, 1.0, 0, 1.6, "#2F4A7A")]
    SG = X - 12.5
    sh += [cyl(0.13, 8.0, (SG, 3.6, 4.0), "#8A8F99", 8, 0.0), bx(SG - 0.8, SG + 0.8, 3.5, 3.7, 6.6, 8.4, "#2F5FA8", 0.05),
           bx(SG - 0.5, SG + 0.5, 3.45, 3.5, 7.3, 7.9, "#FFFFFF"), cyl(0.14, 0.1, (SG - 0.3, 3.44, 7.2), "#FFFFFF", 10, 0.0, rot=(math.pi / 2, 0, 0)),
           cyl(0.14, 0.1, (SG + 0.3, 3.44, 7.2), "#FFFFFF", 10, 0.0, rot=(math.pi / 2, 0, 0))]
    join(sh, "shelter")
    # bare trees + bushes with frosty tips, street lamps
    T = []
    for (x, y, s) in ((X - 22, -2, 1.3), (X + 14, 0, 1.1), (X + 34, -3, 1.4), (X - 40, -4, 1.2), (X + 52, 27, 1.2), (X - 30, 27.5, 1.1)):
        T.append(cyl(0.4 * s, 6 * s, (x, y, 3 * s), "#6B4A2E", 10, 0.0))
        for a in (0.6, 2.4, 4.2):
            br = cyl(0.17 * s, 3.0 * s, (x + math.cos(a) * 1.0 * s, y + math.sin(a) * 1.0 * s, 6.5 * s), "#6B4A2E", 6, 0.0,
                     rot=(math.sin(a) * 0.7, -math.cos(a) * 0.7, 0))
            T.append(br)
    for (x, y) in ((X - 16, 1.5), (X - 24, 1.8), (X + 44, 1.6), (X - 30, 1.6)):
        T += [ball(1.3, (x, y, 0.8), "#4F7A4A", sx=1.4, sz=0.8), ball(1.0, (x + 0.3, y - 0.2, 1.35), "#DCEAF0", sx=1.3, sz=0.35)]
    join(T, "b_trees")
    L = []
    for x in (X - 30, X + 60, X + 80):
        L += [cyl(0.2, 9.0, (x, 3.4, 4.5), "#2E3440", 8, 0.0), box((0.25, 1.6, 0.25), (x, 4.1, 8.9), "#2E3440", 0.03)]
        box((0.8, 0.8, 0.12), (x, 4.8, 8.55), D["lamp_m"], 0.02)
        addlight("Blamps", point_light((x, 4.8, 8.1), "#FFC98A", 700, 0.8))
    join(L, "b_lamps")
    addlight("B", area_light((X - 10, -30, 30), (X, 10, 4), 16000, 40, "#FFE2CC"))
    addlight("B", area_light((X + 20, 40, 20), (X, 10, 4), 5000, 30, "#B9C6FF"))
    build_bus()


def build_bus():
    p = empty(BUS_REST, name="bus")
    Y_, Bk, G = "#F2B705", "#222222", "#3A3A40"
    P = []
    P.append(bx(-12, 12, -3.1, 3.1, 1.0, 2.0, Bk, 0.1))
    # -y (door) side: lower body split by the door x 6..9
    P += [bx(-12, 6.0, -3.2, -2.95, 2.0, 5.2, Y_), bx(9.0, 12, -3.2, -2.95, 2.0, 5.2, Y_), bx(-12, 12, -3.2, -2.95, 8.6, 9.6, Y_)]
    P += [bx(-12, 12, 2.95, 3.2, 2.0, 5.2, Y_), bx(-12, 12, 2.95, 3.2, 8.6, 9.6, Y_)]
    for x in (-12, -8.4, -4.8, -1.2, 2.4, 6.0, 9.0, 12):
        x0 = x - 0.35 if x > -12 else -12.0
        x0 = min(x0, 11.65)
        P.append(bx(x0, x0 + 0.35, -3.2, -2.95, 5.2, 8.6, Y_)); P.append(bx(x0, x0 + 0.35, 2.95, 3.2, 5.2, 8.6, Y_))
    P += [bx(-12.1, 6.0, -3.25, -3.1, 3.9, 4.2, Bk), bx(9.0, 12.1, -3.25, -3.1, 3.9, 4.2, Bk), bx(-12.1, 12.1, 3.1, 3.25, 3.9, 4.2, Bk)]
    P += [bx(-12.2, -11.9, -3.2, 3.2, 2.0, 9.6, Y_), bx(11.9, 12.2, -3.2, 3.2, 2.0, 5.2, Y_), bx(11.9, 12.2, -3.2, 3.2, 8.6, 9.6, Y_)]
    P.append(box((24.4, 6.4, 0.6), (0, 0, 9.75), Y_, 0.25))
    P += [bx(12.0, 15.2, -2.9, 2.9, 1.4, 4.6, Y_, 0.3), bx(15.0, 15.35, -2.0, 2.0, 1.8, 3.6, "#2A2A2A", 0.05),
          bx(14.6, 15.4, -3.0, 3.0, 1.0, 1.6, Bk, 0.1)]
    P += [bx(-12, 12, -2.95, 2.95, 1.9, 2.15, "#6E7480"), bx(6.0, 9.0, -3.1, -1.6, 1.0, 1.55, "#555A63")]
    for xr in (-10.0, -7.0, -4.0, -1.0, 2.0):
        for sg in (-1, 1):
            P += [bx(xr - 0.9, xr + 0.9, sg * 0.4, sg * 2.9, 2.15, 3.45, "#3F6E5A", 0.12), bx(xr - 1.25, xr - 0.85, sg * 0.4, sg * 2.9, 3.4, 5.4, "#3F6E5A", 0.12)]
    for x in (-7.5, 10.3):
        for sg in (-1, 1):
            P.append(cyl(1.4, 0.9, (x, sg * 3.05, 1.4), "#1E1E22", 20, 0.08, rot=(math.pi / 2, 0, 0)))
            P.append(cyl(0.6, 0.95, (x, sg * 3.05, 1.4), "#9A9DA6", 12, 0.05, rot=(math.pi / 2, 0, 0)))
    body = recenter(join(P, "bus_body"), (0, 0, 0)); body.parent = p
    gl = [bx(12.0, 12.15, -2.9, 2.9, 5.3, 8.5, uniq("#2E4560", 0.12, 0.0))]
    hl = [bx(15.25, 15.4, sg * 2.2 - 0.45, sg * 2.2 + 0.45, 2.6, 3.4, mat("#FFF3C4", 0.3, emit=2.5), 0.05) for sg in (-1, 1)]
    hl += [bx(-12.35, -12.2, sg * 2.4 - 0.4, sg * 2.4 + 0.4, 3.0, 3.8, mat("#FF4A3A", 0.3, emit=2.0), 0.05) for sg in (-1, 1)]
    g = recenter(join(gl + hl, "bus_glass"), (0, 0, 0)); g.parent = p
    D["bus_doors"] = []
    for hx_, sg in ((6.0, 1), (9.0, -1)):
        h = empty((hx_, -3.05, 0), p, "bus_door_h")
        box((1.45, 0.12, 7.4), (sg * 0.75, 0, 4.9), G, 0.04, parent=h)
        box((1.05, 0.14, 4.0), (sg * 0.75, 0, 6.3), uniq("#A8CFE8", 0.15, 0.1), 0.02, parent=h)
        D["bus_doors"].append((h, sg))
    addlight("Bin", point_light((0, 0, 8.8), "#FFF0D0", 900, 2.0)).parent = p
    D["bus"] = p


def bus_doors(open_u):
    for h, sg in D["bus_doors"]:
        h.rotation_euler = (0, 0, math.radians(-sg * 88 * open_u))


# ------------------------------------------------------------------------------- S: school front (no snow, frost)
def build_school():
    X = SX
    floor((300, 300), (X, 0, -0.03), D["frost_m"])
    P = [bx(X - 150, X + 150, -34, -26, 0, 0.14, ASPH), bx(X - 3.5, X + 3.5, -26, SF - 6, 0, 0.1, CONC),
         bx(X - 150, X + 150, -26, -23, 0, 0.13, CONC)]
    join(P, "s_ground")
    brick, trim = "#C2553F", "#F2E6CE"
    B = [bx(X - 24, X + 24, SF, SF + 16, 0, 14, brick), bx(X - 24.3, X + 24.3, SF - 0.3, SF + 16.3, 13.4, 14.6, trim, 0.04),
         bx(X - 24.3, X + 24.3, SF - 0.3, SF, 6.6, 7.1, trim, 0.02),
         bx(X - 7, X + 7, SF - 2.5, SF, 0, 16.5, trim, 0.06), bx(X - 7.3, X + 7.3, SF - 2.8, SF, 16.2, 17.0, brick, 0.05),
         bx(X - 4.2, X + 4.2, SF - 2.7, SF - 2.4, 0, 8.2, "#7A3B3B", 0.04)]
    for i in range(4):
        B.append(bx(X - 7.5, X + 7.5, SF - 2.5 - (i + 1) * 1.6, SF - 2.5 - i * 1.6, 0, 1.6 - i * 0.4, "#D9D2C3", 0.03))
    B += [bx(X - 4.0, X - 0.05, SF - 2.9, SF - 2.6, 1.7, 7.8, "#2F5FA8", 0.05), bx(X + 0.05, X + 4.0, SF - 2.9, SF - 2.6, 1.7, 7.8, "#2F5FA8", 0.05)]
    W = []
    for z in (3.6, 10.2):
        for xo in (-20.5, -15.5, -10.5, 10.5, 15.5, 20.5):
            W.append(bx(X + xo - 1.6, X + xo + 1.6, SF - 0.15, SF + 0.1, z - 1.6, z + 1.6, D["win_m"], 0.03))
            B.append(bx(X + xo - 1.9, X + xo + 1.9, SF - 0.35, SF, z - 1.95, z - 1.6, trim, 0.03))
    for sx in (-1, 1):
        W.append(bx(X + sx * 2.0 - 1.2, X + sx * 2.0 + 1.2, SF - 3.0, SF - 2.8, 4.6, 7.0, D["win_m"], 0.02))
    # railings on the steps
    for x in (X - 7.8, X + 7.8):
        B += [cyl(0.12, 3.2, (x, 21.6, 1.6), "#2E3440", 8, 0.0), cyl(0.12, 2.4, (x, 27.0, 2.8), "#2E3440", 8, 0.0)]
        rl = cyl(1, 1, (0, 0, 0), "#2E3440", 8, 0.0); place_between(rl, (x, 21.6, 3.2), (x, 27.0, 4.0), 0.12); B.append(rl)
    join(B, "school"); join(W, "school_wins")
    text3d("SCHOOL", (X, SF - 2.9, 12.6), 2.6, "#7A3B3B", 0.12, name="school_txt")
    # flagless pole, bushes with frosty tops, bare trees
    T = []
    for (x, y) in ((X - 14, 26), (X - 18.5, 26), (X + 14, 26), (X + 18.5, 26), (X - 23, 26), (X + 23, 26)):
        T += [ball(1.8, (x, y, 1.0), "#3F6B3A", sx=1.2, sz=0.8), ball(1.4, (x + 0.2, y - 0.4, 1.9), "#DCEAF0", sx=1.3, sz=0.35)]
    for (x, y, s) in ((X - 34, 16, 1.5), (X + 34, 14, 1.6), (X - 42, -4, 1.3), (X + 44, -8, 1.4), (X - 30, 40, 1.7), (X + 32, 42, 1.7)):
        T.append(cyl(0.45 * s, 6.5 * s, (x, y, 3.25 * s), "#6B4A2E", 10, 0.0))
        for a in (0.4, 2.2, 4.0, 5.4):
            T.append(cyl(0.2 * s, 3.4 * s, (x + math.cos(a) * 1.1 * s, y + math.sin(a) * 1.1 * s, 7.2 * s), "#6B4A2E", 6, 0.0,
                         rot=(math.sin(a) * 0.65, -math.cos(a) * 0.65, 0)))
    join(T, "s_green")
    # backdrop houses behind (for wide/high shots)
    HP, HW = [], []
    for i, x in enumerate(range(int(X - 90), int(X + 91), 20)):
        if abs(x - X) < 30: continue
        home(x, 36, 13, 9 + (i % 3), ("#F28B82", "#8EC5FF", "#FFE08A", "#B7E4A0")[i % 4], "#6B4A3A", -1, HP, HW)
    join(HP, "s_houses"); join(HW, "s_hwins")
    addlight("S", area_light((X - 30, -40, 34), (X, 16, 4), 22000, 50, "#FFF0DC"))
    addlight("S", area_light((X + 30, -20, 16), (X, 16, 4), 5000, 30, "#BFD0FF"))
    addlight("S", area_light((X, 10, 18), (X, 24, 1), 3000, 30, "#FFE6D0"))


# ------------------------------------------------------------------------------- Y: Jay's backyard at night
def build_yard():
    X = YX
    floor((140, 120), (X, 0, -0.04), frost_mat("#2F5A30", "#3E6B3A", 6.0, 0.5, "yardgrass"))
    hb = "#E9D7B0"
    H = [bx(X - 20, X + 20, 18, 26, 0, 12, hb), gable(X, 22, 41.2, 9.6, 11.7, 3.4, "#7A3B3B"),
         bx(X - 10, X + 10, 14.5, 18, 0, 0.7, planks("#A8743F", "#97663A", 0.8), 0.04),
         bx(X - 1.8, X + 1.8, 17.8, 18.05, 0.7, 7.6, "#5A3A22", 0.05)]
    W = [bx(X - 14 + i * 5.5, X - 10.4 + i * 5.5, 17.85, 18.0, 4.0, 8.0, D["win_m"], 0.03) for i in (0, 1, 4, 5)]
    H += [bx(X - 14.3 + i * 5.5, X - 10.1 + i * 5.5, 17.6, 18.0, 3.7, 4.0, "#FFFFFF", 0.03) for i in (0, 1, 4, 5)]
    # fence (vertical boards)
    F = []
    for x in range(-18, 19):
        F.append(bx(X + x - 0.45, X + x + 0.45, -14.2, -13.9, 0, 5.0 + 0.3 * (x % 2), "#B98A5A", 0.03))
    for y in range(-14, 18):
        for sx in (-1, 1):
            F.append(bx(X + sx * 18.2 - 0.15, X + sx * 18.2 + 0.15, y - 0.45, y + 0.45, 0, 5.0 + 0.3 * (y % 2), "#B98A5A", 0.03))
    join(H, "y_house"); join(W, "y_wins"); join(F, "y_fence")
    # string lights: from the eave to poles at the front
    poles = []
    for (x, y) in ((X - 14, -9), (X + 14, -9)):
        poles.append(cyl(0.18, 10, (X + (x - X), y, 5.0), "#3A3A44", 8, 0.0))
    join(poles, "y_poles")
    for i, (a, b) in enumerate((((X - 16, 17.6, 10.2), (X - 14, -9, 9.6)), ((X - 5, 17.6, 10.2), (X - 14, -9, 9.6)), ((X + 5, 17.6, 10.2), (X + 14, -9, 9.6)),
                                ((X + 16, 17.6, 10.2), (X + 14, -9, 9.6)))):
        light_strand(a, b, n=16, sag=1.4, name=f"ystr{i}")
    # snack table + speaker
    top = table((X - 11.5, 11.5, 0), (4.2, 2.0), 2.6, top="#E8463A", legs="#7D838C")
    sn = [cyl(0.55, 0.35, (X - 12.7, 11.5, top + 0.18), "#F2F2F2", 16, 0.04), ball(0.45, (X - 12.7, 11.5, top + 0.35), "#F2C230", sz=0.5),
          cyl(0.5, 0.9, (X - 10.4, 11.5, top + 0.45), "#8E5CF2", 16, 0.05), box((0.9, 0.9, 0.5), (X - 11.5, 11.7, top + 0.25), "#FFFFFF", 0.08)]
    join(sn, "y_snacks")
    sp, cones = speaker((X + 12.5, 13.0, 0), 0.9, -20)
    D["y_cones"] = cones
    # the patio heater (generic: base, pole, glowing grill, reflector) – NO open fire
    hx, hy = HEATER
    hp = [cyl(1.0, 0.4, (hx, hy, 0.2), "#3A3D45", 24, 0.05), cyl(0.17, 6.6, (hx, hy, 3.7), "#8A8F99", 12, 0.0),
          cone(2.3, 0.25, 0.75, (hx, hy, 8.35), "#B5BAC4"), ball(0.3, (hx, hy, 8.85), "#8A8F99"),
          cyl(0.55, 0.25, (hx, hy, 6.95), "#3A3D45", 20, 0.03)]
    join(hp, "heater")
    D["grill_m"] = uniq("#FF7A2A", 0.4, emit=5.0)
    D["grill"] = cyl(0.48, 1.0, (hx, hy, 7.55), D["grill_m"], 20, 0.03, name="grill")
    gr = [cyl(0.5, 0.05, (hx, hy, 7.2 + 0.2 * i), "#3A3D45", 20, 0.0) for i in range(5)]
    join(gr, "grill_bars")
    D["heat_l"] = addlight("heat", point_light((hx, hy - 0.6, 7.3), "#FF8A3A", 1400, 0.6))
    # night sky decor
    D["moon"] = ball(3.0, (X - 40, 90, 50), mat("#FFF4D6", 0.4, emit=3.0))
    TR = []
    for (x, y, s) in ((X - 30, 30, 1.6), (X + 28, 32, 1.8)):
        TR += [cyl(0.5 * s, 4 * s, (x, y, 2 * s), "#4A3424", 10, 0.0), ball(3.0 * s, (x, y, 6 * s), "#2F5A3A", sz=1.1)]
    join(TR, "y_trees")
    addlight("Y", area_light((X, -6, 22), (X, 4, 0), 9000, 34, "#FFD9A8"))
    addlight("Y", point_light((X - 7, 3, 7), "#FF4FD8", 900, 1.0))
    addlight("Y", point_light((X + 6, 1, 7), "#4FD8FF", 900, 1.0))
    addlight("Y", area_light((X, 16, 12), (X, 2, 2), 2600, 16, "#FFC890"))
    addlight("cold", area_light((X, -10, 18), (X, 4, 2), 6000, 30, "#8FB4FF"))
    addlight("warm", area_light((X - 2, -4, 12), (X - 1, 3, 3), 2600, 14, "#FFC27A"))
    addlight("tglow", point_light((TY[0] - 1.5, TY[1] - 3.0, 5.0), "#FFB060", 500, 1.5))


# ------------------------------------------------------------------------------- cast
def tshirt(c, shirt):
    """Bare arms + short sleeves (the kids who wear no coat)."""
    sk = mat(c.skin)
    for a in (c.armL, c.armR): a.data.materials[0] = sk
    for sh in (c.shL, c.shR):
        box((1.06, 1.06, 0.78), (0, 0, -0.2), shirt, 0.07, parent=sh, name=c.name + "_tee")


SHIRTS = ("#E8463A", "#3B82F6", "#F2C230", "#22B573", "#F25CA2", "#8E5CF2", "#FF8A3D", "#2EC4D6", "#FFFFFF")


def build_cast():
    toby = Toby(); jay = Jay(); dj = Dancer()
    mom = Blox("mom", skin="tan", shirt="#C0533A", pants="#3E4A6A", shoes="#5A3A22", arms="#C0533A",
               hair=("bun", "#3A2414"), extras=[("hands",), ("stripe", "#F2D49B"), ("scarf", "#F2D49B")], face="happy")
    crowd = []
    for i in range(9):
        c = Townie(i, party=False)
        tshirt(c, _hex_of(c))
        crowd.append(c)
    D["phats"] = [cone(0.5, 0.0, 1.0, (0.1, 0, 1.75), col, rot=(0, 0.15, 0), parent=crowd[i].headpiv, name="phat")
                  for i, col in ((0, "#FF5A5A"), (3, "#5AC8FF"), (5, "#FFD34A"), (7, "#7CE07C"))]
    D.update(toby=toby, jay=jay, dj=dj, mom=mom, crowd=crowd)
    D["cast"] = [toby, jay, dj.c, mom] + crowd
    D["defface"] = {c.name: c.head.data.materials[0].name.split("_")[1] for c in D["cast"]}
    # coats
    D["tc"] = Coats(toby, [(layer_dims(k), COATS[k - 1]) for k in range(1, 12)], "tc", show_inner=(3,))
    D["djc"] = Coats(dj.c, [(layer_dims(11), COATS[10])], "djc")
    D["jc"] = Coats(jay, [(layer_dims(5), COATS[8])], "jc")
    D["fc"] = {}
    for k, i in GIVE_T.items():
        D["fc"][i] = Coats(crowd[i], [(layer_dims(3) if k == 3 else layer_dims(5), COATS[k - 1])], f"fc{i}")
    D["fc"][8] = Coats(crowd[8], [(layer_dims(5), "#F28BC0")], "fc8")
    # Jay's frost (cap top + icicles under the brim)
    fr = [box((1.45, 1.42, 0.14), (0, 0.03, 1.66), "#F4FAFF", 0.05)]
    fr += [cone(0.1, 0.0, 0.38, (x, -1.12, 0.92), "#E8F6FF", 8, rot=(math.pi, 0, 0)) for x in (-0.5, -0.17, 0.17, 0.5)]
    D["frost"] = recenter(join(fr, "jayfrost"), (0, 0, 1.5)); D["frost"].parent = jay.headpiv
    # Mom's mug
    mg = [cyl(0.32, 0.65, (0, 0, 0), "#FFFFFF", 16, 0.04), torus(0.2, 0.06, (0.38, 0, 0), "#FFFFFF", rot=(math.pi / 2, 0, 0)),
          cyl(0.27, 0.05, (0, 0, 0.31), "#7A4A2A", 16, 0.0)]
    D["mug"] = join(mg, "mug")
    # Jay's zipper pull
    D["zip"] = box((0.22, 0.12, 0.4), (0, 0, -80), "#C9CCD2", 0.04, name="zip")


def _hex_of(c):
    """Shirt colour of a Townie (read back from its torso material)."""
    col = c.torso.active_material.diffuse_color
    def tos(x): x = max(0.0, min(1.0, x)); return x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055
    return "#%02X%02X%02X" % tuple(int(round(tos(v) * 255)) for v in col[:3])


# coat k -> who gets it (townie index); 11 -> Dancer, 9 -> Jay are handled separately
GIVE_T = {10: 0, 8: 1, 7: 2, 6: 3, 5: 4, 4: 5, 3: 6, 2: 7}
GIVE_ORDER = [11, 10, 9, 8, 7, 6, 5, 4, 3, 2]


def build_props(S):
    D["jk"] = {k: jacket(COATS[k - 1], f"jk{k}", big=(k == 11)) for k in range(1, 12)}
    D["feathers"] = [Feathers(18, 2), Feathers(18, 5)]
    D["steam"] = {k: Steam("st_" + k) for k in ("toby", "jay", "a", "b", "c", "d")}
    D["smoke"] = [ball(0.5, (0, 0, -80), "#8A8F99", name=f"smoke{i}") for i in range(4)]
    # mirror frame (parented to the camera, round beat)
    mf = empty((0, 0, 0), S.camera, "mframe")
    fm = mat("#B5833A", 0.35)
    for (x, y, w_, h_) in ((-0.36, 0, 0.09, 1.4), (0.36, 0, 0.09, 1.4), (0, 0.66, 0.8, 0.1), (0, -0.66, 0.8, 0.1)):
        box((w_, h_, 0.02), (x, y, -1.0), fm, 0.0, parent=mf)
    D["mframe"] = mf


# =============================================================================== moods / key light
MOODS = {
    # sun E, sun col, sun rot, bg col, bg str, sky low, sky top, window emit, lamp emit, light groups, key power
    "school": (2.4, "#DDE6FF", (64, 0, -35), "#AFC6E6", 0.65, "#F2D2C4", "#6F9ED8", 0.5, 0.0, {"S": 1.0}, 150),
    "school2": (3.0, "#FFF3E0", (55, 0, -30), "#BFD8F2", 0.75, "#FFE7C8", "#5FA6EE", 0.4, 0.0, {"S": 1.0}, 130),
    "hall": (1.6, "#FFC9A8", (70, 0, -50), "#B8C4E0", 0.5, "#FFC6A0", "#7C8FD0", 1.0, 1.0, {"H": 1.0, "Hout": 1.0}, 110),
    "bus": (2.2, "#FFC4A0", (72, 0, -60), "#B9C2E6", 0.6, "#FFB894", "#6C86D6", 1.2, 2.0, {"B": 1.0, "Bin": 1.0, "Blamps": 1.0}, 150),
    "yard": (0.5, "#9DB4FF", (55, 0, 30), "#2A3566", 0.4, "#3A3F7F", "#141E4A", 2.2, 3.0, {"Y": 1.0, "heat": 1.0}, 230),
    "yard_cold": (0.6, "#8FB0FF", (55, 0, 30), "#24356E", 0.45, "#2E4A8F", "#101A44", 1.4, 2.0, {"Y": 0.45, "cold": 1.0, "tglow": 1.0}, 210),
    "yard_warm": (0.5, "#9DB4FF", (55, 0, 30), "#2A3566", 0.4, "#3A3F7F", "#141E4A", 2.4, 3.0, {"Y": 1.1, "warm": 1.0}, 230),
}


def setmood(key): D["mood"] = key


def apply_mood():
    E, sc, sr, bg, bgs, low, top, we, le, groups, kp = MOODS[D["mood"]]
    s = D["sun"]; s.data.energy = E; s.data.color = srgb(sc)
    s.rotation_euler = tuple(math.radians(a) for a in sr)
    D["bg"].inputs[0].default_value = (*srgb(bg), 1); D["bg"].inputs[1].default_value = bgs
    for a, b in D["skym"]:
        a.default_value = (*srgb(low), 1); b.default_value = (*srgb(top), 1)
    set_emit(D["win_m"], we); set_emit(D["lamp_m"], le)
    for k, lst in D["lights"].items():
        for (l, e) in lst:
            l.data.energy = e * groups.get(k, 0.0)
    if "heat" in groups and D.get("heat_scale") is not None:
        D["heat_l"].data.energy = 1400 * D["heat_scale"]
    D["keyp"] = D.get("keyp_override") or kp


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
    k.location = lp
    k.rotation_euler = (tg - lp).to_track_quat('-Z', 'Y').to_euler()
    k.data.size = max(2.0, dist * 0.5)
    k.data.energy = D["keyp"] * (max(dist, 5.0) / 10.0) ** 2


# =============================================================================== per-frame state
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.at(1000 + i * 30, 1000, 0); c.pose(); c.face(D["defface"].get(c.name, "neutral")); show(c.root, True)
    show(D["toby"].headpiv, True)
    for co in [D["tc"], D["djc"], D["jc"]] + list(D["fc"].values()): co.apply(0)
    for o in D["phats"]: show(o, False)
    show(D["frost"], False); D["frost"].scale = (1, 1, 1)
    show(D["mug"], False); show(D["zip"], False)
    show(D["mframe"], False)
    for k, o in D["jk"].items():
        hang(k)
    for f in D["feathers"]: f.at((0, 0, -80), 0)
    for s in D["steam"].values(): s.hide()
    for o in D["smoke"]: o.hide_render = True
    D["bus"].location = BUS_REST; bus_doors(1.0)
    set_mat_col(D["grill_m"], "#FF7A2A", 5.0); D["heat_scale"] = 1.0
    D["sw_hand"].rotation_euler = (0, -t * 6.0, 0)
    D["tgt"] = None; D["keyp_override"] = None
    s = 1 + 0.08 * abs(math.sin(t * 6.28))
    for c in D["y_cones"]: c.scale = (s, s, 1)


def hang(k):
    o = D["jk"][k]; show(o, True)
    o.rotation_mode = 'XYZ'
    x = HX + RACK_X[k - 1]
    if k == 11:
        o.location = (x, 4.4, 6.6); o.rotation_euler = (0, 0, 0)
    else:
        o.location = (x, 5.0 - 0.18 * (k % 2), 6.95); o.rotation_euler = (0, math.radians(4 * ((k * 7) % 5 - 2)), math.radians(6 * ((k * 3) % 3 - 1)))
    o.scale = (1, 1, 1)


def rack(n_worn):
    """Coats 1..n_worn are on Toby, the rest hang on the rack."""
    for k in range(1, 12):
        if k <= n_worn: show(D["jk"][k], False)


# ---- Toby's coat timeline
def toby_state(t):
    n, inf, tu, toff = 10, 1.0, None, None
    for (te, ne, ie, kind) in D["tev"]:
        if t < te: break
        if kind == "pop": tu, toff = te, None
        elif kind == "off": toff, tu = te, None
        else: tu = toff = None
        n, inf = ne, ie
    return n, inf, (t - tu if tu is not None else None), (t - toff if toff is not None else None)


def tdress(t, n=None, inflate=None, nosleeve=(), noarms=False, drop=0.0, bounce=True, u=None, pov=False):
    c = D["toby"]
    n0, inf0, u0, uoff = toby_state(t)
    if n is None: n = n0
    if inflate is None: inflate = inf0
    if u is None: u = u0
    D["tc"].apply(n, u, inflate, nosleeve=nosleeve, noarms=noarms, drop=drop, pov=pov)
    rack(n)
    du = u if u is not None else uoff
    if bounce and du is not None and 0 <= du < 0.45:
        k = 0.09 * math.sin(du * 24) * math.exp(-du * 7)
        hs = c.hip.scale; c.hip.scale = (hs[0] * (1 + k), hs[1] * (1 + k), hs[2] * (1 - k))
    return n


def toby_at(x, y, yaw=0, face="neutral"):
    c = D["toby"]; c.at(x, y, yaw); c.face(face); return c


def toby_idle(t, amt=0.35, armL=(6, 6), armR=(6, 6), head=(0, 2, 0), **kw):
    return D["toby"].idle(t, 1, amt, armL=armL, armR=armR, head=head, **kw)


def body_centre(c):
    return c._chain(c.root, c.hip) @ Vector((0, 0, 1.3))


def feathers_at(t, t_pop, c, scale=1.0, slot=None):
    u = (t - t_pop) / 0.6
    if 0 < u < 1:
        f = D["feathers"][slot if slot is not None else 0]
        f.at(body_centre(c) + Vector((0, 0, 0.6)), u, scale)


def dancer_at(t, x, y, yaw=0, z=0.0, speed=1.0, style=None, coat=False, u=None):
    dj = D["dj"]; dj.at(x, y, yaw, z); dj.dance(t, style=style, speed=speed)
    if coat: D["djc"].apply(1, u)


def crowd_coats(t, on=True):
    if not on: return
    for i, co in D["fc"].items(): co.apply(1)


def mom_at(t, x, y, yaw, nod_t=None, face="happy"):
    m = D["mom"]; m.at(x, y, yaw)
    nod = 0.0
    if nod_t is not None and t >= nod_t: nod = 14 * math.sin(math.pi * clamp((t - nod_t) / 0.5))
    m.idle(t, 7, 0.4, armR=(78, -12), armL=(10, 4), head=(0, 4 + nod, 0)); m.face(face)
    show(D["mug"], True); D["mug"].location = m.hand("R", 2.15) + Vector((0, -0.25, 0.35))
    D["mug"].rotation_euler = (0, 0, m.root.rotation_euler.z)
    return m


# ---- sets
KIDS_S = [(393.0, 17.4, 18, 0.0), (395.6, 14.6, 10, 0.0), (397.8, 18.0, -8, 0.0), (393.8, 21.7, 14, 0.4), (396.4, 23.3, 5, 0.8),
          (399.4, 21.6, -15, 0.4), (391.2, 19.8, 25, 0.0), (398.6, 13.4, -20, 0.0), (394.9, 25.3, 0, 1.2)]
TS = (404.2, 15.2)          # Toby at school


def kids_school(t, coats=False, skip=(), shiver=True, look=None):
    for i, c in enumerate(D["crowd"]):
        if i in skip: continue
        x, y, yaw, z = KIDS_S[i]
        if look is not None: yaw = yaw_to(x, y, *look)
        c.at(x, y, yaw, z)
        jit = 0.05 * math.sin(t * 38 + i) if (shiver and not coats) else 0.0
        if (i % 3 == 0) and not coats:
            c.idle(t, i, 0.5, armL=(74, -44), armR=(66, -44), head=(0, 2, 0), bob=jit)
            c.face(("worried", "smug", "happy")[i % 3])
        elif i % 3 == 1:
            c.idle(t, i, 1.0, armL=(18, 6), armR=(36 + 25 * math.sin(t * 3 + i), 18), head=(10 * math.sin(t * 1.3 + i), 0, 0), bob=jit)
            c.face("grin" if i % 2 else "happy")
        else:
            c.idle(t, i, 0.8, armL=(12, 8), armR=(12, 8), head=(-12, 0, 0), bob=jit)
            c.face("happy" if coats else ("smug" if i % 2 else "talk"))
        if coats: D["fc"][i].apply(1)
    if not coats:
        for key, i in (("a", 1), ("b", 4), ("c", 2), ("d", 7)):
            if i not in skip: D["steam"][key].at(t, D["crowd"][i], 1.4, i * 0.37)


def school(t, mood="school"):
    setmood(mood)


def hall(t, dancer="back", dpos=None):
    setmood("hall")
    if dancer == "back": dancer_at(t, *(dpos or (HX + 7.0, 16.2, 0)))
    elif dancer == "front": dancer_at(t, *(dpos or (HX + 4.0, -20.5, 180)))
    elif dancer == "kitchen": dancer_at(t, *(dpos or (HX - 10.6, 10.4, 45)))


def busstop(t, mood="bus"):
    setmood(mood)


def bus_kids(t, bus_loc, staring=True, jay_facepalm=False, skip=()):
    """Kids seated by the door-side windows (facing out), Jay at row -7."""
    seats = [(-10.0, -1.15, 0), (-4.0, -1.15, 1), (-1.0, -1.15, 2), (2.0, -1.15, 3), (-10.0, 1.15, 4), (2.0, 1.15, 5)]
    for (xl, yl, i) in seats:
        if i in skip: continue
        c = D["crowd"][i]
        x, y = bus_loc.x + xl, bus_loc.y + yl
        yaw = yaw_to(x, y, DOOR.x if staring else x, (DOOR.y - 1) if staring else y - 5)
        if yl > 0: yaw = yaw_to(x, y, x + 0.5, y - 5)
        c.sit(x, y, yaw, seat=3.3, armL=(30, 6), armR=(30, 6), head=(0, -4, 0))
        c.face("shocked" if staring else ("grin", "happy")[i % 2])
    j = D["jay"]
    jx, jy = bus_loc.x - 7.0, bus_loc.y - 1.15
    if jay_facepalm:
        j.sit(jx, jy, 0, seat=3.3, armR=(158, -32), armL=(20, 6), head=(0, 14, 0))
        j.face("sad")
    else:
        j.sit(jx, jy, yaw_to(jx, jy, DOOR.x, DOOR.y - 1), seat=3.3, armL=(30, 6), armR=(30, 6))
        j.face("shocked")


YF = {"dj": (YX + 5.2, 8.0), "t0": (YX - 6.8, 6.5), "jay": (YX - 5.4, 0.2), "t1": (YX + 0.8, 7.2), "t2": (YX - 2.6, 9.6),
      "t3": (YX + 1.6, 11.4), "t4": (YX - 9.0, 2.2), "t5": (YX + 10.2, 6.8), "t6": (YX + 11.5, 1.5), "t7": (YX - 7.0, 11.2)}
COAT_TO = {11: "dj", 10: "t0", 9: "jay", 8: "t1", 7: "t2", 6: "t3", 5: "t4", 4: "t5", 3: "t6", 2: "t7"}


def who(key):
    if key == "dj": return D["dj"].c
    if key == "jay": return D["jay"]
    return D["crowd"][int(key[1:])]


def coats_of(key):
    if key == "dj": return D["djc"]
    if key == "jay": return D["jc"]
    return D["fc"][int(key[1:])]


def yard(t, mood="yard", mode="dance", skip=(), look=None, catch=True):
    """Backyard. mode: dance | stop (shiver) | still (stand, watching) | warm (dance in coats). Catches coats from D['gives']."""
    setmood(mood)
    tx, ty = TY
    for key, (x, y) in YF.items():
        if key in skip: continue
        c = who(key)
        yaw = yaw_to(x, y, *(look or (tx, ty)))
        if key == "dj":
            c.at(x, y, yaw - 25)
            continue
        c.at(x, y, yaw)
        i = 9 if key == "jay" else int(key[1:])
        if mode in ("dance", "warm"):
            dance(c, t * (0.9 + 0.04 * i) + i * 0.37, style=(i + int(t * 0.5)) % 3, amt=0.7, faces=("happy", "grin"))
        elif mode == "stop":
            s = math.sin(t * 40 + i)
            c.idle(t, i, 0.3, armL=(74, -44), armR=(66, -44), head=(0, 6, 0), bob=0.05 * s, twist=4 * s)
            c.face(("worried", "sad", "cry")[i % 3])
        else:
            c.idle(t, i, 0.6, armL=(12, 6), armR=(12, 6), head=(0, -2, 0)); c.face(("happy", "grin")[i % 2])
    if mode == "dance":
        for o in D["phats"]: show(o, True)
    # coats the friends caught so far
    if catch:
        for k, key in COAT_TO.items():
            if key in skip: continue
            tc = D["gives"][k] + 0.33
            if t >= tc:
                coats_of(key).apply(1, t - tc)


def toby_yard(t, face="neutral", n=None):
    c = toby_at(TY[0], TY[1], 0, face)
    toby_idle(t, 0.25)
    tdress(t, n=n)
    return c


def flights(t):
    """Coats flying from Toby to the friends (refrain4 + share)."""
    c = D["toby"]
    for k, key in COAT_TO.items():
        te = D["gives"][k]
        u = (t - te) / 0.36
        o = D["jk"][k]
        if 0 <= u < 1:
            show(o, True)
            fd = c.face_dir(); fd.z = 0; fd.normalize()
            p0 = body_centre(c) + Vector((0, 0, 1.2)) + fd * 2.5
            f = who(key); p1 = f._chain(f.root, f.hip) @ Vector((0, 0, 1.4))
            p = p0.lerp(p1, u) + Vector((0, 0, 3.0 * math.sin(math.pi * u)))
            o.location = p; o.rotation_euler = (u * 2.5, u * 1.5, u * 9 + k)
            s = 0.9 + 0.2 * math.sin(math.pi * u); o.scale = (s, s, s)
        else:
            show(o, False)


# =============================================================================== shots
def make_shots(S):
    W = S.wt
    sp = S.span
    shots = []

    def shot(t0, fn): shots.append((t0, fn))

    def w(word, n=1, beat=None): return W(word, n, beat)

    def words(beat): return [x["s"] for x in next(sc for sc in S.scenes if sc["beat"] == beat)["words"]]

    r1, r2, r3, r4 = words("refrain1"), words("refrain2"), words("refrain3"), words("refrain4")
    # ---- Toby's coat events: (time, n, inflate, kind)
    ev = [(-1.0, 10, 1.0, "set"), (sp("refrain1")[0] - 0.05, 0, 1.0, "set")]
    ev += [(x + 0.06, i + 1, 1.0, "pop") for i, x in enumerate(r1)]
    ev += [(sp("train")[0], 0, 1.0, "set"), (w("coat", 1, "train") + 0.05, 1, 1.0, "pop"), (w("coat", 2, "train") + 0.05, 2, 1.0, "pop"),
           (w("bag", 1, "train") + 0.02, 3, 1.0, "pop")]
    ev += [(x + 0.06, 4 + i, 1.0, "pop") for i, x in enumerate(r2)]
    ev += [(w("rounder", 1, "round") + 0.04, 9, 1.0, "pop"), (w("rounder", 2, "round") + 0.04, 10, 1.0, "pop"),
           (w("ball", 1, "round") + 0.04, 10, 1.06, "pop")]
    ev += [(x + 0.06, 10, 1.08 + 0.02 * i, "pop") for i, x in enumerate(r3[:4])] + [(r3[4] + 0.06, 11, 1.0, "pop")]
    ev += [(x + 0.06, 10 - i, 1.0, "off") for i, x in enumerate(r4)]
    t_unz = w("unzipped") + 0.1
    ev += [(t_unz + 0.12 * j, 5 - j, 1.0, "off") for j in range(5)]
    D["tev"] = sorted(ev, key=lambda e: e[0])
    D["gives"] = {}
    for i, x in enumerate(r4): D["gives"][GIVE_ORDER[i]] = x + 0.06
    for j in range(5): D["gives"][GIVE_ORDER[5 + j]] = t_unz + 0.12 * j
    t_bag, t_slv = w("bag", 1, "train") + 0.02, w("sleeves", 1, "train") + 0.02

    # ================= HOOK (school front, cold blue morning): T-shirt kids left, Toby = a giant coat stack right
    def hook_wide(S, t, tau, loop=False):
        school(t, "school2" if loop else "school")
        kids_school(t, coats=loop)
        dancer_at(t, 400.2, 22.6, -10, z=0.4, coat=loop)
        c = toby_at(TS[0], TS[1], -14, "neutral")
        toby_idle(t, 0.3, head=(0, 0, 0))
        tdress(t, n=1 if loop else 10, u=None)
        if not loop: D["steam"]["toby"].at(t, c, 1.6, 0.6)
        if loop:
            jy = D["jay"]; jy.at(400.4, 12.8, -20); jy.idle(t, 3, 0.7, armL=(20, 6), armR=(30 + 20 * math.sin(t * 3), 14)); jy.face("grin")
            D["jc"].apply(1)
        u = clamp((tau + 1.75) / 3.6)
        p = Vector((401.0, 0.4, 6.4)).lerp(Vector((401.4, 3.2, 5.8)), u)
        C(S, p, Vector((401.2, 18.0, 4.8)), 25, 0, 0.02, tau + 40)
    shot(0.0, lambda S, t: hook_wide(S, t, t))

    def hook_cu(S, t):
        school(t)
        kids_school(t)
        dancer_at(t, 399.4, 22.0, -10, z=0.4)
        c = toby_at(TS[0], TS[1], -14, "neutral")
        te = w("eleven", 1, "hook")
        toby_idle(t, 0.2, head=(0, 0, 0))
        tdress(t, n=10, u=(t - te) if t >= te else None)
        if t >= te + 0.1: c.face("smug" if t < te + 0.5 else "neutral")
        D["steam"]["toby"].at(t, c, 1.6, 0.6)
        hp = c.head_pos()
        cam(S, t, w("i", 1, "hook"), sp("hook")[1], hp + Vector((-3.0, -11.5, -0.6)), hp + Vector((-2.3, -9.0, -0.9)),
            hp + Vector((-0.4, 0, -2.6)), hp + Vector((-0.3, 0, -2.3)), lens=30, shake=0.02 + 0.05 * (abs(t - te - 0.05) < 0.12))
    shot(w("i", 1, "hook") - 0.03, hook_cu)

    # ================= REFRAIN 1: POV in the hallway, a coat per PUFF (n 0 -> 5)
    def pov(S, t, k, pops, tx, var, face_y=180):
        hall(t, "back")
        c = toby_at(tx, 0.6, face_y)
        n, inf, u, _ = toby_state(t)
        kick = pop_u(t, pops[k]) if t >= pops[k] else 0.0
        reach = 58 + 26 * math.exp(-max(0.0, t - pops[k]) * 6) * (t >= pops[k] - 0.05)
        s1 = math.sin(t * 9)
        c.pose(armL=(reach + 5 * s1, -24), armR=(reach - 5 * s1, -24), head=(0, 0, 0))
        n0, inf0, u0, _ = toby_state(t)
        D["tc"].apply(n0, u0, inf0, pov=True, arms_free=True)
        rack(n0)
        rack(n)
        show(c.headpiv, False)
        hp = c.head_pos()
        fd = c.face_dir(); fd.z = 0; fd.normalize()
        off, rl, ln = var
        tgt = hp + fd * 2.8 + Vector((0, 0, -3.0)) + Vector(off)
        C(S, hp - fd * (0.9 + 0.3 * kick) + Vector((0, 0, 0.5)), tgt, ln + 1, rl, 0.03 + 0.08 * math.exp(-max(0, t - pops[k]) * 10) * (t >= pops[k]), t * 3.0)
        feathers_at(t, pops[k], c, 1.0, k % 2)
        return c, n

    POVV = [((0.0, 0.0, 0.0), -5, 19), ((0.5, 0.0, 0.2), 6, 20), ((-0.4, 0.0, 0.3), -7, 19), ((0.3, 0.0, -0.1), 5, 21), ((0.0, 0.0, 0.4), -3, 18)]

    def fly_in(t, pops, base):
        """Coat base+j flies from its hook to my chest in the 0.22 s before its PUFF."""
        c = D["toby"]
        for j, tp in enumerate(pops):
            k = base + j + 1
            u = (t - (tp - 0.22)) / 0.22
            if 0 <= u < 1:
                o = D["jk"][k]; show(o, True)
                h0 = Vector(o.location)
                p1 = body_centre(c) + Vector((0, 0, 1.4))
                o.location = h0.lerp(p1, ease(u)) + Vector((0, 0, 1.2 * math.sin(math.pi * u)))
                o.rotation_euler = (u * 1.2, 0, u * 3.0)
            elif u >= 1 and k <= 11:
                show(D["jk"][k], False)

    p1 = [x + 0.06 for x in r1]
    cuts1 = [sp("refrain1")[0]] + r1[1:]
    for k in range(5):
        def rf1(S, t, k=k):
            c, n = pov(S, t, k, p1, HX - 2.6, POVV[k])
            fly_in(t, p1, 0)
        shot(cuts1[k] - 0.02, rf1)

    # ================= JAY1 (school): Jay, no coat, arms crossed: "not cool". CU Toby (n 5): "never cold."
    TJ = (403.2, 12.6)

    def jay_school(t, face="smug", shake_t=None):
        j = D["jay"]; j.at(397.4, 13.4, 22)
        sh = 0.0
        if shake_t is not None and t >= shake_t: sh = 18 * math.sin((t - shake_t) * 16) * max(0, 1 - (t - shake_t) / 0.6)
        j.idle(t, 3, 0.4, armL=(76, -46), armR=(68, -46), head=(sh, 2, 0), bob=0.04 * math.sin(t * 40))
        j.face(face)
        D["steam"]["jay"].at(t, j, 1.3, 0.2)
        return j

    def j1(S, t):
        school(t)
        kids_school(t, skip=(1, 7))
        dancer_at(t, 395.6, 22.6, 10, z=0.4)
        jay_school(t, "smug" if t < w("not", 1, "jay1") else "talk", w("not", 1, "jay1"))
        c = toby_at(TJ[0], TJ[1], -60, "neutral"); toby_idle(t, 0.2); tdress(t)
        hp = D["jay"].head_pos()
        cam(S, t, sp("jay1")[0], w("i", 1, "jay1"), hp + Vector((3.4, -9.6, 0.8)), hp + Vector((2.8, -8.0, 0.6)), hp + Vector((0.6, 0, -1.4)), lens=32, shake=0.015)
    shot(sp("jay1")[0], j1)

    def j2(S, t):
        school(t)
        kids_school(t)
        dancer_at(t, 396.0, 24.0, 15, z=1.2)
        jay_school(t, "talk")
        tn = w("never", 1, "jay1")
        c = toby_at(TJ[0], TJ[1], -60, "neutral" if t < w("cold", 1, "jay1") else "determined")
        nod = 10 * math.sin(clamp((t - tn) / 0.35) * math.pi) if t >= tn else 0.0
        toby_idle(t, 0.15, head=(0, nod, 0)); tdress(t)
        D["steam"]["toby"].at(t, c, 1.5, 0.1)
        cam_face(S, t, c, 8.2, 34, w("i", 1, "jay1"), sp("jay1")[1], push=1.2, up=0.3, side=-1.2, dz=-1.3)
    shot(w("i", 1, "jay1") - 0.03, j2)

    # ================= TRAIN (hallway at dawn): warm-up in the hoodie, then a coat / a coat on my coat / a sleeping bag with sleeves
    TH = (HX + 2.4, 0.4)

    def t1(S, t):
        hall(t, "back")
        c = toby_at(TH[0], TH[1], 0, "determined")
        ph = t * 6.0
        c.pose(armL=(180 * (0.5 + 0.5 * math.sin(ph)), 20), armR=(180 * (0.5 + 0.5 * math.sin(ph + 3.14)), 20), head=(0, -4, 0),
               bob=0.06 * abs(math.sin(ph)))
        tdress(t)
        cam(S, t, sp("train")[0], w("a", 1, "train"), (HX + 3.0, -8.4, 6.2), (HX + 2.6, -6.6, 5.8), (HX + 1.6, 4.0, 4.4), lens=24, shake=0.012)
    shot(sp("train")[0], t1)

    def t2(S, t):
        hall(t, "back")
        c = toby_at(TH[0], TH[1], 0, "determined")
        n, inf, u, _ = toby_state(t)
        toby_idle(t, 0.3, armL=(10, 8), armR=(10, 8))
        tdress(t)
        rack(n)
        pops = [w("coat", 1, "train") + 0.05, w("coat", 2, "train") + 0.05]
        fly_in(t, pops, 0)
        for j, tp in enumerate(pops): feathers_at(t, tp, c, 0.8, j)
        hp = c.head_pos()
        cam(S, t, w("a", 1, "train"), w("a", 3, "train"), hp + Vector((-3.6, -9.0, 0.2)), hp + Vector((-3.0, -7.6, 0.0)), hp + Vector((0.2, 0, -2.3)), lens=28, shake=0.015)
    shot(w("a", 1, "train") - 0.03, t2)

    def t3(S, t):
        hall(t, "back")
        c = toby_at(TH[0], TH[1], 0, "neutral" if t < t_slv else "determined")
        n, inf, u, _ = toby_state(t)
        toby_idle(t, 0.25, armL=(14, 10), armR=(14, 10))
        drop = 0.0
        if t < t_bag:
            tdress(t, n=2)
            # the rolled-up sleeping bag falls in from the top of the frame
            o = D["jk"][3]; show(o, True); uu = clamp((t - (t_bag - 0.32)) / 0.32)
            o.location = body_centre(c) + Vector((0, -0.2, 9.0 - 7.0 * ein(uu))); o.rotation_euler = (1.57, 0, 0.4 * uu)
            if t < t_bag - 0.32: show(o, False)
        else:
            show(D["jk"][3], False)
            tdress(t, nosleeve=(3,) if t < t_slv else (), noarms=t < t_slv, u=(t - t_slv) if t >= t_slv else None)
        rack(max(n, 3) if t >= t_bag else 2)
        feathers_at(t, t_bag, c, 1.1, 0); feathers_at(t, t_slv, c, 1.1, 1)
        hp = c.head_pos()
        cam(S, t, w("a", 3, "train"), sp("train")[1], hp + Vector((4.6, -8.4, -2.4)), hp + Vector((3.6, -6.9, -2.2)), hp + Vector((0.3, 0, -2.0)),
            lens=26, shake=0.015 + 0.05 * (abs(t - t_slv) < 0.15), roll=4)
    shot(w("a", 3, "train") - 0.03, t3)

    # ================= REFRAIN 2: POV + outside cuts, n 4 -> 8, rounder on every PUFF
    p2 = [x + 0.06 for x in r2]
    cuts2 = [sp("refrain2")[0] - 0.06] + r2[1:]

    def rf2(S, t, k):
        if k in (0, 2):
            c, n = pov(S, t, k, p2, HX - 0.6, POVV[k + 1])
            fly_in(t, p2, 3)
            return
        hall(t, "back")
        c = toby_at(TH[0], TH[1], 0, "determined")
        toby_idle(t, 0.3, armL=(10, 8), armR=(10, 8))
        n = tdress(t)
        rack(n); fly_in(t, p2, 3)
        feathers_at(t, p2[k], c, 1.1, k % 2)
        hp = c.head_pos()
        bump = 0.08 * math.exp(-max(0, t - p2[k]) * 10) * (t >= p2[k])
        if k == 1:
            C(S, hp + Vector((2.6, -8.6, -0.8)), hp + Vector((0.2, 0, -2.3)), 28, 5, 0.03 + bump, t * 3)
        elif k == 3:
            C(S, hp + Vector((-6.5, -9.0, -3.2)), hp + Vector((0.4, 0, -2.0)), 24, -6, 0.03 + bump, t * 3)
        else:
            cam(S, t, cuts2[4], sp("refrain2")[1], hp + Vector((0.6, -9.6, -1.2)), hp + Vector((0.5, -8.4, -1.2)), hp + Vector((0.1, 0, -2.4)), lens=26, shake=0.03 + bump)
    for k in range(5):
        shot(cuts2[k] - 0.02, lambda S, t, k=k: rf2(S, t, k))

    # ================= MOM: OTS from behind Toby to Mom in the kitchen doorway; CU Toby nods
    TM = (HX - 1.5, -1.0)
    MM = (HX - 9.0, 5.0)
    ym = yaw_to(TM[0], TM[1], *MM)

    def m1(S, t):
        hall(t, "kitchen")
        mom_at(t, MM[0], MM[1], yaw_to(MM[0], MM[1], *TM), nod_t=w("warm", 1, "mom") - 0.05)
        c = toby_at(TM[0], TM[1], ym, "neutral"); toby_idle(t, 0.2); tdress(t)
        hp = c.head_pos()
        mh = D["mom"].head_pos()
        cam(S, t, sp("mom")[0], w("mom", 2, "mom"), (TM[0] + 1.3, -6.0, hp.z + 0.6), (TM[0] + 1.1, -5.2, hp.z + 0.4), hp.lerp(mh, 0.5) + Vector((0, 0, -1.4)), lens=26, shake=0.012)
    shot(sp("mom")[0], m1)

    def m2(S, t):
        hall(t, "front")
        mom_at(t, MM[0], MM[1], yaw_to(MM[0], MM[1], *TM))
        tr = w("right", 1, "mom")
        nod = 12 * math.sin(clamp((t - tr + 0.05) / 0.3) * math.pi) if t >= tr - 0.05 else 0.0
        c = toby_at(TM[0], TM[1], ym, "neutral"); toby_idle(t, 0.15, head=(0, nod, 0)); tdress(t)
        cam_face(S, t, c, 8.0, 32, w("mom", 2, "mom"), sp("mom")[1], push=1.0, up=0.2, side=0.8, dz=-1.4)
    shot(w("mom", 2, "mom") - 0.03, m2)

    # ================= ROUND: three jump cuts from the hallway MIRROR (camera = the mirror, frame on the edges)
    TR = (HX + 3.0, -1.5)
    rd = [sp("round")[0], w("and", 1, "round") + 0.08, w("a", 1, "round") - 0.02]

    def rnd(S, t, k):
        hall(t, "back")
        c = toby_at(TR[0], TR[1], 0, ("neutral", "neutral", "determined")[k])
        sway = 6 * math.sin(t * 4.0)
        toby_idle(t, 0.2, head=(0, 0, 0), twist=sway * (k == 0))
        n = tdress(t)
        show(D["mframe"], True)
        hp = c.head_pos()
        bc = body_centre(c)
        z = (bc.z + hp.z) / 2
        C(S, (TR[0] + (0.3, -0.2, 0.0)[k], -9.4, z + (0.2, 0.0, -0.4)[k]), (TR[0], TR[1], z - (0.2, 0.4, 0.6)[k]),
          (24, 25, 26)[k], 0, 0.01, t)
        tp = [w("rounder", 1, "round") + 0.04, w("rounder", 2, "round") + 0.04, w("ball", 1, "round") + 0.04][k]
        feathers_at(t, tp, c, 1.0, k % 2)
    for k in range(3):
        shot(rd[k], lambda S, t, k=k: rnd(S, t, k))

    # ================= REFRAIN 3: four puffs inflate, the 5th = BALL
    p3 = [x + 0.06 for x in r3]
    cuts3 = [sp("refrain3")[0] - 0.08] + r3[1:]

    def rf3(S, t, k):
        if k == 0:
            c, n = pov(S, t, k, p3, HX + 1.0, POVV[4])
            return
        hall(t, "back")
        c = toby_at(TH[0], TH[1], 0, ("neutral", "worried", "neutral", "determined", "neutral")[k])
        toby_idle(t, 0.3)
        n = tdress(t)
        rack(11 if n >= 11 else 10)
        feathers_at(t, p3[k], c, 1.3 if k < 4 else 2.2, k % 2)
        hp = c.head_pos(); bc = body_centre(c)
        bump = 0.1 * math.exp(-max(0, t - p3[k]) * 9) * (t >= p3[k])
        if k == 1:
            C(S, hp + Vector((0.8, -6.6, 0.0)), hp + Vector((0.1, 0, -0.6)), 34, 6, 0.03 + bump, t * 3)
        elif k == 2:
            C(S, bc + Vector((-3.2, -9.0, -2.2)), hp + Vector((0.0, 0, -1.2)), 20, -8, 0.03 + bump, t * 3)
        elif k == 3:
            mom_at(t, MM[0] + 0.6, MM[1], yaw_to(MM[0], MM[1], *TH), face="shocked")
            C(S, (HX + 9.5, -8.6, 7.6), (HX - 1.0, 2.0, 4.2), 24, 4, 0.03 + bump, t * 3)
        else:
            cam(S, t, cuts3[4], sp("refrain3")[1], (TH[0] - 1.0, -9.2, 7.2), (TH[0] - 0.8, -8.6, 6.8), bc + Vector((0, 0, 1.4)), lens=20, shake=0.04 + 1.5 * bump)
    for k in range(5):
        shot(cuts3[k] - 0.02, lambda S, t, k=k: rf3(S, t, k))

    # ================= BUS: Toby the ball waddles to the bus door ... and does not fit
    tfit = w("fit", 1, "bus")

    def b1(S, t):
        busstop(t)
        bus_kids(t, BUS_REST)
        dancer_at(t, BX - 6.0, 4.4, 30)
        u = ramp(t, sp("bus")[0], tfit)
        x = lerp(BX - 7.0, BX - 0.4, u); y = lerp(5.0, 6.4, u)
        c = toby_at(x, y, 70, "determined")
        wob = 9 * math.sin(t * 11)
        c.at(x, y, 70 + 0.3 * wob, tilt=(0, wob))
        c.pose(armL=(10, 0), armR=(10, 0), legL=22 * math.sin(t * 11), legR=-22 * math.sin(t * 11))
        tdress(t)
        cam(S, t, sp("bus")[0], tfit, (BX + 9.0, -9.5, 8.0), (BX + 7.6, -8.4, 7.6), (BX - 3.5, 7.0, 4.6), (BX - 2.0, 7.0, 4.6), lens=24, shake=0.015)
    shot(sp("bus")[0], b1)

    def wedge(t, c):
        """Toby pushed into the door: squashed sideways, bulging around the frame."""
        td = w("door", 1, "bus")
        push = 0.5 + 0.5 * math.sin(clamp((t - tfit) / 0.3) * math.pi / 2)
        jig = 0.06 * math.sin(t * 30) * (1 if t > td else 0.4)
        c.at(DOOR.x, DOOR.y - 3.3 + 0.6 * push, 180, tilt=(20 + 3 * math.sin(t * 9), 0))
        c.pose(armL=(30, 0), armR=(30, 0), head=(0, -14, 0))
        tdress(t)
        hs = c.hip.scale; c.hip.scale = (hs[0] * (0.66 + jig), hs[1] * (1.12 - jig), hs[2] * (1.08 + jig))

    def b2(S, t):
        busstop(t)
        bus_kids(t, BUS_REST)
        dancer_at(t, BX - 6.0, 4.4, 30)
        c = toby_at(DOOR.x, DOOR.y - 2.0, 180, "neutral" if t < w("door", 1, "bus") else "determined")
        wedge(t, c)
        bump = 0.08 * math.exp(-max(0, t - w("door", 1, "bus")) * 8) * (t >= w("door", 1, "bus"))
        cam(S, t, tfit - 0.05, sp("bus")[1], (BX + 3.7, 15.4, 7.6), (BX + 3.2, 15.0, 7.4), (BX - 0.8, 10.0, 6.2), (BX - 0.6, 10.0, 6.4), lens=19, shake=0.02 + bump)
    shot(tfit - 0.05, b2)

    # ================= ROLL: doors close, bus leaves, I roll along the SIDEWALK, Jay facepalms at the window
    tl_, tr_ = w("left", 1, "roll"), w("rolled", 1, "roll")

    def bus_go(t, t0, v0=5.0, a=26.0):
        if t < t0: return BUS_REST.copy()
        d = t - t0
        return BUS_REST + Vector((v0 * d + 0.5 * a * d * d, 0, 0))

    def rl1(S, t):
        busstop(t)
        bl = bus_go(t, tl_ - 0.15)
        D["bus"].location = bl
        bus_doors(1 - clamp((t - sp("roll")[0]) / 0.25))
        bus_kids(t, bl, staring=False)
        dancer_at(t, BX - 6.0, 4.4, 30)
        u = clamp((t - sp("roll")[0]) / 0.35)
        c = toby_at(DOOR.x, lerp(DOOR.y - 1.8, 5.4, eout(u)), 0, "neutral")
        c.pose(armL=(40, 0), armR=(40, 0), head=(0, -4, 0))
        tdress(t, bounce=False)
        k = 0.12 * math.sin(clamp(u) * 9) * (1 - u)
        hs = c.hip.scale; c.hip.scale = (hs[0] * (1 + k), hs[1] * (1 + k), hs[2] * (1 - k))
        cam(S, t, sp("roll")[0], tr_, (BX + 7.0, -10.5, 7.0), (BX + 6.0, -9.5, 6.8), (BX - 1.0, 9.0, 4.4), (BX + 2.5, 9.0, 4.6), lens=23, shake=0.015)
    shot(sp("roll")[0], rl1)

    R_C = 3.0

    def roll_toby(t, t0, x0, v=8.5, y=6.2, face="neutral"):
        c = D["toby"]; c.face(face)
        x = x0 + v * (t - t0)
        th = (x - x0) / R_C
        c.pose(armL=(10, 0), armR=(10, 0), legL=20, legR=20)
        tdress(t, bounce=False)
        R = Matrix.Rotation(th, 3, 'Y')
        c.root.rotation_mode = 'QUATERNION'; c.root.rotation_quaternion = R.to_quaternion()
        ctr = Vector((x, y, R_C))
        c.root.location = ctr - R @ Vector((0, 0, 2.0 + 1.5))
        return c, x

    def rl2(S, t):
        busstop(t)
        D["bus"].location = bus_go(t, tl_ - 0.15)
        dancer_at(t, BX - 6.0, 4.4, 30)
        c, x = roll_toby(t, tr_ - 0.05, BX + 1.0)
        C(S, (x - 1.5, -9.5, 4.6), (x + 1.0, 8.0, 3.6), 26, 0, 0.02, t)
    shot(tr_ - 0.05, rl2)

    def rl3(S, t):
        busstop(t)
        tn = w("not", 1, "roll")
        t0 = tr_ - 0.05
        c, x = roll_toby(t, t0, BX + 1.0)
        bl = Vector((x + 7.5 + 3.0, 13.0, 0.0))
        D["bus"].location = bl; bus_doors(0.0)
        bus_kids(t, bl, staring=False, jay_facepalm=t >= tn + 0.05)
        jy = D["jay"]
        if t < tn + 0.05: jy.face("worried")
        C(S, (x + 2.2, -4.0, 6.2), (x + 2.8, 9.0, 5.4), 30, 0, 0.02, t)
    shot(w("not", 1, "roll") - 0.08, rl3)

    # ================= PARTY (Friday night, Jay's backyard): the heater dies
    tdie = w("died", 1, "party")

    def heater_state(t):
        if t < tdie - 0.3: return 1.0
        if t < tdie: return 0.15 + 0.85 * (0.5 + 0.5 * math.sin(t * 70)) * (1 if int(t * 24) % 3 else 0.2)
        return 0.0

    def heater(t):
        h = heater_state(t)
        set_emit(D["grill_m"], 5.0 * h); D["heat_scale"] = h
        set_mat_col(D["grill_m"], "#FF7A2A" if h > 0.05 else "#4A4F58")
        if tdie < t < tdie + 2.5:
            for i, o in enumerate(D["smoke"]):
                u = ((t - tdie) * 0.9 + i * 0.25) % 1.0
                o.hide_render = False
                o.location = (HEATER[0] + 0.3 * math.sin(i * 2), HEATER[1], 8.0 + 3.0 * u)
                s = 0.3 + 0.6 * u; o.scale = (s, s, s)

    def pa1(S, t):
        yard(t, "yard", "dance", catch=False)
        heater(t)
        dancer_at(t, *YF["dj"], -15)
        c = toby_yard(t, "neutral")
        cam(S, t, sp("party")[0], w("the", 1, "party"), (YX + 1.5, -8.6, 11.5), (YX + 1.0, -7.4, 8.6), (YX, 6.0, 2.5), (YX, 5.0, 3.8), lens=24, shake=0.015)
    shot(sp("party")[0], pa1)

    def pa2(S, t):
        yard(t, "yard", "dance" if t < tdie + 0.15 else "still", catch=False)
        heater(t)
        dancer_at(t, *YF["dj"], -15)
        toby_yard(t)
        cam(S, t, w("the", 1, "party") - 0.03, sp("party")[1], (HEATER[0] - 1.0, HEATER[1] - 8.5, 10.2), (HEATER[0] - 0.8, HEATER[1] - 7.0, 9.6),
            (HEATER[0], HEATER[1], 7.4), lens=30, shake=0.02 + 0.05 * (abs(t - tdie) < 0.15))
    shot(w("the", 1, "party") - 0.03, pa2)

    # ================= FROZE: everybody shivers, frost on Jay's cap; wide: Toby the ball, warm, "except me"
    def cold_base(t, mood="yard_cold"):
        yard(t, mood, "stop", catch=False)
        heater(t)
        dancer_at(t, *YF["dj"], -15, speed=0.5)
        jy = D["jay"]
        show(D["frost"], True); s = clamp((t - w("froze", 1, "froze") + 0.3) / 0.5); D["frost"].scale = (1, 1, max(0.05, s))
        D["steam"]["jay"].at(t, jy, 1.2, 0.0)
        for key, i in (("a", 0), ("b", 2), ("c", 4), ("d", 5)):
            D["steam"][key].at(t, D["crowd"][i], 1.3, i * 0.3)

    def f1(S, t):
        cold_base(t)
        toby_yard(t)
        jy = D["jay"]; jy.at(YF["jay"][0], YF["jay"][1], yaw_to(*YF["jay"], YX - 3.0, -9.0))
        jy.face("shocked" if t < w("froze", 1, "froze") + 0.2 else "cry")
        cam_face(S, t, jy, 7.6, 34, sp("froze")[0], w("nobody", 1, "froze"), push=1.4, up=0.5, side=-0.8, dz=-0.8, shake=0.02)
    shot(sp("froze")[0], f1)

    def f2(S, t):
        cold_base(t)
        toby_yard(t)
        u = ramp(t, w("nobody", 1, "froze"), w("except", 1, "froze"))
        C(S, (YX - 9.5 + 9.0 * u, -6.5, 5.6), (YX - 6.5 + 9.0 * u, 6.0, 3.6), 28, 0, 0.02, t)
    shot(w("nobody", 1, "froze") - 0.03, f2)

    def f3(S, t):
        cold_base(t)
        c = toby_yard(t, "neutral")
        te = w("except", 1, "froze")
        for key, (x, y) in YF.items():
            if key in ("dj",): continue
            f = who(key); f.at(x, y, yaw_to(x, y, *TY))
            f.face("shocked" if t > w("me", 1, "froze") else ("worried", "sad")[sum(map(ord, key)) % 2])
        cam(S, t, te - 0.03, sp("froze")[1], (YX + 0.5, -12.0, 9.0), (YX - 0.2, -9.0, 7.4), (TY[0], TY[1] + 1, 4.0), (TY[0], TY[1] + 1, 4.4), lens=26, shake=0.015)
    shot(w("except", 1, "froze") - 0.03, f3)

    # ================= REFRAIN 4: one coat OFF per PUFF, flying to a friend (n 11 -> 6)
    cuts4 = [sp("refrain4")[0] - 0.03] + r4[1:]

    def rf4(S, t, k):
        yard(t, "yard_cold", "stop")
        heater(t)
        dancer_at(t, *YF["dj"], -15, speed=0.6, coat=t >= D["gives"][11] + 0.33, u=t - D["gives"][11] - 0.33)
        c = toby_at(TY[0], TY[1], 0, "determined")
        n, _, _, uoff = toby_state(t)
        tgt_key = COAT_TO[GIVE_ORDER[k]]
        tx, ty = YF[tgt_key]
        th = toby_state(t)[3]
        fl = math.exp(-max(0.0, th or 0) * 5) if th is not None else 0.0
        side = 1 if tx > TY[0] else -1
        c.at(TY[0], TY[1], max(-40.0, min(40.0, yaw_to(TY[0], TY[1], tx, ty) * 0.5)))
        c.pose(armL=(40 + 80 * fl * (side < 0), 30), armR=(40 + 80 * fl * (side > 0), 30), head=(0, -2, 0))
        tdress(t)
        flights(t)
        hp = c.head_pos(); bc = body_centre(c)
        bump = 0.06 * math.exp(-max(0, t - (r4[k] + 0.06)) * 9)
        if k == 0:
            C(S, bc + Vector((-2.5, -12.0, 2.5)), bc + Vector((1.2, 0, 1.6)), 24, -4, 0.03 + bump, t * 3)
        elif k == 1:
            show(c.headpiv, False); tdress(t, pov=True)
            f = who(tgt_key)
            fd = c.face_dir(); fd.z = 0; fd.normalize()
            C(S, c.head_pos() - fd * 1.2 + Vector((0, 0, 1.0)), f.head_pos() + Vector((0, 0, -1.6)), 22, 6, 0.03 + bump, t * 3)
        elif k == 2:
            C(S, (YX - 0.5, 16.4, 12.6), (TY[0] - 0.5, TY[1], 3.4), 24, 5, 0.03 + bump, t * 3)
        elif k == 3:
            f = who(tgt_key); fx, fy = YF[tgt_key]
            f.at(fx, fy, yaw_to(fx, fy, fx + 4.0, fy - 5.5))
            coats_of(tgt_key).apply(1, t - D["gives"][GIVE_ORDER[k]] - 0.33) if t >= D["gives"][GIVE_ORDER[k]] + 0.33 else None
            fh = f.head_pos(); u3 = ramp(t, cuts4[3], cuts4[4])
            C(S, fh + Vector((4.2 - 0.6 * u3, -5.8 + 0.8 * u3, 0.4)), fh + Vector((0, 0, -1.4)), 30, -5, 0.03 + bump, t * 3)
        else:
            C(S, bc + Vector((0.4, -7.6, -2.0)), bc + Vector((0, 0, 2.2)), 20, 7, 0.03 + bump, t * 3)
    for k in range(5):
        shot(cuts4[k] - 0.02, lambda S, t, k=k: rf4(S, t, k))

    # ================= SHARE: I unzipped (coats fan out), montage of friends zipping up, wide group
    def sh1(S, t):
        yard(t, "yard_cold" if t < t_unz + 0.6 else "yard_warm", "stop" if t < t_unz + 0.6 else "still")
        heater(t)
        dancer_at(t, *YF["dj"], -15, coat=True)
        c = toby_at(TY[0], TY[1], 0, "neutral")
        uz = clamp((t - (t_unz - 0.25)) / 0.25)
        c.pose(armL=(lerp(40, 20, uz), 20), armR=(lerp(70, 30, uz), lerp(-20, 30, uz)), head=(0, 8, 0))
        tdress(t)
        flights(t)
        for j in range(5):
            feathers_at(t, t_unz + 0.12 * j, c, 1.2, j % 2)
        bc = body_centre(c)
        cam(S, t, sp("share")[0], w("eleven", 1, "share"), bc + Vector((0.4, -10.0, 2.6)), bc + Vector((0.3, -8.8, 2.4)), bc + Vector((0, 0, 2.2)), lens=24, shake=0.02)
    shot(sp("share")[0], sh1)

    def sh2(S, t):
        yard(t, "yard_warm", "still")
        heater(t)
        dancer_at(t, *YF["dj"], -15, coat=True)
        toby_yard(t, "happy")
        # friends zip up (hand slides up the front)
        for key in ("t4", "t0", "t7", "t2", "jay", "t3"):
            f = who(key); x, y = YF[key]; f.at(x, y, yaw_to(x, y, YX - 3.0, -8.0))
            ph = ((t * 1.4) + sum(map(ord, key)) % 7 * 0.13) % 1.0
            f.idle(t, 2, 0.3, armR=(lerp(20, 95, ease(ph)), -35), armL=(25, 6), head=(0, 6, 0)); f.face("happy")
            coats_of(key).apply(1)
        u = ramp(t, w("eleven", 1, "share"), w("friends", 1, "share"))
        C(S, (YX - 12.0 + 8.0 * u, -5.5, 6.0), (YX - 8.0 + 8.0 * u, 8.0, 3.8), 26, 0, 0.02, t)
    shot(w("eleven", 1, "share") - 0.03, sh2)

    def sh3(S, t):
        yard(t, "yard_warm", "warm")
        heater(t)
        dancer_at(t, *YF["dj"], -15, coat=True)
        toby_yard(t, "happy")
        cam(S, t, w("friends", 1, "share") - 0.05, sp("share")[1], (YX - 0.5, -16.0, 9.0), (YX - 0.5, -14.0, 11.5), (YX, 4.0, 3.5), (YX, 4.0, 3.0), lens=24, shake=0.015)
    shot(w("friends", 1, "share") - 0.05, sh3)

    # ================= DANCER: the puffiest one ... he never stopped
    tpf = w("puffiest", 1, "dancer")

    def dn_base(t, mode="warm", speed=1.0, look=None):
        yard(t, "yard_warm", mode, look=look)
        heater(t)
        x, y = YF["dj"]
        dancer_at(t, x, y, -15 + 20 * math.sin(t * 0.8), speed=speed, coat=True, u=(t - tpf) if t >= tpf else None)
        toby_yard(t, "happy")
        return D["dj"].c

    def dn1(S, t):
        dj = dn_base(t)
        bc = body_centre(dj)
        cam(S, t, sp("dancer")[0], tpf, bc + Vector((0.6, -11.5, 2.5)), bc + Vector((0.4, -10.0, 2.0)), bc + Vector((0, 0, 1.8)), lens=26, shake=0.015)
    shot(sp("dancer")[0], dn1)

    def dn2(S, t):
        dj = dn_base(t)
        bc = body_centre(dj)
        cam(S, t, tpf - 0.05, w("he", 1, "dancer"), bc + Vector((0.6, -10.0, 1.6)), bc + Vector((0.4, -8.4, 1.4)), bc + Vector((0, 0, 2.4)), lens=26,
            shake=0.02 + 0.06 * (abs(t - tpf) < 0.12), roll=-6)
    shot(tpf - 0.05, dn2)

    def dn3(S, t):
        dj = dn_base(t, "still", speed=1.25, look=YF["dj"])
        x, y = YF["dj"]
        a = math.radians(-30 + 45 * ramp(t, w("he", 1, "dancer"), sp("dancer")[1]))
        r = 15.0
        C(S, (x + r * math.sin(a), y - r * math.cos(a), 7.0), (x - 1.5, y - 2.0, 3.6), 24, 0, 0.02, t)
    shot(w("he", 1, "dancer") - 0.05, dn3)

    # ================= COOL: Jay zips up to the chin ... "cool."
    tz0, tz1 = w("zipped", 1, "cool"), w("up", 1, "cool") + 0.2
    tc_ = w("cool", 1, "cool")

    def jay_zip(t, j):
        uz = ease((t - tz0) / (tz1 - tz0))
        x, y = YF["jay"]
        tt_ = ease((t - tc_ + 0.25) / 0.25)
        j.at(x, y, lerp(yaw_to(x, y, x + 1.5, y - 8.0), yaw_to(x, y, *TY), 0.5 * tt_))
        if t < tc_ - 0.1:
            j.idle(t, 3, 0.25, armR=(lerp(25, 135, uz), -42), armL=(25, -10), head=(0, lerp(14, -4, uz), 0))
        else:
            v = ease((t - tc_ + 0.1) / 0.2)
            j.idle(t, 3, 0.25, armR=(lerp(135, 88, v), lerp(-42, 8, v)), armL=(25, -10), head=(0, -4, 0))
        D["jc"].apply(1, arms_free=True)
        r = D["jc"].L[0]["ring"]; r.location.z += 0.35 * uz; r.scale = (1 - 0.15 * uz, 1 - 0.15 * uz, 1 + 1.2 * uz)
        if t < tc_ - 0.1:
            show(D["zip"], True); D["zip"].location = j.hand("R", 2.15) + j.face_dir() * 0.1
            D["zip"].rotation_euler = (0, 0, j.root.rotation_euler.z)
        j.face("smug" if t < tc_ - 0.05 else "grin")

    def co1(S, t):
        yard(t, "yard_warm", "warm", skip=("jay",))
        heater(t)
        dancer_at(t, *YF["dj"], -15, coat=True)
        toby_yard(t, "neutral")
        j = D["jay"]; jay_zip(t, j)
        cam_face(S, t, j, 7.6, 32, sp("cool")[0], w("said", 1, "cool"), push=1.2, up=0.3, side=0.9, dz=-1.4, shake=0.015)
    shot(sp("cool")[0], co1)

    def co2(S, t):
        yard(t, "yard_warm", "warm", skip=("jay",))
        heater(t)
        dancer_at(t, *YF["dj"], -15, coat=True)
        c = toby_yard(t, "neutral" if t < tc_ + 0.15 else "happy")
        x, y = YF["jay"]
        c.at(TY[0], TY[1], yaw_to(TY[0], TY[1], x, y) * 0.6); toby_idle(t, 0.2); tdress(t)
        j = D["jay"]; jay_zip(t, j)
        mid = (Vector((x, y, 0)) + Vector((TY[0], TY[1], 0))) / 2
        cam(S, t, w("said", 1, "cool") - 0.03, sp("cool")[1], mid + Vector((5.6, -9.6, 5.6)), mid + Vector((5.0, -8.6, 5.2)), mid + Vector((0, 0, 4.0)), lens=28, shake=0.015)
    shot(w("said", 1, "cool") - 0.03, co2)

    # ================= LOOP: Monday at school, everybody in coats; push into the hook framing
    def lp1(S, t):
        school(t, "school2")
        kids_school(t, coats=True)
        dancer_at(t, 399.4, 22.0, -10, z=0.4, coat=True)
        c = toby_at(TS[0], TS[1], -14, "neutral"); toby_idle(t, 0.25); tdress(t, n=1)
        jy = D["jay"]; jy.at(400.4, 12.8, -20); jy.idle(t, 3, 0.6, armL=(20, 6), armR=(30 + 20 * math.sin(t * 3), 14)); jy.face("grin"); D["jc"].apply(1)
        cam(S, t, sp("loop")[0], w("takes", 1, "loop"), (408.0, -1.0, 12.0), (406.0, 0.5, 10.4), (399.0, 18.0, 3.6), (399.6, 18.0, 4.2), lens=24, shake=0.015)
    shot(sp("loop")[0], lp1)

    def lp2(S, t):
        tau = t - S.total          # ends exactly where the hook starts (tau -> 0)
        hook_wide(S, t, tau, loop=True)
    shot(w("takes", 1, "loop") - 0.05, lp2)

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
