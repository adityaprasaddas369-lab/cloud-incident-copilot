"""Run Phase 1 end-to-end."""
from pathlib import Path
import json
from src.data import generate
from src.detect import fit_and_detect, evaluate

def main():
    output = Path(__file__).resolve().parent / "outputs"
    output.mkdir(exist_ok=True)
    data = generate()
    test, thresholds = fit_and_detect(data)
    report = {
        "dataset": "synthetic simulation (seed 42; not real AWS telemetry)",
        "rows": len(data),
        "split_counts": data.split.value_counts().to_dict(),
        "thresholds": thresholds,
        "isolation_forest": evaluate(test, "ml_alert", "ml_score"),
        "statistical_baseline": evaluate(test, "baseline_alert", "baseline_score")
    }
    data.to_csv(output / "telemetry.csv", index=False)
    test.to_csv(output / "test_predictions.csv", index=False)
    (output / "evaluation.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    for name in ["isolation_forest", "statistical_baseline"]:
        score = report[name]
        print(f"{name}: precision={score['precision']:.3f}, recall={score['recall']:.3f}, F1={score['f1']:.3f}")
        print("  confusion matrix:", score["confusion_matrix"])
        print("  incident events:", score["incident_events"])
    print("Saved telemetry, test predictions and evaluation in outputs/.")

if __name__ == "__main__":
    main()
