import unittest
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.application import create_application
from app.config import Settings


class ApplicationTests(unittest.TestCase):
    def test_builds_a_health_checked_webhook_application(self):
        settings = Settings(
            database_url="postgresql+asyncpg://user:password@db.example.com/indexability",
            telegram_bot_token="123456:token-for-tests-only",
            telegram_webhook_secret="a" * 32,
            public_base_url="https://index-checker.example.com",
        )

        with (
            patch("app.application.Bot") as bot_class,
            patch("app.application.Dispatcher") as dispatcher_class,
        ):
            bot = MagicMock()
            dispatcher = MagicMock()
            bot_class.return_value = bot
            dispatcher_class.return_value = dispatcher

            app = create_application(settings)

        response = TestClient(app).get("/healthz")

        self.assertEqual(response.status_code, 200)
        bot_class.assert_called_once_with("123456:token-for-tests-only")
        dispatcher_class.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
