# Animator – Voyager 1: the worst ping in history

## Moodboard – 3 style directions

| | A. "Deep-space netcode" (`pixel80s`) ⭐ | B. Clay mission-control diorama (`clay`) | C. Green-phosphor terminal (not built) |
|---|---|---|---|
| Palette | Night ink `#0B0A1F` → violet `#3A2A7A` starfields; white/grey probe with a gold disc; the **signal** is always yellow; the HUD ping number goes **green → yellow → red** like a real lag meter; red for LAG/warnings | Warm clay desk, cream consoles, a felt starfield behind glass | Black + phosphor green only |
| Light | Flat colours + CRT glow on anything bright (the signal packet, the Sun, red warnings glow) | Warm studio light, soft shadows | Glowing lines |
| Set | ONE world: Earth → Moon → Sun → empty space → the probe. The camera rides along the signal's path; every beat is the next stretch of the same road | A mission-control room with a model probe on a string | A terminal window typing commands |
| Feeling | "The whole clip is an online game with terrible connection": HUD at the top the whole time, connecting bar, checkpoints with split times, a chat window, a LAG stamp | Cosy, handmade | Hacker-cold |
| Why | The hook is gamer language ("ping"), so the picture must look like a game HUD from frame 0. Voyager launched in **1977**, the year the 8-bit home console era began, so the 80s console look is also period-true. Same look as the Geminids (channel recognisability), and pixel80s is the channel's space default | House favourite, but "ping/lag" is a screen experience; a clay world can't carry a HUD and split times as cleanly. Better for a later "Golden Record" follow-up | Too cold for 14–18 y/o, loses humour. Ruled out |

**Recommendation: A – `pixel80s`.** No real game UI is copied: the HUD is a generic panel (signal bars + "PING" + a clock-style counter), the chat is plain bubbles, and the probe is a simple generic 1977-style sprite (dish + three booms + gold disc) with **no NASA insignia, text or flag**. Mission control is a generic desk + figure; the teen's game in the loop is a generic pixel road racer.

## The recurring HUD (the clip's "signature")
- Screen-space panel at the **top, y ≈ 125–235** – above the hook overlay (lines at y ≈ 330/430, 0–2.5 s) and far from the captions (y = 1380).
- Left: 4 signal bars. Middle: `PING`. Right: the counter `HH:MM:SS`, colour by value: **green** (≤ 1 s) → **yellow** (minutes) → **red** (hours), like a gamer's lag meter.
- It counts along the signal's trip: hook `48:00:00` (ticking) → lightspeed `00:00:01` → moonsun Moon `00:00:01` / Sun `00:08:20` → far rolls up to `24:00:00` → ping rolls to `48:00:00` and jumps to the centre, huge → growing ticks `48:00:01, 02 …` with "+1" pops → loop lands on `48:00:00` again = frame 0.

## First 2 seconds (designed first)
- **Frame 0:** the probe (dish facing us, three booms, gold disc) small-to-medium in the middle of a deep starfield, already turning and drifting towards camera; faint yellow radio rings leave the dish; under it a **CONNECTING…** text with a stuck loading bar that crawls and blinks; the HUD at the top already reads **48:00:00** in red with ONE red signal bar flashing. Overlay "PING: 48 HOURS" (engine, yellow, y ≈ 330) sits in the empty sky between the HUD and the probe.
- 0–2 s: slow push-in + drift, rings pulse out, dots after CONNECTING cycle, the seconds tick.
- "ping" (1.38 s): the HUD flashes. "Two full days" (2.23–2.65 s): HUD shake, the red **LAG** stamp slams on beside the probe, the loading bar flickers to ERROR red.
- Mute test: overlay "PING: 48 HOURS" + a probe in deep space + a game-style lag HUD = "this spacecraft has 48 h lag" without sound.

## Shot list (word times from the voice cache; total **37.7 s**)

Captions: Press Start 2P 64 px at y = 1380 – every key visual sits above ~1300 (or below ~1460). Whip-pan between all beats (engine).

| # | Beat (s) | Set / camera | What happens on the word |
|---|---|---|---|
| 1 | **hook** 0.00–3.09 | Probe in deep space, slow push-in + drift (frame 0 = loop target) | Frame 0: HUD 48:00:00 red, 1 bar flashing, CONNECTING… bar, rings from the dish. "ping" → HUD flash. "Two full days" → HUD shake + **LAG** stamp + bar turns red |
| 2 | **voyager** 3.09–7.97 | **Flashback "1977"**: launch pad at the bottom, generic white rocket; camera tilts up with it → whip-like pull-out to the "map": Earth on the left, the probe on the right, dotted line between | "Voyager" → player name plate **VOYAGER 1**. "launched" → ignition, smoke, lift-off. "nineteen seventy seven" → **1977** pops (bump on "seven"). "This week" → pull-out to the map. "first" → **NEW RECORD!** arcade banner. "light day" → the dotted line fills with yellow + **1 LIGHT-DAY** label, a checkered milestone flag pops at the probe |
| 3 | **lightspeed** 7.97–14.69 | Close on Earth with a generic ground dish on top; camera follows the packet, then pulls back to a tilted orbit ring | "Radio" → the yellow **message packet** (envelope + radio arcs) shoots out of the dish. "light" → speed lines, LIGHT SPEED. "one hundred eighty six thousand" → counter rolls up, locks **186,000 MI/S** on "miles"; "every second" → "EVERY SECOND". "That's" → the packet dives into a ring around Earth. "seven…laps" → it whips round **7.5 laps in 1.0 s** (motion-trail ring, LAP 1…7.5 counter, TIMER 1.0 S), HUD 00:00:01 green |
| 4 | **moonsun** 14.69–18.83 | **Race track in space** (dotted lane), camera tracks the packet Earth → Moon, then zooms out hard to bring in the Sun | "Moon" → Moon bump + checkered checkpoint. "second" → split time **1.3 S** pops at the Moon, HUD 00:00:01. "From the Sun" → zoom-out; the packet races on; "minutes" → split **8 MIN 20 S** at the Sun checkpoint, HUD 00:08:20 (yellow) |
| 5 | **far** 18.83–23.74 | Same world, camera **zooms out and out** while panning right: Sun + dotted planet orbits shrink to a dot, the packet crawls through black space to the tiny probe | "Voyager" → probe marker blinks far right. "sixteen billion" → odometer **16 BILLION MI** (rolls up, locks on "miles"). "whole day" → day-clock icon (sun ↔ moon) spins one full turn; HUD rolls up and turns red → **24:00:00** as the packet reaches the probe on "there" |
| 6 | **ping** 23.74–29.34 | **Chat window** over the lane: mission-control desk (generic figure + screen) left, probe right | "command" → bubble **TURN ON HEATER?** (SENT · DAY 0), packet flies right; "arrive" → it reaches the probe, **DAY 1** tick. "reply" → probe sends **OK!**, packet flies back; "back" → it lands, **DAY 2**, HUD 48:00:00. "That's…ping" → the HUD panel jumps to the centre huge, spinner, red bars, **LAG** stamp on "ping" |
| 7 | **growing** 29.34–33.58 | Chase cam behind/side of the probe, speed lines, stars streaming | "still" → probe boost, speed lines. "thirty eight thousand" → speed readout rolls, locks **38,000 MPH** on "miles". "lag" → HUD flashes red, "+1 S" pops float up from the counter as it ticks 48:00:01, 02…; "growing" → ticking speeds up. Small bar under the probe: **1 LIGHT-YEAR: 18,000 YRS** at 0% |
| 8 | **loop** 33.58–37.69 | Over-the-shoulder POV: a teen (generic figure, back view) on a couch at a pixel TV with a generic road-racer game; window with stars top-right → camera **pushes through the window up into space** → lands on exactly the hook's frame-0 composition | "game" → racing game runs. "lags" → the game freezes, glitch, red bars + LAG on the TV, teen slumps "UGH". "remember" → push into the window / stars rush. "who has it worse" → the probe in deep space, HUD 48:00:00 red, CONNECTING… bar = frame 0 → **loop** |

Camera always moving (drift / push / track / zoom). POV: the teen's over-the-shoulder shot (loop). One world: Earth → Moon → Sun → space → probe follows the actual signal path.
SFX (`sfx()`): whoosh at 0, boom on "days" (LAG), boom on "launched", clink on "first" (record), whoosh on "Radio", clink on "laps", clink on each split ("second", "minutes"), clink on "billion", whoosh on "command" + "reply", boom on the LAG stamp ("ping"), whoosh on "still", boom on "lags", whoosh into the window.

## Built (v1)
- `scenes.py`: SCENES = hook, voyager, lightspeed, moonsun, far, ping, growing, loop (script text/hl untouched, voice cache valid). Total **37.7 s** (voice 37.0 s + 0.7 s tail).
- Every space shot carries the same `hud()` (top panel y 125–235). Big labels sit at y ≈ 330–700 (after the overlay is gone) or 1000–1290; nothing important at y ≈ 1340–1420 (captions).
- Loop: `probe_shot(u)` is driven by u = hook-local time; the loop beat calls it with u = lt − D, and the camera eases to exactly (540, 960, 1.0), so the last frame = frame 0 (HUD 48:00:00, CONNECTING bar, rings, probe pose).
- Honesty notes: the scale is cheated on purpose (Moon/Sun/planets are not to scale; the orbit rings are decoration). In `growing`, the HUD ticks "+1" as a **time-lapse** of a growing lag (the real round trip grows about 10 s per day on average; not shown as a number because it is not in the fact-check). "TURN ON HEATER?" is an illustrative command (README caveat: real commands are sent about weekly).
- New generic props in `engine/props.py` (appended, no existing signature changed; Geminids + Yalta still load): `space_probe` (generic dish + 3 booms + gold disc, concentric dish rings – deliberately **no 3-spoke strut**, which read like a car-brand emblem), `radio_rings`, `signal_bars`, `hud_panel`, `loading_bar`, `spinner`, `data_packet`, `rocket`, `checkered_flag`, `ground_dish`, `ringed_planet`, `day_clock`, `chat_bubble` (+ helper `_xf`).
- Scene-local (too specific to be props): mission-control desk + figure, the teen's road-racer TV, the teen (back view).

## Self-review (Animator): 8/10
- Strongest: frame 0 (probe + red 48:00:00 HUD + CONNECTING bar, already moving), the lap ring (7.5 laps / 1.0 s), the chat window → big PING 48:00:00 + LAG stamp, and the seamless loop.
- Weakest moment: **far, 18.9–20.2 s** – while the camera zooms out, the frame is mostly dark space with faint dotted orbits; the "VOYAGER >>" off-screen marker carries it until the probe slides in. Second: the 1977 launch replay is the only non-HUD world; the rocket is generic on purpose, so it is a little plain.
- To watch in the render: the 7.5 laps at 12 fps strobe (sold by the motion-trail ring), and the push through the window (0.3 s, very fast).
