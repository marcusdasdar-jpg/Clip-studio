# First Flake (TOBY'S CRAZY WORLD #11)

**Channel:** `roblox` (TOBY'S CRAZY WORLD, @TOBYSCRAZYWORLD, see `design/ny-retning-roblox.md`) · **Style:** `roblox3d`
**Premise:** Idea Scout **T55 ⭐ BLEH "First flake"** (`crew/trendrapport.md`, report #13, 3 Dec 2026): the house rule says the first snowflake on your tongue picks dinner, Toby has lost six years in a row, and this December it only rains.
**Post window:** the day the first big snow hits the Midwest/Northeast, **15:00 ET (21:00 dansk tid)**. Earliest ~14–16 Dec 2026 (forecast only, models disagree), else the first week of January 2027. Not tied to Christmas, so it also works after the Actions minutes reset on 1 Jan (budget: report #13 says ~1 render left in December, reserved for #10).
**Voice:** Kokoro `am_puck`, paced (`engine3d/tts_paced.py`), deadpan. The refrain is high and fast in one breath (Marcus 26 Nov) · **Captions:** one word at a time, keywords yellow
**Refrain:** `BLEH`. Each word is one tongue snap: tongue out, flat face, something lands (or, in refrain 4, misses) with a tiny "tink". 5 times, each its own beat; the refrain IS the action.
**Version:** v1.1 (3 Dec 2026, Director: "Mom says," cut to shorten the refrain 3→4 gap). **Length:** 116 words (91 story + 25 refrain; v1.2: "Everybody ran out." cut by the Director after --prepare gave 45.35 s), 20 beats → **about 40–41 s of speech + 1.5 s wordless tail ≈ 41.5–42.5 s** (calibrated model from the closet-shove README: 0.176 s/word + 0.585 s/sentence + 0.15 s/beat, refrain about 1.05 s, minus ~0.16 s for each short staccato sentence; raw 42.9 s × 0.94, the real/estimate ratio closet-shove showed). Kokoro is not installed in this container, so the Animator must run `--prepare` to get the real timings.
**Fiction:** fully made up. **Fiktion – ingen faktapåstande.** No brands, no real places or people, no known songs, no fact check needed. Why now: `crew/trendrapport.md` report #13 (record-late first snow in the North, wet December, first flakes forecast mid-December; all weather is forecast).

## 1. Plot spine (the one thing a 14-year-old must follow)
1. **Rule + conflict (0–4 s):** House rule: first snowflake on your tongue picks dinner. I've lost six years straight. (Impossible rule in line 1, conflict before 5 s, the Roblox story engine, without the "In this town" words.)
2. **Obsession:** I trained. Popcorn, sprinkles, Dad's toast ("He wasn't done."). **Plant:** the popcorn WOBBLES on its way down in refrain 1, and Toby leans to read it.
3. **The wait:** it rained Monday, Tuesday, all of December. I caught all of it. On-screen day counter (DAY 1 → DAY 22). "Still raining."
4. **Defeat:** Day 23, white flakes past the window. Toby sprints out and catches them. It's paper; the sister cut them out. Mom: "Paper doesn't count." Still raining.
5. **Twist:** that night, real snow (hard cut grey → white). The whole family runs out in pajamas, tongues out (picture only since v1.2). The sister has a net. The first small flakes land everywhere except Toby's tongue, and one lands in her net. "Nets don't count."
6. **Triumph:** one big flake. It wobbles like the popcorn. Toby steps left → BLEH. He wins for the first time.
7. **Payoff + tail:** "And I pick… cereal." The family groans. Payoff image: the family eating cereal at the kitchen table while it snows outside, the sister holding her yellow umbrella over her bowl. "Cereal for a week. For them, still raining." ~1.5 s wordless tail on that picture, loop whip only in the last ~0.3 s.

**Why this works:** the stakes are tiny ("cereal") and the obsession is total, which is Toby's whole character. The skill from the training (reading the wobble) is what wins, so the triumph is earned, not luck. **Patterns avoided:** no party breaks, no street comes over, no trip to Grandma's, no rescue. Not an "Every…/Everybody…/In this town" opener.

## 2. Five hooks (Scriptwriter's suggested scores; Director decides)
Scores: Stop / Clarity / Curiosity / Mute (overlay + picture) / Honesty. Overlays are 2–4 words (style bible 1 Dec) and add to the line instead of repeating it.

| # | Hook (spoken from 0.0 s) | Words | Overlay | Formula | Stop | Clar. | Cur. | Mute | Hon. | **Total** |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **House rule. First snowflake on your tongue picks dinner. I've lost six years straight.** | 14 | FIRST FLAKE WINS | Impossible rule + losing streak | 5 | 5 | 5 | 4 | 5 | **24** |
| 2 | It's rained all December. I've trained all year for one snowflake. | 11 | STILL NO SNOW | Obsession vs. world | 4 | 4 | 4 | 5 | 5 | **22** |
| 3 | My family has a snow rule. Tongue out. Winner picks dinner. | 11 | SIX YEARS. ZERO FLAKES. | Rule, staccato | 4 | 4 | 4 | 4 | 5 | **21** |
| 4 | Whoever catches the first snowflake picks dinner. It's December. It's raining. | 11 | DAY TWENTY THREE (or "DAY 23") | Rule + broken world | 3 | 5 | 4 | 4 | 5 | **21** |
| 5 | My little sister has caught the first snowflake six years in a row. | 13 | MY TONGUE IS READY | Rival | 4 | 4 | 4 | 4 | 4 | **20** |

**Pick: #1 (24/25), overlay FIRST FLAKE WINS.** First word "House" at 0.00 s; the impossible rule is complete at ~2.5 s, and the conflict ("lost six years straight") lands at ~4 s, before the 5 s mark the Roblox story outliers use. The first BLEH comes at ~5.5 s. Mute test: an extreme close-up of a deadpan kid with his tongue out in pouring rain, a laughing sister under a yellow umbrella, and FIRST FLAKE WINS reads on its own ("he's waiting for snow, and it's raining"); the "picks dinner" stake is audio-only, which is why Mute is 4. It shortens the Idea Scout's line from 16 to 14 words ("in a row" → "straight") to save ~0.4 s; if the Director prefers "six years in a row", it costs +2 words. Honesty 5: he does win, and the dinner really is cereal. **Backup: #2** (best mute picture, but no stake in the first line). #4's overlay needs a digit, so it would have to be written out on screen. #5 overpromises a sister duel (in the clip the whole family competes). The YouTube title is not any of the hooks.

## 3. Script v1 (one line per beat)
Times are **estimates** (raw model, before the ×0.94 correction); replace them with `build/timeline.json` after `--prepare`.

| # | Beat id | Text | Words | hl | Est. time (s) |
|---|---|---|---|---|---|
| 1 | `hook` | House rule. First snowflake on your tongue picks dinner. I've lost six years straight. | 14 | snowflake · dinner · six | 0.0–4.2 |
| 2 | `train` | So I trained. | 3 | trained | 4.2–5.5 |
| 3 | `refrain1` | Bleh, bleh, bleh, bleh, bleh. | 5 | Bleh | 5.5–6.7 |
| 4 | `caught` | I caught popcorn. Sprinkles. Dad's toast. | 6 | popcorn · Sprinkles · toast | 6.7–9.5 |
| 5 | `done` | He wasn't done. | 3 | done | 9.5–10.7 |
| 6 | `rain` | It rained Monday. Tuesday. All of December. | 7 | Monday · Tuesday · December | 10.7–13.7 |
| 7 | `refrain2` | Bleh, bleh, bleh, bleh, bleh. | 5 | Bleh | 13.7–14.9 |
| 8 | `caughtall` | I caught all of it. Still raining. | 7 | all · raining | 14.9–17.5 |
| 9 | `day` | Day twenty three. White flakes. | 5 | twenty · White | 17.5–19.7 |
| 10 | `refrain3` | Bleh, bleh, bleh, bleh, bleh. | 5 | Bleh | 19.7–20.9 |
| 11 | `paper` | Paper. My sister made them. | 5 | Paper · sister | 20.9–22.9 |
| 12 | `count` | Paper doesn't count. Still raining. | 5 | doesn't · raining | 22.9–25.5 |
| 13 | `night` | That night, real snow. | 4 | night · snow | 25.5–27.0 |
| 14 | `net` | Dad. Mom. My sister, with a net. | 7 | Dad · Mom · net | 28.0–30.8 |
| 15 | `refrain4` | Bleh, bleh, bleh, bleh, bleh. | 5 | Bleh | 30.8–32.0 |
| 16 | `nets` | Nets don't count. | 3 | Nets | 32.0–33.3 |
| 17 | `flake` | One big flake. It wobbled like popcorn. I stepped left. | 10 | big · popcorn · left | 33.3–37.0 |
| 18 | `refrain5` | Bleh, bleh, bleh, bleh, bleh. | 5 | Bleh | 37.0–38.2 |
| 19 | `pick` | And I pick... cereal. | 4 | pick · cereal | 38.2–40.2 |
| 20 | `loop` | Cereal for a week. For them, still raining. | 8 | week · raining | 40.2–42.9 (+1.5 s tail) |

**Total: 116 words** (91 story + 25 refrain; Director cut "Everybody ran out." 3 Dec after the Animator's --prepare showed 45.35 s, the run-out picture carries it; Director cut "Mom says," 3 Dec, Mom's ruling is shown on screen), 20 beats, longest sentence 7 words (in the hook), most sentences 1–5 words. `"tail": 1.5` is set in `script.json`.

## 4. Recipe notes
- **Refrain (Marcus' 26 Nov rule):** 5 beats at about 5.5 / 13.7 / 19.7 / 30.8 / 37.0 s (gaps 8.2 / 6.0 / 11.1 / 6.2 s). Fast, high, one breath. Every BLEH is a tongue snap with a flat face, and each refrain looks different:
  (1) kitchen training: popcorn, sprinkle, toast corner (popcorn **wobble** planted) → (2) raindrops, the DAY counter jumping 5/9/14/19/22 → (3) white "flakes" on the lawn, the 5th is clearly **paper** → (4) night, real snow: five snaps, five misses (Dad's nose, Mom's beanie, the Dancer's sunglasses, Toby's own forehead, **the sister's net**) → (5) **the win**: the big flake lands, then the sky opens and he catches four more while the family gets nothing.
- **Running phrase, lands differently: "Still raining."** (1) literal weather, day 22 ("I caught all of it. Still raining.") → (2) defeat: the paper flakes go soggy and the rain returns → (3) mood: snow everywhere outside, but **for them** (the family stuck eating cereal) it's still raining; the sister holds her yellow umbrella over her bowl indoors (callback to frame 0).
- **Second echo: "doesn't count."** Mom's ruling "Paper doesn't count." is turned around by Toby: "Nets don't count." (the rule protects him this time).
- **Rule of three with a twisted third + dry afterline (three chains):**
  1. I caught popcorn / sprinkles / **Dad's toast** → "He wasn't done."
  2. It rained Monday / Tuesday / **all of December** → "I caught all of it."
  3. Dad / Mom / **my sister, with a net** → (refrain 4) → "Nets don't count."
- **Plant and payoff:** the popcorn wobble (refrain 1, low angle so the side-to-side drift reads) → "It wobbled like popcorn." (0.4 s flashback insert) → one calm step left → win. The yellow umbrella (frame 0) → the umbrella over the cereal bowl in the last picture. The tally card by the front door (hook) can get Toby's first mark in the payoff if there is room.
- **Line and picture never contradict (review #8):** "He wasn't done." = Dad holding a crust, not a full toast. "White flakes." = flakes a bit too big and slow (honest clue, not obviously paper yet). "Nets don't count." = Mom nods, the net droops; the sister does NOT win. "One big flake." = after refrain 4 the snow pauses, only ONE flake in the air. "For them, still raining." = glum family + umbrella; it is clearly snowing outside.
- **Payoff rule (style bible 2 Dec):** the last beat shows the payoff picture (cereal table, snow behind the window), never the loop picture. ~1.5 s wordless tail on it (Toby crunches, flakes fall). Loop whip to frame 0 only in the last ~0.3 s. Loop: "…still raining." → frame 0 is Toby in the rain, and the umbrella matches.
- **Spoken-text check (validated with a script):** words only, no digits, symbols or hyphens ("Day twenty three" is two spoken words, the counter on screen can show "DAY 23"). Apostrophes only in "I've", "Dad's", "wasn't", "doesn't", "don't" (same kind as "You've", "hasn't", "don't" in rendered clips). One ellipsis in "And I pick... cereal." – the engine splits it into two sentences ("And I pick..." / "cereal."), so there is a ~0.36 s pause before "cereal."; the "..." token has no letters and is skipped in the word-count check. No questions, no "Follow for more", none of: "In this town", "by the way", "huss", "Ahh almost", "It's time", "Not yet". No real places (no Rochester/Minnesota).
- **Engine restriction – the word "bleh":** `tts_paced.py` turns any sentence made only of the refrain word into the pitched-up hit, and `studio3d.py` draws any caption word equal to the refrain as the big "BLEH!" pop with a swish sound. So **"bleh" must never appear in story lines** (it does not). The hit is synthesised once from "Bleh!" and reused for every word – the Animator should listen to it after `--prepare` (Kokoro has never said "bleh" in our clips).
- **Safety / advertiser-friendly:** only **falling** things are caught (popcorn, sprinkles, toast corner, raindrops, paper, flakes). Nobody licks metal, nobody eats snow off the ground or the lawn. The sister's scissors are craft scissors, only seen cutting paper at her window. Toby runs out in socks + pajama top on a wet lawn (comic, not dangerous). No brands on the popcorn, sprinkles, cereal box, umbrella or net; the cereal box is plain white with a drawn bowl. No known songs.

## 5. Cast and sets (for the Animator)
- **Toby:** `Toby()` from `engine3d/cast.py`. New face **`tongue`** (tongue out, flat eyes; additive only, like `puff`/`sideeye`). Deadpan throughout; `shocked` only at "White flakes" (the one time he hopes), tiny smirk allowed in the tail.
- **Dad:** the static-zap/wishbone look (`Blox("dad", skin="light", shirt="#3B6FB6", …)`); striped pajamas + robe at night. Faces: `happy` tossing popcorn, `shocked` at "He wasn't done.", `laugh` at "count", `sad` at "cereal".
- **Mom:** the closet-shove look (teal sweater `#2E8B87`, bun); plaid pajamas + beanie at night. Faces: `smug` at "Paper doesn't count.", nod at "Nets don't count.", `sad` at the table.
- **The sister (new, no name, just "my sister"):** smaller Blox (≈0.8 scale), e.g. `Blox("sister", skin="tan", shirt="#F2C14E" (yellow raincoat by day), pants="#2F4A7A", hair=("pigtails" or the nearest existing style, "#5A3A22"))`, **bright yellow umbrella** (hero prop), scissors + paper snowflakes, butterfly net at night. Faces: `laugh`, `smug`, `sad`.
- **Dancer:** `Dancer().dance(t)` in every set: outside the kitchen window in the rain (done, caught), on the sidewalk in the rain (rain, refrain 2), dancing on the snowy lawn at night with his tongue out (night, refrain 4: a flake lands on his sunglasses and he keeps dancing), behind the kitchen window in the falling snow (loop + tail). Background, never the turn.
- **New simple props:** rain particles (new in the engine), raindrop/"tink" sparkle, popcorn pieces, rainbow sprinkles + shaker, toast slice + crust, plain popcorn bowl, a wall calendar with crossed-out days, the on-screen **DAY counter** (plain blocky white text top left, like a zombie diary, our own look), **paper snowflakes** (cut-out pattern readable), craft scissors, **butterfly net**, the **hero snowflake** (big, clearly six-pointed, readable on a phone), the "FIRST FLAKE" paper crown + tally card by the front door, cereal bowls + spoons + a plain cereal box, pajamas, slippers, beanie, robe, towel.
- **Sets (3, as in the report):** (1) **Front lawn + driveway** of the family house (reuse the house from *Christmas Lights* or *Snow Shovel*), grey rain by day and blue-white snow at night (never black sky; warm porch light). (2) **Kitchen** (training + payoff table, big window to the yard). (3) **The sister's first-floor window**, seen from outside as part of the house.
- **Light:** grey-blue and wet for days 1–23 (puddles, reflections), then the hard cut to the blue-white snowy night (the "It's Time" grey → white reveal mechanic; we borrow only the cut), and a warm, bright kitchen with white snow behind the window for the payoff.

## 6. Shot list (short; full notes in `see`)
New shot about every 1.5–2 s outside the refrains, one shot per phrase in the rule-of-three beats, ECU of the tongue/face on every BLEH (POV is impossible for a tongue, so use low angles under the falling object and extreme close-ups).

| Beat | Set | Shots | Dancer |
|---|---|---|---|
| hook | lawn, rain | **frame 0: ECU Toby tongue out in pouring rain, sister laughing under yellow umbrella behind** → CU FIRST FLAKE crown + tally card (none for Toby) → ECU Toby deadpan, a drop hits his tongue | sidewalk, rain |
| train | kitchen | Toby in wide stance, tongue out; Dad with popcorn bowl | outside window |
| refrain1 | kitchen | popcorn (wobble) / popcorn far / sprinkle / two popcorn, takes left / toast corner | – |
| caught | kitchen | popcorn → sprinkles → Dad's toast gone | outside window |
| done | kitchen | CU Dad with a crust, `shocked` | outside window |
| rain | lawn / street / kitchen window | DAY 1 → DAY 2 → calendar all crossed out | sidewalk |
| refrain2 | bus stop / backyard / porch | raindrops on the tongue, DAY 5 / 9 / 14 / 19 / 22 | at the bus stop |
| caughtall | kitchen window | soaked Toby with towel, sister passes dry with umbrella → wide grey rain | – |
| day | bedroom window | DAY 23, white flakes past the glass, Toby `shocked`, sprints | – |
| refrain3 | lawn | four "flake" catches, 5th low angle reveals **paper** | – |
| paper | lawn → sister's window | ECU paper on tongue → tilt up: sister with scissors, tossing more | – |
| count | porch / lawn | Mom `smug`, Dad laughs → soggy paper, rain returns | – |
| night | lawn, **hard cut** to snowy night | door flies open, family runs out in pajamas | already dancing on the sidewalk, tongue out |
| net | lawn | Dad → Mom → sister with butterfly net (`smug`), Toby in the middle | behind |
| refrain4 | lawn | five snaps, five misses: Dad's nose / Mom's beanie / Dancer's sunglasses / own forehead / **sister's net** | catches one on his glasses |
| nets | lawn | Toby slow head turn → Mom nods, net droops | behind |
| flake | lawn under porch light | ONE big flake drifting, wobble + 0.4 s popcorn flashback → top shot: family leans right, Toby steps left | behind |
| refrain5 | lawn | slow-mo ECU: flake on tongue, `tink` → heavy snow, four more catches, family gets nothing | dancing in the snow |
| pick | lawn | CU Toby, pause → whip to family groaning, net dropped | behind |
| loop | kitchen table, snow outside | **payoff**: glum family with cereal, sister's umbrella over her bowl, Toby eating; hold through tail → whip to frame 0 in the last 0.3 s | behind the window in the snow |

## 7. YouTube package (in `script.json`)
- **Title (41 chars, first person, ≠ hook):** I trained all year to catch one snowflake
- **Description:** "House rule: the first snowflake on your tongue picks dinner. I've lost six years in a row. So I trained. Then it rained all of December." / "A made-up story. Who wins the first snowflake at your house?"
- **Hashtags (3):** #storytime #firstsnow #shorts
- **Hook overlay:** FIRST FLAKE WINS (frame 0 to 2.5 s, drawn by `studio3d.py`)
- **Upload:** the day the first big snow hits the Midwest/Northeast, **15:00 ET (21:00 dansk tid)**; earliest ~14–16 Dec 2026 (forecast), else the first week of January 2027.
- AI label: not needed (clearly animated fiction, the voice imitates no real person).

## 8. Open questions for the Director
- **Refrain gap 3 → 4 is ~11 s** (paper, count, night, net). If it feels slow: cut "Mom says," (Mom's face carries it, −0.4 s), or move "Everybody ran out." into the picture only (−0.9 s).
- **Refrain 4 is five misses, not catches.** Every BLEH is still the same visible tongue snap (the action), and the misses are the tension before the win (fail → twist → triumph) and set up "Nets don't count." If the Director wants catches only: refrain 4 = Toby catches five snowflakes that turn out to be **the sister's paper again**, thrown from her window at night (but that repeats refrain 3).
- **"And I pick... cereal."** is the only ellipsis in our scripts so far. If the TTS stumbles on it, fallback: "And I pick. Cereal." (same words, same pause).
- **Hook word count:** "straight" vs the Idea Scout's "in a row" (+2 words, ~0.4 s).
