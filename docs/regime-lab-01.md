# NOFOMO 01 • Čo priniesli tri režimy

**Záver k 27. 12. 2026 • Ponechať vo výskume.** Na BTC/EUR a ETH/EUR spolu mal býčí modul po nákladoch +0,64 % pri maximálnom poklese 0,48 %. Pridanie odrazov v poklese a obchodovania v pásme znížilo výnos na −1,59 % a zväčšilo pokles na 2,41 %. Modelový rozdiel pri 1 000 € je **22,31 € v prospech čakania na býčí režim**. Hodnotíme 725 dní od 1. 1. 2025 do 26. 12. 2026 vrátane.

Žiadne nasadenie, pokyny na burzu, zásahy do Market vs. Limit ani čítanie jeho výsledkov. Simulácia má vlastné vstupy, hodiny a účtovanie. [Plán](regime-lab-01-plan.md) a [výber na vývojových dátach](regime-lab-01-selection.md) boli uložené v samostatných commitoch pred príslušnými meraniami.

## Čo by bot robil

| Režim | Skúšaný vstup | Ako sa končí obchod | Výsledok výberu |
|---|---|---|---|
| Býčí B | Potvrdený rast nad EMA200 | Posúvaný stop 3 ATR alebo oslabenie rastu | Len na ďalšie pozorovanie |
| Medvedí M | Nové sedemdňové minimum s odrazom do hornej polovice sviečky | Stop 1,5 ATR, cieľ 2 ATR, po 3 dňoch odchod | Hotovosť |
| Bočný S | Odraz cez dolnú štvrtinu 20-dňového pásma | Stred pásma, stop 1,5 ATR, prelomenie dna alebo 7 dní | Hotovosť |
| Nejasný | Bez nového vstupu | Otvorené obchody sa riadia pôvodným modulom | Bez nového vstupu |

ATR vyjadruje typický denný cenový rozsah. Simulácia používa trhové pokyny v oboch smeroch, 0,20 % poplatok a 0,05 % na spread a sklz na každej strane. Sadzba BTC/EUR je modelovo použitá aj inde. S lacnejším maker plnením sa nepočíta. Pri časovom výstupe sa predáva na otvorení ďalšej sviečky. Nevkladáme žiadne nové peniaze. Priemer BTC a ETH zodpovedá dvom rovnako veľkým počiatočným účtom bez presúvania kapitálu. Každý účet riskuje pri vstupe približne 0,50 % po stop, najviac 25 % účtu ide do pozície. Medzera môže stratu zvýšiť.

## Prečo aktívne obchodovanie neprešlo

- **Býčí modul** uzavrel iba 6 obchodov na BTC a 7 na ETH. V roku 2026 išlo o jediný obchod na každej minci. Výsledok +0,64 % je spolu za celé obdobie, približne +0,32 % ročne. Pri 1 000 € ide o 6,39 € čistého. Aj pri zvýšených nákladoch zostalo +0,60 % a pri oneskorení o deň +0,54 %. Odhadovaný 95 % interval pre spoločný účet je od −0,69 % do +2,22 %.
- **Medvedí modul** pri modelových 1 000 € stratil už na pohybe ceny 12,84 €. Ďalších 5,05 € tvorili náklady. Odraz od minima na týchto dátach nepomohol.
- **Bočný modul** vyhral 20 z 28 obchodov. Priemerný čistý zisk bol 0,67 € a priemerná strata 2,21 € na obchod pri spoločnom štarte 1 000 €. Na rovnakých plneniach priniesol pohyb ceny +1,57 €, náklady zobrali 5,83 €. Aj pri samotných poplatkoch bez sklzu zostáva výnos −0,31 %.
- **Všetky tri spolu** mali z 1 000 € hrubú stratu 3,57 € a náklady 12,35 €. Prechod na lacnejšiu realizáciu sám osebe nevyrieši slabé vstupy pri nezmenených plneniach. Samostatné moduly sa nesčítavajú, lebo na jednom aktíve môže byť otvorená iba jedna pozícia.

## Kontrolné podmienky

Vybraná verzia B mala kladný výnos na oboch minciach aj v oboch kontrolných blokoch pri základných nákladoch, vo zvýšených nákladoch aj s časovým posunom. Denný pokles zostal pod pracovným stropom 5 %. **Nesplnila dve podmienky**. Na každej minci malo byť v každom bloku aspoň 20 obchodov a dolná hranica 95 % intervalu mala byť kladná. V roku 2024 bolo obchodov 10 a 5, v EUR období 6 a 7. Ani jeden zo štyroch intervalov nevylúčil stratu. Tento počet obchodov je iba minimálny prah, sám o sebe by nepotvrdil výhodu.

Denné uzatváracie ceny môžu podhodnotiť vnútrodenný pokles. Výsledky predpokladajú možnosť obchodovať za modelovanú cenu a neobsahujú hĺbku trhu, zaokrúhlenie množstva, úroky ani dane. Nízke riziko čiastočne vysvetľuje malá investovaná časť kapitálu. Pasívna kontrola začína s 25 % na trhu a zvyškom v hotovosti, nemá zhodnú priemernú expozíciu. EUR dáta už poznal skorší vývoj klasifikátora. Kontrola stratégie je historická a nevytvára nezávislý budúci dôkaz.

## Podrobné výsledky

Všetky výnosy, poklesy a intervaly sú v percentách. Pokles sa uvádza ako kladná veľkosť od maxima. Interval tvorí 10 000 cyklických výberov 30-dňových blokov denných výnosov. Poplatky znamenajú scenár bez sklzu, stres používa spolu 0,30 % na stranu. Posun znamená ďalší deň omeškania signálu pri základných nákladoch, ochranné príkazy zostávajú v platnosti. B je aj vopred vybraná opatrná verzia. Ročné testy začínajú odznova, preto sa nemusia presne skladať do súvislého obdobia. Hotovosť je vždy 0 % pri poklese 0 %.

### EUR • 1. 1. 2025 – 26. 12. 2026

| Verzia | Trh | Čistý výnos | Max. pokles | Výhry / obchody | 95 % interval | Poplatky | Stres | Posun |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| B | 50/50 | 0,64 | 0,48 | 6 / 13 | −0,69 až 2,22 | 0,67 | 0,60 | 0,54 |
| B | BTC | 0,16 | 1,22 | 2 / 6 | −1,66 až 2,18 | 0,20 | 0,12 | 0,23 |
| B | ETH | 1,12 | 0,58 | 4 / 7 | −1,11 až 4,05 | 1,15 | 1,09 | 0,85 |
| M | 50/50 | −1,79 | 2,50 | 13 / 36 | −4,16 až 0,42 | −1,71 | −1,86 | −2,43 |
| M | BTC | −0,52 | 1,68 | 7 / 14 | −2,78 až 1,82 | −0,44 | −0,60 | −0,51 |
| M | ETH | −3,06 | 3,65 | 6 / 22 | −6,36 až 0,08 | −2,98 | −3,13 | −4,36 |
| S | 50/50 | −0,43 | 1,28 | 20 / 28 | −1,97 až 0,98 | −0,31 | −0,54 | −0,11 |
| S | BTC | −0,85 | 1,40 | 9 / 14 | −2,82 až 0,71 | −0,72 | −0,97 | −0,10 |
| S | ETH | −0,01 | 1,19 | 11 / 14 | −1,85 až 1,81 | 0,09 | −0,11 | −0,11 |
| BMS | 50/50 | −1,59 | 2,41 | 39 / 77 | −4,88 až 1,75 | −1,36 | −1,81 | −2,02 |
| BMS | BTC | −1,20 | 2,54 | 18 / 34 | −4,38 až 2,00 | −0,95 | −1,44 | −0,38 |
| BMS | ETH | −1,98 | 2,99 | 21 / 43 | −6,64 až 2,99 | −1,77 | −2,18 | −3,65 |
| Pasívne 25 % | 50/50 | −12,98 | 18,95 | 0 / 2 | −36,52 až 19,32 | −12,96 | −12,99 | — |
| Pasívne 25 % | BTC | −12,32 | 17,62 | 0 / 1 | −33,49 až 14,57 | −12,30 | −12,34 | — |
| Pasívne 25 % | ETH | −13,63 | 20,88 | 0 / 1 | −41,15 až 28,97 | −13,61 | −13,65 | — |

### EUR • 2025

| Verzia | Trh | Čistý výnos | Max. pokles | Výhry / obchody | 95 % interval | Poplatky | Stres | Posun |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| B | 50/50 | 0,27 | 0,48 | 4 / 11 | −0,64 až 1,34 | 0,29 | 0,24 | 0,31 |
| B | BTC | −0,36 | 1,13 | 1 / 5 | −1,81 až 1,14 | −0,33 | −0,38 | −0,06 |
| B | ETH | 0,89 | 0,58 | 3 / 6 | −1,01 až 3,59 | 0,92 | 0,87 | 0,67 |
| M | 50/50 | −0,82 | 1,34 | 5 / 14 | −1,92 až 0,04 | −0,79 | −0,85 | 0,24 |
| M | BTC | 0,16 | 0,98 | 4 / 6 | −1,17 až 1,82 | 0,20 | 0,12 | 0,98 |
| M | ETH | −1,80 | 2,03 | 1 / 8 | −3,81 až −0,15 | −1,79 | −1,81 | −0,51 |
| S | 50/50 | −0,52 | 0,82 | 13 / 19 | −1,83 až 0,64 | −0,45 | −0,59 | −0,39 |
| S | BTC | −0,97 | 1,08 | 6 / 10 | −2,77 až 0,44 | −0,89 | −1,06 | −0,52 |
| S | ETH | −0,07 | 0,56 | 7 / 9 | −1,37 až 1,24 | −0,01 | −0,13 | −0,25 |
| BMS | 50/50 | −1,08 | 1,59 | 22 / 44 | −2,99 až 0,85 | −0,96 | −1,20 | 0,15 |
| BMS | BTC | −1,17 | 1,75 | 11 / 21 | −3,45 až 1,12 | −1,02 | −1,32 | 0,40 |
| BMS | ETH | −0,99 | 2,47 | 11 / 23 | −4,10 až 2,52 | −0,90 | −1,09 | −0,10 |
| Pasívne 25 % | 50/50 | −4,98 | 12,33 | 0 / 2 | −24,06 až 20,27 | −4,96 | −5,01 | — |
| Pasívne 25 % | BTC | −4,48 | 8,87 | 0 / 1 | −19,57 až 14,29 | −4,46 | −4,51 | — |
| Pasívne 25 % | ETH | −5,48 | 16,77 | 0 / 1 | −30,29 až 31,52 | −5,46 | −5,51 | — |

### EUR • 1. 1. – 26. 12. 2026

| Verzia | Trh | Čistý výnos | Max. pokles | Výhry / obchody | 95 % interval | Poplatky | Stres | Posun |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| B | 50/50 | 0,37 | 0,42 | 2 / 2 | −0,53 až 1,58 | 0,38 | 0,36 | 0,23 |
| B | BTC | 0,52 | 0,37 | 1 / 1 | −0,35 až 1,88 | 0,53 | 0,51 | 0,28 |
| B | ETH | 0,22 | 0,49 | 1 / 1 | −0,76 až 1,40 | 0,23 | 0,22 | 0,18 |
| M | 50/50 | −0,98 | 1,43 | 8 / 22 | −3,20 až 1,01 | −0,93 | −1,03 | −2,67 |
| M | BTC | −0,68 | 0,97 | 3 / 8 | −2,47 až 0,96 | −0,64 | −0,72 | −1,47 |
| M | ETH | −1,28 | 2,01 | 5 / 14 | −4,14 až 1,36 | −1,22 | −1,34 | −3,88 |
| S | 50/50 | 0,10 | 0,50 | 7 / 9 | −0,63 až 0,82 | 0,14 | 0,05 | 0,28 |
| S | BTC | 0,13 | 0,32 | 3 / 4 | −0,40 až 0,70 | 0,18 | 0,09 | 0,42 |
| S | ETH | 0,06 | 0,71 | 4 / 5 | −1,26 až 1,28 | 0,11 | 0,02 | 0,14 |
| BMS | 50/50 | −0,51 | 1,21 | 17 / 33 | −3,27 až 2,09 | −0,41 | −0,62 | −2,17 |
| BMS | BTC | −0,03 | 1,07 | 7 / 13 | −2,29 až 2,19 | 0,07 | −0,13 | −0,78 |
| BMS | ETH | −1,00 | 1,71 | 10 / 20 | −4,57 až 2,37 | −0,89 | −1,10 | −3,56 |
| Pasívne 25 % | 50/50 | −10,06 | 14,97 | 0 / 2 | −30,93 až 14,54 | −10,04 | −10,08 | — |
| Pasívne 25 % | BTC | −9,64 | 14,15 | 0 / 1 | −30,01 až 13,37 | −9,62 | −9,66 | — |
| Pasívne 25 % | ETH | −10,49 | 15,79 | 0 / 1 | −33,04 až 16,69 | −10,47 | −10,51 | — |

### USDT • kontrola 2024

| Verzia | Trh | Čistý výnos | Max. pokles | Výhry / obchody | 95 % interval | Poplatky | Stres | Posun |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| B | 50/50 | 1,03 | 1,24 | 7 / 15 | −1,72 až 4,50 | 1,07 | 0,99 | 1,21 |
| B | BTC | 1,35 | 1,62 | 5 / 10 | −2,29 až 5,86 | 1,41 | 1,29 | 1,77 |
| B | ETH | 0,71 | 0,89 | 2 / 5 | −1,51 až 3,55 | 0,74 | 0,69 | 0,65 |
| M | 50/50 | −0,06 | 0,36 | 1 / 3 | −0,52 až 0,38 | −0,05 | −0,07 | −0,20 |
| M | BTC | −0,03 | 0,32 | 0 / 1 | −0,23 až 0,15 | −0,02 | −0,03 | −0,50 |
| M | ETH | −0,10 | 0,50 | 1 / 2 | −1,00 až 0,81 | −0,08 | −0,11 | 0,09 |
| S | 50/50 | −0,05 | 0,60 | 11 / 16 | −0,88 až 0,68 | 0,00 | −0,10 | 0,21 |
| S | BTC | −0,60 | 0,92 | 5 / 9 | −1,77 až 0,44 | −0,55 | −0,65 | −0,36 |
| S | ETH | 0,50 | 0,50 | 6 / 7 | −0,99 až 1,92 | 0,55 | 0,45 | 0,78 |
| BMS | 50/50 | 0,91 | 1,58 | 19 / 34 | −2,03 až 4,61 | 1,02 | 0,81 | 1,21 |
| BMS | BTC | 0,71 | 2,45 | 10 / 20 | −3,21 až 5,49 | 0,83 | 0,59 | 0,89 |
| BMS | ETH | 1,12 | 1,50 | 9 / 14 | −1,87 až 4,46 | 1,21 | 1,03 | 1,53 |
| Pasívne 25 % | 50/50 | 20,77 | 13,03 | 2 / 2 | −13,64 až 73,97 | 20,80 | 20,73 | — |
| Pasívne 25 % | BTC | 30,13 | 9,57 | 1 / 1 | −6,44 až 86,53 | 30,17 | 30,09 | — |
| Pasívne 25 % | ETH | 11,41 | 16,87 | 1 / 1 | −22,54 až 64,91 | 11,44 | 11,37 | — |

### USDT • vývoj 2020 – 2023

| Verzia | Trh | Čistý výnos | Max. pokles | Výhry / obchody | 95 % interval | Poplatky | Stres | Posun |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| B | 50/50 | 4,70 | 1,24 | 32 / 60 | 0,01 až 10,53 | 4,84 | 4,56 | 2,51 |
| B | BTC | 3,99 | 1,87 | 18 / 31 | −1,11 až 10,62 | 4,15 | 3,84 | 1,69 |
| B | ETH | 5,40 | 1,15 | 14 / 29 | −0,04 až 12,11 | 5,53 | 5,27 | 3,33 |
| M | 50/50 | 0,11 | 0,69 | 14 / 28 | −1,46 až 1,72 | 0,18 | 0,04 | 1,34 |
| M | BTC | −1,10 | 1,27 | 6 / 14 | −2,90 až 0,41 | −1,04 | −1,15 | 0,57 |
| M | ETH | 1,31 | 0,93 | 8 / 14 | −0,85 až 3,76 | 1,40 | 1,23 | 2,12 |
| S | 50/50 | −1,23 | 1,73 | 27 / 44 | −3,35 až 0,64 | −1,11 | −1,35 | 0,26 |
| S | BTC | −1,46 | 1,70 | 10 / 17 | −4,41 až 1,05 | −1,36 | −1,55 | −0,82 |
| S | ETH | −1,01 | 1,81 | 17 / 27 | −3,39 až 1,28 | −0,86 | −1,15 | 1,35 |
| BMS | 50/50 | 3,21 | 2,63 | 72 / 131 | −2,46 až 9,81 | 3,54 | 2,88 | 4,19 |
| BMS | BTC | 1,36 | 3,82 | 34 / 62 | −5,21 až 8,85 | 1,66 | 1,06 | 1,43 |
| BMS | ETH | 5,06 | 2,61 | 38 / 69 | −1,42 až 12,67 | 5,42 | 4,70 | 6,94 |
| Pasívne 25 % | 50/50 | 268,47 | 68,95 | 2 / 2 | −54,95 až 2936,95 | 268,63 | 268,31 | — |
| Pasívne 25 % | BTC | 121,49 | 58,08 | 1 / 1 | −52,08 až 909,80 | 121,57 | 121,40 | — |
| Pasívne 25 % | ETH | 415,46 | 73,40 | 1 / 1 | −58,15 až 6410,71 | 415,69 | 415,22 | — |

## Denník obchodov

[Obchody v EUR za celé spojené obdobie](regime-lab-01-eur.csv) sú prepočítané na spoločný počiatočný kapitál 1 000 € (500 € na každom účte). Stĺpec model označuje nezávislý scenár B, M, S alebo BMS. Sčítavaj iba riadky v rámci jedného scenára. Hodnota net_eur už zahŕňa cost_eur. UTC dátum signálu predchádza dátumu vstupu.

## Reprodukcia

Z priečinka `backend` v tejto výskumnej vetve, Python 3.11+ a NumPy (výpočet s 2.3.5). Simulátor číta lokálne súbory. Pomocný skript na získanie cien používa iba [verejné denné sviečky OKX](https://www.okx.com/docs-v5/en/#rest-api-market-data-get-candlesticks-history). Na reprodukciu použi nový prázdny adresár. Porovnaj odtlačky pred interpretáciou, poskytovateľ môže históriu opraviť.

```bash
python check_regime_lab.py
python fetch_regime_lab.py candles01
python regime_lab.py candles01 --dev-only > dev01.json
python regime_lab.py candles01 > results01.json
python audit_regime_lab.py candles01 results01.json
```

[Simulátor](../backend/regime_lab.py) obsahuje aj výber a všetky scenáre. [Testy](../backend/check_regime_lab.py) overujú desať prípadov vrátane medzier, súbehu stopu a cieľa, časovania a prepočtu nákladov. [Kontrola](../backend/audit_regime_lab.py) rekonštruuje denný výsledok z jednotlivých cenových pohybov podľa záznamov obchodov. Výnos aj pokles súhlasili pre 105 základných kriviek vrátane opakovaných kontrol. Overuje účtovanie, nie nezávislú implementáciu signálov. Stránkovanie doplnkového skriptu bolo overené na uložených odpovediach. Skutočné ceny sa pre štúdiu získali z verejného OKX API vrátane skôr uložených dávok.

Odtlačok počítame zo vzostupného zoznamu reťazcov [čas, otvorenie, maximum, minimum, záver, objem, potvrdenie] pre každý deň v kompaktnom JSON bez medzier. Spolu 6 648 potvrdených denných sviečok vrátane úvodnej histórie indikátorov.

- BTC-USDT, 2019-01-01 – 2024-12-31, 2192 dní, `5052086036da402a1957329d246c721fd79f2c56adb1879d0f2483447d72ca4b`
- ETH-USDT, 2019-01-01 – 2024-12-31, 2192 dní, `19fcc42ddf92caac557fb0f70d34e3d0f772ac0650e454571f9b3a4fd4e97e80`
- BTC-EUR, 2023-11-21 – 2026-12-26, 1132 dní, `8f436195461ecdc5087c34b9f002b97474a2967ff885130e2c605e8f3d85a05b`
- ETH-EUR, 2023-11-21 – 2026-12-26, 1132 dní, `3d4f68784a80f0a2ce21ad9d6f1192cbfae2a2ad4b2cb62602e94d6dfb155030`
