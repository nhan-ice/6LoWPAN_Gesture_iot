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

Giữ tổng số ổn định **0,25 giây** để gửi một lần. Có thể đổi ngón hoặc đổi cách chia tay mà vẫn giữ nguyên tổng; hệ thống không gửi thêm lệnh vì thay đổi đó. Muốn lặp cùng lệnh, nắm tay/đưa tay ra khỏi khung ít nhất **0,20 giây**, rồi giơ lại. Đổi sang tổng khác và giữ đủ thời gian sẽ chọn lệnh mới. Khi đang chờ ACK, không xếp hàng các cử chỉ đi qua; giữ lại cử chỉ muốn thực hiện sau khi hết bận.

## 1. Chuẩn bị môi trường

Chạy trực tiếp dự án trong thư mục `~/contiki/examples/BTL_6LoWPAN_Gesture`
trên Linux; các sửa đổi nằm trong các file nguồn của project.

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

Có thể thay `python3.11` bằng `python3.12`. Model cần nằm tại
`camera/models/hand_landmarker.task` trong project, kèm giấy phép; không cần tải
model trong lúc demo. Nếu OpenCV báo thiếu `libGL.so.1` trên Ubuntu/Debian, cài
gói hệ thống `libgl1`; cần desktop/display để mở cửa sổ webcam.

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

Trên IoT Demo 32-bit, OpenCV 2.4/V4L không hỗ trợ đặt FOURCC (thuộc tính 6) và
buffer size (38). Worker dùng định dạng mặc định của webcam và thử mở thiết bị
bốn lần nếu VMware vừa chuyển kết nối USB. Nếu vẫn báo không mở được
`/dev/video0`, kiểm tra webcam đã gắn vào máy ảo và ứng dụng khác đã nhả thiết bị.

**Giao diện báo cáo: một cửa sổ với camera lớn ở trên và 5 đèn ở dưới.**
Bản hiện hành ghép hai vùng theo ảnh bố cục mới. Camera giữ toàn khung hình,
không thu nhỏ vào góc; thanh chia ngang kéo được để tăng vùng nhận dạng.
Cửa sổ dùng diện tích làm việc của màn hình, hỗ trợ phóng to và lưu PNG để
chèn báo cáo. Sơ đồ mạng Cooja vẫn hoạt động phía sau. Thanh nút ngang đã bỏ
để ảnh camera rộng hơn; điều khiển bằng phím trong cửa sổ báo cáo:

- `TOTAL` là số ngón đang đếm, `Hand A/B` là số trên từng bàn tay được theo dõi.
- `Candidate` là lệnh dự kiến, chưa có nghĩa đèn đã thực hiện. Xem `ACK x/y` để biết số đèn đã xác nhận.
- `A`: chọn tất cả 5 đèn. `1`–`5` hoặc `Z X C V B`: chọn Light 1–5 (mote 3–7).
- `E`: bật/tạm dừng gửi dữ liệu (bản 32-bit khởi đầu ở preview).
- `[` và `]`: giảm/tăng bước sáng; mặc định 20. Ký hiệu 6 luôn tác động toàn nhóm.
- `Q`/Esc: dừng camera. Khi đầu vào mất, không phát lại frame/lệnh cũ.

Preview giữ kích thước gốc 640×480 trên bản 32-bit (tối đa 960×720 ở backend
khác), JPEG chất lượng cao và hiển thị đúng tỷ lệ. Chỉ frame đặc trưng hợp lệ
mới được đưa vào Edge. Mốc nhận dạng vẫn được ghi và gửi trước khi dựng hình;
IN/OUT/Cam → Light và CSV dùng phép đo hiện có. Mặc định `--ui cooja` mở giao diện
chung; thêm `--ui separate` nếu cần cửa sổ camera OpenCV riêng.

Nhấn Ctrl+S để lưu ảnh vào thư mục `runtime/` của dự án. Ảnh
báo cáo tối thiểu 1280×960, có đủ vùng camera và 5 đèn ngay cả khi màn hình
máy ảo nhỏ. F11 phóng to cửa sổ; kéo thanh chia để đổi kích thước vùng camera.
Khi camera chưa chạy hoặc mất
kết nối, trạng thái chờ/stale được ghi rõ và không tạo số đo giả.

Nếu màn hình báo `PREVIEW - COOJA NOT READY`, nhận dạng và điểm khớp vẫn hiển thị nhưng chưa gửi đặc trưng vào mô phỏng. Chờ READY, kiểm tra đúng launcher và mô phỏng có đang chạy không.

## 4. Demo tính linh hoạt

Chọn một đèn bằng `Z`. Giơ riêng lần lượt ngón cái, trỏ, giữa, áp út hoặc út: mỗi cách đều cho tổng 1. Nắm tay trước khi thử lại cùng lệnh. Thử một ngón mỗi tay: tổng 2. Thử ba ngón bất kỳ trên một tay, rồi hai ngón tay này cộng một ngón tay kia: đều là tổng 3.

Thử số 6 theo 5+1, 4+2 và 3+3. Trong khi vẫn giữ tổng 6, đổi cách chia giữa hai tay: chỉ có một lần toggle. Nắm lại ít nhất 0,20 giây rồi giơ 6 mới tạo lần toggle tiếp theo.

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

## 7. Đo thời gian camera → từng node (bản cập nhật 07/12/2026)

**Bảng tổng hợp trong Cooja (05/12/2026):** bản camera tự mở cửa sổ
`BTL | Camera + 5 lights | Input / Output timing` đi cùng Cooja. Bảng nền
tối có 5 ô Light 1–5 như hình tham chiếu: camera/đầu vào Edge, trạng thái đèn,
độ sáng, mode, ACK, hop, thống kê phiên và thời gian đo. Bảng chỉ quan sát dữ
liệu; camera lớn nằm trên bảng 5 đèn. Quy tắc giữ 0,25 giây, nhả 0,20 giây;
Edge gửi từng yêu cầu CoAP có xác nhận, không nghỉ thêm 250 ms giữa các đèn.
`demo_camera.csc` cần được sinh lại để chứa mã bảng mới.

Khởi động lại Cooja qua `bash tools/run_camera_demo.sh ~/contiki` để sinh lại
`demo_camera.csc` và biên dịch firmware mới, rồi chạy camera như trên. Giao diện
chung hiển thị `Cam -> Light ... ms` riêng cho từng Light 1–5; Light 1–5 tương
ứng mote 3–7. Thời gian chi tiết nằm trong bảng và CSV, để nhãn dưới mote gọn.

Trong cửa sổ **Network** của Cooja, mote Edge tự phát `Role=EDGE | AI ready`,
`Gesture=6 (3 + 3)` và `ACK=5/5`; Root phát `Role=RPL ROOT`; từng đèn tự phát
`Light=1 | ON` và `Level=50% | Mode 1` theo trạng thái thật của mote. Mỗi lần
Edge gửi lệnh CoAP, mũi tên xanh Edge → Root và Edge → các đích xuất hiện;
sang cử chỉ mới, những mũi tên đến đèn cũ được xóa. Mũi tên đến đèn biểu diễn
**đích lệnh**, không biểu diễn từng hop vô tuyến. `demo_camera.csc` đã bật
**View → Mote relations**. Sơ đồ lấy
`#A`/`#L` trực tiếp từ firmware, hoạt động độc lập với cửa sổ báo cáo.

Trong **từng ô đèn của bảng đi cùng Cooja**:

- `IN HH:mm:ss.SSS`: thời điểm có kết quả nhận dạng của frame đầu chuỗi cử chỉ.
- `OUT HH:mm:ss.SSS`: thời điểm quan sát node nhận và áp dụng lệnh.
- **`Cam -> Light N ... ms`**: khoảng thời gian từ cùng mốc nhận dạng camera đến
  đầu ra của chính node N; mỗi đèn có số đo riêng, không cộng thời gian của
  những đèn khác hay lấy RTT thay thế. Góc trên chỉ đếm số node đã đo/nhận.
- `In sim` / `Out sim`: hai mốc theo đồng hồ mô phỏng. `Net` và `RTT` cũng là
  thời gian mô phỏng; `Cam -> Light` là thời gian thực. Dòng `AI` là thời gian xử lý
  mẫu camera riêng, không được cộng thêm vào thời gian nhận dạng → node.

`ACK rate (completed)` chỉ tính các lượt lệnh đã kết thúc. Trạng thái đèn được
cập nhật từ log khởi tạo/APPLY/ACK, nên node đã nhận nhưng mất ACK vẫn hiện đúng
trạng thái và thời gian. Dữ liệu chưa có hiển thị `--`; không tạo số 0 giả.
Màn hình nhỏ dùng cỡ chữ gọn và thanh cuộn khi cần. Nếu tự đóng bảng, mở lại
mô phỏng bằng launcher để tạo lại. Chế độ `-nogui` vẫn đo và
lưu CSV, không tạo cửa sổ.

- Mốc bắt đầu: lúc camera có kết quả nhận dạng của **frame đầu tiên trong chuỗi
  cử chỉ ổn định được Edge chấp nhận**. Tính cả giữ 0,25 giây, chuyển file cục bộ
  và truyền mạng. Không tính xử lý AI trước kết quả đầu tiên.
- Mốc kết thúc: lần đầu node đích ghi `BTL,APPLY` sau khi nhận và áp dụng lệnh
  CoAP hợp lệ. Không dùng thời điểm ACK quay về Edge làm thời điểm node nhận.
- `RX x/y` là số node đã nhận; `ACK x/y` là số phản hồi đã về. Node đã nhận nhưng
  mất ACK vẫn có số đo; node chưa nhận hiển thị chờ/timeout, không ghi 0 ms.
- Mỗi phiên lưu `runtime/latency-<session>.csv`, một dòng cho mỗi node đích của
  mỗi cử chỉ khi lượt lệnh kết thúc. Đường dẫn xuất hiện ở `LATENCY_CSV` trong
  ScriptRunner; các dòng `LATENCY` cũng chứa số liệu. Phiên mới có file mới.

| Cột CSV | Ý nghĩa |
|---|---|
| `trial`, `frame`, `start_frame`, `node`, `seq` | Ghép đúng cử chỉ, frame kích hoạt, frame bắt đầu và lệnh tới node |
| `camera_to_node_ms` | Thời gian thực từ cùng nhận dạng đầu chuỗi tới node tương ứng, không cộng node trước |
| `trigger_to_node_ms` | Thời gian thực từ nhận dạng frame kích hoạt sau khi đã giữ ổn định tới node |
| `input_to_node_sim_ms` | Thời gian mô phỏng từ khi Cooja đưa frame đầu chuỗi vào Edge tới node |
| `network_ms` | Thời gian mô phỏng từ `BTL,SEND` tới `BTL,APPLY` đầu tiên |
| `rtt_ms` | Thời gian mô phỏng từ `BTL,SEND` tới ACK hợp lệ |
| `received`, `confirmed`, `outcome` | Phân biệt nhận lệnh, nhận ACK và mất phản hồi |

Các cột thiếu dữ liệu để trống. Đầu vào kiểm thử/camera cũ không có mốc nhận
dạng dùng `timing_source=publish` và nhãn `Publish`; số đo bắt đầu tại lúc ghi
mailbox. Thời gian thực được neo bằng đồng hồ máy tại lần đọc frame rồi đếm
bằng đồng hồ đơn điệu Java; thời gian mô phỏng dùng đồng hồ chung Cooja.
Không trừ trực tiếp hai loại đồng hồ. Dừng mô phỏng hoặc VM chạy chậm sẽ kéo
dài thời gian thực. Mốc nhận dựa trên quan sát log của mô phỏng, không phải
thời điểm LED được vẽ lại (LED có chu kỳ cập nhật riêng).

Lệnh nhóm dùng năm giao dịch CoAP riêng, giữ tối đa một yêu cầu đang chờ ACK để
tránh tranh chấp làm mote xa không nhận tín hiệu. Mỗi đèn vẫn có thời gian riêng
từ cùng mốc camera; đèn nhận sau có thể chậm hơn do lịch truyền thực tế, không
phải do cộng số của đèn trước. Phép đo vẫn hoạt động khi đóng cửa sổ Network;
sơ đồ vẫn cập nhật từ mote khi đóng cửa sổ báo cáo.

Kiểm tra logic bằng `bash tools/test_all.sh`; kiểm tra đường truyền thực trong
Cooja bằng `python3 tests/smoke_camera_local.py ~/contiki`. Kết quả cũ bên dưới
không phải số đo độ trễ camera của bản cập nhật này.

## Mã nguồn và kết quả

| File | Vai trò |
|---|---|
| `camera/vision.py` | Landmark → từng ngón duỗi/gập → hai bitmask → tổng |
| `camera/app.py` | Webcam/video, khung tay, số đếm, chọn đèn và hiển thị ACK |
| `camera/local_io.py` | File cục bộ cùng Linux, kiểm tra phiên/tình trạng kết nối |
| `tools/camera_local.js` | Cooja đọc frame mới, đưa vào Edge bằng giao diện nội bộ, trả trạng thái |
| `tools/camera_latency.js`, `camera/latency_view.py` | Ghép frame/lệnh/node, đo độ trễ và hiển thị; CSV riêng từng phiên |
| `tools/camera_dashboard.js`, `camera_dashboard_model.js` | Cửa sổ báo cáo: camera lớn, 5 đèn, đầu vào/đầu ra, tổng thời gian và thống kê |
| `camera/cooja_view.py`, `tools/camera_view.js` | Preview/metadata/nút điều khiển, tách khỏi đầu vào cảm biến và phép đo |
| `camera/window_layout.py` | Giữ toàn ảnh và bố trí cửa sổ ở chế độ OpenCV riêng tùy chọn |
| `firmware/finger-stream.c` | Đếm tổng, giữ ổn định, chống lặp, bỏ đầu vào khi bận |
| `firmware/edge-camera.c` | Đầu vào camera → CoAP của gói mạng tích hợp |
| `firmware/gesture.c`, `gesture-data.c`, `edge-mock.c` | Thuật toán cửa sổ và dữ liệu mô phỏng linh hoạt |
| `firmware/rpl-root.c`, `light-stub.c`, `command-protocol.c` | Root, mô hình đèn và giao thức `/light/cmd` |

Kết quả hiện hành ở `results/VERIFICATION.md`. Tài liệu/số liệu trước thay đổi nằm trong `archive/`; không dùng chúng để kết luận độ chính xác camera của bản này. Mô hình đèn giữ quy tắc cũ: tăng/giảm brightness không tự thay on/off; LED Cooja biểu diễn trạng thái, không thể hiện PWM thật.
