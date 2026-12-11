"""
Bài 1 — Làm sạch orders.csv và tạo báo cáo đúng.

Quy tắc (theo đúng thứ tự ưu tiên trong đề):
  1. DUPLICATE       : order_id đã xuất hiện ở dòng trước -> bỏ dòng này
  2. STATUS          : chỉ giữ COMPLETED
  3. MISSING_AMOUNT  : amount rỗng / không phải số nguyên
  4. NEGATIVE_AMOUNT : amount < 0
  5. CURRENCY        : chỉ nhận VND, USD

Lưu ý:
  - amount = 0 là HỢP LỆ (không được bỏ qua).
  - 1 USD = 24,600 VND.
  - "row" trong excluded.csv là số dòng thật của file CSV (header = dòng 1).
  - Không tự điền dữ liệu thiếu.

Chạy:  python clean_data.py
Kết quả: clean.csv, excluded.csv, summary.json
"""
import csv
import json
import re
from collections import OrderedDict

INPUT_CSV = "orders.csv"
USD_TO_VND = 24_600
SUPPORTED_CURRENCIES = {"VND", "USD"}
INT_RE = re.compile(r"^-?\d+$")


def parse_amount(raw: str):
    """Trả về (amount, reason). amount=None nếu dòng bị loại vì số tiền."""
    text = (raw or "").strip()
    # Rỗng hoặc không phải số nguyên -> coi là thiếu/không hợp lệ.
    # (Đề chỉ có 5 lý do; dữ liệu mẫu chỉ có trường hợp rỗng.)
    if text == "" or not INT_RE.match(text):
        return None, "MISSING_AMOUNT"
    value = int(text)
    if value < 0:
        return None, "NEGATIVE_AMOUNT"
    return value, None


def main():
    clean_rows = []          # order_id, customer_id, revenue_vnd
    excluded_rows = []       # row, order_id, reason
    seen_order_ids = set()
    revenue_by_customer = OrderedDict()

    with open(INPUT_CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        # enumerate từ 2 vì header là dòng 1
        for row_number, row in enumerate(reader, start=2):
            order_id = (row.get("order_id") or "").strip()
            customer_id = (row.get("customer_id") or "").strip()
            status = (row.get("status") or "").strip()
            currency = (row.get("currency") or "").strip().upper()

            # 1) Trùng order_id: chỉ giữ dòng đầu tiên.
            if order_id in seen_order_ids:
                excluded_rows.append((row_number, order_id, "DUPLICATE"))
                continue
            seen_order_ids.add(order_id)

            # 2) Chỉ tính đơn COMPLETED.
            if status != "COMPLETED":
                excluded_rows.append((row_number, order_id, "STATUS"))
                continue

            # 3) + 4) Số tiền: bắt buộc số nguyên không âm, giữ cả giá trị 0.
            amount, amount_reason = parse_amount(row.get("amount"))
            if amount_reason:
                excluded_rows.append((row_number, order_id, amount_reason))
                continue

            # 5) Tiền tệ: chỉ VND/USD.
            if currency not in SUPPORTED_CURRENCIES:
                excluded_rows.append((row_number, order_id, "CURRENCY"))
                continue

            revenue_vnd = amount if currency == "VND" else amount * USD_TO_VND
            clean_rows.append((order_id, customer_id, revenue_vnd))
            revenue_by_customer[customer_id] = (
                revenue_by_customer.get(customer_id, 0) + revenue_vnd
            )

    # --- Ghi clean.csv ---
    with open("clean.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["order_id", "customer_id", "revenue_vnd"])
        writer.writerows(clean_rows)

    # --- Ghi excluded.csv ---
    with open("excluded.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["row", "order_id", "reason"])
        writer.writerows(excluded_rows)

    # --- Ghi summary.json ---
    summary = {
        "valid_orders": len(clean_rows),
        "revenue_vnd": sum(r[2] for r in clean_rows),
        # Sắp xếp key để kết quả ổn định, dễ đối chiếu.
        "revenue_by_customer": dict(sorted(revenue_by_customer.items())),
    }
    with open("summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"\nExcluded rows: {len(excluded_rows)}")
    print(f"Total data rows: {len(clean_rows) + len(excluded_rows)}")


if __name__ == "__main__":
    main()
