# Portfolio Risk Lab

A Flask and SQLite paper-trading application for exploring holdings, transaction history, portfolio performance, and risk metrics. The application keeps simulated trading workflows and historical portfolio analytics in one inspectable system.

[Analytics methodology](RESEARCH.md) · [Implementation contracts](CONTEXT.md) · [Tests](tests/) · [Architecture](docs/c4_architecture_diagrams.md)

## What is implemented

- Registration, login, virtual starting cash, and server-priced simulated buy/sell orders.
- SQLite repositories with parameterized SQL, per-user holdings, and transaction exports.
- Transaction-replayed portfolio value, indexed SPY comparison, and an explicitly limited Sharpe estimate.
- A seeded Monte Carlo allocation cloud for exploring historical risk and return; this is not an optimized efficient frontier.
- Admin access gates, structured security events, and market-data stubs in tests.

## Team project and contribution

This began as **PortfolioLab**, a team course project. The original name remains in the application package, UI, and historical course documents to preserve continuity.

The repository's [prototype notes](prototype/chenhan_gao/notes.md) document Chenhan Gao's work on the home, registration, and login screens. The [Sprint 6 report](docs/status_reports/sprint_6_status_report.md) attributes security logging, test isolation, and CI compatibility work to Chenhan Gao. Other team members' contributions remain credited in the sprint and prototype documents. This repository does not imply sole authorship of the team application.

## Local setup

Use Python 3.11 or 3.12 for the pinned numerical dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env
# Set a random SECRET_KEY in .env before starting the server.
python -m pytest -q
python run.py
```

Open `http://127.0.0.1:5000`. SQLite tables are created on startup. Configuration is defined in `config.py`; `DATABASE_PATH` selects the database and `ALPHAVANTAGE_API_KEY` is optional. Runtime price helpers primarily use yfinance.

This is a server application; GitHub Pages cannot run Flask or persist account data. [Deployment notes](deploy/VCM.md) describe the original course environment and are not proof of a currently available public service.

## Research and product boundaries

Simulated fills use daily cached prices or a fallback snapshot, not a broker order book. Forward-filled quotes may be stale. The admin weighted average of user Sharpes is not a system portfolio Sharpe. The app lacks CSRF protection on state-changing forms and is not ready for unrestricted public deployment. See [methodology](RESEARCH.md) for the interpretation of each analytics output.

A regression test now covers historical valuation of a position that has been fully sold, so the history is not determined only by today's holdings.
