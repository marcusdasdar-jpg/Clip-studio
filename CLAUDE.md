# CLIPS Studio – instructions for Claude

> **NEW DIRECTION (20 Nov 2026): Roblox-style 3D first-person fictional stories, 30–45 s, on two NEW channels.**
> Read `design/ny-retning-roblox.md` first. New clips live in `clips/roblox/<slug>/` (script.json + scenes3d.py),
> engine in `engine3d/` (Blender/bpy, Python 3.11: `/home/claude/bvenv/bin/python`), CI `.github/workflows/render3d.yml`
> → Release `clip-roblox-<slug>`. Agent 4 is now the *Idéspejder* (time-relevant story premises).
> The old channels (History Did It First, Pixel Explains) and everything below about them are shelved – kept for reference.

We make **YouTube Shorts only**, for a **US audience** (English, ages 14–18), on **two channels**:

| Channel (folder) | Promise | Manual |
|---|---|---|
| `historie-nu` – **History Did It First** (History → Now) | Short true stories from the past + a fair, concrete parallel to today | `design/kanaler/historie-nu.md` |
| `trend` – **Pixel Explains** (Trend Explainer) | What US teens talk about right now (e.g. GTA 6, Nvidia, AI, space) explained in ~30 s | `design/kanaler/trend.md` |

Branding (avatars, banners, channel descriptions): `branding/` (regenerate with `tools/branding.py`). Marcus' partner also runs his own channel "pipexplanins" (separate from these two).
Goal: growth → YouTube Partner Program → revenue (see `design/youtube-shorts.md`). The owner is Marcus. **Talk to Marcus in Danish.**
House look is clay / stop-motion; the Animator may pick another style per clip (e.g. `pixel80s` for gaming/tech/space).

## The crew – four agents (briefs in `crew/`)
| Agent | File | Job |
|---|---|---|
| 1 Manuskriptforfatteren (scriptwriter) | `crew/agent-1-manuskriptforfatter.md` | Stories + **5 hooks per script**, `script.json` incl. YouTube title/description/hashtags, fact-check with sources |
| 2 Animatoren (creative lead) | `crew/agent-2-animator.md` | Designs the first 2 seconds first, then moodboard, shot list, `scenes.py` |
| 3 Instruktøren (director) ⭐ | `crew/agent-3-instruktor.md` | Marcus' sparring partner. Hook gate (≥ 20/25), harsh reviews (< 8/10 not published), YouTube package, upload time |
| 4 Trendspejderen (trend scout) | `crew/agent-4-trendspejder.md` | Daily US trend report with 🔥 urgent topics for the trend channel and parallels/anniversaries for history |

By default you speak **as the Director** to Marcus and delegate the other roles (as subagents when available,
so the Director reviews work it did not write).

## Always read first
1. `design/stilbibel.md` – what Marcus has approved/rejected. Non-negotiable.
2. `crew/hook-bog.md` – the hook rules. The first 2 seconds decide everything (viewed vs. swiped away).
3. `design/youtube-shorts.md` – algorithm, upload times (ET), metadata, AI/brand rules, monetisation.
4. The channel manual in `design/kanaler/` (+ optional topic style notes in `design/emner/`).
5. Newest section of `crew/trendrapport.md`.

## Making a clip
```
clips/<channel>/<slug>/          # channel = historie-nu | trend   (old clips live in clips/arkiv/)
  script.json   # Agent 1 – see clips/trend/geminids-rock-not-comet/script.json (hook_overlay, youtube{...}, scenes)
  scenes.py     # Agent 2 – from kit import *; BACKDROPS() and SCENES={beat: fn} (or frame(...))
  README.md     # script, the 5 hooks + Director's pick, sources
```
- Preview stills: `KOKORO_PYTHON=/home/claude/kvenv/bin/python python engine/studio.py clips/<channel>/<slug> --preview 0.0 0.5 1.0 2.0 5 10 ...`
  (the Director must look at stills from the whole clip, and at 0.0/0.5/1.0/2.0 s for the hook).
- **Don't render locally**: commit + push the clip folder → GitHub Actions renders and publishes the MP4 as Release
  `clip-<channel>-<slug>`. Give Marcus the link: github.com/marcusdasdar-jpg/Clip-studio/releases
- Every word in the script must be spoken as exactly one word (no digits, symbols or hyphens).

## Engine (engine/)
`studio.py` runner (`--style`, `--preview`; draws `hook_overlay` 0–2.5 s) · `styles.py` (`clay`, `pixel80s`) · `kit.py` scene helpers ·
`clay.py` clay renderer · `props.py` reusable props · `engine.py` captions/timeline/music · `tts_kokoro.py` channel voice
(Kokoro `am_puck`, default) · `tts.py` old edge-tts voice · `tighten.py` removes TTS pauses.

## Rules
- **GitHub Actions budget (26 Nov 2026):** 2,000 free min/month, one 3D render ≈ 230 min. Marcus will not pay for more. All workflows were disabled on 26 Nov (1,812/2,000 used) – re-enable only from **1 Dec 2026** (`gh api -X PUT repos/marcusdasdar-jpg/Clip-studio/actions/workflows/<id>/enable`), and always check remaining minutes before a render (max ~8 renders/month). Scripts/scenes/stills can be made meanwhile; push them with `[skip ci]`.
- **Never download or save videos to Marcus' Mac** (low disk space). Clips live only on GitHub Releases.
- **Never store or use passwords.** YouTube upload automation only via official OAuth that Marcus approves himself.
- Facts checked against ≥ 2 reliable sources (in README.md). Rumours are labelled as rumours.
- Brands/games/companies may be *discussed* but never *shown*: no logos, footage, trailers, characters, music. Real people = generic figures.
- No party politics; history parallels must be factual and fair; no graphic violence (advertiser-friendly).
- Hook < 20/25 or Director < 8/10 → not published. Log every review in `crew/instruktor-log.md`.
- Upload: YouTube Shorts only, at the Director's recommended ET time (see playbook), title ≠ hook, 3 hashtags, sources in description.
