"""Domain exceptions for HTTP and UI handling."""


class SecurityNotFoundError(Exception):
    """No market data available for the requested symbol (client-safe message)."""

    def __init__(self, symbol: str, message: str | None = None):
        self.symbol = (symbol or "").strip().upper() or "?"
        text = message or f"Stock not found: {self.symbol}"
        super().__init__(text)
