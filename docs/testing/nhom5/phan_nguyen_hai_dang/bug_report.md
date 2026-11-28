# BÁO CÁO LỖI (BUG REPORT) — PHAN NGUYỄN HẢI ĐĂNG (4651050057)
- **Vai trò / Phạm vi:** Scrum Master / Epic 1 (Tài khoản & Xác thực)
- **Tổng số Bug phát hiện:** **3**

| Mã Bug | Mã Jira | Mức độ | Mô tả lỗi | Các bước tái hiện | Nguyên nhân | Giải pháp khắc phục | Trạng thái |
|---|---|---|---|---|---|---|---|
| **BUG-HD-01** | `PTPMCN-53` | **High** | Cho phép lưu chuỗi javascript:alert(1) vào avatar_url khi cập nhật hồ sơ | 1. Đăng nhập<br>2. Gửi PUT /api/auth/profile với avatar_url='javascript:alert(1)' | Thiếu whitelist kiểm tra giao thức URL (http/https/assets) ở backend | Bổ sung kiểm tra urlparse(v).scheme in ['http','https'] hoặc startswith('/assets/') tại app/auth/routes.py | **Done (Retest PASS)** |
| **BUG-HD-02** | `PTPMCN-56` | **Medium** | Response hồ sơ chưa trả trường created_at và bio như wireframe mở rộng | 1. Gọi GET /api/auth/me<br>2. So sánh với thiết kế hồ sơ mở rộng | CSDL Sprint 1 ưu tiên các trường cơ bản của bảng Profile | Đưa vào backlog Sprint 2 để bổ sung migration cột bio & serialize created_at | **In Progress (Sprint 2)** |
| **BUG-HD-03** | `UI-FIX` | **Low** | Nút công cụ trên Header bị quá hẹp làm cắt mất icon trên màn hình nhỏ | 1. Mở trang web trên cửa sổ hẹp<br>2. Quan sát các nút pill trên Header | CSS padding/min-width cứng khiến icon SVG bị tràn khung | Chuẩn hóa kích thước min-width, padding và flex-shrink: 0 cho toàn bộ nút Header/Sidebar | **Done (Retest PASS)** |
