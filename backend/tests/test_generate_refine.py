"""Correct and regenerate (D37): apply_corrections and POST /generate/refine.

Route tests replace the database, the catalogue fit, the path builder and the
chat store; no network, no models, no PostgreSQL. They check that the model is
never asked and that the corrections reach the builder.
"""
import json
import unittest
from unittest.mock import MagicMock, patch

from src import tracing
from src.agent.tools.path_tools import CatalogueFit, apply_corrections
from src.store import chat as store

SID = "0f8fad5b-d9cb-469f-a165-70867728950e"

GIS = {"title": "Intro to GIS", "skills_gained": ["GIS", "Map projections"]}
RADAR = {"title": "Radar", "skills_gained": ["SAR"]}
FLOODS = {"title": "Floods", "skills_gained": ["Flood mapping"]}

BODY = {
    "description": "I am a hydrologist and want to map floods with radar.",
    "title": "Hydrologist to Flood Mapper",
    "summary": "From river models to flood maps.",
    "level": "intermediate",
    "current_skills": ["Hydrology"],
    "target_skills": ["SAR", "Flood mapping"],
}


class ApplyCorrectionsTests(unittest.TestCase):
    def test_no_corrections_changes_nothing(self):
        current, courses = apply_corrections(["Hydrology"], [GIS, RADAR])
        self.assertEqual(current, ["Hydrology"])
        self.assertEqual(courses, [GIS, RADAR])

    def test_known_skills_count_as_had(self):
        current, _ = apply_corrections(["Hydrology"], [GIS], known_skills=["SAR", "Hydrology"])
        self.assertEqual(current, ["Hydrology", "SAR"])

    def test_excluded_course_is_left_out(self):
        _, courses = apply_corrections([], [GIS, RADAR, FLOODS], excluded_courses=["Radar"])
        self.assertEqual([c["title"] for c in courses], ["Intro to GIS", "Floods"])

    def test_completed_course_is_left_out_and_its_catalogue_skills_count(self):
        current, courses = apply_corrections(["Hydrology"], [GIS, RADAR], completed_courses=["Intro to GIS"])
        self.assertEqual(current, ["Hydrology", "GIS", "Map projections"])
        self.assertEqual([c["title"] for c in courses], ["Radar"])

    def test_unknown_titles_are_ignored(self):
        current, courses = apply_corrections(["Hydrology"], [GIS], excluded_courses=["Nope"],
                                             completed_courses=["Also nope"])
        self.assertEqual((current, courses), (["Hydrology"], [GIS]))


class RefineRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src import create_app
        from src.api.auth.limiter import limiter
        with patch.object(tracing, "_initialised", True), patch("src.agent.embeddings.warm_up"):
            cls.app = create_app(random_keys_if_missing=True)
        cls.app.config["JWT_TOKEN_LOCATION"] = ["headers"]  # the app uses cookies + CSRF
        cls.limiter = limiter
        with cls.app.app_context():
            from flask_jwt_extended import create_access_token
            cls.auth = {"Authorization": f"Bearer {create_access_token(identity='u1')}"}

    def setUp(self):
        self._enabled = self.limiter.enabled
        self.limiter.enabled = False

    def tearDown(self):
        self.limiter.enabled = self._enabled

    def refine(self, body, headers=None, found=None):
        self.saved = []

        def record(user_id, session, text, response, title):
            self.saved.append((user_id, session, text, json.loads(json.dumps(response)), title))
            return SID

        path = ([{"title": "Floods", "duration": 140}], {"skills_covered": ["Flood mapping"], "skills_missing": []})
        with patch("src.api.v1.routes.db"), \
                patch("src.agent.course_vectors.ordered_courses_sql",
                      return_value=[dict(GIS), dict(RADAR), dict(FLOODS)]), \
                patch("src.agent.course_levels.stored_course_ranks", return_value={}), \
                patch("src.api.v1.routes.catalogue_fit", return_value=CatalogueFit()), \
                patch("src.api.v1.routes.get_llm_client") as llm, \
                patch("src.agent.tools.path_tools.build_trajectory", return_value=path) as builder, \
                patch.object(store, "find_session", return_value=found) as find, \
                patch.object(store, "save_turn", side_effect=record) as saver:
            response = self.app.test_client().post("/api/generate/refine", json=body, headers=headers or {})
        return response, builder, llm, find, saver

    def test_corrections_reach_the_builder_without_the_model(self):
        body = dict(BODY, known_skills=["Python"], excluded_courses=["Radar"], completed_courses=["Intro to GIS"])
        response, builder, llm, _, saver = self.refine(body)
        self.assertEqual(response.status_code, 200, response.get_json())
        llm.assert_not_called()
        saver.assert_not_called()  # anonymous
        current, target, courses = builder.call_args.args[:3]
        self.assertEqual(current, ["Hydrology", "Python", "GIS", "Map projections"])
        self.assertEqual(target, ["SAR", "Flood mapping"])
        self.assertEqual([c["title"] for c in courses], ["Floods"])
        reply = response.get_json()
        self.assertEqual(reply["status"], "ok")
        self.assertEqual(reply["level"], "intermediate")
        self.assertEqual(reply["description"], "From river models to flood maps.")
        self.assertEqual(reply["current_skills"], current)
        self.assertEqual(reply["learner_text"], BODY["description"])
        self.assertIsNone(reply["session_id"])

    def test_logged_in_turn_says_what_was_corrected(self):
        body = dict(BODY, known_skills=["Python"], excluded_courses=["Radar"], session_id=SID)
        session = MagicMock()
        response, _, _, find, _ = self.refine(body, self.auth, found=session)
        self.assertEqual(response.status_code, 200)
        find.assert_called_once_with("u1", SID)
        user_id, saved_session, text, stored, title = self.saved[0]
        self.assertEqual((user_id, title), ("u1", "Hydrologist to Flood Mapper"))
        self.assertIs(saved_session, session)
        self.assertEqual(text, "Correct the path. I already know: Python. Leave out: Radar.")
        self.assertEqual(stored["learner_text"], BODY["description"])
        self.assertEqual(response.get_json()["session_id"], SID)

    def test_unknown_session_is_404(self):
        response, builder, _, _, _ = self.refine(dict(BODY, session_id=SID), self.auth, found=None)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json()["reason"], "session_not_found")
        builder.assert_not_called()

    def test_bad_bodies_are_refused(self):
        cases = {
            "no description": (dict(BODY, description=""), 400),
            "too long": (dict(BODY, description="x" * 24001), 413),
            "no targets": (dict(BODY, target_skills=[]), 400),
            "not a list": (dict(BODY, known_skills="Python"), 400),
            "not strings": (dict(BODY, excluded_courses=[3]), 400),
            "too many": (dict(BODY, known_skills=[f"s{i}" for i in range(101)]), 400),
            "item too long": (dict(BODY, known_skills=["x" * 301]), 400),
            "bad level": (dict(BODY, level="expert"), 400),
            "bad title": (dict(BODY, title=["x"]), 400),
            "bad summary": (dict(BODY, summary="x" * 2001), 400),
        }
        for name, (body, status) in cases.items():
            with self.subTest(name):
                response, builder, _, _, _ = self.refine(body)
                self.assertEqual(response.status_code, status, response.get_json())
                self.assertIn("error", response.get_json())
                builder.assert_not_called()

    def test_blank_items_and_duplicates_are_dropped(self):
        response, builder, _, _, _ = self.refine(dict(BODY, known_skills=["  ", "SAR", "SAR "]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(builder.call_args.args[0], ["Hydrology", "SAR"])


if __name__ == "__main__":
    unittest.main()
