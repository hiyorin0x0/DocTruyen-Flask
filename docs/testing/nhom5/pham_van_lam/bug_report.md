# BÁO CÁO LỖI (BUG REPORT) — PHẠM VĂN LÂM (4651050139)
- **Vai trò / Phạm vi:** Dev / Tester — Epic 2 (Khám phá, Tìm kiếm, Lọc, Trending & AI)
- **Tổng số Bug phát hiện:** **4**

| Mã Bug | Mã Jira | Mức độ | Mô tả lỗi | Các bước tái hiện | Nguyên nhân | Giải pháp khắc phục | Trạng thái |
|---|---|---|---|---|---|---|---|
| **BUG-VL-01** | `UI-FIX` | **High** | Click lần đầu vào thẻ truyện mục 'Hot trong ngày' không chuyển trang | 1. Mở Trang chủ<br>2. Click 1 lần vào thẻ truyện ở carousel Hot trong ngày | Carousel drag handler chặn sự kiện click đầu tiên do ngưỡng dịch chuyển chuột bằng 0 | Điều chỉnh ngưỡng kéo chuột (>6px mới tính drag) để click lần đầu điều hướng ngay | **Done (Retest PASS)** |
| **BUG-VL-02** | `AI-FIX` | **Medium** | Modal AI hiển thị nhãn tên nhà cung cấp model bên ngoài gây rối UI | 1. Mở Modal AI Gợi ý<br>2. Quan sát góc trên kết quả gợi ý | Template render trực tiếp trường model raw từ backend | Ẩn nhãn kỹ thuật bên ngoài, chuẩn hóa giao diện native Raiku cho cả Dark & Light Mode | **Done (Retest PASS)** |
| **BUG-VL-03** | `UI-FIX` | **Medium** | Popup tìm kiếm / bộ lọc bị trong suốt khó đọc chữ trên nền sáng | 1. Bật Light Mode<br>2. Mở ô tìm kiếm Autocomplete | Popover thiếu backdrop-filter blur thực và biến màu nền Light Mode | Bổ sung backdrop-filter: blur(18px) và token màu nền Light Mode trong styles.scss | **Done (Retest PASS)** |
| **BUG-VL-04** | `PTPMCN-32` | **Low** | Catalog hiển thị nhầm chương nháp ở nhãn 'Chương mới nhất' | 1. Tạo chương mới chưa publish<br>2. Xem thẻ truyện ngoài Trang chủ | Hàm lấy latest_chapter chưa lọc điều kiện is_chapter_visible(c) | Bổ sung lọc is_chapter_visible(c) trước khi tìm max(chapter_number) ở app/manga/routes.py | **Done (Retest PASS)** |
