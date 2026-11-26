"""Animation QA for roblox3d clips – finds the glitches Marcus hates (26 Nov 2026):
figures walking through each other or through walls, and arms/legs that disappear.
No rendering: steps the scene through time and checks the geometry the camera can see.

    /home/claude/bvenv/bin/python engine3d/qa3d.py CLIP [--step 0.25] [--depth 0.25]

Needs CLIP/build/timeline.json (studio3d.py --prepare). Prints one line per problem span:
  12.25-13.00 s  CLIP-THROUGH  Jay_armR <-> Toby_torso      (two figures inside each other)
  20.50-21.00 s  WALL          Toby_legL <-> wall_back       (figure inside a wall)
  30.00-30.25 s  MISSING-LIMB  Dancer_armL hidden/flat/inside torso
Exit code 1 if anything is found. Touching (hand on shoulder) is fine; only real overlap deeper than --depth counts.
"""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
import blox
from render3d import load_scenes

PARTS = ("_torso", "_head", "_armL", "_armR", "_legL", "_legR")
LIMBS = ("_armL", "_armR", "_legL", "_legR")


def aabb(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])


def overlap_depth(a, b):
    (a0, a1), (b0, b1) = a, b
    return min(min(a1[i], b1[i]) - max(a0[i], b0[i]) for i in range(3))


def in_view(sc, cam, o):
    lo, hi = aabb(o)
    p = world_to_camera_view(sc, cam, (lo + hi) / 2)
    return p.z > 0 and -0.05 <= p.x <= 1.05 and -0.05 <= p.y <= 1.05


def visible(o):
    x = o
    while x is not None:
        if x.hide_render:
            return False
        x = x.parent
    return all(abs(s) > 1e-3 for s in o.matrix_world.to_scale())


def main():
    a = sys.argv[1:]
    clip = os.path.abspath(a[0])
    opt = lambda k, d: float(a[a.index(k) + 1]) if k in a else d
    step, depth = opt("--step", 0.25), opt("--depth", 0.25)
    tl = json.load(open(os.path.join(clip, "build", "timeline.json")))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    blox.setup_render("draft", 20, 1, tl.get("fps3d", 12))
    S = blox.Stage(tl)
    mod = load_scenes(clip)
    mod.build(S)
    sc = bpy.context.scene
    objs = [o for o in sc.objects if o.type == "MESH"]
    parts = [o for o in objs if o.name.endswith(PARTS)]
    walls = [o for o in objs if o.name.split(".")[0].startswith("wall")]
    owner = lambda o: o.name.rsplit("_", 1)[0]
    torso_of = {owner(o): o for o in parts if o.name.endswith("_torso")}
    hits = {}
    t = 0.0
    while t < tl["total"]:
        mod.frame(S, t)
        dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        cam = sc.camera
        vis = [o for o in parts if visible(o) and in_view(sc, cam, o)]
        boxes = {o.name: aabb(o) for o in vis}
        # 1) figure through figure, 2) figure through wall
        pairs = [(p, q, "CLIP-THROUGH") for i, p in enumerate(vis) for q in vis[i + 1:] if owner(p) != owner(q)]
        pairs += [(p, w, "WALL") for p in vis for w in walls if visible(w)]
        for p, q, kind in pairs:
            bq = boxes.get(q.name) or aabb(q)
            if overlap_depth(boxes[p.name], bq) < depth:
                continue
            # exact check: shrink-free triangle overlap in world space, or one fully inside the other
            tp, tq = (BVHTree.FromPolygons([tuple(x.matrix_world @ v.co) for v in x.data.vertices],
                                           [tuple(f.vertices) for f in x.data.polygons]) for x in (p, q))
            inside = all(bq[0][i] <= boxes[p.name][0][i] and boxes[p.name][1][i] <= bq[1][i] for i in range(3))
            if tp.overlap(tq) or inside:
                hits.setdefault((kind, p.name, q.name), []).append(t)
        # 3) missing limb: torso on screen but a limb hidden, flattened or swallowed by the torso
        for who, tor in torso_of.items():
            if tor not in vis:
                continue
            tb = boxes[tor.name]
            for suf in LIMBS:
                limb = bpy.data.objects.get(who + suf)
                if limb is None:
                    continue
                lb = aabb(limb)
                swallowed = all(tb[0][i] - 0.05 <= lb[0][i] and lb[1][i] <= tb[1][i] + 0.05 for i in range(3))
                if not visible(limb) or swallowed:
                    hits.setdefault(("MISSING-LIMB", limb.name, "hidden/flat/inside torso"), []).append(t)
        t = round(t + step, 4)
    if not hits:
        print("[qa3d] OK – no clipping, wall or missing-limb problems found.")
        return 0
    rows = []
    for (kind, p, q), ts in hits.items():
        start = prev = ts[0]
        for x in ts[1:] + [None]:
            if x is None or x - prev > step * 1.5:
                rows.append((start, prev + step, kind, p, q)); start = x
            prev = x if x is not None else prev
    for s, e, kind, p, q in sorted(rows):
        print(f"{s:6.2f}-{e:6.2f} s  {kind:13s} {p} <-> {q}" if kind != "MISSING-LIMB" else f"{s:6.2f}-{e:6.2f} s  {kind:13s} {p} {q}")
    print(f"[qa3d] {len(rows)} problem spans")
    return 1


if __name__ == "__main__":
    sys.exit(main())
