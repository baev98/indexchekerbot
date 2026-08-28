import unittest

from pydantic import ValidationError

from app.config import Settings


class SettingsTests(unittest.TestCase):
    def test_accepts_required_production_settings(self):
        settings = Settings(
            database_url="postgresql+asyncpg://user:password@db.example.com/indexability?ssl=require",
            telegram_bot_token="123456:token-for-tests-only",
            telegram_webhook_secret="a" * 32,
            public_base_url="https://index-checker.example.com",
        )

        self.assertEqual(settings.public_base_url, "https://index-checker.example.com")
        self.assertEqual(settings.webhook_path, "/telegram/webhook")

    def test_converts_a_standard_neon_url_to_an_asyncpg_url(self):
        settings = Settings(
            database_url=(
                "postgresql://user:password@ep-example-pooler.eu-central-1.aws.neon.tech/"
                "neondb?sslmode=require&channel_binding=require"
            ),
            telegram_bot_token="123456:token-for-tests-only",
            telegram_webhook_secret="a" * 32,
            public_base_url="https://index-checker.example.com",
        )

        self.assertEqual(
            settings.database_url,
            (
                "postgresql+asyncpg://user:password@ep-example-pooler.eu-central-1.aws.neon.tech/"
                "neondb?ssl=require"
            ),
        )

    def test_rejects_a_non_postgres_database_url(self):
        with self.assertRaises(ValidationError):
            Settings(
                database_url="sqlite:///local.db",
                telegram_bot_token="123456:token-for-tests-only",
                telegram_webhook_secret="a" * 32,
                public_base_url="https://index-checker.example.com",
            )

    def test_rejects_a_short_webhook_secret(self):
        with self.assertRaises(ValidationError):
            Settings(
                database_url="postgresql+asyncpg://user:password@db.example.com/indexability",
                telegram_bot_token="123456:token-for-tests-only",
                telegram_webhook_secret="too-short",
                public_base_url="https://index-checker.example.com",
            )

    def test_rejects_a_non_https_public_url(self):
        with self.assertRaises(ValidationError):
            Settings(
                database_url="postgresql+asyncpg://user:password@db.example.com/indexability",
                telegram_bot_token="123456:token-for-tests-only",
                telegram_webhook_secret="a" * 32,
                public_base_url="http://index-checker.example.com",
            )

    def test_does_not_require_a_public_url_until_webhook_registration(self):
        settings = Settings(
            database_url="postgresql+asyncpg://user:password@db.example.com/indexability",
            telegram_bot_token="123456:token-for-tests-only",
            telegram_webhook_secret="a" * 32,
        )

        self.assertIsNone(settings.public_base_url)


if __name__ == "__main__":
    unittest.main()
