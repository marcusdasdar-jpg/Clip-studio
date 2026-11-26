# Christmas Lights – Animator notes (Agent 2) · v1

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + the fixed cast from `engine3d/cast.py`, **no engine changes**).
Timeline: `build/timeline.json` (**43.27 s, 17 beats**, paced voice, script text untouched). **56 camera setups.** Outside the refrains a cut
lands every **~1.0 s** on average; the longest shot is the hook wide (1.65 s, continuous push). Refrains 1, 2, 5 = 5 cuts (one per BLING,
cut 0.02 s before each word); refrains 3 and 4 = one escalating shot with a camera kick + snap per BLING (what the script's `see` asks for).
Scene: 586 objects (412 meshes, 39 lights). Draft still ≈ 8–9 s (res 40 %, 4 samples, 2 cores) + ≈ 15 s build.

## The first 2 seconds (designed first)
- **Frame 0 = the premise with the sound off:** night. Upper half: across the street the party house glows (warm bulb swags, pink windows),
  a crowd pumps its arms, the Dancer dances in front. Lower half: Toby kneels in his own front yard, deadpan, draping a string of lights
  over a blocky dog that already wears a loop of (not yet lit) bulbs. Moon + sky left free for the overlay "MY DOG IS A CHRISTMAS TREE".
- Motion from 0.0: slow push-in, the crowd pumps, Toby's hand circles over the dog, the dog's head drifts.
- 1.65 s ("I'm home"): low push on Toby's deadpan face; 2.55 s ("dog"): push on the dog, it turns its head to camera, calm.

## Moodboard
1. **Chosen – "Toy-box Christmas night":** house Roblox look (blocky R6, glossy plastic), navy night sky with a big moon, warm window glow,
   candy-coloured C9 bulbs (red/green/gold/blue + warm white) with a **compositor bloom** so every bulb glows. Saturday dusk (peach/violet)
   for the decorating, a cold blue moonlight grade for the blackout, warmest/brightest at the finale.
2. Rejected – snowy Christmas card (snow eats the bulb colours; snow-shovel just did snow).
3. Rejected – flat neon (fights the cosy home feeling of Mom on the couch).

## Systems built in this clip (all in `scenes3d.py`)
- **Light strings** = one cheap mesh per section (ico bulbs + wire) along polylines; every light belongs to a **power group**
  (own emissive materials + lamps): Toby's house, each neighbour house, the party, street lamps, dog, Jay, Dancer, fridge…
  `levels(t)` drives them globally: the overload, the blackout house by house (party last on "dark"), the comeback one house per BLING.
- **Pops**: decorations snap on (overshoot + squash) with a 4-point **sparkle star** that faces the camera; Toby's house gets warmer with
  every section that is on (refrain 3).
- Toby's **house interior IS the living room** (window, open door, couch, fridge corner), so Mom is visible on her couch through the front
  window in every outside shot. A back window shows the Dancer dancing in the backyard in the living-room shots.
- Safety: Mom = ice pack + pillow only; the blackout is lights going out (no sparks/smoke/fire); no ladder/roof; lights never round a neck
  (dog: hoops round the body + a spine line; Jay/Dancer: sashes + arm wraps). No brands/logos/text anywhere.

## Shot list (v1)
| Beat | Time (s) | Shot | Action |
|---|---|---|---|
| hook | 0.00–1.65 | Wide from Toby's yard, push-in | Party glowing across the street (crowd, Dancer) / Toby kneels, wraps the dog |
| | 1.65–2.55 | Low push on Toby | Deadpan, hand over the dog, string sagging into foreground |
| | 2.55–3.28 | Push on the dog | Dog turns its head to camera, calm |
| refrain1 | 3.28–4.37 | **5 cuts**, 3/4-high orbit round the dog | POV hand snaps one big bulb per BLING (red, green, gold, blue, white), its harness segment lights up, sparkle |
| why | 4.37–5.08 | Living room wide, push | Mom on the couch sideways, foot up on a pillow with a blue ice pack, remote |
| | 5.08–5.92 | Low along the couch | Ice pack in front, Mom worried |
| | 5.92–6.56 | Medium Toby | Holding a string from the box of tangled lights, fridge corner behind |
| | 6.56–7.41 | Push to CU Toby | Bump on "job", deadpan |
| mom1 | 7.41–7.92 | CU Mom | Points the remote like a coach, talking |
| | 7.92–8.34 | OTS over Mom | Toby across the room holding a coil |
| | 8.34–9.20 | CU Toby | Salutes on "first", coil in the other hand |
| train | 9.20–10.53 | Medium Toby | Stretches a lit string between his hands (determined) |
| | 10.53–11.28 | Low 3/4 | The glowing dog stands proud on the rug |
| | 11.28–12.04 | Kitchen corner | Fridge with a neat lit zigzag, Toby presents it |
| | 12.04–12.88 | Low from inside | Jay standing in the open front door frame, sash already on, sleepy-unimpressed; party glows outside |
| refrain2 | 12.88–14.01 | **5 cuts** POV / Jay CU alternating | POV hand clips a big bulb per BLING onto Jay's sash; his face is lit a new colour each hit |
| jay | 14.01–14.92 | Medium, door + party behind | Jay (arms crossed, sash + arm wraps) points back to the party |
| | 14.92–15.85 | Two-shot | Jay smug, Toby deadpan with another coil |
| | 15.85–17.04 | Push to CU Jay | On "blinks" all his lights go off for 0.2 s and his eyes half-close, then on again |
| house | 17.04–18.37 | Wide, Saturday dusk | Undecorated house, Toby on the lawn with the plug + cord, Mom in the window |
| | 18.37–18.93 | Low angle from the right | "wall": wall outline pops on |
| | 18.93–19.52 | Through the window | "window": window + door outlines pop on, Mom on the couch inside |
| | 19.52–20.60 | Low, up at the roof | "roof" line pops, "twice" second + third roof lines pop |
| refrain3 | 20.60–21.72 | **One escalating wide** from the road | Porch → pine → bushes → mailbox → giant roof star, warmer + kick-in each hit, dusk turns to night |
| plug | 21.72–22.40 | CU socket in profile | Toby's hand pushes the plug in on "in" (no sparks) |
| | 22.40–23.95 | High wide over the street | Surge, then house by house the lights go out; the party house last on "dark" |
| | 23.95–24.47 | CU Toby in moonlight | Turned round, shocked |
| party | 24.47–25.68 | From the road | Dark party, crowd frozen and shocked, the Dancer still dancing |
| | 25.68–26.50 | High over Toby's shoulder | The crowd lined up at his lawn edge, arms crossed, angry; Jay among them |
| | 26.50–27.30 | CU Toby | Small gulp on "mad" |
| turn | 27.30–28.40 | Through the window | Mom on the couch by a battery lantern (blackout), talking; crowd turned to the window |
| | 28.40–29.44 | CU Mom | One finger up on "one" |
| | 29.44–30.59 | Two-shot on the lawn | "split": Toby hands a coil to the first neighbour (coil flies hand to hand) |
| refrain4 | 30.59–31.75 | **One shot** diagonally down the far side | One house lights up per BLING, left to right; each neighbour in front of their own house raises a coil |
| town | 31.75–33.20 | Crane up | Every house lit, the street glows |
| | 33.20–33.98 | Party lawn | Party people hang lights: fence, fence, pine, bushes pop on in sequence |
| | 33.98–35.10 | Party fence | Toby shows a guy the fridge zigzag, it pops on the fence |
| dancer | 35.10–36.22 | Medium Dancer on the road | Sashes + arm wraps pop on him while he dances |
| | 36.22–37.12 | Low push | Fully lit, still dancing |
| | 37.12–38.44 | Slow orbit wide | Glows brighter than any house ("Best"), kids clap in a ring |
| refrain5 | 38.44–39.53 | **5 cuts** | A star snaps on: party house / party pine / the dog / Jay's cap / the Dancer (Toby's tiny smile beside him) |
| loop | 39.53–41.32 | High crane down | Whole street lit, neighbours + party decorating |
| | 41.32–41.78 | Through the window | Mom, foot still up, thumbs up |
| | 41.78–43.27 | Hook framing | Same camera path as frame 0: Toby kneeling by the (now glowing, star-topped) dog, decorated street behind → loops |

## Notes for the Director
- Every line is filmable as written; script.json is untouched.
- Hook overlay sits over the moon/sky; faces sit at ~45–60 % height (Toby's chest crosses the caption line in the hook wide).
- QA (`qa3d.py --step 0.25` and `--step 0.125`): clean. Fixed on the way: party dancers' arms (crowd now uses a narrow arm-pump, ≥ 5 units
  apart, poles moved out), the frozen crowd, decorator/neighbour overlap in `town`/`loop`, Toby vs. Dancer in the last BLING.
- No engine changes. The bloom is set up in this clip's `build()` (Blender 5 compositor node group) – it falls back silently if unavailable.

## Preview stills
`out/stills/t*.png` (captioned): 72 stills from 0.0 to 43.2 s, incl. 0.0/0.5/1.0/2.0 and at least one inside every shot.
