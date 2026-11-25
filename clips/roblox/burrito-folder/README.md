# Burrito Folder (Roblox-3D first-person story #2)

**Channel:** `roblox` (new direction, 20 Nov 2026, see `design/ny-retning-roblox.md`) · **Style:** `roblox3d`
**Brief (Marcus):** "while everyone in my town is out partying, I'm trying to be the best burrito folder – huss huss huss…"
**Post window (suggestion):** Fri 27 to Sun 29 Nov 2026 (Thanksgiving weekend = party nights; goes out after `wishbone-grandma`). Not tied to a date, so it also works later.
**Voice:** channel default (Kokoro `am_puck`), deadpan · **Captions:** one word at a time, keywords yellow
**Refrain:** `HUSS` (the whoosh of a tortilla being folded, and later the actual wind his folding makes), 4 times as its own beat
**Version:** **v2** (approved script, 25 Nov 2026; replaces v1). Paced voice (breaths between sentences, fast pitched-up refrain).
**Length:** 113 words, 17 beats → **43.3 s** with the paced voice (`build/timeline.json`)
**Fiction:** fully made up. No brands, no real places or people, no fact check needed.

**Own story, not the reference:** same recipe (deadpan "I", a town that parties, a sound refrain, rule of three, failure, twist, loop),
but none of its lines or beats: no job interview, no manager, no wrapping animals or clothes, no "two hundred before breakfast",
no "while they are out partying, by the way", no "Fold, fold, tuck, roll". Our goal is a competition, our failure is the wind
his own speed creates, and our triumph is the party needing exactly that wind.

## 1. Three premises
| # | Premise (one line) | Failure → twist → triumph |
|---|---|---|
| A | **The Golden Tortilla.** My town parties every night; I train for the town burrito-folding championship. I get so fast my folds make wind. | At the final my wind blows away the tortillas, the table and the judge; I lose → at midnight the party has a tortilla as big as the street → only my wind can fold it; the judge (who landed at the party) gives me a ten. |
| B | **The burrito that won't close.** I fold the tightest burrito in town; it is so tight nobody can open it. | Judge can't take a bite, zero points → it rains at the party, everyone's food is soggy, mine stays dry → I'm the hero. |
| C | **Rival folder.** A new kid in town folds faster than me; I train to beat him. | We tie → we fold one burrito together. |

**Picked A.** The refrain gets a second meaning: "huss" starts as the sound of folding and turns into real wind, which is
both the failure and the triumph (the twist comes out of the training, not out of nowhere). It ends at the party, so
"everyone parties, except me" pays off when the party needs me. It has a big final picture (a burrito as long as the street)
and an easy, wholesome ending. B's twist (rain) is random. C needs a new character and has no party callback.

## 2. Five hooks (first lines) – Scriptwriter's suggested scores (Director decides)
Scores: Stop power / Clarity / Curiosity / Mute test (no overlay on this channel: picture + word captions) / Honesty.

| # | Hook | Formula | Stop | Clar. | Cur. | Mute | Hon. | **Total** |
|---|---|---|---|---|---|---|---|---|
| 1 | **My town has a party every night. I have a tortilla.** | World + why I'm different (contrast, deadpan) | 4 | 5 | 5 | 4 | 5 | **23** |
| 2 | Everyone in my town dances. I fold burritos. | World + why I'm different (plain) | 4 | 5 | 4 | 4 | 5 | **22** |
| 3 | I gave up every party for one burrito. | Sacrifice confession | 4 | 3 | 5 | 3 | 4 | **19** |
| 4 | My folding got so fast it made wind. | Absurd result first | 4 | 3 | 4 | 3 | 5 | **19** |
| 5 | I have never been to a party. I have folded ten thousand burritos. | Contrast with a number | 3 | 4 | 4 | 3 | 5 | **19** |

**Pick: #1 (23/25).** First word at 0 s, the world (party every night) and why I'm different (a tortilla) in 3 s, and the
punchline is the anticlimax "I have a tortilla", which is the deadpan tone in one line. The picture works muted: the whole
town dancing outside the window, one kid inside holding up a flat tortilla. It also sets up the loop: the last line
"Now I party too. With a tortilla." runs straight back into it. Hook #4 is not wasted: it is the YouTube title.

## 3. Script v2 (beat by beat)
Times are the real TTS timings (paced voice, `build/timeline.json`).

| # | Beat id | Text | hl | Time (s) |
|---|---|---|---|---|
| 1 | `hook` | My town has a party every night. I have a tortilla. | party · tortilla | 0.00–2.98 |
| 2 | `refrain1` | Huss, huss, huss, huss, huss. | huss | 2.98–4.61 |
| 3 | `goal` | Saturday is the burrito contest. | saturday · contest | 4.61–6.80 |
| 4 | `train` | I train at dawn. At noon. In my sleep. | dawn · sleep | 6.80–9.68 |
| 5 | `refrain2` | Huss, huss, huss, huss, huss. | huss | 9.68–11.35 |
| 6 | `jay1` | Jay asks. Party tonight? Not until I win. | jay · win | 11.35–14.52 |
| 7 | `three` | Faster. Faster. So fast it makes wind. | faster · wind | 14.52–17.70 |
| 8 | `contest` | Saturday. Ready. Set. Fold. | saturday · fold | 17.70–20.56 |
| 9 | `refrain3` | Huss, huss, huss, huss, huss. | huss | 20.56–22.22 |
| 10 | `blew` | My wind blew away the tortillas. The table. The judge. | tortillas · judge | 22.22–26.00 |
| 11 | `lost` | I lost. | lost | 26.00–27.00 |
| 12 | `giant` | Midnight. The party made a giant tortilla. Only my wind could fold it. | giant · wind | 27.00–31.41 |
| 13 | `yes` | Jay ran in. Party tonight? Yes. | yes | 31.41–34.19 |
| 14 | `refrain4` | Huss, huss, huss, huss, huss. | huss | 34.19–35.86 |
| 15 | `win` | One fold. Biggest burrito ever. | biggest | 35.86–38.22 |
| 16 | `ten` | And the judge? A perfect ten. | judge · ten | 38.22–40.48 |
| 17 | `loop` | Now I party too. With a tortilla. | party · tortilla | 40.48–43.34 |

**Changes from v1:** cut `blanket`, `plants`, `judge`, `arms`; `jay1` moved after `refrain2`; the wind beat now carries the
plants gag in the picture; Jay is no longer a contestant (he cheers in the crowd) and nobody "wins by default": I simply lose;
the judge's landing at the party is shown, not said (he dances in the background at `giant`), so "A perfect ten" is the twist;
the loop line is now "Now I party too. With a tortilla."

**How the recipe is used**
- **Arc:** goal (burrito contest) → obsession (dawn, noon, sleep; folds so fast they make wind) → failure (my wind blows
  away everything, I lose) → twist (midnight: a tortilla as big as the street; only my wind could fold it)
  → triumph (one fold, biggest burrito ever, the judge I blew away gives a perfect ten) → loop line.
- **Callback ×2, lands differently: "Party tonight?"** (1) Jay's nightly question, "Not until I win." (obsession) → (2) at midnight, "Yes."
  (first time ever, and the party needs him, even though he never won). Bookend callback: "I have a tortilla." → "With a tortilla."
- **Rule-of-three chains with a twisted third:**
  1. at dawn / at noon / **in my sleep**
  2. faster / faster / **so fast it makes wind** (picture: the plants bend away from me)
  3. the tortillas / the table / **the judge** → pays off at "And the judge? A perfect ten."
- **Refrain** at ~3 s, ~10 s, ~21 s, ~34 s, always its own beat, fast and pitched up. Meaning shifts: folding sound → speed → wind that ruins me → wind that saves the party.
- **Loop:** "Now I party too. With a tortilla." → "My town has a party every night. I have a tortilla."
- **Spoken text check:** words only, no digits/symbols/hyphens, no apostrophes. "Golden Tortilla" (poster/banner only) is a made-up event.

## 4. Cast (fixed looks)
| Character | Look | Default face |
|---|---|---|
| **Me (Toby)** (fixed in every video) | Mustard beanie, green hoodie, grey pants, white sneakers. From `train` on: white sweatband over the beanie, flour on the hoodie sleeves. | Deadpan (breaks at `blew`, `lost`, `giant`, `yes`, `win`) |
| **Jay** (fixed best friend) | Darker skin, orange shirt, red cap, green glow necklace. v2: no trophy; cheers in the contest crowd and at the win. | Cheerful, big grin (panicked at `yes`) |
| **Dancer** (fixed, silent) | Dark skin, purple top, headphones, sunglasses, neon shoes. Dancing in the background of every shot. | Happy |
| **The Judge** (this video only) | Round, bald, big grey moustache, navy suit, red sash, whistle, clipboard, start flag, "10" card. | Serious → blissful once he's dancing |
| **Townspeople** | 8 generic blocky party people (`Townie(i)`) + 1 rival folder. | Happy |

## 5. Sets (3, reusable)
- **A – Hero's kitchen at night:** counter with a stack of flat tortillas, bowls of filling, a fridge with a poster, a back door
  (Jay knocks here), windowsill with potted plants, a **big window looking onto the party street** (so the party is always
  visible behind the hero). Light variants: blue dawn, bright noon, night, morning.
- **B – Town street with party:** string lights, confetti, a little dance floor, speakers without logos, the dancing NPC. At
  midnight the road is covered by a **street-sized tortilla** with a heap of filling in the middle.
- **C – Competition stage on the town square:** small stage, banner "GOLDEN TORTILLA" (made-up event, no brand), a row of
  folding tables, the gold tortilla trophy on a stand, crowd in front. Can share the back wall/lights with set B.

## 6. Shot list
See `ANIMATOR.md` (v2: 46 camera setups, a shot per beat with times).

## 7. YouTube package (in `script.json`)
- **Title (38 chars, ≠ first line):** I folded so fast I blew away the judge
- **Description:** "My whole town parties every night. I stay home and fold burritos for the big contest. It did not go to plan." /
  "A made-up story."
- **Hashtags:** #storytime #burrito #shorts
- AI label: not needed (clearly animated, voice imitates no real person).

## 8. Open questions for the Director
- Time relevance is weak (no holiday in the text). Suggested window: Thanksgiving weekend, when "party every night" fits.
- The judge's landing at the party is no longer spoken; it is only planted in the picture (he dances next to the Dancer at
  `giant`). Check on the stills/render that viewers catch it before "And the judge? A perfect ten."
