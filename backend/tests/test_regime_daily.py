import asyncio
import unittest
from unittest.mock import patch

import httpx
from fastapi import HTTPException

from app.regime import DAY, WINDOW, classify, snapshot, validate
from app import regime_api as api

N = WINDOW + 29
END = 21000 * DAY


def candles(fn):
    rows = []
    for i in range(N):
        p = fn(i)
        rows.append(list(map(str, (END-(N-i)*DAY, p, p+1, p-1, p, 10, 0, 0, 1))))
    return rows


class TestRegime(unittest.TestCase):
    def test_synthetic_trends(self):
        for fn, expected in [(lambda i: 100+i, "bull"), (lambda i: 600-i, "bear"),
                             (lambda i: 100+(-1)**i, "sideways"), (lambda i: 100, "sideways")]:
            data = snapshot(candles(fn), END, "BTC/EUR")
            self.assertEqual({x["state"] for x in data["history"]}, {expected})
            self.assertFalse(data["live_trading"])
            self.assertEqual(data["volume_ratio"], 1)

    def test_reversal_and_no_future_dependency(self):
        rows = candles(lambda i: 100+i)
        previous = snapshot(rows, END, "BTC/EUR")
        rows[-1][1:5] = ["120","125","115","120"]
        changed = snapshot(rows, END, "BTC/EUR")
        self.assertEqual(changed["state"], "unclear")
        self.assertEqual(previous["history"][:-1], changed["history"][:-1])
        self.assertEqual(len(changed["history"]), 30)

    def test_reject_bad_candles(self):
        for field, value in [(0,str(END)),(0,str(END-2*DAY)),(4,"nan"),(3,"150"),
                             (4,"inf"),(5,"0"),(8,"0")]:
            rows = candles(lambda _: 100)
            rows[-1][field] = value
            with self.assertRaises(ValueError):
                validate(rows, END)
        rows = candles(lambda _: 100)
        for bad in (rows[-100:], rows[::-1], rows[:50]+rows[51:]):
            with self.assertRaises(ValueError):
                validate(bad, END)

    def test_no_range(self):
        rows = candles(lambda _: 100)
        for row in rows:
            row[2:4] = ["100","100"]
        res = classify(validate(rows, END)[-WINDOW:])
        self.assertEqual((res["adx"], res["atr_pct"], res["state"]), (0,0,"sideways"))

    def test_two_public_gets_only(self):
        calls = []
        rows = candles(lambda i: 100+i)

        def reply(request):
            self.assertEqual(request.method, "GET")
            self.assertEqual(str(request.url).split("?")[0], api.HISTORY)
            self.assertNotIn("authorization", request.headers)
            q = request.url.params
            self.assertEqual((q["bar"],q["instId"]),("1Dutc","BTC-EUR"))
            calls.append(int(q["after"]))
            page = [r for r in rows[::-1] if int(r[0])<calls[-1]][:int(q["limit"])]
            return httpx.Response(200, json={"code":"0","data":page})

        async def run():
            async with httpx.AsyncClient(transport=httpx.MockTransport(reply)) as client:
                data = await api.fetch_daily(client,"BTC/EUR",END)
                self.assertEqual(data["state"], "bull")
        asyncio.run(run())
        self.assertEqual(calls, [END, END-200*DAY])

    def test_unavailable_and_unsupported(self):
        with patch.dict(api._cache, {}, clear=True), patch.object(api,"fetch_daily",side_effect=ValueError):
            for pair, code in [("BTC/EUR",503),("FAKE",422)]:
                with self.assertRaises(HTTPException) as ctx:
                    asyncio.run(api.regime(pair))
                self.assertEqual(ctx.exception.status_code,code)
            self.assertFalse(api._cache)
