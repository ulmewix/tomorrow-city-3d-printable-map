# Relief – plastické město na převodovku

**Stav: návrh. Model zatím neexistuje, ve složce je jen tento popis.**

Reliéf města v měřítku 1 : 50 000 (Ø240 mm), který se položí na horní plochy převodovky a otáčí se s nimi. Je to samostatný doplněk: `v001/` ani `v002/` se kvůli němu nemění a nic z nich se nepřetiskuje. Horní plochy A, B a C jsou v obou verzích stejné, reliéf tedy sedne na v001 i v002.

## Díly

| Díl | Leží na | Rozsah |
|---|---|---|
| reliéf A | kruhu A | R0–39,5 mm |
| reliéf B | prstenci B | R40,5–79,5 mm |
| reliéf C | prstenci C | R80,5–120 mm |
| středová věž | v otvoru pro imbus v kruhu A | výška 10 mm nad ulicí |

## Rozhraní s převodovkou

- **Deska** je silná 2 mm a leží na horní ploše sestavy (z = 12,9 mm). Ulice jsou v z = 14,9 mm.
- **Mezery** mezi díly jsou 1 mm široké a vycházejí doprostřed spár A/B a B/C převodovky (R40 a R80 mm). Reliéf nesmí žádnou spáru přemostit.
- **Uchycení:** ocelové podložky M3 (Ø7×0,5 mm) přilepené zespodu, které drží na magnetech 6×2 mm v převodovce: A 4×, B 8×, C 12×.
- **Drážka pro podložky** je souvislá, široká 7,6 mm a hluboká 0,6 mm, na poloměrech magnetů 19,875 / 60 / 100,125 mm. Díl proto jde natočit libovolně, ať jsou A, B a C smontované na kterémkoli zubu.
- **Středová věž** je samostatný díl: patka Ø7,1 mm v otvoru Ø7,3 mm desky A a pod ní šestihran 6,1 mm dlouhý 3,6 mm do otvoru pro imbus. Po vytažení věže jde imbus dál používat.

## Tisk (předpoklad)

Tryska 0,4 mm, deska po 0,2 mm, stavby po 0,08 mm, bez podpěr, měřítko 100 %. Celkem asi 130 g filamentu.

## Co je ověřené

Zatím jen výpočet na náhledu: reliéf se v základní poloze neprotíná s díly v002 a slicer drážku i nejmenší stavby zpracuje bez podpěr. Nic není vytištěné, síla magnetů přes podložky je odhad.
