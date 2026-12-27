from datetime import datetime

from fastapi import APIRouter, Query

from app.db import db_cursor

router = APIRouter(prefix="/analytics", tags=["analytics"])


def _pct(numerator: int, denominator: int) -> float:
    if denominator <= 0:
        return 0.0
    return round((numerator / denominator) * 100, 2)


@router.get("/funnel")
def get_funnel(
    step_1: str = Query(default="signup"),
    step_2: str = Query(default="activation"),
    step_3: str = Query(default="purchase"),
) -> dict:
    steps = [step_1.strip(), step_2.strip(), step_3.strip()]

    with db_cursor() as cur:
        cur.execute(
            """
            SELECT event_name, COUNT(DISTINCT user_id) AS users
            FROM events
            WHERE event_name IN (%s, %s, %s)
            GROUP BY event_name
            """,
            tuple(steps),
        )
        rows = cur.fetchall()

    counts = {row["event_name"]: int(row["users"]) for row in rows}
    u1 = counts.get(steps[0], 0)
    u2 = counts.get(steps[1], 0)
    u3 = counts.get(steps[2], 0)

    return {
        "mode": "unordered_distinct_users",
        "steps": [
            {
                "step": steps[0],
                "users": u1,
                "conversion_from_prev_pct": 100.0 if u1 else 0.0,
            },
            {"step": steps[1], "users": u2, "conversion_from_prev_pct": _pct(u2, u1)},
            {"step": steps[2], "users": u3, "conversion_from_prev_pct": _pct(u3, u2)},
        ],
        "overall_conversion_pct": _pct(u3, u1),
    }


@router.get("/funnel/ordered")
def get_ordered_funnel(
    step_1: str = Query(default="signup"),
    step_2: str = Query(default="activation"),
    step_3: str = Query(default="purchase"),
    start_at: datetime | None = Query(default=None),
    end_at: datetime | None = Query(default=None),
) -> dict:
    s1, s2, s3 = step_1.strip(), step_2.strip(), step_3.strip()

    time_filter = ""
    params: list = [s1, s2, s3, s1, s2, s3]
    if start_at is not None:
        time_filter += " AND occurred_at >= %s"
        params.append(start_at)
    if end_at is not None:
        time_filter += " AND occurred_at <= %s"
        params.append(end_at)

    sql = f"""
        WITH first_hits AS (
            SELECT
                user_id,
                MIN(CASE WHEN event_name = %s THEN occurred_at END) AS t1,
                MIN(CASE WHEN event_name = %s THEN occurred_at END) AS t2,
                MIN(CASE WHEN event_name = %s THEN occurred_at END) AS t3
            FROM events
            WHERE event_name IN (%s, %s, %s)
            {time_filter}
            GROUP BY user_id
        )
        SELECT
            COALESCE(SUM(CASE WHEN t1 IS NOT NULL THEN 1 ELSE 0 END), 0) AS u1,
            COALESCE(SUM(CASE WHEN t1 IS NOT NULL AND t2 IS NOT NULL AND t2 >= t1 THEN 1 ELSE 0 END), 0) AS u2,
            COALESCE(
                SUM(
                    CASE
                        WHEN t1 IS NOT NULL AND t2 IS NOT NULL AND t3 IS NOT NULL
                         AND t2 >= t1 AND t3 >= t2
                        THEN 1 ELSE 0
                    END
                ),
                0
            ) AS u3
        FROM first_hits
    """

    with db_cursor() as cur:
        cur.execute(sql, tuple(params))
        row = cur.fetchone() or {}

    u1 = int(row.get("u1", 0))
    u2 = int(row.get("u2", 0))
    u3 = int(row.get("u3", 0))

    return {
        "mode": "ordered_first_touch",
        "filters": {
            "start_at": start_at.isoformat() if start_at else None,
            "end_at": end_at.isoformat() if end_at else None,
        },
        "steps": [
            {"step": s1, "users": u1, "conversion_from_prev_pct": 100.0 if u1 else 0.0},
            {"step": s2, "users": u2, "conversion_from_prev_pct": _pct(u2, u1)},
            {"step": s3, "users": u3, "conversion_from_prev_pct": _pct(u3, u2)},
        ],
        "overall_conversion_pct": _pct(u3, u1),
    }


@router.get("/retention/weekly")
def get_weekly_retention(weeks: int = Query(default=4, ge=1, le=12)) -> dict:

    sql = """
    WITH user_events AS (
            SELECT DISTINCT
                user_id,
                DATE_SUB(DATE(occurred_at), INTERVAL WEEKDAY(occurred_at) DAY) AS event_week
            FROM events
        ),
        cohorts AS (
            SELECT
                user_id,
                MIN(event_week) AS cohort_week
            FROM user_events
            GROUP BY user_id
        ),
        activity AS (
            SELECT
                c.cohort_week,
                TIMESTAMPDIFF(WEEK, c.cohort_week, u.event_week) AS week_offset,
                COUNT(DISTINCT u.user_id) AS active_users
            FROM cohorts c
            JOIN user_events u
              ON u.user_id = c.user_id
            WHERE TIMESTAMPDIFF(WEEK, c.cohort_week, u.event_week) BETWEEN 0 AND %s
            GROUP BY c.cohort_week, week_offset
        ),
        cohort_sizes AS (
            SELECT
                cohort_week,
                COUNT(*) AS cohort_users
            FROM cohorts
            GROUP BY cohort_week
        )
        SELECT
            cs.cohort_week,
            cs.cohort_users,
            a.week_offset,
            COALESCE(a.active_users, 0) AS active_users
        FROM cohort_sizes cs
        LEFT JOIN activity a
          ON a.cohort_week = cs.cohort_week
        ORDER BY cs.cohort_week DESC, a.week_offset ASC
    """

    with db_cursor() as cur:
        cur.execute(sql, (weeks,))
        rows = cur.fetchall()

    grouped: dict[str, dict] = {}
    for row in rows:
        cohort_key = str(row["cohort_week"])
        cohort_size = int(row["cohort_users"])
        if cohort_key not in grouped:
            grouped[cohort_key] = {
                "cohort_week": cohort_key,
                "cohort_users": cohort_size,
                "retention": [],
            }
        if row["week_offset"] is not None:
            offset = int(row["week_offset"])
            active = int(row["active_users"])
            grouped[cohort_key]["retention"].append(
                {
                    "week_offset": offset,
                    "active_users": active,
                    "retention_pct": _pct(active, cohort_size),
                }
            )

    return {"weeks_window": weeks, "cohorts": list(grouped.values())}
