"""Clay / stop-motion renderer for CLIPS.
Each object is a 'piece' (a cairo path) that becomes a lump of modelling clay:
its mask -> distance field -> rounded height -> lit with soft light, fingerprints,
contact shadows and ambient occlusion. Animated 'on twos' (12 unique fps) with jitter.
"""
import math, random, subprocess
import numpy as np
import cairo
from scipy import ndimage as ndi
from PIL import Image

W, H = 1080, 1920          # output
SC = 0.5                   # internal render scale
IW, IH = int(W * SC), int(H * SC)
OUT_FPS, UNIQUE_FPS = 24, 12


def rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


class Piece:
    __slots__ = ("draw", "color", "R", "k", "stack", "z", "gloss", "carve", "clay", "screen")
    def __init__(self, draw, color, R=30, k=1.0, stack=False, z=0.0, gloss=0.12, carve=False, clay=True, screen=False):
        self.draw, self.color, self.R, self.k = draw, color, R, k
        self.stack, self.z, self.gloss, self.carve, self.clay = stack, z, gloss, carve, clay
        self.screen = screen


class Camera:
    def __init__(self, cx=540, cy=960, zoom=1.0):
        self.cx, self.cy, self.zoom = cx, cy, zoom
    def apply(self, ctx, jit=(0, 0)):
        ctx.scale(SC, SC)
        ctx.translate(W / 2 + jit[0], H / 2 + jit[1])
        ctx.scale(self.zoom, self.zoom)
        ctx.translate(-self.cx, -self.cy)


SCREEN_CAM = Camera()

# ---------- noise (fingerprints / lumps) ----------
_rs = np.random.RandomState(11)
NOISE_LOW = ndi.gaussian_filter(_rs.randn(IH + 64, IW + 64), 9); NOISE_LOW /= NOISE_LOW.std()
NOISE_MID = ndi.gaussian_filter(_rs.randn(IH + 64, IW + 64), 3); NOISE_MID /= NOISE_MID.std()
NOISE_FINE = ndi.gaussian_filter(_rs.randn(IH + 64, IW + 64), 1.0); NOISE_FINE /= NOISE_FINE.std()
GRAIN = _rs.randn(IH * 2, IW * 2).astype(np.float32)

_mask_surf = cairo.ImageSurface(cairo.FORMAT_A8, IW, IH)


def piece_mask(piece, cam, jit):
    ctx = cairo.Context(_mask_surf)
    ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.paint(); ctx.set_operator(cairo.OPERATOR_OVER)
    cam.apply(ctx, jit)
    ctx.set_source_rgba(0, 0, 0, 1)
    piece.draw(ctx)
    _mask_surf.flush()
    stride = _mask_surf.get_stride()
    a = np.ndarray((IH, stride), np.uint8, _mask_surf.get_data())[:, :IW]
    return a.astype(np.float32) / 255.0


def composite(pieces, cam, backdrop, u, light_flicker=1.0):
    """pieces: list of (Piece, jitter_xy). Returns float RGB (IH, IW, 3)."""
    C = backdrop.copy()
    Hh = np.zeros((IH, IW), np.float32)
    clay = np.zeros((IH, IW), np.float32)
    gloss = np.full((IH, IW), 0.05, np.float32)
    for p, jit in pieces:
        pc = SCREEN_CAM if p.screen else cam
        m = piece_mask(p, pc, jit)
        ys, xs = np.nonzero(m > 0.02)
        if len(ys) == 0: continue
        y0, y1 = max(0, ys.min() - 3), min(IH, ys.max() + 4)
        x0, x1 = max(0, xs.min() - 3), min(IW, xs.max() + 4)
        mc = m[y0:y1, x0:x1]
        inside = mc > 0.5
        R = max(1.5, p.R * pc.zoom * SC)
        d = ndi.distance_transform_edt(inside)
        dd = np.minimum(d, R)
        dome = np.sqrt(np.maximum(0, R * R - (R - dd) ** 2)) * p.k
        Hc = Hh[y0:y1, x0:x1]
        base = Hc if p.stack else p.z
        h = base - dome * 0.6 if p.carve else base + dome
        Hh[y0:y1, x0:x1] = np.where(inside, h, Hc)
        a = mc[..., None]
        C[y0:y1, x0:x1] = C[y0:y1, x0:x1] * (1 - a) + p.color * a
        if p.clay:
            clay[y0:y1, x0:x1] = np.maximum(clay[y0:y1, x0:x1], mc)
        gloss[y0:y1, x0:x1] = np.where(inside, p.gloss, gloss[y0:y1, x0:x1])

    # fingerprints & lumps: noise shifts slightly every unique frame (boil)
    r = random.Random(u)
    ox, oy = r.randint(0, 6), r.randint(0, 6)
    sl = (slice(oy, oy + IH), slice(ox, ox + IW))
    bump = (1.6 * NOISE_LOW[sl] + 0.55 * NOISE_MID[sl] + 0.22 * NOISE_FINE[sl]) * clay
    Hs = ndi.gaussian_filter(Hh, 0.9) + bump

    gy, gx = np.gradient(Hs)
    n = np.dstack([-gx, -gy, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([-0.42, -0.72, 0.86], np.float32); L /= np.linalg.norm(L)
    ndl = n @ L
    diff = np.clip((ndl + 0.25) / 1.25, 0, 1)
    Hv = L + np.array([0, 0, 1], np.float32); Hv /= np.linalg.norm(Hv)
    spec = np.clip(n @ Hv, 0, 1) ** 28 * gloss
    ao = np.clip((ndi.gaussian_filter(Hh, 9) - Hh) / 22, 0, 1)
    sh_src = ndi.shift(Hh, (10, 7), order=0, mode='nearest')
    shadow = np.clip((ndi.gaussian_filter(sh_src, 5) - Hh - 2) / 16, 0, 1) * 0.5

    lit = C * ((0.40 + 0.72 * diff) * (1 - 0.5 * ao) * (1 - shadow))[..., None] + spec[..., None] * 0.9
    lit *= light_flicker
    lit *= np.array([1.03, 1.0, 0.95], np.float32)     # warm studio light
    # vignette
    yy, xx = np.mgrid[0:IH, 0:IW]
    v = ((xx - IW / 2) / (IW * 0.75)) ** 2 + ((yy - IH / 2) / (IH * 0.7)) ** 2
    lit *= (1 - 0.35 * np.clip(v, 0, 1))[..., None]
    return np.clip(lit, 0, 1)


def make_backdrop(top='#7FCBD6', bottom='#1F6F8F', seed=5):
    """Painted card backdrop with brush mottling and paper texture."""
    rs = np.random.RandomState(seed)
    t = np.linspace(0, 1, IH)[:, None, None]
    c = rgb(top) * (1 - t) + rgb(bottom) * t
    mott = ndi.gaussian_filter(rs.randn(IH, IW), 22); mott /= mott.std()
    paper = ndi.gaussian_filter(rs.randn(IH, IW), 0.8); paper /= paper.std()
    c = c * (1 + 0.05 * mott[..., None] + 0.015 * paper[..., None])
    # soft painted light rays
    yy, xx = np.mgrid[0:IH, 0:IW]
    for x0, w in [(90, 40), (230, 55), (380, 35), (470, 50)]:
        xr = x0 + (yy) * 0.18
        c += (0.07 * np.exp(-((xx - xr) / w) ** 2) * (1 - yy / IH))[..., None]
    return np.clip(c, 0, 1).astype(np.float32)


def upscale(img):
    im = Image.fromarray((img * 255).astype(np.uint8))
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255


def add_grain(img, u, amt=0.025):
    r = random.Random(u)
    ox, oy = r.randint(0, IW), r.randint(0, IH)
    g = GRAIN[oy:oy + IH, ox:ox + IW]
    g = np.kron(g, np.ones((2, 2), np.float32))
    return np.clip(img + g[..., None] * amt, 0, 1)
