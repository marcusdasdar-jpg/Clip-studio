# Biggest Snowman – Animator notes (Agent 2) · v1.1 (8 Dec 2026, after the Director's 7.5/10 review)

## v1.1 fixes (Director review)
1. **Hook readability:** the toppled snowman now lies right beside Toby, front-right of him, on the free side of the caption. Its face-down head points toward the camera, with the carrot stuck in the snow. The top hat has rolled off next to it, and one stick arm sticks up (the inner arm is buried, so it never crosses Toby). The yard snowmen down the hill are scaled ×1.2, so their hats and carrots read.
2. **"The dent was Grandma." (32.54–33.86):** the lap-height close-up is replaced by a 3/4 medium shot from slightly above. The empty dent shows first, and Grandma (standing beside her snowman) steps and drops into it like an armchair on "Grandma.". Her smug face, her knitting, the dent rim and the middle ball behind her as a backrest are all visible, with Toby in the left foreground side-eyeing and nodding. There is no crotch-height framing anywhere in the clip.
3. **Colour world (this clip only; scene settings in `build()` / `apply_mood()`, no engine change):**
   - a warm, low sun (elevation ~23°, 5° angle) gives long shadows, tinted blue by a blue world fill
   - AgX "Punchy" look, day exposure +0.6 / interior +0.35
   - snow albedo slightly lower (#E6ECF5): warm-white lit snow against light-blue shadows
   - a weak camera key light (40)
   - saturated houses (blue, salmon, green, yellow, pink, orange; Grandma lavender #A57BE0) with warm amber windows (emit 2.2)
   - The interior set is now hidden outside the house (it showed as a floating box on the far horizon).
4. **22.3 s:** the wide is re-framed and Toby's belly thump sits fully in frame.
   **"Taller than Grandma's house" (34.66–36.67):** new angle from the left-front. The giant is on the left, and Grandma's lavender house (8 studs, flags, white roof) sits to its right at the height of the giant's base. Grandma (with cocoa, facing us) and Toby (looking up) stand left of centre, so they no longer block the house.
Shot boundaries are unchanged, so the statistics below still hold.

---
## v1 notes

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + the fixed cast from `engine3d/cast.py`). Script text unchanged.
Timeline (`--prepare`, Kokoro `am_puck`, paced): **42.46 s** = 40.96 s speech (119 words) + the **1.5 s word-less tail** (`"tail": 1.5`).
Refrains (first THUMP): **3.92 / 13.82 / 21.51 / 30.43 / 33.90**; each THUMP is 0.20 s apart.
**28 shots** (27 cuts). Earlier clips had 63–64. Scene: 712 objects (532 meshes, 7 lights). A draft still takes about 7–8 s.
**Engine changes: none.** Everything is in `scenes3d.py`. `blox.py`, `cast.py`, `studio3d.py`, `render3d.py` and `qa3d.py` are untouched.

## New camera direction – how it was applied
- **3 places, revisited.** **A** = the top of ONE snowy street on a hill (Toby's yard, the street, Jay's house mid-hill, Dad's car in the driveway). **B** = Grandma's yard at the bottom of the same street. **C** = Toby's house inside (kitchen | doorway | bathroom as one dollhouse set). The street is one continuous world with ground z = −0.13·x, so the drone shots can travel from A down the hill to B.
- **Player camera:** lens 20–26 (mostly 22–24), camera 1–3 studs above head height looking down, with the place and its people in frame. People face each other turned about 40 % toward the lens (`cheat()`), so faces read 3/4. Close-ups are used only for punchlines.
- **Travelling shots:** frame 0 slow push · a truck along Toby's yard · a drone after the snowball to Jay's door · a push in to the dent and a pull back for the bump · kitchen → bathroom in one move · a chase drone down the hill to the BONK · a crane up from the face-down head to the street · a slow drift while Grandma walks over and sits · a match-cut pull back · a tilt up the giant · a 4.2 s payoff drift.
- **Refrains:** they cut less than before, because one continuous POV with one visible pat per THUMP and a piece popping on reads better than 0.2 s cuts. R1 = 1 shot, R2 = 3 shots (freezer / tub / car), R3 = POV + wide, R4 = 1 shot, R5 = crane + low WOW.
- **Every place has its own people:** a townie next to the standing snowman in every yard (proud, patting, or sipping cocoa), a dog and kids on Saturday, Grandma knitting in her lawn chair. The Dancer is always in the background: in a yard, bumping Grandma's snowman, stepping out of the rolling balls' way (away from the lens), and dancing on the side of the giant's base. No stickers (none were needed; the overlay already says TIMBER).

## Shot statistics
| Measure | Value |
|---|---|
| Places | **3** (A top of street · B Grandma's yard · C house inside) |
| Cuts that stay in the same place | **21 of 27 = 78 %** (21 of 26 = 81 % without the loop whip). Place changes: Jay's window→Grandma, Grandma→kitchen, tub POV→car POV, car POV→kitchen, kitchen→car, loop whip |
| Median shot length outside the refrains | **1.65 s** (20 shots, mean 1.84 s, range 0.99–4.17 s) |
| Shots with 2+ people in frame | **16 of 27 = 59 %** (shots 1, 5, 6, 7, 12, 14, 15, 17, 18, 19, 20, 21, 23, 24, 25, 27) |
| Close-ups | 3 of 28 = 11 % (face-down head 2.7 s, the fresh dent 31.6 s, the bird on the hat 36.7 s) |

## Shot list (real times)
| # | Time (s) | Place | Beat | Shot |
|---|---|---|---|---|
| 1 | 0.00–2.71 | A | hook | **FRAME 0:** Toby big and deadpan (facing us through 2.05 s), his snowman lying beside him (balls, top hat rolled off, stick arms up). Down the hill: the row of standing snowmen with proud townies, and Grandma's yard at the far end. Overlay on the sky. Slow push. At 2.1 s he glances down at it. |
| 2 | 2.71–3.87 | A | hook | CU at snow level: the face-down head (one coal eye and the carrot stuck in the snow), Toby beside it looking down ("Mine lies down.") |
| 3 | 3.87–5.18 | A | refrain1 | POV, one shot: pat bottom (round) / middle on / head on / arms / belly pat → it tips over sideways, puff |
| 4 | 5.18–6.86 | A | falls | truck along Toby's yard: one leans more and more (Toby deadpan beside it) → another's round bottom ball rolls out, and the stack drops |
| 5 | 6.86–8.63 | A | falls | drone after a snowball down the street, across Jay's lawn, through his open front door; Jay on the porch with a mug, his head follows it in |
| 6 | 8.63–10.25 | A | carrot | through Jay's big window: a puddle and the wet top hat on the rug; Jay's mom lifts the framed CARROT onto the wall on "framed", Jay nods |
| 7 | 10.25–12.74 | B | dent | Grandma's yard: push in to the squat snowman → **CU of the seat-shaped DENT** (empty, blue-shadow hollow), Grandma smug with cocoa → pull back: the Dancer bumps it with his hip and bounces off (puff), and it does not move |
| 8 | 12.74–13.77 | C | train | kitchen: Toby opens the top freezer, cold mist rolls over his determined face, he cracks his knuckles |
| 9 | 13.77–14.17 | C | refrain2 | POV: the freezer snowman (pat, head on) |
| 10 | 14.17–14.57 | C | refrain2 | POV: the bathtub snowman (pat, head + hat on) |
| 11 | 14.57–14.96 | A | refrain2 | POV through the car window: the snowman buckled into Dad's passenger seat, one pat, Dad beside it |
| 12 | 14.96–17.30 | C | places | one move: Mom shocked, pointing at the freezer snowman next to the green bags → quick travel past the partition → Toby sitting on the tub edge, arms crossed, the tub snowman behind him |
| 13 | 17.30–18.38 | A | places | windshield 2-shot: the buckled snowman and Dad; Dad looks at it, then at us |
| 14 | 18.38–20.00 | A | turn | from the street: the car rolls out of the driveway at walking pace and turns; the snowman tips onto Dad's shoulder, and Dad keeps his hands down/on the wheel; Toby in his yard, deadpan |
| 15 | 20.00–21.46 | A | day | Snowman Saturday from Toby's yard: Toby rolls a huge ROUND ball toward us, every yard down the hill builds, there are kids and a dog on the sidewalk, and Grandma knits at the bottom |
| 16 | 21.46–22.26 | A | refrain3 | POV side-on, looking down the hill: bottom / middle / head / carrot, with the crowd watching |
| 17 | 22.26–23.40 | A | refrain3→rolled | wide: Toby's proud belly thump, the crowd claps; the ROUND bottom turns, rolls out, and the middle and head drop and roll after it; the crowd is shocked |
| 18 | 23.40–25.46 | A→B | rolled | chase drone down the hill after the three balls (two townies hop aside, the Dancer dances away toward the yards) → the camera settles on Grandma's yard: **BONK**, puff, her snowman does not move, Grandma keeps knitting |
| 19 | 25.46–27.82 | B | liesdown | ECU at snow level on the face-down head (frame-0 echo, now in Grandma's yard) → crane up: the whole street up the hill staring, mugs halfway to their mouths, Toby in front in the middle |
| 20 | 27.82–30.40 | B | sat | Grandma walks toward us from her chair (behind the ball) and SITS on Toby's round snowball, facing him; Toby `shocked` (slow drift) |
| 21 | 30.40–31.55 | B | refrain4 | **THE SECRET**, one shot: her bounce squashes the ball flat and a seat dent appears (puff) / she steps off, nods, and the middle goes on / head + hat / carrot / Toby's belly thump; it holds and he looks `sideeye` |
| 22 | 31.55–32.54 | B | flat | ECU: the fresh flat bottom with its dent ("Flat bottom.") |
| 23 | 32.54–33.86 | B | flat | 3/4 medium from slightly above on Grandma's own dent (empty) → she steps in and sits in it like an armchair on "Grandma." (smug face + dent + knitting); Toby in the left foreground side-eyes and nods (v1.1) |
| 24 | 33.86–34.66 | B | refrain5 | low heroic crane: Toby and Grandma sit on a car-sized ball together (THUMP 1 squashes it into a huge base with two dents) / middle up a plank / head / branch arms |
| 25 | 34.66–36.67 | B | refrain5→bigger | low WOW from the left-front: Toby's last belly thump (it does not move), a bird flies into the top hat, tilt up. The giant is on the left; **Grandma's lavender house is to its right at base height**; Grandma with cocoa faces us; the Dancer is on the side of the base (v1.1) |
| 26 | 36.67–37.99 | B | bigger | CU on top of the hat: the deadpan bird on a twig nest, and the twig drops into place on "moved in" |
| 27 | 37.99–42.16 | B | loop | **PAYOFF** (style-bible rule): Toby and Grandma on their backs making snow angels (imprints) at the giant's feet. The base has two dents, the Dancer dances on the base, Grandma's knitting is on her belly, Toby is deadpan, then `smug` in the tail. A slow drift down with a small roll. In the tail (~41.3 s) a twig drops from the hat onto Toby's beanie and he does not react. |
| 28 | 42.16–42.46 | A | loop | loop whip into frame 0 (last 0.3 s only) |

## Systems
- **SnowRig** (in `scenes3d.py`): a snowman of separate parts. The ROUND bottom ball (it rolls) has two variants. All other variants are lean, rolling tip + settle, lying face down, rolling along a path, pop-in stacking and SQUASH. In a squash the bottom flattens, the middle moves to the back, and a seat-shaped dent appears through a hidden Boolean cutter that transfers a blue-shadow snow material, so the hollow reads on a phone. Used for Toby's snowmen, Grandma's ugly squat one (crooked carrot, lopsided head, knitted beanie), the giant (two dents: big = Grandma, small = Toby), and the freezer, tub and car minis.
- The face-down head is tilted ~35° so one eye and the carrot stuck in the snow read (fully face-down looked like a plain ball).
- POV hands (closet-shove style, green sleeves) pat once per THUMP, with a snow puff each time. Cold mist comes out of the freezer.
- No state carries over between frames: everything is reset in `reset()` and derived from `t` (the `--dry` part starts pass).

## QA (final)
- `qa3d.py --step 0.25`: **OK – no clipping, wall or missing-limb problems found.** (v1.1 rerun: OK; every frame also OK)
- `qa3d.py --step 0.0833` (every frame): **OK.** Fixed along the way: crowd arm spacing; Jay's mom's reach; Grandma's walk past her snowman's stick arm; Toby's arms while Grandma is on the ball; and the car snowman's head on Dad's shoulder (seats spread apart, tip 14°, his near arm drops). Note that qa3d also checks snowman parts whose names end in `_head` / `_armL` / `_armR`, so a snowman's stick arms count as limbs.
- `render3d.py --dry`: **dry: all 8 part starts OK on a fresh scene · dry run OK: frame() ran on all 510 frames.**
- Stills: `out/stills/` (v1.1: all 62 re-rendered in the new look, including 0.0 / 0.5 / 1.0 / 1.5 / 2.0 and at least one per shot).

## Deviations from the `see` notes (script text untouched)
- Toby keeps his `Toby()` look (mustard beanie, green hoodie). The hook `see` says "red cap", but CLAUDE.md says never to change Toby.
- Refrains have fewer cuts than "five cuts" (see above), because one POV/one wide with a visible pat per THUMP was clearer.
- The restacked snowman in Grandma's yard has no stick arms (refrain 4 = middle, head, carrot, thump). Leaving them out also avoided arms through Grandma.
- Dad's car is a generic open-sided box car on the street set (no interior set). "First turn" = pulling out of the driveway.
- There is no hanging banner or pole bunting: the poles cluttered the foregrounds. Instead, small flag strings hang under every eave. No fence at Grandma's.

## Known weak spots (v1.1)
- Frame 0: the toppled head lies face down, so we see the carrot and the side of the head (one eye is only partly visible); the top hat and stick arm carry the read.
- The WOW shot: the house is clearly next to the giant but low in the frame, partly behind the two yard snowmen. Grandma in the left foreground is large.
- Jay's window (8.6–10.2 s): the carrot frame is small between Jay and his mom, and a snowy pine cuts the right edge.
- The refrain 3 POV (21.5–21.9 s) shows the hands high, waiting for the head that pops on at the 3rd THUMP.
- 15.4 s: Mom's face at the freezer is a little dark (interior, back-lit by the window).
- Snow-angel imprints are faint; the twig landing on Toby's beanie in the tail is small.
