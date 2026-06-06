from datetime import UTC, datetime
from typing import Any

from app.database import execute_select_query


def find_high_priority_unresolved_24h() -> list[dict[str, Any]]:
    sql = """
    WITH dataset_reference AS (
        SELECT MAX(created_at) AS reference_time
        FROM tickets
    )
    SELECT
        t.ticket_id,
        t.created_at,
        t.category,
        t.priority,
        t.status,
        t.agent_id,
        t.issue_summary,
        ROUND(
            (julianday(d.reference_time) - julianday(t.created_at)) * 24,
            2
        ) AS age_hours
    FROM tickets t
    CROSS JOIN dataset_reference d
    WHERE t.priority IN ('High', 'Critical')
      AND t.status != 'Resolved'
      AND ((julianday(d.reference_time) - julianday(t.created_at)) * 24) > 24
    ORDER BY age_hours DESC
    LIMIT 100
    """

    return execute_select_query(sql)


def find_long_resolution_time() -> list[dict[str, Any]]:
    sql = """
    WITH category_avg AS (
        SELECT
            category,
            AVG(resolution_time_hrs) AS avg_resolution_time
        FROM tickets
        WHERE resolution_time_hrs IS NOT NULL
        GROUP BY category
    )
    SELECT
        t.ticket_id,
        t.created_at,
        t.category,
        t.priority,
        t.status,
        t.agent_id,
        t.resolution_time_hrs,
        ROUND(c.avg_resolution_time, 2) AS category_avg_resolution_time,
        t.issue_summary
    FROM tickets t
    JOIN category_avg c
      ON t.category = c.category
    WHERE t.resolution_time_hrs IS NOT NULL
      AND t.resolution_time_hrs > 2 * c.avg_resolution_time
    ORDER BY t.resolution_time_hrs DESC
    LIMIT 100
    """

    return execute_select_query(sql)


def find_slow_first_response() -> list[dict[str, Any]]:
    sql = """
    SELECT
        ticket_id,
        created_at,
        category,
        priority,
        status,
        agent_id,
        response_time_hrs,
        issue_summary
    FROM tickets
    WHERE response_time_hrs IS NOT NULL
      AND response_time_hrs > 4
    ORDER BY response_time_hrs DESC
    LIMIT 100
    """

    return execute_select_query(sql)


def detect_anomalies() -> dict[str, Any]:
    high_priority_unresolved = find_high_priority_unresolved_24h()
    long_resolution = find_long_resolution_time()
    slow_response = find_slow_first_response()

    return {
        "summary": {
            "high_priority_unresolved_24h": len(high_priority_unresolved),
            "long_resolution_time": len(long_resolution),
            "slow_first_response": len(slow_response),
            "generated_at": datetime.now(UTC).isoformat(),
        },
        "high_priority_unresolved_24h": high_priority_unresolved,
        "long_resolution_time": long_resolution,
        "slow_first_response": slow_response,
    }