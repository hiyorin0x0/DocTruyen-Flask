# TỔNG HỢP KIỂM THỬ — NHÓM 5 (DOCTRUYEN / RAIKU)

Toàn bộ tài liệu và mã nguồn kiểm thử được phân chia **riêng theo từng thành viên** và **riêng theo từng loại test** (`Unit`, `Automation`, `Manual`, `Bug Report`):

| Thành viên | MSSV | Unit Tests (`backend/tests/nhom5/<tv>/test_unit.py`) | Automation Tests (`backend/tests/nhom5/<tv>/test_automation.py`) | Manual Test Cases (`docs/testing/nhom5/<tv>/manual_test_cases.md`) | Bug Report (`docs/testing/nhom5/<tv>/bug_report.md`) |
|---|---|---:|---:|---:|---:|
| **Phan Nguyễn Hải Đăng** | `4651050057` | **100** | **20** | **20** | **3** |
| **Phạm Văn Lâm** | `4651050139` | **50** | **30** | **20** | **4** |
| **Trần Lê Huy** | `4651050099` | **55** | **20** | **20** | **7** |
| **Lê Minh Phát** | `4651050197` | **55** | **25** | **20** | **7** |
| **Đặng Thị Thu Hiền** | `4651050075` | **45** | **30** | **25** | **3** |
| **TỔNG NHÓM 5** | | **305** *(+39 cũ)* | **125** | **105** | **24** |

## Lệnh chạy kiểm thử riêng theo từng thành viên / từng loại test
```powershell
cd backend
# Chạy toàn bộ 430 tests theo cấu trúc thành viên:
.\venv\Scripts\python.exe -m pytest tests/nhom5 -v
# Chạy riêng 1 thành viên (VD Hải Đăng):
.\venv\Scripts\python.exe -m pytest tests/nhom5/phan_nguyen_hai_dang/test_unit.py -v
.\venv\Scripts\python.exe -m pytest tests/nhom5/phan_nguyen_hai_dang/test_automation.py -v
# Chạy toàn bộ repo + đo độ phủ mã nguồn (94%):
.\venv\Scripts\python.exe -m pytest --cov=app
```
