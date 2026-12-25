"""HTTP smoke test for a local or Docker-hosted dashboard; no paid services."""
import argparse
import json
import time
from urllib.request import Request, urlopen
from urllib.error import URLError

def get(url):
    with urlopen(url, timeout=15) as response:
        return json.loads(response.read())

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://127.0.0.1:8000")
    parser.add_argument("--expect-container", action="store_true")
    args = parser.parse_args()
    base = args.base.rstrip("/")
    for _ in range(30):
        try:
            health = get(base + "/health")
            if health.get("status") == "ok":
                break
        except (URLError, OSError, ValueError):
            pass
        time.sleep(1)
    else:
        raise RuntimeError("Dashboard did not become healthy")
    if args.expect_container:
        require(health["mode"] == "container", "Container mode not enabled")
    print("PASS: /health", health)
    with urlopen(base + "/", timeout=15) as response:
        require(b"Cloud Incident Copilot" in response.read(), "Missing dashboard")
    print("PASS: dashboard HTML")
    report = get(base + "/api/experiment?seed=42")
    require(report["total_records"] == 1500 and len(report["rows"]) == 600,
            "Unexpected experiment size")
    print("PASS: /api/experiment")
    d = get(base + "/api/investigate?seed=42&minute=481&model=ml")
    require(d["hypotheses"][0]["id"] == "queue_backlog", "Unexpected queue hypothesis")
    print("PASS: /api/investigate")
    request = Request(base + "/api/ask", data=json.dumps({
        "seed":42, "minute":481, "model":"ml", "question":"Why is the server slow?",
        "use_llm":args.expect_container
    }).encode(), headers={"Content-Type":"application/json", "Origin":base}, method="POST")
    with urlopen(request, timeout=15) as response:
        result = json.loads(response.read())
    require(result["mode"] == "retrieval_only" and not result["llm_answer"],
            "Expected retrieval-only response")
    require("RB-04" in [d["id"] for d in result["sources"]], "Missing queue runbook")
    if args.expect_container:
        require("local LLM disabled" in result["note"], "Missing container explanation")
    print("PASS: /api/ask (retrieval only)")
    print("All 5 HTTP checks passed.")

if __name__ == "__main__":
    main()
