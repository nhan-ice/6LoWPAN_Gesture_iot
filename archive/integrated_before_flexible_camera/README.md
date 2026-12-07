# BTL IoT — tích hợp mạng btl-6lowpan-contiki3

Bản này gộp **hai ZIP được gửi cùng yêu cầu tích hợp**: `BTL_6LoWPAN_Gesture.zip` (bản nhận ký hiệu số mô phỏng NUMBERS_V3) và `btl-6lowpan-contiki3.zip` (Root–Edge–Light, CoAP `/light/cmd`). Toàn bộ nhận dạng, truyền lệnh, điều khiển và đo kết quả chạy trong **Contiki classic 3.0 / Cooja ở máy ảo Linux**.

**Không cần chương trình Windows, webcam, IP của máy ảo, port forwarding, TCP bridge, Serial Socket hay tunslip.** Đầu vào là mười tín hiệu ngón tay mô phỏng ngay trên Edge. Bản này không nhận hình ảnh camera. Đây là phạm vi của ZIP BTL vừa gửi, khác với CAMERA V7 trong trao đổi trước.

## 1. Chạy ngay

Giải nén thành `~/contiki/examples/BTL_6LoWPAN_Gesture`. Nên dùng thư mục sạch để không lẫn firmware cũ.

```bash
cd ~/contiki/examples/BTL_6LoWPAN_Gesture
bash tools/check_vm.sh ~/contiki
bash tools/test_all.sh
python3 tools/make_scenario.py --topology multihop --load 0 --trials 30 --output demo_numbers.csc
bash tools/start_cooja.sh ~/contiki demo_numbers.csc
```

Makefile tự nhận GCC từ 10 trở lên để bật tương thích; có thể thêm `--modern-gcc` vào lệnh `make_scenario.py` để bật tường minh. Trên x86-64, Makefile cũng xử lý căn chỉnh stack và các thanh ghi mà bộ chuyển ngữ cảnh Cooja cổ điển không lưu; không cần sửa cây Contiki. Dùng **JDK 8**, hoặc môi trường Java tương thích đi kèm Instant Contiki. Không dùng Contiki-NG; Java 17/21 thiếu bộ máy JavaScript mà ScriptRunner cổ điển cần. Các công cụ kiểm thử Python cần Python 3.6 trở lên.

Trong Cooja, chấp nhận biên dịch nếu được hỏi, bấm **Start**. Chờ **120 giây thời gian mô phỏng** cho RPL hội tụ; sau đó Edge tự sinh mẫu, nhận dạng và gửi lệnh. Không cần nhập từ bàn phím hay giơ tay trước webcam. Đọc Mote output với bộ lọc `BTL,`.

Kết thúc 30 gesture sẽ có 50 yêu cầu CoAP: 25 lệnh đơn và 5 lần điều khiển nhóm × 5 đèn. Xem `SUMMARY`, `RTT`, `HOPS`, `TARGET`, rồi `TEST OK`. `TEST OK` của bộ đo chỉ xác nhận thu đủ dữ liệu và chuyển trạng thái hợp lệ; đọc thêm tỷ lệ ACK hoặc dùng kiểm tra nghiêm ngặt bên dưới.

## 2. Các nút và chức năng

| Mote | Firmware | Vai trò |
|---|---|---|
| 1, `fd00::1` | `firmware/rpl-root.c` | Root của RPL, nhận tải nền UDP nếu có |
| 2, `fd00::2` | `firmware/edge-mock.c` | Sinh mẫu → nhận dạng → CoAP client; mặc định không ép nhãn đúng |
| 3–7, `fd00::3`…`fd00::7` | `firmware/light-stub.c` | CoAP server và router; mô hình đèn đã được nối đầy đủ |
| 8, `fd00::8`, chỉ khi load > 0 | `firmware/traffic.c` | Sinh tải nền UDP để đo ảnh hưởng lên mạng |

Tên `edge-mock.c` và `light-stub.c` được giữ theo gói mạng để dễ đối chiếu. Trong bản tích hợp, Edge chạy **thuật toán thật trên dữ liệu mô phỏng**, còn Light có xử lý trạng thái thật trong mô phỏng. `--mock 1` chỉ là tùy chọn chẩn đoán mạng, không dùng để báo cáo độ chính xác nhận dạng.

| Ký hiệu | Lệnh trên mạng | Tác động |
|---|---|---|
| 1 | `ON` | Bật trạng thái on |
| 2 | `OFF` | Tắt, giữ brightness |
| 3 | `BRIGHT_UP` | Tăng brightness 20, chặn tại 100 |
| 4 | `BRIGHT_DOWN` | Giảm brightness 20, chặn tại 0 |
| 5 | `MODE` | Chuyển mode 0 → 1 → 2 → 0 |
| 6 = 5 + 1 ngón trên hai tay | `GROUP_TOGGLE` | Đảo trạng thái của cả 5 đèn bằng 5 unicast tuần tự |

Giữ nguyên quy tắc của ZIP BTL đầu vào: tăng/giảm brightness **không tự bật đèn**; nếu đèn đang OFF, giá trị sáng vẫn được cập nhật nhưng LED chưa sáng. Brightness = 0 cũng làm LED không sáng dù biến on = 1. Mode 0 đỏ, mode 1 xanh, mode 2 nhấp nháy. LED Cooja chỉ minh họa trạng thái, không phải PWM/quang thông thật.

## 3. Giao thức đã thay thế

Luồng dữ liệu: mẫu ngón tay trong Edge → phân loại số → CoAP CON POST `/light/cmd` → UDP 5683 → IPv6 / RPL / 6LoWPAN / radio IEEE 802.15.4 → Light → CoAP 2.04 có trạng thái trả về Edge.

Request dạng chữ của gói mạng, mở rộng thêm `trial` và `arg` để giữ chức năng BTL:

```text
seq=3&cmd=BRIGHT_UP&trial=2&arg=20
```

Ví dụ phản hồi hợp lệ nếu đèn vẫn OFF và brightness đã thành 70:

```text
seq=3&node=3&op=3&on=0&bri=70&mode=0&status=0
```

Đây là ví dụ định dạng, không phải số liệu đo. Server vẫn chấp nhận dạng gốc `seq=3&cmd=BRIGHT_UP` với mặc định arg = 20, trial = 0. Client tích hợp yêu cầu phản hồi mới đầy đủ; `ACK,OK` của stub cũ không còn đủ để xác nhận thực thi.

Endpoint cũ `/light` và `firmware/gesture-net.c` đã được thay bằng ba vai trò của gói mạng. PAN ID dùng `0xABCD`, kênh radio 26, buffer IPv6 300 byte, REST chunk 64 byte, tối đa 4 CoAP transaction. TCP bị tắt. Hàm `command_apply()` chỉ chuyển cấu trúc lệnh sang dạng nội bộ mà mô hình đèn cũ sử dụng; **gói 8 byte cũ không được truyền trên mạng**.

## 4. Topology, kiểm thử và log

Giữ tọa độ, tầm phát 50 và tầm nhiễu 60 của gói mạng mới. `topo_1hop.csc` là bố trí các nút gần nhau; tuyến RPL thực tế vẫn có thể đi qua root. Xem số hop trong `BTL,APPLY`, không suy ra số hop chỉ từ tên file. `topo_multihop.csc` có Edge → Root → các Light chuyển tiếp.

```bash
# Kiểm thử mạng thật trong Cooja: hai topology × tải 0/20, mỗi ca 30 gesture.
bash tools/run_smoke.sh ~/contiki

# Thống kê nhiều lần: hai topology × tải 0/5/20 × seed 101/102/103.
bash tools/run_batch.sh ~/contiki
```

Hai script tự thêm tùy chọn GCC mới khi cần và dùng cấu hình Cooja không tải Serial Socket. `run_smoke.sh` dừng nếu một ca không đủ 50/50 ACK, sai ánh xạ số/lệnh, sai trạng thái hoặc không có hop đa chặng ở ca multihop. `run_batch.sh` giữ lại cả ca lỗi để phân tích tỷ lệ mất gói; không hứa mọi mức tải đều đạt 100%.

| Log | Ý nghĩa |
|---|---|
| `BTL,TRANSPORT,CONTIKI3_TEXT_V1,…` | Nhận biết đúng phiên bản mạng tích hợp |
| `BTL,GESTURE` | Số thật, số dự đoán, đặc trưng; nhãn thật không đi vào bộ phân loại |
| `BTL,TX_TEXT` | Payload chữ đã tạo trước khi gửi |
| `BTL,SEND` | Bắt đầu giao dịch ứng dụng |
| `BTL,APPLY` | Đèn đã xử lý, trạng thái trước/sau, hop và duplicate |
| `BTL,ACK` | Edge đã nhận 2.04 và kiểm tra seq/node/op/trạng thái |
| `BTL,FAIL` | Giao dịch kết thúc mà chưa có ACK hợp lệ |
| `BTL,BAD_CMD` / `BTL,BAD_ACK` | Gói hoặc phản hồi không đạt kiểm tra |

## 5. Nội dung đóng gói

- `docs/TICH_HOP_VA_GIAO_THUC.md`: giải thích các thay đổi, thuật toán, giao thức, kết quả kết hợp.
- `results/VERIFICATION.md`: môi trường và kết quả kiểm thử của bản tích hợp này.
- `results/integrated_contiki3/`: log chạy mới, cấu hình từng ca và bảng tổng hợp.
- `docs/NGUON_VA_THAY_DOI.json`: SHA-256 hai ZIP và từng tệp nguồn đầu vào.
- `archive/`: tài liệu Word, Markdown và kết quả các phiên bản trước, giữ để đối chiếu. **Không dùng kết quả trong archive làm kết quả bản tích hợp.**

Các file `demo_numbers.csc`, `demo_multi.csc`, `demo_fingers.csc`, `demo_compact.csc` đều được tạo lại từ bộ tích hợp; không còn khởi chạy firmware giao tiếp cũ.
