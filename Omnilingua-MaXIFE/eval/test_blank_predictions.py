import unittest
from unittest.mock import Mock

import run_eval


class BlankPredictionTests(unittest.TestCase):
    def test_empty_text_cannot_pass_negative_constraints(self):
        sample = {"id": "example", "language": "fr",
                  "instruction_id": ["keywords:banned", "length:max_words"],
                  "kwargs": [{"forbidden_words": ["chat"]}, {"max_words": 10}]}
        for text in ("", "  \n "):
            with self.subTest(text=text):
                case = run_eval.score_one_sample(sample, text, None, False)
                self.assertEqual(case["scores"], [0.0, 0.0])
                self.assertEqual(case["wrong"], 1.0)
        self.assertEqual(run_eval.score_one_sample(sample, "Bonjour", None, False)["score"], 1.0)

    def test_empty_text_does_not_need_a_judge(self):
        judge = Mock(return_value="1")
        sample = {"id": "example", "language": "it",
                  "instruction_id": ["style:official"], "kwargs": [{}]}
        case = run_eval.score_one_sample(sample, "", judge, False)
        self.assertEqual(case["score"], 0.0)
        judge.assert_not_called()
