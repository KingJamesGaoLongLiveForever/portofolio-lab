"""
Pure portfolio/stock analytics (no I/O). Assumes daily close prices unless noted.

Constants match teaching defaults; document when exposing in UI.
"""

from __future__ import annotations

import math
import statistics
from typing import Sequence

# Annual figures for CAPM and Sharpe excess return (plain decimals, e.g. 0.045 = 4.5%).
DEFAULT_RISK_FREE_ANNUAL = 0.045
DEFAULT_MARKET_RETURN_ANNUAL = 0.10
TRADING_DAYS_PER_YEAR = 252


def log_returns(closes: Sequence[float]) -> list[float]:
    out: list[float] = []
    for i in range(1, len(closes)):
        prev = float(closes[i - 1])
        cur = float(closes[i])
        if prev > 0 and cur > 0:
            out.append(math.log(cur / prev))
    return out


def annualized_volatility_pct(closes: Sequence[float]) -> float:
    """Sample std of log returns, annualized, expressed as percentage (e.g. 18.5 means 18.5%)."""
    lr = log_returns(closes)
    if len(lr) < 2:
        return 0.0
    s = statistics.stdev(lr)
    return s * math.sqrt(TRADING_DAYS_PER_YEAR) * 100.0


def sharpe_ratio(closes: Sequence[float], *, rf_annual: float = DEFAULT_RISK_FREE_ANNUAL) -> float:
    """Daily Sharpe annualized: mean(excess log return) / stdev * sqrt(252)."""
    lr = log_returns(closes)
    if len(lr) < 2:
        return 0.0
    rf_daily = rf_annual / TRADING_DAYS_PER_YEAR
    excess = [r - rf_daily for r in lr]
    m = statistics.mean(excess)
    s = statistics.stdev(excess)
    if s < 1e-12:
        return 0.0
    return (m / s) * math.sqrt(TRADING_DAYS_PER_YEAR)


def capm_expected_return_annual_pct(
    beta: float,
    *,
    rf_annual: float = DEFAULT_RISK_FREE_ANNUAL,
    rm_annual: float = DEFAULT_MARKET_RETURN_ANNUAL,
) -> float:
    """CAPM expected annual return as percentage (e.g. 11.32 for 11.32%)."""
    b = float(beta)
    return (rf_annual + b * (rm_annual - rf_annual)) * 100.0


def format_market_cap(value: float | None) -> str:
    if value is None or value <= 0:
        return "—"
    v = float(value)
    if v >= 1e12:
        return f"${v / 1e12:.2f}T"
    if v >= 1e9:
        return f"${v / 1e9:.2f}B"
    if v >= 1e6:
        return f"${v / 1e6:.2f}M"
    return f"${v:,.0f}"


def sharpe_progress_note(sharpe: float) -> str:
    s = float(sharpe)
    return (
        "For every unit of risk, this stock has returned about "
        f"{abs(s):.2f} units of excess return versus cash. "
        "Above 1.0 is often considered strong on a risk-adjusted basis."
    )


def volatility_progress_note(vol_pct: float) -> str:
    v = abs(float(vol_pct))
    return (
        "Annualized from daily price swings. As a rough guide, prices might move "
        f"on the order of ±{v:.1f}% in a typical year, though realized paths vary."
    )
