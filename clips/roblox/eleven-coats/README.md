# Eleven Coats (Tryhard Toby #4)

**Channel:** `roblox` (Tryhard Toby, see `design/ny-retning-roblox.md`) · **Style:** `roblox3d`
**Premise:** T7 "Eleven coats" from the Idéspejder (`crew/trendrapport.md`, 25 Nov 2026), sharpened.
**Post window (suggestion):** Wed 2 Dec or Thu 3 Dec 2026, 15:00 ET (first cold school mornings after the break). Works all winter.
**Voice:** Kokoro `am_puck`, paced (`engine3d/tts_paced.py`), deadpan · **Captions:** one word at a time, keywords yellow
**Refrain:** `PUFF` (the sound of one more coat going on). 4 times, each its own beat. Meaning shifts: coats on (1–3) → coats OFF to friends (4).
**Version:** v1 (25 Nov 2026). **Length:** 133 words, 17 beats → **42.9 s** measured (`--prepare`: paced voice 42.30 s + 0.6 s tail).
**Fiction:** fully made up. No brands, no real places or people, no fact check needed.

## 1. Plot spine (the one thing a 14-year-old must follow)
1. **Setup / goal:** nobody at school wears a coat (not cool). I wear eleven. Jay: "not cool". Me: "never cold".
2. **Training:** every morning, more coats; I get rounder until I am a ball.
3. **Defeat:** too round for the bus door. The bus leaves, I roll to school. Not cool.
4. **Turn:** Friday, Jay's backyard party, the heater dies. Everybody freezes. Nobody has a coat, except me.
5. **Triumph:** I unzip. Eleven coats, eleven friends. The dancing guy gets the puffiest. Jay zips up: "cool".
6. **Loop:** "Now nobody takes them off." → "At my school, nobody wears a coat."

Each turn is said once, plainly, in short lines. No joke needs explaining.

## 2. Five hooks – Scriptwriter's suggested scores (Director decides)
Scores: Stop / Clarity / Curiosity / Mute (overlay + picture) / Honesty.

| # | Hook (spoken from 0.0 s) | Overlay | Formula | Stop | Clar. | Cur. | Mute | Hon. | **Total** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **At my school, nobody wears a coat. I wear eleven.** | I WEAR ELEVEN COATS | World + why I'm different (contrast + number) | 5 | 5 | 4 | 5 | 5 | **24** |
| 2 | At my school, nobody wears a coat. It's not cool. I wear eleven. | ELEVEN COATS. NOT COOL. | Idéspejder original (3 sentences) | 4 | 5 | 4 | 5 | 5 | **23** |
| 3 | I got too puffy for the school bus. | TOO PUFFY FOR THE BUS | Absurd result first | 4 | 3 | 5 | 4 | 5 | **21** |
| 4 | Everybody at my school is cold. Not me. | ZERO COATS VS ELEVEN | Contrast, plain | 3 | 4 | 3 | 4 | 5 | **19** |
| 5 | Mom said, wear a coat. I wore eleven. | MOM SAID ONE COAT | Instruction taken too far | 4 | 4 | 4 | 4 | 5 | **21** |

**Pick: #1 (24/25).** First word at 0.00 s, world + why I'm different in 2.8 s, and the number "eleven" is the punchline
and the open loop (why? how? what happens?). Shorter than the Idéspejder's version (#2) because "not cool" now arrives as
Jay's line in beat 3, where it becomes the running phrase. Mute test is strong: a split frame of coatless kids vs. one
round stack of coats, overlay "I WEAR ELEVEN COATS" (supplements, does not repeat the line word for word).
Hook #3 is the YouTube title (≠ hook). Hook #5 is the most relatable one ("where's your coat?") if the Director prefers it.

## 3. Script v1 (beat by beat)
Times are the real paced-voice timings (`build/timeline.json`).

| # | Beat id | Text | hl | Time (s) |
|---|---|---|---|---|
| 1 | `hook` | At my school, nobody wears a coat. I wear eleven. | coat · eleven | 0.00–2.79 |
| 2 | `refrain1` | Puff, puff, puff, puff, puff. | puff | 2.79–4.56 |
| 3 | `jay1` | Jay says, not cool. I say, never cold. | cool · cold | 4.56–7.42 |
| 4 | `train` | I train every morning. A coat, a coat on my coat, a sleeping bag with sleeves. | train · sleeves | 7.42–11.59 |
| 5 | `refrain2` | Puff, puff, puff, puff, puff. | puff | 11.59–13.29 |
| 6 | `mom` | Mom says I look warm. Mom is right. | warm · right | 13.29–15.95 |
| 7 | `round` | I got rounder, and rounder, then I was a ball. | rounder · ball | 15.95–18.43 |
| 8 | `refrain3` | Puff, puff, puff, puff, puff. | puff | 18.43–20.10 |
| 9 | `bus` | Monday, I did not fit through the bus door. | fit · door | 20.10–22.55 |
| 10 | `roll` | The bus left. I rolled to school. Not cool. | rolled · cool | 22.55–25.83 |
| 11 | `party` | Friday, at Jay's backyard party, the heater died. | party · died | 25.83–28.75 |
| 12 | `froze` | Everybody froze. Nobody had a coat, except me. | froze · me | 28.75–31.51 |
| 13 | `refrain4` | Puff, puff, puff, puff, puff. | puff | 31.51–33.24 |
| 14 | `share` | I unzipped. Eleven coats, eleven friends. | unzipped · friends | 33.24–36.19 |
| 15 | `dancer` | The dancing guy got the puffiest one. He never stopped. | puffiest · stopped | 36.19–39.32 |
| 16 | `cool` | Jay zipped up and said, cool. | cool | 39.32–41.04 |
| 17 | `loop` | Now nobody takes them off. | nobody · off | 41.04–42.90 |

## 4. Recipe notes
- **Arc:** goal (never cold) → training (coats every morning, rounder each PUFF) → defeat (bus door, roll to school)
  → turn (heater dies, nobody has a coat) → triumph (eleven coats to eleven friends, Dancer gets the puffiest) → loop.
- **Running phrase, lands differently: "not cool".** (1) Jay's verdict on coats, answered "never cold" → (2) the defeat
  sting after rolling to school → (3) Jay, zipped up in my coat: "cool".
- **Rule of three with a twisted third:**
  1. a coat / a coat on my coat / **a sleeping bag with sleeves** → afterline "Mom says I look warm. Mom is right."
  2. rounder / rounder / **a ball** (sets up the bus door and the rolling)
- **"Except me"** is used once, at the turn: the thing that made me uncool is exactly what the party needs.
- **Refrain** at 2.8 s, 11.6 s, 18.4 s, 31.5 s (gaps 8.8 / 6.8 / 13.1 s; the last gap is close to burrito-folder's 13.6 s,
  it covers the defeat and the turn, which should not be broken up). PUFF is a visible counter: Toby is rounder after
  each of refrains 1–3; refrain 4 runs in reverse (one coat off and out to a friend per PUFF).
- **Dancer payoff:** beat 15, he gets the puffiest coat and keeps dancing in it.
- **Loop:** "Now nobody takes them off." → "At my school, nobody wears a coat." The last shot mirrors the hook frame.
- **Spoken-text check:** words only, no digits, symbols or hyphens ("eleven" in words). Apostrophe only in "Jay's" (one word).
- **Safety / advertiser-friendly:** the story is *for* coats. He rolls on the sidewalk, never the road; the bus just
  leaves. Generic patio heater, no open fire. No coat brands or logos (plain block colours).

## 5. Cast and sets (for the Animator)
- **Toby:** mustard beanie (always on top, keeps him recognisable as he becomes a ball), green hoodie under the coats. Coats in
  plain, different block colours, no logos; the sleeping bag with sleeves is quilted. Deadpan throughout; tiny smile at `cool`.
- **Jay:** orange shirt, red cap, no coat until `cool`. **Dancer:** dark skin, purple top, sunglasses; in every shot.
- **Mom** (this video only): generic, warm sweater, mug.
- **Sets (3):** (1) home hallway with a full coat rack and mirror, (2) bus stop / sidewalk / school steps at a frosty dawn
  (no snow), (3) Jay's backyard at night with string lights and a generic patio heater. Per-beat picture notes are in the
  `see` fields of `script.json`.

## 6. YouTube package (in `script.json`)
- **Title (34 chars, ≠ hook):** I got too puffy for the school bus
- **Description:** "At my school, nobody wears a coat. I wear eleven. It did not go to plan, until Friday night." / "A made-up story. Coat or no coat?"
- **Hashtags:** #storytime #winter #shorts
- AI label: not needed (clearly animated fiction, voice imitates no real person).

## 7. Trend sources (from the Idéspejder report, 25 Nov 2026)
Fiction, so no fact check. The timing rests on: school restarting 30 Nov with the first cold bus-stop mornings, and a
possible cold shot in the East around the turn of the month (uncertain; the clip claims no weather anywhere).
- Men's Journal via Yahoo – NOAA December outlook (20 Nov): https://www.yahoo.com/news/weather-news/articles/noaa-forecast-shows-major-shift-124624488.html
- Parade – El Niño / polar vortex, possible cold in the East (22 Nov): https://parade.com/news/noaa-very-strong-el-nino-winter-forecast-thanksgiving-holiday-travel
- Virlo – "while they're out partying btw" now fading (24 Nov), so the first line avoids that wording: https://virlo.ai/trends/while-theyre-out-partying-btw

## 8. Open questions for the Director
- Refrain gap 3→4 is 13.1 s (defeat + turn). Moving a refrain inside it would break the turn; I kept it.
- "He never stopped." relies on the picture to show he never stopped *dancing*. Check on the stills.
