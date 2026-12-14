"""Monitoring summary (D47): request metrics and path feedback over the last days.

Reads `request_metric` (written by src/monitoring.py) and `path_feedback`
(D39). Computed in Python from the rows of the window, which stay small
(one row per request), so it works the same on PostgreSQL and SQLite.
"""
from collections import Counter
from datetime import datetime, timedelta, timezone

from src import db
from src.models.feedback import PathFeedback
from src.models.request_metric import RequestMetric

# Outcomes where the learner got no answer because something failed. Bad
# requests and unknown sessions are the caller's mistake, not failures.
FAILED_OUTCOMES = ("error", "profile_failed", "follow_up_check_failed")
MAX_DAYS = 90


def _percentile(values: list[float], q: float) -> float | None:
    """Nearest-rank percentile (q in 0..1); None for no values."""
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, -(-len(ordered) * q // 1))  # ceil(n * q), at least 1
    return ordered[int(rank) - 1]


def _stats(rows) -> dict:
    n = len(rows)
    failed = sum(r.outcome in FAILED_OUTCOMES for r in rows)
    model_rows = [r for r in rows if r.llm_calls]
    prompt = sum(r.prompt_tokens for r in rows)
    completion = sum(r.completion_tokens for r in rows)
    return {
        "requests": n,
        "failed": failed,
        "failed_share": round(failed / n, 4) if n else None,
        "duration_ms_p50": _percentile([r.duration_ms for r in rows], 0.5),
        "duration_ms_p95": _percentile([r.duration_ms for r in rows], 0.95),
        "llm_ms_p50": _percentile([r.llm_ms for r in model_rows], 0.5),
        "llm_ms_p95": _percentile([r.llm_ms for r in model_rows], 0.95),
        "llm_calls": sum(r.llm_calls for r in rows),
        "prompt_tokens": prompt,
        "completion_tokens": completion,
        "tokens_per_request": round((prompt + completion) / len(model_rows)) if model_rows else None,
    }


def summary(days: int = 7, now: datetime | None = None) -> dict:
    """Totals, per route, per day and feedback for the last `days` days (1..MAX_DAYS)."""
    days = max(1, min(int(days), MAX_DAYS))
    now = (now or datetime.now(timezone.utc)).replace(tzinfo=None)
    since = now - timedelta(days=days)
    rows = (RequestMetric.query.filter(RequestMetric.created_at >= since)
            .order_by(RequestMetric.created_at).all())

    by_route = {}
    for row in rows:
        by_route.setdefault(row.route, []).append(row)
    by_day = {}
    for row in rows:
        by_day.setdefault(row.created_at.date().isoformat(), []).append(row)

    feedback = (db.session.query(PathFeedback.rating, PathFeedback.reason)
                .filter(PathFeedback.created_at >= since).all())
    # Only replies record whether the learner was logged in (history kind)
    with_history = [r for r in rows if r.history is not None]
    logged_in = sum(r.history != "anonymous" for r in with_history)
    up = sum(rating > 0 for rating, _ in feedback)
    down = sum(rating < 0 for rating, _ in feedback)

    return {
        "window": {"days": days, "from": since.isoformat() + "Z", "to": now.isoformat() + "Z"},
        "totals": _stats(rows),
        "routes": {route: _stats(items) for route, items in sorted(by_route.items())},
        "daily": [{"date": day, **_stats(items)} for day, items in sorted(by_day.items())],
        "outcomes": dict(Counter(r.outcome for r in rows).most_common()),
        "path_status": dict(Counter(r.path_status for r in rows if r.path_status).most_common()),
        "follow_up": dict(Counter(r.follow_up_category for r in rows if r.follow_up_category).most_common()),
        "logged_in_share": round(logged_in / len(with_history), 4) if with_history else None,
        "feedback": {
            "up": up,
            "down": down,
            "down_share": round(down / (up + down), 4) if up + down else None,
            "with_reason": sum(bool(reason) for _, reason in feedback),
        },
    }
