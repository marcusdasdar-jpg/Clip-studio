# Stilbibel – det Marcus har godkendt (opdateres løbende)

## Stemme og tale
- Stemme: **en-US-RogerNeural** (edge-tts, gratis). Rate **+12–15 %**.
- Tone: **folkeskolelærer i 6. klasse** – løs, almindelig tale, korte sætninger, "Yep", "Pretty cool, right?". Ikke højtidelig fortæller.
- **Ingen mærkelige pauser**: `tighten.py` køres automatisk (maks. ~0,12 s ekstra pause mellem ord). Ingen indlagte pauser mellem scener.
- Sprog i klip: **engelsk**. Kommunikation med Marcus: dansk.

## Indhold
- **Én simpel idé** pr. klip ved korte facts – ikke for kompleks (blåt blod + kobber var for meget).
- Historie-/forklaringsklip: 30–45 s med tydelig fortælling (setup → spænding → payoff).
- Fakta tjekkes altid mod mindst to kilder.
- Den mest overraskende fakta skal **forrest** som hook. Ingen "Follow for more" som sidste linje – slut på payoff/loop. *(foreslået af Instruktøren – afventer Marcus' ok)*

## Udseende
- **Modellervoks / stop-motion**: clay-renderer, fingeraftryk, bløde skygger, varmt lys, 12 unikke fps ("on twos") med let jitter.
- **Sammenhængende**: samme figur/sted gennem korte klip, kamera der følger uden hårde klip.
- **Meget bevægelse**: kamerakørsler, tilt, push-in, **POV-vinkler** når vi ser noget fra en persons perspektiv, whip-pan med whoosh mellem scener.
- Tekst: ord-for-ord undertekster, Lilita One, hvid med mørk kant, nøgleord i gul.
- Hver kategori har sin egen design-manual i `design/kategorier/`.

## Afvist / undgå
- Generisk stemme (Andrew) · for langsomt tempo · indholdsmæssigt usammenhængende scener · flad 2D-cartoon (v1).
