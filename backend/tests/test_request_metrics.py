"""Request metrics for monitoring (D47): the span processor, the row writer,
the summary and the admin route. Local tracer providers (the global one is
left alone), an in-memory SQLite database; no network, no models."""
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from flask import Flask
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.trace import Status, StatusCode
from sqlalchemy import text

from src import db, tracing
from src.models.request_metric import RequestMetric
from src.monitoring import RequestMetricsProcessor, write_row
from src.store import metrics as metrics_store


def tracer_with(rows, write=None):
    provider = TracerProvider()
    provider.add_span_processor(RequestMetricsProcessor(write or rows.append))
    return provider.get_tracer("test")


def llm_call(tracer, prompt_tokens, completion_tokens, failed=False):
    with tracer.start_as_current_span("llm.generate") as span:
        span.set_attribute("gen_ai.usage.input_tokens", prompt_tokens)
        span.set_attribute("gen_ai.usage.output_tokens", completion_tokens)
        if failed:
            span.set_status(Status(StatusCode.ERROR, "timeout"))


class ProcessorTests(unittest.TestCase):
    def test_one_row_per_request_with_model_totals(self):
        rows = []
        tracer = tracer_with(rows)
        with tracer.start_as_current_span("generate") as root:
            llm_call(tracer, 400, 20)  # follow-up check
            with tracer.start_as_current_span("profile_extraction"):
                llm_call(tracer, 0, 0, failed=True)
                llm_call(tracer, 800, 150)
            root.set_attributes({"eduflex.outcome": "ok", "eduflex.path_status": "ok", "eduflex.path_length": 3,
                                 "eduflex.follow_up_check": "change", "eduflex.history": "continued"})
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual({k: row[k] for k in ("route", "outcome", "path_status", "path_length", "follow_up_category",
                                              "history", "llm_calls", "llm_failed_calls", "prompt_tokens",
                                              "completion_tokens")},
                         {"route": "generate", "outcome": "ok", "path_status": "ok", "path_length": 3,
                          "follow_up_category": "change", "history": "continued", "llm_calls": 3,
                          "llm_failed_calls": 1, "prompt_tokens": 1200, "completion_tokens": 170})
        self.assertEqual(row["trace_id"], format(root.get_span_context().trace_id, "032x"))
        self.assertGreaterEqual(row["duration_ms"], row["llm_ms"])
        self.assertIsInstance(row["created_at"], datetime)
        self.assertIsNone(row["created_at"].tzinfo)

    def test_routes_and_outcomes(self):
        rows = []
        tracer = tracer_with(rows)
        with tracer.start_as_current_span("generate", attributes={"eduflex.stream": True}):
            pass
        with tracer.start_as_current_span("generate.refine") as span:
            span.set_status(Status(StatusCode.ERROR, "boom"))  # no outcome attribute: from the status
        self.assertEqual([(r["route"], r["outcome"], r["llm_calls"]) for r in rows],
                         [("generate.stream", "ok", 0), ("refine", "error", 0)])

    def test_skill_helpers_are_a_lone_model_call_in_a_request(self):
        rows = []
        tracer = tracer_with(rows)
        app = Flask(__name__)
        for path, route in (("/api/profile/generate/skills", "skills.profile"), ("/api/generate/skills", "skills.course")):
            with app.test_request_context(path, method="POST"):
                llm_call(tracer, 300, 40)
        llm_call(tracer, 1, 1)  # outside a request (a script): not a request, no row
        self.assertEqual([(r["route"], r["llm_calls"], r["prompt_tokens"]) for r in rows],
                         [("skills.profile", 1, 300), ("skills.course", 1, 300)])

    def test_other_root_spans_write_nothing(self):
        rows = []
        tracer = tracer_with(rows)
        with tracer.start_as_current_span("warmup"):
            llm_call(tracer, 5, 5)
        self.assertEqual(rows, [])

    def test_a_failing_writer_never_breaks_the_request(self):
        def broken(row):
            raise RuntimeError("table missing")
        tracer = tracer_with([], write=broken)
        with self.assertLogs("eduflex.metrics", level="WARNING"):
            with tracer.start_as_current_span("generate"):
                pass

    def test_init_tracing_installs_it_even_without_export(self):
        installed = []
        with patch.object(tracing, "_initialised", False), \
                patch.object(tracing.Config, "REQUEST_METRICS", True), \
                patch.object(tracing.trace, "set_tracer_provider", installed.append):
            tracing.init_tracing("none")
        self.assertEqual(len(installed), 1)
        processors = installed[0]._active_span_processor._span_processors
        self.assertEqual([type(p).__name__ for p in processors], ["RequestMetricsProcessor"])

    def test_init_tracing_installs_nothing_with_no_export_and_no_metrics(self):
        installed = []
        with patch.object(tracing, "_initialised", False), \
                patch.object(tracing.Config, "REQUEST_METRICS", False), \
                patch.object(tracing.trace, "set_tracer_provider", installed.append):
            tracing.init_tracing("none")
        self.assertEqual(installed, [])


NOW = datetime(2026, 12, 14, 12, 0)


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite://"
        db.init_app(self.app)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.metadata.create_all(db.engine, tables=[RequestMetric.__table__])
        # path_feedback uses a PostgreSQL array; the summary reads only these columns
        db.session.execute(text("CREATE TABLE path_feedback (id VARCHAR(32) PRIMARY KEY, rating SMALLINT, "
                                "reason TEXT, created_at DATETIME)"))
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        self.ctx.pop()

    def row(self, hours_ago, **values):
        base = {"created_at": NOW - timedelta(hours=hours_ago), "route": "generate", "outcome": "ok",
                "duration_ms": 1000, "llm_calls": 1, "llm_failed_calls": 0, "llm_ms": 800,
                "prompt_tokens": 500, "completion_tokens": 100}
        write_row({**base, **values})

    def test_write_row_uses_its_own_connection(self):
        self.row(1, trace_id="a" * 32)
        self.assertEqual(RequestMetric.query.one().trace_id, "a" * 32)

    def test_write_row_without_app_context_is_skipped(self):
        self.ctx.pop()
        try:
            write_row({"route": "generate"})  # no error
        finally:
            self.ctx.push()

    def test_summary(self):
        self.row(1, duration_ms=1000, path_status="ok", history="anonymous")
        self.row(2, duration_ms=3000, path_status="no_change", follow_up_category="no_change", history="continued",
                 llm_calls=1, prompt_tokens=400, completion_tokens=20)
        self.row(3, duration_ms=9000, outcome="profile_failed", llm_failed_calls=3, llm_calls=3)
        self.row(4, route="skills.course", duration_ms=2000, outcome="ok")
        self.row(5, outcome="bad_request", duration_ms=5, llm_calls=0, llm_ms=0, prompt_tokens=0, completion_tokens=0)
        self.row(24 * 8, duration_ms=99999)  # outside the 7-day window
        db.session.execute(text("INSERT INTO path_feedback VALUES ('1', -1, 'too hard', :t), ('2', 1, NULL, :t), "
                                "('3', 1, NULL, :t), ('4', -1, NULL, :old)"),
                           {"t": NOW - timedelta(hours=1), "old": NOW - timedelta(days=30)})
        db.session.commit()

        got = metrics_store.summary(7, now=NOW)
        totals = got["totals"]
        self.assertEqual((totals["requests"], totals["failed"], totals["failed_share"]), (5, 1, 0.2))
        self.assertEqual((totals["duration_ms_p50"], totals["duration_ms_p95"]), (2000, 9000))
        self.assertEqual(totals["prompt_tokens"], 500 + 400 + 500 + 500)
        self.assertEqual(totals["tokens_per_request"], round((1900 + 320) / 4))  # rows with model calls
        self.assertEqual(set(got["routes"]), {"generate", "skills.course"})
        self.assertEqual(got["routes"]["generate"]["requests"], 4)
        self.assertEqual(got["outcomes"], {"ok": 3, "profile_failed": 1, "bad_request": 1})
        self.assertEqual(got["path_status"], {"ok": 1, "no_change": 1})
        self.assertEqual(got["follow_up"], {"no_change": 1})
        self.assertEqual(got["logged_in_share"], 0.5)
        self.assertEqual(got["feedback"], {"up": 2, "down": 1, "down_share": round(1 / 3, 4), "with_reason": 1})
        self.assertEqual([d["date"] for d in got["daily"]], ["2026-12-14"])

    def test_empty_summary(self):
        got = metrics_store.summary(1, now=NOW)
        self.assertEqual(got["totals"]["requests"], 0)
        self.assertIsNone(got["totals"]["failed_share"])
        self.assertIsNone(got["feedback"]["down_share"])
        self.assertEqual(got["daily"], [])


class RouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src import create_app
        with patch.object(tracing, "_initialised", True), patch("src.agent.embeddings.warm_up"):
            cls.app = create_app(random_keys_if_missing=True)
        cls.app.config["JWT_TOKEN_LOCATION"] = ["headers"]
        with cls.app.app_context():
            from flask_jwt_extended import create_access_token
            cls.auth = {"Authorization": f"Bearer {create_access_token(identity='u1')}"}

    def get(self, url, headers=None, admin=True):
        with patch("src.api.v1.routes.is_admin", return_value=admin), \
                patch("src.api.v1.routes.metrics_store.summary", return_value={"totals": {}}) as summary:
            response = self.app.test_client().get(url, headers=headers)
        return response.status_code, response.get_json(), summary

    def test_admin_gets_the_summary(self):
        status, body, summary = self.get("/api/admin/metrics?days=30", self.auth)
        self.assertEqual((status, body), (200, {"totals": {}}))
        summary.assert_called_once_with(30)

    def test_default_window_is_seven_days(self):
        _, _, summary = self.get("/api/admin/metrics", self.auth)
        summary.assert_called_once_with(7)

    def test_others_are_refused(self):
        self.assertEqual(self.get("/api/admin/metrics", self.auth, admin=False)[0], 403)
        self.assertEqual(self.get("/api/admin/metrics")[0], 401)

    def test_bad_window(self):
        for days in ("0", "91", "x", "-1", "7.5"):
            with self.subTest(days):
                self.assertEqual(self.get(f"/api/admin/metrics?days={days}", self.auth)[0], 400)


if __name__ == "__main__":
    unittest.main()
