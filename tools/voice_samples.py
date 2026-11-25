"""Gemini TTS voice samples via the Gemini API (generativelanguage.googleapis.com), key from secret GOOGLE_TTS_API_KEY
(or GEMINI_API_KEY). The style is steered by plain-language instructions in the text."""
import os, json, base64, urllib.request, subprocess

KEY = os.environ.get("GEMINI_API_KEY") or os.environ["GOOGLE_TTS_API_KEY"]
OUT = "out_voices"; os.makedirs(OUT, exist_ok=True)
STYLE = ("Read this as Toby, a fifteen year old American boy telling a funny story to his friends: natural, relaxed, "
         "deadpan, like a slightly bored teenager who takes something silly completely seriously. Casual and human, "
         "not an announcer. Short natural pauses between sentences. The 'huss' parts are a sound effect: say them "
         "extremely fast and rhythmic, all five in one quick breath.\n\n")
TEXT = ("My town has a party every night. I have a tortilla. "
        "Huss, huss, huss, huss, huss. "
        "Every night, Jay asks. Party tonight? No. I fold. "
        "I fold fast. Faster. So fast it makes wind. The plants lean away from me. "
        "Huss, huss, huss, huss, huss.")
# Free tier (project without billing): only flash-TTS, few requests per minute -> wait between calls.
F = "gemini-2.5-flash-preview-tts"
TRY = [(F, "Puck"), (F, "Fenrir"), (F, "Charon"), (F, "Orus"), (F, "Achird"), (F, "Zubenelgamubi")]
import time
for i, (model, voice) in enumerate(TRY):
    if i: time.sleep(25)
    body = {"contents": [{"parts": [{"text": STYLE + TEXT}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = json.load(r)
        pcm = base64.b64decode(data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        raw = os.path.join(OUT, "tmp.pcm"); open(raw, "wb").write(pcm)
        name = f"Gemini-{voice}-{'pro' if 'pro' in model else 'flash'}.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", raw,
                        "-b:a", "128k", os.path.join(OUT, name)], check=True)
        os.remove(raw)
        print("ok", model, voice)
    except urllib.error.HTTPError as e:
        print("FAIL", model, voice, e.code, e.read().decode()[:400].replace("\n", " "))
