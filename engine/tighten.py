"""Shorten long TTS pauses between words so speech flows naturally."""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import engine as E
src, wj, out_wav, out_json = sys.argv[1:5]
maxgap = float(sys.argv[5]) if len(sys.argv) > 5 else 0.22
a = E.load_audio(src); w = json.load(open(wj)); SR = E.SR
segs, shift, cur = [], 0.0, 0
new = []
for i, x in enumerate(w):
    new.append({**x, "s": x["s"] - shift})
    if i + 1 < len(w):
        end = x["s"] + x["d"]; nxt = w[i + 1]["s"]
        if nxt - end > maxgap:
            c0 = end + maxgap / 2; c1 = nxt - maxgap / 2
            segs.append(a[cur:int(c0 * SR)]); cur = int(c1 * SR); shift += c1 - c0
segs.append(a[cur:])
b = np.concatenate(segs)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", out_wav], input=b.tobytes(), check=True)
json.dump(new, open(out_json, "w"))
print(round(len(a) / SR, 2), "->", round(len(b) / SR, 2))
