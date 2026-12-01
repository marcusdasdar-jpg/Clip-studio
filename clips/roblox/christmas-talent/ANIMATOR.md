# Christmas Talent – Animator notes (Agent 2) · v1

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + the fixed cast from `engine3d/cast.py`, **no engine changes**).
Timeline: `build/timeline.json` (**44.16 s, 18 beats**, paced Puck, spoken text untouched – only `see` fields updated to match the shots).
**54 camera setups.** Outside the refrains a cut lands every **~1.16 s** on average (longest: Grandma knitting, 2.05 s);
refrains 1, 2, 4, 5 = 5 cuts (one per SPLAT, cut ~0.11 s before each word so the ball is in flight on the first frame of the cut);
refrain 3 = ONE steady POV shot (+ a deadpan CU tail). qa3d: **OK – no clipping, wall or missing-limb problems** (step 0.25).
Scene: ~1000 objects (730 meshes, 36 lights). Build ≈ 5 s (the per-operator view-layer refresh is switched off during build –
it made `bpy.ops` O(n) and the build took 90 s). Draft still ≈ 8–9 s (res 40 %, 4 samples, 2 cores).

## The first 2 seconds (designed first)
- **Frame 0 = the premise with the sound off:** town square by day. Behind: the stage with Grandma knitting at blur speed, the Dancer
  dancing in the middle, Jay singing at the mic, the big tree (bagged star) above. Right foreground: Toby, deadpan, facing camera,
  a snowball in his left hand, a pyramid of snowballs by his feet, right arm up behind him – a **no-look throw over his shoulder**:
  the white trail arcs back to the snowman mid-left, whose top hat pops off in a white SPLAT burst. "I HIT EVERYTHING" in one picture.
- Top ~25 % (tree + light strings) left free for the overlay. Toby's face sits right of the caption column.
- Motion from 0.0: push-in, hat flying (lands ~0.9 s), the stage performers all moving, snow falling.
- 1.56 s: medium of the stage (Grandma / Dancer / Jay, faces big). 2.34 s: Toby CU, raises the next snowball.
- ⚠️ `engine3d/studio3d.py` does **not draw `hook_overlay`** (no code for it in engine3d; same for christmas-lights/eleven-coats).
  The stills therefore have no overlay. Needs an engine fix if the overlay should be in the MP4.

## Moodboard
1. **Chosen – "Snow-globe town":** house Roblox look, pastel winter day for the rehearsal (pale blue sky, falling snow, candy-coloured
   shops all round the square, light strings), **blue-hour dusk** (pink-violet sky, porch lamp) for the lonely snowman, and a
   **blue-white night with warm bulbs** for the tree lighting (lighter navy sky, never black; snowfall, lit windows, strings, bloom).
   The star reveal is the warmest, brightest frame of the clip (gold halo + rays + bloom). Flashback = warm **sepia + vignette**
   (compositor, only in that shot).
2. Rejected – all-night clip (christmas-lights just did night; the rehearsal needs daylight to read).
3. Rejected – stage-show neon/spotlights (fights the cosy town feeling; the tree is the light source).

## Systems in this clip
- **Snowballs:** `fly()` = ball + white trail (tapered, never closer than 3 units to the lens) + camera-facing white star burst +
  snow chunks. Every hit leaves a **white splat mark that stays on the target** (`add_mark`, 30 marks).
- **POV hands** (`pov_throw`): BOTH hands always in frame, placed in screen space (lens-independent): aim hand ahead, throw hand
  cocks, releases, follows through, new ball. Hands sit below the caption line.
- Props knocked off with ballistics (`knock`): snowman hat, stick arms, buttons, can, mitten, bucket; flag pops up; sign/bell/wreath
  swing or spin; Jay's cap is its own pivot (pops off twice – cap only, never the face; bursts on him are small and above the cap).
- The **bag** on the star: brown-grey, semi-transparent paper sack (the star glows dimly through it once the tree is lit), tied
  with a string + tag. It tips ~10° per hit and slides off on the 5th, floating down; then star emission + halo pop.
- Grandma's knitting kit (needles + ghost needles = blur, growing sweater, sweater pile), music notes, dogs, fire truck (plain red,
  no text), ladder, lever podium, snow-confetti, flying beanies.
- Safety: nothing hits a face; yarn never round a neck; nobody climbs the ladder; truck only stuck in snow; no brands/logos/text.

## Shot list (v1, times from timeline.json)
| Beat | Time (s) | Shot | Action |
|---|---|---|---|
| hook | 0.00–1.56 | Wide, push | Town's talents on the stage behind, Toby foreground, no-look throw knocks the snowman's hat off |
| | 1.56–2.34 | Stage medium | Grandma knitting (blur), Dancer, Jay singing |
| | 2.34–3.39 | Toby CU push | Deadpan, pyramid, raises the next snowball |
| refrain1 | 3.39–4.62 | **5 POV cuts**, street | mailbox (flag pops) / street sign / birdhouse / mitten / bucket – trail, burst, mark |
| mom1 | 4.62–6.30 | Porch, push | Mom with the gingerbread house, head shake on "not", splat on the post, Dancer beside her |
| show | 6.30–7.08 | Wide square | Chairs carried in, banner, stage |
| | 7.08–7.97 | Tilt up | The tree to the star in its bag (lens 26→40) |
| talents | 7.97–10.02 | Grandma medium | Knits at blur speed, sweater drops on the pile on "minute", stopwatch townie shocked |
| | 10.02–10.88 | Jay CU | Singing, notes |
| | 10.88–12.42 | Dancer, push | Snow tower grows on his head, townie shovels beside him |
| refrain2 | 12.42–13.55 | **5 cuts** POV / target CU | can (POV) / bell (low, from behind) / wreath on the stage front (POV) / sign (CU) / Jay's cap (CU) |
| hits | 13.55–14.48 | Slow replay | Can tumbling |
| | 14.48–15.14 | Slow replay | Bell swinging, splat mark |
| | 15.14–16.30 | Jay CU | Cap flipping up in slow motion |
| | 16.30–17.47 | Jay medium | Very high note, cap back in his hand |
| tries | 17.47–19.20 | Room wide → Toby CU | Wrapped to the couch in red yarn, Dancer in the window |
| | 19.20–19.95 | Porch | Toby singing, notes |
| | 19.95–21.17 | Sidewalk | Three dogs howl, townie covers his ears |
| mom2 | 21.17–22.20 | Doorway | Mom + Grandma, arms crossed, head shakes in sync |
| refrain3 | 22.20–23.19 | **ONE POV shot**, dusk | hat / left arm / right arm / top button / middle button, alternating hands |
| | 23.19–23.41 | CU Toby | Deadpan, head down |
| tree | 23.41–25.00 | Wide → tilt | Crowd + lever, tilt to the tree as it lights up |
| | 25.00–26.10 | Tilt to the star | Dim star glowing through the bag, tag |
| | 26.10–26.80 | Crowd CU | "Oh no" faces (Toby, Grandma, townies) |
| three | 26.80–28.10 | Ladder | Ends mid-tree, tilt to the star far above, townie shrugs |
| | 28.10–29.40 | Fire truck | Wheels spinning in the drift, driver shrugs |
| | 29.40–30.25 | Grandma CU | Knitting faster, pile on her lap |
| | 30.25–30.72 | Toby | Crowd turns to him, he steps forward with a snowball |
| refrain4 | 30.72–31.85 | **5 cuts** | POV up / bag CU tips / wide arc from behind the crowd / POV / bag slides off |
| star | 31.85–32.95 | Low on the star | Star blazes, halo, bag floats away |
| | 32.95–34.48 | Wide → push | Crowd cheers behind Toby, hats fly, Dancer in front; Toby deadpan |
| grandma | 34.48–36.42 | Grandma CU | Lowers her glasses on "that's aim" |
| | 36.42–37.65 | **Sepia flashback** | Toddler Toby rings the bell on a post with a tiny snowball, young Grandma knits on the porch, Dancer on the neighbour's porch |
| mom3 | 37.65–38.95 | Mom CU | Arms crossed → nods on "okay" |
| | 38.95–39.92 | OTS over Mom | Gingerbread house into Toby's hands, his first tiny smile |
| refrain5 | 39.92–41.10 | **5 cuts** | wide over the crowd / bells CU / POV from the stage / high crane / Jay CU – a gold bell glows + snow confetti per SPLAT, 5th pops Jay's cap |
| loop | 41.10–42.75 | Hook mirror at night | Same framing as frame 0, star shining, snowman with hat |
| | 42.75–44.16 | Toby CU | On "aim": the same no-look toss over the shoulder → cuts into frame 0 |

## Known weak spots (v1)
- Hook overlay not rendered by the engine (see above).
- Average cut 1.16 s outside the refrains – just under the 1.2–2.0 s target.
- Refrain 2 can POV: the can is small at that distance (lens 36); the replay at 13.6 shows it clearly.
- Dogs (19.95): the howl reads mostly from the raised heads; no faces on the dogs.
- Fire truck: the spray is subtle; the driver is at the left edge.
