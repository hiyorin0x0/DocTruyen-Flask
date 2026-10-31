# Tuần 4 – UML của Hải Đăng (Nhóm 5)

Tài liệu này được đối chiếu với mã nguồn hiện có của repository \`hiyorin0x0/DocTruyen-Flask\`, nhánh \`main\`.

## Phạm vi bàn giao

1. \`01-use-case-tong-quan.puml\`: Use Case tổng quan 5 nhóm chức năng, có phân biệt người đọc, thành viên, biên tập viên và quản trị viên.
2. \`02-class-diagram-tai-khoan-xac-thuc.puml\`: Class Diagram cho module Tài khoản & xác thực, thể hiện cả Angular frontend lẫn Flask backend và các model SQLAlchemy thực tế.

## Cấu trúc triển khai đã kiểm tra

- Frontend: Angular. Phần tài khoản nằm ở \`angular-frontend/src/app/pages/auth/auth.component.ts\` và \`angular-frontend/src/app/services/auth.service.ts\`.
- Backend: Flask Application Factory trong \`backend/app/__init__.py\`.
- Auth API: Blueprint \`auth_bp\` ở \`backend/app/auth/__init__.py\`, route handlers trong \`backend/app/auth/routes.py\`.
- OAuth: các route và code PKCE nằm trong \`backend/app/auth/oauth.py\`.
- Hồ sơ: \`backend/app/profile/routes.py\`.
- Entity và quan hệ dữ liệu: \`backend/app/models.py\`.
- Phân quyền mặc định: \`staff_role()\` trong \`backend/app/catalog.py\`.
- Cấu hình JWT, OAuth, email: \`backend/config.py\`.

## Truy vết Jira Account & Authentication

| Jira Story | API / phần code hiện tại | Model / thành phần chính | Ghi chú đối chiếu |
|---|---|---|---|
| \`PTPMCN-7\` Đăng ký | \`POST /api/auth/register\` | \`User\`, \`Profile\`, \`AuthComponent\`, \`AuthService\` | Code nhận email, password và \`full_name\`; không có trường/cột \`username\`. Xác nhận mật khẩu được kiểm tra ở Angular component. |
| \`PTPMCN-8\` Đăng nhập | \`POST /api/auth/login\` | \`User\`, \`JWTManager\`, \`AuthService\` | Kiểm tra \`password_hash\`, tạo JWT, frontend lưu token. JWT mặc định có hạn 7 ngày. |
| \`PTPMCN-9\` Đăng xuất | \`POST /api/auth/logout\` | \`RevokedToken\`, \`JWTManager\` | Frontend xóa dữ liệu local, backend thêm \`jti\` vào danh sách thu hồi. |
| \`PTPMCN-10\` Quên mật khẩu | \`POST /api/auth/forgot-password\`, \`POST /api/auth/reset-password\` | \`PasswordReset\`, SMTP | Code dùng liên kết token có hạn 30 phút và dùng một lần. Tuy nhiên tính năng bị tắt mặc định và cần SMTP. |
| \`PTPMCN-11\` Xem hồ sơ | \`GET /api/auth/me\`, \`GET /api/profile\` | \`User\`, \`Profile\` | API trả email, tên hiển thị, avatar, ngày sinh/thể loại; \`User.created_at\` có trong model nhưng chưa được serializer trả về. |
| \`PTPMCN-12\` Cập nhật hồ sơ | \`PUT /api/auth/profile\`, \`PUT /api/profile\` | \`Profile\` | Code hỗ trợ \`full_name\`, \`avatar_url\`, \`genre\`, \`birthday\`; chưa có trường \`bio\` / giới thiệu bản thân như mô tả Jira. |
| \`PTPMCN-13\` Đổi mật khẩu | \`PUT /api/auth/password\` | \`User\`, \`Werkzeug Security\` | Backend kiểm tra mật khẩu hiện tại và độ dài mật khẩu mới 8–128 ký tự. Xác nhận mật khẩu mới được so sánh ở Angular component trước khi gửi. |

## Các điểm khác nhau giữa Jira và code cần nhóm quyết định

1. **Username khi đăng ký / xem hồ sơ:** Jira \`PTPMCN-7\` yêu cầu tên người dùng, nhưng model \`User\` hiện chỉ có \`id\`, \`email\`, \`password_hash\`, \`created_at\`. Tên hiện tại là \`Profile.full_name\`. Jira \`PTPMCN-11\` yêu cầu hiển thị tên người dùng; API hiện trả \`full_name\`, không có username.
2. **Giới thiệu bản thân:** Jira \`PTPMCN-12\` có phần giới thiệu, nhưng model \`Profile\` chưa có cột \`bio\` và API cập nhật chưa nhận trường này.
3. **Ngày tạo tài khoản:** model \`User\` có \`created_at\`, nhưng \`user_json()\` và \`UserDTO\` hiện không trả trường đó cho frontend.
4. **Xác nhận mật khẩu:** UI so sánh \`password\` và \`confirmPassword\`; backend chỉ nhận mật khẩu cần lưu. Đây là kiểm tra phía giao diện, không có trường \`confirm_password\` trong API.
5. **Quên mật khẩu qua email:** route đã có nhưng \`PASSWORD_RESET_ENABLED\` mặc định là \`false\`; \`SMTP_HOST\` cần được thiết lập. Theo \`AGENTS.md\` và README của repository, giữ OAuth và SMTP password reset tắt trừ khi người dùng yêu cầu bật.
6. **OAuth:** có luồng Google / X OAuth code + PKCE, \`OAuthIdentity\`, \`OAuthState\`, \`OAuthTicket\`; nhưng \`OAUTH_ENABLED\` mặc định là \`false\`. Đây là tính năng mở rộng của repo, không phải một Jira Story trong 7 story tài khoản ban đầu.
7. **Tổ chức backend:** không có các lớp backend tên \`AuthService\`, \`ProfileService\` hay \`UserRepository\`. Nghiệp vụ được đặt trực tiếp trong các hàm route của Flask Blueprint; \`AuthService\` là service ở Angular frontend.

## Cách giải thích Class Diagram khi bảo vệ

- Người dùng thao tác ở \`AuthComponent\`.
- \`AuthComponent\` gọi \`AuthService\` của Angular.
- \`AuthService\` gửi HTTP request tới Flask \`auth_bp\`.
- Các hàm trong \`auth.routes\` kiểm tra dữ liệu, đọc/ghi \`User\` và \`Profile\` qua SQLAlchemy, đồng thời gọi thư viện Werkzeug để hash / kiểm tra mật khẩu.
- Khi login, Flask tạo JWT. Các API yêu cầu đăng nhập dùng \`@jwt_required()\`; khi logout, \`jti\` được ghi vào \`RevokedToken\` và callback trong \`create_app()\` kiểm tra token bị thu hồi.
- Hồ sơ được lưu tách thành bảng \`profiles\`, quan hệ 1–1 với \`users\`.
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

Mở file \`.puml\` bằng VS Code với extension PlantUML hoặc bằng PlantUML renderer. Nên giữ source \`.puml\` trong Git để các thành viên cập nhật khi hệ thống thay đổi.