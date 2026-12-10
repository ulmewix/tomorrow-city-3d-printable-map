# Město zítřka – 3D tisknutelná převodovka pro kruhovou mapu

Nízká stolní převodovka pro FDM tisk, která slouží jako otočný podklad kruhové mapy. Tři souosé části – vnitřní kruh **A**, prostřední prstenec **B** a vnější prstenec **C** – se otáčejí kolem společné svislé osy v pevném poměru

**A : B : C = +4 : −2 : +1** (plus = po směru hodinových ručiček při pohledu shora).

Když se C otočí o 360° po směru hodinových ručiček, B se otočí o 720° proti směru a A o 1440° po směru. Pohon je ruční: otočením kterékoli části, nebo imbusovým klíčem 6 mm zasunutým shora do kruhu A. Model je parametrický (Python + CadQuery), výstupy jsou STEP a STL.

![Sestava první verze](first_version/previews/assembly_isometric.png)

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
| `first_version/` | první verze v jedné ucelené složce: celý model a k němu dvě základny na výběr, hranatá a zaoblená; **dál se nemění** |
| `first_version/README.md` | popis první verze: obě základny, kusovník, rozměry, vůle, tisk, montáž a ověření |
| `first_version/exports/` | STEP a STL všech dílů včetně obou základen (`base_square.*` hranatá, `base_circle.*` zaoblená) a sestavy |
| `first_version/src/` | zdroj CadQuery a skripty pro sestavení, kontroly a náhledy |
| `first_version/reports/`, `first_version/previews/` | reporty kontrol a náhledy |
| `docs/HANDOFF_cs.txt` | předávací text projektu k 10. 12. 2026: historie vývoje, zásady úprav, rozhraní, vůle a otevřené otázky |
| `docs/first_version_SHA256SUMS.txt` | kontrolní součty všech souborů ve `first_version/` |
| `CLAUDE.md` | pracovní zásady pro úpravy modelu s Claude Code |
| `LICENSE` | plné znění licence CC BY-NC 4.0 |

Další vývoj navazuje na `first_version/`, která zůstává jako neměnná reference.

## Tisk první verze

Ve složce `first_version/exports/` je celý model a k němu dvě základny. **Vyberte si jednu základnu a tu vytiskněte**, všechny ostatní díly jsou pro obě stejné.

| Základna | Soubor | Obrys |
|---|---|---|
| hranatá | `first_version/exports/base_square.stl` | čtverec 248×248 mm s výkusy 28×28 mm v rozích |
| zaoblená | `first_version/exports/base_circle.stl` | čtverec 248×248 mm oříznutý kruhem R136,5 mm od středu |

Obě základny mají shodné osy mezikol, kruhová vedení, piny a úchyty M3 rámu i středové uložení, takže pasují ke stejným ostatním dílům. Zaoblená vznikla kvůli kontrole zakázané zóny v Bambu Studiu. Ta pracuje s konvexní obálkou půdorysu, takže rohové výkusy hranaté základny nemusejí pomoct. Rozměrový box zůstává u obou 248×248 mm. Zaoblená základna je už vytištěná a v praxi vyzkoušená: sedí a funguje s ostatními díly.

![Zaoblená základna proti hranaté](first_version/previews/base_rounded_comparison.png)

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

Podrobný kusovník, rozměry, vůle, tisková doporučení a montážní postup jsou v [`first_version/README.md`](first_version/README.md).

## Kontrola, že se první verze nezměnila

V Git Bash, Linuxu nebo macOS spusťte z kořene repozitáře:

```bash
sha256sum -c docs/first_version_SHA256SUMS.txt
```

Na macOS bez GNU coreutils: `shasum -a 256 -c docs/first_version_SHA256SUMS.txt`.

## Zdroj a znovuvygenerování

Zdroj je v Pythonu 3.12 s CadQuery 2.7.0, závislosti jsou ve `first_version/requirements.txt`. Hranatou základnu sestavuje `first_version/src/build_v6_from_v5.py` a ukládá ji jako `base_square.*`, zaoblenou `first_version/src/build_and_verify.py` jako `base_circle.*`. Celý postup je v [`first_version/README.md`](first_version/README.md).

**Skripty při spuštění přepisují své výstupy ve `first_version/`** (exporty, reporty, náhledy, kontrolní součty). Dokud má první verze zůstat beze změny, spouštějte je na kopii složky.

## Stav ověření

Digitální kontroly první verze (převod, fáze mezikol, kolize zubů ve 385 polohách, vůle, validita STEP/STL, řezy sestavou) popisují reporty ve `first_version/reports/`. Nejde o fyzické zkoušky: plynulost chodu, tření, pevnost zajištění ani chování na konkrétní tiskárně tím ověřené nejsou. Zaoblená základna je kromě digitálních kontrol vyzkoušená i fyzicky: autor ji vytiskl a s ostatními díly sedí a funguje.

## Licence

[Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/). Model smíte sdílet, upravovat a tisknout pro nekomerční účely s uvedením autora. Komerční využití, například prodej modelu nebo výtisků, licence nepovoluje; je možné jen se svolením autora. Toto shrnutí není právní text, rozhoduje plné znění v [`LICENSE`](LICENSE). Identifikátor SPDX: `CC-BY-NC-4.0`.

Autor: [ulmewix](https://github.com/ulmewix)
