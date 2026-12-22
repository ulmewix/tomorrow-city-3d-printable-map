# Město zítřka – 3D tisknutelná převodovka pro kruhovou mapu

Nízká stolní převodovka pro FDM tisk, která slouží jako otočný podklad kruhové mapy. Tři souosé části – vnitřní kruh **A**, prostřední prstenec **B** a vnější prstenec **C** – se otáčejí kolem společné svislé osy v pevném poměru

**A : B : C = +4 : −2 : +1** (plus = po směru hodinových ručiček při pohledu shora).

Když se C otočí o 360° po směru hodinových ručiček, B se otočí o 720° proti směru a A o 1440° po směru. Pohon je ruční: otočením kterékoli části, imbusovým klíčem 6 mm zasunutým shora do kruhu A, nebo od verze v002 kličkou v rohu rámu. Model je parametrický (Python + CadQuery), výstupy jsou STEP a STL.

![Sestava v001](v001/previews/assembly_isometric.png)

## Mechanismus v kostce

- 1. stupeň: A36 (vnější ozubení) → 6× mezikolo P18 → B72 (vnitřní ozubení).
- 2. stupeň: B88 (vnější ozubení) → 6× mezikolo P44 → C176 (vnitřní ozubení).
- B je jeden tuhý díl s vnitřním i vnějším ozubením.
- Mezikola se volně otáčejí na pevných osách základny a kolem středu neobíhají – nejde o planetový převod.
- Modul 1,25 mm, tlakový úhel 20°, šířka zubů 5 mm, evolventní profily z vlastního generátoru.
- Viditelná mapová plocha má Ø240 mm, s pevným rámem ze čtyř rohových krytů 280×280 mm. Výška sestavy je 12,9 mm.
- Mapové díly na horních plochách drží magnety Ø6×2 mm (A 4×, B 8×, C 12×).

## Struktura repozitáře

| Cesta | Obsah |
|---|---|
| `v001/` | první verze v jedné ucelené složce: celý model a k němu dvě základny na výběr, hranatá a zaoblená; **dál se nemění** |
| `v001/README.md` | popis verze v001: obě základny, kusovník, rozměry, vůle, tisk, montáž a ověření |
| `v001/exports/` | STEP a STL všech dílů včetně obou základen (`base_square.*` hranatá, `base_circle.*` zaoblená) a sestavy |
| `v001/src/` | zdroj CadQuery a skripty pro sestavení, kontroly a náhledy |
| `v001/reports/`, `v001/previews/` | reporty kontrol a náhledy |
| `v002/` | druhá verze „rohová klička“: celý model s ručním pohonem prstence C kličkou v jednom rohovém krytu |
| `v002/README.md` | popis verze v002: co se proti v001 změnilo a co zůstalo, kusovník, tisk, montáž rohu s kličkou a ověření |
| `Relief/` | samostatný doplněk: plastické město 1 : 50 000 na horní plochy převodovky, sedí na v001 i v002 |
| `Relief/README.md` | popis reliéfu: co vytisknout, nastavení tisku, montáž, rozhraní a ověření |
| `docs/HANDOFF_cs.txt` | předávací text projektu k 10. 12. 2026: historie vývoje, zásady úprav, rozhraní, vůle a otevřené otázky |
| `docs/v001_SHA256SUMS.txt` | kontrolní součty všech souborů ve `v001/` |
| `CLAUDE.md` | pracovní zásady pro úpravy modelu s Claude Code |
| `LICENSE` | plné znění licence CC BY-NC 4.0 |

Verze se číslují v001, v002, v003 a tak dál, každá ve vlastní složce. Další vývoj navazuje na `v001/`, která zůstává jako neměnná reference. Označení V1–V6 v předávacím textu a v uložených reportech je historie vývoje před v001.

## Tisk v001

Ve složce `v001/exports/` je celý model a k němu dvě základny. **Vyberte si jednu základnu a tu vytiskněte**, všechny ostatní díly jsou pro obě stejné.

| Základna | Soubor | Obrys |
|---|---|---|
| hranatá | `v001/exports/base_square.stl` | čtverec 248×248 mm s výkusy 28×28 mm v rozích |
| zaoblená | `v001/exports/base_circle.stl` | čtverec 248×248 mm oříznutý kruhem R136,5 mm od středu |

Obě základny mají shodné osy mezikol, kruhová vedení, piny a úchyty M3 rámu i středové uložení, takže pasují ke stejným ostatním dílům. Zaoblená vznikla kvůli kontrole zakázané zóny v Bambu Studiu. Ta pracuje s konvexní obálkou půdorysu, takže rohové výkusy hranaté základny nemusejí pomoct. Rozměrový box zůstává u obou 248×248 mm. Zaoblená základna je už vytištěná a v praxi vyzkoušená: sedí a funguje s ostatními díly.

![Zaoblená základna proti hranaté](v001/previews/base_rounded_comparison.png)

Celý tisk:

| Tisknutelný díl | STL | Počet |
|---|---|---:|
| základna, jedna z variant výše | `base_square.stl` nebo `base_circle.stl` | 1 |
| vnitřní kruh A | `ring_A.stl` | 1 |
| prostřední prstenec B | `ring_B.stl` | 1 |
| vnější prstenec C | `ring_C.stl` | 1 |
| malé mezikolo P18 | `idler_small.stl` | 6 |
| velké mezikolo P44 | `idler_large.stl` | 6 |
| spodní zajišťovací podložka A | `center_retainer.stl` | 1 |
| rohový kryt rámu | `corner_cover.stl` | 4 |

Celkem 21 výtisků. Dokupuje se 24 magnetů Ø6×2 mm, 8 šroubů M3×10 ISO 7380-1, 1 šroub M3×8 DIN 7991 a 9 běžných matic M3.

- Tiskněte v měřítku **100 %**. Zmenšení by změnilo ozubení i vůle.
- `complete_assembly_reference.stl` se netiskne, je to jen kontrolní síť celé sestavy.
- Základna 248×248 mm se na podložku 250×250 mm vejde jen s rezervou 1 mm na každé straně.

Podrobný kusovník, rozměry, vůle, tisková doporučení a montážní postup jsou v [`v001/README.md`](v001/README.md).

## Verze v002 – rohová klička

![Roh s kličkou ve v002](v002/previews/crank_corner.png)

Ve složce `v002/` je celý model znovu, doplněný o kličku v jednom rohovém krytu. **Jedna otáčka kličky pootočí prstenec C o 1/18 otáčky, tedy o 20° neboli dvě herní hodiny** (jedna herní hodina = 1/36 otáčky C = jedna značka rámu). Terč s pastorkem o 11 zubech pohání přes mezikolo 198 zubů, které přibyly ve skrytém pásu na vnější stěně prstence C.

Proti v001 se změnil jen prstenec C a jeden rohový kryt, přibyly čtyři malé díly: destička s osami, mezikolo, terč a kolík kličky. Základny, kruh A, prstenec B, všech dvanáct mezikol, zajišťovací podložka a zbylé tři kryty jsou soubory z v001 shodné po bajtech, takže už vytištěné díly zůstávají. Kdo má v001 vytištěnou, tiskne znovu jen `ring_C.stl` a k němu `corner_cover_crank_v001.stl`, `crank_chassis.stl`, `crank_idler.stl` a jednu ze dvou variant terče: `crank_dial_v001.stl` s kolíkem kličky `crank_pin.stl`, nebo `crank_dial_v002.stl` se šesti žebry, který kolík nepotřebuje. Rohové kryty jsou ve dvou sadách: kryty V001 s tupým stykem jako ve v001, nebo kryty V002 (`corner_cover_v002.stl` 3× a `corner_cover_crank_v002.stl` 1×) bez spáry, které do sebe na stycích zapadají jako puzzle; se sadou V002 se tisknou všechny čtyři kryty. Nový nakupovaný materiál není potřeba.

Podrobnosti, tisk, montáž rohu a ověření jsou ve [`v002/README.md`](v002/README.md). Nový pohon je ověřený jen digitálně, vytištěný zatím není.

## Relief – plastické město

![Reliéf města na převodovce](Relief/previews/relief_on_v002.jpg)

Ve složce `Relief/` je doplněk ke kterékoli verzi: reliéf města ve čtyřech dílech, které leží na horních plochách A, B a C a otáčejí se s nimi. Drží na magnetech převodovky přes ocelové podložky M3 vlepené zespodu. Na převodovce se kvůli němu nic nemění ani nepřetiskuje. Součástí je malý zkušební klín, kterým je dobré začít. Podrobnosti jsou v [`Relief/README.md`](Relief/README.md). Reliéf je ověřený jen digitálně, vytištěný zatím není.

## Kontrola, že se v001 nezměnila

V Git Bash, Linuxu nebo macOS spusťte z kořene repozitáře:

```bash
sha256sum -c docs/v001_SHA256SUMS.txt
```

Na macOS bez GNU coreutils: `shasum -a 256 -c docs/v001_SHA256SUMS.txt`.

## Zdroj a znovuvygenerování

Zdroj je v Pythonu 3.12 s CadQuery 2.7.0, závislosti jsou ve `v001/requirements.txt`. Hranatou základnu sestavuje `v001/src/build_base_and_cover.py` a ukládá ji jako `base_square.*`, zaoblenou `v001/src/build_and_verify.py` jako `base_circle.*`. Celý postup je v [`v001/README.md`](v001/README.md).

**Skripty při spuštění přepisují své výstupy ve `v001/`** (exporty, reporty, náhledy, kontrolní součty). Dokud má v001 zůstat beze změny, spouštějte je na kopii složky.

## Stav ověření

Digitální kontroly v001 (převod, fáze mezikol, kolize zubů ve 385 polohách, vůle, validita STEP/STL, řezy sestavou) popisují reporty ve `v001/reports/`. Nejde o fyzické zkoušky: plynulost chodu, tření, pevnost zajištění ani chování na konkrétní tiskárně tím ověřené nejsou. Zaoblená základna je kromě digitálních kontrol vyzkoušená i fyzicky: autor ji vytiskl a s ostatními díly sedí a funguje.

Digitální kontroly v002 (nezměněné soubory z v001, nový převod a jeho záběr, rozsah změn prstence C a krytu, kolize a vůle v rohu, montážní dráha, validita STEP/STL) popisuje report ve `v002/reports/`. Nový pohon kličkou zatím nikdo nevytiskl ani nevyzkoušel.

## Licence

[Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/). Model smíte sdílet, upravovat a tisknout pro nekomerční účely s uvedením autora. Komerční využití, například prodej modelu nebo výtisků, licence nepovoluje; je možné jen se svolením autora. Toto shrnutí není právní text, rozhoduje plné znění v [`LICENSE`](LICENSE). Identifikátor SPDX: `CC-BY-NC-4.0`.

Autor: [ulmewix](https://github.com/ulmewix)
