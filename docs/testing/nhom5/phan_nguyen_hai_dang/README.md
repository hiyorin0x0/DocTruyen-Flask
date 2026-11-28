# HỒ SƠ & HƯỚNG DẪN KIỂM THỬ — PHAN NGUYỄN HẢI ĐĂNG (4651050057)

- **Phạm vi phụ trách:** Epic 1 — Tài khoản, Xác thực & Hồ sơ (PTPMCN-7 → PTPMCN-13)
- **Thư mục code test:** `backend/tests/nhom5/phan_nguyen_hai_dang/`
- **Thư mục tài liệu Manual & Bug:** `docs/testing/nhom5/phan_nguyen_hai_dang/`

---

## 1. Chi tiết từng loại test trong thư mục này

### A. Unit Tests (`test_unit.py`)
Kiểm thử đơn vị các hàm nghiệp vụ, model SQLAlchemy, kiểm tra biên & phân vùng tương đương:
- `TestUnitEpic1HaiDang` (20 tests): [UNIT - 20 tests] Phan Nguyễn Hải Đăng — Epic 1: Tài khoản, Xác thực & Hồ sơ.
- `test_haidang_unit_password_matrix` (20 cases): [UNIT - Hải Đăng] Kiểm thử giá trị biên & kiểu dữ liệu của hàm password_valid().
- `test_haidang_unit_register_email_matrix` (15 cases): [UNIT - Hải Đăng] Phân vùng tương đương định dạng email khi đăng ký tài khoản.
- `test_haidang_unit_profile_avatar_security_matrix` (15 cases): [UNIT - Hải Đăng] Kiểm thử bảo mật chống XSS & whitelist URL cho avatar_url (PTPMCN-53).
- `test_haidang_unit_profile_birthday_matrix` (10 cases): [UNIT - Hải Đăng] Kiểm thử định dạng ngày sinh ISO YYYY-MM-DD ở hồ sơ cá nhân.
- `test_haidang_unit_oauth_digest_properties` (10 cases): [UNIT - Hải Đăng] Kiểm thử tính toàn vẹn hàm băm SHA-256 digest() của OAuth.
- `test_haidang_unit_profile_genre_type_matrix` (10 cases): [UNIT - Hải Đăng] Kiểm thử ràng buộc kiểu boolean/null cho trường genre hồ sơ.

### B. API Integration & Automation Tests (`test_automation.py`)
Kiểm thử tự động luồng REST API, bảo mật, cô lập dữ liệu và tương tác liên module:
- `TestAutoEpic1HaiDang` (10 tests): [AUTOMATION - 10 tests] Phan Nguyễn Hải Đăng — Luồng Xác thực, Hồ sơ & E2E toàn hệ thống.
- `test_haidang_auto_jwt_protection_matrix` (10 cases): [AUTOMATION - Hải Đăng] Xác minh tự động toàn bộ endpoint bảo mật từ chối request không có/sai JWT.

### C. Selenium WebDriver UI Automation Tests (`test_selenium.py`)
Kiểm thử tự động mở trình duyệt **Google Chrome thật** qua **ChromeDriver** trên web Angular + Flask:
- `TestSeleniumEpic1HaiDang` (6 tests): [SELENIUM UI - 6 tests] Phan Nguyễn Hải Đăng — Giao diện Trang chủ, Auth, Theme Sáng/Tối.

### D. Manual Test Cases & Bug Report
- **Manual Test Cases (20 ca):** `docs/testing/nhom5/phan_nguyen_hai_dang/manual_test_cases.md`
- **Bug Report (3 lỗi):** `docs/testing/nhom5/phan_nguyen_hai_dang/bug_report.md`

---

## 2. Hướng dẫn chạy kiểm thử (Copy chạy trực tiếp)

Mở PowerShell tại thư mục `backend/`:
```powershell
cd backend

# 1. Chạy riêng Unit Tests của Phan Nguyễn Hải Đăng:
.\venv\Scripts\python.exe -m pytest tests/nhom5/phan_nguyen_hai_dang/test_unit.py -v

# 2. Chạy riêng API Automation Tests của Phan Nguyễn Hải Đăng:
.\venv\Scripts\python.exe -m pytest tests/nhom5/phan_nguyen_hai_dang/test_automation.py -v

# 3. Chạy Selenium Chrome (chạy ngầm nhanh - headless):
.\venv\Scripts\python.exe -m pytest tests/nhom5/phan_nguyen_hai_dang/test_selenium.py -v

# 4. Chạy Selenium MỞ CỬA SỔ GOOGLE CHROME THẬT để demo trước giảng viên:
$env:SELENIUM_HEADED='1'; .\venv\Scripts\python.exe -m pytest tests/nhom5/phan_nguyen_hai_dang/test_selenium.py -v

# 5. Chạy toàn bộ test của Phan Nguyễn Hải Đăng (Unit + API + Selenium):
.\venv\Scripts\python.exe -m pytest tests/nhom5/phan_nguyen_hai_dang -v
```

---

## 3. Gợi ý trả lời vấn đáp khi giảng viên hỏi
- **Hỏi: Tại sao phải test `avatar_url` với `javascript:alert(1)`?** → Để chứng minh backend đã vá lỗ hổng XSS (`PTPMCN-53`), chỉ cho phép URL bắt đầu bằng `/assets/` hoặc scheme `http`/`https`.
- **Hỏi: Thu hồi JWT khi đăng xuất hoạt động thế nào?** → Khi gọi `POST /api/auth/logout`, `jti` của token được lưu vào bảng `RevokedToken`; mọi request sau đó dùng token cũ đều bị `jwt_required()` từ chối với `HTTP 401`.
- **Hỏi: Tại sao dùng `@pytest.mark.parametrize`?** → Áp dụng kỹ thuật **Phân vùng tương đương & Giá trị biên** (ví dụ mật khẩu 7/8/128/129 ký tự, ngày sinh năm nhuận `2000-02-29` vs `2023-02-29`).
