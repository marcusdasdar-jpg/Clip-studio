# Stilbibel – det Marcus har godkendt (opdateres løbende)

## ⚠️ NY RETNING 20. nov. 2026 (gælder over alt nedenfor)
- De første videoer performede ikke → **de gamle kanaler og formater er lagt på hylden** (intet slettes).
- **To helt nye kanaler**, begge med **3D Roblox-stil** (små klodsfigurer) og **opdigtede jeg-historier** med en snakkende rytme og et lyd-omkvæd ("huss huss huss"). Opskrift: `design/ny-retning-roblox.md`.
- **Længde 30–45 s** (Marcus' valg). Jeg-fortæller, fiktive historier.
- Idéspejderen (Agent 4) finder tidsrelevante historier i stedet for fakta-trends.

**Stemme (Marcus, 25. nov. 2026) – gælder alle Tryhard Toby-klip:** Kokoro `am_puck` (ikke Google/Gemini). Normal fart inde i sætningerne (~3,7 ord/s), men **kort åndedrag mellem sætningerne** (~0,36 s, ~0,46 s mellem beats) som referencen "Everyone Gets a Superpower at 13" (PIIIPWORLD). **Omkvædet siges hurtigt i ét åndedrag og i højere pitch** (+4 halvtoner). Motor: `engine3d/tts_paced.py` (standard; `"pacing": "tight"` = gammel uden pauser). Med pauser koster hver sætning ~0,36 s → ~125–135 ord giver ~43 s. Plottet skal kunne følges ved første visning (burrito v1 var for hurtig og mistede plotlinjen).

**Marcus 9. dec. 2026 (efter partnerens guide "roblox-in-this-town"):**
- **Længde forbliver 40–45 s** (ingen 60-s-test).
- **Danseren er kun med, når han har en rolle** i historien – aldrig som dansende statist i baggrunden (guiden: "extras dancing in the background" = low effort).
- **Grandma er Tobys world's vise mentor – en "Gandalf"-rolle. SUPER VIGTIGT.** Hun kender meningen med Tobys verden, giver ham den afgørende visdom/hemmelighed ved vendepunktet (som i #12 Biggest Snowman), taler kort og roligt, smiler vidende. Hun er fast tilbagevendende: brug hende i de fleste historier, hvor Toby har brug for en vending. Hun gør aldrig arbejdet for ham – hun viser vejen.
- ~~Fortællerstemmen lysere~~ – annulleret: Puck forbliver original.
- **Omkvædet må ikke lyde robot-agtigt – det skal være anime/manga-agtigt** (energisk, lyst, udtrykksfuldt "shout"). **Valgt: prøve B** = Kokoros japanske stemme `jf_alpha`, der råber omkvædsordet på katakana (fx ハス！), ~0,95 s for fem, lidt højere end talen (`refrain_mode: "anime"`, standard). **Fortællerstemmen forbliver original Puck** (ingen pitch-løft – Marcus 9. dec. kl. 01:45). Nye omkvædsord skal have katakana i `KANA` i tts_paced.py eller `"refrain_kana"` i script.json.
- **Kamera (partnerens guide, indført i #12):** få steder genbesøgt, skud på 1,4–2,6 s, spillerkamera (vidvinkel, lidt over hovedhøjde), 2+ personer i mange skud, helten stort i billedet fra frame 0, ingen udvasket hvid.

**Marcus 26. nov. 2026 (efter de første uploads):**
- Kanalen hedder **TOBY'S CRAZY WORLD** (@TOBYSCRAZYWORLD) – ikke "Tryhard Toby".
- **Mere fokus på omkvædet:** historien i det nuværende tempo og toneleje, men omkvædet (huss/puff …) i **høj pitch og ca. dobbelt tempo** (engine: +9 halvtoner, ~0,9 s for fem ord, lidt højere end tale). Manus: 4–5 omkvæd pr. klip, ca. hvert 7.–9. sekund, og omkvædet ER handlingen.
- **Animationsfejl er uacceptable:** figurer må aldrig miste en arm, gå igennem hinanden eller igennem vægge. Animatoren kører `engine3d/qa3d.py` (kollisions-/manglende-lem-tjek) og retter alle synlige fund før render; Instruktøren afviser klip med synlige fejl.


**Instruktøren 1. dec. 2026 (julevideoer):**
- **Hook-overlayet tegnes nu i 3D-klippene** (`engine3d/studio3d.py`, 0–2,5 s øverst, gul tekst, ombrydes ved 800 px). Det manglede i alle klip op til #5. Hold `hook_overlay` på 2–4 ord, så teksten står stort.
- Længde: manus på ~129 ord gav 46 s med paced Puck → **sigt efter 115–125 ord**.
- **Slutningen (Marcus 2. dec., #8 "virker ikke færdig"):** sidste beat viser payoff-billedet – aldrig loop-billedet over sidste replik. ~1 s ordløs hale efter sidste ord, loop-klip først i de sidste ~0,3 s.
- Payoff-billedet skal kunne aflæses med det samme (diskokugle = spejlfliser i sølv, ikke prikker på en sweater).

## Platform og kanaler (fra 17. nov. 2026)
- **Kun YouTube Shorts.** Målgruppe: **USA**, engelsk, 14–18 år. Upload i amerikansk prime time (se `design/youtube-shorts.md`).
- **To kanaler:** *Historie → nu* (korte historier med parallel til i dag) og *Trend-forklareren* (det unge i USA snakker om lige nu – fx GTA 6, Nvidia – plus "normale" emner). Manualer i `design/kanaler/`.
- **Hooken er det vigtigste:** 5 hooks pr. manus, Instruktøren vælger, hook-test ≥ 20/25 (`crew/hook-bog.md`). Hook-overlay på skærmen fra frame 1.
- Varemærker omtales, men vises aldrig (ingen logoer/footage/figurer). Rygter siges som rygter. Ingen partipolitik.

## Stemme og tale
- Stemme: **Kokoro `am_puck`** (gratis, open source, menneskelig), speed **1.08**. Valgt af Marcus 16. nov. (nr. 3 i stemmeprøven) og godkendt i det færdige Geminids v2-klip. Er standard i motoren – manus skal ikke sætte `voice`.
- Afvist: Roger (edge-tts) – for robot-agtig. Andrew – for generisk.
- Tone: **underviser for 8.–9. klasse (amerikanske teenagere)** – løs og venlig, men fagligt skarp. Forklarer *hvorfor* trin for trin (årsag → virkning), bruger rigtige fagord og forklarer dem. Ingen metaforer "ud af det blå". *(skærpet af Marcus 16. nov.: før var det 6. klasse og for overfladisk)*
- **Ingen mærkelige pauser**: `tighten.py` køres automatisk (maks. ~0,12 s ekstra pause mellem ord). Ingen indlagte pauser mellem scener.
- Sprog i klip: **engelsk**. Kommunikation med Marcus: dansk.
- **Marcus hader regneark/Excel** (18. nov.) – overblik til ham laves som dokument, aldrig som regneark.

## Indhold
- **Én simpel idé** pr. klip ved korte facts – ikke for kompleks (blåt blod + kobber var for meget).
- Forklaringsklip 20–35 s · historie 35–50 s, med tydelig fortælling (hook → forklaring → payoff → loop).
- Fakta tjekkes altid mod mindst to kilder.
- Den mest overraskende fakta skal **forrest** som hook. Ingen "Follow for more" som sidste linje – slut på payoff/loop.
- Instruktøren er **hård**: under 8/10 udgives ikke. Alt vurderes ud fra: gør det profilen mere viral og profitabel?

## Udseende
- **Animationsstilen er godkendt** (både clay og pixel80s – Geminiderne fik ros 16. nov.).
- **Husets standard er modellervoks / stop-motion** (`clay`): fingeraftryk, bløde skygger, varmt lys, 12 fps med let jitter. **Marcus og partneren er store fans af modellervoksen (18. nov. 2026)** – den er førstevalg.
- `pixel80s`: Marcus kan lide den; partneren syntes, der var noget galt med renderingen. 18. nov. rettet: én encode i høj kvalitet, pixel-klip leveres i 1440×2560 med skarpe 8-px pixels (før: dobbelt encode og kun 1,5 Mbit/s). Afventer partnerens dom på den nye version.
- **Animatoren må skifte stil pr. klip**, når emne, tidsperiode eller trends taler for det – fx **80'er-pixel/spilkonsol (`pixel80s`) til astronomi**. Marcus har godkendt denne frihed (16. nov. 2026). Instruktøren vurderer om valget løfter klippet.
- Det der ALDRIG skifter (kanalens genkendelighed): Puck-stemmen, tempo, lærer-tone, ord-for-ord undertekster med gule highlights.
- **Sammenhængende**: samme figur/sted gennem korte klip, kamera der følger uden hårde klip.
- **Meget bevægelse**: kamerakørsler, tilt, push-in, **POV-vinkler** når vi ser noget fra en persons perspektiv, whip-pan med whoosh mellem scener.
- Tekst: ord-for-ord undertekster, hvid med mørk kant, nøgleord i gul (font følger stilen: Lilita One til clay, Press Start 2P til pixel80s).
- Hver kanal har sin manual i `design/kanaler/`; emne-noter (astronomi, dyr …) ligger i `design/emner/`.

## Afvist / undgå
- Generisk stemme (Andrew) · for langsomt tempo · indholdsmæssigt usammenhængende scener · flad 2D-cartoon (v1).
- Kanalnavnet "Déjà History" og timeglas-logoet (18. nov.) → nu **History Did It First** med marmorbusten.
- Taglinen "Trends explained in 30 seconds" (18. nov.) – ingen "30 sekunder"-løfter i branding.
