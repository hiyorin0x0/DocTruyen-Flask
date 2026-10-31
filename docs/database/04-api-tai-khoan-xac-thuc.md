# Thiết kế API – Tài khoản, hồ sơ và xác thực

**Căn cứ:** các route Flask trong `backend/app/auth/routes.py`, `backend/app/profile/routes.py`, `backend/app/auth/oauth.py`, `backend/app/admin.py`; frontend Angular trong `auth.service.ts` và `auth.component.ts`.

Tài liệu phân biệt API đang có trong code với ghi chú cần hoàn thiện. Các endpoint OAuth và reset password đã được lập trình nhưng bị tắt mặc định bằng cấu hình.

## 1. Quy ước chung

- Base URL local: `http://127.0.0.1:5000`.
- Auth API prefix: `/api/auth`.
- Profile API prefix: `/api/profile`.
- API sử dụng JSON cho request/response thông thường.
- API yêu cầu đăng nhập dùng header:

```http
Authorization: Bearer <access_token>
Content-Type: application/json
```

- Access token là JWT, identity chứa `users.id`.
- `JWT_ACCESS_TOKEN_EXPIRES` mặc định 7 ngày trong `backend/config.py`.
- Khi logout, backend ghi `jti` vào `revoked_tokens`; callback blocklist trong `create_app()` từ chối token đã thu hồi.
- Frontend `AuthService` lưu token ở localStorage key `raiku_token` và thông tin user ở `raiku_user`.

### Định dạng user trả về

Các endpoint dùng `user_json()` trả về:

```json
{
  "id": "uuid",
  "email": "reader@example.com",
  "role": "reader",
  "full_name": "Tên hiển thị",
  "avatar_url": "/assets/avatar_login.webp",
  "genre": null,
  "birthday": null,
  "bio": null,
  "created_at": "2026-10-31T00:00:00Z"
}
```

Đây là response contract đích sau khi hoàn thiện phần còn thiếu: `bio` sẽ được thêm vào `profiles` và serializer; `created_at` lấy từ `users.created_at` đang có. Cả hai field này hiện chưa được trả đầy đủ trong `main`.

## 2. API tài khoản và xác thực cục bộ

| Method | Endpoint | Quyền | Mục đích |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Đăng ký tài khoản |
| POST | `/api/auth/login` | Public | Đăng nhập, tạo JWT |
| POST | `/api/auth/logout` | JWT | Thu hồi token hiện tại |
| GET | `/api/auth/me` | JWT | Lấy thông tin user đang đăng nhập |
| PUT | `/api/auth/profile` | JWT | Cập nhật hồ sơ |
| PUT | `/api/auth/password` | JWT | Đổi mật khẩu |

### 2.1 Đăng ký – `POST /api/auth/register`

Request:

```json
{
  "email": "reader@example.com",
  "password": "password123",
  "full_name": "Tên hiển thị"
}
```

- `full_name` không bắt buộc; nếu truyền thì tối đa 100 ký tự.
- Email phải đúng định dạng kiểm tra ở backend, tối đa 120 ký tự; được trim và chuyển chữ thường.
- Mật khẩu dài 8–128 ký tự.
- Email trùng trả 409; dữ liệu không hợp lệ trả 400.
- Thành công tạo User và Profile trong cùng transaction, trả 201:

```json
{ "message": "Đăng ký thành công" }
```

**Quy ước đã chốt:** không có username riêng; dùng email làm định danh đăng nhập và `full_name` làm tên hiển thị. Confirm password được so sánh tại Angular Component, không gửi lên backend và không lưu database.

### 2.2 Đăng nhập – `POST /api/auth/login`

Request:

```json
{
  "email": "reader@example.com",
  "password": "password123"
}
```

Thành công trả 200:

```json
{
  "token": "<JWT>",
  "access_token": "<JWT>",
  "user": {
    "id": "uuid",
    "email": "reader@example.com",
    "role": "reader",
    "full_name": "Tên hiển thị",
    "avatar_url": "/assets/avatar_login.webp",
    "genre": null,
    "birthday": null,
    "bio": null,
    "created_at": "2026-10-31T00:00:00Z"
  }
}
```

Backend chuẩn hóa email, tìm User, xác minh `password_hash` bằng Werkzeug rồi tạo access token. Email/mật khẩu sai trả 401; payload không hợp lệ trả 400.

### 2.3 Đăng xuất – `POST /api/auth/logout`

- Bắt buộc JWT.
- Backend lấy `jti` từ JWT, thêm vào bảng `revoked_tokens`, commit.
- Thành công trả HTTP 204, không có response body.
- Frontend xóa localStorage trước khi gọi API logout; API request mang header đã chụp trước khi xóa token.

### 2.4 Lấy user hiện tại – `GET /api/auth/me`

- Bắt buộc JWT.
- Dùng JWT identity để lấy `User`, trả thông tin qua `user_json()`.
- Dùng để xác thực lại trạng thái đăng nhập khi frontend khởi động.

### 2.5 Cập nhật hồ sơ – `PUT /api/auth/profile`

Request ví dụ:

```json
{
  "full_name": "Tên mới",
  "avatar_url": "/assets/avatar.webp",
  "genre": true,
  "birthday": "2003-05-21",
  "bio": "Giới thiệu ngắn về bản thân"
}
```

Các field được hỗ trợ:
- `full_name`: chuỗi tối đa 100 ký tự.
- `avatar_url`: chuỗi tối đa 2048 ký tự; cho phép đường dẫn `/assets/` hoặc URL HTTP/HTTPS.
- `genre`: boolean hoặc null.
- `birthday`: chuỗi ngày `YYYY-MM-DD` hoặc giá trị rỗng để xóa.
- `bio`: tùy chọn, tối đa 500 ký tự. **Đây là phần sẽ bổ sung** vào model `Profile`, migration và validation ở bước triển khai tiếp theo; chưa được hỗ trợ ở `main` hiện tại.

Thành công trả user JSON. Response đích có `bio` và `created_at`; `created_at` lấy từ `User.created_at` đã có, không tạo cột mới. Endpoint yêu cầu JWT.

### 2.6 Đổi mật khẩu – `PUT /api/auth/password`

Request:

```json
{
  "current_password": "old-password",
  "password": "new-password"
}
```

- Bắt buộc JWT.
- Kiểm tra mật khẩu hiện tại trước khi đổi.
- Mật khẩu mới dài 8–128 ký tự.
- Thành công trả `{ "message": "Đã đổi mật khẩu" }`.
- Mật khẩu hiện tại sai hoặc password không hợp lệ trả 400.

Xác nhận mật khẩu mới được Angular kiểm tra trước khi gửi; API chỉ nhận một field `password`.

## 3. API hồ sơ tại Profile Blueprint

Blueprint profile được đăng ký với prefix `/api/profile`.

| Method | Endpoint | Quyền | Mục đích |
|---|---|---|---|
| GET | `/api/profile` | JWT | Đọc hồ sơ |
| PUT | `/api/profile` | JWT | Cập nhật hồ sơ |

GET hiện trả `id`, `email`, `full_name`, `avatar_url`, `genre`, `birthday`, `updated_at`. Khi hoàn thiện code sẽ thêm `bio` và `created_at` (đọc từ User). Nếu không có Profile, trả 404.

PUT ủy quyền sang hàm `update_auth_profile()`, do đó dùng cùng cấu trúc request và logic validation với `PUT /api/auth/profile`.

**Quy ước endpoint:** `/api/auth/profile` là endpoint chính vì Angular `AuthService` đang sử dụng. `/api/profile` vẫn được giữ làm alias tương thích; route PUT hiện chuyển tiếp sang cùng hàm xử lý, không tạo logic nghiệp vụ thứ hai.

## 4. Khôi phục mật khẩu qua email – đang tắt mặc định

| Method | Endpoint | Quyền | Mục đích |
|---|---|---|---|
| POST | `/api/auth/forgot-password` | Public, feature flag | Yêu cầu email đặt lại |
| POST | `/api/auth/reset-password` | Public, feature flag | Đặt mật khẩu mới bằng token |

### 4.1 Forgot password

Request:

```json
{ "email": "reader@example.com" }
```

- Backend tra User bằng email.
- Token ngẫu nhiên được tạo; database chỉ lưu SHA-256 digest.
- Email chứa link có token; token có hiệu lực 30 phút.
- Trả thông báo chung để không tiết lộ email có tồn tại hay không.
- Không gửi được email trả 503.

### 4.2 Reset password

Request:

```json
{
  "token": "<token-from-email-link>",
  "password": "new-password"
}
```

Token phải hợp lệ, chưa dùng và chưa hết hạn; khi thành công cột `used` được cập nhật, password hash thay đổi. Token dùng lại trả 400.

**Điều kiện để tính năng hoạt động:**
- `PASSWORD_RESET_ENABLED=true`
- Cấu hình SMTP tương ứng, tối thiểu cần `SMTP_HOST`.

Theo config mặc định và hướng dẫn trong repository, chức năng này đang tắt. Không được hiểu rằng endpoint đã deploy là đang gửi email hoạt động.

## 5. OAuth Google / X – đang tắt mặc định

| Method | Endpoint | Quyền | Vai trò |
|---|---|---|---|
| GET | `/api/auth/oauth/providers` | Public | Kiểm tra provider và password reset có bật không |
| GET | `/api/auth/oauth/<provider>/start` | Public, feature flag | Bắt đầu authorization code + PKCE |
| GET | `/api/auth/oauth/<provider>/callback` | Public, feature flag | Nhận callback từ provider |
| POST | `/api/auth/oauth/exchange` | Public, feature flag | Đổi ticket ngắn hạn lấy JWT |

Luồng tổng quát:
1. Frontend lấy danh sách provider đang bật.
2. Backend tạo state, PKCE verifier và lưu digest/verifier vào `oauth_states`.
3. Người dùng xác thực tại Google hoặc X.
4. Backend kiểm tra state, đổi authorization code lấy thông tin danh tính.
5. Backend tìm/tạo `User`, liên kết `OAuthIdentity` và phát ticket có hạn 60 giây.
6. Frontend gửi ticket tới endpoint exchange; backend đánh dấu ticket đã dùng và trả JWT.

**Điều kiện:** `OAUTH_ENABLED=true` và cấu hình client ID/secret tương ứng. Mặc định repo để OAuth tắt.

## 6. API phân quyền tài khoản (Admin)

| Method | Endpoint | Quyền | Mục đích |
|---|---|---|---|
| GET | `/api/admin/users` | Admin | Danh sách/tìm tài khoản |
| PUT | `/api/admin/users/<uid>/role` | Admin | Đổi role |

Request đổi role:

```json
{ "role": "editor" }
```

Giá trị hợp lệ: `reader`, `editor`, `admin`. Khi đổi thành `reader`, backend xóa dòng ở `staff_roles` để trở về mặc định. Không cho phép admin tự hạ quyền của chính mình. Mỗi thay đổi role được ghi vào `admin_audit`.

Tất cả request tới admin blueprint đều cần JWT và role editor/admin; riêng hai API trên gọi thêm kiểm tra administrator nên chỉ admin được thao tác.

## 7. Ma trận truy vết Jira

| Jira | Chức năng | API hiện có | Model liên quan |
|---|---|---|---|
| `PTPMCN-7` | Đăng ký | POST `/api/auth/register` | User, Profile |
| `PTPMCN-8` | Đăng nhập | POST `/api/auth/login` | User, JWT |
| `PTPMCN-9` | Đăng xuất | POST `/api/auth/logout` | RevokedToken |
| `PTPMCN-10` | Quên/đặt lại mật khẩu | POST `/forgot-password`, POST `/reset-password` | PasswordReset, SMTP |
| `PTPMCN-11` | Xem hồ sơ | GET `/api/auth/me`, GET `/api/profile` | User, Profile |
| `PTPMCN-12` | Cập nhật hồ sơ | PUT `/api/auth/profile`, PUT `/api/profile` | Profile |
| `PTPMCN-13` | Đổi mật khẩu | PUT `/api/auth/password` | User |

## 8. Việc cần thực hiện khi bổ sung code

1. Tạo migration thêm `profiles.bio TEXT` (nullable); validate tối đa 500 ký tự ở API và giao diện.
2. Cập nhật `user_json()` trả `bio` và `created_at`; cập nhật `GET /api/profile` trả cùng dữ liệu hồ sơ.
3. Cập nhật Angular `User` DTO, form hồ sơ và unit/integration tests cho bio và ngày tạo tài khoản.
4. Không thêm `username` hoặc cột xác nhận mật khẩu; giữ email làm login ID và full_name làm tên hiển thị.
5. Giữ reset password/OAuth ở trạng thái disabled cho tới khi cấu hình dịch vụ ngoài và kiểm thử thành công.
6. Xem xét job dọn dữ liệu hết hạn cho `revoked_tokens`, `password_resets`, `oauth_states`, `oauth_tickets`; các bảng có trạng thái/hạn dùng nhưng code hiện chưa có cleanup job định kỳ.
