# Burrito Folder – Animator notes (Agent 2)

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + fixed cast from `engine3d/cast.py`). Timeline: `build/timeline.json` (37.45 s, 21 beats).
Look: same house look as `wishbone-grandma` (blocky toy figures, soft area lights, colourful night sets, confetti).
**46 camera setups.** Outside the refrains a cut lands every **1.27 s on average** (26 shots, longest 2.1 s). That follows the Director's note on
wishbone (0.64 s was too hectic). Fast bursts (0.2–0.3 s, one cut per word) happen only on the 4 HUSS refrains and on "Ready. Set. Fold."
Captions are drawn at y≈1290/1920. Key faces sit in the upper 25–50 % and the POV tortilla sits above the caption band.
Scene: **650 objects** (456 meshes). Draft still: **~9.5 s/frame** locally (res 40 %, 4 samples, 2 CPU cores), plus ~55 s one-off scene build.

## Fixed cast (cast.py, unchanged looks)
- **Toby** = the hero "I" (`Toby()`). Clip props only: white sweatband over the beanie and flour patches on the sleeves from `train` on. Rolled into a blue blanket at `blanket`.
- **Jay** (`Jay()`) + a green glow-stick necklace (prop). Holds the Golden Tortilla trophy from `lost` on.
- **Dancer** (`Dancer().dance(t)` every frame) appears in **every set** and in most shots:
  outside the kitchen window (hook, POV refrains, train, blanket, wind) · through the back door behind Jay · on the stage behind the contestants ·
  on the dance floor (judge landing, "He stayed", "ten", loop) · at the edge of the giant tortilla · **dancing on top of the street-long burrito** (win).
- **Judge** (this clip only): bald, grey side hair and big moustache, navy suit, round belly, red sash, whistle, clipboard, red/white start flag, "10" card.
  **Main gag:** he lands next to the Dancer and copies his moves with the new `dance(judge, t)`. He is still dancing at "ten" and in the loop.
- 8 generic `Townie(i)` + 1 folder. The same people get re-placed in every set (cheap, and the crowd stays consistent).

## Sets (world layout)
| Set | Where | Contents |
|---|---|---|
| A Kitchen (night / blue dawn / bright noon / morning) | x 0 | Back wall with a **big window + back door onto the party street**, island with tortilla stack, bowls, **burrito tower (Jenga style, grows)**, foldable tortilla; fridge with GOLDEN TORTILLA / SATURDAY poster (hinged, flaps in the wind); 3 potted plants on the sill (bend in the wind); clock (6:00 / 12:00 / 3:00 in the training montage); hanging lamp; roof (so street aerials don't look into the room) |
| B Party street | right behind the kitchen (road y 12–32) | Far houses with lit windows, string lights (7 strands), poles, LED dance floor (flashes), 2 speakers (cones pump), endless confetti rain, moon + night-sky backdrop. Midnight: **street-sized tortilla** (r 9) that folds flap by flap, then pops into a **30-stud burrito** |
| C Contest stage | x 200 | Stage, GOLDEN TORTILLA banner (whips in the wind), 3 folding tables, trophy pedestal, plaza tiles, crowd, dusk backdrops both ways, string lights |

## Shot list
| Beat | Time (s) | Shot | Action / faces |
|---|---|---|---|
| hook | 0.00–1.39 | Medium push-in, kitchen at night | Toby (deadpan) behind the island; big window behind him with the whole street party, **Dancer framed left of Toby**, confetti, lights. Moving at 0.0 |
| | 1.39–2.38 | CU Toby | On "tortilla" he lifts one flat tortilla to chest height with both hands, facing camera (face stays clear) |
| refrain1 | 2.38–3.42 | **POV ×5**, one cut per HUSS | Fold bottom, left, right, top, then the burrito pops; flour puff; party + Dancer in the window above |
| jay1 | 3.42–4.71 | Medium on the back door | Jay leans in grinning ("Party tonight?"), Dancer behind him in the street |
| | 4.71–5.68 | CU Toby | Head shake on "No", keeps folding |
| goal | 5.68–7.34 | Push-in to the fridge poster | GOLDEN TORTILLA, trophy picture, SATURDAY |
| train | 7.34–8.79 | One locked medium, 3 light states | Blue dawn (clock 6) → bright noon (clock 12) → night, asleep standing (sleepy face, head tilted), hands still folding; tower grows |
| blanket | 8.79–9.65 | High angle, morning | Toby rolled up in a blue blanket burrito on the floor, blinks; Dancer in the window |
| refrain2 | 9.65–10.67 | **POV ×5** | A whole burrito per HUSS (4 flaps in 0.15 s), speed lines, tower grows |
| three | 10.67–12.50 | Front-left medium, push | Hands speed up on fast / faster / so fast (3 → 7 → 14 Hz); wind lines start |
| plants | 12.50–14.02 | Wide | On "wind": gust, flour cloud, poster flaps, **plants bend away to both sides**, crowd and Dancer outside lean back; Toby deadpan |
| contest | 14.02–14.80 | Stage wide from over the crowd | Judge raises the flag on Ready / Set, drops it on Fold; Toby, folder, Jay at their tables; trophy on the pedestal |
| refrain3 | 14.80–15.82 | **5 cuts**: Toby low CU / hands blur with tortillas lifting / crowd reverse (hats fly) / judge CU / wide | Banner whips, wind lines, crowd shocked |
| blew | 15.82–16.89 | Wide from stage-left | Tortillas fly off like frisbees; judge braces |
| | 16.89–18.13 | Medium, tilt up | Toby's table tumbles away on "table"; on "judge" he lifts off, clipboard first, out of frame top-right |
| judge | 18.13–19.62 | Street, dance floor | Judge drifts down beside the Dancer, lands with a squash, looks around |
| | 19.62–20.42 | Two-shot | **"He stayed."** Judge copies the Dancer's dance, happy |
| lost | 20.42–22.34 | One move | Jay grins with trophy and his lumpy burrito on a plate → drift left to Toby alone where his table was (sad) on "left." |
| arms | 22.34–23.09 | Door medium | Jay with the trophy: "Party tonight?" |
| | 23.09–24.52 | CU Toby | "No. I folded. My arms." Arms cross on "folded", deadpan |
| giant | 24.52–26.59 | High wide, crane down (midnight) | Street-sized tortilla with a heap of filling, crowd around it; Dancer at the edge |
| | 26.59–27.54 | Medium from over the tortilla | 4 townies pull the edge (angry), fall over backwards on "fold" |
| yes | 27.54–28.54 | Door medium | Door bangs open; Jay panicked, points at the street |
| | 28.54–29.17 | Low CU Toby | Pulls the sweatband down: "Yes." (determined) |
| refrain4 | 29.17–30.59 | **5 cuts**: POV arms blur / high wide / crowd CU (hats fly) / low angle up / wide | Wind folds the giant tortilla flap by flap; on the 5th HUSS it pops into the street-long burrito |
| win | 30.59–32.71 | One crane | Aerial of the burrito (Dancer dancing on top, confetti) → down to Toby held up on the crowd's hands, tiny smile; Jay cheers with the trophy |
| ten | 32.71–33.87 | Dance floor two-shot | Judge still dancing next to the Dancer, pops up a **10** card on "ten" |
| loop | 33.87–35.02 | Street wide push | "Tonight they party again": dance floor packed, judge still there |
| | 35.02–36.22 | CU Toby | Same move as the hook CU: "I have a tortilla." |
| | 36.22–37.45 | = hook frame | Same push path as 0.0 (continuous), ends exactly where frame 0 starts → seamless loop |

## Motion rules used
- Everyone in shot moves all the time: the Dancer's loop, crowd dancing at amt 0.55–0.75 so the Dancer stands out, `idle()` breathing and drift, folding arms at 3–16 Hz.
- Every shot has a push or drift plus a small shake. Refrains and wind shots add `WindFX` speed lines and flying bits, extra shake and Dutch roll.
- Cuts land on words via `S.wt(word, n, beat)` (each HUSS, "No", "Golden", "wind", "table", "judge", "He", "burrito", "nobody", "yes", "biggest", "I").

## Additions to the engine (reusable)
**blox.py:** `prism()` (extruded polygon), `capsule()` (burrito / rounded cylinder with toasted spots), **`Tortilla`** (a disc that folds in 4 flaps, `fold(b,l,r,t)`,
`wrap(u)` pops the finished burrito in, `flap_tip()` for hands, works at any scale incl. the street-sized one), `tortilla_disc()`, `folding_table()`,
`potted_plant()` (with a lean pivot for wind), `speaker()` (generic, pumping cones), `light_strand()` (string lights + wire as ONE object),
**`ConfettiRain`** (endless falling confetti as one mesh, seamless wrap), **`WindFX`** (camera-space speed lines + flying bits), `house_lite()` (house as one mesh);
Blox extras `sash`, `belly`, `glow` (glow necklace), `whistle`, `bigmustache`.
**cast.py:** `dance(figure, t)` (any figure copies the Dancer's moves; `Dancer.dance` now uses it, same moves as before) and `Townie(i)` (generic crowd member, same look for the same i).

## Preview stills
`out/stills/t*.png`: 62 stills from 0.0 to 37.4 s, including 0.0/0.5/1.0/2.0 and every refrain cut.
