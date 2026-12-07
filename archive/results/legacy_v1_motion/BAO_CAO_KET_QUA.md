# Kết quả lịch sử của phiên bản cử chỉ chuyển động

Không dùng làm số liệu của phiên bản ngón tay v2.

# Kết quả thực nghiệm đã kiểm chứng

Đã thực thi 18 lần mô phỏng Cooja classic 3.0 ở chế độ headless: hai topology, ba mức tải và ba seed mạng. Mỗi lần có 120 cửa sổ, 20 mẫu mỗi lớp; DATA_SEED bằng 2026, NOISE_LEVEL bằng 10, MOCK_COMMANDS bằng 0. Toàn bộ 18 lần kết thúc với DONE và TEST OK, không phát hiện chuyển trạng thái sai. Tổng cộng có 3600 giao dịch đích được gửi và xác nhận.

Cùng một bộ 120 cửa sổ được phát lại ở các cấu hình mạng; không coi 2160 lượt phát lại là 2160 mẫu cử chỉ độc lập. Độ chính xác trên bộ 120 cửa sổ này là 100 phần trăm trong từng lần chạy. Số này mô tả bộ dữ liệu mô phỏng đã dùng, không phải cam kết đối với cử chỉ người thật.

| Topology và tải | RTT trung bình ms | p95 gộp ms |
|---|---|---|
| compact 0 gói mỗi giây | 24.288 | 24.288 |
| compact 5 gói mỗi giây | 39.491 | 200.792 |
| compact 20 gói mỗi giây | 75.169 | 267.848 |
| multi 0 gói mỗi giây | 27.047 | 48.640 |
| multi 5 gói mỗi giây | 331.081 | 1526.480 |
| multi 20 gói mỗi giây | 323.969 | 1548.944 |

Tỷ lệ xác nhận lệnh và tỷ lệ thực thi đều bằng 100 phần trăm trong sáu nhóm thí nghiệm trên; mỗi nhóm gộp 600 giao dịch từ ba seed. p95 trong bảng được tính lại từ toàn bộ latency gốc của nhóm, không lấy trung bình ba p95 riêng. CSV theo từng lần chạy và log sự kiện gốc được lưu trong results/cooja_verified.

![RTT theo tải nền từ 18 lần chạy Cooja](network_latency.png)

Tải nền làm xuất hiện đuôi latency dài dù mọi lệnh cuối cùng vẫn được xác nhận. Topology multi ghi nhận request đi 1, 2, 3 và 4 hop. Các giá trị khi tải 5 và 20 không nhất thiết tăng đơn điệu do cấu trúc tuyến, thời điểm tranh chấp và lịch phát gói. Bộ ba seed này chưa đủ để khẳng định một quy luật đơn điệu hoặc điểm bão hòa mạng.

Kiểm thử riêng bộ nhận dạng bằng GCC trên 600 cửa sổ với DATA_SEED 6001 cho kết quả dưới đây. Đây là kiểm thử C trên host, không phải phép đo mạng Cooja; cùng một code gesture.c được sử dụng.

| Nhiễu mô phỏng | Đúng trên 600 cửa sổ | Accuracy |
|---|---|---|
| 0 | 600 | 100 phần trăm |
| 10 | 595 | 99,17 phần trăm |
| 30 | 177 | 29,50 phần trăm |

Khi nhiễu tăng đến 30, nhiều cử chỉ bị từ chối bởi luật độ thẳng và các ngưỡng hình học. Điều đó cho thấy bộ luật hiện tại chỉ phù hợp với miền dữ liệu đã định nghĩa, chưa chịu được nhiễu mạnh. Hướng cải thiện là thu dữ liệu đại diện, tách tập hiệu chỉnh và tập đánh giá, thử lọc hoặc đặc trưng khác rồi kiểm tra lại. Không đổi ngưỡng chỉ để làm đẹp số liệu của bộ test đã xem.

Các phép kiểm tra riêng còn xác nhận: bão hòa brightness ở 0 và 100; đổi mode theo vòng; toggle không thực thi hai lần khi lặp sequence; từ chối gói lỗi và sequence cũ. Kiểm thử bộ thống kê bao gồm trường hợp mất phản hồi, lệnh lặp và UNKNOWN để xác nhận mẫu số không bị sai.

Kết quả này được chạy trong môi trường Linux của phiên làm việc với Cooja thật, chưa chạy bên trong máy ảo của người dùng. Bản kiểm chứng dùng OpenJDK 17 ở chế độ -Xint, Nashorn và các cờ tương thích native cho máy 64 bit; các thay đổi chỉ ở môi trường chạy, không sửa thuật toán nhận dạng hoặc stack giao thức. Khi nộp bài, nên chạy lại file cấu hình trên máy ảo, lưu phiên bản, log và ảnh màn hình của chính máy đó.
