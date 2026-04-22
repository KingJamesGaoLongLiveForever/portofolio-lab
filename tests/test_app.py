import csv
import io
import os
import tempfile
import unittest
from unittest.mock import patch

from app import create_app
from config import Config
from portfoliolab.exceptions import SecurityNotFoundError
from portfoliolab.repositories import portfolio_repository
from portfoliolab.services.price_cache_service import _weekdays_inclusive


def _stub_get_security_news(*_args, **_kwargs):
    """Avoid RSS / Yahoo news calls in CI (timeouts or blocked egress)."""
    from portfoliolab.services import market_data_service as mds

    return [
        mds._shape_news_item(
            {
                "title": "CI stub headline",
                "summary": "Stub article for automated tests.",
                "source": "test",
                "url": "https://example.com/ci-news",
                "time_published": "",
            }
        )
    ]


def _stub_fetch_daily_ohlc_for_tests(symbol, start_date, end_date):
    """
    Deterministic OHLC for CI and local runs without Yahoo/yfinance.

    GitLab runners often cannot reach external market APIs; the app tests only
    need populated bars in SQLite, not live quotes.
    """
    sym = (symbol or "").strip().upper()
    base = 120.0 + (sum(ord(c) for c in sym) % 80)
    out = []
    for d in _weekdays_inclusive(start_date, end_date):
        c = base
        out.append(
            {
                "trade_date": d,
                "open": c - 1.0,
                "high": c + 1.0,
                "low": c - 2.0,
                "close": c,
                "volume": 1_000_000.0,
            }
        )
    return out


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

        patchers = [
            patch(
                "portfoliolab.services.trade_context_service.fetch_daily_ohlc_yfinance",
                side_effect=_stub_fetch_daily_ohlc_for_tests,
            ),
            patch(
                "portfoliolab.services.trade_context_service.load_yfinance_meta",
                return_value={
                    "name": "StubCo",
                    "beta": 1.0,
                    "market_cap": None,
                    "week_52_high": None,
                    "week_52_low": None,
                    "asset_type_label": "Stock",
                },
            ),
            patch(
                "portfoliolab.services.market_data_service._yahoo_snapshot",
                side_effect=ValueError("CI: skip live Yahoo quote"),
            ),
            patch(
                "portfoliolab.services.market_data_service.get_security_news",
                side_effect=_stub_get_security_news,
            ),
        ]
        for p in patchers:
            p.start()
            self.addCleanup(p.stop)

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
            ("/reports", "Holdings report"),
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
        self.assertIn("ohlcv", payload)
        self.assertIn("dates", payload["ohlcv"])
        self.assertIn("analysis", payload)
        self.assertIn("sharpe_ratio", payload["analysis"])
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
                "risk_ack": "1",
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
                "risk_ack": "1",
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

    def test_trade_post_without_risk_ack_is_rejected(self):
        self.register_and_login()
        response = self.client.post(
            "/trade",
            data={
                "symbol": "QQQ",
                "asset_type": "ETF",
                "side": "BUY",
                "quantity": "1",
                "price": "400.00",
            },
        )
        self.assertEqual(response.status_code, 400)
        body = response.get_json()
        self.assertIn("risk", body["error"].lower())

    def test_quote_returns_400_when_security_not_found(self):
        self.register_and_login()
        with patch(
            "portfoliolab.services.trade_context_service.build_security_snapshot",
            side_effect=SecurityNotFoundError("ZZZ"),
        ):
            response = self.client.get("/api/quote?symbol=ZZZ&range=1M")
        self.assertEqual(response.status_code, 400)
        self.assertIn("not found", response.get_json()["error"].lower())

    def test_trade_page_includes_plotly_and_risk_gate(self):
        self.register_and_login()
        response = self.client.get("/trade?symbol=AAPL&range=1M")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("cdn.plot.ly", html)
        self.assertIn("data-plotly-mount", html)
        self.assertIn("data-risk-gate", html)
        self.assertIn("riskAckHidden", html)

    def test_dashboard_includes_portfolio_analysis_tab_and_plotly_mounts(self):
        self.register_and_login()
        response = self.client.get("/dashboard")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("Portfolio analysis", html)
        self.assertIn("Overview", html)
        self.assertIn("cdn.plot.ly", html)
        self.assertIn('data-dashboard-chart-mount="allocation"', html)
        self.assertIn('data-dashboard-chart-mount="line"', html)
        self.assertIn("data-chart-window-control", html)
        self.assertIn("10D", html)
        self.assertIn("30D", html)
        self.assertIn("dashboardAnalyticsJson", html)

    def test_trade_page_includes_glossary_markup(self):
        self.register_and_login()
        response = self.client.get("/trade?symbol=AAPL&range=1M")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("glossary.css", html)
        self.assertIn('class="glossary-term"', html)
        self.assertIn('data-glossary="Sharpe"', html)
        self.assertIn('data-glossary="Beta"', html)
        self.assertIn('data-glossary="CAPM"', html)
        self.assertIn('data-glossary="Volatility"', html)

    def test_dashboard_portfolio_tab_includes_glossary_markup(self):
        self.register_and_login()
        response = self.client.get("/dashboard")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn('data-glossary-context="portfolio-sharpe"', html)
        self.assertIn('data-glossary="Sharpe"', html)
        self.assertIn('data-glossary-context="efficient-frontier"', html)
        self.assertIn('data-glossary="Efficient Frontier"', html)

    def test_dashboard_shows_na_when_sharpe_history_is_insufficient(self):
        self.register_and_login()
        response = self.client.get("/dashboard")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("N/A", html)
        self.assertIn(
            "Sharpe is hidden until the portfolio has at least 10 post-trade daily returns",
            html,
        )
        self.assertIn("misleading extreme values", html)

    def test_glossary_macro_renders_via_jinja(self):
        with self.app.app_context():
            src = (
                '{% from "partials/glossary_term.html" import glossary_term %}'
                "{{ glossary_term('Sharpe', 'Risk-adjusted return measure.') }}"
            )
            out = self.app.jinja_env.from_string(src).render()
        self.assertIn("glossary-term", out)
        self.assertIn('data-glossary="Sharpe"', out)
        self.assertIn("?", out)

    @patch(
        "portfoliolab.services.reports_service.resolve_company_name",
        side_effect=lambda sym: f"Company {sym}",
    )
    def test_reports_page_shows_holdings_and_total(self, _mock_name):
        self.register_and_login()
        self.client.post(
            "/trade",
            data={
                "symbol": "QQQ",
                "asset_type": "ETF",
                "side": "BUY",
                "quantity": "5",
                "price": "450.00",
                "risk_ack": "1",
            },
        )
        user = portfolio_repository.get_user_by_email(self.db_path, "mvp@example.com")
        holdings = portfolio_repository.get_user_holdings(self.db_path, user["id"])
        expected_total = sum(h["market_value"] for h in holdings)

        response = self.client.get("/reports")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("QQQ", html)
        self.assertIn("Company QQQ", html)
        self.assertIn("data-reports-user-total", html)
        self.assertNotIn("data-reports-admin-panel", html)
        self.assertIn(f'data-reports-user-total="{expected_total:.2f}"', html)

    @patch(
        "portfoliolab.services.reports_service.resolve_company_name",
        side_effect=lambda sym: f"Co-{sym}",
    )
    def test_reports_export_csv(self, _mock_name):
        self.register_and_login()
        self.client.post(
            "/trade",
            data={
                "symbol": "QQQ",
                "asset_type": "ETF",
                "side": "BUY",
                "quantity": "2",
                "price": "100.00",
                "risk_ack": "1",
            },
        )
        response = self.client.get("/reports/export.csv")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response.headers.get("Content-Type", ""))
        self.assertIn("attachment", response.headers.get("Content-Disposition", ""))
        body = response.get_data(as_text=True)
        rows = list(csv.reader(io.StringIO(body)))
        self.assertGreaterEqual(len(rows), 2)
        self.assertEqual(rows[0][0], "Ticker")
        self.assertIn("QQQ", rows[1])

    @patch(
        "portfoliolab.services.reports_service.resolve_company_name",
        side_effect=lambda sym: sym,
    )
    def test_reports_admin_panel_only_for_admin(self, _mock_name):
        self.client.post(
            "/register",
            data={
                "username": "boss",
                "email": "boss@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
        )
        boss = portfolio_repository.get_user_by_email(self.db_path, "boss@example.com")
        portfolio_repository.set_user_role(self.db_path, boss["id"], "admin")
        self.client.post(
            "/login",
            data={"email": "boss@example.com", "password": "password123"},
        )
        admin_html = self.client.get("/reports").get_data(as_text=True)
        self.assertIn("data-reports-admin-panel", admin_html)

        self.client.get("/logout")
        self.register_and_login()
        user_html = self.client.get("/reports").get_data(as_text=True)
        self.assertNotIn("data-reports-admin-panel", user_html)

    def _register_boss_admin_and_login(self):
        self.client.post(
            "/register",
            data={
                "username": "boss",
                "email": "boss@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
        )
        boss = portfolio_repository.get_user_by_email(self.db_path, "boss@example.com")
        portfolio_repository.set_user_role(self.db_path, boss["id"], "admin")
        self.client.post(
            "/login",
            data={"email": "boss@example.com", "password": "password123"},
        )

    def test_admin_unauthenticated_redirects_to_login(self):
        response = self.client.get("/admin/users", follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response.headers.get("Location", "").lower())

    def test_admin_non_admin_get_users_forbidden(self):
        self.register_and_login()
        response = self.client.get("/admin/users")
        self.assertEqual(response.status_code, 403)

    def test_admin_users_page_lists_usernames(self):
        self._register_boss_admin_and_login()
        response = self.client.get("/admin/users")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("boss", html)
        self.assertIn("data-admin-users", html)

    def test_admin_disable_user_blocks_login_with_disabled_message(self):
        self.client.post(
            "/register",
            data={
                "username": "alice",
                "email": "alice@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
        )
        self._register_boss_admin_and_login()
        alice = portfolio_repository.get_user_by_email(self.db_path, "alice@example.com")
        self.client.post(
            "/admin/users/set-active",
            data={"user_id": str(alice["id"]), "is_active": "0"},
        )
        self.client.get("/logout")
        response = self.client.post(
            "/login",
            data={"email": "alice@example.com", "password": "password123"},
        )
        self.assertEqual(response.status_code, 403)
        self.assertIn("disabled", response.get_json()["error"].lower())

    def test_admin_reset_password_allows_new_login(self):
        self.client.post(
            "/register",
            data={
                "username": "alice",
                "email": "alice@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
        )
        self._register_boss_admin_and_login()
        alice = portfolio_repository.get_user_by_email(self.db_path, "alice@example.com")
        self.client.post(
            "/admin/users/reset-password",
            data={"user_id": str(alice["id"]), "new_password": "newpassword99"},
        )
        self.client.get("/logout")
        response = self.client.post(
            "/login",
            data={"email": "alice@example.com", "password": "newpassword99"},
        )
        self.assertEqual(response.status_code, 200)

    def test_admin_system_transactions_lists_other_user_trade(self):
        self.client.post(
            "/register",
            data={
                "username": "alice",
                "email": "alice@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
        )
        self.client.post(
            "/login",
            data={"email": "alice@example.com", "password": "password123"},
        )
        self.client.post(
            "/trade",
            data={
                "symbol": "MSFT",
                "asset_type": "STOCK",
                "side": "BUY",
                "quantity": "3",
                "price": "300.00",
                "risk_ack": "1",
            },
        )
        self.client.get("/logout")
        self._register_boss_admin_and_login()
        response = self.client.get("/admin/transactions")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("MSFT", html)
        self.assertIn("alice", html)
        self.assertIn("data-admin-system-transactions", html)

    def test_admin_cross_account_analysis_has_metrics(self):
        self._register_boss_admin_and_login()
        response = self.client.get("/admin/analysis")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("data-admin-analysis-panel", html)
        self.assertIn('data-admin-metric="transaction_count"', html)
        self.assertIn("data-admin-total-notional", html)
        self.assertIn('data-admin-metric="system_wide_sharpe"', html)
        self.assertIn("N/A", html)
        self.assertIn(
            "System-wide Sharpe is hidden until at least one account has 10 post-trade daily returns",
            html,
        )

    def test_trade_post_ignores_client_price_uses_server_reference(self):
        self.register_and_login()
        response = self.client.post(
            "/trade",
            data={
                "symbol": "QQQ",
                "asset_type": "ETF",
                "side": "BUY",
                "quantity": "1",
                "price": "1.00",
                "risk_ack": "1",
            },
        )
        self.assertEqual(response.status_code, 201)
        txs = portfolio_repository.get_user_transactions(
            self.db_path,
            portfolio_repository.get_user_by_email(self.db_path, "mvp@example.com")["id"],
            limit=5,
        )
        self.assertTrue(txs)
        self.assertEqual(txs[0]["symbol"], "QQQ")
        self.assertGreater(float(txs[0]["price"]), 100.0)


if __name__ == "__main__":
    unittest.main()
