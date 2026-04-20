# PortfolioLab

PortfolioLab is a Flask-based **paper trading** simulator: users register, receive virtual starting cash, place buy/sell orders, and view holdings, transaction history, **Plotly** charts (trade + dashboard), **reports** with CSV export, and an **admin** area for user management and system-wide views.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                 # edit SECRET_KEY, optional ALPHAVANTAGE_API_KEY
python run.py
```

Open **http://127.0.0.1:5000/** (default Flask dev server). The app creates the SQLite file and tables on startup (see `DATABASE_PATH` in `.env` / `config.py`).

**Production (Duke VCM / gunicorn + systemd):** see **`deploy/VCM.md`**. NetID **cg402** example: `deploy/portfoliolab.service.cg402.example` (port **5000**, matches the course Linux Survival Guide). Generic template: `deploy/portfoliolab.service.example`. WSGI entry: `wsgi:application`.

**Automatic deploy to VCM:** the repo now includes a `deploy` stage in **`.gitlab-ci.yml`** plus **`deploy/deploy-vcm-from-ci.sh`**. After the one-time SSH key + sudoers setup described in **`deploy/VCM.md`**, pushes to `main` can automatically update the VCM checkout and restart `portfoliolab`.

**Entry points:** `run.py` imports `create_app` from `app.py`, which re-exports **`portfoliolab.create_app`**. Templates live under `templates/`; routes in `portfoliolab/routes/` and `portfoliolab/auth/`.

## Configuration (`.env`)

| Variable | Purpose |
|----------|---------|
| `DATABASE_PATH` | SQLite file path (default `data/portfoliolab.db`). Parent dirs are created as needed. |
| `SECRET_KEY` | Flask session signing; set a long random value in production. |
| `ALPHAVANTAGE_API_KEY` | Optional; used where news / market helpers read it. |

Never commit `.env` or real secrets. See `.env.example`.

## Running tests

**Primary (CI / no extra deps):**

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

**Optional (pytest; course examples often use pytest):**

Use the **same virtualenv** as the app. Install **both** files so Flask and test deps are present (`requirements-dev.txt` only adds pytest):

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
pytest tests/ -v
```

`pytest.ini` sets **`pythonpath = .`** so imports match **`python -m unittest`** from the repo root. `unittest.TestCase` classes in `tests/` run under pytest without code changes.

## Promoting an admin (SQLite)

New accounts have `role = 'user'`. To grant admin (reports admin block, `/admin/*`, nav **Admin** link):

**Option A — SQLite CLI** (replace path and email):

```bash
sqlite3 data/portfoliolab.db "UPDATE users SET role = 'admin' WHERE email = 'you@example.com';"
```

**Option B — one-off Python** from the repo root:

```bash
python -c "
from portfoliolab.repositories import portfolio_repository
db = 'data/portfoliolab.db'   # or your DATABASE_PATH
u = portfolio_repository.get_user_by_email(db, 'you@example.com')
assert u, 'user not found'
portfolio_repository.set_user_role(db, u['id'], 'admin')
print('ok', u['username'])
"
```

Use the same email you registered with. After promotion, log out and log back in so the session picks up role (or start a new session).

## Graders / rubric vs this repository

Some course materials describe **PostgreSQL**, **Flask-Migrate**, and **SQLAlchemy ORM** (including admin queries via ORM). **This codebase intentionally uses SQLite** and **parameterized SQL** in `portfoliolab/repositories/portfolio_repository.py` for holdings, transactions, users, price cache, and admin aggregates. If evaluation text assumes Postgres/ORM, point reviewers here and to **`CONTEXT.md` → “Rubric / PDF vs this repo”**.

Other documented trade-offs (CSRF, system-wide Sharpe MVP, etc.) live in **`CONTEXT.md`**.

## Implementation context

For contracts (replay vs live totals, analytics window anchor, reports CSV scope, admin gates, glossary macro), see **`CONTEXT.md`** in the repo root.

## Repository layout (application)

```text
.
├── run.py                      # Dev server: create_app() + app.run(debug=True)
├── app.py                      # Re-exports create_app from portfoliolab
├── config.py                   # Config from environment / .env
├── CONTEXT.md                  # Contracts & footguns for contributors/graders
├── requirements.txt
├── requirements-dev.txt        # Optional: pytest (use with requirements.txt)
├── pytest.ini                  # pytest: testpaths + pythonpath
├── .gitlab-ci.yml              # Example: unittest job
├── .env.example
├── portfoliolab/
│   ├── __init__.py             # create_app, init_db, register_* routes
│   ├── auth/                   # login, register, User, admin_required
│   ├── routes/                 # main, admin
│   ├── services/               # trade context, analytics, reports, admin, price cache
│   └── repositories/           # SQLite access (portfolio_repository, db)
├── templates/                  # Jinja (incl. partials/glossary_term.html, admin/)
├── static/                     # css/, …
├── tests/                      # unittest modules (test_app, …)
└── docs/ … prototype/          # Design / course artifacts
```

## Data sources

Runtime price history for charts and cache is driven primarily by **yfinance** (see `portfoliolab/services/price_cache_service.py` and `trade_context_service.py`). Sprint design docs may reference the **Duke FinTech Market Data Service** ([docs](https://marketdata.colab.duke.edu/docs)); the running app does not require that service for basic local use.

## CI checklist

A minimal pipeline should install **`requirements.txt`** and run:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

An example **GitLab CI** configuration is in **`.gitlab-ci.yml`**. It runs unittests on every push, and can also auto-deploy to Duke VCM when the required CI/CD variables are configured as described in **`deploy/VCM.md`**.

---

## Problem statement (original course framing)

New investors often learn through real-money mistakes or oversimplified apps. PortfolioLab combines virtual trading, market data, and risk-style analytics in one place for practice.

## Team cadence

The team meets weekly for sprint planning and TA check-ins; see `docs/meeting_schedule.md` and status reports under `docs/status_reports/` when those apply to your cohort.
