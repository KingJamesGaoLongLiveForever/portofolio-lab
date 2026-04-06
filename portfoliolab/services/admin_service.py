"""Aggregates for the admin cross-account analysis screen."""

from __future__ import annotations

from portfoliolab.repositories import portfolio_repository


def build_system_analysis_snapshot(db_path: str) -> dict:
    txs = portfolio_repository.get_all_transactions_with_username(db_path)
    total_notional = sum(abs(float(t["total_amount"])) for t in txs)
    top = portfolio_repository.get_top_holdings_by_symbol_system_wide(db_path, limit=8)
    return {
        "transaction_count": len(txs),
        "total_notional_volume": total_notional,
        "top_holdings": top,
    }
