# School Christmas – Animator notes (Agent 2) · v1 (9 Dec 2026)

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + the fixed cast from `engine3d/cast.py`). The script text is untouched, and `script.json` is unchanged; see "Voice" below.
Timeline (`--prepare`, 9 Dec, new anime refrain voice): **40.84 s** = 39.64 s speech (124 words) + the **1.2 s wordless tail** (`"tail": 1.2`).
ME refrains start at **3.47 / 11.79 / 18.72 / 27.17 / 36.95 s**, with the MEs 0.185 s apart (about 0.93 s for five).
**39 shots.** The scene has 1,000 objects (690 meshes, 35 lights), mostly the cast: 4 leads, 20 townies and 8 choir kids, re-used across the three sets.
**Engine changes: none.** Everything is in `scenes3d.py`. `blox.py`, `cast.py`, `studio3d.py`, `render3d.py`, `qa3d.py` and `tts_paced.py` are untouched.

## Voice / listen check
- First `--prepare` (old pitched Puck refrain): each ME was voiced for only 0.10 s. That is the shortest hit so far (THUMP was 0.13 s) and was at risk of sounding like a blip, so I added `"refrain_speed": 1.4`, which gave 0.15 s voiced per ME.
- On 9 Dec, `tts_paced.py` switched to the anime refrain (jf_alpha, ミー, stretched to ~0.19 s per word), and that mode ignores `refrain_speed`. I **removed the key again**, so `script.json` is byte-for-byte as approved. After a fresh `--prepare`, each ME is voiced for 0.155–0.20 s: clearly spoken, not a blip.
- Every ME has at least one rendered 12-fps frame with its hand fully up inside its own shot. The first frame of each cut catches the hand mid-shoot (checked for all 25 MEs against the new word times).

## Camera direction – how it was applied
- **3 places, revisited.**
  - **A = the school hallway:** lockers, paper chains, the WINTER SHOW gym doors at the far end.
  - **B = the gym/stage:** red curtains, choir risers, the big tree, a catwalk with the snow machine, folding chairs. Two moods: decorating by day and the show at night. The night is warm stage light and a blue backdrop, never black.
  - **C = the classroom** (spelling test).
- **Player camera:** lens 21–26, the camera 1–3 studs above head height, looking down, with the place and its people in frame. People face each other but are "cheated" ~35–60 % toward the lens, so faces read 3/4. Close-ups are kept to punchlines: R1 ME 4–5, R2 ME 5, R4 ME 5 and "Click."
- **Travelling shots:** a slow push in frame 0 · one travel from Jay at the mic to the choir · "helped" follows Toby to the tree · one slow push through Tangled → Frosted → Wrapped · Mon → Tue as one shot (the label flips) · one push from the spelling test to palm #3 · a crane on the Friday wide · a tilt up the cable to the machine · the role swap as one 2.4 s shot · the payoff drift through the line and the tail.
- **Refrain = the pick-me hand.** One hand shoots up per ME (with a slight stretch, so it clears the head):
  - **R1** pumps in a 2-shot, then a close-up beside Miss Gladys' clipboard.
  - **R2** shows a hand at every decorating task: between two kids, out of the tree, through the step-ladder.
  - **R3** is a match-cut montage of the week: same framing on Toby, new place per ME (bell crowd / locker / lunch tray / spelling test / gym doors). The red bow from "Wrapped" stays on his beanie.
  - **R4**: only Toby's hand goes up (he climbs onto a folding chair; both hands on ME 4), and Gladys smiles on ME 5.
  - **R5 THE FLIP:** Jay / the whole choir / the parents / the Dancer → the payoff sea of hands, with Toby's hands DOWN around the button.
- **Plant + payoff:** the big red button (yellow box, red dome) sits on the snow-machine cart in **frame 0**, right beside Toby.
  - In "not yet" #1 Gladys' eyes flick to it.
  - It sits on the gym cart, goes over her head on Friday, into Toby's hands on "Mine.", and gets pressed on "Click."
  - The cable always runs to the machine on the catwalk.
- **Payoff rule:** the last beat is the payoff picture. A high wide in the falling fake snow shows every hand raised toward Toby, who stands front and centre hugging the box, deadpan, with Miss Gladys smiling. It holds through the 1.2 s tail, in which Toby raises HER flat "not yet" palm at the gym. The loop whip to frame 0 comes only in the last 0.3 s.
- **Dancer (stilbibel 9 Dec: only where the script gives him a role):** he appears only in "The dancing guy, the spotlight." (alone in a spotlight cone), "He's not in the show." (dancing on while Gladys shakes her head) and R5 ME 4 (his hand in the arm-pump move). He is in no other shot.
- **Look:** rich colours and warm practicals: lit hallway panels, string lights, the lit tree, warm stage spots, a blue backdrop wash, AgX Punchy. There are no washed-out whites, and the fake snow volume starts in front of the camera, so no giant flakes sit in the lens.

## Shot statistics (measured: heads projected into frame at mid-shot)
| Measure | Value |
|---|---|
| Places | **3** (A hallway · B gym/stage · C classroom) |
| Cuts that stay in the same place | **31 of 38 = 82 %**. Place changes: notyet1 → jobs (A → B), under the tree → R3 (B → A), R3 ME 3 → ME 4 → ME 5 (A → C → A, the week montage), Tue → spelling test (A → C), spelling → Friday (C → B), loop whip (B → A) |
| Median shot length outside the refrains | **1.57 s** (21 shots, mean 1.67 s, range 0.67–2.90 s) |
| Shots with 2+ people in frame | **35 of 39 = 90 %** (any figure). Counting only the named cast (Toby / Gladys / Jay / Dancer): **20 of 39 = 51 %** |
| Close-ups | **4 of 39 = 10 %** (R1 ME 4–5 at the clipboard, R2 ME 5 through the ladder, R4 ME 5 Gladys smiles, "Click.") |

## Shot list (real times)
| # | Time (s) | Place | Beat | Shot |
|---|---|---|---|---|
| 1 | 0.00–2.30 | A | hook | **FRAME 0:** busy hallway; Toby big, centre, ONE hand up, empty hands; Gladys (ugly sweater, clipboard) beside him; the cart with the snow machine + **BIG RED BUTTON** in the left foreground; kids carry a ladder, a light box and a candy cane, and choir kids ring bells. Overlay on the free top area. Slow push |
| 2 | 2.30–3.42 | A | hook | "I have no job.": medium on Toby, hand still up; two kids pass a box of lights behind his raised hand |
| 3 | 3.42–3.98 | A | refrain1 | ME 1–3: 2-shot, Gladys reads the jobs; Toby's hand pumps up on every ME (punch-in per ME) |
| 4 | 3.98–4.54 | A | refrain1 | ME 4–5: close on Gladys (clipboard, round glasses, sideeye); Toby's hand shoots up beside her |
| 5 | 4.54–6.28 | A | notyet1 | the cart + red button in the foreground: her eyes flick to the button, the flat palm, Toby's hand goes down |
| 6 | 6.28–8.88 | B | jobs | gym (day): one travel from Jay at the plain mic to the choir ringing bells; Toby + Gladys watch from the floor; kids decorate |
| 7 | 8.88–10.59 | B | jobs | "the dancing guy, the spotlight": the Dancer alone in a spotlight cone; the snow machine on the catwalk |
| 8 | 10.59–11.78 | B | show | Gladys at the stage edge runs her pen down the list and shakes her head; the Dancer dances on in the spotlight |
| 9 | 11.78–12.12 | B | refrain2 | ME 1–2: Gladys hands the lights to one kid and the cookie tray to another; Toby's hand shoots up each time |
| 10 | 12.12–12.48 | B | refrain2 | ME 3–4: the star goes up the step-ladder; Toby's hand shoots up out of the tree |
| 11 | 12.48–12.85 | B | refrain2 | ME 5: close-up through the step-ladder rungs, deadpan |
| 12 | 12.85–14.98 | B | helped | flat palm #2 → Toby (determined) picks up the leftover lights and marches to the tree (camera follows) |
| 13 | 14.98–17.30 | B | tree | one push: lit light strings pin his arms → frosting squirt (frosting + cookie on his face) → red paper wraps him to the neck, bow on top |
| 14 | 17.30–18.72 | B | tree | wide: Toby is a present under the tree (face + one hand out); kids place gifts around him |
| 15–19 | 18.72–19.79 | A/A/A/C/A | refrain3 | match cuts (same framing, new place per ME): bell crowd · locker · lunch tray · spelling test · gym doors (red bow on the beanie) |
| 20 | 19.79–21.36 | A | asked | at his locker: Gladys walks past with the palm (label MON) → walks back past with the palm (label TUE), one shot |
| 21 | 21.36–23.92 | C | asked | classroom from the front corner: heads down, hand up; Gladys turns from the board → palm #3 (push in), hand down (label WED) |
| 22 | 23.92–25.14 | B | friday | SHOW NIGHT wide from the back (crane): full chairs, lit tree, choir, Jay; Toby alone at side stage (label FRI) |
| 23 | 25.14–27.15 | B | friday | side stage, low: Gladys lifts the red button box over her head, cable up to the machine; Toby looks up |
| 24 | 27.15–27.68 | B | refrain4 | ME 1–3: Toby's hand shoots up, then he is up on a folding chair, pumping; nobody else raises a hand |
| 25 | 27.68–27.87 | B | refrain4 | ME 4: BOTH hands, one eye bigger |
| 26 | 27.87–28.54 | B | refrain4 | ME 5: close on Gladys (box over her head): his hand shoots up beside her and she SMILES for the first time |
| 27 | 28.54–29.37 | B | mine | "The snow machine.": tilt up from the box along the cable to the machine on the catwalk |
| 28 | 29.37–30.32 | B | mine | "Mine.": she puts the box into his hands; he looks down at it; a sparkle on the dome |
| 29 | 30.32–32.74 | B | now | side stage, choir + Jay mid-song behind: she leans in and points up ("now") → ROLE SWAP: Toby raises her flat palm at her, she blinks (curious) |
| 30 | 32.74–33.41 | B | click | "Last note.": Jay holds the note (eyes shut, mouth wide), choir bells up |
| 31 | 33.41–34.27 | B | click | "Click.": close from the front: box in his hands, deadpan face above; his thumb presses the dome (flash ring) |
| 32 | 34.27–35.67 | B | click | WOW wide from the back: the machine puffs, fake snow over the choir, Jay, the tree and every parent, who look up (shocked → happy) |
| 33 | 35.67–36.91 | B | nextyear | front and centre in the snow: Gladys raises her arm to the gym, Toby holds the box |
| 34–37 | 36.91–37.65 | B | refrain5 | THE FLIP: Jay's hand · the whole choir's hands · the parents' hands · the Dancer's hand (arm-pump) |
| 38 | 37.65–40.54 | B | refrain5 → loop | ME 5 → **PAYOFF**: high wide, a sea of raised hands in the falling snow toward Toby (centre, hugging the box, hands down, deadpan), Gladys smiling; held through the line and the tail. In the tail Toby raises the "not yet" palm at the gym |
| 39 | 40.54–40.84 | A | loop | loop whip into frame 0 (last 0.3 s) |

## Systems (all in `scenes3d.py`)
- **`hand_up` / `shoot` / `pump`:** the ME hand.
  - `shoot` gives a 0.085 s rise with a small overshoot, 0.03 s before the word.
  - `pump`: a hand already up dips and re-shoots on each ME.
  - `lateral=True` swings the arm up sideways, used where a person stands in front of him, so the arm never sweeps through them.
  - The raised arm stretches ~14 % so the hand clears the head (R6 arms only reach the top of the head).
- **`frame()` runs every shot twice from a FIXED camera start.** People "cheat" toward the shot's own camera: pass 2 sees the camera that pass 1 set. That makes each frame deterministic and independent of earlier frames (the CI part starts pass).
- **Props:**
  - the red button box (the dome presses) and two snow machines (cart / catwalk)
  - a dynamic cable to the catwalk drop
  - the clipboard, flat-palm gesture and handbells
  - light box, ladder, step-ladder, candy cane, tinsel, cookie tray + frosting bag + squirt, wrapping roll, star, gifts, lunch trays, folding chair
  - Toby's tangle / frosting / cookie / wrap / bow
  - day labels MON / TUE / WED / FRI (white blocky 3D text on the camera, our own look)
  - a spotlight cone, a click flash, a nozzle plume, and big-flake `SnowFX`
- **Miss Gladys:** a generic teacher Blox (tan skin, grey bun, round glasses, pearls, red ugly sweater with a white band, green dots and a little tree). No real person.
- **Sets:**
  - The folding-chair rows only show on show night; in the day the chairs are stacked by the wall, so the decorating floor is clear.
  - Side stage is the open floor by the stage-right wall, clear of the audience, so cameras there never sit inside anybody.

## QA (final, 9 Dec, new timeline)
- `qa3d.py --step 0.25`: **OK – no clipping, wall or missing-limb problems found.**
- `qa3d.py --step 0.0833` (every frame): **OK – no clipping, wall or missing-limb problems found.**
- `render3d.py --dry`: **dry: all 8 part starts OK on a fresh scene · dry run OK: frame() ran on all 491 frames.**
- Fixed along the way:
  - the hallway kids now walk in separate lanes, away from the lockers
  - the ladder pair no longer walks through the walls
  - more spacing between Gladys and Toby (clipboard / palm / hand-over / role swap)
  - the two choir rows are 5 studs apart (bell arms reached into the front row)
  - neighbouring parents all raise the same-side hand
  - lateral arm swings in R1 ME 4–5, "helped", R4 ME 5 and "next year"
- Stills: `clips/roblox/school-christmas/out/stills/` (45 captioned stills: 0.0 / 0.5 / 1.0 / 1.5 / 2.0 and at least one inside every shot).

## Deviations from the `see` notes (script text untouched)
- **Dancer:** cut from the hallway, the tree, the WOW and the payoff/tail (stilbibel 9 Dec). He stays only where the script names him: the spotlight line, "He's not in the show." and R5 ME 4.
- **Refrains:** fewer cuts than "five cuts" in R1 (2 shots), R2 (3) and R4 (3). Pumps in one shot read better at 0.185 s per ME than 2-frame cuts. R3 and R5 keep one shot per ME.
- **R3:** "lunch line" is a lunch tray in his other hand in the hallway (no cafeteria set: the brief allows 2–3 places).
- **"Last note. Click."** is two shots (Jay, then the button from the front) instead of one over-the-shoulder shot.
- **"Tangled. Frosted. Wrapped."** is one continuous push instead of three cuts (one visible change per word).
- **"next year?":** Gladys raises her arm to the gym while Toby keeps holding the box (it never leaves his hands after "Mine.").

## Known weak spots
- **"Miss Gladys said, not yet." (4.5–6.3 s):** Toby is seen from behind 3/4; the palm and the button read, but his face is mostly hidden.
- **R1 ME 4–5 / R4 ME 5:** Toby's head fills the left edge of the close-up; the raised hand is small next to Gladys' face.
- **R2 ME 1–2 and "under the tree":** Toby is fairly small in the frame.
- **R5 ME 3 (parents' hands) is the weakest flip shot:** only 2–3 raised hands read clearly, and a near snowflake sits at the top.
- **Payoff:** the front-row parents' raised arms fill the bottom ~25 % as blocky shapes. They read as a crowd with hands up, but they are busy.
- **Faint floor marks:** thin dark "Y" lines on the hallway floor under Toby in frame 0. They look like soft shadow lines from the ceiling panels; minor but visible.
