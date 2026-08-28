"""ASGI entry point used by Docker and Render."""

from app.application import create_application
from app.config import Settings

app = create_application(Settings())
