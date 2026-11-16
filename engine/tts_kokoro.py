"""Natural free voice with Kokoro-82M (Apache-2.0) + per-word timings.

    python tts_kokoro.py "<text>" <voice> <out.wav> <out.json> [speed]

voice: Kokoro voice id, e.g. am_puck (channel default). First letter = language (a = American, b = British).
Writes 24 kHz wav and a JSON list of {"w", "s", "d"} (word, start, duration in seconds),
in the same format as tts.py so tighten.py / studio.py work unchanged.
"""
import sys, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
import soundfile as sf
from kokoro import KPipeline

SR = 24000


def main(text, voice, out_wav, out_json, speed=1.0):
    pipe = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M")
    audio, words, off = [], [], 0.0
    for r in pipe(text, voice=voice, speed=float(speed)):
        a = r.audio.numpy() if hasattr(r.audio, "numpy") else np.asarray(r.audio)
        for t in (r.tokens or []):
            if t.start_ts is None or not any(c.isalnum() for c in t.text):
                continue
            end = t.end_ts if t.end_ts is not None else t.start_ts
            words.append({"w": t.text, "s": off + t.start_ts, "d": max(0.0, end - t.start_ts)})
        audio.append(a)
        off += len(a) / SR
    sf.write(out_wav, np.concatenate(audio).astype(np.float32), SR)
    json.dump(words, open(out_json, "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
