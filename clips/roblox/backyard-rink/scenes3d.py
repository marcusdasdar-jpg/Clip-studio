"""Backyard rink (TOBY'S CRAZY WORLD, GLIDE) – 3D scenes (Agent 2, Animator). Shot list + statistics: ANIMATOR.md.

Camera direction (as #12 / penguin-walk): few places, revisited; long shots (median 1.4-2.6 s outside the refrains) with
slow camera travel; player-camera look (wide lens 20-28 mm, a bit above head height); 2+ people in many shots; close-ups
only for punchlines and Grandma.  Refrain GLIDE = ONE skating push per word (refrains 1-3: the push goes nowhere /
tiny training slides; refrain 4-5: real glides).  Falls are soft sits in ankle-deep water; no head ever hits anything.

World (studs, +z up; 1 stud ~ 1 foot):
  A  THE TOWN RINK (origin): white hockey-style boards (blue top rail, red kick plate) x -13..13, y 0..32, the gate in
     the near boards at x -4.8 with a big hand-painted CLOSED sign on two posts above it; inside a shallow grey-blue
     PUDDLE (top z 0.7) instead of ice; Grandma's bench outside the gate (right); the street with Christmas-light houses
     and green lawns behind (y -12..-35).
  B  TOBY'S HOUSE (x ~ 400): the back yard (lawn, wooden fence, birdbath, hose reel on the wall, thermometer on the
     porch post, skate hooks, later a board frame -> flooded -> glossy ICE rink with string lights + an OPEN sign) and
     the KITCHEN behind the back wall (window + back door onto the porch; Grandma watches from the window).
TWO PLACES: A (rink + its street) · B (backyard + kitchen).
Moods: warm grey-green December day (puddle world) -> warm kitchen -> dusk (Grandma) -> deep-blue night with stars ->
dawn -> golden SUNRISE ice with string lights.  No brands, no text except CLOSED / OPEN.
No state carries over between frames: reset() puts everything back; every pose derives from t (--dry part starts pass).
"""
from blox import *
from blox import _set
from cast import Toby, Jay, Townie
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion

D = {}
BX = 400.0                                   # place B (backyard + kitchen)
KZ = 0.8                                     # porch deck / kitchen floor height
WZ = 0.7                                     # puddle surface (town rink)
SKZ = 0.32                                   # root lift when a figure stands on skate blades
GATE = Vector((0.4, 0.0))
BENCH = Vector((5.4, -3.8))                  # Grandma's bench (outside the boards, right of the gate)
STEP = Vector((BX + 0.8, -4.7))              # where Toby sits on the porch edge
TPOST = Vector((BX - 2.9, -3.9))             # porch post with the thermometer
REEL = Vector((BX - 7.0, -0.45, 2.3))        # hose reel on the back wall
BATH = Vector((BX - 16.0, -6.0))             # birdbath
BATH_Z = 2.62                                # ice disc top in the birdbath
RC = Vector((BX + 0.0, -23.0))               # centre of the backyard rink
RINK_B = (BX - 12.0, BX + 12.0, -38.0, -9.0)
SKC = {"white": "#F4F4F2", "blue": "#3B82F6", "purple": "#8E5CF2", "orange": "#FF8A3D", "green": "#22B573",
       "red": "#E8463A", "yellow": "#F2C230"}
GRASS = "#76905A"
SIGN_Z = 8.0                                 # CLOSED sign centre height
ICEZ = 0.16                                  # backyard ice top
TKYAW = 116.0                                # kitchen chair / Toby yaw


# =============================================================================== small helpers
def bx(x0, x1, y0, y1, z0, z1, m, bev=0.0, name="b"):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bev, name=name)


def mesh_obj(verts, faces, m, name):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat(m) if isinstance(m, str) else m)
    return o


def bake(o):
    o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4); return o


def joinb(objs, name):
    return bake(join(objs, name))


def gable(xc, yc, w, d, z0, rh, m, name="roof"):
    hw, hd = w / 2, d / 2
    v = [(xc - hw, yc - hd, z0), (xc + hw, yc - hd, z0), (xc + hw, yc + hd, z0), (xc - hw, yc + hd, z0),
         (xc - hw, yc, z0 + rh), (xc + hw, yc, z0 + rh)]
    f = [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
    return mesh_obj(v, f, m, name)


def wall_x(y, x0, x1, z0, h, holes, col, name="wall", th=0.4):
    """Wall along x at y. holes = [(hx0, hx1, hz0, hz1)]."""
    xs = sorted({x0, x1} | {v for hx0, hx1, _, _ in holes for v in (hx0, hx1)})
    P = []
    for xa, xb in zip(xs, xs[1:]):
        cuts = sorted([(hz0, hz1) for hx0, hx1, hz0, hz1 in holes if hx0 <= xa and xb <= hx1])
        zs = [z0]
        for hz0, hz1 in cuts: zs += [hz0, hz1]
        zs.append(z0 + h)
        for za, zb in zip(zs[0::2], zs[1::2]):
            if zb - za > 1e-3: P.append(bx(xa, xb, y - th / 2, y + th / 2, za, zb, col))
    return join(P, name)


def bloom():
    try:
        sc = bpy.context.scene
        ng = bpy.data.node_groups.new("bloom", "CompositorNodeTree")
        sc.compositing_node_group = ng
        N = ng.nodes; L = ng.links
        rl = N.new("CompositorNodeRLayers"); gl = N.new("CompositorNodeGlare"); out = N.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        gl.inputs["Type"].default_value = "Bloom"
        gl.inputs["Threshold"].default_value = 1.1
        gl.inputs["Strength"].default_value = 0.35
        gl.inputs["Size"].default_value = 0.5
        L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], out.inputs[0])
        sc.render.use_compositing = True
    except Exception as e:
        print("[backyard-rink] no bloom:", e)


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy)); return l


def new_objs(fn):
    """Run fn() and return the objects it created (to toggle accessories added by Blox._extra etc.)."""
    before = set(bpy.data.objects)
    fn()
    return [o for o in bpy.data.objects if o not in before]


# =============================================================================== materials
def streak_mat(name, c1, c2, rough=(0.03, 0.2), alpha=1.0, coat=0.8, scale=(0.35, 0.05, 1.0), rot=0.35):
    """Glossy streaky surface (ice / water): streaky colour + streaky roughness + clear coat."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    mp.inputs["Rotation"].default_value = (0, 0, rot)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 3.0
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], cr.inputs["Fac"])
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.7
    cr.color_ramp.elements[0].color = (*srgb(c1), 1); cr.color_ramp.elements[1].color = (*srgb(c2), 1)
    L.new(cr.outputs["Color"], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = rough[0]; rr.inputs["To Max"].default_value = rough[1]
    L.new(nz.outputs["Fac"], rr.inputs["Value"]); L.new(rr.outputs["Result"], b.inputs["Roughness"])
    _set(b, "Specular IOR Level", 0.75 if coat > 0.25 else 0.14)
    _set(b, "Coat Weight", coat); _set(b, "Coat Roughness", 0.03)
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    m.diffuse_color = (*srgb(c1), 1)
    return m


def tile_mat(c1="#F4E3BE", c2="#E07A5F", scale=0.26):
    m = bpy.data.materials.new("ktiles"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); ck = N.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = (*srgb(c1), 1); ck.inputs["Color2"].default_value = (*srgb(c2), 1)
    L.new(tc.outputs["Object"], ck.inputs["Vector"]); L.new(ck.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.25
    _set(b, "Coat Weight", 0.4); _set(b, "Coat Roughness", 0.1)
    m.diffuse_color = (*srgb(c1), 1)
    return m


def grass_mat(c1="#6F8A52", c2="#8A9C5E", name="grass"):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.92
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], cr.inputs["Fac"])
    cr.color_ramp.elements[0].color = (*srgb(c1), 1); cr.color_ramp.elements[1].color = (*srgb(c2), 1)
    L.new(cr.outputs["Color"], b.inputs["Base Color"])
    _set(b, "Specular IOR Level", 0.2)
    m.diffuse_color = (*srgb(c1), 1)
    return m


# =============================================================================== sky: 3-stop gradient + stars (glossy rays see it too)
def world_sky():
    W = bpy.context.scene.world; nt = W.node_tree; N = nt.nodes; L = nt.links
    bg = N["Background"]; out = N["World Output"]
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sp.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.03; mr.inputs["From Max"].default_value = 0.8
    L.new(sp.outputs["Z"], mr.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB"); L.new(mr.outputs["Result"], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position = 0.0; els[1].position = 1.0
    els.new(0.3)
    sky = N.new("ShaderNodeBackground"); L.new(ramp.outputs["Color"], sky.inputs["Color"])
    vor = N.new("ShaderNodeTexVoronoi"); vor.voronoi_dimensions = '3D'; vor.feature = 'F1'
    vor.inputs["Scale"].default_value = 40.0
    L.new(tc.outputs["Generated"], vor.inputs["Vector"])
    sc_ = N.new("ShaderNodeSeparateColor"); L.new(vor.outputs["Color"], sc_.inputs[0])
    rad = N.new("ShaderNodeMath"); rad.operation = 'MULTIPLY_ADD'; rad.inputs[1].default_value = 0.09; rad.inputs[2].default_value = 0.05
    L.new(sc_.outputs[0], rad.inputs[0])
    core = N.new("ShaderNodeMath"); core.operation = 'MULTIPLY'; core.inputs[1].default_value = 0.3
    L.new(rad.outputs[0], core.inputs[0])
    mr2 = N.new("ShaderNodeMapRange"); mr2.inputs["To Min"].default_value = 1.0; mr2.inputs["To Max"].default_value = 0.0
    mr2.interpolation_type = 'SMOOTHSTEP'
    L.new(vor.outputs["Distance"], mr2.inputs["Value"]); L.new(core.outputs[0], mr2.inputs["From Min"]); L.new(rad.outputs[0], mr2.inputs["From Max"])
    keep = N.new("ShaderNodeMath"); keep.operation = 'GREATER_THAN'; keep.inputs[1].default_value = 0.66
    L.new(sc_.outputs[1], keep.inputs[0])
    br = N.new("ShaderNodeMath"); br.operation = 'MULTIPLY_ADD'; br.inputs[1].default_value = 9.0; br.inputs[2].default_value = 4.0
    L.new(sc_.outputs[2], br.inputs[0])
    hz = N.new("ShaderNodeMapRange"); hz.inputs["From Min"].default_value = 0.04; hz.inputs["From Max"].default_value = 0.22
    L.new(sp.outputs["Z"], hz.inputs["Value"])
    amt = N.new("ShaderNodeValue"); amt.outputs[0].default_value = 0.0
    m1 = N.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; L.new(mr2.outputs["Result"], m1.inputs[0]); L.new(keep.outputs[0], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; L.new(m1.outputs[0], m2.inputs[0]); L.new(br.outputs[0], m2.inputs[1])
    m3 = N.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; L.new(m2.outputs[0], m3.inputs[0]); L.new(hz.outputs["Result"], m3.inputs[1])
    m4 = N.new("ShaderNodeMath"); m4.operation = 'MULTIPLY'; L.new(m3.outputs[0], m4.inputs[0]); L.new(amt.outputs[0], m4.inputs[1])
    st = N.new("ShaderNodeBackground"); st.inputs["Color"].default_value = (*srgb("#FFF4DA"), 1)
    L.new(m4.outputs[0], st.inputs["Strength"])
    add = N.new("ShaderNodeAddShader"); L.new(sky.outputs[0], add.inputs[0]); L.new(st.outputs[0], add.inputs[1])
    lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'
    L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    ms = N.new("ShaderNodeMixShader")
    L.new(mx.outputs[0], ms.inputs[0]); L.new(bg.outputs[0], ms.inputs[1]); L.new(add.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs["Surface"])
    D["sky"] = ramp; D["staramt"] = amt.outputs[0]


# =============================================================================== camera
ROOMS = {"KIT": ((BX - 11.4, BX + 11.4), (0.7, 13.5), (KZ + 0.6, 10.2))}


def C(S, p, g, lens=24, roll=0.0, shake=0.0, t=0.0):
    p = Vector(p)
    r = ROOMS.get(D.get("room"))
    if r:
        p.x = clamp(p.x, *r[0]); p.y = clamp(p.y, *r[1]); p.z = clamp(p.z, *r[2])
    S.cam(p, Vector(g), lens, roll=roll, shake=shake, t=t)
    D["tgt"] = Vector(g)


def cam(S, t, t0, t1, p0, p1, g0, g1=None, lens=24, lens1=None, shake=0.0, roll=0.0, roll1=None, k=0.5):
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = k * u + (1 - k) * ease(u)
    p = Vector(p0).lerp(Vector(p1), u); g = Vector(g0).lerp(Vector(g0 if g1 is None else g1), u)
    C(S, p, g, lerp(lens, lens1 or lens, u), lerp(roll, roll if roll1 is None else roll1, u), shake, t)


def yaw_to(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))


def yaw_mix(a, b, w):
    d = (b - a + 180.0) % 360.0 - 180.0
    return a + d * w


def cheat(x, y, tx, ty, cx, cy, w=0.38):
    return yaw_mix(yaw_to(x, y, tx, ty), yaw_to(x, y, cx, cy), w)


def camxy(S):
    p = S.camera.matrix_basis.translation
    return p.x, p.y


def hand_c(c, side, along=1.68):
    sh = c.shR if side == "R" else c.shL
    return c._chain(c.root, c.hip, sh) @ Vector((0, 0, -along))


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


def nod(t, t0, a=14, dur=0.45):
    return a * math.sin(math.pi * clamp((t - t0) / dur)) if t >= t0 else 0.0


def head_to(c, P, w=1.0, lim=95, pitch_lim=(-60, 45)):
    hp = c.head_pos()
    d = Vector(P) - hp
    yaw_r = c.root.rotation_euler.z if c.root.rotation_mode == 'XYZ' else 0.0
    yaw_w = math.atan2(d.x, -d.y)
    hy = (math.degrees(yaw_w - yaw_r) + 180) % 360 - 180
    hp_ = -math.degrees(math.atan2(d.z, Vector((d.x, d.y)).length))
    return (clamp(hy * w, -lim, lim), clamp(hp_ * w, *pitch_lim), 0)


def set_head(c, yaw, pitch, roll=0.0):
    c.headpiv.rotation_euler = (math.radians(pitch), math.radians(roll), math.radians(yaw))


def look_head(c, P, w=1.0, lim=100, pl=(-70, 40)):
    y, p, _ = head_to(c, P, w, lim, pl)
    set_head(c, y, p)


# =============================================================================== MOODS (blendable) + camera key light
MOODS = {
    #  sky low/mid/top, stars, fill (col, str), sun (energy, col, elev, azim: light comes FROM azim, 0 = +y), light groups, key (power, col), exposure
    "rink":    dict(sky=("#EBD2A2", "#A6BFCF", "#5580B4"), stars=0.0, fill=("#8FA3AE", 0.6), sun=(3.4, "#FFE0B0", 30, 28),
                    groups={"win": 0.5}, key=(55, "#FFF0DE"), ex=0.25),
    "sunny":   dict(sky=("#FFE2A6", "#8CC4F0", "#3474CC"), stars=0.0, fill=("#9DBAD6", 0.7), sun=(5.0, "#FFF0C8", 46, 24),
                    groups={}, key=(42, "#FFF6E8"), ex=0.1),
    "rain":    dict(sky=("#B9C2CA", "#8797A8", "#4F617A"), stars=0.0, fill=("#7C8EA2", 0.75), sun=(1.0, "#DDE6F0", 40, 30),
                    groups={"win": 1.0, "street": 0.6}, key=(70, "#EEF2FF"), ex=0.45),
    "autumn":  dict(sky=("#F2C68E", "#A9B8C6", "#6086AE"), stars=0.0, fill=("#A09A8C", 0.6), sun=(3.2, "#FFCF94", 20, 34),
                    groups={"win": 0.6}, key=(55, "#FFE8CE"), ex=0.25),
    "yard":    dict(sky=("#E6D5B6", "#A3B8CA", "#5E84B2"), stars=0.0, fill=("#93A2AE", 0.6), sun=(3.0, "#FFE4BC", 30, 205),
                    groups={"win": 0.5, "kit": 0.6}, key=(55, "#FFF0DE"), ex=0.28),
    "kitchen": dict(sky=("#E6D5B6", "#A3B8CA", "#5E84B2"), stars=0.0, fill=("#E8DCC8", 0.45), sun=(1.6, "#FFE4BC", 30, 205),
                    groups={"kit": 1.0, "win": 0.6}, key=(95, "#FFF0DE"), ex=0.3),
    "dusk":    dict(sky=("#F49A58", "#9A6CC0", "#22358A"), stars=0.25, fill=("#5566B0", 0.55), sun=(1.1, "#FFA070", 5, 215),
                    groups={"porch": 1.0, "kit": 1.0, "win": 1.0}, key=(62, "#FFE2C8"), ex=0.55),
    "night":   dict(sky=("#3A4FA8", "#1E3280", "#0B1648"), stars=1.0, fill=("#3346A0", 0.5), sun=(0.9, "#9DB4FF", 35, 160),
                    groups={"porch": 1.0, "kit": 1.0, "win": 1.0}, key=(78, "#E4EAFF"), ex=0.75),
    "dawn":    dict(sky=("#FF9A5A", "#8A6CC0", "#24357F"), stars=0.3, fill=("#6670B8", 0.55), sun=(1.2, "#FFA070", 3, 200),
                    groups={"porch": 0.6, "kit": 1.0, "win": 1.0}, key=(62, "#FFE2C8"), ex=0.6),
    "sunrise": dict(sky=("#FF8A48", "#FFB880", "#5C7ED8"), stars=0.0, fill=("#C89A7A", 0.6), sun=(6.0, "#FF9A48", 9, 200),
                    groups={"kit": 0.5, "win": 0.5}, key=(45, "#FFD8B0"), ex=0.35),
}


def setmood(a, b=None, u=0.0):
    D["mood"] = (a, b or a, clamp(u))


def _lc(h0, h1, u):
    a, b = srgb(h0), srgb(h1)
    return tuple(lerp(a[i], b[i], u) for i in range(3))


def apply_mood(t):
    a, b, u = D["mood"]
    A, B = MOODS[a], MOODS[b]
    els = sorted(D["sky"].color_ramp.elements, key=lambda e: e.position)
    for i in range(3):
        els[i].color = (*_lc(A["sky"][i], B["sky"][i], u), 1)
    D["staramt"].default_value = lerp(A["stars"], B["stars"], u)
    D["bg"].inputs[0].default_value = (*_lc(A["fill"][0], B["fill"][0], u), 1)
    D["bg"].inputs[1].default_value = lerp(A["fill"][1], B["fill"][1], u)
    en = lerp(A["sun"][0], B["sun"][0], u); el = lerp(A["sun"][2], B["sun"][2], u)
    az = D.get("sun_az") if D.get("sun_az") is not None else lerp(A["sun"][3], B["sun"][3], u)
    s = D["sun"]; s.data.energy = en; s.data.color = _lc(A["sun"][1], B["sun"][1], u)
    ar, er = math.radians(az), math.radians(el)
    frm = Vector((math.sin(ar) * math.cos(er), math.cos(ar) * math.cos(er), math.sin(er)))
    s.rotation_euler = (-frm).to_track_quat('-Z', 'Y').to_euler()
    for k, lst in D["lights"].items():
        g = lerp(A["groups"].get(k, 0.0), B["groups"].get(k, 0.0), u)
        for (l, en0) in lst:
            l.data.energy = en0 * g
    D["keyp"] = D.get("keyp_override") or lerp(A["key"][0], B["key"][0], u)
    D["key"].data.color = _lc(A["key"][1], B["key"][1], u)
    bpy.context.scene.view_settings.exposure = lerp(A["ex"], B["ex"], u) + D.get("ex_add", 0.0)
    nightish = lerp(1.0 if a in ("night", "dawn", "dusk") else 0.0, 1.0 if b in ("night", "dawn", "dusk") else 0.0, u)
    for m, (de, ne) in D["daynight"]:
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = lerp(de, ne, nightish)


def apply_key():
    k = D["key"]
    cm = bpy.context.scene.camera
    tg = D.get("tgt")
    p = cm.location.copy()
    if tg is None: k.data.energy = 0; return
    dvec = tg - p; dist = min(dvec.length, 30.0)
    f = dvec.normalized(); r = f.cross(Vector((0, 0, 1)))
    if r.length < 1e-3: r = Vector((1, 0, 0))
    r.normalize(); u = r.cross(f)
    lp = p - r * dist * 0.35 + u * dist * 0.45 - f * dist * 0.05
    rm = ROOMS.get(D.get("room"))
    if rm:
        lp.x = clamp(lp.x, *rm[0]); lp.y = clamp(lp.y, *rm[1]); lp.z = clamp(lp.z, rm[2][0], rm[2][1] - 0.2)
    k.location = lp
    k.rotation_euler = (p + f * dist - lp).to_track_quat('-Z', 'Y').to_euler()
    k.data.size = max(2.0, dist * 0.5)
    k.data.energy = D["keyp"] * (max(dist, 5.0) / 10.0) ** 2


# =============================================================================== shared set pieces
WIN = "#FFC266"


def winmat():
    m = mat(WIN, 0.3, emit=1.4)
    if not any(x[0] is m for x in D["daynight"]):
        D["daynight"].append((m, (1.2, 2.6)))
    return m


def house_a(x, y, yaw, w, wall, door, name, lights=None):
    p = house_lite((x, y, 0), w, 7.0, wall, "#8A4A3A", door, yaw, win=WIN, win_emit=1.4, name=name)
    winmat()
    if lights:
        a = math.radians(yaw)
        fwd = Vector((math.sin(a), -math.cos(a), 0))
        side = Vector((math.cos(a), math.sin(a), 0))
        c = Vector((x, y, 7.1)) + fwd * 4.1
        light_strand(c - side * w / 2, c + side * w / 2, n=12, sag=0.35, r=0.14, emit=2.6, name=name + "_lights")
    return p


def pine(x, y, s, P, snow=None):
    P.append(cyl(0.45 * s, 2.0 * s, (x, y, 1.0 * s), "#5A3A22", 8, 0.0))
    for r, zz in ((2.8, 3.0), (2.1, 5.0), (1.3, 6.8)):
        P.append(cone(r * s, 0.0, 2.6 * s, (x, y, zz * s), "#2E5A3F", 10))


def bare_tree(x, y, s, P, seed=0):
    rs = random.Random(seed)
    P.append(cyl(0.4 * s, 5.0 * s, (x, y, 2.5 * s), "#6B4A32", 8, 0.0))
    for i in range(5):
        a = rs.uniform(0, 6.28); L = rs.uniform(2.0, 3.2) * s
        o = cyl(0.14 * s, L, (0, 0, 0), "#6B4A32", 6, 0.0)
        p0 = Vector((x, y, (3.2 + i * 0.5) * s)); p1 = p0 + Vector((math.cos(a) * L * 0.7, math.sin(a) * L * 0.7, L * 0.7))
        place_between(o, p0, p1); bake(o); P.append(o)


def lamp_post(x, y, name, h=8.6):
    join([cyl(0.18, h, (x, y, h / 2), "#2E3442", 10, 0.02), cyl(0.38, 0.5, (x, y, 0.25), "#2E3442", 12, 0.03),
          box((0.9, 0.9, 0.18), (x, y, h + 0.15), "#2E3442", 0.04)], name)
    m = mat("#FFE2A8", 0.3, emit=3.0)
    if not any(x_[0] is m for x_ in D["daynight"]):
        D["daynight"].append((m, (1.0, 6.0)))
    box((0.7, 0.7, 0.8), (x, y, h - 0.35), m, 0.06, name=name + "_lamp")


def glints(region, n, seed, name, m=None):
    """Cartoon shine marks: pairs of short white bars at 40 deg, lying flat. One mesh."""
    rs = random.Random(seed)
    m = m or mat("#FFFFFF", 0.2, emit=1.1)
    P = []
    x0, x1, y0, y1, z = region
    for i in range(n):
        x, y = rs.uniform(x0, x1), rs.uniform(y0, y1)
        a = math.radians(40 + rs.uniform(-8, 8)); L = rs.uniform(0.9, 1.6)
        for k, (dd, ll) in enumerate(((0.0, L), (0.32, L * 0.55))):
            ox, oy = -math.sin(a) * dd, math.cos(a) * dd
            P.append(box((ll, 0.13, 0.012), (x + ox, y + oy, z), m, 0.0, rot=(0, 0, a)))
    return join(P, name)


def text_both(txt, center, size, m, board_th, name, yaw=0.0):
    """Text on both faces of a board centred at `center` (board faces ±y before yaw)."""
    a = text3d(txt, (0, -board_th / 2 - 0.02, 0), size, m, 0.04, rot=(math.pi / 2, 0, 0), name=name + "_f")
    b = text3d(txt, (0, board_th / 2 + 0.02, 0), size, m, 0.04, rot=(math.pi / 2, 0, math.pi), name=name + "_b")
    return a, b


# =============================================================================== SKATES
def skate_parts(col, metal="#D8DCE3", s=1.0, dx=0.0, dz=0.0, dy=0.0):
    """One skate in LEG-PIVOT coords (toe toward -y): boot, cuff, laces, holder, blade (blade bottom at z -2.34)."""
    P = [box((1.06 * s, 1.3 * s, 0.95 * s), (dx, -0.12 * s, (-1.55 * s) + dz), mat(col, 0.35), 0.12 * s),
         box((1.13 * s, 1.13 * s, 0.17 * s), (dx, 0.0, (-1.07 * s) + dz), mat(col, 0.35), 0.06 * s),
         box((0.5 * s, 0.08 * s, 0.07 * s), (dx, -0.79 * s, (-1.3 * s) + dz), "#3A3A3A", 0.0),
         box((0.5 * s, 0.08 * s, 0.07 * s), (dx, -0.79 * s, (-1.5 * s) + dz), "#3A3A3A", 0.0),
         box((0.5 * s, 0.08 * s, 0.07 * s), (dx, -0.79 * s, (-1.7 * s) + dz), "#3A3A3A", 0.0),
         box((0.34 * s, 1.15 * s, 0.16 * s), (dx, -0.1 * s, (-2.1 * s) + dz), "#7D838C", 0.03 * s),
         box((0.13 * s, 1.7 * s, 0.17 * s), (dx, -0.12 * s, (-2.255 * s) + dz), mat(metal, 0.18, metal=0.85), 0.03 * s),
         box((0.13 * s, 0.3 * s, 0.24 * s), (dx, -0.98 * s, (-2.16 * s) + dz), mat(metal, 0.18, metal=0.85), 0.05 * s, rot=(0.6, 0, 0))]
    if dy:
        for o in P: o.location.y += dy
    return P


def skate_pair(col, s, name):
    """A loose pair (prop): two skates side by side + a lace loop at the top. Origin = lace loop (hang point)."""
    P = skate_parts(col, s=s, dx=-0.32 * s, dz=0.95 * s, dy=-0.2 * s) + skate_parts(col, s=s, dx=0.32 * s, dz=0.85 * s, dy=0.2 * s)
    P.append(torus(0.35 * s, 0.05 * s, (0, -0.1 * s, 0.25 * s), "#F4F4F2", rot=(0, math.pi / 2, 0), seg=14, mseg=5))
    for sx in (-1, 1):
        o = cyl(0.04 * s, 1.0, (0, 0, 0), "#F4F4F2", 6, 0.0)
        place_between(o, (sx * 0.32 * s, -0.1 * s, -0.1 * s), (0, -0.1 * s, 0.25 * s)); bake(o); P.append(o)
    return joinb(P, name)


def skate_single(col, s, name):
    """One loose skate hanging from its cuff (origin at the cuff top)."""
    return joinb(skate_parts(col, s=s, dz=1.0 * s), name)


def add_skates(c, key):
    """Skate boots on a figure's legs (hidden until skates_on). Boot colour swappable (material slots 0/1)."""
    objs = []
    for p in (c.lgL, c.lgR):
        o = joinb(skate_parts("#F4F4F2"), c.name + "_skate"); o.parent = p
        objs.append(o)
    shoes = [o for o in c.lgL.children if o.name.startswith(c.name + "_shoe")] + \
            [o for o in c.lgR.children if o.name.startswith(c.name + "_shoe")]
    D["sk"][key] = (objs, shoes, c)
    for o in objs: o.hide_render = True


def skates_on(c, col="white"):
    objs, shoes, _ = D["sk"][c.name]
    m = mat(SKC.get(col, col), 0.35)
    for o in objs:
        o.hide_render = False
        o.data.materials[0] = m
        if len(o.data.materials) > 1: o.data.materials[1] = m
    for o in shoes: o.hide_render = True
    D["skon"][c.name] = True


def socks(which=(0, 1)):
    """Toby in socks (white, red band) instead of sneakers / skates on the given legs (0 = left, 1 = right)."""
    objs, shoes, _ = D["sk"]["toby"]
    for i in which:
        D["toby_socks"][i].hide_render = False
        objs[i].hide_render = True
        for o in shoes:
            if o.parent == (D["toby"].lgL if i == 0 else D["toby"].lgR): o.hide_render = True


def put(c, x, y, yaw=None, z=0.0, tilt=None):
    """Blox.at() + blade lift when the figure wears skates."""
    lift = SKZ * c.root.scale[0] if D["skon"].get(c.name) else 0.0
    if D["waffon"].get(c.name): lift += 0.13 * c.root.scale[0]
    c.at(x, y, yaw, z=z + lift, tilt=tilt)
    return c


# =============================================================================== SET A: the town rink + street
def board_run(P, x0, y0, x1, y1, h=2.8, th=0.4):
    """One straight run of hockey boards (cream panel, blue top rail, red kick plate)."""
    vx, vy = x1 - x0, y1 - y0; L = math.hypot(vx, vy); a = math.atan2(vy, vx)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    P.append(box((L, th, h - 0.55), (cx, cy, 0.5 + (h - 0.55) / 2 - 0.0), "#EFE7D4", 0.04, rot=(0, 0, a)))
    P.append(box((L, th + 0.08, 0.5), (cx, cy, 0.25), "#C8372D", 0.04, rot=(0, 0, a)))
    P.append(box((L, th + 0.22, 0.24), (cx, cy, h - 0.05), "#2F6FB6", 0.05, rot=(0, 0, a)))


def build_rink():
    grass = grass_mat("#6E8A52", "#8C9E5E", "parkgrass"); D["grass"] = grass
    bx(-200, 200, -200, 260, -0.3, -0.02, grass, name="ground")
    bx(-13.2, 13.2, -0.2, 32.2, -0.12, 0.0, mat("#7E878F", 0.8), name="rinkfloor")
    D["water_m"] = streak_mat("puddle", "#4F7486", "#7FA4B4", (0.03, 0.07), alpha=0.92, coat=0.0, scale=(0.12, 0.04, 1.0))
    D["water"] = bx(-12.8, 12.8, 0.2, 31.8, 0.0, WZ, D["water_m"], name="puddle")
    # thin melting / solid ice sheet for the flashbacks (year one, year two)
    D["rice_m"] = streak_mat("rinkice", "#BFE3F6", "#E6F5FC", (0.02, 0.12), coat=0.9)
    D["rinkice"] = bx(-12.8, 12.8, 0.2, 31.8, WZ, WZ + 0.08, D["rice_m"], name="rinkice")
    D["rinkice_loc"] = D["rinkice"].location.copy()
    D["rinkice"].hide_render = True
    D["rinkice_glints"] = glints((-12.0, 12.0, 1.0, 31.0, WZ + 0.09), 26, 7, "rinkice_glints", mat("#FFFFFF", 0.3, emit=0.5))
    D["rinkice_glints"].hide_render = True
    D["sparkle"] = empty((0, 0, -90), name="sparkle_none")      # (sun sparkles come from the glossy water itself)
    P = []
    board_run(P, -13.0, 0.0, -0.8, 0.0); board_run(P, 1.6, 0.0, 13.0, 0.0)
    board_run(P, -13.0, 32.0, 13.0, 32.0)
    board_run(P, -13.0, 0.0, -13.0, 32.0); board_run(P, 13.0, 0.0, 13.0, 32.0)
    for (x, y) in ((-13, 0), (13, 0), (-13, 32), (13, 32)):
        P.append(cyl(0.38, 3.0, (x, y, 1.5), "#2F6FB6", 12, 0.04))
    join(P, "board_rink")
    # the gate door (hinged at x -0.8, opens inward to +y)
    g = empty((-0.8, 0.0, 0.0), name="gatepiv")
    Q = []
    board_run(Q, -0.75, 0.0, 1.55, 0.0)
    gd = bake(join(Q, "board_gate")); gd.parent = g
    gd.location = (0.8, 0.0, 0.0)
    D["gate"] = g
    # CLOSED sign on two posts above the gate (hand painted, both faces); back face can say OPEN (year one flip)
    join([cyl(0.16, 9.0, (GATE.x - 1.85, -0.05, 4.5), "#8A5A34", 8, 0.02), cyl(0.16, 9.0, (GATE.x + 1.85, -0.05, 4.5), "#8A5A34", 8, 0.02)], "signposts")
    sg = empty((GATE.x, -0.05, SIGN_Z), name="signpiv"); D["sign"] = sg
    box((4.0, 0.16, 1.55), (0, 0, 0), "#F4E3BE", 0.05, parent=sg, name="signboard")
    box((4.2, 0.2, 0.12), (0, 0, 0.82), "#8A5A34", 0.03, parent=sg)
    box((4.2, 0.2, 0.12), (0, 0, -0.82), "#8A5A34", 0.03, parent=sg)
    red = mat("#C8272D", 0.5)
    f1, b1 = text_both("CLOSED", (0, 0, 0), 1.05, red, 0.16, "sign_closed")
    f1.parent = sg; b1.parent = sg
    f1.location = (0, 0.1, -0.38); f1.rotation_euler = (math.pi / 2, 0, math.pi)       # +y face (inside the rink)
    b1.location = (0, -0.1, -0.38); b1.rotation_euler = (math.pi / 2, 0, 0)            # -y face (street side)
    op = text3d("OPEN", (0, -0.1, -0.38), 1.15, mat("#2E8B3A", 0.5), 0.04, rot=(math.pi / 2, 0, 0), name="sign_open")
    op.parent = sg
    D["sign_closed_b"] = b1; D["sign_open"] = op
    # the drip on the sign's bottom edge
    D["drip"] = ball(0.11, (0, 0, -90), mat("#9CC9E6", 0.1, emit=0.3), sz=1.4, name="drip")
    # the row of FIVE outgrown pairs hanging on the inside of the near boards (smallest = tiny yellow)
    rowP = []
    for i, (x, col, s) in enumerate(((2.75, "blue", 0.92), (4.05, "purple", 0.84), (5.25, "orange", 0.76),
                                     (6.35, "green", 0.68), (7.35, "red", 0.62), (8.25, "yellow", 0.56))):
        o = skate_pair(SKC[col], s, f"rowpair{i}")
        o.location = (x, 0.95, 2.88); o.rotation_euler = (0.1, 0, 0.0); bake(o); rowP.append(o)
    D["row"] = join(rowP, "skate_row")
    # Grandma's bench (outside, right of the gate), seat faces +y (the rink)
    x, y = BENCH
    P = [box((4.6, 1.3, 0.25), (x, y, 1.45), "#8A5A34", 0.04), box((4.6, 0.25, 1.4), (x, y - 0.62, 2.35), "#8A5A34", 0.04)]
    for sx in (-2.0, 2.0):
        P += [box((0.25, 1.2, 1.4), (x + sx, y, 0.7), "#2E3442", 0.03), box((0.25, 0.25, 2.4), (x + sx, y - 0.6, 1.9), "#2E3442", 0.03)]
    join(P, "gbench")
    D["seat_z"] = 1.45
    # park path + street
    bx(GATE.x - 2.7, GATE.x + 2.7, -12.0, -0.2, -0.02, 0.04, mat("#B8B2A6", 0.8), name="parkpath")
    bx(-200, 200, -20.0, -12.0, -0.05, 0.03, streak_mat("asphalt", "#4E545C", "#5F666E", (0.25, 0.5), coat=0.2), name="road")
    bx(-200, 200, -12.0, -9.6, -0.05, 0.12, mat("#B8B2A6", 0.8), name="sidewalkN")
    bx(-200, 200, -22.4, -20.0, -0.05, 0.12, mat("#B8B2A6", 0.8), name="sidewalkS")
    join([box((2.2, 0.25, 0.02), (x0, -16.0, 0.04), "#F2D36A", 0.0) for x0 in range(-60, 61, 6)], "roadlines")
    cols = ["#6FA8DC", "#E8836E", "#86C46E", "#F2BE45", "#A98BDE", "#F07FA0", "#8FCB7A", "#E8A15A"]
    for i, x0 in enumerate((-40, -22, -4, 14, 32)):
        house_a(x0, -32.0, 180, 11, cols[i], "#5A3A2A", f"houseS{i}", True)
    # the street-side porch thermometer (Warmest December) on its own post in a front yard
    P = []
    for (x0, y0, s) in ((-30, 8, 1.3), (-28, 26, 1.4), (27, 6, 1.2), (28, 24, 1.35), (-10, 44, 1.5), (8, 46, 1.6), (22, 40, 1.3),
                        (-24, 40, 1.4), (-48, -26, 1.1), (48, -27, 1.1)):
        pine(x0, y0, s, P)
    join(P, "pines")
    P = []
    for i, (x0, y0) in enumerate(((-19, -6), (19, -6), (-22, 18), (22, 14), (0, 40))):
        bare_tree(x0, y0, 1.1, P, i)
    join(P, "baretrees")
    rs = random.Random(3); P = []
    for i in range(16):                                      # little green bushes on the lawns
        P.append(ball(rs.uniform(0.7, 1.1), (rs.uniform(-50, 50), rs.uniform(-27.5, -23.0), 0.3), "#4F8A3E", sz=0.7))
    join(P, "bushes")
    for i, (x0, y0) in enumerate(((-15.5, -2.4), (15.5, -2.4), (-15.5, 34.0))):
        lamp_post(x0, y0, f"post{i}")
    addlight("street", point_light((-15.5, -3.4, 8.2), "#FFC98A", 350, 1.5))
    addlight("street", point_light((15.5, -3.4, 8.2), "#FFC98A", 350, 1.5))
    for (x0, y0) in ((-22, -27.5), (14, -27.5), (32, -27.5), (-4, -27.5)):
        addlight("win", point_light((x0, y0, 4.0), "#FFB566", 160, 2.0))
    winmat()


# =============================================================================== SET B: Toby's house – backyard + kitchen
def fence_run(P, x0, y0, x1, y1, h=4.2, col="#9A6A44", col2="#86593A"):
    vx, vy = x1 - x0, y1 - y0; L = math.hypot(vx, vy); a = math.atan2(vy, vx)
    n = int(L / 0.9)
    ux, uy = vx / L, vy / L
    for i in range(n):
        u = (i + 0.5) / n
        P.append(box((0.82, 0.18, h - (0.25 if i % 2 else 0.0)), (x0 + vx * u, y0 + vy * u, (h - (0.25 if i % 2 else 0.0)) / 2),
                     col if i % 3 else col2, 0.03, rot=(0, 0, a)))
    for z in (1.1, h - 0.9):
        P.append(box((L, 0.2, 0.3), ((x0 + x1) / 2 - uy * 0.18, (y0 + y1) / 2 + ux * 0.18, z), col2, 0.03, rot=(0, 0, a)))


def build_yard():
    X = BX
    lawn = grass_mat("#6E8650", "#8E9A62", "lawn"); D["lawn"] = lawn
    bx(X - 60, X + 60, -80, 60, -0.3, -0.02, grass_mat("#5E7848", "#728A54", "outerlawn"), name="groundB")
    bx(X - 20, X + 20, -42, 0, -0.02, 0.0, lawn, name="lawnB")
    # ---- house (back wall = y 0, house body y 0..14), kitchen floor at KZ
    WALL = "#F2CF86"
    wall_x(0.0, X - 12.2, X + 12.2, 0.0, 10.8, [(X - 5.0, X - 2.6, KZ, 7.6), (X + 1.0, X + 6.0, 4.0, 8.0)], WALL, "wall_back")
    bx(X - 12.4, X - 12.0, 0.0, 14.0, 0.0, 10.8, WALL, name="wall_kl")
    bx(X + 12.0, X + 12.4, 0.0, 14.0, 0.0, 10.8, WALL, name="wall_kr")
    bx(X - 12.4, X + 12.4, 13.8, 14.2, 0.0, 10.8, "#F3E1C2", name="wall_kf")
    bx(X - 12.4, X + 12.4, 0.0, 14.0, 10.8, 11.1, "#FFF6E8", name="ceil_k")
    gable(X, 7.0, 25.6, 15.6, 11.1, 5.0, "#8A4A3A", "roofB")
    bx(X - 12.0, X + 12.0, 0.2, 13.8, 0.0, KZ, tile_mat(), name="kfloor")
    # door frame + window frame (white trim) + window sill
    join([bx(X - 5.2, X - 5.0, -0.3, 0.3, KZ, 7.8, "#FFFFFF"), bx(X - 2.6, X - 2.4, -0.3, 0.3, KZ, 7.8, "#FFFFFF"),
          bx(X - 5.2, X - 2.4, -0.3, 0.3, 7.6, 7.85, "#FFFFFF"),
          bx(X + 0.8, X + 1.0, -0.3, 0.3, 3.9, 8.2, "#FFFFFF"), bx(X + 6.0, X + 6.2, -0.3, 0.3, 3.9, 8.2, "#FFFFFF"),
          bx(X + 0.8, X + 6.2, -0.3, 0.3, 8.0, 8.2, "#FFFFFF"), bx(X + 0.7, X + 6.3, -0.45, 0.3, 3.8, 4.0, "#FFFFFF"),
          bx(X + 3.4, X + 3.6, -0.1, 0.1, 4.0, 8.0, "#FFFFFF")], "trim_back")
    # open back door leaf (swung into the kitchen)
    bx(X - 5.0, X - 4.8, 0.2, 2.6, KZ, 7.5, "#3B6FB6", 0.04, name="doorleaf")
    # porch deck, step, posts, roof, porch light
    join([bx(X - 12.2, X + 12.2, -4.2, 0.0, 0.0, KZ, planks("#B98A5A", "#A87A4C"), 0.0),
          bx(X - 3.2, X + 3.2, -5.5, -4.2, 0.0, 0.42, "#A87A4C", 0.03)], "porch")
    P = []
    for px in (-11.8, -2.9, 2.9, 11.8):
        P.append(bx(X + px - 0.25, X + px + 0.25, -4.15, -3.65, KZ, 8.2, "#FFFFFF", 0.03))
    P.append(bx(X - 12.6, X + 12.6, -4.7, 0.0, 8.2, 8.5, "#7A4A3A", 0.04))
    join(P, "porchposts")
    join([bx(X - 6.4, X - 5.8, -0.45, -0.2, 6.2, 7.0, "#2E3442", 0.03)], "porchlamp_base")
    pl = mat("#FFE2A8", 0.3, emit=4.0); D["daynight"].append((pl, (0.6, 5.0)))
    ball(0.32, (X - 6.1, -0.6, 6.5), pl, name="porchbulb")
    addlight("porch", point_light((X - 6.1, -1.4, 6.6), "#FFC27A", 520, 1.0))
    # hose reel on the wall (left of the door) – the coiled green hose is its own object (stowed / in use)
    join([cyl(0.18, 0.9, (REEL.x, REEL.y + 0.05, REEL.z), "#3A3A3A", 12, 0.02, rot=(math.pi / 2, 0, 0)),
          cyl(1.25, 0.12, (REEL.x, REEL.y - 0.2, REEL.z), "#C8372D", 24, 0.02, rot=(math.pi / 2, 0, 0)),
          cyl(1.25, 0.12, (REEL.x, REEL.y - 1.1, REEL.z), "#C8372D", 24, 0.02, rot=(math.pi / 2, 0, 0))], "reel")
    HC = []
    for k in range(5):
        HC.append(torus(0.62 + 0.11 * k, 0.11, (REEL.x, REEL.y - 0.4 - 0.16 * (k % 4), REEL.z), "#2E9E4A", rot=(math.pi / 2, 0, 0), seg=24, mseg=6))
    D["coil"] = joinb(HC, "hosecoil")
    D["coil_small"] = joinb([torus(0.55, 0.09, (REEL.x, REEL.y - 0.5, REEL.z), "#2E9E4A", rot=(math.pi / 2, 0, 0), seg=20, mseg=6)], "hosecoil_s")
    # skate hooks on the wall right of the window (six outgrown pairs hang there from 'train' on)
    join([bx(X + 6.8, X + 11.0, -0.35, -0.2, 6.2, 6.45, "#8A5A34", 0.03), bx(X + 6.8, X + 11.0, -0.35, -0.2, 3.95, 4.2, "#8A5A34", 0.03)], "hookrails")
    D["hookpairs"] = []
    for i, (col, s, x, z) in enumerate((("yellow", 0.52, 7.6, 6.15), ("red", 0.58, 9.0, 6.15), ("green", 0.64, 10.4, 6.15),
                                        ("orange", 0.7, 7.6, 3.9), ("purple", 0.76, 9.0, 3.9), ("blue", 0.84, 10.4, 3.9))):
        o = skate_pair(SKC[col], s, f"hookpair_{col}")
        D["hookpairs"].append((col, s, Vector((X + x, -0.95, z)), o))
    # birdbath (stone) with its dinner-plate of ice
    join([cyl(0.85, 0.3, (BATH.x, BATH.y, 0.15), "#A7A29A", 20, 0.04), cyl(0.42, 2.0, (BATH.x, BATH.y, 1.3), "#B6B0A6", 16, 0.04),
          cyl(1.35, 0.42, (BATH.x, BATH.y, 2.4), "#B6B0A6", 28, 0.06)], "birdbath")
    bice = streak_mat("bathice", "#BFE3F6", "#EAF7FD", (0.02, 0.1), coat=0.9)
    cyl(1.12, 0.06, (BATH.x, BATH.y, BATH_Z - 0.03), bice, 28, 0.0, name="bath_ice")
    glints((BATH.x - 0.7, BATH.x + 0.7, BATH.y - 0.7, BATH.y + 0.7, BATH_Z + 0.005), 3, 2, "bath_glints")
    # fence (left, right, back) + short runs from the house corners
    P = []
    fence_run(P, X - 20, 0.0, X - 20, -42.0); fence_run(P, X + 20, 0.0, X + 20, -42.0)
    fence_run(P, X - 20, -42.0, X + 20, -42.0)
    fence_run(P, X - 20, 0.0, X - 12.4, 0.0); fence_run(P, X + 12.4, 0.0, X + 20, 0.0)
    join(P, "fence")
    D["frost"] = join([ball(0.16, (X + sx * 20 + rs_, y, 4.05), mat("#E8F4FF", 0.4, emit=0.4), sz=0.5)
                       for sx in (-1, 1) for (y, rs_) in [(-1.0 - 2.2 * k, 0.05 * (k % 3)) for k in range(18)]], "frost")
    D["frost"].hide_render = True
    # wet concrete side path (waffle slide) on the right
    bx(X + 13.0, X + 18.0, -24.0, -1.0, -0.02, 0.06, streak_mat("wetpath", "#8E949A", "#A9AEB3", (0.08, 0.3), coat=0.6), name="wetpath")
    # the backyard rink: low wooden board frame on the lawn (Toby lays it out), water sheet (night) + ICE (dawn)
    x0, x1, y0, y1 = RINK_B
    Q = []
    for (a, b, c, d) in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)):
        vx, vy = c - a, d - b; L = math.hypot(vx, vy); ang = math.atan2(vy, vx)
        Q.append(box((L + 0.4, 0.4, 1.0), ((a + c) / 2, (b + d) / 2, 0.5), "#B07A48", 0.05, rot=(0, 0, ang)))
        Q.append(box((L + 0.5, 0.5, 0.14), ((a + c) / 2, (b + d) / 2, 1.0), "#F2E6CF", 0.03, rot=(0, 0, ang)))
    D["frame"] = join(Q, "board_frame"); D["frame"].hide_render = True
    D["ywater_m"] = streak_mat("ywater", "#2E4F7A", "#47699A", (0.02, 0.08), alpha=0.9, coat=0.7, scale=(0.12, 0.04, 1.0))
    D["ywater"] = bake(bx(-0.5, 0.5, -0.5, 0.5, 0.0, 0.14, D["ywater_m"], name="ywater"))
    D["ywater"].hide_render = True
    D["yice_m"] = streak_mat("yice", "#9FD3F0", "#D2EEFA", (0.02, 0.14), coat=0.9)
    D["yice"] = bx(x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, 0.0, 0.16, D["yice_m"], name="yice")
    D["yice"].hide_render = True
    D["yglints"] = glints((x0 + 0.8, x1 - 0.8, y0 + 0.8, y1 - 0.8, 0.165), 34, 11, "yglints")
    D["yglints"].hide_render = True
    # string lights (payoff): porch roof edge -> back fence, plus along both side fences
    S_ = []
    for xa, xb in ((-10.0, -14.0), (-3.4, -5.0), (3.4, 5.0), (10.0, 14.0)):
        S_.append(light_strand((X + xa, -4.6, 8.15), (X + xb, -41.8, 4.3), n=18, sag=2.2, r=0.17, emit=3.2, name="ystrand"))
    for sx in (-1, 1):
        S_.append(light_strand((X + sx * 19.9, -1.0, 4.35), (X + sx * 19.9, -41.0, 4.35), n=20, sag=0.6, r=0.15, emit=3.0, name="ystrand_f"))
    D["strands"] = join(S_, "ystrands"); D["strands"].hide_render = True
    # OPEN sign on the right fence (hand painted, flip of CLOSED), angled toward the yard
    sp_ = empty((X + 19.55, -11.0, 3.2), name="opensign"); sp_.rotation_euler = (0, 0, math.radians(-90 + 35))
    box((3.6, 0.14, 1.4), (0, 0, 0), "#F4E3BE", 0.05, parent=sp_)
    box((3.8, 0.18, 0.12), (0, 0, 0.74), "#8A5A34", 0.03, parent=sp_)
    box((3.8, 0.18, 0.12), (0, 0, -0.74), "#8A5A34", 0.03, parent=sp_)
    text3d("OPEN", (0, -0.1, -0.36), 1.1, mat("#2E8B3A", 0.5), 0.04, rot=(math.pi / 2, 0, 0), parent=sp_, name="opentext")
    D["opensign"] = sp_
    # neighbours' houses beyond the fences (backdrop)
    cols = ["#6FA8DC", "#E8836E", "#A98BDE", "#86C46E"]
    for i, (x, y, yaw) in enumerate(((X - 34, -18, 90), (X + 34, -16, -90), (X - 10, -58, 0), (X + 14, -58, 0))):
        house_a(x, y, yaw, 12, cols[i], "#5A3A2A", f"houseB{i}")
    P = []
    for (x, y, s) in ((X - 26, -40, 1.3), (X + 27, -38, 1.4), (X - 2, -50, 1.6), (X + 30, 4, 1.2), (X - 30, 6, 1.2)):
        pine(x, y, s, P)
    join(P, "pinesB")
    # patio wet-path puddle shine
    glints((X + 13.4, X + 17.6, -22.0, -2.0, 0.065), 8, 13, "pathglints")
    # ---- KITCHEN interior (behind the back wall)
    K = KZ
    join([bx(X - 1.6, X + 8.0, 0.2, 3.0, K, K + 2.6, "#4F8F86", 0.04), bx(X - 1.7, X + 8.0, 0.2, 3.2, K + 2.6, K + 2.85, "#EDEDED", 0.03),
          bx(X - 1.6, X + 0.6, 0.2, 2.6, K + 6.6, K + 9.6, "#4F8F86", 0.04)], "counter")
    join([bx(X + 8.3, X + 11.8, 0.2, 3.4, K, K + 8.6, "#E9EEF2", 0.1), bx(X + 8.4, X + 8.6, 3.4, 3.55, K + 1.4, K + 3.8, "#AEB5BE", 0.05),
          bx(X + 8.4, X + 8.6, 3.4, 3.55, K + 5.0, K + 7.2, "#AEB5BE", 0.05), bx(X + 8.3, X + 11.8, 3.38, 3.42, K + 4.6, K + 4.7, "#C9CDD3", 0.0)], "fridge")
    join([bx(X - 11.6, X - 7.6, 6.0, 10.0, K + 2.6, K + 2.85, "#8A5A34", 0.04)] +
         [bx(x - 0.15, x + 0.15, y - 0.15, y + 0.15, K, K + 2.6, "#6A4426") for x in (X - 11.2, X - 8.0) for y in (6.4, 9.6)], "ktable")
    join([cyl(0.08, 1.4, (X + 1.0, 6.0, K + 9.3), "#333333", 8, 0.0), cone(1.1, 0.35, 0.9, (X + 1.0, 6.0, K + 8.2), "#E8463A", 20)], "klamp")
    km = mat("#FFE6B8", 0.3, emit=4.0); D["daynight"].append((km, (4.0, 4.0)))
    ball(0.4, (X + 1.0, 6.0, K + 7.8), km, name="kbulb")
    addlight("kit", point_light((X + 1.0, 6.0, K + 7.4), "#FFD9A0", 900, 1.2))
    addlight("kit", point_light((X - 6.0, 9.0, K + 8.0), "#FFE6C4", 500, 2.0))
    addlight("kit", point_light((X + 4.0, 2.5, K + 6.0), "#FFE2B8", 300, 1.5))
    chair((X - 4.2, 7.0, K), yaw=TKYAW, m="#8A5A34", seat=1.6)
    # toaster on the counter
    T = (X + 3.0, 1.6, K + 2.85)
    join([bx(T[0] - 0.75, T[0] + 0.75, T[1] - 0.45, T[1] + 0.45, T[2], T[2] + 0.95, mat("#C9CDD3", 0.25, metal=0.6), 0.12),
          bx(T[0] - 0.55, T[0] + 0.55, T[1] - 0.25, T[1] - 0.12, T[2] + 0.9, T[2] + 0.97, "#2A2A2A", 0.0),
          bx(T[0] - 0.55, T[0] + 0.55, T[1] + 0.12, T[1] + 0.25, T[2] + 0.9, T[2] + 0.97, "#2A2A2A", 0.0),
          bx(T[0] + 0.75, T[0] + 0.88, T[1] - 0.1, T[1] + 0.1, T[2] + 0.3, T[2] + 0.5, "#2A2A2A", 0.02)], "toaster")
    D["toaster"] = Vector(T)
    winmat()


# =============================================================================== CAST
def summer(name, skin, shirt, shorts, shoes, hair, hat=None, extras=(), face="happy", scale=1.0):
    """A figure in shorts (skin-coloured legs + shorts blocks)."""
    c = Blox(name, skin=skin, shirt=shirt, pants=SKINS.get(skin, skin), shoes=shoes, arms=shirt, hair=hair, hat=hat,
             extras=list(extras), face=face, scale=scale)
    for p in (c.lgL, c.lgR):
        box((1.04, 1.04, 0.9), (0, 0, -0.4), shorts, 0.06, parent=p, name=name + "_shorts")
    return c


def bucket_hat(c, col):
    hp = c.headpiv
    cyl(0.68, 0.5, (0, 0.02, 1.42), col, 20, 0.08, parent=hp)
    cyl(1.0, 0.1, (0, 0.02, 1.2), col, 24, 0.03, parent=hp)


def build_cast():
    toby = Toby(); jay = Jay()
    D["sk"] = {}; D["skon"] = {}; D["waffon"] = {}
    D["jay_glasses"] = new_objs(lambda: jay._extra("glasses", "#111111"))
    jayp = summer("jayp", "brown", "#F07D1A", "#F2C230", "#FFFFFF", ("short", "#1E140E"), hat=("cap", "#D8262A"),
                  extras=[("hands",), ("glasses", "#111111"), ("stripe", "#FFD34A")], face="happy")
    gma = Blox("gma", skin="light", shirt="#7B4BB3", pants="#4A4A6A", shoes="#3A2A2A", arms="#7B4BB3", hair=("bun", "#D9D9DE"),
               extras=[("placket", "#F3E6F7"), ("roundglasses", "#B8892A"), ("hands",), ("pearls", "#FFFFFF"), ("scarf", "#D8262A")], face="smug")
    box((0.42, 0.12, 1.3), (-0.55, -0.6, 1.25), "#D8262A", 0.04, parent=gma.hip, name="gma_scarfend")
    mom = Blox("mom", skin="tan", shirt="#C8572D", pants="#3A3A5A", shoes="#5A3A2A", arms="#C8572D", hair=("long", "#5A3A22"),
               extras=[("hands",), ("stripe", "#F2D7A6")], face="happy")
    fisher = Blox("fisher", skin="light", shirt="#D9C9A0", pants="#4A5A6A", shoes="#3A2A1A", arms="#D9C9A0", hair=("short", "#9A9A9A"),
                  extras=[("hands",), ("beard", "#A8A8A8")], face="neutral")
    bucket_hat(fisher, "#6E7A3A")
    for sx in (-1, 1):                                   # open vest: two olive front panels + pockets
        box((0.75, 0.08, 1.85), (sx * 0.6, -0.52, 1.02), "#6E7A3A", 0.03, parent=fisher.hip, name="fisher_vest")
        box((0.42, 0.06, 0.38), (sx * 0.6, -0.58, 0.7), "#5C6830", 0.02, parent=fisher.hip, name="fisher_pocket")
    box((2.04, 1.04, 1.85), (0, 0.04, 1.02), "#6E7A3A", 0.05, parent=fisher.hip, name="fisher_vestback")
    mech = Blox("mech", skin="brown", shirt="#2F5597", pants="#2F5597", shoes="#2A2A2A", arms="#2F5597", hat=("cap", "#E8463A"),
                hair=("short", "#1E140E"), extras=[("hands",), ("placket", "#E8E8E8")], face="neutral")
    warm1 = summer("warm1", "tan", "#22B573", "#2B3A67", "#FFFFFF", ("ponytail", "#D9A441"), face="happy")
    warm2 = summer("warm2", "dark", "#F25CA2", "#3A3A3A", "#E8463A", ("curly", "#3A2414"), hat=("cap", "#3B82F6"), face="grin")
    kids = [Townie(i, party=False, scale=0.72) for i in (1, 2, 4, 7)]
    for k, col in zip(kids, ("#3B82F6", "#E8463A", "#22B573", "#F2C230")):
        k._hat("beanie", col, "#FFFFFF")
    adults = [Townie(i, party=False) for i in (3, 5)]
    adults[0]._extra("scarf", "#2EC4D6"); adults[1]._extra("scarf", "#F25CA2")
    D.update(toby=toby, jay=jay, jayp=jayp, gma=gma, mom=mom, fisher=fisher, mech=mech, warm1=warm1, warm2=warm2, kids=kids, adults=adults)
    D["cast"] = [toby, jay, jayp, gma, mom, fisher, mech, warm1, warm2] + kids + adults
    D["defface"] = {"toby": "neutral", "jay": "grin", "jayp": "happy", "gma": "smug", "mom": "happy", "fisher": "neutral",
                    "mech": "neutral", "warm1": "happy", "warm2": "grin"}
    for c in [toby, jay, mom, fisher] + kids:
        add_skates(c, c.name)
    # Toby extras: red scarf (night), frost on the beanie, the blue pair over his shoulder (hook), waffles under his sneakers
    D["toby_scarf"] = new_objs(lambda: toby._extra("scarf", "#D8262A"))
    D["toby_frost"] = [box((1.5, 1.46, 0.12), (0, 0.02, 1.72), mat("#F2FAFF", 0.5, emit=0.3), 0.05, parent=toby.headpiv, name="toby_frost")]
    fb = skate_single(SKC["blue"], 0.6, "shb_f"); fb.location = (0, -0.92, 0); fb.rotation_euler = (0, 0, math.pi / 2); bake(fb)
    bb = skate_single(SKC["blue"], 0.6, "shb_b"); bb.location = (0, 0.92, 0); bb.rotation_euler = (0, 0, math.pi / 2); bake(bb)
    lc = [box((0.06, 0.62, 0.05), (0, -0.55, 0.12), "#F4F4F2", 0.0, rot=(-0.35, 0, 0)), box((0.06, 0.62, 0.05), (0, 0.55, 0.12), "#F4F4F2", 0.0, rot=(0.35, 0, 0))]
    sp = joinb([fb, bb] + lc, "shoulderpair")
    sp.parent = toby.hip; sp.location = (-0.55, 0.0, 2.0)
    D["shoulder"] = sp
    D["toby_socks"] = []
    for p in (toby.lgL, toby.lgR):
        D["toby_socks"].append(joinb([box((1.0, 1.06, 0.4), (0, -0.03, -1.82), "#FAFAF6", 0.1), box((1.02, 1.08, 0.12), (0, -0.03, -1.58), "#D8262A", 0.03)], "toby_sock"))
        D["toby_socks"][-1].parent = p
    D["toby_waff"] = []
    for p in (toby.lgL, toby.lgR):
        D["toby_waff"].append(joinb([box((1.1, 1.2, 0.14), (0, -0.03, -2.08), "#D9A441", 0.04)] +
                                    [box((1.12, 0.06, 0.03), (0, -0.03 + d, -2.155), "#B9822E", 0.0) for d in (-0.4, 0.0, 0.4)] +
                                    [box((0.06, 1.22, 0.03), (d, -0.03, -2.155), "#B9822E", 0.0) for d in (-0.35, 0.0, 0.35)] +
                                    [box((1.16, 0.22, 0.5), (0, -0.03 + d, -1.92), "#9AA0A8", 0.02) for d in (-0.3, 0.3)], "toby_waffle"))
        D["toby_waff"][-1].parent = p
    D["toby_pants"] = mat("#8D8F96"); D["toby_wet"] = mat("#5C5F68", 0.3)
    D["scale0"] = {c.name: c.root.scale[0] for c in D["cast"]}


def who(k):
    if k.startswith("kid"): return D["kids"][int(k[3:])]
    if k.startswith("ad"): return D["adults"][int(k[2:])]
    return D[k]


# =============================================================================== small creatures + props
class Bird:
    """Small round red bird (generic cardinal-ish). Faces -y at yaw 0. Origin = between the feet."""

    def __init__(self, name="bird", s=1.0):
        self.root = empty((0, 0, -90), name=name); self.root.scale = (s, s, s)
        self.body = empty((0, 0, 0.35), self.root, name + "_body")
        red = "#D8262A"
        ball(0.34, (0, 0, 0.0), red, sx=0.85, sy=1.15, sz=0.9, parent=self.body)
        self.head = empty((0, -0.25, 0.32), self.body, name + "_head")
        ball(0.24, (0, 0, 0), red, parent=self.head)
        cone(0.1, 0.0, 0.22, (0, 0.05, 0.27), red, verts=6, rot=(-0.4, 0, 0), parent=self.head)
        cone(0.08, 0.0, 0.2, (0, -0.28, -0.02), "#F2A23A", verts=8, rot=(math.pi / 2, 0, 0), parent=self.head)
        for sx in (-1, 1):
            ball(0.045, (sx * 0.12, -0.2, 0.06), "#111111", parent=self.head)
        self.wings = []
        for sx in (-1, 1):
            w = empty((sx * 0.27, 0.05, 0.08), self.body, name + "_wing")
            box((0.08, 0.45, 0.3), (sx * 0.03, 0.05, -0.05), "#A81E22", 0.04, parent=w); self.wings.append(w)
        box((0.22, 0.4, 0.08), (0, 0.45, 0.12), "#A81E22", 0.03, rot=(0.5, 0, 0), parent=self.body)
        for sx in (-0.1, 0.1):
            box((0.04, 0.04, 0.3), (sx, 0, -0.33), "#5A3A22", 0.0, parent=self.body)

    def at(self, x, y, z, yaw=0.0):
        self.root.location = (x, y, z); self.root.rotation_euler = (0, 0, math.radians(yaw)); return self

    def pose(self, head=0.0, flap=0.0, hop=0.0, pitch=0.0):
        self.head.rotation_euler = (math.radians(pitch), 0, math.radians(head))
        for i, w in enumerate(self.wings):
            w.rotation_euler = (0, math.radians((70 * flap) * (1 if i else -1)), 0)
        self.body.location = (0, 0, 0.35 + hop)
        return self


class Thermo:
    """Big readable porch thermometer: white board, glass tube, red column (level 0..1). Faces -y."""

    def __init__(self, name, stick=0.0, s=1.0):
        self.root = empty((0, 0, -90), name=name); self.root.scale = (s, s, s)
        box((0.95, 0.14, 2.9), (0, 0, 0), "#F7F3EA", 0.08, parent=self.root)
        box((1.05, 0.12, 3.0), (0, 0.03, 0), "#7A4A2A", 0.06, parent=self.root)
        ticks = [box((0.28 if k % 2 else 0.4, 0.04, 0.05), (0.28, -0.08, -1.0 + 0.25 * k), "#333333", 0.0) for k in range(9)]
        tk = join(ticks, name + "_ticks"); tk.parent = self.root
        cyl(0.13, 2.3, (0, -0.1, 0.05), mat("#E8F0F6", 0.15), 12, 0.02, parent=self.root)
        ball(0.24, (0, -0.12, -1.2), mat("#E8262A", 0.3, emit=0.4), parent=self.root)
        self.col = cyl(0.095, 1.0, (0, 0, 0), mat("#E8262A", 0.3, emit=0.4), 10, 0.0, name=name + "_col")
        self.col.data.transform(Matrix.Translation((0, 0, 0.5)))
        self.col.parent = self.root; self.col.location = (0, -0.17, -1.12)
        self.frost = [ball(0.09, (dx, -0.2, dz), mat("#F4FAFF", 0.4, emit=0.6), sy=0.3, parent=self.root, name=name + "_frost")
                      for dx, dz in ((-0.25, 1.2), (0.3, 0.9), (-0.32, -0.3), (0.22, -0.9), (0.0, 1.32))]
        if stick > 0:
            cyl(0.08, stick, (0, 0.05, -1.45 - stick / 2), "#8A5A34", 8, 0.01, parent=self.root)
        self.level(0.5); self.frosty(False)

    def level(self, v):
        self.col.scale = (1, 1, max(0.02, 2.25 * clamp(v)))

    def frosty(self, on):
        for o in self.frost: o.hide_render = not on

    def at(self, loc, yaw=0.0, rot=None):
        self.root.location = Vector(loc)
        self.root.rotation_euler = rot if rot is not None else (0, 0, math.radians(yaw))
        show(self.root, True)
        return self


def waffle(name, s=1.0):
    return joinb([box((0.95 * s, 0.95 * s, 0.14 * s), (0, 0, 0), "#D9A441", 0.04)] +
                 [box((0.97 * s, 0.05 * s, 0.03 * s), (0, d * s, 0.075 * s), "#B9822E", 0.0) for d in (-0.3, 0.0, 0.3)] +
                 [box((0.05 * s, 0.97 * s, 0.03 * s), (d * s, 0, 0.075 * s), "#B9822E", 0.0) for d in (-0.3, 0.0, 0.3)], name)


def build_props():
    D["props"] = []

    def reg(k, o):
        D[k] = o; D["props"].append(k); o.rotation_mode = 'XYZ'; return o

    # Grandma's mug + steam
    reg("mug", joinb([cyl(0.4, 0.78, (0, 0, 0.39), "#C8372D", 24, 0.04), cyl(0.405, 0.14, (0, 0, 0.62), "#FFFFFF", 24, 0.02),
                      torus(0.22, 0.07, (0.46, 0, 0.42), "#C8372D", rot=(math.pi / 2, 0, 0), seg=14, mseg=6),
                      cyl(0.36, 0.03, (0, 0, 0.775), "#6A3A1E", 24, 0.0)], "mug"))
    sm = mat("#FFFFFF", 0.6, emit=0.5, alpha=0.32)
    D["steam"] = [ball(0.16, (0, 0, -90), sm, sx=0.8, sy=0.8, sz=1.8, name=f"steam{i}") for i in range(3)]
    # fishing: rod (along local -z from the hand), the line, a bobber, the caught small green skate, folding chair
    reg("rod", joinb([cyl(0.06, 5.6, (0, 0, -2.8), "#2E3442", 8, 0.0), cyl(0.12, 1.0, (0, 0, -0.2), "#8A5A34", 10, 0.01),
                      cyl(0.2, 0.25, (0, 0.18, -0.6), "#9AA0A8", 12, 0.02, rot=(math.pi / 2, 0, 0))], "rod"))
    reg("line", cyl(1.0, 1.0, (0, 0, 0), mat("#F4F4F2", 0.4, emit=0.5), 6, 0.0, name="fline"))
    reg("bobber", joinb([ball(0.16, (0, 0, 0.08), "#E8262A"), ball(0.16, (0, 0, -0.04), "#FFFFFF", sz=0.7)], "bobber"))
    reg("caught", skate_single(SKC["green"], 0.7, "caughtskate"))
    reg("wpair", skate_pair(SKC["white"], 1.0, "wpair"))
    reg("fchair", joinb([box((1.9, 1.7, 0.12), (0, 0, 1.45), "#2E7D4F", 0.02), box((1.9, 0.12, 1.6), (0, 0.85, 2.3), "#2E7D4F", 0.02)] +
                        [box((0.1, 0.1, 2.1), (sx * 0.9, 0, 0.95), "#9AA0A8", 0.0, rot=(sy * 0.45, 0, 0)) for sx in (-1, 1) for sy in (-1, 1)], "fchair"))
    # the ice machine (generic boxy blue resurfacer, no brand, no text) – body + opening hood
    im = empty((0, 0, -90), name="icemachine"); D["icem"] = im
    box((3.4, 5.2, 2.2), (0, 0, 1.6), "#2F6FB6", 0.18, parent=im)
    box((3.5, 1.2, 0.6), (0, 2.9, 0.9), "#9AA0A8", 0.06, parent=im)
    box((1.6, 1.2, 1.4), (0, 1.0, 3.2), "#2A4E86", 0.12, parent=im)
    box((1.6, 0.25, 1.4), (0, 1.75, 3.6), "#2A4E86", 0.06, parent=im)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(0.62, 0.5, (sx * 1.75, sy * 1.6, 0.62), "#222222", 16, 0.05, rot=(0, math.pi / 2, 0), parent=im)
    hp = empty((0, -1.2, 2.75), im, "icem_hood"); D["icem_hood"] = hp
    box((3.0, 1.6, 0.2), (0, -0.8, 0.0), "#3B82F6", 0.06, parent=hp)
    box((2.4, 1.2, 0.5), (0, -1.4, 2.3), "#4A4A4A", 0.08, parent=im)       # engine block under the hood
    D["props"].append("icem")
    # peas bag (plain green, no text) with two sneaker dents; sneakers (props); waffles (toaster); juice box; pool float; presents
    reg("peas", joinb([box((1.7, 1.2, 0.38), (0, 0, 0.19), mat("#4FA03A", 0.3), 0.18), box((1.72, 0.18, 0.4), (0, 0.62, 0.2), "#3E8A2E", 0.06),
                       ball(0.32, (-0.35, 0.05, 0.36), "#3E8A2E", sx=0.9, sy=1.3, sz=0.1), ball(0.32, (0.4, -0.05, 0.36), "#3E8A2E", sx=0.9, sy=1.3, sz=0.1),
                       ball(0.1, (0.1, -0.35, 0.37), "#8BD06A", sz=0.4), ball(0.1, (-0.6, -0.3, 0.37), "#8BD06A", sz=0.4)], "peas"))
    for k in ("sneakL", "sneakR"):
        reg(k, joinb([box((1.0, 1.4, 0.5), (0, 0, 0.25), "#F5F5F5", 0.12), box((1.04, 1.44, 0.14), (0, 0, 0.07), "#2F7A47", 0.04)], k))
    reg("waf1", waffle("waf1", 0.85)); reg("waf2", waffle("waf2", 0.85))
    reg("juice", joinb([box((0.32, 0.22, 0.48), (0, 0, 0.24), "#F2C230", 0.03), box((0.33, 0.23, 0.18), (0, 0, 0.3), "#F07D1A", 0.0),
                        cyl(0.025, 0.4, (0.08, 0, 0.62), "#FFFFFF", 6, 0.0, rot=(0, 0.3, 0))], "juice"))
    reg("float", joinb([torus(1.55, 0.55, (0, 0, 0), mat("#F48FB1", 0.25), seg=32, mseg=14)] +
                       [torus(1.55, 0.565, (0, 0, 0), "#FFFFFF", rot=(0, 0, a), seg=4, mseg=14) for a in ()], "poolfloat"))
    for i, (c1, c2) in enumerate((("#E8463A", "#F2C230"), ("#3B82F6", "#FFFFFF"), ("#22B573", "#E8463A"))):
        reg(f"gift{i}", joinb([box((1.0, 0.8, 0.8), (0, 0, 0.4), c1, 0.05), box((1.04, 0.16, 0.84), (0, 0, 0.4), c2, 0.0),
                               box((0.16, 0.84, 0.84), (0, 0, 0.4), c2, 0.0), ball(0.16, (0, 0, 0.86), c2, sx=1.6, sz=0.7)], f"gift{i}"))
    # thermometers: in Grandma's hand (on a stick), on the porch post, on a front-yard post on the street
    D["th_hand"] = Thermo("th_hand", stick=2.4, s=0.62)
    D["th_post"] = Thermo("th_post", s=0.82)
    D["th_post"].at((TPOST.x, TPOST.y - 0.36, 4.5))
    D["th_street"] = Thermo("th_street", stick=2.2, s=1.0)
    # leaves, frog, splash pools, ripple rings, breath, spray drops, scratch line, moon
    rs = random.Random(4)
    D["leaves"] = joinb([prism([(0, -0.35), (0.25, 0), (0, 0.35), (-0.25, 0)], 0.03, (rs.uniform(-11, 11), rs.uniform(2, 28), WZ + 0.01),
                               ("#D9772B", "#C8572D", "#E0A526", "#9A5A2A")[i % 4], name="leaf") for i in range(26)], "leaves")
    for o in [D["leaves"]]: o.rotation_mode = 'XYZ'
    D["props"].append("leaves")
    reg("frog", joinb([ball(0.42, (0, 0, 0.3), "#5FB04A", sx=1.1, sy=1.2, sz=0.75), ball(0.15, (-0.2, -0.32, 0.58), "#5FB04A"),
                       ball(0.15, (0.2, -0.32, 0.58), "#5FB04A"), ball(0.07, (-0.2, -0.44, 0.62), "#111111"), ball(0.07, (0.2, -0.44, 0.62), "#111111")], "frog"))
    wm = mat("#CFE8F6", 0.15, emit=0.35)
    D["drops"] = [[ball(0.13, (0, 0, -90), wm, name=f"drop{g}_{i}") for i in range(9)] for g in range(5)]
    rm_ = mat("#B9D3E0", 0.35)
    D["rings"] = [torus(1.0, 0.04, (0, 0, -90), rm_, seg=28, mseg=4, name=f"ring{i}") for i in range(6)]
    for o in D["rings"]: o.scale = (1, 1, 0.5)
    pm = mat("#F4F8FF", 0.6, emit=0.25)
    D["puffs"] = [[ball(0.22, (0, 0, -90), pm, name=f"puff{g}_{i}") for i in range(8)] for g in range(3)]
    D["spray"] = [ball(0.08, (0, 0, -90), mat("#BFE0F6", 0.1, emit=0.6), name=f"spray{i}") for i in range(30)]
    D["icespray"] = [ball(0.07, (0, 0, -90), mat("#FFFFFF", 0.2, emit=1.5), name=f"icesp{i}") for i in range(16)]
    D["hoseseg"] = [cyl(1.0, 1.0, (0, 0, 0), "#2E9E4A", 8, 0.0, name=f"hose{i}") for i in range(16)]
    reg("nozzle", joinb([cyl(0.14, 0.7, (0, 0, -0.35), "#E0A526", 10, 0.02), cyl(0.2, 0.2, (0, 0, -0.75), "#C8372D", 10, 0.02)], "nozzle"))
    reg("scratch", joinb([box((0.14, 1.0, 0.01), (math.sin(a) * 6.0, -math.cos(a) * 6.0, 0.17), mat("#FFFFFF", 0.3, emit=0.6), 0.0, rot=(0, 0, a))
                          for a in [math.radians(-80 + 8 * k) for k in range(18)]], "scratch"))
    reg("moon", ball(9.0, (0, 0, -90), mat("#F4F0DC", 0.3, emit=2.6), name="moon"))
    D["bird"] = Bird("bird", 1.0)
    D["breath"] = [ball(0.2, (0, 0, -90), mat("#EEF4FF", 0.6, emit=0.4, alpha=0.5), name=f"breath{i}") for i in range(3)]
    D["warm"] = point_light((0, 0, -60), "#FFC27A", 0, 1.2)
    D["jaylight"] = point_light((0, 0, -60), "#FFD8B0", 0, 1.5)


# =============================================================================== FX
def splash(t, t0, P, s=1.0, dur=0.5):
    """A crown of water drops + one ripple ring (puddle push)."""
    u = (t - t0) / dur
    if not (0 <= u < 1): return
    g = D["dpi"] % len(D["drops"]); D["dpi"] += 1
    for i, o in enumerate(D["drops"][g]):
        a = i * 2 * math.pi / 9 + 0.4
        r = (0.3 + 1.3 * u) * s
        o.hide_render = False
        o.location = Vector(P) + Vector((math.cos(a) * r, math.sin(a) * r, (2.2 * u - 3.4 * u * u) * s * (0.8 + 0.4 * (i % 3) / 2) + 0.05))
        k = s * (1.0 - 0.6 * u)
        o.scale = (k, k, k * 1.3)
    ring(t, t0, P, s * 1.2, dur * 1.6)


def ring(t, t0, P, s=1.0, dur=0.8):
    return                                  # (ripple rings read as glass 'buckets' in the glossy puddle - left out)
    u = (t - t0) / dur
    if not (0 <= u < 1): return
    o = D["rings"][D["rgi"] % len(D["rings"])]; D["rgi"] += 1
    o.hide_render = False
    o.location = Vector((P[0], P[1], P[2] if len(P) > 2 else WZ + 0.01))
    k = (0.4 + 2.4 * eout(u)) * s
    o.scale = (k, k, 0.5)


def puff(t, t0, P, s=1.0, dur=0.45, up=0.5):
    u = (t - t0) / dur
    if not (0 <= u < 1): return
    g = D["pfi"] % len(D["puffs"]); D["pfi"] += 1
    for i, o in enumerate(D["puffs"][g]):
        a = i * 2 * math.pi / 8 + 0.3
        o.hide_render = False
        r = (0.35 + 1.2 * eout(u)) * s
        o.location = Vector(P) + Vector((math.cos(a) * r, math.sin(a) * r * 0.8, (up * 0.6 + up * 0.4 * math.sin(a * 2)) * eout(u) * s))
        k = s * (0.5 + 1.0 * eout(u / 0.3)) * (1 - u) ** 0.8
        o.scale = (k, k, k)


def steam(t, top):
    for i, o in enumerate(D["steam"]):
        u = (t * 0.55 + i / 3.0) % 1.0
        o.hide_render = False
        o.location = Vector(top) + Vector((0.12 * math.sin(t * 2 + i * 2), 0.08 * math.cos(t * 1.7 + i), 0.15 + 1.1 * u))
        k = 0.7 + 0.8 * u - 1.2 * max(0, u - 0.6)
        o.scale = (max(0.05, k),) * 3


def breath(t, c, every=1.1):
    hp = c.head_pos(0.75, -0.25); f = c.face_dir()
    for i, o in enumerate(D["breath"]):
        u = ((t + i * every / 3) % every) / every
        o.hide_render = u > 0.7
        o.location = hp + f * (0.2 + 1.2 * u) + Vector((0, 0, 0.35 * u))
        k = 0.5 + 1.6 * u
        o.scale = (k, k, k)


def drip(t, t0, p0, p1):
    u = (t - t0) / 0.32
    if u < 0: o = D["drip"]; o.hide_render = False; o.location = Vector(p0) + Vector((0, 0, -0.05)); o.scale = (0.7, 0.7, 0.7); return
    if u >= 1: return
    o = D["drip"]; o.hide_render = False; o.scale = (1, 1, 1)
    o.location = Vector(p0).lerp(Vector(p1), u * u)


def ice_spray(t, P, amt=1.0, r0=0.6):
    for i, o in enumerate(D["icespray"]):
        a = i * 2 * math.pi / 16 + t * 9.0
        u = ((t * 2.6 + i * 0.37) % 1.0)
        o.hide_render = amt < 0.05
        r = r0 + 1.4 * u
        o.location = Vector((P[0] + math.cos(a) * r, P[1] + math.sin(a) * r, P[2] + 0.5 * u - 0.6 * u * u + 0.05))
        k = amt * (1 - u)
        o.scale = (k, k, k)


# =============================================================================== per-frame reset
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.root.parent = None
        c.root.rotation_mode = 'XYZ'
        c.root.location = (3000 + i * 30, 3000, 0); c.root.rotation_euler = (0, 0, 0); c.pose()
        s0 = D["scale0"][c.name]; c.root.scale = (s0, s0, s0)
        c.lgL.rotation_euler = (0, 0, 0); c.lgR.rotation_euler = (0, 0, 0)
        c.face(D["defface"].get(c.name, "neutral" if not c.name.startswith("townie") else ("happy", "grin")[int(c.name[6:]) % 2]))
        show(c.root, True)
    D["skon"] = {}; D["waffon"] = {}
    for objs, shoes, c in D["sk"].values():
        for o in objs: o.hide_render = True
        for o in shoes: o.hide_render = False
    for o in D["jay_glasses"] + D["toby_scarf"] + D["toby_frost"] + D["toby_waff"] + D["toby_socks"]: o.hide_render = True
    D["shoulder"].hide_render = True
    D["toby"].legL.data.materials[0] = D["toby_pants"]; D["toby"].legR.data.materials[0] = D["toby_pants"]
    for k in D["props"]:
        o = D[k]; o.parent = None; o.scale = (1, 1, 1); o.location = (0, 0, -90); show(o, False)
        if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = (1, 0, 0, 0)
        else: o.rotation_euler = (0, 0, 0)
    D["icem_hood"].rotation_euler = (0, 0, 0)
    for o in D["steam"] + D["spray"] + D["icespray"] + D["hoseseg"] + D["breath"] + D["rings"] + [D["drip"]]:
        o.hide_render = True; o.location = (0, 0, -90)
    for grp in D["drops"] + D["puffs"]:
        for o in grp: o.hide_render = True
    D["bird"].at(0, 0, -90); D["bird"].pose()
    for k in ("th_hand", "th_street"):
        show(D[k].root, False); D[k].root.location = (0, 0, -90); D[k].level(0.5); D[k].frosty(False)
    D["th_post"].level(0.5); D["th_post"].frosty(False)
    # set A dressing
    D["water"].hide_render = False; D["rinkice"].hide_render = True; D["rinkice_glints"].hide_render = True
    D["rinkice"].scale = (1, 1, 1); D["rinkice"].location = D["rinkice_loc"]
    D["rice_m"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1.0
    D["sparkle"].hide_render = True; D["row"].hide_render = False
    D["gate"].rotation_euler = (0, 0, 0)
    D["sign"].rotation_euler = (0, 0, 0); D["sign_open"].hide_render = True; D["sign_closed_b"].hide_render = False
    # set B dressing
    D["coil"].hide_render = False; D["coil_small"].hide_render = True
    for col, s, p, o in D["hookpairs"]:
        o.parent = None; o.hide_render = False; o.location = p; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
    for k in ("frame", "ywater", "yice", "yglints", "strands", "frost"):
        D[k].hide_render = True
    show(D["opensign"], False)
    D["ywater"].location = (0, 0, 0); D["ywater"].scale = (1, 1, 1)
    D["yice_m"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1.0
    D["warm"].data.energy = 0; D["warm"].location = (0, 0, -60)
    D["jaylight"].data.energy = 0; D["jaylight"].location = (0, 0, -60)
    D.update(tgt=None, keyp_override=None, room=None, pfi=0, dpi=0, rgi=0, ex_add=0.0, sun_az=None)
    setmood("rink")


def place(key, loc, rot=(0, 0, 0), parent=None, scale=None):
    o = D[key]; show(o, True); o.parent = parent; o.location = Vector(loc)
    if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = Euler(rot).to_quaternion()
    else: o.rotation_euler = Euler(rot)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o


# =============================================================================== people helpers
def arm_set(c, side, fwd, sidea):
    r = math.radians
    if side == "R": c.shR.rotation_euler = (r(-fwd), r(-sidea), 0)
    else: c.shL.rotation_euler = (r(-fwd), r(sidea), 0)


def stand(c, x, y, yaw, face=None, t=0.0, seed=0, amt=0.25, z=0.0, **kw):
    put(c, x, y, yaw, z=z); c.idle(t, seed, amt, **kw)
    if face: c.face(face)
    return c


def ready(c, t, seed=0, arms=62, fwd=14):
    """Ready skating pose: knees soft (slight squash), arms out, a little forward lean."""
    tr = 2.0 * math.sin(t * 2.3 + seed)
    c.pose(armL=(fwd, arms + tr), armR=(fwd, arms - tr), legL=6, legR=-4, lean=7, head=(0, -2, 0), squash=0.97, bob=-0.05)


def push(c, u, side="R", k=1.0, arms=68):
    """One skating PUSH (u 0..1): the push leg strikes back and out, then returns; lean in, arms balance."""
    s = math.sin(math.pi * clamp(u))
    lg = -42 * s * k
    c.pose(armL=(14 + 18 * s * (1 if side == "R" else -1), arms), armR=(14 - 18 * s * (1 if side == "R" else -1), arms),
           legL=lg if side == "L" else 8 * s, legR=lg if side == "R" else 8 * s, lean=8 + 10 * s * k, head=(0, -6 * s, 0),
           twist=6 * s * (1 if side == "R" else -1), squash=1 - 0.04 * s)
    p = c.lgR if side == "R" else c.lgL
    p.rotation_euler.y = math.radians((-22 if side == "R" else 22) * s * k)
    return s


def glide_leg(c, side="R", k=1.0, arms=78, t=0.0):
    """Gliding on one leg: the free leg trails back, lifted; arms out wide; small lean."""
    tr = 2.5 * math.sin(t * 2.0)
    c.pose(armL=(10, arms + tr), armR=(10, arms - tr), legL=-34 * k if side == "L" else 4, legR=-34 * k if side == "R" else 4,
           lean=10 * k, head=(0, -4, 0))
    return c


def spin_pose(c, k=1.0, arm_up=0.0):
    """Tight spin: arms pulled in (hugging), free leg crossed in front, then (arm_up) one arm up at the stop."""
    c.pose(armL=(lerp(70, 10, arm_up), lerp(-34, 6, arm_up)), armR=(lerp(70, 178, arm_up), lerp(-34, 4, arm_up)),
           legL=18 * k, legR=0, head=(0, -2, 0))
    c.lgL.rotation_euler.y = math.radians(-12 * k)


def sit_water(c, x, y, yaw, back=-12.0, z=0.0, arms=True):
    """Soft cartoon sit on the rink floor (bottom down, legs out, leaning back on both hands)."""
    c.at(x, y, yaw, z=z - 1.47)
    c.pose(armL=(-26, 18) if arms else (20, 8), armR=(-26, 18) if arms else (20, 8), legL=90 + back, legR=86 + back, lean=back, head=(0, 4, 0))
    return c


def hold_mug(c, side="R", fwd=55, sip=0.0, t=0.0, steam_on=True):
    sh = c.shR if side == "R" else c.shL
    f = lerp(fwd, 128, sip)
    sh.rotation_euler = (math.radians(-f), math.radians(-6 if side == "R" else 6), 0)
    h = hand_c(c, side, 1.95)
    yaw = c.root.rotation_euler.z if c.root.rotation_mode == 'XYZ' else 0.0
    o = place("mug", h + Vector((0, 0, -0.36)), (0, 0, yaw + (math.pi if side == "L" else 0) - math.pi / 2), scale=c.root.scale[0])
    if steam_on and sip < 0.3: steam(t, o.location + Vector((0, 0, 0.78)))
    return o.location


def hold_thermo(c, side="L", fwd=48, look=True, level=0.8):
    """Grandma holds her porch thermometer on a stick in front of her, reading it."""
    arm_set(c, side, fwd, 8)
    h = hand_c(c, side, 1.95)
    yaw = c.root.rotation_euler.z if c.root.rotation_mode == 'XYZ' else 0.0
    th = D["th_hand"]
    th.at(h + Vector((0, 0, 0.62 * 1.5 + 0.2)), rot=(0, 0, yaw + math.pi))
    th.level(level)
    if look: look_head(c, th.root.location, 1.0)
    return th


def hose_line(pts, segs=None):
    """Lay the hose segments along a polyline (list of Vectors)."""
    segs = segs or D["hoseseg"]
    # resample to len(segs)+1 points
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
    tot = L[-1]; n = len(segs)
    def at(s):
        for i in range(len(pts) - 1):
            if s <= L[i + 1] or i == len(pts) - 2:
                u = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); return pts[i].lerp(pts[i + 1], clamp(u))
    Q = [at(tot * k / n) for k in range(n + 1)]
    for o, a, b in zip(segs, Q, Q[1:]):
        o.hide_render = False
        place_between(o, a, b, 0.13)


def spray(t, P, d, amt=1.0, spread=0.5, L=6.0):
    """Gentle fan of water drops from the nozzle at P along direction d (arcs down onto the lawn)."""
    d = Vector(d).normalized(); side = Vector((-d.y, d.x, 0))
    for i, o in enumerate(D["spray"]):
        u = (t * 1.9 + i * 0.137) % 1.0
        f = ((i * 7) % 11) / 10.0 - 0.5
        o.hide_render = amt < 0.05
        pos = Vector(P) + (d + side * f * spread) * L * u + Vector((0, 0, 1.4 * u - 4.2 * u * u))
        if pos.z < 0.2: pos.z = 0.2
        o.location = pos
        k = amt * (0.7 + 0.6 * u)
        o.scale = (k, k, k)


# =============================================================================== the SHOTS
def make_shots(S):
    T = D["T"]; sp = T["span"]
    shots = []
    toby, jay, jayp, gma, mom, fisher, mech, warm1, warm2 = (D[k] for k in ("toby", "jay", "jayp", "gma", "mom", "fisher", "mech", "warm1", "warm2"))
    kids, adults, bird = D["kids"], D["adults"], D["bird"]

    def shot(t0, fn, place_, desc, kind="std", people=1, cu=False):
        shots.append((t0, fn, place_, desc, kind, people, cu))

    def W(b, i):
        return T[b][i]

    Y = {k: T[k] for k in ("refrain1", "refrain2", "refrain3", "refrain4", "refrain5")}

    # ------------------------------------------------------------ shared rink dressing
    def gma_bench(t, face="smug", level=0.8, look=True):
        gma.sit(BENCH.x - 0.8, BENCH.y + 0.1, 180, seat=D["seat_z"], armR=(30, 6))
        gma.face(face)
        hold_thermo(gma, "L", 44, look, level)

    def sign_pos():
        return Vector((GATE.x, -0.05, 7.15))

    # ================= HOOK (frame 0 designed first)
    T0 = Vector((-1.9, 5.4))                              # Toby in the puddle, left of the gate/sign, the skate row to his right

    def hook_toby(t):
        skates_on(toby, "white")
        put(toby, T0.x, T0.y, 180 - 14)
        ready(toby, t, 1, 26, 4)
        toby.face("neutral")

    def frame0(S, t):
        setmood("rink")
        D["sparkle"].hide_render = False
        u = clamp(t / 1.8)
        cam(S, t, 0.0, 1.75, Vector((-2.2, 11.8, 7.4)), Vector((-0.6, 11.3, 7.3)), Vector((-0.2, 0.0, 5.3)), Vector((0.6, 0.0, 5.1)), lens=22, k=0.6)
        hook_toby(t)
        gma_bench(t)
        ring(t, -0.3, (T0.x + 0.6, T0.y - 0.3, WZ + 0.01), 1.0, 2.6)

    shot(0.0, frame0, "A", "FRAME 0: the town rink is a grey-blue PUDDLE inside white boards; Toby BIG in front, ankle-deep in new WHITE skates, last year's blue pair over his shoulder, ready pose, flat face; behind him the gate with a big hand-painted CLOSED sign and the row of five smaller pairs on the boards; Grandma on the bench beyond, reading her thermometer (plant). Slow truck along the skate row", people=2)

    t_cl = W("hook", 6) - 0.06                            # 'The rink never opens.'

    def h2(S, t):
        setmood("rink")
        D["sparkle"].hide_render = False
        hook_toby(t)
        gma_bench(t)
        sgn = sign_pos()
        hp = toby.head_pos()
        # CU of the sign (drip falls) -> crane down to Toby's flat face under it
        u = ease(ramp(t, t_cl + 0.3, sp["hook"][1] - 0.2))
        g = Vector((sgn.x, sgn.y, sgn.z - 0.3)).lerp(Vector((hp.x + 0.5, hp.y - 1.0, hp.z + 0.45)), u)
        p = Vector((sgn.x - 0.4, 7.6, sgn.z - 0.6)).lerp(Vector((hp.x + 0.9, hp.y + 5.2, hp.z + 0.7)), u)
        C(S, p, g, 26)
        drip(t, W("hook", 8), (sgn.x + 0.9, sgn.y + 0.12, sgn.z - 0.82), (sgn.x + 0.9, sgn.y + 0.12, WZ))
        ring(t, W("hook", 8) + 0.3, (sgn.x + 0.9, 0.9, WZ + 0.01), 0.5, 0.8)

    shot(t_cl, h2, "A", "'The rink never opens.': close on the CLOSED sign - a drip falls off its edge - then crane down to Toby's flat face under it", people=1, cu=True)

    # ================= REFRAIN 1: five past winters, flip-book match cuts (same framing, Toby smaller each time)
    r1 = Y["refrain1"]
    WINTERS = [("white", 1.0, "rink"), ("blue", 0.9, "rain"), ("green", 0.8, "autumn"), ("red", 0.7, "rink"), ("yellow", 0.6, "sunny")]
    r1_t = [sp["refrain1"][0]] + [r1[i] - 0.03 for i in range(1, 5)]

    def r1_fn(i):
        col, sc, mood = WINTERS[i]

        def f(S, t):
            setmood(mood)
            D["row"].hide_render = i > 0
            if mood == "sunny": D["sparkle"].hide_render = False
            toby.root.scale = (sc, sc, sc)
            skates_on(toby, col)
            x, y = T0.x - 0.6, T0.y - 0.6
            put(toby, x, y, 180 - 6)
            tw = r1[i] - 0.04
            u = clamp((t - tw) / 0.22)
            push(toby, u, "R" if i % 2 == 0 else "L", 1.0)
            toby.face("neutral")
            foot = hand_c(toby, "R", 1.0)
            splash(t, tw + 0.1, (x + (0.9 if i % 2 == 0 else -0.9) * sc, y - 1.2 * sc, WZ), 0.9 * sc)
            if i == 1:                                    # rain winter
                rf = D["rainfx"]; rf.at(t, (x, y + 4, 0), 0, 1.0)
            if i == 2:
                place("leaves", (0, 0, 0))
            if i == 3:
                place("frog", (4.3, 0.55, 2.95), (0, 0, math.radians(180 + 20)))
            gma_bench(t, level=(0.8, 0.75, 0.7, 0.85, 0.95)[i])
            # one continuous slow drift across all five cuts (reads as one shot in which Toby shrinks)
            cam(S, t, sp["refrain1"][0], sp["refrain1"][1], Vector((0.6, 13.8, 6.6)), Vector((-0.6, 13.4, 6.5)),
                Vector((-1.4, 2.0, 3.9)), Vector((-1.8, 2.0, 3.7)), lens=24, k=1.0)
        return f

    for i in range(5):
        col, sc, mood = WINTERS[i]
        shot(r1_t[i], r1_fn(i), "A", f"REFRAIN 1 (GLIDE {i + 1}): flip-book match cut, same framing - winter {('this year', 'last year', 'two years ago', 'three years ago', 'year one')[i]}: Toby {('', 'a bit smaller', 'smaller', 'small', 'tiny')[i]} in {col} skates pushes off hard - SPLASH, goes nowhere; CLOSED sign behind" + (", rain" if i == 1 else "") + (", leaves floating" if i == 2 else "") + (", a frog on the boards" if i == 3 else ""), "refrain", people=2)

    # ================= RINK: year one melted / year two broke
    t_y2 = W("rink", 4) - 0.1

    def melted(S, t):
        setmood("sunny")
        D["row"].hide_render = True
        t0 = sp["rink"][0]
        m = ramp(t, t0, W("rink", 3) + 0.5)                # ice turns to water from the edges in
        D["rinkice"].hide_render = m > 0.98
        D["rice_m"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1.0 - 0.95 * m
        D["rinkice_glints"].hide_render = m > 0.4
        D["sparkle"].hide_render = m < 0.4
        # sign flips OPEN -> CLOSED on 'melted.'
        fl = ease(ramp(t, W("rink", 3) - 0.05, W("rink", 3) + 0.3))
        D["sign"].rotation_euler = (0, 0, math.pi * (1 - fl))
        D["sign_closed_b"].hide_render = True
        D["sign_open"].hide_render = False
        D["gate"].rotation_euler = (0, 0, math.radians(95))
        toby.root.scale = (0.6, 0.6, 0.6); skates_on(toby, "yellow")
        put(toby, GATE.x, -0.7, 180 - 5)
        toby.idle(t, 2, 0.15); toby.face("neutral")
        look_head(toby, Vector((0, 14, 0.5)).lerp(sign_pos(), fl * 0), 0.5)
        gma_bench(t, level=0.95)
        cam(S, t, t0, t_y2, Vector((5.0, 10.8, 5.8)), Vector((4.0, 10.0, 5.5)), Vector((0.4, 0.0, 3.6)), Vector((0.4, 0.0, 3.4)), lens=22)

    shot(sp["rink"][0], melted, "A", "'Year one, it melted.': bright sun - the rink's thin ice turns to water from the edges in; little Toby (tiny yellow skates) at the gate; the sign above flips from OPEN to CLOSED on 'melted.'", people=2)

    def broke(S, t):
        setmood("rink")
        D["row"].hide_render = True
        D["water"].hide_render = True
        D["rinkice"].hide_render = False; D["rinkice_glints"].hide_render = False
        D["rinkice"].location = D["rinkice_loc"] - Vector((0, 0, WZ))
        ix, iy = 4.8, 7.6
        D["icem"].hide_render = False; show(D["icem"], True)
        D["icem"].location = (ix, iy, 0.08); D["icem"].rotation_euler = (0, 0, math.radians(-150))
        hood = ease(ramp(t, t_y2, W("rink", 7) + 0.05))
        D["icem_hood"].rotation_euler = (math.radians(-78 * hood), 0, 0)
        puff(t, W("rink", 7) + 0.02, Vector((ix - 1.0, iy - 1.3, 3.6)), 1.0, 0.7, 1.2)
        # the mechanic scratches his head
        mx, my = ix + 2.6, iy + 2.8
        stand(mech, mx, my, yaw_to(mx, my, ix, iy) + 35, "worried", t, 4, 0.1, z=0.08)
        s = math.sin(t * 14.0)
        mech.pose(armR=(150 + 6 * s, 30), armL=(10, 8), head=(10, 6, 8))
        D["gate"].rotation_euler = (0, 0, math.radians(95))
        toby.root.scale = (0.7, 0.7, 0.7); skates_on(toby, "red")
        put(toby, GATE.x, -0.8, 180 - 10)
        toby.idle(t, 2, 0.15); toby.face("neutral")
        look_head(toby, Vector((ix, iy, 2.0)), 0.6)
        gma_bench(t)
        cam(S, t, t_y2, sp["rink"][1], Vector((-6.0, 17.6, 8.2)), Vector((-5.4, 16.8, 8.0)), Vector((2.6, 3.4, 2.4)), Vector((2.6, 3.2, 2.4)), lens=22)

    shot(t_y2, broke, "A", "'Year two, it broke.': the rink's ice machine (generic blue box on four wheels, no text) stuck mid-rink, hood up, a puff of steam on 'broke.'; a mechanic scratches his head; slightly bigger Toby (red skates) at the gate", people=3)

    # ================= FISHING: year three
    FCH = Vector((3.6, 3.9))                              # folding chair in the puddle (he faces -x)
    t_c = W("fishing", 8) - 0.15                          # 'He caught my skate.'

    def fisherman_sit(t, x=None, y=None, yaw=245):
        x = FCH.x if x is None else x; y = FCH.y if y is None else y
        place("fchair", (x, y, 0.0), (0, 0, math.radians(yaw)))
        fisher.sit(x, y, yaw, seat=1.45, armR=(70, 6), armL=(40, -8))
        fisher.face("neutral")

    def rod_to(c, target):
        """Aim the right arm at `target` and hold the rod from the hand straight toward it; returns the rod tip."""
        aim_arm(c, "R", target)
        h = hand_c(c, "R", 1.95)
        d = (Vector(target) - h).normalized()
        o = place("rod", h)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (-d).to_track_quat('Z', 'Y')
        L = (Vector(target) - h).length
        o.scale = (1.0, 1.0, max(0.3, L / 5.6))
        return Vector(target)

    def fisher_line(tip, end, bob=True):
        place_between(D["line"], tip, end, 0.025); show(D["line"], True)
        if bob: place("bobber", end)

    def fishing1(S, t):
        setmood("autumn")
        D["row"].hide_render = True
        fisherman_sit(t)
        tip = rod_to(fisher, Vector((-1.4, 6.6, 3.2 + 0.08 * math.sin(t * 1.3))))
        end = Vector((tip.x, tip.y, WZ + 0.02))
        fisher_line(tip, end)
        ring(t, sp["fishing"][0] - 0.2, (end.x, end.y, WZ + 0.01), 0.6, 1.4)
        toby.root.scale = (0.8, 0.8, 0.8); skates_on(toby, "green")
        socks((1,))
        put(toby, GATE.x + 0.2, -1.3, 180 + 12)
        toby.idle(t, 2, 0.12); toby.lgR.rotation_euler.x = math.radians(-14); toby.face("neutral")
        look_head(toby, Vector((FCH.x, FCH.y, 2.4)), 0.7)
        gma_bench(t, level=0.7)
        cam(S, t, sp["fishing"][0], t_c, Vector((-3.4, 14.6, 6.8)), Vector((-2.8, 13.8, 6.6)), Vector((1.8, 2.6, 2.8)), Vector((1.8, 2.4, 2.8)), lens=22)

    shot(sp["fishing"][0], fishing1, "A", "'Year three, a man went fishing in it.': puddle again - a calm fisherman (bucket hat, vest) on a folding chair INSIDE the rink, line in the water; Toby (green skates, a bit bigger) at the gate, deadpan", people=3)

    def fishing2(S, t):
        setmood("autumn")
        D["row"].hide_render = True
        fisherman_sit(t)
        up = ease(ramp(t, t_c - 0.05, W("fishing", 9) + 0.2))          # reels up (the rod bends up), then swings it over to Toby
        sw = ease(ramp(t, W("fishing", 10), W("fishing", 11) + 0.35))
        tgt = Vector((-1.4, 6.6, 3.2)).lerp(Vector((1.8, 2.6, 6.6)), up).lerp(Vector((GATE.x + 0.9, 0.5, 6.0)), sw)
        tip = rod_to(fisher, tgt)
        Lline = lerp(tip.z - WZ, 1.7, up)
        end = tip - Vector((0, 0, Lline))
        toby.root.scale = (0.8, 0.8, 0.8); skates_on(toby, "green")
        socks((1,))
        tx, ty = GATE.x + 0.2, -1.3
        put(toby, tx, ty, 180 + 20)
        toby.idle(t, 2, 0.1); toby.lgR.rotation_euler.x = math.radians(-14); toby.face("neutral")
        grab = t > W("fishing", 11) + 0.42
        if grab:
            aim_arm(toby, "L", end + Vector((0, 0, -0.1)))
            hL = hand_c(toby, "L", 2.0)
            place("caught", hL + Vector((0, 0, -0.05)), (0, 0, math.radians(100)))
        else:
            sw2 = math.sin(t * 7.0) * 0.12 * up
            place("caught", end + Vector((sw2, 0, 0)), (0, 0, math.radians(95 + 20 * math.sin(t * 3))))
            fisher_line(tip, end + Vector((sw2, 0, 0)), bob=False)
            if up > 0.3:
                o = D["drops"][4][0]; uu = ((t * 3.0) % 1.0)
                o.hide_render = False; o.location = end + Vector((0, 0, -1.25 - 1.6 * uu)); o.scale = (0.6, 0.6, 0.9)
        look_head(toby, D["caught"].location, 0.8)
        ring(t, t_c + 0.15, (-1.4, 6.6, WZ + 0.01), 0.7, 0.9)
        cam(S, t, t_c, sp["fishing"][1], Vector((-1.8, 6.8, 5.4)), Vector((-1.5, 6.2, 5.3)), Vector((0.9, -0.4, 4.0)), lens=26)

    shot(t_c, fishing2, "A", "'He caught my skate.': medium close - the rod bends, he reels up: one small green SKATE dangles from the hook by its laces, dripping; he swings it over and Toby (one skate on, one foot in a sock) takes it, flat face", people=2, cu=True)

    # ================= BACKYARD: So I trained.
    def yard(mood="yard"):
        setmood(mood)

    def gma_window(t, mug=True, face="smug", x=None):
        x = BX + 3.6 if x is None else x
        stand(gma, x, 3.9, 0, face, t, 7, 0.05, z=KZ)
        if mug: hold_mug(gma, "R", 58, 0.0, t, steam_on=False)

    def lace(S, t):
        yard()
        x, y = BX - 1.4, STEP.y + 0.6
        skates_on(toby, "white")
        toby.sit(x, y, 0, seat=KZ - 0.125, legL=62, legR=62)
        toby.root.location.z += 0.0
        pull = ease(ramp(t, W("train", 2) - 0.12, W("train", 2) + 0.1)) * (1 - ease(ramp(t, W("train", 2) + 0.25, W("train", 2) + 0.5)))
        toby.pose(armL=(lerp(46, 120, pull), -6), armR=(lerp(46, 120, pull), -6), legL=62, legR=62, lean=lerp(32, 6, pull),
                  head=(0, lerp(30, 0, pull) + nod(t, W("train", 2) + 0.3, 16, 0.4), 0))
        toby.face("determined" if t > W("train", 2) - 0.1 else "neutral")
        gma_window(t)
        cam(S, t, sp["train"][0], sp["train"][1], Vector((BX + 1.0, -13.4, 5.2)), Vector((BX + 0.4, -12.6, 5.1)),
            Vector((BX - 3.6, -2.6, 2.6)), Vector((BX - 3.8, -2.6, 2.6)), lens=24)

    shot(sp["train"][0], lace, "B", "'So I trained.': Toby's BACKYARD (winter lawn, fence, the coiled green garden hose on its reel = plant, thermometer on the porch post): Toby on the porch edge laces his white skates, one hard pull, determined nod; Grandma in the kitchen window", people=2)

    # ================= REFRAIN 2: training (birdbath x2, peas x2, waffles x1)
    r2 = Y["refrain2"]

    def bath_toby(t, tw_list, face="neutral"):
        skates_on(toby, "white")
        turn = 0.0
        for tw in tw_list:
            turn += 45 * ease(clamp((t - tw + 0.02) / 0.18))
        put(toby, BATH.x, BATH.y, -20 + turn, z=BATH_Z)
        toby.pose(armL=(10, 82), armR=(10, 82), legR=-28, legL=0, lean=6, head=(0, -6, 0))
        toby.face(face)

    def bird_rim(t, look=None, a=40.0):
        bx_ = BATH.x + 1.15 * math.cos(math.radians(a)); by_ = BATH.y + 1.15 * math.sin(math.radians(a))
        bird.at(bx_, by_, 2.6, yaw_to(bx_, by_, *(look or (BATH.x, BATH.y))))
        return Vector((bx_, by_, 2.6))

    def r2a(S, t):
        yard()
        bath_toby(t, [r2[0], r2[1]])
        bp = bird_rim(t, a=-50)
        hy = (math.degrees(toby.root.rotation_euler.z) + 10) * 0.8
        bird.pose(head=hy % 360 - 180 if False else -hy * 0.5)
        cam(S, t, sp["refrain2"][0], r2[2], Vector((BATH.x + 6.4, BATH.y - 8.6, 3.8)), Vector((BATH.x + 6.0, BATH.y - 8.2, 3.9)),
            Vector((BATH.x, BATH.y, 5.8)), lens=24)

    shot(sp["refrain2"][0], r2a, "B", "REFRAIN 2 (GLIDE 1-2): low - Toby stands on ONE skate blade on the frozen stone BIRDBATH (the only ice in town), turning one slow tiny circle per GLIDE; a little red bird on the rim turns its head with him", "refrain", people=1)

    def peas_toby(t, scoots):
        x0 = BX - 3.2
        dx = 0.0
        for tw in scoots:
            dx += 0.45 * ease(clamp((t - tw) / 0.12))
        place("peas", (x0 + dx, 6.6, KZ), (0, 0, math.radians(90)))
        put(toby, x0 + dx, 6.6, 90 + 12, z=KZ + 0.38)
        u = max([math.sin(math.pi * clamp((t - tw) / 0.16)) for tw in scoots] + [0.0])
        toby.pose(armL=(10 + 20 * u, 70), armR=(10 - 10 * u, 70), legL=8 * u, legR=-14 * u, lean=10 * u + 3)
        toby.face("neutral")

    def r2b(S, t):
        setmood("kitchen"); D["room"] = "KIT"
        peas_toby(t, [r2[2], r2[3]])
        cam(S, t, r2[2] - 0.03, r2[4], Vector((BX + 4.2, 12.6, 4.2)), Vector((BX + 3.8, 12.4, 4.2)), Vector((BX - 2.4, 6.4, 2.8)), lens=22)

    shot(r2[2] - 0.03, r2b, "B", "REFRAIN 2 (GLIDE 3-4): kitchen tiles - Toby in sneakers standing on a big bag of FROZEN PEAS, scooting forward a few inches per GLIDE", "refrain", people=1)

    def waffle_feet(c):
        for o in D["toby_waff"]: o.hide_render = False
        D["waffon"]["toby"] = True

    def r2c(S, t):
        yard()
        waffle_feet(toby)
        x0, y0 = BX + 15.4, -6.0
        u = clamp((t - (r2[4] - 0.02)) / 0.26)
        y = y0 - 1.0 * eout(u)
        put(toby, x0, y, 0)
        toby.pose(armL=(20, 70), armR=(20, 70), legL=10, legR=-6, lean=4)
        toby.face("neutral" if u < 1 else "determined")
        cam(S, t, r2[4] - 0.03, sp["refrain2"][1], Vector((x0 - 4.6, y0 - 7.6, 4.4)), Vector((x0 - 4.4, y0 - 7.8, 4.3)), Vector((x0, y0 - 0.8, 2.6)), lens=24)

    shot(r2[4] - 0.03, r2c, "B", "REFRAIN 2 (GLIDE 5): two FROZEN WAFFLES taped under his sneakers, Toby slides a whole foot down the wet side path, arms out, and freezes - proud", "refrain", people=1)

    # ================= TRAINING: the birdbath. Frozen peas. Frozen waffles.
    def bath_trophy(S, t):
        yard()
        skates_on(toby, "white")
        tx, ty = BATH.x + 1.6, BATH.y + 2.6
        stand(toby, tx, ty, cheat(tx, ty, BATH.x, BATH.y, BATH.x + 4.8, BATH.y - 7.6, 0.7), "neutral", t, 3, 0.12)
        look_head(toby, Vector((BATH.x, BATH.y, BATH_Z + 0.5)), 0.6)
        sp_ = ease(ramp(t, W("training", 1) + 0.05, W("training", 1) + 0.55))
        bird.at(BATH.x, BATH.y, BATH_Z, 20 + 360 * sp_)
        bird.pose(flap=0.6 * math.sin(math.pi * sp_), hop=0.05 * math.sin(math.pi * sp_))
        cam(S, t, sp["training"][0], W("training", 2) - 0.1, Vector((BATH.x + 4.8, BATH.y - 7.6, 4.6)), Vector((BATH.x + 4.3, BATH.y - 7.0, 4.5)),
            Vector((BATH.x + 0.6, BATH.y + 0.8, 3.4)), lens=24)

    shot(sp["training"][0], bath_trophy, "B", "'The birdbath.': like a trophy - the bird now stands on the birdbath ice where Toby was and does one little spin of its own; Toby beside it in his skates, flat face", people=1)

    def kitchen_trophy(S, t):
        setmood("kitchen"); D["room"] = "KIT"
        t0 = W("training", 2) - 0.1
        place("peas", (BX - 1.6, 6.0, KZ), (0, 0, math.radians(90)))
        # Toby sits on a kitchen chair; on 'waffles.' he lifts both feet: frozen waffles taped under the sneakers
        waffle_feet(toby)
        lift = ease(ramp(t, W("training", 4) - 0.05, W("training", 5) + 0.15))
        cx_, cy_ = BX - 4.2, 7.0
        toby.sit(cx_, cy_, TKYAW, seat=KZ + 1.6, legL=lerp(80, 104, lift), legR=lerp(80, 100, lift), armL=(-20, 20), armR=(-20, 20), lean=lerp(0, -10, lift))
        toby.face("neutral")
        look_head(toby, Vector((BX - 1.6, 6.0, KZ)), 0.4 * (1 - lift))
        stand(mom, BX + 0.6, 4.2, 0, "happy", t, 5, 0.1, z=KZ)
        mom.pose(armL=(45, 8), armR=(45, 8))
        cam(S, t, t0, sp["mom"][0], Vector((BX + 3.0, 13.2, 5.4)), Vector((BX + 2.2, 12.6, 5.0)), Vector((BX - 2.6, 5.8, 2.6)), Vector((BX - 3.0, 6.4, 2.8)), lens=22)

    shot(W("training", 2) - 0.1, kitchen_trophy, "B", "'Frozen peas. Frozen waffles.': the KITCHEN - the plain green peas bag (no text) on the tiles with two sneaker dents; Toby on a kitchen chair lifts both feet: a frozen waffle taped under each sneaker (grey tape); Mom at the toaster behind (plant)", people=2)

    # ================= MOM toasted my skates
    def toaster_shot(S, t):
        setmood("kitchen"); D["room"] = "KIT"
        T_ = D["toaster"]
        tp = W("mom", 1) - 0.02
        pu = clamp((t - tp) / 0.32)
        hgt = 0.95 * math.sin(math.pi * min(1.0, pu * 0.8)) if pu > 0 else 0.0
        z0 = T_.z + 0.55
        bite = t > W("mom", 3) - 0.05
        stand(mom, T_.x + 2.2, 3.9, -40 if t < W("mom", 2) else 150, "happy", t, 5, 0.06, z=KZ)
        if not bite:
            place("waf1", (T_.x, T_.y - 0.18, z0 + hgt), (math.pi / 2, 0, 0))
            place("waf2", (T_.x, T_.y + 0.18, z0 + hgt), (math.pi / 2, 0, 0))
            if t > W("mom", 2) - 0.1:
                aim_arm(mom, "R", Vector((T_.x, T_.y, z0 + 0.9)))
        else:
            arm_set(mom, "R", 128, -6)
            place("waf1", hand_c(mom, "R", 2.1) + Vector((0, 0, 0.1)), (math.pi / 2, 0.3, 0))
            place("waf2", (T_.x, T_.y + 0.18, z0 + 0.6), (math.pi / 2, 0, 0))
        mom.face("happy" if not bite else "grin")
        # Toby in the back doorway, in socks, holding the empty sneakers, deadpan
        tx, ty = BX - 3.8, 1.0
        stand(toby, tx, ty, 180 - 10, "neutral", t, 1, 0.06, z=KZ)
        socks()
        toby.pose(armL=(42, 4), armR=(42, 4))
        place("sneakL", hand_c(toby, "L", 2.05) + Vector((0, 0, -0.5)), (0.2, 0, 0.3))
        place("sneakR", hand_c(toby, "R", 2.05) + Vector((0, 0, -0.5)), (-0.2, 0, -0.3))
        look_head(toby, mom.head_pos(), 0.6)
        cam(S, t, sp["mom"][0], sp["mom"][1], Vector((BX + 1.8, 13.4, 6.8)), Vector((BX + 1.6, 13.0, 6.6)), Vector((BX + 1.6, 1.6, 3.9)), lens=18)

    shot(sp["mom"][0], toaster_shot, "B", "'Mom toasted my skates.': kitchen - the two waffles pop up golden out of a plain silver toaster on 'toasted'; Mom takes one and bites; Toby in the back doorway in his socks, holding the empty sneakers, deadpan", people=2)

    # ================= WARMEST DECEMBER EVER (the street by the rink)
    def warm_street(S, t):
        setmood("sunny")
        D["sparkle"].hide_render = False
        t0 = sp["warm"][0]
        th = D["th_street"]
        th.at((4.2, -23.4, 3.65 * 1.3), yaw=200); th.root.scale = (1.3, 1.3, 1.3)
        th.level(0.97)
        walkers = [(warm1, Vector((8.0, -10.8)), Vector((2.0, -10.8)), "gift0"), (warm2, Vector((11.0, -13.6)), Vector((5.0, -13.6)), "gift1"),
                   (adults[0], Vector((14.0, -21.2)), Vector((9.0, -21.2)), "gift2")]
        for i, (c, a, b, g) in enumerate(walkers):
            u = clamp((t - t0 + 0.4) / 2.2)
            p = a.lerp(b, u)
            put(c, p.x, p.y, yaw_to(a.x, a.y, b.x, b.y))
            c.walk((t * 1.5 + i * 0.3) % 1.0, 0.7, arms=False)
            arm_set(c, "L", 62, 8); arm_set(c, "R", 62, 8)
            yawr = c.root.rotation_euler.z
            hp = (hand_c(c, "L", 1.9) + hand_c(c, "R", 1.9)) / 2
            place(g, hp + Vector((0, 0, -0.35)), (0, 0, yawr))
            c.face(("happy", "grin", "happy")[i])
        cam(S, t, t0, W("warm", 3) - 0.1, Vector((-4.6, -6.4, 6.6)), Vector((-4.0, -7.2, 6.4)), Vector((6.0, -19.0, 3.0)), Vector((6.2, -19.4, 3.0)), lens=22)

    shot(sp["warm"][0], warm_street, "A", "'Warmest December ever.': the street next to the rink - Christmas lights on the houses but GREEN lawns, bright warm sun; townies in T-shirts and shorts carry wrapped presents; a porch thermometer in a front yard with the red line HIGH", people=3)

    t_ag = W("warm", 8)

    def puddle_again(S, t):
        setmood("rink")
        D["sparkle"].hide_render = False
        t0 = W("warm", 3) - 0.1
        skates_on(toby, "white")
        u = clamp((t - t0) / 0.9)
        tx, ty = GATE.x + 0.1, lerp(-4.0, -1.4, eout(u))
        put(toby, tx, ty, 180)
        if u < 1: toby.walk((t * 1.6) % 1.0, 0.6)
        else: toby.idle(t, 2, 0.08)
        toby.face("neutral")
        gma_bench(t, level=0.95)
        sgn = sign_pos()
        hp = toby.head_pos()
        if t >= t_ag - 0.45:
            drip(t, t_ag - 0.1, (sgn.x + 0.25, sgn.y - 0.2, sgn.z - 0.82), (hp.x + 0.15, hp.y + 0.1, hp.z + 1.72))
            if t > t_ag + 0.22:
                puff(t, t_ag + 0.22, hp + Vector((0.1, 0.1, 1.75)), 0.25, 0.3, 0.2)
        pu = ease(ramp(t, t0 + 0.4, t_ag - 0.05))
        p = Vector((6.0, 22.0, 9.2)).lerp(Vector((hp.x + 1.2, hp.y + 6.6, hp.z + 1.4)), pu)
        g = Vector((-1.0, 4.0, 1.6)).lerp(Vector((hp.x + 0.2, hp.y, hp.z + 0.6)), pu)
        C(S, p, g, lerp(22, 28, pu))

    shot(W("warm", 3) - 0.1, puddle_again, "A", "'The rink was a puddle. Again.': wide of the rink - a full puddle inside the boards, sun sparkles, the CLOSED sign; Toby walks up to the gate in his big white skates; slow push in to an MCU of his flat face - on 'Again.' a drip falls off the sign onto his beanie", people=2, cu=True)

    # ================= REFRAIN 3: the defeat (splash x4, soft sit)
    r3 = Y["refrain3"]
    T3 = Vector((-1.6, 5.4))

    def r3_toby(t, sit_at=9e9):
        skates_on(toby, "white")
        x, y = T3
        if t < sit_at:
            put(toby, x, y, 180 - 10)
            k = max([i for i in range(5) if t >= r3[i] - 0.05] + [0])
            u = clamp((t - (r3[k] - 0.05)) / 0.2)
            push(toby, u, "R" if k % 2 == 0 else "L", 1.0 + 0.15 * k)
            for i in range(4):
                splash(t, r3[i] + 0.08, (x + (0.9 if i % 2 == 0 else -0.9), y - 1.0, WZ), 0.9 + 0.1 * i)
            if t > r3[1] + 0.1:
                for j, o in enumerate(D["drops"][4][:3]):
                    o.hide_render = False; hp = toby.head_pos()
                    o.location = hp + Vector((-0.3 + 0.3 * j, 0.1, 1.15 - 0.05 * j)); o.scale = (0.7, 0.7, 0.9)
            toby.face("neutral")
            return False
        # biggest push: the foot slides forward in slow motion -> soft sit in the ankle-deep water
        u = clamp((t - sit_at) / 0.42)
        e = ease(u)
        toby.at(x, y + 0.6 * e, 180 - 10, z=lerp(SKZ, -1.47, e))
        toby.pose(armL=(lerp(20, -26, e), lerp(70, 18, e) + 30 * math.sin(math.pi * u)), armR=(lerp(20, -26, e), lerp(70, 18, e) + 30 * math.sin(math.pi * u)),
                  legL=lerp(10, 78, e), legR=lerp(70, 74, min(1, u * 2)), lean=lerp(0, -12, e), head=(0, lerp(0, 4, e), 0))
        toby.face("neutral")
        splash(t, sit_at + 0.36, (x, y + 0.6, WZ), 1.5, 0.6)
        ring(t, sit_at + 0.4, (x, y + 0.6, WZ + 0.01), 1.4, 1.2)
        return True

    def sidewalk_crowd(t, look):
        for i, (c, x) in enumerate(((adults[0], -12.2), (warm1, -8.0), (kids[0], -10.1), (adults[1], -3.8))):
            y = -2.6 if i != 2 else -5.0
            stand(c, x, y, 180 + (x * -2), ("curious", "worried", "curious", "worried")[i], t, i * 3, 0.15)
            look_head(c, look, 0.8)

    def r3a(S, t):
        setmood("rink")
        r3_toby(t)
        gma_bench(t, level=0.95)
        x, y = T3
        cam(S, t, sp["refrain3"][0], r3[2], Vector((x + 3.6, y + 9.4, 4.8)), Vector((x + 3.2, y + 9.0, 4.7)), Vector((x, y, 3.0)), lens=24)

    def r3b(S, t):
        setmood("rink")
        r3_toby(t)
        sidewalk_crowd(t, toby.head_pos())
        fisherman_sit(t, 6.6, 10.4, 250)
        tip = rod_to(fisher, Vector((1.6, 8.6, 3.2)))
        fisher_line(tip, Vector((tip.x, tip.y, WZ + 0.02)))
        look_head(fisher, toby.head_pos(), 0.6)
        x, y = T3
        cam(S, t, r3[2], r3[4], Vector((x + 9.6, y + 14.2, 7.4)), Vector((x + 9.2, y + 13.8, 7.3)), Vector((x - 1.0, y - 2.0, 2.6)), lens=22)

    def r3c(S, t):
        setmood("rink")
        r3_toby(t, r3[4] - 0.02)
        x, y = T3
        cam(S, t, r3[4], sp["jay"][0], Vector((x + 5.6, y + 6.8, 3.4)), Vector((x + 5.4, y + 6.6, 3.2)), Vector((x, y + 0.4, 1.8)), lens=24)

    shot(sp["refrain3"][0], r3a, "A", "REFRAIN 3 (GLIDE 1-2): the defeat - Toby steps into the puddle anyway: push, SPLASH, nowhere; push harder, drops land on his beanie", "refrain", people=2)
    shot(r3[2] - 0.02, r3b, "A", "REFRAIN 3 (GLIDE 3-4): wider - push, splash; townies on the sidewalk stop to watch; the fisherman from year three is back on his folding chair", "refrain", people=6)
    shot(r3[4] - 0.02, r3c, "A", "REFRAIN 3 (GLIDE 5): his biggest push - the foot slides forward in slow motion and he sits down softly on his bottom in the ankle-deep water (soft cartoon sit, splash rings, no impact)", "refrain", people=1)

    # ================= JAY floated by on a pool float
    def jay_float(S, t):
        setmood("rink")
        D["sparkle"].hide_render = False
        r3_toby(t, r3[4] - 0.02)
        x, y = T3
        ring(t, sp["jay"][0] - 0.3, (x, y + 0.6, WZ + 0.01), 2.0, 1.6)
        t0 = sp["jay"][0]
        u = clamp((t - t0 + 0.3) / 2.5)
        jx, jy = lerp(8.4, 1.6, u), 2.7
        place("float", (jx, jy, WZ + 0.05), (0, 0, t * 0.4))
        jayp.orient((0.0, -0.5, 0.866), (0.0, 0.866, 0.5), head_at=Vector((jx, jy - 1.0, WZ + 1.75)))
        jayp.pose(armL=(30, 50), armR=(lerp(40, 160, ease(ramp(t, W("jay", 6) - 0.1, W("jay", 6) + 0.2))), 20), legL=50, legR=40, head=(0, -30, 0))
        jayp.face("happy")
        if t < W("jay", 6) - 0.1:
            aim_arm(jayp, "R", jayp.head_pos(0.8, -0.3))
            place("juice", hand_c(jayp, "R", 2.0) + Vector((0, 0, -0.1)), (0, 0, 0.3))
        else:
            place("juice", hand_c(jayp, "L", 2.0) + Vector((0, 0, -0.1)), (0, 0, 0.3))
        D["jaylight"].location = Vector((jx, jy + 5.0, 6.0)); D["jaylight"].data.energy = 380
        hp = toby.head_pos()
        p = Vector((hp.x + 2.2, hp.y + 7.4, hp.z + 3.4)) + Vector((-0.4, 0.1, 0)) * (t - t0)
        g = Vector((lerp(hp.x, jx, 0.22), hp.y - 2.4, 1.6))
        C(S, p, g, 24)

    shot(sp["jay"][0], jay_float, "A", "'Jay floated by on a pool float.': Toby sits in the puddle-rink (foreground, water round his waist, flat face); behind him Jay in sunglasses and shorts drifts past lying back on a big pink POOL FLOAT, sipping a juice box, and gives him a small friendly wave", people=2)

    # ================= GRANDMA (the turn) – backyard at dusk, on HER face
    GS = Vector((BX - 1.2, -2.7))                         # where Grandma stands (next to the thermometer post)

    def wet_toby(t, look=None):
        toby.sit(STEP.x + 1.8, STEP.y + 0.6, 0 - 14, seat=KZ - 0.125, legL=64, legR=60, armL=(-10, 14), armR=(-10, 14))
        toby.legL.data.materials[0] = D["toby_wet"]; toby.legR.data.materials[0] = D["toby_wet"]
        toby.face("neutral")
        place("wpair", (STEP.x + 3.6, STEP.y + 1.2, KZ + 1.39), (math.radians(90), 0, math.radians(20)))
        if look is not None: look_head(toby, look, 0.8)

    def skates_beside():
        for col, s, p, o in D["hookpairs"]:
            pass

    def warm_on(p, e=650.0):
        w = D["warm"]; w.location = p; w.data.energy = e

    t_tap = W("grandma", 1) - 0.18
    t_pt = W("grandma", 3) - 0.05
    t_mcu = W("grandma", 4) + 0.38                        # MCU starts ~0.45 s before 'Stop'

    def gma_turn(t, mcu=False):
        out = ease(ramp(t, sp["grandma"][0] - 0.9, t_tap - 0.05))
        gx, gy = lerp(BX - 3.8, GS.x, out), lerp(-0.6, GS.y, out)
        stand(gma, gx, gy, yaw_to(gx, gy, TPOST.x, TPOST.y) if t < t_pt else yaw_to(gx, gy, BX + 1.0, -9.0), "smug", t, 7, 0.04, z=KZ)
        th = D["th_post"]
        # tap the thermometer once -> the red line starts dropping fast
        drop = ease(ramp(t, t_tap + 0.12, t_tap + 0.9))
        th.level(lerp(0.78, 0.08, drop))
        if t < t_pt:
            tap = math.sin(math.pi * clamp((t - t_tap) / 0.22))
            aim_arm(gma, "R", th.root.location + Vector((0.0, -0.35 - 0.25 * (1 - tap), 0.4)))
            look_head(gma, th.root.location, 1.0)
        return Vector((gx, gy))

    def gma1(S, t):
        setmood("dusk")
        wet_toby(t)
        p = gma_turn(t)
        if t >= t_pt:                                    # slowly points one finger at the coiled hose on its reel
            u = ease(ramp(t, t_pt, t_pt + 0.35))
            aim_arm(gma, "L", (gma.head_pos() + Vector((0.6, -1.2, -2.6))).lerp(REEL, u))
            arm_set(gma, "R", 6, 6)
            look_head(gma, REEL, 0.9)
            look_head(toby, REEL.lerp(gma.head_pos(), 1 - u), 0.8)
        else:
            look_head(toby, gma.head_pos(), 0.7)
        warm_on(gma.head_pos() + Vector((1.4, -3.2, 1.6)), 420.0)
        cam(S, t, sp["grandma"][0], t_mcu, Vector((BX + 3.6, -14.8, 6.2)), Vector((BX + 3.2, -14.2, 6.1)),
            Vector((BX - 1.4, -2.6, 3.8)), Vector((BX - 1.4, -2.6, 3.8)), lens=22)

    shot(sp["grandma"][0], gma1, "B", "THE TURN (1) 'Grandma pointed at the hose.': backyard at dusk (porch light on) - Toby on the porch edge in wet jeans; Grandma steps out with her calm smile, taps the thermometer on the post once - the red line starts DROPPING - then slowly points one finger at the coiled green garden hose on its reel (the plant). She never touches the hose", people=2)

    def gma2(S, t):
        setmood("dusk")
        wet_toby(t)
        gx, gy = GS
        stand(gma, gx, gy, yaw_to(gx, gy, BX + 6.0, -14.0), "smug", t, 7, 0.03, z=KZ)
        D["th_post"].level(0.06)
        t_mk = W("grandma", 9) - 0.12
        pt = ease(ramp(t, t_mk, t_mk + 0.3))
        rest = gma.head_pos() + Vector((-0.2, -0.2, -3.4))
        aim_arm(gma, "L", rest.lerp(Vector((BX + 6.0, -22.0, 0.5)), pt))
        tn = ease(ramp(t, W("grandma", 10) + 0.42, sp["grandma"][1] + 0.3))      # turns back to the door at the very end
        gma.root.rotation_euler.z = math.radians(yaw_mix(yaw_to(gx, gy, BX + 6.0, -14.0), yaw_to(gx, gy, BX - 3.8, 0.0), tn * 0.6))
        set_head(gma, 0, 4 - 6 * pt)
        gma.face("smug" if t < W("grandma", 8) + 0.2 else "happy")
        look_head(toby, gma.head_pos() if t < t_mk + 0.2 else Vector((BX + 6, -22, 0.5)), 0.8)
        hp = gma.head_pos()
        warm_on(hp + Vector((1.4, -3.0, 1.2)), 560.0)
        back = ease(ramp(t, W("grandma", 8) + 0.1, sp["grandma"][1]))
        p = hp + Vector((1.5, -4.4, -0.35)).lerp(Vector((3.6, -8.6, 0.6)), back) + Vector((0.05, 0.1, 0)) * (t - t_mcu)
        g = hp + Vector((0, 0, -0.25)).lerp(Vector((0.6, -1.4, -1.2)), back)
        C(S, p, g, lerp(30, 26, back))

    shot(t_mcu, gma2, "B", "THE TURN (2) ON HER FACE: medium close-up of Grandma, warm porch light, calm knowing smile, held ~0.45 s before 'Stop waiting for ice.'; on 'Make it.' she points from the hose out to the empty dark lawn and the camera eases back to a two-shot with Toby (looking from her finger to the lawn); she turns for the door", people=2, cu=True)

    # ================= HOSE: coldest night, flooding all night (alone)
    def night_yard(t):
        D["frost"].hide_render = False
        D["frame"].hide_render = False

    def hose_from_reel(hand, seg_ground=None):
        a = Vector((REEL.x, REEL.y - 0.6, REEL.z - 0.4))
        pts = [a, Vector((a.x + 0.3, a.y - 1.6, 0.12)), Vector((a.x + 2.0, -6.6, 0.12))]
        if seg_ground: pts += seg_ground
        pts += [Vector((hand.x, hand.y, 0.12)) + (Vector((a.x, a.y, 0)) - Vector((hand.x, hand.y, 0))).normalized() * 1.2,
                hand + Vector((0, 0, -0.6))]
        hose_line(pts)

    def h1(S, t):
        setmood("night")
        night_yard(t)
        th = D["th_post"]; th.level(0.02); th.frosty(True)
        D["coil"].hide_render = True; D["coil_small"].hide_render = False
        toby.root.scale = (1, 1, 1)
        for o in D["toby_scarf"]: o.hide_render = False
        u = clamp((t - (sp["hose"][0] - 0.2)) / 1.6)
        tx, ty = lerp(BX - 4.4, BX - 6.4, ease(u)), lerp(-1.0, -5.6, ease(u))
        put(toby, tx, ty, yaw_to(BX - 4.4, -1.0, BX - 6.4, -5.6), z=KZ * (1 - ease(clamp(u * 2.2))) if u < 0.5 else 0.0)
        if 0.05 < u < 1: toby.walk((t * 1.5) % 1.0, 0.6, arms=False)
        arm_set(toby, "R", 50, 6); arm_set(toby, "L", 10, 6)
        hand = hand_c(toby, "R", 1.95)
        place("nozzle", hand, (math.radians(-40), 0, toby.root.rotation_euler.z))
        D["nozzle"].parent = None
        place("nozzle", (0, 0, -1.95), (math.radians(-10), 0, 0), parent=toby.shR)
        hose_from_reel(hand)
        toby.face("determined")
        breath(t, toby)
        cam(S, t, sp["hose"][0], W("hose", 5) - 0.1, Vector((TPOST.x + 2.2, TPOST.y - 4.4, 4.9)), Vector((TPOST.x + 2.0, TPOST.y - 4.0, 4.9)),
            Vector((TPOST.x - 2.0, TPOST.y + 0.8, 4.0)), Vector((TPOST.x - 2.4, TPOST.y + 0.4, 3.8)), lens=24)

    shot(sp["hose"][0], h1, "B", "'Coldest night of the year.': NIGHT, deep blue with stars - the porch thermometer big in the foreground, red line at the very bottom, frost crystals on it; behind it Toby (red scarf) steps off the porch with the GARDEN HOSE nozzle, breath clouds, the board frame laid out on the lawn", people=1)

    t_fl = W("hose", 5) - 0.1
    t_all = W("hose", 9) - 0.05
    TF = Vector((BX - 3.0, -15.0))                        # Toby flooding (inside the frame, near the top end)

    def h2(S, t):
        tl = ease(ramp(t, t_all, sp["hose"][1] + 0.02))   # the time-lapse: night -> dawn
        setmood("night", "dawn", tl)
        night_yard(t)
        th = D["th_post"]; th.level(0.02); th.frosty(True)
        D["coil"].hide_render = True; D["coil_small"].hide_render = False
        for o in D["toby_scarf"]: o.hide_render = False
        tx, ty = TF
        sweep = math.sin(t * 1.6) * 28
        put(toby, tx, ty, 18 + sweep * 0.4)
        toby.idle(t, 1, 0.08)
        arm_set(toby, "R", 62, 4); arm_set(toby, "L", 50, -14)
        hand = hand_c(toby, "R", 1.95)
        place("nozzle", (0, 0, -1.95), (math.radians(-10), 0, 0), parent=toby.shR)
        hose_from_reel(hand)
        yawr = toby.root.rotation_euler.z
        d = Vector((math.sin(yawr), -math.cos(yawr), -0.15))
        spray(t, hand + d * 0.9, d, 1.0, 0.7, 6.5)
        toby.face("determined")
        breath(t, toby)
        # the water sheet spreads over the lawn inside the frame, then shines as ICE during 'All night.'
        x0, x1, y0, y1 = RINK_B
        g = ease(ramp(t, t_fl - 0.3, t_all + 0.1))
        rx0, rx1 = lerp(tx - 3.0, x0 + 0.2, g), lerp(tx + 5.0, x1 - 0.2, g)
        ry0, ry1 = lerp(ty - 7.0, y0 + 0.2, g), lerp(ty + 2.0, y1 - 0.2, g)
        wv = D["ywater"]; wv.hide_render = tl > 0.6
        wv.location = ((rx0 + rx1) / 2, (ry0 + ry1) / 2, 0.0); wv.scale = (rx1 - rx0, ry1 - ry0, 1.0)
        D["yice"].hide_render = tl < 0.4

        for o in D["toby_frost"]: o.hide_render = tl < 0.5
        # the moon sweeps across the sky; Grandma's kitchen window lit, her silhouette with a mug (she does not come out)
        place("moon", (BX - 150.0 + 90.0 * tl, 190.0, 92.0 - 50.0 * tl * tl))
        gma_window(t, face="smug")
        cam(S, t, t_fl, sp["hose"][1], Vector((BX + 6.6, -27.4, 6.4)), Vector((BX + 6.0, -26.6, 6.3)),
            Vector((BX - 2.6, -13.0, 3.6)), Vector((BX - 2.8, -12.6, 3.8)), lens=22)

    shot(t_fl, h2, "B", "'I flooded the yard. All night.': Toby alone on the dark lawn inside the board frame, spraying a gentle fan of water from the hose, porch light on, Grandma's kitchen window lit with her silhouette and a mug (she does not come out); on 'All night.' a time-lapse: the moon sweeps across, the water sheet turns to shining ice, dawn glow, frost on his beanie", people=2)

    # ================= REFRAIN 4: the first real glides (sunrise)
    r4 = Y["refrain4"]

    def ice_yard(t, lights=False):
        D["frame"].hide_render = False; D["yice"].hide_render = False
        D["frost"].hide_render = False
        if lights:
            D["strands"].hide_render = False; show(D["opensign"], True)

    def gl_path(t, t0, p0, d, v=3.2, dec=0.25):
        """Glide from p0 along d: speed v that eases off; returns the position."""
        s = v * (t - t0) - dec * v * (t - t0) ** 2
        return Vector(p0) + Vector(d).normalized() * max(0.0, s)

    def stroke_k(t, words):
        k = max([i for i in range(len(words)) if t >= words[i] - 0.06] + [0])
        return k, clamp((t - (words[k] - 0.06)) / 0.2)

    def r4_toby(t):
        skates_on(toby, "white")
        P0 = Vector((BX - 1.0, -10.6))
        p = gl_path(t, r4[0] - 0.08, P0, (0.15, -1.0), 7.5, 0.6)
        yaw = 8
        k, u = stroke_k(t, r4)
        put(toby, p.x, p.y, yaw, z=ICEZ)
        if k < 4: push(toby, u, "R" if k % 2 == 0 else "L", 1.1)
        else: glide_leg(toby, "R", 1.0, t=t)
        toby.face("neutral")
        return p

    def r4a(S, t):
        setmood("sunrise")
        ice_yard(t)
        p = r4_toby(t)
        gma_window(t, face="smug")
        cam(S, t, sp["refrain4"][0], r4[2], Vector((BX + 1.4, -27.0, 2.6)), Vector((BX + 1.3, -26.4, 2.6)), Vector((BX - 0.4, -10.0, 4.2)), lens=22)

    def r4b(S, t):
        setmood("sunrise")
        ice_yard(t)
        skates_on(toby, "white")
        x = BX - 6.0 + 7.0 * (t - r4[2] + 0.1)
        y = -20.0
        k, u = stroke_k(t, r4)
        put(toby, x, y, 90 + 6, z=ICEZ)
        if k == 3: push(toby, u, "L", 1.0, 55)
        else: glide_leg(toby, "R", 1.0, 58, t=t)
        toby.face("neutral")
        C(S, Vector((x + 7.4, y - 8.6, 4.8)), Vector((x + 0.8, y, 3.0)), 24)

    def r4c(S, t):
        setmood("sunrise")
        ice_yard(t)
        skates_on(toby, "white")
        u = clamp((t - r4[4] + 0.06) / 0.4)
        a = math.radians(-80 + 140 * ease(u))
        x, y = RC.x + math.sin(a) * 6.0, RC.y - math.cos(a) * 6.0
        put(toby, x, y, math.degrees(a) + 90, z=ICEZ, tilt=(0, -8))
        glide_leg(toby, "L", 0.8, t=t)
        toby.face("neutral")
        place("scratch", (RC.x, RC.y, 0.0))
        C(S, Vector((RC.x + 4.0, RC.y - 11.0, 15.0)), Vector((RC.x + 0.6, RC.y + 0.4, 0.5)), 22)

    shot(sp["refrain4"][0], r4a, "B", "REFRAIN 4 (GLIDE 1-2): SUNRISE - the backyard is a smooth shiny RINK inside the boards (specular streaks); Toby steps on and pushes - and actually GLIDES, a long smooth line toward the low heroic camera, deadpan; Grandma at the kitchen window with her mug", "refrain", people=2)
    shot(r4[2] - 0.02, r4b, "B", "REFRAIN 4 (GLIDE 3-4): side tracking shot - he glides on one leg, arms out, then a crossover push", "refrain", people=1)
    shot(r4[4] - 0.02, r4c, "B", "REFRAIN 4 (GLIDE 5): high angle - he carves a big smooth curve, a white line scratched behind him", "refrain", people=1)

    # ================= SPIN: Birdbath training. Perfect spin.
    def spin_bath(S, t):
        yard()
        bath_toby(t, [sp["spin"][0] + 0.1, W("spin", 1)])
        bird_rim(t, a=-50)
        bird.pose(head=20 * math.sin(t * 3))
        cam(S, t, sp["spin"][0], W("spin", 2) - 0.1, Vector((BATH.x + 6.4, BATH.y - 8.6, 3.8)), Vector((BATH.x + 5.9, BATH.y - 8.0, 3.9)),
            Vector((BATH.x, BATH.y, 5.8)), lens=24)

    shot(sp["spin"][0], spin_bath, "B", "'Birdbath training.': match cut to the birdbath (refrain 2 framing, grey day) - the tiny one-foot circle, the bird on the rim", people=1)

    t_sp = W("spin", 2) - 0.1
    SPN = Vector((BX + 1.0, -21.0))

    def spin_ice(S, t):
        setmood("sunrise")
        ice_yard(t)
        skates_on(toby, "white")
        t_stop = sp["spin"][1] - 0.45
        u = clamp((t - t_sp) / (t_stop - t_sp))
        ang = 36 + 1440 * (1 - (1 - u) ** 2) if t < t_stop else 36
        put(toby, SPN.x, SPN.y, ang, z=ICEZ)
        stopped = t >= t_stop
        spin_pose(toby, 1.0, ease(clamp((t - t_stop) / 0.15)) if stopped else 0.0)
        toby.face("neutral")
        ice_spray(t, (SPN.x, SPN.y, ICEZ + 0.02), 0.0 if stopped else 1.0)
        land = ease(ramp(t, t_stop, t_stop + 0.35))
        bx_, by_ = BX + 7.0, -9.2
        bird.at(lerp(bx_ + 3, bx_, land), lerp(by_ - 6, by_, land), lerp(6.0, 1.2, land), yaw_to(bx_, by_, SPN.x, SPN.y))
        bird.pose(flap=(1 - land) * abs(math.sin(t * 30)))
        gma_window(t, face="happy")
        cam(S, t, t_sp, sp["spin"][1], Vector((SPN.x + 5.8, SPN.y - 7.8, 4.6)), Vector((SPN.x + 5.4, SPN.y - 7.2, 4.5)), Vector((SPN.x, SPN.y, 3.6)), lens=24)

    shot(t_sp, spin_ice, "B", "'Perfect spin.': back on the backyard rink - Toby spins on one skate in a tight fast circle, arms pulled in, ice spray sparkling in the sunrise, face totally flat; stops dead still, one arm up; the bird lands on the board frame and watches", people=1)

    # ================= STREET: my old skates fit the whole street
    RECIP = [("kid0", "yellow"), ("jay", "red"), ("fisher", "green"), ("mom", "blue"), ("kid1", "orange"), ("kid2", "purple")]

    def street_shot(S, t):
        setmood("sunrise")
        ice_yard(t, lights=True)
        skates_on(toby, "white")
        t0 = sp["street"][0]
        hand_t = [W("street", 1) - 0.05 + 0.3 * i for i in range(6)]
        tx, ty = BX + 8.6, -2.0
        k = max([i for i in range(6) if t >= hand_t[i]] + [-1])
        stand(toby, tx, ty, 180 + 0 if k < 0 else yaw_to(tx, ty, BX + 2.0, -3.6), "neutral", t, 1, 0.05, z=KZ)
        # queue on the deck / step, each one gets a pair and moves on to sit and lace up
        slots = [Vector((BX + 5.0, -3.6)), Vector((BX + 2.8, -1.2)), Vector((BX + 0.6, -3.6)), Vector((BX - 1.6, -1.2)),
                 Vector((BX - 3.8, -3.6)), Vector((BX - 6.0, -1.2))]
        for i, (key, col) in enumerate(RECIP):
            c = who(key)
            got = t >= hand_t[i] + 0.15
            hp = None
            for col_, s_, p_, o_ in D["hookpairs"]:
                if col_ == col:
                    o = o_; hp = p_
            if got:
                o.hide_render = False
            elif t >= hand_t[i] - 0.2:
                aim_arm(toby, "R", Vector((tx, ty, 0)).lerp(slots[i].to_3d(), 0.45) + Vector((0, 0, 3.6 + KZ)))
                o.location = hand_c(toby, "R", 2.0)
            px, py = slots[i]
            yaw_c = (cheat(px, py, tx, ty, BX + 3.0, -20.0, 0.7) if not got else yaw_to(px, py, BX + 2.0, -20.0)) if i % 2 == 0 else yaw_to(px, py, BX + 3.0, -20.0)
            stand(c, px, py, yaw_c, "happy" if got else "grin", t, i * 2, 0.1, z=KZ)
            if got:
                if i % 2 == 0: aim_arm(c, "R", c.head_pos() + Vector((0.6, -1.8, -2.4)))
                else: arm_set(c, "R", 14, 6)
                o.location = hand_c(c, "R", 2.0) + Vector((0, 0, -0.15))
        for o in D["jay_glasses"]: o.hide_render = False
        # neighbours at the side fence + Grandma on the porch with her mug
        stand(adults[0], BX + 21.4, -12.0, yaw_to(BX + 21.4, -12.0, BX + 4, -6), "happy", t, 9, 0.1)
        stand(gma, BX - 11.7, -1.6, yaw_to(BX - 11.7, -1.6, BX + 2, -14), "smug", t, 7, 0.05, z=KZ)
        hold_mug(gma, "R", 58, 0.0, t)
        cam(S, t, t0, sp["street"][1], Vector((BX + 7.6, -17.4, 7.4)), Vector((BX + 7.2, -16.8, 7.3)), Vector((BX + 3.0, -2.4, 3.2)), lens=20)

    shot(sp["street"][0], street_shot, "B", "'My old skates fit the whole street.': THE STREET ARRIVES - wide from the ice: Toby on the porch takes his six outgrown pairs off the hooks and hands them out down the line: tiny yellow to a little kid, red to Jay (sunglasses), green to the fisherman, blue to Mom, orange and purple to two kids; a neighbour leans on the fence, Grandma on the porch with her mug", people=9)

    # ================= REFRAIN 5: everybody glides
    r5 = Y["refrain5"]
    CIRC = 7.6

    def skaters(t, circle_t0=None, skip=(), arms=78, faces=True):
        """The six with Toby's old skates gliding in a circle round the rink centre (Toby in the middle)."""
        out = []
        for i, (key, col) in enumerate(RECIP):
            if key in skip: continue
            c = who(key)
            skates_on(c, col)
            a = 2 * math.pi * i / 6 + 0.33 * (t - 30.0)
            x, y = RC.x + math.sin(a) * CIRC, RC.y - math.cos(a) * CIRC
            put(c, x, y, math.degrees(a) + 90, z=ICEZ)
            ph = (t * 1.3 + i * 0.27) % 1.0
            if ph < 0.35: push(c, ph / 0.35, "R" if i % 2 else "L", 0.9, arms)
            else: glide_leg(c, "R" if i % 2 else "L", 0.9, arms, t + i)
            if faces: c.face(("happy", "grin")[i % 2])
            out.append(c)
        return out

    def kid_line(t, t0):
        p0 = Vector((BX - 6.0, -32.0))
        k, u = stroke_k(t, r5)
        for j, (c, col) in enumerate(((kids[0], "yellow"), (kids[1], "orange"), (kids[2], "purple"))):
            skates_on(c, col)
            p = p0 + Vector((3.2 * j, 0.0)) + Vector((0.6, 1.0)).normalized() * 5.0 * (t - t0)
            put(c, p.x, p.y, 149, z=ICEZ)
            push(c, u, "R" if (k + j) % 2 == 0 else "L", 0.8, 50)
            arm_set(c, "L", 20, 60 if j == 0 else 38); arm_set(c, "R", 20, 60 if j == 2 else 38)
            c.face(("happy", "grin", "happy")[j])

    def r5a(S, t):
        setmood("sunrise")
        ice_yard(t, lights=True)
        kid_line(t, sp["refrain5"][0] - 0.1)
        p = Vector((BX - 3.6, -26.0))
        cam(S, t, sp["refrain5"][0], r5[2], Vector((BX - 1.0, -17.8, 3.4)), Vector((BX - 1.2, -18.2, 3.4)), Vector((BX - 3.4, -29.0, 2.2)), lens=24)

    def r5b(S, t):
        setmood("sunrise")
        ice_yard(t, lights=True)
        for o in D["jay_glasses"]: o.hide_render = False
        k, u = stroke_k(t, r5)
        jx, jy = BX + 4.0 - 4.5 * (t - r5[2]), -27.0
        skates_on(jay, "red")
        put(jay, jx, jy, 90 + 180, z=ICEZ)
        push(jay, u, "R" if k % 2 else "L", 0.9, 40)
        aim_arm(jay, "L", Vector((jx - 2.2, jy - 0.2, 2.0))); aim_arm(jay, "R", Vector((jx - 2.2, jy + 0.4, 2.0)))
        place("float", (jx - 2.6, jy, 1.0), (math.radians(70), 0, math.radians(90)))
        jay.face("grin")
        for j, (c, col) in enumerate(((mom, "blue"), (fisher, "green"))):
            skates_on(c, col)
            x, y = jx + 4.4, jy + 4.0 - 7.4 * j
            put(c, x, y, 270, z=ICEZ)
            glide_leg(c, "R" if j else "L", 0.8, 45, t + j)
            c.face("happy")
        rod_to(fisher, fisher.head_pos() + Vector((-1.5, 0.6, 6.0)))
        cam(S, t, r5[2], r5[4], Vector((jx + 2.2, jy - 14.0, 5.4)), Vector((jx + 1.4, jy - 14.0, 5.4)), Vector((jx + 2.4, jy, 2.6)), lens=22)

    def r5c(S, t):
        setmood("sunrise")
        ice_yard(t, lights=True)
        skaters(t)
        for o in D["jay_glasses"]: o.hide_render = False
        skates_on(toby, "white")
        put(toby, RC.x, RC.y, 180 + 120 * (t - r5[4]), z=ICEZ)
        spin_pose(toby, 0.5, 0.0)
        toby.face("neutral")
        C(S, Vector((RC.x + 6.0, RC.y - 14.0, 19.0)) + Vector((0.3, 0.6, 0.4)) * (t - r5[4]), Vector((RC.x + 0.4, RC.y + 0.6, 0.0)), 22)

    shot(sp["refrain5"][0], r5a, "B", "REFRAIN 5 (GLIDE 1-2): everybody on Toby's backyard rink in the morning sun - three kids in his old yellow/orange/purple skates glide in a line holding hands, one push per GLIDE", "refrain", people=3)
    shot(r5[2] - 0.02, r5b, "B", "REFRAIN 5 (GLIDE 3-4): Jay (red skates, sunglasses) glides pushing his pink pool float like a skating helper; Mom and the fisherman glide side by side, the fisherman holding his rod up", "refrain", people=3)
    shot(r5[4] - 0.02, r5c, "B", "REFRAIN 5 (GLIDE 5): wide from above - the whole street gliding in one big circle on the backyard rink, Toby in the middle doing a slow spin", "refrain", people=7)

    # ================= LOOP: payoff wide (sunrise), Toby insert, payoff held through the tail, loop whip
    t_whip = S.total - 0.3
    t_ins = W("loop", 6) - 0.1
    t_back = W("loop", 8) + 0.38

    def payoff_people(t):
        skaters(t)
        for o in D["jay_glasses"]: o.hide_render = False
        skates_on(toby, "white")
        put(toby, RC.x, RC.y, 180 + 18, z=ICEZ)
        toby.pose(armL=(78, -42), armR=(74, -40), head=(0, 0, 0))
        toby.face("neutral")
        hp = toby.head_pos()
        bird.at(hp.x, hp.y + 0.1, hp.z + 1.38, 180 + 18 + 20 * math.sin(t * 1.3))
        bird.pose(head=25 * math.sin(t * 2.1))
        gx, gy = BX - 1.0, -2.6
        stand(gma, gx, gy, yaw_to(gx, gy, BX + 8, -40), "smug", t, 7, 0.04, z=KZ)
        hold_mug(gma, "R", 58, 0.0, t)
        set_head(gma, 0, 8 + nod(t, W("loop", 2) + 0.1, 16, 0.5))
        D["th_post"].level(0.08)
        stand(adults[0], BX + 21.4, -12.0, yaw_to(BX + 21.4, -12.0, RC.x, RC.y), "happy", t, 9, 0.1)
        stand(adults[1], BX + 21.4, -16.0, yaw_to(BX + 21.4, -16.0, RC.x, RC.y), "grin", t, 11, 0.1)

    def payoff(S, t):
        setmood("sunrise")
        ice_yard(t, lights=True)
        payoff_people(t)
        cam(S, t, sp["loop"][0], t_whip, Vector((BX - 7.6, -39.0, 16.4)), Vector((BX - 6.8, -38.0, 16.0)),
            Vector((BX + 0.6, -19.0, 0.4)), Vector((BX + 0.6, -18.4, 0.6)), lens=22, k=0.4)

    def insert(S, t):
        setmood("sunrise")
        ice_yard(t, lights=True)
        payoff_people(t)
        toby.face("smug")
        hp = toby.head_pos()
        yawr = toby.root.rotation_euler.z
        f = Vector((math.sin(yawr), -math.cos(yawr), 0))
        C(S, hp + f * 5.6 + Vector((0.6, 0, 0.2)), hp + Vector((0, 0, -0.1)), 28)

    shot(sp["loop"][0], payoff, "B", "PAYOFF (sunrise wide, high from the far corner): the shiny backyard rink under string lights, the street gliding in a circle in Toby's old skate colours (yellow, red, green, blue, orange, purple), the garden hose coiled neatly on its reel, the hand-painted OPEN sign on the fence; Toby in the centre in white skates, arms crossed, deadpan, the bird on his beanie; Grandma on the porch with her mug next to the thermometer, knowing smile, nods once", people=10)
    shot(t_ins, insert, "B", "'And one rink.': quick insert - Toby's flat face, the bird on his beanie, the tiniest smirk", people=1, cu=True)
    shot(t_back, payoff, "B", "PAYOFF held through the word-less tail with the comment hook CAN YOU SKATE? YES OR NO; the circle keeps gliding", people=10)

    def whip(S, t):
        u = clamp((t - t_whip) / 0.3)
        frame0(S, 0.0)
        k = 1.0 - eout(u)
        M = S.camera.matrix_basis
        p = M.translation.copy(); f = M.to_3x3() @ Vector((0, 0, -1))
        C(S, p + Vector((-5.0 * k, 0.0, 1.0 * k)), p + f * 5 + Vector((-8.0 * k, 0, 0)), 22, 25 * k, 0.0, t)

    shot(t_whip, whip, "A", "loop whip into frame 0 (last 0.3 s)", "whip", people=2)

    shots.sort(key=lambda x: x[0])
    return shots


# =============================================================================== build + frame
def words(S, b):
    for sc in S.scenes:
        if sc["beat"] == b: return [x["s"] for x in sc["words"]]
    return []


def times(S):
    T = {sc["beat"]: words(S, sc["beat"]) for sc in S.scenes}
    T["span"] = {sc["beat"]: (sc["start"], sc["end"]) for sc in S.scenes}
    return T


def build(S):
    """Build with the per-operator view-layer refresh switched off (much faster build)."""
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
    D.update(lights={}, sky=None, mood=("rink", "rink", 0.0), daynight=[])
    sun, area = lighting("day")
    area.data.energy = 0.0
    sun.data.angle = math.radians(5)
    vs = bpy.context.scene.view_settings
    try: vs.look = 'AgX - Punchy'
    except Exception: pass
    D["sun"] = sun
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    world_sky()
    bpy.context.scene.camera.data.clip_start = 0.05
    bpy.context.scene.camera.data.clip_end = 900
    D["T"] = times(S)
    build_rink(); build_yard()
    build_cast(); build_props()
    D["rainfx"] = RainFX(size=(26, 30, 18))
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    bloom()
    D["shots"] = make_shots(S)
    print(f"[backyard-rink] objects: {len(bpy.data.objects)}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}  shots: {len(D['shots'])}", flush=True)


def frame(S, t):
    reset(S, t)
    D["rainfx"].on(False)
    fn = D["shots"][0][1]
    for t0, f, *_ in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    apply_mood(t)
    apply_key()
