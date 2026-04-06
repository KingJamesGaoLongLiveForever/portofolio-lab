"""
Screen 9: user holdings report, CSV export, admin aggregate + daily volume (optional block).
"""

from __future__ import annotations

import csv
from datetime import date
from io import StringIO
from typing import Any

from portfoliolab.repositories import portfolio_repository
from portfoliolab.services import trade_context_service


def resolve_company_name(symbol: str) -> str:
    meta = trade_context_service.load_yfinance_meta(symbol)
    name = meta.get("name")
    return str(name).strip() if name else str(symbol).upper()


def _user_report_rows(db_path: str, user_id: int) -> tuple[list[dict[str, Any]], float]:
    holdings = portfolio_repository.get_user_holdings(db_path, user_id)
    rows: list[dict[str, Any]] = []
    for h in holdings:
        rows.append(
            {
                "symbol": h["symbol"],
                "company": resolve_company_name(h["symbol"]),
                "shares": float(h["quantity"]),
                "current_price": float(h["current_price"]),
                "total_value": float(h["market_value"]),
            }
        )
    total = sum(r["total_value"] for r in rows)
    return rows, total


def _admin_holdings_rows(db_path: str) -> tuple[list[dict[str, Any]], float]:
    raw = portfolio_repository.get_all_holdings_with_username(db_path)
    rows: list[dict[str, Any]] = []
    total = 0.0
    for r in raw:
        sym = r["symbol"]
        mv = float(r["market_value"])
        total += mv
        rows.append(
            {
                "username": r["username"],
                "symbol": sym,
                "company": resolve_company_name(sym),
                "shares": float(r["quantity"]),
                "current_price": float(r["current_price"]),
                "total_value": mv,
            }
        )
    return rows, total


def build_reports_view_model(
    db_path: str,
    user_id: int,
    role: str,
    *,
    report_date: date | None = None,
) -> dict[str, Any]:
    rd = report_date or date.today()
    user_rows, user_total = _user_report_rows(db_path, user_id)
    model: dict[str, Any] = {
        "user_rows": user_rows,
        "user_total": user_total,
        "report_date": rd,
        "is_admin": role == "admin",
        "admin_holdings": None,
        "admin_holdings_total": None,
        "admin_today_rows": None,
    }
    if role == "admin":
        ah, atot = _admin_holdings_rows(db_path)
        model["admin_holdings"] = ah
        model["admin_holdings_total"] = atot
        vol = portfolio_repository.get_trade_volume_by_calendar_date(db_path, rd)
        model["admin_today_rows"] = [
            {
                "symbol": v["symbol"],
                "buy_qty": float(v["buy_qty"] or 0),
                "sell_qty": float(v["sell_qty"] or 0),
            }
            for v in vol
            if float(v["buy_qty"] or 0) > 0 or float(v["sell_qty"] or 0) > 0
        ]
    return model


def build_user_csv(db_path: str, user_id: int) -> str:
    rows, total = _user_report_rows(db_path, user_id)
    buf = StringIO()
    w = csv.writer(buf)
    w.writerow(["Ticker", "Company", "Shares", "Current price", "Total value"])
    for r in rows:
        w.writerow(
            [
                r["symbol"],
                r["company"],
                f"{r['shares']:.4f}".rstrip("0").rstrip("."),
                f"{r['current_price']:.2f}",
                f"{r['total_value']:.2f}",
            ]
        )
    w.writerow(["Total", "", "", "", f"{total:.2f}"])
    return buf.getvalue()
