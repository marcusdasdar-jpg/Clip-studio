"""Paced Kokoro voice for Tryhard Toby clips (Marcus, 25 Nov 2026):
- same voice (am_puck), talks at normal speed INSIDE sentences,
- a short breath BETWEEN sentences (reference short: ~0.45-0.6 s), a little longer between beats,
- the refrain ("Huss, huss, huss, huss, huss.") is fast, in one breath, and pitched up.

    python tts_paced.py script.json out.wav out.json

Writes 24 kHz mono wav + JSON [{"w","s","d"}] with one entry per script word (same format as tts_kokoro.py).
Script settings (optional): voice, speed, pause, beat_pause, refrain_semitones, refrain_speed.
"""
import sys, json, re, warnings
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
