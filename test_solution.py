"""
Bộ kiểm thử tự động cho Bài 2 (v1) và Bài 3 (v2).

Chạy:  python -m unittest -v test_solution.py
Không cần thư viện ngoài.
"""
import unittest

import solution_v1 as v1
import solution_v2 as v2


class TestV1Validation(unittest.TestCase):
    def assertInvalid(self, item):
        self.assertEqual(v1.solve_one(item), {"id": item.get("id"), "error": "INVALID_INPUT"})

    def test_rejects_bool(self):
        self.assertInvalid({"id": "x", "subtotal": True, "shipping": 0})
        self.assertInvalid({"id": "x", "subtotal": 0, "shipping": False})

    def test_rejects_string_null_float(self):
        self.assertInvalid({"id": "x", "subtotal": "520000", "shipping": 0})
        self.assertInvalid({"id": "x", "subtotal": 0, "shipping": None})
        self.assertInvalid({"id": "x", "subtotal": 520000.0, "shipping": 0})

    def test_rejects_out_of_range(self):
        self.assertInvalid({"id": "x", "subtotal": -1, "shipping": 0})
        self.assertInvalid({"id": "x", "subtotal": 0, "shipping": -1})
        self.assertInvalid({"id": "x", "subtotal": 1_000_000_001, "shipping": 0})
        self.assertInvalid({"id": "x", "subtotal": 0, "shipping": 1_000_000_001})

    def test_accepts_boundaries(self):
        self.assertEqual(v1.solve_one({"id": "x", "subtotal": 0, "shipping": 0})["total"], 0)
        self.assertEqual(
            v1.solve_one({"id": "x", "subtotal": 1_000_000_000, "shipping": 0})["total"],
            1_000_000_000 - 95_000,
        )

    def test_invalid_order_does_not_stop_array(self):
        rows = [
            {"id": "bad", "subtotal": "oops", "shipping": 0},
            {"id": "ok", "subtotal": 0, "shipping": 30_000},
        ]
        result = v1.process(rows)
        self.assertEqual(result[0], {"id": "bad", "error": "INVALID_INPUT"})
        self.assertEqual(result[1]["total"], 30_000)


class TestV1Rules(unittest.TestCase):
    def test_no_discount_at_threshold(self):
        # 520,000 KHÔNG lớn hơn ngưỡng -> không giảm.
        r = v1.solve_one({"id": "a", "subtotal": 520_000, "shipping": 30_000})
        self.assertEqual(r["automatic_discount"], 0)
        self.assertEqual(r["total"], 550_000)

    def test_discount_just_above_threshold(self):
        r = v1.solve_one({"id": "a", "subtotal": 520_001, "shipping": 30_000})
        self.assertEqual(r["automatic_discount"], 46_800)  # floor(46800.09)
        self.assertEqual(r["total"], 520_001 - 46_800 + 30_000)

    def test_discount_rounds_down(self):
        r = v1.solve_one({"id": "a", "subtotal": 555_555, "shipping": 0})
        self.assertEqual(r["automatic_discount"], 49_999)  # floor(49,999.95)

    def test_discount_cap(self):
        r = v1.solve_one({"id": "a", "subtotal": 2_000_000, "shipping": 0})
        self.assertEqual(r["automatic_discount"], 95_000)

    def test_discount_applies_to_subtotal_not_shipping(self):
        # Nếu giảm cả shipping, total sẽ nhỏ hơn giá trị dưới đây.
        r = v1.solve_one({"id": "a", "subtotal": 600_000, "shipping": 50_000})
        self.assertEqual(r["automatic_discount"], 54_000)
        self.assertEqual(r["total"], 600_000 - 54_000 + 50_000)

    def test_free_shipping_threshold(self):
        self.assertEqual(
            v1.solve_one({"id": "a", "subtotal": 1_079_999, "shipping": 30_000})["shipping"],
            30_000,
        )
        self.assertEqual(
            v1.solve_one({"id": "a", "subtotal": 1_080_000, "shipping": 30_000})["shipping"], 0
        )

    def test_free_shipping_based_on_pre_discount_subtotal(self):
        # subtotal >= 1,080,000 thì miễn ship dù sau giảm thấp hơn ngưỡng.
        r = v1.solve_one({"id": "a", "subtotal": 1_080_000, "shipping": 30_000})
        self.assertEqual(r["automatic_discount"], 95_000)
        self.assertEqual(r["shipping"], 0)
        self.assertEqual(r["total"], 985_000)

    def test_voucher_always_zero(self):
        r = v1.solve_one({"id": "a", "subtotal": 100, "shipping": 0})
        self.assertEqual(r["voucher_discount"], 0)

    def test_zero_amount_is_kept(self):
        r = v1.solve_one({"id": "a", "subtotal": 0, "shipping": 0})
        self.assertEqual(r["total"], 0)


class TestV2Rules(unittest.TestCase):
    def assertInvalid(self, item):
        self.assertEqual(v2.solve_one(item), {"id": item.get("id"), "error": "INVALID_INPUT"})

    def test_eligible_required(self):
        self.assertInvalid({"id": "x", "subtotal": 600_000, "shipping": 0})

    def test_eligible_must_be_int_and_in_range(self):
        self.assertInvalid({"id": "x", "subtotal": 600_000, "shipping": 0, "eligible": "600000"})
        self.assertInvalid({"id": "x", "subtotal": 600_000, "shipping": 0, "eligible": True})
        self.assertInvalid({"id": "x", "subtotal": 600_000, "shipping": 0, "eligible": -1})
        self.assertInvalid({"id": "x", "subtotal": 600_000, "shipping": 0, "eligible": 600_001})

    def test_discount_uses_eligible(self):
        # eligible thấp -> không giảm, dù subtotal lớn.
        r = v2.solve_one({"id": "a", "subtotal": 2_000_000, "shipping": 30_000, "eligible": 0})
        self.assertEqual(r["automatic_discount"], 0)
        self.assertEqual(r["shipping"], 0)  # miễn ship vẫn theo subtotal
        self.assertEqual(r["total"], 2_000_000)

    def test_free_shipping_uses_subtotal(self):
        r = v2.solve_one(
            {"id": "a", "subtotal": 1_080_000, "shipping": 30_000, "eligible": 400_000}
        )
        self.assertEqual(r["automatic_discount"], 0)
        self.assertEqual(r["shipping"], 0)
        self.assertEqual(r["total"], 1_080_000)

    def test_total_uses_subtotal(self):
        r = v2.solve_one(
            {"id": "a", "subtotal": 700_000, "shipping": 20_000, "eligible": 600_000}
        )
        self.assertEqual(r["automatic_discount"], 54_000)  # 9% của 600,000
        self.assertEqual(r["total"], 700_000 - 54_000 + 20_000)


class TestV2EquivalentToV1(unittest.TestCase):
    """Bất biến quan trọng: eligible == subtotal thì v2 phải trùng v1."""

    def test_same_result_when_eligible_equals_subtotal(self):
        cases = [
            (0, 30_000),
            (1, 30_000),
            (519_999, 30_000),
            (520_000, 30_000),
            (520_001, 30_000),
            (555_555, 0),
            (700_000, 20_000),
            (1_079_999, 30_000),
            (1_080_000, 30_000),
            (1_500_000, 45_000),
            (2_000_000, 0),
        ]
        for subtotal, shipping in cases:
            with self.subTest(subtotal=subtotal, shipping=shipping):
                out_v1 = v1.solve_one(
                    {"id": "x", "subtotal": subtotal, "shipping": shipping}
                )
                out_v2 = v2.solve_one(
                    {
                        "id": "x",
                        "subtotal": subtotal,
                        "shipping": shipping,
                        "eligible": subtotal,
                    }
                )
                self.assertEqual(out_v2, out_v1)

    def test_randomized_equivalence(self):
        # Kiểm tra ngẫu nhiên có seed cố định để tái lập được.
        import random

        rng = random.Random(42)
        for _ in range(500):
            subtotal = rng.randint(0, 1_000_000_000)
            shipping = rng.randint(0, 100_000)
            out_v1 = v1.solve_one({"id": "x", "subtotal": subtotal, "shipping": shipping})
            out_v2 = v2.solve_one(
                {"id": "x", "subtotal": subtotal, "shipping": shipping, "eligible": subtotal}
            )
            self.assertEqual(out_v2, out_v1)


if __name__ == "__main__":
    unittest.main()
