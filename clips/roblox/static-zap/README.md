# Static Zap (TOBY'S CRAZY WORLD #7)

**Channel:** `roblox` (TOBY'S CRAZY WORLD, @TOBYSCRAZYWORLD, see `design/ny-retning-roblox.md`) · **Style:** `roblox3d`
**Premise:** Trend Scout T45 ⭐ ZAP "I bite back" (`crew/trendrapport.md`, report #11, 1 Dec 2026), turned into a clear **Christmas** video (Marcus wants Christmas videos in December): the wreath on the door from frame 0, the banned socks wrapped as a present under the tree, the climax on Christmas Eve.
**Post window:** Sat 2026-12-05, 11:00 ET (17:00 dansk tid). Not tied to a date, so it can move to any free slot up to Christmas.
**Voice:** Kokoro `am_puck`, paced (`engine3d/tts_paced.py`), deadpan; the refrain is high and fast in one breath (Marcus 26 Nov) · **Captions:** one word at a time, keywords yellow
**Refrain:** `ZAP` (one small blue cartoon spark from Toby's fingertip). 5 times, each its own beat, and every ZAP is one visible action. ZAP is new in report #11 and no earlier clip uses it.
**Version:** v1 (1 Dec 2026). **Length:** 129 words (104 story + 25 refrain), 21 beats → **about 43.0 s estimated** (same calibrated model as christmas-talent; Kokoro is not installed in this container, so the Animator must run `--prepare` to get the real timings).
**Fiction:** fully made up. **Fiktion – ingen faktapåstande.** No brands, no real places or people, no known songs, no fact check needed. The script never explains static electricity as a fact; it is cartoon logic.

## 1. Plot spine (the one thing a 14-year-old must follow)
1. **Setup:** every winter, doorknobs shock everybody. Except me. I charge myself up on purpose with wool socks on the rug.
2. **Training:** I zap the doorknob, the mailbox, Jay's ear (Jay's hair still stands up; he calls it style). "Fully charged."
3. **Defeat:** too charged. Everything sticks to me: nine socks, a balloon, Dad's tie, with Dad still in it. Mom bans wool socks (wraps them as a present under the tree). Without them the sparks die, and now the doorknobs bite me.
4. **Turn:** Christmas Eve, Jay drops the glitter jar on the rug. Glitter is forever. Broom, no. Tape, no. Dad starts packing. Mom unbans wool socks.
5. **Triumph:** I charge up and roll across the rug; all the glitter jumps onto me. The rug is clean. I am a disco ball. The dancing guy moves in. Mom: "Fully charged."
6. **Loop:** "Every winter, the doorknobs bite everybody. Except me. I sparkle." → "Every winter, the doorknobs bite everybody. Except me. I bite back."

The turn comes straight out of the training: the thing that went wrong (everything sticks to me) is the thing that saves Christmas Eve (the glitter sticks to me). No broken party, no street coming over, no trip to Grandma's.

## 2. Five hooks (Scriptwriter's suggested scores; Director decides)
Scores: Stop / Clarity / Curiosity / Mute (overlay + picture) / Honesty.

| # | Hook (spoken from 0.0 s) | Overlay | Formula | Stop | Clar. | Cur. | Mute | Hon. | **Total** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **Every winter, the doorknobs bite everybody. Except me. I bite back.** | I CHARGE UP ON PURPOSE | World + why I'm different (T45 ⭐) | 5 | 4 | 4 | 5 | 5 | **23** |
| 2 | Doorknobs shock everybody in winter. I shock them first. | THE DOORKNOB STARTED IT | Plain contrast, literal | 4 | 5 | 3 | 5 | 5 | **22** |
| 3 | My mom banned wool socks for Christmas. | MY SOCKS ARE TOO STRONG | Ban / forbidden thing | 4 | 3 | 5 | 4 | 5 | **21** |
| 4 | Christmas Eve, I turned into a disco ball. | GLITTER IS FOREVER | Payoff first | 4 | 3 | 5 | 4 | 5 | **21** |
| 5 | Everything sticks to me. Socks. Balloons. My dad. | MY DAD IS STUCK TO ME | Rule of three, twisted third | 4 | 3 | 4 | 4 | 4 | **19** |

**Pick: #1 (23/25).** First word at 0.00 s, world + conflict in the first sentence ("the doorknobs bite everybody"), the twist in 3.1 s ("I bite back"), and it sets up the loop ("I bite back" → "I sparkle"). Mute test: frame 0 is a POV hand getting a big blue spark from a doorknob on a door with a Christmas wreath, then Toby with his hair standing straight up under the beanie and a dry face; the overlay "I CHARGE UP ON PURPOSE" adds the twist without repeating the line. Clarity is 4, not 5, because "bite" is a picture for the shock (the spark in frame 0 explains it within half a second). Curiosity is 4 because "Except me" sits close to the "everybody … except me" template that AI tools now mass-produce (`crew/trendrapport.md`, 1 Dec); the spark, the standing hair and the fixed cast set it apart. **Backup: #2 (22/25)** avoids that template completely and works with the same frame 0, but "shock" is flatter than "bite" and the loop is weaker. #4 gives away the ending; #5 starts without the world. The YouTube title is not any of the hooks.

## 3. Script v1 (beat by beat)
Times are **estimates** (0.22 s per story word, 0.36 s between sentences, 0.46 s between beats, ~1.1 s per refrain). Replace with `build/timeline.json` after `--prepare`.

| # | Beat id | Text | hl | Est. time (s) |
|---|---|---|---|---|
| 1 | `hook` | Every winter, the doorknobs bite everybody. Except me. I bite back. | bite · back | 0.0–3.1 |
| 2 | `refrain1` | Zap, zap, zap, zap, zap. | Zap | 3.6–4.7 |
| 3 | `charge` | Wool socks. Fully charged. | Wool · charged | 5.2–6.4 |
| 4 | `zapped` | I zapped the doorknob. The mailbox. Jay's ear. | doorknob · mailbox · ear | 6.9–9.3 |
| 5 | `jayhair` | Jay's hair still stands up. He calls it style. | still · style | 9.8–12.1 |
| 6 | `refrain2` | Zap, zap, zap, zap, zap. | Zap | 12.6–13.7 |
| 7 | `stuck` | Too charged. Everything stuck to me. | Too · stuck | 14.2–15.8 |
| 8 | `school` | Nine socks. A balloon. Dad's tie. | Nine · balloon · tie | 16.3–18.3 |
| 9 | `dad` | Dad was still wearing it. | still | 18.8–19.9 |
| 10 | `ban` | Mom banned wool socks. | banned | 20.4–21.2 |
| 11 | `refrain3` | Zap, zap, zap, zap, zap. | Zap | 21.7–22.8 |
| 12 | `bite` | Now the doorknobs bite me. | me | 23.3–24.4 |
| 13 | `glitter` | Christmas Eve, Jay dropped the glitter. Glitter is forever. | glitter · forever | 24.8–27.2 |
| 14 | `tries` | Broom. Tape. Dad started packing. | Broom · Tape · packing | 27.6–29.4 |
| 15 | `socks` | Mom unbanned wool socks. | unbanned | 29.9–30.8 |
| 16 | `refrain4` | Zap, zap, zap, zap, zap. | Zap | 31.2–32.3 |
| 17 | `clean` | The rug was clean. I was a disco ball. | clean · disco | 32.8–35.1 |
| 18 | `dancer` | The dancing guy moved in. | moved | 35.6–36.7 |
| 19 | `mom` | Mom says, fully charged. | fully · charged | 37.2–38.0 |
| 20 | `refrain5` | Zap, zap, zap, zap, zap. | Zap | 38.5–39.6 |
| 21 | `loop` | Every winter, the doorknobs bite everybody. Except me. I sparkle. | everybody · sparkle | 40.1–43.0 |

## 4. Recipe notes
- **Refrain (Marcus' 26 Nov rule):** 5 beats at about 3.6 / 12.6 / 21.7 / 31.2 / 38.5 s (gaps 9.0 / 9.1 / 9.5 / 7.3 s). Said fast, high, one breath. The refrain IS the action, and it tells the story by itself:
  (1) training: sparks on the knob, the rail, the coat hook, hair rising → (2) too much: every ZAP pulls one thing onto him (sock, sock, balloon, sock, Dad by his tie) → (3) defeat: thin socks, the sparks shrink to nothing, and the fifth ZAP comes from the doorknob into him → (4) climax: charge up, roll, the glitter jumps onto him in waves → (5) finale: five glitter high fives (Jay, Dad, Mom, the Dancer) and the fifth zaps the doorknob first.
- **Running phrase, lands differently: "Fully charged."** (1) Toby's own brag after training → (2) "Too charged." (the defeat) → (3) "Mom says, fully charged." (the woman who banned the socks now approves; and he is literally loaded with glitter).
- **Second echo:** "Mom banned wool socks." → "Mom unbanned wool socks." (same words, one syllable flips it). And "bite": the doorknobs bite everybody → now the doorknobs bite me → except me, I sparkle.
- **Rule of three with a twisted third (three chains, two with a dry afterline):**
  1. I zapped the doorknob / the mailbox / **Jay's ear** → afterline "Jay's hair still stands up. He calls it style."
  2. Nine socks / a balloon / **Dad's tie** → afterline "Dad was still wearing it."
  3. Broom / tape / **Dad started packing** (the problem looks hopeless).
- **Christmas, clearly:** wreath on the front door in frame 0 and in the loop, the banned socks wrapped in Christmas paper under the tree (plant), Christmas Eve living room with the tree for the whole second half, glitter for the Christmas cookies, everybody in Christmas sweaters.
- **Plant and payoff:** the socks go under the tree as a present at `ban` and come out as Mom's present at `socks`. The sticking in refrain 2 is the same power that cleans the rug in refrain 4.
- **Loop:** "…Except me. I sparkle." → "Every winter, the doorknobs bite everybody. Except me. I bite back." The last shot mirrors the hook frame (hallway, wreath, Toby on the rug) and Toby's hand going to the knob cuts straight into frame 0.
- **Spoken-text check:** words only, no digits, symbols or hyphens ("Nine" as a word). Apostrophes only in "Jay's", "Dad's" (one word each). No sentence over 8 words (longest: "Christmas Eve, Jay dropped the glitter." and "Every winter, the doorknobs bite everybody.", 6 each). No questions anywhere, no "Follow for more", not "In this town everybody…". No lines from the reference (no "huss", "by the way", "X is fine. X is warm.").
- **Safety / advertiser-friendly (T45 warning):** static is only small, blue, toy-like cartoon sparks from a fingertip to a doorknob, a mailbox, a stair rail, a coat hook, Jay's ear and high fives. **Never** a wall socket, plug, cable, appliance, the tree lights, a vacuum or anything that looks like electrical danger; nothing ever touches the tree lights. Nobody is hurt: Jay's ear and hair are only a style joke, the townie at the car door just jerks his hand back, Dad walks calmly backwards. The glitter jar is plastic (nothing breaks), the clean-up is broom and tape only. No glitter or sock brand, no known songs.

## 5. Cast and sets (for the Animator)
- **Toby:** `Toby()` from `engine3d/cast.py` (mustard beanie, green hoodie). Deadpan throughout; tiny smile only at `mom`. **Hair gag:** on every big ZAP scale the hair mesh up in Z so the beanie rides on top (a hand's width at most, then settles). Glitter look at the end: gold/silver emissive specks on the hoodie, pants and beanie.
- **Jay:** `Jay()` (orange shirt, red cap). From `jayhair` on, his hair stands straight up with the cap riding on top (keep it for the rest of the video).
- **Dancer:** `Dancer().dance(t)` in every set: on the snowy sidewalk, at the end of the street and the school hallway, past the window, a guest by the tree on Christmas Eve, then in the mirror-ball light spots (his moment, `dancer` beat, with a small suitcase and pillow = "moved in"). Background, not the turn.
- **Mom:** reuse the christmas-lights look (`Blox("mom", skin="tan", shirt="#2E8B87", …, hair=("bun", "#5A3A22"))`, teal sweater). Bun stands up in refrain 5.
- **Dad:** reuse the wishbone-grandma look (`Blox("dad", skin="light", shirt="#3B6FB6", …, extras=[("roundglasses", …), ("hands",)])`) **plus** the existing `("tie", "#C8102E")` extra. Props: coffee mug, briefcase, suitcase.
- **Townies:** `Townie(i, party=False)` for classmates, the teacher and the man at the car door.
- **New simple props:** blue spark (emissive zigzag, 3–4 frames + tiny camera kick), "ZAP!" pop text, grey wool socks with a red stripe, red balloon, red tie stuck flat, big plastic glitter jar, glitter wave/cloud (particles), gold rug state vs clean rug state, mirror-ball light spots (small spot lights or textured projector), green present box with red bow, broom, tape strip, suitcase, the doorknob's two-second cartoon eyes (`bite`).
- **Sets (4, mostly reused):** (1) Toby's front hallway: front door with wreath and brass knob, long red runner rug, stair rail, coat hooks, window to the snowy street (main set, new but small); (2) snowy front yard with the mailbox (reuse the snow-shovel street); (3) classroom / school hallway (simple, one wall of lockers); (4) living room with the Christmas tree, couch and a big green rug (reuse christmas-lights; the glitter lands here, so keep it a different colour from the red hallway runner), day for `ban`, Christmas Eve night for the climax.
- **Shots:** POV hands (green hoodie sleeve) on every ZAP (five cuts per refrain), a new shot about every 2 s outside the refrains, one state per phrase in the rule-of-three beats. Per-beat picture notes are in the `see` fields of `script.json`.

## 6. Shot list (short; full notes in `see`)
| Beat | Set | Shots | Dancer |
|---|---|---|---|
| hook | hallway + street | POV spark on knob (frame 0) → townie at car door → Mom at closet knob → Toby, hair up, spark on fingertip | sidewalk |
| refrain1 | hallway | socks shuffle / knob / rail / coat hook / CU hair rising | window |
| charge | hallway | socks insert → CU Toby glowing, nod | window |
| zapped | hallway, yard, street | knob → mailbox flag pops → Jay's ear | end of street |
| jayhair | street, school | CU Jay tall hair → Jay posing at locker, townies copy | school hallway |
| refrain2 | house | sock / sock / balloon / sock / Dad by his tie | – (fast POV) |
| stuck | hallway mirror | Toby covered, sock snaps back | window |
| school | classroom | socks → balloon → tie on back | – |
| dad | classroom | Dad walking backwards on the tie, waves | hallway door |
| ban | living room (day) | Mom wraps the socks, present under tree | window |
| refrain3 | hallway | shrinking sparks ×4 → knob zaps Toby | – |
| bite | hallway | CU Toby vs knob with cartoon eyes | door window |
| glitter | living room (Eve) | Jay trips → glitter wave → gold rug, family in a row | by the tree |
| tries | living room, hallway | broom → tape → Dad packing | by the tree |
| socks | living room | Mom hands the present, socks glow in the box | by the tree |
| refrain4 | living room | socks on / hair up / dive / POV roll / top shot | by the tree |
| clean | living room | clean rug, Dad drops suitcase → Toby gold → mirror-ball spots | in the spots |
| dancer | living room | Dancer dances in the spots → his suitcase and pillow by the tree | front |
| mom | living room | CU Mom nod → Toby tiny smile | dancing with Jay and Dad |
| refrain5 | living room → hallway | high fives Jay / Dad / Mom / Dancer / doorknob | in the frame |
| loop | hallway | mirror of hook, hand to knob → cut to frame 0 | window |

## 7. YouTube package (in `script.json`)
- **Title (38 chars, first person, ≠ hook):** I became a disco ball on Christmas Eve
- **Description:** "Every winter, the doorknobs bite everybody. I charge up in wool socks, and Mom banned them. Then the glitter jar fell over on Christmas Eve." / "A made-up story. Do doorknobs bite you too?"
- **Hashtags:** #storytime #christmas #shorts
- **Hook overlay:** I CHARGE UP ON PURPOSE (frame 0 to 2.5 s)
- **post_window:** Sat 2026-12-05, 11:00 ET (17:00 dansk tid)
- AI label: not needed (clearly animated fiction, the voice imitates no real person).

## 8. Open questions for the Director
- **Post slot:** Sat 5 Dec 11:00 ET is also the suggested slot for #5 *Christmas Lights* (5–6 Dec). If both are ready, one of them moves to Sun 6 Dec. ZAP is not date-bound, so it can also take the Trend Scout's slot (Mon 14 Dec).
- **Length:** 129 words, about 43.0 s estimated. If the real timing runs over 44 s, cut "He calls it style." (−1.2 s; chain 1 then ends on "Jay's hair still stands up.") or the `dancer` beat (−1.6 s; then refrain 4→5 drops to about 5.7 s apart).
- **Hook #1 vs #2:** #1 is the Trend Scout's ⭐ line with the clean loop; #2 avoids the "everybody … except me" template. Both use the same frame 0.
- **Refrain gap 3→4** is about 9.5 s (just over the 7–9 s target); it carries the whole Christmas Eve setup.
