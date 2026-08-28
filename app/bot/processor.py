"""Adapter between the HTTP webhook and aiogram's update dispatcher."""

from collections.abc import Mapping
from typing import Any

from aiogram import Bot, Dispatcher
from aiogram.types import Update


class AiogramUpdateProcessor:
    def __init__(self, bot: Bot, dispatcher: Dispatcher) -> None:
        self._bot = bot
        self._dispatcher = dispatcher

    async def process(self, update: Mapping[str, Any]) -> None:
        parsed_update = Update.model_validate(update, context={"bot": self._bot})
        await self._dispatcher.feed_update(self._bot, parsed_update)
