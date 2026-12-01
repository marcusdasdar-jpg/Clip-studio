# Air Mattress (TOBY'S CRAZY WORLD #8)

**Channel:** `roblox` (TOBY'S CRAZY WORLD, @TOBYSCRAZYWORLD, see `design/ny-retning-roblox.md`) · **Style:** `roblox3d`
**Premise:** Trend Scout **T44 HUFF "The air mattress"** (`crew/trendrapport.md`, report #11, 1 Dec 2026). Christmas break: the cousins get the beds, Toby gets the air mattress, and it has a hole.
**Post window:** Tue 2026-12-22, 15:00 ET (21:00 dansk tid), when the cousins arrive and the busiest travel days start.
**Voice:** Kokoro `am_puck`, paced (`engine3d/tts_paced.py`), deadpan. The refrain is high and fast in one breath (Marcus 26 Nov) · **Captions:** one word at a time, keywords yellow
**Refrain:** `HUFF`, one big breath per word. In the POV the mattress grows one step per HUFF, and Toby's cheeks puff up round while the rest of his face stays deadpan. 5 times, each its own beat, and every HUFF is one visible action.
**Version:** v1 (1 Dec 2026). **Length:** 124 words (99 story + 25 refrain), 18 beats, 29 sentences → **about 42 s estimated** (calibrated on static-zap v2: 124 words / 20 beats = 44.3 s real; this script has fewer sentence and beat pauses). Kokoro is not installed in this container, so the Animator must run `--prepare` to get the real timings.
**Fiction:** fully made up. **Fiktion – ingen faktapåstande.** No brands, no real places or people, no known songs, no fact check needed.

## 1. Plot spine (the one thing a 14-year-old must follow)
1. **Setup:** every Christmas the cousins get the beds. I get the air mattress. It has a hole.
2. **Goal and training:** I blow it up (HUFF), it goes flat again ("Still flat."). So I train my lungs: balloons, a pool float, Jay's bouncy castle (that was in May, it's still bouncing).
3. **It works:** the cousins arrive, and I huff it back up every hour, all night.
4. **Defeat:** Christmas Eve I fall asleep. I wake up on the floor. Still flat. The cousins laugh, Mom takes a picture.
5. **Turn:** the training has become a habit. Next night I huff in my sleep; every snore is a HUFF.
6. **Triumph:** three in the morning, my mattress is the tallest bed in the house. Ben climbs up. Then Ruby. Then the dancing guy (he's not our cousin). Still not flat.
7. **Loop:** "This year, they all slept on mine." → "Every Christmas, my cousins get the beds."

The turn comes straight out of the training: the thing that beat him (falling asleep) is the thing that wins (he huffs in his sleep). No broken party, no street coming over, no trip to Grandma's.

## 2. Five hooks (Scriptwriter's suggested scores; Director decides)
Scores: Stop / Clarity / Curiosity / Mute (overlay + picture) / Honesty. Overlays are 3 to 4 words so they stand big (style bible 1 Dec).

| # | Hook (spoken from 0.0 s) | Overlay | Formula | Stop | Clar. | Cur. | Mute | Hon. | **Total** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **Every Christmas, my cousins get the beds. I get the air mattress. It has a hole.** | EVERY HOUR. ALL NIGHT. | World + why I'm different (T44) | 4 | 5 | 4 | 5 | 5 | **23** |
| 2 | My cousins get the beds. I get a mattress with a hole. | I HUFF ALL NIGHT | Same, shorter, no "Every X" | 4 | 5 | 3 | 5 | 5 | **22** |
| 3 | I trained my lungs all year. For an air mattress. | IT HAS A HOLE | Obsession first | 4 | 3 | 5 | 4 | 5 | **21** |
| 4 | Three in the morning. My air mattress beat every bed. | MY COUSINS MOVED IN | Payoff first | 4 | 3 | 4 | 4 | 5 | **20** |
| 5 | Every hour, all night, I blow up my bed. | IT HAS A HOLE | Absurd routine | 4 | 3 | 4 | 4 | 5 | **20** |

**Pick: #1 (23/25).** First word at 0.00 s. The first sentence gives world + conflict in about 2.2 s (Christmas, cousins, beds, and I'm not getting one), and "It has a hole" lands the joke at about 4.2 s. Everybody knows the cousin air mattress, so clarity is 5. It also sets up the loop ("…they all slept on mine." → "Every Christmas, my cousins get the beds."). Mute test: frame 0 shows the two fluffy beds with sleeping cousins, Toby between them on a sagging mattress with puffed cheeks, and a white air wisp hissing out of a taped hole; the overlay "EVERY HOUR. ALL NIGHT." adds the routine without repeating the line. Stop is 4, not 5: it is relatable more than shocking, and the hook is long (16 words, about 5 s). **Backup: #2 (22/25)** is 4 words shorter, and it avoids opening with "Every …" two videos in a row (#7 opens "Every winter, …"). If #2 is used, keep the loop line as written. #3 to #5 are weaker on clarity or give away the ending. The YouTube title is not any of the hooks.

## 3. Script v1 (one line per beat)
Times are **estimates** (0.267 s per story word, 0.36 s between sentences, 0.46 s between beats, 0.26 s before a refrain, about 0.95 s per refrain). Replace them with `build/timeline.json` after `--prepare`.

| # | Beat id | Text | hl | Est. time (s) |
|---|---|---|---|---|
| 1 | `hook` | Every Christmas, my cousins get the beds. I get the air mattress. It has a hole. | beds · mattress · hole | 0.0–5.0 |
| 2 | `refrain1` | Huff, huff, huff, huff, huff. | Huff | 5.3–6.2 |
| 3 | `flat` | Still flat. So I trained my lungs. | flat · trained | 6.7–8.9 |
| 4 | `blew` | I blew up balloons. A pool float. Jay's bouncy castle. | balloons · float · castle | 9.4–12.7 |
| 5 | `refrain2` | Huff, huff, huff, huff, huff. | Huff | 13.0–14.0 |
| 6 | `may` | That was in May. It's still bouncing. | May · still | 14.4–16.6 |
| 7 | `hourly` | The cousins arrived. I huffed every hour. | cousins · hour | 17.1–19.3 |
| 8 | `refrain3` | Huff, huff, huff, huff, huff. | Huff | 19.6–20.5 |
| 9 | `eve` | Christmas Eve, I fell asleep. | Christmas · asleep | 21.0–22.3 |
| 10 | `floor` | I woke up on the floor. Still flat. | floor · flat | 22.8–25.3 |
| 11 | `habit` | Next night, I huffed in my sleep. | sleep | 25.8–27.6 |
| 12 | `refrain4` | Huff, huff, huff, huff, huff. | Huff | 27.9–28.8 |
| 13 | `tall` | Three in the morning. Tallest bed in the house. | Three · Tallest | 29.3–32.1 |
| 14 | `climb` | Ben climbed up. Then Ruby. Then the dancing guy. | Ben · Ruby · dancing | 32.5–35.6 |
| 15 | `refrain5` | Huff, huff, huff, huff, huff. | Huff | 35.9–36.8 |
| 16 | `cousin` | He's not our cousin. | not | 37.3–38.4 |
| 17 | `notflat` | Still not flat. | not | 38.8–39.6 |
| 18 | `loop` | This year, they all slept on mine. | all · mine | 40.1–42.0 |

## 4. Recipe notes
- **Refrain (Marcus' 26 Nov rule):** 5 beats at about 5.3 / 13.0 / 19.6 / 27.9 / 35.9 s (gaps 7.7 / 6.6 / 8.3 / 8.0 s). Said fast, high, one breath. The refrain IS the action and tells the story by itself:
  (1) first try: the mattress grows in five steps (then sighs flat in the next beat) → (2) training: balloon, pool float, bouncy castle grow step by step → (3) it works: every HUFF is one hour, the moon moves, the mattress pops back up → (4) the turn: asleep, every snore is a HUFF, the mattress grows past the beds → (5) finale: everyone asleep on top, each HUFF lifts the whole cloud one soft step.
- **Running phrase, lands differently: "Still flat."** (1) after the first try (the hole wins) → (2) Christmas morning on the floor (the defeat) → (3) "Still not flat." in the morning, with four people on it (the win).
- **Rule of three with a twisted third + dry afterline (two chains):**
  1. I blew up balloons / a pool float / **Jay's bouncy castle** → refrain 2 shows the castle growing → "That was in May. It's still bouncing." (shot: the castle in the snow, still bouncing).
  2. Ben climbed up / then Ruby / **then the dancing guy** → refrain 5 ends on the Dancer's dancing feet → "He's not our cousin." (a payoff for regular viewers: nobody knows who he is).
- **Danseren:** in every set. He sleep-dances in the hallway (sunglasses, headphones, eyes hidden), dance-bounces on the bouncy castle in the snow, dances in behind the cousins with his own pillow, and finally climbs onto the mattress and sleeps there with his feet still dancing. Background until the climb chain, never the turn.
- **Plant and payoff:** the taped hole is in frame 0, at "Still flat." and at "Still not flat." (no wisp). Mom's camera: she laughs-and-shoots at the defeat, then lowers the camera, impressed, at the win. The locked clock and moon shot in refrain 3 comes back at "Three in the morning."
- **Loop:** the last shot uses the SAME camera position as frame 0 (empty beds in front, giant mattress behind), and on "mine" it cuts to frame 0 (beds full, flat mattress, the hiss).
- **Spoken-text check:** words only, no digits, symbols or hyphens ("Three" as a word). Apostrophes only in "Jay's", "It's", "He's" (one word each). No sentence over 7 words (longest: "Every Christmas, my cousins get the beds.", "Next night, I huffed in my sleep.", "This year, they all slept on mine."). No questions anywhere, no "Follow for more", not "In this town everybody…". No lines from the reference (no "huss", "by the way", "X is fine. X is warm.").
- **Safety / advertiser-friendly (T44 warning):** the huffing is comic (round cheeks, pop text), never effort. **Never** show dizziness, stars round the head, a red or blue face, gasping, wobbling, lying limp, or anything that looks like a breath-holding or "how long can you blow" challenge; Toby always looks fresh and deadpan. Falling asleep is shown as cozy sleep (cookies, yawn, blanket, peaceful face), never during a huff and never next to the valve. Sleep-huffing is a gentle snore puff. On the giant mattress nobody lies on Toby or on anyone else, nothing covers a face, there is one big blanket and room for everyone. The ending is calm and cozy with 3 people climbing up one at a time, not a crowd. No mattress, balloon or float brand; the camera is plain with no logo; no known Christmas songs.

## 5. Cast and sets (for the Animator)
- **Toby:** `Toby()` from `engine3d/cast.py` (mustard beanie, green hoodie, also in bed, which is the joke). Deadpan throughout; at night he wears the same look. **Cheek gag:** on every HUFF his cheeks puff round. The face set has no puffed face yet, so add a simple `"puff"` face (dot eyes, flat brows, small "o" mouth plus two round cheek bulges) or scale the head a little wider for 3 to 4 frames. Sleep shots use `sleepy`.
- **Jay:** `Jay()` (orange shirt, red cap). Summer flashback in his backyard, then in a winter hat bouncing on the snowy castle.
- **Dancer:** `Dancer().dance(t)` in every set (see the "Danseren" note above). On the mattress he lies down and only his legs/feet keep the dance going (`amt` low, no arms through the blanket).
- **Cousins (2):** Ben = `Townie(0, party=False)`, Ruby = `Townie(3, party=False)` (ponytail), in pajama colours if easy. Same look every shot.
- **Mom:** reuse the christmas-lights look (`Blox("mom", skin="tan", shirt="#2E8B87", …, hair=("bun", "#5A3A22"))`, teal sweater) with a plain camera prop.
- **New simple props:** blue quilted air mattress with a valve and a hole with a tape patch, in states flat / half / plump / tall / giant cloud (scale Z in clear steps, soft wobble on each step), a small white cartoon air wisp, "HUFF!" pop text, a soft puff cloud for the sleep huffs, a cartoon "Z", party balloons, a big yellow ring pool float, a kiddie pool, a red and yellow bouncy castle (summer state and snow-capped state), a round wall clock with tick marks only (no numbers), pillows, a big blanket, a plush bear, backpacks, a plate of cookies, a plain camera.
- **Sets (4, mostly reused):** (1) **Toby's bedroom at night** (main set, new but small): Toby's bed and a guest bed with space between them for the mattress, a window with a deep blue sky, moon and stars, Christmas lights round the window, a warm star nightlight and a tiny tree on the desk, the wall clock, a door to the hallway where the Dancer is; same room in morning light for `flat`, `floor`, `notflat`. (2) Jay's backyard, summer green and December snow (reuse the snow-shovel street/yard). (3) Living room with the tree (reuse christmas-lights) for the balloons and Christmas Eve. (4) Front door with wreath, snowy evening (reuse static-zap hallway) for the arrival.
- **Light:** blue night light but **always readable**: blue moonlight fill plus the warm star nightlight as key, faces clearly lit, a deep blue sky with stars in the window. **No black sky, no black room.**
- **Shots:** POV hands (green hoodie sleeves) on the valve in refrains 1 to 3, one cut per HUFF, the mattress visibly one step bigger each cut. Refrains 4 and 5 are side shots and CUs of the sleeping Toby (no POV while he sleeps). Outside the refrains a new shot about every 2 s, one shot per phrase in the rule-of-three beats. Per-beat picture notes are in the `see` fields of `script.json`.

## 6. Shot list (short; full notes in `see`)
| Beat | Set | Shots | Dancer |
|---|---|---|---|
| hook | bedroom night | wide beds vs floor + hiss (frame 0) → CU Ben in fluffy bed → top shot raisin mattress → ECU hole | hallway, sleep-dancing |
| refrain1 | bedroom night | POV valve / side step / CU cheeks / POV / wide plump | hallway |
| flat | bedroom → window, day | mattress sighs flat → Toby lifts a balloon like a dumbbell | sidewalk outside |
| blew | summer | balloons fill room → yellow float in kiddie pool → castle rises behind Jay | – |
| refrain2 | summer | POV balloon / POV float / POV castle valve / CU cheeks + Jay / wide castle | – |
| may | Jay's yard, snow | castle in snow → castle bouncing with Jay | bouncing with Jay |
| hourly | front door → bedroom | cousins arrive → beds full, clock and moon | dances in with a pillow |
| refrain3 | bedroom night, locked camera | five hours, five HUFFs, mattress pops back each time | hallway |
| eve | living room → bedroom | cookies and yawn → tucks in, eyes close | by the tree |
| floor | bedroom, dawn | flat top shot → hole, patch drops → cousins laugh, Mom's camera | hallway behind Mom |
| habit | bedroom night | sleeping Toby, Z, cheeks puff → Ben peeks | – |
| refrain4 | bedroom night | knee high / bed level / above beds / CU sleeping HUFF / giant cloud | doorway |
| tall | bedroom night | clock at three → low wide cloud bed → Ruby pokes her flat mattress | – |
| climb | bedroom night | Ben climbs → Ruby climbs → Dancer dance-steps up, lies down | climbs up |
| refrain5 | bedroom night | all settle / CU Ben / CU Ruby / wide rises / CU Dancer feet | on the mattress |
| cousin | bedroom night | CU Dancer asleep, feet dancing → Toby opens one eye | on the mattress |
| notflat | bedroom, dawn | Mom lowers her camera → hole, no wisp | on the mattress |
| loop | bedroom | frame 0 camera: empty beds, giant mattress, Toby nods → cut to frame 0 | on the mattress |

## 7. YouTube package (in `script.json`)
- **Title (36 chars, first person, ≠ hook):** My leaky air mattress beat every bed
- **Description:** "Every Christmas, my cousins get the beds and I get the air mattress with a hole. So I trained my lungs all year." / "A made-up story. Who gets the air mattress at your house?"
- **Hashtags:** #storytime #christmas #shorts
- **Hook overlay:** EVERY HOUR. ALL NIGHT. (frame 0 to 2.5 s, drawn by `studio3d.py`)
- **post_window:** Tue 2026-12-22, 15:00 ET (21:00 dansk tid)
- AI label: not needed (clearly animated fiction, the voice imitates no real person).

## 8. Open questions for the Director
- **Hook #1 vs #2:** #1 is the Trend Scout's line with the clean loop; #2 is shorter and avoids a second "Every …" opener right after #7.
- **Length:** 124 words, about 42 s estimated (static-zap v2 had the same word count but more pauses and landed at 44.3 s). If the real timing runs over 44 s, cut "Then Ruby." (−0.8 s; the chain becomes "Ben climbed up. Then the dancing guy.", which loses the rule of three) or shorten `hourly` to "I huffed every hour." (−0.9 s; the arrival is then only shown, not said).
- **Refrain 2 and 5 sit between the third item and its afterline** (castle → HUFF → "That was in May"; dancing guy → HUFF → "He's not our cousin"). That keeps the gaps at 6.6 to 8.3 s and lets the refrain show the third item; if the Director wants the afterlines back to back, refrain 5 moves after "He's not our cousin." (gap 4→5 becomes 9.5 s).

## Instruktørens valg (1. dec. 2026)
Hook #2 valgt i stedet for #1: "My cousins get the beds. I get a mattress with a hole." (12 ord i stedet for 16 → første HUFF ~1 s tidligere). Overlay: **I HUFF ALL NIGHT**. Loopet "This year, they all slept on mine." → "My cousins get the beds." holder stadig. Manus i alt 120 ord.
