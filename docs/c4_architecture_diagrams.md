# C4 Architecture Diagrams

This document provides the C4 architecture diagrams for `PortfolioLab`. The diagrams are designed to match the current project direction: a Flask-based stock trading simulator that supports authentication, simulated investing, portfolio analytics, educational content, and external market data integration.

The four C4 diagrams are included below:

1. `System Context Diagram`
2. `Container Diagram`
3. `Component Diagram` for the web application
4. `Code Diagram` for the Portfolio Repository component

---

## 1. System Context Diagram

This diagram shows `PortfolioLab` as a whole and the people and external systems that interact with it.

```mermaid
flowchart TB
    student["Student / Beginner Investor<br/>[Person]<br/>Practices investing, views portfolio performance, and learns core concepts"]
    admin["Admin / Instructor<br/>[Person]<br/>Monitors users and oversees platform activity"]

    portfoliolab["PortfolioLab<br/>[Software System]<br/>Web-based paper-trading simulator with portfolio analytics"]

    yahoo["Yahoo Finance<br/>[External Software System]<br/>Provides historical and real-time stock price data via yfinance"]
    alphavantage["Alpha Vantage<br/>[External Software System]<br/>Optional secondary source for market news and price data"]

    student -->|"Places simulated trades, views dashboard and reports"| portfoliolab
    admin -->|"Manages users and reviews system-wide metrics"| portfoliolab
    portfoliolab -->|"Fetches OHLC prices and metadata"| yahoo
    portfoliolab -->|"Fetches news and fallback prices"| alphavantage
```

### Context Summary

- `Student / Beginner Investor` is the primary user of the system.
- `Admin / Instructor` represents team, instructor, or platform oversight activity.
- `PortfolioLab` is the software system in scope.
- `Yahoo Finance` is the primary external market data dependency (via `yfinance`).
- `Alpha Vantage` is an optional secondary external dependency for news and fallback price data.

---

## 2. Container Diagram

This diagram zooms into the PortfolioLab system boundary, showing each separately runnable application or data store and the external people and systems that connect to them.

```mermaid
flowchart TB
    student["Student / Beginner Investor<br/>[Person]<br/>Practices investing and views portfolio performance"]
    admin["Admin / Instructor<br/>[Person]<br/>Monitors users and reviews system-wide metrics"]

    subgraph boundary ["PortfolioLab"]
        webapp["Flask Web Application<br/>[Container: Server-side Web Application]<br/>Python, Flask, Jinja2, Gunicorn<br/>Serves HTML pages and JSON API responses; handles routing, auth, business logic"]
        db[("SQLite Database<br/>[Container: Database]<br/>Parameterized SQL via sqlite3<br/>Stores users, credentials, balances, holdings, transactions, and cached prices")]
    end

    yahoo["Yahoo Finance<br/>[External Software System]<br/>Stock prices, historical OHLC, and metadata via yfinance"]
    alphavantage["Alpha Vantage<br/>[External Software System]<br/>Fallback prices and news sentiment via REST API"]

    student -->|"Views portfolio, places trades [HTTPS]"| webapp
    admin -->|"Manages users, views reports [HTTPS]"| webapp
    webapp -->|"Reads and writes user, trade, and price data [sqlite3]"| db
    webapp -->|"Fetches OHLC prices and metadata [yfinance / HTTPS]"| yahoo
    webapp -->|"Fetches news and fallback prices [HTTPS / JSON]"| alphavantage
```

### Container Summary

- `Student / Beginner Investor` and `Admin / Instructor` are the people who interact with the system (supporting elements, carried from the context diagram).
- `Flask Web Application` is the single server-side container: a Python/Flask monolith that renders Jinja templates, handles authentication via Flask-Login, and calls external market APIs. Deployed with Gunicorn behind systemd on the Duke VCM.
- `SQLite Database` is the persistent data store, accessed via parameterized SQL through the stdlib `sqlite3` module (no ORM).
- `Yahoo Finance` and `Alpha Vantage` are external software systems the web application calls at runtime for market data and news.

---

## 3. Component Diagram of the Web Application

This diagram breaks the `Flask Web Application` container into its major internal components, mapped to actual modules in the codebase.

```mermaid
flowchart TB
    subgraph flask ["Flask Web Application [Container]"]

        subgraph routeLayer ["Route Handlers"]
            authRoutes["Auth Routes<br/>[Component: Flask route handlers]<br/>auth/routes.py — register, login"]
            mainRoutes["Main Routes<br/>[Component: Flask route handlers]<br/>routes/main.py — dashboard, trade, holdings, reports, transactions, quote API"]
            adminRoutes["Admin Routes<br/>[Component: Flask route handlers]<br/>routes/admin.py — user management, system analysis"]
        end

        subgraph serviceLayer ["Services"]
            portfolioSvc["Portfolio Service<br/>[Component: Python module]<br/>services/portfolio_service.py — dashboard snapshot, holdings, trade execution"]
            analyticsSvc["Portfolio Analytics Service<br/>[Component: Python module]<br/>services/portfolio_analytics_service.py — replay-based analytics, Sharpe, vs-SPY"]
            tradeSvc["Trade Context Service<br/>[Component: Python module]<br/>services/trade_context_service.py — trade/quote page payload assembly"]
            reportsSvc["Reports Service<br/>[Component: Python module]<br/>services/reports_service.py — reports view model, CSV export"]
            adminSvc["Admin Service<br/>[Component: Python module]<br/>services/admin_service.py — system-wide admin analysis"]
            marketSvc["Market Data Service<br/>[Component: Python module]<br/>services/market_data_service.py — Yahoo Finance, Alpha Vantage, Google News"]
            cacheSvc["Price Cache Service<br/>[Component: Python module]<br/>services/price_cache_service.py — OHLCV read-through cache"]
        end

        subgraph dataLayer ["Data Access"]
            authRepo["Auth Repository<br/>[Component: Python module]<br/>auth/repository.py — bcrypt hashing, credential checks via Flask-Login"]
            repo["Portfolio Repository<br/>[Component: Python module]<br/>repositories/portfolio_repository.py + db.py — parameterized SQL for all domain tables"]
        end

    end

    db[("SQLite Database<br/>[Container: Database]")]
    yahoo["Yahoo Finance<br/>[External Software System]"]
    alphavantage["Alpha Vantage<br/>[External Software System]"]

    authRoutes --> authRepo
    mainRoutes --> portfolioSvc
    mainRoutes --> analyticsSvc
    mainRoutes --> tradeSvc
    mainRoutes --> reportsSvc
    adminRoutes --> adminSvc
    adminRoutes --> repo

    portfolioSvc --> repo
    portfolioSvc --> marketSvc
    analyticsSvc --> repo
    tradeSvc --> cacheSvc
    tradeSvc --> marketSvc
    reportsSvc --> repo
    adminSvc --> repo
    adminSvc --> analyticsSvc
    cacheSvc --> repo
    cacheSvc --> marketSvc
    authRepo --> repo

    marketSvc -->|"yfinance / HTTPS"| yahoo
    marketSvc -->|"HTTPS / JSON"| alphavantage
    repo -->|"sqlite3"| db
```

### Component Summary

- **Auth Routes** (`auth/routes.py`) — handles registration and login; delegates credential work to Auth Repository.
- **Main Routes** (`routes/main.py`) — serves dashboard, trade, holdings, reports, transactions, and the `/api/quote` endpoint; delegates to Portfolio Service, Analytics Service, Trade Context Service, and Reports Service.
- **Admin Routes** (`routes/admin.py`) — admin user management and system-wide analysis; calls Admin Service and Portfolio Repository directly.
- **Portfolio Service** (`services/portfolio_service.py`) — assembles dashboard snapshots, holdings summaries, and executes paper trades; uses Portfolio Repository and Market Data Service to resolve execution prices.
- **Portfolio Analytics Service** (`services/portfolio_analytics_service.py`) — replays transaction history to build equity curves, Sharpe ratio, and vs-SPY comparison from cached OHLC data.
- **Trade Context Service** (`services/trade_context_service.py`) — composes the trade/quote page payload by combining Price Cache Service data with yfinance metadata.
- **Reports Service** (`services/reports_service.py`) — builds the reports view model and CSV export.
- **Admin Service** (`services/admin_service.py`) — produces the system-wide analysis snapshot (trade volume, top holdings, value-weighted Sharpe).
- **Market Data Service** (`services/market_data_service.py`) — external integration: fetches OHLC prices and metadata from Yahoo Finance (via `yfinance`), fallback prices and news from Alpha Vantage (REST), and headlines from Google News RSS.
- **Price Cache Service** (`services/price_cache_service.py`) — read-through OHLCV cache; checks the database first, fetches from Market Data Service on miss.
- **Auth Repository** (`auth/repository.py`) — bcrypt password hashing and credential verification; thin facade over Portfolio Repository.
- **Portfolio Repository** (`repositories/portfolio_repository.py` + `db.py`) — parameterized SQL data access for users, holdings, transactions, stock price cache, and admin aggregates.
- **SQLite Database** — the persistent data store container (from the Container diagram).
- **Yahoo Finance** and **Alpha Vantage** — external software systems (from the Container diagram).

---

## 4. Code Diagram — Portfolio Repository

This diagram zooms into the **Portfolio Repository** component (`repositories/portfolio_repository.py` + `db.py`), showing the database tables it manages and the key functions that operate on them. This is the most connected component in the system: every service and route handler depends on it for persistence.

```mermaid
classDiagram
    class db {
        <<module: repositories/db.py>>
        +connect(db_path) sqlite3.Connection
        +ensure_parent_directory(db_path)
        +rows_to_dicts(rows) list~dict~
    }

    class portfolio_repository {
        <<module: repositories/portfolio_repository.py>>
        +STARTING_CASH_BALANCE : float = 1000000.00
        +init_db(db_path)
        +get_user_by_id(db_path, user_id) dict
        +get_user_by_username(db_path, username) dict
        +get_user_by_email(db_path, email) dict
        +insert_user_with_starter_data(db_path, username, email, password_hash) int
        +set_user_role(db_path, user_id, role)
        +set_user_is_active(db_path, user_id, active)
        +update_user_password_hash(db_path, user_id, password_hash)
        +get_user_holdings(db_path, user_id) list~dict~
        +get_holding_by_symbol(db_path, user_id, symbol) dict
        +get_user_transactions(db_path, user_id, limit, search, side, order) list~dict~
        +create_trade(db_path, user_id, symbol, asset_type, side, quantity, price, current_price)
        +get_latest_stock_close(db_path, symbol) float
        +get_stock_prices_in_range(db_path, symbol, start_date, end_date) list~dict~
        +upsert_stock_bars(db_path, symbol, bars)
        +list_users_for_admin(db_path) list~dict~
        +get_all_holdings_with_username(db_path) list~dict~
        +get_all_transactions_with_username(db_path) list~dict~
        +get_top_holdings_by_symbol_system_wide(db_path, limit) list~dict~
        +get_trade_volume_by_calendar_date(db_path, report_date) list~dict~
        -_record_transaction(conn, user_id, symbol, asset_type, side, quantity, price, current_price, created_at)
    }

    class users {
        <<table>>
        id : INTEGER PK AUTOINCREMENT
        username : TEXT UNIQUE NOT NULL
        email : TEXT UNIQUE NOT NULL
        password_hash : TEXT NOT NULL
        role : TEXT DEFAULT 'user'
        is_active : INTEGER DEFAULT 1
        cash_balance : REAL DEFAULT 1000000.00
        created_at : TEXT DEFAULT CURRENT_TIMESTAMP
    }

    class holdings {
        <<table>>
        id : INTEGER PK AUTOINCREMENT
        user_id : INTEGER FK ~users.id~
        symbol : TEXT NOT NULL
        asset_type : TEXT DEFAULT 'Stock'
        quantity : REAL NOT NULL
        avg_cost : REAL NOT NULL
        current_price : REAL NOT NULL
        created_at : TEXT
        updated_at : TEXT
    }

    class transactions {
        <<table>>
        id : INTEGER PK AUTOINCREMENT
        user_id : INTEGER FK ~users.id~
        symbol : TEXT NOT NULL
        asset_type : TEXT DEFAULT 'Stock'
        side : TEXT NOT NULL
        quantity : REAL NOT NULL
        price : REAL NOT NULL
        total_amount : REAL NOT NULL
        current_price : REAL NOT NULL
        created_at : TEXT DEFAULT CURRENT_TIMESTAMP
    }

    class stock_prices {
        <<table>>
        id : INTEGER PK AUTOINCREMENT
        symbol : TEXT NOT NULL
        trade_date : TEXT NOT NULL
        open : REAL NOT NULL
        high : REAL NOT NULL
        low : REAL NOT NULL
        close : REAL NOT NULL
        volume : REAL DEFAULT 0
        updated_at : TEXT DEFAULT CURRENT_TIMESTAMP
    }

    portfolio_repository --> db : uses connect, rows_to_dicts
    portfolio_repository --> users : "CRUD + admin queries"
    portfolio_repository --> holdings : "read, insert, update, delete"
    portfolio_repository --> transactions : "insert via _record_transaction"
    portfolio_repository --> stock_prices : "upsert_stock_bars, range queries"
    holdings --> users : "FK user_id"
    transactions --> users : "FK user_id"
```

### Code Diagram Summary

- **`db`** (`repositories/db.py`) — low-level SQLite helpers: open a connection with `Row` factory and foreign keys enabled, ensure the parent directory exists, and convert rows to dicts.
- **`portfolio_repository`** (`repositories/portfolio_repository.py`) — the single data-access module for the application. `init_db` creates all four tables and indexes on startup. Public functions cover user CRUD, holdings queries, filtered transaction listing, atomic trade recording (`create_trade` calls the private `_record_transaction` which inserts, updates holdings, and adjusts cash in one commit), OHLCV price cache operations, and admin aggregate queries.
- **`users`** table — authentication credentials, role, active flag, and cash balance. Default starting cash is $1,000,000.
- **`holdings`** table — one row per user-symbol pair with quantity, average cost, and last marked price. `UNIQUE(user_id, symbol)` enforced. Rows are deleted when a full sell reduces quantity to zero.
- **`transactions`** table — append-only trade ledger recording every buy/sell with execution price and total amount.
- **`stock_prices`** table — daily OHLCV cache keyed by `(symbol, trade_date)`. Populated by `upsert_stock_bars` (called by Price Cache Service) and queried by Portfolio Analytics Service for equity-curve replay.

---

## Submission Note

For submission, export this document or its rendered diagrams as a `PDF`, then:

- Upload the `PDF` to the course submission page
- Store the same `PDF` in the GitLab repository as a project artifact
- Review the diagrams with the TA during the weekly status meeting
