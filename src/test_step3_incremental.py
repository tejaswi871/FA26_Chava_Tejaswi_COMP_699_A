"""Regression checks for the frozen ranking analysis."""
import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import run_step3_incremental as analysis

class RankingTests(unittest.TestCase):
    def test_dcg(self):
        self.assertEqual(analysis.dcg([2,0]),3)
        self.assertGreater(analysis.dcg([2,1]),analysis.dcg([1,2]))

    def test_reproduction(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(analysis,"OUT",Path(tmp)):
                analysis.run()
            for name in ("ranking_comparison_by_job.csv","keyword_negative_audit.csv","hybrid_weight_sensitivity.csv"):
                with (Path(tmp)/name).open() as f:
                    actual=list(csv.DictReader(f))
                with (analysis.OUT/name).open() as f:
                    expected=list(csv.DictReader(f))
                self.assertEqual(len(actual),len(expected))
                for a,b in zip(actual,expected):
                    self.assertEqual(a.keys(),b.keys())
                    for key in a:
                        if key in ("score","precision_at_3","ndcg_at_3","lexical_weight","semantic_weight"):
                            self.assertAlmostEqual(float(a[key]),float(b[key]),places=8)
                        else:
                            self.assertEqual(a[key],b[key])

    def check_invalid(self, change):
        with analysis.SOURCE.open() as f:
            rows=list(csv.DictReader(f))
        change(rows)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"rankings.csv"
            with path.open("w",newline="") as f:
                writer=csv.DictWriter(f,fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            with patch.object(analysis,"SOURCE",path), patch.object(analysis,"OUT",Path(tmp)):
                with self.assertRaises(ValueError):
                    analysis.run()

    def test_duplicate(self):
        self.check_invalid(lambda rows:rows.append(rows[0].copy()))

    def test_label_mismatch(self):
        self.check_invalid(lambda rows:rows[0].update(relevance="0"))

    def test_invalid_rank(self):
        self.check_invalid(lambda rows:rows[0].update(rank="2"))

    def test_missing_candidate(self):
        self.check_invalid(lambda rows:rows.pop(0))

if __name__=="__main__":
    unittest.main()
