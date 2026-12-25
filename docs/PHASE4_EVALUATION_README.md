# Phase 4 guardrails and evaluation
Merge these files into Cloud_Incident_Copilot_Phase1 after stopping the Python dashboard (Ctrl+C). Replace matching files; keep Ollama running and all other project files intact. No new dependencies.

Run:
    .\.venv\Scripts\python.exe -m unittest discover -s tests -v
    .\.venv\Scripts\python.exe evaluate_rag.py
    .\.venv\Scripts\python.exe evaluate_rag.py --live

Expected: 25 automated tests pass. Offline fixed seed 42 retrieval tests found the target runbook in all four curated incident queries. Live mode attempts generation for four eligible cases and records durations, accepted drafts, grounded evidence and source references in outputs/rag_live_evaluation.json. It can take several minutes on CPU. The normal (minute 0), unsupported alert (minute 494) and unrelated question cases should not generate drafts. This is a small synthetic evaluation, not a production benchmark or automated factual accuracy measurement. Review model claims manually against the evidence.

The model is withheld when there is no evidence-supported incident hypothesis, and any accepted draft is explicitly framed by the deterministic evidence limit. Free-text model claims can still be wrong. Citation checks verify identifiers only, not factual entailment. No live model was available in the development environment: the automated tests use mocks for model generation.

Restart dashboard with .\.venv\Scripts\python.exe dashboard.py
