import datetime as dt
import unittest
from pathlib import Path
import json
from decimal import Decimal
from multimarket_open.analysis import describe, normalize
from multimarket_open.core import parse, bubble_traits, frag_rows, num, fresh, calc, safe_url

ROOT = Path(__file__).resolve().parents[1]
AS_OF = "2026-12-31T12:15:00Z"
NOW = int(dt.datetime.fromisoformat(AS_OF.replace('Z', '+00:00')).timestamp())


class ToolkitTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((ROOT / "examples/observations.json").read_text())

    def test_stats(self):
        report = describe(self.rows, as_of=AS_OF)
        self.assertEqual(report["valid_unique_sales"], 4)
        self.assertEqual(report["valid_unique_asks"], 1)
        self.assertEqual(len(report["rejected"]), 1)
        a, b = report["groups"]
        self.assertEqual(a["sale_median"], "8.4")
        self.assertEqual(a["lowest_ask"], "8.0")
        self.assertIsNone(b["sale_median"])

    def test_dedup(self):
        newer = dict(self.rows[0], price="8.7", at="2026-12-31T10:00:00Z")
        report = describe(self.rows + [newer], as_of=AS_OF)
        self.assertEqual(report["valid_unique_sales"], 4)
        self.assertEqual(report["groups"][0]["sale_median"], "8.7")

    def test_separate_currency_and_future(self):
        row = dict(self.rows[0], currency="USDT")
        future = dict(self.rows[0], at="2027-01-01T10:00:00Z")
        report = describe(self.rows + [row, future], as_of=AS_OF)
        self.assertEqual(report["valid_unique_sales"], 5)
        self.assertEqual(len(report["groups"]), 3)
        self.assertEqual(len(report["rejected"]), 2)

    def test_reject_bad_inputs(self):
        for value in (True, "NaN", "inf", "0", "-1", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                normalize(dict(self.rows[0], price=value))
        with self.assertRaises(ValueError):
            normalize(dict(self.rows[0], serial=True))
        with self.assertRaises(ValueError):
            normalize(dict(self.rows[0], at="2026-12-31T12:00:00"))
        with self.assertRaises(ValueError):
            normalize(dict(self.rows[0], currency=""))

    def test_fragment_parsing(self):
        content = (ROOT / "examples/fragment.html").read_text()
        rows = frag_rows(content, "democalendar", False, NOW)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["price"], Decimal("8.50"))
        self.assertEqual(rows[0]["n"], 42)
        self.assertEqual(frag_rows(content, "anothercollection", False, NOW), [])
        self.assertEqual(frag_rows(content, "democalendar", True, NOW), [])
        self.assertEqual(frag_rows(content.replace("For sale", "Auction"), "democalendar", False, NOW), [])

    def test_rarity(self):
        result = bubble_traits(parse((ROOT / "examples/bubble-rarity.html").read_text()))
        self.assertEqual(result["model"]["standard"], 2.5)
        self.assertEqual(result["backdrop"]["green"], 5.0)

    def test_utilities(self):
        self.assertIsNone(num("NaN"))
        self.assertIsNone(num("-2"))
        self.assertTrue(fresh(NOW - 60, NOW, 120))
        self.assertFalse(fresh(NOW - 600, NOW, 120))
        self.assertEqual(safe_url("https://evil.example/"), "")
        cost, profit, roi = calc(Decimal(8), Decimal(10),
                                 (Decimal("0.01"), Decimal("0.02"), Decimal("0.12")))
        self.assertEqual(cost, Decimal("8.20"))
        self.assertEqual(profit, Decimal("1.60"))
        self.assertGreater(roi, 0)


if __name__ == "__main__":
    unittest.main()
