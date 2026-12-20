"""A reported symptom can start an interview even with no measured findings."""

import unittest

from checkmylaptop.guidance import explain, plans
from checkmylaptop.report import build_report
from checkmylaptop.triage import QUESTIONS, ADVICE, advice, is_shutdown


class InterviewTests(unittest.TestCase):
    def test_shutdown_phrases_in_both_languages(self):
        for text in ("laptop sering mati", "Laptop tiba-tiba mati!", "mati saat main game",
                     "laptop mati sendiri", "laptop sering restart", "laptop suka mati pas dicas",
                     "PC shuts down", "computer turns off", "unexpected reboot", "shutting down"):
            with self.subTest(text=text):
                self.assertTrue(is_shutdown(text))

    def test_do_not_assume_full_power_loss(self):
        for text in ("error", "layar laptop mati", "Wi-Fi mati", "my screen turns off", "keyboard mati", ""):
            self.assertFalse(is_shutdown(text))

    def test_every_answer_has_safe_followup_and_translation(self):
        keys = {row[0] for page in QUESTIONS.values() for row in page[1:]}
        self.assertEqual(keys - QUESTIONS.keys(), set(ADVICE))
        self.assertEqual(len(QUESTIONS["shutdown"]) - 1, 6)
        for key in ADVICE:
            for lang in ("id", "en"):
                item = advice(key, lang)
                self.assertIn("belum terkonfirmasi" if lang == "id" else "unconfirmed", item.evidence)
                self.assertIn("2. ", explain(item, lang))
                self.assertNotIn(item.fallback, explain(item, lang, False))
                self.assertIn(item.fallback, explain(item, lang, True))

    def test_unsure_avoids_deliberate_reproduction(self):
        report = build_report({"scanned_at": "", "sections": {}})
        for key, *_ in QUESTIONS["shutdown"][1:]:
            self.assertNotIn("Record performance", explain(advice(key, "id")))
        self.assertIn("perfmon /rel", explain(advice("unsure", "id")))
        self.assertEqual([p.code for p in plans(report)], ["unknown"])
