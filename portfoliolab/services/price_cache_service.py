"""SQLite-backed daily OHLCV cache with optional external fetcher injection (for tests and live yfinance/AV)."""

from __future__ import annotations

from datetime import date, timedelta

from portfoliolab.repositories import portfolio_repository


class StockDataNotFoundError(Exception):
    """Raised when no OHLC data is available for the symbol and range after calling the fetcher."""


def _weekdays_inclusive(start: date, end: date) -> list[date]:
    out = []
    current = start
    while current <= end:
        if current.weekday() < 5:
            out.append(current)
        current += timedelta(days=1)
    return out


def _normalize_bar(bar: dict) -> dict:
    raw_date = bar["trade_date"]
    if isinstance(raw_date, date):
        trade_date = raw_date.isoformat()
    else:
        trade_date = str(raw_date)[:10]
    return {
        "trade_date": trade_date,
        "open": float(bar["open"]),
        "high": float(bar["high"]),
        "low": float(bar["low"]),
        "close": float(bar["close"]),
        "volume": float(bar.get("volume", 0)),
    }


def ensure_ohlc_range(
    db_path: str,
    symbol: str,
    start_date: date,
    end_date: date,
    *,
    fetcher,
) -> list[dict]:
    """
    Return daily OHLCV rows for each weekday in [start_date, end_date], using the cache first.

    fetcher: callable (symbol: str, start_date: date, end_date: date) -> list[dict]
    Each dict may use trade_date as date or ISO str; must include open, high, low, close, volume optional.

    Raises StockDataNotFoundError only when there is no OHLC row for any weekday in the range
    (after optionally merging a non-empty fetcher response). Gaps for market holidays are
    allowed: returned list includes only weekdays that exist in the cache.

    If the cache is empty and the fetcher returns [], raises. If some weekdays are already
    cached and the fetcher returns [], returns the cached subset (resilient to network failure).
    """
    if start_date > end_date:
        raise ValueError("start_date must be on or before end_date")
    sym = (symbol or "").strip().upper()
    if not sym:
        raise ValueError("symbol is required")

    weekdays = _weekdays_inclusive(start_date, end_date)
    if not weekdays:
        return portfolio_repository.get_stock_prices_in_range(
            db_path, sym, start_date, end_date
        )

    def load_by_date():
        rows = portfolio_repository.get_stock_prices_in_range(
            db_path, sym, start_date, end_date
        )
        return {r["trade_date"]: r for r in rows}

    by_date = load_by_date()
    missing = [d for d in weekdays if d.isoformat() not in by_date]

    if missing:
        new_bars = fetcher(sym, start_date, end_date)
        if new_bars:
            normalized = [_normalize_bar(b) for b in new_bars]
            portfolio_repository.upsert_stock_bars(db_path, sym, normalized)
            by_date = load_by_date()

    available = [d for d in weekdays if d.isoformat() in by_date]
    if not available:
        raise StockDataNotFoundError(f"Stock not found or no price data for symbol {sym}")

    return [by_date[d.isoformat()] for d in available]


def fetch_daily_ohlc_yfinance(symbol: str, start_date: date, end_date: date) -> list[dict]:
    """
    Default fetcher implementation using yfinance daily history (no cache reads).
    Suitable as `fetcher=` for ensure_ohlc_range in production; keep unit tests on injectable fakes.

    Returns [] on any failure so ``ensure_ohlc_range`` can fall back to cache or raise
    ``StockDataNotFoundError`` instead of producing a 500.
    """
    import yfinance as yf

    sym = (symbol or "").strip().upper()
    if not sym:
        return []

    try:
        ticker = yf.Ticker(sym)
        frame = ticker.history(
            start=start_date, end=end_date + timedelta(days=1), interval="1d", auto_adjust=False
        )
        if frame is None or frame.empty:
            return []

        bars = []
        for index, row in frame.iterrows():
            day = index.date() if hasattr(index, "date") else index
            if isinstance(day, date):
                d_iso = day.isoformat()
            else:
                d_iso = str(day)[:10]
            bars.append(
                {
                    "trade_date": d_iso,
                    "open": float(row["Open"]),
                    "high": float(row["High"]),
                    "low": float(row["Low"]),
                    "close": float(row["Close"]),
                    "volume": float(row.get("Volume", 0) or 0),
                }
            )
        return bars
    except Exception:
        return []
