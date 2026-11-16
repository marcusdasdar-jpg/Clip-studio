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
