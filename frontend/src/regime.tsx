import { useEffect, useState } from 'react';
import './regime.css';

const names = { bull: 'Býčí', bear: 'Medvedí', sideways: 'Bočný', unclear: 'Nejasný' };
type State = keyof typeof names;
type Regime = {
  pair: string; date: string; state: State; candidate: State; close: number;
  ema50: number; ema200: number; adx: number; plus_di: number; minus_di: number;
  atr_pct: number; volume_ratio: number; history: { date: string; state: State }[];
};
const number = (n: number) => n.toLocaleString('sk-SK', { maximumFractionDigits: 2 });
const day = (s: string) => s.split('-').reverse().join('.');
const pairNames = ['BTC/EUR', 'ETH/EUR', 'ZEC/USDT'];
const reason = (r: Regime) => {
  if (r.state === 'sideways') return 'ADX je dva dni pod 20. Trend je slabý.';
  if (r.state === 'unclear') return r.candidate === 'unclear'
    ? 'Cena, sklon priemeru a smer pohybu sa nezhodujú.'
    : 'Čaká na druhý deň potvrdenia. Prvý deň vychádza ' + names[r.candidate].toLowerCase() + ' režim.';
  return r.state === 'bull' ? 'Cena je nad rastúcim EMA 50. Prevažujú kupujúci.'
    : 'Cena je pod klesajúcim EMA 50. Prevažujú predávajúci.';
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
      if (r.pair !== pair || r.date !== expected || !names[r.state] || r.history?.length !== 30) throw Error();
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
      <strong>Denný režim trhu</strong>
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
      <p>Každý deň vyhodnotíme posledných 350 uzavretých dní. Pri ADX pod 20 označíme trh ako bočný.
      Pri silnejšom trende musí byť cena nad alebo pod EMA 50, posun EMA 50 za 10 dní musí v danom smere
      presiahnuť polovicu ATR a rovnaký smer musia ukázať aj ukazovatele +DI a −DI.
      Režim potvrdia dva zhodné dni. Inak ostáva nejasný. EMA 200 a objem slúžia na porovnanie.</p>
      {r && <p>+DI {number(r.plus_di)} · −DI {number(r.minus_di)} · Objem oproti priemeru predchádzajúcich 20 dní {number(r.volume_ratio)}×</p>}
    </details>
  </section>;
}
