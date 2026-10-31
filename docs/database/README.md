# Tuần 5 – Thiết kế database/API của Hải Đăng

Bộ tài liệu phục vụ Jira task \`PTPMCN-42\` – **Tuần 5 - Thiết kế ERD và cơ sở dữ liệu tài khoản**.

## File bàn giao

1. \`01-erd-tong-the.puml\` – ERD toàn hệ thống dựa trên 25 model/table hiện có.
2. \`02-erd-tai-khoan-xac-thuc.puml\` – ERD tập trung User, Profile, StaffRole, JWT blocklist, Password Reset và OAuth.
3. \`03-data-dictionary.md\` – Từ điển dữ liệu, PK/FK/unique/index và quan hệ giữa các module.
4. \`04-api-tai-khoan-xac-thuc.md\` – API contract cho đăng ký, đăng nhập, đăng xuất, profile, password, OAuth và role admin.

## Nguyên tắc

- Mô tả đúng schema và API đang có trong source code, không tự nhận các đề xuất là chức năng đã triển khai.
- Những thiếu sót so với Jira được ghi rõ: username, bio và created_at chưa được trả trong user serializer.
- Follow/History có manga_id dạng TEXT, không phải FK tới mangas; genres là VARCHAR chứ chưa có bảng genre.
- Reader là role mặc định khi không có dòng trong staff_roles.

## Nguồn đối chiếu

- \`backend/app/models.py\`
- \`backend/app/auth/routes.py\`
- \`backend/app/auth/oauth.py\`
- \`backend/app/profile/routes.py\`
- \`backend/app/catalog.py\`
- \`backend/app/admin.py\`
- \`backend/app/__init__.py\`
- \`backend/config.py\`
- \`angular-frontend/src/app/services/auth.service.ts\`
- \`angular-frontend/src/app/pages/auth/auth.component.ts\`

Mọi thay đổi schema sau tuần 5 cần được cập nhật cùng migration trong \`backend/migrations/versions\` và cập nhật ERD/data dictionary/API tương ứng.