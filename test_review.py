import unittest
from io import StringIO

from review import Queue, analyse, report


def run_rows(rows):
    return analyse(StringIO("lead_id,channel,age_min,reply_min\n" + rows), 60)


class ReviewTests(unittest.TestCase):
    def test_deadline_and_instant_reply(self):
        rows = "1,A,60,\n2,A,61,60\n3,A,61,0\n4,A,30,5"
        self.assertEqual(run_rows(rows)["A"], Queue(eligible=2, pending=2))

    def test_backlog_beats_historical_miss_rate(self):
        rows = "1,A,90,70\n2,B,90,\n3,B,90,10"
        output = report(run_rows(rows))
        self.assertIn("A | missed 1/1 (100%) | overdue 0", output)
        self.assertIn("first in B", output)

    def test_tie_is_explicit(self):
        self.assertIn("first in A, B", report(run_rows("1,B,80,\n2,A,90,")))

    def test_no_eligible_rows(self):
        self.assertIn("missed n/a", report(run_rows("1,A,20,")))

    def test_late_but_cleared(self):
        self.assertIn("Review handoffs", report(run_rows("1,A,80,75")))

    def test_duplicate_across_channels(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            run_rows("1,A,80,\n1,B,90,")

    def test_invalid_snapshots(self):
        for rows in ["", "1,,70,", "1,A,-1,", "1,A,80,90", "1,A,80,-2",
                     "1,A,80", "1,A,80,unknown", "1,A,80,,extra"]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                run_rows(rows)

    def test_invalid_header_and_target(self):
        with self.assertRaisesRegex(ValueError, "header"):
            analyse(StringIO("wrong"), 60)
        with self.assertRaisesRegex(ValueError, "positive"):
            analyse(StringIO(""), 0)
