# MANUAL TEST CASES — PHẠM VĂN LÂM (4651050139)
- **Vai trò / Phạm vi:** Dev / Tester — Epic 2 (Khám phá, Tìm kiếm, Lọc, Trending & AI)
- **Tổng số ca kiểm thử thủ công:** **20** (PASS: 20/20 — 100%)

| Mã TC | Mã Jira | Tên ca kiểm thử | Điều kiện & Dữ liệu | Các bước thực hiện | Kết quả mong đợi | Thực tế | Trạng thái |
|---|---|---|---|---|---|---|---|
| **TC-VL-01** | `PTPMCN-32` | Hiển thị Trang chủ gồm Hero Banner, Hot trong ngày, Mới cập nhật | DB đã seed 8 truyện có ảnh bìa chính thức | 1. Mở đường dẫn / | Hiển thị đầy đủ Hero Banner, Hot trong ngày, Mới cập nhật kèm ảnh bìa sắc nét | Đúng mong đợi | **PASS** |
| **TC-VL-02** | `PTPMCN-32` | Click vào truyện ở mục 'Hot trong ngày' ngay lần đầu | Đang ở Trang chủ / | 1. Click trực tiếp vào 1 thẻ truyện trong mục Hot trong ngày | Điều hướng thẳng tới trang /comic/:id ngay lần bấm đầu tiên | Đúng mong đợi | **PASS** |
| **TC-VL-03** | `PTPMCN-14` | Trang chủ & Catalog không hiển thị truyện nháp/lưu trữ | DB có 1 truyện draft và 1 truyện archived | 1. Mở Trang chủ và trang /genre | Chỉ hiển thị các truyện đã xuất bản (published=True, archived=False) | Đúng mong đợi | **PASS** |
| **TC-VL-04** | `PTPMCN-14` | Duyệt truyện theo thể loại Action | Mở trang /genre | 1. Chọn tag thể loại 'Action' | Chỉ hiển thị các truyện thuộc thể loại Action | Đúng mong đợi | **PASS** |
| **TC-VL-05** | `PTPMCN-14` | Duyệt truyện theo thể loại Fantasy / Adventure | Mở trang /genre | 1. Chọn tag thể loại 'Fantasy' | Cập nhật danh sách khớp thể loại Fantasy (vd: Frieren, One Piece) | Đúng mong đợi | **PASS** |
| **TC-VL-06** | `PTPMCN-15` | Tìm kiếm theo từ khóa chính xác tên truyện | Mở thanh tìm kiếm trên Header | 1. Nhập 'Frieren' → nhấn Enter | Trang /search trả về đúng bộ Frieren | Đúng mong đợi | **PASS** |
| **TC-VL-07** | `PTPMCN-15` | Tìm kiếm không phân biệt chữ hoa / chữ thường | Mở thanh tìm kiếm | 1. Nhập 'SOLO LEVELING' hoặc 'solo' | Trả về đúng bộ Solo Leveling | Đúng mong đợi | **PASS** |
| **TC-VL-08** | `PTPMCN-15` | Tìm kiếm từ khóa không có kết quả | Nhập 'xyz_khong_ton_tai_999' | 1. Nhập từ khóa lạ → Enter | Hiển thị trạng thái rỗng thân thiện 'Không tìm thấy truyện phù hợp' | Đúng mong đợi | **PASS** |
| **TC-VL-09** | `PTPMCN-33` | Gợi ý tìm kiếm tự động (Autocomplete) khi gõ 2–3 ký tự | Đang ở bất kỳ trang nào | 1. Nhấn vào ô tìm kiếm<br>2. Gõ 'One' hoặc 'Spy' | Dropdown hiện tức thì ảnh bìa, tên truyện, chương mới nhất | Đúng mong đợi | **PASS** |
| **TC-VL-10** | `PTPMCN-33` | Click vào mục gợi ý Autocomplete | Dropdown gợi ý đang mở | 1. Click vào 1 truyện trong danh sách gợi ý | Đóng dropdown và mở thẳng trang chi tiết /comic/:id | Đúng mong đợi | **PASS** |
| **TC-VL-11** | `PTPMCN-34` | Lọc kết hợp Thể loại + Trạng thái (Ongoing/Completed) | Mở trang /genre hoặc /search | 1. Chọn thể loại Action<br>2. Chọn trạng thái Completed | Chỉ hiển thị truyện thỏa đồng thời cả 2 điều kiện | Đúng mong đợi | **PASS** |
| **TC-VL-12** | `PTPMCN-34` | Xóa nhanh bộ lọc về mặc định | Đang áp dụng nhiều bộ lọc | 1. Bấm đặt lại / chọn 'Tất cả' | Danh sách khôi phục toàn bộ truyện đã xuất bản | Đúng mong đợi | **PASS** |
| **TC-VL-13** | `PTPMCN-35` | Sắp xếp danh sách theo Mới cập nhật | Mở trang /genre | 1. Chọn sắp xếp 'Mới cập nhật' | Truyện có updated_at mới nhất xếp lên đầu | Đúng mong đợi | **PASS** |
| **TC-VL-14** | `PTPMCN-35` | Sắp xếp danh sách theo Tên A → Z | Mở trang /genre | 1. Chọn sắp xếp 'A - Z' | Danh sách sắp xếp đúng theo bảng chữ cái | Đúng mong đợi | **PASS** |
| **TC-VL-15** | `PTPMCN-36` | Lưu và hiển thị lịch sử tìm kiếm gần đây | Đã tìm 'Frieren' và 'Chainsaw' | 1. Focus lại vào ô tìm kiếm khi đang trống | Hiển thị danh sách từ khóa vừa tìm gần đây | Đúng mong đợi | **PASS** |
| **TC-VL-16** | `PTPMCN-36` | Xóa từng từ khóa khỏi lịch sử tìm kiếm | Có ít nhất 2 từ khóa trong lịch sử tìm kiếm | 1. Bấm nút X cạnh 1 từ khóa | Từ khóa đó bị xóa ngay lập tức và không hiện lại sau khi reload | Đúng mong đợi | **PASS** |
| **TC-VL-17** | `PTPMCN-32` | Bảng xếp hạng Trending theo Ngày / Tuần / Tháng | Có dữ liệu lượt đọc ReadEvent | 1. Mở /trending<br>2. Lần lượt chuyển tab Ngày, Tuần, Tháng | Danh sách xếp hạng cập nhật đúng theo lượt đọc từng chu kỳ | Đúng mong đợi | **PASS** |
| **TC-VL-18** | `PTPMCN-32` | Chống tính trùng lượt đọc trong ngày cho Trending | 1 tài khoản mở lại cùng 1 chương 5 lần liên tiếp | 1. Mở chương 1 nhiều lần<br>2. Kiểm tra lượt xem trên /trending?period=day | Chỉ ghi nhận 1 lượt đọc duy nhất cho tài khoản đó trong ngày | Đúng mong đợi | **PASS** |
| **TC-VL-19** | `Nâng cao` | Mở Modal AI Gợi ý truyện và nhận đề xuất phù hợp | Đang ở Trang chủ | 1. Bấm nút pill AI trên Header/Sidebar<br>2. Nhập 'truyện hành động kịch tính' → Gợi ý | Trả về tối đa 3 truyện khớp kèm lý do tiếng Việt, click mở thẳng trang truyện | Đúng mong đợi | **PASS** |
| **TC-VL-20** | `Nâng cao` | AI Gợi ý xử lý an toàn khi nhập rỗng hoặc quá 500 ký tự | Modal AI đang mở | 1. Thử bấm Gợi ý khi ô trống<br>2. Thử gửi > 500 ký tự | Chặn gửi hoặc báo lỗi nhẹ nhàng, không bị treo giao diện | Đúng mong đợi | **PASS** |
