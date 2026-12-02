# Closet Shove – Animator notes (Agent 2) · v1 (2 Dec 2026)

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + the fixed cast from `engine3d/cast.py`).
Timeline: `build/timeline.json`, **41.27 s** (paced Puck, 122 words, last word ends 39.4 s + a word-less **1.5 s tail**, `"tail": 1.5` in script.json).
The spoken words are unchanged. Only `see` fields were updated to match what was built (hook, drums, inside, lives, fell, loop).
**64 cuts** (avg 0.64 s; **0.92 s outside the refrains**; longest shot 1.49 s at 36.2 s, the coat handover). Each refrain has 5 cuts, one per SHOVE.
Scene: 484 objects (386 meshes, 19 lights). Draft still ≈ 8–10 s.

**Engine changes (additive only):** one new face `sideeye` (both pupils slid to one side, flat brows, line mouth) in `engine3d/faces.py`
(new eye kind `side`) + `EXPRESSIONS` in `engine3d/blox.py`; new PNG `engine3d/faces/sideeye.png`. The 20 old PNGs are byte-identical. `studio3d.py` is untouched.

## The first 2 seconds (designed first)
- **Frame 0 (mute test):** a warm, golden Christmas hallway. Toby stands deadpan in the foreground with his face in the middle of the frame (clear of the overlay and the captions), holding **a big pile of laundry on his way to the closet**.
  Behind him: the white closet door with garland and a **sock already sticking out**. On the right: Mom sweeps with a broom, happy, next to sneakers, a pizza box and pillows. On the left: the hall table with **Aunt Pam's red present** (gold bow, PAM tag, lit by the table lamp).
  The overlay "ONE CLOSET. WHOLE HOUSE." sits on the wall and ceiling. Slow push-in.
- 0.8 s CU Mom sweeping (happy) · 1.8 s **CU the present, PAM readable** · 2.4 s CU Toby; on "shove" his eyes slide to the door (`sideeye`) and the door creaks open.

## Moodboard
1. **Chosen – "Golden Christmas hallway":** house Roblox look. Warm cream walls, green wainscot, red runner, garlands, a small lit tree, a table lamp, and a camera key light so faces always read. The closet is warm inside: a ceiling bulb, and later the Dancer's lamp. The only blue is the snowy evening outside the front door. No dark shots.
2. Rejected – a living-room set for "drums": it would break the one-closet idea. The drums beat plays in the hallway, with the drumstick in the closet door behind them.
3. Rejected – Dad as an extra cleaner: he would appear only in the hook and the ending, so he was cut. Mom carries "my family cleans".

## Systems (all in `scenes3d.py`)
- **ClosetDoor:** a slab mesh (14×22 grid) is reshaped every frame, so the **bulge** grows one step per SHOVE: refrain 1 flat, refrain 2 0.15→0.6, refrain 3 →1.32, refrain 4 →1.75. "Clicks shut" goes back to 0.42, and the loop goes back to flat.
  The four panel grooves are drawn in the material from object x/z, so they follow the bulge. There is a wobble after each slam, a brass knob that can **jiggle** (with white motion marks), and **creak marks** at the hinges.
  Things poke out of the gap: the sock (hook), the drumstick (it taps once on "do"), pillow + sleeve + box corner (door beat), the sled runner (refrain 4 → turn), and the red coat sleeve (loop).
  A **light strip + the Dancer's neon-green shoes** glow under the door from the moment he moves in.
- **Slam FX:** camera jolt + a puff of dust and confetti from the latch seam on every SLAM.
- **POV push hands:** palms facing away from the camera, fingers up, white cuffs, green sleeves from the lower corners. Refrain 5 uses one reaching arm.
- Closet contents appear in order: coats + boxes → laundry/sneakers/pizza/pillow + the present (on top of the box stack) → laundry basket, homework and the **red drum set** (no brand) → the Dancer's corner (rug, lamp, framed picture, purple pillow) → suitcase, backpack, sled, fruitcake tin, gift bag.
- New figure **Aunt Pam:** berry sweater, curly ginger hair, pearls, and a long red coat over her forearm. Faces: happy / shocked / love / wink. Ben and Ruby wear the air-mattress looks plus winter beanies, at scale 0.82, so four faces fit in one group shot.

## The door – different every time
hook: sock · refrain 1: five slams, then flat and neat · refrain 2: starts to bow, drumstick · door: creaks open by itself, pillow/sleeve/box squeeze out · refrain 3: bulges like a pillow, Toby's shoulder, then the Dancer dances in himself → SLAM, neon shoes under the door · inside: seen through the gap from inside · refrain 4: round, sled runner, jiggling knob · coat: Pam's hand on the jiggling knob, creak · turn/refrain 5: open a hand's width, arm inside · fell: present out, clicks shut, clean floor · loop: the family's backs, red sleeve, neon shoes.

## Shot list (real times)
| Beat | Time (s) | Shots |
|---|---|---|
| hook | 0.00–3.70 | frame 0 (push-in) · CU Mom sweeping · CU present (PAM) · CU Toby, side-eye, door creaks |
| refrain1 | 3.70–4.70 | POV both hands: laundry / sneakers / pizza box / **present (3 frames)** / pillow, each followed by a SLAM |
| sight | 4.70–5.81 | Mom walks in, impressed · flat neat door · Toby dusts his hands |
| shoved | 5.81–9.04 | bedroom: basket (Dancer in the snow outside the window) · desk: scoops the homework · reverse from the closet: rolls the red drum set on a dolly |
| refrain2 | 9.04–10.05 | POV: basket / homework (sheets flutter) / bass drum / cymbal / stool; the door bows a step per slam |
| drums | 10.05–12.40 | Mom curious + Toby deadpan, drumstick behind them · the drumstick taps by itself |
| door | 12.40–15.24 | door creaks open by itself · low insert: pillow + sleeve squeeze out · Toby turns, lowers his shoulder (determined) |
| refrain3 | 15.24–16.40 | grazing side: shoulder slam, bulge · knob jiggle · low 3/4 of the pillow bulge · low: sleeve pulled in · the Dancer dances in himself → SLAM + neon shoes |
| inside | 16.40–19.74 | POV through the gap: wall of puffy coats · inside: box stack + present + drum set · the Dancer under his lamp |
| lives | 19.74–21.00 | CU the Dancer, happy, picture behind · from the hall: Toby deadpan pushes the door almost shut |
| bags | 21.00–23.38 | front door opens to the snowy evening, Aunt Pam steps in · line-up of Ben / Pam / Ruby with bags |
| refrain4 | 23.38–24.39 | POV: suitcase (Pam surprised) / backpack (Ben) / sled (Ruby blinks) / tin (Ruby) / gift bag (Ben); slam, runner, jiggling knob |
| coat | 24.39–26.86 | CU Aunt Pam smiling, walking to the closet · her hand reaches the jiggling knob, Toby side-eye |
| gone | 26.86–28.52 | the empty table, only the gold ribbon curl · CU Mom gasps (shocked) |
| looked | 28.52–30.00 | Mom, Pam, Ben, Ruby turn and stare (four faces) · CU Toby deadpan |
| turn | 30.00–31.81 | CU Toby, one small nod · hand on the bulging door, opens it a hand's width |
| refrain5 | 31.81–32.98 | POV arm inside: coats / drum set (cymbal shakes) / sled / the Dancer steps aside and smiles / the gold bow · cut-in: family holds its breath (`puff` cheeks) |
| fell | 32.98–34.90 | the present comes out, click · low floor: perfectly clean · Mom: shocked → happy |
| hug | 34.90–37.70 | Aunt Pam's side hug (love), present in Toby's hands · she hands him her red coat (wink), Toby takes it |
| loop | 37.70–41.27 | coat in, SLAM, Mom + Toby lean on the door · **PAYOFF** diagonal line-up → front line-up of all five, arms crossed, deadpan · tail: push-in on Toby (side-eye) · **only the last 0.3 s:** whip into frame 0 |

## QA (`engine3d/qa3d.py`)
- `--step 0.25`: **OK – no clipping, wall or missing-limb problems found.**
- `--step 0.0833` (every frame): **OK.** First run: 29 spans (crowd arms, the Dancer's arms in the doorway, the hug/handover, the line-ups). All of them were fixed with spacing (≥ 3.75 between adults side by side, staggered rows), crossed arms, narrower poses, and the cousins at scale 0.82.
- `render3d.py --dry`: **dry run OK: frame() ran on all 496 frames.**

## Known weak spots
- The refrain 3 inserts (knob, low pillow bulge) and the refrain 5 POV cuts are busy; at 2 frames each they read as energy more than as details.
- 13.3 s (pillow/sleeve squeezing out) is a weak insert. In 31.3 s ("Out of sight.") Toby is partly behind the small tree.
- "Ben and Ruby cheer" is cut from "Nothing fell." (they did not fit in frame without being cut by the edge). Mom's reaction carries the beat.
- The "now." caption stays on screen about 1.2 s into the tail (studio3d caption rule).
- The pizza box and the laundry basket are plain shapes. The hall table is small in the frame-0 composition (the present gets its own CU at 1.8 s).
