"""Render the 3D frames of a roblox3d clip with Blender (bpy). Needs Python 3.11 + `pip install bpy`.

    python engine3d/render3d.py CLIP --part 1/6            # final frames, chunk 1 of 6 -> CLIP/build/frames/f00000.png ...
    python engine3d/render3d.py CLIP --stills 0 0.5 2 10   # quick draft stills -> CLIP/build/stills_raw/t<sec>.png
Options: --quality final|draft  --res 50  --samples N
    python engine3d/render3d.py CLIP --dry                 # run frame() on every final frame without rendering (do this before every push)
CLIP/build/timeline.json must exist (python engine3d/studio3d.py CLIP --prepare).
"""
import sys, os, json, math, time, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import blox


def load_scenes(clip):
    spec = importlib.util.spec_from_file_location("scenes3d", os.path.join(clip, "scenes3d.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def main():
    a = sys.argv[1:]
    clip = os.path.abspath(a[0])
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    tl = json.load(open(os.path.join(clip, "build", "timeline.json")))
    fps = tl.get("fps3d", 12)
    stills = None
    if "--stills" in a:
        stills = []
        for x in a[a.index("--stills") + 1:]:
            if x.startswith("--"): break
            stills.append(float(x))
    quality = opt("--quality", "draft" if stills else "final")
    res = int(opt("--res", 40 if quality == "draft" else tl.get("res3d", 50)))
    samples = opt("--samples"); samples = int(samples) if samples else (4 if quality == "draft" else tl.get("samples3d", 10))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    blox.setup_render(quality, res, samples, fps)
    S = blox.Stage(tl)
    mod = load_scenes(clip)
    mod.build(S)

    if stills:
        out = os.path.join(clip, "build", "stills_raw"); os.makedirs(out, exist_ok=True)
        todo = [(t, os.path.join(out, f"t{t:05.2f}.png")) for t in stills]
    else:
        k, n = (int(x) for x in opt("--part", "1/1").split("/"))
        nf = int(math.ceil(tl["total"] * fps))
        lo, hi = (k - 1) * nf // n, k * nf // n
        out = os.path.join(clip, "build", "frames"); os.makedirs(out, exist_ok=True)
        todo = [(f / fps, os.path.join(out, f"f{f:05d}.png")) for f in range(lo, hi)]
    sc = bpy.context.scene
    t0 = time.time()
    if "--dry-part" in a:                    # one CI part, fresh process: its first frames must work
        k, n = (int(x) for x in opt("--dry-part").split("/"))
        nf = int(math.ceil(tl["total"] * fps)); lo = (k - 1) * nf // n
        for f in range(lo, min(lo + 3, nf)):
            mod.frame(S, f / fps)
        print(f"[render3d] dry part {k}/{n} OK", flush=True)
        return
    if "--dry" in a:                         # pre-push check: run frame() on EVERY final frame, no rendering
        import subprocess
        nf = int(math.ceil(tl["total"] * fps))
        parts = int(opt("--parts", 8))       # CI renders in parts that each start from a FRESH scene
        for k in range(1, parts + 1):
            r = subprocess.run([sys.executable, os.path.abspath(__file__), clip, "--dry-part", f"{k}/{parts}"],
                               capture_output=True, text=True)
            if r.returncode != 0:
                print(r.stdout[-1500:], r.stderr[-3000:], flush=True)
                sys.exit(f"[render3d] dry FAILED at the start of part {k}/{parts}")
        print(f"[render3d] dry: all {parts} part starts OK on a fresh scene", flush=True)
        for f in range(nf):
            mod.frame(S, f / fps)
        print(f"[render3d] dry run OK: frame() ran on all {nf} frames", flush=True)
        return
    for i, (t, path) in enumerate(todo):
        mod.frame(S, t)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        if i % 10 == 0:
            print(f"[render3d] {i + 1}/{len(todo)}  t={t:.2f}s  avg {(time.time() - t0) / (i + 1):.1f}s/frame", flush=True)
    print(f"[render3d] done {len(todo)} frames in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
