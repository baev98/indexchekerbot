"""Production application factory."""

from aiogram import Bot, Dispatcher
from fastapi import FastAPI

from app.bot.processor import AiogramUpdateProcessor
from app.config import Settings
from app.webhook import create_webhook_app


def create_application(settings: Settings) -> FastAPI:
    bot = Bot(settings.telegram_bot_token.get_secret_value())
    dispatcher = Dispatcher()
    processor = AiogramUpdateProcessor(bot=bot, dispatcher=dispatcher)
    return create_webhook_app(settings=settings, processor=processor)
