# Cloud Incident Copilot
**Aditya Prasad Das — MSc Artificial Intelligence, University of Bristol**

A learning prototype for AIOps: detect anomalies in synthetic cloud telemetry, investigate plausible causes, retrieve troubleshooting guidance and optionally generate a draft using a locally hosted Qwen2.5 model. The application does not send traffic to AWS or execute operational actions.

## Architecture
```mermaid
flowchart TD
  A[Synthetic telemetry] --> B[Isolation Forest and statistical baseline]
  B --> C[Validation-calibrated alerts]
  C --> D[Five-minute evidence and hypothesis ranking]
  D --> E[TF-IDF runbook retrieval]
  E --> F[Grounded retrieval response]
  E --> G{Local LLM enabled and evidence supported?}
  G -- No --> F
  G -- Yes --> H[Local Ollama Qwen2.5]
  H --> I[Structured source-ID validation]
  I -- Rejected --> F
  I -- Accepted --> J[Unverified model draft beside evidence]
  F --> K[Dashboard]
  J --> K
```

## Measured results (synthetic seed 42)
| Detector | Precision | Recall | F1 | False-positive minutes |
|---|---:|---:|---:|---:|
| Isolation Forest | 96.15% | 97.09% | 96.62% | 4 |
| Statistical baseline | 92.59% | 97.09% | 94.79% | 8 |

1,500 generated observations: 600 normal training, 300 normal validation, 600 held-out testing (103 incident minutes). Both detectors detected all four injected events. Isolation Forest first-alert delays: 0, 1, 0 and 2 minutes.

**Local evaluation (Windows, 25 December 2026):** 25/25 Python unit tests passed. Four curated incident questions retrieved their expected runbooks and produced accepted Qwen drafts; three ineligible cases (normal window, unsupported alert and unrelated question) had no draft. The four live response times were 14.403, 12.248, 10.873 and 8.175 seconds (mean 11.42 s). Source-ID validation does not establish factual accuracy; some drafts included unsupported explanations or overstated causality. These examples are not a production benchmark or a claim of 100% accuracy. The user's local log is not included in this clean source package.

## Run locally with Python (full optional Ollama mode)
Python 3.12. On Windows:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe dashboard.py
```
Open http://127.0.0.1:8000. On macOS/Linux use the corresponding Python 3.12 venv executable. To enable LLM drafts, install Ollama separately, run its local server, and pull `qwen2.5:1.5b-instruct`. Tick the checkbox in the dashboard. No paid language model API or cloud credentials are required. Without Ollama, retrieval works independently.

## Tests and evaluation
```bash
python -m unittest discover -s tests -v
python run.py
python evaluate_rag.py
python evaluate_rag.py --live
```
Use your activated virtual environment, or substitute its Python executable. The live test requires a running local Ollama server, and saves evidence for manual review. Generated reports are ignored by Git. Optional plot: install matplotlib separately, run `python run.py`, then `python plot_results.py`.

## Docker demo
The image runs as a non-root user, has a health check, and serves only the retrieval-based demo. Ollama is intentionally disabled in the container to avoid an external dependency, model download or unknown cloud expense. Local Python mode is unchanged.
```bash
docker build -t cloud-incident-copilot .
docker run --rm -p 127.0.0.1:8000:8000 cloud-incident-copilot
```
Open http://127.0.0.1:8000. The loopback port mapping keeps this a local demonstration. Do not expose the prototype to the public internet as-is: it has no user authentication or production rate limiting.

## Continuous integration (GitHub Actions)
The workflow at `.github/workflows/ci.yml` runs on pushes to main, pull requests, or manual dispatch. GitHub's Linux runner installs dependencies, runs unit tests and the offline evaluation, builds the Docker image, starts it and checks its health, dashboard and API. Logs are available in Actions. The container and runner are removed after the job. This is a build-and-test workflow, not a permanent hosting deployment or a registry publication. The first cloud build must be verified in the repository's Actions tab.

## Limitations and next steps
Synthetic data can be easier than real workload data. The investigation engine suggests hypotheses, never confirms root cause. The normal/no-evidence guardrail withholds generation; eligible free-text drafts can still hallucinate. No autonomous remediation, real AWS integration, or production deployment is claimed. Next: vary synthetic seeds and scenarios, evaluate manually labelled answer quality, add production authentication/rate limits and choose a cost-controlled hosting path.

See `docs/` for the step-by-step project learning notes.
