# Kontrolní report – reliéf města 1 : 50 000

**Celkový výsledek automatických kontrol: PASS** (65 kontrol, 0 neprošlo)

Kontroly běží nad hotovými soubory STL ze složky `exports/` a nad díly z `v002/exports/`. Vytvořil je `src/verify_relief.py`, který s generátorem nesdílí žádný kód: předepsanou výšku počítá v rastru po 0,1 mm přímo z tabulky a z popisu tvarů a porovnává ji s povrchem STL při pohledu shora (tolerance 0,02 mm do strany a 0,01 mm na výšku).

Výpočet nic neříká o tom, jak díly vyjdou z tiskárny a jak silně drží magnety.

## Tabulka půdorysů

| Kontrola | Stav | Naměřeno |
|---|:---:|---|
| počty podle popisu | PASS | 4364 staveb v 428 sektorech, SHA-256 tabulky c5ad02296c39bd6a… |
| parcely se nepřekrývají | PASS | 0 překryvů |
| nejmenší šířka stavby i stupně | PASS | 39,1 m = 0,78 mm |

## Soubory STL

| Kontrola | Stav | Naměřeno |
|---|:---:|---|
| relief_A.stl | PASS | uzavřená síť, 1 těleso, 12,78 cm³, 79,0 × 79,0 × 8,0 mm |
| relief_B.stl | PASS | uzavřená síť, 1 těleso, 30,96 cm³, 159,0 × 159,0 × 4,4 mm |
| relief_C.stl | PASS | uzavřená síť, 1 těleso, 56,52 cm³, 240,0 × 240,0 × 3,4 mm |
| relief_osa.stl | PASS | uzavřená síť, 1 těleso, 0,19 cm³, 7,0 × 7,0 × 15,6 mm |
| relief_A_test_segment.stl | PASS | uzavřená síť, 1 těleso, 1,18 cm³, 36,5 × 22,8 × 5,2 mm |
| relief_B_test_segment.stl | PASS | uzavřená síť, 1 těleso, 2,86 cm³, 42,1 × 45,9 × 4,4 mm |
| relief_C_test_segment.stl | PASS | uzavřená síť, 1 těleso, 5,33 cm³, 45,6 × 69,3 × 3,0 mm |

## Povrch města proti popisu a tabulce

| Kontrola | Stav | Naměřeno |
|---|:---:|---|
| reliéf A: výška povrchu proti popisu a tabulce | PASS | 485340 bodů, neodpovídá 0, největší odchylka 0,0070 mm |
| reliéf A: každá stavba je změřená | PASS | 437 staveb, nejméně bodů 289 (C2.3) |
| reliéf A: uvnitř není dutina | PASS | objem z pohledů 12,780 cm³, objem sítě 12,782 cm³ |
| reliéf A: drážka je volná po celé délce | PASS | R19,875 ± 4,5 mm, nejmenší volná hloubka 0,600 mm |
| reliéf A: nejmenší tloušťka desky | PASS | 1,23 mm (nad drážkou) |
| reliéf B: výška povrchu proti popisu a tabulce | PASS | 1468793 bodů, neodpovídá 0, největší odchylka 0,0008 mm |
| reliéf B: každá stavba je změřená | PASS | 2828 staveb, nejméně bodů 109 (E4.4) |
| reliéf B: uvnitř není dutina | PASS | objem z pohledů 30,957 cm³, objem sítě 30,959 cm³ |
| reliéf B: drážka je volná po celé délce | PASS | R60,000 ± 4,5 mm, nejmenší volná hloubka 0,600 mm |
| reliéf B: nejmenší tloušťka desky | PASS | 1,23 mm (nad drážkou) |
| reliéf C: výška povrchu proti popisu a tabulce | PASS | 2485575 bodů, neodpovídá 0, největší odchylka 0,0008 mm |
| reliéf C: každá stavba je změřená | PASS | 1099 staveb, nejméně bodů 257 (L30.1) |
| reliéf C: uvnitř není dutina | PASS | objem z pohledů 56,516 cm³, objem sítě 56,518 cm³ |
| reliéf C: drážka je volná po celé délce | PASS | R100,125 ± 4,5 mm, nejmenší volná hloubka 0,600 mm |
| reliéf C: nejmenší tloušťka desky | PASS | 1,23 mm (nad drážkou) |

## Zkušební klín: jen celé stavby, jinak stejné kontroly

| Kontrola | Stav | Naměřeno |
|---|:---:|---|
| klín A: nic mimo výřez | PASS | 33,75° z kruhu |
| klín A: výška povrchu proti popisu a tabulce | PASS | 45359 bodů, neodpovídá 0, největší odchylka 0,0000 mm |
| klín A: každá stavba je změřená | PASS | 34 staveb, nejméně bodů 296 (C12.4) |
| klín A: uvnitř není dutina | PASS | objem z pohledů 1,180 cm³, objem sítě 1,180 cm³ |
| klín A: drážka je volná po celé délce | PASS | R19,875 ± 4,5 mm, nejmenší volná hloubka 0,600 mm |
| klín A: nejmenší tloušťka desky | PASS | 1,23 mm (nad drážkou) |
| klín B: nic mimo výřez | PASS | 33,75° z kruhu |
| klín B: výška povrchu proti popisu a tabulce | PASS | 137546 bodů, neodpovídá 0, největší odchylka 0,0005 mm |
| klín B: každá stavba je změřená | PASS | 258 staveb, nejméně bodů 110 (E25.2) |
| klín B: uvnitř není dutina | PASS | objem z pohledů 2,860 cm³, objem sítě 2,860 cm³ |
| klín B: drážka je volná po celé délce | PASS | R60,000 ± 4,5 mm, nejmenší volná hloubka 0,600 mm |
| klín B: nejmenší tloušťka desky | PASS | 1,23 mm (nad drážkou) |
| klín C: nic mimo výřez | PASS | 33,75° z kruhu |
| klín C: výška povrchu proti popisu a tabulce | PASS | 232860 bodů, neodpovídá 0, největší odchylka 0,0006 mm |
| klín C: každá stavba je změřená | PASS | 97 staveb, nejméně bodů 426 (I50.3) |
| klín C: uvnitř není dutina | PASS | objem z pohledů 5,329 cm³, objem sítě 5,330 cm³ |
| klín C: drážka je volná po celé délce | PASS | R100,125 ± 4,5 mm, nejmenší volná hloubka 0,600 mm |
| klín C: nejmenší tloušťka desky | PASS | 1,23 mm (nad drážkou) |

## Kontrolní rozměry z popisu

| Kontrola | Stav | Naměřeno |
|---|:---:|---|
| střední věž, vrchol 10 mm | PASS | 10,00 mm nad ulicí |
| nejvyšší stavba v A4, 6 mm | PASS | 6,00 mm nad ulicí |
| nádraží D16, 4,8 mm | PASS | 4,80 mm nad ulicí |
| největší hangáry v K11, 1,4 mm | PASS | 1,40 mm nad ulicí |
| nejnižší bloky, 0,4 mm | PASS | 0,40 mm (výška z rastru viz výše) |
| vodní pole mezi mosty, 64 | PASS | 64 |

## Usazení na převodovce (díly z v002)

| Kontrola | Stav | Naměřeno |
|---|:---:|---|
| reliéf A leží na kruhu A a neprotíná ho | PASS | průnik 0,000 mm³, vršek kruhu z = 12,90 mm |
| drážka reliéfu A leží nad magnety | PASS | 4 kapes Ø6,3 mm na R19,875 mm, odchylka 0,000 mm |
| podložky projdou drážkou A v každém natočení | PASS | podložka Ø7 × 0,55 mm po celém obvodu, průnik 0,000 mm³ |
| reliéf B leží na kruhu B a neprotíná ho | PASS | průnik 0,000 mm³, vršek kruhu z = 12,90 mm |
| drážka reliéfu B leží nad magnety | PASS | 8 kapes Ø6,3 mm na R60,000 mm, odchylka 0,000 mm |
| podložky projdou drážkou B v každém natočení | PASS | podložka Ø7 × 0,55 mm po celém obvodu, průnik 0,000 mm³ |
| reliéf C leží na kruhu C a neprotíná ho | PASS | průnik 0,000 mm³, vršek kruhu z = 12,90 mm |
| drážka reliéfu C leží nad magnety | PASS | 12 kapes Ø6,3 mm na R100,125 mm, odchylka 0,000 mm |
| podložky projdou drážkou C v každém natočení | PASS | podložka Ø7 × 0,55 mm po celém obvodu, průnik 0,000 mm³ |
| mezery mezi díly při otáčení | PASS | 1,000 a 0,999 mm |
| reliéf C nepřesahuje kruh C a míjí rám | PASS | R120,000 mm, rám začíná na R120,500 mm |
| střední věž neprotíná reliéf A ani kruh A | PASS | průnik 0,000 a 0,000 mm³ |
| vůle čepu věže v otvoru pro imbus | PASS | 0,150 mm na stranu |
| věž stojí osazením v reliéfu A | PASS | vrchol sestavy z = 24,92 mm |

## Hotové verze zůstaly beze změny

| Kontrola | Stav | Naměřeno |
|---|:---:|---|
| složka v001 | PASS | 54 souborů, odlišné 0 |
| složka v002 | PASS | 38 souborů, odlišné 0 |
