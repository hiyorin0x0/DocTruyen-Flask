# Tuần 5 – Thiết kế database/API của Hải Đăng

Bộ tài liệu phục vụ Jira task `PTPMCN-42` – **Tuần 5 - Thiết kế ERD và cơ sở dữ liệu tài khoản**.

## File bàn giao

1. `01-erd-tong-the.puml` – ERD toàn hệ thống dựa trên 25 model/table hiện có.
2. `02-erd-tai-khoan-xac-thuc.puml` – ERD tập trung User, Profile, StaffRole, JWT blocklist, Password Reset và OAuth.
3. `03-data-dictionary.md` – Từ điển dữ liệu, PK/FK/unique/index và quan hệ giữa các module.
4. `04-api-tai-khoan-xac-thuc.md` – API contract cho đăng ký, đăng nhập, đăng xuất, profile, password, OAuth và role admin.
5. `05-quyet-dinh-thiet-ke.md` – quy ước đã chốt giữa Jira và code, cùng checklist phần sẽ bổ sung trong giai đoạn triển khai tiếp theo.

## Quy ước thiết kế đã chốt

- Email là định danh đăng nhập; `full_name` là tên hiển thị. Không tạo cột `username`.
- `profiles.bio TEXT` (tùy chọn, tối đa 500 ký tự) sẽ được thêm bằng migration ở bước triển khai tiếp theo.
- `users.created_at` đã tồn tại; bổ sung trường này vào serializer/API response, không tạo cột mới.
- Xác nhận mật khẩu chỉ kiểm tra ở frontend.
- `staff_roles` lưu quyền bổ sung; nếu không có bản ghi, role là `reader`.
- Giữ đúng mô hình hiện hữu: Follow/History chứa mã truyện dạng TEXT theo nguồn; `genres` hiện là VARCHAR chứ chưa có bảng riêng.
- Các file ERD mô tả schema hiện tại cùng phần bổ sung đã chốt cho target schema; mọi field chưa có trong `main` đều được gắn nhãn planned.
- Jira Story PTPMCN-7 đến PTPMCN-13 và Task PTPMCN-42, PTPMCN-47 đã được đồng bộ theo các quyết định này.

## Nguồn đối chiếu

- `backend/app/models.py`
- `backend/app/auth/routes.py`
- `backend/app/auth/oauth.py`
- `backend/app/profile/routes.py`
- `backend/app/catalog.py`
- `backend/app/admin.py`
- `backend/app/__init__.py`
- `backend/config.py`
- `angular-frontend/src/app/services/auth.service.ts`
- `angular-frontend/src/app/pages/auth/auth.component.ts`

Mọi thay đổi schema sau tuần 5 cần được cập nhật cùng migration trong `backend/migrations/versions` và cập nhật ERD/data dictionary/API tương ứng.