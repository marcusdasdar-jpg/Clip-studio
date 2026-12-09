"""Shooting star (TOBY'S CRAZY WORLD, YEET) – 3D scenes (Agent 2, Animator). Shot list + statistics: ANIMATOR.md.

Camera direction (same as #12/#10): few places, revisited; long shots (median 1.4-2.6 s outside the refrains) with slow camera
travel; player-camera look (wide lens 20-28 mm, a bit above head height); 2+ people in many shots; close-ups only for the
punchlines (the hat, Grandma's fist, the star).  Refrain YEET = ONE THROW per YEET.

World (studs, +z up, flat ground z 0; 1 stud ~ 1 foot):
  A  HIGH THROW STREET (x ~ 0): a snowy street running along +y. A red spray-chalk THROW LINE across it at y 0. The town's
     WATER TOWER stands in the little park at the end of the street (TW, tank z 20.5..28) = the landmark in most wides.
     Houses both sides (fronts at x = +-13), lamp posts + string lights + a wordless banner (snowball + star doodle),
     Grandma's bench (left sidewalk, beyond the line), the cocoa table (right), the RECORD BOARD + measuring tape (left of
     the line), the plain blue MAILBOX (right curb). Toby's house is on the left (front porch = the mailman shot).
  B  TOBY'S BACKYARD + KITCHEN (x ~ 600): the back of the same house: kitchen window (open sash), porch light, garage with
     the painted target + tally marks, fence, trampoline, the snowball pyramid; the kitchen inside (Dad + coffee mug).
TWO PLACES: A (incl. the sky above it) · B.
SKY: world shader with a 3-stop gradient (dusk orange/violet/blue -> deep night blue) + procedural STARS (Voronoi), never black.
SYSTEMS (all in this file): throws (one ballistic snowball per throw, wind-up/whip arm poses, squeezed-fist crumbs), puffs,
  Streak (glowing tapered tail + head + sparkles: small shooting stars and THE star), HeroHand (articulated hand for the
  fist / open-palm close-ups), clouds, snowfall (blox.SnowFX).
No state carries over between frames: reset() puts everything back; every shot derives its pose from t (--dry part starts pass).
"""
from blox import *
from cast import Toby, Jay, Townie
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion

D = {}
GREEN, GREEN_D, MUSTARD, SKIN = "#2F7A47", "#24613A", "#E0A526", "#F5CDA6"
SNOW = "#D9E2EF"
BX = 600.0                                   # place B (backyard + kitchen)
TW = Vector((3.0, 52.0))                     # water tower base centre
TANK_Z0, TANK_Z1, TANK_R = 20.5, 28.0, 5.0
TANK_C = Vector((TW.x, TW.y, (TANK_Z0 + TANK_Z1) / 2))
MARK1 = Vector((TW.x - 1.6, TW.y - TANK_R + 0.25, 25.6))      # Jay's old splat on the tank (front side)
MARK2 = Vector((TW.x + 1.5, TW.y - TANK_R + 0.25, 24.6))      # Jay's new one (shooting star night)
BENCH = Vector((-5.4, 15.0)); BENCH_YAW = 143.0              # Grandma's bench (left sidewalk, faces the street / line)
TABLE = Vector((9.6, -6.4))                                  # cocoa table (right sidewalk)
BOARD = Vector((-8.0, 1.2))                                  # record board
MAILBOX = Vector((7.4, 2.2))
TOBY_L = Vector((-1.0, -0.9))                                # Toby at the line
JAY_L = Vector((-6.2, -0.8))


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
    """Wall along x at y from z0 to z0+h. holes = [(hx0, hx1, hz0, hz1)]."""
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


def star_shape(r=1.0, k=0.42, n=5, th=0.1, m="#FFD34A", name="star"):
    pts = []
    for i in range(2 * n):
        a = math.pi / 2 + i * math.pi / n
        rr = r if i % 2 == 0 else r * k
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    P = []
    for i in range(2 * n):            # convex triangles centre -> edge
        P.append([(0, 0), pts[i], pts[(i + 1) % (2 * n)]])
    verts, faces = [], []
    for tri in P:
        b = len(verts)
        verts += [(x, -th / 2, z) for x, z in tri] + [(x, th / 2, z) for x, z in tri]
        faces += [(b, b + 1, b + 2), (b + 5, b + 4, b + 3), (b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2), (b + 2, b + 5, b + 3, b)]
    return mesh_obj(verts, faces, m, name)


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
        gl.inputs["Strength"].default_value = 0.45
        gl.inputs["Size"].default_value = 0.55
        L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], out.inputs[0])
        sc.render.use_compositing = True
    except Exception as e:
        print("[shooting-star] no bloom:", e)


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy)); return l


# =============================================================================== sky: gradient + procedural stars
def world_sky():
    W = bpy.context.scene.world; nt = W.node_tree; N = nt.nodes; L = nt.links
    bg = N["Background"]; out = N["World Output"]
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sp.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.03; mr.inputs["From Max"].default_value = 0.85
    L.new(sp.outputs["Z"], mr.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB"); L.new(mr.outputs["Result"], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position = 0.0; els[1].position = 1.0
    lo_e, top_e = els[0], els[1]
    mid = els.new(0.3)
    sky = N.new("ShaderNodeBackground"); L.new(ramp.outputs["Color"], sky.inputs["Color"])
    # stars: one candidate per Voronoi cell, ~40 % kept, random size + brightness, faded out near the horizon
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
    lp = N.new("ShaderNodeLightPath"); ms = N.new("ShaderNodeMixShader")
    L.new(lp.outputs["Is Camera Ray"], ms.inputs[0]); L.new(bg.outputs[0], ms.inputs[1]); L.new(add.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs["Surface"])
    D["sky"] = (ramp, sky.inputs["Strength"]); D["staramt"] = amt.outputs[0]


# =============================================================================== camera
ROOMS = {"KIT": ((BX - 9.6, BX + 3.6), (0.6, 11.4), (0.6, 9.4))}


def C(S, p, g, lens=24, roll=0.0, shake=0.0, t=0.0):
    p = Vector(p)
    r = ROOMS.get(D.get("room"))
    if r:
        p.x = clamp(p.x, *r[0]); p.y = clamp(p.y, *r[1]); p.z = clamp(p.z, *r[2])
    S.cam(p, Vector(g), lens, roll=roll, shake=shake, t=t)
    D["tgt"] = Vector(g)


def cam(S, t, t0, t1, p0, p1, g0, g1=None, lens=24, lens1=None, shake=0.0, roll=0.0, roll1=None, k=0.5):
    """Camera move p0 -> p1 (target g0 -> g1) between t0 and t1. k = share of linear motion."""
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = k * u + (1 - k) * ease(u)
    p = Vector(p0).lerp(Vector(p1), u); g = Vector(g0).lerp(Vector(g0 if g1 is None else g1), u)
    C(S, p, g, lerp(lens, lens1 or lens, u), lerp(roll, roll if roll1 is None else roll1, u), shake, t)


def yaw_to(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))


def yaw_mix(a, b, w):
    d = (b - a + 180.0) % 360.0 - 180.0
    return a + d * w


def cheat(x, y, tx, ty, cx, cy, w=0.38):
    """Face (tx, ty) but turned w of the way toward the camera at (cx, cy)."""
    return yaw_mix(yaw_to(x, y, tx, ty), yaw_to(x, y, cx, cy), w)


def cam_axes(S):
    M = S.camera.matrix_basis.to_3x3()
    return M @ Vector((1, 0, 0)), M @ Vector((0, 1, 0)), M @ Vector((0, 0, -1))


def camxy(S):
    p = S.camera.matrix_basis.translation
    return p.x, p.y


def hand_c(c, side, along=1.68):
    sh = c.shR if side == "R" else c.shL
    return c._chain(c.root, c.hip, sh) @ Vector((0, 0, -along))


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


def nod(t, t0, a=14, dur=0.45):
    return a * math.sin(math.pi * clamp((t - t0) / dur)) if t >= t0 else 0.0


def face_cam(o, S, p, spin=0.0):
    d = S.camera.matrix_basis.translation - Vector(p)
    if d.length < 1e-4: return
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), spin)


def head_to(c, P, w=1.0, lim=95, pitch_lim=(-60, 45)):
    """Head yaw/pitch (deg) that make figure c look at world point P (w = share)."""
    hp = c.head_pos()
    d = Vector(P) - hp
    yaw_r = c.root.rotation_euler.z if c.root.rotation_mode == 'XYZ' else 0.0
    yaw_w = math.atan2(d.x, -d.y)
    hy = (math.degrees(yaw_w - yaw_r) + 180) % 360 - 180
    hp_ = -math.degrees(math.atan2(d.z, Vector((d.x, d.y)).length))
    return (clamp(hy * w, -lim, lim), clamp(hp_ * w, *pitch_lim), 0)


# =============================================================================== MOODS + key light
MOODS = {
    #            sky low     sky mid     sky top    stars  fill col  fill  sun (energy, col, elev, azim)        groups                                  key  key col    exposure
    "dusk":    ("#F49A58", "#9A6CC0", "#22358A", 0.35, "#5566B0", 0.55, (2.6, "#FF9F63", 7, 175), {"street": 0.8, "win": 1.0, "tower": 0.4}, 55, "#FFE2C8", 0.55),
    "morning": ("#FFD2A6", "#7FB2EC", "#2258C4", 0.0, "#8FAEE0", 0.45, (4.6, "#FFDDB0", 22, -60), {"win": 0.25}, 30, "#FFF0DE", -0.15),
    "night":   ("#3A4FA8", "#1E3280", "#0B1648", 1.0, "#3346A0", 0.45, (0.9, "#9DB4FF", 35, 160), {"street": 1.0, "win": 1.0, "tower": 1.0}, 75, "#FFE6CC", 0.75),
    "yarddusk": ("#F49A58", "#9A6CC0", "#22358A", 0.35, "#5566B0", 0.55, (0.35, "#FFA0C0", 9, 30), {"yard": 0.4, "win": 1.0}, 60, "#FFE2C8", 0.55),
    "yardnight": ("#3A4FA8", "#1E3280", "#0B1648", 1.0, "#3346A0", 0.45, (0.9, "#9DB4FF", 35, 20), {"yard": 1.0, "win": 1.0}, 80, "#FFE6CC", 0.75),
    "kitchen": ("#3A4FA8", "#1E3280", "#0B1648", 1.0, "#E8DCC8", 0.5, (0.5, "#9DB4FF", 35, 20), {"yard": 1.0, "kit": 1.0, "win": 1.0}, 110, "#FFF0DE", 0.45),
}


def setmood(k): D["mood"] = k


def apply_mood(t):
    low, mid, top, stars, fill, fs, sun, groups, kp, kc, ex = MOODS[D["mood"]]
    ramp, sstr = D["sky"]
    els = sorted(ramp.color_ramp.elements, key=lambda e: e.position)
    els[0].color = (*srgb(low), 1); els[1].color = (*srgb(mid), 1); els[2].color = (*srgb(top), 1)
    sstr.default_value = 1.0
    D["staramt"].default_value = stars * D.get("star_mul", 1.0)
    D["bg"].inputs[0].default_value = (*srgb(fill), 1); D["bg"].inputs[1].default_value = fs
    en, col, elev, az = sun
    s = D["sun"]; s.data.energy = en; s.data.color = srgb(col)
    # sun direction: light travels FROM azimuth az (deg, 0 = +y, 90 = +x) at elevation elev
    a, e = math.radians(az), math.radians(elev)
    frm = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    s.rotation_euler = (-frm).to_track_quat('-Z', 'Y').to_euler()
    for k, lst in D["lights"].items():
        g = groups.get(k, 0.0)
        for (l, en0) in lst:
            l.data.energy = en0 * g
    D["keyp"] = D.get("keyp_override") or kp
    D["key"].data.color = srgb(kc)
    bpy.context.scene.view_settings.exposure = ex + D.get("ex_add", 0.0)
    night = D["mood"] in ("night", "yardnight", "kitchen")
    for m, (dcol, de, ncol, ne) in D["daynight"]:
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Strength"].default_value = ne if night else (de if D["mood"] != "morning" else de * 0.3)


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


# =============================================================================== SET A: High Throw street + water tower
WIN = "#FFC266"


def winmat():
    m = mat(WIN, 0.3, emit=2.2)
    if not any(x[0] is m for x in D["daynight"]):
        D["daynight"].append((m, (WIN, 0.9, WIN, 2.4)))
    return m


def lamp_post(x, y, name, h=8.6):
    P = [cyl(0.18, h, (x, y, h / 2), "#2E3442", 10, 0.02), cyl(0.38, 0.5, (x, y, 0.25), "#2E3442", 12, 0.03),
         box((0.9, 0.9, 0.18), (x, y, h + 0.15), "#2E3442", 0.04)]
    join(P, name)
    m = mat("#FFE2A8", 0.3, emit=5.0)
    D["daynight"].append((m, ("#FFE2A8", 0.6, "#FFE2A8", 6.0)))
    box((0.7, 0.7, 0.8), (x, y, h - 0.35), m, 0.06, name=name + "_lamp")
    return Vector((x, y, h - 0.4))


def pine(x, y, s, P):
    P.append(cyl(0.45 * s, 2.0 * s, (x, y, 1.0 * s), "#5A3A22", 8, 0.0))
    for r, zz in ((2.8, 3.0), (2.1, 5.0), (1.3, 6.8)):
        P.append(cone(r * s, 0.0, 2.6 * s, (x, y, zz * s), "#2E5A3F", 10))
        P.append(cone(r * s * 0.8, 0.0, 1.0 * s, (x, y, (zz + 0.8) * s), SNOW, 10))


def build_tower():
    x, y = TW
    P = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            p0 = Vector((x + sx * 4.6, y + sy * 4.6, 0)); p1 = Vector((x + sx * 3.4, y + sy * 3.4, TANK_Z0 + 0.4))
            o = cyl(0.32, 1, (0, 0, 0), "#5E6A80", 10, 0.0); place_between(o, p0, p1); P.append(bake(o))
    for z in (6.5, 13.5):                    # ring braces
        k = z / (TANK_Z0 + 0.4); r = lerp(4.6, 3.4, k)
        for (ax, ay, bx_, by) in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            o = cyl(0.14, 1, (0, 0, 0), "#5E6A80", 6, 0.0)
            place_between(o, (x + ax * r, y + ay * r, z), (x + bx_ * r, y + by * r, z)); P.append(bake(o))
    P.append(cyl(0.7, TANK_Z0, (x, y, TANK_Z0 / 2), "#5E6A80", 12, 0.0))       # riser pipe
    join(P, "tower_legs")
    tank = mat("#9CC3E0", 0.45)
    join([cyl(TANK_R, TANK_Z1 - TANK_Z0, (x, y, (TANK_Z0 + TANK_Z1) / 2), tank, 48, 0.25),
          cone(TANK_R + 0.3, 0.4, 3.6, (x, y, TANK_Z1 + 1.8), "#E6EEF6", 48),
          ball(0.55, (x, y, TANK_Z1 + 3.7), "#E6EEF6"),
          cyl(TANK_R + 0.1, 0.5, (x, y, TANK_Z0 + 1.2), "#7FA9CC", 48, 0.05)], "tower_tank")
    torus(TANK_R + 0.9, 0.09, (x, y, TANK_Z0 + 0.55), "#5E6A80", seg=48, mseg=6, name="tower_rail")
    cyl(TANK_R + 1.0, 0.18, (x, y, TANK_Z0 + 0.05), "#5E6A80", 48, 0.02, name="tower_walk")
    # snow cap on the roof
    cone(TANK_R + 0.32, 1.8, 1.0, (x, y, TANK_Z1 + 0.75), SNOW, 48, name="tower_snowcap")
    # splat marks (Jay's): flattened clusters on the tank front (normal -y)
    for k, M in (("mark1", MARK1), ("mark2", MARK2)):
        rs = random.Random(len(k))
        Q = [ball(0.75, (0, 0, 0), "#F4F8FF", sy=0.25)]
        for i in range(7):
            a = i * 0.9 + rs.uniform(0, 0.4); r = rs.uniform(0.6, 1.1)
            Q.append(ball(rs.uniform(0.18, 0.32), (math.cos(a) * r, 0, math.sin(a) * r), "#F4F8FF", sy=0.3))
        o = joinb(Q, k)
        ang = math.atan2(M.x - TW.x, -(M.y - TW.y))
        o.rotation_euler = (0, 0, ang); o.location = M
        D[k] = o
    # floodlight on the tank at night (from the park, below)
    addlight("tower", area_light((x - 2, y - 16, 4), (x, y, 24), 2600, 6, "#FFE6C0"))


def house_a(x, y, yaw, w, wall, door, name):
    p = house_lite((x, y, 0), w, 7.0, wall, "#EEF3FA", door, yaw, win=WIN, win_emit=2.2, name=name)
    return p


def build_street():
    snow = mat(SNOW, 0.6); D["snowm"] = snow
    bx(-260, 900, -260, 320, -0.2, 0.0, snow, name="ground")
    bx(-6, 6, -120, 40, 0.0, 0.04, mat("#A9B4C6", 0.65), name="road")
    T = [bx(-4.2, -3.5, -120, 40, 0.04, 0.06, "#97A2B6"), bx(3.5, 4.2, -120, 40, 0.04, 0.06, "#97A2B6")]
    join(T, "tracks")
    bx(-9.5, -6, -120, 40, 0.0, 0.08, mat("#C9D2E0", 0.6), name="sidewalkL")
    bx(6, 9.5, -120, 40, 0.0, 0.08, mat("#C9D2E0", 0.6), name="sidewalkR")
    # the THROW LINE: red spray chalk across the street (+ two little cones)
    bx(-9.4, 9.4, -0.18, 0.18, 0.08, 0.12, mat("#E2333B", 0.5), name="throwline")
    for sx in (-9.8, 9.8):
        cone(0.45, 0.05, 1.1, (sx, 0, 0.55), "#FF7A1A", 16, name="linecone")
    # houses: left (face +x), right (face -x), far end behind the spectators
    cols = ["#6FA8DC", "#E8836E", "#86C46E", "#F2BE45", "#A98BDE", "#F07FA0", "#8FCB7A", "#E8A15A", "#6F9BE0", "#F2CF86"]
    for i, y in enumerate((-44, -30, 12, 26)):
        house_a(-17.5, y, 90, 10, cols[i], "#5A3A2A", f"houseL{i}")
    for i, y in enumerate((-44, -30, -16, -2, 12, 26)):
        house_a(17.5, y, -90, 10, cols[(i + 4) % 10], "#3A2A5A", f"houseR{i}")
    for i, x in enumerate((-22, -9, 9, 22)):
        house_a(x, -62, 180, 11, cols[(i + 6) % 10], "#5A3A2A", f"houseE{i}")
    # Toby's house (left, y -16) with a front porch (mailman shot)
    house_a(-17.5, -16, 90, 11, "#F2CF86", "#A8323A", "houseToby")
    join([bx(-13.4, -10.6, -19.5, -12.5, 0.0, 0.9, "#B9A58A", 0.03), bx(-10.6, -9.6, -17.0, -15.0, 0.0, 0.45, "#B9A58A", 0.03),
          bx(-10.75, -10.55, -19.5, -12.5, 0.9, 3.6, "#FFFFFF", 0.02)], "toby_porch")
    torus(0.55, 0.16, (-12.9, -16, 4.6), "#2F6B3A", rot=(math.pi / 2, 0, math.pi / 2), seg=16, mseg=6, name="wreathT")
    # far skyline behind the park + park pines
    for i, x in enumerate((-40, -26, 30, 44)):
        house_a(x, 78, 0, 11, cols[(i + 2) % 10], "#5A3A2A", f"houseF{i}")
    Q = []
    for (x, y, s) in ((-14, 44, 1.3), (19, 42, 1.2), (-9, 62, 1.5), (15, 63, 1.4), (-24, 56, 1.2), (27, 56, 1.3),
                      (-30, 36, 1.1), (32, 34, 1.0), (-15, -24, 0.9), (16, -23, 0.9), (0, 70, 1.6), (-34, 70, 1.4), (36, 72, 1.3),
                      (-15, 5.5, 0.85), (15.5, 5.0, 0.85)):
        pine(x, y, s, Q)
    join(Q, "pines")
    # snowbanks along the curbs (soft heaps)
    rs = random.Random(5); P = []
    for sx in (-6.35, 6.35):
        for k in range(16):
            y = -40 + k * 5 + rs.uniform(-1, 1)
            if abs(y) < 3.5: continue
            P.append(ball(rs.uniform(0.9, 1.4), (sx + rs.uniform(-0.2, 0.2), y, 0.1), SNOW, sx=1.0, sy=1.6, sz=0.55))
    join(P, "snowbanks")
    # lamp posts + string lights zigzag across the street + the banner (no words: snowball + star doodle)
    posts = [lamp_post(sx, y, f"post{i}{j}", 13.0 if y > 10 else 8.6) for i, sx in enumerate((-7.6, 7.6)) for j, y in enumerate((-10.0, 4.0, 20.0))]
    D["posts"] = posts
    light_strand((-7.6, -10.0, 8.0), (7.6, -7.5, 8.0), n=16, sag=1.4, r=0.15, emit=3.2, name="strandA")
    light_strand((-7.6, 20.0, 12.4), (7.6, 20.0, 12.4), n=16, sag=1.0, r=0.17, emit=3.2, name="strandB")
    for sx in (-7.6, 7.6):
        light_strand((sx, -10.0, 8.0), (sx, 4.0, 8.0), n=12, sag=0.7, r=0.14, emit=3.0, name="strandS")
        light_strand((sx, 4.0, 8.0), (sx, 20.0, 12.4), n=12, sag=0.7, r=0.14, emit=3.0, name="strandS")
    ban = mat("#F6EAD2", 0.7)
    by_ = 20.0; bz = 10.8
    P = [bx(-4.6, 4.6, by_ - 0.06, by_ + 0.06, bz - 1.2, bz + 1.2, ban), cyl(0.03, 15.2, (0, by_, bz + 1.2), "#333333", 6, 0.0, rot=(0, math.pi / 2, 0))]
    P.append(cyl(0.85, 0.06, (-1.8, by_ - 0.1, bz), "#FFFFFF", 24, 0.0, rot=(math.pi / 2, 0, 0)))
    P.append(torus(0.85, 0.08, (-1.8, by_ - 0.13, bz), "#3B6FB6", rot=(math.pi / 2, 0, 0), seg=24, mseg=6))
    for k in range(3):
        P.append(box((0.7, 0.04, 0.09), (-0.25 + k * 0.05, by_ - 0.12, bz + 0.35 - k * 0.35), "#3B6FB6", 0.0, rot=(0, 0.3, 0)))
    s_ = star_shape(1.0, 0.42, 5, 0.06, "#F2B62A", "banner_star"); s_.location = (1.8, by_ - 0.12, bz)
    P.append(bake(s_))
    join(P, "banner")
    addlight("street", point_light((-5.5, -6.0, 9.0), "#FFC98A", 650, 1.5))
    addlight("street", point_light((5.5, 0.5, 9.0), "#FFC98A", 650, 1.5))
    addlight("street", point_light((-6.5, 5.0, 8.0), "#FFC98A", 420, 1.5))
    addlight("street", point_light((6.0, -12.0, 9.0), "#FFC98A", 500, 1.5))
    # window glow on the street from the houses
    for (x, y) in ((-12.0, -16.0), (12.0, -2.0), (-12.0, 12.0), (12.0, -30.0)):
        addlight("win", point_light((x, y, 4.0), "#FFB566", 220, 2.0))
    winmat()


def build_props_a():
    # Grandma's bench (left sidewalk, beyond the line)
    P = [box((6.4, 1.3, 0.25), (0, 0, 1.45), "#8A5A34", 0.04), box((6.4, 0.25, 1.4), (0, 0.62, 2.35), "#8A5A34", 0.04, rot=(-0.12, 0, 0))]
    for sx in (-2.9, 2.9):
        P += [box((0.25, 1.2, 1.4), (sx, 0, 0.7), "#2E3442", 0.03), box((0.25, 0.25, 2.4), (sx, 0.6, 1.9), "#2E3442", 0.03)]
    P += [box((0.4, 1.3, 0.14), (sx, 0, 1.63), SNOW, 0.05) for sx in (-3.0, 3.0)]     # a little snow left on the seat ends
    o = joinb(P, "bench_mesh")
    pv = empty((0, 0, 0), name="bench"); o.parent = pv
    pv.location = (BENCH.x, BENCH.y, 0); pv.rotation_euler = (0, 0, math.radians(BENCH_YAW))
    D["bench"] = pv
    D["seat_z"] = 1.58
    # cocoa table (right): table + big pot + paper cups
    P = [box((4.0, 2.0, 0.2), (0, 0, 2.6), "#C8372D", 0.04), box((4.1, 2.1, 0.06), (0, 0, 2.72), "#FFFFFF", 0.02)]
    for sx in (-1.7, 1.7):
        for sy in (-0.7, 0.7):
            P.append(box((0.2, 0.2, 2.6), (sx, sy, 1.3), "#4A4A4A", 0.02))
    P += [cyl(0.7, 1.0, (-1.0, 0.2, 3.25), "#C9CDD3", 24, 0.05), cyl(0.72, 0.1, (-1.0, 0.2, 3.8), "#9AA0A8", 24, 0.02)]
    o = joinb(P, "ctable")
    o.location = (TABLE.x, TABLE.y, 0); o.rotation_euler = (0, 0, math.radians(90))
    D["cups"] = []
    for i in range(5):
        c = cyl(0.25, 0.55, (0, 0, 0.275), ("#FFFFFF", "#E8463A", "#FFFFFF", "#3B82F6", "#FFFFFF")[i], 14, 0.02, name=f"cup{i}")
        bake(c); c.rotation_mode = 'XYZ'
        D["cups"].append((c, Vector((TABLE.x + 0.2 - (i % 2) * 0.6, TABLE.y - 0.4 + i * 0.45, 2.75))))
    # RECORD BOARD: wood board on two posts, two snowball icons + a tiny tower drawing + a ground line
    P = [box((3.0, 0.2, 3.6), (0, 0, 3.4), "#B98A55", 0.06)]
    for sx in (-1.2, 1.2):
        P.append(box((0.25, 0.25, 5.0), (sx, 0.15, 2.5), "#7A5232", 0.03))
    P.append(box((2.6, 0.06, 0.08), (0, -0.12, 2.35), "#3A2A1E", 0.0))                           # ground line
    for k in range(4):                                                                         # grass ticks under it (dirt)
        P.append(box((0.5, 0.05, 0.05), (-0.9 + k * 0.6, -0.12, 2.15), "#7A5232", 0.0))
    tw_ = [box((0.5, 0.05, 0.36), (0.75, -0.13, 4.75), "#5E6A80", 0.02), box((0.06, 0.05, 0.6), (0.6, -0.13, 4.27), "#5E6A80", 0.0),
           box((0.06, 0.05, 0.6), (0.9, -0.13, 4.27), "#5E6A80", 0.0), cone(0.32, 0.0, 0.2, (0.75, -0.13, 5.03), "#5E6A80", 4, rot=(math.pi / 2, 0, 0))]
    P += tw_
    P.append(cyl(0.22, 0.06, (0.1, -0.13, 4.8), "#FFFFFF", 16, 0.0, rot=(math.pi / 2, 0, 0)))    # Jay's snowball (top)
    P.append(box((0.3, 0.05, 0.06), (-0.35, -0.13, 4.8), "#D8262A", 0.0))                          # little red tick: J
    P.append(cyl(0.22, 0.06, (-0.6, -0.13, 1.75), "#FFFFFF", 16, 0.0, rot=(math.pi / 2, 0, 0)))   # Toby's snowball (below the ground!)
    P.append(box((0.3, 0.05, 0.06), (-0.1, -0.13, 1.75), MUSTARD, 0.0))
    o = joinb(P, "rboard")
    o.location = (BOARD.x, BOARD.y, 0); o.rotation_euler = (0, 0, math.radians(30))
    D["board"] = o
    # plain blue MAILBOX (no logo) with a flap on a pivot
    P = [box((1.5, 1.9, 1.6), (0, 0, 3.0), "#2C5BB8", 0.1), cyl(0.95, 1.9, (0, 0, 3.8), "#2C5BB8", 24, 0.05, rot=(math.pi / 2, 0, 0))]
    for sx in (-0.6, 0.6):
        for sy in (-0.75, 0.75):
            P.append(box((0.2, 0.2, 2.2), (sx, sy, 1.1), "#22448A", 0.03))
    P.append(box((1.3, 0.05, 0.35), (0, -0.97, 3.2), "#1E3A78", 0.0))
    o = joinb(P, "mailbox")
    o.location = (MAILBOX.x, MAILBOX.y, 0); o.rotation_euler = (0, 0, math.radians(-90))
    fp = empty((MAILBOX.x - 0.98, MAILBOX.y, 4.25), name="mb_flap"); fp.rotation_mode = 'XYZ'
    fp.rotation_euler = (0, 0, math.radians(-90))
    box((1.2, 0.08, 0.6), (0, -0.04, -0.3), "#3A6AD0", 0.03, parent=fp)
    D["flap"] = fp


# =============================================================================== SET B: Toby's backyard + kitchen (x ~ 600)
def build_yard():
    X = BX
    WALL = "#F2CF86"
    # house back wall (y 0, faces -y) with the open kitchen window + back door; kitchen inside (y 0..12)
    hw = [(X - 6.0, X + 0.0, 3.2, 7.6), (X + 2.0, X + 4.6, 0.9, 7.2)]
    wall_x(0.0, X - 12.0, X + 12.0, 0.0, 9.0, hw, WALL, "wall_back")
    gable(X, 6.0, 25.0, 13.0, 9.0, 4.5, "#B8463A", "yard_roof")
    bx(X - 12.5, X + 12.5, -0.3, 0.0, 8.8, 9.2, "#FFFFFF", name="eave")
    # window: frame + raised lower sash (open), sill with snow
    T = [bx(X - 6.3, X - 6.0, -0.35, 0.1, 3.0, 7.8, "#FFFFFF"), bx(X + 0.0, X + 0.3, -0.35, 0.1, 3.0, 7.8, "#FFFFFF"),
         bx(X - 6.3, X + 0.3, -0.35, 0.1, 7.6, 7.9, "#FFFFFF"), bx(X - 6.5, X + 0.5, -0.6, 0.1, 2.9, 3.2, "#FFFFFF"),
         bx(X - 6.0, X + 0.0, -0.05, 0.05, 5.5, 5.75, "#FFFFFF"),            # raised sash rail
         bx(X - 6.0, X - 5.85, -0.05, 0.05, 5.5, 7.6, "#FFFFFF"), bx(X - 0.15, X + 0.0, -0.05, 0.05, 5.5, 7.6, "#FFFFFF"),
         bx(X - 3.08, X - 2.92, -0.05, 0.05, 5.5, 7.6, "#FFFFFF")]
    join(T, "kwin_frame")
    gl = mat("#CFE3F5", 0.05, alpha=0.18)
    bx(X - 5.9, X - 0.1, -0.02, 0.02, 5.6, 7.55, gl, name="kwin_glass")
    bx(X - 6.4, X + 0.4, -0.65, -0.3, 3.2, 3.42, SNOW, 0.05, name="sill_snow")
    # back door (closed) + porch deck + porch light + rail with drying mittens
    bx(X + 2.0, X + 4.6, -0.12, 0.05, 0.9, 7.2, "#7A3A2A", 0.04, name="backdoor")
    join([bx(X + 1.0, X + 9.0, -3.4, 0.0, 0.0, 0.9, "#B9A58A", 0.03), bx(X + 8.8, X + 9.0, -3.4, 0.0, 0.9, 3.2, "#FFFFFF", 0.02),
          bx(X + 1.0, X + 9.0, -3.4, -3.2, 3.0, 3.2, "#FFFFFF", 0.02), bx(X + 1.0, X + 1.2, -3.4, -3.2, 0.9, 3.2, "#FFFFFF", 0.02),
          bx(X + 4.6, X + 5.8, -4.6, -3.4, 0.0, 0.45, "#B9A58A", 0.03)], "porch_b")
    pm = mat("#FFE2A8", 0.3, emit=5.0); D["daynight"].append((pm, ("#FFE2A8", 0.4, "#FFE2A8", 7.0)))
    join([box((0.6, 0.4, 0.8), (X + 6.2, -0.25, 6.6), pm, 0.08), box((0.8, 0.3, 0.2), (X + 6.2, -0.2, 7.1), "#2E3442", 0.03)], "porchlight")
    addlight("yard", point_light((X + 6.2, -1.2, 6.4), "#FFC98A", 900, 0.6))
    for i in range(6):                                                                   # wet mittens drying on the rail
        col = ("#D8262A", "#2F7A47", "#3B82F6", "#E0A526", "#D8262A", "#8E5CF2")[i]
        m = box((0.55, 0.3, 0.75), (X + 1.8 + i * 1.1, -3.3, 2.75), col, 0.12, rot=(0, 0.2 * ((i % 2) * 2 - 1), 0), name="mitten")
        ball(0.08, (X + 1.8 + i * 1.1, -3.4, 2.25), "#BFDDF7", name="drip")
    # TALLY chart (white chalk on the garage front) + garage with the painted target on its door
    G0 = X + 12.0
    join([bx(G0, G0 + 14, -2.0, 10.0, 0.0, 8.0, "#C96A50", 0.05), bx(G0 - 0.4, G0 + 14.4, -2.4, 10.4, 8.0, 8.6, "#EEF3FA", 0.05)], "garage")
    bx(G0 + 1.0, G0 + 8.0, -2.12, -2.0, 0.0, 6.0, "#E8E2D6", 0.03, name="gdoor")
    for r, col in ((2.4, "#D8262A"), (1.75, "#FFFFFF"), (1.1, "#D8262A"), (0.45, "#FFFFFF")):
        cyl(r, 0.05, (G0 + 4.5, -2.15 - 0.01 * r, 3.3), col, 32, 0.0, rot=(math.pi / 2, 0, 0), name="target")
    chalk = mat("#F4F4F0", 0.6, emit=0.15)
    P = []
    for k in range(30):
        col_, row = k % 6, k // 6
        x0 = G0 + 8.6 + col_ * 0.85; z0 = 1.2 + row * 1.25
        for j in range(4):
            P.append(box((0.07, 0.04, 0.9), (x0 + j * 0.14, -2.06, z0 + 0.45), chalk, 0.0))
        P.append(box((0.75, 0.04, 0.07), (x0 + 0.22, -2.07, z0 + 0.45), chalk, 0.0, rot=(0, -0.9, 0)))
    join(P, "tally")
    # fence (back of the yard, y -20) + trampoline + the snowball pyramid
    P = []
    for k in range(27):
        x = X - 24 + k * 2.0
        P.append(box((1.6, 0.3, 4.4), (x, -20.0, 2.2), "#B98A55", 0.05))
        P.append(box((1.6, 0.32, 0.25), (x, -20.0, 4.45), SNOW, 0.05))
    P += [box((54, 0.3, 0.35), (X + 2, -19.8, 1.4), "#8A6236", 0.03), box((54, 0.3, 0.35), (X + 2, -19.8, 3.3), "#8A6236", 0.03)]
    join(P, "fence")
    TR = Vector((X - 9.0, -9.5)); D["tramp"] = TR
    P = [torus(3.4, 0.22, (TR.x, TR.y, 2.2), "#2E6FD0", seg=40, mseg=8), cyl(3.25, 0.08, (TR.x, TR.y, 2.15), "#222630", 40, 0.0)]
    for a in range(6):
        aa = a * math.pi / 3
        P.append(cyl(0.12, 2.2, (TR.x + 3.3 * math.cos(aa), TR.y + 3.3 * math.sin(aa), 1.1), "#9AA0A8", 8, 0.0))
    join(P, "trampoline")
    PY = Vector((X - 1.5, -6.5)); D["pyr"] = PY
    P = []
    for lvl, n in enumerate((4, 3, 2, 1)):
        for i in range(n):
            for j in range(n):
                P.append(ball(0.42, (PY.x + (i - (n - 1) / 2) * 0.82, PY.y + (j - (n - 1) / 2) * 0.82, 0.4 + lvl * 0.66), SNOW))
    join(P, "pyramid")
    Q = []
    for (x, y, s) in ((X - 20, -14, 1.3), (X + 30, -12, 1.4), (X - 22, 4, 1.2), (X + 29, 6, 1.3), (X - 14, -26, 1.5), (X + 16, -28, 1.4)):
        pine(x, y, s, Q)
    join(Q, "pines_b")
    for i, x in enumerate((X - 18, X + 14)):
        house_lite((x, -40, 0), 11, 7, ("#6FA8DC", "#E8836E")[i], "#EEF3FA", "#5A3A2A", 180, win=WIN, win_emit=2.2, name=f"houseB{i}")
    # KITCHEN inside: floor, side walls, ceiling, table + Dad's chair, cabinets, a warm ceiling lamp
    floor((16, 13), (X - 3.0, 6.0, 0.02), planks("#C99A62", "#B9874F"))
    bx(X - 11.6, X - 11.2, 0.0, 12.0, 0.0, 9.0, "#F3E7CF", name="wall_kl")
    bx(X + 5.2, X + 5.6, 0.0, 12.0, 0.0, 9.0, "#F3E7CF", name="wall_kr")
    bx(X - 11.6, X + 5.6, 11.8, 12.2, 0.0, 9.0, "#F3E7CF", name="wall_kfront")
    bx(X - 11.6, X + 5.6, 0.0, 12.2, 9.0, 9.3, "#FFFFFF", name="ceil_k")
    D["ktable"] = Vector((X - 2.6, 2.6))
    join([bx(X - 4.6, X - 0.6, 1.1, 4.1, 2.5, 2.75, "#8A5A34", 0.04), bx(X - 4.8, X - 0.4, 0.9, 4.3, 2.75, 2.8, "#E9D3A8", 0.0)]
         + [bx(x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0.0, 2.5, "#6A4426") for x in (X - 4.3, X - 0.9) for y in (1.4, 3.8)], "ktable")
    join([bx(X - 11.2, X - 7.0, 0.4, 2.6, 0.0, 3.0, "#5F8F6F", 0.04), bx(X - 11.3, X - 6.8, 0.3, 2.7, 3.0, 3.3, "#EDEDED", 0.03),
          bx(X - 11.2, X - 7.0, 0.4, 1.4, 5.0, 7.6, "#5F8F6F", 0.04)], "kcab")
    join([cyl(0.08, 1.6, (X - 2.6, 3.0, 8.2), "#333333", 8, 0.0), cone(1.0, 0.35, 0.9, (X - 2.6, 3.0, 7.1), "#D8262A", 20)], "klamp")
    km = mat("#FFE6B8", 0.3, emit=4.0); D["daynight"].append((km, ("#FFE6B8", 4.0, "#FFE6B8", 4.0)))
    ball(0.4, (X - 2.6, 3.0, 6.7), km, name="kbulb")
    addlight("kit", point_light((X - 2.6, 3.0, 6.4), "#FFD9A0", 520, 1.0))
    addlight("kit", point_light((X - 7.0, 9.0, 8.0), "#FFE6C4", 300, 2.0))
    # the dad's chair (by the window, he faces -x along the table)
    chair((X - 0.2, 2.6, 0.0), yaw=-90, m="#7A4A2A", seat=1.8)
    addlight("win", point_light((X - 3.0, -1.5, 5.0), "#FFB566", 260, 2.0))
    # yard ground details (footprints / trodden snow)
    rs = random.Random(9); P = []
    for k in range(26):
        P.append(cyl(rs.uniform(0.25, 0.4), 0.03, (X - 6 + rs.uniform(-6, 9), -6 + rs.uniform(-8, 4), 0.01), "#BCC8DA", 12, 0.0))
    join(P, "prints")


# =============================================================================== CAST
def build_cast():
    toby = Toby(); jay = Jay()
    jay._extra("scarf", "#2B9BD8")
    gma = Blox("gma", skin="light", shirt="#7B4BB3", pants="#4A4A6A", shoes="#3A2A2A", arms="#7B4BB3", hair=("bun", "#D9D9DE"),
               extras=[("placket", "#F3E6F7"), ("roundglasses", "#B8892A"), ("hands",), ("pearls", "#FFFFFF"), ("scarf", "#D8262A")], face="smug")
    dad = Blox("dad", skin="light", shirt="#3B6FB6", pants="#6B5A45", shoes="#2A2A2A", arms="#3B6FB6",
               hair=("short", "#4A3020"), extras=[("roundglasses", "#222222"), ("hands",)], face="neutral")
    mail = Blox("mailman", skin="tan", shirt="#2F5597", pants="#2F5597", shoes="#1E1E22", arms="#2F5597", hat=("cap", "#2F5597"),
                hair=("short", "#2A1A10"), extras=[("hands",), ("stripe", "#C8372D")], face="happy")
    judge = Blox("judge", skin="dark", shirt="#F2F2F2", pants="#2B2B33", shoes="#1E1E22", arms="#F2F2F2", hat=("beanie", "#E8463A", "#FFFFFF"),
                 hair=("short", "#1E140E"), extras=[("hands",), ("scarf", "#2B2B33"), ("whistle", "#C9A227")], face="neutral")
    tw = [Townie(i, party=False) for i in range(14)]
    for i, col in ((0, "#3B82F6"), (3, "#E8463A"), (5, "#22B573"), (8, "#F2C230"), (9, "#8E5CF2"), (6, "#F25CA2"), (11, "#2EC4D6"), (12, "#FF8A3D")):
        tw[i]._hat("beanie", col, "#FFFFFF")
    for i, col in ((1, "#F25CA2"), (4, "#F2C230"), (6, "#2EC4D6"), (7, "#E8463A"), (2, "#22B573"), (0, "#F2C230"), (10, "#3B82F6"), (13, "#22B573")):
        tw[i]._extra("scarf", col)
    for i in (10, 11, 12):                 # kids
        tw[i].root.scale = (0.72, 0.72, 0.72)
    for i in (2, 7):                       # hoods for townies 2 and 7 (refrain 3 lands in one)
        tw[i]._extra("hood", "#3A3A5A")
    D.update(toby=toby, jay=jay, gma=gma, dad=dad, mail=mail, judge=judge, tw=tw)
    D["cast"] = [toby, jay, gma, dad, mail, judge] + tw
    D["defface"] = {"toby": "neutral", "jay": "grin", "gma": "smug", "dad": "neutral", "mailman": "happy", "judge": "neutral"}
    # snow blobs that stay on people (shown by time)
    D["hatsnow"] = joinb([ball(0.78, (0, 0.02, 1.72), "#F4F8FF", sz=0.48), ball(0.34, (0.0, 0.02, 2.0), "#F4F8FF"),
                          ball(0.2, (-0.55, -0.55, 1.45), "#F4F8FF", sz=1.4), ball(0.16, (0.6, -0.5, 1.5), "#F4F8FF", sz=1.3)], "hatsnow")
    D["hatsnow"].parent = toby.headpiv
    D["hoodsnow"] = joinb([ball(0.45, (0, 0.45, 2.45), "#F4F8FF", sz=0.8), ball(0.25, (0.3, 0.5, 2.6), "#F4F8FF")], "hoodsnow")
    D["hoodsnow"].parent = toby.hip
    D["jaymark"] = joinb([ball(0.45, (0.45, 0.52, 1.45), "#F4F8FF", sy=0.3), ball(0.16, (0.85, 0.53, 1.25), "#F4F8FF", sy=0.3),
                          ball(0.14, (0.1, 0.53, 1.7), "#F4F8FF", sy=0.3)], "jaymark")
    D["jaymark"].parent = jay.hip
    D["tw7hood"] = joinb([ball(0.42, (0, 0.45, 2.45), "#F4F8FF", sz=0.8)], "tw7hood")
    D["tw7hood"].parent = tw[7].hip


# =============================================================================== HERO HAND (close-ups / POV)
class HeroHand:
    """An articulated hand at the end of a sleeve. Local frame: palm in x/y with the palm facing +z, fingers along -y,
    wrist at the origin, sleeve along +y. curl(k) 0 = open flat, 1 = fist. Origin = wrist."""

    def __init__(self, name, sleeve, cuff=None, skin=SKIN, s=1.0):
        self.root = empty((0, 0, -90), name=name); self.root.rotation_mode = 'QUATERNION'
        R = self.root
        box((0.74, 0.72, 0.26), (0, -0.36, 0), skin, 0.08, parent=R)
        box((0.86, 0.6, 0.5), (0, 0.32, 0.02), cuff or sleeve, 0.08, parent=R)
        box((0.84, 5.4, 0.66), (0, 3.3, 0.02), sleeve, 0.08, parent=R)
        self.f = []
        for k in range(4):
            x = -0.27 + k * 0.18
            L1 = 0.32 - 0.03 * abs(k - 1.5); L2 = 0.26 - 0.03 * abs(k - 1.5)
            p1 = empty((x, -0.7, 0.0), R, f"{name}_f{k}"); p1.rotation_mode = 'XYZ'
            box((0.16, L1, 0.2), (0, -L1 / 2, 0), skin, 0.05, parent=p1)
            p2 = empty((0, -L1, 0), p1, f"{name}_g{k}"); p2.rotation_mode = 'XYZ'
            box((0.155, L2, 0.19), (0, -L2 / 2, 0), skin, 0.05, parent=p2)
            self.f.append((p1, p2))
        self.th = empty((0.36, -0.22, 0.0), R, name + "_th"); self.th.rotation_mode = 'XYZ'
        box((0.2, 0.42, 0.2), (0.0, -0.2, 0.0), skin, 0.05, parent=self.th)
        self.root.scale = (s, s, s)
        show(R, False)

    def pose(self, curls, thumb=0.0):
        """curls: 4 values 0..1 (index..pinky)."""
        for (p1, p2), c in zip(self.f, curls):
            p1.rotation_euler = (math.radians(-85 * c), 0, 0); p2.rotation_euler = (math.radians(-100 * c), 0, 0)
        self.th.rotation_euler = (0, math.radians(-15 * thumb), math.radians(-25 - 45 * thumb))
        return self

    def at(self, M):
        show(self.root, True)
        self.root.location = M.translation
        self.root.rotation_quaternion = M.to_quaternion()
        return self

    def world(self, p):
        return self.root.matrix_basis @ Vector(p)


def frame_m(origin, xdir, zdir):
    """4x4 with the local x along xdir and local z (palm normal) along zdir."""
    z = Vector(zdir).normalized(); x = Vector(xdir); x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(origin)
    return M


# =============================================================================== STREAKS (shooting stars)
def streak_mat():
    """Tapered tail: bright at the head (object x = 0), fading to nothing at x = -1 (mesh is 1 long; scale it)."""
    if "streakm" in D: return D["streakm"]
    m = bpy.data.materials.new("streak"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sp.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1.0; mr.inputs["From Max"].default_value = 0.0
    L.new(sp.outputs["X"], mr.inputs["Value"])
    pw = N.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.8
    L.new(mr.outputs["Result"], pw.inputs[0])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*srgb("#FFF1C8"), 1)
    st = N.new("ShaderNodeMath"); st.operation = 'MULTIPLY'; st.inputs[1].default_value = 14.0
    L.new(pw.outputs[0], st.inputs[0]); L.new(st.outputs[0], em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(mr.outputs["Result"], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs["Surface"])
    try: m.blend_method = 'BLEND'
    except Exception: pass
    D["streakm"] = m; D["streak_str"] = st.inputs[1]
    return m


class Streak:
    """A shooting star: head ball + halo + tapered glowing tail (+ optional sparkles). at(head, vel_dir, L, r, glow)."""

    def __init__(self, name, sparkles=0, head_col="#FFFBEA", seed=1):
        m = streak_mat()
        self.root = empty((0, 0, -900), name=name); self.root.rotation_mode = 'QUATERNION'
        # tail: a cone lying along -x from x 0 (radius 1) to x -1 (radius 0), as ONE mesh of unit length
        tail = cone(1.0, 0.0, 1.0, (-0.5, 0, 0), None, 16, rot=(0, -math.pi / 2, 0), name=name + "_tail")
        bake(tail); tail.data.materials.clear(); tail.data.materials.append(m); tail.modifiers.clear()
        tail.parent = self.root; self.tail = tail
        self.head = ball(1.0, (0, 0, 0), mat(head_col, 0.3, emit=30.0), name=name + "_core"); self.head.parent = self.root
        self.halo = ball(1.0, (0, 0, 0), mat("#FFE9B0", 0.5, emit=3.0, alpha=0.22), name=name + "_halo"); self.halo.parent = self.root
        try: self.halo.data.materials[0].blend_method = 'BLEND'
        except Exception: pass
        rs = random.Random(seed)
        self.sp = []
        for i in range(sparkles):
            o = star_shape(1.0, 0.3, 4, 0.05, mat(("#FFF6C8", "#BFE6FF", "#FFD6F2")[i % 3], 0.3, emit=12.0), f"{name}_sp{i}")
            self.sp.append((o, rs.uniform(0.04, 0.95), rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(0, 6.28), rs.uniform(0.6, 1.4)))
        self.hide()

    def hide(self):
        show(self.root, False)
        for o, *_ in self.sp: o.hide_render = True

    def at(self, S, head, vdir, L, r, glow=1.0, t=0.0, spark=1.0, hr=None):
        show(self.root, True)
        v = Vector(vdir).normalized()
        self.root.location = Vector(head)
        self.root.rotation_quaternion = v.to_track_quat('X', 'Z')
        self.tail.scale = (L, r, r)
        hr = hr if hr is not None else r * 1.15
        self.head.scale = (hr, hr, hr)
        self.halo.scale = (hr * 3.2 * glow, hr * 3.2 * glow, hr * 3.2 * glow)
        self.halo.hide_render = glow <= 0.01
        for o, u, a, b, ph, sz in self.sp:
            on = spark > 0.01
            o.hide_render = not on
            if not on: continue
            p = Vector(head) - v * (L * u) + Vector((0, 0, 1)).cross(v).normalized() * (a * r * 2.2 * (0.4 + u)) + Vector((0, 0, b * r * 1.6 * (0.4 + u)))
            p.z -= 1.2 * r * u * u
            o.location = p
            k = r * 0.9 * sz * spark * (0.55 + 0.45 * math.sin(t * 9 * sz + ph)) * (1.15 - 0.7 * u)
            o.scale = (k, k, k)
            face_cam(o, S, p, ph + t * 2)


def sky_point(S, sx, sy, d=260.0):
    """World point at screen position (sx, sy in -1..1, y up) at distance d from the camera."""
    M = S.camera.matrix_basis
    lens = S.camera.data.lens
    half_h = 18.0 / lens                     # sensor 36 fitted to the long (vertical) side
    half_w = half_h * 1080 / 1920
    return M @ Vector((sx * half_w * d, sy * half_h * d, -d))


# =============================================================================== PROPS
def build_props():
    D["props"] = []

    def reg(k, o):
        D[k] = o; D["props"].append(k); o.rotation_mode = 'XYZ'; return o

    for i in range(10):
        cup = ("#E8463A", "#3B82F6", "#F2C230", "#22B573", "#FFFFFF", "#F25CA2", "#8E5CF2", "#FF8A3D", "#2EC4D6", "#E8463A")[i]
        P = [cyl(0.32, 0.62, (0, 0, 0.31), cup, 16, 0.04), torus(0.17, 0.05, (0.36, 0, 0.33), cup, rot=(math.pi / 2, 0, 0), seg=12, mseg=5),
             cyl(0.27, 0.04, (0, 0, 0.6), "#7A4A2A", 16, 0.0), ball(0.09, (0.06, 0.03, 0.66), "#FFFFFF")]
        reg(f"mug{i}", joinb(P, f"mug{i}"))
    # Dad's plain white coffee mug (+ coffee surface + splash drops)
    reg("dmug", joinb([cyl(0.36, 0.72, (0, 0, 0.36), "#FFFFFF", 18, 0.04), torus(0.2, 0.06, (0.42, 0, 0.38), "#FFFFFF", rot=(math.pi / 2, 0, 0), seg=12, mseg=5),
                       cyl(0.31, 0.04, (0, 0, 0.66), "#5A3218", 18, 0.0)], "dmug"))
    for i in range(6):
        reg(f"drop{i}", ball(0.09, (0, 0, 0), "#6A3A1E", name=f"drop{i}"))
    reg("spill", cyl(0.55, 0.02, (0, 0, 0), "#6A3A1E", 18, 0.0, name="spill"))
    # Grandma's thermos (red, silver cap)
    reg("thermos", joinb([cyl(0.3, 1.3, (0, 0, 0.65), "#C8372D", 16, 0.04), cyl(0.31, 0.35, (0, 0, 1.45), "#C9CDD3", 16, 0.03)], "thermos"))
    # judge's clipboard + pencil
    reg("clip", joinb([box((0.9, 0.06, 1.2), (0, 0, 0), "#8A5A34", 0.02), box((0.75, 0.07, 0.95), (0, -0.01, -0.06), "#FFFFFF", 0.0),
                       box((0.35, 0.09, 0.12), (0, -0.01, 0.55), "#9AA0A8", 0.02)], "clip"))
    reg("pencil", cyl(0.04, 0.7, (0, 0, 0), "#F2C230", 6, 0.0, name="pencil"))
    # measuring tape (yellow strip, scaled along y) + case + the little flag
    reg("tape", box((0.32, 1.0, 0.03), (0, -0.5, 0), "#F2C230", 0.0, name="tape"))
    reg("tcase", joinb([box((0.6, 0.6, 0.5), (0, 0, 0.25), "#E8463A", 0.08), cyl(0.18, 0.52, (0, 0, 0.26), "#222222", 12, 0.0)], "tcase"))
    reg("flag", joinb([cyl(0.04, 1.6, (0, 0, 0.8), "#6B4A2E", 6, 0.0), prism([(0, 0), (0.9, 0.28), (0, 0.56)], 0.03, (0, 0, 1.02), "#E8463A", name="fl")], "flag"))
    D["flag"].rotation_euler = (0, 0, 0)
    # a stamp for the returned snowball
    reg("stamp", box((0.32, 0.04, 0.38), (0, 0, 0), "#D8262A", 0.01, name="stamp"))
    # milk jug (weight on Toby's wrist) + its string
    reg("jug", joinb([box((0.8, 0.8, 1.0), (0, 0, -0.75), "#F4F6F8", 0.15), cyl(0.15, 0.25, (0, 0, -0.15), "#3B82F6", 10, 0.0)], "jug"))
    # crushed lump (Grandma opens the fist)
    reg("lump", joinb([ball(0.3, (0, 0, 0), "#E8EEF6", sx=1.3, sy=1.0, sz=0.55), ball(0.14, (0.25, -0.1, 0.08), "#E8EEF6"),
                       ball(0.12, (-0.2, 0.12, 0.06), "#E8EEF6")], "lump"))
    # clouds (P2 only): soft flat blobs
    P = []
    rs = random.Random(21)
    for k in range(24):
        P.append(ball(rs.uniform(6, 12), (rs.uniform(-60, 60), rs.uniform(-40, 50), rs.uniform(-0.8, 0.8)), "#5B66B5", sx=1.6, sy=1.2, sz=0.18))
    reg("clouds", joinb(P, "clouds"))
    D["clouds"].data.materials.clear(); D["clouds"].data.materials.append(mat("#8C96D8", 0.9, emit=0.6))
    # SNOWBALLS: a pool of plain ones + Toby's glowing one (after Grandma)
    sbm = mat("#F6F9FF", 0.55, emit=0.35)
    D["sb"] = [ball(0.42, (0, 0, -90), sbm, name=f"sb{i}") for i in range(48)]
    D["gball"] = ball(0.42, (0, 0, -90), mat("#FFFDF4", 0.4, emit=1.6), name="gball")
    D["ghalo"] = ball(1.0, (0, 0, -90), mat("#FFF2C8", 0.5, emit=2.5, alpha=0.2), name="ghalo")
    # puffs (snow) – 8 groups of 9; crumbs – 4 groups of 8
    D["puffs"] = [[ball(0.22, (0, 0, -90), mat("#FFFFFF", 0.6, emit=0.15), name=f"puff{g}_{i}") for i in range(9)] for g in range(8)]
    D["crumbs"] = [[ball(0.09, (0, 0, -90), mat("#FFFFFF", 0.6, emit=0.1), name=f"crumb{g}_{i}") for i in range(8)] for g in range(4)]
    D["sparks"] = [star_shape(1.0, 0.32, 4, 0.05, mat("#FFF3C0", 0.3, emit=10.0), f"spark{i}") for i in range(10)]
    # hero hands
    D["hball"] = ball(0.36, (0, 0, -90), sbm, name="hball")
    # shooting stars: small ones + THE star
    D["streaks"] = [Streak(f"ss{i}", 0, seed=i) for i in range(4)]
    D["star"] = Streak("bigstar", 26, seed=7)
    D["snowfx"] = SnowFX(size=(30, 26, 22), n=(120, 260), seed=3)
    # a moving light for the star glow on faces
    bpy.ops.object.light_add(type='AREA', location=(0, 0, -50)); L_ = bpy.context.object; L_.data.size = 30; L_.data.energy = 0
    L_.data.color = srgb("#FFF0D0"); D["starlight"] = L_
    D["warm"] = point_light((0, 0, -60), "#FFC27A", 0, 1.2)


# =============================================================================== FX
def puff(t, t0, P, s=1.0, dur=0.45, up=0.6):
    u = (t - t0) / dur
    if not (0 <= u < 1): return
    g = D["pfi"] % len(D["puffs"]); D["pfi"] += 1
    for i, o in enumerate(D["puffs"][g]):
        a = i * 2 * math.pi / 9 + 0.3
        o.hide_render = False
        r = (0.35 + 1.3 * eout(u)) * s
        o.location = Vector(P) + Vector((math.cos(a) * r, math.sin(a) * r * 0.8, (up * math.sin(a * 2.0) * 0.5 + up * 0.6) * eout(u) * s))
        k = s * (0.5 + 1.1 * eout(u / 0.3)) * (1 - u) ** 0.8
        o.scale = (k, k, k)


def crumbs(t, t0, P, dur=0.5, s=1.0, seed=0):
    """Snow crumbs squirting out of a squeezed fist (t0 = start of the squeeze)."""
    u = (t - t0) / dur
    if not (0 <= u < 1): return
    g = D["cri"] % len(D["crumbs"]); D["cri"] += 1
    rs = random.Random(seed * 7 + 3)
    for i, o in enumerate(D["crumbs"][g]):
        a = i * 2 * math.pi / 8 + rs.uniform(-0.3, 0.3)
        v = Vector((math.cos(a), math.sin(a), rs.uniform(0.3, 1.2))) * rs.uniform(1.6, 2.6) * s
        uu = clamp(u * rs.uniform(0.8, 1.2))
        o.hide_render = False
        o.location = Vector(P) + v * uu * dur + Vector((0, 0, -5.0 * (uu * dur) ** 2))
        k = s * (1.2 - 0.6 * uu)
        o.scale = (k, k, k)


def sparkle(t, t0, P, dur=0.6, s=1.0, S=None, n=6, seed=1):
    u = (t - t0) / dur
    if not (0 <= u < 1): return
    rs = random.Random(seed)
    for i in range(n):
        o = D["sparks"][(D["spi"] + i) % len(D["sparks"])]
        a = rs.uniform(0, 6.28); r = rs.uniform(0.3, 1.0) * s
        p = Vector(P) + Vector((math.cos(a) * r * eout(u), rs.uniform(-0.3, 0.3) * s, math.sin(a) * r * eout(u)))
        o.hide_render = False; o.location = p
        k = 0.22 * s * math.sin(math.pi * u) * rs.uniform(0.7, 1.3)
        o.scale = (k, k, k)
        if S is not None: face_cam(o, S, p, a)
    D["spi"] += n


def sb():
    o = D["sb"][D["sbi"] % len(D["sb"])]; D["sbi"] += 1
    o.hide_render = False; o.scale = (1, 1, 1)
    return o


def lob(t, t0, dur, P0, P1, h):
    """Snowball flight t0..t0+dur from P0 to P1 with extra apex height h. Returns position or None."""
    u = (t - t0) / dur
    if not (0 <= u <= 1): return None
    p = Vector(P0).lerp(Vector(P1), u); p.z += 4 * h * u * (1 - u)
    return p


def fly(t, t0, dur, P0, P1, h, land=True, s=0.8, ball=None):
    """Show a snowball on its flight; a puff where it lands. Returns the ball position (or None)."""
    p = lob(t, t0, dur, P0, P1, h)
    if p is not None:
        o = ball or sb(); o.location = p
        return p
    if land and 0 <= t - (t0 + dur) < 0.45:
        puff(t, t0 + dur, P1, s)
    return None


# =============================================================================== per-frame reset
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.root.parent = None
        c.root.rotation_mode = 'XYZ'
        c.root.location = (3000 + i * 30, 3000, 0); c.root.rotation_euler = (0, 0, 0); c.pose()
        c.face(D["defface"].get(c.name, "neutral" if not c.name.startswith("townie") else ("happy", "grin")[int(c.name[6:]) % 2]))
        show(c.root, True)
    for k in ("hatsnow", "hoodsnow", "jaymark", "tw7hood", "mark2"):
        D[k].hide_render = True
    D["mark1"].hide_render = False
    for k in D["props"]:
        o = D[k]; o.parent = None; o.scale = (1, 1, 1); o.location = (0, 0, -90); show(o, False)
        if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = (1, 0, 0, 0)
        else: o.rotation_euler = (0, 0, 0)
    for o in D["sb"] + [D["gball"], D["ghalo"], D["hball"]]:
        o.hide_render = True; o.location = (0, 0, -90); o.scale = (1, 1, 1)
    for grp in D["puffs"] + D["crumbs"]:
        for o in grp: o.hide_render = True
    for o in D["sparks"]: o.hide_render = True
    for s_ in D["streaks"] + [D["star"]]: s_.hide()
    D["snowfx"].on(False)
    D["flap"].rotation_euler = (0, 0, math.radians(-90))
    for c, p in D["cups"]:
        c.location = p; c.rotation_euler = (0, 0, 0)
    D["starlight"].data.energy = 0
    D["warm"].data.energy = 0; D["warm"].location = (0, 0, -60)
    D.update(tgt=None, keyp_override=None, room=None, sbi=0, pfi=0, cri=0, spi=0, star_mul=1.0, ex_add=0.0)
    setmood("dusk")


def place(key, loc, rot=(0, 0, 0), parent=None, scale=None):
    o = D[key]; show(o, True); o.parent = parent; o.location = Vector(loc)
    if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = Euler(rot).to_quaternion()
    else: o.rotation_euler = Euler(rot)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o


# =============================================================================== people helpers
def stand(c, x, y, yaw, face=None, t=0.0, seed=0, amt=0.25, z=0.0, **kw):
    c.at(x, y, yaw, z=z); c.idle(t, seed, amt, **kw)
    if face: c.face(face)
    return c


def hold_mug(c, k, side="R", fwd=55, sip=0.0, key=None):
    sh = c.shR if side == "R" else c.shL
    f = lerp(fwd, 125, sip)
    sh.rotation_euler = (math.radians(-f), math.radians(-6 if side == "R" else 6), 0)
    h = hand_c(c, side, 1.95)
    yaw = c.root.rotation_euler.z if c.root.rotation_mode == 'XYZ' else 0.0
    place(key or f"mug{k}", h + Vector((0, 0, -0.35)), (0, 0, yaw + (math.pi if side == "L" else 0)), scale=c.root.scale[0])


def arm_throw(d, k=1.0):
    """Overhand throw arm angle (fwd deg) at d = t - release. k < 1 = faster (refrains)."""
    d = d / k
    if d < -0.45: return None
    if d < -0.1: return lerp(25, -65, ease((d + 0.45) / 0.35))
    if d < 0.05: return lerp(-65, 160, eout((d + 0.1) / 0.15))
    if d < 0.3: return lerp(160, 100, ease((d - 0.05) / 0.25))
    if d < 0.75: return lerp(100, 12, ease((d - 0.3) / 0.45))
    return None


def arm_toss(d, k=1.0):
    """Loose underhand/open-hand toss straight up (Grandma's way)."""
    d = d / k
    if d < -0.5: return None
    if d < -0.05: return lerp(15, -20, ease((d + 0.5) / 0.45))
    if d < 0.18: return lerp(-20, 165, ease((d + 0.05) / 0.23))
    if d < 0.9: return 165 - 8 * ease((d - 0.18) / 0.72)
    if d < 1.5: return lerp(157, 20, ease((d - 0.9) / 0.6))
    return None


def throw_pose(c, t, trs, side="R", k=1.0, style="throw", other=(8, 6), lean=True, base_yaw=None):
    """Pose c for the throw in trs (list of release times) nearest to t. Returns active release (or None)."""
    best = None
    fn = arm_throw if style == "throw" else arm_toss
    for tr in trs:
        a = fn(t - tr, k)
        if a is not None and (best is None or abs(t - tr) < abs(t - best[0])):
            best = (tr, a)
    if best is None:
        c.pose(armL=other if side == "R" else (8, 6), armR=other if side == "L" else (8, 6))
        return None
    tr, a = best
    d = (t - tr) / k
    tw_ = 0.0
    if lean and style == "throw":
        tw_ = (-22 if side == "R" else 22) * (1 - ease((d + 0.3) / 0.4)) if d < 0.1 else (16 if side == "R" else -16) * (1 - ease((d - 0.1) / 0.6))
    lf = 8 * math.sin(clamp((d + 0.1) / 0.5) * math.pi) if style == "throw" else 0
    sidea = 14 if style == "throw" else 6
    if side == "R":
        c.pose(armR=(a, sidea), armL=other, twist=tw_, lean=lf, legL=10 * math.sin(clamp((d + 0.2) / 0.6) * math.pi))
    else:
        c.pose(armL=(a, sidea), armR=other, twist=tw_, lean=lf, legR=10 * math.sin(clamp((d + 0.2) / 0.6) * math.pi))
    return tr


def release_point(c, side="R"):
    """Hand point at release (arm ~130 deg, fwd/up): computed from the root, independent of the current pose."""
    M = c._chain(c.root)
    s = c.root.scale[0]
    return M @ Vector(((1.5 if side == "R" else -1.5), -1.0, 5.6))


def hand_ball(c, side="R", squeeze=0.0, along=2.0):
    """A snowball in the hand (squeezed: squashed + wobble)."""
    o = sb()
    p = hand_c(c, side, along)
    o.location = p
    k = 1 - 0.18 * squeeze
    o.scale = (1 + 0.15 * squeeze, k, k)
    return p


def set_head(c, yaw, pitch, roll=0.0):
    c.headpiv.rotation_euler = (math.radians(pitch), math.radians(roll), math.radians(yaw))


def look_head(c, P, w=1.0, lim=100, pl=(-70, 40)):
    y, p, _ = head_to(c, P, w, lim, pl)
    set_head(c, y, p)


# crowd layout (street A)
LINE = {"tw0": (-10.8, -1.2), "jay": (JAY_L.x, JAY_L.y), "tw1": (3.4, -0.8), "tw3": (8.0, -0.8)}
ROW1 = {"tw5": (-9.2, -5.0), "tw6": (-4.6, -5.1), "tw10": (0.0, -5.0), "tw2": (4.6, -5.1), "tw8": (9.2, -5.0)}
ROW2 = {"tw9": (-9.6, -9.0), "tw12": (-5.0, -9.1), "mail": (-0.4, -9.0), "tw7": (4.2, -9.1), "dad": (8.8, -9.0)}
ROW3 = {"tw13": (-6.9, -12.8), "tw11": (-2.3, -12.9), "tw4": (2.3, -12.8)}
DUSK_SIDE = {"tw5": (-10.4, -4.6), "tw10": (-7.6, -8.4), "tw2": (8.0, -3.6), "tw6": (7.4, -9.8), "tw4": (12.4, -2.0)}


def who(k):
    if k.startswith("tw"): return D["tw"][int(k[2:])]
    return {"jay": D["jay"], "mail": D["mail"], "dad": D["dad"], "gma": D["gma"], "toby": D["toby"], "judge": D["judge"]}[k]


def tower_yaw(x, y): return yaw_to(x, y, TW.x, TW.y)


def make_shots(S):
    T = D["T"]; sp = T["span"]
    shots = []
    toby, jay, gma, dad, mail, judge, tw = D["toby"], D["jay"], D["gma"], D["dad"], D["mail"], D["judge"], D["tw"]

    def shot(t0, fn, place_, desc, kind="std"):
        shots.append((t0, fn, place_, desc, kind))

    def W(b, i):
        return T[b][i]

    Y = {k: T[k] for k in ("refrain1", "refrain2", "refrain3", "refrain4", "refrain5")}

    # ------------------------------------------------------------ shared set dressing
    def gma_bench(t, look_up=True, thermos=True, face="smug", sip=0.0):
        yaw = BENCH_YAW
        a = math.radians(yaw)
        off = Vector((math.cos(a), math.sin(a))) * -2.4        # left seat
        gma.sit(BENCH.x + off.x, BENCH.y + off.y, yaw, seat=1.45, armL=(40, -8), armR=(lerp(40, 120, sip), 8),
                head=(0, -38 if look_up else 4, 0))
        gma.face(face)
        if thermos:
            h = hand_c(gma, "R", 1.95)
            place("thermos", h + Vector((0, 0, -0.6)), (0, 0, a))

    def toby_beanie_snow(t, t_land):
        if t >= t_land: D["hatsnow"].hide_render = False

    def line_throwers(t, plan, cheer=None, skip=(), face=None, look=None, pos=None):
        """plan: {key: [release times]} – throwers at the line; each ball flies high toward the tower."""
        for k, (x, y) in (pos or LINE).items():
            if k in skip: continue
            c = who(k)
            yaw = tower_yaw(x, y) + (8 if x < 0 else -8)
            stand(c, x, y, yaw, face, t, hash(k) % 7, 0.2)
            trs = plan.get(k, [])
            act = throw_pose(c, t, trs, "R", 1.0, other=(10, 8))
            if act is None and cheer is not None and t > cheer:
                u = ramp(t, cheer, cheer + 0.25)
                c.pose(armL=(150 * u, 25), armR=(150 * u, 25), bob=0.08 * abs(math.sin(t * 9)) * u)
                c.face("grin")
            if look is not None: look_head(c, look, 0.7)
            for tr in trs:
                d = t - tr
                if -0.45 < d < 0:
                    hand_ball(c, "R")
                tgt = D["hits"].get((k, tr))
                P0 = release_point(c, "R")
                if tgt is not None:
                    fly(t, tr, tgt[1], P0, tgt[0], tgt[2], land=True, s=tgt[3])
                else:
                    rs = random.Random(int(tr * 100) + len(k))
                    P1 = Vector((x + rs.uniform(-6, 6), 34 + rs.uniform(-4, 6), 0.5))
                    fly(t, tr, 1.6, P0, P1, 22 + rs.uniform(-3, 5), land=False)

    def people(t, layout, face=None, look=None, cheer=None, skip=(), mugs=(), seed=0, up=0.0):
        for k, (x, y) in layout.items():
            if k in skip: continue
            c = who(k)
            yaw = tower_yaw(x, y)
            stand(c, x, y, yaw, face, t, hash(k) % 9 + seed, 0.22)
            if cheer is not None and t > cheer:
                u = ramp(t, cheer, cheer + 0.25)
                c.pose(armL=(150 * u, 25), armR=(150 * u, 25), bob=0.08 * abs(math.sin(t * 9 + x)) * u)
                c.face("grin")
            if k in mugs:
                hold_mug(c, mugs.index(k), "R", 55, 0.0)
            if look is not None:
                look_head(c, look, 0.8)
            elif up:
                set_head(c, 0, -up)

    def judge_at(t, x=-9.8, y=-2.4, write=False):
        c = stand(judge, x, y, yaw_to(x, y, 0, -1), None, t, 3, 0.15)
        c.pose(armL=(70, -10), armR=(70 + (8 * math.sin(t * 14) if write else 0), 10), head=(0, 18, 0))
        hl = hand_c(judge, "L", 2.0)
        place("clip", hl + Vector((0.2, -0.3, 0.2)), (math.radians(-50), 0, math.radians(yaw_to(x, y, 0, -1))))
        if write:
            place("pencil", hand_c(judge, "R", 2.05) + Vector((0, -0.1, 0.2)), (0.4, 0.3, 0))

    def small_streaks(t, specs):
        """specs: [(t0, sx0, sy0, sx1, sy1, dur)] in screen space; a few small shooting stars."""
        i = 0
        for (t0, x0, y0, x1, y1, dur) in specs:
            u = (t - t0) / dur
            if 0 <= u <= 1 and i < len(D["streaks"]):
                a = sky_point(S, lerp(x0, x1, u), lerp(y0, y1, u)); b = sky_point(S, lerp(x0, x1, u + 0.05), lerp(y0, y1, u + 0.05))
                L = 26 * math.sin(math.pi * clamp(u * 1.4)) + 2
                D["streaks"][i].at(S, a, b - a, L, 0.55, 0.5 * math.sin(math.pi * u), t)
                i += 1

    # ================= HOOK (frame 0 designed first)
    t_mine = W("hook", 6) - 0.11                         # 'Mine'
    D["hits"] = {("jay", 0.42): (MARK1 + Vector((0.4, -0.2, -0.3)), 0.8, 9.0, 2.2)}
    HOOK_PLAN = {"tw0": [-0.5, 0.95, 2.1], "jay": [0.42, 1.7], "tw1": [-0.3, 0.6, 1.45, 2.3, 3.1], "tw3": [-0.8, 0.15, 1.0, 1.85], "tw4": [0.7, 2.4]}
    TB0 = [-0.22, 1.62]                                   # Toby's two backwards throws in shot 1 (left arm)

    HOOK_LINE = {"tw0": (-10.4, 0.4), "jay": (-4.8, 4.0), "tw1": (4.6, 0.0), "tw3": (9.0, -0.4)}

    def dusk_town(t, cheer=1.3, plan=HOOK_PLAN, skip=(), pos=None):
        setmood("dusk")
        line_throwers(t, plan, cheer=None, skip=skip, pos=pos)
        people(t, DUSK_SIDE, cheer=cheer, look=None)
        gma_bench(t, look_up=True)
        if t >= 1.22: D["mark1"].hide_render = False

    def toby_throws(t, trs, side, k=1.0, squeeze=0.6, tgts=None, other=(10, 8)):
        """Toby's squeezed throws: squeeze (crumbs) -> wind-up -> release; balls fly to tgts[i] = (P1, dur, h, puff)."""
        act = throw_pose(toby, t, trs, side, k, other=other)
        hand = None
        nxt = [tr for tr in trs if tr > t]
        if act is None and nxt and nxt[0] - t < (0.45 + squeeze) * k:
            ts = nxt[0] - (0.45 + squeeze) * k
            shk = 4 * math.sin(t * 55)
            if side == "R": toby.pose(armR=(62 + shk, 12), armL=other)
            else: toby.pose(armL=(62 + shk, 12), armR=other)
            hand = hand_ball(toby, side, 1.0)
            crumbs(t, ts, hand, 0.55, 0.9, int(ts * 10))
        elif act is not None and t < act:
            hand = hand_ball(toby, side, 1.0)
            crumbs(t, act - 0.45 * k, hand, 0.4, 0.8, int(act * 10))
        P0 = release_point(toby, side)
        bp = None
        for i, tr in enumerate(trs):
            if tgts and i < len(tgts) and tgts[i] is not None:
                P1, dur, h, ps = tgts[i]
                p = fly(t, tr, dur, P0, P1, h, land=ps > 0, s=ps)
                if p is not None: bp = p
                if p is not None and t - tr < 0.25:
                    crumbs(t, tr - 0.05, P0, 0.35, 0.7, i + 40)
        return bp

    CAM0 = Vector((-1.3, -9.2, 4.9))
    TH0 = Vector((0.4, -3.1))                             # Toby in the hook (just behind the line)

    def frame0(S, t):
        dusk_town(t, pos=HOOK_LINE)
        u = clamp(t / 2.6)
        p = CAM0 + Vector((0.25 * u, 0.7 * u, 0.15 * u))
        g = Vector((-1.0, 10.0, 6.4)).lerp(Vector((-0.6, 12.0, 7.4)), ease(clamp((t - 0.9) / 1.5)))
        C(S, p, g, 24)
        cx, cy = camxy(S)
        x, y = TH0
        stand(toby, x, y, 192, "neutral", t, 1, 0.1)
        bp = toby_throws(t, TB0, "R", 1.0, 0.6,
                         [(Vector((cx - 2.6, cy - 6.0, 0.3)), 1.05, 2.6, 0.0), (Vector((cx - 3.0, cy - 5.0, 0.3)), 1.05, 2.6, 0.0)])
        tgt = bp if bp is not None else Vector((cx, cy, 5.2))
        y_, p_, _ = head_to(toby, tgt, 0.9, 110, (-50, 30))
        set_head(toby, y_, p_)

    shot(0.0, frame0, "A", "FRAME 0 (dusk): over Toby's shoulder; his squeezed snowball flies BACKWARDS past the lens while the line throws high at the water tower (Jay's ball splats on the tank at 1.2 s); Grandma on her bench looks up at the sky")

    def h2(S, t):                                         # 'Mine go backwards.' medium from the front; it plops into the snow behind him
        dusk_town(t, cheer=None, skip=("tw1",))
        x, y = TH0.x, TOBY_L.y
        cam(S, t, t_mine, sp["hook"][1], Vector((-0.8, 5.4, 5.0)), Vector((-0.6, 4.6, 4.9)), Vector((x - 0.1, y - 0.5, 4.0)), lens=24)
        cx, cy = camxy(S)
        stand(toby, x, y, cheat(x, y, TW.x, TW.y, cx, cy, 0.45), "neutral", t, 1, 0.08)
        toby_throws(t, [2.72], "R", 1.0, 0.45, [(Vector((x + 3.4, y - 5.0, 0.3)), 0.62, 3.2, 1.0)])
        set_head(toby, 0, 2)

    shot(t_mine, h2, "A", "'Mine go backwards.': Toby from the front, flat face; his snowball arcs back over his shoulder and plops into the snow behind him")

    # ================= REFRAIN 1: five wild squeezed throws (two shots)
    r1 = Y["refrain1"]
    jay_back = lambda: jay.root.matrix_basis @ Vector((0.5, 0.75, 3.9))
    mb_mouth = Vector((MAILBOX.x - 1.15, MAILBOX.y, 3.9))

    def r1_set(t):
        dusk_town(t, cheer=None, plan={"tw3": [4.4], "tw4": [3.9]}, skip=("jay", "tw1"))
        x, y = JAY_L
        stand(jay, x, y, tower_yaw(x, y) + 6, "grin", t, 4, 0.15)
        if t > r1[3] + 0.35:
            D["jaymark"].hide_render = False
            u = ramp(t, r1[3] + 0.35, r1[3] + 0.6)
            set_head(jay, -110 * u, 0)

    def r1_tgts():
        x, y = TH0
        return [(Vector((x + 0.5, y - 10.0, 0.3)), 0.75, 4.0, 1.0), (Vector((6.2, y - 4.0, 0.8)), 0.42, 1.2, 1.0),
                (Vector((x + 0.6, y - 0.7, 0.15)), 0.22, 0.15, 0.7), (jay_back(), 0.4, 1.8, 0.8), (mb_mouth, 0.36, 1.4, 0.0)]

    def mailbox_flap(t, t_in):
        if t_in - 0.12 <= t < t_in + 0.05: D["flap"].rotation_euler = (math.radians(75), 0, math.radians(-90))
        elif t_in + 0.05 <= t < t_in + 0.35:
            u = (t - t_in - 0.05) / 0.3
            D["flap"].rotation_euler = (math.radians(14 * math.sin(u * 18) * (1 - u)), 0, math.radians(-90))

    def r1a(S, t):                                        # front-left: squeeze, backwards, sideways, down
        r1_set(t)
        x, y = TH0
        cam(S, t, r1[0] - 0.05, r1[2] + 0.12, Vector((-2.9, 3.4, 4.7)), Vector((-2.5, 3.0, 4.7)), Vector((0.3, -3.6, 3.6)), lens=22)
        cx, cy = camxy(S)
        stand(toby, x, y, cheat(x, y, TW.x, TW.y, cx, cy, 0.35), "neutral", t, 1, 0.05)
        tg = r1_tgts()
        toby_throws(t, [r1[0], r1[2], r1[4]], "R", 0.42, 0.25, [tg[0], tg[2], tg[4]], other=(25, 10))
        bp2 = toby_throws_l(t, [r1[1], r1[3]], [tg[1], tg[3]])
        set_head(toby, 0, 4)
        mailbox_flap(t, r1[4] + 0.36)

    def toby_throws_l(t, trs, tgts):
        """Left-arm throws mixed into a right-arm refrain (pose only the left arm)."""
        best = None
        for tr in trs:
            a = arm_throw(t - tr, 0.42)
            if a is not None and (best is None or abs(t - tr) < abs(t - best[0])): best = (tr, a)
        if best is not None:
            toby.shL.rotation_euler = (math.radians(-best[1]), math.radians(14), 0)
            if t < best[0]: hand_ball(toby, "L", 1.0)
        P0 = release_point(toby, "L")
        for i, tr in enumerate(trs):
            P1, dur, h, ps = tgts[i]
            fly(t, tr, dur, P0, P1, h, land=ps > 0, s=ps)

    shot(r1[0] - 0.05, r1a, "A", "REFRAIN 1a: squeezed fist, crumbs; YEET 1 backwards over his head, 2 sideways into the snowbank, 3 straight down at his boots")

    def r1b(S, t):                                        # wide from behind: YEET 4 onto Jay's back, YEET 5 into the mailbox
        r1_set(t)
        x, y = TH0
        cam(S, t, r1[2] + 0.12, sp["refrain1"][1] + 0.1, Vector((-8.6, -8.2, 5.8)), Vector((-8.2, -7.6, 5.7)), Vector((2.6, 1.0, 3.4)), lens=22)
        cx, cy = camxy(S)
        stand(toby, x, y, cheat(x, y, TW.x, TW.y, cx, cy, 0.3), "neutral", t, 1, 0.05)
        tg = r1_tgts()
        toby_throws(t, [r1[0], r1[2], r1[4]], "R", 0.42, 0.25, [tg[0], tg[2], tg[4]], other=(25, 10))
        toby_throws_l(t, [r1[1], r1[3]], [tg[1], tg[3]])
        set_head(toby, 25, 6)
        mailbox_flap(t, r1[4] + 0.36)

    shot(r1[2] + 0.12, r1b, "A", "REFRAIN 1b (wide from behind): YEET 4 lands softly on Jay's back (he turns, grins), YEET 5 arcs into the plain blue mailbox, flap clanks")

    # ================= FAILS
    t_hood = W("fails", 2) - 0.05
    t_mb = W("fails", 5) - 0.12
    HOOD_TR = W("fails", 1) + 0.25

    def f1(S, t):                                         # 'Into Jay.' -> 'Into my hood.' one travelling shot from behind-right
        dusk_town(t, cheer=None, plan={"tw1": [5.6], "tw3": [6.3], "tw4": [5.2]}, skip=("jay",))
        x, y = JAY_L
        D["jaymark"].hide_render = False
        stand(jay, x, y, tower_yaw(x, y) + 6, "grin", t, 4, 0.12)
        sh = ramp(t, W("fails", 1) - 0.15, W("fails", 1) + 0.15) * (1 - ramp(t, W("fails", 2) + 0.2, W("fails", 2) + 0.5))
        jay.pose(armL=(30 * sh, 60 * sh), armR=(30 * sh, 60 * sh))
        set_head(jay, -105, 0, 8 * sh)
        tx, ty = TH0
        cam(S, t, sp["fails"][0], t_mb - 0.3, Vector((-8.6, -7.4, 5.2)), Vector((-1.6, -8.6, 5.0)), Vector((-6.2, 0.2, 3.6)), Vector((0.4, -3.0, 4.4)), lens=24)
        stand(toby, tx, ty, tower_yaw(tx, ty) - 10, "neutral", t, 1, 0.05)
        hood = toby.root.matrix_basis @ toby.hip.matrix_basis @ Vector((0, 0.5, 2.5))
        bp = toby_throws(t, [HOOD_TR], "R", 1.0, 0.45, [(hood, 0.78, 6.5, 0.45)])
        if t > HOOD_TR + 0.78: D["hoodsnow"].hide_render = False
        set_head(toby, 70 * ramp(t, HOOD_TR + 0.85, HOOD_TR + 1.15), 0)

    shot(sp["fails"][0], f1, "A", "'Into Jay.' Jay with a white puff mark on his back shrugs, grinning -> travel right: 'Into my hood.' Toby throws up, it loops and drops into his own hood; he doesn't react")

    def f2(S, t):                                         # 'Into the mailbox.' street-side: Toby left, mailbox right
        dusk_town(t, cheer=None, plan={"tw4": [7.9]}, skip=("jay", "tw3", "tw1", "tw2"))
        D["hoodsnow"].hide_render = False
        x, y = JAY_L
        stand(jay, x, y, tower_yaw(x, y) + 6, "grin", t, 4, 0.12)
        tx, ty = 2.6, 0.6
        cam(S, t, t_mb, sp["mailman"][0], Vector((2.4, 9.4, 5.0)), Vector((3.0, 8.8, 4.9)), Vector((4.6, 0.6, 3.4)), lens=24)
        cx, cy = camxy(S)
        stand(toby, tx, ty, cheat(tx, ty, MAILBOX.x, MAILBOX.y, cx, cy, 0.25), "neutral", t, 1, 0.05)
        tr = t_mb + 0.05
        toby_throws(t, [tr], "R", 1.0, 0.4, [(mb_mouth, 0.42, 1.6, 0.0)])
        mailbox_flap(t, tr + 0.42)
        lk = ramp(t, tr + 0.75, tr + 1.0)
        set_head(toby, lk * clamp(yaw_to(tx, ty, cx, cy) - math.degrees(toby.root.rotation_euler.z), -100, 100), 0)

    shot(t_mb, f2, "A", "'Into the mailbox.' over Toby's shoulder: it arcs into the mailbox mouth, the flap clanks shut; Toby turns his flat face to us")

    # ================= MAILMAN (next morning, Toby's front porch)
    t_take = W("mailman", 2) + 0.1

    def mailman(S, t):
        setmood("morning")
        D["mark1"].hide_render = False
        px, py = -12.0, -15.0
        mx, my = -7.9, -16.2
        cam(S, t, sp["mailman"][0], sp["mailman"][1], Vector((-3.6, -12.2, 5.4)), Vector((-4.0, -12.8, 5.3)),
            Vector((-10.2, -15.8, 3.9)), Vector((-10.0, -15.9, 4.1)), lens=24)
        cx, cy = camxy(S)
        stand(toby, px, py, cheat(px, py, mx, my, cx, cy, 0.4), "neutral", t, 1, 0.06, z=0.9)
        walk = ramp(t, W("mailman", 4) + 0.25, sp["mailman"][1] + 0.4)
        mxx = mx + 2.4 * walk
        yaw_m = cheat(mxx, my, px, py, cx, cy, 0.6) if walk < 0.05 else yaw_to(mxx, my, mxx + 4, my - 2)
        stand(mail, mxx, my, yaw_m, "happy", t, 2, 0.08)
        give = t < t_take
        if walk > 0.05:
            mail.walk(t * 1.6, 0.8)
        else:
            mail.pose(armR=(70 if give else lerp(70, 10, ramp(t, t_take, t_take + 0.3)), 6), armL=(6, 4),
                      head=(0, nod(t, W("mailman", 4) - 0.1, 16, 0.4), 0))
        reach = ramp(t, t_take - 0.45, t_take)
        toby.pose(armR=(lerp(6, 56, reach) if give else lerp(56, 40, ramp(t, t_take, t_take + 0.4)), 6), armL=(4, 4))
        if give:
            p = hand_c(mail, "R", 2.0) + Vector((0, 0, 0.55))
        else:
            p = hand_c(toby, "R", 2.0) + Vector((0, 0, 0.5))
        o = sb(); o.location = p
        place("stamp", p + Vector((0.18, -0.42, 0.12)), (0, 0, math.radians(yaw_to(p.x, p.y, cx, cy))))

    shot(sp["mailman"][0], mailman, "A", "Next morning, Toby's porch: the mailman holds out the snowball on his open palm (a stamp on it); Toby takes it, deadpan; the mailman nods and walks off. Water tower in the background")

    # ================= RECORD (morning, the line)
    t_mine2 = W("record", 6) - 0.1

    def rec1(S, t):                                       # 'Jay's record is the water tower.' Jay points up proudly -> tilt up to his old splat
        setmood("morning")
        x, y = JAY_L
        u = ease(clamp((t - (sp["record"][0] + 0.45)) / (W("record", 5) + 0.1 - sp["record"][0] - 0.45)))
        p = Vector((-2.6, -7.6, 3.4)).lerp(Vector((-3.2, -8.6, 2.4)), u)
        g = Vector((-5.4, 0.2, 4.8)).lerp(MARK1 + Vector((0, 0, 0.5)), u)
        C(S, p, g, lerp(24, 40, u))
        cx, cy = camxy(S)
        stand(jay, x, y, cheat(x, y, TW.x, TW.y, cx, cy, 0.5), "grin", t, 4, 0.08)
        aim_arm(jay, "R", MARK1)
        set_head(jay, 15, -20)
        x3, y3 = -10.4, -2.0
        stand(tw[3], x3, y3, cheat(x3, y3, TW.x, TW.y, cx, cy, 0.35), "grin", t, 6, 0.1)
        look_head(tw[3], MARK1, 0.8)

    shot(sp["record"][0], rec1, "A", "'Jay's record is the water tower.' (morning) Jay points up proudly, two townies look; slow tilt up the tower to his old white splat on the tank")

    FLAG3 = Vector((-2.6, -3.0)); FLAG4 = Vector((-2.6, -4.0))

    def tape_to(P0, P1):
        d = Vector((P1.x - P0.x, P1.y - P0.y, 0))
        place("tape", (P0.x, P0.y, 0.1), (0, 0, math.atan2(-d.x, d.y) + math.pi), scale=(1, max(0.01, d.length), 1))

    def rec2(S, t):                                       # 'Mine is minus three feet.' low angle at the line
        setmood("morning")
        cam(S, t, t_mine2, sp["record"][1], Vector((3.0, -0.6, 1.7)), Vector((2.6, -1.2, 1.8)), Vector((-4.6, -1.8, 2.7)), lens=22)
        cx, cy = camxy(S)
        tape_to(Vector((FLAG3.x, 0.05)), FLAG3)
        place("tcase", (FLAG3.x + 0.5, 0.4, 0.08), (0, 0, 0.3))
        place("flag", (FLAG3.x, FLAG3.y, 0.05), (0, 0, math.radians(yaw_to(FLAG3.x, FLAG3.y, cx, cy) + 90)))
        x, y = -3.0, -4.5
        stand(toby, x, y, cheat(x, y, cx, cy, cx, cy, 0.0), "neutral", t, 1, 0.05)
        set_head(toby, 0, 6)
        jx, jy = -6.6, -1.8
        stand(jay, jx, jy, cheat(jx, jy, BOARD.x, BOARD.y, cx, cy, 0.4), "grin", t, 4, 0.1)
        aim_arm(jay, "R", Vector((BOARD.x, BOARD.y, 1.9)))
        set_head(jay, 20, 10)

    shot(t_mine2, rec2, "A", "'Mine is minus three feet.' low at the line: the record board (Jay's snowball at the top by a tiny tower, Toby's BELOW the ground line), Jay points at it; the tape runs BACKWARDS from the line to a little flag, Toby stands by it, deadpan")

    # ================= TRAIN (backyard, dusk)
    r2 = Y["refrain2"]
    TY0 = Vector((BX - 3.2, -9.2))

    def yard(mood="yarddusk"):
        setmood(mood)

    def train(S, t):
        yard("yarddusk")
        x, y = TY0
        cam(S, t, sp["train"][0], r2[1] - 0.1, Vector((BX + 4.6, -15.2, 5.4)), Vector((BX + 3.8, -14.4, 5.2)), Vector((BX - 3.4, -6.0, 3.8)), lens=24)
        cx, cy = camxy(S)
        stand(toby, x, y, cheat(x, y, BX + 16, -2, cx, cy, 0.45), "determined", t, 1, 0.05)
        t0 = sp["train"][0]
        if t < t0 + 0.4:                                   # pulls the beanie down
            u = math.sin(math.pi * clamp((t - t0 + 0.05) / 0.45))
            toby.pose(armL=(150 * u, 30), armR=(150 * u, 30), head=(0, 10 * u, 0))
        elif t < r2[0] - 0.55:                             # cracks the knuckles (hands together in front)
            k = 3 * math.sin(t * 40)
            toby.pose(armL=(78 + k, -28), armR=(78 - k, -28), head=(0, 6, 0))
        else:
            toby_throws(t, [r2[0]], "R", 0.9, 0.0, [(Vector((x - 4.0, y - 22.0, 2.0)), 0.9, 7.0, 0.0)])
            if t < r2[0] - 0.4: hand_ball(toby, "R")
        set_head(toby, 0, 4)

    shot(sp["train"][0], train, "B", "'So I trained.' backyard at dusk: Toby pulls his beanie down, cracks his knuckles by a pyramid of snowballs; YEET 1: he aims at the target on the garage - it flies over the fence")

    def r2b(S, t):                                        # lunge throw
        yard("yarddusk")
        x, y = BX + 2.0, -10.0
        C(S, Vector((x - 5.6, y - 5.2, 3.6)) + Vector((0.4 * (t - r2[1]), 0, 0)), Vector((x + 0.4, y + 0.5, 2.6)), 24)
        cx, cy = camxy(S)
        stand(toby, x, y, yaw_to(x, y, cx, cy) + 35, "determined", t, 1, 0.0)
        toby_throws(t, [r2[1]], "R", 0.5, 0.0, [(Vector((x + 7, y - 6, 0.3)), 0.5, 1.5, 0.9)])
        toby.lgL.rotation_euler = (math.radians(-55), 0, 0); toby.lgR.rotation_euler = (math.radians(35), 0, 0)
        toby.hip.location = (0, 0, 2.0 - 0.55)
        set_head(toby, 0, 0)

    shot(r2[1] - 0.12, r2b, "B", "REFRAIN 2: YEET 2 throws in a lunge")

    def r2c(S, t):                                        # trampoline mid-bounce
        yard("yarddusk")
        TR = D["tramp"]
        b = abs(math.sin((t - r2[2] + 0.12) * 6.5))
        C(S, Vector((TR.x + 6.5, TR.y - 6.0, 4.0)), Vector((TR.x, TR.y, 4.6)), 24)
        cx, cy = camxy(S)
        stand(toby, TR.x, TR.y, cheat(TR.x, TR.y, BX + 16, -2, cx, cy, 0.5), "determined", t, 1, 0.0, z=2.25 + 2.6 * b)
        toby_throws(t, [r2[2]], "R", 0.5, 0.0, [(Vector((TR.x - 6, TR.y - 4, 0.3)), 0.5, 2.0, 0.0)])
        toby.lgL.rotation_euler = (math.radians(-20 * b), 0, 0); toby.lgR.rotation_euler = (math.radians(15 * b), 0, 0)
        set_head(toby, 0, -6)

    shot(r2[2] - 0.1, r2c, "B", "REFRAIN 2: YEET 3 on the trampoline, mid-bounce")

    def r2d(S, t):                                        # night, porch light: milk-jug throw, then throw #1000 goes UP
        yard("yardnight")
        x, y = BX + 5.0, -6.6
        cam(S, t, r2[3] - 0.1, sp["refrain2"][1], Vector((x - 6.0, y + 2.4, 2.7)), Vector((x - 5.6, y + 2.2, 2.6)), Vector((x + 0.2, y, 5.0)), lens=24)
        cx, cy = camxy(S)
        stand(toby, x, y, yaw_to(x, y, cx, cy) + 25, "determined", t, 1, 0.0)
        bp = toby_throws(t, [r2[3], r2[4]], "R", 0.5, 0.0, [(Vector((x - 1.5, y - 2.2, 0.3)), 0.3, 0.5, 0.8), (Vector((x - 2.0, y - 20, 40.0)), 1.6, 6.0, 0.0)])
        h = hand_c(toby, "R", 2.0)
        place("jug", h + Vector((0, 0, -0.2)), (0, 0, 0.4 + 0.3 * math.sin(t * 13)), scale=0.75)
        if bp is not None and t > r2[4]:
            look_head(toby, bp, 0.8)
        else:
            set_head(toby, 0, -4)

    shot(r2[3] - 0.1, r2d, "B", "REFRAIN 2 at night under the porch light: YEET 4 with a milk jug tied to his wrist (plop), YEET 5 = throw number one thousand finally goes UP, out of frame")

    # ================= TRAINING
    t_cof = W("training", 9)                              # 'coffee.'

    def tally(S, t):
        yard("yardnight")
        G0 = BX + 12.0
        cam(S, t, sp["training"][0], t_cof - 0.95, Vector((BX + 4.0, -14.6, 5.2)), Vector((BX + 6.8, -15.4, 5.0)),
            Vector((G0 + 6.0, -2.4, 3.4)), Vector((G0 + 8.0, -2.4, 3.6)), lens=22)
        x, y = BX + 8.4, -9.4
        cx, cy = camxy(S)
        stand(toby, x, y, yaw_to(x, y, G0 + 4.5, -2.0), "determined", t, 1, 0.0)
        trs = [sp["training"][0] + 0.15 + 0.5 * k for k in range(4)]
        tg = [(Vector((G0 + 4.5 + dx, -2.5, 3.3 + dz)), 0.45, 1.0, 0.6) for dx, dz in ((0.3, 0.2), (-1.8, 1.5), (2.5, -0.8), (0.0, 0.0))]
        toby_throws(t, trs, "R", 0.6, 0.0, tg)

    shot(sp["training"][0], tally, "B", "'A thousand throws a day.' night: truck along the garage wall full of chalk tally marks, wet mittens drying on the porch rail; Toby keeps throwing at the target behind")

    def kitchen(S, t):
        setmood("kitchen")
        D["room"] = "KIT"
        tb = D["ktable"]
        cam(S, t, t_cof - 0.95, sp["training"][1], Vector((BX - 8.6, 9.8, 5.0)), Vector((BX - 8.0, 9.0, 4.8)),
            Vector((BX - 1.6, 1.2, 3.8)), Vector((BX - 1.8, 0.8, 3.6)), lens=22)
        cx, cy = camxy(S)
        dad.sit(BX - 0.2, 2.6, -90, seat=1.8, armL=(4, 4), armR=(62, -8), head=(0, 8, 0))
        mug = Vector((BX - 1.65, 2.75, 2.82))
        place("dmug", mug, (0, 0, math.radians(90)))
        tr = t_cof - 0.62
        lk1 = ramp(t, t_cof + 0.05, t_cof + 0.3); lk2 = ramp(t, t_cof + 0.55, t_cof + 0.85)
        dad.face("neutral" if t < t_cof + 0.05 else ("shocked" if t < t_cof + 0.5 else "neutral"))
        hy = lerp(0, 0, lk1) + lk2 * -70
        set_head(dad, lerp(0, 0, lk1) + hy, 8 + 22 * lk1 * (1 - lk2))
        # Toby outside in the yard, arm still up
        x, y = BX - 3.0, -8.6
        stand(toby, x, y, yaw_to(x, y, BX - 2, 0), "neutral", t, 1, 0.03)
        hold = t > tr + 0.1
        toby_throws(t, [tr], "R", 1.0, 0.3, [(mug + Vector((0, 0, 0.62)), 0.62, 1.35, 0.0)])
        if t > tr + 0.25: toby.pose(armR=(150, 10), armL=(6, 4))
        if t >= t_cof:
            u = (t - t_cof) / 0.45
            if u < 1:
                for i in range(6):
                    a = i * 1.05
                    o = place(f"drop{i}", mug + Vector((math.cos(a) * (0.3 + 0.9 * u), math.sin(a) * (0.3 + 0.9 * u), 0.75 + 1.4 * u - 3.4 * u * u)))
            place("spill", mug + Vector((0.55, 0.2, -0.03)), (0, 0, 0), scale=(ramp(t, t_cof, t_cof + 0.3), ramp(t, t_cof, t_cof + 0.3) * 0.7, 1))
            o = sb(); o.location = mug + Vector((0, 0, 0.62)); o.scale = (0.9, 0.9, 0.55)

    shot(t_cof - 0.95, kitchen, "B", "'One landed in Dad's coffee.' the kitchen at night: Dad at the table by the open window, a snowball drops in through the window into his mug - plop, splash on the table; Dad looks at the mug, then out at Toby (arm still up)")

    # ================= NIGHT: High Throw Night = shooting star night (same street, full event)
    r3 = Y["refrain3"]
    t_jay = W("night", 3)                                 # 'Jay'
    JTR = t_jay - 0.12; JHIT = W("night", 6) + 0.02       # Jay's release / splat on 'tower.'
    D["hits"][("jay", JTR)] = (MARK2 + Vector((0, -0.3, 0)), JHIT - JTR, 9.0, 3.4)
    MUGS = ["tw5", "tw2", "tw9", "tw7", "tw13", "tw6"]

    def night_town(t, cheer=None, plan=None, skip=(), rows=True, line=True, look=None, up=0.0, mugs=True):
        setmood("night")
        if t >= JHIT: D["mark2"].hide_render = False
        if line: line_throwers(t, plan or {}, cheer=cheer, skip=("tw1",) + tuple(skip), look=look)
        if rows:
            people(t, {k: v for k, v in ROW1.items() if k not in skip}, cheer=cheer, look=look, mugs=MUGS if mugs else (), up=up)
            people(t, {k: v for k, v in ROW2.items() if k not in skip}, cheer=cheer, look=look, mugs=MUGS if mugs else (), seed=3, up=up)
            people(t, {k: v for k, v in ROW3.items() if k not in skip}, cheer=cheer, look=look, mugs=MUGS if mugs else (), seed=5, up=up)
        if "judge" not in skip: judge_at(t, -11.2, 2.6)
        if "gma" not in skip: gma_bench(t, look_up=True)
        if "tw1" not in skip:
            stand(tw[1], LINE["tw1"][0], LINE["tw1"][1], tower_yaw(*LINE["tw1"]), None, t, 2, 0.2)

    def n1(S, t):                                         # wide: the event; a townie points at a shooting star; Jay splats the tower
        night_town(t, cheer=JHIT + 0.1, plan={"jay": [JTR]})
        cam(S, t, sp["night"][0], t_again, Vector((-2.6, -17.8, 10.2)), Vector((-1.6, -14.6, 9.2)),
            Vector((1.0, 24.0, 10.0)), Vector((2.6, 38.0, 16.5)), lens=24, k=0.4)
        x, y = TOBY_L
        stand(toby, x, y, tower_yaw(x, y) - 6, "neutral", t, 1, 0.05)
        toby.pose(armR=(62 + 4 * math.sin(t * 50), 12), armL=(8, 6))
        crumbs(t, sp["night"][0], hand_ball(toby, "R", 1.0), 0.6, 0.7, 5)
        small_streaks(t, [(18.85, -0.7, 0.8, -0.1, 0.62, 0.75), (20.7, 0.6, 0.85, 0.95, 0.7, 0.55)])
        # a townie points up at the first streak
        if 18.9 < t < 20.0:
            pp = sky_point(S, -0.4, 0.72)
            aim_arm(tw[8], "R", pp); look_head(tw[8], pp, 0.9)

    shot(sp["night"][0], n1, "A", "SHOOTING STAR NIGHT wide (crane): the whole town at the line under string lights + the wordless banner, mugs, a townie points at a streak; Jay throws - splat on the tank next to his old mark, the crowd cheers; Grandma on her bench watching the sky")

    t_again = W("night", 7) - 0.06

    def toby_r3_tgts():
        hood7 = tw[7].root.matrix_basis @ tw[7].hip.matrix_basis @ Vector((0, 0.5, 2.5))
        top = toby.root.matrix_basis @ Vector((0, 0, 6.15))
        return [(hood7, 0.55, 3.0, 0.5), (Vector((TABLE.x - 0.4, TABLE.y, 2.9)), 0.32, 1.0, 0.8),
                (Vector((BOARD.x + 0.4, BOARD.y - 0.6, 3.6)), 0.3, 0.9, 0.9), (Vector((-1.0, 6.0, 0.4)), 0.35, 0.8, 0.0),
                (top, 24.45 - r3[4], 36.0, 0.0)]

    def r3_toby(t, k=0.42):
        tg = toby_r3_tgts()
        bp = toby_throws(t, list(r3), "R", k, 0.3, tg, other=(20, 8))
        if t > r3[0] + 0.55: D["tw7hood"].hide_render = False
        u = (t - (r3[1] + 0.32)) / 0.5
        if 0 <= u < 1:
            for i, (c, p) in enumerate(D["cups"]):
                c.rotation_euler = (math.radians(14 * math.sin(u * 20 + i) * (1 - u)), math.radians(10 * math.sin(u * 17 + 2 * i) * (1 - u)), 0)
        return bp

    def n3(S, t):                                         # 'Again.' medium from the front; YEET 1 backwards into a townie's hood
        night_town(t, skip=("tw6", "tw10"))
        x, y = TOBY_L
        cam(S, t, t_again, r3[1] - 0.12, Vector((0.6, 6.0, 5.0)), Vector((0.2, 5.2, 4.9)), Vector((-1.2, -2.0, 3.8)), lens=24)
        cx, cy = camxy(S)
        stand(toby, x, y, cheat(x, y, TW.x, TW.y, cx, cy, 0.5), "neutral", t, 1, 0.05)
        if t < r3[0] - 0.32:
            toby.pose(armR=(62 + 4 * math.sin(t * 50), 12), armL=(8, 6))
            crumbs(t, t_again - 0.1, hand_ball(toby, "R", 1.0), 0.6, 0.8, 6)
        else:
            r3_toby(t)
        set_head(toby, 0, 2)
        if t > r3[0] + 0.55:
            c = tw[7]; set_head(c, 0, 25); c.face("shocked")

    shot(t_again, n3, "A", "'Again.' Toby from the front, squeezed snowball, crumbs, flat face; YEET 1 flies BACKWARDS and drops softly into a townie's hood")

    def r3b(S, t):                                        # wide from the front: table / board / crowd looks away / straight UP
        night_town(t, skip=())
        up = ramp(t, r3[4] + 0.08, r3[4] + 0.4)
        away = ramp(t, r3[3] - 0.05, r3[3] + 0.12) * (1 - up)
        for k_, (x_, y_) in list(ROW1.items()) + list(ROW2.items()) + list(ROW3.items()):
            c = who(k_)
            if away > 0: set_head(c, (70 if x_ > 0 else -70) * away, 10 * away); c.face("sideeye" if away > 0.5 else c.name and "happy")
            if up > 0: set_head(c, 0, -50 * up)
        x, y = TOBY_L
        g0 = Vector((-0.6, -3.2, 2.4)); bp = None
        stand(toby, x, y, cheat(x, y, TW.x, TW.y, 1.0, 14.0, 0.4), "neutral", t, 1, 0.05)
        bp = r3_toby(t)
        g = g0 if (bp is None or t < r3[4]) else g0.lerp(bp, ease(ramp(t, r3[4], r3[4] + 0.3)) * 0.85)
        C(S, Vector((0.8, 10.4, 9.0)) + Vector((0, 0, -1.0 * up)), g, 20)
        set_head(toby, 0, -40 * up)

    shot(r3[1] - 0.12, r3b, "A", "REFRAIN 3 wide from the front: YEET 2 into the cocoa table (cups wobble), 3 into the record board, 4 - the crowd looks away, 5 - his hardest one goes STRAIGHT UP, heads tilt up")

    # ================= HAT
    T_LAND = 24.45

    def hat(S, t):
        night_town(t, skip=("judge",), up=0.0)
        x, y = TOBY_L
        stand(toby, x, y, cheat(x, y, TW.x, TW.y, -4.0, 4.0, 0.55), "neutral", t, 1, 0.03)
        bp = r3_toby(t)
        toby.pose(armL=(8, 6), armR=(8, 6))
        frozen = t < T_LAND + 0.1
        for k_, (x_, y_) in list(ROW1.items()) + list(ROW2.items()) + list(ROW3.items()):
            c = who(k_)
            set_head(c, 0, -55 if t < 24.0 else lerp(-55, 10, ramp(t, 24.0, T_LAND)))
            if k_ in MUGS: hold_mug(c, MUGS.index(k_), "R", 95)
        head = toby.root.matrix_basis @ Vector((0, 0, 5.6))
        if bp is not None and bp.z > 10:
            h_ = D["ghalo"]; h_.hide_render = False; h_.location = bp
            k_ = 0.012 * (S.camera.matrix_basis.translation - bp).length; h_.scale = (k_, k_, k_)
        yz = toby.root.rotation_euler.z
        f3 = Vector((math.sin(yz), -math.cos(yz), 0))
        base = Vector((x, y, 0))
        lowp = base + f3 * 3.6 + Vector((0, 0, 3.0)) + Vector((0, 0, 0.1 * (t - 23.11)))
        lowg = base - f3 * 2.0 + Vector((0, 0, 11.0))
        cup = base + f3 * 3.3 + Vector((0, 0, 5.3))
        if t < T_LAND + 0.1:
            C(S, lowp, lowg, 22)
        else:
            k = ease(ramp(t, T_LAND + 0.1, T_LAND + 0.6))
            C(S, lowp.lerp(cup, k), lowg.lerp(head + Vector((0, 0, 0.45)), k), lerp(22, 30, k))
        lk = 1.0 - ease(ramp(t, T_LAND + 0.15, T_LAND + 0.35))
        set_head(toby, 0, -45 * lk * ease(ramp(t, 23.11, 23.4)) if t > 23.11 else 0)
        if t >= T_LAND:
            D["hatsnow"].hide_render = False
            puff(t, T_LAND, toby.root.matrix_basis @ Vector((0, 0, 6.3)), 0.6, 0.5, 0.4)
            D["hatsnow"].scale = (1, 1, 1 + 0.15 * math.sin(clamp((t - T_LAND) / 0.3) * math.pi))

    shot(sp["hat"][0], hat, "A", "'My best throw came down on my hat.' low angle up: Toby's upturned face at the bottom of frame, a small dot against the stars comes straight DOWN onto him - soft poff on his beanie; he lowers his flat face, push in (punchline CU); crowd frozen, mugs halfway")

    # ================= NEW RECORD
    def newrec(S, t):
        night_town(t, skip=("judge", "tw6", "tw10", "tw5", "tw9", "tw12", "tw0", "tw13", "tw2"), up=0.0)
        D["hatsnow"].hide_render = False
        t0 = sp["newrecord"][0]
        cam(S, t, t0, sp["newrecord"][1], Vector((-6.2, 2.8, 3.4)), Vector((-7.0, 0.8, 3.0)), Vector((-2.0, -2.4, 2.6)), Vector((-4.4, -4.8, 4.8)), lens=22, k=0.35)
        cx, cy = camxy(S)
        u = ramp(t, t0 + 0.1, W("newrecord", 2) + 0.2)
        jy = lerp(-0.3, -4.5, u)
        stand(jay, -0.2, jy, yaw_to(-0.2, jy, -0.2, 4.0) + 20, "grin", t, 4, 0.0)
        mv = 1.0 if 0 < u < 1 else 0.0
        jay.pose(armL=(20, 4), armR=(48, 10), legL=14 * math.sin(t * 11) * mv, legR=-14 * math.sin(t * 11) * mv, head=(25, 12, 0))
        cp = hand_c(jay, "R", 2.1)
        tape_to(Vector((-2.6, 0.05)), Vector((-2.6, cp.y)))
        place("tcase", (-2.3, cp.y - 0.1, 0.08), (0, 0, 0.3))
        fl = FLAG3 if u < 0.98 else FLAG4
        place("flag", (fl.x, fl.y, 0.05), (0, 0, math.radians(yaw_to(fl.x, fl.y, cx, cy) + 90)))
        x, y = -5.0, -5.0
        stand(toby, x, y, yaw_to(x, y, cx, cy), "neutral", t, 1, 0.02)
        set_head(toby, 0, -4)
        judge_at(t, 4.6, -2.0, write=True)
        set_head(judge, -30, 20)
        small_streaks(t, [(26.35, -0.35, 0.7, 0.6, 0.5, 0.8)])

    shot(sp["newrecord"][0], newrec, "A", "'New record. Minus four feet.' Jay pulls the tape from the line BACKWARDS past the old flag, the judge writes it down; drift to Toby, snow on his beanie, flat face - a shooting star streaks behind him, nobody notices")

    # ================= GRANDMA (the turn)
    GM = Vector((3.4, -1.8))                              # where Grandma stands (Toby's right)
    W0 = Vector((-0.6, -1.4, 3.9))                        # wrist of the close-up hand

    def gma_open(S, t):                                   # (a) medium two-shot, slightly low, warm light: she opens his fist
        night_town(t, skip=("tw2", "tw1", "gma"), up=0.0)
        D["hatsnow"].hide_render = False
        t0 = sp["grandma"][0]
        cam(S, t, t0, t_g2, Vector((1.0, 7.4, 3.2)), Vector((1.1, 6.7, 3.3)), Vector((1.0, -1.4, 4.4)), Vector((1.0, -1.4, 4.6)), lens=22)
        cx, cy = camxy(S)
        x, y = TOBY_L
        walk = ease(ramp(t, t0 - 0.2, t0 + 0.35))
        gx, gy = GM.x - 0.4 + 1.2 * (1 - walk), GM.y
        stand(gma, gx, gy, cheat(gx, gy, x, y, cx, cy, 0.5), "smug", t, 7, 0.04)
        stand(toby, x, y, cheat(x, y, gx, gy, cx, cy, 0.5), "neutral", t, 1, 0.03)
        warm_on(gma.head_pos() + Vector((0.4, 3.0, 1.4)), 1100.0)
        t_open = W("grandma", 1) + 0.05                   # 'opened'
        t_new = W("grandma", 3) + 0.1                     # after 'fist.'
        # Toby holds his squeezed fist out toward her, then turns it palm up
        up = ease(ramp(t, t_open, t_open + 0.35))
        toby.pose(armR=(lerp(52, 44, up), lerp(-6, 4, up)), armL=(8, 6))
        hp = hand_c(toby, "R", 1.68)
        set_head(toby, *head_to(toby, hp.lerp(gma.head_pos(), ramp(t, t_open + 0.4, t_new)), 0.8)[:2])
        # Grandma takes the fist in both hands (beside it, not through it)
        reach = ease(ramp(t, t0 + 0.05, t_open)) * (1 - ease(ramp(t, t_new + 0.45, t_new + 0.75)))
        d = Vector((hp.x - gx, hp.y - gy, 0)).normalized(); L = Vector((-d.y, d.x, 0))
        shz = gma.root.matrix_basis @ Vector((0, 0, 3.95))
        rest = shz + Vector((0, 0, -2.2))
        aim_arm(gma, "L", rest.lerp(hp + L * 1.05 + Vector((0, 0, -0.15)), reach))
        give = ease(ramp(t, t_new, t_new + 0.4))
        tgtR = hp - L * 1.05 + Vector((0, 0, -0.15))
        tgtR2 = hp + Vector((0, 0, 1.3)) - d * 0.9
        aim_arm(gma, "R", rest.lerp(tgtR.lerp(tgtR2, give), max(reach, give * (1 - ease(ramp(t, t_new + 0.5, t_new + 0.75))))))
        set_head(gma, *head_to(gma, hp if t < t_new + 0.3 else toby.head_pos(), 0.7)[:2])
        top = hp + Vector((0, 0, 0.62))
        if t < t_open + 0.1:                              # squeezed fist: squashed snow + crumbs
            o = sb(); o.location = hp + Vector((0, 0, 0.15)); o.scale = (1.15, 0.8, 0.8)
            crumbs(t, t0 - 0.2, hp, 0.55, 0.8, 7)
        elif t < t_open + 0.6:                            # the crushed lump falls out
            u = (t - t_open - 0.1) / 0.5
            place("lump", hp + Vector((0, 0, -4.2 * u * u)), (0.3, 0.2, u * 3))
            if u > 0.85: puff(t, t_open + 0.52, Vector((hp.x, hp.y, 0.2)), 0.5)
        if t >= t_new:                                    # the fresh LOOSE snowball: from her hand onto his palm
            o = sb()
            hr = hand_c(gma, "R", 2.0) + Vector((0, 0, 0.55))
            o.location = hr if t < t_new + 0.42 else top

    def warm_on(p, e=650.0):
        w = D["warm"]; w.location = p; w.data.energy = e

    shot(sp["grandma"][0], gma_open, "A", "THE TURN (a): medium two-shot, slightly low, warm light on her face - Grandma (calm, knowing smile) takes Toby's squeezed fist in both hands and opens it; the crushed lump falls out; she lays a fresh, LOOSE snowball on his open palm")

    t_g2 = W("grandma", 4) - 0.1                          # 'She'

    def toby_palm(t, ball=True):
        toby.pose(armR=(26, 16), armL=(8, 6))
        if ball:
            o = sb(); o.location = hand_c(toby, "R", 1.68) + Vector((0, 0, 0.66))

    t_pt = W("grandma", 9) - 0.12                         # 'catch'

    def gma_face(S, t):                                   # (b) MCU of HER face: wise, soft smile, eyes up; her arm starts to rise
        gma_line(S, t, mcu=True)

    def gma_line(S, t, mcu=False):                        # (c) two-shot: she points up and steps back; Toby looks from her finger to the sky
        night_town(t, skip=("tw2", "tw1"), up=0.0)
        D["hatsnow"].hide_render = False
        cam(S, t, t_pt, sp["grandma"][1], Vector((1.3, 7.6, 3.4)), Vector((1.2, 7.1, 3.5)), Vector((1.2, -1.4, 5.3)), Vector((1.2, -1.4, 5.8)), lens=22)
        cx, cy = camxy(S)
        x, y = TOBY_L
        step = ease(ramp(t, W("grandma", 9) - 0.05, sp["grandma"][1] + 0.3))
        gx, gy = GM.x + 0.9 * step, GM.y - 0.7 * step
        if mcu:
            hp_ = Vector((GM.x, GM.y, 4.66))
            C(S, hp_ + Vector((-1.1, 4.2, -0.8)) + Vector((0.08, -0.12, 0.05)) * (t - t_g2), hp_ + Vector((0, 0, 0.45)), 30)
            cx, cy = camxy(S)
        stand(gma, gx, gy, cheat(gx, gy, x, y, cx, cy, 0.6), "happy" if mcu else "smug", t, 7, 0.03)
        warm_on(gma.head_pos() + Vector((0.4, 3.0, 1.4)), 500.0)
        pt = ease(ramp(t, W("grandma", 6) - 0.1, W("grandma", 8) + 0.05))
        gma.pose(armL=(10, 6), armR=(8, 6))
        if pt > 0:
            sh = gma.root.matrix_basis @ Vector((-1.5, 0, 3.95))
            aim_arm(gma, "L", (sh + Vector((0, -2.0, -1.5))).lerp(sh + Vector((0.3, 0.6, 4.0)), pt))
        set_head(gma, -20 * (1 - pt) if not mcu else 8, -25 * pt if not mcu else -22)
        stand(toby, x, y, cheat(x, y, gx, gy, cx, cy, 0.6), "neutral", t, 1, 0.03)
        toby_palm(t)
        tip = hand_c(gma, "L", 2.2)
        lk = ramp(t, W("grandma", 7), W("grandma", 9))
        tg = Vector(gma.head_pos()).lerp(tip, ramp(t, t_g2 + 0.3, W("grandma", 7))).lerp(Vector((x + 1, y + 6, 40)), lk)
        look_head(toby, tg, 1.0)
        small_streaks(t, [(29.55, -0.6, 0.85, 0.1, 0.7, 0.7), (30.1, 0.5, 0.9, 0.95, 0.72, 0.5)])

    shot(t_g2, gma_face, "A", "THE TURN (b): medium close-up of Grandma's FACE - 'She said, let the sky...' - wise, soft smile, eyes up; her arm starts to rise into frame")
    shot(t_pt, gma_line, "A", "THE TURN (c): two-shot, low - '...catch it.' Grandma points one finger up at the shooting stars and steps back; Toby, loose snowball on his open palm, looks from her finger to the sky")

    # ================= REFRAIN 4: THE throw (open hand, looking at the sky)
    r4 = Y["refrain4"]
    TOSS = r4[3] - 0.04

    def hero_path():
        return [(TOSS, D["toss0"]), (r4[4] + 0.2, Vector((-0.4, 2.0, 13.0))), (W("past", 3), Vector((2.0, 40.0, 33.6))),
                (W("past", 6), Vector((6.0, 75.0, 68.0))), (W("past", 10), Vector((13.0, 140.0, 118.0))), (IGN_T, IGN)]

    def hero_pos(t):
        K = hero_path()
        if t <= K[0][0]: return K[0][1]
        if t >= K[-1][0]: return K[-1][1]
        for i in range(len(K) - 1):
            (ta, pa), (tb, pb) = K[i], K[i + 1]
            if ta <= t <= tb:
                u = (t - ta) / (tb - ta)
                m0 = (pb - K[i - 1][1]) / (tb - K[i - 1][0]) * (tb - ta) if i > 0 else (pb - pa)
                m1 = (K[i + 2][1] - pa) / (K[i + 2][0] - ta) * (tb - ta) if i + 2 < len(K) else (pb - pa)
                h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
                return pa * h00 + m0 * h10 + pb * h01 + m1 * h11
        return K[-1][1]

    D["hero_pos"] = hero_pos

    def glow_ball(S, t, p, base=0.012, core=True):
        """Toby's ball after the toss: glowing core + halo with a constant apparent size."""
        d = (S.camera.matrix_basis.translation - p).length
        g = D["gball"]; g.hide_render = not core; g.location = p
        h = D["ghalo"]; h.hide_render = False; h.location = p
        k = max(0.5, d * base); h.scale = (k, k, k)
        if d > 30: g.scale = (d * 0.006 / 0.42 + 1,) * 3

    def r4a(S, t):                                        # low: open palm + loose snowball, his face beyond relaxes, looks UP
        night_town(t, skip=("tw2", "tw1", "gma"), up=0.0)
        D["hatsnow"].hide_render = False
        x, y = TOBY_L
        gx, gy = GM.x + 0.9, GM.y - 0.7
        stand(gma, gx, gy, tower_yaw(gx, gy) - 40, "smug", t, 7, 0.05); set_head(gma, 0, -30)
        hold_thermos(gma)
        stand(toby, x, y, yaw_to(x, y, x + 0.6, y + 6.0), "neutral" if t < r4[1] - 0.05 else "happy", t, 1, 0.02)
        toby.pose(armR=(70, 6), armL=(8, 6))
        hp = hand_c(toby, "R", 1.68)
        o = sb(); o.location = hp + Vector((0, 0, 0.62))
        hd = toby.head_pos()
        dt = t - r4[0]
        C(S, hp + Vector((0.3, 2.6, -1.0)) + Vector((0.1 * dt, 0.1 * dt, 0.25 * dt)), hp.lerp(hd, 0.55) + Vector((0, 0, 1.2)), 22)
        look = ramp(t, r4[1] - 0.12, r4[1] + 0.15)
        set_head(toby, 0, lerp(10, -48, look))

    def hold_thermos(c):
        c.pose(armL=(55, -6), armR=(10, 6))
        h = hand_c(c, "L", 1.95)
        place("thermos", h + Vector((0, 0, -0.55)), (0, 0, 0))

    shot(r4[0] - 0.02, r4a, "A", "REFRAIN 4 (low): Toby's open palm, the loose snowball resting on it, stars above; he looks UP at the sky, face relaxed for the first time")

    def r4b(S, t):                                        # side, low heroic: slow loose open-hand toss, sparkle, it rises past the lights
        night_town(t, skip=("tw2", "tw1", "gma", "tw3"), up=0.0)
        D["hatsnow"].hide_render = False
        x, y = TOBY_L
        gx, gy = GM.x + 0.9, GM.y - 0.7
        stand(gma, gx, gy, tower_yaw(gx, gy) - 40, "smug", t, 7, 0.05); set_head(gma, 0, -40)
        hold_thermos(gma)
        stand(toby, x, y, tower_yaw(x, y) + 20, "happy", t, 1, 0.0)
        throw_pose(toby, t, [TOSS], "R", 1.0, style="toss")
        set_head(toby, 0, -45)
        up = ramp(t, TOSS + 0.05, TOSS + 0.4)
        for k_, (x_, y_) in list(ROW1.items()) + list(ROW2.items()) + list(ROW3.items()):
            set_head(who(k_), 0, -50 * up)
        if t < TOSS:
            o = sb(); o.location = hand_c(toby, "R", 1.68) + Vector((0, 0, 0.62))
            p = o.location
        else:
            p = hero_pos(t); glow_ball(S, t, p, 0.01)
            sparkle(t, TOSS, D["toss0"], 0.5, 1.4, S, 7, 4)
        g0 = Vector((x, y, 5.6))
        g = g0.lerp(p, 0.75 * ease(ramp(t, TOSS, sp["refrain4"][1])))
        C(S, Vector((x + 6.6, y + 2.8, 2.0)), g, 22)

    shot(r4[2] - 0.1, r4b, "A", "REFRAIN 4 (side, low): one slow, loose, open-hand toss - no squeeze, no crumbs; it leaves his fingertips with a tiny sparkle and rises past the string lights; heads tilt up")

    # ================= PAST
    def past1(S, t):                                      # 'Past the water tower.' from between the heads, low: it rises past the tank and over the roof
        night_town(t, skip=("tw2", "tw1", "gma"), up=45.0, look=None)
        D["hatsnow"].hide_render = False
        x, y = TOBY_L
        stand(toby, x, y, tower_yaw(x, y), "happy", t, 1, 0.0); set_head(toby, 0, -48)
        gx, gy = GM.x + 0.9, GM.y - 0.7
        stand(gma, gx, gy, tower_yaw(gx, gy), "smug", t, 7, 0.05); set_head(gma, 0, -40)
        for k_ in LINE:
            if k_ != "tw1": set_head(who(k_), 0, -45)
        p = hero_pos(t)
        cam(S, t, sp["past"][0], W("past", 4) - 0.1, Vector((-0.6, -6.6, 4.6)), Vector((-0.3, -6.2, 4.4)), Vector((1.2, 30.0, 24.0)), Vector((2.0, 40.0, 29.0)), lens=30)
        glow_ball(S, t, p, 0.012)
        sparkle(t, sp["past"][0] + 0.6, p, 0.5, 1.6, S, 5, 9)

    shot(sp["past"][0], past1, "A", "'Past the water tower.' low, between the heads of the crowd looking up: the glowing snowball rises past Jay's two splats and over the top of the tower")

    def past2(S, t):                                      # 'Past the clouds.' at cloud level: it punches through, glowing
        setmood("night")
        p = hero_pos(t)
        place("clouds", (8.0, 82.0, 69.5))
        cam(S, t, W("past", 4) - 0.1, W("past", 7) - 0.1, Vector((-18.0, 50.0, 63.0)), Vector((-16.0, 52.0, 64.0)), Vector((5.0, 75.0, 67.0)), Vector((7.0, 78.0, 72.0)), lens=26)
        glow_ball(S, t, p, 0.03)
        puff(t, W("past", 6) - 0.02, Vector((6.0, 75.0, 68.0)), 3.4, 0.6, 0.0)
        sparkle(t, W("past", 6) - 0.05, Vector((6.0, 75.0, 68.0)), 0.7, 5.0, S, 8, 12)

    shot(W("past", 4) - 0.1, past2, "A", "'Past the clouds.' at cloud level, stars above: the glowing ball punches through a thin cloud layer (puff + sparkles)")

    def past3(S, t):                                      # 'It never came down.' the crowd waits; Jay holds out his mitt; Grandma sips, smiling
        night_town(t, skip=("tw2", "tw1", "gma", "jay"), up=50.0)
        D["hatsnow"].hide_render = False
        x, y = TOBY_L
        cam(S, t, W("past", 7) - 0.1, sp["past"][1], Vector((0.2, 7.6, 10.2)), Vector((-0.2, 6.8, 9.6)), Vector((-1.6, -2.4, 3.8)), lens=22)
        stand(toby, x, y, tower_yaw(x, y), "happy", t, 1, 0.0); set_head(toby, 0, -50)
        jx, jy = JAY_L
        stand(jay, jx, jy, tower_yaw(jx, jy), "shocked" if t < W("past", 9) else "worried", t, 4, 0.0)
        jay.pose(armR=(118, 8), armL=(8, 6)); set_head(jay, 0, -50)
        gx, gy = GM.x + 0.9, GM.y - 0.7
        stand(gma, gx, gy, tower_yaw(gx, gy) - 10, "smug", t, 7, 0.05)
        sip = 0.5 + 0.5 * math.sin((t - 34.2) * 3.2)
        gma.pose(armL=(lerp(60, 128, sip), -8), armR=(10, 6))
        place("thermos", hand_c(gma, "L", 1.95) + Vector((0, 0, -0.5)), (lerp(0, -0.9, sip), 0, 0))
        set_head(gma, 0, lerp(-10, -24, sip))

    shot(W("past", 7) - 0.1, past3, "A", "'It never came down.' high front: the whole crowd waits, looking up; Jay holds out his mitt (mouth open); nothing comes; Grandma sips from her thermos, smiling")

    # ================= STAR
    def big_star_head(t):
        u = max(0.0, t - IGN_T)
        return IGN + Vector((1.0, 0.05, -0.2)).normalized() * (7.5 * u)

    def big_star(S, t, glow=1.0):
        if t < IGN_T:
            return
        u = t - IGN_T
        V = Vector((1.0, 0.05, -0.2)).normalized()
        H = IGN + V * (7.5 * u)
        L = 130 * eout(clamp(u / 0.7)) + 4
        flare = 1.0 + 1.6 * math.exp(-u * 5)
        D["star"].at(S, H, V, L, 3.2, glow * flare, t, 1.0, hr=4.0 * flare)
        sl = D["starlight"]
        sl.location = (12.0, 30.0, 40.0); sl.rotation_euler = (Vector((-1.0, -2.0, 2.0)) - Vector((12.0, 30.0, 40.0))).to_track_quat('-Z', 'Y').to_euler()
        sl.data.energy = 26000 * min(1.0, u / 0.4) * glow

    def star1(S, t):                                      # 'It became a shooting star.' the dot ignites over the water tower
        night_town(t, skip=("tw2", "tw1", "gma", "tw10", "tw6") + tuple(ROW2) + tuple(ROW3), up=50.0)
        D["hatsnow"].hide_render = False
        x, y = TOBY_L
        stand(toby, x, y, tower_yaw(x, y), "happy", t, 1, 0.0); set_head(toby, 0, -50)
        gx, gy = GM.x + 0.9, GM.y - 0.7
        stand(gma, gx, gy, tower_yaw(gx, gy), "smug", t, 7, 0.05); set_head(gma, 0, -45)
        cam(S, t, sp["star"][0], W("star", 5) - 0.1, Vector((-1.4, -7.8, 3.8)), Vector((-1.2, -7.2, 3.6)), Vector((8.0, 90.0, 52.0)), Vector((12.0, 92.0, 56.0)), lens=22)
        if t < IGN_T:
            p = hero_pos(t); glow_ball(S, t, p, 0.014)
        else:
            sparkle(t, IGN_T, IGN, 0.8, 22.0, S, 10, 33)
        big_star(S, t)
        small_streaks(t, [(36.5, -0.85, 0.5, -0.5, 0.35, 0.6)])

    IGN_T = W("star", 3)                                  # 'shooting'
    IGN = Vector((20.0, 170.0, 128.0))
    shot(sp["star"][0], star1, "A", "WOW: low behind the crowd - high above the water tower the glowing dot IGNITES into a big, bright shooting star with a long glowing tail and a sparkly trail, streaking slowly across the sky")

    def star2(S, t):                                      # 'The whole town looked up.' reverse from above the tower: faces lit by the streak
        night_town(t, skip=("tw2", "tw1", "gma", "judge"), up=58.0)
        D["hatsnow"].hide_render = False
        x, y = TOBY_L
        stand(toby, x, y, tower_yaw(x, y), "happy", t, 1, 0.0); set_head(toby, 0, -58)
        gx, gy = GM.x + 0.9, GM.y - 0.7
        stand(gma, gx, gy, tower_yaw(gx, gy), "smug", t, 7, 0.05); set_head(gma, 0, -55)
        for k_ in MUGS:
            c = who(k_); hold_mug(c, MUGS.index(k_), "R", 140); set_head(c, 0, -58)
        for k_ in LINE:
            if k_ != "tw1": set_head(who(k_), 0, -58); who(k_).face("shocked" if k_ == "jay" else None or ("happy" if hash(k_) % 2 else "grin"))
        cam(S, t, W("star", 5) - 0.1, sp["star"][1], Vector((0.4, 9.4, 12.6)), Vector((0.2, 8.6, 11.8)), Vector((-0.6, -3.0, 3.2)), lens=22)
        big_star(S, t)

    shot(W("star", 5) - 0.1, star2, "A", "'The whole town looked up.' reverse wide from above the tower: the entire town at the line looking straight up, faces lit by the streak, mugs raised, Toby in the middle, Grandma beside him")

    # ================= REFRAIN 5: everybody throws Toby's way (open palm, loose, at the sky)
    r5 = Y["refrain5"]
    FIN = {"jay": (JAY_L.x, JAY_L.y), "mail": (8.2, -0.8), "tw0": (-10.8, -1.2)}
    FROWS = dict(ROW1); FROWS.update(ROW2); FROWS.update(ROW3)
    FROWS.pop("mail"); FROWS.pop("tw2"); FROWS["dad"] = ROW1["tw2"]; FROWS.pop("tw7")

    def fin_town(t, tosses):
        setmood("night"); D["mark2"].hide_render = False
        D["hatsnow"].hide_render = False
        gma_bench_off = True
        x, y = TOBY_L
        stand(toby, x, y, tower_yaw(x, y), "happy", t, 1, 0.0); set_head(toby, 15, -50)
        gx, gy = GM.x + 0.4, GM.y
        stand(gma, gx, gy, tower_yaw(gx, gy), "smug", t, 7, 0.05)
        hold_thermos(gma); set_head(gma, 0, -45 + nod(t, r5[4], 14, 0.5))
        allp = dict(FIN); allp.update(FROWS)
        for k_, (x_, y_) in allp.items():
            c = who(k_)
            stand(c, x_, y_, tower_yaw(x_, y_), "happy", t, hash(k_) % 5, 0.1)
            trs = tosses.get(k_, tosses.get("rows", []))
            throw_pose(c, t, trs, "R", 0.7, style="toss", other=(8, 6))
            if k_ == "dad":
                hold_mug(c, 0, "L", 55, key="dmug")
            set_head(c, 0, -40)
            for tr in trs:
                if t < tr: hand_ball(c, "R", 0.0, 1.85)
                rs = random.Random(int(tr * 37) + len(k_) * 3 + int(x_ * 7))
                P0 = release_point(c, "R") + Vector((0, 0, 0.6))
                fly(t, tr, 2.2, P0, P0 + Vector((rs.uniform(-3, 3), rs.uniform(6, 14), 0)), 46 + rs.uniform(-4, 8), land=False)

    TOSSES = {"jay": [r5[0] - 0.08], "mail": [r5[1] - 0.08], "dad": [r5[2] - 0.08], "tw10": [r5[3] - 0.08], "tw11": [r5[3] - 0.06],
              "tw12": [r5[3] - 0.04], "rows": [r5[4] - 0.07]}

    def r5a(S, t):                                        # truck along the line: Jay / the mailman / Dad (mug in the other hand)
        fin_town(t, TOSSES)
        big_star(S, t, 0.6)
        u = ramp(t, r5[0] - 0.12, r5[3] - 0.15)
        x0 = lerp(-5.8, 5.2, u)
        C(S, Vector((x0, 11.0, 4.6)), Vector((x0 - 0.2, -1.2, 6.0)), 20)

    shot(r5[0] - 0.12, r5a, "A", "REFRAIN 5 (truck along the line, low): now everybody throws Toby's way - open palm, loose, looking at the sky: Jay / the mailman / Dad with his coffee mug in the other hand")

    def r5b(S, t):                                        # wide: kids + the whole town at once; dozens of snowballs higher than the tower
        fin_town(t, TOSSES)
        big_star(S, t, 0.6)
        cam(S, t, r5[3] - 0.15, sp["refrain5"][1], Vector((-11.0, -19.0, 12.4)), Vector((-10.4, -18.2, 12.8)), Vector((1.0, 16.0, 15.0)), Vector((1.4, 18.0, 17.0)), lens=20)
        D["snowfx"].at(t, (0.0, 4.0, 2.0), 0.0, 0.4 * ramp(t, r5[4], r5[4] + 0.2), 2.0)

    shot(r5[3] - 0.15, r5b, "A", "REFRAIN 5 wide from behind: the kids, then the whole town tossing at once - dozens of snowballs go higher than the water tower; Toby and Grandma don't throw (he watches his star)")

    # ================= LOOP: PAYOFF image held through the tail, loop whip in the last 0.3 s
    t_whip = S.total - 0.3
    t_mine3 = W("loop", 3)                               # 'Mine'
    a = math.radians(BENCH_YAW)
    BX_ = Vector((math.cos(a), math.sin(a)))              # bench local +x
    BF = Vector((math.sin(a), -math.cos(a)))              # bench facing
    CROWD_L = {"tw10": (-6.0, 20.0), "jay": (-1.8, 20.2), "tw11": (2.4, 20.0), "dad": (6.6, 20.2), "tw0": (-4.0, 24.2), "mail": (0.2, 24.0),
               "tw9": (4.4, 24.2), "tw13": (8.6, 24.0), "tw3": (-6.2, 28.2), "tw5": (-2.0, 28.0), "tw8": (2.2, 28.2), "tw7": (6.4, 28.0)}

    def payoff(S, t):
        setmood("night")
        D["mark2"].hide_render = False
        D["hatsnow"].hide_render = False
        gp_ = BENCH + BX_ * 2.4
        tp_ = BENCH - BX_ * 2.4
        gma.sit(gp_.x, gp_.y, BENCH_YAW, seat=1.45, armL=(40, -8), armR=(40, 8), head=(0, -30, 0))
        gma.face("smug")
        toby.sit(tp_.x, tp_.y, BENCH_YAW, seat=1.45, armL=(48, 10), armR=(6, 6), head=(0, -35, 0))
        toby.face("neutral")
        pt = ease(ramp(t, t_mine3 - 0.15, t_mine3 + 0.25))
        if pt > 0:
            sh = toby.root.matrix_basis @ Vector((-1.5, 0, 3.95))
            down = sh + Vector((BF.x * 0.6, BF.y * 0.6, -3.0))
            up_ = sh + ((big_star_head(t) - sh).normalized() * 0.45 + Vector((-BX_.x * 0.35, -BX_.y * 0.35, 1.0))).normalized() * 3.0
            aim_arm(toby, "L", down.lerp(up_, pt))
        set_head(toby, -58 + 10 * ramp(t, 41.9, 42.3), -28)
        # Toby's mug in his left hand; Grandma pours from her thermos in the tail
        hold_mug(toby, 9, "R", 70)
        pour = ease(ramp(t, 41.7, 42.2)) * (1 - ease(ramp(t, 42.9, 43.1)))
        gma.pose(armR=(40, 8), armL=(lerp(40, 92, pour), lerp(-8, 14, pour)), head=(lerp(-60, -55, pour), lerp(-26, 6, pour), 0))
        gma.face("happy")
        h = hand_c(gma, "L", 1.95)
        place("thermos", h + Vector((0, 0, -0.55)) + Vector((0, 0, 0.0)), (0, lerp(0, -1.9, pour), math.radians(BENCH_YAW) + 1.2 * pour))
        for k_, (x_, y_) in CROWD_L.items():
            c = who(k_)
            stand(c, x_, y_, yaw_to(x_, y_, IGN.x * 0.1, 60), None, t, hash(k_) % 7, 0.12)
            set_head(c, 0, -52)
            if k_ in ("tw5", "tw9"): hold_mug(c, ("tw5", "tw9").index(k_) + 1, "R", 120)
            if k_ == "dad": hold_mug(c, 0, "L", 60, key="dmug")
        D["snowfx"].at(t, S.camera.matrix_basis @ Vector((0, 0, -20)), math.degrees(S.camera.matrix_basis.to_euler().z), 0.35, 1.0)
        big_star(S, t, 0.7)
        small_streaks(t, [(40.2, -0.8, 0.82, -0.45, 0.68, 0.6), (42.0, 0.55, 0.92, 0.95, 0.8, 0.55)])

    def loop(S, t):
        B3, F3, X3 = Vector((BENCH.x, BENCH.y, 0)), Vector((BF.x, BF.y, 0)), Vector((BX_.x, BX_.y, 0))
        T3 = B3 - X3 * 2.4                                # Toby's seat (street side)
        cam(S, t, sp["loop"][0], t_whip, T3 - F3 * 5.8 - X3 * 5.6 + Vector((0, 0, 3.3)), T3 - F3 * 5.3 - X3 * 5.1 + Vector((0, 0, 3.2)),
            Vector((-7.0, 40.0, 17.0)), Vector((-6.4, 40.0, 18.0)), lens=18, k=0.4)
        payoff(S, t)

    shot(sp["loop"][0], loop, "A", "PAYOFF (held through the tail): low wide from behind Grandma's bench - Toby + Grandma side by side, the whole town beyond looking up, the water tower, and Toby's big shooting star still streaking across the starry sky; 'Mine is still up there' - Toby points up; Grandma pours him cocoa, snow drifts down")

    def whip(S, t):
        u = clamp((t - t_whip) / 0.3)
        frame0(S, 0.0)
        k = 1.0 - eout(u)
        M = S.camera.matrix_basis
        p = M.translation.copy(); f = M.to_3x3() @ Vector((0, 0, -1))
        C(S, p + Vector((-5.0 * k, 0.0, 1.0 * k)), p + f * 5 + Vector((-8.0 * k, 0, 0)), 22, 25 * k, 0.0, t)

    shot(t_whip, whip, "A", "loop whip into frame 0 (last 0.3 s)", "whip")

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
    D.update(lights={}, sky=None, mood="dusk", daynight=[])
    sun, area = lighting("night")
    area.data.energy = 0.0
    sun.data.angle = math.radians(6)
    vs = bpy.context.scene.view_settings
    try: vs.look = 'AgX - Punchy'
    except Exception: pass
    D["sun"] = sun
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    world_sky()
    bpy.context.scene.camera.data.clip_start = 0.05
    bpy.context.scene.camera.data.clip_end = 900
    D["T"] = times(S)
    build_street(); build_tower(); build_props_a(); build_yard()
    build_cast(); build_props()
    D["toss0"] = Vector((-0.2, -0.3, 6.6))
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    bloom()
    D["shots"] = make_shots(S)
    print(f"[shooting-star] objects: {len(bpy.data.objects)}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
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
