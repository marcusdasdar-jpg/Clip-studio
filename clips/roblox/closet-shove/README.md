# Closet Shove (TOBY'S CRAZY WORLD #9)

**Channel:** `roblox` (TOBY'S CRAZY WORLD, @TOBYSCRAZYWORLD, see `design/ny-retning-roblox.md`) · **Style:** `roblox3d`
**Premise:** Idea Scout **T46 SHOVE "I shove"** (`crew/trendrapport.md`, report #11, 1 Dec 2026), made into a Christmas version: the relatives are coming, the family cleans, Toby shoves everything into the hall closet.
**Post window:** Sat 2026-12-19, 11:00 ET (17:00 dansk tid). Christmas break starts and the relatives arrive that weekend.
**Voice:** Kokoro `am_puck`, paced (`engine3d/tts_paced.py`), deadpan. The refrain is high and fast in one breath (Marcus 26 Nov) · **Captions:** one word at a time, keywords yellow
**Refrain:** `SHOVE`. Each word is one thing going into the overfull hall closet, followed by a door slam. 5 times, each its own beat; the refrain IS the action.
**Version:** v1 (1 Dec 2026). **Length:** 122 words (97 story + 25 refrain), 20 beats → **about 41–42 s estimated** (model fitted on the real timelines of air-mattress, static-zap and christmas-talent: 0.176 s/word + 0.585 s/sentence + 0.15 s/beat, refrain about 1.05 s). Kokoro is not installed in this container, so the Animator must run `--prepare` to get the real timings.
**Fiction:** fully made up. **Fiktion – ingen faktapåstande.** No brands, no real places or people, no known songs, no fact check needed.

## 1. Plot spine (the one thing a 14-year-old must follow)
1. **Setup:** My family cleans for Christmas. I don't clean. I shove (everything into the hall closet). **Plant:** Mom's red present for Aunt Pam (gold bow, tag "PAM") is on the hall table in frame 0, and it goes in on the 4th SHOVE of refrain 1.
2. **Obsession:** "Out of sight." Laundry, homework, a whole drum set ("We don't have drums. Now we do.").
3. **Conflict grows:** the door stops closing → shoulder slams → the closet holds coats, boxes and the dancing guy ("He lives there now.").
4. **Pressure:** Aunt Pam arrives with bags (I shove those too). She wants the closet for her coat; her hand is on the knob.
5. **Defeat:** her present is gone. Everybody looks at me.
6. **Turn:** "Not gone. Out of sight." I know where everything is: I shove my arm into the gap, past the coats, the drums, the sled and the dancing guy, and pull out the present. **Nothing falls.**
7. **Triumph + loop:** Aunt Pam hugs me and trusts me with her coat. The whole family pushes the door shut with me. "Out of sight. That's how we clean now." → "My family cleans for Christmas."

**Why this payoff (of the three options):** the lost present is the one that can be planted in frame 0 and refrain 1, and it pays off as one clear picture (a red box with a gold bow in Toby's hand, a shut door, an empty floor). The turn comes straight from the skill: the mess was the problem, and knowing the mess is the solution. The "decorations land perfectly" version needs an avalanche (against the brief) and is hard to read; the "closet holds Christmas together" version is abstract. **Patterns avoided:** no party breaks, no street comes over (only Aunt Pam + 2 cousins), no trip to Grandma's. The Dancer is background (he lives in the closet), never the turn.

## 2. Five hooks (Scriptwriter's suggested scores; Director decides)
Scores: Stop / Clarity / Curiosity / Mute (overlay + picture) / Honesty. Overlays are 2 to 4 words (style bible 1 Dec) and add to the line instead of repeating it.

| # | Hook (spoken from 0.0 s) | Words | Overlay | Formula | Stop | Clar. | Cur. | Mute | Hon. | **Total** |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **My family cleans for Christmas. I don't clean. I shove.** | 10 | ONE CLOSET. WHOLE HOUSE. | World + why I'm different | 4 | 5 | 4 | 5 | 5 | **23** |
| 2 | The relatives come tomorrow. My family cleans. I shove. | 9 | I SHOVE EVERYTHING | Same, with a deadline | 4 | 4 | 4 | 5 | 5 | **22** |
| 3 | When relatives come over, my family cleans. I don't clean. I shove. | 12 | OUT OF SIGHT | T46 original | 4 | 5 | 3 | 5 | 5 | **22** |
| 4 | I cleaned the whole house in one minute. One closet. | 10 | DON'T OPEN IT | Absurd achievement | 4 | 4 | 5 | 4 | 4 | **21** |
| 5 | My house is spotless. Our closet is not. | 8 | SOMEONE LIVES IN THERE | Contrast | 4 | 4 | 4 | 4 | 5 | **21** |

**Pick: #1 (23/25), overlay ONE CLOSET. WHOLE HOUSE.** 10 words, about 3.7 s, first word at 0.00 s, and the first SHOVE comes at about 3.7 s. The first sentence gives world + conflict ("cleans for Christmas"), and "I don't clean. I shove." lands the joke and the refrain word before the refrain. It does not open with "Every…"/"Everybody…"/"In this town" (the last three clips did, and AI clones copy "town rules"). Mute test: frame 0 shows the messy Christmas hallway, Mom sweeping, and Toby with his shoulder against a closet door with a sock sticking out; the overlay adds the scale ("whole house") without repeating the line. Loop: "…That's how we clean now." → "My family cleans for Christmas." Stop is 4, not 5: cleaning before relatives is relatable more than shocking. **Backup: #2** (shorter, but "relatives" is vaguer than "Christmas"). #3 is the Idea Scout's line but is longer and opens with the generic "When relatives come over". #4's overlay promises a disaster that never comes (honesty 4). #5's overlay gives away the Dancer gag. The YouTube title is not any of the hooks.

## 3. Script v1 (one line per beat)
Times are **estimates** (see Length above); replace them with `build/timeline.json` after `--prepare`.

| # | Beat id | Text | hl | Est. time (s) |
|---|---|---|---|---|
| 1 | `hook` | My family cleans for Christmas. I don't clean. I shove. | cleans · shove | 0.0–3.7 |
| 2 | `refrain1` | Shove, shove, shove, shove, shove. | Shove | 3.7–4.7 |
| 3 | `sight` | Out of sight. | sight | 4.7–6.0 |
| 4 | `shoved` | I shoved laundry. Homework. A whole drum set. | laundry · Homework · drum | 6.0–9.3 |
| 5 | `refrain2` | Shove, shove, shove, shove, shove. | Shove | 9.3–10.3 |
| 6 | `drums` | We don't have drums. Now we do. | don't · do | 10.3–12.9 |
| 7 | `door` | The door stopped closing. So I used my shoulder. | closing · shoulder | 12.9–15.8 |
| 8 | `refrain3` | Shove, shove, shove, shove, shove. | Shove | 15.8–16.8 |
| 9 | `inside` | The closet had coats. Boxes. The dancing guy. | coats · Boxes · dancing | 16.8–20.1 |
| 10 | `lives` | He lives there now. | lives | 20.1–21.6 |
| 11 | `bags` | Then Aunt Pam came. With bags. | Pam · bags | 21.6–24.0 |
| 12 | `refrain4` | Shove, shove, shove, shove, shove. | Shove | 24.0–25.0 |
| 13 | `coat` | She wanted the closet. For her coat. | closet · coat | 25.0–27.6 |
| 14 | `gone` | Then her present was gone. | present · gone | 27.6–29.2 |
| 15 | `looked` | Everybody looked at me. | me | 29.2–30.6 |
| 16 | `turn` | Not gone. Out of sight. | Not · sight | 30.6–32.8 |
| 17 | `refrain5` | Shove, shove, shove, shove, shove. | Shove | 32.8–33.8 |
| 18 | `fell` | One present. Nothing fell. | present · Nothing | 33.8–35.9 |
| 19 | `hug` | Aunt Pam hugged me. She handed me her coat. | hugged · coat | 35.9–38.8 |
| 20 | `loop` | Out of sight. That's how we clean now. | sight · clean | 38.8–41.5 |

## 4. Recipe notes
- **Refrain (Marcus' 26 Nov rule):** 5 beats at about 3.7 / 9.3 / 15.8 / 24.0 / 32.8 s (gaps 5.6 / 6.5 / 8.2 / 8.8 s). Said fast, high, one breath. The refrain IS the action, and each one looks different:
  (1) the mess goes in, incl. **the red present (plant)** → (2) laundry, homework, the drum set; the door starts to bow → (3) shoulder slams, the door bulges like a pillow, the Dancer dances in on his own → (4) the relatives' bags straight from their hands → (5) **the turn**: Toby's arm shoves into the gap, deeper per word, past what he knows by heart, to the gold bow. Nothing falls.
- **Running phrase, lands differently: "Out of sight."** (1) Toby's cleaning rule (hidden = clean) → (2) "Not gone. Out of sight." (it was never lost, he knows exactly where) → (3) "Out of sight. That's how we clean now." (the whole family's rule; the family has joined him).
- **Rule of three with a twisted third + dry afterline (two chains):**
  1. I shoved laundry / homework / **a whole drum set** → refrain 2 shows them going in → "We don't have drums. Now we do."
  2. The closet had coats / boxes / **the dancing guy** → "He lives there now." (his face clearly visible, smiling under a tiny lamp, framed picture on the closet wall).
- **Plant and payoff:** the red present with a gold bow and a "PAM" tag on the hall table in frame 0 and at 1.6 s, shoved on SHOVE 4 of refrain 1 (visible for 3–4 frames), the gold ribbon curl left behind at "Out of sight." and found by Mom at "gone", pulled out at "One present." Same box, same bow every time.
- **Line and picture never contradict (review #8):** "Nothing fell." = the floor in front of the closet is perfectly empty. "Not gone." = calm Toby, not a searching Toby. "He lives there now." = the Dancer's face, happy, at home. "Everybody looked at me." = all four faces turned to Toby. Supporting characters are seen in the face on their own beat (Mom at "gone", Aunt Pam at "coat" and "hug", the Dancer at "lives").
- **Spoken-text check (validated with a script):** words only, no digits, symbols or hyphens. Apostrophes only in "don't" and "That's". No sentence over 5 words (e.g. "My family cleans for Christmas.", "So I used my shoulder.", "She handed me her coat."). No questions, no "Follow for more", no "Every…"/"In this town" opener. No lines from the reference (no "huss", "by the way", "X is fine. X is warm.").
- **Safety / advertiser-friendly (T46 warning):** **nothing ever falls out onto anyone, no avalanche.** Only soft or light things are shown loose (laundry, pillows, coats, paper); the drum set and suitcase only go IN. Toby takes the bags gently from hands; nobody is pushed, nobody is hit by the door. The Dancer walks into the closet on his own, dancing and smiling; nobody shoves a person. **No pets** anywhere near the closet (no pets in the clip at all). No bottomless-bag/magic-closet reference to a known film. No brand on the drum set, pizza box, suitcase or fruitcake tin; no known Christmas songs.

## 5. Cast and sets (for the Animator)
- **Toby:** `Toby()` from `engine3d/cast.py`. Deadpan throughout (`neutral`, `determined` at the shoulder slams, one small nod at "Not gone").
- **Mom:** the air-mattress/christmas-lights look (`Blox("mom", skin="tan", shirt="#2E8B87", …, hair=("bun", "#5A3A22"))`, teal sweater) with a broom. Faces: `happy` sweeping, `curious` at the drums, `shocked` at "gone", `shocked`→`happy` at "Nothing fell."
- **Aunt Pam (new, simple):** `Blox("aunt", skin="light", shirt="#B03A6F" (berry sweater), pants="#3A3A55", hair=("curly", "#C9772E"), extras=[("hands",)])` with a long **red coat** prop over one arm. Faces: `happy`, `shocked`, `love` (hug), `wink` (hands over the coat).
- **Ben and Ruby:** the cousins from air-mattress (`clips/roblox/air-mattress/scenes3d.py`), same looks, in winter hats at the door.
- **Dancer:** `Dancer().dance(t)` in every set: on the stair landing (hook, sight), dances into the closet himself (end of refrain 3), lives inside under a tiny warm lamp with a mini rug and a framed picture (inside, lives, refrain 5), his neon shoes glowing under the door (refrain 3, loop). Background, never the turn.
- **New simple props:** a white hall closet door with a brass knob that can **bow/bulge** (shape key or scale on the panel in clear steps), drum set (red, no brand) + drumstick + cymbal, laundry basket and laundry, homework sheets, sneakers, plain pizza box, pillows, puffy coats, cardboard boxes, suitcase, backpack, wooden sled, round fruitcake tin, big gift bag, the **red present with a big gold bow and a "PAM" tag** (hero prop, readable on a phone), a gold ribbon curl, broom, a tiny lamp, mini rug, small framed picture, "SHOVE!" pop text.
- **Sets (3):** (1) **Christmas hallway by the front door** (main set): wreath on the front door, the hall closet, the hall table, stairs with a garland and the landing, a small lit tree at the end of the hall. (2) **Inside the closet** (camera looking out through the gap; coats, boxes, drums, the Dancer's corner). (3) Toby's bedroom/desk (short, reuse) and the living room with the tree (reuse christmas-lights) for "drums".
- **Light:** warm Christmas indoor light everywhere (yellow lamps, tree lights, golden key light, soft shadows); a snowy blue evening only seen through the front door at "bags". Inside the closet: warm from the Dancer's lamp, never black.

## 6. The closet door (the repeated picture – different every time)
| Beat | Door looks like |
|---|---|
| hook | closed, flat, one sock sticking out of the gap |
| refrain1 → sight | slams five times; then perfectly flat and neat ("Out of sight") |
| refrain2 → drums | starts to bow; one drumstick pokes out and taps the frame by itself |
| door | creaks back open by itself, a pillow bulges out of the gap |
| refrain3 | bulges like a pillow, hinges creak; warm light + neon shoes under the door |
| inside / lives | open a hand's width, seen from INSIDE (coats, boxes, the Dancer's corner) |
| refrain4 → coat | round bulge, sled runner sticking out, knob jiggling; Aunt Pam's hand on it |
| turn / refrain5 | open only a hand's width, Toby's arm going in |
| fell | clicks shut, flat again, empty floor in front |
| loop | the whole family's backs against it, red coat sleeve in the gap → cut to frame 0 |

## 7. Shot list (short; full notes in `see`)
New shot about every 2 s outside the refrains, one shot per phrase in the rule-of-three beats, POV hands (green hoodie sleeves) on every SHOVE in refrains 1, 2, 4 and the arm in refrain 5; refrain 3 mixes side shots of the shoulder with POV.

| Beat | Set | Shots | Dancer |
|---|---|---|---|
| hook | hallway | wide: mess, Mom sweeping, Toby at door (frame 0) → CU Mom → CU red present + PAM tag → CU Toby | landing |
| refrain1 | hallway | POV: laundry / sneakers / pizza box / **red present** / pillow, slam each | landing |
| sight | hallway | wide spotless hall, ribbon curl, Mom impressed | landing |
| shoved | bedroom → desk → hallway | laundry basket → homework → rolling the drum set | – |
| refrain2 | hallway | POV: basket / sheets / bass drum / cymbal / stool, door bows | landing |
| drums | living room → door | Mom puzzled → drumstick taps by itself | by the tree |
| door | hallway | door creaks open, pillow bulge → Toby lowers shoulder | – |
| refrain3 | hallway | shoulder side / knob / POV shoulder / sleeve / Dancer dances in, SLAM | walks in |
| inside | inside closet | coats → boxes + drums → Dancer under lamp | inside, face lit |
| lives | inside closet | CU Dancer, rug, picture → Toby closes the door | inside |
| bags | front door | Aunt Pam + Ben + Ruby in from the snow → arms full of bags | shoes glow under door |
| refrain4 | hallway | suitcase / backpack / sled / fruitcake tin / gift bag, from their hands | – |
| coat | hallway | CU Aunt Pam with coat → ECU hand on jiggling knob, Toby's eyes | – |
| gone | hall table | Mom finds only the ribbon curl, gasps | – |
| looked | hallway | all four stare at Toby → CU Toby | – |
| turn | hallway | CU Toby nods → hand on door, opens a crack | – |
| refrain5 | closet gap | POV arm: coats / drums / sled / past the Dancer / gold bow; family holds breath | dances aside |
| fell | hallway | present out, door clicks shut → empty floor, Mom + cousins react | – |
| hug | hallway | hug with present → Aunt Pam hands over the red coat (wink) | – |
| loop | hallway | coat in, family backs to the door → cut to frame 0 | shoes glow under door |

## 8. YouTube package (in `script.json`)
- **Title (35 chars, first person, ≠ hook):** I hid our whole house in one closet
- **Description:** "My family cleans for Christmas. I shove everything into the hall closet. Then Aunt Pam showed up with her coat." / "A made-up story. Where does your mess go when relatives come over?"
- **Hashtags:** #storytime #christmas #shorts
- **Hook overlay:** ONE CLOSET. WHOLE HOUSE. (frame 0 to 2.5 s, drawn by `studio3d.py`)
- **post_window:** Sat 2026-12-19, 11:00 ET (17:00 dansk tid)
- AI label: not needed (clearly animated fiction, the voice imitates no real person).

## 9. Open questions for the Director
- **Two "Then" lines** ("Then Aunt Pam came." / "Then her present was gone.") are about 5 s apart. If it sounds repetitive: "Mom gasped. Her present was gone." (+1 word, Mom's face carries it, but "her" gets less clear).
- **Refrain 5 is an arm going in, not an object.** It still follows the rule (every SHOVE pushes into the closet, door nearly shut), and it is the clearest way to show "I know where everything is" without anything falling out. If the Director wants objects only, the alternative is that each SHOVE pushes one thing deeper to clear a path (coats, drums, sled), with the 5th hand grabbing the bow.
- **Length:** 122 words, about 41.5 s estimated. If the real timing runs over 44 s, cut "So I used my shoulder." (−1.5 s; refrain 3 shows it anyway).
