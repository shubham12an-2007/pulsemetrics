# PulseMetrics

Event-driven product telemetry API and SQL analytics engine built for **Product Analyst** and **Data Analyst** workflows.

## Planned Architecture
- **Ingestion API (FastAPI):** Idempotent event ingestion (`POST /events`), user/experiment metadata, and health checks.
- **Storage (MySQL):** Normalized relational schema for users, events, and experiment assignments.
- **Analytics Layer:** SQL queries and endpoints for funnels, DAU/WAU/MAU stickiness, and N-day cohort retention.

## Project Status
- [x] Repo & folder scaffolding
- [ ] Database schema & seed data (`sql/`)
- [ ] DB connection & config (`app/config.py`, `app/db.py`)
- [ ] Ingestion & CRUD endpoints (`app/routers/events.py`)
- [ ] Analytics queries & metrics endpoints (`app/routers/metrics.py`)
- [ ] Tests & BI export

## Local Setup (Draft)
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload