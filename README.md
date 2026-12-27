# PulseMetrics

A lean event-driven telemetry API built with **FastAPI**, **Pydantic**, and **MySQL** (`pymysql`) for product and data analytics portfolios.

## Features
- **Idempotent batch ingestion (`POST /events/batch`)**: Maps `external_user_id` to internal `users.id` and inserts events with `INSERT IGNORE` so retries never double-count.
- **Health check (`GET /health`)**: Verifies API and database connectivity.
- **Unordered funnel (`GET /analytics/funnel`)**: Unique users per step (`signup`, `activation`, `purchase`).
- **Ordered funnel (`GET /analytics/funnel/ordered`)**: First-touch chronological conversion (`step_1 <= step_2 <= step_3`) with optional `start_at` and `end_at` filters.
- **Weekly retention (`GET /analytics/retention/weekly`)**: Cohort retention curves by Monday-aligned `cohort_week`.

## Run Locally
```bash
uvicorn app.main:app --reload


### 2. What to Read Once (So You Can Talk About It)
* **Why `INSERT IGNORE`?** Retries from clients/networks won't create duplicate rows in `events`.
* **Why two funnels?** Raw counts check coverage; ordered first-touch checks whether users actually followed the sequence.
* **Why MySQL + `DictCursor`?** Parameterized `%s` queries keep SQL safe and return named columns instead of fragile index tuples.

### 3. Next Step After Saving `README.md`
* Push the folder to GitHub (double-check `.env` isn't committed), or if you want one last copy-pasteable file, I can give you a ready-to-run `test_smoke.py` script next.