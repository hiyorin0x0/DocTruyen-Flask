# HƯỚNG DẪN CHẠY TOÀN BỘ HỆ THỐNG KIỂM THỬ — NHÓM 5 (DOCTRUYEN / RAIKU)

## 1. Cấu trúc thư mục kiểm thử (tách riêng theo thành viên & loại test)
```text
backend/tests/nhom5/
├── conftest.py                  # Fixture dùng chung (SQLite in-memory & Selenium ChromeDriver live server)
├── phan_nguyen_hai_dang/        # Epic 1: 100 Unit | 20 API Auto | 6 Selenium Chrome | README.md
├── pham_van_lam/                # Epic 2:  50 Unit | 30 API Auto | 6 Selenium Chrome | README.md
├── tran_le_huy/                 # Epic 3:  55 Unit | 20 API Auto | 6 Selenium Chrome | README.md
├── le_minh_phat/                # Epic 4:  55 Unit | 25 API Auto | 6 Selenium Chrome | README.md
└── dang_thi_thu_hien/           # Epic 5:  45 Unit | 30 API Auto | 6 Selenium Chrome | README.md
```

Tài liệu **Manual Test Cases (105 ca)** và **Bug Report (24 lỗi)** tương ứng nằm tại `docs/testing/nhom5/<thanh_vien>/` kèm file Excel tổng hợp `docs/testing/nhom5/BAO_CAO_KIEM_THU_NHOM_5.xlsx`.

## 2. Cài đặt môi trường lần đầu
```powershell
cd backend
.\venv\Scripts\pip.exe install -r requirements.txt
```
*(Yêu cầu máy có cài Google Chrome; Selenium 4 tự động tải và khớp ChromeDriver tương ứng.)*

## 3. Các lệnh chạy kiểm thử nhanh
```powershell
cd backend

# Chạy toàn bộ 305 Unit Tests:
.\venv\Scripts\python.exe -m pytest tests/nhom5 -m unit -v

# Chạy toàn bộ 125 API Automation Tests:
.\venv\Scripts\python.exe -m pytest tests/nhom5 -m "automation and not selenium" -v

# Chạy toàn bộ 30 Selenium Web UI Tests (mở cửa sổ Google Chrome thật cho GV xem):
.\venv\Scripts\python.exe run_selenium_chrome.py

# Chạy toàn bộ Unit + API + đo độ phủ mã nguồn (94%):
.\venv\Scripts\python.exe -m pytest -m "not selenium" --cov=app --cov-report=term-missing
```
