# Christmas Lights (TOBY'S CRAZY WORLD #5)

**Channel:** `roblox` (TOBY'S CRAZY WORLD, @TOBYSCRAZYWORLD, see `design/ny-retning-roblox.md`) · **Style:** `roblox3d`
**Premise (Marcus, kept):** everybody in my town is out partying, but I'm home practicing putting up Christmas decorations, because Mom got hurt so I have to do it. It ends with everybody decorating.
**Post window (suggestion):** Sat 5 Dec or Sun 6 Dec 2026, 11:00 ET (the first big weekend for putting up house lights, per `crew/trendrapport.md`). Works until Christmas.
**Voice:** Kokoro `am_puck`, paced (`engine3d/tts_paced.py`), deadpan; refrain high pitched and fast · **Captions:** one word at a time, keywords yellow
**Refrain:** `BLING` (one decoration snapping on and lighting up). 5 times, each its own beat, each BLING = one visible light/decoration.
Not in the used list (HUSS, SNAP, SCRAPE, PUFF, ZIP, DING, CLICK, JINGLE, ZING, HO …).
**Version:** v1 (26 Nov 2026). **Length:** 140 words (115 story + 25 refrain), 17 beats → **43.3 s** measured (`--prepare`: paced voice 42.67 s + 0.6 s tail).
**Fiction:** fully made up. No brands, no real places or people, no fact check needed.

## 1. Plot spine (the one thing a 14-year-old must follow)
1. **Setup / goal:** my whole street is at a party. I'm home. Mom sprained her ankle, so the lights are my job. Mom says: practice first.
2. **Training:** I practice on the dog, the fridge, then Jay (who came to get me for the party). Saturday: the real house, way too much.
3. **Defeat:** I plug it in. The whole street goes dark, even the party. Everybody comes over, mad.
4. **Turn:** Mom says: too many lights for one house. So I split them up.
5. **Triumph:** every house lights up, then the party starts decorating. The dancing guy decorates himself.
6. **Loop:** "Now my whole street decorates. Mom says, start with the dog." → "My whole street is at a party. I'm home, decorating the dog."

Each turn is said once, plainly. The turn is one rule a kid knows (too much on one plug), and the fix is visible (one string per house).

## 2. Five hooks (Scriptwriter's suggested scores; Director decides)
Scores: Stop / Clarity / Curiosity / Mute (overlay + picture) / Honesty.

| # | Hook (spoken from 0.0 s) | Overlay | Formula | Stop | Clar. | Cur. | Mute | Hon. | **Total** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **My whole street is at a party. I'm home, decorating the dog.** | MY DOG IS A CHRISTMAS TREE | World + why I'm different (absurd twist) | 5 | 4 | 5 | 5 | 5 | **24** |
| 2 | I blacked out my whole street with Christmas lights. | ONE PLUG. WHOLE STREET DARK. | Absurd result first | 5 | 4 | 4 | 4 | 4 | **21** |
| 3 | Everybody's partying tonight. I'm putting lights on the fridge. | THE FRIDGE GETS LIGHTS | Contrast, object twist | 4 | 4 | 4 | 4 | 5 | **21** |
| 4 | Mom sprained her ankle. Now I'm in charge of Christmas. | MOM'S OUT. I'M ON LIGHTS. | Stakes / responsibility | 3 | 5 | 4 | 3 | 5 | **20** |
| 5 | Mom is on the couch. I'm on Christmas duty. | CHRISTMAS DUTY | Plain contrast | 3 | 4 | 3 | 3 | 5 | **18** |

**Pick: #1 (24/25).** First word at 0.00 s, world + why I'm different in 3.3 s, and "the dog" is the twist that opens the loop
(why the dog? why not at the party?). The why (Mom's ankle) follows at 4.4 s, right after the first BLING. Mute test: a party glowing
across the street vs. Toby kneeling by a dog in lights, overlay "MY DOG IS A CHRISTMAS TREE" (adds, does not repeat the line).
It avoids "In this town" and "Except me" (fading meme wording, `crew/trendrapport.md`). Clarity is 4, not 5, because the
reason (Mom) only lands at 4.4 s. Hook #2 is the YouTube title (≠ hook). It scores lower as a hook because it gives away the defeat.

## 3. Script v1 (beat by beat)
Times are the real paced-voice timings (`build/timeline.json`).

| # | Beat id | Text | hl | Time (s) |
|---|---|---|---|---|
| 1 | `hook` | My whole street is at a party. I'm home, decorating the dog. | party · dog | 0.00–3.28 |
| 2 | `refrain1` | Bling, bling, bling, bling, bling. | bling | 3.28–4.37 |
| 3 | `why` | Mom sprained her ankle. So the lights are my job. | ankle · job | 4.37–7.41 |
| 4 | `mom1` | Mom says, practice first. | practice | 7.41–9.20 |
| 5 | `train` | So I practiced. The dog. The fridge. Then Jay. | practiced · Jay | 9.20–12.88 |
| 6 | `refrain2` | Bling, bling, bling, bling, bling. | bling | 12.88–14.01 |
| 7 | `jay` | Jay came to get me for the party. Now Jay blinks. | party · blinks | 14.01–17.04 |
| 8 | `house` | Saturday, the house. Every wall, every window, the roof twice. | house · twice | 17.04–20.66 |
| 9 | `refrain3` | Bling, bling, bling, bling, bling. | bling | 20.66–21.72 |
| 10 | `plug` | I plugged it in. The whole street went dark. | plugged · dark | 21.72–24.47 |
| 11 | `party` | Even the party. Everybody came over, mad. | party · mad | 24.47–27.30 |
| 12 | `turn` | Mom says, too many lights for one house. So I split them up. | one · split | 27.30–30.59 |
| 13 | `refrain4` | Bling, bling, bling, bling, bling. | bling | 30.59–31.75 |
| 14 | `town` | Every house lit up. Then the party started decorating. | lit · decorating | 31.75–35.10 |
| 15 | `dancer` | The dancing guy decorated himself. Best house on the street. | himself · Best | 35.10–38.44 |
| 16 | `refrain5` | Bling, bling, bling, bling, bling. | bling | 38.44–39.53 |
| 17 | `loop` | Now my whole street decorates. Mom says, start with the dog. | decorates · dog | 39.53–43.27 |

## 4. Recipe notes
- **Refrain (more focus, Marcus' new rule):** 5 beats at 3.3 / 12.9 / 20.7 / 30.6 / 38.4 s (gaps 9.6 / 7.8 / 9.9 / 7.8 s).
  Each burst is ~0.8 s of voice. The refrain IS the action: every BLING = one decoration snaps on and lights up. It counts up the story:
  (1) the dog → (2) Jay → (3) the house, too much → (4) one house per BLING, the street comes back → (5) a star on everything (finale).
- **Running phrase, "Mom says":** practice first (setup) → too many lights for one house (the turn) → start with the dog (loop).
  Mom never leaves the couch; she directs like a coach. Her ankle is only an ice pack and a pillow.
- **Rule of three with a twisted third:**
  1. the dog / the fridge / **Jay** → afterline "Jay came to get me for the party. Now Jay blinks."
  2. every wall / every window / **the roof twice** (sets up the overload and the blackout).
- **"My whole street"** opens (at a party) and closes (decorates). Same three words, new meaning.
- **Dancer payoff:** beat 15, he decorates himself and becomes "best house on the street".
- **Loop:** "…Mom says, start with the dog." → "My whole street is at a party. I'm home, decorating the dog." The last shot mirrors the hook frame.
- **Spoken-text check:** words only, no digits, symbols or hyphens. Apostrophe only in "I'm". Verified with the real engine (word counts match).
- **Safety / advertiser-friendly:** Mom's injury is a sprained ankle shown as an ice pack only. The blackout is just lights going out:
  no sparks, smoke or fire. Toby never climbs a ladder or a roof. Lights are never around a neck: the dog wears a loose harness loop,
  Jay and the Dancer wear them as sashes. No brands on lights, boxes or the TV.
- **Pattern check (Idéspejder warning):** #2 and #4 end with Jay's party breaking and Toby saving it. Here **Toby breaks the party
  himself**, and the triumph is not a rescue but a conversion: the party stops partying and starts decorating.

## 5. Cast and sets (for the Animator)
- **Toby:** mustard beanie, green hoodie, deadpan; tiny smile only at the final BLING.
- **Jay:** orange shirt, red cap; from `jay` on, a string of blinking lights across his chest. **Dancer:** dark skin, purple top, sunglasses; in every outdoor shot, lit up at the end.
- **Mom** (this video only): generic, cozy sweater, on the couch, foot on a pillow with a blue ice pack, remote as a "coach" pointer.
- **Dog** (new prop): small blocky dog, calm, wears a loose loop of battery lights.
- **Sets (3):** (1) living room + kitchen (couch, window to the street, fridge), (2) Toby's front yard/house at night with the street
  and the party house across the road, (3) the same street wide (five houses in a row for refrain 4). Per-beat picture notes are in the
  `see` fields of `script.json`. No walking through doors: Jay is already standing in the door frame.

## 6. YouTube package (in `script.json`)
- **Title (37 chars, ≠ hook):** I blacked out my street for Christmas
- **Description:** "My whole street is at a party. I'm home, decorating the dog. Mom is on the couch with a sprained ankle, so the lights are my job." / "A made-up story. Who does the lights at your house?"
- **Hashtags:** #storytime #christmas #shorts
- AI label: not needed (clearly animated fiction, the voice imitates no real person).

## 7. Open questions for the Director
- Hook clarity: the reason (Mom) comes at 4.4 s, after refrain 1. Alternative: swap `refrain1` and `why`. That makes the hook clearer
  but delays the first BLING to ~7.5 s. I kept BLING early (Marcus' refrain focus).
- Refrain 5 (stars on everything) is a pure celebration beat, with no plot. If the clip must be shorter, cut it (−1.1 s → ~42.2 s).
