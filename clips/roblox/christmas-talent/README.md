# Christmas Talent (TOBY'S CRAZY WORLD #6)

**Channel:** `roblox` (TOBY'S CRAZY WORLD, @TOBYSCRAZYWORLD, see `design/ny-retning-roblox.md`) · **Style:** `roblox3d`
**Premise (Marcus, kept):** everybody in the little town has a Christmas talent, but Toby has none. At the end it turns out Toby has always had the talent.
**Spine:** the Director's draft (SPLAT, "Not a talent.", the bagged star at the tree lighting, "That's aim. You've had it since you were two."), kept and tightened.
**Post window (suggestion):** Sat 12 Dec or Sun 13 Dec 2026, 11:00 ET (the second tree-lighting weekend, per `crew/trendrapport.md`). Works until Christmas, so it can move to any free slot in the render budget.
**Voice:** Kokoro `am_puck`, paced (`engine3d/tts_paced.py`), deadpan; refrain high and fast in one breath · **Captions:** one word at a time, keywords yellow
**Refrain:** `SPLAT` (one snowball hitting one thing). 5 times, each its own beat, and every SPLAT is one visible hit. SPLAT is not in the used list at the top of `crew/trendrapport.md` and no earlier clip uses it as a refrain (it only appears as a sound effect in wishbone-grandma).
**Version:** v1 (1 Dec 2026). **Length:** 135 words (110 story + 25 refrain), 18 beats → **about 43.5 s estimated** (calibrated on the measured timings of christmas-lights and eleven-coats; Kokoro is not installed in this container, so `--prepare` must be run by the Animator to get the real timings).
**Fiction:** fully made up. **Fiktion – ingen faktapåstande.** No brands, no real places or people, no known Christmas songs, no fact check needed.

## 1. Plot spine (the one thing a 14-year-old must follow)
1. **Setup / goal:** everybody in my town has a Christmas talent. Mine is snowballs (I hit everything). Mom: not a talent. Friday is the tree lighting.
2. **The town's talents:** Grandma knits a sweater in one minute, Jay sings, the dancing guy never stops. My turn at rehearsal: I hit a can, a bell, and Jay mid song.
3. **Defeat:** I try their talents. Knitting ties me to the couch, singing makes every dog howl. Not a talent. I end up alone in the backyard, knocking things off a snowman, one by one.
4. **Turn:** Friday, the tree lights up, but the star still has its plastic bag on. Ladder too short, fire truck stuck, Grandma just knits faster.
5. **Triumph:** five snowballs, the bag slides off on the fifth, the star lights up, everybody cheers. Grandma: that's aim, you've had it since you were two. Mom: okay, that's a talent.
6. **Loop:** "Everybody has a talent. Mine is aim." → "Everybody in my town has a Christmas talent. Mine is snowballs."

The turn is said once, plainly, and the fix is visible (a bag on a star, a snowball knocks it off). The "always had it" payoff is shown as a two-second flashback of toddler Toby ringing a bell with a tiny snowball.

## 2. Five hooks (Scriptwriter's suggested scores; Director decides)
Scores: Stop / Clarity / Curiosity / Mute (overlay + picture) / Honesty.

| # | Hook (spoken from 0.0 s) | Overlay | Formula | Stop | Clar. | Cur. | Mute | Hon. | **Total** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **Everybody in my town has a Christmas talent. Mine is snowballs.** | I HIT EVERYTHING | World + why I'm different (talent vs. "non-talent") | 4 | 5 | 4 | 5 | 5 | **23** |
| 2 | I hit everything with snowballs. Mom says it's not a talent. | NOT A TALENT, SAYS MOM | Running phrase first, verdict as conflict | 4 | 5 | 4 | 4 | 5 | **22** |
| 3 | I can't knit. I can't sing. I can hit a bell. | MY ONLY CHRISTMAS SKILL | Rule of three, twisted third | 4 | 3 | 4 | 4 | 5 | **20** |
| 4 | Grandma knits a sweater in one minute. I throw snowballs. | GRANDMA: ONE MINUTE SWEATER | Contrast with an absurd talent | 4 | 3 | 4 | 4 | 5 | **20** |
| 5 | My whole town is in the Christmas show. Not me. | NO TALENT. JUST SNOWBALLS. | Plain exclusion | 3 | 5 | 3 | 3 | 5 | **19** |

**Pick: #1 (23/25).** First word at 0.00 s, world + conflict in about 2.8 s, and it sets up the loop ("Mine is snowballs" → "Mine is aim"),
which is the whole point of the story (the non-talent was the talent). Mute test: frame 0 is a snowball knocking the hat off a snowman in the
foreground while the town practices behind it, overlay "I HIT EVERYTHING" (adds to the line, does not repeat it). Stop is 4, not 5, because
"Everybody in my town…" sits close to the "In this town" template that AI tools now mass-produce (`crew/trendrapport.md`, 1 Dec); the
concrete snowball hit in frame 0 and the fixed cast are what set it apart. If the Director wants to avoid that template completely,
**#2 (22/25)** is the backup: it opens with the running phrase and works with the same frame 0, but the loop to the last line is weaker.
The YouTube title is not any of the hooks.

## 3. Script v1 (beat by beat)
Times are **estimates** (calibrated model: 0.22 s per story word, 0.36 s between sentences, 0.46 s between beats, ~1.1 s per refrain).
Replace with `build/timeline.json` after `--prepare`.

| # | Beat id | Text | hl | Est. time (s) |
|---|---|---|---|---|
| 1 | `hook` | Everybody in my town has a Christmas talent. Mine is snowballs. | talent · snowballs | 0.0–2.8 |
| 2 | `refrain1` | Splat, splat, splat, splat, splat. | splat | 3.2–4.3 |
| 3 | `mom1` | Mom says, not a talent. | not | 4.8–5.9 |
| 4 | `show` | Friday is the tree lighting. | Friday · lighting | 6.4–7.5 |
| 5 | `talents` | Grandma knits a sweater in one minute. Jay sings. The dancing guy never stops. | minute · sings · stops | 7.9–11.7 |
| 6 | `refrain2` | Splat, splat, splat, splat, splat. | splat | 12.2–13.3 |
| 7 | `hits` | A can. A bell. Jay, mid song. He finished higher. | bell · Jay · higher | 13.7–17.0 |
| 8 | `tries` | I knitted myself to the couch. I sang. Every dog howled. | couch · howled | 17.5–20.6 |
| 9 | `mom2` | Not a talent. | Not | 21.1–21.7 |
| 10 | `refrain3` | Splat, splat, splat, splat, splat. | splat | 22.2–23.3 |
| 11 | `tree` | Friday, the tree lit up. The star still had its bag on. | lit · bag | 23.8–26.8 |
| 12 | `three` | Ladder, too short. Fire truck, stuck. Grandma knitted faster. | short · stuck · faster | 27.2–29.9 |
| 13 | `refrain4` | Splat, splat, splat, splat, splat. | splat | 30.4–31.5 |
| 14 | `star` | The star lit up. Everybody cheered. | star · cheered | 31.9–33.6 |
| 15 | `grandma` | Grandma says, that's aim. You've had it since you were two. | aim · two | 34.1–36.9 |
| 16 | `mom3` | Mom says, okay. That's a talent. | okay · talent | 37.3–39.0 |
| 17 | `refrain5` | Splat, splat, splat, splat, splat. | splat | 39.5–40.6 |
| 18 | `loop` | Everybody has a talent. Mine is aim. | talent · aim | 41.0–42.9 |

## 4. Recipe notes
- **Refrain (Marcus' 26 Nov rule):** 5 beats at about 3.2 / 12.2 / 22.2 / 30.4 / 39.5 s (gaps 9.0 / 10.0 / 8.2 / 9.1 s). Said fast, high, one breath.
  The refrain IS the action, and every SPLAT is one snowball hitting one harmless thing. It counts up the story:
  (1) random stuff on my street → (2) my "act" at rehearsal: can, bell, Jay's cap → (3) alone with the snowman: hat, nose, three buttons, perfect aim (the hidden talent, planted) → (4) the bag on the star, off on the fifth → (5) my real act: five bells, and Jay's high note on purpose.
- **Running phrase, lands differently: "Not a talent."** (1) Mom about snowballs → (2) Mom and Grandma about my knitting and singing → (3) "Mom says, okay. That's a talent."
- **Rule of three with a twisted third (four chains):**
  1. Grandma knits a sweater in one minute / Jay sings / **the dancing guy never stops** (the town's talents; the Dancer's "talent" is just being the Dancer).
  2. A can / a bell / **Jay, mid song** → dry afterline "He finished higher."
  3. I knitted myself to the couch / I sang / **every dog howled** (the failed talents).
  4. Ladder, too short / fire truck, stuck / **Grandma knitted faster** (the climax problem; nobody can reach the star).
- **"Always had it":** planted twice before it is said. Refrain 3 shows perfect, one-by-one aim on the snowman; the flashback on "since you were two" shows toddler Toby ringing a bell with a snowball.
- **Loop:** "Everybody has a talent. Mine is aim." → "Everybody in my town has a Christmas talent. Mine is snowballs." The last shot mirrors the hook frame, and Toby's last toss cuts straight into frame 0 (the snowball hitting the snowman's hat).
- **Callbacks:** "Friday" (show → tree lit up); Jay's cap (refrain 2 → refrain 5, now on purpose); the Dancer (never stops → dances in the starlight).
- **Spoken-text check:** words only, no digits, symbols or hyphens ("one minute", "two" as words). Apostrophes only in "that's", "You've", "That's" (one word each). No sentence over 8 words (the longest are the hook's first sentence and "Grandma knits a sweater in one minute.", 8 and 7). No questions, no "Follow for more". No lines from the reference (no "huss", "by the way", "X is fine. X is warm.").
- **Safety / advertiser-friendly:** every snowball hits a thing, never a face: mailbox flag, sign, birdhouse, mitten on a post, snowman, tin can, bell, wreath, Jay's cap (cap only, he is fine and sings higher), the bag on the star. Nobody climbs the tree or the ladder; the fire truck is only stuck in snow (no emergency, no siren needed). Yarn is never round a neck. The dogs howl, they are not hurt. No brands on the fire truck, banner or switch; no known Christmas songs (Jay sings wordless notes, bells play random notes).
- **Pattern check (Idéspejder warning):** no party breaking, no "whole street comes over", no trip to Grandma's house. The triumph is a public problem solved with the exact thing everybody called useless.

## 5. Cast and sets (for the Animator)
- **Toby:** `Toby()` from `engine3d/cast.py` (mustard beanie, green hoodie). Deadpan throughout; tiny smile only at `mom3`.
- **Jay:** `Jay()` (orange shirt, red cap). Sings at a mic stand; his cap gets popped off twice (refrain 2 and 5), never his face.
- **Dancer:** `Dancer().dance(t)` in every set: by the stage, on the sidewalk, through the window, on a neighbour's porch, front and centre in the finale.
- **Mom:** reuse the christmas-lights look (`Blox("mom", skin="tan", shirt="#2E8B87", …, hair=("bun", …))`). Her own talent is a perfect gingerbread house (prop only, never mentioned).
- **Grandma:** reuse the wishbone-grandma look (grey bun, round glasses, pearls, cardigan placket). Knitting needles + a growing red sweater + a pile of sweaters (new simple props).
- **Townies:** `Townie(i)` for the crowd; one with a `sash` flips the tree switch; one holds a stopwatch; one drives the fire truck.
- **Toddler Toby (flashback, 2 s):** `Toby()` scaled to about 0.6, same beanie and hoodie, warm vignette.
- **Dogs:** the christmas-lights dog (`dog_at`) in three colours, heads up, howling.
- **New simple props:** snowball (white sphere) + snow-burst puff on each hit, snowball pyramid, snowman (hat, carrot, three coal buttons), white plastic bag with a tag over the star, short wooden ladder, small red fire truck (boxes, no text), tin can, stage bell, five gold bells on the tree, mic stand, red yarn.
- **Sets (4, mostly reused):** (1) snowy town square with the big tree, a small wooden stage and banner, day for rehearsal and night for the lighting (main set); (2) Toby's snowy street and front porch (reuse the snow-shovel town); (3) living room with couch and Grandma's armchair (reuse christmas-lights); (4) backyard with the snowman at dusk.
- **Shots:** POV hands on every SPLAT (five cuts per refrain), a new shot at least every ~2 s, one state per phrase in the rule-of-three beats. Per-beat picture notes are in the `see` fields of `script.json`.

## 6. YouTube package (in `script.json`)
- **Title (40 chars, ≠ hook):** I saved the tree lighting with snowballs
- **Description:** "Everybody in my town has a Christmas talent. Grandma knits, Jay sings, the dancing guy never stops. I just hit things with snowballs." / "A made-up story. What's your useless talent?"
- **Hashtags:** #storytime #christmas #shorts
- **Hook overlay:** I HIT EVERYTHING (frame 0 to 2.5 s)
- AI label: not needed (clearly animated fiction, the voice imitates no real person).

## 7. Open questions for the Director
- Refrain gap 2→3 is about 10.0 s (just over the 7–9 s target). It covers the rule-of-three replays and the failed talents. If the real timing is longer, cut "He finished higher." (−0.9 s), but then refrain 5's high-note callback loses its setup.
- Hook #1 vs #2: #1 has the clean loop; #2 avoids the "Everybody in my town" template. Both work with the same frame 0.
- Total is at the top of the range (135 words, about 43.5 s). If it runs over 44 s, cut `show` to "Friday, tree lighting." or drop refrain 5 (−1.5 s).
