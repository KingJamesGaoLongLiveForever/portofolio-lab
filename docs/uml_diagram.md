# UML Class Diagram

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

    class MarketDataService {
        +getDailyPrices(symbol, startDate, limit)
    }

    class ReportService {
        +generatePortfolioReport(userId)
        +generateAdminReport()
    }

    class AdminDashboard {
        +viewUsers()
        +viewTransactions()
        +suspendUser()
        +resetPassword()
    }

    User "1" --> "1" Portfolio
    Portfolio "1" --> "*" Holding
    User "1" --> "*" Order
    User "1" --> "*" Transaction
    Order --> MarketDataService
    Portfolio --> ReportService
    AdminDashboard --> User
    AdminDashboard --> Transaction
```
