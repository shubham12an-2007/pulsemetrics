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
            SELECT event_name, COUNT(DISTINCT external_user_id) AS users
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
