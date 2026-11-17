"""Dyr – Octopuses have three hearts.  (Animator: one continuous clay sea-floor shot, no cuts)"""
from kit import *

FLOOR = 1480
ORANGE = rgb('#E2603A'); ORANGE_D = rgb('#C24A2C'); SUCK = rgb('#F4B08F')
WHITE = rgb('#F6F1E6'); BLACK = rgb('#231C22'); RED = rgb('#D8323F'); GREY = rgb('#8C93A0')
SAND = rgb('#E3C384'); PEBBLE = rgb('#C9A46A'); ROCK = rgb('#7C6E8A'); WEED = rgb('#4E9A4A'); WEED2 = rgb('#3D8040')
SWEAT = rgb('#8FD3F0'); BUBBLE = rgb('#CFEFF5')


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def keyed(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease((t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1]


# ---------- shapes ----------
def circle(x, y, r):
    return lambda ctx: (ctx.arc(x, y, r, 0, 2 * math.pi), ctx.fill())

def ellipse(x, y, rx, ry, rot=0.0):
    def d(ctx):
        ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    return d

def heart(x, y, s):
    def d(ctx):
        E.heart_path(ctx, x, y, s); ctx.fill()
    return d

def tapered(pts, w0, w1):
    def d(ctx):
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        n = len(pts) - 1
        for j in range(n):
            ctx.set_line_width(w0 + (w1 - w0) * j / n)
            ctx.move_to(*pts[j]); ctx.line_to(*pts[j + 1]); ctx.stroke()
    return d

def floor_shape(ctx):
    ctx.move_to(-900, FLOOR + 900)
    for x in range(-900, 2000, 30):
        ctx.line_to(x, FLOOR + 14 * math.sin(x * 0.013) + 9 * math.sin(x * 0.041 + 1))
    ctx.line_to(2000, FLOOR + 900); ctx.close_path(); ctx.fill()

def rock(x, y, r, seed):
    rr = random.Random(seed)
    radii = [r * rr.uniform(0.8, 1.1) for _ in range(9)]
    def d(ctx):
        for i in range(10):
            a = math.pi + i * math.pi / 9
            rad = radii[i % 9]
            px, py = x + math.cos(a) * rad * 1.2, y + math.sin(a) * rad
            (ctx.move_to if i == 0 else ctx.line_to)(px, py)
        ctx.close_path(); ctx.fill()
    return d


# ---------- octopus ----------
def arm_pts(i, cx, cy, s, t, mode):
    u0 = (i / 7) * 2 - 1
    bx, by = cx + u0 * 100 * s, cy + 70 * s
    L, n = 290 * s, 14
    if mode == 'swim':
        a0, curl, wig, spd = math.pi / 2 + u0 * 0.22, 0.1 * u0, 0.5, 6
    elif mode == 'tired':
        a0, curl, wig, spd = math.pi / 2 + u0 * 0.5, 0.15 * u0, 0.12, 1.5
    elif mode == 'crawl':
        a0, curl, wig, spd = math.pi / 2 + u0 * 1.05, 0.9 * u0, 0.38, 5
    else:  # sit / wave
        a0, curl, wig, spd = math.pi / 2 + u0 * 0.95, 1.7 * u0, 0.18, 2
    waving = mode == 'wave' and i == 7
    if waving:
        a0, curl, wig = -0.35, -1.5, 0
    pts = [(bx, by)]; x, y = bx, by
    for j in range(1, n + 1):
        u = j / n
        a = a0 + curl * u ** 1.4 + wig * math.sin(t * spd - u * 5 + i * 1.3) * u
        if waving: a += 0.55 * math.sin(t * 6) * u
        x += math.cos(a) * L / n; y += math.sin(a) * L / n
        if mode in ('sit', 'wave', 'crawl') and not waving:
            y = min(y, FLOOR + 6)          # arms rest on the floor
        pts.append((x, y))
    return pts

def octopus(st, t, jit):
    """Returns list of (Piece, jitter)."""
    cx, cy, s, mode, mood = st['x'], st['y'], st['s'], st['mode'], st['mood']
    sx, sy = st.get('sq', (1, 1))
    out = []
    order = [0, 7, 1, 6, 2, 5, 3, 4]
    for k, i in enumerate(order):
        pts = arm_pts(i, cx, cy, s, t, mode)
        front = k >= 4
        out.append((Piece(tapered(pts, 60 * s, 16 * s), ORANGE if front else ORANGE_D, R=28 * s, z=0), jit(10 + i)))
        if front:
            for j in range(3, len(pts) - 2, 3):
                out.append((Piece(circle(*pts[j], (9 - j * 0.35) * s), SUCK, R=6 * s, stack=True, k=0.8), jit(10 + i)))
    hx, hy = cx, cy - 60 * s
    out.append((Piece(ellipse(hx, hy, 140 * s * sx, 150 * s * sy), ORANGE, R=140 * s, z=0, gloss=0.16), jit(1)))
    # spots
    for dx, dy, r in [(-62, -85, 17), (45, -112, 12), (82, -45, 15)]:
        out.append((Piece(circle(hx + dx * s * sx, hy + dy * s * sy, r * s), ORANGE_D, R=6 * s, stack=True, k=0.5), jit(1)))
    # eyes
    look = st.get('look', (0, 0))
    big = 1.15 if mood == 'shock' else 1.0
    for e, dx in enumerate((-55, 55)):
        ex, ey = hx + dx * s * sx, hy + 5 * s
        out.append((Piece(circle(ex, ey, 40 * s * big), WHITE, R=40 * s * big, stack=True, k=0.6, gloss=0.25), jit(2 + e)))
        px, py = ex + look[0] * 13 * s, ey + look[1] * 13 * s
        out.append((Piece(circle(px, py, 18 * s), BLACK, R=18 * s, stack=True, k=0.5, gloss=0.6), jit(2 + e)))
        if mood == 'tired':   # heavy eyelids
            def lid(ctx, ex=ex, ey=ey):
                ctx.arc(ex, ey + 2 * s, 44 * s, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()
            out.append((Piece(lid, ORANGE, R=12 * s, stack=True, k=0.6), jit(2 + e)))
    # mouth (carved)
    def mouth(ctx):
        ctx.set_line_width(9 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if mood == 'shock':
            ctx.arc(hx, hy + 78 * s, 15 * s, 0, 2 * math.pi); ctx.fill()
        elif mood == 'tired':
            ctx.move_to(hx - 18 * s, hy + 72 * s); ctx.line_to(hx + 18 * s, hy + 68 * s); ctx.stroke()
        else:
            ctx.arc(hx, hy + 52 * s, 26 * s, 0.22 * math.pi, 0.78 * math.pi); ctx.stroke()
    out.append((Piece(mouth, rgb('#5A2A26'), R=5 * s, stack=True, carve=True), jit(4)))
    return out


def hearts(st, t, jit, appear):
    hx, hy, s = st['x'], st['y'] - 60 * st['s'], st['s']
    out = []
    for k, (dx, dy, sz) in enumerate([(-105, -255, 44), (0, -290, 58), (105, -255, 44)]):
        p = appear[k]
        if p <= 0.02: continue
        stopped = st['grey'] if k == 1 else 0.0
        beatk = 1 + 0.14 * E.beat(t + k * 0.1) * (1 - stopped)
        col = RED * (1 - stopped) + GREY * stopped
        bob = 8 * math.sin(t * 2.5 + k)
        size = sz * s * p * beatk
        out.append((Piece(heart(hx + dx * s, hy + dy * s + bob, size), col, R=size * 0.7, z=0, gloss=0.3), jit(30 + k)))
    return out


def set_pieces(t, jit):
    out = [(Piece(floor_shape, SAND, R=50, z=0, gloss=0.05), jit(50))]
    rr = random.Random(2)
    for k in range(14):
        x = rr.uniform(-500, 1600); y = FLOOR + rr.uniform(40, 420)
        out.append((Piece(circle(x, y, rr.uniform(10, 22)), PEBBLE, R=14, stack=True), jit(60 + k)))
    out.append((Piece(rock(60, FLOOR + 10, 120, 1), ROCK, R=70), jit(70)))
    out.append((Piece(rock(1160, FLOOR + 10, 150, 2), ROCK, R=80), jit(71)))
    out.append((Piece(rock(1500, FLOOR + 10, 110, 3), ROCK, R=60), jit(72)))
    for k, (x, hgt) in enumerate([(-60, 520), (170, 380), (930, 470), (1020, 340), (1380, 430), (1700, 400)]):
        pts = []
        for n in range(13):
            yy = FLOOR + 20 - n * hgt / 12
            xx = x + 30 * math.sin(t * 0.9 + n * 0.45 + k) * (n / 12) + 14 * math.sin(n * 0.9 + k)
            pts.append((xx, yy))
        out.append((Piece(tapered(pts, 38, 18), WEED if k % 2 else WEED2, R=19), jit(80 + k)))
    # glassy bubbles drifting up
    for k in range(9):
        bx = (k * 241) % 1400 - 150
        by = FLOOR - ((k * 397 + t * 70) % 1900)
        out.append((Piece(circle(bx + 20 * math.sin(t + k), by, 14 + (k % 3) * 7), BUBBLE, R=16, z=40, gloss=0.9, clay=False), jit(90 + k)))
    return out


# ---------- story ----------
def build_states(scenes):
    S = scenes
    def wt(sc, word):
        for w in sc["words"]:
            if w["w"].strip(",.?!").lower() == word.lower():
                return w["s"]
        return sc["start"]
    t_three, t_hearts = wt(S[0], "three"), wt(S[0], "hearts")
    t_swims, t_stops = wt(S[2], "swims"), wt(S[2], "stops")
    t_tired, t_fast = wt(S[3], "tired"), wt(S[3], "Fast")
    t_crawl = wt(S[4], "crawl")
    S1, S2, S3, S4, S5 = (s["start"] for s in S[1:6])
    end = S[-1]["end"]
    SIT_Y, TOP_Y = 1185, 620
    ykeys = [(0, SIT_Y), (t_swims - 0.1, SIT_Y), (t_swims + 1.3, TOP_Y), (S3 + 0.15, TOP_Y - 30), (S4 + 0.1, SIT_Y)]
    xkeys = [(0, 540), (S4 + 0.25, 540), (S5 + 0.1, 760)]
    zkeys = [(0, 1.0), (S1, 1.0), (S2 - 0.05, 1.3), (t_swims + 0.3, 1.05), (S5, 1.0), (end, 1.08)]

    def state(t):
        x, y, z = keyed(t, xkeys), keyed(t, ykeys), keyed(t, zkeys)
        if t < t_swims - 0.1: mode = 'sit'
        elif t < S3: mode = 'swim'
        elif t < S4: mode = 'tired'
        elif t < S5: mode = 'crawl'
        else: mode = 'wave'
        mood = 'happy'
        look = (0, -0.6)
        if S1 <= t < S2: look = (0, 0.15)
        if t >= t_stops - 0.05 and t < S3: mood = 'shock'
        if S3 <= t < S4: mood = 'tired'; look = (0, 0.5)
        if mode == 'crawl': look = (1, 0)
        if mode == 'wave': look = (-0.2, 0.1)
        grey = 0.0
        if t >= t_stops: grey = ease((t - t_stops) / 0.3)
        if t >= S4 + 0.3: grey = 1 - ease((t - S4 - 0.3) / 0.4)
        sq = (1, 1)
        if mode == 'swim': sq = (0.9, 1.12)
        land = t - (S4 + 0.1)
        if 0 <= land < 0.35: sq = (1.15 - 0.15 * land / 0.35, 0.86 + 0.14 * land / 0.35)
        appear = [E.pop(t, t_three - 0.15 + k * 0.14, 0.4) for k in range(3)]
        return dict(x=x, y=y, s=1.0, mode=mode, mood=mood, look=look, grey=grey, sq=sq,
                    zoom=z, appear=appear, t_tired=t_tired)
    return state


def sweat(st, t, jit):
    out = []
    dt = t - st['t_tired']
    if 0 <= dt < 0.9:
        hx, hy = st['x'], st['y'] - 60
        for k, (dx, dy) in enumerate([(-1, -0.6), (1, -0.8), (0.4, -1)]):
            r = 150 + dt * 260
            out.append((Piece(heart(0, 0, 0) if False else circle(hx + dx * r, hy + dy * r * 0.8 + dt * dt * 300, 16 * (1 - dt / 0.9) + 2),
                              SWEAT, R=12, z=60, gloss=0.7), jit(40 + k)))
    return out


def frame_pieces(st, t, u):
    def jit(i):
        r = random.Random(u * 1000 + i)
        return (r.uniform(-1.6, 1.6), r.uniform(-1.6, 1.6))
    pcs = set_pieces(t, jit) + octopus(st, t, jit) + hearts(st, t, jit, st['appear']) + sweat(st, t, jit)
    return pcs



_STATE = {}

def BACKDROPS():
    return {"sea": make_backdrop()}

def frame(F, t, scenes, i, sc, lt, D):
    if "state" not in _STATE:
        _STATE["state"] = build_states(scenes)
    st = _STATE["state"](t)
    F.items += frame_pieces(st, t, F.u)
    z = st["zoom"]
    cy = st["y"] - 175 + (z - 1.0) / 0.3 * 110 * (1 if st["mode"] == "sit" else 0)
    return Camera(540 + (st["x"] - 540) * 0.75, cy, z), "sea"
