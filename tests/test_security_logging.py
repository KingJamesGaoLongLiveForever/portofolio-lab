import json
import os
import tempfile
import unittest

from app import create_app
from config import Config
class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret"
    WTF_CSRF_ENABLED = False


class SecurityLoggingTests(unittest.TestCase):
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

    def test_login_failure_emits_security_json(self):
        self.client.post(
            "/register",
            data={
                "username": "u1",
                "email": "u1@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
        )
        with self.assertLogs("portfoliolab.security", level="INFO") as captured:
            resp = self.client.post(
                "/login",
                data={"email": "u1@example.com", "password": "wrongpassword"},
            )
        self.assertEqual(resp.status_code, 401)
        messages = [r.getMessage() for r in captured.records]
        self.assertTrue(any("auth.login.fail" in m for m in messages))
        payload = json.loads(messages[-1])
        self.assertEqual(payload["event_type"], "auth.login.fail")
        self.assertEqual(payload["reason_code"], "invalid_credentials")
        self.assertIn("request_id", payload)
        self.assertNotIn("wrongpassword", json.dumps(payload))

    def test_register_validation_emits_event(self):
        with self.assertLogs("portfoliolab.security", level="INFO") as captured:
            resp = self.client.post(
                "/register",
                data={
                    "username": "",
                    "email": "",
                    "password": "",
                    "confirm_password": "",
                },
            )
        self.assertEqual(resp.status_code, 400)
        text = " ".join(r.getMessage() for r in captured.records)
        self.assertIn("auth.register.validation_fail", text)

    def test_trade_risk_ack_failure_logged(self):
        self.client.post(
            "/register",
            data={
                "username": "t1",
                "email": "t1@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
        )
        self.client.post(
            "/login",
            data={"email": "t1@example.com", "password": "password123"},
        )
        with self.assertLogs("portfoliolab.security", level="INFO") as captured:
            resp = self.client.post(
                "/trade",
                data={
                    "symbol": "AAPL",
                    "asset_type": "STOCK",
                    "side": "BUY",
                    "quantity": "1",
                    "price": "1",
                },
            )
        self.assertEqual(resp.status_code, 400)
        text = " ".join(r.getMessage() for r in captured.records)
        self.assertIn("trade.submit.validation_fail", text)
        self.assertIn("risk_ack_required", text)


if __name__ == "__main__":
    unittest.main()
