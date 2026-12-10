# Město zítřka – v001 (první verze)

Parametrický model nízké stolní převodovky pro FDM tisk, která slouží jako otočný podklad kruhové mapy. Složka obsahuje celý model a k němu dvě základny na výběr, hranatou a zaoblenou. Vytiskne se jen jedna z nich, všechny ostatní díly jsou pro obě stejné.

**A36 → 6× P18 → B72/B88 → 6× P44 → C176. Převod A:B:C = +4:−2:+1.**

Při pohledu shora: C o 360° po směru hodinových ručiček znamená B o 720° proti směru a A o 1440° po směru. Pohon je ruční, horním imbusem 6 mm nebo kteroukoli pohyblivou částí. Imbus není určen pro velký utahovací moment.

Ozubení má modul 1,25 mm, tlakový úhel 20°, šířku zubů 5 mm a celkový backlash 0,30 mm jednoho záběru. Evolventní profily všech šesti typů ozubení vytváří vlastní generátor. Počty zubů, výška zubů, profily i osové kružnice mezikol R33,75 a R82,50 mm jsou zmrazené a hlídají je kontroly `src/verify_frozen_gears.py` a `src/verify_change_scope.py`. Změny objímek, otvorů, nosného materiálu a pohledových ploch nejsou změnou zubových profilů.

Mechanismus má šest malých a šest velkých mezikol, 0,5mm horní mezery, zajišťovací lemy, čtyři pevné kryty a uchycení M3. Pozitivní zajištění dovoluje otočit sestavu vzhůru nohama bez spoléhání pouze na gravitaci; zkouška pevnosti zajištění zatížené mapy zatím provedena nebyla.

![Sestava v001](previews/assembly_isometric.png)

## Dvě základny

| Základna | STL | STEP | Obrys desky |
|---|---|---|---|
| hranatá | `exports/base_square.stl` | `exports/base_square.step` | čtverec 248×248 mm s pravoúhlými výkusy 28×28 mm v rozích |
| zaoblená | `exports/base_circle.stl` | `exports/base_circle.step` | čtverec 248×248 mm oříznutý kruhem R136,5 mm kolem středu |

Obě základny mají shodné osy mezikol, kruhová vedení, piny rámu, otvory a kapsy M3, středový otvor i zahloubení zajišťovací podložky. Liší se jen vnější obrys 4mm desky mimo R124 mm; všechna geometrie nad deskou je totožná. Celkový rozměr obou je 248×248×9,65 mm včetně os.

- **Hranatá základna** má v každém rohu výkus 28×28 mm, měřený od teoretického rohu čtverce a procházející celou deskou. V první čtvrtině zabírá x=96–124 a y=96–124 mm.
- **Zaoblená základna** je průnik čtverce 248×248 mm s kruhem R136,5 mm kolem společného středu: téměř kruhová deska se čtyřmi rovnými boky. R136,5 je poloměr od středu, ne poloměr rohového zaoblení. Nejmenší stěna mezi kapsou matice M3 a obloukem je asi 2,77 mm. Zaoblená základna je vytištěná a s ostatními díly sedí a funguje.

Zaoblená základna vznikla kvůli kontrole zakázané zóny v Bambu Studiu. Ta podle [zdrojového kódu Bambu Studia](https://github.com/bambulab/BambuStudio/blob/master/src/libslic3r/Print.cpp) pracuje s konvexní obálkou půdorysu, která rohové výkusy hranaté základny překlene, takže samotné výkusy nepomohou. Rozměrový box zůstává u obou základen 248×248 mm. Report zaoblené základny uvádí geometrické příklady vycentrovaného dílu na plochách 250×250 a 256×256 mm se zakázanými rohovými obdélníky 18×28 a 28×28 mm; ve všech vyhovuje. Jiné zóny nebo profily mohou dát jiný výsledek, proto základnu vycentrujte a zkontrolujte v náhledu svého sliceru.

![Zaoblená základna proti hranaté](previews/base_rounded_comparison.png)

Každý rohový kryt drží dva šrouby M3. Jejich středy jsou v první čtvrtině (110,70) a (70,110) mm vzhledem ke středu základny, ostatní čtvrtiny jsou otočené o 90°, 180° a 270°. Základna má osm průchozích otvorů Ø3,40 mm a zespodu kapsy pro matice 5,80 mm přes plochy, kryt má odpovídající otvory Ø3,40 mm a zahloubení pro hlavy Ø6,20×2,90 mm. Piny, drážka držící C, úhlové značky i 10mm spodní podpěrný lem krytu jsou pro obě základny stejné.

![Výkusy a otvory M3 hranaté základny](previews/mount_detail.png)

## Označení a historie

v001 je první verze v tomto repozitáři. Odpovídá pracovní verzi V6 z předávacího textu [`docs/HANDOFF_cs.txt`](../docs/HANDOFF_cs.txt), doplněné o zaoblenou základnu; další verze budou v002, v003 a tak dál. Označení V1–V6 zůstává jen jako historie vývoje: v předávacím textu, v uložených reportech ve `reports/` (pocházejí z původních běhů kontrol, proto v nich zůstávají dřívější názvy kontrol i souborů, například `base.stl` nebo `v5_v6_scope.json`) a ve zmrazené kopii generátoru `src/reference_model.py`, kterou hlídá kontrolní součet SHA256. Referenční data v `reports/` (`gear_baseline.json`, `scope_baseline.json`, `base_circle_baseline.json`, `base_circle_preview_baseline.json`) mají jen nové názvy, obsah je původní.

## Soubory

- `src/city_of_tomorrow.py`: parametrický CadQuery generátor celého modelu, export a základní kontroly.
- `src/build_base_and_cover.py`: sestaví hranatou základnu a rohový kryt, ostatní díly převezme z `exports/` a zkontroluje celý model. Hranatou základnu ukládá jako `base_square.*`.
- `src/base_rounded.py` a `src/build_and_verify.py`: zaoblený obrys a sestavení zaoblené základny s kontrolami proti hranaté; ukládá `base_circle.*`. `src/reference_model.py` je jejich pomocná zmrazená kopie původního generátoru, samostatně se nespouští; od `src/city_of_tomorrow.py` se liší jen komentáři a texty reportu.
- `src/verify_frozen_gears.py`: porovnání ozubení s uloženou referencí.
- `src/verify_assembly_sections.py`: nezávislá kontrola průniků v řezech exportovaných STL.
- `src/verify_change_scope.py`: kontrola, že se proti předchozí pracovní verzi změnily jen povolené oblasti základny a krytu.
- `src/render_previews.py`, `src/render_mount_detail.py`, `src/render_preview.py`: náhledy ve `previews/`.
- `src/package_project.py`, `src/package_base.py`: kontrolní součty a archivy.
- `exports/`: STEP a STL každého tisknutelného dílu včetně obou základen, `complete_assembly.step` a `complete_assembly_reference.stl` (sestava s hranatou základnou).
- `reports/`: reporty kontrol; `verification_report_base_circle.json` patří zaoblené základně.
- `SHA256SUMS.txt`: kontrolní součty souborů složky; `SHA256SUMS_base_circle.txt`: součty souborů zaoblené základny.
- `requirements.txt` (a shodný `requirements_base_circle.txt`): závislosti Pythonu.

**Tiskněte pouze jednotlivé díly, nikoli společný referenční STL.** STEP sestavy obsahuje 21 plastových dílů a osmnáct jednoduchých referenčních těles šroubů/matic. Nejde o modelované závity a kovové díly se netisknou. Magnety v sestavě nahrazují prázdné kapsy.

## Kusovník

| Tisknutelný díl | STL | Počet |
|---|---|---:|
| základna s 12 osami a 12 piny rámu, hranatá, nebo zaoblená | `base_square.stl` nebo `base_circle.stl` | 1 |
| vnitřní kruh A | `ring_A.stl` | 1 |
| prostřední prstenec B | `ring_B.stl` | 1 |
| vnější prstenec C | `ring_C.stl` | 1 |
| malé mezikolo P18 | `idler_small.stl` | 6 |
| velké mezikolo P44 | `idler_large.stl` | 6 |
| spodní zajišťovací podložka A | `center_retainer.stl` | 1 |
| pevná čtvrtina vnějšího rámu | `corner_cover.stl` | 4 |

Celkem 21 výtisků. Čtyři kryty jsou stejné, při sestavení se pootočí o 90°.

| Nakupovaný materiál | Počet | Použití |
|---|---:|---|
| válcový magnet Ø6×2 mm | 24 | A 4×, B 8×, C 12× |
| šroub M3×10 s čočkovou hlavou ISO 7380-1 | 8 | rohové kryty, 2 na kryt |
| šroub M3×8 se zápustnou hlavou DIN 7991 | 1 | podložka A zespodu |
| běžná šestihranná matice M3, přibližně 5,5 mm přes plochy, tloušťka 2,4 mm | 9 | 8 v základně, 1 v A |
| vhodné lepidlo na magnety | dle potřeby | lepené kapsy, nikoli nosné spoje rámu |

Nepoužívejte místo předepsaných šroubů delší šrouby nebo vysokou válcovou hlavu bez kontroly: středový šroub by mohl zasáhnout do imbusového unašeče. Pojistná matice s nylonovým kroužkem není rozměrově shodná s běžnou maticí a do kapsy není určena.

Mapové sektory potřebují protikusy – další magnety nebo vhodné ocelové podložky. Při použití dalších magnetů ověřte jejich polaritu před lepením.

## Rozměry a vůle

| Parametr | Nominální rozměr |
|---|---:|
| základna | 248×248 mm, tloušťka 4 mm; hranatá s výkusy 28×28 mm, zaoblená s obrysem R136,5 mm |
| pevný rám / celkový půdorys sestavy | 280×280 mm |
| sestavená výška | 12,9 mm |
| A – viditelná plocha | R0–39,75 mm, Ø79,50 mm |
| B – viditelná plocha | R40,25–79,75 mm, radiální šířka 39,50 mm |
| C – viditelná plocha | R80,25–120 mm, radiální šířka 39,75 mm |
| mezery A–B / B–C | 0,50 / 0,50 mm radiálně |
| C včetně spodního skrytého lemu | Ø244 mm |
| jeden kryt rámu | půdorys 139,8×139,8 mm, výška 12,9 mm |
| spodní lem krytu | šířka 10 mm, přidaná výška 4 mm, spodek z=0 |
| modul / tlakový úhel / šířka zubů | 1,25 mm / 20° / 5 mm |
| celkový backlash jednoho záběru | 0,30 mm |
| pevná osa / otvor mezikola | Ø6,0 / Ø6,5 mm |
| kruhová vedení A/B/C | R14 / R50 / R115 mm |
| vodicí výstupek / drážka | šířka 1,2 / 1,6 mm; výška 1,2 / hloubka 1,5 mm |
| vůle kruhového vedení | 0,20 mm radiálně na stranu, 0,30 mm svisle |
| vůle nad mezikoly | 0,50 mm |
| dva skryté pásy B | 2 mm radiální přesah, tloušťka 1,10 mm |
| překrytí B lemy A/C | 1,50 mm, svislá vůle 0,30 mm |
| překrytí spodního lemu C rámem | 1,50 mm, svislá vůle 0,35 mm |
| boční vůle lemu C v rámu | 0,40 mm |
| spodní zajišťovací podložka A | Ø16×2,2 mm; svislá vůle v základně 0,30 mm |
| piny rámu / jejich otvory | Ø4,0 / Ø4,4 mm, 3 piny na čtvrtinu |
| magnetové kapsy | Ø6,30 mm, hloubka 2,10 mm |
| horní unašeč A | 6,30 mm přes plochy, hloubka 4 mm, pro imbus 6 mm |

Schválený rozměrový ústupek: nominální hranice R40/R80 se rozdělily o ±0,25 mm, aby vznikly skutečné mezery 0,5 mm. Proto pole nejsou všechna přesně 40 mm široká. Vnější viditelný poloměr R120 zůstává přesný. Ani lemy, ani vedení nesmějí pohyblivé prstence sevřít.

Vodicí drážka má šířku 1,6 mm a radiální vůli 0,2 mm na stranu: při vůli 0,3 mm by dvě sousední části mohly uzavřít 0,5mm mezeru. Nominální zbývající horní mezera při protilehlém krajním posunu je 0,1 mm. To nezahrnuje tiskové odchylky; kalibrace a kontrola otřepů jsou důležité.

U dřívějších prototypů byly malé vůle na čepech problematické. Rozměry Ø6,0/6,5 mm jsou přesto zvolené podle výslovné dohody; příjemný chod na konkrétní tiskárně není garantován jen digitálním rozměrem. Před kompletní montáží vyzkoušejte první vytištěné mezikolo na ose a případně nejprve odstraňte otřepy. Neměňte ve sliceru měřítko.

## Magnety a úhlové značky

Magnety jsou rozmístěny pravidelně: A 4× na R19,875, B 8× na R60, C 12× na R100,125 mm. Kapsy leží uprostřed radiální šířky horních ploch, nezasahují do zubů a mají vůli pro lepidlo. Nad mezikoly zůstává svislá vůle. Magnet tloušťky 2 mm leží 0,1 mm pod nominálním povrchem. Lepením magnetů nesmí vzniknout vyvýšené hrbolky.

Každý pevný kryt má osm vnitřních radiálních drážek po 10°, šířka 0,6 mm, hloubka 0,3 mm, délka 8 mm. Další čtyři směry určují společné hranice dílů: celkem 36 unikátních směrů, ne 40 zdvojených krajních čar. Čísla nejsou vytištěná; drážky lze zvýraznit fixem. Švy mezi kryty mají 0,4 mm.

## Tisk

Výchozí doporučení: tryska 0,4 mm, vrstva 0,20 mm, PLA nebo PETG, 4 perimetry, 5 horních/spodních vrstev, 20–30 % výplně. Zapněte podle kalibrace kompenzaci rozšířené první vrstvy (elephant foot), zvlášť u zubů, otvorů a pinů.

STL A/B/C i krytu jsou už pohledovou stranou dolů; ozubení a spodní konstrukce rostou nahoru. Obě základny, mezikola a zajišťovací podložka jsou také v hotové tiskové orientaci, základna spodní plochou na podložce a osami nahoru. STEP jednotlivých dílů zůstávají v přirozené konstrukční orientaci; kryt je souřadnicově vztažen ke středu města.

Podpěry nejsou zamýšlené, ale **před tiskem prohlédněte řezy ve sliceru**: mosty nad magnetovými kapsami, vodicí drážky, kapsy matic a krátké přesahy ozubené vrstvy. Maximální radiální přesah náběhu ozubení je 3,25 mm; přesah pásů B je 2 mm. Výsledek závisí na chlazení a nastavení mostů. Nedovolte podporám zanést funkční drážky.

Základna 248×248 mm má na podložce 250×250 pouze 1 mm na každé straně. Vycentrujte ji, vypněte vnější brim a ověřte dostupnou plochu sliceru; purge line/skirt nesmějí základně překážet. C se spodním lemem má Ø244 mm. Celek 280 mm se netiskne jako jeden kus; čtyři kryty se tisknou samostatně. Žádný jednotlivý díl nepřekračuje 248 mm.

## Montáž

1. Očistěte výtisky. Zkontrolujte mezikola na osách a kruhové drážky bez magnetů a bez utažených šroubů. Nic nesmí jít nasadit silou.
2. Do osmi spodních šestihranných kapes základny vložte běžné matice M3. Při montáži je lze dočasně přidržet páskou. Do A spusťte devátou matici horním imbusovým otvorem; musí dosednout do užší kapsy níže a nesmí zůstat v prostoru pro imbus.
3. Nasaďte všech šest malých a šest velkých mezikol na pevné osy. Osové směry jsou 0°, 60°, 120°, 180°, 240°, 300° v obou skupinách. Ve výchozí fázi je mezera mezi zuby mezikola na radiální kontaktní přímce; při usazování umožněte kolům lehce se pootočit.
4. **Nejdříve nasaďte B**, aby vnitřní a vnější ozubení zapadlo do mezikol a vodicí drážka do lišty R50. Jeho skryté pásy musí později zůstat pod A a C.
5. Nasaďte C na vedení R115; vnitřní horní lem C překryje vnější spodní pás B. Zkontrolujte záběr velkých mezikol.
6. Nasaďte A na vedení R14 a současně jeho spodní náboj do centrálního otvoru základny. Horní okraj A překryje vnitřní pás B. Před zajištěním vyzkoušejte ruční chod.
7. Přiložte čtyři kryty na jejich piny. Drážka po vnitřním obvodu krytů musí přikrývat spodní vnější lem C, ne tlačit na jeho horní plochu. Připevněte každý kryt dvěma M3×10 ISO 7380-1 do matice základny. Utahujte pouze lehce; plast nedeformujte. Piny slouží k poloze, šrouby k držení – nejsou určené k násilnému nalisování nebo lepení.
8. Podržte A/C při otočení sestavy. Zespodu vložte tištěnou zajišťovací podložku A do zahloubení základny. Přitáhněte ji M3×8 DIN 7991 do matice v A. Podložka dosedá na **otočný náboj A**, nikoli na základnu; po dotažení se podložka se šroubem musí otáčet s A a nesmí základnu svírat. Pokud nejde chod volně, nejprve zkontrolujte dosednutí, otřepy a skutečnou délku šroubu.
9. Vložte svůj imbus 6 mm shora a pomalu protočte mechanismus oběma směry bez velkého momentu. Ověřte zajištění opatrným otočením vzhůru nohama nad měkkou podložkou. Nepoužívejte zatíženou mapu při prvním testu.
10. Až po ověření chodu nalepte magnety do kapes. Přidejte mapové protikusy; mapové sektory nesmějí překlenout pohyblivé spáry tak, že spojí dva prstence. Rám lze nadále rozebrat vyšroubováním osmi šroubů.

Pořadí A→B→C nelze použít: spodní pás B nelze shora protlačit pod už nasazený lem A.

## Ověření a jeho hranice

Reporty ve `reports/` dokumentují tyto skutečně spuštěné digitální kontroly:

- přesný převod +4:−2:+1 a osové vzdálenosti;
- kompatibilitu šesti mezikol každého stupně a 24 fázových rovnic;
- záběry všech mezikol ve 385 polohách: kompletní otáčka C plus hustší vzorkování obou zubových period;
- radiální obálky podpěr, spojovacích prstenců a sousedních mezikol;
- vůle horních ploch, lemů, os, kruhového vedení a imbusového otvoru;
- zachování evolventních profilů proti uložené referenci;
- zpětné načtení každého jednotlivého STEP: validní BRep, jeden solid;
- všechny jednotlivé STL: watertight/manifold, konzistentní orientace, jeden propojený objem;
- půdorysy každého tisknutelného dílu;
- horizontální řezy skutečnými STL celé sestavy včetně referenčních šroubů/matic a další rotační polohy horních částí;
- porovnání proti předchozí pracovní verzi: zdrojové invarianty, dvanáct nezměněných STEP/STL souborů a vzorkované řezy základnou i krytem; změny jen v povolených oblastech;
- zaoblená základna: 47 kontrol proti hranaté (shodná rozhraní, změna jen v obvodu desky, validní STEP, uzavřené STL, obrys proti kruhu R136,5 mm).

Zaoblená základna je navíc vytištěná a s ostatními díly sedí a funguje. Digitální kontroly nejsou kontinuální matematický důkaz všech 3D poloh, simulace tření ani zkouška ve sliceru; používají nominální geometrii. Horní mezera 0,5 mm a vodicí vůle 0,2 mm vyžadují dobře seřízenou tiskárnu. Šest paralelních záběrů na každém stupni je citlivějších na tiskové odchylky. Nesnažte se překonat zadrhávání silou; nejprve vyzkoušejte jednotlivé výtisky a zkontrolujte otřepy a rozměry.

## Důležitý konstrukční ústupek

Středový náboj, podložka a šroub zajišťují A proti vypadnutí. Tím zabírají místo, které by jinak mohla použít hřídel motoru zespodu. Horní imbus 6 mm zůstává plně přístupný; případný motorový pohon by vyžadoval samostatný návrh tohoto středového rozhraní. Zubový převod to nemění.

## Znovuvygenerování

Skripty byly naposledy vyzkoušené 10. 12. 2026 s Pythonem 3.12, CadQuery 2.7.0 a závislostmi z `requirements.txt`.

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python src/build_base_and_cover.py      # hranatá základna a kryt, kontroly celého modelu
.venv/bin/python src/build_and_verify.py          # zaoblená základna
.venv/bin/python src/verify_frozen_gears.py
.venv/bin/python src/verify_change_scope.py
.venv/bin/python src/verify_assembly_sections.py
.venv/bin/python src/render_previews.py
.venv/bin/python src/render_mount_detail.py
.venv/bin/python src/render_preview.py
.venv/bin/python src/package_base.py
.venv/bin/python src/package_project.py
```

Ve Windows použijte `.venv\Scripts\python.exe`. Uživatelské a konstrukční parametry jsou na začátku hlavního zdroje. Změny rozměrů vyžadují nové exporty a všechny kontroly; při změně chráněných parametrů porovnání ozubení správně nahlásí FAIL. Neměňte měřítko STL ve sliceru a neměňte ozubení kvůli rozměrům mapy.

**Skripty zapisují své výstupy do této složky** (exporty, reporty, náhledy, kontrolní součty, archivy vedle složky). Dokud má v001 zůstat beze změny, spouštějte je na kopii složky. Nově vyexportované STEP/STL mají jiné bajty než uložené, i když je geometrie stejná. Úplně nový model všech dílů vytvoří přímo generátor `src/city_of_tomorrow.py`; základnu ale uloží pod názvem `base.*`, protože generátor hlídaný kontrolami ozubení se nemění. Kontrola rozsahu změn je úmyslně přísná a nové exporty ostatních dílů označí jako FAIL; referenční data v `reports/` neupravujte, abyste chybu zakryli.

Kontrola ozubení `src/verify_frozen_gears.py` porovnává bitově přesné otisky souřadnic profilů. Na Windows hlásí FAIL i u nezměněného generátoru, nejspíš kvůli rozdílům v posledních bitech výpočtu proti Linuxu, kde reference vznikla; ostatní kontroly na Windows procházejí. Balicí skript `package_project.py` po takovém FAIL odmítne zabalit složku.

Referenční rozměry hlav šroubů: [ISO 7380-1 M3 – Böllhoff](https://eshop-ro.boellhoff.com/out/media/pdf/ISO_7380-1_Stahl_10.9_Innensechskant___en.pdf), [DIN 7991 M3 – BelMetric](https://belmetric.com/content/A-PDF_Drawings/SF3X6SS.pdf). Kapsy jsou navrženy s vůlí, před montáží ale porovnejte konkrétní zakoupené díly.
