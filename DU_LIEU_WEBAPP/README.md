# WEBAPP HÓA HỌC 11 – CHƯƠNG 4: HYDROCARBON

**Bản tích hợp 5 trò chơi + 5 đề luyện tập từ 5 tệp Word.**

## Khởi chạy ngoại tuyến

1. Giải nén ZIP, mở `index.html` ở thư mục chính (nằm ngoài `DU_LIEU_WEBAPP`) bằng Chrome/Edge trên máy tính.
2. Chọn mục **Đề thi**, chọn một trong 5 đề ôn tập.
3. Nhập **họ tên học sinh** và **lớp**, chọn **Bắt đầu làm bài**.
4. Thời gian mỗi đề 50 phút. Bài làm tự lưu trong trình duyệt. Có thể chuyển câu, sửa đáp án trước khi nộp.
5. Bấm **Nộp bài & chấm điểm**. Học sinh sẽ xem điểm thang 10, toàn bộ câu hỏi, các đáp án đúng và lời giải gốc.
6. Khi xem đề hoặc giải thích trên điện thoại, **chạm vào hình để phóng to**.

## Cấu trúc 5 đề

- Alkane: lần 1, lần 2, lần 3.
- Hydrocarbon không no – Arene: lần 1, lần 2.
- Mỗi đề: **18 câu trắc nghiệm A–D + 4 câu Đúng/Sai (mỗi câu 4 ý) + 6 câu trả lời ngắn**.
- Tổng 5 đề: **90 câu A–D + 80 ý Đúng/Sai + 30 câu trả lời ngắn**.
- **Thời gian: 50 phút/đề** theo các tệp Word nguồn.

## Chấm điểm

- Phần I: 0,25 điểm/câu đúng (18 × 0,25 = 4,5).
- Phần II: 1 ý đúng: 0,1 điểm; 2 ý đúng: 0,25; 3 ý đúng: 0,5; cả 4 ý đúng: 1,0 điểm cho mỗi nhóm (4 điểm tối đa).
- Phần III: 0,25 điểm/câu đúng (6 × 0,25 = 1,5).
- Tối đa 10 điểm/đề. Điểm cho bài có câu đang thẩm định được **quy đổi từ các câu hợp lệ** để học sinh không bị thiệt.
- Với câu trả lời số, chấp nhận dấu phẩy/dấu chấm thập phân theo độ chính xác của đáp án nguồn.
- Đề và lời giải được **hiển thị nguyên bản dưới dạng hình** vì các tệp Word có công thức và cấu trúc hóa học nhúng dạng WMF/OLE không thể rút ra đầy đủ bằng văn bản.

## Bảo đảm minh bạch về nguồn

Một số câu trong tệp Word chứa lỗi hoặc đáp án chưa nhất quán. Có **3 câu được đánh dấu chờ thẩm định**, vẫn xuất hiện trong bài tập nhưng **không tính điểm**. Xem `NGAN_HANG_CAU_HOI_5_DE_H11.xlsx`, sheet **Câu cần thẩm định**.

## Lưu kết quả

- **Ngoại tuyến:** trình duyệt lưu tên, lớp, bài làm đang dở và lịch sử chấm điểm trên thiết bị đang dùng. Không đồng bộ sang thiết bị khác.
- **Tập trung:** cần chạy `server.py`, có cơ sở dữ liệu SQLite. Chỉ kết quả mà học sinh đồng ý đồng bộ trong hồ sơ mới được gửi lên máy chủ.
- Không đăng tải cơ sở dữ liệu chứa tên/lớp học sinh lên nơi công khai.
- Máy chủ này phục vụ **tự học và ôn tập**, chưa có cơ chế chống gian lận cho thi chính thức.

## Chạy máy chủ nội bộ (cần Python 3.10+)

Trên Windows PowerShell, tại thư mục chính sau khi giải nén (chứa `index.html`):

```powershell
$env:HYDRO_ADMIN_TOKEN = "<một mã mạnh do giáo viên tự đặt, ít nhất 16 ký tự>"
$env:HYDRO_HOST = "0.0.0.0"
python DU_LIEU_WEBAPP/server.py
```

Máy chủ mặc định dùng cổng 8000. Giáo viên và học sinh truy cập địa chỉ `http://DIA_CHI_IP_MAY_CHU:8000` trong cùng mạng LAN. Nếu triển khai công khai trên Internet, cần HTTPS, xác thực, bảo vệ dữ liệu cá nhân và quản lý máy chủ phù hợp.

**Tác giả giải pháp:** Giáo viên: Lê Bá Nhẫn – Trường THPT Hòn Đất (Tỉnh An Giang).


## Cấu trúc tệp sau sắp xếp

- `index.html` nằm **ngay ngoài thư mục**, dùng để khởi chạy WebApp ngoại tuyến.
- Tất cả 12 tệp còn lại nằm trực tiếp trong **một thư mục** `DU_LIEU_WEBAPP` (không có thư mục con).
- Đã điều chỉnh đường dẫn của `server.py` để tải `../index.html` khi chạy chế độ lưu kết quả tập trung.

- Khi chạy máy chủ, cơ sở dữ liệu `results.sqlite3` cũng nằm trực tiếp trong `DU_LIEU_WEBAPP/`. Không gửi tệp này cho người khác nếu có thông tin học sinh.
