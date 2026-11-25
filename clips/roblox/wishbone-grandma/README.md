# Wishbone Grandma (Roblox-3D first-person story #1)

**Channel:** `roblox` (new direction, 20 Nov 2026, see `design/ny-retning-roblox.md`) · **Style:** `roblox3d`
**Post window:** Sun 22 to Thu 26 Nov 2026 (Thanksgiving is Thu 26 Nov, Black Friday 27 Nov)
**Voice:** channel default (Kokoro `am_puck`, speed 1.08), deadpan · **Captions:** one word at a time, centre, Lilita One, keywords yellow
**Refrain:** `SNAP` (the sound of a wishbone / breadstick breaking), 3 times as its own beat, plus "snap" ×3 inside the training gag
**Length:** 127 words, 18 beats, cut 25 Nov 2026 for the paced voice (`engine3d/tts_paced.py`: a breath between sentences) → **42.9 s** measured (was 150 words / 56 s). Fewer sentence breaks (commas instead of full stops) because every sentence costs ~0.36 s pause plus a drawn-out last word.
**Fiction:** fully made up. No brands, no real people, no fact check needed (no sources in the description).

## 1. Three premises
| # | Premise (one line) | Refrain |
|---|---|---|
| A | "In my family, everybody wants the turkey. Except me. I want the wishbone." A kid trains all year to beat Grandma, the undefeated wishbone champion. | SNAP |
| B | "Every Thanksgiving my family plays one game: who can stay awake after dinner. Nobody has ever beaten Uncle Gary." A kid trains to resist the food coma. | YAWN |
| C | "In my house, the mashed potatoes are not a side dish. They are my whole career." A kid trains to make the smoothest potatoes in the county for Grandma's taste test. | SMASH |

**Picked A (wishbone).** It is the most Thanksgiving-only thing there is (every US teen knows the wishbone pull), it has a
built-in two-person duel with a clear winner, the sound is short and crisp (SNAP works as a one-syllable onomatopoeia, which
Puck says cleanly), and it gives an easy twist (Grandma's secret: she never pulls) and a warm, wholesome ending.
B has a sleepy, low-energy refrain (YAWN kills tempo). C is funny but the goal is less clear in 2 seconds and has no rival.

## 2. Five hooks (first lines) – Scriptwriter's suggested scores (Director decides)
Scores: Stop power / Clarity / Curiosity / Mute test (no overlay on this channel, so: picture + word captions) / Honesty.

| # | Hook | Formula | Stop | Clar. | Cur. | Mute | Hon. | **Total** |
|---|---|---|---|---|---|---|---|---|
| 1 | **In my family, everybody wants the turkey. Except me.** | Reference formula: world + why I'm different | 4 | 4 | 5 | 5 | 5 | **23** |
| 2 | My grandma has not lost a wishbone in forty years. | Undefeated rival | 4 | 5 | 4 | 4 | 5 | **22** |
| 3 | In my house, the turkey is just packaging for the wishbone. | Absurd deadpan claim | 4 | 3 | 4 | 3 | 5 | **19** |
| 4 | Every Thanksgiving, I lose to an eighty year old. | Underdog confession | 4 | 4 | 4 | 3 | 4 | **19** |
| 5 | I trained all year for two seconds of Thanksgiving. | Effort vs. payoff | 3 | 3 | 4 | 3 | 5 | **18** |

**Pick: #1 (23/25).** Copies the exact shape of the 7M-like reference ("In this town, everybody is out partying, except me"),
first word at 0 s, the picture explains itself without sound (whole family lunging at a turkey, one kid calmly holding a tiny
bone), and it sets up the loop: the last line ("I wished for next year's wishbone.") runs straight back into it.
Hook #2 is not wasted: it is the third line (beat `champ`).

## 3. Script (beat by beat)
Times are the real paced-voice timings from `--prepare` (25 Nov 2026, total 42.9 s incl. 0.6 s tail).

| # | Beat id | Text | hl | ~Time (s) |
|---|---|---|---|---|
| 1 | `hook` | In my family, everybody wants the turkey. Except me. I want the wishbone. | turkey · wishbone | 0.0–4.4 |
| 2 | `refrain1` | Snap, snap, snap, snap, snap. | snap | 4.4–6.1 |
| 3 | `champ` | Grandma has forty wins, Grandma never loses. | forty · never | 6.1–9.2 |
| 4 | `train` | I train, two hundred breadsticks before breakfast. | train · breadsticks | 9.2–11.2 |
| 5 | `three` | I snap celery, snap pretzels, snapped the remote. | celery · pretzels · remote | 11.2–14.1 |
| 6 | `remote` | It only shows parades. | parades | 14.1–15.6 |
| 7 | `chant` | Grip, pull, twist, again. | grip · again | 15.6–17.2 |
| 8 | `pull` | Today Grandma took one end, I took the other. | today · other | 17.2–19.6 |
| 9 | `refrain2` | Snap, snap, snap, snap, snap. | snap | 19.6–21.3 |
| 10 | `flew` | I pulled, I flew past the turkey, past the pie, into the potatoes. | flew · potatoes | 21.3–25.2 |
| 11 | `potatoes` | Potatoes have my face, Grandma never loses. | face · never | 25.2–27.9 |
| 12 | `secret` | She said she never pulls, she holds still. | never · still | 27.9–30.2 |
| 13 | `rematch` | Uncle Gary brought a backup turkey. | backup · turkey | 30.2–32.0 |
| 14 | `standoff` | We froze one hour, two hours, the dog sneezed. | froze · sneezed | 32.0–34.5 |
| 15 | `refrain3` | Snap, snap, snap, snap, snap. | snap | 34.5–36.3 |
| 16 | `win` | I got the big piece, Grandma smiled, that was her wish. | big · wish | 36.3–39.3 |
| 17 | `callback` | Grandma never loses. | never · loses | 39.3–40.9 |
| 18 | `loop` | I wished for next year's wishbone. | wishbone | 40.9–42.9 |

**How the recipe is used**
- **Arc:** goal (the wishbone) → obsession (breadsticks, snapping everything, door-handle drills) → failure (flies into the
  potatoes) → twist (Grandma's secret: she never pulls, she holds still + backup turkey) → triumph (big piece) → loop line.
- **Callback ×3, lands differently:** "Grandma never loses." (1) brag/threat → (2) after my defeat, painful → (3) she *lost*
  the bone but got her wish ("that was her wish" = me winning), so she still never loses. Warm ending.
- **Rule-of-three chains with a twisted third + dry after-line:**
  1. celery / pretzels / **the remote** → "It only shows parades."
  2. past the turkey / past the pie / **into the potatoes** → "Potatoes have my face."
  3. one hour / two hours / **the dog sneezed** → SNAP.
- **Chant** "Grip, pull, twist, again." (like "Fold, fold, tuck, roll") sets up the twist: her secret is the opposite (never pull).
- **Refrain** at ~3.6 s, ~19 s, ~34 s, always its own beat; the gap 5–19 s is bridged by "I snap celery, snap pretzels, snapped…".
- **Loop:** "I wished for next year's wishbone." → "In my family, everybody wants the turkey. Except me. I want the wishbone."
- **Spoken text check:** words only, no digits/symbols/hyphens ("forty", "two hundred", "wishbone" are single words).
  Contraction "year's" is the only apostrophe (same as "Here's"/"That's" in earlier clips).

## 4. Cast (fixed looks – reuse in every shot)
| Character | Look | Default face |
|---|---|---|
| **Me (hero)**, ~15 | Mustard-yellow beanie, forest-green hoodie with one white chest stripe, grey sweatpants, white sneakers. During training: red sweatband over the beanie. | Neutral/deadpan (the joke is that he never overreacts, except in the shock moments) |
| **Grandma**, ~80 | Silver hair in a round bun, big round glasses, purple cardigan, pearl necklace, tiny gold wishbone pin. | Smug, small smile |
| **Uncle Gary** | Big, red-and-black flannel shirt, brown beard, orange cap. | Happy, proud |
| **Dad** | Blue sweater, glasses, holds the remote. | Neutral/confused |
| **Mom** | Pink sweater, ponytail. | Happy |
| **Cousin Lily**, ~8 | Striped shirt, pigtails, braces. | Shocked/excited |
| **Cousin Max**, ~13 | Headphones round neck, grey hoodie. | Bored → shocked |
| **Biscuit (dog)** | Blocky golden-brown dog, floppy ears, red collar. | Sleepy |

## 5. Sets (3, reusable)
- **A – Dining room** (main set): long table with roast turkey, pumpkin pie, big bowl of mashed potatoes, corn, candles,
  autumn-leaf centrepiece; wall with **forty small framed wishbones** and a gold "CHAMPION" plaque without any brand; wall clock; window with evening light.
- **B – Kitchen + living room** (open plan, one set): counter, fridge, mountain of breadsticks, celery, pretzel bowl;
  couch and TV (screen shows a **generic** balloon parade: plain balloons and floats, no real characters or logos).
- **C – Front porch / front door** at dusk: door, porch light, autumn leaves, two chairs.

## 6. Shot list (new shot at least every 2.5 s; refrain = POV hands + fast cuts + big "SNAP!" text)
| Beat | Shot | Camera | Set | Characters | Action | Emotion |
|---|---|---|---|---|---|---|
| hook | 1a (0.0 s, already moving) | Wide, slow push-in | A | Whole family, hero, dog | Everyone lunges at the turkey with forks at once, chaos; hero sits still in the middle. | Family: happy/greedy · hero: neutral |
| hook | 1b | Close-up | A | Hero | On "Except me", hero lifts a tiny wishbone between two fingers to camera. | Determined |
| refrain1 | 2a–2e | POV hands, 5 cuts (one per word) | B | Hands only | Snap a breadstick on every "snap"; crumbs fly; big "SNAP!" text pulses. | – |
| champ | 3a | Medium, push-in | A | Grandma | Grandma in front of the wall of forty framed wishbones, polishing one. | Smug |
| champ | 3b | Extreme close-up | A | Grandma | On "Grandma never loses": glasses glint. | Smug |
| train | 4a | Wide | B (dawn, blue light) | Hero (sweatband) | Hero alone at counter facing a mountain of breadsticks. | Determined |
| train | 4b | Over-shoulder | B | Hero | Snapping breadsticks at high speed, a little tally counter clicks up. | Determined |
| three | 5a | POV hands | B | Hands | Snap celery. | – |
| three | 5b | POV hands | B | Hands | Snap pretzel. | – |
| three | 5c | Close-up hero face, then POV hands | B (couch) | Hero | Snaps the TV remote in half. | Shocked |
| remote | 6a | Medium | B (couch) | Dad | Dad clicks the taped-together remote; TV: parade, parade, parade. | Dad: confused |
| chant | 7a–7d | 4 fast cuts: close-up / wide / close-up / wide | B | Hero | Wishbone tied to a door handle: grip, pull, twist, reset. | Determined |
| pull | 8a | Wide, low angle | A | Whole family around table | Everyone leans in, candles flicker, dramatic standoff. | Family: excited |
| pull | 8b | Over-shoulder (hero → Grandma) | A | Hero, Grandma | Each pinches one end of the wishbone. | Hero: determined · Grandma: smug |
| refrain2 | 9a–9e | Extreme close-ups, 5 cuts | A | Fingers, eyes, bone | Hero's fingers, Grandma's eyes, the bone bending, bending… SNAP. Big "SNAP!" text. | Hero: determined |
| flew | 10a | Wide, slow motion | A | Hero, family | Hero launches backwards over the table: past turkey, past pie… | Hero: shocked · family: shocked |
| flew | 10b | Close-up | A | Hero | …face first into the mashed potato bowl, splat. | Shocked |
| potatoes | 11a | Close-up | A | Hero | Hero lifts head; perfect face print left in the potatoes. | Neutral/deadpan |
| potatoes | 11b | Medium | A | Grandma | Grandma holds up the big piece. | Smug |
| secret | 12a | Medium two-shot | C (dusk) | Grandma, hero | On the porch chairs; Grandma leans in and whispers. | Grandma: smug · hero: neutral |
| secret | 12b | Close-up | C | Hero | On "She holds still": jaw drops. | Shocked |
| rematch | 13a | Medium, from inside looking at the door | C/A | Uncle Gary | Door swings open; Uncle Gary holds a second whole turkey up like a trophy. | Happy/proud |
| standoff | 14a | Medium two-shot, locked off | A | Hero, Grandma | Both hold the new wishbone, frozen. Wall clock jumps an hour. | Both: determined |
| standoff | 14b | Wide | A | Family asleep, dog | Family asleep in chairs, candles burned down (two hours). | Sleepy |
| standoff | 14c | Close-up, low | A (under table) | Dog | Biscuit sneezes. | Sleepy → shocked |
| refrain3 | 15a–15e | Fast cuts, whip pans | A | Grandma, hero, family | Grandma flinches, bone snaps from every angle, family wakes up. Big "SNAP!" text. | Family: shocked |
| win | 16a | Close-up | A | Hero | Hero stares at the big piece in his hand. | Shocked → happy |
| win | 16b | Medium | A | Grandma, hero | Grandma smiles and pats his beanie. | Grandma: happy |
| callback | 17a | Extreme close-up | A | Grandma | Tiny wink. | Smug |
| loop | 18a | Wide, same framing as 1a | A | Whole family, hero | Family lunges at the turkey again; hero sits still holding the small piece (matches frame 1 so it loops). | Hero: neutral |

## 7. YouTube package (in `script.json`)
- **Title (36 chars, ≠ first line):** Grandma hasn't lost this in 40 years
- **Description:** "I trained all year to beat my grandma at the Thanksgiving wishbone. It did not go as planned." /
  "A made-up story. Who is undefeated at your table?"
- **Hashtags:** #thanksgiving #storytime #shorts
- AI label: not needed (clearly animated, voice imitates no real person).
