"""First flake (TOBY'S CRAZY WORLD #11, BLEH) – 3D scenes (Agent 2, Animator). Shot list with times: ANIMATOR.md.

World layout (studs, +z up). Most cameras look +y.
  LAWN  x -60..60 around the origin. The family HOUSE: facade at y = 10 (x -12..12, two storeys, ridge roof).
        Ground floor: FRONT DOOR x -4.2..-1.8 on a PORCH (x -8..1, y 6..10, floor z 0.6, roof z 5.9, warm porch lamp at x -0.9),
        the FIRST FLAKE tally card + paper crown on the porch wall (x -6.0), living-room window x 3.5..6.5.
        Upstairs (floor z 6.2): TOBY'S window x -6.6..-3.4 and the SISTER'S window x 3.4..6.6 (z 7.6..11.2), small rooms behind.
        Lawn y -5.5..10 (wet grass, puddles), driveway x 9..15, sidewalk y -8..-5.5, street below; BUS STOP at x -24.
        Night = the same lawn under a snow layer (snow on the roof, the porch lamp on, blue-white sky - never black).
  KIT   the KITCHEN at x = 300: back wall y 8 with a big WINDOW (x 295..305, z 3..10.5) onto the BACKYARD (fence, shed,
        pines; the Dancer dances out there in the rain / in the snow), counter + toaster (left), fridge (right),
        wall CALENDAR (December), table (training + the payoff breakfast).
Fixed cast (cast.py): Toby ("I", never changes look), Dancer (always dancing somewhere). Family: Dad (static-zap look),
Mom (teal, bun), the little SISTER (new `Sister()`, yellow raincoat + yellow umbrella). Night: the same three in pyjamas
(Dad striped pyjamas + robe, Mom plaid + beanie, sister pink + butterfly net). Toby keeps his own look all the way.

SYSTEMS (all in this file; engine additions: face `tongue`, RainFX, SnowFX, snowflake_hero, paper_flake, umbrella,
butterfly_net, cereal_bowl, cereal_box in blox.py, Sister() in cast.py):
  Tongues   every family member has a 3D tongue (pivot on the head) that snaps out with the `tongue` face.
  Catches   drop(): popcorn / sprinkle / toast corner / raindrop / paper flake / hero flake fall onto a tongue tip, then a
            'tink' sparkle (4-point star) + splash bits.
  Weather   RainFX / SnowFX volumes follow the camera (or sit in the backyard behind the kitchen window).
  Counter   the DAY counter = white blocky text on a dark plate, parented to the camera (top left; DAY 23 big + centred).
"""
from blox import *
from cast import Toby, Dancer, Sister, Townie, dance
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion

D = {}
GREEN, MUSTARD, SKIN = "#2F7A47", "#E0A526", "#F5CDA6"
SNOW = "#F2F6FB"
FY = 10.0                       # house facade plane
KX = 300.0                      # kitchen
KW = 8.0                        # kitchen back wall
TW = (-5.0, 9.4)                # Toby's upstairs window centre (x, z)
SW = (5.0, 9.4)                 # sister's upstairs window centre
FLOOR2 = 6.2
PORCH_Z = 0.6
TONGUE = "#E8708A"


# =============================================================================== small helpers (from closet-shove)
def bx(x0, x1, y0, y1, z0, z1, m, bev=0.0, name="b"):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bev, name=name)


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
        gl.inputs["Strength"].default_value = 0.45
        gl.inputs["Size"].default_value = 0.5
        L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], out.inputs[0])
        sc.render.use_compositing = True
    except Exception as e:
        print("[first-flake] no bloom:", e)


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy)); return l


# =============================================================================== camera
ROOMS = {"KIT": ((KX - 11.4, KX + 11.4), (-13.4, 7.4), (0.5, 11.5))}


def C(S, p, g, lens=30, roll=0.0, shake=0.0, t=0.0):
    p = Vector(p)
    r = ROOMS.get(D.get("room"))
    if r:
        p.x = clamp(p.x, *r[0]); p.y = clamp(p.y, *r[1]); p.z = clamp(p.z, *r[2])
    S.cam(p, Vector(g), lens, roll=roll, shake=shake, t=t)
    D["tgt"] = Vector(g)


def cam(S, t, t0, t1, p0, p1, g0, g1=None, lens=30, lens1=None, shake=0.0, roll=0.0, roll1=None):
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = 0.5 * u + 0.5 * ease(u)
    p = Vector(p0).lerp(Vector(p1), u); g = Vector(g0).lerp(Vector(g0 if g1 is None else g1), u)
    C(S, p, g, lerp(lens, lens1 or lens, u), lerp(roll, roll if roll1 is None else roll1, u), shake, t)


def camrel(S, t, t0, t1, anchor, d0, d1, g0=(0, 0, 0), g1=None, lens=30, lens1=None, roll=0.0, roll1=None, shake=0.0):
    """Camera relative to an anchor point: position anchor+d, target anchor+g."""
    a = Vector(anchor)
    cam(S, t, t0, t1, a + Vector(d0), a + Vector(d1), a + Vector(g0), a + Vector(g0 if g1 is None else g1), lens, lens1, shake, roll, roll1)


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


def hand_c(c, side, along=1.68):
    sh = c.shR if side == "R" else c.shL
    return c._chain(c.root, c.hip, sh) @ Vector((0, 0, -along))


def nod(t, t0, a=14, dur=0.45):
    return a * math.sin(math.pi * clamp((t - t0) / dur)) if t >= t0 else 0.0


def face_cam(o, S, p, spin=0.0):
    d = S.camera.matrix_basis.translation - Vector(p)
    if d.length < 1e-4: return
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), spin)


def face_cam_y(o, S, p, spin=0.0):
    """Orient a flat object whose face points to local -y toward the camera (+ roll `spin` in its plane)."""
    d = S.camera.matrix_basis.translation - Vector(p)
    if d.length < 1e-4: return
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = (-d).to_track_quat('Y', 'Z') @ Quaternion((0, 1, 0), spin)


# =============================================================================== MOODS + key light
MOODS = {
    # bg col, bg str, sky low, sky top, sun (energy, col), light groups, key power, key col
    "rain": ("#7F8B99", 0.62, "#B4BECA", "#7C8898", (0.7, "#DDE6F0"), {"porch": 0.35, "house": 0.55, "bus": 0.0}, 175, "#F2F5FA"),
    "dry": ("#8C98A6", 0.68, "#C2CAD4", "#8794A3", (0.9, "#E6ECF2"), {"porch": 0.35, "house": 0.55, "rooms": 1.0}, 165, "#F4F6FA"),
    "kitchen": ("#B9C2CE", 0.5, "#C7D0DA", "#8E9AA8", (0.6, "#DDE6F0"), {"kit": 1.0}, 110, "#FFF0DE"),
    "night": ("#3B4F95", 0.62, "#8FA6E8", "#3A4EA6", (0.75, "#AFC4FF"), {"porch": 1.0, "house": 1.0, "street": 1.0}, 210, "#EEF2FF"),
    "payoff": ("#E3EBF5", 0.75, "#F4F7FB", "#C9D7EA", (0.9, "#F2F5FF"), {"kit": 1.15, "yardsnow": 1.0}, 115, "#FFF2E4"),
}


def setmood(k): D["mood"] = k


def apply_mood(t):
    bg, bgs, low, top, sun, groups, kp, kc = MOODS[D["mood"]]
    D["bg"].inputs[0].default_value = (*srgb(bg), 1); D["bg"].inputs[1].default_value = bgs
    a, b = D["skym"]
    a.default_value = (*srgb(low), 1); b.default_value = (*srgb(top), 1)
    D["sun"].data.energy = sun[0]; D["sun"].data.color = srgb(sun[1])
    for k, lst in D["lights"].items():
        g = groups.get(k, 0.0)
        for (l, e) in lst:
            l.data.energy = e * g
    D["keyp"] = D.get("keyp_override") or kp
    D["key"].data.color = srgb(kc)
    night = D["mood"] == "night"
    for o in D["snowset"]: o.hide_render = not night
    for o in D["dayset"]: o.hide_render = night
    pay = D["mood"] == "payoff"
    for o in D["yardsnow"]: o.hide_render = not pay


def apply_key():
    k = D["key"]
    cm = bpy.context.scene.camera
    tg = D.get("tgt")
    p = cm.location.copy()
    if tg is None: k.data.energy = 0; return
    dvec = tg - p; dist = dvec.length
    if dist > 60: k.data.energy = 0; return
    f = dvec.normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    lp = p - r * dist * 0.35 + u * dist * 0.45 - f * dist * 0.05
    rm = ROOMS.get(D.get("room"))
    if rm:
        lp.x = clamp(lp.x, *rm[0]); lp.y = clamp(lp.y, *rm[1]); lp.z = clamp(lp.z, rm[2][0], rm[2][1] - 0.2)
    k.location = lp
    k.rotation_euler = (tg - lp).to_track_quat('-Z', 'Y').to_euler()
    k.data.size = max(2.0, dist * 0.5)
    k.data.energy = D["keyp"] * (max(dist, 5.0) / 10.0) ** 2


# =============================================================================== SETS
def pine(x, y, s, P, snow=None):
    P.append(cyl(0.45 * s, 2.0 * s, (x, y, 1.0 * s), "#5A3A22", 8, 0.0))
    for r, z in ((2.8, 3.0), (2.1, 5.0), (1.3, 6.8)):
        P.append(cone(r * s, 0.0, 2.6 * s, (x, y, z * s), "#2E5A3F", 10))


def pine_snow(x, y, s, P):
    for r, z in ((2.8, 3.0), (2.1, 5.0), (1.3, 6.8)):
        P.append(cone(r * s * 0.78, 0.0, 1.0 * s, (x, y, (z + 0.78) * s), SNOW, 10))


def build_lawn():
    WALLC, TRIM, ROOF = "#E9DCC2", "#FFFFFF", "#7A4A3A"
    GRASS = mat("#4F7D46", 0.35)
    floor((260, 260), (0, 0, 0.0), GRASS)
    D["dayset"] = []
    snowset = []
    # sidewalk, street, driveway, walkway
    side = [bx(-130, 130, -8.0, -5.5, 0.0, 0.08, "#A9AEB4", name="sidewalk"),
            bx(-130, 130, -30.0, -8.0, 0.0, 0.04, "#4A4F57", name="street"),
            bx(9.0, 15.0, -5.5, 10.0, 0.0, 0.07, "#9CA1A8", name="driveway"),
            bx(-4.0, -2.0, -5.5, 5.0, 0.0, 0.07, "#B7BBC0", name="walkway")]
    for x in range(-120, 121, 10):
        side.append(bx(x - 2.0, x + 2.0, -19.2, -18.8, 0.04, 0.06, "#E8E2C8"))
    join(side, "ground_paved")
    # facade with holes: door, living-room window, Toby's window, the sister's window
    holes = [(-4.2, -1.8, PORCH_Z, 5.2), (3.5, 6.5, 1.8, 4.6), (TW[0] - 1.6, TW[0] + 1.6, 7.6, 11.2), (SW[0] - 1.6, SW[0] + 1.6, 7.6, 11.2)]
    wall_x(FY, -12.0, 12.0, 12.4, holes, WALLC, "wall_front")
    bx(-12.4, 12.4, FY + 5.4, 25.0, 0.0, 12.4, WALLC, name="housebody_back")
    gable(0, 17.0, 25.6, 15.2, 12.4, 5.2, ROOF, "roof")
    r2 = gable(0, 17.0, 26.0, 15.8, 12.55, 5.35, mat(SNOW, 0.7), "roof_snow"); snowset.append(r2)
    # trims
    T = []
    for (x0, x1, z0, z1) in [(-4.2, -1.8, PORCH_Z, 5.2), (3.5, 6.5, 1.8, 4.6), (TW[0] - 1.6, TW[0] + 1.6, 7.6, 11.2), (SW[0] - 1.6, SW[0] + 1.6, 7.6, 11.2)]:
        T += [bx(x0 - 0.25, x0, FY - 0.35, FY - 0.15, z0, z1 + 0.25, TRIM), bx(x1, x1 + 0.25, FY - 0.35, FY - 0.15, z0, z1 + 0.25, TRIM),
              bx(x0 - 0.25, x1 + 0.25, FY - 0.35, FY - 0.15, z1, z1 + 0.25, TRIM)]
        if z0 > 1: T.append(bx(x0 - 0.4, x1 + 0.4, FY - 0.6, FY - 0.15, z0 - 0.25, z0, TRIM))
    T.append(bx(-12.2, 12.2, FY - 0.3, FY - 0.1, 6.0, 6.25, TRIM))
    T += [bx(-12.3, -11.9, FY - 0.3, FY + 0.1, 0, 12.4, TRIM), bx(11.9, 12.3, FY - 0.3, FY + 0.1, 0, 12.4, TRIM)]
    join(T, "trims")
    # front door (red, slightly open – a hallway glow behind) ; hallway box
    D["fdoor_piv"] = empty((-4.2, FY - 0.05, PORCH_Z), name="fdoor_piv")
    bx(0, 2.4, -0.08, 0.08, 0, 4.6, "#A8323A", 0.04).parent = D["fdoor_piv"]
    ball(0.12, (2.1, -0.2, 2.3), "#D9A93A").parent = D["fdoor_piv"]
    wr = torus(0.55, 0.16, (1.2, -0.22, 3.4), "#2F6B3A", rot=(math.pi / 2, 0, 0), seg=20, mseg=6); wr.parent = D["fdoor_piv"]
    for z in (PORCH_Z, ):
        bx(-4.6, -1.4, FY + 0.2, FY + 4.0, 0.0, z, "#C99A62")
    bx(-4.6, -1.4, FY + 4.0, FY + 4.3, 0.0, 6.0, mat("#FFD9A0", 0.4, emit=1.2), name="hall_glow")
    bx(-4.6, -4.3, FY + 0.2, FY + 4.0, 0.0, 6.0, "#F1DFC0"); bx(-1.7, -1.4, FY + 0.2, FY + 4.0, 0.0, 6.0, "#F1DFC0")
    # living-room window glow (curtains)
    bx(3.5, 6.5, FY + 0.5, FY + 0.6, 1.8, 4.6, mat("#FFDFA8", 0.4, emit=0.9), name="lr_glow")
    for x in (3.7, 6.3):
        bx(x - 0.35, x + 0.35, FY + 0.3, FY + 0.45, 1.8, 4.6, "#B8443E")
    # upstairs rooms (open to the windows)
    for (wx, wallc, name) in ((TW[0], "#9BC7E8", "troom"), (SW[0], "#F4B8CF", "sroom")):
        R = [bx(wx - 3.2, wx + 3.2, FY + 0.2, FY + 5.0, FLOOR2 - 0.2, FLOOR2, "#C99A62"),
             bx(wx - 3.2, wx + 3.2, FY + 5.0, FY + 5.3, FLOOR2, 12.4, wallc),
             bx(wx - 3.4, wx - 3.2, FY + 0.2, FY + 5.3, FLOOR2, 12.4, wallc), bx(wx + 3.2, wx + 3.4, FY + 0.2, FY + 5.3, FLOOR2, 12.4, wallc),
             bx(wx - 3.2, wx + 3.2, FY + 0.2, FY + 5.3, 12.2, 12.4, "#FFFFFF")]
        if name == "troom":   # bed corner + poster (generic) + mustard pennant
            R += [bx(wx - 3.0, wx - 0.6, FY + 2.0, FY + 5.0, FLOOR2, FLOOR2 + 1.4, "#2F7A47", 0.1),
                  bx(wx - 2.9, wx - 0.7, FY + 4.1, FY + 4.9, FLOOR2 + 1.4, FLOOR2 + 1.9, "#FFFFFF", 0.1),
                  bx(wx + 0.6, wx + 2.4, FY + 4.95, FY + 5.0, 8.4, 10.6, "#E0A526"),
                  bx(wx + 0.8, wx + 2.2, FY + 4.92, FY + 4.95, 8.7, 10.3, "#3B6FB6")]
        else:                 # paper chain + craft table
            R += [bx(wx + 0.8, wx + 3.0, FY + 2.6, FY + 4.6, FLOOR2, FLOOR2 + 2.2, "#FFFFFF", 0.05)]
            for i in range(9):
                R.append(torus(0.22, 0.05, (wx - 2.8 + i * 0.7, FY + 4.9, 11.3 - 0.25 * math.sin(i / 8 * math.pi)),
                               ("#FFFFFF", "#F2C14E", "#8FD3F4")[i % 3], rot=(0, math.pi / 2 * (i % 2), 0), seg=12, mseg=5))
        join(R, name)
        addlight("rooms", point_light((wx, FY + 3.0, 11.4), "#FFE2B8", 260, 1.0))
    # porch: floor, step, roof, posts, lamp
    P = [bx(-8.0, 1.0, 6.0, FY, 0.0, PORCH_Z, "#B9A58A", 0.03), bx(-4.6, -1.4, 5.0, 6.0, 0.0, 0.3, "#B9A58A", 0.03),
         bx(-8.4, 1.4, 5.5, FY, 5.9, 6.2, "#F4F0E8", 0.04)]
    for x in (-7.8, 0.8):
        P.append(bx(x - 0.2, x + 0.2, 5.8, 6.2, PORCH_Z, 5.9, "#FFFFFF", 0.03))
    join(P, "porch")
    snowset.append(bx(-8.6, 1.6, 5.3, FY, 6.2, 6.5, mat(SNOW, 0.7), 0.1, name="porch_snow"))
    lamp = [box((0.45, 0.3, 0.7), (-0.9, FY - 0.3, 4.4), "#2A2A2A", 0.04), box((0.32, 0.2, 0.5), (-0.9, FY - 0.42, 4.4), mat("#FFD48A", 0.3, emit=5.0), 0.03)]
    join(lamp, "porch_lamp")
    addlight("porch", point_light((-0.9, FY - 1.6, 4.6), "#FFC77A", 700, 0.4))
    # tally card + paper crown (hook) on the porch wall left of the door
    build_tally()
    # bushes along the facade
    B = []
    for x in (-10.5, -9.0, 2.6, 7.8, 10.2):
        B.append(ball(1.1, (x, FY - 1.2, 0.8), "#3F6E3A", sz=0.8))
    join(B, "bushes")
    snowset.append(join([ball(1.05, (x, FY - 1.2, 1.25), mat(SNOW, 0.7), sz=0.45) for x in (-10.5, -9.0, 2.6, 7.8, 10.2)], "bush_snow"))
    # neighbours + trees
    house_lite((-30, 16, 0), 14, 9, "#CFE0E8", "#4A5A7A", "#3A5A8A", 0, win_emit=0.6, name="nbrL")
    house_lite((30, 16, 0), 14, 9, "#EBD3C9", "#6A4A3A", "#5A3A2A", 0, win_emit=0.6, name="nbrR")
    Q = []
    for (x, y, s) in ((-17, 4, 1.0), (19, 3, 0.9), (-40, -2, 1.1), (40, -1, 1.0), (-14, 22, 1.2)):
        pine(x, y, s, Q)
    join(Q, "pines")
    snowset.append(join(_pine_snows(((-17, 4, 1.0), (19, 3, 0.9), (-40, -2, 1.1), (40, -1, 1.0), (-14, 22, 1.2))), "pine_snow"))
    snowset += [gable(-30, 16, 15, 9, 9.0, 0.6, mat(SNOW, 0.7), "nbrL_snow"), gable(30, 16, 15, 9, 9.0, 0.6, mat(SNOW, 0.7), "nbrR_snow")]
    # mailbox
    join([cyl(0.12, 3.0, (8.0, -5.0, 1.5), "#5A3A22", 8, 0.0), box((0.9, 1.5, 0.8), (8.0, -5.0, 3.2), "#2F4A7A", 0.2)], "mailbox")
    # street lamp (night)
    join([cyl(0.15, 9.0, (-11.0, -7.0, 4.5), "#3A3F4A", 8, 0.0), box((1.6, 0.5, 0.3), (-10.4, -7.0, 9.0), "#3A3F4A", 0.05),
          box((0.9, 0.4, 0.12), (-10.2, -7.0, 8.8), mat("#FFE2A8", 0.3, emit=4.0), 0.02)], "streetlamp")
    addlight("street", point_light((-10.2, -7.0, 8.2), "#FFD9A0", 900, 0.5))
    addlight("house", point_light((0, FY - 3.0, 9.0), "#FFE6C8", 400, 2.0))
    # night snow layer over everything
    snowset.append(bx(-130, 130, -130, 130, 0.0, 0.1, mat(SNOW, 0.75), name="snowlayer"))
    snowset.append(bx(-8.0, 1.0, 5.3, 6.0, 0.0, 0.45, mat(SNOW, 0.75), 0.1, name="step_snow"))
    D["snowset"] = snowset
    # puddles (day): a few on the lawn, one that grows
    D["puddle_m"] = mat("#7D8DA6", 0.05, metal=0.3)
    pud = []
    for (x, y, r) in ((-6.5, -1.5, 1.3), (5.5, -2.8, 1.0), (-1.0, 3.5, 0.9), (9.5, -3.5, 1.2)):
        pud.append(cyl(r, 0.04, (x, y, 0.03), D["puddle_m"], 24, 0.0))
    D["dayset"].append(join(pud, "puddles"))
    D["bigpud"] = cyl(1.0, 0.04, (1.0, -1.2, 0.035), D["puddle_m"], 40, 0.0, name="bigpud")
    D["rings"] = [torus(1.0, 0.03, (0, 0, -80), mat("#DDE6F0", 0.2, emit=0.5), seg=20, mseg=4, name=f"ring{i}") for i in range(8)]
    # bus stop (DAY 9) at x -24 on the sidewalk
    BS = [cyl(0.1, 6.0, (-21.0, -7.2, 3.0), "#5A6070", 8, 0.0), box((1.4, 0.12, 1.4), (-21.0, -7.2, 5.6), "#2E6FD1", 0.05),
          box((0.8, 0.14, 0.45), (-21.0, -7.2, 5.6), "#FFFFFF", 0.05),
          bx(-28.0, -23.0, -6.6, -6.3, 0.0, 5.2, mat("#BFD6E8", 0.1, alpha=0.45)), bx(-28.4, -22.6, -7.9, -6.2, 5.2, 5.45, "#4A5260", 0.04),
          bx(-27.4, -23.6, -7.0, -6.6, 1.6, 1.8, "#8A5A34", 0.03)]
    for x in (-27.8, -22.8):
        BS.append(bx(x - 0.12, x + 0.12, -7.9, -7.7, 0.0, 5.2, "#4A5260"))
    join(BS, "busstop")


def _pine_snows(lst):
    P = []
    for (x, y, s) in lst:
        pine_snow(x, y, s, P)
    return P


def build_tally():
    """FIRST FLAKE card on the porch wall: paper crown on top, four doodle heads (Dad / Mom / sister / Toby) with tally marks
    (two each – six in all), Toby's column empty."""
    X, Z = -6.0, 3.3
    Yf = FY - 0.22
    P = [bx(X - 1.35, X + 1.35, Yf - 0.06, Yf, Z - 1.15, Z + 0.95, "#FBF6E8", 0.02),
         bx(X - 1.42, X + 1.42, Yf - 0.03, Yf + 0.02, Z - 1.22, Z + 1.02, "#C7A26A", 0.02)]
    heads = (("#3B6FB6", "#4A3020"), ("#2E8B87", "#5A3A22"), ("#F2C14E", "#5A3A22"), (GREEN, MUSTARD))
    for i, (sh, hair) in enumerate(heads):
        x = X - 1.0 + i * 0.66
        P += [bx(x - 0.2, x + 0.2, Yf - 0.1, Yf - 0.06, Z + 0.2, Z + 0.58, SKIN), bx(x - 0.22, x + 0.22, Yf - 0.11, Yf - 0.06, Z + 0.52, Z + 0.66, hair),
              bx(x - 0.26, x + 0.26, Yf - 0.1, Yf - 0.06, Z - 0.05, Z + 0.2, sh)]
        for e in (-0.08, 0.08):
            P.append(bx(x + e - 0.025, x + e + 0.025, Yf - 0.12, Yf - 0.1, Z + 0.38, Z + 0.45, "#222222"))
        if i < 3:
            for k in range(2):
                P.append(bx(x - 0.12 + k * 0.2, x - 0.08 + k * 0.2, Yf - 0.1, Yf - 0.06, Z - 0.95, Z - 0.3, "#222222"))
        else:
            P.append(bx(x - 0.22, x + 0.22, Yf - 0.1, Yf - 0.06, Z - 0.66, Z - 0.6, "#C9CDD6"))   # empty line for Toby
    join(P, "tally")
    t = text3d("FIRST FLAKE", (X, Yf - 0.11, Z + 0.78), 0.26, "#D8262A", 0.02, name="tallytext")
    D["tally_X"] = Vector((X, Yf, Z))


def make_crown(name="crown"):
    """Paper crown (yellow zig-zag band with a paper snowflake glued on the front). Origin = band bottom centre."""
    p = empty((0, 0, -80), name=name)
    parts = []
    n = 10
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 1) / n; am = (a0 + a1) / 2
        r = 0.78
        parts.append(mesh_obj([(r * math.sin(a0), -r * math.cos(a0), 0), (r * math.sin(a1), -r * math.cos(a1), 0),
                               (r * math.sin(a1), -r * math.cos(a1), 0.35), (r * math.sin(am), -r * math.cos(am), 0.75),
                               (r * math.sin(a0), -r * math.cos(a0), 0.35)],
                              [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], mat("#F6C945", 0.5), "crownseg"))
    o = join(parts, name + "_mesh"); o.parent = p
    pf = paper_flake(0.22, name=name + "_flake"); pf.parent = p; pf.location = (0, -0.8, 0.36)
    return p


def build_kitchen():
    WALLC, TRIM = "#F3E7CF", "#FFFFFF"
    floor((25, 23), (KX, -3.0, 0.02), planks("#C99A62", "#B9874F"))
    wall_x(KW, KX - 12.2, KX + 12.2, 12.2, [(KX - 5, KX + 5, 3.0, 10.5)], WALLC, "wall_kback")
    bx(KX - 12.4, KX - 12.0, -14.2, KW + 0.2, 0, 12.2, WALLC, name="wall_kl")
    bx(KX + 12.0, KX + 12.4, -14.2, KW + 0.2, 0, 12.2, WALLC, name="wall_kr")
    bx(KX - 12.4, KX + 12.4, -14.6, -14.2, 0, 12.2, WALLC, name="wall_kfront")
    bx(KX - 12.4, KX + 12.4, -14.6, KW + 0.4, 12.2, 12.5, "#FFFFFF", name="ceil_k")
    T = [bx(KX - 5.3, KX - 5.0, KW - 0.35, KW - 0.1, 3.0, 10.5, TRIM), bx(KX + 5.0, KX + 5.3, KW - 0.35, KW - 0.1, 3.0, 10.5, TRIM),
         bx(KX - 5.3, KX + 5.3, KW - 0.35, KW - 0.1, 10.5, 10.8, TRIM), bx(KX - 5.6, KX + 5.6, KW - 0.8, KW - 0.1, 2.7, 3.0, TRIM),
         bx(KX - 0.12, KX + 0.12, KW - 0.3, KW - 0.1, 3.0, 10.5, TRIM), bx(KX - 5.0, KX + 5.0, KW - 0.3, KW - 0.1, 6.65, 6.85, TRIM)]
    # tiles strip + counter (left) + toaster + fridge (right)
    T += [bx(KX - 12.0, KX - 5.6, KW - 0.25, KW - 0.2, 3.0, 5.0, "#CFE3EE")]
    T += [bx(KX - 12.0, KX - 6.0, KW - 2.6, KW - 0.2, 0.0, 2.9, "#5E8C7A", 0.04), bx(KX - 12.0, KX - 5.8, KW - 2.8, KW - 0.2, 2.9, 3.2, "#EDEDE8", 0.03)]
    for x in (KX - 10.5, KX - 7.5):
        T.append(bx(x - 1.3, x + 1.3, KW - 2.65, KW - 2.6, 0.4, 2.6, "#6E9C8A", 0.02))
    T += [bx(KX + 7.6, KX + 11.8, KW - 3.4, KW - 0.2, 0.0, 9.0, "#EEF2F4", 0.12), bx(KX + 7.9, KX + 8.1, KW - 3.5, KW - 3.4, 4.6, 7.4, "#9AA3AD")]
    join(T, "kitchen_fixtures")
    # toaster
    D["toaster_top"] = Vector((KX - 8.2, KW - 1.4, 4.4))
    join([box((1.5, 1.0, 1.1), (KX - 8.2, KW - 1.4, 3.75), "#C9CDD3", 0.15, ), box((0.9, 0.18, 0.06), (KX - 8.2, KW - 1.6, 4.31), "#2A2A2A", 0.0),
          box((0.9, 0.18, 0.06), (KX - 8.2, KW - 1.2, 4.31), "#2A2A2A", 0.0), box((0.18, 0.12, 0.35), (KX - 7.4, KW - 1.4, 3.8), "#2A2A2A", 0.04)], "toaster")
    # calendar (December, every day crossed out) right of the window
    build_calendar(Vector((KX + 7.0, KW - 0.25, 6.6)))
    # table
    D["ktop"] = table((KX, 2.0, 0), (8.4, 3.6), 3.1, "#B07A48")
    # ceiling lamp + window light
    join([cyl(1.0, 0.4, (KX, 0.0, 12.0), "#FFF1D8", 24, 0.05), cyl(0.9, 0.1, (KX, 0.0, 11.78), mat("#FFE8C0", 0.3, emit=1.1), 24, 0.0)], "klamp")
    addlight("kit", point_light((KX, 0.0, 10.6), "#FFE2B8", 900, 1.5))
    addlight("kit", area_light((KX, KW - 0.6, 7.0), (KX, -4.0, 3.5), 250, 8, "#DCE6F2"))
    # backyard behind the window
    floor((60, 50), (KX, KW + 25.5, -0.01), mat("#4F7D46", 0.35))
    Y = [bx(KX - 30, KX + 30, 30.0, 30.4, 0.0, 4.0, "#B98A5A"), bx(KX - 30, KX + 30, 29.8, 30.0, 1.0, 1.3, "#A4774A"),
         bx(KX - 30, KX + 30, 29.8, 30.0, 3.0, 3.3, "#A4774A")]
    for x in range(-28, 29, 3):
        Y.append(bx(KX + x - 0.15, KX + x + 0.15, 29.7, 30.0, 0.0, 4.3, "#A4774A"))
    Y += [bx(KX - 13, KX - 7, 22.0, 26.0, 0.0, 5.0, "#C8553A", 0.06)]
    pine(KX + 10, 25, 1.1, Y); pine(KX - 18, 27, 1.3, Y); pine(KX + 20, 33, 1.4, Y)
    join(Y, "yard")
    house_lite((KX + 2, 44, 0), 14, 9, "#D8E4C8", "#5A6A4A", "#4A3A2A", 180, win_emit=0.4, name="yard_house")
    ys = [bx(KX - 30, KX + 30, KW + 0.3, 50, 0.0, 0.12, mat(SNOW, 0.75), name="yard_snow"),
          gable(KX - 10, 24.0, 6.6, 4.6, 5.0, 0.4, mat(SNOW, 0.7), "shed_snow")]
    pine_snow(KX + 10, 25, 1.1, ys); pine_snow(KX - 18, 27, 1.3, ys); pine_snow(KX + 20, 33, 1.4, ys)
    ys.append(bx(KX - 30, KX + 30, 29.7, 30.5, 4.0, 4.4, mat(SNOW, 0.75)))
    D["yardsnow"] = ys
    addlight("yardsnow", area_light((KX, 18, 14), (KX, 18, 0), 1500, 20, "#F2F6FF"))
    addlight("kit", area_light((KX, 20, 14), (KX, 18, 0), 600, 20, "#C8D2DE"))
    D["dayset"].append(bx(KX - 4, KX + 6, 12, 15, 0.0, 0.03, D["puddle_m"], name="yard_puddle"))


def build_calendar(P0):
    P = [bx(P0.x - 1.6, P0.x + 1.6, P0.y - 0.06, P0.y, P0.z - 1.8, P0.z + 1.2, "#FFFFFF", 0.02),
         bx(P0.x - 1.6, P0.x + 1.6, P0.y - 0.08, P0.y - 0.05, P0.z + 0.55, P0.z + 1.2, "#C8323A", 0.02),
         box((0.3, 0.08, 0.3), (P0.x, P0.y - 0.08, P0.z + 1.32), "#6A6A6A", 0.03)]
    X = []
    for d in range(31):
        r, c = divmod(d + 2, 7)
        x = P0.x - 1.35 + c * 0.45; z = P0.z + 0.25 - r * 0.42
        P.append(bx(x - 0.17, x + 0.17, P0.y - 0.08, P0.y - 0.06, z - 0.15, z + 0.15, "#E8EEF4"))
        for s in (-1, 1):
            X.append(box((0.44, 0.03, 0.07), (x, P0.y - 0.1, z), "#D8262A", 0.0, rot=(0, s * 0.8, 0)))
    join(P, "calendar")
    join(X, "calendar_x")
    D["cal"] = P0
    text3d("DEC", (P0.x, P0.y - 0.1, P0.z + 0.88), 0.42, "#FFFFFF", 0.02, name="caltext")


def build_cast():
    toby = Toby(); dj = Dancer()
    dad = Blox("dad", skin="light", shirt="#3B6FB6", pants="#6B5A45", shoes="#2A2A2A", arms="#3B6FB6",
               hair=("short", "#4A3020"), extras=[("roundglasses", "#222222"), ("hands",)], face="neutral")
    mom = Blox("mom", skin="tan", shirt="#2E8B87", pants="#2F4A7A", shoes="#F2E6D8", arms="#2E8B87",
               hair=("bun", "#5A3A22"), extras=[("hands",), ("stripe", "#F2E6D8")], face="happy")
    sis = Sister("sister")
    dadn = Blox("dadn", skin="light", shirt="#7A2E3A", pants="#A9C8F0", shoes="#5A4A3A", arms="#7A2E3A",
                hair=("short", "#4A3020"), extras=[("roundglasses", "#222222"), ("placket", "#A9C8F0"), ("hands",)], face="neutral")
    for z in (0.35, 0.95, 1.55):      # pyjama stripes on the trousers
        for lg in (dadn.lgL, dadn.lgR):
            box((1.0, 1.0, 0.16), (0, 0, -z), "#5F86C4", 0.02, parent=lg)
    momn = Blox("momn", skin="tan", shirt="#C0453A", pants="#C0453A", shoes="#F2E6D8", arms="#C0453A",
                hair=("short", "#5A3A22"), hat=("beanie", "#F2F2F2", "#E03A4A"), extras=[("hands",), ("plaid", "#7A1E1E")], face="neutral")
    sisn = Sister("sisn", pajamas=True)
    ump = Townie(4, "ump", party=False)
    D.update(toby=toby, dj=dj, dad=dad, mom=mom, sis=sis, dadn=dadn, momn=momn, sisn=sisn, ump=ump)
    D["cast"] = [toby, dj.c, dad, mom, sis, dadn, momn, sisn, ump]
    D["defface"] = {"toby": "neutral", "dancer": "happy", "dad": "neutral", "mom": "happy", "sister": "laugh",
                    "dadn": "neutral", "momn": "neutral", "sisn": "neutral", "ump": "neutral"}
    D["tongues"] = {}
    for c in (toby, dad, mom, sis, dadn, momn, sisn, dj.c):
        piv = empty((0, -0.58, 0.36), c.headpiv, c.name + "_tpiv"); piv.rotation_mode = 'XYZ'
        box((0.4, 0.34, 0.08), (0, -0.15, 0), mat(TONGUE, 0.35), 0.04, parent=piv, name=c.name + "_tg")
        D["tongues"][c.name] = piv
    # extras on figures: towel, rain boots, snow cap
    D["towel"] = join([box((1.55, 1.5, 0.35), (0, 0.05, 1.45), "#8FC4E8", 0.15), box((1.5, 0.3, 1.3), (0, 0.75, 0.85), "#8FC4E8", 0.12),
                       box((0.3, 1.2, 0.9), (0.8, 0.1, 1.0), "#8FC4E8", 0.12)], "towel")
    D["towel"].parent = toby.headpiv
    D["boots"] = [box((1.12, 1.18, 1.0), (0, -0.03, -1.55), "#F2C318", 0.08, parent=lg, name="boot") for lg in (toby.lgL, toby.lgR)]
    D["snowcap"] = ball(0.62, (0.05, 0.05, 1.82), mat(SNOW, 0.7), sz=0.45, parent=toby.headpiv, name="snowcap")
    D["dripdrops"] = [ball(0.05, (0, 0, -80), mat("#BFD6F0", 0.1, emit=0.4), sz=1.3, name=f"drip{i}") for i in range(2)]


def tongue(c, on=True, ext=1.0, face=True, tip_down=20.0):
    piv = D["tongues"][c.name]
    show(piv, on)
    if on:
        piv.scale = (1, max(0.05, ext), 1); piv.rotation_euler = (math.radians(tip_down), 0, 0)
        if face: c.face("tongue")
    return c


def tongue_tip(c, ext=1.0):
    piv = D["tongues"][c.name]
    return c._chain(c.root, c.hip, c.neck, c.headpiv, piv) @ Vector((0, -0.33, 0.05))


def snap(t, t0, k=0.07):
    """Tongue extension for a snap at t0 (0 -> 1 fast, stays out)."""
    return 0.25 + 0.75 * eout((t - t0 + 0.08) / k) if t >= t0 - 0.08 else 0.25


# =============================================================================== PROPS
def popcorn(name, seed=0):
    rs = random.Random(seed)
    parts = [ball(0.12, (0, 0, 0), "#FFF6DC", sz=0.85)]
    for i in range(4):
        a = rs.uniform(0, 6.28); b = rs.uniform(-0.8, 0.8)
        parts.append(ball(rs.uniform(0.07, 0.1), (0.09 * math.cos(a), 0.09 * math.sin(a), 0.07 * b), "#FFF3D0" if i % 2 else "#FBE6B0"))
    o = join(parts, name); o.location = (0, 0, -80)
    return o


def build_props():
    D["props"] = []

    def reg(k, o):
        D[k] = o; D["props"].append(k); o.rotation_mode = 'XYZ'; return o

    for i in range(4):
        reg(f"pop{i}", popcorn(f"pop{i}", i))
    reg("sprk", join([cyl(0.05, 0.22, (0, 0, 0), c, 8, 0.0, rot=(0, math.pi / 2, (i * 1.3))) for i, c in enumerate(["#FF4F7B"])], "sprk"))
    sp = []
    rs = random.Random(5)
    for i in range(18):
        sp.append(cyl(0.04, 0.18, (rs.uniform(-0.3, 0.3), rs.uniform(-0.3, 0.3), rs.uniform(-1.6, 0)), ("#FF4F7B", "#FFD34A", "#5AC8FF", "#7CE07C", "#C77DFF")[i % 5],
                      8, 0.0, rot=(rs.uniform(0, 3), rs.uniform(0, 3), 0)))
    reg("sprinkles", join(sp, "sprinkles"))
    reg("shaker", join([cyl(0.32, 0.9, (0, 0, 0), "#F4F4F4", 16, 0.04), cyl(0.34, 0.25, (0, 0, -0.55), "#E8463A", 16, 0.04),
                        ball(0.06, (0.1, 0, -0.7), "#FFD34A"), ball(0.06, (-0.1, 0.05, -0.7), "#5AC8FF")], "shaker"))
    reg("pbowl", join([cyl(1.1, 0.7, (0, 0, 0.35), "#D8262A", 28, 0.06), cyl(1.12, 0.12, (0, 0, 0.52), "#FFFFFF", 28, 0.0)]
                      + [ball(0.22, (0.6 * math.cos(a), 0.6 * math.sin(a), 0.75 + 0.1 * (k % 2)), "#FFF3D0") for k, a in enumerate([j * 0.7 for j in range(9)])]
                      + [ball(0.24, (0.0, 0.0, 0.85), "#FFF6DC")], "pbowl"))
    reg("toast", join([box((1.1, 0.16, 1.1), (0, 0, 0), "#E0B070", 0.08), box((1.22, 0.14, 1.22), (0, 0.02, 0), "#9A5E2A", 0.1)], "toast"))
    reg("crust", join([box((0.18, 0.16, 1.2), (-0.52, 0, 0), "#9A5E2A", 0.06), box((0.18, 0.16, 1.2), (0.52, 0, 0), "#9A5E2A", 0.06),
                       box((1.2, 0.16, 0.18), (0, 0, -0.52), "#9A5E2A", 0.06), box((0.2, 0.15, 0.3), (-0.38, 0, -0.38), "#E0B070", 0.05)], "crust"))
    reg("tcorner", join([prism([(0, 0), (0.45, 0), (0, 0.45)], 0.14, (0, 0, 0), "#E0B070"),
                         box((0.5, 0.15, 0.08), (0.22, 0.07, 0.0), "#9A5E2A", 0.03)], "tcorner"))
    D["tcorner"].data.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    reg("drop", ball(0.075, (0, 0, -80), mat("#9CC4F0", 0.05, emit=0.35, alpha=0.85), sz=1.35, name="drop"))
    reg("crown", make_crown())
    reg("umb", umbrella("#FFD21F", 1.75, 2.6))
    reg("umb2", umbrella("#2A2F3A", 1.6, 2.5, name="umb2"))
    net, hoop = butterfly_net()
    reg("net", net); D["hoop"] = hoop; hoop.rotation_mode = 'XYZ'
    reg("hero", snowflake_hero(0.62))
    reg("mini", join([snowflake_hero(0.16, name="mini_a")], "mini"))
    for i in range(6):
        reg(f"pf{i}", paper_flake(0.34, name=f"pf{i}"))
    D["pf_lawn"] = []
    soggy = mat("#C9CDD3", 0.8)
    for i, (x, y, a) in enumerate(((-3.5, -2.0, 0.3), (2.6, 0.5, 1.1), (5.8, 3.0, 2.0), (-6.8, 2.5, 0.7), (0.2, 4.6, 1.6), (7.5, -1.0, 2.6),
                                   (-1.2, -3.8, 0.1), (3.9, -3.6, 1.3))):
        w = paper_flake(0.34, name=f"pfl{i}"); w.rotation_mode = 'XYZ'; w.location = (x, y, 0.05); w.rotation_euler = (math.pi / 2, 0, a)
        s = paper_flake(0.36, m=soggy, name=f"pfs{i}"); s.rotation_mode = 'XYZ'; s.location = (x, y, 0.045); s.rotation_euler = (math.pi / 2, 0.08, a)
        s.scale = (1.0, 1.0, 0.6)
        D["pf_lawn"].append((w, s))
    reg("scissors", join([box((0.08, 0.05, 0.9), (0.05, 0, 0.45), "#C9CDD3", 0.01, rot=(0, 0.25, 0)), box((0.08, 0.05, 0.9), (-0.05, 0, 0.45), "#C9CDD3", 0.01, rot=(0, -0.25, 0)),
                          torus(0.16, 0.05, (0.18, 0, -0.15), "#E8463A", rot=(math.pi / 2, 0, 0), seg=12, mseg=5),
                          torus(0.16, 0.05, (-0.18, 0, -0.15), "#E8463A", rot=(math.pi / 2, 0, 0), seg=12, mseg=5)], "scissors"))
    reg("pstack", join([box((0.9, 0.7, 0.3), (0, 0, 0), "#FBFBF7", 0.02), box((0.9, 0.7, 0.02), (0, 0, 0.1), "#E8EAEE", 0.0)], "pstack"))
    reg("spoon", join([box((0.1, 0.9, 0.06), (0, 0.45, 0), "#C9CDD3", 0.02), ball(0.18, (0, 1.0, 0), "#C9CDD3", sz=0.35)], "spoon"))
    reg("cpiece", torus(0.12, 0.05, (0, 0, -80), "#E8A23A", seg=10, mseg=5, name="cpiece"))
    # breakfast: bowls + box on the table
    D["bowls"] = []
    for i, (x, y) in enumerate(((KX - 3.8, 2.0), (KX - 2.1, 2.9), (KX + 2.1, 2.9), (KX + 3.8, 2.0))):
        D["bowls"].append(cereal_bowl((x, y, D["ktop"]), 0.62, ("#FFFFFF", "#8FC4E8", "#F2C14E", "#FFFFFF")[i], name=f"cbowl{i}", seed=i))
    D["cbox"] = cereal_box((KX + 0.1, 2.4, D["ktop"]), name="cbox")
    D["chairs"] = []
    for (x, y, yaw) in ((KX - 2.3, 4.85, 0), (KX + 2.3, 4.85, 0), (KX - 5.9, 2.0, 75), (KX + 5.8, 1.6, -45)):
        D["chairs"].append(chair((x, y, 0), yaw, "#8A5A34", seat=1.8))
    # sparkle ('tink') + splash bits
    st = []
    for k in range(8):
        a = k * math.pi / 4; r = 0.34 if k % 2 == 0 else 0.1
        st.append((r * math.cos(a), r * math.sin(a)))
    D["spark"] = prism(st, 0.02, (0, 0, -80), mat("#FFF6C8", 0.3, emit=6.0), name="spark")
    D["spark"].data.transform(Matrix.Translation((0, 0, -0.01)))
    D["splash"] = [ball(0.06, (0, 0, -80), mat("#DDEBFA", 0.1, emit=0.8), name=f"spl{i}") for i in range(6)]
    # day counter texts (parented to the camera)
    D["counter"] = {}
    for s in ("DAY 1", "DAY 2", "DAY 5", "DAY 9", "DAY 14", "DAY 19", "DAY 22", "DAY 23"):
        tx = text3d(s, (0, 0, 0), 1.0, mat("#FFFFFF", 0.4, emit=3.0), 0.02, rot=(0, 0, 0), align='LEFT', name="ctr_" + s)
        pl = box((1, 1, 0.02), (0, 0, -0.04), mat("#18202E", 0.9, emit=1.0), 0.0, name="ctrplate_" + s)
        D["counter"][s] = (tx, pl)


# =============================================================================== per-frame reset
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.root.rotation_mode = 'XYZ'
        c.at(1000 + i * 30, 1000, 0); c.pose(); c.face(D["defface"].get(c.name, "neutral")); show(c.root, True)
    for piv in D["tongues"].values(): show(piv, False)
    show(D["towel"], False); show(D["snowcap"], False)
    for b in D["boots"]: show(b, False)
    for k in D["props"]:
        o = D[k]; o.parent = None; o.scale = (1, 1, 1); o.location = (0, 0, -80); show(o, False)
        if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = (1, 0, 0, 0)
        else: o.rotation_euler = (0, 0, 0)
    D["hoop"].rotation_euler = (0, 0, 0)
    for o in D["dripdrops"] + D["splash"] + D["rings"]: o.hide_render = True
    D["spark"].hide_render = True
    for w, s in D["pf_lawn"]: w.hide_render = True; s.hide_render = True
    for tx, pl in D["counter"].values(): tx.hide_render = True; pl.hide_render = True
    D["bigpud"].scale = (1, 1, 1); D["bigpud"].hide_render = True
    for b in D["bowls"] + [D["cbox"]]: show(b, False)
    for ch in D["chairs"]: show(ch, False)
    D["fdoor_piv"].rotation_euler = (0, 0, 0)
    D["rain"].on(False); D["snow"].on(False)
    D.update(tgt=None, keyp_override=None, room=None, wx=None, ctr=None, ctr_big=False)


def place(key, loc, rot=(0, 0, 0), parent=None, scale=None):
    o = D[key]; show(o, True); o.parent = parent; o.location = Vector(loc)
    if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = Euler(rot).to_quaternion()
    else: o.rotation_euler = Euler(rot)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o


# =============================================================================== FX
def sparkle(S, t, t0, P, dur=0.3, s=1.0):
    u = (t - t0) / dur
    if not (0 <= u < 1): return
    o = D["spark"]; o.hide_render = False
    face_cam(o, S, P, spin=u * 1.2)
    k = s * (pop(u / 0.35) if u < 0.35 else 1.0 - 0.8 * ((u - 0.35) / 0.65))
    o.location = Vector(P); o.scale = (max(0.05, k),) * 3


def splash(t, t0, P, dur=0.3, s=1.0):
    u = (t - t0) / dur
    if not (0 <= u < 1): return
    for i, o in enumerate(D["splash"]):
        a = i * math.pi / 3 + 0.4
        o.hide_render = False
        o.location = Vector(P) + Vector((math.cos(a) * 0.5 * u * s, math.sin(a) * 0.3 * u * s, 0.45 * u * s - 1.2 * u * u * s))
        o.scale = (1 - 0.6 * u,) * 3


def ripples(t, pts, rate=1.6):
    """Expanding rain rings on puddles (pts: [(x, y, rmax)])."""
    for i, o in enumerate(D["rings"]):
        x, y, rm = pts[i % len(pts)]
        ph = (t * rate + i * 0.37) % 1.0
        o.hide_render = False
        rs = random.Random(i * 7 + int(t * rate + i * 0.37))
        o.location = (x + rs.uniform(-rm, rm) * 0.5, y + rs.uniform(-rm, rm) * 0.5, 0.075)
        s = 0.12 + 0.5 * ph
        o.scale = (s, s, 1)


def drop(key, t, tl, tip, dur=0.5, h=3.0, wob=0.0, wobf=1.6, after=0.4, side=(1, 0, 0), spin=5.0, scale=1.0, rot0=(0, 0, 0)):
    """Prop `key` falls onto world point `tip`, landing at tl (wobbling sideways), then sits there for `after` s."""
    if t < tl - dur or t > tl + after: return False
    u = clamp((t - (tl - dur)) / dur)
    if t >= tl:
        P = Vector(tip)
        rot = rot0
    else:
        k = 1 - u
        P = Vector(tip) + Vector(side) * (wob * math.sin(u * wobf * 2 * math.pi) * k) + Vector((0, 0, h * (k ** 1.15)))
        rot = (rot0[0] + spin * k * 0.3, rot0[1] + 0.6 * math.sin(u * 9), rot0[2] + spin * k)
    place(key, P, rot, scale=scale)
    return True


def drips(t, c):
    """Water dripping off Toby's nose (the hook)."""
    nose = c.head_pos(fwd=0.66, up=-0.18)
    for i, o in enumerate(D["dripdrops"]):
        ph = (t * 1.25 + i / 3) % 1.0
        o.hide_render = False
        o.location = nose + Vector((0.05 * i - 0.05, -0.08, -2.2 * ph * ph))
        s = 0.5 + 0.5 * min(1, ph * 4)
        o.scale = (s, s, s)


def counter(s, big=False):
    D["ctr"] = s; D["ctr_big"] = big


def apply_counter(S):
    s = D.get("ctr")
    if not s: return
    tx, pl = D["counter"][s]
    cmo = S.camera
    lens = cmo.data.lens
    d = 1.0
    hh = d * 18.0 / lens; hw = hh * 1080 / 1920
    big = D.get("ctr_big")
    size = hh * (0.2 if big else 0.13)
    tx.parent = cmo; pl.parent = cmo
    tx.hide_render = False; pl.hide_render = False
    tx.scale = (size, size, size)
    wtxt = D["ctrw"][s] * size
    if big:
        x0 = -wtxt / 2; y0 = hh * 0.56
    else:
        x0 = -hw * 0.86; y0 = hh * 0.68
    tx.location = (x0, y0, -d); tx.rotation_euler = (0, 0, 0)
    pad = size * 0.32
    pl.location = (x0 + wtxt / 2, y0 + size * 0.04, -d - 0.012)
    pl.scale = (wtxt + 2 * pad, size * 1.25, 0.05); pl.rotation_euler = (0, 0, 0)


def weather(kind, amount=1.0, fixed=None, speed=None):
    D["wx"] = (kind, amount, fixed, speed)


def apply_weather(S, t):
    w = D.get("wx")
    if not w: return
    kind, amount, fixed, speed = w
    M = S.camera.matrix_basis
    if fixed is not None:
        cen = Vector(fixed); yaw = 0.0
    else:
        f = M.to_3x3() @ Vector((0, 0, -1)); f.z = 0
        if f.length < 1e-3: f = Vector((0, 1, 0))
        f.normalize()
        cen = M.translation + f * 18.5; cen.z = M.translation.z - 9.0
        yaw = math.degrees(math.atan2(-f.x, f.y))
    if kind == "rain":
        D["rain"].at(t, cen, yaw, amount)
    else:
        D["snow"].at(t, cen, yaw, amount, speed or 1.3)


# =============================================================================== set-ups
def lawn_day(t, mood="rain", dancer=(11.5, -3.0), rain=1.0, puddle=None):
    setmood(mood); D["set"] = "LAWN"
    if rain > 0: weather("rain", rain)
    if dancer: dancer_at(t, dancer[0], dancer[1], yaw_to(dancer[0], dancer[1], 0, -12))
    if puddle:
        x, y, r = puddle
        p = D["bigpud"]; p.hide_render = False; p.location = (x, y, 0.035); p.scale = (r, r * 0.8, 1)
        if rain > 0: ripples(t, [(x, y, r * 0.8), (-6.5, -1.5, 1.0), (5.5, -2.8, 0.8)])
    elif rain > 0:
        ripples(t, [(-6.5, -1.5, 1.0), (5.5, -2.8, 0.8), (-1.0, 3.5, 0.7), (9.5, -3.5, 1.0)])


def lawn_night(t, snow=0.5, speed=1.0, dancer=(6.0, 6.2)):
    setmood("night"); D["set"] = "LAWN"
    if snow > 0: weather("snow", snow, speed=speed)
    if dancer: dancer_at(t, dancer[0], dancer[1], yaw_to(dancer[0], dancer[1], 0, -14), tongue_out=True)
    D["fdoor_piv"].rotation_euler = (0, 0, 0)


def kitchen(t, mood="kitchen", dancer=True, rain=1.0):
    setmood(mood); D["set"] = "KIT"; D["room"] = "KIT"
    if mood == "payoff":
        weather("snow", 1.0, fixed=(KX, KW + 15.5, 0.0), speed=1.6)
    elif rain > 0:
        weather("rain", rain, fixed=(KX, KW + 15.5, 0.0))
    if dancer: dancer_at(t, KX + 2.6, 17.0, 0)


def dancer_at(t, x, y, yaw=0, z=0.0, speed=1.0, amt=1.0, tongue_out=False):
    dj = D["dj"]; dj.at(x, y, yaw, z)
    if tongue_out:
        dance(dj.c, t, None, speed, amt, faces=("tongue", "tongue"))
        tongue(dj.c, True, 0.9, face=False)
    else:
        dj.dance(t, speed=speed, amt=amt)
    return dj.c


def stand(c, x, y, yaw, face=None, t=0.0, seed=0, amt=0.25, z=0.0, tilt=None, **kw):
    c.at(x, y, yaw, z=z, tilt=tilt); c.idle(t, seed, amt, **kw)
    if face: c.face(face)
    return c


def hold_umb(c, key="umb", side="R", fwd=55, tilt=(0, 0)):
    """Figure holds an umbrella up: arm forward, canopy over the head."""
    if side == "R": c.shR.rotation_euler = (math.radians(-fwd), math.radians(-8), 0)
    else: c.shL.rotation_euler = (math.radians(-fwd), math.radians(8), 0)
    h = hand_c(c, side, 1.75)
    place(key, h - Vector((0, 0, 0.15)), (math.radians(tilt[0]), math.radians(tilt[1]), 0), scale=c.root.scale[0] * 1.05)


def tobyup(t, x, y, yaw=0, ext=1.0, look=-24, face=True, seed=1, z=0.0, tilt=None, arms=(8, 18), head_yaw=0.0):
    """Toby with his tongue out at the sky (deadpan)."""
    c = D["toby"]
    c.at(x, y, yaw, z=z, tilt=tilt)
    c.idle(t, seed, 0.12, armL=(arms[0], arms[1]), armR=(arms[0], arms[1]), head=(head_yaw, look, 0))
    tongue(c, True, ext, face)
    return c


# =============================================================================== SHOTS
def make_shots(S):
    T = D["T"]
    shots = []

    def shot(t0, fn): shots.append((t0, fn))

    toby, dad, mom, sis = D["toby"], D["dad"], D["mom"], D["sis"]
    dadn, momn, sisn = D["dadn"], D["momn"], D["sisn"]
    sp = T["span"]

    def W(b, i, d=None):
        L = T.get(b, [])
        if -len(L) <= i < len(L): return L[i]
        return d if d is not None else sp[b][0]

    def cuts(k, pre=0.03):
        r = T.get(f"refrain{k}", [])
        a, b = sp[f"refrain{k}"]
        if len(r) < 5: r = [a + i * (b - a) / 5 for i in range(5)]
        st = [x - pre for x in r]
        return [(st[i], st[i + 1] if i < 4 else b, r[i] + 0.06) for i in range(5)]

    # ================= HOOK (frame 0 designed first)
    TP = Vector((0.0, -1.0, 0.0))            # Toby's lawn spot (hook)
    SISP = (4.2, 5.8)

    def hook_sis(t, face="laugh"):
        c = stand(sis, SISP[0], SISP[1], -22, face, t, 3, 0.2, head=(0, -6, 0))
        c.pose(armL=(25 + 8 * math.sin(t * 9), 20), armR=(55, 8), head=(0, -6 + 5 * math.sin(t * 9), 4 * math.sin(t * 7)),
               bob=0.04 * abs(math.sin(t * 9)))
        c.face(face)
        hold_umb(c, "umb", "R", 58)
        return c

    def frame0(S, t, u):
        lawn_day(t, dancer=(11.5, -2.0), puddle=(1.6, 0.6, 1.6))
        c = tobyup(t, TP.x, TP.y, -6, 1.3, -26, arms=(4, 3))
        drips(t, c)
        hook_sis(t)
        hp = c.head_pos()
        # ECU from slightly below, the sister + umbrella over his shoulder (screen right), the house behind
        C(S, hp + Vector((lerp(-0.7, -0.6, u), lerp(-5.6, -5.0, u), 0.1)), hp + Vector((1.0, 0, -0.3)), 30, 0, 0.0, t)

    shot(0.0, lambda S, t: frame0(S, t, clamp(t / 1.95)))

    t_h1 = W("hook", 7) - 0.03            # 'picks'
    t_h2 = W("hook", 9) - 0.05            # "I've"

    def h1(S, t):                          # CU the FIRST FLAKE card + paper crown by the front door (no Toby tally)
        lawn_day(t, dancer=None)
        X = D["tally_X"]
        place("crown", X + Vector((0, -0.25, 1.05)), (0, 0, 0), scale=0.9)
        cam(S, t, t_h1, t_h2, X + Vector((0.5, -5.6, 1.6)), X + Vector((0.3, -4.6, 1.5)), X + Vector((0, 0, 1.15)), lens=34)
    shot(t_h1, h1)

    def h2(S, t):                          # ECU Toby deadpan in the rain; one drop lands on his tongue, no reaction
        lawn_day(t, dancer=(11.5, -2.0), puddle=(1.6, 0.6, 1.6))
        c = tobyup(t, TP.x, TP.y, -6, 1.3, -22)
        drips(t, c)
        hook_sis(t)
        tip = tongue_tip(c)
        tl = W("hook", 11) + 0.1          # 'six'
        if drop("drop", t, tl, tip, 0.35, 2.4, 0.0):
            pass
        splash(t, tl, tip, 0.3, 0.6)
        hp = c.head_pos()
        cam(S, t, t_h2, sp["hook"][1], hp + Vector((2.6, -4.6, -0.2)), hp + Vector((2.2, -3.9, -0.25)), hp + Vector((0.1, 0, -0.3)), lens=32)
    shot(t_h2, h2)

    # ================= TRAIN (kitchen): wide stance, tongue out, Dad with the popcorn bowl
    TK = Vector((KX - 1.6, -3.2, 0))      # Toby's training spot
    DK = Vector((KX + 3.4, -0.6, 0))      # Dad's spot

    def dad_bowl(t, toss=None, face="happy"):
        c = stand(dad, DK.x, DK.y, yaw_to(DK.x, DK.y, TK.x, TK.y), face, t, 2, 0.1)
        c.pose(armL=(62, -6), armR=(62, -6), head=(0, 6, 0))
        if toss is not None:
            k = math.sin(math.pi * clamp((t - toss + 0.25) / 0.4))
            c.shR.rotation_euler = (math.radians(-(62 + 70 * k)), math.radians(8), 0)
        c.face(face)
        hb = (hand_c(c, "L") + hand_c(c, "R")) / 2
        place("pbowl", hb + Vector((0, 0, -0.1)), (0, 0, 0), scale=0.75)
        return c

    def toby_train(t, ext=1.0, look=-18, lean=0.0, seed=2, x=None):
        c = toby
        c.at(TK.x if x is None else x, TK.y, 8, tilt=(0, lean))
        c.pose(armL=(10, 42), armR=(10, 42), legL=-8, legR=8, head=(0, look, 0), lean=6, bob=-0.12)
        tongue(c, True, ext)
        return c

    t_train = sp["train"][0]
    r1 = cuts(1)
    t_r1a = r1[0][0] - 0.34                # the wobble shot starts a little before the first BLEH (plant)

    def train(S, t):
        kitchen(t)
        c = toby_train(t, snap(t, W("train", 2)), -14)
        dad_bowl(t)
        cam(S, t, t_train, t_r1a, (KX - 0.2, -13.0, 5.4), (KX - 0.3, -11.8, 5.2), (KX + 0.4, 0.0, 3.6), lens=26)
    shot(t_train, train)

    # ================= REFRAIN 1: five catches (popcorn wobble / far popcorn / sprinkle / two popcorn / toast corner)
    def r1_0(S, t):                        # LOW angle under the falling popcorn: it WOBBLES, Toby leans to read it, catch
        kitchen(t)
        tl = r1[0][2]
        u = clamp((t - t_r1a) / (tl - t_r1a))
        lean = 7 * math.sin(u * 1.6 * 2 * math.pi) * (1 - u)
        c = toby_train(t, 1.0, -30, lean)
        dad_bowl(t, toss=t_r1a - 0.1)
        tip = tongue_tip(c)
        drop("pop0", t, tl, tip, tl - t_r1a + 0.05, 3.4, 0.85, 1.6, 0.3, side=(1, 0, 0))
        sparkle(S, t, tl, tip + Vector((0, -0.1, 0.25)))
        hp = c.head_pos()
        C(S, hp + Vector((-0.9, -4.2, -1.6)), hp + Vector((0.1, 0, 0.55)), 26, 4, 0.0, t)
    shot(t_r1a, r1_0)

    def r1_cut(i, key, cam_d, look=-24, src=None, fn_extra=None, lens=30, roll=0.0):
        a, b, tl = r1[i]

        def f(S, t):
            kitchen(t)
            c = toby_train(t, snap(t, a + 0.02), look)
            dad_bowl(t)
            tip = tongue_tip(c)
            if fn_extra: fn_extra(S, t, c, tip, tl)
            if key: drop(key, t, tl, tip, 0.22, 1.1, 0.15, 1.0, 0.3)
            sparkle(S, t, tl, tip + Vector((0, -0.1, 0.25)))
            hp = c.head_pos()
            C(S, hp + Vector(cam_d), hp + Vector((0, 0, -0.15)), lens, roll, 0.0, t)
        shot(a, f)

    def ex_mom(S, t, c, tip, tl):              # Mom shakes ONE sprinkle over his tongue
        m = stand(mom, TK.x - 3.3, TK.y + 0.6, yaw_to(TK.x - 3.3, TK.y + 0.6, TK.x, TK.y), "happy", t, 4, 0.1)
        aim_arm(m, "R", tip + Vector((0.0, 0.0, 2.2)))
        place("shaker", hand_c(m, "R", 2.0) + Vector((0, 0, 0.1)), (0.25 * math.sin(t * 40), 0, 0))
        drop("sprk", t, tl, tip, 0.22, 1.2, 0.0)

    def ex_two(S, t, c, tip, tl):              # two popcorn at once – he takes the left one
        drop("pop2", t, tl, tip, 0.22, 1.1, 0.0)
        drop("pop3", t, tl + 0.3, tip + Vector((1.1, 0, -1.4)), 0.5, 2.5, 0.0, after=0.0)

    def ex_toast(S, t, c, tip, tl):            # a toast corner pops up out of the toaster and lands on the tongue
        drop("tcorner", t, tl, tip, 0.22, 1.2, 0.0, rot0=(0, 0, 0.5))

    r1_cut(1, "pop1", (2.6, -2.6, 0.2), lens=30, roll=-3)
    r1_cut(2, None, (-2.1, -2.9, 0.6), fn_extra=ex_mom, lens=28, roll=3)
    r1_cut(3, None, (0.4, -3.2, -1.6), fn_extra=ex_two, lens=26, roll=-4)
    r1_cut(4, None, (1.9, -3.0, -0.9), fn_extra=ex_toast, lens=28, roll=2)

    # ================= CAUGHT: popcorn -> sprinkles -> Dad's toast gone
    t_c1 = W("caught", 3) - 0.05               # Sprinkles
    t_c2 = W("caught", 4) - 0.05               # Dad's

    def c0(S, t):                              # popcorn mid-air close to his tongue, Dad tossing behind
        kitchen(t)
        c = toby_train(t, 1.0, -20)
        dad_bowl(t, toss=sp["caught"][0] + 0.15)
        tip = tongue_tip(c)
        tl = W("caught", 2) + 0.35
        drop("pop1", t, tl, tip, 0.8, 3.0, 0.6, 1.2, 0.4, side=(1, 0, 0))
        sparkle(S, t, tl, tip + Vector((0, -0.1, 0.25)))
        hp = c.head_pos()
        cam(S, t, sp["caught"][0], t_c1, hp + Vector((-3.6, -4.6, 0.4)), hp + Vector((-3.0, -3.9, 0.3)), hp + Vector((1.2, 1.0, -0.4)), lens=30)
    shot(sp["caught"][0], c0)

    def c1(S, t):                              # sprinkles raining from Mom's shaker onto the tongue
        kitchen(t)
        c = toby_train(t, 1.0, -26)
        dad_bowl(t)
        tip = tongue_tip(c)
        m = stand(mom, TK.x - 3.2, TK.y + 0.8, yaw_to(TK.x - 3.2, TK.y + 0.8, TK.x, TK.y), "happy", t, 4, 0.1)
        aim_arm(m, "R", tip + Vector((0.0, 0.0, 2.4)))
        sh = hand_c(m, "R", 2.0)
        place("shaker", sh + Vector((0, 0, 0.1)), (math.pi + 0.3 * math.sin(t * 30), 0, 0))
        ph = (t * 2.2) % 1.0
        place("sprinkles", sh.lerp(tip, 0.25 + 0.75 * ph) + Vector((0, 0, 1.35)), (0, 0, t * 3), scale=0.75)
        hp = c.head_pos()
        cam(S, t, t_c1, t_c2, hp + Vector((-1.6, -5.2, 0.4)), hp + Vector((-1.4, -4.6, 0.35)), hp + Vector((-0.9, 0, 0.2)), lens=30)
    shot(t_c1, c1)

    t_gone = W("caught", 5) + 0.12             # toast vanishes on 'toast'
    DT = Vector((KX + 1.6, -0.2, 0))

    def dad_toast(t, face=None, crust=False):
        c = stand(dad, DT.x, DT.y, -12, face or "happy", t, 2, 0.1)
        mouth = c.head_pos(fwd=0.9, up=-0.2)
        aim_arm(c, "R", mouth + Vector((0.75, -0.2, -0.45)))
        hp = hand_c(c, "R", 2.05)
        place("crust" if crust else "toast", hp + Vector((0, -0.1, 0.25)), (0, 0, math.radians(-10)))
        return c

    def c2(S, t):                              # Dad lifts his toast – gone – Toby next to him chewing, deadpan
        kitchen(t)
        gone = t >= t_gone
        c = dad_toast(t, "happy" if not gone else "curious", crust=gone)
        tb = stand(toby, DT.x - 4.6, DT.y - 0.4, 10, "neutral", t, 3, 0.05, head=(-6, 4, 0))
        if gone: tb.face("puff" if int(t * 7) % 2 else "neutral")
        cam(S, t, t_c2, sp["caught"][1], (DT.x - 2.3, DT.y - 10.0, 5.2), (DT.x - 2.3, DT.y - 8.8, 5.0), (DT.x - 2.3, DT.y, 4.0), lens=28)
    shot(t_c2, c2)

    # ================= DONE: CU Dad holding the crust, shocked, looking at Toby; the Dancer outside the window
    def done(S, t):
        kitchen(t)
        c = dad_toast(t, "shocked", crust=True)
        c.pose(armR=(0, 0), head=(-22, 4, 0)); aim_arm(c, "R", c.head_pos(fwd=1.3, up=-1.6) + Vector((1.2, 0, 0)))
        place("crust", hand_c(c, "R", 2.05) + Vector((0, -0.1, 0.25)), (0, 0, math.radians(-10)))
        c.face("shocked")
        stand(toby, DT.x - 4.6, DT.y - 0.4, 10, "puff" if int(t * 7) % 2 else "neutral", t, 3, 0.05)
        hp = c.head_pos()
        cam(S, t, sp["done"][0], sp["done"][1], hp + Vector((-2.0, -4.8, 0.3)), hp + Vector((-1.7, -4.0, 0.2)), hp + Vector((0.5, 0, -0.5)), lens=30)
    shot(sp["done"][0], done)

    # ================= RAIN: DAY 1 -> DAY 2 (puddle grows) -> all of December (calendar)
    t_r2 = W("rain", 3) - 0.05                 # Tuesday
    t_r3 = W("rain", 4) - 0.05                 # All

    def rain1(S, t):
        lawn_day(t, puddle=(1.6, 0.6, 1.3))
        c = tobyup(t, TP.x, TP.y, 0, 1.0, -24)
        counter("DAY 1")
        hp = c.head_pos()
        cam(S, t, sp["rain"][0], t_r2, hp + Vector((-2.0, -8.2, -0.6)), hp + Vector((-1.7, -7.2, -0.6)), hp + Vector((0.3, 0, -1.2)), lens=28)
    shot(sp["rain"][0], rain1)

    def rain2(S, t):
        lawn_day(t, puddle=(1.2, -0.6, 2.8))
        c = tobyup(t, TP.x, TP.y, 0, 1.0, -24, seed=4)
        counter("DAY 2")
        hp = c.head_pos()
        cam(S, t, t_r2, t_r3, hp + Vector((3.4, -8.0, 0.8)), hp + Vector((3.0, -7.2, 0.6)), hp + Vector((-0.2, 0, -1.6)), lens=28)
    shot(t_r2, rain2)

    def rain3(S, t):                           # the kitchen calendar: every December day crossed out, rain on the window
        kitchen(t)
        P = D["cal"]
        cam(S, t, t_r3, sp["rain"][1], P + Vector((-2.6, -6.0, 0.0)), P + Vector((-1.8, -4.4, 0.0)), P + Vector((-0.6, 0, -0.3)), lens=30)
    shot(t_r3, rain3)

    # ================= REFRAIN 2: one raindrop per BLEH, the DAY counter jumps 5 / 9 / 14 / 19 / 22
    r2 = cuts(2)

    def r2_cut(i, label, setup, camf, lens=30, roll=0.0):
        a, b, tl = r2[i]

        def f(S, t):
            c = setup(t, a)
            counter(label)
            tip = tongue_tip(c)
            drop("drop", t, tl, tip, 0.22, 1.4, 0.0, after=0.08)
            splash(t, tl + 0.02, tip, 0.25, 0.7)
            sparkle(S, t, tl, tip + Vector((0, -0.1, 0.2)), 0.25, 0.8)
            hp = c.head_pos()
            C(S, hp + Vector(camf[0]), hp + Vector(camf[1]), lens, roll, 0.0, t)
        shot(a, f)

    def s_lawn(t, a):
        lawn_day(t, puddle=(1.2, -0.6, 3.4))
        return tobyup(t, TP.x, TP.y, 4, snap(t, a + 0.02), -26)

    def s_bus(t, a):
        lawn_day(t, dancer=(-17.5, -6.8))
        u = D["ump"]; stand(u, -29.6, -7.2, -15, "neutral", t, 6, 0.1)
        hold_umb(u, "umb2", "R", 50)
        return tobyup(t, -24.4, -8.8, -8, snap(t, a + 0.02), -26, seed=5)

    def s_yard(t, a):
        kitchen(t, dancer=True)
        D["room"] = None; D["set"] = "YARD"
        for b_ in D["boots"]: show(b_, True)
        return tobyup(t, KX - 2.0, 15.0, 10, snap(t, a + 0.02), -26, seed=6)

    def s_porch(t, a):
        lawn_day(t, dancer=(11.5, -2.0))
        c = toby; c.sit(-3.0, 6.75, 0, seat=PORCH_Z - 0.125, head=(0, -24, 0), armL=(30, 8), armR=(30, 8), legL=72, legR=72)
        tongue(c, True, snap(t, a + 0.02))
        return c

    def s_soaked(t, a):
        lawn_day(t, puddle=(1.2, -0.6, 4.2))
        c = tobyup(t, TP.x, TP.y, -3, snap(t, a + 0.02), -26, seed=7)
        drips(t, c)
        return c

    r2_cut(0, "DAY 5", s_lawn, ((1.8, -3.4, -0.9), (0, 0, 0.1)), 28, -3)
    r2_cut(1, "DAY 9", s_bus, ((-2.6, -4.8, -0.2), (-0.8, 0, -0.6)), 26, 2)
    r2_cut(2, "DAY 14", s_yard, ((2.2, -4.4, -1.4), (0, 0, -0.5)), 26, -2)
    r2_cut(3, "DAY 19", s_porch, ((-1.9, -3.9, -0.4), (0.2, 0, -0.3)), 28, 3)
    r2_cut(4, "DAY 22", s_soaked, ((0.6, -2.8, -0.4), (0, 0, 0.0)), 32, 0)

    # ================= CAUGHT ALL: soaked Toby with a towel at the window, the sister walks past dry with her umbrella
    t_ca1 = W("caughtall", 5) - 0.06           # Still

    def ca0(S, t):
        kitchen(t)
        c = stand(toby, KX - 2.4, -1.4, 6, "neutral", t, 2, 0.05, head=(0, 0, 0))
        show(D["towel"], True)
        drips(t, c)
        u = clamp((t - sp["caughtall"][0]) / (t_ca1 - sp["caughtall"][0]))
        sx = lerp(KX + 3.6, KX - 0.2, u)
        s = sis; s.at(sx, 5.5, -75); s.walk(t * 1.6, 0.6); s.face("smug")
        s.shR.rotation_euler = (math.radians(-58), math.radians(-8), 0)
        place("umb", hand_c(s, "R", 1.75) - Vector((0, 0, 0.15)), (0, 0, 0), scale=0.84)
        counter("DAY 22")
        hp = c.head_pos()
        cam(S, t, sp["caughtall"][0], t_ca1, (KX - 0.6, -10.8, 5.4), (KX - 0.7, -9.9, 5.2), (KX - 0.7, 0.0, 3.6), lens=27)
    shot(sp["caughtall"][0], ca0)

    def ca1(S, t):                             # wide: grey rain, a puddle the size of the lawn
        lawn_day(t, dancer=(11.0, -4.0), puddle=(0.0, 0.5, 8.5))
        stand(toby, TW[0], FY + 2.3, 0, "neutral", t, 2, 0.05, z=FLOOR2)
        show(D["towel"], True)
        counter("DAY 22")
        cam(S, t, t_ca1, sp["caughtall"][1], (2.0, -26.0, 9.0), (2.0, -24.5, 8.6), (0.0, 2.0, 4.6), lens=24)
    shot(t_ca1, ca1)

    # ================= DAY 23: Toby's window, white flakes drift past, eyes go big, he sprints off
    t_d1 = W("day", 3) - 0.08                  # White

    def tob_window(t, face="sleepy", run=None):
        c = toby
        if run is not None and t > run:
            u = clamp((t - run) / 0.4)
            c.at(TW[0] + 2.4 * ein(u), FY + 2.3 + 0.8 * u, 70 * ease(u), z=FLOOR2); c.walk(t * 2.6, 1.0, lean=10)
            c.face("shocked")
        else:
            c.at(TW[0], FY + 2.3, 0, z=FLOOR2); c.idle(t, 3, 0.1, armL=(14, 0), armR=(14, 0)); c.face(face)
        return c

    def paper_fall(t, t0, xs=(-6.6, -4.1, -5.4, -3.2, -7.0, -4.8), y=FY - 1.0):
        for i, x0 in enumerate(xs):
            u = (t - t0 - i * 0.22) / 2.4
            if u < 0 or u > 1: continue
            k = f"pf{i}"
            P = Vector((x0 + 0.7 * math.sin(u * 7 + i), y - 0.3 * (i % 2), 13.5 - 8.0 * u))
            place(k, P, (0.4 * math.sin(u * 9 + i), 0, u * 3 + i), scale=1.0)

    def day0(S, t):
        lawn_day(t, "dry", dancer=None, rain=0.0)
        c = tob_window(t, "sleepy")
        counter("DAY 23", True)
        hp = c.head_pos()
        cam(S, t, sp["day"][0], t_d1, hp + Vector((0.6, -8.6, -0.4)), hp + Vector((0.5, -7.4, -0.4)), hp + Vector((0, 0, -0.8)), lens=30)
    shot(sp["day"][0], day0)

    def day1(S, t):
        lawn_day(t, "dry", dancer=None, rain=0.0)
        c = tob_window(t, "shocked", run=sp["day"][1] - 0.45)
        paper_fall(t, t_d1 - 1.0)
        counter("DAY 23", True)
        hp = Vector((TW[0], FY + 2.3, FLOOR2 + 4.66))
        cam(S, t, t_d1, sp["day"][1], hp + Vector((0.4, -7.2, -0.5)), hp + Vector((0.3, -6.4, -0.5)), hp + Vector((0, 0, -0.7)), lens=30)
    shot(t_d1, day1)

    # ================= REFRAIN 3: catching white 'flakes' on the wet lawn; the 5th, low angle, is clearly PAPER
    r3 = cuts(3)
    TP3 = Vector((3.2, 1.0, 0))

    def lawn_paper(white=True, soggy=False):
        for w, s in D["pf_lawn"]:
            w.hide_render = not white; s.hide_render = not soggy

    def r3_cut(i, camf, lens=30, roll=0.0, look=-28, last=False):
        a, b, tl = r3[i]

        def f(S, t):
            lawn_day(t, "dry", dancer=(11.5, -2.0), rain=0.0)
            lawn_paper(True)
            c = tobyup(t, TP3.x, TP3.y, -4, snap(t, a + 0.02), look, seed=8 + i)
            tip = tongue_tip(c)
            k = f"pf{i}"
            drop(k, t, tl, tip + Vector((0, -0.04, 0.06)), 0.3, 1.3, 0.25, 1.0, 0.6, spin=1.5, scale=0.8, rot0=(math.radians(-60), 0, 1.2 + 0.3 * i))
            if last: sparkle(S, t, tl, tip + Vector((0.35, -0.2, -0.15)), 0.3, 0.45)
            else: sparkle(S, t, tl, tip + Vector((0, -0.1, 0.25)), 0.25, 0.7)
            hp = c.head_pos()
            C(S, hp + Vector(camf[0]), hp + Vector(camf[1]), lens, roll, 0.0, t)
        shot(a, f)

    r3_cut(0, ((-1.4, -3.6, -0.3), (0, 0, 0.0)), 30, 3)
    r3_cut(1, ((2.0, -3.2, -0.6), (0, 0, 0.0)), 30, -3)
    r3_cut(2, ((-0.2, -3.0, -1.4), (0, 0, 0.1)), 28, 0)
    r3_cut(3, ((-2.4, -2.8, 0.3), (0, 0, -0.1)), 30, 4)
    r3_cut(4, ((0.5, -3.4, -0.5), (0.1, 0, 0.15)), 30, 0, last=True)    # low angle: paper on the tongue, her window above

    # ================= PAPER: ECU the paper flake on his tongue -> tilt up the house to the sister at her window
    t_p1 = W("paper", 1) - 0.08                # My

    def sis_window(t, toss=True):
        s = sis; s.at(SW[0], FY + 1.9, 0, z=FLOOR2); s.idle(t, 4, 0.15, armL=(50, -6), armR=(60, -8)); s.face("laugh")
        if toss:
            ph = (t * 1.6) % 1.0
            s.shR.rotation_euler = (math.radians(-(50 + 35 * math.sin(ph * math.pi))), math.radians(-8), 0)
        place("scissors", hand_c(s, "L", 1.8) + Vector((0, -0.2, 0.2)), (math.radians(80), 0, 0.3), scale=0.9)
        place("pstack", hand_c(s, "R", 1.8) + Vector((0, -0.15, 0.1)), (0, 0, 0), scale=0.8)
        return s

    def p0(S, t):
        lawn_day(t, "dry", dancer=None, rain=0.0)
        lawn_paper(True)
        c = tobyup(t, TP3.x, TP3.y, -4, 1.0, -10, seed=9)
        tip = tongue_tip(c)
        place("pf4", tip + Vector((0, -0.04, 0.06)), (math.radians(-60), 0, 1.2), scale=0.8)
        hp = c.head_pos()
        cam(S, t, sp["paper"][0], t_p1, tip + Vector((0.5, -2.6, 0.2)), tip + Vector((0.4, -2.1, 0.15)), tip + Vector((0, 0, 0.15)), lens=34)
    shot(sp["paper"][0], p0)

    def p1(S, t):
        lawn_day(t, "dry", dancer=None, rain=0.0)
        lawn_paper(True)
        c = tobyup(t, TP3.x, TP3.y, -4, 1.0, -30, seed=9)
        place("pf4", tongue_tip(c) + Vector((0, -0.04, 0.06)), (math.radians(-60), 0, 1.2), scale=0.8)
        sis_window(t)
        paper_fall(t, t_p1 - 0.6, xs=(3.6, 5.8, 4.4, 6.6, 2.8, 5.0))
        u = clamp((t - t_p1) / 0.9); u = ease(u)
        hp = c.head_pos()
        sw = Vector((SW[0], FY + 1.9, FLOOR2 + 4.0))
        g = hp.lerp(sw, u); p = Vector((TP3.x + 0.6, TP3.y - 9.0, lerp(hp.z + 0.5, 6.5, u)))
        C(S, p, g, lerp(30, 34, u), 0, 0.0, t)
    shot(t_p1, p1)

    # ================= COUNT: Mom's ruling (pointing, shaking her head), Dad laughing -> soggy paper, the rain is back
    t_k1 = W("count", 2) + 0.05                # after 'count'
    t_k2 = W("count", 3) - 0.06                # Still

    def mom_rule(t, point=True):
        m = stand(mom, -5.2, 8.0, yaw_to(-5.2, 8.0, TP3.x, TP3.y), "smug", t, 4, 0.05, z=PORCH_Z)
        shake = 18 * math.sin(t * 13)
        if point:
            m.pose(armR=(0, 0), armL=(0, 0), head=(shake, 4, 0)); aim_arm(m, "R", Vector((TP3.x, TP3.y, 4.6)))
            m.shL.rotation_euler = (math.radians(-10), math.radians(6), 0)
        else:
            m.pose(armL=(72, -42), armR=(66, -42), head=(shake, 4, 0))
        m.face("smug")
        return m

    def k0(S, t):
        lawn_day(t, "dry", dancer=None, rain=0.0)
        m = mom_rule(t, True)
        hp = m.head_pos()
        cam(S, t, sp["count"][0], t_k1, hp + Vector((2.6, -5.0, -0.2)), hp + Vector((2.2, -4.2, -0.2)), hp + Vector((0.6, 0, -0.6)), lens=30)
    shot(sp["count"][0], k0)

    def k1(S, t):
        lawn_day(t, "dry", dancer=None, rain=0.0)
        m = mom_rule(t, False)
        d = stand(dad, 0.0, 7.9, -15, "laugh", t, 2, 0.1, z=PORCH_Z)
        d.pose(armL=(20, 10), armR=(70, -30), head=(0, -8 + 6 * math.sin(t * 14), 0), lean=-6 + 4 * math.sin(t * 14)); d.face("laugh")
        cam(S, t, t_k1, t_k2, (-2.4, -4.6, 5.6), (-2.6, -3.6, 5.4), (-2.6, 8.4, 3.6), lens=28)
    shot(t_k1, k1)

    def k2(S, t):
        u = clamp((t - t_k2) / 0.35)
        lawn_day(t, "rain", dancer=(11.5, -2.0), rain=u)
        lawn_paper(False, True)
        c = tobyup(t, TP3.x, TP3.y, -4, 1.0, -26, seed=9)
        place("pf4", tongue_tip(c) + Vector((0, -0.04, 0.06)), (math.radians(-60), 0, 1.2), scale=(0.8, 0.8, 0.55))
        hp = c.head_pos()
        cam(S, t, t_k2, sp["count"][1], hp + Vector((-2.8, -9.4, 0.8)), hp + Vector((-2.4, -8.0, 0.4)), hp + Vector((0.2, 0, -1.5)), lens=28)
    shot(t_k2, k2)

    # ================= NIGHT (hard cut grey -> blue-white snowy night), the family runs out in pyjamas
    t_run = W("night", 3) + 0.12               # after 'snow.': the door flies open (v1.2: "Everybody ran out." is picture only)

    def n0(S, t):
        lawn_night(t, 0.5, 1.0)
        runout(t, t_run)
        cam(S, t, sp["night"][0], sp["night"][1], (1.0, -11.2, 2.4), (0.9, -10.2, 2.4), (0.9, 6.0, 7.2), lens=24)
    shot(sp["night"][0], n0)

    POS = {"dadn": (-6.6, 2.2), "toby": (-2.2, 0.4), "momn": (2.2, 2.2), "sisn": (6.0, 0.8)}
    RUN = {"toby": ((-3.0, 7.4), POS["toby"]), "dadn": ((-3.6, 7.4), POS["dadn"]), "momn": ((-2.4, 7.4), POS["momn"]), "sisn": ((-2.6, 7.4), POS["sisn"])}
    ORDER = (("sisn", 0.0), ("toby", 0.26), ("dadn", 0.52), ("momn", 0.78))

    def runout(t, t0):
        D["fdoor_piv"].rotation_euler = (0, 0, math.radians(100 * eout((t - t0) / 0.25))) if t >= t0 else (0, 0, 0)
        for name, dl in ORDER:
            c = D[name]
            a, b = RUN[name]
            u = (t - t0 - 0.1 - dl) / 0.7
            if u < 0:
                c.at(1000, 1000, 0); continue
            u = clamp(u)
            x = lerp(a[0], b[0], ease(u)); y = lerp(a[1], b[1], u)
            z = PORCH_Z if y > 6.0 else (0.3 if y > 5.0 else 0.0)
            c.at(x, y, yaw_to(a[0], a[1], b[0], b[1]) if u < 0.95 else 0, z=z)
            if u < 1: c.walk(t * 2.4 + dl, 1.0, lean=10)
            else: c.idle(t, 1, 0.1)
            c.face("grin" if name != "toby" else "determined")


    # night line-up (all facing the camera, tongues out at the sky). Toby in the middle, Dad + Mom a step behind.

    def lineup(t, skip=(), toby_ext=1.0, others_ext=1.0, look=-26, faces=None, lean=None, toby_x=None, net="up"):
        faces = faces or {}
        for name, (x, y) in POS.items():
            if name in skip: continue
            c = D[name]
            if name == "toby":
                xx = x if toby_x is None else toby_x
                tobyup(t, xx, y, 0, toby_ext, look, seed=11, tilt=(0, (lean or {}).get("toby", 0)))
                if faces.get("toby"): c.face(faces["toby"])
                continue
            seed = {"dadn": 1, "momn": 2, "sisn": 3}[name]
            c.at(x, y, 0, tilt=(0, (lean or {}).get(name, 0)))
            c.idle(t, seed, 0.15, armL=(8, 16), armR=(8, 16), head=(0, look, 0))
            if others_ext > 0: tongue(c, True, others_ext)
            if faces.get(name): c.face(faces[name])
        if "sisn" not in skip and net is not None:
            hold_net(t, net)

    def hold_net(t, mode="up"):
        s = sisn
        if mode == "up":
            s.shR.rotation_euler = (math.radians(-150), math.radians(-12), 0)
            h = hand_c(s, "R", 1.75)
            place("net", h + Vector((0, 0, -0.2)), (math.radians(-6), math.radians(-10), 0), scale=0.9)
            D["hoop"].rotation_euler = (math.radians(-80), 0, 0)
        elif mode == "droop":
            s.shR.rotation_euler = (math.radians(-40), math.radians(-8), 0)
            h = hand_c(s, "R", 1.75)
            place("net", h + Vector((0, 0, -0.2)), (math.radians(-55), math.radians(-6), 0), scale=0.9)
            D["hoop"].rotation_euler = (math.radians(40), 0, 0)
        elif isinstance(mode, float):          # dropping into the snow (0..1)
            u = mode
            s.shR.rotation_euler = (math.radians(-30), math.radians(-8), 0)
            h = hand_c(s, "R", 1.75)
            place("net", h + Vector((0.3 * u, -0.6 * u, -0.2 - 2.0 * ein(u))), (math.radians(-55 - 30 * u), math.radians(-6), 0), scale=0.9)
            D["hoop"].rotation_euler = (math.radians(40 + 40 * u), 0, 0)

    # ================= NET: Dad -> Mom -> the sister with a net -> all four
    t_nm = W("net", 1) - 0.06
    t_ns = W("net", 2) - 0.06
    t_na = W("net", 5) - 0.08                  # 'a net'

    def nt(name, t0, t1, d0, d1, g=(0, 0, -0.3), lens=32):
        def f(S, t):
            lawn_night(t, 0.35, 0.9)
            lineup(t, net="up" if t >= t_ns - 0.1 else None)
            c = D[name]
            if name == "sisn": c.face("smug"); show(D["tongues"]["sisn"], False)
            hp = c.head_pos()
            cam(S, t, t0, t1, hp + Vector(d0), hp + Vector(d1), hp + Vector(g), lens=lens)
        shot(t0, f)

    nt("dadn", sp["net"][0], t_nm, (1.2, -4.6, -0.3), (1.0, -3.9, -0.3))
    nt("momn", t_nm, t_ns, (-1.2, -4.6, -0.3), (-1.0, -3.9, -0.3))
    nt("sisn", t_ns, t_na, (-1.4, -5.0, 0.4), (-1.2, -4.2, 0.3), g=(0.4, 0, 0.6), lens=30)

    def net_all(S, t):
        lawn_night(t, 0.35, 0.9)
        lineup(t)
        sisn.face("smug"); show(D["tongues"]["sisn"], False)
        cam(S, t, t_na, sp["net"][1], (-0.2, -17.0, 5.6), (-0.2, -15.8, 5.5), (-0.2, 1.0, 4.4), lens=24)
    shot(t_na, net_all)

    # ================= REFRAIN 4: five tongue snaps, five misses (Dad's nose / Mom's beanie / Dancer's glasses / forehead / NET)
    r4 = cuts(4)

    def r4_cut(i, who, target, camf, lens=30, roll=0.0):
        a, b, tl = r4[i]

        def f(S, t):
            lawn_night(t, 0.35, 0.9, dancer=(0.8, -4.2) if who == "dancer" else (6.0, 6.2))
            lineup(t, toby_ext=snap(t, a + 0.02), others_ext=1.0, net="up")
            c = D[who] if who != "dancer" else D["dj"].c
            P = target(c)
            drop("mini", t, tl, P, 0.24, 1.4, 0.2, 1.0, 0.5, spin=2.0)
            if D["mini"].hide_render is False: face_cam_y(D["mini"], S, D["mini"].location, t * 2)
            sparkle(S, t, tl, P + Vector((0, -0.15, 0.1)), 0.3, 0.8)
            if who == "sisn" and t >= tl:
                s = sisn; s.at(POS["sisn"][0], POS["sisn"][1], 0, z=0.5 * math.sin(math.pi * clamp((t - tl) / 0.3)))
                s.face("laugh")
                hold_net(t, "up")
            anchor = toby.head_pos().lerp(c.head_pos(), camf[2]) if who != "sisn" else c.head_pos() + Vector((0, 0, 1.2))
            C(S, anchor + Vector(camf[0]), anchor + Vector(camf[1]), lens, roll, 0.0, t)
        shot(a, f)

    r4_cut(0, "dadn", lambda c: c.head_pos(fwd=0.72, up=-0.12), ((0.0, -8.4, 0.7), (0, 0, -0.1), 0.5), 26, -3)
    r4_cut(1, "momn", lambda c: c.head_pos(fwd=0.45, up=1.15), ((0.6, -8.0, 1.3), (0, 0, 0.5), 0.6), 26, 3)
    r4_cut(2, "dancer", lambda c: c.head_pos(fwd=0.72, up=0.1), ((1.6, -3.4, 0.0), (0, 0, -0.1), 1.0), 30, -2)
    r4_cut(3, "toby", lambda c: c.head_pos(fwd=0.7, up=0.45), ((0.4, -3.0, -0.4), (0, 0, 0.1), 1.0), 32, 0)
    r4_cut(4, "sisn", lambda c: D["net"].matrix_basis @ Vector((0, 0, 3.2 + 0.5)), ((-1.0, -7.0, -0.9), (0, 0, -2.2), 0.0), 24, 2)

    # ================= NETS: Toby's slow head turn -> Mom nods, the net droops, the sister sad; the snow stops
    t_ns1 = W("nets", 2) - 0.05                # count

    def nets0(S, t):
        lawn_night(t, 0.0)
        u = clamp((t - sp["nets"][0] - 0.1) / 0.5)
        lineup(t, toby_ext=0.0)
        c = toby; c.pose(head=(26 * ease(u), -4, 0)); tongue(c, False); c.face("sideeye")
        hp = c.head_pos()
        cam(S, t, sp["nets"][0], t_ns1, hp + Vector((0.3, -3.8, 0.0)), hp + Vector((0.25, -3.3, 0.0)), hp + Vector((0.2, 0, -0.2)), lens=32)
    shot(sp["nets"][0], nets0)

    def nets1(S, t):
        lawn_night(t, 0.0)
        lineup(t, net="droop", others_ext=0.0, toby_ext=0.0)
        tongue(toby, False); toby.face("sideeye")
        momn.pose(head=(14, nod(t, t_ns1 + 0.05, 16, 0.5), 0)); momn.face("smug")
        sisn.face("sad"); sisn.pose(head=(0, 14, 0), armL=(6, 6), armR=(40, -8)); hold_net(t, "droop")
        cam(S, t, t_ns1, sp["nets"][1], (4.2, -9.2, 4.6), (4.0, -8.4, 4.4), (4.0, 1.0, 3.6), lens=30)
    shot(t_ns1, nets1)

    # ================= FLAKE: one big six-pointed flake drifts down under the porch light, wobbling like the popcorn
    t_f0 = sp["flake"][0]
    t_land = cuts(5)[0][2]
    t_r5a = max(W("flake", -1) + 0.32, t_land - 0.6)   # money shot starts right after "left."
    t_step = W("flake", 7) - 0.02             # stepped
    TL = (-3.9, 0.4)                           # Toby's spot after the step left (screen left)

    def toby_x(t):
        return lerp(POS["toby"][0], TL[0], ease(clamp((t - t_step) / 0.45)))

    def hero_pos(t):
        """The hero flake: high under the porch light at t_f0 -> Toby's tongue at t_land; wobbles side to side."""
        u = clamp((t - (t_f0 - 0.2)) / (t_land - (t_f0 - 0.2)))
        x = toby_x(t_land)
        wob = 1.15 * math.sin(u * 5.0 * 2 * math.pi) * (1 - u) ** 0.8
        start = Vector((-1.0, 2.2, 14.0))
        end = Vector((x, 0.4 - 0.9, 4.5))
        P = start.lerp(end, u)
        P.z = lerp(start.z, end.z, u ** 1.7)
        return P + Vector((wob, 0, 0)), wob

    def hero_at(S, t, scale=1.0, land=None):
        P, wob = hero_pos(t)
        if land is not None and t >= t_land:
            P = land
        o = place("hero", P, scale=scale)
        face_cam_y(o, S, P, spin=0.35 * wob)
        return P

    LEANS = {"dadn": 7, "momn": 7, "sisn": 7}

    def lean_amt(t):
        k = clamp((t - (W("flake", 3) - 0.1)) / 0.6)
        return {n: v * ease(k) for n, v in LEANS.items()}

    def f0(S, t):                              # low angle up: the flake against the blue sky, everyone's tongues below
        lawn_night(t, 0.0)
        lineup(t, look=-34)
        P = hero_at(S, t, scale=1.5)
        cam(S, t, t_f0, W("flake", 3) - 0.08, (0.2, -9.0, 2.0), (0.1, -8.0, 2.1), P.lerp(Vector((-0.5, 1.0, 5.0)), 0.45), lens=24)
    shot(t_f0, f0)

    t_f1 = W("flake", 3) - 0.08                # It wobbled
    t_fb = W("flake", 6) - 0.1                 # popcorn (flashback insert)
    t_f3 = t_fb + 0.42

    def f1(S, t):                              # CU the flake wobbling side to side
        lawn_night(t, 0.0)
        lineup(t, look=-34, lean=lean_amt(t))
        P = hero_at(S, t)
        C(S, P + Vector((0.2, -5.0, -1.0)), P + Vector((0, 0, -0.4)), 34, 0, 0.0, t)
    shot(t_f1, f1)

    def fb(S, t):                              # 0.4 s flashback: the popcorn wobbling down in the kitchen
        kitchen(t)
        tl = t_fb + 0.9
        c = toby_train(t, 1.0, -30, 5 * math.sin(t * 8))
        dad_bowl(t)
        tip = tongue_tip(c)
        drop("pop0", t, tl, tip, 1.3, 3.4, 0.85, 1.6, 0.0)
        hp = c.head_pos()
        C(S, hp + Vector((-0.9, -4.2, -1.6)), hp + Vector((0.1, 0, 0.55)), 26, 4, 0.0, t)
    shot(t_fb, fb)

    def f3(S, t):                              # back on the flake: the family leans right
        lawn_night(t, 0.0)
        lineup(t, look=-34, lean=lean_amt(t))
        P = hero_at(S, t, scale=1.4)
        cam(S, t, t_f3, t_step - 0.05, (0.6, -12.0, 5.6), (0.4, -11.0, 5.6), P.lerp(Vector((0, 1, 4)), 0.6), lens=24)
    shot(t_f3, f3)

    def f4(S, t):                              # wide from above: everyone leans right; Toby takes ONE calm step left
        lawn_night(t, 0.0, dancer=(11.0, -3.4))
        lineup(t, look=-34, lean=lean_amt(t), toby_x=toby_x(t))
        hero_at(S, t)
        if t_step <= t < t_step + 0.45:
            toby.walk((t - t_step) / 0.9, 0.5, lean=2)
            tongue(toby, True, 1.0)
        cam(S, t, t_step - 0.05, t_r5a, (-0.6, -10.8, 6.8), (-0.8, -10.0, 6.6), (-0.8, 1.2, 5.6), lens=24)
    shot(t_step - 0.05, f4)

    # ================= REFRAIN 5: THE WIN – the big flake lands (slow), then the sky opens: four more, family gets nothing
    r5 = cuts(5)

    def r5_0(S, t):                            # THE MONEY SHOT: slow ECU, the six-pointed flake settles ON the tongue tip, tiny tink
        lawn_night(t, 0.0)
        lineup(t, look=-22, lean=lean_amt(t), toby_x=TL[0], toby_ext=1.35)
        c = toby
        tip = tongue_tip(c)
        u = clamp((t - t_r5a) / max(0.1, t_land - t_r5a))
        P = (tip + Vector((0.95, -0.3, 0.3))).lerp(tip + Vector((0.02, -0.06, 0.04)), eout(u))
        P += Vector((0.12 * math.sin(u * 2 * math.pi) * (1 - u), 0, 0))
        o = place("hero", P, scale=0.3); face_cam_y(o, S, P, 0.3 * (1 - u))
        sparkle(S, t, t_land, tip + Vector((0.3, -0.2, 0.0)), 0.35, 0.28)
        cam(S, t, t_r5a, r5[0][1], tip + Vector((0.5, -2.7, -0.2)), tip + Vector((0.4, -2.3, -0.2)), tip + Vector((0.0, 0, -0.55)), lens=34)
    shot(t_r5a, r5_0)

    def r5_cut(i, kind, camf, lens=30, roll=0.0):
        a, b, tl = r5[i]

        def f(S, t):
            lawn_night(t, 1.0, 1.8, dancer=(-8.0, -4.6))
            lineup(t, look=-30, toby_x=TL[0], faces={"dadn": "tongue", "momn": "tongue", "sisn": "tongue"})
            c = toby
            tongue(c, True, snap(t, a + 0.02))
            tip = tongue_tip(c)
            drop("mini", t, tl, tip + Vector((0, -0.08, -0.02)), 0.2, 0.7, 0.1, 1.0, 0.4, spin=2.0, scale=0.9)
            if not D["mini"].hide_render: face_cam_y(D["mini"], S, D["mini"].location, t)
            sparkle(S, t, tl, tip + Vector((0.25, -0.15, -0.05)), 0.3, 0.45)
            if kind == "family":
                for n in ("dadn", "momn"): D[n].face("shocked"); show(D["tongues"][n], False)
            if kind == "family":
                C(S, Vector((-0.4, -13.6, 2.8)), Vector((-0.3, 1.5, 5.2)), 24, roll, 0.0, t)
            else:
                anchor = c.head_pos().lerp(momn.head_pos(), camf[2])
                C(S, anchor + Vector(camf[0]), anchor + Vector(camf[1]), lens, roll, 0.0, t)
        shot(a, f)

    r5_cut(1, "family", ((0.0, -8.8, 0.4), (0, 0, -0.5), 0.5), 28, -2)
    r5_cut(2, "toby", ((1.4, -2.9, -0.5), (0, 0, 0.0), 0.0), 32, 3)
    r5_cut(3, "wide", ((-1.0, -12.0, -1.8), (0, 1, 0.5), 0.5), 24, 0)
    r5_cut(4, "toby", ((-1.5, -2.6, -1.2), (0, 0, 0.2), 0.0), 30, -3)

    # ================= PICK: CU Toby, snow on his beanie, pause -> whip to the family groaning, the net drops
    t_pk1 = W("pick", 3) - 0.06                # cereal

    def pk0(S, t):
        lawn_night(t, 1.0, 1.6, dancer=(-8.0, -4.6))
        lineup(t, look=0, toby_x=TL[0], others_ext=0.0, net="up")
        c = toby; tongue(c, False); c.face("neutral"); c.pose(head=(0, 0, 0))
        show(D["snowcap"], True)
        hp = c.head_pos()
        cam(S, t, sp["pick"][0], t_pk1, hp + Vector((0.4, -4.4, 0.2)), hp + Vector((0.3, -3.5, 0.1)), hp + Vector((0, 0, -0.1)), lens=32)
    shot(sp["pick"][0], pk0)

    def pk1(S, t):
        lawn_night(t, 1.0, 1.6, dancer=(-8.0, -4.6))
        u = clamp((t - t_pk1) / 0.4)
        lineup(t, look=0, toby_x=TL[0], others_ext=0.0, net=None)
        show(D["snowcap"], True)
        toby.face("neutral"); tongue(toby, False)
        for n, f_ in (("dadn", "sad"), ("momn", "worried"), ("sisn", "sad")):
            c = D[n]; c.face(f_)
            c.pose(armL=(4, 2), armR=(4 if n != "sisn" else 30, 2), head=(0, 16, 0), lean=10 * ease(u), bob=-0.15 * ease(u))
        hold_net(t, float(ein(u)))
        w = 1 - eout(clamp((t - t_pk1) / 0.18))
        cam(S, t, t_pk1, sp["pick"][1], (-0.5 - 6.0 * w, -13.0, 2.8), (-0.5, -12.4, 2.8), (-0.5 - 7.0 * w, 2.0, 5.2), lens=19)
    shot(t_pk1, pk1)

    # ================= LOOP / PAYOFF: the cereal breakfast, heavy snow outside, the sister's umbrella over her bowl
    t_l1 = W("loop", 4) - 0.06                 # For them
    t_tail = sp["loop"][1] - 1.5 + 0.35        # back to the wide for the word-less tail
    t_whip = S.total - 0.3

    def breakfast(t):
        kitchen(t, "payoff", dancer=False)
        dancer_at(t, KX + 2.4, 17.0, 0)
        for b in D["bowls"] + [D["cbox"]]: show(b, True)
        for ch in D["chairs"]: show(ch, True)
        top = D["ktop"]
        dadn.sit(KX - 2.3, 4.85, 0, seat=1.8, armL=(62, -12), armR=(62, -4), head=(0, 10, 0)); dadn.face("sad")
        momn.sit(KX + 2.3, 4.85, 0, seat=1.8, armL=(62, -4), armR=(62, -4), head=(0, 10, 0)); momn.face("sad")
        s = sisn; s.sit(KX - 5.9, 2.0, 75, seat=1.8, armL=(55, 4), armR=(40, -6), head=(0, 8, 0)); s.face("sad")
        s.shR.rotation_euler = (math.radians(-55), math.radians(15), 0)
        hh = hand_c(s, "R", 1.75)
        place("umb", hh - Vector((0, 0, 0.1)), (0, math.radians(8), 0), scale=0.8)
        c = toby; c.sit(KX + 5.8, 1.6, -45, seat=1.8, armL=(10, 0), head=(-8, 0, 0))
        ph = (t * 0.9) % 1.0
        k = math.sin(ph * math.pi)
        mouth = c.head_pos(fwd=0.8, up=-0.25)
        bowlp = D["bowls"][3].matrix_basis.translation + Vector((0, 0, 0.7))
        side = c._chain(c.root, c.hip).to_3x3() @ Vector((1, 0, 0))
        low = mouth + Vector((0, 0, -1.05)) + side * 0.55            # below the chin, to his right: never in front of his face
        aim_arm(c, "R", bowlp.lerp(low, k))
        hpos = hand_c(c, "R", 1.95)
        sp_ = place("spoon", hpos)
        d_ = (mouth - hpos) if k > 0.4 else (bowlp - hpos)
        sp_.rotation_mode = 'QUATERNION'; sp_.rotation_quaternion = d_.to_track_quat('Y', 'Z')
        sp_.scale = (1, max(0.3, min(1.0, d_.length / 1.05)), 1)
        if k > 0.55:
            tipq = hpos + d_.normalized() * min(1.0, d_.length)
            place("cpiece", tipq.lerp(mouth, (k - 0.55) / 0.45) + Vector((0.1 * math.sin(t * 20), 0, 0.05)), (t * 6, 0, t * 4))
        c.face("puff" if (int(t * 6) % 2 and k < 0.3) else "neutral")
        place("crown", c.head_pos(up=1.05), (0, 0, math.radians(-45)), scale=0.95)
        return c

    def l0(S, t):
        breakfast(t)
        cam(S, t, sp["loop"][0], t_l1, (KX + 0.2, -11.8, 6.6), (KX + 0.2, -10.8, 6.4), (KX + 0.2, 2.6, 5.4), lens=22)
    shot(sp["loop"][0], l0)

    def l1(S, t):                              # CU: the sister holds her yellow umbrella over her cereal, glum; snow outside
        breakfast(t)
        hp = sisn.head_pos()
        cam(S, t, t_l1, t_tail, hp + Vector((3.6, -5.2, 0.9)), hp + Vector((3.1, -4.4, 0.8)), hp + Vector((0.6, 0.4, -0.2)), lens=30)
    shot(t_l1, l1)

    def l2(S, t):                              # word-less tail: the payoff picture, slow push, Toby crunches, flakes fall
        breakfast(t)
        cam(S, t, t_tail, t_whip, (KX + 1.6, -6.4, 6.8), (KX + 2.2, -5.2, 6.5), (KX + 4.2, 2.4, 4.4), lens=27)
    shot(t_tail, l2)

    def whip(S, t):                            # loop whip into frame 0 (last 0.3 s only)
        u = clamp((t - t_whip) / 0.3)
        frame0(S, t, 0.0)
        k = 1.0 - eout(u)
        M = S.camera.matrix_basis
        p = M.translation.copy(); f = M.to_3x3() @ Vector((0, 0, -1))
        C(S, p + Vector((5.0 * k, 0.0, 1.0 * k)), p + f * 5 + Vector((8.0 * k, 0, 0)), 30, -25 * k, 0.0, t)
    shot(t_whip, whip)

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
    """Build with the per-operator view-layer refresh switched off (christmas-talent trick: much faster build)."""
    from bpy.ops import _BPyOpsSubModOp as _Op
    old = _Op.__dict__["_view_layer_update"]
    _Op._view_layer_update = staticmethod(lambda ctx: None)
    try:
        _build(S)
    finally:
        _Op._view_layer_update = old
        bpy.context.view_layer.update()
    D["ctrw"] = {s: max(0.5, tx.dimensions.x / max(1e-6, tx.scale[0])) for s, (tx, pl) in D["counter"].items()}


def _build(S):
    global D
    D = S.data
    D.update(lights={}, skym=None, mood="rain")
    sun, area = lighting("day")
    area.data.energy = 0.0
    D["sun"] = sun
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    world_sky()
    bpy.context.scene.camera.data.clip_start = 0.05
    D["T"] = times(S)
    build_lawn(); build_kitchen()
    build_cast(); build_props()
    D["rain"] = RainFX(); D["snow"] = SnowFX(flake=(0.09, 0.19))
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    bloom()
    D["shots"] = make_shots(S)
    D["ctrw"] = {}
    print(f"[first-flake] objects: {len(bpy.data.objects)}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}  shots: {len(D['shots'])}", flush=True)


def frame(S, t):
    reset(S, t)
    fn = D["shots"][0][1]
    for t0, f in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    apply_weather(S, t)
    apply_counter(S)
    apply_mood(t)
    apply_key()
