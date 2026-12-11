# A06 — Bài thực hành

Bài làm gồm 3 phần: làm sạch dữ liệu (Bài 1), tính thanh toán v1 (Bài 2) và v2 (Bài 3).

## Cấu trúc

| File | Mô tả |
|---|---|
| `clean_data.py` | Pipeline Bài 1: đọc `orders.csv`, sinh 3 file kết quả |
| `clean.csv` | Đơn hợp lệ: `order_id, customer_id, revenue_vnd` |
| `excluded.csv` | Dòng bị loại: `row, order_id, reason` |
| `summary.json` | `valid_orders`, `revenue_vnd`, `revenue_by_customer` |
| `solution_v1.py` | Bài 2 — phiên bản v1 |
| `solution_v2.py` | Bài 3 — phiên bản v2 (thêm `eligible`) |
| `test_solution.py` | Test cho v1/v2 + kiểm tra v2 tương đương v1 khi `eligible = subtotal` |
| `test_clean_data.py` | Test cho Bài 1 (parse + đối chiếu số liệu trên data thật) |
| `output_v1_sample.json`, `output_v2_sample.json` | Kết quả chạy thực tế trên file mẫu |

## Cách chạy

Yêu cầu: Python 3.8+ (không cần thư viện ngoài).

```bash
# Bài 1 — tạo clean.csv / excluded.csv / summary.json
python clean_data.py

# Bài 2 — v1
python solution_v1.py sample_v1.json
cat sample_v1.json | python solution_v1.py      # hoặc đọc từ stdin

# Bài 3 — v2
python solution_v2.py sample_v2.json

# Toàn bộ kiểm thử
python -m unittest -v test_solution.py test_clean_data.py
```

Kết quả test: **25/25 pass**.

---

## Bài 1 — Kết quả và phân tích

### Kết quả thực tế

```
valid_orders = 20
revenue_vnd  = 9,849,600
revenue_by_customer:
  C01 =   530,000
  C02 = 2,160,000
  C03 = 1,790,000
  C04 = 1,180,000
  C05 = 1,030,000
  C06 =   630,000
  C07 = 2,529,600
```

50 dòng dữ liệu → 20 đơn hợp lệ, 30 dòng bị loại:
`STATUS` 22, `DUPLICATE` 5, `CURRENCY` 1, `NEGATIVE_AMOUNT` 1, `MISSING_AMOUNT` 1.

### Báo cáo nháp sai ở đâu

`report.txt` ghi **50 dòng, doanh thu 21,830,152 VND**. Con số này đúng bằng **tổng thô mọi cột `amount`** (kể cả dòng bị loại và bỏ qua 2 dòng amount rỗng), nên sai ở các điểm:

1. **Không lọc trạng thái** — cộng cả `PENDING`, `CANCELLED`, `REFUNDED`, chỉ được tính `COMPLETED`.
2. **Không khử trùng** — 5 `order_id` bị lặp bị cộng nhiều lần.
3. **Không quy đổi ngoại tệ** — cộng thẳng `26` USD và `200` EUR như thể là VND (đúng phải là 26 × 24,600 = 639,600 VND cho USD; EUR không được hỗ trợ nên loại).
4. **Cộng cả số âm và số thiếu** — `-100` bị trừ vào tổng, 2 dòng amount rỗng bị bỏ qua một cách tùy tiện thay vì ghi nhận lý do.
5. **Kết luận sai về lợi nhuận/ngân sách** — doanh thu cao nhất **không** đồng nghĩa lợi nhuận cao nhất.

### Khách hàng doanh thu cao nhất

**C07 = 2,529,600 VND** (đến từ O006 quy đổi USD, O020, O013).

### Có xác định được lợi nhuận / phân bổ ngân sách không?

**Không.** Dữ liệu chỉ có doanh thu, thiếu:
- giá vốn / chi phí hàng bán (COGS) và chi phí vận hành;
- chi phí ưu đãi, tỷ lệ hoàn/hủy, chi phí phục vụ khách;
- biên lợi nhuận theo sản phẩm/khách, lịch sử mua, tiềm năng tăng trưởng.

Vì vậy **không thể** suy ra lợi nhuận, và việc "cấp toàn bộ ngân sách cho khách doanh thu cao nhất" là kết luận không có cơ sở. Muốn phân bổ ngân sách cần thêm: COGS/chi phí, biên lợi nhuận, giá trị vòng đời khách hàng (LTV), tần suất và độ mới của giao dịch, mục tiêu chiến dịch (giữ chân / tăng giá trị đơn / giành lại khách).

### Cách đối chiếu kết quả

- **Đối chiếu tổng:** `revenue_vnd` phải bằng tổng cột `revenue_vnd` trong `clean.csv`, và `valid_orders` bằng số dòng `clean.csv`.
- **Đối chiếu loại trừ:** `valid_orders + số dòng excluded = 50` (đã kiểm tra: 20 + 30 = 50).
- **Kiểm tra theo khách:** tổng `revenue_by_customer` phải bằng `revenue_vnd` (đã kiểm tra: 9,849,600).
- **Kiểm tra thủ công vài dòng đại diện:** O006 (USD), O018 (âm), O024 (EUR), O012 (rỗng + trùng), O030 (amount 0 vẫn hợp lệ).
- Bộ test `test_clean_data.py` khóa lại các con số trên để tránh hồi quy.

---

## Bài 2 — v1

Công thức: `total = subtotal − automatic_discount − voucher_discount + shipping_sau_miễn_giảm`.

- Giảm giá: chỉ khi `subtotal > 520,000`; `discount = min(floor(subtotal × 9 / 100), 95,000)`. Dùng số nguyên `subtotal * 9 // 100` để làm tròn xuống chính xác, tránh sai số float.
- Miễn ship: `subtotal >= 1,080,000` (xét **trước** giảm).
- Validate: `subtotal`, `shipping` là `int` thật (loại `bool`), trong `[0, 1e9]`; sai → `{"id", "error": "INVALID_INPUT"}`. Một đơn sai không dừng mảng.

Các điểm biên đã test: 520,000 (không giảm) vs 520,001 (giảm 46,800); làm tròn xuống (555,555 → 49,999); trần 95,000; 1,079,999 vs 1,080,000; giảm không áp lên ship; `voucher_discount` luôn 0; amount 0 hợp lệ.

## Bài 3 — v2 (`eligible`)

Thay đổi:
- Thêm `eligible`: bắt buộc, số nguyên trong `[0, subtotal]`.
- **Mọi điều kiện và khoản giảm dùng `eligible`**: ngưỡng 520,000, công thức 9%, trần 95,000.
- **Miễn phí ship và `total` vẫn dùng `subtotal` đầy đủ**.
- Giữ nguyên validate và giao diện JSON.

Không làm hỏng hành vi cũ: `test_solution.py` có lớp `TestV2EquivalentToV1`, so sánh v2 với v1 trên 11 ca biên và **500 ca ngẫu nhiên (seed cố định)** khi `eligible = subtotal` — tất cả trùng khớp.

Ví dụ: `subtotal = 2,000,000, eligible = 0` → không giảm, nhưng vẫn miễn ship vì `subtotal ≥ 1,080,000`; `total = 2,000,000`.

---

## Giả định và giới hạn

- **Bài 1:** đề chỉ định 5 lý do loại. Amount rỗng hoặc không phải số nguyên (ví dụ `"abc"`, `"1.5"`) được xếp vào `MISSING_AMOUNT` vì dữ liệu mẫu không có dạng này và đề không có mã lỗi riêng. Số nguyên âm xếp `NEGATIVE_AMOUNT`. Thứ tự ưu tiên áp dụng đúng như đề, nên một dòng vừa trùng vừa thiếu tiền sẽ ghi `DUPLICATE`.
- Quy đổi USD dùng đúng tỷ giá đề cho (24,600), làm tròn không cần vì kết quả là số nguyên.
- **Bài 2/3:** trường `shipping` trong kết quả là **phí giao hàng thực thu sau miễn giảm** (0 nếu được miễn), khớp với cách tính `total`. Giữ nguyên `id` của input; với phần tử không phải object, trả `id = null` + `INVALID_INPUT` (trường hợp ngoài đề, chỉ để chương trình không crash). Không kiểm tra tính duy nhất của `id` vì đề nói input đã đảm bảo duy nhất.
- Không làm giao diện/CSDL/cloud theo đúng yêu cầu.

## Cách sử dụng AI

Có dùng AI để: đọc và hệ thống hóa yêu cầu, soạn code khung, sinh bộ test biên và kiểm tra chéo kết quả Bài 1. Toàn bộ code đã được chạy thật, đối chiếu số liệu thủ công (tổng doanh thu, số dòng loại theo từng lý do, top khách hàng) và chạy lại toàn bộ test (25/25 pass) trước khi nộp. Tôi có thể giải thích từng quy tắc và từng ca kiểm thử khi trao đổi.
