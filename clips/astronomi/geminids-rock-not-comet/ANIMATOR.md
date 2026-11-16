# Animator – Geminids: a meteor shower from a rock, not a comet

## Moodboard – 3 style directions

| | A. "Arcade night sky" (`pixel80s`) ⭐ | B. Clay diorama by night (`clay`) | C. Vector/wireframe radar (not built) |
|---|---|---|---|
| Palette | Night blue `#0B0A1F`→violet `#3A2A7A`, meteors pink→orange→yellow→white, ice cyan comet, grey/brown rock, neon green meters | Deep-blue card backdrop, glossy clay-bead stars, warm-gold meteors | Black, phosphor green/cyan lines |
| Light | Flat colours + CRT glow on anything bright (meteors, Sun, flash) – the glow does the "burns bright" work for us | Cool moonlight + warm glow, soft shadows | Glowing lines only |
| Set | POV on a little hill → space → spaceship cockpit → atmosphere → Earth → hill | The same, as a tabletop diorama | Radar screen + orbit diagrams |
| Feeling | Playful awe, "level select": ROCK vs COMET, boss name plate, toughness meters, trophy | Cosy, handmade, the house look | Cold, techy, informative |
| Why | The design manual recommends it; the topic is literally a fight between two kinds of space debris (made for game metaphors); **Phaethon was discovered in 1983** (by the IRAS satellite), so the 80s look also matches the era; the bright CRT glow makes "rock bits burn brighter" visible | Strongest trend signal (claymation is "the antidote to AI slop") and builds the house look, but tiny fast meteors and glow are hard to sell in clay | Distinctive, but loses the warmth and humour the channel tone needs. Ruled out |

**Recommendation: A – `pixel80s`.** The clip gets a game logic (VS screen → name plate → toughness meters → trophy) that matches the lesson 1:1. Voice, tempo and yellow-highlighted captions stay as always. Captions: Press Start 2P 52 px at y=1380 (manual default). The key visuals sit above y≈1300 or below 1450.
Game mood only: no real games, logos or characters are copied.

## Shot list (timings from the preview)

| # | Beat (s) | Set / camera | What happens on the word |
|---|---|---|---|
| 1 | **hook** 0.00–2.81 | **POV lying on your back on the hill**: our own pink sneakers + grass edge at the bottom of the frame, slow drift/push-in (zoom 1.0→1.07) | **Frame 0**: a big hero fireball through the middle + 12 meteors in flight from the Gemini radiant (top right), Phaethon glowing in the top-left corner. "rock" → the rock jumps forward (grumpy face). "not" → "VS" + a comet pops in. "comet" → a red X is drawn over the comet |
| 2 | **comets** 2.81–7.22 | Space, Sun on the left. The camera follows the comet along its orbit | The comet (dirty white snowball, brown dirt specks, fluffy cyan tail away from the Sun) drifts past the Sun. "comets" small pop, "snowballs" push-in to 1.65× + squash, "dusty trails" pull-out to 0.74× showing the long sparkly dust trail |
| 3 | **asteroid** 7.22–11.71 | Fast pan along a string of tumbling rock bits on a dotted orbit → lands on Phaethon. "Yep" → **POV cockpit fly-by** | "Geminids?" → "GEMINIDS?" title. "asteroid" → the grumpy rock slams in + camera shake + boom. "Phaethon" → a "PHAETHON" boss name plate. "Yep" → cockpit window, speed lines, Phaethon slides past and glares at us; "space" → the dashboard flashes "ROCK!" |
| 4 | **bright** 11.71–15.36 | Two "player cards" over the curve of Earth's atmosphere. The camera sinks from the cards down to the atmosphere | "Rock" → rock bit (ROCK). "tougher" → ROCK toughness meter 5/5 green. "comet dust" → a fluffy dust speck (DUST) 1/5 red. "so" → both fall: the dust makes a tiny streak and is gone. "burn" → the rock catches fire, a long streak. "bright" → white flash-star + shake + boom |
| 5 | **best** 15.36–17.74 | Starts at 2.2× on Earth's night side (continuing from the flash) → **pull up and out** to 0.94× | Earth ploughs into the rock stream; the night side lights up with more and more meteors (8→36). "best" → a trophy pops in with twinkling stars |
| 6 | **payoff** 17.74–24.69 | Back on the hill, wide (zoom 1.18→1.27, drift): the same figure (pink puffy jacket, cyan hat, yellow mittens) lying on its back, pine silhouettes | "Moon" → crescent Moon pops. "sliver" → it thins to a sliver and sets behind the hill; the sky darkens in 3 palette steps. "So" → the meteor rate ramps up. "thirteenth" → calendar page DEC 13 pops in. "look" → the figure raises its arm and waves + fast push-in → **cut to the same POV as frame 0**: a mitten waves at the sky. "rock" → Phaethon pulses in the corner. In the last 0.4 s the hand drops out of frame and the camera ends at exactly the frame-0 setting → **loop** |

Transitions: whip-pan between all beats (`"transitions": "whip"`). SFX in `sfx()`: whoosh at the start, boom on "asteroid" and "bright", whoosh on the cockpit fly-by and the push-in, clink on the trophy and the calendar.

## Built
- `scenes.py` (SCENES dict); `script.json`: `"style": "pixel80s"` (no text/hl changed).
- New generic props in `engine/props.py` (in exact NEON80 colours, so pixel80s renders them cleanly): `text(..., font=)` (+`PIXFONT`), `smooth_poly`, `multi`, `star4`, `starfield`, `meteor_streaks`, `meteor_shower` (deterministic, always mid-flight), `rock_face`, `space_rock`, `rock_crumbs`, `comet`, `sun`, `crescent`, `planet_earth`, `hill`, `lying_person` (waving), `calendar_page`, `trophy`, `meter`, `cross_out`, `cockpit`, `speed_lines`, `pine`.
