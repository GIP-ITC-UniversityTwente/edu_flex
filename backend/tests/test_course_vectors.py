"""Tests for course embeddings and vector ordering (src/agent/course_vectors.py, Phase 2).
Fake vectors and a mocked session; no database, and the model only where noted."""
import unittest
from unittest.mock import MagicMock, patch

import numpy as np

from src.agent import course_vectors as cv
from src.agent.embeddings import MODEL_NAME


def unit(*xs):
    v = np.array(xs, dtype=np.float32)
    return v / np.linalg.norm(v)


class TextTests(unittest.TestCase):
    def test_course_text_has_title_aim_skills(self):
        text = cv.course_text({"title": "Intro to GIS ", "aim": "Learn maps.",
                               "skills_gained": ["GIS", " ", "Cartography"]})
        self.assertEqual(text, "Intro to GIS\nLearn maps.\nSkills: GIS, Cartography")

    def test_course_text_skips_missing_parts(self):
        self.assertEqual(cv.course_text({"title": "T", "aim": None, "skills_gained": None}), "T")

    def test_query_text(self):
        self.assertEqual(cv.query_text(["GIS", "", "Remote Sensing"]), "Skills: GIS, Remote Sensing")
        self.assertEqual(cv.query_text([]), "")

    def test_text_sha_changes_with_text(self):
        self.assertNotEqual(cv.text_sha("a"), cv.text_sha("b"))
        self.assertEqual(len(cv.text_sha("a")), 64)


class OrderTests(unittest.TestCase):
    courses = [{"id": 1, "title": "far"}, {"id": 2, "title": "near"},
               {"id": 3, "title": "no vector"}, {"id": 4, "title": "near twin"}]
    vectors = {1: unit(0, 1), 2: unit(1, 0.1), 4: unit(1, 0.1)}

    def test_nearest_first_ties_keep_input_order_missing_last(self):
        ordered = cv.order_by_similarity(self.courses, unit(1, 0), self.vectors)
        self.assertEqual([c["id"] for c in ordered], [2, 4, 1, 3])

    def test_query_need_not_be_unit_length(self):
        ordered = cv.order_by_similarity(self.courses, np.array([5.0, 0.0]), self.vectors)
        self.assertEqual(ordered[0]["id"], 2)

    def test_eval_order_courses_keeps_order_without_target_or_in_created_mode(self):
        from eval.run_eval import order_courses
        self.assertIs(order_courses(self.courses, ["GIS"], "created", self.vectors), self.courses)
        self.assertIs(order_courses(self.courses, [], "vector", self.vectors), self.courses)

    def test_embed_gives_unit_float32_rows(self):  # loads the model
        vecs = cv.embed(["GIS", "Remote sensing"])
        self.assertEqual(vecs.shape, (2, cv.DIM))
        self.assertEqual(vecs.dtype, np.float32)
        self.assertTrue(np.allclose(np.linalg.norm(vecs, axis=1), 1.0, atol=1e-5))


def fake_embed(texts):
    """Distinct unit vectors per text, so the modes can be told apart without the model."""
    table = {"Skills: GIS": unit(1, 0, 0), "I love maps.": unit(0, 1, 0),
             "Skills: GIS\nI love maps.": unit(0, 0, 1)}
    return np.stack([table[t] for t in texts])


@patch.object(cv, "embed", side_effect=fake_embed)
class QueryVectorTests(unittest.TestCase):
    def test_skills_mode_ignores_learner_text(self, _):
        np.testing.assert_allclose(cv.query_vector(["GIS"], "I love maps.", "skills"), unit(1, 0, 0))

    def test_mean_is_normalised_sum(self, _):
        np.testing.assert_allclose(cv.query_vector(["GIS"], "I love maps.", "mean"), unit(1, 1, 0), atol=1e-6)

    def test_concat_embeds_one_text(self, _):
        np.testing.assert_allclose(cv.query_vector(["GIS"], " I love maps. ", "concat"), unit(0, 0, 1))

    def test_without_learner_text_falls_back_to_skills(self, _):
        for text in (None, "", "   "):
            np.testing.assert_allclose(cv.query_vector(["GIS"], text, "mean"), unit(1, 0, 0))

    def test_no_target_skills_gives_none(self, embed):
        self.assertIsNone(cv.query_vector([], "I love maps.", "mean"))
        embed.assert_not_called()

    def test_unknown_mode_rejected(self, _):
        with self.assertRaises(ValueError):
            cv.query_vector(["GIS"], "x", "max")

    def test_eval_order_uses_the_query(self, _):
        from eval.run_eval import order_courses
        courses = [{"id": 1}, {"id": 2}]
        vectors = {1: unit(1, 0, 0), 2: unit(0.6, 1, 0)}
        self.assertEqual([c["id"] for c in order_courses(courses, ["GIS"], "vector", vectors,
                                                         "I love maps.", "skills")], [1, 2])
        self.assertEqual([c["id"] for c in order_courses(courses, ["GIS"], "vector", vectors,
                                                         "I love maps.", "mean")], [2, 1])


class VisibilityTests(unittest.TestCase):
    """F22: only public courses, plus a logged-in user's own private ones."""

    def sql(self, user_id):
        from sqlalchemy.dialects import postgresql
        expr = cv.visible_courses(user_id)
        return str(expr.compile(dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}))

    def test_anonymous_sees_public_only(self):
        self.assertEqual(self.sql(None), "course.is_public IS true")

    def test_user_also_sees_own_courses(self):
        self.assertEqual(self.sql("u1"), "course.is_public IS true OR course.user_id = 'u1'")

    def test_eval_snapshot_offers_public_only(self):
        from eval.run_eval import SnapshotCatalog
        courses = [{"id": 1, "is_public": True}, {"id": 2, "is_public": False},
                   {"id": 3, "is_public": None}, {"id": 4}]
        catalog = SnapshotCatalog(courses, "created")
        self.assertEqual([c["id"] for c in catalog.ordered(["GIS"])], [1, 4])


class RefreshTests(unittest.TestCase):
    """refresh_course_embedding with the session and model replaced."""

    def course(self):
        c = MagicMock()
        c.id = 7
        c.to_dict.return_value = {"title": "T", "aim": "A", "skills_gained": ["GIS"]}
        return c

    def run_refresh(self, stored_row):
        from src import db
        session = MagicMock()
        session.get.return_value = stored_row
        with patch.object(db, "session", session), \
                patch.object(cv, "embed", return_value=np.ones((1, cv.DIM), dtype=np.float32)):
            changed = cv.refresh_course_embedding(self.course())
        return changed, session

    def test_new_course_adds_row(self):
        changed, session = self.run_refresh(None)
        self.assertTrue(changed)
        row = session.add.call_args[0][0]
        self.assertEqual((row.course_id, row.model), (7, MODEL_NAME))
        self.assertEqual(row.text_sha, cv.text_sha("T\nA\nSkills: GIS"))

    def test_unchanged_text_writes_nothing(self):
        row = MagicMock(text_sha=cv.text_sha("T\nA\nSkills: GIS"), model=MODEL_NAME)
        changed, session = self.run_refresh(row)
        self.assertFalse(changed)
        session.add.assert_not_called()

    def test_changed_text_updates_row(self):
        row = MagicMock(text_sha="old", model=MODEL_NAME)
        changed, session = self.run_refresh(row)
        self.assertTrue(changed)
        self.assertEqual(row.text_sha, cv.text_sha("T\nA\nSkills: GIS"))
        session.add.assert_not_called()


if __name__ == "__main__":
    unittest.main()
