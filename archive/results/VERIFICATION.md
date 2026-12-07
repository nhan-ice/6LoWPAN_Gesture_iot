# Kiểm chứng ký hiệu số 1 đến 6 ngày 27 tháng 10 năm 2026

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

## Môi trường và cách chạy lại

Source Contiki tag 3.0 chính thức. Cooja được build bằng OpenJDK 17, bổ sung JAXB API 2.3.1; chạy headless với -Xint, Nashorn 15.4, ASM 7.3.1. Ant 1.10.15 đóng gói simulator. GCC host dùng -fcommon; Cooja native compiler thêm -fPIC -mstackrealign -mincoming-stack-boundary=3 và JNI headers. Đây là các thiết lập tương thích host; mã giao thức Contiki không bị sửa. Máy ảo Instant Contiki nên dùng Java 8/toolchain có sẵn.

Mỗi lượt chính được tạo bằng tools/make_scenario.py với --trials 30 --seed 101 --noise 10 --data-seed 2026 --mock 0; thay --topology compact/multi và --load 0/20. Chạy mới từ thời điểm 0. Mở Cooja GUI để compile, Start và lưu đầy đủ ScriptRunner log. tools/run_batch.sh cung cấp benchmark 18 lượt nhiều seed với 120 cửa sổ mỗi lượt.

Chưa chạy trên máy ảo riêng của người dùng, chưa kiểm chứng Sky hoặc bàn tay thật. Dữ liệu đã phân đoạn và các ngón đổi trạng thái đồng thời trong mô hình; chuyển động giơ tay tự nhiên cần thêm xử lý ổn định/phân đoạn. Không gọi đây là mô hình học máy đã training hoặc hệ thống nhận ảnh camera.
