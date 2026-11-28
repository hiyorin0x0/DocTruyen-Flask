# HỒ SƠ & HƯỚNG DẪN KIỂM THỬ — LÊ MINH PHÁT (4651050197)

- **Phạm vi phụ trách:** Epic 4 — Thư viện cá nhân, Theo dõi, Lịch sử, Bình luận & Đánh giá (PTPMCN-27 → PTPMCN-31)
- **Thư mục code test:** `backend/tests/nhom5/le_minh_phat/`
- **Thư mục tài liệu Manual & Bug:** `docs/testing/nhom5/le_minh_phat/`

---

## 1. Chi tiết từng loại test trong thư mục này

### A. Unit Tests (`test_unit.py`)
Kiểm thử đơn vị các hàm nghiệp vụ, model SQLAlchemy, kiểm tra biên & phân vùng tương đương:
- `TestUnitEpic4MinhPhat` (20 tests): [UNIT - 20 tests] Lê Minh Phát — Epic 4: Thư viện cá nhân, Theo dõi, Lịch sử, Bình luận & Đánh giá.
- `test_minhphat_unit_rating_score_matrix` (14 cases): [UNIT - Minh Phát] Ma trận kiểm thử giá trị biên 1–5 sao & kiểu dữ liệu cho đánh giá truyện.
- `test_minhphat_unit_history_page_bounds_matrix` (10 cases): [UNIT - Minh Phát] Kiểm thử biên chỉ số trang đọc [0..2] cho chương có 3 trang (PTPMCN-54).
- `test_minhphat_unit_comment_body_length_matrix` (6 cases): [UNIT - Minh Phát] Kiểm thử biên độ dài nội dung bình luận [1..2000] ký tự.
- `test_minhphat_unit_follow_boolean_type_matrix` (5 cases): [UNIT - Minh Phát] Kiểm thử ràng buộc kiểu boolean cho payload PUT /api/library/follow/<id>.

### B. API Integration & Automation Tests (`test_automation.py`)
Kiểm thử tự động luồng REST API, bảo mật, cô lập dữ liệu và tương tác liên module:
- `TestAutoEpic4MinhPhat` (13 tests): [AUTOMATION - 13 tests] Lê Minh Phát — Luồng Thư viện, Theo dõi, Lịch sử, Bình luận & Đánh giá.
- `test_minhphat_auto_rating_average_matrix` (12 cases): [AUTOMATION - Minh Phát] Kiểm thử tự động công thức tính điểm trung bình đánh giá nhiều độc giả.

### C. Selenium WebDriver UI Automation Tests (`test_selenium.py`)
Kiểm thử tự động mở trình duyệt **Google Chrome thật** qua **ChromeDriver** trên web Angular + Flask:
- `TestSeleniumEpic4MinhPhat` (6 tests): [SELENIUM UI - 6 tests] Lê Minh Phát — Theo dõi, Lịch sử, Cài đặt, Offline & Bình luận.

### D. Manual Test Cases & Bug Report
- **Manual Test Cases (20 ca):** `docs/testing/nhom5/le_minh_phat/manual_test_cases.md`
- **Bug Report (7 lỗi):** `docs/testing/nhom5/le_minh_phat/bug_report.md`

---

## 2. Hướng dẫn chạy kiểm thử (Copy chạy trực tiếp)

Mở PowerShell tại thư mục `backend/`:
```powershell
cd backend

# 1. Chạy riêng Unit Tests của Lê Minh Phát:
.\venv\Scripts\python.exe -m pytest tests/nhom5/le_minh_phat/test_unit.py -v

# 2. Chạy riêng API Automation Tests của Lê Minh Phát:
.\venv\Scripts\python.exe -m pytest tests/nhom5/le_minh_phat/test_automation.py -v

# 3. Chạy Selenium Chrome (chạy ngầm nhanh - headless):
.\venv\Scripts\python.exe -m pytest tests/nhom5/le_minh_phat/test_selenium.py -v

# 4. Chạy Selenium MỞ CỬA SỔ GOOGLE CHROME THẬT để demo trước giảng viên:
$env:SELENIUM_HEADED='1'; .\venv\Scripts\python.exe -m pytest tests/nhom5/le_minh_phat/test_selenium.py -v

# 5. Chạy toàn bộ test của Lê Minh Phát (Unit + API + Selenium):
.\venv\Scripts\python.exe -m pytest tests/nhom5/le_minh_phat -v
```

---

## 3. Gợi ý trả lời vấn đáp khi giảng viên hỏi
- **Hỏi: Kiểm thử cô lập dữ liệu tài khoản là gì?** → Tạo 2 tài khoản A và B; A theo dõi truyện/đăng bình luận; xác minh B không thấy danh sách của A và bị chặn `HTTP 403` khi cố sửa/xóa bình luận của A.
- **Hỏi: Tại sao phải test `score=True` ở đánh giá sao?** → Vì trong Python `isinstance(True, int)` là `True` (`True == 1`), nên backend dùng `type(score) is not int` để chặn kiểu boolean.
- **Hỏi: Bug `PTPMCN-54` về số trang đọc được test ra sao?** → Ma trận 10 ca biên kiểm tra trang âm (`-1`), hợp lệ (`0..2` với chương 3 trang) và vượt biên (`3, 99`) đều trả đúng `200`/`400`.
