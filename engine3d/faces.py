"""Draw the face decals (RGBA 512x512) for blocky characters: eyes, brows, mouth per expression.
Simple, readable at phone size, generic (not copied from any game's face catalogue)."""
import os
from PIL import Image, ImageDraw

S = 512
INK = (24, 20, 22, 255)
WHITE = (255, 255, 255, 255)
RED = (190, 40, 50, 255)
TEAR = (90, 170, 255, 255)
PINK = (255, 120, 140, 160)
TONGUE = (236, 104, 128, 255)
TONGUE_D = (190, 62, 88, 255)


def _eyes(d, kind="dot", y=225, gap=100):
    for sx in (-1, 1):
        x = S / 2 + sx * gap
        if kind == "dot":
            d.rounded_rectangle([x - 30, y - 46, x + 30, y + 46], 28, fill=INK)
            d.ellipse([x - 14, y - 34, x + 6, y - 14], fill=WHITE)
        elif kind == "big":
            d.ellipse([x - 44, y - 56, x + 44, y + 56], fill=INK)
            d.ellipse([x - 18, y - 32, x + 2, y - 12], fill=WHITE)
        elif kind == "happy":   # closed ^ ^
            d.arc([x - 40, y - 26, x + 40, y + 44], 200, 340, fill=INK, width=20)
        elif kind == "flat":    # sleepy / smug lids
            d.rounded_rectangle([x - 36, y - 8, x + 36, y + 16], 10, fill=INK)
        elif kind == "half":
            d.chord([x - 24, y - 34, x + 24, y + 34], 0, 180, fill=INK)
        elif kind == "wink":    # left (viewer's left) eye open, right eye closed arc
            if sx < 0:
                d.rounded_rectangle([x - 30, y - 46, x + 30, y + 46], 28, fill=INK)
                d.ellipse([x - 14, y - 34, x + 6, y - 14], fill=WHITE)
            else:
                d.arc([x - 40, y - 26, x + 40, y + 44], 200, 340, fill=INK, width=20)
        elif kind == "oneeye":  # viewer's left eye open, right eye shut (flat lid) - one-eye peek
            if sx < 0:
                d.rounded_rectangle([x - 30, y - 46, x + 30, y + 46], 28, fill=INK)
                d.ellipse([x - 14, y - 34, x + 6, y - 14], fill=WHITE)
            else:
                d.rounded_rectangle([x - 36, y - 8, x + 36, y + 16], 10, fill=INK)
        elif kind == "side":    # both pupils slid to the viewer's right (side-eye, deadpan)
            d.rounded_rectangle([x - 30, y - 40, x + 30, y + 40], 26, fill=WHITE, outline=INK, width=10)
            d.rounded_rectangle([x + 2, y - 28, x + 26, y + 28], 12, fill=INK)
        elif kind == "sideL":   # mirror of "side": both pupils slid to the viewer's LEFT (christmas-pickle, 13 Dec 2026)
            d.rounded_rectangle([x - 30, y - 40, x + 30, y + 40], 26, fill=WHITE, outline=INK, width=10)
            d.rounded_rectangle([x - 26, y - 28, x - 2, y + 28], 12, fill=INK)
        elif kind == "heart":
            d.polygon([(x, y + 30), (x - 32, y - 2), (x - 18, y - 26), (x, y - 12), (x + 18, y - 26), (x + 32, y - 2)], fill=RED)


def _brows(d, kind="none", y=140, gap=100):
    for sx in (-1, 1):
        x = S / 2 + sx * gap
        if kind == "none": continue
        if kind == "angry":      # inner ends down
            d.line([(x - 34 * sx, y - 14), (x + 22 * sx, y + 16)], fill=INK, width=20)
        elif kind == "sad":      # inner ends up
            d.line([(x - 34 * sx, y + 10), (x + 22 * sx, y - 16)], fill=INK, width=18)
        elif kind == "up":
            d.arc([x - 34, y - 30, x + 34, y + 10], 200, 340, fill=INK, width=18)
        elif kind == "flat":
            d.line([(x - 30, y), (x + 30, y)], fill=INK, width=18)
        elif kind == "smug":
            dy = -14 if sx > 0 else 6
            d.line([(x - 30, y + dy), (x + 30, y + dy - 4)], fill=INK, width=18)


def _mouth(d, kind="line", y=365):
    cx = S / 2
    if kind == "line":
        d.rounded_rectangle([cx - 56, y - 9, cx + 56, y + 9], 8, fill=INK)
    elif kind == "smile":
        d.arc([cx - 70, y - 70, cx + 70, y + 30], 20, 160, fill=INK, width=19)
    elif kind == "grin":
        d.chord([cx - 80, y - 60, cx + 80, y + 50], 0, 180, fill=INK)
        d.chord([cx - 60, y - 40, cx + 60, y + 10], 0, 180, fill=WHITE)
    elif kind == "frown":
        d.arc([cx - 60, y - 10, cx + 60, y + 70], 200, 340, fill=INK, width=19)
    elif kind == "open":
        d.ellipse([cx - 40, y - 34, cx + 40, y + 40], fill=INK)
        d.ellipse([cx - 22, y + 6, cx + 22, y + 34], fill=RED)
    elif kind == "o":
        d.ellipse([cx - 26, y - 26, cx + 26, y + 30], fill=INK)
    elif kind == "teeth":
        d.rounded_rectangle([cx - 66, y - 22, cx + 66, y + 22], 10, fill=INK)
        d.rounded_rectangle([cx - 56, y - 14, cx + 56, y + 2], 4, fill=WHITE)
    elif kind == "smirk":
        d.arc([cx - 60, y - 50, cx + 70, y + 20], 20, 100, fill=INK, width=19)
        d.line([(cx - 60, y - 10), (cx + 10, y + 12)], fill=INK, width=19)
    elif kind == "yawn":     # big tall open mouth
        d.ellipse([cx - 50, y - 70, cx + 50, y + 60], fill=INK)
        d.ellipse([cx - 30, y + 0, cx + 30, y + 48], fill=RED)
    elif kind == "tongue":   # 3 Dec 2026 (first-flake): open mouth, tongue hanging out over the lower lip
        d.rounded_rectangle([cx - 58, y - 30, cx + 58, y + 22], 22, fill=INK)
        d.rounded_rectangle([cx - 40, y - 6, cx + 40, y + 92], 38, fill=TONGUE)
        d.line([(cx, y + 8), (cx, y + 62)], fill=TONGUE_D, width=8)
    elif kind == "wavy":
        pts = [(cx - 60 + i * 15, y + (8 if i % 2 else -8)) for i in range(9)]
        d.line(pts, fill=INK, width=11, joint="curve")


FACES = {
    "neutral": ("dot", "flat", "line"),
    "happy": ("happy", "up", "smile"),
    "grin": ("dot", "up", "grin"),
    "sad": ("dot", "sad", "frown"),
    "angry": ("dot", "angry", "teeth"),
    "determined": ("dot", "angry", "line"),
    "shocked": ("big", "up", "open"),
    "smug": ("flat", "smug", "smirk"),
    "worried": ("dot", "sad", "wavy"),
    "sleepy": ("flat", "none", "o"),
    "talk": ("dot", "flat", "open"),
    "cry": ("happy", "sad", "open"),
    "love": ("heart", "up", "smile"),
    "wink": ("wink", "smug", "smile"),
    # 1 Dec 2026 (air-mattress): puffed cheeks for blowing, sleep variants, one-eye peek, laugh, curious
    "puff": ("dot", "flat", "o"),
    "sleeppuff": ("flat", "none", "o"),
    "yawn": ("flat", "up", "yawn"),
    "oneeye": ("oneeye", "flat", "line"),
    "laugh": ("happy", "up", "open"),
    "curious": ("dot", "up", "o"),
    # 2 Dec 2026 (closet-shove): deadpan side-eye (eyes slide sideways)
    "sideeye": ("side", "flat", "line"),
    # 3 Dec 2026 (first-flake): deadpan tongue out (flat lids, flat brows, tongue over the lip)
    "tongue": ("flat", "flat", "tongue"),
    # 13 Dec 2026 (christmas-pickle): Grandma's knowing eye-line - side-eye + knowing smirk (pupils to viewer's right / left)
    "knowing": ("side", "smug", "smirk"),
    "knowingL": ("sideL", "smug", "smirk"),
}
CHEEKS = ("puff", "sleeppuff")   # round cheek bulges (soft skin shading + outline arc), never a red face


def draw(expr):
    eyes, brows, mouth = FACES[expr]
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if expr in CHEEKS:
        for sx in (-1, 1):
            cx = S / 2 + sx * 150
            d.ellipse([cx - 92, 262, cx + 92, 446], fill=(255, 196, 170, 120))
            d.arc([cx - 92, 262, cx + 92, 446], 300 if sx > 0 else 120, 60 if sx > 0 else 240, fill=INK, width=12)
    if expr in ("love", "happy", "grin", "wink", "laugh"):
        for sx in (-1, 1):
            d.ellipse([S / 2 + sx * 150 - 34, 290, S / 2 + sx * 150 + 34, 330], fill=PINK)
    _eyes(d, eyes); _brows(d, brows); _mouth(d, mouth)
    if expr == "cry":
        for sx in (-1, 1):
            d.rounded_rectangle([S / 2 + sx * 78 - 10, 262, S / 2 + sx * 78 + 10, 420], 10, fill=TEAR)
    return im


def draw_all(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for e in FACES:
        draw(e).save(os.path.join(out_dir, e + ".png"))


if __name__ == "__main__":
    draw_all(os.path.join(os.path.dirname(os.path.abspath(__file__)), "faces"))
