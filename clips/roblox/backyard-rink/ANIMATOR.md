# Backyard Rink – Animator notes (Agent 2) · v1 (12 Dec 2026)

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + the fixed cast from `engine3d/cast.py`). Script text unchanged.
Timeline (`--prepare`, paced Puck + anime refrain `グライド`): **41.57 s** = 40.07 s speech (126 words) + the **1.5 s word-less tail**.
Every GLIDE has its own word time. The five GLIDEs in each refrain are 0.19 s apart. First GLIDE of each refrain: **2.98 / 11.07 / 20.56 / 31.08 / 36.39**.
**41 shots** (40 cuts). Scene: 770 objects (605 meshes, 15 lights). A draft still takes about 6–7 s.
**Engine changes: none.** `blox.py`, `cast.py`, `studio3d.py`, `render3d.py`, `qa3d.py` and `tts_paced.py` are untouched. Everything lives in `scenes3d.py`.

## Look, places, camera
- **A = the town rink + its street.**
  - Hockey-style boards: cream panels, blue top rail, red kick plate.
  - A shallow grey-blue PUDDLE (top z 0.7) inside, instead of ice.
  - The gate in the near boards, with a big hand-painted **CLOSED** sign on two posts above it. The sign is painted on both faces. Its back face can say OPEN (the year-one flip).
  - Six outgrown pairs hang on the inside of the boards: blue, purple, orange, green, red, tiny yellow. With the white pair on his feet, that is **seven pairs**.
  - Grandma's bench is just outside, right of the gate.
  - Behind: the street, with Christmas-light houses, GREEN lawns and bare trees.
- **B = Toby's house: the backyard + the kitchen behind the back wall.**
  - Warm-yellow house with a porch.
  - The porch post carries a big readable thermometer.
  - The **coiled green garden hose on its red reel** is on the wall next to the back door. It is planted from "So I trained".
  - Six skate hooks hang right of the kitchen window.
  - Stone birdbath with a dinner-plate of ice. Wooden fence. Wet concrete side path.
  - Kitchen: tiles, a plain silver toaster, a kitchen chair, and the window Grandma watches from.
  - From the night on, a low board frame sits on the lawn. It turns into a glossy ice sheet, then gets string lights and a hand-painted **OPEN** sign on the right fence.
- **Moods:**
  - warm grey-green December daylight (puddle world)
  - one flashback mood per winter: rain / autumn leaves / bright sun
  - warm kitchen
  - dusk with the porch light (Grandma)
  - deep-blue night with stars and a moon (never black)
  - a time-lapse to dawn on "All night."
  - golden sunrise ice with string lights
  - AgX Punchy, no washed-out white.
- **Player camera:** 20–26 mm (one 18 mm interior, one 30 mm MCU), mostly 1–3 studs above head height, with slow travel in every shot.
- **Frame 0:**
  - Toby BIG on the right, ankle-deep in the puddle in new white skates, ready pose, flat face.
  - The CLOSED sign sits centre-left, just under the overlay. The six smaller pairs hang on the boards to the left.
  - Grandma on her bench beyond the boards, reading her thermometer (the plant).
  - A slow truck along the row. The overlay SEVEN WINTERS. STILL CLOSED. (3 lines) sits on the sky above the sign and reads from frame 0.
- **GLIDE = one push per word.**
  - Refrain 1 is a **flip-book match cut**: five cuts in the same framing under one continuous camera drift, so it reads as one shot in which Toby shrinks. Each cut is a past winter: white, then blue + rain, green + leaves, red + a frog on the boards, tiny yellow + sun. In every cut the push ends in a SPLASH and goes nowhere.
  - Refrains 2–5 use 3 angles each, with one push / scoot / slide per GLIDE.
- **Falls:** one soft cartoon sit in ankle-deep water (refrain 3), with a splash and no impact. No head touches anything. There is no thin ice anywhere.
- **Grandma (Gandalf):**
  - She is planted in frame 0 (bench + thermometer) and again in the kitchen window ("So I trained").
  - At dusk she taps the post thermometer, and the red line drops. She points at the hose.
  - **Her line plays on HER FACE:** an MCU with a warm porch key and the knowing `smug` smile, held 0.45 s before "Stop". On "Make it." she points out to the lawn while the camera eases back to a two-shot with Toby, and she turns for the door.
  - She never touches the hose. All night she only watches from the lit kitchen window with her mug. In the payoff she nods on the porch.
- **Dancer:** not used (no role, per the README).

## Shot statistics
| Measure | Value |
|---|---|
| Places | **2**: A town rink + street · B backyard + kitchen |
| Cuts that stay in the same place | **36 of 40 = 90 %** (A→B at 10.01, B→A at 17.04, A→B at 23.63, B→A for the 0.3 s loop whip) |
| Median shot length outside the refrains | **1.45 s** (23 shots without the whip; mean 1.55; range 0.82–2.64) |
| Shots with 2+ people | **29 of 41 = 71 %**. Grandma in the background or window counts. The 12 with one person: the sign → face crane, the 3 refrain-2 cuts, the birdbath trophy, refrain 3 GLIDE 5 (the sit), "Coldest night", refrain 4 GLIDE 3–4 and 5, "Birdbath training.", "Perfect spin.", the smirk insert |
| Close-ups | **5 of 41 = 12 %**, all punchlines or Grandma: the CLOSED sign → Toby's face, "He caught my skate", the "Again." push-in ending in an MCU, **Grandma's face MCU**, Toby's smirk insert |
| Refrain shots | 17 (5 flip-book cuts + 4 × 3 angles) |

## Shot list (real times)
| # | Time (s) | Place | Beat | Shot |
|---|---|---|---|---|
| 1 | 0.00–1.60 | A | hook | **FRAME 0** as above, slow truck along the skate row |
| 2 | 1.60–2.96 | A | hook | "The rink never opens.": close on the CLOSED sign (a drip falls) → crane down to an MCU of Toby's flat face under it |
| 3–7 | 2.96–4.08 | A | refrain1 | Flip-book (one cut per GLIDE): white/now → blue/rain → green/leaves → red/frog → tiny yellow/sun. Push, SPLASH, nowhere. CLOSED sign in every cut |
| 8 | 4.08–5.55 | A | rink | "Year one, it melted.": bright sun, the thin rink ice fades to water; little Toby (yellow skates) in the open gate; the sign flips **OPEN → CLOSED** on "melted." |
| 9 | 5.55–6.85 | A | rink | "Year two, it broke.": a generic blue ice machine (no text) stuck mid-rink, hood swings up, a puff of steam on "broke."; a mechanic scratches his head; Toby (red skates) in the gate |
| 10 | 6.85–8.70 | A | fishing | "Year three, a man went fishing in it.": the fisherman (bucket hat, vest) on a folding chair in the puddle, line and bobber; Toby (green skate + one sock) at the gate |
| 11 | 8.70–10.01 | A | fishing | "He caught my skate.": the rod comes up, one small green skate dangling and dripping, swings over the boards; Toby takes it, flat face |
| 12 | 10.01–11.04 | B | train | "So I trained.": Toby on the porch edge laces his white skates, hard pull, `determined` nod; thermometer, hose reel, Grandma in the window |
| 13 | 11.04–11.42 | B | refrain2 | GLIDE 1–2: on ONE blade on the frozen birdbath, one small turn per GLIDE, the bird on the rim |
| 14 | 11.42–11.80 | B | refrain2 | GLIDE 3–4: kitchen, in sneakers on the frozen peas bag, one scoot per GLIDE |
| 15 | 11.80–12.17 | B | refrain2 | GLIDE 5: waffles taped under his sneakers, slides a foot down the wet side path, freezes proud |
| 16 | 12.17–13.11 | B | training | "The birdbath.": the bird on the birdbath ice does its own little spin; Toby beside it, flat face |
| 17 | 13.11–15.45 | B | training | "Frozen peas. Frozen waffles.": kitchen, the plain peas bag with two dents; Toby on a chair lifts both feet: a waffle taped under each sneaker; Mom behind |
| 18 | 15.45–17.04 | B | mom | "Mom toasted my skates.": the waffles pop out of the toaster on "toasted", Mom takes one and bites; Toby in the back doorway in socks with the empty sneakers |
| 19 | 17.04–18.49 | A | warm | "Warmest December ever.": the street, Christmas lights + green lawns, townies in T-shirts and shorts with presents, a front-yard thermometer with the red line HIGH |
| 20 | 18.49–20.51 | A | warm | "The rink was a puddle. Again.": wide of the puddle and CLOSED sign, Toby walks up to the gate; push in to an MCU, a drip lands on his beanie on "Again." |
| 21 | 20.51–20.92 | A | refrain3 | GLIDE 1–2: in the puddle anyway: push, splash; drops on his beanie |
| 22 | 20.92–21.30 | A | refrain3 | GLIDE 3–4: wider: townies on the sidewalk stop to watch, the fisherman is back on his chair |
| 23 | 21.30–21.66 | A | refrain3 | GLIDE 5: biggest push, the foot slides forward in slow motion, a soft sit in the ankle-deep water (splash, no impact) |
| 24 | 21.66–23.63 | A | jay | "Jay floated by on a pool float.": Toby sits in the puddle (water to his waist, flat face); Jay in sunglasses and shorts drifts behind him lying on a pink pool float, juice box, small friendly wave |
| 25 | 23.63–24.85 | B | grandma | THE TURN (1), dusk: Toby on the porch edge in wet (darker) jeans, white skates beside him; Grandma steps out, taps the thermometer, the red line drops; she points at the hose reel |
| 26 | 24.85–27.49 | B | grandma | **THE TURN (2) ON HER FACE**: MCU, warm light, knowing smile, held 0.45 s, "Stop waiting for ice."; "Make it." = she points to the dark lawn, the camera eases back to a two-shot, she turns for the door |
| 27 | 27.49–28.92 | B | hose | "Coldest night of the year.": deep-blue night, the thermometer big in the foreground (red line at the bottom, frost bits); Toby (red scarf) steps off the porch with the hose nozzle, breath clouds |
| 28 | 28.92–31.02 | B | hose | "I flooded the yard. All night.": Toby alone inside the board frame spraying a fan of water, the water sheet spreading, the porch light, Grandma's lit window with her mug; on "All night." a time-lapse: the moon sweeps, night → dawn, the water turns to shining ice, frost on his beanie |
| 29 | 31.02–31.44 | B | refrain4 | GLIDE 1–2: sunrise, glossy ice; one push and he really GLIDES toward the low camera; Grandma in the window |
| 30 | 31.44–31.82 | B | refrain4 | GLIDE 3–4: side tracking, a one-leg glide, then a crossover push |
| 31 | 31.82–32.18 | B | refrain4 | GLIDE 5: high angle, a big smooth curve with a white line scratched behind |
| 32 | 32.18–33.30 | B | spin | "Birdbath training.": match cut to the refrain-2 birdbath framing (grey day), the tiny one-foot circles, the bird on the rim |
| 33 | 33.30–34.47 | B | spin | "Perfect spin.": tight fast spin, arms in, ice spray sparkles; stops dead still, one arm up; the bird lands on the board frame |
| 34 | 34.47–36.39 | B | street | "My old skates fit the whole street.": Toby on the porch takes the six pairs off the hooks and hands them down a staggered two-row queue (yellow→kid, red→Jay with sunglasses, green→fisherman, blue→Mom, orange/purple→kids); Grandma with her mug, string lights and the OPEN sign appear |
| 35 | 36.39–36.75 | B | refrain5 | GLIDE 1–2: three kids in yellow/orange/purple skates glide in a line toward the camera |
| 36 | 36.75–37.13 | B | refrain5 | GLIDE 3–4: Jay (red skates) pushes his pink float like a skating helper; Mom and the fisherman (rod up) glide behind |
| 37 | 37.13–37.49 | B | refrain5 | GLIDE 5: from above, the whole street gliding in a circle, Toby slow-spinning in the middle |
| 38 | 37.49–39.20 | B | loop | **PAYOFF**: high sunrise wide over the shiny backyard rink under string lights. The circle glides in all six old skate colours; Toby in the centre with arms crossed, the bird on his beanie. The hose is coiled on its reel, the OPEN sign is on the fence, and Grandma nods on the porch with her mug next to the thermometer |
| 39 | 39.20–40.02 | B | loop | "And one rink.": insert of Toby's face, the bird on his beanie, the tiniest smirk (`smug`) |
| 40 | 40.02–41.27 | B | loop | The payoff wide **held through the word-less tail** with CAN YOU SKATE? YES OR NO (engine `comment_hook`); the circle keeps gliding |
| 41 | 41.27–41.57 | A | loop | Loop whip into frame 0 (last 0.3 s only) |

## QA (final code)
- `qa3d.py --step 0.25`: **[qa3d] OK – no clipping, wall or missing-limb problems found.**
- `qa3d.py --step 0.08333` (every frame): **[qa3d] OK – no clipping, wall or missing-limb problems found.**
- `render3d.py --dry`: **[render3d] dry: all 8 part starts OK on a fresh scene · [render3d] dry run OK: frame() ran on all 499 frames**
- Fixed along the way (27 → 0 spans):
  - The sidewalk crowd is spaced 4 apart.
  - Toby sits further from Grandma on the step.
  - The porch queue is in two staggered rows. The back row faces the yard, away from the wall.
  - Mom and the fisherman are 7.4 apart in refrain 5.
  - The kid line is spaced 3.2 apart.
- No state carries over between frames:
  - `reset()` restores scales, skates, socks, props, materials (wet jeans, ice alpha), signs and the gate.
  - Every pose and position is derived from `t`.
- **Stills:** `out/stills/` (61 stills, all from the final code). They include:
  - 0.0 / 0.5 / 1.0 / 1.5 / 2.0 / 2.5
  - at least one still in every shot
  - Grandma's line at 24.2 / 24.6 / 25.1 / 25.6 / 26.4 / 27.0 / 27.4
  - the tail at 40.4 / 41.0 / 41.4

## Deviations from the `see` notes (script text untouched)
- **Frame 0:**
  - The second pair "round his neck" is gone (it read as a blue box on his chest). The row on the boards holds **six** pairs instead, so 6 + the worn white pair = seven.
  - The pan along the row is a slow truck inside the same frame-0 shot.
- **Refrains 2–5:** 3 angles each instead of 5 cuts (the GLIDEs are 0.19 s apart). Each GLIDE still has one push, turn, scoot or slide.
- **Refrain 1** keeps 5 cuts, as a same-framing flip-book so the 0.19 s cuts read.
- **"Year two":** the machine sits on solid ice (not water); the hood swings up.
- **"Year three":** Toby wears one green skate and one sock (the other skate is the one the fisherman catches).
- **Training:**
  - "Frozen peas. Frozen waffles." is one kitchen shot. Toby on a chair lifts his waffle soles, with the peas bag in front.
  - The waffle slide is on a wet side path, not the driveway.
  - The toaster beat skips the peeling: the waffles are already in the toaster.
- **"Warmest December":** the thermometer with the high red line stands in a front yard on the street (not a porch). The rink shot and "Again." are merged into one push-in.
- **Toby's look:** he keeps his cast mustard beanie (not a "red cap"). The night outfit adds a red scarf (no coat).
- **Ripple rings** were left out: in the glossy puddle they rendered as glass "buckets". Splash crowns carry the pushes.
- **"All night."** is one time-lapse shot (moon, night→dawn, water→ice, frost) instead of 3 quick cuts.
- **Street beat:** neighbours do not peek over the gate. The recipients queue on the porch, and one neighbour leans on the side fence in the payoff.
- **Payoff:** the camera sits in the far corner, high. The OPEN sign is on the right fence, angled toward the yard. Grandma's thermometer is the porch-post one next to her (her hands hold only the mug).

## Known weak spots
- **Frame 0:** Toby's raised arm nearest the camera is large, and his right side touches the frame edge.
- **Puddle reflections:**
  - Toby's legs and hoodie mirror in the water as a long column (refrain 1, refrain 3). It reads as a reflection but is busy.
  - The rain streaks in winter 2 are thin.
- **Shot 11:** the fisherman's hand is big at the left edge.
- **Shot 12:** the porch is busy (posts, thermometer).
- **Shot 9:** Toby is small in the gate.
- **Shot 19:** the townies are small; the shot is mostly street.
- **Shot 25:** Toby's head is big in the right foreground (back of his head).
- **Shots 30 and 33:** Toby turns away from the lens part of the time (side tracking / mid-spin). Shot 33 ends on his face.
- **Shot 34:** the queue on the porch is busy; the pairs read as small coloured blocks.
- **Shot 36:** the float, rod and string lights clutter the frame.
- **Payoff:** the skaters are small (as asked for a wide); Toby in the centre reads by his green hoodie, beanie and the red bird. Grandma on the porch is small.
- **Ice glints:** the white shine marks were removed from the backyard ice (they smeared into white slabs). The ice reads through its reflections only.
