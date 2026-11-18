"""Channel branding: avatar (800x800) and banner (2560x1440) for both channels.

    KOKORO_PYTHON=... python tools/branding.py        -> branding/<channel>/{avatar,banner}.png

YouTube banner safe area (visible on all devices): centre 1546 x 423 px.
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "engine"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from kit import *            # clay renderer, props, Frame, Camera
from clay import W, H, IW, IH, upscale, add_grain

FONTS = os.path.join(ROOT, "assets", "fonts")
OUT = os.path.join(ROOT, "branding")
BW, BH = 2560, 1440
SAFE = (BW - 1546) // 2, (BH - 423) // 2, (BW + 1546) // 2, (BH + 423) // 2


def to_img(arr):
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))


def clay_frame(build, backdrop, u=3):
    F = Frame(u)
    build(F)
    img = composite(F.items, Camera(540, 960, 1.0), backdrop, u, 1.0)
    return to_img(add_grain(upscale(img), u, 0.018))


# ------------------------------------------------------------------ Déjà History (clay)
PAPER_TOP, PAPER_BOT = '#EFD9B0', '#C9965E'
TEAL, RUST, SAND = rgb('#2F7F7A'), rgb('#C8463A'), rgb('#D9A55A')
GLASS = rgb('#DCEBEA')


def hourglass(F, cx, cy, s=1.0, gid=10):
    h = 520 * s; w = 330 * s; cap = 52 * s
    top, bot = cy - h / 2, cy + h / 2
    # wooden posts
    F.add([P(line([(cx - w / 2 - 10 * s, top), (cx - w / 2 - 10 * s, bot)], 30 * s), WOOD_D, R=14 * s),
           P(line([(cx + w / 2 + 10 * s, top), (cx + w / 2 + 10 * s, bot)], 30 * s), WOOD_D, R=14 * s)], gid)
    # glass bulbs
    F.add([P(poly([(cx - w / 2, top + cap), (cx + w / 2, top + cap), (cx + 18 * s, cy), (cx - 18 * s, cy)]), GLASS, R=60 * s, gloss=0.8),
           P(poly([(cx - 18 * s, cy), (cx + 18 * s, cy), (cx + w / 2, bot - cap), (cx - w / 2, bot - cap)]), GLASS, R=60 * s, gloss=0.8)], gid + 1)
    # sand: top remainder, falling stream, pile
    F.add([P(poly([(cx - w * 0.30, top + cap + 95 * s), (cx + w * 0.30, top + cap + 95 * s), (cx + 14 * s, cy - 10 * s), (cx - 14 * s, cy - 10 * s)]), SAND, R=30 * s, stack=True, k=0.5),
           P(line([(cx, cy - 6 * s), (cx, bot - cap - 70 * s)], 9 * s), SAND, R=4 * s, stack=True, k=0.5),
           P(poly([(cx - w * 0.44, bot - cap - 6 * s), (cx + w * 0.44, bot - cap - 6 * s), (cx + 40 * s, bot - cap - 120 * s), (cx - 40 * s, bot - cap - 120 * s)]), SAND, R=40 * s, stack=True, k=0.5)], gid + 2)
    # caps
    F.add([P(rrect(cx - w / 2 - 50 * s, top - 6 * s, w + 100 * s, cap, 18 * s), WOOD, R=24 * s),
           P(rrect(cx - w / 2 - 50 * s, bot - cap + 6 * s, w + 100 * s, cap, 18 * s), WOOD, R=24 * s)], gid + 3)


def loop_arrow(F, cx, cy, r, s=1.0, gid=30, col=RUST):
    a0, a1 = math.radians(-50), math.radians(235)
    pts = [(cx + r * math.cos(a0 + (a1 - a0) * i / 40), cy + r * math.sin(a0 + (a1 - a0) * i / 40)) for i in range(41)]
    ex, ey = pts[-1]
    tang = a1 + math.pi / 2
    head = [(ex + math.cos(tang) * 70 * s, ey + math.sin(tang) * 70 * s),
            (ex + math.cos(tang + 2.4) * 60 * s, ey + math.sin(tang + 2.4) * 60 * s),
            (ex + math.cos(tang - 2.4) * 60 * s, ey + math.sin(tang - 2.4) * 60 * s)]
    F.add([P(line(pts, 46 * s), col, R=22 * s, gloss=0.3), P(poly(head), col, R=26 * s, gloss=0.3)], gid)


def hist_avatar():
    from avatar_options import bust, crop, PAPER
    return crop(clay_frame(bust, PAPER))


def deja_avatar():
    bd = make_backdrop(PAPER_TOP, PAPER_BOT, 31)
    def build(F):
        F.add([P(circle(540, 960, 500), TEAL, R=120)], 1)
        loop_arrow(F, 540, 960, 395, 1.0)
        hourglass(F, 540, 960, 0.95)
    img = clay_frame(build, bd)
    return img.crop((0, 420, 1080, 1500)).resize((800, 800), Image.LANCZOS)


def deja_banner():
    # Flat paper colour so the clay title can be cut out cleanly (title render minus empty render = alpha)
    flat = np.ones((IH, IW, 3), np.float32) * rgb('#E2C38F')
    def title(F):
        F.add([P(text(540, 880, 190, "DÉJÀ"), RUST, R=20, gloss=0.25)], 1)
        F.add([P(text(540, 1075, 190, "HISTORY"), TEAL, R=20, gloss=0.25)], 2)
    a = np.asarray(clay_frame(title, flat, u=5)).astype(np.float32) / 255
    b = np.asarray(clay_frame(lambda F: None, flat, u=5)).astype(np.float32) / 255
    alpha = np.clip(np.abs(a - b).max(-1) * 6, 0, 1)
    ys, xs = np.nonzero(alpha > 0.02)
    y0, y1, x0, x1 = ys.min() - 10, ys.max() + 10, xs.min() - 10, xs.max() + 10
    rgba = np.dstack([a[y0:y1, x0:x1], alpha[y0:y1, x0:x1]])
    title_img = Image.fromarray((rgba * 255).astype(np.uint8), "RGBA")
    # banner background: warm paper with gentle mottling + vignette
    t = np.linspace(0, 1, BH)[:, None, None]
    bg = rgb(PAPER_TOP) * (1 - t) + rgb(PAPER_BOT) * t
    rs = np.random.RandomState(4)
    mott = np.array(Image.fromarray((rs.rand(90, 160) * 255).astype(np.uint8)).resize((BW, BH), Image.BICUBIC)) / 255.0
    yy, xx = np.mgrid[0:BH, 0:BW]
    vig = 1 - 0.25 * np.clip(((xx - BW / 2) / (BW * 0.6)) ** 2 + ((yy - BH / 2) / (BH * 0.7)) ** 2, 0, 1)
    bg = np.repeat(bg, BW, axis=1) * (0.96 + 0.06 * mott[..., None]) * vig[..., None]
    banner = to_img(bg).convert("RGBA")
    # layout inside the safe area: emblem | title, tagline below
    th = 300
    title_img = title_img.resize((int(title_img.width * th / title_img.height), th), Image.LANCZOS)
    emb_size = 300
    gap = 50
    total = emb_size + gap + title_img.width
    x = (BW - total) // 2
    ytop = (BH - th) // 2 - 40
    emb = deja_avatar().resize((emb_size, emb_size), Image.LANCZOS)
    em = Image.new("L", emb.size, 0); ImageDraw.Draw(em).ellipse([4, 4, emb_size - 4, emb_size - 4], fill=255)
    banner.paste(emb, (x, ytop), em.filter(ImageFilter.GaussianBlur(2)))
    banner.alpha_composite(title_img, (x + emb_size + gap, ytop))
    d = ImageDraw.Draw(banner)
    f = ImageFont.truetype(os.path.join(FONTS, "LilitaOne-Regular.ttf"), 56)
    tag = "Old stories. Today's lessons. New Short every day."
    tw = d.textlength(tag, font=f)
    d.text(((BW - tw) / 2, ytop + th + 30), tag, font=f, fill=(70, 46, 32))
    return banner.convert("RGB")


def hist_banner():
    # Flat paper colour so the clay title can be cut out cleanly (title render minus empty render = alpha)
    flat = np.ones((IH, IW, 3), np.float32) * rgb('#E2C38F')
    def title(F):
        F.add([P(text(540, 880, 175, "HISTORY"), rgb('#E0662C'), R=20, gloss=0.25)], 1)
        F.add([P(text(540, 1060, 135, "DID IT FIRST"), TEAL, R=18, gloss=0.25)], 2)
    a = np.asarray(clay_frame(title, flat, u=5)).astype(np.float32) / 255
    b = np.asarray(clay_frame(lambda F: None, flat, u=5)).astype(np.float32) / 255
    alpha = np.clip(np.abs(a - b).max(-1) * 6, 0, 1)
    ys, xs = np.nonzero(alpha > 0.02)
    y0, y1, x0, x1 = ys.min() - 10, ys.max() + 10, xs.min() - 10, xs.max() + 10
    rgba = np.dstack([a[y0:y1, x0:x1], alpha[y0:y1, x0:x1]])
    title_img = Image.fromarray((rgba * 255).astype(np.uint8), "RGBA")
    # banner background: warm paper with gentle mottling + vignette
    t = np.linspace(0, 1, BH)[:, None, None]
    bg = rgb(PAPER_TOP) * (1 - t) + rgb(PAPER_BOT) * t
    rs = np.random.RandomState(4)
    mott = np.array(Image.fromarray((rs.rand(90, 160) * 255).astype(np.uint8)).resize((BW, BH), Image.BICUBIC)) / 255.0
    yy, xx = np.mgrid[0:BH, 0:BW]
    vig = 1 - 0.25 * np.clip(((xx - BW / 2) / (BW * 0.6)) ** 2 + ((yy - BH / 2) / (BH * 0.7)) ** 2, 0, 1)
    bg = np.repeat(bg, BW, axis=1) * (0.96 + 0.06 * mott[..., None]) * vig[..., None]
    banner = to_img(bg).convert("RGBA")
    # layout inside the safe area: emblem | title, tagline below
    th = 300
    title_img = title_img.resize((int(title_img.width * th / title_img.height), th), Image.LANCZOS)
    emb_size = 300
    gap = 50
    total = emb_size + gap + title_img.width
    x = (BW - total) // 2
    ytop = (BH - th) // 2 - 40
    emb = hist_avatar().resize((emb_size, emb_size), Image.LANCZOS)
    em = Image.new("L", emb.size, 0); ImageDraw.Draw(em).ellipse([4, 4, emb_size - 4, emb_size - 4], fill=255)
    banner.paste(emb, (x, ytop), em.filter(ImageFilter.GaussianBlur(2)))
    banner.alpha_composite(title_img, (x + emb_size + gap, ytop))
    d = ImageDraw.Draw(banner)
    f = ImageFont.truetype(os.path.join(FONTS, "LilitaOne-Regular.ttf"), 56)
    tag = "Today's trends? History did it first. New Short daily."
    tw = d.textlength(tag, font=f)
    d.text(((BW - tw) / 2, ytop + th + 30), tag, font=f, fill=(70, 46, 32))
    return banner.convert("RGB")



# ------------------------------------------------------------------ Pixel Explains (pixel80s)
NEON = dict(night=(11, 10, 31), deep=(29, 24, 70), purple=(106, 63, 181), cyan=(63, 193, 240),
            pink=(255, 79, 163), yellow=(255, 210, 63), white=(255, 255, 255), orange=(255, 138, 61), grey=(90, 95, 115))
PX = 6


def crt(img):
    a = np.asarray(img).astype(np.float32) / 255
    lum = a.mean(-1, keepdims=True)
    glow = np.asarray(Image.fromarray((np.clip(a * (lum > 0.55), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255
    a = a + glow * 0.45
    rows = (np.arange(a.shape[0]) % PX) >= PX - 2
    a[rows] *= 0.74
    return to_img(a)


def stars(d, w, h, n, seed):
    rs = np.random.RandomState(seed)
    for _ in range(n):
        x, y = rs.randint(0, w), rs.randint(0, h)
        c = NEON['white'] if rs.rand() < 0.6 else NEON['cyan']
        d.point((x, y), fill=c)


def gradient(w, h, top, bot):
    t = np.linspace(0, 1, h)[:, None, None]
    g = np.array(top) * (1 - t) + np.array(bot) * t
    # banded like an 80s console
    g = (g // 12) * 12
    return Image.fromarray(np.repeat(g, w, axis=1).astype(np.uint8))


def magnifier(d, cx, cy, r):
    """Pixel magnifying glass with a neon '!' – 'we look closer and explain'."""
    d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], fill=NEON['yellow'])
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NEON['deep'])
    d.ellipse([cx - r + 5, cy - r + 5, cx - r + 14, cy - r + 14], fill=NEON['cyan'])
    # handle
    for i in range(12):
        x = cx + int((r + 2 + i * 2) * 0.72); y = cy + int((r + 2 + i * 2) * 0.72)
        d.rectangle([x - 4, y - 4, x + 4, y + 4], fill=NEON['pink'])
    # "!" inside
    d.rectangle([cx - 4, cy - r + 12, cx + 4, cy + 6], fill=NEON['yellow'])
    d.rectangle([cx - 4, cy + 13, cx + 4, cy + 21], fill=NEON['yellow'])


def pixel_avatar():
    w = h = 134
    img = gradient(w, h, NEON['deep'], NEON['night'])
    d = ImageDraw.Draw(img)
    stars(d, w, h, 40, 2)
    magnifier(d, 62, 62, 32)
    big = img.resize((w * PX, h * PX), Image.NEAREST)
    return crt(big).crop((2, 2, 802, 802))


def pixel_banner():
    w, h = BW // PX + 1, BH // PX
    img = gradient(w, h, NEON['deep'], NEON['night'])
    d = ImageDraw.Draw(img)
    stars(d, w, h, 260, 7)
    # neon horizon grid (synthwave floor) below the safe area
    hz = h // 2 + 44
    for i in range(0, w, 16):
        d.line([(w // 2 + (i - w // 2) * 0.25, hz), (i, h)], fill=NEON['purple'])
    for j in range(6):
        y = hz + int((j / 6) ** 1.8 * (h - hz))
        d.line([(0, y), (w, y)], fill=NEON['purple'])
    f_big = ImageFont.truetype(os.path.join(FONTS, "PressStart2P-Regular.ttf"), 16)
    f_small = ImageFont.truetype(os.path.join(FONTS, "PressStart2P-Regular.ttf"), 8)
    title = "PIXEL EXPLAINS"
    tw = d.textlength(title, font=f_big)
    tx, ty = (w - tw) / 2, h // 2 - 20
    d.text((tx + 2, ty + 2), title, font=f_big, fill=NEON['pink'])
    d.text((tx, ty), title, font=f_big, fill=NEON['yellow'])
    for k, (tag, col) in enumerate((("WHAT EVERYONE'S TALKING ABOUT", NEON['cyan']), ("- EXPLAINED -", NEON['pink']))):
        sw = d.textlength(tag, font=f_small)
        d.text(((w - sw) / 2, ty + 28 + k * 14), tag, font=f_small, fill=col)
    big = img.resize((w * PX, h * PX), Image.NEAREST).crop((0, 0, BW, BH))
    return crt(big)


if __name__ == "__main__":
    for ch, fns in (("history-did-it-first", (hist_avatar, hist_banner)), ("pixel-explains", (pixel_avatar, pixel_banner))):
        os.makedirs(os.path.join(OUT, ch), exist_ok=True)
        fns[0]().save(os.path.join(OUT, ch, "avatar.png"))
        fns[1]().save(os.path.join(OUT, ch, "banner.png"))
        print("wrote", ch)
