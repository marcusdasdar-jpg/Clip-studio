"""The best burrito folder in town – 3D scenes (Agent 2, Animator). v2 script (17 beats). Shot list with times: ANIMATOR.md.

World layout (studs, +z up). Camera mostly looks +y.
  A  Toby's kitchen   x = 0     back wall y = 8 with a big WINDOW (x -9.5..1) + back DOOR (x 5..9) onto the street.
                                Island (-3, 2.4), Toby behind it at (-3, 4.8) facing -y. Fridge + poster left, clock between window and door.
  B  Party street     x = 0     right behind the kitchen: road y 12..32 along x, far houses y 36+, string lights, dance floor (22, 24),
                                speakers, confetti. Seen through the kitchen window/door in every kitchen shot. Giant tortilla at (0, 22).
  C  Contest stage    x = 200   stage (top z 1.6, front edge y 1), GOLDEN TORTILLA banner, 2 folding tables, trophy pedestal, crowd at y < 0
                                (Jay cheers in the front row).
Fixed cast from cast.py: Toby (hero "I"), Jay, Dancer (ALWAYS dancing somewhere in the background). Judge + townies are this clip's extras.
POV hands: world-space arms placed from the camera's shoulders to a target (fold the tortilla flaps).
"""
from blox import *
from cast import Toby, Jay, Dancer, Townie, dance
import bpy, math, random
from mathutils import Vector, Matrix

D = {}
GREEN, GREEN_D, MUSTARD, SKIN = "#2F7A47", "#24613A", "#E0A526", "#F5CDA6"
GOLD = None                              # gold material (built in build)
TOBY_K = (-3.0, 4.8)                     # Toby in the kitchen (behind the island)
ISL = (-3.0, 2.4)                        # island centre
ITOP = 2.65                              # island top surface
TT_K = (-3.0, 2.55)                      # folding tortilla on the island
DF = (22.0, 24.0)                        # dance floor centre (street)
GT = (0.0, 22.0)                         # giant tortilla centre (street)
SX = 200.0                               # stage set x
JX, JY = SX - 3.2, 2.6                   # judge spot on the stage
STZ = 1.6                                # stage top
WIND = Vector((0.75, -0.55, 0.35)).normalized()   # contest wind direction


# =============================================================================== helpers (same family as wishbone-grandma)
def cam(S, t, t0, t1, p0, p1, g0, g1=None, lens=30, lens1=None, shake=0.0, roll=0.0, roll1=None):
    u = clamp((t - t0) / max(1e-3, t1 - t0))
    u = 0.5 * u + 0.5 * ease(u)
    p = Vector(p0).lerp(Vector(p1), u); g = Vector(g0).lerp(Vector(g0 if g1 is None else g1), u)
    S.cam(p, g, lerp(lens, lens1 or lens, u), roll=lerp(roll, roll if roll1 is None else roll1, u), shake=shake, t=t)


def cam_face(S, t, c, dist, lens=42, t0=0.0, t1=1.0, push=0.0, up=0.15, side=0.0, dz=-0.3, shake=0.015, roll=0.0):
    hp = c.head_pos(); fd = c.face_dir(); fd.z = 0; fd.normalize()
    sv = fd.cross(Vector((0, 0, 1)))
    u = clamp((t - t0) / max(1e-3, t1 - t0))
    d = dist - push * u
    S.cam(hp + fd * d + Vector((0, 0, up)) + sv * side, hp + Vector((0, 0, dz)) + sv * side * 0.35, lens, roll=roll, shake=shake, t=t)


def pop_u(t, t0, dur=0.18):
    return pop((t - t0) / dur) if t >= t0 else 0.0


def keyed(t, keys):
    if t <= keys[0][0]: return Vector(keys[0][1])
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t <= tb:
            u = (t - ta) / (tb - ta); u = 0.5 * u + 0.5 * ease(u)
            return Vector(a).lerp(Vector(b), u)
    return Vector(keys[-1][1])


def addlight(k, l):
    D["lights"].setdefault(k, []).append((l, l.data.energy))
    return l


def setmood(key):
    D["mood"] = key


def wall_holes(y, x0, x1, h, holes, cin, cout, name="wall"):
    """Wall from x0..x1 at y (inside face toward -y) with rectangular holes [(hx0, hx1, hz0, hz1)]. Two skins: in/out colours."""
    xs = sorted({x0, x1} | {v for hx0, hx1, _, _ in holes for v in (hx0, hx1)})
    parts_in, parts_out = [], []
    for xa, xb in zip(xs, xs[1:]):
        cuts = sorted([(hz0, hz1) for hx0, hx1, hz0, hz1 in holes if hx0 <= xa and xb <= hx1])
        zs = [0.0]
        for hz0, hz1 in cuts: zs += [hz0, hz1]
        zs.append(h)
        for za, zb in zip(zs[0::2], zs[1::2]):
            if zb - za < 1e-3: continue
            parts_in.append(box((xb - xa, 0.25, zb - za), ((xa + xb) / 2, y + 0.125, (za + zb) / 2), cin, 0.0))
            parts_out.append(box((xb - xa, 0.25, zb - za), ((xa + xb) / 2, y + 0.375, (za + zb) / 2), cout, 0.0))
    return join(parts_in, name + "_in"), join(parts_out, name + "_out")


# =============================================================================== build
def build(S):
    global D, GOLD
    D = S.data
    GOLD = mat("#E8B731", 0.25, metal=0.85)
    sun, area = lighting("night")
    D["sun"] = sun; area.data.energy = 0.0
    D["bg"] = bpy.context.scene.world.node_tree.nodes["Background"]
    D["lights"] = {}
    D["mood"] = "A_night"
    bpy.context.scene.camera.data.clip_start = 0.05
    build_street(); build_kitchen(); build_stage()
    build_cast(); build_props(); build_pov(S)
    D["wind"] = WindFX(S.camera, n=14, bits=10)
    D["shots"] = make_shots(S)
    n = len(bpy.data.objects)
    print(f"[burrito] objects: {n}  meshes: {sum(1 for o in bpy.data.objects if o.type == 'MESH')}", flush=True)


def sky_mat(key, col, emit):
    m = mat(col, 0.5, emit=emit)
    D.setdefault("skymats", {})[key] = m
    return m


def set_mat_col(m, hexcol, emit=None):
    b = m.node_tree.nodes["Principled BSDF"]
    c = (*srgb(hexcol), 1)
    b.inputs["Base Color"].default_value = c
    if "Emission Color" in b.inputs: b.inputs["Emission Color"].default_value = c
    if emit is not None and "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = emit


# ------------------------------------------------------------------------------- B street (behind the kitchen)
def build_street():
    floor((200, 120), (0, 30, -0.05), "#3E7A3A")                                          # grass everywhere
    box((120, 20, 0.1), (0, 22, 0.0), "#3B3F4C", 0.0, name="road")
    dash = [box((2.4, 0.3, 0.02), (x, 22, 0.06), "#F2D45C", 0.0) for x in range(-60, 61, 6)]
    join(dash, "dashes")
    box((120, 3.6, 0.3), (0, 10.3, 0.1), "#B9B4AA", 0.03, name="walk_near")
    box((120, 3.6, 0.3), (0, 33.8, 0.1), "#B9B4AA", 0.03, name="walk_far")
    # far houses facing the street (-y), lit windows
    cols = (("#F28B82", "#7A3B3B"), ("#8EC5FF", "#2F4A7A"), ("#FFE08A", "#A0522D"), ("#B7E4A0", "#3E6B3A"),
            ("#D7B5FF", "#5A3A7A"), ("#FFC48A", "#8A4A2A"), ("#9EE6E0", "#2F6A6A"))
    for i, x in enumerate(range(-45, 46, 15)):
        w, r = cols[i % len(cols)]
        house_lite((x, 40, 0), 11, 9 + (i % 3), w, r, "#5A3A22", 0, name=f"fh{i}")
    # neighbours on the kitchen side (facing +y)
    for i, x in enumerate((-30, 30, -48, 48)):
        w, r = cols[(i + 3) % len(cols)]
        house_lite((x, 3, 0), 12, 10, w, r, "#5A3A22", 180, name=f"nh{i}")
    # night sky backdrop (colour changes with the mood)
    box((220, 1, 60), (0, 80, 30), sky_mat("B_top", "#1E2A66", 1.0), 0.0, name="sky_b")
    box((220, 1.2, 14), (0, 79, 5), sky_mat("B_low", "#5B3F8F", 1.0), 0.0, name="sky_b2")
    D["moon"] = ball(3.0, (-30, 78, 38), mat("#FFF4D6", 0.4, emit=3.0))
    # string lights: across the street + one along the near sidewalk (seen through the window)
    for x in (-24, -12, 0, 12, 24, 36):
        light_strand((x - 3, 9.2, 10.5), (x + 3, 35, 10.5), n=16, sag=1.6, name=f"strandX{x}")
    D["strand_near"] = light_strand((-22, 12.5, 9.6), (22, 12.5, 9.6), n=26, sag=1.2, name="strand_near")
    light_strand((10, 30, 9.0), (34, 30, 9.0), n=14, sag=1.0, name="strand_far")
    poles = []
    for x in (-27, -15, -3, 9, 21, 33, 39):
        poles.append(cyl(0.18, 11, (x, 35.4, 5.5), "#3A3A44", 8, 0.0)); poles.append(cyl(0.18, 11, (x, 9.0, 5.5), "#3A3A44", 8, 0.0))
    join(poles, "poles")
    # dance floor + speakers
    m1, m2 = mat("#FF3FA4", 0.3, emit=1.6), mat("#3FD8FF", 0.3, emit=1.6)
    D["dfm"] = (m1, m2)
    t1, t2 = [], []
    for i in range(4):
        for j in range(4):
            o = box((2.2, 2.2, 0.12), (DF[0] - 3.3 + i * 2.2, DF[1] - 3.3 + j * 2.2, 0.1), m1 if (i + j) % 2 else m2, 0.03)
            (t1 if (i + j) % 2 else t2).append(o)
    join(t1, "df1"); join(t2, "df2")
    D["speakers"] = [speaker((DF[0] - 6.5, DF[1] + 4.5, 0), 1.0, 20), speaker((DF[0] + 6.5, DF[1] + 4.5, 0), 1.0, -20)]
    # party lights
    addlight("B", area_light((0, 10, 26), (0, 24, 0), 9000, 40, "#C8D2FF"))
    addlight("B", area_light((10, 4, 9), (8, 20, 3), 2200, 18, "#FFE2C2"))
    addlight("B", point_light((DF[0] - 4, DF[1] - 2, 6), "#FF4FD8", 900, 1.0))
    addlight("B", point_light((DF[0] + 4, DF[1] + 1, 6), "#4FD8FF", 900, 1.0))
    addlight("B", point_light((-6, 16, 7), "#FFB347", 900, 1.0))
    addlight("B", point_light((-14, 22, 7), "#C77DFF", 700, 1.0))
    addlight("B", area_light((0, 40, 16), (0, 18, 2), 2500, 30, "#9B7BFF"))           # back rim from the far houses
    D["rain_b"] = ConfettiRain((-3, 17, 0), size=(30, 12, 12), n=70, seed=2, name="rain_b")


# ------------------------------------------------------------------------------- A kitchen
def build_kitchen():
    cin, cout = "#F6C98E", "#6FA8C9"
    floor((32, 20), (0, -1.6, 0.02), planks("#C99A62", "#B9874F"))
    wi, wo = wall_holes(8.0, -16, 16, 18, [(-9.5, 1.0, 3.4, 11.4), (5.0, 9.0, 0.0, 8.6)], cin, cout, "kwall")
    D["kwall"] = (wi, wo)
    box((33, 1.2, 1.0), (0, 8.5, 18.3), "#7A3B3B", 0.05)                                  # roof edge seen from the street
    box((33.4, 21.0, 0.8), (0, -1.9, 18.4), "#7A3B3B", 0.04, name="kroof")
    box((32.4, 0.6, 2.4), (0, 7.9, 1.2), "#E08A4A", 0.03)                               # wainscot (inside)
    for sx in (-1, 1): box((0.4, 20, 18), (sx * 16.2, -1.8, 9), cin, 0.0)
    # window frame + sill + cross
    tr = "#FFFFFF"
    fr = [box((10.9, 0.5, 0.35), (-4.25, 7.9, 3.25), tr, 0.04), box((10.9, 0.5, 0.35), (-4.25, 7.9, 11.55), tr, 0.04),
          box((0.35, 0.5, 8.5), (-9.65, 7.9, 7.4), tr, 0.04), box((0.35, 0.5, 8.5), (1.15, 7.9, 7.4), tr, 0.04),
          box((0.2, 0.3, 8.0), (-4.25, 8.1, 7.4), tr, 0.02), box((10.5, 0.3, 0.2), (-4.25, 8.1, 7.4), tr, 0.02)]
    join(fr, "winframe")
    box((11.2, 1.3, 0.3), (-4.25, 7.45, 3.15), "#FFFFFF", 0.04, name="sill")
    D["plants"] = [potted_plant((x, 7.45, 3.3), s, pot, leaf, name=f"plant{i}") for i, (x, s, pot, leaf) in
                   enumerate(((-8.6, 1.0, "#C8653A", "#4F9A3A"), (-6.7, 0.8, "#3E8FC2", "#5FB04A"), (-0.2, 1.1, "#E8C34A", "#3F8A35")))]
    # door (opens outward) + frame
    df = [box((0.35, 0.5, 8.9), (4.85, 7.9, 4.45), tr, 0.04), box((0.35, 0.5, 8.9), (9.15, 7.9, 4.45), tr, 0.04),
          box((4.6, 0.5, 0.35), (7.0, 7.9, 8.75), tr, 0.04)]
    join(df, "doorframe")
    hp = empty((9.0, 8.4, 0), name="door_hinge")
    box((4.0, 0.25, 8.5), (-2.0, 0, 4.25), "#3E8FC2", 0.05, parent=hp)
    box((2.4, 0.1, 2.2), (-2.0, -0.15, 6.0), mat("#FFE9A8", 0.4, emit=0.6), 0.02, parent=hp)
    ball(0.2, (-3.5, -0.2, 4.0), GOLD, parent=hp)
    D["door"] = hp
    # fridge + poster
    box((4.0, 3.2, 9.6), (-13.4, 6.2, 4.8), "#F3F3F3", 0.18, name="fridge")
    box((0.18, 0.25, 2.4), (-11.8, 4.5, 6.6), "#BBBBBB", 0.04); box((0.18, 0.25, 1.6), (-11.8, 4.5, 2.6), "#BBBBBB", 0.04)
    box((4.02, 0.05, 0.08), (-13.4, 4.6, 4.2), "#BBBBBB", 0.0)
    pp = empty((-13.6, 4.5, 8.3), name="poster_piv")                                     # hinged at the top edge (flaps in the wind)
    box((2.9, 0.06, 3.8), (0, 0, -1.9), "#FFF1C4", 0.02, parent=pp)
    box((2.6, 0.04, 0.5), (0, -0.04, -0.35), "#D8262A", 0.0, parent=pp)
    text3d("GOLDEN", (0, -0.08, -1.0), 0.55, "#7A4A00", 0.03, parent=pp)
    text3d("TORTILLA", (0, -0.08, -1.55), 0.5, "#7A4A00", 0.03, parent=pp)
    tp = empty((0, -0.08, -2.55), pp, "poster_trophy")
    cyl(0.5, 0.06, (0, 0, 0.15), GOLD, 32, 0.01, rot=(math.pi / 2, 0, 0), parent=tp)
    box((0.12, 0.05, 0.4), (0, 0, -0.45), GOLD, 0.01, parent=tp); box((0.6, 0.05, 0.15), (0, 0, -0.7), GOLD, 0.01, parent=tp)
    text3d("SATURDAY", (0, -0.08, -3.4), 0.36, "#D8262A", 0.03, parent=pp)
    ball(0.16, (0, -0.08, -0.05), "#D8262A", parent=pp)                                 # magnet
    D["poster"] = pp
    # back counter (right of the door) + upper cabinets
    box((6.4, 2.6, 2.9), (12.6, 6.6, 1.45), "#3E8FC2", 0.05); box((6.8, 3.0, 0.3), (12.6, 6.5, 3.05), "#EEE7D8", 0.04)
    box((6.4, 1.6, 3.0), (12.6, 7.2, 10.5), "#3E8FC2", 0.05)
    bowl((11.2, 6.6, 3.2), 0.7, 0.45, "#E04F3A", "#F4F1E6"); cyl(0.5, 1.2, (13.8, 6.8, 3.8), "#D9D9DE", 20, 0.05)
    D["clock"] = WallClock((3.0, 7.85, 10.6), r=1.05)
    # island
    box((8.0, 3.0, ITOP - 0.3), (ISL[0], ISL[1], (ITOP - 0.3) / 2), "#3E8FC2", 0.06, name="island")
    box((8.8, 3.6, 0.3), (ISL[0], ISL[1], ITOP - 0.15), planks("#D9B07A", "#CDA36C", 1.2), 0.05, name="island_top")
    stack = [tortilla_disc((-6.5, 2.2, ITOP + 0.04 + i * 0.075), 0.95, 0.07) for i in range(7)]
    join(stack, "tstack")
    bowl((-6.4, 3.75, ITOP), 0.45, 0.36, "#F2F2F2", "#8A4B2A"); bowl((-5.2, 0.95, ITOP), 0.45, 0.36, "#F2C94C", "#F4F1E6")
    bowl((-0.9, 0.95, ITOP), 0.42, 0.34, "#7CC453", "#D9452B")
    # burrito tower (Jenga style), rows shown as it grows
    D["tower"] = []
    for k in range(7):
        z = ITOP + 0.36 + k * 0.66
        if k % 2 == 0:
            row = [capsule(1.7, 0.33, (0.25, 2.45 + dy, z), axis="x", seed=k * 2 + i) for i, dy in enumerate((-0.36, 0.36))]
        else:
            row = [capsule(1.7, 0.33, (0.25 + dx, 2.45, z), axis="y", seed=k * 2 + i) for i, dx in enumerate((-0.36, 0.36))]
        D["tower"].append(join(row, f"tower{k}"))
    # hanging lamp
    cyl(0.04, 5.0, (ISL[0], ISL[1], 15.5), "#222222", 6, 0.0)
    cone(1.2, 0.35, 1.0, (ISL[0], ISL[1], 12.6), "#2F7A47")
    ball(0.35, (ISL[0], ISL[1], 12.05), mat("#FFE7A0", 0.3, emit=6.0))
    # the folding tortilla (POV + Toby)
    D["tt"] = Tortilla((TT_K[0], TT_K[1], ITOP), r=1.5, name="tt")
    # lights
    addlight("A", area_light((-11, -10, 14), (-3, 4, 4), 2600, 12, "#FFE2C0"))
    addlight("A", area_light((9, -7, 9), (-3, 4, 4), 900, 8, "#FFD9B0"))
    addlight("A", point_light((ISL[0], ISL[1], 11.2), "#FFC27A", 350, 0.8))
    addlight("A", area_light((-4.5, 7.2, 10), (-3, 3.5, 4.5), 700, 5, "#E07DFF"))         # party glow rim through the window
    addlight("A", area_light((7, 7.0, 9), (7, 2, 4), 300, 4, "#7DD8FF"))
    addlight("W", area_light((-3.0, 11.0, 7.0), (-3.0, 5.0, 5.0), 900, 4, "#FFE2B8"))           # lights Toby's face from inside (exterior loop shot)


# ------------------------------------------------------------------------------- C contest stage
def build_stage():
    X = SX
    floor((160, 140), (X, 0, -0.05), "#3E7A3A")
    floor((90, 70), (X, 0, 0.0), "#B3A48C")
    tiles = [box((3.8, 3.8, 0.04), (X - 40 + i * 4, -30 + j * 4, 0.02), "#A39378", 0.0) for i in range(21) for j in range(15) if (i + j) % 2]
    join(tiles, "plaza_tiles")
    box((28, 10, STZ), (X, 6, STZ / 2), planks("#B5703A", "#A5642F", 0.8), 0.04, name="stage")
    box((28.2, 0.3, STZ), (X, 0.95, STZ / 2), "#7A2E2E", 0.02)
    for i in range(3): box((5, 1.0, STZ * (i + 1) / 3), (X, 0.0 - i * 1.0 + 0.0, STZ * (i + 1) / 6), "#9A5A2A", 0.03)
    # banner frame
    for x in (-12, 12): cyl(0.3, 13, (X + x, 11.2, 6.5), "#E8E3D8", 12, 0.02)
    box((24.6, 0.5, 0.5), (X, 11.2, 12.9), "#E8E3D8", 0.04)
    bp = empty((X, 11.0, 12.6), name="banner_piv")
    box((20, 0.25, 3.4), (0, 0, -1.7), "#C62F2F", 0.06, parent=bp)
    box((20.4, 0.2, 0.35), (0, -0.05, -3.4), "#F2C230", 0.02, parent=bp)
    text3d("GOLDEN TORTILLA", (0, -0.2, -1.7), 2.0, "#FFD54A", 0.08, parent=bp)
    D["banner"] = bp
    D["stage_strands"] = [light_strand((X - 12, 11.0, 12.6), (X - 30, -18, 9), n=18, sag=2.0, name="sstr1"),
                          light_strand((X + 12, 11.0, 12.6), (X + 30, -18, 9), n=18, sag=2.0, name="sstr2"),
                          light_strand((X - 30, -18, 9), (X + 30, -18, 9), n=30, sag=2.0, name="sstr3")]
    # tables: Toby (left), townie folder (centre). (v2: Jay is not a contestant, he cheers in the front row)
    D["tables"] = {}
    for k, x in (("toby", X - 6), ("mid", X)):
        p, top = folding_table((x, 6.4, STZ), 4.6, 2.2, 2.9)
        D["tables"][k] = p
    D["ttop"] = STZ + 2.9 + 0.08
    # flying tortillas (stacked on the toby + mid tables at rest)
    D["discs"] = []
    for i in range(7):
        tx = X - 6 if i < 4 else X
        rest = Vector((tx - 1.3 + 0.5 * (i % 2), 6.3, D["ttop"] + 0.04 + (i % 4) * 0.08))
        D["discs"].append((tortilla_disc(rest, 1.1, 0.08, name=f"disc{i}"), rest))
    # pedestal (trophy rests here during the contest)
    box((1.8, 1.8, 2.6), (X + 3.5, 2.3, STZ + 1.3), "#FFFFFF", 0.06)
    box((2.1, 2.1, 0.25), (X + 3.5, 2.3, STZ + 2.65), "#C62F2F", 0.04)
    # plaza backdrop houses + dusk sky
    cols = (("#FFC48A", "#8A4A2A"), ("#D7B5FF", "#5A3A7A"), ("#8EC5FF", "#2F4A7A"), ("#F28B82", "#7A3B3B"))
    for i, x in enumerate((-24, -8, 8, 24)):
        w, r = cols[i]
        house_lite((X + x, 26, 0), 13, 10 + 2 * (i % 2), w, r, "#5A3A22", 0, name=f"sh{i}")
        house_lite((X + x, -34, 0), 13, 10, cols[(i + 2) % 4][0], cols[(i + 2) % 4][1], "#5A3A22", 180, name=f"sb{i}")
    box((150, 1, 50), (X, 60, 30), sky_mat("C_top", "#3B2E7A", 1.0), 0.0)
    box((150, 1.2, 12), (X, 59, 6), sky_mat("C_low", "#F08A5B", 1.3), 0.0)
    box((150, 1, 50), (X, -64, 30), sky_mat("C_top2", "#3B2E7A", 1.0), 0.0)
    box((150, 1.2, 12), (X, -63, 6), sky_mat("C_low2", "#C25A8A", 1.2), 0.0)
    addlight("C", area_light((X - 8, -14, 16), (X, 6, 4), 6500, 16, "#FFE6C8"))
    addlight("C", area_light((X + 14, -8, 10), (X, 6, 4), 2000, 10, "#C9B6FF"))
    addlight("C", area_light((X, 17, 15), (X, 4, 4), 2200, 12, "#FFB37A"))
    addlight("C", area_light((X, 12, 13), (X, -6, 2), 3800, 20, "#FFE2C8"))               # lights the crowd (reverse shots)
    addlight("C", point_light((X - 14, -2, 7), "#FF4FD8", 600, 1.0))
    addlight("C", point_light((X + 14, -2, 7), "#4FD8FF", 600, 1.0))
    D["rain_c"] = ConfettiRain((X, -2, 0), size=(30, 14, 12), n=60, seed=7, name="rain_c")


# ------------------------------------------------------------------------------- cast + props
def build_cast():
    toby = Toby(); jay = Jay(); dj = Dancer()
    judge = Blox("judge", skin="light", shirt="#2B3A67", pants="#5A5F6B", shoes="#2A2A2A", arms="#2B3A67",
                 hair=("bald", ""), extras=[("belly", "#2B3A67"), ("sash", "#D8262A"), ("whistle", "#C9CCD2"),
                                            ("bigmustache", "#C9CCD2"), ("hands",)], face="neutral", scale=1.06)
    for sx in (-1, 1): box((0.18, 0.9, 0.5), (sx * 0.68, 0.1, 0.75), "#C9CCD2", 0.06, parent=judge.headpiv)
    crowd = [Townie(i) for i in range(8)]
    folder = Townie(9, name="folder", party=False)
    D.update(toby=toby, jay=jay, dj=dj, judge=judge, crowd=crowd, folder=folder)
    D["cast"] = [toby, jay, dj.c, judge, folder] + crowd
    D["defface"] = {c.name: c.head.data.materials[0].name.split("_")[1] for c in D["cast"]}
    # Toby extras: sweatband (from training on) + flour on the sleeves
    D["sweatband"] = box((1.5, 1.47, 0.26), (0, 0.02, 1.05), "#FFFFFF", 0.06, parent=toby.headpiv)
    fl = [box((0.6, 0.06, 0.5), (0.05, -0.5, -0.9), "#FFFFFF", 0.02, parent=toby.shL),
          box((0.5, 0.06, 0.45), (-0.05, -0.5, -1.2), "#FFFFFF", 0.02, parent=toby.shR)]
    D["flour"] = fl
    # Jay: glow necklace
    D["jayglow"] = torus(0.78, 0.07, (0, -0.06, 2.0), mat("#39FF88", 0.3, emit=4.0), rot=(0.3, 0, 0), parent=jay.hip)
    # judge props: clipboard (L), start flag (R), score card (R)
    cb = empty((0, 0, 0), name="clipboard")
    box((1.0, 0.1, 1.35), (0, 0, 0), "#8A5A34", 0.03, parent=cb); box((0.85, 0.05, 1.1), (0, -0.06, -0.05), "#FFFFFF", 0.0, parent=cb)
    box((0.4, 0.1, 0.15), (0, -0.08, 0.62), "#B9B9B9", 0.02, parent=cb)
    D["clipboard"] = cb
    fg = empty((0, 0, -2.0), judge.shR, "flag")
    cyl(0.06, 2.4, (0, 0, -0.9), "#E8E3D8", 8, 0.0, parent=fg)
    fl2 = empty((0, 0, -2.0), fg, "flag_cloth")
    box((1.3, 0.04, 0.9), (0.66, 0, -0.1), "#D8262A", 0.01, parent=fl2)
    box((0.65, 0.05, 0.45), (0.33, 0, 0.12), "#FFFFFF", 0.0, parent=fl2); box((0.65, 0.05, 0.45), (0.98, 0, -0.33), "#FFFFFF", 0.0, parent=fl2)
    D["flag"] = fg; D["flagcloth"] = fl2
    card = empty((0, 0, -50), name="card")
    box((1.6, 0.08, 1.3), (0, 0, -0.5), "#FFFFFF", 0.04, parent=card)
    text3d("10", (0, -0.08, -0.5), 1.05, "#D8262A", 0.04, rot=(math.pi / 2, 0, 0), parent=card)
    D["card"] = card
    # trophy (golden tortilla on a cup) – placed per shot
    tr = empty((0, 0, 0), name="trophy")
    box((1.0, 1.0, 0.3), (0, 0, 0.15), "#5A3418", 0.04, parent=tr)
    cyl(0.12, 0.7, (0, 0, 0.62), GOLD, 12, 0.0, parent=tr)
    cyl(0.4, 0.12, (0, 0, 0.98), GOLD, 20, 0.02, parent=tr)
    cyl(0.75, 0.1, (0, 0, 1.75), GOLD, 32, 0.02, rot=(math.pi / 2, 0, 0), parent=tr)
    for k in range(5):
        a = k * 1.25
        ball(0.09, (math.cos(a) * 0.4, -0.06, 1.75 + math.sin(a) * 0.4), mat("#C99A20", 0.3, metal=0.8), sz=0.4, sy=0.3, parent=tr)
    D["trophy"] = tr
    # held tortilla (hook / loop)
    D["held"] = tortilla_disc((0, 0, -50), 1.05, 0.08, name="held")


def build_props():
    # giant tortilla + street-long burrito
    D["gtt"] = Tortilla((GT[0], GT[1], 0.12), r=9.0, th=0.35, name="giant")
    D["gtt"].burrito.hide_render = True
    D["gb"] = capsule(30, 3.0, (GT[0], GT[1], 3.0), name="giant_burrito", seed=9)
    # flour puff + flying hats
    D["puff"] = confetti((0, 0, -50), 14, 1.4, 3, ("#FFFFFF", "#F4F1E6", "#EFD49B"), (0.12, 0.12, 0.12))
    D["hats"] = [cone(0.5, 0.0, 1.0, (0, 0, -50), c) for c in ("#FF5A5A", "#5AC8FF", "#FFD34A", "#7CE07C")]


def build_pov(S):
    D["pov_arm"] = {}
    for sd in ("L", "R"):
        p = empty((0, 0, 0), name="pov_" + sd); p.rotation_mode = 'QUATERNION'
        box((1.0, 1.0, 2.5), (0, 0, -1.15), GREEN, 0.08, parent=p)
        box((1.04, 1.04, 0.14), (0, 0, -2.38), "#FFFFFF", 0.03, parent=p)
        box((1.02, 1.02, 0.62), (0, 0, -2.75), SKIN, 0.09, parent=p)
        D["pov_arm"][sd] = p


# =============================================================================== per-frame state
def reset(S, t):
    for i, c in enumerate(D["cast"]):
        c.at(1000 + i * 30, 1000, 0); c.pose(); c.face(D["defface"].get(c.name, "neutral")); show(c.root, True)
    D["held"].rotation_mode = 'XYZ'
    for k in ("sweatband", "jayglow", "clipboard", "flag", "card", "trophy", "held", "gb"):
        show(D[k], False)
    for o in D["flour"]: show(o, False)
    show(D["jayglow"], True)
    D["flag"].rotation_euler = (0, 0, 0); D["flagcloth"].rotation_euler = (0, 0, 0)
    for p in D["pov_arm"].values(): show(p, False)
    confetti_at(D["puff"], (0, 0, -50), 0)
    for h in D["hats"]: h.location = (0, 0, -50)
    D["wind"].at(t, 0)
    show(D["strand_near"], True)
    # kitchen defaults
    D["door"].rotation_euler = (0, 0, 0)
    D["poster"].rotation_euler = (0, 0, 0)
    for root, lp in D["plants"]: lp.rotation_euler = (0, 0, 0)
    tt = D["tt"]; tt.fold(); tt.wrap(0); tt.at(TT_K[0], TT_K[1], ITOP, 0, 1.0); show(tt.root, True); tt.wrap(0)
    for k, o in enumerate(D["tower"]): show(o, k < 3)
    D["clock"].set(21.0 + t * 0.01)
    # street defaults
    g = D["gtt"]; show(g.root, False)
    D["rain_b"].at(t, 1.6); D["rain_c"].at(t, 1.6)
    m1, m2 = D["dfm"]
    k = int(t * 4) % 2
    set_mat_col(m1, "#FF3FA4" if k else "#FFD34A", 1.8); set_mat_col(m2, "#3FD8FF" if k else "#7B2FF7", 1.8)
    for sp, cones in D["speakers"]:
        for c in cones: c.scale = (1 + 0.08 * abs(math.sin(t * 6.28)), 1 + 0.08 * abs(math.sin(t * 6.28)), 1)
    # stage defaults
    for p in D["tables"].values(): p.rotation_euler = (0, 0, 0); show(p, True)
    D["tables"]["toby"].location = (SX - 6, 6.4, STZ)
    for o, rest in D["discs"]: o.location = rest; o.rotation_euler = (0, 0, 0); show(o, True)
    D["banner"].rotation_euler = (0, 0, 0)


def mood(S):
    key = D["mood"]
    grp = key.split("_")[0]
    scale = {"A": {"A": 1.0, "B": 0.55}, "B": {"B": 1.0}, "C": {"C": 1.0}}[grp]
    if key == "A_dawn": scale = {"A": 0.6, "B": 0.0}
    if key == "A_noon": scale = {"A": 1.15, "B": 0.0}
    if key == "A_morning": scale = {"A": 1.0, "B": 0.0}
    if key == "B_mid": scale = {"B": 0.8}
    if key == "B_win": scale = {"A": 0.8, "B": 1.0, "W": 1.0}
    if key == "B_midK": scale = {"A": 0.75, "B": 0.8, "W": 1.0}
    for k, lst in D["lights"].items():
        for (l, e) in lst:
            l.data.energy = e * scale.get(k, 0.0)
    sun = D["sun"]
    e, c, bgc, bgs = {"A_night": (0.5, "#9DB4FF", "#1E2A66", 0.35), "A_dawn": (1.6, "#FF9F7A", "#E8A0A8", 0.45),
                      "A_noon": (3.2, "#FFF4E2", "#9CCBF2", 0.7), "A_morning": (2.2, "#FFE6B0", "#BFD8F2", 0.6),
                      "B_night": (0.5, "#9DB4FF", "#1E2A66", 0.35), "B_win": (0.5, "#9DB4FF", "#1E2A66", 0.35), "B_mid": (0.35, "#8CA0FF", "#141C4A", 0.3), "B_midK": (0.35, "#8CA0FF", "#141C4A", 0.3),
                      "C_eve": (0.6, "#FFB089", "#3B2E7A", 0.35)}[key]
    sun.data.energy = e; sun.data.color = srgb(c)
    sun.rotation_euler = tuple(math.radians(a) for a in ((50, 10, 25) if key != "A_dawn" else (75, 0, -60)))
    D["bg"].inputs[0].default_value = (*srgb(bgc), 1); D["bg"].inputs[1].default_value = bgs
    sm = D["skymats"]
    top, low, ms = {"A_night": ("#1E2A66", "#5B3F8F", 1.0), "B_night": ("#1E2A66", "#5B3F8F", 1.0), "B_win": ("#1E2A66", "#5B3F8F", 1.0), "B_mid": ("#121A4A", "#33286A", 1.0), "B_midK": ("#121A4A", "#33286A", 1.0),
                    "A_dawn": ("#6F7FD0", "#FF9A70", 1.4), "A_noon": ("#7DC0F5", "#CFE9FF", 1.4), "A_morning": ("#A8D4F5", "#FFE7B0", 1.4),
                    "C_eve": ("#1E2A66", "#5B3F8F", 1.0)}[key]
    set_mat_col(sm["B_top"], top, ms); set_mat_col(sm["B_low"], low, ms)
    day = key in ("A_dawn", "A_noon", "A_morning")
    D["moon"].hide_render = day
    D["rain_b"].root.hide_render = day
    for o in D["rain_b"].root.children: o.hide_render = day


# =============================================================================== layouts
CROWD_WIN = [(-11.0, 13.8, 10), (-8.6, 19.5, -15), (-2.2, 14.6, 5), (0.2, 21.5, 20), (2.6, 13.2, -10), (-5.0, 23.0, 0),
             (-14.0, 22.0, 15), (5.5, 20.0, -20)]


def crowd_street(t, flip=False, amt=0.55, skip=(), faces=None):
    for i, c in enumerate(D["crowd"]):
        if i in skip: continue
        x, y, yaw = CROWD_WIN[i]
        c.at(x, y, yaw + (180 if flip else 0))
        dance(c, t * (0.9 + 0.05 * i) + i * 0.37, style=(i + int(t * 0.5)) % 3, amt=amt, faces=faces or ("happy", "grin"))


def dancer_at(t, x, y, yaw=0, lean=0.0, z=0.0, speed=1.0):
    dj = D["dj"]; dj.at(x, y, yaw, z); dj.dance(t, speed=speed)
    if lean: dj.c.hip.rotation_euler.x += math.radians(lean)


def toby_counter(t, mode="stand", face="neutral", amt=0.4, f=6.0, head=(0, 6, 0)):
    """Toby behind the island. mode: stand | fold (hands busy) | blur (super fast) | hold (tortilla up) | arms (crossed) | sleep"""
    c = D["toby"]; c.at(TOBY_K[0], TOBY_K[1], 0)
    if mode == "stand":
        c.idle(t, 1, amt, armL=(52, 6), armR=(52, 6), head=head)
    elif mode in ("fold", "blur", "sleep"):
        a = 14 if mode != "blur" else 26
        s1 = math.sin(t * f * 6.283); s2 = math.sin(t * f * 6.283 + 1.9)
        c.idle(t, 1, amt * 0.5, armL=(54 + a * s1, 8 + 8 * s2), armR=(54 + a * s2, 8 - 8 * s1), head=head,
               bob=0.03 * abs(s1), twist=3 * s1)
    elif mode == "arms":
        c.idle(t, 1, amt * 0.4, armL=(78, -46), armR=(70, -46), head=head)
    c.face(face)
    return c


def kitchen(S, t, mood_key="A_night", crowd=True, dancer=(-5.6, 12.4, 12), sweat=False, flour=False):
    setmood(mood_key)
    if crowd and mood_key == "A_night": crowd_street(t)
    if dancer: dancer_at(t, *dancer)
    show(D["sweatband"], sweat)
    for o in D["flour"]: show(o, flour)
    D["rain_b"].at(t, 1.6, (-3, 17, 0))


def held_at(c, side="R", along=2.9, off=(0, -0.45, 0.25), rot=(math.pi / 2, 0, 0)):
    """Toby's single tortilla held up, facing the camera side (-y)."""
    h = D["held"]; show(h, True)
    h.location = c.hand(side, along) + Vector(off); h.rotation_euler = rot


def trophy_at(loc, yaw=0.0, s=1.0):
    tr = D["trophy"]; show(tr, True); tr.location = loc; tr.rotation_euler = (0, 0, math.radians(yaw)); tr.scale = (s, s, s)


def jay_door(S, t, face="grin", lean=12, trophy=False, point=False, panic=False):
    """Jay leaning in through the back door (door swung outward)."""
    D["door"].rotation_euler = (0, 0, math.radians(-105))
    j = D["jay"]; j.at(6.3, 9.0, -14)
    if point:
        j.idle(t, 3, 1.2 if panic else 0.6, armR=(95, 70), armL=(40 + 30 * math.sin(t * 10), 10), head=(-15 + 10 * math.sin(t * 7), -4, 0),
               lean=lean, bob=0.08 * abs(math.sin(t * 9)) if panic else 0.0)
    elif trophy:
        j.idle(t, 3, 0.6, armL=(80, 8), armR=(20, 4), head=(0, -4, 0), lean=lean)
        trophy_at(j.hand("L", 2.3) + Vector((0, -0.4, -1.0)), 10, 0.75)
    else:
        j.idle(t, 3, 0.6, armR=(115 + 10 * math.sin(t * 5), 20), armL=(20, 4), head=(0, -4, 6 * math.sin(t * 3)), lean=lean)
    j.face(face)


# =============================================================================== POV folding
def pov_place(S, side, end):
    """World-space POV arm from the camera's shoulder to `end` (hand centre)."""
    M = S.camera.matrix_basis
    sh = M @ Vector(((-2.9 if side == "L" else 2.9), -2.9, -0.5))
    end = Vector(end)
    d = (end - sh).normalized()
    a = D["pov_arm"][side]; show(a, True)
    a.rotation_quaternion = d.to_track_quat('-Z', 'Y')
    a.location = end - d * 2.75


def fold_state(tt, t, times, dur=0.13):
    """Fold the tortilla one move per time in `times` (b, l, r, t, wrap). Returns (step, local u)."""
    order = ("b", "l", "r", "t")
    st = {}
    k = -1
    for i, ts in enumerate(times):
        if t >= ts - 0.04: k = i
    for i, f in enumerate(order):
        st[f] = eout((t - times[i] + 0.04) / dur) if i < len(times) and t >= times[i] - 0.04 else 0.0
    tt.fold(**st)
    wu = (t - times[4] + 0.02) if len(times) > 4 and t >= times[4] - 0.02 else 0.0
    tt.wrap(wu)
    u = (t - times[k]) if k >= 0 else -1
    return k, u


def pov_hands_fold(S, t, tt, k, u):
    """Hands follow the flap being folded (k = 0..4)."""
    up = Vector((0, 0, 0.42 * tt.root.scale[0]))
    c = Vector(tt.root.location)
    s = tt.root.scale[0] * tt.r
    if k <= 0:
        b = tt.flap_tip("b", 0.7)
        L = b + Vector((-0.55 * s, 0, 0)) + up; R = b + Vector((0.55 * s, 0, 0)) + up
        if k < 0: L, R = c + Vector((-1.1 * s, -0.6 * s, 0)) + up, c + Vector((1.1 * s, -0.6 * s, 0)) + up
    elif k == 1:
        L = tt.flap_tip("l", 0.8) + up; R = c + Vector((0.95 * s, -0.35 * s, 0)) + up
    elif k == 2:
        L = c + Vector((-0.4 * s, -0.4 * s, 0)) + up * 1.4; R = tt.flap_tip("r", 0.8) + up
    elif k == 3:
        tp = tt.flap_tip("t", 0.8)
        L = tp + Vector((-0.45 * s, 0, 0)) + up; R = tp + Vector((0.45 * s, 0, 0)) + up
    else:
        e = eout(u / 0.15)
        L = c + Vector((-(0.9 + 0.5 * e) * s, -0.5 * s, 0.3 * e * s)) + up; R = c + Vector(((0.9 + 0.5 * e) * s, -0.5 * s, 0.3 * e * s)) + up
    pov_place(S, "L", L); pov_place(S, "R", R)


def pov_kitchen(S, t, times, k_cut, fast=False):
    kitchen(S, t, "A_night", dancer=(-4.6, 12.0, 0), sweat=fast)
    show(D["toby"].root, False)
    var = [((0, 0, 0), -4, 19), ((0.5, 0.2, 0.15), 5, 20), ((-0.4, -0.1, 0.25), -6, 19), ((0.3, 0.3, 0.0), 6, 21), ((-0.2, 0.1, 0.3), -3, 18)]
    off, rl, ln = var[k_cut % 5]
    pos = Vector((TT_K[0] + 0.2, TT_K[1] - 2.7, ITOP + 3.0)) + Vector(off)
    tgt = Vector((TT_K[0] + off[0] * 0.4, TT_K[1] + 1.1, ITOP))
    S.cam(pos, tgt, ln, roll=rl, shake=0.06 if fast else 0.04, t=t)
    tt = D["tt"]
    if not fast:
        k, u = fold_state(tt, t, times)
        for kk, o in enumerate(D["tower"]): show(o, kk < 3)
    else:
        # one full burrito per HUSS: all 4 flaps in 0.16 s, then pop it onto the growing tower
        i = max(0, sum(1 for ts in times if t >= ts - 0.03) - 1)
        t0 = times[i] - 0.03
        loc = [t0 + 0.035 * j for j in range(5)]
        k, u = fold_state(tt, t, loc, dur=0.05)
        for kk, o in enumerate(D["tower"]): show(o, kk < 3 + i)
        D["wind"].at(t, 0.5, 1)
    pov_hands_fold(S, t, tt, k, u)
    if k >= 0 and u >= 0:
        confetti_at(D["puff"], tt.root.location + Vector((0, 0, 0.3)), clamp(u / 0.3, 0.001, 0.999), gravity=2.0)


# =============================================================================== stage helpers
def stage(S, t, folding=True, blur=False, jay_face="grin", toby_face="determined", crowd=True, judge=True, crowd_face=None,
          crowd_lean=0.0, dancer=True, wind=0.0, dancer_pos=None, jay_cheer=True):
    """Contest stage. v2: two contestants (Toby left, townie folder centre); Jay cheers in the FRONT ROW of the crowd."""
    setmood("C_eve")
    D["rain_c"].at(t, 1.6, (SX, -2, 0))
    tz = STZ
    tb, jy, fo = D["toby"], D["jay"], D["folder"]
    tb.at(SX - 6, 8.4, 0, tz); fo.at(SX, 8.4, 0, tz)
    show(D["sweatband"], True)
    for i, c in enumerate((tb, fo)):
        f = (16 if blur and c is tb else 5) + i
        a = (26 if blur and c is tb else 12) if folding else 0
        s1 = math.sin(t * f * 6.283 + i); s2 = math.sin(t * f * 6.283 + 1.9 + i)
        c.idle(t, i + 1, 0.4, armL=(55 + a * s1, 8 + 6 * s2), armR=(55 + a * s2, 8 - 6 * s1), head=(0, 10, 0), bob=0.03 * abs(s1))
    tb.face(toby_face); fo.face("determined")
    if crowd:
        for i, c in enumerate(D["crowd"]):
            x = SX - 10.5 + (i % 4) * 7 + (1.6 if i >= 4 else 0)
            y = -3.0 - (i // 4) * 3.4
            c.at(x, y, 180 + (i * 37 % 30 - 15))
            if crowd_face:
                c.idle(t, i, 1.0, armL=(150, 30), armR=(150, 30), head=(0, -12, 0), lean=-crowd_lean)
                c.face(crowd_face)
            else:
                c.idle(t, i, 0.8, armL=(30 + 40 * abs(math.sin(t * 4 + i)), 10), armR=(30 + 40 * abs(math.sin(t * 4 + i + 1)), 10), head=(0, -8, 0))
        # Jay: front row centre, facing the stage
        jy.at(SX + 0.2, -2.4, 180 + 8)
        if crowd_face:
            jy.idle(t, 3, 1.0, armL=(150, 30), armR=(150, 30), head=(0, -12, 0), lean=-crowd_lean); jy.face(crowd_face)
        elif jay_cheer:
            s1 = math.sin(t * 9)
            jy.idle(t, 3, 0.8, armL=(150 + 20 * s1, 25), armR=(150 - 20 * s1, 25), head=(0, -14, 0), bob=0.12 * abs(s1)); jy.face(jay_face)
        else:
            jy.idle(t, 3, 0.6, armL=(20, 6), armR=(20, 6), head=(0, -8, 0)); jy.face(jay_face)
    if dancer:
        dancer_at(t, *(dancer_pos or (SX + 3.0, 10.3, -8)), z=STZ if dancer_pos is None else 0.0, lean=-crowd_lean * 0.5)
    if judge:
        jd = D["judge"]; jd.at(JX, JY, -12, tz + 0.0)
        jd.face("determined")
        show(D["flag"], True)
    if wind > 0:
        D["banner"].rotation_euler = (math.radians(-35 * wind + 8 * math.sin(t * 23)), 0, math.radians(6 * math.sin(t * 17)))
    trophy_at((SX + 3.5, 2.3, STZ + 2.8), 0, 0.9)


def judge_flag(t, t_ready, t_set, t_fold):
    jd = D["judge"]
    if t < t_set: up = 95 + 25 * eout((t - t_ready) / 0.15)
    elif t < t_fold: up = 150 + 20 * eout((t - t_set) / 0.12)
    else: up = 170 - 140 * eout((t - t_fold) / 0.12)
    jd.idle(t, 5, 0.3, armR=(up, 10), armL=(40, 6), head=(0, -4 if t < t_fold else 2, 0))
    show(D["clipboard"], True)
    D["clipboard"].location = jd.hand("L", 2.1) + Vector((0, -0.5, 0)); D["clipboard"].rotation_euler = (0.3, 0, 0)


def frisbees(t, t0, speed=1.0):
    rs = random.Random(11)
    for i, (o, rest) in enumerate(D["discs"]):
        ts = t0 + 0.07 * i
        v = Vector((rs.uniform(2.5, 5.5), rs.uniform(-7, -4), rs.uniform(2.5, 4.5))) * speed
        if t < ts:
            o.location = rest + Vector((0, 0, 0.05 * math.sin(t * 40 + i)))
            continue
        u = t - ts
        o.location = rest + v * u + Vector((0, 0, -1.0 * u * u))
        o.rotation_euler = (math.radians(20 + 15 * math.sin(i)), math.radians(-25), u * 22 + i)


# =============================================================================== street helpers
def street(S, t, key="B_night"):
    setmood(key)
    D["rain_b"].at(t, 1.6, (8, 22, 0))


def crowd_dancefloor(t, skip=(), amt=0.6):
    spots = [(DF[0] - 5.5, DF[1] - 1.5, 30), (DF[0] - 2.5, DF[1] + 2.5, -10), (DF[0] + 3.5, DF[1] + 3.0, 10), (DF[0] + 5.5, DF[1] - 1.0, -30),
             (DF[0] - 8.0, DF[1] + 4.5, 20), (DF[0] + 8.5, DF[1] + 4.0, -15), (DF[0] - 3.0, DF[1] + 6.5, 0), (DF[0] + 1.5, DF[1] + 7.0, 5)]
    for i, c in enumerate(D["crowd"]):
        if i in skip: continue
        x, y, yaw = spots[i]
        c.at(x, y, yaw)
        dance(c, t * (0.9 + 0.05 * i) + i * 0.37, style=(i + int(t * 0.5)) % 3, amt=amt)


def ring_pos(i):
    angs = (200, 165, 135, 105, 75, 45, 15, -20)
    a = math.radians(angs[i]); rx, ry = 11.8 + (i % 2) * 0.8, 10.6 + (i % 2) * 0.6
    x, y = GT[0] + math.cos(a) * rx, GT[1] + math.sin(a) * ry
    return x, y, math.degrees(math.atan2(GT[0] - x, -(GT[1] - y)))


def crowd_ring(t, mode="look", lean=0.0, skip=()):
    """Crowd around the giant tortilla, facing it. mode: look | shocked (lean back, arms up) | cheer"""
    for i, c in enumerate(D["crowd"]):
        if i in skip: continue
        x, y, yaw = ring_pos(i)
        c.at(x, y, yaw)
        if mode == "look":
            c.idle(t, i, 0.7, armL=(20, 6), armR=(20, 6), head=(0, 12, 0)); c.face(("worried", "shocked", "sad")[i % 3])
        elif mode == "shocked":
            c.idle(t, i, 1.2, armL=(120, 40), armR=(120, 40), head=(0, -6, 0), lean=-lean); c.face("shocked")
        elif mode == "cheer":
            dance(c, t + i * 0.3, style=0, amt=0.9); c.face(("grin", "happy")[i % 2])


# =============================================================================== shots
def make_shots(S):
    W = S.wt
    sp = S.span
    shots = []

    def shot(t0, fn): shots.append((t0, fn))

    def w(word, n=1, beat=None): return W(word, n, beat)

    def words(beat): return [x["s"] for x in next(sc for sc in S.scenes if sc["beat"] == beat)["words"]]

    # ---------------- HOOK (kitchen at night, party through the window)
    def hook_wide(S, t, tau):
        kitchen(S, t, dancer=(-7.6, 11.4, 15))
        toby_counter(t, "stand", "neutral", 0.3)
        u = clamp((tau + 1.15) / (1.39 + 1.15))
        p = Vector((0.6, -5.2, 5.9)).lerp(Vector((0.1, -3.6, 5.8)), u)
        S.cam(p, (-3.5, 6.0, 2.7), 28, shake=0.02, t=tau + 40)
    shot(0.0, lambda S, t: hook_wide(S, t, t))

    def present(S, t, tr, c):
        """Toby lifts one flat tortilla with both hands to chest height, facing the camera."""
        r = eout((t - tr) / 0.25)
        c.idle(t, 1, 0.12, armL=(lerp(52, 60, r), lerp(6, -28, r)), armR=(lerp(52, 60, r), lerp(6, -28, r)), head=(0, lerp(8, 2, r), 0))
        mid = (c.hand("L", 2.25) + c.hand("R", 2.25)) / 2
        h = D["held"]; show(h, True)
        fd = c.face_dir(); fd.z = 0; fd.normalize()
        h.location = mid + fd * 0.35 + Vector((0, 0, 0.3 * r))
        ax = Vector((0, 0, 1)).lerp(fd, r).normalized()
        h.rotation_mode = 'QUATERNION'; h.rotation_quaternion = ax.to_track_quat('Z', 'Y')
        return r

    def h2(S, t, t0=None, t1=None):
        t0 = t0 if t0 is not None else w("I"); t1 = t1 if t1 is not None else sp("hook")[1]
        tr = t0 + 0.12
        kitchen(S, t, dancer=(-7.6, 11.4, 15))
        c = toby_counter(t, "stand", "neutral", 0.2)
        present(S, t, tr, c)
        c.face("neutral")
        hp = c.head_pos()
        cam(S, t, t0, t1, hp + Vector((0.5, -7.6, -0.2)), hp + Vector((0.45, -6.6, -0.3)), hp + Vector((0.1, 0, -1.35)), lens=40, shake=0.02)
    shot(w("I"), h2)

    # ---------------- REFRAIN 1 (POV: one fold per HUSS)
    r1 = words("refrain1")
    for k, c0 in enumerate([sp("refrain1")[0]] + r1[1:]):
        shot(c0, lambda S, t, k=k: pov_kitchen(S, t, r1, k))

    # ---------------- GOAL "Saturday is the burrito contest." (Toby glances at the fridge -> poster push-in, holds on the trophy)
    pp = Vector((-13.6, 4.45, 6.4))

    def g1(S, t):
        kitchen(S, t, dancer=(-8.0, 13.4, 30))
        toby_counter(t, "fold", "determined", f=3.0, head=(-30, 8, 0))
        cam(S, t, sp("goal")[0], w("burrito", 1, "goal"), pp + Vector((7.4, -10.0, 1.2)), pp + Vector((5.6, -8.5, 0.6)),
            pp + Vector((3.6, 0, -0.4)), pp + Vector((2.2, 0, -0.2)), lens=26, lens1=30, shake=0.015)
    shot(sp("goal")[0], g1)

    def g2(S, t):
        kitchen(S, t, dancer=(-7.6, 12.0, 15))
        toby_counter(t, "fold", "determined", f=3.0, head=(-30, 8, 0))
        tp = pp + Vector((0, -0.1, -2.5))
        cam(S, t, w("burrito", 1, "goal") - 0.05, sp("goal")[1], tp + Vector((1.5, -6.6, 1.9)), tp + Vector((0.8, -5.4, 1.7)),
            pp + Vector((0.4, 0, -1.2)), pp + Vector((0.1, 0, -1.45)), lens=34, lens1=37, shake=0.012)
    shot(w("burrito", 1, "goal") - 0.05, g2)

    # ---------------- TRAIN: locked-off, three lights (dawn / noon / asleep at night), one state per sentence
    def tr(S, t):
        tn, ts = w("at", 2, "train"), w("in", 1, "train")
        key = "A_dawn" if t < tn - 0.05 else "A_noon" if t < ts - 0.05 else "A_night"
        kitchen(S, t, key, crowd=(key == "A_night"), dancer=(-5.0, 12.0, 10), sweat=True, flour=True)
        D["clock"].set({"A_dawn": 6.0, "A_noon": 12.0, "A_night": 3.0}[key])
        if key == "A_night":
            toby_counter(t, "fold", "sleepy", f=2.4, head=(0, 8, 28))
        else:
            toby_counter(t, "fold", "determined", f=4.0, head=(0, 14, 0))
        for kk, o in enumerate(D["tower"]): show(o, kk < (3 if key == "A_dawn" else 5))
        cam(S, t, sp("train")[0], sp("train")[1], (2.2, -6.8, 6.6), (1.9, -6.0, 6.5), (-3.4, 6.0, 4.6), lens=30, shake=0.01)
    shot(sp("train")[0], tr)

    # ---------------- REFRAIN 2 (POV, a burrito per HUSS, tower grows)
    r2 = words("refrain2")
    for k, c0 in enumerate([sp("refrain2")[0]] + r2[1:]):
        shot(c0, lambda S, t, k=k: pov_kitchen(S, t, r2, k + 1, fast=True))

    # ---------------- JAY1 "Jay asks. Party tonight? Not until I win."
    def j1(S, t):
        kitchen(S, t, dancer=(8.9, 14.2, -15), sweat=True, flour=True)
        for o in D["tower"]: show(o, False)
        jay_door(S, t, "grin")
        toby_counter(t, "fold", "neutral", f=3.0, head=(0, 10, 0))
        cam(S, t, sp("jay1")[0], w("not", 1, "jay1"), (3.4, -1.2, 6.0), (3.9, 0.2, 5.9), (6.2, 9.0, 4.8), lens=28, shake=0.02)
    shot(sp("jay1")[0], j1)

    def j2(S, t):
        kitchen(S, t, dancer=(-6.4, 11.6, 15), sweat=True, flour=True)
        jay_door(S, t, "grin")
        tn, tw = w("not", 1, "jay1"), w("win", 1, "jay1")
        shake_h = 14 * math.sin((t - tn) * 18) * (1 - clamp((t - tn) / 0.35))
        look = -34 * ramp(t, tw - 0.05, tw + 0.15)                  # eyes/head flick to the fridge poster on "win"
        c = toby_counter(t, "fold", "neutral", f=3.0, head=(shake_h, 12, 0))
        for kk, o in enumerate(D["tower"]): show(o, True)
        cam_face(S, t, c, 6.0, 40, tn, sp("jay1")[1], push=0.6, up=0.4, dz=-0.55, side=0.6)
        toby_counter(t, "fold", "determined" if t >= tw - 0.05 else "neutral", f=3.0, head=(shake_h + look, 12, 0))
    shot(w("not", 1, "jay1") - 0.03, j2)

    # ---------------- THREE "Faster. Faster. So fast it makes wind." (3 -> 7 -> 14 Hz, then the gust)
    def th_f(t):
        return 3.0 if t < w("faster", 2, "three") else 7.0 if t < w("so", 1, "three") else 14.0

    def th(S, t):
        kitchen(S, t, dancer=(-7.2, 12.0, 15), sweat=True, flour=True)
        f = th_f(t)
        c = toby_counter(t, "fold", "determined", f=f, head=(0, 12, 0))
        for kk, o in enumerate(D["tower"]): show(o, True)
        hp = c.head_pos()
        cam(S, t, sp("three")[0], w("faster", 2, "three"), hp + Vector((-4.6, -6.4, 0.6)), hp + Vector((-3.8, -5.4, 0.4)), hp + Vector((0.6, 0.6, -1.5)),
            lens=32, lens1=34, shake=0.02)
    shot(sp("three")[0], th)

    def th2(S, t):
        kitchen(S, t, dancer=(-3.7, 11.2, -20), sweat=True, flour=True)
        f = th_f(t)
        c = toby_counter(t, "blur" if t >= w("so", 1, "three") else "fold", "determined", f=f, head=(0, 14, 0))
        for kk, o in enumerate(D["tower"]): show(o, True)
        if t >= w("so", 1, "three"): D["wind"].at(t, 0.6 * ramp(t, w("so", 1, "three"), w("wind", 1, "three")), 1)
        hp = c.head_pos()
        cam(S, t, w("faster", 2, "three") - 0.03, w("wind", 1, "three"), hp + Vector((3.6, -6.6, 0.2)), hp + Vector((2.8, -5.4, 0.0)),
            hp + Vector((-0.4, 0.4, -2.3)), lens=32, lens1=35, shake=0.02 + 0.04 * (t > w("so", 1, "three")), roll=3)
    shot(w("faster", 2, "three") - 0.03, th2)

    # wide on "wind": gust, flour cloud, poster flaps, the plants bend AWAY from Toby, Dancer + crowd outside lean back
    def wd(S, t):
        tw = w("wind", 1, "three")
        kitchen(S, t, dancer=(-5.6, 12.4, 15), sweat=True, flour=True)
        g = eout((t - tw) / 0.2)
        toby_counter(t, "blur", "neutral", f=12.0, head=(0, 6, 0))
        for kk, o in enumerate(D["tower"]): show(o, True)
        D["dj"].c.hip.rotation_euler.x += math.radians(-16 * g)
        for i, (root, lp) in enumerate(D["plants"]):
            sd = 1 if root.location.x > TOBY_K[0] else -1
            lp.rotation_euler = (math.radians(-20 * g), math.radians(sd * (58 * g + 6 * math.sin(t * 13 + i))), 0)
        D["poster"].rotation_euler = (math.radians(-55 * g + 12 * math.sin(t * 21)), 0, 0)
        for c in D["crowd"]:
            c.hip.rotation_euler.x += math.radians(-10 * g)
        D["wind"].at(t, 0.9 * g, 1)
        u = (t - tw) / 0.8
        if 0 < u < 1: confetti_at(D["puff"], (TT_K[0], TT_K[1] + 1.0, ITOP + 0.6), u, gravity=-1.0, down=(0, 1, 0))
        cam(S, t, tw, sp("three")[1], (-3.4, -4.8, 6.4), (-3.5, -4.0, 6.3), (-3.6, 6.0, 5.2), lens=24, shake=0.05)
    shot(w("wind", 1, "three") - 0.04, wd)

    # ---------------- CONTEST "Saturday. Ready. Set. Fold." (Jay cheers in the front row)
    tR, tS, tF = w("ready"), w("set"), w("fold", 1, "contest")

    def c1(S, t):
        stage(S, t, folding=False)
        judge_flag(t, tR, tS, tF)
        cam(S, t, sp("contest")[0], tR, (SX - 1.0, -10.6, 11.4), (SX - 0.8, -9.2, 10.8), (SX - 0.4, 6.0, 4.4), lens=21, shake=0.02)
    shot(sp("contest")[0], c1)

    def c2(S, t):
        stage(S, t, folding=False)
        judge_flag(t, tR, tS, tF)
        jd = D["judge"]
        cam_face(S, t, jd, 10.5, 30, tR, tF, push=1.0, up=0.6, dz=1.4, side=-2.4, shake=0.02)
    shot(tR - 0.05, c2)

    def c3(S, t):
        # reverse from the stage on "Fold": flag drops in the foreground, Jay cheering front row, Dancer at the crowd's edge
        stage(S, t, folding=True, dancer_pos=(SX + 3.0, -5.4, 195))
        judge_flag(t, tR, tS, tF)
        cam(S, t, tF - 0.05, sp("contest")[1], (SX - 1.4, 5.0, 6.2), (SX - 1.0, 4.4, 6.0), (SX + 1.2, -6.0, 3.4), lens=24, shake=0.03, roll=-3)
    shot(tF - 0.05, c3)

    # ---------------- REFRAIN 3: full speed on stage, the wind grows (5 cuts)
    r3 = words("refrain3")
    cuts3 = [sp("refrain3")[0]] + r3[1:]

    def rf3(S, t, k):
        g = 0.5 + 0.12 * k
        stage(S, t, folding=True, blur=True, toby_face="determined", crowd_face="shocked" if k >= 2 else None, crowd_lean=10 * k, wind=g,
              dancer_pos=(SX + 2.4, -5.2, 190) if k == 2 else None)
        judge_flag(t, -5, -4, -3)
        jd = D["judge"]; jd.face("shocked" if k >= 3 else "determined")
        jd.idle(t, 5, 0.6, armR=(30, 10), armL=(70, 10), lean=-8 * k * 0.5, head=(0, -6, 0))
        D["wind"].at(t, g, 1)
        for i, (o, rest) in enumerate(D["discs"]):
            o.location = rest + Vector((0, 0, 0.12 * k * abs(math.sin(t * 30 + i))))
            o.rotation_euler = (math.radians(8 * k * math.sin(t * 25 + i)), 0, 0)
        tb = D["toby"]
        if k == 0:
            hp = tb.head_pos()
            cam(S, t, cuts3[0], cuts3[1], hp + Vector((-2.2, -5.6, -0.9)), hp + Vector((-1.9, -5.0, -0.9)), hp + Vector((0.2, 0, -0.9)), lens=36, shake=0.06, roll=-5)
        elif k == 1:
            hp = tb.head_pos()
            cam(S, t, cuts3[1], cuts3[2], hp + Vector((-3.4, -6.0, -0.4)), hp + Vector((-3.0, -5.2, -0.5)), hp + Vector((0.2, 0, -1.5)), lens=30, shake=0.08, roll=9)
        elif k == 2:
            for i, h in enumerate(D["hats"]):
                u = ((t - cuts3[2]) * 1.6 + i * 0.25) % 1.0
                h.location = (SX - 10 + i * 6 + 6 * u, -5.0 + 2 * u, 6.5 + 4 * u); h.rotation_euler = (u * 9 + i, u * 6, 0)
            cam(S, t, cuts3[2], cuts3[3], (SX + 1.6, 3.8, 6.6), (SX + 1.4, 3.4, 6.4), (SX - 0.5, -6.0, 3.8), lens=24, shake=0.07, roll=-6)
        elif k == 3:
            cam_face(S, t, jd, 6.6, 38, cuts3[3], cuts3[4], push=0.5, up=0.4, dz=-0.2, side=0.8, shake=0.07, roll=6)
        else:
            cam(S, t, cuts3[4], sp("refrain3")[1], (SX - 5.0, -6.0, 8.6), (SX - 4.6, -5.2, 8.4), (SX - 2.0, 6.0, 4.0), lens=22, shake=0.08, roll=-4)
    for k in range(5):
        shot(cuts3[k], lambda S, t, k=k: rf3(S, t, k))

    # ---------------- BLEW "My wind blew away the tortillas. The table. The judge."
    def b1(S, t):
        stage(S, t, folding=True, blur=True, toby_face="shocked", crowd_face="shocked", crowd_lean=25, wind=1.0)
        judge_flag(t, -5, -4, -3)
        jd = D["judge"]; jd.face("shocked"); jd.idle(t, 5, 0.8, armR=(40, 30), armL=(80, 10), lean=-14, head=(0, -6, 0))
        frisbees(t, w("tortillas", 1, "blew") - 0.12)
        D["wind"].at(t, 1.0, 1)
        cam(S, t, sp("blew")[0], w("the", 2, "blew") - 0.1, (SX - 9.6, -4.6, 7.6), (SX - 8.8, -3.6, 7.3), (SX - 5.2, 6.0, 4.6), lens=24, shake=0.07)
    shot(sp("blew")[0], b1)

    def b2(S, t):
        stage(S, t, folding=True, blur=True, toby_face="shocked", crowd=True, crowd_face="shocked", crowd_lean=25, wind=1.0)
        for o, rest in D["discs"]: show(o, False)
        tt0 = w("table", 1, "blew"); tj = w("judge", 1, "blew")
        tp = D["tables"]["toby"]
        if t >= tt0 - 0.05:
            u = t - (tt0 - 0.05)
            tp.location = Vector((SX - 6, 6.4, STZ)) + Vector((9 * u, -6 * u, 7 * u - 6 * u * u))
            tp.rotation_euler = (u * 4.0, u * 6.0, u * 2.0)
        jd = D["judge"]; show(D["flag"], True)
        if t < tj - 0.03:
            jd.idle(t, 5, 0.9, armR=(40, 30), armL=(80, 10), lean=-16, head=(0, -6, 0)); jd.face("shocked")
            show(D["clipboard"], True); D["clipboard"].location = jd.hand("L", 2.1) + Vector((0, -0.5, 0))
        else:
            u = t - (tj - 0.03)
            jd.at(JX + 7 * u, JY - 4 * u, -12 + 200 * u, STZ + 9 * u * u + 3 * u, tilt=(-40 * min(1, u * 3), 30 * min(1, u * 3)))
            jd.pose(armL=(160, 40), armR=(160, 40), legL=30 * math.sin(t * 30), legR=-30 * math.sin(t * 30), head=(0, -10, 0))
            jd.face("shocked")
            show(D["clipboard"], True); D["clipboard"].location = Vector((JX + 1.0, JY - 0.4, STZ + 5)) + Vector((10 * u, -3 * u, 10 * u))
            D["clipboard"].rotation_euler = (u * 12, u * 8, 0)
        D["wind"].at(t, 1.0, 1)
        tg0 = Vector((SX - 4.0, 5.0, 5.2)); tg1 = Vector((JX + 2.5, JY - 1.0, 9.5))
        tg = tg0.lerp(tg1, ease((t - tj) / 0.45))
        S.cam(Vector((SX - 4.0, -5.0, 7.6)) + Vector((0, 0.6, 0.4)) * ramp(t, sp("blew")[0], sp("blew")[1]), tg, 26, shake=0.07, t=t)
    shot(w("the", 2, "blew") - 0.1, b2)

    # ---------------- LOST "I lost." Toby alone where his table was, one tortilla in hand; judge spot empty, trophy still on its stand
    def l1(S, t):
        stage(S, t, folding=False, toby_face="sad", judge=False, crowd=False)
        for o, rest in D["discs"]: show(o, False)
        show(D["tables"]["toby"], False)
        show(D["folder"].root, False)
        tb = D["toby"]; tb.idle(t, 1, 0.3, armL=(5, 4), armR=(14, 4), head=(0, 22, 0)); tb.face("sad")
        held_at(tb, "R", along=2.15, off=(0, -0.35, -0.55), rot=(math.pi / 2, 0, math.radians(8)))
        p0, p1 = Vector((SX - 11.2, 0.0, 6.6)), Vector((SX - 10.4, 0.9, 6.3))
        cam(S, t, sp("lost")[0], sp("lost")[1], p0, p1, (SX - 4.2, 8.0, 4.4), (SX - 4.6, 8.0, 4.2), lens=24, lens1=26, shake=0.012)
    shot(sp("lost")[0], l1)

    # ---------------- GIANT "Midnight. The party made a giant tortilla. Only my wind could fold it."
    JG = (GT[0] + 8.6, GT[1] - 9.6)                  # the judge dances next to the Dancer at the edge of the party (plants the twist)

    def judge_party(t, x, y, yaw):
        jd = D["judge"]; jd.at(x, y, yaw); dance(jd, t - 0.08, faces=("happy", "grin"))

    def gt1(S, t):
        street(S, t, "B_mid")
        g = D["gtt"]; show(g.root, True); g.fold(); g.wrap(0); g.burrito.hide_render = True
        crowd_ring(t, "look")
        dancer_at(t, GT[0] + 2.6, GT[1] + 10.6, 190)
        judge_party(t, GT[0] + 5.0, GT[1] + 10.9, 170)
        cam(S, t, sp("giant")[0], w("giant", 1, "giant") - 0.05, (GT[0] - 2, 9.4, 25), (GT[0] - 1, 9.6, 18), (GT[0], GT[1] + 1, 0), (GT[0], GT[1] + 2, 1.5),
            lens=24, shake=0.015)
    shot(sp("giant")[0], gt1)

    def gt2(S, t):
        street(S, t, "B_mid")
        g = D["gtt"]; show(g.root, True); g.wrap(0); g.burrito.hide_render = True
        tf = w("tortilla", 1, "giant") + 0.45
        g.fold(b=0.2 + 0.06 * (math.sin(t * 9) * 0.5 + 0.5) if t < tf else 0.03)
        crowd_ring(t, "look", skip=(1, 2, 3, 4))
        dancer_at(t, GT[0] - 2.8, 10.0, 185)
        judge_party(t, GT[0] + 2.8, 9.9, 175)
        for j, i in enumerate((1, 2, 3, 4)):        # 4 townies pull the near edge (facing the camera), then fall back
            c = D["crowd"][i]
            x = GT[0] - 4.2 + j * 2.8; y = GT[1] - 9.4 + 0.25 * abs(x - GT[0])
            if t < tf:
                c.at(x, y, 180 + (j - 1.5) * 10)
                c.idle(t, i, 0.6, armL=(62, 4), armR=(62, 4), lean=-20 - 6 * math.sin(t * 14 + j), head=(0, -4, 0)); c.face("angry")
            else:
                u = eout((t - tf) / 0.35)
                c.at(x, y - 1.6 * u, 180 + (j - 1.5) * 10, z=0.4 * u, tilt=(-75 * u, 0))
                c.pose(armL=(130, 30), armR=(130, 30), legL=40 * u, legR=20 * u, head=(0, -10, 0)); c.face("shocked")
        cam(S, t, w("giant", 1, "giant") - 0.05, w("only") - 0.05, (GT[0] + 1.2, GT[1] - 1.0, 8.4), (GT[0] + 1.0, GT[1] - 2.0, 8.0), (GT[0], GT[1] - 10.6, 2.0), lens=24, shake=0.02)
    shot(w("giant", 1, "giant") - 0.05, gt2)

    TW = (-2.4, 6.9)                                  # Toby at the kitchen window, looking out at the street

    def gt3(S, t):
        """On 'Only my wind': outside looking in, Toby at the lit kitchen window, realising."""
        street(S, t, "B_midK")
        g = D["gtt"]; show(g.root, True); g.fold(); g.wrap(0); g.burrito.hide_render = True
        crowd_ring(t, "look")
        dancer_at(t, 0.6, 4.4, 170)                     # gag: the Dancer is grooving in the lit kitchen behind Toby
        judge_party(t, *JG, 160)
        tb = D["toby"]; show(D["sweatband"], True)
        for o in D["flour"]: show(o, True)
        tb.at(TW[0], TW[1], 160)
        tw = w("wind", 1, "giant")
        r = ramp(t, tw - 0.1, tw + 0.25)
        tb.idle(t, 1, 0.3, armL=(lerp(10, 40, r), 6), armR=(lerp(10, 40, r), 6), head=(0, lerp(14, -4, r), 0))
        tb.face("neutral" if t < w("only") + 0.1 else "shocked" if t < w("fold", 1, "giant") else "determined")
        hp = tb.head_pos()
        cam(S, t, w("only") - 0.05, sp("giant")[1], hp + Vector((4.2, 10.6, 1.4)), hp + Vector((3.6, 9.2, 1.2)), hp + Vector((1.0, 0, -1.0)),
            lens=30, lens1=32, shake=0.015)
    shot(w("only") - 0.05, gt3)

    # ---------------- YES "Jay ran in. Party tonight? Yes."
    def y1(S, t):
        kitchen(S, t, dancer=(8.9, 14.2, -15), sweat=True, flour=True)
        g = D["gtt"]; show(g.root, True); g.fold(); g.wrap(0); g.burrito.hide_render = True
        for o in D["tower"]: show(o, False)
        jay_door(S, t, "shocked", point=True, panic=True, lean=18)
        toby_counter(t, "stand", "neutral", 0.3, head=(30, 2, 0))
        bang = w("ran")
        D["door"].rotation_euler = (0, 0, math.radians(-105 * eout((t - bang + 0.1) / 0.18)))
        cam(S, t, sp("yes")[0], w("yes") - 0.3, (3.4, -1.2, 6.0), (3.9, 0.2, 5.9), (6.2, 9.0, 4.8), lens=28, shake=0.03 + 0.06 * (t < bang + 0.3))
    shot(sp("yes")[0], y1)

    def y2(S, t):
        kitchen(S, t, dancer=(-1.0, 11.0, 0), sweat=True, flour=True)
        jay_door(S, t, "shocked", point=True, panic=True, lean=18)
        ty = w("yes")
        u = eout((t - (ty - 0.2)) / 0.3)
        c = toby_counter(t, "stand", "determined" if t > ty - 0.05 else "neutral", 0.2, head=(0, -10, 0))
        c.idle(t, 1, 0.2, armL=(52, 6), armR=(lerp(170, 52, u), lerp(20, 6, u)), head=(0, -10, 0))
        show(D["sweatband"], True); D["sweatband"].location = (0, 0.02, 1.05 + 0.9 * (1 - u))
        hp = c.head_pos()
        S.cam(hp + Vector((0.8, -5.6, -2.3)) + Vector((0, 0.4, 0)) * ramp(t, ty - 0.3, sp("yes")[1]), hp + Vector((0.1, 0, 0.05)), 34, roll=-4, shake=0.02, t=t)
    shot(w("yes") - 0.3, y2)

    # ---------------- REFRAIN 4: the wind folds the giant tortilla (5 cuts)
    r4 = words("refrain4")
    cuts4 = [sp("refrain4")[0]] + r4[1:]
    TB4 = (GT[0], 11.0)

    def rf4(S, t, k):
        street(S, t, "B_mid")
        g = D["gtt"]; show(g.root, True)
        st = {}
        for i, f in enumerate("blrt"):
            st[f] = eout((t - r4[i] + 0.05) / 0.24) if t >= r4[i] - 0.05 else 0.0
        g.fold(**st); g.wrap(0); g.burrito.hide_render = True
        crowd_ring(t, "shocked", lean=10 + 4 * k)
        tb = D["toby"]; show(D["sweatband"], True)
        tb.at(TB4[0], TB4[1], 180)
        s1 = math.sin(t * 16 * 6.283); s2 = math.sin(t * 16 * 6.283 + 2)
        tb.pose(armL=(150 + 25 * s1, 30 + 20 * s2), armR=(150 + 25 * s2, 30 - 20 * s1), head=(0, -12, 0), bob=0.05 * abs(s1))
        tb.face("determined")
        dancer_at(t, GT[0] + 8.0, GT[1] - 10.0, 200, lean=-12)
        D["wind"].at(t, 1.0, 1 if k % 2 else -1)
        if k == 0:
            show(tb.root, False)
            pos = Vector((TB4[0], TB4[1] - 0.2, 4.9)); S.cam(pos, Vector((GT[0], GT[1] - 1, 0.5)), 20, roll=-6, shake=0.07, t=t)
            for sd, sg in (("L", -1), ("R", 1)):
                ph = t * 16 * 6.283 + (0 if sd == "L" else 2)
                pov_place(S, sd, pos + Vector((sg * (1.8 + 0.6 * math.sin(ph)), 3.0, -1.4 + 1.0 * math.cos(ph))))
        elif k == 1:
            cam(S, t, cuts4[1], cuts4[2], (GT[0] - 21, 11.0, 15.0), (GT[0] - 20, 11.4, 15.4), (GT[0] - 1, GT[1] - 1, 1.0), lens=24, shake=0.08, roll=6)
        elif k == 2:
            for i, h in enumerate(D["hats"]):
                u = ((t - cuts4[2]) * 1.8 + i * 0.25) % 1.0
                h.location = (GT[0] - 12 + 4 * u, GT[1] - 5 + i * 3.0, 5.5 + 4 * u); h.rotation_euler = (u * 9 + i, u * 6, 0)
            cam(S, t, cuts4[2], cuts4[3], (GT[0] - 3.0, GT[1] - 1.0, 5.4), (GT[0] - 3.5, GT[1] - 1.0, 5.2), (GT[0] - 12.0, GT[1] + 0.5, 4.6), lens=26, shake=0.08, roll=-7)
        elif k == 3:
            cam(S, t, cuts4[3], cuts4[4], (GT[0] + 3.0, 12.6, 1.2), (GT[0] + 3.0, 12.4, 1.1), (GT[0], GT[1] + 6, 6.0), lens=18, shake=0.08, roll=-9)
        else:
            tw = r4[4] + 0.12
            if t >= tw:
                g.wrap(0); show(g.root, False); show(D["gb"], True)
                s = pop((t - tw) / 0.25); D["gb"].scale = (s, 1 / max(0.4, math.sqrt(s)), 1 / max(0.4, math.sqrt(s)))
                confetti_at(D["puff"], (GT[0], GT[1], 4), clamp((t - tw) / 0.4, 0.001, 0.999), gravity=3.0)
                for o, v, ph in D["puff"]: o.scale = (6, 6, 6)
            cam(S, t, cuts4[4], sp("refrain4")[1], (GT[0] + 1, 9.6, 21), (GT[0] + 1, 9.8, 19), (GT[0], GT[1] + 1, 1.0), lens=24, shake=0.07)
    for k in range(5):
        shot(cuts4[k], lambda S, t, k=k: rf4(S, t, k))

    # ---------------- WIN "One fold. Biggest burrito ever." (Jay cheers, no trophy: nobody won the contest)
    TBW = (GT[0] - 1.0, 15.6)

    def win_base(S, t):
        street(S, t, "B_mid")
        show(D["strand_near"], False)
        show(D["gb"], True); D["gb"].scale = (1, 1, 1)
        D["rain_b"].at(t, 2.0, (0, 16, 2))
        crowd_ring(t, "cheer", skip=(0, 1, 6, 7))
        dancer_at(t, GT[0] + 2.5, GT[1] + 0.6, -10, z=5.95)
        jy = D["jay"]; jy.at(TBW[0] + 4.2, TBW[1] - 1.0, -25)
        s1 = math.sin(t * 9)
        jy.idle(t, 3, 1.0, armR=(160 + 15 * s1, 20), armL=(160 - 15 * s1, 25), head=(0, -10, 0), bob=0.1 * abs(s1)); jy.face("grin")
        tb = D["toby"]; show(D["sweatband"], True)
        bob = 0.25 * abs(math.sin(t * 5))
        tb.at(TBW[0], TBW[1], 0, z=5.7 + bob)
        tb.pose(armL=(165, 25), armR=(165, 25), legL=12, legR=-12, head=(0, -6, 0)); tb.face("happy")
        for j, i in enumerate((0, 1, 6, 7)):
            c = D["crowd"][i]
            c.at(TBW[0] - 1.6 + 1.05 * j, TBW[1] + 0.3 + 0.7 * (j % 2), (-15, 10, -10, 15)[j])
            c.idle(t, i, 0.4, armL=(175, 2), armR=(175, 2), head=(0, -14, 0), bob=bob); c.face(("grin", "happy")[j % 2])

    def wn1(S, t):
        """One crane: aerial of the street-long burrito, then down to Toby lifted on the crowd's hands."""
        win_base(S, t)
        tm = w("biggest") + 0.05
        u = ease((t - tm) / 0.55)
        pA = Vector((GT[0] + 5.6, 9.6, 31)).lerp(Vector((GT[0] + 5.0, 10.0, 27)), ramp(t, sp("win")[0], tm))
        gA = Vector((GT[0] + 1, GT[1] + 1, 1.0))
        pB = Vector((TBW[0] + 1.6, 9.0, 5.2)).lerp(Vector((TBW[0] + 1.4, 9.8, 5.4)), ramp(t, tm + 0.55, sp("win")[1]))
        gB = Vector((TBW[0] + 0.8, TBW[1] + 2, 7.6))
        S.cam(pA.lerp(pB, u), gA.lerp(gB, u), lerp(24, 22, u), shake=0.015, t=t)
    shot(sp("win")[0], wn1)

    # ---------------- TEN "And the judge? A perfect ten." (twist: the judge I blew away scores me anyway)
    def ten_base(S, t):
        street(S, t)
        crowd_dancefloor(t, skip=(1,))
        dancer_at(t, DF[0] + 0.9, DF[1] - 1.2, -8)
        jd = D["judge"]; jd.at(DF[0] - 2.8, DF[1] - 1.6, 15)
        dance(jd, t - 0.08, faces=("happy", "grin"))
        return jd

    def tn1(S, t):
        ten_base(S, t)
        cam(S, t, sp("ten")[0], w("a", 1, "ten"), (DF[0] + 3.4, DF[1] - 11.5, 2.2), (DF[0] + 2.6, DF[1] - 9.6, 2.6), (DF[0] - 1.2, DF[1] - 1.4, 4.6),
            (DF[0] - 1.4, DF[1] - 1.4, 4.4), lens=24, lens1=28, shake=0.02)
    shot(sp("ten")[0], tn1)

    def tn2(S, t):
        jd = ten_base(S, t)
        tc = w("ten", 1, "ten") - 0.1
        if t >= tc:
            u = pop_u(t, tc, 0.2)
            jd.shR.rotation_euler = (math.radians(-160), math.radians(-8), 0)
            show(D["card"], True); D["card"].scale = (u, u, u)
            D["card"].location = jd.hand("R", 2.0) + Vector((0, -0.4, 1.0)); D["card"].rotation_euler = (0, 0, math.radians(8))
        cam(S, t, w("a", 1, "ten") - 0.05, sp("ten")[1], (DF[0] - 2.2, DF[1] - 10.0, 5.6), (DF[0] - 2.2, DF[1] - 8.6, 5.6), (DF[0] - 1.9, DF[1], 5.4), lens=30, shake=0.02)
    shot(w("a", 1, "ten") - 0.05, tn2)

    # ---------------- LOOP "Now I party too. With a tortilla." Toby ON the dance floor between Jay and the Dancer
    TL = (DF[0] - 1.2, DF[1] + 1.0)                   # Toby on the dance floor
    KW = Vector((-4.25, 8.0, 6.0))                    # the lit kitchen window (behind him in the last shot)
    dk = (KW.xy - Vector(TL)).normalized()            # direction Toby -> kitchen window (ground plane)
    yaw_cam = math.degrees(math.atan2(-dk.x, dk.y))   # yaw that faces AWAY from the kitchen (toward the camera)
    side = Vector((-dk.y, dk.x))                      # perpendicular (Jay / Dancer either side of Toby)

    def loop_base(S, t, hold=None):
        street(S, t, "B_win")
        crowd_dancefloor(t, amt=0.75, skip=(1, 2, 5, 6, 7))
        tb = D["toby"]; show(D["sweatband"], True)
        tb.at(TL[0], TL[1], yaw_cam)
        if hold is None:
            dance(tb, t, style=2, amt=0.6, faces=("neutral", "neutral"))       # deadpan shoulder shimmy
        else:
            present(S, t, hold, tb); tb.face("neutral")
        jp = Vector(TL) + side * 3.0 + dk * 1.2; dp = Vector(TL) - side * 3.0 + dk * 1.2
        jy = D["jay"]; jy.at(jp.x, jp.y, yaw_cam - 20); dance(jy, t + 0.4, style=0, amt=0.9, faces=("grin", "happy"))
        dancer_at(t, dp.x, dp.y, yaw_cam + 20)
        jd = D["judge"]; jd.at(DF[0] - 5.4, DF[1] + 4.2, yaw_cam + 10); dance(jd, t - 0.08, faces=("happy", "grin"))
        return tb

    def lp1(S, t):
        loop_base(S, t)
        c0 = Vector((TL[0], TL[1], 0)) - Vector((dk.x, dk.y, 0)) * 12.0
        cam(S, t, sp("loop")[0], w("with", 1, "loop"), c0 + Vector((0, 0, 7.8)), c0 + Vector((dk.x, dk.y, 0)) * 2.2 + Vector((0, 0, 7.0)),
            (TL[0], TL[1], 3.6), lens=24, shake=0.02)
    shot(sp("loop")[0], lp1)

    def lp2(S, t):
        tb = loop_base(S, t, hold=w("tortilla", 1, "loop") - 0.1)
        hp = tb.head_pos()
        back = Vector((-dk.x, -dk.y, 0))
        p0 = hp + back * 8.4 + Vector((0, 0, 1.0)); p1 = hp + back * 6.8 + Vector((0, 0, 0.8))
        cam(S, t, w("with", 1, "loop") - 0.03, S.total, p0, p1, hp + Vector((0, 0, -1.1)), hp + Vector(((dk.x) * 3, (dk.y) * 3, -0.6)), lens=34, lens1=38, shake=0.015)
    shot(w("with", 1, "loop") - 0.03, lp2)

    shots.sort(key=lambda x: x[0])
    return shots


def frame(S, t):
    reset(S, t)
    fn = D["shots"][0][1]
    for t0, f in D["shots"]:
        if t + 1e-6 >= t0: fn = f
        else: break
    fn(S, t)
    mood(S)
