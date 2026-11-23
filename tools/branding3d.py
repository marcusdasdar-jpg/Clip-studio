"""3D branding for the new Roblox-style channel "Except Me" (avatar 800x800 + banner 2560x1440).
Run with Blender's Python:   /home/claude/bvenv/bin/python tools/branding3d.py [avatar|banner|both]
Raw renders -> branding/except-me/raw_*.png ; text is added by tools/branding3d_text.py (normal Python)."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "engine3d"))
import bpy
from blox import *

OUT = os.path.join(ROOT, "branding", "except-me"); os.makedirs(OUT, exist_ok=True)
GREEN, GREEN_D, MUSTARD = "#2F7A47", "#24613A", "#E0A526"


def hero(face="neutral"):
    return Blox("hero", skin="light", shirt=GREEN, pants="#8D8F96", shoes="#F5F5F5", arms=GREEN,
                hat=("beanie", MUSTARD, MUSTARD), hair=("short", "#5A3A22"),
                extras=[("stripe", "#FFFFFF"), ("hands",), ("hood", GREEN_D)], face=face)


def base(res, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_render("final", 100, samples, 24)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    for look in ("AgX - Punchy", "AgX - High Contrast", "AgX - Medium High Contrast"):
        try:
            sc.view_settings.look = look; break
        except Exception:
            pass
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam); sc.camera = cam
    return sc, cam


def aim(cam, pos, target, lens):
    pos = Vector(pos); cam.location = pos
    cam.rotation_euler = (Vector(target) - pos).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens


def avatar():
    sc, cam = base((800, 800), 48)
    lighting("day", 1.1)
    box((60, 1, 60), (0, 6, 10), "#1E8BEA", 0.0)                 # bright blue backdrop
    floor((60, 60), (0, 0, 0), "#2E8FD6")
    h = hero("neutral")
    h.at(0, 0, 0).pose(armL=(80, -38), armR=(72, -42), head=(6, 3, 4))     # arms crossed, deadpan
    area_light((-5, -9, 9), (0, 0, 4.8), 1100, 6, "#FFFFFF")
    area_light((6, -4, 7), (0, 0, 4.8), 400, 4, "#FFE2B8")
    aim(cam, (0.5, -8.2, 5.15), (0, 0, 4.55), 78)
    sc.render.filepath = os.path.join(OUT, "raw_avatar.png")
    bpy.ops.render.render(write_still=True)


def banner():
    sc, cam = base((2560, 1440), 40)
    sc.render.resolution_percentage = 60
    lighting("warm", 1.0)
    box((140, 1, 50), (0, 14, 20), "#7E5BEF", 0.0)               # party wall
    floor((140, 60), (0, 0, 0), "planks")
    string_lights((-40, 12, 15), (40, 12, 15), n=40, sag=2.0)
    import random
    rs = random.Random(5)
    cols = ["#FF5A5A", "#FFD34A", "#5AC8FF", "#7CE07C", "#C77DFF", "#FF9F45"]
    for i, x in enumerate(range(-44, 46, 3)):                       # bunting
        cone(0.9, 0.0, 1.6, (x, 13.3, 12.6), cols[i % 6], verts=3, rot=(math.pi / 2, 0, math.pi))
    shirts = ["#E77FA8", "#3B6FB6", "#F6D04D", "#C0392B", "#9B5DE5", "#F07D1A", "#4CC9F0", "#E85D75", "#7CE07C", "#FFD34A",
              "#5A7BD8", "#FF6B6B", "#2EC4B6", "#B5179E", "#F4A261", "#90BE6D"]
    hairs = ["ponytail", "short", "pigtails", "spiky", "curly", "short", "bun", "long", "short", "spiky", "curly", "long", "bun", "short", "pigtails", "spiky"]
    skins = ["tan", "light", "brown", "dark", "light", "tan", "brown", "light", "dark", "tan", "light", "brown", "tan", "light", "dark", "light"]
    spots = [(-30, 7), (-24, 3.5), (-19, 8), (-14.5, 4), (-11, 9), (-8.5, 1.5), (-1, 9.5), (3, 7), (7, 3), (11, 8.5),
             (15, 4), (19, 8), (23, 3.5), (27, 7.5), (31, 4), (35, 8)]
    for i, (x, y) in enumerate(spots):
        c = Blox(f"p{i}", skin=skins[i], shirt=shirts[i], pants="#2B2D42", shoes="#F5F5F5", arms=shirts[i],
                 hair=(hairs[i], ["#2A1A10", "#8B4A2B", "#F2C94C", "#C1502E", "#5A3A22"][i % 5]),
                 hat=("party", cols[i % 6], "#FFFFFF"), extras=[("hands",)], face=["grin", "happy", "love", "grin"][i % 4])
        up = 145 + 20 * rs.random()
        c.at(x, y, rs.uniform(-25, 25)).pose(armL=(up, 20 + 15 * rs.random()), armR=(up - 25 * rs.random(), 20 + 15 * rs.random()),
                                             head=(0, -14, rs.uniform(-10, 10)), bob=0.5 * rs.random(), lean=-7)
    for i in range(220):                                            # confetti in the air
        box((0.22, 0.05, 0.36), (rs.uniform(-40, 40), rs.uniform(-8, 10), rs.uniform(4, 22)), cols[i % 6], 0.0,
            rot=(rs.uniform(0, 6.3), rs.uniform(0, 6.3), rs.uniform(0, 6.3)))
    # ...except me.
    h = hero("neutral")
    h.at(-5.0, -4.5, 4).pose(armL=(80, -38), armR=(72, -42), head=(0, 0, 0))
    area_light((-5, -16, 10), (-5, -4, 4), 1600, 8, "#FFFFFF")
    aim(cam, (0, -27, 5.6), (0, 2, 5.4), 40)
    sc.render.filepath = os.path.join(OUT, "raw_banner.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    what = sys.argv[-1] if sys.argv[-1] in ("avatar", "banner") else "both"
    if what in ("avatar", "both"): avatar()
    if what in ("banner", "both"): banner()
