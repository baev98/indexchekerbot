# LonchIndexChecker — architecture baseline

## Product boundary

LonchIndexChecker is a Telegram bot that reports the technical conditions for Google indexing. It does not claim whether Google has actually indexed a URL.

The primary flow is a scheduled daily **Quick Check**. A **Full Check** is started manually, chiefly from a `NOT INDEXABLE` or `PARTIALLY INDEXABLE` report.

## Operating model without a permanent crawler server

```text
Telegram user
  -> webhook service (commands, buttons, settings)
  -> Neon PostgreSQL (projects, settings, queued jobs, current check data)

GitHub Actions dispatcher (every 5 minutes)
  -> selects reports/jobs due in each chat timezone
  -> crawler + verdict engine
  -> Telegram report / CSV
  -> Neon PostgreSQL
```

The dispatcher schedule is only a technical heartbeat. Each chat's `daily_report_time` and IANA timezone in PostgreSQL control when a report is actually sent. A delayed GitHub runner may delay a report; it must never result in duplicate reports.

The webhook is deliberately thin: it validates Telegram updates, persists commands/settings, and acknowledges the user. Expensive checks are always queued.

## Privacy and public repository rules

The public repository contains source code, migrations, tests, Docker configuration, and documentation only.

It must never contain:

- bot tokens, database URLs, webhook secrets, or environment files;
- project URLs, domains, chat IDs, Telegram usernames, reports, CSV files, or crawler responses;
- production logs, test fixtures copied from a user's site, or GitHub Actions artifacts with results.

Production values are supplied only as provider secrets/environment variables. Logs use a check ID and a redacted/hashed project reference; reports are sent directly to Telegram and are not uploaded as CI artifacts.

## Components

- `bot`: aiogram handlers, keyboards, state machine, localization.
- `webhook`: ASGI endpoint that authenticates Telegram's secret header and routes updates to `bot`.
- `domain`: typed models for projects, checks, issues, verdicts, and settings.
- `repositories`: SQLAlchemy repositories; business logic does not depend on PostgreSQL-specific calls.
- `scheduler`: determines due daily reports and claims queued jobs transactionally.
- `crawler`: SSRF-safe HTTP client, DNS/TLS/redirect checks, HTML analysis, robots, sitemap, Googlebot comparison, and bounded rendering adapter.
- `verdict`: pure, tested rules that turn normalized facts into an explainable status.
- `reporting`: Telegram message builders and in-memory CSV generation.

## Data model

`chats`
: Telegram chat identity and timestamps.

`projects`
: A site owned by a chat: display name, normalized public origin, domain, enabled flag, and timestamps. The same domain may exist in multiple chats.

`chat_settings`
: Daily-report enabled flag, local report time, IANA timezone, and a delivery idempotency marker.

`checks`
: Operational record only: project, mode, lifecycle status, timestamps, counters, summary verdict, and error classification. It is retained only as needed to prevent duplicate work, show current progress, and build a completion report.

`check_issues`
: Current/active issue details for a check, including URL, rule/directive, HTTP status, source, severity, and explanation. It is deleted by retention policy; it is not a user-facing historical archive.

`jobs`
: Queued manual checks and due daily-report batches, with idempotency key, requested time, claim/lease data, cancellation state, and attempt count.

## Safety invariants

- Accept only `http` and `https` URLs with a public DNS destination.
- Resolve and validate every redirect target before connecting; reject loopback, private, link-local, multicast, reserved, and cloud metadata ranges.
- Enforce response-size, redirect, sitemap-depth, request-rate, concurrency, and total-duration limits from one configuration module.
- Do not submit credentials, execute site JavaScript by default, or trust an unverified Googlebot IP identity.
- Never expose stack traces, internal addresses, tokens, or database errors to Telegram users.
- A Full Check can be cancelled and only one can run per project at a time.

## Initial delivery sequence

1. Foundation: configuration, localization, PostgreSQL migrations, repositories, safe URL normalization/SSRF guard, and tests.
2. Telegram project management and queued job UX.
3. Quick Check and verdict engine.
4. Sitemap analysis, CSV output, Googlebot comparison, and Full Check orchestration.
5. Scheduler, webhook deployment configuration, Docker, CI, and production hardening.

Every component is written test-first. Pure crawler parsers and verdict rules receive unit tests; repositories and webhook flows receive integration tests; Telegram's critical add/check/settings journeys are covered by end-to-end update fixtures.
