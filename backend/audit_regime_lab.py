"""Audit base ledgers from regime_lab.py independently of its execution functions."""
import json
import sys
from pathlib import Path
from datetime import date, timedelta
from math import isclose

root = Path(sys.argv[1])
study = json.loads(Path(sys.argv[2]).read_text())
periods = {
    "dev": ("USDT", "2020-01-01", "2023-12-31"),
    "check": ("USDT", "2024-01-01", "2024-12-31"),
    "eur": ("EUR", "2025-01-01", "2026-12-26"),
    "2025": ("EUR", "2025-01-01", "2025-12-31"),
    "2026": ("EUR", "2026-01-01", "2026-12-26"),
}


def same(x, y):
    if not isclose(x, y, abs_tol=1e-8):
        raise ValueError((x, y))


def prices(key):
    rows = json.loads((root/(key+".json")).read_text())
    if key.endswith("USDT"):
        rows += json.loads((root/(key+"-2024.json")).read_text())
    return {(date(1970,1,1)+timedelta(days=int(r[0])//86400000)).isoformat():
            list(map(float, r[1:5])) for r in rows}


def verify(v, summary):
    high, dd = 1000., 0.
    for x in v:
        high = max(high, x)
        dd = max(dd, 100*(high-x)/high)
    same((v[-1]-1000)/10, summary["ret"])
    same(dd, summary["dd"])


def ledger(ts, prices, days):
    profit = dict.fromkeys(days, 0.)
    prev = ""
    for t in ts:
        a, b = t["bought"], t["sold"]
        assert prev < a <= b and a in profit and b in profit
        assert date.fromisoformat(a)-date.fromisoformat(t["decision"]) == timedelta(days=1)
        prev = b
        same(prices[a][0], t["price"])
        p, q = t["exit"], t["units"]
        assert prices[b][2] <= p <= prices[b][1] or t["reason"] == "target_open"
        fee = (p+t["price"])*q*.0025
        same(t["cost"], fee)
        same(t["net"], (p-t["price"])*q-fee)
        # Reconstruct P&L from successive price changes and two debits.
        profit[a] -= t["price"]*q*.0025
        profit[b] -= p*q*.0025
        last = t["price"]
        for d in days:
            if a <= d <= b:
                mark = p if d == b else prices[d][3]
                profit[d] += (mark-last)*q
                last = mark
    v = [1000.]
    for delta in profit.values():
        v.append(v[-1]+delta)
    return v


checks = 0
for period, (quote, start, end) in periods.items():
    data = {a: prices(a+"-"+quote) for a in ("BTC", "ETH")}
    days = sorted(d for d in data["BTC"] if start <= d <= end)
    for rule in ("B","M","S","BMS","selected","cash","hold"):
        stats = study["results"][period][rule]["base"]
        vectors = []
        for a, raw in data.items():
            if rule == "hold":
                v = [1000.] + [750.-.625+250*raw[d][3]/raw[start][0] for d in days]
                v[-1] -= .625*raw[end][3]/raw[start][0]
            else:
                ts = study["trades"][period][rule][a]
                assert len(ts) == stats[a]["n"]
                v = ledger(ts, raw, days)
            verify(v, stats[a])
            vectors.append(v)
        verify([(x+y)/2 for x, y in zip(*vectors)], stats["both"])
        checks += 3
print(checks, "base curves reconciled (including repeated controls)")
