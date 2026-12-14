"""Tracing for /generate and every LLM call, with OpenTelemetry (F10).

Span tree of one /generate request:

    generate                  route: outcome, input length, result counts
      db.save_message         the learner's message
      profile_extraction      attempts, retries, ok
        llm.generate          one per attempt: model, tokens, status
      skills.normalize        current and target skills
      courses.load            course rows read
      path.build              path length, skills covered and missing
      db.save_message         the reply

`TRACING_EXPORTER` picks where finished spans go:
    log   (default) one log line per span; nothing leaves the process
    otlp  OTLP/HTTP to OTEL_EXPORTER_OTLP_ENDPOINT (Langfuse, Jaeger, ...);
          auth via OTEL_EXPORTER_OTLP_HEADERS
    none  no export; spans are no-ops unless request metrics are on

With REQUEST_METRICS on (default) a RequestMetricsProcessor (src/monitoring.py,
D47) also keeps one request_metric row per request, whatever the exporter.

Spans hold metadata only. TRACE_CONTENT=true adds the learner text, the
prompts and the replies, which can contain personal data: use it only with
synthetic input. Code that never calls init_tracing() (tests, eval scripts)
gets OpenTelemetry's no-op tracer, so the spans cost nothing there.
"""
import logging

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    SimpleSpanProcessor,
    SpanExporter,
    SpanExportResult,
)

from src.config import Config

logger = logging.getLogger("eduflex.trace")

TRACER_NAME = "eduflex"
EXPORTERS = ("log", "otlp", "none")

_initialised = False


def get_tracer():
    """Tracer for EduFlex spans (a no-op tracer until init_tracing() runs)."""
    return trace.get_tracer(TRACER_NAME)


def content_enabled():
    """True when spans may carry learner text, prompts and replies."""
    return Config.TRACE_CONTENT


def set_attrs(span, **attrs):
    """Set span attributes, skipping None (OpenTelemetry rejects None values)."""
    for key, value in attrs.items():
        if value is not None:
            span.set_attribute(key, value)


def set_content(span, key, text):
    """Attach text to the span only when TRACE_CONTENT is on."""
    if text is not None and content_enabled():
        span.set_attribute(key, text)


class LogSpanExporter(SpanExporter):
    """Writes each finished span as one log line: name, ids, duration, status, attributes."""

    def export(self, spans):
        for span in spans:
            ctx = span.get_span_context()
            parent = format(span.parent.span_id, "016x") if span.parent else "-"
            duration_ms = (span.end_time - span.start_time) / 1e6
            attrs = " ".join(f"{k}={v}" for k, v in span.attributes.items())
            logger.info(
                "span name=%s trace=%s span=%s parent=%s duration_ms=%.0f status=%s %s",
                span.name, format(ctx.trace_id, "032x"), format(ctx.span_id, "016x"),
                parent, duration_ms, span.status.status_code.name, attrs,
            )
        return SpanExportResult.SUCCESS

    def shutdown(self):
        pass


def init_tracing(exporter=None):
    """Install the tracer provider once per process; called by create_app().

    With gunicorn --preload this runs in the master before the fork. The log
    exporter has no thread; the OTLP batch processor restarts its export
    thread in each worker (OpenTelemetry registers an at-fork hook).
    """
    global _initialised
    if _initialised:
        return
    name = (exporter or Config.TRACING_EXPORTER).strip().lower()
    if name not in EXPORTERS:
        raise ValueError(f"Unknown TRACING_EXPORTER {name!r}; expected one of {EXPORTERS}")
    _initialised = True
    metrics = Config.REQUEST_METRICS
    if name == "none" and not metrics:
        return

    provider = TracerProvider(
        resource=Resource.create({"service.name": Config.OTEL_SERVICE_NAME}))
    if name == "log":
        provider.add_span_processor(SimpleSpanProcessor(LogSpanExporter()))
    elif name == "otlp":
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    if metrics:
        from src.monitoring import RequestMetricsProcessor
        provider.add_span_processor(RequestMetricsProcessor())
    trace.set_tracer_provider(provider)
    logger.info("Tracing on: exporter=%s content=%s request_metrics=%s", name, content_enabled(), metrics)
