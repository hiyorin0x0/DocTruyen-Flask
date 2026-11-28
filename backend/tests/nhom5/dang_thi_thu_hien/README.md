# HỒ SƠ & HƯỚNG DẪN KIỂM THỬ — ĐẶNG THỊ THU HIỀN (4651050075)

- **Phạm vi phụ trách:** Epic 5 — Quản trị hệ thống CMS, RBAC, Upload WebP, Kiểm duyệt & Audit (PTPMCN-16 → PTPMCN-20)
- **Thư mục code test:** `backend/tests/nhom5/dang_thi_thu_hien/`
- **Thư mục tài liệu Manual & Bug:** `docs/testing/nhom5/dang_thi_thu_hien/`

---

## 1. Chi tiết từng loại test trong thư mục này

### A. Unit Tests (`test_unit.py`)
Kiểm thử đơn vị các hàm nghiệp vụ, model SQLAlchemy, kiểm tra biên & phân vùng tương đương:
- `TestUnitEpic5ThuHien` (20 tests): [UNIT - 20 tests] Đặng Thị Thu Hiền — Epic 5: Quản trị CMS, RBAC & Kiểm duyệt.
- `test_thuhien_unit_admin_text_matrix` (10 cases): [UNIT - Thu Hiền] Kiểm thử ma trận biên hàm admin.text() cho nhập liệu CMS.
- `test_thuhien_unit_validate_number_matrix` (15 cases): [UNIT - Thu Hiền] Kiểm thử 15 giá trị biên số chương cho hàm admin.validate_number().

### B. API Integration & Automation Tests (`test_automation.py`)
Kiểm thử tự động luồng REST API, bảo mật, cô lập dữ liệu và tương tác liên module:
- `TestAutoEpic5ThuHien` (15 tests): [AUTOMATION - 15 tests] Đặng Thị Thu Hiền — Luồng CMS, RBAC, Upload WebP, Moderation & Audit.
- `test_thuhien_auto_rbac_matrix` (15 cases): [AUTOMATION - Thu Hiền] Ma trận kiểm thử tự động 15 kịch bản phân quyền RBAC 3 cấp (Reader/Editor/Admin).

### C. Selenium WebDriver UI Automation Tests (`test_selenium.py`)
Kiểm thử tự động mở trình duyệt **Google Chrome thật** qua **ChromeDriver** trên web Angular + Flask:
- `TestSeleniumEpic5ThuHien` (6 tests): [SELENIUM UI - 6 tests] Đặng Thị Thu Hiền — Trang quản trị CMS (/admin), phân quyền & giao diện.

### D. Manual Test Cases & Bug Report
- **Manual Test Cases (25 ca):** `docs/testing/nhom5/dang_thi_thu_hien/manual_test_cases.md`
- **Bug Report (3 lỗi):** `docs/testing/nhom5/dang_thi_thu_hien/bug_report.md`

---

## 2. Hướng dẫn chạy kiểm thử (Copy chạy trực tiếp)

Mở PowerShell tại thư mục `backend/`:
```powershell
cd backend

# 1. Chạy riêng Unit Tests của Đặng Thị Thu Hiền:
.\venv\Scripts\python.exe -m pytest tests/nhom5/dang_thi_thu_hien/test_unit.py -v

# 2. Chạy riêng API Automation Tests của Đặng Thị Thu Hiền:
.\venv\Scripts\python.exe -m pytest tests/nhom5/dang_thi_thu_hien/test_automation.py -v

# 3. Chạy Selenium Chrome (chạy ngầm nhanh - headless):
.\venv\Scripts\python.exe -m pytest tests/nhom5/dang_thi_thu_hien/test_selenium.py -v

# 4. Chạy Selenium MỞ CỬA SỔ GOOGLE CHROME THẬT để demo trước giảng viên:
$env:SELENIUM_HEADED='1'; .\venv\Scripts\python.exe -m pytest tests/nhom5/dang_thi_thu_hien/test_selenium.py -v

# 5. Chạy toàn bộ test của Đặng Thị Thu Hiền (Unit + API + Selenium):
.\venv\Scripts\python.exe -m pytest tests/nhom5/dang_thi_thu_hien -v
```

---

## 3. Gợi ý trả lời vấn đáp khi giảng viên hỏi
- **Hỏi: Optimistic Locking (`409 Conflict`) hoạt động thế nào?** → Mỗi truyện/chương có cột `version`. Nếu 2 người cùng mở sửa ở `version=1`, người lưu sau gửi `version=1` cũ sẽ bị chặn `HTTP 409` để tránh ghi đè dữ liệu.
- **Hỏi: Upload ảnh nguyên tử (Atomic Batch) nghĩa là gì?** → Khi upload nhiều ảnh mà có 1 file hỏng/giả mạo, toàn bộ batch bị hủy (`400`) và rollback, không để sót ảnh rác trên ổ đĩa hay bảng `MediaAsset`.
- **Hỏi: Phân quyền RBAC 3 cấp kiểm thử thế nào?** → Ma trận 15 ca tự động kiểm chứng `Reader` bị `403` toàn bộ `/api/admin/*`, `Editor` vào được quản lý nội dung nhưng bị `403` ở `/users` & `/audit` (`PTPMCN-55`), chỉ `Admin` có toàn quyền.
