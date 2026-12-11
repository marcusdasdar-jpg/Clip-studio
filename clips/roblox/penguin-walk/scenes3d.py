"""Penguin walk (TOBY'S CRAZY WORLD, WHOA) – 3D scenes (Agent 2, Animator). Shot list + statistics: ANIMATOR.md.

Camera direction (as #12 / #10 / shooting-star): few places, revisited; long shots (median 1.4-2.6 s outside the refrains)
with slow camera travel; player-camera look (wide lens 20-28 mm, a bit above head height); 2+ people in many shots;
close-ups only for punchlines and Grandma.  Refrain WHOA = Toby in SLOW MOTION: arms windmill, one leg up, then he
FREEZES upright with a flat face (refrain 5: the whole penguin line at once, nobody falls).

World (studs, +z up; 1 stud ~ 1 foot):
  A  THE ICY STREET (x ~ 0), road along +y = one glossy light-blue ICE sheet (x -6..6) with cartoon shine marks, icy
     sidewalks, snowy lawns. Left (fronts at x -16): Toby's house (y -16), the PORCH house (y 3, the mailman's stop,
     two holdouts on the porch), JAY'S house (y 16: big front window -> living room + rug, green grass patch, a DRY
     patch of sidewalk), more houses. Right (fronts at x 16): the neighbor (y 4), GRANDMA'S lavender house (y 24),
     more houses. The BUS STOP (plain blue sign without text + bench) on the left sidewalk at y ~31; the sun rises
     at the far end of the street (+y).
  B  TOBY'S KITCHEN (x ~ 600): shiny checker floor, frosty window, fridge, oven, back doorway (Dad), the butter stripe.
TWO PLACES: A (incl. the bus stop at its end) · B.
Moods: blue dawn (gold rim) -> warm kitchen -> next morning -> warming after Grandma's line -> SUNRISE payoff.
No cars, no bus, no brands. Falls are soft cartoon sits / slides on bottom, back or belly; no head ever hits anything.
No state carries over between frames: reset() puts everything back; every pose derives from t (--dry part starts pass).
"""
from blox import *
from blox import _set
from cast import Toby, Jay, Townie, Dancer, dance
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion

D = {}
SNOW = "#D3DDED"
BX = 600.0                                   # place B (kitchen)
SIGN = Vector((-7.2, 27.3))                  # bus-stop sign (left sidewalk)
BENCH = Vector((-13.4, 36.5))                # bench (behind the crowd, faces +x)
GDOOR = Vector((15.4, 24.0))                 # Grandma's front door step
G_S = Vector((0.2, 41.4))                    # where Grandma stands at the end of the slide
T_HOOK = Vector((0.0, -4.0))                 # Toby in the hook
T3 = Vector((0.4, 17.5))                     # Toby on the ice in front of the bus stop
SLIDE_END = 35.3                             # Toby's feet (root) y at the end of the belly slide
UP = Vector((0.4, 38.3))                     # where Toby gets up (start of the penguin line)
GB = Vector((-2.2, 44.0))                    # Grandma steps back while he gets up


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


def gable(xc, yc, w, d, z0, rh, m, name="roof", along_y=False):
    hw, hd = w / 2, d / 2
    if not along_y:
        v = [(xc - hw, yc - hd, z0), (xc + hw, yc - hd, z0), (xc + hw, yc + hd, z0), (xc - hw, yc + hd, z0),
             (xc - hw, yc, z0 + rh), (xc + hw, yc, z0 + rh)]
        f = [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
    else:
        v = [(xc - hw, yc - hd, z0), (xc + hw, yc - hd, z0), (xc + hw, yc + hd, z0), (xc - hw, yc + hd, z0),
             (xc, yc - hd, z0 + rh), (xc, yc + hd, z0 + rh)]
        f = [(3, 2, 1, 0), (1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (2, 3, 5)]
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


def wall_y(x, y0, y1, z0, h, holes, col, name="wall", th=0.4):
    """Wall along y at x. holes = [(hy0, hy1, hz0, hz1)]."""
    ys = sorted({y0, y1} | {v for hy0, hy1, _, _ in holes for v in (hy0, hy1)})
    P = []
    for ya, yb in zip(ys, ys[1:]):
        cuts = sorted([(hz0, hz1) for hy0, hy1, hz0, hz1 in holes if hy0 <= ya and yb <= hy1])
        zs = [z0]
        for hz0, hz1 in cuts: zs += [hz0, hz1]
        zs.append(z0 + h)
        for za, zb in zip(zs[0::2], zs[1::2]):
            if zb - za > 1e-3: P.append(bx(x - th / 2, x + th / 2, ya, yb, za, zb, col))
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
        print("[penguin-walk] no bloom:", e)


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy)); return l


# =============================================================================== materials: ICE + kitchen tiles
def ice_mat(c1="#8FC9EC", c2="#C2E6F8", name="ice", rough=(0.03, 0.2)):
    """Glossy light-blue ice: streaky colour + streaky roughness (reads as ICE, not wet asphalt) + clear coat."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.35, 0.05, 1.0)
    mp.inputs["Rotation"].default_value = (0, 0, 0.35)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 3.0
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], cr.inputs["Fac"])
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.7
    cr.color_ramp.elements[0].color = (*srgb(c1), 1); cr.color_ramp.elements[1].color = (*srgb(c2), 1)
    L.new(cr.outputs["Color"], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = rough[0]; rr.inputs["To Max"].default_value = rough[1]
    L.new(nz.outputs["Fac"], rr.inputs["Value"]); L.new(rr.outputs["Result"], b.inputs["Roughness"])
    _set(b, "Specular IOR Level", 0.75)
    _set(b, "Coat Weight", 0.8); _set(b, "Coat Roughness", 0.03)
    m.diffuse_color = (*srgb(c1), 1)
    return m


def tile_mat(c1="#F4E3BE", c2="#9CC8E6", scale=0.26):
    m = bpy.data.materials.new("ktiles"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); ck = N.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = (*srgb(c1), 1); ck.inputs["Color2"].default_value = (*srgb(c2), 1)
    L.new(tc.outputs["Object"], ck.inputs["Vector"]); L.new(ck.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.1
    _set(b, "Coat Weight", 0.7); _set(b, "Coat Roughness", 0.04); _set(b, "Specular IOR Level", 0.6)
    m.diffuse_color = (*srgb(c1), 1)
    return m


# =============================================================================== sky: 3-stop gradient (glossy rays see it too -> the ice reflects it)
def world_sky():
    W = bpy.context.scene.world; nt = W.node_tree; N = nt.nodes; L = nt.links
    bg = N["Background"]; out = N["World Output"]
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sp.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.03; mr.inputs["From Max"].default_value = 0.7
    L.new(sp.outputs["Z"], mr.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB"); L.new(mr.outputs["Result"], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position = 0.0; els[1].position = 1.0
    els.new(0.28)
    sky = N.new("ShaderNodeBackground"); L.new(ramp.outputs["Color"], sky.inputs["Color"])
    lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'
    L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    ms = N.new("ShaderNodeMixShader")
    L.new(mx.outputs[0], ms.inputs[0]); L.new(bg.outputs[0], ms.inputs[1]); L.new(sky.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs["Surface"])
    D["sky"] = ramp


# =============================================================================== camera
ROOMS = {"KIT": ((BX - 11.4, BX + 11.4), (-14.0, 7.4), (0.5, 10.6))}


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


def face_cam(o, S, p, spin=0.0):
    d = S.camera.matrix_basis.translation - Vector(p)
    if d.length < 1e-4: return
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), spin)


# =============================================================================== MOODS (blendable) + camera key light
MOODS = {
    #  sky low, sky mid, sky top, fill col, fill str, sun (energy, col, elev, azim), light groups, key power, key col, exposure, sun disc
    "dawn":    dict(sky=("#F4B07E", "#86A9E2", "#2A4FA6"), fill=("#5F80C8", 0.62), sun=(2.6, "#FFB066", 8, 8),
                    groups={"street": 1.0, "win": 1.0}, key=(62, "#FFE6D2"), ex=0.55, disc=0.0),
    "kitchen": dict(sky=("#BFD8F4", "#86A9E2", "#2A4FA6"), fill=("#E8DCC8", 0.45), sun=(0.6, "#BFD6FF", 30, 20),
                    groups={"kit": 1.0, "win": 1.0}, key=(105, "#FFF0DE"), ex=0.35, disc=0.0),
    "morning": dict(sky=("#F8BE88", "#93B8EC", "#2F5CBA"), fill=("#6788CF", 0.6), sun=(3.2, "#FFBE78", 11, 14),
                    groups={"street": 0.5, "win": 0.8}, key=(55, "#FFE8D4"), ex=0.5, disc=0.0),
    "sunrise": dict(sky=("#FF8040", "#FFB07A", "#4F72D4"), fill=("#C88E6E", 0.55), sun=(6.5, "#FF8A3A", 7, 4),
                    groups={"win": 0.6}, key=(46, "#FFD2A8"), ex=0.35, disc=1.0),
}


def setmood(a, b=None, u=0.0):
    D["mood"] = (a, b or a, clamp(u))


def _lc(h0, h1, u):
    a, b = srgb(h0), srgb(h1)
    return tuple(lerp(a[i], b[i], u) for i in range(3))


def apply_mood(t):
    a, b, u = D["mood"]
    A, B = MOODS[a], MOODS[b]
    ramp = D["sky"]
    els = sorted(ramp.color_ramp.elements, key=lambda e: e.position)
    for i in range(3):
        els[i].color = (*_lc(A["sky"][i], B["sky"][i], u), 1)
    D["bg"].inputs[0].default_value = (*_lc(A["fill"][0], B["fill"][0], u), 1)
    D["bg"].inputs[1].default_value = lerp(A["fill"][1], B["fill"][1], u)
    en = lerp(A["sun"][0], B["sun"][0], u); el = lerp(A["sun"][2], B["sun"][2], u); az = lerp(A["sun"][3], B["sun"][3], u)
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
    disc = lerp(A["disc"], B["disc"], u)
    sd = D["sundisc"]; sd.hide_render = disc < 0.05
    sd.location = D.get("sun_at") or (0.0, 420.0, D.get("sun_z", 30.0))
    if D.get("sun_az") is not None and disc > 0.05:
        ar = math.radians(D["sun_az"]); frm = Vector((math.sin(ar) * math.cos(er), math.cos(ar) * math.cos(er), math.sin(er)))
        s.rotation_euler = (-frm).to_track_quat('-Z', 'Y').to_euler()
    D["sundisc_em"].default_value = 6.0 * disc
    night = a == "kitchen"
    for m, (de, ne) in D["daynight"]:
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = ne if night else lerp(de, de * 0.5, u if b == "sunrise" else 0)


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


# =============================================================================== SET A: the icy street
WIN = "#FFC266"


def winmat():
    m = mat(WIN, 0.3, emit=2.2)
    if not any(x[0] is m for x in D["daynight"]):
        D["daynight"].append((m, (1.6, 2.4)))
    return m


def lamp_post(x, y, name, h=8.6):
    join([cyl(0.18, h, (x, y, h / 2), "#2E3442", 10, 0.02), cyl(0.38, 0.5, (x, y, 0.25), "#2E3442", 12, 0.03),
          box((0.9, 0.9, 0.18), (x, y, h + 0.15), "#2E3442", 0.04)], name)
    m = mat("#FFE2A8", 0.3, emit=5.0)
    if not any(x_[0] is m for x_ in D["daynight"]):
        D["daynight"].append((m, (4.0, 6.0)))
    box((0.7, 0.7, 0.8), (x, y, h - 0.35), m, 0.06, name=name + "_lamp")


def pine(x, y, s, P):
    P.append(cyl(0.45 * s, 2.0 * s, (x, y, 1.0 * s), "#5A3A22", 8, 0.0))
    for r, zz in ((2.8, 3.0), (2.1, 5.0), (1.3, 6.8)):
        P.append(cone(r * s, 0.0, 2.6 * s, (x, y, zz * s), "#2E5A3F", 10))
        P.append(cone(r * s * 0.8, 0.0, 1.0 * s, (x, y, (zz + 0.8) * s), SNOW, 10))


def house_a(x, y, yaw, w, wall, door, name, lights=None):
    p = house_lite((x, y, 0), w, 7.0, wall, "#EEF3FA", door, yaw, win=WIN, win_emit=2.2, name=name)
    if lights:
        sx = 1 if yaw == 90 else -1
        fx = x + sx * 4.1
        light_strand((fx, y - w / 2, 7.1), (fx, y + w / 2, 7.1), n=12, sag=0.35, r=0.13, emit=2.4, name=name + "_lights")
    return p


def glints(region, n, seed, name):
    """Cartoon ice shine marks: pairs of short white bars at 40 deg, lying on the ice. One mesh."""
    rs = random.Random(seed)
    m = mat("#FFFFFF", 0.2, emit=1.1)
    P = []
    x0, x1, y0, y1, z = region
    for i in range(n):
        x, y = rs.uniform(x0, x1), rs.uniform(y0, y1)
        a = math.radians(40 + rs.uniform(-8, 8)); L = rs.uniform(0.9, 1.6)
        for k, (dd, ll) in enumerate(((0.0, L), (0.32, L * 0.55))):
            ox, oy = -math.sin(a) * dd, math.cos(a) * dd
            P.append(box((ll, 0.13, 0.012), (x + ox, y + oy, z), m, 0.0, rot=(0, 0, a)))
    return join(P, name)


def build_street():
    snow = mat(SNOW, 0.6); D["snowm"] = snow
    bx(-260, 260, -260, 420, -0.3, -0.02, snow, name="ground")
    ice = ice_mat(); D["ice"] = ice
    bx(-6, 6, -120, 110, -0.1, 0.0, ice, name="road")
    side = ice_mat("#B4D6EE", "#DCEEFA", "iceside", (0.05, 0.3))
    bx(-9.5, -6, -120, 10.4, -0.1, 0.04, side, name="sidewalkL")
    bx(-9.5, -6, 14.2, 110, -0.1, 0.04, side, name="sidewalkL2")
    bx(-9.5, -6, 10.4, 14.2, -0.1, 0.04, mat("#8F8579", 0.9), name="drypatch")          # the DRY patch (Jay's 4th fall)
    join([box((0.2, 0.15, 0.02), (-7.8 + 0.6 * ((i * 7) % 5 - 2), 10.9 + 0.7 * i, 0.05), "#D8D2C8", 0.0, rot=(0, 0, i)) for i in range(5)], "salt")
    bx(6, 9.5, -120, 110, -0.1, 0.04, side, name="sidewalkR")
    glints((-5.4, 5.4, -60, 105, 0.006), 70, 3, "glints")
    glints((-9.2, -6.3, 14.5, 100, 0.046), 10, 4, "glintsL")
    glints((6.3, 9.2, -60, 100, 0.046), 14, 5, "glintsR")
    cols = ["#6FA8DC", "#E8836E", "#86C46E", "#F2BE45", "#A98BDE", "#F07FA0", "#8FCB7A", "#E8A15A", "#6F9BE0", "#F2CF86"]
    # left side (face +x, fronts at x -16)
    house_a(-20.0, -16, 90, 11, "#F2CF86", "#A8323A", "houseToby", True)
    house_a(-20.0, -32, 90, 10, cols[0], "#5A3A2A", "houseL0")
    house_a(-20.0, 40, 90, 10, cols[2], "#5A3A2A", "houseL1", True)
    house_a(-20.0, 56, 90, 10, cols[4], "#3A2A5A", "houseL2")
    house_a(-20.0, 72, 90, 10, cols[6], "#5A3A2A", "houseL3", True)
    # right side (face -x, fronts at x 16)
    house_a(20.0, -14, -90, 10, cols[3], "#3A2A5A", "houseR0", True)
    house_a(20.0, -2, -90, 10, cols[8], "#2A3A6A", "houseNeigh")
    house_a(20.0, 40, -90, 10, cols[5], "#7A2E3A", "houseR1", True)
    house_a(20.0, 56, -90, 10, cols[1], "#3A2A5A", "houseR2")
    house_a(20.0, 72, -90, 10, cols[7], "#5A3A2A", "houseR3", True)
    # GRANDMA'S lavender house (right, y 24) + wreath + her door step
    house_a(20.0, 24, -90, 10, "#A57BE0", "#5A2A7A", "houseGma", True)
    torus(0.55, 0.16, (15.85, 24.0, 4.6), "#2F6B3A", rot=(math.pi / 2, 0, math.pi / 2), seg=16, mseg=6, name="wreathG")
    bx(14.0, 15.9, 22.6, 25.4, -0.02, 0.35, "#B9A58A", 0.03, name="gstep")
    # far end of the street (the sun rises behind these)
    for i, x in enumerate((-30, -16, 16, 30)):
        house_a(x, 92, 180, 11, cols[(i + 6) % 10], "#5A3A2A", f"houseE{i}")
    for i, x in enumerate((-22, 22)):
        house_a(x, -70, 0, 11, cols[(i + 2) % 10], "#5A3A2A", f"houseS{i}")
    Q = []
    for (x, y, s) in ((-27, 30, 1.3), (27, 32, 1.2), (-26, 64, 1.4), (27, 64, 1.3), (-8, 104, 1.6), (8, 106, 1.5), (0, 112, 1.8),
                      (-27, -6, 1.1), (27, -24, 1.0), (-14, 30.5, 0.8), (13.5, 48, 0.8), (13.5, 11.5, 0.75), (-13.8, -24, 0.8)):
        pine(x, y, s, Q)
    join(Q, "pines")
    # soft snowbanks along the outer edge of the sidewalks (not where people step off)
    rs = random.Random(5); P = []
    for sx in (-10.0, 10.0):
        for k in range(30):
            y = -60 + k * 5 + rs.uniform(-1, 1)
            if sx < 0 and (-2 < y < 46 or -20 < y < -12): continue
            if sx > 0 and (0 < y < 8 or 20 < y < 28): continue
            P.append(ball(rs.uniform(0.8, 1.2), (sx + rs.uniform(-0.2, 0.2), y, -0.05), SNOW, sx=0.9, sy=1.6, sz=0.5))
    join(P, "snowbanks")
    for i, (sx, y) in enumerate(((-8.6, -8.0), (8.6, -6.0), (-8.6, 48.0), (8.6, 46.0), (8.6, -22.0))):
        lamp_post(sx, y, f"post{i}")
    addlight("street", point_light((-5.5, -8.0, 8.6), "#FFC98A", 500, 1.5))
    addlight("street", point_light((6.0, -6.0, 8.6), "#FFC98A", 500, 1.5))
    addlight("street", point_light((-6.0, 46.0, 8.6), "#FFC98A", 420, 1.5))
    for (x, y) in ((-13.5, -16.0), (13.5, 4.0), (-13.5, 3.0), (13.5, 24.0), (-13.5, 40.0)):
        addlight("win", point_light((x, y, 4.0), "#FFB566", 200, 2.0))
    winmat()
    # the sun disc (sunrise payoff), far beyond the street end
    em = mat("#FFE0A8", 0.3, emit=6.0)
    D["sundisc_em"] = em.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    D["sundisc"] = ball(16.0, (0, 420, 30), em, name="sundisc")


def build_porch_house():
    """Left side, y 3: a house with a deep front porch (the two holdouts) – the mailman's stop."""
    house_a(-21.0, 3, 90, 11, "#6FA8DC", "#2A4A7A", "housePorch", True)
    P = [bx(-17.0, -13.4, -2.6, 8.6, -0.02, 1.0, "#B9A58A", 0.03), bx(-13.4, -12.2, 1.4, 4.6, -0.02, 0.5, "#B9A58A", 0.03)]
    for y in (-2.4, 8.4):
        P.append(bx(-13.6, -13.4, y - 0.1, y + 0.1, 1.0, 6.6, "#FFFFFF", 0.02))
    P.append(bx(-17.0, -13.2, -2.8, 8.8, 6.6, 7.0, "#EEF3FA", 0.04))
    join(P, "porch")
    join([bx(-12.2, -9.5, 1.8, 4.2, -0.02, 0.045, "#C9D0DA")], "walkP")
    bx(-12.8, -12.2, -1.0, -0.4, 0.0, 3.6, "#2F5597", 0.05, name="mailbox_post")
    bx(-13.0, -12.0, -1.3, -0.1, 3.6, 4.4, "#3B6FB6", 0.08, name="mailbox")


def build_neighbor():
    join([bx(9.5, 16.0, -2.6, -0.6, -0.02, 0.05, "#C9D0DA")], "walkN")
    rs = random.Random(8)
    join([ball(rs.uniform(0.6, 0.9), (11.0 + k * 1.3, 0.6 + rs.uniform(-0.2, 0.3), -0.05), SNOW, sz=0.6) for k in range(4)], "shovelheap")


def build_jay_house():
    """Left side, y 16: Jay's house with a BIG front window -> lit living room with a red rug (4 falls gag)."""
    X0, X1, Y0, Y1, H = -26.0, -16.0, 10.0, 22.0, 7.5
    WALLC = "#E8836E"
    wall_y(X1, Y0, Y1, -0.02, H, [(16.3, 21.3, 1.3, 5.9), (11.2, 13.4, 0.0, 4.4)], WALLC, "wall_jfront")
    join([bx(X0, X1 - 0.2, Y0 - 0.2, Y0 + 0.2, -0.02, H, WALLC), bx(X0, X1 - 0.2, Y1 - 0.2, Y1 + 0.2, -0.02, H, WALLC),
          bx(X0 - 0.2, X0 + 0.2, Y0, Y1, -0.02, H, WALLC)], "jhouse_body")
    bx(X0, X1, Y0, Y1, H, H + 0.3, "#EEF3FA", name="jay_ceil")
    gable(-21.0, 16.0, 11.2, 13.0, H, 3.6, "#EEF3FA", "jay_roof", along_y=True)
    bx(-17.9, -16.25, Y0 + 0.2, 14.6, -0.02, 6.8, "#F3E1C2", name="wall_jhall")              # hall partition behind the door
    bx(X1 - 0.3, X1 - 0.1, 11.2, 13.4, 0.0, 4.4, "#2F6FA8", 0.04, name="jay_door")
    # living room: warm wall, floor, red rug, lamp, sofa
    bx(X0 + 0.2, X1 - 0.2, 14.6, Y1 - 0.2, -0.02, 0.3, "#C99A62", name="jay_floor")
    bx(-25.6, -25.4, 14.6, Y1 - 0.2, 0.3, H, "#F6E3B8", name="wall_jback")
    bx(X0 + 0.2, X1 - 0.2, 14.4, 14.6, 0.3, H, "#F6E3B8", name="wall_jside")
    D["rug"] = Vector((-19.6, 18.8))
    cyl(2.4, 0.05, (-19.6, 18.8, 0.33), "#C83A3A", 32, 0.0, name="jay_rug").scale = (0.8, 1.0, 1)
    join([cyl(0.12, 3.2, (-24.4, 21.0, 1.9), "#3A3A3A", 8, 0.0), cone(0.7, 0.4, 0.8, (-24.4, 21.0, 3.8), "#F6E7C8", 16)], "jay_lamp")
    join([bx(-25.4, -23.6, 15.2, 20.0, 0.3, 1.9, "#6A8CC8", 0.15), bx(-25.4, -24.9, 15.2, 20.0, 0.3, 3.2, "#6A8CC8", 0.15)], "jay_sofa")
    join([bx(-21.6, -21.0, 21.2, 21.8, 0.3, 4.4, "#7A5032", 0.03), ball(1.1, (-21.3, 21.5, 4.9), "#3C8A4A")], "jay_plant")
    addlight("win", point_light((-20.5, 18.5, 6.0), "#FFE2B8", 520, 1.5))
    T = [bx(-16.05, -15.75, 16.1, 21.5, 1.1, 1.35, "#FFFFFF"), bx(-16.05, -15.75, 16.1, 21.5, 5.85, 6.1, "#FFFFFF"),
         bx(-16.05, -15.75, 16.05, 16.35, 1.1, 6.1, "#FFFFFF"), bx(-16.05, -15.75, 21.25, 21.55, 1.1, 6.1, "#FFFFFF")]
    join(T, "jay_wintrim")
    light_strand((-15.9, Y0, 7.6), (-15.9, Y1, 7.6), n=12, sag=0.35, r=0.13, emit=2.4, name="jay_lights")
    # the green GRASS patch in his yard (snow melted under the pine) + the walk to the door
    join([bx(-14.9, -10.6, 18.4, 22.6, -0.02, 0.03, "#5E9E45")] +
         [box((0.12, 0.12, 0.3), (-14.5 + 0.55 * (i % 8), 18.8 + 0.5 * (i // 8), 0.12), "#4C8A38", 0.0) for i in range(56)], "grass")
    join([bx(-16.0, -9.5, 11.6, 13.0, -0.02, 0.05, "#C9D0DA")], "walkJ")


def build_busstop():
    """Plain bus-stop sign (blue plate, white border, NO text/logo) + a wooden bench. No bus, no shelter."""
    x, y = SIGN
    P = [cyl(0.14, 8.2, (x, y, 4.1), "#8A929E", 10, 0.02), cyl(0.4, 0.3, (x, y, 0.15), "#8A929E", 12, 0.02),
         box((0.12, 2.0, 1.5), (x, y, 7.3), "#FFFFFF", 0.04), box((0.16, 1.7, 1.2), (x, y, 7.3), "#2F6FB6", 0.03),
         box((0.18, 1.1, 0.22), (x, y, 7.15), "#FFFFFF", 0.02)]
    join(P, "busstop_sign")
    bxx, byy = BENCH
    P = [box((1.3, 4.6, 0.25), (bxx, byy, 1.45), "#8A5A34", 0.04), box((0.25, 4.6, 1.4), (bxx - 0.62, byy, 2.35), "#8A5A34", 0.04)]
    for sy in (-2.0, 2.0):
        P += [box((1.2, 0.25, 1.4), (bxx, byy + sy, 0.7), "#2E3442", 0.03), box((0.25, 0.25, 2.4), (bxx - 0.6, byy + sy, 1.9), "#2E3442", 0.03)]
    join(P, "bench")
    D["seat_z"] = 1.58


# =============================================================================== SET B: Toby's kitchen (x ~ 600)
def build_kitchen():
    X = BX
    WK = "#F3D9A4"
    bx(X - 12, X + 12, -16, 8, -0.2, 0.0, tile_mat(), name="kfloor")
    wall_x(8.0, X - 12.0, X + 12.0, 0.0, 11.0, [(X - 6.6, X - 1.8, 0.0, 7.4), (X + 0.4, X + 5.6, 4.0, 8.4)], WK, "wall_kback")
    bx(X - 12.2, X - 11.8, -16, 8.2, 0.0, 11.0, WK, name="wall_kl")
    bx(X + 11.8, X + 12.2, -16, 8.2, 0.0, 11.0, WK, name="wall_kr")
    bx(X - 12.2, X + 12.2, -16, 8.2, 11.0, 11.3, "#FFF6E8", name="ceil_k")
    # hallway behind the back doorway (warm), Dad comes in through here
    bx(X - 8.0, X + 0.4, 8.2, 16.0, -0.2, 0.0, planks("#C99A62", "#B9874F"), name="hallfloor")
    bx(X - 8.0, X - 0.4, 15.6, 16.0, 0.0, 11.0, "#E9C98E", name="wall_hall")
    bx(X - 7.2, X - 6.8, 8.2, 16.0, 0.0, 11.0, "#E9C98E", name="wall_hallL")
    bx(X - 1.6, X - 1.2, 8.2, 16.0, 0.0, 11.0, "#E9C98E", name="wall_hallR")
    addlight("kit", point_light((X - 4.2, 12.0, 8.5), "#FFD9A0", 260, 1.0))
    join([bx(X - 6.8, X - 6.6, 7.6, 8.0, 0.0, 7.6, "#FFFFFF"), bx(X - 1.8, X - 1.6, 7.6, 8.0, 0.0, 7.6, "#FFFFFF"),
          bx(X - 6.8, X - 1.6, 7.6, 8.0, 7.4, 7.7, "#FFFFFF")], "kdoor_trim")
    # frosty window (morning outside) + frost in the corners
    bx(X + 0.4, X + 5.6, 8.1, 8.2, 4.0, 8.4, mat("#BFDDF8", 0.3, emit=1.3), name="kwin")
    join([bx(X + 0.2, X + 0.4, 7.6, 8.0, 3.8, 8.6, "#FFFFFF"), bx(X + 5.6, X + 5.8, 7.6, 8.0, 3.8, 8.6, "#FFFFFF"),
          bx(X + 0.2, X + 5.8, 7.6, 8.0, 8.4, 8.6, "#FFFFFF"), bx(X + 0.2, X + 5.8, 7.4, 8.0, 3.7, 4.0, "#FFFFFF"),
          bx(X + 2.9, X + 3.1, 7.7, 8.0, 4.0, 8.4, "#FFFFFF")], "kwin_trim")
    fr = mat("#F4FAFF", 0.6, emit=0.4)
    join([ball(r, (X + px, 8.0, pz), fr, sy=0.15) for (px, pz, r) in ((0.6, 4.2, 0.7), (1.3, 4.1, 0.45), (5.4, 4.2, 0.65), (4.7, 4.1, 0.4),
                                                                      (0.6, 8.2, 0.55), (5.4, 8.2, 0.6), (3.0, 4.15, 0.35))], "frost")
    # counter + cabinets along the back, the oven (right), the fridge (left)
    join([bx(X - 1.4, X + 11.8, 5.0, 8.0, 0.0, 3.0, "#4F8F86", 0.04), bx(X - 1.5, X + 11.8, 4.8, 8.0, 3.0, 3.3, "#EDEDED", 0.03),
          bx(X + 6.0, X + 11.8, 6.6, 8.0, 6.0, 9.0, "#4F8F86", 0.04)], "counter")
    join([bx(X + 6.6, X + 10.2, 4.9, 5.1, 0.6, 2.7, "#2E333C", 0.04), bx(X + 7.0, X + 9.8, 4.82, 4.9, 1.0, 2.2, mat("#FF9A4A", 0.3, emit=1.6), 0.02),
          bx(X + 6.6, X + 10.2, 4.75, 4.9, 2.4, 2.6, "#C9CDD3", 0.02)], "oven")
    join([bx(X - 11.6, X - 7.8, 4.2, 7.8, 0.0, 8.6, "#E9EEF2", 0.1), bx(X - 8.3, X - 8.0, 3.95, 4.2, 1.4, 3.8, "#AEB5BE", 0.05),
          bx(X - 8.3, X - 8.0, 3.95, 4.2, 5.0, 7.2, "#AEB5BE", 0.05), bx(X - 11.6, X - 7.8, 4.12, 4.2, 4.6, 4.7, "#C9CDD3", 0.0),
          bx(X - 11.0, X - 9.6, 4.1, 4.15, 5.6, 6.8, "#FFFFFF"), ball(0.15, (X - 10.3, 4.05, 6.6), "#E8463A")], "fridge")
    join([cyl(0.9, 0.55, (X + 1.5, 6.4, 3.55), "#E8463A", 24, 0.05), ball(0.32, (X + 1.3, 6.3, 4.0), "#F2C230"), ball(0.3, (X + 1.8, 6.6, 4.0), "#E8463A")], "fruit")
    join([cyl(0.08, 1.4, (X + 1.0, 0.0, 10.3), "#333333", 8, 0.0), cone(1.1, 0.35, 0.9, (X + 1.0, 0.0, 9.2), "#E8463A", 20)], "klamp")
    km = mat("#FFE6B8", 0.3, emit=4.0); D["daynight"].append((km, (4.0, 4.0)))
    ball(0.4, (X + 1.0, 0.0, 8.8), km, name="kbulb")
    addlight("kit", point_light((X + 1.0, 0.0, 8.4), "#FFD9A0", 900, 1.2))
    addlight("kit", point_light((X - 6.0, -6.0, 9.0), "#FFE6C4", 500, 2.0))
    addlight("kit", point_light((X + 3.0, 6.5, 6.0), "#CFE3FF", 260, 2.0))
    # a rug by the door + chairs/table on the right side
    join([bx(X + 7.0, X + 11.0, -6.0, -1.0, 2.6, 2.85, "#8A5A34", 0.04)] +
         [bx(x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0.0, 2.6, "#6A4426") for x in (X + 7.4, X + 10.6) for y in (-5.6, -1.4)], "ktable")


# =============================================================================== CAST
def boots(c, boot="#7A4E32", cuff="#F1E7D8"):
    for p in (c.lgL, c.lgR):
        box((1.06, 1.12, 0.95), (0, -0.02, -1.55), boot, 0.1, parent=p, name=c.name + "_boot")
        box((1.22, 1.28, 0.34), (0, -0.02, -1.02), mat(cuff, 0.95), 0.15, parent=p, name=c.name + "_cuff")


def backpack(c, col):
    box((1.5, 0.75, 1.55), (0, 0.88, 1.05), col, 0.15, parent=c.hip, name=c.name + "_pack")
    box((1.2, 0.2, 0.6), (0, 1.3, 0.75), col, 0.08, parent=c.hip, name=c.name + "_pocket")


def build_cast():
    toby = Toby(); jay = Jay(); jay._extra("scarf", "#2B9BD8")
    gma = Blox("gma", skin="light", shirt="#7B4BB3", pants="#4A4A6A", shoes="#3A2A2A", arms="#7B4BB3", hair=("bun", "#D9D9DE"),
               extras=[("placket", "#F3E6F7"), ("roundglasses", "#B8892A"), ("hands",), ("pearls", "#FFFFFF"), ("scarf", "#D8262A")], face="smug")
    boots(gma)
    box((0.42, 0.12, 1.3), (-0.55, -0.6, 1.25), "#D8262A", 0.04, parent=gma.hip, name="gma_scarfend")
    dad = Blox("dad", skin="light", shirt="#3B6FB6", pants="#6B5A45", shoes="#2A2A2A", arms="#3B6FB6",
               hair=("short", "#4A3020"), extras=[("roundglasses", "#222222"), ("hands",)], face="neutral")
    mail = Blox("mailman", skin="tan", shirt="#2F5597", pants="#2F5597", shoes="#1E1E22", arms="#2F5597", hat=("cap", "#2F5597"),
                hair=("short", "#2A1A10"), extras=[("hands",), ("stripe", "#C8372D")], face="happy")
    box((0.7, 1.5, 1.2), (1.35, 0.0, 0.55), "#7A5032", 0.12, parent=mail.hip, name="mail_bag")
    box((0.18, 1.06, 2.5), (0, 0, 1.15), "#5A3A22", 0.03, rot=(0, math.radians(-35), 0), parent=mail.hip, name="mail_strap")
    neigh = Blox("neighbor", skin="tan", shirt="#C8372D", pants="#3A3A5A", shoes="#2A2A2A", arms="#C8372D", hat=("beanie", "#2B3A67", "#FFFFFF"),
                 hair=("short", "#3A2414"), extras=[("hands",), ("plaid", "#5A1E1E"), ("beard", "#4A2E1A")], face="neutral")
    tw = [Townie(i, party=False) for i in range(6)]
    for i, col in ((0, "#3B82F6"), (2, "#E8463A"), (3, "#22B573"), (5, "#F2C230")):
        tw[i]._hat("beanie", col, "#FFFFFF")
    for i, col in ((1, "#F25CA2"), (4, "#F2C230"), (0, "#2EC4D6"), (3, "#E8463A")):
        tw[i]._extra("scarf", col)
    for i, col in ((0, "#E8463A"), (1, "#3B82F6"), (2, "#F2C230"), (4, "#22B573"), (5, "#8E5CF2")):
        backpack(tw[i], col)
    teen = Blox("teen", skin="brown", shirt="#22B573", pants="#2B3A67", shoes="#FFFFFF", arms="#22B573",
                hair=("spiky", "#1E140E"), extras=[("hands",), ("hood", "#1C8A57")], face="neutral")
    pdad = Blox("pdad", skin="light", shirt="#E8A15A", pants="#3A3A3A", shoes="#2A2A2A", arms="#E8A15A",
                hair=("short", "#8A5A2B"), extras=[("hands",), ("plaid", "#9A5A22"), ("bigmustache", "#8A5A2B")], face="neutral")
    dj = Dancer()
    D.update(toby=toby, jay=jay, gma=gma, dad=dad, mail=mail, neigh=neigh, tw=tw, teen=teen, pdad=pdad, dj=dj)
    D["cast"] = [toby, jay, gma, dad, mail, neigh, teen, pdad, dj.c] + tw
    D["defface"] = {"toby": "neutral", "jay": "grin", "gma": "smug", "dad": "neutral", "mailman": "happy", "neighbor": "neutral",
                    "teen": "neutral", "pdad": "neutral", "dancer": "happy"}
    # Toby's SOCKS (kitchen): white socks with a red band; his sneakers are hidden then
    D["shoes"] = [o for o in toby.lgL.children if "_shoe" in o.name] + [o for o in toby.lgR.children if "_shoe" in o.name]
    D["socks"] = []
    for p in (toby.lgL, toby.lgR):
        s = joinb([box((1.0, 1.04, 0.62), (0, 0, -1.72), "#FAFAF6", 0.1), box((1.02, 1.06, 0.14), (0, 0, -1.34), "#D8262A", 0.03)], "toby_sock")
        s.parent = p; D["socks"].append(s)
        toe = box((0.9, 0.42, 0.3), (0, -0.42, -1.86), "#FAFAF6", 0.12, parent=p, name="toby_toe")
        D["socks"].append(toe)
    D["toes"] = [o for o in D["socks"] if o.name.startswith("toby_toe")]


def who(k):
    if k.startswith("tw"): return D["tw"][int(k[2:])]
    return {"jay": D["jay"], "mail": D["mail"], "dad": D["dad"], "gma": D["gma"], "toby": D["toby"], "neigh": D["neigh"],
            "teen": D["teen"], "pdad": D["pdad"], "dj": D["dj"].c}[k]


# =============================================================================== PROPS
def build_props():
    D["props"] = []

    def reg(k, o):
        D[k] = o; D["props"].append(k); o.rotation_mode = 'XYZ'; return o

    # Grandma's cocoa mug (filled to the very brim) + 3 steam wisps
    reg("mug", joinb([cyl(0.4, 0.78, (0, 0, 0.39), "#C8372D", 24, 0.04), cyl(0.405, 0.14, (0, 0, 0.62), "#FFFFFF", 24, 0.02),
                      torus(0.22, 0.07, (0.46, 0, 0.42), "#C8372D", rot=(math.pi / 2, 0, 0), seg=14, mseg=6),
                      cyl(0.36, 0.03, (0, 0, 0.775), "#6A3A1E", 24, 0.0), ball(0.1, (0.1, 0.05, 0.79), "#FFF6EA", sz=0.6)], "mug"))
    sm = mat("#FFFFFF", 0.6, emit=0.5, alpha=0.32)
    try: sm.blend_method = 'BLEND'
    except Exception: pass
    D["steam"] = [ball(0.16, (0, 0, -90), sm, sx=0.8, sy=0.8, sz=1.8, name=f"steam{i}") for i in range(3)]
    # letters (envelopes, no text: a small red stamp corner)
    D["letters"] = [joinb([box((0.62, 0.03, 0.42), (0, 0, 0), "#FFF6E6", 0.01), box((0.14, 0.035, 0.16), (0.2, -0.003, 0.11), "#D8262A", 0.0)], f"letter{i}")
                    for i in range(14)]
    for o in D["letters"]: o.rotation_mode = 'XYZ'
    reg("eyeletter", joinb([box((0.9, 0.04, 0.6), (0, 0, 0), "#FFF6E6", 0.01), box((0.2, 0.045, 0.22), (0.28, -0.004, 0.15), "#D8262A", 0.0)], "eyeletter"))
    # the neighbor's snow shovel: handle along -z from the hand, blade at the end
    reg("shovel", joinb([cyl(0.1, 3.0, (0, 0, -1.5), "#C98A4A", 8, 0.01), box((0.7, 0.25, 0.2), (0, 0, -0.1), "#2E3442", 0.04),
                         box((1.7, 0.12, 1.3), (0, -0.25, -3.4), "#3B82F6", 0.05)], "shovel"))
    # sneakers on the kitchen floor
    for k in ("sneakL", "sneakR"):
        reg(k, joinb([box((1.0, 1.4, 0.5), (0, 0, 0.25), "#F5F5F5", 0.12), box((1.04, 1.44, 0.14), (0, 0, 0.07), "#2F7A47", 0.04)], k))
    # butter: plain paper-wrapped block (one end open), knife, the stripe on the floor (grows along +x), the EMPTY butter dish
    reg("butter", joinb([box((0.62, 1.1, 0.42), (0, 0.15, 0.21), "#F6F1E1", 0.05), box((0.58, 0.4, 0.38), (0, -0.55, 0.19), "#F6D35A", 0.06)], "butter"))
    reg("knife", joinb([box((0.16, 0.16, 0.7), (0, 0, -0.35), "#5A3A22", 0.03), box((0.08, 0.3, 0.9), (0, 0, -1.1), "#D8DCE3", 0.02)], "knife"))
    st = bake(box((1.0, 1.2, 0.04), (0.5, 0, 0.02), mat("#F6D35A", 0.08), 0.0, name="stripe")); reg("stripe", st)
    reg("dish", joinb([box((1.6, 1.0, 0.14), (0, 0, 0.07), "#5FA8E0", 0.05), box((1.6, 0.08, 0.22), (0, -0.48, 0.17), "#5FA8E0", 0.02),
                       box((1.6, 0.08, 0.22), (0, 0.48, 0.17), "#5FA8E0", 0.02), box((1.3, 0.7, 0.02), (0, 0, 0.15), "#FBEFC4", 0.0)], "dish"))
    # Grandma's tiny penguin FOOTPRINTS across the ice: her door -> G_S (shown from the cocoa beat on)
    P = []
    a = Vector((GDOOR.x - 1.4, GDOOR.y)); b = Vector((G_S.x + 0.4, G_S.y - 1.2))
    d = (b - a); L = d.length; d.normalize(); n = Vector((-d.y, d.x))
    k = 0
    s = 0.0
    while s < L:
        p = a + d * s + n * (0.32 if k % 2 else -0.32)
        o = ball(0.36, (p.x, p.y, 0.012), mat("#25466F", 0.7), sx=0.8, sy=1.3, sz=0.06)
        o.rotation_euler = (0, 0, math.atan2(d.x, -d.y) * -1); P.append(o)
        s += 0.75; k += 1
    reg("prints", joinb(P, "prints"))
    # puffs (snow) + "poof" rings for soft landings
    D["puffs"] = [[ball(0.22, (0, 0, -90), mat("#F4F8FF", 0.6, emit=0.15), name=f"puff{g}_{i}") for i in range(8)] for g in range(6)]
    D["warm"] = point_light((0, 0, -60), "#FFC27A", 0, 1.2)


# =============================================================================== FX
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


LET0 = [(-0.8, 0.3, 6.6), (0.9, -0.4, 7.4), (-1.6, 0.8, 5.4), (1.7, 0.2, 6.0), (0.1, 0.9, 8.1), (-0.3, -0.7, 4.8), (1.2, 0.6, 4.6),
        (-1.9, -0.3, 7.6), (2.3, -0.6, 7.0), (0.5, 0.1, 5.6), (-1.0, -0.2, 8.6), (1.9, 0.9, 8.4), (-2.4, 0.5, 6.2), (0.0, -0.9, 6.9)]


def letters(t, c0, t_burst=None, float_mode=True, n=14):
    """Letters in the air around c0. float_mode: drifting slowly (slow-mo feel). t_burst: they fly up from the bag first."""
    for i, o in enumerate(D["letters"]):
        if i >= n: o.hide_render = True; continue
        x, y, z = LET0[i]
        ph = i * 1.37
        if t_burst is not None:
            u = (t - t_burst) / 0.7
            if u < 0: o.hide_render = True; continue
            k = eout(clamp(u))
            p = Vector(c0) + Vector((x * k, y * k, lerp(2.2, z, k)))
        else:
            p = Vector(c0) + Vector((x, y, z))
        p.z -= 0.22 * (t % 40.0) * 0.0 + 0.25 * math.sin(t * 0.9 + ph)
        p.x += 0.18 * math.sin(t * 1.3 + ph)
        o.hide_render = False
        o.location = p
        o.rotation_euler = (0.5 * math.sin(t * 1.1 + ph), 0.6 * math.sin(t * 0.8 + ph * 2), t * 0.7 + ph)


# =============================================================================== per-frame reset
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.root.parent = None
        c.root.rotation_mode = 'XYZ'
        c.root.location = (3000 + i * 30, 3000, 0); c.root.rotation_euler = (0, 0, 0); c.pose()
        c.lgL.rotation_euler = (0, 0, 0); c.lgR.rotation_euler = (0, 0, 0)
        c.face(D["defface"].get(c.name, "neutral" if not c.name.startswith("townie") else ("happy", "grin")[int(c.name[6:]) % 2]))
        show(c.root, True)
    for o in D["shoes"]: o.hide_render = False
    for o in D["socks"]: o.hide_render = True; o.scale = (1, 1, 1)
    for k in D["props"]:
        o = D[k]; o.parent = None; o.scale = (1, 1, 1); o.location = (0, 0, -90); show(o, False)
        if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = (1, 0, 0, 0)
        else: o.rotation_euler = (0, 0, 0)
    for o in D["steam"] + D["letters"]:
        o.hide_render = True; o.location = (0, 0, -90)
    for grp in D["puffs"]:
        for o in grp: o.hide_render = True
    D["warm"].data.energy = 0; D["warm"].location = (0, 0, -60)
    D.update(tgt=None, keyp_override=None, room=None, pfi=0, ex_add=0.0, sun_z=30.0, sun_at=None, sun_az=None)
    setmood("dawn")


def place(key, loc, rot=(0, 0, 0), parent=None, scale=None):
    o = D[key]; show(o, True); o.parent = parent; o.location = Vector(loc)
    if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = Euler(rot).to_quaternion()
    else: o.rotation_euler = Euler(rot)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o


def socks_on(wiggle=0.0):
    for o in D["shoes"]: o.hide_render = True
    for o in D["socks"]: o.hide_render = False
    for o in D["toes"]: o.scale = (1, 1, 1 + wiggle)


# =============================================================================== people helpers
def arm_set(c, side, fwd, sidea):
    r = math.radians
    if side == "R": c.shR.rotation_euler = (r(-fwd), r(-sidea), 0)
    else: c.shL.rotation_euler = (r(-fwd), r(sidea), 0)


def stand(c, x, y, yaw, face=None, t=0.0, seed=0, amt=0.25, z=0.0, **kw):
    c.at(x, y, yaw, z=z); c.idle(t, seed, amt, **kw)
    if face: c.face(face)
    return c


def stiff(c, t, seed=0, up=8.0):
    """Knees LOCKED like two planks, arms straight out sideways (Toby's refusal stance)."""
    tr = 1.5 * math.sin(t * 21 + seed)
    c.pose(armL=(4, 90 + up + tr), armR=(4, 90 + up - tr), head=(0, 2, 0), lean=-2)


def windmill(c, t, t0, k=1.0, leg="R", spd=1.0, legamt=45.0):
    """SLOW-MOTION windmill: arms circling, one leg up. Returns the sideways root tilt (deg) to use in at(tilt=)."""
    ph = (t - t0) * 6.5 * spd
    sL, fL = 100 + 55 * k * math.sin(ph), 55 * k * math.cos(ph)
    sR, fR = 100 + 55 * k * math.sin(ph + math.pi), 55 * k * math.cos(ph + math.pi)
    lg = legamt * k
    c.pose(armL=(fL, sL), armR=(fR, sR), legL=lg if leg == "L" else (-lg * 0.5 if leg == "B" else -3),
           legR=lg if leg == "R" else (-3 if leg != "B" else lg * 0.6), head=(6 * math.sin(ph * 0.5), -4, 7 * k * math.sin(ph)),
           lean=-5 * k * math.sin(ph * 0.7), twist=9 * k * math.sin(ph))
    return 8 * k * math.sin(ph * 0.8)


def penguin(c, t, k=1.0, step=0.0, rate=3.2, seed=0.0, flap=0.0):
    """Knees soft (squat), toes/feet apart, elbows tucked = THE penguin. step>0 = tiny waddle steps. Returns the rock tilt."""
    ph = t * rate * 2 * math.pi + seed
    sq = 1 - 0.09 * k
    rock = 7 * k * math.sin(ph) * (0.4 + 0.6 * step)
    c.pose(armL=(4, 22 + 14 * flap * abs(math.sin(ph))), armR=(4, 22 + 14 * flap * abs(math.sin(ph))),
           legL=12 * step * math.sin(ph), legR=-12 * step * math.sin(ph), head=(0, -2, -rock * 0.6),
           lean=6 * k, squash=sq, bob=-2.0 * (1 - sq) + 0.06 * step * abs(math.sin(ph)))
    c.lgL.rotation_euler.y = math.radians(7 * k); c.lgR.rotation_euler.y = math.radians(-7 * k)
    return rock


def sit_ice(c, x, y, yaw, back=-14.0, arms=True, z=0.0, **kw):
    """Soft cartoon sit on the ice (bottom down, legs out, leaning back on both hands)."""
    c.at(x, y, yaw, z=z - 1.47)
    c.pose(armL=(-28, 16) if arms else (20, 8), armR=(-28, 16) if arms else (20, 8), legL=90 + back, legR=90 + back - 4,
           lean=back, head=kw.get("head", (0, 6, 0)))
    return c


def sit_into(c, x, y, yaw, t, ts, dur=0.16, back=-14.0, z=0.0, slide=(0, 0)):
    """Abrupt sit-down at ts (from standing). Before ts: idle stand."""
    u = clamp((t - ts) / dur)
    if u <= 0:
        stand(c, x, y, yaw, None, t, 2, 0.2, z=z); return 0.0
    e = eout(u)
    c.at(x + slide[0] * e, y + slide[1] * e, yaw, z=z - 1.47 * e)
    c.pose(armL=(lerp(10, -28, e), lerp(6, 16, e) + 30 * math.sin(math.pi * u)), armR=(lerp(10, -28, e), lerp(6, 16, e) + 30 * math.sin(math.pi * u)),
           legL=lerp(0, 90 + back, e), legR=lerp(0, 86 + back, e), lean=lerp(0, back, e), head=(0, 6, 0))
    return e


def lie_back(c, x, y, head_yaw, z=0.62):
    """On the back, face up. head_yaw 0 = head toward +y, 90 = toward -x, -90 = toward +x."""
    c.at(x, y, head_yaw, z=z, tilt=(-90, 0))
    return c


def belly(c, x, y, head_yaw, z=0.6, lift=0.0):
    """On the belly, face down; head_yaw: 180 = head toward +y."""
    c.at(x, y, head_yaw, z=z + lift, tilt=(90, 0))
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


def mug_top():
    return D["mug"].location + Vector((0, 0, 0.78))


# =============================================================================== the PENGUIN LINE (a path + slots)
LINE_PTS = [Vector(p) for p in ((-5.2, -2.0), (-5.0, 8.0), (-5.0, 22.0), (-4.2, 32.5), (-1.8, 37.2), (0.4, 38.3),
                                (3.2, 39.7), (6.2, 41.0), (9.4, 41.6), (12.0, 41.8))]
ORDER = ["toby", "jay", "mail", "neigh", "tw0", "tw1", "tw2", "tw3", "tw4", "tw5", "dj", "teen", "pdad"]
GAP = 3.4
WAD_T0 = 33.25            # Toby starts waddling
WAD_V = 0.62


# payoff (sunrise, a new moment): the line crosses the street diagonally from up the right side toward the bus-stop sign
PAY_PTS = [Vector(p) for p in ((-2.4, 82.0), (-0.6, 72.0), (1.0, 61.0), (2.5, 50.5), (3.4, 41.5), (2.0, 35.0), (-1.4, 31.6), (-5.0, 30.0), (-6.3, 29.4))]
T_PAY = 38.38


def _cum(P):
    c = [0.0]
    for a, b in zip(P, P[1:]): c.append(c[-1] + (b - a).length)
    return c


PATHS = {"A": (LINE_PTS, _cum(LINE_PTS)), "P": (PAY_PTS, _cum(PAY_PTS))}
CUM = PATHS["A"][1]
S_UP = CUM[5]                       # arclength of UP (Toby gets up there)


def path_at(s, path="A"):
    P, CU = PATHS[path]
    s = clamp(s, 0.0, CU[-1])
    for i in range(len(P) - 1):
        if s <= CU[i + 1] or i == len(P) - 2:
            a, b = P[i], P[i + 1]
            u = (s - CU[i]) / max(1e-6, CU[i + 1] - CU[i])
            return a.lerp(b, u), (b - a).normalized()
    return P[-1], (P[-1] - P[-2]).normalized()


def lead_s(t, path="A"):
    if path == "P":
        return PATHS["P"][1][-1] - 3.2 + WAD_V * (t - 43.08)
    return S_UP + WAD_V * max(0.0, t - WAD_T0)


def slot(i, t, path="A"):
    """Position + heading (yaw) of line member i at time t."""
    p, d = path_at(lead_s(t, path) - i * GAP, path)
    return p, math.degrees(math.atan2(d.x, -d.y))


def fwd(yaw):
    a = math.radians(yaw)
    return Vector((math.sin(a), -math.cos(a), 0))


def crowd_pos(i):
    """Where line member i waits at the bus stop (left sidewalk next to its slot at the start of the waddle)."""
    p, _ = path_at(S_UP + WAD_V * 1.0 - i * GAP)
    return Vector((-7.6 if i % 2 else -10.6, p.y))           # two staggered rows (odd: front, even: back)


def make_shots(S):
    T = D["T"]; sp = T["span"]
    shots = []
    toby, jay, gma, dad, mail, neigh, tw, teen, pdad, dj = (D[k] for k in ("toby", "jay", "gma", "dad", "mail", "neigh", "tw", "teen", "pdad", "dj"))

    def shot(t0, fn, place_, desc, kind="std", people=1, cu=False):
        shots.append((t0, fn, place_, desc, kind, people, cu))

    def W(b, i):
        return T[b][i]

    Y = {k: T[k] for k in ("refrain1", "refrain2", "refrain3", "refrain4", "refrain5")}

    # ------------------------------------------------------------ shared street dressing
    MAIL_SIT = Vector((-4.5, 2.2))
    NEIGH_FEET = Vector((8.6, -1.6))
    JAY_HOOK = Vector((3.4, 11.8))

    def fallen_street(t, skip=(), cam_xy=None):
        """The aftermath: mailman sitting (letters floating), neighbor on his back with the shovel up, Jay sitting."""
        cx, cy = cam_xy if cam_xy else camxy(S)
        if "mail" not in skip:
            sit_ice(mail, MAIL_SIT.x, MAIL_SIT.y, yaw_to(MAIL_SIT.x, MAIL_SIT.y, cx, cy) - 10, head=(0, -12, 0))
            mail.face("worried")
            letters(t, Vector((MAIL_SIT.x, MAIL_SIT.y, 0)))
        if "neigh" not in skip:
            lie_back(neigh, NEIGH_FEET.x, NEIGH_FEET.y, 90)
            neigh.pose(armL=(92, 8), armR=(92, -2), legL=4, legR=-6, head=(-25, 0, 0))
            neigh.face("worried")
            place("shovel", (0, 0, -2.0), (0, 0, 0), parent=neigh.shR)
        if "jay" not in skip:
            sit_ice(jay, JAY_HOOK.x, JAY_HOOK.y, yaw_to(JAY_HOOK.x, JAY_HOOK.y, cx, cy) + 12, head=(0, -6, 0))
            jay.face("worried")
        if "tw" not in skip:
            sit_ice(tw[3], -2.6, 22.0, yaw_to(-2.6, 22.0, cx, cy) + 25); tw[3].face("worried")
            lie_back(tw[1], 9.0, 18.0, 70); tw[1].pose(armL=(40, 60), armR=(40, 60), legL=10, legR=-5)

    def gma_cross(t, t0, x0, y0, x1, y1, dur, face="smug", look=None):
        """Grandma crossing the ice with her full cocoa: soft knees, tiny penguin steps, perfectly calm."""
        u = clamp((t - t0) / dur)
        x, y = lerp(x0, x1, u), lerp(y0, y1, u)
        rock = penguin(gma, t, 0.6, 0.8 if 0 < u < 1 else 0.0, 3.4)
        gma.at(x, y, yaw_to(x0, y0, x1, y1) if look is None else look, tilt=(0, rock * 0.6))
        hold_mug(gma, "R", 58, 0.0, t)
        gma.face(face)
        return Vector((x, y))

    # ================= HOOK (frame 0 designed first)
    CAM0 = Vector((0.6, -12.6, 7.0))

    def hook_toby(t):
        x, y = T_HOOK
        toby.at(x, y, 0)
        stiff(toby, t, 1, 12)
        toby.face("neutral")

    def frame0(S, t):
        setmood("dawn")
        u = clamp(t / 2.6)
        C(S, CAM0 + Vector((-0.3 * u, 0.9 * u, -0.15 * u)), Vector((0.0, 10.0, 1.9)).lerp(Vector((-0.3, 10.0, 1.7)), ease(u)), 24)
        hook_toby(t)
        fallen_street(t, cam_xy=(0.7, -14.0))
        gma_cross(t, -1.0, 13.0, 25.0, 7.8, 25.8, 5.0, look=yaw_to(10, 25, 0, 24) - 30)

    shot(0.0, frame0, "A", "FRAME 0 (blue dawn, gold rims): Toby BIG in the centre, standing on the glazed ice, arms out, knees locked, flat face; around him the street is DOWN: the mailman sitting with letters floating above him, the neighbor on his back with the shovel up, Jay sitting legs out; Grandma calmly crosses in the background with her cocoa (plant)", people=5)

    t_I = W("hook", 7) - 0.12                            # 'I refuse.'

    def h2(S, t):                                        # low at the ice: stiff locked knees + sneakers, tilt up to his flat face
        setmood("dawn")
        hook_toby(t)
        fallen_street(t, cam_xy=(0.7, -14.0))
        x, y = T_HOOK
        cam(S, t, t_I, sp["hook"][1], Vector((x + 4.6, y - 6.6, 1.3)), Vector((x + 3.9, y - 5.6, 1.5)),
            Vector((x, y, 2.4)), Vector((x, y, 2.9)), lens=24, k=0.3)

    shot(t_I, h2, "A", "'I refuse.': low 3/4 full-body shot at ice level - Toby stiff as a plank on the shiny ice (reflection), legs dead straight, flat face in frame, slow push", people=1)

    # ================= REFRAIN 1 (slow-mo windmill -> freeze), the fallen street around him
    r1 = Y["refrain1"]

    def toby_wm(t, t0, tf, leg="R", k=1.0, x=None, y=None, yaw=0):
        """Windmill from t0, frozen upright from tf. Returns True when frozen."""
        x = T_HOOK.x if x is None else x; y = T_HOOK.y if y is None else y
        if t < tf:
            tl = windmill(toby, t, t0, k, leg)
            toby.at(x, y, yaw, tilt=(0, tl))
            toby.face("neutral")
            return False
        toby.at(x, y, yaw); stiff(toby, t, 1, 10); toby.face("neutral")
        return True

    def r1a(S, t):
        setmood("dawn")
        toby_wm(t, r1[0] - 0.05, 9e9, "R")
        fallen_street(t, cam_xy=(0.7, -14.0))
        cam(S, t, sp["refrain1"][0], r1[2], Vector((1.0, -11.8, 4.6)), Vector((0.8, -11.2, 4.7)), Vector((0, 4.0, 3.2)), lens=24)

    def r1b(S, t):
        setmood("dawn")
        toby_wm(t, r1[0] - 0.05, 9e9, "L", 1.0)
        fallen_street(t, cam_xy=(8.0, -6.0))
        x, y = T_HOOK
        cam(S, t, r1[2], r1[4], Vector((8.8, y - 4.0, 1.5)), Vector((8.6, y - 3.4, 1.6)), Vector((x, y + 1.0, 3.0)), lens=24)

    def r1c(S, t):
        setmood("dawn")
        toby_wm(t, r1[0] - 0.05, r1[4] + 0.02, "R")
        fallen_street(t, cam_xy=(-3.0, -11.0))
        x, y = T_HOOK
        cam(S, t, r1[4], sp["street"][0] + 0.2, Vector((x - 2.6, y - 7.6, 5.2)), Vector((x - 2.3, y - 7.0, 5.1)), Vector((x, y, 4.2)), lens=26)

    shot(sp["refrain1"][0], r1a, "A", "REFRAIN 1 (WHOA 1-2, front wide): slow-mo - one foot slips, arms windmill, the fallen street behind him, letters still floating", people=4)
    shot(r1[2] - 0.02, r1b, "A", "REFRAIN 1 (WHOA 3-4, low side angle at the ice): one sneaker in the air, arms like a propeller", people=2)
    shot(r1[4] - 0.02, r1c, "A", "REFRAIN 1 (WHOA 5): FROZEN upright, arms out, flat face (medium from the front-left)", people=2)

    # ================= STREET: the mailman fell. The neighbor fell. (one truck shot)
    t_mf = W("street", 2) - 0.32                          # mailman feet go before 'fell.'
    t_nf = W("street", 5) - 0.45                          # neighbor

    def mailman_fall(t):
        x0, y0 = -10.6, 3.0
        u = clamp((t - (t_mf - 1.0)) / 1.0)                # walking out of the porch walk onto the ice
        if t < t_mf:
            x, y = lerp(x0, -7.2, u), lerp(y0, 0.9, u)
            mail.at(x, y, yaw_to(x0, y0, -7.2, 0.9)); mail.walk((t * 1.6) % 1.0, 0.8); mail.face("happy")
            return
        k = sit_into(mail, -7.2, 0.9, yaw_to(x0, y0, -7.2, 0.9), t, t_mf, 0.32, slide=(MAIL_SIT.x + 7.2, MAIL_SIT.y - 0.9))
        mail.face("shocked" if t < t_mf + 0.6 else "worried")
        letters(t, Vector((MAIL_SIT.x, MAIL_SIT.y, 0)), t_burst=t_mf + 0.12)

    def neighbor_fall(t):
        x0 = NEIGH_FEET.x + 1.2
        if t < t_nf:                                      # shovelling his walk, facing +x
            neigh.at(x0, NEIGH_FEET.y, 90)
            s = math.sin(t * 5.0)
            neigh.pose(armL=(60 + 10 * s, -10), armR=(60 + 10 * s, 10), lean=12 + 4 * s)
            place("shovel", (0, 0, -1.9), (math.radians(-20), 0, 0), parent=neigh.shR)
            neigh.face("neutral")
            return
        u = clamp((t - t_nf) / 0.75)
        a = 90 * ease(u)
        x = x0 - 1.2 * eout(clamp((t - t_nf) / 1.2))
        neigh.at(x, NEIGH_FEET.y, 90, z=0.62 * ease(u), tilt=(-a, 0))
        neigh.pose(armL=(lerp(60, 92, u), 8), armR=(lerp(60, 92, u), -2), legL=12 * math.sin(math.pi * u), head=(0, -10 * u, 0))
        place("shovel", (0, 0, -2.0), (0, 0, 0), parent=neigh.shR)
        neigh.face("shocked" if u < 1 else "worried")

    def st1(S, t):
        setmood("dawn")
        mailman_fall(t)
        neighbor_fall(t)
        t0 = sp["street"][0]
        cam(S, t, t0, W("street", 7) - 0.15, Vector((2.6, -12.2, 5.6)), Vector((-1.2, -10.4, 5.6)),
            Vector((-6.2, 1.0, 2.3)), Vector((6.0, -0.6, 2.0)), lens=24, k=0.3)

    shot(sp["street"][0], st1, "A", "'The mailman fell. The neighbor fell.': one slow truck - the mailman walks off the porch path onto the ice, slides gently onto his bottom, letters fly up like confetti -> pan right: the neighbor shovelling his walk slides slowly backwards onto his back, shovel still up", people=2)

    # ================= JAY FELL FOUR TIMES (3 micro-cuts) + 'Once on ice.' hold
    j4 = [W("street", 6) - 0.02, W("street", 6) + 0.27, W("street", 6) + 0.56, W("street", 6) + 0.86]

    def jay_ice(S, t):
        setmood("dawn")
        sit_into(jay, -2.4, 18.6, yaw_to(-2.4, 18.6, 3.5, 12.0), t, j4[0] - 0.02, 0.12)
        jay.face("shocked")
        puff(t, j4[0] + 0.1, Vector((-2.4, 18.0, 0.2)), 0.7)
        C(S, Vector((3.4, 11.4 + 0.3 * (t - j4[0]), 4.6)), Vector((-2.4, 18.6, 1.8)), 24)

    def jay_grass(S, t):
        setmood("dawn")
        sit_into(jay, -12.6, 20.4, yaw_to(-12.6, 20.4, -6.0, 15.0), t, j4[1] - 0.03, 0.12)
        jay.face("shocked")
        C(S, Vector((-6.4, 14.8 + 0.3 * (t - j4[1]), 4.4)), Vector((-12.6, 20.4, 1.6)), 24)

    def jay_rug(S, t):
        setmood("dawn")
        rx, ry = D["rug"]
        sit_into(jay, rx + 0.6, ry, 90 + 12, t, j4[2] - 0.03, 0.12, z=0.36)
        jay.face("shocked")
        C(S, Vector((-9.6, 19.6 + 0.3 * (t - j4[2]), 4.2)), Vector((rx, ry, 2.2)), 26)

    def jay_dry(S, t):                                    # dry sidewalk; then 'Once on ice.' hold with Toby next to him
        setmood("dawn")
        x, y = -7.8, 12.2
        sit_into(jay, x, y, yaw_to(x, y, 2.0, 6.0), t, j4[3] - 0.02, 0.12, back=-10)
        dd = t - j4[3] - 0.3
        if dd > 0:
            set_head(jay, 15 * math.sin(dd * 2.0), 30, 0)
            jay.face("curious")
        else:
            jay.face("shocked")
        tx, ty = -2.6, 13.4
        toby.at(tx, ty, yaw_to(tx, ty, 2.0, 4.0)); stiff(toby, t, 1, 8); toby.face("neutral")
        look_head(toby, jay.head_pos(), 0.5)
        cam(S, t, j4[3] - 0.06, sp["street"][1], Vector((1.6, 4.4, 5.0)), Vector((0.8, 5.6, 4.8)), Vector((-5.2, 12.8, 2.2)), lens=24)

    shot(j4[0] - 0.06, jay_ice, "A", "'Jay fell four times' (1/4, micro-cut): Jay sits down abruptly on the ICE (puff)", "micro", people=1)
    shot(j4[1] - 0.06, jay_grass, "A", "(2/4) on the GRASS - the green patch under the pine in his yard", "micro", people=1)
    shot(j4[2] - 0.06, jay_rug, "A", "(3/4) on his living-room RUG, seen through his big front window", "micro", people=1)
    shot(j4[3] - 0.06, jay_dry, "A", "(4/4) on a DRY, clear patch of sidewalk -> 'Once on ice.' hold: Jay looks down at the dry ground, confused; Toby stiff on the ice next to him, deadpan", people=2)

    # ================= GRANDMA NEVER FALLS (plant)
    def gma1(S, t):
        setmood("dawn")
        t0 = sp["grandma"][0]
        p = gma_cross(t, t0 - 0.7, 12.4, 24.4, 8.6, 25.0, 3.0)
        x, y = 4.8, 31.0
        toby.at(x, y, yaw_to(x, y, 10, 25)); stiff(toby, t, 1, 6); toby.face("neutral")
        look_head(toby, gma.head_pos(), 1.0)
        u = clamp((t - t0) / 1.6)                          # the neighbor slides past behind her, on his back
        lie_back(neigh, lerp(11.5, 5.0, u), 34.6, -78)
        neigh.pose(armL=(92, 8), armR=(92, -2), head=(-30, 0, 0)); neigh.face("worried")
        place("shovel", (0, 0, -2.0), (0, 0, 0), parent=neigh.shR)
        cam(S, t, t0, sp["grandma"][1], Vector((4.0, 15.6, 5.8)), Vector((4.4, 16.6, 5.7)), Vector((8.6, 26.6, 3.0)), Vector((8.2, 27.0, 3.0)), lens=22)

    shot(sp["grandma"][0], gma1, "A", "'Grandma never falls.': Grandma crosses the glazed street from her door with a FULL mug of cocoa (steam), soft knees, tiny penguin steps, calm smile; behind her the neighbor slowly slides past on his back; Toby (stiff, beyond her) follows her with his eyes", people=3)

    # ================= KITCHEN: training
    K = Vector((BX, 0.0))
    KT = Vector((BX - 1.6, -3.2))                         # Toby's training spot

    def kitchen_set(t):
        setmood("kitchen"); D["room"] = "KIT"

    def stripe(x0=BX - 7.2, x1=BX + 3.4, y=-2.0):
        place("stripe", (x0, y, 0.0), scale=(x1 - x0, 1.0, 1.0))

    def train(S, t):
        kitchen_set(t)
        t0 = sp["train"][0]
        x, y = KT
        socks_on()
        tk = W("train", 3) - 0.1                          # 'Knees'
        if t < t0 + 0.55:                                 # last sneaker off: one leg up, it dangles from his hand, then drops
            toby.at(x, y, 15)
            toby.pose(armR=(70, 8), armL=(10, 30), legR=55, lean=14, head=(0, 25, 0))
            place("sneakR", hand_c(toby, "R", 2.2) + Vector((0, 0, -0.5)), (0.4, 0, 0.3))
        else:
            place("sneakR", (x + 1.9, y - 1.4, 0.0), (0, 0, 0.6))
            if t < tk:
                stand(toby, x, y, 15, "neutral", t, 1, 0.2)
            elif t < tk + 0.28:                           # slap the knees
                u = math.sin(math.pi * clamp((t - tk) / 0.28))
                toby.at(x, y, 15); toby.pose(armL=(lerp(10, 32, u), 8), armR=(lerp(10, 32, u), 8), lean=lerp(0, 22, u), head=(0, 10 * u, 0))
            else:
                toby.at(x, y, 15); stiff(toby, t, 1, 6)
            toby.face("neutral" if t < tk else "determined")
        place("sneakL", (x - 1.7, y - 1.6, 0.0), (0, 0, -0.3))
        stripe()
        cam(S, t, t0, sp["train"][1] - 0.1, Vector((x + 8.2, y - 3.4, 3.8)), Vector((x + 6.6, y - 2.6, 3.4)),
            Vector((x, y, 2.8)), Vector((x, y, 2.6)), lens=24, k=0.4)

    shot(sp["train"][0], train, "B", "'So I trained. Knees locked.': Toby's KITCHEN (warm, frosty window): the last sneaker comes off, white SOCKS on the shiny floor, he slaps his knees and locks them like two planks - medium-wide 3/4 side profile, whole body + flat determined face, slow push", people=1)

    # ================= REFRAIN 2 (kitchen, slow-mo on the butter stripe)
    r2 = Y["refrain2"]

    def r2_toby(t, frozen_at=9e9):
        socks_on()
        u = clamp((t - (r2[0] - 0.1)) / (r2[4] - r2[0] + 0.1))
        x = lerp(BX - 6.0, BX + 3.0, eout(u)); y = -2.0
        spin = 180 * ease(clamp((t - r2[2]) / 0.35))
        if t < frozen_at:
            tl = windmill(toby, t, r2[0], 1.0, "L" if t < r2[2] else "R")
            toby.at(x, y, spin, tilt=(0, tl))
        else:
            toby.at(x, y, 180 + 180); stiff(toby, t, 1, 8)
        toby.face("neutral")
        return x

    def r2a(S, t):
        kitchen_set(t); stripe()
        x = r2_toby(t)
        place("sneakL", (KT.x - 1.7, KT.y - 1.6, 0.0), (0, 0, -0.3)); place("sneakR", (KT.x + 1.9, KT.y - 1.4, 0.0), (0, 0, 0.6))
        C(S, Vector((BX - 2.0 + 0.6 * (t - r2[0]), -12.6, 5.6)), Vector((x - 0.6, -1.0, 2.8)), 22)

    def r2b(S, t):
        kitchen_set(t); stripe()
        x = r2_toby(t)
        C(S, Vector((x - 3.2, -7.6, 1.6)), Vector((x, -2.0, 2.4)), 24)

    def r2c(S, t):
        kitchen_set(t); stripe()
        r2_toby(t, r2[4] - 0.03)
        stand(dad, BX - 4.2, 9.6, 0, "neutral", t, 3, 0.1)
        dad.pose(armR=(60, 6), armL=(8, 6)); place("dish", hand_c(dad, "R", 2.0) + Vector((0, 0, -0.1)))
        C(S, Vector((BX - 7.0, -9.5, 4.6)), Vector((BX + 0.5, 3.0, 3.4)), 20)

    shot(sp["refrain2"][0], r2a, "B", "REFRAIN 2 (WHOA 1-2): in socks on the butter stripe, Toby slides across the shiny kitchen floor in slow motion, arms windmilling", people=1)
    shot(r2[2] - 0.02, r2b, "B", "REFRAIN 2 (WHOA 3-4, low by the floor): half-turn spin, one leg up, sock feet on the buttery shine", people=1)
    shot(r2[4] - 0.03, r2c, "B", "REFRAIN 2 (WHOA 5): FROZEN like a statue in front of the oven, flat face - in the back doorway DAD appears with an empty butter dish", people=2)

    # ================= 'Kitchen floor. Socks. Butter.' + Dad
    TK = Vector((BX + 3.0, -2.0))                         # Toby frozen at the stripe end

    def kfloor(S, t):                                     # low dolly along the gleaming floor to his socks (toes wiggle on 'Socks.')
        kitchen_set(t); stripe()
        wig = 0.35 * max(0.0, math.sin((t - W("kitchen", 2)) * 18)) if t > W("kitchen", 2) - 0.05 else 0.0
        socks_on(wig)
        toby.at(TK.x, TK.y, 0); stiff(toby, t, 1, 8); toby.face("neutral")
        t0 = sp["kitchen"][0]
        cam(S, t, t0, W("kitchen", 3) - 0.1, Vector((TK.x - 6.6, TK.y - 7.0, 1.0)), Vector((TK.x - 4.8, TK.y - 5.4, 0.9)),
            Vector((TK.x + 0.6, TK.y + 0.6, 1.3)), Vector((TK.x, TK.y, 1.1)), lens=24, k=0.3)

    shot(sp["kitchen"][0], kfloor, "B", "'Kitchen floor. Socks.': low side dolly across the gleaming checker floor and the yellow stripe - Toby whole, white socks reading on the shiny floor, flat face in frame; toes wiggle on 'Socks.'", people=1)

    TKN = Vector((BX + 3.6, -0.4))                        # kneeling spot (stripe end in front of him)
    t_dad_in = W("dad", 0) - 0.25

    def dad_walk_in(t):
        u = clamp((t - t_dad_in) / 0.9)
        y = lerp(10.0, 0.6, eout(u))
        dad.at(BX - 4.2, y, 0)
        if u < 1: dad.walk((t * 1.7) % 1.0, 0.7)
        else: dad.idle(t, 3, 0.1)
        arm_set(dad, "R", 55, 6)
        place("dish", hand_c(dad, "R", 2.0) + Vector((0, 0, -0.1)), (0, 0, 0))
        look = ramp(t, W("dad", 3) - 0.3, W("dad", 3))
        set_head(dad, 25 * look, 38 * look)
        dad.face("curious" if look > 0.5 else "neutral")

    def toby_kneel(t, spread=True):
        socks_on()
        toby.at(TKN.x, TKN.y, yaw_to(TKN.x, TKN.y, BX - 2.0, -6.0), z=-1.47)
        s = math.sin(t * 9.0) if spread else 0.0
        toby.pose(armR=(42 + 6 * s, 6 + 14 * s), armL=(18, 4), legL=-84, legR=-84, lean=6, head=(-12, 12, 0))
        place("knife", (0, 0, -2.0), (math.radians(-40), 0, 0), parent=toby.shR)
        toby.face("determined")

    def butter(S, t):
        kitchen_set(t)
        u = ramp(t, sp["kitchen"][2] if False else W("kitchen", 3) - 0.1, sp["kitchen"][1] + 0.6)
        stripe(BX - 7.2, BX + 1.6 + 1.6 * u)
        toby_kneel(t)
        place("butter", (TKN.x + 1.3, TKN.y - 1.4, 0.0), (0, 0, 0.5))
        if t >= t_dad_in: dad_walk_in(t)
        cam(S, t, W("kitchen", 3) - 0.15, W("dad", 3), Vector((BX + 1.6, -12.0, 4.4)), Vector((BX + 1.0, -13.2, 4.6)),
            Vector((BX + 1.6, -0.6, 1.8)), Vector((BX - 0.2, 0.6, 2.4)), lens=22, lens1=20)

    shot(W("kitchen", 3) - 0.15, butter, "B", "'Butter.' -> 'Dad found the butter.': Toby kneels, dead serious, spreading a thick yellow stripe across the tiles with a butter knife (plain paper-wrapped block, no brand); Dad steps in through the back doorway with the EMPTY butter dish and looks down at the shiny yellow floor", people=2)

    t_dw = W("dad", 6)                                    # 'whoa'

    def dadwhoa(S, t):
        kitchen_set(t)
        stripe(BX - 7.2, BX + 3.2)
        toby_kneel(t, spread=False)
        set_head(toby, -40, 8 + nod(t, t_dw + 0.35, 16, 0.6))
        toby.face("neutral")
        t0 = W("dad", 4) - 0.35
        u = clamp((t - t0) / 1.0)
        x = lerp(BX - 4.2, BX - 0.8, eout(u)); y = -2.0
        yy = lerp(0.6, -2.0, clamp((t - (t0 - 0.4)) / 0.4))
        if t < t0:
            dad.at(BX - 4.2, yy, 0); dad.walk((t * 1.7) % 1.0, 0.5); dad.face("curious")
            arm_set(dad, "R", 55, 6)
        elif t < t_dw + 0.12:
            tl = windmill(dad, t, t0, 0.9, "R", spd=0.9)
            dad.at(x, y, 0, tilt=(0, tl)); dad.face("shocked")
        else:
            dad.at(x, y, 0); dad.pose(armR=(178, 2), armL=(4, 92), head=(0, -4, 0)); dad.face("shocked")
        place("dish", hand_c(dad, "R", 2.3), (-0.6, 0, 0))
        cam(S, t, sp["dad"][0] + 1.04, sp["dad"][1], Vector((BX - 1.8, -11.4, 4.8)), Vector((BX - 1.4, -10.4, 4.7)),
            Vector((BX + 0.4, -1.0, 3.0)), lens=22)

    shot(W("dad", 4) - 0.35 - 0.12, dadwhoa, "B", "'Dad said whoa.': Dad's foot hits the stripe - the same slow-mo windmill as Toby's refrain - he FREEZES upright, butter dish held high, mouth an 'O' (the caption pops WHOA!); Toby, kneeling in socks, gives one slow nod", people=2)

    # ================= BUS STOP (next morning)
    def bus_crowd(t, look=None, face=None, skip=(), sitting_jay=True, lean=0.0, eyes_letter=0.0, grip=0.0):
        for i, k in enumerate(ORDER):
            if k in ("toby", "dj", "teen", "pdad") or k in skip: continue
            c = who(k)
            p = crowd_pos(i)
            if k == "jay" and sitting_jay:
                c.sit(BENCH.x, BENCH.y + 0.5, 90, seat=1.45, armL=(lerp(10, -8, grip), lerp(6, 30, grip)), armR=(lerp(10, -8, grip), lerp(6, 30, grip)))
                c.face("worried" if grip > 0.3 else "grin")
            else:
                stand(c, p.x, p.y, 90, face, t, i * 3, 0.2)
                if lean: c.pose(lean=lean, armL=(8, 6), armR=(8, 6))
                if k == "mail" and eyes_letter > 0:
                    aim_arm(c, "R", c.head_pos(0.9, 0.05).lerp(c.head_pos() + Vector((0.6, 0, -2.2)), 1 - eyes_letter))
                    place("eyeletter", hand_c(c, "R", 2.0) + Vector((0, 0, 0.2)), (0, 0, math.radians(90)))
            if look is not None:
                look_head(c, look, 0.85)

    def b1(S, t):
        setmood("morning")
        t0 = sp["busstop"][0]
        u = clamp((t - (t0 - 0.6)) / 1.6)
        x, y = lerp(1.8, T3.x, u), lerp(10.6, T3.y, eout(u))
        toby.at(x, y, 0 + 180 * 0); toby.root.rotation_euler.z = math.radians(180)
        ph = (t * 2.2) % 1.0
        toby.pose(armL=(4, 96), armR=(4, 96), legL=14 * math.sin(ph * 6.283), legR=-14 * math.sin(ph * 6.283), head=(0, 0, 0), lean=-3)
        toby.face("neutral")
        bus_crowd(t, look=toby.head_pos(), face=None)
        cam(S, t, t0, sp["busstop"][1], Vector((7.2, 6.2, 6.4)), Vector((6.6, 7.4, 6.2)), Vector((-4.8, 24.0, 3.0)), Vector((-4.0, 25.0, 3.0)), lens=22)

    def b2(S, t):                                         # knees CU (same framing as the kitchen)
        setmood("morning")
        x, y = T3
        toby.at(x, y, 180)
        tk = W("busstop", 2) - 0.05
        if tk <= t < tk + 0.28:                           # tap the knees (as in the kitchen), then lock
            u = math.sin(math.pi * clamp((t - tk) / 0.28))
            toby.pose(armL=(lerp(10, 32, u), 8), armR=(lerp(10, 32, u), 8), lean=lerp(0, 22, u), head=(0, 10 * u, 0))
        else:
            stiff(toby, t, 1, 8)
        toby.face("determined" if t > tk else "neutral")
        bus_crowd(t, look=toby.head_pos())
        cam(S, t, W("busstop", 2) - 0.12, sp["busstop"][1], Vector((x + 8.4, y + 5.4, 3.7)), Vector((x + 7.0, y + 4.6, 3.5)),
            Vector((x - 0.8, y + 0.4, 2.8)), Vector((x - 0.8, y + 0.4, 2.6)), lens=24, k=0.4)

    shot(sp["busstop"][0], b1, "A", "'Bus stop.': next morning, the plain bus-stop sign (no text) + bench at the end of the icy street; the whole street waits there (Jay on the bench, the mailman, the neighbor, townies with backpacks); Toby walks out onto the ice towards them, stiff as a robot", people=8)
    shot(W("busstop", 2) - 0.12, b2, "A", "'Knees locked.': same 3/4 side framing as the kitchen - Toby whole, taps his knees and locks them like planks, flat determined face; the bus-stop crowd behind", people=6)

    # ================= REFRAIN 3 (in front of the whole bus stop)
    r3 = Y["refrain3"]
    t_tip = sp["slide"][0] - 0.1

    def r3_toby(t, frozen_at=9e9):
        x, y = T3
        if t < frozen_at:
            tl = windmill(toby, t, r3[0] - 0.05, 1.0, "R" if t < r3[2] else "L")
            toby.at(x, y, 180, tilt=(0, tl))
        elif t < t_tip:
            toby.at(x, y, 180); stiff(toby, t, 1, 10)
        else:                                             # the plank tips forward (feet slip back)
            a = 30 * ein(clamp((t - t_tip) / 0.25))
            toby.at(x, y, 180, tilt=(a, 0)); stiff(toby, t, 1, 10)
        toby.face("neutral")

    def r3a(S, t):
        setmood("morning")
        r3_toby(t)
        bus_crowd(t, look=toby.head_pos(), lean=10 * ramp(t, r3[0], r3[1]))
        cam(S, t, sp["refrain3"][0], r3[2], Vector((8.4, 10.4, 5.2)), Vector((8.2, 11.0, 5.1)), Vector((-1.2, 20.0, 3.4)), lens=22)

    def r3b(S, t):
        setmood("morning")
        r3_toby(t)
        bus_crowd(t, look=toby.head_pos(), grip=ramp(t, r3[2], r3[2] + 0.12), eyes_letter=ramp(t, r3[3] - 0.1, r3[3] + 0.05), face="worried")
        x, y = T3
        cam(S, t, r3[2], r3[4], Vector((x + 7.4, y - 4.8, 5.2)), Vector((x + 7.2, y - 4.3, 5.2)), Vector((x - 5.0, y + 6.0, 2.8)), lens=22)

    def r3c(S, t):
        setmood("morning")
        r3_toby(t, r3[4] - 0.02)
        ex = ramp(t, r3[4] + 0.1, r3[4] + 0.25)
        bus_crowd(t, look=toby.head_pos(), face="happy" if ex > 0.5 else "worried")
        x, y = T3
        cam(S, t, r3[4], sp["slide"][0], Vector((x + 2.2, y + 7.6, 4.8)), Vector((x + 2.0, y + 7.2, 4.8)), Vector((x, y, 3.8)), lens=26)

    shot(sp["refrain3"][0], r3a, "A", "REFRAIN 3 (WHOA 1-2): in front of the whole bus stop - slip, slow-mo windmill; the crowd leans in", people=8)
    shot(r3[2] - 0.02, r3b, "A", "REFRAIN 3 (WHOA 3-4): one leg up - Jay grips the bench, the mailman covers his eyes with a letter", people=6)
    shot(r3[4] - 0.02, r3c, "A", "REFRAIN 3 (WHOA 5): frozen perfectly upright, everyone exhales... then, right on the cut, the stiff plank tips forward", people=3)

    # ================= BELLY SLIDE: past everybody, to Grandma's boots
    t_s0 = sp["slide"][0]
    t_stop = W("slide", 6) + 0.1                          # stops on 'boots.'

    def slide_y(t):
        u = clamp((t - t_s0) / (t_stop - t_s0))
        return lerp(T3.y, SLIDE_END, 1 - (1 - u) ** 1.7)

    def toby_belly(t, look_up=0.0):
        y = slide_y(t)
        belly(toby, T3.x, y, 180)
        toby.pose(armL=(10, 8), armR=(10, 8), legL=-6, legR=6, head=(0, lerp(-70, -85, look_up), 0))
        toby.face("neutral")
        return Vector((T3.x, y))

    def gma_stand(t, face="smug", sip=0.0, x=None, y=None, yaw=None):
        x = G_S.x if x is None else x; y = G_S.y if y is None else y
        stand(gma, x, y, 0 if yaw is None else yaw, face, t, 7, 0.06)
        hold_mug(gma, "L", 58, sip, t)

    def slide1(S, t):
        setmood("morning")
        p = toby_belly(t)
        bus_crowd(t, look=toby.head_pos() + Vector((0, 0, -1.0)), face="worried")
        gma_stand(t)
        u = ramp(t, t_s0, W("slide", 2) + 0.1)            # in front, low -> orbit to his side and track
        a = math.radians(lerp(0, 72, u))
        hp = toby.head_pos()
        off = Vector((math.sin(a) * 6.2, math.cos(a) * 6.2, 0))
        C(S, Vector((hp.x, hp.y, 0)) + off + Vector((0, 0, lerp(1.4, 3.6, u))), hp + Vector((lerp(0, -3.5, u), lerp(-0.5, 1.0, u), lerp(-0.4, 0.6, u))), 24)

    shot(t_s0, slide1, "A", "'Belly slide. Past everybody.': soft cartoon slide, no impact - Toby flat on his belly gliding in slow motion on the shiny ice, flippers at his sides, deadpan, beanie on (low in front) -> the camera swings round to track alongside as he glides past the whole bus-stop crowd, every head turning (worried, nobody laughs)", people=8)

    def slide2(S, t):
        setmood("morning")
        toby_belly(t, ramp(t, t_stop, t_stop + 0.3))
        gma_stand(t, face="smug", yaw=28)
        set_head(gma, 0, lerp(30, 10, ramp(t, t_stop + 0.2, sp["slide"][1])))
        u = ramp(t, t_stop + 0.05, sp["slide"][1] + 0.1)
        C(S, Vector((G_S.x + 6.2, G_S.y - 2.8, lerp(0.75, 2.8, u))), Vector((G_S.x - 0.3, G_S.y - 0.9, lerp(0.7, 5.0, ease(u)))), 26)

    shot(W("slide", 4) - 0.1, slide2, "A", "'To Grandma's boots.': low CU at ice level - he glides to a gentle stop, nose an inch from a pair of fuzzy SNOW BOOTS; tilt up the boots to Grandma", people=2, cu=True)

    # ================= COCOA
    def lying_toby(t, look_up=1.0):
        belly(toby, T3.x, SLIDE_END, 180)
        toby.pose(armL=(10, 8), armR=(10, 8), legL=-6, legR=6, head=(0, -85, 0))
        toby.face("neutral")

    def cocoa1(S, t):                                     # wide reverse: her calm footprint track from her door across the glazed street
        setmood("morning", "sunrise", 0.12)
        lying_toby(t)
        gma_stand(t)
        place("prints", (0, 0, 0))
        bus_crowd(t, look=gma.head_pos(), face="happy")
        t0 = sp["cocoa"][0]
        cam(S, t, t0, W("cocoa", 7) - 0.1, Vector((-6.5, 18.0, 9.6)), Vector((-5.6, 19.6, 9.0)),
            Vector((3.6, 35.0, 0.8)), Vector((2.2, 37.0, 1.4)), lens=20, k=0.3)

    shot(sp["cocoa"][0], cocoa1, "A", "'She crossed the ice with full cocoa.': high wide reverse - her neat track of tiny penguin footprints runs across the whole glazed street from her front door to where she stands, mug in hand, Toby on his belly at her boots", people=6)

    def cocoa2(S, t):                                     # mug ECU, Toby's upturned face beyond
        setmood("morning", "sunrise", 0.15)
        lying_toby(t)
        gma_stand(t)
        D["mug"].location += Vector((0.15, -0.75, -0.25))          # held out a little: the brim is clear of her hand
        steam(t, mug_top())
        top = mug_top()
        lk = ramp(t, W("cocoa", 8) + 0.1, W("cocoa", 8) + 0.5)
        set_head(toby, 0, lerp(-85, -95, lk))
        C(S, top + Vector((-2.0, -1.4, 1.2)) + Vector((-0.08, 0.05, 0.03)) * (t - W("cocoa", 7)), top + Vector((0.2, -0.3, -0.5)), 30)

    shot(W("cocoa", 7) - 0.1, cocoa2, "A", "'Not one drop.': ECU of her mug - cocoa to the very brim, steaming, perfectly still; beyond it Toby, still on his belly, looks up at the mug, then at her", people=2, cu=True)

    # ================= THE WISDOM (on HER FACE)
    t_w1 = W("said", 0) - 0.5                             # 0.5 s hold on her smile before 'Knees'

    def warm_on(p, e=650.0):
        w = D["warm"]; w.location = p; w.data.energy = e

    def gma_soft(t, k):
        """Grandma with soft knees (penguin squat k), mug in hand."""
        rock = penguin(gma, t, k, 0.0)
        gma.at(G_S.x, G_S.y, 0)
        hold_mug(gma, "L", 58, 0.0, t)

    def said1(S, t):                                      # MCU of HER face: knowing smile, warm light; knees soften
        setmood("morning", "sunrise", 0.2)
        lying_toby(t)
        k = ramp(t, W("said", 0), W("said", 1) + 0.2)
        gma_soft(t, k)
        gma.face("smug")
        set_head(gma, 6, 24 - 4 * k)
        hp = gma.head_pos()
        warm_on(hp + Vector((1.6, -3.2, 1.4)), 600.0)
        C(S, hp + Vector((-0.9, -4.3, -0.5)) + Vector((0.05, 0.12, 0.0)) * (t - t_w1), hp + Vector((0, 0, -0.35)), 30)

    shot(t_w1, said1, "A", "THE WISDOM (1): hold ~0.5 s on Grandma's FACE - medium close-up, warm light, calm knowing smile - then 'Knees soft.' (her knees soften, she sinks a little)", people=1, cu=True)

    t_w2 = W("said", 2) - 0.12                            # 'Small'

    def said2(S, t):                                      # 'Small steps. Be the penguin.' low two-shot: her face + boots + Toby at her feet
        setmood("morning", "sunrise", 0.28)
        lying_toby(t)
        toby.face("curious" if t > W("said", 4) else "neutral")
        steps = clamp((t - W("said", 2)) / 0.7)
        pen = ramp(t, W("said", 4) - 0.05, W("said", 6))
        x = G_S.x + 0.35 * math.sin(math.pi * steps)
        rock = penguin(gma, t, 0.6 + 0.4 * pen, 1.0 if (0 < steps < 1 or pen > 0.5) else 0.0, 3.6, flap=pen)
        gma.at(x, G_S.y, 0, tilt=(0, rock))
        sip = ramp(t, W("said", 6) + 0.25, W("said", 6) + 0.6)
        hold_mug(gma, "L", 58, sip * 0.9, t)
        gma.face("smug" if sip < 0.5 else "happy")
        set_head(gma, 0, 22 * (1 - pen) + 6)
        warm_on(gma.head_pos() + Vector((1.6, -3.2, 1.4)), 500.0)
        cam(S, t, t_w2, sp["said"][1], Vector((G_S.x + 7.4, G_S.y - 6.2, 3.3)), Vector((G_S.x + 6.6, G_S.y - 5.6, 3.3)),
            Vector((G_S.x - 0.2, G_S.y - 0.6, 3.0)), lens=24)

    shot(t_w2, said2, "A", "THE WISDOM (2): 'Small steps. Be the penguin.' - low two-shot, her face clear at the top: her boots take two tiny shuffles, she tucks her elbows, toes out, one tiny waddle, sips her cocoa; Toby (on his belly at her feet) - eyes widen. She does NOT pull him up", people=2)

    # ================= REFRAIN 4: he gets up HIMSELF, knees soft, wobbles shrink -> perfect penguin
    r4 = Y["refrain4"]

    def r4_toby(t):
        up = ease(clamp((t - (r4[0] - 0.04)) / 0.3))
        if up < 1:                                        # push up from the belly by himself
            belly(toby, UP.x, lerp(SLIDE_END, UP.y, up), 180, lift=0)
            toby.root.rotation_euler.x = math.radians(90 * (1 - up))
            toby.pose(armL=(lerp(-40, 10, up), 20), armR=(lerp(-40, 10, up), 20), legL=0, legR=0, head=(0, -40 * (1 - up), 0))
            toby.root.location.z = 0.6 * (1 - up)
            return
        wob = max(0.0, 1.0 - (t - r4[0]) / 0.85)
        yaw = lerp(180, 117, ease(ramp(t, r4[0] + 0.28, r4[1] + 0.1)))
        frozen = t > r4[4] - 0.02
        if not frozen and wob > 0.15:
            ph = (t - r4[0]) * 6.0
            rock = penguin(toby, t, 1.0, 0.6, 2.4)
            s = 26 * wob * math.sin(ph * 2.2)
            toby.pose(armL=(10 * wob, 22 + s), armR=(10 * wob, 22 - s), squash=0.91, bob=-0.18, lean=6)
            toby.lgL.rotation_euler.y = math.radians(7); toby.lgR.rotation_euler.y = math.radians(-7)
            toby.at(UP.x, UP.y, yaw, tilt=(0, 6 * wob * math.sin(ph * 1.5)))
        else:
            penguin(toby, t, 1.0, 0.0)
            toby.at(UP.x, UP.y, yaw)
        toby.face("neutral")

    def r4a(S, t):
        setmood("morning", "sunrise", 0.35)
        r4_toby(t)
        gma_stand(t, "smug", x=GB.x, y=GB.y, yaw=yaw_to(GB.x, GB.y, 5, 36))
        cam(S, t, sp["refrain4"][0], r4[2], Vector((UP.x + 7.6, UP.y - 5.0, 4.8)), Vector((UP.x + 7.2, UP.y - 4.6, 4.7)), Vector((UP.x, UP.y + 1.5, 2.4)), lens=24)

    def r4b(S, t):
        setmood("morning", "sunrise", 0.38)
        r4_toby(t)
        gma_stand(t, "smug", x=GB.x, y=GB.y, yaw=yaw_to(GB.x, GB.y, 5, 36))
        cam(S, t, r4[2], r4[4], Vector((UP.x + 6.2, UP.y - 1.0, 4.0)), Vector((UP.x + 5.8, UP.y - 0.9, 4.0)), Vector((UP.x, UP.y, 3.0)), lens=26)

    def r4c(S, t):
        setmood("morning", "sunrise", 0.42)
        r4_toby(t)
        gma_stand(t, "happy", x=GB.x, y=GB.y, yaw=yaw_to(GB.x, GB.y, 5, 36))
        set_head(gma, 0, 10 + nod(t, r4[4] + 0.05, 18, 0.4))
        cam(S, t, r4[4], sp["waddle"][0] + 0.15, Vector((UP.x + 6.8, UP.y - 3.6, 4.2)), Vector((UP.x + 6.5, UP.y - 3.3, 4.2)),
            Vector((UP.x - 0.2, UP.y + 1.6, 3.2)), lens=24)

    shot(sp["refrain4"][0], r4a, "A", "REFRAIN 4 (WHOA 1-2): Toby gets up BY HIMSELF - knees soft, toes out, elbows tucked; first tiny step, wobble, freeze (Grandma beside him, watching)", people=2)
    shot(r4[2] - 0.02, r4b, "A", "REFRAIN 4 (WHOA 3-4): the wobble is now only a small sway", people=2)
    shot(r4[4] - 0.02, r4c, "A", "REFRAIN 4 (WHOA 5): a perfect penguin pose, still deadpan - Grandma behind him nods once", people=2)

    # ================= WADDLE: I waddled. Then the whole street did.
    j0 = W("waddle", 2)
    JOIN = {k: j0 + d for k, d in (("neigh", 0.05), ("mail", 0.2), ("jay", 0.35), ("tw1", 0.5), ("tw0", 0.65), ("tw3", 0.8),
                                   ("tw2", 0.95), ("tw5", 1.1), ("tw4", 1.25))}     # front row first, then the one behind
    JOIN_DUR = 0.55
    T_DJ = sp["dancer"][0] - 0.2                          # the Dancer is in the line from his beat on
    T_HOLD = W("dancer", 4) + 0.05                        # the porch holdouts step off on 'it'

    def line(t, members=None, face=None, windmill_at=None, freeze_at=None, frozen_toby=False, path="A"):
        """Pose the penguin line at t. Members not yet joined wait at the bus stop (crowd_pos) or on the porch."""
        out = {}
        for i, k in enumerate(ORDER):
            if members is not None and k not in members: continue
            c = who(k)
            p, yaw = slot(i, t, path)
            seed = i * 0.9
            joined = 1.0
            if path == "P": pass
            elif k in JOIN:
                joined = clamp((t - JOIN[k]) / JOIN_DUR)
            if k == "dj" and t < T_DJ: continue
            if k in ("teen", "pdad") and path == "A":
                ts = T_HOLD + (0.25 if k == "pdad" else 0.0)
                src = Vector((-14.4, 4.4 if k == "teen" else 1.6))
                joined = clamp((t - ts) / 2.2)
                if joined <= 0:
                    stand(c, src.x, src.y, yaw_to(src.x, src.y, -5, 10), "grin" if t > T_HOLD - 0.4 else "neutral", t, i, 0.15, z=1.0)
                    out[k] = c; continue
            if joined < 1:
                a = crowd_pos(i) if k not in ("teen", "pdad") else Vector((-14.4, 4.4 if k == "teen" else 1.6))
                e = ease(joined)
                pp = a.lerp(p, e)
                z = 1.0 * (1 - clamp(joined * 3)) if k in ("teen", "pdad") else 0.0
                c.at(pp.x, pp.y, yaw_mix(90 if k not in ("teen", "pdad") else 120, yaw, clamp(joined * 1.6)), z=z)
                c.walk((t * 1.8 + i * 0.3) % 1.0, 0.8)
                c.face("grin")
                out[k] = c; continue
            if windmill_at is not None and windmill_at <= t < (freeze_at or 9e9):
                tl = windmill(c, t, windmill_at, 0.62, "R" if i % 2 else "L")
                c.at(p.x, p.y, yaw, tilt=(0, tl))
                c.face("shocked" if k != "toby" else "neutral")
            elif k == "dj" and t < (windmill_at or 9e9):
                dj_waddle_dance(t, p, yaw)
            else:
                rock = penguin(c, t, 1.0, 1.0 if not (freeze_at and t >= freeze_at) else 0.0, 2.6, seed, flap=0.3)
                if freeze_at and t >= freeze_at: rock = 0.0
                c.at(p.x, p.y, yaw, tilt=(0, rock))
                c.face(face or ("neutral" if k == "toby" else ("happy", "grin")[i % 2]))
            out[k] = c
        return out

    def dj_waddle_dance(t, p, yaw):
        """The Dancer's version: waddle, waddle, little hop, side shuffle (in the beat)."""
        c = dj.c
        b = (t - T_DJ) * 2.0
        k = int(b) % 4
        ph = b % 1.0
        if k < 2:
            rock = penguin(c, t, 1.0, 1.0, 2.0, 0.0, flap=1.0)
            c.at(p.x, p.y, yaw, tilt=(0, rock * 1.6))
        elif k == 2:
            h = 0.9 * math.sin(math.pi * ph)
            penguin(c, t, 0.6, 0.0, flap=1.0)
            c.pose(armL=(20, 70), armR=(20, 70), legL=20 * math.sin(math.pi * ph), legR=-10, bob=0.0, head=(0, -10, 0))
            c.at(p.x, p.y, yaw, z=h)
        else:
            s = math.sin(ph * 2 * math.pi)
            c.pose(armL=(40, 70 + 20 * s), armR=(90 + 50 * max(0, s), -10), legL=14 * s, legR=14 * s, twist=-18 * s, bob=0.12 * abs(s))
            c.at(p.x + 0.4 * s * math.cos(math.radians(yaw)), p.y + 0.4 * s * math.sin(math.radians(yaw)), yaw)
        c.face("grin" if int(b) % 2 else "happy")

    def wd1(S, t):                                        # 'I waddled.' medium tracking: Toby alone waddles, dead serious; Grandma behind
        setmood("morning", "sunrise", 0.45)
        line(t, members=("toby",))
        bus_crowd(t, look=toby.head_pos(), face="curious", sitting_jay=True)
        gma_stand(t, "happy", x=GB.x, y=GB.y, yaw=yaw_to(GB.x, GB.y, 3, 37))
        hp = toby.head_pos()
        _, yaw = slot(0, t); f = fwd(yaw); sd = Vector((-f.y, f.x, 0))
        C(S, hp + f * 6.4 - sd * 2.2 + Vector((0, 0, 0.4)) + f * 0.3 * (t - sp["waddle"][0]), hp - f * 1.6 + Vector((0, 0, -1.4)), 24)

    def wd2(S, t):                                        # 'Then the whole street did.' crane: the line forms one by one
        setmood("morning", "sunrise", 0.5)
        line(t, members=ORDER[:10])
        bus_crowd(t, skip=[k for k in ORDER if k in JOIN and t >= JOIN[k]], look=toby.head_pos(), face="grin", sitting_jay=False)
        gma_stand(t, "happy", x=GB.x, y=GB.y, yaw=yaw_to(GB.x, GB.y, 3, 37))
        cam(S, t, W("waddle", 2) - 0.1, sp["waddle"][1], Vector((11.0, 18.0, 9.5)), Vector((11.4, 19.0, 10.5)),
            Vector((-2.2, 33.0, 1.2)), Vector((-1.6, 34.0, 1.2)), lens=20)

    shot(sp["waddle"][0], wd1, "A", "'I waddled.': Toby penguin-waddles across the ice - tiny steps, arms out a little, dead serious; Grandma behind him, the bus-stop crowd watching", people=6)
    shot(W("waddle", 2) - 0.1, wd2, "A", "'Then the whole street did.': crane up and back - one by one they step off the curb and copy the waddle: Jay, the mailman (bag bouncing), the neighbor, townies with backpacks; a neat single-file PENGUIN LINE on the shiny street", people=10)

    # ================= THE DANCER (his only role)
    def dancer(S, t):
        setmood("morning", "sunrise", 0.58)
        line(t)
        p, _ = slot(10, t)
        cam(S, t, sp["dancer"][0], sp["dancer"][1], Vector((6.0, 24.0, 8.2)), Vector((5.6, 23.2, 8.0)),
            Vector((-8.4, 10.0, 1.8)), Vector((-8.6, 10.6, 1.8)), lens=22)

    shot(sp["dancer"][0], dancer, "A", "'The dancing guy made it a dance.': the Dancer (purple sweater, sunglasses) is LAST in the line and turns the waddle into a dance - waddle, waddle, little hop, side shuffle; on the porch behind, two holdouts (a teen and a dad) grin and step off to join the end doing his version", people=5)

    # ================= REFRAIN 5: the whole line windmills at once, nobody falls
    r5 = Y["refrain5"]

    def r5a(S, t):
        setmood("morning", "sunrise", 0.66)
        line(t, windmill_at=r5[0] - 0.05)
        cam(S, t, r5[0] - 0.05, r5[2], Vector((4.2, 12.0, 5.6)), Vector((4.0, 12.6, 5.6)), Vector((-5.0, 25.0, 2.6)), lens=22)

    def r5b(S, t):
        setmood("morning", "sunrise", 0.7)
        line(t, windmill_at=r5[0] - 0.05)
        cam(S, t, r5[2], r5[4], Vector((1.2, 24.0, 30.0)), Vector((1.0, 24.4, 31.0)), Vector((-1.6, 26.0, 0.0)), lens=24, roll=-20)

    def r5c(S, t):
        setmood("morning", "sunrise", 0.75)
        line(t, windmill_at=r5[0] - 0.05, freeze_at=r5[4] - 0.02)
        p, yaw = slot(0, t); p = p.to_3d(); f = fwd(yaw); sd = Vector((-f.y, f.x, 0))
        C(S, p + f * 6.0 - sd * 2.6 + Vector((0, 0, 4.4)) + f * 0.4 * (t - r5[4]), p - f * 2.5 + Vector((0, 0, 2.6)), 24)

    shot(sp["refrain5"][0], r5a, "A", "REFRAIN 5 (WHOA 1-2): side angle down the line - the whole penguin line slips at the same time in slow motion, a row of windmilling arms", people=10)
    shot(r5[2] - 0.02, r5b, "A", "REFRAIN 5 (WHOA 3-4): straight top-down - the line like a row of propellers, the Dancer spinning at the back", people=10)
    shot(r5[4] - 0.02, r5c, "A", "REFRAIN 5 (WHOA 5): EVERYBODY freezes upright together. Nobody falls. Toby at the front, deadpan, knees soft", people=6)

    # ================= LOOP: SUNRISE PAYOFF held through the tail, Toby insert, loop whip in the last 0.3 s
    t_whip = S.total - 0.3
    t_ins = W("loop", 6) - 0.1                           # 'I started it.'
    t_back = W("loop", 8) + 0.3

    def payoff(S, t):
        setmood("sunrise")
        D["sun_z"] = lerp(14.0, 34.0, clamp((t - sp["loop"][0]) / 4.7))
        line(t, path="P")
        gx, gy = 7.6, 22.0
        stand(gma, gx, gy, cheat(gx, gy, -2, 30, 10.0, 14.5, 0.8), "happy", t, 7, 0.05)
        sip = 0.5 + 0.5 * math.sin((t - 41.6) * 2.4) if t > 41.6 else 0.0
        hold_mug(gma, "R", 58, sip * 0.9, t)
        set_head(gma, 0, 6 + nod(t, W("loop", 2) + 0.1, 16, 0.5) - 8 * sip)
        cam(S, t, sp["loop"][0], t_whip, Vector((10.4, 13.8, 6.6)), Vector((9.8, 14.8, 6.4)),
            Vector((-1.0, 31.0, 2.4)), Vector((-1.4, 31.8, 2.6)), lens=22, k=0.4)
        M = S.camera.matrix_basis; f = M.to_3x3() @ Vector((0, 0, -1)); f.z = 0; f.normalize()
        D["sun_at"] = M.translation + f * 400 + Vector((0, 0, D["sun_z"] - 4.0)) + Vector((-f.y, f.x, 0)) * -40
        D["sun_az"] = math.degrees(math.atan2(f.x, f.y)) - 6

    def insert(S, t):
        setmood("sunrise"); D["sun_z"] = 26.0
        line(t, path="P")
        toby.face("smug")
        hp = toby.head_pos()
        _, yaw = slot(0, t, "P")
        f = fwd(yaw)
        C(S, hp + f * 5.4 + Vector((0.8, 0, -0.1)), hp + Vector((0, 0, -0.7)), 28)

    shot(sp["loop"][0], payoff, "A", "PAYOFF (sunrise wide, from Grandma's door): the sun breaks over the far rooftops, warm orange/pink on the glazed street; the penguin line waddles in single file across the shiny ice, Toby small but clear at the front, the Dancer and the porch holdouts at the back near the bus-stop sign; Grandma in the right foreground at her door with her cocoa NODS once", people=14)
    shot(t_ins, insert, "A", "'I started it.': quick insert - Toby's flat face, knees soft, the tiniest smirk", people=1, cu=True)
    shot(t_back, payoff, "A", "PAYOFF held through the word-less tail with the comment hook WHO FALLS FIRST IN YOUR HOUSE?; the line keeps waddling, Grandma sips", people=14)

    def whip(S, t):
        u = clamp((t - t_whip) / 0.3)
        frame0(S, 0.0)
        k = 1.0 - eout(u)
        M = S.camera.matrix_basis
        p = M.translation.copy(); f = M.to_3x3() @ Vector((0, 0, -1))
        C(S, p + Vector((-5.0 * k, 0.0, 1.0 * k)), p + f * 5 + Vector((-8.0 * k, 0, 0)), 24, 25 * k, 0.0, t)

    shot(t_whip, whip, "A", "loop whip into frame 0 (last 0.3 s)", "whip", people=5)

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
    D.update(lights={}, sky=None, mood=("dawn", "dawn", 0.0), daynight=[])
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
    build_street(); build_porch_house(); build_neighbor(); build_jay_house(); build_busstop(); build_kitchen()
    build_cast(); build_props()
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    bloom()
    D["shots"] = make_shots(S)
    print(f"[penguin-walk] objects: {len(bpy.data.objects)}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}  shots: {len(D['shots'])}", flush=True)


def frame(S, t):
    reset(S, t)
    fn = D["shots"][0][1]
    for t0, f, *_ in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    apply_mood(t)
    apply_key()
