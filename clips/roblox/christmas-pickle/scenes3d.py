"""Christmas pickle (TOBY'S CRAZY WORLD, PICKLE) – 3D scenes (Agent 2, Animator). Shot list + statistics: ANIMATOR.md.

Camera direction (as #12 / backyard-rink): two places, revisited; long shots outside the refrains with slow camera
travel; player-camera look (wide lens 20-28 mm, a bit above head height); 2+ people in many shots; close-ups only for
pickle glints, Grandma and Toby's reactions.  Refrain PICKLE = ONE whip-zoom "search hit" per word, each landing on the
lime-green pickle with a white rim light and a star glint.  Recurring motif: the PICKLE'S-EYE VIEW – the camera sits
where the pickle hides (inside the tree, behind the books, in the fridge, in the cookie jar ...) and the searcher's face
looms in, so every hit shows the pickle AND a face.

World (studs, +z up):
  A  LIVING ROOM (origin): x -15..15, y -12..12, ceiling 14.5. The big decorated tree (5 stepped cone tiers, branch tufts,
     warm string lights, red/gold/blue/white baubles – NO green baubles except the four refrain-3 decoys) in the back
     right; Grandma's mustard armchair left of the tree; the navy couch along the left wall under the snowy window;
     bookshelf + floor lamp left; red rug; fireplace with stockings on the front wall; front door front-right; a red
     footstool by the tree (the "trophy cushion" for the extra present).
  B  KITCHEN (x ~ 300): checker floor, counter + snowy window on the back wall, fridge, cookie jar, island, table with
     the pendant lamp, doorway in the left wall.
The pickle ornament: bright LIME glossy plastic, bumpy, gold cap + hook, a little self-glow, a white rim light behind it
(relative to the camera) and a billboard star glint – it never sits green-on-green unlit.
No state carries over between frames: reset() puts everything back; every pose derives from t (--dry part starts pass).
No brands, no text, no labels (plain jar, plain cereal).
"""
from blox import *
from blox import _set
from cast import Toby, Townie, Sister
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion

D = {}
TREE = Vector((5.0, 5.0))
TIERS = [(5.0, 1.9), (4.3, 3.9), (3.6, 5.9), (2.8, 7.9), (1.9, 9.9)]     # (radius at the bottom edge, bottom z)
TH = 3.2                                                                  # tier height
LIV = (-15.0, 15.0, -12.0, 12.0); LH = 14.5
KX = 300.0
KIT = (KX - 12.0, KX + 12.0, -9.0, 9.0); KH = 12.0
ARM = Vector((-6.2, 6.8)); ARM_YAW = 40.0                                 # Grandma's armchair
ARM_SEAT = 1.6
COUCH = Vector((-11.6, 1.4)); COUCH_YAW = 90.0                            # couch along the left wall, facing +x
COUCH_SEAT = 1.7
STOOL = Vector((0.6, -1.2))                                               # red footstool (trophy cushion)
DOOR = Vector((9.5, -12.0))
ISL = Vector((KX + 1.0, 1.6))                                             # kitchen island
KTAB = Vector((KX - 5.5, -2.4))                                           # kitchen table
LIME = "#A8F23A"
PHI0 = -84.0                                                              # Toby's search spot on the tree (frame 0)
ROOMS = {"LIV": ((-14.4, 14.4), (-11.4, 11.4), (0.5, 14.0)), "KIT": ((KX - 11.4, KX + 11.4), (-8.4, 8.4), (0.5, 11.5))}


# =============================================================================== small helpers
def bx(x0, x1, y0, y1, z0, z1, m, bev=0.0, name="b"):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bev, name=name)


def bake(o):
    o.data.transform(o.matrix_basis); o.matrix_basis = Matrix.Identity(4); return o


def joinb(objs, name):
    return bake(join(objs, name))


def bead(r, loc, m, name="bead", sz=1.0):
    """Cheap low-poly sphere (icosphere, smooth)."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=loc)
    o = bpy.context.object; o.name = name
    if sz != 1.0: o.data.transform(Matrix.Diagonal((1, 1, sz, 1)))
    return _finish_s(o, m)


def _finish_s(o, m):
    o.data.materials.append(mat(m) if isinstance(m, str) else m)
    for p in o.data.polygons: p.use_smooth = True
    return o


def origin_to(o, v):
    """Move the object's origin to local point v (mesh shifted so v becomes 0)."""
    o.data.transform(Matrix.Translation(-Vector(v))); return o


def bloom():
    try:
        sc = bpy.context.scene
        ng = bpy.data.node_groups.new("bloom", "CompositorNodeTree")
        sc.compositing_node_group = ng
        N = ng.nodes; L = ng.links
        rl = N.new("CompositorNodeRLayers"); gl = N.new("CompositorNodeGlare"); out = N.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        gl.inputs["Type"].default_value = "Bloom"
        gl.inputs["Threshold"].default_value = 1.2
        gl.inputs["Strength"].default_value = 0.3
        gl.inputs["Size"].default_value = 0.5
        L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], out.inputs[0])
        sc.render.use_compositing = True
    except Exception as e:
        print("[christmas-pickle] no bloom:", e)


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy)); return l


def new_objs(fn):
    before = set(bpy.data.objects)
    fn()
    return [o for o in bpy.data.objects if o not in before]


def tile_mat(c1, c2, scale=0.26, name="tiles"):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); ck = N.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = (*srgb(c1), 1); ck.inputs["Color2"].default_value = (*srgb(c2), 1)
    L.new(tc.outputs["Object"], ck.inputs["Vector"]); L.new(ck.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.3
    _set(b, "Coat Weight", 0.3); _set(b, "Coat Roughness", 0.1)
    m.diffuse_color = (*srgb(c1), 1)
    return m


def stripe_mat(c1, c2, scale=3.0, name="stripes", rough=0.5):
    """Wallpaper stripes along x/y (wave texture bands)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = scale; wv.inputs["Distortion"].default_value = 0.0
    try: wv.wave_profile = 'SQUARE'
    except Exception: pass
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); L.new(wv.outputs["Fac"], cr.inputs["Fac"])
    cr.color_ramp.interpolation = 'CONSTANT'
    cr.color_ramp.elements[0].color = (*srgb(c1), 1); cr.color_ramp.elements[1].position = 0.5
    cr.color_ramp.elements[1].color = (*srgb(c2), 1)
    L.new(cr.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*srgb(c1), 1)
    return m


# =============================================================================== tree geometry
def R(z):
    """Silhouette radius of the tree at height z."""
    best = 0.0
    for r, b in TIERS:
        if b <= z <= b + TH: best = max(best, r * (b + TH - z) / TH)
    return best


def Rmax(z0, z1):
    return max(R(z0 + (z1 - z0) * k / 10.0) for k in range(11))


def pol(phi, rad, z=0.0):
    """Point around the tree: phi 0 = front (-y), +90 = right (+x)."""
    a = math.radians(phi)
    return Vector((TREE.x + math.sin(a) * rad, TREE.y - math.cos(a) * rad, z))


def outdir(phi):
    a = math.radians(phi); return Vector((math.sin(a), -math.cos(a), 0.0))


# pickle hiding spots: (phi, hook z) -> hook point just outside the silhouette of the hanging body
def hang(phi, zh, L=1.25, extra=0.38):
    """Hook point (ornament origin) so the hanging body (zh-1.6 .. zh-0.25) clears the tree silhouette."""
    return pol(phi, Rmax(zh - 1.6, zh - 0.25) + extra, zh)


OC = 0.94                                                                 # ornament origin -> body centre (down)


SPOTS = {}


# =============================================================================== camera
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


def whipzoom(S, t, t0, p, g, lens=24, k0=0.45, dur=0.11, roll=7.0, from_dir=(1, 0, 0)):
    """A search hit: the camera lands on g with a fast zoom-in (lens*k0 -> lens) + a small roll that settles."""
    u = eout(clamp((t - t0) / dur))
    p = Vector(p); g = Vector(g)
    off = Vector(from_dir) * (1 - u) * 0.6
    C(S, p + off, g + off * 1.6, lens * lerp(k0, 1.0, u), roll * (1 - u))


def yaw_to(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))


def yaw_mix(a, b, w):
    d = (b - a + 180.0) % 360.0 - 180.0
    return a + d * w


def camxy(S):
    p = S.camera.matrix_basis.translation
    return p.x, p.y


def campos(S):
    return S.camera.matrix_basis.translation.copy()


def hitside(P, hp, pref, out=3.0, up=0.8, w=0.5, along=0.5):
    """Side-on camera for a search hit: from the middle of pickle->face, step `out` sideways toward `pref` (room side)."""
    P = Vector(P); hp = Vector(hp)
    v = Vector((hp.x - P.x, hp.y - P.y, 0)); v.normalize()
    n = Vector((-v.y, v.x, 0))
    m = P.lerp(hp, along)
    if n.dot(Vector((pref[0] - m.x, pref[1] - m.y, 0))) < 0: n = -n
    return Vector((m.x, m.y, max(P.z, hp.z))) + n * out + Vector((0, 0, up)), P.lerp(hp, w)


def hitcam(P, hp, ang, k=1.0, up=0.6, w=0.5):
    """Camera for a 'search hit': rotate the pickle->face direction by ang (deg) around the pickle; look between them."""
    P = Vector(P); hp = Vector(hp)
    v = Vector((hp.x - P.x, hp.y - P.y, 0)); d = max(1.5, v.length); v.normalize()
    a = math.radians(ang)
    vr = Vector((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a), 0))
    return P + vr * d * k + Vector((0, 0, up + (hp.z - P.z) * 0.5)), P.lerp(hp, w)


# =============================================================================== figure helpers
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


def arm_set(c, side, fwd, sidea):
    r = math.radians
    if side == "R": c.shR.rotation_euler = (r(-fwd), r(-sidea), 0)
    else: c.shL.rotation_euler = (r(-fwd), r(sidea), 0)


def nod(t, t0, a=14, dur=0.45):
    return a * math.sin(math.pi * clamp((t - t0) / dur)) if t >= t0 else 0.0


def head_to(c, P, w=1.0, lim=95, pitch_lim=(-60, 45)):
    hp = c.head_pos()
    d = Vector(P) - hp
    M = c._chain(c.root, c.hip, c.neck)
    dl = M.to_3x3().inverted() @ d
    hy = math.degrees(math.atan2(dl.x, -dl.y))
    hp_ = -math.degrees(math.atan2(dl.z, Vector((dl.x, dl.y)).length))
    return (clamp(hy * w, -lim, lim), clamp(hp_ * w, *pitch_lim), 0)


def set_head(c, yaw, pitch, roll=0.0):
    c.headpiv.rotation_euler = (math.radians(pitch), math.radians(roll), math.radians(yaw))


def look_head(c, P, w=1.0, lim=100, pl=(-70, 40), add=(0, 0)):
    y, p, _ = head_to(c, P, w, lim, pl)
    set_head(c, y + add[0], p + add[1])


def put(c, x, y, yaw=None, z=0.0, tilt=None, scale=None):
    c.root.parent = None; c.root.rotation_mode = 'XYZ'
    if scale is not None: c.root.scale = (scale,) * 3
    c.at(x, y, yaw, z=z, tilt=tilt)
    return c


def stand(c, x, y, yaw, face=None, t=0.0, seed=0, amt=0.25, z=0.0, scale=None, **kw):
    put(c, x, y, yaw, z=z, scale=scale); c.idle(t, seed, amt, **kw)
    if face: c.face(face)
    return c


def kneel(c, x, y, yaw, lean=6, scale=None, **kw):
    s = scale or c.root.scale[0]
    put(c, x, y, yaw, z=-1.42 * s, scale=scale)
    kw.setdefault("legL", -82); kw.setdefault("legR", -82)
    c.pose(lean=lean, **kw)
    return c


def sit_on(c, x, y, yaw, seat, scale=None, **pose):
    if scale is not None: c.root.scale = (scale,) * 3
    c.root.parent = None; c.root.rotation_mode = 'XYZ'
    c.sit(x, y, yaw, seat=seat, **pose)
    return c


def toward(c, P, w=1.0):
    x, y = c.root.location.x, c.root.location.y
    return yaw_to(x, y, P[0], P[1])


# =============================================================================== moods + camera key light
MOODS = {
    # groups (light group -> factor), key (power, colour), exposure, world (colour, strength), sun (energy, colour, dir-from)
    "liv": dict(groups={"liv": 1.0, "tree": 1.0, "fire": 1.0, "win": 1.0}, key=(60, "#FFEBD6"), ex=0.15,
                world=("#BFD3EE", 0.5), sun=(3.2, "#FFE6C2", (-1.0, -0.35, 0.42))),
    "kit": dict(groups={"kit": 1.0, "kwin": 1.0}, key=(60, "#FFF0DE"), ex=0.1,
                world=("#BFD3EE", 0.5), sun=(3.0, "#FFE6C2", (0.25, 1.0, 0.45))),
}


def setmood(k):
    D["mood"] = k


def apply_mood():
    A = MOODS[D["mood"]]
    for k, lst in D["lights"].items():
        g = A["groups"].get(k, 0.0)
        for (l, en0) in lst:
            l.data.energy = en0 * g
    D["keyp"] = D.get("keyp_override") or A["key"][0]
    D["key"].data.color = srgb(A["key"][1])
    bpy.context.scene.view_settings.exposure = A["ex"] + D.get("ex_add", 0.0)
    D["bg"].inputs[0].default_value = (*srgb(A["world"][0]), 1); D["bg"].inputs[1].default_value = A["world"][1]
    en, col, frm = A["sun"]
    s = D["sun"]; s.data.energy = en; s.data.color = srgb(col)
    s.rotation_euler = (-Vector(frm)).to_track_quat('-Z', 'Y').to_euler()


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


# =============================================================================== walls with holes
def wall_x(y, x0, x1, z0, h, holes, col, name="wall", th=0.5):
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


def wall_y(x, y0, y1, z0, h, holes, col, name="wall", th=0.5):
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


def win_frame_x(y, x0, x1, z0, z1, col="#F4E9D6", inward=-1, name="wframe"):
    """Window frame + cross bars for a hole in a wall along x (inward = side of the room)."""
    yy = y + inward * 0.3
    P = [bx(x0 - 0.3, x1 + 0.3, yy - 0.15, yy + 0.15, z0 - 0.3, z0, col), bx(x0 - 0.3, x1 + 0.3, yy - 0.15, yy + 0.15, z1, z1 + 0.3, col),
         bx(x0 - 0.3, x0, yy - 0.15, yy + 0.15, z0, z1, col), bx(x1, x1 + 0.3, yy - 0.15, yy + 0.15, z0, z1, col),
         bx((x0 + x1) / 2 - 0.1, (x0 + x1) / 2 + 0.1, y - 0.06, y + 0.06, z0, z1, col), bx(x0, x1, y - 0.06, y + 0.06, (z0 + z1) / 2 - 0.1, (z0 + z1) / 2 + 0.1, col),
         bx(x0 - 0.5, x1 + 0.5, yy - 0.5 * inward - 0.25, yy + 0.25, z0 - 0.45, z0 - 0.25, col)]
    return join(P, name)


def win_frame_y(x, y0, y1, z0, z1, col="#F4E9D6", inward=1, name="wframe"):
    xx = x + inward * 0.3
    P = [bx(xx - 0.15, xx + 0.15, y0 - 0.3, y1 + 0.3, z0 - 0.3, z0, col), bx(xx - 0.15, xx + 0.15, y0 - 0.3, y1 + 0.3, z1, z1 + 0.3, col),
         bx(xx - 0.15, xx + 0.15, y0 - 0.3, y0, z0, z1, col), bx(xx - 0.15, xx + 0.15, y1, y1 + 0.3, z0, z1, col),
         bx(x - 0.06, x + 0.06, (y0 + y1) / 2 - 0.1, (y0 + y1) / 2 + 0.1, z0, z1, col), bx(x - 0.06, x + 0.06, y0, y1, (z0 + z1) / 2 - 0.1, (z0 + z1) / 2 + 0.1, col),
         bx(xx - 0.25, xx + 0.25 + 0.5 * inward, y0 - 0.5, y1 + 0.5, z0 - 0.45, z0 - 0.25, col)]
    return join(P, name)


def snow_outside(cx, cy, normal, w=26.0, name="outside"):
    """Snowy morning beyond a window: soft sky card, snow ground, a few snowy pines + a neighbour house. normal = outward."""
    n = Vector(normal).normalized(); s = Vector((-n.y, n.x, 0))
    P = []
    c0 = Vector((cx, cy, 0))
    sky = mat("#B8CCEA", 0.5, emit=1.0)
    P.append(box((w if abs(s.x) > 0.5 else 0.3, w if abs(s.y) > 0.5 else 0.3, 22), c0 + n * 16 + Vector((0, 0, 9)), sky, 0.0))
    snow = mat("#E6EEF8", 0.6, emit=0.25)
    P.append(box((w if abs(s.x) > 0.5 else 16, w if abs(s.y) > 0.5 else 16, 3.2), c0 + n * 8.0 + Vector((0, 0, 1.2)), snow, 0.4))
    for k, (a, d, sc) in enumerate(((-6.0, 6.5, 1.0), (4.5, 9.0, 1.3), (9.5, 7.0, 0.9), (-10.5, 10.0, 1.2))):
        p = c0 + n * d + s * a
        P.append(cyl(0.35 * sc, 2.0 * sc, (p.x, p.y, 3.2 + 1.0 * sc), "#5A3A22", 8, 0.0))
        for r_, zz in ((2.2, 4.6), (1.7, 6.2), (1.1, 7.6)):
            P.append(cone(r_ * sc, 0.0, 2.2 * sc, (p.x, p.y, 2.8 + zz * sc), "#2C5A44", 10))
            P.append(cone(r_ * sc * 0.8, 0.0, 0.8 * sc, (p.x, p.y, 2.8 + (zz + 0.45) * sc), snow, 10))
    hp = c0 + n * 12.0 + s * 1.5
    P.append(box((5.5, 5.5, 4.5), (hp.x, hp.y, 5.0), "#C9714E", 0.1))
    P.append(box((6.2, 6.2, 0.8), (hp.x, hp.y, 7.6), snow, 0.2))
    P.append(box((1.2, 1.2, 1.0), (hp.x - n.x * 2.8, hp.y - n.y * 2.8, 5.2), mat("#FFD27A", 0.3, emit=2.0), 0.0))
    return join(P, name)


# =============================================================================== SET A: living room
def build_living():
    x0, x1, y0, y1 = LIV
    WALL, WAIN, TRIM = "#E8B978", "#8A2E2A", "#F4E6CC"
    floor((x1 - x0 + 1, y1 - y0 + 1), (0, 0, 0), planks("#B97E4A", "#A86E3E", 0.55))
    wm = stripe_mat("#E9BC7C", "#DDAA66", 2.2, "wallpaper")
    # walls (named wall_* for the QA): left wall has the snowy window over the couch, front wall has the door
    D["WIN"] = (-3.6, 4.8, 4.6, 10.0)                                     # left-wall window (y0, y1, z0, z1)
    wy0, wy1, wz0, wz1 = D["WIN"]
    wall_y(x0, y0, y1, 0, LH, [(wy0, wy1, wz0, wz1)], wm, "wall_L")
    wall_y(x1, y0, y1, 0, LH, [], wm, "wall_R")
    wall_x(y1, x0, x1, 0, LH, [], wm, "wall_B")
    dx0, dx1 = DOOR.x - 1.9, DOOR.x + 1.9
    wall_x(y0, x0, x1, 0, LH, [(dx0, dx1, 0.0, 8.4)], wm, "wall_F")
    bx(x0, x1, y0, y1, LH, LH + 0.4, "#F1DFC2", name="ceiling")
    # wainscot (burgundy) + trims
    P = []
    for (a, b, c, d) in ((x0 + 0.26, x0 + 0.4, y0, y1), (x1 - 0.4, x1 - 0.26, y0, y1)):
        P.append(bx(a, b, c, d, 0, 3.4, WAIN)); P.append(bx(a - 0.06, b + 0.06, c, d, 3.4, 3.65, TRIM))
    P.append(bx(x0, x1, y1 - 0.4, y1 - 0.26, 0, 3.4, WAIN)); P.append(bx(x0, x1, y1 - 0.46, y1 - 0.2, 3.4, 3.65, TRIM))
    for (a, b) in ((x0, dx0 - 0.3), (dx1 + 0.3, x1)):
        P.append(bx(a, b, y0 + 0.26, y0 + 0.4, 0, 3.4, WAIN)); P.append(bx(a, b, y0 + 0.2, y0 + 0.46, 3.4, 3.65, TRIM))
    P.append(bx(x0, x1, y1 - 0.5, y1 - 0.25, LH - 0.6, LH, TRIM)); P.append(bx(x0, x1, y0 + 0.25, y0 + 0.5, LH - 0.6, LH, TRIM))
    P.append(bx(x0 + 0.25, x0 + 0.5, y0, y1, LH - 0.6, LH, TRIM)); P.append(bx(x1 - 0.5, x1 - 0.25, y0, y1, LH - 0.6, LH, TRIM))
    join(P, "wains")
    win_frame_y(x0, wy0, wy1, wz0, wz1, TRIM, inward=1, name="winframe")
    D["winpane_out"] = snow_outside(x0 - 0.5, (wy0 + wy1) / 2, (-1, 0, 0), name="outsideL")
    # warm garland of lights along the top of the walls
    light_strand((x0 + 0.7, y1 - 0.7, LH - 1.0), (x1 - 0.7, y1 - 0.7, LH - 1.0), 34, 0.9, r=0.14, emit=3.0, name="garl_B")
    light_strand((x0 + 0.7, y0 + 0.9, LH - 1.0), (x0 + 0.7, y1 - 0.9, LH - 1.0), 30, 0.9, r=0.14, emit=3.0, name="garl_L")
    light_strand((x1 - 0.7, y0 + 0.9, LH - 1.0), (x1 - 0.7, y1 - 0.9, LH - 1.0), 30, 0.9, r=0.14, emit=3.0, name="garl_R")
    # rug
    rug = [bx(-8.0, 6.6, -6.8, 2.2, 0.0, 0.05, "#B3262C", name="rug"), bx(-7.6, 6.2, -6.4, 1.8, 0.0, 0.06, "#C8402F")]
    for (a, b, c, d) in ((-7.3, 5.9, -6.1, -5.8), (-7.3, 5.9, 1.2, 1.5), (-7.3, -7.0, -6.1, 1.5), (5.6, 5.9, -6.1, 1.5)):
        rug.append(bx(a, b, c, d, 0.0, 0.07, "#E8B640"))
    join(rug, "rugall")
    # the lifted rug corner (refrain 2): a separate flap at the front-left corner
    fl = empty((-8.0, -6.8, 0.03), name="rugflap"); D["rugflap"] = fl
    joinb([bx(0.0, 2.6, 0.0, 2.6, -0.03, 0.03, "#B3262C"), bx(0.4, 2.6, 0.4, 0.7, -0.035, 0.035, "#E8B640"),
           bx(0.4, 0.7, 0.4, 2.6, -0.035, 0.035, "#E8B640")], "rugflap_m").parent = fl
    # fireplace (front wall, left) + mantel + stockings + garland
    fx = -5.0
    P = [bx(fx - 4.2, fx + 4.2, y0 + 0.3, y0 + 2.2, 0, 6.2, "#9E4A36", 0.05), bx(fx - 4.6, fx + 4.6, y0 + 0.3, y0 + 2.7, 6.2, 6.7, "#F2E3C8", 0.05),
         bx(fx - 2.4, fx + 2.4, y0 + 1.6, y0 + 2.25, 0.0, 3.8, "#2A1712"), bx(fx - 4.4, fx + 4.4, y0 + 2.2, y0 + 3.6, 0.0, 0.3, "#6E3426", 0.04)]
    for i, xx in enumerate((-2.6, 0.0, 2.6)):
        c = ("#D8262A", "#F4F4F2", "#2F7A47")[i]; cuff = ("#F4F4F2", "#D8262A", "#F4F4F2")[i]
        P.append(bx(fx + xx - 0.45, fx + xx + 0.45, y0 + 2.5, y0 + 2.9, 4.2, 5.9, c, 0.05))
        P.append(bx(fx + xx - 0.45, fx + xx + 0.75, y0 + 2.5, y0 + 2.9, 4.0, 4.6, c, 0.05))
        P.append(bx(fx + xx - 0.55, fx + xx + 0.55, y0 + 2.45, y0 + 2.95, 5.6, 6.1, cuff, 0.05))
    join(P, "fireplace")
    fm = mat("#FF8A2A", 0.4, emit=6.0)
    join([bead(0.55, (fx - 0.7, y0 + 1.9, 0.6), fm, sz=1.6), bead(0.6, (fx + 0.5, y0 + 1.9, 0.7), fm, sz=1.8),
          bead(0.35, (fx, y0 + 1.7, 0.5), mat("#FFD24A", 0.4, emit=8.0), sz=1.8)], "fire")
    light_strand((fx - 4.4, y0 + 2.6, 6.75), (fx + 4.4, y0 + 2.6, 6.75), 16, 0.5, r=0.13, emit=3.0, name="mantel_lights")
    addlight("fire", point_light((fx, y0 + 3.4, 1.6), "#FF9A4A", 380, 1.0))
    # front door + wreath + shoe mat
    P = [bx(dx0, dx1, y0 + 0.05, y0 + 0.35, 0.0, 8.2, "#7A2E22", 0.05), bx(dx0 - 0.4, dx0, y0 + 0.2, y0 + 0.6, 0.0, 8.6, TRIM),
         bx(dx1, dx1 + 0.4, y0 + 0.2, y0 + 0.6, 0.0, 8.6, TRIM), bx(dx0 - 0.4, dx1 + 0.4, y0 + 0.2, y0 + 0.6, 8.2, 8.6, TRIM),
         bx(DOOR.x + 1.1, DOOR.x + 1.5, y0 + 0.35, y0 + 0.6, 3.6, 4.0, "#E8B640", 0.05),
         bx(DOOR.x - 2.4, DOOR.x + 2.4, y0 + 0.6, y0 + 3.6, 0.0, 0.08, "#5A4A3A")]
    join(P, "door")
    torus(1.0, 0.32, (DOOR.x, y0 + 0.55, 6.3), "#2C6A3C", rot=(math.pi / 2, 0, 0), seg=20, mseg=8, name="wreath")
    joinb([bead(0.16, (DOOR.x + math.cos(a) * 1.0, y0 + 0.2, 6.3 + math.sin(a) * 1.0), "#D8262A") for a in [k * 0.9 for k in range(7)]]
          + [box((0.5, 0.1, 0.5), (DOOR.x, y0 + 0.25, 5.25), "#D8262A", 0.05)], "wreath_d")
    # a pair of Toby's sneakers on the mat (one gets picked up in 'found')
    D["SHOE"] = Vector((DOOR.x - 1.2, y0 + 2.0, 0.0))
    D["shoe_fixed"] = sneaker("shoe_fixed"); D["shoe_fixed"].location = D["SHOE"] + Vector((1.4, 0.2, 0)); D["shoe_fixed"].rotation_euler = (0, 0, 0.2)
    # bookshelf on the back wall (left)
    bsx0, bsx1 = -13.8, -8.2
    P = [bx(bsx0, bsx1, y1 - 2.0, y1 - 0.3, 0, 0.4, "#6B4226"), bx(bsx0, bsx1, y1 - 2.0, y1 - 0.3, 8.6, 9.0, "#6B4226"),
         bx(bsx0, bsx0 + 0.35, y1 - 2.0, y1 - 0.3, 0, 9.0, "#6B4226"), bx(bsx1 - 0.35, bsx1, y1 - 2.0, y1 - 0.3, 0, 9.0, "#6B4226"),
         bx(bsx0, bsx1, y1 - 0.45, y1 - 0.3, 0, 9.0, "#5A361E")]
    for z in (2.4, 4.4, 6.5):
        P.append(bx(bsx0, bsx1, y1 - 2.0, y1 - 0.3, z, z + 0.25, "#6B4226"))
    rs = random.Random(5)
    BOOKC = ("#C8372D", "#2F5597", "#E0A526", "#7B4BB3", "#2A9D8F", "#F4E6CC", "#8A2E2A")
    D["BOOKROW"] = []
    for zr in (0.4, 2.65, 4.65):
        x = bsx0 + 0.45
        while x < bsx1 - 0.9:
            w = rs.uniform(0.32, 0.55); h = rs.uniform(1.3, 1.8)
            if zr == 2.65 and abs(x - (bsx0 + 2.6)) < 0.3:
                D["BOOK"] = Vector((x + w / 2, y1 - 1.6, zr)); D["BOOKW"] = (w, h)
            else:
                P.append(bx(x, x + w, y1 - 1.8, y1 - 0.6, zr, zr + h, BOOKC[rs.randrange(len(BOOKC))], 0.02))
            x += w + 0.04
    join(P, "bookshelf")
    if "BOOK" not in D:
        D["BOOK"] = Vector((bsx0 + 2.6, y1 - 1.6, 2.65)); D["BOOKW"] = (0.45, 1.6)
    D["book"] = joinb([bx(-D["BOOKW"][0] / 2, D["BOOKW"][0] / 2, -0.6, 0.6, 0, D["BOOKW"][1], "#2F5597", 0.02)], "book")
    origin_to(D["book"], (0, 0, 0)); D["book"].location = D["BOOK"]
    # floor lamp between couch and bookshelf (shade = refrain 2 hiding spot)
    LP = Vector((-12.8, 8.2)); D["LAMP"] = LP
    join([cyl(0.7, 0.2, (LP.x, LP.y, 0.1), "#3A2A20", 20, 0.03), cyl(0.09, 7.6, (LP.x, LP.y, 3.9), "#3A2A20", 10, 0.0)], "lamp")
    D["shade"] = cone(1.5, 0.9, 1.6, (LP.x, LP.y, 8.0), mat("#F2D49A", 0.6, emit=0.8), 24, name="shade")
    addlight("liv", point_light((LP.x, LP.y, 7.6), "#FFD49A", 260, 0.6))
    # couch (navy, red cushions) along the left wall, facing +x
    build_couch()
    build_armchair()
    # side table with a little poinsettia between couch and armchair
    ST = arm_pt(3.6, 0.9); D["SIDE"] = ST
    join([cyl(1.1, 0.15, (ST.x, ST.y, 2.4), "#6B4226", 24, 0.02), cyl(0.15, 2.4, (ST.x, ST.y, 1.2), "#6B4226", 8, 0.0),
          cyl(0.7, 0.1, (ST.x, ST.y, 0.05), "#6B4226", 16, 0.0)], "sidetable")
    D["SIDE_Z"] = 2.48
    # footstool by the tree (trophy cushion)
    join([cyl(1.4, 1.2, (STOOL.x, STOOL.y, 0.6), "#8A2E2A", 24, 0.05), cyl(1.45, 0.35, (STOOL.x, STOOL.y, 1.35), "#C8302C", 24, 0.12),
          torus(1.42, 0.08, (STOOL.x, STOOL.y, 1.2), "#E8B640", seg=24, mseg=6)], "stool")
    D["STOOL_Z"] = 1.52
    build_tree()


def sneaker(name, col="#F5F5F5", sole="#2F7A47"):
    o = joinb([box((1.0, 1.5, 0.55), (0, 0, 0.28), col, 0.14), box((1.04, 1.54, 0.16), (0, 0, 0.08), sole, 0.04),
               box((0.7, 0.5, 0.25), (0, 0.45, 0.62), col, 0.08), box((0.5, 0.06, 0.08), (0, -0.2, 0.57), "#D8262A", 0.0)], name)
    return o


def build_couch():
    c = COUCH; p = empty((c.x, c.y, 0), name="couch"); p.rotation_euler = (0, 0, math.radians(COUCH_YAW))
    NAVY, NAVY2 = "#2F4A7A", "#263D66"
    box((10.4, 3.4, 1.3), (0, 0.2, 0.65), NAVY2, 0.12, parent=p)
    box((10.4, 1.0, 3.6), (0, 1.6, 2.1), NAVY, 0.25, parent=p)
    for sx in (-1, 1):
        box((0.9, 3.6, 2.6), (sx * 5.0, 0.1, 1.3), NAVY, 0.25, parent=p)
    D["cushions"] = []
    for i, lx in enumerate((-2.25, 2.25)):
        o = box((4.4, 2.6, 0.5), (lx, -0.15, COUCH_SEAT - 0.12), NAVY, 0.18, parent=p, name=f"cushion{i}")
        D["cushions"].append(o)
    box((1.5, 0.5, 1.5), (-3.6, 0.95, 2.6), "#C8302C", 0.2, rot=(0.25, 0, 0.15), parent=p, name="pillow")
    box((1.4, 0.5, 1.4), (3.6, 0.95, 2.6), "#E8B640", 0.2, rot=(0.25, 0, -0.15), parent=p, name="pillow")
    D["couch"] = p


def couch_pt(lx, ly=0.0, z=0.0):
    a = math.radians(COUCH_YAW)
    return Vector((COUCH.x + math.cos(a) * lx - math.sin(a) * ly, COUCH.y + math.sin(a) * lx + math.cos(a) * ly, z))


def build_armchair():
    c = ARM; p = empty((c.x, c.y, 0), name="armchair"); p.rotation_euler = (0, 0, math.radians(ARM_YAW))
    MU, MU2 = "#C8942E", "#B27F22"
    box((5.4, 3.4, 1.3), (0, 0.1, 0.65), MU2, 0.15, parent=p)
    box((4.0, 2.8, 0.45), (0, -0.1, ARM_SEAT - 0.1), MU, 0.18, parent=p)
    box((5.4, 1.0, 4.4), (0, 1.5, 2.5), MU, 0.3, parent=p)
    for sx in (-1, 1):
        box((0.75, 3.4, 2.7), (sx * 2.35, 0.1, 1.35), MU, 0.25, parent=p)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(0.18, 0.3, (sx * 2.3, sy * 1.4, 0.0), "#5A3A22", 10, 0.0, parent=p)
    box((1.0, 0.6, 0.06), (1.2, 1.0, 4.75), "#F4F4F2", 0.03, rot=(0.2, 0, 0), parent=p)    # lace doily
    D["armchair"] = p


def arm_pt(lx, ly=0.0, z=0.0):
    a = math.radians(ARM_YAW)
    return Vector((ARM.x + math.cos(a) * lx - math.sin(a) * ly, ARM.y + math.sin(a) * lx + math.cos(a) * ly, z))


def build_tree():
    T = TREE
    P = [cyl(0.55, 2.2, (T.x, T.y, 1.1), "#5A3A22", 10, 0.0)]
    P.append(cyl(3.6, 0.12, (T.x, T.y, 0.06), "#B3141F", 32, 0.02))
    P.append(torus(3.55, 0.1, (T.x, T.y, 0.1), "#E8B640", seg=32, mseg=6))
    join(P, "treebase")
    tm = mat("#1F5A36", 0.62)
    for i, (r, b) in enumerate(TIERS):
        cone(r, 0.0, TH, (T.x, T.y, b + TH / 2), tm, 24, name=f"treetier{i}")
    # branch tufts along every tier edge (skip the reserved pickle / decoy spots)
    reserve = [s[0] for s in SPOTS.values()]
    tuftm = mat("#24683E", 0.6)
    P = []
    for i, (r, b) in enumerate(TIERS):
        n = int(r * 4.2)
        for k in range(n):
            phi = k * 360.0 / n + i * 17.0
            pw = ((phi + 180) % 360) - 180
            if any(abs(((pw - q + 180) % 360) - 180) < 11 for q in reserve): continue
            d = outdir(phi)
            base = pol(phi, r - 0.55, b + 0.35)
            o = cone(0.42, 0.0, 1.25, (0, 0, 0), tuftm, 6)
            dirv = (d * 0.9 + Vector((0, 0, -0.42))).normalized()
            o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = dirv.to_track_quat('Z', 'Y')
            o.location = base + dirv * 0.55
            P.append(o)
    joinb(P, "treetufts")
    # baubles (no green)
    rs = random.Random(21)
    cols = ("#D8262A", "#E8B640", "#3B6FD6", "#F4F4F2", "#B04BD8", "#F25CA2")
    P = []
    for i in range(46):
        k = i % len(TIERS); r, b = TIERS[k]
        z = b + rs.uniform(0.35, TH * 0.65)
        phi = rs.uniform(-180, 180)
        pw = phi
        if any(abs(((pw - q + 180) % 360) - 180) < 9 for q in reserve): continue
        P.append(bead(0.3, pol(phi, R(z) + 0.18, z), mat(cols[i % len(cols)], 0.18, metal=0.25), name="bauble"))
    joinb(P, "baubles")
    # warm string lights spiralling up
    bulbs = [mat(c, 0.3, emit=5.0) for c in ("#FFD58A", "#FFD58A", "#FF6B5A", "#FFD58A", "#7FC8FF")]
    P = []
    for i in range(110):
        z = 2.1 + i * 0.095
        phi = i * 33.0
        if z > 12.5: break
        P.append(bead(0.13, pol(phi, R(z) + 0.12, z), bulbs[i % len(bulbs)], name="tbulb", sz=1.3))
    joinb(P, "treelights")
    # gold bead garland swags
    gm = mat("#E8B640", 0.25, metal=0.6)
    P = []
    for i in range(160):
        z = 3.0 + i * 0.055
        phi = i * 13.0 + 40
        if z > 11.5: break
        P.append(bead(0.07, pol(phi, R(z) + 0.2, z), gm, name="gbead"))
    joinb(P, "garland")
    # star
    sm = mat("#FFD34A", 0.3, emit=4.0)
    star = []
    for k in range(5):
        a = k * 2 * math.pi / 5
        o = prism([(-0.28, 0.0), (0.28, 0.0), (0.0, 0.95)], 0.24, m=sm, z0=-0.12)
        o.rotation_euler = (math.pi / 2, a, 0); bake(o); star.append(o)
    star.append(cyl(0.34, 0.26, (0, 0, 0), sm, 5, 0.02, rot=(math.pi / 2, 0, 0)))
    so = joinb(star, "treestar"); so.location = (T.x, T.y - 0.2, TIERS[-1][1] + TH + 0.55)
    # presents under the tree
    P = []
    PR = [(-25, 3.9, 1.3, "#3B6FD6", "#F4F4F2"), (10, 3.8, 1.1, "#E8B640", "#D8262A"), (35, 4.0, 1.4, "#B04BD8", "#E8B640"),
          (-60, 3.6, 1.0, "#F4F4F2", "#D8262A"), (60, 3.7, 1.2, "#D8262A", "#E8B640"), (-110, 3.6, 1.1, "#F25CA2", "#F4F4F2"),
          (120, 3.4, 1.0, "#2A9D8F", "#F4F4F2"), (-5, 2.6, 0.9, "#D8262A", "#F4F4F2")]
    for (phi, rr, sz, c, rib) in PR:
        p = pol(phi, rr, 0)
        a = rs.uniform(-0.4, 0.4)
        P += [box((sz, sz, sz * 0.8), (p.x, p.y, sz * 0.4), c, 0.05, rot=(0, 0, a)),
              box((sz + 0.05, 0.16, sz * 0.8 + 0.04), (p.x, p.y, sz * 0.4), rib, 0.0, rot=(0, 0, a)),
              box((0.16, sz + 0.05, sz * 0.8 + 0.04), (p.x, p.y, sz * 0.4), rib, 0.0, rot=(0, 0, a))]
    join(P, "presents")
    addlight("tree", point_light(pol(-70, 7.5, 6.5), "#FFB86A", 520, 2.0))
    addlight("tree", point_light(pol(20, 7.5, 5.0), "#FFC27A", 380, 2.0))
    addlight("tree", point_light(pol(-130, 7.0, 4.0), "#FFB86A", 260, 2.0))


def build_decoys():
    """The four green things that are NOT the pickle (refrain 3). Darker, cooler greens, no glow, no glint."""
    D["props"] = D.get("props", [])
    o = joinb([bead(0.42, (0, 0, -0.55), mat("#1E7A3E", 0.15, metal=0.3)), cyl(0.15, 0.22, (0, 0, -0.07), mat("#C9CDD3", 0.3, metal=0.7), 12, 0.02)], "dec_bulb")
    reg("dec_bulb", o)
    P = []
    for k in range(22):
        a = k * 0.32
        P.append(box((0.5, 0.08, 0.22), (math.sin(a * 0.5) * 1.4, 0.0, -0.35 * math.sin(a) - 0.2 + 0.03 * (k % 2)), mat("#3FA060", 0.2, metal=0.8), 0.0, rot=(k * 0.9, 0, 0.6)))
    reg("dec_tinsel", joinb(P, "dec_tinsel"))
    bm = mat("#2E8A4A", 0.35)
    reg("dec_bow", joinb([bead(0.36, (-0.38, 0, -0.35), bm, sz=0.6), bead(0.36, (0.38, 0, -0.35), bm, sz=0.6), bead(0.16, (0, -0.05, -0.35), bm),
                          box((0.16, 0.06, 0.6), (-0.15, 0, -0.75), bm, 0.02, rot=(0, 0.3, 0)), box((0.16, 0.06, 0.6), (0.15, 0, -0.75), bm, 0.02, rot=(0, -0.3, 0))], "dec_bow"))
    reg("dec_ball", joinb([bead(0.62, (0, 0, -0.75), mat("#2F9A55", 0.04, metal=1.0)), cyl(0.18, 0.25, (0, 0, -0.08), mat("#C9CDD3", 0.3, metal=0.7), 12, 0.02)], "dec_ball"))


# =============================================================================== SET B: kitchen
def build_kitchen():
    x0, x1, y0, y1 = KIT
    WALL, TRIM = "#F2CF7E", "#F4EAD6"
    floor((x1 - x0 + 1, y1 - y0 + 1), (KX, 0, 0), tile_mat("#F4E3BE", "#C8402F", 0.26, "ktiles"))
    D["KWIN"] = (KX - 5.0, KX + 1.6, 5.4, 10.0)
    kx0, kx1, kz0, kz1 = D["KWIN"]
    wall_x(y1, x0, x1, 0, KH, [(kx0, kx1, kz0, kz1)], WALL, "wall_KB")
    wall_x(y0, x0, x1, 0, KH, [], WALL, "wall_KF")
    D["KDOOR"] = (1.0, 5.8)                                            # doorway in the left wall (y range)
    wall_y(x0, y0, y1, 0, KH, [(D["KDOOR"][0], D["KDOOR"][1], 0.0, 8.4)], WALL, "wall_KL")
    wall_y(x1, y0, y1, 0, KH, [], WALL, "wall_KR")
    bx(x0, x1, y0, y1, KH, KH + 0.4, "#F4E6CC", name="kceiling")
    win_frame_x(y1, kx0, kx1, kz0, kz1, TRIM, inward=-1, name="kwinframe")
    snow_outside((kx0 + kx1) / 2, y1 + 0.5, (0, 1, 0), name="outsideK")
    # hallway beyond the doorway (warm, a hint of the living-room tree lights)
    hx = x0 - 0.25
    dy0, dy1 = D["KDOOR"]
    P = [bx(hx - 6.0, hx, dy0 - 3.0, dy1 + 3.0, -0.05, 0.0, "#A86E3E"), bx(hx - 6.2, hx - 6.0, dy0 - 3, dy1 + 3, 0, 9, "#D9A864"),
         bx(hx - 6, hx, dy0 - 3.2, dy0 - 3.0, 0, 9, "#D9A864"), bx(hx - 6, hx, dy1 + 3.0, dy1 + 3.2, 0, 9, "#D9A864"), bx(hx - 6, hx, dy0 - 3, dy1 + 3, 9, 9.2, "#E9D3B0")]
    P += [bx(x0 + 0.25, x0 + 0.5, dy0 - 0.4, dy0, 0, 8.8, TRIM), bx(x0 + 0.25, x0 + 0.5, dy1, dy1 + 0.4, 0, 8.8, TRIM), bx(x0 + 0.25, x0 + 0.5, dy0 - 0.4, dy1 + 0.4, 8.4, 8.8, TRIM)]
    join(P, "hall")
    light_strand((hx - 5.8, dy0 - 2.5, 7.0), (hx - 5.8, dy1 + 2.5, 7.0), 10, 0.4, r=0.13, emit=3.0, name="hall_lights")
    addlight("kit", point_light((hx - 3.0, (dy0 + dy1) / 2, 6.5), "#FFC27A", 220, 1.0))
    # back counter + upper cabinets + sink
    CZ = 3.0; D["CZ"] = CZ
    P = [bx(KX - 11.6, KX + 4.6, y1 - 3.0, y1 - 0.3, 0, CZ - 0.2, "#C8402F", 0.04), bx(KX - 11.7, KX + 4.7, y1 - 3.2, y1 - 0.3, CZ - 0.2, CZ, "#F4F1EA", 0.03)]
    for xa in (KX - 11.6, KX - 7.6):
        P.append(bx(xa, xa + 3.8, y1 - 1.3, y1 - 0.3, 7.2, 10.6, "#C8402F", 0.05))
    P.append(bx(KX + 2.6, KX + 4.6, y1 - 1.3, y1 - 0.3, 7.2, 10.6, "#C8402F", 0.05))
    P.append(bx(KX - 3.6, KX + 0.2, y1 - 2.4, y1 - 0.9, CZ - 0.05, CZ + 0.02, "#B9C0C8", 0.02))
    P.append(cyl(0.1, 1.4, (KX - 1.7, y1 - 0.7, CZ + 0.7), "#C9CDD3", 10, 0.0))
    P.append(cyl(0.08, 1.0, (KX - 1.7, y1 - 1.1, CZ + 1.35), "#C9CDD3", 10, 0.0, rot=(math.pi / 2, 0, 0)))
    join(P, "kcounter")
    light_strand((kx0 - 0.4, y1 - 0.8, kz1 + 0.6), (kx1 + 0.4, y1 - 0.8, kz1 + 0.6), 14, 0.6, r=0.13, emit=3.0, name="kwin_lights")
    # poinsettia
    join([cyl(0.5, 0.7, (KX - 9.0, y1 - 1.6, CZ + 0.35), "#E8B640", 16, 0.03)] +
         [bead(0.42, (KX - 9.0 + 0.5 * math.cos(a), y1 - 1.6 + 0.5 * math.sin(a), CZ + 1.0), "#D8262A", sz=0.5) for a in [k * 1.26 for k in range(5)]] +
         [bead(0.18, (KX - 9.0, y1 - 1.6, CZ + 1.15), "#F2C230")], "poinsettia")
    # fridge (right back corner) with an opening door (hinge on the right)
    FX0, FX1, FY0, FY1 = KX + 6.0, KX + 10.4, y1 - 4.0, y1 - 0.3
    D["FRIDGE"] = (FX0, FX1, FY0, FY1)
    P = [bx(FX0, FX1, FY0 + 0.3, FY1, 0, 9.6, "#E9EEF2", 0.12)]
    P.append(bx(FX0 + 0.25, FX1 - 0.25, FY0 + 0.25, FY0 + 0.45, 0.4, 9.2, mat("#FFF8E8", 0.5, emit=0.9)))      # lit inside (seen when open)
    for z in (3.0, 5.2):
        P.append(bx(FX0 + 0.35, FX1 - 0.35, FY0 + 0.4, FY1 - 0.3, z, z + 0.12, mat("#DDEFF8", 0.2, alpha=1.0)))
    join(P, "fridge")
    hp = empty((FX1, FY0 + 0.25, 0), name="fridgedoor"); D["fdoor"] = hp
    box((4.4, 0.5, 9.6), (-2.2, 0.0, 4.8), "#E9EEF2", 0.12, parent=hp)
    box((0.25, 0.3, 2.4), (-3.9, -0.4, 6.4), "#AEB5BE", 0.05, parent=hp)
    box((0.25, 0.3, 1.6), (-3.9, -0.4, 3.0), "#AEB5BE", 0.05, parent=hp)
    # egg tray inside the door (faces +y when closed)
    tray = [bx(-3.8, -0.6, 0.25, 0.95, 4.2, 4.35, "#F4F4F2")]
    for k in range(6):
        tray.append(bead(0.22, (-3.4 + k * 0.5, 0.6, 4.55), "#F6EBD9", sz=1.25))
    tr = joinb(tray, "eggtray"); tr.parent = hp
    D["EGG"] = Vector((-1.2, 0.6, 4.75))           # local (door space) spot of the egg-tray pickle
    addlight("kit", point_light(((FX0 + FX1) / 2, FY0 + 1.6, 6.5), "#EAF6FF", 0.0, 1.0))
    D["fridge_light"] = D["lights"]["kit"][-1][0]
    # cookie jar on the counter
    CJ = Vector((KX + 3.0, y1 - 1.7, CZ)); D["CJ"] = CJ
    gl = mat("#DCEFF5", 0.05, alpha=0.35)
    join([cyl(0.95, 1.6, (CJ.x, CJ.y, CJ.z + 0.8), gl, 24, 0.05), cyl(1.0, 0.25, (CJ.x, CJ.y, CJ.z + 1.72), "#C8302C", 24, 0.05),
          bead(0.22, (CJ.x, CJ.y, CJ.z + 1.95), "#C8302C")], "cookiejar")
    join([cyl(0.36, 0.1, (CJ.x + 0.35 * math.cos(a), CJ.y + 0.35 * math.sin(a), CJ.z + 0.2 + 0.12 * k), "#C98A4A", 14, 0.02, rot=(0.3 * math.sin(a), 0.3, 0))
          for k, a in enumerate([0.5, 2.4, 4.2, 1.4, 3.3, 5.4])], "cookies")
    # island (Toby's training spot) + table + chairs + pendant
    P = [bx(ISL.x - 3.2, ISL.x + 3.2, ISL.y - 1.4, ISL.y + 1.4, 0, 2.9, "#2F4A7A", 0.05), bx(ISL.x - 3.4, ISL.x + 3.4, ISL.y - 1.6, ISL.y + 1.6, 2.9, 3.1, "#F4F1EA", 0.04)]
    join(P, "island")
    D["ISLZ"] = 3.1
    D["KTABZ"] = table((KTAB.x, KTAB.y, 0), (5.0, 3.6), 2.6, "#A86E3E", "#8A5A34", cloth="#F2E6D8")
    for (dx, yaw) in ((3.2, -90), (-3.2, 90)):
        chair((KTAB.x + dx, KTAB.y, 0), yaw=yaw, m="#8A5A34", seat=1.8)
    join([cyl(0.08, 2.2, (KTAB.x, KTAB.y, KH - 1.1), "#333333", 8, 0.0), cone(1.2, 0.35, 0.9, (KTAB.x, KTAB.y, KH - 2.6), "#C8302C", 20)], "kpend")
    km = mat("#FFE6B8", 0.3, emit=4.0)
    bead(0.4, (KTAB.x, KTAB.y, KH - 3.1), km, name="kbulb")
    addlight("kit", point_light((KTAB.x, KTAB.y, KH - 3.5), "#FFD9A0", 700, 1.2))
    addlight("kit", area_light((KX + 2, 0, KH - 0.4), (KX + 2, 0, 0), 1600, 12, "#FFE8CC"))
    addlight("kwin", area_light(((kx0 + kx1) / 2, y1 - 0.8, 7.6), ((kx0 + kx1) / 2, 0, 2.0), 500, 5, "#DDE8FF"))
    WallClock((KX - 9.5, y1 - 0.35, 8.8), 1.0).set(8.1)


# =============================================================================== props
def reg(k, o):
    D[k] = o; D["props"].append(k); o.rotation_mode = 'XYZ'; return o


def pickle_mesh(name, L=1.25, r=0.33, col=LIME, emit=0.55, cap=True, seed=1):
    rs = random.Random(seed)
    m = mat(col, 0.2, emit=emit)
    m2 = mat("#86C92A" if cap else "#6FA82A", 0.3, emit=emit * 0.6)
    parts = [ball(r, (0, 0, 0), m, sz=L / (2 * r))]
    parts[0].data.transform(Matrix.Diagonal((1.0, 0.9, 1.0, 1)))
    for i in range(30):
        a = rs.uniform(0, 6.283); zz = rs.uniform(-0.42, 0.42) * L
        rr = r * math.sqrt(max(0.05, 1 - (2 * zz / L) ** 2))
        parts.append(bead(0.05, (math.cos(a) * rr * 0.97, math.sin(a) * rr * 0.9 * 0.97, zz), m2, sz=1.5))
    if cap:
        gm = mat("#E8B640", 0.22, metal=0.85)
        parts.append(cyl(0.16, 0.16, (0, 0, L / 2 + 0.01), gm, 16, 0.02))
        parts.append(torus(0.09, 0.03, (0, 0, L / 2 + 0.2), gm, rot=(math.pi / 2, 0, 0), seg=12, mseg=6))
    o = joinb(parts, name)
    if cap: origin_to(o, (0, 0, L / 2 + 0.26))         # ornament: origin at its hook loop (body centre OC below)
    return o


def glint_mesh(name):
    m = mat("#FFFFFF", 0.3, emit=12.0)
    a = prism([(0, -1.0), (0.1, 0), (0, 1.0), (-0.1, 0)], 0.02, m=m)
    b = prism([(-0.62, 0), (0, -0.08), (0.62, 0), (0, 0.08)], 0.02, m=m)
    c = bead(0.11, (0, 0, 0.01), m)
    return joinb([a, b, c], name)


def jar_mesh(name, s=1.0, bow=False, n=7, seed=3):
    gl = mat("#DDF2E6", 0.04, alpha=0.3)
    brine = mat("#D9E79A", 0.2, alpha=0.35)
    P = [cyl(1.0 * s, 2.4 * s, (0, 0, 1.2 * s), gl, 28, 0.06), cyl(0.92 * s, 1.9 * s, (0, 0, 1.05 * s), brine, 24, 0.0),
         cyl(0.98 * s, 0.4 * s, (0, 0, 2.55 * s), "#E8B640", 28, 0.06)]
    rs = random.Random(seed)
    pm = mat("#8CCB34", 0.25, emit=0.3)
    for i in range(n):
        a = i * 2.39; d = 0.5 * s
        p = ball(0.24 * s, (math.cos(a) * d, math.sin(a) * d, (0.8 + 0.25 * (i % 3)) * s), pm, sz=2.6, rot=(rs.uniform(-0.2, 0.2), rs.uniform(-0.2, 0.2), 0))
        P.append(p)
    if bow:
        bm = "#D8262A"
        P += [torus(1.02 * s, 0.07 * s, (0, 0, 2.2 * s), bm, seg=28, mseg=6),
              bead(0.45 * s, (-0.45 * s, -0.75 * s, 2.35 * s), bm, sz=0.55), bead(0.45 * s, (0.45 * s, -0.75 * s, 2.35 * s), bm, sz=0.55),
              bead(0.2 * s, (0, -0.95 * s, 2.3 * s), bm)]
    return joinb(P, name)


def present_mesh(name, s=1.0, col="#2F5597", rib="#E8B640"):
    P = [box((1.3 * s, 1.3 * s, 1.0 * s), (0, 0, 0.5 * s), col, 0.05), box((1.34 * s, 0.22 * s, 1.04 * s), (0, 0, 0.5 * s), rib, 0.0),
         box((0.22 * s, 1.34 * s, 1.04 * s), (0, 0, 0.5 * s), rib, 0.0),
         bead(0.36 * s, (-0.3 * s, 0, 1.12 * s), rib, sz=0.6), bead(0.36 * s, (0.3 * s, 0, 1.12 * s), rib, sz=0.6), bead(0.16 * s, (0, 0, 1.1 * s), rib)]
    return joinb(P, name)


def build_props():
    D["props"] = []
    reg("orn", pickle_mesh("orn", L=1.35, r=0.27, seed=7))
    for i in range(6):
        reg(f"pk{i}", pickle_mesh(f"pk{i}", L=1.15, r=0.25, col="#93D83A", emit=0.4, cap=False, seed=10 + i))
    D["glints"] = [glint_mesh(f"glint{i}") for i in range(3)]
    for o in D["glints"]: o.rotation_mode = 'QUATERNION'
    D["rims"] = []
    for i in range(2):
        bpy.ops.object.light_add(type='POINT', location=(0, 0, -50)); l = bpy.context.object
        l.data.energy = 0; l.data.color = (1.0, 0.98, 0.94); l.data.shadow_soft_size = 0.25
        D["rims"].append(l)
    reg("present", present_mesh("present", 0.9))
    reg("gift", present_mesh("gift", 1.8, "#C8302C", "#E8B640"))
    reg("jar", jar_mesh("jar", 0.55, n=6))
    reg("bigjar", jar_mesh("bigjar", 1.15, bow=True, n=9, seed=5))
    reg("bigjar_open", jar_mesh("bigjar_open", 1.15, bow=True, n=9, seed=5))
    reg("fork", joinb([cyl(0.05, 1.3, (0, 0, -0.65), "#D8DCE3", 8, 0.0)] + [cyl(0.025, 0.4, (dx, 0, -1.45), "#D8DCE3", 6, 0.0) for dx in (-0.09, 0, 0.09)], "fork"))
    reg("spoon", joinb([cyl(0.05, 1.3, (0, 0, -0.65), "#D8DCE3", 8, 0.0), bead(0.26, (0, 0, -1.45), "#D8DCE3", sz=0.4)], "spoon"))
    reg("mug", joinb([cyl(0.4, 0.78, (0, 0, 0.39), "#C8372D", 24, 0.04), cyl(0.405, 0.14, (0, 0, 0.62), "#FFFFFF", 24, 0.02),
                      torus(0.22, 0.07, (0.46, 0, 0.42), "#C8372D", rot=(math.pi / 2, 0, 0), seg=14, mseg=6),
                      cyl(0.36, 0.03, (0, 0, 0.775), "#6A3A1E", 24, 0.0)], "mug"))
    reg("bowl", cereal_bowl((0, 0, 0), 0.85, "#F4F4F2", name="bowl"))
    reg("cbox", cereal_box((0, 0, 0), name="cbox"))
    reg("shoe", sneaker("shoe"))
    reg("dogbow", joinb([bead(0.3, (-0.3, 0, 0), "#E8B640", sz=0.6), bead(0.3, (0.3, 0, 0), "#E8B640", sz=0.6), bead(0.14, (0, -0.05, 0), "#E8B640")], "dogbow"))
    sm = mat("#FFFFFF", 0.6, emit=0.5, alpha=0.32)
    D["steam"] = [bead(0.16, (0, 0, -90), sm, name=f"steam{i}", sz=1.8) for i in range(3)]
    D["paper"] = confetti((0, 0, -90), n=26, spread=3.0, seed=4, cols=("#C8302C", "#E8B640", "#F4F4F2"), size=(0.4, 0.05, 0.4))
    D["conf"] = confetti((0, 0, -90), n=60, spread=6.0, seed=9)
    D["drops"] = [bead(0.08, (0, 0, -90), mat("#F6F6F0", 0.2), name=f"milk{i}") for i in range(5)]
    D["warm"] = point_light((0, 0, -60), "#FFB870", 0, 1.2)
    build_decoys()
    build_fg()


def build_fg():
    """Foreground branch frame for the tree's-eye shots: tufts, two warm bulbs and a red bauble around the frame edges.
    Built in camera space for lens 19 at depth ~1 (x right, y up, -z forward); fg_on() scales it for other lenses."""
    tm = mat("#24683E", 0.6, emit=0.08)
    rs = random.Random(31)
    P = []

    def tuft(x, y, z, dx, dy, L=0.55, r=0.17):
        o = cone(r, 0.0, L, (0, 0, 0), tm, 6)
        d = Vector((dx, dy, -0.25)).normalized()
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
        o.location = Vector((x, y, z)) + d * L * 0.5
        P.append(o)

    for k in range(9):                                   # top edge: hanging down
        x = -0.62 + k * 0.155 + rs.uniform(-0.03, 0.03)
        tuft(x, 1.02 + rs.uniform(0, 0.08), -1.0 - rs.uniform(0, 0.25), rs.uniform(-0.3, 0.3), -1.0, 0.5 + rs.uniform(0, 0.25))
    for sx in (-1, 1):                                   # side edges: pointing inward
        for k in range(5):
            y = 0.75 - k * 0.38 + rs.uniform(-0.05, 0.05)
            tuft(sx * 0.66, y, -1.05 - rs.uniform(0, 0.3), -sx * 1.0, rs.uniform(-0.6, -0.1), 0.42 + rs.uniform(0, 0.2))
    for k in range(6):                                   # bottom edge: pointing up a little
        x = -0.6 + k * 0.24
        tuft(x, -1.0, -1.1 - rs.uniform(0, 0.25), rs.uniform(-0.3, 0.3), 0.7, 0.4 + rs.uniform(0, 0.2))
    P.append(bead(0.05, (-0.42, 0.78, -0.95), mat("#FFD58A", 0.3, emit=6.0), sz=1.3))
    P.append(bead(0.05, (0.47, -0.55, -1.0), mat("#FF6B5A", 0.3, emit=6.0), sz=1.3))
    P.append(bead(0.05, (0.38, 0.86, -1.05), mat("#7FC8FF", 0.3, emit=6.0), sz=1.3))
    P.append(bead(0.11, (-0.5, -0.78, -1.1), mat("#D8262A", 0.15, metal=0.3)))
    o = joinb(P, "fgframe")
    o.hide_render = True
    D["fg"] = o


def fg_on(S, lens=19.0, depth=1.0):
    o = D["fg"]; o.hide_render = False
    o.parent = S.camera; o.matrix_parent_inverse = Matrix.Identity(4)
    k = 19.0 / lens
    o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (k * depth, k * depth, depth)


# =============================================================================== CAST
def build_cast():
    toby = Toby()
    gma = Blox("gma", skin="light", shirt="#7B4BB3", pants="#4A4A6A", shoes="#3A2A2A", arms="#7B4BB3", hair=("bun", "#D9D9DE"),
               extras=[("placket", "#F3E6F7"), ("roundglasses", "#B8892A"), ("hands",), ("pearls", "#FFFFFF")], face="smug")
    dad = Blox("dad", skin="tan", shirt="#C8302C", pants="#2F4A7A", shoes="#5A3A2A", arms="#C8302C", hair=("short", "#3A2414"),
               extras=[("hands",), ("stripe", "#F4F4F2"), ("mustache", "#3A2414")], face="happy")
    for z in (0.5, 1.75):                                       # sweater: white dots band + a tiny tree on the chest
        for x in (-0.7, 0.0, 0.7):
            box((0.16, 0.06, 0.16), (x, -0.52, z), "#F4F4F2", 0.02, parent=dad.hip, name="dad_dot")
    prism([(-0.32, 0), (0.32, 0), (0, 0.55)], 0.05, (0.0, -0.53, 0.55), "#2F7A47", parent=dad.hip, name="dad_tree").rotation_euler = (math.pi / 2, 0, 0)
    D["dad_robe"] = new_objs(lambda: [box((0.85, 0.08, 2.0), (sx * 0.62, -0.53, 1.0), "#3E6FB0", 0.03, parent=dad.hip, name="dad_robe")
                                      for sx in (-1, 1)] + [box((2.08, 1.08, 0.3), (0, 0, 0.9), "#2F5A96", 0.03, parent=dad.hip, name="dad_belt"),
                                                            box((2.1, 1.1, 2.0), (0, 0.03, 1.0), "#3E6FB0", 0.03, parent=dad.hip, name="dad_robeback")])
    mom = Blox("mom", skin="light", shirt="#2A9D8F", pants="#5A3A6A", shoes="#F4F4F2", arms="#2A9D8F", hair=("long", "#8B4A2B"),
               extras=[("hands",), ("stripe", "#F4E3C8")], face="happy")
    cousin = Townie(7, name="cousin", party=False, scale=0.82)
    cousin._extra("stripe", "#F4F4F2")
    sis = Sister("sis", pajamas=True)
    dog = Dog("dog")
    D.update(toby=toby, gma=gma, dad=dad, mom=mom, cousin=cousin, sis=sis, dog=dog)
    D["cast"] = [toby, gma, dad, mom, cousin, sis]
    D["defface"] = {"toby": "neutral", "gma": "smug", "dad": "happy", "mom": "happy", "cousin": "happy", "sis": "laugh"}
    D["scale0"] = {c.name: c.root.scale[0] for c in D["cast"]}


# =============================================================================== per-frame reset
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.root.parent = None
        c.root.rotation_mode = 'XYZ'
        c.root.location = (3000 + i * 30, 3000, 0); c.root.rotation_euler = (0, 0, 0)
        s0 = D["scale0"][c.name]; c.root.scale = (s0, s0, s0)
        c.pose()
        c.face(D["defface"].get(c.name, "neutral"))
        show(c.root, True)
    for o in D["dad_robe"]: o.hide_render = True
    D["dog"].at(3200, 3000, 0); D["dog"].pose(); D["dog"].root.scale = (1, 1, 1)
    for k in D["props"]:
        o = D[k]; o.parent = None; o.scale = (1, 1, 1); o.location = (0, 0, -90); show(o, False)
        o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, 0)
    for o in D["glints"]:
        o.hide_render = True; o.location = (0, 0, -90); o.scale = (1, 1, 1)
    for l in D["rims"]:
        l.data.energy = 0; l.location = (0, 0, -50)
    for o in D["steam"] + D["drops"]:
        o.hide_render = True; o.location = (0, 0, -90)
    for (o, v, ph) in D["paper"] + D["conf"]:
        o.hide_render = True; o.location = (0, 0, -90)
    D["book"].location = D["BOOK"]; D["book"].rotation_euler = (0, 0, 0)
    D["fg"].hide_render = True; D["fg"].parent = None; D["fg"].location = (0, 0, -90)
    D["rugflap"].rotation_euler = (0, 0, 0)
    D["fdoor"].rotation_euler = (0, 0, 0)
    D["fridge_light"].data.energy = 0
    for o in D["cushions"]: o.location.z = COUCH_SEAT - 0.12; o.rotation_euler = (0, 0, 0)
    D["shade"].rotation_euler = (0, 0, 0)
    D["warm"].data.energy = 0; D["warm"].location = (0, 0, -60)
    D.update(tgt=None, keyp_override=None, room="LIV", ex_add=0.0, gi=0, ri=0, fxq=[])
    setmood("liv")


def place(key, loc, rot=(0, 0, 0), parent=None, scale=None):
    o = D[key]; show(o, True); o.parent = parent; o.location = Vector(loc)
    o.rotation_mode = 'XYZ'; o.rotation_euler = Euler(rot)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o


# =============================================================================== pickle FX: rim light + star glint
def rim(S, P, power=90.0, back=1.1, up=0.8):
    """Queue a white rim light behind the pickle (placed after the camera is set: apply_fx)."""
    D["fxq"].append(("rim", (Vector(P), power, back, up)))


def _rim(S, P, power=90.0, back=1.1, up=0.8):
    """White rim light behind the pickle (as seen from the camera) so it pops off the dark-green tree."""
    if D["ri"] >= len(D["rims"]): return
    l = D["rims"][D["ri"]]; D["ri"] += 1
    cpos = campos(S)
    d = (Vector(P) - cpos); d.z = 0
    if d.length < 1e-3: d = Vector((0, 1, 0))
    d.normalize()
    side = Vector((-d.y, d.x, 0))
    l.location = Vector(P) + d * back + Vector((0, 0, up)) + side * 0.35
    l.data.energy = power


def glint(S, t, t0, P, size=0.55, dur=0.18, twinkle=True, toward=0.45, off=(0.22, 0.28)):
    """Queue a star glint (placed after the camera is set: apply_fx)."""
    D["fxq"].append(("glint", (t, t0, Vector(P), size, dur, twinkle, toward, off)))


def apply_fx(S):
    for kind, a in D["fxq"]:
        if kind == "rim": _rim(S, *a)
        else: _glint(S, *a)
    D["fxq"] = []


def _glint(S, t, t0, P, size=0.55, dur=0.18, twinkle=True, toward=0.45, off=(0.22, 0.28)):
    """Star glint: pops at t0 (back-ease), then twinkles. Billboard facing the camera, offset up-left on screen."""
    if t < t0 or D["gi"] >= len(D["glints"]): return
    o = D["glints"][D["gi"]]; D["gi"] += 1
    cpos = campos(S)
    f = (cpos - Vector(P)); dist = f.length
    if dist < 1e-3: return
    f.normalize()
    M = S.camera.matrix_basis.to_3x3()
    right = M @ Vector((1, 0, 0)); up = M @ Vector((0, 1, 0))
    k = dist / 6.0
    o.hide_render = False
    o.location = Vector(P) + f * min(toward, dist * 0.3) + (-right * off[0] + up * off[1]) * max(0.5, min(1.4, k))
    u = (t - t0) / dur
    s = size * (back(u) if u < 1 else 1.0) * max(0.45, min(1.6, k))
    if twinkle and u >= 1: s *= 0.82 + 0.18 * math.sin((t - t0) * 17.0)
    q = f.to_track_quat('Z', 'Y')
    q = q @ Quaternion((0, 0, 1), 0.35 * math.sin((t - t0) * 3.0))
    o.rotation_quaternion = q
    o.scale = (max(0.01, s),) * 3


def pickle_at(S, t, key, P, rot=(0, 0, 0), g0=None, rimp=90.0, gsize=0.55, sway=True, scale=None):
    """Show a pickle (ornament or real) at P with its rim light + glint (glint pops at g0)."""
    rz = rot
    if sway and key == "orn":
        rz = (rot[0] + 0.05 * math.sin(t * 2.3), rot[1] + 0.06 * math.sin(t * 1.7 + 1), rot[2])
    o = place(key, P, rz, scale=scale)
    c = Vector(P)
    if key == "orn":
        c = o.matrix_basis @ Vector((0, 0, -OC)) if o.parent is None else c
    if rimp > 0: rim(S, c, rimp)
    if g0 is not None: glint(S, t, g0, c, gsize)
    return o


def orn_by_center(c, rot=(0, 0, 0), scale=1.0):
    """Place the ornament so its BODY centre is at c (any rotation)."""
    Rm = Euler(rot).to_matrix()
    return place("orn", Vector(c) + Rm @ Vector((0, 0, OC * scale)), rot, scale=scale)


def orn_center(P):
    return Vector(P) + Vector((0, 0, -OC))


def steam(t, top):
    for i, o in enumerate(D["steam"]):
        u = (t * 0.55 + i / 3.0) % 1.0
        o.hide_render = False
        o.location = Vector(top) + Vector((0.12 * math.sin(t * 2 + i * 2), 0.08 * math.cos(t * 1.7 + i), 0.15 + 1.1 * u))
        k = 0.7 + 0.8 * u - 1.2 * max(0, u - 0.6)
        o.scale = (max(0.05, k),) * 3


def hold_mug(c, side="R", fwd=55, sip=0.0, t=0.0, steam_on=True):
    sh = c.shR if side == "R" else c.shL
    f = lerp(fwd, 128, sip)
    sh.rotation_euler = (math.radians(-f), math.radians(-6 if side == "R" else 6), 0)
    h = hand_c(c, side, 1.95)
    yaw = c.root.rotation_euler.z
    o = place("mug", h + Vector((0, 0, -0.36)), (0, 0, yaw + (math.pi if side == "L" else 0) - math.pi / 2), scale=c.root.scale[0])
    if steam_on and sip < 0.3: steam(t, o.location + Vector((0, 0, 0.78)))
    return o.location


def mug_on_table():
    place("mug", (D["SIDE"].x + 0.3, D["SIDE"].y - 0.2, D["SIDE_Z"]), (0, 0, 0.6))


def hold_prop(key, c, side="R", along=2.05, rot=None, off=(0, 0, 0), scale=None):
    h = hand_c(c, side, along)
    yaw = c.root.rotation_euler.z
    o = place(key, h + Vector(off), rot if rot is not None else (0, 0, yaw), scale=scale)
    return o


# =============================================================================== people poses used in several shots
def gma_chair(t, face="smug", mug=True, sip=0.0, head=None, seed=7):
    g = D["gma"]
    p = arm_pt(0.0, -0.15)
    sit_on(g, p.x, p.y, ARM_YAW, ARM_SEAT, armL=(28, 6), armR=(30, 6), legL=84, legR=84)
    g.pose(armL=(26, 8), armR=(30, 6), legL=84, legR=84, head=(3 * math.sin(t * 0.9 + seed), 4 + 2 * math.sin(t * 1.3), 0),
           bob=0.02 * math.sin(t * 2.0))
    if head: set_head(g, *head)
    g.face(face)
    if mug: hold_mug(g, "R", 52, sip, t)
    return g


def toby_couch(t, slump=1.0, face="neutral", head=(0, 0, 0)):
    c = D["toby"]
    p = couch_pt(2.25, -0.3)
    sit_on(c, p.x, p.y, COUCH_YAW, COUCH_SEAT, legL=84, legR=84, armL=(8, 14), armR=(8, 14), lean=-10 * slump, head=head)
    c.root.location.z -= 0.25 * slump
    c.face(face)
    return c


def family_tree(t, who=("dad", "mom", "sis", "cousin"), faces=None, watch=None):
    """The family standing around the front of the tree (wide shots); watch = turn toward that point (camera side)."""
    P = {"dad": (pol(-50, 9.2), 1), "mom": (pol(12, 8.4), 2), "sis": (pol(-70, 8.0), 3), "cousin": (pol(-8, 10.6), 4)}
    for k in who:
        c = D[k]; p, sd = P[k]
        y = yaw_to(p.x, p.y, TREE.x, TREE.y - 1.0)
        if watch is not None: y = yaw_mix(y, yaw_to(p.x, p.y, watch.x, watch.y), 0.75)
        stand(c, p.x, p.y, y, (faces or {}).get(k), t, sd, 0.3)


def dog_at(x, y, yaw=0, sit=0.0, head=(0, 0), t=0.0, eyes="open", wag=True, mouth=0.0, scale=1.0):
    d = D["dog"]; d.root.scale = (scale,) * 3; d.at(x, y, yaw)
    d.pose(head=head, tail=(25 * math.sin(t * 12) if wag else 0), ears=6 * math.sin(t * 3), sit=sit, eyes=eyes, mouth=mouth)
    return d


def dog_mouth(d):
    return d.headpiv.matrix_world @ Vector((0, -1.45, 0.05))


def dog_mouth_c(d):
    m = d.root.matrix_basis @ d.body.matrix_basis @ d.neck.matrix_basis @ d.headpiv.matrix_basis
    return m @ Vector((0, -1.42, 0.0))


def dog_head_top(d):
    m = d.root.matrix_basis @ d.body.matrix_basis @ d.neck.matrix_basis @ d.headpiv.matrix_basis
    return m @ Vector((0, -0.35, 0.9))


def cheer(c, t, seed=0, k=1.0, face="laugh"):
    s = math.sin(t * 9 + seed)
    c.pose(armL=(150 + 20 * s * k, 30), armR=(150 - 20 * s * k, 30), head=(0, -10, 0), bob=0.12 * abs(s) * k)
    c.face(face)


def clap(c, t, seed=0, face="happy", fwd=70):
    s = math.sin(t * 16 + seed)
    c.pose(armL=(fwd, -18 - 14 * s), armR=(fwd, -18 - 14 * s), head=(0, -4, 0), bob=0.03 * abs(s))
    c.face(face)


# =============================================================================== the SHOTS
def make_shots(S):
    T = D["T"]; sp = T["span"]
    shots = []
    toby, gma, dad, mom, cousin, sis, dog = (D[k] for k in ("toby", "gma", "dad", "mom", "cousin", "sis", "dog"))

    def shot(t0, fn, place_, desc, kind="std", people=1, cu=False):
        shots.append((t0, fn, place_, desc, kind, people, cu))

    def W(b, i):
        return T[b][i]

    Y = {k: T[k] for k in ("refrain1", "refrain2", "refrain3", "refrain4", "refrain5")}

    def rcuts(k):
        y = Y[k]
        return [min(sp[k][0], y[0] - 0.03)] + [y[i] - 0.03 for i in range(1, 5)]

    # ---------------------------------------------------------------- hiding spots
    PK0 = hang(PHI0 + 14, 5.95)                      # the hook pickle: right next to Toby's search spot
    PKL = hang(PHI0 - 6, 3.85)                       # refrain-1 spot (low enough for the dog + a toddler)
    PK4 = hang(-122, 3.85)                           # refrain 4: a low branch at the back-left (Grandma's side)
    DEC = {"dec_bulb": hang(-40, 5.95), "dec_tinsel": hang(-58, 5.95), "dec_ball": hang(-18, 5.95), "dec_bow": hang(-30, 7.95)}
    D["PK0"] = PK0

    # ---------------------------------------------------------------- Toby at the tree (search pose)

    def toby_search(t, sc=1.0, face="neutral", phi=PHI0, rad=5.55, scan=True, reach=True, look=None):
        p = pol(phi, rad * (1.0 if sc >= 1 else 1.0))
        put(toby, p.x, p.y, yaw_to(p.x, p.y, TREE.x, TREE.y), scale=sc)
        hy = (22 * math.sin(t * 2.3) - 6) if scan else 0
        toby.pose(armL=(78, 14), armR=(98 + 6 * math.sin(t * 3.1), 10), lean=10, head=(hy, -10, 0), bob=0.02 * math.sin(t * 5))
        if look is not None: look_head(toby, look)
        toby.face(face)

    def treecam_at(phi, z, out=0.3):
        return pol(phi, Rmax(z - 0.35, z + 0.2) + out, z)

    # ================= HOOK
    t_pk = W("hook", 6) - 0.06                       # 'pickle' pops
    t_nv = W("hook", 10) - 0.1                       # 'I never find it.'

    F0C = treecam_at(PHI0 + 4, 5.5, 0.25)                  # frame-0 camera (inside the tree, under a ledge)
    TB0 = pol(PHI0, 6.4)                                   # Toby's spot (peering in from a foot away)
    f0d = Vector((TB0.x - F0C.x, TB0.y - F0C.y, 0)).normalized()

    def scr(ang, dist):
        """Floor point at a horizontal screen angle (deg, + = image right) and distance from the frame-0 camera."""
        a = math.radians(-ang)
        d = Vector((f0d.x * math.cos(a) - f0d.y * math.sin(a), f0d.x * math.sin(a) + f0d.y * math.cos(a), 0))
        return Vector((F0C.x, F0C.y, 0)) + d * dist

    def hook_family(t, gface="smug", flick=None):
        # the family hunting, all looking at the tree (faces to camera); Sister watches GRANDMA (the clue)
        gma_chair(t, gface)
        p = scr(-15, 7.4); stand(dad, p.x, p.y, yaw_to(p.x, p.y, F0C.x, F0C.y) + 8, "curious", t, 1, 0.2)
        dad.pose(armL=(20, 8), armR=(128, -38), head=(0, -14, 0), lean=4); dad.face("curious")
        p = scr(10, 5.0); stand(cousin, p.x, p.y, yaw_to(p.x, p.y, F0C.x, F0C.y) - 10, "curious", t, 4, 0.2, z=0.12 + 0.06 * math.sin(t * 6))
        cousin.pose(armL=(155, 14), armR=(30, 10), head=(0, -24, 0))
        p = scr(-5, 10.2); stand(sis, p.x, p.y, yaw_to(p.x, p.y, ARM.x, ARM.y), "happy", t, 3, 0.2)
        look_head(sis, gma.head_pos())
        p = scr(-21, 5.4); dog_at(p.x, p.y, yaw_to(p.x, p.y, F0C.x, F0C.y) + 30, 0.0, (0, 28), t)
        if flick is not None:
            k = flick
            if k > 0.01:
                yy, pp, _ = head_to(gma, F0C, 0.55 * k)
                set_head(gma, yy, pp)
                gma.face("knowingL" if k > 0.3 else gface)

    def flick_k(t, t0, dur=0.7):
        u = (t - t0) / dur
        return math.sin(math.pi * clamp(u)) if 0 <= u <= 1 else 0.0

    def frame0(S, t):
        setmood("liv")
        toby_search(t, rad=6.4, look=F0C + Vector((0.6 * math.sin(t * 2.2), 0, 1.2 + 0.4 * math.sin(t * 1.3))))
        hook_family(t, flick=flick_k(t, 0.85, 0.75))
        pickle_at(S, t, "orn", PK0, g0=-1.0, rimp=110, gsize=0.4)
        hp = toby.head_pos()
        g = hp + Vector((0, 0, 0.9)) + (Vector((ARM.x, ARM.y, 4.0)) - hp) * 0.12
        cam(S, t, 0.0, t_pk, F0C, F0C + (hp - F0C) * 0.08, g, g + Vector((0, 0, -0.1)), lens=19, k=0.5)
        fg_on(S, 19)

    shot(0.0, frame0, "A", "FRAME 0 (the pickle's-eye view from inside the decorated tree): branch tufts, lights and a red bauble frame Toby's face, peering in, eyes scanning, flat face; behind him Dad (hand on chin) and the cousin on tiptoes hunting, Sister watching GRANDMA; Grandma in her armchair with her mug - her eyes flick toward us (= the pickle's hiding spot) once at 0.9-1.6 s (knowing side-eye); snowy window, lamp, bookshelf", people=4)

    def hook2(S, t):
        setmood("liv")
        c = orn_center(PK0)
        # Toby stands right in front of the pickle, his back to it, staring the OTHER way (flat face)
        p = pol(PHI0 + 14 - 13, 5.7)
        od1 = outdir(PHI0 + 1)
        put(toby, p.x, p.y, math.degrees(math.atan2(od1.x, -od1.y)) + 8)
        toby.idle(t, 2, 0.15, armL=(6, 4), armR=(6, 4))
        set_head(toby, -26 + 4 * math.sin(t * 1.8), -6)
        toby.face("neutral" if t < t_nv else "neutral")
        hook_family(t, flick=None)
        pickle_at(S, t, "orn", PK0, g0=t_pk + 0.06, rimp=130, gsize=0.5)
        od = outdir(PHI0 + 14); sd = Vector((-od.y, od.x, 0))
        hp = toby.head_pos()
        if t < t_nv - 0.4:
            whipzoom(S, t, t_pk, c + od * 2.9 + sd * 0.5 + Vector((0, 0, 0.35)) + od * 0.05 * (t - t_pk), c, lens=26, k0=0.4, from_dir=(0.5, -0.5, 0.3))
        else:
            mid = c.lerp(hp, 0.5) + Vector((0, 0, 0.2))
            cam(S, t, t_nv - 0.4, sp["hook"][1], c + od * 2.9 + sd * 0.5 + Vector((0, 0, 0.35)), mid + od * 5.6 + sd * 0.6 + Vector((0, 0, 1.0)),
                c, mid + Vector((0, 0, -0.5)), lens=26, lens1=23, k=0.3)

    shot(t_pk, hook2, "A", "'...one PICKLE in the tree. I never find it.': whip-zoom (outside) onto the shiny lime pickle against the dark-green tree (rim light, glint pops on PICKLE!), hold; on 'I never find it.' a slow pull back - Toby stands right in front of it, the pickle inches behind his head, staring the other way, flat face", people=1, cu=True)

    # ================= REFRAIN 1: five past Christmases, flip-book (same tree's-eye framing on the low spot)
    r1t = rcuts("refrain1")
    TSC = (1.0, 0.92, 0.84, 0.76, 0.68)

    R1C = pol(-62, 14.6, 5.2); R1G = pol(-61, 7.4, 3.9)

    def r1_fn(i):
        def f(S, t):
            setmood("liv")
            sc = TSC[i]
            gp = pol(-77, 8.0)                            # the winner (left), Toby (right) - both face the room
            tp = pol(-45, 7.6)
            stand(toby, tp.x, tp.y, yaw_to(tp.x, tp.y, R1C.x, R1C.y) - 25, "neutral", t, 2, 0.05, scale=sc)
            if i in (0, 4):
                w = dad; stand(dad, gp.x, gp.y, yaw_to(gp.x, gp.y, R1C.x, R1C.y) + 15, "grin", t, 1, 0.05)
            elif i == 1:
                w = cousin; stand(cousin, gp.x, gp.y, yaw_to(gp.x, gp.y, R1C.x, R1C.y) + 15, "grin", t, 4, 0.05)
            elif i == 3:
                w = sis; stand(sis, gp.x, gp.y, yaw_to(gp.x, gp.y, R1C.x, R1C.y) + 15, "laugh", t, 3, 0.05, scale=0.56)
            else:
                w = None
            if w is not None:
                hp_ = w.head_pos()
                tw_ = Vector((tp.x - gp.x, tp.y - gp.y, 0)).normalized()
                c = hp_ + tw_ * 0.9 + Vector((0, 0, 1.35 * w.root.scale[0]))
                aim_arm(w, "L", c + Vector((0, 0, 0.35)))
                pickle_at(S, t, "orn", c + Vector((0, 0, OC)), (0, 0, 0), r1t[i] + 0.05, 130, 0.5)
            else:                                         # the dog, pickle gently in his mouth, tail wagging
                d = dog_at(gp.x, gp.y, yaw_to(gp.x, gp.y, R1C.x, R1C.y) + 15, 1.0, (0, -12), t, mouth=0.3)
                c = dog_mouth_c(d)
                orn_by_center(c + Vector((0, 0, 0.05)), (math.pi / 2, 0, d.root.rotation_euler.z + math.pi / 2))
                rim(S, c, 120); glint(S, t, r1t[i] + 0.05, c, 0.45)
            aim_arm(toby, "R", c + Vector((0, 0, -1.6 * sc)))
            look_head(toby, c, 0.45)
            whipzoom(S, t, r1t[i], R1C, R1G, lens=24, k0=0.55, from_dir=(0.5 * (-1) ** i, -0.4, 0.3), roll=6 * (-1) ** i)
        return f

    for i in range(5):
        shot(r1t[i], r1_fn(i), "A", f"REFRAIN 1 (PICKLE {i + 1}): flip-book whip-zoom (same framing), a past Christmas in front of the tree - " +
             ("Dad", "the cousin", "the DOG (in his mouth)", "a toddler (Sister, younger)", "Dad again")[i] +
             f" holds up the glinting pickle, Toby's hand a split second late; Toby {('', 'a bit smaller', 'smaller', 'small', 'tiny')[i]}, flat face", "refrain", people=2 if i != 2 else 1)

    # ================= LOST: the trophy cushion -> Dad / cousin / dog
    t_dad = W("lost", 9) - 0.05                       # 'My cousin.'
    t_dog = W("lost", 11) - 0.05                      # 'The dog.'
    t_lift = W("lost", 8) - 0.12                      # 'Dad.'
    SC = Vector((STOOL.x, STOOL.y, D["STOOL_Z"]))

    def trophy_toby(t, sc=1.0):
        p = STOOL + Vector((3.9, 0.5))
        stand(toby, p.x, p.y, yaw_mix(yaw_to(p.x, p.y, STOOL.x + 6.0, STOOL.y - 8.0), yaw_to(p.x, p.y, STOOL.x, STOOL.y), 0.3), "neutral", t, 2, 0.2, scale=sc)
        look_head(toby, SC + Vector((0, 0, 2.5)), 0.8)

    def lost1(S, t):
        setmood("liv")
        trophy_toby(t)
        gma_chair(t)
        # Mom sets the extra present on the cushion; the pickle lies beside it
        pm = STOOL + Vector((-3.0, -1.7))
        u = ease(ramp(t, sp["lost"][0] + 0.05, W("lost", 3) + 0.2))
        stand(mom, pm.x, pm.y, yaw_to(pm.x, pm.y, STOOL.x, STOOL.y), "happy", t, 5, 0.2)
        pres = (SC + Vector((-1.6, -0.5, 2.0))).lerp(SC + Vector((-0.35, 0.05, 0.0)), u)
        lift = ease(ramp(t, t_lift, t_lift + 0.35))
        pd = STOOL + Vector((-0.8, 2.8))
        stand(dad, pd.x, pd.y, yaw_to(pd.x, pd.y, STOOL.x, STOOL.y - 6) , "happy", t, 1, 0.2)
        if lift > 0:
            dad.face("grin")
            arm_set(dad, "L", lerp(40, 168, lift), 4); arm_set(dad, "R", lerp(40, 168, lift), 4)
            place("present", hand_c(dad, "L", 2.0) + Vector((0, 0, -0.1)), (0, 0, 0.3))
            hc = hand_c(dad, "R", 2.0)
            o = place("orn", hc + Vector((0, 0, 0.45)), (0, 0, 0))
            rim(S, hc + Vector((0, 0, -0.9)), 110); glint(S, t, t_lift + 0.3, hc + Vector((0, 0, -0.9)), 0.5)
            aim_arm(mom, "R", mom.head_pos() + Vector((0.6, -1.0, -2.0)))
            clap(mom, t, 2)
        else:
            place("present", pres, (0, 0, 0.3))
            if u < 1:
                aim_arm(mom, "L", pres + Vector((0, 0, 0.6))); aim_arm(mom, "R", pres + Vector((0.3, 0, 0.6)))
            o = place("orn", SC + Vector((0.75, -0.25, 0.32)), (math.pi / 2, 0, 0.5))
            c = SC + Vector((0.75, -0.25, 0.32)) + Vector((0, 0, 0))
            oc = o.matrix_basis @ Vector((0, 0, -OC))
            rim(S, oc, 100); glint(S, t, sp["lost"][0] + 0.3, oc, 0.45)
        cam(S, t, sp["lost"][0], t_dad, SC + Vector((3.0, -4.4, 2.6)), SC + Vector((4.4, -6.4, 4.6)),
            SC + Vector((0.2, 0, 0.6)), SC + Vector((0.2, 1.2, 3.2)), lens=24, lens1=22, k=0.4)

    shot(sp["lost"][0], lost1, "A", "'Finder gets an extra present. I lost to Dad.': low on the red footstool by the tree - Mom sets the little EXTRA PRESENT (gold bow) on the cushion beside the glinting pickle like a trophy; slow pull back + rise; on 'Dad.' Dad lifts present + pickle high, proud; Toby beside, flat face; Grandma in her armchair", people=4)

    def winner_frame(S, t, t0):
        cam(S, t, t0, t0 + 1.2, SC + Vector((4.4, -6.4, 4.6)), SC + Vector((4.2, -6.1, 4.55)),
            SC + Vector((0.2, 1.2, 3.2)), SC + Vector((0.2, 1.2, 3.15)), lens=22)

    def lost2(S, t):
        setmood("liv")
        trophy_toby(t, 0.9)
        gma_chair(t)
        pd = STOOL + Vector((0.1, 2.2))
        stand(cousin, pd.x, pd.y, yaw_to(pd.x, pd.y, STOOL.x, STOOL.y - 6), "grin", t, 4, 0.2)
        arm_set(cousin, "L", 168, 4); arm_set(cousin, "R", 168, 4)
        place("present", hand_c(cousin, "L", 2.0) + Vector((0, 0, -0.1)), (0, 0, 0.3), scale=0.85)
        hc = hand_c(cousin, "R", 2.0)
        place("orn", hc + Vector((0, 0, 0.4)), (0, 0, 0), scale=0.9)
        rim(S, hc + Vector((0, 0, -0.85)), 110); glint(S, t, t_dad + 0.05, hc + Vector((0, 0, -0.85)), 0.45)
        winner_frame(S, t, t_dad)

    shot(t_dad, lost2, "A", "'My cousin.': match cut, same framing - the cousin (ginger, blue PJs) holds the present + pickle up; Toby (a bit smaller, a year earlier) beside, flat face", people=3)

    def lost3(S, t):
        setmood("liv")
        trophy_toby(t, 0.82)
        gma_chair(t)
        d = dog_at(STOOL.x + 0.1, STOOL.y + 1.6, yaw_to(STOOL.x, STOOL.y + 1.6, STOOL.x - 1.0, STOOL.y - 6), 1.0, (0, -8), t)
        place("dogbow", dog_head_top(d) + Vector((0, 0, 0.12)), (0, 0, d.root.rotation_euler.z))
        m = dog_mouth_c(d)
        orn_by_center(m + Vector((0, 0, 0.05)), (math.pi / 2, 0, d.root.rotation_euler.z + math.pi / 2))
        rim(S, m, 100); glint(S, t, t_dog + 0.05, m, 0.42)
        fp = d.root.location + Vector((0.0, -1.9, 0.0))
        place("present", fp, (0, 0, 0.3), scale=0.8)
        winner_frame(S, t, t_dog)

    shot(t_dog, lost3, "A", "'The dog.': same framing - the DOG sits proudly with a gold bow on his head, the pickle in his mouth, the present between his paws; Toby (smaller) beside, flat face", people=2)

    # ================= TRAIN (kitchen): forks pickles out of a plain jar
    def train(S, t):
        setmood("kit"); D["room"] = "KIT"
        p = ISL + Vector((0.2, 2.6))
        stand(toby, p.x, p.y, 0, "neutral", t, 2, 0.15)
        J = Vector((ISL.x + 0.9, ISL.y - 0.2, D["ISLZ"]))
        place("jar", J, (0, 0, 0.3))
        set_head(toby, 0, 12 + nod(t, W("train", 4) - 0.05, 14, 0.4))
        cyc = ((t - sp["train"][0]) % 0.85) / 0.85
        dip = math.sin(math.pi * clamp(cyc / 0.5)) if cyc < 0.5 else 0.0
        up = ease(clamp((cyc - 0.45) / 0.4))
        tip = J + Vector((0, 0, 1.6)) + Vector((0, 0, -0.7 * dip)) + Vector((0.4, -0.6, 0.9)) * up
        aim_arm(toby, "R", tip + Vector((0.0, 0.0, 0.6)))
        hc = hand_c(toby, "R", 1.95)
        place("fork", hc, (0, 0, 0)); D["fork"].rotation_mode = 'QUATERNION'
        D["fork"].rotation_quaternion = (hc - tip).to_track_quat('Z', 'Y')
        D["fork"].rotation_mode = 'XYZ' if False else 'QUATERNION'
        if up > 0.05:
            pc = tip + (tip - hc).normalized() * 0.15
            place("pk0", pc, (0.3, 0.2, 0.4))
            rim(S, pc, 70); glint(S, t, sp["train"][0] + int((t - sp["train"][0]) / 0.85) * 0.85 + 0.55, pc, 0.4)
        arm_set(toby, "L", 40, 6)
        cam(S, t, sp["train"][0], sp["refrain2"][0], Vector((ISL.x - 2.0, ISL.y - 7.4, 6.6)), Vector((ISL.x - 1.4, ISL.y - 6.4, 6.4)),
            Vector((ISL.x + 0.4, ISL.y + 1.6, 4.4)), Vector((ISL.x + 0.4, ISL.y + 1.8, 4.5)), lens=24)

    shot(sp["train"][0], train, "B", "'So I hid pickles everywhere.': the KITCHEN - Toby at the island with a big plain glass jar of dill pickles (no label), forking pickles out one by one, each one glints; determined nod on 'everywhere'; snowy window, fridge, cookie jar behind", people=1)

    # ================= REFRAIN 2: the training hiding spots (pickle's-eye view each time)
    r2t = rcuts("refrain2")
    BK = D["BOOK"]

    def r2_fn(i):
        def f(S, t):
            u = clamp((t - r2t[i]) / 0.16)
            g0 = r2t[i] + 0.05
            if i == 0:                                    # behind a book on the shelf (the book is pulled out)
                setmood("liv")
                P = BK + Vector((0.15, -0.45, 0.6))
                D["book"].location = BK + Vector((0.6 * u, -1.3 * u, 0.1 * u)); D["book"].rotation_euler = (0, 0, 0.5 * u)
                pickle_at(S, t, "pk1", P, (math.pi / 2, 0, 0.6), g0, 160, 0.5)
                p = Vector((-9.6, 8.0))
                stand(toby, p.x, p.y, yaw_to(p.x, p.y, P.x, P.y), "neutral", t, 2, 0.1)
                aim_arm(toby, "R", P + Vector((0.3, -0.5, 0.3)))
                cp, lk = Vector((-6.4, 8.4, 8.6)), P.lerp(toby.head_pos(), 0.4)
            elif i == 1:                                  # the lampshade
                setmood("liv")
                L_ = D["LAMP"]
                P = Vector((L_.x + 0.1, L_.y - 0.2, 8.95))
                pickle_at(S, t, "pk2", P, (0.25, 0.2, 0.3), g0, 110, 0.45)
                p = Vector((L_.x + 2.2, L_.y - 0.2))
                stand(toby, p.x, p.y, yaw_to(p.x, p.y, L_.x, L_.y), "neutral", t, 2, 0.1)
                aim_arm(toby, "R", P + Vector((0.2, -0.2, 0.3)))
                set_head(toby, 0, -22)
                cp, lk = Vector((-8.6, 1.2, 9.6)), P.lerp(toby.head_pos(), 0.5)
            elif i == 2:                                  # under the rug corner
                setmood("liv")
                D["rugflap"].rotation_euler = (math.radians(-38 * u), math.radians(18 * u), 0)
                P = Vector((-7.0, -5.9, 0.35))
                pickle_at(S, t, "pk3", P, (0, math.pi / 2, 0.5), g0, 90, 0.4)
                p = Vector((-5.6, -3.6))
                kneel(toby, p.x, p.y, yaw_to(p.x, p.y, P.x, P.y), 24)
                aim_arm(toby, "R", P + Vector((0, 0, 0.3)))
                look_head(toby, P)
                toby.face("neutral")
                cp, lk = Vector((-7.9, -7.6, 1.0)), P.lerp(toby.head_pos(), 0.4)
            elif i == 3:                                  # fridge egg tray
                setmood("kit"); D["room"] = "KIT"
                D["fdoor"].rotation_euler = (0, 0, math.radians(100))
                D["fridge_light"].data.energy = 120
                FX0, FX1, FY0, FY1 = D["FRIDGE"]
                Pw = D["fdoor"].matrix_basis @ (D["EGG"] + Vector((0, -0.3, 0)))
                P = Pw
                pickle_at(S, t, "pk4", P, (math.pi / 2, 0, 0.0), g0, 100, 0.45)
                p = Vector((P.x - 3.2, P.y - 0.4))
                stand(toby, p.x, p.y, yaw_to(p.x, p.y, P.x, P.y), "neutral", t, 2, 0.1)
                aim_arm(toby, "R", P + Vector((0, 0, 0.3)))
                cp, lk = Vector((KX + 8.2, 0.6, 6.0)), P.lerp(toby.head_pos(), 0.5)
            else:                                         # the cookie jar
                setmood("kit"); D["room"] = "KIT"
                CJ = D["CJ"]
                P = CJ + Vector((0.0, -0.2, 0.8))
                pickle_at(S, t, "pk5", P, (0.5, 0.3, 0.0), g0, 100, 0.45)
                p = CJ + Vector((0.8, -3.4, 0))
                stand(toby, p.x, p.y, yaw_to(p.x, p.y, CJ.x, CJ.y), "neutral", t, 2, 0.1)
                aim_arm(toby, "R", CJ + Vector((0, 0, 2.2)))
                set_head(toby, 0, -18)
                cp, lk = Vector((KX - 1.0, 4.6, 7.0)), P.lerp(toby.head_pos(), 0.45)
            if i != 2: look_head(toby, cp, 0.8 * ease(ramp(t, r2t[i] + 0.06, r2t[i] + 0.16)) + 0.3)
            whipzoom(S, t, r2t[i], cp, lk, 22, 0.5, from_dir=(0.6 * (-1) ** i, 0, 0.3), roll=7 * (-1) ** i)
        return f

    R2D = ("behind a book on the living-room shelf (the book slides out)", "on top of the lampshade", "under the rug corner",
           "in the fridge's egg tray", "in the glass cookie jar")
    for i in range(5):
        shot(r2t[i], r2_fn(i), "A" if i < 3 else "B", f"REFRAIN 2 (PICKLE {i + 1}): whip-zoom search hit - a glinting pickle {R2D[i]}; Toby reaches for it, flat face", "refrain", people=1)

    # ================= FOUND: couch / shoe / cereal -> Dad found that one first
    t_shoe = W("found", 6) - 0.1
    t_cer = W("found", 9) - 0.1

    def couch_find(S, t):
        setmood("liv")
        gma_chair(t)
        cp = couch_pt(2.4, -0.1, COUCH_SEAT + 0.15)
        p = couch_pt(4.6, -2.8)
        stand(toby, p.x, p.y, yaw_to(p.x, p.y, cp.x, cp.y) - 20, "neutral", t, 2, 0.1)
        toby.pose(lean=14 * (1 - ease(ramp(t, W("found", 5), W("found", 5) + 0.3))), armL=(30, 10), head=(0, -12, 0))
        D["cushions"][1].location.z = COUCH_SEAT - 0.12 + 0.25 * ease(ramp(t, sp["found"][0], sp["found"][0] + 0.3))
        pull = ease(ramp(t, W("found", 4) - 0.25, W("found", 5) + 0.15))
        P = cp.lerp(cp + Vector((1.6, -0.4, 2.1)), pull)
        aim_arm(toby, "R", P + Vector((0, 0, 0.3)))
        if pull > 0.6: look_head(toby, Vector((-4.8, -4.2, 6.3)), 0.5)
        look_head(gma, toby.head_pos(), 0.6)
        pickle_at(S, t, "pk1", P, (0.4 * pull, 0.6 * pull + math.pi / 2 * (1 - pull), 0.3), W("found", 5) - 0.05, 90, 0.45)
        cam(S, t, sp["found"][0], t_shoe, Vector((-4.6, -4.6, 6.4)), Vector((-5.0, -3.8, 6.2)), Vector((-9.6, 4.6, 3.0)), Vector((-9.6, 4.6, 3.2)), lens=22)

    shot(sp["found"][0], couch_find, "A", "'I found one in the couch.': Toby lifts a couch cushion and pulls out a glinting pickle; Grandma in her armchair next to the couch watches over her mug", people=2)

    def shoe(S, t):
        setmood("liv")
        sp_ = D["SHOE"]
        p = sp_ + Vector((0.2, 2.6, 0))
        stand(toby, p.x, p.y, 180 + 10, "neutral", t, 2, 0.1)
        aim_arm(toby, "R", toby.head_pos() + Vector((0.6, -1.6, -0.4)))
        hc = hand_c(toby, "R", 2.0)
        place("shoe", hc + Vector((0, 0, 0.1)), (math.pi, 0, 0.3))
        drop = (t - (W("found", 8) - 0.12)) / 0.38
        P0 = hc + Vector((0, -0.2, -0.6))
        if drop < 0: P = P0
        else:
            P = P0 + Vector((0, -0.15 * clamp(drop), -(P0.z - 0.35) * clamp(drop) ** 2))
        pickle_at(S, t, "pk2", P, (math.pi / 2 * clamp(drop + 0.2), 0, 0.4), W("found", 8) + 0.15, 80, 0.4)
        set_head(toby, -10, 24)
        d = dog_at(sp_.x + 2.6, sp_.y + 3.4, yaw_to(sp_.x + 2.6, sp_.y + 3.4, P.x, P.y), 0.8, (0, 18 if drop > 0.6 else -10), t)
        cam(S, t, t_shoe, t_cer, sp_ + Vector((-4.6, 10.4, 6.6)), sp_ + Vector((-4.0, 9.6, 6.3)), sp_ + Vector((0.6, 1.6, 2.6)), sp_ + Vector((0.6, 1.6, 2.2)), lens=24)

    shot(t_shoe, shoe, "A", "'In my shoe.': by the front door (wreath) - Toby holds one sneaker upside down, a pickle drops out onto the mat; the dog watches it fall", people=1)

    def dad_table(t, lift=0.0, look=0.0):
        p = Vector((KTAB.x - 3.2, KTAB.y))
        sit_on(dad, p.x, p.y, 90, 1.8, legL=84, legR=84, armL=(55, 4), armR=(60, 4), head=(0, 10, 0))
        for o in D["dad_robe"]: o.hide_render = False
        dad.face("sleepy")
        return dad

    def cereal(S, t):
        setmood("kit"); D["room"] = "KIT"
        B = Vector((KTAB.x - 1.3, KTAB.y + 0.1, D["KTABZ"] - 0.15))
        place("bowl", B)
        place("cbox", B + Vector((0.9, 1.3, 0.0)), (0, 0, 0.3))
        dad_table(t)
        t_sp = W("dad", 0) + 0.05; t_up = W("dad", 2) - 0.1; t_look = W("dad", 3)
        dip = ease(ramp(t, t_sp, t_sp + 0.25)); up = ease(ramp(t, t_up, t_up + 0.3))
        sh = Vector((0, 0, 0))
        spoon_tip = B + Vector((0.0, 0, 0.55)) + Vector((-0.5, -0.2, 1.7)) * up + Vector((-0.5, 0, 0)) * (1 - dip)
        if t >= t_sp:
            aim_arm(dad, "R", spoon_tip + Vector((-0.9, 0, 0.35)))
            hc = hand_c(dad, "R", 1.9)
            D["spoon"].rotation_mode = 'QUATERNION'; show(D["spoon"], True); D["spoon"].parent = None
            D["spoon"].location = hc; D["spoon"].rotation_quaternion = (hc - spoon_tip).to_track_quat('Z', 'Y')
        if t < t_up:
            P = B + Vector((0.05, 0, 1.05))
            pickle_at(S, t, "pk3", P, (0.12, 0.1, 0), sp["found"][0] + 0.0 if False else t_cer + 0.15, 80, 0.4)
        else:
            P = spoon_tip + Vector((0, 0, 0.18))
            pickle_at(S, t, "pk3", P, (math.pi / 2, 0, 0.2), t_up + 0.25, 80, 0.45)
            for k, o in enumerate(D["drops"]):
                u = ((t - t_up) * 2.2 + k * 0.2) % 1.0
                o.hide_render = False; o.location = P + Vector((0.15 * (k - 2), 0, -0.2 - 1.2 * u))
        if t >= t_look:
            dad.face("shocked" if t < t_look + 0.6 else "curious")
            look_head(dad, P, 0.9)
        # Toby in the doorway, flat face
        dp = Vector((KIT[0] - 0.8, (D["KDOOR"][0] + D["KDOOR"][1]) / 2))
        stand(toby, dp.x, dp.y, yaw_to(dp.x, dp.y, dad.root.location.x, dad.root.location.y), "neutral", t, 2, 0.1)
        # camera: close on the bowl (periscope) -> pulls back to Dad + Toby in the doorway
        pb = ease(ramp(t, W("dad", 0) - 0.3, W("dad", 4)))
        p0 = B + Vector((2.0, -3.6, 2.2)); g0 = B + Vector((0, 0, 0.7))
        p1 = Vector((KTAB.x + 2.6, KTAB.y - 5.0, 6.0)); g1 = Vector((KTAB.x - 3.6, KTAB.y + 1.8, 4.2))
        C(S, p0.lerp(p1, pb) + Vector((0.1, 0.15, 0)) * (t - t_cer), g0.lerp(g1, pb), lerp(26, 22, pb))

    shot(t_cer, cereal, "B", "'In the cereal. Dad found that one first.': kitchen table, close on a bowl of plain cereal - a pickle sticks up out of the milk like a periscope; Dad (robe, sleepy) dips his spoon and lifts it out with the pickle lying on the spoon, milk dripping; he stares at it (shocked -> curious) as the camera pulls back; Toby in the doorway, flat face", people=2)

    # ================= MORNING: 'Year seven.' – the whole family, Toby cracks his knuckles
    def morning(S, t):
        setmood("liv")
        gma_chair(t)
        family_tree(t, faces={"dad": "happy", "mom": "happy", "sis": "laugh", "cousin": "grin"}, watch=Vector((11.4, -9.6)))
        d = dog_at(pol(-20, 9.4).x, pol(-20, 9.4).y, 160, 1.0, (0, 0), t)
        u = ease(ramp(t, sp["morning"][0], sp["morning"][0] + 0.7))
        p = pol(-28, lerp(6.8, 7.6, u))
        put(toby, p.x, p.y, yaw_to(p.x, p.y, 11.4, -9.6))
        if u < 1: toby.walk(u * 1.2, 0.6)
        else:
            s = math.sin(t * 22)
            toby.pose(armL=(70, -40 + 6 * s), armR=(70, -40 - 6 * s), head=(0, -6, 0))
        toby.face("neutral")
        cam(S, t, sp["morning"][0], sp["refrain3"][0], Vector((11.4, -9.6, 9.2)), Vector((10.6, -8.6, 8.8)), Vector((0.2, 3.4, 3.6)), Vector((0.6, 3.6, 3.6)), lens=20)

    shot(sp["morning"][0], morning, "A", "'Year seven.': CHRISTMAS MORNING wide - the whole family in pyjamas around the tree (Dad, Mom, cousin, Sister, the dog), Grandma in her armchair with her mug; Toby steps up to the tree and cracks his knuckles, determined", people=6)

    # ================= REFRAIN 3: four green decoys, then the pickle already in Sister's hand
    r3t = rcuts("refrain3")

    def r3_fn(i):
        keys = ("dec_bulb", "dec_tinsel", "dec_bow", "dec_ball")

        def f(S, t):
            setmood("liv")
            gma_chair(t)
            for k in keys: place(k, DEC[k])
            if i < 4:
                k = keys[i]; P = DEC[k]
                phi = math.degrees(math.atan2(P.x - TREE.x, -(P.y - TREE.y)))
                p = pol(phi + 24, Rmax(1.0, P.z) + 0.9)
                ctr = P + Vector((0, 0, -0.6 if k != "dec_ball" else -0.75))
                cpos = ctr.lerp(Vector((p.x, p.y, 4.6)), 0.4) + outdir(phi + 6) * 6.4 + Vector((0, 0, 0.8))
                put(toby, p.x, p.y, yaw_to(p.x, p.y, ctr.x, ctr.y), z=0.0)
                toby.pose(armR=(30, 10), lean=10)
                aim_arm(toby, "L", ctr + Vector((0, 0, -0.3)))
                look_head(toby, cpos, 0.5)
                toby.face("neutral")
                # Sister (behind Toby) is watching GRANDMA, not the tree - the honest clue (cut 4 especially)
                ps = pol(phi + 40, 11.0); stand(sis, ps.x, ps.y, yaw_to(ps.x, ps.y, ARM.x, ARM.y), "happy", t, 3, 0.2)
                look_head(sis, gma.head_pos())
                whipzoom(S, t, r3t[i], cpos, ctr.lerp(toby.head_pos(), 0.45), 24, 0.5, from_dir=(0.6 * (-1) ** i, -0.3, 0.3), roll=7 * (-1) ** i)
                if i == 3:
                    gma.face("knowingL"); look_head(gma, orn_center(PK4) if False else toby.head_pos(), 0.3)
            else:
                # the real pickle, already up in Sister's little raised hand (big glint); Toby mid-lunge beside her
                ps = pol(-70, 7.4)
                stand(sis, ps.x, ps.y, yaw_to(ps.x, ps.y, TREE.x - 6, TREE.y - 10), "laugh", t, 3, 0.2)
                arm_set(sis, "R", 175, 8)
                hc = hand_c(sis, "R", 2.0)
                pickle_at(S, t, "orn", hc + Vector((0, 0, 0.55)), (0, 0, 0), r3t[i] + 0.04, 130, 0.6)
                p = pol(-95, 6.6)
                put(toby, p.x, p.y, yaw_to(p.x, p.y, TREE.x, TREE.y))
                toby.pose(armL=(85, 10), armR=(105, 6), lean=14)
                toby.face("neutral")
                look_head(toby, toby.head_pos() + Vector((2, 2, 1)), 0.5)
                c = hc + Vector((0, 0, -0.85))
                whipzoom(S, t, r3t[i], c + Vector((2.6, -5.0, 0.6)), c.lerp(sis.head_pos(), 0.4) + Vector((0, 0, -0.2)), 22, 0.5, from_dir=(1, 0, 0.2), roll=-7)
        return f

    R3D = ("a green bulb", "green tinsel", "a green bow", "a green mirror bauble (Toby's own face in it)",
           "the REAL lime pickle with a big glint - already up in Sister's little raised hand; Toby mid-lunge beside her")
    for i in range(5):
        shot(r3t[i], r3_fn(i), "A", f"REFRAIN 3 (PICKLE {i + 1}): whip-zoom search hit - {R3D[i]}", "refrain", people=3 if i in (3, 4) else 2)

    # ================= SISTER: 'My sister found it in two seconds. She is six.'
    t_six = W("sister", 7) - 0.1

    def sister(S, t):
        setmood("liv")
        gma_chair(t)
        sitd = ease(ramp(t, t_six, t_six + 0.5))
        ps = pol(-46, 8.8)
        if sitd < 0.05:
            j = abs(math.sin(t * 7.5))
            stand(sis, ps.x, ps.y, yaw_to(ps.x, ps.y, 3.0, -10), "laugh", t, 3, 0.1, z=0.45 * j)
            arm_set(sis, "R", 175, 8); arm_set(sis, "L", 150, 20)
            hc = hand_c(sis, "R", 2.0)
            pickle_at(S, t, "orn", hc + Vector((0, 0, 0.55)), (0, 0, 0), sp["sister"][0] + 0.1, 120, 0.5)
        else:
            # sits down on the rug with the extra present to open it
            sit_on(sis, ps.x, ps.y, yaw_to(ps.x, ps.y, 3.0, -10), 0.0, legL=86, legR=86, armL=(60, -10), armR=(60, -10))
            sis.root.location.z = lerp(0.0, -1.3, sitd) * sis.root.scale[0] + 0.0
            sis.face("happy")
            place("present", hand_c(sis, "L", 1.6).lerp(hand_c(sis, "R", 1.6), 0.5) + Vector((0, 0, -0.55)), (0, 0, 0.3), scale=0.8)
        # Mom + Dad clap, the dog barks (jumps), cousin cheers
        pm = pol(-28, 10.4); stand(mom, pm.x, pm.y, yaw_to(pm.x, pm.y, ps.x, ps.y), "happy", t, 5, 0.1); clap(mom, t, 1)
        pd = pol(-8, 9.6); stand(dad, pd.x, pd.y, yaw_to(pd.x, pd.y, ps.x, ps.y), "happy", t, 1, 0.1); clap(dad, t, 2)
        dog_at(pol(-82, 10.2).x, pol(-82, 10.2).y, yaw_to(pol(-82, 10.2).x, pol(-82, 10.2).y, ps.x, ps.y), 0.0, (0, -10), t,
               mouth=0.5 * abs(math.sin(t * 9)))
        D["dog"].root.location.z = 0.35 * abs(math.sin(t * 6.0))
        # Toby still at the tree, one hand on a branch, flat face
        p = pol(PHI0 + 20, 5.3)
        put(toby, p.x, p.y, yaw_to(p.x, p.y, TREE.x, TREE.y) - 40)
        toby.pose(armR=(20, 6), head=(-35, 0, 0))
        aim_arm(toby, "R", pol(PHI0 + 20, 4.2, 4.6))
        look_head(toby, sis.head_pos(), 0.8)
        toby.face("neutral")
        cam(S, t, sp["sister"][0], sp["grandma"][0], Vector((-7.6, -9.6, 8.4)), Vector((-6.4, -8.0, 7.6)),
            Vector((-0.4, 1.8, 3.6)), Vector((-0.8, 1.4, 3.0)), lens=21, lens1=23, k=0.4)

    shot(sp["sister"][0], sister, "A", "'My sister found it in two seconds. She is six.': Sister holds the pickle up high, cheering and jumping; Mom and Dad clap, the dog barks and hops; on 'She is six.' she sits down on the rug with the extra present (gold bow); Toby still at the tree, one hand on a branch, flat face; Grandma in her armchair", people=5)

    # ================= GRANDMA: the turn (on HER face)
    t_mcu = W("said", 0) - 0.45                        # MCU starts 0.45 s before 'You look at the tree.'
    t_she = W("said", 5) - 0.12

    def gma_set_mug(t):
        put_k = ease(ramp(t, sp["grandma"][0] + 0.2, sp["grandma"][0] + 0.75))
        g = gma_chair(t, mug=put_k < 0.5)
        if put_k >= 0.5:
            mug_on_table()
            arm_set(g, "R", lerp(50, 30, put_k), lerp(30, 6, put_k))
        else:
            aim_arm(g, "R", Vector((D["SIDE"].x + 0.3, D["SIDE"].y - 0.2, D["SIDE_Z"] + 1.2)).lerp(g.head_pos() + Vector((1, -1, -2)), 1 - put_k * 1.6))
        return g

    def grandma1(S, t):
        setmood("liv")
        slump = ease(ramp(t, sp["grandma"][0], sp["grandma"][0] + 0.45))
        g = gma_set_mug(t)
        toby_couch(t, slump, "neutral")
        look_head(toby, gma.head_pos(), 0.6)
        g.face("smug")
        look_head(g, toby.head_pos(), 0.5)
        place("present", pol(-55, 8.0) + Vector((0, 0, 0.0)), (0, 0, 0.3), scale=0.8)
        a = arm_pt(-1.0, -1.0, 4.0)
        b = couch_pt(2.25, 0.0, 4.0)
        mid = a.lerp(b, 0.5)
        cam(S, t, sp["grandma"][0], t_mcu, Vector((-2.4, -1.6, 6.6)), Vector((-2.9, -0.8, 6.3)), mid + Vector((0.0, 0, -0.9)), mid + Vector((0.0, 0, -0.8)), lens=22)

    shot(sp["grandma"][0], grandma1, "A", "'Grandma hides it.': Toby slumps into the couch next to Grandma's armchair, flat face; Grandma sets her mug down on the side table and turns to him with her calm, knowing smile", people=2)

    def said(S, t):
        setmood("liv")
        g = gma_chair(t, "smug", mug=False)
        toby_couch(t, 1.0, "neutral")
        look_head(toby, gma.head_pos(), 0.6)
        mug_on_table()
        hp0 = g.head_pos()
        # 'You look at the tree.' -> a small nod toward the tree; 'She looks at me.' -> her eyes slide to Sister
        tnod = W("said", 3)
        n = nod(t, tnod - 0.1, 10, 0.5)
        yy, pp, _ = head_to(g, Vector((TREE.x, TREE.y, 6.0)), 0.25)
        set_head(g, yy * ease(ramp(t, tnod - 0.25, tnod + 0.1)) * (1 - ease(ramp(t, t_she - 0.3, t_she))), 4 + n)
        if t >= t_she - 0.1:
            g.face("knowing")
            ys, ps_, _ = head_to(g, sis.head_pos(), 0.22)
            set_head(g, ys * ease(ramp(t, t_she - 0.1, t_she + 0.25)), 4)
        # Sister happily unwrapping her present in the background
        ps = pol(-55, 8.0)
        sit_on(sis, ps.x, ps.y, yaw_to(ps.x, ps.y, 3.0, -10), 0.0, legL=86, legR=86, armL=(60, -10), armR=(60, -10))
        sis.root.location.z = -1.3 * sis.root.scale[0]
        sis.face("laugh")
        place("present", hand_c(sis, "L", 1.6).lerp(hand_c(sis, "R", 1.6), 0.5) + Vector((0, 0, -0.55)), (0, 0, 0.3), scale=0.8)
        # warm tree light on her face, slow drift in
        hp = g.head_pos()
        D["warm"].location = hp + Vector((3.0, -1.0, 1.5)); D["warm"].data.energy = 260
        f = g.face_dir(); f.z = 0; f.normalize()
        side = Vector((f.y, -f.x, 0))
        u = (t - t_mcu)
        p = hp0 + f * (5.2 - 0.25 * u) + side * 1.3 + Vector((0, 0, 0.45))
        C(S, p, hp0 + Vector((0, 0, -0.35)) + side * 0.35, 30)

    shot(t_mcu, said, "A", "THE TURN ON HER FACE: medium close-up of Grandma in the warm tree light, calm knowing smile held ~0.45 s; 'You look at the tree.' - a small nod toward the tree; 'She looks at me.' - her eyes slide (side-eye, knowing smirk) toward Sister, who is happily unwrapping her present in the background. She never points, never touches the tree", people=2, cu=True)

    # ================= EYES: 'Round two. I watched her eyes.'
    t_turn = W("eyes", 2) - 0.15

    TS = pol(-92, 6.0)                                   # Toby's stare-off spot: the tree right behind him
    GPOV = arm_pt(2.4, 0.5, 5.4)                         # Grandma's point of view (just over her chair's right arm)

    def eyes(S, t):
        setmood("liv")
        # Grandma walks back from the tree to her armchair (hands empty) during 'Round two.', then sits and sips
        back = 1.0                                       # (she already hid it; this is HER point of view)
        if back < 1:
            a = pol(-112, 7.0); b = arm_pt(0.6, -2.4)
            q = a.lerp(b, back)
            stand(gma, q.x, q.y, yaw_to(q.x, q.y, b.x, b.y), "smug", t, 7, 0.1)
            gma.walk(back * 2.2, 0.7)
            gma.face("smug")
        else:
            gma_chair(t, "smug", sip=0.6 * ease(ramp(t, W("eyes", 4), W("eyes", 5) + 0.2)))
            pass
        turn = ease(ramp(t, t_turn, t_turn + 0.45))
        yaw0 = yaw_to(TS.x, TS.y, TS.x - 2.0, TS.y - 10.0)  # facing the front wall, eyes covered
        yaw1 = yaw_to(TS.x, TS.y, ARM.x, ARM.y)
        put(toby, TS.x, TS.y, yaw_mix(yaw0, yaw_to(TS.x, TS.y, GPOV.x, GPOV.y), turn))
        if turn < 0.5:
            toby.pose(armL=(150, -40), armR=(150, -40), head=(0, 6, 0))
        else:
            toby.idle(t, 2, 0.08)
            look_head(toby, GPOV, 0.9)
        toby.face("neutral")
        if back >= 1: look_head(gma, toby.head_pos(), 0.4)
        ps = pol(-55, 8.0)
        sit_on(sis, ps.x, ps.y, yaw_to(ps.x, ps.y, 3.0, -10), 0.0, legL=86, legR=86, armL=(60, -10), armR=(60, -10))
        sis.root.location.z = -1.3 * sis.root.scale[0]
        sis.face("laugh")
        place("present", hand_c(sis, "L", 1.6).lerp(hand_c(sis, "R", 1.6), 0.5) + Vector((0, 0, -0.55)), (0, 0, 0.3), scale=0.8)
        cam(S, t, sp["eyes"][0], sp["refrain4"][0], GPOV + Vector((0.15, -0.1, 0)), GPOV, Vector((0.4, 4.6, 4.4)), Vector((-0.4, 4.9, 4.5)), lens=22)

    shot(sp["eyes"][0], eyes, "A", "'Round two. I watched her eyes.': GRANDMA'S POINT OF VIEW from her armchair - Toby by the tree, turned away with both hands over his eyes (she has already hidden it - we never see where); on 'I watched her eyes.' he turns around, his BACK to the tree, and stares straight at her (= into the lens), deadpan", people=1)

    # ================= REFRAIN 4: along Grandma's eye-line -> the low back branch -> Toby's hand -> held up
    r4t = rcuts("refrain4")
    c4 = orn_center(PK4)

    def r4_fn(i):
        def f(S, t):
            setmood("liv")
            g = gma_chair(t, "knowing" if i == 0 else "smug", mug=True)
            if i == 0:
                # ECU Grandma's eyes slide down and to the side (toward the low back branch)
                look_head(g, c4, 0.25)
                hp = g.head_pos()
                ff = g.face_dir(); ff.z = 0; ff.normalize()
                D["warm"].location = hp + Vector((2.5, -1.5, 1.2)); D["warm"].data.energy = 220
                whipzoom(S, t, r4t[0], hp + ff * 3.0 + Vector((0, 0, 0.25)), hp + Vector((0, 0, 0.05)), 32, 0.6, from_dir=(0, 0, 0.4), roll=5)
                toby_stare(t)
                pickle_at(S, t, "orn", PK4, rimp=0)
            elif i == 1:
                # whip across the room along her eye-line to the tree
                toby_stare(t)
                pickle_at(S, t, "orn", PK4, rimp=90, g0=r4t[1] + 0.12, gsize=0.35)
                hp = g.head_pos()
                u = eout(clamp((t - r4t[1]) / 0.17))
                p = hp + Vector((1.2, -1.2, 0.8))
                gg = (hp + Vector((2.0, -0.2, -0.4))).lerp(c4, u)
                C(S, p, gg, 20, -10 * (1 - u))
            elif i == 2:
                # a low branch at the back: tree's-eye, a faint glint between the needles
                toby_stare(t)
                pickle_at(S, t, "orn", PK4, rimp=110, g0=r4t[2] + 0.05, gsize=0.4)
                cp = treecam_at(-122 - 10, 3.5, 0.25)
                whipzoom(S, t, r4t[2], cp + outdir(-132) * 3.0 + Vector((0, 0, 0.8)), c4, 24, 0.5, from_dir=(-0.5, 0.5, 0.2), roll=6)
            else:
                # Toby's hand parts the needles - glint (cut 4); his hand closes on it, held up into the light (cut 5)
                p = pol(-122, 6.2)
                kneel(toby, p.x, p.y, yaw_to(p.x, p.y, TREE.x, TREE.y), 16)
                toby.face("neutral")
                if i == 3:
                    p2 = pol(-104, 6.3)
                    kneel(toby, p2.x, p2.y, yaw_to(p2.x, p2.y, c4.x, c4.y), 16)
                    aim_arm(toby, "L", c4 + Vector((0.0, 0.0, 0.35)))
                    aim_arm(toby, "R", c4 + Vector((0.3, 0.0, 1.0)))
                    pickle_at(S, t, "orn", PK4, rimp=130, g0=r4t[3] + 0.04, gsize=0.55)
                    look_head(toby, c4, 0.7)
                    cp = treecam_at(-122 - 10, 3.5, 0.25) + outdir(-132) * 3.0 + Vector((0, 0, 0.8))
                    whipzoom(S, t, r4t[3], cp, c4 + Vector((0.2, 0, 0.3)), 30, 0.6, from_dir=(0.5, -0.4, 0.2), roll=-6)
                else:
                    u = ease(ramp(t, r4t[4], r4t[4] + 0.45))
                    C5 = Vector((-5.4, 3.0, 6.0))
                    put(toby, p.x, p.y, yaw_mix(yaw_to(p.x, p.y, TREE.x, TREE.y), yaw_to(p.x, p.y, C5.x, C5.y), u), z=-1.42 * (1 - u))
                    if u < 1: toby.pose(legL=-82 * (1 - u), legR=-82 * (1 - u), lean=16 * (1 - u))
                    arm_set(toby, "R", lerp(90, 160, u), 12)
                    hc = hand_c(toby, "R", 2.0)
                    pickle_at(S, t, "orn", hc + Vector((0, 0, 0.62)), (0, 0, 0), r4t[4] + 0.08, 150, 0.75)
                    toby.face("neutral")
                    hp = toby.head_pos()
                    C(S, C5 + (hp - C5) * 0.12 * u, hp.lerp(hc, 0.4) + Vector((0, 0, 0.2)), 26)
        return f

    def toby_stare(t):
        p = TS
        put(toby, p.x, p.y, yaw_to(p.x, p.y, ARM.x, ARM.y))
        toby.idle(t, 2, 0.1); toby.face("neutral")
        look_head(toby, gma.head_pos(), 0.9)

    R4D = ("ECU Grandma's eyes slide down and to the side (knowing side-eye)", "whip across the room along her eye-line to the tree",
           "a low branch at the back-left - a faint glint between the needles", "Toby's hand parts the needles - GLINT (hand insert, same framing as cut 3)",
           "Toby's hand closes on the pickle and holds it up into the light (rim + big glint), he stands up and turns")
    for i in range(5):
        shot(r4t[i], r4_fn(i), "A", f"REFRAIN 4 (PICKLE {i + 1}): the eye-line - {R4D[i]}", "refrain", people=1, cu=(i == 0))

    # ================= FINALLY: 'I found it. Finally.'
    t_fin = W("finally", 3) - 0.1

    def finally_(S, t):
        setmood("liv")
        P0 = pol(-50, 7.0)
        stand(toby, P0.x, P0.y, yaw_to(P0.x, P0.y, 2.0, -10), "neutral", t, 2, 0.05)
        arm_set(toby, "R", 168, 10)
        hc = hand_c(toby, "R", 2.0)
        pickle_at(S, t, "orn", hc + Vector((0, 0, 0.6)), (0, 0, 0), sp["finally"][0] + 0.05, 140, 0.6)
        cheer_k = t >= t_fin
        ps = pol(-20, 9.0)
        stand(sis, ps.x, ps.y, yaw_to(ps.x, ps.y, P0.x, P0.y), "shocked", t, 3, 0.0)
        if cheer_k: sis.face("curious")
        pm = pol(2, 10.4); stand(mom, pm.x, pm.y, yaw_to(pm.x, pm.y, P0.x, P0.y), "shocked", t, 5, 0.0)
        pd = pol(-76, 10.6); stand(dad, pd.x, pd.y, yaw_to(pd.x, pd.y, P0.x, P0.y), "shocked", t, 1, 0.0)
        if cheer_k:
            cheer(mom, t, 1); cheer(dad, t, 2, face="grin")
        dg = pol(-5, 10.0)
        dog_at(dg.x, dg.y, yaw_to(dg.x, dg.y, P0.x, P0.y), 0.0 if not cheer_k else 1.0, (0, -14), t, eyes="wide" if not cheer_k else "open")
        g = gma_chair(t, "smug")
        set_head(g, 0, 4 + nod(t, t_fin + 0.15, 16, 0.5))
        if cheer_k:
            u = (t - t_fin) / 1.0
            confetti_at(D["conf"], P0 + Vector((0, 0, 9.0)), clamp(u), gravity=5.0)
        cam(S, t, sp["finally"][0], sp["present"][0], Vector((-1.6, -9.6, 7.4)), Vector((-1.2, -8.6, 7.0)), Vector((-0.4, 2.2, 4.6)), Vector((-0.4, 2.2, 4.4)), lens=20)

    shot(sp["finally"][0], finally_, "A", "'I found it. Finally.': Toby holds the pickle up high, flat face - the family freezes (Sister's jaw drops, Mom + Dad shocked, the dog's eyes go wide); on 'Finally.' Mom and Dad cheer, confetti falls (picture only), Grandma nods once", people=5)

    # ================= PRESENT: the extra present was pickles
    t_open = W("present", 4) - 0.15                    # 'pickles.'
    t_hug = W("present", 5) - 0.12                     # 'I love pickles.'

    def gift_pair(t):
        p = arm_pt(2.6, -4.2)
        stand(toby, p.x, p.y, yaw_to(p.x, p.y, ARM.x, ARM.y), "neutral", t, 2, 0.05)
        return p

    def present(S, t):
        setmood("liv")
        p = gift_pair(t)
        toby_yaw0 = math.degrees(toby.root.rotation_euler.z)
        g = gma_chair(t, "smug", mug=False)
        mug_on_table()
        hand = ease(ramp(t, sp["present"][0], sp["present"][0] + 0.55))
        mid = g.head_pos().lerp(toby.head_pos(), 0.5)
        G = Vector((mid.x, mid.y, 2.6))
        PC = mid + Vector((5.6, -6.6, 1.6))
        toby.root.rotation_euler.z = math.radians(yaw_mix(toby_yaw0, yaw_to(p.x, p.y, PC.x, PC.y), 0.8))
        if t >= t_open:
            tw = ease(ramp(t, t_open, t_open + 0.4))
            toby.root.rotation_euler.z = math.radians(yaw_mix(toby_yaw0, yaw_to(p.x, p.y, PC.x, PC.y), 0.75 * tw))
        if t < t_open:
            dd = Vector((toby.head_pos().x - g.head_pos().x, toby.head_pos().y - g.head_pos().y, 0)).normalized()
            sd_ = Vector((-dd.y, dd.x, 0))
            aim_arm(g, "R", G - dd * 0.75 - sd_ * 0.5 + Vector((0, 0, 0.6))); aim_arm(g, "L", G - dd * 0.75 + sd_ * 0.5 + Vector((0, 0, 0.6)))
            aim_arm(toby, "R", G + dd * 0.75 + sd_ * 0.5 + Vector((0, 0, 0.8))); aim_arm(toby, "L", G + dd * 0.75 - sd_ * 0.5 + Vector((0, 0, 0.8)))
            o = place("gift", G + Vector((0, 0, -0.9)), (0, 0, 0.4))
            if hand < 1: aim_arm(toby, "R", toby.head_pos() + Vector((0, -1, -2.5)))
        else:
            u = clamp((t - t_open) / 0.7)
            confetti_at(D["paper"], G + Vector((0, 0, 0.3)), u, gravity=6.0)
            jp = toby._chain(toby.root, toby.hip) @ Vector((0, -1.3, 0.1))
            place("bigjar", jp + Vector((0, 0, 0.5 * eout(u))), (0, 0, toby.root.rotation_euler.z), scale=0.8)
            G = jp + Vector((0, 0, 1.2))
            aim_arm(toby, "R", jp + Vector((0.8, 0, 1.2))); aim_arm(toby, "L", jp + Vector((-0.8, 0, 1.2)))
            arm_set(g, "R", 30, 6); arm_set(g, "L", 26, 8)
            jc = G + Vector((0, 0, 0.2))
            rim(S, jc, 120); glint(S, t, t_open + 0.2, jc + Vector((0.4, 0, 0.6)), 0.6)
        if t < t_open: look_head(toby, G + Vector((0, 0, 0.5)), 0.3)
        else: look_head(toby, PC, 0.6)
        look_head(g, toby.head_pos(), 0.5)
        cam(S, t, sp["present"][0], t_hug, mid + Vector((5.6, -6.6, 1.6)), mid + Vector((4.8, -5.8, 1.4)), mid + Vector((0, 0, -1.1)), mid + Vector((0, 0, -1.2)), lens=24)

    shot(sp["present"][0], present, "A", "'My extra present was pickles.': Grandma (in her armchair) hands Toby a big wrapped box with a gold bow; he tears it open (paper bits fly): a BIG plain glass JAR of pickles with a red bow - same jar as the training one, but huge; it glints", people=2)

    def hug(S, t):
        setmood("liv")
        p = gift_pair(t)
        g = gma_chair(t, "smug", mug=False)
        mug_on_table()
        mid = g.head_pos().lerp(toby.head_pos(), 0.5)
        PC = mid + Vector((5.6, -6.6, 1.6))
        toby.root.rotation_euler.z = math.radians(yaw_to(p.x, p.y, PC.x, PC.y) - 10)
        toby.pose(armL=(70, -50), armR=(150, 10), head=(0, -6, 0), lean=-4)
        toby.face("sleepy")
        jp = toby._chain(toby.root, toby.hip) @ Vector((0, -1.25, -0.3))
        place("bigjar", jp, (0, 0, toby.root.rotation_euler.z), scale=0.72)
        hc = hand_c(toby, "R", 2.0)
        pickle_at(S, t, "orn", hc + Vector((0, 0, 0.6)), (0, 0, 0), t_hug + 0.15, 120, 0.5)
        look_head(g, toby.head_pos(), 0.5)
        hp = toby.head_pos()
        f = (Vector((PC.x, PC.y, 0)) - Vector((hp.x, hp.y, 0))).normalized()
        side = Vector((f.y, -f.x, 0))
        C(S, hp + f * (6.6 - 0.5 * (t - t_hug)) - side * 1.0 + Vector((0, 0, 0.5)), hp + Vector((0, 0, -0.9)) - side * 0.3, 26)

    shot(t_hug, hug, "A", "'I love pickles.': medium close - Toby hugs the giant jar to his chest, eyes closed, deadpan; the pickle ornament up in his other hand, glinting; Grandma beside", people=2)

    # ================= REFRAIN 5: pickles for everyone
    r5t = rcuts("refrain5")
    JR = Vector((-0.6, -2.6, 0))
    R5C = Vector((3.4, -11.1, 6.0))
    v5 = Vector((JR.x - R5C.x, JR.y - R5C.y, 0)).normalized(); rt5 = Vector((v5.y, -v5.x, 0))
    R5P = {"dad": JR - rt5 * 3.0 + v5 * 0.6, "sis": JR + rt5 * 3.3 + v5 * 0.5, "cousin": JR + rt5 * 5.6 + v5 * 1.8}

    def r5_fn(i):
        def f(S, t):
            setmood("liv")
            gma_chair(t, "happy")
            stand(toby, JR.x, JR.y, yaw_to(JR.x, JR.y, R5C.x, R5C.y), "neutral", t, 2, 0.05)
            toby.pose(armL=(70, -50), armR=(110, 10))
            jp = toby._chain(toby.root, toby.hip) @ Vector((0, -1.25, -0.2))
            place("bigjar_open", jp + Vector((0, 0, -0.35)), (0, 0, toby.root.rotation_euler.z), scale=0.6)
            d = dog_at(JR.x - rt5.x * 1.6 + v5.x * 3.0, JR.y - rt5.y * 1.6 + v5.y * 3.0, yaw_to(0, 0, -v5.x, -v5.y) + 20, 1.0, (0, -10), t)
            # everyone who already got one keeps it up (one per PICKLE)
            for k, (who_, face_, key) in enumerate(((dad, "happy", "pk1"), (sis, "laugh", "pk2"), (cousin, "grin", "pk3"))):
                q = R5P[who_.name]
                stand(who_, q.x, q.y, yaw_mix(yaw_to(q.x, q.y, R5C.x, R5C.y), yaw_to(q.x, q.y, JR.x, JR.y), 0.35), face_, t, k + 1, 0.05)
                if i >= k + 1:
                    arm_set(who_, "R", 128, 38)
                    hc2 = hand_c(who_, "R", 2.0)
                    pickle_at(S, t, key, hc2 + Vector((0, 0, 0.42)), (0.15, 0.1, 0), r5t[k + 1] + 0.05, 110 if i == k + 1 else 0, 0.5 if i == k + 1 else 0.3)
                    if who_ is dad and t < r5t[1] + 0.25: dad.face("curious")
            if i == 0:                                    # Toby takes one out of the jar and holds it up
                arm_set(toby, "R", 160, 6)
                P = hand_c(toby, "R", 2.0) + Vector((0, 0, 0.45))
                pickle_at(S, t, "pk0", P, (0, 0.2, 0), r5t[0] + 0.05, 120, 0.5)
                whipzoom(S, t, r5t[0], R5C + (JR - R5C) * 0.4 + Vector((0, 0, 0.2)), toby.head_pos() + Vector((0, 0, 0.2)), 24, 0.5, from_dir=(0, 0, -1), roll=7)
            elif i < 4:
                who_ = (dad, sis, cousin)[i - 1]
                hp = who_.head_pos()
                cp5 = R5C + (Vector((hp.x, hp.y, R5C.z)) - R5C) * 0.15
                whipzoom(S, t, r5t[i], cp5, hp + Vector((0, 0, 0.4)), 34, 0.6,
                         from_dir=(0.6 * (-1) ** i, 0, 0.3), roll=6 * (-1) ** i)
            else:                                         # Toby crunches his own (slow-mo), glint
                u = clamp((t - r5t[4]) / 0.6)
                hp = toby.head_pos()
                P = hp + toby.face_dir() * 0.75 + Vector((0, 0, -0.15 + 0.1 * u))
                aim_arm(toby, "R", P + Vector((0, 0, -0.2)))
                pickle_at(S, t, "pk5", P, (0.1, math.pi / 2, toby.root.rotation_euler.z), r5t[4] + 0.04, 120, 0.6)
                toby.face("tongue" if u < 0.4 else "smug")
                ff = toby.face_dir(); ff.z = 0; ff.normalize()
                sd = Vector((ff.y, -ff.x, 0))
                C(S, hp + ff * (3.8 - 0.4 * u) + sd * 0.9 + Vector((0, 0, 0.2)), hp + Vector((0, 0, -0.25)), 30)
        return f

    R5D = ("jar's-eye view: Toby opens the giant jar and holds one up", "hands one to Dad (he checks it first)", "one to Sister",
           "one to the cousin (the dog wags - nobody feeds the dog pickles)", "Toby crunches his own in slow motion, glint")
    for i in range(5):
        shot(r5t[i], r5_fn(i), "A", f"REFRAIN 5 (PICKLE {i + 1}): celebration - a pickle lifted into the light with a glint: {R5D[i]}", "refrain",
             people=1 if i == 4 else 3, cu=(i == 4))

    # ================= LOOP: payoff wide, smirk insert, payoff through the tail, loop whip
    t_whip = S.total - 0.3
    t_ins = W("loop", 10) - 0.1                       # "I'm keeping it."
    t_back = W("loop", 12) + 0.35

    def payoff_people(S, t):
        toby_couch(t, 0.3, "neutral")
        toby.pose(armL=(70, -45), armR=(70, -45), legL=84, legR=84, lean=-3, head=(0, 0, 0))
        toby.root.location.z -= 0.08
        jp = toby._chain(toby.root, toby.hip) @ Vector((0, -1.25, -0.15))
        place("bigjar", jp, (0, 0, toby.root.rotation_euler.z), scale=0.7)
        # the pickle ornament hangs from the front of his beanie
        hp = toby.head_pos()
        f = toby.face_dir()
        hook = hp + f * 0.55 + Vector((0.0, 0, 1.0))
        place("orn", hook + Vector((0, 0, 0.55)), (0, 0, toby.root.rotation_euler.z + 0.05 * math.sin(t * 2)), scale=0.62)
        oc = hook + Vector((0, 0, 0.55 - OC * 0.62))
        rim(S, oc, 70); glint(S, t, sp["loop"][0] + 0.2, oc, 0.4)
        g = gma_chair(t, "smug")
        set_head(g, 0, 4 + nod(t, W("loop", 6) + 0.1, 14, 0.5))
        q = couch_pt(-2.25, -0.3)
        sit_on(sis, q.x, q.y, COUCH_YAW, COUCH_SEAT, legL=84, legR=84, armL=(20, 8), armR=(120, 6))
        sis.root.scale = (0.8,) * 3; sis.sit(q.x, q.y, COUCH_YAW, seat=COUCH_SEAT, legL=84, legR=84, armL=(20, 8), armR=(120, 6))
        sis.face("laugh")
        pickle_at(S, t, "pk2", hand_c(sis, "R", 2.0) + Vector((0, 0, 0.35)), (0.2, 0, 0), None, 0, 0.3, scale=0.8)
        pd = couch_pt(-4.4, -6.6); stand(dad, pd.x, pd.y, yaw_mix(yaw_to(pd.x, pd.y, hp.x, hp.y), yaw_to(pd.x, pd.y, -1, -3), 0.5), "happy", t, 1, 0.1)
        pm = couch_pt(-6.2, -3.6); stand(mom, pm.x, pm.y, yaw_mix(yaw_to(pm.x, pm.y, hp.x, hp.y), yaw_to(pm.x, pm.y, -1, -3), 0.5), "happy", t, 5, 0.1)
        pc = couch_pt(-2.6, -5.2); stand(cousin, pc.x, pc.y, yaw_mix(yaw_to(pc.x, pc.y, hp.x, hp.y), yaw_to(pc.x, pc.y, -1, -3), 0.5), "grin", t, 4, 0.1)
        arm_set(cousin, "L", 120, 6)
        pickle_at(S, t, "pk4", hand_c(cousin, "L", 2.0) + Vector((0, 0, 0.35)), (0.2, 0, 0), None, 0, 0.3, scale=0.8)
        dp = couch_pt(2.6, -3.8)
        dog_at(dp.x, dp.y, 200, 0.0, (0, 10), t, eyes="shut", wag=False)
        D["dog"].body.location.z -= 0.55; D["dog"].body.scale = (1.1, 1.0, 0.8)
        for lg in D["dog"].legs: lg.rotation_euler = (0, math.radians(80) * (1 if lg.location.x > 0 else -1), 0)
        return hp

    def payoff(S, t):
        setmood("liv")
        payoff_people(S, t)
        cam(S, t, sp["loop"][0], t_whip, Vector((0.6, -1.8, 7.6)), Vector((-0.2, -1.4, 7.4)), Vector((-8.2, 3.0, 3.4)), Vector((-8.4, 3.1, 3.4)), lens=20, k=0.4)

    def insert(S, t):
        setmood("liv")
        hp = payoff_people(S, t)
        toby.face("smug")
        f = toby.face_dir(); f.z = 0; f.normalize()
        side = Vector((f.y, -f.x, 0))
        C(S, hp + f * 4.8 + side * 0.6 + Vector((0, 0, 0.6)), hp + Vector((0, 0, 0.1)), 28)

    shot(sp["loop"][0], payoff, "A", "PAYOFF (warm wide by the tree): Toby on the couch hugging the giant pickle jar, the lime pickle ornament hanging from his beanie (rim + glint); the family around him (Sister beside him and the cousin with a pickle each, Mom + Dad at the couch end), the dog asleep on the rug, Grandma in her armchair with her mug, knowing smile, nods once", people=4)
    shot(t_ins, insert, "A", "'I'm keeping it.': quick insert - Toby's flat face, ornament dangling from his beanie, the tiniest smirk", people=1, cu=True)
    shot(t_back, payoff, "A", "PAYOFF held through the word-less tail with the comment hook DOES YOUR FAMILY DO THE PICKLE?", people=4)

    def whip(S, t):
        u = clamp((t - t_whip) / 0.3)
        frame0(S, 0.0)
        k = 1.0 - eout(u)
        M = S.camera.matrix_basis
        p = M.translation.copy(); f = M.to_3x3() @ Vector((0, 0, -1))
        C(S, p + Vector((-1.2 * k, 1.2 * k, 0.4 * k)), p + f * 5 + Vector((-5.0 * k, 3.0 * k, 0)), 19, 22 * k, 0.0, t)

    shot(t_whip, whip, "A", "loop whip into frame 0 (last 0.3 s)", "whip", people=4)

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
    D.update(lights={}, mood="liv")
    sun, area = lighting("warm")
    area.data.energy = 0.0
    sun.data.angle = math.radians(4)
    vs = bpy.context.scene.view_settings
    try: vs.look = 'AgX - Punchy'
    except Exception: pass
    D["sun"] = sun
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    bpy.context.scene.camera.data.clip_start = 0.05
    bpy.context.scene.camera.data.clip_end = 600
    D["T"] = times(S)
    # reserved tree spots (no tufts / baubles there)
    SPOTS.update(hook=(PHI0 + 14,), low=(PHI0 - 6,), r4=(-122,), db=(-40,), dt=(-58,), dm=(-18,), dw=(-30,))
    build_living()
    addlight("liv", area_light((0, 0, LH - 0.4), (0, 0, 0), 1800, 16, "#FFE3C2"))
    wy0, wy1, wz0, wz1 = D["WIN"]
    addlight("win", area_light((LIV[0] + 0.8, (wy0 + wy1) / 2, (wz0 + wz1) / 2), (0, (wy0 + wy1) / 2, 2.0), 700, 6, "#DCE7FF"))
    build_kitchen()
    build_cast(); build_props()
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    bloom()
    D["shots"] = make_shots(S)
    print(f"[christmas-pickle] objects: {len(bpy.data.objects)}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}  shots: {len(D['shots'])}", flush=True)


def frame(S, t):
    reset(S, t)
    fn = D["shots"][0][1]
    for t0, f, *_ in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    dbg = __import__("os").environ.get("CP_CAM")          # layout debugging only (never set in CI)
    if dbg:
        v = [float(x) for x in dbg.split(",")]
        D["room"] = None
        for nm in ("ceiling", "kceiling"): bpy.data.objects[nm].hide_render = True
        C(S, v[0:3], v[3:6], v[6] if len(v) > 6 else 20)
    apply_fx(S)
    apply_mood()
    apply_key()
