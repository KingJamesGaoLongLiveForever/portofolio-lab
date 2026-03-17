# Initial Design

## Design Goal

PortfolioLab should be simple enough for beginner investors to use, but structured enough to support portfolio analytics, administrative oversight, and future feature growth.

## Architecture

The application is designed as a standard three-tier web system.

```mermaid
flowchart LR
    A[Web Client] --> B[Application Server]
    B --> C[(Relational Database)]
    B --> D[Duke Market Data API]
```

### Architecture Summary

- `Web Client`: User interface for trading, research, portfolio review, and admin views
- `Application Server`: Handles authentication, business logic, trading simulation, reporting, and API integration
- `Database`: Stores users, accounts, holdings, transactions, and audit information
- `External API`: Provides daily stock pricing data for search, charts, and trade pricing

## Major Components

- `Auth Service`: registration, login, session handling, password reset support
- `Market Data Service`: fetches stock prices from the Duke market data API
- `Trading Service`: validates and executes simulated buy and sell orders
- `Portfolio Service`: calculates holdings, account balance, and portfolio value
- `Reporting Service`: generates user-level and system-level summary reports
- `Admin Service`: handles account review and platform statistics

## Class Design

The first-pass domain model is shown below. A separate copy is also stored in `docs/uml_diagram.md`.

```mermaid
classDiagram
    class User {
        +UUID id
        +string email
        +string password_hash
        +string role
        +decimal virtual_cash
        +register()
        +login()
        +logout()
    }

    class Portfolio {
        +UUID id
        +UUID user_id
        +decimal total_value
        +decimal cash_balance
        +calculateValue()
        +getHoldings()
    }

    class Holding {
        +UUID id
        +UUID portfolio_id
        +string symbol
        +int quantity
        +decimal average_cost
        +updatePosition()
    }

    class Order {
        +UUID id
        +UUID user_id
        +string symbol
        +string side
        +int quantity
        +decimal market_price
        +validate()
        +submit()
    }

    class Transaction {
        +UUID id
        +UUID user_id
        +string symbol
        +string side
        +int quantity
        +decimal execution_price
        +datetime created_at
        +record()
    }

    class MarketDataService {
        +getDailyPrices(symbol, startDate, limit)
    }

    class ReportService {
        +generatePortfolioReport(userId)
        +generateAdminReport()
    }

    User "1" --> "1" Portfolio
    Portfolio "1" --> "*" Holding
    User "1" --> "*" Order
    User "1" --> "*" Transaction
    Order --> MarketDataService
    Portfolio --> ReportService
```

## Database Design

### Core Tables

| Table | Purpose | Key Fields |
| --- | --- | --- |
| `users` | Stores account and role data | `id`, `email`, `password_hash`, `role`, `status`, `created_at` |
| `portfolios` | Stores portfolio-level account state | `id`, `user_id`, `cash_balance`, `total_value`, `updated_at` |
| `holdings` | Stores current open positions | `id`, `portfolio_id`, `symbol`, `quantity`, `average_cost` |
| `orders` | Stores submitted simulated orders | `id`, `user_id`, `symbol`, `side`, `quantity`, `requested_at`, `status` |
| `transactions` | Stores executed trades | `id`, `user_id`, `symbol`, `side`, `quantity`, `execution_price`, `executed_at` |
| `audit_logs` | Stores admin and critical system events | `id`, `actor_id`, `action`, `details`, `created_at` |

### Key Relationships

- One `user` owns one `portfolio`
- One `portfolio` has many `holdings`
- One `user` may submit many `orders`
- One `user` may have many `transactions`

## API Design

### External API

The main external dependency for Sprint 1 is the Duke FinTech Market Data Service:

- `GET /api/v1/stocks/{symbol}/prices/daily`

Expected fields used by PortfolioLab:

- `date`
- `open`
- `high`
- `low`
- `close`
- `adjusted_close`
- `volume`

### Internal Application Routes

| Route | Method | Purpose |
| --- | --- | --- |
| `/register` | `POST` | Create a new user account |
| `/login` | `POST` | Authenticate a user |
| `/logout` | `POST` | End a user session |
| `/stocks/{symbol}` | `GET` | Return stock summary and recent daily prices |
| `/orders/buy` | `POST` | Submit a simulated buy order |
| `/orders/sell` | `POST` | Submit a simulated sell order |
| `/portfolio` | `GET` | Return dashboard portfolio data |
| `/transactions` | `GET` | Return user transaction history |
| `/reports/portfolio` | `GET` | Return user performance report |
| `/admin/users` | `GET` | Return all users for admin review |
| `/admin/transactions` | `GET` | Return system-wide trading activity |

## Testing Approach

### Unit Testing

- Validate cash balance checks for buy orders
- Validate share ownership checks for sell orders
- Validate portfolio value calculations
- Validate parsing of market data API responses

### Integration Testing

- Test login flow with database-backed users
- Test buy and sell flows through API, service, and database layers
- Test market data retrieval from the Duke API

### Manual Testing

- Register and log in as a normal user
- Search for a stock symbol and load chart data
- Execute a valid buy order and verify holdings update
- Execute an invalid order and verify the error message
- Log in as admin and review system metrics

## Error Handling

The system should use clear and predictable error messages.

- Invalid login: return an authentication error without exposing sensitive account details
- Invalid symbol: return a user-friendly message and no trade form submission
- Insufficient balance: block buy order and explain why
- Insufficient shares: block sell order and explain why
- Market data API failure: return a temporary service message and log the incident
- Database failure: avoid partial transaction updates and log the failure for review

## Non-Functional Requirements

### Security

- Store only hashed passwords
- Limit regular users to their own data
- Restrict admin routes by role
- Log sensitive admin actions

### Performance

- Cache recent market data when reasonable
- Keep dashboard queries efficient through indexed user and portfolio keys
- Avoid unnecessary external API calls during repeated stock lookups

### Reliability

- Handle API timeouts gracefully
- Prevent partial order execution records
- Keep an audit trail for trade and admin events

## Deployment Direction

The current plan is to deploy the application in a Duke-supported environment suitable for course access and demonstration. Final deployment details may change in later sprints after implementation work begins.
