# Quyết định thiết kế – Đồng bộ Jira với code

Phạm vi: module Tài khoản & xác thực của dự án DocTruyen-Flask.

## 1. Nguyên tắc thống nhất

- Khi Jira mô tả khác cấu trúc/code đang chạy, lấy cách triển khai hiện tại làm chuẩn và cập nhật Jira.
- Khi Jira có chức năng chưa được code hỗ trợ, giữ yêu cầu đó và bổ sung vào target schema/API cùng công việc triển khai tiếp theo.
- ERD phân biệt rõ phần đang tồn tại với phần đã chốt sẽ bổ sung; không mô tả phần planned như thể đã có trong nhánh main.

## 2. Quyết định đã chốt

| Chủ đề | Quyết định | Lý do / cách triển khai |
|---|---|---|
| Định danh tài khoản | Dùng `users.email` làm định danh đăng nhập; không tạo `username`. | `email` đã UNIQUE, được dùng trong register/login và giao diện. |
| Tên người dùng | Dùng `profiles.full_name` làm tên hiển thị. | Đây là trường có trong model hiện tại; form đăng ký cho phép bỏ trống, form chỉnh sửa hồ sơ yêu cầu nhập. |
| Xác nhận mật khẩu | Chỉ kiểm tra ở Angular; không gửi API và không tạo cột database. | Backend nhận `password`; frontend so sánh `confirmPassword` trước submit. |
| Giới thiệu bản thân | Bổ sung `profiles.bio TEXT`, nullable, tối đa 500 ký tự. | Jira đã có yêu cầu nhưng model/API hiện chưa hỗ trợ. Sẽ thêm migration, validation và UI. |
| Ngày tạo tài khoản | Giữ `users.created_at` hiện có; thêm vào response hồ sơ. | Không cần thêm cột mới; chỉ cần sửa serializer và DTO. |
| Cập nhật hồ sơ | `/api/auth/profile` là endpoint chính; `/api/profile` giữ làm alias tương thích. | Angular `AuthService` đang gọi `/api/auth/profile`; route profile hiện chuyển tiếp cùng hàm xử lý. |
| Vai trò | Giữ `staff_roles`; nếu không có bản ghi thì role là `reader`. | Đúng với `staff_role()`; không thêm bảng `roles` riêng. |
| Quên mật khẩu/OAuth | Giữ flow hiện có nhưng mặc định tắt. | Chỉ bật sau khi cấu hình SMTP hoặc credentials Google/X và kiểm thử. |

## 3. Trạng thái hiện tại và phần sẽ bổ sung

| Hạng mục | Đã có trên `main` | Bổ sung đã chốt |
|---|---|---|
| Đăng ký | Email, password, full_name tùy chọn; email duy nhất; password 8–128 ký tự. | Đồng bộ Jira với tên field email/full_name, không thêm username. |
| Hồ sơ | full_name, avatar_url, genre, birthday; User có created_at. | Thêm `bio` vào Profile và trả `bio`, `created_at` trong API response. |
| Xác nhận mật khẩu | Frontend kiểm tra confirmPassword. | Giữ nguyên, không lưu DB. |
| Quên mật khẩu | Token dạng link, digest SHA-256, hạn 30 phút, one-time. | Cấu hình SMTP và feature flag khi triển khai. |
| OAuth | Google/X code + PKCE, state và ticket one-time. | Chỉ bật khi cấu hình provider. |

## 4. Công việc gắn với Jira

- `PTPMCN-7`: đổi mô tả username thành email (login ID) và full_name (display name). Confirm password là kiểm tra ở frontend.
- `PTPMCN-11`: hiển thị full_name, email, avatar và created_at; bio được hiển thị nếu đã nhập.
- `PTPMCN-12`: hỗ trợ bio tối đa 500 ký tự; bổ sung database migration và API.
- `PTPMCN-42`: ERD và API contract lấy code hiện tại làm nền, thể hiện bio là planned addition.
- `PTPMCN-47`: bổ sung migration `profiles.bio`, cập nhật API/DTO/UI và test cho bio + created_at.

## 5. Không thay đổi trong lần chốt này

- Không thêm cột `username`.
- Không tạo bảng `roles`.
- Không tạo cột `confirm_password`.
- Không chuẩn hóa `mangas.genres` thành bảng mới trong phạm vi này.
- Không thay đổi `follow.manga_id` / `history_manga.manga_id` thành FK; hiện chúng là mã truyện theo nguồn.
- Không tự bật OAuth hoặc SMTP password reset.

## 6. Checklist triển khai phần còn thiếu

- [ ] Tạo migration thêm `profiles.bio TEXT` nullable.
- [ ] Validate `bio` tối đa 500 ký tự khi PUT profile.
- [ ] Trả `bio` và `created_at` trong `user_json()`.
- [ ] Trả `created_at` và `bio` trong GET profile.
- [ ] Thêm field bio vào Angular User DTO và form hồ sơ.
- [ ] Thêm test cho lưu/đọc bio, giới hạn độ dài và response created_at.
- [ ] Giữ API tương thích với dữ liệu Profile cũ (bio mặc định null).

Đây là quyết định thiết kế áp dụng cho các tài liệu tuần 4–6 và các thành viên khi tích hợp module.