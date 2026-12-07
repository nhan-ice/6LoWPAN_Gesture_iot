# Kiểm chứng bản tích hợp Contiki 3.0

## Môi trường đã chạy

- Contiki classic tag `3.0`, commit `248770b0850495cce651aecc941b3c27e7dd4141`, từ `https://github.com/contiki-os/contiki`.
- Cooja native motes, Java Temurin `1.8.0_472-b08`, Ant `1.10.15`, Linux x86-64, GCC `14.2.0`.
- Cây nguồn Contiki không bị sửa. Các tùy chọn tương thích nằm trong Makefile của dự án. Không dùng Windows, camera, cầu nối host/VM hoặc Serial Socket để tạo đầu vào.
- Cấu hình thử chính: seed radio 101, data seed 2026, noise 10, MOCK_COMMANDS=0, warmup 120 giây, 30 gesture mỗi ca.

## Kết quả chạy mạng thật trong Cooja

| Bố trí | Tải UDP, gói/s | Gesture | ACK hợp lệ / lệnh | RTT trung bình, ms | RTT lớn nhất, ms | Hop request |
|---|---:|---:|---:|---:|---:|---|
| `1hop` | 0 | 30 | 50/50 | 44.114 | 48.928 | 2 |
| `1hop` | 20 | 30 | 50/50 | 275.924 | 3925.696 | 2 |
| `multihop` | 0 | 30 | 50/50 | 71.427 | 97.920 | 2–4 |
| `multihop` | 20 | 30 | 50/50 | 1538.073 | 26908.864 | 2–4 |

Nguồn: `integrated_contiki3/<tên_ca>/COOJA.testlog`; các file `console.log` đi kèm ghi quá trình biên dịch và chạy. `integrated_contiki3/summary.csv` tổng hợp cùng dữ liệu. Số lệnh/ACK, số nhóm và RTT trung bình cũng được đối chiếu lại trực tiếp từ mốc SEND/ACK trong log.

Cả bốn ca có `TEST OK`, không có sai chuyển trạng thái (`state_errors=0`), mỗi ca 5/5 thao tác nhóm thành công. Nhận dạng đạt 30/30 trên các tín hiệu mô phỏng của từng ca. Tổng cộng 120 gesture và 200 yêu cầu được xác nhận. Không có lệnh APPLY mà thiếu ACK cuối giao dịch trong các ca này.

Tên topology `1hop` được giữ từ gói mạng đầu vào nhưng không đồng nghĩa gói ứng dụng đi một hop: các ca đo được 2 hop do RPL chuyển qua root. Với multihop, đèn 3 đo được 2 hop, đèn 4 và 6 đo được 3 hop, đèn 5 và 7 đo được 4 hop.

Tải 20 gói/s ở topology multihop làm trễ tăng rõ; có lệnh mất khoảng 26,9 giây để nhận xác nhận. Vì vậy 100% ACK trong thử nghiệm này không có nghĩa đáp ứng tức thời, hay đảm bảo mọi seed/topology/tải đều giao hàng 100%. Đây là kiểm thử tích hợp với một seed mỗi cấu hình, chưa phải nghiên cứu thống kê nhiều seed hay đánh giá năng lượng/phần cứng/camera.

## Kiểm tra cách cài và mở mặc định

Đã chép mã nguồn sạch vào `contiki/examples/BTL_6LoWPAN_Gesture`, mở chính `demo_numbers.csc` với đường dẫn tương đối `CONTIKI=../../..`, không truyền `MODERN_GCC=1`. Makefile tự chọn tương thích GCC mới và chạy đạt 30 gesture, 50/50 ACK, hop 2–4, `TEST OK`. Log ở `portable_install/COOJA.testlog` và `portable_install/console.log`.

Ca này kiểm tra việc giải nén/mở theo README, không được tính thêm thành một cấu hình độc lập trong bảng bốn ca phía trên. Chưa thao tác trên máy ảo của người dùng; không thể suy ra cấu hình Java/GCC tại đó từ kiểm thử này.

## Kiểm thử tự động mã nguồn

`host_tests.txt` ghi kết quả của `tools/test_all.sh`:

- Bộ nhận dạng và mô hình đèn: các trường hợp ký hiệu hợp lệ/sai, nhiễu, thời gian giữ, giới hạn độ sáng, mode, lệnh lặp và lệnh cũ.
- Bộ giao thức: yêu cầu dạng gốc và mở rộng; kiểm tra số tràn, thiếu/lặp/thừa trường, lệnh lạ, NUL, chuỗi bị cắt, ACK sai nút/sai seq/sai op; 20.000 đầu vào ngẫu nhiên có độ dài bị chặn.
- Tích hợp trên host: phân loại thật → encode text → decode text → mô hình năm đèn → encode/decode ACK, 30 gesture và 50 lệnh. Đây là kiểm thử logic, không được dùng làm số liệu RTT mạng.
- Kiểm tra cấu hình: đúng ba/bốn loại mote, đủ bảy/tám mote, đường dẫn mã nguồn hợp lệ, không có Serial Socket và không còn firmware mạng cũ.
- Kiểm tra bộ đo: mẫu dữ liệu có từ chối nhận dạng, mất phản hồi, duplicate và các mẫu số tính tỷ lệ.
- Đã chạy codec với AddressSanitizer và UndefinedBehaviorSanitizer; `detect_leaks=0` vì môi trường thực thi không hỗ trợ LeakSanitizer. Không phát hiện lỗi trong các ca đã chạy.

Các file thuật toán/mô hình gốc `gesture.c`, `gesture-data.c`, `gesture.h`, `light-model.c`, `light-model.h` được kiểm tra giữ nguyên byte so với ZIP BTL đầu vào. `source_sha256.json` ghi mã băm mã nguồn và cấu hình cuối cùng; `../docs/NGUON_VA_THAY_DOI.json` ghi dấu vết hai ZIP đầu vào.

## Tự chạy lại

```bash
cd ~/contiki/examples/BTL_6LoWPAN_Gesture
bash tools/test_all.sh
bash tools/run_smoke.sh ~/contiki
```

`run_smoke.sh` tự tạo thư mục kết quả mới; không cần mở thủ công các CSC chứa đường dẫn môi trường kiểm thử trong thư mục bằng chứng. Để khảo sát nhiều seed/tải hơn, dùng `tools/run_batch.sh`. Các số liệu trước tích hợp nằm trong `../archive/results` và không thay thế số liệu của phiên bản này.
