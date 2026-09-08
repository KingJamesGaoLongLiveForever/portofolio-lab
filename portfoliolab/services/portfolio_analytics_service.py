"""
Portfolio-level analytics for the dashboard (Screen 6): Sharpe, value vs SPY, efficient frontier MVP.

Uses cached OHLC in stock_prices and replays transactions from the standard starting cash balance.
"""

from __future__ import annotations

import math
import random
import statistics
from datetime import date, timedelta
from typing import Any, Sequence

from portfoliolab.repositories import portfolio_repository
from portfoliolab.repositories.db import connect
from portfoliolab.services import analysis_service

BENCHMARK_SYMBOL = "SPY"
STARTING_CASH = float(portfolio_repository.STARTING_CASH_BALANCE)
LINE_TRADING_DAYS_DEFAULT = 30
FRONTIER_MAX_SYMBOLS = 5
MIN_SHARPE_DAILY_RETURNS = 10


def _tx_date(created_at: str) -> date:
    s = (created_at or "")[:10]
    return date.fromisoformat(s)


def _replay_at_date(transactions_asc: Sequence[dict], as_of: date) -> tuple[float, dict[str, float]]:
    cash = STARTING_CASH
    holdings: dict[str, float] = {}

    for tx in transactions_asc:
        if _tx_date(tx["created_at"]) > as_of:
            break
        sym = str(tx["symbol"]).upper()
        qty = float(tx["quantity"])
        price = float(tx["price"])
        side = str(tx["side"]).upper()
        total = qty * price

        if side == "BUY":
            cash -= total
            holdings[sym] = holdings.get(sym, 0.0) + qty
        else:
            cash += total
            cur = holdings.get(sym, 0.0) - qty
            if cur <= 1e-12:
                holdings.pop(sym, None)
            else:
                holdings[sym] = cur

    return cash, holdings


def _close_map_for_range(db_path: str, symbol: str, start_d: date, end_d: date) -> dict[str, float]:
    rows = portfolio_repository.get_stock_prices_in_range(db_path, symbol, start_d, end_d)
    return {str(r["trade_date"])[:10]: float(r["close"]) for r in rows}


def _forward_filled_series(calendar: Sequence[str], close_map: dict[str, float]) -> list[float | None]:
    last: float | None = None
    out: list[float | None] = []
    for ds in calendar:
        if ds in close_map:
            last = close_map[ds]
        out.append(last)
    return out


def _infer_end_date(db_path: str) -> date:
    conn = connect(db_path)
    row = conn.execute("SELECT MAX(trade_date) FROM stock_prices").fetchone()
    conn.close()
    if row and row[0]:
        return date.fromisoformat(str(row[0])[:10])
    return date.today()


def _master_calendar(
    db_path: str, user_id: int, start_d: date, end_d: date
) -> tuple[list[str], date, date]:
    spy = portfolio_repository.get_stock_prices_in_range(db_path, BENCHMARK_SYMBOL, start_d, end_d)
    if spy:
        cal = [str(r["trade_date"])[:10] for r in spy]
        return cal, start_d, end_d

    dates: set[str] = set()
    for row in portfolio_repository.get_user_holdings(db_path, user_id):
        sym = row["symbol"]
        for r in portfolio_repository.get_stock_prices_in_range(db_path, sym, start_d, end_d):
            dates.add(str(r["trade_date"])[:10])
    return sorted(dates), start_d, end_d


def _portfolio_values_for_calendar(
    transactions_asc: Sequence[dict],
    calendar: Sequence[str],
    filled_by_symbol: dict[str, list[float | None]],
) -> list[float | None]:
    values: list[float | None] = []
    for idx, ds in enumerate(calendar):
        d = date.fromisoformat(ds)
        cash, holdings = _replay_at_date(transactions_asc, d)
        if not holdings:
            values.append(cash)
            continue
        pv = cash
        missing = False
        for sym, qty in holdings.items():
            series = filled_by_symbol.get(sym)
            if not series:
                missing = True
                break
            px = series[idx]
            if px is None:
                missing = True
                break
            pv += qty * px
        values.append(None if missing else pv)
    return values


def _trim_metric_window_to_first_transaction(
    txs: Sequence[dict],
    dates: Sequence[str],
    portfolio_values: Sequence[float],
) -> list[float]:
    if not txs:
        return list(portfolio_values)

    first_tx_date = _tx_date(str(txs[0]["created_at"]))
    return [
        float(pv)
        for ds, pv in zip(dates, portfolio_values, strict=True)
        if date.fromisoformat(ds) >= first_tx_date
    ]


def _simple_returns_from_prices(prices: Sequence[float]) -> list[float]:
    out: list[float] = []
    for i in range(1, len(prices)):
        a, b = float(prices[i - 1]), float(prices[i])
        if a <= 0:
            continue
        out.append((b - a) / a)
    return out


def _annualize_mean_vol_from_daily_simple(daily_simple: Sequence[float]) -> tuple[float, float]:
    if len(daily_simple) < 2:
        return 0.0, 0.0
    m = statistics.mean(daily_simple)
    s = statistics.stdev(daily_simple)
    ann_ret = m * analysis_service.TRADING_DAYS_PER_YEAR * 100.0
    ann_vol = s * math.sqrt(analysis_service.TRADING_DAYS_PER_YEAR) * 100.0
    return ann_vol, ann_ret


def _monte_carlo_frontier(
    return_matrix: list[list[float]],
    *,
    simulations: int,
    rng: random.Random,
) -> list[dict[str, float]]:
    """return_matrix: rows = time, cols = assets (simple daily returns)."""
    if not return_matrix or not return_matrix[0]:
        return []
    n = len(return_matrix[0])
    t = len(return_matrix)
    if t < 3:
        return []

    points: list[dict[str, float]] = []
    for _ in range(simulations):
        raw = [rng.random() for _ in range(n)]
        s = sum(raw)
        w = [x / s for x in raw]
        port_r: list[float] = []
        for i in range(t):
            port_r.append(sum(w[j] * return_matrix[i][j] for j in range(n)))
        vol, ret = _annualize_mean_vol_from_daily_simple(port_r)
        points.append({"vol": vol, "ret": ret})
    return points


def _build_return_matrix(
    calendar: Sequence[str],
    symbols: Sequence[str],
    filled_by_symbol: dict[str, list[float | None]],
) -> list[list[float]] | None:
    rows: list[list[float]] = []
    for i in range(1, len(calendar)):
        row: list[float] = []
        ok = True
        for sym in symbols:
            s0 = filled_by_symbol[sym][i - 1]
            s1 = filled_by_symbol[sym][i]
            if s0 is None or s1 is None or s0 <= 0:
                ok = False
                break
            row.append((s1 - s0) / s0)
        if ok:
            rows.append(row)
    return rows if len(rows) >= 3 else None


def build_dashboard_analytics(
    db_path: str,
    user_id: int,
    *,
    lookback_calendar_days: int = 160,
    line_trading_days: int = LINE_TRADING_DAYS_DEFAULT,
    frontier_simulations: int = 120,
    rng_seed: int = 42,
) -> dict[str, Any]:
    """
    Build JSON-serializable analytics for the dashboard portfolio tab.
    Line series include up to `line_trading_days` points (trading days in the master calendar).
    """
    rng = random.Random(rng_seed)
    end_d = _infer_end_date(db_path)
    start_d = end_d - timedelta(days=lookback_calendar_days)
    calendar, _, _ = _master_calendar(db_path, user_id, start_d, end_d)

    txs = portfolio_repository.get_user_transactions(
        db_path, user_id, order="ASC", search="", side="ALL"
    )

    holdings_rows = portfolio_repository.get_user_holdings(db_path, user_id)
    symbols_in_holdings = [str(h["symbol"]).upper() for h in holdings_rows]

    spy_map = _close_map_for_range(db_path, BENCHMARK_SYMBOL, start_d, end_d)
    spy_filled = _forward_filled_series(calendar, spy_map)

    filled_by_symbol: dict[str, list[float | None]] = {
        BENCHMARK_SYMBOL: spy_filled,
    }
    replay_symbols = sorted(set(symbols_in_holdings) | {str(t["symbol"]).upper() for t in txs})
    for sym in replay_symbols:
        filled_by_symbol[sym] = _forward_filled_series(
            calendar, _close_map_for_range(db_path, sym, start_d, end_d)
        )

    portfolio_raw = _portfolio_values_for_calendar(txs, calendar, filled_by_symbol)

    paired_dates: list[str] = []
    paired_portfolio: list[float] = []
    paired_spy: list[float] = []
    for i, ds in enumerate(calendar):
        pv = portfolio_raw[i]
        sv = spy_filled[i]
        if pv is None or sv is None:
            continue
        paired_dates.append(ds)
        paired_portfolio.append(float(pv))
        paired_spy.append(float(sv))

    if len(paired_dates) > line_trading_days:
        paired_dates = paired_dates[-line_trading_days:]
        paired_portfolio = paired_portfolio[-line_trading_days:]
        paired_spy = paired_spy[-line_trading_days:]

    metric_portfolio = _trim_metric_window_to_first_transaction(
        txs, paired_dates, paired_portfolio
    )

    portfolio_indexed: list[float] = []
    spy_indexed: list[float] = []
    if paired_portfolio and paired_spy:
        p0, s0 = paired_portfolio[0], paired_spy[0]
        if p0 > 0 and s0 > 0:
            portfolio_indexed = [100.0 * p / p0 for p in paired_portfolio]
            spy_indexed = [100.0 * s / s0 for s in paired_spy]

    metric_returns = _simple_returns_from_prices(metric_portfolio)
    has_sharpe_data = len(metric_returns) >= MIN_SHARPE_DAILY_RETURNS
    sharpe = 0.0
    if has_sharpe_data:
        sharpe = analysis_service.sharpe_ratio(metric_portfolio)

    user = portfolio_repository.get_user_by_id(db_path, user_id)
    cash = float(user["cash_balance"]) if user else 0.0
    pie_labels: list[str] = []
    pie_values: list[float] = []
    if cash > 0:
        pie_labels.append("Cash")
        pie_values.append(round(cash, 2))
    for h in holdings_rows:
        pie_labels.append(str(h["symbol"]))
        pie_values.append(round(float(h["market_value"]), 2))

    current_point = {"vol": 0.0, "ret": 0.0}
    if len(metric_returns) >= 2:
        vol, ret = _annualize_mean_vol_from_daily_simple(metric_returns)
        current_point = {"vol": vol, "ret": ret}

    frontier_points: list[dict[str, float]] = []
    frontier_symbols: list[str] = []
    if symbols_in_holdings:
        frontier_symbols = symbols_in_holdings[:FRONTIER_MAX_SYMBOLS]
        if len(frontier_symbols) == 1:
            frontier_symbols = [frontier_symbols[0], BENCHMARK_SYMBOL]
        frontier_symbols = list(dict.fromkeys(frontier_symbols))[:FRONTIER_MAX_SYMBOLS]

        matrix = _build_return_matrix(calendar, frontier_symbols, filled_by_symbol)
        if matrix:
            frontier_points = _monte_carlo_frontier(
                matrix, simulations=frontier_simulations, rng=rng
            )

    return {
        "sharpe_ratio": round(float(sharpe), 4),
        "has_sharpe_data": has_sharpe_data,
        "sharpe_status_note": (
            ""
            if has_sharpe_data
            else "Sharpe is hidden until the portfolio has at least 10 post-trade daily returns (about two weeks of market data). With fewer observations, the annualized ratio is too unstable and can swing to misleading extreme values."
        ),
        "line": {
            "dates": paired_dates,
            "portfolio_usd": [round(x, 2) for x in paired_portfolio],
            "portfolio_indexed": [round(x, 4) for x in portfolio_indexed],
            "spy_indexed": [round(x, 4) for x in spy_indexed],
        },
        "pie": {"labels": pie_labels, "values": pie_values},
        "frontier": {"frontier_points": frontier_points, "current_point": current_point},
        "line_trading_days_full": line_trading_days,
        "has_line_data": len(paired_dates) >= 2,
        "has_holdings": bool(holdings_rows),
    }
