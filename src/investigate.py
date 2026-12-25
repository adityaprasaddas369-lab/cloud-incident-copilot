"""Explain anomalies using causal-time telemetry and a small rule-based runbook.

No incident labels, future observations, API keys or LLM are used.
These hypotheses are not verified root causes.
"""
from statistics import mean
from .data import FEATURES

LABELS = {
    "cpu_pct": ("CPU", "%"),
    "memory_pct": ("Memory", "%"),
    "latency_ms": ("Latency", "ms"),
    "error_pct": ("Error rate", "%"),
    "queue_depth": ("Queue depth", "jobs"),
}
RUNBOOK = {
    "cpu_pct": {
        "id":"cpu_saturation", "title":"Possible CPU saturation",
        "checks":["Inspect per-process CPU usage and request rate.",
                  "Compare the workload with available compute capacity.",
                  "Review recent workload changes before considering more capacity."],
        "source":"RB-01 · CPU pressure"},
    "memory_pct": {
        "id":"memory_pressure", "title":"Possible memory pressure",
        "checks":["Review process memory consumption and its trend.",
                  "Check for memory-related errors or restarts in logs.",
                  "Investigate memory growth before changing memory limits."],
        "source":"RB-02 · Memory pressure"},
    "error_pct": {
        "id":"dependency_failure", "title":"Possible dependency or application failure",
        "checks":["Inspect application errors and dependency response times.",
                  "Compare error patterns across upstream services.",
                  "Check whether errors correlate with a recent deployment."],
        "source":"RB-03 · Error and dependency investigation"},
    "queue_depth": {
        "id":"queue_backlog", "title":"Possible queue processing backlog",
        "checks":["Compare message arrival and completion rates.",
                  "Inspect worker health and processing errors.",
                  "Review available worker capacity before changing scaling policies."],
        "source":"RB-04 · Queue backlog"},
}

def reference_from_training(data):
    train = data.loc[data.split == "train", FEATURES]
    return {key: {"mean": float(train[key].mean()),
                  "std": float(train[key].std()) or 1.0} for key in FEATURES}

def investigate(rows, reference, minute, model="ml"):
    if type(minute) is not int or not 0 <= minute < len(rows):
        raise ValueError("Invalid test minute")
    if model not in ("ml", "baseline"):
        raise ValueError("Invalid detector")
    start = max(0, minute - 4)
    window = rows[start:minute+1]  # only observations at or before selection
    evidence = []
    for key in FEATURES:
        normal = reference[key]
        values = [float(r[key]) for r in window]
        zs = [(v-normal["mean"])/normal["std"] for v in values]
        z = mean(zs)
        evidence.append({
            "metric":key, "label":LABELS[key][0], "unit":LABELS[key][1],
            "observed":round(mean(values), 3), "normal_mean":round(normal["mean"], 3),
            "z":round(z, 3), "high_minutes":sum(v >= 2 for v in zs),
            "samples":len(window)
        })
    evidence.sort(key=lambda e:abs(e["z"]), reverse=True)
    current_alert = bool(rows[minute][model+"_alert"])
    alert_minutes = sum(bool(r[model+"_alert"]) for r in window)
    candidates = [e for e in evidence if e["metric"] in RUNBOOK and
                  e["z"] >= 2.5 and e["high_minutes"] >= min(2, len(window))]
    result = {"minute":minute, "model":model, "window_start":start, "window_end":minute,
              "current_alert":current_alert, "alert_minutes":alert_minutes,
              "evidence":evidence, "hypotheses":[], "method":"Rule-based evidence ranking",
              "limitations":"Synthetic telemetry only. Metric deviations suggest hypotheses, not confirmed root causes. Logs and independent evidence are required."}
    if not alert_minutes:
        result.update(status="no_alert", summary="No selected-detector alerts in this window. No incident diagnosis proposed.")
        return result
    if not candidates:
        result.update(status="insufficient_evidence", summary="An alert is present, but no sustained signature meets the investigation rule. Inspect logs and more telemetry.")
        return result
    for e in candidates[:2]:
        runbook=RUNBOOK[e["metric"]]
        result["hypotheses"].append({
            **runbook, "metric":e["metric"], "z":e["z"],
            "reason":f'{e["label"]} averaged {e["observed"]} {e["unit"]} versus normal {e["normal_mean"]} {e["unit"]}; {e["z"]:.2f} standard deviations above normal.'
        })
    result["status"]="hypothesis"
    result["summary"]="Leading hypothesis: "+result["hypotheses"][0]["title"]+". Verify using the suggested checks before taking action."
    return result
