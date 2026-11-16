"""Toolkit imported by every clip's scenes.py:  from kit import *
Gives you the clay renderer, all props, easing helpers and the Frame collector.
"""
import math, random
import numpy as np
import engine as E
from clay import *
from props import *
from styles import clean_gradient


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def eout(x):
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3

def keyed(t, keys, f=ease):
    """Interpolate between (time, value) keyframes."""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * f((t - t0) / max(1e-6, t1 - t0))
    return keys[-1][1]

def pop(lt, t0, dur=0.35):
    """0 before t0, springy overshoot to 1 after."""
    return E.pop(lt, t0, dur)

def wt(sc, word, default=0.0):
    """Local time (seconds from scene start) when `word` is spoken in scene sc."""
    for w in sc["words"]:
        if w["w"].strip(",.?!:").lower() == word.lower():
            return w["s"] - sc["start"]
    return default


class Frame:
    """Collects clay pieces for one stop-motion frame. Each group (gid) gets its own tiny jitter."""
    def __init__(self, u):
        self.u = u; self.items = []
    def add(self, pieces, gid, amp=1.5):
        r = random.Random(self.u * 7919 + gid)
        j = (r.uniform(-amp, amp), r.uniform(-amp, amp))
        self.items += [(p, j) for p in pieces]
