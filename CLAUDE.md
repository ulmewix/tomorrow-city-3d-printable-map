# Pokyny pro práci s tímto repozitářem

Komunikuj česky. Repozitář obsahuje mechanickou 3D tisknutelnou převodovku „Město zítřka“ (Python/CadQuery, exporty STEP/STL). Její díly jsou už fyzicky vytištěné.

Před každou úpravou modelu si přečti [`docs/HANDOFF_cs.txt`](docs/HANDOFF_cs.txt): je tam úplná historie vývoje (pracovní verze V1–V6, z nichž vznikla v001), rozhraní, vůle, kontroly a otevřené otázky. Jde o historický předávací text k 10. 12. 2026: jeho pokyny „zatím nic neupravuj“ a „tvůj první krok“ platily jen pro převzetí projektu, konkrétní úkol vždy zadává uživatel.

## Hlavní zásada: „Hlavně nic nerozbít.“

- `v001/` je zmrazená úvodní verze. Nikdy ji neupravuj, nepřepisuj ani znovu negeneruj. Shodu ověříš příkazem `sha256sum -c docs/v001_SHA256SUMS.txt`. Skripty v ní zapisují do vlastní složky (exporty, reporty, náhledy, SHA256SUMS, ZIP), proto je spouštěj jen na kopii mimo `v001/`.
- Měň jen výslovně zadané díly a vlastnosti. Žádné přidružené optimalizace, redesign ani změny vůlí jen proto, že by se zdály vhodnější.
- Ozubení je zmrazené: modul 1,25 mm, 20°, posunutí profilu 0, A36 / P18 / B72 a B88 / P44 / C176, osové kružnice R33,75 a R82,50 mm, 6 + 6 mezikol, jejich fáze i vzorkování profilu (INVOLUTE_SAMPLES = 10, TIP/ROOT_ARC_SAMPLES = 3).
- Vytištěné díly musí zůstat kompatibilní: zachovej souřadnice, průměry, výšky a tvary všech spojovacích a pohyblivých rozhraní.
- Nezměněné díly převezmi jako existující STEP/STL soubory shodné po bajtech. Znovu je neexportuj.
- Měřítko vždy 100 %.
- Skutečný konflikt vysvětli s konkrétním důkazem. Neřeš ho potichu změnou jiného dílu.
- Nové verze ukládej jako samostatné složky `v002/`, `v003/`… vedle `v001/`, nikdy do starší verze. Závislosti z `requirements.txt` automaticky nepovyšuj.
- Verze: novou podsložku hlavní verze (v002/, v003/…) vytvoř JEN když ji uživatel výslovně vyhlásí.
- Mezikroky a drobné úpravy jsou commity v rámci rozpracované verze, ne nové složky.
- Repo drž jednoduché, bez zbytečných pomocných nástrojů.

## Při každém předání napiš

1. co se změnilo,
2. co bylo ověřeno a jak,
3. co je potřeba přetisknout a co zůstává,
4. co zůstává neověřené.

## Technické poznámky

- `v001/` je první verze v jedné ucelené složce: celý model a k němu dvě základny na výběr, `exports/base_square.*` (hranatá) a `exports/base_circle.*` (zaoblená). Obě mají shodná rozhraní; ostatní díly jsou pro obě společné. Zaoblená základna je vytištěná a podle uživatele s ostatními díly sedí a funguje (10. 12. 2026). Verze se číslují v001, v002…; označení V1–V6 je jen historie (předávací text, uložené reporty, zmrazená kopie generátoru). Popis je v `v001/README.md`.
- Uživatel nechce žádné obnovování původních balíčků ani rozložení. Soubory zaoblené základny, které by kolidovaly, mají příponu `_circle` / `_base_circle`. Skripty, `README.md` a vnitřní SHA256SUMS jsou upravené na tyto názvy; modely, reporty a náhledy jsou původní. Uložené reporty ve `v001/reports/` jsou z původních běhů a používají dřívější názvy; neupravuj je ručně.
- Chráněné části generátoru `src/city_of_tomorrow.py` (funkce mimo `verify_model` a `write_markdown_report`, konstanty, ozubení) a celou kopii `src/reference_model.py` (bajtová kopie původního generátoru, SHA256 285c97fe…; od `city_of_tomorrow.py` se liší jen komentáři a texty reportu) neupravuj: hlídají je kontroly `verify_frozen_gears.py`, `verify_change_scope.py` a kontrola SHA256 v `build_and_verify.py`. Hranatou základnu sestavuje `src/build_base_and_cover.py` (ukládá `base_square.*`), zaoblenou `src/build_and_verify.py` (ukládá `base_circle.*`); úplné přegenerování přímo generátorem uloží základnu jako `base.*`. `src/reference_model.py` nespouštěj jako hlavní generátor.
- `.gitattributes` vypíná konverzi konců řádků pro všechny soubory. Neměň to: na Windows s `core.autocrlf=true` by se jinak měnily bajty STEP, zdrojů a reportů.
- STEP jednotlivých dílů jsou v konstrukční poloze, STL v tiskové orientaci (A/B/C a kryty pohledovou stranou dolů). Před porovnáním odstraň tiskový flip a posun.
- `BASE_RADIUS = 124` ve zdroji znamená polovinu šířky čtvercové základny 248 mm, ne kruhovou základnu R124.
- `v002/` je verze „rohová klička“ (uživatel ji vyhlásil 21. 12. 2026): celý model z v001 a k němu ruční pohon prstence C kličkou v jednom rohovém krytu. Jedna otáčka kličky = 1/18 otáčky C = dvě herní hodiny; jedna herní hodina = 1/36 otáčky C = jedna značka rámu. Díly převzaté z v001 jsou ve `v002/exports/` shodné po bajtech a znovu se neexportují (obyčejný rohový kryt pod jménem `corner_cover_v001`); `v002/src/city_of_tomorrow.py` je bajtová kopie generátoru z v001 a neupravuje se. Nové ozubení pohonu (modul 1,2 mm, 11 / 15 / 198 zubů, `v002/src/corner_crank.py`) je samostatné a zmrazeného ozubení se netýká. Terč je ve dvou variantách vedle sebe, tiskne se jedna: `crank_dial_v001` (důlek a kolík kličky) a `crank_dial_v002` (šest žeber, bez kolíku); označení V001 a V002 u terče jsou varianty dílu, ne verze modelu. Stejně tak rohové kryty: sada V001 (`corner_cover_v001`, `corner_cover_crank_v001`, tupý styk) a sada V002 (`corner_cover_v002`, `corner_cover_crank_v002`, bez spáry, zámek puzzle na každém styku); rám je vždy celý z jedné sady. Nové a změněné díly, sestavu a všechny kontroly dělá `v002/src/build_v002.py`; běží asi 25 minut a čte `v001/` a `docs/v001_SHA256SUMS.txt`. Úplné sestavení přepíše bajty všech generovaných dílů, proto po změně jednoho dílu exportuj jen ten: `build_v002.py --only DÍL`. Popis je ve `v002/README.md`.
- `Relief/` je samostatný doplněk, ne verze (uživatel ho zadal 22. 12. 2026): plastické město 1 : 50 000 ve čtyřech dílech `relief_A`, `relief_B`, `relief_C` a `relief_osa`, které leží na horních plochách kruhů a drží na jejich magnetech přes vlepené ocelové podložky. Z `v001/` a `v002/` nic nepřebírá a nic v nich nemění. Díly dělá `Relief/src/build_relief.py` z tabulky půdorysů, která v repozitáři není: repozitář je veřejný a popis města ani tabulka do něj bez výslovného souhlasu uživatele nepatří. Po každé změně spusť `Relief/src/verify_relief.py` (asi 20 s): počítá předepsané výšky nezávisle na generátoru a porovnává je s hotovými STL, kontroluje i usazení na dílech z v002. Pozor na písmena: A–L v popisu města jsou pásy města, A, B a C převodovky jsou kruhy; na kruhu A leží pásy A–D, na B pásy E–H, na C pásy I–L. Popis je v `Relief/README.md`.
