import unittest
import pandas as pd
from src.data import generate, FEATURES, INCIDENTS
from src.detect import fit_and_detect, evaluate

class PipelineTest(unittest.TestCase):
    def test_reproducibility(self):
        pd.testing.assert_frame_equal(generate(42), generate(42))
    def test_partitions(self):
        data = generate()
        self.assertEqual(data.split.value_counts().to_dict(), {"train":600,"test":600,"validation":300})
        self.assertFalse(data[data.split != "test"].is_incident.any())
        self.assertEqual(int(data.is_incident.sum()), sum(end-start for start,end,_ in INCIDENTS))
        self.assertTrue(data.timestamp.is_monotonic_increasing)
        self.assertFalse(data[FEATURES].isna().any().any())
    def test_models(self):
        test, thresholds = fit_and_detect(generate())
        self.assertEqual(len(test), 600)
        self.assertTrue(set(test.ml_alert.unique()) <= {0,1})
        report = evaluate(test,"ml_alert","ml_score")
        self.assertEqual(sum(report["confusion_matrix"].values()),600)
        self.assertEqual(len(report["incident_events"]),4)
        self.assertGreaterEqual(report["f1"],0)
        self.assertLessEqual(report["f1"],1)
    def test_no_test_leakage(self):
        data = generate()
        _, threshold1 = fit_and_detect(data)
        data.loc[data.split == "test", FEATURES] *= 10
        _, threshold2 = fit_and_detect(data)
        self.assertEqual(threshold1, threshold2)

if __name__ == "__main__":
    unittest.main()
