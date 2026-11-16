"""Visual styles. The same scene pieces can be rendered in different looks.

  clay      – modelling clay / stop-motion (default, see clay.py)
  pixel80s  – 80s games console: chunky pixels, limited neon palette, ordered dithering, CRT scanlines + glow

Select per clip in script.json:  "style": "pixel80s"
"""
import numpy as np
from scipy import ndimage as ndi
from clay import IW, IH, W, H, SCREEN_CAM, piece_mask, composite, upscale, add_grain, rgb

STYLES = ("clay", "pixel80s")

# Recommended caption font / size per style (script.json can override)
CAPTION = {
    "clay": ("Lilita One", 100),
    "pixel80s": ("Press Start 2P", 52),
}

# ---------- pixel80s ----------
PIX = 6                                  # one "console pixel" = 6x6 output pixels  -> 180x320 grid
GW, GH = W // PIX, H // PIX
NEON80 = np.array([rgb(h) for h in (
    "#0B0A1F", "#1D1846", "#3A2A7A", "#6A3FB5",   # night blues/purples
    "#2B6CD9", "#3FC1F0", "#B8F2FF", "#FFFFFF",   # cyan/sky
    "#FF4FA3", "#FF2E4C", "#FF8A3D", "#FFD23F",   # neon pink / red / orange / yellow
    "#3BD16F", "#1E7A4C", "#8A5A3C", "#5A5F73",   # greens, brown, grey
)], np.float32)
BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16 - 0.5


def flat(items, cam, backdrop):
    """Paint pieces as flat colours (no clay shading)."""
    C = backdrop.copy()
    for p, jit in items:
        pc = SCREEN_CAM if p.screen else cam
        m = piece_mask(p, pc, jit)
        if not (m > 0.5).any(): continue
        C[m > 0.5] = p.color
    return C


def pixelate(img, palette=NEON80, dither=0.09):
    """img: (IH, IW, 3) -> (H, W, 3) retro console frame."""
    f = IW // GW   # = 3
    small = img[:GH * f, :GW * f].reshape(GH, f, GW, f, 3).mean(axis=(1, 3))
    th = np.tile(BAYER4, (GH // 4 + 1, GW // 4 + 1))[:GH, :GW, None]
    small = small + th * dither
    d = ((small[:, :, None, :] - palette[None, None]) ** 2).sum(-1)
    q = palette[d.argmin(-1)]
    big = np.repeat(np.repeat(q, PIX, 0), PIX, 1)
    # CRT: glow around bright pixels, scanlines, vignette
    lum = big.mean(-1, keepdims=True)
    glow = ndi.gaussian_filter(big * (lum > 0.6), (6, 6, 0)) * 0.35
    out = big + glow
    rows = (np.arange(H) % PIX) >= PIX - 2
    out[rows] *= 0.72
    yy, xx = np.mgrid[0:H, 0:W]
    v = ((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2
    out *= (1 - 0.4 * np.clip(v, 0, 1) ** 1.5)[..., None]
    return np.clip(out, 0, 1)


def render(style, items, cam, backdrop, u, flicker=1.0):
    """Returns a full-resolution float RGB frame (H, W, 3)."""
    if style == "pixel80s":
        return pixelate(flat(items, cam, backdrop))
    img = composite(items, cam, backdrop, u, flicker)
    return add_grain(upscale(img), u)


def clean_gradient(top, bottom, stars=0, seed=1):
    """Smooth backdrop for flat styles like pixel80s (no paper mottling). stars>0 sprinkles pixel stars."""
    t = np.linspace(0, 1, IH)[:, None, None]
    c = rgb(top) * (1 - t) + rgb(bottom) * t
    c = np.repeat(c, IW, axis=1).astype(np.float32)
    if stars:
        rs = np.random.RandomState(seed)
        ys, xs = rs.randint(0, int(IH * 0.75), stars), rs.randint(0, IW, stars)
        for y, x in zip(ys, xs):
            c[y:y + 3, x:x + 3] = 1.0
    return c
