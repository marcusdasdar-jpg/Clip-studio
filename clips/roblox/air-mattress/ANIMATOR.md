# Air Mattress – Animator notes (Agent 2) · v2 (1 Dec 2026, after the Director's 7.5/10 review)

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + the fixed cast from `engine3d/cast.py`).
Timeline: `build/timeline.json` (**37.10 s incl. a 1.65 s tail, 18 beats**, paced Puck, hook #2). The spoken words are unchanged; only `see` fields in `script.json` were updated to the sets actually built (living room, the Dancer outside the window).
**58 cuts / 54 camera setups** (refrain 3 is 5 cuts from one locked camera). Avg cut 0.62 s overall, **0.92 s outside the refrains**, longest shot 1.38 s (4.84 s, balloon dumbbell). Refrains = 5 cuts each, one per HUFF (cut 0.02 s before the word, 2 frames per cut at 12 fps).
Scene: 375 objects (282 meshes, 22 lights). Draft still ≈ 9–11 s (res 40 %, 4 samples).

**Engine changes (additive only):** six new face decals in `engine3d/faces.py` + `EXPRESSIONS` in `engine3d/blox.py`: `puff` (puffed cheeks, small "o" mouth, deadpan eyes), `sleeppuff`, `yawn`, `oneeye`, `laugh`, `curious`. New PNGs in `engine3d/faces/` (the 14 old ones are byte-identical). `studio3d.py` untouched.

## v3 changes (Marcus: "it doesn't feel finished", Director 7/10)
- **Length 37.10 s:** `"tail": 1.65` in script.json. `studio3d.py --prepare` already passes `tail` on to `build_timeline`, which adds silence after the last word, and the last beat runs to `total`. No engine change.
- **Ending (loop beat):** "This year, they all" is a high corner total of the tower with all four asleep on top. "slept on mine." is a CU of Toby **awake, eyes open, a dry look into the camera** with a small nod. Wordless tail (~1.2 s): his eyes close, one last snore-HUFF (35.9 s) lifts the whole tower once more, then a hold. Only the last 0.3 s whips (swing + roll) into the frame 0 composition, so the loop works.
- **"Tallest bed in the house.":** wow shot from the floor between the two real beds. The tower stands as a wall far above both beds, almost to the ceiling, with Toby small and deadpan sitting on top facing the camera. The tower is now taller (top 8.7 instead of 6.7; refrain 5 adds +1.2 % per HUFF).
- **No faceless vinyl shots:** the climb shots follow the climber's face. They climb at a slight angle toward the camera, carrying pillow/bear at chest height. The Ruby look-up and the high cameras are placed relative to the tower's top, so they never end up inside it.
- `render3d.py --dry` → "dry run OK: frame() ran on all 446 frames".

## v2 changes (Director's review)
1. **"Still not flat." payoff:** after Mom's flash the shot is now the tall, full tower with **all four asleep side by side** (Ben, Toby, Ruby, the Dancer) in a steep, close diagonal medium, faces open. The hole insert is gone.
2. **"He's not our cousin.":** the Dancer now lies **on his back** on his own purple pillow, eyes closed and smiling (sunglasses off while asleep), neon feet still dancing. In the same shot Ruby turns her head to him with the `curious` face (Ben does the same).
3. **Tower wides (23.95 / 30.4 / 30.9 / 34.2):** steeper and closer from high front corners, so the top and the faces fill the frame.
Built for this: the tower top is wider (17.6, from 12.6), so four people fit 4.3 apart (`XS`). Toby slides 2.15 left as the tower widens. The quilt covers only waist to knees and is lower, so it no longer hides faces. Each HUFF in refrain 5 adds +4 % height instead of +6.5 %, which leaves room under the ceiling for the steep angle. Ruby's look-up (26.6) is now shot from the tower top down onto her face.

## The first 2 seconds (designed first)
- **Frame 0 = premise without sound:** living room at night, deep blue and readable. Toby sits deadpan on a **flat, wrinkled blue air mattress** in the foreground, **cheeks puffed** (puff face + head 17 % wider), both hands on the hose, nozzle at his mouth, an air bulge running down the hose and a puff at the valve. Behind him **Ben and Ruby asleep in real beds** (three pillows, thick duvets, smiling). A white wisp hisses out of the **taped hole** on the mattress. Back window: moon, stars, string lights, clock; the Dancer sleep-dances in the snowy yard outside. Slow push-in.
- Overlay "I HUFF ALL NIGHT" sits on the top 20 % (window / wall) – nothing important there in the hook shots.
- 0.69 s "beds." CU Ben snug and smiling asleep · 1.48 s "I get a mattress" top shot, Toby flat on the raisin mattress · 2.05 s "with a hole." ECU of the hole (dark hole, blue rim), tape flapping, wisp streaks.
- Loop: the last shot (35.03 s →) is the frame 0 composition, its camera drifts into the exact frame 0 position.

## Moodboard
1. **Chosen – "Blue-hour sleepover":** house Roblox look (blocky R6, glossy plastic). Night = deep blue moon light + cool fill + a cool camera key so faces always read, with **warm practicals**: Christmas tree, star nightlight, string lights, warm hallway. Window sky is a deep blue gradient with stars and a moon – never black. The air mattress is the hero prop: **vinyl blue with puffy quilted tiles** (bump) that wrinkles like a raisin when flat. Summer flashback = saturated green + red/yellow bouncy castle; December yard = blue-white snow; Christmas Eve = warm; mornings = soft dawn.
2. Rejected – dark "midnight" look with only the tree as light: the last reviews flagged dark/black skies and murky night shots.
3. Rejected – everything in the bedroom (as in the script): two beds + a mattress growing into a tower needs a big open room, so the sleepover moved to the living room (tree as the warm key comes for free).

## Systems (all in `scenes3d.py`)
- **RoundBox:** rounded-box mesh rebuilt every frame from (w, d, h, radius, sag, wrinkle) – the mattress tiers and the big quilt.
- **Mattress timeline:** one global shape vector (4 tiers). Flat & wrinkled → refrain 1: **one clear step per HUFF** (0.32 → 2.45 high, back-ease overshoot on the 2nd frame of each cut) → "Still flat": sighs flat over 0.6 s → hourly: sagged → pops plump on every HUFF → flat on the floor → refrain 4: **grows tier by tier** (knee high / level with Ben's bed / above both beds / 4 tiers / giant) → refrain 5: whole tower +6.5 % per HUFF. The tiers step in like a soft wedding cake: tower-like but stable and soft.
- **Hose:** valve on the mattress → hose through both hands (polyline) → nozzle at the mouth; air bulge travels down the hose and a white puff pops at the valve on each HUFF.
- **POV hands:** two fists (knuckles, thumb, white cuff, green sleeve) on the hose in camera space, sleeves from the lower corners.
- **Hole + tape + wisp:** on top of the mattress while it is one tier, on the tower's front face later; tape flaps, drops off at "Still flat", gone at "Still not flat" (no wisp).
- Props: balloon wall (170 balloons, one mesh), balloon dumbbell, giant ring float + kiddie pool, bouncy castle (inflates, towers pop separately, snow caps in December), plain camera with flash, cookies + crumb, plush bear, pillows (the Dancer's is purple), backpacks, Jay's blue winter hat, "Z".

## Shot list (times from the real timeline)
| Beat | Time (s) | Shot | Action |
|---|---|---|---|
| hook | 0.00–0.69 | Low front, push-in | **Frame 0** (see above) |
| | 0.69–1.48 | CU Ben | Snug, smiling asleep, three pillows |
| | 1.48–2.05 | Top shot | Toby flat on the raisin mattress, deadpan |
| | 2.05–2.88 | ECU hole | Tape flapping, wisp |
| refrain1 | 2.88–3.86 | **5 cuts** | POV both hands, mattress jumps a step / low 3/4 side / CU puffed cheeks / POV (other angle) / wide: plump and tall |
| flat | 3.86–4.84 | 3/4 front | "Still flat": wisp, sighs flat with Toby on it, cousins asleep |
| | 4.84–6.23 | Side window, day | Determined Toby curls a balloon like a dumbbell; Dancer on the sidewalk |
| blew | 6.23–7.57 | Summer living room | Balloons to the ceiling, Toby's head pops up between them |
| | 7.57–8.65 | Backyard pool | Toby in the giant yellow ring float, arms crossed; Dancer behind the fence |
| | 8.65–9.19 | Jay's yard | Toby huffs into the flat castle's valve, Jay grins |
| | 9.19–10.02 | Low wide | Castle inflates behind Jay, towers pop, arm up |
| refrain2 | 10.02–11.0 | **5 cuts** | POV balloon grows a step / POV ring float grows / POV castle valve, first tower pops / CU cheeks + Jay shocked / wide: Jay bouncing |
| may | 11.0–12.24 | Wide | Same castle in the December snow, snow caps |
| | 12.24–13.58 | Medium | Jay (winter hat) and the Dancer bounce, snow puffs off the towers |
| hourly | 13.58–14.92 | Front door, snowy evening | Ben + Ruby with backpacks/pillows, Mom waves; Dancer dances in, pillow on his head |
| | 14.92–16.17 | Living room (locked cam, slight settle) | Cousins in beds, Toby on the mattress, clock + moon |
| refrain3 | 16.17–17.17 | **Locked camera, 5 cuts** | Each HUFF = one hour: moon moves, clock jumps 11→3, sagged → pops plump |
| eve | 17.17–17.84 | Warm medium | Yawn, cookies; cousins on their beds, Mom by the tree |
| | 17.84–19.0 | CU from above | Tucks in under his blanket, crumb on cheek, eyes close |
| floor | 19.0–19.60 | Top shot (dawn) | Flat like a blanket, eyes open, deadpan |
| | 19.60–20.40 | 3/4 | Ben laughs and points, Mom takes a photo (flash), Dancer in the hall |
| | 20.40–21.42 | High over the hole | "Still flat": last wisp, tape patch drops; Toby flat behind |
| habit | 21.42–22.32 | CU | Asleep, a Z floats up, then cheeks puff on their own |
| | 22.32–23.17 | Low | Ben peeks over the foot of his bed, curious |
| refrain4 | 23.17–24.17 | **5 cuts**, asleep | knee high / level with Ben's bed / above both beds (cousins wide-eyed) / CU sleep-huff / wide: giant tower |
| tall | 24.17–25.0 | Clock + window | Hands at three, moon, Dancer in the snow |
| | 25.0–26.37 | Low wide from the side | Tower vs. Ben's bed |
| | 26.37–26.97 | Ruby | Pokes her own mattress, looks up |
| tall | (26.37–26.97) | from the tower top | Ruby pokes her mattress, looks up at the camera, curious |
| climb | 26.97–28.23 | High | Ben climbs the left steps with his pillow, flops down next to Toby |
| | 28.23–29.06 | High (mirror) | Ruby climbs the right steps with her bear, settles |
| | 29.06–30.31 | Front wide | The Dancer moonwalks up the front steps in his sleep, lies down at the foot end with his own pillow |
| refrain5 | 30.31–31.31 | **5 cuts** | High corner: all four under one quilt / CU Ben / CU Ruby / high diagonal, tower rises / Dancer on his back + Ruby |
| cousin | –31.95 | (Dancer shot holds) | "He's not our cousin." – Ruby looks at him, curious |
| | 31.95–32.71 | CU Toby | Opens one eye, glances down, closes it |
| notflat | 32.71–33.07 | Mom at the hall door | Flash, then lowers the camera, impressed |
| | 33.07–33.91 | Steep diagonal medium | **Payoff:** tall tower, all four asleep side by side under one quilt |
| loop | 33.91–34.59 | High front over the tower | Everyone asleep on top |
| | 34.59–35.03 | CU Toby | Awake, deadpan, one small nod |
| | 35.03–36.05 | = frame 0 | Beds full, flat mattress, the hiss → loop |

## Safety / brand
The huffing is comic only (round cheeks, puff, deadpan face): no red/blue face, no dizziness, no gasping. Falling asleep is cozy (yawn, cookies, blanket) with the hose far away at the foot end. On the tower nobody lies on Toby or on anyone else (4.3 studs between torsos, arms tucked in), the quilt stops at the chest, faces are free. Climbing is one person per shot. Plain camera, no logos, no brands, no text in the world.

## QA (`engine3d/qa3d.py`)
Final runs: `--step 0.25` → `[qa3d] OK – no clipping, wall or missing-limb problems found.` and `--step 0.08333` (every 12-fps frame) → same OK.
Fixed earlier: Toby's arms vs. Ben's and Ruby's lying side by side (29–35 s) → arms tucked in and 4.3 spacing; Jay's arm vs. the Dancer on the snowy castle → wider apart; the Dancer vs. Ben at the arrival → the Dancer behind them in the middle.

## Known weaknesses
- The climb shots (27–29 s) read as "standing on the tower and settling" more than real climbing: the steps are narrow and the beat is short (0.8–1.2 s per person).
- Arrival: the kids have their backs to the camera, only Mom faces us.
- The payoff (33.1–33.9) shows the four faces from above. The tower's height reads from the shots before it (23.95, 25.6, 30.9), not from the payoff itself, because the ceiling limits the angle.
- The script's "Dancer at the foot end" became "side by side" (Director's call).
- POV fists are simple blocks (knuckles + thumb), but they are clearly two hands on the hose; the sleeves are big in the corners.
- The refrain-1 POV cuts 1 and 4 look alike (slightly different angle/roll).
- The hook ECU wisp is drawn as white streaks; it reads as air but is a bit "petal"-shaped.
- In the arrival the kids walk away from the camera toward the door (their faces are not visible).
