# Project Requirements

## Overview

PortfolioLab is a web application for simulated stock trading and portfolio analysis. The system is designed for educational use and gives users a safe way to practice trading with virtual capital and historical market data.

## Business Goal

The project goal is to create a reliable and easy-to-understand trading simulator that helps beginner investors learn market behavior, order placement, portfolio tracking, and performance analysis.

## Primary Users

- Student investor
- Beginner trader
- Course instructor or teaching assistant
- System administrator

## Functional Requirements

### User Account and Access

- `FR-1`: The system shall allow a user to register for an account.
- `FR-2`: The system shall allow a user to log in and log out securely.
- `FR-3`: The system shall assign virtual starting capital to each new user account.
- `FR-4`: The system shall restrict each user to their own portfolio data and transaction history.

### Market Data and Research

- `FR-5`: The system shall allow a user to search for a supported stock symbol.
- `FR-6`: The system shall display daily historical stock prices using the Duke FinTech Market Data Service.
- `FR-7`: The system shall present charts and summary statistics for supported securities.

### Trading and Portfolio Management

- `FR-8`: The system shall allow a user to submit simulated buy orders.
- `FR-9`: The system shall allow a user to submit simulated sell orders.
- `FR-10`: The system shall validate that a user has enough virtual cash before a buy order is executed.
- `FR-11`: The system shall validate that a user owns enough shares before a sell order is executed.
- `FR-12`: The system shall update cash balance, holdings, and transaction records after each successful trade.
- `FR-13`: The system shall display a user dashboard with account balance, holdings, and portfolio summary.
- `FR-14`: The system shall allow a user to view transaction history.
- `FR-15`: The system shall generate a personal portfolio performance report.

### Administration

- `FR-16`: The system shall allow an administrator to view all registered users.
- `FR-17`: The system shall allow an administrator to review system-wide transactions.
- `FR-18`: The system shall allow an administrator to suspend or disable a user account.
- `FR-19`: The system shall allow an administrator to reset a user's password without exposing private credentials.
- `FR-20`: The system shall provide aggregated system statistics for administrative review.

## Non-Functional Requirements

- `NFR-1 Security`: Passwords must be hashed and never stored in plain text.
- `NFR-2 Privacy`: Standard users may only access their own data.
- `NFR-3 Reliability`: The application should fail gracefully when external market data is unavailable.
- `NFR-4 Performance`: Common user actions such as login, dashboard load, and stock lookup should return within a reasonable time under normal course use.
- `NFR-5 Auditability`: All simulated trades should be recorded with timestamp, symbol, price, quantity, and user ID.
- `NFR-6 Usability`: The interface should be simple enough for beginner users to learn quickly.
- `NFR-7 Maintainability`: The system should separate frontend, backend, and data concerns so later sprints can extend the application cleanly.

## External Dependencies

- Duke FinTech Market Data Service
- GitLab for source control and issue tracking
- Relational database for users, holdings, and transactions

## Out of Scope for Sprint 1

- Real-money trading
- Brokerage integration
- Mobile application release
- Advanced derivatives trading
- Social trading features

## Assumptions

- The project will begin as a web application.
- The project will use historical daily stock prices first before expanding to more advanced data.
- Sprint 1 focuses on planning, design, and documentation rather than full implementation.
