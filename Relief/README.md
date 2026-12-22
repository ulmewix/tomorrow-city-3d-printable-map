# Relief – plastické město na převodovku

Reliéf města v měřítku 1 : 50 000 (Ø240 mm), který se položí na horní plochy převodovky a otáčí se s nimi. Je to samostatný doplněk: `v001/` ani `v002/` se kvůli němu nemění a **nic z nich se nepřetiskuje**. Horní plochy A, B a C jsou v obou verzích stejné, reliéf tedy sedne na v001 i v002.

**Stav:** model je hotový a zkontrolovaný na počítači, vytištěné z něj zatím není nic. Začni zkušebním klínem.

![Reliéf na v002](previews/relief_on_v002.jpg)

## Co vytisknout

Soubory jsou v `exports/`, natočené pro tisk: deskou dolů, stavbami nahoru.

### 1. Zkušební klín

![Zkušební klín na v002](previews/relief_test_wedge.jpg)

Výřez od středu až k okraji, necelá desetina města s 389 stavbami. Stavby, kterými by řez procházel, na něm chybí. Ukáže, jestli reliéf na magnetech drží, jestli podložky padnou do drážky a jak čistě tiskárna zvládne nejmenší domy a špičky věží.

| STL | Počet |
|---|---:|
| `relief_A_test_segment.stl`, `relief_B_test_segment.stl`, `relief_C_test_segment.stl` | po 1 |
| `relief_osa.stl` | 3 |

Všechno se vejde na jednu podložku: 12 g filamentu, asi 50 min na rychlé tiskárně, 2 h na běžné. Podložky do něj vlep stejně jako do celého města (viz [Montáž](#montáž)), pod každý kousek jednu.

### 2. Celé město

| STL | Počet | Leží na | Filament | Čas: rychlá / běžná tiskárna |
|---|---:|---|---:|---:|
| `relief_A.stl` | 1 | kruhu A, R0–39,5 mm | 15 g | 1 h 25 min / 3 h 35 min |
| `relief_B.stl` | 1 | prstenci B, R40,5–79,5 mm | 39 g | 2 h 45 min / 6 h 30 min |
| `relief_C.stl` | 1 | prstenci C, R80,5–120 mm | 70 g | 3 h 15 min / 9 h 15 min |
| `relief_osa.stl` | 1 | otvoru pro imbus v kruhu A | – | zbude z klínu |

Časy jsou odhad z PrusaSliceru s obecným profilem (rychlá = 200–300 mm/s, běžná = 40–60 mm/s).

## Nastavení tisku

- Tryska 0,4 mm, měřítko **100 %**, materiál například PLA. Filament ať je suchý, vlhký mezi domy tahá vlákna.
- **Podpěry vypnuté**, i když slicer u drážky na podložky varuje před mosty nebo podpěry sám nabídne. Strop drážky nesou příčná žebírka a podpěry by z drážky nešly odstranit. *Thick bridges* nech vypnuté, silné mosty by drážku změlčily.
- **Vrstvy:** deska po 0,2 mm, od výšky 2 mm nahoru stavby po 0,08 mm. V Bambu Studiu: profil 0,20 mm, pravým tlačítkem na díl → *Height range Modifier* → rozsah 2 až 16 mm, výška vrstvy 0,08 mm. Jde i všechno po 0,08 mm, trvá to o desetinu až pětinu déle a strop drážky může vyjít hrubší.
- **Osu** tiskni po třech najednou, s okrajem (*brim*) 3 mm. Špička má jen Ø1 mm a mezi vrstvami musí stihnout vychladnout. Použij nejhezčí kus. U ostatních dílů okraj vypni, v drážce by překážel.
- **Barvy** nejsou nutné. Kdo chce, vymění filament ve dvou výškách: do 1,8 mm barva vody, 1,8–2,0 mm barva ulic, od 2,0 mm barva staveb. Řeka je jen v dílu B, u A a C stačí jedna výměna ve 2,0 mm.
- Díl B má 2 828 domů a slicer ho může počítat i několik minut, není to zaseknuté.

## Co je potřeba navíc

- 24 podložek M3 (Ø7×0,5 mm, DIN 125) z **pozinkované oceli**: A 4×, B 8×, C 12×. Běžné nerezové na magnetu skoro nedrží. Na zkušební klín stačí tři.
- Gelové vteřinové lepidlo nebo epoxid.
- Převodovka s vlepenými magnety Ø6×2 mm podle [`v001/README.md`](../v001/README.md).

## Montáž

![Spodní strana s podložkami](previews/relief_underside.jpg)

1. Natoč převodovku do polohy, ve které má město navazovat.
2. Každý magnet přelep kouskem tenké lepicí pásky, aby se na převodovku nedostalo lepidlo, a polož na něj podložku. Vystředí se sama.
3. Na podložky dej kapku lepidla a polož na ně díl reliéfu. Drážka je souvislá, takže díl jde natočit libovolně.
   - **C** zarovnej s vnějším okrajem prstence.
   - **B** drž od C 1 mm po celém obvodu, třeba proužky kartonu.
   - **A** vystředí Osa: provlékni ji otvorem v desce do otvoru pro imbus.
4. Než lepidlo zatuhne, natoč díly tak, aby ulice navazovaly. Oba oválné stadiony (jeden na B, druhý na C) leží vedle sebe těsně pod devátou hodinou. Na A je nádraží, velký areál přes celou šířku klínu u okraje, hned vlevo od dvanácté hodiny.
5. Díl zatiž, nech lepidlo zatuhnout, sundej ho a strhni pásky.

Reliéf se sundá obyčejným zvednutím. Osa drží vlastní vahou; po vytažení jde imbus 6 mm dál používat. Kdo imbus nepotřebuje, může ji kapkou lepidla přilepit k dílu A.

## Rozhraní s převodovkou

![Řez](previews/relief_section.png)

| Parametr | Rozměr |
|---|---:|
| horní plocha A, B, C ve v001 i v002 / ulice / vrchol Osy | z = 12,9 / 14,92 / 24,92 mm |
| tloušťka desky / nad drážkou | 2,02 / 1,23 mm |
| mezera mezi díly A–B a B–C, uprostřed na spárách převodovky R40 a R80 | 1,0 mm |
| vnější okraj reliéfu C / vnitřní okraj rámu | R120,0 / R120,5 mm |
| drážka na podložky: šířka × volná hloubka | 9,0 × 0,6 mm |
| drážka na poloměrech magnetů A / B / C | R19,875 / 60 / 100,125 mm |
| žebírka ve stropu drážky | 1,6 × 0,19 mm po 4 mm |
| čep Osy / otvor v desce A / otvor pro imbus | Ø6,0 / Ø6,4 / 6,3 mm |
| osazení Osy / sedlo v desce A, obojí pod 45° | Ø7,0 / Ø7,4 mm |
| délka čepu pod deskou / hloubka otvoru pro imbus | 3,6 / 4,0 mm |

Drážka je souvislá schválně. A, B a C nemají montážní značky a po každém složení převodovky stojí jejich magnety vůči sobě jinak. S jednotlivými kapsami by ulice na sebe navazovaly jen výjimečně.

## Model

- 1 mm = 50 m ve všech třech osách, výšky nejsou převýšené. Každá stavba je jeden řádek tabulky půdorysů, celkem 4 364; nic není přidané.
- Nejmenší stavba i stupeň věže má šířku 0,78 mm, nejnižší dům 0,4 mm na výšku, nejvyšší stavba 6 mm, Osa 10 mm.
- Popis města dovoluje stupně věží od 40 m (0,8 mm). Model je drží už od 39 m, jinak by 38 věží kvůli dvěma setinám milimetru přišlo o ustupující patra.
- STEP není: tisíce staveb by z něj udělaly obrovský soubor a k tisku není potřeba.

Díly vyrábí `src/build_relief.py` z tabulky půdorysů, která v repozitáři není. Stejná tabulka dá stejné soubory po bajtech, jejich součty jsou v `SHA256SUMS.txt`.

```bash
pip install -r Relief/requirements.txt
python Relief/src/build_relief.py CESTA/K/TABULCE.csv
python Relief/src/verify_relief.py CESTA/K/TABULCE.csv
```

## Co je ověřené

Kontroly běží nad hotovými STL a výsledek je v [`reports/verification_report.md`](reports/verification_report.md) (65 kontrol, všechny prošly):

- výška povrchu ve 4,4 milionu bodů proti tabulce a popisu, změřená je každá stavba; záměrně posunutý, chybějící i o jednu vrstvu vyšší dům kontrola odhalila,
- každý díl je jedno uzavřené těleso bez dutin, zkušební klín prošel stejnými kontrolami jako celek,
- díly se neprotínají s převodovkou ani mezi sebou, drážka leží nad všemi 24 magnety a podložky v ní projdou v každém natočení,
- složky `v001/` a `v002/` zůstaly beze změny.

Všechny soubory navíc prošly PrusaSlicerem 2.7 bez podpěr.

**Ověřené není:** skutečný tisk, síla magnetů přes podložky (odhad 1–3 N na podložku, největší díl váží 0,7 N), průhyb stropu drážky a tažení vláken mezi drobnými domy. Na to je zkušební klín.
