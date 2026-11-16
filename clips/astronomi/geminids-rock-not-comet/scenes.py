"""Astronomi – The Geminids come from a rock, not a comet.
Animator: pixel80s ("80s arcade night sky"). POV on a hill -> space -> cockpit fly-by -> atmosphere -> Earth -> back
on the hill, ending in the exact POV of the first frame so the clip loops.
"""
from kit import *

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


# ---------------- 1. hook ----------------
def s_hook(F, t, lt, sc, D):
    t_rock, t_not, t_comet = wt(sc, "rock"), wt(sc, "not"), wt(sc, "comet")
    pov_sky(F, t)
    # hero fireball right through the middle of the first frame
    hf = (lt + 0.35) / 1.1
    if hf < 1:
        L = 720 * min(1, hf / 0.2) * (1 - max(0, (hf - 0.75) / 0.25))
        add(F, meteor_streaks([(lerp(980, 380, hf), lerp(200, 980, hf), -0.61, 0.79, L, 50)]), 102)
    # Phaethon: glowing in the corner from frame 0, jumps forward on "rock"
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


# ---------------- 2. comets = dirty snowballs ----------------
SUN = (130, 1010)
CP = ((1250, 120), (-250, 820), (1150, 1350))

def comet_path(s):
    a, b, c = CP
    return ((1 - s) ** 2 * a[0] + 2 * s * (1 - s) * b[0] + s * s * c[0],
            (1 - s) ** 2 * a[1] + 2 * s * (1 - s) * b[1] + s * s * c[1])

def s_comets(F, t, lt, sc, D):
    t_cm, t_snow, t_dusty, t_tr = wt(sc, "comets"), wt(sc, "snowballs"), wt(sc, "dusty"), wt(sc, "trails")
    add(F, starfield(t, 40, (-900, -500, 1900, 1900), seed=31), 200)
    add(F, sun(*SUN, 175, t), 201)
    s = keyed(lt, [(0, 0.06), (D, 0.6)], lambda x: x)
    cx, cy = comet_path(s)
    # sparkly dust trail left behind along the orbit
    rr = random.Random(8); groups = ([], [], [])
    k = 0
    for j in range(60):
        sj = s - 0.035 - j * 0.011
        x, y = comet_path(sj)
        x += rr.uniform(-28, 28); y += rr.uniform(-28, 28)
        sz = rr.uniform(10, 20) * (0.6 + 0.5 * abs(math.sin(t * 5 + j)))
        groups[j % 3].append(star4(x, y, sz * 1.4) if j % 4 == 0 else rrect(x - sz / 2, y - sz / 2, sz, sz, 0))
    for g, col in zip(groups, (N_ICE, N_WHITE, N_PINK)):
        add(F, [P(multi(g), col)], 202 + k); k += 1
    ax, ay = cx - SUN[0], cy - SUN[1]; al = math.hypot(ax, ay); ax, ay = ax / al, ay / al
    bump = 1 + 0.15 * (pop(lt, t_cm - 0.05, 0.3) - (1 if lt > t_cm - 0.05 else 0)) + 0.2 * max(0, 1 - abs(lt - t_snow - 0.1) / 0.2)
    add(F, comet(cx, cy, 70 * bump, (ax, ay), t, tail=400), 210)
    zoom = keyed(lt, [(0, 0.95), (t_cm, 1.08), (t_snow - 0.15, 1.12), (t_snow + 0.3, 1.65), (t_dusty - 0.05, 1.7),
                      (t_tr + 0.35, 0.78), (D, 0.74)])
    sx, sy = 560, keyed(lt, [(0, 760), (t_snow, 760), (t_snow + 0.3, 820), (t_dusty, 820), (t_tr + 0.3, 700)])
    return Camera(cx - (sx - 540) / zoom, cy - (sy - 960) / zoom, zoom), 'space'


# ---------------- 3. asteroid Phaethon (+ cockpit fly-by) ----------------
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
    t_gem, t_ast, t_pha, t_yep, t_space = (wt(sc, w) for w in ("Geminids", "asteroid", "Phaethon", "Yep", "space"))
    pov = lt >= t_yep - 0.06
    add(F, starfield(t, 60, (-700, -300, 4200, 1700), seed=41), 300)
    crumbs_along_orbit(F, t, 301)
    grow = 0.35 + 0.65 * pop(lt, t_ast - 0.12, 0.45)
    add(F, space_rock(AST[0], AST[1], 215 * grow, rot=t * 0.45, seed=7, face='grumpy',
                      look=(1, -0.2) if pov else (0, 0.3)), 310)
    if not pov:
        pg = pop(lt, t_gem - 0.05, 0.35)
        if 0.02 < pg and lt < t_pha - 0.08:
            add(F, [P(text(546, 306, 72 * pg, "GEMINIDS?", font=PIXFONT), N_VIOLET, screen=True),
                    P(text(540, 300, 72 * pg, "GEMINIDS?", font=PIXFONT), N_PINK, screen=True)], 320)
        pp = pop(lt, t_pha - 0.08, 0.35)
        if pp > 0.02:
            w, h = 700 * pp, 130 * pp
            add(F, [P(rrect(540 - w / 2 - 10, 300 - h / 2 - 10, w + 20, h + 20, 14), N_PINK, screen=True),
                    P(rrect(540 - w / 2, 300 - h / 2, w, h, 8), N_NIGHT, screen=True),
                    P(text(540, 302, 64 * pp, "PHAETHON", font=PIXFONT), N_YELLOW, screen=True)], 321)
        cx = keyed(lt, [(0, 2700), (t_ast - 0.08, AST[0])])
        shake = 16 * math.sin(lt * 70) * math.exp(-max(0, lt - t_ast) * 6) if lt > t_ast else 0
        zoom = keyed(lt, [(0, 0.9), (t_ast, 1.0), (t_pha, 1.0), (t_yep - 0.1, 1.12)])
        return Camera(cx + shake, orbit_y(cx) + 60 + shake * 0.4, zoom), 'space'
    # POV: cockpit fly-by, Phaethon slides past the window
    lp = lt - (t_yep - 0.06)
    add(F, speed_lines(t), 330)
    add(F, cockpit(t), 340)
    if lt > t_space - 0.05 and int(lt * 8) % 2 == 0:
        add(F, [P(text(540, 1617, 64, "ROCK!", font=PIXFONT), N_RED, screen=True, z=230)], 341)
    elif lt <= t_space - 0.05:
        add(F, [P(circle(540 + 120 * math.cos(t * 5), 1615 + 40 * math.sin(t * 5), 14), N_GREEN, screen=True, z=230)], 341)
    k = lp / max(0.1, D - (t_yep - 0.06))
    zoom = lerp(1.45, 1.95, k)
    return Camera(lerp(250, 800, k), AST[1] + 40 + 10 * math.sin(t * 9), zoom), 'space'


# ---------------- 4. rock burns brighter than comet dust ----------------
EARTH_C = (540, 3800)

def dust_puff(x, y, r, face=True):
    pcs = [P(multi([circle(x + dx * r, y + dy * r, rr_ * r) for dx, dy, rr_ in
                    ((-0.5, 0.1, 0.6), (0.45, 0.15, 0.62), (0, -0.35, 0.7), (0, 0.3, 0.7))]), N_ICE)]
    pcs.append(P(circle(x - 0.2 * r, y - 0.3 * r, 0.3 * r), N_WHITE))
    if face and r > 30:
        pcs += rock_face(x, y + r * 0.05, r * 0.95, 'happy')
    return pcs

def s_bright(F, t, lt, sc, D):
    t_tough, t_comet, t_so, t_burn, t_bright = (wt(sc, w) for w in ("tougher", "comet", "so", "burn", "bright"))
    add(F, starfield(t, 40, (-200, -200, 1300, 950), seed=51), 400)
    add(F, [P(circle(*EARTH_C, 2865), N_CYAN), P(circle(*EARTH_C, 2845), N_BLUE), P(circle(*EARTH_C, 2600), N_DGREEN)], 401)
    rr = random.Random(3)
    add(F, [P(multi([rrect(rr.uniform(-200, 1300), 1240 + rr.uniform(0, 500), 12, 12, 0) for _ in range(40)]), N_YELLOW)], 402)
    # labels + toughness meters
    add(F, [P(text(290, 215, 60, "DUST", font=PIXFONT), N_ICE), P(text(790, 215, 60, "ROCK", font=PIXFONT), N_YELLOW)], 410)
    add(F, meter(120, 590, 5, keyed(lt, [(t_comet, 0), (t_comet + 0.25, 1)], lambda x: x), on=N_RED), 411)
    add(F, meter(620, 590, 5, keyed(lt, [(t_tough - 0.1, 0), (t_tough + 0.45, 5)], lambda x: x), on=N_GREEN), 412)
    # --- the dust speck ---
    pd = pop(lt, t_comet - 0.08, 0.35)
    fall = lambda t0, dur: max(0.0, min(1.0, (lt - t0) / dur)) ** 2
    fd = fall(t_so, 0.5)
    dx, dy = lerp(290, 235, fd), lerp(410, 975, fd)
    if fd < 1 and pd > 0.02:
        wob = 1 + 0.06 * math.sin(t * 9)
        add(F, dust_puff(dx, dy, 48 * pd * wob * (1 - 0.5 * fd), face=fd < 0.4), 420)
    elif fd >= 1:
        ft = lt - (t_so + 0.5)          # fizzles: short pathetic streak, then a few grey sparks
        if ft < 0.3:
            k = 1 - ft / 0.3
            add(F, meteor_streaks([(235 - 10 * ft, 975 + 80 * ft, -0.1, 0.99, 110 * k, 18 * k)]), 421)
        elif ft < 0.7:
            add(F, [P(multi([rrect(235 + j * 22 - 33, 1010 + (ft - 0.3) * 120 + (j % 2) * 18, 10, 10, 0) for j in range(4)]), N_GREY)], 421)
    # --- the rock crumb ---
    pr = pop(lt, -0.05, 0.35)
    fr = fall(t_so, t_burn - t_so)
    deep = keyed(lt, [(t_burn, 0), (D, 1)], lambda x: x)
    rx, ry = lerp(790, 712, fr) - 30 * deep, lerp(410, 1000, fr) + 140 * deep
    ddx, ddy = -0.13, 0.99
    if lt > t_burn - 0.05:
        L = keyed(lt, [(t_burn - 0.05, 60), (t_bright, 700), (D, 950)])
        W = keyed(lt, [(t_burn - 0.05, 30), (t_bright - 0.1, 50), (t_bright + 0.05, 92), (D, 80)])
        add(F, meteor_streaks([(rx, ry, ddx, ddy, L, W)]), 430)
        fl = max(0.0, 1 - abs(lt - t_bright - 0.06) / 0.25)
        if fl > 0:
            add(F, [P(star4(rx, ry, 330 * fl), N_WHITE, z=60), P(circle(rx, ry, 120 * fl), N_YELLOW, z=55)], 431)
    add(F, space_rock(rx, ry, 70 * pr, rot=t * 2, seed=17, face='grumpy' if fr < 0.6 else None), 432)
    shake = 14 * math.sin(lt * 80) * math.exp(-max(0, lt - t_bright) * 5) if lt > t_bright else 0
    zoom = keyed(lt, [(0, 1.08), (t_so, 1.02), (t_burn, 0.95), (D, 1.0)])
    cy = keyed(lt, [(0, 700), (t_so, 720), (t_burn, 820), (D, 860)])
    return Camera(540 + shake, cy + shake * 0.5, zoom), 'space2'


# ---------------- 5. one of the best showers of the year ----------------
def s_best(F, t, lt, sc, D):
    t_best = wt(sc, "best")
    add(F, starfield(t, 50, (-500, -400, 1600, 1800), seed=61), 500)
    ex = keyed(lt, [(0, 720), (D, 520)], lambda x: x); ey, er = 860, 250
    # the rocky debris stream Earth is ploughing through
    rr = random.Random(9); pts = []
    for k in range(80):
        u = rr.uniform(-0.2, 1.2) + lt * 0.04
        pts.append((lerp(-300, 1400, u) + rr.uniform(-130, 130), lerp(150, 1500, u) + rr.uniform(-130, 130)))
    add(F, rock_crumbs(t, pts, seed=3, size=(7, 13)), 501)
    add(F, planet_earth(ex, ey, er, t, night=0.5), 502)
    # night side lights up with meteors
    n = int(keyed(lt, [(0, 8), (t_best, 30), (D, 36)]))
    ru = random.Random(F.u * 13); streaks = []
    for k in range(n):
        a = ru.uniform(-1.35, 1.35); d = er * math.sqrt(ru.uniform(0.05, 0.95))
        x, y = ex + abs(math.cos(a)) * d + 8, ey + math.sin(a) * d
        streaks.append((x, y, -0.55, -0.83, ru.uniform(24, 60), ru.uniform(9, 15)))
    add(F, meteor_streaks(streaks), 503)
    pt = pop(lt, t_best - 0.1, 0.4)
    if pt > 0.02:
        add(F, trophy(540, 320, 1.35 * pt), 510)
        sp = [star4(540 + math.cos(k * 1.05 + t * 2) * 280 * pt, 340 + math.sin(k * 1.05 + t * 2) * 190 * pt, 30 * (1 + 0.4 * math.sin(t * 9 + k)))
              for k in range(6)]
        add(F, [P(multi(sp), N_WHITE)], 511)
    zoom = keyed(lt, [(0, 2.2), (0.85, 1.0), (D, 0.94)])
    return Camera(keyed(lt, [(0, ex + 170), (0.85, 540)]), keyed(lt, [(0, ey), (0.85, 780), (D, 800)]), zoom), 'space'


# ---------------- 6. payoff: back on the hill ----------------
def s_payoff(F, t, lt, sc, D):
    t_moon, t_sliver, t_so, t_13, t_look, t_wave, t_rock = (wt(sc, w) for w in
                                                            ("Moon", "sliver", "So", "thirteenth", "look", "wave", "rock"))
    t_pov = t_look + 0.45
    if lt < t_pov:
        # ---- wide: figure lying on the hill, crescent Moon sets, calendar, meteors start ----
        add(F, starfield(t, 30, (-300, -200, 1400, 1100), seed=21, size=(8, 14)), 600)
        dens = keyed(lt, [(0, 0.25), (t_so - 0.1, 0.3), (t_so + 0.5, 1.0)])
        add(F, meteor_shower(t, 11, (-120, -60, 1150, 850), (1250, -350), seed=8, density=dens), 601)
        mp = pop(lt, t_moon - 0.08, 0.35); mb = 1 + 0.25 * max(0, 1 - abs(lt - t_moon - 0.1) / 0.3)
        my = keyed(lt, [(0, 1000), (t_sliver + 0.15, 990), (t_so + 0.25, 1330)])
        lit = keyed(lt, [(0, 0.5), (t_sliver - 0.15, 0.5), (t_sliver + 0.25, 0.16)])
        add(F, crescent(790, my, 78 * mb, lit=lit, ang=0.8), 602)
        add(F, pine(985, 1262, 250, col=N_NIGHT, trunk=N_NIGHT) + pine(80, 1272, 200, col=N_NIGHT, trunk=N_NIGHT), 606)
        add(F, hill(540, 1195), 603)
        wave = ease((lt - t_look + 0.05) / 0.25)
        add(F, lying_person(300, 1205, 1.12, wave=wave, t=t), 604)
        pc = pop(lt, t_13 - 0.1, 0.4)
        if pc > 0.02:
            add(F, calendar_page(735, 500, 1.0 * pc, rot=0.12 * math.sin(t * 3)), 605)
        bk = 'dusk' if lt < t_sliver + 0.35 else ('dusk2' if lt < t_so + 0.1 else 'night')
        push = keyed(lt, [(t_look - 0.05, 0), (t_pov, 1)], lambda x: x * x * x)
        cam = Camera(lerp(keyed(lt, [(0, 505), (t_look, 545)]), 330, push),
                     lerp(keyed(lt, [(0, 1010), (t_look, 985)]), 1060, push),
                     lerp(keyed(lt, [(0, 1.18), (t_look, 1.27)]), 3.6, push))
        return cam, bk
    # ---- POV: exactly the opening shot, now waving at the rock ----
    pov_sky(F, t)
    b = lt - t_rock
    bump = math.exp(-b * 3.2) * min(1, b / 0.12) if b > 0 else 0
    corner_rock(F, t, scale=1 + 1.0 * bump, face=bump > 0.6)
    up = eout((lt - t_pov) / 0.3) * (1 - ease((lt - (D - 0.38)) / 0.3))
    hx = 800 + 70 * math.sin(t * 13); hy = lerp(2250, 1060, up)
    ex_, ey_ = lerp(1100, 960, up), lerp(2400, 1520, up)
    add(F, [P(line([(1200, 2300), (ex_, ey_), (hx + 40, hy + 80)], 120), N_PINK, screen=True, z=140),
            P(circle(hx, hy, 66), N_YELLOW, screen=True, z=150),
            P(ellipse(hx - 62, hy - 4, 26, 40, -0.4), N_YELLOW, screen=True, z=150)], 620)
    pov_ground(F, t)
    k = (lt - t_pov) / max(0.1, D - t_pov)
    return Camera(lerp(515, 540, ease(k)), lerp(990, 960, ease(k)), lerp(1.06, 1.0, ease(k))), 'night'


SCENES = {'hook': s_hook, 'comets': s_comets, 'asteroid': s_asteroid, 'bright': s_bright, 'best': s_best,
          'payoff': s_payoff}


def sfx(scenes, add_, lib):
    S = {s["beat"]: s for s in scenes}
    def at(beat, word): return S[beat]["start"] + wt(S[beat], word)
    add_(lib["whoosh"], 0.0, 0.14)                          # meteor "shhwip" right at the start
    add_(lib["boom"], at("asteroid", "asteroid") - 0.05, 0.28)
    add_(lib["whoosh"], at("asteroid", "Yep") - 0.1, 0.3)   # cockpit fly-by
    add_(lib["boom"], at("bright", "bright"), 0.35)
    add_(lib["clink"], at("best", "best") - 0.05, 0.18)
    add_(lib["clink"], at("payoff", "thirteenth") - 0.05, 0.18)
    add_(lib["whoosh"], at("payoff", "look") + 0.1, 0.22)
