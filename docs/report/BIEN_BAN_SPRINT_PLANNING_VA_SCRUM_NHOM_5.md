# KẾ HOẠCH & BIÊN BẢN SPRINT PLANNING — NHÓM 5
## Dự án: Website đọc truyện tranh trực tuyến DocTruyen (Raiku)
- **Môn học:** Phát triển Phần mềm Chuyên nghiệp (PTPMCN)
- **Công cụ quản lý:** Jira Scrum Board (`PTPMCN`) · GitHub (`hiyorin0x0/DocTruyen-Flask`) · Figma
- **Scrum Master:** Phan Nguyễn Hải Đăng (`4651050057`)
- **Đội phát triển (5 thành viên):** Phan Nguyễn Hải Đăng, Phạm Văn Lâm, Trần Lê Huy, Lê Minh Phát, Đặng Thị Thu Hiền

---

## 1. QUY ƯỚC SCRUM & TIÊU CHÍ CHẤT LƯỢNG (WORKFLOW, DoR & DoD)

### 1.1. Luồng trạng thái công việc (Jira Workflow)
```mermaid
flowchart LR
    A["Backlog / To Do"] --> B["In Progress"]
    B --> C["In Review / Testing"]
    C --> D["Done"]
    C -. "Phát hiện Bug" .-> B
```
- **To Do:** User Story/Task đã được chốt trong Sprint Planning, có đủ Acceptance Criteria và Story Point.
- **In Progress:** Thành viên nhận việc, tạo nhánh `feature/*`, `docs/*` hoặc `bugfix/*` gắn mã Jira.
- **In Review / Testing:** Mở Pull Request vào `develop`, chạy GitHub Actions CI (`pytest` + `pnpm run build`), kiểm thử Manual/Unit/Automation.
- **Done:** Đạt đủ tiêu chí **DoD** bên dưới và đã merge ổn định vào `develop` / `main`.

### 1.2. Definition of Ready (DoR — Tiêu chí sẵn sàng đưa vào Sprint)
1. Có đầy đủ mô tả theo mẫu *As a [role], I want [goal], so that [benefit]* và **Acceptance Criteria** rõ ràng trên Jira.
2. Đã gắn thuộc 1 trong 5 **Epics** (`PTPMCN-1` → `PTPMCN-5`), có độ ưu tiên và ước lượng **Story Points** (thang Fibonacci: `1, 2, 3, 5, 8`).
3. Đã có Wireframe Figma và/hoặc sơ đồ UML, thiết kế CSDL tương ứng.

### 1.3. Definition of Done (DoD — Tiêu chí hoàn thành)
1. Mã nguồn tuân thủ Coding Conventions (PEP 8 cho Flask/Python, Prettier/EditorConfig cho Angular/TypeScript).
2. Code đã được push lên GitHub theo Conventional Commits (`<type>(<scope>): <mô tả> [PTPMCN-XX]`).
3. Pass **100% Unit Test & API Automation Test** liên quan, CI GitHub Actions xanh.
4. Pass kiểm thử thủ công (Manual Test Case) trên Desktop & Mobile, không còn Bug mức độ Critical/High.
5. Trạng thái Jira được chuyển sang **Done** và ghi nhận trong báo cáo tuần.

---

## 2. BIÊN BẢN SPRINT PLANNING — SPRINT 1

### 2.1. Thông tin cuộc họp
- **Tên Sprint:** `PTPMCN Sprint 1` (Tuần 6 – Tuần 7)
- **Thời gian Sprint:** `26/10/2026 – 09/11/2026` (2 tuần)
- **Thời gian họp Sprint Planning:** 19:30 – 21:00, ngày 25/10/2026 (Họp trực tuyến qua Google Meet + trực tiếp trên bảng Jira `PTPMCN`)
- **Thành phần tham dự:** 5/5 thành viên (có mặt đầy đủ)
- **Chủ trì:** Phan Nguyễn Hải Đăng (Scrum Master)

### 2.2. Mục tiêu Sprint 1 (Sprint Goal)
> *"Xây dựng hoàn chỉnh phiên bản sản phẩm cốt lõi (MVP) của hệ thống DocTruyen phủ đủ cả 5 Epics (Tài khoản, Khám phá & Tìm kiếm, Chi tiết & Đọc chương, Thư viện cá nhân & Tương tác, Quản trị CMS), kèm bộ Unit Test, API Automation Test, Selenium Chrome Test và Manual Test Cases đạt độ phủ mã nguồn Backend ≥ 70% để sẵn sàng báo cáo giữa kỳ."*

### 2.3. Ước lượng năng lực nhóm (Team Capacity — Sprint 1)
| MSSV | Thành viên | Vai trò chính | Quỹ giờ / 2 tuần | Điểm Code (E) | Điểm Test (G) | Trọng tâm Sprint 1 |
|---|---|---|---:|---:|---:|---|
| `4651050057` | Phan Nguyễn Hải Đăng | Scrum Master / Fullstack | 28 giờ | 20 | 5 | Kiến trúc Flask/Angular, Epic 1 Auth/Profile, CI/CD, E2E |
| `4651050139` | Phạm Văn Lâm | Dev / Tester | 24 giờ | 10 | 13 | Epic 2 Trang chủ, Tìm kiếm, Lọc, Trending, AI Recommender |
| `4651050099` | Trần Lê Huy | Dev / Tester | 24 giờ | 15 | 7 | Epic 3 Chi tiết truyện, Danh sách chương, Trình đọc 3D |
| `4651050197` | Lê Minh Phát | Dev / Tester | 24 giờ | 12 | 9 | Epic 4 Theo dõi, Lịch sử đọc, Bình luận, Đánh giá sao |
| `4651050075` | Đặng Thị Thu Hiền | Dev / QA Lead | 24 giờ | 5 | 22 | Epic 5 Admin CMS, RBAC, Upload WebP, Kiểm duyệt & Audit |
| **Tổng** | **5 thành viên** | | **124 giờ** | **62** | **56** | **Toàn bộ 5 Epics cốt lõi** |

### 2.4. Sprint 1 Backlog chi tiết (Cam kết đầu Sprint & Kết quả cuối Sprint)

| Mã Jira | Epic | Hạng mục công việc (User Story / Task) | Người phụ trách | Ưu tiên | Kết quả cuối Sprint 1 |
|---|---|---|---|---|---|
| `PTPMCN-7` → `9` | Epic 1 | Đăng ký, Đăng nhập (JWT), Đăng xuất thu hồi token (`RevokedToken`) | Hải Đăng | High | **Done** |
| `PTPMCN-11` → `13` | Epic 1 | Xem hồ sơ, Cập nhật hồ sơ (chặn XSS), Đổi mật khẩu | Hải Đăng | High | **Done** |
| `PTPMCN-47` | Epic 1 | Khởi tạo Flask/Angular, CI/CD GitHub Actions, 100 Unit + 26 Auto/Selenium | Hải Đăng | High | **Done** |
| `PTPMCN-14`, `15`, `32` | Epic 2 | Trang chủ, Duyệt thể loại, Tìm kiếm từ khóa, Bảng xếp hạng Trending | Văn Lâm | High | **Done** |
| `PTPMCN-33` → `36` | Epic 2 | Autocomplete, Lọc đa điều kiện, Sắp xếp kết quả, Lịch sử tìm kiếm | Văn Lâm | Medium | **Done** |
| `PTPMCN-48` | Epic 2 | Kiểm thử Epic 2 (50 Unit + 36 Auto/Selenium + 20 Manual) + AI Recommender | Văn Lâm | High | **Done** |
| `PTPMCN-22` → `24` | Epic 3 | Trang chi tiết truyện, Danh sách chương sắp xếp chuẩn, Tìm nhanh chương | Lê Huy | High | **Done** |
| `PTPMCN-25`, `26` | Epic 3 | Trình đọc chương (Dọc / Đơn / Đôi 3D), LTR/RTL, Zoom, Độ sáng | Lê Huy | High | **Done** |
| `PTPMCN-49` | Epic 3 | Kiểm thử Epic 3 (55 Unit + 26 Auto/Selenium + 20 Manual) | Lê Huy | High | **Done** |
| `PTPMCN-27` → `29` | Epic 4 | Theo dõi/bỏ theo dõi, Danh sách yêu thích cô lập, Lịch sử đọc tiếp | Minh Phát | High | **Done** |
| `PTPMCN-30`, `31` | Epic 4 | Bình luận (trả lời, sửa, xóa, thích), Đánh giá 1–5 sao, Thông báo | Minh Phát | High | **Done** |
| `PTPMCN-50` | Epic 4 | Kiểm thử Epic 4 (55 Unit + 31 Auto/Selenium + 20 Manual) | Minh Phát | High | **Done** |
| `PTPMCN-16`, `17` | Epic 5 | CMS Quản lý truyện (Draft/Publish/Archive), Quản lý chương & Upload WebP | Thu Hiền | High | **Done** |
| `PTPMCN-19`, `20` | Epic 5 | Phân quyền RBAC (Admin/Editor/Reader), Kiểm duyệt bình luận & Audit Log | Thu Hiền | High | **Done** |
| `PTPMCN-51` | Epic 5 | Kiểm thử Epic 5 (45 Unit + 36 Auto/Selenium + 25 Manual) | Thu Hiền | High | **Done** |

### 2.5. Quản lý rủi ro & phụ thuộc đã thống nhất trong Sprint Planning 1
1. **Phụ thuộc CSDL & API Contract:** Thống nhất dùng chung schema đã chốt ở Tuần 5 (`docs/database/`) để Frontend và Backend ghép nối không lệch trường JSON.
2. **Rủi ro tính năng phụ thuộc hạ tầng ngoài (SMTP Email):** Tách `PTPMCN-10` (Quên mật khẩu qua SMTP thật) sang cấu hình tắt mặc định ở local và lên kế hoạch hoàn thiện ở Sprint 2.
3. **Rủi ro xung đột Git:** Bắt buộc làm việc trên nhánh riêng (`feature/*`, `test`), chỉ merge về `develop` sau khi CI xanh.

---

## 3. MINH CHỨNG DAILY SCRUM & SPRINT 1 REVIEW / RETROSPECTIVE

### 3.1. Nhật ký Daily Scrum tiêu biểu (Họp ngắn 15 phút — 3 câu hỏi Scrum)
| Ngày | Thành viên | Hôm qua đã làm gì? | Hôm nay sẽ làm gì? | Vướng mắc (Impediments) |
|---|---|---|---|---|
| **29/10** | Hải Đăng | Xong Auth JWT + `RevokedToken` + CI/CD | Hoàn thiện API Profile & chặn XSS `avatar_url` | Không |
| **29/10** | Văn Lâm | Xong giao diện Trang chủ & `/genre` | Ghép API Trending ngày/tuần/tháng chống trùng view | Cần seed thêm ảnh bìa truyện thật |
| **02/11** | Lê Huy | Xong trình đọc Cuộn dọc & Từng trang | Fix lỗi tìm chương khi `title=null` (`PTPMCN-52`) & nâng cấp lật trang 3D | Lỗi backface 3D do `drop-shadow` (đã xử lý cùng Đăng) |
| **05/11** | Minh Phát | Xong Follow, History, Comment & Rating | Viết Unit Test kiểm tra biên số trang (`PTPMCN-54`) | Không |
| **07/11** | Thu Hiền | Xong CMS Upload WebP atomic & Audit Log | Siết phân quyền `/api/admin/users` (`PTPMCN-55`) & chạy test RBAC | Cần đồng bộ Light Mode cho trang `/admin` |

### 3.2. Sprint 1 Review & Retrospective (Ngày 09/11/2026)
- **Kết quả đạt được (Sprint Review):**
  - Hoàn thành **27/29 User Stories (`Done`)**, **4/5 Bug đã sửa & retest PASS** (`PTPMCN-52` → `PTPMCN-55`).
  - Hệ thống kiểm thử đạt **499/499 tests PASS** (305 Unit + 125 API Automation + 30 Selenium Chrome + 39 Integration/E2E cũ), độ phủ mã nguồn Backend đạt **94%** (vượt xa mục tiêu 70%).
  - Hoàn thiện thêm các tính năng nâng cao: **AI Gợi ý truyện**, **Light/Dark Mode**, **Lật trang 3D** và **View Transitions** mượt.
- **Bài học rút kinh nghiệm (Sprint Retrospective):**
  - **Điểm làm tốt:** Chia rõ 5 Epic độc lập theo 5 thành viên giúp giảm tối đa xung đột code; áp dụng CI/CD sớm giúp phát hiện lỗi ngay khi push.
  - **Cần cải thiện ở Sprint 2:** Mở Pull Request sớm hơn ngay khi hoàn thành từng Story thay vì dồn cuối tuần; bổ sung migration cho trường `bio`/`created_at` (`PTPMCN-56`).

---

## 4. BIÊN BẢN SPRINT PLANNING — SPRINT 2

### 4.1. Thông tin cuộc họp
- **Tên Sprint:** `PTPMCN Sprint 2` (Tuần 10 – Tuần 11)
- **Thời gian Sprint:** `16/11/2026 – 30/11/2026` (2 tuần)
- **Thời gian họp Sprint Planning:** 20:00 – 21:00, ngày 15/11/2026 (5/5 thành viên tham dự)

### 4.2. Mục tiêu Sprint 2 (Sprint Goal)
> *"Hoàn thiện 2 User Story còn lại (`PTPMCN-10`, `PTPMCN-18`), đóng Bug cuối cùng (`PTPMCN-56`), tối ưu trải nghiệm đọc Offline/PWA, bổ sung triển khai thử nghiệm và chuẩn bị tài liệu báo cáo cuối kỳ."*

### 4.3. Sprint 2 Backlog cam kết
| Mã Jira | Loại | Hạng mục công việc | Người phụ trách | Ưu tiên | Trạng thái |
|---|---|---|---|---|---|
| `PTPMCN-10` | Story | Cấu hình SMTP thật (Gmail App Password / Mailtrap) cho luồng Quên mật khẩu & Reset Password | Hải Đăng | High | In Progress |
| `PTPMCN-56` | Bug | Migration bổ sung cột `bio` & trả thêm `created_at` trong API Hồ sơ người dùng | Hải Đăng | Medium | In Progress |
| `PTPMCN-18` | Story | Hoàn thiện trang CRUD Quản lý Thể loại chuyên biệt trong Admin CMS (`/admin/genres`) | Thu Hiền | High | In Progress |
| `PTPMCN-S2-01` | Task | Tối ưu bộ lọc nâng cao theo khoảng số chương & tìm kiếm tiếng Việt không dấu | Văn Lâm | Medium | To Do |
| `PTPMCN-S2-02` | Task | Tối ưu preload ảnh chương kế tiếp & chế độ đọc Offline trên Mobile | Lê Huy | Medium | To Do |
| `PTPMCN-S2-03` | Task | Mở rộng kiểm thử Selenium cho luồng bình luận/đánh giá & thông báo realtime | Minh Phát | Medium | To Do |
