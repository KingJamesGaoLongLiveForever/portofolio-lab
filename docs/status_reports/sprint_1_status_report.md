# Sprint 1 Status Report

## Sprint Summary

- Sprint: `Sprint 1`
- Project: `PortfolioLab`
- Team meeting cadence: `Every Wednesday at 6:00 PM`
- Sprint focus: project definition, requirements, low-fidelity prototyping, issue planning, and initial system design

## GitLab Issues Opened or Closed This Sprint

### Opened

- `PortfolioLab-001` Finalize project scope and success criteria
- `PortfolioLab-002` Convert lean canvas into repository documentation
- `PortfolioLab-003` Create low-fidelity paper prototype screens
- `PortfolioLab-004` Draft application architecture
- `PortfolioLab-005` Design database schema for users, holdings, and transactions
- `PortfolioLab-006` Define internal API routes for authentication and trading
- `PortfolioLab-007` Integrate Duke market data API for daily prices
- `PortfolioLab-008` Design user dashboard screen
- `PortfolioLab-009` Design stock detail and order entry flow
- `PortfolioLab-010` Design admin dashboard and reporting view
- `PortfolioLab-011` Define testing strategy for core flows
- `PortfolioLab-012` Define error handling rules for user and API failures
- `PortfolioLab-013` Establish weekly team and TA meeting cadence
- `PortfolioLab-014` Create Sprint 1 status report
- `PortfolioLab-015` Create UML class diagram for initial domain model

### Closed

- None during Sprint 1. The first sprint is focused on planning and issue creation.

## UML Class Diagram

```mermaid
classDiagram
    class User {
        +UUID id
        +string email
        +string password_hash
        +string role
        +decimal virtual_cash
    }

    class Portfolio {
        +UUID id
        +UUID user_id
        +decimal total_value
        +decimal cash_balance
    }

    class Holding {
        +UUID id
        +UUID portfolio_id
        +string symbol
        +int quantity
        +decimal average_cost
    }

    class Order {
        +UUID id
        +UUID user_id
        +string symbol
        +string side
        +int quantity
        +decimal market_price
        +string status
    }

    class Transaction {
        +UUID id
        +UUID user_id
        +string symbol
        +string side
        +int quantity
        +decimal execution_price
        +datetime executed_at
    }

    User "1" --> "1" Portfolio
    Portfolio "1" --> "*" Holding
    User "1" --> "*" Order
    User "1" --> "*" Transaction
```

## Sprint Review

During Sprint 1, the team established the main direction for PortfolioLab. The project scope was defined around simulated stock trading, portfolio tracking, and performance analysis for beginner investors. The team completed the repository setup, documented the lean canvas, identified the main user and admin workflows, selected the Duke FinTech Market Data Service as the primary external market data source, and prepared low-fidelity application screens to represent the core product experience.

## Sprint Retrospective

The team made good progress in turning a broad project idea into a more structured software plan. One strength of this sprint was early alignment around the target users, the educational purpose of the platform, and the main features needed for a first release. The main challenge was that several design decisions were still open at the start of the sprint, especially around system structure, issue breakdown, and the balance between trading functionality and analytics. For the next sprint, the team should continue using clear issue definitions and assign owners earlier so planning work turns into implementation more smoothly.

## Sprint Planning

For the next sprint, the team plans to move from planning into early implementation. The immediate priorities are to create the actual GitLab issues from the backlog, confirm the database schema, build the initial authentication flow, connect the application to the daily prices endpoint from the Duke market data service, and begin implementing the dashboard and order workflow. The team also plans to keep the UML diagram and status report updated as the design becomes more concrete.

## Additional Comments and Concerns

The main project risks at this stage are external API reliability, scope growth, and the need to keep the interface simple for beginner users while still providing meaningful analytics. The team should also confirm any deployment constraints and TA expectations early so later sprint work stays aligned with course requirements.
