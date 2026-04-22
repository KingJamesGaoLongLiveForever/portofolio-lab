"""Aggregates for the admin cross-account analysis screen."""

from __future__ import annotations

from portfoliolab.repositories import portfolio_repository
from portfoliolab.services import portfolio_analytics_service


def build_system_analysis_snapshot(db_path: str) -> dict:
    txs = portfolio_repository.get_all_transactions_with_username(db_path)
    total_notional = sum(abs(float(t["total_amount"])) for t in txs)
    top = portfolio_repository.get_top_holdings_by_symbol_system_wide(db_path, limit=8)

    sharpes: list[float] = []
    weights: list[float] = []
    for row in portfolio_repository.list_users_for_admin(db_path):
        uid = int(row["id"])
        analytics = portfolio_analytics_service.build_dashboard_analytics(db_path, uid)
        if not analytics.get("has_sharpe_data"):
            continue
        series = analytics.get("line", {}).get("portfolio_usd") or []
        w = max(float(series[-1]), 1.0)
        sharpes.append(float(analytics["sharpe_ratio"]))
        weights.append(w)

    if sharpes and weights and sum(weights) > 0:
        system_wide_sharpe = sum(s * w for s, w in zip(sharpes, weights, strict=True)) / sum(
            weights
        )
        system_wide_sharpe = round(float(system_wide_sharpe), 4)
    else:
        system_wide_sharpe = None

    return {
        "transaction_count": len(txs),
        "total_notional_volume": total_notional,
        "top_holdings": top,
        "system_wide_sharpe": system_wide_sharpe,
        "has_system_wide_sharpe": system_wide_sharpe is not None,
        "system_wide_sharpe_note": (
            ""
            if system_wide_sharpe is not None
            else "System-wide Sharpe is hidden until at least one account has 10 post-trade daily returns. With less history, the annualized metric is too unstable to compare across accounts."
        ),
    }
