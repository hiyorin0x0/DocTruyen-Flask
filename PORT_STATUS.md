# Angular + Flask port

Cập nhật: 07/10/2026. Mã nguồn Vue vẫn giữ trong `src/` để đối chiếu; bản port chạy từ `angular-frontend/` và `backend/`.

## Các luồng đã triển khai

| Luồng Vue | Bản Angular / Flask |
| --- | --- |
| Trang chủ, hero, thẻ truyện | Có; lấy dữ liệu Manga từ SQLite |
| Header, drawer, tìm kiếm desktop/mobile | Có; tìm kiếm và gợi ý, thanh tìm kiếm mobile; navbar dưới có 4 mục, đã bỏ Search |
| Thể loại, chi tiết, danh sách chương | Có; lọc thể loại, trạng thái, sắp xếp tên/số chương, phân trang và lọc tên/số chương |
| Reader | Cuộn dọc, một/hai trang, hướng đọc, độ rộng/sáng, zoom 50–200%, phím và vuốt, chọn chương/trang, toàn màn hình, tự cuộn, đọc tiếp |
| Yêu thích / lịch sử | Khách lưu trên thiết bị; tài khoản lưu API, hàng đợi đồng bộ khi kết nối lại, tách dữ liệu từng tài khoản |
| Tải chương | IndexedDB, tải từng/nhiều chương, tạm dừng và tải tiếp; chỉ đưa vào thư viện khi đủ ảnh |
| Đọc offline | `offline=1` mở ảnh Blob đã tải trực tiếp; chỉ liệt kê chương đã tải trong dropdown. Production có service worker cache shell |
| Tài khoản | Đăng ký, JWT login/me/logout, sửa hồ sơ/ngày sinh/giới tính/avatar URL, đổi mật khẩu |
| Quên mật khẩu | Đã tắt theo yêu cầu hiện tại; ẩn liên kết và chặn cả API gửi email/reset |
| Google / X | Đã tắt theo yêu cầu hiện tại; ẩn các nút và chặn start/callback/exchange |
| Bình luận / đánh giá | Bình luận, trả lời, sửa/xóa của chính mình, like, phân trang, đánh giá 1–5 |
| Thông báo | Chương mới của truyện theo dõi, trạng thái đã đọc, bật/tắt |
| Trending | Lượt đọc thực theo ngày/tuần/tháng/toàn bộ, tránh đếm lặp cùng chương/khách trong ngày |
| Cài đặt / About / kiểm tra mạng | Có; lưu theo tài khoản, thư viện offline, kết nối API + DB |
| CMS / quản trị thư viện | Thêm/sửa truyện và chương, upload ảnh server, sắp xếp trang, nháp/xuất bản, thùng rác/khôi phục, phân quyền admin/editor, kiểm duyệt bình luận và nhật ký; xem `CMS_GUIDE.md` |
| Ngôn ngữ | Có bộ từ điển gốc vi/en/ja/zh và bản dịch bổ sung; 177 nhãn tĩnh giao diện được kiểm tra cho en/ja/zh, tên truyện và nội dung do thư viện cung cấp giữ nguyên ngôn ngữ nguồn |

Theo yêu cầu, raiku-pgs/crawler và phần native Capacitor không nằm trong bản web Angular. Không tuyên bố độ giống hình ảnh >95% khi chưa có phép đo đối chiếu toàn bộ các màn hình.

## Chạy local

Từ thư mục gốc (PowerShell), nâng cấp bổ sung bảng và build:

```powershell
backend\venv\Scripts\python.exe backend\upgrade_features.py
npm --prefix angular-frontend run build
```

Chạy Flask từ `backend/`:

```powershell
.\venv\Scripts\python.exe run.py
```

Mở `http://127.0.0.1:5000`. Flask phục vụ cả Angular build và `/api`. Database hiện có được giữ nguyên. `upgrade_features.py` bổ sung bảng mới, không seed/reset tài khoản. Không chạy script reset Admin trên dữ liệu đang dùng.

Development Angular: `npm --prefix angular-frontend start`; proxy `/api` trỏ về Flask 5000. Service worker chỉ đăng ký trong build production.

## OAuth và email

Theo yêu cầu mới, `OAUTH_ENABLED=false` và `PASSWORD_RESET_ENABLED=false` trong `backend/.env` và file mẫu. Dù có khóa dịch vụ, các endpoint tương ứng vẫn trả 404 khi cờ tắt; endpoint capabilities trả danh sách provider rỗng và `password_reset=false`. Frontend không đổi ticket OAuth khi provider tắt; các URL OAuth/quên mật khẩu/reset chuyển về tài khoản. Đăng ký/login email + mật khẩu và đổi mật khẩu trong tài khoản vẫn hoạt động. Không gọi dịch vụ OAuth/SMTP thật trong lần này.

Các bước dưới đây chỉ dùng khi muốn bật lại: đặt cờ tương ứng thành `true`, bổ sung cấu hình dịch vụ và khởi động lại Flask.

Sao chép `backend/.env.port.example` thành `backend/.env` nếu chưa có, hoặc thêm các biến thiếu vào file hiện có. Khi dùng Flask phục vụ cả frontend, đặt `FRONTEND_URL` và `OAUTH_BASE_URL` cùng origin (ví dụ `http://127.0.0.1:5000`).

Đăng ký callback chính xác trong provider:

- Google: `/api/auth/oauth/google/callback`
- X: `/api/auth/oauth/twitter/callback`

Luồng triển khai theo tài liệu [Google OAuth](https://developers.google.com/identity/protocols/oauth2/web-server) và [X OAuth](https://docs.x.com/fundamentals/authentication/oauth-2-0/authorization-code). Khóa provider chỉ dùng ở Flask. Chưa chạy xác thực thật với provider hoặc gửi email thật trong lần port này; kiểm thử dùng provider/SMTP giả lập.

## Dữ liệu và giới hạn kiểm chứng

Thư viện công khai có metadata của 8 truyện demo, 18 chương và 90 trang mẫu. Ngoài ra có một truyện kiểm thử CMS (1 chương, 3 trang upload) đang nằm trong thùng rác; 4 ảnh upload gồm bìa và trang vẫn được giữ trên server. Các URL ảnh chương seed Unsplash đã được thay bằng 5 ảnh demo SVG local, có ghi rõ đây là nội dung kiểm thử. Script `backend/repair_demo_pages.py` sao lưu database trước khi sửa, chỉ thay đúng các URL seed đã biết và giữ nguyên nội dung tự nhập. Ảnh bìa vẫn là ảnh minh họa bên ngoài. Nguồn ảnh bên ngoài cần cho phép CORS để lưu offline; ảnh nhập local không phụ thuộc nguồn ngoài.

Offline shell yêu cầu mở build production online trước ít nhất một lần, HTTPS hoặc localhost. Xóa dữ liệu trình duyệt sẽ mất bản tải. Đã kiểm chứng bằng trình duyệt: tải đủ 5 trang, dừng Flask, reload ứng dụng tại `/offline`, mở chương và xác nhận hai ảnh Blob có `naturalWidth > 0`, giữ trang 3/5. Đây là kiểm tra khi máy chủ ứng dụng không khả dụng; không phải phép đo trên mọi trình duyệt hoặc mọi trạng thái mạng. Flask đã được khởi động lại sau kiểm tra.

## Kiểm tra

```powershell
# Từ backend/
.\venv\Scripts\python.exe -m unittest discover -s tests -v
# Từ thư mục gốc
npm --prefix angular-frontend test -- --watch=false
npm --prefix angular-frontend run build
```

Backend: quyền sở hữu, cô lập thư viện, lưu trang, cài đặt, thông báo, lượt đọc, SMTP/reset token, OAuth state/ticket. Angular: phối hợp tải manga/chương, đọc từ offline, cô lập thư viện, hàng đợi lỗi, thứ tự lưu cài đặt. UI thực tế đã xác nhận chế độ hai trang và đọc tiếp đúng trang 3/5.

Kết quả kiểm tra hiện tại: 21 test backend, 15 test Angular đều pass; 177 nhãn tĩnh giao diện được kiểm tra cho ba ngôn ngữ; production build thành công (499.29 kB), module tài khoản tải riêng (19.86 kB), CMS tải riêng (41.71 kB), offline shell chứa 33 asset. Test CMS kiểm tra phân quyền, nháp/xuất bản, thùng rác, kiểm duyệt, ảnh upload, ID/thứ tự trang và xung đột phiên bản. Test mới xác nhận tắt OAuth/SMTP ngay cả khi có credentials, không gọi dịch vụ ngoài; frontend chờ capabilities trước khi đổi ticket. Trình duyệt xác nhận hiện/ẩn mật khẩu và URL quên mật khẩu chuyển về `/account`. Các kiểm tra login Admin, lọc/sắp xếp, đọc tiếp/offline trước đó vẫn được ghi nhận ở trên.

Ảnh bằng chứng: `angular-frontend/verification/offline-reader-final.png` (cuộn dọc trên bản build cuối; cả 5 ảnh Blob đã tải, giữ trang 3/5 khi Flask dừng), `angular-frontend/verification/offline-reader.png` (hai trang) và `angular-frontend/verification/search-mobile.png`.

## Nhập nội dung thật

Tạo manifest theo `backend/content.example.json`. Mỗi manga/chapter có id ổn định; chạy lại cập nhật theo id, giữ các truyện/chương không có trong manifest và dữ liệu tài khoản. URL ảnh hỗ trợ HTTP(S), đường dẫn cùng origin, hoặc `{ "file": "images/page.jpg" }` tính từ thư mục manifest. File local được sao chép vào `backend/instance/media/`, phục vụ tại `/media/`, không dùng crawler.

```powershell
# Từ backend/
.\venv\Scripts\python.exe import_content.py C:\path\to\library.json
```

Manifest được kiểm tra; nếu dữ liệu chương không hợp lệ thì thay đổi DB được rollback. Trước khi nhập vào DB đang dùng, sao lưu `backend/instance/app.db`.

Với SMTP cổng 465 dùng `SMTP_SSL=true`, `SMTP_TLS=false`; STARTTLS cổng 587 dùng `SMTP_SSL=false`, `SMTP_TLS=true`.

```powershell
npm --prefix angular-frontend run check:i18n
```

## Phần phụ thuộc môi trường

OAuth/email đã tắt; hosting/domain và cấu hình dịch vụ ngoài được hoãn theo yêu cầu. Theo yêu cầu mới, đã triển khai CMS để thêm nội dung thật trực tiếp qua giao diện; thư viện hiện tại vẫn là dữ liệu demo. Công cụ import manifest được giữ cho nhập hàng loạt. Các test OAuth/SMTP dùng mô phỏng dịch vụ bên ngoài, không chứng minh cấu hình nhà cung cấp thực tế đã hoạt động. Native Capacitor và crawler không thuộc bản Angular web theo phạm vi port.

## Đối chiếu giao diện và responsive lần này

Đã chạy Vue gốc ở cổng 9000 để đối chiếu trang đăng nhập, sau đó dừng server đối chiếu. Bản Angular sửa khung 450px, nền `girl.png` mờ/cyan, ô nhập có gạch dưới, nút mắt hiện/ẩn mật khẩu và toolbar quay lại riêng trên mobile. Nút đăng nhập giữ màu Sakura theo thiết kế yêu cầu. Các nút dịch vụ ngoài bị ẩn theo yêu cầu mới. Mobile tài khoản ẩn header/navbar chính giống trang auth Vue; navbar ở các trang chính vẫn có 4 mục, không có Search.

Đã bổ sung font Latin Extended cho ký tự tiếng Việt; service worker cache ảnh trang trí và dùng hash toàn bộ asset để cập nhật được cả bản dịch/asset khi nội dung thay đổi. Đã đăng nhập lại Admin thành công trên build cuối khi OAuth/reset email tắt; tài khoản và cài đặt tiếng Việt được khôi phục trong phiên kiểm tra.

Kiểm tra bằng Chromium trong trình duyệt Codex: 11 trang (home, genre, search, trending, detail, follow, history, offline, settings, account, about), tại 320px, 390px và 1280px. Không phát hiện body tràn ngang trong 33 lượt; log console cuối đợt không có lỗi. Báo cáo ở `angular-frontend/verification/responsive-audit.json`, ảnh ở `*-390.png` và `*-desktop.png` cùng thư mục. Đã xem ảnh chi tiết/cài đặt/tài khoản mobile và tài khoản desktop. Đây là kiểm tra viewport giả lập, không phải kiểm tra thiết bị Android/iOS thật hay mọi trình duyệt.

Ảnh Vue tham chiếu: `vue-login-desktop.png`. Vue home thiếu plugin nguồn nên không thể so sánh ảnh dữ liệu home/detail/reader đầy đủ bằng bản chạy gốc hiện tại; mã nguồn các component vẫn được giữ để đối chiếu. Chưa có phép đo chứng minh độ giống >95% trên toàn bộ màn hình.

## CMS cho nội dung trên server

Trang `/admin` sử dụng tài khoản có vai trò admin/editor; API kiểm tra quyền từ DB cho mỗi request. Hướng dẫn sử dụng, nâng cấp, cấp quyền và sao lưu ở [CMS_GUIDE.md](CMS_GUIDE.md). Upload mới được kiểm tra và chuyển WebP, lưu tại `backend/instance/media/`. Không dùng crawler. Ảnh file được phục vụ công khai; bản nháp chỉ ẩn metadata/chương khỏi API độc giả.

Đã kiểm tra qua giao diện luồng tạo truyện, upload ảnh bìa và ba trang, đổi thứ tự, lưu, xuất bản, đọc đủ ba ảnh local, đưa vào thùng rác và khôi phục. Truyện kiểm thử đã đưa lại vào thùng rác. CMS được kiểm tra tại 320px, 390px và desktop, không thấy body tràn ngang. Ảnh: `cms-dashboard-desktop.png`, `cms-dashboard-mobile.png`, `cms-editor-mobile.png`, `cms-editor-320.png`, `cms-reader-local.png` trong thư mục verification.
