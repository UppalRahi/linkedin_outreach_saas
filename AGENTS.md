# LinkedIn Outreach SaaS

- **Repository:** `linkedin_outreach_saas` — own repo; not inside `linkedin_messaging`.
- **UI:** Light (white) mode only; no dark theme.
- **Stack:** FastAPI, Jinja2, httpx. No Node.js.
- **Run:** `python -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python run.py`
- **Open:** http://127.0.0.1:8001
- **Config:** `.env` or `.env.local` (see `.env.example`).
- **Persistence:** In-memory by default; optional HTTP DB via `CAMPAIGN_DB_API_BASE_URL`.
