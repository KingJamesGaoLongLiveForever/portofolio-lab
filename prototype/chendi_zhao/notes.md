# Prototype Notes

## Member Information

- Name: Chendi Zhao
- NetID: cz240
- Sprint: Sprint 2

## Screens I Worked On

- Portfolio analysis page with integrated trade flow

## What I Did

In this sprint, I focused on the analysis page that helps users review their current portfolio and decide whether to buy or sell. This page is where learners can see their holdings, understand how their portfolio is performing, and move into the order flow without switching to a completely different screen.

My work included:

1. Defining the main sections of the analysis page (overview, analytics, holdings, and trade panel).
2. Exploring layouts that combine charts, metrics, and tables on a single screen.
3. Integrating the buy/sell controls into the same page so users can act on insights immediately.

## How I Designed It

I started from the project requirements and the educational goal of PortfolioLab: helping beginners understand risk and performance, not just place trades quickly. I then thought about the typical questions a learner might have when looking at their portfolio:

1. What is my portfolio worth and how has it changed over time?
2. Which positions are doing well or poorly?
3. What risks am I taking right now?
4. If I want to adjust my positions, how can I place a trade from here?

When designing the screen, I tried to:

- keep the most important numbers and show both historical performance (charts) and current state (holdings and risk indicators)
- make the buy/sell controls feel like a natural next step after reviewing analytics
- avoid overwhelming new users with too many advanced metrics at once
- maintain a consistent visual style with the dashboard and other team members’ screens

## Why I Designed It This Way

The analysis page is where PortfolioLab connects learning with action. Beginners should be able to see how their choices affected performance and then decide whether to rebalance or place a new order.

## Screen Details

### Portfolio Analysis Page with Integrated Trade Flow

- **Purpose:** Help the user understand portfolio performance and risk, then place informed trades from the same screen.
- **Main elements:**
  - Summary header: portfolio value, cash balance, daily and total return
  - Performance chart: portfolio value over time, with optional benchmark comparison
  - Holdings table: symbol, shares, market value, contribution to total portfolio, unrealized P/L
  - Risk and concentration panel: top positions, basic diversification indicators
  - Trade panel: symbol search, side (buy/sell), quantity, estimated cost or proceeds, submit order
- **Why it is important:** This page teaches users to look at data before trading. By keeping analytics and order entry together, it encourages more thoughtful decisions instead of random trades.

## Test Cases

### Analysis Page Basics

- The user can see portfolio value, cash balance, and return metrics at the top of the page.
- The performance chart renders with historical data for the selected time range.
- The holdings table lists all positions with correct symbols, share counts, and market values.
- The risk panel highlights the largest positions or concentration issues when one stock dominates the portfolio.

### Trade Flow Integration

- The user can search for a stock symbol in the trade panel while still seeing the analysis data.
- Selecting Buy or Sell updates the form to show the correct side and labels.
- Entering a quantity shows an estimated order value based on the current price.
- Submitting the order from the analysis page follows the same rules as the main trading flow.

## Challenges

Some challenges I faced during this work were:

- Balancing the amount of data on one page without confusing beginner users.
- Deciding which metrics are “must-have” for a first version and which should be postponed.
- Placing the trade controls close to the analytics while keeping the layout clean and readable.

## Next Steps

For the next sprint, I plan to:

- Refine the exact metrics shown on the analysis page based on feedback from the team and TA.
- Explore alternate layouts for smaller screens or narrower browser windows.
- Work with teammates to align the analysis page with the dashboard and reports pages so the navigation between them feels natural.

