# Prototype Notes

## Member Information

**Name: Janson Xu**  
**NetID: zx159**  
**Sprint:2**  

## Screens I Worked On

**Screen 1:** Transaction History / Past Transactions Page

## What I Did

In this sprint, I designed the Transaction History page for the portfolio management application.

This screen is intended for authenticated users who want to review their past trading activity in a clear and organized way.

It is distinct from the dashboard or portfolio overview page because it focuses on historical transaction records rather than current account performance or holdings.

It supports users in tracking previous trades, reviewing asset activity, and finding specific transactions quickly through sorting, filtering, and search.

## How I Designed It

I reviewed the functional requirements related to user account activity and transaction records, and identified the most important information users need when looking back at their trading history.

Then I structured the screen around these key questions/goals:

- What transactions has the user completed?
- How can the user quickly find a specific transaction?
- How can the user distinguish between different transaction types and asset categories?

When designing the screen, I tried to:

- keep the layout clean and easy to scan
- place the most important controls near the top of the page
- make transaction data readable in a structured table format
- use color to help users quickly identify Buy vs. Sell activity
- support larger transaction histories with pagination

## Why I Designed It This Way

This screen/page needs to feel different from the dashboard page.

The dashboard is meant to give users a high-level summary of their portfolio, account value, and recent performance.

This page is more detailed and record-focused. Its purpose is to help users review completed trades and interact with past activity in a more precise way.

Design principles applied:

**Clarity:**  
The main transaction table is the center of the page, with clearly labeled columns such as date, type, asset, price, shares/amount, total cost, and position. This makes the screen easy to read line by line.

**Consistency:**  
The design follows the same dark visual style as the rest of the application, which helps maintain a consistent user experience across different screens.

**Efficiency:**  
Users can sort by date, search past transactions, and filter by category such as All, Stocks, Crypto, and Options. These controls reduce the time needed to locate a desired transaction.

**Progressive disclosure:**  
The page shows the most relevant transaction summary information first in the table, while more records can be accessed through pagination instead of overwhelming the user with too much information at once.

## Screen Details

**Screen 1:** Transaction History / Past Transactions Page

**Purpose:**  
The purpose of this screen is to provide users with a clear, searchable, and filterable record of their historical trading activity.

**Main elements:**

- page title: Transaction History
- sort control for organizing transaction order
- search bar for finding past transactions
- category filters: All, Stocks, Crypto, Options
- transaction history table
- color-coded transaction type labels such as Buy and Sell
- pagination controls at the bottom of the table

**Why it is important:**  
This screen is important because users need a reliable way to review their own trading history. In a portfolio management application, past transactions are a key part of understanding investment decisions, checking account activity, and verifying what actions were taken over time.

It also improves transparency and usability by giving users multiple ways to navigate large amounts of historical data without making the page feel confusing or overcrowded.

## Wireframe / Layout Sketch

- [Page Title: Transaction History]
- [Sort by Dropdown]
- [Search Past Transactions Bar]
- [Filter Tabs: All | Stocks | Crypto | Options]
- [Transaction Table]
  - Date
  - Type
  - Asset
  - Price
  - Shares/Amount
  - Total Cost
  - Position
- [Pagination Controls]

## Differences from the Unauthenticated Home Page

**Audience:**  
The unauthenticated home page is for visitors or potential users. This transaction history page is for logged-in users only.

**Goal:**  
The unauthenticated home page is meant to introduce the product and encourage sign-up or login. This page is meant to help users review their past trading activity.

**Content:**  
The unauthenticated home page contains general product information and navigation for new users. This page contains user-specific financial data and transaction records.

**Navigation:**  
The unauthenticated page is simple and entry-focused. The authenticated transaction page is functional and designed for deeper interaction with account data.

**Tone:**  
The unauthenticated page is more promotional and welcoming. The transaction history page is more practical, structured, and data-focused.

## Test Cases

**Screen 1:**

- The page displays the title "Transaction History" correctly.
- The transaction table shows all required columns.
- Users can sort transaction records by date.
- The search bar returns matching past transactions.
- The All filter displays all transaction categories.
- The Stocks filter displays only stock transactions.
- The Crypto filter displays only crypto transactions.
- The Options filter displays only options transactions.
- Buy transactions are visually distinguishable from Sell transactions.
- The page correctly displays transaction details such as price, quantity, and total cost.
- Pagination allows users to move between pages of transaction history.
- If no transactions match a search or filter, the page should display an appropriate empty state message.

## Challenges

Some challenges I faced during this work were:

- balancing readability with the amount of information shown in the transaction table
- making the page feel detailed without becoming visually crowded
- organizing controls like sorting, searching, and filtering in a way that feels simple and intuitive

## Next Steps

For the next sprint, I plan to:

- improve responsiveness for smaller screen sizes
- add more sorting and filtering options if needed
- refine the empty state and edge-case behavior
- connect the prototype more closely with the rest of the application flow
