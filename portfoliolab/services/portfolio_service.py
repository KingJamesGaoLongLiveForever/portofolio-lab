from portfoliolab.repositories import portfolio_repository
from portfoliolab.services import market_data_service


SUPPORTED_ASSET_TYPES = {"STOCK": "Stock", "ETF": "ETF", "CRYPTO": "Crypto"}


def get_dashboard_snapshot(db_path, user_id):
    user = portfolio_repository.get_user_by_id(db_path, user_id)
    holdings = portfolio_repository.get_user_holdings(db_path, user_id)
    recent_transactions = portfolio_repository.get_user_transactions(db_path, user_id, limit=5)

    market_value = sum(item["market_value"] for item in holdings)
    cost_basis = sum(item["cost_basis"] for item in holdings)
    total_pnl = market_value - cost_basis
    total_account_value = (user["cash_balance"] if user else 0) + market_value

    allocation_points = [
        {"label": item["symbol"], "value": round(item["market_value"], 2)}
        for item in holdings[:6]
    ]

    return {
        "cash_balance": user["cash_balance"] if user else 0,
        "market_value": market_value,
        "total_pnl": total_pnl,
        "total_account_value": total_account_value,
        "positions_count": len(holdings),
        "top_holdings": holdings[:5],
        "recent_transactions": recent_transactions,
        "allocation_points": allocation_points,
    }


def get_holdings_summary(db_path, user_id):
    holdings = portfolio_repository.get_user_holdings(db_path, user_id)
    market_value = sum(item["market_value"] for item in holdings)
    cost_basis = sum(item["cost_basis"] for item in holdings)
    enriched_holdings = []

    for item in holdings:
        change_pct = 0
        if item["avg_cost"]:
            change_pct = ((item["current_price"] - item["avg_cost"]) / item["avg_cost"]) * 100
        enriched_holdings.append(
            {
                **item,
                "change_pct": round(change_pct, 2),
            }
        )

    return {
        "holdings": enriched_holdings,
        "positions_count": len(enriched_holdings),
        "market_value": market_value,
        "cost_basis": cost_basis,
        "total_pnl": market_value - cost_basis,
    }


def get_transactions(db_path, user_id, search="", side="ALL"):
    return portfolio_repository.get_user_transactions(
        db_path=db_path,
        user_id=user_id,
        search=search,
        side=side,
    )


def resolve_paper_execution_price(db_path, symbol, *, quote_api_key: str = "") -> float:
    """
    Server-side execution reference for simulated orders: latest cached daily close, else
    live quote path (Yahoo → Alpha Vantage → deterministic fallback in ``market_data_service``).
    """
    normalized_symbol = (symbol or "").strip().upper()
    if not normalized_symbol:
        raise ValueError("Symbol is required")
    cached = portfolio_repository.get_latest_stock_close(db_path, normalized_symbol)
    if cached is not None:
        return float(cached)
    snap = market_data_service.get_security_snapshot(normalized_symbol, quote_api_key, span="1M")
    px = float(snap.get("price") or 0)
    if px <= 0:
        raise ValueError("Unable to resolve execution price for this symbol")
    return px


def create_trade(db_path, user_id, symbol, asset_type, side, quantity, *, quote_api_key: str = ""):
    normalized_symbol = (symbol or "").strip().upper()
    normalized_side = (side or "").strip().upper()
    normalized_asset_type = SUPPORTED_ASSET_TYPES.get((asset_type or "").strip().upper(), "Stock")

    if normalized_side not in {"BUY", "SELL"}:
        raise ValueError("Trade side must be BUY or SELL")
    if not normalized_symbol:
        raise ValueError("Symbol is required")
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    user = portfolio_repository.get_user_by_id(db_path, user_id)
    if not user:
        raise ValueError("User account could not be found")

    price = resolve_paper_execution_price(db_path, normalized_symbol, quote_api_key=quote_api_key)
    total_amount = quantity * price
    if normalized_side == "BUY":
        if user["cash_balance"] < total_amount:
            raise ValueError("Insufficient cash balance for this order")
    else:
        holding = portfolio_repository.get_holding_by_symbol(db_path, user_id, normalized_symbol)
        if not holding or holding["quantity"] < quantity:
            raise ValueError("You do not have enough shares to sell")

    portfolio_repository.create_trade(
        db_path=db_path,
        user_id=user_id,
        symbol=normalized_symbol,
        asset_type=normalized_asset_type,
        side=normalized_side,
        quantity=quantity,
        price=price,
        current_price=price,
    )
