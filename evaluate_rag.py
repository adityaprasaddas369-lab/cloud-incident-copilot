"""Small fixed-seed demonstration evaluation; no claims of semantic accuracy."""
import argparse
import json
import time
from pathlib import Path
from dashboard import experiment
from src.assistant import ask
from src.investigate import investigate

CASES = [
    ("normal", 0, "Why is the server slow?", None),
    ("cpu", 69, "What could explain the high CPU?", "RB-01"),
    ("memory", 189, "What could explain the memory pressure?", "RB-02"),
    ("dependency", 309, "What could explain the errors?", "RB-03"),
    ("queue", 481, "Why is the server slow?", "RB-04"),
    ("false_positive", 494, "What could explain this alert?", None),
    ("unrelated", 481, "penguin astronomy", None),
]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live",action="store_true",help="Request local Ollama generation for eligible examples")
    args=parser.parse_args()
    report=experiment(42)
    records=[]
    for name,minute,question,expected in CASES:
        diag=investigate(report["rows"],report["reference"],minute,"ml")
        print(f"Testing {name} (minute {minute})...",flush=True)
        started=time.perf_counter()
        result=ask(report,minute,"ml",question,use_llm=args.live)
        ids=[d["id"] for d in result["sources"]]
        eligible=diag["status"]=="hypothesis" and bool(ids)
        row={"case":name,"minute":minute,"question":question,
             "diagnostic_status":diag["status"],"expected_runbook":expected,
             "retrieval_hit":expected in ids if expected else None,
             "eligible":eligible,"mode":result["mode"],"note":result["note"],
             "seconds":round(time.perf_counter()-started,3),"retrieved_ids":ids,
             "grounded_answer":result["answer"],"llm_draft":result["llm_answer"]}
        records.append(row)
        print(f"  {diag['status']} | {result['mode']} | {row['seconds']}s | sources: {', '.join(ids) or 'none'}")
        if row["llm_draft"]:
            print(row["llm_draft"])
    expected_cases=[r for r in records if r["expected_runbook"]]
    eligible_cases=[r for r in records if r["eligible"]]
    blocked=[r for r in records if not r["eligible"]]
    summary={"seed":42,"live_requested":args.live,
             "retrieval_hits":sum(r["retrieval_hit"] for r in expected_cases),
             "retrieval_cases":len(expected_cases),
             "ineligible_cases_with_no_draft":sum(r["llm_draft"] is None for r in blocked),
             "ineligible_cases":len(blocked),
             "accepted_live_drafts":sum(r["mode"]=="local_rag" for r in eligible_cases) if args.live else None,
             "eligible_cases":len(eligible_cases),
             "limitations":"Fixed synthetic examples, not a representative benchmark. Citation validity and retrieval hits do not establish factual accuracy. Review each draft manually."}
    print(json.dumps(summary,indent=2))
    output=Path(__file__).resolve().parent/"outputs"/("rag_live_evaluation.json" if args.live else "rag_retrieval_evaluation.json")
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps({"summary":summary,"cases":records},indent=2),encoding="utf-8")
    print("Saved:",output)

if __name__=="__main__":
    main()
