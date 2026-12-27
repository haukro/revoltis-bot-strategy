"""NOFOMO regime lab 01. Offline only. Python 3.11+ and NumPy."""
import argparse
import hashlib
import json
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
import numpy as np
from app.regime import DAY, WINDOW, classify, validate

BASE = .0025
CASH = 1000.
ASSETS = ("BTC", "ETH")
PERIODS = {
    "dev": ("USDT", "2020-01-01", "2023-12-31"),
    "check": ("USDT", "2024-01-01", "2024-12-31"),
    "eur": ("EUR", "2025-01-01", "2026-12-26"),
    "2025": ("EUR", "2025-01-01", "2025-12-31"),
    "2026": ("EUR", "2026-01-01", "2026-12-26"),
}


def stamp(day):
    return (date.fromisoformat(day) - date(1970, 1, 1)).days * DAY


@dataclass(frozen=True)
class Bar:
    day: str
    o: float
    h: float
    l: float
    c: float
    state: str
    atr: float
    ema50: float
    signal: str = ""
    floor: float = 0.
    mid: float = 0.


def prepare(rows, start, end):
    if int(rows[0][0]) != stamp(start):
        raise ValueError("unexpected first candle")
    bars = validate(rows, stamp(end)+DAY)
    out = {}
    for i in range(WINDOW-1, len(rows)):
        v = classify(bars[i-WINDOW+1:i+1])
        h, low, c, _ = bars[i]
        prev = [x[2] for x in bars[i-20:i]]
        floor, top = min(prev), max(prev)
        q, mid = (3*floor+top)/4, (floor+top)/2
        state, signal = v["state"], ""
        if state == "bull" and c > v["ema200"]:
            signal = "B"
        elif state == "bear" and low < min(x[1] for x in bars[i-7:i]) and 2*c >= h+low:
            signal = "M"
        elif state == "sideways" and low <= q < c < mid:
            signal = "S"
        day = (date.fromisoformat(start)+timedelta(days=i)).isoformat()
        out[day] = Bar(day, float(rows[i][1]), h, low, c, state,
                       c*v["atr_pct"]/100, v["ema50"], signal, floor, mid)
    return out


def getdata(root, pair):
    rows = json.loads((root/(pair+".json")).read_text())
    if pair.endswith("USDT"):
        rows += json.loads((root/(pair+"-2024.json")).read_text())
        start, end = "2019-01-01", "2024-12-31"
    else:
        start, end = "2023-11-21", "2026-12-26"
    canonical = json.dumps([r[:6]+[r[8]] for r in rows], separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode()).hexdigest()
    return prepare(rows, start, end), dict(first=start, last=end, n=len(rows), sha256=digest)


@dataclass
class Trade:
    rule: str
    decision: str
    bought: str
    price: float
    units: float
    paid: float
    atr: float
    floor: float
    stop: float
    target: float
    age: int = 0


def enter(cash, sig, bar, risk, cost):
    p, rule = bar.o, sig.signal
    if rule == "S" and not (sig.floor < p and sig.mid >= p*1.01):
        return None
    dist = (3 if rule == "B" else 1.5)*sig.atr
    if not 0 < dist < p:
        return None
    amount = cash * min(.25, risk/(dist/p+2*cost))
    target = {"B": float("inf"), "M": p+2*sig.atr, "S": sig.mid}[rule]
    return Trade(rule, sig.day, bar.day, p, amount/p, amount*(1+cost),
                 sig.atr, sig.floor, p-dist, target)


def fill(t, bar, pending):
    if bar.o <= t.stop:
        return bar.o, "gap"
    if bar.o >= t.target:
        return t.target, "target_open"
    if pending:
        return bar.o, "signal"
    if bar.l <= t.stop:
        return t.stop, "stop"
    if bar.h >= t.target:
        return t.target, "target"
    return None


def decision(t, b, prev):
    if t.rule == "B":
        return b.c < b.ema50 or (prev.state != "bull" and b.state != "bull")
    if t.rule == "M":
        return t.age >= 3
    return b.c < t.floor or t.age >= 7


def replay(bars, rules, risk=.005, cost=BASE, lag=1):
    """First two candles are context. Signals before the block may open on day one."""
    assert lag in (1, 2)
    cash, t, pending = CASH, None, None
    values, trades = [cash], []
    for i in range(2, len(bars)):
        b, sig = bars[i], bars[i-lag]
        if t is None and sig.signal and sig.signal in rules:
            t = enter(cash, sig, b, risk, cost)
            if t:
                cash -= t.paid
        if t:
            t.age += 1
            sale = fill(t, b, pending == i)
            if sale is None and i == len(bars)-1:
                sale = b.c, "end"
            if sale:
                p, reason = sale
                received = t.units*p*(1-cost)
                cash += received
                trades.append(dict(rule=t.rule, decision=t.decision, bought=t.bought,
                                   sold=b.day, price=t.price, exit=p, units=t.units,
                                   net=received-t.paid, cost=(t.price+p)*t.units*cost,
                                   days=t.age, reason=reason))
                t, pending = None, None
            else:
                if t.rule == "B":
                    t.stop = max(t.stop, b.c-3*t.atr)
                if pending is None and decision(t, b, bars[i-1]):
                    pending = i+lag
        values.append(cash+(t.units*b.c if t else 0))
    return np.array(values), trades


def passive(bars, cost=BASE):
    amount = .25*CASH
    units = amount/bars[2].o
    v = [CASH] + [CASH-amount*(1+cost)+units*b.c for b in bars[2:]]
    v[-1] -= units*bars[-1].c*cost
    return np.array(v), [dict(net=v[-1]-CASH, days=len(bars)-2,
                              cost=cost*(amount+units*bars[-1].c))]


def interval(v):
    r = np.diff(np.log(v))
    if not r.any():
        return [0., 0.]
    n, size = len(r), 30
    rng = np.random.default_rng(3027)
    prefix = np.r_[0., np.cumsum(np.tile(r, 2))]
    k, rem = divmod(n, size)
    starts = rng.integers(n, size=(10000, k+1))
    # Circular block sums, truncating only the last block.
    sums = prefix[starts+np.array([size]*k+[rem])]-prefix[starts]
    return (np.percentile(np.expm1(sums.sum(axis=1)), [2.5, 97.5])*100).tolist()


def metrics(v, trades, count=1, ci=False):
    net = sum(x["net"] for x in trades)/count
    assert abs(net-v[-1]+CASH) < 1e-7
    dd = 1-v/np.maximum.accumulate(v)
    out = dict(n=len(trades), ret=100*net/CASH, dd=100*max(dd),
               cagr=100*((v[-1]/CASH)**(365.25/(len(v)-1))-1),
               cost=sum(x["cost"] for x in trades)/count,
               wins=sum(int(x["net"] > 0) for x in trades),
               time=100*sum(x["days"] for x in trades)/(count*(len(v)-1)))
    if ci:
        out["ci"] = interval(v)
    return out


def evaluate(sample, rules, risk=.005, cost=BASE, lag=1, ci=False, ledger=None):
    results, curves, trades = {}, [], []
    for key, bars in sample.items():
        v, ts = passive(bars, cost) if rules == "hold" else replay(bars, rules, risk, cost, lag)
        results[key] = metrics(v, ts, ci=ci)
        curves.append(v)
        trades.extend(ts)
        if ledger is not None:
            ledger[key] = ts
    results["both"] = metrics(np.mean(curves, axis=0), trades, 2, ci)
    return results


def choose(dev):
    active = ""
    for rule in "BMS":
        normal = evaluate(dev, rule)
        stress = evaluate(dev, rule, cost=.003)
        if normal["both"]["n"] >= 10 and all(
                m[key]["ret"] > 0 for key in ASSETS for m in (normal, stress)):
            active += rule
    trials = {r: evaluate(dev, active, r) for r in (.0025, .005, .01)}
    for risk, table in trials.items():
        if table["both"]["cagr"] >= 1 and max(t["dd"] for t in table.values()) <= 5:
            return active, risk, active, trials
    return "", 0., active, trials


def segment(data, period):
    quote, start, end = PERIODS[period]
    first = (date.fromisoformat(start)-timedelta(days=2)).isoformat()
    out = {}
    for a in ASSETS:
        out[a] = [v for k, v in data[a+"-"+quote].items() if first <= k <= end]
        assert len(out[a]) == (stamp(end)-stamp(start))//DAY+3
    return out


def admissible(results):
    for period in ("check", "eur"):
        for key in ASSETS:
            tests = results[period]["selected"]
            v = tests["base"][key]
            if (v["dd"] > 5 or v["n"] < 20 or v["ci"][0] <= 0 or
                    any(tests[s][key]["ret"] <= 0 for s in ("base", "stress", "delay"))):
                return False
    return True


def study(root, dev_only=False):
    data, hashes = {}, {}
    for quote in ("USDT", "EUR"):
        if quote == "EUR" and dev_only:
            continue
        for a in ASSETS:
            key = a+"-"+quote
            data[key], hashes[key] = getdata(root, key)
    rules, risk, eligible, trials = choose(segment(data, "dev"))
    results, ledger = {}, {}
    for period in (["dev"] if dev_only else PERIODS):
        sample = segment(data, period)
        results[period], ledger[period] = {}, {}
        for label in ("B", "M", "S", "BMS", "selected", "hold", "cash"):
            rr, size = (rules, risk) if label == "selected" else (label, .005)
            if label == "cash":
                rr = ""
            ledger[period][label] = {}
            row = results[period][label] = {}
            for name, cost, lag in (("base", BASE, 1), ("fees", .002, 1),
                                    ("stress", .003, 1), ("delay", BASE, 2)):
                row[name] = evaluate(sample, rr, size, cost, lag, name == "base",
                                     ledger[period][label] if name == "base" else None)
    return dict(data=hashes, eligible=eligible, rules=rules, risk=risk, trials=trials,
                results=results, passed=None if dev_only else admissible(results), trades=ledger)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("data", type=Path)
    ap.add_argument("--dev-only", action="store_true")
    args = ap.parse_args()
    print(json.dumps(study(args.data, args.dev_only), allow_nan=False, indent=2))
