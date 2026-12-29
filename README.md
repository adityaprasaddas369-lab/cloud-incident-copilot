# Cloud Incident Copilot

[![CI Build](https://github.com/adityaprasaddas369-lab/cloud-incident-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/adityaprasaddas369-lab/cloud-incident-copilot/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Machine Learning](https://img.shields.io/badge/ML-Isolation%20Forest-orange)
![RAG](https://img.shields.io/badge/AI-RAG-green)
![LLM](https://img.shields.io/badge/LLM-Qwen2.5-purple)
![Docker](https://img.shields.io/badge/Docker-Enabled-blue)
![Tests](https://img.shields.io/badge/Unit%20Tests-25%2F25-brightgreen)

**Developed by Aditya Prasad Das**

## Project Overview

Cloud Incident Copilot is an independent AI engineering project that combines machine learning, cloud monitoring, incident investigation and retrieval-augmented generation (RAG).

The system detects anomalies in synthetic cloud telemetry, investigates potential incident causes, retrieves troubleshooting guidance and optionally generates responses using a locally hosted Qwen2.5 language model.

The project demonstrates an end-to-end AIOps prototype with automated testing, Docker containerisation and GitHub Actions continuous integration.

## Key Features

- Machine learning-based anomaly detection.
- Isolation Forest and statistical baseline comparison.
- Interactive cloud monitoring dashboard.
- CPU, memory, latency, error rate and queue depth monitoring.
- Evidence-based incident investigation.
- Automated hypothesis ranking.
- TF-IDF runbook retrieval.
- Retrieval-augmented generation (RAG).
- Local Qwen2.5 LLM integration through Ollama.
- Source-ID validation and retrieval-only fallback.
- Docker containerisation.
- Automated GitHub Actions build and testing pipeline.

## Technology Stack

| Category | Technology |
|---|---|
| Programming | Python 3.12 |
| Machine Learning | Scikit-learn, Isolation Forest |
| Data Processing | NumPy, Pandas |
| Information Retrieval | TF-IDF |
| Large Language Model | Qwen2.5 1.5B Instruct |
| Local AI Runtime | Ollama |
| Frontend | HTML, CSS, JavaScript |
| Backend | Python HTTP Server |
| Containerisation | Docker |
| Continuous Integration | GitHub Actions |
| Testing | Python unittest |
| Version Control | GitHub |

## Application Screenshots

### Cloud Monitoring Dashboard

![Cloud Monitoring Dashboard](dashboard.png)

### Anomaly Detection

![Anomaly Detection](anomaly-detection.png)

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

## Measured Results

### Anomaly Detection Performance (Synthetic Seed 42)

| Detector | Precision | Recall | F1 | False-positive minutes |
|---|---:|---:|---:|---:|
| Isolation Forest | 96.15% | 97.09% | 96.62% | 4 |
| Statistical baseline | 92.59% | 97.09% | 94.79% | 8 |

The experiment uses 1,500 generated observations:

- 600 normal training observations.
- 300 normal validation observations.
- 600 held-out testing observations.
- 103 simulated incident minutes.
- Four injected incident events.

Both detectors successfully detected all four injected events.

Isolation Forest first-alert delays: 0, 1, 0 and 2 minutes.

Isolation Forest reduced false-positive minutes by 50% compared with the statistical baseline in this experiment.

### RAG and Local LLM Evaluation

Local evaluation performed on Windows on 25 December 2026.

| Evaluation | Result |
|---|---:|
| Python unit tests passed | 25/25 |
| Expected runbooks retrieved | 4/4 |
| Accepted local LLM drafts | 4/4 |
| Ineligible cases with generation withheld | 3/3 |
| Mean local LLM response time | 11.42 seconds |

Individual live response times were 14.403, 12.248, 10.873 and 8.175 seconds.

Source-ID validation does not establish factual accuracy. Some generated drafts included unsupported explanations or overstated causality. These results represent limited synthetic evaluation cases, not a production benchmark or a claim of 100% accuracy.

The original local evaluation log is not included in this source package.

## Run Locally with Python

### Requirements

- Python 3.12
- Git (optional)
- Ollama (optional for local LLM generation)

Download or clone the repository:

```bash
git clone https://github.com/adityaprasaddas369-lab/cloud-incident-copilot.git
cd cloud-incident-copilot
```

### Windows Setup

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe dashboard.py
```

Open:

http://127.0.0.1:8000

On macOS/Linux, use the corresponding Python 3.12 virtual environment executable.

### Optional Local LLM Setup

Install Ollama separately.

Start the Ollama server:

```bash
ollama serve
```

In a separate terminal, download the model:

```bash
ollama pull qwen2.5:1.5b-instruct
```

Enable the local Ollama LLM checkbox in the dashboard.

No paid language model API or cloud credentials are required. Without Ollama, the retrieval-based assistant works independently.

## Tests and Evaluation

```bash
python -m unittest discover -s tests -v
python run.py
python evaluate_rag.py
python evaluate_rag.py --live
```

Use your activated virtual environment or substitute its Python executable.

The live evaluation requires a running local Ollama server and saves evidence for manual review.

Generated reports are ignored by Git.

For optional visualisation, install matplotlib separately and run:

```bash
python run.py
python plot_results.py
```

## Docker Demo

The Docker image runs as a non-root user, includes a health check and serves the retrieval-based demonstration.

Ollama is intentionally disabled inside the container to avoid external dependencies, model downloads and unnecessary cloud expenses. Local Python mode remains unchanged.

```bash
docker build -t cloud-incident-copilot .
docker run --rm -p 127.0.0.1:8000:8000 cloud-incident-copilot
```

Open:

http://127.0.0.1:8000

The loopback port mapping keeps this a local demonstration.

Do not expose this prototype to the public internet as-is because it does not include user authentication or production rate limiting.

## Continuous Integration (GitHub Actions)

The workflow at `.github/workflows/ci.yml` automatically runs on pushes to the main branch, pull requests and manual dispatch.

The pipeline performs:

1. Repository checkout.
2. Python environment setup.
3. Dependency installation.
4. Automated unit testing.
5. Offline retrieval evaluation.
6. Docker image building.
7. Container startup.
8. HTTP endpoint smoke testing.
9. Container cleanup.

### Verified Cloud Build

| Property | Result |
|---|---|
| Platform | GitHub Actions |
| Runner | Ubuntu 24.04 |
| Workflow | Python tests and Docker build |
| First successful build | 25 December 2026 |
| Build duration | 48 seconds |
| Status | Passed |

[View GitHub Actions workflow results](https://github.com/adityaprasaddas369-lab/cloud-incident-copilot/actions)

This pipeline enables automated cloud-based testing and Docker builds without requiring Docker to be installed on the developer's computer.

The container and runner are removed after the job. This is a build-and-test workflow, not permanent cloud hosting or container registry publication.

## Repository Structure

```text
cloud-incident-copilot/
├── .github/
│   └── workflows/
│       └── ci.yml
├── docs/
├── scripts/
│   └── smoke_test.py
├── src/
│   ├── __init__.py
│   ├── assistant.py
│   ├── data.py
│   ├── detect.py
│   └── investigate.py
├── tests/
│   ├── test_assistant.py
│   ├── test_dashboard.py
│   ├── test_investigate.py
│   └── test_pipeline.py
├── .dockerignore
├── .gitignore
├── Dockerfile
├── dashboard.html
├── dashboard.py
├── evaluate_rag.py
├── plot_results.py
├── README.md
├── requirements.txt
└── run.py
```

## Limitations

- The project uses synthetic telemetry rather than live AWS data.
- Synthetic data may be easier to analyse than real workloads.
- Incident hypotheses are not confirmed root causes.
- Local LLM-generated responses may contain unsupported claims.
- Citation validation does not guarantee factual accuracy.
- The system does not execute autonomous remediation actions.
- No production deployment or live AWS integration is claimed.

## Future Improvements

- Integration with real cloud monitoring services.
- Evaluation across additional synthetic seeds and scenarios.
- Expanded runbook knowledge base.
- Semantic retrieval using embeddings.
- Manually labelled LLM answer-quality evaluation.
- Authentication and rate limiting.
- Cost-controlled cloud deployment.
- Container registry publication.

## Author

**Aditya Prasad Das**

Independent AI Engineering Portfolio Project.

- GitHub: https://github.com/adityaprasaddas369-lab
- Portfolio: https://adityaprasaddas369-lab.github.io/

## Documentation

See the `docs/` directory for the step-by-step project development and learning notes.
