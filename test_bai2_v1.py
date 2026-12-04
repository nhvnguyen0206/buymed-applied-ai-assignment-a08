import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bai2_v1  

SAMPLE = HERE.parent / "A08" / "sample_v1.json"


def run(subtotal, shipping):
    return bai2_v1.solve({"id": "X", "subtotal": subtotal, "shipping": shipping})


class TestRules(unittest.TestCase):
    def test_sample_v1(self):
        items = json.loads(SAMPLE.read_text(encoding="utf-8"))
        totals = {r["id"]: r["total"] for r in [bai2_v1.solve(i) for i in items]}
        self.assertEqual(totals, {"S1": 30000, "S2": 30001, "S3": 589999})

    def test_no_discount_at_560000(self):
        self.assertEqual(run(560_000, 30_000)["automatic_discount"], 0)

    def test_discount_above_560000(self):
        r = run(560_001, 30_000)
        self.assertEqual(r["automatic_discount"], 61_600) 
        self.assertEqual(r["total"], 560_001 - 61_600 + 30_000)

    def test_round_down(self):
        self.assertEqual(run(600_009, 0)["automatic_discount"], 66_000)  

    def test_discount_cap(self):
        self.assertEqual(run(954_545, 0)["automatic_discount"], 104_999)
        self.assertEqual(run(954_546, 0)["automatic_discount"], 105_000)
        self.assertEqual(run(1_000_000, 0)["automatic_discount"], 105_000)

    def test_no_discount_on_shipping(self):
        r = run(800_000, 50_000)
        self.assertEqual(r["total"], 800_000 - 88_000 + 50_000)

    def test_free_shipping_threshold(self):
        self.assertEqual(run(1_139_999, 30_000)["shipping"], 30_000)
        r = run(1_140_000, 30_000)
        self.assertEqual(r["shipping"], 0)
        self.assertEqual(r["total"], 1_140_000 - 105_000)  # mien ship theo subtotal truoc giam

    def test_voucher_always_zero(self):
        for s in (0, 560_001, 2_000_000):
            self.assertEqual(run(s, 0)["voucher_discount"], 0)

    def test_zero_is_valid(self):
        r = run(0, 0)
        self.assertEqual(r["total"], 0)
        self.assertNotIn("error", r)

    def test_max_value_is_valid(self):
        self.assertNotIn("error", run(1_000_000_000, 1_000_000_000))

    def test_extra_fields_ignored(self):
        r = bai2_v1.solve({"id": "E", "subtotal": 100, "shipping": 5, "note": "x", "voucher": 99999})
        self.assertEqual(r["total"], 105)
        self.assertEqual(r["voucher_discount"], 0)


class TestInvalid(unittest.TestCase):
    def test_invalid_values(self):
        bad = [True, False, "100", "", None, 1.5, 5.0, -1, 1_000_000_001]
        for b in bad:
            for item in ({"id": "a", "subtotal": b, "shipping": 0},
                         {"id": "a", "subtotal": 0, "shipping": b}):
                self.assertEqual(bai2_v1.solve(item), {"id": "a", "error": "INVALID_INPUT"}, item)

    def test_missing_fields(self):
        self.assertEqual(bai2_v1.solve({"id": "a", "shipping": 0}), {"id": "a", "error": "INVALID_INPUT"})
        self.assertEqual(bai2_v1.solve({"id": "a", "subtotal": 0}), {"id": "a", "error": "INVALID_INPUT"})

    def test_error_does_not_stop_array(self):
        items = [{"id": "bad", "subtotal": True, "shipping": 1},
                 {"id": "ok", "subtotal": 10, "shipping": 1}]
        out = [bai2_v1.solve(i) for i in items]
        self.assertEqual(out[0], {"id": "bad", "error": "INVALID_INPUT"})
        self.assertEqual(out[1]["total"], 11)
        self.assertEqual([r["id"] for r in out], ["bad", "ok"])


class TestCommandLine(unittest.TestCase):
    def test_file_and_stdin_give_same_result(self):
        script = str(HERE / "bai2_v1.py")
        a = subprocess.run([sys.executable, script, str(SAMPLE)], capture_output=True, text=True)
        b = subprocess.run([sys.executable, script], input=SAMPLE.read_text(encoding="utf-8"),
                           capture_output=True, text=True)
        self.assertEqual(a.returncode, 0)
        self.assertEqual(json.loads(a.stdout), json.loads(b.stdout))
        self.assertEqual(len(json.loads(a.stdout)), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)