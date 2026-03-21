# GitLab Issue: Authenticated User Dashboard

## Issue Title

Design and implement authenticated home page (User Dashboard)

## Issue ID

`PortfolioLab-016`

## Labels

`feature`, `frontend`, `sprint-2`, `priority::medium`

## Assignee

Zehuan Zhong (@zz417)

## Milestone

Sprint 2

## Description

### Summary

Create the authenticated home page that serves as the primary dashboard for logged-in regular users. This page must be distinct from the unauthenticated home page (which introduces the product and provides sign-up/login options). The dashboard gives users a personalized overview of their portfolio status and serves as the central hub for navigating to trading, analysis, and reporting features.

### Background

- The unauthenticated home page (Screen 1 in the prototype) is a marketing-oriented landing page for visitors who have not logged in.
- The authenticated dashboard is a data-driven page shown only to logged-in users, displaying real account information and portfolio metrics.
- This issue addresses functional requirements FR-13 (user dashboard with balance, holdings, and portfolio summary) and supports FR-14 (transaction history) and FR-15 (portfolio performance report) by linking to those views.

### Requirements

1. Display a personalized welcome greeting with the user's name.
2. Show summary cards for:
   - Total Portfolio Value
   - Cash Balance
   - Daily Change (percentage)
   - Total Return (dollar amount)
3. Render a portfolio performance line chart (portfolio value over time).
4. Include a benchmark overlay (SPY) on the performance chart.
5. Display a holdings summary table: Symbol, Shares, Current Price, Market Value, Unrealized P/L.
6. Display a recent transactions list: Date, Action, Symbol, Quantity, Price, Total.
7. Provide quick-action buttons: Trade Now, View Full Portfolio, View Reports.
8. Include navigation links to Market, Portfolio, History, Reports, and Log Out.
9. Show appropriate empty states when the user has no holdings or no recent transactions.

### Acceptance Criteria

- [ ] Authenticated users are redirected to the dashboard after login (not the unauthenticated home page).
- [ ] The dashboard displays accurate portfolio value, cash balance, daily change, and total return pulled from the user's account data.
- [ ] The portfolio performance chart renders correctly with at least 30 days of historical data points.
- [ ] The SPY benchmark line is visible and distinguishable from the portfolio line.
- [ ] The holdings table shows up to 5 positions with a link to view all holdings.
- [ ] The recent transactions section shows the latest 5 trades with a link to full history.
- [ ] Quick-action buttons navigate to the correct pages.
- [ ] A new user with no holdings or trades sees a friendly empty state with a prompt to make their first trade.
- [ ] The page layout is visually distinct from the unauthenticated home page.
- [ ] The page loads within an acceptable time under normal usage conditions (NFR-4).

### Technical Notes

- The dashboard requires API endpoints for:
  - `GET /api/v1/users/{id}/portfolio/summary` — portfolio value, cash, returns
  - `GET /api/v1/users/{id}/holdings` — current stock holdings
  - `GET /api/v1/users/{id}/transactions?limit=5` — recent transactions
  - `GET /api/v1/stocks/SPY/prices/daily` — benchmark data from Duke FinTech Market Data Service
- Frontend chart library selection should be coordinated with the team (e.g., Chart.js or Recharts).
- Authentication state must be verified before rendering; unauthenticated requests should redirect to the login page.

### Related Issues

- `PortfolioLab-008`: Design user dashboard screen
- `PortfolioLab-009`: Design stock detail and order entry flow
- `PortfolioLab-006`: Define internal API routes for authentication and trading

### Prototype Reference

See `prototype/zehuan_zhong/notes.md` for the low-fidelity wireframe and detailed design rationale.

## Definition of Done

- Dashboard screen is implemented and functional with mock or real data.
- All acceptance criteria pass.
- Code is reviewed and merged into the development branch.
- Prototype notes and screen design are committed to the repository.
