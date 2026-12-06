# School Christmas (TOBY'S CRAZY WORLD #10)

> **v1-reconstructed (6 Dec 2026) from the Director's log of 2 Dec; the original files were lost.** The script was approved on 2 Dec 2026 (hook 22/25, script 8/10, `crew/instruktor-log.md`), but the folder was never pushed. This version follows every point the log records (hook, overlay, refrain ME and its flip, the "Not yet" chain and role swap, the snow-machine button in frame 0, the three rule-of-three chains, 18 beats, 124 words, ~41 s incl. tail, no crisis/rescue, no "me" outside the refrain). Everything else (beat order, wording outside the quoted lines, shots) is rebuilt by the Scriptwriter and should get a quick Director re-check before animation.

**Channel:** `roblox` (TOBY'S CRAZY WORLD, @TOBYSCRAZYWORLD, see `design/ny-retning-roblox.md`) · **Style:** `roblox3d`
**Premise (Marcus):** the whole school is getting ready for the Christmas show at the end of term, and Toby is the only one with no job, until Miss Gladys gives him the best job of all: the snow machine's big red button.
**Post window:** **Fri 18 Dec 2026, 15:00 ET (21:00 dansk tid)**, the last school day before the break (Ugly Sweater Day, `crew/trendrapport.md`). This is December's only Actions render (~440 min left, reserved for #10).
**Voice:** Kokoro `am_puck`, paced (`engine3d/tts_paced.py`), deadpan. The refrain is high and fast in one breath (Marcus 26 Nov) · **Captions:** one word at a time, keywords yellow
**Refrain:** `ME`. Each word is the **pick-me hand shooting up** (whoosh, big "ME!" pop). 5 times, each its own beat; the refrain IS the action. **Refrain 5 flips:** everybody else's hand shoots up, and Toby's stays down.
**Length:** 124 words (99 story + 25 refrain), 18 beats. **Measured with Kokoro on 6 Dec (`tts_paced.py`, scratch run, nothing written to `build/`): 39.38 s of speech + 1.2 s wordless tail = about 40.6 s.** Refrains at 3.5 / 11.7 / 18.6 / 27.0 / 36.8 s (gaps 8.3 / 6.9 / 8.4 / 9.7 s). The Animator still runs `--prepare` for the real `build/timeline.json`.
**Fiction:** fully made up. **Fiktion – ingen faktapåstande.** Miss Gladys is a generic teacher, not a real person. No brands, no real school, no known songs, no fact check needed.

## 1. Plot spine (the one thing a 14-year-old must follow)
1. **World + conflict (0–3.4 s):** My whole school is getting ready for Christmas. I have no job. Frame 0 already shows the big red button on the snow-machine cart next to Miss Gladys (plant).
2. **Ask #1:** ME (hand up ×5) → "Miss Gladys said, not yet." Everyone else gets a job: Jay a solo, the choir bells, the dancing guy the spotlight. "He's not in the show."
3. **Ask #2:** ME → "Not yet." So I helped anyway: tangled, frosted, wrapped. "I ended up under the tree."
4. **Ask #3, all week:** ME → Monday, Tuesday, during the spelling test. "Still not yet."
5. **The turn:** Friday, the show. Miss Gladys holds up the best job. ME (and nobody else's hand goes up). The snow machine. Mine.
6. **Role swap + triumph:** last song, she says "now". **I said, not yet.** Toby waits for the last note. Click. Snow on the whole show.
7. **Flip + payoff:** "She asked, next year?" ME: now the whole gym raises their hands. "Now the whole school wants my job." Payoff image held through a ~1.2 s wordless tail; loop whip to frame 0 only in the last ~0.3 s.

**Why this works:** "Not yet" is said to Toby three times and sounds like rejection. At the show, Toby says it himself, and waiting turns out to be the whole job: the snow only works at exactly the right second. The thing that held him back is the skill that wins. **Different from #6 (christmas-talent):** no crisis and no rescue; nothing goes wrong at the show. The tension is only "will he ever get a job", and the win is timing. Not an "Every…/Everybody…/In this town" opener.

## 2. Five hooks (Scriptwriter's scores; Director picked #1 on 2 Dec, 22/25)
Scores: Stop / Clarity / Curiosity / Mute (overlay + picture) / Honesty. Overlays are 2–4 words (style bible 1 Dec) and add to the line instead of repeating it. **No spoken hook may contain "me"** (the engine would turn it into the refrain).

| # | Hook (spoken from 0.0 s) | Words | Overlay | Formula | Stop | Clar. | Cur. | Mute | Hon. | **Total** |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **My whole school is getting ready for Christmas. I have no job.** | 12 | NOTHING FOR ME. YET. | World + why I'm different | 4 | 5 | 5 | 4 | 5 | **23** |
| 2 | I raised my hand for a Christmas job forty times this week. | 12 | HAND UP. ALL WEEK. | Absurd number | 4 | 4 | 4 | 5 | 4 | **21** |
| 3 | Everybody got a job for the Christmas show. I got not yet. | 12 | STILL NOT YET | Contrast | 4 | 4 | 4 | 4 | 5 | **21** |
| 4 | My teacher has one job left. A big red button. | 10 | DON'T PRESS IT. YET. | Object mystery | 4 | 3 | 5 | 4 | 4 | **20** |
| 5 | Christmas show tonight. Everybody has a job. I have a hand. | 11 | PICK ME | Staccato | 3 | 4 | 4 | 4 | 5 | **20** |

**Pick: #1 (Scriptwriter 23/25, Director 22/25 on 2 Dec), overlay NOTHING FOR ME. YET.** First word at 0.00 s, world + conflict complete at 3.4 s, first ME at 3.5 s. Mute test: frame 0 is a busy hallway where every kid carries a Christmas job and Toby stands in the middle with his hand straight up, alone; the overlay adds the promise ("YET") without repeating the line. The word "ME" is safe in the overlay because the overlay is drawn separately from the captions. Honesty 5: he gets the best job and it pays off. **Backup: #2** (strongest picture, but "forty times" is never counted on screen). #3 opens with "Everybody…" (overused). #4 gives the job away. #5's "I have a hand" is too vague. The YouTube title is not any of the hooks.

## 3. Script v1-reconstructed (one line per beat)
Times are from the **Kokoro scratch run (6 Dec)**; replace them with `build/timeline.json` after `--prepare`.

| # | Beat id | Text | Words | hl | Time (s) |
|---|---|---|---|---|---|
| 1 | `hook` | My whole school is getting ready for Christmas. I have no job. | 12 | whole · Christmas · job | 0.00–3.38 |
| 2 | `refrain1` | Me, me, me, me, me. | 5 | Me | 3.46–4.31 |
| 3 | `notyet1` | Miss Gladys said, not yet. | 5 | Gladys · yet | 4.62–6.16 |
| 4 | `jobs` | Jay got a solo. The choir got bells. The dancing guy, the spotlight. | 13 | solo · bells · spotlight | 6.28–10.47 |
| 5 | `show` | He's not in the show. | 5 | not | 10.59–11.72 |
| 6 | `refrain2` | Me, me, me, me, me. | 5 | Me | 11.73–12.58 |
| 7 | `helped` | Not yet. So I helped anyway. | 6 | yet · anyway | 12.89–14.72 |
| 8 | `tree` | Tangled. Frosted. Wrapped. I ended up under the tree. | 9 | Tangled · Frosted · Wrapped · tree | 15.03–18.66 |
| 9 | `refrain3` | Me, me, me, me, me. | 5 | Me | 18.64–19.49 |
| 10 | `asked` | Monday. Tuesday. During the spelling test. Still not yet. | 9 | Monday · Tuesday · spelling · Still | 19.80–23.65 |
| 11 | `friday` | Friday, the show. Miss Gladys held up the best job. | 10 | Friday · best | 23.92–27.05 |
| 12 | `refrain4` | Me, me, me, me, me. | 5 | Me | 27.03–27.87 |
| 13 | `mine` | The snow machine. Mine. | 4 | snow · Mine | 28.19–29.96 |
| 14 | `now` | She said, now. I said, not yet. | 7 | now · yet | 30.27–32.41 |
| 15 | `click` | Last note. Click. Snow on the whole show. | 8 | note · Click · whole | 32.65–35.35 |
| 16 | `nextyear` | She asked, next year? | 4 | next | 35.57–36.68 |
| 17 | `refrain5` | Me, me, me, me, me. | 5 | Me | 36.75–37.60 |
| 18 | `loop` | Now the whole school wants my job. | 7 | whole · job | 37.91–39.64 (+1.2 s tail) |

**Total: 124 words** (99 story + 25 refrain), 18 beats, longest sentence 8 words (hook), most sentences 1–5 words. `"tail": 1.2` is set in `script.json`. Reconstruction note: an earlier draft had "Last song." before "She said, now." (126 words, 40.2 s speech, refrain gap 4→5 10.6 s); it was cut to hit the logged 124 words and shorten that gap. The choir's last song is shown in the picture instead.

## 4. Recipe notes
- **Refrain (Marcus' 26 Nov rule):** 5 beats, about every 7–10 s, fast, high, one breath. Every ME is a hand shooting up, and each refrain looks different:
  (1) hallway, Miss Gladys reading jobs off her clipboard → (2) gym decorating, a different kid gets each task, the 4th hand comes out of the tree → (3) the week: bell, locker, lunch line, **spelling test**, gym door → (4) show night: **only** Toby's hand goes up, ending ECU in front of Miss Gladys, who smiles for the first time → (5) **THE FLIP:** Jay, the choir, the parents, the Dancer (in his arm-pump move), the whole gym; Toby's hands stay down around the button.
- **Running phrase, lands differently: "Not yet."** (1) "Miss Gladys said, not yet." (rejection) → (2) "Not yet. So I helped anyway." (stubborn) → (3) "Still not yet." (the week is gone) → **role swap:** "She said, now. I said, not yet." (Toby owns the line; waiting is the skill). The **visual twin** is Miss Gladys' flat-palm "not yet" gesture, every time she says it; at the swap Toby raises the same palm at her, and he raises it at the whole gym again in the wordless tail.
- **Rule of three with a twisted third + dry afterline (three chains):**
  1. Jay got a solo / the choir got bells / **the dancing guy, the spotlight** → "He's not in the show."
  2. **Tangled / Frosted / Wrapped** → "I ended up under the tree."
  3. **Monday / Tuesday / during the spelling test** → "Still not yet."
- **Plant and payoff:** the big red button (red dome on a yellow box) and the snow machine sit on Miss Gladys' cart in **frame 0**, and her eyes flick to it at "not yet" #1. The machine is already on the catwalk over the stage in `jobs` (small, readable). "Miss Gladys held up the best job." = the same button box. "Click." = the same red dome. The bow from "Wrapped" stays on Toby's beanie through refrain 3 (continuity gag).
- **Line and picture never contradict (review #8):** "He's not in the show." = Miss Gladys checks her clipboard and shakes her head while the Dancer keeps dancing in the spotlight. "I ended up under the tree." = Toby is the wrapped present, face out. "She said, now." = she points up at the machine; "I said, not yet." = Toby's palm, and the snow has NOT started yet. "Snow on the whole show." = the wide shot really covers stage, choir, tree and the parents. "Now the whole school wants my job." = every hand up, aimed at Toby and the button.
- **Payoff rule (style bible 2 Dec):** the last beat shows the payoff picture (sea of raised hands in the falling fake snow, Toby with the button), never the loop picture. ~1.2 s wordless tail on it (Toby raises the "not yet" palm at the crowd, snow keeps falling, the Dancer dances). Loop whip to frame 0 only in the last ~0.3 s. Loop: "…wants my job." → "My whole school is getting ready for Christmas. I have no job." The raised hands in the payoff rhyme with Toby's lone raised hand in frame 0.
- **Spoken-text check (validated with a script, 6 Dec):** JSON valid; words only, no digits, symbols or hyphens; every `hl` word appears in its beat. Apostrophes only in "He's". One question mark ("She asked, next year?"), reported speech, not a question to the viewer. The Kokoro run had no word-count mismatch on any sentence. No "Follow for more", none of: "In this town", "by the way", "huss", "It's time".
- **Engine restriction – the word "me" (checked in the code, 6 Dec):**
  - `tts_paced.py` treats any **sentence** made only of the refrain word (case- and `,.!?`-insensitive) as the refrain: it plays the pitched-up hit (synthesised once from "Me!") for each word. A story sentence "Me." would therefore become a hit.
  - `studio3d.py` (`Captions.draw` and the swish in `assemble`) draws **any caption word** whose bare form is "me" (any case, quotes and `,.?!:;` stripped) as the big yellow "ME!" pop with a swish, wherever it appears. So "me" anywhere in a story line would show as "ME!".
  - **Result:** the narration never contains "me" outside the five refrain beats (script-checked: 0 hits). Use "I", "my", "mine". The overlay NOTHING FOR ME. YET. is safe (drawn separately, not a caption). Words that only contain the letters (e.g. "Merry", "time") are safe, the check is whole-word.
  - **Hit length:** "Me" is the shortest refrain word so far. Measured with the default `refrain_speed` 1.8: one hit 0.16 s (voiced ~0.10 s), the whole refrain 0.84 s, vs BLEH 0.20 s / 1.06 s, SPLAT 0.18 s / 0.96 s, HUSS 0.17 s / 0.90 s. It is inside Marcus' "~0.9 s for five words", so no change is needed. If it sounds like a chirp after `--prepare`, set `"refrain_speed": 1.4` in `script.json` (hit 0.20 s, refrain 1.04 s, +~1 s total). At 12 fps each ME cut is only ~2 3D frames; one hand-shoot per hit, keep each pose readable.
- **Safety / advertiser-friendly:** no crisis, no injury. Toby is tangled in light strings that are lit but harmless, frosting is cookie frosting, the wrapping leaves his face free. Toby stays at side stage with the button; nobody climbs the catwalk on screen. The snow is soft fake snow. No real songs (no lyrics, no recognisable tune), plain mic stand, no brands on the cookies, wrapping paper, button box or snow machine.

## 5. Cast and sets (for the Animator)
- **Toby:** `Toby()` from `engine3d/cast.py` (mustard beanie, green hoodie). Deadpan throughout; the pick-me arm goes straight up on every ME (one arm, then both arms in refrain 4 (4)). `determined` at "So I helped anyway", tiny sparkle at "Mine." He raises the flat "not yet" palm at the swap and in the tail.
- **Miss Gladys (new, generic teacher, no real person):** e.g. `Blox("gladys", skin="tan", shirt="#C8323C", pants="#3A3A3A", shoes="#5A3A22", arms="#C8323C", hair=("bun", "#C9C9C9"), extras=[("hands",), ("roundglasses", ...), ("placket", "#F2E6C9"), ("pearls", ...)])`: grey bun, round glasses, a red **ugly Christmas sweater** (simple white zigzag band via `stripe`), a **clipboard** prop. Her signature move is the **flat palm** ("not yet"). Faces: `smug` (knowing), `talk` ("now"), `curious` (blinks at the role swap), `happy` (refrain 4, payoff).
- **Jay:** `Jay()`. Solo singer at a plain mic stand, holds the last note in `click`, first hand up in refrain 5.
- **Dancer:** `Dancer().dance(t)` in every set: end of the hallway (hook, refrain 1), **in the spotlight on stage** ("He's not in the show." = he is not on the list, dances anyway), past the tree while Toby is wrapped, dancing in the falling snow, hand up in his arm-pump move in refrain 5, dancing through the tail. Background, never the turn.
- **Choir + crowd:** `Townie(i)` kids in red robes with handbells on the risers, kids carrying jobs in the hallway, parents in folding chairs on show night.
- **New simple props:** the **snow machine** (white box, nozzle, snowflake sticker, on a rolling cart in frame 0 and on the catwalk later), the **big red button** (red dome on a yellow box with a cable, hero prop, readable on a phone), clipboard + pen, light strings (lit bulbs), cookie tray + frosting bag, red wrapping paper + big bow, handbells, red choir robes, plain mic stand, ladder, giant cardboard candy cane, tinsel, paper chains + paper snowflakes, folding chairs, lunch tray, spelling-test sheets, the on-screen day label (MON / TUE / WED, plain blocky white text), falling **fake snow** particles (reuse the first-flake snow FX).
- **Sets (3):** (1) **School hallway with lockers**: reuse the static-zap school corridor (`build_school()` in `clips/roblox/static-zap/scenes3d.py`, lockers on y 15), add paper chains, paper snowflakes and the snow-machine cart. (2) **Gym / stage (new, main set)**: stage with red curtains, choir risers, a big lit Christmas tree at stage side, a catwalk/balcony above the stage with the snow machine, folding chairs, paper snowflakes on the walls; daylight for decorating, warm show lights on Friday night (never a black hall). (3) **Classroom**: reuse the static-zap classroom (chalkboard, desks) for the spelling test.
- **Light:** bright, busy school daylight for the week; warm stage light + lit tree for the show; then the white fake snow glittering in the spotlights for the payoff.

## 6. Shot list (short; full notes in `see`)
New shot about every 1.2–2 s outside the refrains, one shot per phrase in the rule-of-three beats, one hand-shoot per ME.

| Beat | Set | Shots | Dancer |
|---|---|---|---|
| hook | hallway | **frame 0: Toby with his hand up, alone, in a busy hallway; Miss Gladys + the snow-machine cart with the BIG RED BUTTON right next to him** → wide hallway chaos → CU Toby, a box passes his hand | end of corridor |
| refrain1 | hallway | hand shoots up: lockers / behind tinsel / between choir bells / on a bench / ECU at her clipboard | end of corridor |
| notyet1 | hallway | CU Miss Gladys' flat palm, eyes flick to the button | – |
| jobs | gym / stage | Jay at the mic → choir with bells → Dancer in the spotlight (snow machine on the catwalk) | **in the spotlight** |
| show | gym | Miss Gladys checks the clipboard, shakes her head; Toby watches | in the spotlight |
| refrain2 | gym | lights / cookies / wrapping paper / star (hand from inside the tree) / ladder | behind the risers |
| helped | gym | flat palm #2 → Toby takes the leftover lights | – |
| tree | gym | tangled → frosted → wrapped → wide: Toby the present under the tree | dances past the tree |
| refrain3 | hallway / locker / lunch line / classroom / gym door | the week's hand-ups, the bow still on his beanie | hallway |
| asked | hallway → classroom | MON palm → TUE palm → spelling test, she turns → CU palm #3 | – |
| friday | gym, show night | full chairs, lit tree, Toby alone side stage → Miss Gladys holds up the button | on stage edge |
| refrain4 | gym | back row / curtain / folding chair / both hands / ECU at her face, she smiles | – |
| mine | gym | tilt up cable to the machine → button into Toby's hands | – |
| now | gym | wide last song → she whispers "now", points up → Toby's palm at her, she blinks | behind the choir |
| click | gym | CU Jay's last note → ECU thumb, click → **WOW wide: snow on the whole show** | dancing in the snow |
| nextyear | gym | Miss Gladys holds the button up to the gym | in the snow |
| refrain5 | gym | **flip:** Jay / choir / parents / Dancer / whole gym, Toby's hands down | hand up, still dancing |
| loop | gym | **payoff**: sea of raised hands in the snow, Toby with the button, deadpan; tail: Toby's "not yet" palm → whip to frame 0 in the last 0.3 s | dancing in the snow |

## 7. YouTube package (in `script.json`)
- **Title (36 chars, first person, ≠ hook):** I waited all week for one red button
- **Description:** "My whole school got a job for the Christmas show. Every time I raised my hand, my teacher said not yet. Then came show night." / "A made-up story. What was your job in the Christmas show?"
- **Hashtags (3):** #storytime #christmas #shorts
- **Hook overlay:** NOTHING FOR ME. YET. (frame 0 to 2.5 s, drawn by `studio3d.py`, wraps at 800 px)
- **Upload:** **Fri 18 Dec 2026, 15:00 ET (21:00 dansk tid)**, the last school day before the break.
- AI label: not needed (clearly animated fiction, the voice imitates no real person).

## 8. Open questions for the Director
- **Reconstruction:** only the hook, overlay, refrain, "Not yet" chain, the three rule-of-three chains, the button plant and the counts come from the 2 Dec log. Please re-check the rebuilt lines in `jobs` ("The dancing guy, the spotlight."), `friday`, `mine`, `click`, `nextyear` and `loop`.
- **Refrain gap 4 → 5 is ~9.7 s** (mine, now, click, nextyear = the whole climax). If it feels slow: cut "She asked, next year?" and let Miss Gladys lifting the button carry the flip (−1.1 s, but refrain 5 then needs a clear picture reason).
- **ME hit length:** the shortest refrain hit so far (0.16 s). Listen after `--prepare`; fallback `"refrain_speed": 1.4`.
- **"She asked, next year?"** is the only question mark; it is her line, reported by Toby. Fallback without "?": "She asked about next year." (+1 word).
