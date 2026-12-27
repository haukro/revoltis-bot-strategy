# Denný režim trhu v1

Panel v hlavnej aplikácii číta GET /api/market/regime?pair=BTC%2FEUR. Ďalšie možnosti sú ETH/EUR a ZEC/USDT. Používa iba dve verejné požiadavky na OKX history-candles na pár a vyrovnávaciu pamäť jednej inštancie do ďalšieho dňa UTC. Nečíta ani nezapisuje údaje o objednávkach, poplatkoch, optimalizácii či výsledkoch iných testov. Neplánuje úlohy. Pri neúplných alebo starých dátach vráti 503.

## Metóda

Každú z posledných 30 značiek počítame samostatne z 350 denných sviečok 1Dutc. Prvá hodnota EMA je jednoduchý priemer, ADX a ATR používajú Wilderovo vyhladzovanie za 14 dní. Pod ADX 20 platí bočný režim. Inak cena oproti EMA 50, smer +DI oproti −DI a zmena EMA 50 za 10 dní presahujúca 0,5 ATR musia súhlasiť. Dva po sebe idúce dni v rovnakom okne musia dať rovnaký výsledok. Nezhodu alebo prechod označíme ako nejasný. EMA 200 a relatívny objem sú doplnkové údaje. Prahy sú pracovné voľby. Panel opisuje trend a nepredpovedá výnos.

## Samostatná kontrola 27. 12. 2026

Zdrojom boli verejné denné sviečky OKX končiace 26. 12. 2026 vrátane. Pri každom kroku boli dostupné len vtedy uzavreté dni. Druhá metóda označí trend, keď lineárna regresia logaritmu záverečnej ceny za posledných 60 dní dosiahne R² aspoň 0,35 a absolútna hodnota sklonu krát 59 dosiahne aspoň ln(1,05). Inak označí bočný trh. Obe metódy používajú rovnaké ceny a môžu sa mýliť. Nejde o slepý test predikcie.

| Pár | Sviečky | Hodnotené dni | Býčí | Medvedí | Bočný | Nejasný | Zhoda pri jasnom režime |
|---|---:|---:|---:|---:|---:|---:|---:|
| BTC/EUR | 1 132 | 783 | 178 | 215 | 176 | 214 | 462/569 |
| ETH/EUR | 1 132 | 783 | 168 | 247 | 102 | 266 | 409/517 |
| ZEC/USDT | 398 | 49 | 0 | 32 | 7 | 10 | 36/39 |

Z 1 615 hodnotení bolo 490 nejasných. Pri jasnom režime bola zhoda 907/1 125. Pri bočnom trhu iba 169/285, pri ETH 40/102. ZEC neposkytol žiadny býčí deň po zahriatí. Zhodu nepovažujeme za presnosť. Prekrývajúce sa okná neposkytujú nezávislé pozorovania.

Kontrola z priečinka backend pomocou python -m unittest discover -s tests -p test_regime_daily.py a python regime_check.py BTC-EUR.json ETH-EUR.json ZEC-USDT.json. Vstupy sú polia sviečok OKX vo vzostupnom poradí, posledný deň 26. 12. 2026. Zo štyroch strán po najviac 300 sviečok na pár stačia stĺpce 0 až 5 a 8 so zachovanými pozíciami. Dávkový a postupný výpočet sa zhodli vo všetkých 1 590 porovnaniach.
