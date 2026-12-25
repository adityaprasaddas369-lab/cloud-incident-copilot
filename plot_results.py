"""Optional visualisation: install matplotlib, then run this script."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

p = Path(__file__).resolve().parent / "outputs"
data = pd.read_csv(p / "test_predictions.csv")
x = range(len(data))
fig, axes = plt.subplots(2, 1, figsize=(12, 6), sharex=True, layout="constrained")
fig.suptitle("Cloud Incident Copilot | Synthetic test telemetry", fontsize=16, weight="bold")
for ax in axes:
    ax.grid(alpha=.18)
    ax.fill_between(x, 0, 1, where=data.is_incident == 1, transform=ax.get_xaxis_transform(), color="#f97316", alpha=.12, label="Injected incident")
axes[0].plot(x,data.latency_ms,color="#2563eb",label="Response latency")
axes[0].set_ylabel("Latency (ms)")
axes[0].legend(loc="upper right")
axes[1].plot(x,data.ml_score,color="#2563eb",label="Isolation Forest score")
import json
threshold=json.loads((p/"evaluation.json").read_text())["thresholds"]["isolation_forest"]
axes[1].axhline(threshold,color="#dc2626",linestyle="--",label="Validation threshold")
alerts=data.ml_alert==1
axes[1].scatter(data.index[alerts],data.ml_score[alerts],s=8,color="#dc2626",label="Alert")
axes[1].set(xlabel="Minute within held-out test partition",ylabel="Anomaly score")
axes[1].legend(loc="upper right",ncol=2)
fig.savefig(p / "anomaly_detection.png", dpi=140)
