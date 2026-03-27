# PortfolioLab

PortfolioLab is a stock trading simulator designed to help users practice investing without financial risk. The platform gives users virtual capital, allows them to place simulated buy and sell orders using historical market data, and provides portfolio analytics to help them understand performance and risk.

This repository currently contains the Sprint 1 planning and design package for the project.

## Problem Statement

New investors often learn trading through real money mistakes or through simplified apps that do not explain risk well. PortfolioLab provides a safer learning environment by combining virtual trading, historical market data, and portfolio analysis in a single platform.

## Core Features

- User registration, login, and logout
- Virtual cash balance for each user
- Stock lookup and daily price history
- Simulated buy and sell orders
- Portfolio holdings and transaction history
- Portfolio performance reporting
- Admin visibility into users and system activity

## Data Source

PortfolioLab uses the Duke FinTech Market Data Service as the primary market data source for Sprint 1 design work.

- Main endpoint: `GET /api/v1/stocks/{symbol}/prices/daily`
- Documentation: [Duke FinTech Market Data Service](https://marketdata.colab.duke.edu/docs)

## Team Cadence

The team meets every Wednesday at 6:00 PM for sprint planning, progress review, and coordination. We will meet with the TA for a weekly project check-in Thursday at 6PM.

## Repository Structure

```text
.
├── run.py                  # Entry point — starts the Flask app
├── app.py                  # App factory, routes, Flask-Login setup
├── config.py               # Loads .env and exposes info as the Config class
├── models.py               # SQLite database functions
├── requirements.txt
├── .env.example
├── data/                   # SQLite database (gitignored)
├── templates/
│   ├── base.html
│   └── home.html
├── prototype/
└── docs/
    ├── backlog.md
    ├── initial_design.md
    ├── lean_canvas.md
    ├── meeting_schedule.md
    ├── paper_prototypes.md
    ├── requirements.md
    ├── uml_diagram.md
    └── status_reports/
        ├── sprint_1_status_report.md
        └── sprint_2_status_report.md
```

## Project Status

Sprint 1 is focused on project definition, low-fidelity prototyping, architecture planning, issue creation, and sprint reporting. Application implementation is planned for later sprints.


## Sprint 1 Deliverables

- Repository setup: complete
- Lean canvas: `docs/lean_canvas.md`
- Project requirements: `docs/requirements.md`
- Backlog and issue seed list: `docs/backlog.md`
- Paper prototype screens: `docs/paper_prototypes.md`
- Individual prototype submissions: `prototype/`
- Initial design: `docs/initial_design.md`
- Weekly meeting schedule: `docs/meeting_schedule.md`
- UML class diagram: `docs/uml_diagram.md`
- Sprint 1 status report: `docs/status_reports/sprint_1_status_report.md`
