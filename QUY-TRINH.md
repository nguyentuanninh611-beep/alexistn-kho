# Soạn gói bài tháng mới

1. Xác định tháng cần soạn: tháng liền sau gói cuối trong `index.json`. Nếu gói đó đã có thì dừng.
2. Đọc `cong-cu/da-co.json` để không trùng từ, chủ đề, tên bài nghe, tên phim.
3. Tạo `nguon/NĂM-THÁNG.json` theo đúng dạng của tệp tháng gần nhất, `from` là ngày 1 của tháng đó.
   - `cards`: 8 từ hoặc cụm band 5.5 đến 7, cùng một chủ đề. Mỗi từ: từ, nghĩa, phiên âm Anh-Anh, 2 câu ví dụ (4 đến 9 từ), từ thay thế cách nhau bằng dấu chấm phẩy, họ từ.
   - `doc`: đoạn văn 70 đến 130 từ, có chi tiết cụ thể, 3 câu hỏi, đổi vị trí đáp án đúng.
   - `film`: 17 đến 22 câu, hài nhẹ, tiếng Anh nói tự nhiên, kèm dịch tiếng Việt. Vai: A Mai (chu đáo), B Ben (nghiêm túc, mê phô mai), C Zoe (tỉnh bơ), D Tom (lạc quan, vụng). Bối cảnh: kitchen, living, cafe, street. Cảm xúc: smile, flat, worry, angry, doubt. `k`: 4 cụm phải có nguyên văn trong lời thoại.
   - Viết hoàn toàn mới. Không lấy lời thoại hay đoạn văn từ phim, sách, báo.
4. Chạy `python3 cong-cu/lam-goi.py NĂM-THÁNG --chi-kiem`. Bổ sung nghĩa còn thiếu vào `dict`. So phiên âm ghi với phiên âm máy đọc: sai trọng âm hoặc nguyên âm thì thêm `"doc_lai":{"uk":{"từ":"phiên âm đúng"},"us":{...}}`, cả với câu chứa từ đó.
5. Chạy lại không có `--chi-kiem`. Phim phải dài 50 đến 70 giây.
6. Kiểm tra `packs/NĂM-THÁNG.json` đọc được, số tệp trong `audio/uk` và `audio/us` khớp `ids`. Rồi commit và push lên nhánh chính. Không sửa các gói cũ.
