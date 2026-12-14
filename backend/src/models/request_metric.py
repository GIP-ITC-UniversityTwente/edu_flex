from src import db


class RequestMetric(db.Model):
    """One row per path or skill request, for monitoring (D47).

    Written by `src.monitoring.RequestMetricsProcessor` when the request's root
    span ends: what happened (route, outcome, path status, follow-up category),
    how long it took and what the model used. No learner text and no user id:
    `history` only says whether the learner was logged in (anonymous, new,
    continued, failed). `trace_id` joins a row to `path_feedback` and traces.
    A new table: the app's database user owns no existing table (D18).
    """
    __tablename__ = 'request_metric'

    id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True)
    created_at = db.Column(db.DateTime, nullable=False, index=True)
    route = db.Column(db.String(40), nullable=False)
    outcome = db.Column(db.String(40), nullable=False)
    path_status = db.Column(db.String(40), nullable=True)
    path_length = db.Column(db.Integer, nullable=True)
    follow_up_category = db.Column(db.String(20), nullable=True)
    history = db.Column(db.String(20), nullable=True)
    duration_ms = db.Column(db.Integer, nullable=False)
    llm_calls = db.Column(db.Integer, nullable=False, default=0)
    llm_failed_calls = db.Column(db.Integer, nullable=False, default=0)
    llm_ms = db.Column(db.Integer, nullable=False, default=0)
    prompt_tokens = db.Column(db.Integer, nullable=False, default=0)
    completion_tokens = db.Column(db.Integer, nullable=False, default=0)
    trace_id = db.Column(db.String(32), nullable=True, index=True)
