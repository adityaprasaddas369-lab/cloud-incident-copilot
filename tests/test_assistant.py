import copy
import unittest
from unittest.mock import patch
from urllib.error import URLError
from dashboard import experiment
from src.assistant import ask, local_generate

class AssistantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=experiment(42)

    def test_queue_evidence(self):
        r=ask(self.report,481,"ml","Why is my server slow?")
        self.assertEqual(r["mode"],"retrieval_only")
        self.assertIn("100.2 jobs",r["answer"])
        self.assertIn("RB-04",[d["id"] for d in r["sources"]])

    def test_unrelated_abstains(self):
        r=ask(self.report,481,"ml","penguin astronomy")
        self.assertFalse(r["sources"])
        self.assertIn("cannot find",r["answer"])

    def test_labels_and_future_not_used(self):
        r=ask(self.report,481,"ml","What evidence supports this incident?")
        altered=copy.deepcopy(self.report)
        for row in altered["rows"]:
            row.pop("incident",None)
            row.pop("is_incident",None)
        for row in altered["rows"][482:]:
            row["queue_depth"]=1e7
        self.assertEqual(r,ask(altered,481,"ml","What evidence supports this incident?"))

    def test_missing_model_fallback(self):
        with patch("src.assistant.local_generate",side_effect=URLError("offline")):
            r=ask(self.report,481,"ml","What should I investigate?",True)
        self.assertEqual(r["mode"],"retrieval_only")
        self.assertIn("unavailable",r["note"])

    def test_mock_generation(self):
        with patch("src.assistant.local_generate",return_value="Queue depth is unusually high [TEL].") as mocked:
            r=ask(self.report,481,"ml","Explain queue backlog",True)
        mocked.assert_called_once()
        self.assertEqual(r["mode"],"local_rag")
        self.assertIn("[TEL]",r["llm_answer"])

    def test_no_llm_on_unknown(self):
        with patch("src.assistant.local_generate") as mocked:
            r=ask(self.report,481,"ml","penguin astronomy",True)
        mocked.assert_not_called()
        self.assertEqual(r["mode"],"retrieval_only")

    def test_invalid_question(self):
        with self.assertRaises(ValueError):
            ask(self.report,481,"ml","")

    def test_structured_generation(self):
        import json
        from unittest.mock import MagicMock
        from src.assistant import retrieve, investigate
        diagnostic=investigate(self.report["rows"], self.report["reference"],481,"ml")
        docs=retrieve("Why is the server slow?",diagnostic)
        opener=MagicMock()
        opener.open.return_value.__enter__.return_value.read.return_value=json.dumps({
            "message":{"content":json.dumps({"answer":"Queue depth is elevated. Check worker health.", "sources":["TEL","RB-04"]})}
        }).encode()
        with patch("src.assistant.build_opener",return_value=opener):
            result=local_generate("Why is the server slow?",diagnostic,docs)
        self.assertIn("Model-selected source IDs: [TEL] [RB-04]",result)
        req=opener.open.call_args.args[0]
        payload=json.loads(req.data)
        self.assertIn("RB-04",payload["format"]["properties"]["sources"]["items"]["enum"])
        self.assertEqual(opener.open.call_args.kwargs["timeout"],150)

    def test_invalid_generated_drafts(self):
        import json
        from src.assistant import validate_draft
        for obj in [
            {"answer":"test","sources":[]},
            {"answer":"test","sources":["RB-99"]},
            {"answer":"test [RB-99]","sources":["TEL"]},
            {"answer":"", "sources":["TEL"]},
            {"answer":"test","sources":"TEL"},
        ]:
            with self.subTest(obj=obj),self.assertRaises(ValueError):
                validate_draft(json.dumps(obj),["TEL","RB-04"])

    def test_rejected_draft_fallback(self):
        with patch("src.assistant.local_generate",side_effect=ValueError("bad citation")):
            result=ask(self.report,481,"ml","Why is the server slow?",True)
        self.assertEqual(result["mode"],"retrieval_only")
        self.assertIn("rejected",result["note"])
        self.assertIsNone(result["llm_answer"])

    def test_no_alert_withholds_llm(self):
        with patch("src.assistant.local_generate") as mocked:
            r=ask(self.report,0,"ml","Why is the server slow?",True)
        mocked.assert_not_called()
        self.assertEqual(r["mode"],"retrieval_only")
        self.assertIn("withheld",r["note"])
        self.assertIn("No selected-detector alerts",r["answer"])
        self.assertIsNone(r["llm_answer"])

    def test_unsupported_alert_withholds_llm(self):
        r=copy.deepcopy(self.report)
        for i in range(5):
            r["rows"][i].update({k:v["mean"] for k,v in r["reference"].items()})
            r["rows"][i]["ml_alert"]=True
        with patch("src.assistant.local_generate") as mocked:
            result=ask(r,4,"ml","What caused this alert?",True)
        mocked.assert_not_called()
        self.assertEqual(result["mode"],"retrieval_only")
        self.assertIn("withheld",result["note"])
        self.assertIsNone(result["llm_answer"])

    def test_draft_has_evidence_limit(self):
        with patch("src.assistant.local_generate",return_value="A queue backlog caused the slowdown. [RB-04]"):
            r=ask(self.report,481,"ml","Why is the server slow?",True)
        self.assertIn("Possible queue processing backlog",r["llm_answer"])
        self.assertIn("Unverified model draft",r["llm_answer"])
