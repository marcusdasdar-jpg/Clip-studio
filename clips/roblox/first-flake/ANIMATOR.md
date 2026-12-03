# First Flake – Animator notes (Agent 2) · v1.1 (3 Dec 2026, after the Director's 7.5/10 stills review)

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + the fixed cast from `engine3d/cast.py`).
Timeline (`--prepare`, Kokoro `am_puck`, paced): **43.96 s** = 42.46 s of speech (**116 words**) + the **1.5 s word-less tail** (kept at 1.5 because the total is ≤ 45 s).
v1.1 script change (Director): "Everybody ran out." was cut from the `night` beat (v1 was 45.35 s). The run-out is now picture only, inside the night wide. NB: the cut leaves 116 words (119 − 3), not 117; README is corrected to 116 (91 story + 25 refrain).
**63 shots**, average 0.70 s, longest 1.94 s (frame 0). No shot is longer than 2.5 s. Each refrain has 5 cuts, one per BLEH.
Scene: 492 objects (369 meshes, 12 lights). A draft still takes about 7 s.

## v1.1 fixes (Director review items)
1. **Length:** line cut → 43.96 s. `night` is now one 1.38 s shot: the hard-cut wide, the door flies open after "snow.", and the sister and Toby run out (Dad and Mom follow in the `net` line-up).
2. **Refrain 5 money shot** (36.39–36.97): a slow ECU framed so the tongue sits above the caption band. Tongue extended 1.35, and the six-pointed flake drifts in from the side and settles ON the tongue tip (ease-out). A tiny sparkle, and his eyes and face stay clear. The other four BLEHs land small flakes on the tongue (smaller flake + sparkle, lower drop).
3. **"I stepped left":** the hero flake now descends with `u^1.7`, so it is still in the air above/left of Toby while he steps. The high wide is lowered and tighter, and the family fills the frame.
4. **Empty-snow wides:** the night hard cut (26.13) is lower and closer, with house + porch + Dancer (now at (6.0, 6.2), fully in frame) filling the frame. The "cereal." groan wide is lower and wider (lens 19), with all four in. The refrain-5 wides are lower too.
5. **Payoff spoon:** the hand stops below his chin to his right, and the spoon points up to the mouth. His deadpan face (and the crown) stays clear.
6. **Popcorn 40 % smaller,** so tongue and catch both read.
7. **Refrain 4 #5 (the net):** reframed from below. The sister's face sits above the caption band, with the net and its flake at the top.
8. **Frame 0:** the sister moved back and right, (4.2, 5.8), so her laughing face and yellow umbrella read right of Toby's head above his shoulder. Toby's tongue is longer (1.3) in the hook shots.

## Listen-check substitute (Kokoro is installed now)
- The word-count check in `tts_paced.py` passed for all 20 beats (v1.1, 116 words), including **"And I pick... cereal."** The ellipsis tokens (`.`, `.`, `.`) are skipped, "pick..." counts as one word, and the pause before "cereal." is ~0.9 s. The fallback "And I pick. Cereal." is not needed.
- **"Bleh"**: Kokoro's phonemes are `blˈɛh` (correct). The hit is synthesised once and pitched +9 semitones; each BLEH lasts ~0.21 s, and five take 1.07 s in one breath. The level is fine (refrain 1 RMS 0.11, peak 0.51).
- Refrain times v1.1 (first BLEH): **5.63 / 14.45 / 20.32 / 30.30 / 36.79 s** (gaps 8.8 / 5.9 / 10.0 / 6.5 s).

## Engine changes (additive only)
- `engine3d/faces.py` + `EXPRESSIONS` in `blox.py`: new face **`tongue`** (flat lids, flat brows, open mouth, pink tongue over the lip) and the new PNG `engine3d/faces/tongue.png`. The 21 old PNGs were restored from git, byte-identical (this container's PIL writes different bytes, and pixel-identical was checked).
- `engine3d/blox.py` (appended at the end): `RainFX` (two layers of rain streaks, light/heavy), `SnowFX` (two layers of small flat 6-point flakes; optional `flake=` size range), `snowflake_hero()` (big six-pointed crystal), `paper_flake()` (lacy cut-paper hexagon with fold creases), `umbrella()`, `butterfly_net()` (returns pivot + hoop for drooping), `cereal_bowl()`, `cereal_box()` (plain white box with a drawn bowl, no brand, no text).
- `engine3d/cast.py`: `Sister()`, a small (0.8) generic Blox with tan skin and brown pigtails. Yellow raincoat by day, pink pyjamas at night (`pajamas=True`).
- `studio3d.py`, `tts_paced.py`, `render3d.py` and `qa3d.py` are untouched. Toby's look is unchanged (`Toby()`).

## The first 2 seconds (designed first)
- **Frame 0 (mute test):** a medium close-up of Toby on the wet front lawn in pouring rain, tongue out, flat deadpan eyes, head tipped up at a grey sky, water dripping off his nose, rain rings in a puddle. Over his shoulder on the right is the **sister under a bright yellow umbrella, laughing**, with the house behind. The overlay FIRST FLAKE WINS sits on the grey wall/sky above his beanie, and his face is clear of overlay and captions. Slow push-in.
- 1.94 s ("picks"): CU of the **FIRST FLAKE card** on the porch wall: paper crown on top, four doodle heads (Dad / Mom / sister / Toby), two tallies each for the first three (six), and only an empty line under Toby.
- 2.96 s ("I've lost six"): side ECU of Toby in the rain. A raindrop lands on his tongue (splash), and he does not react.

## Moodboard
1. **Chosen – "Grey December suburb → blue-white snowy night → warm snowy breakfast".** Days 1–23: a cool grey-blue wet lawn, puddles with rain rings, rain streaks, and cream house walls so faces stay readable (a strong camera key light). Night: the same lawn under a snow layer with snow on the roof, bushes and pines, a warm porch lamp, a street lamp, and a blue sky with stars of snow (never black). Payoff: a warm kitchen with a bright white snowy yard behind the big window.
2. Rejected: a darker, moodier rain look. Faces got murky on a phone, so the key light was raised for the rain moods.
3. Toby keeps his own look the whole clip (mustard beanie, green hoodie). The script's `see` mentions a "red cap", but CLAUDE.md and the brief say never to change `Toby()`. No pyjamas for Toby; Dad, Mom and the sister change into pyjamas at night.

## Systems (all in `scenes3d.py`)
- **Tongues:** every family member and the Dancer has a 3D tongue (pivot on the head) that snaps out with the `tongue` face. Each BLEH is one visible snap (`snap()`: 0.25 → 1.0 in ~0.07 s).
- **Catches:** `drop()` makes the prop fall onto the tongue tip, with a sideways wobble for the popcorn and the hero flake, then a "tink" sparkle (4-point star) and splash bits for rain.
- **Weather:** rain and snow volumes follow the camera (or sit in the backyard behind the kitchen window). Rain amount ramps 0 → 1 on "Still raining." in the `count` beat. The snow pauses for "Nets don't count." and the start of the big flake, then **heavy snow** in refrain 5.
- **DAY counter:** white Lilita text on a dark plate, parented to the camera at top left (DAY 1, 2, 5, 9, 14, 19, 22). **DAY 23** is big and centred. It never appears in the hook.
- **Hero flake:** one big six-pointed crystal on a fixed path from high under the porch light down to Toby's tongue at the first BLEH of refrain 5. It wobbles side to side exactly 5 times with decay; the camera-facing roll follows the wobble. The family leans right while Toby takes one step left (screen left) on "stepped".

## Each refrain looks different
1. **Kitchen training** (5.25–6.84): low angle under a popcorn piece **wobbling** down, with Toby leaning to read it (the plant, 0.56 s) / popcorn / Mom's single rainbow sprinkle / two popcorn, he takes the left one / a toast corner.
2. **Raindrops + DAY counter** (14.43–15.68): DAY 5 lawn / DAY 9 bus stop (umbrella person) / DAY 14 backyard (yellow rain boots, Dancer behind) / DAY 19 sitting on the porch edge / DAY 22 soaked and dripping.
3. **White "flakes" on the lawn** (20.31–21.56): flat, slow, slightly too big (honest clue). The 5th is clearly a cut-paper flake on his tongue, and the sister's pink window is upstairs behind.
4. **Night misses** (31.62–32.87): two-shots and CUs with the snap each time, where the flake lands on Dad's nose/glasses / Mom's beanie / **the Dancer's sunglasses** (he keeps dancing) / Toby's own forehead / **into the sister's net** (she hops, `laugh`).
5. **The win** (37.96–39.37): ECU as the big flake shrinks onto his tongue with a big sparkle → wide shot in heavy snow with the family shocked (no tongues) → three more catches.

## Shot list (real times)
| Beat | Time (s) | Shots |
|---|---|---|
| hook | 0.00–4.58 | frame 0 (Toby in rain + sister/umbrella) · CU FIRST FLAKE card + crown · side ECU, drop on the tongue |
| train | 4.58–5.25 | kitchen: Toby in a wide ready stance, tongue snaps on "trained"; Dad with the popcorn bowl; Dancer outside the rainy window |
| refrain1 | 5.25–6.84 | see above (popcorn 40 % smaller since v1.1) |
| caught | 6.84–10.14 | popcorn close to the tongue, Dad tossing · Mom's shaker, sprinkles falling · Dad lifts toast → crust only, Toby chewing beside him |
| done | 10.14–11.32 | CU Dad `shocked` with the crust, Dancer outside the window |
| rain | 11.32–14.43 | DAY 1 lawn · DAY 2 (puddle bigger) · kitchen calendar, every December day crossed out |
| refrain2 | 14.43–15.68 | see above |
| caughtall | 15.68–18.09 | DAY 22: Toby with a towel in the kitchen, the sister walks past the window dry under her umbrella · wide: the lawn puddle, rain, Toby at his upstairs window |
| day | 18.09–20.31 | **DAY 23** (big): Toby sleepy at his window · white flakes drift past, `shocked`, he runs off |
| refrain3 | 20.31–21.56 | see above |
| paper | 21.56–23.73 | ECU paper flake on the tongue · tilt up from Toby to the sister at her window (scissors, paper stack, tossing, `laugh`) |
| count | 23.73–26.15 | CU Mom on the porch pointing, shaking her head (`smug`) · Mom arms crossed + Dad laughing · soggy paper on the lawn, rain comes back |
| night | 26.13–27.51 | **hard cut** to the blue-white snowy night: low wide of house + warm porch, the Dancer dancing with his tongue out; after "snow." the door flies open, and the sister and Toby run out in pyjamas |
| net | 27.51–30.27 | CU Dad · CU Mom (beanie) · CU sister with the net raised (`smug`) · wide line-up, Toby in the middle |
| refrain4 | 30.27–31.51 | see above |
| nets | 31.51–32.86 | CU Toby deadpan, slow head turn (`sideeye`) · Mom nods, the sister `sad`, net droops; snow stops |
| flake | 32.86–36.39 | low angle: ONE big flake against the blue sky, tongues below · CU the flake wobbling · **0.42 s popcorn flashback** (kitchen) · family leans right · lower high-angle wide: the flake still in the air, Toby steps left |
| refrain5 | 36.39–38.00 | **money shot** ECU: the flake settles on the tongue tip (0.58 s) · wide: heavy snow, family shocked, no tongues · ECU catch · wide catch · low ECU catch |
| pick | 38.00–40.10 | CU Toby, snow on his beanie, flat face (pause) · whip to the low wide family: shoulders down, heads down, `sad`/`worried`, the net drops into the snow |
| loop | 40.10–43.96 | **PAYOFF** wide: warm kitchen, heavy snow outside, all four in pyjamas, plain cereal + plain white box, the sister's yellow umbrella over her bowl, Toby at the head of the table wearing the **FIRST FLAKE crown**, spoon from below, Dancer in the snowy yard · CU the sister glum under the umbrella · **tail** (42.81): push on Toby with the crown, chewing deadpan, Mom glum, snow falling · **only the last 0.3 s (43.66):** whip into frame 0 |

## QA
- v1.1: `qa3d --step 0.25` and `--step 0.0833` are both OK again after the fixes.
- `engine3d/qa3d.py --step 0.25`: **OK – no clipping, wall or missing-limb problems found.**
- `--step 0.0833` (every frame): **OK.** The first run found 17 spans (Toby/Dad arms at the toast, the bus-stop umbrella man, Toby's and the sister's arms in the upstairs window walls, Dad on the porch, the run-out through the door, the Dancer vs the sister, and the breakfast arms). All were fixed with spacing, a new run-out order (sister first), figures set back from the windows, and inward arm angles.
- `render3d.py --dry` (v1.1): **dry: all 8 part starts OK on a fresh scene · dry run OK: frame() ran on all 528 frames.** No state carries over from earlier frames: everything is reset in `reset()` and derived from `t`.

## Known weak spots
- The 3D tongue reads as "lips + tongue" at a distance. The decal tongue carries it in wide shots.
- Refrain cuts are 2–3 frames each (0.21 s), so the catches read as energy more than detail.
- 8.6 s "Sprinkles.": the sprinkles are mid-air between the shaker and the tongue, and Mom's face is cut by the frame edge.
- 15.7 s: the sister walking past is partly hidden behind the kitchen table (her umbrella and head read).
- The night run-out is short (1.38 s beat): only the sister and Toby are out of the door before the cut to Dad's CU.
- Frame 0: the sister's face reads but is small (she is ~10 studs behind Toby).
- The "cereal." groan wide and the night wides still have ~25–30 % snow at the bottom (no longer mostly white).
- The Dancer is in every set (day lawn, kitchen/backyard, night lawn, payoff yard), but not in the tight CUs, the bedroom windows or the porch shots.
