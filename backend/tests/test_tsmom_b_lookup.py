"""Synthetic-only regression tests for TEST-SPEC-002 record lookups."""

import asyncio
from datetime import datetime, UTC
from unittest.mock import AsyncMock, Mock, call

import pytest
from fastapi import HTTPException

from app import main


SPEC = "TEST-SPEC-002"
SNAPSHOT_KEY = f"tsmom_b_v1:{SPEC}:ZEC:20260924_20261223"
SNAPSHOT_QUERY = (
    "request->>kind=eq.tsmom_b_v1_data"
    f"&request->>snapshot_key=eq.{SNAPSHOT_KEY}"
    "&order=created_at.desc&limit=1"
)
EVAL_QUERY = (
    "request->>kind=eq.tsmom_b_v1_official_evaluation"
    f"&request->>test_spec=eq.{SPEC}&order=created_at.desc&limit=1"
)


def data_query(symbol):
    return (
        "request->>kind=eq.tsmom_b_v1_data"
        f"&request->>test_spec=eq.{SPEC}&request->>symbol=eq.{symbol}"
        "&order=created_at.desc&limit=1"
    )


def snapshot(symbol):
    return {
        "id": f"synthetic-{symbol}",
        "request": {
            "kind": "tsmom_b_v1_data",
            "test_spec": SPEC,
            "symbol": symbol,
            "snapshot_key": f"tsmom_b_v1:{SPEC}:{symbol}:20260924_20261223",
        },
        "result": {"snapshot": "synthetic-only"},
    }


@pytest.fixture
def runner(monkeypatch):
    # The clock is fixed after the fold, but the actual evaluation window is untouched.
    class AfterFold(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 24, 0, 0, tzinfo=UTC)

    monkeypatch.setattr(main, "datetime", AfterFold)
    monkeypatch.setattr(main, "persistence_status", lambda: {
        "durable": True, "production_ready": True,
    })
    read = AsyncMock()
    write = AsyncMock()
    candles = AsyncMock()
    simulate = Mock()
    monkeypatch.setattr(main, "supabase_get", read)
    monkeypatch.setattr(main, "supabase_upsert", write)
    monkeypatch.setattr(main, "load_okx_candles", candles)
    monkeypatch.setattr(main, "simulate_b_v1", simulate)
    monkeypatch.setattr(main, "tsmom_b_v1_smoke_cases", lambda: {"synthetic": True})
    yield read, candles
    write.assert_not_awaited()
    simulate.assert_not_called()


def test_b_v1_data_reuses_snapshot_without_loading_unrelated_results(runner):
    read, candles = runner
    prior = snapshot("ZEC")
    read.return_value = [prior]
    assert asyncio.run(main.tsmom_b_v1_data("ZEC")) is prior
    read.assert_awaited_once_with("optimizer_runs", SNAPSHOT_QUERY)
    candles.assert_not_awaited()


def test_b_v1_data_absent_snapshot_proceeds_to_original_data_checks(runner):
    read, candles = runner
    read.return_value = []
    candles.return_value = []
    with pytest.raises(HTTPException) as exc:
        asyncio.run(main.tsmom_b_v1_data("ZEC"))
    assert exc.value.status_code == 409
    assert "dataset incomplete" in exc.value.detail
    read.assert_awaited_once_with("optimizer_runs", SNAPSHOT_QUERY)
    candles.assert_awaited_once()


def test_b_v1_evaluate_reuses_existing_official_record(runner):
    read, candles = runner
    prior = {
        "id": "synthetic-evaluation",
        "request": {"kind": "tsmom_b_v1_official_evaluation", "test_spec": SPEC},
        "result": {"synthetic": True},
    }
    read.return_value = [prior]
    assert asyncio.run(main.evaluate_tsmom_b_v1()) is prior
    read.assert_awaited_once_with("optimizer_runs", EVAL_QUERY)
    candles.assert_not_awaited()


def test_b_v1_load_fetches_only_one_matching_record_per_symbol(runner):
    read, _ = runner
    zec, btc = snapshot("ZEC"), snapshot("BTC")
    read.side_effect = [[zec], [btc]]
    assert asyncio.run(main._load_tsmom_b_v1_data()) == {"ZEC": zec, "BTC": btc}
    assert read.await_args_list == [
        call("optimizer_runs", data_query("ZEC")),
        call("optimizer_runs", data_query("BTC")),
    ]


def test_b_v1_missing_btc_still_invalidates_evaluation(runner):
    read, candles = runner
    read.side_effect = [[], [snapshot("ZEC")], []]
    with pytest.raises(HTTPException) as exc:
        asyncio.run(main.evaluate_tsmom_b_v1())
    assert exc.value.status_code == 409
    assert exc.value.detail == "Chýbajú B-v1 snapshoty: BTC."
    assert read.await_args_list == [
        call("optimizer_runs", EVAL_QUERY),
        call("optimizer_runs", data_query("ZEC")),
        call("optimizer_runs", data_query("BTC")),
    ]
    candles.assert_not_awaited()


def test_b_v1_lookup_fails_closed_if_server_returns_unrelated_record(runner):
    read, candles = runner
    read.return_value = [snapshot("BTC")]
    with pytest.raises(HTTPException) as exc:
        asyncio.run(main.tsmom_b_v1_data("ZEC"))
    assert exc.value.status_code == 502
    read.assert_awaited_once_with("optimizer_runs", SNAPSHOT_QUERY)
    candles.assert_not_awaited()


def test_b_v1_demo_keeps_python_filter_and_latest_first(runner, monkeypatch):
    read, candles = runner
    monkeypatch.setattr(main, "persistence_status", lambda: {
        "durable": False, "production_ready": True,
    })
    newest = snapshot("ZEC")
    older = dict(newest, id="older")
    read.return_value = [snapshot("BTC"), newest, older]
    assert asyncio.run(main.tsmom_b_v1_data("ZEC")) is newest
    read.assert_awaited_once_with("optimizer_runs", "order=created_at.desc&limit=100")
    candles.assert_not_awaited()


def test_b_v1_pre_fold_guard_remains_before_read(runner, monkeypatch):
    read, candles = runner

    class BeforeFold(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 12, 23, 11, 59, tzinfo=UTC)

    monkeypatch.setattr(main, "datetime", BeforeFold)
    for operation in (main.tsmom_b_v1_data("ZEC"), main.evaluate_tsmom_b_v1()):
        with pytest.raises(HTTPException) as exc:
            asyncio.run(operation)
        assert exc.value.status_code == 409
    read.assert_not_awaited()
    candles.assert_not_awaited()
