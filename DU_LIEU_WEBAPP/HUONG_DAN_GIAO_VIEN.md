# HƯỚNG DẪN GIÁO VIÊN – 5 ĐỀ ÔN TẬP CHƯƠNG 4

## Tổ chức hoạt động

- **Luyện tập có hướng dẫn:** học sinh chọn đề, hoàn thành trong 50 phút và tự đọc lại lời giải sau nộp.
- **Ôn tập phân hóa:** giáo viên giao đề Alkane lần 1–3 hoặc Không no – Arene lần 1–2 phù hợp nội dung đã học.
- **Phân tích lỗi sai:** sau khi nộp, mở toàn bộ lời giải; yêu cầu học sinh đối chiếu điều kiện phản ứng, công thức, phép tính và giải thích vì sao đáp án còn lại không phù hợp.
- **Quản lý:** kết quả được lưu cục bộ trong máy; nếu chạy cùng server.py và học sinh đã đồng ý, giáo viên có thể xem điểm tập trung trong Góc giáo viên.

## Ngân hàng và nguồn

5 tài liệu Word của giáo viên là nguồn kiểm chứng. Mỗi đề 28 câu nhóm: 18 câu A-D, 4 nhóm Đúng/Sai, 6 câu trả lời ngắn. Đáp án được tách từ từng tệp nguồn, hình đề và lời giải được lưu dưới dạng hình trong HTML để giữ công thức gốc.

## Cách tính điểm

- A-D: 0,25/câu.
- Đúng/Sai: 4 ý trong một nhóm. Đúng 1/2/3/4 ý được 0,1/0,25/0,5/1 điểm tương ứng.
- Trả lời ngắn: 0,25/câu.
- Các câu đang thẩm định tạm thời không tính điểm; thang điểm vẫn quy đổi về 10.

## Ba câu cần chỉnh

1. **A3-23 (Alkane lần 3, Phần III – Câu 1):** Tệp gốc ghi đáp án 4, nhưng danh sách có 5 alkane thể khí (methane, ethane, propane, butane, neopentane). Chờ giáo viên chốt phương án sửa.
2. **U1-10 (Không no – Arene lần 1, Phần I – Câu 10):** Lời giải nguồn tự chỉ ra nhầm công thức alkene/alkyne. Không tự chấm.
3. **U2-10 (Không no – Arene lần 2, Phần I – Câu 10):** Đề cho chiếu sáng với bromine/hexane nhưng lời giải kết luận như không có phản ứng. Điều kiện phản ứng cần xác minh.

Xem sheet **Câu cần thẩm định** trong Excel để đối chiếu nguyên văn.

## Chế độ bảo mật

HTML tự chứa không phải nền tảng thi có giám sát. Đáp án đã có trong mã nguồn nên học sinh am hiểu lập trình có thể truy cập. Chỉ phù hợp **luyện tập có phản hồi**, không dùng cho kiểm tra chính thức cần bảo mật.

**Tác giả:** Giáo viên: Lê Bá Nhẫn – Trường THPT Hòn Đất (Tỉnh An Giang).


**Bố cục bàn giao mới:** `index.html` đặt ở thư mục chính; toàn bộ tệp bổ trợ đặt trực tiếp trong `DU_LIEU_WEBAPP/`. Khi chạy máy chủ, thực thi `python DU_LIEU_WEBAPP/server.py` tại thư mục chính.
