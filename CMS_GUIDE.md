# Quản trị thư viện truyện Raiku

Cập nhật 07/10/2026. Bản Angular/Flask có CMS tại `http://127.0.0.1:5000/admin`. Truyện mới được tạo trong SQLite; ảnh bìa và trang truyện được upload vào server, không dùng crawler. Đăng nhập tài khoản quản trị hiện có rồi vào **Quản trị** từ menu hoặc trang tài khoản.

## Thêm và xuất bản truyện

1. Vào **Truyện & chương**, nhập tên truyện mới và chọn **Thêm truyện**. Truyện được tạo ở trạng thái nháp.
2. Upload ảnh bìa, điền tác giả, thể loại (phân cách bằng dấu phẩy), trạng thái và mô tả. Chọn **Lưu thay đổi**.
3. Nhập số chương và tên chương, chọn **Thêm chương**. Mỗi truyện không được có hai chương cùng số.
4. Chọn chương, upload nhiều ảnh trang. Tên file được sắp theo thứ tự số: `page-1`, `page-2`, `page-10`. Có thể di chuyển lên/xuống hoặc bỏ trang trước khi lưu.
5. **Lưu chương**, kiểm tra thứ tự, rồi **Xuất bản chương**. Chương cần ít nhất một trang.
6. **Xuất bản truyện** khi đã có ảnh bìa và ít nhất một chương đã xuất bản. Dùng **Xem truyện** để kiểm tra giao diện độc giả.

Upload ảnh và lưu chương là hai thao tác riêng: ảnh upload xong nằm trên server, nhưng danh sách trang chỉ được gắn vào chương sau khi lưu. Nếu một đợt upload lỗi, các đợt thành công vẫn được giữ trong form để lưu hoặc tiếp tục.

## Sửa, ẩn và khôi phục

Chọn truyện/chương để chỉnh thông tin hoặc trang ảnh. Chuyển về nháp sẽ ẩn khỏi API nội dung công khai. **Đưa vào thùng rác** là thao tác có thể khôi phục, giữ dữ liệu và ảnh; lọc **Thùng rác** để khôi phục truyện. Không có thao tác xóa vĩnh viễn trong CMS này.

Giao diện cảnh báo khi rời form chưa lưu. API kiểm tra phiên bản khi lưu, trả lỗi 409 nếu người khác đã sửa cùng truyện/chương; form giữ thay đổi của bạn để xem lại trước khi tải dữ liệu mới. Việc sắp xếp lại trang giữ ID của các trang đang có.

## Vai trò và kiểm duyệt

| Vai trò | Quyền |
| --- | --- |
| Độc giả | Dùng website đọc truyện; không truy cập CMS |
| Biên tập viên (`editor`) | Quản lý truyện/chương, upload ảnh, xem tổng quan và ẩn/khôi phục bình luận |
| Quản trị viên (`admin`) | Các quyền biên tập, quản lý vai trò tài khoản, xem nhật ký thay đổi |

Vai trò được kiểm tra từ database ở mỗi yêu cầu API. Thu hồi quyền có hiệu lực với cả token đang dùng. Quản trị viên không thể tự hạ quyền mình trong giao diện. Bình luận bị ẩn được thay bằng thông báo cho độc giả; nội dung gốc vẫn có trong quản trị và có thể khôi phục.

## Cài đặt và cấp quyền tài khoản hiện có

Từ thư mục gốc, dùng môi trường Python của dự án:

```powershell
backend\venv\Scripts\python.exe -m pip install -r backend\requirements.txt
backend\venv\Scripts\python.exe backend\upgrade_features.py
backend\venv\Scripts\python.exe backend\manage_staff.py admin@raiku.com admin
npm --prefix angular-frontend run build
```

Thay email bằng tài khoản đã đăng ký, hoặc dùng vai trò `editor`/`reader`. `manage_staff.py` không đổi mật khẩu. Không chạy `create_admin.py` trên tài khoản đang sử dụng vì script cũ có thể đặt lại mật khẩu.

Khởi động Flask từ `backend/` bằng `.\venv\Scripts\python.exe run.py`. Flask phục vụ Angular build, API và ảnh upload. `upgrade_features.py` bổ sung bảng CMS và chỉ mục số chương duy nhất vào database hiện có. Nếu dữ liệu tự nhập trước đây có chương trùng số trong cùng truyện, cần sửa các số trùng trước khi nâng cấp.

## Ảnh và lưu trữ

CMS nhận JPEG, PNG, WebP, GIF, AVIF, tối đa 20 MB/file và 100 file/yêu cầu; giới hạn toàn bộ request là 128 MB. Giao diện gửi tối đa 10 file mỗi đợt. Server kiểm tra nội dung ảnh, giới hạn 40 triệu pixel, xử lý hướng EXIF và chuyển thành WebP với tên ngẫu nhiên. Ảnh động chỉ lấy khung đầu tiên. SVG hoặc file giả ảnh bị từ chối.

- Database: `backend/instance/app.db`.
- Ảnh CMS: `backend/instance/media/`, phục vụ tại `/media/<tên-file>`.
- Bản sao DB trước khi thêm CMS: `backend/instance/app-before-cms-20261007-100125.db`.

Sao lưu cả database và thư mục media. Khi cần bản sao nhất quán, tạm dừng các thao tác ghi/upload trong lúc sao lưu. Ảnh được giữ khi bỏ trang, thay ảnh bìa hoặc đưa truyện vào thùng rác; hiện chưa có công cụ dọn file không còn sử dụng. URL file ảnh là công khai, kể cả ảnh của bản nháp; trạng thái nháp chỉ kiểm soát việc công bố metadata và chương qua API, không phải lưu trữ ảnh riêng tư.

CMS mới yêu cầu upload ảnh lên server. Ảnh bìa bên ngoài trong dữ liệu demo cũ vẫn được giữ khi chưa thay thế. Công cụ manifest `backend/import_content.py` dành cho quản trị vận hành vẫn hỗ trợ URL hoặc file local; không phải crawler và không nằm trong luồng upload của CMS.

## Kiểm chứng và trạng thái dữ liệu

Đã chạy 21 test backend, 15 test Angular; production build thành công, initial bundle 499.29 kB, CMS tải riêng 41.71 kB, offline shell 33 asset. Test bao phủ phân quyền, nháp/xuất bản/thùng rác, kiểm duyệt, kiểm tra ảnh, thứ tự trang, ID trang và xung đột phiên bản.

Đã thao tác qua giao diện: tạo truyện nháp, upload bìa và ba trang local, đổi thứ tự, lưu/xuất bản, mở reader thấy đủ ba ảnh trên server, đưa vào thùng rác rồi khôi phục. Truyện kiểm thử `[Kiểm thử CMS] Ảnh mẫu trên server` đã được đưa lại vào thùng rác, có thể khôi phục. Bốn ảnh kiểm thử vẫn được giữ trên server.

Thư viện công khai còn 8 truyện demo, 18 chương và 90 trang mẫu local. Đây chưa phải nội dung truyện thật tương ứng với các tên truyện. Bạn có thể thêm nội dung thật qua CMS và đưa các truyện demo vào thùng rác.

Đã kiểm tra giao diện CMS bằng Chromium tại 320px, 390px và desktop; không thấy body tràn ngang ở các màn hình đã kiểm tra. Ảnh bằng chứng nằm trong `angular-frontend/verification/cms-*.png`. Đây chưa phải kiểm tra thiết bị thật, mọi trình duyệt hoặc triển khai production.

Google/X và quên mật khẩu qua email vẫn tắt theo yêu cầu trước. Hosting/domain và cấu hình dịch vụ ngoài chưa được thực hiện.
