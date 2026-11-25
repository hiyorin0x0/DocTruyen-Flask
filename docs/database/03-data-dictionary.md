# Từ điển dữ liệu – ERD tổng thể và module tài khoản

**Phạm vi:** đối chiếu schema trong `backend/app/models.py`, `backend/app/catalog.py`, `backend/app/auth/routes.py`, `backend/app/auth/oauth.py` và `backend/app/admin.py` trên nhánh `main`.

Đây là tài liệu mô tả **schema đang tồn tại trong code**, không tự ý thêm bảng/cột chưa được triển khai.

## 1. Quy ước khóa và kiểu dữ liệu hiện tại

- Các bảng nghiệp vụ chính như `users`, `mangas`, `chapters`, `profiles` dùng ID chuỗi UUID 36 ký tự.
- Một số bảng phát sinh/sự kiện dùng khóa số tự tăng `INTEGER`.
- Các bảng liên kết nhiều-nhiều dùng khóa chính ghép (ví dụ `comment_likes`, `manga_ratings`, `notification_reads`, `oauth_identities`).
- Khóa ngoại dùng `db.ForeignKey(...)` trỏ đến khóa chính tương ứng.
- `email` của `users` là duy nhất; `media_assets.url` cũng duy nhất.
- Thời gian thường được khởi tạo bằng UTC. Các bảng lịch sử có cả thời điểm tạo và cập nhật.
- Tên bảng/cột đang được khai báo rõ trong `__tablename__`; cần tra đúng tên trong code, không suy ra tên bảng từ tên class.

## 2. Từ điển dữ liệu các bảng

| Bảng | Mục đích | Khóa chính | Khóa ngoại / ràng buộc đáng chú ý |
|---|---|---|---|
| `users` | Tài khoản đăng nhập | `id` UUID | `email` UNIQUE NOT NULL; lưu `password_hash`, không lưu mật khẩu thô |
| `profiles` | Hồ sơ mở rộng của người dùng | `id` | `id -> users.id`; 1–1 với User; `full_name`, `avatar_url`, `genre`, `birthday` |
| `staff_roles` | Quyền nhân sự/quản trị bổ sung | `user_id` | `user_id -> users.id`; role hiện được kiểm tra là reader/editor/admin ở nghiệp vụ |
| `revoked_tokens` | JWT đã bị thu hồi | `jti` | Không có FK user; lưu JWT ID để blocklist |
| `password_resets` | Token khôi phục mật khẩu | `digest` | `user_id -> users.id`; `expires_at`, `used` |
| `oauth_identities` | Tài khoản Google/X liên kết với User | `provider + subject` | `user_id -> users.id`; khóa chính ghép |
| `oauth_states` | State và PKCE verifier trong luồng OAuth | `digest` | Không có FK user; có `provider`, `verifier`, `expires_at` |
| `oauth_tickets` | Ticket ngắn hạn đổi sang JWT | `digest` | `user_id -> users.id`; có `expires_at` |
| `mangas` | Thông tin truyện | `id` UUID | Các trường `title`, `author`, `genres`, `status`, ảnh bìa |
| `chapters` | Chương thuộc truyện | `id` UUID | `manga_id -> mangas.id`; UNIQUE(`manga_id`, `chapter_number`) |
| `chapter_images` | Ảnh/trang của chương | `id` UUID | `chapter_id -> chapters.id`; lưu URL và số thứ tự trang |
| `manga_publication` | Trạng thái xuất bản/lưu trữ truyện | `manga_id` | `manga_id -> mangas.id`; `published`, `archived`, `version` |
| `chapter_publication` | Trạng thái xuất bản/lưu trữ chương | `chapter_id` | `chapter_id -> chapters.id`; `published`, `archived`, `version` |
| `follow` | Truyện người dùng theo dõi | `id` INTEGER | `user_id -> users.id`; UNIQUE(`manga_id`, `user_id`); `manga_id` không phải FK |
| `history_manga` | Lịch sử đọc theo truyện/nguồn | `id` INTEGER | `user_id -> users.id`; index(`manga_id`, `user_id`, `source_id`); manga_id không phải FK |
| `history_chapter` | Tiến độ đọc từng chương trong history | `id` INTEGER | `h_manga_id -> history_manga.id`; UNIQUE(`h_manga_id`, `ep_id`) |
| `reader_settings` | Cài đặt trình đọc theo user | `user_id` | `user_id -> users.id`; `value` kiểu JSON |
| `notification_reads` | Đánh dấu chương/thông báo đã đọc | `user_id + chapter_id` | Hai cột đều là FK; khóa chính ghép |
| `manga_comments` | Bình luận và trả lời bình luận | `id` UUID | `manga_id -> mangas.id`, `user_id -> users.id`, `parent_id -> manga_comments.id` |
| `comment_likes` | Người dùng thích bình luận | `comment_id + user_id` | Cả hai là FK; khóa chính ghép |
| `manga_ratings` | Điểm đánh giá của user cho truyện | `manga_id + user_id` | Cả hai là FK; `score` là INTEGER |
| `read_events` | Lượt đọc phục vụ thống kê/thịnh hành | `id` INTEGER | FK tới `mangas` và `chapters`; UNIQUE(`chapter_id`, `visitor`, `day`) |
| `comment_moderation` | Trạng thái ẩn/hiện bình luận | `comment_id` | `comment_id -> manga_comments.id`; `hidden` |
| `media_assets` | Ảnh được tải lên máy chủ | `id` UUID | `user_id -> users.id`; `url` UNIQUE |
| `admin_audit` | Nhật ký thao tác quản trị | `id` INTEGER | `user_id -> users.id`; lưu action và target_id |

## 3. Chi tiết module tài khoản – xác thực

### 3.1 Bảng `users`

| Cột | Kiểu | Bắt buộc / ràng buộc | Ý nghĩa |
|---|---|---|---|
| `id` | VARCHAR(36) | PK, UUID mặc định | Định danh tài khoản |
| `email` | VARCHAR(120) | NOT NULL, UNIQUE | Email dùng để đăng nhập |
| `password_hash` | VARCHAR(256) | NOT NULL | Hash mật khẩu do Werkzeug tạo |
| `created_at` | DATETIME(timezone=True) | Mặc định UTC | Thời điểm tạo tài khoản |

Mật khẩu được tạo bằng `generate_password_hash()` và xác minh bằng `check_password_hash()`. API đăng ký kiểm tra email và mật khẩu dài 8–128 ký tự. API không lưu trường xác nhận mật khẩu.

### 3.2 Bảng `profiles`

| Cột | Kiểu | Bắt buộc / ràng buộc | Ý nghĩa |
|---|---|---|---|
| `id` | VARCHAR(36) | PK, FK -> users.id | Dùng chung ID với User |
| `updated_at` | DATETIME(timezone=True) | Mặc định UTC, tự cập nhật | Thời điểm chỉnh hồ sơ |
| `full_name` | VARCHAR(100) | Nullable | Tên hiển thị |
| `avatar_url` | TEXT | Nullable | URL ảnh đại diện |
| `bio` | TEXT | Nullable, tối đa 500 ký tự (PLANNED) | Giới thiệu bản thân; sẽ thêm bằng migration ở bước triển khai tiếp theo |
| `genre` | BOOLEAN | Nullable | Trường boolean tên genre theo code hiện tại |
| `birthday` | DATE | Nullable | Ngày sinh |

Quan hệ User–Profile là 1–0..1. Một tài khoản có thể chưa có bản ghi Profile; khi đăng ký code hiện tạo Profile cùng User.

### 3.3 Bảng `staff_roles`

| Cột | Kiểu | Bắt buộc / ràng buộc | Ý nghĩa |
|---|---|---|---|
| `user_id` | VARCHAR(36) | PK, FK -> users.id | Tài khoản được cấp quyền |
| `role` | VARCHAR(20) | NOT NULL | Vai trò được cấp |

Không có bảng `roles` độc lập và cũng không có cột role trong `users`. Hàm `staff_role(user_id)` trả về `reader` nếu không có dòng trong `staff_roles`; khi có dòng, giá trị role được đọc từ bảng này. API quản trị chỉ chấp nhận `reader`, `editor`, `admin`; chọn `reader` thì xóa dòng override.

### 3.4 Bảng xác thực bổ trợ

| Bảng | Cột | Vai trò |
|---|---|---|
| `revoked_tokens` | `jti` PK | Lưu JWT ID đã logout; callback blocklist đọc bảng này |
| `password_resets` | `digest` PK, `user_id` FK, `expires_at`, `used` | Lưu hash token đặt lại mật khẩu, hết hạn 30 phút, chỉ dùng một lần |
| `oauth_identities` | `provider + subject` PK, `user_id` FK | Liên kết tài khoản nội bộ với định danh Google/X |
| `oauth_states` | `digest` PK, `provider`, `verifier`, `expires_at` | Lưu state/PKCE trong lúc bắt đầu và callback OAuth |
| `oauth_tickets` | `digest` PK, `user_id` FK, `expires_at` | Ticket ngắn hạn, exchange thành JWT |

## 4. Quan hệ dữ liệu cốt lõi

1. **User – Profile:** một User có tối đa một Profile; Profile dùng chính `users.id` làm PK/FK.
2. **User – StaffRole:** tối đa một bản ghi role override cho một User. Reader là mặc định khi không có bản ghi.
3. **Manga – Chapter – ChapterImage:** một truyện có nhiều chương; một chương có nhiều ảnh/trang.
4. **User – Follow / History:** một User có nhiều Follow và HistoryManga; mỗi HistoryManga có nhiều HistoryChapter.
5. **User – MangaComment – CommentLike:** User tạo bình luận; bình luận có thể có bình luận cha và bình luận trả lời; lượt thích là bảng liên kết User–Comment.
6. **User – MangaRating – Manga:** mỗi User tối đa một rating cho một Manga nhờ PK ghép `(manga_id, user_id)`.
7. **MangaPublication / ChapterPublication:** bảng trạng thái xuất bản dùng khóa chính cũng là khóa ngoại tới đối tượng nội dung tương ứng.
8. **User – AdminAudit / MediaAsset:** mọi bản ghi audit và media đều gắn với User thực hiện/tải lên.

## 5. Quyết định thiết kế đã chốt và các việc cần hoàn thiện

### Quy tắc định danh tài khoản

- **Không thêm cột `username`**. Theo code hiện tại, `users.email` là duy nhất và được dùng để đăng nhập.
- `profiles.full_name` là tên hiển thị. Giao diện đăng ký hiện cho phép bỏ trống tên hiển thị; khi cập nhật hồ sơ, giao diện yêu cầu tên hiển thị.
- Không tạo thêm bảng Role: `staff_roles` là bảng lưu quyền bổ sung; khi không có dòng tương ứng, tài khoản có role mặc định `reader`.

### Các mục sẽ bổ sung ở giai đoạn code tiếp theo

- **Bio:** thêm `profiles.bio TEXT`, tùy chọn, tối đa 500 ký tự; tạo migration, cập nhật GET/PUT profile, Angular DTO/form và kiểm thử.
- **Ngày tạo tài khoản:** giữ nguyên `users.created_at` đang có; bổ sung vào response `user_json()` và API hồ sơ để giao diện hiển thị. Không tạo cột mới.
- **Xác nhận mật khẩu:** chỉ kiểm tra tại Angular; không đưa vào database và không gửi lên API.

### Các quy ước dữ liệu liên module giữ nguyên theo code

- `follow.manga_id`, `history_manga.manga_id` và mã chương trong history là dữ liệu theo nguồn, dạng TEXT, không FK tới `mangas`/`chapters`. Các bảng này giữ `source_id` để phân biệt nguồn.
- `mangas.genres` là `VARCHAR(255)`; hiện chưa có bảng `genres`. Giữ nguyên trong ERD thay vì tự ý chuẩn hóa schema.
- `revoked_tokens` chỉ lưu `jti`; role mặc định `reader` không được lưu thành một dòng `staff_roles`.

