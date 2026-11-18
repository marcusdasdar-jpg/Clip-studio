"""History Did It First – New York's pinball ban (1942-1976) <-> this week's GTA 6 launch.
Animator: clay "penny-arcade diorama". ONE hero prop – a chunky generic 1940s clay pinball machine – carries every
beat (smashed 1942, flipperless playfield, flippers 1947, Sharpe's 1976 machine, shelf exhibit, THEN half).
Real people = generic clay figures (mayor: suit + fedora; Sharpe: 70s hair/collar; same generic face).
Hook designed first: mayor mid-swing with a sledgehammer, impact on "sledgehammer", press flashes.
The loop ends on the hook's frame-0 pose (hammer cocked, same camera) -> match cut into frame 0.
Nothing from GTA, no logos, no real machine or console designs.
"""
from kit import *

# ======================================================================================
# helpers
def lerp(a, b, k):
    return a + (b - a) * k


def bump(lt, t0, dur=0.3, amt=0.18):
    if lt < t0 or lt > t0 + dur: return 1.0
    x = (lt - t0) / dur
    return 1 + amt * math.sin(x * math.pi) * (1 - x * 0.3)


def put(F, pcs, gid, sep=0.0, keep=0.0, amp=1.5):
    tint(pcs, sep, keep=keep)
    F.add(pcs, gid, amp)


def place(pieces, clip):
    """Clip a list of pieces to a world rect (x, y, w, h) – for the split screen."""
    for p in pieces:
        f = p.draw
        def d(ctx, f=f):
            ctx.save(); ctx.rectangle(*clip); ctx.clip(); f(ctx); ctx.restore()
        p.draw = d
    return pieces


def digits(F, chars_times, x, y, size, lt, gid, sep=0.0, col=None, gap=None, out_t=None, screen=False):
    """Clay digits that drop in one by one. chars_times = [(char, t), ...] centred on x."""
    col = rgb('#C2703A') if col is None else col
    gap = size * 0.62 if gap is None else gap
    n = len(chars_times)
    k_out = 1.0 if out_t is None else max(0.0, 1 - (lt - out_t) / 0.25) if lt > out_t else 1.0
    for i, (ch, tt) in enumerate(chars_times):
        dp = pop(lt, tt - 0.1, 0.4) * k_out
        if dp <= 0.02: continue
        drop = (1 - eout((lt - tt + 0.1) / 0.25)) * -260
        cx = x + (i - (n - 1) / 2) * gap
        put(F, [P(text(cx + 8, y + drop + 12, size * dp, ch), rgb('#4A2E1E'), R=10, z=200, screen=screen),
                P(text(cx, y + drop, size * dp, ch), col, R=26, z=230, gloss=0.4, screen=screen)], gid + i, sep, keep=0.5)


def ball_path(lt, keys):
    """Piecewise-linear (u, v) path through keyframes [(t, u, v), ...]; None outside."""
    if lt < keys[0][0] or lt > keys[-1][0]: return None
    for (t0, u0, v0), (t1, u1, v1) in zip(keys, keys[1:]):
        if t0 <= lt <= t1:
            k = (lt - t0) / max(1e-6, t1 - t0)
            return (lerp(u0, u1, k), lerp(v0, v1, k))
    return None


def flash_k(lt, t0, dur=0.2):
    return max(0.0, 1 - (lt - t0) / dur) if lt >= t0 else 0.0


# ======================================================================================
# backdrops
def sepia_arr(b, k):
    lum = b @ np.array([0.3, 0.59, 0.11], np.float32)
    sep = np.clip(lum[..., None] * np.array([1.10, 0.93, 0.70], np.float32) * 0.92 + 0.06, 0, 1)
    return (b * (1 - k) + sep * k).astype(np.float32)


def striped(c1, c2, seed, amt=0.05, n=11):
    b = make_backdrop(c1, c2, seed)
    xx = np.arange(IW)[None, :, None]
    return (b * (1 - amt * (np.sin(xx / IW * 2 * np.pi * n) > 0.55))).astype(np.float32)


def BACKDROPS():
    arc = striped('#E9B872', '#A8653A', 4, amt=0.06, n=9)
    return {'arc': sepia_arr(arc, 0.22), 'arc_why': sepia_arr(arc, 0.55), 'arc_47': sepia_arr(arc, 0.4),
            'sky42': sepia_arr(make_backdrop('#9FD0E6', '#F4E2BC', 21), 0.85),
            'chamber': striped('#D98A3E', '#8A4A22', 7, amt=0.08, n=14),
            'museum': make_backdrop('#E7DCC4', '#B9A88A', 12),
            'split': make_backdrop('#CDEBE6', '#9AD3CF', 8)}


# ======================================================================================
# the 1940s arcade + hero machine + mayor (hook / why / flippers / loop)
MX, MYB, MS = 380, 1760, 0.95
BGX, BGY = MX + 175, MYB - 1010 * MS                # strike point: right half of the backglass
MAYOR_X, MAYOR_YF, MAYOR_S = 840, 1560, 1.6
SH = (MAYOR_X + 70 * MAYOR_S, MAYOR_YF - 300 * MAYOR_S)   # hammer pivot = right shoulder
TH0 = math.radians(-88)                              # frame-0 pose: hammer raised straight up (head visible, below the overlay)
TH_HIT = math.atan2(BGY - SH[1], BGX - SH[0])
TH_REST = math.radians(112)
SUIT_MAYOR = rgb('#2E3446'); HAT = rgb('#6E6A66')


def arcade(F, t, sep, g=0, dust=0.0):
    put(F, [P(rrect(-700, 1180, 2500, 210, 0), rgb('#6E3E22'), R=16),
            P(multi([rrect(-680 + k * 240, 1205, 200, 160, 14) for k in range(11)]), rgb('#5A321C'), R=6, stack=True, carve=True)], g, sep, amp=0.6)
    tiles_a, tiles_b = [], []
    for r in range(8):
        for c in range(-4, 14):
            (tiles_a if (r + c) % 2 else tiles_b).append(rrect(c * 140 - (r % 2) * 0, 1390 + r * 110, 140, 110, 0))
    put(F, [P(rrect(-700, 1385, 2500, 1200, 0), rgb('#EAD9B4'), R=10, k=0.3),
            P(multi(tiles_a), rgb('#8E3A30'), R=4, stack=True, k=0.3)], g + 1, sep, amp=0.5)
    # background machine (left, darker)
    put(F, pinball_icon(-60, 1410, 0.6, col=dict(body=rgb('#5E3A2A'), field=rgb('#B9A27A'), art=rgb('#2A2A44'), burst=rgb('#B9873A'))), g + 2, sep + 0.2)
    # hanging lamp
    sw = 0.03 * math.sin(t * 1.3)
    lx = MX + math.sin(sw) * 250
    put(F, [P(line([(MX, -200), (lx, 150)], 10), rgb('#3A2E2A'), R=4),
            P(poly([(lx - 30, 140), (lx + 30, 140), (lx + 110, 230), (lx - 110, 230)]), rgb('#3E7A5A'), R=20, gloss=0.5),
            P(ellipse(lx, 232, 46, 18), rgb('#FFF3B0'), R=10, gloss=0.9)], g + 3, sep * 0.5)
    if dust > 0.02:
        rr = random.Random(5)
        sp = [circle(rr.uniform(120, 650), rr.uniform(560, 1450), rr.uniform(4, 9)) for _ in range(int(70 * dust))]
        put(F, [P(multi(sp), rgb('#BDB4A6'), R=3, z=60)], g + 4, 0)
        def web(ctx, d=dust):
            ctx.set_line_width(4)
            cx, cy = MX - 238 * MS, MYB - 1268 * MS
            for k in range(5):
                a = k * 0.35
                ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(a) * 200 * d, cy + math.sin(a) * 200 * d); ctx.stroke()
            for r_ in (60, 110, 160):
                ctx.new_sub_path(); ctx.arc(cx, cy, r_ * d, 0, 1.4); ctx.stroke()
        put(F, [P(web, rgb('#EEE8DC'), R=2, z=70, clay=False)], g + 5, 0)


def hammer_pose(th, s=MAYOR_S, sh=SH):
    k = s / 1.6
    u = (math.cos(th), math.sin(th))
    h1 = (sh[0] + u[0] * 230 * k, sh[1] + u[1] * 230 * k)
    h2 = (sh[0] + u[0] * 330 * k, sh[1] + u[1] * 330 * k)
    base = (sh[0] + u[0] * 100 * k, sh[1] + u[1] * 100 * k)
    return h1, h2, base


def mayor(F, t, th, gid, sep=0.0, x=MAYOR_X, yf=MAYOR_YF, s=MAYOR_S, mouth='flat', blur=0.0, hs=None):
    sh = (x + 70 * s, yf - 300 * s)
    h1, h2, base = hammer_pose(th, s, sh)
    body, arms = standing_figure(x, yf, s, suit=SUIT_MAYOR, hat='fedora', hair=HAT, look=(-0.9, -0.2), mouth=mouth,
                                 hands=(h2, h1), tie=rgb('#9E2B2B'))
    up = math.sin(th) < 0          # hammer raised: arms + hammer go behind the head so the face stays visible
    if not up:
        put(F, body, gid, sep)
    hs = 0.88 * s / 1.6 if hs is None else hs
    hm = sledgehammer(base[0], base[1], th, hs)
    if blur > 0.05:     # motion arcs behind the head
        hx, hy = sledgehammer_head(base[0], base[1], th, hs)
        r_ = math.hypot(hx - sh[0], hy - sh[1])
        arcs = []
        for k in range(3):
            def a_(ctx, k=k):
                ctx.set_line_width(12 - k * 3); ctx.set_line_cap(1)
                rr_ = r_ + (k - 1) * 70 * s / 1.6
                ctx.new_sub_path(); ctx.arc(sh[0], sh[1], rr_, th, th + 0.55 * blur); ctx.stroke()
            arcs.append(a_)
        put(F, [P(multi(arcs), WHITE, R=4, z=5, gloss=0.5)], gid + 1, 0)
    put(F, hm, gid + 2, sep)
    put(F, arms, gid + 3, sep)
    if up:
        put(F, body, gid + 4, sep)


def press_cams(F, lt, fl1, fl2, gid, sep=0.0):
    put(F, [P(line([(-160, 1330), (40, 1200)], 80), rgb('#5A5A60'), R=30), P(circle(40, 1200, 34), SKIN, R=20)], gid, sep)
    put(F, press_camera(60, 1150, 0.95, flash=fl1), gid + 1, sep)
    put(F, [P(line([(-160, 1760), (70, 1690)], 80), rgb('#6A5040'), R=30), P(circle(70, 1690, 34), SKIN, R=20)], gid + 2, sep)
    put(F, press_camera(90, 1640, 0.85, flash=fl2), gid + 3, sep)


def bg_crack(F, amt, gid):
    if amt <= 0.02: return
    rr = random.Random(9); ls = []
    for k in range(10):
        a = k * 2 * math.pi / 10 + rr.uniform(-0.2, 0.2)
        L = rr.uniform(110, 200) * amt
        mid = (BGX + math.cos(a) * L * 0.5 + rr.uniform(-15, 15), BGY + math.sin(a) * L * 0.5)
        ls.append(line([(BGX, BGY), mid, (BGX + math.cos(a) * L, BGY + math.sin(a) * L * 0.75)], 6))
    ls.append(line([(BGX + math.cos(i * 0.7) * 55 * amt, BGY + math.sin(i * 0.7) * 42 * amt) for i in range(10)], 6))
    F.add([P(multi(ls), WHITE, R=2, z=80, gloss=0.9, clay=False)], gid)


def debris(F, lt, t_hit, gid):
    """Shards, crumbs, springs and balls flying out of the strike point (only the machine is hit)."""
    dt = lt - t_hit
    if dt < 0 or dt > 1.6: return
    g = 2600
    rr = random.Random(21)
    shards, crumbs, springs = [], [], []
    for k in range(14):
        vx, vy = rr.uniform(-900, 700), rr.uniform(-1300, -300)
        x = BGX + vx * dt; y = min(1700, BGY + vy * dt + 0.5 * g * dt * dt)
        r = rr.uniform(14, 30); a = rr.uniform(0, 6) + dt * rr.uniform(-12, 12)
        shards.append(poly([(x + math.cos(a) * r, y + math.sin(a) * r), (x + math.cos(a + 2.3) * r * 0.7, y + math.sin(a + 2.3) * r * 0.7),
                            (x + math.cos(a + 4.1) * r * 0.9, y + math.sin(a + 4.1) * r * 0.9)]))
    for k in range(8):
        vx, vy = rr.uniform(-700, 600), rr.uniform(-1100, -200)
        x = BGX + vx * dt; y = min(1700, BGY + vy * dt + 0.5 * g * dt * dt)
        crumbs.append(smooth_poly([(x + math.cos(i * 1.2) * 18 * (1 + 0.3 * (i % 2)), y + math.sin(i * 1.2) * 16) for i in range(6)]))
    for k in range(2):
        vx, vy = (-500, -1100) if k == 0 else (450, -900)
        x = BGX + vx * dt; y = min(1700, BGY + vy * dt + 0.5 * g * dt * dt)
        springs.append(line([(x + (12 if i % 2 else -12), y - 40 + i * 14) for i in range(7)], 6))
    F.add([P(multi(shards), rgb('#CFE8F4'), R=4, z=90, gloss=0.95, clay=False)], gid, 1.0)
    F.add([P(multi(crumbs), PB_COL['body'], R=10, z=90)], gid + 1, 1.0)
    F.add([P(multi(springs), rgb('#C9CED6'), R=3, z=90, gloss=0.8)], gid + 2, 1.0)
    # spark burst
    sp = max(0.0, 1 - dt / 0.3)
    if sp > 0:
        rays = [line([(BGX + math.cos(a) * 60, BGY + math.sin(a) * 60), (BGX + math.cos(a) * (120 + 220 * (1 - sp)), BGY + math.sin(a) * (120 + 220 * (1 - sp)))], 14 * sp + 3)
                for a in [k * 2 * math.pi / 10 + 0.2 for k in range(10)]]
        F.add([P(multi(rays), GOLD, R=6, z=120, gloss=0.8), P(star4(BGX, BGY, 230 * sp + 40), rgb('#FFF3B0'), R=14, z=130, gloss=0.9)], gid + 3, 1.0)


def hero(F, t, sep, gid, **kw):
    kw.setdefault('pins', True)
    put(F, pinball_machine(MX, MYB, MS, t, **kw), gid, sep, keep=0.35)


# ======================================================================================
# 1. HOOK – mayor mid-swing, impact on 'sledgehammer'
def s_hook(F, t, lt, sc, D):
    t_hit = wt(sc, "sledgehammer") + 0.02
    t_pin = wt(sc, "Pinball")
    if lt < t_hit:
        k = lt / t_hit
        th = lerp(TH0, TH_HIT, k ** 3.2)
        blur = 1.0 if k > 0.7 else 0.35 + 0.4 * k
    else:
        dt = lt - t_hit
        th = TH_HIT + 0.08 * math.sin(dt * 18) * math.exp(-dt * 6) + min(0.25, dt * 0.25)
        blur = 0.0
    alive = lt < t_hit
    lights = 1.0 if alive else (0.0 if lt > t_hit + 0.35 or int(lt * 20) % 2 else 1.0)
    arcade(F, t, ARC_SEP, 0)
    hero(F, t, ARC_SEP, 10, lights=lights, balls=[(0.62, 0.42)] if alive else [], pins=False, flippers=1.0)
    bg_crack(F, 0.0 if alive else min(1.0, (lt - t_hit) / 0.08), 30)
    mayor(F, t, th, 40, ARC_SEP, blur=blur)
    debris(F, lt, t_hit, 60)
    # a ball rolls toward the camera on 'Pinball.'
    if lt > t_hit:
        rp = keyed(lt, [(t_hit, 0.0), (t_pin - 0.3, 0.35), (D, 1.0)], lambda x: x)
        bx, by = lerp(470, 560, rp), lerp(1480, 1720, rp) - abs(math.sin(rp * 9)) * 60 * (1 - rp)
        F.add(steel_ball(bx, by, lerp(22, 115, rp ** 1.6), z=100), 70, 0.8)
    press_cams(F, lt, flash_k(lt, 0.0, 0.22) + flash_k(lt, t_hit, 0.25), flash_k(lt, t_hit + 0.08, 0.25) + flash_k(lt, t_pin, 0.2), 80, ARC_SEP)
    sh = 16 * math.exp(-(lt - t_hit) * 7) * math.sin((lt - t_hit) * 60) if lt > t_hit else 0
    cam = Camera(keyed(lt, [(0, 540), (t_hit, 525), (D, 540)]) + sh,
                 keyed(lt, [(0, 960), (t_hit, 940), (D, 1030)]) + sh * 0.6,
                 keyed(lt, [(0, 1.0), (t_hit, 1.07), (t_hit + 0.15, 1.12), (D, 1.08)]))
    return cam, 'arc'


ARC_SEP = 0.22


# ======================================================================================
# 2. BAN – sepia New York street -> pier + barge
S42 = 0.85
OB = 350          # pier shot sits right of the parked truck
POLICE = rgb('#2B3A6A')


def cop(F, x, yf, s, gid, look=(0.6, 0), arms=None):
    pcs, hand = small_figure(x, yf, s, body=POLICE, look=look, arms=arms, mouth='flat')
    hx, hy = x, yf - 195 * s
    pcs += [P(ellipse(hx, hy - 38 * s, 52 * s, 22 * s), POLICE * 0.8, R=14 * s, z=40),
            P(rrect(hx - 44 * s, hy - 82 * s, 88 * s, 44 * s, 14 * s), POLICE * 0.8, R=16 * s, z=40),
            P(circle(hx, hy - 62 * s, 9 * s), GOLD, R=5 * s, stack=True, gloss=0.7),
            P(circle(x - 20 * s, yf - 120 * s, 9 * s), GOLD, R=5 * s, stack=True, gloss=0.7)]
    put(F, pcs, gid, S42, keep=0.3)
    return hand


def s_ban(F, t, lt, sc, D):
    t19, t40, t2 = wt(sc, "nineteen"), wt(sc, "forty"), wt(sc, "two")
    t_ban, t_pol, t_th = wt(sc, "banned"), wt(sc, "Police"), wt(sc, "thousands")
    t_may, t_sm, t_cam = wt(sc, "Mayor"), wt(sc, "smashed"), wt(sc, "cameras")
    t_pan0, t_pan1 = t_th + 0.25, t_may - 0.05
    # --- street (shot A) ---
    brick = rgb('#B5654A')
    joints = []
    for r in range(24):
        y = 150 + r * 56
        joints.append(line([(-500, y), (1220, y)], 6))
        for c in range(15):
            x = -500 + c * 120 + (60 if r % 2 else 0)
            joints.append(line([(x, y), (x, y + 56)], 6))
    put(F, [P(rrect(-500, 100, 1720, 1400, 0), brick, R=12, k=0.3),
            P(multi(joints), brick * 0.7, R=3, stack=True, carve=True)], 0, S42, amp=0.4)
    put(F, [P(rrect(-500, 1480, 4000, 150, 0), rgb('#B8B2A6'), R=14), P(rrect(-500, 1620, 4000, 600, 0), rgb('#4E4C4A'), R=10, k=0.3)], 1, S42, amp=0.4)
    # shop window + awning + door
    put(F, [P(rrect(20, 740, 400, 460, 18), rgb('#EFE0B8'), R=20),
            P(rrect(50, 770, 340, 400, 10), rgb('#9CC7D6'), R=6, stack=True, k=0.3, gloss=0.5),
            P(multi([line([(60, 960), (380, 960)], 12)]), rgb('#EFE0B8'), R=5, stack=True, k=0.6)], 2, S42)
    jars = [circle(100 + k * 80, 920, 26) for k in range(4)] + [circle(100 + k * 80, 1110, 26) for k in range(4)]
    put(F, [P(multi(jars), rgb('#E07A8A'), R=14, stack=True, gloss=0.7)], 3, S42, keep=0.4)
    stripes = [poly([(10 + k * 80, 630), (50 + k * 80, 630), (60 + k * 85, 760), (20 + k * 85, 760)]) for k in range(5)]
    put(F, [P(poly([(10, 630), (420, 630), (440, 760), (-10, 760)]), WHITE, R=18),
            P(multi(stripes), RED, R=8, stack=True, k=0.6)], 4, S42, keep=0.3)
    put(F, door(460, 1480, 210, 640, col=rgb('#2A2420'), frame=rgb('#EFE0B8'), opened=0.85), 5, S42)
    digits(F, [("1", t19), ("9", t19 + 0.12), ("4", t40), ("2", t2)], 560, 430, 240, lt, 10, S42, out_t=t_ban + 0.5)
    # banned: sign slams on the window
    sp = pop(lt, t_ban - 0.08, 0.35)
    if sp > 0.02:
        put(F, [P(circle(220, 970, 160 * sp), WHITE, R=20, z=20)], 21, S42)
        put(F, pinball_icon(220, 1080, 0.18 * sp, z=24), 22, S42)
        put(F, prohibition_sign(220, 970, 180, sp), 23, S42, keep=0.75)
    # truck with a growing stack of machines
    drive = 0.0
    tx, tyb, ts = 860, 1975, 1.05
    back, front = police_truck(tx, tyb, ts, t)
    nload = 3 + int(min(4, max(0, (lt - t_th + 0.05) / 0.08))) if lt > t_th - 0.05 else 3
    truck = (back, front, nload)
    # officer wheels a machine out of the door
    if lt > t_pol - 0.3:
        wx = keyed(lt, [(t_pol - 0.3, 520), (t_th + 0.2, 700)])
        put(F, [P(multi([line([(wx + 60, 1540), (wx + 60, 1180)], 14), line([(wx + 60, 1540), (wx + 150, 1540)], 14)]), rgb('#8E949E'), R=6),
                P(circle(wx + 70, 1550, 28), INKC, R=12)], 40, S42)
        put(F, pinball_icon(wx + 120, 1530, 0.25, rot=-0.15), 41, S42, keep=0.3)
        cop(F, wx - 30, 1610, 1.45, 42)
    back, front, nload = truck
    put(F, back, 30, S42, keep=0.3)
    put(F, pinball_pile(tx - 120, tyb - 178 * ts, 0.16, rows=(4, 3), n=nload, seed=6), 31, S42, keep=0.3)
    put(F, front, 32, S42, keep=0.3)
    # --- pier + barge (shot B), built at x≈1250-2450 and shifted right by OB ---
    def shift(pcs):
        for p_ in pcs:
            f = p_.draw
            def d(ctx, f=f):
                ctx.save(); ctx.translate(OB, 0); f(ctx); ctx.restore()
            p_.draw = d
        return pcs
    def putB(F_, pcs, *a, **k): put(F_, shift(pcs), *a, **k)
    def addB(F_, pcs, *a, **k): F_.add(shift(pcs), *a, **k)
    putB(F, [P(multi([rrect(1300 + k * 130, 760 - (k * 37 % 5) * 30, 110, 260 + (k * 37 % 5) * 30, 6) for k in range(14)]), rgb('#8FA0B0'), R=10)], 50, S42)
    putB(F, water(960, t, color=rgb('#4E7A98'), amp=10, speed=1.2, x0=1200, x1=3300), 51, S42, keep=0.3, amp=0.4)
    bx = 1960 + keyed(lt, [(t_sm, 0), (D, 260)])
    putB(F, pinball_pile(bx - 20, 1110, 0.14, rows=(6, 5, 4, 3, 2), seed=4), 52, S42, keep=0.3)
    putB(F, barge(bx, 1140, 1.0, t), 53, S42)
    putB(F, water(1200, t + 1, color=rgb('#3E6A88'), amp=12, speed=1.6, z=10, x0=1200, x1=3300), 54, S42, keep=0.3, amp=0.4)
    planks = [line([(1250 + k * 90, 1330), (1180 + k * 100, 2100)], 6) for k in range(14)]
    putB(F, [P(poly([(1250, 1330), (2450, 1330), (2500, 2100), (1180, 2100)]), WOOD, R=20, k=0.4),
            P(multi(planks), WOOD_D, R=3, stack=True, carve=True),
            P(rrect(1240, 1316, 1220, 26, 8), WOOD_D, R=10)], 55, S42, amp=0.4)
    # machine on the pier + mayor smashing it for the cameras
    pmx, pmyb = 1660, 1740
    smashed = lt > t_sm
    putB(F, pinball_machine(pmx, pmyb, 0.5, t, lights=0.0 if smashed else 1.0, pins=False, legs=True, glass=False), 60, S42, keep=0.35)
    mx_, myf, ms_ = 1960, 1830, 1.35
    sh = (mx_ + 70 * ms_, myf - 300 * ms_)
    hx_, hy_ = pmx + 85, pmyb - 1010 * 0.5
    hit_th = math.atan2(hy_ - sh[1], hx_ - sh[0])
    hs_ = (math.hypot(hx_ - sh[0], hy_ - sh[1]) - 100 * ms_ / 1.6) / 430
    if lt < t_sm:
        th = lerp(math.radians(-60), hit_th, keyed(lt, [(t_may, 0), (t_sm, 1)], lambda x: x ** 3))
    else:
        th = hit_th + 0.1 * math.exp(-(lt - t_sm) * 6)
    mayor(F, t, th, 61, S42, x=mx_ + OB, yf=myf, s=ms_, blur=1.0 if t_sm - 0.25 < lt < t_sm else 0.0, hs=hs_)
    if smashed:
        dt = lt - t_sm
        sp_ = max(0.0, 1 - dt / 0.35)
        ix, iy = hx_, hy_
        if sp_ > 0:
            addB(F, [P(star4(ix, iy, 160 * sp_ + 30), rgb('#FFF3B0'), R=10, z=120, gloss=0.9)], 66)
        rr = random.Random(3)
        cr = [circle(ix + rr.uniform(-1, 1) * 400 * dt, min(1640, iy - 500 * dt * rr.uniform(0.5, 1.2) + 1300 * dt * dt), 10) for _ in range(8)]
        addB(F, [P(multi(cr), PB_COL['body'] * 0.9, R=6, z=100)], 67)
    # photographers
    for i, (px, t_f) in enumerate(((1330, t_cam), (1450, t_cam + 0.18))):
        pcs, hand = small_figure(px, 1860 - i * 40, 1.3, body=rgb('#6A5A4A'), look=(1, 0))
        putB(F, pcs, 70 + i * 2, S42)
        putB(F, press_camera(px + 60, 1660 - i * 40, 0.7, flash=flash_k(lt, t_f, 0.25) + flash_k(lt, t_sm + 0.05 * i, 0.2)), 71 + i * 2, S42)
    cam = Camera(keyed(lt, [(0, 600), (t_pan0, 640), (t_pan1, 1720 + OB), (D, 1760 + OB)]), keyed(lt, [(0, 1040), (t_pan0, 1070), (t_pan1, 1260), (D, 1270)]),
                 keyed(lt, [(0, 0.9), (t_pan0, 0.94), (t_pan1, 1.3), (D, 1.36)]))
    return cam, 'sky42'


# ======================================================================================
# 3. WHY – coin door close-up -> flipperless playfield (luck)
FIELD_CAM = (MX + 5, 1205, 1.9)


def s_why(F, t, lt, sc, D):
    t_gam, t_lun, t_and, t_luck, t_no, t_lau = wt(sc, "Gambling"), wt(sc, "lunch"), wt(sc, "And"), wt(sc, "luck"), wt(sc, "no"), wt(sc, "launch")
    sep = 0.55
    keys = [(t_and - 0.4, 0.945, 0.6), (t_and, 0.945, 0.2), (t_and + 0.25, 0.92, 0.05), (t_and + 0.45, 0.6, 0.02), (t_and + 0.65, 0.28, 0.06),
            (t_and + 0.8, 0.16, 0.2), (t_and + 0.95, 0.36, 0.29), (t_and + 1.1, 0.14, 0.44), (t_and + 1.25, 0.4, 0.6),
            (t_and + 1.38, 0.27, 0.72), (t_no - 0.05, 0.43, 0.85), (t_no + 0.12, 0.445, 0.96)]
    b1 = ball_path(lt, keys)
    pull = keyed(lt, [(t_lau - 0.35, 0), (t_lau - 0.02, 1), (t_lau + 0.04, 0)], lambda x: x) if lt > t_lau - 0.35 else 0
    balls = [b + (1.0,) for b in [b1] if b]
    if lt > t_lau + 0.02:
        v = keyed(lt, [(t_lau + 0.02, 0.93), (D, 0.15)], lambda x: x)
        balls.append((0.945, v, 1.0))
    elif lt > t_no + 0.1:
        balls.append((0.945, 0.93, 1.0))
    arcade(F, t, sep, 0)
    hero(F, t, sep, 10, balls=balls, plunger=pull, pins=True, flippers=0.0)
    # kid's hand + nickel into the coin slot
    cx_, cy_ = MX - 33 * MS, MYB - 378 * MS
    if lt < t_and:
        hk = keyed(lt, [(0, 0.0), (0.35, 1.0), (t_gam + 0.25, 1.0), (t_gam + 0.6, 0.0)])
        cy2 = keyed(lt, [(t_gam - 0.1, cy_ - 60), (t_gam + 0.1, cy_ - 5)])
        if lt < t_gam + 0.12:
            F.add([P(ellipse(cx_, cy2, 22, 22 * abs(math.cos(lt * 9)) + 4), GOLD * 0.9, R=8, z=120, gloss=0.8)], 40)
        if hk > 0.02:
            F.add(reach_hand(cx_ + 25 + (1 - hk) * 350, cy2 - 15, math.pi * 1.0, 0.55, sleeve=rgb('#D8323F')), 41)
    # LUNCH MONEY? newspaper
    if t_lun - 0.15 < lt < t_and + 0.25:
        sp = eout((lt - t_lun + 0.15) / 0.4)
        out = keyed(lt, [(t_and, 0), (t_and + 0.25, 1)], lambda x: x * x)
        F.add(tint(newspaper(540 - out * 900, 800 - out * 200, 780 * (0.15 + 0.85 * sp), 640 * (0.15 + 0.85 * sp), ["LUNCH", "MONEY?"],
                             rot=(1 - sp) * 4 - 0.06, sub="CITY NEWS · 1942", screen=True, z=200), 0.5), 50, 0.5)
    # LUCK label + dice
    lk = pop(lt, t_luck - 0.08, 0.35)
    if lk > 0.02:
        F.add([P(text(546, 318, 190 * lk, "LUCK"), rgb('#4A2E1E'), R=8, screen=True, z=200),
               P(text(540, 310, 190 * lk, "LUCK"), GOLD, R=22, screen=True, z=220, gloss=0.5)], 60)
        F.add(dice(205, 320, 0.95 * lk, rot=lt * 5, face=int(lt * 8) % 6 + 1, screen=True, z=220), 61)
        F.add(dice(875, 320, 0.95 * lk, rot=-lt * 6, face=int(lt * 7 + 3) % 6 + 1, screen=True, z=220), 62)
    if lt < t_and - 0.15:
        cam = Camera(keyed(lt, [(0, cx_ + 60), (t_and, cx_ + 40)]), keyed(lt, [(0, cy_ - 40), (t_and, cy_ - 60)]), keyed(lt, [(0, 2.6), (t_and, 2.75)]))
    else:
        cam = Camera(keyed(lt, [(t_and - 0.15, cx_ + 40), (t_and + 0.3, FIELD_CAM[0])]), keyed(lt, [(t_and - 0.15, cy_ - 60), (t_and + 0.3, FIELD_CAM[1]), (D, FIELD_CAM[1] + 10)]),
                     keyed(lt, [(t_and - 0.15, 2.75), (t_and + 0.3, FIELD_CAM[2]), (D, FIELD_CAM[2] * 1.03)]))
    return cam, 'arc_why'


# ======================================================================================
# 4. FLIPPERS – 1947: flippers -> aim -> skill; then padlock + decades
def s_flippers(F, t, lt, sc, D):
    t19, t40, t7 = wt(sc, "nineteen"), wt(sc, "forty"), wt(sc, "seven")
    t_fl, t_aim, t_sk, t_ban, t_st, t_dec = wt(sc, "flippers"), wt(sc, "aim"), wt(sc, "skill"), wt(sc, "ban"), wt(sc, "stayed"), wt(sc, "for")
    sep = 0.4
    fk = pop(lt, t_fl - 0.1, 0.4)
    t_flick = t_aim + 0.08
    flip_l = 1.0 if t_flick < lt < t_flick + 0.25 else 0.0
    keys = [(0.0, 0.6, 0.3), (t_fl, 0.4, 0.62), (t_flick, 0.37, 0.86), (t_flick + 0.45, 0.285, 0.17)]
    b = ball_path(lt, keys)
    lane_g = pop(lt, t_flick + 0.45, 0.3) if lt < t_ban else 0
    arcade(F, t, sep, 0, dust=keyed(lt, [(t_st, 0), (D, 1)]))
    hero(F, t, sep, 10, balls=[b + (1.0,)] if b else ([(0.285, 0.17, 1.0)] if lt > t_flick else []), pins=False, flippers=fk,
         flip=(flip_l, 0), lane_glow=lane_g, lane=0, lights=keyed(lt, [(t_st, 1.0), (t_st + 0.3, 0.2)]))
    # dotted aim line
    if t_aim - 0.1 < lt < t_sk + 0.3:
        a = pinball_xy(MX, MYB, MS, 0.37, 0.86); bpt = pinball_xy(MX, MYB, MS, 0.285, 0.17)
        n = 12; dk = min(1.0, (lt - t_aim + 0.1) / 0.25)
        dots = [circle(lerp(a[0], bpt[0], i / n), lerp(a[1], bpt[1], i / n), 9) for i in range(int(n * dk) + 1)]
        F.add([P(multi(dots), GOLD, R=5, z=60, gloss=0.6)], 30)
    digits(F, [("1", t19), ("9", t19 + 0.12), ("4", t40), ("7", t7)], 540, 300, 230, lt, 40, 0, out_t=t_fl + 0.15, screen=True)
    # SKILL label + target (screen)
    sk = pop(lt, t_sk - 0.08, 0.35) * (1.0 if lt < t_ban else max(0.0, 1 - (lt - t_ban) / 0.2))
    if sk > 0.02:
        F.add([P(text(606, 318, 190 * sk, "SKILL"), rgb('#4A2E1E'), R=8, screen=True, z=200),
               P(text(600, 310, 190 * sk, "SKILL"), GOLD, R=22, screen=True, z=220, gloss=0.5)], 50)
        F.add(target_icon(200, 315, 85 * sk, screen=True, z=220), 51)
    # padlock + chain + calendar flipping the decades
    if lt > t_st - 0.1:
        pk = pop(lt, t_st - 0.1, 0.35)
        ch = [line([(MX - 300, 1080), (MX + 300, 1230)], 22), line([(MX - 300, 1240), (MX + 300, 1090)], 22)]
        F.add([P(multi(ch), rgb('#9AA4AE'), R=8, z=150, gloss=0.7)], 60)
        F.add(padlock(MX, 1175, 1.1 * pk, closed=min(1, pk), z=160), 61)
        years = ["1950", "1955", "1960", "1965", "1970", "1975"]
        k = int(min(5, max(0, (lt - t_dec) / ((D - t_dec) / 6))))
        ck = pop(lt, t_st, 0.35)
        put(F, wall_calendar(860, 560, 0.9 * ck, "YEAR", big=years[k] if lt > t_dec else "1948", head_col=RED, rot=0.04), 62, sep * 0.6)
    if lt < t_ban - 0.1:
        cam = Camera(FIELD_CAM[0], FIELD_CAM[1] + 10, FIELD_CAM[2] * 1.03 + 0.02 * lt)
    else:
        cam = Camera(keyed(lt, [(t_ban - 0.1, FIELD_CAM[0]), (t_ban + 0.4, 560)]), keyed(lt, [(t_ban - 0.1, FIELD_CAM[1] + 10), (t_ban + 0.4, 1020), (D, 1000)]),
                     keyed(lt, [(t_ban - 0.1, FIELD_CAM[2] * 1.12), (t_ban + 0.4, 1.0), (D, 1.05)]))
    return cam, 'arc_47'


# ======================================================================================
# 5–6. SHARPE + SHOT – 1976 council chamber
CX76, CYB76, CS76 = 470, 1820, 0.98
YM_X, YM_YF, YM_S = 905, 1890, 1.5
COUNCIL_X = (110, 300, 640, 830, 1000)
SHAG = rgb('#7A4A26'); SUIT76 = rgb('#B5772E')


def plunger_knob(pull):
    px, py = CX76 + 222 * CS76, CYB76 - 374 * CS76
    return (px, py + (34 + 62 * pull) * CS76 + 8 * CS76)


def chamber(F, t, lt, gid, lean=0.0, clap=0.0, bust=True):
    # wood panels + dais desk
    put(F, [P(multi([line([(x, 0), (x, 1300)], 8) for x in range(-100, 1300, 160)]), rgb('#7A3E1A'), R=3, carve=True, z=0)], gid, 0)
    put(F, [P(rrect(-200, 1300, 1600, 900, 0), rgb('#6E5A3A'), R=14, k=0.3),
            P(multi([line([(-200, 1300 + k * 80), (1400, 1300 + k * 80)], 5) for k in range(1, 9)]), rgb('#5A4A2E'), R=3, stack=True, carve=True)], gid + 1, 0, amp=0.5)
    if bust:
        put(F, [P(rrect(890, 330, 180, 24, 8), rgb('#5A321C'), R=10)], gid + 2, 0)
        put(F, marble_bust(980, 332, 0.24, nod=math.sin(t * 2.4)), gid + 3, 0)
    for i, x in enumerate(COUNCIL_X):
        yf = 700 + lean * 25
        s = 1.25 * (1 + lean * 0.06)
        pcs, _ = small_figure(x, yf, s, body=(rgb('#3E5A3A'), rgb('#4A4A5A'), rgb('#6A3A2A'), rgb('#3A4A6A'), rgb('#5A5A3A'))[i],
                              look=((540 - x) / 600, 0.6 * lean), arms=None if clap > 0.02 else 'crossed', mouth='smile' if clap > 0.02 else 'flat')
        put(F, pcs, gid + 4 + i, 0)
        if clap > 0.02:
            c = abs(math.sin(t * 22 + i))
            put(F, [P(multi([circle(x - 22 * c - 6, yf - 170, 15), circle(x + 22 * c + 6, yf - 170, 15)]), SKIN, R=10, z=60)], gid + 10 + i, 0)
    put(F, [P(rrect(-200, 560, 1600, 290, 14), rgb('#8A4E26'), R=24, gloss=0.25),
            P(multi([rrect(-180 + k * 200, 590, 170, 230, 12) for k in range(8)]), rgb('#6E3A1A'), R=6, stack=True, carve=True),
            P(rrect(-200, 548, 1600, 26, 8), rgb('#A8662E'), R=10, gloss=0.4)], gid + 16, 0)


def young_man(F, gid, hands, mouth='smile', look=(-0.8, 0.0)):
    body, arms = standing_figure(YM_X, YM_YF, YM_S, suit=SUIT76, hair=SHAG, hair_style='shag', collar='wide',
                                 tie=rgb('#6A8A3A'), hands=hands, look=look, mouth=mouth)
    put(F, body, gid, 0); put(F, arms, gid + 1, 0)
    return arms


def arrow_path(k):
    pts = [(0.945, 0.95), (0.945, 0.2), (0.93, 0.08), (0.8, 0.025), (0.6, 0.02), (0.48, 0.04), (0.445, 0.1), (0.445, 0.17)]
    W = [pinball_xy(CX76, CYB76, CS76, u, v) for u, v in pts]
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(W, W[1:])]
    tot = sum(seg); want = tot * k; out = [W[0]]; acc = 0
    for (a, b), L in zip(zip(W, W[1:]), seg):
        if acc + L >= want:
            f = (want - acc) / max(1e-6, L); out.append((lerp(a[0], b[0], f), lerp(a[1], b[1], f))); break
        out.append(b); acc += L
    return out


def s_sharpe(F, t, lt, sc, D):
    t19, t70, t6 = wt(sc, "Nineteen"), wt(sc, "seventy"), wt(sc, "six")
    t_yw, t_st, t_cou, t_call, t_mid = wt(sc, "young"), wt(sc, "stood"), wt(sc, "council"), wt(sc, "called"), wt(sc, "middle")
    lean = keyed(lt, [(t_cou - 0.1, 0), (t_cou + 0.4, 1)])
    chamber(F, t, lt, 0, lean=lean)
    digits(F, [("1", t19), ("9", t19 + 0.15), ("7", t70), ("6", t6)], 470, 245, 220, lt, 30, 0, col=rgb('#F2B632'), out_t=t_yw + 0.6)
    glow = pop(lt, t_mid - 0.15, 0.3) * bump(lt, t_mid, 0.3, 0.3)
    knob = plunger_knob(0.0)
    point = keyed(lt, [(t_call - 0.2, 0), (t_call + 0.1, 1)])
    rhand = (lerp(YM_X + 100, YM_X + 60, point), lerp(YM_YF - 160, YM_YF - 700, point))
    arms = young_man(F, 60, ((knob[0], knob[1] + 22), rhand), mouth='o' if t_call < lt < t_mid + 0.3 else 'smile', look=(-0.8, -0.4 * point))
    put(F, pinball_machine(CX76, CYB76, CS76, t, pins=False, flippers=1.0, lane_glow=min(1.0, glow), lane=1,
                           col=dict(body=rgb('#2F57B5'), art=rgb('#5A1F4A'), field=rgb('#F6EBD0'))), 40, 0)
    F.add([arms[1]], 68)
    if point > 0.05:
        F.add([P(line([(rhand[0] - 6, rhand[1] - 20), (rhand[0] - 20, rhand[1] - 70 * point)], 18), SKIN, R=8, z=80)], 69)
    # notebook on 'young writer'
    if t_yw - 0.1 < lt < t_call - 0.2:
        nk = pop(lt, t_yw - 0.1, 0.3)
        F.add([P(rrect(rhand[0] - 40 * nk, rhand[1] - 70 * nk, 80 * nk, 100 * nk, 8), WHITE, R=10, z=80),
               P(multi([line([(rhand[0] - 25 * nk, rhand[1] - 40 * nk + k * 20 * nk), (rhand[0] + 25 * nk, rhand[1] - 40 * nk + k * 20 * nk)], 4) for k in range(4)]),
                 rgb('#5A7AB0'), R=2, stack=True, carve=True)], 70)
    # glowing called-shot arrow
    if lt > t_call - 0.05:
        k = keyed(lt, [(t_call - 0.05, 0), (t_mid - 0.05, 1)], lambda x: x)
        pts = arrow_path(k)
        dots = []  # big glowing dashes
        acc = 0
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / 34))
            for i in range(n):
                if (acc + i) % 2 == 0:
                    dots.append(circle(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n), 14))
            acc += n
        F.add([P(multi(dots), GOLD, R=5, z=90, gloss=0.8)], 80)
        if k > 0.98:
            tip = pts[-1]
            F.add([P(poly([(tip[0] - 26, tip[1] - 10), (tip[0] + 26, tip[1] - 10), (tip[0], tip[1] + 26)]), GOLD, R=8, z=95, gloss=0.8)], 81)
    cam = Camera(keyed(lt, [(0, 540), (t_cou, 540), (t_call, 560), (D, 580)]), keyed(lt, [(0, 820), (t_yw, 860), (t_cou, 880), (t_call, 960), (D, 1010)]),
                 keyed(lt, [(0, 1.0), (t_cou, 1.04), (t_call, 1.08), (D, 1.18)]))
    return cam, 'chamber'


def s_shot(F, t, lt, sc, D):
    t_pul, t_plu, t_mid, t_ban, t_over = wt(sc, "pulled"), wt(sc, "plunger"), wt(sc, "Middle"), wt(sc, "ban"), wt(sc, "over")
    t_rel = t_plu + 0.05
    pull = keyed(lt, [(0, 0.1), (t_pul, 0.2), (t_rel, 1.0)], lambda x: x) if lt < t_rel else max(0.0, 1 - (lt - t_rel) / 0.06)
    keys = [(t_rel, 0.945, 0.93), (t_rel + 0.22, 0.945, 0.12), (t_rel + 0.34, 0.86, 0.035), (t_mid - 0.22, 0.6, 0.02), (t_mid - 0.08, 0.47, 0.06), (t_mid, 0.445, 0.165)]
    b = ball_path(lt, keys)
    if b is None:
        b = (0.945, 0.93) if lt < t_rel else (0.445, 0.165)
    glow = pop(lt, t_mid, 0.3)
    clap = 1.0 if lt > t_ban else 0.0
    chamber(F, t, lt, 0, lean=1.0 - clap, clap=clap)
    knob = plunger_knob(pull)
    arms = young_man(F, 60, ((knob[0], knob[1] + 22), (YM_X + 100, YM_YF - 160)), mouth='o' if lt < t_mid else 'smile')
    put(F, pinball_machine(CX76, CYB76, CS76, t, pins=False, flippers=1.0, plunger=pull, balls=[b + (1.0,)], lane_glow=glow, lane=1,
                           col=dict(body=rgb('#2F57B5'), art=rgb('#5A1F4A'), field=rgb('#F6EBD0'))), 40, 0)
    F.add([arms[1]], 68)
    # DING burst on the lane
    if lt > t_mid:
        dk = max(0.0, 1 - (lt - t_mid) / 0.4)
        lx, ly = pinball_xy(CX76, CYB76, CS76, 0.445, 0.16)
        if dk > 0:
            F.add([P(star4(lx + 70, ly - 50, 20 + 50 * (1 - dk)), rgb('#FFF3B0'), R=8, z=120, gloss=0.9),
                   P(multi([line([(lx + math.cos(a) * 60, ly + math.sin(a) * 60), (lx + math.cos(a) * (80 + 110 * (1 - dk)), ly + math.sin(a) * (60 + 110 * (1 - dk)))], 8)
                            for a in [k * math.pi / 4 for k in range(8)]]), GOLD, R=4, z=110, gloss=0.8)], 70)
    # BAN OVER stamp
    sk = pop(lt, t_over - 0.06, 0.25)
    if sk > 0.02:
        s_ = 1.6 - 0.6 * min(1, sk)
        F.add(stamp(540, 330, 1.05 * s_, "BAN OVER", rot=-0.12, col=rgb('#2E9A5A'), font="Lilita One", screen=True), 90)
    bw = pinball_xy(CX76, CYB76, CS76, *b)
    if lt < t_rel:
        cam = Camera(knob[0] - 40, knob[1] - 120, keyed(lt, [(0, 2.5), (t_rel, 2.7)]))
    elif lt < t_mid + 0.25:
        k = min(1, (lt - t_rel) / 0.12)
        cam = Camera(lerp(knob[0] - 40, bw[0], k), lerp(knob[1] - 120, bw[1] + 120, k), keyed(lt, [(t_rel, 2.7), (t_rel + 0.3, 2.2), (t_mid, 2.0)]))
    else:
        lx, ly = pinball_xy(CX76, CYB76, CS76, 0.445, 0.165)
        cam = Camera(keyed(lt, [(t_mid + 0.25, lx), (t_ban, 540)]), keyed(lt, [(t_mid + 0.25, ly + 120), (t_ban, 900)]), keyed(lt, [(t_mid + 0.25, 2.0), (t_ban, 1.0), (D, 1.03)]))
    return cam, 'chamber'


# ======================================================================================
# 7. PARALLEL – museum shelf, same question for every new game
CELLS = ((290, 800), (790, 800), (290, 1290), (790, 1290))


def bubble_q(F, x, y, k, gid, b=1.0):
    F.add(speech_bubble(x, y, 120, 120, "?", tail=(-0.6, 1.0), p=k * b, col=WHITE, size=86), gid, 0.8)


def shelf_objects(F, t, lt, ks, gid, qs=(0, 0, 0, 0), qb=1.0):
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = CELLS
    if ks[0] > 0.02:
        put(F, comic_book(ax, ay - 215 * ks[0], 1.0 * ks[0], rot=-0.05), gid, 0.45, keep=0.4)
    if ks[1] > 0.02:
        put(F, pinball_machine(bx, by, 0.335 * ks[1], t, pins=True), gid + 1, 0.85, keep=0.3)
    if ks[2] > 0.02:
        put(F, arcade_cabinet(cx, cy, 0.8 * ks[2], t), gid + 2, 0)
    if ks[3] > 0.02:
        put(F, [P(ellipse(dx, dy - 30, 200 * ks[3], 40 * ks[3]), rgb('#D9D2C4'), R=20)], gid + 3, 0)
        put(F, game_controller(dx, dy - 200 * ks[3], 1.05 * ks[3], rot=-0.08), gid + 4, 0)
    for i, (x, y) in enumerate(CELLS):
        if qs[i] > 0.02:
            bubble_q(F, x + 150, y - 420, qs[i], gid + 10 + i, qb)


def s_parallel(F, t, lt, sc, D):
    tw = (wt(sc, "Comics"), wt(sc, "pinball"), wt(sc, "arcades"), wt(sc, "video"))
    t_same, t_bad = wt(sc, "same"), wt(sc, "bad")
    # shelves
    put(F, [P(multi([rrect(-40, 815, 1160, 34, 8), rrect(-40, 1305, 1160, 34, 8)]), WOOD, R=14, gloss=0.3),
            P(multi([rrect(-60, 300, 40, 1100, 8), rrect(1100, 300, 40, 1100, 8)]), WOOD_D, R=14)], 0, 0)
    ks = tuple(pop(lt, tt - 0.08, 0.35) for tt in tw)
    qb = bump(lt, t_same, 0.35, 0.3)
    qs = tuple(pop(lt, tt + 0.15, 0.3) for tt in tw)
    shelf_objects(F, t, lt, ks, 10, qs, qb)
    bk = pop(lt, t_bad - 0.1, 0.4)
    if bk > 0.02:
        F.add(speech_bubble(540, 250, 820, 170, "BAD FOR KIDS?", tail=(0.0, 1.0), p=bk, size=100, col=WHITE, screen=True, z=200), 40)
    cams = [(290, 650, 1.6), (790, 650, 1.6), (290, 1140, 1.6), (790, 1140, 1.6)]
    keys = [[(0, cams[0][j])] for j in range(3)]
    for i in range(1, 4):
        for j in range(3):
            keys[j] += [(tw[i] - 0.18, cams[i - 1][j]), (tw[i] + 0.02, cams[i][j])]
    for j, val in enumerate((540, 960, 1.0)):
        keys[j] += [(t_same - 0.45, cams[3][j]), (t_same - 0.05, val), (D, val * (1.03 if j == 2 else 1))]
    return Camera(keyed(lt, keys[0]), keyed(lt, keys[1]), keyed(lt, keys[2])), 'museum'


# ======================================================================================
# 8. NOW – split screen THEN | NOW
L_CLIP, R_CLIP = (-200, -200, 740, 2400), (540, -200, 800, 2400)


def s_now(F, t, lt, sc, D):
    t_wk, t_m, t_17, t_new, t_q = wt(sc, "week"), wt(sc, "M"), wt(sc, "seventeen"), wt(sc, "New"), wt(sc, "question")
    sl = eout(lt / 0.3)
    # THEN half (sepia arcade + machine)
    put(F, place([P(rrect(-200, -200, 740, 1580, 0), rgb('#D9A86A'), R=8, k=0.3), P(rrect(-200, 1380, 740, 1000, 0), rgb('#8E3A30'), R=8, k=0.3)], L_CLIP), 0, 0.85)
    put(F, place(pinball_machine(270 - (1 - sl) * 500, 1690, 0.8, t, pins=True), L_CLIP), 1, 0.85, keep=0.3)
    # NOW half (fresh room)
    put(F, place([P(rrect(540, -200, 800, 1580, 0), rgb('#8FD3CF'), R=8, k=0.3), P(rrect(540, 1380, 800, 1000, 0), rgb('#B9C6D6'), R=8, k=0.3),
                  P(rrect(540, 1300, 800, 90, 0), rgb('#5FA7A8'), R=10)], R_CLIP), 2, 0)
    put(F, place([P(rrect(560, 600, 230, 22, 8), rgb('#E9E5DC'), R=10)], R_CLIP), 3, 0)
    put(F, place(marble_bust(675, 602, 0.24, nod=math.sin(t * 2.4)), R_CLIP), 4, 0)
    put(F, place([P(ellipse(820, 1340, 250, 50), rgb('#7A6AB0'), R=24), P(rrect(600, 1240, 440, 110, 40), rgb('#9A8AD0'), R=40, gloss=0.2)], R_CLIP), 5, 0)
    put(F, place(game_controller(820 + (1 - sl) * 500, 1090, 1.15, rot=-0.06 + 0.04 * math.sin(t * 2)), R_CLIP), 6, 0)
    ck = pop(lt, t_wk - 0.2, 0.35) * (1.0 if lt < t_m - 0.1 else max(0.0, 1 - (lt - t_m + 0.1) / 0.2))
    if ck > 0.02:
        put(F, wall_calendar(880, 560, 0.9 * ck, "THIS WEEK", circle_day=3, head_col=RED), 7, 0)
    bk = pop(lt, t_m - 0.08, 0.35) * bump(lt, t_17, 0.3, 0.15)
    if bk > 0.02:
        put(F, rating_badge(925, 690, 1.0 * bk, rot=0.08), 8, 0)
    # divider + THEN | NOW tags
    F.add([P(rrect(526, -50, 28, 2100, 10), rgb('#3A2E2A'), R=10, screen=True, z=150)], 20, 0.5)
    tk = min(1.0, lt / 0.25) * (1.0 if lt < t_new else max(0.0, 1 - (lt - t_new) / 0.25))
    if tk > 0.02:
        F.add(place_card(270, 1530, 0.95 * tk, "THEN", screen=True, z=160) + place_card(810, 1530, 0.95 * tk, "NOW", screen=True, z=160), 21, 0.8)
    qk = pop(lt, t_new + 0.15, 0.4) * bump(lt, t_q, 0.3, 0.12)
    if qk > 0.02:
        F.add(speech_bubble(540, 330, 860, 170, "BAD FOR KIDS?", tail=(0.0, 1.0), p=qk, size=100, screen=True, z=200), 30)
    return Camera(540, 960, keyed(lt, [(0, 1.0), (D, 1.04)])), 'split'


# ======================================================================================
# 9. LOOP – back to the 1940s arcade, hammer rises into the frame-0 pose
def s_loop(F, t, lt, sc, D):
    t_q, t_sl = wt(sc, "question"), wt(sc, "sledgehammer")
    lift = keyed(lt, [(t_sl - 0.5, 0.0), (D - 0.08, 1.0)], lambda x: 1 - (1 - min(1, max(0, x))) ** 2)
    th = lerp(TH_REST, TH0, lift)
    arcade(F, t, ARC_SEP, 0)
    hero(F, t, ARC_SEP, 10, balls=[(0.62, 0.42)], pins=False, flippers=1.0)
    mayor(F, t, th, 40, ARC_SEP, blur=0.6 if 0.1 < lift < 0.95 else 0.0)
    qk = pop(lt, 0.0, 0.3) * (1.0 if lt < t_q + 0.1 else max(0.0, 1 - (lt - t_q - 0.1) / 0.2))
    if qk > 0.02:
        F.add(speech_bubble(BGX, 640, 170, 170, "?", tail=(0.0, 1.0), p=qk * bump(lt, t_q, 0.3, 0.3), size=120, z=200), 70)
    press_cams(F, lt, flash_k(lt, D - 0.17, 0.3) * 1.0 + flash_k(lt, t_sl, 0.2), flash_k(lt, t_sl + 0.12, 0.2), 80, ARC_SEP)
    return Camera(540, keyed(lt, [(0, 1000), (D, 960)]), keyed(lt, [(0, 1.06), (D, 1.0)])), 'arc'


SCENES = {"hook": s_hook, "ban": s_ban, "why": s_why, "flippers": s_flippers, "sharpe": s_sharpe,
          "shot": s_shot, "parallel": s_parallel, "now": s_now, "loop": s_loop}
