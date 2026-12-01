# Static Zap – Animator notes (Agent 2) · v2 (Director 1 Dec: dancer beat cut, stronger disco-ball payoff)

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + the fixed cast from `engine3d/cast.py`, **no engine changes**).
Timeline: `build/timeline.json` (**44.31 s, 20 beats**, paced voice). v2: the beat "The dancing guy moved in." is cut (Director's call, script.json + scenes3d.py); the Dancer still dances in the disco spots ("disco ball" shot, behind Toby at "fully charged", high five in refrain 5).
**64 camera setups**. Outside the five refrains a cut lands every ~0.9 s on average; no shot is over 2 s. Refrains 1, 2, 4, 5 = 5 cuts each (one per ZAP, cut 0.02 s before the word);
refrain 3 = one escalating shot + a CU on the 5th ZAP. Scene: 701 objects (558 meshes, 25 lights). Draft still ≈ 8–11 s (res 40 %, 4 samples).

## The first 2 seconds (designed first)
- **Frame 0 = the thumbnail and the premise without sound:** POV, green hoodie sleeve with a real hand (index finger out), the fingertip
  at the brass knob of a red front door with a big Christmas wreath; a **big blue cartoon spark** (zigzag + forks + white star + blue
  light) jumps from fingertip to knob, **3D "ZAP!"** pops yellow in the upper-middle, the camera jolts. Warm hallway light, red runner at
  the bottom. The spark is live on frames 0–3 (0.00–0.27 s).
- 0.66 s "doorknobs bite": the neighbour across the snowy street touches his own knob → spark → jerks back, shocked; the Dancer dances on
  the sidewalk right behind him.
- 1.39 s "everybody": Mom at the hallway closet knob → spark → jerks back and looks at camera; the Dancer dances in the snow through the window.
- 2.36 s "Except me": push-in CU on Toby, deadpan; his hair rises under the mustard beanie, the beanie floats up a hand's width.
- 3.25 s "I bite back": Toby zaps the knob while he looks deadpan straight into the camera, big spark, hair higher, face completely dry.
- Overlay "I CHARGE UP ON PURPOSE" (drawn by `studio3d.py`): the top ~20 % (door panels / garland / house fronts) is kept free in every hook shot.

## Moodboard
1. **Chosen – "Cosy toy-box December":** house Roblox look (blocky R6, glossy plastic), warm yellow indoor light everywhere, deep green
   wainscot + cream walls, red runner in the hallway / big green rug in the living room (kept apart on purpose), snow-white street with
   pastel houses and white roofs. The **only cold colour is the spark** (cyan-blue, emissive, bloom), so every ZAP pops off the warm frame.
   Christmas Eve = navy window + glowing tree; the finale turns into a mirror-ball party (gold/white/pink/cyan light spots) while faces
   keep a warm key light.
2. Rejected – night/blue "static horror" look: sparks read as danger (T45 safety warning) and dark scenes were last review's weakness.
3. Rejected – flat comic-book (halftone, speed lines everywhere): too far from the channel's 3D look, and the glitter would not sparkle.

## Systems built in this clip (all in `scenes3d.py`)
- **Spark**: zigzag bolt (7 segments) + 2 forks + contact star + small blue lamp, new random zigzag every frame, lives 0.27 s (3–4 frames).
  Only ever from a fingertip (or the knob, refrain 3 #5) to: doorknob, closet knob, stair rail, coat hook, mailbox, Jay's ear, high-five
  hands. **Never** sockets, cables, appliances or the tree lights. Every ZAP also gives a small camera jolt (applied after the shot, so the
  POV hand jolts with the frame). 3D "ZAP!" pops for the non-refrain zaps (the refrain word is already drawn big by the captions).
- **HairUp**: spiky hair column under the hat; the hat rides on top. Toby's height follows one global timeline (rises with every ZAP, flattens
  at "banned", flat on Christmas Eve, up again from refrain 4). Jay keeps his tall hair (cap on top) from "Jay's ear" to the end.
  Dad's hair + Mom's bun pop at their high fives.
- **Stuck things**: 9 grey wool socks with a red stripe + a red balloon fly onto Toby on refrain 2 #5 and stay in fixed slots (front, back,
  arms, legs); Dad's tie is flat on his back at school; in refrain 3 they fall off one group per ZAP (socks, socks, balloon floats away, tie).
- **Glitter**: (a) 900 emissive flakes (gold/silver/red) in one mesh, moved every frame: the wave from the jar, resting on the rug, swirling
  round the broom, jumping onto Toby as he rolls past; (b) 12 gold-glitter strips on the green rug that vanish as he rolls over them;
  (c) `glitter_mat`: voronoi speckles that twinkle (animated W) on top of the original colour – Toby stays green/mustard but sparkles;
  the head material is never touched, so the face stays readable and dry. Jay/Dad/Mom/Dancer get it on their high fives, Dad's glasses
  turn gold, the broom and the tape sparkle.
- **Disco ball (v2)**: from the end of the roll Toby's clothes, beanie and socks (and the POV sleeve) switch to `disco_mat`: square
  mirror tiles (silver, ~15 % gold, dark grout, metallic), random tiles flash white-gold every frame, plus 9 camera-facing star
  glints that pulse over his body. The head material is never touched: the face stays clean and deadpan. Same look in every shot
  after the roll, incl. the loop.
- **Mirror-ball spots**: 70 emissive discs (gold/white/pink/cyan/violet, bigger in v2, room light dimmed to 38 %), rays from Toby's chest to the room box, slowly spinning (living room, then the hallway).
- **POV hands** with fingers: pointing hand (finger, curled fingers, thumb, white cuff, green sleeve) and an open hand for high fives.

## Shot list (v1)
| Beat | Time (s) | Shot | Action |
|---|---|---|---|
| hook | 0.00–0.66 | POV at the front door | Fingertip → knob: big spark, ZAP!, kick (frame 0 = thumbnail) |
| | 0.66–1.39 | Neighbour's porch across the street | Neighbour's knob zaps him, he jerks back; Dancer on the sidewalk behind |
| | 1.39–2.36 | Hallway, closet | Mom's closet knob zaps her; Dancer through the window |
| | 2.36–3.25 | CU Toby, push-in | "Except me": hair rises, beanie floats, deadpan |
| | 3.25–4.19 | 3/4 from the door | "I bite back": Toby zaps the knob, ZAP!, hair higher |
| refrain1 | 4.19–5.34 | **5 cuts** | POV knob / Toby at the stair rail (3/4 front) / POV rail / Toby at the coat hooks / Toby zaps the knob looking into camera |
| charge | 5.34–6.32 | Low insert on the red runner | Wool socks shuffle like a speed skater, white speed streaks |
| | 6.32–7.40 | CU Toby, blue aura | Hair up, one deadpan nod on "charged"; Dancer through the window |
| zapped | 7.40–7.95 | Frontal CU (from the door) | "I zapped": Toby reaches for the knob, deadpan |
| | 7.95–8.96 | Over his left shoulder | "doorknob": spark, ZAP!, the wreath jumps |
| | 8.96–9.82 | Snowy yard | "mailbox": spark, the red flag pops up, snow puffs off the top; Dancer at the corner |
| | 9.82–10.80 | Sidewalk two-shot | "Jay's ear": tiny spark, Jay's eyes go wide (he is fine) |
| jayhair | 10.80–12.51 | CU Jay, push-in | Hair straight up, cap riding on top, grin |
| | 12.51–13.67 | School corridor, lockers | Jay poses, two kids copy with hands on their heads; Dancer down the corridor |
| refrain2 | 13.67–14.76 | **5 cuts** | POV mailbox / Jay's ear again (hair taller) / POV high five with Jay / POV coat hook + a sock flies onto my sleeve / wide from the left: knob zap, 9 socks + the balloon fly onto Toby |
| stuck | 14.76–15.78 | Hallway medium | Toby covered in socks, balloon on the beanie, faint blue aura |
| | 15.78–17.14 | Closer | Pulls a sock off his arm, lets go on "stuck", it snaps back |
| school | 17.14–18.13 | Classroom | Toby walks in, nine socks; classmates stare, Jay waves, teacher |
| | 18.13–18.90 | Tilt up | The balloon on the beanie |
| | 18.90–19.90 | 3/4 from behind | Dad's tie flat on his back, stretched out of frame |
| dad | 19.90–20.49 | Side wide | Dad attached by his tie, walks behind with mug + briefcase; Dancer in the corridor through the door |
| | 20.49–21.43 | CU Dad | Waves to the teacher with the briefcase hand, deadpan |
| ban | 21.43–22.05 | CU Mom (living room, day) | Holds the wool socks between two fingers, stern |
| | 22.05–22.84 | Wide by the tree | Puts the green present (red bow) under the tree; Toby watches, hair flattening; Dancer outside |
| refrain3 | 22.84–23.58 | **One escalating shot** (thin socks), Toby looks into camera | Sparks shrink every ZAP; a group of socks / socks / the balloon / the tie falls off |
| | 23.58–23.94 | CU from the left | 5th ZAP: the KNOB zaps HIM, hair pops, face dry, big kick |
| bite | 23.94–24.67 | CU Toby | Staring at the knob, deadpan |
| | 24.67–25.62 | CU the knob | Cartoon eyes + smug grin for ~0.75 s; Dancer through the sidelight |
| glitter | 25.62–26.48 | Living room, Christmas Eve | Mom + Dad on the couch, Toby by the window, Jay brings the giant glitter jar; Dancer by the tree |
| | 26.48–27.63 | Low, slow motion | Jay trips on the rug corner, frozen mid-fall; the jar tumbles, lid pops, the gold wave fans over the rug |
| | 27.63–28.95 | High, from the tree side | The rug is gold; Mom, Dad, Jay in a row at its edge, looking down like at a funeral |
| tries | 28.95–29.68 | Medium | "Broom": Mom sweeps, glitter swirls up, the broom now sparkles |
| | 29.68–30.30 | Low, facing Dad | "Tape": Dad kneels, pulls the tape up, his glasses turn gold |
| | 30.30–31.75 | Hallway (night) | Dad in his coat calmly zipping a suitcase |
| socks | 31.75–32.28 | Two-shot | Mom hands over the present on "unbanned" |
| | 32.28–32.88 | Over the present | Lid off: the wool socks glow; Toby looks up |
| | 32.88–33.26 | CU Mom | One firm nod |
| refrain4 | 33.26–34.36 | **5 cuts** | Toby zaps the knob (wool socks) / high five with Jay in the doorway / high wide: he rolls over the rug, glitter jumps / POV roll / top shot, last strip jumps |
| clean | 34.36–35.71 | High wide | Rug clean, last flakes fly; Dad drops his suitcase |
| | 35.71–35.89 | Medium | Toby stands up, gold-sparkling, deadpan |
| | 35.85–36.97 | Low wide | "disco ball": lights dim, 70 coloured light spots spin over walls + ceiling, the Dancer dances into them |
| mom | 38.64–39.37 | CU Mom, arms crossed | Approving nod on "fully charged" |
| | 39.37–40.15 | CU Toby | Tiny smile; Jay, Dad and the Dancer dance behind him in the spots |
| refrain5 | 40.15–41.25 | **5 cuts**, POV high fives | Jay / Dad / Mom / the Dancer (spark + glitter puff, hair pops, they start to sparkle) / Toby zaps the front knob, the wreath shimmers |
| loop | 41.25–42.80 | Hallway wide (day) | Toby sparkling on the red runner, spots drift over the walls; Dancer outside |
| | 42.80–44.65 | CU push-in | Deadpan |
| | 44.65–45.21 | 3/4 from the door | Turns and reaches for the knob |
| | 45.21–45.97 | POV | Hand travels to the knob → cuts into frame 0 (spark) |

## Safety / brand
No sockets, plugs, cables, appliances, vacuum; nothing touches the tree lights. Nobody is hurt (jerk back, shocked face, back to normal).
Plastic jar, nothing breaks; clean-up = broom + tape. No logos, text or brands anywhere (the chalkboard has only abstract chalk lines).

## QA (`engine3d/qa3d.py --step 0.25`)
Final run: `[qa3d] OK – no clipping, wall or missing-limb problems found.` (earlier runs found and fixed: Toby's arm through Jay's
arm/head at the ear zaps → he now reaches from Jay's front-right with a bigger spark gap; arms through each other on the couch, in the
row at the rug, at the present hand-over and the doorway high five → more space; the Dancer vs Dad dancing → Dad moved; two kids'
raised arms in the corridor lockers → moved off the wall.)

## Known weaknesses (v1)
- Shot times after 33 s in the table are v1 times (all shifted ~0.04 s earlier after the re-prepare, and the dancer beat is gone: clean ends 36.97, mom 36.97–38.49, refrain5 38.49–39.59, loop 39.59–44.31).
- The POV roll (refrain 4 #4) is close to blown-out white glitter.
- Knob zaps from inside the hallway: the knob is in the door plane, so to see face + spark together Toby looks into the camera
  (used 5×: hook, refrain 1/3/4/5) – a running gag, but it repeats.
- Refrain-4 ZAPs 3–5 (the roll) have no fingertip spark (nothing allowed to zap there) – the glitter jump + camera jolt carry them.
- Faces are small in four wides (neighbour row at the gold rug, the doorway high five, the disco wide, the suitcase wide).
- The 3D "ZAP!" in the hook sits on the wreath; frame 0's overlay pops in larger than the frame for one frame (studio3d.py).
- The loop's last POV hand is gold-glittery, frame 0's hand is not (a tiny jump on loop).
