"""
Kiểm thử cho Bài 1 (clean_data).

Chạy:  python -m unittest -v test_clean_data.py
Kiểm tra: parse_amount + kết quả tổng hợp trên đúng file orders.csv của đề.
"""
import os
import tempfile
import unittest

import clean_data


class TestParseAmount(unittest.TestCase):
    def test_valid_values(self):
        self.assertEqual(clean_data.parse_amount("0"), (0, None))  # 0 hợp lệ
        self.assertEqual(clean_data.parse_amount("120000"), (120000, None))
        self.assertEqual(clean_data.parse_amount(" 26 "), (26, None))

    def test_missing_or_malformed(self):
        self.assertEqual(clean_data.parse_amount(""), (None, "MISSING_AMOUNT"))
        self.assertEqual(clean_data.parse_amount("   "), (None, "MISSING_AMOUNT"))
        self.assertEqual(clean_data.parse_amount(None), (None, "MISSING_AMOUNT"))
        self.assertEqual(clean_data.parse_amount("abc"), (None, "MISSING_AMOUNT"))
        self.assertEqual(clean_data.parse_amount("1.5"), (None, "MISSING_AMOUNT"))

    def test_negative(self):
        self.assertEqual(clean_data.parse_amount("-100"), (None, "NEGATIVE_AMOUNT"))


class TestFullDataset(unittest.TestCase):
    """Chạy pipeline thật trên orders.csv và đối chiếu số liệu đã tính tay."""

    def test_expected_summary(self):
        import csv
        import json

        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                # Dùng orders.csv gốc của đề.
                clean_data.INPUT_CSV = os.path.join(
                    os.path.dirname(os.path.abspath(__file__)), "orders.csv"
                )
                clean_data.main()

                with open("summary.json", encoding="utf-8") as f:
                    summary = json.load(f)
                with open("excluded.csv", newline="", encoding="utf-8") as f:
                    excluded = list(csv.DictReader(f))
                with open("clean.csv", newline="", encoding="utf-8") as f:
                    clean = list(csv.DictReader(f))
            finally:
                os.chdir(cwd)

        self.assertEqual(summary["valid_orders"], 20)
        self.assertEqual(len(clean), 20)
        self.assertEqual(len(excluded), 30)
        self.assertEqual(summary["revenue_vnd"], 9_849_600)
        self.assertEqual(summary["revenue_by_customer"]["C07"], 2_529_600)

        reasons = [r["reason"] for r in excluded]
        self.assertEqual(reasons.count("DUPLICATE"), 5)
        self.assertEqual(reasons.count("CURRENCY"), 1)
        self.assertEqual(reasons.count("NEGATIVE_AMOUNT"), 1)
        self.assertEqual(reasons.count("MISSING_AMOUNT"), 1)
        self.assertEqual(reasons.count("STATUS"), 22)


if __name__ == "__main__":
    unittest.main()
