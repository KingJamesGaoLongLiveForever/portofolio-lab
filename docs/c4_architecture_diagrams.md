# C4 Architecture Diagrams

This document provides the C4 architecture diagrams for `PortfolioLab`. The diagrams are designed to match the current project direction: a Flask-based stock trading simulator that supports authentication, simulated investing, portfolio analytics, educational content, and external market data integration.

The three required diagrams are included below:

1. `System Context Diagram`
2. `Container Diagram`
3. `Component Diagram` for the web application

---

## 1. System Context Diagram

This diagram shows `PortfolioLab` as a whole and the people and external systems that interact with it.

```mermaid
flowchart LR
    student["Student / Beginner Investor<br/>Uses the platform to practice investing, review performance, and learn core concepts"]
    admin["Admin / Instructor<br/>Monitors users, reviews platform activity, and oversees system usage"]

    portfoliolab["PortfolioLab System<br/>A web-based stock trading simulator with portfolio analytics and educational support"]

    market["Duke FinTech Market Data Service<br/>Provides daily stock price data"]
    db[("PortfolioLab Database<br/>Stores users, sessions, balances, holdings, and trade history")]

    student -->|"Registers, logs in, researches stocks, places simulated trades, views dashboard"| portfoliolab
    admin -->|"Reviews users, tracks activity, and supervises the learning platform"| portfoliolab
    portfoliolab -->|"Requests historical and daily stock prices"| market
    portfoliolab -->|"Reads and writes application data"| db
```

### Context Summary

- `Student / Beginner Investor` is the primary user of the system.
- `Admin / Instructor` represents team, instructor, or platform oversight activity.
- `PortfolioLab System` is the main software product being designed.
- `Duke FinTech Market Data Service` is the key external dependency.
- `PortfolioLab Database` stores the application state needed for authentication and portfolio simulation.

---

## 2. Container Diagram

This diagram shows the major technical building blocks inside `PortfolioLab` and how they interact.

```mermaid
flowchart LR
    browser["Web Browser<br/>Renders HTML, CSS, and JavaScript screens for users"]

    subgraph system["PortfolioLab"]
        frontend["Presentation Layer<br/>Jinja templates, HTML, CSS, JavaScript<br/>Home, signup, login, dashboard"]
        webapp["Flask Web Application<br/>Routing, session handling, validation, business logic"]
        db[("SQLite Database<br/>Users, credentials, balances, account state")]
        market["Market Data Integration<br/>Client logic for Duke market data API"]
    end

    external["Duke FinTech Market Data Service<br/>External stock price API"]

    browser -->|"Sends requests and receives pages / JSON"| webapp
    webapp -->|"Renders UI responses through templates"| frontend
    webapp -->|"Stores and retrieves persistent data"| db
    webapp -->|"Fetches stock prices and chart inputs"| market
    market -->|"API requests / responses"| external
```

### Container Summary

- `Web Browser` is where the user interacts with the platform.
- `Presentation Layer` contains the screens and client-side behavior.
- `Flask Web Application` is the central application container.
- `SQLite Database` is the persistent data store used by the current implementation.
- `Market Data Integration` handles communication with the external stock data provider.

---

## 3. Component Diagram of the Web Application

This diagram breaks the `Flask Web Application` into its major internal components.

```mermaid
flowchart TB
    subgraph flask["Flask Web Application"]
        routes["Route Controller Layer<br/>app.py routes for home, register, login, logout, dashboard"]
        auth["Authentication Component<br/>Registration, login, logout, session management, access control"]
        dashboard["Dashboard Component<br/>Portfolio overview, KPIs, holdings summary, activity display"]
        trading["Trading Simulation Component<br/>Simulated buy and sell validation, order workflow"]
        portfolio["Portfolio Analytics Component<br/>Cash balance, holdings, value tracking, performance metrics"]
        education["Education Content Component<br/>Learning modules, financial concept support, guided explanations"]
        market["Market Data Service Component<br/>Retrieves stock price data from external API"]
        data["Data Access Layer<br/>models.py database functions and persistence logic"]
    end

    db[("SQLite Database")]
    external["Duke FinTech Market Data Service"]
    user["User in Browser"]

    user --> routes
    routes --> auth
    routes --> dashboard
    routes --> trading
    routes --> portfolio
    routes --> education

    auth --> data
    dashboard --> portfolio
    dashboard --> data
    trading --> market
    trading --> portfolio
    trading --> data
    portfolio --> data
    education --> data
    market --> external
    data --> db
```

### Component Summary

- `Route Controller Layer` receives requests and directs them to the correct application behavior.
- `Authentication Component` manages account creation, sign-in, and session-based access.
- `Dashboard Component` presents the main logged-in portfolio view.
- `Trading Simulation Component` represents the planned buy and sell workflow.
- `Portfolio Analytics Component` calculates value, balances, and account performance.
- `Education Content Component` supports the learning-focused purpose of the system.
- `Market Data Service Component` connects the application to external stock data.
- `Data Access Layer` isolates database reads and writes from the rest of the app.

---

## Submission Note

For submission, export this document or its rendered diagrams as a `PDF`, then:

- Upload the `PDF` to the course submission page
- Store the same `PDF` in the GitLab repository as a project artifact
- Review the diagrams with the TA during the weekly status meeting
