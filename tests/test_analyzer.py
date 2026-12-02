import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analyzer import analyze, parse_line

SAMPLE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sample.log")


class AnalyzerTests(unittest.TestCase):
    def test_parse_line_strips_query(self):
        e = parse_line('1.2.3.4 - - [02/Dec/2026:10:00:05 +0300] "GET /a?x=1 HTTP/1.1" 200 88')
        self.assertEqual((e["ip"], e["path"], e["status"]), ("1.2.3.4", "/a", 200))

    def test_parse_garbage_returns_none(self):
        self.assertIsNone(parse_line("not a log"))

    def test_analyze_sample(self):
        with open(SAMPLE) as f:
            r = analyze(f)
        self.assertEqual(r["total_requests"], 7)
        self.assertEqual(r["unparsed_lines"], 1)
        self.assertEqual(r["top_ips"][0], ("203.0.113.5", 3))
        self.assertEqual(r["status_classes"]["5xx"], 1)
        self.assertAlmostEqual(r["error_rate_pct"], round(300 / 7, 2))

    def test_empty_input(self):
        self.assertEqual(analyze([])["error_rate_pct"], 0.0)


if __name__ == "__main__":
    unittest.main()
