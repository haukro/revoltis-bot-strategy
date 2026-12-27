"""On-demand public data only. Keeps its own cache apart from other simulations."""
import asyncio
from datetime import UTC, datetime

import httpx
from fastapi import APIRouter, HTTPException

from .regime import DAY, PAIRS, WINDOW, snapshot

router = APIRouter()
HISTORY = "https://www.okx.com/api/v5/market/history-candles"
_cache = {}
_locks = {pair: asyncio.Lock() for pair in PAIRS}


async def fetch_daily(client, pair, cutoff):
    pages = []
    for offset, size in ((0, 200), (200, WINDOW + 29 - 200)):
        response = await client.get(HISTORY, params={
            "instId": pair.replace("/", "-"), "bar": "1Dutc",
            "after": cutoff - offset*DAY, "limit": size,
        })
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict) or payload.get("code") != "0":
            raise ValueError("OKX error")
        rows = payload.get("data")
        if not isinstance(rows, list) or len(rows) != size:
            raise ValueError("incomplete daily page")
        pages = rows[::-1] + pages
    return snapshot(pages, cutoff, pair)


@router.get("/api/market/regime")
async def regime(pair: str = "BTC/EUR"):
    if pair not in PAIRS:
        raise HTTPException(422, "Nepodporovaný pár.")
    async with _locks[pair]:
        cutoff = int(datetime.now(UTC).timestamp()*1000)//DAY*DAY
        if pair in _cache and _cache[pair][0] == cutoff:
            return _cache[pair][1]
        try:
            async with httpx.AsyncClient(timeout=6, trust_env=False) as client:
                result = await fetch_daily(client, pair, cutoff)
        except (httpx.HTTPError, ValueError, TypeError, OverflowError) as exc:
            raise HTTPException(503, "Chýbajú overené denné dáta OKX.") from exc
        _cache[pair] = cutoff, result
        return result
