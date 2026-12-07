# Kết quả kiểm tra bản số 1 đến 6

Đã build và chạy bốn kịch bản Contiki classic 3.0/Cooja mote: compact và multi, mỗi topology ở tải 0 và 20 gói/giây, seed mạng 101. Mỗi lượt có 30 cửa sổ và 50 giao dịch, DATA_SEED=2026, NOISE_LEVEL=10, MOCK_COMMANDS=0. Cả bốn có DONE và TEST OK; 200/200 giao dịch được áp dụng và xác nhận, state_errors bằng 0. Topology multi ghi nhận request đi 1 đến 4 hop; compact ghi nhận 2 hop.

Cùng 30 cửa sổ được phát lại ở bốn cấu hình. Nhận dạng đúng cả 30 trong mỗi lượt; đây là kiểm thử hồi quy một seed mạng, chưa phải benchmark nhiều seed hoặc đánh giá bàn tay thật. Thêm một lượt debug sáu ký hiệu có TRACE_SAMPLES=1 đã xác nhận 384 mẫu, mỗi mẫu đủ mười kênh; log này được lưu riêng, không tính vào bảng bốn lượt chính.

Bộ test C kiểm tra mọi số trên cả hai tay tại các thời gian 300, 900, 950, 1450, 1500 và 2400 ms; kiểm tra 3+3, 4+2, 1+1, 7/10 ngón, thiếu nhả tay, đổi tay, nhiễu một mẫu, dữ liệu sai và ánh xạ lệnh. Tất cả assertion đạt. Với 600 cửa sổ seed 6001, noise 0/10/30/60 lần lượt đúng 600/600/9/0, tức 100%/100%/1,5%/0%. Nhiễu mạnh làm bộ luật từ chối nhiều mẫu; không suy ra độ chính xác trên cảm biến hoặc camera thật.

Kiểm tra AddressSanitizer và UndefinedBehaviorSanitizer đạt; tắt leak detection vì môi trường chạy không hỗ trợ cơ chế kiểm tra đó. tests/test_metrics.js kiểm tra UNKNOWN, mất phản hồi, lệnh lặp và mẫu số. tools/verify_number_log.py đối chiếu nhãn, số ngón từng tay, op, đích nhóm và ACK trong bốn log mới; tất cả đạt.

Kết quả mới và SHA256 nguồn ở results/numbers_v3. results/fingers_v2 và results/legacy_v1_motion thuộc các phiên bản cũ. RTT có thể trùng bản trước vì cửa sổ vẫn dài 3,2 giây, lịch phát lệnh và topology không đổi; log NUMBERS_V3 cùng các đặc trưng mười kênh xác nhận đây là lượt chạy mới.

| Kịch bản | Gửi | Xác nhận | RTT TB ms | p95 ms | Max ms |
|---|---|---|---|---|---|
| compact_load0_seed101 | 50 | 100.000% | 24.288 | 24.288 | 24.288 |
| compact_load20_seed101 | 50 | 100.000% | 108.056 | 386.320 | 512.264 |
| multi_load0_seed101 | 50 | 100.000% | 26.723 | 48.640 | 48.640 |
| multi_load20_seed101 | 50 | 100.000% | 197.026 | 1271.056 | 1630.880 |

Trong bộ kiểm tra này, tải nền 20 gói/giây làm RTT trung bình tăng ở cả hai topology. RTT chỉ tính SEND đến ACK; E2E_SUCCESS còn bao gồm lấy mẫu và khoảng chờ giữa các lệnh nhóm. Tất cả giao dịch trong mẫu kiểm tra đều được xác nhận, không có nghĩa xác suất mất gói radio bằng 0 hoặc mọi tải/seed đều đạt 100%.

Đây là kết quả hồi quy phạm vi hẹp. Muốn viết kết luận về độ ổn định, cần chạy nhiều seed và báo cáo kết quả theo từng seed. Không lấy p95 trung bình của các lượt rồi gọi là p95 của toàn bộ mẫu.
