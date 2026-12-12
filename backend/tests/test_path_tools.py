"""Tests for the path tools (src/agent/tools/path_tools.py, Phase 3, D25).
Fake catalog, pipeline and normalizer; the embedding model only for check_prerequisites
and catalogue_fit."""
import unittest
from unittest.mock import MagicMock, patch

from src.agent.tools import path_tools as pt
from src.config import Config

RAW = {"title": "T", "description": "D", "level": "beginner",
       "current_profile": {"skills": ["Surveying"]},
       "future_profile": {"skills": ["GIS", "Python"]}}


class FakeCatalog(pt.CourseCatalog):
    order = "fake"

    def __init__(self, courses, ranks=None):
        self.courses, self.ranks = courses, ranks or {}
        self.rank_calls = 0

    def ordered(self, target_skills, learner_text=None):
        self.learner_text = learner_text
        return list(self.courses)

    def course_ranks(self):
        self.rank_calls += 1
        return self.ranks


class ExtractProfileTests(unittest.TestCase):
    def normalizer(self):
        n = MagicMock()
        n.normalize_list.side_effect = lambda skills: [s.upper() for s in skills]
        return n

    def test_profile_with_normalized_skills(self):
        pipeline = MagicMock()
        pipeline.run.return_value = RAW
        normalizer = self.normalizer()
        normalizer.known_skills, normalizer.embeddings = ["old"], ["old"]
        profile = pt.extract_profile("text", llm=None, normalizer=normalizer, pipeline=pipeline)
        self.assertEqual(profile, pt.Profile(title="T", description="D", level="beginner",
                                             current_skills=["SURVEYING"], target_skills=["GIS", "PYTHON"]))
        self.assertEqual((normalizer.known_skills, normalizer.embeddings), ([], []))  # fresh per request

    def test_no_valid_profile_gives_none(self):
        pipeline = MagicMock()
        pipeline.run.return_value = None
        self.assertIsNone(pt.extract_profile("text", llm=None, normalizer=self.normalizer(), pipeline=pipeline))

    def test_missing_level_title_description(self):
        pipeline = MagicMock()
        pipeline.run.return_value = dict(RAW, level=None, title=None, description=None)
        profile = pt.extract_profile("text", llm=None, normalizer=self.normalizer(), pipeline=pipeline)
        self.assertEqual((profile.title, profile.description, profile.level), ("", "", None))


class SearchCoursesTests(unittest.TestCase):
    courses = [{"id": 1, "title": "Advanced SAR"}, {"id": 2, "title": "Intro to GIS"},
               {"id": 3, "title": "Unlabelled"}]
    ranks = {"1": 2, "2": 0}

    def ids(self, courses):
        return [c["id"] for c in courses]

    def test_off_keeps_catalog_order_and_reads_no_levels(self):
        catalog = FakeCatalog(self.courses, self.ranks)
        self.assertEqual(self.ids(pt.search_courses(["GIS"], "beginner", catalog, "off")), [1, 2, 3])
        self.assertEqual(catalog.rank_calls, 0)

    def test_demote_moves_far_courses_to_the_end(self):
        catalog = FakeCatalog(self.courses, self.ranks)
        self.assertEqual(self.ids(pt.search_courses(["GIS"], "beginner", catalog, "demote")), [2, 3, 1])

    def test_drop_removes_far_courses(self):
        catalog = FakeCatalog(self.courses, self.ranks)
        self.assertEqual(self.ids(pt.search_courses(["GIS"], "beginner", catalog, "drop")), [2, 3])

    def test_unknown_learner_level_changes_nothing(self):
        catalog = FakeCatalog(self.courses, self.ranks)
        self.assertEqual(self.ids(pt.search_courses(["GIS"], None, catalog, "demote")), [1, 2, 3])

    def test_default_mode_is_config(self):
        catalog = FakeCatalog(self.courses, self.ranks)
        with patch.object(Config, "COURSE_LEVELS", "off"):
            pt.search_courses(["GIS"], "beginner", catalog)
        self.assertEqual(catalog.rank_calls, 0)

    def test_unknown_mode_rejected(self):
        with self.assertRaises(ValueError):
            pt.search_courses(["GIS"], "beginner", FakeCatalog(self.courses), "sideways")

    def test_learner_text_reaches_the_catalog(self):
        catalog = FakeCatalog(self.courses, self.ranks)
        pt.search_courses(["GIS"], None, catalog, "off", learner_text="I love maps.")
        self.assertEqual(catalog.learner_text, "I love maps.")
        pt.search_courses(["GIS"], None, catalog, "off")
        self.assertIsNone(catalog.learner_text)


class BuildPathTests(unittest.TestCase):
    def test_copies_courses_and_passes_builder_options(self):
        courses = [{"title": "A"}]

        def fake_build(current, target, offered, **options):
            offered[0]["gained_emb"] = "added by the builder"
            return [{"title": "A"}], {"skills_covered": ["GIS"], "skills_missing": ["Python"]}

        with patch.object(pt, "build_trajectory", side_effect=fake_build) as build:
            result = pt.build_path(["Surveying"], ["GIS", "Python"], courses, "first-fit")
        self.assertEqual(result, pt.PathResult(trajectory=[{"title": "A"}], skills_covered=["GIS"],
                                               skills_missing=["Python"]))
        self.assertEqual(build.call_args.kwargs, {"chain_prereqs": False})
        self.assertEqual(courses, [{"title": "A"}])  # caller's dicts untouched

    def test_default_builder_is_chain_soft(self):
        with patch.object(pt, "build_trajectory", return_value=([], {"skills_covered": []})) as build:
            pt.build_path([], ["GIS"], [])
        self.assertEqual(build.call_args.kwargs, {"chain_prereqs": True, "soft_untaught": True})

    def test_unknown_builder_rejected(self):
        with self.assertRaises(KeyError):
            pt.build_path([], ["GIS"], [], "sideways")


class CheckPrerequisitesTests(unittest.TestCase):
    """Real embeddings (loads the model), the builder's threshold."""

    def test_no_prerequisites_is_unlocked(self):
        check = pt.check_prerequisites({"prerequisite_skills": []}, ["GIS"])
        self.assertEqual(check, pt.PrerequisiteCheck(unlocked=True, groups=[]))

    def test_similar_skill_meets_a_group(self):
        course = {"prerequisite_skills": [["Python programming"]]}
        check = pt.check_prerequisites(course, ["Python programming"])
        self.assertTrue(check.unlocked)
        self.assertEqual(check.groups[0].unmet, [])

    def test_any_group_unlocks_and_unmet_items_are_listed(self):
        course = {"prerequisite_skills": [["Linear algebra", "Calculus"], ["Python programming"]]}
        check = pt.check_prerequisites(course, ["Python programming"])
        self.assertTrue(check.unlocked)
        self.assertEqual([g.met for g in check.groups], [False, True])
        self.assertEqual(check.groups[0].unmet, ["Linear algebra", "Calculus"])

    def test_course_reference_must_match_exactly(self):
        course = {"prerequisite_skills": [["Maths I"]]}
        titles = ["Maths I", "Maths II"]
        self.assertFalse(pt.check_prerequisites(course, ["Maths I basics"], titles).unlocked)
        self.assertTrue(pt.check_prerequisites(course, ["Maths I"], titles).unlocked)

    def test_no_known_skills_leaves_groups_unmet(self):
        check = pt.check_prerequisites({"prerequisite_skills": [["Python programming"]]}, [])
        self.assertFalse(check.unlocked)

    def test_only_empty_groups_is_locked_as_in_the_builder(self):
        self.assertFalse(pt.check_prerequisites({"prerequisite_skills": [[]]}, ["GIS"]).unlocked)


class SimilarityCatalog(FakeCatalog):
    def __init__(self, courses, best):
        super().__init__(courses)
        self.best = best

    def best_similarity(self, target_skills, learner_text=None):
        self.asked = (list(target_skills), learner_text)
        return self.best


class CatalogueFitTests(unittest.TestCase):
    """F24, with the real embedding model: a catalogue of geospatial courses."""
    courses = [{"title": "GIS", "skills_gained": ["Geographic Information Systems", "Spatial Analysis"]},
               {"title": "Auditing", "skills_gained": ["geospatial auditing", "public funds auditing"]},
               {"title": "No skills"}]
    tax = ["German Tax Law", "Tax Compliance", "Tax Planning", "German Commercial Code", "Tax Auditing"]

    def test_outside_when_few_skills_taught_and_no_close_course(self):
        catalog = SimilarityCatalog(self.courses, 0.30)
        fit = pt.catalogue_fit(self.tax, self.courses, catalog, "I want to learn German tax law.", "on")
        self.assertLess(fit.skill_share, pt.FIT_MIN_SKILL_SHARE)
        self.assertTrue(fit.outside)
        self.assertEqual(catalog.asked, (self.tax, "I want to learn German tax law."))
        path = pt.build_path(["Accounting"], self.tax, self.courses, fit=fit)
        self.assertEqual(path, pt.PathResult(trajectory=[], skills_covered=[], skills_missing=self.tax))

    def test_close_course_keeps_the_path(self):
        fit = pt.catalogue_fit(self.tax, self.courses, SimilarityCatalog(self.courses, 0.60), mode="on")
        self.assertFalse(fit.outside)

    def test_taught_skills_keep_the_path(self):
        target = ["Spatial Analysis", "Geographic Information Systems (QGIS)", "Cooking"]
        fit = pt.catalogue_fit(target, self.courses, SimilarityCatalog(self.courses, 0.30), mode="on")
        self.assertAlmostEqual(fit.skill_share, 2 / 3, places=6)  # parentheses removed, as in the builder
        self.assertFalse(fit.outside)

    def test_unknown_similarity_or_no_skills_never_empties(self):
        self.assertFalse(pt.catalogue_fit(self.tax, self.courses, SimilarityCatalog(self.courses, None),
                                          mode="on").outside)
        fit = pt.catalogue_fit(self.tax, [{"title": "No skills"}], SimilarityCatalog([], 0.1), mode="on")
        self.assertEqual((fit.skill_share, fit.outside), (None, False))

    def test_off_and_default_mode(self):
        catalog = SimilarityCatalog(self.courses, 0.30)
        self.assertEqual(pt.catalogue_fit(self.tax, self.courses, catalog, mode="off"), pt.CatalogueFit())
        with patch.object(Config, "CATALOGUE_FIT", "off"):
            self.assertEqual(pt.catalogue_fit(self.tax, self.courses, catalog), pt.CatalogueFit())
        with self.assertRaises(ValueError):
            pt.catalogue_fit(self.tax, self.courses, catalog, mode="maybe")

    def test_inside_fit_builds_as_before(self):
        with patch.object(pt, "build_trajectory",
                          return_value=([{"title": "A"}], {"skills_covered": ["GIS"], "skills_missing": []})):
            path = pt.build_path([], ["GIS"], [{"title": "A"}], fit=pt.CatalogueFit(skill_share=1.0))
        self.assertEqual([t["title"] for t in path.trajectory], ["A"])


class DatabaseCatalogTests(unittest.TestCase):
    def test_order_defaults_to_config(self):
        with patch.object(Config, "COURSE_ORDER", "created"):
            self.assertEqual(pt.DatabaseCatalog().order, "created")
        self.assertEqual(pt.DatabaseCatalog("vector").order, "vector")

    def test_vector_order_uses_pgvector_query(self):
        with patch("src.agent.course_vectors.ordered_courses_sql", return_value=[{"id": 1}]) as sql:
            self.assertEqual(pt.DatabaseCatalog("vector").ordered(["GIS"]), [{"id": 1}])
        sql.assert_called_once_with(["GIS"], None, Config.COURSE_QUERY, None)

    def test_query_defaults_to_config_and_passes_learner_text(self):
        with patch.object(Config, "COURSE_QUERY", "skills"):
            self.assertEqual(pt.DatabaseCatalog().query, "skills")
        with patch("src.agent.course_vectors.ordered_courses_sql", return_value=[]) as sql:
            pt.DatabaseCatalog("vector", "mean").ordered(["GIS"], "I love maps.")
        sql.assert_called_once_with(["GIS"], "I love maps.", "mean", None)

    def test_best_similarity_uses_pgvector_with_query_and_user(self):
        with patch("src.agent.course_vectors.best_similarity_sql", return_value=0.42) as sql:
            self.assertEqual(pt.DatabaseCatalog("vector", "mean", user_id="u1").best_similarity(["GIS"], "maps"),
                             0.42)
        sql.assert_called_once_with(["GIS"], "maps", "mean", "u1")

    def test_user_id_reaches_the_visibility_filter(self):
        with patch("src.agent.course_vectors.ordered_courses_sql", return_value=[]) as sql:
            pt.DatabaseCatalog("vector", "mean", user_id="u1").ordered(["GIS"])
        self.assertEqual(sql.call_args.args[3], "u1")
        with patch("src.agent.course_vectors.visible_courses", return_value="visible") as visible, \
                patch("src.models.Course") as course:
            course.query.filter.return_value.order_by.return_value.all.return_value = []
            pt.DatabaseCatalog("created", user_id="u1").ordered(["GIS"])
        visible.assert_called_once_with("u1")
        course.query.filter.assert_called_once_with("visible")


if __name__ == "__main__":
    unittest.main()
