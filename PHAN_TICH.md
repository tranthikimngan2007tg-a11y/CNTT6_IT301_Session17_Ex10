# Phân tích và thiết kế: bảng thi đua tài xế

## 1. Input / Output

Quy ước: mỗi tài xế là tuple `(mã, tên gọi, số chuyến, điểm hài lòng)`; `drivers` là `list[tuple[str, str, int, float]]`. Các hàm không được sửa list đầu vào của người gọi.

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `valid_drivers` | `drivers: list[tuple[str, str, int, float]]` — list tài xế, có thể rỗng, có thể lẫn bản ghi lỗi | `(hop_le, bo_qua)`: `hop_le` là `list[tuple]` các bản ghi thỏa `0 <= score <= 5` và `trips >= 0`, giữ thứ tự ban đầu; `bo_qua` là `list[str]` thông báo theo thứ tự ban đầu. List rỗng → `([], [])`; mọi bản ghi hợp lệ → `(n tuple, [])` | Bẫy 3: điểm ngoài `0..5` → `bo_qua` có `"Bỏ qua <mã>: điểm <giá trị>"`; điểm hợp lệ nhưng `trips < 0` → `"Bỏ qua <mã>: số chuyến <giá trị>"`; bản ghi vừa sai điểm vừa âm chuyến → chỉ báo lỗi điểm (kiểm tra điểm trước); điểm `0`/`5` và chuyến `0` vẫn hợp lệ; bản ghi lỗi không vào `hop_le`; cả hai list giữ thứ tự gốc; `drivers` không đổi |
| `rank_drivers` | `drivers: list[tuple[str, str, int, float]]` — list tài xế cần xếp (không sửa); `rule: str` — quy tắc, có thể viết hoa/thừa khoảng trắng | `list[str]` là danh sách mã tài xế đã xếp: `"thi đua"` → điểm giảm dần, cùng điểm số chuyến giảm dần, cùng nữa mã tăng dần; `"danh bạ"` → tên giảm dần, cùng tên mã tăng dần. Rỗng → `[]`. Ví dụ với `DRIVERS`: `thi đua` → `['TX098','TX117','TX150','TX204','TX309','TX221']`; `danh bạ` → `['TX221','TX150','TX204','TX309','TX117','TX098']` | Bẫy 1: ba tầng bằng nhau — cùng điểm & cùng chuyến thì mã nhỏ trước; cùng điểm khác chuyến thì chuyến lớn trước. Bẫy 2: cùng tên thì mã tăng dần dù tên đang giảm dần (`TX150` trước `TX204`). Bẫy 4: `" THI ĐUA "`, `"Thi Đua"` được chuẩn hóa và nhận; rule không thuộc `RULES` → trả về **chuỗi** `"Quy tắc không hợp lệ: <rule sau normalize>"` (ví dụ `"Quy tắc không hợp lệ: doanh thu"`). Bẫy 5: không đổi list đầu vào; 5.000 tài xế xếp `danh bạ` dưới 1 giây |
| `board` | `drivers: list[tuple[str, str, int, float]]` — list tài xế có thể lẫn bản ghi lỗi (không sửa); `rule: str`; `k: int` — số dòng xếp hạng cần lấy, có thể `<= 0` hoặc lớn hơn số tài xế | `list[str]`: tối đa `k` dòng xếp hạng đầu dạng `"<hạng>. <mã> <tên> <điểm> điểm, <chuyến> chuyến"` (hạng bắt đầu từ 1, cách nhau dấu chấm và khoảng trắng), nối sau đó là các dòng `"Bỏ qua ..."` theo thứ tự ban đầu. `k` lớn hơn số tài xế hợp lệ → lấy hết; không có bản ghi lỗi → không có dòng `Bỏ qua`; không có tài xế hợp lệ và `k > 0` → chỉ các dòng `Bỏ qua` (hoặc `[]`) | Bẫy 3: bản ghi lỗi không vào bảng xếp hạng mà nằm ở các dòng `Bỏ qua` cuối bảng. Bẫy 4: `k <= 0` → không có dòng xếp hạng, chỉ có các dòng `Bỏ qua` (không có lỗi thì `[]`); `k = 99` lớn hơn số tài xế → lấy hết (với `DRIVERS` + TX999 được 7 dòng: 6 xếp hạng + 1 bỏ qua); `rule` sai → `["Quy tắc không hợp lệ: <rule sau normalize>"]` (list một dòng, trả ngay kể cả khi `k <= 0`, không lọc/xếp). Bẫy 5: không sửa list đầu vào |

Ghi chú thêm về I/O:

- Thông báo lỗi dùng đúng giá trị trong bản ghi: ví dụ điểm `5.5` → `"Bỏ qua TX999: điểm 5.5"`; chuyến `-2` → `"Bỏ qua TX888: số chuyến -2"`.
- Quy tắc được đưa qua `normalize(rule)` (bỏ khoảng trắng hai đầu, chữ thường) trước khi so với `RULES`; thông báo quy tắc sai dùng đúng chuỗi đã chuẩn hóa đó.

## 2. Khóa cho quy tắc thi đua

Quy tắc `thi đua`: điểm hài lòng giảm dần → cùng điểm thì số chuyến giảm dần → cùng nữa thì mã tăng dần.

Dùng **một lượt** `sorted` với khóa tuple (mặc định xếp tăng dần theo khóa):

```python
sorted(drivers, key=lambda d: (-d[3], -d[2], d[0]))
```

Trong tuple `(mã, tên, số chuyến, điểm)`: `d[0]` = mã, `d[1]` = tên, `d[2]` = số chuyến, `d[3]` = điểm.

- `-d[3]`: điểm là số (int/float), đổi dấu để phép xếp tăng dần biến thành điểm **giảm dần** — điểm càng lớn thì `-điểm` càng nhỏ (âm hơn) nên đứng trước. Ví dụ 4.9 → -4.9 đứng trước 4.8 → -4.8.
- `-d[2]`: số chuyến là số nguyên, đổi dấu để thành số chuyến **giảm dần** — chuyến nhiều hơn (61) có `-61 < -52` nên đứng trước.
- `d[0]`: mã là chuỗi, **không đổi dấu** để giữ mã **tăng dần** — mã nhỏ hơn đứng trước khi hai tầng trên bằng nhau.

Vì sao đổi dấu được ở đây: hai tiêu chí cần giảm dần (điểm, số chuyến) đều là **số** và phép đổi dấu bảo toàn thứ tự ngược (với mọi `a > b` thì `-a < -b`), nên có thể gộp cả ba tiêu chí vào một khóa tuple và để `sorted` xếp tăng dần bình thường. Python so tuple từ phần tử đầu: `-score` khác nhau quyết định ngay; bằng nhau thì so `-trips`; bằng nữa mới so `d[0]`. Không cần `reverse=True`; nếu dùng `reverse=True` cho cả khóa thì mã cũng bị đảo thành giảm dần, sai quy tắc (đó là lỗi năm ngoái khiến một tài xế mất suất thưởng).

## 3. Danh bạ bằng hai lượt

Quy tắc `danh bạ`: tên gọi giảm dần (theo thứ tự so sánh chuỗi của Python), cùng tên thì mã tài xế tăng dần.

Chuỗi không thể đổi dấu để đảo chiều như số, nên không thể gộp thành một khóa một lượt kiểu `(-score, -trips, code)`. Thay vào đó dựa vào **tính ổn định** của `sorted` (Timsort: các phần tử có khóa bằng nhau giữ nguyên thứ tự trước khi xếp):

- **Lượt 1 (khóa phụ, thứ yếu):** xếp theo **mã tăng dần**: `sorted(drivers, key=lambda d: d[0])`.
- **Lượt 2 (khóa chính, quan trọng hơn):** xếp ổn định kết quả lượt 1 theo **tên giảm dần** bằng `reverse=True`: `sorted(theo_ma, key=lambda d: d[1], reverse=True)`.

**Vì sao lượt phụ làm trước, lượt chính làm sau:** lần xếp cuối cùng quyết định thứ tự chính (tên giảm dần); khi hai phần tử có cùng tên, `sorted` ổn định giữ nguyên thứ tự chúng đang có — nhờ lượt 1 trước đó, thứ tự này đã là mã tăng dần. Nếu xếp tên trước rồi mới xếp mã sau thì mã lại thành khóa chính (sai).

Chạy tay hai lượt trên 6 tài xế hợp lệ của kịch bản:

`DRIVERS = [("TX204","Minh",52,4.8), ("TX117","Khang",61,4.9), ("TX309","Long",48,4.8), ("TX150","Minh",52,4.8), ("TX221","Tâm",40,4.6), ("TX098","Hưng",61,4.9)]`

| Lượt | Khóa | Thứ tự sau lượt |
|---|---|---|
| Ban đầu | — | TX204 Minh, TX117 Khang, TX309 Long, TX150 Minh, TX221 Tâm, TX098 Hưng |
| Lượt 1 (phụ) | `d[0]` — mã tăng dần | TX098 Hưng, TX117 Khang, TX150 Minh, TX204 Minh, TX221 Tâm, TX309 Long |
| Lượt 2 (chính) | `d[1]` — tên giảm dần, `reverse=True`, ổn định | TX221 Tâm, TX150 Minh, TX204 Minh, TX309 Long, TX117 Khang, TX098 Hưng |

Sau lượt 2, thứ tự tên giảm dần là Tâm → Minh → Long → Khang → Hưng; hai tài xế tên Minh giữ đúng thứ tự mã tăng dần từ lượt 1 là **TX150 rồi TX204**. Danh sách mã trả về: `['TX221','TX150','TX204','TX309','TX117','TX098']`.

**Kết quả sai nếu dùng `reverse=True` với khóa `(tên, mã)`:** `sorted(drivers, key=lambda d: (d[1], d[0]), reverse=True)` đảo cả hai thành tên giảm dần **và mã giảm dần**. Khi đó thứ tự là:

`['TX221','TX204','TX150','TX309','TX117','TX098']`

— hai tài xế tên Minh bị đảo thành TX204 trước TX150, sai quy tắc "cùng tên mã tăng dần" (Bẫy 2). Vì vậy với `danh bạ` phải dùng hai lượt ổn định thay vì một khóa kèm `reverse=True`.

## 4. Giải thuật board và lưu đồ

Các bước của `board(drivers, rule, k)`:

- **B1.** Chuẩn hóa `rule = normalize(rule)` (bỏ khoảng trắng hai đầu, chữ thường). Nếu `rule` không nằm trong `RULES`, trả ngay `[f"Quy tắc không hợp lệ: {rule}"]` và kết thúc.
- **B2.** Gọi `hop_le, bo_qua = valid_drivers(drivers)`: duyệt lần lượt từng bản ghi, kiểm tra điểm trước rồi số chuyến sau; tách bản ghi hợp lệ và bản ghi lỗi, giữ nguyên thứ tự ban đầu ở cả hai list (không sửa `drivers`).
- **B3.** Nếu `k > 0`: xếp `hop_le` theo `rule` — `thi đua` dùng một lượt khóa `(-d[3], -d[2], d[0])`, `danh bạ` dùng hai lượt ổn định (mã tăng dần rồi tên giảm dần) — và lấy `min(k, len(hop_le))` phần tử đầu (cắt `[:k]`; `k` lớn hơn độ dài thì lấy hết). Nếu `k <= 0`: danh sách xếp hạng rỗng, không cần xếp.
- **B4.** Với mỗi tài xế trong danh sách đã lấy, đánh số hạng bắt đầu từ 1 và tạo dòng `"<hạng>. <mã> <tên> <điểm> điểm, <chuyến> chuyến"`.
- **B5.** Nối các dòng thông báo `bo_qua` vào cuối danh sách dòng xếp hạng (giữ thứ tự ban đầu của bản ghi lỗi).
- **B6.** Trả về list các dòng kết quả.

Lưu đồ dạng chữ:

```text
Bắt đầu: board(drivers, rule, k)
        ↓
[B1] rule = normalize(rule)
        ↓
   rule ∈ RULES? ── Không ──→ Trả ["Quy tắc không hợp lệ: <rule>"] → Kết thúc
        │ Có
        ↓
[B2] valid_drivers(drivers) → (hop_le, bo_qua)
        ↓
[B3] k > 0? ── Không ──→ danh sách xếp hạng = []
        │ Có                         │
        ↓                            │
   Xếp hop_le theo rule              │
   (thi đua: 1 lượt khóa âm;          │
    danh bạ: 2 lượt ổn định)          │
        ↓                            │
   Lấy tối đa k phần tử đầu          │
        ↓                            │
        └──────────────┬─────────────┘
                       ↓
[B4] Tạo dòng "<hạng>. <mã> <tên> <điểm> điểm, <chuyến> chuyến"
                       ↓
[B5] Nối các dòng bo_qua vào cuối
                       ↓
[B6] Trả list kết quả → Kết thúc
```

## 5. Bộ dữ liệu thử

Các bộ dữ liệu dùng trong bảng (đã tính tay kết quả mong đợi trước khi chạy):

- `DRIVERS` = 6 tài xế hợp lệ đúng kịch bản: `[("TX204","Minh",52,4.8), ("TX117","Khang",61,4.9), ("TX309","Long",48,4.8), ("TX150","Minh",52,4.8), ("TX221","Tâm",40,4.6), ("TX098","Hưng",61,4.9)]`.
- `DU_LIEU` = `DRIVERS + [("TX999","Phúc",30,5.5)]` (7 bản ghi như đoạn chạy thử `__main__`).
- `HON_HOP` = `[("TX999","Phúc",30,5.5), ("TX888","Quân",-2,4.0), ("TX777","Bảo",-3,6.0), ("TX666","An",0,0.0), ("TX555","Bình",12,5.0)]`.
- `LON` = 5.000 tài xế sinh bằng `random.Random(17)` như trong `test_5000_tai_xe`.

| STT | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|
| 1 | `rank_drivers(DRIVERS, "thi đua")` — Bẫy 1: ba tầng bằng nhau, đủ điểm/chuyến/mã | `['TX098','TX117','TX150','TX204','TX309','TX221']` (4.9: TX098, TX117 cùng 61 chuyến → mã tăng; 4.8: TX150, TX204 có 52 chuyến trước TX309 48 chuyến; 4.6: TX221) | `['TX098','TX117','TX150','TX204','TX309','TX221']` |
| 2 | `rank_drivers(DRIVERS, "danh bạ")` — Bẫy 2: tên giảm dần, cùng tên mã tăng dần | `['TX221','TX150','TX204','TX309','TX117','TX098']` (Tâm, Minh: TX150 rồi TX204, Long, Khang, Hưng) | `['TX221','TX150','TX204','TX309','TX117','TX098']` |
| 2b | `rank_drivers([("TX204","Minh",52,4.8), ("TX150","Minh",52,4.8)], "danh bạ")` — Bẫy 2: cùng tên | `['TX150','TX204']` (mã tăng dần dù TX204 đứng trước trong dữ liệu) | `['TX150','TX204']` |
| 3 | `valid_drivers(HON_HOP)` — Bẫy 3: bản ghi lỗi, kiểm tra điểm trước chuyến, biên 0/5 và chuyến 0 | `([('TX666','An',0,0.0), ('TX555','Bình',12,5.0)], ['Bỏ qua TX999: điểm 5.5', 'Bỏ qua TX888: số chuyến -2', 'Bỏ qua TX777: điểm 6.0'])` (TX777 sai cả điểm 6.0 lẫn chuyến -3 nhưng chỉ báo điểm vì kiểm điểm trước; TX666 điểm 0, TX555 điểm 5, chuyến 0/12 hợp lệ) | `([('TX666','An',0,0.0), ('TX555','Bình',12,5.0)], ['Bỏ qua TX999: điểm 5.5', 'Bỏ qua TX888: số chuyến -2', 'Bỏ qua TX777: điểm 6.0'])` |
| 4 | `board([("TX098","Hưng",61,4.9), ("TX999","Phúc",30,5.5)], "  THI ĐUA  ", 0)` — Bẫy 4: rule hoa/thừa khoảng trắng vẫn nhận, `k = 0` | `['Bỏ qua TX999: điểm 5.5']` (không có dòng xếp hạng, chỉ còn dòng bỏ qua) | `['Bỏ qua TX999: điểm 5.5']` |
| 4b | `board(DRIVERS, " Thi Đua ", 2)` — Bẫy 4: chuẩn hóa rule và định dạng dòng xếp hạng | `['1. TX098 Hưng 4.9 điểm, 61 chuyến', '2. TX117 Khang 4.9 điểm, 61 chuyến']` | `['1. TX098 Hưng 4.9 điểm, 61 chuyến', '2. TX117 Khang 4.9 điểm, 61 chuyến']` |
| 5 | `board(DU_LIEU, " doanh thu ", 3)` và `rank_drivers(DU_LIEU, "doanh thu")` — Bẫy 4: quy tắc sai | `board` → `['Quy tắc không hợp lệ: doanh thu']`; `rank_drivers` → chuỗi `'Quy tắc không hợp lệ: doanh thu'` | `board` → `['Quy tắc không hợp lệ: doanh thu']`; `rank_drivers` → `'Quy tắc không hợp lệ: doanh thu'` |
| 6 | `board(DU_LIEU, "thi đua", 99)` — Bẫy 4: `k` lớn hơn số tài xế | 7 dòng: `['1. TX098 Hưng 4.9 điểm, 61 chuyến', '2. TX117 Khang 4.9 điểm, 61 chuyến', '3. TX150 Minh 4.8 điểm, 52 chuyến', '4. TX204 Minh 4.8 điểm, 52 chuyến', '5. TX309 Long 4.8 điểm, 48 chuyến', '6. TX221 Tâm 4.6 điểm, 40 chuyến', 'Bỏ qua TX999: điểm 5.5']` | Đúng 7 dòng như trên, `len = 7` |
| 7 | `data = list(DU_LIEU); rank_drivers(data, "danh bạ"); board(data, "thi đua", 3); data == DU_LIEU` — Bẫy 5: không sửa list vào | `True` | `True` |
| 8 | `rank_drivers(LON, "danh bạ")` — Bẫy 5: 5.000 tài xế, yêu cầu dưới 1 giây | Đúng thứ tự tên giảm dần, cùng tên mã tăng dần; thời gian < 1 giây | Đúng thứ tự (`codes == expected` của test), đo bằng `time.perf_counter()` được khoảng `0,0025 giây` (< 1 giây) |

Kết quả kiểm tra chung: `python thi_dua_tai_xe.py` in đúng toàn bộ kịch bản mẫu ở mục 3 của đề; `pytest -q` cho **6 passed** (cả 6 test có sẵn đều xanh).

## 6. Độ phức tạp

Gọi `n = len(drivers)`.

| Hàm / trường hợp | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `valid_drivers` | `O(n)` — duyệt mỗi bản ghi một lần, mỗi bước so sánh O(1) | `O(n)` cho hai list kết quả `hop_le`, `bo_qua` (tổng phần tử ≤ n); ngoài kết quả bắt buộc chỉ O(1) |
| `rank_drivers(drivers, "thi đua")` | `O(n log n)` — một lượt `sorted` (Timsort; tốt nhất O(n) nếu đã gần xếp), dựng khóa tuple 3 phần tử O(1) mỗi phần tử | `O(n)` cho list đã xếp mới và mảng khóa; không sửa list vào |
| `rank_drivers(drivers, "danh bạ")` | `O(n log n)` — hai lượt `sorted` ổn định, mỗi lượt `O(n log n)`, tổng vẫn `O(n log n)` (hệ số 2) | `O(n)` cho list trung gian lượt 1 và list kết quả lượt 2; không sửa list vào |
| `rank_drivers` với rule sai | `O(L)` với `L = len(rule)` (chuẩn hóa chuỗi), xem như `O(1)` theo `n`; trả chuỗi thông báo | `O(L)` cho chuỗi chuẩn hóa |
| `board` | Rule sai: `O(L)`, trả ngay không duyệt `drivers`. Rule đúng: `valid_drivers` `O(n)`; nếu `k > 0` xếp `O(n log n)` (một hoặc hai lượt như trên), cắt `[:k]` và tạo `min(k, n)` dòng `O(min(k, n))`; nối các dòng bỏ qua `O(n)`; nếu `k <= 0` bỏ qua bước xếp nên chỉ `O(n)`. Tổng quát: **`O(n log n)`** khi `k > 0`, **`O(n)`** khi `k <= 0` | `O(n)` cho `hop_le`, list đã xếp, `bo_qua` và list dòng kết quả (tổng số dòng ≤ n); không sửa list vào |

Thực tế với 5.000 tài xế, `rank_drivers(LON, "danh bạ")` chỉ mất khoảng 0,0025 giây — đạt yêu cầu dưới 1 giây.
