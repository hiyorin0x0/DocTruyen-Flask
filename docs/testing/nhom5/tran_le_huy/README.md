# HỒ SƠ & HƯỚNG DẪN KIỂM THỬ — TRẦN LÊ HUY (4651050099)

- **Phạm vi phụ trách:** Epic 3 — Chi tiết truyện, Danh sách chương & Trình đọc (PTPMCN-22 → PTPMCN-26)
- **Thư mục code test:** `backend/tests/nhom5/tran_le_huy/`
- **Thư mục tài liệu Manual & Bug:** `docs/testing/nhom5/tran_le_huy/`

---

## 1. Chi tiết từng loại test trong thư mục này

### A. Unit Tests (`test_unit.py`)
Kiểm thử đơn vị các hàm nghiệp vụ, model SQLAlchemy, kiểm tra biên & phân vùng tương đương:
- `TestUnitEpic3LeHuy` (20 tests): [UNIT - 20 tests] Trần Lê Huy — Epic 3: Chi tiết truyện, Danh sách chương & Trình đọc.
- `test_lehuy_unit_reader_settings_boundary_matrix` (35 cases): [UNIT - Lê Huy] Ma trận 35 ca kiểm thử biên & kiểu dữ liệu cho cấu hình trình đọc /api/settings.

### B. API Integration & Automation Tests (`test_automation.py`)
Kiểm thử tự động luồng REST API, bảo mật, cô lập dữ liệu và tương tác liên module:
- `TestAutoEpic3LeHuy` (12 tests): [AUTOMATION - 12 tests] Trần Lê Huy — Luồng Chi tiết truyện, Đọc chương & Cài đặt trình đọc.
- `test_lehuy_auto_chapter_sorting_matrix` (8 cases): [AUTOMATION - Lê Huy] Kiểm thử tự động sắp xếp danh sách chương trên mọi kiểu đánh số thực tế.

### C. Selenium WebDriver UI Automation Tests (`test_selenium.py`)
Kiểm thử tự động mở trình duyệt **Google Chrome thật** qua **ChromeDriver** trên web Angular + Flask:
- `TestSeleniumEpic3LeHuy` (6 tests): [SELENIUM UI - 6 tests] Trần Lê Huy — Trang chi tiết truyện, Danh sách chương & Trình đọc.

### D. Manual Test Cases & Bug Report
- **Manual Test Cases (20 ca):** `docs/testing/nhom5/tran_le_huy/manual_test_cases.md`
- **Bug Report (7 lỗi):** `docs/testing/nhom5/tran_le_huy/bug_report.md`

---

## 2. Hướng dẫn chạy kiểm thử (Copy chạy trực tiếp)

Mở PowerShell tại thư mục `backend/`:
```powershell
cd backend

# 1. Chạy riêng Unit Tests của Trần Lê Huy:
.\venv\Scripts\python.exe -m pytest tests/nhom5/tran_le_huy/test_unit.py -v

# 2. Chạy riêng API Automation Tests của Trần Lê Huy:
.\venv\Scripts\python.exe -m pytest tests/nhom5/tran_le_huy/test_automation.py -v

# 3. Chạy Selenium Chrome (chạy ngầm nhanh - headless):
.\venv\Scripts\python.exe -m pytest tests/nhom5/tran_le_huy/test_selenium.py -v

# 4. Chạy Selenium MỞ CỬA SỔ GOOGLE CHROME THẬT để demo trước giảng viên:
$env:SELENIUM_HEADED='1'; .\venv\Scripts\python.exe -m pytest tests/nhom5/tran_le_huy/test_selenium.py -v

# 5. Chạy toàn bộ test của Trần Lê Huy (Unit + API + Selenium):
.\venv\Scripts\python.exe -m pytest tests/nhom5/tran_le_huy -v
```

---

## 3. Gợi ý trả lời vấn đáp khi giảng viên hỏi
- **Hỏi: Vì sao phải test sắp xếp số chương thập phân (`1, 1.5, 2, 10`)?** → Tránh lỗi sắp xếp theo chuỗi (khiến `'10'` đứng trước `'2'`) và hỗ trợ các chương ngoại truyện `.5` thực tế trong manga.
- **Hỏi: Cài đặt trình đọc (`/api/settings`) được kiểm soát biên ra sao?** → 35 ca Unit Test kiểm tra chặt: `mode` (`vertical`/`single`/`double`), `direction` (`ltr`/`rtl`), `zoom` (`50–200`), `brightness` (`30–100`), `width` (`320–1600`) và từ chối trường lạ.
- **Hỏi: Selenium test trình đọc kiểm tra những gì?** → Click từ Trang chủ → vào `/comic/:id` → mở chương → xác minh ảnh trang truyện (`<img>`) và thanh công cụ tải đầy đủ trên Chrome.
