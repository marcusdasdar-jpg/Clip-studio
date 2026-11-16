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

def text(x, y, size, s, rot=0.0):
    def d(ctx):
        ctx.save()
        ctx.select_font_face(FONT); ctx.set_font_size(size)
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
