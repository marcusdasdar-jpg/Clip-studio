"""School Christmas (TOBY'S CRAZY WORLD #10, ME) – 3D scenes (Agent 2, Animator). Shot list + statistics: ANIMATOR.md.

Camera direction (same as #12, Director 8 Dec 2026): few places, revisited; long shots (median 1.4-2.6 s outside the refrains)
with slow camera travel; player-camera look (wide lens, a bit above head height, looking down); 2+ people in many shots;
close-ups only for punchlines.  Refrain ME = Toby's PICK-ME HAND shooting up (one hand per ME); it flips in refrain 5.

World (studs, +z up, every set has a flat floor at z 0):
  HALL   x ~ 0   : school corridor along +y (x -8..8), lockers on both sides, paper chains, gym doors at the far end (y 46).
                   Frame 0: Toby (hand up, empty hands) at (0, 2), Miss Gladys + the rolling cart with the SNOW MACHINE and the
                   BIG RED BUTTON beside him, kids rushing past with Christmas jobs.
  GYM    x ~ 200 : stage (y 16..30, top z 3) with red curtains, choir risers, the big tree on the floor (stage left), the CATWALK
                   with the snow machine over the front (z 16), folding chairs (3 rows), side stage = floor corner stage right.
                   Two moods: 'gymday' (decorating) and 'gymnight' (the show: warm stage light, lit tree, never black).
  CLASS  x ~ -200: classroom with chalkboard and six desks (spelling test).
THREE PLACES: A = hallway · B = gym/stage · C = classroom.
No state carries over between frames: reset() puts everything back, every shot derives its pose from t (the --dry part starts pass).
"""
from blox import *
from cast import Toby, Jay, Dancer, Townie, dance
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion

D = {}
GREEN, MUSTARD, SKIN = "#2F7A47", "#E0A526", "#F5CDA6"
HX, GX, CX = 0.0, 200.0, -200.0
SH = 3.0                                   # stage height
RED_BTN = "#E3262E"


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


def checker_mat(c1, c2, scale=0.25, rough=0.3, key="chk"):
    k = (key, c1, c2, scale)
    if k in D.setdefault("_cm", {}): return D["_cm"][k]
    m = bpy.data.materials.new(key); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    tc = N.new("ShaderNodeTexCoord"); ch = N.new("ShaderNodeTexChecker")
    ch.inputs["Color1"].default_value = (*srgb(c1), 1); ch.inputs["Color2"].default_value = (*srgb(c2), 1)
    ch.inputs["Scale"].default_value = scale
    L.new(tc.outputs["Object"], ch.inputs["Vector"]); L.new(ch.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*srgb(c1), 1)
    D["_cm"][k] = m
    return m


def bloom():
    try:
        sc = bpy.context.scene
        ng = bpy.data.node_groups.new("bloom", "CompositorNodeTree")
        sc.compositing_node_group = ng
        N = ng.nodes; L = ng.links
        rl = N.new("CompositorNodeRLayers"); gl = N.new("CompositorNodeGlare"); out = N.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        gl.inputs["Type"].default_value = "Bloom"
        gl.inputs["Threshold"].default_value = 1.3
        gl.inputs["Strength"].default_value = 0.3
        gl.inputs["Size"].default_value = 0.5
        L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], out.inputs[0])
        sc.render.use_compositing = True
    except Exception as e:
        print("[school-christmas] no bloom:", e)


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy)); return l


def spot(loc, target, col, power, angle=30, blend=0.4, r=0.4):
    bpy.ops.object.light_add(type='SPOT', location=loc); s = bpy.context.object
    s.data.energy = power; s.data.color = srgb(col); s.data.spot_size = math.radians(angle); s.data.spot_blend = blend
    s.data.shadow_soft_size = r
    s.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return s


# =============================================================================== camera
ROOMS = {"HALL": ((HX - 7.4, HX + 7.4), (-42.0, 45.2), (0.6, 10.5)),
         "GYM": ((GX - 23.4, GX + 23.4), (-15.4, 29.0), (0.6, 21.4)),
         "CLASS": ((CX - 11.4, CX + 11.4), (-11.4, 7.4), (0.6, 10.2))}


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


def camkeys(S, t, keys, lens=None):
    """keys = [(t, pos, target, lens)], eased between keys (holds before/after)."""
    if t <= keys[0][0]: k0 = k1 = keys[0]; u = 0.0
    elif t >= keys[-1][0]: k0 = k1 = keys[-1]; u = 0.0
    else:
        for a, b in zip(keys, keys[1:]):
            if a[0] <= t <= b[0]: k0, k1 = a, b; break
        u = ease((t - k0[0]) / max(1e-3, k1[0] - k0[0]))
    p = Vector(k0[1]).lerp(Vector(k1[1]), u); g = Vector(k0[2]).lerp(Vector(k1[2]), u)
    C(S, p, g, lerp(k0[3], k1[3], u), t=t)


def yaw_to(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))


def yaw_mix(a, b, w):
    d = (b - a + 180.0) % 360.0 - 180.0
    return a + d * w


def camxy():
    p = bpy.context.scene.camera.matrix_basis.translation
    return p.x, p.y


def cheat(x, y, tx, ty, w=0.38):
    """Face (tx, ty) but turned w of the way toward the camera: 3/4 faces, people still face each other."""
    cx, cy = camxy()
    return yaw_mix(yaw_to(x, y, tx, ty), yaw_to(x, y, cx, cy), w)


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


def hand_c(c, side, along=1.68):
    sh = c.shR if side == "R" else c.shL
    return c._chain(c.root, c.hip, sh) @ Vector((0, 0, -along))


def nod(t, t0, a=14, dur=0.45):
    return a * math.sin(math.pi * clamp((t - t0) / dur)) if t >= t0 else 0.0


# =============================================================================== the ME hand
def shoot(t, tk, rise=0.085, lead=0.03):
    """0 -> 1 (with a little overshoot): the hand SHOOTS up at the ME at tk."""
    u = (t - (tk - lead)) / rise
    if u <= 0: return 0.0
    if u >= 1: return 1.0 + 0.06 * math.exp(-(u - 1) * 2.5) * math.cos((u - 1) * 3.0)
    return back(u, 1.2)


def pump(t, ths):
    """Hand already up; it dips a bit before each ME and shoots up again on it (eager 'me me me')."""
    v = 1.0
    for tk in ths:
        d = t - tk
        if -0.08 <= d < 0.0: v = min(v, 1.0 - 0.28 * ease((d + 0.08) / 0.08))
        elif 0.0 <= d < 0.1: v = min(v, 0.72 + 0.34 * back(d / 0.07, 1.4) if d < 0.07 else 1.0 + 0.06 * (1 - (d - 0.07) / 0.03))
    return v


def hand_up(c, side, u, side_deg=5, rest=6, lateral=False):
    """Raise one arm: u 0 = down at the side, 1 = straight up. lateral=True: the arm swings up sideways (outward arc),
    so it never sweeps through a person standing in front."""
    sh = c.shR if side == "R" else c.shL
    if lateral:
        a = lerp(rest, 180.0 - side_deg, u)
        sh.rotation_euler = (0.0, math.radians(-a if side == "R" else a), 0)
    else:
        f = lerp(rest, 180.0, u)
        s = side_deg * clamp(u)
        sh.rotation_euler = (math.radians(-f), math.radians(-s if side == "R" else s), 0)
    k = 1.0 + 0.14 * clamp((u - 0.6) / 0.4)          # the eager pick-me arm stretches a little when it is up
    sh.scale = (1.0, 1.0, k)


def palm(c, side, u, up=8, inward=6):
    """Miss Gladys' flat 'not yet' palm: arm straight out toward the person in front (u 0..1)."""
    sh = c.shR if side == "R" else c.shL
    f = lerp(4, 92 + up, ease(u))
    s = inward * ease(u)
    sh.rotation_euler = (math.radians(-f), math.radians(s if side == "R" else -s), 0)


# =============================================================================== MOODS + key light
MOODS = {
    # bg col, bg strength, light groups, key power, key col, exposure
    "hall": ("#E8D9BE", 0.35, {"hall": 1.0}, 110, "#FFE8CF", 0.25),
    "gymday": ("#E3D6C2", 0.35, {"gym": 1.0, "gymday": 1.0, "tree": 0.6}, 110, "#FFE8CF", 0.3),
    "gymnight": ("#3C3A6E", 0.22, {"gym": 0.22, "gymnight": 1.0, "tree": 1.2}, 70, "#FFD9B0", 0.45),
    "class": ("#E8DCC8", 0.35, {"class": 1.0}, 110, "#FFEAD2", 0.25),
}


def setmood(k): D["mood"] = k


def apply_mood(t):
    bg, bgs, groups, kp, kc, ex = MOODS[D["mood"]]
    D["bg"].inputs[0].default_value = (*srgb(bg), 1); D["bg"].inputs[1].default_value = bgs
    for k, lst in D["lights"].items():
        g = groups.get(k, 0.0)
        for (l, e) in lst:
            l.data.energy = e * g
    D["keyp"] = D.get("keyp_override") or kp
    D["key"].data.color = srgb(kc)
    bpy.context.scene.view_settings.exposure = ex
    night = D["mood"] == "gymnight"
    for m, (dcol, de, ncol, ne) in D["daynight"]:
        b = m.node_tree.nodes["Principled BSDF"]
        c = ncol if night else dcol
        b.inputs["Base Color"].default_value = (*srgb(c), 1)
        b.inputs["Emission Color"].default_value = (*srgb(c), 1)
        b.inputs["Emission Strength"].default_value = ne if night else de
    show(D["beam"], D.get("beam_vis", False))
    show(D["fchairs"], night); show(D["chairstack"], not night)


def apply_key():
    k = D["key"]
    cm = bpy.context.scene.camera
    tg = D.get("tgt")
    p = cm.location.copy()
    if tg is None: k.data.energy = 0; return
    dvec = tg - p; dist = dvec.length
    f = dvec.normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    lp = p - r * dist * 0.35 + u * dist * 0.45 - f * dist * 0.05
    rm = ROOMS.get(D.get("room"))
    if rm:
        lp.x = clamp(lp.x, *rm[0]); lp.y = clamp(lp.y, rm[1][0], rm[1][1]); lp.z = clamp(lp.z, rm[2][0], rm[2][1] - 0.2)
    k.location = lp
    k.rotation_euler = (tg - lp).to_track_quat('-Z', 'Y').to_euler()
    k.data.size = max(2.0, dist * 0.5)
    k.data.energy = D["keyp"] * (max(dist, 5.0) / 10.0) ** 2


# =============================================================================== SETS
def paper_chain(p0, p1, n, sag, name):
    a, b = Vector(p0), Vector(p1)
    P = []
    for i in range(n):
        u = (i + 0.5) / n
        q = a.lerp(b, u); q.z -= sag * math.sin(math.pi * u)
        col = ("#E8463A", "#2FA05A", "#F2C230", "#FFFFFF")[i % 4]
        d = (b - a).normalized()
        yaw = math.atan2(d.y, d.x)
        P.append(torus(0.26, 0.07, q, col, rot=(math.pi / 2 if i % 2 else 0, 0, yaw), seg=10, mseg=4))
    return join(P, name)


def flake_at(loc, r, face, name="pflake", col="#FBFBF7"):
    """paper snowflake facing 'face' ('-y', '+y', '-x', '+x')."""
    o = paper_flake(r, col, name=name)
    o.location = loc
    o.rotation_euler = (0, 0, {"-y": 0, "+y": math.pi, "-x": -math.pi / 2, "+x": math.pi / 2}[face])
    return o


def build_hall():
    X = HX
    floor((17, 92), (X, 2.0, 0.0), checker_mat("#EFE6D2", "#D9CCB0", 0.12, 0.25, "hallfloor"))
    WALL = "#F2DDB6"
    # walls above the lockers + stripe
    for sx in (-1, 1):
        bx(X + sx * 8.0 - 0.2, X + sx * 8.0 + 0.2, -44, 46, 0, 11, WALL, name=f"wall_hall{'LR'[sx > 0]}")
        bx(X + sx * 7.79 - 0.02, X + sx * 7.79 + 0.02, -44, 46, 8.2, 8.6, "#2F8F6A", name="hstripe")
    # lockers (both sides, facing inward) with gaps for a classroom door (left) and a bulletin board (right)
    for sx in (-1, 1):
        L = []
        y = -42.0; i = 0
        while y < 44.0:
            if (sx < 0 and 14.0 < y + 1.3 and y < 19.0) or (sx > 0 and 9.0 < y + 1.3 and y < 15.5):
                y += 1.38; continue
            col = ("#2F6FD0", "#2F6FD0", "#D8402F")[i % 3]
            x0, x1 = (X + 7.8 - 0.9, X + 7.8) if sx > 0 else (X - 7.8, X - 7.8 + 0.9)
            L.append(bx(x0, x1, y, y + 1.3, 0.5, 7.6, col, 0.04))
            fx = x0 - 0.04 if sx > 0 else x1 + 0.04
            L += [bx(fx - 0.03, fx + 0.03, y + 0.3, y + 1.0, z, z + 0.07, "#1E2A44") for z in (6.6, 6.9, 7.2)]
            L.append(bx(fx - 0.06, fx + 0.06, y + 1.0, y + 1.15, 3.6, 4.4, "#C9CCD2"))
            y += 1.38; i += 1
        join(L, f"wall_lockers{'LR'[sx > 0]}")
        bx(X + sx * 7.35 - 0.45, X + sx * 7.35 + 0.45, -42, 44, 0, 0.5, "#4A5568", name="lockerbase")
    # classroom door (left) + bulletin board (right)
    join([bx(X - 7.95, X - 7.75, 14.6, 18.4, 0, 7.6, "#8A5A34", 0.04), bx(X - 7.75, X - 7.65, 15.0, 18.0, 4.6, 6.6, mat("#FFF1C9", 0.3, emit=0.8)),
          bx(X - 7.75, X - 7.6, 17.4, 17.7, 3.4, 3.7, "#C9A227")], "classdoor")
    P = [bx(X + 7.6, X + 7.75, 9.6, 15.0, 2.6, 7.2, "#C98F4F", 0.03), bx(X + 7.5, X + 7.6, 9.9, 14.7, 2.9, 6.9, "#D9A66A")]
    for (y0, z0, c) in ((10.2, 5.3, "#FFFFFF"), (11.8, 4.9, "#F25CA2"), (13.2, 5.6, "#7FD3F5"), (10.6, 3.3, "#F2C230"), (12.6, 3.4, "#9BE36B")):
        P.append(bx(X + 7.44, X + 7.5, y0, y0 + 1.1, z0, z0 + 1.3, c))
    join(P, "board")
    # end wall with the GYM doors + banner
    wall_end = [bx(X - 8, X - 3.4, 46, 46.4, 0, 11, WALL), bx(X + 3.4, X + 8, 46, 46.4, 0, 11, WALL), bx(X - 3.4, X + 3.4, 46, 46.4, 8.0, 11, WALL)]
    join(wall_end, "wall_end")
    P = [bx(X - 3.3, X - 0.05, 45.8, 46.0, 0, 8.0, "#2F6FD0", 0.05), bx(X + 0.05, X + 3.3, 45.8, 46.0, 0, 8.0, "#2F6FD0", 0.05),
         bx(X - 3.6, X + 3.6, 45.7, 46.0, 7.95, 8.3, "#FFFFFF"), bx(X - 3.6, X - 3.3, 45.7, 46.0, 0, 8.3, "#FFFFFF"), bx(X + 3.3, X + 3.6, 45.7, 46.0, 0, 8.3, "#FFFFFF")]
    for sx in (-1, 1):
        P.append(cyl(0.6, 0.1, (X + sx * 1.6, 45.75, 5.6), mat("#FFE3A8", 0.3, emit=1.6), 20, 0.0, rot=(math.pi / 2, 0, 0)))
        P.append(bx(X + sx * 0.5 - 0.1, X + sx * 0.5 + 0.1, 45.6, 45.75, 2.8, 4.6, "#C9CCD2"))
    join(P, "gymdoors")
    ban = bx(X - 5.2, X + 5.2, 45.6, 45.7, 8.6, 10.4, "#C62828", 0.0, name="banner")
    text3d("WINTER SHOW", (X, 45.5, 9.5), 1.15, mat("#FFFFFF", 0.4, emit=0.3), 0.04, rot=(math.pi / 2, 0, 0), name="bannertxt")
    # ceiling + light panels
    bx(X - 8.2, X + 8.2, -44, 46.4, 11.0, 11.3, "#F4EFE6", name="hceil")
    join([bx(X - 2.0, X + 2.0, y - 1.2, y + 1.2, 10.85, 11.0, mat("#FFF6E2", 0.3, emit=2.5)) for y in range(-36, 44, 8)], "hpanels")
    # paper chains across the corridor + paper snowflakes on the lockers
    for i, y in enumerate((-22.0, 8.0, 20.0, 32.0)):
        paper_chain((X - 7.6, y, 10.2), (X + 7.6, y + 1.0, 10.2), 28, 1.3, f"chain{i}")
    F = []
    rs = random.Random(3)
    for y in (-10.5, -4.6, 3.2, 7.1, 20.5, 26.3, 31.0, 38.6):
        for sx in (-1, 1):
            if rs.random() < 0.7:
                F.append(flake_at((X + sx * 6.84, y, rs.uniform(4.6, 7.0)), rs.uniform(0.45, 0.6), "+x" if sx < 0 else "-x"))
    join(F, "hflakes")
    # a few lit string lights along the top of the lockers
    for sx in (-1, 1):
        light_strand((X + sx * 7.5, -40, 8.0), (X + sx * 7.5, 44, 8.0), 60, 0.0, r=0.12, emit=2.6, name="hlights")
    for y in range(-34, 44, 10):
        addlight("hall", area_light((X, y, 10.6), (X, y, 0), 650, 5, "#FFEBD0"))
    addlight("hall", point_light((X, 40, 7.0), "#FFD9A0", 260, 1.5))


def build_gym():
    X = GX
    floor((50, 52), (X, 9.0, 0.0), planks("#D6A867", "#C99558", 0.5))
    # court lines
    join([bx(X - 22, X + 22, -0.1, 0.1, 0.0, 0.02, "#F2C230"), bx(X - 0.1, X + 0.1, -14, 15.5, 0.0, 0.02, "#FFFFFF"),
          bx(X - 22, X - 21.8, -14, 15.5, 0.0, 0.02, "#FFFFFF"), bx(X + 21.8, X + 22, -14, 15.5, 0.0, 0.02, "#FFFFFF")], "court")
    WALL, PAD = "#EED9B4", "#2F62B6"
    for sx in (-1, 1):
        wx = X + sx * 24.0
        wall_ = [bx(wx - 0.2, wx + 0.2, -16.5, 31.0, 0, 22.0, WALL)]
        join(wall_, f"wall_gym{'LR'[sx > 0]}")
        bx(wx - sx * 0.25 - 0.06, wx - sx * 0.25 + 0.06, -16, 16, 0.0, 5.0, PAD, 0.05, name="pads")
    bx(X - 24.2, X + 24.2, -16.6, -16.2, 0, 22, WALL, name="wall_gymback")
    bx(X - 24.2, X + 24.2, -16.6, 31.0, 22.0, 22.3, "#D7CBB5", name="gceil")
    join([bx(X - 24.2, X + 24.2, y - 0.4, y + 0.4, 21.0, 22.0, "#9E8A6A") for y in (-8, 2, 12, 22)], "beams")
    # high windows on the side walls (day sky / night blue)
    wm = mat("#DDEBFF", 0.3, emit=1.6); D["daynight"].append((wm, ("#DDEBFF", 1.6, "#24306A", 0.6)))
    join([bx(X + sx * 23.75 - 0.05, X + sx * 23.75 + 0.05, y, y + 5.0, 12.5, 17.0, wm) for sx in (-1, 1) for y in (-12, -3, 6)], "gwin")
    join([bx(X + sx * 23.7 - 0.08, X + sx * 23.7 + 0.08, y - 0.15, y + 5.15, z, z + 0.3, "#FFFFFF") for sx in (-1, 1) for y in (-12, -3, 6) for z in (12.35, 17.0)], "gwinframe")
    # basketball hoop on the back wall
    join([bx(X - 3, X + 3, -16.1, -15.9, 12.0, 15.8, "#FFFFFF", 0.04), bx(X - 1.2, X + 1.2, -15.95, -15.85, 12.6, 14.4, "#E8463A"),
          torus(0.9, 0.08, (X, -15.0, 12.6), "#F07D1A", seg=20, mseg=6), bx(X - 0.15, X + 0.15, -15.9, -15.0, 12.55, 12.65, "#F07D1A")], "hoop")
    # paper snowflakes on the walls + string lights along them
    F = []
    for sx in (-1, 1):
        for y in (-10, -4, 2, 8):
            F.append(flake_at((X + sx * 23.7, y + 1.5, 9.0 + (y % 3)), 0.9, "+x" if sx < 0 else "-x"))
    for x in (-15, -8, 8, 15):
        F.append(flake_at((X + x, -15.9, 8.5 + (x % 2)), 0.9, "+y"))
    join(F, "gflakes")
    for sx in (-1, 1):
        light_strand((X + sx * 23.6, -16, 11.3), (X + sx * 23.6, 16, 11.3), 40, 0.6, r=0.16, emit=3.0, name="glights")
    light_strand((X - 24, -15.8, 11.0), (X + 24, -15.8, 11.0), 50, 0.8, r=0.16, emit=3.0, name="glights")
    # STAGE
    sm = planks("#8A5A3A", "#7A4E32", 0.5)
    bx(X - 22, X + 22, 16.0, 30.0, 0, SH, sm, name="stage")
    bx(X - 22, X + 22, 15.8, 16.0, 0, SH - 0.05, "#7A1E28", name="stageskirt")
    bx(X - 22, X + 22, 15.75, 16.05, SH - 0.2, SH + 0.02, "#E0B048", name="stagetrim")
    # steps stage right
    join([bx(X + 12.0, X + 14.6, 13.6 + k * 0.8, 16.0, 0, (k + 1) * SH / 4, "#7A4E32", 0.03) for k in range(3)], "steps")
    # curtains (legs + valance) + back curtain with paper stars
    CU = "#B3172B"
    P = []
    for sx in (-1, 1):
        for k in range(6):
            x = X + sx * (16.4 + k * 1.0)
            P.append(cyl(0.55, 16.5, (x, 16.6 + 0.12 * (k % 2), SH + 8.25), CU, 10, 0.0))
    for k in range(44):
        x = X - 21.5 + k * 1.0
        P.append(cyl(0.55, 3.2, (x, 16.3 + 0.1 * (k % 2), 18.2), CU, 10, 0.0))
    join(P, "curtains")
    bx(X - 22, X + 22, 16.0, 16.4, 19.6, 22.0, "#8E1222", name="valance_top")
    bdm = mat("#1E2A5A", 0.6, emit=0.01); D["daynight"].append((bdm, ("#3C55A8", 0.0, "#1E2A5A", 0.0)))
    bx(X - 22, X + 22, 29.6, 30.0, SH, 21.0, bdm, name="wall_backdrop")
    P = []
    rs = random.Random(9)
    for i in range(16):
        x = X - 14 + i * 1.9 + rs.uniform(-0.4, 0.4); z = SH + 9.0 + rs.uniform(0, 7)
        P.append(cone(0.5, 0.0, 0.1, (x, 29.5, z), mat("#F2C230", 0.3, emit=1.2), 5, rot=(math.pi / 2, 0, 0)))
    join(P, "stars")
    # choir RISERS on the stage
    join([bx(X - 10, X + 10, 21.0 + k * 2.0, 29.6, SH, SH + 0.7 * (k + 1), "#5A4A6A", 0.04) for k in range(3)], "risers")
    join([bx(X - 10, X + 10, 21.0 + k * 2.0 - 0.06, 21.0 + k * 2.0, SH, SH + 0.7 * (k + 1), "#E0B048") for k in range(3)], "risertrim")
    # mic stand (Jay) - plain
    MIC = (X - 4.0, 19.0)
    join([cyl(0.6, 0.08, (MIC[0], MIC[1], SH + 0.04), "#2A2A2E", 16, 0.02), cyl(0.07, 4.2, (MIC[0], MIC[1], SH + 2.1), "#3A3A40", 8, 0.0),
          cyl(0.06, 0.9, (MIC[0], MIC[1] - 0.35, SH + 4.3), "#3A3A40", 8, 0.0, rot=(0.8, 0, 0)),
          ball(0.2, (MIC[0], MIC[1] - 0.68, SH + 4.62), "#555560", sz=1.3)], "mic")
    D["MIC"] = MIC
    # CATWALK over the front (with the snow machine) + hangers + cable down stage right
    CY, CZ = 14.5, 16.0
    P = [bx(X - 15, X + 16, CY - 0.9, CY + 0.9, CZ - 0.25, CZ, "#5E6470", 0.03)]
    for sy in (-1, 1):
        P.append(bx(X - 15, X + 16, CY + sy * 0.9 - 0.06, CY + sy * 0.9 + 0.06, CZ + 1.2, CZ + 1.35, "#7D838C"))
        for x in range(-15, 17, 2):
            P.append(bx(X + x - 0.05, X + x + 0.05, CY + sy * 0.9 - 0.05, CY + sy * 0.9 + 0.05, CZ, CZ + 1.3, "#7D838C"))
    for x in (-14, -2, 10, 15.5):
        P.append(cyl(0.06, 22.0 - CZ, (X + x, CY, (CZ + 22.0) / 2), "#7D838C", 6, 0.0))
    # stage lamps on the catwalk (cans)
    for x in (-12, -7, 7, 12):
        P.append(cyl(0.45, 1.0, (X + x, CY + 0.2, CZ - 0.6), "#26262C", 16, 0.03, rot=(-0.6, 0, 0)))
    join(P, "catwalk")
    D["CW"] = (CY, CZ)
    # cable: machine -> along the catwalk -> down the right end to side stage
    MX = X + 8.0
    P = [bx(MX + 1.0, X + 15.6, CY + 0.6, CY + 0.7, CZ + 0.05, CZ + 0.15, "#111111")]
    P.append(bx(X + 15.55, X + 15.65, CY + 0.6, CY + 0.7, 1.0, CZ + 0.15, "#111111"))
    join(P, "cable_fix")
    D["cable_drop"] = Vector((X + 15.6, CY + 0.65, 1.0))
    D["MX"] = MX
    # spotlight beam (night/day 'spotlight' for the Dancer) - translucent cone
    bm = mat("#FFF2C8", 0.5, emit=0.9, alpha=0.18)
    beam = cone(2.6, 0.35, 12.0, (0, 0, 0), bm, 24, name="beam")
    D["beam"] = beam; beam.location = (0, 0, -80)
    # the big Christmas TREE on the floor (stage left) + ornaments + lights + star + presents
    TX, TY = X - 17.5, 11.0
    D["TREE"] = Vector((TX, TY))
    P = [cyl(0.6, 1.8, (TX, TY, 0.9), "#5A3A22", 8, 0.0), cyl(3.6, 0.15, (TX, TY, 0.08), "#B3141F", 24, 0.02)]
    for r, z, h in ((4.6, 3.0, 4.4), (3.7, 6.0, 4.0), (2.8, 8.8, 3.6), (1.8, 11.2, 3.0)):
        P.append(cone(r, 0.0, h, (TX, TY, z), "#1F6B3E", 16))
    join(P, "gtree")
    rs = random.Random(21)
    orn = []
    for i in range(26):
        z = rs.uniform(2.2, 11.5); rr = 4.6 * (1 - (z - 1.0) / 12.6) * 0.9
        a = rs.uniform(-math.pi * 0.2, math.pi * 1.2) - math.pi / 2
        orn.append(ball(0.32, (TX + rr * math.cos(a), TY + rr * math.sin(a), z), ("#D8262A", "#E8B640", "#3B82F6", "#F2F2F2", "#B04BD8")[i % 5]))
    join(orn, "gornaments")
    bulbs = []
    tm = [mat(c, 0.3, emit=4.0) for c in ("#FFD34A", "#FF6B6B", "#6BD1FF", "#9BE36B")]
    for i in range(60):
        z = 1.8 + i * 0.165; rr = 4.6 * (1 - (z - 1.0) / 12.6) * 0.98
        a = i * 1.05 - math.pi / 2
        bulbs.append(ball(0.13, (TX + rr * math.cos(a), TY + rr * math.sin(a), z), tm[i % 4]))
    join(bulbs, "gtreelights")
    D["treestar"] = cone(0.9, 0.0, 0.25, (TX, TY, 13.4), mat("#FFD34A", 0.3, emit=5.0), 5, rot=(math.pi / 2, 0, 0), name="gtreestar")
    P = []
    for (dx, dy, sz, c, rib) in ((-2.6, -3.0, 1.3, "#3B82F6", "#FFFFFF"), (2.8, -2.4, 1.1, "#F2C230", "#D8262A"), (1.0, -3.8, 1.0, "#2FA05A", "#FFFFFF"),
                                 (-3.6, -0.8, 1.2, "#F25CA2", "#FFFFFF"), (3.6, 0.2, 1.4, "#8E5CF2", "#F2C230")):
        P += [box((sz, sz, sz * 0.8), (TX + dx, TY + dy, sz * 0.4 + 0.05), c, 0.05),
              box((sz + 0.04, 0.18, sz * 0.8 + 0.04), (TX + dx, TY + dy, sz * 0.4 + 0.05), rib, 0.0),
              box((0.18, sz + 0.04, sz * 0.8 + 0.04), (TX + dx, TY + dy, sz * 0.4 + 0.05), rib, 0.0)]
    join(P, "gpresents")
    addlight("tree", point_light((TX + 2.0, TY - 5.0, 6.0), "#FFB868", 900, 2.0))
    # FOLDING CHAIRS (3 rows x 6, aisle in the middle) facing the stage
    D["SEATS"] = []
    P = []
    for ry in (5.0, 0.8, -3.4):
        for x in (-11, -7, -3, 3, 7, 11):
            cx_, cy_ = X + x, ry
            D["SEATS"].append((cx_, cy_))
            P += [bx(cx_ - 0.9, cx_ + 0.9, cy_ - 0.9, cy_ + 0.9, 1.68, 1.92, "#C8372D", 0.05),
                  bx(cx_ - 0.9, cx_ + 0.9, cy_ - 1.0, cy_ - 0.8, 2.6, 3.7, "#C8372D", 0.05)]
            for sxx in (-0.8, 0.8):
                P += [bx(cx_ + sxx - 0.07, cx_ + sxx + 0.07, cy_ - 0.95, cy_ - 0.81, 0, 3.7, "#8A9099"),
                      bx(cx_ + sxx - 0.07, cx_ + sxx + 0.07, cy_ + 0.7, cy_ + 0.84, 0, 1.7, "#8A9099")]
    D["fchairs"] = join(P, "fchairs")
    P = []
    for k, (sy) in enumerate((-6.0, -2.0, 2.0)):
        for j in range(6):
            z = j * 0.55
            P += [bx(X + 20.6, X + 22.4, sy - 0.9, sy + 0.9, 1.68 + z, 1.92 + z, "#C8372D", 0.05),
                  bx(X + 22.2, X + 22.4, sy - 0.9, sy + 0.9, 2.6 + z, 3.7 + z, "#C8372D", 0.05)]
        P += [bx(X + 20.7, X + 22.3, sy + dy - 0.07, sy + dy + 0.07, 0, 1.7, "#8A9099") for dy in (-0.8, 0.8)]
    D["chairstack"] = join(P, "chairstack")
    # cookie / snack table (stage-left side, in front of the tree)
    folding_table((X - 8.6, 10.4, 0), 4.2, 1.8, 2.6, "#F2E6D8", "#7D838C", "ctable")
    D["CTOP"] = 2.68
    # side-stage cart (the button lives here in the day) + a stool
    D["GCART"] = Vector((X + 18.0, 12.0))
    # LIGHTS: day = big warm ceiling areas + window fill; night = stage spots + warm house + blue wash + tree
    for y in (-8, 2, 12):
        for x in (-12, 0, 12):
            addlight("gym", area_light((X + x, y, 21.0), (X + x, y, 0), 900, 6, "#FFEBD0"))
    addlight("gymday", area_light((X - 20, 0, 15), (X, 4, 3), 1400, 10, "#E6F0FF"))
    addlight("gymday", area_light((X, 12, 14.5), (X, 24, 4), 1500, 12, "#FFE6C8"))
    addlight("gymnight", spot((X - 6, 4, 17), (X - 4, 20, SH + 3), "#FFE2B0", 5200, 38, 0.5, 0.6))
    addlight("gymnight", spot((X + 6, 4, 17), (X + 3, 24, SH + 3), "#FFD7A0", 5200, 40, 0.5, 0.6))
    addlight("gymnight", spot((X, 6, 18), (X, 12, 0), "#FFE6C0", 4200, 42, 0.6, 0.6))
    addlight("gymnight", area_light((X, 27, 20), (X, 29.6, 10), 2200, 14, "#6F7CFF"))
    addlight("gymnight", area_light((X, -6, 20.5), (X, -2, 0), 1800, 18, "#FFC98A"))
    addlight("gymnight", point_light((X + 15, 12, 8), "#FFC27A", 700, 1.5))
    addlight("gymnight", point_light((X - 12, 2, 9), "#FFC27A", 500, 1.5))
    D["dancer_spot"] = addlight("gymday", spot((X - 6, 14, 15.6), (X - 7, 20, SH), "#FFF4D6", 2600, 20, 0.3, 0.3))


def build_class():
    X = CX
    floor((26, 22), (X, -2.0, 0.0), planks("#C99A62", "#B9874F", 0.6))
    WALL = "#F3E3C0"
    bx(X - 12.2, X + 12.2, 8.0, 8.4, 0, 10.8, WALL, name="wall_cback")
    bx(X - 12.2, X + 12.2, -12.4, -12.0, 0, 10.8, WALL, name="wall_cfront")
    bx(X - 12.4, X - 12.0, -12.4, 8.4, 0, 10.8, WALL, name="wall_cl")
    bx(X + 12.0, X + 12.4, -12.4, 8.4, 0, 10.8, WALL, name="wall_cr")
    bx(X - 12.4, X + 12.4, -12.4, 8.4, 10.8, 11.1, "#FFF8EC", name="cceil")
    join([bx(X - 12.2, X + 12.2, 7.9, 8.0, 0, 2.6, "#2F8F6A"), bx(X - 12.0, X - 11.9, -12, 8, 0, 2.6, "#2F8F6A"), bx(X + 11.9, X + 12.0, -12, 8, 0, 2.6, "#2F8F6A")], "cwain")
    # windows (left) with paper snowflakes
    join([bx(X - 11.98, X - 11.9, y0, y0 + 4.0, 3.4, 8.4, mat("#E6F0FF", 0.3, emit=1.5)) for y0 in (-9.0, -3.0, 3.0)] +
         [bx(X - 11.95, X - 11.75, y0 - 0.2, y0 + 4.2, 3.2, 3.4, "#FFFFFF") for y0 in (-9.0, -3.0, 3.0)], "cwin")
    join([flake_at((X - 11.7, y0 + 2.0, 6.4), 0.8, "+x") for y0 in (-9.0, -3.0, 3.0)], "cflakes")
    # chalkboard with chalk words (spelling) + teacher desk
    P = [bx(X - 8.6, X + 6.6, 7.6, 7.85, 2.8, 7.8, "#8A5A34", 0.04), bx(X - 8.3, X + 6.3, 7.52, 7.62, 3.1, 7.5, "#2F4F3F")]
    rs = random.Random(5)
    for i in range(6):
        x0 = X - 7.6 + rs.uniform(0, 3); z = 7.0 - i * 0.62
        P.append(bx(x0, x0 + rs.uniform(1.6, 4.8), 7.48, 7.52, z, z + 0.09, "#EDEDED"))
    join(P, "chalkboard")
    join([bx(X + 7.6, X + 11.4, 4.2, 6.4, 2.9, 3.2, "#8A5A34", 0.04)] + [bx(X + x - 0.12, X + x + 0.12, y - 0.12, y + 0.12, 0, 2.9, "#6B4426") for x in (7.8, 11.2) for y in (4.4, 6.2)] +
         [ball(0.45, (X + 10.6, 5.4, 3.6), "#E8463A")], "tdesk")
    # wreath + paper chain over the board
    paper_chain((X - 8.4, 7.3, 9.4), (X + 6.4, 7.3, 9.4), 30, 0.7, "cchain")
    # desks (2 rows x 3) + chairs, test sheets
    D["DESKS"] = []
    P = []
    for ry in (-0.6, -6.2):
        for x in (-6.5, 0.0, 6.5):
            dx_, dy_ = X + x, ry
            D["DESKS"].append((dx_, dy_))
            P += [bx(dx_ - 1.5, dx_ + 1.5, dy_ + 1.2, dy_ + 2.8, 2.85, 3.1, "#C9A26A", 0.04)]
            P += [bx(dx_ + sx - 0.1, dx_ + sx + 0.1, dy_ + 1.3, dy_ + 2.7, 0, 2.85, "#7D838C") for sx in (-1.3, 1.3)]
            P += [bx(dx_ - 0.9, dx_ + 0.9, dy_ - 0.9, dy_ + 0.9, 1.38, 1.62, "#3B82F6", 0.05),
                  bx(dx_ - 0.9, dx_ + 0.9, dy_ - 1.0, dy_ - 0.8, 2.4, 3.6, "#3B82F6", 0.05)]
            P += [bx(dx_ + sx - 0.07, dx_ + sx + 0.07, dy_ + sy - 0.07, dy_ + sy + 0.07, 0, 1.4, "#8A9099") for sx in (-0.8, 0.8) for sy in (-0.8, 0.8)]
            P += [bx(dx_ - 0.55, dx_ + 0.55, dy_ + 1.5, dy_ + 2.3, 3.1, 3.13, "#FFFFFF")]
    join(P, "cdesks")
    addlight("class", area_light((X, -2, 10.5), (X, -2, 0), 2600, 12, "#FFEBD0"))
    addlight("class", area_light((X - 10, -2, 7), (X, -2, 3), 1200, 8, "#E6F0FF"))
    addlight("class", point_light((X + 2, 5, 8), "#FFD9A8", 300, 1.5))


# =============================================================================== CAST
def build_cast():
    toby = Toby(); dj = Dancer(); jay = Jay()
    gl = Blox("gladys", skin="tan", shirt="#C8323C", pants="#3A3A3A", shoes="#5A3A22", arms="#C8323C", hair=("bun", "#CFCFD4"),
              extras=[("hands",), ("stripe", "#FFFFFF"), ("roundglasses", "#B8892A"), ("pearls", "#FFFFFF")], face="smug")
    # ugly-sweater details: green dots on the white band + a little tree on the belly + a star
    for i in range(7):
        ball(0.12, (-0.9 + i * 0.3, -0.53, 1.2), "#2FA05A", parent=gl.hip, name="gl_dot")
    prism([(-0.45, 0), (0.45, 0), (0, 0.75)], 0.06, (0, -0.52, 0.25), "#2FA05A", parent=gl.hip, name="gl_tree").rotation_euler = (math.pi / 2, 0, 0)
    ball(0.1, (0, -0.56, 1.0), "#F2C230", parent=gl.hip, name="gl_star")
    tw = [Townie(i, party=False) for i in range(20)]
    for i, col in ((0, "#3B82F6"), (3, "#E8463A"), (5, "#22B573"), (9, "#F2C230"), (13, "#8E5CF2"), (16, "#F25CA2")):
        tw[i]._hat("beanie", col, "#FFFFFF")
    for i, col in ((1, "#2FA05A"), (4, "#D8262A"), (7, "#F2C230"), (11, "#2EC4D6"), (14, "#E8463A"), (18, "#22B573")):
        tw[i]._extra("scarf", col)
    choir = []
    skins = ("light", "brown", "tan", "dark", "light", "tan", "brown", "light")
    hairs = (("ponytail", "#8B4A2B"), ("short", "#1E140E"), ("curly", "#3A2414"), ("short", "#2A1A10"), ("long", "#D9A441"),
             ("pigtails", "#1E140E"), ("spiky", "#1E140E"), ("bun", "#5A3A22"))
    for i in range(8):
        c = Blox(f"choir{i}", skin=skins[i], shirt="#B71C1C", pants="#B71C1C", shoes="#2A2A2A", arms="#B71C1C", hair=hairs[i],
                 extras=[("hands",), ("scarf", "#FFFFFF")], face=("happy", "talk")[i % 2])
        choir.append(c)
    D.update(toby=toby, dj=dj, jay=jay, gl=gl, tw=tw, choir=choir)
    D["cast"] = [toby, dj.c, jay, gl] + tw + choir
    D["defface"] = {"toby": "neutral", "dancer": "happy", "jay": "grin", "gladys": "smug"}
    # Toby's extras (hidden unless used): tangle of lit light strings, frosting, cookie, wrapping + bow
    D["tobyx"] = {}
    tm = [mat(c, 0.3, emit=3.5) for c in ("#FFD34A", "#FF6B6B", "#6BD1FF", "#9BE36B")]
    P = []; Q = []
    for i in range(64):                       # helix around the torso + pinned arms
        a = i * 0.62; z = 0.15 + i * 0.033
        r = 1.95 + 0.1 * math.sin(i * 1.7)
        P.append(ball(0.15, (r * math.cos(a), 0.75 * r * math.sin(a), z), tm[i % 4]))
    for i in range(63):
        a0, a1 = i * 0.62, (i + 1) * 0.62
        r0 = 1.95 + 0.1 * math.sin(i * 1.7); r1 = 1.95 + 0.1 * math.sin((i + 1) * 1.7)
        w = cyl(1, 1, (0, 0, 0), "#1E3A1E", 5, 0.0)
        place_between(w, (r0 * math.cos(a0), 0.75 * r0 * math.sin(a0), 0.15 + i * 0.033), (r1 * math.cos(a1), 0.75 * r1 * math.sin(a1), 0.15 + (i + 1) * 0.033), 0.04)
        Q.append(w)
    tg = join(P + Q, "tangle"); tg.parent = toby.hip; tg.location = (0, 0, 0)
    D["tobyx"]["tangle"] = tg
    fr = join([ball(0.26, (-0.38, -0.66, 0.28), "#FFFFFF", sx=1.3, sy=0.4, sz=0.8), ball(0.16, (-0.05, -0.66, 0.16), "#FFFFFF", sx=1.4, sy=0.4, sz=0.7),
               ball(0.5, (0.15, 0.0, 1.9), "#FFFFFF", sx=1.2, sy=1.2, sz=0.5), ball(0.2, (-0.5, -0.45, 1.62), "#FFFFFF", sz=1.4),
               ball(0.16, (0.45, -0.6, 1.55), "#FFFFFF", sz=1.6)], "frosting")
    fr.parent = toby.headpiv; D["tobyx"]["frost"] = fr
    ck = join([cyl(0.3, 0.1, (0.42, -0.68, 0.4), "#D99A4E", 20, 0.02, rot=(math.pi / 2, 0, 0)),
               ball(0.06, (0.35, -0.74, 0.45), "#5A3A22"), ball(0.06, (0.5, -0.74, 0.33), "#5A3A22")], "cookie")
    ck.parent = toby.headpiv; D["tobyx"]["cookie"] = ck
    wr = join([box((2.5, 1.5, 4.2), (0, 0, 2.05), "#D8262A", 0.08), box((0.35, 1.56, 4.24), (0, 0, 2.05), "#F2C230", 0.0),
               box((2.56, 0.35, 4.24), (0, 0, 2.05), "#F2C230", 0.0), box((2.56, 1.56, 0.35), (0, 0, 2.6), "#F2C230", 0.0)], "wrap")
    D["tobyx"]["wrap"] = wr; wr.rotation_mode = 'XYZ'
    bow = join([ball(0.28, (-0.3, 0, 0), "#E3262E", sx=1.2, sy=0.5, sz=0.8), ball(0.28, (0.3, 0, 0), "#E3262E", sx=1.2, sy=0.5, sz=0.8),
                ball(0.14, (0, 0, 0), "#F2C230"), box((0.16, 0.08, 0.45), (-0.16, 0, -0.26), "#E3262E", 0.02, rot=(0, 0.4, 0)),
                box((0.16, 0.08, 0.45), (0.16, 0, -0.26), "#E3262E", 0.02, rot=(0, -0.4, 0))], "bow")
    bow.parent = toby.headpiv; bow.location = (0.4, -0.1, 1.86); bow.rotation_euler = (0, 0.35, 0)
    D["tobyx"]["bow"] = bow


# =============================================================================== PROPS
def build_props():
    D["props"] = []

    def reg(k, o):
        D[k] = o; D["props"].append(k); o.rotation_mode = 'XYZ'; return o

    # clipboard (local: board in the x/z plane, faces -y; origin = bottom clip edge centre)
    P = [box((1.3, 0.08, 1.7), (0, 0, 0.85), "#B98A55", 0.03), box((1.1, 0.03, 1.4), (0, -0.05, 0.8), "#FFFFFF", 0.0),
         box((0.6, 0.12, 0.22), (0, -0.04, 1.62), "#B8BEC6", 0.03)]
    P += [box((0.8, 0.02, 0.05), (0, -0.07, 1.25 - k * 0.22), "#5A6B8C", 0.0) for k in range(4)]
    reg("clip", joinb(P, "clipboard"))
    reg("pen", joinb([cyl(0.05, 0.9, (0, 0, 0.45), "#2E5BD8", 8, 0.0)], "pen"))
    # BIG RED BUTTON box (origin = bottom centre): yellow box + black ring + red dome (dome is a child: it presses)
    P = [box((1.5, 1.0, 0.6), (0, 0, 0.3), "#F2C230", 0.08), cyl(0.5, 0.1, (0, 0, 0.62), "#1E1E22", 24, 0.02),
         box((1.3, 0.04, 0.12), (0, -0.52, 0.22), "#1E1E22", 0.0), box((1.3, 0.04, 0.12), (0, -0.52, 0.42), "#1E1E22", 0.0)]
    btn = reg("btn", joinb(P, "btnbox"))
    dome = ball(0.42, (0, 0, 0), mat(RED_BTN, 0.18, emit=0.35), sz=0.62, name="btndome"); dome.parent = btn; dome.location = (0, 0, 0.67)
    D["dome"] = dome
    glint = ball(0.08, (0, 0, 0), mat("#FFFFFF", 0.2, emit=8.0), name="btnglint"); glint.parent = btn; glint.location = (-0.16, -0.2, 0.86)
    D["glint"] = glint
    D["cable_dyn"] = cyl(1, 1, (0, 0, -80), "#111111", 6, 0.0, name="cabledyn")
    # SNOW MACHINE (origin = bottom centre, nozzle toward -y)
    def snow_machine(name):
        p = empty((0, 0, -80), name=name); p.rotation_mode = 'XYZ'
        P = [box((2.4, 1.8, 1.6), (0, 0, 0.9), "#F4F6F8", 0.12), cyl(0.42, 0.9, (0, -1.25, 1.05), "#B8BEC6", 20, 0.04, rot=(math.pi / 2, 0, 0)),
             cyl(0.5, 0.15, (0, -1.7, 1.05), "#7D838C", 20, 0.03, rot=(math.pi / 2, 0, 0)),
             box((0.25, 0.25, 0.2), (-0.9, -0.6, 0.0), "#555560", 0.03), box((0.25, 0.25, 0.2), (0.9, -0.6, 0.0), "#555560", 0.03),
             box((0.25, 0.25, 0.2), (-0.9, 0.6, 0.0), "#555560", 0.03), box((0.25, 0.25, 0.2), (0.9, 0.6, 0.0), "#555560", 0.03),
             ball(0.12, (0.85, -0.92, 1.45), mat("#39FF88", 0.3, emit=3.0))]
        o = joinb(P, name + "_body"); o.parent = p
        f = paper_flake(0.48, mat("#5AB8F0", 0.4, emit=0.4), name=name + "_sticker"); f.parent = p; f.location = (0.0, -0.93, 0.95)
        f2 = paper_flake(0.48, mat("#5AB8F0", 0.4, emit=0.4), name=name + "_sticker2"); f2.parent = p; f2.location = (1.23, 0.0, 0.95)
        f2.rotation_euler = (0, 0, math.pi / 2)
        return p
    reg("mach", snow_machine("mach"))           # on the cart (hallway)
    reg("machC", snow_machine("machC"))         # on the catwalk (gym)
    # rolling cart (origin = floor centre)
    P = [box((3.2, 2.0, 0.15), (0, 0, 2.9), "#8A9099", 0.04), box((3.2, 2.0, 0.15), (0, 0, 1.0), "#8A9099", 0.04)]
    for sx in (-1.5, 1.5):
        for sy in (-0.9, 0.9):
            P += [cyl(0.07, 2.6, (sx, sy, 1.7), "#5E6470", 8, 0.0), ball(0.22, (sx, sy, 0.22), "#2A2A2E")]
    P.append(cyl(0.06, 1.8, (1.55, 0, 3.6), "#5E6470", 8, 0.0, rot=(math.pi / 2, 0, 0)))
    reg("cart", joinb(P, "cart"))
    P = [box((1.8, 1.8, 0.24), (0, 0, 1.8), "#C8372D", 0.05), box((1.8, 0.2, 1.1), (0, 0.9, 3.15), "#C8372D", 0.05)]
    P += [box((0.14, 0.14, 3.7), (sx, 0.85, 1.85), "#8A9099", 0.0) for sx in (-0.8, 0.8)] + [box((0.14, 0.14, 1.7), (sx, -0.8, 0.85), "#8A9099", 0.0) for sx in (-0.8, 0.8)]
    reg("fchair", joinb(P, "fchair"))
    # ladder (origin = middle, long along x) and a standing ladder (A-frame)
    P = [box((7.0, 0.15, 0.2), (0, -0.55, 0), "#C9CDD3", 0.03), box((7.0, 0.15, 0.2), (0, 0.55, 0), "#C9CDD3", 0.03)]
    P += [cyl(0.06, 1.1, (x, 0, 0), "#C9CDD3", 8, 0.0, rot=(math.pi / 2, 0, 0)) for x in (-3, -2, -1, 0, 1, 2, 3)]
    reg("ladder", joinb(P, "ladder"))
    P = []
    for sy, ang in ((-1, 0.22), (1, -0.22)):
        for sx in (-0.75, 0.75):
            P.append(box((0.18, 0.18, 7.2), (sx, sy * 0.8, 3.5), "#E0B048", 0.03, rot=(ang, 0, 0)))
    P += [box((1.5, 0.12, 0.14), (0, -0.8 + 0.78 * (z / 7.0) * 1.0, z), "#E0B048", 0.02) for z in (1.4, 2.8, 4.2, 5.6)]
    P.append(box((1.7, 0.9, 0.2), (0, 0, 7.0), "#E0B048", 0.03))
    reg("aladder", joinb(P, "aladder"))
    # box of light strings
    tm = [mat(c, 0.3, emit=3.0) for c in ("#FFD34A", "#FF6B6B", "#6BD1FF", "#9BE36B")]
    def lightbox(name):
        P = [box((1.5, 1.1, 0.9), (0, 0, 0.45), "#C08A50", 0.05), box((1.55, 0.06, 0.25), (0, -0.55, 0.85), "#D9A66A", 0.0)]
        rs = random.Random(len(name))
        P += [ball(0.16, (rs.uniform(-0.55, 0.55), rs.uniform(-0.35, 0.35), 0.95 + rs.uniform(0, 0.25)), tm[i % 4]) for i in range(11)]
        return joinb(P, name)
    reg("lbox", lightbox("lbox")); reg("lbox2", lightbox("lbox2")); reg("lbox3", lightbox("lbox3"))
    # giant cardboard candy cane (origin = bottom)
    P = []
    for k in range(10):
        P.append(cyl(0.32, 0.5, (0, 0, 0.25 + k * 0.5), ("#E8463A", "#FFFFFF")[k % 2], 16, 0.0))
    for k in range(8):
        a = math.pi * k / 7
        P.append(ball(0.33, (0.8 - 0.8 * math.cos(a), 0, 5.0 + 0.8 * math.sin(a)), ("#E8463A", "#FFFFFF")[k % 2]))
    reg("cane", joinb(P, "cane"))
    # handbells (origin = handle top)
    for i in range(12):
        P = [cyl(0.08, 0.6, (0, 0, -0.3), "#1E1E22", 8, 0.0), cone(0.38, 0.14, 0.6, (0, 0, -0.85), mat("#E0B048", 0.2, metal=0.8), 16),
             ball(0.08, (0, 0, -1.2), "#B98A2E")]
        reg(f"bell{i}", joinb(P, f"bell{i}"))
    # tinsel garland (gold) - origin at its middle, along x
    P = []
    for k in range(26):
        u = k / 25.0
        P.append(ball(0.16, ((u - 0.5) * 5.0, 0, -0.9 * math.sin(math.pi * u)), mat(("#F2C230", "#E0E6EE")[k % 2], 0.2, metal=0.7)))
    reg("tinsel", joinb(P, "tinsel"))
    # cookie tray + frosting bag, wrapping roll, the star for the tree
    P = [box((2.0, 1.3, 0.1), (0, 0, 0.05), "#C9CDD3", 0.03)]
    P += [cyl(0.24, 0.08, (x, y, 0.14), "#D99A4E", 16, 0.01) for x in (-0.6, 0, 0.6) for y in (-0.3, 0.3)]
    P += [cyl(0.2, 0.03, (x, y, 0.19), ("#FFFFFF", "#F25CA2", "#7FD3F5")[int((x + 0.6) / 0.6) % 3], 16, 0.0) for x in (-0.6, 0, 0.6) for y in (-0.3, 0.3)]
    reg("tray", joinb(P, "tray"))
    reg("fbag", joinb([cone(0.28, 0.04, 0.9, (0, 0, -0.45), "#F4F6F8", 12, rot=(0, 0, 0)), cyl(0.28, 0.2, (0, 0, 0.1), "#F25CA2", 12, 0.0)], "fbag"))
    reg("roll", joinb([cyl(0.3, 3.0, (0, 0, 0), "#D8262A", 16, 0.02, rot=(0, math.pi / 2, 0))] +
                      [cyl(0.31, 0.12, (x, 0, 0), "#F2C230", 16, 0.0, rot=(0, math.pi / 2, 0)) for x in (-1.0, 0, 1.0)], "roll"))
    st = prism([(math.cos(math.pi / 2 + k * math.pi / 5) * (0.8 if k % 2 == 0 else 0.35), math.sin(math.pi / 2 + k * math.pi / 5) * (0.8 if k % 2 == 0 else 0.35))
                for k in range(10)], 0.2, (0, 0, 0), mat("#FFD34A", 0.3, emit=3.0), name="star")
    reg("star", bake(st))
    # frosting squirt (a white blob stream)
    reg("squirt", joinb([ball(0.14 + 0.02 * k, (0, -0.35 * k, 0), "#FFFFFF") for k in range(6)], "squirt"))
    # lunch tray
    reg("ltray", joinb([box((1.8, 1.2, 0.1), (0, 0, 0), "#E88A3A", 0.03), cyl(0.3, 0.12, (-0.45, 0, 0.1), "#F2E6C9", 16, 0.0),
                        box((0.6, 0.5, 0.25), (0.45, 0.1, 0.15), "#9BE36B", 0.03), cyl(0.15, 0.5, (0.45, -0.35, 0.3), "#FFFFFF", 12, 0.0)], "ltray"))
    for i in range(3):
        reg(f"ltray{i}", joinb([box((1.8, 1.2, 0.1), (0, 0, 0), ("#3B82F6", "#22B573", "#F25CA2")[i], 0.03), cyl(0.3, 0.12, (-0.45, 0, 0.1), "#F2E6C9", 16, 0.0)], f"ltray{i}"))
    # presents for the kids to place around present-Toby
    for i, (c, rib) in enumerate((("#3B82F6", "#FFFFFF"), ("#2FA05A", "#F2C230"), ("#F25CA2", "#FFFFFF"))):
        reg(f"gift{i}", joinb([box((1.1, 1.1, 0.9), (0, 0, 0.45), c, 0.05), box((1.14, 0.18, 0.94), (0, 0, 0.45), rib, 0.0),
                               box((0.18, 1.14, 0.94), (0, 0, 0.45), rib, 0.0)], f"gift{i}"))
    # day labels (MON / TUE / WED / FRI) – parented to the camera each frame
    D["labels"] = {}
    for k in ("MON", "TUE", "WED", "FRI"):
        p = empty((0, 0, -80), name="lab_" + k)
        t1 = text3d(k, (0, 0, 0), 1.0, mat("#FFFFFF", 0.4, emit=1.2), 0.02, rot=(0, 0, 0), align='LEFT', name="labt_" + k); t1.parent = p
        t2 = text3d(k, (0.05, -0.05, -0.02), 1.0, mat("#141420", 0.5), 0.02, rot=(0, 0, 0), align='LEFT', name="labs_" + k); t2.parent = p
        D["labels"][k] = p
        show(p, False)
    # sparkle for the dome (a 4-point star)
    sp = prism([(math.cos(k * math.pi / 4) * (0.45 if k % 2 == 0 else 0.08), math.sin(k * math.pi / 4) * (0.45 if k % 2 == 0 else 0.08)) for k in range(8)],
               0.02, (0, 0, 0), mat("#FFFFFF", 0.2, emit=8.0), name="sparkle")
    reg("sparkle", bake(sp))
    # click flash ring
    reg("flash", torus(0.6, 0.06, (0, 0, 0), mat("#FFF4C8", 0.2, emit=6.0), seg=24, mseg=6, name="flashring"))
    # snow plume puffs from the nozzle
    D["plume"] = [ball(0.32, (0, 0, -80), mat("#FFFFFF", 0.6, emit=0.4), name=f"plume{i}") for i in range(12)]
    # the gym's fake snow (big flakes, readable from the back of the gym)
    D["snow"] = SnowFX(size=(46, 30, 18), n=(420, 760), seed=4, flake=(0.1, 0.2), name="gsnow")
    D["snowH"] = SnowFX(size=(16, 16, 10), n=(60, 140), seed=8, flake=(0.08, 0.16), name="hsnow")   # (unused in v1: kept hidden)


def label(S, txt, t, t0, t1):
    if not (t0 <= t < t1): return
    p = D["labels"][txt]; show(p, True)
    cm = S.camera
    lens = cm.data.lens
    dist = 3.0
    hh = dist * 18.0 / lens                       # half visible height (sensor 36, portrait: fitted vertically)
    hw = hh * 1080 / 1920
    p.parent = cm
    k = 1.0 + 0.25 * (1 - eout(clamp((t - t0) / 0.15)))
    sz = hh * 0.11 * k
    p.location = (-hw * 0.86, hh * 0.72, -dist)
    p.rotation_euler = (0, 0, 0)
    p.scale = (sz, sz, sz)


# =============================================================================== per-frame reset
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.root.parent = None
        c.root.rotation_mode = 'XYZ'
        c.root.scale = (1, 1, 1)
        c.shL.scale = c.shR.scale = (1, 1, 1)
        c.at(2000 + i * 30, 2000, 0); c.pose(); c.face(D["defface"].get(c.name, "happy" if not c.name.startswith("choir") else ("happy", "talk")[int(c.name[-1]) % 2]))
        show(c.root, True)
    for k in D["props"]:
        o = D[k]; o.parent = None; o.scale = (1, 1, 1); o.location = (0, 0, -80); show(o, False)
        o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, 0)
    for k, o in D["tobyx"].items():
        show(o, False)
    w = D["tobyx"]["wrap"]; w.parent = None; w.location = (0, 0, -80); w.scale = (1, 1, 1); w.rotation_euler = (0, 0, 0)
    D["dome"].location = (0, 0, 0.67); D["glint"].hide_render = False
    show(D["cable_dyn"], False); D["cable_dyn"].location = (0, 0, -80)
    for p in D["labels"].values(): show(p, False); p.parent = None; p.location = (0, 0, -80)
    for o in D["plume"]: o.hide_render = True; o.location = (0, 0, -80)
    D["snow"].on(False); D["snowH"].on(False)
    D["beam"].location = (0, 0, -80)
    D.update(tgt=None, keyp_override=None, room=None, beam_vis=False)
    setmood("hall")


def place(key, loc, rot=(0, 0, 0), parent=None, scale=None):
    o = D[key]; show(o, True); o.parent = parent; o.location = Vector(loc)
    if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = Euler(rot).to_quaternion()
    else: o.rotation_euler = Euler(rot)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o


def grip(key, c, side="R", along=1.95, off=(0, 0, 0), rot=(0, 0, 0)):
    """Parent a prop to a figure's shoulder (local -z runs along the arm)."""
    o = D[key]; show(o, True)
    o.parent = c.shR if side == "R" else c.shL
    o.location = Vector((0, 0, -along)) + Vector(off); o.rotation_euler = Euler(rot)
    return o


# =============================================================================== people helpers
def stand(c, x, y, yaw, face=None, t=0.0, seed=0, amt=0.25, z=0.0, **kw):
    c.at(x, y, yaw, z=z); c.idle(t, seed, amt, **kw)
    if face: c.face(face)
    return c


def walker(c, p0, p1, t, t0, t1, face=None, speed_phase=1.6):
    """Walk from p0 to p1 between t0 and t1 (holds at the ends)."""
    p0, p1 = Vector(p0), Vector(p1)
    u = clamp((t - t0) / max(1e-3, t1 - t0))
    p = p0.lerp(p1, u)
    yaw = yaw_to(p0.x, p0.y, p1.x, p1.y)
    c.at(p.x, p.y, yaw)
    if 0 < u < 1: c.walk(t * speed_phase, 0.8)
    else: c.idle(t, 3, 0.3)
    if face: c.face(face)
    return p


def dancer_at(t, x, y, yaw=None, z=0.0, amt=1.0, speed=1.0, style=None):
    dj = D["dj"]
    if yaw is None:
        cx, cy = camxy(); yaw = yaw_to(x, y, cx, cy)
    dj.at(x, y, yaw, z); dj.dance(t, style=style, speed=speed, amt=amt)
    return dj.c


def gl_clip(c, t, read=True, side="L", fwd=62):
    """Miss Gladys holds her clipboard up in front of her chest (left hand), the paper toward her."""
    sh = c.shL if side == "L" else c.shR
    sh.rotation_euler = (math.radians(-fwd), math.radians(-30 if side == "L" else 30), 0)
    hp = hand_c(c, side, 1.95)
    yaw = c.root.rotation_euler.z
    f = Vector((math.sin(yaw), -math.cos(yaw), 0))
    o = place("clip", hp + Vector((0, 0, -0.45)) + f * 0.15, (math.radians(24), 0, yaw + math.pi))
    if read:
        c.headpiv.rotation_euler = (math.radians(18), 0, 0)
    return o


def hold_btn(c, t, lift=0.0, hug=True):
    """Hold the button box with both hands in front (lift 0 = chest, 1 = over the head)."""
    if lift < 0.5:
        f = lerp(42, 70, lift * 2) if hug else 55
        c.shL.rotation_euler = (math.radians(-f), math.radians(-24), 0)
        c.shR.rotation_euler = (math.radians(-f), math.radians(24), 0)
    else:
        f = lerp(70, 172, (lift - 0.5) * 2)
        c.shL.rotation_euler = (math.radians(-f), math.radians(-14), 0)
        c.shR.rotation_euler = (math.radians(-f), math.radians(14), 0)
    hp = (hand_c(c, "L", 1.95) + hand_c(c, "R", 1.95)) / 2
    yaw = c.root.rotation_euler.z
    up = 0.15 if lift >= 0.5 else -0.05
    o = place("btn", hp + Vector((0, 0, up)), (0, 0, yaw))
    return o


def bells(t, figs, start=0, ring=True, up=False):
    """Choir kids ring hand bells (right hand)."""
    for i, c in enumerate(figs):
        ph = math.sin(t * 9.0 + i * 1.3)
        f = (150 if up else 70) + 14 * ph * (1 if ring else 0.2)
        c.shR.rotation_euler = (math.radians(-f), math.radians(-8), 0)
        grip(f"bell{(start + i) % 12}", c, "R", 1.9, (0, 0, -0.05), (math.radians(180), 0, 0))


def cable_to(p):
    """Gym cable: from the drop point by the curtain to the button box at p (world)."""
    a = D["cable_drop"]; b = Vector(p)
    o = D["cable_dyn"]; show(o, True)
    place_between(o, a, b, 0.07)


# =============================================================================== SHOTS
def make_shots(S):
    T = D["T"]; sp = T["span"]
    shots = []
    toby, gl, jay, tw, choir, dj = D["toby"], D["gl"], D["jay"], D["tw"], D["choir"], D["dj"]
    TX = D["tobyx"]

    def shot(t0, fn, place_, desc, kind="", people=1):
        shots.append((t0, fn, place_, desc, kind, people))

    def W(b, i, d=None):
        L = T.get(b, [])
        if -len(L) <= i < len(L): return L[i]
        return d if d is not None else sp[b][0]

    ME = {k: T[k] for k in ("refrain1", "refrain2", "refrain3", "refrain4", "refrain5")}

    # ================================================================ HALLWAY
    TB0 = Vector((0.0, 1.6)); GL0 = Vector((3.3, 3.4)); CART0 = Vector((-3.0, -0.3))

    def hall_cart(machine=True):
        yaw = math.radians(18)
        place("cart", (CART0.x, CART0.y, 0), (0, 0, yaw))
        if machine: place("mach", (CART0.x - 0.45, CART0.y + 0.3, 3.0), (0, 0, yaw + math.radians(-20)), scale=0.9)
        bp = Vector((CART0.x + 0.75, CART0.y - 0.45, 3.0))       # front corner toward Toby + the lens
        place("btn", bp, (0, 0, yaw + math.radians(-30)), scale=1.0)
        return bp

    def hall_kids(t, mode="busy", skip=()):
        """Kids rushing past with Christmas jobs (hook / refrain 1 / notyet). Separate lanes (x) so nobody walks through anybody:
        x -5.4 lights-box kid (toward us) · x -2.2 two choir kids ringing bells · x +2.6 ladder pair (away) · x +5.6 candy-cane kid (away)."""
        if "ladder" not in skip:
            y0 = lerp(8.5, 24.0, (t * 0.22 + 0.15) % 1.0)
            a, b = tw[0], tw[1]
            a.at(1.0, y0, 180); b.at(1.0, y0 + 7.0, 180)
            for c, ph in ((a, 0), (b, 0.5)):
                c.walk(t * 1.6 + ph, 0.55)
                c.shL.rotation_euler = (math.radians(-80), math.radians(-14), 0); c.shR.rotation_euler = (math.radians(-80), math.radians(14), 0)
            # a carries the front end over the shoulder (arms up), b the back end
            a.shL.rotation_euler = (math.radians(-165), math.radians(-14), 0); a.shR.rotation_euler = (math.radians(-165), math.radians(14), 0)
            ha = (hand_c(a, "L", 1.95) + hand_c(a, "R", 1.95)) / 2; hb = (hand_c(b, "L", 1.95) + hand_c(b, "R", 1.95)) / 2
            lad = place("ladder", (ha + hb) / 2 + Vector((0, 0, 0.1)), (0, 0, 0))
            d = hb - ha; lad.rotation_mode = 'QUATERNION'
            lad.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(d.normalized()); lad.scale = (d.length / 7.0, 1, 1)
        if "lbox" not in skip:
            c = tw[2]; y = lerp(22.0, 6.0, (t * 0.18 + 0.2) % 1.0)
            c.at(-4.7, y, 0); c.walk(t * 1.7, 0.5); c.shL.rotation_euler = (math.radians(-55), math.radians(-20), 0); c.shR.rotation_euler = (math.radians(-55), math.radians(20), 0)
            hp = (hand_c(c, "L", 1.9) + hand_c(c, "R", 1.9)) / 2
            place("lbox", hp, (0, 0, 0))
        if "cane" not in skip:
            c = tw[3]; y = lerp(6.0, 24.0, (t * 0.16 + 0.1) % 1.0)
            c.at(4.9, y, 180); c.walk(t * 1.6 + 0.3, 0.5)
            c.shR.rotation_euler = (math.radians(-150), math.radians(12), 0)
            grip("cane", c, "R", 1.6, (0.0, 0.0, 0.0), (math.radians(180), 0, 0))
        if "choir" not in skip:
            for i, (x, y) in enumerate(((-1.0, 34.5), (1.8, 37.0))):
                c = choir[i]; c.at(x, y, 15 - 30 * i); c.idle(t, 20 + i, 0.4)
                c.face("talk" if (int(t * 3) + i) % 2 else "happy")
            bells(t, choir[:2], 0)
        if "tinsel" not in skip:                     # a kid throwing tinsel up toward the paper chain (far left lane)
            c = tw[4]; c.at(-5.0, 29.0, yaw_to(-5.0, 29.0, 0, 33)); c.idle(t, 4, 0.3)
            u = (t * 0.5) % 1.0
            c.shR.rotation_euler = (math.radians(-(60 + 110 * ease(u))), math.radians(-10), 0)
            c.shL.rotation_euler = (math.radians(-(60 + 110 * ease(u))), math.radians(10), 0)
            hp = (hand_c(c, "L", 1.9) + hand_c(c, "R", 1.9)) / 2
            place("tinsel", hp + Vector((0, 0, -0.1)), (0, 0, math.radians(90)), scale=(0.6, 1, 0.8))
        # background kids at their lockers (a step away from the doors)
        for i, (x, y, yaw) in enumerate(((-4.6, 35.0, -90), (4.6, 33.0, 90), (4.2, 38.5, 90))):
            c = tw[5 + i]; c.at(x, y, yaw); c.idle(t, 5 + i, 0.4); c.pose(armR=(40 + 15 * math.sin(t * 3 + i), 6), head=(0, 6, 0))

    def gl_hall(t, x, y, yaw, face="smug", clip=True, read=True, palm_u=0.0, palm_side="R", fwd=62):
        stand(gl, x, y, yaw, face, t, 7, 0.2)
        if clip: gl_clip(gl, t, read, fwd=fwd)
        if palm_u > 0: palm(gl, palm_side, palm_u)
        return gl

    # ---------------------------------------------------------------- HOOK (frame 0 designed first)
    t_s2 = W("hook", 8) - 0.04                       # 'I'
    t_r1 = sp["refrain1"][0]

    def toby_hand_up(t, x, y, yaw, u=1.0, face="neutral", side="R", amt=0.12, head=(0, 0, 0)):
        stand(toby, x, y, yaw, face, t, 1, amt, head=head)
        hand_up(toby, side, u)
        return toby

    def frame0(S, t):
        D["room"] = "HALL"; setmood("hall")
        hall_kids(t)
        hall_cart()
        gl_hall(t, GL0.x, GL0.y, cheat(GL0.x, GL0.y, TB0.x, TB0.y + 1.0, 0.55))
        toby_hand_up(t, TB0.x, TB0.y, 8, 1.0, side="L")
        cam(S, t, 0.0, t_s2, (0.9, -7.6, 6.7), (0.8, -6.8, 6.6), (-0.3, 6.0, 4.6), (-0.3, 6.0, 4.6), lens=21, k=0.4)

    shot(0.0, frame0, "A", "FRAME 0: busy hallway, Toby alone with his hand up (empty hands), Miss Gladys + the cart with the snow machine and the BIG RED BUTTON beside him; slow push", "", 2)

    def hook2(S, t):                                 # 'I have no job.' - a box is handed past his raised hand
        D["room"] = "HALL"; setmood("hall")
        hall_kids(t, skip=("lbox", "ladder"))
        hall_cart()
        gl_hall(t, GL0.x + 1.8, GL0.y + 4.0, cheat(GL0.x + 1.8, GL0.y + 4.0, TB0.x, TB0.y + 1.0, 0.4))
        toby_hand_up(t, TB0.x, TB0.y, 4, 1.0, side="L")
        a, b = tw[2], tw[8]
        a.at(TB0.x - 3.6, TB0.y + 2.8, yaw_to(TB0.x - 3.6, TB0.y + 2.8, TB0.x + 3.6, TB0.y + 2.4)); a.idle(t, 2, 0.2)
        b.at(TB0.x + 3.6, TB0.y + 2.4, yaw_to(TB0.x + 3.6, TB0.y + 2.4, TB0.x - 3.6, TB0.y + 2.8)); b.idle(t, 8, 0.2)
        u = clamp((t - (t_s2 + 0.1)) / 0.75)
        for c in (a, b):
            c.shL.rotation_euler = (math.radians(-78), math.radians(-16), 0); c.shR.rotation_euler = (math.radians(-78), math.radians(16), 0)
        ha = (hand_c(a, "L", 1.95) + hand_c(a, "R", 1.95)) / 2; hb = (hand_c(b, "L", 1.95) + hand_c(b, "R", 1.95)) / 2
        p = ha.lerp(hb, ease(u)) + Vector((0, 0, 0.25 + 0.5 * math.sin(math.pi * u)))
        place("lbox2", p, (0, 0, math.radians(10)))
        a.face("happy"); b.face("grin")
        hp = toby.head_pos()
        cam(S, t, t_s2, t_r1, hp + Vector((1.2, -8.2, 1.6)), hp + Vector((1.0, -7.4, 1.4)), hp + Vector((-0.4, 0, -0.6)), lens=22)

    shot(t_s2, hook2, "A", "'I have no job.': medium on Toby, hand still up; two kids pass a box of lights right past his raised hand", "", 3)

    # ---------------------------------------------------------------- REFRAIN 1 (hallway): pumps, then ECU at her clipboard
    r1 = ME["refrain1"]
    t_r1b = r1[3] - 0.04

    def r1a(S, t):
        D["room"] = "HALL"; setmood("hall")
        hall_kids(t, skip=("ladder", "lbox"))
        hall_cart()
        k = sum(1 for x in r1[:3] if t >= x - 0.02)
        p = Vector((5.4, -4.6, 6.6)); g0 = Vector((1.4, 2.6, 4.8))
        C(S, p + (g0 - p).normalized() * (0.7 * k), g0, 23 + 1.5 * k)
        g = gl_hall(t, GL0.x - 0.3, GL0.y, cheat(GL0.x - 0.3, GL0.y, TB0.x, TB0.y, 0.4), "talk" if int(t * 6) % 2 else "smug")
        toby_hand_up(t, TB0.x, TB0.y, cheat(TB0.x, TB0.y, GL0.x, GL0.y, 0.4), pump(t, r1[:3]), side="R")

    shot(t_r1, r1a, "A", "R1 ME 1-3: low 3/4 from the left: Toby's hand pumps up past the lockers and paper chains while Miss Gladys reads jobs off her clipboard (punch-in on every ME)", "refrain", 2)

    def r1b(S, t):
        D["room"] = "HALL"; setmood("hall")
        hall_kids(t, skip=("ladder", "lbox", "cane"))
        hall_cart()
        gx, gy = GL0.x - 0.3, GL0.y
        cpos = Vector((gx + 1.2, gy - 5.4, 5.6))
        tx, ty = gx - 1.5, gy - 2.6
        g = gl_hall(t, gx, gy, yaw_mix(yaw_to(gx, gy, tx, ty), yaw_to(gx, gy, cpos.x, cpos.y), 0.65), "sideeye", read=False, fwd=70)
        gl.headpiv.rotation_euler = (math.radians(2), 0, math.radians(-22))
        stand(toby, tx, ty, cheat(tx, ty, gx, gy, 0.3), "neutral", t, 1, 0.12)
        hand_up(toby, "R", shoot(t, r1[3]) if t < r1[4] - 0.09 else pump(t, r1[4:]), lateral=True)
        C(S, cpos, Vector((gx - 0.9, gy, 5.0)), 22)

    shot(t_r1b, r1b, "A", "R1 ME 4-5: ECU at Miss Gladys: Toby's hand shoots up right in front of her clipboard, her eyes over the round glasses (sideeye)", "refrain CU", 2)

    # ---------------------------------------------------------------- NOT YET #1 (hallway)
    t_ny = sp["notyet1"][0]
    t_not1 = W("notyet1", 3)

    def notyet1(S, t):
        D["room"] = "HALL"; setmood("hall")
        hall_kids(t, skip=("ladder", "lbox"))
        hall_cart()
        flick = clamp((t - (t_ny + 0.25)) / 0.12) * (1 - clamp((t - (t_ny + 0.75)) / 0.12))
        gy = cheat(GL0.x, GL0.y, TB0.x, TB0.y, 0.35)
        g = gl_hall(t, GL0.x + 0.8, GL0.y + 0.6, cheat(GL0.x + 0.8, GL0.y + 0.6, TB0.x, TB0.y, 0.35), "smug", clip=True, read=False, palm_u=clamp((t - (t_not1 - 0.2)) / 0.2), palm_side="R")
        gl.headpiv.rotation_euler = (math.radians(4 + 10 * flick), 0, math.radians(-38 * flick))   # eyes flick to the red button
        if flick > 0.3: gl.face("sideeye")
        u = 1.0 - clamp((t - (W("notyet1", 4) + 0.05)) / 0.3)
        toby_hand_up(t, TB0.x, TB0.y, cheat(TB0.x, TB0.y, GL0.x, GL0.y, 0.5), u, side="L")
        cam(S, t, t_ny, sp["notyet1"][1], (-1.6, -7.6, 6.8), (-1.3, -6.6, 6.6), (0.6, 2.8, 4.0), (0.7, 2.8, 4.1), lens=22)

    shot(t_ny, notyet1, "A", "'Miss Gladys said, not yet.': 3/4 two-shot, the cart + red button in the foreground: her eyes flick to the button, the flat palm, Toby's hand goes down", "", 2)

    # ================================================================ GYM (day: decorating)
    MIC = D["MIC"]; CY, CZ = D["CW"]; MX = D["MX"]; TREE = D["TREE"]
    SR = Vector((GX + 17.0, 10.0))               # side stage (open floor by the stage-right wall, clear of the audience)
    T0 = Vector((SR.x - 1.4, SR.y - 0.8)); G0 = Vector((SR.x + 1.8, SR.y + 1.8))

    def stage_z(y): return SH if y >= 16.0 else 0.0

    def gym_base(t, night=False, choir_on=True, jay_on=True, jay_sing=True, dancer=None, machine=True, cart=True, hands_up=None):
        D["room"] = "GYM"; setmood("gymnight" if night else "gymday")
        if machine: place("machC", (MX, CY, CZ), (0, 0, 0))
        if cart:
            place("cart", (D["GCART"].x, D["GCART"].y, 0), (0, 0, math.radians(-10)))
        # choir on the risers (2 rows x 4, staggered)
        if choir_on:
            for i, c in enumerate(choir):
                row = i // 4; col = i % 4
                x = GX - 6.6 + col * 4.4 + (2.2 if row else 0.0)
                y = (22.0, 27.0)[row]; z = SH + (0.7, 2.1)[row]
                c.at(x, y, 0, z); c.idle(t, 11 + i, 0.3)
                c.face("talk" if (int(t * 4) + i) % 2 else "happy")
                if hands_up and "choir" in hands_up:
                    u = hands_up["choir"](i)
                    hand_up(c, "L", u)
            bells(t, choir, 2, up=False)
        if jay_on:
            jay.at(MIC[0], MIC[1] - 1.5, 0, SH); jay.idle(t, 9, 0.4)
            jay.face(("talk", "laugh")[int(t * 3) % 2] if jay_sing else "grin")
            jay.pose(armR=(70, 10), armL=(12, 10), head=(0, -4, 0), bob=0.04 * math.sin(t * 6))
        if dancer == "bg":
            dancer_at(t, GX + 12.6, 19.4, None, SH, amt=0.8)

    def day_crew(t, skip=()):
        """Kids decorating the gym in the day: one on a ladder hanging snowflakes, two carrying chairs/boxes."""
        if "lad" not in skip:
            place("aladder", (GX - 21.4, -2.0, 0), (0, 0, math.radians(90)))
            c = tw[9]; c.at(GX - 21.0, -2.0, -90, 4.2); c.idle(t, 9, 0.3)
            c.shR.rotation_euler = (math.radians(-(140 + 10 * math.sin(t * 2))), math.radians(-10), 0)
        if "walk" not in skip:
            c = tw[10]; walker(c, (GX + 20, 2.0), (GX + 4, 2.0), (t * 0.25) % 1.0, 0.0, 1.0)
            c.shL.rotation_euler = (math.radians(-55), math.radians(-20), 0); c.shR.rotation_euler = (math.radians(-55), math.radians(20), 0)
            hp = (hand_c(c, "L", 1.9) + hand_c(c, "R", 1.9)) / 2
            place("lbox3", hp, (0, 0, 0))
        if "tins" not in skip:
            c = tw[11]; c.at(GX + 20.5, 9.0, 90); c.idle(t, 11, 0.3)
            c.shR.rotation_euler = (math.radians(-150), math.radians(-6), 0); c.shL.rotation_euler = (math.radians(-150), math.radians(6), 0)
            hp = (hand_c(c, "L", 1.9) + hand_c(c, "R", 1.9)) / 2
            place("tinsel", hp, (0, 0, math.radians(90)), scale=(0.7, 1, 0.8))

    def spotlight_on(x, y, z):
        b = D["beam"]; b.location = (x, y, z + 6.0); b.rotation_euler = (0, 0, 0); D["beam_vis"] = True
        ds = D["dancer_spot"]; ds.location = (x + 0.5, y - 4.0, z + 12.6)
        ds.rotation_euler = (Vector((x, y, z)) - ds.location).to_track_quat('-Z', 'Y').to_euler()

    # ---------------------------------------------------------------- JOBS: Jay at the mic -> the choir with bells (one travelling shot)
    t_jobs = sp["jobs"][0]
    t_choir = W("jobs", 4) - 0.1
    t_dg = W("jobs", 8) - 0.05

    def jobs_people(t, dancer=False):
        gym_base(t, dancer=None)
        day_crew(t)
        if dancer:                                   # the Dancer only where the script names him (stilbibel 9 Dec)
            dancer_at(t, GX + 12.6, 19.4, None, SH, amt=0.8)
            spotlight_on(GX + 12.6, 19.4, SH)
        # Toby + Gladys watching from the gym floor (backs 3/4), Gladys ticking her clipboard
        stand(toby, GX - 4.8, 8.6, 180 + 14, "neutral", t, 1, 0.15)
        stand(gl, GX - 1.6, 10.0, 180 - 22, "smug", t, 7, 0.2); gl_clip(gl, t, True)

    def jobs1(S, t):
        jobs_people(t)
        camkeys(S, t, [(t_jobs, (GX - 7.6, 0.6, 9.6), (MIC[0] + 0.5, MIC[1], SH + 3.6), 23),
                       (t_choir - 0.15, (GX - 7.0, 1.4, 9.8), (MIC[0] + 0.8, MIC[1], SH + 3.8), 23),
                       (t_choir + 0.6, (GX - 2.0, 1.8, 11.0), (GX + 0.8, 24.0, SH + 3.8), 23),
                       (t_dg, (GX - 1.4, 2.6, 11.0), (GX + 1.0, 24.0, SH + 3.8), 23)])

    shot(t_jobs, jobs1, "B", "'Jay got a solo. The choir got bells.': gym (decorating), one slow travel from Jay at the plain mic to the choir ringing bells on the risers; Toby + Miss Gladys watch from the floor", "", 3)

    def jobs2(S, t):
        jobs_people(t, dancer=True)
        cam(S, t, t_dg, sp["jobs"][1], (GX + 1.0, 1.0, 9.6), (GX + 2.5, 2.6, 9.9), (GX + 11.0, 18.0, SH + 4.0), (GX + 11.5, 18.0, SH + 5.0), lens=23)

    shot(t_dg, jobs2, "B", "'The dancing guy, the spotlight.': the Dancer alone in a spotlight cone on stage; the snow machine sits up on the catwalk", "", 3)

    # ---------------------------------------------------------------- HE'S NOT IN THE SHOW
    t_show = sp["show"][0]

    def show_(S, t):
        gym_base(t, dancer=None)
        day_crew(t, skip=("walk",))
        dancer_at(t, GX + 12.6, 19.4, yaw_to(GX + 12.6, 19.4, GX + 4, 4), SH, amt=0.9)
        spotlight_on(GX + 12.6, 19.4, SH)
        gx, gy = GX + 6.2, 14.0
        stand(gl, gx, gy, yaw_to(gx, gy, GX + 1.0, 8.0) + 15, "smug", t, 7, 0.2)
        gl_clip(gl, t, True)
        gl.shR.rotation_euler = (math.radians(-70), math.radians(18), 0)
        grip("pen", gl, "R", 1.85, (0, 0, 0), (math.radians(180), 0, 0))
        shake = math.sin((t - t_show) * 13.0) * 16 * clamp((t - (W("show", 1) - 0.05)) / 0.15) * (1 - clamp((t - (W("show", 4) + 0.35)) / 0.2))
        gl.headpiv.rotation_euler = (math.radians(14), 0, math.radians(shake))
        stand(toby, GX - 0.6, 11.0, cheat(GX - 0.6, 11.0, GX + 8, 19, 0.35), "neutral", t, 1, 0.15)
        cam(S, t, t_show, sp["show"][1], (GX + 1.0, 2.6, 9.4), (GX + 1.6, 3.6, 9.2), (GX + 5.4, 15.0, 5.2), lens=23)

    shot(t_show, show_, "B", "'He's not in the show.': Miss Gladys at the stage edge runs her pen down the list and shakes her head; the Dancer keeps dancing in the spotlight; Toby watches", "", 3)

    # ---------------------------------------------------------------- REFRAIN 2 (gym decorating): hands at every task
    r2 = ME["refrain2"]
    TT = Vector((GX - 12.0, 5.4))                 # the decorating corner in front of the tree

    def deco_corner(t, give=None, toby_pos=None):
        gym_base(t, dancer=None, choir_on=True, jay_on=False)
        day_crew(t, skip=("walk",))
        # cookie table (a folding table) right of the tree
        place("tray", (GX - 8.6, 10.4, D["CTOP"]), (0, 0, 0.1))

    def r2a(S, t):
        deco_corner(t)
        gx, gy = GX - 6.0, 3.0
        stand(gl, gx, gy, cheat(gx, gy, GX - 9.2, 0.0, 0.35), "talk", t, 7, 0.2)
        # ME1: lights to kid A (left), ME2: cookie tray to kid B (right)
        a, b = tw[12], tw[13]
        stand(a, GX - 9.8, 4.8, cheat(GX - 9.8, 4.8, gx, gy, 0.3), "grin", t, 12, 0.2)
        stand(b, GX - 2.6, 0.6, cheat(GX - 2.6, 0.6, gx, gy, 0.3), "happy", t, 13, 0.2)
        u1 = ease(clamp((t - r2[0]) / 0.15)); u2 = ease(clamp((t - r2[1]) / 0.15))
        gl.shR.rotation_euler = (math.radians(-70), math.radians(-10 + 50 * u2), 0)
        a.shL.rotation_euler = (math.radians(-60 * u1), math.radians(-14), 0); a.shR.rotation_euler = (math.radians(-60 * u1), math.radians(14), 0)
        place("lbox", lerp(hand_c(gl, "R", 1.9), (hand_c(a, "L", 1.9) + hand_c(a, "R", 1.9)) / 2, u1) if u1 > 0 else hand_c(gl, "R", 1.9), (0, 0, 0.3))
        b.shL.rotation_euler = (math.radians(-60 * u2), math.radians(-14), 0); b.shR.rotation_euler = (math.radians(-60 * u2), math.radians(14), 0)
        if u2 > 0:
            place("tray", (hand_c(b, "L", 1.9) + hand_c(b, "R", 1.9)) / 2 + Vector((0, 0, 0.05)), (0, 0, 0.2))
        else:
            place("tray", hand_c(gl, "L", 1.9) + Vector((0, 0, 0.05)), (0, 0, 0.2)); gl.shL.rotation_euler = (math.radians(-80), math.radians(-6), 0)
        # Toby between them, hand shoots up on each ME
        tx, ty = GX - 9.2, 0.0
        stand(toby, tx, ty, cheat(tx, ty, gx, gy, 0.45), "neutral", t, 1, 0.1)
        hand_up(toby, "L", shoot(t, r2[0]) if t < r2[1] - 0.09 else pump(t, r2[1:2]))
        cam(S, t, r2[0], r2[2], (GX - 8.2, -10.2, 8.8), (GX - 8.0, -9.4, 8.6), (GX - 6.6, 2.2, 3.8), lens=23)

    shot(r2[0] - 0.01, r2a, "B", "R2 ME 1-2: Miss Gladys hands the lights to one kid and the cookie tray to another; Toby's hand shoots up between them each time", "refrain", 4)

    def r2b(S, t):
        deco_corner(t)
        # kid on a step-ladder by the tree gets the star from Gladys; Toby pokes out of the tree branches
        place("aladder", (TREE.x + 4.2, TREE.y - 1.6, 0), (0, 0, math.radians(90)))
        k = tw[14]; k.at(TREE.x + 4.2, TREE.y - 1.6, yaw_to(TREE.x + 4.2, TREE.y - 1.6, TREE.x, TREE.y), 4.2); k.idle(t, 14, 0.2)
        k.shR.rotation_euler = (math.radians(-120), math.radians(-10), 0)
        gx, gy = TREE.x + 7.6, TREE.y - 4.2
        stand(gl, gx, gy, yaw_to(gx, gy, TREE.x + 4.2, TREE.y - 1.6), "smug", t, 7, 0.2)
        gl.shR.rotation_euler = (math.radians(-150), math.radians(-6), 0)
        u = ease(clamp((t - r2[2]) / 0.2))
        place("star", hand_c(gl, "R", 2.1).lerp(hand_c(k, "R", 2.1), u), (math.pi / 2, 0, math.radians(30)), scale=0.9)
        # Toby INSIDE the tree: head pokes out between the branch layers, hand shoots up on ME3/ME4
        px, py = TREE.x + 2.4, TREE.y - 2.6
        toby.at(px, py, yaw_to(px, py, GX - 8.0, -6.0), 0.4)
        toby.idle(t, 1, 0.05)
        hand_up(toby, "L", shoot(t, r2[2]) if t < r2[3] - 0.09 else pump(t, r2[3:4]))
        cam(S, t, r2[2] - 0.02, r2[4], (GX - 7.6, -2.6, 8.4), (GX - 8.0, -2.0, 8.4), (TREE.x + 3.0, TREE.y - 1.6, 5.6), lens=25)

    shot(r2[2] - 0.03, r2b, "B", "R2 ME 3-4: the star goes up to a kid on the step-ladder; Toby's hand shoots up out of the tree branches", "refrain", 3)

    def r2c(S, t):
        deco_corner(t)
        place("aladder", (GX - 3.0, 4.0, 0), (0, 0, 0))
        tx, ty = GX - 3.0, 6.6
        stand(toby, tx, ty, 0, "neutral", t, 1, 0.05)
        hand_up(toby, "R", shoot(t, r2[4]))
        hp = toby.head_pos()
        cam(S, t, r2[4] - 0.03, sp["refrain2"][1], hp + Vector((0.6, -7.4, 1.4)), hp + Vector((0.5, -6.6, 1.3)), hp + Vector((0.1, 0, 0.6)), lens=26)

    shot(r2[4] - 0.04, r2c, "B", "R2 ME 5: CU through the step-ladder: the hand shoots up between the rungs, deadpan", "refrain CU", 2)

    # ---------------------------------------------------------------- NOT YET #2 + SO I HELPED ANYWAY (one shot)
    t_hp = sp["helped"][0]
    t_not2 = W("helped", 0)
    t_so = W("helped", 2)
    t_tree = sp["tree"][0]
    LB = Vector((GX - 7.8, 3.0))                  # the leftover box of lights on the floor
    TP = Vector((GX - 11.6, 4.8))                 # Toby's spot at the tree

    def helped(S, t):
        deco_corner(t)
        gx, gy = GX - 7.2, 2.0
        tx0, ty0 = GX - 5.6, -2.2
        # Gladys: palm (not yet), then walks off to the stage
        if t < t_so:
            stand(gl, gx, gy, cheat(gx, gy, tx0, ty0, 0.35), "smug", t, 7, 0.2)
            palm(gl, "R", clamp((t - (t_not2 - 0.12)) / 0.18))
            gl_clip(gl, t, False)
        else:
            walker(gl, (gx, gy), (GX + 4.0, 10.0), t, t_so, t_so + 3.0, "smug"); gl_clip(gl, t, False)
        # Toby: hand down, determined nod, picks up the leftover box, walks to the tree
        if t < t_so + 0.25:
            stand(toby, tx0, ty0, cheat(tx0, ty0, gx, gy, 0.45) if t < t_so else cheat(tx0, ty0, LB.x, LB.y, 0.4), "neutral" if t < t_so else "determined", t, 1, 0.1,
                  head=(0, -nod(t, t_so - 0.05, 16, 0.35), 0))
            hand_up(toby, "R", 1.0 - clamp((t - (t_not2 + 0.25)) / 0.25), lateral=True)
            place("lbox", (LB.x, LB.y, 0), (0, 0, 0.3))
        else:
            p = walker(toby, (tx0, ty0), (TP.x, TP.y), t, t_so + 0.25, t_tree - 0.05, "determined")
            toby.shL.rotation_euler = (math.radians(-55), math.radians(-22), 0); toby.shR.rotation_euler = (math.radians(-55), math.radians(22), 0)
            hp = (hand_c(toby, "L", 1.9) + hand_c(toby, "R", 1.9)) / 2
            place("lbox", hp, (0, 0, toby.root.rotation_euler.z))
        camkeys(S, t, [(t_hp, (GX + 4.2, -1.4, 8.8), (GX - 5.8, -0.6, 4.0), 23),
                       (t_so + 0.3, (GX + 3.6, -1.8, 8.8), (GX - 6.2, -0.6, 4.0), 23),
                       (t_tree, (GX - 3.4, -7.4, 9.2), (GX - 10.6, 3.8, 4.4), 23)])

    shot(t_hp, helped, "B", "'Not yet. So I helped anyway.': Miss Gladys' flat palm #2 and she walks off; Toby (determined) picks up the leftover box of lights and marches to the tree (camera follows)", "", 2)

    # ---------------------------------------------------------------- TANGLED. FROSTED. WRAPPED. (one shot) + UNDER THE TREE
    t_tg, t_fr, t_wr = W("tree", 0), W("tree", 1), W("tree", 2)
    t_ut = W("tree", 3) - 0.05

    def tree_kids(t, frost=True, wrap=True):
        a = tw[13]; ax, ay = TP.x + 3.6, TP.y + 2.2
        stand(a, ax, ay, yaw_to(ax, ay, TP.x, TP.y), "grin", t, 13, 0.15)
        b = tw[12]; bx_, by_ = TP.x - 3.6, TP.y + 2.0
        stand(b, bx_, by_, yaw_to(bx_, by_, TP.x, TP.y), "happy", t, 12, 0.15)
        return a, b

    def tangled(S, t):
        deco_corner(t)
        stand(toby, TP.x, TP.y, cheat(TP.x, TP.y, GX - 8, -4, 0.6), "neutral", t, 1, 0.05)
        a, b = tree_kids(t)
        ut = ease(clamp((t - (t_tg - 0.1)) / 0.3))
        if ut > 0:
            tg = TX["tangle"]; show(tg, True); tg.scale = (lerp(1.5, 1.0, ut), lerp(1.5, 1.0, ut), ut)
            toby.pose(armL=(2, -2), armR=(2, -2), head=(0, 0, 0))
        # frosting: kid a squirts
        uf = clamp((t - (t_fr - 0.15)) / 0.15)
        a.shR.rotation_euler = (math.radians(-lerp(30, 88, ease(clamp((t - (t_fr - 0.5)) / 0.3)))), math.radians(8), 0)
        if t > t_fr - 0.6:
            grip("fbag", a, "R", 1.9, (0, 0, -0.2), (math.radians(180), 0, 0))
        if 0 < uf < 1:
            hb = hand_c(a, "R", 2.7)
            o = place("squirt", hb, (0, 0, 0)); d = toby.head_pos() - hb
            o.rotation_euler = (0, 0, math.atan2(d.x, -d.y)); o.scale = (1, uf * d.length / 1.75, 1)
        if uf >= 1:
            show(TX["frost"], True); show(TX["cookie"], True)
        # wrapped: kid b rolls the red paper round him, box grows from the feet to the neck + the bow pops
        uw = ease(clamp((t - (t_wr - 0.12)) / 0.35))
        b.shL.rotation_euler = (math.radians(-60), math.radians(-14), 0); b.shR.rotation_euler = (math.radians(-60), math.radians(14), 0)
        if t > t_wr - 0.6 and uw < 1:
            place("roll", (hand_c(b, "L", 1.9) + hand_c(b, "R", 1.9)) / 2, (0, 0, b.root.rotation_euler.z))
        if uw > 0:
            w = TX["wrap"]; show(w, True); w.parent = toby.root; w.location = (0, 0, 0); w.scale = (1, 1, max(0.02, uw))
            show(TX["tangle"], False)
            if uw >= 0.95: show(TX["bow"], True); TX["bow"].scale = (1, 1, 1)
        if t >= t_wr: toby.face("neutral")
        hp = toby.head_pos()
        cam(S, t, sp["tree"][0], t_ut, hp + Vector((3.0, -10.4, 3.0)), hp + Vector((2.2, -8.0, 2.0)), hp + Vector((0.2, 0, -1.6)), hp + Vector((0.1, 0, -1.2)), lens=23, lens1=25)

    shot(sp["tree"][0], tangled, "B", "'Tangled. Frosted. Wrapped.': one slow push in at the tree: lit light strings pin his arms -> a kid's frosting bag squirts (frosting + cookie on his face) -> red paper wraps him to the neck, bow on top", "", 3)

    def under(S, t):
        deco_corner(t)
        # present-Toby under the lowest branches, face out, one hand sticking out
        px, py = TREE.x + 1.2, TREE.y - 3.0
        toby.at(px, py, yaw_to(px, py, GX - 8, -6), 0.0); toby.idle(t, 1, 0.03)
        toby.pose(armL=(0, 0), armR=(90, 70), head=(0, 0, 0))
        w = TX["wrap"]; show(w, True); w.parent = toby.root; w.location = (0, 0, 0)
        show(TX["bow"], True); show(TX["frost"], True); show(TX["cookie"], True)
        # kids place presents around him
        for i, (c, (dx, dy)) in enumerate(((tw[12], (-3.8, -1.2)), (tw[13], (3.4, -1.6)))):
            x, y = px + dx, py + dy
            stand(c, x, y, yaw_to(x, y, px, py), ("happy", "grin")[i], t, 12 + i, 0.15)
            u = ease(clamp((t - (t_ut + 0.25 + 0.35 * i)) / 0.4))
            c.shL.rotation_euler = (math.radians(-lerp(55, 35, u)), math.radians(-16), 0); c.shR.rotation_euler = (math.radians(-lerp(55, 35, u)), math.radians(16), 0)
            hp = (hand_c(c, "L", 1.9) + hand_c(c, "R", 1.9)) / 2
            gp = Vector((px + dx * 0.45, py + dy * 0.45 - 0.2, 0.0))
            place(f"gift{i}", hp.lerp(gp, u) + Vector((0, 0, -0.45 * (1 - u))), (0, 0, 0.3 * i))
        place("gift2", (px + 1.8, py - 2.2, 0), (0, 0, 0.5))
        cam(S, t, t_ut, sp["refrain3"][0], (GX - 10.2, -4.6, 8.4), (GX - 10.8, -3.8, 8.0), (TREE.x + 1.4, TREE.y - 2.4, 3.6), lens=23)

    shot(t_ut, under, "B", "'I ended up under the tree.': wide of the gym tree: Toby is a present under the lowest branches (deadpan face + one hand out), kids place gifts around him", "", 4)

    # ================================================================ REFRAIN 3: the week (match cuts: same framing, new place)
    r3 = ME["refrain3"]

    def week_toby(t, x, y, yaw, tk, z=0.0, sit=False, seat=1.5, tray=False):
        if sit:
            toby.sit(x, y, yaw, seat=seat, head=(0, 0, 0))
        else:
            stand(toby, x, y, yaw, "neutral", t, 1, 0.05, z=z)
        hand_up(toby, "R", shoot(t, tk))
        show(TX["bow"], True)
        if tray:
            toby.shL.rotation_euler = (math.radians(-60), math.radians(-6), 0)
            place("ltray", hand_c(toby, "L", 1.95) + Vector((0, 0, 0.0)), (0, 0, math.radians(yaw)))
        hp = toby.head_pos()
        f = Vector((math.sin(math.radians(yaw)) * -1, -math.cos(math.radians(yaw)), 0))   # where the face looks (yaw 0 -> -y)
        f = Vector((-math.sin(math.radians(-yaw)), -math.cos(math.radians(-yaw)), 0))
        return hp, f

    def match_cam(S, t, hp, f, side=1.0):
        r = f.cross(Vector((0, 0, 1)))
        C(S, hp + f * 6.6 + r * 1.2 * side + Vector((0, 0, 1.6)), hp + Vector((0, 0, 0.55)) + r * 0.3 * side, 26)

    def wk1(S, t):                                    # hallway at the bell: crowd of heads
        D["room"] = "HALL"; setmood("hall")
        hall_cart(machine=True)
        for i, (x, y) in enumerate(((-3.2, 9.0), (2.8, 9.6), (-0.6, 13.0), (4.6, 13.5), (-4.6, 14.0), (1.6, 16.5))):
            c = tw[i]; c.at(x, y + ((t * 2.0) % 2.0), 180 if i % 2 else 0); c.walk(t * 1.6 + i * 0.3, 0.6)
        hp, f = week_toby(t, 0.0, 4.0, 0, r3[0])
        stand(gl, 4.2, 7.0, yaw_to(4.2, 7.0, -4, 8), "smug", t, 7, 0.2); gl_clip(gl, t, True)
        match_cam(S, t, hp, f)

    def wk2(S, t):                                    # at his locker (open door)
        D["room"] = "HALL"; setmood("hall")
        hp, f = week_toby(t, -4.8, 20.0, 60, r3[1])
        c = tw[6]; c.at(-1.0, 26.0, 180); c.walk(t * 1.6, 0.6)
        c = tw[7]; c.at(3.4, 23.0, 0); c.walk(t * 1.6 + 0.4, 0.6)
        match_cam(S, t, hp, f)

    def wk3(S, t):                                    # lunch tray in the other hand
        D["room"] = "HALL"; setmood("hall")
        hp, f = week_toby(t, 2.0, 30.0, 25, r3[2], tray=True)
        for i, (x, y) in enumerate(((-2.4, 34.0), (5.2, 35.0), (0.2, 38.0))):
            c = tw[8 + i]; c.at(x, y, 180); c.walk(t * 1.6 + i * 0.5, 0.5)
            c.shL.rotation_euler = (math.radians(-60), math.radians(-10), 0); c.shR.rotation_euler = (math.radians(-60), math.radians(10), 0)
            place(f"ltray{i}", (hand_c(c, "L", 1.9) + hand_c(c, "R", 1.9)) / 2, (0, 0, math.pi))
        match_cam(S, t, hp, f)

    def wk4(S, t):                                    # classroom, spelling test, everybody heads down
        D["room"] = "CLASS"; setmood("class")
        class_people(t, write=True)
        dx_, dy_ = D["DESKS"][1]
        hp, f = week_toby(t, dx_, dy_, 180, r3[3], sit=True, seat=1.5)
        f = Vector((0, -1, 0))
        C(S, hp + Vector((1.3, 6.2, 2.4)), hp + Vector((0.3, -1.0, 0.0)), 25)

    def wk5(S, t):                                    # by the gym doors, the bow still on his beanie
        D["room"] = "HALL"; setmood("hall")
        hp, f = week_toby(t, 0.8, 42.0, 15, r3[4])
        f = -f
        stand(gl, -3.8, 39.8, yaw_to(-3.8, 39.8, 6, 30), "smug", t, 7, 0.2); gl_clip(gl, t, True)
        C(S, hp + Vector((2.6, -6.4, 1.6)), hp + Vector((0.3, 0, 0.5)), 26)

    for i, fn in enumerate((wk1, wk2, wk3, wk4, wk5)):
        pl = "C" if fn is wk4 else "A"
        shot(r3[i] - 0.04 if i else sp["refrain3"][0] - 0.01, fn, pl, ["R3 ME 1: hallway at the bell, crowd of heads, Gladys walks past",
                                                                       "R3 ME 2: at his locker", "R3 ME 3: lunch tray in the other hand, kids with trays",
                                                                       "R3 ME 4: classroom, spelling test, every head down", "R3 ME 5: by the gym doors, the bow still on his beanie"][i],
             "refrain match", 2 if i in (0, 1, 2, 3, 4) else 1)

    # ================================================================ CLASSROOM helpers
    def class_people(t, write=True, skip_mid=True):
        idx = [16, 17, 18, 19, 5]
        k = 0
        for j, (dx_, dy_) in enumerate(D["DESKS"]):
            if j == 1: continue                       # Toby's desk
            c = tw[idx[k]]; k += 1
            c.sit(dx_, dy_, 180, seat=1.5, armL=(62, -8), armR=(66 + 6 * math.sin(t * 7 + j), 8), head=(0, 26, 0))
            c.face("neutral" if j % 2 else "determined")
    D["class_people"] = class_people

    # ---------------------------------------------------------------- MONDAY / TUESDAY (one shot, label flips)
    t_mon, t_tue = W("asked", 0), W("asked", 1)
    t_sp = W("asked", 2) - 0.05
    LK = Vector((-4.6, 22.0))                    # Toby at his locker

    def montue(S, t):
        D["room"] = "HALL"; setmood("hall")
        stand(toby, LK.x, LK.y, yaw_to(LK.x, LK.y, 4, 18), "neutral", t, 1, 0.08)
        hand_up(toby, "R", 1.0)
        show(TX["bow"], True)
        # Gladys walks past twice (Mon: left->right, Tue: right->left), palm out toward him as she passes
        if t < t_tue - 0.05:
            p = walker(gl, (6.0, 14.6), (-1.0, 27.8), t, sp["asked"][0] - 0.2, t_tue + 0.1, "smug")
        else:
            p = walker(gl, (-1.0, 27.8), (6.0, 14.6), t, t_tue - 0.05, t_sp + 0.1, "smug")
        gl_clip(gl, t, False)
        gl.shR.rotation_euler = (math.radians(-90), math.radians(-60), 0)
        aim_arm(gl, "R", toby.head_pos() + Vector((0, 0, -0.5)))
        # background kids (time-lapse: they move fast)
        for i, (x, y) in enumerate(((5.4, 31.0), (-1.4, 34.0), (4.0, 9.0))):
            c = tw[6 + i]; yy = y + ((t * 6.0 + i * 3) % 6.0) * (1 if i % 2 else -1)
            c.at(x, yy, 0 if i % 2 else 180); c.walk(t * 3.0 + i, 0.7)
        cam(S, t, sp["asked"][0], t_sp, (3.4, 13.0, 7.8), (3.0, 13.8, 7.6), (-3.8, 23.4, 4.4), lens=22)
        label(S, "MON", t, sp["asked"][0], t_tue - 0.02)
        label(S, "TUE", t, t_tue - 0.02, t_sp + 1.0)

    shot(sp["asked"][0], montue, "A", "'Monday. Tuesday.': at his locker, hand up; Miss Gladys walks past with the palm, label MON -> she walks back past with the palm, label TUE (one shot, time-lapse kids)", "", 2)

    # ---------------------------------------------------------------- SPELLING TEST -> STILL NOT YET (one push)
    t_still = W("asked", 6)
    BOARD = Vector((CX + 2.4, 5.6))

    def spelling(S, t):
        D["room"] = "CLASS"; setmood("class")
        class_people(t, write=True)
        dx_, dy_ = D["DESKS"][1]
        toby.sit(dx_, dy_, 180, seat=1.5, head=(0, 0, 0)); toby.face("neutral")
        show(TX["bow"], True)
        hand_up(toby, "R", 1.0 - clamp((t - (W("asked", 8) + 0.15)) / 0.3))
        # Gladys at the board: writing, slowly turns around, then the flat palm (3rd time)
        turn = ease(clamp((t - (t_sp + 0.15)) / 1.0))
        yaw = lerp(180.0, yaw_to(BOARD.x, BOARD.y, dx_, dy_) + 360 if yaw_to(BOARD.x, BOARD.y, dx_, dy_) < 0 else yaw_to(BOARD.x, BOARD.y, dx_, dy_), turn)
        stand(gl, BOARD.x, BOARD.y, yaw, "smug", t, 7, 0.1)
        if turn < 0.2:
            gl.shR.rotation_euler = (math.radians(-(130 + 6 * math.sin(t * 9))), math.radians(-6), 0)
        gl_clip(gl, t, False, side="L")
        if t > t_still - 0.2:
            palm(gl, "R", clamp((t - (t_still - 0.2)) / 0.2))
        cam(S, t, t_sp, sp["asked"][1], (CX + 9.6, 6.6, 9.0), (CX + 6.6, 4.4, 7.6), (CX - 1.0, 1.0, 3.8), (CX + 0.8, 1.8, 4.2), lens=21, lens1=23)
        label(S, "WED", t, t_sp, t_still - 0.1)

    shot(t_sp, spelling, "C", "'During the spelling test. Still not yet.': classroom from the front corner, every head down, Toby's hand straight up; Miss Gladys turns slowly from the board -> flat palm #3 (push in), his hand goes down", "", 3)

    # ================================================================ GYM NIGHT (the show)
    SEATS = D["SEATS"]

    def audience(t, look_up=0.0, hands=None, face=None, skip=()):
        for i, (sx, sy) in enumerate(SEATS):
            if i in skip: continue
            c = tw[i]
            c.sit(sx, sy, 180, seat=1.8, armL=(25, 4), armR=(25, 4), head=(0, -look_up * 30 + 2 * math.sin(t + i), 0))
            if hands:
                u = hands(i)
                if u > 0: hand_up(c, "L", u)
            c.face(face(i) if face else ("happy" if i % 3 else "grin"))

    def show_night(t, hands=None, look_up=0.0, aface=None, choir_hands=None, jay_hand=0.0, dancer_hand=None, snow=0.0, dancer=False, jay_note=False):
        gym_base(t, night=True, choir_on=True, jay_on=True, dancer=None,
                 hands_up={"choir": choir_hands} if choir_hands else None, cart=False)
        if jay_note: jay.face("yawn"); jay.pose(armR=(75, 10), armL=(40, 30), head=(0, -10, 0))
        if jay_hand > 0: hand_up(jay, "L", jay_hand)
        audience(t, look_up, hands, aface)
        if dancer or dancer_hand is not None:         # only R5 ME 4 (his own hand in the script) - stilbibel 9 Dec
            dx, dy = GX + 12.6, 19.4
            dancer_at(t, dx, dy, None, SH, amt=0.9, style=(0 if dancer_hand is not None else None))
        if snow > 0:
            D["snow"].at(t, (GX, 13.5, 0.0), 0, snow, speed=1.6)

    # ---------------------------------------------------------------- FRIDAY, THE SHOW (wide) -> Gladys holds up the best job
    t_fri = sp["friday"][0]
    t_gl = W("friday", 3) - 0.1
    t_held = W("friday", 5)

    def friday1(S, t):
        show_night(t)
        stand(toby, T0.x, T0.y, cheat(T0.x, T0.y, GX, 20, 0.5), "neutral", t, 1, 0.08)
        stand(gl, G0.x + 1.6, G0.y + 0.6, cheat(G0.x + 1.6, G0.y + 0.6, GX, 20, 0.5), "smug", t, 7, 0.15)
        hold_btn(gl, t, 0.0, hug=False); cable_to(D["btn"].location)
        camkeys(S, t, [(t_fri, (GX - 1.0, -14.8, 16.4), (GX + 6.0, 14.0, 4.0), 21), (t_gl, (GX + 0.6, -12.6, 14.6), (GX + 7.4, 14.0, 4.0), 21)])
        label(S, "FRI", t, t_fri, t_gl)

    shot(t_fri, friday1, "B", "'Friday, the show.': SHOW NIGHT wide from the back: full chairs, the lit tree, choir on the risers, Jay at the mic; Toby alone at side stage with no job (label FRI)", "", 6)

    def friday2(S, t):
        show_night(t)
        stand(toby, T0.x, T0.y, cheat(T0.x, T0.y, G0.x, G0.y, 0.45), "neutral", t, 1, 0.08,
              head=(0, -16 * ease(clamp((t - t_held) / 0.4)), 0))
        stand(gl, G0.x, G0.y, cheat(G0.x, G0.y, T0.x, T0.y, 0.6), "smug", t, 7, 0.1)
        b = hold_btn(gl, t, lerp(0.0, 1.0, ease(clamp((t - (t_held - 0.2)) / 0.5))), hug=False)
        cable_to(b.location)
        cam(S, t, t_gl, sp["friday"][1], (GX + 22.8, -0.6, 7.8), (GX + 22.4, 0.4, 7.8), (GX + 16.6, 12.0, 7.6), (GX + 15.6, 12.6, 8.8), lens=20)

    shot(t_gl, friday2, "B", "'Miss Gladys held up the best job.': side stage by the wall, low 3/4: she lifts the BIG RED BUTTON box over her head, the cable trails up to the snow machine on the catwalk; Toby looks up", "", 2)

    # ---------------------------------------------------------------- REFRAIN 4: only Toby's hand (nobody else's)
    r4 = ME["refrain4"]

    def r4_base(t, gface="smug"):
        show_night(t)
        stand(gl, G0.x, G0.y, cheat(G0.x, G0.y, T0.x, T0.y, 0.45), gface, t, 7, 0.1)
        b = hold_btn(gl, t, 1.0, hug=False); cable_to(b.location)
        return G0.x, G0.y

    def r4a(S, t):
        gx, gy = r4_base(t)
        tx, ty = T0.x, T0.y
        cu = ease(clamp((t - (r4[1] - 0.06)) / 0.12))
        place("fchair", (tx, ty + 0.1, 0), (0, 0, math.radians(180)))
        toby.at(tx, ty, cheat(tx, ty, gx, gy, 0.4), z=1.92 * cu)
        toby.idle(t, 1, 0.05)
        hand_up(toby, "R", shoot(t, r4[0]) if t < r4[1] - 0.09 else pump(t, r4[1:3]))
        cam(S, t, r4[0], r4[3], (GX + 22.6, 2.4, 7.6), (GX + 22.2, 3.2, 7.4), (GX + 14.6, 12.0, 6.2), lens=22)

    shot(r4[0] - 0.02, r4a, "B", "R4 ME 1-3: side stage: Toby's hand shoots up (then he is up on a folding chair), and NOBODY else raises one - the choir and Jay keep singing behind, Gladys holds the button up", "refrain", 4)

    def r4b(S, t):
        gx, gy = r4_base(t)
        tx, ty = T0.x, T0.y
        stand(toby, tx, ty, cheat(tx, ty, gx, gy, 0.5), "oneeye", t, 1, 0.05)
        u = shoot(t, r4[3]); hand_up(toby, "R", u); hand_up(toby, "L", u)
        hp = toby.head_pos()
        cam(S, t, r4[3], r4[4], hp + Vector((4.0, -5.8, 1.4)), hp + Vector((3.6, -5.2, 1.3)), hp + Vector((0.2, 0.4, 0.6)), lens=24)

    shot(r4[3] - 0.04, r4b, "B", "R4 ME 4: BOTH hands now, one eye bigger", "refrain", 2)

    def r4c(S, t):
        gx, gy = r4_base(t, "happy")
        tx, ty = gx - 2.3, gy - 0.9
        gl.at(gx, gy, yaw_mix(yaw_to(gx, gy, tx, ty), yaw_to(gx, gy, gx + 1.0, gy - 4.2), 0.6))
        stand(toby, tx, ty, yaw_to(tx, ty, gx, gy), "neutral", t, 1, 0.05)
        hand_up(toby, "R", shoot(t, r4[4]), lateral=True)
        cam(S, t, r4[4], sp["mine"][0] + 0.2, (gx + 1.0, gy - 4.2, 6.2), (gx + 0.9, gy - 3.8, 6.2), (gx - 1.0, gy, 4.4), lens=24)

    shot(r4[4] - 0.04, r4c, "B", "R4 ME 5: close on Miss Gladys' face (button box over her head): Toby's hand shoots up right beside her, she SMILES for the first time", "refrain CU", 2)

    # ---------------------------------------------------------------- THE SNOW MACHINE. MINE.
    t_mn = W("mine", 0) + 0.15
    t_mine = W("mine", 3)
    t_mine_s = t_mine - 0.22

    def mine1(S, t):                                   # tilt up the cable to the machine on the catwalk
        show_night(t)
        stand(gl, G0.x, G0.y, cheat(G0.x, G0.y, T0.x, T0.y, 0.45), "happy", t, 7, 0.1)
        b = hold_btn(gl, t, 1.0, hug=False); cable_to(b.location)
        stand(toby, T0.x, T0.y, cheat(T0.x, T0.y, G0.x, G0.y, 0.4), "neutral", t, 1, 0.05, head=(0, -14, 0))
        u = ease(clamp((t - t_mn) / (t_mine_s - t_mn - 0.1)))
        p = Vector((GX + 21.8, 2.0, 5.4)).lerp(Vector((GX + 21.4, 2.6, 6.2)), u)
        g = (b.location + Vector((0, 0, 0.2))).lerp(Vector((MX, CY, CZ + 1.0)), u)
        C(S, p, g, lerp(22, 24, u))

    shot(t_mn, mine1, "B", "'The snow machine.': tilt up from the button box over her head along the cable to the snow machine on the catwalk", "", 2)

    def mine2(S, t):
        show_night(t)
        tx, ty = T0.x + 0.6, T0.y + 0.4
        gx, gy = tx + 3.4, ty + 1.5
        stand(gl, gx, gy, yaw_to(gx, gy, tx, ty), "happy", t, 7, 0.1)
        stand(toby, tx, ty, yaw_to(tx, ty, gx, gy) - 30, "neutral", t, 1, 0.05, head=(0, 24, 0))
        u = ease(clamp((t - (t_mine - 0.3)) / 0.35))
        if u < 1:
            gl.shL.rotation_euler = (math.radians(-lerp(80, 60, u)), math.radians(-18), 0); gl.shR.rotation_euler = (math.radians(-lerp(80, 60, u)), math.radians(18), 0)
            ph = (hand_c(gl, "L", 1.95) + hand_c(gl, "R", 1.95)) / 2
            toby.shL.rotation_euler = (math.radians(-lerp(10, 42, u)), math.radians(-24 * u), 0); toby.shR.rotation_euler = (math.radians(-lerp(10, 42, u)), math.radians(24 * u), 0)
            tp = (hand_c(toby, "L", 1.95) + hand_c(toby, "R", 1.95)) / 2
            b = place("btn", ph.lerp(tp, u) + Vector((0, 0, -0.05)), (0, 0, toby.root.rotation_euler.z))
        else:
            b = hold_btn(toby, t, 0.0)
        cable_to(b.location)
        sk = clamp((t - (t_mine + 0.1)) / 0.25) * (1 - clamp((t - (t_mine + 0.7)) / 0.2))
        if sk > 0:
            place("sparkle", b.location + Vector((0.25, -0.3, 1.0)), (math.pi / 2 - 0.4, 0, t * 3), scale=0.5 + 0.7 * sk)
        hp = toby.head_pos()
        cam(S, t, t_mine_s, sp["now"][0], hp + Vector((3.4, -4.8, 1.6)), hp + Vector((2.6, -3.6, 0.9)), hp + Vector((0.2, 0.4, -1.5)), hp + Vector((0.1, 0.3, -1.7)), lens=25)

    shot(t_mine_s, mine2, "B", "'Mine.': Miss Gladys puts the button box into Toby's hands; he looks down at it, deadpan, a sparkle on the red dome", "", 2)

    # ---------------------------------------------------------------- SHE SAID, NOW. I SAID, NOT YET. (role swap, one shot)
    t_now = sp["now"][0]
    t_n = W("now", 2)
    t_ny2 = W("now", 3)

    def now_(S, t):
        show_night(t)
        tx, ty = T0.x + 0.2, T0.y + 0.8
        gx, gy = tx + 4.0, ty + 1.5
        lean = ease(clamp((t - (t_now + 0.1)) / 0.3)) * (1 - ease(clamp((t - (t_ny2 + 0.2)) / 0.4)))
        stand(gl, gx, gy, cheat(gx, gy, tx, ty, 0.6), "talk" if t < t_ny2 - 0.15 else ("curious" if t < sp["now"][1] - 0.5 or int(t * 8) % 4 else "neutral"), t, 7, 0.05)
        gl.pose(lean=7 * lean, head=(0, 10 * lean, -10 * lean), armR=(lerp(10, 165, ease(clamp((t - (t_n - 0.25)) / 0.25))) if t < t_ny2 else lerp(165, 20, ease(clamp((t - t_ny2) / 0.3))), 10))
        stand(toby, tx, ty, cheat(tx, ty, gx, gy, 0.35), "neutral", t, 1, 0.04)
        b = hold_btn(toby, t, 0.0)
        if t > t_ny2 - 0.15:                           # role swap: HER flat palm, held up at her (right hand, box in the left)
            pu = clamp((t - (t_ny2 - 0.15)) / 0.2)
            toby.shL.rotation_euler = (math.radians(-42), math.radians(-24), 0)
            palm(toby, "R", pu, 10, 8)
            b = place("btn", hand_c(toby, "L", 1.95) + Vector((0.3, 0.0, -0.2)), (0, 0, toby.root.rotation_euler.z))
        cable_to(b.location)
        cam(S, t, t_now, sp["now"][1], (GX + 22.6, 3.0, 7.2), (GX + 22.0, 4.0, 6.8), (tx + 1.3, ty + 1.0, 4.4), lens=23, lens1=25)

    shot(t_now, now_, "B", "'She said, now. I said, not yet.': side stage, the choir + Jay mid-song behind: she leans in and points up at the machine (talk) -> ROLE SWAP: Toby raises HER flat palm at her, she blinks (curious)", "", 4)

    # ---------------------------------------------------------------- LAST NOTE. -> CLICK. ->  SNOW ON THE WHOLE SHOW (WOW)
    t_cl = sp["click"][0]
    t_click = W("click", 2)
    t_ck = t_click - 0.3
    t_wow = W("click", 3) - 0.1

    def click_people(t):
        show_night(t, jay_note=t >= W("click", 0) - 0.1)
        bells(t, choir, 2, up=True)
        tx, ty = T0.x, T0.y
        stand(toby, tx, ty, yaw_to(tx, ty, GX - 6, 16), "neutral", t, 1, 0.03, head=(0, 24, 0))
        b = hold_btn(toby, t, 0.0)
        cable_to(b.location)
        stand(gl, G0.x, G0.y, yaw_to(G0.x, G0.y, MIC[0], MIC[1]), "curious", t, 7, 0.05)
        return b

    def click1(S, t):                                  # Jay holds the last note, choir bells up
        click_people(t)
        hp = jay.head_pos()
        cam(S, t, t_cl, t_ck, hp + Vector((3.0, -7.4, 1.2)), hp + Vector((2.6, -6.6, 1.0)), hp + Vector((0.6, 2.0, -0.8)), lens=24)

    shot(t_cl, click1, "B", "'Last note.': Jay at the mic holds the last note (eyes shut, mouth wide), the choir behind with bells raised", "", 6)

    def click2(S, t):                                  # ECU from the front: the thumb presses the red dome
        b = click_people(t)
        press = ease(clamp((t - (t_click - 0.12)) / 0.1)) * (1 - ease(clamp((t - (t_click + 0.25)) / 0.2)))
        D["dome"].location = (0, 0, 0.67 - 0.16 * press)
        toby.shR.rotation_euler = (math.radians(-(42 + 18 * press)), math.radians(28), 0)
        if t >= t_click:
            u = clamp((t - t_click) / 0.3)
            place("flash", b.location + Vector((0, 0, 0.75)), (0, 0, 0), scale=0.6 + 1.6 * u)
            if u >= 1: show(D["flash"], False)
        f = toby.face_dir(); f.z = 0; f.normalize()
        r = f.cross(Vector((0, 0, 1)))
        bp = b.location
        cam(S, t, t_ck, t_wow, bp + f * 3.0 + r * 0.9 + Vector((0, 0, 1.8)), bp + f * 2.5 + r * 0.7 + Vector((0, 0, 1.6)), bp + Vector((0, 0, 0.9)), lens=24)

    shot(t_ck, click2, "B", "'Click.': close from the front: the box in Toby's hands, deadpan face above; his thumb presses the red dome (click flash)", "CU", 1)

    def plume(t, t0):
        if t < t0: return
        base = Vector((MX, CY - 1.7, CZ + 1.05))
        for i, o in enumerate(D["plume"]):
            ph = ((t - t0) * 0.9 + i / 12.0) % 1.0
            if t - t0 < i * 0.04: continue
            o.hide_render = False
            rs = random.Random(i * 7)
            o.location = base + Vector((rs.uniform(-1.2, 1.2) * ph * 3, -ph * 3.0 - 0.3, -ph * 4.5 + rs.uniform(-0.5, 0.5)))
            k = 0.5 + 1.3 * ph
            o.scale = (k, k, k * 0.8)

    def wow(S, t):
        u = clamp((t - t_wow) / 0.6)
        show_night(t, look_up=ease(clamp((t - (t_wow + 0.15)) / 0.4)), aface=lambda i: "shocked" if t < t_wow + 0.7 + 0.05 * (i % 4) else ("happy" if i % 2 else "laugh"),
                   snow=lerp(0.4, 1.0, u))
        plume(t, t_wow - 0.2)
        stand(toby, T0.x, T0.y, yaw_to(T0.x, T0.y, GX, 0), "neutral", t, 1, 0.03)
        b = hold_btn(toby, t, 0.0); cable_to(b.location)
        stand(gl, G0.x, G0.y, yaw_to(G0.x, G0.y, GX, 14), "shocked" if t < t_wow + 0.6 else "happy", t, 7, 0.05, head=(0, -26, 0))
        cam(S, t, t_wow, sp["click"][1], (GX - 2.0, -15.0, 18.0), (GX - 1.4, -13.6, 17.0), (GX + 1.5, 13.0, 4.8), (GX + 1.5, 13.0, 5.8), lens=21)

    shot(t_wow, wow, "B", "'Snow on the whole show.': the WOW wide from the back of the gym: the machine puffs, fake snow falls over the choir, Jay, the tree and all the parents, who look up (shocked -> happy)", "", 6)

    # ---------------------------------------------------------------- NEXT YEAR?
    t_nx = sp["nextyear"][0]
    PC = Vector((GX + 1.0, 11.6))                     # Toby, front and centre (payoff spot)

    def nextyear(S, t):
        show_night(t, snow=1.0, aface=lambda i: "happy" if i % 2 else "grin")
        walk_u = clamp((t - t_nx) / 0.01)
        stand(toby, PC.x, PC.y, 0, "neutral", t, 1, 0.03)
        b = hold_btn(toby, t, 0.0); cable_to(b.location)
        gx, gy = PC.x + 3.8, PC.y + 0.8
        stand(gl, gx, gy, yaw_mix(0, yaw_to(gx, gy, PC.x, PC.y), 0.25), "smug", t, 7, 0.05)
        hand_up(gl, "R", ease(clamp((t - (t_nx + 0.05)) / 0.35)), side_deg=14, lateral=True)
        gl.shL.rotation_euler = (math.radians(-45), math.radians(-35), 0)
        cam(S, t, t_nx, sp["nextyear"][1], (GX - 2.8, -1.6, 8.6), (GX - 2.4, -0.6, 8.4), (PC.x + 1.4, PC.y + 2.0, 4.2), lens=23)

    shot(t_nx, nextyear, "B", "'She asked, next year?': front and centre in the falling snow: Miss Gladys turns to the whole gym, arm up, the other hand presenting Toby + the red button box; parents' heads in the foreground", "", 5)

    # ---------------------------------------------------------------- REFRAIN 5: THE FLIP - everybody else's hand
    r5 = ME["refrain5"]

    def r5_base(t, jay_u=0.0, choir_fn=None, hands=None, dancer_hand=None):
        show_night(t, snow=1.0, jay_hand=jay_u, choir_hands=choir_fn, hands=hands, aface=lambda i: "happy" if i % 2 else "grin",
                   dancer_hand=dancer_hand)
        stand(toby, PC.x, PC.y, 0, "neutral", t, 1, 0.03)
        b = hold_btn(toby, t, 0.0); cable_to(b.location)
        stand(gl, PC.x + 3.8, PC.y + 0.8, yaw_mix(0, yaw_to(PC.x + 3.8, PC.y + 0.8, PC.x, PC.y), 0.25), "happy", t, 7, 0.05)

    def r5a(S, t):                                     # Jay
        r5_base(t, jay_u=shoot(t, r5[0]))
        jay.face("grin")
        hp = jay.head_pos()
        C(S, hp + Vector((2.2, -6.8, 0.6)), hp + Vector((0.4, 0, 0.8)), 25)

    def r5b(S, t):                                     # the whole choir
        r5_base(t, jay_u=1.0, choir_fn=lambda i: shoot(t, r5[1] + 0.012 * (i % 4)))
        C(S, (GX + 1.5, 10.0, 10.4), (GX + 1.0, 24.5, SH + 5.4), 23)

    def r5c(S, t):                                     # a row of parents
        r5_base(t, jay_u=1.0, choir_fn=lambda i: 1.0, hands=lambda i: shoot(t, r5[2] + 0.01 * (i % 6)) if i < 6 else 0.0)
        C(S, (GX + 4.0, 14.2, 10.6), (GX + 5.0, 1.0, 4.2), 22)

    def r5d(S, t):                                     # the Dancer (arm-pump move, still dancing)
        r5_base(t, jay_u=1.0, choir_fn=lambda i: 1.0, hands=lambda i: 1.0 if i < 12 else 0.0, dancer_hand=1)
        D["dj"].c.shR.rotation_euler = (math.radians(-178 * clamp(shoot(t, r5[3]), 0, 1.05)), math.radians(-10), 0)
        hp = D["dj"].c.head_pos()
        C(S, hp + Vector((-4.0, -6.4, 1.0)), hp + Vector((0, 0, 0.6)), 25)

    for i, (fn, desc, ppl) in enumerate(((r5a, "R5 ME 1 (THE FLIP): Jay's hand shoots up at the mic, snow falling", 2),
                                         (r5b, "R5 ME 2: the whole choir's hands shoot up (bells still in the other hand)", 8),
                                         (r5c, "R5 ME 3: the front row of parents, hands up", 6),
                                         (r5d, "R5 ME 4: the Dancer's hand up in his arm-pump move, still dancing", 2))):
        shot(r5[i] - 0.04 if i else sp["refrain5"][0] - 0.01, fn, "B", desc, "refrain", ppl)

    # ---------------------------------------------------------------- PAYOFF (ME 5 -> loop line -> wordless tail) + LOOP WHIP
    t_pay = r5[4] - 0.04
    t_whip = S.total - 0.3
    t_tailpalm = W("loop", 6) + 0.75

    def payoff(S, t):
        u5 = shoot(t, r5[4])
        show_night(t, snow=1.0, jay_hand=1.0, choir_hands=lambda i: 1.0, hands=lambda i: max(u5, 1.0 if i < 12 else 0.0),
                   aface=lambda i: "happy" if i % 2 else "grin")
        stand(toby, PC.x, PC.y, 0, "neutral", t, 1, 0.03)
        b = hold_btn(toby, t, 0.0); cable_to(b.location)
        if t > t_tailpalm:                               # the tail: Toby raises HER flat 'not yet' palm at the whole gym
            pu = clamp((t - t_tailpalm) / 0.45)
            toby.shR.rotation_euler = (math.radians(-42), math.radians(24), 0)
            palm(toby, "L", pu, 12, 6)
            b = place("btn", hand_c(toby, "R", 1.95) + Vector((-0.3, 0.0, -0.2)), (0, 0, 0))
            cable_to(b.location)
        stand(gl, PC.x + 3.8, PC.y + 0.8, yaw_mix(0, yaw_to(PC.x + 3.8, PC.y + 0.8, PC.x, PC.y), 0.3), "happy", t, 7, 0.05)
        gl.shL.rotation_euler = (math.radians(-35), math.radians(-30), 0)
        cam(S, t, t_pay, t_whip, (GX + 1.4, -4.6, 15.6), (GX + 1.2, -2.8, 14.4), (PC.x, PC.y + 3.0, 4.0), (PC.x, PC.y + 2.4, 4.6), lens=23, lens1=24, k=0.3)

    shot(t_pay, payoff, "B", "R5 ME 5 -> PAYOFF: high wide of the gym, a sea of raised hands in the falling snow, all toward Toby (front and centre) hugging the red button box, hands DOWN, deadpan; Miss Gladys smiling; held through the line and the tail - in the tail he raises the 'not yet' palm at the crowd", "payoff", 10)

    def whip(S, t):
        u = clamp((t - t_whip) / 0.3)
        frame0(S, 0.0)
        k = 1.0 - eout(u)
        M = S.camera.matrix_basis
        p = M.translation.copy(); f = M.to_3x3() @ Vector((0, 0, -1))
        C(S, p + Vector((3.0 * k, 0.0, 0.8 * k)), p + f * 5 + Vector((7.0 * k, 0, 0)), 22, -25 * k, 0.0, t)

    shot(t_whip, whip, "A", "loop whip into frame 0 (last 0.3 s)", "whip", 2)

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
    D.update(lights={}, mood="hall", daynight=[])
    sun, area = lighting("warm")
    sun.data.energy = 0.0; area.data.energy = 0.0
    vs = bpy.context.scene.view_settings
    try: vs.look = 'AgX - Punchy'
    except Exception: pass
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    bpy.context.scene.camera.data.clip_start = 0.05
    D["T"] = times(S)
    build_hall(); build_gym(); build_class()
    build_cast(); build_props()
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    bloom()
    D["shots"] = make_shots(S)
    print(f"[school-christmas] objects: {len(bpy.data.objects)}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}  shots: {len(D['shots'])}", flush=True)


def frame(S, t):
    fn = D["shots"][0][1]
    for sh in D["shots"]:
        if t + 1e-6 >= sh[0]: fn = sh[1]
        else: break
    # two passes from a FIXED camera start: people 'cheat' toward the shot's own camera (pass 2 sees the camera that pass 1 set).
    # Deterministic per frame, independent of earlier frames (CI renders in parts that start from a fresh scene).
    S.camera.location = (0.0, -60.0, 10.0); S.camera.rotation_euler = (math.radians(80), 0, 0)
    for _ in range(2):
        reset(S, t)
        fn(S, t)
    apply_mood(t)
    apply_key()
