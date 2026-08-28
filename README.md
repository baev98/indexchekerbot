# LonchIndexChecker

Telegram bot for scheduled technical Google-indexability checks.

## Privacy

The public repository contains no project URLs, Telegram chat identifiers, reports, CSV files, tokens, database credentials, or production logs. Runtime data is stored in PostgreSQL and reports are delivered directly to Telegram.

## Local setup

Requires Python 3.12 and PostgreSQL.

```bash
python -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
cp .env.example .env
.venv/bin/python -m uvicorn app.main:app --reload
```

Keep `.env` private. Configure all production values as Render and GitHub Secrets.

## Required environment variables

- `DATABASE_URL`: standard Neon PostgreSQL connection string (starts with `postgresql://`).
- `TELEGRAM_BOT_TOKEN`: BotFather token.
- `TELEGRAM_WEBHOOK_SECRET`: a random secret, minimum 32 characters.
- `PUBLIC_BASE_URL`: Render HTTPS URL, without a trailing slash. Add it after the first deploy.

## Quality gates

```bash
.venv/bin/python -m ruff check .
.venv/bin/python -m pytest -q
```
