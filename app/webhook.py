"""Minimal authenticated HTTP boundary for Telegram webhook updates."""

import hmac
import json
import logging
from collections.abc import Mapping
from typing import Any, Protocol

from fastapi import FastAPI, Header, HTTPException, Request, Response, status

from app.config import Settings

logger = logging.getLogger(__name__)


class UpdateProcessor(Protocol):
    async def process(self, update: Mapping[str, Any]) -> None: ...


def create_webhook_app(settings: Settings, processor: UpdateProcessor) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/healthz")
    async def health_check() -> dict[str, str]:
        return {"status": "ok"}

    @app.post(settings.webhook_path, status_code=status.HTTP_200_OK)
    async def receive_telegram_update(
        request: Request,
        telegram_secret: str | None = Header(
            default=None,
            alias="X-Telegram-Bot-Api-Secret-Token",
        ),
    ) -> Response:
        expected_secret = settings.telegram_webhook_secret.get_secret_value()
        if telegram_secret is None or not hmac.compare_digest(telegram_secret, expected_secret):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

        try:
            update = await request.json()
        except json.JSONDecodeError as error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid JSON",
            ) from error
        if not isinstance(update, dict):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid update")

        await processor.process(update)
        return Response(status_code=status.HTTP_200_OK)

    return app
