"""Descriptive daily regimes. No trading engine, persistence, or order access."""
from datetime import UTC, datetime
from math import isfinite
from statistics import median

DAY = 86_400_000
WINDOW = 350
PAIRS = ("BTC/EUR", "ETH/EUR", "ZEC/USDT")


def validate(rows, end_ms):
    """Ascending contiguous OKX candles. end_ms is the first excluded UTC midnight."""
    if len(rows) < WINDOW or end_ms % DAY:
        raise ValueError("insufficient history or unaligned cutoff")
    result = []
    for i, row in enumerate(rows):
        if not isinstance(row, (list, tuple)) or len(row) != 9 or row[8] != "1":
            raise ValueError("unconfirmed or malformed candle")
        if int(row[0]) != end_ms - (len(rows)-i)*DAY:
            raise ValueError("non-contiguous or stale daily data")
        o, h, low, c, volume = map(float, row[1:6])
        if not all(isfinite(x) and x > 0 for x in (o, h, low, c, volume)):
            raise ValueError("invalid price or volume")
        if not low <= min(o, c) <= max(o, c) <= h:
            raise ValueError("inconsistent OHLC")
        result.append((h, low, c, volume))
    return result


def _smooth(xs, n, alpha):
    value = sum(xs[:n]) / n
    out = [value]
    for x in xs[n:]:
        value += alpha * (x - value)
        out.append(value)
    return out


def _state(price, fast, change, atr, adx, plus, minus):
    if atr == 0 or adx < 20:
        return "sideways"
    if price > fast and change > 0.5*atr and plus > minus:
        return "bull"
    if price < fast and change < -0.5*atr and minus > plus:
        return "bear"
    return "unclear"


def range_context(prices):
    """Use robust displacement in the channel and short-run path efficiency."""
    recent = prices[-60:]
    ordered = sorted(recent)
    width = ordered[-4] - ordered[3]  # remove the three extremes on each side
    shift = abs(median(recent[:14]) - median(recent[-14:]))
    path = sum(abs(a-b) for a, b in zip(recent[-21:-1], recent[-20:]))
    efficiency = abs(recent[-1]-recent[-21])/path if path else 0
    breakout = not min(recent[-21:-1]) <= recent[-1] <= max(recent[-21:-1])
    balanced = shift <= 0.55 * width
    return balanced, efficiency, breakout


def _candidate(prices, base, adx):
    balanced, efficiency, breakout = range_context(prices)
    if balanced and efficiency <= 0.45 and not breakout and adx < 35:
        return "sideways"
    return "unclear" if base == "sideways" else base


def classify(bars, *, legacy=False):
    """Fixed window for identical historical replay and dashboard output."""
    if len(bars) != WINDOW:
        raise ValueError("expected 350 validated days")
    close = [b[2] for b in bars]
    ema50 = _smooth(close, 50, 2/51)
    ema200 = _smooth(close, 200, 2/201)
    tr, positive, negative = [], [], []
    for (ph, pl, pc, _), (h, low, _, _) in zip(bars, bars[1:]):
        up, down = h-ph, pl-low
        tr.append(max(h-low, abs(h-pc), abs(low-pc)))
        positive.append(up if up > down and up > 0 else 0)
        negative.append(down if down > up and down > 0 else 0)
    atr, pos, neg = [_smooth(x, 14, 1/14) for x in (tr, positive, negative)]
    dx = [100*abs(p-m)/(p+m) if p+m else 0 for p, m in zip(pos, neg)]
    adx = _smooth(dx, 14, 1/14)
    # All arrays end on the same UTC day, despite their different initial seeds.
    signals = [_state(close[i], ema50[i], ema50[i]-ema50[i-10],
                      atr[i], adx[i], pos[i], neg[i]) for i in (-2, -1)]
    if not legacy:
        signals = [_candidate(close[:-1], signals[0], adx[-2]),
                   _candidate(close, signals[1], adx[-1])]
    label = signals[1] if signals[0] == signals[1] else "unclear"
    return dict(state=label, candidate=signals[1], close=close[-1],
                ema50=round(ema50[-1], 6), ema200=round(ema200[-1], 6),
                ema_change=round(ema50[-1]-ema50[-11], 6),
                adx=round(adx[-1], 2), atr_pct=round(100*atr[-1]/close[-1], 2),
                plus_di=round(100*pos[-1]/atr[-1], 2) if atr[-1] else 0,
                minus_di=round(100*neg[-1]/atr[-1], 2) if atr[-1] else 0,
                volume_ratio=round(bars[-1][3]*20/sum(b[3] for b in bars[-21:-1]), 2))


def snapshot(rows, end_ms, pair):
    if pair not in PAIRS or len(rows) != WINDOW + 29:
        raise ValueError("unknown pair or incomplete series")
    bars = validate(rows, end_ms)
    points = []
    for i in range(30):
        result = classify(bars[i:i+WINDOW])
        day = datetime.fromtimestamp((end_ms-(30-i)*DAY)/1000, UTC).date().isoformat()
        points.append({"date": day, "state": result["state"]})
    prices = [b[2] for b in bars]
    balanced, efficiency, breakout = range_context(prices)
    previous = classify(bars[-WINDOW:], legacy=True)
    return dict(range_balanced=balanced, efficiency_pct=round(100*efficiency, 2),
                breakout=breakout, v1_state=previous["state"],
                pair=pair, source="OKX spot", interval="1Dutc", date=points[-1]["date"],
                **result, history=points, version="daily-v2", live_trading=False)
