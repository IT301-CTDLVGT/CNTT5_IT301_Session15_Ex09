# Phân tích và thiết kế: bảng xếp hạng shop

## 1. Input / Output

| Phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add(code, rating)` | `code: str` (mã shop, có thể chứa khoảng trắng/chữ thường), `rating: int \| float` (điểm từ `0` đến `5`) | `str`: `"Đã thêm <CODE>: <rating> sao"` (mã đã chuẩn hóa) và chèn shop vào đúng vị trí | - **Bẫy 1 (mã sai định dạng)**: `"Mã không hợp lệ: <CODE>"` (bảng không đổi).<br>- **Bẫy 1 (mã viết khác kiểu nhưng trùng shop đã có, vd `" sl101 "`)**: `"Shop đã có: <CODE>"` (bảng không đổi).<br>- **Bẫy 3 (điểm < 0 hoặc > 5)**: `"Điểm không hợp lệ: <rating>"` (bảng không đổi).<br>- **Bẫy 2 (cùng điểm)**: thêm thành công, xếp shop có mã nhỏ hơn đứng trước.<br>- Thứ tự kiểm tra bắt buộc: **mã -> điểm -> trùng**. |
| `update(code, rating)` | `code: str` (mã shop), `rating: int \| float` (điểm mới từ `0` đến `5`) | `str`: `"Đã cập nhật <CODE>: <điểm_cũ> -> <rating> sao"` và đưa shop về đúng hạng mới | - **Bẫy 3 (điểm < 0 hoặc > 5)**: kiểm tra điểm **trước**, trả về `"Điểm không hợp lệ: <rating>"` (kể cả khi shop không tồn tại; bảng không đổi).<br>- **Shop chưa có trong bảng** (sau khi chuẩn hóa mã): `"Không có shop <CODE>"`.<br>- **Bẫy 1 (mã viết thường/khoảng trắng)**: chuẩn hóa trước khi tra, cập nhật đúng shop.<br>- **Bẫy 4 (đổi hạng đầu <-> cuối)**: cập nhật đúng vị trí mới, không trùng shop, số shop không đổi. |
| `top(k)` | `k: int` (số shop đầu bảng cần lấy) | `list[str]`: danh sách tối đa `k` dòng dạng `"<hạng>. <CODE> <rating> sao"` (hạng bắt đầu từ `1`) | - `k <= 0` (`0`, số âm): trả về `[]`.<br>- Bảng rỗng: trả về `[]`.<br>- `k > số shop hiện có`: trả về toàn bộ bảng hiện có (không lỗi chỉ số). |
| `rank_of(code)` | `code: str` (mã shop) | `str`: `"<CODE> đứng thứ <hạng>/<tổng_số_shop>"` (mã đã chuẩn hóa, hạng bắt đầu từ `1`) | - **Bẫy 1 (mã viết thường/khoảng trắng)**: chuẩn hóa rồi tra đúng hạng.<br>- **Shop không tồn tại**: `"Không có shop <CODE>"`. |

## 2. Thiết kế dữ liệu và hàm so sánh

### Cấu trúc dữ liệu trong `SellerRanking`

Để vừa giữ bảng **luôn ở trạng thái đã xếp** (không dùng `sort()`, `sorted()`, `insert()`), vừa kiểm tra `"shop đã có"` và tra điểm cũ thật nhanh, đối tượng lưu hai thuộc tính:

1. `self._board: list[tuple[str, int | float]]`: danh sách các cặp `(code, rating)` luôn được duy trì đúng thứ tự xếp hạng từ hạng 1 đến hạng $n$.
   - Phục vụ lấy `top(k)` trực tiếp theo thứ tự đầu bảng.
   - Khi thêm hoặc cập nhật, chỉ chèn một phần tử vào đúng chỗ bằng một lượt Insertion sort.
2. `self._ratings: dict[str, int | float]`: bảng băm ánh xạ `code (đã chuẩn hóa) -> rating hiện tại`.
   - Kiểm tra shop đã tồn tại hay chưa (`norm_code in self._ratings`) trong **$O(1)$** thay vì duyệt bảng $O(n)$.
   - Lấy nhanh `old_rating` trong **$O(1)$** khi `update`, đồng thời cung cấp khóa `(norm_code, old_rating)` để tìm kiếm nhị phân vị trí shop trong `self._board` chỉ mất **$O(\log n)$**.

### Hàm so sánh "cặp `a` đứng trước cặp `b`"

- **Bằng lời**: Cho hai cặp `a = (ma_a, diem_a)` và `b = (ma_b, diem_b)`. Cặp `a` đứng trước cặp `b` khi và chỉ khi:
  - Điểm của `a` **lớn hơn** điểm của `b` (`diem_a > diem_b`), **hoặc**
  - Hai shop có điểm **bằng nhau** (`diem_a == diem_b`) và mã của `a` **nhỏ hơn** mã của `b` theo thứ tự từ điển chuỗi (`ma_a < ma_b`).

- **Bằng mã giả**:

```text
HÀM comes_before(a, b):
    (ma_a, diem_a) <- a
    (ma_b, diem_b) <- b
    NẾU diem_a > diem_b THÌ
        TRẢ VỀ ĐÚNG
    NẾU diem_a == diem_b VÀ ma_a < ma_b THÌ
        TRẢ VỀ ĐÚNG
    TRẢ VỀ SAI
```

## 3. Giải thuật update từng bước và lưu đồ

### Các bước thực hiện `update(code, rating)`

- **B1**: Kiểm tra `rating` có phải số hợp lệ thuộc đoạn `[0, 5]` hay không. Nếu không hợp lệ, trả về `"Điểm không hợp lệ: <rating>"` và kết thúc.
- **B2**: Chuẩn hóa mã shop: `norm_code = normalize(code)`.
- **B3**: Kiểm tra `norm_code` có trong `self._ratings` hay không. Nếu không có, trả về `"Không có shop <norm_code>"` và kết thúc.
- **B4**: Lưu lại điểm cũ `old_rating = self._ratings[norm_code]`.
- **B5**: Tìm chỉ số `idx` hiện tại của `norm_code` trong `self._board` (dùng tìm kiếm nhị phân dựa trên cặp `(norm_code, old_rating)` và hàm `comes_before`).
- **B6**: Xóa phần tử tại vị trí `idx` khỏi `self._board` (`self._board.pop(idx)`).
- **B7**: Chèn cặp mới `(norm_code, rating)` vào `self._board` bằng một lượt Insertion sort:
  - Thêm tạm `(norm_code, rating)` vào cuối `self._board`.
  - Đặt `j = len(self._board) - 2`.
  - Trong khi `j >= 0` và `comes_before((norm_code, rating), self._board[j])`: dịch `self._board[j]` sang ô `j + 1`, giảm `j` đi `1`.
  - Đặt `(norm_code, rating)` vào ô `j + 1`.
- **B8**: Cập nhật `self._ratings[norm_code] = rating`.
- **B9**: Trả về `"Đã cập nhật <norm_code>: <old_rating> -> <rating> sao"`.

### Lưu đồ giải thuật `update(code, rating)`

```mermaid
flowchart TD
    S(["Bắt đầu update(code, rating)"]) --> B1{"B1: 0 <= rating <= 5?"}
    B1 -- Sai --> E1(["Trả về 'Điểm không hợp lệ'"])
    B1 -- Đúng --> B2["B2: norm_code = normalize(code)"]
    B2 --> B3{"B3: norm_code có trong _ratings?"}
    B3 -- Sai --> E2(["Trả về 'Không có shop'"])
    B3 -- Đúng --> B4["B4: old_rating = _ratings[norm_code]"]
    B4 --> B5["B5: Tìm vị trí idx của norm_code trong _board"]
    B5 --> B6["B6: Xóa phần tử tại idx khỏi _board"]
    B6 --> B7["B7: Chèn (norm_code, rating) vào _board bằng 1 lượt Insertion sort"]
    B7 --> B8["B8: Cập nhật _ratings[norm_code] = rating"]
    B8 --> B9(["B9: Trả về 'Đã cập nhật ...'"])
```

### Vì sao phải bỏ shop khỏi bảng trước khi chèn lại?

1. **Tránh trùng lặp shop trong bảng**: nếu giữ nguyên bản ghi cũ mà chèn thêm `(norm_code, rating)` mới vào, cùng một shop sẽ xuất hiện **hai lần** ở hai hạng khác nhau với hai mức điểm khác nhau, làm sai tổng số shop và đẩy sai hạng toàn bộ các shop phía sau (trực tiếp vi phạm Bẫy 4).
2. **Bảo toàn tính "đã xếp" trước lượt chèn**: khi xóa đúng 1 phần tử cũ khỏi danh sách đã xếp, $n - 1$ phần tử còn lại **vẫn giữ nguyên thứ tự đã xếp**. Nhờ đó, bước chèn một lượt Insertion sort tiếp theo luôn đặt bản ghi mới vào đúng vị trí duy nhất, bất kể shop tăng hạng (từ cuối lên đầu) hay tụt hạng (từ đầu xuống cuối).

## 4. Chạy tay bảy lệnh add

| STT | Lệnh | Thông báo | Bảng sau lệnh |
|---|---|---|---|
| 1 | `add("SL101", 4.6)` | `Đã thêm SL101: 4.6 sao` | `[("SL101", 4.6)]` |
| 2 | `add("SL102", 4.9)` | `Đã thêm SL102: 4.9 sao` | `[("SL102", 4.9), ("SL101", 4.6)]` |
| 3 | `add(" sl103 ", 4.6)` | `Đã thêm SL103: 4.6 sao` | `[("SL102", 4.9), ("SL101", 4.6), ("SL103", 4.6)]` |
| 4 | `add("SL1A4", 4.0)` | `Mã không hợp lệ: SL1A4` | `[("SL102", 4.9), ("SL101", 4.6), ("SL103", 4.6)]` *(không đổi)* |
| 5 | `add("SL104", 5.3)` | `Điểm không hợp lệ: 5.3` | `[("SL102", 4.9), ("SL101", 4.6), ("SL103", 4.6)]` *(không đổi)* |
| 6 | `add("SL101", 3.0)` | `Shop đã có: SL101` | `[("SL102", 4.9), ("SL101", 4.6), ("SL103", 4.6)]` *(không đổi)* |
| 7 | `add("SL105", 3.8)` | `Đã thêm SL105: 3.8 sao` | `[("SL102", 4.9), ("SL101", 4.6), ("SL103", 4.6), ("SL105", 3.8)]` |

## 5. Bộ dữ liệu thử

| STT / Bẫy | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|
| 1 (Bẫy 1 — Mã viết khác kiểu & mã sai) | `add(" sl103 ", 4.6)`, `add("SL103", 4.0)`, `add("SL10", 4.0)`, `add("SL1A4", 4.0)`, `add("SL1001", 4.0)` | `"Đã thêm SL103: 4.6 sao"`, `"Shop đã có: SL103"`, `"Mã không hợp lệ: SL10"`, `"Mã không hợp lệ: SL1A4"`, `"Mã không hợp lệ: SL1001"` | Khớp hoàn toàn: `Đã thêm SL103: 4.6 sao` \| `Shop đã có: SL103` \| `Mã không hợp lệ: SL10` \| `Mã không hợp lệ: SL1A4` \| `Mã không hợp lệ: SL1001` (Đạt) |
| 2 (Bẫy 2 — Cùng điểm) | Thêm lần lượt `("SL109", 4.6)`, `("SL101", 4.6)`, `("SL105", 4.6)`, gọi `top(3)` | `["1. SL101 4.6 sao", "2. SL105 4.6 sao", "3. SL109 4.6 sao"]` | `['1. SL101 4.6 sao', '2. SL105 4.6 sao', '3. SL109 4.6 sao']` (Đạt) |
| 3 (Bẫy 3 — Điểm ngoài khoảng) | Có sẵn `("SL101", 4.6)`; gọi `add("SL102", -0.5)`, `add("SL102", 5.3)`, `update("SL101", 7)`, `top(5)` | `"Điểm không hợp lệ: -0.5"`, `"Điểm không hợp lệ: 5.3"`, `"Điểm không hợp lệ: 7"`, bảng vẫn là `["1. SL101 4.6 sao"]` | `Điểm không hợp lệ: -0.5` \| `Điểm không hợp lệ: 5.3` \| `Điểm không hợp lệ: 7` \| `['1. SL101 4.6 sao']` (Đạt) |
| 4 (Bẫy 4 — Đổi điểm đổi hạng đầu <-> cuối) | Có `("SL101", 4.6)`, `("SL102", 4.9)`, `("SL103", 3.0)`; gọi `update("SL103", 5.0)`, `update("SL102", 1.0)`, `top(5)` | `"Đã cập nhật SL103: 3.0 -> 5.0 sao"`, `"Đã cập nhật SL102: 4.9 -> 1.0 sao"`, `["1. SL103 5.0 sao", "2. SL101 4.6 sao", "3. SL102 1.0 sao"]`, tổng `3` shop (không trùng) | `Đã cập nhật SL103: 3.0 -> 5.0 sao` \| `Đã cập nhật SL102: 4.9 -> 1.0 sao` \| `['1. SL103 5.0 sao', '2. SL101 4.6 sao', '3. SL102 1.0 sao']`, `len = 3` (Đạt) |
| 5 (Biên `top(k)` & `rank_of` không tồn tại) | Có `("SL101", 4.6)`; gọi `top(0)`, `top(-3)`, `top(10)`, `rank_of("SL777")` | `[]`, `[]`, `["1. SL101 4.6 sao"]`, `"Không có shop SL777"` | `[]` \| `[]` \| `['1. SL101 4.6 sao']` \| `Không có shop SL777` (Đạt) |
| 6 (Bẫy 5 — Dữ liệu lớn) | Thêm 1.000 shop (`SL000`..`SL999`) và thực hiện 2.000 lần `update` ngẫu nhiên (seed 9) | Chạy dưới 3 giây, đủ 1.000 shop, thứ tự khớp hoàn toàn với kết quả chuẩn | Thời gian chạy thực tế `0.286s` (< 3s), `len = 1000`, khớp 100% với bảng chuẩn, `top(3) = ['1. SL065 5.0 sao', '2. SL152 5.0 sao', '3. SL222 5.0 sao']` (Đạt) |

## 6. Độ phức tạp

Gọi $n$ là số shop hiện có trong bảng (bộ nhớ lưu trữ toàn đối tượng `SellerRanking` là $O(n)$ cho `_board` và `_ratings`).

| Phương thức | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| `add(code, rating)` | $O(n)$ | $O(1)$ | Chuẩn hóa, kiểm tra mã/điểm và kiểm tra trùng qua `_ratings` tốn $O(1)$; chèn 1 lượt Insertion sort vào `_board` dịch tối đa $n$ phần tử nên tốn $O(n)$ (tốt nhất $O(1)$ nếu chèn cuối bảng). Chèn tại chỗ nên bộ nhớ phụ $O(1)$. |
| `update(code, rating)` | $O(n)$ | $O(1)$ | Kiểm tra điểm và tra `_ratings` tốn $O(1)$; tìm chỉ số cũ bằng tìm kiếm nhị phân tốn $O(\log n)$; xóa phần tử cũ `pop(idx)` dịch trái tối đa $n - 1$ phần tử tốn $O(n)$; chèn lại 1 lượt Insertion sort dịch phải tối đa $n - 1$ phần tử tốn $O(n)$. Tổng thời gian $O(n)$, làm tại chỗ nên bộ nhớ phụ $O(1)$. |
| `top(k)` | $O(\min(k, n))$ | $O(\min(k, n))$ | Với $k \le 0$ trả về `[]` trong $O(1)$. Với $k > 0$, chỉ cắt và định dạng đúng $\min(k, n)$ phần tử đầu của `_board`, tạo danh sách chuỗi đầu ra kích thước $\min(k, n)$. |
| `rank_of(code)` | $O(\log n)$ | $O(1)$ | Chuẩn hóa và kiểm tra tồn tại trong `_ratings` tốn $O(1)$; sau đó tìm kiếm nhị phân cặp `(norm_code, rating)` trên `_board` (đã xếp theo thứ tự toàn phần chặt `comes_before`) tốn $O(\log n)$. Không cấp phát cấu trúc phụ thuộc $n$. |

### So sánh với cách xếp lại cả bảng bằng Insertion sort sau mỗi lần cập nhật

- **Xếp lại cả bảng bằng Insertion sort sau mỗi lần `update`**:
  - Trong trường hợp tổng quát, Insertion sort toàn bảng có độ phức tạp $O(n^2)$.
  - Ngay cả khi chỉ có 1 shop đổi điểm, thuật toán vẫn luôn phải duyệt vòng ngoài qua toàn bộ $n - 1$ vị trí của bảng, làm tốn thêm ít nhất $n - 1$ phép so sánh thừa trên những phần tử không hề thay đổi; khi shop đứng đầu bị tụt điểm xuống cuối bảng, mỗi bước tiến còn phải kiểm tra và dịch qua hầu hết cả bảng.
- **Cách duy trì bảng đã xếp + chèn một lượt (`pop` + `_insert_sorted`)**:
  - Luôn đảm bảo độ phức tạp chặn trên là **$O(n)$** cho mỗi lần `add` và `update`, không bao giờ rơi vào $O(n^2)$ và bỏ qua toàn bộ bước quét thừa trên các phần tử đã đứng đúng thứ tự.
  - Nhờ giữ bất biến bảng luôn có thứ tự, `top(k)` chỉ cần lấy thẳng $k$ phần tử đầu trong $O(\min(k, n))$ và `rank_of(code)` tìm nhị phân trong $O(\log n)$ thay vì phải sắp xếp lại hay quét tuyến tính.
  - Với 1.000 shop và 2.000 lần cập nhật (3.000 thao tác), toàn bộ kịch bản hoàn thành trong khoảng `0.29s`, đáp ứng dư yêu cầu dưới `3s`.
