# Snow Shovel – Animator notes (Agent 2)

3D scenes: `scenes3d.py` (Blender via `engine3d/blox.py` + the fixed cast from `engine3d/cast.py`). Timeline: `build/timeline.json` (37.29 s, 18 beats).
Look: blue-white snowy night → bright snowy morning. White rounded snow (lumps, banks, roof slabs, car lumps) gets blue shadows from a cool fill light.
Toby's mustard beanie and the red shovel are the only warm accents in the snow shots.
**41 camera setups.** Outside the refrains a cut lands every **1.24 s on average** (26 shots, longest 1.78 s = the town crane, shortest 0.68 s = the hook close-up).
That is inside the Director's 1.2–2.0 s window. Fast cuts (0.3–0.4 s, one per word) happen only on the three SCRAPE refrains.
Captions are drawn at y≈1290/1920. Faces sit at 25–55 % of the frame height, and the refrain-1 blade sits above the "SCRAPE!" text.
Scene: **553 objects** (384 meshes, 28 lights). Draft still: **~8.3 s/frame** locally (res 40 %, 4 samples, 2 CPU cores), plus ~57 s one-off scene build.

## Fixed cast (cast.py, looks unchanged)
- **Toby** (`Toby()`): the hero "I". Props: red snow shovel (`make_shovel`), and in the loop a 1.75× **bigger shovel** (same mesh, scaled). No coat.
- **Jay** (`Jay()`): blue sled. He hugs it in jay1, carries it under his arm in jay2, drops it in jay3, then rides it down the hill.
- **Dancer** (`Dancer().dance(t)` every frame) appears in **every set**:
  - upstairs lit window across the street (hook, jay1, train, bedroom view, loop)
  - riding the giant scoop with the party, then on the party table in Toby's yard
  - on a snowed-in car (refrain2), on a snowbank (town), on the **plow's roof**
  - next to the OPEN sign, on the school's top step, and in all three hallway shots
  - on top of the growing heap (refrain3), on the **rolling giant snowball**, and on the **summit** (mountain, jay3, hill, principal)
- Extras (this clip only):
  - **Principal**: grey hair, red glasses, navy blazer, lanyard. Yellow sled with a flapping white "$" price tag.
  - **Plow driver**: orange hi-vis, red earmuffs, notebook and pencil.
  - **2 teachers** (mugs).
  - 8 `Townie(i, party=False)` with beanies and scarves added, plus party hats in the party shots.
- **`Townie(2)` looked like a Jay clone** (orange shirt, red cap, brown skin). In this clip only, its shirt is recoloured teal and its cap yellow (`build_cast`). cast.py is untouched.

## Sets (world layout)
| Set | Where | Contents |
|---|---|---|
| A Neighbourhood | x 0 | **Road**: main road along x (y 15–25) with sidewalks, street lamps (point lights), 2 parked cars. **Near side**: Toby's house, an **open garage** with a shovel rack, the driveway, and Jay's house next door. **Far side**: the **Dancer's house** with a lit upstairs window room. **Aerial town**: cross roads, back roads and ~50 cheap houses + pines. **Snow layers** toggled per shot by `setsnow()`: `bare` (November grass), `grow` (time-lapse), `deep` (roads buried), `clear` (clean asphalt + snowbanks), `gone` (no banks, lawns white) |
| R Bedroom | x 0, y 4.6–12.4, z 4 | Diorama in Toby's front yard at "upstairs" height, shown only in the bedroom shot. Its window looks onto the real street (snow piles up, Dancer's window across the road) |
| C School | x 400 | Brick school with a "SCHOOL" portal and blue double door, steps, a bus loop in front, road with banks, **sign board** (blank → flips to **OPEN**), 2 generic yellow buses, pines. The **snow mountain** (summit 26, taller than the school) covers the door; the sled run comes down its front into the yard (away from the road) |
| H Hallway | x 800 | Blue lockers, STAFF door, OFFICE door, bulletin board |
Sky = a gradient world shader that only camera rays see (`world_sky()`), so there are no backdrop planes and no hard sky edges. Lighting still uses the mood colour.

## Shot list
| Beat | Time (s) | Shot | Action / faces |
|---|---|---|---|
| hook | 0.00–1.74 | Wide push-in, dusk, flakes | Toby (deadpan) on the driveway with his shovel. Behind him: Jay + 5 neighbours parade past hugging new sleds. Dancer dances in the lit upstairs window. On "sled" all sleds pop up overhead |
| | 1.74–2.42 | Low CU Toby | Lifts the shovel like a trophy on "shovel", blade beside his head |
| refrain1 | 2.42–3.95 | **POV ×4 + 1 low third-person** | Bare driveway. Blade centred above the caption; each SCRAPE = push, camera lurch, shake burst, yellow sparks. Middle cut: low angle on Toby scraping toward the camera |
| jay1 | 3.95–5.29 | Low medium Jay | Hugs his blue sled, looks up at the sky, hopeful grin |
| | 5.29–6.02 | CU Toby | Holds the blade up beside his face, glint pops on "shovel"; Dancer in the window behind |
| train | 6.02–7.27 | Golden hour, Toby's yard | Scoops the leaf pile, leaves fly over his shoulder (face stays clear) |
| | 7.27–7.99 | Side yard | Same throw out of the sandbox, sand arcs |
| | 7.99–8.95 | Wide from the far sidewalk | Giant cartoon scoop lifts **Jay's whole party**: string lights on poles, snack table, speaker, dancing guests, Dancer. Toby holds the handle |
| party | 8.95–10.37 | Medium from the street, pull-back to the house | Party set down in Toby's yard. Toby deadpan in the middle, Jay waves, Dancer dances **on the snack table** |
| snow | 10.37–11.28 | Bedroom, night | Street fills with snow behind the window (heavy flakes, lumps grow). On "All" Toby sits bolt upright, face goes sleepy → determined on "night" |
| refrain2 | 11.28–12.79 | **POV ×4 + 1 third-person** | Night, deep snow, street lamps. Blade skims the snow and throws a snow mound up each cut. Dancer dances on a snowed-in car. 4th cut: Toby under the lamp, snow over his shoulder |
| town | 12.79–14.57 | One crane | Clean driveway (Toby from behind, Dancer on a snowbank) → the street → **aerial of the whole town**: clean road grid, white everywhere else, tiny mustard dot |
| plow | 14.57–16.07 | Tracking, pre-dawn | Toby scrapes along the clean road. Orange plow crawls behind, driver leans out writing in a notebook, Dancer dances on the cab roof |
| open | 16.07–17.62 | Push-in on the school, sunrise | Buses roll up on the bus loop; the sign flips to **OPEN** on "open"; Dancer beside it |
| jay2 | 17.62–18.79 | Two-shot at the steps | Jay (sled under his arm) turns slowly to Toby, sad; Dancer on the top step between them |
| | 18.79–19.96 | CU Toby | "I shoveled it." Tiny guilty glance down on "shoveled" (worried face) |
| mad | 19.96–20.96 | Hallway | Five classmates, arms crossed, comic-grumpy; Dancer at the end of the row |
| | 20.96–22.00 | STAFF door | Two teachers with mugs, same look; Dancer beside them |
| | 22.00–23.48 | OFFICE door, slow push | Principal sadly hugs her brand-new yellow sled, price tag dangling; Dancer next to her |
| refrain3 | 23.48–25.46 | **POV ×4 + 1 low angle** | Night, empty street. Scoop the banks back; each throw lands on a growing heap in the road with the Dancer dancing on top. 4th cut: low angle on the heap as chunks land |
| mountain | 25.46–27.14 | Low front tracking | Toby pushes a **giant snowball** down the street, Dancer dancing on top of it |
| | 27.14–28.74 | Hold → tilt + zoom | Toby at the foot of a white wall ("One pile.") → tilt up the mountain, zoom in, **Dancer on the summit** on "door" |
| jay3 | 28.74–29.60 | From behind, morning | Jay + Toby small at the foot of the mountain, Dancer on top |
| | 29.60–30.91 | High angle from the slope | Jay shocked looking up, sled on the snow; Toby flat nod on the second "Snow day." |
| hill | 30.91–32.59 | Wide, slow push | Everyone sledding down the run, arms up; Toby at the bottom leaning on his shovel, tiny smile; Dancer on the summit |
| principal | 32.59–33.84 | Tracking CU | Principal rockets down on the yellow sled, arms out, grin, price tag flapping |
| loop | 33.84–34.74 | High wide over the street, dusk, flakes | Parade with sleds again; Toby with the **bigger shovel**; Dancer on the sidewalk |
| | 34.74–35.86 | Low CU | Lifts the bigger shovel on "bigger" |
| | 35.86–37.29 | = hook frame | Same camera path as 0.0 (continuous), ends exactly where frame 0 starts. Only the shovel is bigger |

## Motion and readability rules used
- Everyone moves all the time:
  - the Dancer's loop
  - the parade walking
  - dancers at amt 0.65–0.7, so the Dancer stands out
  - `idle()` breathing
  - every camera pushes or drifts, plus a small shake
- Refrains add a forward lurch on each push, a short shake burst, Dutch roll, and spray (sparks / snow chunks).
- No speed lines this time, so nothing can look like a render glitch.
- A **camera-relative soft key light** (`apply_key()`) lights the subject of every shot from up-left of the camera, so faces read on a phone.
  The night scenes add cool fill, warm street lamps and lit windows, so they stay blue-white and readable rather than dark.
- Throws keep the left arm off the handle, so the face is never hidden.
- Cuts land on words via `S.wt()`: every SCRAPE, "I", "party", "All", "Right", "door", "Snow", "The (teachers/principal)", "bigger".
- Safety: the shovel never touches a person. Party guests ride the scoop dancing and are set down happily. The "mad" faces are comic (arms crossed, no pointing).
  The school is empty when the mountain is built. The sled run ends in the yard, not on the road. No brands or text except SCHOOL / OPEN / STAFF / OFFICE / "$".

## Engine additions
None in `blox.py` / `cast.py`; everything is clip-local in `scenes3d.py`. Candidates to move into `blox.py` for later snow/winter clips:
- **Props**: `make_shovel` (+ `place_shovel`, `ground_dir`, `shovel_tip`, `shovel_point`: blade edge lands exactly on the ground or snow), `make_sled`, `make_scoop`
- **Figures**: `aim_arm` (point a Blox arm at any world point = simple IK)
- **Effects**: `Spray` (recolourable thrown chunks), `Flakes` (falling snow as one mesh)
- **World**: `world_sky` (camera-only gradient sky), `gable` + `roof_caps` (solid gable roof + snow slabs), `home()` (house in world coords, joined cheaply)
- **POV**: `pov_shovel` / `pov_cam` (POV shovel with push/lurch/throw)

## Preview stills
`out/stills/t*.png`: 46 stills from 0.0 to 37.2 s, including 0.0/0.5/1.0/1.6/2.0 and cuts in every refrain.
