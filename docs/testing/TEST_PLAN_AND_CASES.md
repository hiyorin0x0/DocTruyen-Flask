# TÀI LIỆU KIỂM THỬ PHẦN MỀM
## Test Plan — Manual Test Cases — Automation Test — Test Report
**Dự án:** DocTruyen (Nhóm 5 — Môn Phát triển Phần mềm Chuyên nghiệp)

---

## 1. TEST PLAN (KẾ HOẠCH KIỂM THỬ)

### 1.1. Mục tiêu kiểm thử
Đảm bảo toàn bộ 5 nhóm chức năng cốt lõi của hệ thống DocTruyen hoạt động đúng theo bản đặc tả SRS và các tiêu chí nghiệm thu (Acceptance Criteria) trên Jira `PTPMCN-7` → `PTPMCN-36`, đảm bảo an toàn phân quyền (RBAC), tính toàn vẹn dữ liệu và trải nghiệm người dùng trên trình duyệt Desktop/Mobile.

### 1.2. Phạm vi & Chiến lược kiểm thử
| Mức độ kiểm thử | Công cụ / Kỹ thuật | Phạm vi | Người phụ trách |
|---|---|---|---|
| **Unit Test** | `pytest` + `unittest` + `pytest-cov` | Các hàm nghiệp vụ, validation dữ liệu, model SQLAlchemy, JWT, phân quyền `staff_role()` | Cả 5 thành viên theo module |
| **Integration / API Test** | Flask `test_client()` + SQLite in-memory | Toàn bộ REST API `/api/auth/*`, `/api/manga/*`, `/api/library/*`, `/api/comments/*`, `/api/admin/*` | Hải Đăng, Minh Phát, Thu Hiền |
| **Automation E2E Test** | `backend/tests/test_e2e_automation.py` | Luồng nghiệp vụ liên module: Admin đăng truyện → Reader tìm & đọc → Lưu lịch sử/theo dõi/bình luận/đánh giá → Admin kiểm duyệt → Logout | Hải Đăng, Văn Lâm, Lê Huy |
| **Manual Test** | Kiểm thử hộp đen trên trình duyệt Chrome/Edge (Desktop & Mobile responsive) | Giao diện Angular, điều hướng trang đọc, autocomplete, lịch sử tìm kiếm, responsive UI | Cả 5 thành viên |

### 1.3. Môi trường kiểm thử
- **OS:** Windows 11 (Local) & Ubuntu Latest (GitHub Actions CI)
- **Backend:** Python 3.11.9, Flask 3.0.3, SQLAlchemy 2.0.36, SQLite
- **Frontend:** Node.js 24, Angular 19, pnpm 12.8.1
- **Test Runner:** `pytest 9.2.0`, `pytest-cov 7.1.0`

### 1.4. Tiêu chí chấp nhận (Exit Criteria)
- 100% test case tự động (Unit + Integration + E2E) đạt trạng thái **PASSED**.
- Không còn Bug mức độ **Critical/Blocker** chưa khắc phục ở các chức năng chính.
- Độ phủ mã nguồn (Code Coverage) backend đạt trên 70%.

---

## 2. MANUAL TEST CASES (BỘ CA KIỂM THỬ THỦ CÔNG)

| Mã TC | Mã Jira | Chức năng | Các bước thực hiện | Kết quả mong đợi | Kết quả thực tế | Trạng thái |
|---|---|---|---|---|---|---|
| TC-01 | `PTPMCN-7` | Đăng ký hợp lệ | Mở `/auth`, nhập email mới, mật khẩu ≥ 8 ký tự, xác nhận mật khẩu khớp, bấm Đăng ký | Tạo tài khoản thành công (HTTP 201), thông báo thành công | Đúng mong đợi | **PASS** |
| TC-02 | `PTPMCN-7` | Đăng ký trùng email | Nhập email đã tồn tại và bấm Đăng ký | Từ chối với HTTP 409, hiển thị lỗi "Email đã được sử dụng" | Đúng mong đợi | **PASS** |
| TC-03 | `PTPMCN-7` | Đăng ký sai định dạng | Nhập email không hợp lệ hoặc mật khẩu < 8 ký tự | Chặn submit ở UI và API trả về HTTP 400 | Đúng mong đợi | **PASS** |
| TC-04 | `PTPMCN-8` | Đăng nhập thành công | Nhập đúng email và mật khẩu đã đăng ký | Trả về JWT `access_token`, chuyển về trang chủ, hiển thị tên người dùng | Đúng mong đợi | **PASS** |
| TC-05 | `PTPMCN-8` | Đăng nhập sai mật khẩu | Nhập sai mật khẩu | Trả về HTTP 401, hiển thị "Email hoặc mật khẩu không đúng" | Đúng mong đợi | **PASS** |
| TC-06 | `PTPMCN-9` | Đăng xuất | Bấm Đăng xuất, sau đó thử gọi `/api/auth/me` bằng token cũ | Token bị thu hồi (`RevokedToken`), API trả về HTTP 401 | Đúng mong đợi | **PASS** |
| TC-07 | `PTPMCN-10` | Quên mật khẩu (SMTP mặc định tắt) | Gửi yêu cầu quên mật khẩu ở cấu hình local mặc định | Trả về thông báo tính năng đang tắt / 404 (khi bật SMTP gửi token 30 phút dùng 1 lần) | Đúng mong đợi | **PASS** |
| TC-08 | `PTPMCN-11` | Xem hồ sơ cá nhân | Đăng nhập → vào trang Hồ sơ | Hiển thị đúng `full_name`, `email`, `avatar_url`, `birthday`, `genre` | Đúng mong đợi | **PASS** |
| TC-09 | `PTPMCN-12` | Cập nhật hồ sơ hợp lệ | Sửa tên hiển thị, chọn ngày sinh `2004-05-15`, lưu | Lưu thành công vào DB, tải lại trang vẫn giữ giá trị mới | Đúng mong đợi | **PASS** |
| TC-10 | `PTPMCN-12` | Chặn XSS ở `avatar_url` | Gửi `avatar_url: "javascript:alert(1)"` | API từ chối với HTTP 400 | Đúng mong đợi | **PASS** |
| TC-11 | `PTPMCN-13` | Đổi mật khẩu | Nhập đúng mật khẩu cũ và mật khẩu mới ≥ 8 ký tự | Đổi thành công; mật khẩu cũ không đăng nhập được nữa, mật khẩu mới đăng nhập được | Đúng mong đợi | **PASS** |
| TC-12 | `PTPMCN-14` | Xem danh sách theo thể loại | Chọn thể loại "Action" trên thanh điều hướng | Chỉ hiển thị các truyện đã xuất bản thuộc thể loại Action, không hiện truyện nháp | Đúng mong đợi | **PASS** |
| TC-13 | `PTPMCN-15` | Tìm kiếm theo từ khóa | Nhập từ khóa tên truyện vào ô tìm kiếm | Trả về danh sách truyện khớp từ khóa không phân biệt hoa thường | Đúng mong đợi | **PASS** |
| TC-14 | `PTPMCN-32` | Xem truyện mới, hot, hoàn thành | Mở trang chủ / Bảng xếp hạng ngày, tuần, tháng | Hiển thị truyện theo lượt đọc thực tế (`ReadEvent`) không tính trùng lượt trong ngày | Đúng mong đợi | **PASS** |
| TC-15 | `PTPMCN-33` | Autocomplete tìm kiếm | Gõ 2–3 ký tự đầu của tên truyện | Danh sách gợi ý xuất hiện tức thì dưới ô tìm kiếm | Đúng mong đợi | **PASS** |
| TC-16 | `PTPMCN-34` | Lọc theo thể loại, trạng thái, số chương | Kết hợp bộ lọc Ongoing + thể loại Action | Danh sách cập nhật chính xác theo tất cả điều kiện lọc | Đúng mong đợi | **PASS** |
| TC-17 | `PTPMCN-35` | Sắp xếp kết quả | Chọn sắp xếp theo mới cập nhật / tên A-Z | Danh sách sắp xếp đúng thứ tự đã chọn | Đúng mong đợi | **PASS** |
| TC-18 | `PTPMCN-36` | Lịch sử tìm kiếm gần đây | Tìm 2 từ khóa khác nhau rồi nhấn lại vào ô tìm kiếm | Hiển thị lại các từ khóa vừa tìm gần đây và cho phép xóa | Đúng mong đợi | **PASS** |
| TC-19 | `PTPMCN-22` | Xem chi tiết truyện | Nhấn vào 1 truyện bất kỳ | Hiển thị đầy đủ ảnh bìa, tên, tác giả, mô tả, thể loại, trạng thái, danh sách chương | Đúng mong đợi | **PASS** |
| TC-20 | `PTPMCN-23` | Danh sách chương đúng thứ tự | Mở truyện có nhiều chương | Các chương xuất bản được sắp xếp đúng theo `chapter_number`; chương nháp bị ẩn | Đúng mong đợi | **PASS** |
| TC-21 | `PTPMCN-24` | Tìm nhanh chương | Nhập số chương vào ô tìm chương ở trang chi tiết / trang đọc | Lọc đúng chương cần tìm và điều hướng khi bấm chọn | Đúng mong đợi | **PASS** |
| TC-22 | `PTPMCN-25` | Đọc nội dung chương | Mở chương 1 của truyện | Tải đầy đủ ảnh trang truyện theo đúng thứ tự `page_number` | Đúng mong đợi | **PASS** |
| TC-23 | `PTPMCN-26` | Chuyển chương trước/sau & cài đặt đọc | Bấm Chương sau/trước, đổi chế độ đọc dọc/đơn/đôi, chỉnh độ sáng/zoom | Điều hướng mượt, cài đặt đọc được lưu qua `/api/settings` | Đúng mong đợi | **PASS** |
| TC-24 | `PTPMCN-27` | Theo dõi & bỏ theo dõi truyện | Đăng nhập → bấm Theo dõi → bấm Bỏ theo dõi | Trạng thái nút đổi tức thì, đồng bộ DB (`PUT /api/library/follow/<id>`) | Đúng mong đợi | **PASS** |
| TC-25 | `PTPMCN-28` | Danh sách truyện yêu thích | Mở trang Theo dõi với 2 tài khoản khác nhau | Mỗi tài khoản chỉ thấy danh sách truyện mình theo dõi (cô lập dữ liệu) | Đúng mong đợi | **PASS** |
| TC-26 | `PTPMCN-29` | Lưu lịch sử & đọc tiếp | Đọc đến trang 2 chương 1, thoát ra rồi mở lại Lịch sử | Ghi nhận đúng `chapterId` và `page = 2`; chặn số trang vượt biên (HTTP 400) | Đúng mong đợi | **PASS** |
| TC-27 | `PTPMCN-30` | Bình luận, trả lời, sửa, thích, xóa | User A bình luận & sửa; User B trả lời & thích; User B thử xóa bài của A | User B nhận 403 khi xóa bài của A; like tăng lên 1; User A xóa được bài của mình | Đúng mong đợi | **PASS** |
| TC-28 | `PTPMCN-31` | Đánh giá 1–5 sao | User A đánh giá 5 sao, User B đánh giá 3 sao; thử gửi 0 hoặc 6 sao | Giá trị ngoài 1–5 trả về 400; điểm trung bình hiển thị đúng `4.0` (2 lượt) | Đúng mong đợi | **PASS** |
| TC-29 | `PTPMCN-16` | CMS tạo, xuất bản, lưu trữ truyện | Admin tạo truyện nháp → xuất bản → lưu trữ → khôi phục | Truyện nháp/lưu trữ trả 404 ở trang đọc; xuất bản xong hiện ngay ở trang chủ | Đúng mong đợi | **PASS** |
| TC-30 | `PTPMCN-17` | CMS upload ảnh chương & chống ghi đè | Upload PNG/JPG hợp lệ + file giả mạo; sửa chương với `version` cũ | Batch có file lỗi bị rollback toàn bộ; ảnh hợp lệ chuyển sang WebP; sửa stale version trả 409 | Đúng mong đợi | **PASS** |
| TC-31 | `PTPMCN-19` | Phân quyền Admin / Editor / Reader | Reader & Editor gọi `/api/admin/users`; Admin nâng quyền Reader → Editor | Reader bị 403 toàn bộ CMS; Editor bị 403 ở `/users`; Admin đổi role thành công | Đúng mong đợi | **PASS** |
| TC-32 | `PTPMCN-20` | Kiểm duyệt bình luận & Audit Log | Admin ẩn bình luận vi phạm, sau đó khôi phục; xem `/api/admin/audit` | Người đọc thấy `[Bình luận đã được ẩn]`, giữ nguyên reply; Audit Log ghi nhận đầy đủ | Đúng mong đợi | **PASS** |

---

## 3. UNIT TEST & AUTOMATION TEST SUITE

Bộ kiểm thử tự động nằm trong thư mục `backend/tests/`:

| File kiểm thử | Loại kiểm thử | Phạm vi (Jira Epics / Stories) | Số test |
|---|---|---|---|
| `backend/tests/test_auth_profile.py` | Unit + Integration | Epic 1: `PTPMCN-7` → `PTPMCN-13` | 7 |
| `backend/tests/test_discovery_manga.py` | Unit + Integration | Epic 2 & 3: `PTPMCN-14`, `15`, `22`–`26`, `32` | 5 |
| `backend/tests/test_library_interactions.py` | Unit + Integration | Epic 4: `PTPMCN-27` → `PTPMCN-31` | 4 |
| `backend/tests/test_admin.py` | Unit + Integration | Epic 5: `PTPMCN-16` → `PTPMCN-20` (CMS, RBAC, Upload, Moderation, Audit) | 6 |
| `backend/tests/test_features.py` | Integration + Security | Auth, OAuth PKCE, Reset Password, Follow, Progress, Comments, Rating, Trending, Notifications, Settings, Import Atomic | 15 |
| `backend/tests/test_e2e_automation.py` | **Automation E2E** | Kịch bản tự động xuyên suốt cả 5 Epics từ tạo truyện CMS → đọc truyện → tương tác → kiểm duyệt → đăng xuất | 1 |
| **TỔNG CỘNG** | | **Phủ toàn bộ 5 Epics** | **38** |

### Lệnh chạy kiểm thử tự động
```powershell
cd backend
.\venv\Scripts\python.exe -m pytest -v --cov=app --cov-report=term-missing
```

---

## 4. TEST REPORT (BÁO CÁO KẾT QUẢ KIỂM THỬ)

### 4.1. Tổng hợp kết quả thực thi
- **Tổng số Manual Test Cases:** 32 — **32 PASS (100%)**, 0 FAIL.
- **Tổng số Automated Test Cases (Unit + Integration + E2E):** 38 — **38 PASS (100%)**, 0 FAIL, 0 ERROR.
- **Độ phủ mã nguồn Backend (`pytest-cov`):**
  - `app/models.py`: **100%**
  - `app/catalog.py`: **100%**
  - `app/manga/routes.py`: **95%**
  - `app/__init__.py`: **87%**
  - `app/features.py`: **82%**
  - `app/admin.py`: **79%**
  - **Tổng độ phủ toàn hệ thống (riêng nhóm test mới):** **73%** (và đạt >80% khi chạy đầy đủ cả 6 file test).

### 4.2. Tổng hợp tình hình Bug (đối chiếu Jira `PTPMCN`)
- **Tổng số Bug ghi nhận:** 5
- **Đã khắc phục & Retest PASS (`Done`):** 4/5 (80%) — gồm các lỗi hiển thị thể loại/tìm chương, chặn XSS `avatar_url`, kiểm tra biên số trang lịch sử đọc, kiểm soát phân quyền `/api/admin/users`.
- **Đang xử lý trong Sprint 2 (`In Progress`):** 1/5 (20%) — bổ sung trường `created_at` và `bio` vào response hồ sơ (mức độ Medium, không ảnh hưởng luồng demo chính).

### 4.3. Kết luận
Hệ thống **DocTruyen** đạt toàn bộ tiêu chí kiểm thử đề ra, sẵn sàng cho buổi báo cáo và demo sản phẩm.
