# NOFOMO · Bočný trh a čistý výnos

**27. 12. 2026. Detektor v2 prešiel kritériom na zobrazenie. Automatické filtrovanie ostáva vypnuté.** [Protokol](daily-v2-plan.md) a pravidlá výpočtu sme uzavreli pred výpočtom výnosov v commite b85938e. Ide o simulované kalendárne vstupy bez optimalizácie stratégie. S aktívnym meraním Market vs. Limit nezdieľajú žiadne dáta.

## Čo sa zmenilo

Pri ADX pod 20 mohla verzia v1 označiť aj pozvoľný pokles ako bočný trh. V2 vyžaduje obmedzený posun 14-dňových mediánov v 60-dňovom pásme, nízky pomer čistého pohybu k celkovej dráhe, žiadne prerazenie rozpätia predchádzajúcich 20 záverov a ADX pod 35. Dva uzavreté dni musia súhlasiť.

V roku 2026 v2 našla 91 z 235 bočných dní podľa samostatnej 60-dňovej regresie, v1 našla 72. Podiel zhodných označení vzrástol zo 65,5 % na 79,8 %. Záchyt stúpol z 30,6 % na 38,7 %. Nejasných hodnotení však pribudlo z 237 na 251. Referencia používa tie isté ceny a poskytuje iný opis trendu. Zhoda nemeria predikciu. F1 je harmonický priemer podielu zhodných označení a záchytu.

| Vzorka | Hodnotenia | F1 v1 | F1 v2 | Presnosť v2 (%) | Záchyt v2 (%) | Nejasné v2 |
|---|---:|---:|---:|---:|---:|---:|
| BTC/EUR 2025 | 365 | 0,478 | 0,596 | 88,37 | 44,97 | 142 |
| ETH/EUR 2025 | 365 | 0,314 | 0,563 | 67,16 | 48,39 | 100 |
| BTC/EUR 2026 | 360 | 0,600 | 0,547 | 94,23 | 38,58 | 121 |
| ETH/EUR 2026 | 360 | 0,166 | 0,494 | 67,74 | 38,89 | 130 |
| BTC/USDT 2020–23 | 1461 | 0,383 | 0,570 | 84,85 | 42,89 | 523 |
| ETH/USDT 2020–23 | 1461 | 0,428 | 0,561 | 78,00 | 43,82 | 565 |
| ZEC/USDT od 8. 11. 2026 | 49 | 0,727 | 0,667 | 100,00 | 50,00 | 15 |
| EUR spolu 2026 | 720 | 0,417 | 0,521 | 79,82 | 38,72 | 251 |
| USDT spolu 2020–23 | 2922 | 0,407 | 0,565 | 80,98 | 43,39 | 1088 |

Vývojové dáta končia 31. 12. 2025. Kontrola 2026 končí 26. 12. a bola známa z opisnej analýzy v1. Roky 2020–2023 sú osobitná historická kontrola na USDT. V roku 2026 zlepšenie F1 potiahol ETH. Pri BTC vzrástla presnosť z 82,2 % na 94,2 %, ale záchyt klesol zo 47,2 % na 38,6 %. Na krátkej sérii ZEC bolo len šesť týždňov vhodných na obchod.

## Čo sa stalo s kapitálom

Vklad 100 jednotiek na každý pár zvlášť, do obchodu polovica aktuálneho kapitálu. V utorok vstup podľa posledného uzavretého nedeľného dňa, v nedeľu výstup. Náklady 0,20 % taker a 0,05 % na spread a sklz na každej strane sú dnešný modelový predpoklad. Historický sadzobník a individuálne plnenia nepoznáme. Základom cien sú otvorenia denných sviečok. Pokles meriame od maxima účtu pri vstupe, denných záveroch a výstupe. Vnútrodenné straty môžu byť väčšie. Expozícia označuje percento času s otvorenou pozíciou. Výnosy sú za celé obdobie bez prepočtu na rok.

| Pár a rok | Vstupy | Počet | Čas v trhu % | Čistý výnos % | Max. pokles % | Výnos pri sklze 0 / 0,10 % |
|---|---|---:|---:|---:|---:|---:|
| BTC/EUR 2025 | Bez filtra | 51 | 69,86 | −20,44 | 27,42 | −18,39 / −22,43 |
| BTC/EUR 2025 | Len býčí v1 | 7 | 9,59 | −1,16 | 8,46 | −0,82 / −1,51 |
| BTC/EUR 2025 | Bez bočného v2 | 37 | 50,68 | −8,51 | 20,93 | −6,81 / −10,18 |
| BTC/EUR 2025 | Len býčí v2 | 6 | 8,22 | −0,91 | 8,22 | −0,61 / −1,21 |
| ETH/EUR 2025 | Bez filtra | 51 | 69,86 | −8,79 | 27,66 | −6,44 / −11,07 |
| ETH/EUR 2025 | Len býčí v1 | 11 | 15,07 | −1,66 | 15,49 | −1,12 / −2,20 |
| ETH/EUR 2025 | Bez bočného v2 | 42 | 57,53 | −17,11 | 22,15 | −15,36 / −18,82 |
| ETH/EUR 2025 | Len býčí v2 | 11 | 15,07 | −1,66 | 15,49 | −1,12 / −2,20 |
| BTC/EUR 2026 | Bez filtra | 50 | 69,44 | −40,90 | 43,62 | −39,42 / −42,34 |
| BTC/EUR 2026 | Len býčí v1 | 12 | 16,67 | −3,16 | 5,23 | −2,58 / −3,74 |
| BTC/EUR 2026 | Bez bočného v2 | 44 | 61,11 | −37,22 | 39,29 | −35,84 / −38,57 |
| BTC/EUR 2026 | Len býčí v2 | 11 | 15,28 | −3,05 | 4,62 | −2,52 / −3,58 |
| ETH/EUR 2026 | Bez filtra | 50 | 69,44 | −42,65 | 47,92 | −41,22 / −44,05 |
| ETH/EUR 2026 | Len býčí v1 | 8 | 11,11 | −2,43 | 5,64 | −2,04 / −2,81 |
| ETH/EUR 2026 | Bez bočného v2 | 41 | 56,94 | −39,88 | 44,92 | −38,65 / −41,09 |
| ETH/EUR 2026 | Len býčí v2 | 8 | 11,11 | −2,43 | 5,64 | −2,04 / −2,81 |
| BTC/USDT 2020–23 | Bez filtra | 208 | 71,18 | 26,17 | 54,28 | 40,01 / 13,71 |
| BTC/USDT 2020–23 | Len býčí v1 | 67 | 22,93 | 59,31 | 15,76 | 64,78 / 54,03 |
| BTC/USDT 2020–23 | Bez bočného v2 | 173 | 59,21 | −1,45 | 61,14 | 7,45 / −9,61 |
| BTC/USDT 2020–23 | Len býčí v2 | 64 | 21,90 | 53,84 | 14,24 | 58,88 / 48,97 |
| ETH/USDT 2020–23 | Bez filtra | 208 | 71,18 | 98,51 | 50,80 | 120,32 / 78,87 |
| ETH/USDT 2020–23 | Len býčí v1 | 60 | 20,53 | 40,21 | 41,28 | 44,50 / 36,05 |
| ETH/USDT 2020–23 | Bez bočného v2 | 162 | 55,44 | 60,75 | 54,66 | 74,34 / 48,23 |
| ETH/USDT 2020–23 | Len býčí v2 | 50 | 17,11 | 30,97 | 37,98 | 34,30 / 27,72 |
| ZEC/USDT od 8. 11. 2026 | Bez filtra | 6 | 61,22 | −22,26 | 25,89 | −22,04 / −22,48 |
| ZEC/USDT od 8. 11. 2026 | Len býčí v1 | 0 | 0,00 | 0,00 | 0,00 | 0,00 / 0,00 |
| ZEC/USDT od 8. 11. 2026 | Bez bočného v2 | 5 | 51,02 | −10,57 | 17,54 | −10,35 / −10,79 |
| ZEC/USDT od 8. 11. 2026 | Len býčí v2 | 0 | 0,00 | 0,00 | 0,00 | 0,00 / 0,00 |

Samotné vynechanie bočných období v roku 2026 pomohlo len mierne. V oboch starších sériách znížilo výnos a zvýšilo maximálny pokles. Pravidlo len býčí v2 obmedzilo riziko, ale pri BTC a ETH v roku 2026 zostalo v strate aj pri nulovom sklze. Oproti verzii v1 vynechalo jediný obchod BTC a pri ETH nezmenilo nič. Rozdiel oproti všetkým obchodom sa preto nedá pripísať len novej detekcii bočného trhu.

## Neistota a porovnanie s rovnakým počtom obchodov

Intervaly sú 2,5. a 97,5. percentil z 10 000 spoločných výberov súvislých štvortýždňových blokov s opakovaním. Zmena výnosu = filtrovaný mínus základ. Zlepšenie poklesu = základ mínus filtrovaný. Kladné číslo je v oboch prípadoch lepšie. Náhodná kontrola vyberá rovnaký počet týždňov z rovnakého obdobia bez opakovania, 10 000-krát. Odhady sú citlivé na zoskupovanie týždňov. Pri nulovom počte obchodov nemajú ekonomickú výpovednú hodnotu.

| Pár | Filter | 95 % zmena výnosu (p. b.) | 95 % zlepšenie poklesu (p. b.) | Náhodný medián výnos / pokles % | Náhodne rovnaký či vyšší výnos % |
|---|---|---:|---:|---:|---:|
| BTC/EUR 2025 | Bez bočného v2 | −6,52 až 29,26 | −1,45 až 25,10 | −15,31 / 21,81 | 15,12 |
| BTC/EUR 2025 | Len býčí v2 | −8,50 až 40,79 | 5,91 až 40,45 | −2,93 / 6,24 | 36,12 |
| ETH/EUR 2025 | Bez bočného v2 | −83,54 až 21,45 | −8,41 až 19,51 | −6,56 / 25,29 | 80,86 |
| ETH/EUR 2025 | Len býčí v2 | −99,82 až 53,50 | 2,06 až 48,58 | −3,24 / 13,17 | 45,34 |
| BTC/EUR 2026 | Bez bočného v2 | −4,54 až 15,77 | −3,38 až 13,36 | −37,48 / 40,17 | 47,80 |
| BTC/EUR 2026 | Len býčí v2 | 1,11 až 63,27 | 12,39 až 62,57 | −10,39 / 13,78 | 19,71 |
| ETH/EUR 2026 | Bez bočného v2 | −5,80 až 10,49 | −3,23 až 8,89 | −36,63 / 41,82 | 68,32 |
| ETH/EUR 2026 | Len býčí v2 | −5,59 až 67,08 | 14,89 až 66,02 | −8,55 / 13,34 | 26,47 |
| BTC/USDT 2020–23 | Bez bočného v2 | −161,71 až 12,93 | −13,72 až 8,86 | 21,30 / 50,44 | 83,16 |
| BTC/USDT 2020–23 | Len býčí v2 | −207,23 až 132,61 | 5,91 až 54,24 | 7,73 / 30,24 | 8,96 |
| ETH/USDT 2020–23 | Bez bočného v2 | −301,30 až 69,61 | −12,20 až 11,48 | 70,45 / 48,11 | 57,34 |
| ETH/USDT 2020–23 | Len býčí v2 | −701,87 až 78,60 | −3,27 až 45,37 | 18,43 / 30,00 | 37,70 |
| ZEC/USDT od 8. 11. 2026 | Bez bočného v2 | 0,00 až 25,35 | 0,00 až 21,27 | −20,71 / 24,98 | 16,47 |
| ZEC/USDT od 8. 11. 2026 | Len býčí v2 | 6,75 až 38,14 | 9,72 až 38,79 | 0,00 / 0,00 | 100,00 |

Len 11 a 8 obchodov namiesto požadovaných 20 na pár. V roku 2026 malo 19,71 % náhodných výberov BTC a 26,47 % ETH prinajmenšom rovnaký výnos ako býčí filter. **Nižšia expozícia vysvetľuje časť poklesu rizika. Výhoda filtra na reálnych vstupoch bota sa týmto experimentom nepotvrdila.**

## Reprodukcia

Z priečinka backend spusti `python -m unittest discover -s tests -p 'test_regime*.py'`, potom v oddelenom prostredí s NumPy 2.3.5 spusti `python check_study_math.py` a `python regime_study.py /adresar/vstupov`. [Úplný výstup](daily-v2-results.json) je priložený. Overenie nezávislým účtovaním v hotovosti a minciach zhodne reprodukovalo všetkých 28 kombinácií čistého výnosu, poklesu a počtu obchodov.

Vstupy sú JSON polia vzostupne zoradených verejných sviečok OKX history-candles s bar=1Dutc. Súbory BTC-EUR.json a ETH-EUR.json od 21. 11. 2023 do 26. 12. 2026, ZEC-USDT.json od 24. 11. 2025 do 26. 12. 2026, BTC-USDT.json a ETH-USDT.json od 1. 1. 2019 do 31. 12. 2023. Použité sú pozície 0 až 5 a 8. Metóda nevyužíva obchodné kľúče ani pripojenie k databáze.
