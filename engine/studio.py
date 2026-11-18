"""CLIPS studio – renders one clip folder into a finished MP4.

    python engine/studio.py clips/historie/statue-of-liberty            # full render
    python engine/studio.py clips/historie/statue-of-liberty --preview 2.0 9.5 30   # stills

A clip folder contains:
  script.json  – the manuscript (Agent 1)
  scenes.py    – the animation (Agent 2). Must define either
                   SCENES = {beat_name: fn(F, t, lt, sc, D) -> (Camera, backdrop_key)}
                 or
                   frame(F, t, scenes, i, sc, lt, D) -> (Camera, backdrop_key)
                 plus BACKDROPS() -> {key: backdrop array}
                 and optionally sfx(scenes, add, lib) for custom sound effects.
Visual style: "style" in script.json (clay | pixel80s), or --style to try another look.
Output: <clip>/out/<slug>.mp4 (+ voice cache in <clip>/build/)
"""
import sys, os, json, math, random, subprocess, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import cairo
from scipy import ndimage as ndi
import engine as E
from clay import *
from kit import Frame
import styles

WHIP = 0.17


DEFAULT_VOICE = "kokoro:am_puck"   # the channel voice (chosen by Marcus 16 Nov 2026)
DEFAULT_SPEED = 1.08


def ensure_voice(clip, spec):
    """Generate (and cache) the voice-over + word timings, then remove TTS pauses."""
    b = os.path.join(clip, "build"); os.makedirs(b, exist_ok=True)
    wav, js = os.path.join(b, "voice_t.wav"), os.path.join(b, "voice_t.json")
    stamp = os.path.join(b, "voice.stamp")
    voice = spec.get("voice", DEFAULT_VOICE)
    key = json.dumps([voice, spec.get("rate"), spec.get("pitch"), spec.get("speed"), [s["text"] for s in spec["scenes"]]])
    if os.path.exists(wav) and os.path.exists(stamp) and open(stamp).read() == key:
        return wav, js
    full = " ".join(s["text"] for s in spec["scenes"])
    raw_json = os.path.join(b, "voice.json")
    if voice.startswith("kokoro:"):
        raw = os.path.join(b, "voice.wav")
        kpy = os.environ.get("KOKORO_PYTHON", sys.executable)   # Python that has `kokoro` installed
        subprocess.run([kpy, os.path.join(HERE, "tts_kokoro.py"), full, voice.split(":", 1)[1], raw, raw_json,
                        str(spec.get("speed", DEFAULT_SPEED))], check=True)
    else:   # Microsoft edge-tts voice, e.g. en-US-RogerNeural (older clips)
        raw = os.path.join(b, "voice.mp3")
        subprocess.run([sys.executable, os.path.join(HERE, "tts.py"), full, voice, raw, raw_json,
                        spec.get("rate", "+0%"), spec.get("pitch", "+0Hz")], check=True)
    words = [w["w"] for w in json.load(open(raw_json))]
    toks = full.split()
    if len(words) != len(toks):
        for i, (a, c) in enumerate(zip(words, toks)):
            if a.lower() != c.strip(",.?!:;\"'").lower():
                raise SystemExit(f"Word timing mismatch at word {i}: voice heard {a!r}, script has {c!r}. "
                                 f"Rephrase (avoid digits, symbols, hyphens). Voice: {len(words)} words, script: {len(toks)}.")
        raise SystemExit(f"Word timing mismatch: voice has {len(words)} words, script has {len(toks)}.")
    subprocess.run([sys.executable, os.path.join(HERE, "tighten.py"), raw, raw_json,
                    wav, js, str(spec.get("max_pause", 0.12))], check=True)
    open(stamp, "w").write(key)
    return wav, js


def load_scenes(clip):
    spec = importlib.util.spec_from_file_location("scenes", os.path.join(clip, "scenes.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def whip(img, dx):
    if abs(dx) < 2: return img
    out = np.zeros_like(img); n = 6
    for k in range(n):
        s = int(dx * (k + 1) / n)
        sh = np.roll(img, s, axis=1)
        if s > 0: sh[:, :s] = img[:, :1]
        elif s < 0: sh[:, s:] = img[:, -1:]
        out += sh
    return out / n


# One high-quality encode. YouTube re-encodes everything, so the upload must be clean:
# - pixel80s: 6-px pixel grid -> nearest-neighbour x4/3 = exact 8-px pixels at 1440x2560 (YouTube also gives
#   1440p uploads its better VP9/AV1 encode), CRF 16, tuned for flat animation.
# - clay: CRF 19 keeps the clay grain and fingerprints instead of turning them into blocks.
# Capped at 10-12 Mbit/s (YouTube's own 1080p/1440p recommendation) so files stay ~50-70 MB.
VENC = {
    "pixel80s": ["-vf", "scale=1440:2560:flags=neighbor", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                 "-tune", "animation", "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-g", "48"],
    "clay": ["-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-g", "48"],
}


def render_clip(clip, preview=None, style=None):
    clip = os.path.abspath(clip)
    spec = json.load(open(os.path.join(clip, "script.json")))
    style = style or spec.get("style", "clay")
    if style not in styles.STYLES:
        raise SystemExit(f"Unknown style {style!r}. Available: {styles.STYLES}")
    wav, js = ensure_voice(clip, spec)
    scenes, voice, total = E.build_timeline(spec, wav, js, gap=0.0, tail=spec.get("tail", 0.7))
    mod = load_scenes(clip)
    BACK = mod.BACKDROPS()
    transitions = spec.get("transitions", "whip")
    E.CAPTION_Y = spec.get("caption_y", 1380)
    E.FONT = spec.get("caption_font", styles.CAPTION[style][0])
    csize = spec.get("caption_size", styles.CAPTION[style][1])

    def scene_at(t):
        for i, s in enumerate(scenes):
            if s["start"] <= t < s["end"]: return i, s
        return len(scenes) - 1, scenes[-1]

    def unique_frame(u):
        t = u / UNIQUE_FPS
        i, sc = scene_at(t)
        lt = t - sc["start"]; D = sc["end"] - sc["start"]
        F = Frame(u)
        if hasattr(mod, "frame"):
            cam, bk = mod.frame(F, t, scenes, i, sc, lt, D)
        else:
            cam, bk = mod.SCENES[sc["beat"]](F, t, lt, sc, D)
        img = styles.render(style, F.items, cam, BACK[bk], u, 1 + random.Random(u).uniform(-0.018, 0.018))
        if transitions == "whip":
            if i > 0 and lt < WHIP:
                img = whip(img, int(-(1 - lt / WHIP) * 700))
            elif i < len(scenes) - 1 and D - lt < WHIP:
                img = whip(img, int((1 - (D - lt) / WHIP) * 700))
        return img

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    for sc in scenes:
        sc["chunks"] = E.chunk_scene_words(ctx, sc["words"], csize)
        sc["hl"] = [h.strip(",.?!:").lower() for h in sc.get("hl", [])]

    def to_surface(img):
        a = (img * 255).astype(np.uint8)
        buf = np.dstack([a[..., 2], a[..., 1], a[..., 0], np.full(a.shape[:2], 255, np.uint8)])
        np.ndarray((H, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :W] = buf
        surf.mark_dirty()

    hook_txt = spec.get("hook_overlay", "").strip()
    hook_end = spec.get("hook_overlay_seconds", 2.5)

    def hook_overlay(t):
        """Big hook text in frame 0-2.5 s (works on mute). Pops in, fades out."""
        if not hook_txt or t >= hook_end:
            return
        size = int(csize * 1.35)
        ctx.select_font_face(E.FONT); ctx.set_font_size(size)
        words, lines, cur = hook_txt.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if cur and ctx.text_extents(trial).x_advance > 900:
                lines.append(cur); cur = w
            else:
                cur = trial
        lines.append(cur)
        k = 1 + 0.25 * (1 - E.ease_out_cubic(t / 0.18))
        a = 1.0 if t < hook_end - 0.3 else max(0.0, (hook_end - t) / 0.3)
        y0 = spec.get("hook_overlay_y", 330)
        for li, ln in enumerate(lines):
            E.draw_text(ctx, ln, W / 2, y0 + li * size * 1.15, size, fill=E.HILITE, scale=k, alpha=a, lw=size * 0.22)

    def captions(t):
        hook_overlay(t)
        i, sc = scene_at(t)
        for ci, ch in enumerate(sc["chunks"]):
            end_t = sc["chunks"][ci + 1][0]["s"] if ci + 1 < len(sc["chunks"]) else sc["end"]
            E.draw_caption(ctx, ch, t, end_t, sc["hl"], size=csize)

    os.makedirs(os.path.join(clip, "out"), exist_ok=True)
    if preview:
        paths = []
        for k, t in enumerate(preview):
            to_surface(unique_frame(int(t * UNIQUE_FPS))); captions(t)
            p = os.path.join(clip, "out", f"preview_{k}.png"); surf.write_to_png(p); paths.append(p)
        print("scenes:", [(s["beat"], round(s["start"], 2), round(s["end"], 2)) for s in scenes])
        return paths

    # ---------- audio ----------
    SR = E.SR
    music = E.synth_music(total, seed=spec.get("music_seed", 4))
    mix = voice.copy(); mix[:len(music)] += music[:len(mix)] * 0.08
    def add(sig, tsec, g):
        i = int(tsec * SR)
        if i < 0: return
        seg = mix[i:i + len(sig)]; seg += sig[:len(seg)] * g
    rs = np.random.RandomState(1)
    n = int(0.35 * SR); tt = np.arange(n) / SR
    whoosh = ndi.gaussian_filter1d(rs.randn(n), 3) * np.sin(np.pi * tt / 0.35) ** 2
    m = int(0.25 * SR); tt2 = np.arange(m) / SR
    lib = {
        "pop": E.synth_pop(),
        "whoosh": (whoosh / np.abs(whoosh).max()).astype(np.float32),
        "clink": ((np.sin(2 * np.pi * 2400 * tt2) + 0.6 * np.sin(2 * np.pi * 3650 * tt2)) * np.exp(-tt2 * 22)).astype(np.float32),
    }
    boom = ndi.gaussian_filter1d(rs.randn(int(0.5 * SR)), 6) * np.exp(-np.arange(int(0.5 * SR)) / SR * 7)
    lib["boom"] = (boom / np.abs(boom).max()).astype(np.float32)
    if transitions == "whip":
        for s in scenes[1:]:
            add(lib["whoosh"], s["start"] - 0.17, 0.22)
    for s in scenes:
        for w in s["words"]:
            if w["w"].strip(",.?!:").lower() in s["hl"]:
                add(lib["pop"], w["s"], 0.12)
    if hasattr(mod, "sfx"):
        mod.sfx(scenes, add, lib)
    mix /= max(1e-6, np.abs(mix).max()) / 0.89
    build = os.path.join(clip, "build")
    mix.astype(np.float32).tofile(os.path.join(build, "mix.f32"))

    raw = os.path.join(build, "raw.mp4")
    proc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y",
                             "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(OUT_FPS), "-i", "-",
                             "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", os.path.join(build, "mix.f32"),
                             *VENC[style],
                             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", raw], stdin=subprocess.PIPE)
    cache_u, cache = -1, None
    for f in range(int(total * OUT_FPS)):
        t = f / OUT_FPS; u = int(t * UNIQUE_FPS)
        if u != cache_u:
            cache, cache_u = unique_frame(u), u
            if u % 60 == 0: print(f"frame {u}/{int(total * UNIQUE_FPS)}", flush=True)
        to_surface(cache); captions(t)
        surf.flush(); proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close(); proc.wait()
    out = os.path.join(clip, "out", spec["slug"] + ".mp4")
    # video is encoded once (above); this pass only normalises loudness, so no second generation loss
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-movflags", "+faststart", out], check=True)
    print("done:", out, round(total, 1), "s")
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    style = None
    if "--style" in args:            # override the clip's style, e.g. to try a look:  --style pixel80s
        k = args.index("--style"); style = args[k + 1]; del args[k:k + 2]
    if "--preview" in args:
        k = args.index("--preview")
        render_clip(args[0], [float(x) for x in args[k + 1:]], style)
    else:
        render_clip(args[0], style=style)
