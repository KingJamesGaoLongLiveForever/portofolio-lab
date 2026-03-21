# Prototype Notes

## Member Information

- Name: Zehuan Zhong
- NetID: zz417
- Sprint: Sprint 2

## Screens I Worked On

- Screen 1: Authenticated home page (User Dashboard)

## What I Did

In this sprint, I designed the authenticated home page for regular users. This is the first screen a user sees after logging into PortfolioLab. It is distinct from the unauthenticated home page (which introduces the product and prompts sign-up or login). The authenticated dashboard provides a personalized overview of the user's trading activity, portfolio health, and quick-access actions.

## How I Designed It

I reviewed the functional requirements FR-13, FR-14, and FR-15 and identified the most important information a user needs immediately after logging in. Then I structured the dashboard around three questions every active trader asks:

1. How is my portfolio doing right now?
2. What do I own?
3. What happened recently?

When designing the screen, I tried to:

- surface the most critical numbers (portfolio value, cash balance, daily change) at the top
- provide a holdings summary and recent transactions side by side for quick scanning
- include a portfolio performance chart so users can spot trends at a glance
- keep navigation consistent with the rest of the application
- make the next action (trade, research, view history) reachable in one click

## Why I Designed It This Way

The authenticated dashboard needs to feel different from the unauthenticated landing page. The landing page is marketing-oriented and guides unknown visitors to sign up or log in. The dashboard is task-oriented and helps returning users make decisions quickly.

Design principles applied:

- **Clarity:** Key financial numbers are displayed prominently with labels and color-coded change indicators (green for gains, red for losses).
- **Consistency:** The navigation bar, typography, and layout grid follow the same pattern used in the stock detail and admin screens.
- **Efficiency:** A user can review their full portfolio status and jump to a trade within two clicks.
- **Progressive disclosure:** Summary data is shown first; detailed breakdowns are available through links to the portfolio, history, and reports pages.

## Screen Details

### Screen 1: Authenticated Home Page (User Dashboard)

- **Purpose:** Give the logged-in user an at-a-glance summary of account status, portfolio performance, current holdings, and recent trades.
- **Main elements:**
  - Top navigation bar: Home (active), Market, Portfolio, History, Reports, Log Out
  - Welcome greeting with user name
  - Summary cards: Total Portfolio Value, Cash Balance, Daily Change (%), Total Return ($)
  - Portfolio performance line chart (value over time with benchmark overlay)
  - Current Holdings table: Symbol, Shares, Current Price, Market Value, Unrealized P/L
  - Recent Transactions list: Date, Action (Buy/Sell), Symbol, Quantity, Price, Total
  - Quick action buttons: Trade Now, View Full Portfolio, View Reports
- **Why it is important:** This page is the hub of the user experience. It determines whether users feel informed and in control of their virtual portfolio, which is critical for an educational trading platform.

```text
+--------------------------------------------------------------+
| PortfolioLab                                                  |
| Home | Market | Portfolio | History | Reports | Log Out       |
+--------------------------------------------------------------+
| Welcome back, Zehuan!                              March 2026 |
+--------------------------------------------------------------+
| Portfolio Value   | Cash Balance  | Daily Change | Total Rtn  |
| $1,024,500        | $250,000      | +1.3%        | +$24,500   |
+--------------------------------------------------------------+
| Portfolio Performance                                         |
| [line chart: portfolio value vs SPY benchmark over time]      |
|                                                               |
|  ^                                                            |
|  |        .--·                                                |
|  |   .--·'    ·--.   .--·                                     |
|  | ·'              ·'                                         |
|  +---------------------------------------------->             |
|   Jan       Feb       Mar                                     |
|   — Your Portfolio   --- SPY Benchmark                        |
+-----------------------------+--------------------------------+
| Current Holdings            | Recent Transactions            |
| Symbol  Shares  Value  P/L  | Date    Action Sym  Qty  Price |
| AAPL    25      $4,688  +5% | Mar 19  Buy  AAPL  10  187.50 |
| MSFT    15      $5,925  +3% | Mar 18  Sell TSLA   5  211.20 |
| NVDA    10      $8,850  +8% | Mar 17  Buy  SPY   20  520.10 |
| GOOGL   20      $3,400  -1% | Mar 15  Buy  NVDA  10  880.00 |
| [View All Holdings]         | [View Full History]            |
+-----------------------------+--------------------------------+
| Quick Actions                                                 |
| [ Trade Now ]  [ View Full Portfolio ]  [ View Reports ]      |
+--------------------------------------------------------------+
```

### Differences from the Unauthenticated Home Page

| Aspect | Unauthenticated Home | Authenticated Dashboard |
| --- | --- | --- |
| Audience | Unknown visitor | Logged-in user |
| Goal | Introduce product, prompt sign-up/login | Show portfolio status, enable trading |
| Content | Marketing copy, feature highlights | Live account data, charts, holdings |
| Navigation | Sign Up, Log In | Market, Portfolio, History, Reports, Log Out |
| Tone | Persuasive | Informational and task-oriented |

## Test Cases

### Screen 1: Authenticated Dashboard

- User can see a personalized welcome greeting with their name
- Portfolio value, cash balance, daily change, and total return are displayed correctly
- Portfolio performance chart renders with data from the user's trading history
- Benchmark comparison line (SPY) is visible alongside the user's portfolio curve
- Holdings table lists all currently held stocks with shares, value, and unrealized P/L
- Recent transactions list shows the latest trades in reverse chronological order
- Clicking "Trade Now" navigates to the stock search and order screen
- Clicking "View All Holdings" navigates to the full portfolio page
- Clicking "View Full History" navigates to the transaction history page
- Clicking "View Reports" navigates to the portfolio analytics page
- A user with zero holdings sees an empty state message encouraging their first trade
- A user with no recent transactions sees a message stating no recent activity

## Challenges

Some challenges I faced during this work were:

- Deciding how much data to show on the dashboard without overwhelming beginner users; I chose to keep the holdings table to the top five positions and link to a full view
- Designing the layout so the dashboard is clearly distinct from the unauthenticated home page while maintaining visual consistency across the application
- Balancing the chart area with the holdings and transactions sections so nothing feels cramped on smaller screens

## Next Steps

For the next sprint, I plan to:

- Incorporate feedback from the team and TA on the dashboard layout
- Refine the portfolio performance chart to support toggling between time ranges (1W, 1M, 3M, All)
- Add an alert or notification section for significant portfolio events (e.g., large price moves on held stocks)
- Coordinate with team members working on the portfolio detail and reports pages to ensure a smooth navigation flow
