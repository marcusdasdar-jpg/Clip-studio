# Penguin Walk – Animator notes (Agent 2) · v1.1 (11 Dec 2026, after the Director's 7.5/10 review)

## v1.1 fix (Director review): no more crotch-height leg framing
The three "knees locked" / "Socks." shots framed Toby's crotch and upper legs huge in the lens, the framing banned after #12. Each one is now a readable **full-body 3/4 side shot** with his face in frame. The camera is 7–9 studs away at 24 mm, with a slow push.
- **Training (11.14–13.19):** a medium-wide 3/4 side shot in the kitchen. The last sneaker comes off and the knee slap is visible on "Knees". He then locks up stiff as a plank, legs dead straight, with a flat `determined` face. The fridge is behind him and the butter stripe is in the foreground.
- **"Kitchen floor. Socks." (14.34–16.01):** a low side dolly across the shiny checker floor and the yellow stripe. Toby stands whole in frame with the white socks (red band) reading **above** the caption band, and his face at the top. His toes wiggle on "Socks.". The camera moved to the other side, because the table leg was blocking it.
- **Bus stop "Knees locked." (20.34–21.37):** the same 3/4 framing as the kitchen. Toby **taps his knees and locks them** (`determined`), with the bus-stop crowd behind him.
- **Sweep of the whole clip:** one more shot of this kind was found. The hook's "I refuse." (2.46–3.49) started as a knee close-up at ice level. It is now a low 3/4 full-body shot on the shiny ice, with his face in frame the whole time.
- No other shot has legs or a torso filling the frame without a face. The cocoa ECU (the mug) and the boots tilt-up (which ends on Grandma's face) are intended.
- The statistics below are updated: close-ups are now 4 of 42 = 10 %.

---

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + the fixed cast from `engine3d/cast.py`). Script text unchanged.
Timeline (`--prepare`, paced Puck + anime refrain `ウォー`): **43.08 s** = 41.58 s speech (117 words) + the **1.5 s word-less tail**.
Every WHOA has its own word time: **3.52 / 13.24 / 21.41 / 32.00 / 37.28** (first WHOA of each refrain; the five WHOAs are 0.19 s apart), plus Dad's story-line "whoa." at **18.76** (the caption engine pops it as WHOA!).
**42 shots** (41 cuts). Scene: 618 objects (462 meshes, 17 lights). A draft still takes about 7–8 s.
**Engine changes: none.** `blox.py`, `cast.py`, `studio3d.py`, `render3d.py`, `qa3d.py` and `tts_paced.py` are untouched; everything lives in `scenes3d.py`.

## Look, places, camera
- **A = the icy street** (incl. the bus stop at its end, Jay's house, Grandma's house). The road is one **glossy light-blue ice sheet**:
  - streaky colour and streaky roughness, a clear coat
  - the sky gradient is visible to glossy rays, so the ice reflects the warm horizon
  - white cartoon **shine marks** (double bars) all over the road, plus icy sidewalks
  - It reads as ice, not wet asphalt, in every street still.
- **Street layout:**
  - **Left side:** Toby's house; the porch house (the mailman's stop, the two porch holdouts); Jay's house (big front window into a lit living room with a red rug, a green grass patch, a **dry** grey-brown sidewalk patch).
  - **Right side:** the neighbor (shovelled walk); **Grandma's lavender house** (wreath, step).
  - **Bus stop:** a plain blue sign with a white border (**no text, no logo**) and a wooden bench, on the left sidewalk. No bus, no cars anywhere.
- **B = Toby's kitchen:**
  - shiny cream/blue checker floor, frosty window, fridge, oven glow, a red pendant lamp
  - a back doorway with a warm hallway (where Dad comes in)
  - the yellow **butter stripe**, a plain paper-wrapped butter block, a butter knife, Dad's **empty blue butter dish**
- **Moods (blended, cold → warm):**
  - **Blue dawn with a gold horizon** (hook + street). Lamps and windows are lit.
  - **Warm kitchen.**
  - **Next morning** (bus stop), warming step by step from the cocoa beat on.
  - **SUNRISE payoff:** orange/pink sky, low orange sun, a sun disc rising over the far rooftops.
  - Snow is blue-white (#D3DDED). AgX Punchy. No washed-out white areas.
- **Player camera:** 20–26 mm, mostly 1–4 studs above head height, with slow travel in every shot (push, truck, crane, orbit, tilt).
- **Frame 0:**
  - Toby BIG in the centre, standing on the ice, arms straight out, knees locked, flat face.
  - Around him the street is down:
    - the mailman sitting (left), letters floating above him
    - the neighbor on his back (right foreground), shovel up
    - Jay sitting legs out behind him, plus one more townie sitting and one lying further back
  - **Grandma crosses in the background** (right) with her mug, tiny steps (the plant).
  - The overlay ZERO FALLS. SO FAR. sits on the free sky/rooftops. A slow push.
- **Refrain WHOA:** each refrain is one continuous slow-mo windmill: arms circling, one leg up, sideways sway. It ends **frozen upright, arms out, flat face** on the 5th WHOA.
  - There are 3 angles per refrain, because the WHOAs are only 0.19 s apart.
  - Refrain 4: the wobble shrinks into a perfect penguin pose.
  - Refrain 5: the whole line windmills at once, and everybody freezes upright. Nobody falls.
- **Falls** are soft cartoon sits and slides only, on the bottom, the back or the belly. No head touches anything. Grandma never falls. Dad does not fall. The crowd looks worried, never mocking.
- **Grandma (Gandalf):**
  - She is planted twice: in frame 0, and in "Grandma never falls."
  - Her line plays **on her face**: an MCU with a warm key light and the knowing `smug` smile, held 0.5 s before "Knees", then a low two-shot with her face clear.
  - **She does not pull him up.** He gets up himself in refrain 4 while she steps back and nods.
- **Dancer:** he appears **only** in the dancer beat, in refrain 5 and in the payoff line.

## Shot statistics
| Measure | Value |
|---|---|
| Places | **2**: A street (incl. the bus stop) · B kitchen |
| Cuts that stay in the same place | **39 of 41 = 95 %** (place changes: street → kitchen at 11.14, kitchen → bus stop at 19.46) |
| Median shot length outside the refrains | **1.54 s** (26 shots; mean 1.43; range 0.29–2.46). Without the three 0.3 s "Jay fell four times" micro-cuts: **1.57 s** (23 shots) |
| Shots with 2+ people | **32 of 42 = 76 %**. The 10 with one person: the hook's 'I refuse.', 3 Jay micro-cuts, the kitchen training, r2a, r2b, the sock dolly, Grandma's MCU, Toby's smirk insert |
| Close-ups | **4 of 42 = 10 %**, all punchlines or Grandma: the boots tilt-up (ends on her face), the cocoa ECU, **Grandma's face MCU**, Toby's smirk. The knees and socks shots are full-body shots now (v1.1) |
| Refrain shots | 15 (3 per refrain) |

## Shot list (real times)
| # | Time (s) | Place | Beat | Shot |
|---|---|---|---|---|
| 1 | 0.00–2.46 | A | hook | **FRAME 0** as above (blue dawn, the fallen street, Grandma crossing behind), slow push |
| 2 | 2.46–3.49 | A | hook | "I refuse.": low 3/4 full-body shot on the shiny ice (reflections), stiff as a plank, flat face, slow push |
| 3 | 3.49–3.88 | A | refrain1 | Front wide: slow-mo windmill, the fallen street behind, letters floating |
| 4 | 3.88–4.26 | A | refrain1 | Low side angle: one sneaker in the air, arm like a propeller |
| 5 | 4.26–4.62 | A | refrain1 | Medium front-left: FROZEN upright, arms out, flat face |
| 6 | 4.62–6.96 | A | street | One truck: the mailman walks off the porch path, slides gently onto his bottom, and letters fly up like confetti ("fell.") → pan right: the neighbor shovelling his walk slides slowly back onto his back, shovel still up ("fell.") |
| 7 | 6.96–7.25 | A | street | Jay 1/4: sits down hard on the **ice** (puff) |
| 8 | 7.25–7.54 | A | street | Jay 2/4: on the **grass** patch |
| 9 | 7.54–7.84 | A | street | Jay 3/4: on his living-room **rug**, through the big front window |
| 10 | 7.84–9.57 | A | street | Jay 4/4 on the **dry** sidewalk → "Once on ice.": he stares at the dry ground, confused (`curious`), with Toby stiff on the ice next to him, deadpan |
| 11 | 9.57–11.14 | A | grandma | "Grandma never falls.": she crosses the glazed street from her door with a full, steaming mug, soft knees, tiny steps, calm smile. Behind her the neighbor slides past on his back. Toby (stiff) follows her with his eyes |
| 12 | 11.14–13.19 | B | train | Kitchen, medium-wide 3/4 side, whole body: the last sneaker comes off, white SOCKS (red band) on the shiny floor, the knee slap on "Knees", then locked like a plank, flat `determined` face |
| 13 | 13.19–13.60 | B | refrain2 | Wide: in socks on the butter stripe, slow-mo slide + windmill |
| 14 | 13.60–13.97 | B | refrain2 | Low by the floor: half-turn spin, one leg up |
| 15 | 13.97–14.34 | B | refrain2 | FROZEN in front of the oven; **Dad appears in the back doorway** with the empty butter dish |
| 16 | 14.34–16.01 | B | kitchen | "Kitchen floor. Socks.": low side dolly across the gleaming floor and the yellow stripe; Toby whole, the white socks read above the captions, face in frame; toes wiggle on "Socks." |
| 17 | 16.01–17.89 | B | kitchen→dad | "Butter.": Toby kneels, dead serious, spreading the stripe with a butter knife (plain block) → "Dad found the butter.": Dad walks in through the doorway with the empty dish and looks down at the yellow floor |
| 18 | 17.89–19.46 | B | dad | "Dad said whoa.": Dad steps on the stripe – the same slow-mo windmill – and freezes upright, dish held high, mouth an "O" (WHOA! pop); Toby, kneeling, gives one slow nod |
| 19 | 19.46–20.34 | A | busstop | Next morning: the whole street waits at the plain sign (Jay on the bench, the mailman, the neighbor, townies with backpacks, in two staggered rows); Toby walks out onto the ice towards them, stiff as a robot |
| 20 | 20.34–21.37 | A | busstop | "Knees locked.": the same 3/4 full-body framing as the kitchen; he taps his knees and locks them, `determined` face, the crowd behind |
| 21 | 21.37–21.77 | A | refrain3 | Slip, slow-mo windmill in front of the crowd; the crowd leans in |
| 22 | 21.77–22.15 | A | refrain3 | One leg up; Jay grips the bench, the mailman covers his eyes with a letter |
| 23 | 22.15–22.51 | A | refrain3 | Frozen perfectly upright, everyone exhales (`happy`)… then on the cut the stiff plank tips forward |
| 24 | 22.51–24.54 | A | slide | "Belly slide. Past everybody.": low in front, Toby gliding on his belly in slow motion, flippers at his sides, beanie on, deadpan → the camera swings round and tracks alongside as he glides past the whole crowd, heads turning (worried) |
| 25 | 24.54–25.96 | A | slide | "To Grandma's boots.": side view at ice level; his nose stops an inch from her fuzzy snow boots → tilt up to her smile |
| 26 | 25.96–27.91 | A | cocoa | "She crossed the ice with full cocoa.": high wide; her neat track of tiny dark footprints runs across the glazed street to where she stands, mug in hand, Toby on his belly at her boots |
| 27 | 27.91–28.76 | A | cocoa | "Not one drop.": ECU of the brim-full mug (cocoa to the rim, a marshmallow, steam, perfectly still), Toby's beanie below |
| 28 | 28.76–30.01 | A | said | **THE WISDOM (1): MCU of Grandma's FACE**, warm key light, knowing smile, held 0.5 s before "Knees soft."; she sinks a little as her knees soften |
| 29 | 30.01–31.98 | A | said | **THE WISDOM (2):** low two-shot, her face clear at the top. "Small steps." = two tiny shuffles; "Be the penguin." = soft knees, elbows tucked, a tiny waddle, a sip of cocoa. Toby (on his belly at her feet) looks up (`curious`). She does not pull him up |
| 30 | 31.98–32.36 | A | refrain4 | He pushes himself up BY HIMSELF, first wobble; Grandma (stepped back) watches |
| 31 | 32.36–32.74 | A | refrain4 | The wobble is now a small sway |
| 32 | 32.74–33.10 | A | refrain4 | A perfect penguin pose, still deadpan; Grandma behind him **nods once** |
| 33 | 33.10–34.00 | A | waddle | "I waddled.": Toby penguin-waddles toward the camera, dead serious; Grandma and the bus-stop crowd behind |
| 34 | 34.00–35.51 | A | waddle | "Then the whole street did.": a crane up; one by one they step off the curb into a single-file PENGUIN LINE behind him (front row first), Toby leading across the shiny street |
| 35 | 35.51–37.27 | A | dancer | **The Dancer's only beat:** last in line, he turns the waddle into a dance (waddle, waddle, hop, side shuffle). On the porch behind, the teen and the porch dad grin and step off to join the end of the line |
| 36 | 37.27–37.64 | A | refrain5 | Side angle down the line: everybody slips at once, a row of windmilling arms |
| 37 | 37.64–38.02 | A | refrain5 | Straight top-down: the line like a row of propellers |
| 38 | 38.02–38.38 | A | refrain5 | EVERYBODY freezes upright together, Toby at the front, knees soft. Nobody falls |
| 39 | 38.38–40.71 | A | loop | **PAYOFF:** sunrise wide from Grandma's side of the street. The sun disc rises over the far rooftops, and warm orange light is on the glazed street. The penguin line waddles in single file across the ice toward the bus-stop sign, with Toby (green) small but clear at the front and the Dancer and the holdouts at the back. Grandma is in the right foreground at the end of her front walk with her cocoa, faces us and **nods** ("My whole street waddles.") |
| 40 | 40.71–41.63 | A | loop | "I started it.": insert of Toby's face, the tiniest smirk (`smug`) |
| 41 | 41.63–42.78 | A | loop | Back to the payoff wide, **held through the word-less tail** with WHO FALLS FIRST IN YOUR HOUSE? (engine `comment_hook`). The line keeps waddling and Grandma sips |
| 42 | 42.78–43.08 | A | loop | Loop whip into frame 0 (last 0.3 s only) |

## QA (final)
- `qa3d.py --step 0.25`: **[qa3d] OK – no clipping, wall or missing-limb problems found.**
- `qa3d.py --step 0.08333` (every frame): **[qa3d] OK – no clipping, wall or missing-limb problems found.**
- `render3d.py --dry`: **[render3d] dry: all 8 part starts OK on a fresh scene · [render3d] dry run OK: frame() ran on all 517 frames**
- v1.1 re-run after the framing fix: both qa3d runs and --dry are clean again (same output as above).
- Fixed along the way (138 → 0 spans):
  - The bus-stop crowd now stands in two staggered rows (line gap 3.4).
  - The bench moved back.
  - Line members step off the curb front-row first.
  - The line no longer makes a hairpin; Toby leads it straight on across the street.
  - Grandma steps back while Toby gets up.
  - The kitchen doorway is wider.
  - The payoff path is long enough for all 13.
- No state carries over between frames: `reset()` restores everything, and every pose and position is derived from `t`.
- **Stills:** `out/stills/` (101 stills, all from the final code). They include:
  - 0.0 / 0.5 / 1.0 / 1.5 / 2.0
  - at least one in every shot
  - Grandma's line at 28.9 / 29.0 / 29.2 / 29.3 / 29.8 / 30.4 / 30.6 / 31.2 / 31.6 / 31.8
  - the tail at 42.0 / 42.6 / 43.0

## Deviations from the `see` notes (script text untouched)
- **Refrains:** 3 angles each instead of 5 cuts, because the WHOAs are 0.19 s apart. Each refrain is one continuous slow-mo windmill that freezes on WHOA 5.
- **"Jay fell four times":** 3 micro-cuts. The 4th fall (dry sidewalk) runs straight into the "Once on ice." hold.
- **"Kitchen floor. Socks.":** one dolly. "Butter." runs into Dad's entrance.
- **Refrain 2 (2):** a low floor angle replaces the POV of his sock feet.
- **End of refrain 3:** the stiff plank tips **forward** (feet slip back) instead of the legs shooting forward. This leads logically into the belly slide.
- **Belly slide:** flippers at his sides (penguin-style), not arms forward, so his nose can stop an inch from the boots.
- **Cocoa beat:** her crossing is told by the footprint trail in a high wide, not a replay of her last steps. In the mug ECU only Toby's beanie shows; his face looks up at her, away from the lens.
- **"Knees soft.":** on her FACE (MCU) with a slight dip, not a knee close-up. This follows the shooting-star lesson: her line never plays on body-part close-ups.
- **"Small steps. Be the penguin.":** one shot.
- **Grandma's mug:** in her left hand whenever she stands, so it never covers her face.
- **Penguin line:** it forms behind Toby from the bus-stop crowd (front row first) and crosses the street diagonally.
- **Payoff:** a new moment (sunrise). The line has its own path toward the bus-stop sign. Grandma stands at the end of her front walk by the sidewalk rather than literally in her doorway, so she is in the right foreground facing us.

## Known weak spots
- **Frame 0:** the mailman sits near the left edge under Toby's arm, and the neighbor's face is upside down (he lies head toward the centre).
- **Shot 6:** the mailman is small during his fall. Toby is not in this truck shot (both fallers are).
- **Shot 19:** Toby is seen from behind as he walks out to the crowd.
- **Shot 22:** Jay's bench grip and the mailman's letter are small.
- **Shot 26:** the high wide has small figures, and the footprint trail leaves frame toward her door; her house is not visible in it.
- **Shot 34:** the lower half of the frame is empty ice. Only the front half of the line is in frame (the tail is implied).
- **Shots 35 and 37:** the dancer shot is busy, and the top-down propeller shot is cluttered.
- **Kitchen:** the floor's lamp reflections show as soft white blobs.
- **Payoff:** Toby is small at the front (as asked), readable by his green hoodie and beanie.
