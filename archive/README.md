# BTL điều khiển đèn bằng ký hiệu số 1 đến 6

Bộ triển khai cho **Contiki classic 3.0 và Cooja trên máy ảo**. Nhận dạng bằng luật, không có bước training mô hình học máy. Edge nhận mười tín hiệu mức duỗi ngón mô phỏng của hai tay và nhận sáu ký hiệu số; CoAP thật truyền lệnh qua IPv6, 6LoWPAN và RPL.

Đọc `docs/HUONG_DAN_CHI_TIET.md` để hiểu phép tính, code và debug. Đọc `results/VERIFICATION.md` để phân biệt những kiểm tra đã thực hiện với phần cần chạy lại tại máy của bạn.

## Chạy lần đầu

Giải nén để thư mục nằm ở `~/contiki/examples/BTL_6LoWPAN_Gesture`. Nếu cây Contiki khác vị trí này, thay đường dẫn tương ứng.

```bash
cd ~/contiki/examples/BTL_6LoWPAN_Gesture
bash tools/check_vm.sh ~/contiki
bash tools/test_core.sh
python3 tools/make_scenario.py --topology multi --load 0 --trials 60 --output demo_numbers.csc
cd ~/contiki/tools/cooja
ant run
```

Trong Cooja: **File → Open simulation → Browse** và chọn `demo_numbers.csc`. Cho phép compile nếu được hỏi. File cấu hình tạo đủ 8 mote và bật script thống kê. Bấm **Start**; chờ ít nhất 120 giây thời gian mô phỏng để RPL hình thành. Tốc độ mô phỏng có thể đặt nhanh hơn thời gian thực.

Cần Java/JDK và GCC đúng với bản Instant Contiki đang có. Mặc định dùng **Cooja mote**, không cần compiler MSP430. `--target sky` là tùy chọn để dùng Sky; khi ấy cần `msp430-gcc` và phải kiểm tra dung lượng firmware. Không dùng code này nguyên trạng với Contiki-NG.

## Đầu ra

- `BTL,GESTURE`: nhãn thật, nhãn dự đoán, đặc trưng tính được.
- `BTL,SEND`: giao dịch ứng dụng bắt đầu; không đếm lại lần retransmit.
- `BTL,APPLY`: đèn thực thi hoặc nhận lệnh lặp; có trạng thái trước/sau và số hop.
- `BTL,ACK`: Edge nhận phản hồi CoAP 2.04 cùng trạng thái hợp lệ.
- `BTL,FAIL`: hết giao dịch mà chưa có phản hồi hợp lệ.
- `SUMMARY`, `CM`, `RTT`, `APPLY_DELAY`, `E2E_SUCCESS`, `HOPS`, `TARGET`: kết quả do ScriptRunner tính.

`TEST OK` nghĩa là đã thu đủ lượt và không phát hiện chuyển trạng thái sai. Nó **không có nghĩa** accuracy/success đều bằng 100%. Xem các dòng `SUMMARY`.

## Đổi tải và topology

```bash
cd ~/contiki/examples/BTL_6LoWPAN_Gesture
python3 tools/make_scenario.py --topology multi --load 20 --seed 102 --output multi_load20.csc
python3 tools/make_scenario.py --topology compact --load 0 --seed 102 --output compact_load0.csc
```

Mỗi file phải được mở thành một simulation mới từ thời điểm 0. Lưu log trước khi đổi simulation. Không ghép các mức tải theo thời gian trong cùng một lần chạy để kết luận so sánh nhân quả.

Chạy hàng loạt sau khi GUI đã hoạt động:

```bash
bash tools/run_batch.sh ~/contiki
```

Script chạy 2 topology × 3 mức tải × 3 seed, mỗi lượt 120 gesture. Nhận dạng, mạng và đèn chạy trong Contiki; JavaScript đo bên trong Cooja. Python chỉ tạo cấu hình và tùy chọn gom log, không làm bộ nhận dạng bên ngoài.

## Cấu trúc chính

| Tệp | Vai trò |
|---|---|
| firmware/gesture.c | Trung vị, hysteresis, đếm ngón từng tay và nhận số 1 đến 6; không nhận ground truth |
| firmware/gesture-data.c | Sinh đầu vào mô phỏng có nhiễu và nhãn để kiểm thử |
| firmware/light-model.c | Cập nhật đèn, kiểm tra gói, chống thực thi lặp |
| firmware/gesture-net.c | Contiki processes, RPL, CoAP, tải nền và log |
| firmware/project-conf.h | Ngưỡng môi trường và cấu hình giao thức |
| tools/make_scenario.py | Tạo 8 mote và topology, gắn script đo |
| tools/metrics.js | Tính số liệu trong Cooja bằng thời gian mô phỏng chung |
| tools/summarize.py | Gom log đã chạy thành CSV, không sinh kết quả giả |
| tests/ | Kiểm thử thuật toán và công thức thống kê |

Brightness là biến phần trăm trong mô hình đèn; LED Cooja biểu diễn bật/tắt và mode, không biểu diễn cường độ quang học/PWM thật. Đây là mô phỏng hệ thống điều khiển, không phải nhận dạng ảnh từ camera hay xử lý IMU phần cứng.

## Ký hiệu số 1 đến 6

| Số | Cách giơ | Lệnh |
|---|---|---|
| 1 | Một ngón trên một tay | Bật đèn |
| 2 | Hai ngón trên một tay | Tắt đèn |
| 3 | Ba ngón trên một tay | Tăng sáng 20 |
| 4 | Bốn ngón trên một tay | Giảm sáng 20 |
| 5 | Năm ngón trên một tay | Đổi mode |
| 6 | Năm ngón một tay và một ngón tay kia | Đảo bật/tắt từng đèn trong nhóm 5 đèn |

Số 1 đến 5 yêu cầu tay còn lại nắm. Có thể đổi tay chính. Nắm cả hai tay trước và sau ký hiệu; giữ ổn định 0,3 đến 2,4 giây. Thời gian chỉ kiểm tra tính hợp lệ, không chọn lệnh. Số 2 giữ 0,6 hoặc 1,8 giây đều tắt đèn. Quy ước số 6 là 5+1, không phải cái+út trên một tay; 3+3 và 4+2 bị từ chối.

Đầu vào là mức duỗi của mười ngón mô phỏng, không phải camera. Không cần training. Mỗi cửa sổ 64 mẫu với chu kỳ yêu cầu 50 ms; Cooja mote thu mẫu trong 3,2 giây rồi phân loại. Chưa có nhận dạng luồng tay thật liên tục.

Nhãn số không bằng mã lệnh: số 1 gửi op 2 (ON), số 2 gửi op 1 (OFF). Xem light_op_for_number trong firmware/light-model.c.

## Kết quả và kiểm tra phiên bản

Kết quả mới ở `results/numbers_v3`; đọc `results/VERIFICATION.md`. `results/fingers_v2` là lịch sử bản 1–3 kết hợp ngắn/dài; `results/legacy_v1_motion` là bản chuyển động. Không dùng số liệu cũ làm kết quả bản hiện tại.

Mote output phải có `BTL,INPUT,NUMBERS_V3,64,10,...`. Cấu hình `demo_numbers.csc` là bản chính; `demo_fingers.csc` và `demo_multi.csc` là các tên tương thích được tạo lại từ cùng code mới.

Kiểm tra ánh xạ số sang lệnh trên log mới:

```bash
python3 tools/verify_number_log.py 'results/numbers_v3/*.log'
```
