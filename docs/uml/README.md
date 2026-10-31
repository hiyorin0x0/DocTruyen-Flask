# Tuần 4 – UML của Hải Đăng (Nhóm 5)

Tài liệu này được đối chiếu với mã nguồn hiện có của repository `hiyorin0x0/DocTruyen-Flask`, nhánh `main`.

## Phạm vi bàn giao

1. `01-use-case-tong-quan.puml`: Use Case tổng quan 5 nhóm chức năng, có phân biệt người đọc, thành viên, biên tập viên và quản trị viên.
2. `02-class-diagram-tai-khoan-xac-thuc.puml`: Class Diagram cho module Tài khoản & xác thực, thể hiện cả Angular frontend lẫn Flask backend và các model SQLAlchemy thực tế.

## Cấu trúc triển khai đã kiểm tra

- Frontend: Angular. Phần tài khoản nằm ở `angular-frontend/src/app/pages/auth/auth.component.ts` và `angular-frontend/src/app/services/auth.service.ts`.
- Backend: Flask Application Factory trong `backend/app/__init__.py`.
- Auth API: Blueprint `auth_bp` ở `backend/app/auth/__init__.py`, route handlers trong `backend/app/auth/routes.py`.
- OAuth: các route và code PKCE nằm trong `backend/app/auth/oauth.py`.
- Hồ sơ: `backend/app/profile/routes.py`.
- Entity và quan hệ dữ liệu: `backend/app/models.py`.
- Phân quyền mặc định: `staff_role()` trong `backend/app/catalog.py`.
- Cấu hình JWT, OAuth, email: `backend/config.py`.

## Truy vết Jira Account & Authentication

| Jira Story | API / phần code hiện tại | Model / thành phần chính | Ghi chú đối chiếu |
|---|---|---|---|
| `PTPMCN-7` Đăng ký | `POST /api/auth/register` | `User`, `Profile`, `AuthComponent`, `AuthService` | Code nhận email, password và `full_name`; không có trường/cột `username`. Xác nhận mật khẩu được kiểm tra ở Angular component. |
| `PTPMCN-8` Đăng nhập | `POST /api/auth/login` | `User`, `JWTManager`, `AuthService` | Kiểm tra `password_hash`, tạo JWT, frontend lưu token. JWT mặc định có hạn 7 ngày. |
| `PTPMCN-9` Đăng xuất | `POST /api/auth/logout` | `RevokedToken`, `JWTManager` | Frontend xóa dữ liệu local, backend thêm `jti` vào danh sách thu hồi. |
| `PTPMCN-10` Quên mật khẩu | `POST /api/auth/forgot-password`, `POST /api/auth/reset-password` | `PasswordReset`, SMTP | Code dùng liên kết token có hạn 30 phút và dùng một lần. Tuy nhiên tính năng bị tắt mặc định và cần SMTP. |
| `PTPMCN-11` Xem hồ sơ | `GET /api/auth/me`, `GET /api/profile` | `User`, `Profile` | API trả email, tên hiển thị, avatar, ngày sinh/thể loại; `User.created_at` có trong model nhưng chưa được serializer trả về. |
| `PTPMCN-12` Cập nhật hồ sơ | `PUT /api/auth/profile`, `PUT /api/profile` | `Profile` | Code hỗ trợ `full_name`, `avatar_url`, `genre`, `birthday`; chưa có trường `bio` / giới thiệu bản thân như mô tả Jira. |
| `PTPMCN-13` Đổi mật khẩu | `PUT /api/auth/password` | `User`, `Werkzeug Security` | Backend kiểm tra mật khẩu hiện tại và độ dài mật khẩu mới 8–128 ký tự. Xác nhận mật khẩu mới được so sánh ở Angular component trước khi gửi. |

## Quy ước Jira đã thống nhất theo code và kế hoạch bổ sung

1. **Không tạo username riêng:** email là định danh đăng nhập; `Profile.full_name` là tên hiển thị. Khi đăng ký, tên hiển thị là tùy chọn theo giao diện/code hiện tại.
2. **Bio:** Jira yêu cầu phần giới thiệu nên sẽ bổ sung `profiles.bio TEXT` (tùy chọn, tối đa 500 ký tự) bằng migration ở giai đoạn triển khai tiếp theo.
3. **Ngày tạo tài khoản:** `users.created_at` đã có sẵn; sẽ bổ sung trường `created_at` vào serializer/DTO để frontend hiển thị.
4. **Xác nhận mật khẩu:** chỉ xác minh ở Angular Component; không gửi và không lưu thành cột database.
5. **Quên mật khẩu/OAuth:** route đã có nhưng các feature flag mặc định tắt; chỉ kích hoạt khi cấu hình SMTP/provider và kiểm thử.
6. **Tổ chức backend:** không có các lớp backend tên `AuthService`, `ProfileService` hay `UserRepository`. Nghiệp vụ đặt trong hàm route của Flask Blueprint; `AuthService` là service ở Angular frontend.

## Cách giải thích Class Diagram khi bảo vệ

- Người dùng thao tác ở `AuthComponent`.
- `AuthComponent` gọi `AuthService` của Angular.
- `AuthService` gửi HTTP request tới Flask `auth_bp`.
- Các hàm trong `auth.routes` kiểm tra dữ liệu, đọc/ghi `User` và `Profile` qua SQLAlchemy, đồng thời gọi thư viện Werkzeug để hash / kiểm tra mật khẩu.
- Khi login, Flask tạo JWT. Các API yêu cầu đăng nhập dùng `@jwt_required()`; khi logout, `jti` được ghi vào `RevokedToken` và callback trong `create_app()` kiểm tra token bị thu hồi.
- Hồ sơ được lưu tách thành bảng `profiles`, quan hệ 1–1 với `users`.
- Nếu bật các cấu hình tương ứng, luồng quên mật khẩu gọi SMTP; luồng OAuth trao đổi với Google hoặc X, sau đó frontend đổi ticket lấy JWT.

## Nguồn code để đối chiếu

- [README dự án](https://github.com/hiyorin0x0/DocTruyen-Flask/blob/main/README.md)
- [Auth routes](https://github.com/hiyorin0x0/DocTruyen-Flask/blob/main/backend/app/auth/routes.py)
- [OAuth routes](https://github.com/hiyorin0x0/DocTruyen-Flask/blob/main/backend/app/auth/oauth.py)
- [Models](https://github.com/hiyorin0x0/DocTruyen-Flask/blob/main/backend/app/models.py)
- [Flask app factory và JWT blocklist](https://github.com/hiyorin0x0/DocTruyen-Flask/blob/main/backend/app/__init__.py)
- [Profile routes](https://github.com/hiyorin0x0/DocTruyen-Flask/blob/main/backend/app/profile/routes.py)
- [Config](https://github.com/hiyorin0x0/DocTruyen-Flask/blob/main/backend/config.py)
- [Angular AuthService](https://github.com/hiyorin0x0/DocTruyen-Flask/blob/main/angular-frontend/src/app/services/auth.service.ts)
- [Angular AuthComponent](https://github.com/hiyorin0x0/DocTruyen-Flask/blob/main/angular-frontend/src/app/pages/auth/auth.component.ts)

## Cách xem sơ đồ

Mở file `.puml` bằng VS Code với extension PlantUML hoặc bằng PlantUML renderer. Nên giữ source `.puml` trong Git để các thành viên cập nhật khi hệ thống thay đổi.