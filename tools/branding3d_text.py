"""Adds the channel name/tagline to the 3D renders -> branding/except-me/avatar.png + banner.png (normal Python)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "branding", "tryhard-toby")
FONT = os.path.join(ROOT, "assets", "fonts", "LilitaOne-Regular.ttf")
YELLOW, WHITE, INK = (255, 210, 63), (255, 255, 255), (28, 20, 40)


def outlined(im, xy, text, size, fill, stroke=None, anchor="mm", shadow=True):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size)
    sw = stroke or max(4, size // 9)
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((xy[0] + size * 0.05, xy[1] + size * 0.07), text, font=f, fill=(0, 0, 0, 150), anchor=anchor,
                                stroke_width=sw, stroke_fill=(0, 0, 0, 150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size * 0.04)))
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=INK)
    return d.textlength(text, font=f)


def banner():
    im = Image.open(os.path.join(D, "raw_banner.png")).convert("RGBA").resize((2560, 1440), Image.LANCZOS)
    # safe area 507..2053 x 508..931 ; hero stands on the left of it, text on the right
    cx = 1420
    f = ImageFont.truetype(FONT, 172)
    w1 = ImageDraw.Draw(im).textlength("TRYHARD ", font=f); w2 = ImageDraw.Draw(im).textlength("TOBY", font=f)
    x0 = cx - (w1 + w2) / 2
    outlined(im, (x0, 640), "TRYHARD ", 172, WHITE, anchor="lm")
    outlined(im, (x0 + w1, 640), "TOBY", 172, YELLOW, anchor="lm")
    outlined(im, (cx, 800), "Everyone's out partying. Except me.", 66, WHITE, anchor="mm")
    outlined(im, (cx, 880), "New story every day", 54, YELLOW, anchor="mm")
    im.convert("RGB").save(os.path.join(D, "banner.png"), optimize=True)


def avatar():
    im = Image.open(os.path.join(D, "raw_avatar.png")).convert("RGB").resize((800, 800), Image.LANCZOS)
    im.save(os.path.join(D, "avatar.png"), optimize=True)


if __name__ == "__main__":
    avatar(); banner()
