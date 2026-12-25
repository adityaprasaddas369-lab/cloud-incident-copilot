import copy
import unittest
from dashboard import experiment
from src.investigate import investigate

class InvestigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=experiment(42)
        cls.rows=cls.report["rows"]
        cls.reference=cls.report["reference"]

    def test_labels_not_used(self):
        original=investigate(self.rows,self.reference,69)
        rows=copy.deepcopy(self.rows)
        for row in rows:
            row.pop("incident",None)
            row.pop("is_incident",None)
            row.pop("largest_deviation",None)
        self.assertEqual(original,investigate(rows,self.reference,69))

    def test_future_not_used(self):
        original=investigate(self.rows,self.reference,69)
        rows=copy.deepcopy(self.rows)
        for row in rows[70:]:
            row["cpu_pct"]=999999
            row["ml_alert"]=1
        self.assertEqual(original,investigate(rows,self.reference,69))

    def test_incident_signatures(self):
        for event in self.report["results"]["ml"]["incident_events"]:
            kind=event["incident"]
            first=next(i for i,r in enumerate(self.rows) if r["incident"]==kind)
            result=investigate(self.rows,self.reference,first+9)
            self.assertEqual(result["hypotheses"][0]["id"],kind)

    def test_normal_window(self):
        rows=[{**{k:v["mean"] for k,v in self.reference.items()},"ml_alert":0} for _ in range(5)]
        result=investigate(rows,self.reference,4)
        self.assertEqual(result["status"],"no_alert")
        self.assertEqual(result["hypotheses"],[])

    def test_abstain_when_evidence_insufficient(self):
        rows=[{**{k:v["mean"] for k,v in self.reference.items()},"ml_alert":1} for _ in range(5)]
        result=investigate(rows,self.reference,4)
        self.assertEqual(result["status"],"insufficient_evidence")
        self.assertEqual(result["hypotheses"],[])

    def test_invalid_minute(self):
        with self.assertRaises(ValueError):
            investigate(self.rows,self.reference,-1)
