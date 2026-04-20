# LinkedIn Outreach SaaS (`linkedin_outreach_saas`)

**Standalone Git repository** — LinkedIn-style campaign builder (sequences, limits, scheduling model) and JSON API. Not part of `linkedin_messaging` (unified inbox).

- **UI:** Light mode only (`color-scheme: light`, white/gray surfaces).
- **Stack:** FastAPI, Jinja2, httpx. No Node.js.

## Run

```bash
cd linkedin_outreach_saas
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python run.py
```

Open **http://127.0.0.1:8001** (runs beside the inbox on 8000).

## Config

See `.env.example` (`CAMPAIGN_DB_*`, `LINKEDIN_PROVIDER_*`).

## HTTP API

- `GET/POST /api/campaigns`, `GET/PATCH/DELETE /api/campaigns/{id}`

## Related

Unified inbox (DMs): separate repo / folder `linkedin_messaging`.
