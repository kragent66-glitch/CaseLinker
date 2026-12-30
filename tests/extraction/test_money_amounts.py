"""Money amount parsing: one-decimal millions and billions (#270)."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROC = REPO / "src" / "processing"
PATTERN = PROC / "pattern" / "pattern_processing.py"
SPAN_GATE = PROC / "field_assertions" / "span_gate.py"


def _load(name: str, path: Path):
    for p in (path.parent, PROC, PROC / "field_assertions"):
        sp = str(p)
        if sp not in sys.path:
            sys.path.insert(0, sp)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


pp = _load("pattern_processing_under_test_money", PATTERN)
sg = _load("span_gate_under_test_money", SPAN_GATE)


class TestMoneyValue(unittest.TestCase):
    def test_one_decimal_million(self):
        self.assertEqual(sg.money_value("$1.2 million"), 1_200_000)

    def test_two_decimal_million(self):
        self.assertEqual(sg.money_value("$1.25 million"), 1_250_000)

    def test_billion(self):
        self.assertEqual(sg.money_value("$12 billion"), 12_000_000_000)

    def test_cents_with_comma(self):
        self.assertEqual(sg.money_value("$5,000.50"), 5000.50)

    def test_plain_thousands(self):
        self.assertEqual(sg.money_value("$4,000"), 4000)


class TestMoneySentenceText(unittest.TestCase):
    TEXT = (
        "John Doe was sentenced to 10 years in prison and ordered to pay "
        "$1.2 million in restitution."
    )

    def test_span_gate_accepts_the_amount(self):
        start = self.TEXT.index("$1.2 million")
        ok, kind, info = sg.sentence_support(self.TEXT, start, start + len("$1.2 million"))
        self.assertTrue(ok)
        self.assertEqual(kind, "amount")
        self.assertEqual(info["amount"], 1_200_000)

    def test_sentence_pattern_keeps_the_full_phrase(self):
        sents = pp._extract_sentence_durations(self.TEXT)
        self.assertIn("$1.2 million", sents)
        self.assertNotIn("$1", sents)
