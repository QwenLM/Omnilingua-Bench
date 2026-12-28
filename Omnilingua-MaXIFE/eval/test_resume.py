import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import run_eval


class ResumeTest(unittest.TestCase):
    def test_resume_scores_only_current_language_and_predictions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / run_eval.DEFAULT_MANIFEST
            predictions = root / "predictions.jsonl"
            checkpoint = root / "cases.jsonl"
            report = root / "report.json"
            samples = [
                {"id": sid, "languages": {"source": [lang]}, "reference": {"constraints": [
                    {"id": "keywords:frequency", "params": {
                        "word": "chat", "word_num": 1, "relation": "exactly"}}
                ]}} for sid, lang in [("fr1", "fr"), ("fr2", "fr"), ("it1", "it")]
            ]
            manifest.write_text("".join(json.dumps(s) + "\n" for s in samples), encoding="utf-8")
            rows = [json.dumps({"id": s["id"], "response": "chat"}) + "\n" for s in samples]
            predictions.write_text("".join(rows), encoding="utf-8")
            argv = ["run_eval.py", "--data", tmp, "--pred", str(predictions), "--skip-judge",
                    "--out", str(report), "--per-case-out", str(checkpoint)]
            with patch.object(sys, "argv", argv):
                run_eval.main()

            predictions.write_text(rows[0] + rows[2], encoding="utf-8")
            with patch.object(sys, "argv", argv + ["--resume", "--langs", "fr"]), \
                    patch.object(run_eval, "score_one_sample", side_effect=AssertionError):
                run_eval.main()
            result = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(result["overall"]["num_examples"], 1)
            self.assertEqual(list(result["by_language"]), ["fr"])
            self.assertEqual(result["inputs"]["samples_without_prediction"], 1)
            saved = [json.loads(line)["id"] for line in checkpoint.read_text(encoding="utf-8").splitlines()]
            self.assertCountEqual(saved, ["fr1", "fr2", "it1"])
