# 🎬 CLIPS Studio

Automatisk fabrik til faceless fun-fact-klip i modellervoks/stop-motion-stil.
Kategorier: Dyr · Filosofi · Historie · Videnskab · Astronomi.

## Sådan virker det
1. **Agenterne** (Claude) skriver et klip: `clips/<kategori>/<slug>/script.json` (manus) + `scenes.py` (animation).
2. De **pusher** til GitHub → **GitHub Actions renderer videoen** på GitHubs servere (intet fylder på din Mac).
3. Den færdige MP4 lander under **Releases** (`clip-<kategori>-<slug>`) – download direkte på telefonen og upload til TikTok/Shorts/Reels.

Render igen manuelt: **Actions → Render clips → Run workflow** (skriv klip-mappen, eller lad feltet stå tomt for alle).

## Mapper
| Mappe | Indhold |
|---|---|
| `crew/` | De fire agenter (Manuskriptforfatter, Animator, Instruktør, Trendspejder), trendrapport og Instruktør-log |
| `design/` | Stilbibel + design-manual pr. kategori |
| `engine/` | Motoren: clay-renderer, props, stemme, undertekster, lyd |
| `clips/` | Ét klip pr. mappe |
| `CLAUDE.md` | Instrukser til Claude, når den arbejder i repoet |

Alt er gratis: stemme via edge-tts, rendering via GitHub Actions (private repos har et gratis antal minutter pr. måned).
