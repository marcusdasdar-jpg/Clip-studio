"""Google Gemini-TTS voice samples (runs in GitHub Actions with secret GOOGLE_TTS_API_KEY).
Gemini-TTS is steered by a style prompt; inline tags like [extremely fast] control parts of the text."""
import os, json, base64, urllib.request

KEY = os.environ["GOOGLE_TTS_API_KEY"]
OUT = "out_voices"; os.makedirs(OUT, exist_ok=True)
PROMPT = ("You are Toby, a fifteen year old American boy telling a funny story to your friends. "
          "Speak in a natural, relaxed, deadpan way, like a slightly bored teenager who takes something silly "
          "completely seriously. Casual and human, not like an announcer or a narrator. "
          "Leave a short natural pause between sentences. "
          "The 'huss' parts are a sound effect: say them extremely fast and rhythmic, all in one breath.")
TEXT = ("My town has a party every night. I have a tortilla. "
        "[extremely fast] Huss, huss, huss, huss, huss. "
        "Every night, Jay asks. Party tonight? No. I fold. "
        "I fold fast. Faster. So fast it makes wind. The plants lean away from me. "
        "[extremely fast] Huss, huss, huss, huss, huss.")
TRY = [("gemini-2.5-pro-tts", "Puck"), ("gemini-2.5-pro-tts", "Charon"), ("gemini-2.5-pro-tts", "Fenrir"),
       ("gemini-2.5-pro-tts", "Achird"), ("gemini-2.5-pro-tts", "Algenib"),
       ("gemini-3.1-flash-tts-preview", "Puck"), ("gemini-2.5-flash-tts", "Puck")]
for model, voice in TRY:
    body = {"input": {"prompt": PROMPT, "text": TEXT},
            "voice": {"languageCode": "en-US", "name": voice, "modelName": model},
            "audioConfig": {"audioEncoding": "MP3"}}
    req = urllib.request.Request("https://texttospeech.googleapis.com/v1/text:synthesize?key=" + KEY,
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            audio = base64.b64decode(json.load(r)["audioContent"])
        open(os.path.join(OUT, f"Gemini-{voice}-{model.replace('gemini-', '').replace('-tts', '')}.mp3"), "wb").write(audio)
        print("ok", model, voice)
    except urllib.error.HTTPError as e:
        print("FAIL", model, voice, e.code, e.read().decode()[:300])
