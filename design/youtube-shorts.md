# YouTube Shorts-playbook (fra 17. nov. 2026: vi kører KUN YouTube Shorts)

Målgruppe: **USA**, engelsk, 14–18 år (8.–9. klasse og op). Mål: vækst → YouTube Partner Program → indtjening.
Research-kilder står nederst. Tallene er branchens erfaringer – YouTube offentliggør ikke vægte.

## 1. Sådan vurderer algoritmen et Short
1. **Viewed vs. swiped away** – det første filter. Hver Short testes på en lille gruppe; swiper de væk, stopper spredningen. Ingen comeback.
   - Mål: under ~25 % swipe-away for Shorts under 30 s, under ~35 % for 30–60 s.
2. **Average % viewed / gennemsete + genafspilninger (loops)** – vores kerne-retention.
3. **Tilfredshed** – likes, kommentarer, delinger, surveys. Ingen "rapporter" (clickbait der ikke indfries straffes).
4. **Ca. 3 ud af 4 Shorts-visninger kommer fra ikke-abonnenter** → hvert klip skal virke for en fremmed. Følgere kommer af *serier* og en tydelig kanal-identitet.
5. Shorts må være op til **3 min**, men vi holder os til **20–45 s** (historie op til ~55 s), indtil data siger andet.

## 2. Hook-reglerne (se `crew/hook-bog.md`)
Afgørelsen sker på **1,5–2 sekunder**: billede i 0–0,5 s, stemme inden 0,3 s, tekst på skærmen fra frame 1 (mange ser uden lyd).

## 3. Upload-tidspunkter (US Eastern → dansk tid)
| Dag | Primært vindue ET | Dansk tid |
|---|---|---|
| Man–fre | **12:00–17:00 ET** (bedst tirs–tors) | **18:00–23:00** |
| Lør–søn | **10:00–14:00 ET** | **16:00–20:00** |
Startplan: ét Short pr. kanal pr. dag kl. **15:00 ET (21:00 dansk)** på hverdage, **11:00 ET (17:00 dansk)** i weekenden. Efter 3–4 uger: Instruktøren læser YouTube Studio (hvornår er *vores* seere online) og justerer. Planlæg uploads i YouTube Studio – ingen grund til at være vågen.
*(Sommertid: USA skifter 2. søndag i marts og 1. søndag i november – tjek forskellen, den er nogle uger kun 5 timer.)*

## 4. Titel, beskrivelse, hashtags
- **Titel** (vises i feedet): maks. ~40 tegn, nysgerrig, siger noget andet end hooken (ikke kopi). Ingen clickbait der ikke indfries.
- **Beskrivelse**: 1–2 linjer der uddyber + kilder (troværdighed) + 3 hashtags, fx `#history #shorts #didyouknow`.
- Sprog: sæt video-sprog = English. **Kanal-land = Danmark** (det er det ærlige og korrekte for udbetaling/skat – vi rammer USA via sprog, emner og tidspunkter, ikke via falske indstillinger). Der findes ingen "cookie-tricks" – algoritmen følger seernes adfærd.
- Manuskriptforfatteren leverer titel/beskrivelse/hashtags i `script.json` → `"youtube": {...}`.

## 5. AI-regler og monetisering
- Vores animation er tydeligt animeret og stemmen efterligner ingen virkelig person → kræver **ikke** "altered or synthetic content"-mærket (det er til realistisk AI der kan forveksles med virkeligheden). Sæt den kun hvis et klip nogensinde bliver realistisk.
- **"Inauthentic content"**: masseproduceret skabelon-indhold kan miste indtjening på kanal-niveau. Derfor: hvert klip skal have egen historie, egen komposition og egen vinkel. Ingen copy-paste-klip med udskiftede navne.
- **Varemærker** (GTA 6, Nvidia, Apple …): vi må gerne *fortælle om* dem (nyheder/forklaring), men **aldrig** bruge deres logoer, spil-footage, trailere, figurer eller musik. Rygter skal siges som rygter.

## 6. Penge – realistisk billede
- **Tier 1** (fan funding, Shopping): 500 abonnenter + 3 uploads på 90 dage + **3 mio. Shorts-visninger på 90 dage**.
- **Tier 2** (annonce-indtægt): 1.000 abonnenter + **10 mio. Shorts-visninger på 90 dage**. Fra **1. feb. 2027** kræver nye ansøgere **20 mio.** – og alle skal holde **10 mio. pr. 90 dage** for at blive ved med at få Shorts-indtægt.
- Konsekvens for os: Shorts alene kræver stort volumen. Strategi: (1) 1 Short/dag/kanal i serier, (2) når en serie virker → overvej lange samle-videoer (fx "10 history parallels") – watch hours fra lange videoer er en anden vej ind.

## 7. Kanal-opsætning (gøres af Marcus/partner – aldrig del adgangskoder)
- Begge kanaler kan ligge under samme Google-konto som **Brand Accounts** (YouTube → Indstillinger → "Add or manage your channel(s)").
- Navn, handle (@…), profilbillede, banner, kanalbeskrivelse på engelsk – holdet laver det grafiske.
- Upload kan senere automatiseres via YouTube Data API med en officiel login-godkendelse (OAuth) – ikke med adgangskode.

## 8. Ugentlig analyse (Instruktøren, når der er data)
Pr. Short: viewed vs. swiped away, average % viewed, loops, abonnenter fra Short, kommentarer. Find de 2 bedste og 2 dårligste → læring i `crew/instruktor-log.md` → nye regler i hook-bogen.

## Kilder (research 17. nov. 2026)
- Viewed vs. swiped away / algoritme: [Metricool](https://metricool.com/youtube-shorts-algorithm), [Fliki](https://fliki.ai/blog/youtube-shorts-algorithm), [OutlierKit](https://outlierkit.com/resources/youtube-shorts-algorithm/), [Go-Viral](https://www.go-viral.app/blog/youtube-shorts-algorithm-2026/), [EasyViral](https://easyviral.ai/api/blog-md/youtube-shorts-algorithm-2026)
- YPP-krav og 2027-ændringer: [Tubefilter](https://www.tubefilter.com/?p=193559), [Digital Trends](https://www.digitaltrends.com/movies/youtube-just-doubled-the-grind-before-creators-can-start-making-ad-money/), [PPC Land](https://ppc.land/youtube-cuts-shorts-pay-for-channels-under-10m-views-from-february-2027/), [vidIQ](https://vidiq.com/pt/blog/post/new-ypp-terms-monetization)
- Tidspunkter: [SocialRails](https://socialrails.com/blog/best-times-to-post-on-youtube), [FlowShorts](https://www.flowshorts.app/blog/best-time-to-post-youtube-shorts), [PostLink](https://postlinkapp.com/blog/best-time-to-post-on-youtube)
- AI-mærkning: [AIR Media-Tech](https://air.io/en/youtube-glossary/what-is-youtubes-ai-content-disclosure-policy), [TechWyse](https://www.techwyse.com/news/platform-updates/youtube-automatic-ai-labels-disclosure-may-2026), [vidIQ](https://vidiq.com/blog/post/youtube-ai-monetization/)
