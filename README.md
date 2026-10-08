# DocTruyen

Website đọc truyện tranh với **Angular + Flask + SQLite**. Có trang quản trị để thêm/sửa truyện, chương và upload ảnh lên server.

## Cài đặt (Windows)

### 1. Chuẩn bị

- Cài [Python 3.11 (64-bit)](https://www.python.org/downloads/release/python-3119/), chọn **Add Python to PATH** và Python Launcher.
- Cài [Node.js 24.x](https://nodejs.org/en/download), kèm npm.
- Tải và giải nén mã nguồn dự án.

Mở PowerShell trong thư mục dự án — nơi có hai thư mục `backend` và `angular-frontend`. Các lệnh dưới đây chạy tại đây, trừ bước chạy server.

### 2. Cài thư viện

```powershell
npm.cmd install -g pnpm@12.8.1
py -3.11 -m venv backend\venv
.\backend\venv\Scripts\python.exe -m pip install -r backend\requirements.lock.txt
pnpm.cmd --dir angular-frontend install --frozen-lockfile
```

### 3. Tạo cấu hình và database

```powershell
if (-not (Test-Path backend\.env)) {
    Copy-Item backend\.env.port.example backend\.env
}
.\backend\venv\Scripts\python.exe backend\upgrade_features.py
```

Cấu hình mặc định dùng SQLite, không cần cài database server. Google/X và gửi email đang tắt. File mẫu dùng khóa cho local; khi triển khai hosting, thay `SECRET_KEY` và `JWT_SECRET_KEY` trong `backend/.env` bằng hai khóa ngẫu nhiên riêng.

### 4. Build và chạy

```powershell
pnpm.cmd --dir angular-frontend run build
cd backend
.\venv\Scripts\python.exe run.py
```

Giữ terminal mở và truy cập **[http://127.0.0.1:5000](http://127.0.0.1:5000)**. Dừng server bằng `Ctrl+C`. Những lần chạy sau chỉ cần chạy lại hai lệnh cuối từ thư mục gốc. Đây là cách chạy local; Flask hiện dùng chế độ debug.

## Tạo tài khoản quản trị

1. Trên website, vào **Tài khoản** và đăng ký.
2. Mở PowerShell thứ hai trong thư mục gốc dự án, chạy lệnh sau với email vừa đăng ký:

   ```powershell
   .\backend\venv\Scripts\python.exe backend\manage_staff.py admin@example.com admin
   ```

3. Đăng xuất/đăng nhập lại rồi mở **[Trang quản trị](http://127.0.0.1:5000/admin)** để thêm truyện.

Database mới không có truyện hoặc tài khoản mặc định. Không cần chạy `seed.py` hay `create_admin.py`. Xem [hướng dẫn quản trị](CMS_GUIDE.md) để upload và xuất bản truyện.

## Chuyển dữ liệu từ máy khác

Dừng server trước khi sao lưu. Chuyển cả `backend/instance/app.db` và thư mục `backend/instance/media/` để giữ tài khoản, truyện và ảnh. Các file này không nằm trong Git. Tạo lại venv và cài dependencies trên máy mới; không copy `venv` hoặc `node_modules`.

## Lỗi thường gặp

- **Không tìm thấy `py`/`node`:** kiểm tra cài đặt và mở lại PowerShell. Nếu `python --version` là 3.11, có thể thay `py -3.11` bằng `python`.
- **Trang chủ 404:** chạy lại lệnh build Angular ở bước 4.
- **Không vào được quản trị:** kiểm tra email được cấp quyền và đăng nhập lại.
- **Ảnh upload 404 sau khi chuyển máy:** kiểm tra đã chuyển đủ thư mục `media`.
- **Cổng 5000 đang dùng:** dừng server cũ trước khi chạy.
