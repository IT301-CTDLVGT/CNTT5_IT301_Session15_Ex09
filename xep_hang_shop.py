"""Bảng xếp hạng shop theo điểm đánh giá trên Lazada."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_valid_code(code):
    """Có sẵn. Mã shop hợp lệ: SL và đúng 3 chữ số, ví dụ SL101."""
    return len(code) == 5 and code[:2] == "SL" and code[2:].isdigit()


def _is_valid_rating(rating):
    """Kiểm tra điểm đánh giá là số nằm trong đoạn [0, 5]."""
    return not isinstance(rating, bool) and isinstance(rating, (int, float)) and 0 <= rating <= 5


def _comes_before(entry_a, entry_b):
    """Trả về True nếu shop a đứng trước shop b: điểm cao hơn, cùng điểm thì mã nhỏ hơn."""
    code_a, rating_a = entry_a
    code_b, rating_b = entry_b
    return rating_a > rating_b or (rating_a == rating_b and code_a < code_b)


class SellerRanking:
    def __init__(self):
        # _board lưu danh sách (code, rating) luôn ở trạng thái đã xếp đúng hạng.
        self._board = []
        # _ratings lưu ánh xạ code -> rating để kiểm tra tồn tại và tra điểm cũ trong O(1).
        self._ratings = {}

    def _insert_sorted(self, entry):
        """Chèn entry vào đúng vị trí bằng một lượt Insertion sort: O(n)."""
        self._board.append(entry)
        j = len(self._board) - 2
        while j >= 0 and _comes_before(entry, self._board[j]):
            self._board[j + 1] = self._board[j]
            j -= 1
        self._board[j + 1] = entry

    def _find_index(self, norm_code):
        """Tìm chỉ số hiện tại của shop trong bảng đã xếp bằng tìm kiếm nhị phân: O(log n)."""
        target = (norm_code, self._ratings[norm_code])
        low = 0
        high = len(self._board) - 1
        while low <= high:
            mid = (low + high) // 2
            if self._board[mid][0] == norm_code:
                return mid
            if _comes_before(target, self._board[mid]):
                high = mid - 1
            else:
                low = mid + 1
        return -1

    def add(self, code, rating):
        """Thêm shop mới với điểm rating (0 đến 5); trả về thông báo."""
        norm_code = normalize(code)
        if not is_valid_code(norm_code):
            return f"Mã không hợp lệ: {norm_code}"
        if not _is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        # Tra bảng băm _ratings để kiểm tra trùng trong O(1).
        if norm_code in self._ratings:
            return f"Shop đã có: {norm_code}"

        # Chèn một lượt Insertion sort giữ bảng luôn có thứ tự: O(n).
        self._insert_sorted((norm_code, rating))
        self._ratings[norm_code] = rating
        return f"Đã thêm {norm_code}: {rating} sao"

    def update(self, code, rating):
        """Đổi điểm của shop đã có, giữ bảng đúng thứ tự; trả về thông báo."""
        # Kiểm tra điểm trước khi tra shop theo đúng yêu cầu nghiệp vụ.
        if not _is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        norm_code = normalize(code)
        if norm_code not in self._ratings:
            return f"Không có shop {norm_code}"

        old_rating = self._ratings[norm_code]
        # Tìm vị trí cũ O(log n), xóa phần tử cũ O(n) rồi chèn lại O(n) để tránh trùng shop.
        idx = self._find_index(norm_code)
        self._board.pop(idx)
        self._insert_sorted((norm_code, rating))
        self._ratings[norm_code] = rating
        return f"Đã cập nhật {norm_code}: {old_rating} -> {rating} sao"

    def top(self, k):
        """List k dòng đầu bảng dạng "1. SL103 4.9 sao"; k <= 0 trả về []."""
        if k <= 0:
            return []
        limit = min(k, len(self._board))
        # Chỉ duyệt và tạo tối đa min(k, n) phần tử đầu: O(min(k, n)).
        return [
            f"{idx + 1}. {code} {rating} sao"
            for idx, (code, rating) in enumerate(self._board[:limit])
        ]

    def rank_of(self, code):
        """Thông báo hạng của shop dạng "SL103 đứng thứ 2/4"."""
        norm_code = normalize(code)
        if norm_code not in self._ratings:
            return f"Không có shop {norm_code}"
        # Tìm vị trí trong bảng đã xếp bằng tìm kiếm nhị phân: O(log n).
        idx = self._find_index(norm_code)
        return f"{norm_code} đứng thứ {idx + 1}/{len(self._board)}"


if __name__ == "__main__":
    ranking = SellerRanking()
    for code, rating in (("SL101", 4.6), ("SL102", 4.9), (" sl103 ", 4.6), ("SL1A4", 4.0),
                         ("SL104", 5.3), ("SL101", 3.0), ("SL105", 3.8)):
        print(ranking.add(code, rating))
    print("\n".join(ranking.top(3)))
    print(ranking.update("SL105", 4.95))
    print(ranking.update("SL999", 4.0))
    print(ranking.rank_of("sl103"), "|", ranking.rank_of("SL105"))
    print(ranking.top(0), len(ranking.top(10)))
