# AI toàn ảnh - bản tương thích i686

- Chạy hai graph model MediaPipe Hand Landmarker gốc bằng evaluator TFLite tương thích NumPy/OpenBLAS, không nhận dạng bằng contour.
- Bỏ ROI cố định và chụp nền, vẽ 21 landmark; giữ 2 bitmask thực và kiểm tra tuổi mẫu.
- Giữ SDK 64-bit, Cooja launcher đã sửa, sửa Bash 4.3 và fixture Node.js về ES5.
- Giữ nguyên firmware, local_io.py, camera_local.js và model; không thêm Windows bridge.
- Xem docs/HUONG_DAN_CAMERA_AI_32BIT.md và results/AI_32BIT_VERIFICATION.txt để biết kiểm thử/giới hạn.

# Camera và nhận dạng ngón linh hoạt

- Đếm tổng số ngón của cả hai tay cho mọi lệnh 1–6; số 6 nhận 5+1, 4+2, 3+3 và cách đổi tay.
- Loại bỏ quy tắc mask cái+út là 6. Bất kỳ một ngón nào duỗi đều tính là 1.
- Bộ mô phỏng chọn ngẫu nhiên bộ ngón trong cả 10 ngón; bộ phân loại không còn yêu cầu tay còn lại nắm hoặc cách chia tay cố định.
- Thêm camera Linux với landmark, skeleton, tổng số, lệnh dự kiến, chọn đèn và ACK.
- Gate live 600 ms, chống lặp khi giữ tay, thả 350 ms để lặp lại; bỏ cử chỉ đi qua trong lúc bận.
- Camera dùng file cục bộ cùng máy với Cooja; không nhập lại mã TCP/Serial Socket/Windows bridge từ CAMERA V7.
- Giữ nguyên gói mạng CoAP `/light/cmd`, Root–Edge–Light, chống lặp và phản hồi trạng thái đèn.
- Thêm kiểm thử toàn bộ 1.024 mask, hình học từng ngón, gate và luồng file cục bộ → CoAP → ACK.
- Tài liệu và số liệu tích hợp cũ chuyển vào `archive/integrated_before_flexible_camera`.
