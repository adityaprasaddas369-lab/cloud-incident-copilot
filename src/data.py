"""Generate labelled synthetic cloud telemetry. No real AWS data."""
import numpy as np
import pandas as pd

FEATURES = ["cpu_pct", "memory_pct", "latency_ms", "error_pct", "queue_depth"]
TRAIN_END = 600
VALID_END = 900
N = 1500
# Incidents only occur in the final (test) partition.
INCIDENTS = [(960, 985, "cpu_saturation"),
             (1080, 1105, "memory_pressure"),
             (1200, 1228, "dependency_failure"),
             (1360, 1385, "queue_backlog")]

def generate(seed=42):
    rng = np.random.default_rng(seed)
    t = np.arange(N)
    load = np.sin(t * 2 * np.pi / 180) + rng.normal(0, .15, N)
    data = pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=N, freq="min", tz="UTC"),
        "cpu_pct": 35 + 11 * load + rng.normal(0, 4, N),
        "memory_pct": 44 + 5 * load + rng.normal(0, 3, N),
        "latency_ms": 110 + 24 * load + rng.normal(0, 10, N),
        "error_pct": .35 + .1 * load + rng.normal(0, .12, N),
        "queue_depth": 13 + 7 * load + rng.normal(0, 3, N)
    })
    data["incident"] = "normal"
    effects = {
        "cpu_saturation": [47, 7, 85, .35, 18],
        "memory_pressure": [10, 43, 115, .7, 8],
        "dependency_failure": [3, 2, 210, 4.8, 20],
        "queue_backlog": [16, 6, 90, .9, 95]
    }
    for start, end, kind in INCIDENTS:
        # Gradual onset: avoids an unrealistically instantaneous jump.
        strength = np.minimum(1, (np.arange(end-start) + 1) / 7)
        data.loc[start:end-1, FEATURES] += strength[:, None] * np.array(effects[kind])
        data.loc[start:end-1, "incident"] = kind
    # Harmless transient spikes are intentionally left in the normal class.
    for i in [130, 460, 730, 932, 1045, 1280, 1440]:
        data.loc[i, "cpu_pct"] += 24
        data.loc[i, "latency_ms"] += 35
    for col in ["cpu_pct", "memory_pct", "error_pct"]:
        data[col] = data[col].clip(0, 100)
    data["latency_ms"] = data["latency_ms"].clip(lower=0)
    data["queue_depth"] = data["queue_depth"].clip(lower=0).round().astype(int)
    data["is_incident"] = (data["incident"] != "normal").astype(int)
    data["split"] = np.select([t < TRAIN_END, t < VALID_END], ["train", "validation"], default="test")
    return data
