import unittest
from unittest.mock import MagicMock, patch

from src.agent import warmup


class WarmupTests(unittest.TestCase):
    def rows(self):
        return [
            ("Intro to GIS", ["GIS", "Spatial Analysis"], []),
            ("Radar", ["SAR"], [["Python programming", "Intro to GIS"], ["Geo-AI (202001457)"], [""]]),
            ("Empty", [], None),
        ]

    def test_encodes_skill_lists_and_single_prerequisites_like_the_builder(self):
        with patch("src.models.Course") as course, patch("src.db") as db, \
                patch.object(warmup, "encode") as encode:
            course.query.with_entities.return_value.all.return_value = self.rows()
            calls = warmup.warm_course_encodings()
        encoded = [c.args[0] for c in encode.call_args_list]
        # course titles and course codes are matched exactly by the builder, not encoded
        self.assertEqual(encoded, [["GIS", "Spatial Analysis"], ["SAR"], ["Python programming"]])
        self.assertEqual(calls, 3)
        db.session.remove.assert_called_once()

    def test_worker_warm_up_never_raises(self):
        app = MagicMock()
        with patch.object(warmup, "warm_course_encodings", side_effect=RuntimeError("db down")), \
                self.assertLogs("src.agent.warmup", level="WARNING") as logs:
            warmup.warm_worker(app)
        self.assertIn("db down", logs.output[0])


if __name__ == "__main__":
    unittest.main()
