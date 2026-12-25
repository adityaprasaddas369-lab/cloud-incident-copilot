# Cloud Incident Copilot — Phase 4
Local incident question-answering with TF-IDF retrieval, evidence and optional RAG.

## Install
1. Stop the current server with Ctrl+C in PowerShell.
2. Extract this update and copy its contents into the original Phase 1 project folder. Replace the two dashboard files and merge src and tests. Keep .venv and all prior files.
3. Start the server:
```powershell
.\.venv\Scripts\python.exe dashboard.py
```
4. Open http://127.0.0.1:8000 and press Ctrl+F5. Select seed 42 and test minute 481 in Minute-level alerts. Scroll to Incident Q&A assistant. Ask "Why is my server slow?" or click a suggested question. In this mode no extra installation is required.

## Optional local LLM (true RAG)
The default is retrieval-only; it does not use an LLM. To enable local generation, install Ollama for Windows from https://ollama.com/download/windows. Make sure you have enough disk space for Ollama and its local model. In a fresh terminal:
```powershell
ollama pull qwen2.5:1.5b-instruct
```
Wait for the model download to finish. Ollama normally runs in the background on Windows. In the dashboard, tick "Use local Ollama LLM" and ask a question. The server sends only the question and selected synthetic evidence to the local endpoint http://127.0.0.1:11434/api/chat. It requests a short answer with source identifiers. No API key or remote service is used. Local-model speed depends on hardware. If generation is unavailable or cites no/unknown sources, the UI falls back to retrieval-only. This integration was tested with mocked generation, not a downloaded model. Actual local generation must be verified on your laptop.

## What you are learning
- Retrieval: TF-IDF weighs words by frequency and rarity in the seven authored runbooks. Because vectors are L2-normalized, their dot product measures cosine similarity. We also boost runbooks related to supported hypotheses. Unrelated questions with no vocabulary overlap are rejected. This small lexical corpus is not a general AI search engine.
- Grounding: dynamic telemetry comes from the selected minute and up to four previous observations. The investigator compares these with normal training statistics. Neither future rows nor simulator labels are used.
- Generation: when enabled, the local language model receives the question, evidence and retrieved runbooks, and proposes an explanation. Citation IDs are checked against supplied sources, but this does not validate the truth of the generated claims. The deterministic retrieval answer remains separately visible.
- No automatic remediation: only suggested read-only diagnostic checks are shown. This is a synthetic educational prototype, not a real cloud monitoring service.
- Each question is an independent request for the selected incident; changing seed, detector or minute clears the previous result. This is a Q&A assistant, not persistent conversation memory.

## Test
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
19 tests passed in development, including seven new assistant tests: evidence retrieval, unrelated questions, no future/label leakage, mocked generation, fallback, abstention and question validation. The HTTP POST endpoint and JS syntax were checked. Live model and browser interaction remain unverified.

## References
Ollama API: https://docs.ollama.com/api/chat
Windows installation: https://docs.ollama.com/windows
Model: https://ollama.com/library/qwen2.5:1.5b-instruct
