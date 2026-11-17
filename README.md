# 🎬 CLIPS Studio

Automatisk fabrik til **YouTube Shorts** for amerikanske seere – to kanaler:
- **Historie → nu** (`clips/historie-nu/`): korte, sande historier med en fair parallel til i dag.
- **Trend-forklareren** (`clips/trend/`): det unge i USA snakker om lige nu, forklaret på ~30 sekunder.

## Sådan virker det
1. **Agenterne** (Claude) skriver et klip: `clips/<kanal>/<slug>/script.json` (manus + 5 hooks + YouTube-titel) og `scenes.py` (animation).
2. De **pusher** til GitHub → **GitHub Actions renderer videoen** (intet fylder på din Mac).
3. Den færdige MP4 ligger under **Releases** (`clip-<kanal>-<slug>`). Hent den og upload som YouTube Short på det tidspunkt Instruktøren anbefaler (amerikansk prime time).

Render igen manuelt: **Actions → Render clips → Run workflow**.

## Mapper
| Mappe | Indhold |
|---|---|
| `crew/` | De fire agenter, hook-bogen, trendrapport, Instruktør-log |
| `design/` | Stilbibel, YouTube Shorts-playbook, kanal-manualer, emne-noter |
| `engine/` | Motoren: clay/pixel-renderer, stemme (Kokoro Puck), undertekster, hook-overlay, lyd |
| `clips/` | Ét klip pr. mappe pr. kanal (`arkiv/` = gamle testklip) |
| `CLAUDE.md` | Instrukser til Claude |
