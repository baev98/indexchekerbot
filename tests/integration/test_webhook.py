import unittest

from fastapi.testclient import TestClient

from app.config import Settings
from app.webhook import create_webhook_app


class RecordingProcessor:
    def __init__(self):
        self.updates = []

    async def process(self, update):
        self.updates.append(update)


class WebhookTests(unittest.TestCase):
    def setUp(self):
        self.processor = RecordingProcessor()
        self.settings = Settings(
            database_url="postgresql+asyncpg://user:password@db.example.com/indexability",
            telegram_bot_token="123456:token-for-tests-only",
            telegram_webhook_secret="a" * 32,
            public_base_url="https://index-checker.example.com",
        )
        self.client = TestClient(create_webhook_app(self.settings, self.processor))

    def test_health_check_does_not_need_a_secret(self):
        response = self.client.get("/healthz")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_rejects_an_update_without_the_telegram_secret(self):
        response = self.client.post("/telegram/webhook", json={"update_id": 1})

        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.processor.updates, [])

    def test_rejects_an_update_with_the_wrong_telegram_secret(self):
        response = self.client.post(
            "/telegram/webhook",
            headers={"X-Telegram-Bot-Api-Secret-Token": "b" * 32},
            json={"update_id": 1},
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.processor.updates, [])

    def test_forwards_a_valid_update_to_the_processor(self):
        update = {
            "update_id": 1,
            "message": {
                "message_id": 1,
                "date": 0,
                "chat": {"id": 1, "type": "private"},
            },
        }
        response = self.client.post(
            "/telegram/webhook",
            headers={"X-Telegram-Bot-Api-Secret-Token": "a" * 32},
            json=update,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.processor.updates, [update])

    def test_rejects_invalid_json_without_calling_the_processor(self):
        response = self.client.post(
            "/telegram/webhook",
            headers={
                "Content-Type": "application/json",
                "X-Telegram-Bot-Api-Secret-Token": "a" * 32,
            },
            content="not json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.processor.updates, [])


if __name__ == "__main__":
    unittest.main()
