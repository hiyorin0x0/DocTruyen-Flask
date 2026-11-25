# HỒ SƠ DỰ ÁN PHẦN MỀM
## Đề tài: Hệ thống Website Đọc Truyện Tranh Trực Tuyến (**DocTruyen**)

- **Môn học:** Phát triển Phần mềm Chuyên nghiệp (PTPMCN)
- **Nhóm thực hiện:** Nhóm 5
- **Repository GitHub:** https://github.com/hiyorin0x0/DocTruyen-Flask
- **Quản lý dự án (Jira):** https://haidangphan052.atlassian.net/jira/software/projects/PTPMCN/summary
- **Bảng theo dõi tiến độ hàng tuần:** Google Sheets (Tuần 1 – Tuần 8)

---

## Danh sách thành viên Nhóm 5 & Phân công phụ trách

| STT | MSSV | Họ và tên | Vai trò | Module phụ trách chính (Jira Epic) |
|---|---|---|---|---|
| 1 | `4651050057` | **Phan Nguyễn Hải Đăng** | Trưởng nhóm / Scrum Master / Full-stack | `PTPMCN-1` Tài khoản & xác thực; Tổng hợp Product Backlog, UML tổng quan, ERD tổng thể, Jira, Git & CI/CD |
| 2 | `4651050139` | **Phạm Văn Lâm** | Developer / Tester | `PTPMCN-2` Khám phá, danh mục, tìm kiếm, lọc và sắp xếp truyện |
| 3 | `4651050099` | **Trần Lê Huy** | Developer / Tester | `PTPMCN-3` Xem chi tiết truyện, danh sách chương và giao diện đọc truyện |
| 4 | `4651050197` | **Lê Minh Phát** | Developer / Tester | `PTPMCN-4` Thư viện cá nhân, theo dõi, lịch sử đọc, bình luận & đánh giá |
| 5 | `4651050075` | **Đặng Thị Thu Hiền** | Developer / Tester | `PTPMCN-5` Quản trị hệ thống (CMS truyện, chương, thể loại, tài khoản, kiểm duyệt bình luận) |

---

## CHƯƠNG 1. QUY TRÌNH QUẢN LÝ DỰ ÁN (AGILE / SCRUM)

### 1.1. Quy trình làm việc (Workflow)
Nhóm áp dụng quy trình **Agile/Scrum** trên **Jira Software (Project `PTPMCN`)**:
1. **Product Backlog Refinement:** Toàn bộ yêu cầu được chia thành **5 Epics** (`PTPMCN-1` → `PTPMCN-5`) và **29 User Stories** (`PTPMCN-7` → `PTPMCN-36`), kèm các Task thiết kế Tuần 4–6 (`PTPMCN-37` → `PTPMCN-51`) và Bug tracking.
2. **Sprint Planning:** Chia thành các Sprint 2 tuần (`PTPMCN Sprint 1`, `PTPMCN Sprint 2`), mỗi thành viên nhận trực tiếp các Story/Task thuộc module mình phụ trách.
3. **Trạng thái công việc trên Jira Board:**
   `To Do` → `In Progress` → `Done` (chỉ chuyển `Done` khi đã có code/tài liệu trên Git và vượt qua kiểm thử).
4. **Theo dõi tiến độ hàng tuần:** Cập nhật % hoàn thành tại lớp và ở nhà vào Google Sheets báo cáo hàng tuần của lớp (Tuần 1 → Tuần 8) và đối chiếu trực tiếp trên Jira Board + GitHub commits.

### 1.2. Tổng hợp tiến độ theo kế hoạch môn học

| Giai đoạn | Nội dung thực hiện | Minh chứng |
|---|---|---|
| **Tuần 1–3** | Xây dựng Product Backlog (5 Epics, 29 User Stories), thiết kế Wireframe Figma, tạo dự án Jira & GitHub | Jira `PTPMCN-1..36`, Google Sheets Tuần 1–3, Figma |
| **Tuần 4** | Xây dựng sơ đồ UML (Use Case, Class, Sequence, Activity) cho cả 5 module | Thư mục `docs/uml/`, Jira `PTPMCN-37..41` |
| **Tuần 5** | Thiết kế CSDL (ERD tổng thể, ERD chi tiết, Data Dictionary, API Contract, Quyết định thiết kế), chốt Coding Conventions | Thư mục `docs/database/`, Jira `PTPMCN-42..46` |
| **Tuần 6–7 (Sprint 1)** | Triển khai chức năng cốt lõi (Angular + Flask + SQLite), viết Unit Test & Automation Test, sửa bug | Code `backend/` & `angular-frontend/`, `backend/tests/`, Jira `PTPMCN-47..51` |
| **Tuần 8–9 (Báo cáo giữa kỳ & Sprint 2)** | Hoàn thiện các tính năng tương tác, CMS kiểm duyệt, CI/CD GitHub Actions, bộ kiểm thử tổng hợp và Cuốn Hồ sơ dự án | `docs/report/`, `docs/testing/`, `.github/workflows/ci.yml`, Jira Sprint 2 |

---

## CHƯƠNG 2. ĐẶC TẢ YÊU CẦU (SRS) & TRUY VẾT MÃ CHỨC NĂNG JIRA

### 2.1. Bảng ma trận truy vết yêu cầu (Requirements Traceability Matrix)

Toàn bộ mã chức năng trong bản đặc tả khớp 1-1 với mã Issue trên Jira `PTPMCN`:

#### Epic `PTPMCN-1`: Tài khoản & Xác thực (Phụ trách: Phan Nguyễn Hải Đăng)
| Mã Jira | Tên chức năng (User Story) | API / Thành phần mã nguồn | Trạng thái | Kiểm thử tự động |
|---|---|---|---|---|
| `PTPMCN-7` | Đăng ký tài khoản | `POST /api/auth/register`, `AuthComponent` | Done | `test_ptpmcn_7_register_success_and_validation` |
| `PTPMCN-8` | Đăng nhập | `POST /api/auth/login`, `AuthService` (JWT) | Done | `test_ptpmcn_8_login_valid_and_invalid_credentials` |
| `PTPMCN-9` | Đăng xuất | `POST /api/auth/logout`, `RevokedToken` | Done | `test_ptpmcn_9_logout_revokes_token` |
| `PTPMCN-10` | Quên mật khẩu | `POST /api/auth/forgot-password`, `/reset-password` | In Progress (đã có route/token, tắt SMTP mặc định local) | `test_ptpmcn_10_forgot_password_disabled_default`, `test_reset_mail_and_single_use` |
| `PTPMCN-11` | Xem hồ sơ cá nhân | `GET /api/auth/me`, `GET /api/profile` | Done | `test_ptpmcn_11_view_profile_me_and_alias` |
| `PTPMCN-12` | Cập nhật hồ sơ cá nhân | `PUT /api/auth/profile` (`full_name`, `avatar_url`, `genre`, `birthday`; đang mở rộng `bio`) | In Progress | `test_ptpmcn_12_update_profile_validation_and_persistence` |
| `PTPMCN-13` | Đổi mật khẩu | `PUT /api/auth/password` | Done | `test_ptpmcn_13_change_password_and_relogin` |

#### Epic `PTPMCN-2`: Khám phá & Tìm kiếm truyện (Phụ trách: Phạm Văn Lâm)
| Mã Jira | Tên chức năng (User Story) | API / Thành phần mã nguồn | Trạng thái | Kiểm thử tự động |
|---|---|---|---|---|
| `PTPMCN-14` | Xem danh sách truyện theo thể loại | `GET /api/manga/`, `GenreComponent` | Done | `test_catalog_lists_only_published_mangas_with_latest_chapter` |
| `PTPMCN-15` | Tìm kiếm truyện theo từ khóa | `SearchComponent`, `MangaService` | Done | `test_catalog_lists_only_published_mangas_with_latest_chapter` |
| `PTPMCN-32` | Xem danh sách truyện mới, hot, hoàn thành | `GET /api/manga/`, `GET /api/trending?period=day\|week\|month` | Done | `test_trending_tracks_unique_readers_by_period` |
| `PTPMCN-33` | Gợi ý tìm kiếm tự động (autocomplete) | `HeaderComponent` / `SearchComponent` | Done | Manual + UI verification |
| `PTPMCN-34` | Lọc truyện theo thể loại, trạng thái, số chương | `GenreComponent` / `SearchComponent` | Done | Manual + Catalog API tests |
| `PTPMCN-35` | Sắp xếp kết quả danh sách truyện | `GenreComponent` / `HomeComponent` | Done | Manual + Catalog API tests |
| `PTPMCN-36` | Lưu lịch sử tìm kiếm gần đây | `SearchComponent` (`localStorage`) | Done | Manual verification |

#### Epic `PTPMCN-3`: Xem truyện & Đọc chương (Phụ trách: Trần Lê Huy)
| Mã Jira | Tên chức năng (User Story) | API / Thành phần mã nguồn | Trạng thái | Kiểm thử tự động |
|---|---|---|---|---|
| `PTPMCN-22` | Xem chi tiết truyện | `GET /api/manga/<id>`, `MangaDetailComponent` | Done | `test_manga_detail_and_sorted_chapter_list` |
| `PTPMCN-23` | Xem danh sách chương | `GET /api/manga/<id>` (sắp xếp theo `chapter_number`) | Done | `test_manga_detail_and_sorted_chapter_list` |
| `PTPMCN-24` | Tìm nhanh và nhảy tới chương | `MangaDetailComponent` / `ReaderComponent` | Done | Manual + UI verification |
| `PTPMCN-25` | Đọc nội dung chương | `GET /api/manga/<id>/chapters/<cid>`, `ReaderComponent` | Done | `test_chapter_reader_returns_ordered_pages` |
| `PTPMCN-26` | Chuyển chương trước/sau & chế độ đọc | `ReaderComponent`, `PUT /api/settings` | Done | `test_settings`, `test_reader_zoom_limits` |

#### Epic `PTPMCN-4`: Thư viện cá nhân & Tương tác (Phụ trách: Lê Minh Phát)
| Mã Jira | Tên chức năng (User Story) | API / Thành phần mã nguồn | Trạng thái | Kiểm thử tự động |
|---|---|---|---|---|
| `PTPMCN-27` | Theo dõi và bỏ theo dõi truyện | `PUT /api/library/follow/<manga_id>` | Done | `test_ptpmcn_27_28_follow_unfollow_and_favorites_list` |
| `PTPMCN-28` | Xem danh sách truyện yêu thích (Theo dõi) | `GET /api/library`, `FollowComponent` | Done | `test_follow_isolation`, `test_ptpmcn_27_28_follow_unfollow_and_favorites_list` |
| `PTPMCN-29` | Lưu lịch sử đọc và tiếp tục đọc truyện | `PUT/DELETE /api/library/history/<manga_id>`, `HistoryComponent` | Done | `test_ptpmcn_29_reading_history_and_continue_reading` |
| `PTPMCN-30` | Bình luận và tương tác với bình luận truyện | `GET/POST /api/manga/<id>/comments`, `PUT/DELETE /api/comments/<cid>`, `PUT /api/comments/<cid>/like` | Done | `test_ptpmcn_30_comments_reply_edit_like_delete` |
| `PTPMCN-31` | Đánh giá truyện từ 1 đến 5 sao | `GET/PUT /api/manga/<id>/rating` | Done | `test_ptpmcn_31_star_rating_bounds_and_average` |

#### Epic `PTPMCN-5`: Quản trị hệ thống (Phụ trách: Đặng Thị Thu Hiền)
| Mã Jira | Tên chức năng (User Story) | API / Thành phần mã nguồn | Trạng thái | Kiểm thử tự động |
|---|---|---|---|---|
| `PTPMCN-16` | Quản lý truyện (tạo, sửa, xuất bản, lưu trữ, khôi phục) | `GET/POST /api/admin/mangas`, `PUT /api/admin/mangas/<id>` | Done | `test_draft_publish_archive_restore` |
| `PTPMCN-17` | Quản lý chương & upload ảnh WebP | `POST /api/admin/media`, `/api/admin/mangas/<id>/chapters`, `PUT /api/admin/chapters/<cid>` | Done | `test_ordering_ownership_and_stale_edits`, `test_upload_validation_atomic_batch_and_local_content` |
| `PTPMCN-18` | Quản lý thể loại | Chuẩn hóa trường `genres` trên CMS & API | In Progress | `test_draft_publish_archive_restore` |
| `PTPMCN-19` | Quản lý tài khoản & phân quyền (Admin/Editor/Reader) | `GET /api/admin/users`, `PUT /api/admin/users/<id>/role` | Done | `test_staff_permissions_and_role_changes` |
| `PTPMCN-20` | Quản lý & kiểm duyệt bình luận + Nhật ký kiểm toán | `GET /api/admin/comments`, `PUT /api/admin/comments/<id>`, `GET /api/admin/audit` | Done | `test_moderation_keeps_replies_and_can_restore`, `test_unpublished_chapter_is_hidden_and_audited` |

### 2.2. Quy trình quản lý Bugs trên Jira
Mọi lỗi phát hiện trong quá trình code hoặc kiểm thử đều được tạo Issue loại **Bug** trên Jira `PTPMCN`, gắn vào Epic/Sprint tương ứng và đi qua vòng đời:
`Reported (To Do)` → `Fixing (In Progress)` → `Retested & Verified (Done)`.

Các Bug tiêu biểu đã được ghi nhận và xử lý trên hệ thống Jira:
1. Lỗi hiển thị danh sách thể loại và tìm kiếm chương chưa có tên ở trang đọc (Huy Le — **Done**).
2. Chặn URL ảnh đại diện dạng `javascript:` để ngăn XSS trong `PUT /api/auth/profile` (Hải Đăng — **Done**).
3. Kiểm tra biên `page` khi lưu lịch sử đọc `PUT /api/library/history/<manga_id>` (Minh Phát — **Done**).
4. Kiểm soát phân quyền chặt chẽ cho `/api/admin/users` — chặn Reader và Editor (Thu Hiền — **Done**).
5. Bổ sung trường `created_at` và `bio` vào hồ sơ người dùng theo quyết định thiết kế (Hải Đăng — **In Progress**, Sprint 2).

---

## CHƯƠNG 3. QUY TRÌNH QUẢN LÝ MÃ NGUỒN (GIT WORKFLOW), CODING CONVENTIONS & CI/CD

### 3.1. Mô hình phân nhánh (Git Workflow)
- `main`: Nhánh ổn định nhất, dùng để chạy bản demo và nộp bài. Không commit trực tiếp; chỉ nhận merge từ `develop`.
- `develop`: Nhánh tích hợp chung của toàn bộ Dev trong nhóm.
- `test`: Nhánh chuyên biệt dành cho Tester viết, bổ sung và chạy kiểm thử tự động (`backend/tests/`) trước khi merge về `develop`.
- `feature/*` và `docs/*`: Các nhánh chức năng và tài liệu riêng của từng thành viên, gắn kèm mã Jira (ví dụ: `docs/week-4-uml`, `docs/week-5-database`, `docs/PTPMCN-39-uml-chi-tiet-truyen-doc-chuong`, `tuan-4/ptpmcn-40-uml`).

### 3.2. Quy ước Commit Message (Conventional Commits)
Cấu trúc: `<type>(<scope>): <mô tả ngắn gọn> [PTPMCN-XX]`
- `feat`: Thêm chức năng mới
- `fix`: Sửa lỗi (bugfix)
- `test`: Thêm hoặc cập nhật Unit Test / E2E Test
- `docs`: Cập nhật tài liệu, UML, ERD, báo cáo
- `ci`: Cấu hình CI/CD
- `refactor`: Tái cấu trúc mã nguồn không đổi hành vi

### 3.3. Coding Conventions của nhóm
- **Backend (Python / Flask):** Tuân thủ PEP 8, đặt tên hàm/biến dạng `snake_case`, tên class `PascalCase`, tách module theo Flask Blueprint (`auth`, `manga`, `profile`, `follow`, `history`, `features`, `admin`), luôn dùng ORM SQLAlchemy tham số hóa để tránh SQL Injection, mật khẩu hash bằng `werkzeug.security`.
- **Frontend (Angular / TypeScript / TailwindCSS):** Cấu hình định dạng tự động với `.prettierrc` và `.editorconfig`, đặt tên component/service theo chuẩn Angular (`*.component.ts`, `*.service.ts`), quản lý đa ngôn ngữ qua `public/i18n/`.

### 3.4. Tích hợp liên tục (CI/CD — GitHub Actions)
File cấu hình: `.github/workflows/ci.yml`
- Tự động kích hoạt mỗi khi có `push` hoặc `pull_request` vào `main`, `develop`, `test`, `feature/*`, `bugfix/*`, `test/*`.
- **Job 1 (`backend-tests`):** Cài Python 3.11 + `requirements.lock.txt`, chạy toàn bộ bộ kiểm thử `pytest -v --cov=app --cov-report=term-missing`.
- **Job 2 (`frontend-build`):** Cài Node.js 24 + `pnpm 12.8.1`, cài dependencies với `--frozen-lockfile` và kiểm tra build production `pnpm run build`.

---

## CHƯƠNG 4. KIẾN TRÚC HỆ THỐNG, UML, CƠ SỞ DỮ LIỆU & WIREFRAME

### 4.1. Kiến trúc hệ thống (3-Tier Architecture)
```
[Trình duyệt Người dùng (Desktop / Mobile)]
        │  HTTP / HTTPS (REST JSON + JWT Bearer Token)
        ▼
[Presentation Layer — Angular 19 SPA + TailwindCSS]
   ├── Pages: Home, Genre, Search, Manga Detail, Reader, Follow, History, Auth, Profile, Admin CMS
   └── Services: AuthService, MangaService, LibraryService, AdminService, SettingsService
        │  REST API (/api/*)
        ▼
[Application Layer — Flask Blueprints + Flask-JWT-Extended + Pillow (WebP)]
   ├── auth_bp (/api/auth/*)         ├── manga_bp (/api/manga/*)
   ├── features (/api/library/*, /comments, /rating, /trending, /notifications, /settings)
   └── admin_bp (/api/admin/* — RBAC Admin/Editor + Audit Log + Media Upload)
        │  SQLAlchemy ORM + Alembic Migrations
        ▼
[Data Layer — SQLite (backend/instance/app.db) + Local Media Storage (WebP)]
```

### 4.2. Cấu trúc thư mục dự án
```text
DocTruyen-Flask/
├── .github/workflows/ci.yml        # GitHub Actions CI/CD
├── angular-frontend/               # Ứng dụng Frontend Angular + TailwindCSS
│   ├── public/                     # Assets tĩnh, icon, i18n, demo-pages
│   └── src/app/                    # Layout, Pages, Services, Shared components
├── backend/                        # Ứng dụng Backend Flask REST API
│   ├── app/                        # Blueprints: auth, manga, follow, history, profile, features, admin, models
│   ├── migrations/                 # Alembic database migrations
│   └── tests/                      # 6 bộ Unit Test, Integration Test & E2E Automation Test
└── docs/
    ├── uml/                        # Toàn bộ sơ đồ UML của 5 thành viên (Use Case, Class, Sequence, Activity)
    ├── database/                   # ERD tổng thể, ERD tài khoản, Data Dictionary, API Contract, Design Decisions
    ├── testing/                    # Test Plan, Manual Test Cases, Test Report
    └── report/                     # Hồ sơ dự án tổng hợp & Báo cáo tiến độ
```

### 4.3. Tổng hợp tài liệu UML & CSDL trong Repository
- **UML (`docs/uml/`):**
  - Tổng quan hệ thống & Tài khoản: `01-use-case-tong-quan.puml`, `02-class-diagram-tai-khoan-xac-thuc.puml`
  - Khám phá & Tìm kiếm (`docs/uml/kham-pha-tim-kiem/`): 1 Use Case + 5 Sequence Diagrams (`.puml` + `.svg`)
  - Chi tiết truyện & Đọc chương (`docs/uml/1-usecase.*` → `6-activity-chuyen-chuong.*`): Use Case, Class Domain, Class Frontend, 2 Sequence Diagrams, Activity Diagram (`.mmd` + `.png`)
  - Thư viện cá nhân (`docs/uml/thu-vien-ca-nhan/`): 1 Use Case + 4 Sequence Diagrams (`.puml` + `.svg`)
  - Quản trị hệ thống (`docs/uml/quan - tri - he - thong/`): 1 Use Case + 5 Sequence Diagrams (`.puml` + `.png`)
- **Cơ sở dữ liệu (`docs/database/`):**
  - `01-erd-tong-the.puml` & `02-erd-tai-khoan-xac-thuc.puml`
  - `03-data-dictionary.md`, `04-api-tai-khoan-xac-thuc.md`, `05-quyet-dinh-thiet-ke.md`
  - `thu-vien-ca-nhan/README.md` & `thu-vien-ca-nhan/api.md`

---

## CHƯƠNG 5. TỔNG KẾT CHỨC NĂNG & KỊCH BẢN DEMO

- **Tổng số chức năng theo Product Backlog:** 29 User Stories thuộc 5 Epics.
- **Đã hoàn thành & kiểm thử Pass:** 26/29 Stories (89.7%) đạt trạng thái `Done`; 3/29 Stories còn lại (`PTPMCN-10`, `PTPMCN-12`, `PTPMCN-18`) đã có mã nguồn nền tảng và đang hoàn thiện các yêu cầu mở rộng trong Sprint 2.
- **Kịch bản Demo sản phẩm (5–7 phút):**
  1. **Mở Jira & GitHub:** Trình bày Sprint 1 (Done), Sprint 2 (Active), ma trận Story khớp đặc tả, 5 Bug đã quản lý, mô hình nhánh `main`/`develop`/`test` và GitHub Actions CI.
  2. **Demo phía Người đọc:** Đăng ký tài khoản mới → Đăng nhập → Xem trang chủ & Bảng xếp hạng → Tìm kiếm & lọc theo thể loại → Xem chi tiết truyện → Đọc chương (đổi chế độ đọc dọc/trang đơn/zoom) → Theo dõi truyện, kiểm tra Lịch sử đọc tiếp → Bình luận, thích bình luận & đánh giá 5 sao.
  3. **Demo phía Quản trị (`/admin`):** Đăng nhập tài khoản Admin → Upload ảnh chương (tự động nén WebP) → Tạo truyện & xuất bản chương mới → Ẩn/hiện bình luận kiểm duyệt → Xem nhật ký Audit Log và phân quyền Editor/Reader.
  4. **Chạy trực tiếp bộ Test:** Chạy `pytest -v --cov=app` ngay tại buổi báo cáo để chứng minh 38/38 test case Pass.
