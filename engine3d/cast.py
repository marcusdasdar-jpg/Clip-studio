"""The fixed cast of the channel – SAME look in every video (Marcus, 24 Nov 2026).

    from cast import *
    toby = Toby()                 # the hero / narrator ("I"): mustard beanie, green hoodie, deadpan
    jay = Jay()                   # best friend: orange shirt, cap, slightly darker skin, always up for a party
    dj = Dancer()                 # background NPC who is ALWAYS dancing somewhere in the background
    ...
    dj.dance(t)                   # call every frame; place him with dj.at(x, y, yaw) in each set
Only generic shapes – no copied avatars, no emotes from real games.
"""
import math
from blox import Blox

GREEN, GREEN_D, MUSTARD = "#2F7A47", "#24613A", "#E0A526"


def Toby(name="toby", face="neutral", **kw):
    """THE hero. Never change his look: mustard beanie + pompom, brown hair, green hoodie with white stripe, grey pants."""
    return Blox(name, skin="light", shirt=GREEN, pants="#8D8F96", shoes="#F5F5F5", arms=GREEN,
                hat=("beanie", MUSTARD, MUSTARD), hair=("short", "#5A3A22"),
                extras=[("stripe", "#FFFFFF"), ("hands",), ("hood", GREEN_D)], face=face, **kw)


def Jay(name="jay", face="grin", **kw):
    """Toby's best friend: party guy. Orange shirt, backwards-feel red cap, darker skin."""
    return Blox(name, skin="brown", shirt="#F07D1A", pants="#2B3A67", shoes="#FFFFFF", arms="#F07D1A",
                hat=("cap", "#D8262A"), hair=("short", "#1E140E"),
                extras=[("hands",), ("stripe", "#FFD34A")], face=face, **kw)


class _Dancer:
    def __init__(self, name="dancer", **kw):
        self.c = Blox(name, skin="dark", shirt="#7B2FF7", pants="#1F1B3A", shoes="#39FF88", arms="#7B2FF7",
                      hair=("curly", "#140C08"), extras=[("hands",), ("headphones", "#1E1E1E", "#39FF88"),
                                                         ("glasses", "#111111"), ("stripe", "#39FF88")], face="happy", **kw)
        self.root = self.c.root

    def at(self, x, y, yaw=0, z=0.0):
        self.c.at(x, y, yaw, z); return self

    def dance(self, t, style=None, speed=1.0, amt=1.0):
        """A loop of generic moves (arm pumps, side steps, shoulder shimmy, robot) that changes every 4 beats.
        ~120 bpm. Always in rhythm, always happy."""
        b = t * 2.0 * speed                      # beats
        k = int(b // 4) % 4 if style is None else style
        ph = b % 1.0
        s = math.sin(ph * 2 * math.pi); c = math.cos(ph * 2 * math.pi)
        bob = abs(s) * 0.25 * amt
        if k == 0:      # arm pump to the sky
            self.c.pose(armL=(150 + 25 * s, 25), armR=(150 - 25 * s, 25), legL=8 * s, legR=-8 * s,
                        head=(0, -10 + 8 * c, 6 * s), bob=bob, twist=10 * s)
        elif k == 1:    # side step + point
            self.c.pose(armL=(40, 70 + 20 * s), armR=(90 + 60 * max(0, s), -10), legL=14 * s, legR=14 * s,
                        head=(20 * s, 0, 0), bob=bob, twist=-15 * s, lean=4 * c)
        elif k == 2:    # shoulder shimmy
            self.c.pose(armL=(30 + 15 * s, 30), armR=(30 - 15 * s, 30), head=(0, 0, 12 * s), bob=0.1 * abs(c),
                        twist=20 * s, squash=1 - 0.04 * abs(s))
        else:           # robot
            st = round(s * 2) / 2
            self.c.pose(armL=(90, 0 if st > 0 else 40), armR=(90 if st <= 0 else 0, 30), head=(25 * st, 0, 0),
                        twist=30 * st, bob=0.05)
        self.c.face("happy" if int(b) % 8 else "grin")
        return self


def Dancer(name="dancer", **kw):
    """The background NPC who is always dancing: dark skin, purple top, neon-green shoes, headphones, sunglasses."""
    return _Dancer(name, **kw)
