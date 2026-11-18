"""Three new avatar options for the history channel (clay). -> branding/options/*.png + sheet"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "engine"))
from branding import clay_frame, FONTS
from kit import *
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(ROOT, "branding", "options"); os.makedirs(OUT, exist_ok=True)
PAPER = make_backdrop('#F3E3C3', '#E2C38F', 41)
MARBLE = rgb('#EEE8DC'); MARBLE_D = rgb('#C9C0B0')
CX, CY = 540, 960


def crop(img):
    return img.crop((0, CY - 540, 1080, CY + 540)).resize((800, 800), Image.LANCZOS)


def bust(F):
    """A: generic Greek/Roman marble bust wearing sunglasses + headphones (past meets now)."""
    F.add([P(circle(CX, CY, 520), rgb('#F07A3A'), R=120)], 1)
    F.add([P(ellipse(CX, CY + 430, 330, 190), MARBLE_D, R=120, gloss=0.2),
           P(rrect(CX - 70, CY + 120, 140, 230, 40), MARBLE, R=60)], 2)
    F.add([P(ellipse(CX, CY + 400, 300, 150), MARBLE, R=110, gloss=0.25)], 3)
    # head + hair curls
    F.add([P(ellipse(CX, CY - 40, 175, 215), MARBLE, R=150, gloss=0.3)], 4)
    curls = [P(circle(CX + math.cos(a) * 165, CY - 95 + math.sin(a) * 150, 52), MARBLE_D * 0.5 + MARBLE * 0.5, R=46, gloss=0.2)
             for a in [math.radians(d) for d in range(190, 355, 22)]]
    F.add(curls, 5)
    # face: nose + smirk (carved)
    F.add([P(ellipse(CX, CY + 15, 26, 46), MARBLE, R=30, stack=True, k=0.6),
           P(line([(CX - 45, CY + 105), (CX + 10, CY + 115), (CX + 55, CY + 95)], 13), MARBLE_D * 0.7, R=4, stack=True, carve=True)], 6)
    # sunglasses
    F.add([P(rrect(CX - 160, CY - 75, 145, 92, 30), INKC, R=30, gloss=0.95),
           P(rrect(CX + 15, CY - 75, 145, 92, 30), INKC, R=30, gloss=0.95),
           P(line([(CX - 18, CY - 50), (CX + 18, CY - 50)], 16), INKC, R=8)], 7)
    # headphones
    band = [(CX + math.cos(a) * 215, CY - 60 + math.sin(a) * 235) for a in [math.radians(180 + i * 4.5) for i in range(41)]]
    F.add([P(line(band, 42), rgb('#2F7F7A'), R=20, gloss=0.4)], 8)
    F.add([P(rrect(CX - 255, CY - 120, 95, 175, 40), rgb('#2F7F7A'), R=44, gloss=0.4),
           P(rrect(CX + 160, CY - 120, 95, 175, 40), rgb('#2F7F7A'), R=44, gloss=0.4)], 9)


def scroll_phone(F):
    """B: an old scroll rolling out of a smartphone screen (history -> your phone)."""
    F.add([P(circle(CX, CY, 520), rgb('#2F57B5'), R=120)], 1)
    F.add([P(rrect(CX - 190, CY - 230, 380, 640, 60), INKC, R=50, gloss=0.6)], 2)
    F.add([P(rrect(CX - 160, CY - 190, 320, 560, 36), rgb('#7FD3E8'), R=24, gloss=0.5)], 3)
    paper = rgb('#F2DDB0')
    F.add([P(poly([(CX - 120, CY + 120), (CX + 120, CY + 120), (CX + 150, CY - 330), (CX - 150, CY - 330)]), paper, R=40, gloss=0.15)], 4)
    lines = [P(line([(CX - 100 + i * 4, CY - 260 + i * 70), (CX + 100 - i * 4, CY - 260 + i * 70)], 14), rgb('#9A6236'), R=4, stack=True, carve=True) for i in range(5)]
    F.add(lines, 5)
    F.add([P(rrect(CX - 190, CY - 380, 380, 80, 40), paper * 0.92, R=44, gloss=0.2),
           P(circle(CX - 205, CY - 340, 34), WOOD, R=30), P(circle(CX + 205, CY - 340, 34), WOOD, R=30)], 6)
    F.add([P(circle(CX, CY + 345, 18), rgb('#3A3A44'), R=10, stack=True, carve=True)], 7)


def medal(F):
    """C: first-place medal with a laurel ('History Did It First')."""
    F.add([P(circle(CX, CY, 520), rgb('#C8463A'), R=120)], 1)
    F.add([P(poly([(CX - 230, CY - 470), (CX - 110, CY - 470), (CX + 40, CY - 120), (CX - 80, CY - 120)]), rgb('#2F57B5'), R=40),
           P(poly([(CX + 230, CY - 470), (CX + 110, CY - 470), (CX - 40, CY - 120), (CX + 80, CY - 120)]), rgb('#22356F'), R=40)], 2)
    F.add([P(circle(CX, CY + 90, 290), GOLD, R=110, gloss=0.6)], 3)
    F.add([P(circle(CX, CY + 90, 215), GOLD * 0.88, R=40, stack=True, carve=True)], 4)
    leaves = []
    for side in (-1, 1):
        for i in range(7):
            a = math.radians(115 + i * 20) if side < 0 else math.radians(65 - i * 20)
            x, y = CX + math.cos(a) * 180, CY + 90 + math.sin(a) * 180
            leaves.append(P(ellipse(x, y, 30, 14, rot=a + math.pi / 2), rgb('#4E9A55'), R=14, stack=True, k=0.6))
    F.add(leaves, 5)
    F.add([P(text(CX, CY + 95, 190, "1ST"), GOLD * 1.05, R=24, stack=True, k=0.6, gloss=0.5)], 6)


def circ(img, size):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).ellipse([0, 0, img.width, img.height], fill=255)
    bg = Image.new("RGB", img.size, (255, 255, 255)); bg.paste(img, (0, 0), m)
    return bg.resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    opts = [("A", "bust", bust, "A  Marble bust w/ shades"), ("B", "scroll-phone", scroll_phone, "B  Scroll out of a phone"),
            ("C", "medal", medal, "C  First-place medal")]
    sheet = Image.new("RGB", (1260, 620), (255, 255, 255)); d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(os.path.join(FONTS, "LilitaOne-Regular.ttf"), 34)
    for i, (k, slug, fn, label) in enumerate(opts):
        img = crop(clay_frame(fn, PAPER))
        img.save(os.path.join(OUT, f"avatar-{k}-{slug}.png"))
        x = 30 + i * 410
        sheet.paste(circ(img, 360), (x, 30))
        sheet.paste(circ(img, 88), (x + 136, 420))      # real size in the Shorts feed
        d.text((x + 10, 540), label, font=f, fill=(40, 30, 30))
        print("ok", k)
    sheet.save(os.path.join(OUT, "sheet.png"))
