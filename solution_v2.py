"""
Bài 3 — Phiên bản v2: thêm trường `eligible`.

Thay đổi so với v1:
  - Input có thêm `eligible`: số nguyên trong [0, subtotal] (bắt buộc).
  - MỌI điều kiện và khoản giảm dùng `eligible` thay cho subtotal
    (ngưỡng giảm 520,000, công thức 9%, trần 95,000).
  - Miễn phí giao hàng và tổng thanh toán vẫn dựa trên `subtotal` đầy đủ.
  - Khi eligible == subtotal, kết quả phải giống hệt v1.

Giao diện: giống v1, chỉ thêm `eligible` ở đầu vào.

Chạy:  python solution_v2.py sample_v2.json
       cat sample_v2.json | python solution_v2.py
"""
import json
import sys

MAX_AMOUNT = 1_000_000_000
DISCOUNT_THRESHOLD = 520_000
DISCOUNT_RATE_PERCENT = 9
DISCOUNT_CAP = 95_000
FREE_SHIPPING_THRESHOLD = 1_080_000


def is_valid_amount(value) -> bool:
    """Số nguyên thật (loại bool) trong [0, MAX_AMOUNT]."""
    if isinstance(value, bool) or not isinstance(value, int):
        return False
    return 0 <= value <= MAX_AMOUNT


def calculate_discount(eligible: int) -> int:
    """Giảm 9% eligible, làm tròn xuống, trần 95,000 (dùng eligible, không dùng subtotal)."""
    if eligible <= DISCOUNT_THRESHOLD:
        return 0
    return min(eligible * DISCOUNT_RATE_PERCENT // 100, DISCOUNT_CAP)


def solve_one(item) -> dict:
    if not isinstance(item, dict):
        return {"id": None, "error": "INVALID_INPUT"}

    order_id = item.get("id")
    subtotal = item.get("subtotal")
    shipping = item.get("shipping")
    eligible = item.get("eligible")

    if not is_valid_amount(subtotal) or not is_valid_amount(shipping):
        return {"id": order_id, "error": "INVALID_INPUT"}

    # `eligible` bắt buộc, là số nguyên trong [0, subtotal].
    if not is_valid_amount(eligible) or eligible > subtotal:
        return {"id": order_id, "error": "INVALID_INPUT"}

    automatic_discount = calculate_discount(eligible)
    voucher_discount = 0

    # Miễn phí ship và total vẫn dựa trên subtotal đầy đủ.
    charged_shipping = 0 if subtotal >= FREE_SHIPPING_THRESHOLD else shipping

    total = subtotal - automatic_discount - voucher_discount + charged_shipping

    return {
        "id": order_id,
        "automatic_discount": automatic_discount,
        "voucher_discount": voucher_discount,
        "shipping": charged_shipping,
        "total": total,
    }


def process(rows) -> list:
    if not isinstance(rows, list):
        raise ValueError("Input must be a JSON array")
    return [solve_one(row) for row in rows]


def main(argv) -> None:
    if len(argv) > 1:
        with open(argv[1], encoding="utf-8") as f:
            rows = json.load(f)
    else:
        rows = json.load(sys.stdin)

    print(json.dumps(process(rows), ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv)
