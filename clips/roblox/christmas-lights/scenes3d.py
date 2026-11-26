"""Christmas lights – 3D scenes (Agent 2, Animator). Shot list with times: ANIMATOR.md.

World layout (studs, +z up).
  ST  The street (night)  main road y 15..25 along x, sidewalks y 13..15 / 25..27.
      Near side (fronts at y = 2.25, facing +y): TOBY'S HOUSE x -12..12 – its inside IS the living room set –,
      yard y 2..13 (pine, bushes under the window, mailbox, outdoor socket right of the door), neighbours x = -32 / 32.
      Far side (fronts at y = 36, facing -y): five houses x = -40 -20 0 20 40. x = 0 is the PARTY HOUSE
      (warm bulb swags to two poles, speaker, crowd on the lawn y 29..34, picket fence y 27.6).
      Backyard behind Toby's house (y < -14): fence + the Dancer, seen through the living room's back window.
  LR  Living room (inside Toby's house) x -12..12, y -14..2, ceiling z 10. Couch (Mom sits sideways, foot up on a pillow
      with an ice pack), front window x -11..-3, front door x 3.6..8.4 (open), back window above the couch,
      kitchen corner with the FRIDGE (x 6.8..10.2) at the back wall.
Fixed cast: Toby ("I"), Jay, Dancer (ALWAYS dancing somewhere). Mom, the dog and 10 townies are this clip's extras.
LIGHTS: every light belongs to a power group (D["grp"] materials + D["glt"] lamps): one call switches a whole house
on/off (the blackout, one house per BLING). Pops (D["pops"]) snap decorations on with overshoot + squash and a
sparkle star (D["spk"]). A compositor bloom makes the bulbs glow. Lights are never round a neck: the dog wears
hoops round its body, Jay and the Dancer wear sashes + arm wraps.
"""
from blox import *
from cast import Toby, Jay, Dancer, Townie, dance
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, Quaternion

D = {}
GREEN, MUSTARD, SKIN = "#2F7A47", "#E0A526", "#F5CDA6"
ASPH, CONC = "#30343E", "#A3A19B"
XMAS = ("#FF2A2A", "#22D45A", "#FFB81F", "#2F7BFF")
POPC = ("#FF2A2A", "#22D45A", "#FFB81F", "#2F7BFF", "#FFF2D6")     # BLING colours: red green gold blue white
WARMB = ("#FFD9A0", "#FFE8C0")
FY = 36.0                                   # far house fronts
HXS = (-40.0, -20.0, 0.0, 20.0, 40.0)       # far houses (x = 0: the party house)
FW = (-11.0, -3.0, 2.2, 7.8)                # front window hole x0 x1 z0 z1
FD = (3.6, 8.4, 0.0, 7.6)                   # front door hole
BW = (-8.6, -3.6, 5.0, 8.6)                 # back window hole
MOMP = (-9.35, -6.5)                        # Mom on the couch (sideways, facing +x)
TK = (-2.0, 9.4)                            # Toby kneeling in the yard
DG = (1.7, 8.9)                             # the dog in the yard
DJY = (-6.1, -20.5)                         # Dancer in the backyard
SOCK = Vector((11.25, 2.3, 2.7))            # outdoor socket


# =============================================================================== small helpers
def bx(x0, x1, y0, y1, z0, z1, m, bev=0.0, name="b"):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bev, name=name)


def uniq(hexcol, rough=0.45, emit=0.0):
    return mat(hexcol, rough, emit=emit).copy()


def set_emit(m, e):
    b = m.node_tree.nodes["Principled BSDF"]
    if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = e


def set_mat_col(m, hexcol):
    b = m.node_tree.nodes["Principled BSDF"]
    c = (*srgb(hexcol), 1)
    b.inputs["Base Color"].default_value = c
    if "Emission Color" in b.inputs: b.inputs["Emission Color"].default_value = c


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


def frame_hole(x0, x1, z0, z1, y, col="#FFFFFF", th=0.3, name="wframe"):
    p = [bx(x0 - th, x1 + th, y - 0.2, y + 0.2, z0 - th, z0, col, 0.03), bx(x0 - th, x1 + th, y - 0.2, y + 0.2, z1, z1 + th, col, 0.03),
         bx(x0 - th, x0, y - 0.2, y + 0.2, z0, z1, col, 0.03), bx(x1, x1 + th, y - 0.2, y + 0.2, z0, z1, col, 0.03)]
    return join(p, name)


def wmat(o):
    """World matrix from matrix_basis chain (no depsgraph update needed; parents set without inverse)."""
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
    """Compositor glare (bloom) so every bulb glows. Blender 5 compositing node group; falls back silently."""
    try:
        sc = bpy.context.scene
        ng = bpy.data.node_groups.new("bloom", "CompositorNodeTree")
        sc.compositing_node_group = ng
        N = ng.nodes; L = ng.links
        rl = N.new("CompositorNodeRLayers"); gl = N.new("CompositorNodeGlare"); out = N.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        gl.inputs["Type"].default_value = "Bloom"
        gl.inputs["Threshold"].default_value = 1.0
        gl.inputs["Strength"].default_value = 0.75
        gl.inputs["Size"].default_value = 0.6
        L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], out.inputs[0])
        sc.render.use_compositing = True
    except Exception as e:
        print("[christmas-lights] no bloom:", e)


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy)); return l


def C(S, p, g, lens=30, roll=0.0, shake=0.0, t=0.0):
    p = Vector(p)
    if D.get("inroom"):
        p.x = clamp(p.x, -11.3, 11.3); p.y = clamp(p.y, -13.3, 1.3); p.z = clamp(p.z, 0.5, 9.4)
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


# =============================================================================== power groups + light strings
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
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        D["ico"] = ([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return D["ico"]


def lights_mesh(bulbs, mats, name, wires=(), r=0.14, wire_r=0.03, stretch=1.35, parent=None, wire_col="#1E3A24"):
    """One object: bulbs [(centre, material index, radius|None)] + wires [polyline]. Origin = bbox centre."""
    IV, IF = _ico()
    verts, faces, fm, sm = [], [], [], []
    for (c, mi, rr) in bulbs:
        b = len(verts); rr = rr or r
        verts += [(c[0] + v.x * rr, c[1] + v.y * rr, c[2] + v.z * rr * stretch) for v in IV]
        faces += [[b + i for i in f] for f in IF]; fm += [mi] * len(IF); sm += [True] * len(IF)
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
                faces.append([b + i, b + j, b + 4 + j, b + 4 + i]); fm.append(wi); sm.append(False)
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for m in mats: me.materials.append(m)
    me.materials.append(mat(wire_col, 0.6))
    me.polygons.foreach_set("material_index", fm); me.polygons.foreach_set("use_smooth", sm); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if verts:
        lo = Vector([min(v[i] for v in verts) for i in range(3)]); hi = Vector([max(v[i] for v in verts) for i in range(3)])
        cc = (lo + hi) / 2; me.transform(Matrix.Translation(-cc)); o.location = cc
    if parent is not None: o.parent = parent
    return o


def along(pts, step, sag=0.0, sub=10, phase=0.5):
    """Dense polyline through pts (sagging between points) + bulb positions every `step` along it."""
    pts = [Vector(p) for p in pts]
    dense = []
    for a, b in zip(pts, pts[1:]):
        n = max(2, int(sub * max(1.0, (b - a).length / 4)))
        for i in range(n):
            u = i / n; q = a.lerp(b, u); q.z -= sag * math.sin(math.pi * u); dense.append(q)
    dense.append(pts[-1].copy())
    out = []; nxt = step * phase; acc = 0.0
    for q0, q1 in zip(dense, dense[1:]):
        L = (q1 - q0).length
        while L > 0 and nxt <= acc + L:
            out.append(q0.lerp(q1, (nxt - acc) / L)); nxt += step
        acc += L
    return dense, out


def string(lines, group, cols=XMAS, step=0.75, sag=0.0, r=0.15, emit=2.4, off=(0, 0, -0.12), name="str", parent=None,
           wire=True, start=0):
    """Light string(s) along polylines -> one object (materials of power group `group`)."""
    mats = [gm(group, c, emit) for c in cols]
    bulbs, wires, k = [], [], start
    for pts in lines:
        dense, bp = along(pts, step, sag)
        for p in bp:
            bulbs.append((p + Vector(off), k % len(cols), r)); k += 1
        if wire: wires.append(dense)
    return lights_mesh(bulbs, mats, name, wires, r=r, parent=parent)


def scatter(points, group, cols=XMAS, r=0.15, emit=2.4, name="net", parent=None, stretch=1.0):
    mats = [gm(group, c, emit) for c in cols]
    return lights_mesh([(Vector(p), i % len(cols), r) for i, p in enumerate(points)], mats, name, (), r=r, parent=parent, stretch=stretch)


def star_mesh(R, r, th, m, name, points=5):
    """Flat star in the x/z plane (faces -y), thickness th along y. Origin = centre."""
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
    o = mesh_obj(verts, faces, m, name)
    return o


# =============================================================================== pops + sparkles
def add_pop(o, t_on, t_off=None, spark=1.0, dur=0.16, sp=None):
    """o snaps on at t_on (overshoot + squash) and stays until t_off. spark = sparkle size (0 = none)."""
    D["pops"].append(dict(o=o, t=t_on, off=t_off, dur=dur, base=o.scale.copy()))
    show(o, False)
    if spark: D["spk"].append((t_on, sp if sp is not None else o, spark))


def apply_pops(t):
    for p in D["pops"]:
        o = p["o"]
        on = t >= p["t"] and (p["off"] is None or t < p["off"])
        show(o, on)
        if not on: continue
        u = (t - p["t"]) / p["dur"]
        s = back(u) if u < 1 else 1.0
        w = math.sin(math.pi * clamp(u / 1.8)) if u < 1.8 else 0.0
        b = p["base"]
        o.scale = (b[0] * s * (1 + 0.14 * w), b[1] * s * (1 + 0.14 * w), b[2] * s * (1 - 0.18 * w))


def make_sparkles(n=10):
    m = mat("#FFF4C8", 0.3, emit=12.0)
    D["spool"] = []
    for i in range(n):
        o = star_mesh(1.0, 0.22, 0.03, m, f"spark{i}", points=4); o.rotation_mode = 'QUATERNION'
        o.hide_render = True
        D["spool"].append(o)


def apply_sparkles(S, t):
    camp = S.camera.matrix_basis.translation
    act = sorted([(t - t0, src, size) for (t0, src, size) in D["spk"] if 0 <= t - t0 < 0.34], key=lambda a: a[0])
    for i, o in enumerate(D["spool"]):
        if i >= len(act):
            o.hide_render = True; continue
        a, src, size = act[i]
        p = wmat(src).translation if hasattr(src, "matrix_basis") else Vector(src)
        u = a / 0.34
        s = size * (math.sin(math.pi * u) ** 0.6) * 0.95
        d = camp - p
        if d.length < 1e-3: o.hide_render = True; continue
        q = d.to_track_quat('-Y', 'Z') @ Quaternion((0, 1, 0), u * 1.4)
        o.location = p + d.normalized() * 0.45
        o.rotation_quaternion = q; o.scale = (s, s, s); o.hide_render = False


# =============================================================================== build
def build(S):
    global D
    D = S.data
    D.update(skym=[], lights={}, grp={}, gm={}, glt={}, pops=[], spk=[])
    sun, area = lighting("night")
    area.data.energy = 0.0
    D["sun"] = sun
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    world_sky()
    bpy.context.scene.camera.data.clip_start = 0.05
    D["T"] = times(S)
    build_ground(); build_house(); build_far(); build_room()
    build_cast(); build_pov(); make_sparkles()
    build_house_lights(); build_far_lights(); build_deco(); build_cast_lights()
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    bloom()
    D["shots"] = make_shots(S)
    n = len(bpy.data.objects)
    print(f"[christmas-lights] objects: {n}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}  shots: {len(D['shots'])}", flush=True)


def times(S):
    W = S.wt

    def words(b): return [x["s"] for x in next(sc for sc in S.scenes if sc["beat"] == b)["words"]]
    T = {f"r{i}": words(f"refrain{i}") for i in range(1, 6)}
    T.update(
        im=W("i'm", 1, "hook"), dog0=W("dog", 1, "hook"),
        ankle=W("ankle", 1, "why"), so1=W("so", 1, "why"), my1=W("my", 1, "why"), job=W("job", 1, "why"),
        practice=W("practice", 1, "mom1"), first=W("first", 1, "mom1"),
        tdog=W("the", 1, "train"), tfridge=W("the", 2, "train"), then=W("then", 1, "train"),
        jthe=W("the", 1, "jay"), now=W("now", 1, "jay"), blinks=W("blinks", 1, "jay"),
        every1=W("every", 1, "house"), wall=W("wall", 1, "house"), every2=W("every", 2, "house"),
        window=W("window", 1, "house"), the_roof=W("the", 2, "house"), roof=W("roof", 1, "house"), twice=W("twice", 1, "house"),
        plugged=W("plugged", 1, "plug"), tin=W("in", 1, "plug"), dark=W("dark", 1, "plug"),
        everybody=W("everybody", 1, "party"), mad=W("mad", 1, "party"),
        one=W("one", 1, "turn"), so2=W("so", 1, "turn"), split=W("split", 1, "turn"),
        every3=W("every", 1, "town"), house3=W("house", 1, "town"), lit=W("lit", 1, "town"), then2=W("then", 1, "town"),
        decorating=W("decorating", 1, "town"),
        guy=W("guy", 1, "dancer"), decorated=W("decorated", 1, "dancer"), himself=W("himself", 1, "dancer"),
        best=W("best", 1, "dancer"),
        mom3=W("mom", 1, "loop"), start=W("start", 1, "loop"), dogL=W("dog", 1, "loop"))
    return T


# ------------------------------------------------------------------------------- ground, street, backdrops
def build_ground():
    floor((420, 340), (0, 0, 0.0), "#4C7A45")
    join([bx(-210, 210, 15, 25, 0, 0.12, ASPH)], "road")
    join([box((2.4, 0.3, 0.03), (x, 20.0, 0.13), "#E8D06A", 0.0) for x in range(-150, 151, 6)], "dashes")
    sw = [bx(-210, 210, 13, 15, 0, 0.14, CONC), bx(-210, 210, 25, 27, 0, 0.14, CONC), bx(4.6, 7.4, 2.25, 13, 0, 0.08, CONC),
          bx(2.8, 9.2, 2.25, 4.6, 0, 0.18, "#B9B2A6", 0.03)]
    sw += [bx(hx - 1.2, hx + 1.2, 27, FY, 0, 0.08, CONC) for hx in HXS]
    sw += [bx(x - 1.2, x + 1.2, 2.25, 13, 0, 0.08, CONC) for x in (-32, 32)]
    join(sw, "sidewalks")
    # street lamps (power group "lamps")
    lp, lb = [], []
    lm = gm("lamps", "#FFE2B0", 3.0)
    for (x, y) in ((-20, 13.6), (20, 13.6), (-13, 26.4), (29, 26.4)):
        sg = 1 if y < 20 else -1
        lp += [cyl(0.2, 9.0, (x, y, 4.5), "#2E3440", 8, 0.0), box((0.25, 1.6, 0.25), (x, y + sg * 0.7, 8.9), "#2E3440", 0.03),
               box((1.0, 1.0, 0.45), (x, y + sg * 1.4, 8.8), "#2E3440", 0.06)]
        lb.append(box((0.8, 0.8, 0.12), (x, y + sg * 1.4, 8.55), lm, 0.02))
        glight("lamps", point_light((x, y + sg * 1.4, 8.0), "#FFC98A", 700, 0.8))
    join(lp, "lamp_posts"); join(lb, "lamp_bulbs")
    # moon + far tree line + back rows (cheap)
    D["moon"] = ball(8.0, (-70, 240, 105), mat("#FFF4D6", 0.4, emit=5.0), name="moon")
    T = []
    rs = random.Random(4)
    for y0, xs in ((58, range(-110, 111, 9)), (-38, range(-90, 91, 8))):
        for x in xs:
            s = rs.uniform(1.0, 1.6)
            T.append(cyl(0.45 * s, 2.0 * s, (x, y0 + rs.uniform(-3, 3), 1.0 * s), "#4A3424", 8, 0.0))
            for j, (r, z) in enumerate(((2.8, 3.0), (2.1, 5.0), (1.3, 6.8))):
                T.append(cone(r * s, 0.0, 2.6 * s, (x, y0, z * s), "#24503A", 10))
    join(T, "treeline")
    # backyard fence behind Toby's house (seen through the back window)
    F = [bx(x - 0.4, x + 0.4, -30.2, -29.9, 0, 4.2 + 0.3 * (x % 2), "#B98A5A", 0.03) for x in range(-20, 21)]
    F += [bx(-20.5, 20.5, -30.0, -29.7, 2.8, 3.2, "#A8794A", 0.02)]
    join(F, "backfence")
    addlight("back", point_light((DJY[0] + 1.5, DJY[1] + 3.0, 7.5), "#FFC890", 700, 1.2))
    addlight("back", area_light((DJY[0], DJY[1] + 9, 10), (DJY[0], DJY[1], 3), 900, 8, "#B8C6FF"))
    # night fills
    addlight("street", area_light((0, -4, 40), (0, 18, 0), 22000, 80, "#8FA6E8"))
    addlight("street", area_light((0, 46, 22), (0, 22, 2), 6000, 40, "#FFC890"))
    addlight("moon", area_light((-10, 60, 40), (0, 12, 0), 16000, 60, "#6F8BE0"))
    addlight("moon", area_light((0, -20, 30), (0, 14, 2), 10000, 60, "#5A72C8"))


def home(xc, yf, w, h, wall, roof, face, group, d=10.0, door="#5A3A22", name="home"):
    """Generic house (fronts at yf; face=-1 faces -y, +1 faces +y). Windows/glow in power group `group`."""
    yc = yf - face * d / 2
    P = [box((w, d, h), (xc, yc, h / 2), wall, 0.05), gable(xc, yc, w + 1.2, d + 1.6, h - 0.3, 3.4, roof)]
    fy = yf + face * 0.08
    P.append(box((2.0, 0.3, 3.6), (xc, fy, 1.8), door, 0.05))
    wm = gm(group, "#FFE3A0", 2.0)
    Wn = []
    for sx in (-1, 1):
        Wn.append(box((2.4, 0.25, 2.0), (xc + sx * w * 0.3, fy, h * 0.55), wm, 0.03))
        P.append(box((2.8, 0.4, 0.25), (xc + sx * w * 0.3, fy + face * 0.06, h * 0.55 - 1.1), "#FFFFFF", 0.03))
    join(P, name); join(Wn, name + "_win")
    glight(group, point_light((xc, yf + face * 3.5, h * 0.5), "#FFC27A", 260, 1.5))
    return dict(xc=xc, yf=yf, w=w, h=h, face=face, d=d, yc=yc)


def build_far():
    D["houses"] = {}
    cols = (("#F28B82", "#7A3B3B"), ("#8EC5FF", "#2F4A7A"), None, ("#B7E4A0", "#3E6B3A"), ("#D7B5FF", "#5A3A7A"))
    for k, hx in enumerate(HXS):
        if k == 2: continue
        w_, r_ = cols[k]
        D["houses"][f"h{k}"] = home(hx, FY, 14, 9 + (k % 2), w_, r_, -1, f"h{k}", name=f"house{k}")
    D["houses"]["nL"] = home(-32, 2.25, 14, 9, "#FFE08A", "#A0522D", 1, "nL", name="houseL")
    D["houses"]["nR"] = home(32, 2.25, 14, 9, "#9EE6E0", "#2F6A6A", 1, "nR", name="houseR")
    # back rows (dark, cheap)
    P = []
    for x in range(-120, 121, 22):
        if abs(x) < 50: continue
        P.append(box((14, 10, 9), (x, 41, 4.5), "#7A86A8", 0.05)); P.append(gable(x, 41, 15.2, 11.6, 8.7, 3.2, "#4A3A4A"))
        P.append(box((14, 10, 9), (x, -3, 4.5), "#A8927A", 0.05)); P.append(gable(x, -3, 15.2, 11.6, 8.7, 3.2, "#4A3A4A"))
    join(P, "farrow")
    # ---- the PARTY HOUSE (x = 0): two storeys, big glowing windows, open door, swags to two poles, speaker
    w, h, d = 16.0, 12.0, 10.0
    P = [box((w, d, h), (0, FY + d / 2, h / 2), "#FFC48A", 0.05), gable(0, FY + d / 2, w + 1.2, d + 1.6, h - 0.3, 3.8, "#8A4A2A")]
    P += [box((2.4, 0.3, 4.0), (0, FY + 0.1, 2.0), "#5A3A22", 0.05)]
    pw = gm("party", "#FFC8E8", 2.6)
    Wn = []
    for sx in (-1, 1):
        for z in (3.4, 8.6):
            Wn.append(box((3.6, 0.25, 2.6), (sx * 4.6, FY - 0.08, z), pw, 0.03))
            P.append(box((4.0, 0.4, 0.25), (sx * 4.6, FY - 0.14, z - 1.42), "#FFFFFF", 0.03))
    Wn.append(box((2.0, 0.2, 3.6), (0, FY - 0.15, 1.8), gm("party", "#FFD9A0", 2.2), 0.02))
    join(P, "partyhouse"); join(Wn, "party_win")
    D["houses"]["h2"] = dict(xc=0.0, yf=FY, w=w, h=h, face=-1, d=d, yc=FY + d / 2)
    poles = [cyl(0.18, 7.8, (sx * 9.8, 28.8, 3.9), "#3A3A44", 8, 0.0) for sx in (-1, 1)]
    join(poles, "partypoles")
    sw = []
    for (a, b) in (((-7.5, 35.7, 11.2), (-9.8, 28.8, 7.7)), ((-2.6, 35.7, 11.2), (-9.8, 28.8, 7.7)),
                   ((2.6, 35.7, 11.2), (9.8, 28.8, 7.7)), ((7.5, 35.7, 11.2), (9.8, 28.8, 7.7)), ((-9.8, 28.8, 7.7), (9.8, 28.8, 7.7))):
        sw.append([a, b])
    D["swags"] = string(sw, "party", WARMB, step=0.85, sag=1.0, r=0.17, emit=4.5, name="swags")
    glight("party", point_light((0, 31.5, 8.0), "#FFB070", 1600, 2.0))
    glight("party", point_light((-5, 30, 4.0), "#FF6FD0", 500, 1.0))
    glight("party", point_light((5, 30, 4.0), "#6FD8FF", 500, 1.0))
    sp, cones = speaker((12.8, 34.6, 0), 0.9, 200)
    D["cones"] = cones
    # picket fence (left part plain, right part gets the zigzag in `town`)
    F = []
    for xa, xb in ((-9.6, -1.4), (1.4, 9.6)):
        x = xa
        while x <= xb + 1e-3:
            F.append(bx(x - 0.22, x + 0.22, 27.5, 27.75, 0, 2.0, "#F2EEE6", 0.03)); x += 0.8
        F += [bx(xa - 0.2, xb + 0.2, 27.42, 27.5, 0.6, 0.85, "#E6E0D4"), bx(xa - 0.2, xb + 0.2, 27.42, 27.5, 1.45, 1.7, "#E6E0D4")]
    join(F, "fence")
    # party-lawn tree (pine) + bushes at the party house front
    T = [cyl(0.5, 2.0, (-12.6, 31.5, 1.0), "#5A3A22", 10, 0.0)]
    for r, z in ((2.8, 3.2), (2.1, 5.2), (1.3, 7.0)):
        T.append(cone(r, 0.0, 2.6, (-12.6, 31.5, z), "#2F6B45", 12))
    join(T, "ptree")
    B = [ball(1.2, (x, 35.3, 0.75), "#3F6B3A", sx=1.5, sz=0.8) for x in (-4.6, 4.6)]
    join(B, "pbush")


# ------------------------------------------------------------------------------- Toby's house (outside)
def build_house():
    EXT, ROOF, TRIM, WIN_IN = "#BCCDE0", "#6B3B34", "#FFFFFF", "#F3E2C0"
    wall_holes(2.0, -12.25, 12.25, 10.0, [FW, FD], WIN_IN, EXT, -1, "wall_front")
    wall_holes(-14.0, -12.25, 12.25, 10.0, [BW], WIN_IN, EXT, 1, "wall_back")
    for sx, nm in ((-1, "wall_side_l"), (1, "wall_side_r")):
        join([bx(sx * 12.0 - 0.125, sx * 12.0 + 0.125, -13.75, 1.75, 0, 10.0, WIN_IN)], nm + "_in")
        join([bx(sx * 12.25 - 0.125, sx * 12.25 + 0.125, -14.25, 2.25, 0, 10.0, EXT)], nm + "_out")
    bx(-12.4, 12.4, -14.4, 2.4, 10.0, 10.35, "#FFF6E6", name="ceiling")
    gable(0, -6.0, 25.6, 17.6, 10.2, 4.0, ROOF, name="t_roof")
    P = [bx(-12.8, 12.8, 2.3, 2.6, 9.7, 10.25, TRIM, 0.03), bx(-12.8, 12.8, -14.6, -14.3, 9.7, 10.25, TRIM, 0.03)]
    P += [bx(-12.45, -12.2, 2.0, 2.45, 0, 10.0, TRIM, 0.02), bx(12.2, 12.45, 2.0, 2.45, 0, 10.0, TRIM, 0.02)]
    join(P, "t_trim")
    frame_hole(FW[0], FW[1], FW[2], FW[3], 2.3, TRIM, name="t_winframe")
    frame_hole(FD[0], FD[1], 0.0, FD[3], 2.3, TRIM, name="t_doorframe")
    frame_hole(BW[0], BW[1], BW[2], BW[3], -14.3, TRIM, name="t_backframe")
    bx(FW[0] - 0.4, FW[1] + 0.4, 2.25, 2.85, FW[2] - 0.35, FW[2] - 0.05, TRIM, 0.03, name="t_sill")
    # open front door (leaf swung inward against the wall, right of the opening)
    bx(8.45, 8.7, -2.9, 1.7, 0.05, 7.45, "#9A2F2F", 0.05, name="t_door")
    # porch posts + porch roof
    PR = [cyl(0.2, 7.9, (x, 4.4, 3.95), TRIM, 10, 0.0) for x in (2.8, 9.2)]
    PR += [bx(2.4, 9.6, 2.25, 4.8, 7.9, 8.3, "#E8E0D2", 0.05)]
    join(PR, "t_porch")
    # socket (right of the door)
    s = [bx(SOCK.x - 0.3, SOCK.x + 0.3, 2.25, 2.33, SOCK.z - 0.4, SOCK.z + 0.4, "#F4F4F0", 0.02)]
    s += [bx(SOCK.x + dx - 0.04, SOCK.x + dx + 0.04, 2.32, 2.34, SOCK.z - 0.1, SOCK.z + 0.1, "#222222") for dx in (-0.1, 0.1)]
    join(s, "socket")
    # yard: bushes under the window, pine, mailbox
    B = [ball(1.25, (x, 3.6, 0.85), "#3F7A44", sx=1.15, sz=0.82) for x in (-9.8, -7.0, -4.2)]
    join(B, "t_bushes")
    T = [cyl(0.5, 2.0, (-14.2, 8.0, 1.0), "#5A3A22", 10, 0.0)]
    for r, z in ((3.0, 3.2), (2.3, 5.4), (1.5, 7.4)):
        T.append(cone(r, 0.0, 2.8, (-14.2, 8.0, z), "#2F6B45", 12))
    join(T, "t_pine")
    M = [bx(13.4, 13.7, 11.7, 12.0, 0, 2.6, "#6B4A2E"), box((1.0, 1.6, 0.9), (13.55, 11.85, 3.0), "#3A4A6A", 0.2),
         bx(13.95, 14.05, 11.4, 11.6, 3.0, 3.8, "#D8262A")]
    join(M, "mailbox")
    # lights that leak out of the house (power group "th": the room is lit)
    glight("troom", point_light((-6, 5.5, 6), "#FFC27A", 400, 2.0))


# ------------------------------------------------------------------------------- the living room (inside the house)
def build_room():
    floor((24.0, 16.0), (0, -6.0, 0.03), planks("#C99A62", "#B9874F"))
    box((12, 7.5, 0.05), (-3.0, -3.2, 0.06), "#B5523B", 0.02, name="rug")
    box((11.2, 6.7, 0.06), (-3.0, -3.2, 0.07), "#2E7A5A", 0.02, name="rug2")
    # baseboards
    join([bx(-11.85, 11.85, -13.85, -13.7, 0, 0.6, "#FFFFFF"), bx(-11.85, -11.7, -13.85, 1.85, 0, 0.6, "#FFFFFF"),
          bx(11.7, 11.85, -13.85, 1.85, 0, 0.6, "#FFFFFF")], "baseboard")
    # couch: deep seat, Mom sits sideways at the left end
    CO, CO2 = "#B5473A", "#C85A48"
    P = [bx(-10.8, -1.4, -10.0, -4.0, 0.15, 1.75, CO, 0.15), bx(-10.8, -1.4, -10.0, -9.0, 1.75, 4.6, CO, 0.25),
         bx(-10.8, -9.9, -10.0, -4.0, 1.75, 3.4, CO, 0.25), bx(-2.3, -1.4, -10.0, -4.0, 1.75, 3.4, CO, 0.25)]
    P += [bx(-9.9 + i * 2.55, -9.9 + (i + 1) * 2.55 - 0.05, -9.0, -4.0, 1.75, 2.35, CO2, 0.18) for i in range(3)]
    P += [box((0.3, 0.3, 0.2), (x, y, 0.08), "#3A2A1A", 0.02) for x in (-10.5, -1.7) for y in (-9.7, -4.3)]
    join(P, "couch")
    box((1.4, 2.0, 0.42), (-7.4, -6.6, 2.55), "#F2E6D8", 0.18, name="pillow")
    box((1.5, 0.9, 1.4), (-4.2, -9.0, 3.4), "#F2C230", 0.3, name="cushion")
    # side table + lantern (blackout)
    P = [bx(-0.9, 0.9, -9.4, -7.6, 2.2, 2.45, "#8A5A34", 0.04)] + [bx(x - 0.12, x + 0.12, y - 0.12, y + 0.12, 0, 2.2, "#6B4426")
                                                                  for x in (-0.7, 0.7) for y in (-9.2, -7.8)]
    join(P, "sidetable")
    lt = empty((0.0, -8.5, 2.45), name="lantern")
    cyl(0.45, 0.2, (0, 0, 0.1), "#3A3A44", 16, 0.02, parent=lt)
    D["lantern_glass"] = cyl(0.36, 0.9, (0, 0, 0.65), uniq("#FFD8A0", 0.3, 3.0), 16, 0.02, parent=lt)
    cyl(0.45, 0.15, (0, 0, 1.15), "#3A3A44", 16, 0.02, parent=lt)
    torus(0.25, 0.04, (0, 0, 1.4), "#3A3A44", rot=(math.pi / 2, 0, 0), parent=lt)
    D["lantern"] = lt
    D["lantern_l"] = point_light((0.0, -7.6, 3.6), "#FFB868", 0, 0.4)
    # box of tangled lights
    bxo = [bx(1.6, 4.2, -7.0, -5.0, 0.05, 1.7, "#B98A55", 0.04), bx(1.5, 1.7, -7.1, -4.9, 0.05, 1.7, "#A8794A"),
           bx(4.1, 4.3, -7.1, -4.9, 0.05, 1.7, "#A8794A"), box((2.6, 0.06, 0.8), (2.9, -4.75, 2.0), "#C79A62", 0.02, rot=(-0.5, 0, 0))]
    join(bxo, "lightbox")
    rs = random.Random(7)
    tangle = [(2.9 + rs.uniform(-1.0, 1.0), -6.0 + rs.uniform(-0.8, 0.8), 1.8 + rs.uniform(0, 0.6)) for _ in range(26)]
    wires = [[Vector(tangle[i]) for i in range(j, 26, 3)] for j in range(3)]
    lights_mesh([(Vector(p), i % 4, 0.13) for i, p in enumerate(tangle)], [gm("tangle", c, 0.6) for c in XMAS], "tangle", wires)
    # kitchen corner + FRIDGE
    K = [bx(1.4, 6.6, -13.85, -11.8, 0, 3.0, "#3E8FC2", 0.05), bx(1.3, 6.7, -13.85, -11.6, 3.0, 3.3, "#EEE7D8", 0.04),
         bx(1.4, 6.6, -13.85, -12.6, 6.2, 8.8, "#3E8FC2", 0.05)]
    K += [box((0.5, 0.1, 0.15), (2.7 + i * 2.6, -11.75, 2.4), "#DDDDDD", 0.02) for i in range(2)]
    join(K, "kitchen")
    F = [bx(6.8, 10.2, -13.85, -10.5, 0, 8.6, "#F4F4F4", 0.25), bx(6.85, 10.15, -10.52, -10.45, 5.6, 5.68, "#C9C9C9"),
         bx(7.3, 7.5, -10.6, -10.4, 6.0, 7.8, "#9A9A9A", 0.03), bx(7.3, 7.5, -10.6, -10.4, 2.2, 5.0, "#9A9A9A", 0.03)]
    join(F, "fridge")
    # wall pictures + ceiling lamp
    join([bx(-11.85, -11.75, -6, -2, 4.5, 7.0, "#E8C26A", 0.03), bx(-11.78, -11.7, -5.7, -2.3, 4.8, 6.7, "#6FA8DC"),
          bx(11.75, 11.85, -8, -3.5, 4.5, 7.2, "#E8C26A", 0.03), bx(11.7, 11.78, -7.7, -3.8, 4.8, 6.9, "#F2B33D")], "pictures")
    cyl(0.05, 1.2, (-3, -5, 9.6), "#222222", 6, 0.0)
    cone(1.1, 0.35, 0.8, (-3, -5, 8.7), "#E0A526")
    ball(0.32, (-3, -5, 8.3), gm("troom", "#FFE7A0", 5.0))
    glight("troom", point_light((-3, -5, 7.8), "#FFC27A", 450, 0.8))
    glight("troom", area_light((0, -1, 9.4), (-3, -7, 2), 1500, 9, "#FFE2C0"))
    addlight("room", area_light((4, 0, 8), (-6, -7, 3), 900, 8, "#FFE6CC"))
    addlight("room", area_light((-6, 0.5, 6.5), (-8, -7, 4), 300, 4, "#C9D8FF"))
    addlight("moonin", area_light((-7, 6, 7), (-8, -6, 3), 600, 6, "#7F9CFF"))
    addlight("moonin", area_light((5, -2, 9), (-4, -8, 2), 160, 10, "#6F86D8"))


# ------------------------------------------------------------------------------- cast + props
def build_cast():
    toby = Toby(); jay = Jay(); dj = Dancer()
    mom = Blox("mom", skin="tan", shirt="#2E8B87", pants="#2F4A7A", shoes="#F2E6D8", arms="#2E8B87",
               hair=("bun", "#5A3A22"), extras=[("hands",), ("stripe", "#F2E6D8")], face="happy")
    crowd = [Townie(i, party=False) for i in range(10)]
    D["phats"] = [cone(0.5, 0.0, 1.0, (0.1, 0, 1.75), col, rot=(0, 0.15, 0), parent=crowd[i].headpiv, name="phat")
                  for i, col in ((0, "#FF5A5A"), (3, "#5AC8FF"), (5, "#FFD34A"), (7, "#7CE07C"))]
    dog = Dog("dog", fur="#C8913F", dark="#8A5A2B", collar="#2E8B57")
    D.update(toby=toby, jay=jay, dj=dj, mom=mom, crowd=crowd, dog=dog)
    D["cast"] = [toby, jay, dj.c, mom] + crowd
    D["defface"] = {c.name: c.head.data.materials[0].name.split("_")[1] for c in D["cast"]}
    # Mom's props: ice pack on the right shin (non-graphic), remote, finger, thumb
    D["icepack"] = box((1.08, 0.3, 0.8), (0, -0.64, -1.42), "#5AB4F0", 0.12, parent=mom.lgR, name="icepack")
    D["remote"] = box((0.3, 0.2, 0.8), (0, -0.1, -2.15), "#222228", 0.06, parent=mom.shR, name="remote")
    D["finger"] = box((0.24, 0.24, 0.55), (0.22, 0, -2.15), mom.skin, 0.08, parent=mom.shR, name="finger")
    D["thumb"] = box((0.26, 0.55, 0.26), (0.3, -0.62, -1.62), mom.skin, 0.08, parent=mom.shR, name="thumb")
    # held props
    D["coils"] = [coil(f"coil{i}") for i in range(6)]
    pl = empty((0, 0, -80), name="plug")
    box((0.45, 0.4, 0.6), (0, 0, 0), "#F2F2EE", 0.06, parent=pl)
    for dx in (-0.1, 0.1): box((0.06, 0.04, 0.3), (dx, 0, -0.42), "#C9CCD2", 0.0, parent=pl)
    D["plug"] = pl
    D["cord"] = Cable(10, "cord", None)
    D["wrapc"] = Cable(8, "wrapc", XMAS)
    D["jayface"] = point_light((0, 0, -80), "#FFFFFF", 0, 0.3)
    # speaker pump etc are in build_far


def coil(name):
    """A coiled-up light string (held / handed over)."""
    p = empty((0, 0, -80), name=name)
    t = torus(0.55, 0.09, (0, 0, 0), "#1E3A24", rot=(math.pi / 2, 0, 0), parent=p)
    pts = [(math.cos(a) * 0.62, 0.0, math.sin(a) * 0.62) for a in [i * math.pi * 2 / 10 for i in range(10)]]
    b = scatter(pts, "coil", XMAS, r=0.12, emit=0.8, name=name + "_b"); b.parent = p
    b.location = (0, 0, 0)
    return p


class Cable:
    """A sagging cord (optionally with bulbs) between two moving points."""

    def __init__(self, n, name, cols=None, r=0.12):
        self.n = n
        self.segs = [cyl(1, 1, (0, 0, -80), "#1E3A24", 6, 0.0, name=f"{name}_w{i}") for i in range(n)]
        self.bulbs = []
        if cols:
            for i in range(n):
                self.bulbs.append(ball(r, (0, 0, -80), gm("cable", cols[i % len(cols)], 0.5), name=f"{name}_b{i}", sz=1.3))
        self.hide()

    def hide(self):
        for o in self.segs + self.bulbs: o.hide_render = True

    def set(self, p0, p1, sag=0.4, mid=None):
        p0, p1 = Vector(p0), Vector(p1)
        pts = []
        for i in range(self.n + 1):
            u = i / self.n
            q = p0.lerp(p1, u) if mid is None else (p0.lerp(Vector(mid), u * 2) if u < 0.5 else Vector(mid).lerp(p1, u * 2 - 1))
            q.z -= sag * math.sin(math.pi * u); pts.append(q)
        for i, s in enumerate(self.segs):
            place_between(s, pts[i], pts[i + 1], 0.035); s.hide_render = False
        for i, b in enumerate(self.bulbs):
            b.location = (pts[i] + pts[i + 1]) / 2 - Vector((0, 0, 0.12)); b.hide_render = False


def build_pov():
    """POV arms (green hoodie sleeves). Pivot = hand centre; sleeve runs along +z (back toward the shoulder, off-frame)."""
    D["pov"] = {}
    for sd in ("L", "R"):
        p = empty((0, 0, -80), name="pov_" + sd); p.rotation_mode = 'QUATERNION'; p.scale = (0.62, 0.62, 1.0)
        box((0.74, 0.74, 0.46), (0, 0, 0), SKIN, 0.07, parent=p)
        box((0.76, 0.76, 0.12), (0, 0, 0.29), "#FFFFFF", 0.02, parent=p)
        box((0.72, 0.72, 6.0), (0, 0, 3.35), GREEN, 0.06, parent=p)
        D["pov"][sd] = p
    show_pov(False)


def show_pov(on):
    for p in D["pov"].values(): show(p, on)


def pov_place(S, side, end, spread=2.6, down=3.4):
    """Hand at `end`; the sleeve runs back toward a shoulder below/beside the camera."""
    M = S.camera.matrix_basis
    sh = M @ Vector(((-spread if side == "L" else spread), -down, 0.8))
    end = Vector(end)
    d = (sh - end).normalized()
    a = D["pov"][side]; show(a, True)
    a.rotation_quaternion = d.to_track_quat('Z', 'Y')
    a.location = end


# ------------------------------------------------------------------------------- the light decorations
def roof_z(y):
    """Toby's front roof slope: eave (y 2.8, z 10.2) -> ridge (y -6, z 14.2)."""
    return 10.2 + 4.0 * (2.8 - y) / 8.8


def build_house_lights():
    T = D["T"]
    yo = 2.62
    sec = {}
    # every wall: corners + the top line + side-wall top lines
    sec["walls"] = string([[(-12.45, yo, 0.6), (-12.45, yo, 9.5), (12.45, yo, 9.5), (12.45, yo, 0.6)],
                           [(-12.6, 2.2, 9.5), (-12.6, -14.2, 9.5)], [(12.6, 2.2, 9.5), (12.6, -14.2, 9.5)]], "th", step=0.72, name="L_walls")
    # every window: window + door outlines
    sec["windows"] = string([[(FW[0] - 0.55, yo, FW[2] - 0.5), (FW[0] - 0.55, yo, FW[3] + 0.55), (FW[1] + 0.55, yo, FW[3] + 0.55),
                              (FW[1] + 0.55, yo, FW[2] - 0.5), (FW[0] - 0.55, yo, FW[2] - 0.5)],
                             [(FD[0] - 0.55, yo, 0.3), (FD[0] - 0.55, yo, FD[3] + 0.55), (FD[1] + 0.55, yo, FD[3] + 0.55), (FD[1] + 0.55, yo, 0.3)]],
                            "th", step=0.62, off=(0, 0, 0), name="L_windows")
    # the roof, then the roof again
    e1 = 2.95
    sec["roof1"] = string([[(-12.9, e1, 10.05), (12.9, e1, 10.05)], [(-12.9, e1, 10.05), (-12.9, -6.0, 14.25), (12.9, -6.0, 14.25), (12.9, e1, 10.05)]],
                          "th", step=0.75, off=(0, 0, 0.05), name="L_roof1")
    ys = (0.4, -2.6)
    sec["roof2"] = string([[(-12.6, y, roof_z(y) + 0.25), (12.6, y, roof_z(y) + 0.25)] for y in ys], "th", step=0.75, off=(0, 0, 0.12),
                          start=1, name="L_roof2")
    # refrain 3 sections: porch, pine, bushes, mailbox, giant star
    sec["porch"] = string([[(2.4, 4.85, 8.0), (9.6, 4.85, 8.0)], [(2.8, 4.7, 0.4), (2.8, 4.7, 7.8)], [(9.2, 4.7, 0.4), (9.2, 4.7, 7.8)]],
                          "th", step=0.55, off=(0, 0, 0), name="L_porch")
    hel = []
    for i in range(160):
        u = i / 159; a = u * 2 * math.pi * 4.5
        rr = lerp(3.0, 0.5, u); z = lerp(1.9, 8.6, u)
        hel.append((-14.2 + math.cos(a) * rr, 8.0 + math.sin(a) * rr, z))
    sec["tree"] = string([hel], "th", step=0.62, off=(0, 0, 0), name="L_tree")
    net = []
    rs = random.Random(11)
    for x in (-9.8, -7.0, -4.2):
        for i in range(16):
            a = rs.uniform(0, 2 * math.pi); e = rs.uniform(0.15, 1.2)
            net.append((x + math.cos(a) * math.cos(e) * 1.45, 3.6 + math.sin(a) * math.cos(e) * 1.45, 0.85 + math.sin(e) * 1.05))
    sec["bushes"] = scatter(net, "th", r=0.15, name="L_bushes", stretch=1.2)
    mh = [(13.55 + 0.32 * math.cos(a), 11.85 + 0.32 * math.sin(a), 0.2 + 0.11 * a) for a in [i * 0.5 for i in range(46)]]
    sec["mailbox"] = string([mh, [(13.0, 11.0, 2.55), (13.0, 11.0, 3.5), (14.1, 11.0, 3.5), (14.1, 12.7, 3.5)]], "th", step=0.42,
                            off=(0, 0, 0), r=0.13, name="L_mailbox")
    st = star_mesh(2.3, 1.0, 0.45, gm("th", "#FFD34A", 6.0), "L_star")
    st.location = (0, -5.4, 16.2); st.rotation_euler = (0, 0, math.pi)
    sec["star"] = st
    glight("th_star", point_light((0, -3.0, 16.0), "#FFC850", 900, 1.5))
    D["sec"] = sec
    r3 = T["r3"]
    off = T["split"] + 0.1
    add_pop(sec["walls"], T["wall"] + 0.02, spark=1.2, sp=Vector((0, yo + 0.3, 9.5)))
    add_pop(sec["windows"], T["window"] + 0.02, spark=1.2, sp=Vector((FW[1] + 0.55, yo + 0.3, FW[3] + 0.55)))
    add_pop(sec["roof1"], T["roof"] + 0.02, spark=1.4, sp=Vector((0, -6, 14.4)))
    add_pop(sec["roof2"], T["twice"] + 0.02, off, spark=1.4)
    for k, nm in enumerate(("porch", "tree", "bushes", "mailbox", "star")):
        add_pop(sec[nm], r3[k] + 0.02, off, spark=2.2 if nm != "star" else 3.2)
    D["sec_t"] = [T["wall"], T["window"], T["roof"], T["twice"]] + list(r3)
    # warm "too bright" glow over the front yard (grows with every section)
    D["warmglow"] = area_light((0, 14, 9), (0, 2, 5), 0, 26, "#FFB868")
    D["thglow"] = [point_light((x, 5.5, 4.5), "#FFC27A", 0, 2.0) for x in (-8, 0, 8)]


def far_string_lines(hs):
    """Eave + gable edges + door outline of a far/near house (dict from home())."""
    xc, yf, w, h, face, d, yc = hs["xc"], hs["yf"], hs["w"], hs["h"], hs["face"], hs["d"], hs["yc"]
    ye = yc + face * (d + 1.6) / 2 + face * 0.15
    z0 = h - 0.3
    hw = w / 2 + 0.6
    rh = 3.8 if xc == 0 and face < 0 else 3.4
    lines = [[(xc - hw, ye, z0 - 0.05), (xc + hw, ye, z0 - 0.05)],
             [(xc - hw, ye, z0), (xc - hw, yc, z0 + rh + 0.1), (xc + hw, yc, z0 + rh + 0.1), (xc + hw, ye, z0)]]
    yd = yf + face * 0.35
    dw = 1.6 if xc != 0 else 1.75
    lines.append([(xc - dw, yd, 0.2), (xc - dw, yd, 4.3), (xc + dw, yd, 4.3), (xc + dw, yd, 0.2)])
    return lines


def build_far_lights():
    T = D["T"]
    D["hstr"] = {}
    for k in range(5):
        o = string(far_string_lines(D["houses"][f"h{k}"]), f"h{k}", step=0.8, name=f"L_h{k}", start=k)
        add_pop(o, T["r4"][k] + 0.02, spark=3.0)
        D["hstr"][k] = o
    for nm, tt in (("nL", T["every3"] + 0.05), ("nR", T["lit"] + 0.02)):
        o = string(far_string_lines(D["houses"][nm]), nm, step=0.8, name=f"L_{nm}")
        add_pop(o, tt, spark=2.4)
    # party-house roof star (refrain 5)
    st = star_mesh(1.9, 0.82, 0.4, gm("party", "#FFD34A", 6.0), "S_house")
    st.location = (0, FY + 5.0, 12.0 - 0.3 + 3.8 + 1.9); st.rotation_euler = (0, 0, 0)
    add_pop(st, T["r5"][0] + 0.02, spark=3.0)


def build_deco():
    """`town`: the party decorates the fence, the pine and the bushes; the fridge zigzag on the right fence."""
    T = D["T"]
    t0 = T["then2"]
    fl = string([[(-9.6, 27.3, 2.05), (-5.5, 27.3, 2.05)]], "deco", step=0.55, off=(0, 0, 0), name="D_fence1")
    f2 = string([[(-5.5, 27.3, 2.05), (-1.4, 27.3, 2.05)]], "deco", step=0.55, off=(0, 0, 0), start=2, name="D_fence2")
    hel = []
    for i in range(120):
        u = i / 119; a = u * 2 * math.pi * 4
        rr = lerp(2.9, 0.5, u); hel.append((-12.6 + math.cos(a) * rr, 31.5 + math.sin(a) * rr, lerp(1.8, 8.2, u)))
    tr = string([hel], "deco", step=0.62, off=(0, 0, 0), name="D_tree")
    net = []
    rs = random.Random(5)
    for x in (-4.6, 4.6):
        for i in range(20):
            a = rs.uniform(0, 2 * math.pi); e = rs.uniform(0.15, 1.2)
            net.append((x + math.cos(a) * math.cos(e) * 1.9, 35.3 + math.sin(a) * math.cos(e) * 1.3, 0.75 + math.sin(e) * 1.0))
    bu = scatter(net, "deco", r=0.15, name="D_bush", stretch=1.2)
    zz = []
    for i in range(11):
        zz.append((1.4 + i * 0.8, 27.3, 1.9 if i % 2 == 0 else 0.35))
    zg = string([zz], "deco", step=0.42, off=(0, 0, 0), name="D_zigzag")
    add_pop(fl, t0 + 0.05, spark=1.4); add_pop(f2, t0 + 0.3, spark=1.4)
    add_pop(tr, t0 + 0.45, spark=2.0); add_pop(bu, t0 + 0.62, spark=1.6)
    add_pop(zg, T["decorating"] + 0.12, spark=1.8)
    # party-lawn pine star (refrain 5)
    st = star_mesh(0.9, 0.4, 0.25, gm("deco", "#FFD34A", 6.0), "S_tree"); st.location = (-12.6, 31.5, 9.5)
    add_pop(st, T["r5"][1] + 0.02, spark=2.0)
    # the fridge zigzag (lit from the training on)
    fz = [(7.1 + (i % 2) * 2.8, -10.35, 8.0 - i * 0.62) for i in range(13)]
    D["fridge_l"] = string([fz], "fridge", step=0.42, off=(0, 0, 0), name="L_fridge")
    glight("fridge", point_light((8.5, -8.6, 5.0), "#FFD0A0", 120, 1.0))


def sash_lines(sx=1.0, fy=-0.6, by=0.6):
    """Hip-local sash from the right hip over the left shoulder (sx=-1 mirrors). Returns (front, back, wire)."""
    f = [(0.72 * sx, fy, 0.2), (-0.62 * sx, fy, 1.85)]
    b = [(-0.62 * sx, by, 1.85), (0.72 * sx, by, 0.2)]
    w = [(0.72 * sx, fy, 0.2), (-0.62 * sx, fy, 1.85), (-0.92 * sx, 0.0, 2.04), (-0.62 * sx, by, 1.85), (0.72 * sx, by, 0.2)]
    return f, b, w


def sash_obj(c, group, sx, name, step=0.42, r=0.12):
    f, b, w = sash_lines(sx)
    mats = [gm(group, col, 2.4) for col in XMAS]
    bulbs = []
    k = 0
    for line in (f, b):
        _, bp = along(line, step)
        for p in bp:
            bulbs.append((p, k % 4, r)); k += 1
    dense, _ = along(w, 1.0)
    return lights_mesh(bulbs, mats, name, [dense], r=r, parent=c.hip, wire_r=0.025)


def arm_wrap(c, side, group, name, r=0.11):
    so = -1.0 if side == "L" else 1.0
    sh = c.shL if side == "L" else c.shR
    mats = [gm(group, col, 2.4) for col in XMAS]
    bulbs, wire = [], []
    k = 0
    for i, z in enumerate((-0.35, -0.72, -1.09)):
        pts = [(so * 0.12, -0.6, z), (so * 0.6, 0.0, z - 0.12), (so * 0.12, 0.6, z - 0.24)]
        if i % 2: pts.reverse()
        for p in pts:
            bulbs.append((Vector(p), k % 4, r)); k += 1
        wire += [Vector(p) for p in pts]
    return lights_mesh(bulbs, mats, name, [wire], r=r, parent=sh, wire_r=0.022)


def build_cast_lights():
    T = D["T"]
    dog, jay, dj = D["dog"], D["jay"], D["dj"].c
    # ---- the dog: two hoops round the body + a spine line (a loose harness, never round the neck)
    def hoop(yc, a0, a1, n=40):
        return [(0.8 * math.cos(a), yc, 0.45 + 0.72 * math.sin(a)) for a in [lerp(a0, a1, i / n) for i in range(n + 1)]]
    segs = [[hoop(-0.42, 0.0, math.pi)], [[(0, -1.05, 1.2), (0, -0.05, 1.2)]], [hoop(0.32, 0.0, math.pi)], [[(0, -0.05, 1.2), (0, 1.0, 1.2)]],
            [hoop(-0.42, math.pi, 2 * math.pi), hoop(0.32, math.pi, 2 * math.pi)]]
    D["dogsegs"] = []
    for k, lines in enumerate(segs):
        o = string(lines, f"dog{k}", step=0.34, r=0.1, off=(0, 0, 0), start=k, name=f"L_dog{k}")
        o.parent = dog.body; D["dogsegs"].append(o)
    big = [(0, -0.85, 1.38), (-0.62, -0.42, 1.0), (0, 0.05, 1.4), (0.62, 0.32, 1.0), (0, 0.85, 1.38)]
    D["dogbig"] = []
    for k, p in enumerate(big):
        o = big_bulb(POPC[k], f"dog{k}", f"B_dog{k}"); o.parent = dog.body; o.location = p
        add_pop(o, T["r1"][k] + 0.02, spark=0.4)
        D["dogbig"].append(o)
    glight("dogglow", point_light((0, 0, -80), "#FFD08A", 120, 0.8))
    D["dogglow"] = D["glt"]["dogglow"][0][0]
    s = star_mesh(0.55, 0.24, 0.18, gm("stars", "#FFD34A", 6.0), "S_dog"); s.parent = dog.headpiv; s.location = (0, -0.35, 1.55)
    add_pop(s, T["r5"][2] + 0.02, spark=1.2)
    # ---- Jay: sash (already on at "Then Jay"), arm wraps from `jay`, 5 big bulbs in refrain 2, cap star in refrain 5
    D["jsash"] = sash_obj(jay, "jay", 1.0, "L_jsash")
    add_pop(D["jsash"], T["then"] - 0.06, spark=0, dur=0.01)
    for sd in ("L", "R"):
        o = arm_wrap(jay, sd, "jay", f"L_jarm{sd}")
        add_pop(o, T["r2"][4] + 0.4, spark=0, dur=0.01)
    f, _, _ = sash_lines(1.0)
    a, b = Vector(f[0]), Vector(f[1])
    for k, u in enumerate((0.12, 0.3, 0.5, 0.7, 0.88)):
        o = big_bulb(POPC[k], "jay", f"B_jay{k}", r=0.17); o.parent = jay.hip; o.location = a.lerp(b, u) + Vector((0, -0.08, 0))
        add_pop(o, T["r2"][k] + 0.02, spark=0.45)
    s = star_mesh(0.62, 0.27, 0.2, gm("stars", "#FFD34A", 6.0), "S_jay"); s.parent = jay.headpiv; s.location = (0, 0.03, 2.3)
    add_pop(s, T["r5"][3] + 0.02, spark=1.3)
    # ---- Dancer: two sashes (X) + arm wraps, popping on while he dances; head star in refrain 5
    t0 = D["T"]["guy"] - 0.25
    parts = [sash_obj(dj, "dj", 1.0, "L_djs1"), sash_obj(dj, "dj", -1.0, "L_djs2"),
             arm_wrap(dj, "L", "dj", "L_djaL"), arm_wrap(dj, "R", "dj", "L_djaR")]
    for k, o in enumerate(parts):
        add_pop(o, (t0, t0 + 0.32, T["decorated"] + 0.02, T["himself"] + 0.02)[k], spark=1.1)
    glight("dj", point_light((0, 0, -80), "#FF8AD8", 260, 1.2))
    D["djglow"] = D["glt"]["dj"][0][0]
    s = star_mesh(0.62, 0.27, 0.2, gm("stars", "#FFD34A", 6.0), "S_dj"); s.parent = dj.headpiv; s.location = (0, 0.03, 2.3)
    add_pop(s, T["r5"][4] + 0.02, spark=1.6)


def big_bulb(col, group, name, r=0.2):
    """A big C9 bulb (+ green socket) standing up; origin at its base."""
    m = gm(group, col, 3.2)
    parts = [ball(r, (0, 0, r * 1.25), m, sx=1.0, sy=1.0, sz=1.45), cyl(r * 0.62, r * 0.7, (0, 0, 0.0), "#2E6B3A", 10, 0.02)]
    o = join(parts, name)
    return o


# =============================================================================== moods / power / key light
MOODS = {
    # sun E, sun col, sun rot, bg col, bg str, sky low, sky top, set-light groups, key power, key col
    "night": (1.0, "#9DB4FF", (52, 0, 160), "#1E2A5A", 0.35, "#30428C", "#0A1236", {"street": 1.0}, 120, "#E8ECFF"),
    "dusk": (1.8, "#FFB894", (78, 0, 200), "#5A4A86", 0.55, "#F2936B", "#30307A", {"street": 1.15}, 140, "#FFE8D8"),
    "dark": (1.1, "#7F9CFF", (52, 0, 160), "#0E1638", 0.28, "#1A2660", "#050A20", {"moon": 1.0}, 110, "#BFCBFF"),
    "room": (0.6, "#9DB4FF", (52, 0, 160), "#1E2A5A", 0.3, "#30428C", "#0A1236", {"room": 1.0, "back": 1.0}, 110, "#FFF2E4"),
    "room_dark": (0.6, "#7F9CFF", (52, 0, 160), "#0E1638", 0.2, "#1A2660", "#050A20", {"moonin": 1.0}, 45, "#C9D3FF"),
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


def levels(t):
    """Power of every group at time t (the blackout and the comeback are global, not per shot)."""
    T = D["T"]
    ti = T["tin"]
    r1, r2, r4 = T["r1"], T["r2"], T["r4"]
    back_t = T["house3"]
    def blk(t_off, t_on):
        return 0.0 if t_off <= t < t_on else 1.0
    L = {}
    th = blk(ti + 0.2, back_t)
    if ti <= t < ti + 0.2: th = 1.9                           # the overload surge (no sparks, no smoke)
    L["th"] = th
    L["th_star"] = th * (t < T["split"] + 0.1)
    L["troom"] = blk(ti + 0.2, back_t)
    L["fridge"] = blk(ti + 0.2, back_t)
    L["nL"] = blk(ti + 0.38, T["every3"] + 0.05)
    L["nR"] = blk(ti + 0.52, T["lit"] + 0.02)
    L["lamps"] = blk(ti + 0.62, T["lit"] + 0.02)
    for k, to in zip((0, 4, 1, 3), (0.74, 0.86, 0.98, 1.1)):
        L[f"h{k}"] = blk(ti + to, r4[k] + 0.02)
    L["h2"] = L["party"] = blk(T["dark"], r4[2] + 0.02)
    for k in range(5):
        L[f"dog{k}"] = (0.12 if t < r1[k] + 0.02 else 1.0) * blk(ti + 0.2, back_t)
    n2 = sum(1 for x in r2 if t >= x + 0.02)
    jk = 0.45 + 0.11 * n2
    if T["blinks"] <= t < T["blinks"] + 0.2: jk = 0.0
    L["jay"] = jk * blk(ti + 0.5, T["every3"])
    L["dj"] = 1.0 if t < T["best"] else 1.0 + 1.2 * ramp(t, T["best"], T["best"] + 0.4)
    L["deco"] = L["stars"] = 1.0
    L["tangle"] = 1.0
    L["coil"] = 1.0; L["cable"] = 1.0
    L["dogglow"] = 1.0 * (t >= r1[0]) * blk(ti + 0.2, back_t)
    return L


def apply_power(t):
    L = levels(t)
    for g in set(D["grp"]) | set(D["glt"]):
        power(g, L.get(g, 1.0))
    # Toby's house glow grows with every section that is on ("way too bright")
    n = sum(1 for p in D["pops"] if p["o"].name.startswith("L_") and p["o"].name[2:] in D["sec"] and not p["o"].hide_render)
    k = L["th"]
    D["warmglow"].data.energy = 320 * n * k * D.get("warm_gain", 1.0)
    for l in D["thglow"]: l.data.energy = 45 * n * k
    # lantern only in the blackout
    T = D["T"]
    on = T["tin"] + 0.25 <= t < T["house3"]
    show(D["lantern"], on); D["lantern_l"].data.energy = 260 if on else 0.0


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
        lp.x = clamp(lp.x, -11.0, 11.0); lp.y = clamp(lp.y, -13.0, 1.0); lp.z = clamp(lp.z, 1.0, 9.3)
    k.location = lp
    k.rotation_euler = (tg - lp).to_track_quat('-Z', 'Y').to_euler()
    k.data.size = max(2.0, dist * 0.5)
    k.data.energy = D["keyp"] * (max(dist, 5.0) / 10.0) ** 2


# =============================================================================== per-frame state
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.at(1000 + i * 30, 1000, 0); c.pose(); c.face(D["defface"].get(c.name, "neutral")); show(c.root, True)
    D["dog"].at(1000, 1200, 0); D["dog"].pose()
    for o in D["phats"]: show(o, True)
    for o in (D["remote"], D["finger"], D["thumb"]): show(o, False)
    show(D["icepack"], True)
    for o in D["coils"]: o.parent = None; o.location = (0, 0, -80); show(o, False)
    show(D["plug"], False); D["plug"].parent = None
    D["cord"].hide(); D["wrapc"].hide()
    show_pov(False)
    D["tgt"] = None; D["keyp_override"] = None; D["inroom"] = False; D["warm_gain"] = 1.0
    s = 1 + 0.08 * abs(math.sin(t * 6.28))
    for c in D["cones"]: c.scale = (s, s, 1)
    D["dogglow"].location = (0, 0, -80)
    D["djglow"].location = (0, 0, -80)
    D["jayface"].data.energy = 0.0


# ---- cast helpers
def toby(x, y, yaw=0, face="neutral"):
    c = D["toby"]; c.at(x, y, yaw); c.face(face); return c


def kneel(c, x, y, yaw, lean=6, **kw):
    c.at(x, y, yaw, z=-1.42)
    kw.setdefault("legL", -82); kw.setdefault("legR", -82)
    c.pose(lean=lean, **kw)
    return c


def dancer_at(t, x, y, yaw=0, speed=1.0, style=None):
    dj = D["dj"]; dj.at(x, y, yaw); dj.dance(t, style=style, speed=speed)
    D["djglow"].location = dj.c._chain(dj.c.root, dj.c.hip) @ Vector((0, -2.2, 1.6))
    return dj.c


def dog_at(x, y, yaw=0, sit=0.0, head=(0, 0), t=0.0, eyes="open", wag=True):
    d = D["dog"]; d.at(x, y, yaw)
    d.pose(head=head, tail=(25 * math.sin(t * 12) if wag else 0), ears=6 * math.sin(t * 3), sit=sit, eyes=eyes)
    D["dogglow"].location = Vector((x, y, 3.2))
    return d


def carry(o, c, side="R", along=2.35, off=(0, 0, 0)):
    show(o, True); o.parent = None
    o.location = c.hand(side, along) + Vector(off)
    o.rotation_euler = (0, 0, c.root.rotation_euler.z)


def mom_couch(t, face="happy", head=(42, 4, 0), armR=(22, 8), armL=(14, 6), remote=True, finger=False, thumb=False, talk_t=None):
    m = D["mom"]
    hy = 3.0 * math.sin(t * 1.3)
    m.sit(MOMP[0], MOMP[1], 90, seat=2.225, legL=78, legR=78, armL=armL, armR=armR,
          head=(head[0] + hy, head[1] + 2 * math.sin(t * 2.1), head[2]), bob=0.03 * math.sin(t * 2.4))
    m.face(face)
    show(D["remote"], remote); show(D["finger"], finger); show(D["thumb"], thumb)
    return m


def arms_crossed(c, t, seed=0, head=(0, 0, 0), bob=0.0):
    c.idle(t, seed, 0.25, armL=(76, -46), armR=(68, -46), head=head, bob=bob)


def party_lawn(t, mode="dance", skip=(), dancer=True):
    """Party crowd on the far lawn. mode: dance | frozen (dark, shocked) | none."""
    PL = [(17.6, 33.0), (-6.2, 29.8), (6.2, 29.8), (13.4, 30.2), (-9.4, 33.6), (-3.1, 33.6), (3.1, 33.6), (9.4, 33.6)]
    for i, (x, y) in enumerate(PL):
        if i in skip: continue
        c = D["crowd"][i]
        if mode == "dance":
            c.at(x, y, yaw_to(x, y, 0, 15) + 8 * math.sin(t * 0.7 + i))
            pump(c, t * (0.9 + 0.04 * i) + i * 0.37)
        elif mode == "frozen":
            c.at(x, y, yaw_to(x, y, 0, 15) + (12 if i % 2 else -12))
            c.idle(t, i, 0.25, armL=(14, 3), armR=(14, 3), head=((-30, 30)[i % 2], -6, 0)); c.face(("shocked", "worried")[i % 2])
    if dancer:
        dancer_at(t, 0.0, 29.4, yaw_to(0, 29.4, 0, 10))


def pump(c, t):
    """Crowd version of the Dancer's arm pump: arms up, close to the head (keeps neighbours' arms apart)."""
    b = t * 2.0; s = math.sin((b % 1.0) * 2 * math.pi); co = math.cos((b % 1.0) * 2 * math.pi)
    c.pose(armL=(152 + 22 * s, 8), armR=(152 - 22 * s, 8), legL=6 * s, legR=-6 * s, head=(0, -10 + 8 * co, 6 * s),
           bob=abs(s) * 0.18, twist=6 * s)
    c.face("happy" if int(b) % 8 else "grin")


MAD = [(-12.6, 12.0), (-8.2, 12.0), (-3.8, 12.0), (5.0, 12.0), (9.4, 12.0), (11.6, 16.4), (-10.4, 16.4), (-6.0, 16.4), (7.2, 16.4)]


def mad_crowd(t, look=(1.0, 6.0), faces=("angry",), jay=(0.6, 16.6)):
    for i, (x, y) in enumerate(MAD):
        c = D["crowd"][i]
        c.at(x, y, yaw_to(x, y, *look))
        arms_crossed(c, t, i, head=(0, 4 + 3 * math.sin(t * 3 + i), 0), bob=0.03 * math.sin(t * 5 + i))
        c.face(faces[i % len(faces)])
    if jay:
        j = D["jay"]; j.at(jay[0], jay[1], yaw_to(jay[0], jay[1], *look)); arms_crossed(j, t, 4); j.face("angry")


def street_dancer(t, where=(0.0, 29.4)):
    dancer_at(t, where[0], where[1], yaw_to(where[0], where[1], 0, 8))


# =============================================================================== shots
def make_shots(S):
    T = D["T"]; sp = S.span
    shots = []

    def shot(t0, fn): shots.append((t0, fn))

    r1, r2, r3, r4, r5 = T["r1"], T["r2"], T["r3"], T["r4"], T["r5"]

    # ================= HOOK: night, Toby kneels in his yard wrapping the dog; the party glows across the street
    def hook_toby(t, face="neutral"):
        d = dog_at(DG[0], DG[1], -28, head=(8 * math.sin(t * 0.9), -4), t=t)
        c = D["toby"]; c.face(face)
        kneel(c, TK[0], TK[1], 24, lean=8, armL=(52, 12), head=(30, 10, 0), bob=0.02 * math.sin(t * 2.4))
        back_p = d.root.location + Vector((0.0, 0.0, 2.55)) + Vector((0.45 * math.cos(t * 4.0), 0.3 * math.sin(t * 4.0), 0.12 * math.sin(t * 8)))
        aim_arm(c, "R", back_p)
        hL = c.hand("L", 2.35); hR = c.hand("R", 2.3)
        D["coils"][0].parent = None; show(D["coils"][0], True)
        D["coils"][0].location = hL; D["coils"][0].rotation_euler = (0.3, 0, math.radians(24))
        D["wrapc"].set(hL + Vector((0.3, 0, -0.2)), hR, sag=0.35)
        return c, d

    def hook_wide(S, t, tau, loop=False):
        setmood("night")
        if loop:
            town_people(t); dancer_at(t, 1.2, 30.0, yaw_to(1.2, 30.0, 0, 10), style=0)
        else:
            party_lawn(t, "dance")
        hook_toby(t, "neutral")
        u = clamp((tau + 1.7) / 3.4)
        p = Vector((0.1, 3.0, 6.6)).lerp(Vector((0.2, 3.9, 6.3)), u)
        C(S, p, Vector((0.3, 22.0, 0.4)), 17, 0, 0.02, tau + 40)
    shot(0.0, lambda S, t: hook_wide(S, t, t))

    def hook_toby_cu(S, t):
        setmood("night")
        party_lawn(t, "dance")
        c, d = hook_toby(t, "neutral")
        hp = c.head_pos()
        cam(S, t, T["im"], T["dog0"], hp + Vector((2.6, -5.2, -1.6)), hp + Vector((2.2, -4.4, -1.5)), hp + Vector((0.9, 0, -0.9)), lens=26, shake=0.02)
    shot(T["im"] - 0.03, hook_toby_cu)

    def hook_dog(S, t):
        setmood("night")
        party_lawn(t, "dance")
        c, d = hook_toby(t)
        dog_at(DG[0], DG[1], -28, head=(-14 * ramp(t, T["dog0"], T["dog0"] + 0.25), -6), t=t, wag=False)
        hp = D["dog"].root.location + Vector((0, 0, 2.2))
        fd = Vector((math.sin(math.radians(-28)), -math.cos(math.radians(-28)), 0))
        cam(S, t, T["dog0"] - 0.04, sp("hook")[1], hp + fd * 5.6 + Vector((0.4, 0, 0.3)), hp + fd * 4.4 + Vector((0.3, 0, 0.2)),
            hp + Vector((0, 0, -0.1)), lens=30, shake=0.015)
    shot(T["dog0"] - 0.04, hook_dog)

    # ================= REFRAIN 1: POV hands snap five big bulbs onto the dog's harness (one per BLING)
    POV1 = [(-38, 0), (34, 6), (-12, -7), (52, 5), (8, -3)]       # orbit angle round the dog, roll

    def rf1(S, t, k):
        setmood("night")
        party_lawn(t, "dance")
        d = dog_at(DG[0], DG[1], -28, head=(10 * math.sin(t * 2), -4), t=t)
        b = D["dogbig"][k]
        tp = wmat(b).translation
        ang, rl = POV1[k]
        dc = d.root.location + Vector((0, 0, 1.6))
        a = math.radians(-28 + ang)
        fdd = Vector((math.sin(a), -math.cos(a), 0))
        kick = bump(t, r1[k] + 0.02, 10, 0.1)
        camp = dc + fdd * 3.9 + Vector((0, 0, 3.0))
        C(S, camp, dc.lerp(tp, 0.6) + Vector((0, 0.3, -0.3)), 30, rl, 0.02 + kick, t * 3)
        push = 0.0 if t >= r1[k] + 0.02 else 0.3 * (1 - clamp((t - (r1[k] - 0.2)) / 0.22))
        fd = (tp - camp).normalized()
        sv = fd.cross(Vector((0, 0, 1))).normalized()
        if t < r1[k] + 0.2:
            pov_place(S, "R", tp + Vector((0, 0, 0.6 + push)) + sv * 0.25 - fd * 0.25, spread=1.0)
    cuts1 = [sp("refrain1")[0]] + r1[1:]
    for k in range(5):
        shot(cuts1[k] - 0.02 if k else cuts1[0], lambda S, t, k=k: rf1(S, t, k))

    # ================= WHY: living room. Mom on the couch (foot up, ice pack). Then Toby + the box of tangled lights
    def room(t, mood="room", dancer=True):
        setmood(mood); D["inroom"] = True
        if dancer: dancer_at(t, DJY[0], DJY[1], 180)

    def w1(S, t):
        room(t)
        mom_couch(t, "worried", head=(38, 6, 0))
        cam(S, t, sp("why")[0], T["ankle"], (-3.2, -0.6, 6.4), (-4.0, -1.6, 6.0), (-7.6, -7.4, 3.6), (-8.0, -7.0, 3.4), lens=24, shake=0.012)
    shot(sp("why")[0], w1)

    def w2(S, t):
        room(t)
        mom_couch(t, "worried", head=(20, 8, 0))
        cam(S, t, T["ankle"] - 0.03, T["so1"], (-4.6, -3.2, 3.6), (-5.1, -3.8, 3.5), (-7.6, -6.4, 3.0), (-8.0, -6.5, 3.4), lens=26, shake=0.015)
    shot(T["ankle"] - 0.03, w2)

    TB = (6.6, -5.0)

    def toby_box(t, face="neutral", hold=True):
        c = toby(TB[0], TB[1], 160, face)
        c.idle(t, 1, 0.3, armL=(34, 10), armR=(34, -2), head=(0, 4, 0))
        if hold:
            hL, hR = c.hand("L", 2.3), c.hand("R", 2.3)
            D["wrapc"].set(hL, hR, sag=0.5)
        return c

    def w3(S, t):
        room(t)
        mom_couch(t, "neutral")
        c = toby_box(t)
        hp = c.head_pos()
        cam(S, t, T["so1"] - 0.03, T["job"], (2.2, 1.0, 4.6), (2.8, 0.4, 4.4), hp + Vector((-1.6, -0.6, -1.6)), lens=24, shake=0.015)
    shot(T["so1"] - 0.03, w3)

    def w4(S, t):
        room(t)
        mom_couch(t, "neutral")
        c = toby_box(t, "neutral")
        cam_face(S, t, c, 6.4, 34, T["job"], sp("why")[1], push=1.2, up=-0.6, side=-0.6, dz=-0.6, shake=0.012 + bump(t, T["job"], 9, 0.05))
    shot(T["job"] - 0.03, w4)

    # ================= MOM1: Mom points the remote like a coach; Toby salutes with a coil
    TS = (-3.2, -1.4)

    def toby_salute(t, ts):
        c = toby(TS[0], TS[1], yaw_to(TS[0], TS[1], MOMP[0], MOMP[1]) + 25, "neutral")
        u = ease((t - ts) / 0.22) if t >= ts else 0.0
        c.idle(t, 3, 0.2, armL=(30, 6), armR=(lerp(10, 158, u), lerp(4, -30, u)), head=(0, -2, 0))
        if u > 0.5: c.face("determined")
        carry(D["coils"][1], c, "L", 2.25, (0, -0.1, 0))
        return c

    def mom_point(t, face="talk"):
        m = mom_couch(t, face, head=(52, 2, 0), armR=(84, -8), remote=True)
        aim_arm(m, "R", Vector((TS[0], TS[1], 4.6)))
        return m

    def m1(S, t):
        room(t)
        m = mom_point(t, "talk" if int(t * 7) % 2 else "determined")
        toby_salute(t, 99)
        hp = m.head_pos()
        cam(S, t, sp("mom1")[0], T["practice"], hp + Vector((4.4, 3.6, -0.2)), hp + Vector((3.9, 3.0, -0.2)), hp + Vector((0.6, 0, -0.5)), lens=30, shake=0.015)
    shot(sp("mom1")[0], m1)

    def m2(S, t):
        room(t)
        m = mom_point(t, "determined")
        c = toby_salute(t, T["first"] - 0.15)
        hp = m.head_pos(); tp = c.head_pos()
        cam(S, t, T["practice"] - 0.03, T["first"], hp + Vector((-1.9, -2.4, 2.4)), hp + Vector((-1.7, -1.8, 2.2)), tp + Vector((0, 0, -1.6)), lens=24, shake=0.015)
    shot(T["practice"] - 0.03, m2)

    def m3(S, t):
        room(t)
        mom_point(t, "happy")
        c = toby_salute(t, T["first"] - 0.15)
        hp = c.head_pos()
        cam(S, t, T["first"], sp("mom1")[1], hp + Vector((-2.2, -5.4, -1.8)), hp + Vector((-1.8, -4.4, -1.6)), hp + Vector((0, 0, -0.9)), lens=28, shake=0.015)
    shot(T["first"] - 0.03, m3)

    # ================= TRAIN: I practiced. The dog. The fridge. Then Jay (in the open front door, sash already on).
    def t1(S, t):
        room(t)
        mom_couch(t, "happy", head=(55, 2, 0))
        c = toby(2.6, -3.6, 150, "determined")
        ph = 0.5 + 0.5 * math.sin(t * 7)
        c.pose(armL=(70, 30 + 30 * ph), armR=(70, 30 + 30 * ph), head=(0, 6, 0))
        D["wrapc"].set(c.hand("L", 2.3), c.hand("R", 2.3), sag=0.25 + 0.4 * (1 - ph))
        hp = c.head_pos()
        cam(S, t, sp("train")[0], T["tdog"], hp + Vector((3.6, 6.6, -1.2)), hp + Vector((3.0, 5.4, -1.0)), hp + Vector((0, 0, -1.4)), lens=24, shake=0.02)
    shot(sp("train")[0], t1)

    def t2(S, t):
        room(t)
        mom_couch(t, "happy", head=(40, 4, 0))
        dog_at(-1.6, -1.2, 25, sit=0.0, head=(0, -14), t=t)
        D["dogglow"].location = Vector((-1.6, -2.4, 3.0))
        cam(S, t, T["tdog"] - 0.03, T["tfridge"], (1.6, -6.4, 2.0), (1.2, -5.7, 2.0), (-1.6, -1.4, 2.0), lens=26, shake=0.015, roll=-4)
    shot(T["tdog"] - 0.03, t2)

    def t3(S, t):
        room(t)
        mom_couch(t, "happy")
        c = toby(4.2, -8.4, yaw_to(4.2, -8.4, 3.0, -2.0), "determined")
        c.idle(t, 2, 0.3, armL=(70, 40), armR=(10, 4), head=(10, 0, 0))
        cam(S, t, T["tfridge"] - 0.03, T["then"], (1.0, -1.0, 5.6), (1.6, -1.8, 5.4), (6.4, -10.0, 4.0), lens=22, shake=0.015, roll=3)
    shot(T["tfridge"] - 0.03, t3)

    JD = (6.0, 2.0)

    def jay_door(t, face="sleepy", arms=None):
        j = D["jay"]; j.at(JD[0], JD[1], 0)
        j.idle(t, 5, 0.25, armL=(8, 1), armR=(8, 1), head=(0, 2, 0)) if arms is None else arms(j)
        j.face(face)
        return j

    def t4(S, t):
        room(t, dancer=False)
        mom_couch(t, "happy")
        street_dancer(t, (2.0, 21.0))
        party_lawn(t, "dance", dancer=False)
        j = jay_door(t, "sleepy")
        hp = j.head_pos()
        cam(S, t, T["then"] - 0.03, sp("train")[1], (6.2, -6.8, 2.2), (6.1, -5.8, 2.4), hp + Vector((0, 0, -1.4)), lens=24, shake=0.015, roll=-3)
    shot(T["then"] - 0.03, t4)

    # ================= REFRAIN 2: POV in front of Jay, five big bulbs onto his sash; his face lit a new colour each hit
    def rf2(S, t, k):
        room(t, dancer=False)
        street_dancer(t, (2.0, 21.0))
        party_lawn(t, "dance", dancer=False)
        j = jay_door(t, "sleepy")
        n = sum(1 for x in r2 if t >= x + 0.02)
        fl = D["jayface"]; fl.location = j.head_pos(fwd=2.0, up=-0.6)
        if n: fl.data.color = srgb(POPC[n - 1]); fl.data.energy = 140 + 260 * math.exp(-max(0, t - r2[n - 1]) * 6)
        hp = j.head_pos()
        bp = wmat(bpy.data.objects[f"B_jay{k}"]).translation
        kick = bump(t, r2[k] + 0.02, 10, 0.1)
        if k in (0, 2, 4):
            camp = Vector((JD[0] + (0.6, -0.5, 0.2)[k // 2], -2.0 + 0.4 * (k == 4), 5.0 + 0.3 * (k == 2)))
            C(S, camp, bp.lerp(hp, 0.35), 24 + 2 * (k == 2), (-4, 5, 0)[k // 2], 0.02 + kick, t * 3)
            fd = (bp - camp).normalized(); sv = fd.cross(Vector((0, 0, 1))).normalized()
            pre = 0.0 if t >= r2[k] + 0.02 else 0.35
            pov_place(S, "R", bp - fd * (0.5 + pre) + sv * 0.25 + Vector((0, 0, 0.1)))
            pov_place(S, "L", bp - fd * 0.6 - sv * 1.5 + Vector((0, 0, -0.5)))
        else:
            C(S, hp + Vector(((1.5, -1.4)[k == 3], -4.3, -0.6 - 0.2 * (k == 3))), hp + Vector((0, 0, -0.8)), 32, (5, -6)[k == 3], 0.02 + kick, t * 3)
    cuts2 = [sp("refrain2")[0]] + r2[1:]
    for k in range(5):
        shot(cuts2[k] - 0.02 if k else cuts2[0], lambda S, t, k=k: rf2(S, t, k))

    # ================= JAY: inside by the door, lights as a sash and round his arms. "Now Jay blinks."
    JI = (3.4, -1.4)

    def jay_in(t, face="neutral", point=False):
        j = D["jay"]; j.at(JI[0], JI[1], -18)
        if point:
            u = ease((t - T["jthe"] + 0.3) / 0.25)
            j.idle(t, 5, 0.2, armL=(76, -46), armR=(lerp(68, 40, u), lerp(-46, 70, u)), head=(lerp(0, -30, u), 2, 0))
        else:
            arms_crossed(j, t, 5)
        j.face(face)
        return j

    def j1(S, t):
        room(t, dancer=False)
        party_lawn(t, "dance", dancer=False); street_dancer(t, (3.0, 20.5))
        mom_couch(t, "happy")
        j = jay_in(t, "grin" if t > T["jthe"] else "talk", point=True)
        hp = j.head_pos()
        cam(S, t, sp("jay")[0], T["jthe"], (8.4, -8.6, 5.0), (7.8, -7.6, 4.9), hp + Vector((1.2, 0, -1.2)), hp + Vector((1.6, 0, -1.0)), lens=26, shake=0.015)
    shot(sp("jay")[0], j1)

    def j2(S, t):
        room(t, dancer=False)
        party_lawn(t, "dance", dancer=False); street_dancer(t, (3.0, 20.5))
        j = jay_in(t, "smug")
        c = toby(7.4, -3.6, yaw_to(7.4, -3.6, JI[0], JI[1]) * 0.5, "neutral")
        c.idle(t, 1, 0.2, armL=(40, -6), armR=(40, -6), head=(-20, 0, 0))
        carry(D["coils"][2], c, "R", 2.3, (-0.5, -0.2, 0))
        mid = (j.head_pos() + c.head_pos()) / 2
        cam(S, t, T["jthe"] - 0.03, T["now"], mid + Vector((-0.6, -9.4, -0.6)), mid + Vector((-0.4, -8.8, -0.7)), mid + Vector((0, 0, -1.3)), lens=24, shake=0.015)
    shot(T["jthe"] - 0.03, j2)

    def j3(S, t):
        room(t, dancer=False)
        party_lawn(t, "dance", dancer=False)
        tb = T["blinks"]
        j = jay_in(t, "sleepy" if tb <= t < tb + 0.2 else "neutral")
        cam_face(S, t, j, 6.6, 34, T["now"], sp("jay")[1], push=1.6, up=0.1, side=0.5, dz=-0.9, shake=0.012 + bump(t, tb, 10, 0.04))
    shot(T["now"] - 0.03, j3)

    # ================= HOUSE (Saturday dusk): every wall, every window, the roof twice. Toby on the lawn with the plug.
    TP = (6.8, 9.6)

    def toby_plug(t, face="determined", look_up=False, yaw=None):
        c = toby(TP[0], TP[1], 160 if yaw is None else yaw, face)
        c.idle(t, 1, 0.25, armL=(10, 6), armR=(62, 4), head=(0, -18 if look_up else 2, 0))
        h = c.hand("R", 2.35)
        show(D["plug"], True); D["plug"].location = h + Vector((0, 0, 0.1)); D["plug"].rotation_euler = (0, 0, math.radians(160))
        D["cord"].set(h + Vector((0, 0, -0.2)), Vector((11.9, 2.6, 0.2)), sag=0.0, mid=Vector(((h.x + 11.9) / 2, (h.y + 2.6) / 2, 0.12)))
        return c

    def house_set(t, mood="dusk"):
        setmood(mood)
        dancer_at(t, -21.0, 9.0, yaw_to(-21, 9, 0, 20))
        mom_couch(t, "happy", head=(48, -4, 0))

    def h1(S, t):
        house_set(t)
        toby_plug(t, "neutral")
        cam(S, t, sp("house")[0], T["every1"], (5.0, 24.0, 5.2), (4.4, 22.0, 5.0), (1.0, 2.0, 6.4), (1.4, 2.0, 6.2), lens=17, shake=0.015)
    shot(sp("house")[0], h1)

    def h2(S, t):
        house_set(t)
        toby_plug(t)
        cam(S, t, T["every1"] - 0.03, T["every2"], (19.0, 13.5, 1.4), (18.0, 12.6, 1.7), (6.0, 2.0, 7.2), lens=20, shake=0.02 + bump(t, T["wall"], 9, 0.05), roll=6)
    shot(T["every1"] - 0.03, h2)

    def h3(S, t):
        house_set(t)
        toby_plug(t)
        cam(S, t, T["every2"] - 0.03, T["the_roof"], (-6.6, 12.5, 5.2), (-6.8, 10.8, 5.0), (-7.2, -4.0, 4.4), lens=26, shake=0.015 + bump(t, T["window"], 9, 0.05))
    shot(T["every2"] - 0.03, h3)

    def h4(S, t):
        house_set(t)
        c = toby_plug(t, "determined", look_up=True, yaw=-10)
        hp = c.head_pos()
        cam(S, t, T["the_roof"] - 0.03, r3[0] - 0.05, (-3.0, 14.0, 1.0), (-2.6, 13.2, 1.2), (0.0, -2.0, 11.0), lens=17,
            shake=0.02 + bump(t, T["roof"], 9, 0.05) + bump(t, T["twice"], 9, 0.06), roll=-5)
    shot(T["the_roof"] - 0.03, h4)

    # ================= REFRAIN 3: one wide shot on the house, five snaps, warmer + closer each hit
    def rf3(S, t):
        n = sum(1 for x in r3 if t >= x + 0.02)
        setmood("dusk" if n < 2 else "night")
        dancer_at(t, -21.0, 9.0, yaw_to(-21, 9, 0, 20))
        mom_couch(t, "shocked" if n >= 4 else "happy", head=(50, -6, 0))
        toby_plug(t, "neutral" if n < 5 else "shocked", look_up=True, yaw=175)
        D["warm_gain"] = 1.0 + 0.3 * n
        push = sum(ease((t - x) / 0.12) for x in r3) * 0.9
        kick = sum(bump(t, x + 0.02, 12, 0.09) for x in r3)
        C(S, (1.2, 24.5 - push, 6.0 - 0.2 * push), (0.4, 0.0, 7.4 + 0.15 * push), 17 + 0.5 * push, 0, 0.02 + kick, t * 3)
    shot(r3[0] - 0.05, rf3)

    # ================= PLUG: I plugged it in (CU socket). The whole street went dark, house by house, party last.
    TPL = (12.9, 4.3)

    def toby_socket(t, face="determined", plugged=None):
        c = toby(TPL[0], TPL[1], 0, face)
        c.idle(t, 1, 0.15, armL=(60, 0), armR=(12, 6), head=(12, 18, 0))
        u = ease((t - T["plugged"]) / max(0.05, T["tin"] - T["plugged"] + 0.02)) if plugged is None else plugged
        p = SOCK + Vector((0, 0.38 + 0.7 * (1 - u), 0.0))
        aim_arm(c, "L", p + Vector((0, 0.15, 0.1)))
        show(D["plug"], True); D["plug"].location = p; D["plug"].rotation_euler = (math.pi / 2, 0, 0)
        D["cord"].set(p + Vector((0, 0.3, -0.1)), Vector((9.6, 7.0, 0.15)), sag=0.0, mid=Vector((10.6, 5.2, 0.3)))
        return c

    def p1(S, t):
        setmood("night")
        dancer_at(t, -21.0, 9.0, yaw_to(-21, 9, 0, 20))
        toby_socket(t)
        cam(S, t, sp("plug")[0], T["tin"] + 0.1, (8.5, 3.9, 3.3), (8.9, 3.6, 3.2), (11.6, 2.7, 3.0), lens=26, shake=0.015 + bump(t, T["tin"], 10, 0.05))
    shot(sp("plug")[0], p1)

    def p2(S, t):
        setmood("night" if t < T["dark"] else "dark")
        party_lawn(t, "dance" if t < T["dark"] + 0.1 else "frozen")
        toby_socket(t, "neutral")
        mad = False
        cam(S, t, T["tin"] + 0.08, T["dark"] + 0.3, (26.0, -1.0, 20.0), (24.0, 0.5, 18.5), (-4.0, 24.0, 2.0), (-3.0, 24.0, 3.0), lens=18, shake=0.015)
    shot(T["tin"] + 0.08, p2)

    def p3(S, t):
        setmood("dark")
        party_lawn(t, "frozen")
        toby_socket(t, "shocked", plugged=1.0)
        c = toby(TPL[0], TPL[1] + 0.6, 165, "shocked")
        c.idle(t, 1, 0.12, armL=(20, 4), armR=(12, 6), head=(12 * math.sin(t * 5), -4, 0))
        hp = c.head_pos()
        cam(S, t, T["dark"] + 0.27, sp("plug")[1], hp + Vector((-1.4, 6.0, -0.4)), hp + Vector((-1.1, 4.8, -0.4)), hp + Vector((0, 0, -0.5)), lens=32, shake=0.012)
    shot(T["dark"] + 0.27, p3)

    # ================= PARTY: even the party (dark). Everybody came over, mad (arms crossed at my lawn). Gulp.
    def pa1(S, t):
        setmood("dark")
        party_lawn(t, "frozen")
        cam(S, t, sp("party")[0], T["everybody"], (2.5, 17.0, 3.2), (2.0, 19.0, 3.5), (0.0, 31.0, 4.6), lens=22, shake=0.015)
    shot(sp("party")[0], pa1)

    TM = (1.0, 7.6)

    def pa2(S, t):
        setmood("dark")
        mad_crowd(t, look=TM)
        dancer_at(t, 0.0, 30.0, 180)
        c = toby(TM[0], TM[1], 180, "worried"); c.idle(t, 1, 0.2)
        u = ramp(t, T["everybody"], T["mad"])
        C(S, (TM[0] - 3.0 + 4.0 * u, TM[1] - 4.4, 8.6), (TM[0] - 1.0 + 2.0 * u, 14.0, 2.6), 20, 0, 0.015, t)
    shot(T["everybody"] - 0.03, pa2)

    def pa3(S, t):
        setmood("dark")
        mad_crowd(t, look=TM)
        dancer_at(t, 0.0, 30.0, 180)
        tg = T["mad"] + 0.12
        g = math.sin(math.pi * clamp((t - tg) / 0.3)) if t >= tg else 0.0
        c = toby(TM[0], TM[1], 200, "worried")
        c.idle(t, 1, 0.15, head=(0, 6 * g, 0), bob=-0.12 * g)
        hp = c.head_pos()
        cam(S, t, T["mad"] - 0.05, sp("party")[1], hp + Vector((-2.4, 3.4, -0.5)), hp + Vector((-1.9, 2.8, -0.5)), hp + Vector((0, 0, -0.4)), lens=32, shake=0.012)
    shot(T["mad"] - 0.06, pa3)

    # ================= TURN: Mom (lantern, blackout) – too many lights for ONE house. So I split them up.
    def tu1(S, t):
        setmood("dark")
        mad_crowd(t, look=(-6.0, 2.0), faces=("angry", "worried"))
        m = mom_couch(t, "talk" if int(t * 7) % 2 else "determined", head=(55, -2, 0), remote=False)
        cam(S, t, sp("turn")[0], T["one"] - 0.12, (-5.4, 10.4, 5.6), (-5.6, 8.6, 5.2), (-8.0, -5.0, 4.4), lens=24, shake=0.015)
    shot(sp("turn")[0], tu1)

    def tu2(S, t):
        setmood("room_dark"); D["inroom"] = True
        u = ease((t - (T["one"] - 0.1)) / 0.18)
        m = mom_couch(t, "determined", head=(48, -4, 0), armR=(lerp(20, 165, u), lerp(8, -8, u)), remote=False, finger=u > 0.4)
        cam_face(S, t, m, 5.6, 32, T["one"] - 0.15, T["so2"], push=0.8, up=0.5, side=1.0, dz=0.1, shake=0.015)
    shot(T["one"] - 0.15, tu2)

    def tu3(S, t):
        setmood("dark")
        dancer_at(t, 0.0, 30.0, 180)
        mad_crowd(t, look=(4.0, 10.0), faces=("worried", "neutral"), jay=(-1.2, 16.4))
        c = toby(2.0, 8.6, yaw_to(2.0, 8.6, 5.0, 12.0), "determined")
        n = D["crowd"][3]; n.at(5.0, 12.0, yaw_to(5.0, 12.0, 2.0, 8.6))
        u = ease((t - T["split"]) / 0.35)
        c.idle(t, 1, 0.2, armR=(lerp(40, 80, u), -6), armL=(10, 4))
        n.idle(t, 3, 0.2, armL=(lerp(10, 70, u), -4), armR=(10, 4)); n.face("happy" if u > 0.6 else "neutral")
        a = c.hand("R", 2.3); b = n.hand("L", 2.3)
        cl = D["coils"][3]; show(cl, True); cl.parent = None
        cl.location = a.lerp(b, u) + Vector((0, 0, 0.6 * math.sin(math.pi * u))); cl.rotation_euler = (0.3, 0, u * 3)
        mid = (c.head_pos() + n.head_pos()) / 2
        cam(S, t, T["so2"] - 0.06, sp("turn")[1], mid + Vector((7.4, -3.4, -0.4)), mid + Vector((6.4, -3.0, -0.6)), mid + Vector((0, 0, -1.4)), lens=26, shake=0.015)
    shot(T["so2"] - 0.06, tu3)

    # ================= REFRAIN 4: one house lights up per BLING, left to right (diagonal down the street)
    def neighbours(t, faces="happy"):
        for k in range(5):
            hx = HXS[k]
            x, y = ((hx + 4.6, 30.2), (hx - 4.6, 30.2), (3.4, 29.8), (hx + 4.6, 30.2), (hx + 4.6, 30.2))[k]
            c = D["crowd"][(1, 3, 6, 7, 8)[k]]
            c.at(x, y, yaw_to(x, y, x - 3, 15))
            lit = t >= r4[k] + 0.02
            c.idle(t, k, 0.3, armR=(lerp(30, 120, ease((t - r4[k]) / 0.15)) if lit else 30, -10), armL=(20, 6))
            c.face("grin" if lit else "neutral")
            carry(D["coils"][k], c, "L", 2.3)

    def rf4(S, t):
        n = sum(1 for x in r4 if t >= x + 0.02)
        setmood("dark")
        neighbours(t)
        dancer_at(t, 0.0, 33.6, 180)
        kick = sum(bump(t, x + 0.02, 12, 0.08) for x in r4)
        u = ramp(t, sp("refrain4")[0], sp("refrain4")[1])
        C(S, (-50.0 + 5.0 * u, 12.0, 9.0), (-30.0 + 18.0 * u, 42.0, 3.0), 20, 0, 0.02 + kick, t * 3)
    shot(sp("refrain4")[0], rf4)

    # ================= TOWN: every house lit up (crane). The party decorates fence / pine / bushes. Toby's zigzag.
    def town_people(t, skip=()):
        spots = [(-8.2, 29.3, 0), (-3.8, 29.3, 0), (-12.6, 27.9, 1), (-4.6, 33.0, 2), (4.6, 33.0, 2), (12.0, 31.0, 3)]
        for i, (x, y, kind) in enumerate(spots):
            if i in skip: continue
            c = D["crowd"][(0, 2, 5, 9, 4, 6)[i]]
            if kind == 0:
                c.at(x, y, 0); c.idle(t, i, 0.4, armL=(62 + 8 * math.sin(t * 6 + i), 6), armR=(62 - 8 * math.sin(t * 6 + i), 6), head=(0, 14, 0))
            elif kind == 1:
                c.at(x, y, yaw_to(x, y, -12.6, 31.5)); c.idle(t, i, 0.4, armL=(110 + 10 * math.sin(t * 5), 10), armR=(100, 10), head=(0, -10, 0))
            elif kind == 2:
                c.at(x, y, 180); c.idle(t, i, 0.4, armL=(40, 8), armR=(46 + 10 * math.sin(t * 6), 8), head=(0, 20, 0))
            else:
                c.at(x, y, yaw_to(x, y, 0, 15)); dance(c, t, style=0, amt=0.6)
            c.face(("happy", "grin")[i % 2])

    def to1(S, t):
        setmood("night")
        town_people(t, skip=(4,))
        neighbours(t)
        dancer_at(t, 0.0, 22.0, 0)
        u = ramp(t, sp("town")[0], T["then2"])
        C(S, (lerp(-10.0, -4.0, u), lerp(4.0, 2.0, u), lerp(16.0, 30.0, u)), (0.0, 20.0, 2.0), 18, 0, 0.015, t)
    shot(sp("town")[0], to1)

    def to2(S, t):
        setmood("night")
        town_people(t)
        dancer_at(t, 0.0, 22.0, 0)
        j = D["jay"]; j.at(12.6, 30.0, 0); j.idle(t, 4, 0.3, armL=(70, 6), armR=(70, 6), head=(0, 12, 0)); j.face("happy")
        cam(S, t, T["then2"] - 0.03, T["decorating"], (-4.0, 18.5, 3.6), (-5.0, 19.6, 3.8), (-6.0, 29.0, 2.8), lens=22, shake=0.015)
    shot(T["then2"] - 0.03, to2)

    def to3(S, t):
        setmood("night")
        town_people(t, skip=(5,))
        dancer_at(t, 0.0, 22.0, 0)
        c = toby(4.0, 29.6, yaw_to(4.0, 29.6, 8.8, 31.0) * 0.4, "happy")
        z = math.sin(t * 9)
        c.idle(t, 1, 0.3, armR=(60 + 25 * z, 30 + 25 * math.cos(t * 9)), armL=(10, 4))
        o = D["crowd"][6]; o.at(8.8, 31.0, yaw_to(8.8, 31.0, 4.0, 29.6)); o.idle(t, 3, 0.3, armL=(20, 4), armR=(20, 4)); o.face("shocked" if t < T["decorating"] + 0.2 else "grin")
        cam(S, t, T["decorating"] - 0.06, sp("town")[1], (6.6, 21.0, 3.4), (6.4, 22.4, 3.4), (5.8, 28.2, 2.4), lens=24, shake=0.015)
    shot(T["decorating"] - 0.06, to3)

    # ================= DANCER: he decorates himself, keeps dancing, glows brighter than any house; kids clap
    DC = (0.0, 20.0)
    RING = [(DC[0] + 7.2 * math.cos(a), DC[1] + 6.2 * math.sin(a)) for a in [math.radians(10 + i * 40) for i in range(5)]]

    def ring(t, skip=()):
        for i, (x, y) in enumerate(RING):
            if i in skip: continue
            c = D["crowd"][(0, 2, 5, 9, 4, 6)[i]]
            c.at(x, y, yaw_to(x, y, *DC))
            s = abs(math.sin(t * 9 + i))
            c.idle(t, i, 0.3, armL=(80, -22 - 16 * s), armR=(80, -22 - 16 * s), head=(0, -4, 0)); c.face(("grin", "happy")[i % 2])

    def dn_base(t):
        setmood("night")
        ring(t)
        dj = dancer_at(t, DC[0], DC[1], 20 * math.sin(t * 0.8))
        return dj

    def d1(S, t):
        dj = dn_base(t)
        bc = dj._chain(dj.root, dj.hip) @ Vector((0, 0, 1.4))
        cam(S, t, sp("dancer")[0], T["himself"], bc + Vector((1.4, -9.5, 1.6)), bc + Vector((1.0, -8.2, 1.4)), bc + Vector((0, 0, 1.4)), lens=26, shake=0.015)
    shot(sp("dancer")[0], d1)

    def d2(S, t):
        dj = dn_base(t)
        bc = dj._chain(dj.root, dj.hip) @ Vector((0, 0, 1.4))
        cam(S, t, T["himself"] - 0.03, T["best"], bc + Vector((-1.2, -7.2, -2.2)), bc + Vector((-0.9, -5.8, -2.0)), bc + Vector((0, 0, 2.0)), lens=22, shake=0.02, roll=-6)
    shot(T["himself"] - 0.03, d2)

    def d3(S, t):
        dj = dn_base(t)
        a = math.radians(-25 + 50 * ramp(t, T["best"], sp("dancer")[1]))
        r = 17.0
        C(S, (DC[0] + r * math.sin(a), DC[1] - r * math.cos(a), 8.0), (DC[0], DC[1] + 2.0, 3.0), 22, 0, 0.015, t)
    shot(T["best"] - 0.03, d3)

    # ================= REFRAIN 5: a star snaps on top of everything: house, tree, dog, Jay's cap, the Dancer
    def rf5(S, t, k):
        setmood("night")
        kick = bump(t, r5[k] + 0.02, 11, 0.09)
        if k == 0:
            dancer_at(t, 0.0, 29.4, 0)
            C(S, (3.0, 16.5, 2.0), (0.0, 40.0, 15.6), 20, 4, 0.02 + kick, t * 3)
        elif k == 1:
            dancer_at(t, 0.0, 29.4, 0)
            C(S, (-7.0, 23.0, 5.0), (-12.6, 31.5, 8.6), 24, -5, 0.02 + kick, t * 3)
        elif k == 2:
            dancer_at(t, -6.0, 11.0, 200)
            d = dog_at(DG[0], DG[1], -28, sit=0.0, head=(0, -12), t=t)
            hp = D["dog"].root.location + Vector((0, 0, 3.0))
            fd = Vector((math.sin(math.radians(-28)), -math.cos(math.radians(-28)), 0))
            C(S, hp + fd * 5.0 + Vector((0, 0, -0.4)), hp + Vector((0, 0, -0.3)), 30, 5, 0.02 + kick, t * 3)
        elif k == 3:
            dancer_at(t, 0.0, 29.4, 0)
            j = D["jay"]; j.at(-3.0, 16.4, 180); j.idle(t, 4, 0.3, armL=(20, 6), armR=(150, -20), head=(0, -8, 0)); j.face("grin")
            hp = j.head_pos()
            C(S, hp + Vector((0.8, 5.0, 0.2)), hp + Vector((0, 0, 0.7)), 32, -5, 0.02 + kick, t * 3)
        else:
            ring(t)
            dj = dancer_at(t, DC[0], DC[1], 0)
            c = toby(DC[0] + 6.2, DC[1] - 2.4, -20, "happy"); c.idle(t, 1, 0.3)
            hp = dj.head_pos()
            C(S, hp + Vector((2.6, -8.8, -0.6)), hp + Vector((1.6, 0, -0.6)), 24, 3, 0.02 + kick * 1.5, t * 3)
    cuts5 = [sp("refrain5")[0]] + r5[1:]
    for k in range(5):
        shot(cuts5[k] - 0.02 if k else cuts5[0] - 0.01, lambda S, t, k=k: rf5(S, t, k))

    # ================= LOOP: the whole street decorates (crane). Mom's thumbs up. Back into the hook frame.
    def lp1(S, t):
        setmood("night")
        town_people(t, skip=(4,))
        neighbours(t)
        dancer_at(t, DC[0], DC[1], 0)
        u = ramp(t, sp("loop")[0], T["mom3"])
        C(S, (lerp(24.0, 16.0, u), lerp(4.0, 6.0, u), lerp(26.0, 16.0, u)), (lerp(0.0, -4.0, u), 22.0, 3.0), 18, 0, 0.015, t)
    shot(sp("loop")[0], lp1)

    def lp2(S, t):
        setmood("night")
        dancer_at(t, -21.0, 9.0, yaw_to(-21, 9, 0, 20))
        u = ease((t - T["mom3"]) / 0.3)
        m = mom_couch(t, "grin", head=(55, -4, 0), armR=(lerp(20, 82, u), 0), remote=False, thumb=u > 0.5)
        cam(S, t, T["mom3"] - 0.06, T["start"], (-6.4, 9.6, 5.2), (-6.6, 8.4, 5.0), (-8.2, -6.0, 4.2), lens=26, shake=0.015)
    shot(T["mom3"] - 0.06, lp2)

    def lp3(S, t):
        tau = t - S.total
        hook_wide(S, t, tau, loop=True)
    shot(T["start"] - 0.05, lp3)

    shots.sort(key=lambda x: x[0])
    return shots


def frame(S, t):
    reset(S, t)
    fn = D["shots"][0][1]
    for t0, f in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    apply_pops(t)
    apply_mood()
    apply_power(t)
    apply_sparkles(S, t)
    apply_key()
