# API thư viện cá nhân và tương tác

[Tài liệu thiết kế dữ liệu](README.md) · PTPMCN-45

Đây là các endpoint của blueprint `features` mà giao diện thư viện, bình luận và đánh giá sử dụng. Các blueprint `/api/follow` và `/api/history` cũng có trong dự án; bảng dưới mô tả luồng thư viện trung tâm, không trộn hai hợp đồng.

**Cách đọc ví dụ:** Các mã `m1`, `ch3`, `bl1` là dữ liệu minh họa. Hai lệnh GET xem bình luận và điểm đánh giá cho phép khách; tất cả thao tác khác cần header `Authorization: Bearer <access_token>`. Request có JSON dùng `Content-Type: application/json`. HTTP 204 không có response body. Thiếu đăng nhập ở thao tác bảo vệ: 401.

## 1. Đọc thư viện

**Request:** `GET /api/library` — không có body.

**Response:** `200`

```json
{
  "follows": [
    "m1"
  ],
  "history": [
    {
      "mangaId": "m1",
      "mangaTitle": "Truyện A",
      "coverUrl": "/bia/a.jpg",
      "chapterId": "ch3",
      "chapterTitle": "Chương 3",
      "readAt": "2026-11-02T08:00:00Z",
      "page": 4
    }
  ]
}
```

Trả danh sách mã truyện đang theo dõi và lịch sử mới nhất trước. Nếu chưa có dữ liệu, cả hai danh sách rỗng.

## 2. Theo dõi hoặc bỏ theo dõi

**Request:** `PUT /api/library/follow/m1`

```json
{
  "followed": true
}
```

**Response:** `200`

```json
{
  "followed": true
}
```

Gửi false để bỏ theo dõi; gọi lặp cùng trạng thái không tạo bản ghi thứ hai. Gửi chuỗi thay cho boolean: 400; truyện không công khai hoặc không tồn tại: 404.

## 3. Lưu tiến độ

**Request:** `PUT /api/library/history/m1`

```json
{
  "chapterId": "ch3",
  "page": 4
}
```

**Response:** `200`

```json
{
  "mangaId": "m1",
  "mangaTitle": "Truyện A",
  "coverUrl": "/bia/a.jpg",
  "chapterId": "ch3",
  "chapterTitle": "Chương 3",
  "readAt": "2026-11-02T08:00:00Z",
  "page": 4
}
```

Ví dụ lưu trang thứ năm. Bỏ page thì mặc định 0. Trang âm, sai kiểu hoặc vượt giới hạn trả 400; chương không thuộc truyện hoặc không công khai trả 404.

## 4. Xóa lịch sử một truyện

**Request:** `DELETE /api/library/history/m1` — không có body.

**Response:** `204` — không có body.

Chỉ xóa mục của tài khoản hiện tại; nếu không có mục tương ứng vẫn trả 204. Không xóa theo dõi.

## 5. Xem bình luận

**Request:** `GET /api/manga/m1/comments?page=1` — không có body.

**Response:** `200`

```json
{
  "total": 1,
  "pages": 1,
  "data": [
    {
      "id": "bl1",
      "parent_id": null,
      "body": "Chương này hay.",
      "created_at": "2026-11-02T08:05:00Z",
      "user_id": "u1",
      "name": "Độc giả",
      "avatar_url": null,
      "likes": 0,
      "liked": false
    }
  ]
}
```

Công khai. Mỗi trang tối đa 30 mục, mới nhất trước. Khách nhận liked=false. parent_id khác null biểu thị phản hồi; bình luận bị ẩn không trả nội dung gốc.

## 6. Gửi bình luận hoặc trả lời

**Request:** `POST /api/manga/m1/comments`

```json
{
  "body": "Mình cũng thích đoạn này.",
  "parent_id": "bl1"
}
```

**Response:** `201`

```json
{
  "id": "bl2"
}
```

Đăng nhập. Bỏ parent_id để gửi bình luận gốc. Nội dung rỗng, quá 2000 ký tự hoặc bình luận cha không thuộc cùng truyện: 400.

## 7. Sửa bình luận

**Request:** `PUT /api/comments/bl2`

```json
{
  "body": "Mình thích phần kết của chương."
}
```

**Response:** `204` — không có body.

Chỉ tác giả. Sai chủ sở hữu: 403; bình luận không tồn tại: 404; nội dung không hợp lệ: 400.

## 8. Xóa nội dung bình luận

**Request:** `DELETE /api/comments/bl2` — không có body.

**Response:** `204` — không có body.

Chỉ tác giả. Giữ hàng và quan hệ cha/con, thay nội dung bằng [Bình luận đã được xóa]. Sai chủ sở hữu: 403.

## 9. Thích hoặc bỏ thích bình luận

**Request:** `PUT /api/comments/bl1/like`

```json
{
  "liked": true
}
```

**Response:** `204` — không có body.

Gửi false để bỏ thích. liked phải là boolean; mỗi người tối đa một lượt thích cho mỗi bình luận.

## 10. Xem điểm đánh giá

**Request:** `GET /api/manga/m1/rating` — không có body.

**Response:** `200`

```json
{
  "average": 3.5,
  "count": 2,
  "mine": 0
}
```

Công khai. mine=0 khi là khách hoặc chưa chấm. Nếu chưa ai chấm, average và count đều bằng 0.

## 11. Chấm hoặc đổi điểm

**Request:** `PUT /api/manga/m1/rating`

```json
{
  "score": 5
}
```

**Response:** `200`

```json
{
  "average": 4,
  "count": 3,
  "mine": 5
}
```

Ví dụ: hai độc giả đã chấm 3 và 4; người thứ ba chấm 5 thì trung bình là 4. Chấm lại chỉ thay điểm cũ. score phải là số nguyên 1–5; số ngoài khoảng, chuỗi hoặc boolean trả 400.
