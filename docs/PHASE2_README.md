# Cloud Incident Copilot — Phase 2 dashboard update

## Install (Windows)
Copy the contents of this update into the existing Phase 1 project folder (the one containing run.py, requirements.txt, src, tests and .venv). Merge the tests folder; do not delete the old tests. No additional packages are needed.

In PowerShell opened inside that project:
```powershell
.\.venv\Scripts\python.exe dashboard.py
```
Open http://127.0.0.1:8000 in your browser. Keep PowerShell open while using the dashboard. Press Ctrl+C in PowerShell to stop the local server.

Run tests from the root:
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Understanding the architecture
- Frontend: dashboard.html is the visible interface. HTML defines the page, CSS styles it and JavaScript requests data, draws interactive graphs, updates tables and exports CSV.
- Backend: dashboard.py uses Python's standard library HTTP server. It serves the frontend, runs the existing Phase 1 detection pipeline and returns the experimental output as JSON at /api/experiment?seed=42.
- Model: src/data.py and src/detect.py remain unchanged. Synthetic normal data is used to train and calibrate detectors, with incident data held out for evaluation.
- The local server is bound to 127.0.0.1 only. It is not intended as a production HTTP server. It does not use AWS credentials or external APIs.
- The experiment seed is an integer that controls the simulator's random values. Running the same seed should reproduce the same results on consistent package versions. Different seeds change synthetic noise but keep the simulator's designed incident scenarios.

## Learn by doing
1. Start the server and open the dashboard.
2. Select CPU usage in the telemetry chart. Inspect CPU saturation from the incident events table.
3. Switch from Isolation Forest to the statistical baseline. Check the changes in precision, recall, false alarms and threshold. At seed 42, the Isolation Forest produces 4 false-positive minutes; the baseline produces 8.
4. Set seed to 43 and click Run experiment. Do the performance results change? Why?
5. Export the CSV and open it to examine observed metrics and model predictions.

## Interview explanation
The frontend requests a JSON experiment result from a Python API. The backend generates synthetic cloud data and evaluates two models on chronologically separated test data. I can compare model precision, recall, false alerts and incident-level detection delay. The model detects anomalies, but a metric deviation is not causal proof.

## Scope
Synthetic monitoring simulation only; no production AWS system, LLM or RAG yet. The UI is custom HTML/CSS/JavaScript rather than Streamlit so the existing virtual environment works without installing extra packages. Phase 2 does not change the training logic. Backend HTTP endpoints, JavaScript syntax and all six Python tests were checked in the development environment. Browser layout and interactive controls still need to be verified on the learner's machine.
