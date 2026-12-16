import copy
import unittest

from src.agent.tools.trajectory_builder import build_trajectory, credit_hours, is_programme_reference

INTRO = {"title": "Intro Programming", "skills_gained": ["Python programming"], "prerequisite_skills": [], "credits": "5 EC"}
RADAR = {"title": "Radar", "skills_gained": ["SAR interferometry"],
         "prerequisite_skills": [["Python programming"]], "credits": "5 EC"}
HYDRO = {"title": "Hydrology", "skills_gained": ["Flood modelling"], "prerequisite_skills": [], "credits": "5 EC"}
DEEP = {"title": "Deep", "skills_gained": ["SAR interferometry"],
        "prerequisite_skills": [["Python programming", "Linear algebra", "Calculus"]], "credits": "5 EC"}


def titles(current, target, courses, **kw):
    return [t["title"] for t in build_trajectory(current, target, copy.deepcopy(courses), **kw)[0]]


class TrajectoryBuilderTests(unittest.TestCase):
    def test_first_fit_skips_locked_course(self):
        self.assertEqual(titles(["Excel"], ["SAR interferometry"], [RADAR, INTRO], chain_prereqs=False), [])

    def test_chaining_is_the_default(self):
        self.assertEqual(titles(["Excel"], ["SAR interferometry"], [RADAR, INTRO]), ["Intro Programming", "Radar"])

    def test_chain_adds_bridge_before_locked_course(self):
        self.assertEqual(titles(["Excel"], ["SAR interferometry"], [RADAR, INTRO], chain_prereqs=True),
                         ["Intro Programming", "Radar"])

    def test_bridge_step_names_the_course_it_unlocks(self):
        path, _ = build_trajectory(["Excel"], ["SAR interferometry"], copy.deepcopy([RADAR, INTRO]))
        self.assertEqual([(t["title"], t["unlocks"]) for t in path],
                         [("Intro Programming", "Radar"), ("Radar", None)])
        self.assertEqual(path[0]["covered_skills"], [])

    def test_open_path_steps_unlock_nothing(self):
        path, _ = build_trajectory(["Excel"], ["Flood modelling"], copy.deepcopy([HYDRO, INTRO]))
        self.assertEqual([t["unlocks"] for t in path], [None])

    def test_chain_does_not_change_open_paths(self):
        courses = [HYDRO, INTRO]
        self.assertEqual(titles(["Excel"], ["Flood modelling"], courses, chain_prereqs=True),
                         titles(["Excel"], ["Flood modelling"], courses, chain_prereqs=False))

    def test_chain_gives_up_when_a_prerequisite_has_no_teacher(self):
        # Linear algebra and Calculus are taught by no course: Deep stays out
        self.assertEqual(titles(["Excel"], ["SAR interferometry"], [DEEP, INTRO], chain_prereqs=True), [])

    def test_soft_untaught_assumes_background_no_course_teaches(self):
        # Linear algebra and Calculus are taught by no offered course: with soft_untaught they do
        # not block, Intro Programming bridges Python, and Deep lists what it assumed
        path, _ = build_trajectory(["Excel"], ["SAR interferometry"], copy.deepcopy([DEEP, INTRO]),
                                   soft_untaught=True)
        self.assertEqual([t["title"] for t in path], ["Intro Programming", "Deep"])
        self.assertEqual(path[1]["assumed_background"], ["Calculus", "Linear algebra"])
        self.assertEqual(path[0]["assumed_background"], [])

    def test_soft_untaught_keeps_taught_prerequisites_binding(self):
        # Python programming is taught (by Intro): Radar still needs the bridge
        self.assertEqual(titles(["Excel"], ["SAR interferometry"], [RADAR, INTRO], chain_prereqs=False,
                                soft_untaught=True), [])

    def test_soft_untaught_does_not_assume_programme_references(self):
        core = {"title": "Core", "skills_gained": ["SAR interferometry"],
                "prerequisite_skills": [["m-geo core courses"]], "credits": "5 EC"}
        self.assertEqual(titles(["Excel"], ["SAR interferometry"], [core], soft_untaught=True), [])

    def test_programme_reference_words(self):
        for item in ("m-geo core courses", "ut ee module 8 - signal processing", "MSc programme"):
            self.assertTrue(is_programme_reference(item), item)
        for item in ("signal processing", "earth materials", "data science", "ulf"):
            self.assertFalse(is_programme_reference(item), item)

    def test_chain_respects_max_bridges(self):
        algebra = {"title": "Maths I", "skills_gained": ["Linear algebra"], "prerequisite_skills": [], "credits": "5 EC"}
        calculus = {"title": "Maths II", "skills_gained": ["Calculus"], "prerequisite_skills": [], "credits": "5 EC"}
        courses = [DEEP, INTRO, algebra, calculus]
        self.assertEqual(titles(["Excel"], ["SAR interferometry"], courses, chain_prereqs=True), [])
        self.assertEqual(titles(["Excel"], ["SAR interferometry"], courses, chain_prereqs=True, max_bridges=3),
                         ["Intro Programming", "Maths I", "Maths II", "Deep"])

    def test_max_cover_prefers_course_covering_more_missing_skills(self):
        narrow = {"title": "Narrow", "skills_gained": ["Flood modelling"], "prerequisite_skills": [], "credits": "5 EC"}
        broad = {"title": "Broad", "skills_gained": ["Flood modelling", "Hydrological modelling", "Python programming"],
                 "prerequisite_skills": [], "credits": "5 EC"}
        target = ["Flood modelling", "Python programming"]
        self.assertEqual(titles(["Excel"], target, [narrow, broad, INTRO], chain_prereqs=False), ["Narrow", "Broad"])
        self.assertEqual(titles(["Excel"], target, [narrow, broad, INTRO], chain_prereqs=False, pick="max-cover"), ["Broad"])


class CreditHoursTests(unittest.TestCase):
    """F33: hours from the catalogue's credits text, 28 hours per EC."""

    def test_whole_credits(self):
        self.assertEqual(credit_hours("5 EC"), 140)
        self.assertEqual(credit_hours("15 EC"), 420)

    def test_decimal_comma_and_point(self):
        self.assertEqual(credit_hours("2,5 EC"), 70)
        self.assertEqual(credit_hours("1.5 EC"), 42)

    def test_zero_credits_listed_is_zero_hours(self):
        self.assertEqual(credit_hours("0 EC"), 0)

    def test_no_credits_listed_is_unknown(self):
        self.assertIsNone(credit_hours(""))
        self.assertIsNone(credit_hours(None))
        self.assertIsNone(credit_hours("EC"))

    def test_path_step_carries_the_hours(self):
        half = {"title": "Half", "skills_gained": ["Flood modelling"], "prerequisite_skills": [], "credits": "2,5 EC"}
        none = {"title": "None", "skills_gained": ["SAR interferometry"], "prerequisite_skills": [], "credits": ""}
        steps = build_trajectory(["Excel"], ["Flood modelling", "SAR interferometry"], [half, none],
                                 chain_prereqs=False)[0]
        self.assertEqual([(s["title"], s["duration"]) for s in steps], [("Half", 70), ("None", None)])


if __name__ == "__main__":
    unittest.main()
