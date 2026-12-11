import copy
import unittest

from src.agent.tools.trajectory_builder import build_trajectory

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

    def test_chain_does_not_change_open_paths(self):
        courses = [HYDRO, INTRO]
        self.assertEqual(titles(["Excel"], ["Flood modelling"], courses, chain_prereqs=True),
                         titles(["Excel"], ["Flood modelling"], courses, chain_prereqs=False))

    def test_chain_gives_up_when_a_prerequisite_has_no_teacher(self):
        # Linear algebra and Calculus are taught by no course: Deep stays out
        self.assertEqual(titles(["Excel"], ["SAR interferometry"], [DEEP, INTRO], chain_prereqs=True), [])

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


if __name__ == "__main__":
    unittest.main()
