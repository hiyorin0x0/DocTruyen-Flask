# Tuần 5 · Thiết kế dữ liệu thư viện cá nhân và tương tác

**Lê Minh Phát** · [PTPMCN-45](https://haidangphan052.atlassian.net/browse/PTPMCN-45) · [Danh sách API và ví dụ](api.md)

Khi độc giả bấm **Theo dõi**, ứng dụng thêm truyện vào danh sách **Yêu thích**. Hai tên gọi này dùng chung một dữ liệu. Khi độc giả mở một chương, ứng dụng ghi **lịch sử đọc** riêng: bỏ theo dõi không xóa lịch sử, và xóa lịch sử không làm mất truyện yêu thích.

## 1. Từ User Story đến dữ liệu

| Story | Dữ liệu chính | Quy tắc |
|---|---|---|
| [27 – Theo dõi](https://haidangphan052.atlassian.net/browse/PTPMCN-27), [28 – Yêu thích](https://haidangphan052.atlassian.net/browse/PTPMCN-28) | `follow` | Một tài khoản chỉ theo dõi một truyện một lần. Tab yêu thích tra thông tin truyện theo danh sách mã đã lưu. |
| [29 – Lịch sử](https://haidangphan052.atlassian.net/browse/PTPMCN-29) | `history_manga`, `history_chapter` | Lưu truyện/chương gần nhất và vị trí trang. Lịch sử thư viện sắp xếp theo lần cập nhật mới nhất. |
| [30 – Bình luận](https://haidangphan052.atlassian.net/browse/PTPMCN-30) | `manga_comments`, `comment_likes`; đọc thêm `comment_moderation` | Bình luận thuộc một truyện; phản hồi trỏ tới bình luận cha cùng truyện. Chỉ tác giả được sửa/xóa nội dung của mình qua API độc giả. |
| [31 – Đánh giá](https://haidangphan052.atlassian.net/browse/PTPMCN-31) | `manga_ratings` | Một điểm nguyên 1–5 cho mỗi cặp người dùng–truyện. Chấm lại thay điểm cũ. |

## 2. Quan hệ dữ liệu

```mermaid
erDiagram
    users ||--o{ follow : "theo dõi"
    users ||--o{ history_manga : "có lịch sử"
    history_manga ||--o{ history_chapter : "lưu tiến độ"
    mangas ||--o{ chapters : "có chương"
    users ||--o{ manga_comments : "viết"
    mangas ||--o{ manga_comments : "nhận bình luận"
    manga_comments o|--o{ manga_comments : "là cha của"
    manga_comments ||--o{ comment_likes : "nhận lượt thích"
    users ||--o{ comment_likes : "thích"
    manga_comments ||--o| comment_moderation : "có trạng thái ẩn"
    users ||--o{ manga_ratings : "chấm"
    mangas ||--o{ manga_ratings : "nhận điểm"
```

Các đường trên biểu diễn quan hệ có khóa ngoại (FK). Ngoài ra, `follow.manga_id` và `history_manga.manga_id` tham chiếu **logic** tới `mangas.id`; `history_manga.last_ch_id` và `history_chapter.ep_id` tham chiếu logic tới `chapters.id`. Những trường này là TEXT, **không có FK** trong model; API trung tâm kiểm tra truyện/chương công khai trước khi ghi tiến độ.

## 3. Từ điển dữ liệu

PK = khóa chính; UNIQUE = ràng buộc không trùng. Các nhóm trường dưới đây dùng đúng tên trong [model Flask](../../../backend/app/models.py).

| Bảng | Khóa, kiểu dữ liệu và quan hệ | Các trường khác và ý nghĩa |
|---|---|---|
| `follow` | `id` INTEGER PK tự tăng; `user_id` VARCHAR(36) FK → users; `manga_id` TEXT bắt buộc; UNIQUE(manga_id, user_id). | `manga_name, image, manga_param, source_id` TEXT; `created_at` DATETIME. Khi thêm qua API trung tâm, lưu tên, bìa và nguồn `central`. |
| `history_manga` | `id` INTEGER PK tự tăng; `user_id` VARCHAR(36) FK → users; `manga_id` TEXT bắt buộc. | `last_ch_id, last_ch_name, last_ch_param, manga_name, image, manga_param, source_id` TEXT; `created_at, updated_at` DATETIME. API tìm bản ghi theo người dùng và truyện. Chỉ mục (manga_id, user_id, source_id) **không phải UNIQUE**; DB chưa bảo đảm chống trùng khi có hai lần ghi đồng thời. |
| `history_chapter` | `id` INTEGER PK tự tăng; `h_manga_id` INTEGER FK → history_manga; `ep_id` TEXT bắt buộc; UNIQUE(h_manga_id, ep_id). | `current_page, max_page` SMALLINT mặc định 0; `created_at, updated_at` DATETIME. Trang đánh số từ 0; khi đọc lùi, current_page giảm nhưng max_page không giảm. Xóa mục lịch sử cha qua ORM xóa cả tiến độ con. |
| `manga_comments` | `id` VARCHAR(36) PK; `manga_id` FK → mangas (có chỉ mục); `user_id` FK → users; `parent_id` FK → manga_comments, có thể rỗng. Các FK đều VARCHAR(36). | `body` TEXT và `created_at` DATETIME bắt buộc. API kiểm tra nội dung sau khi bỏ khoảng trắng đầu/cuối: 1–2000 ký tự. Khi xóa, API thay nội dung bằng thông báo, giữ hàng để không mất liên kết trả lời. |
| `comment_likes` | PK ghép (comment_id, user_id); hai cột VARCHAR(36) đồng thời là FK → manga_comments và users. | Có hàng = đã thích; bỏ thích = xóa hàng. Không lưu bộ đếm riêng. |
| `manga_ratings` | PK ghép (manga_id, user_id); hai cột VARCHAR(36) đồng thời là FK → mangas và users. | `score` INTEGER bắt buộc. API kiểm tra 1–5; model không khai báo CHECK cho khoảng điểm. Điểm trung bình và số người chấm tính từ các hàng hiện có. |
| `comment_moderation` (đọc để hiển thị) | `comment_id` VARCHAR(36) vừa là PK, vừa là FK → manga_comments. | `hidden` BOOLEAN bắt buộc, mặc định false. Nếu true, API độc giả trả thông báo đã ẩn thay cho nội dung; thao tác kiểm duyệt thuộc module quản trị. |

## 4. Khách, tài khoản và đồng bộ

- **Khách:** theo dõi và lịch sử lưu trên trình duyệt (`raiku_follows`, `raiku_history`), không gửi lên API thư viện. Khách có thể xem bình luận và điểm tổng hợp.
- **Đăng nhập:** frontend dùng vùng lưu riêng theo ID tài khoản. Theo dõi/lịch sử cập nhật cục bộ trước; thao tác chờ được gửi kèm JWT khi đồng bộ. Máy chủ lấy người sở hữu từ JWT. Có thao tác nhập dữ liệu khách riêng; đăng nhập không đồng nghĩa tự động gộp hai thư viện.
- **Bình luận, thích và đánh giá:** yêu cầu tài khoản khi ghi; không dùng hàng đợi đồng bộ của thư viện. API lấy tên/ảnh người bình luận từ hồ sơ người viết.

**Nguồn kiểm tra:** [API Flask](../../../backend/app/features.py) · [đồng bộ Angular](../../../angular-frontend/src/app/services/manga.service.ts) · [giao diện tương tác](../../../angular-frontend/src/app/shared/comments.component.ts) · [kiểm thử có sẵn](../../../backend/tests/test_features.py).
