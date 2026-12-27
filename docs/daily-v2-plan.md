# NOFOMO · Daily v2, protokol pred výpočtom výnosov

Toto je samostatný offline experiment s verejnými dennými sviečkami OKX. Nepoužíva vzorky Market vs. Limit, obchodné účty, R1 až R5, HYPE, H-2027-01 ani uzavreté stratégie A až C. Žiadny výsledok neaktivuje obchodovanie.

## Detektor

V1 z commitu 96b1d744 používa pre bočný trh ADX pod 20. Metóda V2 je v tomto istom commite ako tento protokol. Porovnanie so zachovanou referenciou z regime_check.py (60-dňová regresia) meria zhodu, nie pravdu. Počítame F1 bočného trhu vrátane nejasných dní medzi neoznačenými. Sledujeme aj presnosť, pokrytie a počet nejasných dní. Rozhodnutia používajú vždy 350 uzavretých dní.

Vývoj len na BTC/EUR a ETH/EUR do 31. 12. 2025. Skúšané trojice (posun mediánov / efektívnosť dráhy / ADX) boli 0,45/0,35/30, 0,55/0,45/35, 0,65/0,50/40 a 0,75/0,50/40. Vybraná druhá zlepšila F1 aj celkový počet zhôd na oboch trhoch. Nepoužívame výnosy na výber detektora. Kontrola na dátach 1. 1. až 26. 12. 2026 (už použité pri opise v1) a nová kontrola BTC/USDT + ETH/USDT 2020 až 2023, s predchádzajúcim rokom na zahriatie. USDT je historická kontrola iného páru a obdobia, nie predpoklad obchodovateľnosti na účte v EHP. Pre publikovanie v2 požadujeme vyššie súhrnné F1 v oboch kontrolách. ZEC/USDT len informatívne pre krátku históriu.

## Vplyv na obchody

Keďže NOFOMO nemá schválenú ziskovú stratégiu, testujeme presne rovnaké kalendárne spotové vstupy. Záver nedele UTC určí režim. Po jednom celom dni odstupu nákup v utorok o 00.00 UTC, predaj v nedeľu o 00.00 UTC po piatich dňoch. Iba úplné obchody v každom období. Žiadny short, páka, dopĺňanie ani zmena výstupu. Začiatok 100 jednotiek kotovanej meny na pár, 50 % priebežného kapitálu na pokyn. Nepoužitá hotovosť má nulový úrok. Market na oboch stranách, sadzba používateľa pre BTC/EUR 0,20 % na stranu modelovo na všetkých trhoch plus 0,05 % na spread a sklz na stranu. Citlivosť pri 0 a 0,10 % na stranu navyše. Otváracie ceny sú aproximácie. Maximálny pokles vrátane denného precenenia otvorených pozícií, nie vnútrodenné minimum.

Porovnanie bez filtra, pôvodný v1 len býčí, v2 len býčí (hlavné porovnanie), v2 vynechať iba bočný (izolovaný účinok). Preskočený vstup zostane hotovosťou. Zvlášť BTC/EUR 2026 ako hlavný pár a ETH/EUR 2026 ako replikácia. Ďalšia kontrola 2020 až 2023 na oboch pároch USDT. Rok 2025 je vývojová vzorka. ZEC nerozhoduje.

Pre každý test uviesť aj trhovú expozíciu, kontrolu s rovnakým počtom náhodných vstupov (10 000 výberov bez náhrady) a párový bootstrap súvislých štvortýždňových blokov s cyklickým pokračovaním (10 000, semeno 3027). Porovnať zmenu čistého výnosu a zmenšenie maximálneho poklesu s 95 % intervalmi. O presvedčivom prínose hovoriť len pri oboch kladných dolných hraniciach v hlavnom teste aj replikácii, kladnom čistom výnose a aspoň 20 uskutočnených obchodoch na každom z nich. Inak výsledok nepostačuje na používanie filtra v obchodovaní. Nevyberať dodatočne úspešný variant.

## Oprava pred ekonomickým výpočtom

Pôvodný 15-dňový medián pri presnom striedaní dvoch cien prenášal rozdiel jednej vzorky do celého posunu. Pôvodný syntetický test striedania cien preto zlyhal. Používame dve celé týždňové periódy (14 dní) na oboch koncoch. Prahy a ekonomický protokol zostali rovnaké. Oprava aj výpočtový skript sú zverejnené pred prvým vyhodnotením výnosov.
