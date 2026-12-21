# Město zítřka – v002 „rohová klička“

v002 je celý model z v001 doplněný o ruční pohon vnějšího prstence C kličkou v jednom rohovém krytu. Složka je úplná: obsahuje všechny díly včetně obou základen. Proti v001 se změnil jen prstenec C a jeden rohový kryt, čtyři malé díly přibyly. Terč, kterým se točí, je ve dvou variantách na výběr: s kolíkem kličky, nebo se žebry. Rohové kryty jsou ve dvou sadách na výběr: s tupým stykem jako ve v001, nebo bez spáry se zámkem puzzle. Všechno ostatní jsou soubory z v001 shodné po bajtech.

**Jedna otáčka kličky = 1/18 otáčky prstence C = 20° = dvě herní hodiny.** Jedna herní hodina je 1/36 otáčky C, tedy jedna značka rámu, a odpovídá jí půl otáčky kličky.

![Roh s kličkou](previews/crank_corner.png)

## Co se proti v001 změnilo a co zůstalo

| Díl | Soubor v `exports/` | Stav | Tisk pro majitele v001 |
|---|---|---|---|
| vnější prstenec C | `ring_C` | **změněn**: do vnější stěny přibylo 198 zubů ve skrytém pásu | 1× znovu |
| rohový kryt V001 s kličkou | `corner_cover_crank_v001` | **nový**: kryt z v001 s dutinou pro pohon a otvorem pro terč | 1×, nebo sada V002 |
| rohový kryt V002 se zámkem puzzle | `corner_cover_v002` | **nový**: kryt z v001 bez spáry, s výstupkem a výřezem zámku na koncích | 3×, jen se sadou V002 |
| rohový kryt V002 s kličkou | `corner_cover_crank_v002` | **nový**: kryt V002 s dutinou pro pohon a otvorem pro terč | 1×, jen se sadou V002 |
| destička s osami | `crank_chassis` | **nový** | 1× |
| mezikolo pohonu, 15 zubů | `crank_idler` | **nový** | 1× |
| terč V001 s pastorkem (11 zubů) a důlkem pro kolík | `crank_dial_v001` | **nový** | 1×, nebo terč V002 |
| terč V002 s pastorkem (11 zubů) a šesti žebry | `crank_dial_v002` | **nový** | 1×, nebo terč V001 |
| kolík kličky | `crank_pin` | **nový** | 1×, jen k terči V001 |
| zkušební výseč prstence C | `ring_C_test_segment` | **nový**, volitelný | podle uvážení |
| základna hranatá i zaoblená | `base_square`, `base_circle` | beze změny | ne |
| kruh A, prstenec B | `ring_A`, `ring_B` | beze změny | ne |
| malá a velká mezikola | `idler_small`, `idler_large` | beze změny | ne |
| zajišťovací podložka A | `center_retainer` | beze změny | ne |
| rohový kryt V001 | `corner_cover_v001` (ve v001 `corner_cover`) | beze změny, v sestavě už jen 3× | ne |

Do základny se nezasahuje. Nepřibyl žádný šroub, matice ani jiný nakupovaný díl. Kryt s kličkou drží stejné dva šrouby M3×10 jako dosud a může být v kterémkoli ze čtyř rohů, s hranatou i zaoblenou základnou. Z původní sestavy přestane být potřeba starý prstenec C a jeden ze čtyř rohových krytů, se sadou krytů V002 všechny čtyři kryty.

Původní ozubení modulu 1,25 mm (A36/P18/B72, B88/P44/C176) je beze změny a převod A:B:C = +4:−2:+1 platí dál. Při jedné otáčce kličky se C pootočí o 20°, B o 40° opačně a A o 80° ve směru C. Horní imbus 6 mm v kruhu A zůstává.

## Jak pohon funguje

![Otevřený roh](previews/crank_corner_open.png)

- V rohu krytu je terč Ø36 mm, zapuštěný 0,1 mm pod povrch rámu. U terče V001 se do důlku zasune kolík a vznikne klička s ramenem 11,5 mm; kolík jde vyjmout. Terč V002 má místo důlku žebra, viz [Dvě varianty terče](#dvě-varianty-terče).
- Terč má zespodu pastorek s 11 zuby. Ten otáčí mezikolem s 15 zuby a mezikolo zabírá do 198 zubů na vnější stěně prstence C. Převod je 198 : 11 = 18. Mezikolo převod nemění, jen překlenuje vzdálenost z rohu ke kruhu; díky němu se terč a prstenec C otáčejí stejným směrem.
- Nové ozubení má modul 1,2 mm a tlakový úhel 20°. Hlavy zubů na C jsou původní válcová stěna R120 mm, zuby jdou do hloubky 2,7 mm. Jsou jen v pásu vysokém 4,1 mm mezi spodním lemem a horní deskou prstence, takže shora nejsou vidět a viditelná plocha C zůstává Ø240 mm.
- Osa terče i sloupek mezikola stojí na jedné destičce. Osová vzdálenost obou nových kol je tím daná jedním výtiskem a nezávisí na montáži. Osa mezikola leží na R128 mm, v místě kolíku rámu na úhlopříčce; osa terče na R144,005 mm.
- Vůle zubů je stejná jako u původního ozubení: každý zub je ztenčený o 0,15 mm, tedy 0,30 mm na záběr.

Řez rohem po úhlopříčce, měřítko v milimetrech (vodorovně vzdálenost od středu města, svisle výška nad stolem): základna světle šedá, prstenec C modrý, destička tmavě šedá, mezikolo oranžové, terč žlutý, kolík červený, kryt šedomodrý.

![Řez rohem](previews/crank_corner_section.png)

### Dvě varianty terče

Terč se tiskne jen jeden. Obě varianty mají stejný pastorek, přírubu i otvor pro osu, takže sedí na stejnou destičku, do stejného krytu a montují se stejně. Liší se jen lícem, tedy tím, za co se terč otáčí: terč V001 má důlek pro kolík, terč V002 žebra.

| | Terč V001 | Terč V002 |
|---|---|---|
| soubor | `crank_dial_v001` | `crank_dial_v002` |
| otáčení | kličkou: kolík `crank_pin` v důlku, rameno 11,5 mm | prsty za šest žeber, kolík se netiskne |
| nad povrchem rámu | kolík 13,9 mm, jde vyjmout | žebra 3,9 mm, jsou součástí terče |
| líc terče | hladký, tiskne se na podložce | mezi žebry se tiskne ve vzduchu, vyjde hrubší |

![Roh s terčem V002](previews/crank_corner_dial_v002.png)

Žebra terče V002 jsou tři příčky přes střed po 60°. Hřbet je široký 3 mm a 4 mm nad lícem terče, po celé délce až k obvodu Ø36 mm. Boky i čela žeber jsou kolmé, u paty je náběh 1 mm pod 45° a hrany hřbetu jsou sražené 0,4 mm. Jedno žebro odpovídá 60° terče, tedy 20 herním minutám; tři žebra jsou jedna herní hodina, celá otáčka dvě.

### Proč je tu mezikolo a destička navíc proti studii

Studie pohonu počítala s jedním větším kolem přímo v rohu a s převodem 4,75. Požadovaný převod 18 potřebuje malý pastorek, a ten z rohu ke kruhu nedosáhne. Původních 190 zubů ze studie navíc nejde osmnácti dělit, proto má C 198 zubů modulu 1,2 mm (hlavy zubů vycházejí přesně na stávající stěnu R120). Destička je potřeba kvůli montáži: horní deska prstence C zuby překrývá, takže mezikolo do nich nejde spustit shora a musí se zasunout z boku.

## Dvě sady rohových krytů

Rám tvoří čtyři rohové kryty a je vždy celý z jedné sady. Kryty V001 jsou kryty z v001 s tupým stykem. Kryty V002 nemají spáru: každý sahá až k ose styku, takže se konce sousedních krytů dotýkají a kryty nejde k sobě přimáčknout. Na každém ze čtyř styků je navíc zámek puzzle: výstupek jednoho krytu zapadne do výřezu sousedního a drží kryty u sebe. Kryt V002 vedle krytu V001 nejde, výstupek by narazil do plného konce, proto se sady nemíchají.

| | Kryty V001 | Kryty V002 |
|---|---|---|
| soubory | `corner_cover_v001` 3×, `corner_cover_crank_v001` 1× | `corner_cover_v002` 3×, `corner_cover_crank_v002` 1× |
| styk sousedních krytů | tupý, spára 0,4 mm | bez spáry, konce se dotýkají, zámek puzzle |
| tisk pro majitele v001 | jen kryt s kličkou | všechny čtyři kryty |

![Zámek krytů V002](previews/corner_covers_v002.png)

Na obrázku je kryt V002 ze čtvrté čtvrtiny zvednutý nad své místo; jeho výstupek patří do výřezu krytu s kličkou.

Každý kryt V002 má výstupek na konci proti směru hodinových ručiček (při pohledu shora) a výřez na druhém konci. Všechny čtyři kryty tak zůstávají stejné a kryt s kličkou může být dál v kterémkoli rohu. Kryt V002 je kryt V001 prodloužený na obou koncích o 0,2 mm až k ose styku, s výstupkem a výřezem zámku; jinak se nezměnil, kolíky, šrouby, značky i spodní lemy zůstávají. Kryt V002 s kličkou má stejnou dutinu pro pohon jako kryt V001 s kličkou.

| Zámek krytů V002 | Nominální rozměr |
|---|---:|
| spára mezi kryty | 0 mm (kryty V001: 0,4 mm) |
| zámků na jeden styk | 1 |
| osa zámku, uprostřed šířky rámu mezi drážkou prstence C a vnějším okrajem | R131,2 mm |
| hlava / krček | Ø8,0 / 4,5 mm |
| střed hlavy / konec výstupku za osou spáry | 5,5 / 9,5 mm |
| zaoblení krčku u krytu, kde se výstupky nejsnáz lámou | r1,0 mm |
| zaoblení přechodu krčku do hlavy | r0,5 mm |
| vůle zámku dokola (kolíky rámu mají 0,2 mm) | 0,1 mm |
| náběh na spodních hranách výstupku i výřezu | 0,25 × 0,4 mm |
| výška výstupku | celý kryt, nad spodním lemem až ke stolu; výřez jde skrz |

Styk dvou krytů zůstává vidět jako tenká čára a dál slouží jako značka rámu; od vnitřního okraje rámu po zámek je rovný (7,35 mm). K sobě se kryty přimáčknout nedají, od sebe se mohou rozjet nejvýš o vůli zámku, asi 0,13 mm.

## Kusovník

| Tisknutelný díl | STL | Počet |
|---|---|---:|
| základna s 12 osami a 12 piny rámu, hranatá, nebo zaoblená | `base_square.stl` nebo `base_circle.stl` | 1 |
| vnitřní kruh A | `ring_A.stl` | 1 |
| prostřední prstenec B | `ring_B.stl` | 1 |
| vnější prstenec C s ozubením pro kličku | `ring_C.stl` | 1 |
| malé mezikolo P18 | `idler_small.stl` | 6 |
| velké mezikolo P44 | `idler_large.stl` | 6 |
| spodní zajišťovací podložka A | `center_retainer.stl` | 1 |
| pevná čtvrtina vnějšího rámu, sada V001, nebo V002 | `corner_cover_v001.stl` nebo `corner_cover_v002.stl` | 3 |
| čtvrtina rámu s kličkou, ze stejné sady | `corner_cover_crank_v001.stl` nebo `corner_cover_crank_v002.stl` | 1 |
| destička s osami | `crank_chassis.stl` | 1 |
| mezikolo pohonu | `crank_idler.stl` | 1 |
| terč s pastorkem, jedna ze dvou variant | `crank_dial_v001.stl` nebo `crank_dial_v002.stl` | 1 |
| kolík kličky, jen k terči V001 | `crank_pin.stl` | 1 |

Celkem 25 výtisků s terčem V001, 24 s terčem V002. Nakupovaný materiál je stejný jako u v001: 24 magnetů Ø6×2 mm (A 4×, B 8×, C 12×), 8 šroubů M3×10 ISO 7380-1, 1 šroub M3×8 DIN 7991 a 9 běžných matic M3. Nový prstenec C potřebuje svých 12 magnetů; pokud jsou ve starém prstenci už nalepené, je potřeba je přenést, nebo koupit nové.

`complete_assembly.step` a `complete_assembly_reference.stl` ukazují celou sestavu s hranatou základnou (stejně jako ve v001) a kličkou v první čtvrtině, s terčem V001 a kryty V001. **Netisknou se.**

## Rozměry a vůle pohonu

Všechno, co tu není uvedené, platí podle [`v001/README.md`](../v001/README.md).

| Parametr | Nominální rozměr |
|---|---:|
| modul / tlakový úhel nového ozubení | 1,2 mm / 20° |
| počty zubů pastorek / mezikolo / C | 11 / 15 / 198 |
| posunutí profilu pastorek / mezikolo / C | +0,200 / +0,168 / 0 |
| osová vzdálenost mezikolo–C | 128,000 mm |
| osová vzdálenost pastorek–mezikolo | 16,005 mm |
| zubový pás na C | R117,3–120 mm, výška 4,1 mm |
| šířka zubů mezikola / pastorku | 3,2 / 3,4 mm |
| vůle zubů jednoho záběru | 0,30 mm (2× 0,15 mm) |
| osa terče / otvor terče | Ø6,0 / Ø6,5 mm |
| sloupek mezikola / otvor mezikola | Ø9,5 / Ø10,0 mm |
| terč: viditelný průměr / otvor v krytu | Ø36 / Ø37 mm, mezera 0,5 mm dokola |
| terč: příruba pod krytem / zdvih terče | Ø38 mm / 0,4 mm |
| svislá vůle mezikola | 0,2 mm |
| kolík kličky: čep / důlek v terči V001 | Ø5,0×2,2 / Ø5,2×2,4 mm |
| kolík kličky: držadlo | Ø8 mm, 14 mm nad terčem |
| terč V002: žebra | 6 (tři příčky přes střed), hřbet 3 mm, 4 mm nad lícem terče |
| terč V002: náběh u paty / sražení hran hřbetu | 1 mm pod 45° / 0,4 mm |
| destička | tloušťka 2 mm, půdorys 56×56 mm, výška s osou 7,2 mm |
| destička v krytu | boční vůle 0,3 mm, svislá 0,1 mm, miska terče 0,2 mm |
| otvory destičky pro šrouby M3 | Ø4,0 mm |
| destička od lemu prstence C | 0,5 mm |

Destička leží na základně pod krytem. Směrem ke kruhu ji zastaví kolík rámu na úhlopříčce (doraz v drážce pod sloupkem mezikola), směrem ven ji drží kapsa krytu kolem misky terče. Mezikolo má široký otvor, aby kolík základny při zasouvání zůstal uvnitř něj.

## Tisk

Platí doporučení z v001: tryska 0,4 mm, vrstva 0,20 mm, PLA nebo PETG, 4 perimetry, měřítko 100 %, kompenzace rozšířené první vrstvy zapnutá. Podpěry nejsou zamýšlené. Všechny STL jsou v tiskové poloze.

| STL | Poloha na podložce | Na co se podívat ve sliceru |
|---|---|---|
| `ring_C.stl` | pohledovou stranou dolů, jako ve v001 | nad každou ze 198 zubových mezer se tiskne lem jako krátký most: rozpětí 3,0 mm mezi zuby, hloubka mezery 2,7 mm |
| `corner_cover_crank_v001.stl` | pohledovou stranou dolů, jako ve v001 | žádné nové převisy |
| `corner_cover_v002.stl`, `corner_cover_crank_v002.stl` | pohledovou stranou dolů, jako ve v001 | zámek nepřidává převisy; vůle zámku je jen 0,1 mm, viz níže |
| `crank_chassis.stl` | destičkou dolů, osy nahoru | most 4,6 mm nad drážkou ve sloupku mezikola |
| `crank_idler.stl` | naplocho, je souměrné | první vrstva nesmí zuby rozšířit |
| `crank_dial_v001.stl` | lícem dolů, pastorek nahoru | strop důlku pro kolík, Ø5,2 mm |
| `crank_dial_v002.stl` | žebry dolů, pastorek nahoru | líc mezi žebry se tiskne ve vzduchu ve výšce 4 mm: 6 polí po 91 mm² (53 % líce), mosty od žebra k žebru s rozpětím do 13,5 mm |
| `crank_pin.stl` | držadlem dolů, čep nahoru | malá styčná plocha, případně lem (brim) |
| `ring_C_test_segment.stl` | jako prstenec C | totéž co u prstence C |

**Do zubových mezer prstence C nedávejte podpěry**, nešly by vyndat. Pokud podpěry používáte, nastavte je jen od podložky. Lem prstence C se už ve v001 tiskl jako převis 2 mm; nové jsou jen mosty mezi zuby pod ním. Mezi lemem a spodní hranou mezikola je 0,6 mm místa, takže mírně prověšený most nevadí.

Terč V002 je navržený pro tisk bez podpěr. Na podložce leží jen hřbety žeber, asi 225 mm²; při horší přilnavosti pomůže lem (brim). Líc mezi žebry je spodní strana mostů a vyjde hrubší než líc terče V001; je to vada vzhledu, na chod nemá vliv. Podpěry jen od podložky by líc mohly zlepšit, vyzkoušené to není.

Konce krytů V002 jsou navržené bez vůle, sousední kryty se jimi dotýkají. Pokud tiskárna díly mírně zvětšuje, rám se o to roztáhne (kolíky základny mají v otvorech krytů vůli 0,2 mm); kdyby kryty přesto nešly nasadit, stačí konce lehce přebrousit. Vůle zámku krytů V002 je 0,1 mm dokola, záměrně malá, aby zámek rám ztužil. Pohledová strana krytu leží na podložce, takže rozšířená první vrstva by výstupek u ní rozšířila a výřez zúžila: nechte zapnutou kompenzaci první vrstvy, jak doporučuje v001. Jak těsně zámek vyjde, záleží na tiskárně. Před tiskem všech čtyř krytů jde vůle vyzkoušet: ve sliceru z jednoho krytu V002 odřízněte oba konce se zámkem (nástroj Řez / Cut) a vytiskněte jen je. Výstupek jednoho konce patří do výřezu druhého.

Vodorovné plochy dutiny krytu a výšky destičky, mezikola a terče leží na hranicích vrstev 0,20 mm. Při jiné výšce vrstvy se svislé vůle 0,1–0,4 mm mohou o zlomek vrstvy změnit.

### Zkouška před tiskem celého prstence C

Prstenec C je největší výtisk. Zuby jdou předem vyzkoušet na výseči `ring_C_test_segment.stl` (50° prstence, asi 6 cm³ místo 107 cm³). Postup se stávající sestavou z v001: sundat všechny čtyři kryty, zvednout starý prstenec C, do rohu položit výseč na vedení R115, sestavit roh s kličkou podle návodu níže a točit. Výseč se musí při otáčení kličkou plynule posouvat oběma směry.

## Montáž rohu s kličkou

![Rozložený roh](previews/crank_corner_exploded.png)

Zbytek modelu se sestavuje podle [`v001/README.md`](../v001/README.md). Tři obyčejné kryty mohou zůstat na místě, prstenec C při montáži rohu zůstává v základně.

1. Výměna prstence C: sundejte kryty, zvedněte starý prstenec C a nasaďte nový stejně jako ve v001. Tři obyčejné kryty vraťte, se sadou V002 nasaďte tři kryty `corner_cover_v002`.
2. Na destičku nasaďte mezikolo na široký sloupek a terč na tenkou osu. Zuby pastorku a mezikola do sebe musí zapadnout.
3. Destičku s oběma koly položte do rohu na základnu tak, aby kolík základny na úhlopříčce vešel zespodu do drážky ve sloupku mezikola. Destička je přitom asi 3 mm od prstence.
4. Zasuňte destičku ke kruhu až na doraz. Terčem přitom pootáčejte, aby zuby mezikola vklouzly do zubů prstence. Nic netlačte silou.
5. Shora nasaďte kryt s kličkou na dva kolíky základny. Terč projde otvorem krytu, terč V002 i se žebry, a kryt musí dosednout na základnu. U krytů V002 přitom výstupek krytu s kličkou vejde do výřezu jednoho souseda a jeho výřez přes výstupek druhého.
6. Přišroubujte kryt dvěma šrouby M3×10, procházejí oky destičky. Utahujte lehce.
7. U terče V001 zasuňte kolík do důlku v terči. Pokud je kolík v důlku volný, stačí kapka lepidla; pokud nejde zasunout, lehce obruste čep. Terč V002 kolík nemá, točí se za žebra. Protočte mechanismus oběma směry.

Rozebrání jde opačně: dva šrouby, kryt, destičku odsunout od prstence a zvednout.

Kryty V002 se nasazují v libovolném pořadí, vždy svisle shora, a sundávají se svisle nahoru; do strany je zámek nepustí.

## Ověření a jeho hranice

`src/build_v002.py` po sestavení načte zpět soubory z `exports/` a kontroluje přímo je. Výsledky jsou v [`reports/verification_report.md`](reports/verification_report.md):

- složka `v001/` je beze změny (54 souborů proti `docs/v001_SHA256SUMS.txt`), 16 převzatých STEP/STL je shodných po bajtech s v001 (obyčejný kryt pod jménem `corner_cover_v001`), generátor `city_of_tomorrow.py` také; kontrola zmrazeného ozubení `verify_frozen_gears.py` prochází;
- převod 198 : 11 = 18, smysl otáčení, osové vzdálenosti, součinitel trvání záběru, rezerva evolventy, hlavová vůle a šířka hlav zubů;
- záběr všech tří kol ve 2D: jemně přes jednu rozteč a ve všech 990 kombinacích zubů, bez překryvu a s boční vůlí 0,14 mm; navíc při změně osové vzdálenosti o −0,2 až +0,4 mm;
- nový prstenec C proti souboru z v001: nic nepřibylo, ubylo přesně 198 zubových mezer uvnitř pásu; vnitřní ozubení C176, horní deska, lem, vodicí drážka a magnetové kapsy jsou tedy stejné;
- kryt s kličkou proti krytu z v001: nic nepřibylo, ubylo jen v dutině pohonu; otvory kolíků 20° a 70°, otvory a zahloubení šroubů, všech osm značek a spodní lemy jsou beze změny;
- každý nový STEP: validní, jeden solid, odpovídá zdroji; každý nový STL: uzavřený, jedno těleso, objem a obrys podle STEP, vejde se na podložku;
- roh ve 3D na exportovaných dílech: záběr v osmi polohách jedné rozteče, celá otáčka terče, vůle ke všem sousedním dílům s oběma základnami, šrouby a maticemi, zajištění terče a mezikola, doraz destičky;
- montážní dráha: spuštění destičky s koly vedle prstence, zasunutí ke kruhu a nasazení krytu shora bez kolize;
- terč V002: pod lícem je shodný s terčem V001 až na zaplněný důlek; žebra mají zadané rozměry (řezy ve třech výškách, šest stejných žeber, nic nepřesahuje Ø36 mm); celá otáčka mezi okolními díly, uložení a zdvih, montážní dráha a nasazení krytu přes žebra bez kolize;
- kryty V002 proti krytům V001: přibyly jen konce po osu styku (0,2 mm s průřezem konce krytu) a výstupek, ubyl jen výřez zámku, oba kryty mají stejný zámek; zámek má zadané rozměry (řezy ve dvou výškách); čtyři kryty V002 se na všech čtyřech stycích dotýkají bez překryvu a výstupek má ve výřezu vůli 0,1 mm dokola; soused se ke krytu s kličkou neposune vůbec, podél styku o 0,1 mm a od něj o 0,13 mm; nasazení krytu shora v obou pořadích bez kolize; se základnami, šrouby, maticemi a s pohonem v krytu s kličkou stejné vůle jako u krytů V001;
- tisknutelnost: proti v001 přibyly na prstenci C jen stropy 198 zubových mezer, kryty nemají nové převisy, nové díly mají jen uvedené mosty;
- soubor sestavy: 25 plastových dílů a 18 referenčních šroubů a matic.

Kontroly používají nominální geometrii. **Fyzicky ověřeno není nic z nového pohonu**: jak se vytisknou zuby modulu 1,2 mm a mosty nad zubovými mezerami, jak vyjde líc terče V002 mezi žebry, skutečná vůle a plynulost záběru, síla potřebná na kličce nebo na žebrech, držení kolíku v důlku ani opotřebení. Podle odhadu ze studie pohonu (asi 0,13 N·m na prstenci C) vychází síla na kličce kolem 1 N; změřené to není. Doporučený první krok je proto zkušební výseč. Vytištěné nejsou ani kryty V002: jak vyjdou konce bez spáry a vůle zámku 0,1 mm, se ukáže až na tiskárně.

## Soubory

- `src/city_of_tomorrow.py`: generátor z v001, shodný po bajtech. Nemění se.
- `src/corner_crank.py`: nové díly pohonu, obě změny (zuby na C, dutina krytu) a zámek puzzle krytů V002. Staví na generátoru z v001 a nic v něm nepřepisuje.
- `src/build_v002.py`: sestaví a vyexportuje nové a změněné díly, sestavu a spustí všechny kontroly.
- `src/verify_frozen_gears.py` a `reports/gear_baseline.json`: kontrola zmrazeného ozubení z v001, shodná po bajtech.
- `src/render_previews.py`: náhledy ve `previews/`.
- `exports/`: STEP a STL všech dílů a sestava. `SHA256SUMS.txt`: kontrolní součty exportů.
- `reports/`: `verification_report.md` a `.json`, `gear_preservation.json`.

## Znovuvygenerování

Skripty byly naposledy vyzkoušené 21. 12. 2026 s Pythonem 3.12, CadQuery 2.7.0 a závislostmi z `requirements.txt` (stejné jako u v001). Spouštějí se ze složky `v002/` uvnitř repozitáře, protože se porovnávají s `../v001/` a `../docs/v001_SHA256SUMS.txt`.

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python src/build_v002.py                # sestavení, export a kontroly, asi 25 minut
.venv/bin/python src/build_v002.py --verify-only  # jen kontroly uložených exportů
.venv/bin/python src/build_v002.py --only crank_dial_v002  # export jen jmenovaného dílu a kontroly
.venv/bin/python src/render_previews.py
```

Úplné sestavení přepíše exporty deseti generovaných dílů a sestavy novými bajty (STEP obsahuje čas vytvoření) a zapíše nové `SHA256SUMS.txt`. Převzaté díly z v001 skript jen čte. Volba `--verify-only` exporty nemění a navíc ověří, že odpovídají uloženým součtům. Volba `--only` vyexportuje jen jmenované díly a soubory ostatních dílů i sestavy nechá, jak jsou; tak byly 21. 12. 2026 doplněny terč V002 a kryty V002, aniž se změnil jediný bajt ostatních exportů.
