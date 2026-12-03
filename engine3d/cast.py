"""The fixed cast of the channel – SAME look in every video (Marcus, 24 Nov 2026).

    from cast import *
    toby = Toby()                 # the hero / narrator ("I"): mustard beanie, green hoodie, deadpan
    jay = Jay()                   # best friend: orange shirt, cap, slightly darker skin, always up for a party
    dj = Dancer()                 # background NPC who is ALWAYS dancing somewhere in the background
    ...
    dj.dance(t)                   # call every frame; place him with dj.at(x, y, yaw) in each set
    dance(fig, t)                 # any figure copies the Dancer's moves
    Townie(i)                     # generic crowd member #i (same look for the same i)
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
        dance(self.c, t, style, speed, amt)
        return self


def dance(c, t, style=None, speed=1.0, amt=1.0, faces=("happy", "grin")):
    """The Dancer's moves on ANY Blox figure (e.g. a character copying the Dancer: dance(judge, t))."""
    b = t * 2.0 * speed                      # beats
    k = int(b // 4) % 4 if style is None else style
    ph = b % 1.0
    s = math.sin(ph * 2 * math.pi); co = math.cos(ph * 2 * math.pi)
    bob = abs(s) * 0.25 * amt
    if k == 0:      # arm pump to the sky
        c.pose(armL=(150 + 25 * s, 25), armR=(150 - 25 * s, 25), legL=8 * s, legR=-8 * s,
               head=(0, -10 + 8 * co, 6 * s), bob=bob, twist=10 * s)
    elif k == 1:    # side step + point
        c.pose(armL=(40, 70 + 20 * s), armR=(90 + 60 * max(0, s), -10), legL=14 * s, legR=14 * s,
               head=(20 * s, 0, 0), bob=bob, twist=-15 * s, lean=4 * co)
    elif k == 2:    # shoulder shimmy
        c.pose(armL=(30 + 15 * s, 30), armR=(30 - 15 * s, 30), head=(0, 0, 12 * s), bob=0.1 * abs(co),
               twist=20 * s, squash=1 - 0.04 * abs(s))
    else:           # robot
        st = round(s * 2) / 2
        c.pose(armL=(90, 0 if st > 0 else 40), armR=(90 if st <= 0 else 0, 30), head=(25 * st, 0, 0),
               twist=30 * st, bob=0.05)
    if faces: c.face(faces[0] if int(b) % 8 else faces[1])
    return c


def Dancer(name="dancer", **kw):
    """The background NPC who is always dancing: dark skin, purple top, neon-green shoes, headphones, sunglasses."""
    return _Dancer(name, **kw)


# ---- generic townspeople (party crowds etc.). Same i -> same look, so crowds stay consistent between shots.
_SHIRTS = ("#E8463A", "#3B82F6", "#F2C230", "#22B573", "#F25CA2", "#8E5CF2", "#FF8A3D", "#2EC4D6", "#FFFFFF", "#5A6B8C")
_PANTS = ("#2B3A67", "#3A3A3A", "#6B4E3A", "#1F5F8B", "#4A4A6A", "#7A2E2E")
_HAIR = (("short", "#2A1A10"), ("long", "#8B4A2B"), ("spiky", "#1E140E"), ("ponytail", "#D9A441"), ("curly", "#3A2414"),
         ("bun", "#5A3A22"), ("pigtails", "#1E140E"), ("short", "#C9772E"))
_SKIN = ("light", "tan", "brown", "dark", "light", "tan")


def Townie(i, name=None, party=True, **kw):
    """Generic townsperson #i (no copied avatars). party=True gives some of them party hats / glow necklaces."""
    hair = _HAIR[i % len(_HAIR)]
    extras = [("hands",)]
    hat = None
    if party and i % 3 == 0: hat = ("party", ("#FF5A5A", "#5AC8FF", "#FFD34A", "#7CE07C")[i % 4], "#FFFFFF")
    elif i % 5 == 2: hat = ("cap", ("#22B573", "#3B82F6", "#E8463A")[i % 3])
    if party and i % 2 == 1: extras.append(("glow", ("#39FF88", "#FF4FD8", "#4FD8FF")[i % 3]))
    if i % 4 == 2: extras.append(("stripe", "#FFFFFF"))
    sh = _SHIRTS[(i * 3) % len(_SHIRTS)]
    return Blox(name or f"townie{i}", skin=_SKIN[i % len(_SKIN)], shirt=sh, pants=_PANTS[i % len(_PANTS)],
                shoes=("#FFFFFF", "#222222", "#E8463A")[i % 3], arms=sh, hair=hair, hat=hat, extras=extras,
                face=("happy", "grin")[i % 2], **kw)


def Sister(name="sister", face="laugh", pajamas=False, scale=0.8, **kw):
    """Toby's little sister (first-flake, 3 Dec 2026): small, tan skin, brown pigtails.
    Day: bright yellow raincoat. Night: pink pyjamas. Generic shapes only."""
    if pajamas:
        return Blox(name, skin="tan", shirt="#F29BC0", pants="#F29BC0", shoes="#FFFFFF", arms="#F29BC0",
                    hair=("pigtails", "#5A3A22"), extras=[("hands",), ("stripe", "#FFFFFF")], face=face, scale=scale, **kw)
    return Blox(name, skin="tan", shirt="#F2C14E", pants="#2F4A7A", shoes="#F2C14E", arms="#F2C14E",
                hair=("pigtails", "#5A3A22"), extras=[("hands",), ("placket", "#E0A93A")], face=face, scale=scale, **kw)
