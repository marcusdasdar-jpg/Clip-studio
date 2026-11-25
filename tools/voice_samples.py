"""Make Google Text-to-Speech voice samples (runs in GitHub Actions with secret GOOGLE_TTS_API_KEY).
Writes out_voices/<voice>.mp3 and out_voices/voices.txt (all en-US voices the key can use)."""
import os, json, base64, urllib.request, urllib.parse

KEY = os.environ["GOOGLE_TTS_API_KEY"]
OUT = "out_voices"; os.makedirs(OUT, exist_ok=True)
TEXT = ("My town has a party every night. I have a tortilla. "
        "Every night, Jay asks. Party tonight? No. I fold. "
        "Huss, huss, huss, huss, huss.")
WANT = ["en-US-Chirp3-HD-Puck", "en-US-Chirp3-HD-Charon", "en-US-Chirp3-HD-Fenrir",
        "en-US-Chirp3-HD-Orus", "en-US-Chirp3-HD-Enceladus", "en-US-Chirp3-HD-Iapetus",
        "en-US-Neural2-J", "en-US-Studio-Q"]


def call(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


voices = call("https://texttospeech.googleapis.com/v1/voices?" + urllib.parse.urlencode({"languageCode": "en-US", "key": KEY}))["voices"]
names = sorted(v["name"] for v in voices)
open(os.path.join(OUT, "voices.txt"), "w").write("\n".join(names))
print(len(names), "en-US voices available")
for name in WANT:
    if name not in names:
        print("skip (not available):", name); continue
    body = {"input": {"text": TEXT}, "voice": {"languageCode": "en-US", "name": name},
            "audioConfig": {"audioEncoding": "MP3", "speakingRate": 1.0}}
    try:
        r = call("https://texttospeech.googleapis.com/v1/text:synthesize?key=" + KEY, body)
        open(os.path.join(OUT, name.replace("en-US-", "") + ".mp3"), "wb").write(base64.b64decode(r["audioContent"]))
        print("ok", name)
    except Exception as e:
        print("FAIL", name, e)
