import { useEffect, useState } from 'react';
import './regime.css';

const names = { bull: 'Býčí', bear: 'Medvedí', sideways: 'Bočný', unclear: 'Nejasný' };
type State = keyof typeof names;
type Regime = {
  pair: string; date: string; state: State; candidate: State; close: number;
  range_balanced: boolean; breakout: boolean; efficiency_pct: number; v1_state: State;
  ema50: number; ema200: number; adx: number; plus_di: number; minus_di: number;
  atr_pct: number; volume_ratio: number; history: { date: string; state: State }[];
};
const number = (n: number) => n.toLocaleString('sk-SK', { maximumFractionDigits: 2 });
const day = (s: string) => s.split('-').reverse().join('.');
const pairNames = ['BTC/EUR', 'ETH/EUR', 'ZEC/USDT'];
const reason = (r: Regime) => {
  if (r.state === 'sideways') return 'Cena sa drží v pásme. Za dva dni sa nepotvrdil smerový pohyb.';
  if (r.state === 'unclear') return r.candidate === 'unclear'
    ? 'Podmienky pre trend ani bočné pásmo sa nepotvrdili.'
    : 'Čaká na druhý deň potvrdenia. Prvý deň vychádza ' + names[r.candidate].toLowerCase() + ' režim.';
  return r.state === 'bull' ? 'Cena je nad rastúcim EMA 50. Prevažujú kupujúci.'
    : 'Cena je pod klesajúcim EMA 50. Prevažujú predávajúci.';
};

// Fixed historical snapshot from regime_study.py. No execution-study requests.
const study: Record<string, string[][]> = {
  "BTC/EUR": [
    [
      "Bez filtra",
      "50",
      "−40,90 %",
      "43,62 %"
    ],
    [
      "Bez bočného",
      "44",
      "−37,22 %",
      "39,29 %"
    ],
    [
      "Býčí v1",
      "12",
      "−3,16 %",
      "5,23 %"
    ],
    [
      "Býčí v2",
      "11",
      "−3,05 %",
      "4,62 %"
    ]
  ],
  "ETH/EUR": [
    [
      "Bez filtra",
      "50",
      "−42,65 %",
      "47,92 %"
    ],
    [
      "Bez bočného",
      "41",
      "−39,88 %",
      "44,92 %"
    ],
    [
      "Býčí v1",
      "8",
      "−2,43 %",
      "5,64 %"
    ],
    [
      "Býčí v2",
      "8",
      "−2,43 %",
      "5,64 %"
    ]
  ]
};

export default function RegimePanel() {
  const [pair, setPair] = useState(pairNames[0]);
  const [data, setData] = useState<Regime | null>(null);
  const [failed, setFailed] = useState(false);
  const [reload, setReload] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 16000);
    let active = true;
    setData(null);
    setFailed(false);
    const now = Date.now();
    const tomorrow = 86400000 - (now % 86400000);
    const refresh = window.setTimeout(() => setReload(x => x + 1), tomorrow + 60000);
    fetch('/api/market/regime?pair=' + encodeURIComponent(pair), {
      signal: controller.signal, cache: 'no-store'
    }).then(async response => {
      if (!response.ok) throw Error();
      const r: Regime = await response.json();
      const expected = new Date(Date.now() - 86400000).toISOString().slice(0, 10);
      if (r.pair !== pair || !names[r.v1_state] || r.date !== expected || !names[r.state] || r.history?.length !== 30) throw Error();
      if (active) setData(r);
    }).catch(() => { if (active) setFailed(true); }).finally(() => window.clearTimeout(timeout));
    return () => {
      active = false;
      window.clearTimeout(refresh);
      window.clearTimeout(timeout);
      controller.abort();
    };
  }, [pair, reload]);
  const r = data?.pair === pair ? data : null;
  return <section className="daily-regime" aria-label="Denný režim trhu">
    <div className="dr-top">
      <strong>Denný režim trhu <small>v2</small></strong>
      <div className="dr-pairs">{pairNames.map(p => <button key={p} type="button"
        aria-pressed={p === pair} onClick={() => setPair(p)}>{p}</button>)}</div>
    </div>
    <div aria-live="polite">
      {r ? <div className="dr-grid">
        <div>
          <b className={'dr-' + r.state}>{names[r.state]} trh</b>
          <p>{reason(r)}</p>
          <small>OKX · {day(r.date)} UTC · záver {number(r.close)} {r.pair.split('/')[1]}</small>
        </div>
        <div className="dr-stats">
          <span>EMA 50 <strong>{number(r.ema50)}</strong></span>
          <span>EMA 200 <strong>{number(r.ema200)}</strong></span>
          <span>ADX 14 <strong>{number(r.adx)}</strong></span>
          <span>ATR 14 <strong>{number(r.atr_pct)} %</strong></span>
        </div>
        <div>
          <small>Posledných 30 uzavretých dní</small>
          <div className="dr-days">{r.history.map(h =>
            <i key={h.date} className={'dr-' + h.state} title={day(h.date) + ' · ' + names[h.state]}>
              <span>{day(h.date)} {names[h.state]}</span>
            </i>)}</div>
          <div className="dr-key">{(Object.keys(names) as State[]).map(k =>
            <span className={'dr-' + k} key={k}>{names[k]} {r.history.filter(h => h.state === k).length}</span>)}</div>
        </div>
      </div> : failed ? <p>Denné dáta OKX sa nepodarilo overiť. <button type="button"
        onClick={() => setReload(x => x+1)}>Skúsiť znova</button></p> : <p>Načítavam uzavreté dni z OKX…</p>}
    </div>
    <details><summary>Ako určujeme režim · bez vplyvu na obchody</summary>
      {r && <p>Posun v pásme {r.range_balanced ? 'v limite' : 'mimo limitu'} · Efektívnosť pohybu {number(r.efficiency_pct)} % ·
        Prerazenie {r.breakout ? 'áno' : 'nie'} · Pôvodný režim v1 – {names[r.v1_state]}</p>}
      <p>Bočný trh vyžaduje štyri podmienky dva dni za sebou. Zo 60 záverov vynecháme tri najnižšie a tri najvyššie
        pri výpočte šírky pásma. Mediány prvých a posledných 14 dní sa môžu líšiť najviac o 55 % šírky.
        Čistý posun za 20 dní môže tvoriť najviac 45 % súčtu denných pohybov v absolútnej hodnote.
        Záver musí zostať v rozpätí predošlých 20 záverov a ADX musí byť pod 35.</p>
      <p>Ak trh nie je bočný, trend vyžaduje ADX aspoň 20, zhodu ceny voči EMA 50 so smerom +DI a −DI
        a posun EMA 50 za 10 dní o viac než polovicu ATR v rovnakom smere. Potvrdenie trvá dva dni.
        Pri nezhode ostáva režim nejasný. Počítame z 350 uzavretých dní.</p>
      {r && <p>+DI {number(r.plus_di)} · −DI {number(r.minus_di)} · Objem oproti priemeru predchádzajúcich 20 dní {number(r.volume_ratio)}×</p>}
    </details>
    <details className="dr-study">
      <summary>Samostatný test filtra · 2026</summary>
      <p>Od 1. 1. do 26. 12. 2026 sme porovnali rovnaké týždenné vstupy s držaním päť dní.
        Tabuľka ukazuje simuláciu pri vklade polovice kapitálu, poplatku 0,20 % a rezerve 0,05 % na každú stranu.</p>
      {pair === 'ZEC/USDT' ? <p>Pri ZEC bolo len šesť príležitostí a ani jeden potvrdený býčí vstup. Záver by bol predčasný.</p> :
        <div className="dr-compare">
          <div><span>Vstupy</span><span>Počet</span><span>Čistý výnos</span><span>Max. pokles</span></div>
          {study[pair].map(row => <div key={row[0]}>{row.map((v, i) => <span key={i}>{v}</span>)}</div>)}
        </div>}
      <p>Filter ostáva vypnutý. Menej obchodov znižuje čas v trhu. Prínos pre čistý výnos sa nepotvrdil naprieč obdobiami.</p>
    </details>
  </section>;
}
