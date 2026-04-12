"""Tests for stock_prices schema and price_cache_service (Step 1, TDD)."""

import os
import tempfile
import unittest
from datetime import date
from unittest.mock import Mock

from portfoliolab.repositories import portfolio_repository
from portfoliolab.repositories.db import connect
from portfoliolab.services.price_cache_service import (
    StockDataNotFoundError,
    ensure_ohlc_range,
)


class StockPricesSchemaTests(unittest.TestCase):
    def test_init_db_creates_stock_prices_table(self):
        fd, db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        try:
            portfolio_repository.init_db(db_path)
            conn = connect(db_path)
            row = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='stock_prices'"
            ).fetchone()
            conn.close()
            self.assertIsNotNone(row)
        finally:
            os.remove(db_path)


class EnsureOhlcRangeTests(unittest.TestCase):
    def setUp(self):
        fd, db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.db_path = db_path
        portfolio_repository.init_db(db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def _seed_cache(self, symbol, bars):
        portfolio_repository.upsert_stock_bars(self.db_path, symbol, bars)

    def test_uses_cache_and_does_not_call_fetcher_when_weekdays_covered(self):
        start = date(2024, 6, 3)  # Monday
        end = date(2024, 6, 4)  # Tuesday
        self._seed_cache(
            "AAPL",
            [
                {
                    "trade_date": "2024-06-03",
                    "open": 100.0,
                    "high": 101.0,
                    "low": 99.0,
                    "close": 100.5,
                    "volume": 1_000_000.0,
                },
                {
                    "trade_date": "2024-06-04",
                    "open": 100.5,
                    "high": 102.0,
                    "low": 100.0,
                    "close": 101.0,
                    "volume": 1_100_000.0,
                },
            ],
        )
        fetch_fn = Mock(side_effect=AssertionError("fetcher should not run"))

        rows = ensure_ohlc_range(self.db_path, "aapl", start, end, fetcher=fetch_fn)

        fetch_fn.assert_not_called()
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["trade_date"], "2024-06-03")
        self.assertEqual(rows[0]["close"], 100.5)
        self.assertEqual(rows[1]["trade_date"], "2024-06-04")
        self.assertEqual(rows[1]["volume"], 1_100_000.0)

    def test_inserts_on_empty_cache_and_second_call_skips_fetcher(self):
        start = date(2024, 6, 3)
        end = date(2024, 6, 4)

        bars = [
            {
                "trade_date": date(2024, 6, 3),
                "open": 10.0,
                "high": 11.0,
                "low": 9.0,
                "close": 10.5,
                "volume": 500.0,
            },
            {
                "trade_date": "2024-06-04",
                "open": 10.5,
                "high": 12.0,
                "low": 10.0,
                "close": 11.5,
                "volume": 600.0,
            },
        ]
        fetch_fn = Mock(return_value=bars)

        ensure_ohlc_range(self.db_path, "MSFT", start, end, fetcher=fetch_fn)
        self.assertEqual(fetch_fn.call_count, 1)

        fetch_fn.reset_mock()
        ensure_ohlc_range(self.db_path, "MSFT", start, end, fetcher=fetch_fn)
        fetch_fn.assert_not_called()

        rows = portfolio_repository.get_stock_prices_in_range(
            self.db_path, "MSFT", start, end
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["close"], 11.5)

    def test_empty_fetch_raises_stock_not_found(self):
        start = date(2024, 6, 3)
        end = date(2024, 6, 4)
        fetch_fn = Mock(return_value=[])

        with self.assertRaises(StockDataNotFoundError) as ctx:
            ensure_ohlc_range(self.db_path, "BADSYM", start, end, fetcher=fetch_fn)

        self.assertIn("not found", str(ctx.exception).lower())

    def test_partial_cache_with_empty_fetch_returns_cached_weekdays(self):
        """Do not discard cached bars when fetcher fails (e.g. network); holidays may leave gaps."""
        start = date(2024, 6, 3)
        end = date(2024, 6, 4)
        self._seed_cache(
            "NVDA",
            [
                {
                    "trade_date": "2024-06-03",
                    "open": 1.0,
                    "high": 2.0,
                    "low": 0.5,
                    "close": 1.5,
                    "volume": 100.0,
                },
            ],
        )
        fetch_fn = Mock(return_value=[])

        rows = ensure_ohlc_range(self.db_path, "NVDA", start, end, fetcher=fetch_fn)

        fetch_fn.assert_called_once()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["trade_date"], "2024-06-03")
        self.assertEqual(rows[0]["close"], 1.5)


if __name__ == "__main__":
    unittest.main()
