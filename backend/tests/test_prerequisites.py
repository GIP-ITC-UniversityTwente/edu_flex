import unittest

from src.utils.prerequisites import as_prerequisite_groups


class AsPrerequisiteGroupsTests(unittest.TestCase):
    def test_flat_list_becomes_one_group(self):
        self.assertEqual(as_prerequisite_groups(["GIS basics", "Python"]), [["GIS basics", "Python"]])

    def test_groups_unchanged(self):
        groups = [["GIS basics"], ["Remote sensing", "Python"]]
        self.assertEqual(as_prerequisite_groups(groups), groups)

    def test_empty_and_none_unchanged(self):
        self.assertEqual(as_prerequisite_groups([]), [])
        self.assertIsNone(as_prerequisite_groups(None))


if __name__ == "__main__":
    unittest.main()
