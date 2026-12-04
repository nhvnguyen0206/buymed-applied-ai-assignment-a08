import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bai2_v1  # noqa: E402
import bai3_v2  # noqa: E402

SAMPLE_V1 = HERE.parent / "A08" / "sample_v1.json"
SAMPLE_V2 = HERE.parent / "A08" / "sample_v2.json"


def run(subtotal, shipping, eligible):
    return bai3_v2.solve({"id": "X", "subtotal": subtotal, "shipping": shipping, "eligible": eligible})


class TestRules(unittest.TestCase):
    def test_sample_v2(self):
        items = json.loads(SAMPLE_V2.read_text(encoding="utf-8"))
        totals = {r["id"]: r["total"] for r in [bai3_v2.solve(i) for i in items]}
        self.assertEqual(totals, {"S1": 30000, "S2": 30001, "S3": 589999})

    def test_discount_uses_eligible_not_subtotal(self):
        # v1 se giam 88,000 (800,000 x 11%), v2 voi eligible = 500,000 thi khong giam
        r = run(800_000, 30_000, 500_000)
        self.assertEqual(r["automatic_discount"], 0)
        self.assertEqual(r["total"], 830_000)

    def test_discount_amount_based_on_eligible(self):
        r = run(800_000, 30_000, 600_000)
        self.assertEqual(r["automatic_discount"], 66_000)
        self.assertEqual(r["total"], 800_000 - 66_000 + 30_000)

    def test_threshold_on_eligible(self):
        self.assertEqual(run(2_000_000, 0, 560_000)["automatic_discount"], 0)
        self.assertEqual(run(2_000_000, 0, 560_001)["automatic_discount"], 61_600)

    def test_cap_on_eligible(self):
        self.assertEqual(run(5_000_000, 0, 954_545)["automatic_discount"], 104_999)
        self.assertEqual(run(5_000_000, 0, 954_546)["automatic_discount"], 105_000)
        self.assertEqual(run(5_000_000, 0, 5_000_000)["automatic_discount"], 105_000)

    def test_free_shipping_still_uses_subtotal(self):
        r = run(1_140_000, 30_000, 100_000)   # eligible nho nhung subtotal du de mien phi ship
        self.assertEqual(r["shipping"], 0)
        self.assertEqual(r["automatic_discount"], 0)
        self.assertEqual(r["total"], 1_140_000)
        self.assertEqual(run(1_139_999, 30_000, 1_139_999)["shipping"], 30_000)

    def test_total_uses_full_subtotal(self):
        r = run(2_000_000, 40_000, 560_001)
        self.assertEqual(r["total"], 2_000_000 - 61_600)

    def test_eligible_zero(self):
        r = run(900_000, 30_000, 0)
        self.assertEqual((r["automatic_discount"], r["shipping"], r["total"]), (0, 30_000, 930_000))

    def test_voucher_always_zero(self):
        self.assertEqual(run(2_000_000, 0, 1_000_000)["voucher_discount"], 0)


class TestInvalid(unittest.TestCase):
    def test_eligible_invalid_values(self):
        bad = [True, False, "50", None, 1.5, 50.0, -1, 101]   # 101 > subtotal (100)
        for b in bad:
            item = {"id": "a", "subtotal": 100, "shipping": 0, "eligible": b}
            self.assertEqual(bai3_v2.solve(item), {"id": "a", "error": "INVALID_INPUT"}, item)

    def test_eligible_missing(self):
        item = {"id": "a", "subtotal": 100, "shipping": 0}
        self.assertEqual(bai3_v2.solve(item), {"id": "a", "error": "INVALID_INPUT"})

    def test_eligible_equal_subtotal_is_valid(self):
        self.assertNotIn("error", run(100, 0, 100))

    def test_subtotal_and_shipping_still_validated(self):
        bad = [True, "1", None, 1.5, -1, 1_000_000_001]
        for b in bad:
            self.assertEqual(bai3_v2.solve({"id": "a", "subtotal": b, "shipping": 0, "eligible": 0})["error"], "INVALID_INPUT")
            self.assertEqual(bai3_v2.solve({"id": "a", "subtotal": 100, "shipping": b, "eligible": 0})["error"], "INVALID_INPUT")

    def test_error_does_not_stop_array(self):
        items = [{"id": "bad", "subtotal": 10, "shipping": 1, "eligible": 11},
                 {"id": "ok", "subtotal": 10, "shipping": 1, "eligible": 10}]
        out = [bai3_v2.solve(i) for i in items]
        self.assertEqual(out[0], {"id": "bad", "error": "INVALID_INPUT"})
        self.assertEqual(out[1]["total"], 11)


class TestBackwardCompatibility(unittest.TestCase):
    def test_v2_equals_v1_when_eligible_equals_subtotal(self):
        values = (list(range(0, 1_400_000, 991)) + list(range(559_990, 560_020))
                  + list(range(954_540, 954_552)) + list(range(1_139_990, 1_140_010)) + [10**9])
        for s in values:
            for sh in (0, 30_000):
                a = bai2_v1.solve({"id": "i", "subtotal": s, "shipping": sh})
                b = bai3_v2.solve({"id": "i", "subtotal": s, "shipping": sh, "eligible": s})
                self.assertEqual(a, b, (s, sh))

    def test_sample_v1_and_v2_same_result(self):
        d1 = json.loads(SAMPLE_V1.read_text(encoding="utf-8"))
        d2 = json.loads(SAMPLE_V2.read_text(encoding="utf-8"))
        self.assertEqual([bai2_v1.solve(i) for i in d1], [bai3_v2.solve(i) for i in d2])

    def test_eligible_never_increases_discount(self):
        for s in (600_000, 1_000_000, 2_000_000):
            full = run(s, 0, s)["automatic_discount"]
            for e in range(0, s + 1, 50_021):
                self.assertLessEqual(run(s, 0, e)["automatic_discount"], full)


class TestCommandLine(unittest.TestCase):
    def test_file_and_stdin_give_same_result(self):
        script = str(HERE / "bai3_v2.py")
        a = subprocess.run([sys.executable, script, str(SAMPLE_V2)], capture_output=True, text=True)
        b = subprocess.run([sys.executable, script], input=SAMPLE_V2.read_text(encoding="utf-8"),
                           capture_output=True, text=True)
        self.assertEqual(a.returncode, 0)
        self.assertEqual(json.loads(a.stdout), json.loads(b.stdout))
        self.assertEqual(len(json.loads(a.stdout)), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)