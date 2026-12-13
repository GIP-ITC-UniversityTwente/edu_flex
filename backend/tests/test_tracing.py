"""Tests for tracing (src/tracing.py, F10): span tree of /generate, LLM span
attributes, the TRACE_CONTENT switch and the log exporter. In-memory span
exporter; fake LLM, database and path builder; no network, no models."""
import json
import unittest
from unittest.mock import MagicMock, patch

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import StatusCode

from src import tracing
from src.agent.llm_client import LLMClient, LLMError
from src.agent.tools.profile_pipeline import ProfilePipeline
from src.config import Config

EXPORTER = InMemorySpanExporter()
LEARNER_TEXT = "I am a surveyor in Enschede and want to become a GIS analyst"
VALID = json.dumps({
    "title": "T", "description": "D",
    "current_profile": {"skills": ["Surveying"]},
    "future_profile": {"target_job": "GIS Analyst", "skills": ["GIS", "Python"]},
})


def setUpModule():
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(EXPORTER))
    trace.set_tracer_provider(provider)
    tracing._initialised = True  # create_app() must not install its own provider


class ScriptedLLM(LLMClient):
    """Real LLMClient.generate (so the span code runs) over scripted backend replies."""

    provider = "fake"

    def __init__(self, *replies):
        super().__init__("fake-model")
        self.replies = list(replies)

    def _generate(self, prompt, temperature):
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply, {"prompt_tokens": 100, "completion_tokens": 20}


def spans_by_name():
    out = {}
    for span in EXPORTER.get_finished_spans():
        out.setdefault(span.name, []).append(span)
    return out


def all_attribute_text():
    return " ".join(str(v) for s in EXPORTER.get_finished_spans() for v in s.attributes.values())


class LLMSpanTests(unittest.TestCase):
    def setUp(self):
        EXPORTER.clear()

    def test_llm_span_has_model_and_tokens_but_no_text(self):
        ScriptedLLM("reply text").generate("prompt with " + LEARNER_TEXT)
        (span,) = EXPORTER.get_finished_spans()
        self.assertEqual(span.name, "llm.generate")
        self.assertEqual(span.attributes["gen_ai.request.model"], "fake-model")
        self.assertEqual(span.attributes["gen_ai.system"], "fake")
        self.assertEqual(span.attributes["gen_ai.usage.input_tokens"], 100)
        self.assertEqual(span.attributes["gen_ai.usage.output_tokens"], 20)
        self.assertFalse(span.attributes["eduflex.reply_empty"])
        self.assertNotIn("gen_ai.prompt", span.attributes)
        self.assertNotIn("gen_ai.completion", span.attributes)
        self.assertNotIn("Enschede", all_attribute_text())

    def test_trace_content_adds_prompt_and_reply(self):
        with patch.object(Config, "TRACE_CONTENT", True):
            ScriptedLLM("reply text").generate("the prompt")
        (span,) = EXPORTER.get_finished_spans()
        self.assertEqual(span.attributes["gen_ai.prompt"], "the prompt")
        self.assertEqual(span.attributes["gen_ai.completion"], "reply text")

    def test_failed_call_marks_span_as_error(self):
        with self.assertRaises(LLMError):
            ScriptedLLM(LLMError("LLM request timed out")).generate("p")
        (span,) = EXPORTER.get_finished_spans()
        self.assertEqual(span.status.status_code, StatusCode.ERROR)
        self.assertEqual(span.events[0].name, "exception")
        self.assertNotIn("gen_ai.usage.input_tokens", span.attributes)

    def test_empty_reply_is_flagged(self):
        ScriptedLLM(None).generate("p")
        (span,) = EXPORTER.get_finished_spans()
        self.assertTrue(span.attributes["eduflex.reply_empty"])


class ProfileSpanTests(unittest.TestCase):
    def setUp(self):
        EXPORTER.clear()

    def test_retry_gives_two_llm_children(self):
        profile = ProfilePipeline(ScriptedLLM("not json", VALID)).run(LEARNER_TEXT)
        self.assertIsNotNone(profile)
        spans = spans_by_name()
        (parent,) = spans["profile_extraction"]
        self.assertEqual(len(spans["llm.generate"]), 2)
        for child in spans["llm.generate"]:
            self.assertEqual(child.parent.span_id, parent.context.span_id)
        self.assertEqual(parent.attributes["eduflex.attempts"], 2)
        self.assertEqual(parent.attributes["eduflex.retries"], 1)
        self.assertTrue(parent.attributes["eduflex.ok"])

    def test_all_attempts_failing_marks_error(self):
        profile = ProfilePipeline(ScriptedLLM("x", "y", "z")).run(LEARNER_TEXT)
        self.assertIsNone(profile)
        (parent,) = spans_by_name()["profile_extraction"]
        self.assertFalse(parent.attributes["eduflex.ok"])
        self.assertEqual(parent.attributes["eduflex.attempts"], 3)
        self.assertEqual(parent.status.status_code, StatusCode.ERROR)


class GenerateRouteSpanTests(unittest.TestCase):
    """The /generate route with its database, LLM and path builder replaced."""

    @classmethod
    def setUpClass(cls):
        from src import create_app
        with patch("src.agent.embeddings.warm_up"):
            cls.app = create_app(random_keys_if_missing=True)

    def setUp(self):
        EXPORTER.clear()

    def post(self, llm, body=None):
        course = MagicMock()
        course.to_dict.return_value = {"title": "Intro to GIS"}
        normalizer = MagicMock()
        normalizer.normalize_list.side_effect = lambda skills: list(skills)
        path = ([{"title": "Intro to GIS"}], {"skills_covered": ["GIS"], "skills_missing": ["Python"]})
        with patch("src.api.v1.routes.db") as db, \
                patch("src.api.v1.routes.Course") as course_model, \
                patch("src.agent.course_vectors.ordered_courses_sql",
                      return_value=[{"title": "Intro to GIS"}] * 2), \
                patch("src.agent.course_levels.stored_course_ranks", return_value={}), \
                patch("src.agent.course_vectors.best_similarity_sql", return_value=0.9), \
                patch("src.api.v1.routes.get_llm_client", return_value=llm), \
                patch("src.agent.tools.path_tools.SkillNormalizer", return_value=normalizer), \
                patch("src.agent.tools.path_tools.build_trajectory", return_value=path):
            course_model.query.order_by.return_value.all.return_value = [course, course]
            response = self.app.test_client().post(
                "/api/generate", json=body if body is not None else {"description": LEARNER_TEXT})
        return response, db

    def test_success_span_tree_and_unchanged_response(self):
        response, db = self.post(ScriptedLLM(VALID))
        self.assertEqual(response.status_code, 200)
        body = response.get_json()
        self.assertEqual(body["target_skills"], ["GIS", "Python"])
        self.assertEqual(body["skills_missing"], ["Python"])
        db.session.commit.assert_not_called()  # anonymous: not stored (D30)
        self.assertIsNone(body["session_id"])

        spans = spans_by_name()
        (root,) = spans["generate"]
        self.assertIsNone(root.parent)
        children = {s.name for s in EXPORTER.get_finished_spans()
                    if s.parent and s.parent.span_id == root.context.span_id}
        self.assertEqual(children, {"profile_extraction",
                                    "skills.normalize", "courses.load", "courses.levels", "path.fit",
                                    "path.build"})
        self.assertFalse(spans["path.fit"][0].attributes["eduflex.outside_catalogue"])
        self.assertEqual(spans["path.fit"][0].attributes["eduflex.fit_best_similarity"], 0.9)
        self.assertEqual(spans["llm.generate"][0].parent.span_id,
                         spans["profile_extraction"][0].context.span_id)
        self.assertEqual(root.attributes["eduflex.outcome"], "ok")
        self.assertEqual(root.attributes["eduflex.history"], "anonymous")
        self.assertEqual(root.attributes["eduflex.path_status"], "ok")
        self.assertEqual(body["status"], "ok")
        self.assertEqual(root.attributes["eduflex.input_chars"], len(LEARNER_TEXT))
        self.assertEqual(spans["courses.load"][0].attributes["eduflex.courses"], 2)
        self.assertEqual(spans["path.build"][0].attributes["eduflex.skills_missing"], 1)
        # One trace for the whole request
        self.assertEqual(len({s.context.trace_id for s in EXPORTER.get_finished_spans()}), 1)
        self.assertNotIn("Enschede", all_attribute_text())

    def test_course_levels_demote_moves_far_courses_back(self):
        reply = json.dumps(dict(json.loads(VALID), level="beginner"))
        offered = [{"id": 1, "title": "Advanced SAR"}, {"id": 2, "title": "Intro to GIS"}]
        path = ([{"title": "Intro to GIS"}], {"skills_covered": ["GIS"], "skills_missing": []})
        normalizer = MagicMock()
        normalizer.normalize_list.side_effect = lambda skills: list(skills)
        with patch.object(Config, "COURSE_LEVELS", "demote"), \
                patch("src.api.v1.routes.db"), \
                patch("src.agent.course_vectors.ordered_courses_sql", return_value=list(offered)) as sql, \
                patch("src.agent.course_levels.stored_course_ranks", return_value={"1": 2, "2": 0}), \
                patch("src.agent.course_vectors.best_similarity_sql", return_value=0.9), \
                patch("src.api.v1.routes.get_llm_client", return_value=ScriptedLLM(reply)), \
                patch("src.agent.tools.path_tools.SkillNormalizer", return_value=normalizer), \
                patch("src.agent.tools.path_tools.build_trajectory", return_value=path) as build:
            response = self.app.test_client().post("/api/generate", json={"description": LEARNER_TEXT})
        self.assertEqual(response.status_code, 200)
        self.assertEqual([c["id"] for c in build.call_args.args[2]], [2, 1])
        # The learner's own text joins the course query (F23, COURSE_QUERY)
        sql.assert_called_once_with(["GIS", "Python"], LEARNER_TEXT, Config.COURSE_QUERY, None)  # anonymous: public only (F22)
        (load,) = spans_by_name()["courses.load"]
        self.assertEqual(load.attributes["eduflex.course_query"], Config.COURSE_QUERY)
        self.assertIs(load.attributes["eduflex.learner_text"], True)
        (span,) = spans_by_name()["courses.levels"]
        self.assertEqual(span.attributes["eduflex.learner_level"], "beginner")

    def test_course_levels_demote_by_default(self):
        self.assertEqual(Config.COURSE_LEVELS, "demote")

    def test_course_query_mean_by_default(self):
        self.assertEqual(Config.COURSE_QUERY, "mean")

    def test_course_levels_off_skips_the_span(self):
        with patch.object(Config, "COURSE_LEVELS", "off"):
            self.post(ScriptedLLM(VALID))
        self.assertNotIn("courses.levels", spans_by_name())

    def test_trace_content_adds_input_and_output(self):
        with patch.object(Config, "TRACE_CONTENT", True):
            self.post(ScriptedLLM(VALID))
        (root,) = spans_by_name()["generate"]
        self.assertEqual(root.attributes["eduflex.input"], LEARNER_TEXT)
        self.assertIn("Intro to GIS", root.attributes["eduflex.output"])

    def test_profile_failure(self):
        response, _ = self.post(ScriptedLLM("x", "y", "z"))
        self.assertEqual(response.status_code, 502)
        (root,) = spans_by_name()["generate"]
        self.assertEqual(root.attributes["eduflex.outcome"], "profile_failed")
        self.assertEqual(root.attributes["eduflex.failure"], "model_invalid_output")
        self.assertEqual(spans_by_name()["profile_extraction"][0].attributes["eduflex.failure"], "invalid")
        self.assertEqual(root.status.status_code, StatusCode.ERROR)

    def test_missing_description(self):
        response, _ = self.post(ScriptedLLM(), body={})
        self.assertEqual(response.status_code, 400)
        (root,) = spans_by_name()["generate"]
        self.assertEqual(root.attributes["eduflex.outcome"], "bad_request")


class LogExporterTests(unittest.TestCase):
    def test_one_line_per_span_with_ids_and_attributes(self):
        provider = TracerProvider()
        provider.add_span_processor(SimpleSpanProcessor(tracing.LogSpanExporter()))
        tracer = provider.get_tracer("test")
        with self.assertLogs("eduflex.trace", level="INFO") as logs:
            with tracer.start_as_current_span("outer"):
                with tracer.start_as_current_span("inner") as span:
                    span.set_attribute("eduflex.courses", 3)
        self.assertEqual(len(logs.output), 2)
        self.assertIn("span name=inner", logs.output[0])
        self.assertIn("eduflex.courses=3", logs.output[0])
        self.assertIn("parent=-", logs.output[1])

    def test_unknown_exporter_rejected(self):
        saved = tracing._initialised
        tracing._initialised = False
        try:
            with self.assertRaises(ValueError):
                tracing.init_tracing("jaeger")
        finally:
            tracing._initialised = saved


if __name__ == "__main__":
    unittest.main()
