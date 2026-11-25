# Burrito Folder – Animator notes (Agent 2) · v2

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + fixed cast from `engine3d/cast.py`). Timeline: `build/timeline.json` (**43.34 s, 17 beats**, paced voice).
Look: unchanged house look (blocky toy figures, soft area lights, colourful night sets, confetti), same sets and cast as v1.
**46 camera setups.** Outside the refrains a cut lands every **~1.4 s on average** (26 shots). The longest shots are the train montage
(2.9 s, but it has 3 light changes, one per sentence) and the win crane (2.4 s, one continuous move). Fast bursts (one cut per word) happen only on the 4 HUSS refrains.
Captions are drawn at y≈1290/1920. Key faces sit in the upper 25–50 % and the POV tortilla sits above the caption band.
Scene: **639 objects** (448 meshes; v2 removed the blanket burrito, Jay's lumpy burrito and Jay's contest table). Draft still: ~18 s/frame locally (res 40 %, 4 samples, 2 CPU cores), plus ~60 s one-off scene build.

## v2 changes (script_v2 → script.json)
- Removed beats `blanket`, `plants`, `judge`, `arms` and their shots. `jay1` now comes after `refrain2`.
- Refrain beats are looked up by beat id, not by index (`words("refrain1")`), so reordering the script can't break them.
- **Plants gag** moved into `three`: the wide on "wind" shows the plants bending away from Toby, the poster flapping, flour and the Dancer leaning back.
- **Jay is not a contestant.** He cheers in the front row of the contest crowd (glow necklace) and is shocked with the crowd during refrain 3 and `blew`. Only 2 tables on stage.
- **`lost`**: Toby alone where his table was, one tortilla hanging from his hand, sad. Judge spot empty, crowd gone, Dancer still dancing on the stage.
- **`giant`** plants the twist: the judge dances next to the Dancer at the edge of the party in both street shots. On "Only my wind" we cut to Toby at the kitchen window, seen from the street (shocked → determined).
- **Nobody holds the trophy** any more (it stays on its stand at the contest). At `win` Jay just cheers.
- **`ten`** split into two shots: a low wide that finds the judge ("And the judge?"), then the two-shot where he pops the 10 card on "ten".
- **`loop`**: Toby ON the dance floor between Jay and the Dancer (deadpan shimmy), then a CU on the same axis: he lifts one flat tortilla exactly like the hook, the lit kitchen window behind him, slow push toward it. The next frame (the hook) is the reverse angle from inside that window.

## Fixed cast (cast.py, unchanged looks)
- **Toby** = the hero "I". Clip props: white sweatband over the beanie and flour patches on the sleeves from `train` on.
- **Jay** + a green glow-stick necklace (prop). No trophy in v2.
- **Dancer** (`Dancer().dance(t)` every frame) is in every shot except the poster insert, the low CU at `yes` and some refrain cuts (same as v1): outside the kitchen window (hook, POV refrains, goal, train, three) · through the back door behind Jay ·
  on the stage behind the contestants · in the back of the crowd on the reverse angles · at the edge of the giant tortilla · grooving in the lit kitchen behind Toby (window shot) ·
  **dancing on top of the street-long burrito** (win) · on the dance floor (ten, loop).
- **Judge** (this clip only): bald, grey moustache, navy suit, red sash, whistle, clipboard, start flag, "10" card. Copies the Dancer's moves with `dance(judge, t)` from `giant` on.
- 8 generic `Townie(i)` + 1 rival folder, re-placed in every set.

## Sets (world layout, unchanged)
| Set | Where | Contents |
|---|---|---|
| A Kitchen (night / blue dawn / bright noon) | x 0 | Back wall with a big window + back door onto the party street, island with tortilla stack, burrito tower (grows), foldable tortilla; fridge with GOLDEN TORTILLA / SATURDAY poster (flaps in the wind); 3 potted plants on the sill (bend in the wind); clock; hanging lamp |
| B Party street | right behind the kitchen | Far houses, string lights, LED dance floor, speakers, confetti rain, night sky. Midnight: street-sized tortilla → 30-stud burrito |
| C Contest stage | x 200 | Stage, GOLDEN TORTILLA banner, 2 folding tables, trophy pedestal, plaza, crowd, dusk backdrops |

## Shot list (v2)
| Beat | Time (s) | Shot | Action / faces |
|---|---|---|---|
| hook | 0.00–1.83 | Medium push-in, kitchen at night | Toby deadpan behind the island; the party + Dancer through the big window. Moving at 0.0 |
| | 1.83–2.98 | CU Toby | On "I have a tortilla" he lifts one flat tortilla to the camera |
| refrain1 | 2.98–4.61 | **POV ×5**, one cut per HUSS | Fold bottom, left, right, top, pop; flour puff; party + Dancer in the window |
| goal | 4.61–5.30 | Wide on the fridge, drifting in | Fridge with the poster, Dancer through the window strip ("Saturday is the…") |
| | 5.30–6.80 | Insert push-in, holds on the trophy picture | GOLDEN TORTILLA / trophy / SATURDAY ("…burrito contest.") |
| train | 6.80–9.68 | One locked medium, 3 light states (cut on each sentence) | Blue dawn (clock 6) → bright noon (clock 12) → night, asleep standing, hands still folding; tower grows |
| refrain2 | 9.68–11.35 | **POV ×5** | A whole burrito per HUSS, speed lines, tower grows |
| jay1 | 11.35–13.29 | Medium on the back door | Jay leans in grinning ("Party tonight?"), Dancer behind him in the street |
| | 13.29–14.52 | CU Toby | Head shake on "Not", keeps folding; head and eyes flick to the fridge poster on "win" (determined) |
| three | 14.52–15.38 | Front-left medium, push | Hands at 3 Hz on the first "Faster" |
| | 15.38–16.87 | Front-right medium, push + roll | 7 Hz on the second "Faster", 14 Hz blur on "So fast", wind lines start |
| | 16.87–17.70 | Wide (kitchen + window) | On "wind": gust, flour cloud, **plants bend away**, poster flaps, Dancer + crowd outside lean back; Toby deadpan |
| contest | 17.70–18.55 | Stage wide over the crowd | "Saturday." Banner, Toby + folder at their tables, judge, trophy on its stand, Jay in the front row |
| | 18.55–19.84 | Judge medium | Flag up on "Ready", higher on "Set" |
| | 19.84–20.56 | Reverse from the stage | Flag drops on "Fold" in the foreground; **Jay cheering in the front row**; Dancer behind him |
| refrain3 | 20.56–22.22 | **5 cuts**: Toby low CU / Toby blur / crowd reverse (hats fly, Jay shocked) / judge CU / wide | Banner whips, wind lines, crowd shocked |
| blew | 22.22–24.19 | Wide from stage-left | Tortillas fly off like frisbees on "tortillas" |
| | 24.19–26.00 | Medium, tilt up | Toby's table tumbles away on "table"; on "judge" he lifts off, clipboard first, out of frame top-right |
| lost | 26.00–27.00 | Wide, slow drift | "I lost." Toby alone on the empty stage, one tortilla hanging from his hand, sad; Dancer still dancing behind |
| giant | 27.00–28.43 | High wide, crane down (midnight) | Street-sized tortilla, crowd around it; **Dancer + judge dancing at the edge** |
| | 28.43–29.75 | Medium from over the tortilla | 4 townies pull the edge, fall over backwards; Dancer + judge dancing behind them |
| | 29.75–31.41 | From the street into the kitchen window | Toby at the window looking out: shocked on "Only my wind", determined on "fold it"; Dancer grooving in the kitchen behind him |
| yes | 31.41–33.25 | Door medium | Door bangs open on "ran"; Jay panicked, points at the street (giant tortilla visible outside) |
| | 33.25–34.19 | Low CU Toby | Pulls the sweatband down: "Yes." (determined) |
| refrain4 | 34.19–35.86 | **5 cuts**: POV arms blur / high wide / crowd CU (hats fly) / low angle up / aerial | The wind folds the giant tortilla flap by flap; on the 5th HUSS it pops into the street-long burrito |
| win | 35.86–38.22 | One crane | Aerial of the burrito (Dancer dancing on top, confetti) → down to Toby held up on the crowd's hands, tiny smile; Jay cheers (no trophy) |
| ten | 38.22–39.33 | Low wide push on the dance floor | "And the judge?" The judge dancing next to the Dancer |
| | 39.33–40.48 | Two-shot | Judge pops up the **10** card on "ten" without missing a step |
| loop | 40.48–41.88 | Wide from the far side of the dance floor | "Now I party too." Toby deadpan shimmy between Jay and the Dancer; judge in the crowd; lit kitchen window far behind |
| | 41.88–43.34 | CU Toby, same axis, slow push toward the kitchen window | "With a tortilla." Lifts one flat tortilla exactly like the hook → cuts to the hook (reverse angle from inside the window) |

## Motion rules used
- Everyone in shot moves all the time: the Dancer's loop, crowd dancing at amt 0.55–0.75 so the Dancer stands out, `idle()` breathing and drift, folding arms at 3–16 Hz.
- Every shot has a push or drift plus a small shake. Refrains and wind shots add `WindFX` speed lines and flying bits, extra shake and Dutch roll.
- Cuts land on words via `S.wt(word, n, beat)` (each HUSS, "burrito", "at", "in", "Not", "Faster", "wind", "Ready", "Fold", "The", "Only", "Yes", "A", "With").

## Preview stills
`out/stills/t*.png` (captioned): 57 stills from 0.0 to 43.2 s, including 0.0/0.5/1.0/2.0 and at least one inside every beat.
