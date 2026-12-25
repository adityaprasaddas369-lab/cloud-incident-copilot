# Cloud Incident Copilot — Phase 1
A learning project: detect anomalous system behaviour from synthetic time-series telemetry. This is not a deployed cloud service, production benchmark, LLM or automated root-cause diagnosis. Phase 2 will add an interactive dashboard; later phases will add evidence retrieval and an assistant.

## Run on Windows
Install Python 3.12, extract the project and open its folder in PowerShell.
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
If using another OS, use Python 3.12 and the corresponding virtual-environment Python executable. The included CSVs and JSON are generated outputs; rerunning regenerates them. No AWS credentials or API keys are needed.

## Learn the code step by step
1. `src/data.py` creates 1,500 timestamped rows, one per minute. Think of each row as a health check: CPU %, memory %, response latency (ms), error %, and queue depth. Synthetic normal behaviour varies over time, and four labelled incidents plus harmless transient spikes are deliberately injected. The labels are for evaluation only.
2. Split chronologically: 600 normal rows for training, 300 normal rows for validation, 600 future rows for testing (including 103 incident minutes). Chronological splitting avoids training on future measurements. A supervised classifier would require labelled failures during training; here we train on normal data instead.
3. `src/detect.py` trains an Isolation Forest. Random trees partition the data; rare or unusual points tend to be isolated in fewer splits. Convert its normality score to an anomaly score by negating it. A larger anomaly score is more suspicious. A threshold calibrated at the 99th percentile of normal validation scores aims to limit alerts on normal history; it does not guarantee a 1% false-positive rate on future data.
4. Compare to a simple statistical baseline. Compute each feature's deviation from its training mean in standard-deviation units, take the largest absolute deviation, and calibrate that score on validation too. A strong engineering result should compare a complex model with a simple alternative.
5. `run.py` evaluates both detectors on future rows. It writes raw generated telemetry, test predictions and the measured evaluation JSON. Precision = correct incident alerts / all alerts. Recall = detected incident minutes / all actual incident minutes. F1 balances precision and recall. We also measure whether each incident event was detected and how quickly.
6. `tests/test_pipeline.py` checks deterministic generation, partition structure, output validity, and that modifications to future test features do not affect fitted thresholds.

## Observed result (seed 42, pinned packages)
| Detector | Precision | Recall | F1 | False-positive minutes |
|---|---:|---:|---:|---:|
| Isolation Forest | 96.15% | 97.09% | 96.62% | 4 |
| Statistical baseline | 92.59% | 97.09% | 94.79% | 8 |

Isolation Forest: 100 true-positive, 493 true-negative, 4 false-positive and 3 false-negative minutes; all four injected events detected, with first-alert delays of 0, 1, 0 and 2 minutes. The baseline also detected all events. These are synthetic test results from one seed and one scenario design, not evidence of real-world AWS performance. `largest_deviation` indicates the most unusual metric relative to normal training, not a proven root cause. In a later phase, test across multiple seeds, drifting workloads and real licensed public data.

## Interview practice
- Why use anomaly detection? Real incidents can be rare and labelled examples limited.
- Why train and validate on normal rows? To learn normal behaviour and set a threshold before examining the held-out test.
- Why not report accuracy only? Normal data dominates; precision/recall and false alerts matter more.
- What is the difference between detection and diagnosis? Detection flags an unusual signal; diagnosis investigates the reason using corroborating evidence.
- How would you improve this? Add a dashboard, compare more realistic and varied scenarios, monitor data drift, and validate with real data.

## Your first exercise
Open `src/data.py`, find the CPU saturation effect ([47, 7, 85, .35, 18]), and explain which five metrics it changes. Then change the first value from 47 to 20, rerun, and compare F1 and detection delay. Restore the original before publishing the documented baseline or update the documentation to match your own experiment.

## Next
- Phase 2: interactive telemetry and alert dashboard.
- Phase 3: evidence-grounded incident investigation.
- Phase 4: containerization, CI, deployment and portfolio integration.
