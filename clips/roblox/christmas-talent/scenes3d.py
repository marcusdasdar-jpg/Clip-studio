"""Christmas talent – 3D scenes (Agent 2, Animator). Shot list with times: ANIMATOR.md.

World layout (studs, +z up). Every set sits at its own x, cameras mostly look +y.
  SQ  Town square        x = 0    THE TREE at (0, 40) (tiers z 2..28, star at z 29.4 with a brown paper bag on it),
                                  wooden stage x -9..9 / y 18..26 (top z 1.6) in front of the tree, banner on two poles,
                                  bell post (-8.9, 16.6), sign (10.6, 17.4), picket fence + tin can (9.6, 15.4), wreath on the left
                                  banner pole, hook snowman (-3.6, 14.2). Shops all round (lit windows), light strings over the
                                  square, lamps, pines. Ladder on the tree, fire truck stuck in a drift (21, 31.5), lever podium.
                                  Day = rehearsal (talents, refrain 2), night = tree lighting (refrains 4 + 5, finale, loop).
  ST  Toby's street      x = 200  Toby's house + porch (front y = 2), fence y = 12.4 (mitten / bucket on posts), mailbox with
                                  flag, birdhouse, street sign, sidewalk y 13..15, road, houses opposite. Day.
  LR  Living room        x = 400  couch under the back window (the Dancer dances in the snow outside), Grandma's armchair,
                                  wide doorway (x 402.6..411.6) to a hall.
  BY  Backyard           x = 600  back porch + lamp, snowman (600, 8.6), fence y = 17, neighbour's porch (Dancer). Dusk.
                                  Also the flashback yard ("since you were two", warm sepia + vignette in the compositor).
Fixed cast (cast.py): Toby ("I"), Jay, Dancer (ALWAYS dancing somewhere). Mom (christmas-lights look), Grandma
(wishbone-grandma look), toddler Toby (Toby() at 0.58), 12 townies, 3 dogs = this clip's extras.
SNOWBALLS: every SPLAT = one throw (POV hands: both visible, or a clear white trail), a white burst + a white
splat MARK that stays on the target. Nothing ever hits a face; Jay's cap is the only thing knocked off a person.
"""
from blox import *
from cast import Toby, Jay, Dancer, Townie, dance
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion

D = {}
GREEN, GREEN_D, MUSTARD, SKIN = "#2F7A47", "#24613A", "#E0A526", "#F5CDA6"
SNOW = "#EEF3FA"
WOOD, WOOD2 = "#B5793F", "#D3A46C"
GOLD = "#FFC83A"
STZ = 1.6                                   # stage top
TREE = Vector((0.0, 40.0, 0.0))
TIERS = ((2.0, 9.6), (6.2, 8.2), (10.4, 6.8), (14.6, 5.4), (18.8, 4.0), (23.0, 2.6))   # (base z, base radius), height 7.2
TH = 7.2
STAR = Vector((0.0, 40.0, 30.6))
SX, RX, BX = 200.0, 400.0, 600.0
GCH = (-5.6, 22.6)          # Grandma's armchair on the stage
JAYP = (5.6, 22.4)          # Jay at the mic
MICP = (5.6, 20.95)
DJS = (0.0, 23.4)           # Dancer on the stage, between Grandma and Jay
SM1 = (-5.0, 14.0)          # hook snowman
BELLP = (-8.9, 16.6)        # bell post (bell hangs at x + 0.85)
CANP = (9.6, 15.4)          # fence post with the tin can
SIGNP = (10.8, 17.6)        # sign post
WRP = Vector((-6.2, 17.62, 0.95))  # wreath on the front of the stage (left)
AISLE = (0.0, 13.8)
GN = (-3.6, 13.8)          # Grandma's folding chair in the front row at night         # Toby's spot at the rehearsal
SWP = (6.4, 15.4)          # lever podium
TRUCK = (21.0, 31.6)
LAD0, LAD1 = Vector((7.6, 29.4, 0.0)), Vector((4.3, 35.0, 11.8))


# =============================================================================== small helpers
def bake(o, M=None):
    M = M if M is not None else Matrix.Identity(4)
    o.data.transform(M @ o.matrix_basis); o.matrix_basis = Matrix.Identity(4)
    return o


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


def gable(xc, yc, w, d, z0, rh, m, name="roof"):
    hw, hd = w / 2, d / 2
    v = [(xc - hw, yc - hd, z0), (xc + hw, yc - hd, z0), (xc + hw, yc + hd, z0), (xc - hw, yc + hd, z0),
         (xc - hw, yc, z0 + rh), (xc + hw, yc, z0 + rh)]
    f = [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
    return mesh_obj(v, f, m, name)


def roof_caps(xc, yc, w, d, z0, rh, m, th=0.4):
    hd = d / 2
    L = math.hypot(hd, rh); a = math.atan2(rh, hd)
    out = []
    for sg in (-1, 1):
        n = Vector((0, sg * math.sin(a), math.cos(a)))
        c = Vector((xc, yc + sg * hd / 2, z0 + rh / 2)) + n * (th / 2)
        out.append(box((w + 0.3, L + 0.3, th), c, m, 0.18, rot=(-sg * a, 0, 0)))
    return out


def wall_holes(y, x0, x1, h, holes, cin, cout, inward=-1, name="wall"):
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
    D["skym"] = (ins[0], ins[1])


def compositor():
    """Bloom (bulbs + star glow) and a warm sepia + vignette for the flashback. Factors are set per frame."""
    D["cmp"] = None
    try:
        sc = bpy.context.scene
        ng = bpy.data.node_groups.new("comp", "CompositorNodeTree")
        sc.compositing_node_group = ng
        N = ng.nodes; L = ng.links
        rl = N.new("CompositorNodeRLayers"); gl = N.new("CompositorNodeGlare"); out = N.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        gl.inputs["Type"].default_value = "Bloom"
        gl.inputs["Threshold"].default_value = 1.0
        gl.inputs["Strength"].default_value = 0.7
        gl.inputs["Size"].default_value = 0.6
        hs = N.new("CompositorNodeHueSat")
        def mixn(blend):
            m = N.new("ShaderNodeMix"); m.data_type = 'RGBA'; m.blend_type = blend
            ins = [i for i in m.inputs if i.type == 'RGBA']; o = [x for x in m.outputs if x.type == 'RGBA'][0]
            return m, ins, o
        m1, i1, o1 = mixn('MULTIPLY')
        i1[1].default_value = (*srgb("#FFD8A0"), 1)
        el = N.new("CompositorNodeEllipseMask")
        el.inputs["Value"].default_value = 1.0
        try: el.inputs["Size"].default_value = (0.95, 0.72)
        except Exception: pass
        bl = N.new("CompositorNodeBlur")
        try: bl.inputs["Size"].default_value = (120, 120)
        except Exception: pass
        m2, i2, o2 = mixn('MULTIPLY')
        L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], hs.inputs["Image"])
        L.new(hs.outputs["Image"], i1[0]); L.new(o1, i2[0])
        L.new(el.outputs["Mask"], bl.inputs["Image"]); L.new(bl.outputs["Image"], i2[1])
        L.new(o2, out.inputs[0])
        sc.render.use_compositing = True
        D["cmp"] = dict(gl=gl, hs=hs, m1=m1, m2=m2)
    except Exception as e:
        print("[christmas-talent] compositor:", e)


def set_comp(bloom, sepia):
    c = D.get("cmp")
    if not c: return
    c["gl"].inputs["Strength"].default_value = bloom
    c["hs"].inputs["Saturation"].default_value = 1.0 - 0.72 * sepia
    c["m1"].inputs[0].default_value = 0.85 * sepia
    c["m2"].inputs[0].default_value = 0.75 * sepia


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy)); return l


def C(S, p, g, lens=30, roll=0.0, shake=0.0, t=0.0):
    p = Vector(p)
    if D.get("inroom"):
        p.x = clamp(p.x, RX - 11.6, RX + 11.6); p.y = clamp(p.y, -5.8, 9.4); p.z = clamp(p.z, 0.6, 9.5)
    S.cam(p, Vector(g), lens, roll=roll, shake=shake, t=t)
    D["tgt"] = Vector(g)


def cam(S, t, t0, t1, p0, p1, g0, g1=None, lens=30, lens1=None, shake=0.0, roll=0.0, roll1=None):
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = 0.5 * u + 0.5 * ease(u)
    p = Vector(p0).lerp(Vector(p1), u); g = Vector(g0).lerp(Vector(g0 if g1 is None else g1), u)
    C(S, p, g, lerp(lens, lens1 or lens, u), lerp(roll, roll if roll1 is None else roll1, u), shake, t)


def cam_face(S, t, c, dist, lens=42, t0=0.0, t1=1.0, push=0.0, up=0.15, side=0.0, dz=-0.3, shake=0.015, roll=0.0):
    hp = c.head_pos(); fd = c.face_dir(); fd.z = 0; fd.normalize()
    sv = fd.cross(Vector((0, 0, 1)))
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = 0.5 * u + 0.5 * ease(u)
    d = dist - push * u
    C(S, hp + fd * d + Vector((0, 0, up)) + sv * side, hp + Vector((0, 0, dz)) + sv * side * 0.35, lens, roll, shake, t)


def bump(t, t0, k=9.0, a=0.06):
    return a * math.exp(-max(0.0, t - t0) * k) * (t >= t0)


def yaw_to(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))


def aim_arm(c, side, P):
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


def screen_pt(S, nx, ny, depth):
    """World point at normalised screen position (nx, ny in -1..1, ny up) at `depth` in front of the camera."""
    lens = S.camera.data.lens
    hh = 18.0 / lens; hw = hh * 1080 / 1920
    return S.camera.matrix_basis @ Vector((nx * hw * depth, ny * hh * depth, -depth))


def look_at_high(campos, target, frac=0.17):
    """Aim point that puts `target` in the upper middle of the frame (captions sit at the lower middle)."""
    d = (Vector(target) - Vector(campos)).length
    return Vector(target) - Vector((0, 0, frac * d))


# =============================================================================== emissive groups
def gm(group, hexcol, emit=4.0, rough=0.3):
    key = (group, hexcol, emit)
    m = D["gm"].get(key)
    if m is None:
        m = uniq(hexcol, rough, max(emit, 0.01))
        D["grp"].setdefault(group, []).append((m, emit)); D["gm"][key] = m
    return m


def glight(group, l):
    D["glt"].setdefault(group, []).append((l, l.data.energy)); return l


def power(group, k):
    for m, e in D["grp"].get(group, ()): set_emit(m, e * k)
    for l, e in D["glt"].get(group, ()): l.data.energy = e * k


def _ico():
    if "ico" not in D:
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        D["ico"] = ([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return D["ico"]


def blobs(items, mats, name, wires=(), wire_r=0.03, wire_col="#1E3A24", center=True):
    """One object of ico-spheres: items [(centre, material index, (rx, ry, rz))] + optional wires [polyline]."""
    IV, IF = _ico()
    verts, faces, fm = [], [], []
    for (c, mi, rr) in items:
        b = len(verts)
        verts += [(c[0] + v.x * rr[0], c[1] + v.y * rr[1], c[2] + v.z * rr[2]) for v in IV]
        faces += [[b + i for i in f] for f in IF]; fm += [mi] * len(IF)
    wi = len(mats)
    for line in wires:
        for p0, p1 in zip(line, line[1:]):
            p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
            if d.length < 1e-5: continue
            d.normalize(); u = d.cross(Vector((0, 0, 1)))
            if u.length < 1e-3: u = d.cross(Vector((1, 0, 0)))
            u.normalize(); v = d.cross(u)
            b = len(verts)
            for p in (p0, p1):
                for (a, c_) in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                    q = p + (u * a + v * c_) * wire_r; verts.append((q.x, q.y, q.z))
            for i in range(4):
                j = (i + 1) % 4
                faces.append([b + i, b + j, b + 4 + j, b + 4 + i]); fm.append(wi)
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for m in mats: me.materials.append(mat(m) if isinstance(m, str) else m)
    me.materials.append(mat(wire_col, 0.6))
    me.polygons.foreach_set("material_index", fm)
    me.polygons.foreach_set("use_smooth", [True] * len(faces)); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if verts and center:
        lo = Vector([min(v[i] for v in verts) for i in range(3)]); hi = Vector([max(v[i] for v in verts) for i in range(3)])
        cc = (lo + hi) / 2; me.transform(Matrix.Translation(-cc)); o.location = cc
    return o


def along(pts, step, sag=0.0, sub=10):
    pts = [Vector(p) for p in pts]
    dense = []
    for a, b in zip(pts, pts[1:]):
        n = max(2, int(sub * max(1.0, (b - a).length / 4)))
        for i in range(n):
            u = i / n; q = a.lerp(b, u); q.z -= sag * math.sin(math.pi * u); dense.append(q)
    dense.append(pts[-1].copy())
    out = []; nxt = step * 0.5; acc = 0.0
    for q0, q1 in zip(dense, dense[1:]):
        L = (q1 - q0).length
        while L > 0 and nxt <= acc + L:
            out.append(q0.lerp(q1, (nxt - acc) / L)); nxt += step
        acc += L
    return dense, out


def string(lines, group, cols, step=0.9, sag=0.0, r=0.17, emit=3.0, name="str"):
    mats = [gm(group, c, emit) for c in cols]
    items, wires, k = [], [], 0
    for pts in lines:
        dense, bp = along(pts, step, sag)
        for p in bp:
            items.append((p - Vector((0, 0, 0.14)), k % len(cols), (r, r, r * 1.35))); k += 1
        wires.append(dense)
    return blobs(items, mats, name, wires)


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


# =============================================================================== snow FX
class Spray:
    """Snow chunks of a splat (white / pale blue)."""

    def __init__(self, n=14, seed=4, name="spray"):
        rs = random.Random(seed)
        self.bits = []
        for i in range(n):
            o = box((1, 1, 1), (0, 0, -80), "#FFFFFF" if i % 2 else "#DCE6FA", 0.25, name=name)
            self.bits.append((o, Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-0.3, 1))), rs.uniform(0, 6.28),
                              rs.uniform(0.6, 1.25), rs.uniform(0.85, 1.2)))
        self.hide()

    def hide(self):
        for o, *_ in self.bits: o.hide_render = True

    def at(self, t, t0, origin, vel, spread=2.0, g=9.0, life=0.5, size=0.22, n=None):
        u = t - t0
        for i, (o, r, ph, sz, sp) in enumerate(self.bits):
            if n is not None and i >= n: o.hide_render = True; continue
            uu = u * sp
            if uu < 0 or uu > life: o.hide_render = True; continue
            o.hide_render = False
            v = Vector(vel) + r * spread
            o.location = Vector(origin) + v * uu + Vector((0, 0, -0.5 * g * uu * uu))
            s = size * sz * (1 - 0.4 * uu / life)
            o.scale = (s, s * 0.85, s * 0.7)
            o.rotation_euler = (ph + uu * 7, ph * 2 + uu * 5, uu * 3)


class Flakes:
    def __init__(self, n=110, size=(30, 22, 18), seed=3, name="flakes"):
        rs = random.Random(seed)
        w, d, h = size; self.h = h
        self.root = empty((0, 0, -80), name=name)
        m = uniq("#FFFFFF", 0.5, emit=0.5); D["flake_m"] = m
        items = []
        for i in range(n):
            x, y, z = rs.uniform(-w / 2, w / 2), rs.uniform(-d / 2, d / 2), rs.uniform(0, h)
            s = rs.uniform(0.07, 0.13)
            for k in (0, 1):
                items.append(((x, y, z + k * h), 0, (s, s, s)))
        self.mesh = blobs(items, [m], name + "_mesh", center=False); self.mesh.parent = self.root
        self.on(False)

    def on(self, v):
        self.mesh.hide_render = not v

    def at(self, t, center, speed=1.2):
        self.on(True)
        self.root.location = Vector(center) - Vector((0, 0, (t * speed) % self.h))
        self.root.rotation_euler = (0, 0, 0.2 * math.sin(t * 0.6))


# =============================================================================== build
def build(S):
    """Build with the per-operator view-layer refresh switched off (it made bpy.ops O(n): 90 s -> a few s)."""
    from bpy.ops import _BPyOpsSubModOp as _Op
    old = _Op.__dict__["_view_layer_update"]
    _Op._view_layer_update = staticmethod(lambda ctx: None)
    try:
        _build(S)
    finally:
        _Op._view_layer_update = old
        bpy.context.view_layer.update()


def _build(S):
    global D
    D = S.data
    D.update(lights={}, grp={}, gm={}, glt={}, marks=[])
    sun, area = lighting("day")
    area.data.energy = 0.0
    D["sun"] = sun
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    world_sky()
    bpy.context.scene.camera.data.clip_start = 0.05
    D["snow_m"] = mat(SNOW, 0.6)
    D["win_m"] = gm("win", "#FFE3A0", 2.0)
    D["T"] = times(S)
    floor((1500, 600), (300, 20, 0.0), "#E9F0F9")
    build_square(); build_tree(); build_stage(); build_street(); build_room(); build_yard()
    build_cast(); build_props(); build_pov(); build_marks()
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    D["flakes"] = Flakes(120, (30, 22, 18))
    compositor()
    D["shots"] = make_shots(S)
    n = len(bpy.data.objects)
    print(f"[christmas-talent] objects: {n}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}  shots: {len(D['shots'])}", flush=True)


def times(S):
    W = S.wt

    def words(b): return [x["s"] for x in next(sc for sc in S.scenes if sc["beat"] == b)["words"]]
    T = {f"r{i}": words(f"refrain{i}") for i in range(1, 6)}
    T.update(
        talent0=W("talent", 1, "hook"), mine0=W("mine", 1, "hook"), snowballs=W("snowballs", 1, "hook"),
        not1=W("not", 1, "mom1"), friday=W("friday", 1, "show"), lighting=W("lighting", 1, "show"),
        knits=W("knits", 1, "talents"), one=W("one", 1, "talents"), minute=W("minute", 1, "talents"),
        jay=W("jay", 1, "talents"), dancing=W("dancing", 1, "talents"), never=W("never", 1, "talents"),
        can=W("can", 1, "hits"), bell=W("bell", 1, "hits"), jay2=W("jay", 1, "hits"), song=W("song", 1, "hits"),
        he=W("he", 1, "hits"), higher=W("higher", 1, "hits"),
        couch=W("couch", 1, "tries"), sang=W("sang", 1, "tries"), every=W("every", 1, "tries"), howled=W("howled", 1, "tries"),
        not2=W("not", 1, "mom2"),
        friday2=W("friday", 1, "tree"), lit=W("lit", 1, "tree"), star1=W("star", 1, "tree"), bag=W("bag", 1, "tree"),
        ladder=W("ladder", 1, "three"), short=W("short", 1, "three"), fire=W("fire", 1, "three"), stuck=W("stuck", 1, "three"),
        grandma3=W("grandma", 1, "three"), faster=W("faster", 1, "three"),
        star2=W("star", 1, "star"), lit2=W("lit", 1, "star"), everybody2=W("everybody", 1, "star"), cheered=W("cheered", 1, "star"),
        thats=W("that's", 1, "grandma"), aim=W("aim", 1, "grandma"), youve=W("you've", 1, "grandma"), since=W("since", 1, "grandma"),
        two=W("two", 1, "grandma"),
        okay=W("okay", 1, "mom3"), thats2=W("that's", 1, "mom3"), talent3=W("talent", 1, "mom3"),
        talentL=W("talent", 1, "loop"), mineL=W("mine", 1, "loop"), aimL=W("aim", 1, "loop"))
    T["starpop"] = T["r4"][4] + 0.1
    return T


# ------------------------------------------------------------------------------- generic buildings
def building(P, Wn, xc, yc, w, d, h, wall, roof, yaw, door="#6B3A2A", floors=2, wreath=False):
    """Shop/house with its front at (xc, yc) facing -y rotated by yaw (0: faces -y, 180: +y, 90: +x, -90: -x)."""
    M = Matrix.Translation((xc, yc, 0)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
    loc, win = [], []
    loc.append(box((w, d, h), (0, d / 2, h / 2), wall, 0.05))
    loc.append(gable(0, d / 2, w + 1.0, d + 1.4, h - 0.3, 3.0, roof))
    loc += roof_caps(0, d / 2, w + 1.0, d + 1.4, h - 0.3, 3.0, D["snow_m"])
    loc.append(box((2.0, 0.3, 3.6), (0, -0.08, 1.8), door, 0.05))
    ncol = max(2, int(w // 4.2))
    xs = [(-w / 2 + (i + 0.5) * w / ncol) for i in range(ncol)]
    for f in range(floors):
        z = 2.4 + f * 3.4 if f else 2.6
        for x in xs:
            if f == 0 and abs(x) < 1.6: continue
            win.append(box((1.7, 0.22, 1.7), (x, -0.06, z + 0.4), D["win_m"], 0.03))
            loc.append(box((2.1, 0.36, 0.22), (x, -0.1, z - 0.55), "#FFFFFF", 0.02))
    loc.append(box((w + 0.2, 0.5, 0.35), (0, -0.05, h - 0.2), "#FFFFFF", 0.03))
    if wreath:
        loc.append(torus(0.55, 0.18, (0, -0.3, 4.4), "#2F6B45", rot=(math.pi / 2, 0, 0)))
    for o in loc + win: bake(o, M)
    P.extend(loc); Wn.extend(win)


def pines(spots, name):
    T, Cp = [], []
    for (x, y, s) in spots:
        T.append(cyl(0.45 * s, 2.0 * s, (x, y, 1.0 * s), "#6B4A2E", 10, 0.0))
        for (r, z) in ((2.6, 3.0), (2.0, 5.0), (1.3, 6.8)):
            T.append(cone(r * s, 0.0, 2.6 * s, (x, y, z * s), "#2F6B45", 12))
            Cp.append(cone(r * s * 0.62, 0.0, 1.3 * s, (x, y, (z + 0.75) * s), D["snow_m"], 12))
    join(T + Cp, name)


def lamp_post(L, B, x, y, group, sg=1):
    L += [cyl(0.2, 9.0, (x, y, 4.5), "#2E3440", 8, 0.0), box((0.25, 1.6, 0.25), (x, y + sg * 0.7, 8.9), "#2E3440", 0.03),
          box((1.0, 1.0, 0.45), (x, y + sg * 1.4, 8.8), "#2E3440", 0.06)]
    B.append(box((0.8, 0.8, 0.12), (x, y + sg * 1.4, 8.55), gm(group, "#FFE2B0", 3.0), 0.02))
    glight(group, point_light((x, y + sg * 1.4, 8.0), "#FFC98A", 700, 0.8))


# ------------------------------------------------------------------------------- SQ: town square
def build_square():
    # plaza (trampled snow) + paths
    bx(-26, 26, -20, 58, 0, 0.04, "#DDE5F0", name="plaza")
    P, Wn = [], []
    cols = (("#F28B82", "#7A3B3B"), ("#8EC5FF", "#2F4A7A"), ("#FFE08A", "#A0522D"), ("#B7E4A0", "#3E6B3A"),
            ("#D7B5FF", "#5A3A7A"), ("#FFC48A", "#8A4A2A"), ("#9EE6E0", "#2F6A6A"))
    k = 0
    for y in (-14, -1, 12, 25, 38, 51):                       # left row (faces +x) / right row (faces -x)
        a = cols[k % 7]; b = cols[(k + 3) % 7]; k += 1
        building(P, Wn, -28.0, y, 12.0, 9.0, 9.0 + (k % 2) * 3.4, a[0], a[1], 90, floors=2 + k % 2, wreath=k % 2 == 0)
        building(P, Wn, 28.0, y + 6, 12.0, 9.0, 9.0 + ((k + 1) % 2) * 3.4, b[0], b[1], -90, floors=2 + (k + 1) % 2, wreath=k % 2 == 1)
    for x in (-36, -22, -8, 8, 22, 36):                        # back row behind the tree (faces -y)
        a = cols[k % 7]; k += 1
        building(P, Wn, x, 62.0, 13.0, 9.0, 10.0 + (k % 3) * 2.0, a[0], a[1], 0, floors=2 + k % 2)
    for x in (-30, -16, -2, 12, 26):                           # front row behind the crowd (faces +y)
        a = cols[k % 7]; k += 1
        building(P, Wn, x, -24.0, 13.0, 9.0, 10.0 + (k % 3) * 1.6, a[0], a[1], 180, floors=2 + k % 2, wreath=True)
    join(P, "shops"); join(Wn, "shop_wins")
    pines([(-22, 44, 1.4), (22, 46, 1.5), (-44, 40, 1.6), (44, 30, 1.6), (-46, 10, 1.4), (46, -6, 1.5), (-18, 58, 1.2),
           (18, 58, 1.3), (-40, -20, 1.4), (40, -22, 1.5)], "sq_pines")
    # distant hills (fill the low sky)
    H = [ball(60, (x, 140, -20), "#DCE6F2", sx=1.4, sy=0.5, sz=0.6) for x in (-90, 0, 90)]
    H += [ball(60, (x, -110, -22), "#DCE6F2", sx=1.4, sy=0.5, sz=0.6) for x in (-70, 60)]
    join(H, "hills")
    # lamps
    L, B = [], []
    for (x, y, sg) in ((-15.0, 2.0, 1), (15.0, 2.0, 1), (-15.5, 27.0, -1), (15.5, 27.0, -1)):
        lamp_post(L, B, x, y, "lamps", sg)
    join(L, "sq_lamp_posts"); join(B, "sq_lamp_bulbs")
    # light strings over the square (zig-zag between the side rows)
    lines = [[(-22.5, y, 11.5), (22.5, y + 4, 11.5)] for y in (-6, 4, 14)]
    lines += [[(-22.5, 0, 11.5), (-8.6, 25.6, 10.6)], [(22.5, 0, 11.5), (8.6, 25.6, 10.6)]]
    string(lines, "str", ("#FFD9A0", "#FF4A3A", "#FFE8C0", "#22D45A", "#FFB81F", "#2F7BFF"), step=1.0, sag=1.6, name="sq_strings")
    # fills
    addlight("sqd", area_light((0, -10, 40), (0, 20, 0), 14000, 70, "#EAF2FF"))
    addlight("sqn", area_light((0, -8, 34), (0, 18, 0), 15000, 70, "#8FA6E8"))
    addlight("sqn", area_light((-10, 60, 30), (0, 14, 0), 9000, 60, "#6F8BE0"))
    addlight("sqn", area_light((0, 10, 16), (0, 30, 6), 5000, 30, "#FFC890"))
    D["sq_snowman"] = snowman("sm1", SM1, 1.0, yaw=8)
    # chairs (rehearsal), shown from the show beat on
    CH = []
    for y in (8.0, 11.2):
        for x in (-8.6, -5.6, -2.6, 2.6, 5.6, 8.6):
            CH += folding_chair_parts(x, y, 180)
    D["chairs"] = join(CH, "chairs")
    D["gchair"] = join(folding_chair_parts(0, 0, 0, "#3B82F6"), "gchair")


def folding_chair_parts(x, y, yaw, col="#C8323A"):
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
    p = [box((1.9, 1.7, 0.2), (0, 0, 1.75), col, 0.05), box((1.9, 0.2, 1.8), (0, 0.85, 2.75), col, 0.05)]
    for sx in (-0.8, 0.8):
        for sy in (-0.7, 0.75):
            p.append(box((0.14, 0.14, 1.7), (sx, sy, 0.85), "#3A3A44", 0.0))
    for o in p: bake(o, M)
    return p


def snowman(name, xy, s=1.0, yaw=0, hat_col="#1E1E22"):
    """Snowman with removable pieces (all children of the root; root never rotates in z for flight maths)."""
    root = empty((xy[0], xy[1], 0), name=name)
    sm = D["snow_m"]
    body = [ball(1.6 * s, (0, 0, 1.3 * s), sm, sz=0.85), ball(1.15 * s, (0, 0, 3.3 * s), sm), ball(0.85 * s, (0, 0, 4.85 * s), sm)]
    eyes = [ball(0.12 * s, (x * s, -0.76 * s, 5.08 * s), "#1E1E22") for x in (-0.28, 0.28)]
    mouth = [ball(0.07 * s, (math.sin(a) * 0.36 * s, -0.8 * s, (4.62 - 0.1 * math.cos(a)) * s), "#1E1E22") for a in (-0.9, -0.45, 0, 0.45, 0.9)]
    nose = cone(0.13 * s, 0.0, 0.8 * s, (0, -1.15 * s, 4.88 * s), "#F08A24", 12, rot=(math.pi / 2, 0, 0))
    b = join(body + eyes + mouth + [nose], name + "_body"); b.parent = root
    hat = empty((0, 0, 5.55 * s), root, name + "_hat")
    cyl(0.55 * s, 0.95 * s, (0, 0, 0.55 * s), hat_col, 20, 0.02, parent=hat)
    cyl(0.85 * s, 0.1 * s, (0, 0, 0.06 * s), hat_col, 24, 0.02, parent=hat)
    cyl(0.565 * s, 0.22 * s, (0, 0, 0.24 * s), "#D8262A", 20, 0.0, parent=hat)
    btn = []
    for i, z in enumerate((3.85, 3.3, 2.75)):
        yy = -math.sqrt(max(0.0, 1.15 ** 2 - (z - 3.3) ** 2)) * s - 0.04
        o = empty((0, yy, z * s), root, f"{name}_btn{i}")
        ball(0.15 * s, (0, 0, 0), "#1E1E22", sy=0.6, parent=o); btn.append(o)
    arms = []
    for sx in (-1, 1):
        o = empty((sx * 1.0 * s, 0, 3.55 * s), root, f"{name}_arm")
        a = cyl(0.07 * s, 2.0 * s, (sx * 0.9 * s, 0, 0.35 * s), "#6B4A2E", 6, 0.0, rot=(0, sx * math.radians(65), 0), parent=o)
        cyl(0.05 * s, 0.6 * s, (sx * 1.55 * s, 0, 0.95 * s), "#6B4A2E", 6, 0.0, rot=(0, sx * math.radians(25), 0), parent=o)
        arms.append(o)
    root.rotation_euler = (0, 0, math.radians(yaw))
    return dict(root=root, hat=hat, btn=btn, arms=arms, s=s,
                base={o.name: (o.location.copy(), o.rotation_euler.copy()) for o in [hat] + btn + arms})


# ------------------------------------------------------------------------------- the tree (+ star, bag, bells, ladder, truck)
def tree_r(z):
    r = 0.0
    for zb, rb in TIERS:
        if zb <= z <= zb + TH: r = max(r, rb * (1 - (z - zb) / TH))
    return r


def tree_front_y(x, z, off=0.3):
    r = tree_r(z) + off
    return TREE.y - math.sqrt(max(0.1, r * r - x * x))


def build_tree():
    X, Y = TREE.x, TREE.y
    P = [cyl(1.3, 3.0, (X, Y, 1.5), "#5A3A22", 12, 0.0)]
    for zb, rb in TIERS:
        P.append(cone(rb, 0.0, TH, (X, Y, zb + TH / 2), "#2A6A40", 24))
        P.append(cone(rb * 0.55, 0.0, TH * 0.42, (X, Y, zb + TH * 0.62), D["snow_m"], 20))
    P.append(cyl(4.0, 0.6, (X, Y, 0.3), "#C8323A", 24, 0.05))
    join(P, "bigtree")
    # bulbs on a spiral (power group "tree") + ornaments
    rs = random.Random(11)
    items, orn = [], []
    N = 170
    for k in range(N):
        u = k / N
        z = 2.4 + u * 25.0
        a = u * 2 * math.pi * 7.5 + rs.uniform(-0.15, 0.15)
        r = tree_r(z) + 0.12
        items.append(((X + math.cos(a) * r, Y + math.sin(a) * r, z), k % 5, (0.2, 0.2, 0.27)))
    for k in range(46):
        z = rs.uniform(3.0, 24.0); a = rs.uniform(0, 6.28); r = tree_r(z) + 0.2
        orn.append(((X + math.cos(a) * r, Y + math.sin(a) * r, z - 0.3), k % 3, (0.36, 0.36, 0.36)))
    mats = [gm("tree", c, 3.6) for c in ("#FFD9A0", "#FFE8C0", "#FF5A3A", "#FFB81F", "#FFF4E0")]
    blobs(items, mats, "tree_bulbs")
    blobs(orn, [mat("#D8262A", 0.25), mat(GOLD, 0.25, metal=0.4), mat("#2F7BFF", 0.25)], "tree_orn")
    for (x, y, z) in ((0, 30, 6), (-7, 36, 10), (7, 36, 10), (0, 34, 18)):
        glight("tree", point_light((x, y, z), "#FFB060", 900, 3.0))
    # star + halo + light
    sp = empty(STAR, name="star_piv")
    D["star"] = star_mesh(1.75, 0.75, 0.5, gm("star", "#FFC83A", 9.0), "star"); D["star"].parent = sp
    D["star"].location = (0, 0, 0)
    hp = empty((0, -0.6, 0), sp, "halo_piv")
    rays = []
    hm = gm("halo", "#FFE9A0", 6.0)
    for i in range(14):
        a = i * 2 * math.pi / 14
        Lr = 2.6 if i % 2 else 3.8
        o = box((0.16, 0.06, Lr), (math.cos(a) * (2.3 + Lr / 2), 0, math.sin(a) * (2.3 + Lr / 2)), hm, 0.0, rot=(0, -a + math.pi / 2, 0))
        rays.append(o)
    rays.append(torus(2.25, 0.08, (0, 0, 0), hm, rot=(math.pi / 2, 0, 0)))
    h = join(rays, "halo"); h.parent = hp
    D["halo"] = hp
    glight("starl", point_light(STAR + Vector((0, -3, 0)), "#FFD27A", 6000, 1.5))
    glight("starl", area_light(STAR + Vector((0, -16, -6)), (0, 22, 6), 4000, 10, "#FFD8A0"))
    # the bag (pivot at the star's top-right corner -> tips to the right, slides off on the 5th hit)
    bp = empty(STAR + Vector((1.1, 0, 1.9)), name="bag_piv")
    bp.rotation_mode = 'XYZ'
    bm_ = gm("bagglow", "#86694A", 0.5, rough=0.75)
    bm_.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.62
    bag = [ball(1.0, (-1.1, 0, -2.5), bm_, sx=2.35, sy=1.3, sz=1.95),
           cone(0.55, 1.15, 0.8, (-1.1, 0, -4.55), bm_, 20),
           torus(0.55, 0.09, (-1.1, 0, -4.85), "#5A4630", seg=20, mseg=6)]
    b = join(bag, "bag"); b.parent = bp
    tg = empty((-0.8, -0.45, -4.85), bp, "tag_piv")
    cyl(0.025, 1.2, (0, 0, -0.6), "#F2F2F2", 6, 0.0, parent=tg)
    box((0.5, 0.06, 0.75), (0, 0, -1.5), "#FFFFFF", 0.03, parent=tg)
    D["bag"] = bp; D["tag"] = tg; D["bag_mesh"] = b
    D["bag_base"] = bp.location.copy()
    glight("bagglow", point_light(STAR + Vector((0, -1.6, -0.2)), "#FFC870", 160, 1.0))
    # five gold bells for the finale (each its own glow group gb0..gb4)
    D["gbells"] = []
    for k, (x, z) in enumerate(((-4.4, 6.6), (-2.2, 8.0), (0.0, 8.8), (2.2, 8.0), (4.4, 6.6))):
        y = tree_front_y(x, z, 1.1)
        p = empty((x, y, z), name=f"gbell{k}")
        bell_parts(p, gm(f"gb{k}", "#FFC83A", 6.0), s=1.25)
        glight(f"gb{k}", point_light((x, y - 1.2, z - 0.8), "#FFC870", 260, 0.6))
        D["gbells"].append(p)
    # ladder (too short) + fire truck (stuck)
    d = LAD1 - LAD0; side = d.cross(Vector((0, 0, 1))).normalized() * 0.6
    parts = []
    for sg in (-1, 1):
        o = cyl(1, 1, (0, 0, 0), "#C9A26A", 8, 0.0); place_between(o, LAD0 + side * sg, LAD1 + side * sg, 0.12); parts.append(bake(o))
    n = int(d.length / 1.0)
    for i in range(1, n):
        q = LAD0.lerp(LAD1, i / n)
        o = cyl(1, 1, (0, 0, 0), "#C9A26A", 6, 0.0); place_between(o, q - side, q + side, 0.08); parts.append(bake(o))
    join(parts, "ladder")
    build_truck()


def bell_parts(p, m, s=1.0):
    torus(0.12 * s, 0.04 * s, (0, 0, -0.06 * s), "#8A6A2A", rot=(math.pi / 2, 0, 0), parent=p, seg=12, mseg=6)
    ball(0.34 * s, (0, 0, -0.42 * s), m, parent=p)
    cone(0.66 * s, 0.32 * s, 0.75 * s, (0, 0, -0.8 * s), m, 24, parent=p)
    torus(0.62 * s, 0.07 * s, (0, 0, -1.17 * s), m, parent=p, seg=24, mseg=8)
    ball(0.16 * s, (0, 0, -1.25 * s), "#8A6A2A", parent=p)
    box((0.9 * s, 0.12 * s, 0.22 * s), (0, -0.05 * s, -0.12 * s), "#C8323A", 0.04, parent=p)


def build_truck():
    root = empty((TRUCK[0], TRUCK[1], 0), name="truck")
    R, Wt, G = "#D8262A", "#F4F4F0", "#9FC7E8"
    P = [box((9.2, 3.0, 0.8), (0, 0, 1.4), "#3A3A44", 0.05), box((5.6, 3.2, 2.6), (1.7, 0, 3.1), R, 0.12),
         box((3.2, 3.2, 3.3), (-3.0, 0, 3.45), R, 0.15), box((0.12, 2.7, 1.3), (-4.62, 0, 4.25), uniq(G, 0.2, 0.15), 0.03),
         box((1.6, 3.24, 1.1), (-3.0, 0, 4.25), uniq(G, 0.2, 0.15), 0.03), box((9.3, 3.26, 0.32), (-0.2, 0, 2.3), Wt, 0.03),
         box((0.45, 3.4, 0.55), (-4.75, 0, 1.55), "#C9CCD2", 0.08)]
    for sg in (-1, 1):
        P.append(box((6.4, 0.16, 0.16), (1.6, sg * 0.75, 4.7), Wt, 0.02))
        P.append(cyl(0.28, 0.12, (-4.68, sg * 1.1, 2.4), uniq("#FFF2C0", 0.3, 1.5), 16, 0.02, rot=(0, math.pi / 2, 0)))
    for i in range(7):
        P.append(box((0.12, 1.5, 0.12), (-1.3 + i * 0.95, 0, 4.7), Wt, 0.0))
    P.append(box((0.6, 2.0, 0.35), (-3.0, 0, 5.3), gm("truck", "#FF4A3A", 1.6), 0.06))
    b = join(P, "truck_body"); b.parent = root
    D["wheels"] = []
    for x in (-2.8, 2.9):
        for sg in (-1, 1):
            w = empty((x, sg * 1.55, 1.0), root, "wheel")
            cyl(1.0, 0.6, (0, 0, 0), "#1E1E22", 18, 0.05, rot=(math.pi / 2, 0, 0), parent=w)
            box((1.3, 0.64, 0.22), (0, 0, 0), "#E8E8E8", 0.02, parent=w)
            cyl(0.35, 0.66, (0, 0, 0), "#C9CCD2", 12, 0.02, rot=(math.pi / 2, 0, 0), parent=w)
            D["wheels"].append(w)
    dr = [ball(2.6, (-3.6, 0, 0.2), D["snow_m"], sx=1.3, sy=1.5, sz=0.55), ball(2.0, (2.9, -1.2, 0.0), D["snow_m"], sx=1.4, sy=0.9, sz=0.5),
          ball(1.8, (-5.6, 1.6, 0.0), D["snow_m"], sx=1.2, sy=1.2, sz=0.6)]
    d = join(dr, "drift"); d.parent = root
    D["truck"] = root
    D["truck_spray"] = Spray(14, 9, "tspray")


# ------------------------------------------------------------------------------- the stage
def build_stage():
    P = [bx(-9, 9, 18, 26, 0, STZ - 0.12, WOOD, 0.05), bx(-9.15, 9.15, 17.85, 26.15, STZ - 0.14, STZ, WOOD2, 0.03),
         bx(-1.6, 1.6, 16.4, 18, 0, 0.55, WOOD2, 0.03), bx(-1.6, 1.6, 17.2, 18, 0.55, 1.1, WOOD2, 0.03)]
    for i in range(18):
        x = -8.5 + i * 1.0
        if abs(x) < 1.9 or abs(x - WRP.x) < 1.1: continue
        P.append(box((0.62, 0.08, 0.62), (x, 17.82, 1.05), ("#C8323A", "#2F8A4A", "#F2C230")[i % 3], 0.02, rot=(0, math.pi / 4, 0)))
    for sx in (-8.6, 8.6):
        P.append(cyl(0.22, 10.8, (sx, 25.6, 5.4), "#E8E0D2", 12, 0.0))
        P.append(ball(0.38, (sx, 25.6, 10.95), GOLD))
    P.append(box((16.8, 0.22, 1.9), (0, 25.6, 9.25), "#C8323A", 0.05))
    P += [box((16.9, 0.28, 0.2), (0, 25.6, z), GOLD, 0.02) for z in (8.3, 10.2)]
    join(P, "stage")
    for x in (-5.4, 0.0, 5.4):
        s = star_mesh(0.62, 0.26, 0.12, gm("str", "#FFD34A", 1.2), "banner_star"); s.location = (x, 25.42, 9.25)
    # armchair for Grandma (stage)
    D["armchair"] = armchair(GCH[0], GCH[1], STZ, 0, "#7A3A5A", "stage_chair")
    # mic stand
    m = empty((MICP[0], MICP[1], STZ), name="mic")
    cyl(0.5, 0.08, (0, 0, 0.04), "#2A2A2E", 20, 0.02, parent=m)
    cyl(0.06, 3.7, (0, 0, 1.85), "#9AA0A8", 8, 0.0, parent=m)
    box((0.12, 0.6, 0.12), (0, 0.25, 3.75), "#2A2A2E", 0.02, rot=(math.radians(-25), 0, 0), parent=m)
    ball(0.22, (0, 0.52, 3.92), "#3A3A40", parent=m)
    D["mic"] = m
    # bell post (rehearsal bell)
    BP = [cyl(0.18, 6.4, (BELLP[0], BELLP[1], 3.2), "#E8E0D2", 10, 0.0), box((1.1, 0.16, 0.16), (BELLP[0] + 0.5, BELLP[1], 6.2), "#E8E0D2", 0.02)]
    join(BP, "bellpost")
    p = empty((BELLP[0] + 0.88, BELLP[1], 6.12), name="stagebell"); p.rotation_mode = 'XYZ'
    bell_parts(p, mat("#E7B43A", 0.22, metal=0.55), s=1.05)
    D["sbell"] = p
    # sign (blue board with a white snowflake, no text)
    sp = empty((SIGNP[0], SIGNP[1], 0), name="sign"); sp.rotation_mode = 'XYZ'
    cyl(0.14, 4.4, (0, 0, 2.2), "#6B4A2E", 8, 0.0, parent=sp)
    box((2.4, 0.16, 1.7), (0, -0.12, 4.6), "#2F5FA8", 0.06, parent=sp)
    for a in (0, 60, 120):
        box((1.3, 0.05, 0.16), (0, -0.22, 4.6), "#FFFFFF", 0.0, rot=(0, math.radians(a), 0), parent=sp)
    D["sign"] = sp
    # picket fence + tin can on the first post
    F = []
    for i in range(10):
        x = CANP[0] + i * 1.0
        F.append(bx(x - 0.18, x + 0.18, CANP[1] - 0.12, CANP[1] + 0.12, 0, 2.0 + (0.3 if i == 0 else 0.0), "#F2EEE6", 0.03))
    F += [bx(CANP[0], CANP[0] + 9.2, CANP[1] - 0.06, CANP[1] + 0.06, z, z + 0.22, "#E6E0D4") for z in (0.6, 1.4)]
    join(F, "sq_fence")
    c = empty((CANP[0], CANP[1], 2.3), name="can"); c.rotation_mode = 'XYZ'
    cyl(0.36, 0.82, (0, 0, 0.41), mat("#C9CCD2", 0.25, metal=0.6), 20, 0.02, parent=c)
    cyl(0.37, 0.34, (0, 0, 0.4), "#D8262A", 20, 0.0, parent=c)
    D["can"] = c
    # wreath on the left banner pole
    w = empty(WRP, name="wreath"); w.rotation_mode = 'XYZ'
    torus(0.68, 0.24, (0, 0, 0), "#2A6A40", rot=(math.pi / 2, 0, 0), parent=w, seg=24, mseg=10)
    for a in range(8):
        ball(0.1, (math.cos(a * 0.785) * 0.68, -0.22, math.sin(a * 0.785) * 0.68), "#D8262A", parent=w)
    box((0.5, 0.12, 0.3), (0, -0.25, -0.68), "#D8262A", 0.05, parent=w)
    D["wreath"] = w
    # lever podium (tree switch, generic)
    s = empty((SWP[0], SWP[1], 0), name="switch")
    box((1.6, 1.2, 2.6), (0, 0, 1.3), "#6B2A2A", 0.08, parent=s)
    box((1.7, 1.3, 0.2), (0, 0, 2.7), GOLD, 0.04, parent=s)
    lv = empty((0, 0, 2.8), s, "lever"); lv.rotation_mode = 'XYZ'
    cyl(0.08, 1.4, (0, 0, 0.7), "#C9CCD2", 8, 0.0, parent=lv)
    ball(0.24, (0, 0, 1.45), "#D8262A", parent=lv)
    D["switch"] = s; D["lever"] = lv


def armchair(x, y, z, yaw, col, name):
    """Armchair at (x, y) facing -y rotated by yaw. Seat cushion top at z + 1.75."""
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
    p = [box((3.2, 3.0, 1.3), (0, -0.4, 0.75), col, 0.15), box((3.0, 2.6, 0.45), (0, -0.6, 1.52), "#E9D6C0", 0.15),
         box((3.4, 0.7, 4.2), (0, 1.15, 2.1), col, 0.25)]
    for sx in (-1, 1):
        p.append(box((0.55, 3.0, 2.3), (sx * 1.9, -0.4, 1.25), col, 0.2))
    for o in p: bake(o, M)
    return join(p, name)


# ------------------------------------------------------------------------------- ST: Toby's street
def build_street():
    X = SX
    R = [bx(X - 60, X + 60, 15, 25, 0, 0.14, "#3B3F4A"), bx(X - 60, X + 60, 13, 15, 0, 0.16, "#B9B7B1"),
         bx(X - 60, X + 60, 25, 27, 0, 0.16, "#B9B7B1"), bx(X - 0.9, X + 0.9, 2, 13, 0, 0.1, "#B9B7B1")]
    R += [bx(X - 60, X + 60, 13.6, 14.4, 0.16, 0.5, D["snow_m"], 0.2), bx(X - 60, X + 60, 25.6, 26.6, 0.16, 0.6, D["snow_m"], 0.25)]
    join(R, "st_road")
    join([box((2.4, 0.3, 0.03), (x, 20.0, 0.15), "#F2D45C", 0.0) for x in range(int(X) - 54, int(X) + 55, 6)], "st_dashes")
    P, Wn = [], []
    # Toby's house (front y = 2, facing +y)
    P += [bx(X - 7, X + 7, -8, 2, 0, 9, "#F2E3C6", 0.05), gable(X, -3, 15.2, 11.6, 8.7, 3.4, "#7A3B3B")]
    P += roof_caps(X, -3, 15.2, 11.6, 8.7, 3.4, D["snow_m"])
    P += [box((2.0, 0.3, 3.6), (X, 2.08, 2.25), "#9A2F2F", 0.05)]
    for sx in (-1, 1):
        Wn.append(box((2.4, 0.25, 2.0), (X + sx * 4.4, 2.06, 4.2), D["win_m"], 0.03))
        P.append(box((2.8, 0.4, 0.25), (X + sx * 4.4, 2.12, 3.1), "#FFFFFF", 0.03))
    P += [bx(X - 4.6, X + 4.6, 2, 5.6, 0, 0.45, WOOD2, 0.04), bx(X - 4.9, X + 4.9, 1.8, 5.9, 7.6, 8.0, "#E8E0D2", 0.05),
          bx(X - 5.0, X + 5.0, 1.8, 6.0, 8.0, 8.4, D["snow_m"], 0.2)]
    P.append(torus(0.55, 0.18, (X, 2.3, 4.6), "#2F6B45", rot=(math.pi / 2, 0, 0)))
    for x in (X - 16, X + 16):
        a = ("#9EC9F5", "#34507A") if x < X else ("#D7B5FF", "#5A3A7A")
        P += [bx(x - 6, x + 6, -8, 2, 0, 8.6, a[0], 0.05), gable(x, -3, 13.2, 11.6, 8.3, 3.2, a[1])]
        P += roof_caps(x, -3, 13.2, 11.6, 8.3, 3.2, D["snow_m"])
        P.append(box((2.0, 0.3, 3.6), (x, 2.08, 1.8), "#5A3A22", 0.05))
        for sx in (-1, 1): Wn.append(box((2.2, 0.25, 1.9), (x + sx * 3.4, 2.06, 4.2), D["win_m"], 0.03))
    for x in (X - 16, X, X + 16):                                  # across the street (front y = 29, facing -y)
        building(P, Wn, x, 29.0, 12.0, 9.0, 9.0 + (x % 3), ("#F28B82", "#8EC5FF", "#B7E4A0")[int(x) % 3],
                 ("#7A3B3B", "#2F4A7A", "#3E6B3A")[int(x) % 3], 0, floors=2)
    join(P, "st_houses"); join(Wn, "st_wins")
    D["ppost"] = cyl(0.22, 7.6, (X + 4.1, 5.2, 3.8), "#FFFFFF", 12, 0.0, name="ppost")
    cyl(0.22, 7.6, (X - 4.1, 5.2, 3.8), "#FFFFFF", 12, 0.0, name="ppost_l")
    pines([(X - 9.5, 9.0, 1.0), (X + 23, 10, 1.2), (X - 25, 9, 1.3), (X - 30, 34, 1.3), (X + 30, 36, 1.2)], "st_pines")
    # fence y = 12.4 with a gate gap
    F = []
    xs = [X - 12 + i * 2.0 for i in range(6)] + [X + 2 + i * 2.0 for i in range(6)]
    for x in xs:
        F.append(bx(x - 0.22, x + 0.22, 12.2, 12.6, 0, 2.5, "#F2EEE6", 0.04))
        F.append(bx(x - 0.3, x + 0.3, 12.1, 12.7, 2.5, 2.75, D["snow_m"], 0.1))
    for xa, xb in ((X - 12, X - 2), (X + 2, X + 12)):
        F += [bx(xa, xb, 12.34, 12.46, z, z + 0.22, "#E6E0D4") for z in (0.7, 1.6)]
        x = xa + 0.5
        while x < xb:
            F.append(bx(x - 0.15, x + 0.15, 12.32, 12.48, 0, 1.9, "#F2EEE6", 0.02)); x += 0.6
    join(F, "st_fence")
    # mitten (post x-10) and bucket (post x+10)
    m = empty((X - 10.0, 12.4, 2.75), name="mitten"); m.rotation_mode = 'XYZ'
    box((0.62, 0.3, 0.8), (0, 0, 0.42), "#D8262A", 0.12, parent=m); box((0.3, 0.28, 0.4), (0.4, 0, 0.35), "#D8262A", 0.1, parent=m)
    box((0.66, 0.34, 0.2), (0, 0, 0.05), "#FFFFFF", 0.06, parent=m)
    D["mitten"] = m
    b = empty((X + 10.0, 12.4, 2.75), name="bucket"); b.rotation_mode = 'XYZ'
    cone(0.34, 0.44, 0.7, (0, 0, 0.35), "#3B82F6", 20, parent=b)
    torus(0.42, 0.04, (0, 0, 0.62), "#9AA0A8", rot=(math.pi / 2, 0, 0), parent=b, seg=16, mseg=6)
    D["bucket"] = b
    # mailbox with a flag
    mb = [bx(X + 3.6 - 0.13, X + 3.6 + 0.13, 13.4, 13.66, 0, 2.6, "#6B4A2E"), box((0.8, 1.4, 0.7), (X + 3.6, 13.55, 2.95), "#2F4A7A", 0.1),
          cyl(0.4, 1.4, (X + 3.6, 13.55, 3.3), "#2F4A7A", 16, 0.02, rot=(math.pi / 2, 0, 0))]
    join(mb, "mailbox")
    fp = empty((X + 4.06, 13.3, 2.9), name="flag"); fp.rotation_mode = 'XYZ'
    box((0.06, 0.14, 0.95), (0, 0, 0.45), "#D8262A", 0.01, parent=fp); box((0.07, 0.5, 0.34), (0, 0.2, 0.8), "#D8262A", 0.02, parent=fp)
    D["flag"] = fp
    # birdhouse on a pole
    bh = empty((X - 6.2, 8.6, 0), name="birdhouse")
    cyl(0.12, 5.0, (0, 0, 2.5), "#6B4A2E", 8, 0.0, parent=bh)
    box((1.1, 1.0, 1.0), (0, 0, 5.5), "#E8A23A", 0.06, parent=bh)
    g = gable(0, 0, 1.5, 1.3, 5.95, 0.7, "#7A3B3B"); g.parent = bh
    cyl(0.2, 0.06, (0, -0.52, 5.6), "#1E1E22", 12, 0.0, rot=(math.pi / 2, 0, 0), parent=bh)
    D["birdhouse"] = bh
    # street sign (blank blades) – pivot at the base for the wobble
    ss = empty((X + 14.6, 14.0, 0), name="stsign"); ss.rotation_mode = 'XYZ'
    cyl(0.12, 8.2, (0, 0, 4.1), "#7D838C", 8, 0.0, parent=ss)
    box((2.6, 0.1, 0.55), (0.0, 0, 7.75), "#2F7A47", 0.03, parent=ss)
    box((0.1, 2.6, 0.55), (0, 0.0, 7.1), "#2F7A47", 0.03, parent=ss)
    D["stsign"] = ss
    L, B = [], []
    for x in (X - 22, X + 20):
        lamp_post(L, B, x, 13.6, "lamps", 1)
    join(L, "st_lamp_posts"); join(B, "st_lamp_bulbs")
    addlight("std", area_light((X, -6, 40), (X, 14, 0), 12000, 60, "#EAF2FF"))
    addlight("std", area_light((X, 40, 20), (X, 10, 2), 3500, 40, "#FFE8D0"))


# ------------------------------------------------------------------------------- LR: living room
def build_room():
    X = RX
    floor((24.0, 16.0), (X, 2.0, 0.03), planks("#C99A62", "#B9874F"))
    box((12, 7, 0.05), (X - 4.5, 3.8, 0.06), "#B5523B", 0.02, name="rug")
    box((11.2, 6.2, 0.06), (X - 4.5, 3.8, 0.07), "#2E7A5A", 0.02, name="rug2")
    WIN = (X - 10.0, X - 2.0, 4.8, 8.8)
    DOOR = (X + 2.6, X + 11.6, 0.0, 8.2)
    wall_holes(10.0, X - 12.25, X + 12.25, 10.0, [WIN, DOOR], "#F3E2C0", "#BCCDE0", -1, "wall_back")
    bx(X - 12.25, X - 12.0, -6, 10, 0, 10, "#F3E2C0", name="wall_left")
    bx(X + 12.0, X + 12.25, -6, 10, 0, 10, "#F3E2C0", name="wall_right")
    bx(X - 12.4, X + 12.4, -6, 10.4, 10.0, 10.3, "#FFF6E6", name="ceiling")
    TR = [bx(WIN[0] - 0.3, WIN[1] + 0.3, 9.7, 9.85, WIN[2] - 0.3, WIN[2], "#FFFFFF"), bx(WIN[0] - 0.3, WIN[1] + 0.3, 9.7, 9.85, WIN[3], WIN[3] + 0.3, "#FFFFFF"),
          bx(WIN[0] - 0.3, WIN[0], 9.7, 9.85, WIN[2], WIN[3], "#FFFFFF"), bx(WIN[1], WIN[1] + 0.3, 9.7, 9.85, WIN[2], WIN[3], "#FFFFFF"),
          bx((WIN[0] + WIN[1]) / 2 - 0.1, (WIN[0] + WIN[1]) / 2 + 0.1, 9.75, 9.85, WIN[2], WIN[3], "#FFFFFF"),
          bx(DOOR[0] - 0.3, DOOR[0], 9.7, 9.85, 0, DOOR[3], "#FFFFFF"), bx(DOOR[1], DOOR[1] + 0.3, 9.7, 9.85, 0, DOOR[3], "#FFFFFF"),
          bx(DOOR[0] - 0.3, DOOR[1] + 0.3, 9.7, 9.85, DOOR[3], DOOR[3] + 0.3, "#FFFFFF"),
          bx(X - 11.9, X + 11.9, 9.7, 9.85, 0, 0.6, "#FFFFFF")]
    TR += [bx(WIN[0] - 1.3, WIN[0] - 0.3, 9.4, 9.75, 4.2, 9.2, "#C8323A", 0.12), bx(WIN[1] + 0.3, WIN[1] + 1.3, 9.4, 9.75, 4.2, 9.2, "#C8323A", 0.12)]
    for i, x in enumerate((X - 11.0, X - 8.6)):
        TR.append(bx(x, x + 1.6, 9.7, 9.85, 1.6 + i * 0.3, 3.4 + i * 0.3, ("#E8A23A", "#3B82F6")[i], 0.04))
    join(TR, "room_trim")
    # garland with small lights along the back wall top
    string([[(X - 11.8, 9.6, 9.4), (X + 2.2, 9.6, 9.4)]], "rmstr", ("#FFD9A0", "#FF4A3A", "#22D45A", "#FFB81F"), step=0.8, sag=0.6, r=0.13, emit=2.5, name="room_str")
    # hall behind the doorway
    H = [bx(DOOR[0] - 0.6, DOOR[1] + 0.6, 10.1, 16, 0, 0.03, "#B9874F"), bx(DOOR[0] - 0.6, DOOR[0] - 0.35, 10.2, 16, 0, 10, "#EAD7B5"),
         bx(DOOR[1] + 0.35, DOOR[1] + 0.6, 10.2, 16, 0, 10, "#EAD7B5"), bx(DOOR[0] - 0.6, DOOR[1] + 0.6, 15.8, 16.1, 0, 10, "#E2CDA8"),
         bx(DOOR[0] - 0.6, DOOR[1] + 0.6, 10.1, 16.1, 10, 10.3, "#FFF6E6"), bx(X + 6.0, X + 8.2, 15.6, 15.8, 3.0, 5.6, "#3B82F6", 0.04)]
    join(H, "hall")
    # couch (under the window)
    CO, CO2 = "#B5473A", "#C85A48"
    P = [bx(X - 10.8, X - 1.6, 4.4, 9.6, 0.15, 1.75, CO, 0.15), bx(X - 10.8, X - 1.6, 8.9, 9.6, 1.75, 4.4, CO, 0.25),
         bx(X - 10.8, X - 9.9, 4.4, 9.6, 1.75, 3.4, CO, 0.25), bx(X - 2.5, X - 1.6, 4.4, 9.6, 1.75, 3.4, CO, 0.25)]
    P += [bx(X - 9.9 + i * 2.75, X - 9.9 + (i + 1) * 2.75 - 0.05, 4.4, 8.9, 1.75, 2.35, CO2, 0.18) for i in range(3)]
    join(P, "couch")
    D["rm_chair"] = armchair(X + 5.0, 3.6, 0.0, -100, "#7A3A5A", "room_chair")
    # side table + lamp, small decorated tree in the corner
    S = [bx(X - 0.8, X + 0.8, 7.6, 9.2, 0, 2.2, "#8A5A34", 0.06), cyl(0.5, 1.6, (X, 8.4, 3.0), "#E8D6B0", 16, 0.02),
         cone(0.9, 0.5, 1.0, (X, 8.4, 4.2), "#F6E6C8", 20)]
    S += [cyl(0.4, 1.2, (X + 10.0, 6.6, 0.6), "#C8323A", 12, 0.02)]
    for r, z in ((2.0, 2.6), (1.5, 4.2), (0.9, 5.6)):
        S.append(cone(r, 0.0, 2.2, (X + 10.0, 6.6, z), "#2A6A40", 16))
    join(S, "room_props")
    items = []
    rs = random.Random(5)
    for k in range(26):
        z = 1.8 + k * 0.17; a = k * 2.3; r = max(0.25, 2.0 - (z - 1.6) * 0.42)
        items.append(((X + 10.0 + math.cos(a) * r, 6.6 + math.sin(a) * r, z), k % 4, (0.13, 0.13, 0.17)))
    blobs(items, [gm("rmstr", c, 3.0) for c in ("#FFD9A0", "#FF4A3A", "#22D45A", "#FFB81F")], "room_tree_bulbs")
    # outside the window: snow, a house, pines (the Dancer dances out there)
    Po, Wo = [], []
    building(Po, Wo, X - 6.0, 32.0, 14.0, 9.0, 9.0, "#8EC5FF", "#2F4A7A", 0, floors=2)
    building(Po, Wo, X + 12.0, 34.0, 12.0, 9.0, 10.0, "#FFE08A", "#A0522D", 0, floors=2)
    join(Po, "rm_out"); join(Wo, "rm_out_wins")
    pines([(X - 16, 22, 1.3), (X + 2, 24, 1.1), (X - 1, 44, 1.4)], "rm_pines")
    addlight("rm", area_light((X - 2, 0, 9.6), (X - 2, 3, 0), 2200, 10, "#FFE6C8"))
    addlight("rm", point_light((X, 8.0, 4.2), "#FFC27A", 220, 0.6))
    addlight("rm", area_light((X + 7, 14, 7), (X + 7, 10, 1), 600, 4, "#FFD6A0"))
    addlight("rmout", area_light((X - 6, 4, 26), (X - 6, 22, 0), 9000, 30, "#EAF2FF"))


# ------------------------------------------------------------------------------- BY: backyard (+ flashback)
def build_yard():
    X = BX
    P, Wn = [], []
    P += [bx(X - 12, X + 12, -16, -6, 0, 9, "#BCCDE0", 0.05), gable(X, -11, 25.2, 11.6, 8.7, 3.4, "#6B3B34")]
    P += roof_caps(X, -11, 25.2, 11.6, 8.7, 3.4, D["snow_m"])
    P.append(box((2.2, 0.3, 3.8), (X, -5.92, 2.35), "#7A3B3B", 0.05))
    for sx in (-1, 1):
        Wn.append(box((2.6, 0.25, 2.0), (X + sx * 6.5, -5.92, 4.6), D["win_m"], 0.03))
        P.append(box((3.0, 0.4, 0.25), (X + sx * 6.5, -5.85, 3.5), "#FFFFFF", 0.03))
    P += [bx(X - 6.5, X + 6.5, -6, -2.4, 0, 0.45, WOOD2, 0.04), bx(X - 6.8, X + 6.8, -6.2, -2.0, 7.0, 7.4, "#E8E0D2", 0.05),
          bx(X - 6.9, X + 6.9, -6.3, -1.9, 7.4, 7.8, D["snow_m"], 0.2)]
    P += [cyl(0.2, 7.0, (x, -2.6, 3.5), "#FFFFFF", 10, 0.0) for x in (X - 6.0, X + 6.0)]
    # rocking chair (flashback Grandma)
    P += [bx(X - 5.6, X - 2.8, -5.6, -3.2, 1.5, 1.8, "#8A5A34", 0.05), bx(X - 5.6, X - 2.8, -5.7, -5.4, 1.8, 4.6, "#8A5A34", 0.05)]
    P += [bx(x - 0.12, x + 0.12, -5.6, -3.2, 0.45, 1.5, "#8A5A34") for x in (X - 5.4, X - 3.0)]
    # neighbour houses behind the fence + porch with a lamp (Dancer)
    building(P, Wn, X + 7.0, 25.0, 14.0, 9.0, 9.0, "#D7B5FF", "#5A3A7A", 0, floors=2, wreath=True)
    building(P, Wn, X - 12.0, 27.0, 12.0, 9.0, 10.0, "#B7E4A0", "#3E6B3A", 0, floors=2)
    P += [bx(X + 1.0, X + 13.0, 21.0, 25.0, 0, 0.45, WOOD2, 0.04), bx(X + 0.8, X + 13.2, 20.8, 25.0, 6.6, 7.0, "#E8E0D2", 0.05)]
    P += [cyl(0.18, 6.6, (x, 21.2, 3.3), "#FFFFFF", 10, 0.0) for x in (X + 1.4, X + 12.6)]
    F = []
    for i in range(37):
        x = X - 18 + i * 1.0
        F.append(bx(x - 0.3, x + 0.3, 16.9, 17.1, 0, 3.2 + 0.25 * (i % 2), "#B98A5A", 0.03))
    F += [bx(X - 18.5, X + 18.5, 17.1, 17.3, 2.2, 2.6, "#A8794A", 0.02)]
    join(F, "by_fence")
    join(P, "by_houses"); join(Wn, "by_wins")
    pines([(X - 15, 8, 1.2), (X + 16, 6, 1.3), (X - 22, 34, 1.4), (X + 24, 36, 1.3), (X + 19, 20, 1.0)], "by_pines")
    lm = gm("porch", "#FFE2B0", 4.0)
    box((0.5, 0.5, 0.7), (X + 2.0, -5.7, 5.2), lm, 0.08, name="porch_lamp")
    box((0.5, 0.5, 0.7), (X + 11.6, 21.3, 5.2), gm("nbr", "#FFE2B0", 4.0), 0.08, name="nbr_lamp")
    glight("porch", point_light((X + 2.0, -4.6, 5.2), "#FFC27A", 700, 0.6))
    glight("nbr", point_light((X + 9.0, 19.6, 5.4), "#FFC27A", 600, 0.8))
    addlight("by", area_light((X, -10, 30), (X, 8, 0), 9000, 50, "#9FB2F2"))
    addlight("by", area_light((X - 10, 30, 16), (X, 6, 2), 3000, 30, "#E8A8C8"))
    addlight("fb", area_light((X + 6, 14, 22), (X, 0, 0), 9000, 40, "#FFE2B8"))
    D["yard_snowman"] = snowman("sm2", (X, 8.6), 1.0)
    # flashback bell post
    BP = [cyl(0.16, 4.8, (X + 7.2, 4.6, 2.4), "#B98A5A", 10, 0.0), box((1.0, 0.14, 0.14), (X + 6.75, 4.6, 4.7), "#B98A5A", 0.02)]
    join(BP, "fb_post")
    p = empty((X + 6.35, 4.6, 4.62), name="fbbell"); p.rotation_mode = 'XYZ'
    bell_parts(p, mat("#E7B43A", 0.22, metal=0.55), s=0.8)
    D["fbbell"] = p


# ------------------------------------------------------------------------------- cast
def build_cast():
    toby = Toby(); jay = Jay(); dj = Dancer()
    mom = Blox("mom", skin="tan", shirt="#2E8B87", pants="#2F4A7A", shoes="#F2E6D8", arms="#2E8B87",
               hair=("bun", "#5A3A22"), extras=[("hands",), ("stripe", "#F2E6D8")], face="neutral")
    gma = Blox("gma", skin="light", shirt="#7B4BB3", pants="#4A4A6A", shoes="#3A2A2A", arms="#7B4BB3",
               hair=("bun", "#D9D9DE"), extras=[("placket", "#F3E6F7"), ("hands",), ("pearls", "#FFFFFF")], face="smug")
    gl = empty((0, 0, 0), gma.headpiv, "gma_glasses")
    for x in (-0.26, 0.26):
        torus(0.23, 0.045, (x, -0.68, 0.74), "#B8892A", rot=(math.pi / 2, 0, 0), parent=gl, seg=20, mseg=6)
    box((0.12, 0.05, 0.05), (0, -0.69, 0.76), "#B8892A", 0.01, parent=gl)
    D["glasses"] = gl
    tod = Toby("toddler", scale=0.58)
    crowd = [Townie(i, party=False) for i in range(12)]
    for i, col in ((0, "#3B82F6"), (3, "#E8463A"), (5, "#22B573"), (8, "#F2C230"), (10, "#8E5CF2")):
        crowd[i]._hat("beanie", col, "#FFFFFF")
    for i, col in ((1, "#F25CA2"), (4, "#F2C230"), (6, "#2EC4D6"), (7, "#E8463A"), (9, "#22B573"), (11, "#3B82F6")):
        crowd[i]._extra("scarf", col)
    crowd[0]._extra("sash", "#FFD34A")
    # Jay's cap -> own pivot (it pops off twice)
    red = mat("#D8262A")
    jc = empty((0, 0, 1.3), jay.headpiv, "jcap")
    for o in list(jay.headpiv.children):
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] == red:
            o.parent = jc; o.location = o.location - Vector((0, 0, 1.3))
    jc.rotation_mode = 'XYZ'
    D["jcap"] = jc
    dogs = [Dog("dog0", fur="#C8913F", dark="#8A5A2B", collar="#D8262A"), Dog("dog1", fur="#F2F0EA", dark="#B8B2A6", collar="#2F7BFF"),
            Dog("dog2", fur="#6E6A72", dark="#3A3640", collar="#22B573", scale=0.9)]
    D.update(toby=toby, jay=jay, dj=dj, mom=mom, gma=gma, tod=tod, crowd=crowd, dogs=dogs)
    D["cast"] = [toby, jay, dj.c, mom, gma, tod] + crowd
    D["defface"] = {c.name: c.head.data.materials[0].name.split("_")[1] for c in D["cast"]}


# ------------------------------------------------------------------------------- props
def snowball(name, r=0.42):
    return blobs([((0, 0, 0), 0, (r, r, r * 0.96))], [D["snow_m"]], name)


def make_note(name, col="#1E1E22"):
    p = empty((0, 0, -80), name=name)
    ball(0.2, (0, 0, 0), col, sz=0.75, sx=1.2, parent=p)
    box((0.06, 0.06, 0.8), (0.2, 0, 0.42), col, 0.0, parent=p)
    box((0.3, 0.06, 0.1), (0.33, 0, 0.78), col, 0.0, rot=(0, -0.5, 0), parent=p)
    return p


def build_props():
    D["balls"] = [snowball(f"fball{i}") for i in range(3)]
    D["trails"] = []
    for i in range(3):
        o = cone(0.06, 1.0, 1.0, (0, 0, 0), uniq("#FFFFFF", 0.5, emit=0.7), 16, name=f"trail{i}")
        o.rotation_mode = 'QUATERNION'; D["trails"].append(o)
    D["sprays"] = [Spray(14, 4 + i, f"spray{i}") for i in range(2)]
    bm = uniq("#FFFFFF", 0.5, emit=0.4)
    D["bursts"] = []
    for i in range(2):
        o = star_mesh(1.0, 0.42, 0.06, bm, f"burst{i}", points=9); o.rotation_mode = 'QUATERNION'; D["bursts"].append(o)
    # held snowballs (Toby / toddler / pyramid)
    D["hb"] = {k: snowball("hb_" + k) for k in ("TR", "TL", "tod")}
    items = []
    r = 0.42
    for (n, z) in ((3, r), (2, r * 2.6), (1, r * 4.2)):
        for i in range(n):
            for j in range(n - i):
                items.append(((i * 2 * r + j * r - (n - 1) * r, j * 1.73 * r - (n - 1) * 0.58 * r, z), 0, (r, r, r)))
    D["pyramid"] = blobs(items, [D["snow_m"]], "pyramid")
    # gingerbread house on a tray
    gp = empty((0, 0, -80), name="ginger")
    box((1.9, 1.4, 0.08), (0, 0, 0.04), "#C9CCD2", 0.02, parent=gp)
    box((1.2, 0.95, 0.8), (0, 0, 0.5), "#B5733A", 0.06, parent=gp)
    g = gable(0, 0, 1.45, 1.25, 0.9, 0.55, "#FFFFFF"); g.parent = gp
    box((0.3, 0.06, 0.45), (0, -0.48, 0.32), "#7A3B1E", 0.02, parent=gp)
    for i, (x, z) in enumerate(((-0.4, 0.65), (0.4, 0.65), (-0.3, 0.3), (0.3, 0.3))):
        ball(0.07, (x, -0.49, z), ("#D8262A", "#22B573", "#FFD34A", "#2F7BFF")[i], parent=gp)
    D["ginger"] = gp
    # knitting kit (needles + growing sweater) and sweater pile
    kp = empty((0, 0, -80), name="knit")
    D["needles"] = []
    for i, (col, al) in enumerate((("#C9CCD2", 1.0), ("#C9CCD2", 1.0), ("#E6E9EE", 0.4), ("#E6E9EE", 0.4))):
        n = empty((0, 0, 0), kp, f"needle{i}"); n.rotation_mode = 'XYZ'
        cyl(0.08, 1.8, (0, 0, 0), mat(col, 0.3, alpha=al), 8, 0.0, rot=(0, math.pi / 2, 0), parent=n)
        ball(0.09, (0.82, 0, 0), "#D8262A", parent=n)
        D["needles"].append(n)
    D["sweater"] = box((1.3, 0.16, 1.0), (0, -0.05, -0.55), "#E8473C", 0.1, parent=kp, name="sweater")
    D["knit"] = kp
    cols = ("#C8323A", "#2F8A4A", "#F2C230", "#3B82F6", "#F25CA2", "#8E5CF2", "#FF8A3D", "#2EC4D6", "#FFFFFF", "#C8323A")
    D["pile"] = [box((1.8, 1.4, 0.3), (0, 0, -80), c, 0.12, name=f"pile{i}") for i, c in enumerate(cols)]
    D["yarnball"] = ball(0.38, (0, 0, -80), "#C8323A", name="yarnball")
    D["drop"] = box((1.8, 1.4, 0.3), (0, 0, -80), "#C8323A", 0.12, name="dropsweater")
    # yarn wrap for Toby (couch) – loops round torso + arms + legs, never the neck
    yp = empty((0, 0, -80), name="yarn")
    ym = mat("#D8262A", 0.6)
    for z in (0.35, 0.8, 1.25):
        torus(1.0, 0.07, (0, 0, z), ym, parent=yp, seg=28, mseg=6).scale = (2.45, 0.85, 1.0)
    D["yarn"] = yp
    D["yarnlegs"] = [torus(0.72, 0.07, (0, 0, -80), ym, name="yarnleg", seg=24, mseg=6) for _ in range(2)]
    D["yarnline"] = [cyl(1, 1, (0, 0, -80), ym, 6, 0.0, name="yarnline") for _ in range(3)]
    # notes, stopwatch, shovel, hats that fly in the cheer
    D["notes"] = [make_note(f"note{i}", ("#1E1E22", "#2F4A7A", "#7B2FF7")[i % 3]) for i in range(4)]
    sw = empty((0, 0, -80), name="stopwatch")
    cyl(0.36, 0.14, (0, 0, 0), "#C9CCD2", 20, 0.02, rot=(math.pi / 2, 0, 0), parent=sw)
    cyl(0.3, 0.16, (0, 0, 0), "#FFFFFF", 20, 0.0, rot=(math.pi / 2, 0, 0), parent=sw)
    box((0.04, 0.18, 0.24), (0, -0.04, 0.1), "#1E1E22", 0.0, parent=sw)
    box((0.12, 0.12, 0.16), (0, 0, 0.42), "#C9CCD2", 0.02, parent=sw)
    D["stopwatch"] = sw
    sh = empty((0, 0, -80), name="tshovel"); sh.rotation_mode = 'XYZ'
    cyl(0.08, 2.6, (0, 0, -1.3), "#B98250", 8, 0.0, parent=sh)
    box((1.3, 0.1, 1.0), (0, 0.12, -2.9), "#3B82F6", 0.03, parent=sh)
    D["tshovel"] = sh
    D["snowcap"] = ball(0.7, (0, 0, -80), D["snow_m"], sz=0.8, name="snowcap")
    D["flyhats"] = []
    for i, col in enumerate(("#3B82F6", "#E8463A", "#F2C230")):
        h = empty((0, 0, -80), name=f"flyhat{i}"); h.rotation_mode = 'XYZ'
        box((1.45, 1.42, 0.62), (0, 0, 0), col, 0.2, parent=h); ball(0.22, (0, 0, 0.42), "#FFFFFF", parent=h)
        D["flyhats"].append(h)
    D["confetti"] = [confetti((0, 0, -80), 26, 5, seed=s, cols=("#FFFFFF", "#EAF2FF", "#FFD34A", "#FFFFFF", "#CFE0FF"),
                              size=(0.22, 0.06, 0.22)) for s in (1, 2)]
    D["rain"] = ConfettiRain((0, 14, 0), (30, 20, 14), 70, cols=("#FFFFFF", "#FFD34A", "#EAF2FF", "#FFFFFF"), name="snowconf")
    D["rain"].root.location = (0, 0, -200)


def build_pov():
    """POV arms (green hoodie sleeves). Pivot = hand centre; the sleeve runs along +z back toward the shoulder."""
    D["pov"] = {}
    for sd in ("L", "R"):
        p = empty((0, 0, -80), name="pov_" + sd); p.rotation_mode = 'QUATERNION'; p.scale = (0.62, 0.62, 1.0)
        box((0.74, 0.74, 0.5), (0, 0, 0), SKIN, 0.08, parent=p)
        box((0.78, 0.78, 0.12), (0, 0, 0.31), "#FFFFFF", 0.02, parent=p)
        box((0.74, 0.74, 6.0), (0, 0, 3.37), GREEN, 0.06, parent=p)
        D["pov"][sd] = p
    D["povball"] = {sd: snowball("povball" + sd, 0.36) for sd in ("L", "R")}


def show_pov(on):
    for p in D["pov"].values(): show(p, on)


def pov_place(S, side, end, spread=2.2, down=3.0):
    M = S.camera.matrix_basis
    sh = M @ Vector(((-spread if side == "L" else spread), -down, 0.8))
    end = Vector(end)
    d = (sh - end).normalized()
    a = D["pov"][side]; show(a, True)
    a.rotation_quaternion = d.to_track_quat('Z', 'Y')
    a.location = end


# ------------------------------------------------------------------------------- splat marks (stay on the target)
def make_mark(name, s=1.0, seed=0):
    rs = random.Random(seed)
    items = [((0, 0, 0), 0, (0.5 * s, 0.5 * s, 0.13 * s))]
    for i in range(7):
        a = i * 0.9 + rs.uniform(-0.2, 0.2); r = rs.uniform(0.42, 0.62) * s
        q = rs.uniform(0.12, 0.22) * s
        items.append(((math.cos(a) * r, math.sin(a) * r, 0), 0, (q, q, q * 0.4)))
    o = blobs(items, [uniq("#FFFFFF", 0.55, emit=0.25)], name, center=False)
    o.rotation_mode = 'QUATERNION'
    return o


def add_mark(parent, loc, normal, t_on, s=1.0, t_off=None, name="mark"):
    o = make_mark(name, s, len(D["marks"]))
    o.parent = parent; o.location = Vector(loc)
    o.rotation_quaternion = Vector(normal).normalized().to_track_quat('Z', 'Y')
    D["marks"].append(dict(o=o, t=t_on, off=t_off, s=o.scale.copy()))
    o.hide_render = True
    return o


def build_marks():
    T = D["T"]; r1, r2, r3, r4, r5 = T["r1"], T["r2"], T["r3"], T["r4"], T["r5"]
    X = SX
    # hook: snowman head top (hat knocked off at t = -0.03)
    sm = D["sq_snowman"]
    add_mark(sm["root"], (0, 0, 5.62), (0, -0.2, 1), -0.04, 0.75, T["r4"][0] - 6.0, "m_sm1")
    # refrain 1 – the street
    mb = bpy.data.objects["mailbox"]
    add_mark(None, (X + 3.6, 12.82, 3.05), (0, -1, 0.15), r1[0], 0.55, None, "m_mail")
    add_mark(D["stsign"], (0.4, -0.08, 7.75), (0, -1, 0), r1[1], 0.4, None, "m_sign")
    add_mark(D["birdhouse"], (0, -0.2, 6.35), (0, -0.6, 1), r1[2], 0.62, None, "m_bird")
    add_mark(None, (X - 10.0, 12.4, 2.8), (0, -0.3, 1), r1[3], 0.45, None, "m_mitt")
    add_mark(None, (X + 10.0, 12.4, 2.8), (0, -0.3, 1), r1[4], 0.45, None, "m_buck")
    add_mark(D["ppost"], (0, 0.22, 0.6), (0, 1, 0), -1.0, 0.5, None, "m_ppost")
    # refrain 2 – rehearsal
    add_mark(None, (CANP[0], CANP[1], 2.32), (0, -0.3, 1), r2[0], 0.45, None, "m_canpost")
    add_mark(D["sbell"], (0, -0.62, -0.75), (0, -1, 0.1), r2[1], 0.45, None, "m_bell")
    add_mark(D["wreath"], (0.3, -0.3, 0.3), (0, -1, 0), r2[2], 0.42, None, "m_wreath")
    add_mark(D["sign"], (-0.5, -0.24, 4.9), (0, -1, 0), r2[3], 0.5, None, "m_sign2")
    add_mark(D["jay"].headpiv, (0, 0.05, 1.5), (0, 0, 1), r2[4], 0.42, T["he"] + 0.5, "m_jayhair")
    # refrain 3 – yard snowman: a mark where each piece was
    sm2 = D["yard_snowman"]
    add_mark(sm2["root"], (0, 0, 5.62), (0, -0.2, 1), r3[0], 0.7, None, "m_sm2a")
    add_mark(sm2["root"], (-1.05, -0.2, 3.6), (-0.8, -0.6, 0), r3[1], 0.42, None, "m_sm2b")
    add_mark(sm2["root"], (1.05, -0.2, 3.6), (0.8, -0.6, 0), r3[2], 0.42, None, "m_sm2c")
    add_mark(sm2["root"], (0, -1.08, 3.85), (0, -1, 0.35), r3[3], 0.4, None, "m_sm2d")
    add_mark(sm2["root"], (0, -1.18, 3.3), (0, -1, 0), r3[4], 0.4, None, "m_sm2e")
    # refrain 4 – the bag on the star
    for k, (x, z) in enumerate(((-0.8, 0.5), (0.7, -0.5), (-0.4, -0.9), (0.4, 0.8), (0.0, 0.0))):
        add_mark(D["bag_mesh"], (x, -1.22 + 0.12 * abs(x), z), (x * 0.3, -1, z * 0.3), r4[k], 0.55, None, f"m_bag{k}")
    # refrain 5 – gold bells + Jay's hair again
    for k in range(4):
        add_mark(D["gbells"][k], (0, -0.74, -0.95), (0, -1, 0.1), r5[k], 0.45, None, f"m_gb{k}")
    add_mark(D["jay"].headpiv, (0, 0.05, 1.5), (0, 0, 1), r5[4], 0.42, None, "m_jayhair2")
    # flashback bell
    add_mark(D["fbbell"], (0, -0.48, -0.6), (0, -1, 0.1), T["two"] - 0.05, 0.34, None, "m_fb")


def apply_marks(t):
    for m in D["marks"]:
        on = t >= m["t"] and (m["off"] is None or t < m["off"])
        m["o"].hide_render = not on
        if on:
            u = (t - m["t"]) / 0.1
            k = back(u) if u < 1 else 1.0
            b = m["s"]; m["o"].scale = (b[0] * k, b[1] * k, b[2] * k)


# =============================================================================== snowball flights + splats
def fly(S, t, t_hit, p0, p1, dur=0.22, arc=None, slot=0, size=1.0, burst=True, bsize=1.0, trail=True, spray_dir=None):
    """A snowball from p0 to p1 arriving at t_hit (white trail), then a splat burst at p1."""
    p0, p1 = Vector(p0), Vector(p1)
    dist = (p1 - p0).length
    arc = 0.1 * dist if arc is None else arc
    u = (t - (t_hit - dur)) / dur

    def P(v): return p0.lerp(p1, v) + Vector((0, 0, arc * 4 * v * (1 - v)))
    b = D["balls"][slot]; tr = D["trails"][slot]
    if 0.0 <= u < 1.0:
        q = P(u); show(b, True); b.location = q; b.scale = (size, size, size)
        if trail:
            q0 = trail_tail(S, P, u, 0.45)
            if (q - q0).length > 0.05:
                show(tr, True); place_between(tr, q0, q, 0.42 * size * 0.7)
    elif trail and 1.0 <= u < 1.0 + 0.1 / dur:
        k = 1 - (u - 1.0) * dur / 0.1
        q = P(1.0); q0 = trail_tail(S, P, 1.0, 0.45 * k)
        if (q - q0).length > 0.05:
            show(tr, True); place_between(tr, q0, q, 0.42 * size * 0.7 * k)
    if burst and 0.0 <= t - t_hit < 0.42:
        tau = t - t_hit
        n = (p0 - p1).normalized() if spray_dir is None else Vector(spray_dir).normalized()
        D["sprays"][slot % 2].at(t, t_hit, p1, n * 3.0 + Vector((0, 0, 2.6)), spread=2.6 * bsize, life=0.42, size=0.2 * bsize)
        bo = D["bursts"][slot % 2]
        k = (eout(tau / 0.07) if tau < 0.07 else max(0.0, 1 - (tau - 0.07) / 0.28)) * 0.95 * bsize
        if k > 0.02:
            camp = S.camera.matrix_basis.translation
            d = camp - p1
            k *= max(1.0, d.length * 0.075)
            show(bo, True)
            bo.location = p1 + d.normalized() * min(1.4, 0.9 + 0.03 * d.length)
            bo.rotation_quaternion = d.to_track_quat('-Y', 'Z') @ Quaternion((0, 1, 0), tau * 2.0 + slot)
            bo.scale = (k, k, k)
    return u


def trail_tail(S, P, u, span):
    """Tail of the white trail: at most `span` of the path and ~3.5 units long, never closer than 3 units to the lens."""
    camp = S.camera.matrix_basis.translation
    q = P(u); v = max(0.0, u - span)
    for _ in range(12):
        q0 = P(v)
        if (q - q0).length <= 3.5 and (q0 - camp).length >= 3.0: break
        v = v + (u - v) * 0.25
    return P(v)


def knock(o, base, t, t_hit, vel, spin=(6, 4, 0), g=14.0, ground=0.25, slow=1.0):
    """o (local/world loc = base[0], rot = base[1]) flies off at t_hit, lands on z = ground."""
    loc0, rot0 = base
    o.rotation_mode = 'XYZ'
    if t < t_hit:
        o.location = loc0.copy(); o.rotation_euler = rot0.copy(); return 0.0
    tau = (t - t_hit) * slow
    v = Vector(vel)
    p = loc0 + v * tau + Vector((0, 0, -0.5 * g * tau * tau))
    land = None
    if p.z < ground:
        a, b_, c = -0.5 * g, v.z, loc0.z - ground
        disc = b_ * b_ - 4 * a * c
        land = (-b_ - math.sqrt(max(0.0, disc))) / (2 * a)
        p = loc0 + v * land + Vector((0, 0, -0.5 * g * land * land)); p.z = ground
    tt = tau if land is None else land
    o.location = p
    o.rotation_euler = (rot0[0] + spin[0] * tt, rot0[1] + spin[1] * tt, rot0[2] + spin[2] * tt)
    return tau


def pov_throw(S, t, t_hit, target, dur=0.2, side="R", slot=0, aim=True, arc=None, bsize=1.0, idle_t=None):
    """Both POV hands: the aim hand points ahead, the throw hand cocks, throws (release at t_hit - dur), follows through."""
    sg = 1 if side == "R" else -1
    tau = t - (t_hit - dur)
    rest, cock, fwd = (0.55, -0.8, 3.7), (0.66, -0.4, 3.1), (0.24, -0.55, 4.5)

    def L3(a, b, u): return tuple(lerp(a[i], b[i], u) for i in range(3))
    if tau < -0.16: q = rest
    elif tau < 0.0: q = L3(rest, cock, ease((tau + 0.16) / 0.16))
    elif tau < 0.09: q = L3(cock, fwd, eout(tau / 0.09))
    elif tau < 0.34: q = L3(fwd, rest, ease((tau - 0.09) / 0.25))
    else: q = rest
    hand = screen_pt(S, sg * q[0], q[1], q[2])
    pov_place(S, side, hand)
    other = "L" if side == "R" else "R"
    wob = 0.02 * math.sin(t * 7)
    pov_place(S, other, screen_pt(S, -sg * 0.5, -0.72 + wob, 3.8))
    hb = D["povball"][side]
    if tau < 0.0 or tau > 0.3:
        show(hb, True); hb.location = hand + (screen_pt(S, sg * q[0], q[1] + 0.05, q[2] + 0.4) - hand)
    else:
        show(hb, False)
    rel = screen_pt(S, sg * cock[0], cock[1], cock[2] + 0.4)
    return fly(S, t, t_hit, rel, target, dur, arc, slot, bsize=bsize)


# =============================================================================== moods
MOODS = {
    "day": dict(sun=(3.0, "#FFF1DC", (52, 0, -28)), bg=("#C4DAF2", 0.75), sky=("#EAF2FB", "#86B4E8"),
                fill={"sqd": 1.0, "std": 1.0}, key=(105, "#FFF6EC"), emit={"win": 0.12, "lamps": 0.0, "str": 0.25, "porch": 0.0, "nbr": 0.0},
                bloom=0.0, sepia=0.0),
    "night": dict(sun=(0.75, "#9DB4FF", (55, 0, 160)), bg=("#2C3A78", 0.6), sky=("#6E88D6", "#2C3C8E"),
                  fill={"sqn": 1.0}, key=(230, "#EEF0FF"), emit={"win": 1.0, "lamps": 1.0, "str": 1.0}, bloom=0.7, sepia=0.0),
    "starlit": dict(sun=(1.0, "#BFCBFF", (55, 0, 160)), bg=("#3A4A8C", 0.75), sky=("#7C96E0", "#34479C"),
                    fill={"sqn": 1.25}, key=(210, "#FFF0DA"), emit={"win": 1.0, "lamps": 1.0, "str": 1.2}, bloom=0.8, sepia=0.0),
    "dusk": dict(sun=(0.8, "#C7B8FF", (60, 0, 35)), bg=("#46508F", 0.6), sky=("#E6A0B6", "#2A3274"),
                 fill={"by": 1.0}, key=(170, "#FFE8E0"), emit={"win": 1.0, "porch": 1.0, "nbr": 1.0}, bloom=0.45, sepia=0.0),
    "room": dict(sun=(1.2, "#FFF1DC", (52, 0, -28)), bg=("#F0E2C8", 0.55), sky=("#EAF2FB", "#86B4E8"),
                 fill={"rm": 1.0, "rmout": 1.0}, key=(115, "#FFF2E4"), emit={"win": 0.12, "rmstr": 1.0}, bloom=0.25, sepia=0.0),
    "sepia": dict(sun=(3.2, "#FFD9A0", (60, 0, -40)), bg=("#E8D2B0", 0.8), sky=("#F8E8C8", "#E0BE8E"),
                  fill={"fb": 1.0}, key=(120, "#FFE8C8"), emit={"win": 0.1, "porch": 0.4, "nbr": 0.4}, bloom=0.2, sepia=1.0),
}


def setmood(k): D["mood"] = k


def levels(t):
    T = D["T"]
    L = {}
    tl = clamp((t - (T["lit"] - 0.02)) / 0.14)
    L["tree"] = tl
    sp = T["starpop"]
    L["star"] = 0.14 * tl if t < sp else 1.0 + 0.8 * math.exp(-(t - sp) * 3)
    L["bagglow"] = tl if t < sp else 0.0
    L["halo"] = 0.0 if t < sp else 1.0
    L["starl"] = 0.0 if t < sp else 1.0
    for k in range(5):
        L[f"gb{k}"] = 0.12 if t < T["r5"][k] else 1.0 + 1.5 * math.exp(-(t - T["r5"][k]) * 6)
    L["truck"] = 0.6 + 0.4 * (math.sin(t * 9) > 0)
    return L


def apply_mood(t):
    M = MOODS[D["mood"]]
    E, sc, sr = M["sun"]
    s = D["sun"]; s.data.energy = E; s.data.color = srgb(sc); s.rotation_euler = tuple(math.radians(a) for a in sr)
    D["bg"].inputs[0].default_value = (*srgb(M["bg"][0]), 1); D["bg"].inputs[1].default_value = M["bg"][1]
    a, b = D["skym"]; a.default_value = (*srgb(M["sky"][0]), 1); b.default_value = (*srgb(M["sky"][1]), 1)
    for k, lst in D["lights"].items():
        for (l, e) in lst:
            l.data.energy = e * M["fill"].get(k, 0.0)
    L = levels(t)
    for g in set(D["grp"]) | set(D["glt"]):
        power(g, M["emit"].get(g, 1.0) * L.get(g, 1.0))
    D["keyp"] = D.get("keyp_override") or M["key"][0]
    D["key"].data.color = srgb(M["key"][1])
    set_comp(M["bloom"], M["sepia"])
    # star halo pops in and turns
    sp = D["T"]["starpop"]
    k = 0.0 if t < sp else back((t - sp) / 0.35)
    D["halo"].scale = (k, k, k) if k > 0 else (0.001, 0.001, 0.001)
    D["halo"].rotation_euler = (0, t * 0.4, 0)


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
    if D.get("inroom"):
        lp.x = clamp(lp.x, RX - 11.0, RX + 11.0); lp.y = clamp(lp.y, -5.5, 9.3); lp.z = clamp(lp.z, 1.0, 9.3)
    k.location = lp
    k.rotation_euler = (tg - lp).to_track_quat('-Z', 'Y').to_euler()
    k.data.size = max(2.0, dist * 0.5)
    k.data.energy = D["keyp"] * (max(dist, 5.0) / 10.0) ** 2


# =============================================================================== per-frame state
HIDE = ("pyramid", "ginger", "knit", "yarnball", "drop", "yarn", "stopwatch", "tshovel", "snowcap")


def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.at(1000 + i * 30, 1000, 0); c.pose(); c.face(D["defface"].get(c.name, "neutral")); show(c.root, True)
    for i, d in enumerate(D["dogs"]):
        d.at(1000 + i * 30, 1300, 0); d.pose()
    for k in HIDE:
        o = D[k]; o.parent = None; o.location = (0, 0, -80); o.scale = (1, 1, 1); show(o, False)
    for o in D["pile"] + D["yarnlegs"] + D["yarnline"] + list(D["hb"].values()) + D["balls"] + D["trails"] + D["bursts"] + D["notes"] + D["flyhats"]:
        show(o, False)
    for o in D["hb"].values(): o.parent = None
    for s in D["sprays"] + [D["truck_spray"]]: s.hide()
    for bits in D["confetti"]:
        for o, *_ in bits: o.hide_render = True
    D["rain"].root.location = (0, 0, -200)
    show_pov(False)
    for o in D["povball"].values(): show(o, False)
    D["flakes"].on(False)
    show(D["chairs"], False)
    D["gchair"].location = (0, 0, -80)
    D["glasses"].location = (0, 0, 0)
    jc = D["jcap"]; jc.parent = D["jay"].headpiv; jc.location = (0, 0, 1.3); jc.rotation_euler = (0, 0, 0); show(jc, True)
    for o in (D["sbell"], D["fbbell"], D["wreath"], D["sign"], D["stsign"], D["lever"]):
        o.rotation_euler = (0, 0, 0)
    for o in D["gbells"]: o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, 0)
    D["flag"].rotation_euler = (math.radians(90), 0, 0)
    show(D["switch"], False)
    show(D["sq_snowman"]["root"], True); show(D["yard_snowman"]["root"], True)
    for w in D["wheels"]: w.rotation_euler = (0, 0, 0)
    D["tgt"] = None; D["keyp_override"] = None; D["inroom"] = False; D["snowfall"] = None
    sky_states(t)


def sky_states(t):
    """Time-driven props: snowmen pieces, the bag, the can/mitten/bucket, flags (independent of the shot)."""
    T = D["T"]
    sm = D["sq_snowman"]
    hb = sm["base"][sm["hat"].name]
    if t < T["r4"][0] - 6.0:
        knock(sm["hat"], hb, t, -0.04, (2.4, -2.0, 6.5), spin=(5, 7, 2), g=24, ground=0.4)
    else:
        sm["hat"].location = hb[0].copy(); sm["hat"].rotation_euler = hb[1].copy()
    s2 = D["yard_snowman"]
    pieces = [s2["hat"], s2["arms"][0], s2["arms"][1], s2["btn"][0], s2["btn"][1]]
    vels = [(0.8, 1.5, 7.0), (-3.4, 1.8, 4.5), (3.4, 1.8, 4.5), (-1.0, 3.0, 3.5), (1.2, 3.2, 3.0)]
    for k, o in enumerate(pieces):
        knock(o, s2["base"][o.name], t, T["r3"][k], vels[k], spin=(6, 5, 3), ground=0.3)
    s2["btn"][2].location = s2["base"][s2["btn"][2].name][0]
    # the bag
    bp = D["bag"]; r4 = T["r4"]
    n = sum(1 for x in r4[:4] if t >= x)
    tilt = 0.0
    for k in range(4):
        if t >= r4[k]: tilt += 10.0 * (1 + 0.5 * math.exp(-(t - r4[k]) * 14) * math.sin((t - r4[k]) * 40))
    bp.location = D["bag_base"].copy()
    if t < r4[4]:
        bp.rotation_euler = (0, math.radians(-tilt), 0)
    else:
        tau = t - r4[4]
        sl = eout(tau / 0.35)
        fall = max(0.0, tau - 0.2)
        bp.location = D["bag_base"] + Vector((3.2 * sl + 1.2 * fall + 0.8 * math.sin(fall * 2.2), -1.0 * fall, -min(24.0, 2.6 * fall + 1.4 * fall * fall * 0.3)))
        bp.rotation_euler = (math.radians(10 * math.sin(fall * 3)), math.radians(-40 - 60 * sl - 8 * math.sin(fall * 2.5)), math.radians(15 * math.sin(fall * 1.7)))
    D["tag"].rotation_euler = (math.radians(12 * math.sin(t * 2.3)), math.radians(8 * math.sin(t * 1.7)), 0)
    # can on the fence post (refrain 2), mitten/bucket (refrain 1)
    knock(D["can"], (Vector((CANP[0], CANP[1], 2.3)), Euler((0, 0, 0))), t, T["r2"][0], (2.5, 3.5, 4.5), spin=(7, 4, 2), ground=0.36)
    knock(D["mitten"], (Vector((SX - 10.0, 12.4, 2.75)), Euler((0, 0, 0))), t, T["r1"][3], (-2.2, 2.6, 4.0), spin=(8, 5, 1), ground=0.15)
    knock(D["bucket"], (Vector((SX + 10.0, 12.4, 2.75)), Euler((0, 0, 0))), t, T["r1"][4], (2.4, 2.8, 4.2), spin=(6, 7, 1), ground=0.35)
    # mailbox flag pops up (refrain 1)
    if t >= T["r1"][0]:
        D["flag"].rotation_euler = (math.radians(90 * (1 - back((t - T["r1"][0]) / 0.18))), 0, 0)
    # swings / wobbles
    def swing(o, th, amp=28, k=3.0, f=11, axis=0):
        if t >= th:
            a = math.radians(amp) * math.exp(-(t - th) * k) * math.sin((t - th) * f)
            e = [0, 0, 0]; e[axis] = a; o.rotation_euler = e
    swing(D["stsign"], T["r1"][1], 7, 2.5, 13, 1)
    swing(D["sbell"], T["r2"][1], 34, 1.4, 9, 0)
    swing(D["sign"], T["r2"][3], 9, 2.5, 14, 0)
    swing(D["fbbell"], T["two"] - 0.05, 34, 1.6, 10, 0)
    if t >= T["r2"][2]:
        D["wreath"].rotation_euler = (0, math.radians(720 * eout((t - T["r2"][2]) / 1.2)), 0)
    for k, o in enumerate(D["gbells"]):
        if t >= T["r5"][k]:
            o.rotation_euler = (math.radians(30) * math.exp(-(t - T["r5"][k]) * 2.5) * math.sin((t - T["r5"][k]) * 12), 0, 0)
    if t >= T["lit"] - 0.12:
        D["lever"].rotation_euler = (math.radians(-55 * eout((t - T["lit"] + 0.12) / 0.12)), 0, 0)
    else:
        D["lever"].rotation_euler = (math.radians(30), 0, 0)


# =============================================================================== cast helpers
def toby_at(x, y, yaw=0, face="neutral", z=0.0):
    c = D["toby"]; c.at(x, y, yaw, z); c.face(face); return c


def dancer_at(t, x, y, yaw=0, z=0.0, speed=1.0, style=None):
    dj = D["dj"]; dj.at(x, y, yaw, z); dj.dance(t, style=style, speed=speed); return dj.c


def hold_ball(c, side="L", key="TL", s=1.0):
    o = D["hb"][key]; show(o, True); o.parent = c.shL if side == "L" else c.shR
    o.location = (0, 0, -2.3); o.scale = (s, s, s)
    return o


def pyramid_at(x, y):
    o = D["pyramid"]; show(o, True); o.location = (x, y, 0.42)


def knit(c, t, speed=1.0, grow=0.6, seated=True):
    """Grandma knitting at blur speed: arms jitter, needles cross back and forth, sweater hangs from them."""
    j = speed
    c.pose(armL=(52 + 7 * math.sin(t * 41 * j), -17 + 5 * math.sin(t * 33 * j)), armR=(52 + 7 * math.sin(t * 41 * j + 2.1), -17 + 5 * math.sin(t * 29 * j + 1)),
           legL=88 if seated else 0, legR=88 if seated else 0, head=(0, 16 + 2 * math.sin(t * 3), 0), bob=0.015 * math.sin(t * 30 * j))
    hl, hr = c.hand("L", 1.95), c.hand("R", 1.95)
    kp = D["knit"]; show(kp, True); kp.location = (hl + hr) / 2 + Vector((0, 0, -0.1))
    kp.rotation_euler = (0, 0, c.root.rotation_euler.z)
    for i, n in enumerate(D["needles"]):
        ph = t * 38 * j + i * 1.7
        sg = 1 if i % 2 else -1
        n.rotation_euler = (math.radians(10 * math.sin(ph)), math.radians(sg * (28 + 18 * math.sin(ph))), math.radians(sg * 12))
        n.location = (0.25 * math.sin(ph * 0.5) * (i < 2), -0.25, 0.1)
        show(n, i < 2 or speed > 0.6)
    g = clamp(grow)
    D["sweater"].scale = (max(0.2, g), 1, max(0.15, g))
    D["sweater"].location = (0, -0.1, -0.15 - 0.45 * max(0.15, g))


def pile_at(x, y, z, n, yaw=0):
    for i, o in enumerate(D["pile"]):
        if i < n:
            show(o, True); o.location = (x + 0.06 * math.sin(i * 2.1), y + 0.05 * math.cos(i * 1.7), z + 0.16 + i * 0.3)
            o.rotation_euler = (0, 0, math.radians(yaw + 9 * math.sin(i * 1.9)))


def gma_chair(t, x, y, z, yaw, speed=1.0, grow=0.6, face="smug"):
    g = D["gma"]
    g.sit(x, y, yaw, seat=z + 1.75 - 0.125 + 0.15)
    g.face(face)
    knit(g, t, speed, grow)
    return g


def jay_sing(t, c=None, mode="sing", notes=True):
    c = c or D["jay"]
    s = math.sin(t * 5)
    if mode == "sing":
        c.idle(t, 3, 0.5, armL=(40, -34), armR=(60 + 30 * max(0, s), 70 + 15 * max(0, s)), head=(6 * math.sin(t * 2), -10, 6 * s))
        c.face("sleepy" if int(t * 3) % 3 else "talk")
    elif mode == "high":
        c.idle(t, 3, 0.4, armL=(55, -36), armR=(150, 40), head=(0, -22, 0), bob=0.25 + 0.05 * math.sin(t * 30))
        c.face("shocked")
    elif mode == "proud":
        c.idle(t, 3, 0.4, armR=(165, 18), armL=(165, 18), head=(0, -18, 0), bob=0.15)
        c.face("grin")
    if notes:
        hp = c.head_pos(0.8, -0.3)
        for i, n in enumerate(D["notes"][:3]):
            ph = (t * 0.7 + i / 3) % 1.0
            show(n, True)
            n.location = hp + Vector((0.6 + 1.8 * ph + 0.25 * math.sin(ph * 9 + i), -0.4, 0.4 + 2.6 * ph))
            n.rotation_euler = (0, math.radians(15 * math.sin(ph * 6 + i)), math.radians(c.root.rotation_euler.z * 57.3))
            sc = 1.0 + 0.3 * math.sin(ph * math.pi)
            n.scale = (sc, sc, sc)
    return c


def cap_pop(t, t_hit, c=None, catch_t=None, slow=1.0):
    """Jay's cap flies off his head at t_hit (cap only). With catch_t it lands back in his right hand."""
    c = c or D["jay"]
    jc = D["jcap"]
    if t < t_hit: return
    tau = (t - t_hit) * slow
    hp = c._chain(c.root, c.hip, c.neck, c.headpiv) @ Vector((0, 0, 1.3))
    yaw = c.root.rotation_euler.z
    back_dir = Vector((math.sin(yaw), -math.cos(yaw), 0)) * -1
    if catch_t is not None and t >= catch_t:
        jc.parent = c.shR; jc.location = (0, 0, -2.25); jc.rotation_euler = (math.radians(90), 0, 0)
        return
    p = hp + back_dir * 0.9 * tau + Vector((0.5 * tau, 0, 6.0 * tau - 6.0 * tau * tau))
    if catch_t is not None:
        u = clamp((t - (catch_t - 0.35)) / 0.35)
        p = p.lerp(c.hand("R", 2.25), ease(u))
    jc.parent = None; jc.location = p
    jc.rotation_euler = (tau * 9, tau * 3, yaw + tau * 5)


def arms_crossed(c, t, seed=0, head=(0, 0, 0), bob=0.0):
    c.idle(t, seed, 0.25, armL=(76, -46), armR=(68, -46), head=head, bob=bob)


def shrug(c, t, seed=0):
    k = 0.5 + 0.5 * math.sin(t * 4 + seed)
    c.idle(t, seed, 0.2, armL=(25 + 10 * k, 32 + 10 * k), armR=(25 + 10 * k, 32 + 10 * k), head=(0, -4, 10 * math.sin(t * 2 + seed)), bob=0.06 * k)


def cheer(c, t, seed=0):
    ph = t * 3.2 + seed * 0.7
    s = abs(math.sin(ph))
    c.pose(armL=(160 + 10 * math.sin(ph * 2), -14), armR=(160 - 10 * math.sin(ph * 2), -14), legL=10 * s, legR=-10 * s,
           head=(0, -12, 6 * math.sin(ph)), bob=0.5 * s)
    c.root.location.z = 0.45 * s
    c.face("grin" if seed % 2 else "happy")


# ---- the night crowd (facing the tree). Torso gap >= 2.2 everywhere.
NIGHT = [("c9", -9.4, 10.4), ("mom", -4.7, 10.4), ("toby", 0.0, 10.4), ("jay", 4.7, 10.4), ("c10", 9.4, 10.4),
         ("c11", -7.05, 6.8), ("c1", -2.35, 6.8), ("c2", 2.35, 6.8), ("c5", 7.05, 6.8)]


def who(k):
    if k.startswith("c"): return D["crowd"][int(k[1:])]
    return D[k]


def night_crowd(t, mode="watch", skip=(), look=None):
    for i, (k, x, y) in enumerate(NIGHT):
        if k in skip: continue
        c = who(k)
        if mode == "cheer":
            c.at(x, y, 180 + 12 * math.sin(t * 2 + i)); cheer(c, t, i); continue
        if mode == "turn":
            tx, ty = look or (0.0, 16.4)
            c.at(x, y, yaw_to(x, y, tx, ty) if (x, y) != (tx, ty) else 180)
        else:
            c.at(x, y, 180 + (8 if i % 2 else -8))
        pitch = {"watch": -26, "ohno": -32, "turn": 2, "stand": -6}.get(mode, -20)
        c.idle(t, i, 0.3, armL=(10, 4), armR=(10, 4), head=(0, pitch, 0))
        if mode == "ohno": c.face(("worried", "shocked", "sad")[i % 3])
        elif mode == "turn": c.face(("shocked", "worried")[i % 2])
        else: c.face(("happy", "grin", "neutral")[i % 3])
    # Grandma in her folding chair in the front row
    g = D["gma"]
    if "gma" not in skip:
        g.sit(GN[0], GN[1], 180, seat=1.75 - 0.125 + 0.1)
        D["gchair"].location = (GN[0], GN[1] - 0.25, 0); D["gchair"].rotation_euler = (0, 0, math.pi)
        g.face("smug")
        knit(g, t, 1.0, 0.5)


# =============================================================================== shots
def make_shots(S):
    T = D["T"]; sp = S.span
    shots = []

    def shot(t0, fn): shots.append((t0, fn))
    r1, r2, r3, r4, r5 = T["r1"], T["r2"], T["r3"], T["r4"], T["r5"]

    def snowfall(center=None, speed=1.0): D["snowfall"] = (center, speed)

    # ---------------------------------------------------------------- shared set-ups
    def day_square(t, chairs=False, dancer=True):
        setmood("day"); snowfall()
        show(D["chairs"], chairs)
        if dancer: dancer_at(t, DJS[0], DJS[1], 0, z=STZ)

    def stage_show(t, gma=True, jay="sing", speed=1.0, grow=None, notes=True):
        if gma:
            gma_chair(t, GCH[0], GCH[1], STZ, 0, speed, grow if grow is not None else 0.35 + 0.5 * ((t * 0.5) % 1.0))
            pile_at(GCH[0] + 2.9, GCH[1] - 0.4, STZ, 5, 10)
        if jay:
            j = D["jay"]; j.at(JAYP[0], JAYP[1], 0, STZ)
            jay_sing(t, j, jay, notes)

    def night_square(t, star=False, dancer=(6.2, 22.6, STZ)):
        setmood("starlit" if star else "night"); snowfall()
        if dancer: dancer_at(t, dancer[0], dancer[1], 0, z=dancer[2])
        show(D["switch"], True)
        show(D["sq_snowman"]["root"], False)
        D["gchair"].location = (GN[0], GN[1] - 0.25, 0); D["gchair"].rotation_euler = (0, 0, math.pi)

    # ================= HOOK 0.00-3.52: the town's talents behind, Toby forrest (over-the-shoulder trick shot)
    def hook_toby(t, night=False, toss_t=None):
        c = toby_at(3.4, 7.8, -8)
        pyramid_at(1.6, 6.4)
        hold_ball(c, "L", "TL")
        if toss_t is None:              # frame 0: follow-through of a no-look throw over the shoulder
            u = clamp((t + 0.3) / 0.5)
            c.pose(armR=(lerp(198, 186, eout(u)), lerp(14, 8, u)), armL=(48, -12), head=(0, 2, 0))
        else:
            u = clamp((t - toss_t) / 0.22)
            arm = lerp(40, 196, eout(u))
            c.idle(t, 1, 0.25, armR=(arm, lerp(-10, 12, u)), armL=(48, -12), head=(0, 2, 0))
            if t < toss_t: hold_ball(c, "R", "TR")
        c.face("neutral")
        return c

    def hook_wide(S, t, night=False, t0=0.0, t1=1.6, toss_t=None):
        if night:
            night_square(t, star=True, dancer=(DJS[0], DJS[1], STZ))
            show(D["sq_snowman"]["root"], True); show(D["switch"], False); D["gchair"].location = (0, 0, -80)
        else:
            day_square(t)
        stage_show(t, gma=True, jay="sing")
        c = hook_toby(t, night, toss_t)
        if not night:
            sm = D["sq_snowman"]["root"]
            fly(S, t, -0.04, c.hand("R", 2.2) + Vector((0, 0, 0.6)), sm.location + Vector((0, 0.2, 5.9)), 0.34, 2.4, 0, bsize=1.1,
                spray_dir=(0.3, -1, 0.2))
        cam(S, t, t0, t1, (2.0, -2.0, 7.5), (1.7, -0.8, 7.2), (-1.0, 18.0, 4.0), (-0.9, 18.0, 4.2), lens=24, shake=0.012)
    shot(0.0, lambda S, t: hook_wide(S, t))

    def hook_stage(S, t):
        day_square(t)
        stage_show(t, gma=True, jay="sing")
        cam(S, t, 1.56, 2.36, (-1.0, 6.4, 6.4), (-0.6, 7.6, 6.2), (0.0, 22.6, 5.0), (0.0, 22.6, 5.2), lens=24, shake=0.012)
    shot(1.56, hook_stage)

    def hook_cu(S, t, night=False, t0=2.34, t1=3.38, toss_t=None):
        if night: night_square(t, star=True, dancer=(DJS[0], DJS[1], STZ)); stage_show(t, gma=True, jay="sing")
        else: day_square(t); stage_show(t, gma=True, jay="sing", notes=False)
        c = toby_at(3.4, 7.8, -8)
        pyramid_at(1.6, 6.4)
        if toss_t is None:
            lift = ramp(t, 3.05, 3.35)
            hold_ball(c, "R", "TR")
            c.idle(t, 1, 0.2, armR=(lerp(40, 150, lift), lerp(-6, 10, lift)), armL=(10, 4), head=(0, lerp(4, -2, lift), 0))
        else:
            hold_ball(c, "L", "TL")
            u = clamp((t - toss_t) / 0.22)
            if t < toss_t: hold_ball(c, "R", "TR")
            c.idle(t, 1, 0.2, armR=(lerp(40, 196, eout(u)), lerp(-6, 12, u)), armL=(48, -12), head=(0, 3, 0))
        c.face("neutral")
        hp = c.head_pos()
        cam(S, t, t0, t1, hp + Vector((1.4, -7.4, -0.6)), hp + Vector((1.0, -5.6, -0.4)), hp + Vector((0.2, 0, -0.2)), lens=30, shake=0.015)
    shot(2.34, lambda S, t: hook_cu(S, t))

    # ================= REFRAIN 1: POV on Toby's street – five different things, one per SPLAT
    X = SX
    R1 = [((X + 1.0, 8.8, 4.6), Vector((X + 3.6, 12.82, 3.05))),          # mailbox (flag pops)
          ((X + 8.0, 9.0, 4.6), Vector((X + 15.0, 13.92, 7.75))),           # street sign blade
          ((X - 2.0, 4.2, 4.5), Vector((X - 6.2, 8.4, 6.35))),             # birdhouse roof
          ((X - 6.4, 9.0, 4.6), Vector((X - 10.0, 12.3, 3.1))),           # mitten on the fence post
          ((X + 6.4, 9.0, 4.6), Vector((X + 10.0, 12.3, 3.1)))]           # bucket on the fence post

    def street(t):
        setmood("day"); snowfall()
        dancer_at(t, X + 13.0, 7.4, -30)

    def rf1(S, t, k):
        street(t)
        pos, tg = R1[k]
        kick = bump(t, r1[k], 10, 0.12)
        C(S, Vector(pos) + (tg - Vector(pos)).normalized() * 0.4 * kick * 3, look_at_high(pos, tg, 0.16), 24, (-4, 5, -3, 6, -5)[k], 0.02 + kick, t * 3)
        show_pov(True)
        pov_throw(S, t, r1[k], tg, 0.2, "R", k % 2)
    cuts1 = [r1[0] - 0.14] + [x - 0.11 for x in r1[1:]]
    for k in range(5):
        shot(cuts1[k], lambda S, t, k=k: rf1(S, t, k))

    # ================= MOM1 4.64-6.33: Mom on the porch with her perfect gingerbread house
    def mom_porch(t, shake_t=None):
        m = D["mom"]; m.at(X + 1.9, 3.6, 180, 0.45)
        sh = 0.0
        if shake_t is not None and t >= shake_t:
            sh = 22 * math.sin((t - shake_t) * 14) * math.exp(-(t - shake_t) * 2.2)
        m.idle(t, 2, 0.2, armL=(58, -24), armR=(58, -24), head=(sh, 4, 0))
        m.face("determined" if shake_t is not None and t >= shake_t - 0.3 else "neutral")
        g = D["ginger"]; show(g, True)
        hl, hr = m.hand("L", 2.0), m.hand("R", 2.0)
        g.location = (hl + hr) / 2 + Vector((0, 0.3, -0.05)); g.rotation_euler = (0, 0, math.pi)
        return m

    def m1(S, t):
        street(t)
        dancer_at(t, X - 3.6, 3.4, 160, z=0.45)
        m = mom_porch(t, T["not1"] - 0.05)
        cam(S, t, 4.62, 6.30, (X + 5.6, 12.6, 5.0), (X + 4.6, 10.8, 4.8), (X + 0.6, 3.6, 3.8), (X + 1.0, 3.6, 4.0), lens=24, shake=0.015)
    shot(4.62, m1)

    # ================= SHOW 6.33-7.99: wide square, chairs, banner; tilt up to the bagged star
    def chair_carriers(t):
        for i, (x0, y0, x1, y1) in ((6, (-8.0, 1.6, -5.2, 4.6)), (7, (6.0, 0.6, 3.8, 4.4))):
            u = clamp((t - 6.2) / 2.0)
            c = D["crowd"][i]; x, y = lerp(x0, x1, u), lerp(y0, y1, u)
            c.at(x, y, yaw_to(x0, y0, x1, y1))
            c.walk(t * 1.6 + i * 0.3, 0.7, arms=False)
            c.pose(armL=(70, -14), armR=(70, -14), legL=c.lgL.rotation_euler.x * -57.3, legR=c.lgR.rotation_euler.x * -57.3)
            c.face("happy")
    def s1(S, t):
        day_square(t, chairs=True)
        chair_carriers(t)
        for i, (x, y) in enumerate(((-5.6, 11.2), (5.6, 8.0))):
            c = D["crowd"][8 + i]; c.at(x, y + 1.3, 180); c.idle(t, i, 0.4, head=(0, -16, 0))
        stage_show(t, gma=True, jay="sing", notes=False)
        cam(S, t, 6.30, 7.08, (-5.0, -1.4, 6.4), (-4.2, -0.2, 6.2), (-1.0, 18.0, 4.0), (-0.6, 18.0, 4.8), lens=24, shake=0.012)
    shot(6.30, s1)

    def s2(S, t):
        day_square(t, chairs=True)
        stage_show(t, gma=True, jay="sing", notes=False)
        u = ramp(t, 7.10, 7.85)
        cam(S, t, 7.08, 7.97, (2.0, 14.0, 6.0), (1.6, 16.0, 9.0), (0.4, 30.0, 12.0), (0.0, 40.0, 29.8), lens=lerp(26, 40, u), shake=0.01)
    shot(7.08, s2)

    # ================= TALENTS 7.99-12.56
    def t1(S, t):
        day_square(t, chairs=True)
        g = gma_chair(t, GCH[0], GCH[1], STZ, 0, 1.25, clamp((t - 7.9) / 1.35))
        n = 4 + (1 if t >= T["minute"] + 0.05 else 0)
        pile_at(GCH[0] + 2.9, GCH[1] - 0.4, STZ, n, 10)
        # finished sweater drops onto the pile on "minute"
        td = T["minute"] - 0.25
        if td <= t < T["minute"] + 0.05:
            u = clamp((t - td) / 0.3)
            o = D["drop"]; show(o, True)
            o.location = Vector((GCH[0] + 0.6, GCH[1] - 1.6, STZ + 3.0)).lerp(Vector((GCH[0] + 2.9, GCH[1] - 0.4, STZ + 0.16 + 4 * 0.3)), ein(u))
            o.rotation_euler = (math.radians(30 * (1 - u)), 0, math.radians(10))
        sw = D["crowd"][1]; sw.at(GCH[0] - 3.6, 16.6, 25)
        nod = 12 * math.sin((t - T["minute"]) * 14) * math.exp(-(t - T["minute"]) * 3) if t >= T["minute"] else 0
        sw.idle(t, 1, 0.2, armR=(118, 8), head=(0, -18 + nod, 0)); sw.face("shocked" if t >= T["minute"] else "neutral")
        o = D["stopwatch"]; show(o, True); o.parent = sw.shR; o.location = (0, -0.2, -2.25); o.rotation_euler = (math.radians(90), 0, 0)
        stage_show(t, gma=False, jay="sing", notes=False)
        hp = g.head_pos()
        cam(S, t, 7.97, 10.02, hp + Vector((3.2, -8.6, -0.2)), hp + Vector((2.6, -6.6, -0.6)), hp + Vector((1.2, 0, -1.4)), hp + Vector((1.0, 0, -1.3)),
            lens=30, shake=0.012)
    shot(7.97, t1)

    def t3(S, t):
        day_square(t, chairs=True)
        stage_show(t, gma=True, jay="sing")
        j = D["jay"]
        cam_face(S, t, j, 6.6, 34, 10.02, 10.88, push=0.9, up=0.5, side=1.8, dz=-0.2)
    shot(10.02, t3)

    def t4(S, t):
        day_square(t, chairs=True, dancer=False)
        dj = dancer_at(t, DJS[0], DJS[1], 0, z=STZ)
        g = clamp((t - 10.6) / 1.6)
        o = D["snowcap"]; show(o, True); o.parent = dj.headpiv; o.location = (0, 0, 1.3 + 0.5 * g)
        o.scale = (1.15, 1.15, 0.6 + 1.6 * g)
        sh = D["crowd"][2]; sh.at(DJS[0] + 3.0, DJS[1] - 1.4, 65, STZ)
        ph = t * 3.0
        sh.idle(t, 2, 0.2, armR=(40 + 30 * math.sin(ph), -20), armL=(40 + 30 * math.sin(ph), 10), head=(0, 14, 0))
        sh.face("neutral")
        s = D["tshovel"]; show(s, True); s.parent = sh.shR; s.location = (0, 0, -2.0); s.rotation_euler = (math.radians(30), 0, 0)
        stage_show(t, gma=True, jay=None)
        hp = dj.head_pos()
        cam(S, t, 10.88, 12.42, hp + Vector((-2.6, -10.0, -0.6)), hp + Vector((-1.2, -6.4, 0.6)), hp + Vector((1.2, 0, -1.6)), hp + Vector((0, 0, 0.2)),
            lens=28, lens1=34, shake=0.012)
    shot(10.88, t4)

    # ================= REFRAIN 2: rehearsal – can / bell / wreath / sign / Jay's cap
    def rehearsal(t):
        day_square(t, chairs=True)
        stage_show(t, gma=True, jay=None)
        j = D["jay"]; j.at(JAYP[0], JAYP[1], 0, STZ)
        if t < r2[4]:
            jay_sing(t, j, "sing", notes=False)
        else:
            jay_sing(t, j, "high", notes=False); cap_pop(t, r2[4], j, catch_t=T["higher"] + 0.25, slow=0.32 if t < sp("hits")[0] else 0.28)
        c = toby_at(AISLE[0], AISLE[1], 180, "neutral")
        c.idle(t, 1, 0.2)
        return c
    eye = Vector((AISLE[0] + 0.3, AISLE[1] - 0.2, 4.4))
    jcapP = lambda: D["jay"]._chain(D["jay"].root, D["jay"].hip, D["jay"].neck, D["jay"].headpiv) @ Vector((0, 0, 1.45))

    def rf2(S, t, k):
        rehearsal(t)
        show(D["toby"].root, False)
        kick = bump(t, r2[k], 10, 0.12)
        if k == 0:                                   # POV: the tin can
            tg = Vector((CANP[0], CANP[1], 2.75))
            C(S, eye, look_at_high(eye, tg, 0.1), 36, -4, 0.02 + kick, t * 3); show_pov(True); pov_throw(S, t, r2[0], tg, 0.2, "R", 0)
        elif k == 1:                                 # CU: the bell rings, trail comes in from the left
            tg = D["sbell"].location + Vector((0, -0.62, -0.75))
            p = tg + Vector((-1.2, 4.6, -1.2))
            C(S, p, tg + Vector((0, 0, -1.3)), 32, 4, 0.02 + kick, t * 3)
            fly(S, t, r2[1], tg + Vector((4.5, -6.5, -1.5)), tg, 0.2, 0.6, 1)
        elif k == 2:                                 # POV: the wreath
            tg = WRP + Vector((0.3, -0.3, 0.3))
            C(S, eye, tg + Vector((0, 0, -1.3)), 30, 5, 0.02 + kick, t * 3); show_pov(True); pov_throw(S, t, r2[2], tg, 0.2, "L", 0)
        elif k == 3:                                 # CU: the sign wobbles
            tg = Vector((SIGNP[0] - 0.5, SIGNP[1] - 0.24, 4.9))
            p = tg + Vector((-3.8, -6.0, 0.2))
            C(S, p, tg + Vector((0, 0, -0.5)), 32, -5, 0.02 + kick, t * 3)
            fly(S, t, r2[3], tg + Vector((-6.5, -7.0, -2.0)), tg, 0.2, 0.7, 1)
        else:                                        # CU Jay: the cap (only the cap) pops off mid note
            j = D["jay"]; hp = j.head_pos()
            tg = jcapP()
            C(S, hp + Vector((-2.2, -6.0, 0.2)), hp + Vector((0, 0, -1.0)), 34, 3, 0.02 + kick, t * 3)
            fly(S, t, r2[4], hp + Vector((-5.0, -7.5, -1.5)), tg + Vector((0, 0.2, 0.35)), 0.2, 0.8, 0, bsize=0.45, spray_dir=(-0.3, 0.2, 1))
    cuts2 = [r2[0] - 0.13] + [x - 0.11 for x in r2[1:]]
    for k in range(5):
        shot(cuts2[k], lambda S, t, k=k: rf2(S, t, k))

    # ================= HITS 13.66-17.49: slow replays
    def h1(S, t):                                    # the can tumbles in slow motion
        rehearsal(t)
        ts = r2[0] + (t - 13.55) * 0.22
        knock(D["can"], (Vector((CANP[0], CANP[1], 2.3)), Euler((0, 0, 0))), ts, r2[0] - 0.02, (2.5, 3.5, 4.5), spin=(7, 4, 2), ground=0.36)
        D["sprays"][0].at(ts, r2[0] - 0.02, Vector((CANP[0], CANP[1], 2.9)), (0, -1.5, 2.6), spread=2.0, life=0.5, size=0.2)
        p = D["can"].location
        cam(S, t, 13.55, 14.48, p + Vector((-1.6, -5.0, 0.6)), p + Vector((-1.2, -4.4, 0.7)), p + Vector((0, 0, 0.2)), lens=30, shake=0.01)
    shot(13.55, h1)

    def h2(S, t):                                    # the bell swings, rings
        rehearsal(t)
        b = D["sbell"]
        th = r2[1] + 0.25
        a = math.radians(34) * math.exp(-(t - 14.4) * 0.6) * math.sin((t - 14.4) * 4.5 + 1.2)
        b.rotation_euler = (a, 0, 0)
        p = b.location + Vector((0, 0, -0.8))
        cam(S, t, 14.48, 15.14, p + Vector((2.6, -4.6, -0.6)), p + Vector((2.2, -4.0, -0.5)), p + Vector((0, 0, -0.2)), lens=32, shake=0.012)
    shot(14.48, h2)

    def h3(S, t, t0, t1):                            # Jay mid song, cap flipping up (slow), then the higher note
        rehearsal(t)
        j = D["jay"]
        if t < T["he"]:
            jay_sing(t, j, "sing", notes=False); j.face("talk")
            c_t = r2[4] + 0.12 + (t - 15.14) * 0.14
            cap_pop(c_t, r2[4], j)
            hp = j.head_pos()
            cam(S, t, t0, t1, hp + Vector((1.8, -6.4, 0.6)), hp + Vector((1.4, -5.4, 0.8)), hp + Vector((0, 0, 0.6)), lens=32, shake=0.012)
        else:
            jay_sing(t, j, "high", notes=True)
            cap_pop(t, T["he"] - 0.5, j, catch_t=T["higher"] + 0.3)
            hp = j.head_pos()
            cam(S, t, t0, t1, hp + Vector((-1.4, -7.6, 0.2)), hp + Vector((-1.1, -6.4, 0.2)), hp + Vector((0.0, 0, -0.8)), lens=30, shake=0.012)
    shot(15.14, lambda S, t: h3(S, t, 15.14, 16.30))
    shot(16.30, lambda S, t: h3(S, t, 16.30, 17.47))

    # ================= TRIES 17.49-21.19
    def room(t):
        setmood("room"); D["inroom"] = True
        dancer_at(t, RX - 6.0, 17.5, 0)

    def couch_toby(t):
        c = toby_at(RX - 6.2, 6.6, 0, "neutral")
        c.sit(RX - 6.2, 6.6, 0, seat=2.225, armL=(36, -14), armR=(36, -14), head=(0, 4, 0))
        y = D["yarn"]; show(y, True); y.parent = c.hip; y.location = (0, 0, 0.0)
        for i, o in enumerate(D["yarnlegs"]):
            show(o, True); o.location = c._chain(c.root, c.hip, (c.lgL, c.lgR)[i]) @ Vector((0, 0, -1.0)); o.rotation_euler = (math.radians(90), 0, 0)
        for i, (a, b) in enumerate(((c.hand("R", 1.9), Vector((RX - 2.1, 6.0, 3.3))), (Vector((RX - 4.8, 6.2, 2.7)), Vector((RX - 2.1, 5.0, 3.0))),
                                    (c.hand("L", 1.9), Vector((RX - 9.9, 7.0, 3.3))))):
            o = D["yarnline"][i]; show(o, True); place_between(o, a, b, 0.06)
        kp = D["knit"]; show(kp, True); hl, hr = c.hand("L", 1.95), c.hand("R", 1.95); kp.location = (hl + hr) / 2
        kp.rotation_euler = (0, 0, 0)
        for i, n in enumerate(D["needles"]):
            n.rotation_euler = (0, math.radians((-1) ** i * 35), 0); n.location = (0, -0.25, 0); show(n, i < 2)
        D["sweater"].scale = (0.5, 1, 0.3); D["sweater"].location = (0, -0.1, -0.3)
        return c

    def tr1(S, t):
        room(t)
        c = couch_toby(t)
        g = D["gma"]; g.sit(RX + 5.0, 3.6, -100, seat=1.75 - 0.125 + 0.15, armL=(30, -10), armR=(30, -10), head=(0, 6, 0))
        g.face("smug"); D["glasses"].location = (0, -0.05, -0.12)
        hp = c.head_pos()
        cam(S, t, 17.47, 19.20, (RX - 1.6, -4.4, 6.4), hp + Vector((1.4, -6.0, 0.4)), (RX - 2.6, 5.6, 3.0), hp + Vector((0.3, 0, -1.0)),
            lens=20, lens1=28, shake=0.012)
    shot(17.47, tr1)

    def tr3(S, t):                                   # singing on the porch
        street(t)
        c = toby_at(X - 2.0, 3.8, 180, "talk", 0.45)
        c.idle(t, 1, 0.3, armL=(60, 40 + 10 * math.sin(t * 4)), armR=(60, 40 + 10 * math.sin(t * 4)), head=(0, -14, 6 * math.sin(t * 3)))
        c.face("talk" if int(t * 5) % 2 else "shocked")
        hp = c.head_pos(0.8, -0.3)
        for i, n in enumerate(D["notes"]):
            ph = (t * 0.9 + i / 4) % 1.0
            show(n, True)
            n.location = hp + Vector((-1.6 * ph + 0.5 * math.sin(ph * 11 + i), 0.5, 0.3 + 2.3 * ph))
            n.rotation_euler = (math.radians(25 * math.sin(ph * 13 + i)), math.radians(30 * math.sin(ph * 9)), math.pi)
        hp = c.head_pos()
        cam(S, t, 19.20, 19.95, hp + Vector((1.8, 8.0, -0.4)), hp + Vector((1.4, 6.6, -0.3)), hp + Vector((0, 0, -0.5)), lens=32, shake=0.015)
    shot(19.20, tr3)

    def tr4(S, t):                                   # three dogs howl on the sidewalk
        street(t)
        dancer_at(t, X + 10.2, 16.2, 200, speed=1.3)
        for i, d in enumerate(D["dogs"]):
            d.at(X - 2.6 + i * 2.6, 14.2 + (0.0, 0.6, 0.0)[i], 205 + (-6, 0, 6)[i])
            hw = t >= T["howled"] - 0.15
            d.pose(head=(0, -30 if hw else -6), tail=20 * math.sin(t * 9 + i), ears=-25 if hw else 4, mouth=1.0 if hw else 0.0,
                   eyes="shut" if hw else "open", sit=0.35)
        c = D["crowd"][5]; c.at(X + 4.6, 13.9, 205)
        c.pose(armL=(172, 24), armR=(172, 24), head=(0, 10, 0)); c.face("worried")
        cam(S, t, 19.95, 21.17, (X - 5.2, 20.6, 2.6), (X - 4.6, 19.8, 2.6), (X + 1.0, 14.4, 2.6), (X + 1.2, 14.4, 2.8), lens=26, shake=0.015)
    shot(19.95, tr4)

    # ================= MOM2 21.19-22.29: Mom + Grandma in the doorway, Toby (still in yarn) in front
    def mm(S, t):
        room(t)
        c = couch_toby(t)
        c.face("sad" if t > T["not2"] + 0.2 else "neutral")
        sh = 14 * math.sin((t - T["not2"] + 0.1) * 13) if t >= T["not2"] - 0.1 else 0
        for k, (x, nm) in enumerate(((RX + 4.8, "mom"), (RX + 9.2, "gma"))):
            m = D[nm]; m.at(x, 9.2, 0)
            arms_crossed(m, t, k, head=(sh, 4, 0))
            m.face("determined")
        D["glasses"].location = (0, -0.05, -0.12)
        cam(S, t, 21.17, 22.22, (RX + 6.6, -0.6, 6.2), (RX + 6.8, 0.6, 6.0), (RX + 7.0, 9.2, 4.2), (RX + 7.0, 9.2, 4.2), lens=26, shake=0.012)
    shot(21.17, mm)

    # ================= REFRAIN 3: dusk, alone with the snowman – ONE steady POV shot, one piece per SPLAT
    Y = BX
    def yard(t):
        setmood("dusk"); snowfall()
        dancer_at(t, Y + 7.0, 22.6, 0, z=0.45)

    sm2 = Vector((Y, 8.6, 0))
    TG3 = [sm2 + Vector((0, 0, 6.0)), sm2 + Vector((-1.9, 0, 4.1)), sm2 + Vector((1.9, 0, 4.1)), sm2 + Vector((0, -1.1, 3.85)), sm2 + Vector((0, -1.2, 3.3))]

    def rf3(S, t):
        yard(t)
        eyep = Vector((Y + 0.4, -1.6, 4.5))
        kick = sum(bump(t, x, 12, 0.08) for x in r3)
        C(S, eyep + Vector((0, 0.15 * kick * 5, 0)), Vector((Y, 8.6, 1.8)), 25, 0, 0.02 + kick, t * 3)
        show_pov(True)
        k = min(4, sum(1 for x in r3 if t >= x - 0.1))
        pov_throw(S, t, r3[k], TG3[k], 0.13, "R" if k % 2 == 0 else "L", k % 3, bsize=0.8)
        if k > 0 and t - r3[k - 1] < 0.4:
            fly(S, t, r3[k - 1], TG3[k - 1] - Vector((0, 4, 1)), TG3[k - 1], 0.13, 0.2, (k - 1) % 3, bsize=0.8)
    shot(r3[0] - 0.12, rf3)

    def rf3b(S, t):
        yard(t)
        c = toby_at(Y, -0.6, 180, "neutral")
        c.idle(t, 1, 0.15, armL=(6, 4), armR=(6, 4), head=(0, 16, 0))
        hp = c.head_pos()
        C(S, hp + Vector((0.8, 5.0, -0.2)), hp + Vector((0, 0, -1.2)), 32, 0, 0.01, t)
    shot(r3[4] + 0.1, rf3b)

    # ================= TREE 23.43-26.83: night, the tree lights up – but the star still wears its bag
    def tl1(S, t):
        night_square(t)
        night_crowd(t, "watch")
        c0 = D["crowd"][0]; c0.at(SWP[0] + 1.9, SWP[1] - 0.2, -90)
        pull = clamp((t - (T["lit"] - 0.2)) / 0.15)
        c0.idle(t, 0, 0.2, armR=(lerp(95, 60, pull), lerp(-30, -20, pull)), head=(-20, -4, 0)); c0.face("grin" if t > T["lit"] else "determined")
        u = ramp(t, 23.9, 24.5)
        p = Vector((-1.0, 3.4, 7.4)).lerp(Vector((-1.6, 2.4, 8.4)), u)
        g = Vector((3.0, 22.0, 4.6)).lerp(Vector((0.0, 36.0, 13.0)), u)
        C(S, p, g, lerp(26, 22, u), 0, 0.015, t)
    shot(23.41, tl1)

    def tl3(S, t):
        night_square(t)
        night_crowd(t, "watch")
        cam(S, t, 25.00, 26.10, (2.4, 21.0, 18.0), (1.6, 23.0, 21.5), (0.4, 40, 26.0), (0, 40, 30.4), lens=26, lens1=32, shake=0.01)
    shot(25.00, tl3)

    def tl4(S, t):
        night_square(t)
        night_crowd(t, "ohno")
        cam(S, t, 26.10, 26.80, (1.4, 18.0, 7.4), (1.2, 17.4, 7.2), (-1.6, 10.4, 4.6), (-1.8, 10.4, 4.8), lens=22, shake=0.015)
    shot(26.10, tl4)

    # ================= THREE 26.83-30.85: ladder too short / fire truck stuck / Grandma knits faster
    def l1(S, t):
        night_square(t)
        night_crowd(t, "ohno")
        c = D["crowd"][3]; c.at(9.8, 28.4, 30); shrug(c, t, 3); c.face("worried")
        cam(S, t, 26.80, 28.10, (15.4, 23.4, 3.8), (14.8, 24.0, 5.0), (8.4, 29.6, 4.2), (2.6, 37.0, 21.0), lens=24, shake=0.012)
    shot(26.80, l1)

    def f1(S, t):
        night_square(t)
        for w in D["wheels"]: w.rotation_euler = (0, t * 26, 0)
        D["truck_spray"].at(t, t - ((t * 2.2) % 1.0) / 2.2, Vector((TRUCK[0] + 2.9, TRUCK[1] - 2.0, 0.8)), (2.5, -1.2, 3.0), spread=1.6, life=0.45, size=0.3)
        dr = D["crowd"][4]; dr.at(TRUCK[0] - 5.6, TRUCK[1] - 2.6, -20); shrug(dr, t, 4); dr.face("neutral")
        cam(S, t, 28.10, 29.40, (TRUCK[0] - 3.4, TRUCK[1] - 12.6, 4.6), (TRUCK[0] - 3.2, TRUCK[1] - 11.2, 4.4), (TRUCK[0] - 1.6, TRUCK[1], 2.4), lens=24, shake=0.03)
    shot(28.10, f1)

    def g1(S, t):
        night_square(t)
        night_crowd(t, "watch", skip=("gma",))
        g = D["gma"]; g.sit(GN[0], GN[1], 180, seat=1.75 - 0.125 + 0.1); g.face("determined")
        knit(g, t, 2.2, 0.4 + 0.6 * ((t * 1.3) % 1.0))
        n = min(10, 2 + int((t - 29.4) * 6))
        pile_at(GN[0], GN[1] + 1.3, 2.9, n, 180)
        hp = g.head_pos()
        cam(S, t, 29.40, 30.25, hp + Vector((2.2, 7.0, 0.6)), hp + Vector((1.6, 5.8, 0.3)), hp + Vector((0, 0, -1.2)), lens=30, shake=0.02)
    shot(29.40, g1)

    def g2(S, t):                                    # everyone turns to Toby; he steps forward with a snowball
        night_square(t)
        night_crowd(t, "turn", skip=("toby",), look=(0.9, 16.4))
        u = ramp(t, 30.25, 30.7)
        c = toby_at(lerp(0.0, TP[0], u), lerp(10.4, TP[1], u), 180, "neutral")
        c.walk(t * 1.6, 0.6 * (1 - u))
        hold_ball(c, "R", "TR")
        c.pose(armR=(lerp(20, 60, u), -8), armL=(10, 4), head=(0, -6, 0))
        hp = c.head_pos()
        C(S, hp + Vector((1.6, 7.6, 0.2)), hp + Vector((-0.6, 0, -1.2)), 26, 0, 0.015, t)
    shot(30.25, g2)

    # ================= REFRAIN 4: five throws up at the bag – POV / bag CU / wide arc / POV / bag slides off
    TP = (0.9, 16.4)
    bagP = lambda: wmat(D["bag_mesh"]) @ Vector((0.0, -1.25, 0.1))

    def climb_toby(t, k):
        c = toby_at(TP[0], TP[1], 180, "determined")
        th = r4[k] - 0.22
        u = clamp((t - th) / 0.2)
        c.pose(armR=(lerp(205, 120, eout(u)), 10), armL=(130, -10), head=(0, -34, 0), lean=-6)
        return c

    def rf4(S, t, k):
        night_square(t)
        night_crowd(t, "watch", skip=("toby",))
        kick = bump(t, r4[k], 10, 0.1)
        tg = bagP()
        if k in (0, 3):                              # POV low, looking up the tree, both hands
            show(D["toby"].root, False)
            eyep = Vector((TP[0] + (0.4 if k == 0 else -0.6), TP[1] - 0.2, 4.4))
            C(S, eyep, eyep + Vector((0.0 if k == 0 else 0.3, 10, 9.0)), 22, (3, -4)[k == 3], 0.02 + kick, t * 3)
            show_pov(True); pov_throw(S, t, r4[k], tg, 0.24, "R" if k == 0 else "L", 0, arc=2.0, bsize=1.3)
        elif k == 1 or k == 4:                       # CU of the bag at the top of the tree
            climb_toby(t, k)
            p = STAR + Vector((-4.4, -9.0, -2.4))
            C(S, p, STAR + Vector((0.6, 0, -0.8 if k == 1 else -1.6)), 32, -6 if k == 1 else 5, 0.02 + kick, t * 3)
            fly(S, t, r4[k], STAR + Vector((-2.0, -9.0, -9.0)), tg, 0.24, 1.0, 1, bsize=1.3)
        else:                                        # wide from behind the crowd: the arc goes all the way up
            c = climb_toby(t, k)
            C(S, (-4.4, -2.2, 6.4), (0.0, 30.0, 17.0), 23, 2, 0.015 + kick, t * 3)
            fly(S, t, r4[k], c.hand("R", 2.2), tg, 0.36, 3.5, 0, bsize=1.4)
    cuts4 = [r4[0] - 0.13] + [x - 0.11 for x in r4[1:]]
    for k in range(5):
        shot(cuts4[k], lambda S, t, k=k: rf4(S, t, k))

    # ================= STAR 31.96-34.50: the star lights up, everybody cheers
    def st1(S, t):
        night_square(t, star=True)
        night_crowd(t, "watch", skip=("toby",))
        c = toby_at(TP[0], TP[1], 180, "neutral"); c.idle(t, 1, 0.2, head=(0, -30, 0))
        cam(S, t, 31.85, 32.95, (3.0, 22.0, 15.0), (2.4, 23.6, 17.0), (0.4, 40, 27.0), (0, 40, 29.4), lens=24, shake=0.012)
    shot(31.85, st1)

    def cheer_hats(t, t0):
        for i, h in enumerate(D["flyhats"]):
            u = t - t0 - 0.1 * i
            if u < 0 or u > 1.6: continue
            show(h, True)
            x0, y0 = ((-6.3, 7.2), (2.1, 7.2), (6.3, 13.6))[i]
            h.location = (x0 + 0.6 * u, y0 + 0.4 * u, 6.4 + 9 * u - 7 * u * u)
            h.rotation_euler = (u * 7, u * 5, u * 3)

    def st2(S, t):
        night_square(t, star=True, dancer=(6.6, 15.0, 0.0))
        night_crowd(t, "cheer", skip=("toby",))
        D["rain"].at(t, 1.6, center=(0, 12, 0))
        c = toby_at(TP[0], TP[1], 175, "neutral"); c.idle(t, 1, 0.2, head=(0, -4, 0))   # deadpan in the middle of it
        cheer_hats(t, 32.95)
        hp = c.head_pos()
        cam(S, t, 32.95, 34.48, (-3.4, 21.8, 9.0), hp + Vector((-1.4, 5.6, 1.4)), (0.4, 10.0, 3.6), hp + Vector((-0.2, 0, -1.0)),
            lens=24, lens1=28, shake=0.015)
    shot(32.95, st2)

    # ================= GRANDMA 34.50-37.67: "That's aim." + flashback "since you were two"
    def gr1(S, t):
        night_square(t, star=True)
        night_crowd(t, "stand", skip=("toby",))
        c = toby_at(TP[0], TP[1], -54, "neutral"); c.idle(t, 1, 0.2, head=(0, 8, 0))
        g = D["gma"]; g.pose(armL=(40, -14), armR=(40, -14), legL=88, legR=88, head=(0, -6, 0)); show(D["knit"], False)
        u = ramp(t, T["thats"] - 0.15, T["thats"] + 0.2)
        D["glasses"].location = (0, -0.06 * u, -0.22 * u)
        g.face("smug")
        hp = g.head_pos()
        cam(S, t, 34.48, 36.42, hp + Vector((-2.4, 5.6, 0.5)), hp + Vector((-1.7, 4.0, 0.3)), hp + Vector((0, 0, -0.2)), lens=32, shake=0.012)
    shot(34.48, gr1)

    def gr2(S, t):
        night_square(t, star=True)
        night_crowd(t, "stand", skip=("toby",))
        g = D["gma"]; g.pose(armL=(40, -14), armR=(40, -14), legL=88, legR=88, head=(10, -6, 0)); show(D["knit"], False)
        D["glasses"].location = (0, -0.06, -0.22)
        c = toby_at(TP[0], TP[1], -54, "neutral"); c.idle(t, 1, 0.2, head=(0, 8, 0))
        hp = c.head_pos()
        C(S, (-6.2, 11.2, 7.4), hp + Vector((0.2, 0, -0.6)), 30, 0, 0.012, t)

    def fb(S, t):                                    # flashback: toddler Toby rings a bell with a tiny snowball
        setmood("sepia"); snowfall()
        show(D["yard_snowman"]["root"], False)
        dancer_at(t, Y + 7.0, 22.6, 0, z=0.45)
        g = D["gma"]; g.sit(Y - 4.2, -4.4, 180, seat=1.8 - 0.125 + 0.05); g.face("happy")
        knit(g, t, 0.8, 0.5)
        c = D["tod"]; c.at(Y + 1.6, 4.6, 90); c.face("neutral")
        th = T["two"] - 0.05
        u = clamp((t - (th - 0.42)) / 0.14)
        c.pose(armR=(lerp(190, 100, eout(u)), 6), armL=(30, 10), head=(0, 0, 0))
        if t < th - 0.42:
            o = D["hb"]["tod"]; show(o, True); o.parent = c.shR; o.location = (0, 0, -2.2); o.scale = (0.5, 0.5, 0.5)
        tg = D["fbbell"].location + Vector((0, -0.48, -0.6))
        fly(S, t, th, c.hand("R", 2.2) + Vector((0, 0, 0.3)), tg, 0.42, 1.2, 0, size=0.5, bsize=0.6)
        cam(S, t, 36.42, 37.65, (Y + 8.8, 11.4, 4.2), (Y + 8.0, 10.4, 4.0), (Y + 2.0, 1.0, 2.4), (Y + 2.0, 1.4, 2.4), lens=24, lens1=26, shake=0.01)
    shot(36.42, fb)

    # ================= MOM3 37.67-40.03: "Mom says, okay. That's a talent." – the gingerbread house as a trophy
    MP = (-4.8, 17.0)

    def mo(S, t, t0, t1, which):
        night_square(t, star=True)
        night_crowd(t, "stand", skip=("toby", "mom", "gma"))
        m = D["mom"]; m.at(MP[0], MP[1], yaw_to(MP[0], MP[1], TP[0], TP[1]))
        c = toby_at(TP[0], TP[1], yaw_to(TP[0], TP[1], MP[0], MP[1]), "neutral")
        c.idle(t, 1, 0.2, head=(0, 6, 0))
        g = D["ginger"]
        give = T["thats2"] - 0.1
        if t < T["okay"] - 0.1:
            arms_crossed(m, t, 2, head=(0, 6, 0)); m.face("determined")
        else:
            show(g, True)
            nod = 14 * math.sin((t - T["okay"]) * 10) * math.exp(-(t - T["okay"]) * 2.5)
            u = ramp(t, give, give + 0.4)
            m.idle(t, 2, 0.2, armL=(lerp(46, 66, u), -24), armR=(lerp(46, 66, u), -24), head=(0, 6 + nod, 0)); m.face("smug" if u < 0.5 else "happy")
            hm = (m.hand("L", 2.0) + m.hand("R", 2.0)) / 2
            if u > 0.6:
                c.idle(t, 1, 0.2, armL=(48, -22), armR=(48, -22), head=(0, 10, 0))
                ht = (c.hand("L", 2.0) + c.hand("R", 2.0)) / 2
                g.location = hm.lerp(ht, ease((u - 0.6) / 0.4)) + Vector((0, 0, 0.05))
            else:
                g.location = hm + Vector((0, 0, 0.05))
            g.rotation_euler = (0, 0, m.root.rotation_euler.z + math.pi)
        if which == 2 and t > T["talent3"] - 0.05: c.face("happy")
        if which == 1:
            hp = m.head_pos()
            cam(S, t, t0, t1, hp + Vector((3.8, -3.0, 0.4)), hp + Vector((3.2, -2.4, 0.3)), hp + Vector((0.3, 0, -0.5)), lens=30, shake=0.012)
        else:
            hp = c.head_pos(); mh = m.head_pos()
            cam(S, t, t0, t1, mh + Vector((-0.8, -1.8, 0.9)), mh + Vector((-0.6, -1.6, 0.8)), hp + Vector((0, 0, -0.9)), lens=28, shake=0.012)
    shot(37.65, lambda S, t: mo(S, t, 37.65, 38.95, 1))
    shot(38.95, lambda S, t: mo(S, t, 38.95, 39.92, 2))

    # ================= REFRAIN 5: the finale act – five gold bells, snow confetti, Jay's cap (on purpose this time)
    TS = (-1.2, 23.4)                                # Toby on the stage, facing the tree

    def finale(t, k):
        night_square(t, star=True, dancer=(2.2, 16.0, 0.0))
        night_crowd(t, "cheer", skip=("toby", "jay", "gma"))
        g = D["gma"]; g.sit(GN[0], GN[1], 180, seat=1.75 - 0.125 + 0.1); g.face("happy"); knit(g, t, 1.2, 0.6)
        j = D["jay"]; j.at(5.2, 22.0, -20, STZ)
        if t < r5[4]: jay_sing(t, j, "sing", notes=False)
        else: jay_sing(t, j, "proud", notes=True); cap_pop(t, r5[4], j)
        c = toby_at(TS[0], TS[1], 180, "neutral", STZ)
        th = r5[min(4, k)] - 0.2
        u = clamp((t - th) / 0.18)
        c.pose(armR=(lerp(195, 100, eout(u)), 8), armL=(110, -8), head=(0, -10, 0))
        if k == 4: c.root.rotation_euler.z = math.radians(-120)
        for i, bits in enumerate(D["confetti"]):
            kk = k - i
            if kk >= 0 and t >= r5[kk]:
                p = D["gbells"][min(kk, 4)].location if kk < 4 else jcapP()
                confetti_at(bits, p, clamp((t - r5[kk]) / 0.9), gravity=6.0)
        D["rain"].at(t, 1.4, center=(0, 14, 0))
        return c

    def rf5(S, t, k):
        c = finale(t, k)
        kick = bump(t, r5[k], 10, 0.1)
        if k < 4:
            tg = D["gbells"][k].location + Vector((0, -0.74, -0.95))
        else:
            tg = jcapP()
        if k == 0:                                   # wide from the crowd: Toby on the stage, bell 1
            C(S, (0.0, 2.0, 11.8), (-0.6, 28.0, 5.0), 24, 0, 0.015 + kick, t * 3)
            fly(S, t, r5[0], c.hand("R", 2.2), tg, 0.2, 1.0, 0)
        elif k == 1:                                 # CU of the bells, bell 2
            C(S, tg + Vector((1.4, -5.2, -0.4)), tg + Vector((0.6, 0, -1.2)), 32, -4, 0.02 + kick, t * 3)
            fly(S, t, r5[1], tg + Vector((-1.4, -7.0, -1.2)), tg, 0.2, 0.6, 1)
        elif k == 2:                                 # POV from the stage, both hands, bell 3
            show(c.root, False)
            eyep = Vector((TS[0] + 0.3, TS[1] + 0.2, STZ + 4.4))
            C(S, eyep, look_at_high(eyep, tg, 0.12), 24, 3, 0.02 + kick, t * 3)
            show_pov(True); pov_throw(S, t, r5[2], tg, 0.2, "R", 0)
        elif k == 3:                                 # high crane: the whole square celebrating, bell 4
            C(S, (-9.0, 2.0, 15.0), (0.0, 22.0, 4.0), 22, -3, 0.015 + kick, t * 3)
            fly(S, t, r5[3], c.hand("R", 2.2), tg, 0.2, 0.8, 0)
        else:                                        # CU Jay: cap pops, high note on purpose
            j = D["jay"]; hp = j.head_pos()
            C(S, hp + Vector((-3.6, -6.0, 0.2)), hp + Vector((-0.6, 0, 0.1)), 30, 3, 0.02 + kick, t * 3)
            fly(S, t, r5[4], hp + Vector((-6.5, 1.0, 0.4)), tg + Vector((0, 0.2, 0.35)), 0.2, 0.8, 1, bsize=0.45, spray_dir=(-0.3, 0.2, 1))
    cuts5 = [r5[0] - 0.14] + [x - 0.11 for x in r5[1:]]
    for k in range(5):
        shot(cuts5[k], lambda S, t, k=k: rf5(S, t, k))

    # ================= LOOP 41.17-44.16: mirror of the hook at night, then the no-look toss -> frame 0
    def lp1(S, t):
        hook_wide(S, t, night=True, t0=41.10, t1=42.75, toss_t=99.0)
        D["rain"].at(t, 1.2, center=(0, 12, 0))
        cam(S, t, 41.10, 42.75, (1.7, -0.8, 7.2), (2.0, -2.0, 7.5), (-0.9, 18.0, 4.2), (-1.0, 18.0, 4.0), lens=24, shake=0.012)
    shot(41.10, lp1)

    def lp2(S, t):
        hook_cu(S, t, night=True, t0=42.75, t1=S.total, toss_t=T["aimL"] + 0.1)
        if t >= T["aimL"] + 0.1:
            c = D["toby"]
            fly(S, t, T["aimL"] + 0.75, c.head_pos() + Vector((0.8, 0.6, 1.4)), c.head_pos() + Vector((-3.0, 12.0, 4.0)), 0.6, 1.5, 0, burst=False)
    shot(42.75, lp2)

    shots.sort(key=lambda x: x[0])
    return shots


def frame(S, t):
    reset(S, t)
    fn = D["shots"][0][1]
    for t0, f in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    apply_marks(t)
    sf = D.get("snowfall")
    if sf is not None:
        M = S.camera.matrix_basis
        fwd = M.to_3x3() @ Vector((0, 0, -1))
        cen = M.translation + fwd * 15.0
        cen.z = M.translation.z - 7.0
        D["flakes"].at(t, cen, 1.1)
    apply_mood(t)
    apply_key()
