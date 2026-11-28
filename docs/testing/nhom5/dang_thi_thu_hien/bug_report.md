# BÁO CÁO LỖI (BUG REPORT) — ĐẶNG THỊ THU HIỀN (4651050075)
- **Vai trò / Phạm vi:** Dev / Tester — Epic 5 (Quản trị CMS, RBAC, Upload WebP, Kiểm duyệt & Audit)
- **Tổng số Bug phát hiện:** **3**

| Mã Bug | Mã Jira | Mức độ | Mô tả lỗi | Các bước tái hiện | Nguyên nhân | Giải pháp khắc phục | Trạng thái |
|---|---|---|---|---|---|---|---|
| **BUG-TH-01** | `PTPMCN-55` | **High** | Cần siết chặt phân quyền endpoint /api/admin/users và /api/admin/audit riêng cho Admin | 1. Đăng nhập tài khoản Editor<br>2. Gọi GET /api/admin/users | Decorator chung authorize_staff cho phép cả admin và editor | Gọi hàm administrator() kiểm tra riêng role == 'admin' tại /users, /users/<id>/role và /audit | **Done (Retest PASS)** |
| **BUG-TH-02** | `UI-FIX` | **Medium** | Trang quản trị /admin bị giữ nền tối hoặc chữ trắng mờ khi bật Light Mode | 1. Chuyển sang Light Mode<br>2. Mở /admin | Component admin.component.scss dùng màu nền tối cứng không dùng biến CSS theme | Bổ sung toàn bộ biến màu Light Mode cho .cms trong styles.scss | **Done (Retest PASS)** |
| **BUG-TH-03** | `PTPMCN-17` | **Medium** | Upload ảnh hàng loạt có 1 file hỏng từng để sót ảnh đã ghi trước đó trên ổ đĩa | 1. Upload batch gồm 1 PNG hợp lệ + 1 file lỗi | Ghi file xuống đĩa trước khi kiểm tra hợp lệ toàn bộ batch | Đổi sang quy trình 2 pha: validate & chuyển WebP toàn bộ vào bộ nhớ (staged) trước, lỗi thì rollback 100% | **Done (Retest PASS)** |
