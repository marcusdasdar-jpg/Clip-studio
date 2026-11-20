"""Wishbone Grandma – 3D scenes (Agent 2, Animator). Shot list with times: ANIMATOR.md.

World layout (studs, +z up, rooms are open towards -y unless the camera looks back, then the front wall is shown):
  A  dining room   x =   0   (table centre (0, 1.5), turkey, pie, potato bowl, trophy wall back-left, clock, window)
  B  kitchen       x = 100   (island at (100, 2.2) with the breadstick mountain, back counter + dawn window, door on the right wall)
  L  living room   x = 150   (couch facing -y, TV at y=-5 facing the couch, generic parade on screen)
  C  porch / hall  x = 200   (house front wall at y=0 with a big door; porch outside (-y), hall inside (+y), dusk backdrop)
POV hands: a rig parented to the camera (camera space: x right, y up, -z forward).
"""
from blox import *
import bpy, math, random
from mathutils import Vector, Matrix, Quaternion

D = {}
GREEN, GREEN_D, MUSTARD, SKIN = "#2F7A47", "#24613A", "#E0A526", "#F5CDA6"
BONE = "#F1E1BE"
TZ = 2.84                                  # table top (cloth) height
TURKEY, PIE, BOWL = (-0.2, 1.6), (2.6, 2.3), (5.4, 1.5)
HERO_P, GMA_P = (-7.2, 5.0, 50), (-0.8, 5.0, -50)   # wishbone duel spots (x, y, yaw)
HERO_SEAT = (2.8, 5.4)
SEAT = 1.3


# =============================================================================== small helpers
def cam(S, t, t0, t1, p0, p1, g0, g1=None, lens=30, lens1=None, shake=0.0, roll=0.0, roll1=None):
    u = clamp((t - t0) / max(1e-3, t1 - t0))
    p = Vector(p0).lerp(Vector(p1), u); g = Vector(g0).lerp(Vector(g0 if g1 is None else g1), u)
    S.cam(p, g, lerp(lens, lens1 or lens, u), roll=lerp(roll, roll if roll1 is None else roll1, u), shake=shake, t=t)


def cam_face(S, t, c, dist, lens=42, t0=0.0, t1=1.0, push=0.0, up=0.15, side=0.0, dz=-0.3, shake=0.015, roll=0.0):
    """Camera in front of a character's face (horizontal face direction), slight push-in."""
    hp = c.head_pos(); fd = c.face_dir(); fd.z = 0; fd.normalize()
    sv = fd.cross(Vector((0, 0, 1)))
    u = clamp((t - t0) / max(1e-3, t1 - t0))
    d = dist - push * u
    S.cam(hp + fd * d + Vector((0, 0, up)) + sv * side, hp + Vector((0, 0, dz)), lens, roll=roll, shake=shake, t=t)


def look(c, x, y, z=None, yaw=None):
    """Head (yaw, pitch) so character c looks at a world point."""
    loc = c.root.location
    by = math.degrees(c.root.rotation_euler.z) if yaw is None else yaw
    d = Vector((x - loc.x, y - loc.y))
    want = math.degrees(math.atan2(d.x, -d.y))
    hy = (want - by + 180) % 360 - 180
    hp = 0.0
    if z is not None:
        hp = -math.degrees(math.atan2(z - (loc.z + 4.66), max(0.5, d.length)))
    return (clamp(hy, -65, 65), clamp(hp, -30, 35), 0)


def sit_idle(c, t, x, y, yaw, seed, amt=1.0, seat=SEAT, **kw):
    s = c.root.scale[0]
    c.at(x, y, yaw, z=seat + 0.125 - 1.515 * s)
    kw.setdefault("legL", 88); kw.setdefault("legR", 88)
    return c.idle(t, seed, amt, **kw)


def show_sp(n):
    """Show only the broken-off small arm of a 'small piece' wishbone."""
    show(D[n].root, True); show(D[n].big, False)


def pop_u(t, t0, dur=0.18):
    return pop((t - t0) / dur) if t >= t0 else 0.0


def keyed(t, keys):
    """Piecewise-linear (eased) interpolation of Vectors over [(time, Vector), ...]."""
    if t <= keys[0][0]: return Vector(keys[0][1])
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t <= tb:
            u = ease((t - ta) / (tb - ta)) * 0.5 + ((t - ta) / (tb - ta)) * 0.5
            return Vector(a).lerp(Vector(b), u)
    return Vector(keys[-1][1])


def mat_hf(h, f):
    z = Vector(h).normalized(); f = Vector(f); f = (f - z * f.dot(z)).normalized()
    y = -f; x = y.cross(z)
    return Matrix((x, y, z)).transposed()


# =============================================================================== build
def build(S):
    global D
    D = S.data
    sun, area = lighting("warm")
    D["sun"] = sun; area.data.energy = 0.0
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    D["lights"] = {"A": [], "B": [], "L": [], "C": []}
    D["front"] = []
    D["toggle"] = []
    bpy.context.scene.camera.data.clip_start = 0.05
    build_dining(); build_kitchen(); build_living(); build_porch()
    build_cast(); build_pov(S); build_fx()
    D["shots"] = make_shots(S)


def addlight(k, l):
    D["lights"][k].append((l, l.data.energy))
    return l


def make_trophy(loc=(0, 0, 0), gold=True):
    fr = box((0.95, 0.14, 0.8), (0, 0, 0), mat("#D4A93A", 0.3, metal=0.6) if gold else "#5A3418", 0.04)
    pn = box((0.75, 0.06, 0.6), (0, -0.06, 0), "#7A2E2E", 0.0)
    a = box((0.06, 0.04, 0.42), (-0.1, -0.11, 0.03), BONE, 0.0, rot=(0, -0.45, 0))
    b = box((0.06, 0.04, 0.42), (0.1, -0.11, 0.03), BONE, 0.0, rot=(0, 0.45, 0))
    k = ball(0.07, (0, -0.11, -0.17), BONE)
    o = join([fr, pn, a, b, k], "trophy")
    o.location = loc
    return o


def build_dining():
    up, wain, trim = "#F2C38B", "#8C4B2F", "#FFF3DC"
    floor((34, 26), (0, 0, 0), "planks")
    box((20, 9.5, 0.05), (0, 1.5, 0.03), "#A9443A", 0.0)                 # rug
    box((32, 0.4, 26), (0, 12.2, 13), up, 0.0, name="A_back")
    box((32, 0.5, 4.6), (0, 11.85, 2.3), wain, 0.03); box((32, 0.8, 0.35), (0, 11.75, 4.7), trim, 0.05)
    for sx in (-1, 1):
        box((0.4, 24.8, 26), (sx * 16.2, 0, 13), up, 0.0)
        box((0.5, 24, 4.6), (sx * 15.85, 0, 2.3), wain, 0.03); box((0.8, 24, 0.35), (sx * 15.75, 0, 4.7), trim, 0.05)
    D["front"] += [box((32, 0.4, 26), (0, -12.2, 13), up, 0.0), box((32, 0.5, 4.6), (0, -11.85, 2.3), wain, 0.03)]
    # window (dusk) + curtains
    box((6, 0.1, 2.6), (9.5, 11.95, 10.1), mat("#4A3E96", 0.4, emit=1.2), 0.0)
    box((6, 0.1, 2.6), (9.5, 11.95, 7.5), mat("#F39A55", 0.4, emit=1.4), 0.0)
    for x in (6.5, 9.5, 12.5): box((0.3, 0.4, 5.6), (x, 11.8, 8.8), trim, 0.04)
    for z in (6.1, 8.8, 11.5): box((6.6, 0.4, 0.3), (9.5, 11.8, z), trim, 0.04)
    for x in (5.6, 13.4): box((1.3, 0.5, 7.6), (x, 11.6, 8.6), "#A83232", 0.15)
    # trophy wall: 40 framed wishbones + plaque
    t0 = make_trophy()
    for j in range(5):
        for i in range(8):
            o = t0 if (i, j) == (0, 0) else t0.copy()
            if o is not t0: bpy.context.collection.objects.link(o)
            o.location = (-12.0 + i * 1.15, 11.88, 5.9 + j * 1.0)
    D["trophy_src"] = t0
    box((5.8, 0.2, 1.2), (-7.95, 11.85, 11.2), mat("#D4A93A", 0.3, metal=0.6), 0.06)
    text3d("CHAMPION", (-7.95, 11.7, 11.2), 0.78, "#5A2E0E", 0.04)
    D["clock"] = WallClock((1.6, 11.75, 10.0), r=1.15)
    # bunting
    cols = ("#D9662B", "#F2B33D", "#A63D2B", "#7A8C3A")
    fl = []
    for i in range(22):
        u = i / 21; x = -15 + 30 * u
        fl.append(box((0.62, 0.05, 0.62), (x, 11.7, 14.2 - 0.9 * math.sin(math.pi * u)), cols[i % 4], 0.0, rot=(0, math.pi / 4, 0)))
    for i, o in enumerate(fl): o.data.materials[0] = mat(cols[i % 4])
    # plant + side table
    cyl(0.9, 1.6, (13.6, 9.8, 0.8), "#C8653A", 24, 0.05)
    for p in ((13.6, 9.8, 2.6), (13.1, 9.6, 3.4), (14.0, 10.0, 3.6)): ball(0.9, p, "#4F8F3A")
    # table + food
    table((0, 1.5, 0), size=(15, 4.6), h=2.6, top="#8A5A34", cloth="#FFF4E0")
    box((15.4, 1.3, 0.05), (0, 1.5, 2.84), "#D9662B", 0.0)
    D["turkey"] = turkey((TURKEY[0], TURKEY[1], TZ), 1.3)
    pie((PIE[0], PIE[1], TZ), 1.0)
    D["bowl"], D["mash"] = bowl((BOWL[0], BOWL[1], TZ), 1.0, 0.7, "#5A8BD6")
    pr = box((1.3, 0.1, 1.25), (BOWL[0], BOWL[1], TZ + 0.86), head_mat("#F3E4C2", "shocked"), 0.02, rot=(-math.pi / 2, 0, 0))
    pr.scale = (1.2, 1, 1.2); D["print"] = pr
    bowl((-4.4, 2.5, TZ), 0.8, 0.5, "#7A5C3A", "#F2C94C")
    bowl((-6.3, 1.0, TZ), 0.8, 0.4, "#B07A3E", "#D9934A")
    cyl(0.4, 0.35, (-1.6, -0.1, TZ + 0.17), "#B3122E", 20, 0.03)
    pumpkin((4.1, 3.2, TZ), 0.45); pumpkin((-2.9, 3.3, TZ), 0.35)
    D["candles"] = [candle((-2.9, 1.4, TZ), 1.2), candle((3.9, 0.6, TZ), 1.2)]
    for x in (-6, -3, 0, 3, 6): plate((x, -0.3, TZ + 0.04), 0.55)
    for x in (-5.5, -2.0, 0.5, 3.9, 6.6): plate((x, 3.3, TZ + 0.04), 0.5)
    D["chairs"] = {}
    for k, (x, y, yaw) in {"hero": (HERO_SEAT[0], HERO_SEAT[1], 0), "dad": (1.6, 5.4, 0), "mom": (4.4, 5.4, 0), "max": (7.2, 5.4, 0),
                           "gary": (-9.4, 1.5, 90), "lily": (9.4, 1.5, -90)}.items():
        D["chairs"][k] = chair((x, y, 0), yaw, "#6E3F22", seat=SEAT)
    # lights
    addlight("A", area_light((-7, -9, 14), (0, 3, 3), 2400, 12, "#FFE2C0"))
    addlight("A", area_light((11, -6, 9), (0, 3, 4), 700, 8, "#FFD9B0"))
    addlight("A", area_light((-2, 7.5, 13), (-4, 4, 4), 500, 6, "#FFE8CC"))      # back rim on the duel spot
    addlight("A", point_light((0, 1.5, 8), "#FFB860", 260, 1.0))
    D["dogkey"] = point_light((-4.0, -2.2, 1.7), "#FFE2B0", 0.0, 0.6)


def build_kitchen():
    X = 100
    floor((34, 24), (X, 0, 0), planks("#D9C49F", "#CDB48C"))
    wall = "#9FD8C2"
    box((32, 0.4, 24), (X, 10.2, 12), wall, 0.0)
    box((22, 0.2, 2.6), (X - 2.5, 9.95, 4.5), "#F7F4EC", 0.0)
    for sx in (-1, 1): box((0.4, 20.8, 24), (X + sx * 16.2, 0, 12), wall, 0.0)
    D["front"] += [box((32, 0.4, 24), (X, -10.2, 12), wall, 0.0)]
    box((3, 0.2, 2.2), (X - 6, -9.9, 8.5), "#E8C26A", 0.04); box((2.5, 0.1, 1.7), (X - 6, -9.8, 8.5), "#F08A5B", 0.0)
    box((3, 0.2, 2.2), (X + 5, -9.9, 8.0), "#E8C26A", 0.04); box((2.5, 0.1, 1.7), (X + 5, -9.8, 8.0), "#6FA8DC", 0.0)
    # back counter, cabinets, window
    box((21, 2.8, 2.9), (X - 2.5, 8.6, 1.45), "#5B8DBE", 0.05)
    box((21.4, 3.2, 0.3), (X - 2.5, 8.5, 3.05), "#EEE7D8", 0.04)
    for x in (-11, -7.5, -4, -0.5, 3, 6.5): box((0.08, 0.05, 2.4), (X + x, 7.18, 1.45), "#466F98", 0.0)
    box((6.5, 1.6, 3.2), (X - 9.5, 9.2, 10.2), "#5B8DBE", 0.05); box((6.5, 1.6, 3.2), (X + 4.5, 9.2, 10.2), "#5B8DBE", 0.05)
    box((6, 0.1, 2.0), (X - 2.5, 9.95, 9.4), mat("#9EC3F2", 0.4, emit=1.1), 0.0)
    box((6, 0.1, 2.0), (X - 2.5, 9.95, 7.4), mat("#F7B8A0", 0.4, emit=1.1), 0.0)
    for x in (-3, 0, 3): box((0.3, 0.4, 4.4), (X - 2.5 + x, 9.8, 8.4), "#FFFFFF", 0.04)
    for z in (6.3, 8.4, 10.5): box((6.6, 0.4, 0.3), (X - 2.5, 9.8, z), "#FFFFFF", 0.04)
    box((3.6, 3.2, 9.4), (X - 13.8, 8.2, 4.7), "#F3F3F3", 0.15)
    box((3.62, 0.05, 0.08), (X - 13.8, 6.58, 6.2), "#BBBBBB", 0.0); box((0.15, 0.25, 2.2), (X - 12.5, 6.45, 4.4), "#AAAAAA", 0.04)
    cyl(0.6, 1.0, (X + 3.5, 8.4, 3.7), "#E04F3A", 24, 0.08)
    cyl(0.55, 0.9, (X - 7.5, 8.6, 3.65), "#C8653A", 20, 0.05); ball(0.7, (X - 7.5, 8.6, 4.5), "#4F8F3A")
    # door on the right wall (for the training chant)
    box((0.3, 3.6, 7.6), (X + 15.85, 3.0, 3.8), "#B5653A", 0.06)
    for y in (0.95, 5.05): box((0.5, 0.3, 8.0), (X + 15.9, y, 4.0), "#FFFFFF", 0.03)
    box((0.5, 4.4, 0.3), (X + 15.9, 3.0, 7.75), "#FFFFFF", 0.03)
    ball(0.22, (X + 15.55, 1.7, 3.6), mat("#D4A93A", 0.3, metal=0.6))
    D["knob"] = Vector((X + 15.45, 1.7, 3.6))
    # island + breadstick mountain + tally counter + pretzel bowl
    box((9.4, 3.4, 2.85), (X, 2.2, 1.43), "#E9D6B4", 0.06)
    box((10.2, 4.0, 0.32), (X, 2.2, 3.0), "#C48A55", 0.05)
    rs = random.Random(4); sticks = []
    for layer, n in enumerate((9, 8, 6, 4, 2)):
        for i in range(n):
            x = X - 2.9 + (i - (n - 1) / 2) * 0.32 + rs.uniform(-0.1, 0.1)
            o = stick(2.4, 0.13, "#E3B465", (x, 2.2 + rs.uniform(-0.5, 0.5), 3.29 + layer * 0.24), "y")
            o.rotation_euler = (math.pi / 2, 0, rs.uniform(-0.45, 0.45)); sticks.append(o)
    join(sticks, "breadstick_mountain")
    bits = []
    for i in range(10):
        o = stick(rs.uniform(0.7, 1.2), 0.13, "#E3B465", (X + 3.0 + rs.uniform(-0.8, 0.8), 2.6 + rs.uniform(-0.6, 0.6), 3.29 + (i // 5) * 0.24), "x")
        o.rotation_euler = (0, math.pi / 2, rs.uniform(-1.5, 1.5)); bits.append(o)
    join(bits, "broken_pile")
    box((1.4, 1.0, 1.1), (X + 2.2, 1.0, 3.71), "#59606E", 0.08)
    box((1.12, 0.05, 0.6), (X + 2.2, 0.48, 3.8), mat("#14301F", 0.4, emit=0.5), 0.0)
    cyl(0.18, 0.2, (X + 2.2, 1.0, 4.36), "#D8262A", 16, 0.03)
    D["tally"] = text3d("150", (X + 2.2, 0.43, 3.78), 0.46, mat("#7CFF8A", 0.3, emit=5.0), 0.01)
    bowl((X + 4.0, 3.2, 3.16), 0.75, 0.45, "#F2F2F2", "#A0622D")
    addlight("B", area_light((X - 6, -8, 14), (X, 4, 3), 2200, 12, "#E6EEFF"))
    addlight("B", area_light((X + 10, -3, 9), (X, 3, 4), 600, 8, "#FFD7B5"))
    addlight("B", area_light((X - 2.5, 8.8, 8.4), (X, -2, 5), 260, 5, "#FFC6B0"))


def build_living():
    X = 150
    floor((30, 22), (X, 0, 0), planks("#9C6B44", "#8E5F3A"))
    wall = "#C8B4E2"
    box((28, 0.4, 24), (X, 9.2, 12), wall, 0.0)
    for sx in (-1, 1): box((0.4, 18.8, 24), (X + sx * 14.2, 0, 12), wall, 0.0)
    D["front"] += [box((28, 0.4, 24), (X, -9.2, 12), wall, 0.0)]
    for (x, z, c) in ((-5, 8.6, "#6FA8DC"), (4.5, 9.2, "#F2B33D")):
        box((3, 0.2, 2.2), (X + x, -8.9, z), "#E8C26A", 0.04); box((2.5, 0.1, 1.7), (X + x, -8.8, z), c, 0.0)
    box((14, 8, 0.05), (X, 1, 0.03), "#E3C46B", 0.0)
    # couch (seat top z 2.35)
    box((9.2, 3.2, 1.6), (X, 5.6, 0.95), "#C0563F", 0.2)
    for x in (-2.2, 2.2): box((4.4, 2.8, 0.6), (X + x, 5.4, 2.05), "#D36A50", 0.2)
    box((9.2, 1.1, 3.2), (X, 7.0, 3.0), "#C0563F", 0.25)
    for x in (-4.6, 4.6): box((1.1, 3.2, 2.6), (X + x, 5.6, 1.6), "#B04C37", 0.25)
    box((1.4, 0.5, 1.2), (X + 3.0, 6.3, 2.95), "#F2D06B", 0.25)
    box((4.5, 2.2, 0.3), (X, 1.6, 1.4), "#7A4E2D", 0.05)
    for sx in (-1, 1):
        for sy in (-1, 1): box((0.25, 0.25, 1.3), (X + sx * 2, 1.6 + sy * 0.8, 0.65), "#5E3A20", 0.02)
    bowl((X + 0.8, 1.5, 1.55), 0.6, 0.4, "#D8262A", "#FFF6D8")
    # TV facing the couch (+y)
    box((7.5, 2.2, 1.9), (X, -5.0, 0.95), "#7A4E2D", 0.06)
    box((6.6, 0.45, 4.0), (X, -5.0, 4.3), "#1C1C22", 0.08)
    box((6.0, 0.05, 3.4), (X, -4.76, 4.3), mat("#3A6CC4", 0.4, emit=1.3), 0.0)
    D["tv"] = []
    for gi in range(3):
        g = empty((X, -4.71, 4.3), name=f"parade{gi}")
        em = lambda c, e=1.6: mat(c, 0.5, emit=e)
        box((6.0, 0.02, 0.9), (0, 0, -1.25), em("#4FA04A"), 0.0, parent=g)
        box((6.0, 0.03, 0.35), (0, -0.01, -0.95), em("#B9B2A6"), 0.0, parent=g)
        rs = random.Random(10 + gi)
        if gi == 0:
            for i, c in enumerate(("#FF5A5A", "#FFD34A", "#5AC8FF")):
                x = -1.8 + i * 1.8
                ball(0.5, (x, -0.02, 0.75 + 0.2 * (i % 2)), em(c, 2.0), sy=0.2, parent=g)
                box((0.03, 0.02, 1.2), (x, -0.02, -0.1), em("#FFFFFF"), 0.0, parent=g)
                for k in range(3): box((0.18, 0.02, 0.4), (x - 0.3 + k * 0.3, -0.03, -0.85), em(("#2B4C9B", "#D8262A", "#FFFFFF")[k]), 0.0, parent=g)
        elif gi == 1:
            box((2.8, 0.02, 1.0), (0, -0.02, -0.35), em("#F28C28", 1.8), 0.0, parent=g)
            cyl(0.55, 0.02, (0, -0.03, 0.55), em("#E8761E", 2.0), 24, 0.0, rot=(math.pi / 2, 0, 0), parent=g)
            for k in range(8): box((0.16, 0.02, 0.36), (-2.6 + k * 0.2 + (2.9 if k > 3 else 0), -0.03, -0.85), em(("#D8262A", "#FFFFFF")[k % 2]), 0.0, parent=g)
            for k in range(6): ball(0.12, (rs.uniform(-2.7, 2.7), -0.03, rs.uniform(0.6, 1.5)), em(("#FFD34A", "#C77DFF")[k % 2], 2.0), parent=g)
        else:
            ball(1.0, (0.3, -0.02, 0.55), em("#9B5DE5", 2.0), sx=1.4, sy=0.15, parent=g)
            ball(0.45, (-1.2, -0.03, 0.95), em("#9B5DE5", 2.0), sy=0.15, parent=g)
            box((0.03, 0.02, 1.4), (0.3, -0.03, -0.3), em("#FFFFFF"), 0.0, parent=g)
            for k in range(10): box((0.12, 0.02, 0.12), (rs.uniform(-2.8, 2.8), -0.035, rs.uniform(-0.6, 1.6)), em(("#FF5A5A", "#FFD34A", "#5AC8FF", "#7CE07C")[k % 4], 2.2), 0.0, parent=g)
        D["tv"].append(g)
    cyl(0.1, 6.5, (X + 7.5, 7.2, 3.25), "#3A3A3A", 12, 0.0)
    cone(1.0, 0.6, 1.2, (X + 7.5, 7.2, 6.8), mat("#FFE3A8", 0.5, emit=1.5))
    cyl(0.8, 1.4, (X - 7.6, 7.2, 0.7), "#C8653A", 20, 0.05); ball(1.0, (X - 7.6, 7.2, 2.4), "#4F8F3A"); ball(0.8, (X - 7.2, 7.4, 3.4), "#5FA84A")
    box((7, 0.1, 3.5), (X, 9.0, 10.0), mat("#9CC8F0", 0.4, emit=1.0), 0.0)
    for x in (-3.5, 0, 3.5): box((0.3, 0.4, 3.8), (X + x, 8.85, 10.0), "#FFFFFF", 0.03)
    for z in (8.25, 11.75): box((7.3, 0.4, 0.3), (X, 8.85, z), "#FFFFFF", 0.03)
    addlight("L", area_light((X - 5, -6, 13), (X, 4, 3), 1900, 12, "#FFF0DC"))
    D["tvlight"] = addlight("L", area_light((X, -4.3, 4.3), (X, 6, 4), 260, 5, "#8FB4FF"))


def build_porch():
    X = 200
    floor((70, 50), (X, -25, -1.2), "#5E7F45")
    box((26, 9.4, 0.6), (X, -4.7, -0.3), planks("#A87A4F", "#9A6E45"), 0.02)
    box((7, 1.3, 0.6), (X, -10.0, -0.75), "#9A6E45", 0.03)
    siding, inside = "#7FA7C9", "#F3E1C0"
    for (w, x, z, h) in ((12, X - 8.1, 8, 16), (12, X + 8.1, 8, 16), (4.2, X, 12.3, 7.4)):
        box((w, 0.25, h), (x, -0.125, z), siding, 0.0)
        box((w, 0.25, h), (x, 0.125, z), inside, 0.0)
    lines = []
    for i in range(12):
        z = 0.8 + i * 1.3
        for x0, x1 in ((X - 14, X - 2.1), (X + 2.1, X + 14)):
            if z < 8.6 or True: lines.append(box((x1 - x0, 0.08, 0.12), ((x0 + x1) / 2, -0.29, z), "#6A91B4", 0.0))
    join(lines, "siding_lines")
    for x in (X - 2.25, X + 2.25):
        box((0.4, 0.6, 8.8), (x, 0, 4.4), "#FFFFFF", 0.03)
    box((4.9, 0.6, 0.4), (X, 0, 8.8), "#FFFFFF", 0.03)
    piv = empty((X - 2.05, 0.0, 0.0), name="door_hinge")
    box((4.1, 0.3, 8.55), (2.05, 0, 4.3), "#8E3B2E", 0.06, parent=piv)
    for yy in (-0.22, 0.22): ball(0.2, (3.6, yy, 4.0), mat("#D4A93A", 0.3, metal=0.6), parent=piv)
    torus(0.7, 0.2, (2.05, -0.25, 6.4), "#C8652A", rot=(math.pi / 2, 0, 0), parent=piv)
    D["door"] = piv
    # window + shutters, porch light, posts, roof, rail
    box((4.4, 0.1, 4.0), (X + 7.5, -0.28, 6.5), mat("#FFD98A", 0.4, emit=1.6), 0.0)
    for x in (-2.2, 0, 2.2): box((0.25, 0.3, 4.3), (X + 7.5 + x, -0.35, 6.5), "#FFFFFF", 0.03)
    for z in (4.5, 6.5, 8.5): box((4.65, 0.3, 0.25), (X + 7.5, -0.35, z), "#FFFFFF", 0.03)
    for x in (4.6, 10.4): box((1.3, 0.2, 4.4), (X + x, -0.35, 6.5), "#2F5A3A", 0.04)
    box((0.7, 0.5, 1.0), (X - 3.4, -0.5, 7.2), mat("#FFE7A0", 0.3, emit=5.0), 0.05)
    box((0.9, 0.7, 0.2), (X - 3.4, -0.5, 7.8), "#2A2A2A", 0.03)
    addlight("C", point_light((X - 3.4, -1.5, 7.0), "#FFC27A", 380, 0.6))
    for x in (-12.5, 12.5): box((0.7, 0.7, 11.8), (X + x, -8.6, 5.9), "#F4EFE6", 0.05)
    box((28, 10.2, 0.6), (X, -4.6, 12.1), "#7A4A3A", 0.05)
    box((28, 0.5, 0.8), (X, -9.6, 11.8), "#F4EFE6", 0.04)
    rails = []
    for sx in (-1, 1):
        rails.append(box((8.8, 0.3, 0.25), (X + sx * 8.2, -8.6, 2.9), "#F4EFE6", 0.03))
        for k in range(8): rails.append(box((0.18, 0.18, 2.8), (X + sx * (4.4 + k * 1.1), -8.6, 1.45), "#F4EFE6", 0.0))
    join(rails, "rails")
    for (x, y, s) in ((-6.5, -6.6, 1.2), (-5.2, -7.6, 0.8), (6.0, -7.0, 1.0), (-4.8, -10.0, 0.6)): pumpkin((X + x, y, 0), s)
    rs = random.Random(7); lv = []
    for i in range(34):
        lv.append(box((0.4, 0.28, 0.03), (X + rs.uniform(-11, 11), rs.uniform(-8.8, -0.8), 0.02), ("#D9662B", "#B83A2A", "#E8B030")[i % 3], 0.0, rot=(0, 0, rs.uniform(0, 3))))
    for i, o in enumerate(lv): o.data.materials[0] = mat(("#D9662B", "#B83A2A", "#E8B030")[i % 3])
    box((3.2, 1.6, 0.05), (X, -1.2, 0.03), "#7A5232", 0.0)
    D["chairs"]["p_hero"] = chair((X - 2.1, -3.8, 0), 18, "#F4EFE6", seat=SEAT)
    D["chairs"]["p_gma"] = chair((X + 2.1, -3.8, 0), -18, "#F4EFE6", seat=SEAT)
    # dusk backdrop (seen through the door from the hall)
    box((90, 0.5, 9), (X, -36, 2.5), mat("#F29A5B", 0.5, emit=1.1), 0.0)
    box((90, 0.5, 9), (X, -36, 11.5), mat("#B9629A", 0.5, emit=0.9), 0.0)
    box((90, 0.5, 14), (X, -36, 23), mat("#4B3F8F", 0.5, emit=0.8), 0.0)
    for (x, y, s) in ((-13, -24, 1.5), (9, -26, 1.8), (-3, -30, 1.3), (19, -22, 1.2)): tree((X + x, y, -1.2), s, leaf="#2E4A3A", trunk="#2A2A3A")
    house((X - 24, -30, -1.2), 10, 7, "#3A3460", "#2A2448", "#2A2448")
    # hall inside
    floor((16, 14), (X, 7, 0), "planks")
    for sx in (-1, 1): box((0.4, 14, 16), (X + sx * 8.2, 7, 8), inside, 0.0)
    box((16, 0.4, 16), (X, 14.2, 8), inside, 0.0)
    for x in (X - 5.1, X + 5.1): box((6.0, 0.3, 3.4), (x, 0.4, 1.7), "#9B6B43", 0.02)
    box((2.4, 0.15, 1.8), (X - 5, 0.32, 6.4), mat("#D4A93A", 0.3, metal=0.6), 0.03); box((2.0, 0.1, 1.4), (X - 5, 0.4, 6.4), "#E8946A", 0.0)
    box((2.2, 1.2, 0.2), (X + 5, 1.2, 2.8), "#6E3F22", 0.03)
    for sx in (-1, 1): box((0.2, 0.2, 2.8), (X + 5 + sx * 0.9, 1.2, 1.4), "#6E3F22", 0.0)
    cone(0.6, 0.35, 0.7, (X + 5, 1.2, 4.2), mat("#FFE3A8", 0.5, emit=2.0)); cyl(0.08, 1.0, (X + 5, 1.2, 3.4), "#333333", 8, 0.0)
    addlight("C", area_light((X, -17, 10), (X, -3, 3), 1100, 12, "#C9B6FF"))
    addlight("C", area_light((X - 6, -12, 4), (X - 1, -3, 4), 300, 6, "#FFB37A"))
    D["hall_light"] = addlight("C", area_light((X, 9, 10), (X, -2, 5), 1300, 8, "#FFE2B8"))


def build_cast():
    h = Blox("hero", skin="light", shirt=GREEN, pants="#8D8F96", shoes="#F5F5F5", arms=GREEN,
             hat=("beanie", MUSTARD, MUSTARD), hair=("short", "#5A3A22"),
             extras=[("stripe", "#FFFFFF"), ("hands",), ("hood", GREEN_D)], face="neutral")
    g = Blox("gma", skin="light", shirt="#7B4BB3", pants="#4A4A6A", shoes="#3A2A2A", arms="#7B4BB3",
             hair=("bun", "#D9D9DE"), extras=[("placket", "#F3E6F7"), ("roundglasses", "#B8892A"), ("hands",), ("pearls", "#FFFFFF")], face="smug")
    gary = Blox("gary", skin="tan", shirt="#C0392B", pants="#3B4A6B", shoes="#4A3020", arms="#C0392B",
                hat=("cap", "#F07D1A"), hair=("short", "#5A3A22"), extras=[("plaid", "#2A1A1A"), ("beard", "#6B4226"), ("mustache", "#6B4226"), ("hands",)],
                face="grin", scale=1.12)
    dad = Blox("dad", skin="light", shirt="#3B6FB6", pants="#6B5A45", shoes="#2A2A2A", arms="#3B6FB6",
               hair=("short", "#4A3020"), extras=[("roundglasses", "#222222"), ("hands",)], face="neutral")
    mom = Blox("mom", skin="light", shirt="#E77FA8", pants="#2E3A5A", shoes="#F5F5F5", arms="#E77FA8",
               hair=("ponytail", "#8B4A2B"), extras=[("hands",)], face="happy")
    lily = Blox("lily", skin="tan", shirt="#F6D04D", pants="#5A7BD8", shoes="#F26B8A", arms="#F6D04D",
                hair=("pigtails", "#2A1A10"), extras=[("stripe", "#E85D75"), ("hands",)], face="grin", scale=0.78)
    mx = Blox("max", skin="tan", shirt="#8A8F99", pants="#2B2D42", shoes="#F5F5F5", arms="#8A8F99",
              hair=("spiky", "#2A1A10"), extras=[("headphones", "#1E1E1E", "#D8262A"), ("hands",), ("hood", "#767B85")], face="neutral", scale=0.92)
    D.update(hero=h, gma=g, gary=gary, dad=dad, mom=mom, lily=lily, max=mx)
    D["cast"] = [h, g, gary, dad, mom, lily, mx]
    D["defface"] = {c.name: f for c, f in zip(D["cast"], ("neutral", "smug", "grin", "neutral", "happy", "grin", "neutral"))}
    D["dog"] = Dog("biscuit", fur="#C8913F", dark="#8A5A2B", collar="#D8262A", scale=0.72)
    # forks for the lunging family
    D["forks"] = {}
    for c in (gary, dad, mom, lily, mx):
        D["forks"][c.name] = fork(parent=c.shR, loc=(0, 0, -1.9))
    # hero props
    sb = box((1.5, 1.47, 0.24), (0, 0.02, 1.12), "#D8262A", 0.06, parent=h.headpiv); D["sweatband"] = sb
    tb = Wishbone((0, 0, -2.15), 0.9, BONE, parent=h.shR, name="tinybone"); tb.root.rotation_euler = (math.pi, 0, 0)
    D["tinybone"] = tb
    blobs = [ball(r, p, "#F6EBD0", sy=0.5, parent=h.headpiv) for r, p in
             ((0.24, (0.05, -0.66, 1.12)), (0.17, (0.52, -0.66, 0.5)), (0.15, (-0.55, -0.66, 0.98)), (0.12, (-0.45, -0.67, 0.22)))]
    blobs.append(ball(0.35, (-0.2, -0.1, 1.75), "#F6EBD0", sz=0.6, parent=h.headpiv))
    D["mashface"] = join(blobs, "mashface")
    D["sp_hero"] = Wishbone((0, 0, -2.1), 1.0, BONE, parent=h.shR, name="sp_hero")
    D["sp_gma"] = Wishbone((0, 0, -2.1), 1.0, BONE, parent=g.shL, name="sp_gma")
    for w in (D["sp_hero"], D["sp_gma"]):       # only the broken-off arm is shown
        show(w.big, False); w.snap(0); w.root.rotation_euler = (math.pi, 0, 0)
    rL = box((0.5, 0.22, 0.75), (0, -0.1, -2.15), "#2A2A30", 0.05, parent=h.shL)
    rR = box((0.5, 0.22, 0.75), (0, -0.1, -2.15), "#2A2A30", 0.05, parent=h.shR)
    cyl(0.08, 0.06, (0, -0.14, -0.15), "#D8262A", 12, 0.0, rot=(math.pi / 2, 0, 0), parent=rR)
    D["remote_halves"] = [rL, rR]
    tr = box((0.5, 0.22, 1.5), (0, -0.1, -2.3), "#2A2A30", 0.05, parent=dad.shR)
    box((0.56, 0.3, 0.3), (0, -0.1, -2.3), "#B9B9B9", 0.02, parent=dad.shR)
    for k, c in enumerate(("#D8262A", "#4FA04A", "#3A6CC4")):
        cyl(0.07, 0.05, (0, -0.24, -2.6 - k * 0.22 + (0.0 if k else 0.0)), c, 10, 0.0, rot=(math.pi / 2, 0, 0), parent=dad.shR)
    D["taped_remote"] = [tr] + [o for o in dad.shR.children if o is not tr and o.name.startswith(("box", "cyl"))]
    t2 = turkey((0, 0, -2.25), 0.95, parent=gary.shR); t2.rotation_euler = (math.pi, 0, 0)
    D["turkey2"] = t2
    gl = empty((0.28, -0.8, 0.9), g.headpiv, "glint"); gl.scale = (0.45, 0.45, 0.45)
    box((0.9, 0.02, 0.09), (0, 0, 0), mat("#FFFFFF", 0.2, emit=12), 0.0, parent=gl)
    box((0.09, 0.02, 0.9), (0, 0, 0), mat("#FFFFFF", 0.2, emit=12), 0.0, parent=gl)
    box((0.5, 0.02, 0.06), (0, 0, 0), mat("#FFFFFF", 0.2, emit=12), 0.0, rot=(0, math.pi / 4, 0), parent=gl)
    D["glint"] = gl
    D["trophy_held"] = make_trophy()
    D["wb"] = Wishbone((0, 0, -50), 1.0, BONE, name="wb")


def build_pov(S):
    rig = empty((0, 0, 0), S.camera, "pov_rig")
    D["pov"] = rig
    D["pov_arm"] = {}
    for sd in ("L", "R"):
        p = empty((0, 0, 0), rig, "pov_" + sd); p.rotation_mode = 'QUATERNION'
        box((1.0, 1.0, 2.5), (0, 0, -1.15), GREEN, 0.08, parent=p)
        box((1.04, 1.04, 0.14), (0, 0, -2.38), GREEN_D, 0.03, parent=p)
        box((1.02, 1.02, 0.62), (0, 0, -2.75), SKIN, 0.09, parent=p)
        D["pov_arm"][sd] = p
    objs = {}
    for kind in ("bread", "celery", "pretzel", "remote"):
        hL = empty((0, 0, 0), rig, kind + "_L"); hR = empty((0, 0, 0), rig, kind + "_R")
        for sgn, hp in ((-1, hL), (1, hR)):
            if kind == "bread":
                stick(1.8, 0.2, "#E3B465", (sgn * 0.9, 0, 0), "x", parent=hp)
                for k in range(5): box((0.05, 0.05, 0.05), (sgn * (0.2 + k * 0.25), 0.1 * ((k % 2) * 2 - 1), 0.14), "#FFFFFF", 0.0, parent=hp)
            elif kind == "celery":
                box((1.8, 0.36, 0.22), (sgn * 0.9, 0, 0), "#9AD36A", 0.08, parent=hp)
                box((1.8, 0.06, 0.04), (sgn * 0.9, 0.05, 0.12), "#7CB84E", 0.0, parent=hp)
                if sgn > 0:
                    for k, (dx, dy) in enumerate(((1.85, 0.15), (1.95, -0.12), (2.05, 0.05), (1.9, 0.3))):
                        ball(0.2, (dx, dy, 0), "#5FA83A", sz=0.5, parent=hp)
            elif kind == "pretzel":
                pts = []
                for i in range(40):
                    s = i / 40 * 2 * math.pi
                    pts.append((0.95 * math.sin(s), 0.12 + 0.42 * math.sin(2 * s)))
                for i in range(17):
                    a = i / 16 * math.pi
                    pts.append((0.85 * math.cos(a), -0.15 - 0.5 * math.sin(a)))
                part = [ball(0.13, (x, y, 0), "#A0622D", parent=hp) for (x, y) in pts if (x < 0) == (sgn < 0) and abs(x) > 0.03]
                for k in range(4): part.append(box((0.07, 0.07, 0.05), (sgn * (0.3 + k * 0.15), 0.4 - k * 0.2, 0.12), "#FFFFFF", 0.0, parent=hp))
                join(part, "pretzel_" + ("L" if sgn < 0 else "R"))
            else:
                box((1.25, 0.66, 0.24), (sgn * 0.625, 0, 0), "#2A2A30", 0.06, parent=hp)
                for k, c in enumerate(("#D8262A", "#4FA04A", "#3A6CC4", "#F2C94C")):
                    cyl(0.08, 0.06, (sgn * (0.3 + 0.25 * k), 0.12 * ((k % 2) * 2 - 1), 0.13), c, 10, 0.0, parent=hp)
        objs[kind] = (hL, hR)
    D["pov_obj"] = objs
    D["pov_crumbs"] = confetti((0, 0, -3), 14, 1.6, 3, ("#E3B465", "#C9963F", "#F1D9A0"), (0.09, 0.09, 0.09), parent=rig)
    D["pov_sparks"] = confetti((0, 0, -3), 12, 2.0, 5, ("#FFE066", "#FFFFFF", "#7FD4FF"), (0.05, 0.05, 0.16), parent=rig)
    for o, v, ph in D["pov_sparks"]: o.data.materials[0] = mat("#FFE066", 0.3, emit=8)


def build_fx():
    D["crumbs"] = confetti((0, 0, -50), 14, 2.2, 1, (BONE, "#E8D3A8", "#FFFFFF"), (0.1, 0.1, 0.1))
    D["splat"] = confetti((0, 0, -50), 18, 3.0, 2, ("#F6EBD0", "#FFF4DE", "#EADBB8"), (0.32, 0.3, 0.26))
    D["spray"] = confetti((0, 0, -50), 12, 1.6, 6, ("#BFE6FF", "#FFFFFF"), (0.08, 0.08, 0.08))
    D["k_crumbs"] = confetti((0, 0, -50), 12, 1.8, 8, ("#E3B465", "#C9963F"), (0.14, 0.14, 0.14))


# =============================================================================== per-frame state
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.at(1000 + i * 30, 1000, 0); c.pose(); c.face(D["defface"][c.name]); show(c.headpiv, True)
    D["dog"].at(1000, 1200).pose()
    for f in D["forks"].values(): show(f, False)
    show(D["pov"], False)
    for o in [D["sweatband"], D["mashface"], D["turkey2"], D["glint"], D["trophy_held"], D["print"]] + D["remote_halves"] + D["taped_remote"]:
        show(o, False)
    D["glint"].scale = (0.45, 0.45, 0.45)
    for w in ("tinybone", "sp_hero", "sp_gma", "wb"):
        show(D[w].root, False)
    D["wb"].snap(0); show(D["wb"].brk, True)
    for bits in (D["crumbs"], D["splat"], D["spray"], D["k_crumbs"], D["pov_crumbs"], D["pov_sparks"]):
        confetti_at(bits, (0, 0, -50), 0)
    D["door"].rotation_euler = (0, 0, 0)
    D["mash"].scale = (1, 1, 1); D["bowl"].scale = (1, 1, 1)
    for ch in D["chairs"].values(): show(ch, False)
    show(D["chairs"]["p_hero"], True); show(D["chairs"]["p_gma"], True)
    for p, wax, fl in D["candles"]:
        wax.scale = (1, 1, 1.2); fl.location.z = 1.2 + 0.48
        fl.scale = (1, 1, 1 + 0.15 * math.sin(t * 23 + p.location.x))
    D["clock"].set(7.0 + 0.02 * t)
    D["turkey"].scale = (1, 1, 1)
    for g in D["tv"]: show(g, False)
    D["dogkey"].data.energy = 0.0


def mood(S):
    x = S.camera.location.x
    key = "A" if x < 50 else "B" if x < 125 else "L" if x < 175 else "C"
    for k, lst in D["lights"].items():
        for (l, e) in lst:
            if l is D.get("tvlight") and k == key: continue
            l.data.energy = e if k == key else 0.0
    sun = D["sun"]
    e, c, bgc, bgs = {"A": (1.2, "#FFD6A8", "#E8D2C0", 0.45), "B": (1.7, "#FFE9E0", "#DCE6F0", 0.6),
                      "L": (1.9, "#FFF1DD", "#E4DCF0", 0.6), "C": (0.25, "#B9A6FF", "#6A5AA0", 0.3)}[key]
    sun.data.energy = e; sun.data.color = srgb(c)
    D["bg"].inputs[0].default_value = (*srgb(bgc), 1); D["bg"].inputs[1].default_value = bgs
    fwd = S.camera.rotation_euler.to_matrix() @ Vector((0, 0, -1))
    for o in D["front"]: o.hide_render = not (fwd.y < -0.25)


# =============================================================================== layouts
def hold_wb_world(c, side, s=1.15, small=False, tilt=(0, 0, 0)):
    """Main wishbone held up in one hand (knob at the hand, tips up, facing -y)."""
    wb = D["wb"]; show(wb.root, True); show(wb.brk, small)
    wb.root.rotation_mode = 'XYZ'; wb.root.rotation_euler = tilt
    wb.root.scale = (s, s, s)
    wb.root.location = c.hand(side, 2.15) + Vector((0, -0.05, 0.05))


def duel(S, t, hero_face="determined", gma_face="smug", big_to="gma", bend=0.0, reach=90, hero_lean=0, gma_lean=0, amt=0.5):
    """Hero and grandma on the back side, cheated to camera, each pinching one end of the wishbone."""
    h, g = D["hero"], D["gma"]
    h.at(*HERO_P[:2], HERO_P[2]); g.at(*GMA_P[:2], GMA_P[2])
    h.idle(t, 1, amt * 0.4, armR=(reach, -5), armL=(8, 4), head=(18, 8, 0), lean=hero_lean)
    g.idle(t, 2, amt * 0.4, armL=(reach, -5), armR=(10, 4), head=(-18, 8, 0), lean=gma_lean)
    h.face(hero_face); g.face(gma_face)
    pH, pG = h.hand("R", 2.0), g.hand("L", 2.0)
    wb = D["wb"]; show(wb.root, True)
    if big_to == "gma": wb.between(pG, pH)
    else: wb.between(pH, pG)
    wb.snap(bend)
    return (pH + pG) / 2


def family_back(S, t, mode="watch"):
    """Dad, Mom, Max on the back side right; Gary left end; Lily right end. mode: watch | excited | shocked | sleep | wake"""
    spots = {"dad": (1.6, 5.4, 0), "mom": (4.4, 5.4, 0), "max": (7.2, 5.4, 0), "gary": (-9.4, 1.5, 90), "lily": (9.4, 1.5, -90)}
    for i, (n, (x, y, yaw)) in enumerate(spots.items()):
        c = D[n]
        if mode in ("sleep", "wake", "watch_sit"):
            show(D["chairs"][n], True)
            if mode == "sleep":
                c.face("sleepy")
                sit_idle(c, t, x, y, yaw, i, 0.3, armL=(5, 4), armR=(5, 4), head=(0, 28, 18 * (1 if i % 2 else -1)), bob=0.04 * math.sin(t * 1.6 + i))
            elif mode == "wake":
                c.face("shocked")
                sit_idle(c, t, x, y, yaw, i, 1.0, armL=(150, 25), armR=(150, 25), head=(0, -10, 0), bob=0.25)
            else:
                c.face("worried" if i % 2 else "neutral")
                hy, hp, _ = look(c, -4.0, 4.8, 3.8, yaw)
                sit_idle(c, t, x, y, yaw, i, 0.6, armL=(25, 4), armR=(25, 4), head=(hy, hp, 0))
        else:
            c.at(x, y, yaw)
            hy, hp, _ = look(c, -4.0, 4.8, 3.8, yaw)
            if mode == "shocked":
                c.face("shocked"); c.idle(t, i, 1.2, armL=(140, 30), armR=(140, 30), head=(hy, -10, 0), lean=-8)
            else:
                c.face(("grin", "happy", "shocked", "grin", "happy")[i] if mode == "excited" else "neutral")
                c.idle(t, i, 1.0, armL=(35, 6), armR=(35 + 15 * (mode == "excited") * math.sin(t * 8 + i), 6), head=(hy, hp, 0), lean=10)


def dinner(S, t):
    """Hook/loop: the whole family lunges at the turkey with forks; hero sits still, holding up a tiny wishbone."""
    h, g = D["hero"], D["gma"]
    show(D["chairs"]["hero"], True)
    sit_idle(h, t, HERO_SEAT[0], HERO_SEAT[1], 0, 1, 0.25, armR=(150, 12), armL=(12, 4), head=(0, -4, 0))
    h.face("neutral"); show(D["tinybone"].root, True)
    for i, (n, x, y, yaw, face) in enumerate((("dad", -0.2, 4.9, -8, "grin"), ("mom", -4.9, 4.4, 35, "happy"),
                                              ("gary", -2.7, 5.0, 12, "grin"), ("lily", -1.4, -2.0, 196, "grin"), ("max", -4.6, -1.8, 150, "angry"))):
        c = D[n]; ph = t * 7.5 + i * 1.7; st = 0.5 + 0.5 * math.sin(ph)
        c.at(x, y, yaw)
        c.pose(armR=(100 + 35 * st, 0), armL=(55 + 25 * math.sin(ph + 1.5), 12), lean=22 + 9 * st, head=(0, -22, 0), bob=0.06 * st)
        c.face(face); show(D["forks"][n], True)
    g.at(5.7, 4.9, -25); g.idle(t, 2, 0.6, armL=(20, 4), armR=(20, 4), head=look(g, *HERO_SEAT, 4.6, -25))
    g.face("smug")
    D["turkey"].scale = (1 + 0.03 * math.sin(t * 15), 1, 1 - 0.04 * math.sin(t * 15))
    D["dog"].at(6.8, -2.9, -15).pose(head=(0, -18), tail=30 * math.sin(t * 14), sit=1.0, eyes="open", ears=6 * math.sin(t * 5))


def hook_wide_cam(S, tau):
    """Continuous push-in used at 0.0 s and at the very end (tau negative) so the loop is seamless."""
    u = (tau + 1.8) / (1.05 + 1.8)
    p = Vector((1.8, -6.2, 6.6)).lerp(Vector((1.6, -4.6, 6.1)), u)
    S.cam(p, (1.4, 3.6, 4.2), 22, shake=0.03, t=tau + 40)


# =============================================================================== POV snapping
def pov_snap(S, t, kind, times, cam_pos, cam_tgt, lens=20, roll=0.0, cx=0.0, sparks=False, gap_mult=1.0):
    """POV: hero's blocky hands snap `kind` (bread|celery|pretzel|remote) on each time in `times`."""
    S.cam(cam_pos, cam_tgt, lens, roll=roll, shake=0.05, t=t)
    rig = D["pov"]; show(rig, True)
    for k2, (hL, hR) in D["pov_obj"].items():
        show(hL, k2 == kind); show(hR, k2 == kind)
    hL, hR = D["pov_obj"][kind]
    confetti_at(D["pov_crumbs"], (0, 0, -3), 0); confetti_at(D["pov_sparks"], (0, 0, -3), 0)
    # which snap are we in
    k = 0
    for i, ws in enumerate(times):
        if t >= ws - 0.14: k = i
    ws = times[k]; u = t - ws
    C = Vector((cx, 0.2, -3.0))
    if u < 0:
        th = 22 * ease((u + 0.14) / 0.14); gap = 0.0; shake = 0.0
    else:
        e = eout(u / 0.16)
        th = 22 + 38 * e; gap = 0.3 * e * gap_mult
    r = math.radians(th)
    hL.location = C + Vector((-gap, 0, 0)); hL.rotation_euler = (0, 0, r)
    hR.location = C + Vector((gap, 0, 0)); hR.rotation_euler = (0, 0, -r)
    for sd, sgn, hp, rr in (("L", -1, hL, r), ("R", 1, hR, -r)):
        grip = 1.5 if kind in ("bread", "celery") else 1.15
        end = hp.location + Matrix.Rotation(rr, 3, 'Z') @ Vector((sgn * grip, 0, 0))
        sh_nom = Vector((sgn * 1.7, -2.4, -0.3))
        d = (end - sh_nom).normalized()
        arm = D["pov_arm"][sd]
        arm.rotation_quaternion = d.to_track_quat('-Z', 'Y')
        arm.location = end - d * 2.75
    if u >= 0:
        confetti_at(D["pov_crumbs"], C, clamp(u / 0.35, 0.001, 0.999), gravity=3.0, down=(0, -1, 0))
        if sparks: confetti_at(D["pov_sparks"], C, clamp(u / 0.3, 0.001, 0.999), gravity=1.0, down=(0, -1, 0))


# =============================================================================== shots
def make_shots(S):
    W = S.wt
    sp = S.span
    shots = []

    def shot(t0, fn): shots.append((t0, fn))

    # ---------------- HOOK 0.00-3.09 (dining)
    def h1(S, t):
        dinner(S, t); hook_wide_cam(S, t)
    shot(0.0, h1)

    def h2(S, t):
        dinner(S, t)
        cam(S, t, 1.05, 1.73, (-1.3, -6.4, 6.9), (-1.1, -5.6, 6.6), (-1.3, 2.6, 4.3), lens=26, shake=0.04)
    shot(1.05, h2)

    def h3(S, t):
        dinner(S, t); D["hero"].face("neutral")
        cam_face(S, t, D["hero"], 6.2, 42, 1.73, 2.41, push=0.7, up=0.2, dz=-0.15)
    shot(1.73, h3)

    def h4(S, t):
        dinner(S, t); h = D["hero"]; h.face("determined")
        sit_idle(h, t, HERO_SEAT[0], HERO_SEAT[1], 0, 1, 0.2, armR=(160, 14), armL=(12, 4), head=(10, -4, 0))
        tip = h.hand("R", 3.0)
        hp = h.head_pos()
        mid = hp.lerp(tip, 0.5)
        cam(S, t, 2.41, 3.09, mid + Vector((0.2, -6.4, 0.2)), mid + Vector((0.15, -5.6, 0.15)), mid + Vector((0, 0, -0.55)), lens=40, shake=0.02)
    shot(2.41, h4)

    # ---------------- REFRAIN 1 3.09-4.52 (kitchen POV, breadsticks)
    snaps1 = [w["s"] for w in S.scenes[1]["words"]]
    cuts = [sp("refrain1")[0]] + snaps1[1:]
    var = [((-0.3, 0, 0), -7, 20), ((0.4, 0.2, 0.1), 6, 22), ((-0.1, -0.2, 0.2), -3, 19), ((0.5, 0.1, -0.1), 8, 21), ((-0.4, 0.3, 0.1), -5, 20)]
    for k, c0 in enumerate(cuts):
        def r1(S, t, k=k):
            off, rl, ln = var[k]
            pos = Vector((100, 5.2, 6.7)) + Vector(off)
            pov_snap(S, t, "bread", snaps1, pos, (100 + off[0] * 0.5, 2.3, 3.2), ln, rl, cx=0.15 * ((k % 2) * 2 - 1))
        shot(c0, r1)

    # ---------------- CHAMP 4.52-6.88 (grandma at the trophy wall)
    def gma_trophy(S, t, face="smug"):
        g = D["gma"]; g.at(-8.4, 9.4, 0)
        rub = math.sin(t * 9)
        g.idle(t, 2, 0.5, armL=(62, -22), armR=(58 + 6 * rub, -26 + 6 * rub), head=(-6, 10, 4))
        g.face(face)
        tr = D["trophy_held"]; show(tr, True)
        tr.location = g.hand("L", 2.1) + Vector((0.35, -0.35, 0.25)); tr.rotation_euler = (0.25, 0, 0.1)
        tr.scale = (1.3, 1.3, 1.3)

    def c1(S, t):
        gma_trophy(S, t)
        cam(S, t, sp("champ")[0], W("grandma", 2), (-8.0, 1.8, 6.0), (-8.2, 3.6, 5.8), (-8.4, 9.4, 3.7), (-8.4, 9.4, 3.8), lens=28, shake=0.02)
    shot(sp("champ")[0], c1)

    def c2(S, t):
        gma_trophy(S, t)
        g = D["gma"]; g.idle(t, 2, 0.3, armL=(62, -22), armR=(40, -10), head=(0, 2, 0))
        tn = W("never", 1)
        show(D["glint"], t > tn - 0.05); D["glint"].scale = (0.45 * pop_u(t, tn - 0.05, 0.2),) * 3
        cam_face(S, t, g, 4.4, 46, W("grandma", 2), sp("champ")[1], push=0.5, up=0.1, dz=-0.3)
    shot(W("grandma", 2), c2)

    # ---------------- TRAIN 6.88-8.69 (kitchen, dawn)
    def trainer(S, t, face="determined"):
        h = D["hero"]; h.at(100, 5.3, 0)
        f = math.sin(t * 13)
        h.idle(t, 1, 0.6, armL=(68 + 14 * f, -24), armR=(68 - 14 * f, -24), head=(0, 18, 0), lean=6)
        h.face(face); show(D["sweatband"], True)
        n = 150 + int(50 * clamp((t - W("two")) / (W("breakfast") - W("two"))))
        D["tally"].data.body = str(n)
        confetti_at(D["k_crumbs"], (100, 3.0, 3.6), clamp((t * 3.3) % 1, 0.001, 0.999), gravity=6)

    def t1(S, t):
        trainer(S, t)
        cam(S, t, sp("train")[0], W("two"), (101.4, -4.6, 7.4), (101.2, -3.6, 7.1), (100, 4, 4.3), lens=23, shake=0.03)
    shot(sp("train")[0], t1)

    def t2(S, t):
        trainer(S, t)
        cam(S, t, W("two"), W("before"), (98.4, -1.2, 4.3), (98.7, -0.6, 4.3), (100.2, 5.3, 4.5), lens=30, shake=0.04)
    shot(W("two"), t2)

    def t3(S, t):
        trainer(S, t, "angry")
        cam(S, t, W("before"), sp("train")[1], (102.1, -3.0, 4.9), (102.0, -2.3, 4.8), (101.0, 3.0, 4.6), lens=32, shake=0.02)
    shot(W("before"), t3)

    # ---------------- THREE 8.69-10.92
    def th1(S, t):
        pov_snap(S, t, "celery", [W("snap", 6)], (99.3, 5.1, 6.6), (99.7, 2.3, 3.2), 20, 4)
    shot(sp("three")[0], th1)

    def th2(S, t):
        pov_snap(S, t, "pretzel", [W("snap", 7)], (100.8, 5.1, 6.5), (100.4, 2.3, 3.2), 20, -5)
    shot(S.scenes[4]["words"][3]["s"], th2)

    def th3(S, t):
        pov_snap(S, t, "remote", [W("snapped") + 0.08], (100.0, 5.0, 6.7), (100.0, 2.2, 3.2), 19, 9, sparks=True)
    shot(W("snapped") - 0.11, th3)

    def th4(S, t):
        h = D["hero"]; h.at(100, 5.3, 0)
        h.idle(t, 1, 0.4, armL=(78, 18), armR=(78, 18), head=(0, 4, 0), bob=0.04)
        h.face("shocked"); show(D["sweatband"], True)
        for o in D["remote_halves"]: show(o, True)
        cam_face(S, t, h, 6.6, 36, W("remote", 1), sp("three")[1], push=0.6, up=0.2, dz=-1.2, shake=0.05)
    shot(W("remote", 1) + 0.06, th4)

    # ---------------- REMOTE 10.92-13.07 (living room)
    def dad_couch(S, t, face="neutral"):
        d = D["dad"]
        clicks = [W("only"), W("shows"), W("parades")]
        cl = max([pop_u(t, c, 0.12) * (1 - clamp((t - c) / 0.25)) for c in clicks] + [0])
        sit_idle(d, t, 148.4, 5.3, 0, 3, 0.5, seat=2.25, armR=(80 + 6 * cl, 6), armL=(15, 4), head=(6, 6, 0))
        d.face(face)
        for o in D["taped_remote"]: show(o, True)
        gi = 0 if t < W("shows") else (1 if t < W("parades") else 2)
        g = D["tv"][gi]; show(g, True)
        g.location.x = 150 + 0.15 * math.sin(t * 2)
        D["tvlight"].data.color = srgb(("#8FB4FF", "#FFB070", "#C79BFF")[gi])
        D["tvlight"].data.energy = 260

    def r1(S, t):
        dad_couch(S, t, "neutral")
        cam(S, t, sp("remote")[0], W("it"), (149.3, -0.4, 5.9), (149.1, 0.4, 5.6), (148.6, 5.3, 4.9), lens=32, shake=0.02)
    shot(sp("remote")[0], r1)

    def r2(S, t):
        dad_couch(S, t)
        cam(S, t, W("it"), W("parades") + 0.2, (150.1, 1.6, 5.0), (150.05, 0.6, 4.8), (150, -4.7, 4.3), lens=24, shake=0.01)
    shot(W("it"), r2)

    def r3(S, t):
        dad_couch(S, t, "worried")
        cam_face(S, t, D["dad"], 5.6, 42, W("parades") + 0.2, sp("remote")[1], push=0.6, up=0.1, dz=-0.35, side=0.4)
    shot(W("parades") + 0.2, r3)

    # ---------------- CHANT 13.07-14.18 (kitchen door drill)
    cw = [w["s"] for w in S.scenes[6]["words"]]

    def drill(S, t, phase):
        h = D["hero"]; show(D["sweatband"], True)
        lean = {0: 0, 1: -18, 2: -10, 3: 0}[phase]
        tw = {2: 22 * math.sin((t - cw[2]) * 18)}.get(phase, 0)
        h.at(110.9, 1.7, 90)
        h.idle(t, 1, 0.4, armL=(84 if phase != 1 else 74, 4), armR=(20, 6), head=(0, 6, 0), lean=lean, twist=tw)
        h.face({0: "determined", 1: "angry", 2: "angry", 3: "determined"}[phase])
        pB = D["knob"] + Vector((-1.25, 0, -0.1))
        pA = h.hand("L", 2.0)
        wb = D["wb"]; show(wb.root, True); wb.between(pB, pA, up=(0, -1, 0.6)); wb.snap(0)
        st = D.get("string")
        if st is None:
            st = cyl(1.0, 1.0, (0, 0, 0), "#FFFFFF", 6, 0.0, name="string"); D["string"] = st
        show(st, True); place_between(st, D["knob"], pB, 0.035)
        return pA, pB

    def ch(S, t, phase):
        pA, pB = drill(S, t, phase)
        h = D["hero"]
        if phase == 0:
            m = (pA + pB) / 2
            cam(S, t, cw[0], cw[1], (113.0, -2.6, 4.9), (113.1, -2.2, 4.8), (114.0, 1.7, 3.7), lens=30, shake=0.03)
        elif phase == 1:
            cam(S, t, cw[1], cw[2], (105.0, -6.4, 7.0), (105.4, -6.0, 6.9), (112.6, 2.0, 3.8), lens=24, shake=0.03)
        elif phase == 2:
            cam(S, t, cw[2], cw[3], (115.2, 0.0, 5.4), (115.0, 0.3, 5.35), h.head_pos() + Vector((0, 0, -0.3)), lens=40, shake=0.04)
        else:
            cam(S, t, cw[3], sp("chant")[1], (108.0, -5.4, 4.2), (108.4, -5.0, 4.2), (112.0, 1.7, 3.9), lens=28, shake=0.02)
    for k, c0 in enumerate([sp("chant")[0]] + cw[1:]):
        shot(c0, lambda S, t, k=k: ch(S, t, k))

    # ---------------- PULL 14.18-16.38 (dining)
    def p1(S, t):
        duel(S, t, "determined", "smug", "gma"); family_back(S, t, "excited")
        cam(S, t, sp("pull")[0], W("grandma", 3), (-2.0, -5.4, 3.6), (-1.8, -4.8, 3.8), (-2.0, 3.6, 4.8), lens=20, shake=0.03)
    shot(sp("pull")[0], p1)

    def p2(S, t):
        m = duel(S, t, "determined", "smug", "gma"); family_back(S, t, "excited")
        cam(S, t, W("grandma", 3), S.scenes[7]["words"][5]["s"], (-8.4, 7.3, 6.0), (-8.2, 7.0, 5.9), D["gma"].head_pos() + Vector((0, 0, -0.7)), lens=34, shake=0.02)
    shot(W("grandma", 3), p2)

    def p3(S, t):
        duel(S, t, "determined", "smug", "gma"); family_back(S, t, "excited")
        cam(S, t, S.scenes[7]["words"][5]["s"], sp("pull")[1], (0.4, 7.3, 6.0), (0.2, 7.0, 5.9), D["hero"].head_pos() + Vector((0, 0, -0.7)), lens=34, shake=0.02)
    shot(S.scenes[7]["words"][5]["s"], p3)

    # ---------------- REFRAIN 2 16.38-17.82 (extreme close-ups, the bone bends then SNAP)
    s2 = [w["s"] for w in S.scenes[8]["words"]]

    def bend2(t): return 0.0 if t < s2[0] else (clamp((t - s2[0]) / (s2[4] - s2[0])) if t < s2[4] else 1 + (t - s2[4]) / 0.25)

    def rf2(S, t, k):
        m = duel(S, t, "angry" if k != 3 else "determined", "smug", "gma", bend=bend2(t), amt=0.2, hero_lean=-4 * (k >= 2))
        family_back(S, t, "excited")
        h, g = D["hero"], D["gma"]
        if k == 0:
            cam_face(S, t, h, 2.7, 50, s2[0], s2[1], push=0.3, up=0.15, dz=0.05, shake=0.04, roll=-4)
        elif k == 1:
            cam(S, t, s2[1], s2[2], m + Vector((0.4, -3.4, 0.5)), m + Vector((0.3, -2.9, 0.4)), m, lens=50, shake=0.04, roll=5)
        elif k == 2:
            show(D["glint"], True); D["glint"].scale = (0.45 * pop_u(t, s2[2], 0.2),) * 3
            cam_face(S, t, g, 2.7, 50, s2[2], s2[3], push=0.3, up=0.15, dz=0.05, shake=0.04, roll=4)
        elif k == 3:
            cam(S, t, s2[3], s2[4], m + Vector((0.4, -1.6, 3.4)), m + Vector((0.35, -1.4, 3.0)), m + Vector((0, 0, 0.4)), lens=30, shake=0.05, roll=-8)
        else:
            if t >= s2[4]:
                confetti_at(D["crumbs"], m + Vector((0.2, 0, 0.3)), clamp((t - s2[4]) / 0.4, 0.001, 0.999), gravity=4)
            cam(S, t, s2[4], sp("refrain2")[1], m + Vector((-0.9, -2.8, 0.7)), m + Vector((-0.7, -2.3, 0.6)), m + Vector((0, 0, 0.2)), lens=45, shake=0.08, roll=-12)
    for k in range(5):
        shot(sp("refrain2")[0] if k == 0 else s2[k], lambda S, t, k=k: rf2(S, t, k))

    # ---------------- FLEW 17.82-21.56
    t_fly, t_land = S.scenes[9]["words"][2]["s"], W("potatoes", 1)
    fkeys = [(t_fly, (-7.2, 5.0, 4.9)), (t_fly + 0.3, (-5.4, 4.5, 7.0)), (W("past", 1), (-3.6, 3.9, 7.9)),
             (W("turkey", 1 + 1), (-0.4, 3.0, 8.3)), (W("past", 2), (1.2, 2.4, 8.1)), (W("pie"), (2.6, 2.1, 7.6)),
             (W("into"), (3.9, 1.8, 6.3)), (t_land, (5.25, 1.5, 4.3))]
    okeys = [(t_fly, ((0, 0, 1), (0.77, -0.64, 0))), (W("past", 1), ((0.85, 0, 0.5), (0, -1, 0))), (W("turkey", 2), ((1, 0, 0.08), (0, -1, 0))),
             (W("pie"), ((1, 0, 0.0), (0, -1, 0))), (W("into"), ((1, 0, -0.25), (0, -0.6, -0.8))), (t_land, ((1, 0, 0.02), (0, -0.05, -1)))]
    D["fkeys"], D["okeys"] = fkeys, okeys

    def flying(S, t):
        h = D["hero"]
        hp = keyed(t, fkeys)
        qs = [(tk, mat_hf(*hf).to_quaternion()) for tk, hf in okeys]
        q = qs[-1][1]
        if t <= qs[0][0]: q = qs[0][1]
        else:
            for (ta, qa), (tb, qb) in zip(qs, qs[1:]):
                if t <= tb: q = qa.slerp(qb, ease((t - ta) / (tb - ta))); break
        R = q.to_matrix()
        landed = t >= t_land
        fl = 0 if landed else math.sin(t * 16)
        h.pose(armL=(165 + 15 * fl, 25), armR=(165 - 15 * fl, 25), legL=8 * fl, legR=-8 * fl, head=(0, 0, 0),
               squash=(1 - 0.15 * (1 - clamp((t - t_land) / 0.2))) if landed else 1.0)
        h.root.rotation_mode = 'QUATERNION'; h.root.rotation_quaternion = q
        h.root.location = hp - R @ Vector((0, 0, 4.66))
        h.face("shocked")

    def pot_state(t):
        if t >= t_land:
            u = clamp((t - t_land) / 0.12)
            D["mash"].scale = (1 + 0.25 * u, 1 + 0.25 * u, 1 - 0.45 * u)
            D["bowl"].scale = (1 + 0.1 * (1 - clamp((t - t_land) / 0.25)),) * 2 + (1 - 0.15 * (1 - clamp((t - t_land) / 0.25)),)

    def fl1(S, t):
        g = D["gma"]
        m = duel(S, t, "shocked", "smug", "gma", bend=2.5, hero_lean=-26 * eout((t - sp("flew")[0]) / 0.3), amt=1.2)
        h = D["hero"]; f = math.sin(t * 15)
        h.idle(t, 1, 1.0, armR=(120 + 30 * f, 30), armL=(110 - 30 * f, 30), head=(18, -12, 0), lean=-26)
        hold_wb_world(g, "L", 1.15)
        g.idle(t, 2, 0.3, armL=(120, -10), armR=(10, 4), head=(-18, 0, 0))
        hold_wb_world(g, "L", 1.15)
        show_sp("sp_hero")
        family_back(S, t, "excited")
        cam(S, t, sp("flew")[0], t_fly, (-4.0, -3.8, 5.6), (-4.0, -3.2, 5.5), (-4.0, 5.0, 4.6), lens=20, shake=0.04)
    shot(sp("flew")[0], fl1)

    def fl_common(S, t):
        g = D["gma"]; g.at(*GMA_P[:2], GMA_P[2]); g.idle(t, 2, 0.4, armL=(120, -10), armR=(10, 4), head=(-30, -10, 0)); g.face("smug")
        hold_wb_world(g, "L", 1.15)
        family_back(S, t, "shocked")
        flying(S, t); pot_state(t)

    def fl2(S, t):
        fl_common(S, t)
        cam(S, t, t_fly, W("past", 1), (-1.4, -8.8, 6.6), (-1.2, -8.0, 6.6), (-1.6, 3.0, 5.6), lens=21, shake=0.05)
    shot(t_fly, fl2)

    def fl3(S, t):
        fl_common(S, t)
        hx = keyed(t, fkeys).x
        cam(S, t, W("past", 1), W("past", 2), (hx + 0.4, -4.4, 7.6), (hx + 0.4, -4.0, 7.6), (hx, 2.6, 6.3), lens=24, shake=0.04)
    shot(W("past", 1), fl3)

    def fl4(S, t):
        fl_common(S, t)
        cam(S, t, W("past", 2), W("into"), (1.8, -3.2, 4.0), (2.1, -3.0, 4.0), (2.9, 2.3, 5.5), lens=22, shake=0.04, roll=-6)
    shot(W("past", 2), fl4)

    def fl5(S, t):
        fl_common(S, t)
        if t >= t_land: confetti_at(D["splat"], (BOWL[0], BOWL[1], TZ + 1.0), clamp((t - t_land) / 0.6, 0.001, 0.999), gravity=6)
        cam(S, t, W("into"), sp("flew")[1], (4.3, -3.9, 6.0), (4.5, -3.3, 5.7), (5.2, 1.5, 4.1), lens=30, shake=0.03 + 0.1 * (t_land <= t < t_land + 0.3))
    shot(W("into"), fl5)

    # ---------------- POTATOES 21.56-23.82
    def flat_pot():
        D["mash"].scale = (1.25, 1.25, 0.55); show(D["print"], True); D["print"].location.z = TZ + 0.95

    def po1(S, t):
        flat_pot()
        h = D["hero"]; h.at(5.4, 5.0, 0); h.idle(t, 1, 0.3, armL=(10, 4), armR=(10, 4), head=(0, 0, 0))
        h.face("neutral"); show(D["mashface"], True); show_sp("sp_hero")
        cam_face(S, t, h, 5.4, 46, sp("potatoes")[0], W("have"), push=0.6, up=0.25, dz=-0.55)
    shot(sp("potatoes")[0], po1)

    def po2(S, t):
        flat_pot()
        cam(S, t, W("have"), W("grandma", 4), (5.4, -0.2, 8.8), (5.4, 0.4, 8.2), (5.4, 1.55, TZ + 0.9), lens=40, shake=0.01)
    shot(W("have"), po2)

    def gma_bigpiece(S, t, x, y, yaw, face="smug"):
        g = D["gma"]; g.at(x, y, yaw)
        g.idle(t, 2, 0.4, armL=(152, 6), armR=(12, 4), head=(0, -2, 0))
        g.face(face)
        hold_wb_world(g, "L", 1.3)

    def po3(S, t):
        flat_pot()
        gma_bigpiece(S, t, -1.8, 5.0, -15)
        tn = W("never", 2)
        show(D["glint"], t > tn); D["glint"].scale = (0.45 * pop_u(t, tn, 0.2),) * 3
        cam(S, t, W("grandma", 4), sp("potatoes")[1], (-1.9, -3.4, 6.4), (-2.0, -2.6, 6.2), (-2.1, 5.0, 5.6), lens=30, shake=0.02)
    shot(W("grandma", 4), po3)

    # ---------------- SECRET 23.82-26.37 (porch at dusk)
    def porch(S, t, gface="talk", hface="neutral", whisper=True):
        h, g = D["hero"], D["gma"]
        sit_idle(h, t, 197.9, -3.8, 18, 1, 0.4, armL=(30, 4), armR=(30, 4), head=(14, 4, 0))
        talk = 0.5 + 0.5 * math.sin(t * 17)
        sit_idle(g, t, 202.1, -3.8, -18, 2, 0.4, armL=(150 if whisper else 30, -4 if whisper else 4), armR=(28, 4),
                 head=(-22, 6, -6), lean=10 if whisper else 0, twist=-14 if whisper else 0)
        g.face(gface if talk > 0.4 or gface != "talk" else "smug"); h.face(hface)

    def se1(S, t):
        porch(S, t, "talk", "neutral")
        cam(S, t, sp("secret")[0], W("she", 2), (200, -12.8, 5.6), (200, -11.6, 5.4), (200, -3.8, 4.1), lens=30, shake=0.02)
    shot(sp("secret")[0], se1)

    def se2(S, t):
        porch(S, t, "talk", "neutral")
        cam_face(S, t, D["gma"], 5.0, 48, W("she", 2), W("she", 3), push=0.6, up=0.15, dz=-0.5, side=-0.6)
    shot(W("she", 2), se2)

    def se3(S, t):
        porch(S, t, "smug", "shocked", whisper=False)
        h = D["hero"]; h.pose(armL=(30, 4), armR=(30, 4), legL=88, legR=88, head=(10, -6, 0), bob=0.12 * pop_u(t, W("still", 1) - 0.1))
        cam_face(S, t, h, 5.6, 48, W("she", 3), sp("secret")[1], push=1.2, up=0.15, dz=-0.45, side=0.5)
    shot(W("she", 3), se3)

    # ---------------- REMATCH 26.37-28.21 (front door, Uncle Gary + backup turkey)
    def gary_door(S, t):
        u = eout((t - (sp("rematch")[0] + 0.05)) / 0.4)
        D["door"].rotation_euler = (0, 0, math.radians(100 * u))
        gy = D["gary"]; gy.at(200.0, -2.0, 180)
        gy.idle(t, 5, 0.8, armR=(172 + 4 * math.sin(t * 6), -30), armL=(25, 35), head=(0, -6, 0), bob=0.05 * math.sin(t * 6))
        gy.face("grin"); show(D["turkey2"], True)

    def rm1(S, t):
        gary_door(S, t)
        cam(S, t, sp("rematch")[0], W("brought"), (200, 11.0, 5.2), (200, 8.6, 5.1), (200, -2.0, 5.1), lens=27, shake=0.02)
    shot(sp("rematch")[0], rm1)

    def rm2(S, t):
        gary_door(S, t)
        cam(S, t, W("brought"), sp("rematch")[1], (200.8, 4.8, 2.4), (200.6, 3.9, 2.6), (200.0, -2.0, 5.8), lens=24, shake=0.03)
    shot(W("brought"), rm2)

    # ---------------- STANDOFF 28.21-30.54
    t_sneeze = W("sneezed")

    def candles_down(h):
        for p, wax, fl in D["candles"]: wax.scale = (1, 1, h); fl.location.z = h + 0.48

    def so_dog(S, t):
        dg = D["dog"]; dg.at(-4.0, 1.0, 0)
        if t < t_sneeze - 0.25: dg.pose(head=(0, 8), eyes="sleepy", sit=0.0, tail=4 * math.sin(t * 2))
        elif t < t_sneeze:
            u = (t - (t_sneeze - 0.25)) / 0.25
            dg.pose(head=(0, -22 * u), eyes="shut", mouth=0.6 * u, squash=1 + 0.08 * u)
        else:
            u = clamp((t - t_sneeze) / 0.15)
            dg.pose(head=(0, 26 - 10 * u), eyes="shut", mouth=0.3, squash=0.82 + 0.18 * u, ears=30 * (1 - u))
            confetti_at(D["spray"], dg.root.location + Vector((0, -1.6, 1.8)), clamp((t - t_sneeze) / 0.45, 0.001, 0.999), gravity=3)

    def st1(S, t):
        duel(S, t, "determined", "determined", "hero", amt=0.15); family_back(S, t, "watch_sit")
        cam(S, t, sp("standoff")[0], W("one", 2), (-4.0, -3.2, 5.5), (-4.0, -2.7, 5.4), (-4.0, 5.0, 4.5), lens=21, shake=0.0)
    shot(sp("standoff")[0], st1)

    def st2(S, t):
        duel(S, t, "determined", "determined", "hero", amt=0.15); family_back(S, t, "sleep")
        D["clock"].set(7.0 + ease((t - W("one", 2)) / 0.3))
        cam(S, t, W("one", 2), W("two", 2), (1.6, 6.6, 10.0), (1.6, 7.0, 10.0), (1.6, 11.75, 10.0), lens=40, shake=0.01)
    shot(W("one", 2), st2)

    def st3(S, t):
        duel(S, t, "determined", "determined", "hero", amt=0.1); family_back(S, t, "sleep"); candles_down(0.3)
        D["clock"].set(8.0 + ease((t - W("two", 2)) / 0.3)); so_dog(S, t)
        cam(S, t, W("two", 2), S.scenes[13]["words"][7]["s"], (-0.5, -8.6, 7.0), (-0.5, -7.8, 6.8), (-0.5, 3.2, 4.6), lens=21)
    shot(W("two", 2), st3)

    def st4(S, t):
        duel(S, t, "determined", "determined", "hero", amt=0.1); family_back(S, t, "sleep"); candles_down(0.3)
        D["clock"].set(9.0); so_dog(S, t)
        D["dogkey"].data.energy = 90
        cam(S, t, S.scenes[13]["words"][7]["s"], sp("standoff")[1], (-4.0, -4.2, 1.6), (-4.0, -3.6, 1.6), (-4.0, 0.4, 1.45), lens=30,
            shake=0.02 + 0.12 * (t_sneeze <= t < t_sneeze + 0.25))
    shot(S.scenes[13]["words"][7]["s"], st4)

    # ---------------- REFRAIN 3 30.54-32.24 (grandma flinches -> SNAP, hero gets the big piece)
    s3 = [w["s"] for w in S.scenes[14]["words"]]
    t_brk = s3[0] + 0.04

    def bend3(t): return 0.0 if t < t_brk - 0.12 else (clamp((t - (t_brk - 0.12)) / 0.12) if t < t_brk else 1 + (t - t_brk) / 0.25)

    def rf3(S, t, k):
        candles_down(0.3); D["clock"].set(9.0)
        h, g = D["hero"], D["gma"]
        if k < 3:
            m = duel(S, t, "determined" if k == 0 else "shocked", "shocked", "hero", bend=bend3(t), amt=0.4, gma_lean=-12 * pop_u(t, s3[0] - 0.2))
            g.pose(armL=(60, -10), armR=(40, 30), head=(-18, -10, 8), lean=-12, squash=1 - 0.08 * (1 - clamp((t - s3[0]) / 0.3)))
        family_back(S, t, "wake" if k >= 2 else "sleep")
        dg = D["dog"]; dg.at(-4.0, 1.0, 0).pose(head=(0, -10), eyes="wide", tail=40 * math.sin(t * 20))
        if k == 0:
            cam_face(S, t, g, 3.6, 50, s3[0], s3[1], push=0.4, up=0.15, dz=-0.1, shake=0.07, roll=6)
        elif k == 1:
            confetti_at(D["crumbs"], m + Vector((0.3, 0, 0.3)), clamp((t - t_brk) / 0.45, 0.001, 0.999), gravity=4)
            pH = h.hand("R", 2.2) + Vector((0.3, 0, 0.5))
            cam(S, t, s3[1], s3[2], pH + Vector((0.8, -3.4, 1.4)), pH + Vector((0.7, -3.0, 1.3)), pH, lens=34, shake=0.07, roll=-10)
        elif k == 2:
            cam(S, t, s3[2], s3[3], (0.4, -8.4, 6.6), (0.3, -7.8, 6.5), (0.6, 3.2, 4.6), lens=21, shake=0.06, roll=4)
        if k >= 3:
            h.at(*HERO_P[:2], HERO_P[2]); h.idle(t, 1, 0.6, armR=(128, 20), armL=(10, 4), head=(24, -4, 0)); h.face("shocked")
            g.at(*GMA_P[:2], GMA_P[2]); g.idle(t, 2, 0.4, armL=(55, -10), armR=(10, 4), head=(-20, 0, 0)); g.face("happy")
            hold_wb_world(h, "R", 1.25, tilt=(0, 0, 0.6)); show_sp("sp_gma")
            if k == 3:
                tip = h.hand("R", 2.6)
                cam(S, t, s3[3], s3[4], tip + Vector((0.5, -3.0, 0.1)), tip + Vector((0.4, -2.6, 0.1)), tip + Vector((-0.2, 0, -0.1)), lens=34, shake=0.05, roll=6)
            else:
                cam(S, t, s3[4], sp("refrain3")[1], (-5.4, -2.4, 3.3), (-5.6, -2.0, 3.4), (-6.8, 5.0, 5.4), lens=24, shake=0.05, roll=9)
    for k in range(5):
        shot(sp("refrain3")[0] if k == 0 else s3[k], lambda S, t, k=k: rf3(S, t, k))

    # ---------------- WIN 32.24-35.22
    def win_base(S, t, hface="shocked", gface="happy", pat=False, low=False):
        candles_down(0.3); D["clock"].set(9.0)
        family_back(S, t, "watch_sit")
        for n in ("dad", "mom", "max", "gary", "lily"): D[n].face("happy")
        h, g = D["hero"], D["gma"]
        h.at(*HERO_P[:2], 25)
        if low: h.idle(t, 1, 0.5, armR=(55, 0), armL=(10, 4), head=(20, 6, 0))
        else: h.idle(t, 1, 0.5, armR=(105, 14), armL=(10, 4), head=(8, 4, 0))
        h.face(hface)
        hold_wb_world(h, "R", 1.25, tilt=(0, 0, 0.4))
        if pat:
            g.at(HERO_P[0] + 2.3, 5.6, -55)
            g.idle(t, 2, 0.3, armL=(150 + 6 * math.sin(t * 9), -8), armR=(12, 4), head=(-35, 8, 0))
        else:
            g.at(HERO_P[0] + 2.6, 5.2, -22); g.idle(t, 2, 0.4, armL=(15, 4), armR=(15, 4), head=(0, 0, 0))
        g.face(gface)
        if not pat: show_sp("sp_gma")

    def w1(S, t):
        win_base(S, t, "shocked" if t < W("piece") + 0.1 else "happy")
        h = D["hero"]; hp = h.head_pos(); mid = hp.lerp(h.hand("R", 2.6), 0.45)
        fd = h.face_dir(); fd.z = 0; fd.normalize()
        cam(S, t, sp("win")[0], W("grandma", 5), mid + fd * 6.6 + Vector((0, 0, 0.2)), mid + fd * 5.9 + Vector((0, 0, 0.2)), mid + Vector((0, 0, -0.3)), lens=40, shake=0.02)
    shot(sp("win")[0], w1)

    def w2(S, t):
        win_base(S, t, "happy", "happy", pat=True, low=True)
        cam(S, t, W("grandma", 5), W("that"), (-5.7, -2.6, 6.2), (-5.7, -1.8, 6.0), (-5.7, 5.2, 5.0), lens=26, shake=0.02)
    shot(W("grandma", 5), w2)

    def w3(S, t):
        win_base(S, t, "happy", "talk" if math.sin(t * 16) > -0.2 else "happy", low=True)
        cam_face(S, t, D["gma"], 5.0, 48, W("that"), sp("win")[1], push=0.8, up=0.15, dz=-0.45)
    shot(W("that"), w3)

    # ---------------- CALLBACK 35.22-36.21
    def cb(S, t):
        win_base(S, t, "happy", "wink" if t >= W("loses", 3) - 0.05 else "smug", low=True)
        g = D["gma"]
        g.pose(armL=(15, 4), armR=(15, 4), head=(0, 0, 8 * pop_u(t, W("loses", 3) - 0.05)))
        cam_face(S, t, g, 3.5, 50, sp("callback")[0], sp("callback")[1], push=0.4, up=0.1, dz=-0.15)
    shot(sp("callback")[0], cb)

    # ---------------- LOOP 36.21-38.94 (back to the hook frame)
    def lp1(S, t):
        dinner(S, t); D["hero"].face("neutral")
        cam_face(S, t, D["hero"], 5.0, 50, sp("loop")[0], W("wishbone", 2), push=0.4, up=0.2, dz=-0.4, side=0.3)
    shot(sp("loop")[0], lp1)

    def lp2(S, t):
        dinner(S, t)
        hook_wide_cam(S, t - S.total)
    shot(W("wishbone", 2), lp2)

    shots.sort(key=lambda x: x[0])
    return shots


def frame(S, t):
    reset(S, t)
    if D.get("string") is not None: show(D["string"], False)
    fn = D["shots"][0][1]
    for t0, f in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    mood(S)
