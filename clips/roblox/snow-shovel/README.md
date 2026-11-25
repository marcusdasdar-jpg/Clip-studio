# Snow Shovel – Tryhard Toby #3 (Roblox-3D first-person story)

**Channel:** `roblox` – Tryhard Toby (`branding/tryhard-toby/`) · **Style:** `roblox3d`
**Premise:** T1 from the idea scout (`crew/trendrapport.md`, 24 Nov 2026), picked by the Director:
"First snow tonight. Everybody bought a sled. I bought a shovel."
**Post:** **Sun 29 Nov or Mon 30 Nov 2026, 15:00 ET** (21:00 Danish time). If a concrete first-snow warning hits the
Northeast/Midwest, move it to the evening before. Not tied to a date, so it also works all winter.
**Voice:** channel default (Kokoro `am_puck`), deadpan · **Captions:** one word at a time, keywords yellow
**Refrain:** `SCRAPE` (the shovel blade on asphalt), 3 times as its own beat
**Length:** 135 words, 18 beats, cut 25 Nov 2026 for the paced voice (`engine3d/tts_paced.py`: a breath between sentences) → **42.8 s** measured (was 147 words / 52 s). Fewer sentence breaks (commas instead of full stops) because every sentence costs ~0.36 s pause plus a drawn-out last word.
**Fiction:** fully made up. No brands, no real places or people, no weather claims about a real place, no fact check needed.

**Different from #1 and #2 on purpose:** outdoors, in snow, no food, no family dinner, no contest, no judge. The failure is
new: Toby doesn't lose, he becomes the kid who *ruined* the snow day. The twist comes out of the training (what he can
shovel away, he can shovel back), not out of luck. No lines from the reference or our earlier clips
("Party tonight?", "Grandma never loses", "Two hundred before breakfast" are not used).

## 1. Premise (from the scout, used as written)
Toby trains all November to shovel snow before any snow has fallen → the first snow comes and he clears the whole town
before sunrise → roads clear, school opens, everybody is (friendly) mad → that night he shovels all the snow back into one
mountain in front of the school door → snow day **and** the biggest sled hill in town.

## 2. Five hooks (first lines) – Scriptwriter's suggested scores (Director decides)
Scores: Stop power / Clarity / Curiosity / Mute test (no overlay on this channel: picture + word captions) / Honesty.

| # | Hook | Formula | Stop | Clar. | Cur. | Mute | Hon. | **Total** |
|---|---|---|---|---|---|---|---|---|
| 1 | **First snow tonight. Everybody bought a sled. I bought a shovel.** | World + why I'm different (contrast, deadpan) | 4 | 5 | 5 | 5 | 5 | **24** |
| 2 | Everybody in my town wants a snow day. Except me. | Reference formula, plain | 4 | 5 | 4 | 4 | 5 | **22** |
| 3 | I shoveled the snow day. | Absurd confession | 4 | 3 | 5 | 3 | 5 | **20** |
| 4 | My whole school is mad at me. Because I shoveled. | Consequence first | 4 | 3 | 4 | 3 | 4 | **18** |
| 5 | I trained all November for snow that never came. | Effort with no payoff | 3 | 3 | 4 | 3 | 4 | **17** |

**Pick: #1 (24/25).** First word at 0 s. The world (first snow), what everyone else does (sled) and why Toby is different
(shovel) in about 3 s, as three tiny sentences with the deadpan anticlimax last. It passes the mute test best: a street of
kids holding up new sleds, one kid in a mustard beanie holding up a shovel. It sets up the loop ("Next snow tonight. I
bought a bigger shovel."). Hooks #3 and #4 are not wasted: #3 is the clip's internal title and the punchline of `jay2`
("Snow day? I shoveled it."), and the YouTube title is a variant of it.

## 3. Script (beat by beat)
Times are the real paced-voice timings from `--prepare` (25 Nov 2026, total 42.8 s incl. 0.6 s tail).

| # | Beat id | Text | hl | ~Time (s) |
|---|---|---|---|---|
| 1 | `hook` | First snow tonight. Everybody bought a sled. I bought a shovel. | sled · shovel | 0.0–3.7 |
| 2 | `refrain1` | Scrape, scrape, scrape, scrape, scrape. | scrape | 3.7–5.7 |
| 3 | `jay1` | Jay checks the sky, snow day? I check my shovel. | snow · day | 5.7–8.8 |
| 4 | `train` | I shoveled leaves, I shoveled sand, I shoveled Jay's party. | leaves · sand · party | 8.8–12.5 |
| 5 | `party` | The party is fine, it's at my house. | fine · house | 12.5–14.5 |
| 6 | `snow` | Then it snowed all night. | snowed | 14.5–15.8 |
| 7 | `refrain2` | Scrape, scrape, scrape, scrape, scrape. | scrape | 15.8–17.8 |
| 8 | `town` | I did our driveway, the street, the whole town. | driveway · town | 17.8–20.2 |
| 9 | `plow` | The snowplow took notes. | snowplow · notes | 20.2–21.7 |
| 10 | `open` | Clear roads, so school was open. | clear · open | 21.7–23.6 |
| 11 | `jay2` | Jay looked at me, snow day? I shoveled it. | day · shoveled | 23.6–26.3 |
| 12 | `mad` | My class was mad, the teachers too, the principal brought a sled. | mad · sled | 26.3–29.8 |
| 13 | `refrain3` | Scrape, scrape, scrape, scrape, scrape. | scrape | 29.8–31.7 |
| 14 | `mountain` | I put it all back, one pile, right at the school door. | back · pile · door | 31.7–34.7 |
| 15 | `jay3` | Jay looked up, snow day? Snow day. | snow · day | 34.7–37.1 |
| 16 | `hill` | Best sled hill in town. | best · hill | 37.1–38.6 |
| 17 | `principal` | The principal went first. | principal · first | 38.6–40.2 |
| 18 | `loop` | Next snow tonight, I bought a bigger shovel. | bigger · shovel | 40.2–42.8 |

**How the recipe is used**
- **Arc:** goal (be ready for the first snow) → obsession (shovels leaves, sand, a whole party) → it snows, he over-delivers
  (whole town clean before sunrise) → failure (school opens, everybody is mad: "I shoveled it.") → twist (he puts it all
  back, in one pile, at the school door) → triumph (snow day plus the best sled hill in town) → loop line.
- **Callback ×3, lands differently: "Snow day?"** (1) Jay, hopeful, at the sky; Toby only cares about his shovel →
  (2) Jay, at an open school: "I shoveled it." (Toby is the villain) → (3) Jay, at the mountain: "Snow day." (the question
  is answered, by Toby, flat and final).
- **Rule-of-three chains with a twisted third + dry after-line:**
  1. leaves / sand / **Jay's party** → "The party is fine, it's at my house." (bonus: the boy who never goes to parties
     now has one at his house – fits the channel line "Everyone's out partying. Except me.")
  2. our driveway / the street / **the whole town** → "The snowplow took notes."
  3. my class was mad / the teachers too / **the principal brought a sled** → paid off at the end: "The principal went first."
- **Small three-step build** in `mountain`: "I put it all back, one pile, right at the school door."
- **Refrain** at ~3 s, ~14 s, ~27 s, always its own beat (gaps ~11 s and ~13 s). Meaning shifts: training on bare
  asphalt → clearing the snow (the mistake) → putting it back (the fix). Same rhythm each time so it can be mimed.
- **Loop:** "Next snow tonight, I bought a bigger shovel." → "First snow tonight. Everybody bought a sled. I bought a shovel."
- **Spoken text check:** words only, no digits/symbols/hyphens. Apostrophes only in "Jay's" and "It's". "snowplow" is one word.

## 4. Cast (fixed looks from `engine3d/cast.py` – never change them)
| Character | Look | Default face |
|---|---|---|
| **Toby** (`Toby()`, "I") | Mustard beanie with pompom, brown hair, green hoodie with white stripe, grey pants, white shoes. Prop: a big shovel (plain red blade, wooden handle, no brand). In `loop`: a shovel twice as big. No coat (keep the fixed look). | Deadpan (tiny guilty glance in `jay2`, tiny smile in `hill`) |
| **Jay** (`Jay()`) | Orange shirt with yellow stripe, red cap, navy pants, darker skin. Prop: a new plain blue sled (no brand). | Hopeful grin → disappointed (`jay2`) → jaw drop → big grin |
| **Dancer** (`Dancer()` + `.dance(t)`, silent) | Dark skin, purple top, neon-green shoes, headphones, sunglasses. Always dancing. | Happy |
| **The principal** (this video only) | Grey bob, red glasses, navy blazer, lanyard. Prop: a brand new bright yellow sled with a white price tag still on it. | Sad hugging the sled → overjoyed on it |
| **Snowplow driver** (this video only) | Orange hi-vis jacket, earmuffs, notebook. Generic orange plow truck, no logo/text. | Impressed, focused |
| **Classmates / teachers / neighbours** | Generic blocky townspeople in bright winter colours, plain sleds. | Grumpy (friendly, arms crossed, no pointing) → happy |

## 5. Sets (3, reusable)
- **A – Toby's driveway + garage** (dusk / night / bare November): open garage with a shovel rack, the driveway, a leaf
  pile, a small sandbox, the front yard, and the neighbour's yard next door (Jay's party: string lights, snack table, no
  speaker logos). Across the street a house with a lit window (Dancer in it in the hook). Also Toby's bedroom window view
  onto the street (can be the same street seen from above).
- **B – Snowy town street** (= Burrito street B with a snow layer and street lamps): deep snow at night, cars as white
  lumps, then perfectly clean asphalt with snow banks on the sides; high aerial version for `town`.
- **C – School front (new, reusable for T3/T5/T6):** steps, big double front door, a sign board (blank → "OPEN"), a
  schoolyard in front (where the sleds land, away from any road), a hallway/office door glimpse for `mad`. For the
  finale: a snow mountain taller than the school, covering the door. The school is empty at night (nobody is shut in).

## 6. Shot list (new shot at least every 2.5 s; refrain = POV shovel + fast cuts + big "SCRAPE!")
| Beat | Shot | Camera | Set | Characters | Action | Face |
|---|---|---|---|---|---|---|
| hook | 1a (0.0 s, already moving, flakes falling) | Wide, slow push-in toward Toby | A→B (driveway facing the street, dusk) | Jay, neighbours, Toby; **Dancer** in the lit window across the street, dancing with a sled | Jay and neighbours march past, each lifting a new sled on "Everybody bought a sled". | Neighbours/Jay: happy · Toby: deadpan |
| hook | 1b | Close-up, low angle | A | Toby | On "I bought a shovel": lifts the shovel to camera like a trophy. | Deadpan/determined |
| refrain1 | 2a–2e | POV hands, 5 cuts (one per word) | A (bare driveway, garage floor) | Hands | Blade scrapes bare asphalt, garage floor, asphalt…; a little dust; big "SCRAPE!" | – |
| jay1 | 3a | Medium | A | Jay | Jay hugs his sled and stares at the sky: "Snow day?" | Hopeful |
| jay1 | 3b | Close-up | A | Toby | Runs his thumb along the shovel blade like a sword. | Deadpan |
| train | 4a | Medium | A (November) | Toby | Shovels a leaf pile, leaves fly over his shoulder. | Determined |
| train | 4b | Medium | A | Toby | Shovels the sandbox, sand arcs. | Determined |
| train | 4c | Wide | A (neighbour's yard) | Toby, Jay, party guests | One giant scoop lifts the whole party: string lights, snack table, guests still dancing on the blade. | Guests: happy · Toby: deadpan |
| party | 5a | Wide | A (Toby's front yard) | Toby, Jay, guests | Party set down in Toby's yard, still going; Toby stands in the middle, shovel planted. Jay waves. | Toby: deadpan · Jay: happy |
| snow | 6a | Time lapse, locked off | B (from the bedroom window) | – | Street fills with snow, cars become white lumps. | – |
| snow | 6b | Extreme close-up | Bedroom (dark) | Toby | Eyes open in the dark. | Determined |
| refrain2 | 7a–7e | POV shovel, 5 cuts, street lamp | B (night) | Hands | Blade bursts through deep snow, snow flies in arcs; big "SCRAPE!" | – |
| town | 8a / 8b / 8c | Three shots, each wider | A → B → aerial B | Toby (tiny in 8c) | Clean driveway → clean street → whole town with a perfect clean grid of roads, one mustard dot. | Deadpan |
| plow | 9a | Medium tracking | B (before dawn) | Toby, snowplow driver | Orange plow crawls behind Toby on clean asphalt; driver leans out writing in a notebook. | Driver: impressed |
| open | 10a | Medium | C (sunrise) | – | Sign board flips to "OPEN"; buses roll up on spotless roads. | – |
| jay2 | 11a | Medium two-shot | C (steps) | Jay, Toby | Jay, sled under his arm, turns slowly to Toby: "Snow day?" | Jay: disappointed |
| jay2 | 11b | Close-up | C | Toby | "I shoveled it." Tiny guilty glance down at the shovel. | Deadpan, a bit guilty |
| mad | 12a | Medium | C (hallway) | Classmates | Row of classmates, arms crossed, same grumpy look. | Grumpy (friendly) |
| mad | 12b | Medium | C (staff room door) | Teachers | Same look, mugs in hand. | Grumpy |
| mad | 12c | Medium, slow push-in | C (office door) | Principal | Hugs her brand new sled, price tag dangling. | Sad |
| refrain3 | 13a–13e | POV shovel, 5 fast cuts | B (night, empty) | Hands | Scooping the snow banks *back* off the road edges; a long wall of scoops grows; big "SCRAPE!" | – |
| mountain | 14a | Wide, slow tilt up | C (night → dawn) | Toby, **Dancer** | From Toby on the steps up a snow mountain taller than the school, covering the door; on "door" the top: **Dancer already dancing on the summit.** (Main Dancer moment.) | Toby: deadpan · Dancer: happy |
| jay3 | 15a | Medium two-shot | C (morning) | Jay, Toby | Jay stares up, jaw dropped, sled slides out of his hands; Toby gives one flat nod: "Snow day." | Jay: shocked → happy · Toby: deadpan |
| hill | 16a | Wide | C | Whole school, Dancer | Everybody sledding down the mountain into the schoolyard (away from any road), cheering; Dancer still dancing on top. | Happy |
| hill | 16b | Close-up | C | Toby | Tiny smile, leaning on the shovel. | Deadpan → tiny smile |
| principal | 17a | Medium tracking | C | Principal | Rockets down on her new sled, price tag flapping, arms up. | Overjoyed |
| loop | 18a | Same framing as 1a | A→B (dusk, flakes) | Neighbours with sleds, Toby | Everyone with sleds again; Toby lifts a shovel twice as big (matches frame 1 so it loops). | Deadpan |

**Safety/wholesome notes for the Animator:** the shovel never touches a person; party guests ride the blade dancing and
are set down happily. Nobody is mad in a mean way (no pointing, no names). The mountain blocks an empty school at night;
nobody is shut in. Sleds go into the schoolyard, never onto a road. No brands on sleds, shovels, plow or school.

## 7. YouTube package (in `script.json`)
- **Title (41 chars, ≠ first line):** I accidentally shoveled away our snow day
- **Description:** "First snow of the year. Everybody bought a sled. I trained all November with a shovel." /
  "A made-up story."
- **Hashtags:** #snowday #storytime #shorts
- AI label: not needed (clearly animated, voice imitates no real person).

## 8. Open questions for the Director
- **"Snow day? Snow day."** relies on Puck reading the first as a question and the second flat. If the TTS reads both
  the same, change `jay3` to "Jay looked up. Snow day? I nodded. Snow day." (+2 words, 149 total).
- **Optional 4th refrain** (sled runners scraping down the hill) between `principal` and `loop`: +5 words = 152, slightly
  over the 150 cap, so I left it out. The Animator can add a sled-scrape sound effect under `hill`/`principal` instead.
- **Logic stretch:** "School was open" after one night of snow – the joke is that Toby cleared every road, so it is
  deliberate. The principal is "she" only in the shot list; the text never uses a pronoun, so the Animator can choose.
