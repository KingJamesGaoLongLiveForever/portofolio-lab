"""
Assemble trade / quote payloads: SQLite OHLC cache + yfinance metadata + pure analytics.

Keeps Flask routes thin; inject ``ohlc_fetcher`` in tests to avoid the network.
"""

from __future__ import annotations

from datetime import date, timedelta

import yfinance as yf

from portfoliolab.exceptions import SecurityNotFoundError
from portfoliolab.services import analysis_service
from portfoliolab.services import market_data_service
from portfoliolab.services.price_cache_service import (
    StockDataNotFoundError,
    ensure_ohlc_range,
    fetch_daily_ohlc_yfinance,
)

# Calendar lookback per UI range tab (weekdays filled by cache + yfinance; extra days cover holidays).
_SPAN_CALENDAR_DAYS = {
    "1D": 14,
    "1W": 21,
    "1M": 50,
    "3M": 110,
    "1Y": 400,
}


def _span_to_date_range(span: str) -> tuple[date, date]:
    key = (span or "1M").strip().upper()
    if key not in market_data_service.SUPPORTED_RANGES:
        key = "1M"
    days = _SPAN_CALENDAR_DAYS.get(key, _SPAN_CALENDAR_DAYS["1M"])
    end = date.today()
    start = end - timedelta(days=days)
    return start, end


def load_yfinance_meta(symbol: str) -> dict:
    """Best-effort fundamentals; never raises."""
    sym = (symbol or "").strip().upper()
    out = {
        "name": sym,
        "beta": 1.0,
        "market_cap": None,
        "week_52_high": None,
        "week_52_low": None,
        "asset_type_label": "Stock",
    }
    try:
        ticker = yf.Ticker(sym)
        info = ticker.info or {}
        if info.get("longName"):
            out["name"] = str(info["longName"])
        elif info.get("shortName"):
            out["name"] = str(info["shortName"])
        b = info.get("beta")
        if b is not None and isinstance(b, (int, float)):
            out["beta"] = float(b)
        mc = info.get("marketCap")
        if mc is not None and isinstance(mc, (int, float)):
            out["market_cap"] = float(mc)
        wh = info.get("fiftyTwoWeekHigh")
        wl = info.get("fiftyTwoWeekLow")
        if wh is not None and isinstance(wh, (int, float)):
            out["week_52_high"] = float(wh)
        if wl is not None and isinstance(wl, (int, float)):
            out["week_52_low"] = float(wl)
        if info.get("quoteType") == "ETF":
            out["asset_type_label"] = "ETF"
    except Exception:
        pass
    return out


def ohlcv_arrays_for_plotly(bars: list[dict]) -> dict:
    return {
        "dates": [b["trade_date"] for b in bars],
        "open": [float(b["open"]) for b in bars],
        "high": [float(b["high"]) for b in bars],
        "low": [float(b["low"]) for b in bars],
        "close": [float(b["close"]) for b in bars],
        "volume": [float(b["volume"]) for b in bars],
    }


def minimal_snapshot_for_error(symbol: str, span: str) -> dict:
    """Stable shape for trade.html when ``SecurityNotFoundError`` is handled."""
    sym = (symbol or "—").strip().upper() or "—"
    span_key = (span or "1M").strip().upper()
    if span_key not in market_data_service.SUPPORTED_RANGES:
        span_key = "1M"
    empty_ohlcv = {"dates": [], "open": [], "high": [], "low": [], "close": [], "volume": []}
    dash = {
        "annual_volatility_pct": 0.0,
        "sharpe_ratio": 0.0,
        "sharpe_note": "",
        "volatility_note": "",
        "beta": 0.0,
        "capm_expected_return_pct": 0.0,
        "capm_formula": "",
        "capm_rf_pct": round(analysis_service.DEFAULT_RISK_FREE_ANNUAL * 100, 2),
        "capm_rm_pct": round(analysis_service.DEFAULT_MARKET_RETURN_ANNUAL * 100, 2),
        "market_cap_display": "—",
    }
    return {
        "symbol": sym,
        "name": sym,
        "asset_type": "Stock",
        "price": 0.0,
        "previous_close": 0.0,
        "change": 0.0,
        "change_pct": 0.0,
        "high_30d": 0.0,
        "low_30d": 0.0,
        "week_52_high": 0.0,
        "week_52_low": 0.0,
        "history": [],
        "ohlcv": empty_ohlcv,
        "analysis": dash,
        "selected_range": span_key,
        "available_ranges": list(market_data_service.SUPPORTED_RANGES.keys()),
    }


def build_security_snapshot(
    db_path: str,
    symbol: str,
    span: str,
    *,
    ohlc_fetcher=None,
) -> dict:
    """
    Raises SecurityNotFoundError when no usable OHLC exists for the symbol/range.
    """
    sym = (symbol or "").strip().upper()
    if not sym:
        raise SecurityNotFoundError("", "Stock not found")

    fetcher = ohlc_fetcher or fetch_daily_ohlc_yfinance
    span_key = (span or "1M").strip().upper()
    if span_key not in market_data_service.SUPPORTED_RANGES:
        span_key = "1M"

    start, end = _span_to_date_range(span_key)
    try:
        bars = ensure_ohlc_range(db_path, sym, start, end, fetcher=fetcher)
    except StockDataNotFoundError as exc:
        raise SecurityNotFoundError(sym, str(exc)) from exc

    if not bars:
        raise SecurityNotFoundError(sym)

    closes = [float(b["close"]) for b in bars]
    meta = load_yfinance_meta(sym)

    price = closes[-1]
    previous_close = closes[-2] if len(closes) >= 2 else price
    change_pct = ((price - previous_close) / previous_close * 100) if previous_close else 0.0

    highs = [float(b["high"]) for b in bars]
    lows = [float(b["low"]) for b in bars]

    vol_pct = analysis_service.annualized_volatility_pct(closes)
    sharpe = analysis_service.sharpe_ratio(closes, rf_annual=analysis_service.DEFAULT_RISK_FREE_ANNUAL)
    beta = float(meta["beta"])
    rf = analysis_service.DEFAULT_RISK_FREE_ANNUAL
    rm = analysis_service.DEFAULT_MARKET_RETURN_ANNUAL
    capm_pct = analysis_service.capm_expected_return_annual_pct(beta, rf_annual=rf, rm_annual=rm)

    w52h = meta.get("week_52_high") or max(highs)
    w52l = meta.get("week_52_low") or min(lows)

    history = [{"date": b["trade_date"], "close": float(b["close"])} for b in bars]

    capm_formula = f"Rf + β × (Rm − Rf) = {rf * 100:.1f}% + {beta:.2f} × ({rm * 100:.1f}% − {rf * 100:.1f}%)"

    analysis_block = {
        "annual_volatility_pct": round(vol_pct, 2),
        "sharpe_ratio": round(sharpe, 3),
        "sharpe_note": analysis_service.sharpe_progress_note(sharpe),
        "volatility_note": analysis_service.volatility_progress_note(vol_pct),
        "beta": round(beta, 3),
        "capm_expected_return_pct": round(capm_pct, 2),
        "capm_formula": capm_formula,
        "capm_rf_pct": round(rf * 100, 2),
        "capm_rm_pct": round(rm * 100, 2),
        "market_cap_display": analysis_service.format_market_cap(meta.get("market_cap")),
    }

    return {
        "symbol": sym,
        "name": meta["name"],
        "asset_type": meta["asset_type_label"],
        "price": round(price, 2),
        "previous_close": round(previous_close, 2),
        "change": round(price - previous_close, 2),
        "change_pct": round(change_pct, 2),
        "high_30d": round(max(highs), 2),
        "low_30d": round(min(lows), 2),
        "week_52_high": round(float(w52h), 2),
        "week_52_low": round(float(w52l), 2),
        "history": history,
        "ohlcv": ohlcv_arrays_for_plotly(bars),
        "analysis": analysis_block,
        "selected_range": span_key,
        "available_ranges": list(market_data_service.SUPPORTED_RANGES.keys()),
    }
