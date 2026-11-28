# BÁO CÁO KỊCH BẢN & KẾT QUẢ KIỂM THỬ PHẦN MỀM
## Test Plan — Test Scenarios — Test Cases — Automation Suite — Defect Log — Test Report

- **Môn học:** Phát triển Phần mềm Chuyên nghiệp (PTPMCN)
- **Đề tài:** Website đọc truyện tranh trực tuyến **DocTruyen (Raiku)**
- **Nhóm thực hiện:** Nhóm 5
- **Kho mã nguồn:** `https://github.com/hiyorin0x0/DocTruyen-Flask`
- **Quản lý dự án:** Jira `PTPMCN` (`PTPMCN-1` → `PTPMCN-56`)
- **Phạm vi kiểm thử:** Sprint 1 (Hoàn tất 5 Epics cốt lõi + Tính năng nâng cao UI/UX & AI)

---

## 1. KẾ HOẠCH KIỂM THỬ (TEST PLAN)

### 1.1. Mục tiêu kiểm thử
- Xác minh toàn bộ 5 nhóm chức năng chính (**5 Epics, 29 User Stories** từ `PTPMCN-7` đến `PTPMCN-36`) hoạt động chính xác theo tài liệu SRS và Acceptance Criteria trên Jira.
- Đảm bảo an toàn bảo mật: xác thực JWT, thu hồi token khi đăng xuất, chống XSS ở dữ liệu hồ sơ, kiểm soát phân quyền RBAC 3 cấp (`Admin` / `Editor` / `Reader`), chống ghi đè đồng thời (Optimistic Locking `409 Conflict`) và kiểm tra tính nguyên tử (atomic rollback) khi upload ảnh chương.
- Đảm bảo trải nghiệm người dùng ổn định trên Desktop & Mobile (Dark/Light Mode, trình đọc 1 trang / 2 trang lật 3D, View Transitions, AI Gợi ý truyện).

### 1.2. Chiến lược & Mức độ kiểm thử

| Mức độ kiểm thử | Công cụ / Kỹ thuật | Phạm vi áp dụng | Người phụ trách |
|---|---|---|---|
| **Unit Test** | `pytest 9.2.0`, `unittest`, `pytest-cov 7.1.0` | Validation dữ liệu, model SQLAlchemy, JWT/RevokedToken, phân quyền `staff_role()`, tính điểm đánh giá, logic lọc & gợi ý AI | Cả 5 thành viên |
| **Integration / API Test** | Flask `test_client()` + SQLite in-memory | Toàn bộ REST API `/api/auth/*`, `/api/manga/*`, `/api/library/*`, `/api/comments/*`, `/api/ai/*`, `/api/admin/*` | Hải Đăng, Minh Phát, Thu Hiền |
| **Automation E2E Test** | `backend/tests/test_e2e_automation.py` | Kịch bản xuyên suốt 5 Epics: Admin tạo & xuất bản truyện → Reader tìm, đọc, lưu lịch sử, theo dõi, bình luận, đánh giá → Admin kiểm duyệt → Logout | Hải Đăng, Văn Lâm, Lê Huy |
| **Manual & UI/UX Test** | Kiểm thử hộp đen trên Chrome/Edge (Desktop 1440px & Mobile 390px) | Luồng người dùng cuối, giao diện Dark/Light Mode, lật trang 3D, autocomplete, lịch sử tìm kiếm, responsive & View Transitions | Cả 5 thành viên |

### 1.3. Phân công thành viên kiểm thử (Nhóm 5)

| MSSV | Họ tên | Vai trò | Phạm vi kiểm thử phụ trách |
|---|---|---|---|
| `4651050057` | Phan Nguyễn Hải Đăng | Nhóm trưởng / QA Lead | Epic 1 (Tài khoản & Xác thực), Automation E2E, CI/CD, Tổng hợp Test Report |
| `4651050139` | Phạm Văn Lâm | Dev / Tester | Epic 2 (Khám phá, Tìm kiếm, Lọc, Trending, AI Recommender) |
| `4651050099` | Trần Lê Huy | Dev / Tester | Epic 3 (Chi tiết truyện, Danh sách chương, Trình đọc 1/2 trang 3D) |
| `4651050197` | Lê Minh Phát | Dev / Tester | Epic 4 (Thư viện cá nhân, Theo dõi, Lịch sử đọc, Bình luận, Đánh giá sao) |
| `4651050075` | Đặng Thị Thu Hiền | Dev / Tester | Epic 5 (CMS Quản trị, RBAC, Upload WebP, Kiểm duyệt bình luận, Audit Log) |

### 1.4. Môi trường kiểm thử
- **Hệ điều hành:** Windows 11 (Local) & Ubuntu Latest (GitHub Actions CI `.github/workflows/ci.yml`)
- **Backend:** Python `3.11.9`, Flask `3.0.3`, SQLAlchemy `2.0.36`, Pillow, SQLite
- **Frontend:** Node.js `24`, Angular `21`, TailwindCSS, `pnpm`
- **Trình duyệt kiểm thử thủ công:** Google Chrome / Microsoft Edge (mới nhất)

### 1.5. Tiêu chí đầu vào & đầu ra (Entry / Exit Criteria)
- **Entry Criteria:** Mã nguồn các module đã merge vào nhánh `develop`/`main`, build Frontend Angular không lỗi (`pnpm run build`), database seed đầy đủ dữ liệu mẫu.
- **Exit Criteria:**
  - 100% Automated Tests (Unit + Integration + E2E) đạt **PASS**.
  - 100% Manual Test Cases cho luồng chính đạt **PASS**.
  - Độ phủ mã nguồn Backend (`pytest-cov`) đạt **≥ 70%** *(Thực tế đạt **85%**).*
  - Không còn Bug mức độ **Critical / High** chưa xử lý.

---

## 2. DANH MỤC KỊCH BẢN KIỂM THỬ (TEST SCENARIOS)

| Mã TS | Epic / Nhóm chức năng | Tên kịch bản kiểm thử | Các Test Case liên quan |
|---|---|---|---|
| **TS-01** | Epic 1 — Tài khoản & Xác thực | Đăng ký, đăng nhập, đăng xuất và thu hồi JWT token | `TC-01` → `TC-06` |
| **TS-02** | Epic 1 — Tài khoản & Xác thực | Quên mật khẩu, xem/cập nhật hồ sơ, chống XSS và đổi mật khẩu | `TC-07` → `TC-11` |
| **TS-03** | Epic 2 — Khám phá & Tìm kiếm | Trang chủ, duyệt thể loại, bảng xếp hạng Trending không trùng lượt | `TC-12`, `TC-14` |
| **TS-04** | Epic 2 — Khám phá & Tìm kiếm | Tìm kiếm từ khóa, Autocomplete, Lọc đa điều kiện, Sắp xếp & Lịch sử tìm kiếm | `TC-13`, `TC-15` → `TC-18` |
| **TS-05** | Epic 3 — Chi tiết truyện & Đọc chương | Xem chi tiết truyện, danh sách chương đúng thứ tự, ẩn chương nháp & tìm nhanh chương | `TC-19` → `TC-21` |
| **TS-06** | Epic 3 — Chi tiết truyện & Đọc chương | Đọc nội dung chương, chuyển chương, lưu cài đặt đọc & chế độ lật trang 3D toàn màn hình | `TC-22`, `TC-23`, `TC-34` |
| **TS-07** | Epic 4 — Thư viện & Tương tác | Theo dõi/bỏ theo dõi, cô lập dữ liệu tài khoản & lưu lịch sử đọc tiếp đúng trang | `TC-24` → `TC-26` |
| **TS-08** | Epic 4 — Thư viện & Tương tác | Bình luận, trả lời, sửa, thích, xóa có kiểm quyền & Đánh giá 1–5 sao | `TC-27`, `TC-28` |
| **TS-09** | Epic 5 — Quản trị hệ thống CMS | Vòng đời xuất bản truyện (Nháp → Xuất bản → Lưu trữ → Khôi phục) | `TC-29` |
| **TS-10** | Epic 5 — Quản trị hệ thống CMS | Upload ảnh chương nguyên tử (WebP), chống file giả mạo & chống ghi đè `version` (409) | `TC-30` |
| **TS-11** | Epic 5 — Quản trị hệ thống CMS | Phân quyền RBAC (`Admin`/`Editor`/`Reader`), kiểm duyệt bình luận & Audit Log | `TC-31`, `TC-32` |
| **TS-12** | Nâng cao — AI & UI/UX | Gợi ý truyện bằng AI (`/api/ai/recommend`), Light/Dark Mode & View Transitions trái/phải | `TC-33`, `TC-35`, `TC-36` |

---

## 3. BỘ CA KIỂM THỬ CHI TIẾT (36 MANUAL & FUNCTIONAL TEST CASES)

### 3.1. Epic 1 — Tài khoản & Xác thực (`PTPMCN-7` → `PTPMCN-13`)

| Mã TC | Jira | Kịch bản | Tên ca kiểm thử | Điều kiện tiên quyết & Dữ liệu đầu vào | Các bước thực hiện | Kết quả mong đợi | Thực tế | Kết quả |
|---|---|---|---|---|---|---|---|---|
| **TC-01** | `PTPMCN-7` | TS-01 | Đăng ký tài khoản hợp lệ | Chưa đăng nhập. Input: `email="newuser@raiku.vn"`, `password="MatKhau123!"`, `confirm="MatKhau123!"` | 1. Mở `/auth` → tab Đăng ký<br>2. Nhập đầy đủ thông tin hợp lệ<br>3. Bấm **Đăng ký** | API trả về `HTTP 201`, tạo bản ghi `User`, hiển thị thông báo thành công | Đúng mong đợi | **PASS** |
| **TC-02** | `PTPMCN-7` | TS-01 | Đăng ký trùng email | Tài khoản `newuser@raiku.vn` đã tồn tại trong DB | 1. Mở `/auth` → tab Đăng ký<br>2. Nhập lại email đã tồn tại và mật khẩu hợp lệ<br>3. Bấm **Đăng ký** | API trả về `HTTP 409 Conflict`, UI thông báo *"Email đã được sử dụng"* | Đúng mong đợi | **PASS** |
| **TC-03** | `PTPMCN-7` | TS-01 | Đăng ký sai định dạng email / mật khẩu yếu | Input: `email="abc@"`, `password="12345"` (< 8 ký tự) | 1. Nhập email sai cú pháp hoặc mật khẩu < 8 ký tự<br>2. Bấm **Đăng ký** | UI chặn submit và hiển thị lỗi; gọi trực tiếp API trả về `HTTP 400` | Đúng mong đợi | **PASS** |
| **TC-04** | `PTPMCN-8` | TS-01 | Đăng nhập thành công | Đã có tài khoản `newuser@raiku.vn` / `MatKhau123!` | 1. Mở `/auth` → tab Đăng nhập<br>2. Nhập đúng email và mật khẩu<br>3. Bấm **Đăng nhập** | API trả `HTTP 200` + JWT `access_token`, chuyển về trang chủ, hiển thị tên/avatar trên Header | Đúng mong đợi | **PASS** |
| **TC-05** | `PTPMCN-8` | TS-01 | Đăng nhập sai mật khẩu | Input: `email="newuser@raiku.vn"`, `password="SaiMatKhau"` | 1. Nhập email đúng, mật khẩu sai<br>2. Bấm **Đăng nhập** | API trả `HTTP 401`, hiển thị *"Email hoặc mật khẩu không đúng"*, không cấp token | Đúng mong đợi | **PASS** |
| **TC-06** | `PTPMCN-9` | TS-01 | Đăng xuất & thu hồi JWT | Đang đăng nhập với token `T1` | 1. Bấm **Đăng xuất**<br>2. Gọi `GET /api/auth/me` với header `Authorization: Bearer T1` | Token `T1` được lưu vào bảng `RevokedToken`; gọi lại API trả `HTTP 401` | Đúng mong đợi | **PASS** |
| **TC-07** | `PTPMCN-10` | TS-02 | Quên mật khẩu (cấu hình mặc định & SMTP) | Môi trường local tắt SMTP; môi trường test bật mock SMTP | 1. Gửi `POST /api/auth/forgot-password` ở local mặc định<br>2. Chạy luồng reset mật khẩu với mock SMTP và thử dùng lại link lần 2 | Local mặc định trả trạng thái tắt/404 an toàn; khi bật SMTP gửi token 30 phút dùng 1 lần, lần 2 bị từ chối | Đúng mong đợi | **PASS** |
| **TC-08** | `PTPMCN-11` | TS-02 | Xem hồ sơ cá nhân | Đang đăng nhập | 1. Bấm vào avatar → mở trang Hồ sơ / gọi `GET /api/auth/me` & `/api/profile` | Hiển thị đúng `full_name`, `email`, `avatar_url`, `birthday`, `genre`, `role` | Đúng mong đợi | **PASS** |
| **TC-09** | `PTPMCN-12` | TS-02 | Cập nhật hồ sơ hợp lệ | Đang đăng nhập. Input: `full_name="Hải Đăng"`, `birthday="2004-05-15"` | 1. Mở trang Hồ sơ<br>2. Chỉnh sửa tên và ngày sinh<br>3. Bấm **Lưu** và tải lại trang (`F5`) | API trả `HTTP 200`, dữ liệu lưu bền vững vào DB sau khi tải lại trang | Đúng mong đợi | **PASS** |
| **TC-10** | `PTPMCN-12` | TS-02 | Chặn tấn công XSS ở `avatar_url` | Đang đăng nhập. Input: `avatar_url="javascript:alert(1)"` | 1. Gửi `PUT /api/auth/profile` với `avatar_url="javascript:alert(1)"` | API từ chối với `HTTP 400`, không lưu đường dẫn độc hại vào DB | Đúng mong đợi | **PASS** |
| **TC-11** | `PTPMCN-13` | TS-02 | Đổi mật khẩu & đăng nhập lại | Đang đăng nhập với `MatKhau123!`. Đổi sang `MatKhauMoi456!` | 1. Vào mục Đổi mật khẩu, nhập mật khẩu cũ + mới<br>2. Bấm Lưu → Đăng xuất<br>3. Thử đăng nhập lại bằng mật khẩu cũ, sau đó mật khẩu mới | Mật khẩu cũ bị từ chối (`401`), mật khẩu mới đăng nhập thành công (`200`) | Đúng mong đợi | **PASS** |

---

### 3.2. Epic 2 — Khám phá, Tìm kiếm & Bảng xếp hạng (`PTPMCN-14`, `15`, `32` → `36`)

| Mã TC | Jira | Kịch bản | Tên ca kiểm thử | Điều kiện tiên quyết & Dữ liệu đầu vào | Các bước thực hiện | Kết quả mong đợi | Thực tế | Kết quả |
|---|---|---|---|---|---|---|---|---|
| **TC-12** | `PTPMCN-14` | TS-03 | Duyệt truyện theo thể loại | DB có truyện đã xuất bản thuộc `Action`, `Fantasy` và 1 truyện `draft` thuộc `Action` | 1. Mở trang `/genre`<br>2. Chọn thể loại **Action** | Chỉ hiển thị các truyện **đã xuất bản** thuộc thể loại Action; truyện nháp không xuất hiện | Đúng mong đợi | **PASS** |
| **TC-13** | `PTPMCN-15` | TS-04 | Tìm kiếm truyện theo từ khóa | DB có truyện *"Frieren: Pháp Sư Tiễn Táng"* | 1. Mở `/search` hoặc thanh tìm kiếm Header<br>2. Nhập `"frieren"` (chữ thường) → Enter | Trả về đúng truyện khớp từ khóa không phân biệt hoa thường | Đúng mong đợi | **PASS** |
| **TC-14** | `PTPMCN-32` | TS-03 | Xem Trang chủ & Bảng xếp hạng Trending | Nhiều người đọc khác nhau mở các chương truyện trong ngày | 1. Mở Trang chủ (`Hot trong ngày`, `Mới cập nhật`)<br>2. Mở `/trending` chuyển đổi tab Ngày / Tuần / Tháng<br>3. Một user tải lại chương đó 5 lần liên tiếp | Bảng xếp hạng hiển thị đúng theo `ReadEvent` thực tế; 1 người đọc mở lại cùng 1 truyện trong ngày không bị cộng dồn trùng lượt | Đúng mong đợi | **PASS** |
| **TC-15** | `PTPMCN-33` | TS-04 | Gợi ý tìm kiếm tự động (Autocomplete) | Đang ở bất kỳ trang nào có Header | 1. Nhấn vào ô tìm kiếm<br>2. Gõ 2–3 ký tự `"One"` hoặc `"Solo"` | Dropdown gợi ý xuất hiện tức thì gồm ảnh bìa, tên truyện, chương mới nhất; click vào chuyển thẳng tới trang chi tiết | Đúng mong đợi | **PASS** |
| **TC-16** | `PTPMCN-34` | TS-04 | Lọc kết hợp đa điều kiện | Mở `/genre` hoặc `/search` | 1. Chọn thể loại `Action`<br>2. Chọn trạng thái `Đang tiến hành (Ongoing)` | Danh sách chỉ hiển thị các truyện thỏa mãn **đồng thời** tất cả điều kiện lọc | Đúng mong đợi | **PASS** |
| **TC-17** | `PTPMCN-35` | TS-04 | Sắp xếp kết quả tìm kiếm | Có từ 3 truyện trở lên trong danh sách | 1. Chọn sắp xếp theo **Mới cập nhật**<br>2. Đổi sang **Tên A → Z** | Thứ tự danh sách thay đổi chính xác theo tiêu chí đã chọn | Đúng mong đợi | **PASS** |
| **TC-18** | `PTPMCN-36` | TS-04 | Lưu & xóa lịch sử tìm kiếm gần đây | Đã tìm lần lượt 2 từ khóa `"Frieren"` và `"Chainsaw"` | 1. Nhấn lại vào ô tìm kiếm (khi đang rỗng)<br>2. Bấm nút xóa 1 từ khóa lịch sử | Hiển thị lại các từ khóa vừa tìm gần đây; bấm xóa thì từ khóa biến mất ngay | Đúng mong đợi | **PASS** |

---

### 3.3. Epic 3 — Chi tiết truyện & Trình đọc chương (`PTPMCN-22` → `PTPMCN-26`)

| Mã TC | Jira | Kịch bản | Tên ca kiểm thử | Điều kiện tiên quyết & Dữ liệu đầu vào | Các bước thực hiện | Kết quả mong đợi | Thực tế | Kết quả |
|---|---|---|---|---|---|---|---|---|
| **TC-19** | `PTPMCN-22` | TS-05 | Xem trang chi tiết truyện | Truyện đã xuất bản có ảnh bìa, tác giả, mô tả, thể loại, chương | 1. Từ Trang chủ bấm vào ảnh bìa/tên 1 truyện bất kỳ (kể cả mục *Hot trong ngày*) | Điều hướng tới `/comic/:id` ngay từ lần click đầu tiên; hiển thị đủ ảnh bìa, tên, tác giả, mô tả, thể loại, trạng thái, điểm đánh giá, danh sách chương | Đúng mong đợi | **PASS** |
| **TC-20** | `PTPMCN-23` | TS-05 | Danh sách chương đúng thứ tự & ẩn chương nháp | Truyện có Chương 1 (published), Chương 2 (published), Chương 3 (draft) | 1. Mở trang chi tiết truyện `/comic/:id`<br>2. Kiểm tra danh sách chương và thử truy cập trực tiếp URL Chương 3 | Danh sách chỉ hiển thị Chương 1, 2 đúng thứ tự `chapter_number`; truy cập trực tiếp Chương 3 trả `404` | Đúng mong đợi | **PASS** |
| **TC-21** | `PTPMCN-24` | TS-05 | Tìm nhanh chương | Truyện có nhiều chương (có cả chương không đặt tiêu đề phụ) | 1. Nhập số chương `"2"` vào ô tìm nhanh chương ở trang chi tiết hoặc thanh công cụ trang đọc<br>2. Bấm chọn kết quả | Lọc chính xác Chương 2 mà không bị lỗi `null` khi chương không có tên; bấm chọn điều hướng đúng chương | Đúng mong đợi | **PASS** |
| **TC-22** | `PTPMCN-25` | TS-06 | Đọc nội dung trang ảnh chương | Chương 1 có 6 trang ảnh WebP (`page_number` 1 → 6) | 1. Mở `/comic/:id/:chapId` | Tải đầy đủ 6 ảnh trang truyện sắc nét đúng thứ tự từ trang 1 đến trang 6 | Đúng mong đợi | **PASS** |
| **TC-23** | `PTPMCN-26` | TS-06 | Chuyển chương & lưu cài đặt trình đọc | Đang đăng nhập và đọc Chương 1 | 1. Bấm **Chương sau** → sang Chương 2, bấm **Chương trước** → về Chương 1<br>2. Mở cài đặt đọc: đổi zoom (`120%`), độ sáng, chế độ đọc<br>3. Tải lại trang | Chuyển chương mượt; cài đặt lưu qua `PUT /api/settings`, giữ nguyên sau khi reload; zoom ngoài biên hợp lệ bị API từ chối | Đúng mong đợi | **PASS** |

---

### 3.4. Epic 4 — Thư viện cá nhân & Tương tác (`PTPMCN-27` → `PTPMCN-31`)

| Mã TC | Jira | Kịch bản | Tên ca kiểm thử | Điều kiện tiên quyết & Dữ liệu đầu vào | Các bước thực hiện | Kết quả mong đợi | Thực tế | Kết quả |
|---|---|---|---|---|---|---|---|---|
| **TC-24** | `PTPMCN-27` | TS-07 | Theo dõi & bỏ theo dõi truyện | Đang đăng nhập ở trang `/comic/:id` | 1. Bấm **Theo dõi**<br>2. Tải lại trang<br>3. Bấm **Bỏ theo dõi** | Nút đổi trạng thái tức thì, gọi `PUT /api/library/follow/:id`, đồng bộ chính xác với DB | Đúng mong đợi | **PASS** |
| **TC-25** | `PTPMCN-28` | TS-07 | Cô lập dữ liệu danh sách yêu thích | Tài khoản A theo dõi Truyện 1; Tài khoản B không theo dõi Truyện 1 | 1. Đăng nhập tài khoản A → mở `/follow`<br>2. Đăng xuất → đăng nhập tài khoản B → mở `/follow` | Tài khoản A thấy Truyện 1; Tài khoản B không thấy dữ liệu của A (cô lập hoàn toàn) | Đúng mong đợi | **PASS** |
| **TC-26** | `PTPMCN-29` | TS-07 | Lưu lịch sử đọc tiếp & kiểm tra biên số trang | Đang đăng nhập. Chương 1 có 6 trang | 1. Đọc Chương 1 đến trang 3 → mở `/history` và bấm **Đọc tiếp**<br>2. Gửi API `PUT /api/library/progress` với `page = 999` hoặc `page = 0` | Lưu đúng `chapterId` và `page = 3`, mở lại đúng vị trí; số trang vượt biên bị API từ chối với `HTTP 400` | Đúng mong đợi | **PASS** |
| **TC-27** | `PTPMCN-30` | TS-08 | Bình luận, trả lời, sửa, thích, xóa & kiểm quyền | 2 tài khoản: User A và User B | 1. User A bình luận và chỉnh sửa nội dung<br>2. User B trả lời bình luận của A và bấm Thích<br>3. User B gọi API xóa bình luận của A<br>4. User A xóa bình luận của chính mình | Lượt thích tăng lên 1; User B bị chặn xóa bài của A (`HTTP 403`); User A xóa được bài của mình | Đúng mong đợi | **PASS** |
| **TC-28** | `PTPMCN-31` | TS-08 | Đánh giá 1–5 sao & tính điểm trung bình | Truyện chưa có đánh giá. 2 tài khoản: User A và User B | 1. User A đánh giá `5` sao, User B đánh giá `3` sao<br>2. Thử gửi đánh giá `0` sao và `6` sao qua API | Giá trị ngoài `[1..5]` trả `HTTP 400`; điểm trung bình tính đúng **`4.0`** (2 lượt đánh giá) | Đúng mong đợi | **PASS** |

---

### 3.5. Epic 5 — Quản trị hệ thống CMS (`PTPMCN-16` → `PTPMCN-20`)

| Mã TC | Jira | Kịch bản | Tên ca kiểm thử | Điều kiện tiên quyết & Dữ liệu đầu vào | Các bước thực hiện | Kết quả mong đợi | Thực tế | Kết quả |
|---|---|---|---|---|---|---|---|---|
| **TC-29** | `PTPMCN-16` | TS-09 | Vòng đời quản lý truyện trong CMS | Đăng nhập tài khoản `admin@raiku.com` (role `admin`) | 1. Vào `/admin`, tạo truyện mới ở trạng thái `draft`<br>2. Bấm **Xuất bản** (`published`)<br>3. Bấm **Lưu trữ** (`archived`)<br>4. Bấm **Khôi phục** (`published`) | Ở trạng thái `draft` và `archived`, người đọc nhận `404` và không thấy ở trang chủ; ở `published`, truyện hiển thị đầy đủ | Đúng mong đợi | **PASS** |
| **TC-30** | `PTPMCN-17` | TS-10 | Upload ảnh chương nguyên tử & Optimistic Locking | Đăng nhập Admin, mở 1 chương trong CMS | 1. Upload batch gồm 1 ảnh PNG hợp lệ + 1 file `.txt` đổi đuôi `.png`<br>2. Upload lại batch chỉ gồm ảnh hợp lệ<br>3. Gửi yêu cầu sửa chương với `version` cũ | Batch lỗi bị **rollback toàn bộ** (không lưu ảnh rác); batch hợp lệ tự động nén sang `.webp`; sửa với `version` cũ bị chặn bằng `HTTP 409 Conflict` | Đúng mong đợi | **PASS** |
| **TC-31** | `PTPMCN-19` | TS-11 | Phân quyền RBAC (`Admin` / `Editor` / `Reader`) | 3 tài khoản với 3 vai trò khác nhau | 1. Reader gọi `/api/admin/mangas`<br>2. Editor gọi `/api/admin/users`<br>3. Admin gọi `/api/admin/users` nâng quyền Reader → Editor | Reader nhận `403` toàn bộ CMS; Editor quản lý được nội dung nhưng nhận `403` ở `/users`; Admin đổi role thành công | Đúng mong đợi | **PASS** |
| **TC-32** | `PTPMCN-20` | TS-11 | Kiểm duyệt bình luận & Nhật ký Audit Log | Có bình luận cha kèm 1 bình luận trả lời (reply) | 1. Admin vào `/admin` → ẩn bình luận cha vi phạm<br>2. Kiểm tra lại trang chi tiết truyện<br>3. Admin khôi phục bình luận và mở tab Audit Log (`/api/admin/audit`) | Khi ẩn, người đọc thấy `[Bình luận đã được ẩn]` nhưng vẫn giữ nguyên reply con; khôi phục trả lại nội dung cũ; mọi thao tác được ghi vào `AdminAudit` | Đúng mong đợi | **PASS** |

---

### 3.6. Tính năng Nâng cao — AI Recommender & UI/UX (`TS-06`, `TS-12`)

| Mã TC | Jira | Kịch bản | Tên ca kiểm thử | Điều kiện tiên quyết & Dữ liệu đầu vào | Các bước thực hiện | Kết quả mong đợi | Thực tế | Kết quả |
|---|---|---|---|---|---|---|---|---|
| **TC-33** | Nâng cao | TS-12 | Gợi ý truyện bằng AI (`POST /api/ai/recommend`) | Đang ở Trang chủ, DB có 8 truyện mẫu đã xuất bản | 1. Bấm nút pill **AI** trên Header hoặc Sidebar<br>2. Nhập sở thích *"truyện hành động chiến đấu kịch tính"* → bấm Gợi ý | Modal AI hiển thị lý do gợi ý tiếng Việt và danh sách truyện khớp từ kho đã xuất bản (có fallback nội bộ nếu mạng ngoài chậm); click vào mở đúng trang chi tiết | Đúng mong đợi | **PASS** |
| **TC-34** | `PTPMCN-26` | TS-06 | Trình đọc toàn màn hình & lật trang 3D (Đơn / Đôi) | Mở `/comic/:id/:chapId` trên Desktop | 1. Chuyển sang chế độ **Từng trang** → click nửa phải/trái để lật trang<br>2. Chuyển sang chế độ **Hai trang** → lật tiến/lùi | Trang hiển thị full-screen sắc nét, gáy sách cố định, chỉ 1 nửa trang lật mượt 3D không bị lộ mặt ngược hay viền đen | Đúng mong đợi | **PASS** |
| **TC-35** | Nâng cao | TS-12 | Chuyển đổi giao diện Light Mode / Dark Mode | Đang mở web (Trang chủ, Chi tiết, Đọc truyện, Cài đặt, Admin CMS) | 1. Bấm nút đổi theme Sáng/Tối trên Header<br>2. Điều hướng qua Trang chủ, Chi tiết, Đọc truyện, Modal AI và `/admin` | Toàn bộ màn hình chuyển đồng bộ sang Light Mode nền sáng chữ tối rõ nét, không vỡ màu hay chìm nút; lưu trạng thái qua `localStorage` | Đúng mong đợi | **PASS** |
| **TC-36** | Nâng cao | TS-12 | Hiệu ứng chuyển trang View Transitions theo hướng tab | Mở thanh điều hướng (Trang chủ, Thể loại, Xếp hạng, Theo dõi, Lịch sử) | 1. Bấm tab bên phải (vd: Trang chủ → Xếp hạng)<br>2. Bấm tab bên trái (vd: Xếp hạng → Trang chủ)<br>3. Bấm từ Trang chủ vào Chi tiết truyện | Chuyển tab sang phải trượt từ phải sang trái; chuyển tab sang trái trượt từ trái sang phải; ảnh bìa chuyển mượt không nháy viền đen | Đúng mong đợi | **PASS** |

---

## 4. BỘ KIỂM THỬ TỰ ĐỘNG (39 AUTOMATED TESTS) & ĐỘ PHỦ MÃ NGUỒN

### 4.1. Danh sách chi tiết 6 file kiểm thử (`backend/tests/`)

| STT | File kiểm thử | Loại kiểm thử | Số test | Danh sách các ca kiểm thử tự động | Trạng thái |
|---|---|---|---|---|---|
| 1 | `tests/test_auth_profile.py` | Unit + Integration | **7** | `test_ptpmcn_7_register_success_and_validation`, `test_ptpmcn_8_login_valid_and_invalid_credentials`, `test_ptpmcn_9_logout_revokes_token`, `test_ptpmcn_10_forgot_password_disabled_default`, `test_ptpmcn_11_view_profile_me_and_alias`, `test_ptpmcn_12_update_profile_validation_and_persistence`, `test_ptpmcn_13_change_password_and_relogin` | **7/7 PASS** |
| 2 | `tests/test_discovery_manga.py` | Unit + Integration | **6** | `test_catalog_lists_only_published_mangas_with_latest_chapter`, `test_manga_detail_and_sorted_chapter_list`, `test_chapter_reader_returns_ordered_pages`, `test_unpublished_chapter_excluded_from_reader`, `test_trending_tracks_unique_readers_by_period`, `test_ai_recommend_returns_matching_published_mangas` | **6/6 PASS** |
| 3 | `tests/test_library_interactions.py` | Unit + Integration | **4** | `test_ptpmcn_27_28_follow_unfollow_and_favorites_list`, `test_ptpmcn_29_reading_history_and_continue_reading`, `test_ptpmcn_30_comments_reply_edit_like_delete`, `test_ptpmcn_31_star_rating_bounds_and_average` | **4/4 PASS** |
| 4 | `tests/test_admin.py` | Unit + Security | **6** | `test_draft_publish_archive_restore`, `test_unpublished_chapter_is_hidden_and_audited`, `test_ordering_ownership_and_stale_edits`, `test_upload_validation_atomic_batch_and_local_content`, `test_staff_permissions_and_role_changes`, `test_moderation_keeps_replies_and_can_restore` | **6/6 PASS** |
| 5 | `tests/test_features.py` | Integration + Security | **15** | `test_auth`, `test_register_rejects_invalid_email`, `test_reset_mail_and_single_use`, `test_disabled_external_auth`, `test_oauth_state_and_single_use_ticket`, `test_oauth_does_not_link_existing_local_email`, `test_x_oauth_flow`, `test_follow_isolation`, `test_progress`, `test_comments_and_rating`, `test_trending_deduplication`, `test_notifications`, `test_settings`, `test_reader_zoom_limits`, `test_content_import_is_atomic_and_preserves_users` | **15/15 PASS** |
| 6 | `tests/test_e2e_automation.py` | **Automation E2E** | **1** | `test_full_end_to_end_platform_lifecycle` | **1/1 PASS** |
| | **TỔNG CỘNG** | | **39** | **Phủ toàn bộ 5 Epics + Bảo mật + AI** | **39/39 PASS** |

### 4.2. Kịch bản Automation E2E (`test_e2e_automation.py`)
1. **Admin CMS:** Đăng nhập Admin → tạo truyện nháp → tạo Chương 1 → upload ảnh trang truyện (nén WebP) → xuất bản chương & xuất bản truyện.
2. **Reader Auth:** Người dùng mới đăng ký → đăng nhập nhận JWT → cập nhật hồ sơ cá nhân.
3. **Discovery & Reader:** Gọi catalog tìm truyện vừa xuất bản → mở chi tiết truyện → mở trình đọc Chương 1 tải đúng thứ tự ảnh.
4. **Library & Interactions:** Bấm Theo dõi truyện → lưu tiến độ đọc tại trang 2 → đăng bình luận & đánh giá 5 sao → kiểm tra bảng xếp hạng Trending tăng lượt đọc.
5. **Moderation & Logout:** Admin kiểm duyệt ẩn bình luận vi phạm và kiểm tra Audit Log → Reader đăng xuất và xác minh JWT cũ bị từ chối (`401`).

### 4.3. Kết quả thực thi thực tế & Độ phủ mã nguồn (`pytest --cov=app`)

Lệnh thực thi:
```powershell
cd backend
.\venv\Scripts\python.exe -m pytest -v --cov=app --cov-report=term-missing
```

Kết quả đo trực tiếp: **39 passed in 36.75s — Tổng độ phủ mã nguồn: 85%** (`1253` câu lệnh, `183` chưa phủ):

| Module Backend | Số dòng lệnh (Stmts) | Chưa phủ (Miss) | Độ phủ (Cover) | Ghi chú |
|---|---:|---:|---:|---|
| `app/models.py` | 184 | 0 | **100%** | Phủ tuyệt đối toàn bộ ORM models |
| `app/catalog.py` | 18 | 0 | **100%** | Phủ tuyệt đối logic catalog xuất bản |
| `app/manga/routes.py` | 22 | 0 | **100%** | Phủ tuyệt đối API đọc & chi tiết truyện |
| `app/auth/routes.py` | 136 | 3 | **98%** | Phủ hầu hết nhánh xác thực & hồ sơ |
| `app/auth/oauth.py` | 88 | 3 | **97%** | Phủ PKCE, state, ticket dùng 1 lần |
| `app/features.py` | 199 | 5 | **97%** | Phủ Follow, Progress, Comments, Rating, Trending, Settings |
| `app/admin.py` | 246 | 18 | **93%** | Phủ toàn bộ CMS, RBAC, Upload WebP, Audit |
| `app/__init__.py` | 71 | 8 | **89%** | Application Factory & cấu hình |
| `app/ai_recommend.py` | 112 | 35 | **69%** | Phần chưa phủ là nhánh gọi HTTP mạng ngoài (đã test fallback nội bộ) |
| Các route legacy (`follow`, `history`, `profile`) | 162 | 111 | 23%–58% | Route tương thích cũ (luồng chính chạy qua `features.py` & `auth/routes.py`) |
| **TỔNG TOÀN HỆ THỐNG** | **1253** | **183** | **85%** | **Vượt chuẩn Exit Criteria (≥ 70%)** |

---

## 5. BÁO CÁO LỖI & THEO DÕI KHẮC PHỤC (DEFECT LOG — JIRA `PTPMCN`)

| Mã Bug | Jira | Mức độ | Mô tả lỗi | Nguyên nhân | Giải pháp khắc phục | Trạng thái & Retest |
|---|---|---|---|---|---|---|
| **BUG-01** | `PTPMCN-52` | Medium | Lỗi hiển thị danh sách thể loại & crash khi tìm nhanh chương chưa đặt tiêu đề (`title = null`) | Frontend gọi `.toLowerCase()` trực tiếp trên `chapter.title` có thể `null` | Chuẩn hóa fallback `(chapter.title \|\| '')` và xử lý định dạng mảng thể loại | **Done** — Retest PASS |
| **BUG-02** | `PTPMCN-53` | High | Cho phép lưu chuỗi `javascript:...` vào trường `avatar_url` khi cập nhật hồ sơ | Thiếu whitelist scheme URL (`http://`, `https://`, `/`) ở backend | Bổ sung hàm validate `avatar_url` tại `app/auth/routes.py`, trả `HTTP 400` nếu không hợp lệ | **Done** — Retest PASS (`TC-10`) |
| **BUG-03** | `PTPMCN-54` | Medium | Cho phép lưu số trang đọc (`page`) vượt quá tổng số trang thực tế của chương | API `PUT /api/library/progress` chưa đối chiếu với `len(chapter.images)` | Bổ sung kiểm tra biên `1 <= page <= total_pages`, trả `HTTP 400` khi vượt biên | **Done** — Retest PASS (`TC-26`) |
| **BUG-04** | `PTPMCN-55` | High | Kiểm soát phân quyền endpoint `/api/admin/users` cần chặt chẽ giữa `Editor` và `Admin` | Cần tách rõ quyền quản lý nội dung (`Editor`) và quyền quản lý tài khoản (`Admin`) | Áp dụng decorator kiểm tra `role == 'admin'` riêng cho `/api/admin/users`, trả `403` với `Editor`/`Reader` | **Done** — Retest PASS (`TC-31`) |
| **BUG-05** | `PTPMCN-56` | Medium | Response hồ sơ người dùng chưa trả về trường `created_at` và `bio` như wireframe mở rộng | CSDL Sprint 1 tập trung vào các trường cơ bản (`full_name`, `avatar_url`, `birthday`, `genre`) | Đưa vào backlog Sprint 2 để migrate thêm cột `bio` và serialize `created_at` | **In Progress** (Sprint 2 — không ảnh hưởng luồng chính) |

---

## 6. TỔNG HỢP KẾT QUẢ & KẾT LUẬN (TEST SUMMARY REPORT)

### 6.1. Bảng tổng hợp kết quả theo Epic

| Nhóm chức năng | Manual TC | Manual PASS | Automated Tests | Automated PASS | Tỷ lệ đạt |
|---|---:|---:|---:|---:|---:|
| **Epic 1:** Tài khoản & Xác thực | 11 | 11 | 14 *(7 + 7 từ `test_features`)* | 14 | **100%** |
| **Epic 2:** Khám phá, Tìm kiếm & Trending | 7 | 7 | 3 | 3 | **100%** |
| **Epic 3:** Chi tiết truyện & Trình đọc | 5 | 5 | 5 | 5 | **100%** |
| **Epic 4:** Thư viện cá nhân & Tương tác | 5 | 5 | 9 | 9 | **100%** |
| **Epic 5:** Quản trị hệ thống CMS | 4 | 4 | 6 | 6 | **100%** |
| **Nâng cao:** AI, Light/Dark, 3D, Transitions & E2E | 4 | 4 | 2 *(AI + E2E)* | 2 | **100%** |
| **TỔNG CỘNG** | **36** | **36** | **39** | **39** | **100%** |

### 6.2. Kết luận
- Hệ thống **DocTruyen (Raiku)** đã hoàn thành đầy đủ kiểm thử ở cả 4 cấp độ (**Unit Test, Integration/API Test, Automation E2E Test và Manual UI/UX Test**).
- Đạt **36/36 Manual Test Cases PASS (100%)**, **39/39 Automated Tests PASS (100%)**, độ phủ mã nguồn Backend đạt **85%**, và đã khắc phục **4/5 Bug** (100% Bug mức High đã đóng, chỉ còn 1 cải tiến nhỏ mức Medium `PTPMCN-56` chuyển sang Sprint 2).
- Sản phẩm đạt đầy đủ **Exit Criteria**, sẵn sàng cho buổi báo cáo giữa kỳ và demo trực tiếp.
