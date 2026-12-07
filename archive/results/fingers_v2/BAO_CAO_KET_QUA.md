# Kết quả phiên bản ngón tay ngày 23 tháng 10 năm 2026

Đã build và chạy Contiki classic 3.0/Cooja mote thật ở chế độ headless. Bốn lượt kiểm tra gồm compact và multi, mỗi topology ở tải nền 0 và 20 gói/giây, seed mạng 101. Mỗi lượt dùng 30 cửa sổ, DATA_SEED=2026, NOISE_LEVEL=10, MOCK_COMMANDS=0, tổng 50 giao dịch. Cả bốn lượt có DONE và TEST OK; 200 giao dịch gửi, áp dụng và xác nhận; state_errors=0.

Cùng 30 cửa sổ được phát lại ở bốn cấu hình, không phải 120 cử chỉ độc lập. Accuracy trên 30 cửa sổ đó bằng 100% trong mỗi lượt. Topology multi có request đi 1, 2, 3 và 4 hop; compact ghi nhận 2 hop, không gọi compact là 1 hop.

| Kịch bản | RTT trung bình ms | p95 ms | Lớn nhất ms |
|---|---|---|---|
| compact_load0_seed101 | 24.288 | 24.288 | 24.288 |
| compact_load20_seed101 | 108.056 | 386.320 | 512.264 |
| multi_load0_seed101 | 26.723 | 48.640 | 48.640 |
| multi_load20_seed101 | 197.026 | 1271.056 | 1630.880 |

Đây là kiểm tra hồi quy với một seed mạng, chưa thay thế benchmark 18 lượt nhiều seed. Công cụ run_batch.sh vẫn tạo đủ 18 lượt để đánh giá tải nền. Bản mới quan sát 64 mẫu, chu kỳ 50 ms, nên thời gian thu mẫu là 3,2 giây trước khi phát lệnh. RTT chỉ đo SEND đến ACK; không bao gồm 3,2 giây này. E2E_SUCCESS bao gồm thời gian lấy mẫu.

## Kiểm tra thuật toán độc lập

GCC -std=c99 -Wall -Wextra -Werror đã chạy test_core.c; tất cả assertion đạt. Trên 600 cửa sổ seed 6001, lần lượt noise 0/10/30/60 có 600/600/55/10 mẫu đúng. Các log host_noise*.txt là kết quả C trên host, không phải đo mạng. Mức nhiễu mạnh làm nhiều mẫu bị từ chối; không mô tả bộ nhận dạng là đã dùng tốt với mọi cảm biến.

Node.js chạy tests/test_metrics.js, kết quả METRICS_FIXTURE_PASS. Bộ test có trường hợp UNKNOWN, mất phản hồi và lệnh trùng.

## Môi trường và giới hạn

Source Contiki từ tag 3.0 chính thức. Cooja được biên dịch và chạy bằng OpenJDK 17 với -Xint, Nashorn 15.4, ASM 7.3.1, JAXB API 2.3.1 và Ant 1.10.15. GCC host dùng -fcommon; compiler args Cooja thêm -fPIC -mstackrealign -mincoming-stack-boundary=3. Đây là cờ tương thích Linux host, không thay mã stack mạng. Trong máy ảo Instant Contiki, ưu tiên toolchain có sẵn.

Chưa chạy trong máy ảo riêng của người dùng, chưa kiểm chứng Sky, camera hay cảm biến thật. Đầu vào là mức duỗi của năm ngón mô phỏng, được phân loại bằng luật. Các ngưỡng và kết quả chỉ áp dụng cho mô hình đã mô tả. Các mẫu đã phân đoạn, chưa phải nhận dạng luồng bàn tay liên tục.

Mọi kết quả của cử chỉ chuyển động cũ nằm trong legacy_v1_motion, được giữ để đối chiếu lịch sử. Không trộn chúng với kết quả ngón tay. Mã nguồn chạy bản mới được ghi SHA256 trong fingers_v2/source_sha256.json.
