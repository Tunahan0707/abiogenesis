import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from abiogenesis.experiments import _score, run_survey


class ExperimentSurveyTests(unittest.TestCase):
    def test_score_is_bounded_and_deterministic(self):
        frames = [
            {"largest_cluster": 4, "persistent_contacts": 2, "bound_pairs": [[0, 1]]},
            {"largest_cluster": 5, "persistent_contacts": 3, "bound_pairs": [[0, 1], [2, 3]]},
        ]
        first = _score(frames, 10)
        self.assertEqual(first, _score(frames, 10))
        self.assertGreaterEqual(first["score"], 0.0)
        self.assertLessEqual(first["score"], 1.0)
        total_clump = _score([{"largest_cluster": 10, "persistent_contacts": 0, "bound_pairs": []}], 10)
        self.assertGreater(first["organization"], total_clump["organization"])

    def test_small_survey_writes_replayable_shortlist(self):
        with tempfile.TemporaryDirectory() as temp:
            index = run_survey(
                temp, particle_count=8, steps=8, sample_every=2,
                seeds=(1,), temperatures=(0.2,), frictions=(0.5,),
            )
            self.assertTrue(index.exists())
            self.assertTrue((Path(temp) / "interesting_run_1.json").exists())


if __name__ == "__main__":
    unittest.main()
