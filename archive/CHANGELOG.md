# Phiên bản số 1 đến 6 ngày 27 tháng 10 năm 2026

Thay ba số kết hợp thời gian bằng sáu số độc lập. Số 1 bật, 2 tắt, 3 tăng sáng, 4 giảm sáng, 5 đổi mode, 6 đảo bật/tắt nhóm năm đèn. Số 6 quy ước hai tay 5+1; số 1 đến 5 dùng một tay và tay kia nắm. Bộ lọc nhận mười kênh, chấp nhận đổi tay chính, từ chối 3+3 hoặc 4+2.

Giữ chung 300 đến 2400 ms chỉ để xác nhận ký hiệu hợp lệ; bỏ khoảng từ chối 900 đến 1500 ms. Nhãn bằng số ký hiệu, tách khỏi mã op giao thức bằng light_op_for_number. Giao thức và cơ chế chống lặp giữ nguyên. Log mới có marker NUMBERS_V3; GESTURE bổ sung số ngón từng tay.

Cập nhật kiểm thử, bộ sinh dữ liệu, cấu hình Cooja, README và hướng dẫn. Kết quả mới ở numbers_v3, các kết quả trước được giữ để đối chiếu lịch sử.

# Phiên bản ngón tay ngày 23 tháng 10 năm 2026

Thay dữ liệu x/y/z bằng 5 mức duỗi ngón, thay thuật toán quỹ đạo bằng trung vị + hysteresis + đếm ngón + thời gian giữ. Ba dáng tay có hai khoảng thời gian để giữ sáu lớp lệnh. Cửa sổ tăng từ 32 mẫu ở khoảng 20 ms lên 64 mẫu ở khoảng 50 ms.

Giữ giao thức lệnh 8 byte, phản hồi 9 byte, chống lặp, mô hình đèn, RPL, CoAP và topology. Thay đổi thời gian lấy mẫu làm lịch gửi gói và latency đầu cuối thay đổi; không tái sử dụng số liệu cũ như kết quả mới.

Đã thêm test âm và test biên thời gian. README, cấu hình mô phỏng và hướng dẫn Word được cập nhật. Log bản cũ được giữ trong legacy_v1_motion để đối chiếu lịch sử.
