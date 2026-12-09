"""Paced Kokoro voice for Tryhard Toby clips (Marcus, 25 Nov 2026):
- same voice (am_puck), talks at normal speed INSIDE sentences,
- a short breath BETWEEN sentences (reference short: ~0.45-0.6 s), a little longer between beats,
- the refrain ("Huss, huss, huss, huss, huss.") is fast, in one breath, and pitched up.

    python tts_paced.py script.json out.wav out.json

Writes 24 kHz mono wav + JSON [{"w","s","d"}] with one entry per script word (same format as tts_kokoro.py).
Script settings (optional): voice, speed, pause, beat_pause, refrain_semitones, refrain_speed.
"""
import sys, os, json, re, warnings
warnings.filterwarnings("ignore")
import numpy as np
import soundfile as sf
from kokoro import KPipeline

SR = 24000


def trim(a, th=0.008, pad=0.012):
    idx = np.where(np.abs(a) > th)[0]
    if not len(idx):
        return a, 0.0
    p = int(SR * pad); s = max(0, idx[0] - p)
    return a[s:idx[-1] + p], s / SR


KANA = {"huss": "ハス", "snap": "スナップ", "scrape": "スクレイプ", "puff": "パフ", "bling": "ブリング", "splat": "スプラット",
        "zap": "ザップ", "huff": "ハフ", "shove": "シャヴ", "me": "ミー", "bleh": "ブレー", "thump": "サンプ", "up": "アップ",
        "blip": "ブリップ", "hup": "ハップ", "yep": "イェップ", "bye": "バイ", "shoop": "シュープ", "zip": "ジップ", "pop": "ポップ"}


def stretch(a, factor):
    """Time-compress by `factor` keeping pitch (ffmpeg rubberband, atempo as fallback)."""
    import subprocess, tempfile
    if factor <= 1.0:
        return a
    with tempfile.TemporaryDirectory() as d:
        i, o = os.path.join(d, "i.wav"), os.path.join(d, "o.wav")
        sf.write(i, a, SR)
        for af in (f"rubberband=tempo={factor:.3f}", f"atempo={min(2.0, factor):.3f}"):
            if subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", i, "-af", af, o]).returncode == 0:
                return sf.read(o, dtype="float32")[0]
    return a


def onsets(a, n):
    """Start/end (s) of the n shouts in a refrain burst; equal split if detection disagrees."""
    k = int(SR * 0.008)
    env = np.convolve(np.abs(a), np.ones(k) / k, mode="same")
    on = env > env.max() * 0.12
    segs, st = [], None
    for i, v in enumerate(on):
        if v and st is None: st = i
        if not v and st is not None:
            if segs and st - segs[-1][1] < SR * 0.025: segs[-1][1] = i      # tiny dip inside one shout
            elif i - st > SR * 0.03: segs.append([st, i])
            st = None
    if st is not None: segs.append([st, len(a)])
    while len(segs) > n:                       # merge the closest pair
        g = [segs[i + 1][0] - segs[i][1] for i in range(len(segs) - 1)]
        j = int(np.argmin(g)); segs[j][1] = segs[j + 1][1]; del segs[j + 1]
    if len(segs) != n:
        L = len(a) / SR
        return [[i * L / n, L / n] for i in range(n)]
    return [[s0 / SR, (s1 - s0) / SR] for s0, s1 in segs]


def pitch_up(a, semis):
    """Resample: higher pitch AND faster (chipmunk-lite) – exactly what the refrain wants."""
    f = 2 ** (semis / 12.0)
    n = int(len(a) / f)
    return np.interp(np.arange(n) * f, np.arange(len(a)), a).astype(np.float32)


def main(script_path, out_wav, out_json):
    spec = json.load(open(script_path))
    voice = spec.get("voice", "kokoro:am_puck").split(":", 1)[-1]
    speed = float(spec.get("speed", 1.03))
    pause = float(spec.get("pause", 0.36))           # between sentences inside a beat
    beat_pause = float(spec.get("beat_pause", 0.46))  # between beats
    semis = float(spec.get("refrain_semitones", 9))   # Marcus 26 Nov: high pitch
    rspeed = float(spec.get("refrain_speed", 1.8))   # ... and double tempo vs the old refrain
    refrain = spec.get("refrain", "").strip(",.!?").lower()
    pipe = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M")

    def synth(text, sp):
        audio, words, off = [], [], 0.0
        for r in pipe(text, voice=voice, speed=sp):
            a = r.audio.numpy() if hasattr(r.audio, "numpy") else np.asarray(r.audio)
            for t in (r.tokens or []):
                if t.start_ts is None or not any(c.isalnum() for c in t.text):
                    continue
                end = t.end_ts if t.end_ts is not None else t.start_ts
                words.append([t.text, off + t.start_ts, max(0.0, end - t.start_ts)])
            audio.append(a); off += len(a) / SR
        return np.concatenate(audio).astype(np.float32), words

    hit = None
    # Marcus 9 Dec 2026: refrain = anime-style shout (Kokoro Japanese voice jf_alpha, sample "B"); story stays plain Puck.
    rmode = spec.get("refrain_mode", "anime")          # "anime" | "pitched" (old: Puck resampled up)
    rvoice = spec.get("refrain_voice", "jf_alpha")
    burst, jpipe = {}, [None]
    out, words, t = [], [], 0.0

    def put(a, ws, after):
        nonlocal t
        out.append(a)
        for w, s, d in ws:
            words.append({"w": w, "s": t + s, "d": d})
        t += len(a) / SR
        out.append(np.zeros(int(SR * after), np.float32)); t += after

    scenes = spec["scenes"]
    for bi, sc in enumerate(scenes):
        sents = [s.strip() for s in re.findall(r"[^.?!]+[.?!]*", sc["text"]) if s.strip()]
        for si, s in enumerate(sents):
            toks = s.split()
            last_in_beat = si == len(sents) - 1
            nxt_is_refrain = last_in_beat and bi + 1 < len(scenes) and refrain and \
                all(x.strip(",.!?").lower() == refrain for x in scenes[bi + 1]["text"].split())
            is_refrain = refrain and all(x.strip(",.!?").lower() == refrain for x in toks)
            if is_refrain and rmode == "anime":
                if len(toks) not in burst:
                    kana = spec.get("refrain_kana") or KANA.get(refrain)
                    if not kana:
                        raise SystemExit(f"No katakana for refrain {refrain!r}: add \"refrain_kana\" to script.json")
                    if jpipe[0] is None:
                        jpipe[0] = KPipeline(lang_code="j", repo_id="hexgrad/Kokoro-82M")
                    b = np.concatenate([np.asarray(r.audio) for r in
                                        jpipe[0]((kana + "！") * len(toks), voice=rvoice, speed=1.5)]).astype(np.float32)
                    b, _ = trim(b, th=0.004)
                    b = stretch(b, max(1.0, (len(b) / SR) / (0.19 * len(toks))))   # ~0.95 s for five
                    b = b / max(1e-6, np.abs(b).max()) * 1.15                       # sits a little on top
                    burst[len(toks)] = (b, onsets(b, len(toks)))
                b, ons = burst[len(toks)]
                put(b, [[x, s0, d] for x, (s0, d) in zip(toks, ons)], 0.30 if last_in_beat else pause)
                continue
            if is_refrain:
                if hit is None:
                    h, _ = synth(refrain.capitalize() + "!", rspeed)
                    hit, _ = trim(pitch_up(h, semis), th=0.003)  # low threshold keeps the breathy "H"
                    hit = hit * 1.25                              # refrain sits a little on top of the story
                gap = np.zeros(int(SR * 0.012), np.float32)
                a = np.concatenate([np.concatenate([hit, gap]) for _ in toks])
                step = (len(hit) + len(gap)) / SR
                ws = [[x, i * step, len(hit) / SR] for i, x in enumerate(toks)]
                put(a, ws, 0.30 if last_in_beat else pause)
                continue
            a, ws = synth(s, speed)
            a, cut = trim(a)
            ws = [[w, max(0.0, s0 - cut), d] for w, s0, d in ws]
            if len(ws) != len(toks):
                raise SystemExit(f"Word count mismatch in {s!r}: voice {[w[0] for w in ws]} vs script {toks}. "
                                 "Rephrase (no digits, symbols or hyphens).")
            after = 0.26 if nxt_is_refrain else (beat_pause if last_in_beat else pause)
            if len(toks) <= 2 and not last_in_beat:   # staccato lines ("Ready. Set. Fold.") stay snappy
                after = min(after, 0.2)
            put(a, ws, after)

    y = np.concatenate(out[:-1]).astype(np.float32)   # drop the very last pause (tail is added later)
    y /= max(1e-6, np.abs(y).max()) / 0.9
    sf.write(out_wav, y, SR)
    json.dump(words, open(out_json, "w"), indent=1)
    print(f"paced voice: {len(y)/SR:.2f} s, {len(words)} words")


if __name__ == "__main__":
    main(*sys.argv[1:])
