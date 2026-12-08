"""Biggest snowman (TOBY'S CRAZY WORLD #12, THUMP) – 3D scenes (Agent 2, Animator). Shot list + statistics: ANIMATOR.md.

NEW camera direction (Director, 8 Dec 2026): few places, revisited; long shots (median 1.4-2.6 s outside the refrains) with the
camera TRAVELLING through the place; player-camera look (wide lens, a bit above head height, looking down); 2+ people in many
shots; close-ups only for punchlines.

World (studs, +z up). ONE snowy street on a gentle hill, ground z = G(x) = -0.13 x  (top = Toby, bottom = Grandma).
  north row (facades y = 15, yards y 0..15, houses face -y):
      N0 x -16 · TOBY x 0 (driveway x 6.5..10.5 with Dad's car) · N1 x 15 · JAY x 30 (custom: open front door x 28.3,
      lit living-room window x 31..34.6) · N2 x 44 · GRANDMA x 66 (small lavender house)
  road y -10..-2 (sidewalks either side); south row (facades y -25, yards y -25..-12, houses face +y) at x -8, 8, 24, 40, 56.
  Every yard has a STANDING snowman (most with a proud townie). Grandma's squat snowman with the SEAT DENT stands at (64.5, 5).
  The GIANT grows at (54.5, 10) in Grandma's yard (refrain 5 on).
  HOUSE interior at x = 300 (flat floor z 0): kitchen with the fridge/top freezer (left) | partition with a doorway |
  bathroom with a tub full of snow (right). Open front (dollhouse cut), so the camera can travel from the freezer to the tub.
THREE PLACES: A = top of the street (Toby's yard, the street, Jay's house, Dad's car) · B = Grandma's yard · C = the house inside.

SYSTEMS (all in this file, no engine changes):
  SnowRig   a snowman of separate parts (ROUND bottom ball, middle, head + coal face, carrot, top hat / knitted beanie, stick
            arms) that can be stacked piece by piece, lean, tip over (rolling tip + settle), lie face down, roll along a path,
            and SQUASH: the bottom ball flattens and a seat-shaped DENT appears (Boolean cutters, hidden from render).
  POV       Toby's green sleeves + hands pat the snow on every THUMP (+ a snow puff).
  Puffs     snow puffs on every pat / bonk; cold mist from the freezer.
"""
from blox import *
from cast import Toby, Jay, Dancer, Townie, dance
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion

D = {}
GREEN, MUSTARD, SKIN = "#2F7A47", "#E0A526", "#F5CDA6"
SNOW = "#E6ECF5"
SL = 0.13
KX = 300.0                      # interior


def G(x): return -SL * clamp(x, -40.0, 85.0)
def gz(x): return 0.0 if x >= 200 else G(x)
def gp(x, y, dz=0.0): return Vector((x, y, gz(x) + dz))


# =============================================================================== small helpers (closet-shove / first-flake)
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
    """join + bake: one object whose origin is the world origin."""
    return bake(join(objs, name))


def gable(xc, yc, w, d, z0, rh, m, name="roof"):
    hw, hd = w / 2, d / 2
    v = [(xc - hw, yc - hd, z0), (xc + hw, yc - hd, z0), (xc + hw, yc + hd, z0), (xc - hw, yc + hd, z0),
         (xc - hw, yc, z0 + rh), (xc + hw, yc, z0 + rh)]
    f = [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
    return mesh_obj(v, f, m, name)


def wall_x(y, x0, x1, z0, h, holes, col, name="wall", th=0.4):
    """Wall along x at y from z0 to z0+h. holes = [(hx0, hx1, hz0, hz1)] (absolute z)."""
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


XS = sorted(set([-300.0, -40.0, 85.0, 160.0] + [float(x) for x in range(-40, 86, 3)]))


def strip(y0, y1, dz, m, name, x0=-300.0, x1=160.0):
    xs = [x0] + [x for x in XS if x0 < x < x1] + [x1]
    v, f = [], []
    for x in xs:
        v += [(x, y0, G(x) + dz), (x, y1, G(x) + dz)]
    for i in range(len(xs) - 1):
        a = 2 * i; f.append((a, a + 2, a + 3, a + 1))
    return mesh_obj(v, f, m, name)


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
        gl.inputs["Threshold"].default_value = 1.2
        gl.inputs["Strength"].default_value = 0.3
        gl.inputs["Size"].default_value = 0.5
        L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], out.inputs[0])
        sc.render.use_compositing = True
    except Exception as e:
        print("[biggest-snowman] no bloom:", e)


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy)); return l


# =============================================================================== camera
ROOMS = {"IN": ((KX - 13.4, KX + 17.4), (-40.0, 7.4), (0.5, 11.6))}


def C(S, p, g, lens=24, roll=0.0, shake=0.0, t=0.0):
    p = Vector(p)
    r = ROOMS.get(D.get("room"))
    if r:
        p.x = clamp(p.x, *r[0]); p.y = clamp(p.y, *r[1]); p.z = clamp(p.z, *r[2])
    S.cam(p, Vector(g), lens, roll=roll, shake=shake, t=t)
    D["tgt"] = Vector(g)


def cam(S, t, t0, t1, p0, p1, g0, g1=None, lens=24, lens1=None, shake=0.0, roll=0.0, roll1=None, k=0.5):
    """Camera move p0 -> p1 (target g0 -> g1) between t0 and t1. k = share of linear motion (0.5 = starts moving at once)."""
    u = clamp((t - t0) / max(1e-3, t1 - t0)); u = k * u + (1 - k) * ease(u)
    p = Vector(p0).lerp(Vector(p1), u); g = Vector(g0).lerp(Vector(g0 if g1 is None else g1), u)
    C(S, p, g, lerp(lens, lens1 or lens, u), lerp(roll, roll if roll1 is None else roll1, u), shake, t)


def yaw_to(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))


def cam_axes(S):
    M = S.camera.matrix_basis.to_3x3()
    return M @ Vector((1, 0, 0)), M @ Vector((0, 1, 0)), M @ Vector((0, 0, -1))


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


# =============================================================================== MOODS + key light
MOODS = {
    # bg col, bg strength, sky low, sky top, sun (energy, col), light groups, key power, key col
    "day": ("#6E98DA", 0.55, "#8FBDF0", "#1A56BE", (9.5, "#FFD7A6"), {"street": 1.0, "jay": 1.0}, 40, "#FFE6CC"),
    "in": ("#E8DCC8", 0.6, "#F4F7FB", "#B9D3F0", (1.0, "#FFF1DC"), {"in": 1.3}, 150, "#FFF0DE"),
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
    bpy.context.scene.view_settings.exposure = {"day": 0.6, "in": 0.35}.get(D["mood"], 0.0)
    for o in D.get("interior_objs", ()):           # the house interior floats above the far street: only show it inside
        o.hide_render = D["mood"] != "in"


def apply_key():
    k = D["key"]
    cm = bpy.context.scene.camera
    tg = D.get("tgt")
    p = cm.location.copy()
    if tg is None: k.data.energy = 0; return
    dvec = tg - p; dist = dvec.length
    if dist > 70: k.data.energy = 0; return
    f = dvec.normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    lp = p - r * dist * 0.35 + u * dist * 0.45 - f * dist * 0.05
    rm = ROOMS.get(D.get("room"))
    if rm:
        lp.x = clamp(lp.x, *rm[0]); lp.y = clamp(lp.y, rm[1][0], rm[1][1]); lp.z = clamp(lp.z, rm[2][0], rm[2][1] - 0.2)
    k.location = lp
    k.rotation_euler = (tg - lp).to_track_quat('-Z', 'Y').to_euler()
    k.data.size = max(2.0, dist * 0.5)
    k.data.energy = D["keyp"] * (max(dist, 5.0) / 10.0) ** 2


# =============================================================================== SNOWMEN
class SnowRig:
    """A snowman of separate parts. Local frame: faces -y, base (ground contact of the bottom ball) at the origin.
    bot = ROUND bottom ball (it rolls!), mid (+ coal buttons), head (+ coal face; carrot = self.nose, child of the head),
    hat (top hat or knitted beanie), armL / armR (sticks). dents = Boolean seat cutters on the bottom ball (squash())."""

    def __init__(self, name, s=1.0, hat="top", hat_col="#1E1E22", band="#D8262A", arms=True, dents=(), ugly=False):
        self.name = name; self.s = s; self.ugly = ugly
        sm = D["snowm"]
        self.rb, self.rm, self.rh = 1.55 * s, 1.12 * s, 0.82 * s
        if ugly: self.rb, self.rm, self.rh = 1.75 * s, 1.0 * s, 0.78 * s
        self.bot = ball(self.rb, (0, 0, 0), sm, name=name + "_bot")
        self.dents = list(dents)              # [(local centre at squash=1, radii)] in units of rb
        self.cuts = []
        for i, _ in enumerate(self.dents):
            c = ball(1.0, (0, 0, -300), mat("#C3D3EA", 0.65), name=f"cut_{name}{i}")
            c.hide_render = True; c.display_type = 'WIRE'
            m = self.bot.modifiers.new(f"dent{i}", "BOOLEAN"); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'
            m.material_mode = 'TRANSFER'
            self.cuts.append(c)
        coal = "#22232A"
        rm, rh = self.rm, self.rh
        P = [ball(rm, (0, 0, 0), sm)]
        for i, z in enumerate((0.42, 0.0, -0.42)):
            y = -math.sqrt(max(0.0, 1 - z * z)) * rm - 0.02
            P.append(ball(0.13 * s, (0, y, z * rm), coal, sy=0.6))
        self.mid = joinb(P, name + "_mid")
        P = [ball(rh, (0, 0, 0), sm)]
        ex = (-0.3, 0.3) if not ugly else (-0.34, 0.24)
        ez = (0.22, 0.22) if not ugly else (0.28, 0.16)
        for x, z in zip(ex, ez):
            P.append(ball(0.11 * s, (x * rh / 0.82, -math.sqrt(max(0.0, rh * rh - (x * rh / 0.82) ** 2 - (z * rh) ** 2)) - 0.01, z * rh), coal, sy=0.6))
        for a in (-0.9, -0.45, 0, 0.45, 0.9):
            x = math.sin(a) * 0.42 * rh; z = (-0.3 - 0.12 * math.cos(a)) * rh
            if ugly: z += 0.05 * a * rh
            P.append(ball(0.065 * s, (x, -math.sqrt(max(0.0, rh * rh - x * x - z * z)) - 0.01, z), coal))
        self.head = joinb(P, name + "_head")
        self.nose = cone(0.13 * s, 0.0, 0.85 * s, (0, -rh - 0.3 * s, 0.02 * s), "#F08A24", 12, rot=(math.pi / 2, 0, 0), name=name + "_nose")
        bake(self.nose)
        if ugly:                               # crooked carrot
            self.nose.data.transform(Matrix.Translation((0, -rh, 0)) @ Matrix.Rotation(0.35, 4, 'Z') @ Matrix.Translation((0, rh, 0)))
        self.nose.parent = self.head
        if hat == "top":
            self.hat = joinb([cyl(0.85 * s, 0.1 * s, (0, 0, 0.05 * s), hat_col, 24, 0.02), cyl(0.55 * s, 0.95 * s, (0, 0, 0.55 * s), hat_col, 20, 0.02),
                              cyl(0.565 * s, 0.22 * s, (0, 0, 0.24 * s), band, 20, 0.0)], name + "_hat")
            self.hat_h = 1.0 * s
        else:                                  # knitted beanie with a pompom (Grandma knitted it)
            P = [ball(0.72 * s, (0, 0, 0.05 * s), hat_col, sz=0.62), cyl(0.74 * s, 0.25 * s, (0, 0, 0.02 * s), band, 24, 0.04),
                 ball(0.24 * s, (0, 0, 0.55 * s), "#FFFFFF")]
            self.hat = joinb(P, name + "_hat")
            self.hat_h = 0.7 * s
        self.arms = []
        if arms:
            for sx in (-1, 1):
                L = 2.0 * s
                a = cyl(0.07 * s, L, (sx * 0.5 * L * math.cos(0.45), 0, 0.5 * L * math.sin(0.45)), "#6B4A2E", 6, 0.0,
                        rot=(0, sx * (math.pi / 2 - 0.45), 0))
                b = cyl(0.05 * s, 0.6 * s, (sx * (0.72 * L), 0, 0.55 * L), "#6B4A2E", 6, 0.0, rot=(0, sx * math.radians(25), 0))
                self.arms.append(joinb([a, b], f"{name}_arm{'LR'[sx > 0]}"))
        self.parts = [self.bot, self.mid, self.head, self.hat] + self.arms
        self.nose_on = True
        for o in self.parts + [self.nose]:
            o.rotation_mode = 'QUATERNION'
        self.hide()

    # -- visibility
    def hide(self):
        for o in self.parts: o.hide_render = True
        self.nose.hide_render = True
        for c in self.cuts: c.location = (0, 0, -300); c.scale = (1, 1, 1)
        self.bot.scale = (1, 1, 1)

    def put(self, o, M):
        o.hide_render = False; o.matrix_basis = M
        if o is self.head: self.nose.hide_render = not self.nose_on

    # -- geometry of the stack (sq = squash 0 round .. 1 flat)
    def stack(self, sq=0.0):
        rb, rm, rh, s = self.rb, self.rm, self.rh, self.s
        hz = rb * (1 - 0.4 * sq); hx = rb * (1 + 0.16 * sq)
        back = 0.6 * rb * sq                  # the middle ball moves to the back on a flat base (the dent = the seat in front)
        zb = hz
        top = 2 * hz
        zm = top + rm - 0.32 * s * (1 + 0.8 * sq)
        if self.ugly: zm = top + rm - 0.45 * s
        zh = zm + rm + rh - 0.28 * s
        return dict(zb=zb, hz=hz, hx=hx, back=back, zm=zm, zh=zh, zhat=zh + rh * 0.86, za=zm + 0.2 * rm, ax=rm * 0.9)

    def seat(self, base, yaw, i=0, sq=1.0):
        """World point of dent i's seat (bottom of the dent) for the pose stand(base, yaw, sq=sq)."""
        st = self.stack(sq)
        (cx, cy, cz), (rx, ry, rz) = self.dents[i]
        rb = self.rb
        loc = Vector((cx * st["hx"], cy * st["hx"], 2 * st["hz"] + (cz - rz) * rb))
        return Matrix.Translation(Vector(base)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ loc

    def stand(self, base, yaw=0.0, tilt=0.0, tdir=(0, -1), parts=None, nose=True, sq=0.0, dentu=None,
              off=None, spin=0.0, extra=None, settle=0.0):
        """Standing (or tipping) snowman. tilt (deg) tips it toward local direction tdir as a ROLLING tip (the bottom ball rolls
        while the stack rotates about its centre). parts: subset of 'bot mid head hat armL armR'. off = {part: (dx, dy, dz)}
        world offsets (pop in from above), sq = squash of the bottom ball, dentu = dent depth 0..1 (default = sq)."""
        parts = parts or ("bot", "mid", "head", "hat", "armL", "armR")
        off = off or {}; extra = extra or {}
        self.nose_on = nose
        st = self.stack(sq)
        Bm = Matrix.Translation(Vector(base)) @ Matrix.Rotation(math.radians(yaw) + spin, 4, 'Z')
        d = Vector((tdir[0], tdir[1], 0)).normalized()
        ax = Vector((0, 0, 1)).cross(d)
        th = math.radians(tilt)
        Rt = Matrix.Rotation(th, 4, ax) if abs(th) > 1e-6 else Matrix.Identity(4)
        Tb = Matrix.Translation(d * th * self.rb * (1 - sq) + Vector((0, 0, st["zb"])))
        rest = {"bot": Vector((0, 0, 0)), "mid": Vector((0, st["back"], st["zm"] - st["zb"])),
                "head": Vector((0, st["back"] * 1.05, st["zh"] - st["zb"])), "hat": Vector((0, st["back"] * 1.05, st["zhat"] - st["zb"])),
                "armL": Vector((-st["ax"], st["back"], st["za"] - st["zb"])), "armR": Vector((st["ax"], st["back"], st["za"] - st["zb"]))}
        objs = {"bot": self.bot, "mid": self.mid, "head": self.head, "hat": self.hat}
        if self.arms: objs.update(armL=self.arms[0], armR=self.arms[1])
        if self.ugly:
            extra.setdefault("head", Matrix.Rotation(0.16, 4, 'Y') @ Matrix.Rotation(-0.1, 4, 'X'))
            extra.setdefault("hat", Matrix.Rotation(-0.22, 4, 'Y'))
        for k in parts:
            if k not in objs: continue
            M = Bm @ Tb @ Rt @ Matrix.Translation(rest[k]) @ extra.get(k, Matrix.Identity(4))
            if k in off:
                M = Matrix.Translation(Vector(off[k])) @ M
            if settle > 0 and k in ("bot", "mid", "head"):
                r = {"bot": st["hz"], "mid": self.rm, "head": self.rh}[k]
                p = M.translation.copy(); zg = gz(p.x) + r * (0.96 if k == "head" else 1.0)
                M = Matrix.Translation(Vector((0, 0, (zg - p.z) * settle * (1.0 if p.z > zg else 0.0)))) @ M
            self.put(objs[k], M)
        if "bot" in parts:
            self.bot.scale = (1 + 0.16 * sq, 1 + 0.16 * sq, 1 - 0.4 * sq)
            du = sq if dentu is None else dentu
            for i, c in enumerate(self.cuts):
                if du <= 0.01: c.location = (0, 0, -300); continue
                (cx, cy, cz), (rx, ry, rz) = self.dents[i]
                rb = self.rb
                loc = Vector((cx * st["hx"], cy * st["hx"], 2 * st["hz"] + (cz + (1 - du) * 0.6) * rb))
                Mw = Bm @ Matrix.Translation(loc)
                c.location = Mw.translation; c.rotation_mode = 'XYZ'; c.rotation_euler = (0, 0, math.radians(yaw))
                c.scale = (rx * rb, ry * rb, rz * rb)
        return st

    def ball_at(self, k, P, axis=None, ang=0.0, face_down=False, yaw=0.0, nose=True, tiltface=0.0):
        """Place one part freely (rolling / lying). P = centre (world). Rolled by ang (rad) about axis."""
        o = {"bot": self.bot, "mid": self.mid, "head": self.head, "hat": self.hat}.get(k)
        if o is None: o = self.arms[0] if k == "armL" else self.arms[1]
        R = Matrix.Rotation(math.radians(yaw), 4, 'Z')
        if face_down: R = R @ Matrix.Rotation(math.pi / 2 - tiltface, 4, 'X')
        if axis is not None and abs(ang) > 1e-6 and Vector(axis).length > 1e-6: R = Matrix.Rotation(ang, 4, Vector(axis).normalized()) @ R
        self.nose_on = nose
        self.put(o, Matrix.Translation(Vector(P)) @ R)
        if k == "bot": self.bot.scale = (1, 1, 1)
        return o

    def fallen(self, base, d, yaw=None, hat_side=1.0, arms_up=True, sink=0.0, tiltface=0.6):
        """Lying in the snow FACE DOWN: three balls in a row along d (from base), hat rolled off, stick arms up ('gave up')."""
        d = Vector((d[0], d[1], 0)).normalized(); p = Vector((-d.y, d.x, 0))
        yaw = math.degrees(math.atan2(d.x, -d.y)) if yaw is None else yaw
        b = Vector((base[0], base[1], 0.0))
        ax = Vector((0, 0, 1)).cross(d)
        rb, rm, rh = self.rb, self.rm, self.rh
        P0 = b + Vector((0, 0, gz(b.x) + rb - sink))
        P0.z = gz(b.x) + rb - sink
        self.ball_at("bot", P0)
        pm = b + d * (rb + rm - 0.1); pm.z = gz(pm.x) + rm - sink
        Rm = Matrix.Rotation(math.pi / 2, 4, ax) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
        self.nose_on = True
        self.put(self.mid, Matrix.Translation(pm) @ Rm)
        ph = b + d * (rb + 2 * rm + rh - 0.25); ph.z = gz(ph.x) + rh * 0.9 - sink
        self.put(self.head, Matrix.Translation(ph) @ Matrix.Rotation(math.pi / 2 - tiltface, 4, ax) @ Matrix.Rotation(math.radians(yaw), 4, 'Z'))
        pt = ph + p * hat_side * 1.9 + d * 0.5; pt.z = gz(pt.x) + 0.55 * self.s
        self.put(self.hat, Matrix.Translation(pt) @ Matrix.Rotation(math.pi / 2 * hat_side, 4, d) @ Matrix.Rotation(0.6, 4, 'Z'))
        if self.arms:
            for i, sx in enumerate((-1, 1)):
                pa = pm + p * sx * rm * 0.8 + Vector((0, 0, 0.1))
                R = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(-sx * 0.95, 4, 'Y')
                self.put(self.arms[i], Matrix.Translation(pa) @ R)
        return ph


def yard_snowman(x, y, s=1.0, yaw=0.0, hat=("top", "#1E1E22", "#D8262A"), scarf=None, name="ysm"):
    """A proud standing yard snowman (static, one mesh)."""
    sm = D["snowm"]; coal = "#22232A"
    rb, rm, rh = 1.5 * s, 1.1 * s, 0.82 * s
    zb = rb * 0.92; zm = 2 * rb * 0.92 + rm * 0.8; zh = zm + rm + rh * 0.78
    P = [ball(rb, (0, 0, zb), sm, sz=0.92), ball(rm, (0, 0, zm), sm), ball(rh, (0, 0, zh), sm)]
    for xx in (-0.27, 0.27):
        P.append(ball(0.11 * s, (xx * s, -rh * 0.92, zh + 0.2 * s), coal, sy=0.6))
    for a in (-0.8, -0.4, 0, 0.4, 0.8):
        P.append(ball(0.065 * s, (math.sin(a) * 0.36 * s, -rh * 0.93, zh - 0.28 * s - 0.08 * s * math.cos(a)), coal))
    P.append(cone(0.12 * s, 0.0, 0.8 * s, (0, -rh - 0.3 * s, zh), "#F08A24", 12, rot=(math.pi / 2, 0, 0)))
    for z in (0.4, 0.0, -0.4):
        P.append(ball(0.13 * s, (0, -math.sqrt(1 - z * z) * rm, zm + z * rm), coal, sy=0.6))
    for sx in (-1, 1):
        L = 1.9 * s
        P.append(cyl(0.07 * s, L, (sx * (rm * 0.8 + 0.5 * L * math.cos(0.5)), 0, zm + 0.25 * rm + 0.5 * L * math.sin(0.5)), "#6B4A2E", 6, 0.0,
                     rot=(0, sx * (math.pi / 2 - 0.5), 0)))
    kind, c1, c2 = hat
    zt = zh + rh * 0.84
    if kind == "top":
        P += [cyl(0.85 * s, 0.1 * s, (0, 0, zt + 0.05 * s), c1, 24, 0.02), cyl(0.55 * s, 0.95 * s, (0, 0, zt + 0.55 * s), c1, 20, 0.02),
              cyl(0.565 * s, 0.22 * s, (0, 0, zt + 0.24 * s), c2, 20, 0.0)]
    else:
        P += [ball(0.72 * s, (0, 0, zt + 0.05 * s), c1, sz=0.62), cyl(0.74 * s, 0.25 * s, (0, 0, zt + 0.02 * s), c2, 24, 0.04),
              ball(0.24 * s, (0, 0, zt + 0.5 * s), "#FFFFFF")]
    if scarf:
        P.append(torus(rm * 0.78, 0.22 * s, (0, 0, zm + rm * 0.72), scarf, seg=20, mseg=8))
        P.append(box((0.4 * s, 0.15 * s, 1.1 * s), (0.45 * s, -rm * 0.85, zm + 0.1 * s), scarf, 0.05, rot=(0.25, 0, 0.1)))
    o = joinb(P, name)
    o.rotation_euler = (0, 0, math.radians(yaw)); o.location = (x, y, gz(x) - 0.05)
    return o


# =============================================================================== SETS
def light_line(p0, p1, n, name):
    return light_strand(p0, p1, n=n, sag=0.35, r=0.13, emit=2.2, name=name)


def build_street():
    snow = mat(SNOW, 0.55); D["snowm"] = snow
    strip(-300, 300, 0.0, snow, "ground")
    strip(-10, -2, 0.03, mat("#AEB8C6", 0.6), "road")
    strip(-7.6, -6.9, 0.05, mat("#98A3B3", 0.6), "track1"); strip(-5.0, -4.3, 0.05, mat("#98A3B3", 0.6), "track2")
    strip(-2, 0, 0.07, mat("#D2D9E3", 0.6), "sidewalkN"); strip(-12, -10, 0.07, mat("#D2D9E3", 0.6), "sidewalkS")
    strip(-0.2, 14.5, 0.06, mat("#C3CAD4", 0.6), "driveway", 6.5, 10.5)
    # north houses (face -y), south houses (face +y)
    north = [(-16, 11, 7.0, "#6FA8DC", "#2A4A7A"), (15, 9.5, 7.0, "#E8836E", "#3F6E3A"), (42, 9, 7.0, "#86C46E", "#7A4A2A")]
    for i, (x, w, h, wall, door) in enumerate(north):
        house_lite((x, 19, G(x) - 0.9), w, h, wall, "#EEF3FA", door, 0, win="#FFC266", win_emit=2.2, name=f"houseN{i}")
        light_line((x - w / 2, 14.75, G(x) - 0.9 + h + 0.1), (x + w / 2, 14.75, G(x) - 0.9 + h + 0.1), 11, f"lightsN{i}")
        torus(0.55, 0.16, (x, 14.75, G(x) - 0.9 + 2.9), "#2F6B3A", rot=(math.pi / 2, 0, 0), seg=16, mseg=6, name="wreath")
    south = [(-8, 10, 7.0, "#F2BE45", "#5A3A2A"), (8, 10, 7.0, "#6F9BE0", "#2A3A6A"), (24, 11, 7.5, "#F07FA0", "#7A2E3A"),
             (40, 10, 7.0, "#8FCB7A", "#3A5A2A"), (56, 10, 7.0, "#E8A15A", "#2F4A7A")]
    for i, (x, w, h, wall, door) in enumerate(south):
        house_lite((x, -29, G(x) - 0.9), w, h, wall, "#EEF3FA", door, 180, win="#FFC266", win_emit=2.2, name=f"houseS{i}")
        light_line((x - w / 2, -24.75, G(x) - 0.9 + h + 0.1), (x + w / 2, -24.75, G(x) - 0.9 + h + 0.1), 11, f"lightsS{i}")
    # far rows (fill the background further down / up the hill)
    for i, x in enumerate((-34, 82, 98)):
        house_lite((x, 19, G(x) - 0.9), 11, 7, ("#A98BDE", "#F2BE45", "#6FA8DC")[i], "#EEF3FA", "#5A3A2A", 0, win="#FFC266", win_emit=2.2, name=f"houseF{i}")
    for i, x in enumerate((-26, 72, 90)):
        house_lite((x, -29, G(x) - 0.9), 11, 7, ("#F2BE45", "#6F9BE0", "#E8836E")[i], "#EEF3FA", "#5A3A2A", 180, win="#FFC266", win_emit=2.2, name=f"houseFS{i}")
    # walkways
    W = []
    for x in (-16, 42, 66):
        W.append(strip(0, 15, 0.065, mat("#C9D0DA", 0.6), "walk", x - 1.0, x + 1.0))
    join(W, "walkways")
    # pines (snowy)
    Q = []
    for (x, y, s) in ((-25, 10, 1.2), (-7, 12, 0.9), (37.8, 12.6, 0.9), (73, 11, 1.1),
                      (-17, -20, 1.0), (16, -20, 1.0), (32, -21, 1.1), (48, -20, 0.9), (64, -20, 1.0)):
        z = G(x)
        Q.append(cyl(0.45 * s, 2.0 * s, (x, y, z + 1.0 * s), "#5A3A22", 8, 0.0))
        for r, zz in ((2.8, 3.0), (2.1, 5.0), (1.3, 6.8)):
            Q.append(cone(r * s, 0.0, 2.6 * s, (x, y, z + zz * s), "#2E5A3F", 10))
            Q.append(cone(r * s * 0.8, 0.0, 1.0 * s, (x, y, z + (zz + 0.8) * s), SNOW, 10))
    join(Q, "pines")
    # yard snowmen: EVERY yard has one standing (Toby's and Grandma's are rigs)
    ys = [(-13, 7, 1.05, 0, ("top", "#1E1E22", "#D8262A"), "#3B82F6"), (16.5, 7.5, 1.1, -10, ("beanie", "#22B573", "#FFFFFF"), "#E8463A"),
          (37.4, 4.6, 1.0, -8, ("top", "#2A2A6A", "#F2C230"), None), (42.5, 7.0, 1.1, -5, ("top", "#1E1E22", "#22B573"), "#F25CA2"),
          (-8, -18, 1.05, 180, ("beanie", "#E8463A", "#FFFFFF"), "#22B573"), (8, -18, 1.1, 175, ("top", "#1E1E22", "#D8262A"), "#F2C230"),
          (21, -18, 1.0, 185, ("top", "#5A2E7A", "#FFFFFF"), "#3B82F6"), (40, -18, 1.05, 180, ("beanie", "#3B82F6", "#FFFFFF"), "#E8463A"),
          (56, -18, 1.1, 180, ("top", "#1E1E22", "#F2C230"), "#8E5CF2"), (-34, 7, 1.0, 0, ("top", "#1E1E22", "#D8262A"), None),
          (82, 7, 1.0, 0, ("beanie", "#F2C230", "#FFFFFF"), "#22B573"), (72, -18, 1.0, 180, ("top", "#1E1E22", "#D8262A"), None)]
    for i, (x, y, s, yaw, hat, scarf) in enumerate(ys):
        yard_snowman(x, y, s * 1.2, yaw, hat, scarf, f"ysm{i}")
    # Snowman Saturday: little flag strings under every eave (no poles in the street)
    Fl = []
    for (x, w, h, fy) in [(xx, ww, hh, 14.6) for (xx, ww, hh, _, _) in north] + [(xx, ww, hh, -24.6) for (xx, ww, hh, _, _) in south] + [(0, 11, 7.5, 14.6), (66, 10, 8.0, 14.6)]:
        z = G(x) - 0.9 + h - 0.35
        n = int(w / 0.9)
        for k in range(n):
            u = (k + 0.5) / n; xx = x - w / 2 + u * w
            col = ("#E8463A", "#F2C230", "#3B82F6", "#22B573", "#FFFFFF")[k % 5]
            f = prism([(-0.32, 0), (0.32, 0), (0, -0.75)], 0.04, (xx, fy, z - 0.45 * math.sin(math.pi * u)), col, name="flag")
            f.rotation_euler = (math.pi / 2, 0, 0); Fl.append(f)
    join(Fl, "flags")
    addlight("street", point_light((30, -4, 30), "#FFF4E2", 0, 1.0))


def build_toby_house():
    x = 0.0; z0 = G(x) - 0.9
    house_lite((x, 19, z0), 11, 7.5, "#F2CF86", "#EEF3FA", "#A8323A", 0, win="#FFC266", win_emit=2.2, name="houseToby")
    light_line((-5.5, 14.75, z0 + 7.6), (5.5, 14.75, z0 + 7.6), 11, "lightsToby")
    torus(0.55, 0.16, (0, 14.75, z0 + 2.9), "#2F6B3A", rot=(math.pi / 2, 0, 0), seg=16, mseg=6, name="wreathT")
    join([strip(0, 15, 0.065, mat("#C9D0DA", 0.6), "walkT", -1.0, 1.0)], "walkT")


def build_jay():
    """Jay's house: open front door (the snowball rolls in) + a lit living room seen through a big window."""
    X = 30.0; z0 = G(X) - 1.0; h = 7.5; FY = 15.0
    D["jay_z0"] = z0
    zd = G(28.3) + 0.25                      # porch / door floor
    zr = G(33.0) + 0.6                       # living room floor
    D["jay_zd"] = zd; D["jay_zr"] = zr
    WALLC = "#7FB4E6"
    wall_x(FY, 24.5, 35.5, z0, h, [(27.1, 29.5, zd, zd + 4.4), (31.0, 34.8, zr + 1.0, zr + 5.8)], WALLC, "wall_jfront")
    P = [bx(24.5, 27.1, FY + 0.2, 23.0, z0, z0 + h, WALLC), bx(29.5, 30.5, FY + 0.2, 23.0, z0, z0 + h, WALLC),
         bx(27.1, 29.5, FY + 0.2, 23.0, zd + 4.4, z0 + h, WALLC), bx(27.1, 29.5, 19.6, 23.0, z0, zd + 4.4, WALLC),
         bx(30.5, 35.5, 21.0, 23.0, z0, z0 + h, WALLC), bx(30.5, 35.5, FY + 0.2, 21.0, zr + 6.4, z0 + h, WALLC),
         bx(27.1, 29.5, FY, 19.6, z0, zd, "#B9A58A"), bx(30.5, 35.5, FY, 21.0, z0, zr, "#C99A62")]
    join(P, "house_jbody")
    bx(27.1, 29.5, 19.4, 19.6, zd, zd + 4.4, mat("#FFD9A0", 0.4, emit=1.0), name="jay_hallglow")
    gable(30, 19, 12.2, 9.4, z0 + h, 3.6, "#EEF3FA", "jay_roof")
    # porch + steps
    join([bx(25.5, 31.0, 12.6, FY, z0, zd, "#B9A58A", 0.03), bx(26.9, 29.7, 11.6, 12.6, z0, zd - 0.25, "#B9A58A", 0.03)], "jay_porch")
    strip(0, 11.6, 0.065, mat("#C9D0DA", 0.6), "walkJ", 27.3, 29.3)
    # trims
    T = [bx(26.85, 27.1, FY - 0.35, FY - 0.15, zd, zd + 4.65, "#FFFFFF"), bx(29.5, 29.75, FY - 0.35, FY - 0.15, zd, zd + 4.65, "#FFFFFF"),
         bx(26.85, 29.75, FY - 0.35, FY - 0.15, zd + 4.4, zd + 4.65, "#FFFFFF"),
         bx(30.75, 31.0, FY - 0.35, FY - 0.15, zr + 1.0, zr + 6.05, "#FFFFFF"), bx(34.8, 35.05, FY - 0.35, FY - 0.15, zr + 1.0, zr + 6.05, "#FFFFFF"),
         bx(30.75, 35.05, FY - 0.35, FY - 0.15, zr + 5.8, zr + 6.05, "#FFFFFF"), bx(30.5, 35.3, FY - 0.6, FY - 0.15, zr + 0.75, zr + 1.0, "#FFFFFF")]
    join(T, "jay_trims")
    light_line((24.5, 14.75, z0 + h + 0.1), (35.5, 14.75, z0 + h + 0.1), 11, "lightsJ")
    # open door (swung inward)
    dp = empty((27.1, FY + 0.05, zd), name="jay_doorpiv"); dp.rotation_euler = (0, 0, math.radians(-82))
    bx(0, 2.4, -0.08, 0.08, 0, 4.4, "#2F6FA8", 0.04).parent = dp
    # living room: walls (QA), rug, lamp, puddle + wet top hat, the carrot frame
    wall_x(20.9, 30.5, 35.5, zr, 6.4, [], "#F2E1C0", "wall_jback")
    bx(30.5, 30.7, FY + 0.2, 20.9, zr, zr + 6.4, "#F2E1C0", name="wall_jl")
    bx(35.3, 35.5, FY + 0.2, 20.9, zr, zr + 6.4, "#F2E1C0", name="wall_jr")
    bx(30.5, 35.5, FY + 0.2, 20.9, zr + 6.2, zr + 6.4, "#FFFFFF", name="jay_ceil")
    cyl(2.0, 0.05, (33.2, 18.0, zr + 0.03), "#B8443E", 32, 0.0, name="jay_rug").scale = (1.0, 0.7, 1)
    D["jay_puddle"] = cyl(1.0, 0.04, (32.6, 17.5, zr + 0.07), mat("#9CC0E6", 0.05, metal=0.2), 32, 0.0, name="jay_puddle")
    D["jay_puddle"].scale = (1.0, 0.65, 1)
    wh = joinb([cyl(0.85, 0.1, (0, 0, 0.05), "#2A2A6A", 24, 0.02), cyl(0.55, 0.95, (0, 0, 0.55), "#2A2A6A", 20, 0.02),
                cyl(0.565, 0.22, (0, 0, 0.24), "#F2C230", 20, 0.0)], "jay_wethat")
    wh.location = (33.6, 17.2, zr + 0.6); wh.rotation_euler = (1.35, 0, 0.5)
    join([cyl(0.12, 3.0, (34.6, 20.2, zr + 1.5), "#3A3A3A", 8, 0.0), cone(0.7, 0.4, 0.8, (34.6, 20.2, zr + 3.3), "#F6E7C8", 16)], "jay_lamp")
    addlight("jay", point_light((33.0, 17.0, zr + 5.4), "#FFE2B8", 520, 1.5))
    # sofa
    join([bx(30.8, 32.2, 17.0, 20.6, zr, zr + 1.6, "#6A8CC8", 0.15), bx(30.8, 31.3, 17.0, 20.6, zr, zr + 2.8, "#6A8CC8", 0.15)], "jay_sofa")
    # the carrot frame (hung on 'framed')
    fr = empty((0, 0, -80), name="cframe"); fr.rotation_mode = 'XYZ'
    P = [bx(-0.9, 0.9, -0.06, 0.06, -0.6, 0.6, "#C9A227", 0.03), bx(-0.75, 0.75, -0.08, 0.02, -0.45, 0.45, "#2E5A8A", 0.0)]
    car = cone(0.14, 0.0, 1.1, (0, -0.15, 0.0), "#F08A24", 12, rot=(0, math.radians(70), 0))
    P.append(car)
    P.append(cone(0.08, 0.0, 0.35, (-0.62, -0.15, 0.2), "#4F9A3A", 8, rot=(0, math.radians(-120), 0)))
    o = joinb(P, "cframe_mesh"); o.parent = fr
    D["cframe"] = fr


def build_grandma():
    x = 66.0; z0 = G(x) - 0.9
    house_lite((x, 19, z0), 10, 8.0, "#A57BE0", "#EEF3FA", "#5A2A7A", 0, win="#FFC266", win_emit=2.2, name="houseGma")
    light_line((61, 14.75, z0 + 8.1), (71, 14.75, z0 + 8.1), 11, "lightsG")
    torus(0.55, 0.16, (x, 14.75, z0 + 2.9), "#2F6B3A", rot=(math.pi / 2, 0, 0), seg=16, mseg=6, name="wreathG")


def build_interior():
    """Toby's house inside (flat z 0 at x = 300): kitchen | partition with doorway | bathroom."""
    WK, WB = "#F3E7CF", "#BFE3EE"
    floor((34, 24), (KX + 2.0, -3.0, 0.02), planks("#C99A62", "#B9874F"))
    bx(KX + 4.3, KX + 17.8, -4.0, 8.0, 0.0, 0.06, "#E9F1F4", name="bathfloor")
    wall_x(8.0, KX - 14.0, KX + 4.3, 0.0, 12.0, [(KX - 8.5, KX - 2.5, 3.6, 8.6)], WK, "wall_kback")
    wall_x(8.0, KX + 4.3, KX + 18.0, 0.0, 12.0, [], WB, "wall_bback")
    bx(KX - 14.2, KX - 13.8, -15.0, 8.2, 0, 12.0, WK, name="wall_kl")
    bx(KX + 17.8, KX + 18.2, -15.0, 8.2, 0, 12.0, WB, name="wall_br")
    wall_y(KX + 4.3, -1.0, 8.0, 0.0, 12.0, [(1.6, 5.4, 0.0, 7.6)], WK, "wall_part")
    bx(KX - 14.2, KX + 18.2, -15.0, 8.2, 12.0, 12.3, "#FFFFFF", name="ceil_in")
    # window to the snowy back yard
    bx(KX - 8.5, KX - 2.5, 8.4, 8.5, 3.6, 8.6, mat("#EAF3FF", 0.3, emit=1.4), name="kwin")
    T = [bx(KX - 8.8, KX - 8.5, 7.6, 7.85, 3.6, 8.6, "#FFFFFF"), bx(KX - 2.5, KX - 2.2, 7.6, 7.85, 3.6, 8.6, "#FFFFFF"),
         bx(KX - 8.8, KX - 2.2, 7.6, 7.85, 8.6, 8.9, "#FFFFFF"), bx(KX - 5.65, KX - 5.35, 7.6, 7.85, 3.6, 8.6, "#FFFFFF")]
    join(T, "kwin_trim")
    # tile grid in the bathroom (thin lines)
    TL = []
    for z in range(1, 12, 2):
        TL.append(bx(KX + 4.6, KX + 17.6, 7.72, 7.78, z, z + 0.06, "#9CCAD8"))
    join(TL, "tiles")
    # counter + cabinets under the window
    join([bx(KX - 9.4, KX + 3.8, 5.4, 7.8, 0.0, 3.0, "#5F8F6F", 0.04), bx(KX - 9.6, KX + 4.0, 5.2, 7.9, 3.0, 3.3, "#EDEDED", 0.03)], "counter")
    join([cyl(0.9, 0.6, (KX + 1.5, 6.6, 3.6), "#E8463A", 24, 0.05), ball(0.3, (KX + 1.3, 6.5, 4.0), "#F2C230"), ball(0.3, (KX + 1.8, 6.7, 4.0), "#E8463A")], "fruit")
    # FRIDGE with the top freezer (left): lower body + freezer shell (open front, door on a hinge)
    fx0, fx1, fy0, fy1 = KX - 13.6, KX - 9.9, 4.4, 7.8
    D["fz"] = dict(x0=fx0, x1=fx1, y0=fy0, y1=fy1, z0=5.5, z1=8.3)
    join([bx(fx0, fx1, fy0, fy1, 0.0, 5.3, "#F4F6F8", 0.08), bx(fx1 - 0.5, fx1 - 0.25, fy0 - 0.25, fy0, 1.2, 4.2, "#B8BEC6", 0.05)], "fridge_low")
    join([bx(fx0, fx1, fy1 - 0.25, fy1, 5.3, 8.6, "#F4F6F8"), bx(fx0, fx0 + 0.25, fy0, fy1, 5.3, 8.6, "#F4F6F8"),
          bx(fx1 - 0.25, fx1, fy0, fy1, 5.3, 8.6, "#F4F6F8"), bx(fx0, fx1, fy0, fy1, 8.35, 8.6, "#F4F6F8", 0.06),
          bx(fx0, fx1, fy0, fy1, 5.3, 5.55, "#F4F6F8"),
          bx(fx0 + 0.25, fx1 - 0.25, fy1 - 0.3, fy1 - 0.25, 5.55, 8.35, mat("#DDEEFF", 0.4, emit=0.5))], "freezer_shell")
    # inside the freezer: ice trays + plain green bags (peas, no brand)
    join([bx(fx0 + 0.4, fx0 + 1.4, fy0 + 0.6, fy1 - 0.4, 5.55, 5.8, "#CFE6FA", 0.03), bx(fx0 + 0.4, fx0 + 1.4, fy0 + 0.6, fy1 - 0.4, 5.8, 6.05, "#CFE6FA", 0.03),
          ball(0.55, (fx1 - 0.85, fy0 + 1.6, 6.0), "#5DAA4A", sx=1.0, sy=1.2, sz=0.75), ball(0.5, (fx1 - 0.8, fy0 + 1.0, 6.75), "#6FBF5A", sx=1.0, sy=1.1, sz=0.7)],
         "freezer_stuff")
    fp = empty((fx0, fy0, 5.3), name="fz_doorpiv"); fp.rotation_mode = 'XYZ'
    bx(0.0, fx1 - fx0, -0.3, 0.0, 0.0, 3.3, "#F4F6F8", 0.08).parent = fp
    bx(fx1 - fx0 - 0.55, fx1 - fx0 - 0.3, -0.55, -0.3, 0.6, 2.4, "#B8BEC6", 0.05).parent = fp
    D["fzdoor"] = fp
    # magnets / drawing on the fridge
    join([bx(fx0 + 0.6, fx0 + 1.9, fy0 - 0.06, fy0, 2.5, 4.0, "#FFFFFF"), ball(0.14, (fx0 + 1.2, fy0 - 0.1, 3.6), "#E8463A")], "fridge_art")
    # BATHTUB full of snow (right)
    tx0, tx1, ty0, ty1 = KX + 8.0, KX + 15.6, 3.4, 7.6
    D["tub"] = dict(x0=tx0, x1=tx1, y0=ty0, y1=ty1, top=2.4)
    join([bx(tx0, tx1, ty0, ty1, 0.0, 2.4, "#FFFFFF", 0.25), bx(tx0 + 0.3, tx1 - 0.3, ty0 + 0.3, ty1 - 0.3, 2.3, 2.5, D["snowm"], 0.0)], "tub")
    join([ball(0.7, (tx0 + 1.5, (ty0 + ty1) / 2, 2.45), SNOW, sx=1.4, sz=0.4), ball(0.6, (tx1 - 1.6, ty0 + 1.4, 2.45), SNOW, sx=1.2, sz=0.35)], "tub_heap")
    join([cyl(0.12, 1.4, (tx1 - 0.8, ty1 - 0.6, 3.1), "#C9CDD3", 8, 0.0), box((0.8, 0.5, 0.3), (tx1 - 0.8, ty1 - 1.0, 3.8), "#C9CDD3", 0.05)], "faucet")
    bx(KX + 9.8, KX + 13.8, 7.75, 7.85, 5.0, 8.4, mat("#DDEFFF", 0.1, metal=0.4), name="mirror")
    bx(KX + 9.0, KX + 12.5, 1.4, 2.8, 0.05, 0.12, "#F29BC0", name="bathmat")
    addlight("in", point_light((KX - 6.0, -1.0, 11.2), "#FFE6C4", 900, 2.0))
    addlight("in", point_light((KX + 11.0, 1.0, 11.2), "#F4FAFF", 700, 2.0))


class Car:
    """Dad's generic box car (no logo, no glass). Local: forward -y, ground z 0. Driver seat at local x +1.2 (left)."""

    def __init__(self):
        self.root = empty((0, 0, -80), name="car"); self.root.rotation_mode = 'QUATERNION'
        R = self.root; col = "#C8372D"
        P = [box((4.8, 9.0, 1.7), (0, 0, 1.55), col, 0.35), box((4.4, 3.2, 0.4), (0, -2.6, 2.55), col, 0.2),
             box((4.4, 2.2, 0.5), (0, 3.4, 2.6), col, 0.2), box((4.6, 4.8, 0.3), (0, 0.8, 6.75), col, 0.15)]
        for sx in (-2.05, 2.05):
            for yy in (-1.45, 3.05):
                P.append(box((0.3, 0.3, 4.0), (sx, yy, 4.7), col, 0.06))
        P += [box((4.2, 0.2, 0.3), (0, -1.45, 6.6), col, 0.05)]
        for sx in (-1.6, 1.6):
            for yy in (-3.0, 3.0):
                P.append(cyl(0.9, 0.7, (sx * 1.3, yy, 0.9), "#2A2A2E", 20, 0.05, rot=(0, math.pi / 2, 0)))
                P.append(cyl(0.45, 0.74, (sx * 1.3, yy, 0.9), "#C9CDD3", 16, 0.02, rot=(0, math.pi / 2, 0)))
        P += [box((1.0, 0.2, 0.45), (-1.6, -4.52, 1.8), mat("#FFF4C8", 0.3, emit=2.0), 0.08), box((1.0, 0.2, 0.45), (1.6, -4.52, 1.8), mat("#FFF4C8", 0.3, emit=2.0), 0.08),
              box((4.0, 0.15, 0.5), (0, -4.55, 1.0), "#9A9AA0", 0.05)]
        body = joinb(P, "car_body"); body.parent = R
        S = []
        for sx in (-1.45, 1.35):
            S += [box((1.7, 1.6, 0.4), (sx, 1.0, 2.2), "#3A3A44", 0.1), box((1.7, 0.4, 2.2), (sx, 1.85, 3.3), "#3A3A44", 0.1)]
        S += [box((4.0, 2.0, 0.6), (0, 3.4, 2.2), "#3A3A44", 0.1), box((4.2, 1.0, 0.8), (0, -2.0, 2.9), "#2E2E36", 0.1)]
        S.append(torus(0.55, 0.08, (1.35, -1.25, 3.55), "#222228", rot=(math.radians(60), 0, 0), seg=20, mseg=6))
        seats = joinb(S, "car_seats"); seats.parent = R
        self.seat_z = 2.4
        # seatbelt across the passenger (local x -1.2): diagonal band, shown with the snowman
        self.belt = box((0.22, 0.06, 2.6), (0, 0, 0), "#55565E", 0.02, name="car_belt"); self.belt.parent = R
        self.belt.location = (-1.55, -0.15, 3.45); self.belt.rotation_euler = (0, math.radians(38), 0)
        show(R, False)

    def at(self, x, y, yaw=0.0):
        z = gz(x)
        self.root.location = (x, y, z)
        self.root.rotation_quaternion = Quaternion((0, 1, 0), math.atan(SL) if x < 150 else 0.0) @ Quaternion((0, 0, 1), math.radians(yaw))
        show(self.root, True)
        return self

    def world(self, p):
        return self.root.matrix_basis @ Vector(p)


# =============================================================================== CAST
def build_cast():
    toby = Toby(); dj = Dancer(); jay = Jay()
    gma = Blox("gma", skin="light", shirt="#7B4BB3", pants="#4A4A6A", shoes="#3A2A2A", arms="#7B4BB3", hair=("bun", "#D9D9DE"),
               extras=[("placket", "#F3E6F7"), ("roundglasses", "#B8892A"), ("hands",), ("pearls", "#FFFFFF"), ("scarf", "#D8262A")], face="smug")
    jmom = Blox("jmom", skin="brown", shirt="#E58A4E", pants="#3A3A5A", shoes="#5A3A2A", arms="#E58A4E", hair=("long", "#1E140E"),
                extras=[("placket", "#F6E3C8"), ("hands",)], face="happy")
    dad = Blox("dad", skin="light", shirt="#3B6FB6", pants="#6B5A45", shoes="#2A2A2A", arms="#3B6FB6",
               hair=("short", "#4A3020"), extras=[("roundglasses", "#222222"), ("hands",)], face="neutral")
    mom = Blox("mom", skin="tan", shirt="#2E8B87", pants="#2F4A7A", shoes="#F2E6D8", arms="#2E8B87",
               hair=("bun", "#5A3A22"), extras=[("hands",), ("stripe", "#F2E6D8")], face="happy")
    tw = [Townie(i, party=False) for i in range(10)]
    for i, col in ((0, "#3B82F6"), (3, "#E8463A"), (5, "#22B573"), (8, "#F2C230"), (9, "#8E5CF2"), (6, "#F25CA2")):
        tw[i]._hat("beanie", col, "#FFFFFF")
    for i, col in ((1, "#F25CA2"), (4, "#F2C230"), (6, "#2EC4D6"), (7, "#E8463A"), (2, "#22B573"), (0, "#F2C230")):
        tw[i]._extra("scarf", col)
    for i in (8, 9):
        tw[i].root.scale = (0.75, 0.75, 0.75)
    dog = Dog("dog", fur="#C8913F", dark="#8A5A2B", collar="#D8262A", scale=0.9)
    D.update(toby=toby, dj=dj, jay=jay, gma=gma, jmom=jmom, dad=dad, mom=mom, tw=tw, dog=dog)
    D["cast"] = [toby, dj.c, jay, gma, jmom, dad, mom] + tw
    D["defface"] = {"toby": "neutral", "dancer": "happy", "jay": "grin", "gma": "smug", "jmom": "happy", "dad": "neutral", "mom": "happy"}


# =============================================================================== PROPS
def build_props():
    D["props"] = []

    def reg(k, o):
        D[k] = o; D["props"].append(k); o.rotation_mode = 'XYZ'; return o

    for i in range(8):
        cup = ("#E8463A", "#3B82F6", "#F2C230", "#22B573", "#FFFFFF", "#F25CA2", "#8E5CF2", "#FF8A3D")[i]
        P = [cyl(0.32, 0.62, (0, 0, 0.31), cup, 16, 0.04), torus(0.17, 0.05, (0.36, 0, 0.33), cup, rot=(math.pi / 2, 0, 0), seg=12, mseg=5),
             cyl(0.27, 0.04, (0, 0, 0.6), "#7A4A2A", 16, 0.0), ball(0.09, (0.06, 0.03, 0.66), "#FFFFFF"), ball(0.08, (-0.08, -0.05, 0.65), "#FFFFFF")]
        reg(f"mug{i}", joinb(P, f"mug{i}"))
    # knitting: needles + red piece + yarn ball
    P = [box((1.0, 0.12, 0.7), (0, 0, 0), "#D8262A", 0.05), cyl(0.04, 1.6, (-0.25, 0, 0.35), "#C9A227", 8, 0.0, rot=(0, 0.9, 0)),
         cyl(0.04, 1.6, (0.25, 0, 0.35), "#C9A227", 8, 0.0, rot=(0, -0.9, 0))]
    reg("knit", joinb(P, "knit"))
    reg("yarn", ball(0.35, (0, 0, 0), "#D8262A", name="yarn"))
    # lawn chair (striped, aluminium)
    P = [box((2.0, 1.8, 0.15), (0, 0, 1.5), "#3BA8D8", 0.04), box((2.0, 0.15, 1.9), (0, 0.95, 2.4), "#3BA8D8", 0.04, rot=(-0.25, 0, 0)),
         box((2.0, 1.85, 0.05), (0, 0, 1.6), "#FFFFFF", 0.0)]
    for sx in (-0.95, 0.95):
        P += [cyl(0.06, 2.1, (sx, -0.4, 0.75), "#C9CDD3", 6, 0.0, rot=(0.45, 0, 0)), cyl(0.06, 2.1, (sx, 0.5, 0.75), "#C9CDD3", 6, 0.0, rot=(-0.45, 0, 0))]
    reg("lchair", joinb(P, "lchair"))
    # bird + twig + nest
    bp = empty((0, 0, -80), name="bird"); bp.rotation_mode = 'XYZ'
    P = [ball(0.36, (0, 0, 0.35), "#4A7FD0", sx=0.9, sy=1.2, sz=0.85), ball(0.25, (0, -0.06, 0.25), "#F4E4C8", sx=0.8, sy=0.9, sz=0.7),
         ball(0.24, (0, -0.32, 0.72), "#4A7FD0"), cone(0.09, 0.0, 0.25, (0, -0.6, 0.7), "#F2A830", 8, rot=(math.pi / 2, 0, 0)),
         ball(0.05, (-0.13, -0.46, 0.8), "#111111"), ball(0.05, (0.13, -0.46, 0.8), "#111111"),
         box((0.18, 0.45, 0.08), (0, 0.45, 0.45), "#3A6AB8", 0.03, rot=(-0.4, 0, 0))]
    o = joinb(P, "bird_body"); o.parent = bp
    D["wings"] = []
    for sx in (-1, 1):
        wp = empty((sx * 0.3, 0.0, 0.45), bp, f"bird_wing{sx}"); wp.rotation_mode = 'XYZ'
        box((0.5, 0.45, 0.08), (sx * 0.25, 0.05, 0), "#3A6AB8", 0.03, parent=wp)
        D["wings"].append(wp)
    for sx in (-0.1, 0.1):
        cyl(0.03, 0.3, (sx, -0.05, 0.08), "#F2A830", 6, 0.0, parent=bp)
    reg("bird", bp)
    reg("twig", joinb([cyl(0.04, 1.1, (0, 0, 0), "#7A5232", 6, 0.0, rot=(0, math.pi / 2, 0)),
                       cyl(0.03, 0.4, (0.25, 0, 0.12), "#7A5232", 6, 0.0, rot=(0, 1.0, 0))], "twig"))
    reg("twig2", joinb([cyl(0.04, 1.0, (0, 0, 0), "#7A5232", 6, 0.0, rot=(0, math.pi / 2, 0)),
                        cyl(0.03, 0.35, (-0.2, 0, 0.1), "#7A5232", 6, 0.0, rot=(0, -1.0, 0))], "twig2"))
    reg("nest", joinb([torus(0.55, 0.16, (0, 0, 0), "#8A6236", seg=16, mseg=6), cyl(0.5, 0.1, (0, 0, -0.08), "#7A5232", 16, 0.0)]
                      + [cyl(0.03, 0.9, (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.1), "#6A4A2A", 5, 0.0, rot=(0, math.pi / 2, a + 1.2)) for a in (0.3, 1.9, 3.6, 5.1)], "nest"))
    # plank (rolling the middle ball up) + giant branch arms
    reg("plank", box((1.6, 9.0, 0.25), (0, 0, 0), "#B98A55", 0.04, name="plank"))
    for i, sx in enumerate((-1, 1)):
        P = [cyl(0.32, 7.5, (sx * 3.7, 0, 0), "#6B4A2E", 8, 0.0, rot=(0, math.pi / 2, 0)),
             cyl(0.2, 2.6, (sx * 5.4, 0, 1.1), "#6B4A2E", 8, 0.0, rot=(0, sx * 0.55, 0)),
             cyl(0.16, 2.0, (sx * 2.6, 0.2, -0.9), "#6B4A2E", 8, 0.0, rot=(0, -sx * 0.7, 0)),
             cyl(0.12, 1.4, (sx * 6.8, 0, 0.6), "#6B4A2E", 6, 0.0, rot=(0, sx * 1.1, 0))]
        reg(f"branch{i}", joinb(P, f"branch{i}"))
    # snow stairs (carved into the giant's base, left side)
    P = []
    for k in range(5):
        P.append(box((2.2, 1.5, 0.9 * (k + 1)), (0, k * 1.2, 0.45 * (k + 1)), SNOW, 0.12))
    reg("stairs", joinb(P, "stairs"))
    # snow-angel imprints (fans) – scaled with the arm sweep
    for i in range(2):
        pts = [(0, 0)]
        for k in range(9):
            a = math.radians(-100 + k * 25)
            pts.append((3.6 * math.sin(a), 3.6 * math.cos(a)))
        reg(f"angel{i}", prism(pts[:1] + pts[1:], 0.04, (0, 0, -80), mat("#BDCDE6", 0.7), name=f"angel{i}"))
    # puffs (snow) – 3 groups of 9
    D["puffs"] = [[ball(0.22, (0, 0, -80), mat("#FFFFFF", 0.6, emit=0.15), name=f"puff{g}_{i}") for i in range(9)] for g in range(3)]
    # cold mist from the freezer
    D["mist"] = [ball(0.62, (0, 0, -80), mat("#F2F8FF", 0.6, emit=0.6, alpha=0.6), name=f"mist{i}") for i in range(10)]


# =============================================================================== POV hands (closet-shove)
def build_pov():
    D["pov"] = {}
    for sd in ("L", "R"):
        sx = 1 if sd == "R" else -1
        h = empty((0, 0, -80), name="povo_" + sd); h.rotation_mode = 'QUATERNION'
        box((0.72, 0.66, 0.26), (0, 0, 0.0), SKIN, 0.08, parent=h)
        for k in range(4):
            box((0.15, 0.5 - 0.07 * abs(k - 1.5), 0.2), (-0.26 + k * 0.173, 0.55 - 0.035 * abs(k - 1.5), -0.02), SKIN, 0.05, parent=h)
        box((0.2, 0.42, 0.2), (-sx * 0.47, 0.12, -0.02), SKIN, 0.05, rot=(0, 0, sx * 0.6), parent=h)
        box((0.8, 0.74, 0.16), (0, -0.12, 0.3), "#FFFFFF", 0.03, parent=h)
        box((0.7, 0.66, 6.0), (0, -0.12, 3.38), GREEN, 0.06, parent=h)
        D["pov"][sd] = h
        show(h, False)


def pov_open(S, side, palm, spread=1.4, down=2.5, back=0.6, tilt=0.0):
    M = S.camera.matrix_basis
    sh = M @ Vector(((-spread if side == "L" else spread), -down, back))
    palm = Vector(palm)
    z = (sh - palm).normalized()
    up = M.to_3x3() @ Vector((math.sin(tilt) * (1 if side == "R" else -1), math.cos(tilt), 0))
    y = (up - z * up.dot(z)).normalized()
    x = y.cross(z)
    h = D["pov"][side]; show(h, True)
    h.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion(); h.location = palm
    return palm


def gap_at(t, ths):
    """Distance of the patting palms from the snow: 0 on each THUMP."""
    best = None
    for tk in ths:
        d = t - tk
        if -0.14 <= d <= 0.16:
            best = d if best is None or abs(d) < abs(best) else best
    if best is None: return 0.75
    return 0.75 * clamp(-best / 0.12) ** 1.4 if best < 0 else 0.6 * clamp(best / 0.14)


def pov_pat(S, t, ths, P, n, w=0.85, up=0.0, one=False):
    """POV hands pat the snow at P (surface point) whose outward normal n points to the camera."""
    R, U, F = cam_axes(S)
    g = gap_at(t, ths)
    n = Vector(n).normalized()
    sides = (("R", 1),) if one else (("L", -1), ("R", 1))
    for sd, sg in sides:
        pv = Vector(P) + R * sg * (0 if one else w) + U * up + n * (g + 0.14)
        pov_open(S, sd, pv, 2.2, 3.2, 0.4, 0.12 * sg)


# =============================================================================== FX
def puff(t, t0, P, s=1.0, g=0, dur=0.42, up=0.6):
    u = (t - t0) / dur
    if not (0 <= u < 1): return
    for i, o in enumerate(D["puffs"][g % 3]):
        a = i * 2 * math.pi / 9 + 0.3
        o.hide_render = False
        r = (0.35 + 1.3 * eout(u)) * s
        o.location = Vector(P) + Vector((math.cos(a) * r, math.sin(a) * r * 0.8, (up * math.sin(a * 2.0) * 0.5 + up * 0.6) * eout(u) * s))
        k = s * (0.5 + 1.1 * eout(u / 0.3)) * (1 - u) ** 0.8
        o.scale = (k, k, k)


def mist(t, t0, P, dirv, s=1.0):
    """Cold mist rolling out of the freezer (from t0)."""
    if t < t0: return
    for i, o in enumerate(D["mist"]):
        ph = ((t - t0) * 0.55 + i / 10) % 1.0
        if t - t0 < i * 0.06: continue
        o.hide_render = False
        rs = random.Random(i * 13)
        o.location = Vector(P) + Vector(dirv) * (ph * 2.8 * s) + Vector((rs.uniform(-0.8, 0.8) * s, 0, -ph * 1.6 * s + rs.uniform(-0.4, 0.4) * s))
        k = s * (0.6 + 1.4 * ph) * (1 - ph * 0.6)
        o.scale = (k, k * 0.8, k * 0.7)


# =============================================================================== per-frame reset
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.root.parent = None
        c.root.rotation_mode = 'XYZ'
        c.at(2000 + i * 30, 2000, 0); c.pose(); c.face(D["defface"].get(c.name, "neutral" if not c.name.startswith("townie") else "happy"))
        show(c.root, True)
    D["dog"].at(2000, 2200, 0)
    for k in D["props"]:
        o = D[k]; o.parent = None; o.scale = (1, 1, 1); o.location = (0, 0, -80); show(o, False)
        if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = (1, 0, 0, 0)
        else: o.rotation_euler = (0, 0, 0)
    for w in D["wings"]: w.rotation_euler = (0, 0, 0)
    for r in D["rigs"].values(): r.hide()
    for grp in D["puffs"]:
        for o in grp: o.hide_render = True
    for o in D["mist"]: o.hide_render = True
    for h in D["pov"].values(): show(h, False)
    D["fzdoor"].rotation_euler = (0, 0, 0)
    show(D["cframe"], False); D["cframe"].location = (0, 0, -80)
    show(D["car"].root, False); D["car"].root.location = (0, 0, -80)
    D["car"].belt.hide_render = True
    D.update(tgt=None, keyp_override=None, room=None)
    setmood("day")


def place(key, loc, rot=(0, 0, 0), parent=None, scale=None):
    o = D[key]; show(o, True); o.parent = parent; o.location = Vector(loc)
    if o.rotation_mode == 'QUATERNION': o.rotation_quaternion = Euler(rot).to_quaternion()
    else: o.rotation_euler = Euler(rot)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o


# =============================================================================== people helpers
def stand(c, x, y, yaw, face=None, t=0.0, seed=0, amt=0.25, z=None, **kw):
    c.at(x, y, yaw, z=gz(x) if z is None else z); c.idle(t, seed, amt, **kw)
    if face: c.face(face)
    return c


def hold_mug(c, k, side="R", fwd=55, sip=0.0):
    sh = c.shR if side == "R" else c.shL
    f = lerp(fwd, 125, sip)
    sh.rotation_euler = (math.radians(-f), math.radians(-6 if side == "R" else 6), 0)
    h = hand_c(c, side, 1.95)
    yaw = c.root.rotation_euler.z if c.root.rotation_mode == 'XYZ' else 0.0
    place(f"mug{k}", h + Vector((0, 0, -0.35)), (0, 0, yaw + (math.pi if side == "L" else 0)), scale=c.root.scale[0])


def dancer_at(t, x, y, yaw=None, speed=1.0, amt=1.0, z=None):
    dj = D["dj"]
    if yaw is None: yaw = yaw_to(x, y, x - 2, y - 12)
    dj.at(x, y, yaw, gz(x) if z is None else z)
    dj.dance(t, speed=speed, amt=amt)
    return dj.c


def pat_pose(c, t, rate=2.2, seed=0):
    """A townie calmly patting their snowman (both arms forward, small pats)."""
    k = 0.5 + 0.5 * math.sin(t * rate * 2 * math.pi + seed)
    c.pose(armL=(70 + 12 * k, 8), armR=(70 + 12 * (1 - k), 8), head=(0, 12, 0), bob=0.03 * k)


# yard townies: (townie index, x, y, yaw_target_x, yaw_target_y)
YARD_T = [(0, -10.2, 5.8), (1, 19.6, 6.0), (2, 45.6, 5.4), (3, -5.0, -16.6), (4, 11.0, -16.6), (6, 43.2, -16.6), (7, 59.0, -16.8)]


def street_people(t, mode="yards", skip=(), mugs=True):
    """Townies in their yards next to their snowmen (proud / patting / sipping cocoa)."""
    tw = D["tw"]
    for j, (i, x, y) in enumerate(YARD_T):
        if i in skip: continue
        c = tw[i]
        south = y < 0
        sx = {0: -13, 1: 16.5, 2: 42.5, 3: -8, 4: 8, 6: 40, 7: 56}[i]
        if mode == "build":
            yaw = yaw_to(x, y, sx, -18 if south else 7)
            stand(c, x, y, yaw, None, t, i, 0.2)
            pat_pose(c, t, 1.6 + 0.2 * j, j)
        else:
            yaw = yaw_to(x, y, (x + sx) / 2, y + (9 if south else -12))
            stand(c, x, y, yaw, None, t, i, 0.3)
            if mugs and j % 2 == 0:
                hold_mug(c, j, "R", 50, 0.5 + 0.5 * math.sin(t * 1.3 + j) if mode == "sip" else 0.0)
            else:
                c.pose(armL=(10, 30), armR=(10, 30), head=(0, -4, 0))   # proud: hands on hips-ish


# =============================================================================== SHOTS
def yaw_mix(a, b, w):
    """Blend two yaw angles (deg) the short way: w = 0 -> a, 1 -> b."""
    d = (b - a + 180.0) % 360.0 - 180.0
    return a + d * w


def cheat(x, y, tx, ty, cx, cy, w=0.38):
    """Face (tx, ty) but turned w of the way toward the camera at (cx, cy): 3/4 faces, people still face each other."""
    return yaw_mix(yaw_to(x, y, tx, ty), yaw_to(x, y, cx, cy), w)


def make_shots(S):
    T = D["T"]; sp = T["span"]
    shots = []
    R = D["rigs"]
    toby, gma, jay, jmom, dad, mom, tw, dj = D["toby"], D["gma"], D["jay"], D["jmom"], D["dad"], D["mom"], D["tw"], D["dj"]

    def shot(t0, fn, place_, desc):
        shots.append((t0, fn, place_, desc))

    def W(b, i, d=None):
        L = T.get(b, [])
        if -len(L) <= i < len(L): return L[i]
        return d if d is not None else sp[b][0]

    def along(path, s):
        for a, b in zip(path, path[1:]):
            L = (b - a).length
            if s <= L: return a.lerp(b, s / L), (b - a).normalized()
            s -= L
        return path[-1], (path[-1] - path[-2]).normalized()

    def roll_axis(dv):
        return Vector((0, 0, 1)).cross(Vector((dv.x, dv.y, 0)))

    # ----------------------------------------------------------------- key positions
    F = Vector((0.92, 0.39)).normalized(); RT = Vector((F.y, -F.x)); LT = -RT     # hook camera axes (ground plane)
    TOBY0 = Vector((-3.0, 3.0))                      # Toby in his yard (hook)
    FD = (RT * 0.25 - F * 0.9).normalized()          # base -> head: the head end lies toward us, beside Toby
    H0 = TOBY0 + RT * 3.5 - F * 0.9                  # the face-down head (eye + carrot in the snow), front-right of Toby
    FB = H0 - FD * (R["A"].rb + 2 * R["A"].rm + R["A"].rh - 0.25)
    MT = Vector((3.2, 8.0))                          # Saturday snowman spot (Toby's yard)
    GS = Vector((64.5, 5.0)); GYAW = -8.0            # Grandma's snowman
    GCH = Vector((61.2, 10.4))                       # Grandma's lawn chair
    BONK = Vector((60.35, 4.6)); MB = Vector((60.05, 4.35))   # Toby's ball hits Grandma's snowman, rests at MB
    TS = Vector((55.0, 4.7))                         # Toby in Grandma's yard (sat / refrain 4)
    GT = Vector((52.5, 10.5)); GTY = -6.0            # the giant

    def gma_snowman():
        R["gsm"].stand(gp(GS.x, GS.y), GYAW, sq=1.0)

    def gma_chair(t, knit=True, face="smug", sit=True):
        yaw = yaw_to(GCH.x, GCH.y, 56, -2)
        place("lchair", gp(GCH.x, GCH.y), (0, 0, math.radians(yaw)))
        if not sit:
            place("knit", gp(GCH.x, GCH.y, 1.66), (0, 0, 0.3)); place("yarn", gp(GCH.x + 1.3, GCH.y - 0.4, 0.35))
            return
        gma.sit(GCH.x, GCH.y, yaw, seat=gz(GCH.x) + 1.45, armL=(62, -14), armR=(62, -14), head=(0, 12, 0))
        gma.face(face)
        place("yarn", gp(GCH.x + 1.3, GCH.y - 0.4, 0.35))
        if knit:
            k = math.sin(t * 9)
            gma.shL.rotation_euler = (math.radians(-(60 + 6 * k)), math.radians(-14), 0)
            gma.shR.rotation_euler = (math.radians(-(60 - 6 * k)), math.radians(14), 0)
            hc = (hand_c(gma, "L", 1.9) + hand_c(gma, "R", 1.9)) / 2
            place("knit", hc + Vector((0, 0, -0.1)), (0.3, 0, math.radians(yaw)))

    def town_day(t, dancer=(25.5, -16.4), people="yards", skip=()):
        setmood("day")
        street_people(t, people, skip)
        if dancer: dancer_at(t, dancer[0], dancer[1])

    def camxy():
        p = S.camera.matrix_basis.translation
        return p.x, p.y

    # ================= HOOK (frame 0 designed first)
    t_h1 = W("hook", 7) - 0.12                      # 'Mine'
    r1 = T["refrain1"]
    t_r1 = r1[0] - 0.05

    def hook_set(t):
        town_day(t, dancer=(23.0, 10.6), skip=(0,))
        gma_snowman(); gma_chair(t)
        ph = R["A"].fallen(FB, FD, hat_side=1.0, tiltface=1.0)
        a0, a1 = R["A"].arms                         # keep the stick arm on the outer side (sticking up); the inner one is buried
        da = [(Vector(a.matrix_basis.translation.xy) - TOBY0).length for a in (a0, a1)]
        (a0 if da[0] < da[1] else a1).hide_render = True
        return ph

    def frame0(S, t, u=None):
        ph = hook_set(t)
        hp = gp(TOBY0.x, TOBY0.y, 4.66)
        F3 = Vector((F.x, F.y, 0)); R3 = Vector((RT.x, RT.y, 0)); L3 = -R3
        cam(S, t, 0.0, t_h1, hp - F3 * 9.4 + L3 * 1.0 + Vector((0, 0, 2.6)), hp - F3 * 8.4 + R3 * 0.2 + Vector((0, 0, 2.8)),
            hp + F3 * 6 + R3 * 1.9 + Vector((0, 0, -2.9)), hp + F3 * 7 + R3 * 2.7 + Vector((0, 0, -3.0)), lens=23, k=0.3)
        cx, cy = camxy()
        lk = ramp(t, 2.05, 2.45)                                   # looks at us (deadpan), then down at it before 'Mine' 
        c = stand(toby, TOBY0.x, TOBY0.y, cheat(TOBY0.x, TOBY0.y, ph.x, ph.y, cx, cy, 0.8), "neutral", t, 1, 0.12)
        hy = (yaw_to(TOBY0.x, TOBY0.y, ph.x, ph.y) - math.degrees(c.root.rotation_euler.z) + 180) % 360 - 180
        c.pose(armL=(4, 5), armR=(4, 5), head=(clamp(hy, -55, 55) * lk, lerp(2, 18, lk), 0))

    shot(0.0, frame0, "A", "frame 0: Toby next to his face-down snowman; the row of standing snowmen down the hill (slow push)")

    def h1(S, t):                                    # low CU at snow level: the face-down head, Toby behind looking down at it
        ph = hook_set(t)
        P = Vector(ph)
        D3 = Vector((FD.x, FD.y, 0)); N3 = Vector((-FD.y, FD.x, 0))        # along the snowman / its side
        if N3.dot(Vector((-F.x, -F.y, 0))) < 0: N3 = -N3
        tp = Vector((P.x, P.y)) - Vector((D3.x, D3.y)) * 0.1 - Vector((N3.x, N3.y)) * 3.1      # Toby beside the head
        cam(S, t, t_h1, t_r1, P + D3 * 3.3 + N3 * 1.0 + Vector((0, 0, 0.5)), P + D3 * 2.9 + N3 * 0.9 + Vector((0, 0, 0.55)),
            P - D3 * 0.2 - N3 * 0.6 + Vector((0, 0, 0.95)), lens=22)
        cx, cy = camxy()
        c = stand(toby, tp.x, tp.y, cheat(tp.x, tp.y, P.x, P.y, cx, cy, 0.55), "neutral", t, 1, 0.06)
        c.pose(armL=(4, 4), armR=(4, 4), head=(0, 22, 0))

    shot(t_h1, h1, "A", "CU at snow level: the face-down head + carrot in the snow, Toby behind looking down at it")

    # ================= REFRAIN 1 (POV, one shot: one pat per THUMP, the stack grows, then it tips over)
    B1 = Vector((0.5, 8.6))
    t_f0 = W("falls", 0) - 0.04

    def r1_shot(S, t):
        town_day(t, dancer=None)
        rg = R["A"]
        k = sum(1 for x in r1 if t >= x - 0.08)
        parts = ["bot"] + (["mid"] if k >= 2 else []) + (["head", "hat"] if k >= 3 else []) + (["armL", "armR"] if k >= 4 else [])
        off = {}
        for i, pn in ((1, "mid"), (2, "head"), (2, "hat")):
            u = clamp((t - (r1[i] - 0.1)) / 0.1)
            off[pn] = (0, 0, 1.6 * (1 - eout(u)))
        tip = 92 * ein(clamp((t - (r1[4] + 0.05)) / 0.42))
        st = rg.stand(gp(B1.x, B1.y), 0, tilt=tip, tdir=(0.85, 0.5), parts=parts, off=off, settle=clamp((tip - 60) / 30))
        base = gp(B1.x, B1.y)
        jolt = 0.05 * (1 if gap_at(t, r1) < 0.08 else 0)
        C(S, base + Vector((-0.4, -6.6, 5.0 + jolt)), base + Vector((0.4, 0, 2.6)), 24, 0, 0, t)
        tg = [(base + Vector((0, -rg.rb * 0.92, rg.rb * 0.62)), (0, -1, 0.3), 1.25),
              (base + Vector((0, -rg.rm * 0.95, st["zm"])), (0, -1, 0), 1.05),
              (base + Vector((0, -rg.rh * 0.9, st["zh"] - 0.15)), (0, -1, 0), 0.95),
              (base + Vector((0, -rg.rm * 0.95, st["zm"] + 0.25)), (0, -1, 0), 1.1),
              (base + Vector((0, -rg.rb * 0.97, rg.rb * 1.05)), (0, -1, 0.1), 1.2)]
        i = min(4, max(0, sum(1 for x in r1 if t >= x - 0.12) - 1))
        if t < r1[4] + 0.18:
            P, n, w = tg[i]
            pov_pat(S, t, r1, P, n, w=w)
        for j, x in enumerate(r1):
            P, n, w = tg[j]
            puff(t, x, P + Vector(n) * 0.15, 0.5, j % 3)
        puff(t, r1[4] + 0.46, base + Vector((3.6, 2.0, 0.4)), 1.3, 2, 0.5)

    shot(t_r1, r1_shot, "A", "REFRAIN 1 POV: pat bottom / middle / head / arms / belly - it tips over")

    # ================= FALLS: one leaned / one rolled (travel along Toby's yard) -> one rolled into Jay's house (drone)
    SA = Vector((-3.8, 8.8)); SB = Vector((5.0, 8.8)); TF = Vector((0.6, 5.4))
    t_roll = W("falls", 3)
    t_f1 = W("falls", 4) - 0.05

    def f0(S, t):
        town_day(t, dancer=(12.6, 11.2))
        lean = 6 + 18 * ramp(t, t_f0 - 0.2, W("falls", 1) + 0.6)
        R["A"].stand(gp(SA.x, SA.y), 8, tilt=lean, tdir=(-1, 0.2))
        rg = R["B"]
        u = clamp((t - (t_roll - 0.12)) / 0.6)
        if u <= 0:
            rg.stand(gp(SB.x, SB.y), -6)
        else:
            dx = 6.0 * ein(u) + 1.5 * u
            rg.ball_at("bot", gp(SB.x + dx, SB.y - 0.25 * dx, rg.rb), axis=roll_axis(Vector((1, -0.25))), ang=dx / rg.rb)
            st = rg.stack(0)
            drop = clamp((t - (t_roll - 0.04)) / 0.22)
            zd = lerp(st["zm"], rg.rm * 0.98, ein(drop))
            rg.stand(gp(SB.x, SB.y), -6, parts=("mid", "head", "hat", "armL", "armR"),
                     off={k: (0, 0, (zd - st["zm"])) for k in ("mid", "head", "hat", "armL", "armR")})
        cam(S, t, t_f0, t_f1, gp(-3.2, -4.6, 7.8), gp(2.4, -5.0, 7.6), gp(-1.8, 7.6, 2.8), gp(3.8, 7.6, 2.4), lens=24)
        cx, cy = camxy()
        hk = ramp(t, W("falls", 2) - 0.3, W("falls", 3) - 0.05)
        tgt = SA.lerp(SB, hk)
        c = stand(toby, TF.x, TF.y, cheat(TF.x, TF.y, tgt.x, tgt.y, cx, cy, 0.55), "neutral", t, 3, 0.1)
        c.pose(armL=(4, 4), armR=(4, 4), head=(0, 4, 0))

    shot(t_f0, f0, "A", "travel along Toby's yard: one leans (Toby deadpan beside it), another's round bottom rolls out")

    path_j = [Vector((13.0, 3.8)), Vector((21.5, 1.8)), Vector((26.8, 2.4)), Vector((28.3, 6.0)), Vector((28.3, 19.5))]
    Lj = sum((b - a).length for a, b in zip(path_j, path_j[1:]))
    t_in = W("falls", 8) + 0.22

    def f1(S, t):
        town_day(t, dancer=(24.0, -16.6), skip=(1,))
        rg = R["A"]
        s_in = Lj - 4.5
        u = (t - t_f1) / (t_in - t_f1)
        s = s_in * (0.12 + 0.88 * u) if u <= 1 else s_in + 6.0 * (u - 1) * (t_in - t_f1)
        s = min(s, Lj)
        p, dv = along(path_j, s)
        zz = gz(p.x) + rg.rb if p.y < 12.6 else lerp(gz(p.x) + rg.rb, D["jay_zd"] + rg.rb, clamp((p.y - 12.6) / 1.0))
        rg.ball_at("bot", Vector((p.x, p.y, zz)), axis=roll_axis(dv), ang=s / rg.rb)
        jx, jy = 25.7, 13.4
        base_yaw = yaw_to(jx, jy, 20, 0)
        look = yaw_to(jx, jy, p.x, p.y)
        c = stand(jay, jx, jy, base_yaw, "grin" if t < t_in - 0.25 else "shocked", t, 4, 0.1, z=D["jay_zd"])
        hy = clamp((look - base_yaw + 180) % 360 - 180, -85, 85)
        c.pose(armL=(4, 4), head=(hy, 4, 0))
        hold_mug(c, 1, "R", 55)
        uu = clamp((t - t_f1) / (sp["falls"][1] - t_f1))
        cam(S, t, t_f1, sp["falls"][1], gp(14.0, -4.6, 8.4), gp(22.8, 2.6, 7.0), gp(p.x, p.y, 1.2).lerp(gp(27.6, 12.4, 2.6), ease(uu)),
            None, lens=22, lens1=24, k=0.3)

    shot(t_f1, f1, "A", "drone down the street after a snowball: through Jay's open door, Jay's head follows it in")

    # ================= CARROT: Jay's living room through the window, Toby outside
    t_framed = W("carrot", 2)

    def c0(S, t):
        town_day(t, dancer=None)
        zr = D["jay_zr"]
        cam(S, t, sp["carrot"][0], sp["carrot"][1], gp(32.4, 5.4, 7.4), gp(32.8, 6.6, 7.0), Vector((33.6, 18.0, zr + 2.6)),
            Vector((33.6, 18.0, zr + 2.8)), lens=24)
        cx, cy = camxy()
        u = ramp(t, t_framed - 0.35, t_framed + 0.15)
        place("cframe", (33.2, 20.75, lerp(zr + 3.2, zr + 4.7, eout(u))), (0, 0, 0), scale=1.25)
        mx, my = 31.3, 19.0
        c = stand(jmom, mx, my, cheat(mx, my, 33.0, 21, cx, cy, 0.6 + 0.3 * u), "happy" if u < 0.9 else "grin", t, 5, 0.1, z=zr)
        if u < 1:
            c.pose(armL=(150 - 10 * u, -12), armR=(150 - 10 * u, 12), head=(0, -12, 0))
        else:
            c.pose(armL=(20, 10), armR=(35, 8), head=(-6, -4, 0))
        jx, jy = 35.0, 18.6
        n = nod(t, t_framed + 0.25, 16, 0.4)
        c2 = stand(jay, jx, jy, cheat(jx, jy, 33.0, 21, cx, cy, 0.6), "grin", t, 6, 0.08, z=zr)
        c2.pose(armL=(6, 4), armR=(6, 4), head=(0, 6 + n, 0))

    shot(sp["carrot"][0], c0, "A", "Jay's window from the street: his mom hangs the framed carrot, Jay nods; Toby outside, deadpan")

    # ================= DENT: Grandma's yard (one shot: push in to the dent, then the Dancer bumps it)
    t_dent = W("dent", 3)
    t_never = W("dent", 4)
    t_bump = W("dent", 5) - 0.02

    def d0(S, t):
        town_day(t, dancer=None, skip=(7,))
        gma_snowman(); gma_chair(t, sit=False)
        seat = R["gsm"].seat(gp(GS.x, GS.y), GYAW)
        if t < t_never - 0.2:
            cam(S, t, sp["dent"][0], t_dent + 0.2, gp(GS.x - 4.0, GS.y - 13.5, 7.4), seat + Vector((-0.5, -4.8, 3.3)),
                gp(GS.x + 1.0, GS.y, 2.4), seat + Vector((0, 0.3, -0.1)), lens=24, k=0.3)
        else:
            cam(S, t, t_never - 0.2, t_bump - 0.1, seat + Vector((-0.5, -4.8, 3.3)), gp(GS.x - 2.2, GS.y - 14.0, 6.6),
                seat + Vector((0, 0.3, -0.1)), gp(GS.x - 1.0, GS.y, 2.5), lens=24, lens1=22, k=0.0)
            if t > t_bump - 0.1:
                cam(S, t, t_bump - 0.1, sp["dent"][1], gp(GS.x - 2.2, GS.y - 14.0, 6.6), gp(GS.x - 1.8, GS.y - 14.6, 6.6),
                    gp(GS.x - 1.0, GS.y, 2.5), gp(GS.x - 0.7, GS.y, 2.5), lens=22, k=1.0)
        cx, cy = camxy()
        gx, gy = GS.x + 3.9, GS.y - 2.3
        c = stand(gma, gx, gy, cheat(gx, gy, GS.x, GS.y, cx, cy, 0.55), "smug", t, 8, 0.12)
        c.pose(armL=(6, 6), head=(0, 4, 0))
        hold_mug(c, 3, "R", 55, 0.6 * ramp(t, t_never - 0.3, t_never + 0.3) * (1 - ramp(t, t_bump + 0.2, t_bump + 0.5)))
        u = clamp((t - (t_never - 0.45)) / (t_bump - t_never + 0.45))
        bx_ = lerp(GS.x - 8.0, GS.x - 3.75, u)
        if t > t_bump: bx_ = GS.x - 3.75 - 2.2 * eout(clamp((t - t_bump) / 0.35))
        if t > t_never - 0.6:
            dancer_at(t, bx_, GS.y - 1.4, yaw_to(bx_, GS.y - 1.4, cx, cy) - 25, amt=0.8)
            if t_bump < t < t_bump + 0.45: dj.c.face("shocked")
        if t_bump <= t <= t_bump + 0.4:
            puff(t, t_bump, gp(GS.x - 2.5, GS.y - 1.0, 1.4), 0.6, 0)

    shot(sp["dent"][0], d0, "B", "Grandma's yard: push in to the DENT (Grandma smug with cocoa) -> pull back: the Dancer bumps it, it does not move")

    # ================= TRAIN: kitchen, freezer mist, knuckles
    FZ = D["fz"]
    fzc = Vector(((FZ["x0"] + FZ["x1"]) / 2, (FZ["y0"] + FZ["y1"]) / 2, (FZ["z0"] + FZ["z1"]) / 2))
    FZB = Vector((fzc.x + 0.2, fzc.y - 0.2, FZ["z0"] + 0.05))

    def interior(t):
        setmood("in"); D["room"] = "IN"

    def fz_door(u):
        D["fzdoor"].rotation_euler = (0, 0, math.radians(-115 * eout(u)))

    def fz_mist(t, t0):
        mist(t, t0, Vector((fzc.x + 0.4, FZ["y0"] - 0.3, FZ["z0"] + 0.4)), (0.45, -1, 0), 1.0)

    def tr(S, t):
        interior(t)
        fz_door(ramp(t, sp["train"][0] - 0.05, sp["train"][0] + 0.3))
        fz_mist(t, sp["train"][0] + 0.05)
        R["mf"].stand(FZB, 0, tilt=6, tdir=(1, 0), parts=("bot", "mid", "head"))
        cam(S, t, sp["train"][0], sp["refrain2"][0], Vector((KX - 3.6, -5.6, 6.6)), Vector((KX - 4.2, -4.8, 6.5)), Vector((KX - 10.4, 3.6, 5.4)),
            Vector((KX - 10.2, 3.4, 5.4)), lens=24)
        cx, cy = camxy()
        k = ramp(t, W("train", 2) - 0.1, W("train", 2) + 0.2)
        tx, ty = KX - 8.1, 3.2
        c = stand(toby, tx, ty, cheat(tx, ty, fzc.x, fzc.y + 0.5, cx, cy, 0.62), "determined", t, 9, 0.08)
        crack = math.sin(t * 40) * k
        c.pose(armL=(70 + 4 * crack, -20), armR=(70 - 4 * crack, -20), head=(-8, -4, 0))

    shot(sp["train"][0], tr, "C", "kitchen: Toby opens the freezer, cold mist rolls over his deadpan face, he cracks his knuckles")

    # ================= REFRAIN 2: POV training (freezer x2, bathtub x2, Dad's car x1)
    r2 = T["refrain2"]
    TUB = D["tub"]
    tubc = Vector(((TUB["x0"] + TUB["x1"]) / 2 + 0.6, (TUB["y0"] + TUB["y1"]) / 2 - 0.1, TUB["top"]))

    def r2a(S, t):
        interior(t); fz_door(1.0)
        rg = R["mf"]; b = FZB
        parts = ("bot", "mid", "head") if t >= r2[1] - 0.08 else ("bot", "mid")
        u = clamp((t - (r2[1] - 0.1)) / 0.1)
        st = rg.stand(b, 0, tilt=6, tdir=(1, 0), parts=parts, off={"head": (0, 0, 0.6 * (1 - eout(u)))})
        C(S, b + Vector((0.15, -4.9, 1.3)), b + Vector((0, 0, 0.65)), 26, 0, 0, t)
        P = b + Vector((0, -rg.rm, st["zm"])) if t < r2[1] - 0.1 else b + Vector((0, -rg.rh, st["zh"]))
        pov_pat(S, t, r2[:2], P, (0, -1, 0), w=0.75)
        puff(t, r2[0], b + Vector((0, -rg.rm, st["zm"])), 0.3, 0); puff(t, r2[1], b + Vector((0, -rg.rh, st["zh"])), 0.25, 1)

    shot(r2[0] - 0.05, r2a, "C", "REFRAIN 2 POV: the freezer snowman (2 pats, head on)")

    def r2b(S, t):
        interior(t)
        rg = R["mt"]; b = Vector((tubc.x, tubc.y, TUB["top"] + 0.05))
        parts = ("bot", "mid", "head", "hat") if t >= r2[3] - 0.08 else ("bot", "mid")
        u = clamp((t - (r2[3] - 0.1)) / 0.1)
        st = rg.stand(b, 0, tilt=5, tdir=(-1, 0), parts=parts, off={"head": (0, 0, 0.9 * (1 - eout(u))), "hat": (0, 0, 0.9 * (1 - eout(u)))})
        C(S, b + Vector((0.3, -6.2, 2.8)), b + Vector((0, 0, 1.3)), 24, 0, 0, t)
        P = b + Vector((0, -rg.rm, st["zm"])) if t < r2[3] - 0.1 else b + Vector((0, -rg.rh, st["zh"]))
        pov_pat(S, t, r2[2:4], P, (0, -1, 0), w=0.95)
        puff(t, r2[2], b + Vector((0, -rg.rm, st["zm"])), 0.45, 0); puff(t, r2[3], b + Vector((0, -rg.rh, st["zh"])), 0.4, 1)

    shot(r2[2] - 0.05, r2b, "C", "REFRAIN 2 POV: the bathtub snowman (2 pats, head on)")

    CARP = Vector((8.5, 7.2))

    def car_park():
        car = D["car"]; car.at(CARP.x, CARP.y, 0)
        return car

    def car_snowman(car, tip=0.0):
        rg = R["mc"]
        base = car.world((-1.55, 0.9, car.seat_z))
        rg.stand(base, 0, tilt=tip, tdir=(1, 0), parts=("bot", "mid", "head", "hat"))
        q = car.root.rotation_quaternion
        for o in (rg.bot, rg.mid, rg.head, rg.hat):
            M = o.matrix_basis.copy()
            loc = M.translation - base
            o.matrix_basis = Matrix.Translation(base + q @ loc) @ q.to_matrix().to_4x4() @ M.to_3x3().to_4x4()
        car.belt.hide_render = False
        return rg

    def dad_in_car(car, head=(0, 0, 0), face="neutral", lean=0.0):
        dad.root.parent = car.root
        dad.sit(1.35, 1.1, 0, seat=car.seat_z - 0.05, armL=(lerp(70, 2, lean), -4), armR=(70, -6), head=head)
        dad.face(face)

    def r2c(S, t):
        town_day(t, dancer=None)
        car = car_park()
        rg = car_snowman(car)
        dad_in_car(car, head=(-40, 0, 0))
        mid = car.world((-1.55, 0.9, car.seat_z + rg.stack()["zm"]))
        C(S, car.world((-8.2, -0.4, 3.9)), car.world((-0.4, 1.0, 3.7)), 26, 0, 0, t)
        pov_pat(S, t, r2[4:], mid + Vector((-rg.rm * 0.85, -0.2, -0.35)), (-1, 0, 0.0), w=0.0, one=True)
        puff(t, r2[4], mid + Vector((-rg.rm, 0, 0)), 0.4, 2)

    shot(r2[4] - 0.05, r2c, "A", "REFRAIN 2 POV: through the car window, the buckled snowman in Dad's passenger seat (Dad beside it), one pat")

    # ================= PLACES: kitchen -> bathroom (one travelling shot), then Dad in the car
    t_p1 = W("places", 6) - 0.1

    def p0(S, t):
        interior(t)
        fz_door(1.0)
        R["mf"].stand(FZB, 0, tilt=6, tdir=(1, 0), parts=("bot", "mid", "head"))
        ta, tb = W("places", 3) + 0.3, W("places", 5) - 0.05          # travel between 'freezer.' and 'bathtub.'
        if t < ta:
            cam(S, t, sp["places"][0], ta, Vector((KX - 5.4, -9.6, 7.0)), Vector((KX - 4.4, -10.0, 6.9)), Vector((KX - 9.6, 3.4, 5.0)),
                Vector((KX - 9.0, 3.4, 4.9)), lens=24)
        elif t < tb:
            cam(S, t, ta, tb, Vector((KX - 4.4, -10.0, 6.9)), Vector((KX + 10.4, -9.6, 6.3)), Vector((KX - 9.0, 3.4, 4.9)),
                Vector((KX + 10.6, 3.8, 3.3)), lens=24, k=0.0)
        else:
            cam(S, t, tb, t_p1, Vector((KX + 10.4, -9.6, 6.3)), Vector((KX + 11.0, -8.6, 6.1)), Vector((KX + 10.6, 3.8, 3.3)),
                Vector((KX + 10.8, 3.8, 3.2)), lens=24)
        cx, cy = camxy()
        mx, my = KX - 7.0, 2.6
        c = stand(mom, mx, my, yaw_mix(yaw_to(mx, my, cx, cy), yaw_to(mx, my, fzc.x, fzc.y), 0.35), "shocked", t, 10, 0.1)
        c.pose(armL=(40, -6), armR=(10, 8), head=(0, -4, 0))
        aim_arm(c, "L", fzc + Vector((0.5, -1.0, -0.3)))
        rg = R["mt"]; b = Vector((tubc.x, tubc.y, TUB["top"] + 0.05))
        rg.stand(b, 0, tilt=5, tdir=(-1, 0), parts=("bot", "mid", "head", "hat"))
        toby.sit(TUB["x0"] + 1.7, TUB["y0"] + 0.1, 8, seat=TUB["top"] - 0.1, armL=(78, -32), armR=(78, -32), head=(10, 0, 0))
        toby.face("neutral")

    shot(sp["places"][0], p0, "C", "travel kitchen -> bathroom: Mom shocked at the freezer snowman (peas) -> Toby on the tub edge, the tub snowman")

    def p1(S, t):
        town_day(t, dancer=(21.0, -15.8))
        car = car_park()
        car_snowman(car)
        cam(S, t, t_p1, sp["turn"][0], car.world((0.6, -10.6, 4.6)), car.world((0.6, -9.6, 4.5)), car.world((-0.2, 0.6, 4.2)), lens=26)
        lk = ramp(t, W("places", 7) + 0.05, W("places", 7) + 0.3)
        dad_in_car(car, head=(lerp(-48, 0, lk), 0, 0))
        tx, ty = CARP.x - 4.3, CARP.y - 1.6
        cx, cy = camxy()
        stand(toby, tx, ty, cheat(tx, ty, CARP.x, CARP.y, cx, cy, 0.5), "neutral", t, 11, 0.08).pose(armL=(4, 4), armR=(4, 4), head=(-10, 4, 0))

    shot(t_p1, p1, "A", "Dad's car in the driveway: the snowman buckled in next to him, Dad looks at it, then at us; Toby by the car")

    # ================= TURN: the car rolls out at walking pace, the snowman tips onto Dad's shoulder
    t_turn = W("turn", 5)

    def car_path(t):
        s = clamp((t - sp["turn"][0] + 0.2) / (sp["turn"][1] - sp["turn"][0] + 0.2))
        y0, y1 = CARP.y, 1.0
        if s < 0.45:
            u = s / 0.45
            return Vector((CARP.x, lerp(y0, y1, u * u * 0.3 + u * 0.7))), 0.0
        u = (s - 0.45) / 0.55
        ph = math.radians(70 * u)
        Rr = 5.0
        return Vector((CARP.x - Rr + Rr * math.cos(ph), y1 - Rr * math.sin(ph))), -math.degrees(ph)

    def t0s(S, t):
        town_day(t, dancer=(21.0, -15.8))
        p, yaw = car_path(t)
        car = D["car"]; car.at(p.x, p.y, yaw)
        tip = 14 * eout(clamp((t - (t_turn - 0.15)) / 0.45))
        car_snowman(car, tip)
        dad_in_car(car, head=(-6 - 18 * clamp(tip / 14), 0, 12 * clamp(tip / 14)), lean=clamp(tip / 14))
        cam(S, t, sp["turn"][0], sp["turn"][1], gp(-1.6, -11.6, 6.6), gp(-0.4, -11.2, 6.4), gp(6.6, 2.4, 3.2), gp(6.0, 0.2, 3.2), lens=24)
        cx, cy = camxy()
        tx, ty = 1.6, 2.2
        stand(toby, tx, ty, cheat(tx, ty, p.x, p.y, cx, cy, 0.4), "neutral", t, 12, 0.08).pose(armL=(4, 4), armR=(4, 4), head=(-12, 4, 0))

    shot(sp["turn"][0], t0s, "A", "from the street: the car turns out of the driveway at walking pace, the snowman tips onto Dad; Toby on the sidewalk")

    # ================= DAY: Snowman Saturday - Toby rolls a huge ROUND ball toward us, the whole street builds below
    r3 = T["refrain3"]
    CROWD = [(1, 7.2, 4.2), (5, 10.9, 6.6), (0, 13.9, 4.4), (4, 16.6, 2.6)]

    def saturday_people(t, mode="build", watch=False, dancer=(25.5, -16.4)):
        town_day(t, dancer=dancer, people=mode, skip=(0, 1, 4) if watch else ())
        dxp = 11.6 + 0.8 * math.sin(t * 1.5)
        d = D["dog"]; d.at(dxp, -0.6, 90, gz(dxp)); d.pose(head=(10 * math.sin(t * 3), 0), tail=30 * math.sin(t * 14))
        for i, x, y in ((8, 17.5, -0.6), (9, 20.2, -0.9)):
            c = stand(tw[i], x, y, yaw_to(x, y, MT.x, MT.y), "happy", t, i, 0.2)
            c.pose(armL=(30 + 20 * math.sin(t * 5 + i), 30), armR=(30 - 20 * math.sin(t * 5 + i), 30), bob=0.1 * abs(math.sin(t * 5 + i)))
        gma_snowman(); gma_chair(t)

    def day(S, t):
        saturday_people(t, "build")
        rg = R["main"]
        cam(S, t, sp["day"][0], r3[0] - 0.05, gp(-4.4, 13.4, 9.6), gp(-3.2, 12.6, 9.2), gp(10.0, 1.6, 0.6), gp(9.4, 2.2, 0.8), lens=22)
        u = ramp(t, sp["day"][0] - 0.3, r3[0] - 0.05)
        P0 = Vector((MT.x + 5.2, MT.y - 4.4)); P1 = Vector((MT.x, MT.y))
        p = P0.lerp(P1, u); dv = (P1 - P0).normalized()
        rg.ball_at("bot", gp(p.x, p.y, rg.rb), axis=roll_axis(dv), ang=(p - P0).length / rg.rb)
        tp = p - dv * (rg.rb + 1.25)
        c = stand(toby, tp.x, tp.y, yaw_to(tp.x, tp.y, p.x, p.y), "determined", t, 13, 0.05)
        c.pose(armL=(86, -4), armR=(86, -4), legL=22 * math.sin(t * 10), legR=-22 * math.sin(t * 10), lean=8, head=(0, 4, 0))

    shot(sp["day"][0], day, "A", "Snowman Saturday: Toby rolls a huge ROUND ball toward us, every yard builds down the hill, Grandma knits at the bottom")

    # ================= REFRAIN 3: POV side-on (the street watching) -> wide: belly thump, the ball turns, rolls out
    def crowd_watch(t, clap=True, shocked_after=None):
        for j, (i, x, y) in enumerate(CROWD):
            sh = shocked_after is not None and t > shocked_after
            c = stand(tw[i], x, y, yaw_to(x, y, MT.x, MT.y), "shocked" if sh else "happy", t, i, 0.2)
            cl = abs(math.sin(t * 16 + j)) if (clap and not sh) else 0
            c.pose(armL=(70, 20 - 18 * cl), armR=(70, 20 - 18 * cl), head=(0, -4, 0))
            if sh and j % 2 == 0:
                hold_mug(c, 5 + j, "R", 50, 0.6)

    def r3a(S, t):
        saturday_people(t, "yards", watch=True)
        crowd_watch(t, clap=False)
        rg = R["main"]; base = gp(MT.x, MT.y)
        k = sum(1 for x in r3 if t >= x - 0.08)
        parts = ["bot"] + (["mid"] if k >= 2 else []) + (["head", "hat", "armL", "armR"] if k >= 3 else [])
        off = {}
        for i, pn in ((1, "mid"), (2, "head"), (2, "hat"), (2, "armL"), (2, "armR")):
            u = clamp((t - (r3[i] - 0.1)) / 0.1)
            off[pn] = (0, 0, 1.8 * (1 - eout(u)))
        st = rg.stand(base, 0, parts=parts, off=off, nose=k >= 4)
        C(S, base + Vector((-6.6, -2.2, 5.1)), base + Vector((1.6, 0.4, 2.9)), 22, 0, 0, t)
        tg = [(base + Vector((-rg.rb * 0.95, 0, rg.rb)), (-1, 0, 0), 1.2), (base + Vector((-rg.rm * 0.95, 0, st["zm"])), (-1, 0, 0), 1.0),
              (base + Vector((-rg.rh * 0.9, 0, st["zh"])), (-1, 0, 0.1), 0.9), (base + Vector((-0.3, -rg.rh * 0.95, st["zh"])), (-0.6, -0.8, 0), 0.0)]
        i = min(3, max(0, sum(1 for x in r3 if t >= x - 0.12) - 1))
        P, n, w = tg[i]
        pov_pat(S, t, r3[:4], P, n, w=w, one=(i == 3))
        for j, x in enumerate(r3[:4]):
            Pj, nj, _ = tg[j]
            puff(t, x, Pj + Vector(nj) * 0.15, 0.55, j % 3)

    shot(r3[0] - 0.05, r3a, "A", "REFRAIN 3 POV side-on: bottom / middle / head / carrot - the street watching down the hill")

    # rolling path of the three balls: Toby's yard -> the sidewalk -> down the street -> Grandma's yard (BONK)
    t_rollout = W("rolled", 1) - 0.12
    t_bonk = W("rolled", 7) + 0.05
    path_r = [Vector((MT.x, MT.y)), Vector((5.6, 2.6)), Vector((10.0, 0.9)), Vector((52.0, 0.9)), Vector((56.0, 1.4)), BONK]
    Lr = sum((b - a).length for a, b in zip(path_r, path_r[1:]))
    MID_STOP, HEAD_STOP = 4.4, 8.0

    def roll_s(t, delay=0.0, stop=0.0):
        u = (t - t_rollout - delay) / (t_bonk - t_rollout)
        if u <= 0: return 0.0
        return min(Lr * u ** 1.55, Lr - stop)

    def roll_parts(t):
        """Bottom ball bonks Grandma's snowman and rests at MB; the middle + head roll after it and stop behind."""
        rg = R["main"]
        s = roll_s(t)
        if t > t_bonk:
            k = eout(clamp((t - t_bonk) / 0.3))
            p = BONK.lerp(MB, k); dv = (BONK - path_r[-2]).normalized(); s = Lr - (p - BONK).length
        else:
            p, dv = along(path_r, s)
        rg.ball_at("bot", gp(p.x, p.y, rg.rb), axis=roll_axis(dv), ang=s / rg.rb)
        st = rg.stack(0)
        for k_, (pn, r, dl, stop) in enumerate((("mid", rg.rm, 0.22, MID_STOP), ("head", rg.rh, 0.4, HEAD_STOP))):
            s2 = roll_s(t, dl, stop)
            if s2 <= 0:
                u0 = clamp((t - t_rollout - dl + 0.15) / 0.2)
                z = lerp(st["zm"] if pn == "mid" else st["zh"], r, ein(u0))
                rg.ball_at(pn, gp(MT.x + 0.3 * k_, MT.y - 0.2, z))
            else:
                q, dv2 = along(path_r, s2)
                if pn == "head" and s2 >= Lr - stop - 0.01:
                    head_rest()
                else:
                    rg.ball_at(pn, gp(q.x, q.y, r * (0.96 if pn == "head" else 1.0)), axis=roll_axis(dv2), ang=s2 / r)
        return p

    def head_rest():
        rg = R["main"]
        q2, d2 = along(path_r, Lr - HEAD_STOP)
        rg.ball_at("head", gp(q2.x, q2.y, rg.rh * 0.9), face_down=True, yaw=yaw_to(q2.x, q2.y, q2.x + 1.0, q2.y - 0.35), tiltface=0.62)
        return q2

    def lying_main(bot=True):
        rg = R["main"]
        if bot: rg.ball_at("bot", gp(MB.x, MB.y, rg.rb))
        q1, d1 = along(path_r, Lr - MID_STOP)
        rg.ball_at("mid", gp(q1.x, q1.y, rg.rm), axis=roll_axis(d1), ang=(Lr - MID_STOP) / rg.rm)
        q2 = head_rest()
        return q1, q2

    def r3b(S, t):
        saturday_people(t, "yards", watch=True)
        crowd_watch(t, clap=t < t_rollout, shocked_after=t_rollout + 0.15)
        rg = R["main"]; base = gp(MT.x, MT.y)
        cam(S, t, r3[4] - 0.05, W("rolled", 4) - 0.04, gp(MT.x - 11.2, MT.y - 9.8, 9.6), gp(MT.x - 9.8, MT.y - 10.4, 9.4),
            gp(MT.x + 0.2, MT.y - 0.4, 2.6), gp(MT.x + 3.4, MT.y - 2.4, 2.0), lens=22)
        cx, cy = camxy()
        if t < t_rollout:
            wob = 6 * math.sin((t - r3[4]) * 14) * ramp(t, r3[4] + 0.1, t_rollout) if t > r3[4] else 0
            rg.stand(base, 0, spin=math.radians(wob * 1.2), tilt=abs(wob) * 0.4, tdir=(1, -0.3))
        else:
            roll_parts(t)
        tx, ty = MT.x - 4.5, MT.y + 0.4
        c = stand(toby, tx, ty, cheat(tx, ty, MT.x, MT.y, cx, cy, 0.4), "neutral", t, 14, 0.08)
        hit = clamp(1 - abs(t - r3[4]) / 0.12)
        c.pose(armR=(82 + 12 * hit, 10) if t < r3[4] + 0.2 else (lerp(82, 18, ramp(t, r3[4] + 0.2, r3[4] + 0.4)), 6), armL=(6, 4), head=(0, 6, 0))
        if t > t_rollout:
            c.pose(armL=(6, 4), armR=(18, 4), head=(clamp((t - t_rollout) * 110, 0, 55), 8, 0))
        puff(t, r3[4], base + Vector((-1.3, 0, 1.5)), 0.7, 0)

    shot(r3[4] - 0.05, r3b, "A", "wide: Toby's proud belly thump, the street claps - the ROUND bottom ball turns and rolls out")

    t_rd = W("rolled", 4) - 0.04

    def rd(S, t):
        saturday_people(t, "yards", watch=False, dancer=None)
        p = roll_parts(t)
        smax = Lr - 9.0
        sc = smax * math.tanh(max(roll_s(t), roll_s(t_rd)) / smax)
        pc, _ = along(path_r, sc)
        cam_p = gp(pc.x, pc.y, 0) + Vector((-13.5, -10.5, 10.0)); cam_p.z = gz(pc.x - 13.5) + 10.0
        tg = gp(pc.x + 9.0, pc.y + 2.6, -0.5)
        kf = ease(clamp((t - (t_bonk - 0.75)) / 0.75))
        cam_p = cam_p.lerp(gp(51.0, -7.6, 8.0), kf); tg = tg.lerp(gp(61.0, 4.6, 1.6), kf)
        C(S, cam_p, tg, 24, 0, 0, t)
        for j, (i, x, y) in enumerate(((2, 33.0, 0.6), (6, 44.0, 0.4))):
            sb = roll_s(t); pb, _ = along(path_r, sb)
            near = clamp(1 - (x - pb.x) / 9.0) if pb.x < x + 3 else 1.0
            yy = y + 3.6 * eout(near)
            hop = math.sin(math.pi * clamp(near * 1.4))
            c = stand(tw[i], x, yy, yaw_to(x, yy, pb.x, pb.y), "shocked", t, i, 0.2, z=gz(x) + 0.9 * hop)
            c.pose(armL=(150, 20), armR=(150, 20), legL=20 * hop, legR=-10 * hop)
        sb = roll_s(t); pb, _ = along(path_r, sb)
        dn = clamp(1 - (38.5 - pb.x) / 10.0)
        dancer_at(t, 38.5, 0.2 + 4.2 * eout(dn), yaw_to(38.5, 0.2, 30, -8))
        gma_chair(t, knit=t < t_bonk - 0.3)
        if t_bonk - 0.02 <= t:
            puff(t, t_bonk, gp(BONK.x + 1.6, BONK.y + 0.2, 1.4), 1.0, 1, 0.5)

    shot(t_rd, rd, "A>B", "chase drone down the hill after the three balls (townies hop aside, the Dancer steps away) -> BONK into Grandma's snowman")

    # ================= LIESDOWN: low on the face-down head in Grandma's yard -> crane up: the whole street saw it
    def crowd_saw(t):
        for j, (i, x, y) in enumerate(((0, 28.4, -4.4), (1, 30.8, -6.4), (3, 33.2, -3.6), (4, 26.0, -6.6), (5, 36.8, -7.2),
                                      (6, 24.2, -3.2), (2, 35.4, -2.2), (7, 22.0, -5.8))):
            c = stand(tw[i], x, y, yaw_to(x, y, MB.x, MB.y), "shocked", t, i, 0.05)
            if j % 2 == 0:
                hold_mug(c, j % 8, "R", 50, 0.6)
        stand(toby, 39.6, -3.0, yaw_to(39.6, -3.0, MB.x, MB.y), "neutral", t, 15, 0.05).pose(armL=(4, 4), armR=(4, 4), head=(0, 2, 0))
        dancer_at(t, 20.0, -10.8, yaw_to(20.0, -10.8, 60, 0), amt=0.6)

    def L0(S, t):
        town_day(t, dancer=None, skip=(0, 1, 2, 3, 4, 6, 7))
        gma_snowman(); gma_chair(t, knit=False, face="neutral")
        q1, q2 = lying_main()
        crowd_saw(t)
        H = gp(q2.x, q2.y, 0.75)
        cam(S, t, sp["liesdown"][0] - 0.02, sp["liesdown"][1], H + Vector((1.7, -1.1, 0.0)), H + Vector((4.6, -3.4, 3.2)),
            H + Vector((-0.4, 0.15, 0.05)), gp(30.5, -2.4, 4.0), lens=22, lens1=28, k=0.15)

    shot(sp["liesdown"][0] - 0.02, L0, "B", "low on the face-down head in Grandma's yard -> crane up: the whole street up the hill saw it, Toby in the middle")

    # ================= SAT: Grandma walks over (toward us) and sits on my snowball; Toby shocked (one shot, slow drift)
    t_sat = W("sat", 3) - 0.05
    SAT_CAM0, SAT_CAM1 = gp(57.4, -8.8, 7.6), gp(58.8, -8.2, 7.2)

    def gma_seat_on_round(sy):
        rg = R["main"]
        loc = rg.seat(gp(MB.x, MB.y), sy, 0, sq=0.0)
        r = math.hypot(loc.x - MB.x, loc.y - MB.y)
        return Vector((loc.x, loc.y, gz(MB.x) + rg.rb + math.sqrt(max(0.0, rg.rb ** 2 - r * r)) - 0.05))

    def s0(S, t):
        town_day(t, dancer=(47.0, -14.6))
        gma_snowman(); gma_chair(t, sit=False)
        cam(S, t, sp["sat"][0], sp["sat"][1], SAT_CAM0, SAT_CAM1, gp(58.6, 5.0, 3.2), gp(58.4, 4.2, 3.0), lens=24, k=0.3)
        cx, cy = camxy()
        rg = R["main"]
        sy = cheat(MB.x, MB.y, TS.x, TS.y, cx, cy, 0.45)
        rg.stand(gp(MB.x, MB.y), sy, parts=("bot",))
        lying_main(bot=False)
        if t < t_sat - 0.3:
            P0 = Vector((59.4, GCH.y - 0.2)); P1 = Vector((59.5, MB.y + 2.7))
            u = clamp((t - sp["sat"][0] + 0.2) / (t_sat - 0.3 - sp["sat"][0] + 0.2))
            p = P0.lerp(P1, ease(u))
            c = stand(gma, p.x, p.y, yaw_to(p.x, p.y, MB.x, MB.y), "smug", t, 16, 0.0)
            c.walk(t * 1.7, 0.7 * (1 - ramp(t, t_sat - 0.6, t_sat - 0.3)))
            c.face("smug")
        else:
            k = ramp(t, t_sat - 0.3, t_sat + 0.1)
            seat = gma_seat_on_round(sy)
            gma.sit(seat.x, seat.y, sy, seat=lerp(seat.z + 0.7, seat.z, ein(k)) - 0.125, armL=(20, 12), armR=(20, 12), head=(0, -4, 0))
            gma.face("smug")
        sh = t > t_sat + 0.05
        c = stand(toby, TS.x, TS.y, cheat(TS.x, TS.y, MB.x, MB.y, cx, cy, 0.42), "shocked" if sh else "neutral", t, 17, 0.08)
        c.pose(armL=(40, 30) if sh else (4, 4), armR=(40, 30) if sh else (4, 4), head=(0, -2, 0))

    shot(sp["sat"][0], s0, "B", "Grandma walks over (toward us) and SITS on my round snowball, looking at Toby - Toby shocked")

    # ================= REFRAIN 4: THE SECRET (one shot): squash + dent / middle / head / carrot / belly thump - it holds
    r4 = T["refrain4"]
    GOFF = Vector((58.8, 8.2))

    def r4s(S, t):
        town_day(t, dancer=(47.0, -14.6))
        gma_snowman(); gma_chair(t, sit=False)
        cam(S, t, r4[0] - 0.03, sp["refrain4"][1], SAT_CAM1, SAT_CAM1 + Vector((0.2, 1.0, -0.2)), gp(58.4, 4.2, 3.0), gp(59.4, 4.0, 3.0), lens=24)
        cx, cy = camxy()
        rg = R["main"]; sy = cheat(MB.x, MB.y, TS.x, TS.y, *SAT_CAM1[:2], 0.45)
        sq = eout(clamp((t - (r4[0] - 0.06)) / 0.1))
        k = sum(1 for x in r4 if t >= x - 0.08)
        parts = ["bot"] + (["mid"] if k >= 2 else []) + (["head", "hat"] if k >= 3 else [])
        off = {}
        for i, pn in ((1, "mid"), (2, "head"), (2, "hat")):
            u = clamp((t - (r4[i] - 0.1)) / 0.1)
            off[pn] = (0, 0, 1.4 * (1 - eout(u)))
        st = rg.stand(gp(MB.x, MB.y), sy, parts=parts, sq=sq, off=off, nose=k >= 4)
        if k < 3:
            q1, d1 = along(path_r, Lr - MID_STOP)
            head_rest()
            if k < 2:
                rg.ball_at("mid", gp(q1.x, q1.y, rg.rm), axis=roll_axis(d1), ang=(Lr - MID_STOP) / rg.rm)
        seat = rg.seat(gp(MB.x, MB.y), sy, 0, sq=sq) if sq > 0 else gma_seat_on_round(sy)
        if sq > 0: seat = Vector((seat.x, seat.y, lerp(gma_seat_on_round(sy).z, seat.z, sq)))
        if t < r4[1] - 0.12:
            b = 0.5 * math.sin(math.pi * clamp((t - (r4[0] - 0.22)) / 0.2)) if t < r4[0] else 0
            gma.sit(seat.x, seat.y, sy, seat=seat.z + b - 0.125, armL=(24, 4), armR=(24, 4), head=(0, -4, 0))
            gma.face("smug")
        else:
            c = stand(gma, GOFF.x, GOFF.y, cheat(GOFF.x, GOFF.y, TS.x, TS.y, cx, cy, 0.4), "smug", t, 18, 0.05)
            c.pose(armL=(6, 6), armR=(6, 6), head=(0, nod(t, r4[1], 14, 0.3), 0))
        tx, ty = TS.x + 0.5, TS.y - 0.2
        face = "shocked" if t < r4[1] else ("determined" if t < r4[4] + 0.2 else "sideeye")
        c = stand(toby, tx, ty, cheat(tx, ty, MB.x, MB.y, cx, cy, 0.3), face, t, 19, 0.05)
        if k <= 1:
            c.pose(armL=(22, 16), armR=(22, 16), head=(0, -2, 0))
        elif k <= 3:
            up = clamp(1 - abs(t - r4[min(4, max(1, k - 1))]) / 0.14)
            c.pose(armL=(70 + 60 * up, 4), armR=(70 + 60 * up, 4), head=(0, -6 * up, 0))
        else:
            hit = clamp(1 - abs(t - r4[4]) / 0.1)
            c.pose(armL=(10, 6), armR=(78 + 10 * hit, 6), head=(0, 6 if t < r4[4] + 0.15 else -2, 0), lean=4 * hit)
        puff(t, r4[0], seat + Vector((0, 0, 0.1)), 0.9, 0)
        puff(t, r4[4], gp(MB.x - st["hx"] * 0.95, MB.y, st["hz"]), 0.6, 1)

    shot(r4[0] - 0.03, r4s, "B", "REFRAIN 4 = THE SECRET: Grandma's bounce squashes it flat with a seat dent; middle, head, carrot, belly thump - it holds")

    # ================= FLAT: ECU the fresh dent -> match cut to Grandma's dent: she sits in it like an armchair, Toby nods
    t_fl1 = W("flat", 2) - 0.1
    sy_main = cheat(MB.x, MB.y, TS.x, TS.y, *SAT_CAM1[:2], 0.45)

    def toby_snowman_done():
        R["main"].stand(gp(MB.x, MB.y), sy_main, sq=1.0, parts=("bot", "mid", "head", "hat"))

    def dent_cam(seat, yaw, back=3.3, up=2.6):
        f = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
        return seat + f * back + Vector((0, 0, up))

    def fl0(S, t):
        town_day(t, dancer=None)
        gma_snowman(); gma_chair(t, sit=False)
        toby_snowman_done()
        seat = R["main"].seat(gp(MB.x, MB.y), sy_main, 0)
        cam(S, t, sp["flat"][0] - 0.02, t_fl1, dent_cam(seat, sy_main, 3.5, 2.7), dent_cam(seat, sy_main, 3.0, 2.4), seat + Vector((0, 0, 0.15)), lens=26)
        stand(gma, GOFF.x, GOFF.y, yaw_to(GOFF.x, GOFF.y, TS.x, TS.y), "smug", t, 18, 0.05).pose(armL=(6, 6), armR=(6, 6))

    shot(sp["flat"][0] - 0.02, fl0, "B", "ECU: the fresh flat bottom with its seat dent")

    def fl1(S, t):                                   # 3/4 medium from slightly above: her FACE + the dent under her + Toby reacting
        town_day(t, dancer=None)
        gma_snowman(); gma_chair(t, sit=False)
        toby_snowman_done()
        seat = R["gsm"].seat(gp(GS.x, GS.y), GYAW)
        th = math.radians(GYAW + 34)
        d3 = Vector((math.sin(th), -math.cos(th), 0))
        cam(S, t, t_fl1, sp["flat"][1], seat + d3 * 11.6 + Vector((-0.6, 0, 6.4)), seat + d3 * 10.6 + Vector((-1.0, 0, 6.0)),
            seat + Vector((-1.4, 0, 0.9)), seat + Vector((-1.5, 0, 1.1)), lens=24, k=0.4)
        cx, cy = camxy()
        k = ramp(t, W("flat", 5) - 0.38, W("flat", 5) + 0.04)
        st0 = Vector((GS.x + 2.4, GS.y - 3.6))
        if k <= 0:
            c = stand(gma, st0.x, st0.y, cheat(st0.x, st0.y, GS.x - 4, GS.y - 4, cx, cy, 0.5), "smug", t, 20, 0.05)
            c.pose(armL=(30, 6), armR=(30, 6), head=(0, 4, 0))
            place("knit", hand_c(gma, "R", 1.9) + Vector((0, 0, -0.2)), (0.3, 0, 0))
        else:
            p = st0.lerp(Vector((seat.x, seat.y)), ease(k))
            hop = 0.7 * math.sin(math.pi * k)
            gma.sit(p.x, p.y, yaw_mix(yaw_to(st0.x, st0.y, GS.x - 4, GS.y - 4), GYAW, k), seat=seat.z + hop - 0.125 + 0.05,
                    armL=(62, -14), armR=(62, -14), head=(0, 4, 0))
            gma.face("smug")
            hc = (hand_c(gma, "L", 1.9) + hand_c(gma, "R", 1.9)) / 2
            place("knit", hc + Vector((0, 0, -0.1)), (0.3, 0, math.radians(GYAW)))
        n = nod(t, W("flat", 5) + 0.05, 18, 0.55)
        tx, ty = GS.x - 2.6, GS.y - 4.8
        stand(toby, tx, ty, cheat(tx, ty, GS.x, GS.y, cx, cy, 0.4), "sideeye" if t > W("flat", 5) else "neutral", t, 21, 0.05).pose(
            armL=(4, 4), armR=(4, 4), head=(0, n, 0))

    shot(t_fl1, fl1, "B", "cut to Grandma's own dent (3/4 medium, slightly above): she sits into it like an armchair, smug, knitting; Toby side-eyes and nods")

    # ================= REFRAIN 5: the GIANT (low heroic crane) -> belly thump + bird -> 'Taller than Grandma's house'
    r5 = T["refrain5"]
    t_r5b = r5[4] - 0.04
    b1_t = W("bigger", 4) - 0.12
    TG = Vector((47.2, 1.8)); GG = Vector((57.8, 1.4))        # Toby / Grandma beside the giant (crane)
    GG2 = Vector((45.4, 0.2))                                  # Grandma for the low WOW shot

    def giant(t, k=5, sq=1.0, off=None):
        rg = R["giant"]; base = gp(GT.x, GT.y)
        parts = ["bot"] + (["mid"] if k >= 2 else []) + (["head", "hat"] if k >= 3 else [])
        st = rg.stand(base, GTY, parts=parts, sq=sq, off=off or {}, nose=k >= 3)
        place("stairs", gp(GT.x - 6.9, GT.y - 3.0, -0.05), (0, 0, math.radians(-40)))
        if k >= 4:
            for i, sx in enumerate((-1, 1)):
                M = Matrix.Translation(base + Vector((0, 0.6 * rg.rb, st["za"] + 0.5))) @ Matrix.Rotation(math.radians(GTY), 4, 'Z') @ \
                    Matrix.Translation(Vector((sx * rg.rm * 0.75, 0, 0)))
                o = D[f"branch{i}"]; show(o, True); o.matrix_basis = M
        return rg, base, st

    def hat_top(rg, base, st):
        return base + Vector((0, 0.6 * rg.rb * 1.05, st["zhat"] + rg.hat_h))

    def base_top(rg, base, lx, ly, sq=1.0):
        st = rg.stack(sq)
        r = math.hypot(lx, ly) / st["hx"]
        return base + Vector((lx, ly, st["hz"] + st["hz"] * math.sqrt(max(0.0, 1 - r * r))))

    def r5a(S, t):
        town_day(t, dancer=None, skip=(2,))
        gma_snowman(); toby_snowman_done(); gma_chair(t, sit=False)
        k = sum(1 for x in r5 if t >= x - 0.08)
        sq = eout(clamp((t - (r5[0] - 0.06)) / 0.12))
        off = {}
        for i, pn in ((1, "mid"), (2, "head"), (2, "hat")):
            u = clamp((t - (r5[i] - 0.1)) / 0.1)
            off[pn] = (0, 0, 4.0 * (1 - eout(u)))
        rg, base, st = giant(t, k, sq, off)
        cam(S, t, r5[0] - 0.04, t_r5b, gp(GT.x - 0.4, -6.0, 2.4), gp(GT.x - 0.2, -7.6, 5.0), gp(GT.x, GT.y, 5.0), gp(GT.x, GT.y, 11.0), lens=20, k=0.6)
        cx, cy = camxy()
        if t < r5[1] - 0.1:
            for c, who in ((toby, 1), (gma, 0)):
                s0_ = rg.seat(base, GTY, who, sq=sq)
                if sq <= 0.01:
                    s0_ = base_top(rg, base, *(Matrix.Rotation(math.radians(-GTY), 3, 'Z') @ (s0_ - base)).xy, sq=0.0)
                b = 0.6 * math.sin(math.pi * clamp((t - (r5[0] - 0.24)) / 0.22)) if t < r5[0] else 0
                c.sit(s0_.x, s0_.y, cheat(s0_.x, s0_.y, cx, cy, cx, cy, 0.0), seat=s0_.z + b - 0.125 + 0.05, armL=(40, 4), armR=(40, 4), head=(0, -6, 0))
                c.face("determined" if c is toby else "smug")
        else:
            stand(toby, TG.x, TG.y, cheat(TG.x, TG.y, GT.x, GT.y, cx, cy, 0.45), "determined", t, 22, 0.05).pose(armL=(130, 10), armR=(130, 10), head=(0, -18, 0))
            stand(gma, GG.x, GG.y, cheat(GG.x, GG.y, GT.x, GT.y, cx, cy, 0.45), "smug", t, 23, 0.05).pose(armL=(10, 6), armR=(10, 6), head=(0, -18, 0))
        if 2 <= k and t < r5[2]:
            place("plank", base + Vector((-rg.rb * 0.4, -rg.rb * 1.3, st["hz"] * 0.95)), (math.radians(-35), 0, math.radians(GTY)))
        puff(t, r5[0], base + Vector((0, -rg.rb * 0.9, st["hz"] * 2 - 0.3)), 1.6, 0, 0.5)
        for i in (1, 2, 3):
            puff(t, r5[i], base + Vector((0, 0.6 * rg.rb, st["zm"] if i == 1 else st["zh"])), 1.2, i % 3, 0.4)

    shot(r5[0] - 0.04, r5a, "B", "REFRAIN 5 low heroic crane: both sit on a car-sized ball (squash) / middle up the plank / head / branch arms")

    def r5b(S, t):
        town_day(t, dancer=None, skip=(2,))
        gma_snowman(); toby_snowman_done(); gma_chair(t, sit=False)
        rg, base, st = giant(t, 5, 1.0)
        cam(S, t, t_r5b, b1_t, gp(43.6, -11.8, 5.2), gp(44.6, -11.2, 5.0), gp(56.4, 13.0, 7.0), gp(56.8, 13.0, 10.8), lens=20, k=0.3)
        cx, cy = camxy()
        dp = base_top(rg, base, -3.9, -1.2)
        dancer_at(t, dp.x, dp.y, yaw_to(dp.x, dp.y, cx, cy) - 30, z=dp.z, amt=0.7)
        hit = clamp(1 - abs(t - r5[4]) / 0.1)
        after = ramp(t, r5[4] + 0.25, r5[4] + 0.6)
        tx, ty = lerp(50.2, 50.6, after), lerp(2.8, 1.8, after)
        c = stand(toby, tx, ty, yaw_mix(yaw_to(tx, ty, tx, 10), cheat(tx, ty, GT.x, GT.y, cx, cy, 0.5), after), "determined" if after < 0.5 else "neutral", t, 24, 0.05)
        c.pose(armL=(6, 6), armR=(85 + 10 * hit, 8) if after < 0.5 else (6, 6), head=(0, -8 - 20 * ramp(t, r5[4] + 0.4, W("bigger", 1)), 0))
        g = stand(gma, GG2.x, GG2.y, cheat(GG2.x, GG2.y, GT.x, GT.y, cx, cy, 0.8), "happy", t, 25, 0.05)
        g.pose(armL=(6, 6), head=(-20, -16, 0)); hold_mug(g, 3, "R", 50)
        puff(t, r5[4], gp(50.2, 4.7, 2.2), 0.8, 1)
        ht = hat_top(rg, base, st)
        u = clamp((t - (r5[4] + 0.05)) / 0.6)
        bp = ht + Vector((7.0 * (1 - u), -3.0 * (1 - u), 3.0 * (1 - u) ** 2))
        place("bird", bp, (0, 0, math.radians(-120 + 80 * u)), scale=1.4)
        for i, w in enumerate(D["wings"]):
            w.rotation_euler = (0, (1 if i else -1) * math.radians(60 * math.sin(t * 40) * (1 - u) + 5), 0)

    shot(t_r5b, r5b, "B", "low WOW: Toby's last belly thump, it does not move; a bird lands in the hat; tilt up - taller than Grandma's house")

    def b1(S, t):
        town_day(t, dancer=None, skip=(2,))
        gma_snowman()
        rg, base, st = giant(t, 5, 1.0)
        ht = hat_top(rg, base, st)
        place("nest", ht + Vector((0, 0, 0.12)))
        bn = ht + Vector((0.15, 0.0, 0.2))
        place("bird", bn, (0, 0, math.radians(-30 + 8 * math.sin(t * 3))), scale=1.4)
        k = ramp(t, W("bigger", 6), W("bigger", 6) + 0.25)
        place("twig", bn + Vector((-0.2, -0.95, 1.0 - 0.75 * k)), (0, 0, math.radians(20)))
        cam(S, t, b1_t, sp["bigger"][1], ht + Vector((1.6, -6.6, 3.0)), ht + Vector((1.2, -5.8, 2.7)), ht + Vector((0, 0, 0.2)), lens=26)

    shot(b1_t, b1, "B", "CU on top of the giant's hat: a deadpan bird builds a nest with a twig")

    # ================= LOOP: PAYOFF - Toby + Grandma making snow angels at the giant's feet; hold through the tail
    t_whip = S.total - 0.3
    t_twig = S.total - 1.15
    AY = GT.y - 6.1 - 0.7 - 4.66                     # feet line of the snow angels

    def payoff(t):
        town_day(t, dancer=None, skip=(2,))
        gma_snowman(); toby_snowman_done(); gma_chair(t, sit=False)
        rg, base, st = giant(t, 5, 1.0)
        ht = hat_top(rg, base, st)
        place("nest", ht + Vector((0, 0, 0.12)))
        place("bird", ht + Vector((0.15, 0.0, 0.2)), (0, 0, math.radians(-30)), scale=1.4)
        dp = base_top(rg, base, -3.9, -1.2)
        dancer_at(t, dp.x, dp.y, yaw_to(dp.x, dp.y, dp.x + 3, dp.y - 10), z=dp.z, amt=0.8)
        slow = t > t_whip - 1.6
        for i, (c, x, face) in enumerate(((toby, GT.x - 3.4, "neutral"), (gma, GT.x + 3.4, "happy"))):
            sw = 0.5 + 0.5 * math.sin(t * (2.6 if not slow else 1.2) + i * 0.8)
            c.orient((0, 1, 0), (0, 0, 1))
            c.root.location = gp(x, AY, 0.52)
            c.pose(armL=(0, 25 + 100 * sw), armR=(0, 25 + 100 * sw), head=(0, 0, 0))
            c.lgL.rotation_euler = (0, math.radians(-6 - 14 * sw), 0); c.lgR.rotation_euler = (0, math.radians(6 + 14 * sw), 0)
            c.face("smug" if (c is toby and slow) else face)
            place(f"angel{i}", gp(x, AY + 3.0, 0.01), (0, 0, 0), scale=(0.95 + 0.08 * sw, 0.85, 1))
        place("knit", gma.root.location + Vector((0, 2.6, 0.62)), (0, 0, 0.2))
        return ht

    def loop(S, t):
        ht = payoff(t)
        tp = toby.head_pos(up=0.85)
        u = clamp((t - t_twig) / 0.45)
        if t >= t_twig - 0.01:
            place("twig2", ht.lerp(tp, ein(u)) + Vector((0, 0, 0.3 * (1 - u))), (0, 0, t * (1 - u) * 6))
        cam(S, t, sp["loop"][0], t_whip, gp(GT.x, AY - 7.0, 16.5), gp(GT.x - 0.3, AY - 5.6, 14.0), gp(GT.x, AY + 6.6, 2.0),
            gp(GT.x - 0.2, AY + 6.0, 1.6), lens=22, roll=0, roll1=-4, k=0.3)

    shot(sp["loop"][0], loop, "B", "PAYOFF: Toby + Grandma make snow angels at the giant's feet (two dents above, the Dancer on the base); held through the tail")

    def whip(S, t):
        u = clamp((t - t_whip) / 0.3)
        frame0(S, 0.0)
        k = 1.0 - eout(u)
        M = S.camera.matrix_basis
        p = M.translation.copy(); f = M.to_3x3() @ Vector((0, 0, -1))
        C(S, p + Vector((5.0 * k, 0.0, 1.0 * k)), p + f * 5 + Vector((8.0 * k, 0, 0)), 24, -25 * k, 0.0, t)

    shot(t_whip, whip, "A", "loop whip into frame 0 (last 0.3 s)")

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


def _build(S):
    global D
    D = S.data
    D.update(lights={}, skym=None, mood="day")
    sun, area = lighting("day", sun_dir=(67, 0, -36))
    area.data.energy = 0.0
    sun.data.angle = math.radians(5)
    vs = bpy.context.scene.view_settings            # clip-only colour world (scene setting, no engine change)
    try: vs.look = 'AgX - Punchy'
    except Exception: pass
    vs.exposure = -0.2
    D["sun"] = sun
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    world_sky()
    bpy.context.scene.camera.data.clip_start = 0.05
    D["T"] = times(S)
    build_street(); build_toby_house(); build_jay(); build_grandma()
    _before = set(bpy.data.objects)
    build_interior()
    D["interior_objs"] = [o for o in bpy.data.objects if o not in _before and not o.hide_render]
    D["car"] = Car()
    build_cast(); build_props(); build_pov()
    SEAT = [((0.0, -0.52, 0.1), (0.6, 0.46, 0.42))]
    D["rigs"] = {
        "A": SnowRig("smA", 1.0), "B": SnowRig("smB", 1.0, hat_col="#2A2A6A", band="#22B573"),
        "main": SnowRig("smMain", 1.05, dents=SEAT),
        "gsm": SnowRig("smGma", 1.25, hat="beanie", hat_col="#D8262A", band="#F2C230", dents=SEAT, ugly=True),
        "giant": SnowRig("smGiant", 3.4, arms=False, dents=[((-0.42, -0.48, 0.06), (0.38, 0.32, 0.24)), ((0.44, -0.46, 0.06), (0.27, 0.24, 0.17))]),
        "mf": SnowRig("smFz", 0.3, hat="none", arms=False), "mt": SnowRig("smTub", 0.6, arms=False),
        "mc": SnowRig("smCar", 0.55, arms=False),
    }
    D["key"] = area_light((0, 0, 50), (0, 0, 0), 0, 6, "#FFF2E4")
    bloom()
    D["shots"] = make_shots(S)
    print(f"[biggest-snowman] objects: {len(bpy.data.objects)}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}  "
          f"lights: {sum(1 for o in bpy.data.objects if o.type == 'LIGHT')}  shots: {len(D['shots'])}", flush=True)


def frame(S, t):
    reset(S, t)
    fn = D["shots"][0][1]
    for t0, f, _, _ in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    apply_mood(t)
    apply_key()
