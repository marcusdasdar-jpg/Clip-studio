"""2D side of a roblox3d clip (normal Python, same deps as engine/): voice, timeline, captions, audio, MP4.

    python engine3d/studio3d.py CLIP --prepare              # voice (Kokoro) + build/timeline.json
    python engine3d/studio3d.py CLIP --stills               # captions on top of build/stills_raw/*.png -> out/stills/
    python engine3d/studio3d.py CLIP --assemble             # build/frames/*.png + captions + audio -> out/<slug>.mp4

Captions follow the new recipe: ONE word at a time, centre, white with dark outline, highlight words yellow,
the refrain word (e.g. HUSS) big and yellow with an exclamation mark.
"""
import sys, os, json, glob, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.join(os.path.dirname(HERE), "engine")
sys.path.insert(0, ENG)
import numpy as np
import cairo
from PIL import Image
from scipy import ndimage as ndi
import engine as E
from studio import ensure_voice

W, H, OUT_FPS = 1080, 1920, 24
VENC = ["-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M",
        "-pix_fmt", "yuv420p", "-g", "48"]


def _spec(clip):
    return json.load(open(os.path.join(clip, "script.json")))


def paced_voice(clip, spec):
    """Default for Tryhard Toby (25 Nov 2026): Puck with breaths between sentences + fast, pitched-up refrain.
    Old behaviour (all pauses removed) with "pacing": "tight" in script.json."""
    b = os.path.join(clip, "build"); os.makedirs(b, exist_ok=True)
    wav, js, stamp = (os.path.join(b, n) for n in ("voice_p.wav", "voice_p.json", "voice_p.stamp"))
    keys = ("voice", "speed", "pause", "beat_pause", "refrain", "refrain_semitones", "refrain_speed", "refrain_mode", "refrain_voice", "refrain_kana")
    key = json.dumps([[spec.get(k) for k in keys], [s["text"] for s in spec["scenes"]],
                      os.path.getmtime(os.path.join(HERE, "tts_paced.py"))])
    if os.path.exists(wav) and os.path.exists(stamp) and open(stamp).read() == key:
        return wav, js
    kpy = os.environ.get("KOKORO_PYTHON", sys.executable)
    subprocess.run([kpy, os.path.join(HERE, "tts_paced.py"), os.path.join(clip, "script.json"), wav, js], check=True)
    open(stamp, "w").write(key)
    return wav, js


def prepare(clip):
    spec = _spec(clip)
    wav, js = ensure_voice(clip, spec) if spec.get("pacing") == "tight" else paced_voice(clip, spec)
    scenes, voice, total = E.build_timeline(spec, wav, js, gap=0.0, tail=spec.get("tail", 0.6))
    tl = {"total": total, "fps3d": spec.get("fps3d", 12), "res3d": spec.get("res3d", 50),
          "samples3d": spec.get("samples3d", 10), "refrain": spec.get("refrain", "").upper(),
          "scenes": [{"beat": s.get("id", s.get("beat")), "start": s["start"], "end": s["end"],
                      "words": [{"w": w["w"], "s": w["s"], "e": w["e"]} for w in s["words"]],
                      "hl": [h.strip(",.?!:").lower() for h in s.get("hl", s.get("highlight", []))]} for s in scenes]}
    b = os.path.join(clip, "build")
    json.dump(tl, open(os.path.join(b, "timeline.json"), "w"), indent=1)
    np.save(os.path.join(b, "voice_timeline.npy"), voice.astype(np.float32))
    print("timeline:", round(total, 2), "s,", len(tl["scenes"]), "beats:",
          [(s["beat"], round(s["start"], 2)) for s in tl["scenes"]])
    return tl


class Captions:
    def __init__(self, tl, spec):
        self.tl = tl
        self.refrain = tl.get("refrain", "")
        self.size = spec.get("caption_size", 92)
        self.y = spec.get("caption_y", 1290)
        E.FONT = spec.get("caption_font", "Lilita One")
        self.hook = spec.get("hook_overlay", "").strip()
        self.hook_end = spec.get("hook_overlay_seconds", 2.5)
        self.hook_y = spec.get("hook_overlay_y", 300)
        # optional on-screen COMMENT HOOK in the word-less tail (same yellow style as the hook overlay, 10 Dec 2026).
        # Only drawn when script.json has "comment_hook"; "comment_hook_start" (default: last word end + 0.2 s),
        # "comment_hook_end" (default: clip end, fades out in the last 0.25 s), "comment_hook_y" (default: hook_overlay_y).
        self.comment = spec.get("comment_hook", "").strip()
        last_e = max([w["e"] for s in tl["scenes"] for w in s["words"]] or [0.0])
        self.comment_start = spec.get("comment_hook_start", last_e + 0.2)
        self.comment_end = spec.get("comment_hook_end", tl["total"])
        self.comment_y = spec.get("comment_hook_y", self.hook_y)
        self.words = []
        for s in tl["scenes"]:
            for w in s["words"]:
                self.words.append((w["s"], w["w"], w["w"].strip(",.?!:;\"'").lower() in s["hl"]))
        self.words.sort()

    def draw_hook(self, ctx, t):
        """Big yellow hook text at the top, 0-2.5 s (reads on mute). Pops in, fades out."""
        if not self.hook or t >= self.hook_end:
            return
        a = 1.0 if t < self.hook_end - 0.3 else max(0.0, (self.hook_end - t) / 0.3)
        self._top_text(ctx, self.hook, t, a, self.hook_y)

    def draw_comment(self, ctx, t):
        """Comment hook in the tail (e.g. MAKE A WISH IN THE COMMENTS): same style, pops in at comment_start."""
        if not self.comment or not (self.comment_start <= t < self.comment_end):
            return
        a = min(1.0, (t - self.comment_start) / 0.12, max(0.0, (self.comment_end - t) / 0.25))
        self._top_text(ctx, self.comment, t - self.comment_start, a, self.comment_y)

    def _top_text(self, ctx, text, t, a, y0):
        size = int(self.size * 1.2)
        ctx.select_font_face(E.FONT); ctx.set_font_size(size)
        lines, cur = [], ""
        for w in text.split():
            trial = (cur + " " + w).strip()
            if cur and ctx.text_extents(trial).x_advance > 800:
                lines.append(cur); cur = w
            else:
                cur = trial
        lines.append(cur)
        widest = max(ctx.text_extents(ln).x_advance for ln in lines)
        if widest > 800:                       # one very long word -> shrink to fit
            size = int(size * 800 / widest)
        k = 1 + 0.15 * (1 - E.ease_out_cubic(min(1, t / 0.18)))   # pop-in stays inside 1080 px
        for li, ln in enumerate(lines):
            E.draw_text(ctx, ln, W / 2, y0 + li * size * 1.15, size, fill=E.HILITE,
                        scale=k, alpha=a, lw=size * 0.22)

    def draw(self, ctx, t):
        self.draw_hook(ctx, t)
        self.draw_comment(ctx, t)
        cur = None
        for i, (s, w, hl) in enumerate(self.words):
            if s <= t + 0.02:
                cur = (i, s, w, hl)
            else:
                break
        if cur is None: return
        i, s, w, hl = cur
        nxt = self.words[i + 1][0] if i + 1 < len(self.words) else self.tl["total"]
        if t > nxt + 0.05 and t - s > 1.2: return       # long silence -> no stale word
        lt = t - s
        bare = w.strip(",.?!:;\"'")
        if self.refrain and bare.upper() == self.refrain:
            size = self.size * 1.55
            txt = self.refrain + "!"
            k = 1 + 0.45 * (1 - E.ease_out_cubic(min(1, lt / 0.12)))
            E.draw_text(ctx, txt, W / 2, self.y - 40, size, fill=E.HILITE, scale=k, lw=size * 0.2)
            return
        k = 1 + 0.18 * (1 - E.ease_out_cubic(min(1, lt / 0.1)))
        E.draw_text(ctx, w.rstrip(",;:"), W / 2, self.y, self.size, fill=E.HILITE if hl else (1, 1, 1),
                    scale=k, lw=self.size * 0.2)


def _surface():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return surf, cairo.Context(surf)


def _put(surf, img):
    a = np.asarray(img.convert("RGB").resize((W, H), Image.LANCZOS))
    buf = np.dstack([a[..., 2], a[..., 1], a[..., 0], np.full(a.shape[:2], 255, np.uint8)])
    np.ndarray((H, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :W] = buf
    surf.mark_dirty()


def stills(clip):
    spec = _spec(clip); tl = json.load(open(os.path.join(clip, "build", "timeline.json")))
    cap = Captions(tl, spec); surf, ctx = _surface()
    out = os.path.join(clip, "out", "stills"); os.makedirs(out, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(clip, "build", "stills_raw", "t*.png"))):
        t = float(os.path.basename(p)[1:-4])
        _put(surf, Image.open(p)); cap.draw(ctx, t); surf.flush()
        surf.write_to_png(os.path.join(out, os.path.basename(p)))
    print("stills ->", out)


def assemble(clip):
    spec = _spec(clip); b = os.path.join(clip, "build")
    tl = json.load(open(os.path.join(b, "timeline.json")))
    fps3d = tl["fps3d"]; total = tl["total"]
    voice = np.load(os.path.join(b, "voice_timeline.npy"))
    SR = E.SR
    # ---- audio: voice + quiet music + punchy refrain hits + pops on highlight words
    music = E.synth_music(total, seed=spec.get("music_seed", 7))
    mix = voice.copy(); mix[:len(music)] += music[:len(mix)] * 0.07
    def add(sig, tsec, g):
        i = int(tsec * SR)
        if i < 0: return
        seg = mix[i:i + len(sig)]; seg += sig[:len(seg)] * g
    rs = np.random.RandomState(3)
    n = int(0.16 * SR); tt = np.arange(n) / SR
    swish = ndi.gaussian_filter1d(rs.randn(n), 2) * np.sin(np.pi * tt / 0.16) ** 2
    swish = (swish / np.abs(swish).max()).astype(np.float32)
    pop = E.synth_pop()
    ref = tl.get("refrain", "")
    for s in tl["scenes"]:
        for w in s["words"]:
            bare = w["w"].strip(",.?!:;\"'")
            if ref and bare.upper() == ref: add(swish, w["s"], 0.35)
            elif bare.lower() in s["hl"]: add(pop, w["s"], 0.1)
    mix /= max(1e-6, np.abs(mix).max()) / 0.89
    mix.astype(np.float32).tofile(os.path.join(b, "mix.f32"))
    # ---- video
    frames = sorted(glob.glob(os.path.join(b, "frames", "f*.png")))
    need = int(np.ceil(total * fps3d))
    if len(frames) < need:
        raise SystemExit(f"Only {len(frames)} of {need} frames rendered.")
    cap = Captions(tl, spec); surf, ctx = _surface()
    raw = os.path.join(b, "raw.mp4")
    proc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
                             "-s", f"{W}x{H}", "-r", str(OUT_FPS), "-i", "-",
                             "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", os.path.join(b, "mix.f32"),
                             *VENC, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", raw], stdin=subprocess.PIPE)
    cache_u, img = -1, None
    for f in range(int(total * OUT_FPS)):
        t = f / OUT_FPS; u = min(need - 1, int(t * fps3d))
        if u != cache_u:
            img = Image.open(frames[u]).convert("RGB").resize((W, H), Image.LANCZOS); cache_u = u
        _put(surf, img); cap.draw(ctx, t); surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close(); proc.wait()
    os.makedirs(os.path.join(clip, "out"), exist_ok=True)
    out = os.path.join(clip, "out", spec["slug"] + ".mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-c:v", "copy", "-af",
                    "loudnorm=I=-15:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", out], check=True)
    print("done:", out, round(total, 1), "s")


if __name__ == "__main__":
    clip = os.path.abspath(sys.argv[1])
    if "--prepare" in sys.argv: prepare(clip)
    if "--stills" in sys.argv: stills(clip)
    if "--assemble" in sys.argv: assemble(clip)
