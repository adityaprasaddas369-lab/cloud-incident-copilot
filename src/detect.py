"""Fit detectors on normal history, calibrate on validation, test on future data."""
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix, average_precision_score
if __package__:
    from .data import FEATURES
else:
    from data import FEATURES

def fit_and_detect(data):
    train = data[data.split == "train"]
    val = data[data.split == "validation"]
    test = data[data.split == "test"].copy().reset_index(drop=True)
    # Labels and timestamps are deliberately excluded from the model inputs.
    assert not train.is_incident.any() and not val.is_incident.any()
    forest = IsolationForest(n_estimators=150, random_state=42, contamination="auto")
    forest.fit(train[FEATURES])
    # Higher scores mean more anomalous. Threshold learned BEFORE test.
    val_scores = -forest.score_samples(val[FEATURES])
    threshold = float(np.quantile(val_scores, .99))
    test["ml_score"] = -forest.score_samples(test[FEATURES])
    test["ml_alert"] = (test.ml_score > threshold).astype(int)

    # Statistical baseline: maximum absolute z-score across the five metrics.
    means = train[FEATURES].mean()
    sd = train[FEATURES].std().replace(0, 1)
    val_z = ((val[FEATURES] - means) / sd).abs().max(axis=1)
    z_threshold = float(np.quantile(val_z, .99))
    z = ((test[FEATURES] - means) / sd).abs()
    test["baseline_score"] = z.max(axis=1)
    test["baseline_alert"] = (test.baseline_score > z_threshold).astype(int)
    # This is evidence, not a causal diagnosis.
    test["largest_deviation"] = z.idxmax(axis=1)
    return test, {"isolation_forest": threshold, "z_score_baseline": z_threshold}

def evaluate(test, alert_col, score_col):
    y, pred = test.is_incident, test[alert_col]
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    events = []
    start = None
    for i, label in enumerate(test.incident):
        if label != "normal" and start is None:
            start = i
        if start is not None and (i == len(test)-1 or test.incident.iloc[i+1] != test.incident.iloc[start]):
            hits = np.flatnonzero(pred.iloc[start:i+1].to_numpy())
            events.append({"incident": test.incident.iloc[start], "detected": bool(len(hits)),
                           "delay_minutes": int(hits[0]) if len(hits) else None})
            start = None
    return {"precision": float(precision_score(y,pred,zero_division=0)),
            "recall": float(recall_score(y,pred,zero_division=0)),
            "f1": float(f1_score(y,pred,zero_division=0)),
            "average_precision": float(average_precision_score(y,test[score_col])),
            "confusion_matrix": {"tn":int(tn),"fp":int(fp),"fn":int(fn),"tp":int(tp)},
            "incident_events": events}
