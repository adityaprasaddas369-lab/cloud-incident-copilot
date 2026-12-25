"""Local dashboard server for the Phase 1 synthetic incident detector."""
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import json
import os
from src.data import generate, FEATURES
from src.detect import fit_and_detect, evaluate
from src.investigate import investigate, reference_from_training
from src.assistant import ask

ROOT = Path(__file__).resolve().parent

def container_mode():
    return os.environ.get("COPILOT_CONTAINER") == "1"

@lru_cache(maxsize=8)
def experiment(seed):
    data = generate(seed)
    test, thresholds = fit_and_detect(data)
    return {
        "seed": seed,
        "features": FEATURES,
        "reference": reference_from_training(data),
        "thresholds": thresholds,
        "total_records": len(data),
        "splits": data.split.value_counts().to_dict(),
        "results": {
            "ml": evaluate(test, "ml_alert", "ml_score"),
            "baseline": evaluate(test, "baseline_alert", "baseline_score"),
        },
        "rows": json.loads(test.to_json(orient="records", date_format="iso")),
    }

class Handler(BaseHTTPRequestHandler):
    def send_data(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def json_response(self, status, data):
        self.send_data(status, json.dumps(data, allow_nan=False).encode(), "application/json; charset=utf-8")

    def do_POST(self):
        if urlsplit(self.path).path != "/api/ask":
            self.json_response(404, {"error":"Not found"})
            return
        origin = self.headers.get("Origin")
        if origin and origin not in ("http://127.0.0.1:8000", "http://localhost:8000"):
            self.json_response(403, {"error":"Only local dashboard requests are accepted."})
            return
        try:
            length=int(self.headers.get("Content-Length","0"))
            if not 1 <= length <= 8192 or self.headers.get_content_type()!="application/json":
                raise ValueError()
            body=json.loads(self.rfile.read(length))
            seed,minute,model=body["seed"],body["minute"],body["model"]
            question,use_llm=body["question"],body.get("use_llm",False)
            if type(seed) is not int or not 0<=seed<=999999 or type(minute) is not int or not 0<=minute<600 or model not in ("ml","baseline") or type(use_llm) is not bool:
                raise ValueError()
            if not isinstance(question,str) or not 1<=len(question.strip())<=500:
                raise ValueError()
        except (TypeError, ValueError, KeyError):
            self.json_response(400, {"error":"Invalid question or experiment selection."})
            return
        try:
            disabled = container_mode() and use_llm
            result = ask(experiment(seed),minute,model,question,use_llm and not disabled)
            if disabled:
                result["note"]="Container demo: local LLM disabled. Run the desktop project with Ollama for generation. Showing grounded retrieval."
            self.json_response(200,result)
        except Exception as exc:
            self.log_error("Assistant failed: %s",exc)
            self.json_response(500,{"error":"Assistant failed. Check PowerShell."})

    def do_GET(self):
        parsed = urlsplit(self.path)
        if parsed.path == "/health":
            self.json_response(200,{"status":"ok","mode":"container" if container_mode() else "local"})
        elif parsed.path == "/":
            page = (ROOT / "dashboard.html").read_bytes()
            if container_mode():
                page = page.replace(b'id="use-llm" type="checkbox"', b'id="use-llm" type="checkbox" disabled')
                page = page.replace(b'Use local Ollama LLM (optional, requires installation)', b'Local LLM unavailable in container demo (retrieval-only)')
            self.send_data(200, page, "text/html; charset=utf-8")
        elif parsed.path == "/api/experiment":
            try:
                seed = int(parse_qs(parsed.query).get("seed", ["42"])[0])
                if not 0 <= seed <= 999999:
                    raise ValueError()
            except (ValueError, TypeError):
                self.json_response(400, {"error": "Seed must be an integer from 0 to 999999."})
                return
            try:
                self.json_response(200, experiment(seed))
            except Exception as exc:
                self.log_error("Experiment failed: %s", exc)
                self.json_response(500, {"error": "Experiment failed. Check the PowerShell terminal."})
        elif parsed.path == "/api/investigate":
            try:
                query = parse_qs(parsed.query)
                seed = int(query.get("seed", ["42"])[0])
                minute = int(query.get("minute", ["0"])[0])
                model = query.get("model", ["ml"])[0]
                if not 0 <= seed <= 999999 or not 0 <= minute < 600 or model not in ("ml", "baseline"):
                    raise ValueError()
            except (ValueError, TypeError):
                self.json_response(400, {"error": "Invalid seed, minute or detector."})
                return
            try:
                report = experiment(seed)
                result = investigate(report["rows"], report["reference"], minute, model)
                self.json_response(200, result)
            except Exception as exc:
                self.log_error("Investigation failed: %s", exc)
                self.json_response(500, {"error": "Investigation failed. Check PowerShell."})
        else:
            self.json_response(404, {"error": "Not found"})

def main():
    # Local mode remains loopback-only; in Docker, map the port to host loopback.
    host = "0.0.0.0" if container_mode() else "127.0.0.1"
    server = ThreadingHTTPServer((host, 8000), Handler)
    print("Cloud Incident Copilot dashboard: http://127.0.0.1:8000")
    print("Open this address in your browser. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
