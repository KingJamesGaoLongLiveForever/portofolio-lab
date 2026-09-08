"""Tests for portfolio_analytics_service (Step 3 dashboard analytics, TDD)."""

import os
import tempfile
import unittest
from datetime import date

from portfoliolab.repositories import portfolio_repository
from portfoliolab.repositories.db import connect
from portfoliolab.services import analysis_service
from portfoliolab.services.portfolio_analytics_service import build_dashboard_analytics


def _bar(d: str, close: float) -> dict:
    c = float(close)
    return {
        "trade_date": d,
        "open": c,
        "high": c + 0.5,
        "low": c - 0.5,
        "close": c,
        "volume": 1_000.0,
    }


class PortfolioAnalyticsServiceTests(unittest.TestCase):
    def setUp(self):
        fd, db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.db_path = db_path
        portfolio_repository.init_db(db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def _user_id(self) -> int:
        return portfolio_repository.insert_user_with_starter_data(
            self.db_path, "anuser", "an@example.com", "hash"
        )

    def _buy(self, user_id: int, symbol: str, qty: float, price: float, created_at: str):
        conn = connect(self.db_path)
        conn.execute(
            """
            INSERT INTO transactions (
                user_id, symbol, asset_type, side, quantity, price,
                total_amount, current_price, created_at
            )
            VALUES (?, ?, 'Stock', 'BUY', ?, ?, ?, ?, ?)
            """,
            (user_id, symbol.upper(), qty, price, qty * price, price, created_at),
        )
        conn.execute(
            """
            INSERT INTO holdings (user_id, symbol, asset_type, quantity, avg_cost, current_price)
            VALUES (?, ?, 'Stock', ?, ?, ?)
            ON CONFLICT(user_id, symbol) DO UPDATE SET
                quantity = quantity + excluded.quantity,
                avg_cost = (avg_cost * quantity + excluded.avg_cost * excluded.quantity)
                    / (quantity + excluded.quantity),
                current_price = excluded.current_price,
                updated_at = CURRENT_TIMESTAMP
            """,
            (user_id, symbol.upper(), qty, price, price),
        )
        conn.execute(
            "UPDATE users SET cash_balance = cash_balance - ? WHERE id = ?",
            (qty * price, user_id),
        )
        conn.commit()
        conn.close()

    def test_sharpe_near_zero_for_flat_single_symbol(self):
        uid = self._user_id()
        days = [
            "2024-06-03",
            "2024-06-04",
            "2024-06-05",
            "2024-06-06",
            "2024-06-07",
            "2024-06-10",
            "2024-06-11",
        ]
        for d in days:
            portfolio_repository.upsert_stock_bars(
                self.db_path, "AAA", [_bar(d, 100.0)]
            )
            portfolio_repository.upsert_stock_bars(
                self.db_path, "SPY", [_bar(d, 400.0)]
            )
        self._buy(uid, "AAA", 10.0, 100.0, "2024-06-02 10:00:00")

        out = build_dashboard_analytics(
            self.db_path, uid, lookback_calendar_days=60, line_trading_days=30, rng_seed=1
        )

        self.assertLess(abs(out["sharpe_ratio"]), 0.02)

    def test_sharpe_ignores_pre_trade_cash_window(self):
        uid = self._user_id()
        days = [
            "2024-06-03",
            "2024-06-04",
            "2024-06-05",
            "2024-06-06",
            "2024-06-07",
            "2024-06-10",
            "2024-06-11",
            "2024-06-12",
            "2024-06-13",
            "2024-06-14",
            "2024-06-17",
            "2024-06-18",
            "2024-06-19",
            "2024-06-20",
            "2024-06-21",
            "2024-06-24",
        ]
        aaa_closes = [
            100.0,
            100.0,
            100.0,
            100.0,
            100.0,
            100.2,
            100.4,
            100.1,
            100.3,
            100.5,
            100.8,
            100.6,
            100.9,
            101.1,
            101.0,
            101.3,
        ]
        for d, close in zip(days, aaa_closes, strict=True):
            portfolio_repository.upsert_stock_bars(self.db_path, "AAA", [_bar(d, close)])
            portfolio_repository.upsert_stock_bars(self.db_path, "SPY", [_bar(d, 400.0)])
        self._buy(uid, "AAA", 10.0, 100.0, "2024-06-10 10:00:00")

        out = build_dashboard_analytics(
            self.db_path, uid, lookback_calendar_days=60, line_trading_days=30, rng_seed=7
        )

        expected_metric_window = [
            1_000_002.0,
            1_000_004.0,
            1_000_001.0,
            1_000_003.0,
            1_000_005.0,
            1_000_008.0,
            1_000_006.0,
            1_000_009.0,
            1_000_011.0,
            1_000_010.0,
            1_000_013.0,
        ]
        expected_sharpe = round(analysis_service.sharpe_ratio(expected_metric_window), 4)

        self.assertEqual(len(out["line"]["dates"]), len(days))
        self.assertEqual(out["line"]["dates"][0], days[0])
        self.assertEqual(out["sharpe_ratio"], expected_sharpe)
        self.assertTrue(out["has_sharpe_data"])
        self.assertEqual(out["sharpe_status_note"], "")

    def test_sharpe_marks_insufficient_post_trade_history(self):
        uid = self._user_id()
        days = [
            "2024-06-03",
            "2024-06-04",
            "2024-06-05",
            "2024-06-06",
        ]
        aaa_closes = [100.0, 100.0, 100.2, 100.4]
        for d, close in zip(days, aaa_closes, strict=True):
            portfolio_repository.upsert_stock_bars(self.db_path, "AAA", [_bar(d, close)])
            portfolio_repository.upsert_stock_bars(self.db_path, "SPY", [_bar(d, 400.0)])
        self._buy(uid, "AAA", 10.0, 100.0, "2024-06-05 10:00:00")

        out = build_dashboard_analytics(
            self.db_path, uid, lookback_calendar_days=60, line_trading_days=30, rng_seed=8
        )

        self.assertEqual(out["sharpe_ratio"], 0.0)
        self.assertFalse(out["has_sharpe_data"])
        self.assertIn("at least 10 post-trade daily returns", out["sharpe_status_note"])

    def test_line_series_respects_line_trading_days_cap(self):
        uid = self._user_id()
        days = [f"2024-08-{i:02d}" for i in range(5, 25)]  # 08-05 .. 08-24
        for d in days:
            portfolio_repository.upsert_stock_bars(self.db_path, "AAA", [_bar(d, 100.0)])
            portfolio_repository.upsert_stock_bars(self.db_path, "SPY", [_bar(d, 400.0)])
        self._buy(uid, "AAA", 1.0, 100.0, "2024-08-04 10:00:00")

        short = build_dashboard_analytics(
            self.db_path, uid, lookback_calendar_days=90, line_trading_days=10, rng_seed=3
        )
        long = build_dashboard_analytics(
            self.db_path, uid, lookback_calendar_days=90, line_trading_days=30, rng_seed=3
        )
        self.assertLessEqual(len(short["line"]["dates"]), len(long["line"]["dates"]))
        self.assertLessEqual(len(short["line"]["dates"]), 10)
        self.assertGreater(len(long["line"]["dates"]), len(short["line"]["dates"]))

    def test_spy_comparison_aligned_series_same_length(self):
        uid = self._user_id()
        spy_closes = [400.0, 402.0, 401.0, 405.0, 410.0, 408.0, 412.0]
        days = [
            "2024-06-03",
            "2024-06-04",
            "2024-06-05",
            "2024-06-06",
            "2024-06-07",
            "2024-06-10",
            "2024-06-11",
        ]
        for d, sp in zip(days, spy_closes, strict=True):
            portfolio_repository.upsert_stock_bars(self.db_path, "AAA", [_bar(d, 100.0)])
            portfolio_repository.upsert_stock_bars(self.db_path, "SPY", [_bar(d, sp)])
        self._buy(uid, "AAA", 10.0, 100.0, "2024-06-02 10:00:00")

        out = build_dashboard_analytics(
            self.db_path, uid, lookback_calendar_days=60, line_trading_days=30, rng_seed=2
        )
        line = out["line"]
        self.assertGreaterEqual(len(line["dates"]), 2)
        self.assertEqual(len(line["portfolio_indexed"]), len(line["spy_indexed"]))
        self.assertEqual(len(line["dates"]), len(line["portfolio_indexed"]))
        self.assertGreater(max(line["spy_indexed"]) - min(line["spy_indexed"]), 0.1)

    def test_efficient_frontier_payload_shape_deterministic_seed(self):
        uid = self._user_id()
        days = [f"2024-07-{i:02d}" for i in range(2, 16)]  # 07-02 .. 07-15
        for d in days:
            portfolio_repository.upsert_stock_bars(
                self.db_path, "AAA", [_bar(d, 50.0 + 0.1 * int(d[-2:]))]
            )
            portfolio_repository.upsert_stock_bars(
                self.db_path, "BBB", [_bar(d, 80.0 + 0.2 * int(d[-2:]))]
            )
            portfolio_repository.upsert_stock_bars(
                self.db_path, "SPY", [_bar(d, 450.0)]
            )
        self._buy(uid, "AAA", 5.0, 50.0, "2024-07-01 09:00:00")
        self._buy(uid, "BBB", 3.0, 80.0, "2024-07-01 09:05:00")

        a = build_dashboard_analytics(
            self.db_path,
            uid,
            lookback_calendar_days=90,
            frontier_simulations=40,
            rng_seed=99,
        )
        b = build_dashboard_analytics(
            self.db_path,
            uid,
            lookback_calendar_days=90,
            frontier_simulations=40,
            rng_seed=99,
        )

        self.assertIn("frontier_points", a["frontier"])
        self.assertIn("current_point", a["frontier"])
        self.assertGreater(len(a["frontier"]["frontier_points"]), 5)
        self.assertIn("vol", a["frontier"]["current_point"])
        self.assertIn("ret", a["frontier"]["current_point"])
        self.assertEqual(
            [p["vol"] for p in a["frontier"]["frontier_points"][:5]],
            [p["vol"] for p in b["frontier"]["frontier_points"][:5]],
        )

    def test_history_includes_fully_sold_assets(self):
        uid = self._user_id()
        for d, price in [('2024-06-03',100.0),('2024-06-04',110.0),('2024-06-05',120.0)]:
            portfolio_repository.upsert_stock_bars(self.db_path, 'AAA', [_bar(d,price)])
            portfolio_repository.upsert_stock_bars(self.db_path, 'SPY', [_bar(d,400.0)])
        self._buy(uid,'AAA',10,100,'2024-06-03 09:00:00')
        conn=connect(self.db_path)
        conn.execute("INSERT INTO transactions (user_id,symbol,asset_type,side,quantity,price,total_amount,current_price,created_at) VALUES (?, 'AAA','Stock','SELL',10,120,1200,120,'2024-06-05 12:00:00')",(uid,))
        conn.execute("DELETE FROM holdings WHERE user_id=? AND symbol='AAA'",(uid,))
        conn.execute("UPDATE users SET cash_balance=cash_balance+1200 WHERE id=?",(uid,))
        conn.commit();conn.close()
        out=build_dashboard_analytics(self.db_path,uid,lookback_calendar_days=30)
        self.assertEqual(out['line']['dates'],['2024-06-03','2024-06-04','2024-06-05'])
        self.assertEqual(out['line']['portfolio_usd'],[1000000.0,1000100.0,1000200.0])


if __name__ == "__main__":
    unittest.main()
