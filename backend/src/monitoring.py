"""Request metrics for monitoring (D47): one `request_metric` row per request.

The traces already measure everything (src/tracing.py); this span processor
keeps a small part of them in the database so they can be summarised later:

- each `llm.generate` span adds its duration, tokens and failure to its trace;
- when a request's root span ends (`generate`, `generate.refine`, or a lone
  `llm.generate` from the skill helpers), one row is written: route, outcome,
  path status and length, follow-up category, history kind, duration and the
  model totals, with the trace id. No learner text and no user id.

The row is written on its own connection and transaction, so the request's
session is never touched, and any failure is logged and ignored: monitoring
must never break a request. Installed by init_tracing() when REQUEST_METRICS
is on, whatever the exporter (also with TRACING_EXPORTER=none).
"""
import logging
import threading
from datetime import datetime, timezone

from opentelemetry.sdk.trace import SpanProcessor
from opentelemetry.trace import StatusCode

logger = logging.getLogger("eduflex.metrics")

# Root spans that are requests, and the route name they get
ROOT_ROUTES = {"generate": "generate", "generate.refine": "refine"}
LLM_SPAN = "llm.generate"


def _route(span) -> str | None:
    """The route a root span stands for, or None when it is not a request."""
    if span.name == "generate":
        return "generate.stream" if span.attributes.get("eduflex.stream") else "generate"
    if span.name in ROOT_ROUTES:
        return ROOT_ROUTES[span.name]
    if span.name == LLM_SPAN:
        try:
            from flask import has_request_context, request
        except ImportError:  # pragma: no cover
            return None
        if not has_request_context():
            return None
        return "skills.profile" if request.path.endswith("/profile/generate/skills") else "skills.course"
    return None


def _failed(span) -> bool:
    return span.status.status_code == StatusCode.ERROR


def build_row(span, llm: dict) -> dict | None:
    """The request_metric values for a finished root span, or None if it is not a request."""
    route = _route(span)
    if route is None:
        return None
    attrs = span.attributes
    outcome = attrs.get("eduflex.outcome") or ("error" if _failed(span) else "ok")
    return {
        "created_at": datetime.fromtimestamp(span.start_time / 1e9, tz=timezone.utc).replace(tzinfo=None),
        "route": route,
        "outcome": str(outcome)[:40],
        "path_status": attrs.get("eduflex.path_status"),
        "path_length": attrs.get("eduflex.path_length"),
        "follow_up_category": attrs.get("eduflex.follow_up_check"),
        "history": attrs.get("eduflex.history"),
        "duration_ms": round((span.end_time - span.start_time) / 1e6),
        "llm_calls": llm.get("calls", 0),
        "llm_failed_calls": llm.get("failed", 0),
        "llm_ms": round(llm.get("ms", 0.0)),
        "prompt_tokens": llm.get("prompt_tokens", 0),
        "completion_tokens": llm.get("completion_tokens", 0),
        "trace_id": format(span.get_span_context().trace_id, "032x"),
    }


class RequestMetricsProcessor(SpanProcessor):
    """Sums the model calls of each trace and writes one row per request (see module doc).

    `write` gets the row dict; the default writes it to `request_metric`.
    """

    def __init__(self, write=None):
        self._write = write or write_row
        self._llm = {}
        self._lock = threading.Lock()

    def on_end(self, span):
        try:
            trace_id = span.get_span_context().trace_id
            if span.name == LLM_SPAN:
                self._add_llm(trace_id, span)
            if span.parent is not None:
                return
            with self._lock:
                llm = self._llm.pop(trace_id, {})
            row = build_row(span, llm)
            if row is not None:
                self._write(row)
        except Exception as e:  # never break a request for monitoring
            logger.warning("Request metric not written: %s", e)

    def _add_llm(self, trace_id, span):
        attrs = span.attributes
        with self._lock:
            agg = self._llm.setdefault(trace_id, {"calls": 0, "failed": 0, "ms": 0.0,
                                                   "prompt_tokens": 0, "completion_tokens": 0})
            agg["calls"] += 1
            agg["failed"] += int(_failed(span))
            agg["ms"] += (span.end_time - span.start_time) / 1e6
            agg["prompt_tokens"] += int(attrs.get("gen_ai.usage.input_tokens") or 0)
            agg["completion_tokens"] += int(attrs.get("gen_ai.usage.output_tokens") or 0)

    def shutdown(self):
        pass

    def force_flush(self, timeout_millis=30000):
        return True


def write_row(row: dict) -> None:
    """Insert one request_metric row on its own connection (needs an app context)."""
    from flask import has_app_context

    from src import db
    from src.models.request_metric import RequestMetric
    if not has_app_context():
        logger.debug("No app context; request metric skipped")
        return
    with db.engine.begin() as conn:
        conn.execute(RequestMetric.__table__.insert().values(**row))
