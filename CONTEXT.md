# Implementation context

Contracts and failure modes that are easy to violate when extending the app.

## OHLC cache (`ensure_ohlc_range`)

- Returned series may **skip weekdays** (holidays). Do not assume one row per Mon–Fri.
- After a fetch attempt, **cached days are still returned** if the fetcher returns `[]` (e.g. network). Only raises **`StockDataNotFoundError`** when **no** weekday in range has data.
- **`fetch_daily_ohlc_yfinance`** catches all errors and returns **`[]`** (never raises); callers must handle empty fetch.

## Trade / quote

- **`trade_context_service.build_security_snapshot`** is the **single** assembly point for `/trade` (GET) and `/api/quote`. Add fields there (or in helpers it owns). Tests may pass **`ohlc_fetcher=`**.
- **`POST /trade`** requires **`risk_ack`** in `1|on|true|yes` — this is **only** “client sent the field,” not audit-grade attestation.
- **Execution price:** `portfolio_service.create_trade` resolves price on the server (**latest cached daily close** in `stock_prices`, else **`market_data_service.get_security_snapshot`**). The browser-submitted `price` field is **not** trusted for fills.

## Database

- **`upsert_stock_bars`** uses SQLite **`ON CONFLICT(symbol, trade_date)`**; needs SQLite **3.37+** (typical modern builds).

## Dashboard / portfolio analytics (`build_dashboard_analytics`)

- **Single assembly point** for the portfolio tab JSON embedded in `/dashboard` (`portfolio_analytics_service.build_dashboard_analytics`). Extend charts or metrics there (or helpers it calls), then thread fields through the template / `dashboardAnalyticsJson` if the client needs them.

- **End of window:** **`MAX(trade_date)` over all of `stock_prices`** (not “today”), unless the table is empty — then **`date.today()`**. This keeps dev/test DBs with only historical seed bars aligned without skewing to the real calendar.

- **Master calendar:** Prefer **SPY** trading dates in `[end − lookback, end]`; if SPY has no rows in that range, use the **sorted union** of cached dates for the user’s **current holdings** symbols.

- **Replay vs pie:** **Daily portfolio value** is **transaction replay** from **`STARTING_CASH_BALANCE`**, using **`get_user_transactions(..., order="ASC")`** and **`created_at[:10]`** as the transaction calendar date. **Pie slices** use **live `users.cash_balance` and `holdings` market values** — not replay — so they always match the overview snapshot.

- **Prices on the calendar:** Per-symbol closes are **forward-filled** along the master calendar. A day is included in the **line** series only when both **replay portfolio value** and **SPY** have a non-null filled value that day (`has_line_data` requires at least **two** such days).

- **Line payload:** **`line.dates`**, **`portfolio_usd`**, **`portfolio_indexed`**, and **`spy_indexed`** share one length (last **`line_trading_days`** calendar entries in the paired series, default **30**). **10D / 30D** in the UI slices that same payload in the browser.

- **Sharpe:** **`analysis_service.sharpe_ratio`** on the **`portfolio_usd`** series (same `rf` convention as the stock screen).

- **Efficient frontier (MVP):** Monte Carlo on up to **five** held tickers; with **one** holding, the second asset in the simulation set is **`SPY`**. **`rng_seed`** fixes the cloud for tests. **`frontier_points`** can be empty if there is not enough aligned return history (`current_point` still comes from realized portfolio daily returns when possible).

## Reports (Screen 9)

- **Assembly:** **`reports_service.build_reports_view_model`** drives **`GET /reports`**. **`reports_service.build_user_csv`** drives **`GET /reports/export.csv`** — **only the signed-in user’s** holdings (not the admin aggregate).

- **Company names:** **`resolve_company_name`** delegates to **`trade_context_service.load_yfinance_meta`**. HTTP tests patch **`portfoliolab.services.reports_service.resolve_company_name`** to avoid live yfinance calls.

- **User total row:** Must match **Σ `market_value`** from **`get_user_holdings`** for that user. The template exposes **`data-reports-user-total="X.XX"`** (two decimals) so tests can lock the number without scraping formatted currency.

- **Admin HTML:** Rendered **only** when **`current_user.role == 'admin'`** (section tagged **`data-reports-admin-panel`**). Normal users must never see system-wide holdings or the “today’s volume” table — security and grading hinge on this, not just UX.

- **Admin “today”:** **`get_trade_volume_by_calendar_date(db_path, d)`** uses SQLite **`date(created_at) = date(?)`** against **`d.isoformat()`**. The **`/reports`** route passes **`date.today()`**; there is **no** query override yet — tests that need a fixed day must insert transactions on the real calendar date or extend the API later.

- **Promoting admin (SQLite):** **`portfolio_repository.set_user_role(db_path, user_id, 'admin')`**. Document one-off promotion for teammates/graders in README (Step 7); never commit real admin credentials.

## Admin panel (five features)

- **Gate:** **`portfoliolab.auth.decorators.admin_required`** stacks **`@login_required`** then requires **`current_user.role == 'admin'`**; otherwise **`abort(403)`**. Unauthenticated users hit **`login`** first (302). **Every** admin URL must use this decorator — same rule as the course security checklist.

- **Routes** (registered in **`register_admin_routes`**): **`GET /admin/users`**, **`POST /admin/users/set-active`** (`user_id`, **`is_active`** `1`/`0`), **`POST /admin/users/reset-password`** (`user_id`, **`new_password`** min 8 chars via **`auth.repository.set_user_password`**), **`GET /admin/transactions`**, **`GET /admin/analysis`**.

- **POST `user_id`:** Must parse as a positive integer and match an existing row in **`users`**; otherwise flash **“Invalid user.”** and redirect (avoids 500s on garbage input and fake “success” when no row updates).

- **Self-disable:** Disabling **`current_user.id`** is **rejected** (flash + redirect) so admins do not lock themselves out accidentally.

- **Nav:** **`Admin`** link in **`base.html`** only when **`current_user.role == 'admin'`** (points to **`admin_users`**).

- **Cross-account metrics:** **`admin_service.build_system_analysis_snapshot`** — transaction count, sum of **`|total_amount|`** across all rows, **`get_top_holdings_by_symbol_system_wide`**, and **`system_wide_sharpe`**: value-weighted average of per-user dashboard **portfolio Sharpe** (users with insufficient line history are skipped).

## Rubric / PDF vs this repo (intentional gaps)

- **Database & ORM:** Some course docs describe **PostgreSQL** and **SQLAlchemy ORM** (including “admin queries use ORM”). This codebase stays on **SQLite** with **parameterized SQL** in **`portfolio_repository`** (and the same pattern for admin aggregates). If a grader reads the PDF literally, call that out in README / submission notes.

- **CSRF:** **`POST /trade`**, admin user actions, and similar flows **do not** use CSRF tokens (no Flask-WTF wiring). Relying on **same-origin** browser policy and session cookies is a known limitation; treat as acceptable for the class scope unless deployment requirements change.

- **System-wide Sharpe (admin):** Implemented as **`system_wide_sharpe`** in **`admin_service.build_system_analysis_snapshot`** (see **Cross-account metrics**). It is a **value-weighted blend of user-level portfolio Sharpes**, not a single replayed “system portfolio” time series.

## Glossary (Step 6)

- **Macro:** **`{% from "partials/glossary_term.html" import glossary_term %}`** then **`{{ glossary_term('Term', 'One-line definition') }}`**. Renders a **`?`** **`<button type="button" class="glossary-term">`** with **`data-glossary="{{ term }}"`**, native **`title`** tooltip, and **`aria-label`**.

- **Wired on:** **`trade.html`** (Beta, Volatility in stats; Sharpe, Volatility in risk bars; CAPM in panel title) and **dashboard portfolio-analysis** (Sharpe on portfolio card, Efficient Frontier on frontier card). Section wrappers use **`data-glossary-context`** for stable tests.

- **Styles:** **`static/css/glossary.css`** — linked from trade and dashboard **`head_extra`**. Add new terms by calling the macro with consistent **`term`** strings so **`data-glossary`** stays grep-friendly.

## Step 7 (docs & CI)

- **README** documents quick start, **`.env`**, **unittest + optional pytest**, **promoting admin** (SQLite / `set_user_role`), and **rubric vs SQLite** (pointer back here for ORM/Postgres language).

- **CI:** Example **`.gitlab-ci.yml`** runs **`python -m unittest discover`** after **`pip install -r requirements.txt`**. For pytest locally: install **`requirements.txt`** then **`requirements-dev.txt`**, then **`pytest tests/`** (see **`pytest.ini`** `pythonpath = .`).
