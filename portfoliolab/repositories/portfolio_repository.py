from datetime import date

from portfoliolab.repositories.db import connect, ensure_parent_directory, rows_to_dicts


STARTING_CASH_BALANCE = 1_000_000.00
def _record_transaction(conn, user_id, symbol, asset_type, side, quantity, price, current_price, created_at=None):
    total_amount = quantity * price
    signed_quantity = quantity if side == "BUY" else -quantity
    cash_delta = -total_amount if side == "BUY" else total_amount

    conn.execute(
        """
        INSERT INTO transactions (
            user_id,
            symbol,
            asset_type,
            side,
            quantity,
            price,
            total_amount,
            current_price,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, COALESCE(?, CURRENT_TIMESTAMP))
        """,
        (
            user_id,
            symbol,
            asset_type,
            side,
            quantity,
            price,
            total_amount,
            current_price,
            created_at,
        ),
    )

    holding = conn.execute(
        "SELECT id, quantity, avg_cost FROM holdings WHERE user_id = ? AND symbol = ?",
        (user_id, symbol),
    ).fetchone()

    if side == "BUY":
        if holding:
            new_quantity = holding["quantity"] + quantity
            new_cost_basis = (holding["quantity"] * holding["avg_cost"]) + total_amount
            new_avg_cost = new_cost_basis / new_quantity
            conn.execute(
                """
                UPDATE holdings
                SET quantity = ?, avg_cost = ?, current_price = ?, asset_type = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (new_quantity, new_avg_cost, current_price, asset_type, holding["id"]),
            )
        else:
            conn.execute(
                """
                INSERT INTO holdings (
                    user_id,
                    symbol,
                    asset_type,
                    quantity,
                    avg_cost,
                    current_price
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (user_id, symbol, asset_type, quantity, price, current_price),
            )
    elif holding:
        new_quantity = max(holding["quantity"] + signed_quantity, 0)
        if new_quantity == 0:
            conn.execute("DELETE FROM holdings WHERE id = ?", (holding["id"],))
        else:
            conn.execute(
                """
                UPDATE holdings
                SET quantity = ?, current_price = ?, asset_type = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (new_quantity, current_price, asset_type, holding["id"]),
            )

    conn.execute(
        "UPDATE users SET cash_balance = cash_balance + ? WHERE id = ?",
        (cash_delta, user_id),
    )


def init_db(db_path):
    ensure_parent_directory(db_path)
    conn = connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            username       TEXT    UNIQUE NOT NULL,
            email          TEXT    UNIQUE NOT NULL,
            password_hash  TEXT    NOT NULL,
            role           TEXT    DEFAULT 'user',
            is_active      INTEGER DEFAULT 1,
            cash_balance   REAL    DEFAULT 1000000.00,
            created_at     TEXT    DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS holdings (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id        INTEGER NOT NULL,
            symbol         TEXT    NOT NULL,
            asset_type     TEXT    DEFAULT 'Stock',
            quantity       REAL    NOT NULL,
            avg_cost       REAL    NOT NULL,
            current_price  REAL    NOT NULL,
            created_at     TEXT    DEFAULT CURRENT_TIMESTAMP,
            updated_at     TEXT    DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, symbol),
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id        INTEGER NOT NULL,
            symbol         TEXT    NOT NULL,
            asset_type     TEXT    DEFAULT 'Stock',
            side           TEXT    NOT NULL,
            quantity       REAL    NOT NULL,
            price          REAL    NOT NULL,
            total_amount   REAL    NOT NULL,
            current_price  REAL    NOT NULL,
            created_at     TEXT    DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS stock_prices (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol         TEXT    NOT NULL,
            trade_date     TEXT    NOT NULL,
            open           REAL    NOT NULL,
            high           REAL    NOT NULL,
            low            REAL    NOT NULL,
            close          REAL    NOT NULL,
            volume         REAL    NOT NULL DEFAULT 0,
            updated_at     TEXT    DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(symbol, trade_date)
        )
        """
    )
    conn.execute("CREATE INDEX IF NOT EXISTS idx_holdings_user_id ON holdings(user_id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_transactions_user_id ON transactions(user_id)")
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_stock_prices_symbol_date ON stock_prices(symbol, trade_date)"
    )
    conn.commit()
    conn.close()


def get_user_by_id(db_path, user_id):
    conn = connect(db_path)
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_username(db_path, username):
    conn = connect(db_path)
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_email(db_path, email):
    conn = connect(db_path)
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return dict(row) if row else None


def insert_user_with_starter_data(db_path, username, email, password_hash):
    conn = connect(db_path)
    cursor = conn.execute(
        """
        INSERT INTO users (username, email, password_hash, cash_balance)
        VALUES (?, ?, ?, ?)
        """,
        (username, email, password_hash, STARTING_CASH_BALANCE),
    )
    conn.commit()
    conn.close()
    return cursor.lastrowid


def get_user_holdings(db_path, user_id):
    conn = connect(db_path)
    rows = conn.execute(
        """
        SELECT
            symbol,
            asset_type,
            quantity,
            avg_cost,
            current_price,
            quantity * avg_cost AS cost_basis,
            quantity * current_price AS market_value,
            (quantity * current_price) - (quantity * avg_cost) AS unrealized_pnl
        FROM holdings
        WHERE user_id = ?
        ORDER BY market_value DESC, symbol ASC
        """,
        (user_id,),
    ).fetchall()
    conn.close()
    return rows_to_dicts(rows)


def get_user_transactions(db_path, user_id, limit=None, search="", side="ALL", order="DESC"):
    conn = connect(db_path)
    clauses = ["user_id = ?"]
    params = [user_id]

    if search:
        clauses.append("(LOWER(symbol) LIKE ? OR LOWER(asset_type) LIKE ?)")
        wildcard = f"%{search.lower()}%"
        params.extend([wildcard, wildcard])

    if side and side != "ALL":
        clauses.append("side = ?")
        params.append(side)

    order_sql = "ASC" if str(order).upper() == "ASC" else "DESC"
    query = f"""
        SELECT
            id,
            symbol,
            asset_type,
            side,
            quantity,
            price,
            total_amount,
            current_price,
            created_at
        FROM transactions
        WHERE {" AND ".join(clauses)}
        ORDER BY datetime(created_at) {order_sql}, id {order_sql}
    """
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)

    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows_to_dicts(rows)


def get_holding_by_symbol(db_path, user_id, symbol):
    conn = connect(db_path)
    row = conn.execute(
        "SELECT * FROM holdings WHERE user_id = ? AND symbol = ?",
        (user_id, symbol.upper()),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_latest_stock_close(db_path, symbol):
    """Most recent daily close in ``stock_prices`` for symbol, or None if unknown."""
    conn = connect(db_path)
    row = conn.execute(
        """
        SELECT close
        FROM stock_prices
        WHERE symbol = ?
        ORDER BY trade_date DESC
        LIMIT 1
        """,
        (symbol.upper(),),
    ).fetchone()
    conn.close()
    if row is None or row[0] is None:
        return None
    c = float(row[0])
    return c if c > 0 else None


def get_stock_prices_in_range(db_path, symbol, start_date, end_date):
    """Return cached OHLCV rows for symbol between start_date and end_date (inclusive), ISO dates."""
    start_key = start_date.isoformat() if isinstance(start_date, date) else str(start_date)[:10]
    end_key = end_date.isoformat() if isinstance(end_date, date) else str(end_date)[:10]
    conn = connect(db_path)
    rows = conn.execute(
        """
        SELECT trade_date, open, high, low, close, volume
        FROM stock_prices
        WHERE symbol = ? AND trade_date >= ? AND trade_date <= ?
        ORDER BY trade_date ASC
        """,
        (symbol.upper(), start_key, end_key),
    ).fetchall()
    conn.close()
    return rows_to_dicts(rows)


def upsert_stock_bars(db_path, symbol, bars):
    """Insert or replace daily bars. Each bar: trade_date (ISO str), open, high, low, close, volume."""
    sym = symbol.upper()
    conn = connect(db_path)
    for bar in bars:
        conn.execute(
            """
            INSERT INTO stock_prices (symbol, trade_date, open, high, low, close, volume)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(symbol, trade_date) DO UPDATE SET
                open = excluded.open,
                high = excluded.high,
                low = excluded.low,
                close = excluded.close,
                volume = excluded.volume,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                sym,
                bar["trade_date"],
                float(bar["open"]),
                float(bar["high"]),
                float(bar["low"]),
                float(bar["close"]),
                float(bar.get("volume", 0)),
            ),
        )
    conn.commit()
    conn.close()


def create_trade(db_path, user_id, symbol, asset_type, side, quantity, price, current_price=None):
    conn = connect(db_path)
    normalized_symbol = symbol.upper()
    marked_price = float(current_price if current_price is not None else price)
    _record_transaction(
        conn=conn,
        user_id=user_id,
        symbol=normalized_symbol,
        asset_type=asset_type,
        side=side,
        quantity=quantity,
        price=price,
        current_price=marked_price,
    )
    conn.commit()
    conn.close()


def set_user_role(db_path, user_id, role):
    conn = connect(db_path)
    conn.execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
    conn.commit()
    conn.close()


def get_all_holdings_with_username(db_path):
    """All open holdings joined to usernames (admin reports)."""
    conn = connect(db_path)
    rows = conn.execute(
        """
        SELECT
            u.username,
            h.symbol,
            h.quantity,
            h.current_price,
            (h.quantity * h.current_price) AS market_value
        FROM holdings h
        JOIN users u ON u.id = h.user_id
        ORDER BY u.username ASC, h.symbol ASC
        """
    ).fetchall()
    conn.close()
    return rows_to_dicts(rows)


def list_users_for_admin(db_path):
    conn = connect(db_path)
    rows = conn.execute(
        """
        SELECT id, username, email, created_at, is_active, role
        FROM users
        ORDER BY username ASC
        """
    ).fetchall()
    conn.close()
    return rows_to_dicts(rows)


def set_user_is_active(db_path, user_id, active: bool):
    conn = connect(db_path)
    conn.execute(
        "UPDATE users SET is_active = ? WHERE id = ?",
        (1 if active else 0, user_id),
    )
    conn.commit()
    conn.close()


def update_user_password_hash(db_path, user_id, password_hash: str):
    conn = connect(db_path)
    conn.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (password_hash, user_id),
    )
    conn.commit()
    conn.close()


def get_all_transactions_with_username(db_path):
    conn = connect(db_path)
    rows = conn.execute(
        """
        SELECT
            t.id,
            t.user_id,
            u.username,
            t.symbol,
            t.asset_type,
            t.side,
            t.quantity,
            t.price,
            t.total_amount,
            t.current_price,
            t.created_at
        FROM transactions t
        JOIN users u ON u.id = t.user_id
        ORDER BY datetime(t.created_at) DESC, t.id DESC
        """
    ).fetchall()
    conn.close()
    return rows_to_dicts(rows)


def get_top_holdings_by_symbol_system_wide(db_path, limit: int = 10):
    conn = connect(db_path)
    rows = conn.execute(
        """
        SELECT symbol, SUM(quantity) AS total_quantity
        FROM holdings
        GROUP BY symbol
        ORDER BY total_quantity DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()
    return rows_to_dicts(rows)


def get_trade_volume_by_calendar_date(db_path, report_date: date):
    """Per symbol: total buy and sell share counts on calendar day ``report_date`` (SQLite date match)."""
    ds = report_date.isoformat()
    conn = connect(db_path)
    rows = conn.execute(
        """
        SELECT
            symbol,
            SUM(CASE WHEN side = 'BUY' THEN quantity ELSE 0 END) AS buy_qty,
            SUM(CASE WHEN side = 'SELL' THEN quantity ELSE 0 END) AS sell_qty
        FROM transactions
        WHERE date(created_at) = date(?)
        GROUP BY symbol
        ORDER BY symbol ASC
        """,
        (ds,),
    ).fetchall()
    conn.close()
    return rows_to_dicts(rows)

