"""Reusable clay props: people, statue, ships, crates, flags, text, water..."""
import math, random
import cairo
from clay import Piece, rgb

FONT = "Lilita One"
INKC = rgb('#231C22'); WHITE = rgb('#F6F1E6'); SKIN = rgb('#F0BF97'); SKIN_D = rgb('#C98B66')
GOLD = rgb('#F2B632'); RED = rgb('#D8323F'); BLUE = rgb('#2F57B5'); NAVY = rgb('#22356F')
COPPER = rgb('#C2703A'); PATINA = rgb('#6DB39B'); STONE = rgb('#D8C6A2'); STONE_D = rgb('#BBA67F')
WOOD = rgb('#9A6236'); WOOD_D = rgb('#7A4A26'); IRON = rgb('#4B4F58')


# ---------- path helpers ----------
def circle(x, y, r):
    def d(ctx): ctx.arc(x, y, max(0.1, r), 0, 2 * math.pi); ctx.fill()
    return d

def ellipse(x, y, rx, ry, rot=0.0):
    def d(ctx):
        ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(max(0.1, rx), max(0.1, ry))
        ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    return d

def rrect(x, y, w, h, r=10, rot=0.0, cx=None, cy=None):
    def d(ctx):
        ctx.save()
        if rot:
            px, py = (x + w / 2 if cx is None else cx), (y + h / 2 if cy is None else cy)
            ctx.translate(px, py); ctx.rotate(rot); ctx.translate(-px, -py)
        rr = min(r, w / 2, h / 2)
        ctx.new_sub_path()
        ctx.arc(x + w - rr, y + rr, rr, -math.pi / 2, 0); ctx.arc(x + w - rr, y + h - rr, rr, 0, math.pi / 2)
        ctx.arc(x + rr, y + h - rr, rr, math.pi / 2, math.pi); ctx.arc(x + rr, y + rr, rr, math.pi, 1.5 * math.pi)
        ctx.close_path(); ctx.restore(); ctx.fill()
    return d

def poly(pts):
    def d(ctx):
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        ctx.close_path(); ctx.fill()
    return d

def line(pts, w):
    def d(ctx):
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(w)
        ctx.move_to(*pts[0])
        for p in pts[1:]: ctx.line_to(*p)
        ctx.stroke()
    return d

def tapered(pts, w0, w1):
    def d(ctx):
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        n = len(pts) - 1
        for j in range(n):
            ctx.set_line_width(w0 + (w1 - w0) * j / n); ctx.move_to(*pts[j]); ctx.line_to(*pts[j + 1]); ctx.stroke()
    return d

def text(x, y, size, s, rot=0.0, font=None):
    """Filled text path centred on (x, y). font=None -> house clay font; e.g. PIXFONT for pixel80s."""
    def d(ctx):
        ctx.save()
        ctx.select_font_face(font or FONT); ctx.set_font_size(size)
        e = ctx.text_extents(s)
        ctx.translate(x, y); ctx.rotate(rot)
        ctx.move_to(-e.width / 2 - e.x_bearing, -e.height / 2 - e.y_bearing); ctx.text_path(s)
        ctx.restore(); ctx.fill()
    return d

def heart(x, y, s):
    def d(ctx):
        ctx.move_to(x, y + s * 0.95)
        ctx.curve_to(x - s * 1.25, y + s * 0.05, x - s * 0.95, y - s * 0.95, x, y - s * 0.38)
        ctx.curve_to(x + s * 0.95, y - s * 0.95, x + s * 1.25, y + s * 0.05, x, y + s * 0.95)
        ctx.close_path(); ctx.fill()
    return d


def P(draw, color, **kw):
    return Piece(draw, color, **kw)


# ---------- people ----------
def person(x, yf, s=1.0, body=BLUE, hat=None, hat_col=INKC, mustache=False, beard=None, glasses=False,
           arm_l=(-2.3, 0.0), arm_r=(-0.8, 0.0), mouth='smile', hair=None, look=(0, 0), screen=False, t=0.0):
    """Clay person standing with feet at yf. arm = (angle, bend). Returns list of Pieces."""
    out = []
    kw = dict(screen=screen)
    # legs
    for dx in (-24, 24):
        out.append(P(line([(x + dx * s, yf - 95 * s), (x + dx * s, yf - 10 * s)], 30 * s), INKC, R=15 * s, **kw))
        out.append(P(ellipse(x + dx * s + 8 * s, yf - 8 * s, 26 * s, 13 * s), INKC, R=12 * s, **kw))
    # arms (behind body edges)
    sh_y = yf - 230 * s
    hands = []
    for side, (ang, bend) in ((-1, arm_l), (1, arm_r)):
        sx = x + side * 52 * s
        L1 = 70 * s
        ex, ey = sx + math.cos(ang) * L1, sh_y + math.sin(ang) * L1
        a2 = ang + bend
        hx, hy = ex + math.cos(a2) * L1, ey + math.sin(a2) * L1
        out.append(P(line([(sx, sh_y), (ex, ey), (hx, hy)], 26 * s), body * 0.85, R=13 * s, **kw))
        hands.append((hx, hy))
    out.append(P(ellipse(x, yf - 170 * s, 66 * s, 95 * s), body, R=60 * s, **kw))
    # buttons / bow tie detail
    out.append(P(circle(x, yf - 200 * s, 7 * s), WHITE * 0.9, R=5 * s, stack=True, k=0.6, **kw))
    out.append(P(circle(x, yf - 160 * s, 7 * s), WHITE * 0.9, R=5 * s, stack=True, k=0.6, **kw))
    for hx, hy in hands:
        out.append(P(circle(hx, hy, 17 * s), SKIN, R=15 * s, **kw))
    # head
    hx, hy = x, yf - 318 * s
    if hair is not None:
        out.append(P(ellipse(hx, hy - 12 * s, 56 * s, 50 * s), hair, R=40 * s, **kw))
    out.append(P(circle(hx, hy, 50 * s), SKIN, R=48 * s, **kw))
    out.append(P(circle(hx, hy + 8 * s, 12 * s), SKIN_D * 1.1, R=10 * s, stack=True, k=0.7, **kw))  # nose
    for dx in (-19, 19):
        out.append(P(circle(hx + dx * s + look[0] * 3 * s, hy - 10 * s + look[1] * 3 * s, 8 * s), INKC, R=7 * s, stack=True, k=0.6, gloss=0.6, **kw))
    if glasses:
        def g(ctx, hx=hx, hy=hy):
            ctx.set_line_width(5 * s)
            for dx in (-19, 19):
                ctx.arc(hx + dx * s, hy - 10 * s, 15 * s, 0, 6.3); ctx.stroke()
        out.append(P(g, INKC, R=3 * s, stack=True, k=0.8, **kw))
    if beard is not None:
        out.append(P(ellipse(hx, hy + 32 * s, 40 * s, 30 * s), beard, R=22 * s, stack=True, k=0.5, **kw))
    if mustache:
        out.append(P(ellipse(hx - 13 * s, hy + 22 * s, 17 * s, 8 * s, 0.25), hair if hair is not None else INKC, R=6 * s, stack=True, k=0.7, **kw))
        out.append(P(ellipse(hx + 13 * s, hy + 22 * s, 17 * s, 8 * s, -0.25), hair if hair is not None else INKC, R=6 * s, stack=True, k=0.7, **kw))
    elif beard is None:
        def m(ctx, hx=hx, hy=hy):
            ctx.set_line_width(5 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            if mouth == 'o':
                ctx.arc(hx, hy + 28 * s, 9 * s, 0, 6.3); ctx.fill()
            elif mouth == 'flat':
                ctx.move_to(hx - 12 * s, hy + 28 * s); ctx.line_to(hx + 12 * s, hy + 28 * s); ctx.stroke()
            else:
                ctx.arc(hx, hy + 16 * s, 16 * s, 0.2 * math.pi, 0.8 * math.pi); ctx.stroke()
        out.append(P(m, rgb('#5A2A26'), R=3 * s, stack=True, carve=True, **kw))
    if hat == 'beret':
        out.append(P(ellipse(hx + 8 * s, hy - 46 * s, 54 * s, 20 * s, -0.15), hat_col, R=16 * s, **kw))
        out.append(P(circle(hx + 12 * s, hy - 66 * s, 6 * s), hat_col, R=5 * s, **kw))
    elif hat == 'tophat':
        out.append(P(rrect(hx - 36 * s, hy - 130 * s, 72 * s, 85 * s, 8 * s), hat_col, R=20 * s, **kw))
        out.append(P(ellipse(hx, hy - 45 * s, 60 * s, 12 * s), hat_col, R=10 * s, **kw))
    elif hat == 'cap':
        out.append(P(ellipse(hx, hy - 38 * s, 50 * s, 26 * s), hat_col, R=18 * s, **kw))
        out.append(P(ellipse(hx + 34 * s, hy - 30 * s, 30 * s, 9 * s), hat_col * 0.85, R=6 * s, **kw))
    return out, hands


# ---------- statue of liberty ----------
def statue(x, yb, s, color, t=0.0, flame=True, head_only=False):
    """Feet at yb. Height ~1000*s. head_only: just neck, crown and face."""
    out = []
    full = not head_only
    dark = color * 0.82
    # raised right arm (behind head)
    sx, sy = x + 70 * s, yb - 640 * s
    tx, ty = x + 135 * s, yb - 900 * s
    if full: out.append(P(line([(sx, sy), (x + 110 * s, yb - 770 * s), (tx, ty)], 52 * s), dark, R=26 * s))
    # robe
    robe = [(x - 150 * s, yb), (x - 120 * s, yb - 300 * s), (x - 110 * s, yb - 520 * s), (x - 85 * s, yb - 640 * s),
            (x + 85 * s, yb - 640 * s), (x + 115 * s, yb - 500 * s), (x + 135 * s, yb - 260 * s), (x + 165 * s, yb)]
    if full: out.append(P(poly(robe), color, R=110 * s, gloss=0.2))
    # sash
    if full: out.append(P(line([(x - 85 * s, yb - 610 * s), (x + 100 * s, yb - 380 * s)], 34 * s), dark, R=12 * s, stack=True, k=0.5))
    # folds (carved)
    def folds(ctx):
        ctx.set_line_width(9 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(5):
            fx = x - 90 * s + k * 45 * s
            ctx.move_to(fx, yb - 330 * s + (k % 2) * 40 * s)
            ctx.curve_to(fx - 10 * s, yb - 200 * s, fx + 12 * s, yb - 100 * s, fx + 5 * s * (k - 2), yb - 10 * s)
            ctx.stroke()
    if full: out.append(P(folds, dark, R=4 * s, stack=True, carve=True))
    # left arm + tablet
    if full:
        out.append(P(rrect(x - 175 * s, yb - 560 * s, 110 * s, 150 * s, 10 * s, rot=-0.25), STONE * 0.5 + color * 0.5, R=30 * s))
        out.append(P(text(x - 120 * s, yb - 485 * s, 34 * s, "JULY IV", rot=-0.25), dark, R=4 * s, stack=True, carve=True))
        out.append(P(line([(x - 85 * s, yb - 620 * s), (x - 120 * s, yb - 520 * s), (x - 70 * s, yb - 470 * s)], 46 * s), color, R=22 * s))
    # head + face
    hx, hy = x, yb - 720 * s
    out.append(P(line([(hx, hy + 40 * s), (hx, hy + 90 * s)], 50 * s), color, R=24 * s))   # neck
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.33
        px, py = hx + math.cos(a) * 60 * s, hy - 25 * s + math.sin(a) * 60 * s
        qx, qy = hx + math.cos(a) * 108 * s, hy - 25 * s + math.sin(a) * 108 * s
        out.append(P(tapered([(px, py), (qx, qy)], 20 * s, 5 * s), color, R=9 * s))
    out.append(P(ellipse(hx, hy - 30 * s, 64 * s, 22 * s), dark, R=16 * s))                 # crown band
    out.append(P(ellipse(hx, hy + 5 * s, 55 * s, 62 * s), color, R=50 * s, gloss=0.22))
    out.append(P(ellipse(hx, hy - 34 * s, 64 * s, 20 * s), dark, R=14 * s, stack=False, z=40 * s * 0.5))
    def face(ctx):
        ctx.set_line_width(6 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for dx in (-20, 20):
            ctx.move_to(hx + dx * s - 10 * s, hy + 2 * s); ctx.line_to(hx + dx * s + 10 * s, hy + 2 * s); ctx.stroke()
        ctx.move_to(hx - 12 * s, hy + 36 * s); ctx.line_to(hx + 12 * s, hy + 36 * s); ctx.stroke()
    out.append(P(face, dark * 0.8, R=3 * s, stack=True, carve=True))
    out.append(P(circle(hx, hy + 16 * s, 9 * s), color, R=8 * s, stack=True, k=0.7))
    # hand + torch
    if head_only: return out
    out.append(P(circle(tx, ty, 30 * s), color, R=26 * s))
    out.append(P(line([(tx, ty - 10 * s), (tx + 8 * s, ty - 80 * s)], 30 * s), dark, R=14 * s))
    out.append(P(ellipse(tx + 10 * s, ty - 92 * s, 46 * s, 20 * s), color, R=16 * s))
    if flame:
        f = 1 + 0.08 * math.sin(t * 9)
        def fl(ctx, f=f):
            cx_, cy_ = tx + 10 * s, ty - 110 * s
            ctx.move_to(cx_ - 34 * s, cy_)
            ctx.curve_to(cx_ - 34 * s, cy_ - 50 * s * f, cx_, cy_ - 70 * s * f, cx_ + 4 * s, cy_ - 105 * s * f)
            ctx.curve_to(cx_ + 20 * s, cy_ - 60 * s * f, cx_ + 34 * s, cy_ - 40 * s, cx_ + 34 * s, cy_)
            ctx.close_path(); ctx.fill()
        out.append(P(fl, GOLD, R=26 * s, gloss=0.6))
    return out


def pedestal(x, top, s=1.0, built=1.0):
    """Stone pedestal whose top is at y=top. built<1 shows it unfinished from the bottom up."""
    out = []
    blocks = [(560, 200, 0), (440, 380, 200), (360, 110, 580)]   # w, h, offset from bottom
    total = 690 * s
    bottom = top + total
    for i, (w, h, off) in enumerate(blocks):
        y0 = bottom - (off + h) * s
        if (off + h) / 690 > built + 1e-3 and off / 690 >= built: continue
        hh = h * s
        if (off + h) / 690 > built:
            hh = (built * 690 - off) * s; y0 = bottom - off * s - hh
        out.append(P(rrect(x - w * s / 2, y0, w * s, hh, 14 * s), STONE if i != 1 else STONE_D, R=40 * s))
        if i == 1 and hh > 200 * s:
            for dx in (-110, 0, 110):
                out.append(P(rrect(x + dx * s - 30 * s, y0 + 90 * s, 60 * s, 170 * s, 26 * s), STONE_D * 0.85, R=10 * s, stack=True, carve=True))
    return out, bottom


# ---------- objects ----------
def crate(x, y, w, h, label=None):
    out = [P(rrect(x - w / 2, y - h, w, h, 8), WOOD, R=24)]
    def planks(ctx):
        ctx.set_line_width(6)
        for k in range(1, 3):
            ctx.move_to(x - w / 2 + 10, y - h + k * h / 3); ctx.line_to(x + w / 2 - 10, y - h + k * h / 3); ctx.stroke()
    out.append(P(planks, WOOD_D, R=3, stack=True, carve=True))
    out.append(P(line([(x - w / 2 + 14, y - h + 14), (x + w / 2 - 14, y - 14)], 18), WOOD_D, R=8, stack=True, k=0.6))
    if label:
        out.append(P(text(x, y - h / 2, h * 0.42, label), WHITE, R=6, stack=True, k=0.7))
    return out

def coin(x, y, r, label=None, screen=False):
    out = [P(circle(x, y, r), GOLD, R=r * 0.5, k=0.5, gloss=0.6, screen=screen)]
    if label:
        out.append(P(text(x, y, r * 0.9, label), GOLD * 0.75, R=r * 0.08, stack=True, carve=True, screen=screen))
    return out

def french_flag(x, y, w, h, t, pole=True):
    out = []
    if pole:
        out.append(P(line([(x - 6, y - 10), (x - 6, y + h * 2.4)], 14), WOOD_D, R=7))
    cols = [BLUE, WHITE, RED]
    for k in range(3):
        def stripe(ctx, k=k):
            x0 = x + k * w / 3; x1 = x0 + w / 3
            n = 6
            top = [(x0 + (x1 - x0) * i / n, y + 10 * math.sin(t * 5 - (x0 - x + (x1 - x0) * i / n) * 0.03)) for i in range(n + 1)]
            ctx.move_to(*top[0])
            for p in top[1:]: ctx.line_to(*p)
            for p in reversed(top): ctx.line_to(p[0], p[1] + h)
            ctx.close_path(); ctx.fill()
        out.append(P(stripe, cols[k], R=10))
    return out

def us_flag(x, y, w, h, t, pole=True):
    out = []
    if pole:
        out.append(P(line([(x - 6, y - 10), (x - 6, y + h * 2.4)], 14), WOOD_D, R=7))
    def wave(px):
        return 10 * math.sin(t * 5 - (px - x) * 0.03)
    def body(ctx):
        n = 8
        top = [(x + w * i / n, y + wave(x + w * i / n)) for i in range(n + 1)]
        ctx.move_to(*top[0])
        for p in top[1:]: ctx.line_to(*p)
        for p in reversed(top): ctx.line_to(p[0], p[1] + h)
        ctx.close_path(); ctx.fill()
    out.append(P(body, RED, R=10))
    def stripes(ctx):
        ctx.set_line_width(h / 9)
        for k in range(1, 9, 2):
            yy = y + k * h / 8
            ctx.move_to(x + w * 0.42, yy + wave(x + w * 0.42))
            for i in range(1, 7):
                px = x + w * 0.42 + (w * 0.58) * i / 6; ctx.line_to(px, yy + wave(px))
            ctx.stroke()
            if k > 4:
                ctx.move_to(x, yy + wave(x)); ctx.line_to(x + w * 0.42, yy + wave(x + w * 0.42)); ctx.stroke()
    out.append(P(stripes, WHITE, R=4, stack=True, k=0.4))
    out.append(P(rrect(x, y + wave(x + w * 0.2) - 2, w * 0.42, h * 0.55, 4), NAVY, R=6, stack=True, k=0.5))
    return out

def water(y, t, color=rgb('#3C86C2'), amp=16, speed=1.5, z=0, x0=-1200, x1=2400):
    def d(ctx):
        ctx.move_to(x0, y + 2000)
        for x in range(int(x0), int(x1), 30):
            ctx.line_to(x, y + amp * math.sin(x * 0.012 + t * speed) + amp * 0.5 * math.sin(x * 0.031 - t * speed * 1.3))
        ctx.line_to(x1, y + 2000); ctx.close_path(); ctx.fill()
    return [P(d, color, R=40, gloss=0.45, z=z)]

def ship(x, y, s, t, cargo=True):
    out = []
    rock = 0.05 * math.sin(t * 2.2)
    def rot(px, py):
        dx, dy = px - x, py - y
        return (x + dx * math.cos(rock) - dy * math.sin(rock), y + dx * math.sin(rock) + dy * math.cos(rock))
    out.append(P(line([rot(x, y - 40 * s), rot(x, y - 520 * s)], 22 * s), WOOD_D, R=10 * s))
    sail = [rot(x + 10 * s, y - 500 * s), rot(x + 250 * s, y - 120 * s), rot(x + 10 * s, y - 120 * s)]
    out.append(P(poly(sail), WHITE, R=30 * s))
    sail2 = [rot(x - 10 * s, y - 460 * s), rot(x - 210 * s, y - 130 * s), rot(x - 10 * s, y - 130 * s)]
    out.append(P(poly(sail2), WHITE * 0.95, R=30 * s))
    if cargo:
        for k, dx in enumerate((-150, -60, 60, 150)):
            cx, cy = rot(x + dx * s, y - 30 * s)
            out += crate(cx, cy, 80 * s, 70 * s)
    hull = [rot(x - 330 * s, y - 40 * s), rot(x + 360 * s, y - 40 * s), rot(x + 250 * s, y + 110 * s), rot(x - 260 * s, y + 110 * s)]
    out.append(P(poly(hull), WOOD, R=50 * s))
    def stripe(ctx):
        a, b = rot(x - 300 * s, y + 5 * s), rot(x + 320 * s, y + 5 * s)
        ctx.set_line_width(16 * s); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    out.append(P(stripe, WOOD_D, R=6 * s, stack=True, carve=True))
    fx, fy = rot(x, y - 560 * s)
    out += french_flag(fx + 6, fy, 90 * s, 54 * s, t, pole=False)
    return out

def jar(x, y, w, h, fill=0.0):
    out = []
    if fill > 0:
        fh = (h - 40) * min(1, fill)
        out.append(P(rrect(x - w / 2 + 16, y - fh - 16, w - 32, fh, 24), GOLD, R=22, gloss=0.55))
    def glass(ctx):
        ctx.set_line_width(18); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        r = 40
        ctx.new_sub_path()
        ctx.arc(x + w / 2 - r, y - r, r, 0, math.pi / 2); ctx.arc(x - w / 2 + r, y - r, r, math.pi / 2, math.pi)
        ctx.line_to(x - w / 2, y - h); ctx.move_to(x + w / 2, y - h); ctx.line_to(x + w / 2, y - r)
        ctx.stroke()
    out.append(P(glass, rgb('#BFE6EE'), R=9, gloss=0.9, clay=False, z=30))
    out.append(P(line([(x - w / 2 + 40, y - h + 50), (x - w / 2 + 40, y - h * 0.45)], 14), WHITE, R=6, gloss=0.9, clay=False, z=40))
    out.append(P(rrect(x - w / 2 - 14, y - h - 34, w + 28, 44, 16), rgb('#9AA4AE'), R=14, z=20))
    return out


def mini_person(x, yf, s, body, hat=None, arm_up=0.0, screen=False):
    kw = dict(screen=screen)
    out = [P(ellipse(x, yf - 80 * s, 46 * s, 70 * s), body, R=40 * s, **kw)]
    if arm_up:
        out.append(P(line([(x + 35 * s, yf - 110 * s), (x + 55 * s, yf - 110 * s - 90 * s * arm_up)], 22 * s), body * 0.85, R=11 * s, **kw))
        out.append(P(circle(x + 55 * s, yf - 110 * s - 90 * s * arm_up, 14 * s), SKIN, R=12 * s, **kw))
    out.append(P(circle(x, yf - 175 * s, 40 * s), SKIN, R=38 * s, **kw))
    for dx in (-14, 14):
        out.append(P(circle(x + dx * s, yf - 182 * s, 6 * s), INKC, R=5 * s, stack=True, k=0.6, **kw))
    if hat == 'tophat':
        out.append(P(rrect(x - 28 * s, yf - 275 * s, 56 * s, 70 * s, 6 * s), INKC, R=16 * s, **kw))
        out.append(P(ellipse(x, yf - 207 * s, 48 * s, 10 * s), INKC, R=8 * s, **kw))
    elif hat == 'bonnet':
        out.append(P(ellipse(x, yf - 200 * s, 50 * s, 30 * s), rgb('#E58FB0'), R=18 * s, **kw))
    elif hat == 'cap':
        out.append(P(ellipse(x, yf - 205 * s, 40 * s, 20 * s), rgb('#6B5A45'), R=14 * s, **kw))
    return out


def lift(pieces, dz):
    for p in pieces:
        if not p.stack: p.z += dz
    return pieces


# =====================================================================================
# ---------- space / night-sky props (made for pixel80s, also work in clay) ----------
# Colours below are exact NEON80 palette entries, so pixel80s renders them clean (no dither noise).
PIXFONT = "Press Start 2P"
N_INK = rgb('#0B0A1F'); N_NIGHT = rgb('#1D1846'); N_PURPLE = rgb('#3A2A7A'); N_VIOLET = rgb('#6A3FB5')
N_BLUE = rgb('#2B6CD9'); N_CYAN = rgb('#3FC1F0'); N_ICE = rgb('#B8F2FF'); N_WHITE = rgb('#FFFFFF')
N_PINK = rgb('#FF4FA3'); N_RED = rgb('#FF2E4C'); N_ORANGE = rgb('#FF8A3D'); N_YELLOW = rgb('#FFD23F')
N_GREEN = rgb('#3BD16F'); N_DGREEN = rgb('#1E7A4C'); N_BROWN = rgb('#8A5A3C'); N_GREY = rgb('#5A5F73')


def _lumpy(x, y, r, rot, seed, n=13, amp=0.2):
    rr = random.Random(seed)
    rad = [r * (1 + rr.uniform(-amp, amp)) for _ in range(n)]
    return [(x + math.cos(rot + i * 2 * math.pi / n) * rad[i], y + math.sin(rot + i * 2 * math.pi / n) * rad[i]) for i in range(n)]


def smooth_poly(pts):
    """Closed blob through the midpoints of pts (rounded lumpy outline)."""
    def d(ctx):
        n = len(pts)
        mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
        ctx.move_to(*mids[-1])
        for i in range(n):
            ctx.curve_to(*pts[i], *pts[i], *mids[i])
        ctx.close_path(); ctx.fill()
    return d


def multi(draws):
    """Combine several draw functions into ONE piece (cheap for many small things of one colour)."""
    def d(ctx):
        for f in draws: f(ctx)
    return d


def star4(x, y, r):
    """Four-point twinkle star."""
    w = r * 0.28
    return poly([(x, y - r), (x + w, y - w), (x + r, y), (x + w, y + w), (x, y + r), (x - w, y + w), (x - r, y), (x - w, y - w)])


def starfield(t, n, box, seed=1, size=(6, 12), twinkle=True, screen=False):
    """World-space stars (they parallax with the camera, unlike backdrop stars). box=(x0, y0, x1, y1)."""
    rr = random.Random(seed)
    groups = {0: [], 1: [], 2: []}
    for k in range(n):
        x, y = rr.uniform(box[0], box[2]), rr.uniform(box[1], box[3])
        s = rr.uniform(*size); ph = rr.uniform(0, 6.3); c = rr.choice((0, 0, 1, 2))
        if twinkle:
            s *= 0.75 + 0.4 * math.sin(t * rr.uniform(2, 5) + ph)
        groups[c].append(star4(x, y, s * 1.6) if s > size[1] * 0.85 else rrect(x - s / 2, y - s / 2, s, s, 0))
    cols = (N_WHITE, N_ICE, N_YELLOW)
    return [P(multi(g), cols[c], R=4, screen=screen) for c, g in groups.items() if g]


def meteor_streaks(streaks, screen=False, cols=(N_PINK, N_ORANGE, N_YELLOW, N_WHITE)):
    """streaks: list of (hx, hy, dx, dy, length, width) – head position, unit direction of travel.
    Returns 4 colour layers (tail -> head): long thin pink, orange, yellow, white-hot head."""
    layers = []
    for li, (frac, wf) in enumerate(((1.0, 0.75), (0.72, 0.85), (0.45, 0.8), (0.16, 0.6))):
        draws = []
        for hx, hy, dx, dy, L, w in streaks:
            if L < 2 or w < 1: continue
            ww = w * wf; tx, ty = hx - dx * L * frac, hy - dy * L * frac
            px, py = -dy * ww / 2, dx * ww / 2
            draws.append(poly([(tx, ty), (hx + px, hy + py), (hx + dx * ww * 0.3, hy + dy * ww * 0.3), (hx - px, hy - py)]))
            if li == 3: draws.append(circle(hx, hy, ww * 0.62))
        if draws: layers.append(P(multi(draws), cols[li], R=6, z=50, gloss=0.6, screen=screen))
    return layers


def meteor_shower(t, n, box, radiant, seed=3, life=(0.45, 0.75), travel=(380, 620), length=(260, 480),
                  width=(18, 26), period=1.6, density=1.0, screen=False):
    """Deterministic shower: meteors fly away from `radiant` and start inside box=(x0,y0,x1,y1).
    Phases are offset so several are mid-flight at ANY time (also frame 0). density 0..1 thins it out."""
    out = []
    for k in range(n):
        rk = random.Random(seed * 1000 + k)
        per = period * rk.uniform(0.75, 1.3); off = rk.uniform(0, per)
        cyc, ph = divmod(t + off, per)
        rc = random.Random(seed * 100000 + k * 997 + int(cyc))
        if rc.random() > density: continue
        lf = rc.uniform(*life)
        if ph > lf: continue
        f = ph / lf
        sx, sy = rc.uniform(box[0], box[2]), rc.uniform(box[1], box[3])
        dx, dy = sx - radiant[0], sy - radiant[1]; dl = math.hypot(dx, dy) or 1; dx, dy = dx / dl, dy / dl
        tr = rc.uniform(*travel)
        hx, hy = sx + dx * tr * f, sy + dy * tr * f
        L = rc.uniform(*length) * min(1, f / 0.3) * (1 - max(0, (f - 0.7) / 0.3))
        w = rc.uniform(*width) * (1 - 0.6 * max(0, (f - 0.7) / 0.3))
        out.append((hx, hy, dx, dy, L, w))
    return meteor_streaks(out, screen=screen)


def rock_face(x, y, r, kind='grumpy', look=(0, 0), screen=False):
    """Cartoon face for round things (asteroids, comets, planets). kind: 'grumpy' | 'happy'."""
    kw = dict(screen=screen)
    out = []
    ex = r * 0.3; ey = y - r * 0.08; er = max(7, r * 0.16)
    for sgn in (-1, 1):
        out.append(P(ellipse(x + sgn * ex, ey, er, er * 1.15), N_WHITE, R=er, stack=True, k=0.6, **kw))
        out.append(P(circle(x + sgn * ex + look[0] * er * 0.4, ey + er * 0.25 + look[1] * er * 0.4, er * 0.55), N_INK, R=er * 0.5, stack=True, k=0.5, **kw))
    lw = max(8, r * 0.09)
    if kind == 'grumpy':
        brows = [line([(x + sg * (ex + er * 1.3), ey - er * 1.9), (x + sg * er * 0.25, ey - er * 1.0)], lw * 1.1) for sg in (-1, 1)]
        out.append(P(multi(brows), N_INK, R=4, stack=True, k=0.6, **kw))
        def mouth(ctx):
            ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.arc(x, y + r * 0.62, r * 0.26, 1.2 * math.pi, 1.8 * math.pi); ctx.stroke()
    else:
        def mouth(ctx):
            ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.arc(x, y + r * 0.08, r * 0.3, 0.2 * math.pi, 0.8 * math.pi); ctx.stroke()
    out.append(P(mouth, N_INK, R=4, stack=True, carve=True, **kw))
    return out


def space_rock(x, y, r, rot=0.0, seed=7, col=N_GREY, patch=N_BROWN, crater=N_PURPLE, face=None, look=(0, 0),
               screen=False, z=0):
    """Lumpy asteroid. rot tumbles the outline + craters; face: None | 'grumpy' | 'happy' (face stays upright)."""
    kw = dict(screen=screen)
    out = [P(smooth_poly(_lumpy(x, y, r, rot, seed)), col, R=r * 0.6, z=z, gloss=0.15, **kw)]
    rr = random.Random(seed + 1)
    craters = []
    for k in range(4):
        a = rot + rr.uniform(0, 6.3); d = rr.uniform(0.3, 0.68) * r; cr = rr.uniform(0.12, 0.22) * r
        cx_, cy_ = x + math.cos(a) * d, y + math.sin(a) * d
        if k == 0:
            out.append(P(smooth_poly(_lumpy(cx_, cy_, cr * 1.6, rot, seed + 9, 8, 0.25)), patch, R=cr, stack=True, k=0.4, **kw))
        else:
            craters.append(circle(cx_, cy_, cr))
    out.append(P(multi(craters), crater, R=r * 0.08, stack=True, carve=True, **kw))
    if face:
        out += rock_face(x, y, r, face, look, screen)
    return out


def rock_crumbs(t, pts, seed=5, size=(8, 22), cols=(N_GREY, N_BROWN), spin=1.0, screen=False):
    """Small tumbling rock bits at the given points (e.g. strung along an orbit). One piece per colour."""
    groups = [[] for _ in cols]
    for k, (x, y) in enumerate(pts):
        rr = random.Random(seed * 31 + k)
        r = rr.uniform(*size)
        groups[k % len(cols)].append(smooth_poly(_lumpy(x, y, r, t * spin * rr.uniform(-2, 2), seed + k, 7, 0.3)))
    return [P(multi(g), cols[i], R=6, screen=screen) for i, g in enumerate(groups) if g]


def comet(x, y, r, away, t=0.0, seed=4, tail=420, face='happy', screen=False, coma=1.0):
    """Dirty-snowball comet: lumpy icy nucleus with dirt specks and a fluffy tail pointing along `away` (unit vector,
    normally away from the Sun). coma 0..1 scales the glowing gas cloud + tail (0 = bare frozen nucleus far from
    the Sun)."""
    kw = dict(screen=screen)
    ax, ay = away
    out = []
    for li, (col, sc_) in enumerate(((N_CYAN, 1.0), (N_ICE, 0.72), (N_WHITE, 0.42))):
        if coma <= 0.03: break
        sc_ *= coma
        draws = []
        for j in range(9):
            u = (j + 1) / 9
            wob = math.sin(t * 4 + j * 1.3) * r * 0.25 * u
            cx_ = x + ax * tail * u - ay * wob; cy_ = y + ay * tail * u + ax * wob
            draws.append(circle(cx_, cy_, r * sc_ * (1.15 - 0.55 * u) * (1 + 0.08 * math.sin(t * 6 + j))))
        draws.append(circle(x + ax * r * 0.55, y + ay * r * 0.55, r * sc_ * 1.05))
        out.append(P(multi(draws), col, R=r * 0.5, z=-10, **kw))
    out.append(P(smooth_poly(_lumpy(x, y, r * 1.1, t * 0.6, seed, 11, 0.15)), N_BLUE, R=r * 0.6, **kw))     # outline
    out.append(P(smooth_poly(_lumpy(x, y, r, t * 0.6, seed, 11, 0.15)), N_WHITE, R=r * 0.6, gloss=0.4, **kw))
    rr = random.Random(seed)
    sp = [circle(x + rr.uniform(-0.62, 0.62) * r, y + rr.uniform(-0.62, 0.62) * r, rr.uniform(0.1, 0.17) * r) for _ in range(7)]
    out.append(P(multi(sp), N_BROWN, R=4, stack=True, k=0.5, **kw))
    if face:
        out += rock_face(x, y, r, face, screen=screen)
    return out


def sun(x, y, r, t=0.0, screen=False):
    kw = dict(screen=screen)
    rays = []
    for k in range(12):
        a = t * 0.4 + k * math.pi / 6
        L = r * (1.45 + 0.12 * math.sin(t * 5 + k * 2))
        rays.append(poly([(x + math.cos(a - 0.12) * r * 0.9, y + math.sin(a - 0.12) * r * 0.9),
                          (x + math.cos(a) * L, y + math.sin(a) * L),
                          (x + math.cos(a + 0.12) * r * 0.9, y + math.sin(a + 0.12) * r * 0.9)]))
    return [P(multi(rays), N_ORANGE, R=10, **kw), P(circle(x, y, r * 1.08), N_ORANGE, R=r * 0.5, **kw),
            P(circle(x, y, r), N_YELLOW, R=r * 0.6, gloss=0.3, **kw), P(circle(x - r * 0.3, y - r * 0.3, r * 0.35), N_WHITE, R=r * 0.2, stack=True, **kw)]


def crescent(x, y, r, lit=0.3, ang=0.6, col=N_ICE, screen=False):
    """Crescent Moon: lit = width of the lit limb as a fraction of the diameter (0.1 thin sliver .. 1 full).
    ang = direction (radians) the lit side faces (towards the Sun)."""
    off = 2 * r * max(0.02, min(1.0, lit))
    def d(ctx):
        ctx.save()
        ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        ctx.rectangle(x - r - 2, y - r - 2, 2 * r + 4, 2 * r + 4)
        ctx.arc(x - math.cos(ang) * off, y - math.sin(ang) * off, r, 0, 2 * math.pi)
        ctx.fill(); ctx.restore()
    return [P(d, col, R=r * 0.3, gloss=0.4, screen=screen)]


def planet_earth(x, y, r, t=0.0, night=0.5, screen=False):
    """Pixel-friendly Earth: ocean, drifting continents, atmosphere rim; the right `night` fraction is in shadow."""
    kw = dict(screen=screen)
    out = [P(circle(x, y, r * 1.06), N_CYAN, R=r * 0.3, **kw), P(circle(x, y, r), N_BLUE, R=r * 0.7, gloss=0.3, **kw)]
    def land(ctx):
        ctx.save(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
        for k, (u, v, s) in enumerate(((-0.4, -0.35, 0.42), (0.25, 0.1, 0.5), (-0.2, 0.5, 0.3), (0.65, -0.45, 0.28))):
            u = ((u + t * 0.06 + 1) % 2.6) - 1.3
            smooth_poly(_lumpy(x + u * r, y + v * r, s * r, 0.3 * k, 40 + k, 9, 0.35))(ctx)
        ctx.restore()
    out.append(P(land, N_GREEN, R=r * 0.2, stack=True, k=0.5, **kw))
    if night > 0:
        def shade(ctx):
            ctx.save(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
            ctx.rectangle(x + r * (1 - 2 * night), y - r - 2, 2 * r + 4, 2 * r + 4); ctx.fill(); ctx.restore()
        out.append(P(shade, N_NIGHT, R=r * 0.2, stack=True, k=0.3, **kw))
    return out


def hill(cx, top, rx=1300, ry=800, col=N_DGREEN, rim=N_GREEN, tufts=14, seed=2, screen=False):
    """Big rounded hill whose crest is at y=top, with a lighter rim and grass tufts."""
    kw = dict(screen=screen)
    rr = random.Random(seed)
    tf = []
    for k in range(tufts):
        tx = cx - rx * 0.8 + k * rx * 1.6 / max(1, tufts - 1) + rr.uniform(-20, 20)
        dx = (tx - cx) / rx
        if abs(dx) >= 1: continue
        ty = top + ry - ry * math.sqrt(1 - dx * dx)
        h = rr.uniform(26, 46)
        tf.append(poly([(tx - 16, ty + 6), (tx - 8, ty - h), (tx, ty + 2), (tx + 9, ty - h * 0.8), (tx + 16, ty + 6)]))
    return [P(ellipse(cx, top + ry - 6, rx + 6, ry + 6), rim, R=40, **kw), P(multi(tf), rim, R=6, **kw),
            P(ellipse(cx, top + ry + 12, rx, ry), col, R=60, **kw)]


def lying_person(x, yg, s=1.0, wave=0.0, t=0.0, suit=N_PINK, pants=N_BLUE, hat=N_CYAN, mitt=N_YELLOW, face=N_ORANGE,
                 shoe=N_WHITE, screen=False):
    """Side view of a person lying on their back on the ground (y=yg), head at x, knees up, looking at the sky.
    wave 0..1 raises the right arm and waves it."""
    kw = dict(screen=screen)
    out = []
    S = lambda a, b: (x + a * s, yg - b * s)
    # back leg + front leg (thigh up to the knee, shin down to the foot)
    for k, (dx, col) in enumerate(((12, pants * 0.8), (0, pants))):
        hip, knee, foot = S(175 + dx, 34), S(240 + dx, 118), S(300 + dx, 22)
        out.append(P(line([hip, knee, foot], 40 * s), col, R=18 * s, **kw))
        out.append(P(ellipse(foot[0] + 14 * s, foot[1] + 4 * s, 30 * s, 16 * s), shoe, R=10 * s, **kw))
    out.append(P(ellipse(*S(110, 42), 92 * s, 42 * s), suit, R=40 * s, **kw))            # puffy jacket
    out.append(P(line([S(60, 50), S(170, 50)], 8 * s), suit * 0.8, R=3 * s, stack=True, carve=True, **kw))
    hx, hy = S(0, 44)
    out.append(P(circle(hx, hy, 40 * s), face, R=36 * s, **kw))
    out.append(P(circle(hx + 10 * s, hy - 14 * s, 7 * s), N_INK, R=5 * s, stack=True, **kw))   # eye looking up
    def beanie(ctx):
        ctx.arc(hx, hy, 43 * s, math.pi * 0.55, math.pi * 1.5); ctx.close_path(); ctx.fill()
    out.append(P(beanie, hat, R=14 * s, **kw))
    out.append(P(circle(hx - 40 * s, hy - 6 * s, 15 * s), N_WHITE, R=10 * s, **kw))       # pompom
    # arm: resting on the belly (wave=0) -> raised to the sky and waving (wave=1)
    sh = S(55, 62)
    rest_el, rest_hd = S(95, 40), S(150, 62)
    wa = -math.pi / 2 + 0.35 * math.sin(t * 14)
    up_el = (sh[0] + 18 * s, sh[1] - 72 * s)
    up_hd = (up_el[0] + math.cos(wa) * 70 * s, up_el[1] + math.sin(wa) * 70 * s)
    mix = lambda p, q: (p[0] + (q[0] - p[0]) * wave, p[1] + (q[1] - p[1]) * wave)
    el, hd = mix(rest_el, up_el), mix(rest_hd, up_hd)
    out.append(P(line([sh, el, hd], 28 * s), suit * 0.85, R=12 * s, **kw))
    out.append(P(circle(*hd, 21 * s), mitt, R=14 * s, **kw))
    return out


def calendar_page(x, y, s=1.0, month="DEC", day="13", rot=0.0, screen=False):
    """Tear-off calendar page centred at (x, y), ~260x300 at s=1."""
    kw = dict(screen=screen)
    w, h = 260 * s, 300 * s
    out = [P(rrect(x - w / 2 + 12 * s, y - h / 2 + 12 * s, w, h, 10 * s, rot=rot, cx=x, cy=y), N_PURPLE, R=20 * s, **kw),
           P(rrect(x - w / 2, y - h / 2, w, h, 10 * s, rot=rot, cx=x, cy=y), N_WHITE, R=20 * s, **kw),
           P(rrect(x - w / 2, y - h / 2, w, 90 * s, 10 * s, rot=rot, cx=x, cy=y), N_RED, R=12 * s, stack=True, **kw)]
    c, sn = math.cos(rot), math.sin(rot)
    R_ = lambda dx, dy: (x + dx * c - dy * sn, y + dx * sn + dy * c)
    out.append(P(text(*R_(0, -h / 2 + 47 * s), 48 * s, month, rot=rot, font=PIXFONT), N_WHITE, R=4, stack=True, k=0.6, **kw))
    out.append(P(text(*R_(0, 50 * s), 120 * s, day, rot=rot, font=PIXFONT), N_INK, R=6, stack=True, k=0.6, **kw))
    for dx in (-70, 70):
        out.append(P(rrect(*R_(dx * s - 9 * s, -h / 2 - 22 * s), 18 * s, 44 * s, 8 * s, rot=rot), N_GREY, R=6 * s, **kw))
    return out


def trophy(x, y, s=1.0, col=N_YELLOW, shade=N_ORANGE, screen=False):
    """Pixel-friendly trophy cup; (x, y) = centre of the cup bowl, ~220 px tall at s=1."""
    kw = dict(screen=screen)
    def handles(ctx):
        ctx.set_line_width(22 * s)
        for sg in (-1, 1):
            ctx.new_sub_path(); ctx.arc(x + sg * 78 * s, y - 20 * s, 38 * s, -math.pi / 2, math.pi / 2) if sg > 0 else \
                ctx.arc_negative(x - 78 * s, y - 20 * s, 38 * s, -math.pi / 2, math.pi / 2)
            ctx.stroke()
    def bowl(ctx):
        ctx.move_to(x - 90 * s, y - 70 * s); ctx.line_to(x + 90 * s, y - 70 * s)
        ctx.curve_to(x + 90 * s, y + 40 * s, x + 40 * s, y + 70 * s, x, y + 70 * s)
        ctx.curve_to(x - 40 * s, y + 70 * s, x - 90 * s, y + 40 * s, x - 90 * s, y - 70 * s); ctx.close_path(); ctx.fill()
    return [P(handles, shade, R=8 * s, **kw), P(bowl, col, R=40 * s, gloss=0.6, **kw),
            P(rrect(x - 18 * s, y + 60 * s, 36 * s, 50 * s, 4 * s), shade, R=8 * s, **kw),
            P(rrect(x - 70 * s, y + 105 * s, 140 * s, 40 * s, 8 * s), col, R=10 * s, **kw),
            P(rrect(x - 45 * s, y - 50 * s, 22 * s, 70 * s, 8 * s), N_WHITE, R=6 * s, stack=True, **kw),
            P(star4(x + 12 * s, y - 5 * s, 34 * s), shade, R=6 * s, stack=True, **kw)]


def meter(x, y, n, filled, w=60, h=36, gap=10, on=N_GREEN, off=N_PURPLE, screen=False):
    """Segmented game-style bar (left edge x, centre y). filled may be fractional (pops segments in)."""
    out_on, out_off = [], []
    for k in range(n):
        f = max(0.0, min(1.0, filled - k))
        bx = x + k * (w + gap)
        out_off.append(rrect(bx, y - h / 2, w, h, 4))
        if f > 0.05:
            out_on.append(rrect(bx + w * (1 - f) / 2, y - h * f / 2, w * f, h * f, 4))
    res = [P(multi(out_off), off, R=6, screen=screen)]
    if out_on: res.append(P(multi(out_on), on, R=6, screen=screen, z=5))
    return res


def cross_out(x, y, r, p=1.0, col=N_RED, w=34, screen=False):
    """Big red X (p 0..1 draws the strokes in)."""
    a = min(1, p * 2); b = max(0, p * 2 - 1)
    pcs = []
    if a > 0: pcs.append(P(line([(x - r, y - r), (x - r + 2 * r * a, y - r + 2 * r * a)], w), col, R=w / 2, z=80, screen=screen))
    if b > 0: pcs.append(P(line([(x + r, y - r), (x + r - 2 * r * b, y - r + 2 * r * b)], w), col, R=w / 2, z=80, screen=screen))
    return pcs


def cockpit(t, blink=True):
    """Screen-space spaceship cockpit frame for POV shots (window pillars, top bar, dashboard with lights)."""
    out = [P(poly([(-20, -20), (1100, -20), (1100, 150), (820, 210), (260, 210), (-20, 150)]), N_NIGHT, R=20, screen=True, z=200),
           P(poly([(-20, 150), (260, 210), (120, 1500), (-20, 1500)]), N_NIGHT, R=20, screen=True, z=200),
           P(poly([(1100, 150), (820, 210), (960, 1500), (1100, 1500)]), N_NIGHT, R=20, screen=True, z=200),
           P(multi([line([(-20, 150), (260, 210), (820, 210), (1100, 150)], 14), line([(260, 210), (120, 1500)], 14),
                    line([(820, 210), (960, 1500)], 14)]), N_VIOLET, R=6, screen=True, z=210),
           P(poly([(-20, 1500), (1100, 1500), (1100, 1940), (-20, 1940)]), N_PURPLE, R=20, screen=True, z=200),
           P(line([(-20, 1500), (1100, 1500)], 16), N_VIOLET, R=6, screen=True, z=210),
           P(rrect(330, 1540, 420, 150, 16), N_INK, R=10, screen=True, z=210)]
    lights = []
    for k in range(6):
        on = (int(t * 6) + k * 3) % 5 < 3 if blink else True
        if on: lights.append((k, rrect(150 + (k % 3) * 50 if k < 3 else 790 + (k % 3) * 50, 1560, 30, 30, 4)))
    cols = (N_RED, N_GREEN, N_YELLOW)
    for ci in range(3):
        g = [d for k, d in lights if k % 3 == ci]
        if g: out.append(P(multi(g), cols[ci], R=4, screen=True, z=220))
    return out


def speed_lines(t, n=14, cx=540, cy=900, seed=9, col=N_ICE):
    """Screen-space warp lines radiating from (cx, cy)."""
    rr = random.Random(seed); d = []
    for k in range(n):
        a = rr.uniform(0, 2 * math.pi); sp = rr.uniform(0.8, 1.4)
        r0 = ((t * 1400 * sp + rr.uniform(0, 900)) % 900) + 120
        d.append(line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * (r0 + 160), cy + math.sin(a) * (r0 + 160))], 10))
    return [P(multi(d), col, R=4, screen=True, z=150)]


def pine(x, yb, h=220, col=N_DGREEN, trunk=N_BROWN, screen=False):
    """Simple stacked-triangle pine tree standing at (x, yb)."""
    w = h * 0.5
    tiers = [poly([(x - w * (1 - k * 0.22), yb - h * 0.12 - k * h * 0.26), (x, yb - h * 0.62 - k * h * 0.26),
                   (x + w * (1 - k * 0.22), yb - h * 0.12 - k * h * 0.26)]) for k in range(3)]
    return [P(rrect(x - h * 0.06, yb - h * 0.18, h * 0.12, h * 0.2, 2), trunk, R=6, screen=screen),
            P(multi(tiers), col, R=h * 0.1, screen=screen)]


# ---------- orbit diagrams / explainer props (pixel80s friendly) ----------
def orbit_point(cx, cy, q, e, peri, th):
    """Point on a Kepler orbit with the Sun (focus) at (cx, cy): perihelion distance q, eccentricity e,
    perihelion direction `peri` (radians, screen coords), true anomaly th (radians, 0 = perihelion)."""
    r = q * (1 + e) / (1 + e * math.cos(th))
    return cx + math.cos(peri + th) * r, cy + math.sin(peri + th) * r


def orbit_pts(cx, cy, q, e, peri, th0=-2.9, th1=2.9, n=160):
    """Polyline of an orbit between true anomalies th0..th1 (use e=0 for a circle of radius q)."""
    return [orbit_point(cx, cy, q, e, peri, th0 + (th1 - th0) * k / (n - 1)) for k in range(n)]


def dotted(pts, step=40, size=10, col=N_PURPLE, phase=0.0, screen=False):
    """Square dots every `step` px along a polyline (dotted orbit / path). phase shifts the dots (marching ants)."""
    out, acc = [], -phase % step
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        while acc <= L and L > 0:
            k = acc / L; x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
            out.append(rrect(x - size / 2, y - size / 2, size, size, 0)); acc += step
        acc -= L
    return [P(multi(out), col, R=4, screen=screen)] if out else []


def motion_lines(t, dx, dy, n=16, seed=3, col=N_ICE, speed=2400, length=(90, 220), width=8,
                 box=(-150, -150, 1230, 2070), screen=True):
    """Parallel speed lines streaming along the unit direction (dx, dy) – sells 'very fast' (default screen space)."""
    rr = random.Random(seed); d = []
    span = (box[2] - box[0]) + (box[3] - box[1])
    for k in range(n):
        u, v = rr.uniform(box[0], box[2]), rr.uniform(box[1], box[3])
        s = (t * speed * rr.uniform(0.7, 1.3) + rr.uniform(0, span)) % span - span / 2
        x, y = u + dx * s, v + dy * s
        L = rr.uniform(*length)
        d.append(line([(x, y), (x - dx * L, y - dy * L)], width))
    return [P(multi(d), col, R=4, screen=screen)]


def ice_cube(x, y, s=1.0, rot=0.0, screen=False):
    """Pixel ice cube icon (~140 px at s=1) with a white shine."""
    kw = dict(screen=screen); w = 140 * s
    return [P(rrect(x - w / 2 - 10 * s, y - w / 2 - 10 * s, w + 20 * s, w + 20 * s, 18 * s, rot=rot, cx=x, cy=y), N_CYAN, **kw),
            P(rrect(x - w / 2, y - w / 2, w, w, 12 * s, rot=rot, cx=x, cy=y), N_ICE, **kw),
            P(rrect(x - w * 0.32, y - w * 0.34, w * 0.16, w * 0.42, 4 * s, rot=rot, cx=x, cy=y), N_WHITE, **kw),
            P(rrect(x - w * 0.1, y - w * 0.34, w * 0.12, w * 0.12, 3 * s, rot=rot, cx=x, cy=y), N_WHITE, **kw)]


def stamp(x, y, s, txt, rot=-0.2, col=N_RED, font=None, screen=False):
    """Rubber-stamp verdict: thick rounded frame + text, rotated. ~ (len(txt)*0.75+1)*96*s wide."""
    kw = dict(screen=screen)
    fs = 96 * s; w = fs * (len(txt) * 1.0 + 0.9); h = fs * 1.9; lw = 18 * s
    c, sn = math.cos(rot), math.sin(rot)
    def frame(ctx):
        ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.set_line_width(lw)
        ctx.rectangle(-w / 2, -h / 2, w, h); ctx.stroke(); ctx.restore()
    return [P(frame, col, **kw), P(text(x, y, fs, txt, rot=rot, font=font or PIXFONT), col, **kw)]


def bullet(x, y, s=1.0, screen=False):
    """Side view of a rifle bullet pointing right; (x, y) = centre of the casing, ~170 px long at s=1."""
    kw = dict(screen=screen)
    return [P(rrect(x - 85 * s, y - 24 * s, 110 * s, 48 * s, 6 * s), N_YELLOW, **kw),
            P(rrect(x - 85 * s, y - 28 * s, 16 * s, 56 * s, 4 * s), N_ORANGE, **kw),
            P(poly([(x + 22 * s, y - 22 * s), (x + 55 * s, y - 18 * s), (x + 85 * s, y), (x + 55 * s, y + 18 * s), (x + 22 * s, y + 22 * s)]), N_ORANGE, **kw),
            P(rrect(x - 60 * s, y - 16 * s, 70 * s, 10 * s, 3 * s), N_WHITE, **kw)]


def thermometer(x, y, s=1.0, level=0.0, screen=False):
    """Vertical thermometer, bulb centre at (x, y); level 0..1 fills the red column (~330 px tall at s=1)."""
    kw = dict(screen=screen)
    th = 260 * s; tw = 44 * s
    out = [P(multi([rrect(x - tw / 2 - 12 * s, y - th - 12 * s, tw + 24 * s, th + 24 * s, 30 * s), circle(x, y, 52 * s)]), N_WHITE, **kw),
           P(multi([rrect(x - tw / 2, y - th, tw, th, 20 * s), circle(x, y, 40 * s)]), N_NIGHT, **kw)]
    lv = max(0.0, min(1.0, level))
    out.append(P(multi([rrect(x - tw / 2 + 8 * s, y - 30 * s - (th - 40 * s) * lv, tw - 16 * s, 30 * s + (th - 40 * s) * lv, 10 * s),
                        circle(x, y, 32 * s)]), N_RED, **kw))
    out.append(P(multi([rrect(x + tw / 2 + 8 * s, y - th + k * 50 * s, 26 * s, 8 * s, 0) for k in range(5)]), N_WHITE, **kw))
    return out


def fence(x0, x1, yb, h=110, step=130, col=N_BROWN, rail=N_BROWN, screen=False):
    """Simple wooden fence: posts every `step` px standing at y=yb, two rails."""
    kw = dict(screen=screen)
    posts = [poly([(x - 14, yb), (x - 14, yb - h + 12), (x, yb - h), (x + 14, yb - h + 12), (x + 14, yb)])
             for x in range(int(x0), int(x1) + 1, step)]
    rails = [rrect(x0 - 20, yb - h * f - 8, x1 - x0 + 40, 16, 4) for f in (0.35, 0.72)]
    return [P(multi(rails), rail * 0.8, **kw), P(multi(posts), col, **kw)]


def cat_sitting(x, yb, s=1.0, t=0.0, look=0.0, col=N_INK, eye=N_YELLOW, screen=False):
    """Sitting cat silhouette (back view-ish) at ground y=yb, ~150 px tall at s=1, swishing tail.
    look -1..1 turns the head/eyes left/right (e.g. to follow meteors)."""
    kw = dict(screen=screen)
    S = lambda a, b: (x + a * s, yb - b * s)
    tw = math.sin(t * 2.2) * 30
    hx, hy = S(look * 8, 118)
    body = [ellipse(*S(0, 48), 50 * s, 56 * s), circle(hx, hy, 36 * s),
            poly([(hx - 34 * s, hy - 8 * s), (hx - 26 * s, hy - 52 * s), (hx - 6 * s, hy - 28 * s)]),
            poly([(hx + 34 * s, hy - 8 * s), (hx + 26 * s, hy - 52 * s), (hx + 6 * s, hy - 28 * s)])]
    tail = line([S(40, 12), S(80, 22), S(96 + tw * 0.3, 60), S(84 + tw, 86)], 16 * s)
    out = [P(multi(body), col, **kw), P(tail, col, **kw)]
    out.append(P(multi([ellipse(hx + (-14 + look * 6) * s, hy - 4 * s, 7 * s, 9 * s),
                        ellipse(hx + (14 + look * 6) * s, hy - 4 * s, 7 * s, 9 * s)]), eye, **kw))
    return out


def telescope(x, yb, s=1.0, ang=-0.9, col=N_WHITE, leg=N_GREY, screen=False):
    """Little telescope on a tripod standing at (x, yb); ang = tube angle (radians, -pi/2 = straight up)."""
    kw = dict(screen=screen)
    hx, hy = x, yb - 120 * s
    legs = line([(x - 55 * s, yb), (hx, hy), (x + 55 * s, yb)], 10 * s)
    c, sn = math.cos(ang), math.sin(ang)
    a = (hx - c * 70 * s, hy - sn * 70 * s); b = (hx + c * 110 * s, hy + sn * 110 * s)
    return [P(multi([legs, line([(hx, hy), (x, yb)], 10 * s)]), leg, **kw), P(line([a, b], 34 * s), col, **kw),
            P(line([(b[0] - c * 10 * s, b[1] - sn * 10 * s), b], 44 * s), N_CYAN, **kw)]


def cabin(x, yb, s=1.0, t=0.0, wall=N_BROWN, roof=N_RED, light=N_YELLOW, smoke=N_GREY, screen=False):
    """Small cabin standing at (x, yb) with a lit window and chimney smoke puffs (~220 px wide at s=1)."""
    kw = dict(screen=screen)
    w, h = 220 * s, 130 * s
    out = [P(rrect(x + 50 * s, yb - h - 95 * s, 34 * s, 70 * s, 2), wall * 0.8, **kw),
           P(rrect(x - w / 2, yb - h, w, h, 4 * s), wall, **kw),
           P(poly([(x - w / 2 - 22 * s, yb - h + 6 * s), (x, yb - h - 90 * s), (x + w / 2 + 22 * s, yb - h + 6 * s)]), roof, **kw),
           P(multi([rrect(x - 75 * s, yb - 95 * s, 50 * s, 46 * s, 3 * s), rrect(x + 20 * s, yb - 95 * s, 50 * s, 46 * s, 3 * s)]), light, **kw),
           P(rrect(x - 20 * s, yb - 70 * s, 30 * s, 70 * s, 3 * s), N_INK, **kw)]
    puffs = []
    for k in range(4):
        a = ((t * 0.5 + k / 4) % 1)
        puffs.append(circle(x + 67 * s + a * 60 * s + math.sin(t * 2 + k) * 10 * s, yb - h - 110 * s - a * 160 * s, (12 + 16 * a) * s))
    out.append(P(multi(puffs), smoke, **kw))
    return out


# =====================================================================================
# ---------- meeting-room / history-table props (clay; made for historie-nu, generic) ----------
SEPIA_TONE = (1.10, 0.93, 0.70)


def tint(pieces, k, tone=SEPIA_TONE, keep=0.0):
    """Hand-tinted photo look: mix each piece's colour towards a sepia version by k (0..1).
    keep>0 keeps that much of the original saturation (e.g. flags in a tinted 1945 photo)."""
    import numpy as _np
    if k <= 0: return pieces
    tn = _np.array(tone, _np.float32)
    for p in pieces:
        c = p.color
        lum = float(c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11)
        sep = _np.clip(lum * tn * 0.92 + 0.06, 0, 1).astype(_np.float32)
        kk = k * (1 - keep)
        p.color = (c * (1 - kk) + sep * kk).astype(_np.float32)
    return pieces


FLAG_RED = rgb('#C8303A'); FLAG_BLUE = rgb('#253F8F'); FLAG_YEL = rgb('#F2C230'); FLAG_WHITE = rgb('#F4F0E6')
RU_BLUE = rgb('#2A5BB0'); PL_RED = rgb('#D42A45'); FR_BLUE = rgb('#2F4FA8')


def _star_pts(cx, cy, r, rot=-math.pi / 2, inner=0.42):
    return [(cx + math.cos(rot + i * math.pi / 5) * (r if i % 2 == 0 else r * inner),
             cy + math.sin(rot + i * math.pi / 5) * (r if i % 2 == 0 else r * inner)) for i in range(10)]


def flag(kind, x, y, w, h, t=0.0, amp=None, screen=False, z=0, col=None):
    """Waving clay flag, top-left at (x, y). kind: USA | UK | USSR | CHINA | RUSSIA | POLAND | FRANCE | BLANK (col=...).
    Simplified national designs (no emblems beyond stars) – identification only."""
    amp = h * 0.09 if amp is None else amp
    kw = dict(screen=screen)
    def M(px, py):
        return (x + px, y + py + amp * math.sin(t * 5 - px / max(1, w) * 3.0) * (px / max(1, w)))
    def outline(ctx):
        n = 8
        top = [M(w * i / n, 0) for i in range(n + 1)]
        bot = [M(w * i / n, h) for i in range(n, -1, -1)]
        ctx.move_to(*top[0])
        for p in top[1:] + bot: ctx.line_to(*p)
        ctx.close_path()
    def decal(path_pts_list):
        def d(ctx):
            ctx.save(); outline(ctx); ctx.clip()
            for pts in path_pts_list:
                mp = [M(*p) for p in pts]
                ctx.move_to(*mp[0])
                for p in mp[1:]: ctx.line_to(*p)
                ctx.close_path()
            ctx.fill(); ctx.restore()
        return d
    def rect(u0, v0, u1, v1, n=6):
        top = [(u0 + (u1 - u0) * i / n, v0) for i in range(n + 1)]
        return top + [(u0 + (u1 - u0) * i / n, v1) for i in range(n, -1, -1)]
    def band(a, b, wd):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * wd / 2, dx / L * wd / 2
        return [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]
    def bg(c):
        def d(ctx): outline(ctx); ctx.fill()
        return P(d, c, R=max(2, h * 0.14), z=z, **kw)
    dk = dict(R=max(1.5, h * 0.05), stack=True, k=0.35, **kw)
    out = []
    if kind == 'USA':
        out.append(bg(FLAG_RED))
        out.append(P(decal([rect(0, h * (2 * k + 1) / 7, w, h * (2 * k + 2) / 7) for k in range(3)]), FLAG_WHITE, **dk))
        out.append(P(decal([rect(0, 0, w * 0.42, h * 4 / 7)]), NAVY, **dk))
        out.append(P(decal([_star_pts(w * (0.08 + 0.13 * i), h * (0.12 + 0.19 * j), h * 0.055) for i in range(3) for j in range(3)]), FLAG_WHITE, **dk))
    elif kind == 'UK':
        out.append(bg(FLAG_BLUE))
        out.append(P(decal([band((0, 0), (w, h), h * 0.22), band((w, 0), (0, h), h * 0.22)]), FLAG_WHITE, **dk))
        out.append(P(decal([band((0, 0), (w, h), h * 0.07), band((w, 0), (0, h), h * 0.07)]), FLAG_RED, **dk))
        out.append(P(decal([rect(w / 2 - h * 0.17, 0, w / 2 + h * 0.17, h), rect(0, h * 0.33, w, h * 0.67)]), FLAG_WHITE, **dk))
        out.append(P(decal([rect(w / 2 - h * 0.1, 0, w / 2 + h * 0.1, h), rect(0, h * 0.4, w, h * 0.6)]), FLAG_RED, **dk))
    elif kind == 'USSR':
        out.append(bg(FLAG_RED))
        cx_, cy_, r_ = w * 0.18, h * 0.5, h * 0.17
        arc = [(cx_ + math.cos(a) * (r_ + h * 0.035), cy_ + math.sin(a) * (r_ + h * 0.035)) for a in [math.pi * (0.75 + 1.25 * i / 10) for i in range(11)]]
        arc += [(cx_ + math.cos(a) * (r_ - h * 0.035), cy_ + math.sin(a) * (r_ - h * 0.035)) for a in [math.pi * (2.0 - 1.25 * i / 10) for i in range(11)]]
        out.append(P(decal([_star_pts(w * 0.2, h * 0.15, h * 0.09), arc,
                            band((w * 0.09, h * 0.7), (w * 0.27, h * 0.36), h * 0.06), band((w * 0.22, h * 0.29), (w * 0.33, h * 0.42), h * 0.1)]), FLAG_YEL, **dk))
    elif kind == 'CHINA':
        out.append(bg(FLAG_RED))
        st = [_star_pts(w * 5 / 30, h * 5 / 20, h * 3 / 20)]
        for (u, v) in ((10, 2), (12, 4), (12, 7), (10, 9)):
            st.append(_star_pts(w * u / 30, h * v / 20, max(2.5, h / 20)))
        out.append(P(decal(st), FLAG_YEL, **dk))
    elif kind == 'RUSSIA':
        out.append(bg(FLAG_WHITE))
        out.append(P(decal([rect(0, h / 3, w, 2 * h / 3)]), RU_BLUE, **dk))
        out.append(P(decal([rect(0, 2 * h / 3, w, h)]), FLAG_RED, **dk))
    elif kind == 'POLAND':
        out.append(bg(FLAG_WHITE))
        out.append(P(decal([rect(0, h / 2, w, h)]), PL_RED, **dk))
    elif kind == 'FRANCE':
        out.append(bg(FLAG_WHITE))
        out.append(P(decal([rect(0, 0, w / 3, h)]), FR_BLUE, **dk))
        out.append(P(decal([rect(2 * w / 3, 0, w, h)]), FLAG_RED, **dk))
    else:
        out.append(bg(col if col is not None else WHITE))
    return out


def desk_flag(kind, x, yb, s=1.0, t=0.0, rise=1.0, screen=False, col=None):
    """Small table flag on a pole standing on the table at (x, yb). rise 0..1 pops it up out of the base."""
    kw = dict(screen=screen)
    ph = 170 * s * rise
    out = [P(ellipse(x, yb, 26 * s, 10 * s), rgb('#7A5A3A'), R=8 * s, **kw)]
    if rise > 0.03:
        out.append(P(line([(x, yb), (x, yb - ph)], 7 * s), rgb('#C9A24A'), R=3 * s, gloss=0.5, **kw))
        out += flag(kind, x + 3 * s, yb - ph, 92 * s * rise, 60 * s * rise, t, screen=screen, col=col)
        out.append(P(circle(x, yb - ph - 4 * s, 7 * s), rgb('#E2BE5A'), R=5 * s, gloss=0.6, **kw))
    return out


def place_card(x, y, s, txt, paper=None, ink=None, rot=0.0, w=None, size=None, stripe=None, screen=False, z=0):
    """Tent place card centred at (x, y) with raised lettering. stripe = optional colour band at the bottom."""
    kw = dict(screen=screen)
    paper = WHITE if paper is None else paper
    ink = INKC if ink is None else ink
    size = 58 * s if size is None else size
    w = max(150 * s, len(txt) * size * 0.62 + 50 * s) if w is None else w
    h = size * 1.55
    out = [P(rrect(x - w / 2 + 8 * s, y - h / 2 + 10 * s, w, h, 8 * s, rot=rot, cx=x, cy=y), paper * 0.55, R=10 * s, z=z, **kw),
           P(rrect(x - w / 2, y - h / 2, w, h, 8 * s, rot=rot, cx=x, cy=y), paper, R=14 * s, z=z, gloss=0.15, **kw)]
    if stripe is not None:
        out.append(P(rrect(x - w / 2, y + h * 0.28, w, h * 0.22, 6 * s, rot=rot, cx=x, cy=y), stripe, R=6 * s, stack=True, k=0.4, **kw))
    out.append(P(text(x, y - h * 0.04, size, txt, rot=rot), ink, R=max(2, size * 0.06), stack=True, k=0.6, **kw))
    return out


def round_table(cx, cy, rx, ry, top=None, edge=None, skirt=70, cloth=None, scallop=True, screen=False, z=0):
    """Round table seen from the front and above: top ellipse + front skirt (or a tablecloth drape)."""
    kw = dict(screen=screen)
    top = rgb('#F1E4C8') if top is None else top
    edge = top * 0.8 if edge is None else edge
    out = []
    def skirt_d(ctx):
        n = 28
        ctx.move_to(cx - rx, cy)
        for i in range(n + 1):
            a = math.pi - math.pi * i / n
            ctx.line_to(cx + math.cos(a) * rx, cy + math.sin(a) * ry * -1 * -1)
        for i in range(n + 1):
            a = math.pi * i / n
            xx = cx + math.cos(a) * rx
            dy = skirt + (10 * math.sin(i * 1.7) if scallop else 0)
            ctx.line_to(xx, cy + math.sin(a) * ry + dy)
        ctx.close_path(); ctx.fill()
    out.append(P(skirt_d, edge, R=26, z=z, **kw))
    if cloth is not None and scallop:
        def folds(ctx):
            ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for i in range(1, 12):
                a = math.pi * i / 12
                xx = cx + math.cos(a) * rx; yy = cy + math.sin(a) * ry
                ctx.move_to(xx, yy + 8); ctx.line_to(xx, yy + skirt - 8); ctx.stroke()
        out.append(P(folds, edge * 0.85, R=3, stack=True, carve=True, **kw))
    out.append(P(ellipse(cx, cy, rx, ry), top, R=40, z=z, gloss=0.18, **kw))
    if cloth is not None:
        out.append(P(ellipse(cx, cy, rx * 0.8, ry * 0.72), cloth, R=10, stack=True, k=0.3, **kw))
    return out


def chair_front(x, yb, s=1.0, wood=None, pad=None, rock=0.0, screen=False, z=0):
    """Empty chair seen from the front, feet at yb. rock = small rotation (radians) around the right back foot."""
    kw = dict(screen=screen)
    wood = WOOD_D if wood is None else wood
    pad = rgb('#9E2B2B') if pad is None else pad
    px, py = x + 120 * s, yb
    c, sn = math.cos(rock), math.sin(rock)
    def R_(dx, dy):
        X, Y = x + dx * s - px, yb + dy * s - py
        return (px + X * c - Y * sn, py + X * sn + Y * c)
    def pg(pts): return poly([R_(*p) for p in pts])
    def ln(pts, wd): return line([R_(*p) for p in pts], wd * s)
    out = []
    # back legs (shorter, behind)
    out.append(P(multi([ln([(-95, -260), (-100, -40)], 26), ln([(95, -260), (100, -40)], 26)]), wood * 0.8, R=11 * s, z=z, **kw))
    # backrest frame + padded panel
    out.append(P(pg([(-110, -300), (-118, -560), (-60, -610), (60, -610), (118, -560), (110, -300)]), wood, R=30 * s, z=z, gloss=0.3, **kw))
    out.append(P(pg([(-80, -320), (-86, -540), (-45, -575), (45, -575), (86, -540), (80, -320)]), pad, R=34 * s, z=z + 4, gloss=0.2, **kw))
    out.append(P(multi([circle(*R_(dx, dy), 7 * s) for dx in (-45, 0, 45) for dy in (-500, -420, -350)]), pad * 0.7, R=4 * s, stack=True, carve=True, **kw))
    # seat
    out.append(P(pg([(-150, -250), (150, -250), (165, -185), (-165, -185)]), pad, R=30 * s, z=z + 10, gloss=0.2, **kw))
    out.append(P(pg([(-168, -190), (168, -190), (160, -150), (-160, -150)]), wood, R=14 * s, z=z + 12, gloss=0.3, **kw))
    # front legs
    out.append(P(multi([ln([(-140, -160), (-150, 0)], 32), ln([(140, -160), (150, 0)], 32)]), wood, R=14 * s, z=z + 12, **kw))
    return out


def chair_back(x, ytop, s=1.0, wood=None, pad=None, screen=False, z=0):
    """High chair backrest seen from the front (for a seated figure to sit in front of). ytop = top of backrest."""
    kw = dict(screen=screen)
    wood = WOOD_D if wood is None else wood
    pad = rgb('#9E2B2B') if pad is None else pad
    return [P(rrect(x - 105 * s, ytop, 210 * s, 360 * s, 60 * s), wood, R=28 * s, z=z, gloss=0.3, **kw),
            P(rrect(x - 78 * s, ytop + 28 * s, 156 * s, 320 * s, 46 * s), pad, R=30 * s, z=z, gloss=0.2, **kw)]


def seated_figure(x, yt, s=1.0, suit=None, hair=None, tie=None, skin=None, look=(0.0, 0.0), talk=0.0, tap=0.0,
                  nod=0.0, screen=False, z=0):
    """GENERIC seated person behind a table (no likeness – same face for everyone). yt = table line where the hands rest.
    Returns (back, front): add `back` BEFORE the table, `front` (forearms + hands) AFTER it.
    talk 0..1 raises the right hand in an open-palm 'talking' gesture; tap 0..1 lifts both hands slightly; nod tilts head."""
    kw = dict(screen=screen)
    suit = NAVY if suit is None else suit
    hair = rgb('#5A4636') if hair is None else hair
    tie = rgb('#D9A23A') if tie is None else tie
    skin = SKIN if skin is None else skin
    back, front = [], []
    hx, hy = x + nod * 6 * s, yt - 300 * s + abs(nod) * 4 * s
    # torso
    back.append(P(ellipse(x, yt - 95 * s, 112 * s, 165 * s), suit, R=70 * s, z=z, gloss=0.15, **kw))
    back.append(P(poly([(x - 34 * s, yt - 238 * s), (x + 34 * s, yt - 238 * s), (x, yt - 140 * s)]), WHITE, R=8 * s, stack=True, k=0.5, **kw))
    back.append(P(poly([(x - 10 * s, yt - 228 * s), (x + 10 * s, yt - 228 * s), (x + 15 * s, yt - 160 * s), (x, yt - 140 * s), (x - 15 * s, yt - 160 * s)]),
                  tie, R=6 * s, stack=True, k=0.6, gloss=0.3, **kw))
    back.append(P(multi([line([(x - 34 * s, yt - 238 * s), (x - 52 * s, yt - 120 * s)], 10 * s),
                         line([(x + 34 * s, yt - 238 * s), (x + 52 * s, yt - 120 * s)], 10 * s)]), suit * 0.75, R=4 * s, stack=True, carve=True, **kw))
    # head
    back.append(P(rrect(hx - 26 * s, hy + 30 * s, 52 * s, 50 * s, 16 * s), skin * 0.92, R=16 * s, z=z, **kw))
    back.append(P(multi([circle(hx - 60 * s, hy + 4 * s, 15 * s), circle(hx + 60 * s, hy + 4 * s, 15 * s)]), skin * 0.95, R=10 * s, z=z, **kw))
    back.append(P(circle(hx, hy, 62 * s), skin, R=58 * s, z=z, gloss=0.18, **kw))
    def cap(ctx):
        ctx.arc(hx, hy + 2 * s, 66 * s, math.pi * 1.02, math.pi * 1.98)
        ctx.curve_to(hx + 50 * s, hy - 26 * s, hx - 20 * s, hy - 40 * s, hx - 66 * s, hy - 6 * s)
        ctx.close_path(); ctx.fill()
    back.append(P(cap, hair, R=20 * s, stack=True, k=0.8, gloss=0.2, **kw))
    lx, ly = look
    back.append(P(multi([circle(hx + dx * s + lx * 5 * s, hy - 2 * s + ly * 4 * s, 8.5 * s) for dx in (-22, 22)]), INKC, R=7 * s, stack=True, k=0.6, gloss=0.6, **kw))
    back.append(P(ellipse(hx + lx * 4 * s, hy + 14 * s, 11 * s, 13 * s), skin * 0.93, R=10 * s, stack=True, k=0.7, **kw))
    def m(ctx):
        ctx.set_line_width(5.5 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.arc(hx + lx * 4 * s, hy + 18 * s, 17 * s, 0.25 * math.pi, 0.75 * math.pi); ctx.stroke()
    back.append(P(m, rgb('#6A2E2A'), R=3 * s, stack=True, carve=True, **kw))
    # arms: upper arms (behind table line), forearms + hands on the table (front)
    lift = tap * 18 * s
    for side in (-1, 1):
        sx, sy = x + side * 92 * s, yt - 200 * s
        ex, ey = x + side * 128 * s, yt - 50 * s
        back.append(P(line([(sx, sy), (ex, ey)], 46 * s), suit * 0.9, R=22 * s, z=z, **kw))
        if side == 1 and talk > 0.02:
            hx2, hy2 = x + 150 * s + 30 * s * talk, yt - 60 * s - 140 * s * talk
            front.append(P(line([(ex, ey), (hx2, hy2)], 42 * s), suit * 0.9, R=20 * s, z=z + 20, **kw))
            front.append(P(ellipse(hx2, hy2 - 8 * s, 26 * s, 30 * s, 0.25), skin, R=18 * s, z=z + 24, **kw))
            fing = [line([(hx2 + (k - 1.5) * 12 * s, hy2 - 20 * s), (hx2 + (k - 1.5) * 15 * s + 4 * s, hy2 - (58 - abs(k - 1.5) * 8) * s)], 11 * s) for k in range(4)]
            fing.append(line([(hx2 - 20 * s, hy2), (hx2 - 42 * s, hy2 - 22 * s)], 12 * s))
            front.append(P(multi(fing), skin, R=6 * s, z=z + 26, **kw))
        else:
            hx2, hy2 = x + side * 62 * s, yt + 18 * s - lift
            front.append(P(line([(ex, ey), (hx2, hy2)], 42 * s), suit * 0.9, R=20 * s, z=z + 20, **kw))
            front.append(P(ellipse(hx2, hy2, 28 * s, 22 * s), skin, R=18 * s, z=z + 24, **kw))
    return back, front


def wall_calendar(x, y, s, head, big=None, head_col=None, rot=0.0, grid=None, circle_day=None, screen=False):
    """Clay wall calendar page centred at (x, y), ~300x330 at s=1. head = header text, big = large text (optional),
    grid = number of day boxes in a week row (draws a 7-day strip when big is None); circle_day = index to ring."""
    kw = dict(screen=screen)
    head_col = rgb('#D8323F') if head_col is None else head_col
    w, h = 300 * s, 330 * s
    c, sn = math.cos(rot), math.sin(rot)
    R_ = lambda dx, dy: (x + dx * c - dy * sn, y + dx * sn + dy * c)
    out = [P(rrect(x - w / 2 + 12 * s, y - h / 2 + 14 * s, w, h, 14 * s, rot=rot, cx=x, cy=y), rgb('#3A2E2A') * 0.6, R=16 * s, **kw),
           P(rrect(x - w / 2, y - h / 2, w, h, 14 * s, rot=rot, cx=x, cy=y), WHITE, R=24 * s, gloss=0.12, **kw),
           P(rrect(x - w / 2, y - h / 2, w, 100 * s, 14 * s, rot=rot, cx=x, cy=y), head_col, R=14 * s, stack=True, **kw)]
    fs = min(56 * s, (w - 30 * s) / max(1, len(head)) * 1.6)
    out.append(P(text(*R_(0, -h / 2 + 52 * s), fs, head, rot=rot), WHITE, R=4 * s, stack=True, k=0.6, **kw))
    if big is not None:
        bs = min(130 * s, (w - 30 * s) / max(1, len(big)) * 1.75)
        out.append(P(text(*R_(0, 50 * s), bs, big, rot=rot), INKC, R=6 * s, stack=True, k=0.6, **kw))
    else:
        n = grid or 7
        bw = (w - 40 * s) / n
        boxes = []
        for row in range(3):
            for i in range(n):
                bx, by = -w / 2 + 20 * s + i * bw, -h / 2 + 125 * s + row * 62 * s
                boxes.append(rrect(*R_(bx + 4 * s, by), bw - 8 * s, 48 * s, 6 * s, rot=rot))
        out.append(P(multi(boxes), rgb('#D9D2C4'), R=4 * s, stack=True, carve=True, **kw))
        if circle_day is not None:
            bx = -w / 2 + 20 * s + circle_day * bw + bw / 2
            def ring(ctx, bx=bx):
                ctx.set_line_width(9 * s); cx_, cy_ = R_(bx, -h / 2 + 211 * s)
                ctx.arc(cx_, cy_, 40 * s, 0, 2 * math.pi); ctx.stroke()
            out.append(P(ring, head_col, R=4 * s, stack=True, k=0.7, **kw))
    for dx in (-80, 80):
        out.append(P(rrect(*R_(dx * s - 9 * s, -h / 2 - 24 * s), 18 * s, 46 * s, 8 * s, rot=rot), IRON, R=7 * s, gloss=0.5, **kw))
    return out


def newspaper(x, y, w, h, headline, rot=0.0, sub=None, screen=False, z=0):
    """Clay newspaper page centred at (x, y). headline: list of lines (big), sub: small top banner text."""
    kw = dict(screen=screen)
    c, sn = math.cos(rot), math.sin(rot)
    R_ = lambda dx, dy: (x + dx * c - dy * sn, y + dx * sn + dy * c)
    out = [P(rrect(x - w / 2, y - h / 2, w, h, 6, rot=rot, cx=x, cy=y), rgb('#F1ECDF'), R=14, k=0.5, z=z, gloss=0.1, **kw)]
    if sub:
        out.append(P(text(*R_(0, -h * 0.40), h * 0.07, sub, rot=rot), INKC, R=3, stack=True, k=0.6, **kw))
        out.append(P(line([R_(-w * 0.42, -h * 0.34), R_(w * 0.42, -h * 0.34)], 6), INKC, R=2, stack=True, k=0.5, **kw))
    n = len(headline)
    hs = min(h * 0.17, w * 0.9 / max(len(s_) for s_ in headline) * 1.55)
    for i, ln in enumerate(headline):
        out.append(P(text(*R_(0, -h * 0.2 + i * hs * 1.08), hs, ln, rot=rot), INKC, R=5, stack=True, k=0.7, **kw))
    def cols(ctx):
        ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.set_line_width(h * 0.022)
        y0 = -h * 0.2 + n * hs * 1.08 - hs * 0.2
        for k in range(6):
            yy = y0 + k * h * 0.055
            if yy > h * 0.44: break
            for (a, b) in ((-0.42, -0.03), (0.03, 0.42)):
                ctx.move_to(w * a, yy); ctx.line_to(w * (b - (0.12 if (k + (a > 0)) % 3 == 2 else 0)), yy); ctx.stroke()
        ctx.restore()
    out.append(P(cols, rgb('#A9A397'), R=2, stack=True, carve=True, **kw))
    return out


def ballot_box(x, yb, s=1.0, label=("FREE", "ELECTIONS"), col=None, screen=False, z=0):
    """Wooden ballot box (feet at yb) with a slot on top, a paper ballot sticking out and a label."""
    kw = dict(screen=screen)
    col = rgb('#B98A5A') if col is None else col
    w, h = 260 * s, 230 * s
    out = [P(rrect(x - w / 2, yb - h, w, h, 18 * s), col, R=34 * s, z=z, gloss=0.2, **kw),
           P(poly([(x - w / 2, yb - h + 10 * s), (x - w / 2 + 40 * s, yb - h - 40 * s), (x + w / 2 + 40 * s, yb - h - 40 * s), (x + w / 2, yb - h + 10 * s)]),
             col * 1.08, R=20 * s, z=z, **kw),
           P(rrect(x - 50 * s, yb - h - 22 * s, 120 * s, 16 * s, 6 * s), INKC, R=4 * s, stack=True, carve=True, **kw),
           P(rrect(x - 30 * s, yb - h - 90 * s, 80 * s, 80 * s, 6 * s, rot=0.12), WHITE, R=8 * s, z=z + 5, **kw),
           P(rrect(x - w / 2 + 24 * s, yb - h + 40 * s, w - 48 * s, h - 70 * s, 10 * s), WHITE, R=10 * s, stack=True, k=0.4, **kw)]
    n = len(label)
    fs = min(52 * s, (w - 70 * s) / max(len(l) for l in label) * 1.6)
    for i, l in enumerate(label):
        out.append(P(text(x, yb - h / 2 + (i - (n - 1) / 2) * fs * 1.1 + 6 * s, fs, l), INKC, R=3 * s, stack=True, k=0.6, **kw))
    return out


def envelope(x, y, s=1.0, rot=0.0, seal=None, screen=False, z=0):
    """Sealed (unopened) envelope centred at (x, y), ~240x160 at s=1, red wax seal."""
    kw = dict(screen=screen)
    seal = RED if seal is None else seal
    w, h = 240 * s, 160 * s
    c, sn = math.cos(rot), math.sin(rot)
    R_ = lambda dx, dy: (x + dx * c - dy * sn, y + dx * sn + dy * c)
    return [P(rrect(x - w / 2, y - h / 2, w, h, 10 * s, rot=rot, cx=x, cy=y), rgb('#F3E6C8'), R=16 * s, z=z, **kw),
            P(line([R_(-w / 2 + 8 * s, -h / 2 + 8 * s), R_(0, 10 * s), R_(w / 2 - 8 * s, -h / 2 + 8 * s)], 7 * s), rgb('#C9B48C'), R=3 * s, stack=True, carve=True, **kw),
            P(circle(*R_(0, 12 * s), 24 * s), seal, R=14 * s, stack=True, gloss=0.5, **kw)]


def padlock(x, y, s=1.0, closed=1.0, col=None, screen=False, z=0):
    """Chunky padlock centred on its body at (x, y). closed 0..1 lowers the shackle."""
    kw = dict(screen=screen)
    col = GOLD if col is None else col
    up = (1 - closed) * 50 * s
    def shackle(ctx):
        ctx.set_line_width(26 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x - 55 * s, y - 40 * s - up); ctx.line_to(x - 55 * s, y - 95 * s - up)
        ctx.arc(x, y - 95 * s - up, 55 * s, math.pi, 2 * math.pi); ctx.line_to(x + 55 * s, y - 40 * s - (up if closed < 0.5 else 0))
        ctx.stroke()
    return [P(shackle, rgb('#9AA4AE'), R=12 * s, z=z, gloss=0.7, **kw),
            P(rrect(x - 95 * s, y - 60 * s, 190 * s, 150 * s, 26 * s), col, R=40 * s, z=z + 5, gloss=0.6, **kw),
            P(multi([circle(x, y, 18 * s), poly([(x - 9 * s, y), (x + 9 * s, y), (x + 5 * s, y + 45 * s), (x - 5 * s, y + 45 * s)])]),
              INKC, R=4 * s, stack=True, carve=True, **kw)]


def banner(x, y, w, h, txt, col=None, ink=None, size=None, screen=False, z=0, sway=0.0):
    """Hanging cloth banner (top rod at y) with raised text; sway = small rotation."""
    kw = dict(screen=screen)
    col = rgb('#3E7FC4') if col is None else col
    ink = WHITE if ink is None else ink
    size = h * 0.42 if size is None else size
    def cloth(ctx):
        ctx.save(); ctx.translate(x, y); ctx.rotate(sway)
        ctx.move_to(-w / 2, 0); ctx.line_to(w / 2, 0); ctx.line_to(w / 2, h); ctx.line_to(w / 4, h - h * 0.12)
        ctx.line_to(0, h); ctx.line_to(-w / 4, h - h * 0.12); ctx.line_to(-w / 2, h); ctx.close_path(); ctx.restore(); ctx.fill()
    cx_, cy_ = x - math.sin(sway) * h * 0.45, y + math.cos(sway) * h * 0.45
    return [P(cloth, col, R=22, z=z, gloss=0.15, **kw),
            P(text(cx_, cy_, size, txt, rot=sway), ink, R=5, stack=True, k=0.6, **kw),
            P(line([(x - w / 2 - 30, y), (x + w / 2 + 30, y)], 22), WOOD_D, R=10, z=z + 5, gloss=0.3, **kw)]


def reach_hand(x, y, ang, s=1.0, sleeve=None, skin=None, length=600, grab=0.0, screen=False, z=0):
    """A hand reaching in from off-screen: fingertips near (x, y), arm coming from direction ang+pi (radians).
    grab 0..1 curls the fingers (pinch)."""
    kw = dict(screen=screen)
    sleeve = NAVY if sleeve is None else sleeve
    skin = SKIN if skin is None else skin
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    wx, wy = x - dx * 110 * s, y - dy * 110 * s          # wrist
    out = [P(line([(wx - dx * length * s, wy - dy * length * s), (wx - dx * 30 * s, wy - dy * 30 * s)], 96 * s), sleeve, R=40 * s, z=z, **kw),
           P(line([(wx - dx * 42 * s, wy - dy * 42 * s), (wx - dx * 20 * s, wy - dy * 20 * s)], 104 * s), WHITE, R=20 * s, z=z + 2, **kw),
           P(ellipse(wx + dx * 40 * s, wy + dy * 40 * s, 70 * s, 54 * s, ang), skin, R=36 * s, z=z + 4, **kw)]
    fing = []
    for k, off in enumerate((-30, -10, 10, 30)):
        L = (62 - abs(off) * 0.5) * s * (1 - 0.45 * grab)
        bx, by = wx + dx * 85 * s + px * off * s, wy + dy * 85 * s + py * off * s
        fing.append(line([(bx, by), (bx + dx * L, by + dy * L)], 22 * s))
    tx, ty = wx + dx * 40 * s - px * 50 * s, wy + dy * 40 * s - py * 50 * s
    fing.append(line([(tx, ty), (tx + (dx - px * 0.6) * 50 * s * (1 - 0.3 * grab), ty + (dy - py * 0.6) * 50 * s * (1 - 0.3 * grab))], 24 * s))
    out.append(P(multi(fing), skin, R=11 * s, z=z + 6, **kw))
    return out


def door(x, yb, w, h, col=None, frame=None, opened=0.0, screen=False, z=0):
    """Door in a frame, feet at yb, left edge x. opened 0..1 swings the leaf (narrows it towards the hinge)."""
    kw = dict(screen=screen)
    col = rgb('#8A5A34') if col is None else col
    frame = col * 0.7 if frame is None else frame
    leaf_w = w * (1 - 0.82 * opened)
    out = [P(rrect(x - 22, yb - h - 22, w + 44, h + 22, 10), frame, R=16, z=z, **kw),
           P(rrect(x, yb - h, w, h, 6), rgb('#2A2420'), R=6, stack=True, carve=True, **kw),
           P(rrect(x, yb - h, leaf_w, h, 8), col, R=22, z=z + 4, gloss=0.2, **kw)]
    if leaf_w > w * 0.4:
        out.append(P(multi([rrect(x + leaf_w * 0.14, yb - h * 0.9, leaf_w * 0.72, h * 0.34, 8),
                            rrect(x + leaf_w * 0.14, yb - h * 0.48, leaf_w * 0.72, h * 0.38, 8)]), col * 0.85, R=4, stack=True, carve=True, **kw))
        out.append(P(circle(x + leaf_w * 0.85, yb - h * 0.47, 14), GOLD, R=10, z=z + 10, gloss=0.7, **kw))
    return out


def medal(x, y, r, txt="1ST", col=None, ribbon=None, screen=False, z=0):
    """Gold medal with ribbon tails and raised text, disc centred at (x, y)."""
    kw = dict(screen=screen)
    col = GOLD if col is None else col
    ribbon = (BLUE, RED) if ribbon is None else ribbon
    return [P(poly([(x - r * 0.85, y - r * 2.0), (x - r * 0.35, y - r * 2.0), (x + r * 0.2, y - r * 0.6), (x - r * 0.3, y - r * 0.5)]), ribbon[0], R=r * 0.15, z=z, **kw),
            P(poly([(x + r * 0.85, y - r * 2.0), (x + r * 0.35, y - r * 2.0), (x - r * 0.2, y - r * 0.6), (x + r * 0.3, y - r * 0.5)]), ribbon[1], R=r * 0.15, z=z, **kw),
            P(circle(x, y, r), col, R=r * 0.45, z=z + 4, gloss=0.6, **kw),
            P(circle(x, y, r * 0.74), col * 0.88, R=r * 0.1, stack=True, carve=True, **kw),
            P(text(x, y + r * 0.02, r * 0.62, txt), col * 0.45, R=r * 0.07, stack=True, k=0.6, gloss=0.5, **kw)]


MARBLE = rgb('#EEE8DC'); MARBLE_D = rgb('#C9C0B0'); PHONES = rgb('#2F7F7A')


def marble_bust(x, yb, s=1.0, nod=0.0, screen=False, z=0):
    """The History Did It First mascot: generic marble bust with sunglasses + headphones (base at yb, ~600*s tall)."""
    kw = dict(screen=screen)
    cx, cy = x + nod * 8 * s, yb - 430 * s
    out = [P(ellipse(x, yb - 40 * s, 230 * s, 70 * s), MARBLE_D, R=60 * s, z=z, **kw),
           P(rrect(x - 50 * s, cy + 120 * s, 100 * s, 140 * s, 30 * s), MARBLE, R=40 * s, z=z, **kw),
           P(ellipse(x, yb - 100 * s, 210 * s, 90 * s), MARBLE, R=70 * s, z=z, gloss=0.25, **kw),
           P(ellipse(cx, cy, 125 * s, 150 * s), MARBLE, R=100 * s, z=z, gloss=0.3, **kw)]
    out.append(P(multi([circle(cx + math.cos(a) * 118 * s, cy - 40 * s + math.sin(a) * 108 * s, 36 * s)
                        for a in [math.radians(d) for d in range(190, 355, 22)]]), MARBLE_D * 0.5 + MARBLE * 0.5, R=30 * s, z=z, **kw))
    out.append(P(ellipse(cx, cy + 40 * s, 18 * s, 32 * s), MARBLE, R=20 * s, stack=True, k=0.6, **kw))
    out.append(P(line([(cx - 32 * s, cy + 100 * s), (cx + 6 * s, cy + 108 * s), (cx + 38 * s, cy + 94 * s)], 9 * s), MARBLE_D * 0.7, R=3 * s, stack=True, carve=True, **kw))
    out.append(P(multi([rrect(cx - 112 * s, cy - 30 * s, 102 * s, 64 * s, 22 * s), rrect(cx + 10 * s, cy - 30 * s, 102 * s, 64 * s, 22 * s),
                        line([(cx - 14 * s, cy - 12 * s), (cx + 14 * s, cy - 12 * s)], 12 * s)]), INKC, R=20 * s, gloss=0.95, stack=True, k=0.8, **kw))
    band = [(cx + math.cos(a) * 152 * s, cy - 20 * s + math.sin(a) * 168 * s) for a in [math.radians(180 + i * 4.5) for i in range(41)]]
    out.append(P(line(band, 30 * s), PHONES, R=14 * s, gloss=0.4, z=z + 10, **kw))
    out.append(P(multi([rrect(cx - 182 * s, cy - 60 * s, 66 * s, 124 * s, 28 * s), rrect(cx + 116 * s, cy - 60 * s, 66 * s, 124 * s, 28 * s)]),
                 PHONES, R=30 * s, gloss=0.4, z=z + 12, **kw))
    return out


def wall_clock(x, y, r, t=0.0, tick=True, screen=False, z=0):
    """Round wall clock; the minute hand ticks once per second when tick=True."""
    kw = dict(screen=screen)
    a = (math.floor(t) if tick else t) * 2 * math.pi / 12 - math.pi / 2
    return [P(circle(x, y, r), WOOD_D, R=r * 0.3, z=z, **kw), P(circle(x, y, r * 0.82), WHITE, R=r * 0.2, z=z + 2, **kw),
            P(multi([circle(x + math.cos(k * math.pi / 6) * r * 0.66, y + math.sin(k * math.pi / 6) * r * 0.66, r * 0.05) for k in range(12)]), INKC, R=3, stack=True, k=0.5, **kw),
            P(multi([line([(x, y), (x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62)], r * 0.08),
                     line([(x, y), (x + r * 0.35 * math.cos(-2.2), y + r * 0.35 * math.sin(-2.2))], r * 0.1)]), INKC, R=4, stack=True, k=0.7, **kw)]


def microphone(x, y, ang, s=1.0, col=None, screen=False, z=0):
    """Hand-held interview microphone poking in: head at (x, y), handle pointing back along ang+pi."""
    kw = dict(screen=screen)
    col = rgb('#3A3F48') if col is None else col
    dx, dy = math.cos(ang), math.sin(ang)
    return [P(line([(x - dx * 700 * s, y - dy * 700 * s), (x - dx * 60 * s, y - dy * 60 * s)], 46 * s), col, R=20 * s, z=z, gloss=0.5, **kw),
            P(circle(x, y, 58 * s), rgb('#9AA4AE'), R=44 * s, z=z + 4, gloss=0.6, **kw),
            P(multi([line([(x - 40 * s, y + k * 16 * s), (x + 40 * s, y + k * 16 * s)], 4 * s) for k in range(-2, 3)]), rgb('#6E7680'), R=2, stack=True, carve=True, **kw)]


def small_figure(x, yf, s=1.0, body=None, look=(0.0, 0.0), arms=None, mouth='smile', skin=None, screen=False, z=0):
    """Small generic clay person (bean body, round head), feet at yf. look shifts the eyes (-1..1).
    arms: None | 'crossed' | 'hold' (right hand up at shoulder height – returned as hand position for a flag pole).
    mouth: 'smile' | 'flat'. Returns (pieces, hand_xy)."""
    kw = dict(screen=screen)
    body = BLUE if body is None else body
    skin = SKIN if skin is None else skin
    out = [P(multi([ellipse(x - 20 * s, yf - 8 * s, 22 * s, 11 * s), ellipse(x + 20 * s, yf - 8 * s, 22 * s, 11 * s)]), INKC, R=8 * s, z=z, **kw),
           P(ellipse(x, yf - 85 * s, 52 * s, 78 * s), body, R=44 * s, z=z, gloss=0.15, **kw)]
    hand = None
    if arms == 'crossed':
        out.append(P(rrect(x - 56 * s, yf - 120 * s, 112 * s, 36 * s, 18 * s), body * 0.82, R=15 * s, z=z + 8, **kw))
        out.append(P(multi([circle(x - 40 * s, yf - 102 * s, 13 * s), circle(x + 40 * s, yf - 102 * s, 13 * s)]), skin, R=10 * s, z=z + 12, **kw))
    elif arms == 'hold':
        hand = (x + 52 * s, yf - 128 * s)
        out.append(P(line([(x + 34 * s, yf - 120 * s), hand], 24 * s), body * 0.85, R=11 * s, z=z + 8, **kw))
        out.append(P(circle(*hand, 14 * s), skin, R=11 * s, z=z + 14, **kw))
    hx, hy = x, yf - 195 * s
    out.append(P(circle(hx, hy, 46 * s), skin, R=42 * s, z=z, gloss=0.15, **kw))
    out.append(P(multi([circle(hx + dx * s + look[0] * 10 * s, hy - 6 * s + look[1] * 6 * s, 6.5 * s) for dx in (-15, 15)]), INKC, R=5 * s, stack=True, k=0.6, gloss=0.6, **kw))
    def m(ctx):
        ctx.set_line_width(5 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        mx = hx + look[0] * 8 * s
        if mouth == 'flat':
            ctx.move_to(mx - 11 * s, hy + 20 * s); ctx.line_to(mx + 11 * s, hy + 20 * s); ctx.stroke()
        else:
            ctx.arc(mx, hy + 8 * s, 13 * s, 0.25 * math.pi, 0.75 * math.pi); ctx.stroke()
    out.append(P(m, rgb('#6A2E2A'), R=2 * s, stack=True, carve=True, **kw))
    return out, hand


# =====================================================================================
# ---------- space-comms / game-HUD props (made for pixel80s; Voyager clip, reusable) ----------
def _xf(draw, x, y, s=1.0, rot=0.0):
    """Wrap a draw function made in local coords (origin = anchor, unit scale) in translate/rotate/scale."""
    def d(ctx):
        ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); draw(ctx); ctx.restore()
    return d


def space_probe(x, y, s=1.0, rot=0.0, t=0.0, disc=True, screen=False, z=0):
    """Generic 1977-style deep-space probe (NOT a copy of any official diagram, no insignia/text):
    big white dish facing the viewer (concentric rings + feed), a small brown body, three long booms, an optional
    gold disc. (x, y) = dish centre, ~650 px wide incl. booms / dish ~280 px at s=1. rot tilts the whole sprite."""
    kw = dict(screen=screen, z=z)
    X = lambda f: _xf(f, x, y, s, rot)
    bw = 20
    booms = multi([line([(-70, 40), (-330, 175)], bw),                     # long boom down-left
                   line([(60, 50), (300, 150)], bw),                       # instrument boom right
                   line([(10, -90), (95, -330)], bw * 0.8)])               # thin boom up
    rtg = multi([rrect(-262 + k * 54, 112 + k * 28, 50, 42, 8, rot=0.48) for k in range(3)])
    inst = multi([rrect(255, 112, 100, 72, 10), rrect(340, 128, 46, 42, 6)])
    out = [P(X(booms), N_ICE, R=6, **kw), P(X(rtg), N_GREY, R=6, **kw), P(X(inst), N_GREY, R=6, **kw),
           P(X(rrect(272, 128, 52, 38, 4)), N_ICE, R=4, **kw),
           P(X(poly([(-95, 30), (95, 30), (120, 95), (60, 140), (-60, 140), (-120, 95)])), N_BROWN, R=10, **kw)]
    if disc:
        out += [P(X(circle(-62, 102, 34)), N_YELLOW, R=8, **kw), P(X(circle(-62, 102, 14)), N_ORANGE, R=4, **kw)]
    out += [P(X(ellipse(0, 0, 142, 134)), N_ICE, R=40, **kw),                 # rim
            P(X(ellipse(0, -4, 126, 118)), N_WHITE, R=40, gloss=0.4, **kw),   # dish face
            P(X(ellipse(0, -2, 70, 66)), N_ICE, R=10, **kw),                  # inner ring
            P(X(ellipse(0, -2, 56, 52)), N_WHITE, R=10, **kw),
            P(X(circle(0, -2, 24)), N_GREY, R=8, **kw), P(X(circle(-5, -7, 9)), N_WHITE, R=4, **kw)]
    return out


def radio_rings(x, y, t, ang=math.pi, spread=0.7, n=3, r0=150, r1=520, period=1.2, w=12, col=N_YELLOW, screen=False):
    """Expanding radio-wave arcs leaving (x, y) in direction ang (radians). Always n arcs in flight (also frame 0)."""
    arcs = []
    for k in range(n):
        f = ((t / period) + k / n) % 1.0
        r = r0 + (r1 - r0) * f
        if f > 0.92: continue
        def d(ctx, r=r):
            ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.new_sub_path(); ctx.arc(x, y, r, ang - spread / 2, ang + spread / 2); ctx.stroke()
        arcs.append(d)
    return [P(multi(arcs), col, R=4, screen=screen)] if arcs else []


def signal_bars(x, y, level, n=4, s=1.0, on=N_RED, off=N_PURPLE, screen=True):
    """Phone/game style network-strength icon: n bars, bottom-left at (x, y), `level` bars lit. ~110x90 at s=1."""
    lit, dim = [], []
    for k in range(n):
        h = 90 * s * (k + 1) / n
        (lit if k < level else dim).append(rrect(x + k * 28 * s, y - h, 20 * s, h, 2))
    out = [P(multi(dim), off, R=3, screen=screen)] if dim else []
    if lit: out.append(P(multi(lit), on, R=3, screen=screen))
    return out


def hud_panel(x, y, w, h, fill=N_INK, border=N_VIOLET, bw=8, screen=True, z=0):
    """Retro game HUD box (top-left x, y). Generic – not copied from any real game."""
    return [P(rrect(x - bw, y - bw, w + 2 * bw, h + 2 * bw, 10), border, R=6, screen=screen, z=z),
            P(rrect(x, y, w, h, 6), fill, R=6, screen=screen, z=z)]


def loading_bar(x, y, w, h, p, col=N_GREEN, frame=N_WHITE, back=N_INK, segs=10, screen=False):
    """Segmented progress bar, top-left (x, y); p 0..1 fills segments (the last one partially)."""
    out = [P(rrect(x - 8, y - 8, w + 16, h + 16, 4), frame, R=4, screen=screen),
           P(rrect(x, y, w, h, 2), back, R=4, screen=screen)]
    gap = 6; sw = (w - gap * (segs + 1)) / segs; fill = []
    for k in range(segs):
        f = max(0.0, min(1.0, p * segs - k))
        if f > 0.05: fill.append(rrect(x + gap + k * (sw + gap), y + gap, sw * f, h - 2 * gap, 0))
    if fill: out.append(P(multi(fill), col, R=3, screen=screen))
    return out


def spinner(x, y, r, t, n=8, col=N_WHITE, dim=N_GREY, size=None, screen=False):
    """Loading spinner: n square dots on a circle, a bright 'head' runs round."""
    size = size or r * 0.38; head = int(t * 10) % n; a_, b_ = [], []
    for k in range(n):
        a = k * 2 * math.pi / n - math.pi / 2
        d = rrect(x + math.cos(a) * r - size / 2, y + math.sin(a) * r - size / 2, size, size, 0)
        ((a_ if (head - k) % n < 3 else b_)).append(d)
    return [P(multi(b_), dim, R=3, screen=screen), P(multi(a_), col, R=3, screen=screen)]


def data_packet(x, y, s=1.0, rot=0.0, col=N_YELLOW, flap=N_ORANGE, waves=True, t=0.0, screen=False, z=0):
    """A 'message' sprite: envelope with a V flap + two radio arcs in front (direction of travel = +x of rot).
    ~150x100 at s=1, centred at (x, y)."""
    kw = dict(screen=screen, z=z)
    X = lambda f: _xf(f, x, y, s, rot)
    out = [P(X(rrect(-75, -50, 150, 100, 10)), col, R=10, **kw),
           P(X(line([(-62, -38), (0, 8), (62, -38)], 12)), flap, R=4, **kw)]
    if waves:
        def wv(ctx):
            ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for k, r in enumerate((95, 130)):
                ph = 0.12 * math.sin(t * 12 + k)
                ctx.new_sub_path(); ctx.arc(0, 0, r + 10 * ph, -0.55, 0.55); ctx.stroke()
        out.append(P(X(wv), col, R=4, **kw))
    return out


def rocket(x, yb, s=1.0, t=0.0, flame=0.0, body=N_WHITE, trim=N_RED, screen=False, z=0):
    """Generic cartoon launch rocket standing on (x, yb) = bottom of the body, ~420 px tall at s=1 (no logos).
    flame 0..1 grows the exhaust (flickers with t)."""
    kw = dict(screen=screen, z=z)
    X = lambda f: _xf(f, x, yb, s, 0.0)
    out = []
    if flame > 0.02:
        fl = flame * (1 + 0.12 * math.sin(t * 40))
        for col, wf, lf in ((N_RED, 1.0, 1.0), (N_ORANGE, 0.75, 0.78), (N_YELLOW, 0.5, 0.55), (N_WHITE, 0.28, 0.3)):
            L = 260 * fl * lf
            out.append(P(X(poly([(-52 * wf, 0), (52 * wf, 0), (14 * wf, L), (0, L * 1.12), (-14 * wf, L)])), col, R=8, **kw))
    out += [P(X(multi([poly([(-60, -120), (-115, 0), (-60, 0)]), poly([(60, -120), (115, 0), (60, 0)])])), trim, R=8, **kw),
            P(X(rrect(-62, -330, 124, 335, 18)), body, R=30, gloss=0.4, **kw),
            P(X(poly([(-62, -320), (0, -430), (62, -320)])), trim, R=10, **kw),
            P(X(rrect(-62, -150, 124, 22, 0)), N_GREY, R=4, **kw),
            P(X(circle(0, -245, 30)), N_CYAN, R=8, **kw), P(X(circle(-8, -253, 10)), N_WHITE, R=3, **kw),
            P(X(rrect(-40, -4, 80, 22, 4)), N_GREY, R=4, **kw)]
    return out


def checkered_flag(x, yb, s=1.0, t=0.0, cols=(N_WHITE, N_INK), pole=N_GREY, screen=False, z=0):
    """Racing / checkpoint flag on a pole standing at (x, yb); ~240 px tall at s=1, waving with t."""
    kw = dict(screen=screen, z=z)
    ph = t * 6
    W_, H_, nx, ny = 150 * s, 96 * s, 5, 3
    top = yb - 240 * s
    sq = ([], [])
    for i in range(nx):
        for j in range(ny):
            u0, u1 = i / nx, (i + 1) / nx
            def yo(u): return math.sin(ph + u * 4) * 10 * s * u
            x0, x1 = x + u0 * W_, x + u1 * W_
            y0 = top + j * H_ / ny; y1 = y0 + H_ / ny
            sq[(i + j) % 2].append(poly([(x0, y0 + yo(u0)), (x1, y0 + yo(u1)), (x1, y1 + yo(u1)), (x0, y1 + yo(u0))]))
    return [P(rrect(x - 7 * s, top - 6 * s, 14 * s, 246 * s, 4), pole, R=4, **kw),
            P(multi(sq[0]), cols[0], R=4, **kw), P(multi(sq[1]), cols[1], R=4, **kw)]


def ground_dish(x, yb, s=1.0, ang=-0.7, col=N_WHITE, base=N_GREY, screen=False, z=0):
    """Radio-telescope / ground-station dish on a pedestal at (x, yb), bowl pointing along `ang`. ~260 px tall."""
    kw = dict(screen=screen, z=z)
    hx, hy = x, yb - 130 * s
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    def bowl(ctx):
        ctx.save(); ctx.translate(hx + dx * 20 * s, hy + dy * 20 * s); ctx.rotate(ang)
        ctx.move_to(0, -120 * s); ctx.curve_to(-70 * s, -60 * s, -70 * s, 60 * s, 0, 120 * s); ctx.close_path()
        ctx.restore(); ctx.fill()
    feed = line([(hx + dx * 20 * s + px * 110 * s, hy + dy * 20 * s + py * 110 * s), (hx + dx * 120 * s, hy + dy * 120 * s),
                 (hx + dx * 20 * s - px * 110 * s, hy + dy * 20 * s - py * 110 * s)], 7 * s)
    return [P(poly([(x - 55 * s, yb), (x - 20 * s, hy), (x + 20 * s, hy), (x + 55 * s, yb)]), base, R=8, **kw),
            P(bowl, col, R=20, **kw), P(feed, base, R=3, **kw),
            P(circle(hx + dx * 120 * s, hy + dy * 120 * s, 12 * s), N_RED, R=3, **kw)]


def ringed_planet(x, y, r, tilt=-0.3, col=N_ORANGE, band=N_BROWN, ring=N_YELLOW, screen=False, z=0):
    """Generic ringed gas giant: back half of the ring, the ball with a band, front half of the ring."""
    kw = dict(screen=screen, z=z)
    def ring_half(front):
        def d(ctx):
            ctx.save(); ctx.translate(x, y); ctx.rotate(tilt); ctx.scale(1, 0.28)
            ctx.set_line_width(r * 0.32 / 0.6)
            if front: ctx.arc(0, 0, r * 1.75, 0, math.pi)
            else: ctx.arc(0, 0, r * 1.75, math.pi, 2 * math.pi)
            ctx.restore(); ctx.stroke()
        return d
    def bandf(ctx):
        ctx.save(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip()
        ctx.translate(x, y); ctx.rotate(tilt); ctx.rectangle(-r, -r * 0.18, 2 * r, r * 0.3); ctx.fill(); ctx.restore()
    return [P(ring_half(False), ring, R=4, **kw), P(circle(x, y, r), col, R=r * 0.5, **kw), P(bandf, band, R=4, **kw),
            P(ring_half(True), ring, R=4, **kw)]


def day_clock(x, y, r, phase, day=N_CYAN, night=N_NIGHT, rim=N_WHITE, screen=False):
    """Day/night dial: top half day (sun), bottom half night (moon), rotating by `phase` turns (1 = one full day)."""
    kw = dict(screen=screen)
    a = phase * 2 * math.pi
    def half(top):
        def d(ctx):
            ctx.save(); ctx.translate(x, y); ctx.rotate(a)
            ctx.arc(0, 0, r, math.pi if top else 0, 2 * math.pi if top else math.pi); ctx.close_path(); ctx.restore(); ctx.fill()
        return d
    sx, sy = x + math.cos(a - math.pi / 2) * r * 0.55, y + math.sin(a - math.pi / 2) * r * 0.55
    mx, my = x + math.cos(a + math.pi / 2) * r * 0.55, y + math.sin(a + math.pi / 2) * r * 0.55
    return [P(circle(x, y, r + 12), rim, R=6, **kw), P(half(True), day, R=6, **kw), P(half(False), night, R=6, **kw),
            P(circle(sx, sy, r * 0.24), N_YELLOW, R=4, **kw)] + crescent(mx, my, r * 0.22, 0.45, a + 0.8, N_ICE, screen) + \
           [P(multi([line([(x, y - r - 30), (x, y - r + 8)], 12)]), N_RED, R=3, **kw)]


def chat_bubble(x, y, w, h, lines, side='left', col=N_CYAN, ink=N_INK, size=48, font=None, screen=True, p=1.0):
    """Chat-app speech bubble centred at (x, y) with a tail on `side`, text lines centred. p = pop scale."""
    if p <= 0.02: return []
    w, h, size = w * p, h * p, size * p
    sg = -1 if side == 'left' else 1
    tail = poly([(x + sg * (w / 2 - 50 * p), y + h / 2 - 4), (x + sg * (w / 2 + 6 * p), y + h / 2 + 34 * p), (x + sg * (w / 2 - 6 * p), y + h / 2 - 4)])
    out = [P(multi([rrect(x - w / 2, y - h / 2, w, h, 22 * p), tail]), col, R=8, screen=screen)]
    n = len(lines)
    for k, s_ in enumerate(lines):
        out.append(P(text(x, y + (k - (n - 1) / 2) * size * 1.35, size, s_, font=font or PIXFONT), ink, R=3, screen=screen))
    return out


# =====================================================================================
# ---------- pinball / game-panic props (clay; made for the pinball-ban clip, generic) ----------
# No real machine names, cabinet art, console shapes or rating logos: everything here is a generic stand-in.
PB_COL = dict(body=rgb('#9E2B2B'), trim=rgb('#EFE0B8'), field=rgb('#F3E8CC'), art=rgb('#1F2A57'),
              burst=rgb('#F2B632'), burst2=rgb('#E8743B'), chrome=rgb('#C9CED6'), leg=rgb('#8E949E'),
              bump=(rgb('#D8323F'), rgb('#F2B632'), rgb('#2F57B5')), lamp=(rgb('#FF5A4A'), rgb('#FFD23F'), rgb('#59C3F0')))
STEEL = rgb('#D5DAE2')


def pinball_xy(x, yb, s, u, v):
    """Playfield coordinates -> world. u 0..1 across (0.89..1 = shooter lane on the right), v 0 (far/top) .. 1 (near)."""
    y = yb - (895 - 455 * v) * s
    hw = (218 + 44 * v) * s
    return (x + (u - 0.5) * 2 * hw, y)


PB_LANES = (0.285, 0.445, 0.605)       # the three top rollover lanes (MIDDLE = 0.445, centre of the play area)


def steel_ball(x, y, r, screen=False, z=0):
    """Shiny steel pinball."""
    kw = dict(screen=screen)
    return [P(circle(x, y, r), STEEL, R=r * 0.9, z=z + 6, gloss=0.95, **kw),
            P(circle(x - r * 0.35, y - r * 0.38, r * 0.28), WHITE, R=r * 0.2, stack=True, gloss=1.0, **kw)]


def pinball_machine(x, yb, s=1.0, t=0.0, title="PINBALL", flippers=0.0, flip=(0.0, 0.0), pins=True, plunger=0.0,
                    balls=(), lane_glow=0.0, lane=1, lights=1.0, crack=None, glass=True, col=None, head=True,
                    legs=True, slings=None, screen=False, z=0):
    """Generic 1940s-style clay pinball machine seen from the front and above, front legs standing at (x, yb).
    ~1290*s tall (backglass top), ~570*s wide. Map playfield points with pinball_xy(x, yb, s, u, v).
    flippers 0..1 pops the two flippers in; flip=(left, right) 0 rest .. 1 up. pins: 1940s pin field.
    plunger 0..1 pulls the knob back; balls = [(u, v), ...]; lane_glow 0..1 lights top lane `lane` (0, 1=MIDDLE, 2).
    lights 0..1 = bulb brightness (0 = dead after a smash); crack = (u, v, amount) cracks the glass.
    col: dict overriding PB_COL keys. title: backglass word (keep it generic)."""
    C = dict(PB_COL); C.update(col or {})
    kw = dict(screen=screen)
    M = lambda u, v: pinball_xy(x, yb, s, u, v)
    out = []
    blink = lambda k: 0.55 + 0.45 * (math.sin(t * 7 + k * 1.7) > 0)
    # legs
    if legs:
        out.append(P(multi([line([(x + sg * 190 * s, yb - 440 * s), (x + sg * 196 * s, yb - 115 * s)], 26 * s) for sg in (-1, 1)]),
                     C['leg'] * 0.75, R=10 * s, z=z, **kw))
        out.append(P(multi([line([(x + sg * 238 * s, yb - 330 * s), (x + sg * 248 * s, yb - 14 * s)], 36 * s) for sg in (-1, 1)]),
                     C['leg'], R=14 * s, z=z, gloss=0.6, **kw))
        out.append(P(multi([ellipse(x + sg * 250 * s, yb - 6 * s, 30 * s, 12 * s) for sg in (-1, 1)]), C['leg'] * 0.6, R=8 * s, z=z, **kw))
    # cabinet body + front apron
    out.append(P(poly([(x - 288 * s, yb - 300 * s), (x + 288 * s, yb - 300 * s), (x + 288 * s, yb - 432 * s), (x + 240 * s, yb - 918 * s),
                       (x - 240 * s, yb - 918 * s), (x - 288 * s, yb - 432 * s)]), C['body'], R=34 * s, z=z, gloss=0.3, **kw))
    out.append(P(rrect(x - 288 * s, yb - 432 * s, 576 * s, 132 * s, 14 * s), C['body'] * 0.82, R=20 * s, z=z + 4, gloss=0.25, **kw))
    out.append(P(multi([line([(x - 270 * s, yb - 330 * s), (x - 120 * s, yb - 330 * s)], 10 * s), line([(x + 120 * s, yb - 330 * s), (x + 270 * s, yb - 330 * s)], 10 * s)]),
                 C['trim'], R=4 * s, stack=True, k=0.5, **kw))
    out.append(P(line([(x - 284 * s, yb - 436 * s), (x + 284 * s, yb - 436 * s)], 20 * s), C['chrome'], R=9 * s, z=z + 10, gloss=0.8, **kw))
    # coin door
    out.append(P(rrect(x - 72 * s, yb - 418 * s, 144 * s, 108 * s, 12 * s), C['chrome'] * 0.8, R=14 * s, z=z + 8, gloss=0.6, **kw))
    out.append(P(multi([rrect(x - 48 * s, yb - 400 * s, 30 * s, 44 * s, 8 * s), rrect(x + 18 * s, yb - 400 * s, 30 * s, 44 * s, 8 * s)]),
                 C['lamp'][0] * (0.6 + 0.4 * lights), R=6 * s, stack=True, gloss=0.6, **kw))
    out.append(P(multi([rrect(x - 37 * s, yb - 394 * s, 8 * s, 32 * s, 3 * s), rrect(x + 29 * s, yb - 394 * s, 8 * s, 32 * s, 3 * s)]),
                 INKC, R=3 * s, stack=True, carve=True, **kw))
    # plunger (knob pulled toward the viewer = down on screen)
    px, py = x + 222 * s, yb - 374 * s
    L = (34 + 62 * plunger) * s
    out.append(P(circle(px, py, 22 * s), C['chrome'], R=12 * s, z=z + 12, gloss=0.8, **kw))
    if plunger > 0.05:
        n = 6
        coil = [(px + (14 if i % 2 else -14) * s, py + 10 * s + (L - 18 * s) * i / n) for i in range(n + 1)]
        out.append(P(line(coil, 6 * s), C['chrome'] * 0.8, R=3 * s, z=z + 14, gloss=0.7, **kw))
    out.append(P(line([(px, py), (px, py + L)], 12 * s), C['chrome'], R=6 * s, z=z + 14, gloss=0.8, **kw))
    out.append(P(ellipse(px, py + L + 8 * s, 30 * s, 22 * s), C['trim'], R=14 * s, z=z + 18, gloss=0.5, **kw))
    out.append(P(ellipse(px, py + L + 8 * s, 14 * s, 9 * s), C['bump'][0], R=6 * s, stack=True, k=0.6, **kw))
    # playfield
    out.append(P(poly([M(0, 1.0), M(1, 1.0), M(1, 0), M(0, 0)]), C['field'], R=10 * s, z=z + 6, k=0.4, **kw))
    out.append(P(multi([line([M(0.89, 0.28), M(0.89, 1.0)], 9 * s),
                        line([M(0.975, 0.32), M(0.965, 0.12), M(0.86, 0.03), M(0.5, 0.012), M(0.14, 0.03), M(0.035, 0.12), M(0.03, 0.32)], 10 * s)]),
                 C['chrome'], R=4 * s, stack=True, k=0.8, gloss=0.7, **kw))
    # top lanes
    posts = [line([M(u, 0.085), M(u, 0.205)], 11 * s) for u in (0.205, 0.365, 0.525, 0.685)]
    out.append(P(multi(posts), C['chrome'], R=5 * s, stack=True, k=1.0, gloss=0.7, **kw))
    if lane_glow > 0.02:
        lu = PB_LANES[lane]
        out.append(P(poly([M(lu - 0.07, 0.06), M(lu + 0.07, 0.06), M(lu + 0.075, 0.24), M(lu - 0.075, 0.24)]),
                     C['burst'] * (0.7 + 0.3 * lane_glow), R=6 * s, stack=True, k=0.3, gloss=0.6, **kw))
    for i, lu in enumerate(PB_LANES):
        g = lane_glow if i == lane else 0.0
        cx_, cy_ = M(lu, 0.16)
        lc = C['lamp'][i % 3] * (0.55 + 0.45 * lights * blink(i)) if g < 0.02 else WHITE
        out.append(P(ellipse(cx_, cy_, (14 + 10 * g) * s, (10 + 6 * g) * s), lc, R=6 * s, stack=True, gloss=0.8, **kw))
    # pins (flipperless era)
    if pins:
        pp = []
        for row in range(6):
            v = 0.29 + row * 0.1
            for k in range(7):
                u = 0.08 + k * 0.12 + (0.06 if row % 2 else 0)
                if u > 0.84: continue
                if any((u - bu) ** 2 * 4 + (v - bv) ** 2 * 9 < 0.06 for bu, bv in ((0.28, 0.36), (0.61, 0.36), (0.445, 0.53))): continue
                X_, Y_ = M(u, v)
                pp.append(circle(X_, Y_, (6 + 2 * v) * s))
        out.append(P(multi(pp), C['chrome'], R=4 * s, stack=True, k=1.2, gloss=0.8, **kw))
    # lamp inserts (arrow pointing up the middle)
    ins = []
    for k, (u, v) in enumerate(((0.445, 0.66), (0.405, 0.71), (0.485, 0.71), (0.445, 0.76))):
        X_, Y_ = M(u, v)
        ins.append((k, ellipse(X_, Y_, 15 * s, 10 * s)))
    for k, d in ins:
        out.append(P(d, C['lamp'][k % 3] * (0.45 + 0.55 * lights * blink(k + 3)), R=5 * s, stack=True, k=0.5, gloss=0.7, **kw))
    # pop bumpers
    for i, (u, v) in enumerate(((0.28, 0.36), (0.61, 0.36), (0.445, 0.53))):
        bx, by = M(u, v); r = (34 + 8 * v) * s
        lit = 0.6 + 0.4 * lights * blink(i + 7)
        out.append(P(ellipse(bx, by + r * 0.25, r * 1.12, r * 0.78), WHITE * 0.9, R=r * 0.4, z=z + 14, **kw))
        out.append(P(ellipse(bx, by - r * 0.05, r, r * 0.7), C['bump'][i] * lit, R=r * 0.6, z=z + 22, gloss=0.6, **kw))
        out.append(P(ellipse(bx, by - r * 0.12, r * 0.45, r * 0.3), WHITE, R=r * 0.3, stack=True, k=0.5, gloss=0.8, **kw))
    # slingshots + flippers (from 1947)
    sl = flippers if slings is None else slings
    if sl > 0.02:
        out.append(P(multi([poly([M(0.08, 0.70), M(0.08, 0.83), M(0.08 + 0.12 * sl, 0.86)]), poly([M(0.81, 0.70), M(0.81, 0.83), M(0.81 - 0.12 * sl, 0.86)])]),
                     C['bump'][0], R=8 * s, z=z + 12, gloss=0.4, **kw))
    if flippers > 0.02:
        for side, (u0, fl) in enumerate(((0.30, flip[0]), (0.59, flip[1]))):
            pxf, pyf = M(u0, 0.885)
            sg = 1 if side == 0 else -1
            a = (0.5 - 1.0 * fl)
            dx, dy = math.cos(a) * sg, math.sin(a)
            Lf = 84 * s * flippers
            tip = (pxf + dx * Lf, pyf + dy * Lf)
            out.append(P(line([(pxf, pyf), tip], 30 * s * flippers), C['bump'][0], R=12 * s, z=z + 16, gloss=0.4, **kw))
            out.append(P(multi([line([(pxf, pyf), tip], 18 * s * flippers), circle(pxf, pyf, 14 * s * flippers)]), WHITE, R=8 * s, z=z + 20, gloss=0.5, **kw))
    # apron + drain
    out.append(P(poly([M(0, 0.93), M(0.89, 0.93), M(0.89, 1.0), M(0, 1.0)]), C['trim'] * 0.92, R=8 * s, stack=True, k=0.6, **kw))
    dx_, dy_ = M(0.445, 0.955)
    out.append(P(ellipse(dx_, dy_, 44 * s, 13 * s), INKC, R=5 * s, stack=True, carve=True, **kw))
    # balls
    for b in balls:
        bx, by = M(b[0], b[1])
        out += steel_ball(bx, by - 6 * s, (15 + 3 * b[1]) * s * (b[2] if len(b) > 2 else 1.0), screen=screen, z=z + 20)
    # glass: reflections + crack
    if glass:
        out.append(P(multi([line([M(0.04, 0.42), M(0.2, 0.1)], 10 * s), line([M(0.1, 0.44), M(0.24, 0.17)], 5 * s)]),
                     rgb('#FBFDFF'), R=2 * s, stack=True, k=0.05, gloss=0.9, clay=False, **kw))
    if crack is not None and crack[2] > 0.02:
        cu, cv, ca = crack
        cx_, cy_ = M(cu, cv)
        rr = random.Random(4)
        lines_ = []
        for k in range(9):
            a = k * 2 * math.pi / 9 + rr.uniform(-0.2, 0.2)
            L1 = rr.uniform(90, 200) * s * ca
            mid = (cx_ + math.cos(a) * L1 * 0.5 + rr.uniform(-12, 12) * s, cy_ + math.sin(a) * L1 * 0.5 * 0.7)
            lines_.append(line([(cx_, cy_), mid, (cx_ + math.cos(a) * L1, cy_ + math.sin(a) * L1 * 0.7)], 5 * s))
        lines_.append(line([(cx_ + math.cos(a) * 50 * s * ca, cy_ + math.sin(a) * 35 * s * ca) for a in [i * 0.7 for i in range(10)]], 5 * s))
        out.append(P(multi(lines_), WHITE, R=2 * s, z=z + 44, gloss=0.9, clay=False, **kw))
    # backglass head
    if head:
        out.append(P(ellipse(x, yb - 1262 * s, 250 * s, 58 * s), C['body'], R=30 * s, z=z, gloss=0.3, **kw))
        out.append(P(rrect(x - 250 * s, yb - 1270 * s, 500 * s, 375 * s, 22 * s), C['body'], R=30 * s, z=z + 2, gloss=0.3, **kw))
        out.append(P(rrect(x - 218 * s, yb - 1242 * s, 436 * s, 318 * s, 14 * s), C['art'], R=12 * s, stack=True, k=0.4, gloss=0.5, **kw))
        bx, by = x, yb - 1062 * s
        rays = []
        for k in range(16):
            a = k * math.pi / 8 + t * 0.15
            r1 = (150 if k % 2 == 0 else 105) * s
            rays.append(poly([(bx + math.cos(a - 0.11) * 30 * s, by + math.sin(a - 0.11) * 30 * s), (bx + math.cos(a) * r1, by + math.sin(a) * r1 * 0.78),
                              (bx + math.cos(a + 0.11) * 30 * s, by + math.sin(a + 0.11) * 30 * s)]))
        def clip_art(ctx, rays=rays):
            ctx.save(); ctx.rectangle(x - 214 * s, yb - 1238 * s, 428 * s, 310 * s); ctx.clip()
            for f in rays: f(ctx)
            ctx.restore()
        out.append(P(clip_art, C['burst2'] * (0.6 + 0.4 * lights), R=5 * s, stack=True, k=0.4, **kw))
        out.append(P(circle(bx, by, 62 * s), C['burst'] * (0.6 + 0.4 * lights), R=26 * s, stack=True, k=0.6, gloss=0.6, **kw))
        out.append(P(star4(bx, by, 48 * s), WHITE, R=8 * s, stack=True, k=0.5, gloss=0.6, **kw))
        if title:
            fs = min(78 * s, 400 * s / max(1, len(title)) * 1.5)
            out.append(P(text(x + 4 * s, yb - 1170 * s + 5 * s, fs, title), C['burst2'] * 0.6, R=4 * s, stack=True, k=0.5, **kw))
            out.append(P(text(x, yb - 1170 * s, fs, title), C['burst'] * (0.7 + 0.3 * lights), R=6 * s, stack=True, k=0.8, gloss=0.5, **kw))
        # score window
        out.append(P(rrect(x - 90 * s, yb - 975 * s, 180 * s, 38 * s, 8 * s), INKC, R=5 * s, stack=True, carve=True, **kw))
        out.append(P(multi([circle(x - 60 * s + k * 40 * s, yb - 956 * s, 9 * s) for k in range(4)]), C['burst'] * (0.4 + 0.6 * lights), R=4 * s, stack=True, gloss=0.6, **kw))
        # chasing bulbs round the frame
        bulbs = ([(x - 236 * s + k * 472 * s / 9, yb - 1256 * s) for k in range(10)] +
                 [(x - 236 * s, yb - 1210 * s + k * 280 * s / 4) for k in range(5)] + [(x + 236 * s, yb - 1210 * s + k * 280 * s / 4) for k in range(5)])
        on = [circle(bx_, by_, 10 * s) for i, (bx_, by_) in enumerate(bulbs) if lights > 0.3 and (i + int(t * 8)) % 3 == 0]
        off = [circle(bx_, by_, 10 * s) for i, (bx_, by_) in enumerate(bulbs) if not (lights > 0.3 and (i + int(t * 8)) % 3 == 0)]
        out.append(P(multi(off), C['trim'] * 0.7, R=6 * s, stack=True, gloss=0.6, **kw))
        if on:
            out.append(P(multi(on), rgb('#FFF3B0'), R=6 * s, stack=True, gloss=0.9, **kw))
    return out


def pinball_icon(x, yb, s=1.0, col=None, rot=0.0, screen=False, z=0):
    """Cheap small pinball machine silhouette (5 pieces) for piles, trucks and hand trucks. ~1290*s tall like the big one."""
    C = dict(PB_COL); C.update(col or {})
    kw = dict(screen=screen)
    c, sn = math.cos(rot), math.sin(rot)
    R_ = lambda dx, dy: (x + dx * s * c - dy * s * sn, yb + dx * s * sn + dy * s * c)
    pg = lambda pts: poly([R_(*p) for p in pts])
    return [P(multi([line([R_(-240, -330), R_(-248, -10)], 36 * s), line([R_(240, -330), R_(248, -10)], 36 * s)]), C['leg'], R=10 * s, z=z, **kw),
            P(pg([(-288, -300), (288, -300), (288, -432), (240, -918), (-240, -918), (-288, -432)]), C['body'], R=26 * s, z=z, gloss=0.3, **kw),
            P(pg([(-260, -440), (260, -440), (218, -895), (-218, -895)]), C['field'], R=10 * s, stack=True, k=0.4, **kw),
            P(pg([(-250, -1270), (250, -1270), (250, -895), (-250, -895)]), C['body'], R=26 * s, z=z + 2, **kw),
            P(pg([(-200, -1220), (200, -1220), (200, -945), (-200, -945)]), C['art'], R=8 * s, stack=True, k=0.4, **kw),
            P(multi([circle(*R_(0, -1080), 80 * s), circle(*R_(-110, -560), 40 * s), circle(*R_(110, -560), 40 * s), circle(*R_(0, -700), 40 * s)]),
              C['burst'], R=10 * s, stack=True, k=0.5, gloss=0.5, **kw)]


def sledgehammer(x, y, ang, s=1.0, L=430, head=None, handle=None, screen=False, z=0):
    """Sledgehammer: handle starts at (x, y) (below the lower hand) and points along `ang` (radians) for L*s;
    the iron head sits across the end. Use sledgehammer_head() for the strike point."""
    kw = dict(screen=screen)
    head = rgb('#59606B') if head is None else head
    handle = rgb('#B98652') if handle is None else handle
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    hx, hy = x + dx * L * s, y + dy * L * s
    hw, hl = 46 * s, 96 * s
    pts = [(hx + px * hl - dx * hw, hy + py * hl - dy * hw), (hx + px * hl + dx * hw, hy + py * hl + dy * hw),
           (hx - px * hl + dx * hw, hy - py * hl + dy * hw), (hx - px * hl - dx * hw, hy - py * hl - dy * hw)]
    return [P(line([(x, y), (hx, hy)], 26 * s), handle, R=12 * s, z=z, gloss=0.35, **kw),
            P(poly(pts), head, R=30 * s, z=z + 10, gloss=0.75, **kw),
            P(multi([line([(hx + px * hl * 0.95 - dx * hw * 0.8, hy + py * hl * 0.95 - dy * hw * 0.8), (hx + px * hl * 0.95 + dx * hw * 0.8, hy + py * hl * 0.95 + dy * hw * 0.8)], 12 * s),
                     line([(hx - px * hl * 0.95 - dx * hw * 0.8, hy - py * hl * 0.95 - dy * hw * 0.8), (hx - px * hl * 0.95 + dx * hw * 0.8, hy - py * hl * 0.95 + dy * hw * 0.8)], 12 * s)]),
              head * 0.7, R=4 * s, stack=True, k=0.5, **kw)]


def sledgehammer_head(x, y, ang, s=1.0, L=430):
    return (x + math.cos(ang) * L * s, y + math.sin(ang) * L * s)


def standing_figure(x, yf, s=1.0, suit=None, hands=None, hat=None, hair=None, hair_style='short', collar=None,
                    tie=None, skin=None, look=(0.0, 0.0), mouth='smile', bend=1.0, screen=False, z=0):
    """GENERIC standing clay person (same round face as seated_figure – no likeness), feet at yf, ~470*s tall.
    hands = ((lx, ly), (rx, ry)) world targets for the left/right hand (None = arms hang down); elbows bend outward
    by `bend`. hat: None | 'fedora'. hair_style: 'short' | 'shag' (70s). collar: None | 'wide' (70s shirt collar).
    Returns (body, arms): draw a held tool between them so the hands sit on top."""
    kw = dict(screen=screen)
    suit = NAVY if suit is None else suit
    hair = rgb('#5A4636') if hair is None else hair
    skin = SKIN if skin is None else skin
    body, arms = [], []
    body.append(P(multi([line([(x + sg * 26 * s, yf - 160 * s), (x + sg * 28 * s, yf - 18 * s)], 42 * s) for sg in (-1, 1)]), suit * 0.8, R=18 * s, z=z, **kw))
    body.append(P(multi([ellipse(x + sg * 34 * s, yf - 10 * s, 34 * s, 15 * s) for sg in (-1, 1)]), INKC, R=10 * s, z=z, gloss=0.4, **kw))
    body.append(P(ellipse(x, yf - 230 * s, 86 * s, 118 * s), suit, R=60 * s, z=z, gloss=0.15, **kw))
    if collar == 'wide':
        body.append(P(multi([poly([(x - 8 * s, yf - 330 * s), (x - 70 * s, yf - 330 * s), (x - 20 * s, yf - 250 * s)]),
                             poly([(x + 8 * s, yf - 330 * s), (x + 70 * s, yf - 330 * s), (x + 20 * s, yf - 250 * s)])]), WHITE, R=8 * s, stack=True, k=0.5, **kw))
        if tie is not None:
            body.append(P(poly([(x - 14 * s, yf - 318 * s), (x + 14 * s, yf - 318 * s), (x + 26 * s, yf - 210 * s), (x, yf - 190 * s), (x - 26 * s, yf - 210 * s)]),
                          tie, R=8 * s, stack=True, k=0.6, gloss=0.3, **kw))
    else:
        body.append(P(poly([(x - 34 * s, yf - 330 * s), (x + 34 * s, yf - 330 * s), (x, yf - 232 * s)]), WHITE, R=8 * s, stack=True, k=0.5, **kw))
        tie = rgb('#D9A23A') if tie is None else tie
        body.append(P(poly([(x - 10 * s, yf - 322 * s), (x + 10 * s, yf - 322 * s), (x + 15 * s, yf - 252 * s), (x, yf - 232 * s), (x - 15 * s, yf - 252 * s)]),
                      tie, R=6 * s, stack=True, k=0.6, gloss=0.3, **kw))
        body.append(P(multi([line([(x - 34 * s, yf - 330 * s), (x - 52 * s, yf - 210 * s)], 10 * s), line([(x + 34 * s, yf - 330 * s), (x + 52 * s, yf - 210 * s)], 10 * s)]),
                      suit * 0.75, R=4 * s, stack=True, carve=True, **kw))
    hx, hy = x, yf - 398 * s
    if hair_style == 'shag':
        body.append(P(ellipse(hx, hy + 4 * s, 82 * s, 80 * s), hair, R=40 * s, z=z, gloss=0.2, **kw))
    body.append(P(rrect(hx - 26 * s, hy + 34 * s, 52 * s, 50 * s, 16 * s), skin * 0.92, R=16 * s, z=z, **kw))
    if hair_style != 'shag':
        body.append(P(multi([circle(hx - 60 * s, hy + 4 * s, 15 * s), circle(hx + 60 * s, hy + 4 * s, 15 * s)]), skin * 0.95, R=10 * s, z=z, **kw))
    body.append(P(circle(hx, hy, 62 * s), skin, R=58 * s, z=z, gloss=0.18, **kw))
    if hair_style == 'shag':
        def bangs(ctx):
            ctx.arc(hx, hy + 2 * s, 68 * s, math.pi * 1.0, math.pi * 2.0)
            ctx.curve_to(hx + 40 * s, hy - 14 * s, hx - 30 * s, hy - 30 * s, hx - 68 * s, hy + 2 * s)
            ctx.close_path(); ctx.fill()
        body.append(P(bangs, hair, R=20 * s, stack=True, k=0.8, gloss=0.2, **kw))
    elif hat is None:
        def cap(ctx):
            ctx.arc(hx, hy + 2 * s, 66 * s, math.pi * 1.02, math.pi * 1.98)
            ctx.curve_to(hx + 50 * s, hy - 26 * s, hx - 20 * s, hy - 40 * s, hx - 66 * s, hy - 6 * s)
            ctx.close_path(); ctx.fill()
        body.append(P(cap, hair, R=20 * s, stack=True, k=0.8, gloss=0.2, **kw))
    lx, ly = look
    body.append(P(multi([circle(hx + dx * s + lx * 6 * s, hy - 2 * s + ly * 4 * s, 8.5 * s) for dx in (-22, 22)]), INKC, R=7 * s, stack=True, k=0.6, gloss=0.6, **kw))
    body.append(P(ellipse(hx + lx * 5 * s, hy + 14 * s, 11 * s, 13 * s), skin * 0.93, R=10 * s, stack=True, k=0.7, **kw))
    def m(ctx):
        ctx.set_line_width(5.5 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        mx = hx + lx * 5 * s
        if mouth == 'flat':
            ctx.move_to(mx - 13 * s, hy + 32 * s); ctx.line_to(mx + 13 * s, hy + 32 * s); ctx.stroke()
        elif mouth == 'o':
            ctx.arc(mx, hy + 32 * s, 9 * s, 0, 2 * math.pi); ctx.fill()
        else:
            ctx.arc(mx, hy + 18 * s, 17 * s, 0.25 * math.pi, 0.75 * math.pi); ctx.stroke()
    body.append(P(m, rgb('#6A2E2A'), R=3 * s, stack=True, carve=True, **kw))
    if hat == 'fedora':
        hc = rgb('#6E6A66') if hair is None else hair
        body.append(P(ellipse(hx, hy - 44 * s, 98 * s, 22 * s), hc, R=14 * s, z=z + 30, gloss=0.2, **kw))
        body.append(P(rrect(hx - 58 * s, hy - 124 * s, 116 * s, 86 * s, 34 * s), hc, R=34 * s, z=z + 30, gloss=0.2, **kw))
        body.append(P(rrect(hx - 58 * s, hy - 66 * s, 116 * s, 18 * s, 6 * s), INKC * 1.5, R=6 * s, stack=True, k=0.4, **kw))
        body.append(P(line([(hx - 20 * s, hy - 118 * s), (hx + 20 * s, hy - 118 * s)], 10 * s), hc * 0.8, R=4 * s, stack=True, carve=True, **kw))
    # arms
    for side, sg in ((0, -1), (1, 1)):
        sx, sy = x + sg * 70 * s, yf - 300 * s
        if hands is None or hands[side] is None:
            tx, ty = x + sg * 96 * s, yf - 150 * s
        else:
            tx, ty = hands[side]
        mx, my = (sx + tx) / 2, (sy + ty) / 2
        dl = math.hypot(tx - sx, ty - sy) or 1
        reach = 250 * s
        bulge = math.sqrt(max(0.0, (reach / 2) ** 2 - (dl / 2) ** 2)) * bend
        nx, ny = -(ty - sy) / dl, (tx - sx) / dl
        if nx * sg < 0: nx, ny = -nx, -ny
        if ny < -0.2 and abs(nx) < 0.5: nx, ny = sg * 0.8, 0.6
        ex, ey = mx + nx * bulge, my + ny * bulge
        arms.append(P(line([(sx, sy), (ex, ey), (tx, ty)], 40 * s), suit * 0.9, R=18 * s, z=z + 20, **kw))
        arms.append(P(circle(tx, ty, 26 * s), skin, R=18 * s, z=z + 30, **kw))
    return body, arms


def press_camera(x, y, s=1.0, flash=0.0, facing=1, screen=False, z=0):
    """1940s press camera in profile (lens pointing along `facing` ±1) with a round flash reflector.
    (x, y) = body centre, ~260*s wide. flash 0..1 = flash-bulb burst."""
    kw = dict(screen=screen)
    f = facing
    out = [P(rrect(x - 80 * s, y - 62 * s, 160 * s, 124 * s, 14 * s), rgb('#2E2C2F'), R=24 * s, z=z, gloss=0.4, **kw),
           P(poly([(x + f * 60 * s, y - 52 * s), (x + f * 140 * s, y - 40 * s), (x + f * 140 * s, y + 40 * s), (x + f * 60 * s, y + 52 * s)]), rgb('#3A3A3E'), R=20 * s, z=z, **kw),
           P(multi([line([(x + f * (70 + k * 16) * s, y - 46 * s), (x + f * (70 + k * 16) * s, y + 46 * s)], 5 * s) for k in range(4)]), rgb('#1E1C1F'), R=3 * s, stack=True, carve=True, **kw),
           P(ellipse(x + f * 150 * s, y, 22 * s, 46 * s), rgb('#9AA4AE'), R=14 * s, z=z + 6, gloss=0.8, **kw),
           P(ellipse(x + f * 158 * s, y, 12 * s, 30 * s), rgb('#3C5A7A'), R=8 * s, stack=True, gloss=0.95, **kw),
           P(line([(x - f * 30 * s, y - 60 * s), (x - f * 30 * s, y - 120 * s)], 14 * s), rgb('#8E949E'), R=6 * s, z=z, **kw)]
    fx, fy = x - f * 30 * s + f * 16 * s, y - 175 * s
    out.append(P(ellipse(fx, fy, 30 * s, 62 * s), rgb('#D5DAE2'), R=20 * s, z=z + 4, gloss=0.9, **kw))
    out.append(P(circle(fx + f * 12 * s, fy, 14 * s), rgb('#FFF7D6') if flash > 0.05 else rgb('#E8E2D0'), R=10 * s, z=z + 8, gloss=0.9, **kw))
    if flash > 0.02:
        out.append(P(star4(fx + f * 20 * s, fy, (60 + 110 * flash) * s), rgb('#FFFBEA'), R=14 * s, z=z + 60, gloss=0.9, **kw))
        out.append(P(circle(fx + f * 20 * s, fy, (30 + 30 * flash) * s), WHITE, R=20 * s, z=z + 70, gloss=0.9, **kw))
    return out


def game_controller(x, y, s=1.0, rot=0.0, col=None, accent=None, screen=False, z=0):
    """GENERIC clay gamepad (no console's shape or button colours): rounded body + two grips, d-pad left,
    four same-coloured buttons right. ~380*s wide, centred at (x, y)."""
    kw = dict(screen=screen)
    col = rgb('#3FB6A8') if col is None else col
    accent = rgb('#F6F1E6') if accent is None else accent
    c, sn = math.cos(rot), math.sin(rot)
    R_ = lambda dx, dy: (x + dx * s * c - dy * s * sn, y + dx * s * sn + dy * s * c)
    body = multi([rrect(x - 150 * s, y - 70 * s, 300 * s, 130 * s, 60 * s, rot=rot, cx=x, cy=y),
                  ellipse(*R_(-125, 40), 70 * s, 95 * s, rot + 0.45), ellipse(*R_(125, 40), 70 * s, 95 * s, rot - 0.45)])
    dpad = multi([rrect(R_(-110, -10)[0] - 15 * s, R_(-110, -10)[1] - 45 * s, 30 * s, 90 * s, 8 * s, rot=rot),
                  rrect(R_(-110, -10)[0] - 45 * s, R_(-110, -10)[1] - 15 * s, 90 * s, 30 * s, 8 * s, rot=rot)])
    btns = multi([circle(*R_(110 + dx, -10 + dy), 17 * s) for dx, dy in ((0, -34), (34, 0), (0, 34), (-34, 0))])
    return [P(body, col, R=40 * s, z=z, gloss=0.4, **kw),
            P(dpad, col * 0.45, R=8 * s, stack=True, k=0.7, gloss=0.4, **kw),
            P(btns, accent, R=9 * s, stack=True, k=0.9, gloss=0.6, **kw),
            P(multi([rrect(*R_(-38, -40), 30 * s, 12 * s, 6 * s, rot=rot), rrect(*R_(10, -40), 30 * s, 12 * s, 6 * s, rot=rot)]), col * 0.6, R=4 * s, stack=True, k=0.5, **kw)]


def comic_book(x, y, s=1.0, rot=0.0, col=None, screen=False, z=0):
    """Generic blank comic book standing up, centred at (x, y), ~300x420*s: title band with squiggles (no letters),
    abstract burst + lightning bolt (no characters), page edges on the right."""
    kw = dict(screen=screen)
    col = rgb('#3E7FC4') if col is None else col
    c, sn = math.cos(rot), math.sin(rot)
    R_ = lambda dx, dy: (x + dx * s * c - dy * s * sn, y + dx * s * sn + dy * s * c)
    pg = lambda pts: poly([R_(*p) for p in pts])
    bx, by = 0, 40
    burst = [(bx + math.cos(k * math.pi / 8) * (120 if k % 2 == 0 else 72), by + math.sin(k * math.pi / 8) * (120 if k % 2 == 0 else 72)) for k in range(16)]
    return [P(pg([(-140, -205), (160, -200), (160, 215), (-140, 210)]), WHITE * 0.92, R=10 * s, z=z, **kw),
            P(pg([(-150, -210), (150, -210), (150, 210), (-150, 210)]), col, R=16 * s, z=z + 2, gloss=0.25, **kw),
            P(pg([(-130, -195), (130, -195), (130, -110), (-130, -110)]), rgb('#F2C230'), R=8 * s, stack=True, k=0.5, **kw),
            P(multi([line([R_(-105, -165), R_(-60, -145), R_(-20, -165), R_(20, -145), R_(60, -165), R_(100, -145)], 16 * s)]), RED, R=5 * s, stack=True, k=0.6, **kw),
            P(pg(burst), rgb('#F2C230'), R=12 * s, stack=True, k=0.5, **kw),
            P(pg([(-20, -30), (40, -30), (10, 30), (50, 30), (-30, 120), (-5, 55), (-40, 55)]), RED, R=8 * s, stack=True, k=0.8, gloss=0.4, **kw),
            P(pg([(-130, 165), (-60, 165), (-60, 195), (-130, 195)]), WHITE, R=5 * s, stack=True, k=0.5, **kw)]


def arcade_cabinet(x, yb, s=1.0, t=0.0, col=None, glow=None, screen=False, z=0):
    """Generic upright arcade cabinet (front view), feet at (x, yb), ~560*s tall, ~300*s wide. Blank glowing marquee,
    a screen with abstract blocks (no real game), joystick + two buttons, coin door."""
    kw = dict(screen=screen)
    col = rgb('#5A3FA0') if col is None else col
    glow = rgb('#59E0F0') if glow is None else glow
    out = [P(poly([(x - 150 * s, yb), (x + 150 * s, yb), (x + 150 * s, yb - 560 * s), (x - 150 * s, yb - 560 * s)]), col, R=26 * s, z=z, gloss=0.25, **kw),
           P(rrect(x - 130 * s, yb - 545 * s, 260 * s, 70 * s, 10 * s), rgb('#FFD23F'), R=10 * s, stack=True, k=0.5, gloss=0.6, **kw),
           P(multi([line([(x - 100 * s + k * 50 * s, yb - 528 * s), (x - 80 * s + k * 50 * s, yb - 492 * s)], 12 * s) for k in range(5)]), rgb('#FF4FA3'), R=4 * s, stack=True, k=0.6, **kw),
           P(rrect(x - 118 * s, yb - 455 * s, 236 * s, 190 * s, 16 * s), rgb('#151530'), R=10 * s, stack=True, carve=True, **kw)]
    blk = []
    for k in range(4):
        bx = x - 80 * s + ((k * 47 + t * 60 * (1 + k % 2)) % 160) * s
        by = yb - 420 * s + k * 40 * s
        blk.append(rrect(bx, by, 26 * s, 22 * s, 4 * s))
    out.append(P(multi(blk), glow, R=5 * s, stack=True, k=0.6, gloss=0.8, **kw))
    out.append(P(poly([(x - 160 * s, yb - 255 * s), (x + 160 * s, yb - 255 * s), (x + 175 * s, yb - 200 * s), (x - 175 * s, yb - 200 * s)]), col * 0.75, R=14 * s, z=z + 10, **kw))
    out.append(P(line([(x - 70 * s, yb - 228 * s), (x - 70 * s, yb - 280 * s)], 12 * s), INKC, R=5 * s, z=z + 14, **kw))
    out.append(P(circle(x - 70 * s, yb - 288 * s, 22 * s), RED, R=14 * s, z=z + 18, gloss=0.7, **kw))
    out.append(P(multi([circle(x + 40 * s, yb - 228 * s, 16 * s), circle(x + 90 * s, yb - 228 * s, 16 * s)]), rgb('#FFD23F'), R=8 * s, z=z + 14, gloss=0.6, **kw))
    out.append(P(rrect(x - 50 * s, yb - 150 * s, 100 * s, 90 * s, 8 * s), col * 0.6, R=8 * s, stack=True, carve=True, **kw))
    out.append(P(multi([rrect(x - 30 * s, yb - 130 * s, 18 * s, 34 * s, 4 * s), rrect(x + 12 * s, yb - 130 * s, 18 * s, 34 * s, 4 * s)]), RED, R=4 * s, stack=True, gloss=0.6, **kw))
    return out


def speech_bubble(x, y, w, h, txt, tail=(0.0, 1.0), col=None, ink=None, size=None, p=1.0, screen=False, z=0):
    """Clay speech bubble centred at (x, y) with raised text; tail = (dx, dy) direction of the tail tip (unit-ish).
    p 0..1 = pop scale."""
    if p <= 0.02: return []
    kw = dict(screen=screen)
    col = WHITE if col is None else col
    ink = INKC if ink is None else ink
    w, h = w * p, h * p
    size = (h * 0.5 if size is None else size) * p
    tx, ty = tail
    bx, by = x + tx * w * 0.2, y + ty * h * 0.35
    tip = (x + tx * (w * 0.35 + 70 * p), y + ty * (h * 0.5 + 70 * p))
    shape = multi([rrect(x - w / 2, y - h / 2, w, h, min(h / 2, 60 * p)),
                   poly([(bx - 34 * p, by), (bx + 34 * p, by), tip])])
    return [P(shape, col, R=22 * p, z=z, gloss=0.2, **kw),
            P(text(x, y, size, txt), ink, R=5 * p, stack=True, k=0.7, **kw)]


def rating_badge(x, y, s=1.0, big="M", small="17+", rot=0.0, screen=False, z=0):
    """Plain round age badge (NOT any rating board's logo): orange coin, white letter + age."""
    kw = dict(screen=screen)
    w, h = 190 * s, 230 * s
    c, sn = math.cos(rot), math.sin(rot)
    R_ = lambda dx, dy: (x + dx * s * c - dy * s * sn, y + dx * s * sn + dy * s * c)
    # deliberately unlike any rating board's icon: round orange coin, white letters, no black square frame
    r = 120 * s
    return [P(circle(x, y, r + 10 * s), rgb('#B8501F'), R=16 * s, z=z, **kw),
            P(circle(x, y, r), rgb('#F07A3A'), R=40 * s, z=z + 4, gloss=0.4, **kw),
            P(text(*R_(0, -22), 130 * s, big, rot=rot), WHITE, R=6 * s, stack=True, k=0.7, **kw),
            P(text(*R_(0, 62), 50 * s, small, rot=rot), WHITE, R=4 * s, stack=True, k=0.6, **kw)]


def prohibition_sign(x, y, r, p=1.0, col=None, screen=False, z=0):
    """Red 'no' sign (ring + slash) – put an icon behind it first. p = pop scale."""
    if p <= 0.02: return []
    kw = dict(screen=screen)
    col = RED if col is None else col
    r = r * p
    def ring(ctx):
        ctx.set_line_width(r * 0.2); ctx.arc(x, y, r * 0.9, 0, 2 * math.pi); ctx.stroke()
    return [P(ring, col, R=r * 0.08, z=z + 30, gloss=0.4, **kw),
            P(line([(x - r * 0.64, y - r * 0.64), (x + r * 0.64, y + r * 0.64)], r * 0.2), col, R=r * 0.08, z=z + 30, gloss=0.4, **kw)]


def police_truck(x, yb, s=1.0, t=0.0, col=None, moving=0.0, screen=False, z=0):
    """Generic 1940s flatbed truck facing right (no markings), wheels on yb, ~760*s long, cab centred ~x+250*s.
    Returns (back, front): put cargo between them. moving 0..1 spins the hubcaps."""
    kw = dict(screen=screen)
    col = rgb('#2B3A5C') if col is None else col
    back = [P(rrect(x - 380 * s, yb - 170 * s, 560 * s, 60 * s, 8 * s), WOOD, R=16 * s, z=z, **kw),
            P(rrect(x + 170 * s, yb - 340 * s, 200 * s, 230 * s, 40 * s), col, R=40 * s, z=z, gloss=0.35, **kw),
            P(rrect(x + 210 * s, yb - 310 * s, 120 * s, 90 * s, 18 * s), rgb('#BFE3F0'), R=10 * s, stack=True, k=0.4, gloss=0.8, **kw),
            P(smooth_poly([(x + 340 * s, yb - 230 * s), (x + 470 * s, yb - 220 * s), (x + 480 * s, yb - 120 * s), (x + 340 * s, yb - 110 * s)]), col, R=40 * s, z=z, gloss=0.35, **kw),
            P(circle(x + 470 * s, yb - 190 * s, 26 * s), rgb('#FFF3B0'), R=14 * s, z=z + 10, gloss=0.8, **kw),
            P(circle(x + 270 * s, yb - 352 * s, 20 * s), RED * (0.7 + 0.3 * (math.sin(t * 9) > 0)), R=12 * s, z=z + 4, gloss=0.8, **kw)]
    front = [P(multi([rrect(x - 380 * s + k * 140 * s, yb - 260 * s, 18 * s, 100 * s, 6 * s) for k in range(4)]), WOOD_D, R=8 * s, z=z + 30, **kw)]
    rot = t * 8 * moving
    for wx in (x - 250 * s, x + 330 * s):
        front.append(P(circle(wx, yb - 60 * s, 62 * s), INKC, R=30 * s, z=z + 30, **kw))
        front.append(P(circle(wx, yb - 60 * s, 30 * s), rgb('#C9CED6'), R=12 * s, z=z + 40, gloss=0.8, **kw))
        front.append(P(line([(wx + math.cos(rot) * 22 * s, yb - 60 * s + math.sin(rot) * 22 * s), (wx - math.cos(rot) * 22 * s, yb - 60 * s - math.sin(rot) * 22 * s)], 8 * s),
                       rgb('#8E949E'), R=3 * s, stack=True, k=0.5, **kw))
    front.append(P(multi([ellipse(x - 250 * s, yb - 110 * s, 90 * s, 40 * s), ellipse(x + 330 * s, yb - 110 * s, 90 * s, 40 * s)]), col * 0.85, R=20 * s, z=z + 20, **kw))
    return back, front


def barge(x, y, s=1.0, t=0.0, col=None, screen=False, z=0):
    """Flat, generic garbage barge (waterline at y) gently bobbing, ~800*s long."""
    kw = dict(screen=screen)
    col = rgb('#5A5048') if col is None else col
    b = 6 * s * math.sin(t * 1.8)
    return [P(poly([(x - 400 * s, y - 70 * s + b), (x + 340 * s, y - 70 * s + b), (x + 410 * s, y - 20 * s + b), (x + 350 * s, y + 30 * s + b), (x - 400 * s, y + 30 * s + b)]),
              col, R=30 * s, z=z, gloss=0.2, **kw),
            P(line([(x - 390 * s, y - 40 * s + b), (x + 360 * s, y - 40 * s + b)], 10 * s), col * 0.7, R=4 * s, stack=True, carve=True, **kw),
            P(multi([circle(x - 300 * s + k * 160 * s, y - 10 * s + b, 12 * s) for k in range(5)]), rgb('#C9A24A'), R=6 * s, stack=True, gloss=0.6, **kw)]


def dice(x, y, s=1.0, rot=0.0, face=5, col=None, screen=False, z=0):
    """Clay die (rounded square, pips) centred at (x, y), ~120*s."""
    kw = dict(screen=screen)
    col = WHITE if col is None else col
    c, sn = math.cos(rot), math.sin(rot)
    R_ = lambda dx, dy: (x + dx * s * c - dy * s * sn, y + dx * s * sn + dy * s * c)
    pos = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
           5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[face]
    return [P(rrect(x - 60 * s, y - 60 * s, 120 * s, 120 * s, 26 * s, rot=rot, cx=x, cy=y), col, R=26 * s, z=z, gloss=0.3, **kw),
            P(multi([circle(*R_(px * 30, py * 30), 11 * s) for px, py in pos]), INKC, R=5 * s, stack=True, carve=True, **kw)]


def target_icon(x, y, r, col=None, screen=False, z=0):
    """Bullseye target (red/white rings)."""
    kw = dict(screen=screen)
    col = RED if col is None else col
    return [P(circle(x, y, r), col, R=r * 0.3, z=z, gloss=0.3, **kw), P(circle(x, y, r * 0.68), WHITE, R=r * 0.1, stack=True, k=0.4, **kw),
            P(circle(x, y, r * 0.4), col, R=r * 0.1, stack=True, k=0.5, **kw), P(circle(x, y, r * 0.14), WHITE, R=r * 0.05, stack=True, k=0.6, **kw)]


def pinball_pile(x, yb, s=1.0, rows=(6, 5, 4, 3), col=None, seed=3, n=None, screen=False, z=0):
    """A heap of small pinball machines (pyramid, slightly tilted) drawn as only 6 pieces (one per colour).
    (x, yb) = bottom centre; each machine ~1290*s tall, ~580*s wide. n limits how many are shown (pop-in)."""
    C = dict(PB_COL); C.update(col or {})
    kw = dict(screen=screen)
    rr = random.Random(seed)
    layers = {k: [] for k in ('leg', 'body', 'field', 'art', 'burst')}
    cnt = 0
    for ri, m in enumerate(rows):
        for k in range(m):
            if n is not None and cnt >= n: break
            cnt += 1
            cx = x + (k - (m - 1) / 2) * 560 * s + rr.uniform(-40, 40) * s
            by = yb - ri * 760 * s
            rot = rr.uniform(-0.35, 0.35)
            c, sn = math.cos(rot), math.sin(rot)
            R_ = lambda dx, dy, cx=cx, by=by, c=c, sn=sn: (cx + dx * s * c - dy * s * sn, by + dx * s * sn + dy * s * c)
            pg = lambda pts: poly([R_(*p) for p in pts])
            layers['leg'].append(multi([line([R_(-240, -330), R_(-248, -10)], 36 * s), line([R_(240, -330), R_(248, -10)], 36 * s)]))
            layers['body'].append(pg([(-288, -300), (288, -300), (288, -432), (240, -918), (-240, -918), (-288, -432)]))
            layers['body'].append(pg([(-250, -1270), (250, -1270), (250, -895), (-250, -895)]))
            layers['field'].append(pg([(-260, -440), (260, -440), (218, -895), (-218, -895)]))
            layers['art'].append(pg([(-200, -1220), (200, -1220), (200, -945), (-200, -945)]))
            layers['burst'].append(multi([circle(*R_(0, -1080), 80 * s), circle(*R_(-110, -560), 40 * s), circle(*R_(110, -560), 40 * s)]))
    # draw back rows first: build per-colour pieces (one piece per colour keeps it cheap)
    out = []
    for key, cc, R, st in (('leg', C['leg'], 10, False), ('body', C['body'], 24, False), ('field', C['field'], 8, True),
                           ('art', C['art'], 6, True), ('burst', C['burst'], 6, True)):
        if layers[key]:
            out.append(P(multi(layers[key]), cc, R=R * s * 3, z=z, stack=st, k=0.4 if st else 1.0, gloss=0.3, **kw))
    return out
