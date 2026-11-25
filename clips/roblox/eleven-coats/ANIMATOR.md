# Eleven Coats – Animator notes (Agent 2) · v1

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + fixed cast from `engine3d/cast.py`, no engine changes). Timeline: `build/timeline.json`
(**42.90 s, 17 beats**, paced voice). **52 camera setups.** Outside the refrains a cut lands every **~1.1 s** on average (32 shots). The longest
shot is the hook wide (1.76 s, continuous push). Each PUFF refrain = 5 cuts, one per PUFF. Captions sit at y≈1290/1920; faces stay in the upper 25–55 %.
Scene: **600 objects** (461 meshes, 26 lights). Draft still ≈ 8–9 s/frame locally (res 40 %, 4 samples, 2 cores) plus ≈ 45 s one-off build.

## The first 2 seconds (designed first)
- **Frame 0 = the whole premise without sound:** cold blue school morning, frosty lawn. On the left a bunch of kids in **T-shirts** (bare arms,
  little breath clouds, some hugging themselves) with the Dancer among them. On the right **Toby as a giant pink puffer stack**: 10 coat layers,
  a **rainbow tower of collar rings** for a neck, arms pushed out sideways, the orange sleeping-bag hem at his ankles and the **mustard beanie on top**.
  Overlay "I WEAR ELEVEN COATS" sits over the school roof (top 20 % kept free).
- Motion from 0.0: slow push-in, kids fidget and shiver, Toby breathes steam, the Dancer dances.
- 1.76 s ("I wear eleven"): cut to a push-in on Toby. On "eleven" his outer coat **puffs** (pop + squash) and he gives a tiny smug blink.

## Moodboard (words)
1. **Chosen – "Toy-box winter":** the house Roblox look (blocky R6 figures, glossy plastic, soft area light), cold blue/peach dawn sky, frosty grass
   (green with pale ice-blue patches, **no snow anywhere**), coats as glossy **puffer bands** in candy colours. Warm interior (cream walls, wood floor,
   orange lamp) vs. cold outside. Night party = navy sky, string lights, warm heater glow, then a blue "freeze" grade when the heater dies, warm again at the end.
2. Rejected – flat pastel diorama (less contrast for the coat colours).
3. Rejected – grey realistic winter (fights the "never cold / colourful" payoff).

## The coat system (new in this clip, lives in `scenes3d.py`)
- `Coats(blox, layers)` adds puffer layers to any figure: body = stack of squashed ellipsoids (= puffer bands), two puffy sleeves, a collar ring.
  `apply(n, pop_u, inflate)` is called after posing every frame: shows the outer layer, stacks **all collar rings** under the head (rainbow neck,
  the head rides on top so the **beanie is always visible**), pushes shoulders out, forces the arms outward, spreads the legs.
- Toby: 11 layers. 1 red · 2 sky blue · **3 the quilted sleeping bag with sleeves (to the ankles, its orange hem stays visible under every later coat)**
  · 4 yellow · 5 white · 6 green · 7 purple · 8 lime · 9 cyan · 10 pink · **11 a full royal-blue BALL** (smooth sphere with quilting seams + a zip line).
- Every PUFF = new layer pops on (overshoot scale + hip squash + a burst of white down feathers). Event list `D["tev"]` drives it.
  Refrain 4 runs backwards: each PUFF one layer comes off and **flies as a loose coat** to a friend, who pops into it on the catch.
- Coat → friend: 11 → Dancer (the puffiest), 10 → t0, 9 → Jay, 8 → t1, 7 → t2 (refrain 4) · 6 → t3, 5 → t4, 4 → t5, 3 (sleeping bag) → t6, 2 → t7 (unzip). Toby keeps coat 1.

## Cast + sets
- **Toby** (hero): hoodie → 1 → 5 coats (refrain 1, a new morning restarts the routine) → 3 → 8 → ball → back to one red coat. Deadpan throughout,
  determined in training, worried CU when he can't get any rounder, smug blink on "eleven", tiny smile at "cool".
- **Jay**: long-sleeved orange shirt, no coat; arms crossed + shivering at school; frosty cap with icicles at the party; zips the cyan coat to the chin at "cool".
- **Dancer**: dances in every set (school steps, outside the hallway window / in Mom's kitchen, at the bus stop, in the backyard).
  From refrain 4 on he wears the ball coat (the puffiest) and **keeps dancing in it**; at "He never stopped" everyone else stands still and watches him.
- **Mom** (generic): rust sweater, bun, mug, in the kitchen doorway.
- 9 townies in **T-shirts** (bare arms) at school; party hats in the backyard; the same kids ride the bus and all wear puffy coats in the loop.
- Sets: **H** home hallway (coat rack with the 11 coats hanging — they leave the hooks as Toby puts them on; big ball-coat on its own hook right of the window;
  side table with a red stopwatch; window to the street; kitchen doorway) · **B** bus stop at dawn (frost, shelter, blank sign, generic yellow bus with open
  side windows, seats, folding door, NO text/brand) · **S** school front (brick, steps, SCHOOL sign) · **Y** Jay's backyard at night (fence, string lights,
  deck, snack table, speaker, a generic **patio heater with a glowing grill — no open flame**).

## Shot list (v1)
| Beat | Time (s) | Shot | Action / faces |
|---|---|---|---|
| hook | 0.00–1.76 | Wide school front, slow push | T-shirt kids left (shivering, steam), Dancer behind; Toby = pink 10-coat stack right, rainbow neck, beanie |
| | 1.76–2.79 | Push-in on Toby | On "eleven" the coat puffs, smug blink |
| refrain1 | 2.77–4.56 | **POV ×5**, one cut per PUFF | Looking down at my own arms/feet in the hallway: sleeves pop fatter and change colour each PUFF (coats 1→5), down feathers burst, coat flies off the rack |
| jay1 | 4.56–6.04 | Medium on Jay | Arms crossed, shivering, steam; head shake on "not cool" |
| | 6.04–7.42 | CU Toby (white, 5 coats) | Calm, steam breath; small nod on "never cold" (determined) |
| train | 7.42–8.79 | Wide hallway at dawn | New morning: Toby in the hoodie doing arm-circle warm-ups, full coat rack, stopwatch, Dancer outside the window |
| | 8.79–9.89 | Medium, front-left | "A coat" red pops on, "a coat on my coat" blue pops on (coats fly off the rack) |
| | 9.89–11.59 | Low 3/4, roll | Rolled sleeping bag drops in on "bag" (no arms = caterpillar), arms burst out with sleeves on "sleeves" |
| refrain2 | 11.51–13.29 | **5 cuts**: POV / front / POV / low wide / front push | Coats 4→8, visibly rounder every PUFF |
| mom | 13.29–14.85 | OTS from behind Toby (lime, 8 coats) | Mom in the kitchen doorway with a mug nods on "warm"; Dancer grooving in the kitchen behind her |
| | 14.85–15.95 | CU Toby | Tiny nod on "right" (deadpan) |
| round | 15.95–16.88 | **Mirror shot** (wooden mirror frame on the edges) | "rounder": cyan coat 9 pops |
| | 16.88–17.67 | Same mirror, jump cut | "rounder": pink coat 10 pops |
| | 17.67–18.43 | Same mirror, jump cut | "a ball": pink coat inflates round (determined) |
| refrain3 | 18.33–20.10 | **5 cuts**: POV / CU (worried) / floor-level low / wide with Mom shocked in the doorway / wide | Puffs 1–4 inflate further; **5th PUFF = pop into the blue BALL**, big feather burst + shake |
| bus | 20.10–21.05 | Wide bus stop at dawn | Toby-ball waddles to the open bus door; kids in the windows; Dancer at the stop |
| | 21.05–22.55 | Inside the bus, at the door | Toby wedged in the door (squashed, leaning in, face poking inside), deadpan → determined; bump on "door" |
| roll | 22.55–23.69 | Wide | Doors shut, Toby pops back onto the sidewalk, the bus drives off |
| | 23.69–24.83 | Side tracking shot | Toby **rolls along the SIDEWALK** (head goes round), bus already gone |
| | 24.83–25.83 | Tracking, bus alongside | Jay at the bus window: **facepalm** on "Not cool"; Toby rolling in the foreground |
| party | 25.83–27.48 | Crane down over Jay's backyard | Night party, string lights, T-shirt kids dancing (party hats), Dancer, heater glowing; Toby-ball in the middle |
| | 27.48–28.75 | Heater CU | Grill flickers and **dies on "died"** (glow off, little grey smoke puffs) |
| froze | 28.75–29.86 | CU Jay | Frost grows on his cap + icicles, arms crossed, shocked → crying, steam |
| | 29.86–30.54 | Lateral pan | Everybody shivering in T-shirts (blue cold grade) |
| | 30.54–31.51 | Wide push-in | Toby-ball in the middle, warm glow on him, kids turn to stare on "except me" |
| refrain4 | 31.46–33.24 | **5 cuts**: front / POV / high reverse / friend CU / low front | One coat OFF per PUFF, flying to a friend (ball coat → Dancer, pink → t0, cyan → Jay, lime → t1, purple → t2); Toby thinner each hit |
| share | 33.24–34.26 | Medium on Toby | "I unzipped": coats 6→2 fan out in a burst of feathers, Toby back to one red coat + beanie |
| | 34.26–35.27 | Lateral pan | Friends zipping up their new puffy coats (sleeping bag included) |
| | 35.27–36.19 | Wide crane | Everyone in colourful puffy coats, warm grade back |
| dancer | 36.19–37.02 | Medium on the Dancer | In the blue ball coat (the puffiest), dancing, sunglasses |
| | 37.02–38.13 | Push-in | Pop/bounce on "puffiest", still dancing |
| | 38.13–39.32 | Slow orbit, wide | **"He never stopped."** Everybody else stands still and watches; he keeps dancing in the ball coat |
| cool | 39.32–39.99 | Medium on Jay | Zips the cyan coat up to the chin (hand + zipper pull, collar rises) |
| | 39.99–41.04 | Two-shot Jay + Toby | Jay turns and points: "cool"; Toby's tiny smile |
| loop | 41.04–41.52 | High wide school front | Monday: every kid in a puffy coat, Dancer in the ball coat, Jay in cyan; Toby in one red coat |
| | 41.52–42.90 | Push into the hook framing | Same lens/position as frame 0 → cuts back into the hook (coats ↔ T-shirts) |

## Motion rules used
- Everyone in shot moves: Dancer loop, crowd dancing at amt 0.7, idle breathing/drift, shivering jitter in the cold, steam breath.
- Every shot has a push/drift + small shake; PUFF cuts add a camera bump. Cuts land on words via `S.wt(...)` and each PUFF via the refrain word times.

## Notes for the Director
- Every line is filmable as written; no script changes.
- "He never stopped." reads on screen: everyone else stands still, the Dancer keeps dancing in the ball coat during a slow orbit.
- Refrain 1 is a POV of my own fattening sleeves; the sleeping bag shows up as sleeve colour 3 there (the refrain restarts each morning in `train`).
- No engine changes. Found (not fixed, not used): `blox.folding_table()` sets the joined mesh's location to 0 after `join()`, which shifts the table
  down by its height; this clip builds its own table with `table()` instead.

## Preview stills
`out/stills/t*.png` (captioned): 76 stills from 0.0 to 42.85 s, including 0.0/0.5/1.0/1.5/2.0/2.5 and at least one inside every shot.
