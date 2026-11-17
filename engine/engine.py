"""CLIPS engine: shared drawing, captions, audio and rendering for fun-fact shorts.
Style: flat storybook cartoon, paper grain, word-by-word captions with keyword highlight.
"""
import math, json, subprocess, random
import numpy as np
import cairo

W, H, FPS = 1080, 1920, 30
SR = 24000
FONT = "Lilita One"
CAPTION_Y = 1300
INK = (0.17, 0.13, 0.20)
HILITE = (1.0, 0.82, 0.25)


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out_back(x):
    x = clamp(x); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def ease_out_cubic(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def ease_in_out(x):
    x = clamp(x); return x * x * (3 - 2 * x)

def pop(lt, t0, dur=0.35):
    """0 before t0, overshoot to 1 after."""
    if lt < t0: return 0.0
    return ease_out_back((lt - t0) / dur)

def beat(t, bpm=80):
    ph = (t * bpm / 60) % 1
    return math.exp(-ph * 9) + 0.5 * math.exp(-max(0, ph - 0.18) * 12) * (ph > 0.18)


def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


# ---------- primitives ----------
def outline_fill(ctx, fill, lw=8, ink=INK, alpha=1.0):
    ctx.set_source_rgba(*fill, alpha); ctx.fill_preserve()
    ctx.set_source_rgba(*ink, alpha); ctx.set_line_width(lw); ctx.stroke()

def heart_path(ctx, cx, cy, s):
    ctx.move_to(cx, cy + s * 0.95)
    ctx.curve_to(cx - s * 1.25, cy + s * 0.05, cx - s * 0.95, cy - s * 0.95, cx, cy - s * 0.38)
    ctx.curve_to(cx + s * 0.95, cy - s * 0.95, cx + s * 1.25, cy + s * 0.05, cx, cy + s * 0.95)
    ctx.close_path()

def draw_heart(ctx, cx, cy, s, color=rgb('#E8384F'), t=0.0, beating=True, alpha=1.0):
    if s <= 0.5: return
    k = 1 + (0.13 * beat(t) if beating else 0)
    s *= k
    heart_path(ctx, cx, cy, s)
    outline_fill(ctx, color, lw=max(4, s * 0.12), alpha=alpha)
    # shine
    ctx.set_source_rgba(1, 1, 1, 0.55 * alpha)
    ctx.arc(cx - s * 0.45, cy - s * 0.35, s * 0.16, 0, 2 * math.pi); ctx.fill()

def draw_text(ctx, text, x, y, size, fill=(1, 1, 1), ink=INK, lw=None, anchor='center', scale=1.0, alpha=1.0):
    ctx.save()
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(text)
    ctx.translate(x, y); ctx.scale(scale, scale)
    ox = -ext.width / 2 - ext.x_bearing if anchor == 'center' else 0
    oy = -ext.height / 2 - ext.y_bearing
    ctx.move_to(ox, oy); ctx.text_path(text)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*ink, alpha); ctx.set_line_width(lw or size * 0.2); ctx.stroke_preserve()
    ctx.set_source_rgba(*fill, alpha); ctx.fill()
    ctx.restore()
    return ext


# ---------- world ----------
_rng = random.Random(7)
BUBBLES = [(_rng.uniform(40, 1040), _rng.uniform(0, 1), _rng.uniform(8, 26), _rng.uniform(60, 140), _rng.uniform(0, 6.28)) for _ in range(28)]
WEEDS = [(60, 1.0), (140, 0.8), (930, 1.1), (1010, 0.85), (860, 0.6)]
SAND_Y = 1520

def draw_world(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *rgb('#9BE0DC')); g.add_color_stop_rgb(0.55, *rgb('#46A9C0')); g.add_color_stop_rgb(1, *rgb('#2C7F9E'))
    ctx.rectangle(-400, -600, W + 800, H + 1200); ctx.set_source(g); ctx.fill()
    # light rays
    for i, x in enumerate([180, 470, 760, 1000]):
        sway = 40 * math.sin(t * 0.5 + i)
        ctx.move_to(x - 40 + sway, -600); ctx.line_to(x + 60 + sway, -600)
        ctx.line_to(x + 260 + sway * 2, 1500); ctx.line_to(x + 80 + sway * 2, 1500); ctx.close_path()
        ctx.set_source_rgba(1, 1, 0.9, 0.07); ctx.fill()
    # distant rocks
    ctx.set_source_rgba(*rgb('#3A93AE'), 1)
    ctx.move_to(-400, SAND_Y + 20)
    for x in range(-400, W + 450, 60):
        ctx.line_to(x, SAND_Y - 70 - 50 * math.sin(x * 0.011) - 30 * math.sin(x * 0.027))
    ctx.line_to(W + 400, SAND_Y + 40); ctx.close_path(); ctx.fill()
    # seaweed
    for x, k in WEEDS:
        for j in range(3):
            ctx.move_to(x + j * 22, SAND_Y + 30)
            for n in range(1, 12):
                yy = SAND_Y + 30 - n * 34 * k
                xx = x + j * 22 + 26 * math.sin(t * 1.3 + n * 0.5 + x + j) * (n / 11)
                ctx.line_to(xx, yy)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgb(*INK); ctx.set_line_width(24); ctx.stroke_preserve()
            ctx.set_source_rgb(*rgb('#4FB06A' if j % 2 else '#3E9A5B')); ctx.set_line_width(14); ctx.stroke()
    # sand
    ctx.move_to(-400, H + 600)
    for x in range(-400, W + 450, 40):
        ctx.line_to(x, SAND_Y + 12 * math.sin(x * 0.012) + 8 * math.sin(x * 0.031))
    ctx.line_to(W + 400, H + 600); ctx.close_path()
    outline_fill(ctx, rgb('#F2D7A0'), lw=8)
    r = random.Random(3)
    for _ in range(70):
        ctx.arc(r.uniform(-300, W + 300), r.uniform(SAND_Y + 40, H + 500), r.uniform(3, 7), 0, 6.3)
        ctx.set_source_rgba(*rgb('#D9B57A'), 1); ctx.fill()
    # bubbles
    for (bx, ph, r_, sp, wob) in BUBBLES:
        y = SAND_Y - ((ph * 2200 + t * sp) % 2200)
        x = bx + 14 * math.sin(t * 1.5 + wob)
        ctx.arc(x, y, r_, 0, 6.3); ctx.set_source_rgba(1, 1, 1, 0.18); ctx.fill_preserve()
        ctx.set_source_rgba(1, 1, 1, 0.55); ctx.set_line_width(3); ctx.stroke()
        ctx.arc(x - r_ * 0.35, y - r_ * 0.35, r_ * 0.22, 0, 6.3); ctx.set_source_rgba(1, 1, 1, 0.7); ctx.fill()


def make_grain(seed=1):
    rs = np.random.RandomState(seed)
    n = rs.normal(0, 1, (H // 2, W // 2))
    n = np.kron(n, np.ones((2, 2)))
    a = np.clip(np.abs(n) * 14, 0, 40).astype(np.uint8)
    v = np.where(n > 0, 255, 60).astype(np.uint8)
    # premultiplied BGRA
    pm = (v.astype(np.uint16) * a // 255).astype(np.uint8)
    arr = np.dstack([pm, pm, pm, a]).copy()
    surf = cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, W, H)
    return surf, arr

def vignette(ctx, strength=0.35):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.05, 0.02, 0.1, strength)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()


# ---------- octopus ----------
BODY = rgb('#F27A5E'); BODY_D = rgb('#D9573F'); SUCK = rgb('#FFD9C7')

def arm_points(i, n_arms, cx, cy, s, t, mode):
    u0 = (i / (n_arms - 1)) * 2 - 1  # -1..1
    bx = cx + u0 * 112 * s
    by = cy + 62 * s
    L = 270 * s; n = 16
    if mode == 'swim':
        a0 = math.pi / 2 + u0 * 0.28; curl = 0.15 * u0; wig = 0.55; spd = 7
    elif mode == 'crawl':
        a0 = math.pi / 2 + u0 * 1.15; curl = 0.5 * u0; wig = 0.4; spd = 5
    else:
        a0 = math.pi / 2 + u0 * 0.95; curl = 1.6 * u0; wig = 0.3; spd = 2.4
    if mode == 'wave' and i == n_arms - 1:
        a0 = -0.45; curl = -1.4; wig = 0.0
    pts = [(bx, by)]
    x, y = bx, by
    for j in range(1, n + 1):
        u = j / n
        a = a0 + curl * u ** 1.4 + wig * math.sin(t * spd - u * 5 + i * 1.3) * u
        if mode == 'wave' and i == n_arms - 1:
            a += 0.5 * math.sin(t * 7) * u
        x += math.cos(a) * L / n; y += math.sin(a) * L / n
        pts.append((x, y))
    return pts

def stroke_arm(ctx, pts, s, color, ink=INK, suckers=True):
    n = len(pts) - 1
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for pass_ in (0, 1):
        for j in range(n):
            w = (52 - 40 * (j / n)) * s
            ctx.move_to(*pts[j]); ctx.line_to(*pts[j + 1])
            if pass_ == 0:
                ctx.set_source_rgb(*ink); ctx.set_line_width(w + 14 * s)
            else:
                ctx.set_source_rgb(*color); ctx.set_line_width(w)
            ctx.stroke()
    if suckers:
        for j in range(3, n - 2, 2):
            w = (52 - 40 * (j / n)) * s
            ctx.arc(pts[j][0], pts[j][1], w * 0.2, 0, 6.3); ctx.set_source_rgb(*SUCK); ctx.fill()

def draw_octopus(ctx, cx, cy, s, t, mode='idle', mood='happy', look=(0, 0), alpha=1.0):
    """Returns arm point lists (for effects)."""
    if s <= 0.01: return []
    bob = 10 * s * math.sin(t * 2.2) if mode != 'crawl' else 4 * s * math.sin(t * 8)
    cy = cy + bob
    order = [0, 7, 1, 6, 2, 5, 3, 4]
    arms = {}
    for k, i in enumerate(order):
        pts = arm_points(i, 8, cx, cy, s, t, mode)
        arms[i] = pts
        stroke_arm(ctx, pts, s, BODY_D if k < 4 else BODY, suckers=k >= 4)
    # head
    hx, hy = cx, cy - 60 * s
    sq = 1 + (0.06 * math.sin(t * 7) if mode == 'swim' else 0)
    ctx.save(); ctx.translate(hx, hy); ctx.scale(1 / sq, sq)
    ctx.arc(0, 0, 150 * s, 0, 2 * math.pi); ctx.restore()
    g = cairo.RadialGradient(hx - 50 * s, hy - 70 * s, 20 * s, hx, hy, 170 * s)
    g.add_color_stop_rgb(0, *rgb('#FF9C82')); g.add_color_stop_rgb(1, *BODY)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.set_line_width(10 * s); ctx.stroke()
    for (dx, dy, r) in [(-70, -80, 18), (40, -105, 13), (85, -40, 16), (-20, -125, 10)]:
        ctx.arc(hx + dx * s, hy + dy * s, r * s, 0, 6.3); ctx.set_source_rgb(*BODY_D); ctx.fill()
    # cheeks
    for dx in (-88, 88):
        ctx.save(); ctx.translate(hx + dx * s, hy + 55 * s); ctx.scale(1, 0.6)
        ctx.arc(0, 0, 24 * s, 0, 6.3); ctx.restore(); ctx.set_source_rgba(1, 0.45, 0.5, 0.55); ctx.fill()
    # eyes
    blink = 1.0
    ph = (t + 0.7) % 3.3
    if ph < 0.14: blink = max(0.08, abs(ph - 0.07) / 0.07)
    big = 1.25 if mood == 'shock' else 1.0
    for dx in (-52, 52):
        ex, ey = hx + dx * s, hy + 10 * s
        ctx.save(); ctx.translate(ex, ey); ctx.scale(1, blink)
        ctx.arc(0, 0, 36 * s * big, 0, 6.3); ctx.restore()
        outline_fill(ctx, (1, 1, 1), lw=7 * s)
        if blink > 0.3:
            px, py = ex + look[0] * 10 * s, ey + look[1] * 10 * s
            ctx.arc(px, py, 18 * s * (0.8 if mood == 'shock' else 1), 0, 6.3); ctx.set_source_rgb(*INK); ctx.fill()
            ctx.arc(px - 6 * s, py - 7 * s, 6 * s, 0, 6.3); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    # mouth
    ctx.set_source_rgb(*INK); ctx.set_line_width(7 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if mood == 'shock':
        ctx.save(); ctx.translate(hx, hy + 75 * s); ctx.scale(1, 1.3); ctx.arc(0, 0, 14 * s, 0, 6.3); ctx.restore()
        ctx.fill()
    else:
        ctx.arc(hx, hy + 55 * s, 24 * s, 0.25 * math.pi, 0.75 * math.pi); ctx.stroke()
    return arms


# ---------- captions ----------
def chunk_scene_words(ctx, words, size, max_w=860):
    ctx.select_font_face(FONT); ctx.set_font_size(size)
    chunks, cur = [], []
    for w in words:
        trial = cur + [w]
        txt = " ".join(x["w"] for x in trial)
        if cur and (ctx.text_extents(txt).x_advance > max_w or len(trial) > 4):
            chunks.append(cur); cur = [w]
        else:
            cur = trial
        if w["w"].endswith((",", "?", ".")) and cur:
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    return chunks

def draw_caption(ctx, chunk, t, end_t, hl, size=104):
    if not chunk or t < chunk[0]["s"] or t >= end_t: return
    ctx.select_font_face(FONT); ctx.set_font_size(size)
    space = max(size * 0.36, ctx.text_extents(" ").x_advance * 0.8)
    widths = [ctx.text_extents(w["w"]).x_advance for w in chunk]
    total = sum(widths) + space * (len(chunk) - 1)
    x = W / 2 - total / 2
    for w, wd in zip(chunk, widths):
        if t >= w["s"]:
            k = 1 + 0.15 * (1 - ease_out_cubic((t - w["s"]) / 0.14))
            key = w["w"].strip(",.?!'").lower() in hl
            draw_text(ctx, w["w"], x + wd / 2, CAPTION_Y, size, fill=HILITE if key else (1, 1, 1), scale=k)
        x += wd + space


# ---------- audio ----------
def load_audio(path):
    raw = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
    return np.frombuffer(raw, dtype=np.float32).copy()

def synth_pop(f0=420, f1=980, dur=0.09):
    n = int(SR * dur); tt = np.arange(n) / SR
    f = np.linspace(f0, f1, n); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-tt * 30)).astype(np.float32)

def synth_music(dur, seed=4):
    rs = np.random.RandomState(seed)
    n = int(dur * SR); out = np.zeros(n, np.float32)
    scale = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3, 587.3]
    step = 0.375; t = 0.0; k = 0
    while t < dur:
        if rs.rand() < 0.75:
            f = scale[rs.randint(len(scale))]
            m = int(0.9 * SR); tt = np.arange(m) / SR
            note = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 5)
            i = int(t * SR); out[i:i + m] += note[:max(0, n - i)] * 0.5
        if k % 8 == 0:
            f = [130.8, 110.0, 98.0, 110.0][(k // 8) % 4]
            m = int(2.8 * SR); tt = np.arange(m) / SR
            note = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 1.4) * np.minimum(1, tt * 20)
            i = int(t * SR); out[i:i + m] += note[:max(0, n - i)] * 0.6
        t += step; k += 1
    fade = int(1.0 * SR); out[-fade:] *= np.linspace(1, 0, fade)
    return out


# ---------- timeline ----------
def build_timeline(spec, voice_path, words_path, gap=0.32, tail=1.0):
    words = json.load(open(words_path)); audio = load_audio(voice_path)
    counts = [len(s["text"].split()) for s in spec["scenes"]]
    idx, scene_words = 0, []
    for c in counts:
        scene_words.append(words[idx:idx + c]); idx += c
    cuts = []
    for i in range(len(scene_words) - 1):
        a = scene_words[i][-1]; b = scene_words[i + 1][0]
        cuts.append(((a["s"] + a["d"]) + b["s"]) / 2)
    bounds = [0.0] + cuts + [len(audio) / SR]
    segs, scenes = [], []
    for i, sw in enumerate(scene_words):
        segs.append(audio[int(bounds[i] * SR):int(bounds[i + 1] * SR)])
        if i < len(scene_words) - 1:
            segs.append(np.zeros(int(gap * SR), np.float32))
        shift = i * gap
        start = 0.0 if i == 0 else bounds[i] + shift - gap * 0.35
        toks = spec["scenes"][i]["text"].split()
        scenes.append({**spec["scenes"][i], "start": start,
                       "words": [{"w": tok, "s": w["s"] + shift, "e": w["s"] + w["d"] + shift} for tok, w in zip(toks, sw)]})
    voice = np.concatenate(segs + [np.zeros(int(tail * SR), np.float32)])
    total = len(voice) / SR
    for i, sc in enumerate(scenes):
        sc["end"] = scenes[i + 1]["start"] if i + 1 < len(scenes) else total
    return scenes, voice, total


def render(spec, scenes, voice, total, visuals, out_path, sfx_events=()):
    grain, _keep = make_grain()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.select_font_face(FONT); ctx.set_font_size(104)
    for sc in scenes:
        sc["chunks"] = chunk_scene_words(ctx, sc["words"], 104)
        sc["hl"] = [h.lower() for h in sc.get("hl", [])]
    nframes = int(total * FPS)
    # audio mix
    music = synth_music(total)
    mix = voice.copy()
    mix[:len(music)] += music[:len(mix)] * 0.10
    pops = []
    p = synth_pop()
    for tsec in sfx_events:
        i = int(tsec * SR); seg = mix[i:i + len(p)]; seg += p[:len(seg)] * 0.18
    mix /= max(1e-6, np.abs(mix).max()) / 0.89
    wav = out_path.replace(".mp4", ".f32")
    mix.astype(np.float32).tofile(wav)
    proc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y",
                             "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", wav,
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out_path],
                            stdin=subprocess.PIPE)
    for f in range(nframes):
        t = f / FPS
        sc = next(s for s in scenes if s["start"] <= t < s["end"] or s is scenes[-1])
        lt = t - sc["start"]
        ctx.save()
        visuals[sc["visual"]](ctx, t, lt, sc)
        ctx.restore()
        # captions
        for ci, ch in enumerate(sc["chunks"]):
            end_t = sc["chunks"][ci + 1][0]["s"] if ci + 1 < len(sc["chunks"]) else sc["end"]
            draw_caption(ctx, ch, t, end_t, sc["hl"])
        ctx.set_source_surface(grain, 0, 0); ctx.paint()
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close(); proc.wait()
    return out_path
