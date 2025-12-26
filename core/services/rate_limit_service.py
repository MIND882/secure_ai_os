from datetime import datetime, timedelta, timezone
from psycopg2.extras import RealDictCursor

from core.services.db import get_connection


class RateLimitExceeded(Exception):
    """Raised when rate limit is exceeded."""
    pass


class RateLimitService:
    """
    Enforces per-project rate limits based on plan.
    """

    @staticmethod
    def _current_minute_window() -> datetime:
        now = datetime.now(timezone.utc)
        return now.replace(second=0, microsecond=0)

    @staticmethod
    def check_and_increment(*, org_id: int, project_id: int):
        """
        1. Load project + plan
        2. Check current minute usage
        3. Increment counter atomically
        4. Raise if limit exceeded
        """

        conn = get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:

                # --------------------------------------------------
                # 1️⃣ Fetch plan limits for this project
                # --------------------------------------------------
                cur.execute(
                    """
                    SELECT p.max_requests_per_minute
                    FROM projects pr
                    JOIN plans p ON pr.plan_id = p.id
                    WHERE pr.id = %s AND pr.org_id = %s AND pr.is_active = TRUE
                    """,
                    (project_id, org_id),
                )

                plan = cur.fetchone()
                if not plan:
                    raise RateLimitExceeded("Project or plan not found")

                limit_per_minute = plan["max_requests_per_minute"]

                # --------------------------------------------------
                # 2️⃣ Current window (minute)
                # --------------------------------------------------
                window_start = RateLimitService._current_minute_window()

                # --------------------------------------------------
                # 3️⃣ Upsert usage row (atomic)
                # --------------------------------------------------
                cur.execute(
                    """
                    INSERT INTO rate_limit_usage (
                        org_id,
                        project_id,
                        window_start,
                        request_count
                    )
                    VALUES (%s, %s, %s, 1)
                    ON CONFLICT (org_id, project_id, window_start)
                    DO UPDATE
                    SET request_count = rate_limit_usage.request_count + 1
                    RETURNING request_count
                    """,
                    (org_id, project_id, window_start),
                )

                current_count = cur.fetchone()["request_count"]

                conn.commit()

                # --------------------------------------------------
                # 4️⃣ Enforce limit
                # --------------------------------------------------
                if current_count > limit_per_minute:
                    raise RateLimitExceeded(
                        f"Rate limit exceeded: {current_count}/{limit_per_minute} per minute"
                    )

        finally:
            conn.close()
