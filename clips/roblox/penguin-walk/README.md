# Penguin Walk (TOBY'S CRAZY WORLD)

**Channel:** `roblox` (TOBY'S CRAZY WORLD, @TOBYSCRAZYWORLD, see `design/ny-retning-roblox.md`) · **Style:** `roblox3d`
**Premise:** T86 WHOA "Penguin walk" from Idea-scout report #18 (9 Dec 2026), approved by Marcus. It is ice week, and everybody on Toby's street falls. Toby refuses to fall, so he trains with his knees locked. That locked-knee technique is exactly what knocks him down, and Grandma's one calm line fixes it.
**Post window:** **Thu 17 Dec 2026, 15:00 ET (21:00 dansk tid)**. The forecast has ice mornings after the season's coldest air (AccuWeather 8/12, a forecast only). The title never promises ice. Fallback: the first cold school week of January.
**Voice:** Kokoro `am_puck`, paced (`engine3d/tts_paced.py`), deadpan. The refrain is the anime shout (`jf_alpha`, `refrain_kana` ウォー, stilbibel 9 Dec) · **Captions:** one word at a time, with keywords in yellow.
**Refrain:** `WHOA`. Each WHOA shows Toby in **slow motion**: one foot slips, his arms windmill, he balances on one leg, then he **freezes upright** with a flat face, followed by a hard cut back to normal speed. There are 5 refrain beats, and the refrain is the action itself.
**Length (measured 9 Dec, real `--prepare` on this folder):** `paced voice: 41.58 s, 117 words` + `"tail": 1.5` → **timeline total 43.08 s** (as in biggest-snowman: speech + tail, because `build_timeline` uses gap 0). The clip has 117 words (92 story + 25 refrain) in 18 beats.
**Fiction:** the story is fully made up and makes no factual claims, so it needs no fact check. There are no brands, real places or real people. "Knees soft, small steps, be the penguin" is Grandma's wisdom and is not presented as a safety claim.

## 1. Plot spine (one line per step)
1. **World + goal (0–3.5 s):** "Ice week. Everybody on my street falls. I refuse." In frame 0 the whole street is sitting on the ice and Toby stands stiff in the middle.
2. **Proof + plant:** the mailman falls, the neighbor falls, and Jay falls four times ("Once on ice."). Then "**Grandma never falls.**" plays over her calm crossing of the ice with a mug (the plant for the climax).
3. **Training:** "So I trained. **Knees locked.**" He trains on the kitchen floor, in socks, on butter. "Dad found the butter. Dad said whoa." Here the refrain escapes from the wrong mouth.
4. **Defeat:** "Bus stop. **Knees locked.**" The whole street is watching. The 5th WHOA freezes him upright… then he does a belly slide past everybody and stops at Grandma's boots.
5. **Grandma's wisdom (the Gandalf moment):** "She crossed the ice with full cocoa. Not one drop." → "**Knees soft.** Small steps. Be the penguin." She shows him and does not pull him up.
6. **Triumph:** Toby gets up himself, and his WHOA wobbles now end in a soft-knee penguin pose. "I waddled. Then the whole street did." The Dancer, last in the line, turns it into a dance, and the last holdouts join. In the final WHOA the whole line windmills at once and nobody falls.
7. **Payoff + loop:** a sunrise wide of the penguin line on the shiny street, with Grandma nodding at her door. "Ice week. My whole street waddles. I started it." Then a 1.5 s wordless tail with **WHO FALLS FIRST IN YOUR HOUSE?** and a loop whip to frame 0 in the last ~0.3 s.

**The flip:** the start is "Everybody falls. I refuse." and the end is "My whole street waddles. I started it." The thing that set him apart (not falling) becomes the thing he gives everybody.

## 2. Five hooks (Scriptwriter's suggested scores, the Director decides)
Scores: Stop / Clarity / Curiosity / Mute (overlay + picture) / Honesty.

| # | Hook (spoken from 0.0 s) | Overlay | Formula | Stop | Clar. | Cur. | Mute | Hon. | **Total** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **Ice week. Everybody on my street falls. I refuse.** | ZERO FALLS. SO FAR. | World + my difference + a ticking threat | 4 | 5 | 5 | 4 | 5 | **23** |
| 2 | Grandma crosses the ice with full cocoa. I can't even stand. | SHE KNOWS SOMETHING | Rival + open loop | 4 | 4 | 5 | 4 | 4 | **21** |
| 3 | I trained on butter so I'd never fall on ice. | KNEES LOCKED | Absurd training | 5 | 4 | 4 | 3 | 5 | **21** |
| 4 | Ice week. Everybody falls. Except me. | NOBODY'S STANDING | Reference shape ("except me") | 3 | 5 | 3 | 5 | 5 | **21** |
| 5 | My whole street fell this week. Twice. | ICE WEEK | Number shock | 3 | 4 | 3 | 5 | 3 | **18** |

**Pick: #1 (23/25), overlay ZERO FALLS. SO FAR.**
- **Stop and clarity:** the first spoken word "Ice" names the world at 0.0 s. The goal ("I refuse.") is said by 3.0 s, and the first WHOA comes at 3.49 s.
- **Mute test:** a whole street sitting on shiny ice, with Toby stiff and upright in the middle, reads with no sound.
- **The overlay adds a threat instead of repeating the line.** "SO FAR" promises a fall, which opens the loop "when does he go down?".
- **Honesty:** he does fall (the belly slide).
- **Why I did not pick report #18's "NOBODY'S STANDING":** it contradicts frame 0, where Toby is standing.
- **Mute is 4, not 5,** because the ice must read as ice (strong specular streaks), not as a wet road.
- **The other hooks:**
  - #2 gives away Grandma's secret too early.
  - #3 has a weak mute test, because the kitchen is not ice.
  - #4 uses the "except me" shape of the dying "In this town" formula (report #18: Fading).
  - #5 overpromises a "twice" that the clip never shows.
- **The YouTube title** ("I trained on butter for ice week") differs from every hook.

## 3. Script (one line per beat, measured times from `build/timeline.json`)
| # | Beat id | Text | Words | hl | Time (s) |
|---|---|---|---|---|---|
| 1 | `hook` | Ice week. Everybody on my street falls. I refuse. | 9 | falls · refuse | 0.00–3.49 |
| 2 | `refrain1` | Whoa, whoa, whoa, whoa, whoa. | 5 | Whoa | 3.49–4.62 |
| 3 | `street` | The mailman fell. The neighbor fell. Jay fell four times. Once on ice. | 13 | four · ice | 4.62–9.57 |
| 4 | `grandma` | Grandma never falls. | 3 | Grandma · never | 9.57–11.15 |
| 5 | `train` | So I trained. Knees locked. | 5 | Knees · locked | 11.15–13.19 |
| 6 | `refrain2` | Whoa, whoa, whoa, whoa, whoa. | 5 | Whoa | 13.19–14.34 |
| 7 | `kitchen` | Kitchen floor. Socks. Butter. | 4 | Socks · Butter | 14.34–16.91 |
| 8 | `dad` | Dad found the butter. Dad said whoa. | 7 | Dad · butter (whoa pops as refrain) | 16.91–19.46 |
| 9 | `busstop` | Bus stop. Knees locked. | 4 | Bus · locked | 19.46–21.37 |
| 10 | `refrain3` | Whoa, whoa, whoa, whoa, whoa. | 5 | Whoa | 21.37–22.51 |
| 11 | `slide` | Belly slide. Past everybody. To Grandma's boots. | 7 | Belly · boots | 22.51–25.96 |
| 12 | `cocoa` | She crossed the ice with full cocoa. Not one drop. | 10 | cocoa · drop | 25.96–29.11 |
| 13 | `said` | Knees soft. Small steps. Be the penguin. | 7 | soft · penguin | 29.11–31.98 |
| 14 | `refrain4` | Whoa, whoa, whoa, whoa, whoa. | 5 | Whoa | 31.98–33.10 |
| 15 | `waddle` | I waddled. Then the whole street did. | 7 | waddled · whole | 33.10–35.51 |
| 16 | `dancer` | The dancing guy made it a dance. | 7 | dance | 35.51–37.27 |
| 17 | `refrain5` | Whoa, whoa, whoa, whoa, whoa. | 5 | Whoa | 37.27–38.38 |
| 18 | `loop` | Ice week. My whole street waddles. I started it. | 9 | waddles · started | 38.38–41.58 (+1.5 s tail → 43.08) |

**Iterations (all measured with Kokoro):**

| Version | Words | Total with tail | What changed |
|---|---|---|---|
| v1 | 141 | 50.3 s | – |
| v2 | 124 | 44.6 s | "Once on ice." merged into the street beat. Cut "Nobody knows why." and "Monday, the bus stop… Whole street watching." |
| v3 | 121 | 44.3 s | Cut "She said," (Grandma speaks on screen). Merged the boots line into the slide beat. |
| v4 + v5 | 119 | 43.9 s | Cut "Then Jay." and "Right". Loop line "Everybody on my street waddles." → "My whole street waddles." |
| v6 (final) | 117 | **43.08 s** | Waddle line → "Then the whole street did." |

**Refrain beat times:** 3.49 / 13.19 / 21.37 / 31.98 / 37.27 s. The gaps are 9.7 / 8.2 / 10.6 / 5.3 s. The last gap is short on purpose: after the wisdom, the climax speeds up, as in biggest-snowman.

## 4. Recipe notes
- **Refrain arc (WHOA = the slow-mo windmill frozen upright, every time):**
  1. Proud. He stays up while the street is down.
  2. Kitchen training. Dad appears in the doorway.
  3. Bus stop. He freezes upright… and on the cut his stiff legs shoot out (defeat).
  4. Soft knees. The wobble shrinks to a sway and ends in a perfect penguin pose, and Grandma nods.
  5. The whole line windmills at once, everybody freezes upright, and nobody falls.
- **Echo phrase:** "**Knees locked.**" comes twice (training, bus stop) with the same knee close-up. Then "**Knees soft.**" from Grandma, as a match cut from her bent knees to his locked ones.
- **Second echo:** "Ice week. Everybody on my street falls." → "Ice week. My whole street waddles."
- **Third echo:** "Grandma never falls." (9.6 s, plus her calm crossing in frame 0) → "She crossed the ice with full cocoa. Not one drop."
- **Rule of three, twice, each with a twisted third and a dry afterline:**
  1. The mailman / the neighbor / **Jay four times** → "Once on ice." The other three falls are on grass, a rug and a dry sidewalk.
  2. Kitchen floor / Socks / **Butter** → "Dad found the butter. Dad said whoa."
- **Grandma (stilbibel 9 Dec):** she is planted twice before her moment (frame 0 background and beat 4).
  - Her line is 7 words, calm, with a ~0.4 s hold on her knowing smile before it (the `said` see note).
  - She does not pull him up. She shows him: soft knees, two small steps, one tiny waddle, a sip of cocoa. He gets up and does it himself.
  - She never falls, and nobody laughs at her age. The street is in awe of her.
- **Dancer (stilbibel 9 Dec):** he is in only one beat (`dancer`) plus the final line and payoff.
  - His role: last in line, he turns the waddle into a dance, which pulls in the last two holdouts.
  - He is not in the hook and does not dance in the background elsewhere.
- **Engine note, the word "whoa" in a story line:** `tts_paced.py` speaks "Dad said whoa." as normal Puck, because the sentence is not all refrain. But `studio3d.py` draws every caption word that equals the refrain as the big "WHOA!" pop with a swish. This is wanted: the refrain escapes from Dad's mouth. "whoa" appears in no other story line.
- **Spoken-text check (validated by script, and Kokoro's word count matched every sentence):**
  - Words only, with no digits, symbols or hyphens.
  - The only apostrophe is in "Grandma's".
  - There are no questions or ellipses, and no "In this town", "while they're out partying", "except me" or "Follow for more".
- **Safety / advertiser-friendly:**
  - All falls are soft cartoon sits or slides on the bottom, back or belly. No head touches anything.
  - There are no cars on the road, and no bus is shown (only a plain sign with no text).
  - The butter is a plain block with no brand.
  - Dad does not fall, and Grandma never falls.
  - The bus-stop crowd looks worried, not mocking.

## 5. Cast and sets (for the Animator)
- **Toby:** `Toby()`, deadpan all the way through. Poses he needs:
  - stiff locked knees with arms out
  - the slow-mo windmill (the refrain), on one leg
  - lying on his belly gliding with arms forward
  - the penguin pose (knees soft, toes out, elbows tucked)
  - the waddle
  - a tiny smirk only in the loop insert
- **Grandma:** the wishbone-grandma look (`Blox("gma", … purple cardigan, grey bun, roundglasses, pearls)`, see biggest-snowman's README), plus a knitted scarf, fuzzy snow boots and a cocoa mug (steaming, filled to the brim).
  - Faces: `smug` (calm) and a knowing smile.
  - Moves: small penguin steps, a slight knee bend, one tiny waddle, a nod.
- **Jay:** `Jay()`. Four quick sit-downs, then second-ish in the penguin line.
- **Dad:** the blue-shirt look (static-zap/first-flake), with an empty butter dish. A slow-mo windmill that ends frozen upright.
- **Mailman:** a generic Blox in a plain blue uniform with a mailbag and letters (no logo, no text).
- **Neighbor:** a generic townie with a snow shovel.
- **Townies:** `Townie(i)` ×6–8 with backpacks at the bus stop, plus two porch holdouts.
- **Dancer:** `Dancer()`, but only in `dancer`, `refrain5` and `loop`.
- **Sets (2, reused):**
  1. **Icy street with houses + bus stop.** This is the Snow Shovel / Biggest Snowman neighbourhood, with Grandma's front door and Jay's front window (rug visible). New: a **glossy ice material** on the road and sidewalk, a plain bus-stop sign (no text) with a bench, and frost.
  2. **Toby's kitchen** (first-flake/christmas-lights kitchen) with a shiny floor and a yellow butter stripe.
- **Light:**
  - Dawn blue with gold rims for the hook and the bus stop.
  - Warm kitchen light.
  - **Sunrise orange/pink** for the payoff, so the ice gleams.
  - Keep large blank white areas out of frame.

## 6. Shot list (short; the full notes are in `see`)
| Beat | Set | Shots | Dancer |
|---|---|---|---|
| hook | street | **frame 0: Toby stiff and upright, the street down around him (mailman + floating letters, neighbor + shovel, Jay), Grandma crossing in the back** → pan across the fallen → knees CU, tilt to his face | – |
| refrain1 | street | 5 × slow-mo windmill → freeze upright, a different angle each time | – |
| street | street / Jay's window | mailman sits → neighbor slides on his back → Jay ×4 micro-cuts (ice/grass/rug/dry sidewalk) → Jay confused on the dry sidewalk | – |
| grandma | street | Grandma crosses the ice with full cocoa, small steps, the neighbor slides behind her | – |
| train | kitchen | socks on, knees locked (CU) | – |
| refrain2 | kitchen | 5 × slow-mo slides/freezes, Dad in the doorway on the 5th | – |
| kitchen | kitchen | floor → socks CU → butter knife spreads a stripe | – |
| dad | kitchen | Dad sees the butter → his own slow-mo windmill, frozen upright, mouth "O" (WHOA! pop), Toby nods | – |
| busstop | street | the whole street waiting at the plain sign → Toby walks out stiff → knees CU | – |
| refrain3 | street | 5 × windmill/freeze in front of the crowd, the 5th holds… then his legs shoot out | – |
| slide | street | belly glide → tracking past the line → stop at the snow boots, tilt up | – |
| cocoa | street | Grandma's last calm steps across the ice → ECU of the brim-full mug | – |
| said | street | hold on her smile → soft knees (match cut) → two small steps → one tiny waddle | – |
| refrain4 | street | Toby up by himself, 5 shrinking wobbles → penguin pose, Grandma nods | – |
| waddle | street | Toby waddles → the line forms behind him | – |
| dancer | street | the Dancer, last in line, dances the waddle → porch holdouts join | **his role** |
| refrain5 | street | the whole line windmills at once, slow-mo → everybody freezes upright | in line |
| loop | street | **payoff: sunrise wide of the penguin line + Grandma nodding at her door**, Toby smirk insert, hold through the 1.5 s tail with WHO FALLS FIRST IN YOUR HOUSE? → loop whip to frame 0 in the last 0.3 s | in line |
