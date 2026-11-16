"""Astronomi – The Geminids come from a rock, not a comet.  (v2: 8 teaching beats)
Animator: pixel80s ("80s arcade night sky"). POV on a hill -> one meteor up close -> comet physics -> orbit diagram
-> Phaethon (cockpit POV scan) -> baked by the Sun -> 35 km/s vs a bullet -> back on the hill, ending in the exact
POV of the first frame so the clip loops.
"""
from kit import *
from props import _lumpy

RADIANT = (1300, -420)        # Gemini radiant (off-screen top right): every POV meteor flies away from it
CORNER = (205, 365)           # where Phaethon glows in the POV sky (first AND last frame)
ROCK_R = 46


def BACKDROPS():
    return {
        'night': clean_gradient('#0B0A1F', '#3A2A7A', stars=150, seed=7),
        'dusk': clean_gradient('#1D1846', '#6A3FB5', stars=60, seed=7),
        'dusk2': clean_gradient('#0B0A1F', '#6A3FB5', stars=100, seed=7),
        'space': clean_gradient('#0B0A1F', '#1D1846', stars=190, seed=3),
        'space2': clean_gradient('#0B0A1F', '#3A2A7A', stars=170, seed=11),
    }


def add(F, pcs, gid):
    F.add(pcs, gid, amp=0)          # pixel look: no clay jitter (it only makes edge pixels flicker)


def lerp(a, b, k):
    return a + (b - a) * k


def wtn(sc, word, n=1):
    """Local time of the n-th occurrence of `word` (wt() only finds the first)."""
    k = 0
    for w in sc["words"]:
        if w["w"].strip(",.?!:").lower() == word.lower():
            k += 1
            if k == n:
                return w["s"] - sc["start"]
    return 0.0


def scr(cam, x, y):
    """World -> screen position for a camera (to pin screen-space labels on world objects)."""
    return 540 + (x - cam.cx) * cam.zoom, 960 + (y - cam.cy) * cam.zoom


def label(F, gid, x, y, s, p=1.0, size=48, col=N_YELLOW, shadow=N_INK):
    """Screen-space pixel label with a hard drop shadow; p = pop scale."""
    if p <= 0.02: return
    add(F, [P(text(x + 6, y + 6, size * p, s, font=PIXFONT), shadow, screen=True),
            P(text(x, y, size * p, s, font=PIXFONT), col, screen=True)], gid)


def arrow(F, gid, a, b, p=1.0, col=N_YELLOW, w=10):
    """Screen-space pointer line from a to b with a small square head (drawn in by p)."""
    if p <= 0.02: return
    bx, by = lerp(a[0], b[0], min(1, p)), lerp(a[1], b[1], min(1, p))
    add(F, [P(multi([line([a, (bx, by)], w), rrect(bx - w, by - w, 2 * w, 2 * w, 0)]), col, screen=True)], gid)


def shake_at(lt, t0, amp=16, decay=6, freq=70):
    return amp * math.sin(lt * freq) * math.exp(-max(0, lt - t0) * decay) if lt > t0 else 0.0


# ---------------- shared POV: lying on your back on the hill ----------------
def pov_sky(F, t, density=1.0):
    add(F, starfield(t, 24, (-60, 0, 1140, 1250), seed=21, size=(8, 14)), 100)
    add(F, meteor_shower(t, 13, (-120, -60, 1150, 1000), RADIANT, seed=5, density=density,
                         length=(330, 560), width=(26, 36)), 101)


def pov_ground(F, t):
    """Screen-space: grass edge of the hill + your own sneakers poking up at the bottom of the frame."""
    rr = random.Random(4); pts = [(-20, 1940)]
    for k in range(25):
        x = -20 + k * 47
        pts += [(x, 1740 + rr.uniform(-10, 30)), (x + 22, 1650 + rr.uniform(-40, 30))]
    pts += [(1100, 1700), (1100, 1940)]
    add(F, [P(poly(pts), N_DGREEN, screen=True, z=100)], 110)
    sway = 7 * math.sin(t * 1.7)
    for k, (x, y) in enumerate(((395, 1790), (690, 1780))):
        x += sway * (1 if k else -1) * 0.6
        add(F, [P(rrect(x - 62, y + 40, 124, 200, 30), N_BLUE, screen=True, z=110),
                P(ellipse(x, y, 82, 120), N_PINK, screen=True, z=120),
                P(ellipse(x, y - 62, 66, 52), N_WHITE, screen=True, z=130),
                P(multi([line([(x - 44, y + yy), (x + 44, y + yy)], 13) for yy in (8, 40, 72)]), N_WHITE, screen=True, z=130),
                P(line([(x, y - 10), (x, y + 90)], 10), N_PINK, screen=True, z=135)], 111 + k)


def corner_rock(F, t, scale=1.0, pos=CORNER, face=False):
    r = ROCK_R * scale
    pulse = 1 + 0.08 * math.sin(t * 6)
    add(F, [P(circle(pos[0], pos[1], r * 1.32 * pulse), N_ORANGE), P(circle(pos[0], pos[1], r * 1.16 * pulse), N_YELLOW)], 120)
    add(F, space_rock(pos[0], pos[1], r, rot=t * 0.7, seed=7, face='grumpy' if face else None, look=(0.5, -0.3)), 121)


def hero_fireball(F, lt, t0, gid=102):
    """The big fireball through the middle of the POV frame (same path in the hook and at the loop point)."""
    hf = (lt - t0) / 1.1
    if 0 <= hf < 1:
        L = 720 * min(1, hf / 0.2) * (1 - max(0, (hf - 0.75) / 0.25))
        add(F, meteor_streaks([(lerp(980, 380, hf), lerp(200, 980, hf), -0.61, 0.79, L, 50)]), gid)


# ======================= 1. hook (v1) =======================
def s_hook(F, t, lt, sc, D):
    t_rock, t_not, t_comet = wt(sc, "rock"), wt(sc, "not"), wt(sc, "comet")
    pov_sky(F, t)
    hero_fireball(F, lt, -0.35)
    p = pop(lt, t_rock - 0.08, 0.4)
    pos = (lerp(CORNER[0], 268, p), lerp(CORNER[1], 860, p))
    corner_rock(F, t, scale=lerp(1.0, 2.8, p), pos=pos, face=p > 0.5)
    pv = pop(lt, t_not - 0.05, 0.3)
    if pv > 0.02:
        add(F, [P(text(553, 878, 76 * pv, "VS", font=PIXFONT), N_VIOLET), P(text(547, 872, 76 * pv, "VS", font=PIXFONT), N_PINK)], 130)
    pc = pop(lt, t_not, 0.35)
    if pc > 0.02:
        add(F, comet(820, 880, 78 * pc, (0.55, -0.83), t, tail=250 * pc), 131)
        add(F, cross_out(820, 860, 125, keyed(lt, [(t_comet - 0.02, 0), (t_comet + 0.16, 1)], lambda x: x)), 132)
    pov_ground(F, t)
    cam = Camera(keyed(lt, [(0, 540), (D, 562)]), keyed(lt, [(0, 960), (D, 935)]), keyed(lt, [(0, 1.0), (D, 1.07)]))
    return cam, 'night'


# ======================= 2. meteor: one grain up close =======================
EC = (540, 3700); ER = 2500; ATM = 260          # Earth centre / radius / atmosphere thickness (world)
G0 = (1000, -250); GDIR = (-0.38, 0.925)
_gl = math.hypot(*GDIR); GDIR = (GDIR[0] / _gl, GDIR[1] / _gl)

def grain_d(lt, t_atm):
    v = 1289 / t_atm                              # reaches the top of the atmosphere exactly on "atmosphere"
    return v * lt if lt < t_atm else 1289 + 135 * (lt - t_atm) - 25 * (lt - t_atm) ** 2

def s_meteor(F, t, lt, sc, D):
    t_grain, t_hit, t_atm, t_fast, t_burn, t_up = (wt(sc, w) for w in ("grain", "hitting", "atmosphere", "fast", "burns", "up"))
    d = grain_d(lt, t_atm)
    gx, gy = G0[0] + GDIR[0] * d, G0[1] + GDIR[1] * d
    # ---- camera: tracking the grain close-up -> pull out to Earth's curve -> punch in on "burns"
    fz = keyed(lt, [(0, 2.25), (t_hit, 2.0)])
    follow = (gx - 0.0, gy + (960 - 800) / fz)
    k = keyed(lt, [(t_hit - 0.15, 0), (t_atm + 0.2, 1)])
    wide_z = keyed(lt, [(t_atm, 1.22), (t_burn - 0.05, 1.3), (t_burn + 0.2, 1.55), (D, 1.62)])
    wide_c = (keyed(lt, [(t_atm, 510), (t_burn, 490), (D, 470)]), keyed(lt, [(t_atm, 1010), (t_burn, 1030), (D, 1050)]))
    sh = shake_at(lt, t_burn, 18, 5)
    cam = Camera(lerp(follow[0], wide_c[0], k) + sh, lerp(follow[1], wide_c[1], k) + sh * 0.5, lerp(fz, wide_z, k))

    add(F, starfield(t, 90, (-600, -1400, 1700, 1000), seed=71), 200)
    # Earth + glowing atmosphere layers
    add(F, [P(circle(*EC, ER + ATM), N_PURPLE), P(circle(*EC, ER + ATM * 0.62), N_VIOLET),
            P(circle(*EC, ER + ATM * 0.25), N_BLUE), P(circle(*EC, ER + 16), N_GREEN), P(circle(*EC, ER), N_DGREEN)], 201)
    rr = random.Random(5)
    add(F, [P(multi([rrect(rr.uniform(-300, 1400), 1250 + rr.uniform(0, 600), 14, 14, 0) for _ in range(30)]), N_GREEN)], 202)
    if lt < t_atm:     # speed lines while it is still in space
        add(F, motion_lines(t, -GDIR[0], -GDIR[1], n=18, seed=4, speed=2600 if lt > t_fast else 1900), 203)
    else:
        add(F, motion_lines(t, -GDIR[0], -GDIR[1], n=10, seed=8, speed=3000, col=N_PINK), 203)
    # heat: grey grain -> red -> orange -> yellow -> white-hot
    heat = keyed(lt, [(t_atm - 0.05, 0), (t_fast, 0.55), (t_burn, 1.0)], lambda x: x)
    fade = keyed(lt, [(t_up + 0.1, 1), (D - 0.05, 0)], lambda x: x)
    r = 21
    if heat > 0:
        L = keyed(lt, [(t_atm, 60), (t_fast, 260), (t_burn - 0.05, 420), (t_burn + 0.15, 900), (D, 1000)]) * (0.4 + 0.6 * fade)
        W = keyed(lt, [(t_atm, 22), (t_burn - 0.05, 42), (t_burn + 0.1, 70), (D, 60)]) * (0.3 + 0.7 * fade)
        add(F, meteor_streaks([(gx, gy, GDIR[0], GDIR[1], L, W)]), 210)
        hal = [(N_RED, 2.6), (N_ORANGE, 2.0), (N_YELLOW, 1.5)]
        add(F, [P(circle(gx, gy, r * m * (0.6 + heat) * (0.5 + 0.5 * fade) * (1 + 0.1 * math.sin(t * 30))), c)
                for c, m in hal if heat > (0.0 if c is N_RED else 0.3 if c is N_ORANGE else 0.6)], 211)
        fl = max(0.0, 1 - abs(lt - t_burn - 0.08) / 0.3)
        if fl > 0:
            add(F, [P(circle(gx, gy, 120 * fl), N_YELLOW), P(star4(gx, gy, 320 * fl), N_WHITE)], 212)
    col = N_GREY if heat < 0.15 else N_RED if heat < 0.45 else N_ORANGE if heat < 0.75 else N_WHITE
    if fade > 0.05:
        add(F, [P(smooth_poly(_lumpy(gx, gy, r * (0.5 + 0.5 * fade), t * 3, 9, 7, 0.3)), col)], 213)
    # ---- labels (screen space, pinned to the world)
    sx, sy = scr(cam, gx, gy)
    pg = pop(lt, t_grain - 0.08, 0.35) * (1 - ease((lt - (t_hit + 0.2)) / 0.2))
    rg = (1 - ease((lt - (t_hit + 0.2)) / 0.2)) * (1 + 0.25 * max(0, 1 - abs(lt - t_grain - 0.1) / 0.25))
    if rg > 0.02:
        add(F, [P(multi([line([(sx + math.cos(a) * 66 * rg, sy + math.sin(a) * 66 * rg), (sx + math.cos(a + 0.4) * 66 * rg, sy + math.sin(a + 0.4) * 66 * rg)], 12)
                         for a in [k_ * 0.785 + t * 2 for k_ in range(0, 8, 2)]]), N_ICE, screen=True)], 220)
    if pg > 0.02:
        label(F, 221, 540, 470, "SAND GRAIN", pg, 48, N_YELLOW)
        label(F, 222, 540, 540, "SIZE", pg, 48, N_YELLOW)
        arrow(F, 223, (540, 590), (sx, sy - 80), pg)
    pa = pop(lt, t_atm - 0.08, 0.35) * (1 - ease((lt - t_burn) / 0.15))
    if pa > 0.02:
        ax, ay = scr(cam, 300, 1080)
        label(F, 224, max(250, min(830, ax)), ay, "ATMOSPHERE", pa, 48, N_ICE)
    return cam, 'space'


# ======================= 3. comets: ice turns to gas, frees the dust =======================
SUN = (130, 900)
CP = ((1250, 120), (-250, 820), (1150, 1350))

def comet_path(s):
    a, b, c = CP
    return ((1 - s) ** 2 * a[0] + 2 * s * (1 - s) * b[0] + s * s * c[0],
            (1 - s) ** 2 * a[1] + 2 * s * (1 - s) * b[1] + s * s * c[1])

def s_comets(F, t, lt, sc, D):
    t_cm, t_balls, t_ice, t_dust, t_near, t_sun, t_ice2, t_turns, t_gas, t_frees, t_dust2 = (
        wt(sc, "comets"), wt(sc, "balls"), wt(sc, "ice"), wt(sc, "dust"), wt(sc, "Near"), wt(sc, "Sun"),
        wtn(sc, "ice", 2), wt(sc, "turns"), wt(sc, "gas"), wt(sc, "frees"), wtn(sc, "dust", 2))
    sfun = lambda u: keyed(u, [(0, 0.14), (t_near, 0.3), (t_gas, 0.43), (D, 0.56)], lambda x: x)
    s = sfun(lt)
    cx, cy = comet_path(s)
    ax, ay = cx - SUN[0], cy - SUN[1]; al = math.hypot(ax, ay); ax, ay = ax / al, ay / al     # away from the Sun
    # ---- camera: close-up on the frozen nucleus -> pull out to show the Sun and what the heat does
    close = Camera(cx - 20 + 25 * math.sin(lt * 1.3), cy + 15 * math.cos(lt), keyed(lt, [(0, 1.85), (t_balls, 2.05), (t_dust + 0.3, 2.15)]))
    k = keyed(lt, [(t_near - 0.15, 0), (t_sun + 0.15, 1)])
    wz = keyed(lt, [(t_sun, 0.95), (t_turns, 1.0), (t_gas + 0.3, 1.22), (D, 1.28)])
    wide = Camera(keyed(lt, [(t_sun, 400), (t_turns, 420), (t_gas + 0.3, cx - 110), (D, cx - 90)]),
                  keyed(lt, [(t_sun, 780), (t_turns, 780), (t_gas + 0.3, cy + 10), (D, cy + 20)]), wz)
    cam = Camera(lerp(close.cx, wide.cx, k), lerp(close.cy, wide.cy, k), 1 / lerp(1 / close.zoom, 1 / wide.zoom, k))

    add(F, starfield(t, 50, (-900, -500, 1900, 1900), seed=31), 300)
    sb = 1 + 0.18 * max(0, 1 - abs(lt - t_sun - 0.1) / 0.25)
    add(F, sun(*SUN, 135 * sb, t), 301)
    # ---- gas puffs: ice turns to gas on the sunlit side and is blown away from the Sun
    if lt > t_turns - 0.15:
        px_, py_ = -ay, ax
        g1, g2 = [], []
        n = int((lt - (t_turns - 0.15)) / 0.05)
        for j in range(max(0, n - 26), n):
            tb = t_turns - 0.15 + j * 0.05; age = lt - tb
            rj = random.Random(500 + j); spread = rj.uniform(-1, 1)
            out_ = 70 * min(1, age / 0.15)
            gx = cx - ax * out_ + ax * 380 * max(0, age - 0.1) + px_ * spread * (40 + 140 * age)
            gy = cy - ay * out_ + ay * 380 * max(0, age - 0.1) + py_ * spread * (40 + 140 * age)
            rad = (12 + 24 * min(1, age / 0.6)) * (1 - max(0, (age - 1.0) / 0.3))
            if rad > 2:
                (g1 if j % 2 else g2).append(circle(gx, gy, rad))
        add(F, [P(multi(g1), N_ICE), P(multi(g2), N_CYAN)], 304)
    coma = keyed(lt, [(t_ice2, 0), (t_gas, 0.75), (D, 1.0)])
    tail = keyed(lt, [(t_ice2, 0), (t_gas + 0.2, 300), (D, 420)])
    bump = 1 + 0.18 * max(0, 1 - abs(lt - t_balls - 0.1) / 0.2) + 0.12 * max(0, 1 - abs(lt - t_cm - 0.1) / 0.2)
    add(F, comet(cx, cy, 70 * bump, (ax, ay), t, tail=tail, coma=coma), 310)
    # ---- freed dust: grains break loose after "frees" and stay behind along the orbit (-> the trail)
    if lt > t_frees - 0.1:
        rr = random.Random(77); pts, sparks = [], []
        n = int((lt - (t_frees - 0.1)) / 0.03)
        for j in range(n):
            tb = t_frees - 0.1 + j * 0.03
            bx, by = comet_path(sfun(tb))
            age = lt - tb
            ox, oy = rr.uniform(-1, 1), rr.uniform(-1, 1)
            fx, fy = comet_path(sfun(tb) - 0.02); bl = math.hypot(fx - bx, fy - by) or 1
            px = bx + ox * (30 + 60 * age) + ax * 90 * age + (fx - bx) / bl * 380 * age
            py = by + oy * (30 + 60 * age) + ay * 90 * age + (fy - by) / bl * 380 * age
            (sparks if j % 4 == 0 else pts).append((px, py))
        add(F, rock_crumbs(t, pts, seed=6, size=(16, 26), cols=(N_BROWN, N_ORANGE, N_BROWN)), 302)
        add(F, [P(multi([star4(x, y, 24 * (0.7 + 0.4 * math.sin(t * 9 + x))) for x, y in sparks]), N_YELLOW)], 303)
    if lt > t_ice2 - 0.05 and lt < t_gas + 0.4:      # the sunlit side of the ice glows/fizzes
        fz = 0.5 + 0.5 * math.sin(t * 40)
        add(F, [P(multi([rrect(cx - ax * 72 + rj_ * 22 - 8, cy - ay * 72 + (rj_ % 2) * 20 - 18 * fz, 14, 14, 0) for rj_ in (-1, 0, 1)]), N_WHITE)], 311)
    # ---- labels
    sx, sy = scr(cam, cx, cy)
    if lt < t_near + 0.1:
        pi_ = pop(lt, t_ice - 0.08, 0.35); pd = pop(lt, t_dust - 0.08, 0.35)
        label(F, 320, 300, sy - 360, "ICE", pi_, 96, N_ICE)
        arrow(F, 321, (330, sy - 300), (sx - 60, sy - 80), pi_, N_ICE)
        label(F, 322, 800, sy + 300, "DUST", pd, 96, N_ORANGE)
        arrow(F, 323, (760, sy + 240), (sx + 50, sy + 50), pd, N_ORANGE)
    else:
        ps = pop(lt, t_sun - 0.08, 0.35) * (1 - ease((lt - t_frees) / 0.2))
        sx_, sy_ = scr(cam, *SUN)
        label(F, 324, sx_ + 20, sy_ - 260 * cam.zoom, "SUN", ps, 64, N_YELLOW)
        pgs = pop(lt, t_gas - 0.08, 0.35)
        label(F, 325, min(900, sx + 300), sy + 120, "GAS", pgs, 96, N_ICE)
        pds = pop(lt, t_dust2 - 0.08, 0.35)
        label(F, 326, max(200, sx - 230), sy - 330, "DUST", pds, 96, N_ORANGE)
        arrow(F, 327, (max(200, sx - 230) + 60, sy - 270), (sx - 20, sy - 130), pds, N_ORANGE)
    return cam, 'space'


# ======================= 4. trail: Earth crosses it each year =======================
TS = (540, 700)                       # Sun in the orbit diagrams
EO_R = 300                            # Earth's orbit radius
CQ, CE, CPERI = 120, 0.867, math.radians(120)   # comet orbit (perihelion inside Earth's orbit)
CROSS = math.radians(13)              # where Earth's orbit meets the comet's

def earth_at(a):
    return TS[0] + math.cos(a) * EO_R, TS[1] + math.sin(a) * EO_R

def dust_trail(F, t, gid, reveal=1.0, flash=0.0, seed=13, n=150, th=(-2.7, 2.7)):
    rr = random.Random(seed); g = ([], [], [], [])
    for j in range(n):
        u = rr.uniform(0, 1)
        if u > reveal: continue
        a = lerp(th[0], th[1], u)
        x, y = orbit_point(*TS, CQ, CE, CPERI, a)
        nx, ny = math.cos(CPERI + a), math.sin(CPERI + a)
        off = rr.uniform(-34, 34)
        x += nx * off; y += ny * off
        sz = rr.uniform(8, 15) * (1 + 0.6 * flash) * (0.7 + 0.4 * abs(math.sin(t * 5 + j)))
        c = j % 4
        g[c].append(star4(x, y, sz * 1.5) if c == 3 else rrect(x - sz / 2, y - sz / 2, sz, sz, 0))
    add(F, [P(multi(gg), col) for gg, col in zip(g, (N_BROWN, N_ORANGE, N_PINK, N_ICE)) if gg], gid)

def s_trail(F, t, lt, sc, D):
    t_dust, t_forms, t_trail, t_earth, t_cross, t_each, t_year, t_meteor, t_shower = (
        wt(sc, w) for w in ("dust", "forms", "trail", "Earth", "crosses", "each", "year", "meteor", "shower"))
    ea = keyed(lt, [(0, math.radians(-62)), (t_earth, math.radians(-32)), (t_cross + 0.15, CROSS), (D, CROSS + 0.05)], lambda x: x)
    ex, ey = earth_at(ea)
    push = keyed(lt, [(t_meteor - 0.25, 0), (t_shower - 0.05, 1)])
    base = Camera(keyed(lt, [(0, 640), (t_meteor, 610)]), keyed(lt, [(0, 700), (t_meteor, 740)]), keyed(lt, [(0, 1.02), (t_meteor, 1.16)]))
    cam = Camera(lerp(base.cx, ex + 20, push), lerp(base.cy, ey + 30, push), 1 / lerp(1 / base.zoom, 1 / 3.1, push))

    add(F, starfield(t, 50, (-300, -300, 1400, 1500), seed=81), 400)
    add(F, dotted(orbit_pts(*TS, CQ, CE, CPERI, -2.75, 2.75, 220), 46, 10, N_PURPLE, phase=t * 30), 401)
    add(F, dotted(orbit_pts(*TS, EO_R, 0, 0, 0, 2 * math.pi, 120), 40, 10, N_BLUE, phase=-t * 30), 402)
    rv = keyed(lt, [(0, 0.15), (t_trail + 0.05, 1.0)], lambda x: x)
    fl = max(0, 1 - abs(lt - t_trail - 0.08) / 0.25)
    dust_trail(F, t, 403, rv, fl)
    add(F, sun(*TS, 62, t), 404)
    # the comet itself, far out on its orbit, leaving the dust behind
    cxx, cyy = orbit_point(*TS, CQ, CE, CPERI, 2.1 + lt * 0.03)
    ax, ay = cxx - TS[0], cyy - TS[1]; al = math.hypot(ax, ay)
    add(F, comet(cxx, cyy, 30, (ax / al, ay / al), t, tail=150, face=None), 405)
    # "each year": a quick lap marker sweeps Earth's whole orbit
    lp = keyed(lt, [(t_each - 0.05, 0), (t_year + 0.3, 1)], lambda x: x)
    if 0 < lp < 1:
        a0 = CROSS; a1 = CROSS + 2 * math.pi * lp
        add(F, [P(line([earth_at(a0 + (a1 - a0) * q / 30) for q in range(31)], 18), N_YELLOW)], 406)
    eb = 1 + 0.3 * max(0, 1 - abs(lt - t_earth - 0.1) / 0.25)
    add(F, planet_earth(ex, ey, 44 * eb, t, night=0.5), 407)
    # dust specks hitting Earth -> shooting stars on the night side
    if lt > t_cross:
        n = int(keyed(lt, [(t_cross, 2), (t_meteor, 6), (t_shower, 22), (D, 26)]))
        ru = random.Random(F.u * 17); st = []
        for k in range(n):
            a = ru.uniform(-1.3, 1.3); d = 44 * math.sqrt(ru.uniform(0.05, 0.9))
            st.append((ex + abs(math.cos(a)) * d + 2, ey + math.sin(a) * d, -0.6, 0.8, ru.uniform(8, 18), ru.uniform(3.5, 5.5)))
        add(F, meteor_streaks(st), 408)
    # labels
    sx, sy = scr(cam, ex, ey)
    pe = pop(lt, t_earth - 0.08, 0.35) * (1 - push)
    label(F, 410, sx + 10, sy - 110, "EARTH", pe, 48, N_CYAN)
    pt = pop(lt, t_trail - 0.08, 0.35) * (1 - push)
    tx, ty = scr(cam, *orbit_point(*TS, CQ, CE, CPERI, 0.0))
    label(F, 411, max(270, tx - 40), ty + 190, "DUST TRAIL", pt, 48, N_ORANGE)
    arrow(F, 414, (max(270, tx - 40), ty + 150), (tx, ty + 40), pt, N_ORANGE)
    if t_each - 0.05 < lt and push < 0.3 and (lt < t_year + 0.35 or int(lt * 8) % 2 == 0):
        py = pop(lt, t_each - 0.08, 0.3)
        label(F, 412, 540, 300, "EACH YEAR", py, 64, N_YELLOW)
    ps = pop(lt, t_shower - 0.1, 0.35)
    if ps > 0.02:
        label(F, 413, 540, 300, "METEOR SHOWER!", ps, 48, N_YELLOW)
    return cam, 'space'


# ======================= 5. asteroid Phaethon (+ cockpit scan POV) =======================
AST = (540, 820)

def orbit_y(x):
    return AST[1] - 0.00006 * (x - AST[0]) ** 2

def crumbs_along_orbit(F, t, gid, n=70):
    rr = random.Random(12); pts = []
    for k in range(n):
        x = AST[0] - 900 + k * 62 + rr.uniform(-20, 20) + t * 25
        if abs(x - AST[0]) < 230: continue
        pts.append((x + rr.uniform(-15, 15), orbit_y(x) + rr.uniform(-45, 45)))
    dots = [rrect(x - 5, orbit_y(x) - 5, 10, 10, 0) for x in range(AST[0] - 1000, AST[0] + 4200, 46)]
    add(F, [P(multi(dots), N_PURPLE)], gid)
    add(F, rock_crumbs(t, pts, size=(13, 32)), gid + 1)

def s_asteroid(F, t, lt, sc, D):
    t_gem, t_ast, t_pha, t_solid, t_rock, t_no, t_ice = (wt(sc, w) for w in
                                                         ("Geminids", "asteroid", "Phaethon", "Solid", "rock", "No", "ice"))
    t_pov = t_solid - 0.1
    add(F, starfield(t, 60, (-700, -300, 2200, 1700), seed=41), 500)
    crumbs_along_orbit(F, t, 501)
    if lt < t_pov:
        # Phaethon is in frame from the first frame (no empty pan): it tumbles in, slams big on "asteroid"
        grow = 0.62 + 0.38 * pop(lt, t_ast - 0.12, 0.45)
        add(F, space_rock(AST[0], AST[1], 215 * grow, rot=t * 0.45, seed=7, face='grumpy', look=(0, 0.3)), 510)
        pg = pop(lt, t_gem - 0.05, 0.35)
        if 0.02 < pg and lt < t_ast - 0.08:
            label(F, 520, 540, 300, "GEMINIDS?", pg, 72, N_PINK, N_VIOLET)
        pa = pop(lt, t_ast - 0.08, 0.35)
        if pa > 0.02 and lt < t_pha - 0.08:
            label(F, 521, 540, 300, "ASTEROID!", pa, 72, N_YELLOW, N_VIOLET)
        pp = pop(lt, t_pha - 0.08, 0.35)
        if pp > 0.02:
            w, h = 700 * pp, 130 * pp
            add(F, [P(rrect(540 - w / 2 - 10, 300 - h / 2 - 10, w + 20, h + 20, 14), N_PINK, screen=True),
                    P(rrect(540 - w / 2, 300 - h / 2, w, h, 8), N_NIGHT, screen=True),
                    P(text(540, 302, 64 * pp, "PHAETHON", font=PIXFONT), N_YELLOW, screen=True)], 522)
            label(F, 523, 540, 425, "ASTEROID", pp, 48, N_ICE, N_INK)
        sh = shake_at(lt, t_ast, 18, 6)
        zoom = keyed(lt, [(0, 0.86), (t_ast, 1.0), (t_pha, 1.04), (t_pov - 0.22, 1.08), (t_pov, 1.9)])
        cx = keyed(lt, [(0, 700), (t_ast, 560), (t_pov - 0.22, 520), (t_pov, 540)])
        if lt > t_pov - 0.22:
            add(F, speed_lines(t, cy=820), 530)
        return Camera(cx + sh, orbit_y(cx) + 60 + sh * 0.4, zoom), 'space'
    # ---- POV: cockpit fly-by; the ship's scanner checks the rock
    k = (lt - t_pov) / max(0.1, D - t_pov)
    cam = Camera(lerp(380, 700, k), AST[1] + 40 + 10 * math.sin(t * 9), lerp(1.3, 1.6, k))
    add(F, speed_lines(t), 540)
    add(F, space_rock(AST[0], AST[1], 150, rot=t * 0.45, seed=7, face='grumpy', look=(1, -0.2)), 541)
    sx, sy = scr(cam, *AST)
    rs = 150 * cam.zoom * 1.12
    br = [line([(sx + a * rs, sy + b * rs - b * 50), (sx + a * rs, sy + b * rs), (sx + a * rs - a * 50, sy + b * rs)], 12)
          for a in (-1, 1) for b in (-1, 1)]
    add(F, [P(multi(br), N_GREEN, screen=True)], 542)
    if lt < t_rock - 0.1 and int(lt * 8) % 2 == 0:
        label(F, 543, 540, 290, "SCANNING", 1.0, 48, N_GREEN)
    ps = keyed(lt, [(t_solid + 0.05, 0), (t_rock - 0.02, 1)], lambda x: x * x)
    if ps > 0:
        s_ = lerp(1.7, 1.0, ps)
        add(F, stamp(sx, sy + 40, s_, "ROCK", rot=-0.22, screen=True), 544)
    pi_ = pop(lt, t_no - 0.08, 0.3)
    if pi_ > 0.02:
        add(F, ice_cube(670, 470, 0.9 * pi_, rot=0.15 * math.sin(t * 4), screen=True), 545)
        add(F, cross_out(670, 470, 95, keyed(lt, [(t_ice - 0.03, 0), (t_ice + 0.14, 1)], lambda x: x), screen=True), 546)
    add(F, cockpit(t), 550)
    sh = shake_at(lt, t_rock, 12, 7)
    return Camera(cam.cx + sh, cam.cy, cam.zoom), 'space'


# ======================= 6. baked: closer than Mercury, heat cracks it =======================
BS = (540, 760)                       # Sun in the diagram
MR = 210                              # Mercury's orbit radius
PQ, PE, PPERI = 85, 0.877, math.radians(130)   # Phaethon: perihelion well inside Mercury's orbit

def rock_clip_path(ctx, pts):
    n = len(pts)
    mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    ctx.move_to(*mids[-1])
    for i in range(n):
        ctx.curve_to(*pts[i], *pts[i], *mids[i])
    ctx.close_path()

CRACKS = [[(-0.75, -0.1), (-0.45, -0.05), (-0.3, -0.22), (0.0, -0.12), (0.18, -0.3), (0.42, -0.25)],
          [(-0.45, -0.05), (-0.35, 0.2), (-0.12, 0.28), (0.05, 0.5), (0.3, 0.55)],
          [(-0.7, 0.35), (-0.5, 0.42), (-0.35, 0.2)],
          [(0.0, -0.12), (0.1, 0.08), (0.35, 0.12), (0.62, 0.02)]]

def s_baked(F, t, lt, sc, D):
    t_trick, t_flies, t_closer, t_sun, t_merc, t_sci, t_heat, t_cracks, t_crumbs = (
        wt(sc, w) for w in ("trick", "flies", "closer", "Sun", "Mercury", "Scientists", "think", "cracks", "crumbs"))
    t_heat = wt(sc, "heat")
    t_cut = t_sci - 0.12
    if lt < t_cut:
        # ---- orbit diagram: Phaethon dives inside Mercury's orbit
        th = keyed(lt, [(0, -2.3), (t_flies, -2.15), (t_sun, -1.75), (t_merc + 0.05, -0.15), (t_cut - 0.3, 0.75), (t_cut, 0.95)], lambda x: x)
        px, py = orbit_point(*BS, PQ, PE, PPERI, th)
        add(F, starfield(t, 50, (-300, -300, 1400, 1500), seed=91), 600)
        add(F, dotted(orbit_pts(*BS, PQ, PE, PPERI, -2.8, 2.8, 240), 42, 10, N_GREY, phase=t * 30), 601)
        mfl = max(0, 1 - abs(lt - t_merc - 0.15) / 0.35)
        add(F, dotted(orbit_pts(*BS, MR, 0, 0, 0, 2 * math.pi, 120), 36, 10 + 6 * mfl, N_YELLOW if mfl > 0.3 else N_ORANGE, phase=-t * 40), 602)
        ma = -1.0 + lt * 0.9
        mx, my = BS[0] + math.cos(ma) * MR, BS[1] + math.sin(ma) * MR
        mb = 1 + 0.5 * mfl
        add(F, [P(circle(mx, my, 24 * mb), N_GREY), P(circle(mx - 6, my - 6, 9 * mb), N_WHITE)], 603)
        sb = 1 + 0.2 * max(0, 1 - abs(lt - t_sun - 0.1) / 0.25)
        add(F, sun(*BS, 48 * sb, t), 604)
        dsun = math.hypot(px - BS[0], py - BS[1])
        hot = max(0.0, min(1.0, (300 - dsun) / 160))
        if hot > 0:
            add(F, [P(circle(px, py, 30 + 22 * hot), N_RED), P(circle(px, py, 30 + 10 * hot), N_ORANGE)], 605)
        add(F, space_rock(px, py, 34, rot=t * 2, seed=7), 606)
        zoom = keyed(lt, [(0, 1.75), (t_closer, 1.45), (t_sun, 1.5), (t_merc + 0.3, 1.68), (t_cut - 0.3, 1.95), (t_cut, 5.0)],
                     lambda x: x * x * (3 - 2 * x))
        k = keyed(lt, [(0, 0.35), (t_closer, 0), (t_merc + 0.3, 0), (t_cut - 0.35, 1)])
        cam = Camera(lerp(BS[0] + 30, px, k), lerp(BS[1] + 20, py, k), zoom)
        sx, sy = scr(cam, mx, my)
        label(F, 610, max(260, min(820, sx)), min(1250, sy + (70 if my > BS[1] else -70)), "MERCURY", pop(lt, t_merc - 0.08, 0.35), 48, N_YELLOW)
        sx, sy = scr(cam, *BS)
        if lt < t_merc - 0.1:
            label(F, 611, sx, sy - 130, "SUN", pop(lt, t_sun - 0.08, 0.35), 48, N_YELLOW)
        sx, sy = scr(cam, px, py)
        if lt < t_closer:
            label(F, 612, max(260, min(820, sx)), sy - 100, "PHAETHON", pop(lt, 0.0, 0.3), 48, N_PINK)
        return cam, 'space'
    # ---- close-up: red-hot on the Sun side, CRACKS, crumbs flake off behind it
    l2 = lt - t_cut
    RX, RY, RR = 650, 760, 215
    add(F, starfield(t, 40, (-300, -300, 1500, 1600), seed=93), 620)
    add(F, sun(-330, 780, 470, t), 621)
    rot = 0.2 + t * 0.25
    pts = _lumpy(RX, RY, RR, rot, 7)
    # crumbs flaking off (drawn behind the rock), drifting away from the Sun along the orbit
    if lt > t_cracks + 0.05:
        rr = random.Random(33); cr, hot = [], []
        n = int((lt - t_cracks - 0.05) / 0.035)
        for j in range(n):
            tb = t_cracks + 0.05 + j * 0.035; age = lt - tb
            a = rr.uniform(-1.6, 1.6)
            sp = rr.uniform(180, 340)
            x0, y0 = RX + math.cos(a) * RR * 0.85, RY + math.sin(a) * RR * 0.85
            (hot if j % 3 == 0 else cr).append((x0 + sp * age + 60 * age * age, y0 + math.sin(a) * 120 * age + 40 * age))
        add(F, rock_crumbs(t, cr, seed=8, size=(10, 24)), 622)
        add(F, rock_crumbs(t, hot, seed=9, size=(10, 20), cols=(N_ORANGE, N_RED)), 623)
    add(F, space_rock(RX, RY, RR, rot=rot, seed=7), 624)
    heat = keyed(lt, [(t_cut, 0.25), (t_heat - 0.05, 0.4), (t_heat + 0.3, 0.75), (t_cracks, 0.85), (D, 1.0)], lambda x: x)
    def hot_layer(rad, off):
        def d(ctx):
            ctx.save(); rock_clip_path(ctx, pts); ctx.clip()
            ctx.arc(RX - RR * off, RY, rad, 0, 2 * math.pi); ctx.fill(); ctx.restore()
        return d
    add(F, [P(hot_layer(RR * (0.6 + 0.9 * heat), 1.2), N_RED),
            P(hot_layer(RR * (0.3 + 0.75 * heat), 1.25), N_ORANGE),
            P(hot_layer(RR * (0.1 + 0.6 * heat), 1.3), N_YELLOW)], 625)
    # cracks glow and spread on "cracks"
    pc = keyed(lt, [(t_cracks - 0.05, 0), (t_cracks + 0.35, 1)], lambda x: x)
    if pc > 0:
        c, s_ = math.cos(rot - 0.2), math.sin(rot - 0.2)
        def to_w(u, v):
            return RX + (u * c - v * s_) * RR, RY + (u * s_ + v * c) * RR
        lines_o, lines_i = [], []
        for ci, cpts in enumerate(CRACKS):
            q = max(0.0, min(1.0, pc * 1.6 - ci * 0.2))
            if q <= 0: continue
            m = max(2, int(round(len(cpts) * q)))
            wp = [to_w(*p_) for p_ in cpts[:m]]
            lines_o.append(line(wp, 26)); lines_i.append(line(wp, 10))
        add(F, [P(multi(lines_o), N_YELLOW), P(multi(lines_i), N_WHITE)], 626)
    add(F, rock_face(RX + 30, RY + 10, RR * 0.85, 'grumpy', look=(-0.6, 0)), 627)
    if lt > t_cracks:      # sweat drop: the rock is having a bad day
        add(F, [P(ellipse(RX + 170, RY - 150 + ((lt - t_cracks) * 160) % 60, 16, 24), N_ICE)], 628)
    # thermometer pegs on "heat"
    lvl = keyed(lt, [(t_heat - 0.1, 0.2), (t_heat + 0.35, 1.0)])
    add(F, thermometer(930, 560, 0.8, lvl, screen=True), 630)
    if lt > t_heat + 0.3 and int(lt * 8) % 2 == 0:
        label(F, 631, 930, 270, "HOT!", 1.0, 64, N_RED)
    pk = pop(lt, t_cracks - 0.05, 0.3)
    label(F, 632, 450, 300, "CRACK!", pk if lt < t_crumbs + 0.1 else 0, 96, N_YELLOW, N_RED)
    if lt > t_crumbs - 0.08:
        label(F, 633, 830, 1180, "CRUMBS", pop(lt, t_crumbs - 0.08, 0.35), 48, N_ORANGE)
    sh = shake_at(lt, t_cracks, 18, 5)
    zoom = keyed(l2, [(0, 1.3), (0.5, 1.0), (D - t_cut, 1.06)])
    return Camera(keyed(l2, [(0, 600), (0.5, 540), (D - t_cut, 600)]) + sh, 880 + sh * 0.5, zoom), 'space2'


# ======================= 7. speed: 35 km/s, 30x a rifle bullet =======================
def s_speed(F, t, lt, sc, D):
    t_hit, t_at, t_30, t_five, t_km, t_sec, t_thats, t_30b, t_times, t_faster, t_rifle, t_bullet = (
        wt(sc, "hit"), wt(sc, "at"), wt(sc, "thirty"), wt(sc, "five"), wt(sc, "kilometers"), wt(sc, "second"),
        wt(sc, "That's"), wtn(sc, "thirty", 2), wt(sc, "times"), wt(sc, "faster"), wt(sc, "rifle"), wt(sc, "bullet"))
    t_cut = t_thats - 0.12
    if lt < t_cut:
        # ---- Earth ploughs through Phaethon's crumb stream (v1 'best' shot) + 35 KM/S counter
        add(F, starfield(t, 50, (-500, -400, 1600, 1800), seed=61), 700)
        ex = keyed(lt, [(0, 720), (t_cut, 500)], lambda x: x); ey, er = 900, 250
        rr = random.Random(9); pts = []
        for k in range(80):
            u = (rr.uniform(-0.2, 1.2) + lt * 0.12) % 1.4 - 0.2
            pts.append((lerp(-300, 1400, u) + rr.uniform(-130, 130), lerp(150, 1600, u) + rr.uniform(-130, 130)))
        add(F, rock_crumbs(t, pts, seed=3, size=(7, 13)), 701)
        add(F, planet_earth(ex, ey, er, t, night=0.5), 702)
        n = int(keyed(lt, [(0, 8), (t_hit, 22), (t_five, 34), (t_cut, 40)]))
        ru = random.Random(F.u * 13); streaks = []
        for k in range(n):
            a = ru.uniform(-1.35, 1.35); d = er * math.sqrt(ru.uniform(0.05, 0.95))
            x, y = ex + abs(math.cos(a)) * d + 8, ey + math.sin(a) * d
            streaks.append((x, y, -0.55, -0.83, ru.uniform(24, 60), ru.uniform(9, 15)))
        add(F, meteor_streaks(streaks), 703)
        # counter ticks up on "thirty", locks to 35 on "five"
        if lt > t_30 - 0.12:
            v = int(keyed(lt, [(t_30 - 0.12, 0), (t_30 + 0.12, 30), (t_five, 34)], lambda x: x))
            v = 35 if lt >= t_five else v
            pf = 1 + 0.35 * max(0, 1 - abs(lt - t_five - 0.08) / 0.2)
            label(F, 710, 540, 330, str(v), pf, 192, N_YELLOW, N_RED)
            if lt > t_five:
                fl = max(0, 1 - (lt - t_five) / 0.3)
                if fl > 0:
                    add(F, [P(star4(780, 300, 160 * fl), N_WHITE, screen=True)], 711)
            pk = pop(lt, t_km - 0.08, 0.35)
            label(F, 712, 540, 520, "KM/S", pk, 96, N_WHITE)
            if lt > t_sec - 0.05:
                label(F, 713, 540, 610, "EVERY SECOND", pop(lt, t_sec - 0.05, 0.3), 48, N_ICE)
        zoom = keyed(lt, [(0, 2.2), (0.85, 1.0), (t_cut - 0.25, 0.94), (t_cut, 0.94)])
        cx = keyed(lt, [(0, ex + 170), (0.85, 540), (t_cut - 0.22, 540), (t_cut, 1900)], lambda x: x * x * (3 - 2 * x))
        return Camera(cx, keyed(lt, [(0, ey), (0.85, 820), (D, 840)]), zoom), 'space'
    # ---- the race: a rifle bullet vs a meteor (the meteor laps it again and again)
    l2 = lt - t_cut
    add(F, starfield(t, 60, (-200, -200, 1300, 1700), seed=63), 720)
    # lane lines scrolling left (motion)
    lanes = []
    for y in (520, 760, 860, 1120):
        for k in range(14):
            x = (k * 110 - l2 * 300) % 1540 - 230
            lanes.append(rrect(x, y - 5, 60, 10, 0))
    add(F, [P(multi(lanes), N_PURPLE)], 721)
    race = max(0.0, lt - (t_thats + 0.15))
    bx = 150 + 65 * race                                          # bullet ~65 px/s
    my_ = 990
    mdist = 1960 * race                                           # meteor 30x faster -> laps the screen
    mx = (mdist % 1500) - 200
    lap = int(mdist // 1500)
    bb = 1 + 0.3 * max(0, 1 - abs(lt - t_bullet - 0.1) / 0.25)
    add(F, motion_lines(t, 1, 0, n=4, seed=5, speed=300, length=(30, 50), width=8, box=(bx - 160, 610, bx - 100, 670), screen=False), 722)
    add(F, bullet(bx, 640, 1.0 * bb), 723)
    if lap >= 1:
        add(F, rock_face(bx - 20, 642, 34, 'grumpy', look=(1, 0)), 724)
    if race > 0:
        add(F, meteor_streaks([(mx, my_, 1, 0, 620, 72)]), 725)
        add(F, space_rock(mx, my_, 30, rot=t * 6, seed=17, col=N_GREY), 726)
    else:
        add(F, space_rock(150, my_, 30, rot=t * 2, seed=17, col=N_GREY), 726)
    label(F, 730, 260, 560 - 18, "BULLET", 1.0 + 0.3 * (bb - 1) * 3, 48, N_YELLOW if bb > 1.05 else N_WHITE)
    label(F, 731, 260, 900, "METEOR", 1.0, 48, N_ORANGE)
    if lap >= 1:
        label(F, 732, 820, 900, "LAP %d" % (lap + 1), 1.0 + 0.3 * max(0, 1 - (mdist % 1500) / 300), 48, N_GREEN)
    p30 = pop(lt, t_30b - 0.08, 0.35)
    label(F, 733, 540, 270, "30x", p30, 144, N_YELLOW, N_RED)
    label(F, 734, 540, 400, "FASTER", pop(lt, t_faster - 0.08, 0.35), 72, N_WHITE)
    passing = min(abs(mx - bx), abs(mx - bx - 1500))
    sh = 8 * math.sin(t * 60) if passing < 160 and race > 0 else 0
    cx = keyed(l2, [(0, -1100), (0.2, 560), (D - t_cut, 520)], lambda x: 1 - (1 - x) ** 3)
    zoom = keyed(l2, [(0, 1.0), (D - t_cut, 1.08)])
    return Camera(cx + sh, 900 + sh * 0.4, zoom), 'space2'


# ======================= 8. payoff: back on the hill (loops to the hook) =======================
def s_payoff(F, t, lt, sc, D):
    t_night, t_dec, t_13, t_look, t_up, t_watch, t_rock, t_burn = (wt(sc, w) for w in
        ("night", "December", "thirteenth", "look", "up", "watch", "rock", "burn"))
    t_pov = t_look + 0.42
    if lt < t_pov:
        # ---- wide: figure lying on the hill, sky darkens, calendar, meteors start
        add(F, starfield(t, 30, (-300, -200, 1400, 1100), seed=21, size=(8, 14)), 800)
        dens = keyed(lt, [(0, 0.3), (t_night, 0.4), (t_dec, 1.0)])
        add(F, meteor_shower(t, 12, (-120, -60, 1150, 850), (1250, -350), seed=8, density=dens), 801)
        add(F, pine(985, 1262, 250, col=N_NIGHT, trunk=N_NIGHT) + pine(80, 1272, 200, col=N_NIGHT, trunk=N_NIGHT), 802)
        add(F, hill(540, 1195), 803)
        # life on the lower slope (kept below the caption line)
        add(F, fence(-80, 1160, 1560, h=105, step=140), 804)
        add(F, cabin(820, 1700, 0.95, t), 805)
        look = math.sin(t * 1.3) * 0.8
        add(F, cat_sitting(200, 1610, 0.8, t, look=look), 806)
        add(F, telescope(700, 1215, 0.95, ang=-1.05 + 0.05 * math.sin(t * 0.8)), 807)
        wave = ease((lt - t_look + 0.05) / 0.25)
        add(F, lying_person(300, 1205, 1.12, wave=wave, t=t), 808)
        pc = pop(lt, t_dec - 0.1, 0.4)
        if pc > 0.02:
            b13 = 1 + 0.22 * max(0, 1 - abs(lt - t_13 - 0.1) / 0.25)
            add(F, calendar_page(735, 500, 1.0 * pc * b13, rot=0.12 * math.sin(t * 3)), 809)
            if lt > t_13:
                fl = max(0, 1 - (lt - t_13) / 0.35)
                if fl > 0:
                    add(F, [P(star4(860, 380, 120 * fl), N_WHITE)], 810)
        bk = 'dusk' if lt < t_night - 0.05 else ('dusk2' if lt < t_night + 0.2 else 'night')
        push = keyed(lt, [(t_look - 0.05, 0), (t_pov, 1)], lambda x: x * x * x)
        cam = Camera(lerp(keyed(lt, [(0, 505), (t_look, 545)]), 330, push),
                     lerp(keyed(lt, [(0, 1010), (t_look, 985)]), 1060, push),
                     lerp(keyed(lt, [(0, 1.18), (t_look, 1.27)]), 3.6, push))
        return cam, bk
    # ---- POV: exactly the opening shot, waving at the rock; ends on the hook's first frame
    pov_sky(F, t)
    hero_fireball(F, lt, t_burn - 0.12)
    hero_fireball(F, lt, D - 0.35, gid=103)          # same fireball as frame 0 of the hook -> seamless loop
    b = lt - t_rock
    bump = math.exp(-b * 3.2) * min(1, b / 0.12) if b > 0 else 0
    fb = max(0, 1 - abs(lt - t_burn - 0.1) / 0.3)
    corner_rock(F, t, scale=1 + 1.0 * bump + 0.5 * fb, face=bump > 0.6)
    up = eout((lt - t_pov) / 0.3) * (1 - ease((lt - (D - 0.38)) / 0.3))
    hx = 800 + 70 * math.sin(t * 13); hy = lerp(2250, 1060, up)
    ex_, ey_ = lerp(1100, 960, up), lerp(2400, 1520, up)
    add(F, [P(line([(1200, 2300), (ex_, ey_), (hx + 40, hy + 80)], 120), N_PINK, screen=True, z=140),
            P(circle(hx, hy, 66), N_YELLOW, screen=True, z=150),
            P(ellipse(hx - 62, hy - 4, 26, 40, -0.4), N_YELLOW, screen=True, z=150)], 820)
    pov_ground(F, t)
    k = (lt - t_pov) / max(0.1, D - t_pov)
    return Camera(lerp(515, 540, ease(k)), lerp(990, 960, ease(k)), lerp(1.06, 1.0, ease(k))), 'night'


SCENES = {'hook': s_hook, 'meteor': s_meteor, 'comets': s_comets, 'trail': s_trail, 'asteroid': s_asteroid,
          'baked': s_baked, 'speed': s_speed, 'payoff': s_payoff}


def sfx(scenes, add_, lib):
    S = {s["beat"]: s for s in scenes}
    def at(beat, word, n=1): return S[beat]["start"] + wtn(S[beat], word, n)
    add_(lib["whoosh"], 0.0, 0.14)                              # meteor "shhwip" right at the start
    add_(lib["whoosh"], at("meteor", "atmosphere") - 0.1, 0.22)
    add_(lib["boom"], at("meteor", "burns"), 0.3)
    add_(lib["whoosh"], at("comets", "gas") - 0.05, 0.16)
    add_(lib["clink"], at("trail", "shower"), 0.16)
    add_(lib["boom"], at("asteroid", "asteroid") - 0.05, 0.28)
    add_(lib["whoosh"], at("asteroid", "Solid") - 0.15, 0.3)    # into the cockpit
    add_(lib["boom"], at("asteroid", "rock"), 0.22)             # ROCK stamp
    add_(lib["boom"], at("baked", "cracks"), 0.32)
    add_(lib["clink"], at("speed", "five"), 0.2)
    add_(lib["whoosh"], at("speed", "That's") - 0.15, 0.26)     # into the race
    add_(lib["clink"], at("payoff", "thirteenth") - 0.05, 0.18)
    add_(lib["whoosh"], at("payoff", "look") + 0.1, 0.22)
