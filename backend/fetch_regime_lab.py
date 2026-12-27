"""Optional public candle fetcher for regime lab 01. No credentials. No orders."""
import json
import sys
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from regime_lab import DAY, stamp, validate


def fetch(pair, start, end):
    rows = []
    cursor, first = stamp(end)+DAY, stamp(start)
    while cursor > first:
        n = min(300, (cursor-first)//DAY)
        query = urlencode(dict(instId=pair, bar="1Dutc", limit=n, after=cursor))
        with urlopen("https://www.okx.com/api/v5/market/history-candles?"+query,
                     timeout=30) as resp:
            body = json.load(resp)
        if body.get("code") != "0" or not body.get("data"):
            raise ValueError(f"{pair} missing page at {cursor}")
        page = sorted(body["data"], key=lambda r: int(r[0]))
        if len(page) > n or int(page[-1][0]) != cursor-DAY:
            raise ValueError(f"{pair} unexpected date or page size")
        rows[:0] = page
        cursor -= len(page)*DAY
        time.sleep(.5)
    validate(rows, stamp(end)+DAY)
    return rows


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(exist_ok=True, parents=True)
    for a in ("BTC", "ETH"):
        for symbol, suffix, start, last in (
            ("-EUR", "", "2023-11-21", "2026-12-26"),
            ("-USDT", "", "2019-01-01", "2023-12-31"),
            ("-USDT", "-2024", "2024-01-01", "2024-12-31"),
        ):
            dest = root/(a+symbol+suffix+".json")
            candles = fetch(a+symbol, start, last)
            with dest.open("x") as f:
                json.dump(candles, f)
            print(dest, len(candles))
