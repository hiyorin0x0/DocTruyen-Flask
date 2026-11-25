# Tuần 4 · UML thư viện cá nhân và tương tác
Lê Minh Phát · [PTPMCN-40](https://haidangphan052.atlassian.net/browse/PTPMCN-40) · [Epic và wireframe tuần 3](https://haidangphan052.atlassian.net/browse/PTPMCN-4)

![Use Case](01-use-case.svg)

| Story | Wireframe tuần 3 | Kết quả đối chiếu | Sequence |
|---|---|---|---|
| [27 – Theo dõi](https://haidangphan052.atlassian.net/browse/PTPMCN-27) | WF-01: Chi tiết truyện | Nút đổi trạng thái ngay trên thiết bị. Khách giữ cục bộ; tài khoản có hàng đợi đồng bộ. | [Theo dõi](02-theo-doi.svg) |
| [28 – Yêu thích](https://haidangphan052.atlassian.net/browse/PTPMCN-28) | WF-02: Danh sách yêu thích | Danh sách lọc danh mục theo mã truyện đã theo dõi; không tạo quan hệ yêu thích thứ hai. | [Xem danh sách](02-theo-doi.svg) |
| [29 – Lịch sử](https://haidangphan052.atlassian.net/browse/PTPMCN-29) | WF-03: Lịch sử đọc | Mỗi truyện có một mục gần nhất. Đọc tiếp dùng chương và trang đã lưu; xóa lịch sử không bỏ theo dõi. | [Lịch sử và đọc tiếp](03-doc-tiep.svg) |
| [30 – Bình luận](https://haidangphan052.atlassian.net/browse/PTPMCN-30) | WF-04: Bình luận & đánh giá | Khách chỉ đọc; tác giả sửa/xóa nội dung của mình. Trả lời và thích gắn với bình luận của truyện. | [Bình luận](04-binh-luan.svg) |
| [31 – Đánh giá](https://haidangphan052.atlassian.net/browse/PTPMCN-31) | WF-04: Bình luận & đánh giá | Mỗi tài khoản chấm một lần cho mỗi truyện; đổi sao cập nhật điểm cũ, không tăng số người chấm. | [Đánh giá](05-danh-gia.svg) |

## Cách đọc
Actor “Độc giả” là vai trò chung, gồm khách và thành viên. Thành viên kế thừa các thao tác đọc và có thêm quyền ghi trên máy chủ. Trong Sequence, khung **alt** là các nhánh thay thế, **opt** là luồng có điều kiện. API rút gọn “POST comments” trong sơ đồ bình luận thuộc cùng tài nguyên `/api/manga/{id}/comments`.

## Mã nguồn đối chiếu
- [Dịch vụ thư viện Angular](../../../angular-frontend/src/app/services/manga.service.ts): phân tách dữ liệu khách/tài khoản, cập nhật cục bộ và đồng bộ.
- [Trang yêu thích](../../../angular-frontend/src/app/pages/follow/follow.component.ts), [lịch sử](../../../angular-frontend/src/app/pages/history/history.component.ts), [trình đọc](../../../angular-frontend/src/app/pages/reader/reader.component.ts): lọc danh sách, chọn chương, khôi phục vị trí.
- [Bình luận và đánh giá](../../../angular-frontend/src/app/shared/comments.component.ts): hiển thị, gửi, sửa, xóa, thích và chấm sao.
- [Flask API](../../../backend/app/features.py), [model](../../../backend/app/models.py): quyền sở hữu, dữ liệu, giới hạn trang và điểm sao.
- Phiên bản ứng dụng đối chiếu: `90f244b`. Đây là tài liệu phân tích tuần 4, không phải kết quả kiểm thử chức năng tuần 6.

Các tệp `.puml` là nguồn chỉnh sửa; tệp `.svg` cùng tên là bản xem trực tiếp.
