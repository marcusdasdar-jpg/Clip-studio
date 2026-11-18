"""Pixel Explains – Voyager 1 has the worst ping in history (48 h round trip).
Animator: pixel80s "deep-space netcode". The whole clip is an online game with terrible connection: a generic HUD
(signal bars + PING counter) sits at the top in every space shot and counts along the signal's trip.
ONE world, the camera rides the signal: probe (hook) -> 1977 launch replay -> Earth->probe map -> Earth + lap ring ->
race track Earth->Moon->Sun -> zoom out to the far probe -> chat window (command/reply) -> chase cam -> a teen's
lagging game -> push through the window back to the hook's exact frame 0 (loop).
No logos, no insignia, no real game UI: the probe is a generic 1977-style sprite, mission control is a generic desk.
"""
from kit import *

HOOK_P = (540, 810)          # probe (dish centre) in the hook / loop-end frame
HOOK_S = 0.95


def BACKDROPS():
    return {
        'space': clean_gradient('#0B0A1F', '#1D1846', stars=170, seed=3),
        'space2': clean_gradient('#0B0A1F', '#3A2A7A', stars=150, seed=11),
        'deep': clean_gradient('#0B0A1F', '#0B0A1F', stars=120, seed=5),
        'launch': clean_gradient('#0B0A1F', '#3A2A7A', stars=60, seed=8),
        'room': clean_gradient('#1D1846', '#3A2A7A', stars=0),
    }


# ---------------------------------------------------------------- helpers
def add(F, pcs, gid):
    F.add(pcs, gid, amp=0)          # pixel look: no clay jitter


def lerp(a, b, k):
    return a + (b - a) * k


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def wtn(sc, word, n=1):
    k = 0
    for w in sc["words"]:
        if w["w"].strip(",.?!:").lower() == word.lower():
            k += 1
            if k == n:
                return w["s"] - sc["start"]
    return 0.0


def scr(cam, x, y):
    return 540 + (x - cam.cx) * cam.zoom, 960 + (y - cam.cy) * cam.zoom


def label(F, gid, x, y, s, p=1.0, size=48, col=N_YELLOW, shadow=N_INK):
    if p <= 0.02: return
    add(F, [P(text(x + 6, y + 6, size * p, s, font=PIXFONT), shadow, screen=True),
            P(text(x, y, size * p, s, font=PIXFONT), col, screen=True)], gid)


def arrow(F, gid, a, b, p=1.0, col=N_YELLOW, w=10):
    if p <= 0.02: return
    bx, by = lerp(a[0], b[0], min(1, p)), lerp(a[1], b[1], min(1, p))
    add(F, [P(multi([line([a, (bx, by)], w), rrect(bx - w, by - w, 2 * w, 2 * w, 0)]), col, screen=True)], gid)


def shake_at(lt, t0, amp=16, decay=6, freq=70):
    return amp * math.sin(lt * freq) * math.exp(-max(0, lt - t0) * decay) if lt > t0 else 0.0


def bump(lt, t0, dur=0.3, amt=0.25):
    if lt < t0 or lt > t0 + dur: return 1.0
    x = (lt - t0) / dur
    return 1 + amt * math.sin(x * math.pi)


def blink(t, hz=4):
    return int(t * hz * 2) % 2 == 0


def plate(F, gid, x, y, w, h, txt, p=1.0, size=64, border=N_PINK, fill=N_NIGHT, col=N_YELLOW):
    """Arcade name plate / banner (screen space)."""
    if p <= 0.02: return
    w, h = w * p, h * p
    add(F, [P(rrect(x - w / 2 - 10, y - h / 2 - 10, w + 20, h + 20, 14), border, screen=True),
            P(rrect(x - w / 2, y - h / 2, w, h, 8), fill, screen=True),
            P(text(x, y + 2, size * p, txt, font=PIXFONT), col, screen=True)], gid)


def fmt(v):
    v = int(max(0, v))
    return "%02d:%02d:%02d" % (v // 3600, (v // 60) % 60, v % 60)


def ping_col(v):
    return N_GREEN if v < 1.5 else (N_YELLOW if v < 3600 else N_RED)


def hud(F, t, v, bars=1, flash=0.0, dx=0.0, dy=0.0, bar_blink=True, gid=900):
    """The recurring top HUD: [signal bars] PING [HH:MM:SS]. Panel y 125..235 (clear of overlay + captions)."""
    col = ping_col(v)
    border = N_RED if flash > 0.5 else N_VIOLET
    add(F, hud_panel(60 + dx, 125 + dy, 960, 110, border=border), gid)
    lvl = bars if (not bar_blink or bars > 1 or blink(t, 2.5)) else 0
    bc = N_GREEN if bars >= 3 else (N_YELLOW if bars == 2 else N_RED)
    add(F, signal_bars(95 + dx, 215 + dy, lvl, s=0.85, on=bc), gid + 1)
    label(F, gid + 2, 315 + dx, 182 + dy, "PING", 1.0, 48, N_WHITE)
    label(F, gid + 3, 728 + dx, 182 + dy, fmt(v), 1.0, 64, col)


def packet(F, gid, x, y, s, rot=0.0, t=0.0, col=N_YELLOW, flap=N_ORANGE, trail=0.0, screen=False):
    """The message sprite + a short motion trail behind it (trail = length in px, along -rot)."""
    if trail > 4:
        dx, dy = math.cos(rot), math.sin(rot)
        add(F, [P(line([(x - dx * 60 * s, y - dy * 60 * s), (x - dx * (60 * s + trail), y - dy * (60 * s + trail))], 34 * s), N_ORANGE, screen=screen),
                P(line([(x - dx * 60 * s, y - dy * 60 * s), (x - dx * (60 * s + trail * 0.55), y - dy * (60 * s + trail * 0.55))], 18 * s), N_WHITE, screen=screen)], gid)
    add(F, data_packet(x, y, s, rot, col=col, flap=flap, t=t, screen=screen), gid + 1)


# ======================= shared: the hook frame (also the loop's last frames) =======================
def probe_shot(F, t, u, sh=(0.0, 0.0), lag=0.0, err=0.0, gid=100):
    """Everything in the hook composition, driven by u (= hook local time; the loop uses u = lt - D -> 0 at its end)."""
    add(F, starfield(u, 34, (-300, -100, 1400, 2000), seed=21, size=(8, 14)), gid)
    px = HOOK_P[0] + 14 * math.sin(u * 0.9)
    py = HOOK_P[1] + 10 * math.sin(u * 1.3 + 0.4)
    add(F, radio_rings(px - 30, py + 10, u, ang=2.75, spread=0.8, r0=200, r1=600, period=1.4, w=14, col=N_YELLOW), gid + 1)
    add(F, space_probe(px, py, HOOK_S, rot=-0.14 + 0.06 * math.sin(u * 0.8), t=u), gid + 2)
    # CONNECTING... + a stuck loading bar
    by = 1185
    add(F, [P(text(510 + 6, by - 72 + 6, 48, "CONNECTING", font=PIXFONT), N_INK, screen=True),
            P(text(510, by - 72, 48, "CONNECTING", font=PIXFONT), N_RED if err > 0.5 else N_WHITE, screen=True)], gid + 3)
    nd = int((u % 1.2) / 0.3)
    if nd:
        add(F, [P(multi([rrect(762 + k * 30, by - 60, 12, 12, 0) for k in range(nd)]), N_WHITE, screen=True)], gid + 4)
    p = 0.12 + 0.03 * math.sin(u * 2.3) + 0.02 * (u % 0.6 > 0.3)
    add(F, loading_bar(290, by - 20, 500, 46, p, col=N_RED if err > 0.5 else N_GREEN, segs=12, screen=True), gid + 5)



# ======================= 1. hook =======================
def s_hook(F, t, lt, sc, D):
    t_ping, t_two, t_days = wt(sc, "ping"), wt(sc, "Two"), wt(sc, "days")
    err = 1.0 if lt > t_two else 0.0
    probe_shot(F, t, lt, err=err)
    sh = shake_at(lt, t_two, 14, 4)
    v = 48 * 3600 + (int(lt / 1.0) if lt > 1.0 else 0)
    fl = 1.0 if (abs(lt - t_ping - 0.1) < 0.15 or (lt > t_two and blink(lt, 3))) else 0.0
    hud(F, t, v, bars=1, flash=fl, dx=sh, dy=sh * 0.4)
    ps = keyed(lt, [(t_two - 0.06, 0), (t_two + 0.08, 1)], lambda x: x * x)
    if ps > 0:
        add(F, stamp(380, 600, lerp(1.6, 0.8, ps) * bump(lt, t_days, 0.3, 0.12), "LAG", rot=-0.16, screen=True), 150)
    cam = Camera(keyed(lt, [(0, 540), (D, 548)]) + sh * 0.3, keyed(lt, [(0, 960), (D, 948)]), keyed(lt, [(0, 1.0), (D, 1.1)]))
    return cam, 'space'


# ======================= 2. voyager: 1977 replay -> the record map =======================
EARTH_M = (165, 920)
PROBE_M = (870, 920)

def s_voyager(F, t, lt, sc, D):
    t_voy, t_launch, t_19, t_seven, t_this, t_first, t_one, t_light, t_day = (
        wt(sc, "Voyager"), wt(sc, "launched"), wt(sc, "nineteen"), wt(sc, "seven"), wt(sc, "This"),
        wt(sc, "first"), wtn(sc, "one", 1), wt(sc, "light"), wt(sc, "day"))
    t_cut = t_this - 0.1
    if lt < t_cut:
        # ---- REPLAY 1977: generic rocket on a pad, lifts off on "launched"
        lift = 1500 * max(0.0, lt - t_launch - 0.15) ** 2
        cam = Camera(560 + 6 * math.sin(lt * 30) * (t_launch < lt < t_launch + 0.6), 990 - 0.85 * lift, keyed(lt, [(0, 1.08), (t_cut, 1.0)]))
        add(F, starfield(t, 16, (-200, -2400, 1300, 700), seed=12, size=(6, 10)), 200)
        add(F, [P(rrect(-400, 1000, 1900, 240, 0), N_VIOLET), P(rrect(-400, 1110, 1900, 130, 0), N_PINK),
                P(circle(820, 1240, 150), N_ORANGE), P(circle(820, 1240, 110), N_YELLOW)], 199)
        add(F, [P(rrect(-400, 1240, 1900, 900, 0), N_NIGHT), P(rrect(-400, 1240, 1900, 24, 0), N_PURPLE)], 201)
        # launch tower (lattice)
        tw = [rrect(250, 560, 26, 690, 0), rrect(340, 560, 26, 690, 0)] + \
             [line([(263, 600 + k * 90), (353, 650 + k * 90)], 10) for k in range(7)] + [rrect(340, 760, 200, 22, 0), rrect(340, 980, 200, 22, 0)]
        add(F, [P(multi(tw), N_GREY)], 202)
        fl = clamp((lt - t_launch + 0.05) / 0.2)
        add(F, rocket(620, 1180 - lift, 0.8, t, flame=fl), 203)
        # smoke puffs at the pad
        if lt > t_launch:
            rr = random.Random(3); g1, g2 = [], []
            for k in range(16):
                a = lt - t_launch
                sx = 620 + rr.uniform(-1, 1) * (80 + 420 * a); sy = 1220 - rr.uniform(0, 1) * 120 * a
                rad = (30 + 90 * min(1, a)) * rr.uniform(0.6, 1.1)
                (g1 if k % 2 else g2).append(circle(sx, sy, rad))
            add(F, [P(multi(g1), N_WHITE), P(multi(g2), N_ICE)], 204)
        add(F, [P(rrect(470, 1180, 300, 60, 0), N_GREY)], 205)
        if blink(lt, 1.5):
            label(F, 210, 250, 180, "<< REPLAY", 1.0, 48, N_WHITE)
        pv = pop(lt, t_voy - 0.08, 0.35)
        plate(F, 211, 540, 330, 640, 120, "VOYAGER 1", pv, 64)
        p77 = pop(lt, t_19 - 0.08, 0.35) * bump(lt, t_seven, 0.3, 0.25)
        label(F, 212, 540, 520, "1977", p77, 144, N_YELLOW, N_RED)
        return cam, 'launch'
    # ---- the record map: Earth ... dotted line ... probe
    l2 = lt - t_cut
    z = keyed(l2, [(0, 3.2), (0.75, 1.0), (D - t_cut, 1.05)], eout)
    cx = keyed(l2, [(0, PROBE_M[0]), (0.75, 540), (D - t_cut, 545)], eout)
    cam = Camera(cx, keyed(l2, [(0, PROBE_M[1]), (0.75, 940)], eout), z)
    add(F, starfield(t, 40, (-300, 200, 1400, 1700), seed=31), 220)
    add(F, ringed_planet(560, 1120, 46, col=N_ORANGE, band=N_BROWN, ring=N_YELLOW), 221)
    add(F, planet_earth(*EARTH_M, 92, t, night=0.4), 222)
    pts = [(EARTH_M[0] + 105, EARTH_M[1]), (PROBE_M[0] - 120, PROBE_M[1])]
    add(F, dotted(pts, 36, 12, N_VIOLET, phase=t * 40), 223)
    fill = keyed(lt, [(t_light - 0.1, 0), (t_day + 0.25, 1)], lambda x: x)
    if fill > 0:
        add(F, [P(line([pts[0], (lerp(pts[0][0], pts[1][0], fill), pts[0][1])], 14), N_YELLOW)], 224)
    add(F, space_probe(*PROBE_M, 0.4, rot=-0.15 + 0.05 * math.sin(t), t=t), 225)
    pf = pop(lt, t_day - 0.05, 0.35)
    if pf > 0.02:
        add(F, checkered_flag(PROBE_M[0] + 40, PROBE_M[1] - 60, 0.75 * pf, t), 226)
    pl = pop(lt, t_light - 0.08, 0.35)
    label(F, 230, 500, scr(cam, 0, 830)[1], "1 LIGHT-DAY", pl, 48, N_YELLOW)
    # "first" -> NEW RECORD! (blinks)
    pr = pop(lt, t_first - 0.08, 0.35)
    if pr > 0.02 and (lt < t_first + 0.5 or blink(lt, 2.5)):
        plate(F, 231, 540, 400, 760, 130, "NEW RECORD!", pr, 64, border=N_YELLOW, fill=N_RED, col=N_WHITE)
    if pr > 0.02:
        fl = max(0, 1 - (lt - t_first) / 0.35)
        if fl > 0:
            add(F, [P(star4(160, 360, 110 * fl), N_WHITE, screen=True), P(star4(920, 440, 90 * fl), N_YELLOW, screen=True)], 232)
    sx, sy = scr(cam, *EARTH_M)
    label(F, 233, sx + 10, sy + 150, "EARTH", pop(lt, t_cut + 0.6, 0.3), 48, N_CYAN)
    hud(F, t, 24 * 3600, bars=1, bar_blink=True)
    return cam, 'space'


# ======================= 3. lightspeed: 186,000 mi/s = 7.5 laps in 1 s =======================
EC = (540, 1150); ER = 330
RX, RY, RT = 480, 145, -0.18           # lap ring around Earth (world)

def ring_pt(th):
    x, y = RX * math.cos(th), RY * math.sin(th)
    c, s = math.cos(RT), math.sin(RT)
    return EC[0] + x * c - y * s, EC[1] + x * s + y * c


def s_lightspeed(F, t, lt, sc, D):
    t_radio, t_speed, t_light, t_one, t_six, t_thou, t_miles, t_every, t_second, t_thats, t_seven, t_laps = (
        wt(sc, "Radio"), wt(sc, "speed"), wt(sc, "light"), wt(sc, "one"), wt(sc, "six"), wt(sc, "thousand"),
        wt(sc, "miles"), wt(sc, "every"), wt(sc, "second"), wt(sc, "That's"), wt(sc, "seven"), wt(sc, "laps"))
    t0_lap = t_seven - 0.05; t1_lap = t0_lap + 1.0
    k = keyed(lt, [(t_radio + 0.1, 0), (t_radio + 0.7, 1)])
    z = lerp(1.55, 0.7, k) * (1 + 0.04 * (lt / D))
    cam = Camera(lerp(600, 540, k), lerp(830, EC[1] - 110 / 0.7, k), z)
    add(F, starfield(t, 60, (-700, -900, 1800, 2200), seed=41), 300)
    if t_light - 0.05 < lt < t_thats:
        add(F, motion_lines(t, -1, 0.15, n=14, seed=6, speed=2600, col=N_ICE), 301)
    # lap ring: back half (behind Earth)
    lap = clamp((lt - t0_lap) / (t1_lap - t0_lap))
    th = -math.pi / 2 + lap * 7.5 * 2 * math.pi
    def trail_pts(front):
        out, seg = [], []
        for q in range(40):
            a = th - q * (2 * math.pi * 0.6) / 39
            p = ring_pt(a)
            if (math.sin(a) > 0) == front: seg.append(p)
            elif seg: out.append(seg); seg = []
        if seg: out.append(seg)
        return [line(s_, 30) for s_ in out if len(s_) > 1]
    on_ring = t0_lap - 0.25 < lt < t1_lap + 0.05
    if lt > t_thats - 0.1:
        add(F, dotted([ring_pt(a * 2 * math.pi / 80) for a in range(81)], 40, 12, N_VIOLET, phase=t * 60), 302)
    if on_ring and 0 < lap < 1:
        b = trail_pts(False)
        if b: add(F, [P(multi(b), N_ORANGE)], 303)
    add(F, planet_earth(*EC, ER, t, night=0.35), 304)
    add(F, ground_dish(EC[0] + 20, EC[1] - ER + 8, 0.7, ang=-1.05 + 0.05 * math.sin(t * 2)), 305)
    if lt < t_radio - 0.02:
        add(F, radio_rings(EC[0] + 60, EC[1] - ER - 80, t, ang=-1.05, spread=0.6, r0=60, r1=260, period=0.9, w=10), 306)
    if on_ring and 0 < lap < 1:
        f = trail_pts(True)
        if f: add(F, [P(multi(f), N_YELLOW)], 307)
    # the packet: out of the dish on "Radio" -> gone off-screen -> back on "That's" -> 7.5 laps -> off to the right
    if t_radio - 0.05 < lt < t_radio + 1.1:
        f_ = clamp((lt - t_radio + 0.05) / 1.15)
        x0, y0 = EC[0] + 70, EC[1] - ER - 110
        packet(F, 310, x0 + 1100 * f_ ** 1.6, y0 - 1300 * f_ ** 1.6, 0.55, rot=-0.87, t=t, trail=260 * min(1, f_ * 4))
    elif t_thats - 0.1 < lt < t0_lap:
        f_ = clamp((lt - (t_thats - 0.1)) / (t0_lap - t_thats + 0.1))
        p1 = ring_pt(-math.pi / 2)
        packet(F, 310, lerp(1500, p1[0], eout(f_)), lerp(560, p1[1], eout(f_)), 0.75, rot=math.pi, t=t, trail=260)
    elif t0_lap <= lt < t1_lap:
        x, y = ring_pt(th)
        tx, ty = -RX * math.sin(th), RY * math.cos(th)
        c, s_ = math.cos(RT), math.sin(RT)
        rot = math.atan2(tx * s_ + ty * c, tx * c - ty * s_)
        if math.sin(th) > 0 or True:
            packet(F, 310, x, y, 0.75, rot=rot, t=t)
    elif lt >= t1_lap:
        f_ = clamp((lt - t1_lap) / 0.4)
        p1 = ring_pt(-math.pi / 2 + 7.5 * 2 * math.pi)
        packet(F, 310, lerp(p1[0], 1700, f_ ** 1.5), lerp(p1[1], 1500, f_ ** 1.5), 0.75, rot=0.6, t=t, trail=300)
    # ---- labels
    if lt < t_thats - 0.08:
        if lt < t_speed - 0.08:
            label(F, 319, 330, 330, "RADIO SIGNAL", pop(lt, t_radio - 0.05, 0.35), 48, N_YELLOW)
        label(F, 320, 540, 330, "SPEED OF LIGHT", pop(lt, t_speed - 0.08, 0.35), 48, N_ICE)
        if lt > t_one - 0.1:
            n = int(keyed(lt, [(t_one - 0.1, 0), (t_thou, 186000)], lambda x: x)) if lt < t_thou else 186000
            n = n // 1000 * 1000 if lt < t_thou else 186000
            pb = 1 + 0.3 * max(0, 1 - abs(lt - t_miles - 0.08) / 0.2)
            label(F, 321, 540, 450, "{:,}".format(n), pb, 96, N_YELLOW, N_RED)
        label(F, 322, 540, 565, "MILES", pop(lt, t_miles - 0.08, 0.3), 64, N_WHITE)
        label(F, 323, 540, 650, "EVERY SECOND", pop(lt, t_second - 0.12, 0.3), 48, N_ICE)
    else:
        laps = 7.5 * lap
        pl = pop(lt, t_seven - 0.15, 0.3) * bump(lt, t_laps, 0.3, 0.2)
        label(F, 324, 540, 350, "LAP %.1f" % laps, pl, 96, N_YELLOW, N_RED)
        label(F, 325, 540, 480, "TIME %.1f S" % lap, pl, 64, N_WHITE)
        if lap >= 1 and blink(lt, 3):
            label(F, 326, 540, 590, "7.5 LAPS = 1 SEC", 1.0, 48, N_GREEN)
    v = 1.0 if lt >= t1_lap else 0.0
    hud(F, t, v, bars=4, bar_blink=False)
    return cam, 'space'


# ======================= 4. moonsun: race checkpoints, Moon 1.3 s, Sun 8 min 20 s =======================
E_X, MOON_X, SUN_X, TRACK_Y = 100, 760, 3900, 960
E_R, MOON_R, SUN_R = 110, 46, 400

def track(F, t, cam, gid, x0, x1, y):
    step, size = 44 / cam.zoom, 12 / cam.zoom
    add(F, dotted([(x0, y), (x1, y)], step, size, N_VIOLET, phase=t * 50 / cam.zoom), gid)


def s_moonsun(F, t, lt, sc, D):
    t_moon, t_second, t_sun, t_eight, t_min = (wt(sc, w) for w in ("Moon", "second", "Sun", "eight", "minutes"))
    t_from = wtn(sc, "from", 2)
    k = keyed(lt, [(t_second + 0.15, 0), (t_sun + 0.2, 1)], lambda x: x * x * (3 - 2 * x))
    z = 1 / lerp(1 / 1.0, 1 / 0.21, k)
    cx = lerp(keyed(lt, [(0, 470), (t_second, 500)]), 2000, k)
    cam = Camera(cx, 960, z)
    add(F, starfield(t, 70, (-1200, -2500, 5200, 4400), seed=51, size=(8 / z ** 0.6, 14 / z ** 0.6)), 400)
    track(F, t, cam, 401, E_X + E_R, SUN_X - SUN_R - 40, TRACK_Y - 90)
    add(F, sun(SUN_X, TRACK_Y, SUN_R * bump(lt, t_sun, 0.3, 0.12), t), 402)
    add(F, planet_earth(E_X, TRACK_Y, E_R, t, night=0.4), 403)
    mr = max(MOON_R, 14 / z) * bump(lt, t_moon, 0.3, 0.3)
    add(F, [P(circle(MOON_X, TRACK_Y, mr), N_GREY), P(circle(MOON_X - mr * 0.25, TRACK_Y - mr * 0.25, mr * 0.55), N_ICE),
            P(circle(MOON_X + mr * 0.35, TRACK_Y + mr * 0.2, mr * 0.18), N_PURPLE)], 404)
    fs = max(0.42, 0.42 * 0.6 / z)
    add(F, checkered_flag(MOON_X - 8 * fs, TRACK_Y - 90 + 4, fs * pop(lt, t_moon - 0.1, 0.3), t), 405)
    add(F, checkered_flag(SUN_X - SUN_R - 40, TRACK_Y - 90 + 4, max(0.42, 0.5 / z) * 0.9, t), 406)
    # packet: Earth -> Moon exactly on "second", then -> Sun on "minutes"
    px = keyed(lt, [(0, E_X + E_R + 40), (t_second, MOON_X), (t_second + 0.2, MOON_X + 250), (t_min, SUN_X - SUN_R - 60)],
               lambda x: x if x < 1 else x)
    ps = max(0.55, 0.36 / z)
    packet(F, 410, px, TRACK_Y - 90, ps, rot=0.0, t=t, trail=min(400, 160 / z))
    # split times
    sxm, sym = scr(cam, MOON_X, TRACK_Y)
    label(F, 420, clamp(sxm, 200, 880), sym + 110 * max(z, 0.5) + 20, "MOON", pop(lt, t_moon - 0.08, 0.3) * (1 - k), 48, N_ICE)
    p13 = pop(lt, t_second - 0.06, 0.35)
    if p13 > 0.02:
        bx, by = lerp(clamp(sxm, 220, 860), 300, k), lerp(sym - 250, 470, k)
        plate(F, 421, bx, by, 360, 110, "1.3 S", p13 * (1 - 0.25 * k), 64, border=N_GREEN, fill=N_INK, col=N_GREEN)
    sxs, sys_ = scr(cam, SUN_X, TRACK_Y)
    label(F, 422, clamp(sxs, 200, 880), sys_ + SUN_R * z + 90, "SUN", pop(lt, t_sun - 0.08, 0.3), 48, N_YELLOW)
    p8 = pop(lt, t_min - 0.06, 0.35)
    if p8 > 0.02:
        plate(F, 423, 560, 640, 760, 110, "8 MIN 20 S", p8, 64, border=N_YELLOW, fill=N_INK, col=N_YELLOW)
    if lt < t_second:
        v = 0.0
    elif lt < t_from:
        v = 1.0
    else:
        v = keyed(lt, [(t_from, 1), (t_min, 500)], lambda x: x * x)
    hud(F, t, v, bars=4 if v < 2 else 3, bar_blink=False)
    return cam, 'space'


# ======================= 5. far: zoom out and out -> 16 billion miles, a whole day =======================
PROBE_F = (35100, 960)
ORBITS = (3800, 6200, 9200, 12500)

def s_far(F, t, lt, sc, D):
    t_voy, t_sixteen, t_billion, t_miles, t_so, t_light, t_whole, t_day, t_there = (
        wt(sc, "Voyager"), wt(sc, "sixteen"), wt(sc, "billion"), wt(sc, "miles"), wt(sc, "So"), wt(sc, "light"),
        wt(sc, "whole"), wt(sc, "day"), wt(sc, "there"))
    z = math.exp(keyed(lt, [(0, math.log(0.21)), (1.3, math.log(0.04)), (t_so, math.log(0.03)), (D, math.log(0.0255))]))
    # keep the Sun pinned towards the left edge while zooming out
    sun_sx = keyed(lt, [(0, 958), (1.3, 260), (t_so, 170), (D, 150)])
    cx = SUN_X + (540 - sun_sx) / z
    cam = Camera(cx, 960, z)
    add(F, starfield(t, 40, (-300, 0, 1380, 1250), seed=61, size=(7, 12), screen=True), 500)
    # planet orbits shrinking around the Sun
    for k_, R in enumerate(ORBITS):
        pts = [(SUN_X + math.cos(a * 2 * math.pi / 90) * R, TRACK_Y + math.sin(a * 2 * math.pi / 90) * R) for a in range(91)]
        add(F, dotted(pts, 30 / z, 8 / z, N_PURPLE, phase=t * 20 / z), 501 + k_)
    pl = []
    for k_, (R, a0, col, r) in enumerate(((3800, math.pi, N_BLUE, 110), (6200, 2.3, N_ORANGE, 260), (9200, -2.2, N_YELLOW, 220), (12500, 1.9, N_CYAN, 160))):
        a = a0 + t * 0.15 / (k_ + 1)
        add(F, [P(circle(SUN_X + math.cos(a) * R, TRACK_Y + math.sin(a) * R, max(r, 9 / z)), col)], 510 + k_)
    add(F, sun(SUN_X, TRACK_Y, max(SUN_R, 16 / z), t), 515)
    # the probe, far right
    ps = 0.34 / z
    add(F, space_probe(*PROBE_F, ps, rot=-0.15, t=t), 520)
    psx, psy = scr(cam, *PROBE_F)
    if lt > t_voy - 0.05 and psx >= 1020:      # off-screen marker (game style) until it is in view
        label(F, 522, 830, 760, "VOYAGER >>", pop(lt, t_voy - 0.05, 0.3), 48, N_WHITE)
    if lt > t_voy - 0.05 and psx < 1020:
        pv = pop(lt, t_voy - 0.05, 0.3)
        if lt < t_voy + 0.6 or blink(lt, 2):
            label(F, 521, min(860, psx), psy - 150, "VOYAGER", pv, 48, N_WHITE)
    # packet: crawls from the Sun towards the probe, arrives on "there"
    # packet in SCREEN x (it 'crawls' back as the camera zooms out, then creeps on to the probe), -> world
    probe_sx = scr(cam, *PROBE_F)[0]
    # it hugs the Sun while the camera pulls back (it has barely left home), then creeps on to the probe
    sxp = sun_sx + 150 if lt < 1.3 else keyed(lt, [(1.3, sun_sx + 150), (t_day, probe_sx - 230), (t_there, probe_sx - 120)], lambda x: x)
    fx = cam.cx + (sxp - 540) / z
    add(F, [P(line([(SUN_X + SUN_R, TRACK_Y - 3 / z), (fx, TRACK_Y - 3 / z)], 8 / z), N_ORANGE)], 525)
    packet(F, 526, fx, TRACK_Y - 3 / z, 0.4 / z, rot=0.0, t=t)
    # distance odometer
    if lt > t_sixteen - 0.1:
        n = 16 if lt > t_billion else int(keyed(lt, [(t_sixteen - 0.1, 0), (t_billion, 16)], lambda x: x))
        pb = bump(lt, t_billion, 0.3, 0.25)
        label(F, 530, 540, 380, "%d BILLION" % n, pb, 72, N_YELLOW, N_RED)
        label(F, 531, 540, 490, "MILES", pop(lt, t_miles - 0.08, 0.3), 72, N_WHITE)
    # day clock spins once from "whole" to "there"
    pc = pop(lt, t_so - 0.05, 0.35)
    if pc > 0.02:
        ph = keyed(lt, [(t_whole - 0.1, 0), (t_there + 0.1, 1)])
        add(F, day_clock(400, 1170, 90 * pc, ph, screen=True), 540)
        if lt > t_day - 0.05:
            label(F, 541, 680, 1170, "1 DAY", pop(lt, t_day - 0.05, 0.3) * bump(lt, t_there, 0.3), 64, N_YELLOW)
    v = keyed(lt, [(0, 500), (t_there, 24 * 3600)], lambda x: x ** 2.2)
    bars = 3 if lt < 1.0 else (2 if lt < t_so else 1)
    hud(F, t, v, bars=bars, flash=1.0 if (lt > t_there and blink(lt, 4)) else 0.0)
    return cam, 'deep'


# ======================= 6. ping: chat window, command out (day 1), reply back (day 2) =======================
DESK = (225, 1080)
PRB = (880, 980)

def control_desk(F, t, x, yb, gid, talk=0.0):
    """Generic mission-control desk: figure with headset behind a console with a screen (no logos)."""
    hx, hy = x + 10, yb - 230
    add(F, [P(rrect(x - 85, yb - 175, 170, 170, 40), N_BLUE),                      # body
            P(circle(hx, hy, 52), N_ORANGE), P(ellipse(hx, hy - 28, 56, 34), N_BROWN),  # head + hair
            P(line([(hx - 54, hy), (hx - 54, hy - 30), (hx, hy - 62), (hx + 54, hy - 30), (hx + 54, hy)], 10), N_GREY),
            P(line([(hx + 54, hy + 4), (hx + 30, hy + 38)], 8), N_GREY),
            P(multi([rrect(hx - 22, hy - 6, 10, 12, 0), rrect(hx + 14, hy - 6, 10, 12, 0)]), N_INK)], gid)
    add(F, [P(rrect(x - 160, yb - 95, 320, 100, 6), N_PURPLE), P(rrect(x - 160, yb - 95, 320, 18, 0), N_VIOLET),
            P(rrect(x + 40, yb - 205, 150, 115, 8), N_GREY), P(rrect(x + 52, yb - 193, 126, 90, 4), N_INK),
            P(multi([rrect(x + 64, yb - 180 + k * 22, 40 + ((k * 37 + int(t * 6)) % 60), 10, 0) for k in range(3)]), N_GREEN),
            P(multi([rrect(x - 130 + k * 40, yb - 60, 24, 16, 0) for k in range(5) if (k + int(t * 5)) % 3]), N_RED)], gid + 1)


def s_ping(F, t, lt, sc, D):
    t_cmd, t_arrive, t_reply, t_back, t_thats, t_forty, t_ping = (
        wt(sc, "command"), wt(sc, "arrive"), wt(sc, "reply"), wt(sc, "back"), wt(sc, "That's"), wt(sc, "forty"), wt(sc, "ping"))
    cam = Camera(keyed(lt, [(0, 520), (D, 560)]), keyed(lt, [(0, 975), (D, 950)]), keyed(lt, [(0, 1.0), (D, 1.06)]))
    add(F, starfield(t, 40, (-200, 300, 1300, 1300), seed=71), 600)
    # Earth's limb under the desk
    add(F, [P(circle(-150, 1650, 720), N_CYAN), P(circle(-150, 1650, 700), N_BLUE),
            P(smooth_poly(_lumpy_pts(120, 1060, 160)), N_GREEN)], 601)
    add(F, dotted([(DESK[0] + 180, 900), (PRB[0] - 140, 900)], 40, 12, N_VIOLET, phase=t * 40), 602)
    control_desk(F, t, *DESK, 603)
    add(F, space_probe(PRB[0], PRB[1], 0.42, rot=-0.15 + 0.04 * math.sin(t), t=t), 605)
    xa, xb = DESK[0] + 170, PRB[0] - 130
    if t_cmd - 0.05 < lt < t_arrive + 0.1:
        f_ = clamp((lt - t_cmd) / (t_arrive - t_cmd))
        packet(F, 610, lerp(xa, xb, f_), 900, 0.6, rot=0.0, t=t, trail=120)
    if t_reply - 0.05 < lt < t_back + 0.1:
        f_ = clamp((lt - t_reply) / (t_back - t_reply))
        packet(F, 611, lerp(xb, xa, f_), 900, 0.6, rot=math.pi, t=t, col=N_GREEN, flap=N_DGREEN, trail=120)
    # chat bubbles (fade out when the big ping panel arrives)
    gone = clamp((lt - t_thats + 0.05) / 0.2)
    if gone < 1:
        k_ = 1 - gone
        add(F, chat_bubble(390, 420, 560, 190, ["TURN ON", "HEATER?"], 'left', N_CYAN, size=48, p=pop(lt, t_cmd - 0.1, 0.35) * k_), 620)
        add(F, chat_bubble(800, 640, 260, 110, ["OK!"], 'right', N_GREEN, size=64, p=pop(lt, t_reply - 0.05, 0.35) * k_), 621)
    # day tags at the endpoints
    if lt > t_arrive - 0.05:
        label(F, 630, PRB[0] - 20, 740, "DAY 1", pop(lt, t_arrive - 0.05, 0.3) * bump(lt, t_arrive, 0.3), 48, N_YELLOW)
    if lt > t_back - 0.05:
        label(F, 631, DESK[0] + 60, 740, "DAY 2", pop(lt, t_back - 0.05, 0.3) * bump(lt, t_back, 0.3), 48, N_YELLOW)
    # HUD counts the round trip
    v = keyed(lt, [(t_cmd, 0), (t_arrive, 24 * 3600), (t_reply, 24 * 3600), (t_back, 48 * 3600)], lambda x: x)
    sh = shake_at(lt, t_ping, 16, 5)
    hud(F, t, v, bars=1, dx=sh, flash=1.0 if lt > t_ping and blink(lt, 3) else 0.0)
    # "That's a forty eight hour ping" -> big central readout + spinner + LAG
    pb = pop(lt, t_thats - 0.05, 0.4)
    if pb > 0.02:
        w, h = 900 * pb, 300 * pb
        add(F, [P(rrect(540 - w / 2 - 12, 520 - h / 2 - 12, w + 24, h + 24, 16), N_RED, screen=True),
                P(rrect(540 - w / 2, 520 - h / 2, w, h, 10), N_INK, screen=True)], 640)
        label(F, 641, 540, 440, "PING", pb, 64, N_WHITE)
        label(F, 642, 540, 570, fmt(v), pb * bump(lt, t_ping, 0.3), 96, N_RED)
        add(F, spinner(870, 430, 34 * pb, t, col=N_WHITE, dim=N_GREY, screen=True), 643)
        add(F, signal_bars(150, 475, 1 if blink(lt, 2.5) else 0, s=0.8), 644)
    ps = keyed(lt, [(t_ping - 0.06, 0), (t_ping + 0.08, 1)], lambda x: x * x)
    if ps > 0:
        add(F, stamp(600, 850, lerp(1.6, 0.8, ps), "LAG", rot=-0.14, screen=True), 650)
    return cam, 'space'


def _lumpy_pts(x, y, r):
    rr = random.Random(9)
    return [(x + math.cos(k * 2 * math.pi / 9) * r * rr.uniform(0.7, 1.2), y + math.sin(k * 2 * math.pi / 9) * r * rr.uniform(0.5, 0.9)) for k in range(9)]


# ======================= 7. growing: 38,000 mph, the lag keeps growing =======================
def s_growing(F, t, lt, sc, D):
    t_still, t_thirty, t_thou, t_miles, t_hour, t_so, t_lag, t_grow = (
        wt(sc, "still"), wt(sc, "thirty"), wt(sc, "thousand"), wt(sc, "miles"), wt(sc, "hour"), wt(sc, "so"), wt(sc, "lag"), wt(sc, "growing"))
    boost = 1.0 if lt > t_still else 0.5
    add(F, starfield(t, 30, (-200, 250, 1300, 1300), seed=81, screen=True), 700)
    add(F, motion_lines(t, -0.93, 0.36, n=18 if boost > 0.7 else 10, seed=7, speed=2800 * boost, col=N_ICE), 701)
    jx = 10 * math.sin(t * 23) * boost
    pxx = keyed(lt, [(0, 470), (t_still, 470), (t_still + 0.3, 560), (D, 600)]) + jx
    pyy = keyed(lt, [(0, 900), (D, 880)]) + 6 * math.sin(t * 17)
    # exhaust-free probe: show motion with a short streak behind it
    add(F, [P(line([(pxx - 120, pyy + 50), (pxx - 520, pyy + 205)], 34), N_PURPLE, screen=True)], 702)
    add(F, space_probe(pxx, pyy, 0.62, rot=-0.32 + 0.03 * math.sin(t * 3), t=t, screen=True), 703)
    # speed readout
    if lt > t_thirty - 0.1:
        n = 38000 if lt > t_thou else int(keyed(lt, [(t_thirty - 0.1, 0), (t_thou, 38000)], lambda x: x)) // 1000 * 1000
        label(F, 710, 540, 400, "{:,}".format(n), bump(lt, t_miles, 0.3, 0.25), 96, N_YELLOW, N_RED)
        label(F, 711, 540, 520, "MPH", pop(lt, t_miles - 0.08, 0.3), 64, N_WHITE)
    # the HUD ticks up (time-lapse) after "lag": +1 pops float up from the counter
    ticks = []
    if lt > t_lag - 0.05:
        tt, gap = t_lag - 0.05, 0.42
        while tt < lt:
            ticks.append(tt); tt += gap; gap = max(0.16, gap * 0.8)
    v = 48 * 3600 + len(ticks)
    fl = 1.0 if ticks and lt - ticks[-1] < 0.12 else 0.0
    hud(F, t, v, bars=1, flash=fl, dy=-6 * fl)
    for k_, tk in enumerate(ticks[-4:]):
        a = lt - tk
        if a < 0.55:
            label(F, 720 + k_, 945, 290 + 110 * a, "+1", 1.0, 64, N_RED)
    # 1 light-year: a hopeless loading bar
    pb = pop(lt, t_hour - 0.05, 0.35)
    if pb > 0.02:
        label(F, 730, 540, 1110, "1 LIGHT-YEAR AWAY", pb, 48, N_WHITE)
        add(F, loading_bar(240, 1160, 600 * pb, 42, 0.004, col=N_GREEN, segs=12, screen=True), 731)
        label(F, 732, 540, 1262, "~18,000 YEARS", pb, 48, N_YELLOW)
        if pb > 0.9:
            label(F, 733, 912, 1181, "0%", 1.0, 48, N_WHITE)
    return Camera(540, 960, 1.0), 'space2'


# ======================= 8. loop: your game lags -> who has it worse (lands on the hook frame) =======================
TV = (110, 420, 860, 560)            # x, y, w, h of the TV screen area (screen space)
WIN = (770, 120, 250, 230)

def racer_game(F, t, frozen_t, glitch, gid):
    """A generic pixel road-racer on the TV (no real game): sunset sky, road, dashed lines, a car from behind."""
    x, y, w, h = TV
    tg = min(t, frozen_t)
    horizon = y + h * 0.42
    add(F, [P(rrect(x - 40, y - 40, w + 80, h + 80, 26), N_GREY),
            P(rrect(x, y, w, h * 0.42, 0), N_PINK),
            P(circle(x + w / 2, horizon, 110), N_ORANGE),
            P(rrect(x, horizon, w, h * 0.58, 0), N_DGREEN),
            P(poly([(x + w / 2 - 40, horizon), (x + w / 2 + 40, horizon), (x + w - 40, y + h), (x + 40, y + h)]), N_GREY)], gid)
    dashes = []
    for k in range(6):
        f = ((k / 6) + tg * 1.6) % 1.0
        yy = horizon + (y + h - horizon) * f ** 2
        ww = 6 + 22 * f; hh = 10 + 40 * f ** 2
        dashes.append(rrect(x + w / 2 - ww / 2, yy, ww, hh, 0))
    add(F, [P(multi(dashes), N_WHITE)], gid + 1)
    cxp = x + w / 2 + 40 * math.sin(tg * 2.2)
    cy_ = y + h - 90
    add(F, [P(rrect(cxp - 95, cy_ - 30, 190, 70, 14), N_RED),
            P(rrect(cxp - 70, cy_ - 70, 140, 50, 12), N_RED), P(rrect(cxp - 55, cy_ - 62, 110, 32, 6), N_ICE),
            P(multi([rrect(cxp - 105, cy_ + 20, 50, 34, 6), rrect(cxp + 55, cy_ + 20, 50, 34, 6)]), N_INK),
            P(multi([rrect(cxp - 85, cy_ - 10, 34, 16, 0), rrect(cxp + 51, cy_ - 10, 34, 16, 0)]), N_YELLOW)], gid + 2)
    if glitch:
        rr = random.Random(int(t * 12))
        cols = (N_CYAN, N_PINK, N_GREEN, N_WHITE)
        for k in range(3):
            add(F, [P(multi([rrect(x + rr.uniform(0, w - 200), y + rr.uniform(0, h - 40), rr.uniform(80, 320), rr.uniform(12, 40), 0)
                             for _ in range(3)]), cols[k])], gid + 3 + k)


def s_loop(F, t, lt, sc, D):
    t_game, t_lags, t_rem, t_worse = wt(sc, "game"), wt(sc, "lags"), wt(sc, "remember"), wt(sc, "worse")
    t_cut = t_rem + 0.28
    if lt < t_cut:
        # ---- over-the-shoulder POV: a teen's game freezes
        push = keyed(lt, [(t_rem - 0.05, 0), (t_cut, 1)], lambda x: x ** 3)
        wx, wy = WIN[0] + WIN[2] / 2, WIN[1] + WIN[3] / 2
        base = Camera(keyed(lt, [(0, 540), (t_rem, 525)]), keyed(lt, [(0, 940), (t_rem, 930)]), keyed(lt, [(0, 1.05), (t_rem, 1.12)]))
        cam = Camera(lerp(base.cx, wx, push), lerp(base.cy, wy, push), 1 / lerp(1 / base.zoom, 1 / 7.0, push))
        # window with stars (a blinking dot = the probe, out there)
        add(F, [P(rrect(WIN[0] - 18, WIN[1] - 18, WIN[2] + 36, WIN[3] + 36, 8), N_VIOLET),
                P(rrect(*WIN, 4), N_INK)], 800)
        add(F, starfield(t, 9, (WIN[0] + 15, WIN[1] + 15, WIN[0] + WIN[2] - 15, WIN[1] + WIN[3] - 15), seed=5, size=(6, 10)), 801)
        if blink(lt, 1.5):
            add(F, [P(rrect(wx + 40, wy - 30, 14, 14, 0), N_RED)], 802)
        add(F, [P(rrect(WIN[0] + WIN[2] / 2 - 7, WIN[1], 14, WIN[3], 0), N_VIOLET), P(rrect(WIN[0], wy - 7, WIN[2], 14, 0), N_VIOLET)], 803)
        frozen = t_lags - 0.05
        racer_game(F, lt, frozen, lt > frozen and lt < t_rem, 810)
        if lt > frozen:
            add(F, signal_bars(TV[0] + 30, TV[1] + 100, 1 if blink(lt, 3) else 0, s=0.8, screen=False), 820)
            add(F, spinner(TV[0] + TV[2] / 2, TV[1] + 150, 50, lt), 821)
            sx_, sy_ = scr(cam, TV[0] + TV[2] - 170, TV[1] + 60)
            label(F, 822, sx_, sy_, "LAG", pop(lt, frozen, 0.3) * cam.zoom / 1.05, 64, N_RED)
        # the teen, back view (head + hoodie + headphones), slumps on "lags"
        slump = ease((lt - t_lags) / 0.25) * 40
        tx, ty = 250, 1590 + slump
        add(F, [P(ellipse(tx, ty + 330, 260, 250), N_BLUE), P(rrect(tx - 60, ty + 40, 120, 90, 20), N_BLUE)], 830)
        add(F, [P(circle(tx, ty, 125), N_BROWN), P(line([(tx - 128, ty + 10), (tx - 110, ty - 90), (tx, ty - 132), (tx + 110, ty - 90), (tx + 128, ty + 10)], 22), N_PINK),
                P(multi([rrect(tx - 150, ty - 25, 44, 80, 12), rrect(tx + 106, ty - 25, 44, 80, 12)]), N_PINK)], 831)
        if lt > t_lags + 0.1:
            if push < 0.2:
                label(F, 832, 610, 1150, "UGH!", pop(lt, t_lags + 0.1, 0.3), 64, N_WHITE)
        return cam, 'room'
    # ---- out there: back on the hook's frame 0 (u -> 0 at the very end)
    u = lt - D
    l2 = lt - t_cut
    k = ease(l2 / 0.9)
    probe_shot(F, t, u)
    hud(F, u, 48 * 3600, bars=1, flash=1.0 if abs(lt - t_worse - 0.1) < 0.15 else 0.0)
    cam = Camera(lerp(540, 540, k), lerp(900, 960, k), lerp(1.9, 1.0, k))
    return cam, 'space'


SCENES = {'hook': s_hook, 'voyager': s_voyager, 'lightspeed': s_lightspeed, 'moonsun': s_moonsun, 'far': s_far,
          'ping': s_ping, 'growing': s_growing, 'loop': s_loop}


def sfx(scenes, add_, lib):
    S = {s["beat"]: s for s in scenes}
    def at(beat, word, n=1): return S[beat]["start"] + wtn(S[beat], word, n)
    add_(lib["whoosh"], 0.0, 0.12)
    add_(lib["boom"], at("hook", "Two") - 0.03, 0.26)            # LAG stamp
    add_(lib["boom"], at("voyager", "launched") + 0.1, 0.24)     # lift-off
    add_(lib["clink"], at("voyager", "first"), 0.18)             # NEW RECORD
    add_(lib["whoosh"], at("lightspeed", "Radio"), 0.2)
    add_(lib["whoosh"], at("lightspeed", "seven") - 0.05, 0.24)  # laps
    add_(lib["clink"], at("lightspeed", "laps") + 0.4, 0.16)
    add_(lib["clink"], at("moonsun", "second"), 0.16)            # split 1.3 s
    add_(lib["clink"], at("moonsun", "minutes"), 0.16)           # split 8:20
    add_(lib["clink"], at("far", "billion"), 0.16)
    add_(lib["clink"], at("far", "there"), 0.14)
    add_(lib["whoosh"], at("ping", "command"), 0.16)
    add_(lib["whoosh"], at("ping", "reply"), 0.16)
    add_(lib["boom"], at("ping", "ping"), 0.28)                  # LAG stamp
    add_(lib["whoosh"], at("growing", "still") - 0.05, 0.2)
    add_(lib["boom"], at("loop", "lags") - 0.05, 0.22)
    add_(lib["whoosh"], at("loop", "remember") + 0.05, 0.26)     # through the window
