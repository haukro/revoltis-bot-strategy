"""Run from backend: python regime_check.py BTC-EUR.json ETH-EUR.json ZEC-USDT.json
Each file is an ascending JSON array of closed OKX 1Dutc spot candle rows.
No network, database, strategy or simulated order access.
"""
from collections import Counter
import json
from math import log
from pathlib import Path
from statistics import linear_regression, correlation
import sys

from app.regime import DAY, WINDOW, PAIRS, classify, validate, snapshot


def reference(bars):
    # Independent descriptive baseline. Not a forward return or ground truth.
    values = [log(x[2]) for x in bars[-60:]]
    if max(values) == min(values):
        return "sideways"
    x = range(60)
    slope = linear_regression(x, values).slope
    if correlation(x, values)**2 < 0.35 or abs(slope*59) < log(1.05):
        return "sideways"
    return "bull" if slope > 0 else "bear"


def audit(raw, pair):
    end = int(raw[-1][0])+DAY
    bars = validate(raw, end)
    counts, matches, cross = Counter(), Counter(), Counter()
    timeline = []
    for i in range(WINDOW, len(raw)+1):
        window = bars[i-WINDOW:i]
        state = classify(window)["state"]
        other = reference(window)
        counts[state] += 1
        matches[state] += int(state == other)
        cross[state+"-"+other] += 1
        timeline.append(state)
    # Check rolling vs batch labels across every complete dashboard history.
    checks = 0
    for i in range(WINDOW+29,len(raw)+1,30):
        result = snapshot(raw[i-WINDOW-29:i], int(raw[i-1][0])+DAY, pair)
        if [x["state"] for x in result["history"]] != timeline[i-WINDOW-29:i-WINDOW+1]:
            raise AssertionError("rolling window mismatch")
        checks += 30
    return dict(pair=pair, days=len(timeline), counts=dict(counts), matches=dict(matches),
                confusion=dict(cross), replay_checks=checks,
                changes=sum(a!=b for a,b in zip(timeline,timeline[1:])))


if __name__ == "__main__":
    for name in sys.argv[1:]:
        path = Path(name)
        pair = path.stem.replace("-", "/")
        if pair not in PAIRS:
            raise ValueError(pair)
        print(json.dumps(audit(json.loads(path.read_text()),pair)))
