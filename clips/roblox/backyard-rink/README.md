# Backyard Rink (TOBY'S CRAZY WORLD)

**Channel:** `roblox` (TOBY'S CRAZY WORLD, @TOBYSCRAZYWORLD, see `design/ny-retning-roblox.md`) · **Style:** `roblox3d`
**Premise (Marcus, kept):** "Every year Toby wants to go ice skating, but the rink is always closed or melted."
**Time hook:** a record-warm start to December, then the season's coldest air around 16–18 Dec (trend report #20, AccuWeather 8/12, a forecast only). The spoken text says only "Warmest December ever" and "Coldest night of the year". These are story lines, not weather claims, and the title promises neither.
**Post window:** **Sat 19 Dec 2026, 11:00 ET** (first weekend of winter break, just after the cold arrives). Keep it at least a day away from *Penguin Walk* (Thu 17/12, also ice). Fallback: Mon 21/12, 15:00 ET. The Director decides.
**Refrain:** `GLIDE` (anime shout, `"refrain_kana": "グライド"`, jf_alpha). Each GLIDE is one skating push. In refrains 1–3 the push goes nowhere (a splash in the puddle-rink, then tiny training slides). In refrains 4–5 it is a real glide. There are 5 refrain beats.
**Version:** v3 (12 Dec 2026). **126 words** (101 story + 25 refrain), 18 beats. **Measured with `--prepare` on this folder: paced voice 40.07 s + 1.5 s tail = 41.57 s** (`build/timeline.json`).
**Fiction:** fully made up, so it needs no fact check. No brands: the ice machine is a generic blue box with no text, and the peas, waffles, toaster and pool float are plain. No real places or people.

## 1. Plot spine
1. **Goal + problem (0–3 s):** "I own seven pairs of skates. The rink never opens." Frame 0: Toby in new skates, ankle-deep in the puddle-rink under a CLOSED sign, with seven pairs of skates hanging on the boards.
2. **Running gag (rule of three):** Year one, it melted. Year two, it broke. Year three, a man went fishing in it. Afterline: "He caught my skate."
3. **Training (rule of three):** a frozen birdbath (one foot, tiny circles: the plant), frozen peas, frozen waffles taped under his sneakers. Afterline: "Mom toasted my skates."
4. **Defeat:** "Warmest December ever. The rink was a puddle. Again." His hardest push ends in a soft slide onto his bottom in the water. "Jay floated by on a pool float."
5. **Grandma (Gandalf):** she taps her thermometer (the red line drops) and points at the garden hose: **"Stop waiting for ice. Make it."** Then she goes inside. She never touches the hose.
6. **Triumph:** "Coldest night of the year. I flooded the yard. All night." Toby does it alone with the hose. At sunrise his GLIDEs finally work. "Birdbath training. Perfect spin." The silly training pays off. "My old skates fit the whole street." The six outgrown pairs get handed out, and the whole street skates on his rink.
7. **Payoff + loop:** "I own seven pairs of skates. And one rink." This plays over the sunrise wide of the backyard rink, with an OPEN sign on the fence (the flip of CLOSED). Then a 1.5 s wordless tail with **CAN YOU SKATE? YES OR NO**, and a loop whip to frame 0 in the last ~0.3 s.

**The flip:** "The rink never opens." becomes "And one rink." The seven pairs of skates he could never use become the skates for the whole street.

## 2. Five hooks (Scriptwriter's scores, the Director decides)
Scores: Stop / Clarity / Curiosity / Mute (overlay + picture) / Honesty.

| # | Hook (spoken from 0.0 s) | Overlay | Formula | S | C | Cu | M | H | **Total** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **I own seven pairs of skates. The rink never opens.** | SEVEN WINTERS. STILL CLOSED. | Number + paradox (goal and wall in one line) | 4 | 5 | 5 | 4 | 5 | **23** |
| 2 | A man went fishing in my ice rink. | THE RINK MELTED. AGAIN. | Absurd image | 5 | 3 | 5 | 4 | 3 | **20** |
| 3 | Seven winters, I bought skates. Seven winters, the rink melted. | I'VE NEVER SKATED | Repetition | 3 | 5 | 3 | 4 | 5 | **20** |
| 4 | I trained on frozen waffles for a rink that never opens. | MOM ATE MY SKATES | Absurd training | 4 | 3 | 4 | 3 | 5 | **19** |
| 5 | Warmest December ever. My ice rink is a puddle. | NO ICE. AGAIN. | Time-relevant situation | 3 | 5 | 3 | 5 | 4 | **20** |

**Pick: #1 (23/25), overlay SEVEN WINTERS. STILL CLOSED.**
- The first word "I" plus "seven pairs of skates" gives an exact number at once. "The rink never opens." gives the wall, and the first GLIDE comes at 2.96 s.
- The overlay adds the time span ("seven winters") instead of repeating the line.
- **Mute test:** skates in a puddle under a CLOSED sign reads with no sound. Mute is 4, not 5, because the water must read as a melted rink: white boards, a puddle, reflections.
- **Honesty:** the clip pays off the open loop ("will he ever skate?") with a real rink and a real skate.
- **Why not the others:**
  - #2 is a 1-second side gag, not the story.
  - #3 has weaker curiosity.
  - #4 needs sound to work.
  - #5 starts on the weather, not on Toby.
- **The YouTube title** ("Our rink melted seven winters in a row") differs from every hook.

## 3. Script (measured beat start times from `build/timeline.json`)
| # | Beat id | Text | Words | hl | Start (s) |
|---|---|---|---|---|---|
| 1 | `hook` | I own seven pairs of skates. The rink never opens. | 10 | seven · never | 0.00 |
| 2 | `refrain1` | Glide, glide, glide, glide, glide. | 5 | Glide | 2.96 |
| 3 | `rink` | Year one, it melted. Year two, it broke. | 8 | melted · broke | 4.08 |
| 4 | `fishing` | Year three, a man went fishing in it. He caught my skate. | 12 | fishing · skate | 6.85 |
| 5 | `train` | So I trained. | 3 | trained | 10.01 |
| 6 | `refrain2` | Glide, glide, glide, glide, glide. | 5 | Glide | 11.04 |
| 7 | `training` | The birdbath. Frozen peas. Frozen waffles. | 6 | birdbath · waffles | 12.17 |
| 8 | `mom` | Mom toasted my skates. | 4 | toasted | 15.45 |
| 9 | `warm` | Warmest December ever. The rink was a puddle. Again. | 9 | Warmest · Again | 17.04 |
| 10 | `refrain3` | Glide, glide, glide, glide, glide. | 5 | Glide | 20.51 |
| 11 | `jay` | Jay floated by on a pool float. | 7 | Jay · float | 21.66 |
| 12 | `grandma` | Grandma pointed at the hose. Stop waiting for ice. Make it. | 11 | hose · Make | 23.63 |
| 13 | `hose` | Coldest night of the year. I flooded the yard. All night. | 11 | Coldest · flooded | 27.49 |
| 14 | `refrain4` | Glide, glide, glide, glide, glide. | 5 | Glide | 31.02 |
| 15 | `spin` | Birdbath training. Perfect spin. | 4 | Birdbath · spin | 32.18 |
| 16 | `street` | My old skates fit the whole street. | 7 | old · whole | 34.47 |
| 17 | `refrain5` | Glide, glide, glide, glide, glide. | 5 | Glide | 36.39 |
| 18 | `loop` | I own seven pairs of skates. And one rink. | 9 | seven · rink | 37.49 (voice ends 40.07, +1.5 s tail = **41.57**) |

**Refrain gaps:** 8.1 / 9.5 / 10.5 / 5.4 s. The last gap is short on purpose, because the climax speeds up after the wisdom (as in *Penguin Walk* and *Biggest Snowman*).

**Iterations (measured with Kokoro):**

| Version | Words | Total with tail | Change |
|---|---|---|---|
| v1 | 124 | 41.22 s | First draft. Refrain 2 → 3 gap was 11.0 s. |
| v2 | 127 | 42.37 s | Moved Jay after the defeat refrain ("Jay floated past me. On a pool float."). |
| v3 (final) | 126 | **41.57 s** | Jay line merged into one sentence. |

## 4. Recipe notes
- **Refrain arc (GLIDE = one push, every time):**
  1. Five past winters, Toby getting smaller each time. He pushes, splashes, and goes nowhere.
  2. Training: tiny birdbath circles, a peas scoot, waffle slides of a few inches.
  3. Defeat: splash ×4, then a soft slide onto his bottom in the puddle.
  4. Sunrise on the backyard ice. Real long glides, ending in the spin.
  5. The whole street glides in a circle on his rink.
- **Echoes:**
  - "seven pairs of skates" (hook → loop).
  - CLOSED sign → OPEN sign.
  - "The birdbath" (training) → "Birdbath training. Perfect spin." The tiny one-foot circles were spin practice all along.
  - The fisherman and the pool float come back in the finale.
- **Rule of three, twice, each with a twisted third and a dry afterline:**
  1. melted / broke / **a man went fishing in it** → "He caught my skate."
  2. birdbath / peas / **waffles** → "Mom toasted my skates."
- **Grandma (stilbibel 9 Dec):**
  - She is planted in frame 0: on the bench by the rink, watching a thermometer, not the rink.
  - The hose is planted in `train`, coiled on its reel.
  - Her line is 6 words, calm, with a ~0.4 s hold on her knowing smile.
  - Her two small actions: she taps the thermometer, then points at the hose and the lawn. Then she goes inside.
  - Toby floods the yard alone all night. She only watches from the kitchen window.
- **Jay:** floats on the puddle-rink (friendly, not mocking), then skates with his pool float in the finale.
- **Dancer:** left out on purpose. No role fit without copying *Penguin Walk*'s "dancer turns it into a dance" ending.
- **Fresh vs. earlier clips:**
  - No butter or sock floor (*Penguin Walk*, the WHEE premise).
  - The training is a birdbath, peas and waffles.
  - "Seven winters" avoids *First Flake*'s "six years straight".
  - GLIDE has 0 refrain hits in `clips/roblox/*` or any used list in the report history. It appears once as a plain word, in a shot-list cell of penguin-walk's README.
  - The skating-rink premise T12 SKRRT (hockey stop) was never made, and this story has a different spine.
- **Engine note:** the word "glide" appears in no story line, so no stray GLIDE! pops.
- **Spoken-text check (scripted):**
  - Words only, with no digits, symbols, hyphens, questions or ellipses.
  - The spoken text has no apostrophes.
  - No "In this town", "while they're out partying", "except me" or "Follow for more".
- **Safety / advertiser-friendly:**
  - The only fall is a soft cartoon sit in ankle-deep water. No head touches anything.
  - The puddle is a shallow rink floor, not a pond or lake, and there is no thin ice anywhere.
  - Flooding is a garden hose on a flat lawn inside low wooden boards, with the porch light on.
  - Nobody mocks Toby: Jay waves, and the street joins.

## 5. Cast and sets (for the Animator)
- **Toby:** `Toby()`, deadpan throughout. Needs:
  - white skates, plus five smaller pairs for the flashbacks (blue, green, red, yellow)
  - a push pose
  - a soft sit in the water
  - holding the hose
  - a one-leg glide and a tight spin
  - the tiniest smirk only in the loop insert
- **Grandma:** the wishbone-grandma look (purple cardigan, grey bun, round gold glasses, pearls) plus a knitted scarf, a porch thermometer on a stick or post, and a mug. Faces: calm `smug` and a knowing smile.
- **Jay:** `Jay()` with sunglasses, shorts and a pink pool float. In the finale he wears the red skates.
- **Mom:** a generic Blox mom in a warm sweater, with a plain toaster.
- **Fisherman:** a townie with a bucket hat, vest, folding chair and rod. **Mechanic:** a townie by the ice machine.
- **Townies:** ×6–8, kids and neighbours, for the warm street and the finale.
- **Bird:** a small simple bird (birdbath, fence, Toby's cap).
- **Sets (3):**
  1. **Town rink:** white boards, a gate with a CLOSED sign, a bench, and a shallow puddle with reflections. A generic blue ice machine appears in one shot.
  2. **Toby's backyard + porch:** fence, birdbath, hose reel, thermometer, and kitchen window. It goes from a green lawn, to night flooding, to a shiny ice rink inside wooden boards, with an OPEN sign at the end.
  3. **Kitchen** (existing) and the **warm street** with Christmas lights and green lawns (existing neighbourhood).
- **Light:**
  - Bright warm daylight for the melted rink.
  - Dusk for Grandma.
  - Deep blue night with stars (never black) for the flooding.
  - Sunrise orange/pink for the triumph and payoff, so the ice gleams with strong specular streaks.
