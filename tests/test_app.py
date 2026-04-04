import os
import tempfile
import unittest

from app import create_app
from config import Config
from portfoliolab.repositories import portfolio_repository


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret"
    WTF_CSRF_ENABLED = False


class PortfolioLabAppTests(unittest.TestCase):
    def setUp(self):
        fd, db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.db_path = db_path

        class RuntimeConfig(TestConfig):
            DATABASE_PATH = db_path

        self.app = create_app(RuntimeConfig)
        self.client = self.app.test_client()

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def register_and_login(self):
        response = self.client.post(
            "/register",
            data={
                "username": "mvpuser",
                "email": "mvp@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
        )
        self.assertEqual(response.status_code, 201)

        response = self.client.post(
            "/login",
            data={"email": "mvp@example.com", "password": "password123"},
        )
        self.assertEqual(response.status_code, 200)

    def test_authenticated_pages_render(self):
        self.register_and_login()

        for path, marker in [
            ("/dashboard", "Largest open positions"),
            ("/holdings", "Current holdings"),
            ("/transactions", "Transaction history"),
            ("/trade", "Live trade workspace"),
        ]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200)
            self.assertIn(marker, response.get_data(as_text=True))

    def test_quote_api_returns_snapshot_and_history(self):
        self.register_and_login()

        response = self.client.get("/api/quote?symbol=AAPL&range=1W")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()

        self.assertEqual(payload["symbol"], "AAPL")
        self.assertIn("history", payload)
        self.assertGreaterEqual(len(payload["history"]), 1)
        self.assertIn("change_pct", payload)
        self.assertIn("news", payload)
        self.assertGreaterEqual(len(payload["news"]), 1)
        self.assertTrue(payload["news"][0]["url"].startswith("http"))
        self.assertNotEqual(payload["news"][0]["url"], "https://www.alphavantage.co/")
        self.assertEqual(payload["selected_range"], "1W")
        self.assertIn("1D", payload["available_ranges"])

    def test_trade_submission_updates_history(self):
        self.register_and_login()

        response = self.client.post(
            "/trade",
            data={
                "symbol": "QQQ",
                "asset_type": "ETF",
                "side": "BUY",
                "quantity": "5",
                "price": "450.00",
            },
        )
        self.assertEqual(response.status_code, 201)

        transactions_page = self.client.get("/transactions").get_data(as_text=True)
        holdings_page = self.client.get("/holdings").get_data(as_text=True)

        self.assertIn("QQQ", transactions_page)
        self.assertIn("QQQ", holdings_page)
        self.assertIn("Buy", transactions_page)
        self.assertIn("Sell", holdings_page)

    def test_sell_more_than_holding_is_rejected(self):
        self.register_and_login()

        response = self.client.post(
            "/trade",
            data={
                "symbol": "AAPL",
                "asset_type": "STOCK",
                "side": "SELL",
                "quantity": "999",
                "price": "190.00",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("enough shares", response.get_data(as_text=True))

    def test_trade_page_prefills_symbol_and_side(self):
        self.register_and_login()

        response = self.client.get("/trade?symbol=MSFT&side=SELL&range=3M")
        text = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn('value="MSFT"', text)
        self.assertIn("Live trade workspace", text)
        self.assertIn("Live news", text)
        self.assertIn('data-range="3M"', text)

    def test_new_user_starts_with_one_million_total_account_value(self):
        response = self.client.post(
            "/register",
            data={
                "username": "balanceuser",
                "email": "balance@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
        )
        self.assertEqual(response.status_code, 201)

        user = portfolio_repository.get_user_by_email(self.db_path, "balance@example.com")
        holdings = portfolio_repository.get_user_holdings(self.db_path, user["id"])

        cash_balance = user["cash_balance"]
        market_value = sum(item["market_value"] for item in holdings)
        total_account_value = round(cash_balance + market_value, 2)

        self.assertEqual(total_account_value, 1_000_000.00)


if __name__ == "__main__":
    unittest.main()
