# HỒ SƠ & HƯỚNG DẪN KIỂM THỬ — PHẠM VĂN LÂM (4651050139)

- **Phạm vi phụ trách:** Epic 2 — Khám phá, Tìm kiếm, Lọc, Trending & AI Recommender (PTPMCN-14, 15, 32 → 36)
- **Thư mục code test:** `backend/tests/nhom5/pham_van_lam/`
- **Thư mục tài liệu Manual & Bug:** `docs/testing/nhom5/pham_van_lam/`

---

## 1. Chi tiết từng loại test trong thư mục này

### A. Unit Tests (`test_unit.py`)
Kiểm thử đơn vị các hàm nghiệp vụ, model SQLAlchemy, kiểm tra biên & phân vùng tương đương:
- `TestUnitEpic2VanLam` (20 tests): [UNIT - 20 tests] Phạm Văn Lâm — Epic 2: Khám phá, Tìm kiếm, Trending & AI Recommender.
- `test_vanlam_unit_extract_json_matrix` (10 cases): [UNIT - Văn Lâm] Kiểm thử parser _extract_json_block() cho phản hồi từ LLM.
- `test_vanlam_unit_ai_fallback_semantic_matrix` (20 cases): [UNIT - Văn Lâm] Kiểm thử thuật toán chấm điểm gợi ý AI fallback với 20 truy vấn thực tế.

### B. API Integration & Automation Tests (`test_automation.py`)
Kiểm thử tự động luồng REST API, bảo mật, cô lập dữ liệu và tương tác liên module:
- `TestAutoEpic2VanLam` (15 tests): [AUTOMATION - 15 tests] Phạm Văn Lâm — Luồng Catalog, Trending, AI Recommend & Health.
- `test_vanlam_auto_trending_periods_matrix` (5 cases): [AUTOMATION - Văn Lâm] Kiểm thử tự động API /api/trending trên tất cả chu kỳ thống kê.
- `test_vanlam_auto_ai_recommend_boundary_matrix` (5 cases): [AUTOMATION - Văn Lâm] Kiểm thử biên độ dài prompt [1..500] của API /api/ai/recommend.
- `test_vanlam_auto_ai_recommend_multi_genre_matrix` (5 cases): [AUTOMATION - Văn Lâm] Kiểm thử tự động /api/ai/recommend trên 5 nhóm sở thích khác nhau.

### C. Selenium WebDriver UI Automation Tests (`test_selenium.py`)
Kiểm thử tự động mở trình duyệt **Google Chrome thật** qua **ChromeDriver** trên web Angular + Flask:
- `TestSeleniumEpic2VanLam` (6 tests): [SELENIUM UI - 6 tests] Phạm Văn Lâm — Trang chủ, Thể loại, Tìm kiếm, Trending & AI Modal.

### D. Manual Test Cases & Bug Report
- **Manual Test Cases (20 ca):** `docs/testing/nhom5/pham_van_lam/manual_test_cases.md`
- **Bug Report (4 lỗi):** `docs/testing/nhom5/pham_van_lam/bug_report.md`

---

## 2. Hướng dẫn chạy kiểm thử (Copy chạy trực tiếp)

Mở PowerShell tại thư mục `backend/`:
```powershell
cd backend

# 1. Chạy riêng Unit Tests của Phạm Văn Lâm:
.\venv\Scripts\python.exe -m pytest tests/nhom5/pham_van_lam/test_unit.py -v

# 2. Chạy riêng API Automation Tests của Phạm Văn Lâm:
.\venv\Scripts\python.exe -m pytest tests/nhom5/pham_van_lam/test_automation.py -v

# 3. Chạy Selenium Chrome (chạy ngầm nhanh - headless):
.\venv\Scripts\python.exe -m pytest tests/nhom5/pham_van_lam/test_selenium.py -v

# 4. Chạy Selenium MỞ CỬA SỔ GOOGLE CHROME THẬT để demo trước giảng viên:
$env:SELENIUM_HEADED='1'; .\venv\Scripts\python.exe -m pytest tests/nhom5/pham_van_lam/test_selenium.py -v

# 5. Chạy toàn bộ test của Phạm Văn Lâm (Unit + API + Selenium):
.\venv\Scripts\python.exe -m pytest tests/nhom5/pham_van_lam -v
```

---

## 3. Gợi ý trả lời vấn đáp khi giảng viên hỏi
- **Hỏi: Làm sao chống gian lận lượt đọc (F5 tăng view) trên Trending?** → Bảng `ReadEvent` lưu khóa duy nhất `(manga_id, chapter_id, visitor_hash, day)`. Một người đọc mở lại cùng 1 chương nhiều lần trong ngày chỉ tính 1 lượt duy nhất.
- **Hỏi: Nếu API AI online bị lỗi mạng thì web có crash không?** → Không. `_fallback_recommend()` tự động chấm điểm từ khóa tiếng Việt/Anh trên kho truyện đã xuất bản (`manga_visible()`), đảm bảo không bao giờ lộ truyện nháp.
- **Hỏi: Selenium test Modal AI chạy như thế nào?** → `test_sel12` mở Chrome thật, bấm nút AI, điền sở thích vào ô nhập, bấm Gợi ý và chờ DOM xuất hiện danh sách thẻ `/comic/...`.
