# NY RETNING (fra 20. nov. 2026): Roblox-3D jeg-historier

Besluttet af Marcus 20. nov. 2026, fordi de første videoer ikke performede. **De gamle kanaler (History Did It First, Pixel Explains) og alle gamle klip ligger på hylden** – intet slettes, alt bliver liggende på GitHub. Vi starter **to helt nye kanaler**, der begge kører denne opskrift.

## Opskriften (fra referencevideoen med 7 mio. likes)
Referencen (TikTok, @thedrizzleshow-stil): en dreng der træner til en jobsamtale som burger-pakker, mens resten af byen fester. 95 s, 337 ord, transskriberet i `design/reference/burger-huss.md`.

| Element | Hvad referencen gør | Vores regel |
|---|---|---|
| Fortæller | **Jeg-form**, tør og alvorlig ("deadpan"), som om det absurde er helt normalt | Altid jeg-fortæller. Opdigtet person, opdigtet historie. |
| Første linje | "In this town, everybody is out partying, except me." – verden + konflikt på 2,4 s | Første sætning = verden + hvorfor jeg er anderledes. Ingen spørgsmål, ingen "did you know". |
| Rytme | **Meget korte sætninger** (gns. 4 ord), 3,5 ord/sek., én tanke pr. sætning | Maks. ~8 ord pr. sætning. Mange sætninger på 2–4 ord. |
| Omkvæd | "HUSS HUSS HUSS HUSS HUSS" hvert ~10.–12. sekund = lyden af det han træner (pakke burgere). Bliver en lydlig "hook" man husker | Hver historie har sit **lyd-omkvæd** (onomatopoietikon) knyttet til personens besættelse, gentaget 3–5 gange. Vises som stor tekst "HUSS!" + hurtige klip + POV-hænder. |
| Gentagelser | "while they are out partying, by the way" kommer igen 3 gange; "Fold, fold, tuck, roll" | Mindst én fast vending der kommer igen og får ny betydning til sidst. |
| Komik | Regel om tre med en skæv tredje ("I wrap the burger. I wrap the plate. I wrapped my neighbor's cat.") + tørre efterlinjer ("The cat is fine. The cat is warm.") | Mindst to "regel om tre"-joke-kæder pr. historie. |
| Bue | Mål → træning → nederlag (fik ikke jobbet) → ny træning → triumf → slutreplik der genbruger åbningen | Mål → besættelse → nederlag → vending → triumf → callback til første linje (loop). |
| Billeder | Klip hvert 1,5–2,5 s, POV-hænder ved omkvædet, nærbilleder af ansigter med tydelige følelser, store menneskemængder | Nyt skud mindst hvert 2,5 s. Omkvæd = POV + hurtige klip. |
| Undertekster | **Ét ord ad gangen**, midt på skærmen, hvid med mørk kant, nøgleord gule | Ét ord ad gangen (Lilita One). Omkvæd som stor tekst "HUSS!". |
| Look | Roblox-agtige klodsfigurer: firkantede hoveder med tegnede ansigter, blanke plastik-farver, bløde skygger, hyggelige farverige sæt | 3D i Blender (se motoren `engine3d/`). Faste hovedpersoner med genkendelige kendetegn (fx rød kasket). |

## Vores rammer
- **Kanal: Tryhard Toby** (`branding/tryhard-toby/`). **Samme hovedrolle i alle videoer: Toby** og **altid en dansende NPC i baggrunden** (mørk hud, lilla trøje, solbriller) – begge fra `engine3d/cast.py` (`Toby()`, `Dancer().dance(t)`, evt. vennen `Jay()`). Fortælleren "I" er altid Toby.
- **Længde: 30–45 sekunder** (Marcus' valg). Ca. 105–150 ord. Én historie, ét omkvæd, én slutreplik.
- **Tidsrelevant:** Trendspejderen finder ikke længere fakta-trends men **situationer og temaer der er aktuelle nu** (Thanksgiving, Black Friday, første sne, eksamen, et stort spil-launch, vintersolhverv…), som historierne kan foregå i.
- **Sprog:** engelsk, amerikansk publikum 14–18. Stemme: Kokoro `am_puck` (tør fortællestemme) medmindre Marcus vælger en anden.
- **Ingen rigtige brands, spil, personer eller figurer vises.** Roblox-*stilen* er generisk (klodsfigurer); intet Roblox-logo, ingen Roblox-UI, ingen kopierede avatarer eller kendte figurer.
- Advertiser-venligt: ingen vold, ingen hån mod grupper, ingen voksenindhold.
- Instruktøren: hook ≥ 20/25 og klip ≥ 8/10 før udgivelse (som før).
