# Big Bucks Threat Model

This directory contains our threat model for the `big-bucks` project. Our application is a Flask-based paper-trading platform where users can sign up, log in, view their portfolio dashboard, review holdings and transaction history, and place simulated trades while looking at market data and news.

## 1. What Are We Working On?

### System Summary

For this assignment, we modeled `big-bucks` as a web application with these main components:

- `User Browser`: used by both anonymous visitors and logged-in users
- `Flask App`: serves pages, processes requests, and applies login protections
- `Auth Routes`: handle registration and login
- `Portfolio Service and Repository`: validate trades, update balances, and read portfolio data
- `SQLite Database`: stores users, holdings, and transactions
- `Market Data Service`: gets quotes and news from outside services, with fallback behavior
- `External Providers`: Yahoo Finance, Alpha Vantage, and Google News

### Assets

- User credentials and password hashes
- Session cookies and the Flask secret key
- User account data such as username, email, status, and role
- Portfolio holdings, transactions, and cash balance
- Trade data such as symbol, side, quantity, and price
- Availability of the dashboard, quote, and trade features
- API keys and environment configuration

### Actors

- Anonymous visitor
- Authenticated user
- Malicious external attacker
- Malicious authenticated user
- Local attacker with access to the machine
- Third-party data or news provider

### Trust Boundaries

- `TB1`: browser to Flask app over HTTP(S)
- `TB2`: Flask app to the session cookie boundary
- `TB3`: Flask app to the SQLite database file
- `TB4`: Flask app to third-party quote and news services

### Data Flow Diagram

The DFD source is in `dfd.mmd`. We used it to show how data moves between the browser, the Flask app, the database, and outside providers.

```mermaid
flowchart LR
    U[Anonymous or Authenticated User]
    B[Browser]

    subgraph BB[Big Bucks Trust Boundary]
        A[Flask Auth Routes]
        M[Flask Main Routes]
        P[Portfolio Service]
        R[Portfolio Repository]
        S[Market Data Service]
        DB[(SQLite Database)]
    end

    subgraph EXT[External Service Boundary]
        Y[Yahoo Finance]
        AV[Alpha Vantage]
        GN[Google News]
    end

    U -->|credentials, trade requests, page requests| B
    B -->|GET/POST /register, /login| A
    B -->|GET/POST /dashboard, /holdings, /transactions, /trade, /api/quote| M

    A -->|create user, fetch user, verify password| R
    M -->|portfolio reads and trade submissions| P
    P -->|query/update users, holdings, transactions| R
    R -->|SQL queries and writes| DB

    M -->|quote/news lookup| S
    S -->|market quote/history requests| Y
    S -->|quote/news API requests| AV
    S -->|RSS news requests| GN
    S -->|snapshot/news results| M

    A -->|session cookie set/used| B
    M -->|HTML and JSON responses| B
```

### Important Security Decisions Visible in the DFD

- Login authentication
- Session-based authorization for protected pages
- Trade validation before updating holdings and transactions
- Trust decisions around external quote and news data
- Database updates that change balances and portfolio state

## Directory Contents

- `README.md`: overview, DFD, assets, actors, and trust boundaries
- `dfd.mmd`: Mermaid version of the DFD
- `stride-analysis.md`: STRIDE analysis with at least 12 threats and mitigations
- `review.md`: our answers to the review questions

## Assumptions and Scope

- This is a paper-trading application, so real brokerage settlement is out of scope.
- The current version of the project is a single Flask app backed by a local SQLite database.
- Our threat model is based on the code and architecture that currently appear in the repository.
- Some security controls already in the code are bcrypt password hashing, parameterized SQL queries, and login-required protection on private routes.
