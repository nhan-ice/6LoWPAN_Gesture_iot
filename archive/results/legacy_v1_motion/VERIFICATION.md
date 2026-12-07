# Kiểm chứng và giới hạn

- Chạy thực tế Contiki classic tag 3.0 + Cooja mote, headless: 18 kịch bản, 120 gesture mỗi kịch bản, 3600 giao dịch tổng cộng. Mọi lượt hoàn chỉnh, state_errors=0.
- Gói CoAP request đã đo được 1 đến 4 hop trong topology multi. Không suy hop từ rank.
- Có log thô, summary.csv và aggregate.csv; bảng kết quả trong tài liệu được tính từ các log này.
- Nhận dạng dùng dữ liệu mô phỏng có nhãn độc lập với API classifier; cùng 120 mẫu được phát lại giữa các kịch bản mạng.
- GCC host: 600 mẫu tại noise 0, 10, 30 và các assertion về UNKNOWN, đèn, gói lỗi, lệnh lặp, sequence cũ.
- Node.js: kiểm tra công thức thống kê với tình huống thành công, mất phản hồi, duplicate và UNKNOWN.
- Chưa kiểm chứng Sky/MSP430, phần cứng cảm biến, camera, IMU thật hay máy ảo riêng của người dùng.
- Brightness là state phần trăm, LED Cooja không thể hiện độ sáng vật lý.
- Threshold classifier suy giảm rõ ở noise 30; không mô tả nó là bộ nhận dạng tổng quát có accuracy 100%.

## Môi trường đã chạy

Contiki 3.0 lấy từ source tag chính thức, không sửa C source của stack. Cooja Java dùng OpenJDK 17, -Xint để chạy classic simulator trên host hiện tại; Nashorn 15.4, ASM 7.3.1, JAXB API 2.3.1. Host GCC dùng -fcommon và compiler args Cooja thêm -mstackrealign -mincoming-stack-boundary=3 cùng -fPIC. Đây là các cờ tương thích host, không phải thông số benchmark mạng. Trên Instant Contiki, ưu tiên Java và GCC được cài sẵn, thường không cần các bước tương thích này.

Các thí nghiệm được chạy ngày 2026-10-15 và 2026-10-16. Các file kết quả độc lập với bộ toolchain đã tải để kiểm chứng; không kèm nhị phân host vào gói nộp.
