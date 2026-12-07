# Tích hợp Contiki 3.0, ngày 28/11/2026

- Thay `gesture-net.c` bằng các vai trò Root, Edge, Light của gói mạng được gửi; thêm Traffic tùy chọn cho bài đo tải.
- Chuyển từ endpoint `/light` / payload nhị phân sang `/light/cmd` / payload chữ; mở rộng giao thức với trial, arg và phản hồi trạng thái.
- Nối bộ nhận số mô phỏng với client và nối mô hình đèn với server; sửa thao tác nhóm thành năm giao dịch.
- Kiểm tra gói/ACK, số thứ tự, trạng thái, xử lý duplicate/stale; kiểm tra lỗi khởi tạo RPL/IPv6.
- Dùng `node_id` Cooja thống nhất để định địa chỉ, thay cách lấy byte cuối linkaddr vốn phụ thuộc nền tảng.
- Giữ topology/tầm radio/PAN của gói mạng, tạo lại toàn bộ cấu hình chạy với đường dẫn tương đối và firmware theo vai trò.
- Không có cầu nối Windows–máy ảo; không nạp Serial Socket. Thu mẫu, nhận dạng và giao thức đều ở Cooja.
- Bổ sung script chạy, kiểm thử codec, ACK, topology và kiểm chứng tích hợp. Chuyển tài liệu/số liệu cũ vào archive.
