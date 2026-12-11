"""
Bài 2 — Phiên bản v1: tính thanh toán.

Quy tắc (đơn vị VND):
  - subtotal > 520,000  : giảm 9% subtotal, làm tròn XUỐNG, tối đa 95,000.
                          Không giảm trên phí giao hàng.
  - subtotal >= 1,080,000: miễn phí giao hàng (xét subtotal TRƯỚC giảm).
  - voucher_discount luôn = 0.
  - subtotal/shipping: số nguyên 0..1,000,000,000.
    Không nhận bool, chuỗi, null, số thập phân -> error=INVALID_INPUT.
  - total = subtotal - automatic_discount - voucher_discount + shipping(sau miễn giảm)

Giao diện: đọc mảng JSON từ file (argv[1]) hoặc stdin, in ra mảng JSON.
Một phần tử sai KHÔNG được làm dừng cả mảng.

Chạy:  python solution_v1.py sample_v1.json
       cat sample_v1.json | python solution_v1.py
"""
import json
import sys

MAX_AMOUNT = 1_000_000_000
DISCOUNT_THRESHOLD = 520_000      # phải LỚN HƠN ngưỡng mới giảm
DISCOUNT_RATE_PERCENT = 9
DISCOUNT_CAP = 95_000
FREE_SHIPPING_THRESHOLD = 1_080_000


def is_valid_amount(value) -> bool:
    """Số nguyên thật (loại bool) trong [0, MAX_AMOUNT]."""
    # bool là lớp con của int trong Python -> phải loại tường minh.
    if isinstance(value, bool) or not isinstance(value, int):
        return False
    return 0 <= value <= MAX_AMOUNT


def calculate_discount(subtotal: int) -> int:
    """Giảm 9% subtotal, làm tròn xuống, trần 95,000. Dùng số nguyên để tránh sai số float."""
    if subtotal <= DISCOUNT_THRESHOLD:
        return 0
    # subtotal * 9 // 100 chính là floor(subtotal * 0.09) với số nguyên.
    return min(subtotal * DISCOUNT_RATE_PERCENT // 100, DISCOUNT_CAP)


def solve_one(item) -> dict:
    """Xử lý một phần tử. Trả dict kết quả hoặc dict chỉ có id + error."""
    # Phòng thủ: phần tử không phải object -> vẫn giữ được id nếu có, báo lỗi.
    if not isinstance(item, dict):
        return {"id": None, "error": "INVALID_INPUT"}

    order_id = item.get("id")
    subtotal = item.get("subtotal")
    shipping = item.get("shipping")

    # Validate: trường dư bị bỏ qua, chỉ 2 trường này bắt buộc hợp lệ.
    if not is_valid_amount(subtotal) or not is_valid_amount(shipping):
        return {"id": order_id, "error": "INVALID_INPUT"}

    automatic_discount = calculate_discount(subtotal)
    voucher_discount = 0  # Luôn bằng 0 theo đề.

    # Miễn phí giao hàng dựa trên subtotal đầy đủ (trước giảm).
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
    """Xử lý cả mảng; lỗi ở một phần tử không ảnh hưởng phần tử khác."""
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
