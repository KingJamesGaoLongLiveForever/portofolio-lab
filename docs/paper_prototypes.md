# Paper Prototypes

## Overview

The following low-fidelity screens highlight the core user flows for PortfolioLab. These prototypes focus on structure and functionality rather than final visual design.

## Screen 1: User Dashboard

**Purpose**

This screen gives a user a quick summary of account value, cash balance, holdings, and recent activity.

```text
+--------------------------------------------------------------+
| PortfolioLab                                                 |
| Home | Market | Portfolio | History | Reports | Log Out      |
+--------------------------------------------------------------+
| Welcome, User                                                |
| Portfolio Value: $1,024,500   Cash Balance: $250,000         |
| Benchmark: SPY +4.2%         Your Portfolio: +5.1%           |
+-----------------------------+--------------------------------+
| Current Holdings            | Recent Transactions            |
| AAPL   25 shares            | Buy  AAPL   10 @ 187.50       |
| MSFT   15 shares            | Sell TSLA    5 @ 211.20       |
| NVDA   10 shares            | Buy  SPY    20 @ 520.10       |
+-----------------------------+--------------------------------+
| Portfolio Chart                                              |
| [ line chart for portfolio value over time ]                 |
+--------------------------------------------------------------+
```

**Key functions**

- View total account value and cash balance
- Review holdings
- Review recent transactions
- Compare against a benchmark
- Access the rest of the application from the navigation bar

## Screen 2: Stock Detail and Trade Screen

**Purpose**

This screen supports stock research and trade execution.

```text
+--------------------------------------------------------------+
| PortfolioLab                                                 |
| Home | Market | Portfolio | History | Reports | Log Out      |
+--------------------------------------------------------------+
| Search Symbol: [ AAPL             ] [ Search ]               |
+--------------------------------------------------------------+
| AAPL - Apple Inc.                                           |
| Current Price: $188.15                                      |
| Day Range: 186.90 - 189.50                                  |
| Volume: 54,000,000                                          |
+--------------------------------------------------------------+
| Price History Chart                                          |
| [ daily price chart from Duke market data API ]             |
+-----------------------------+--------------------------------+
| Buy / Sell Order            | Position Summary               |
| Action: [ Buy v ]           | Shares Owned: 25              |
| Quantity: [ 10 ]            | Avg Cost: $181.20             |
| Price Used: Market Price    | Unrealized P/L: +$173.75      |
| [ Submit Order ]            |                                |
+-----------------------------+--------------------------------+
```

**Key functions**

- Search for a symbol
- Review historical daily pricing
- Place buy or sell orders
- See current position before trading

## Screen 3: Admin Dashboard

**Purpose**

This screen gives the administrator a high-level view of platform activity.

```text
+--------------------------------------------------------------+
| PortfolioLab Admin                                           |
| Users | Transactions | Reports | System Health | Log Out     |
+--------------------------------------------------------------+
| Total Users: 124        Active Users: 61                     |
| Orders Today: 382       Suspended Accounts: 3               |
+-----------------------------+--------------------------------+
| User Management            | System Metrics                  |
| user_001  Active           | Total Volume: 18,420 shares    |
| user_002  Suspended        | Most Traded Symbol: NVDA       |
| user_003  Active           | API Status: Healthy            |
| [ Reset Password ]         | Database Status: Healthy       |
| [ Suspend Account ]        |                                |
+-----------------------------+--------------------------------+
```

**Key functions**

- Review users
- Suspend or manage accounts
- Monitor system-wide activity
- Review health and usage metrics
