import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from app.bot.processor import AiogramUpdateProcessor


class AiogramUpdateProcessorTests(unittest.IsolatedAsyncioTestCase):
    async def test_parses_the_update_with_the_bot_context_and_feeds_dispatcher(self):
        bot = MagicMock()
        dispatcher = MagicMock()
        dispatcher.feed_update = AsyncMock()
        parsed_update = MagicMock()
        payload = {"update_id": 123}

        with patch(
            "app.bot.processor.Update.model_validate",
            return_value=parsed_update,
        ) as parse_update:
            processor = AiogramUpdateProcessor(bot=bot, dispatcher=dispatcher)
            await processor.process(payload)

        parse_update.assert_called_once_with(payload, context={"bot": bot})
        dispatcher.feed_update.assert_awaited_once_with(bot, parsed_update)


if __name__ == "__main__":
    unittest.main()
