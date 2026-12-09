# Shooting Star – Animator notes (Agent 2) · v1.1 (10 Dec 2026, after the Director's 7.5/10 review)

## v1.1 fixes (Director review)
1. **Grandma's moment (27.38–30.61) is rebuilt with no hand-only close-ups anywhere.** The `HeroHand` rigs are removed from the build.
   - **(a) 27.38–28.94, medium two-shot.** Slightly low, with a warm light (new `D["warm"]` point light) on Grandma's face. Both faces are visible: Grandma with her calm, knowing smile (`smug`) and Toby.
     - She steps in and takes his squeezed fist in both hands (beside it, not through it), on "opened".
     - The crushed lump drops into the snow with a puff.
     - On "fist." she lays a fresh, loose snowball from her hand onto his palm.
   - **(b) 28.94–29.68, MCU of HER face** ("She said, let the sky…"). Wise, soft smile (`happy`), glasses, head tilted up (eyes up), warm light. Her arm starts rising into frame.
   - **(c) 29.68–30.61, low two-shot** ("…catch it."). She points one finger up at the shooting stars, with the arm on the camera side, and steps back. Toby, the loose ball on his open palm, looks from her finger to the sky.
2. **"throw" (23.11):** a low angle up at face level. Toby's upturned face and beanie sit at the bottom of the frame, and the glowing dot falls straight down onto him: poff on the beanie. He lowers his flat face and the camera pushes into the close-up.
3. **Payoff/tail:** Toby now sits on the street-side seat.
   - The camera is a 45° three-quarter view from behind on his outer side, at 18 mm. His face is in profile and his pointing arm (now the outer, left arm) stands against the sky.
   - Grandma sits beside him with her face turned toward him and up: `happy`, smiling. She pours with her inner arm.
   - The star moves slower (7.5 studs/s, was 13) so it stays in frame through the tail. The comment hook is unchanged.
4. **Hook:** Jay is fully in frame on the left, throwing high (`HOOK_LINE` jay at (−4.8, 4.0)). His splat on the tower at 1.2 s is unchanged. The view is aimed ~4° further left; Toby is unchanged.

Shot statistics, shot list and QA below are updated for v1.1.

---

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + the fixed cast from `engine3d/cast.py`). Script text is unchanged.
Timeline (`--prepare`, paced Puck + anime refrain `イート`): **43.41 s** = 41.91 s of speech (132 words) + a **1.5 s word-less tail**.
Each refrain has 5 YEET word times: **3.84 / 14.39 / 22.05 / 30.63 / 38.57** (first YEET of each), with the YEETs ~0.2 s apart.
There are **34 shots** (33 cuts). The scene has 972 objects (734 meshes, 17 lights). A draft still takes about 8 s.
**No Dancer** (he has no role here; style bible 9 Dec).

## Engine change (backward compatible)
- `engine3d/studio3d.py` adds an optional **comment hook**. If `script.json` has `"comment_hook"`, it is drawn in the same yellow style as `hook_overlay` (same wrapping and pop-in), at `comment_hook_y` (default `hook_overlay_y` = 300, the top third).
  - It runs from `comment_hook_start` (default: last spoken word end + 0.2 s, here ~41.9 s) to `comment_hook_end` (default: clip end), and fades out over the last 0.25 s.
  - Clips without `comment_hook` are unaffected. `draw_hook` was refactored into a shared `_top_text()`, and the hook overlay looks and behaves exactly as before.
- Nothing else changed: `blox.py`, `cast.py`, `render3d.py` and `qa3d.py` are untouched. All systems are in `scenes3d.py`:
  - throws (wind-up, whip, ballistic snowball, squeezed-fist crumbs)
  - puffs and sparkles
  - `Streak` (shooting stars: tapered glowing tail, head, halo, sparkly trail)
  - `HeroHand` (class kept, no longer used)
  - a world sky (3-stop gradient + procedural Voronoi stars)

## Places, look, camera
- **A = High Throw street** (incl. the sky above it). A snowy street with a red chalk throw line. The town **water tower** stands at the end of the street: plain, with Jay's splat on the tank, and a second splat from 20.5 s.
  - Also on the street: houses with warm windows, lamp posts and string lights, and a wordless banner (snowball + star doodle) under the tower.
  - Grandma's bench is on the left, beyond the line. The cocoa table, the record board + tape + flag, and the plain blue mailbox are there too, and Toby's front porch is on the same street.
- **B = Toby's backyard + kitchen.** It has the open kitchen window, porch light, garage with the painted target and chalk tally marks, fence, trampoline and the snowball pyramid.
- **Moods:**

  | Mood | Look |
  |---|---|
  | Dusk | Orange → violet → deep blue sky, faint stars |
  | Morning | Warm sun, clear blue |
  | Yard dusk / night | Same palettes at place B |
  | Night | Deep blue (never black), bright procedural stars, small shooting stars in most night shots |

  Snow is #D9E2EF (blue-white). No washed-out white anywhere.
- **Player camera:** 20–28 mm, mostly a bit above head height, with slow travel in every shot (push, crane, truck, tilt).
- **Hook (frame 0):** an over-the-shoulder wide.
  - Toby is big on the right: deadpan, face turned back to us, arm in follow-through.
  - His squeezed snowball flies **backwards** past the lens (big white ball, upper left, with crumbs).
  - Behind him: snowballs arc high toward the water tower, Jay throws at the left edge, and Grandma sits on her bench (purple, grey bun) looking **up at the sky**.
  - The overlay sits on the free violet sky above the tower. Toby throws again (squeeze → crumbs → backwards) at 1.6 s.
  - Toby is readable from frame 0.

## Shot statistics
| Measure | Value |
|---|---|
| Places | **2**: A street/contest area with the water tower (incl. its sky) · B yard/kitchen |
| Cuts that stay in the same place | **31 of 33 = 94 %** (place changes: rec2 → train, kitchen → night) |
| Median shot length outside the refrains | **1.54 s** (23 shots; mean 1.65 s; range 0.74–3.48 s) |
| Shots with 2+ people | **26 of 34 = 76 %**. The 8 with fewer: r1a, train, r2b, r2c, r2d, tally, r4a, past2 (clouds, no one) |
| Close-ups | **3 of 34 = 9 %**, all punchlines: the beanie poff (end of the hat shot), **Grandma's face** on her line, the palm + face before the throw. No hand-only close-ups |

## Shot list (real times)
| # | Time (s) | Place | Beat | Shot |
|---|---|---|---|---|
| 1 | 0.00–2.55 | A | hook | **Frame 0** (dusk) as above. Jay's ball splats the tank at 1.2 s, and the camera slowly cranes up |
| 2 | 2.55–3.79 | A | hook | "Mine go backwards." Toby from the front, flat face; the snowball arcs back over his shoulder and plops behind him |
| 3 | 3.79–4.39 | A | refrain1 | YEET 1 backwards over his head · 2 sideways into the snowbank · 3 straight down at his boots (squeezed fist, crumbs) |
| 4 | 4.39–4.90 | A | refrain1 | Wide from behind Jay: YEET 4 soft puff on Jay's back (he turns, grins) · YEET 5 arcs toward the mailbox |
| 5 | 4.90–6.87 | A | fails | "Into Jay." Puff mark on Jay's back, he shrugs → travel right: "Into my hood." Toby's ball loops up and drops into his own hood |
| 6 | 6.87–8.19 | A | fails | "Into the mailbox." Mailbox left, Toby right; the flap clanks shut and Toby turns his flat face to us |
| 7 | 8.19–9.75 | A | mailman | Next morning, Toby's porch: the mailman (plain blue uniform) holds out the snowball with a stamp on it; Toby takes it, and the mailman nods and walks off |
| 8 | 9.75–11.70 | A | record | Jay points up proudly (a townie looks too) → tilt up the tower to his old splat |
| 9 | 11.70–13.39 | A | record | Low at the line: the record board (Jay's snowball at the top by a tiny tower, Toby's **below** the ground line); Jay points at it, the tape runs backwards to the flag, and Toby stands by it |
| 10 | 13.39–14.53 | B | train→refrain2 | Dusk yard: beanie pulled down, knuckles cracked, snowball pyramid; YEET 1 aimed at the garage target flies over the fence |
| 11 | 14.53–14.73 | B | refrain2 | YEET 2 in a lunge |
| 12 | 14.73–14.93 | B | refrain2 | YEET 3 on the trampoline, mid-bounce |
| 13 | 14.93–15.45 | B | refrain2 | Night, porch light: YEET 4 with a milk jug tied to his wrist · YEET 5 (throw #1000) goes UP out of frame |
| 14 | 15.45–16.99 | B | training | Toby throws at the target (splats) by the garage wall covered in chalk tally marks; wet mittens dry on the porch rail |
| 15 | 16.99–18.80 | B | training | Kitchen at night: Dad at the table by the open window. A snowball comes in through the window and plops into his mug on "coffee"; drops and a spill on the table. Dad looks at the mug, then out at Toby (arm still up) |
| 16 | 18.80–21.25 | A | night | Crane over the event: the whole town, lights, banner, mugs, Grandma on her bench. A townie points at a shooting star; Jay's throw splats next to his old mark on "tower"; cheers |
| 17 | 21.25–22.19 | A | night→refrain3 | "Again." Toby from the front, squeezed snowball, crumbs; YEET 1 flies backwards into a townie's hood |
| 18 | 22.19–23.11 | A | refrain3 | Wide from the front: YEET 2 cocoa cups wobble · 3 the record board · 4 the crowd looks away · 5 straight UP, heads tilt up |
| 19 | 23.11–25.19 | A | hat | Low angle up: Toby's upturned face at the bottom, a small dot against the stars comes straight down onto him → **poff** on the beanie; he lowers his flat face (CU push-in); the crowd is frozen, mugs halfway |
| 20 | 25.19–27.38 | A | newrecord | Jay pulls the tape backwards past the old flag, and the judge writes it down → Toby with snow on his beanie, flat face, as a shooting star streaks behind him |
| 21 | 27.38–28.94 | A | grandma | **The turn (a)**, medium two-shot, slightly low, warm light on her face: Grandma (knowing smile) takes Toby's squeezed fist in both hands and opens it; the lump drops; she lays a fresh, loose snowball on his open palm. Both faces are visible |
| 22 | 28.94–29.68 | A | grandma | **(b) MCU of Grandma's face:** "She said, let the sky…" – wise, soft smile, eyes up; her arm rises |
| 23 | 29.68–30.61 | A | grandma | **(c)** low two-shot: "…catch it." She points up at the shooting stars and steps back; Toby, loose snowball on his palm, looks from her finger to the sky |
| 24 | 30.61–30.96 | A | refrain4 | Low: the open palm with the snowball, his face beyond relaxing (`happy`) and looking up |
| 25 | 30.96–31.69 | A | refrain4 | Side, low: one slow open-hand toss (no squeeze, no crumbs); sparkle off the fingertips, it rises past the string lights, heads tilt up |
| 26 | 31.69–33.08 | A | past | From between the heads: the glowing ball rises past the tank and over the tower |
| 27 | 33.08–34.23 | A | past | At cloud level, stars above: it punches through the cloud layer (puff + sparkles) |
| 28 | 34.23–35.67 | A | past | High front: the crowd waits looking up, Jay holds out his mitt (mouth open), Grandma sips from her thermos, smiling |
| 29 | 35.67–37.15 | A | star | **WOW:** low behind Toby and Grandma; over the tower the dot ignites on "shooting" into a big shooting star (long glowing tail, sparkly trail) that streaks slowly |
| 30 | 37.15–38.45 | A | star | Reverse wide from above the tower: the whole town looking straight up, mugs raised, Toby in the middle, Grandma beside him (warm star light) |
| 31 | 38.45–39.05 | A | refrain5 | Truck along the line: Jay / the mailman / Dad (mug in his other hand) do open-hand tosses at the sky |
| 32 | 39.05–39.63 | A | refrain5 | Wide: the kids, then the whole town tossing at once; dozens of snowballs go higher than the tower and snow starts drifting. The star is top left; Toby and Grandma don't throw |
| 33 | 39.63–43.11 | A | loop | **Payoff, held through the tail:** low 3/4 from behind on Toby's side of Grandma's bench. Toby in profile with his pointing arm against the sky, Grandma beside him smiling up, the town beyond looking up, the water tower + banner, and Toby's big shooting star still streaking, with small ones around it and snow drifting. "Mine is still up there": Toby points up. MAKE A WISH IN THE COMMENTS shows from ~41.9 s; Grandma tilts her thermos to pour |
| 34 | 43.11–43.41 | A | loop | Loop whip into frame 0 (last 0.3 s only) |

## QA (final)
- `qa3d.py --step 0.25` (v1.1): **OK – no clipping, wall or missing-limb problems found.**
- `qa3d.py --step 0.08333` (every frame, v1.1): **OK – no clipping, wall or missing-limb problems found.**
- Fixed along the way (246 → 0 spans):
  - The crowd now stands on a ≥ 4.2–4.6 grid (a Blox body with its arms is ~4 wide).
  - The bench is wider (seats ±2.4).
  - The mailman handoff reach is shorter.
  - Jay, the judge and Toby are re-spaced in the record / new-record shots.
- `render3d.py --dry` (v1.1): **dry: all 8 part starts OK on a fresh scene · dry run OK: frame() ran on all 521 frames.**
- No state carries over between frames: `reset()` restores everything, and all poses and splats are derived from `t`.
- Stills are in `out/stills/` (v1.1, all re-rendered: 55 stills: 0.0 / 0.5 / 1.0 / 1.5 / 2.0, at least one per shot, Grandma at 27.5 / 28.0 / 28.5 / 28.8 / 29.2 / 29.5 / 30.0 / 30.4, the hat at 23.3 / 23.8 / 24.3 / 24.8, and 42.2 / 42.9 / 43.2 in the tail).

## Deviations from the `see` notes (script text untouched)
- The "park/green" is the end of a snowy street (per the Animator brief), and the tower stands in the little park at its end.
- **Refrain 1 → 2 shots**, not 5 cuts: YEETs are 0.2 s apart, so one squeezed fist reads better. YEET 5 heads for the mailbox; the clank is shown in shot 6.
- **Refrain 2:** the milk jug and throw #1000 share one night shot (4 shots in all). **Refrain 3** is split into "Again." + a front wide.
- The record board icons are painted shapes with no words.
- Grandma never throws. Toby doesn't throw in refrain 5.
- **Tail:** the pour is a thermos tilt toward Toby's mug; there is no liquid stream.

## Known weak spots
- **Hook:** Jay is now fully in frame, but he partly covers Grandma on her bench; her grey bun and purple cardigan still show between Jay and Toby.
- **Grandma (a):** Toby's face is in profile (he looks at her hands), Grandma's is 3/4. In (b) a background townie's glasses show at the left edge.
- **Payoff:** Toby's face is in profile (the box head shows its side, not the face decal). The water tower is partly behind the banner. Grandma's pour is a small thermos tilt.
- The 23.6 s sky shot is only stars + a tiny glowing dot, by design.
- Clouds (33.1–34.2) are simple flat blobs.
- Mailman shot: Toby on the porch is small behind the mailman.
- Shot 18 (front wide) is busy. Shot 11 (lunge) and shot 12 (trampoline) are 0.2 s each.
