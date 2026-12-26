import json

from fastapi import APIRouter

from app.db import db_cursor
from app.schemas import EventBatchIn, IngestResponse

router = APIRouter(prefix="/events", tags=["events"])


@router.post("/batch", response_model=IngestResponse)
def ingest_events(payload: EventBatchIn) -> IngestResponse:
    inserted = 0
    duplicates_ignored = 0

    with db_cursor() as cur:
        for event in payload.events:
            # 1. Ensure user exists in `users` and grab its internal `id`.
            cur.execute(
                """
                INSERT IGNORE INTO users (external_user_id)
                VALUES (%s)
                """,
                (event.external_user_id,),
            )
            cur.execute(
                """
                SELECT id
                FROM users
                WHERE external_user_id = %s
                """,
                (event.external_user_id,),
            )
            user_row = cur.fetchone()
            if not user_row:
                raise RuntimeError(f"Could not resolve user {event.external_user_id}")

            user_id = user_row["id"]

            # 2. Insert event idempotently using `user_id`.
            affected = cur.execute(
                """
                INSERT IGNORE INTO events (
                    event_id,
                    user_id,
                    event_name,
                    properties_json,
                    occurred_at
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    event.event_id,
                    user_id,
                    event.event_name,
                    json.dumps(event.properties),
                    event.occurred_at,
                ),
            )

            if affected == 1:
                inserted += 1
            else:
                duplicates_ignored += 1

    return IngestResponse(
        received=len(payload.events),
        inserted=inserted,
        duplicates_ignored=duplicates_ignored,
    )
