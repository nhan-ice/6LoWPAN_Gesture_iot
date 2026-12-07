# BTL IoT — camera AI toàn ảnh, mạng Contiki 3.0

> **Máy ảo IoT Demo Ubuntu 16.04 i686:** dùng [hướng dẫn AI 32-bit](docs/HUONG_DAN_CAMERA_AI_32BIT.md). Bản này chạy chính hai model trong MediaPipe Hand Landmarker bằng bộ suy luận tương thích, không cần pip MediaPipe/JAX trên i686, không cần hai khung cố định hoặc phím R. Giữ venv 3.11 hiện có. Phần hướng dẫn MediaPipe Tasks SDK bên dưới dành cho môi trường x86-64 tương thích.

Bản cập nhật nhận lệnh bằng **tổng số ngón đang duỗi của tối đa hai tay**, không bắt buộc một bộ ngón cố định. Camera vẽ điểm khớp và xương bàn tay, số ngón từng tay, tổng số, lệnh dự kiến và ACK. Video được gửi dùng để tham khảo cách theo dõi/hiển thị; không sao chép giao diện mạng xã hội trong video.

**Camera và Cooja cùng chạy trong một máy Linux/máy ảo Linux. Không khôi phục đường truyền Windows–máy ảo, TCP bridge, port forwarding hoặc Serial Socket.** Camera thật được Linux nhận qua thiết bị webcam; truyền đặc trưng vào mote bằng file cục bộ và giao diện nội bộ của Cooja. Phần radio vẫn là CoAP `/light/cmd` → UDP → IPv6/RPL/6LoWPAN của gói mạng đã tích hợp.

## Quy tắc mới

| Tổng số ngón | Ví dụ chia giữa hai tay | Lệnh |
|---|---|---|
| 1 | 1+0 hoặc 0+1; bất kỳ ngón nào | ON |
| 2 | 2+0, 1+1, 0+2 | OFF |
| 3 | 3+0, 2+1, 1+2, 0+3 | Tăng sáng |
| 4 | 4+0, 3+1, 2+2, 1+3, 0+4 | Giảm sáng |
| 5 | 5+0, 4+1, 3+2 và các cách đổi tay | Đổi mode |
| 6 | **5+1, 4+2, 3+3, 2+4, 1+5** | Đảo bật/tắt nhóm 5 đèn |
| 0 hoặc 7–10 | Vẫn hiển thị số đếm | Không gửi lệnh |

Một tay giơ ngón cái và ngón út là **2 ngón**, không dùng quy ước hình bàn tay đó là số 6 nữa. Số ngón mới quyết định lệnh; vị trí ngón và nhãn tay phải/trái không quyết định lệnh.

Giữ tổng số ổn định **0,6 giây** để gửi một lần. Có thể đổi ngón hoặc đổi cách chia tay mà vẫn giữ nguyên tổng; hệ thống không gửi thêm lệnh vì thay đổi đó. Muốn lặp cùng lệnh, nắm tay/đưa tay ra khỏi khung ít nhất **0,35 giây**, rồi giơ lại. Đổi sang tổng khác và giữ đủ thời gian sẽ chọn lệnh mới. Khi đang chờ ACK, không xếp hàng các cử chỉ đi qua; giữ lại cử chỉ muốn thực hiện sau khi hết bận.

## 1. Chuẩn bị môi trường

Giải nén thành `~/contiki/examples/BTL_6LoWPAN_Gesture` trong Linux.

Phần Contiki cần **Contiki classic 3.0, JDK 8, GCC, make, Ant**. Makefile đã có tương thích GCC mới và Cooja trên x86-64. Không chuyển sang Contiki-NG.

Phần camera dùng SDK MediaPipe chính thức cần **Linux x86-64 hiện đại, Python 3.11 hoặc 3.12**, webcam được Linux nhận và môi trường đồ họa. Bộ MediaPipe đã kiểm thử dùng wheel manylinux_2_28 (glibc 2.28 trở lên). Máy ảo Instant Contiki 32-bit sử dụng backend AI riêng theo hướng dẫn đầu trang.

Trong phần mềm máy ảo, chuyển webcam USB sang máy khách Linux; sau đó kiểm tra:

```bash
ls /dev/video*
```

Đây là đưa thiết bị webcam cho Linux sử dụng, không phải một chương trình Windows gửi dữ liệu sang máy ảo. Không cần tìm IP Windows/VM hay mở cổng mạng. Đóng ứng dụng khác đang chiếm webcam.

## 2. Cài thư viện camera một lần (chỉ SDK x86-64)

```bash
cd ~/contiki/examples/BTL_6LoWPAN_Gesture
python3.11 -m venv .venv-camera
.venv-camera/bin/pip install -r camera/requirements.txt
```

Có thể thay `python3.11` bằng `python3.12`. Model `camera/models/hand_landmarker.task` đã có trong ZIP, kèm giấy phép; không cần tải model trong lúc demo. Nếu OpenCV báo thiếu `libGL.so.1` trên Ubuntu/Debian, cài gói hệ thống `libgl1`; cần desktop/display để mở cửa sổ webcam.

## 3. Chạy camera điều khiển đèn

Trên i686, mở camera bằng `bash tools/run_camera_32bit.sh --camera 0` sau READY và nhấn E để bật gửi lệnh. Xem hướng dẫn AI 32-bit để biết đầy đủ tham số.

Terminal Linux thứ nhất:

```bash
cd ~/contiki/examples/BTL_6LoWPAN_Gesture
bash tools/run_camera_demo.sh ~/contiki
```

Cooja mở `demo_camera.csc`. Chấp nhận biên dịch nếu được hỏi và bấm Start. Ban đầu cho mô phỏng chạy nhanh để RPL hội tụ; khi Edge báo `CAM,READY`, script chuyển về tốc độ thời gian thực để theo kịp camera. Không tự tăng tốc sau READY khi đang dùng webcam thật.

Terminal Linux thứ hai:

```bash
cd ~/contiki/examples/BTL_6LoWPAN_Gesture
bash tools/run_camera.sh --camera 0
```

Nếu webcam ở chỉ số khác, thử `--camera 1`. Phải mở Cooja qua `run_camera_demo.sh` để chỉ định đúng thư mục file cục bộ. Mở riêng `ant run` rồi chọn CSC camera sẽ thiếu thông tin này; chế độ mô phỏng thông thường không có yêu cầu đó.

Trong cửa sổ camera:

- `TOTAL` là số ngón đang đếm, `Hand A/B` là số trên từng bàn tay được theo dõi.
- `Candidate` là lệnh dự kiến, chưa có nghĩa đèn đã thực hiện. Xem `ACK x/y` để biết số đèn đã xác nhận.
- `A`: chọn tất cả 5 đèn. `Z X C V B`: lần lượt chọn Light 1–5 (mote 3–7).
- `[` và `]`: giảm/tăng bước sáng; mặc định 20. Ký hiệu 6 luôn tác động toàn nhóm.
- `Q`/Esc: đóng camera. Khi đầu vào mất, không phát lại frame/lệnh cũ.

Nếu màn hình báo `PREVIEW - COOJA NOT READY`, nhận dạng và điểm khớp vẫn hiển thị nhưng chưa gửi đặc trưng vào mô phỏng. Chờ READY, kiểm tra đúng launcher và mô phỏng có đang chạy không.

## 4. Demo tính linh hoạt

Chọn một đèn bằng `Z`. Giơ riêng lần lượt ngón cái, trỏ, giữa, áp út hoặc út: mỗi cách đều cho tổng 1. Nắm tay trước khi thử lại cùng lệnh. Thử một ngón mỗi tay: tổng 2. Thử ba ngón bất kỳ trên một tay, rồi hai ngón tay này cộng một ngón tay kia: đều là tổng 3.

Thử số 6 theo 5+1, 4+2 và 3+3. Trong khi vẫn giữ tổng 6, đổi cách chia giữa hai tay: chỉ có một lần toggle. Nắm lại ít nhất 0,35 giây rồi giơ 6 mới tạo lần toggle tiếp theo.

Giữ đủ ánh sáng, đưa các ngón vào tầm quan sát webcam và hạn chế hai tay che nhau. Không có ràng buộc về ngón nào phải giơ, nhưng mô hình vẫn phải quan sát được ngón duỗi/gập. Xem `docs/NHAN_DANG_VA_LUONG_DU_LIEU.md` để hiểu cơ chế và giới hạn.

## 5. Chế độ không có webcam

Chế độ mô phỏng vẫn có và cũng đã sửa thành đếm tổng linh hoạt. Bộ sinh dữ liệu chọn ngẫu nhiên các ngón trong cả 10 ngón, không còn chỉ sinh 5+1 cho số 6.

```bash
bash tools/test_all.sh
python3 tools/make_scenario.py --input synthetic --topology multihop --load 0 --trials 30 --output demo_numbers.csc
bash tools/start_cooja.sh ~/contiki demo_numbers.csc
```

Chạy bốn ca kiểm thử mạng: `bash tools/run_smoke.sh ~/contiki`. Chạy luồng nhập camera bằng các mask kiểm thử (không cần webcam): `python3 tests/smoke_camera_local.py ~/contiki`.

## 6. Xem video offline

```bash
.venv-camera/bin/python camera/app.py --video /duong/dan/video.mkv
```

Chế độ này chỉ nhận dạng/hiển thị, **không điều khiển đèn**. Có tùy chọn `--headless --csv ket_qua.csv`, `--stride 12`, `--crop X Y W H` và `--output-video ket_qua.mp4` để kiểm tra video. Video mẫu bạn gửi là video hướng dẫn gồm nhiều cảnh và chữ, không phải bộ dữ liệu đã gán nhãn 1–6.

## Mã nguồn và kết quả

| File | Vai trò |
|---|---|
| `camera/vision.py` | Landmark → từng ngón duỗi/gập → hai bitmask → tổng |
| `camera/app.py` | Webcam/video, khung tay, số đếm, chọn đèn và hiển thị ACK |
| `camera/local_io.py` | File cục bộ cùng Linux, kiểm tra phiên/tình trạng kết nối |
| `tools/camera_local.js` | Cooja đọc frame mới, đưa vào Edge bằng giao diện nội bộ, trả trạng thái |
| `firmware/finger-stream.c` | Đếm tổng, giữ ổn định, chống lặp, bỏ đầu vào khi bận |
| `firmware/edge-camera.c` | Đầu vào camera → CoAP của gói mạng tích hợp |
| `firmware/gesture.c`, `gesture-data.c`, `edge-mock.c` | Thuật toán cửa sổ và dữ liệu mô phỏng linh hoạt |
| `firmware/rpl-root.c`, `light-stub.c`, `command-protocol.c` | Root, mô hình đèn và giao thức `/light/cmd` |

Kết quả hiện hành ở `results/VERIFICATION.md`. Tài liệu/số liệu trước thay đổi nằm trong `archive/`; không dùng chúng để kết luận độ chính xác camera của bản này. Mô hình đèn giữ quy tắc cũ: tăng/giảm brightness không tự thay on/off; LED Cooja biểu diễn trạng thái, không thể hiện PWM thật.
