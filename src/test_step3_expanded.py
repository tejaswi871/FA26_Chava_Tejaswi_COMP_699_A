import unittest
import numpy as np
from run_step3_expanded import load_inputs, lexical_scores, hybrid_scores, ranking, precision_at_k, ndcg_at_k

class ExpandedTests(unittest.TestCase):
    def test_frozen_inputs(self):
        jobs, resumes, grades = load_inputs()
        self.assertEqual((len(jobs), len(resumes), len(grades)), (3,18,54))
        self.assertEqual([list(grades.values()).count(g) for g in (0,1,2)], [42,6,6])

    def test_lexical(self):
        scores = lexical_scores(["python sql"], ["python sql", "gardening"])
        self.assertEqual(scores.shape, (1,2))
        self.assertAlmostEqual(scores[0,0], 1)
        self.assertEqual(scores[0,1], 0)

    def test_hybrid(self):
        np.testing.assert_allclose(hybrid_scores(np.array([1.,0.]), np.array([0.,.8])), [.5,.4])

    def test_tie(self):
        self.assertEqual(ranking([.5,.5], ["R20","R19"]), [1,0])

    def test_metrics(self):
        self.assertAlmostEqual(precision_at_k([2,0,1],3), 2/3)
        self.assertAlmostEqual(ndcg_at_k([2,1,0],3), 1)
        self.assertEqual(ndcg_at_k([0,0,0],3), 0)
        self.assertLess(ndcg_at_k([0,1,2],3), 1)

if __name__ == "__main__":
    unittest.main()
