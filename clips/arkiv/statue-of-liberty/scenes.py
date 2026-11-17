"""Historie – Why does America have the Statue of Liberty?  (Animator: clay studio, POV shots, whip-pans)"""
from kit import *


# ---------------- backdrops ----------------
def wall(c1, c2, stripes=None, seed=3):
    b = make_backdrop(c1, c2, seed)
    if stripes:
        xx = np.arange(IW)[None, :, None]
        b = b * (1 - stripes * (np.sin(xx / IW * 2 * np.pi * 9) > 0.6))
    return b.astype(np.float32)

def BACKDROPS():
    return {'harbor': make_backdrop('#9FD4EC', '#F7E3BC', 21),
            'room': wall('#E9C99A', '#B9875A', stripes=0.06, seed=4),
            'workshop': wall('#B98A5E', '#6E4A30', stripes=0.08, seed=8),
            'sky': make_backdrop('#8FCDEB', '#E6F2F0', 9),
            'sunset': make_backdrop('#F49A6C', '#FFE0A3', 12)}


def clouds(F, t, ys=(260, 420), gid=900, drift=12, offx=0):
    rr = random.Random(gid)
    for k in range(4):
        cx = (rr.uniform(-200, 1300) + t * drift * (1 + k * 0.3)) + offx
        cy = rr.uniform(*ys); s = rr.uniform(0.7, 1.2)
        pcs = [P(circle(cx + dx * s, cy + dy * s, r * s), WHITE, R=r * s * 0.8, z=0) for dx, dy, r in
               [(-70, 10, 55), (0, -20, 75), (75, 5, 60), (20, 25, 60)]]
        F.add(pcs, gid + k)

def island_and_water(F, t, y=1250, gid=200):
    F.add([P(ellipse(540, y + 10, 520, 80), rgb('#7DA65A'), R=50)], gid)
    F.add(water(y + 40, t), gid + 1, amp=0.5)

def skyline(F, y=1200, gid=300):
    rr = random.Random(5); x = -300; pcs = []
    while x < 1500:
        w = rr.uniform(60, 130); h = rr.uniform(80, 240)
        pcs.append(P(rrect(x, y - h, w, h + 40, 6), rgb('#8EA6B8'), R=14, z=0))
        x += w + rr.uniform(5, 30)
    F.add(pcs, gid)


# ---------------- scenes ----------------
def s_hook(F, t, lt, sc, D):
    tg, tf = wt(sc, "gift"), wt(sc, "France")
    skyline(F, 1205)
    clouds(F, t)
    island_and_water(F, t, 1250)
    peds, bottom = pedestal(540, 713, 0.75)
    F.add(peds, 10)
    F.add(statue(540, 713, 0.75, PATINA, t), 11)
    # gift ribbon on pedestal
    p = pop(lt, tg - 0.1, 0.4)
    if p > 0.02:
        bx, by = 540, 900
        F.add([P(line([(bx, 713 + 80), (bx, 1240)], 40 * p), RED, R=16, z=60),
               P(ellipse(bx - 70 * p, by, 70 * p, 40 * p, 0.3), RED, R=26, z=70),
               P(ellipse(bx + 70 * p, by, 70 * p, 40 * p, -0.3), RED, R=26, z=70),
               P(circle(bx, by, 30 * p), RED * 0.85, R=22, z=80)], 20)
    pf = pop(lt, tf - 0.15, 0.45)
    if pf > 0.02:
        F.add(french_flag(820, 1130 - 260 * pf, 170, 105, t), 21)
    # POV: bow of our little boat (screen space)
    rock = 0.035 * math.sin(t * 1.8)
    def r(px, py):
        dx, dy = px - 540, py - 1990
        return (540 + dx * math.cos(rock) - dy * math.sin(rock), 1990 + dx * math.sin(rock) + dy * math.cos(rock))
    bow = [r(170, 1990), r(540, 1600), r(910, 1990)]
    F.add([P(poly(bow), WOOD, R=60, screen=True, z=120),
           P(line([r(260, 1990), r(540, 1665), r(820, 1990)], 26), WOOD_D, R=10, screen=True, stack=True, k=0.6)], 30, amp=0.8)
    cam = Camera(540, keyed(lt, [(0, 1050), (2.6, 470), (D, 440)]), keyed(lt, [(0, 1.55), (2.6, 1.0), (D, 0.97)]))
    return cam, 'harbor'


def s_idea(F, t, lt, sc, D):
    t65, tidea, tfree, tfr = wt(sc, "1865"), wt(sc, "idea"), wt(sc, "freedom"), wt(sc, "friendship")
    # floor
    F.add([P(rrect(-600, 1500, 2300, 900, 10), rgb('#8A5A34'), R=40)], 1)
    # picture frame with the year
    p = pop(lt, t65 - 0.15, 0.4)
    F.add([P(rrect(170, 380, 330, 210, 18), WOOD_D, R=24), P(rrect(195, 405, 280, 160, 10), rgb('#F3E3C3'), R=8, stack=True, k=0.4)], 2)
    if p > 0.02:
        F.add([P(text(335, 487, 110 * p, "1865"), RED * 0.9, R=12, stack=True, k=0.7)], 3)
    # professor
    up = eout((lt - tidea + 0.2) / 0.3)
    pcs, hands = person(390, 1560, 1.55, body=rgb('#3B3F5C'), hair=rgb('#D9D6CF'), mustache=True, glasses=True,
                        arm_l=(1.9, 0.3), arm_r=(-0.6 - 1.0 * up, -0.5 * up), look=(1, -1))
    F.add(pcs, 4)
    # table + candle (in front)
    F.add([P(rrect(150, 1290, 520, 50, 14), WOOD, R=20, z=40), P(line([(200, 1330), (200, 1540)], 34), WOOD_D, R=16, z=40),
           P(line([(620, 1330), (620, 1540)], 34), WOOD_D, R=16, z=40)], 5)
    fl = 1 + 0.12 * math.sin(t * 11)
    F.add([P(rrect(560, 1180, 34, 110, 10), WHITE, R=16, z=70), P(ellipse(577, 1155, 14, 30 * fl), GOLD, R=12, z=90, gloss=0.6)], 6)
    # thought bubble
    pb = pop(lt, tidea - 0.1, 0.5)
    if pb > 0.02:
        bx, by = 730, 800
        blobs = [(-150, 20, 110), (-40, -50, 140), (100, -30, 125), (170, 60, 100), (40, 80, 120), (-110, 100, 95)]
        F.add([P(circle(bx + dx * pb, by + dy * pb, r * pb), WHITE, R=r * 0.6 * pb, z=100) for dx, dy, r in blobs] +
              [P(circle(560, 1010, 26 * pb), WHITE, R=18, z=100), P(circle(500, 1090, 16 * pb), WHITE, R=12, z=100)], 7)
        pfl = pop(lt, tfree - 0.2, 0.4)
        if pfl > 0.02:
            F.add(lift(us_flag(bx - 200, by - 40, 150 * pfl, 95 * pfl, t, pole=False), 130), 8)
        pfr = pop(lt, tfr - 0.25, 0.4)
        if pfr > 0.02:
            F.add(lift(french_flag(bx + 70, by - 40, 150 * pfr, 95 * pfr, t, pole=False), 130), 9)
            F.add([P(heart(bx + 15, by + 120, 40 * pfr * (1 + 0.12 * E.beat(t))), RED, R=28, z=180, gloss=0.4)], 10)
    cam = Camera(keyed(lt, [(0, 470), (D, 600)]), keyed(lt, [(0, 1250), (D, 1080)]), keyed(lt, [(0, 1.15), (D, 1.25)]))
    return cam, 'room'



def s_sculpt(F, t, lt, sc, D):
    tb = wt(sc, "building")
    F.add([P(rrect(-600, 1560, 2300, 900, 10), rgb('#7A5532'), R=40)], 1)
    pov = lt > tb - 0.15
    if not pov:
        # wide: Bartholdi next to the giant copper head on a scaffold
        F.add([P(rrect(560, 1250, 420, 40, 8), WOOD, R=16), P(line([(600, 1290), (600, 1570)], 30), WOOD_D, R=14),
               P(line([(940, 1290), (940, 1570)], 30), WOOD_D, R=14)], 2)
        F.add(statue(770, 1100 + 720 * 1.6, 1.6, COPPER, t, head_only=True), 3)
        sw = math.sin(t * 9)
        pcs, hands = person(330, 1580, 1.2, body=rgb('#5B4632'), hat='beret', hat_col=rgb('#2B2B3A'), mustache=True,
                            hair=rgb('#3A2A20'), arm_l=(0.9, 0.4), arm_r=(-1.3 + 0.5 * sw, 0.3), look=(1, 0))
        F.add(pcs, 4)
        hx, hy = hands[1]
        a = -1.0 + 0.5 * sw
        F.add([P(line([(hx, hy), (hx + math.cos(a) * 110, hy + math.sin(a) * 110)], 18), WOOD, R=8, z=60),
               P(rrect(hx + math.cos(a) * 110 - 30, hy + math.sin(a) * 110 - 22, 60, 44, 8, rot=a + 1.57), IRON, R=14, z=70)], 5)
        cam = Camera(keyed(lt, [(0, 520), (tb, 600)]), 1080, keyed(lt, [(0, 1.0), (tb, 1.08)]))
    else:
        lp = lt - (tb - 0.15)
        F.add(statue(540, 1080 + 720 * 3.0, 3.0, COPPER, t, head_only=True), 3)
        # POV hands: chisel (left) and swinging hammer (right) in screen space
        ph = (lp * 2.2) % 1
        sw = math.sin(ph * 2 * math.pi)
        hit = ph < 0.08
        SLEEVE = rgb('#5B4632')
        F.add([P(line([(150, 2050), (330, 1760)], 170), SLEEVE, R=70, screen=True, z=130),
               P(line([(1000, 2050), (px_ := 820, 1800)], 170), SLEEVE, R=70, screen=True, z=130)], 29, amp=0.7)
        F.add([P(ellipse(330, 1700, 90, 120, 0.4), SKIN, R=60, screen=True, z=150),
               P(ellipse(395, 1640, 30, 55, -0.6), SKIN, R=26, screen=True, z=160),
               P(line([(380, 1610), (520, 1300)], 26), rgb('#9AA4AE'), R=12, screen=True, z=170, gloss=0.6)], 30, amp=0.7)
        a = -2.2 + 0.7 * sw
        px, py = 820, 1750
        hx, hy = px + math.cos(a) * 330, py + math.sin(a) * 330
        F.add([P(ellipse(px, py, 95, 120, -0.4), SKIN, R=60, screen=True, z=150),
               P(line([(px, py), (hx, hy)], 34), WOOD, R=14, screen=True, z=160),
               P(rrect(hx - 70, hy - 45, 140, 90, 14, rot=a + 1.57), IRON, R=30, screen=True, z=170, gloss=0.4)], 31, amp=0.7)
        if hit:
            for k in range(8):
                ang = k * 0.8 + ph * 20
                rr = 40 + ph * 900
                F.add([P(circle(520 + math.cos(ang) * rr, 1290 + math.sin(ang) * rr * 0.7, 9), GOLD, R=7, screen=True, z=200, gloss=0.8)], 40 + k)
        shake = 8 if hit else 0
        cam = Camera(540 + shake, 1000 + shake * 0.5, keyed(lp, [(0, 1.0), (D - tb, 1.1)]))
    return cam, 'workshop'


def iron_skeleton(cx, yb, s):
    pcs = []
    pts_l = [(cx - 40 * s, yb), (cx - 40 * s, yb - 900 * s)]
    pts_r = [(cx + 40 * s, yb), (cx + 40 * s, yb - 900 * s)]
    pcs.append(P(line(pts_l, 26 * s), IRON, R=12 * s, gloss=0.35))
    pcs.append(P(line(pts_r, 26 * s), IRON, R=12 * s, gloss=0.35))
    for k in range(9):
        y0 = yb - k * 100 * s; y1 = y0 - 100 * s
        pcs.append(P(line([(cx - 40 * s, y0), (cx + 40 * s, y1)], 12 * s), IRON, R=6 * s, gloss=0.35))
    outline = [(cx - 150 * s, yb), (cx - 120 * s, yb - 300 * s), (cx - 110 * s, yb - 520 * s), (cx - 70 * s, yb - 640 * s),
               (cx, yb - 780 * s), (cx + 70 * s, yb - 640 * s), (cx + 115 * s, yb - 500 * s), (cx + 135 * s, yb - 260 * s), (cx + 165 * s, yb)]
    pcs.append(P(line(outline, 14 * s), IRON * 1.2, R=7 * s, gloss=0.35))
    for k in range(1, 7):
        y = yb - k * 110 * s
        w = 140 * s - k * 8 * s
        pcs.append(P(line([(cx - w, y), (cx + w, y)], 10 * s), IRON * 1.2, R=5 * s, gloss=0.35))
    pcs.append(P(line([(cx + 40 * s, yb - 640 * s), (cx + 110 * s, yb - 770 * s), (cx + 135 * s, yb - 900 * s)], 18 * s), IRON, R=8 * s, gloss=0.35))
    return pcs

def eiffel_tower(x, yb, s):
    col = rgb('#8C6542')
    pcs = []
    pcs.append(P(poly([(x - 170 * s, yb), (x - 40 * s, yb - 420 * s), (x - 18 * s, yb - 420 * s), (x - 110 * s, yb)]), col, R=14 * s))
    pcs.append(P(poly([(x + 170 * s, yb), (x + 40 * s, yb - 420 * s), (x + 18 * s, yb - 420 * s), (x + 110 * s, yb)]), col, R=14 * s))
    pcs.append(P(rrect(x - 130 * s, yb - 200 * s, 260 * s, 26 * s, 6 * s), col, R=10 * s))
    pcs.append(P(rrect(x - 65 * s, yb - 430 * s, 130 * s, 22 * s, 6 * s), col, R=8 * s))
    pcs.append(P(poly([(x - 45 * s, yb - 420 * s), (x + 45 * s, yb - 420 * s), (x + 8 * s, yb - 760 * s), (x - 8 * s, yb - 760 * s)]), col, R=12 * s))
    pcs.append(P(line([(x, yb - 760 * s), (x, yb - 830 * s)], 8 * s), col, R=4 * s))
    def arch(ctx):
        ctx.arc(x, yb + 10 * s, 85 * s, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()
    pcs.append(P(arch, col, R=8 * s, stack=True, carve=True))
    return pcs

def s_eiffel(F, t, lt, sc, D):
    tsk, teif, tyep, ttow = wt(sc, "skeleton"), wt(sc, "Gustave"), wt(sc, "Yep"), wt(sc, "Tower")
    clouds(F, t, gid=920)
    F.add([P(rrect(-800, 1560, 2900, 900, 10), rgb('#9DB27A'), R=40)], 1)
    F.add(iron_skeleton(640, 1560, 1.15), 2)
    # wrench-turning Eiffel
    pe = pop(lt, teif - 0.3, 0.45)
    sw = math.sin(t * 7)
    pcs, hands = person(330, 1590, 1.25 * max(0.05, pe), body=rgb('#2F3446'), hat='tophat', beard=rgb('#6B6B6B'),
                        hair=rgb('#6B6B6B'), arm_r=(-0.4 + 0.25 * sw, -0.3), arm_l=(1.8, 0.2), look=(1, -0.5))
    if pe > 0.05:
        F.add(pcs, 3)
        hx, hy = hands[1]
        F.add([P(line([(hx, hy), (hx + 90, hy - 30 + 20 * sw)], 18), rgb('#9AA4AE'), R=8, z=60, gloss=0.5)], 4)
    pt = keyed(lt, [(ttow - 0.5, 0), (ttow + 0.1, 1)], eout) if lt > ttow - 0.5 else 0
    if pt > 0:
        F.add(eiffel_tower(1180, 1560 + (1 - pt) * 900, 1.2), 5)
    cam = Camera(keyed(lt, [(0, 540), (tyep - 0.1, 540), (tyep + 0.5, 930)]), keyed(lt, [(0, 1050), (tyep + 0.5, 1080)]),
                 keyed(lt, [(0, 1.0), (tsk + 0.3, 1.12), (teif, 1.0), (tyep + 0.5, 0.9)]))
    return cam, 'sky'


def s_ship(F, t, lt, sc, D):
    tapart, t214, tship, tocean = wt(sc, "apart"), wt(sc, "214"), wt(sc, "shipped"), wt(sc, "ocean")
    # A: crates on a dock (world x ~ 540)
    F.add([P(rrect(-700, 1500, 2400, 900, 10), rgb('#8A6A4A'), R=40)], 1)
    for k, (dx, dy) in enumerate([(-260, 0), (-90, 0), (80, 0), (250, 0), (-175, -160), (-5, -160), (165, -160), (80, -320)]):
        p = pop(lt, 0.15 + k * 0.08, 0.3)
        if p > 0.02:
            F.add(crate(540 + dx, 1500 + dy, 165 * p, 160 * p), 10 + k)
    # copper parts dropping into the crates
    for k, (px, kind) in enumerate([(380, 'head'), (700, 'torch')]):
        drop = keyed(lt, [(tapart, -500), (tapart + 0.6, 1200)], lambda x: x * x) if lt > tapart else -500
        if -400 < drop < 1150:
            if kind == 'head':
                F.add(statue(px, drop + 720 * 0.7, 0.7, COPPER, t, head_only=True), 30)
            else:
                F.add([P(line([(px, drop), (px + 40, drop - 260)], 46), COPPER, R=22), P(ellipse(px + 45, drop - 275, 50, 22), COPPER, R=16)], 31)
    p = pop(lt, t214 - 0.2, 0.45)
    if p > 0.02:
        F.add([P(text(540, 1080, 230 * p, "214"), GOLD, R=22, gloss=0.5, z=30)], 40)
    # B: the ship at sea (world x ~ 3000)
    F.add(water(1350, t, amp=22, speed=2.0, x0=1900, x1=4600), 50, amp=0.5)
    sx = 3000 + (lt - tship) * 160
    F.add(ship(sx, 1330, 1.1, t), 51)
    F.add(water(1420, t + 1.3, color=rgb('#3478B2'), amp=26, speed=2.4, z=60, x0=1900, x1=4600), 52, amp=0.5)
    clouds(F, t, gid=940, offx=2600)
    cx = keyed(lt, [(0, 540), (tship - 0.3, 540), (tship + 0.05, sx - 20)], lambda x: x * x * (3 - 2 * x))
    if lt > tship + 0.05: cx = sx - 20 + 40 * math.sin(lt)
    cam = Camera(cx, keyed(lt, [(0, 1150), (t214, 1250), (tship, 1100)]), keyed(lt, [(0, 1.0), (t214 + 0.2, 1.15), (tship, 0.95)]))
    return cam, 'sky'


def s_money(F, t, lt, sc, D):
    tran, tmon = wt(sc, "ran"), wt(sc, "money")
    clouds(F, t, gid=960)
    island_and_water(F, t, 1350)
    peds, _ = pedestal(470, 1340 - 690 * 0.85, 0.85, built=0.42)
    F.add(peds, 2)
    F.add([P(line([(170, 1360), (170, 980)], 20), WOOD, R=9), P(line([(770, 1360), (770, 980)], 20), WOOD, R=9),
           P(line([(150, 1000), (790, 1000)], 20), WOOD, R=9), P(line([(170, 1340), (770, 1000)], 14), WOOD_D, R=7)], 3)
    shrug = eout((lt - tmon + 0.1) / 0.3)
    flip = eout((lt - tran + 0.2) / 0.3)
    pcs, hands = person(860, 1400, 1.05, body=rgb('#4E6E9E'), hat='cap', hat_col=rgb('#6B5A45'), hair=rgb('#5A3A22'),
                        arm_l=(-1.6 - 0.6 * shrug, -0.6 * shrug), arm_r=(-0.9 - 0.4 * flip, 0.2), mouth='o' if lt > tran else 'smile', look=(0, -0.6))
    F.add(pcs, 4)
    hx, hy = hands[1]
    bag_a = math.pi * flip
    F.add([P(ellipse(hx + 10, hy - 70 * math.cos(bag_a), 55, 70, bag_a), rgb('#A07850'), R=34, z=50),
           P(text(hx + 10, hy - 70 * math.cos(bag_a), 60, "$", rot=bag_a), rgb('#6B4A2A'), R=4, stack=True, carve=True)], 5)
    if lt > tran + 0.2:
        cy = hy + (lt - tran - 0.2) ** 2 * 1400
        if cy < 1420:
            F.add(coin(hx + 10, cy, 26), 6)
    cam = Camera(keyed(lt, [(0, 540), (D, 680)]), keyed(lt, [(0, 1050), (D, 1050)]), keyed(lt, [(0, 0.95), (D, 1.12)]))
    return cam, 'sky'


def s_crowd(F, t, lt, sc, D):
    treg, t120, tdol = wt(sc, "regular"), wt(sc, "120,000"), wt(sc, "dollar")
    # newspaper flying into camera, then away
    if lt < treg + 0.4:
        sp = eout(lt / 0.8)
        away = eout((lt - treg) / 0.4) if lt > treg else 0
        rot = (1 - sp) * 6 - 0.06
        sx, sy = 540, 900 - away * 1500
        w, h = 700 * (0.15 + 0.85 * sp), 900 * (0.15 + 0.85 * sp)
        F.add([P(rrect(sx - w / 2, sy - h / 2, w, h, 6, rot=rot, cx=sx, cy=sy), rgb('#F1ECDF'), R=12, k=0.5, screen=True, z=300, clay=False)], 70, amp=0.5)
        if sp > 0.6:
            def lines(ctx):
                ctx.save(); ctx.translate(sx, sy); ctx.rotate(rot)
                ctx.set_line_width(14)
                for k in range(8):
                    yy = -h * 0.1 + k * 48
                    ctx.move_to(-w * 0.4, yy); ctx.line_to(w * (0.4 if k % 3 else 0.1), yy); ctx.stroke()
                ctx.restore()
            F.add([P(lines, rgb('#A9A397'), R=3, screen=True, stack=True, carve=True),
                   P(text(sx, sy - h * 0.33, 110, "THE WORLD", rot=rot), INKC, R=5, screen=True, stack=True, k=0.6),
                   P(text(sx, sy - h * 0.2, 46, "GIVE A PENNY FOR LIBERTY!", rot=rot), RED, R=3, screen=True, stack=True, k=0.6)], 71, amp=0.5)
    # crowd and jar
    F.add([P(rrect(-700, 1600, 2400, 900, 10), rgb('#9DB27A'), R=40)], 1)
    fill = keyed(lt, [(treg, 0.05), (t120 + 0.6, 0.8), (D, 0.9)])
    F.add(jar(540, 1500, 360, 520, fill), 2)
    count = int(keyed(lt, [(treg, 0), (t120 + 0.05, 120000)], lambda x: x) // 1000 * 1000)
    if lt > treg:
        F.add([P(text(540, 840, 120, f"{count:,}"), GOLD, R=14, gloss=0.5)], 3)
    rr = random.Random(4)
    cols = [rgb(c) for c in ('#D8323F', '#2F57B5', '#4E9A4A', '#E2603A', '#8A5BB5', '#E6B23C', '#3BA6A6')]
    hats = [None, 'tophat', 'bonnet', 'cap']
    k = 0
    for row, (yy, s) in enumerate([(1640, 0.8), (1760, 0.95), (1900, 1.1)]):
        for i in range(6):
            x = (i + 0.5) * 1080 / 6 + rr.uniform(-40, 40) + (60 if row % 2 else 0) - 30
            if abs(x - 540) < 230 and row == 0: continue
            arm = max(0, math.sin(t * 3 + k)) if lt > treg else 0
            bob = 8 * abs(math.sin(t * 4 + k))
            F.add(mini_person(x, yy - bob, s, cols[k % len(cols)], hats[k % 4], arm_up=arm), 100 + k)
            k += 1
    # coins flying into the jar
    if lt > treg:
        for c in range(6):
            ph = ((lt - treg) * 1.3 + c / 6) % 1
            x0 = [130, 950, 260, 820, 60, 1010][c]
            x = x0 + (540 - x0) * ph
            y = 1650 - 900 * ph + 900 * ph * ph - 0 * ph
            F.add(coin(x, y - 150, 22), 200 + c)
    cam = Camera(540, keyed(lt, [(0, 960), (treg, 1500), (t120, 1180), (D, 1150)]), keyed(lt, [(0, 1.0), (treg, 1.35), (t120, 1.0), (D, 0.98)]))
    return cam, 'sky'


def s_reveal(F, t, lt, sc, D):
    t86, tgreen, tbrown, tpen = wt(sc, "1886"), wt(sc, "green"), wt(sc, "brown"), wt(sc, "penny")
    island_and_water(F, t, 1250)
    peds, _ = pedestal(540, 713, 0.75)
    F.add(peds, 10)
    g = 0.0
    if tgreen - 0.1 < lt < tbrown:
        g = 0.75 * ease((lt - tgreen + 0.1) / 0.25) * (1 - ease((lt - tbrown + 0.35) / 0.3))
    col = COPPER * (1 - g) + PATINA * g
    F.add(statue(540, 713, 0.75, col, t), 11)
    p = pop(lt, t86 - 0.15, 0.45) * (1 - ease((lt - wt(sc, "And") + 0.1) / 0.3))
    if p > 0.02:
        F.add([P(text(540, 200, 190 * p, "1886"), GOLD, R=20, gloss=0.5, z=40)], 12)
    # fireworks
    for b in range(4):
        tb = 0.4 + b * 0.9
        ph = ((lt - tb) % 3.0) / 1.2
        if lt > tb and ph < 1:
            bx, by = [230, 860, 330, 780][b], [380, 300, 160, 520][b]
            cc = [RED, GOLD, BLUE, rgb('#E58FB0')][b]
            pcs = []
            for k in range(10):
                a = k * 0.628
                r_ = 30 + eout(ph) * 170
                pcs.append(P(circle(bx + math.cos(a) * r_, by + math.sin(a) * r_ + ph * ph * 60, 13 * (1 - ph) + 3), cc, R=10, gloss=0.6, z=10))
            F.add(pcs, 300 + b)
    pp = pop(lt, tpen - 0.15, 0.45)
    if pp > 0.02:
        F.add(coin(820, 470, 120 * pp, "1¢") , 13)
    # POV crowd heads in front of us (screen space)
    heads = []
    rr = random.Random(9)
    for k in range(7):
        x = 60 + k * 160 + rr.uniform(-30, 30)
        y = 1880 + 18 * abs(math.sin(t * 5 + k))
        col = [rgb('#3B2F2A'), rgb('#4A3A2A'), rgb('#2F2F3A')][k % 3]
        heads.append(P(circle(x, y, 120), col, R=90, screen=True, z=150))
        if k % 2 == 0:
            heads.append(P(rrect(x - 70, y - 230, 140, 140, 14), INKC, R=30, screen=True, z=150))
            heads.append(P(ellipse(x, y - 95, 120, 22), INKC, R=16, screen=True, z=150))
    F.add(heads, 400, amp=0.8)
    cam = Camera(540, keyed(lt, [(0, 1000), (2.0, 520), (D, 500)]), keyed(lt, [(0, 1.3), (2.0, 1.0), (tpen, 1.0), (D, 1.06)]))
    return cam, 'sunset'


def s_outro(F, t, lt, sc, D):
    tf = wt(sc, "Follow")
    skyline(F, 1205)
    clouds(F, t, gid=980)
    island_and_water(F, t, 1250)
    peds, _ = pedestal(540, 713, 0.75)
    F.add(peds, 10)
    F.add(statue(540, 713, 0.75, PATINA, t), 11)
    p = pop(lt, tf - 0.2, 0.45)
    if p > 0.02:
        F.add(us_flag(110, 1000 - 200 * p, 170, 105, t), 20)
        F.add(french_flag(800, 1000 - 200 * p, 170, 105, t), 21)
        for k in range(5):
            u = ((lt - tf) * 0.4 + k / 5) % 1
            F.add([P(heart(200 + k * 170, 900 - u * 500, 30 * (1 - u) * p), RED, R=20, gloss=0.4, z=30)], 30 + k)
    cam = Camera(keyed(lt, [(0, 650), (D, 540)]), keyed(lt, [(0, 260), (D, 780)]), keyed(lt, [(0, 1.8), (D, 0.95)]))
    return cam, 'harbor'


SCENES = dict(hook=s_hook, idea=s_idea, sculpt=s_sculpt, eiffel=s_eiffel, ship=s_ship, money=s_money,
              crowd=s_crowd, reveal=s_reveal, outro=s_outro)




def sfx(scenes, add, lib):
    for s in scenes:
        if s["beat"] == "sculpt":
            x = s["start"] + wt(s, "building") - 0.15
            while x < s["end"]:
                add(lib["clink"], x, 0.18); x += 1 / 2.2
        if s["beat"] == "crowd":
            x = s["start"] + wt(s, "regular")
            while x < s["end"]:
                add(lib["clink"] * 0.7, x, 0.12); x += 0.27
        if s["beat"] == "reveal":
            for b in range(4):
                x = s["start"] + 0.4 + b * 0.9
                while x < s["end"]:
                    add(lib["boom"], x, 0.25); x += 3.0
