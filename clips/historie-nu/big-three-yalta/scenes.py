"""History Did It First – The Big Three at Yalta (1945) <-> this week's three-way meeting.
Animator: clay "palace dollhouse". ONE round-table set, built twice (1945 palace room, hand-tinted / today's mint
meeting room, fresh colours) + a clay map of Europe on the same table. Real people = generic clay figures (one shared
design, identity only from flags + place cards). The hook is designed first: an EMPTY chair with a POLAND card.
The loop ends on the hook's frame-0 framing in today's room (match cut 'Who isn't in the room?' -> frame 0).
"""
from kit import *

# ======================================================================================
# palettes
E45 = dict(wall=('#EBCFA6', '#C99B6C'), wains=rgb('#8A5A34'), floor=rgb('#7A4A26'), plank=rgb('#5E3A1E'),
           top=rgb('#F1E4C8'), edge=rgb('#D9BE8E'), cloth=rgb('#E6D2A6'), wood=rgb('#6E4022'), pad=rgb('#9E2B2B'),
           suits=(rgb('#3A4466'), rgb('#4A4A52'), rgb('#5A4A3C')), hair=rgb('#5A4636'), tie=rgb('#D9A23A'),
           rug=rgb('#8E2A2A'), rug_b=rgb('#D9A23A'), glass=rgb('#9CC7D6'), curtain=rgb('#9E2B2B'),
           flags=('USA', 'UK', 'USSR'), cards=('USA', 'UK', 'USSR'))
ENOW = dict(wall=('#D3EFEA', '#93D0CC'), wains=rgb('#5FA7A8'), floor=rgb('#A9B9BD'), plank=rgb('#8FA0A6'),
            top=rgb('#FAF8F2'), edge=rgb('#C9A878'), cloth=None, wood=rgb('#E9E5DC'), pad=rgb('#2F8F9A'),
            suits=(rgb('#2E3F66'), rgb('#3B3E46'), rgb('#46566E')), hair=rgb('#4A3A30'), tie=rgb('#D9A23A'),
            rug=rgb('#F0B83A'), rug_b=rgb('#FFFFFF'), glass=rgb('#DFF3F8'), curtain=None,
            flags=('USA', 'CHINA', 'RUSSIA'), cards=('USA', 'CHINA', 'RUSSIA'))

SEAT_X = (215, 540, 865)
TCX, TCY, TRX, TRY = 540, 1010, 470, 150          # table
CHAIR_YB = 1560                                    # empty chair feet


def table_top_y(x):
    u = (x - TCX) / TRX
    return TCY - TRY * math.sqrt(max(0.0, 1 - u * u))


SEAT_YT = tuple(table_top_y(x) + 55 for x in SEAT_X)
SEAT_S = (0.95, 0.9, 0.95)


def lerp(a, b, k):
    return a + (b - a) * k


def place(pieces, ox=0.0, oy=0.0, s=1.0, clip=None):
    """Move/scale a list of pieces (draw is wrapped in a cairo transform); clip = world rect (x, y, w, h)."""
    for p in pieces:
        f = p.draw
        def d(ctx, f=f):
            ctx.save()
            if clip is not None:
                ctx.rectangle(*clip); ctx.clip()
            ctx.translate(ox, oy); ctx.scale(s, s)
            f(ctx)
            ctx.restore()
        p.draw = d; p.R *= s; p.z *= s
    return pieces


def wtn(sc, word, n=1):
    k = 0
    for w in sc["words"]:
        if w["w"].strip(",.?!:").lower() == word.lower():
            k += 1
            if k == n:
                return w["s"] - sc["start"]
    return 0.0


def bump(lt, t0, dur=0.3, amt=0.18):
    """Short springy bump (1 -> 1+amt -> 1) at t0."""
    if lt < t0 or lt > t0 + dur: return 1.0
    x = (lt - t0) / dur
    return 1 + amt * math.sin(x * math.pi) * (1 - x * 0.3)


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


def wood_table(seed=3):
    rs = np.random.RandomState(seed)
    b = make_backdrop('#A9733F', '#7A4A26', seed)
    yy, xx = np.mgrid[0:IH, 0:IW]
    warp = ndi.gaussian_filter(rs.randn(IH, IW), 30); warp /= warp.std()
    grain = np.sin((xx + warp * 18) / 7.0) * 0.5 + 0.5
    seams = (np.abs(((xx + 30) % 135) - 67) > 65).astype(np.float32)
    b = b * (1 - 0.06 * grain[..., None]) * (1 - 0.25 * seams[..., None])
    return b.astype(np.float32)


def BACKDROPS():
    w45 = striped(*E45['wall'], 4)
    return {'w45': sepia_arr(w45, 0.3), 'w45s': sepia_arr(w45, 0.85),
            'now': striped(*ENOW['wall'], 6, amt=0.025, n=7),
            'map': sepia_arr(wood_table(), 0.45),
            'sky45': sepia_arr(make_backdrop('#9FD0E6', '#F4E2BC', 21), 0.85),
            'hall': make_backdrop('#CDEBE6', '#9AD3CF', 8)}


# ======================================================================================
# the round-table room (1945 or NOW)
def room(F, t, E, g, sep=0.0, X=None, figs=(1, 1, 1), cards=(1, 1, 1), flags=(1, 1, 1), empty_card='POLAND',
         card_k=1.0, chair_rock=0.0, envelope_k=0.0, talk=True, tap=0.0, table_k=1.0, fig_k=(1, 1, 1),
         wall_piece=False, door_open=0.0, decor=True, bust=False, cal_k=0.0, medal_k=0.0, card_scale=1.0,
         look=None, chandelier=False):
    """Draws the whole room. X = (ox, oy, s, clip) placement for split screens. fig_k = per-figure bounce scale."""
    is45 = E is E45
    def put(pcs, gid, keep=0.0, amp=1.5):
        tint(pcs, sep, keep=keep)
        if X is not None: place(pcs, *X)
        F.add(pcs, g + gid, amp)

    # ---------- wall + windows ----------
    if wall_piece:
        top, bot = rgb(E['wall'][0]), rgb(E['wall'][1])
        put([P(rrect(-500, -1400, 2080, 2540, 0), (top + bot) / 2, R=8, k=0.3)], 0, amp=0)
    if is45:
        for wx in (-10, 905):
            put([P(rrect(wx, 470, 185, 380, 90), rgb('#E9DCC0'), R=22),
                 P(rrect(wx + 22, 492, 141, 336, 70), E['glass'], R=8, stack=True, k=0.3, gloss=0.5),
                 P(multi([line([(wx + 92, 500), (wx + 92, 820)], 10), line([(wx + 25, 640), (wx + 160, 640)], 10)]), rgb('#E9DCC0'), R=4, stack=True, k=0.6)], 1)
            sw = 6 * math.sin(t * 1.3 + wx)
            put([P(poly([(wx - 40, 440), (wx + 40, 440), (wx + 30 + sw, 860), (wx - 50 + sw, 860)]), E['curtain'], R=26, gloss=0.2),
                 P(poly([(wx + 145, 440), (wx + 225, 440), (wx + 235 + sw, 860), (wx + 155 + sw, 860)]), E['curtain'], R=26, gloss=0.2)], 2)
        if chandelier:
            sw = 0.05 * math.sin(t * 1.4)
            cx_, cy_ = 540 + math.sin(sw) * 330, 60 + math.cos(sw) * 330
            arms = [line([(cx_, cy_), (cx_ + dx, cy_ + 18), (cx_ + dx * 1.15, cy_ - 22)], 12) for dx in (-120, -60, 60, 120)]
            put([P(line([(540, -300), (cx_, cy_ - 30)], 10), rgb('#8A6A3A'), R=4),
                 P(multi(arms), GOLD * 0.9, R=6, gloss=0.6), P(ellipse(cx_, cy_ + 10, 46, 30), GOLD, R=20, gloss=0.6)], 12)
            fl = 1 + 0.15 * math.sin(t * 11)
            put([P(multi([rrect(cx_ + dx * 1.15 - 9, cy_ - 62, 18, 42, 6) for dx in (-120, -60, 60, 120)]), WHITE, R=6),
                 P(multi([ellipse(cx_ + dx * 1.15, cy_ - 76, 9, 16 * fl) for dx in (-120, -60, 60, 120)]), rgb('#FFC94A'), R=6, gloss=0.8)], 13, keep=0.5)
        put([P(rrect(-500, 860, 2080, 280, 0), E['wains'], R=18),
             P(multi([rrect(-480 + k * 230, 890, 190, 210, 14) for k in range(10)]), E['wains'] * 0.85, R=6, stack=True, carve=True)], 3)
    else:
        if decor:
            # city window behind the table
            put([P(rrect(290, 430, 500, 380, 18), rgb('#F4F4EE'), R=18),
                 P(rrect(310, 450, 460, 340, 10), E['glass'], R=6, stack=True, k=0.3, gloss=0.4)], 1)
            rr = random.Random(7); bl = []
            x = 315
            while x < 760:
                w = rr.uniform(40, 80); h = rr.uniform(90, 260)
                bl.append(rrect(x, 790 - h, w, h + 5, 4)); x += w + rr.uniform(4, 14)
            put([P(multi(bl), rgb('#A8C6CF'), R=6, stack=True, k=0.4),
                 P(multi([line([(540, 450), (540, 790)], 12), line([(310, 620), (770, 620)], 12)]), rgb('#F4F4EE'), R=5, stack=True, k=0.6)], 2)
            # door (left) + plant (right)
            put(door(-70, 1135, 190, 470, col=rgb('#E4DED2'), frame=rgb('#BFB6A6'), opened=door_open), 4)
            if True:
                put([P(rrect(975, 1000, 110, 135, 20), rgb('#E07A4A'), R=20),
                     P(multi([ellipse(1030 + math.cos(a) * 60, 950 + math.sin(a) * 70, 52, 22, a) for a in (-2.6, -2.0, -1.4, -0.8, -0.3, -3.0)]), rgb('#4E9A55'), R=16)], 5)
        put([P(rrect(-500, 980, 2080, 160, 0), E['wains'], R=14)], 3)
        if cal_k > 0.02:
            put(wall_calendar(930, 360, 0.95 * cal_k, "THIS WEEK", circle_day=3, head_col=rgb('#D8323F')), 6)
        if medal_k > 0.02:
            put(medal(150, 400, 78 * medal_k, "1ST"), 7, keep=1.0)
        if bust:
            put([P(rrect(40, 505, 230, 30, 10), rgb('#C9A878'), R=12), P(multi([poly([(70, 535), (90, 535), (90, 570)]), poly([(220, 535), (240, 535), (220, 570)])]), rgb('#B08F62'), R=6)], 8)
            put(marble_bust(155, 507, 0.33, nod=math.sin(t * 2.4)), 9)

    # ---------- floor + rug ----------
    put([P(rrect(-700, 1135, 2480, 2400, 0), E['floor'], R=20),
         P(multi([line([(-700, 1135 + k * 90), (1780, 1135 + k * 90)], 6) for k in range(1, 12)]), E['plank'], R=3, stack=True, carve=True)], 10, amp=0.6)
    put([P(ellipse(540, 1565, 380, 105), E['rug_b'], R=24), P(ellipse(540, 1565, 340, 86), E['rug'], R=20, stack=True, k=0.5)], 11, amp=0.6)

    # ---------- figures behind the table ----------
    backs, fronts = [], []
    for i, x in enumerate(SEAT_X):
        s = SEAT_S[i]; yt = SEAT_YT[i]
        put(chair_back(x, yt - 440 * s, s, wood=E['wood'], pad=E['pad']), 20 + i)
        k = figs[i]
        if k <= 0.02: continue
        tk = max(0.0, math.sin(t * 1.5 + i * 2.1)) ** 3 if talk else 0.0
        lk = look[i] if look is not None else ((0.9, 0) if i == 0 else (-0.9, 0) if i == 2 else (math.sin(t * 0.9) * 0.9, 0))
        b, f = seated_figure(x, yt, s * k * fig_k[i], suit=E['suits'][i], hair=E['hair'], tie=E['tie'], look=lk,
                             talk=tk, tap=tap, nod=0.5 * math.sin(t * 2.3 + i))
        put(b, 30 + i); fronts.append(f)

    # ---------- table ----------
    put(round_table(TCX, TCY + (1 - table_k) * 6, TRX * table_k, TRY * table_k, top=E['top'], edge=E['edge'], skirt=80, cloth=E['cloth']), 40, amp=0.8)
    for i, f in enumerate(fronts):
        put(f, 41 + i)
    for i, x in enumerate(SEAT_X):
        s = SEAT_S[i]; yt = SEAT_YT[i]
        if flags[i] > 0.02:
            put(desk_flag(E['flags'][i], x - 112 * s, yt + 62 * s, 0.85 * s, t + i, rise=min(1.0, flags[i])), 50 + i, keep=0.6)
        if cards[i] > 0.02:
            put(place_card(x + 6 * s, yt + 40 * s, 0.82 * s * cards[i], E['cards'][i]), 55 + i, keep=0.5)

    # ---------- the empty chair (foreground) ----------
    put(chair_front(540, CHAIR_YB, 0.95, wood=E['wood'], pad=E['pad'], rock=chair_rock), 60)
    px, py = 540 + 114, CHAIR_YB
    def rot(x, y):
        X_, Y_ = x - px, y - py
        return (px + X_ * math.cos(chair_rock) - Y_ * math.sin(chair_rock), py + X_ * math.sin(chair_rock) + Y_ * math.cos(chair_rock))
    if envelope_k > 0.02:
        ex, ey = rot(560, 1338)
        put(envelope(ex, ey, 0.62 * envelope_k, rot=chair_rock + 0.06), 62, keep=0.4)
    if empty_card and card_k > 0.02:
        cx_, cy_ = rot(540, 1255)
        is_pl = empty_card == 'POLAND'
        put(place_card(cx_, cy_, 1.05 * card_k * card_scale, empty_card, rot=chair_rock, w=300 * card_k * card_scale,
                       paper=None if is_pl else GOLD, stripe=PL_RED if is_pl else None, size=(62 if is_pl else 120) * card_k * card_scale), 61, keep=0.6)


def figs_talk_tap(lt, t0, dur=0.35):
    return max(0.0, math.sin(min(1, max(0, (lt - t0) / dur)) * math.pi))


# ======================================================================================
# 1. HOOK – 1945 room (warm, lightly tinted), empty POLAND chair, camera pushes in
def s_hook(F, t, lt, sc, D):
    t_dec, t_fut, t_room = wt(sc, "decided"), wt(sc, "future"), wt(sc, "room")
    rock = 0.035 * math.sin(t * 3.1) * (0.6 + 0.4 * math.cos(t * 0.7))
    rock += 0.05 * math.sin((lt - t_room) * 18) * math.exp(-(lt - t_room) * 4) if lt > t_room else 0
    ck = bump(lt, t_fut, 0.35, 0.16) * bump(lt, t_room, 0.3, 0.12)
    room(F, t, E45, 0, sep=0.3, chair_rock=rock, card_scale=ck, tap=figs_talk_tap(lt, t_dec))
    # yellow accent ring on 'future,' (around the card)
    rp = keyed(lt, [(t_fut - 0.02, 0), (t_fut + 0.35, 1)], lambda x: x)
    if 0 < rp < 1:
        def ring(ctx, r=170 + 90 * rp):
            ctx.set_line_width(16 * (1 - rp) + 2); ctx.save(); ctx.translate(540, 1255); ctx.scale(1.0, 0.55)
            ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore(); ctx.stroke()
        F.add([P(ring, GOLD, R=6, z=120, gloss=0.6)], 90)
    cam = Camera(540, keyed(lt, [(0, 1000), (2.4, 1030), (t_room, 1180), (D, 1192)]),
                 keyed(lt, [(0, 1.04), (2.4, 1.13), (t_room, 1.48), (D, 1.53)]))
    return cam, 'w45'


# ======================================================================================
# 2. NOW – today's meeting room
def s_now(F, t, lt, sc, D):
    t_wk, t_first, t_am, t_ch, t_ru, t_three, t_rep, t_comp, t_yal = (
        wt(sc, "week"), wt(sc, "first"), wt(sc, "America"), wt(sc, "China"), wt(sc, "Russia"),
        wt(sc, "three"), wt(sc, "Reporters"), wt(sc, "compare"), wt(sc, "Yalta"))
    flg = tuple(pop(lt, tt - 0.1, 0.4) for tt in (t_am, t_ch, t_ru))
    door_open = keyed(lt, [(0, 1.0), (t_three - 0.1, 1.0), (t_three + 0.25, 0.0)], lambda x: x * x)
    room(F, t, ENOW, 0, flags=flg, cards=flg, empty_card=None, door_open=door_open,
         cal_k=pop(lt, t_wk - 0.25, 0.4) * bump(lt, t_wk + 0.1, 0.3, 0.1), medal_k=pop(lt, t_first - 0.08, 0.4),
         fig_k=tuple(bump(lt, tt, 0.3, 0.08) for tt in (t_am, t_ch, t_ru)))
    # reporters: microphones poke in from the edges + camera flashes (screen space)
    pm = eout((lt - t_rep + 0.05) / 0.3) if lt > t_rep - 0.05 else 0
    if pm > 0:
        for k, (x0, y0, ang) in enumerate(((-120, 1250, -0.5), (1200, 1150, -2.7), (540, 2150, -1.57))):
            L = 520 * pm
            hx, hy = x0 + math.cos(ang) * L, y0 + math.sin(ang) * L
            F.add(microphone(hx, hy, ang, 1.1, screen=True, z=150), 100 + k, amp=0.8)
        for k in range(3):
            ph = (lt - t_rep - k * 0.17) / 0.18
            if 0 < ph < 1:
                fx, fy = (220, 900, 640)[k], (620, 700, 520)[k]
                F.add([P(star4(fx, fy, 160 * (1 - ph) + 40), WHITE, R=10, screen=True, z=200, gloss=0.8)], 110 + k)
    # newspaper spins in on 'compare', camera dives into it on 'Yalta'
    if lt > t_comp - 0.15:
        sp = eout((lt - t_comp + 0.15) / 0.45)
        dive = keyed(lt, [(t_yal - 0.05, 1.0), (D, 4.2)], lambda x: x ** 2.2)
        rot = (1 - sp) * 5 - 0.05
        w, h = 760 * (0.12 + 0.88 * sp) * dive, 860 * (0.12 + 0.88 * sp) * dive
        ny = 820 + (dive - 1) * 120
        F.add(newspaper(540, ny, w, h, ["A NEW", "YALTA?"], rot=rot, sub="NEWS", screen=True, z=260), 120, amp=0.5)
    cam = Camera(keyed(lt, [(0, 470), (D, 610)]), keyed(lt, [(0, 930), (D, 905)]), keyed(lt, [(0, 0.94), (D, 1.04)]))
    return cam, 'now'


# ======================================================================================
# 3. YALTA – sepia palace on the Black Sea -> dive through the window -> the Big Three
def palace(F, t, g):
    S = E45
    pcs = []
    # mountains + hill
    F.add(tint([P(poly([(-400, 1050), (-120, 640), (160, 860), (420, 600), (700, 820), (980, 580), (1500, 1050)]), rgb('#8FA6B8'), R=60)], 0.85), g)
    F.add(tint([P(smooth_poly([(-500, 1400), (-300, 1010), (300, 940), (900, 960), (1500, 1060), (1600, 1400)]), rgb('#7FA36A'), R=60)], 0.85), g + 1)
    # trees (cypress)
    F.add(tint([P(multi([ellipse(x, 960 - h / 2, 26, h / 2) for x, h in ((170, 190), (215, 150), (905, 200), (950, 160), (1000, 120))]), rgb('#4E7A4A'), R=20)], 0.85), g + 2)
    # palace (white Renaissance block + tower)
    body = [P(rrect(250, 830, 580, 210, 12), rgb('#F4EFE4'), R=30, gloss=0.2),
            P(rrect(230, 805, 620, 40, 10), rgb('#E6DDCB'), R=14),
            P(rrect(250, 650, 120, 200, 10), rgb('#F4EFE4'), R=26),
            P(poly([(240, 655), (310, 590), (380, 655)]), rgb('#C98F6A'), R=18)]
    F.add(tint(body, 0.85), g + 3)
    wins = [rrect(285 + i * 92, 860, 50, 70, 25) for i in range(6)] + [rrect(285 + i * 92, 955, 50, 62, 25) for i in range(6)] + [rrect(290, 690, 40, 70, 20)]
    F.add(tint([P(multi(wins), rgb('#6F8FA0'), R=8, stack=True, carve=True)], 0.85), g + 4)
    # sea
    F.add(tint(water(1180, t, color=rgb('#4E8DB8'), amp=12, speed=1.4, z=0, x0=-800, x1=1900), 0.85, keep=0.45), g + 5, amp=0.5)
    F.add(tint(water(1240, t + 1.2, color=rgb('#3E7AA8'), amp=14, speed=1.8, z=10, x0=-800, x1=1900), 0.85, keep=0.45), g + 6, amp=0.5)
    foam = [line([(x + 30 * math.sin(t * 1.5 + x), y), (x + 70 + 30 * math.sin(t * 1.5 + x), y)], 9)
            for x, y in ((-100, 1330), (150, 1420), (420, 1300), (700, 1390), (950, 1320), (300, 1520), (820, 1560), (40, 1600))]
    F.add(tint([P(multi(foam), WHITE, R=4, z=30, gloss=0.4)], 0.6), g + 7, amp=0.5)
    sail = 760 + 25 * math.sin(t * 0.4)
    F.add(tint([P(poly([(sail - 60, 1250), (sail + 70, 1250), (sail + 50, 1285), (sail - 45, 1285)]), WOOD, R=10, z=20),
                P(poly([(sail, 1245), (sail, 1120), (sail + 70, 1240)]), WHITE, R=12, z=20)], 0.8, keep=0.3), g + 8, amp=0.6)


def ussr_card(F, x, y, k, rk, g, t):
    """Map card: the big USSR outline with the RUSSIA part lighting up (rk 0..1)."""
    if k <= 0.02: return
    w, h = 470 * k, 300 * k
    pcs = [P(rrect(x - w / 2 + 10, y - h / 2 + 12, w, h, 16), rgb('#5A4636'), R=16, z=140),
           P(rrect(x - w / 2, y - h / 2, w, h, 16), rgb('#F3E6C8'), R=22, z=140)]
    def U(u, v): return (x + (u - 0.5) * w * 0.86, y + (v - 0.45) * h * 0.72)
    outline = [U(*p) for p in ((0.0, 0.55), (0.05, 0.3), (0.2, 0.22), (0.35, 0.05), (0.6, 0.0), (0.85, 0.08), (1.0, 0.2),
                                (0.97, 0.5), (0.8, 0.62), (0.62, 0.75), (0.45, 0.68), (0.3, 0.95), (0.12, 0.9), (0.04, 0.75))]
    pcs.append(P(smooth_poly(outline), rgb('#C9504A'), R=14, z=150))
    russia = [U(*p) for p in ((0.08, 0.32), (0.2, 0.22), (0.35, 0.05), (0.6, 0.0), (0.85, 0.08), (1.0, 0.2), (0.97, 0.5),
                              (0.8, 0.62), (0.62, 0.72), (0.45, 0.62), (0.3, 0.58), (0.18, 0.5))]
    col = rgb('#C9504A') * (1 - rk) + rgb('#F2B632') * rk
    pcs.append(P(smooth_poly(russia), col, R=12, z=160 + 20 * rk))
    pcs.append(P(text(x, y - h * 0.40, 50 * k, "USSR"), INKC, R=4, stack=True, k=0.6))
    if rk > 0.05:
        pcs.append(P(text(x + w * 0.1, y - h * 0.02, 66 * k * min(1, rk * 1.3), "RUSSIA"), INKC, R=5, stack=True, k=0.7))
    F.add(tint(pcs, 0.6, keep=0.5), g)


def s_yalta(F, t, lt, sc, D):
    t_19, t_40, t_5, t_big, t_three, t_met = wt(sc, "nineteen"), wt(sc, "forty"), wt(sc, "five"), wt(sc, "Big"), wt(sc, "Three"), wt(sc, "met")
    t_roo, t_chu, t_sta, t_sov, t_rus = wt(sc, "Roosevelt"), wt(sc, "Churchill"), wt(sc, "Stalin"), wt(sc, "Soviet"), wt(sc, "Russia")
    t_in = t_big - 0.12                       # through the window
    if lt < t_in:
        palace(F, t, 0)
        p = pop(lt, 0.0, 0.4)
        F.add(tint([P(line([(150, 1170), (150, 1170 - 150 * p)], 12), WOOD_D, R=5),
                    P(circle(150, 1170 - 150 * p, 26 * p), RED, R=18, gloss=0.6)] +
                   (place_card(150, 1170 - 215 * p, 0.85 * p, "YALTA") if p > 0.05 else []), 0.85, keep=0.5), 20)
        for i, (ch, tt) in enumerate((("1", t_19), ("9", t_19 + 0.12), ("4", t_40), ("5", t_5))):
            dp = pop(lt, tt - 0.12, 0.45)
            if dp > 0.02:
                drop = (1 - eout((lt - tt + 0.12) / 0.25)) * -260
                F.add(tint([P(text(315 + i * 150 + 6, 470 + drop + 10, 250 * dp, ch), rgb('#5A3A22'), R=10, z=0),
                            P(text(315 + i * 150, 470 + drop, 250 * dp, ch), rgb('#C2703A'), R=26, z=30, gloss=0.4)], 0.6, keep=0.5), 30 + i)
        dz = keyed(lt, [(t_in - 0.4, 1.0), (t_in, 7.0)], lambda x: x ** 3)
        cam = Camera(keyed(lt, [(0, 540), (t_in - 0.4, 560), (t_in, 562)]), keyed(lt, [(0, 830), (t_in - 0.4, 950), (t_in, 985)]),
                     keyed(lt, [(0, 1.0), (t_in - 0.4, 1.2)]) * dz)
        return cam, 'sky45'
    figs = tuple(pop(lt, tt - 0.05, 0.4) for tt in (t_big, t_three, t_met))
    fl = tuple(pop(lt, tt - 0.1, 0.4) for tt in (t_roo, t_chu, t_sta))
    room(F, t, E45, 0, sep=0.85, figs=figs, flags=fl, cards=fl, fig_k=tuple(bump(lt, tt + 0.3, 0.3, 0.1) for tt in (t_roo, t_chu, t_sta)),
         chandelier=True)
    ussr_card(F, 540, 430, pop(lt, t_sov - 0.15, 0.45), keyed(lt, [(t_rus - 0.1, 0), (t_rus + 0.15, 1)]) * bump(lt, t_rus + 0.1, 0.3, 0.15), 200, t)
    lp = lt - t_in
    cam = Camera(540, keyed(lp, [(0, 700), (0.7, 790), (D - t_in, 770)]), keyed(lp, [(0, 1.9), (0.7, 1.13), (D - t_in, 1.17)]))
    return cam, 'w45s'


# ======================================================================================
# 4–6. THE MAP – clay Europe on the table (top-down)
LON0, LAT0, KM = 10.0, 51.0, 55.0
def ll(lon, lat):
    return (540 + (lon - LON0) * KM * 0.643, 960 - (lat - LAT0) * KM)

def LL(pts, dx=0.0, dy=0.0):
    return [(x + dx, y + dy) for x, y in (ll(*p) for p in pts)]

MAIN = [(30, 60), (28, 60.5), (25, 60.2), (22.3, 60.2), (21.5, 61), (21.4, 63), (25.5, 65), (24, 65.8), (21, 64), (17.3, 62.5),
        (17.5, 61), (18.8, 59.4), (16.6, 58.4), (16.4, 56.6), (14.3, 55.6), (13, 55.4), (12.6, 56.3), (11.8, 58), (11.2, 58.9),
        (10.6, 59.4), (9.5, 59), (7, 58), (5.5, 58.8), (5, 60.5), (5, 62), (9, 63.5), (13, 66), (12, 70), (50, 70), (50, 34),
        (36, 34), (36, 36.5), (32, 36.2), (30, 36.3), (28, 36.8), (27, 38), (26.3, 39.5), (26.2, 40.4), (26, 40.9), (24, 40.8),
        (23.5, 40), (22.6, 40.5), (23.3, 39), (24, 38), (22.5, 36.5), (21.7, 36.9), (21, 38.3), (20, 39.6), (19.4, 41.8),
        (18.5, 42.5), (16, 43.5), (14.5, 45.2), (13.7, 45.6), (12.3, 45.4), (12.4, 44.2), (13.6, 43.5), (16, 41.9), (18.5, 40.1),
        (17.2, 40.5), (16.6, 39.6), (17.1, 39.0), (16.1, 38.0), (15.6, 38.0), (15.8, 39.5), (14.2, 40.8), (12.5, 41.7),
        (10.5, 42.9), (10, 44), (8.5, 44.3), (7.5, 43.8), (5, 43.3), (3.1, 43), (3.2, 42.4), (3.2, 41.9), (0.8, 41), (-0.3, 39.5),
        (0.2, 38.7), (-0.8, 37.6), (-2.1, 36.7), (-5.4, 36.1), (-6.3, 36.8), (-7.4, 37.2), (-8.9, 37), (-8.8, 38.7), (-9.4, 39.4),
        (-8.8, 42), (-9.3, 43), (-8, 43.7), (-5.8, 43.6), (-3.8, 43.5), (-1.8, 43.4), (-1.2, 46), (-2.2, 47.2), (-4.5, 47.8),
        (-4.6, 48.5), (-1.5, 48.7), (0, 49.4), (1.6, 50.9), (3.2, 51.4), (4.5, 52.5), (5, 53.4), (7, 53.6), (8.6, 53.9),
        (8.6, 55.5), (8.2, 56.6), (8.6, 57.1), (10.6, 57.7), (10.5, 56.2), (10, 55), (11, 54.2), (12.5, 54.4), (14.2, 53.9),
        (16.5, 54.6), (18.6, 54.7), (19.6, 54.4), (21, 55.3), (21.2, 56.8), (22.6, 57.6), (24.1, 57.0), (24.4, 58.3),
        (23.5, 59.2), (24.5, 59.4), (28, 59.6)]
BRITAIN = [(-5.7, 50.0), (-3.5, 50.3), (-1, 50.7), (1.3, 51.2), (1.7, 52.6), (0.3, 53.4), (-0.3, 54.5), (-1.5, 55.6),
           (-2.2, 56.5), (-1.8, 57.6), (-3.5, 58.6), (-5, 58.6), (-6.2, 57.5), (-5.6, 56.3), (-4.9, 55.0), (-3.0, 54.0),
           (-3.0, 53.3), (-4.6, 53.3), (-4.2, 52.3), (-5.2, 51.7), (-3.0, 51.4), (-4.5, 51.1)]
IRELAND = [(-6, 52.2), (-6, 53.9), (-5.7, 54.9), (-7.3, 55.3), (-10, 54.2), (-9.9, 53.4), (-10.3, 51.8), (-8.3, 51.6)]
ISLANDS = [[(12.4, 38.1), (15.6, 38.3), (15.1, 36.6), (12.5, 37.5)], [(8.1, 41.1), (9.9, 41.2), (9.7, 38.9), (8.2, 38.9)],
           [(8.4, 43.0), (9.7, 43.1), (9.5, 41.4), (8.6, 41.5)]]
BLACK_SEA = [(28.6, 44), (29.6, 45.2), (30.5, 46.5), (31.7, 46.6), (33.0, 46.0), (32.5, 45.4), (33.6, 44.4), (34.2, 44.4),
             (35.5, 45), (36.5, 45.3), (38, 44.5), (39.7, 43.6), (41.6, 41.6), (40, 41), (36, 41.7), (31, 41.1), (29, 41.2), (28, 42)]
GERMANY = [(7.0, 53.5), (8.6, 53.9), (8.9, 54.9), (9.9, 54.8), (10.9, 54.0), (12.4, 54.4), (13.7, 54.6), (14.2, 53.9),
           (14.4, 53.3), (14.1, 52.8), (14.7, 52.0), (15.0, 51.0), (14.3, 50.9), (12.1, 50.3), (12.5, 49.8), (13.8, 48.8),
           (13.0, 47.5), (10.5, 47.5), (9.6, 47.5), (7.6, 47.6), (8.2, 48.9), (6.4, 49.5), (6.1, 50.7), (5.9, 51.0),
           (6.2, 51.9), (7.0, 52.2), (7.0, 53.3)]
POLAND = [(14.2, 53.9), (15.5, 54.2), (17, 54.7), (18.4, 54.8), (19.6, 54.4), (22.8, 54.4), (23.5, 54.0), (23.9, 53.2),
          (23.6, 52.6), (23.2, 52.3), (23.6, 51.6), (24.1, 50.8), (23.5, 50.4), (22.6, 49.5), (22.9, 49.0), (21, 49.4),
          (19.5, 49.4), (18.8, 49.5), (17.6, 50.2), (16.6, 50.1), (16.3, 50.7), (15, 51), (14.7, 52), (14.1, 52.8), (14.4, 53.3)]
ZONES = {  # name: (clip polygon in lon/lat, colour, slide dir, flag kind, flag pos)
    'UK': ([(5, 56), (10.7, 56), (10.6, 51.6), (8.6, 51.4), (8.0, 50.9), (7.3, 50.3), (5, 50.3)], rgb('#4FA38A'), (-0.6, -1.0), 'UK', (8.4, 52.7)),
    'FR': ([(5, 50.3), (7.3, 50.3), (8.0, 49.4), (8.3, 48.6), (9.5, 48.2), (9.9, 47.4), (5, 47)], rgb('#9A7BC4'), (-1.0, 0.6), 'FRANCE', (6.6, 48.4)),
    'US': ([(7.3, 50.3), (8.0, 50.9), (8.6, 51.4), (10.6, 51.6), (10.0, 50.6), (12, 50.2), (16, 50.2), (16, 46), (9.9, 46), (9.9, 47.4),
            (9.5, 48.2), (8.3, 48.6), (8.0, 49.4)], rgb('#5B7FC4'), (0.4, 1.0), 'USA', (10.3, 49.2)),
    'SU': ([(10.7, 56), (16, 56), (16, 50.2), (12, 50.2), (10.0, 50.6), (10.6, 51.6), (10.7, 53.0)], rgb('#C9504A'), (1.0, -0.1), 'USSR', (12.0, 52.4)),
}
CUTS = [[(10.9, 54.0), (10.7, 53.0), (10.6, 51.6), (10.0, 50.6), (12.1, 50.3)],
        [(6.1, 50.35), (7.3, 50.3), (8.0, 50.9), (8.6, 51.4), (10.6, 51.6)],
        [(7.3, 50.3), (8.0, 49.4), (8.3, 48.6), (9.5, 48.2), (9.9, 47.55)]]
CURTAIN = [(10.9, 54.3), (10.9, 54.0), (10.7, 53.0), (10.6, 51.6), (10.0, 50.6), (12.1, 50.3), (12.5, 49.8), (13.8, 48.8),
           (15, 48.9), (16.9, 48.6), (17.0, 48.0), (16.5, 47.0), (16.4, 46.6), (13.7, 45.6)]
EAST = CURTAIN + [(19.4, 41.8), (20.6, 41.0), (22.5, 41.1), (26.3, 41.7), (28, 42), (29, 41.2), (41.6, 41.6), (50, 41), (50, 70),
                  (31, 70), (30.5, 61.5), (27, 59.8), (20, 56)]
PL_OLD = (3.2 * KM * 0.643, 0.0)                 # Poland's pre-war spot: further east
LAND = rgb('#EBD9AE'); SEA = rgb('#6FA9CC'); GER = rgb('#B98E5E'); EASTC = rgb('#79818E')
SEP_MAP = 0.25
SLAB = (-330, 60, 2240, 1900)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.close_path()


def clipped_fill(clip_pts, fill_pts, extra=None):
    def d(ctx):
        ctx.save(); _path(ctx, clip_pts); ctx.clip()
        if extra is not None:
            ctx.rectangle(*extra); ctx.clip()
        _path(ctx, fill_pts); ctx.fill(); ctx.restore()
    return d


def base_map(F, t, g, east_k=0.0, east_y=-1e9):
    """Sea slab + land. east_k>0 tints the Soviet-bloc side grey-blue down to world y=east_y (line progress)."""
    F.add(tint([P(rrect(-330, 60, 2240, 1900, 40), SEA, R=30, gloss=0.25)], SEP_MAP), g, amp=0.4)
    def waves(ctx):
        ctx.set_line_width(6); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        rr = random.Random(3)
        for k in range(26):
            x, y = rr.uniform(-300, 1850), rr.uniform(100, 1900)
            ctx.move_to(x, y); ctx.curve_to(x + 20, y - 10, x + 40, y + 10, x + 60, y); ctx.stroke()
    F.add(tint([P(waves, SEA * 0.85, R=3, stack=True, carve=True)], SEP_MAP), g + 1, amp=0.4)
    land = [P(poly(LL(MAIN)), LAND, R=22), P(poly(LL(BRITAIN)), LAND, R=20), P(poly(LL(IRELAND)), LAND, R=18)]
    land += [P(smooth_poly(LL(isl)), LAND, R=12) for isl in ISLANDS]
    F.add(place(tint(land, SEP_MAP), clip=SLAB), g + 2, amp=0.6)
    F.add(tint([P(poly(LL(BLACK_SEA)), SEA, R=10, stack=True, carve=True)], SEP_MAP), g + 3, amp=0.6)
    if east_k > 0.02:
        col = LAND * (1 - east_k) + EASTC * east_k
        F.add(place(tint([P(clipped_fill(LL(EAST), LL(MAIN), extra=(-400, -400, 2600, east_y + 400)), col, R=8, stack=True, k=0.3)], SEP_MAP), clip=SLAB), g + 4, amp=0.6)
        F.add(tint([P(poly(LL(BLACK_SEA)), SEA, R=8, stack=True, carve=True)], SEP_MAP), g + 5, amp=0.6)


def germany_pieces(F, t, lt, g, cut_t=None, zone_t=None, flag_t=None, settled=False):
    """Germany: one piece, then cut lines, then 4 zone pieces sliding apart with flags (+ Berlin cut too)."""
    if settled:
        zs = 1.0
    else:
        zs = eout((lt - zone_t) / 0.45) if (zone_t is not None and lt > zone_t) else 0.0
    gx, gy = ll(10.4, 51.2)
    if zs <= 0:
        F.add(tint([P(poly(LL(GERMANY)), GER, R=22, z=12, gloss=0.2),
                    P(line(LL(GERMANY) + LL(GERMANY[:1]), 7), GER * 0.6, R=3, stack=True, carve=True)], SEP_MAP), g, amp=0.8)
        if cut_t is not None and lt > cut_t:
            pcs = []
            for i, cut in enumerate(CUTS):
                p = keyed(lt, [(cut_t + i * 0.35, 0), (cut_t + i * 0.35 + 0.4, 1)], lambda x: x)
                if p <= 0: continue
                pts = LL(cut); n = len(pts) - 1
                m = p * n; j = int(min(n - 1, m)); f = m - j
                sub = pts[:j + 1] + [(pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f)]
                pcs.append(line(sub, 9))
            if pcs:
                F.add([P(multi(pcs), rgb('#4A3424'), R=4, stack=True, carve=True)], g + 1)
        return
    for i, (name, (clip, col, (dx, dy), fk, fpos)) in enumerate(ZONES.items()):
        off = (dx * 26 * zs, dy * 26 * zs)
        c = GER * (1 - zs) + col * zs
        F.add(tint([P(clipped_fill(LL(clip, *off), LL(GERMANY, *off)), c, R=18, z=12, gloss=0.2)], SEP_MAP, keep=0.4), g + 2 + i, amp=0.8)
        fp = 1.0 if settled else (pop(lt, flag_t + i * 0.18, 0.4) if (flag_t is not None) else 0.0)
        if fp > 0.02:
            fx, fy = ll(*fpos)
            F.add(tint(desk_flag(fk, fx + off[0], fy + off[1] + 20, 0.62, t + i, rise=fp), SEP_MAP, keep=0.6), g + 10 + i)
    # Berlin: little disc cut into 4 sectors inside the Soviet zone
    bx, by = ll(13.4, 52.5)
    bo = (26 * zs, -2.6 * zs)
    for q, col in enumerate((ZONES['FR'][1], ZONES['SU'][1], ZONES['US'][1], ZONES['UK'][1])):
        a0 = -math.pi / 2 + q * math.pi / 2
        sp = 5 * zs
        cx_, cy_ = bx + bo[0] + math.cos(a0 + math.pi / 4) * sp, by + bo[1] + math.sin(a0 + math.pi / 4) * sp
        def wedge(ctx, cx_=cx_, cy_=cy_, a0=a0):
            ctx.move_to(cx_, cy_); ctx.arc(cx_, cy_, 22, a0, a0 + math.pi / 2); ctx.close_path(); ctx.fill()
        F.add(tint([P(wedge, col * 1.1, R=6, z=30)], SEP_MAP, keep=0.4), g + 20 + q)


def poland_piece(F, t, g, off_k, label_k=1.0, east=0.0, scale=1.0):
    """Poland piece (white/red clay) at pre-war spot (off_k=1) or moved west (off_k=0)."""
    dx = PL_OLD[0] * off_k
    pts = LL(POLAND, dx)
    cx_, cy_ = ll(19.2, 52.0); cx_ += dx
    if scale != 1.0:
        pts = [(cx_ + (x - cx_) * scale, cy_ + (y - cy_) * scale) for x, y in pts]
    top = FLAG_WHITE * (1 - east) + EASTC * east
    bot = PL_RED * (1 - east) + EASTC * 0.85 * east
    F.add(tint([P(poly(pts), top, R=20, z=20, gloss=0.25),
                P(clipped_fill(pts, [(-500, cy_ + 5), (2500, cy_ + 5), (2500, 3000), (-500, 3000)]), bot, R=14, stack=True, k=0.4)],
               SEP_MAP, keep=0.5), g, amp=0.8)
    if label_k > 0.02:
        F.add([P(text(cx_ + 6, cy_ - 72 + 5, 56 * label_k * scale, "POLAND"), INKC * 0.6, R=4, z=60),
               P(text(cx_, cy_ - 72, 56 * label_k * scale, "POLAND"), WHITE, R=6, z=70, gloss=0.3)], g + 1)


def s_germany(F, t, lt, sc, D):
    t_split, t_ger, t_zones, t_areas, t_un = wt(sc, "split"), wt(sc, "Germany"), wt(sc, "zones"), wt(sc, "areas"), wt(sc, "United")
    base_map(F, t, 0)
    poland_piece(F, t, 30, 1.0, label_k=0.0)
    gb = bump(lt, t_ger, 0.3, 0.05)
    germany_pieces(F, t, lt, 40, cut_t=t_split - 0.05, zone_t=t_zones - 0.1, flag_t=t_areas)
    # wooden clay tool + hand drawing the cut lines (POV: leaning over the table)
    if t_split - 0.3 < lt < t_zones + 0.2:
        i = min(2, max(0, int((lt - t_split + 0.05) / 0.35)))
        p = keyed(lt, [(t_split - 0.05 + i * 0.35, 0), (t_split - 0.05 + i * 0.35 + 0.4, 1)], lambda x: x)
        pts = LL(CUTS[i]); n = len(pts) - 1; m = p * n; j = int(min(n - 1, m)); f = m - j
        tx, ty = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f
        out = eout((lt - t_zones) / 0.2) if lt > t_zones else 0
        ang = 2.2
        ox, oy = math.cos(ang) * 600 * out, math.sin(ang) * 600 * out
        F.add([P(line([(tx + ox, ty + oy), (tx + ox + 230 * math.cos(ang - math.pi), ty + oy + 230 * math.sin(ang - math.pi))], 18), rgb('#C99A5A'), R=8, z=120, gloss=0.4),
               P(circle(tx + ox, ty + oy, 10), rgb('#8A5A34'), R=6, z=125)], 60)
        hx, hy = tx + ox + 250 * math.cos(ang - math.pi), ty + oy + 250 * math.sin(ang - math.pi)
        F.add(reach_hand(hx, hy, ang, 0.7, sleeve=E45['suits'][0], grab=0.6, z=110), 61)
    # UNITED NATIONS banner drops in (generic, no emblem) with blank bunting
    if lt > t_un - 0.25:
        dp = eout((lt - t_un + 0.25) / 0.35)
        by = -300 + 620 * dp + 10 * math.sin(t * 3)
        bunt = []
        for k in range(9):
            x = 160 + k * 95
            bunt.append(P(poly([(x - 34, by - 40), (x + 34, by - 40), (x, by + 30)]),
                          rgb(('#E2603A', '#E6B23C', '#4E9A4A', '#3BA6A6', '#8A5BB5', '#D8323F', '#2F57B5', '#E58FB0', '#4E9A4A')[k]), R=8, screen=True, z=200))
        F.add(tint(banner(540, by + 40, 820, 210, "UNITED NATIONS", size=96, screen=True, z=210, sway=0.02 * math.sin(t * 2.2)), 0.35, keep=0.4), 70)
        F.add(tint(bunt, 0.35, keep=0.5), 71)
    cx, cy = ll(10.4, 51.0)
    cam = Camera(keyed(lt, [(0, cx - 30), (D, cx + 10)]), keyed(lt, [(0, cy + 40), (t_zones, cy + 10), (D, cy - 30)]),
                 keyed(lt, [(0, 1.45), (t_zones, 1.62), (D, 1.55)]) * gb)
    return cam, 'map'


def s_poland(F, t, lt, sc, D):
    t_pl, t_moved, t_free, t_gov, t_inv = wt(sc, "Poland"), wt(sc, "moved"), wt(sc, "free"), wt(sc, "government"), wt(sc, "invited")
    t_cut = wt(sc, "Poland's") - 0.05
    if lt < t_cut:
        base_map(F, t, 0)
        germany_pieces(F, t, lt, 40, settled=True)
        slide = keyed(lt, [(t_moved - 0.05, 1.0), (t_moved + 0.75, 0.0)])
        if lt > t_moved - 0.1:
            F.add(tint(dotted(LL(POLAND, PL_OLD[0]) + LL(POLAND[:1], PL_OLD[0]), step=26, size=9, col=rgb('#5A3A22')), SEP_MAP), 29)
        poland_piece(F, t, 30, slide, label_k=pop(lt, t_pl - 0.1, 0.4), scale=bump(lt, t_pl, 0.35, 0.12))
        # three hands (sleeves = the three suits) slide the piece west
        hk = keyed(lt, [(t_moved - 0.6, 0), (t_moved - 0.1, 1), (t_moved + 0.85, 1), (t_moved + 1.3, 0)])
        if hk > 0.01:
            dxp = PL_OLD[0] * slide
            grips = [(ll(23.3, 54.3), 2.55), (ll(24.3, 51.6), 3.14), (ll(23.0, 49.3), -2.55)]
            for k, ((gx, gy), ang) in enumerate(grips):
                back = (1 - hk) * 700
                F.add(tint(reach_hand(gx + dxp - math.cos(ang) * back, gy - math.sin(ang) * back, ang, 0.75, sleeve=E45['suits'][k],
                                      grab=0.7 if 0.98 < hk else 0.2, z=120 + k * 5), 0.35), 50 + k)
        # arrow WEST
        pa = pop(lt, t_moved + 0.2, 0.4)
        if pa > 0.02:
            ax, ay = ll(19.0, 56.4)
            F.add([P(multi([line([(ax + 140 * pa, ay), (ax - 110 * pa, ay)], 34), poly([(ax - 170 * pa, ay), (ax - 95 * pa, ay - 50 * pa), (ax - 95 * pa, ay + 50 * pa)])]),
                     GOLD, R=14, z=90, gloss=0.5),
                   ], 60)
            F.add(place_card(ax + 10, ay - 92 * pa, 0.95 * pa, "WEST", z=95), 61)
        # ballot box FREE ELECTIONS drops onto Poland
        pb = pop(lt, t_free - 0.15, 0.4)
        if pb > 0.02:
            bx, by = ll(19.0, 51.3)
            drop = (1 - eout((lt - t_free + 0.15) / 0.22)) * -400
            F.add(tint(ballot_box(bx, by + drop, 0.72 * pb, z=150), 0.35), 70)
        cx0, cy0 = ll(10.4, 51.0)
        cx1, cy1 = ll(19.2 + 3.2, 52.0)
        cx2, cy2 = ll(18.8, 52.2)
        zoom = keyed(lt, [(0, 1.55), (0.55, 1.42), (t_moved + 0.9, 1.32), (t_cut - 0.15, 1.4), (t_cut, 3.4)], lambda x: x ** 2 * (3 - 2 * x))
        cam = Camera(keyed(lt, [(0, cx0), (0.55, cx1), (t_moved - 0.05, cx1), (t_moved + 0.8, cx2)]),
                     keyed(lt, [(0, cy0), (0.55, cy1 - 30), (t_moved + 0.8, cy2 - 40), (t_cut, cy2 + 20)]), zoom)
        return cam, 'map'
    # back to the hook image (sepia): empty POLAND chair, unopened envelope on the seat
    lp = lt - t_cut
    rock = 0.02 * math.sin(t * 2.6) + (0.04 * math.sin((lt - t_inv) * 18) * math.exp(-(lt - t_inv) * 4) if lt > t_inv else 0)
    room(F, t, E45, 0, sep=0.85, chair_rock=rock, envelope_k=pop(lp, 0.05, 0.4) * bump(lt, t_inv, 0.3, 0.15),
         card_scale=bump(lt, t_inv, 0.3, 0.1), look=((-0.4, 0.5), (0, 0.6), (0.4, 0.5)))
    cam = Camera(540, keyed(lp, [(0, 1210), (D - t_cut, 1195)]), keyed(lp, [(0, 1.75), (t_inv - t_cut, 1.55), (D - t_cut, 1.62)]))
    return cam, 'w45s'


def standing_figure(x, yf, s, body, kind, t, lean=0.0, flag_k=1.0):
    """Small generic figure with crossed arms next to a little flag (cold-war standoff), eyes on the other side."""
    face = 1 if kind == 'USA' else -1
    pcs = []
    if flag_k > 0.02:
        fx = x - 85 * s * face
        pcs.append(P(line([(fx, yf - 5 * s), (fx, yf - 300 * s * flag_k)], 9 * s), WOOD_D, R=4 * s))
        pcs += flag(kind, fx - (0 if face > 0 else 115 * s * flag_k), yf - 300 * s * flag_k, 115 * s * flag_k, 75 * s * flag_k, t)
    fig, _ = small_figure(x + lean * 16 * s * face, yf, s, body, look=(face, 0), arms='crossed', mouth='flat', z=40)
    return pcs + fig


def s_coldwar(F, t, lt, sc, D):
    t_free, t_sov, t_split, t_two, t_forty, t_years, t_cold, t_war, t_stand, t_am, t_sovs = (
        wt(sc, "free"), wt(sc, "Soviet"), wt(sc, "split"), wt(sc, "two"), wt(sc, "forty"), wt(sc, "years"),
        wt(sc, "Cold"), wt(sc, "War"), wt(sc, "standoff"), wt(sc, "America"), wt(sc, "Soviets"))
    # line draws north -> south between 'split' and 'two'
    lp = keyed(lt, [(t_split - 0.35, 0), (t_two + 0.2, 1)], lambda x: x)
    pts = LL(CURTAIN); n = len(pts) - 1
    m = lp * n; j = int(min(n - 1, m)); f = m - j
    head = (pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f)
    base_map(F, t, 0, east_k=1.0 if lp > 0 else 0.0, east_y=head[1] if lp < 1 else 5000)
    germany_pieces(F, t, lt, 40, settled=True)
    east = keyed(lt, [(t_sov - 0.1, 0), (t_sov + 0.5, 1)])
    poland_piece(F, t, 30, 0.0, label_k=1.0 - eout((lt - t_split) / 0.3) if lt > t_split else 1.0, east=east)
    bx, by = ll(19.0, 51.3)
    gone = keyed(lt, [(t_split - 0.3, 0), (t_split + 0.1, 1)])
    if gone < 1:
        F.add(tint(ballot_box(bx, by - gone * 1400, 0.72, z=150), 0.35), 70)
        pk = pop(lt, t_free - 0.12, 0.35)
        if pk > 0.02:
            F.add(padlock(bx, by - 95 - gone * 1400, 0.62 * pk, closed=keyed(lt, [(t_free, 0), (t_free + 0.15, 1)]), z=200), 71)
    # the dividing line (jagged clay strip) + frost on 'Cold'
    if lp > 0:
        sub = pts[:j + 1] + [head]
        jag = []
        for a, b in zip(sub, sub[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); k = max(1, int(L / 22))
            for q in range(k):
                u = q / k; nx, ny = -(b[1] - a[1]) / (L or 1), (b[0] - a[0]) / (L or 1)
                z_ = 9 * (1 if q % 2 else -1)
                jag.append((a[0] + (b[0] - a[0]) * u + nx * z_, a[1] + (b[1] - a[1]) * u + ny * z_))
        jag.append(head)
        F.add([P(line(jag, 20), rgb('#3A3440'), R=9, z=80, gloss=0.3)], 80)
        fr = keyed(lt, [(t_cold - 0.1, 0), (t_war + 0.4, 1)])
        if fr > 0:
            rr = random.Random(12); cr = []; puff = []
            for q, (x, y) in enumerate(jag[::2]):
                if q / max(1, len(jag) // 2) > fr: break
                puff.append(circle(x + rr.uniform(-14, 14), y, rr.uniform(22, 36)))
                if q % 2 == 0:
                    cr.append(star4(x + rr.uniform(-40, 40), y + rr.uniform(-20, 20), rr.uniform(14, 26) * (1 + 0.2 * math.sin(t * 6 + q))))
            F.add([P(multi(puff), rgb('#DDEFF6'), R=14, z=70, gloss=0.5)], 81)
            F.add([P(multi(cr), WHITE, R=6, z=95, gloss=0.8)], 82)
    # standoff: two small figures face each other across the line
    pf1, pf2 = pop(lt, t_cold - 0.05, 0.4), pop(lt, t_war - 0.05, 0.4)
    lean = math.sin(min(1, max(0, (lt - t_stand) / 0.4)) * math.pi) * 1.0 if lt > t_stand else 0
    if pf1 > 0.02:
        x, y = ll(7.6, 50.4)
        F.add(standing_figure(x, y, 1.05 * pf1, rgb('#4E6E9E'), 'USA', t, lean=lean, flag_k=bump(lt, t_am, 0.35, 0.25)), 90)
    if pf2 > 0.02:
        x, y = ll(16.8, 50.4)
        F.add(standing_figure(x, y, 1.05 * pf2, rgb('#9E4E4E'), 'USSR', t, lean=-lean, flag_k=bump(lt, t_sovs, 0.35, 0.25)), 91)
    # calendar flipping 1945 -> 1989 and 40+ YEARS (screen space, over the Atlantic)
    ck = pop(lt, t_forty - 0.45, 0.35) * (1 - eout((lt - t_cold + 0.1) / 0.25) if lt > t_cold - 0.1 else 1)
    if ck > 0.02:
        years = [1945, 1950, 1955, 1960, 1965, 1970, 1975, 1980, 1985, 1989]
        yi = int(keyed(lt, [(t_forty - 0.3, 0), (t_years + 0.15, len(years) - 1)], lambda x: x) + 0.001)
        F.add(wall_calendar(225, 470, 0.92 * ck, "EUROPE", str(years[yi]), head_col=rgb('#3E5C8A'), rot=-0.05, screen=True), 100)
        pk = pop(lt, t_years, 0.4)
        if pk > 0.02:
            F.add(place_card(235, 720, 0.95 * pk, "40+ YEARS", paper=GOLD, screen=True, z=200), 101)
    pcx, pcy = ll(18.8, 52.2)
    zoom = keyed(lt, [(0, 1.4), (t_sov, 1.3), (t_split - 0.4, 1.15), (t_two + 0.2, 0.55), (t_cold - 0.2, 0.55), (t_war + 0.3, 0.95), (D, 1.02)])
    mx, my = 760, 1000
    sx, sy = ll(12.2, 50.4)
    cam = Camera(keyed(lt, [(0, pcx), (t_split - 0.4, pcx), (t_two + 0.2, mx), (t_cold - 0.2, mx), (t_war + 0.3, sx), (D, sx + 10)]),
                 keyed(lt, [(0, pcy - 40), (t_split - 0.4, pcy - 40), (t_two + 0.2, my), (t_cold - 0.2, my), (t_war + 0.3, sy - 120), (D, sy - 130)]), zoom)
    return cam, 'map'


# ======================================================================================
# 7. PARALLEL – THEN | NOW split screen -> out through the door into the hallway
SPLIT_S, SPLIT_OY = 0.56, 360
SPLIT_OX = (270 - 540 * SPLIT_S, 810 - 540 * SPLIT_S)
HEADS = [(x, yt - 300 * s) for x, yt, s in zip(SEAT_X, SEAT_YT, SEAT_S)]


def dashed_ellipse(cx, cy, rx, ry, p, n=34, w=10):
    segs = []
    for q in range(0, n, 2):
        if q / n > p: break
        a0, a1 = q / n * 2 * math.pi + math.pi / 2, (q + 1) / n * 2 * math.pi + math.pi / 2
        segs.append(line([(cx + math.cos(a0) * rx, cy + math.sin(a0) * ry), (cx + math.cos((a0 + a1) / 2) * rx, cy + math.sin((a0 + a1) / 2) * ry),
                          (cx + math.cos(a1) * rx, cy + math.sin(a1) * ry)], w))
    return multi(segs)


def s_parallel(F, t, lt, sc, D):
    t_diff, t_pat, t_three, t_pow, t_lead, t_one, t_table, t_out, t_wait = (
        wt(sc, "different"), wt(sc, "pattern"), wt(sc, "three"), wt(sc, "powerful"), wt(sc, "leaders"),
        wt(sc, "one"), wt(sc, "table"), wt(sc, "outside"), wt(sc, "waiting"))
    slide = eout(lt / 0.45)
    dl, dr = -600 * (1 - slide), 600 * (1 - slide)
    fk = tuple(bump(lt, tt, 0.3, 0.14) for tt in (t_three, t_pow, t_lead))
    tk = bump(lt, t_table, 0.3, 0.06)
    nb = bump(lt, t_diff, 0.3, 0.05)
    S = SPLIT_S
    room(F, t, E45, 0, sep=0.85, X=(SPLIT_OX[0] + dl, SPLIT_OY, S, (-2000, -2000, 2540 + dl, 6000)),
         wall_piece=True, fig_k=fk, table_k=tk)
    room(F, t, ENOW, 300, sep=0.0, X=(SPLIT_OX[1] + dr - 335 * (nb - 1), SPLIT_OY - 560 * (nb - 1), S * nb, (540 + dr, -2000, 5000, 6000)),
         wall_piece=True, empty_card=None, fig_k=fk, table_k=tk, cal_k=0.0)
    # divider + labels
    F.add([P(rrect(529, -1000, 22, 4000, 8), rgb('#3A2E2A'), R=10, z=60)], 600, amp=0.5)
    for k, (x, txt, paper) in enumerate(((270 + dl, "1945", rgb('#E9D3A8')), (810 + dr, "NOW", WHITE))):
        F.add(tint(place_card(x, 560, 1.3, txt, paper=paper, z=40), 0.6 if k == 0 else 0.0), 601 + k)
    # 'pattern': the same shape on both sides – gold dashed ring round each table, '?' token on the divider (a question, not a verdict: the script says today's world is different)
    pp = keyed(lt, [(t_pat - 0.1, 0), (t_pat + 0.45, 1)], lambda x: x)
    if pp > 0:
        for side, ox in ((0, SPLIT_OX[0] + dl), (1, SPLIT_OX[1] + dr)):
            cx, cy = ox + TCX * S, SPLIT_OY + (TCY + 20) * S
            F.add([P(dashed_ellipse(cx, cy, (TRX - 5) * S, (TRY + 45) * S, pp, w=9), GOLD, R=4, z=150, gloss=0.6)], 610 + side)
        ep = pop(lt, t_pat, 0.4)
        ey = SPLIT_OY + TCY * S
        F.add([P(circle(540, ey, 62 * ep), GOLD, R=26, z=200, gloss=0.6),
               P(text(540, ey + 4 * ep, max(1.0, 92 * ep), "?"), INKC, R=6, stack=True, k=0.6)], 615)
    # 'three powerful leaders': gold markers pop over each head, both sides
    for i, tt in enumerate((t_three, t_pow, t_lead)):
        mp = pop(lt, tt - 0.05, 0.35) * (1 - eout((lt - t_out + 0.8) / 0.3) if lt > t_out - 0.8 else 1)
        if mp > 0.02:
            for side, ox in ((0, SPLIT_OX[0] + dl), (1, SPLIT_OX[1] + dr)):
                hx, hy = ox + HEADS[i][0] * S, SPLIT_OY + (HEADS[i][1] - 105) * S - 8 * abs(math.sin(t * 6 + i))
                F.add([P(poly([(hx - 22 * mp, hy - 34 * mp), (hx + 22 * mp, hy - 34 * mp), (hx, hy)]), GOLD, R=8, z=160, gloss=0.6)], 620 + i * 2 + side)
    # hallway (world x > 1080): closed door, small generic figures with BLANK flags looking at the door, ticking clock
    HX = 1080
    F.add([P(rrect(HX, -1000, 1500, 2135, 0), rgb('#B5DFDA'), R=10, k=0.3), P(rrect(HX, 1135, 1500, 1200, 0), ENOW['floor'], R=14),
           P(rrect(HX, 980, 1500, 155, 0), ENOW['wains'], R=12),
           P(multi([line([(HX, 1135 + k * 90), (HX + 1500, 1135 + k * 90)], 6) for k in range(1, 10)]), ENOW['plank'], R=3, stack=True, carve=True)], 700, amp=0.5)
    F.add(door(HX + 70, 1135, 240, 540, col=rgb('#E4DED2'), frame=rgb('#BFB6A6')), 701)
    F.add(wall_clock(HX + 760, 560, 85, t * 3), 702)
    cols = ('#4E9A4A', '#E2603A', '#8A5BB5', '#E6B23C', '#3BA6A6')
    for k in range(5):
        x = HX + 440 + k * 158
        yb = 1300 - 8 * abs(math.sin(t * 2.5 + k * 1.3)) * (k % 2)
        c = rgb(cols[k])
        fig, hand = small_figure(x, yb, 1.25, c, look=(-1, -0.2 if k % 2 else 0), arms='hold')
        sway = 0.07 * math.sin(t * 2 + k)
        top = (hand[0] + math.sin(sway) * 230, hand[1] - 230)
        F.add([P(line([(hand[0], hand[1] + 120), top], 9), WOOD_D, R=4, z=20)] +
              flag('BLANK', top[0], top[1], 125, 80, t + k, col=c * 1.05, z=20), 710 + k)
        F.add(fig, 720 + k)
    pan = keyed(lt, [(t_out - 0.65, 0), (t_out + 0.25, 1)])
    cam = Camera(keyed(pan, [(0, 540), (1, HX + 620)]) + 8 * math.sin(lt * 0.9), keyed(pan, [(0, 960), (1, 1010)]),
                 keyed(lt, [(0, 1.0), (t_out - 0.65, 1.04), (t_out + 0.25, 1.1), (D, 1.14)]))
    return cam, 'hall'


# ======================================================================================
# 8. LOOP – today's room, the empty chair gets a '?' card; ends on the hook's frame-0 framing
def s_loop(F, t, lt, sc, D):
    t_table, t_room = wt(sc, "table"), wt(sc, "room")
    rock = 0.035 * math.sin(t * 3.1) * (0.6 + 0.4 * math.cos(t * 0.7))
    ck = pop(lt, t_room - 0.12, 0.4)
    room(F, t, ENOW, 0, empty_card='?' if ck > 0.02 else None, card_k=ck, chair_rock=rock, table_k=bump(lt, t_table, 0.3, 0.05),
         cal_k=1.0, bust=True)
    cam = Camera(540, keyed(lt, [(0, 950), (D, 1000)]), keyed(lt, [(0, 0.92), (D, 1.04)]))
    return cam, 'now'


SCENES = dict(hook=s_hook, now=s_now, yalta=s_yalta, germany=s_germany, poland=s_poland, coldwar=s_coldwar,
              parallel=s_parallel, loop=s_loop)


def sfx(scenes, add, lib):
    for s in scenes:
        st, b = s["start"], s["beat"]
        if b == "hook":
            add(lib["boom"], st + wt(s, "room"), 0.12)
        if b == "now":
            for w in ("America", "China", "Russia"):
                add(lib["pop"], st + wt(s, w) - 0.1, 0.10)
            add(lib["boom"], st + wt(s, "three") + 0.2, 0.18)                 # door shuts
            add(lib["clink"], st + wt(s, "Reporters"), 0.12)
            add(lib["whoosh"], st + wt(s, "compare") - 0.15, 0.18)
            add(lib["whoosh"], st + wt(s, "Yalta") - 0.05, 0.22)
        if b == "yalta":
            for w in ("nineteen", "forty", "five"):
                add(lib["clink"], st + wt(s, w), 0.12)
            add(lib["whoosh"], st + wt(s, "Big") - 0.4, 0.22)
            for w in ("Roosevelt", "Churchill", "Stalin"):
                add(lib["pop"], st + wt(s, w) - 0.1, 0.10)
        if b == "germany":
            add(lib["whoosh"], st + wt(s, "split"), 0.12)
            add(lib["clink"], st + wt(s, "zones"), 0.12)
            add(lib["whoosh"], st + wt(s, "United") - 0.25, 0.15)
        if b == "poland":
            add(lib["whoosh"], st + wt(s, "moved"), 0.15)
            add(lib["boom"], st + wt(s, "free") + 0.05, 0.15)
            add(lib["whoosh"], st + wt(s, "Poland's") - 0.2, 0.2)
        if b == "coldwar":
            add(lib["clink"], st + wt(s, "free") + 0.12, 0.2)               # padlock
            add(lib["whoosh"], st + wt(s, "split") - 0.3, 0.15)
            x = st + wt(s, "forty") - 0.3
            while x < st + wt(s, "years") + 0.15:
                add(lib["clink"] * 0.5, x, 0.08); x += 0.09
        if b == "parallel":
            add(lib["whoosh"], st + 0.05, 0.15)
            add(lib["whoosh"], st + wt(s, "outside") - 0.6, 0.2)
            x = st + wt(s, "outside")
            while x < s["end"]:
                add(lib["clink"] * 0.4, x, 0.06); x += 1 / 3
        if b == "loop":
            add(lib["pop"], st + wt(s, "room") - 0.12, 0.12)
