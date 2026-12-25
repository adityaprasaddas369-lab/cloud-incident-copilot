import json
import unittest
from dashboard import experiment

class DashboardTest(unittest.TestCase):
    def test_experiment(self):
        r = experiment(42)
        self.assertEqual(len(r["rows"]), 600)
        self.assertEqual(r["total_records"], 1500)
        self.assertEqual(r["results"]["ml"]["confusion_matrix"], {"tp":100,"tn":493,"fp":4,"fn":3})
        json.dumps(r, allow_nan=False)
    def test_different_seed(self):
        a, b = experiment(42), experiment(43)
        self.assertNotEqual(a["rows"][0]["cpu_pct"], b["rows"][0]["cpu_pct"])
        self.assertEqual(len(b["rows"]),600)
