# Kiểm chứng phiên bản ngón tay linh hoạt + camera Linux

## Ảnh lỗi webcam OpenCV 2.4 — 07/12/2026

- Ảnh người dùng: lượt đầu `Cannot open /dev/video0`; lượt sau camera mở được
  nhưng V4L báo không hỗ trợ thuộc tính 6 (FOURCC) và 38 (buffer size).
- Worker thử mở camera bốn lần, cách nhau 0,5 giây; trên OpenCV 2.4 chỉ đặt
  chiều rộng, cao và FPS. Dùng định dạng mặc định của thiết bị, không gọi
  hai thuộc tính gây `HIGHGUI ERROR`. Dữ liệu nhận dạng vẫn đi stdout JSON.
- `tests/test_window_layout.py` (7 bài) đạt với camera giả, gồm thất bại mở
  tạm thời và phân biệt cấu hình OpenCV 2.4/4.x. Chưa kiểm thử webcam USB thật
  trên VM sau bản sửa; nếu `/dev/video0` không tồn tại hoặc bị ứng dụng khác
  chiếm, code không thể tự kết nối thiết bị vào VMware.

## Khắc phục mote nhận tín hiệu — 07/12/2026

- Đã xem video `2026-12-07 13-26-02.mkv` (83,95 s): Light 3 / mote 5 giữ
  `OFF / PENDING`, còn bốn đèn khác có ACK; lượt nhóm chỉ đạt RX/ACK 4/5 rồi
  Edge tiếp tục BUSY khi người dùng đổi số ngón.
- Phiên trước khởi chạy 5 yêu cầu CoAP cùng lúc. Contiki classic 3.0 dùng một
  Erbium CoAP engine trên mote Edge; bản sửa chỉ giữ một yêu cầu CON đang chờ,
  gửi node tiếp theo ngay sau ACK/timeout, không thêm nghỉ 250 ms. Cấu hình
  transaction trở về mặc định 4 slot. Thời gian hiển thị vẫn dùng cùng mốc
  nhận dạng cho mọi đèn và APPLY riêng từng đèn.
- Bài smoke mạng 40/40 trong các mục lịch sử là bằng chứng cho cách gửi tuần tự
  có khoảng nghỉ. Bản sửa này chưa được chạy lại trong VM thật; cần kiểm tra
  bằng `python3 tests/smoke_camera_local.py ~/contiki` và thử webcam trực tiếp.

## Cập nhật độ trễ riêng từng đèn — 07/12/2026 (bản trước)

- Edge bắt đầu năm giao dịch CoAP đến Light 1–5 độc lập trong một cử chỉ nhóm;
  không đợi ACK của đèn trước hoặc thêm khoảng nghỉ 250 ms giữa các đèn.
  Biên dịch kiểm tra cú pháp `edge-camera.c` với đúng header Contiki classic 3.0
  đã đạt. Chưa chạy mạng Cooja thật với firmware mới trong VM.
- Collector ghép mỗi `BTL,APPLY` với `seq`/`trial` của chính node và cùng mốc
  nhận dạng camera, nên CSV và ô đèn có thời gian `Cam -> Light N` riêng. `Net`
  và `RTT` theo đồng hồ mô phỏng; không cộng thời gian các đèn.
- Đã bỏ thanh nút ngang của cửa sổ báo cáo, giữ ảnh camera lớn, 5 ô đèn và phím
  điều khiển. Nhãn sơ đồ lấy trạng thái từ `BTL,STATE`/`BTL,APPLY`: khởi tạo
  OFF, Level=70%, Mode 0 rồi đổi theo lệnh thực. Ảnh preview sinh từ fixture.
- Worker 32-bit dùng landmark bàn tay để theo dõi vùng ảnh giữa các lần quét
  palm; chu kỳ quét lại khi một tay là 4 frame, khi mất tracking quét ngay.
  Gate giữ 250 ms, nhả 200 ms; kiểm thử logic bằng dữ liệu giả lập, chưa đo FPS
  hoặc độ trễ nhận dạng trên webcam thật của VM.
- Đã chạy riêng các bài kiểm thử C/Python/JS trong `tools/test_all.sh`, kiểm tra
  cú pháp Python và `tests/render_camera_dashboard.js` trên Java 8/Nashorn/Swing.
  Bài render
  kiểm tra không có thanh nút, camera lớn, năm thời gian độc lập và xuất PNG.
  Các số trong fixture/ảnh preview không phải số đo của webcam hoặc mạng thật.

Các mục 05/12/2026 trở xuống là lịch sử của giao diện/cơ chế trước bản cập nhật.

## Giao diện báo cáo camera lớn và 5 đèn — 05/12/2026 (đã cập nhật 07/12)

- Cửa sổ chung có camera lớn ở trên và bảng 5 đèn ở dưới theo bố cục mới.
  Thanh chia kéo được, F11 phóng to; đèn/target/step/mode nhận dạng hiện rõ.
- Preview giữ ảnh gốc 640×480 (tối đa 960×720), không crop và không thu nhỏ
  thành ô góc. Nút điều khiển/phím cũ, ACK, IN/OUT/Total và CSV giữ nguyên.
- `tests/render_camera_dashboard.js` đạt `DASHBOARD_REPORT_SWING_PASS` với
  Java 8/Nashorn/Swing thật: camera đúng tỷ lệ và ít nhất 400×300 khi cửa sổ
  1136×820, ít nhất 640×480 trên 1920×1080; đổi tỷ lệ không bị reset bởi dữ
  liệu; kiểm tra nút/phím, camera stale/ảnh lỗi, mất ACK và lifecycle.
- `Save PNG`/Ctrl+S thực sự ghi file trên host, ảnh báo cáo tối thiểu
  1280×960 có đủ 5 đèn ngay cả khi cửa sổ 1024×600. Sau export, cỡ cửa sổ,
  thanh chia và vị trí cuộn được giữ. I/O PNG ở thread riêng.
- `tests/test_window_layout.py` (5 bài), `tests/test_cooja_view.py` (5 bài),
  timestamp (7 bài), camera (5 bài), Node model/mailbox/collector/vòng lặp
  đều đạt. Default live không mở thêm OpenCV; `--ui separate` còn tùy chọn.
- `dashboard_report_preview.png` và `dashboard_report_export.png` dùng ảnh
  landmark giả lập và dữ liệu kiểm thử. Chưa chạy webcam thật cùng Cooja
  trong VM i686 cho giao diện báo cáo này.

## Tách hai cửa sổ theo video — 05/12/2026 (đã thay thế)

- Đã xem các mốc 8, 60 và 110 giây của video `2026-11-29 14-05-00.mkv`:
  webcam OpenCV riêng, bảng nền tối 5 đèn riêng và Cooja ở phía sau. Bản hiện
  hành giữ đúng cách tách phần này, bổ sung IN/OUT/Total theo phép đo đã có.
- `tests/render_camera_dashboard.js` đạt `DASHBOARD_SEPARATE_SWING_PASS` bằng
  Java 8/Nashorn/Swing thật: bảng là JFrame, không có webcam/nút điều khiển
  camera; 5 ô đèn; layout hai cửa sổ không chồng lấn trên màn hình 1136×590
  và 1920×1080; thay phiên, đóng bảng, mất ACK; ảnh render không rỗng.
- `dashboard_separate_preview.png`, `dashboard_separate_small.png` và
  `dashboard_separate_lost_ack.png` đã được render bằng dữ liệu kiểm thử và
  kiểm tra bố cục. Đây không phải ảnh/chỉ số đo webcam trong VM.
- `tests/test_window_layout.py` (4 bài) đạt: chỉ đặt vị trí một lần mỗi
  layout/phiên, bỏ layout sai, giữ toàn ảnh và thử vòng lặp camera 32-bit
  bằng OpenCV giả; cửa sổ riêng nhận phím E rồi mới gửi đúng 1 mẫu đo.
- Camera/timestamp/mailbox/model/collector/vòng lặp file tiếp tục đạt.
  Không còn JPEG hay nút điều khiển gửi từ bảng trong đường chạy live.
- Chưa chạy toàn bộ hai cửa sổ với camera USB và Cooja thật trên VM i686.

## Camera trong cùng bảng thời gian — 05/12/2026 (đã thay thế)

- Cửa sổ `BTL | Camera + Light input/output timing` có webcam ở trên trái,
  các nút Enable/Pause/All/L1–L5/bước sáng/Stop camera ở trên phải và 5 ô thời
  gian bên dưới. Không cần xếp camera OpenCV và Cooja thành hai cửa sổ.
- Java 8/Nashorn/Swing thật: `tests/render_camera_dashboard.js` đạt
  `DASHBOARD_SWING_PASS`; bố cục 1024×500 và 900×530 không cắt chữ, giữ toàn
  khung camera khi đổi kích thước. Kiểm tra ảnh lỗi/thiếu/stale không làm dừng
  bảng thời gian, điều khiển qua nút và thay phiên/đóng bảng.
- `tests/test_cooja_view.py` (4 bài), `tests/test_camera_view.js` và vòng lặp
  `tests/test_camera_local.js` đạt: preview khi tạm dừng hoặc đang warmup không
  gửi frame cảm biến; phiên cũ không nhận controls; thao tác bấm liên tiếp
  chờ xác nhận camera, không ghi đè lệnh chưa đọc; stale/closed hiển thị rõ.
- Các kiểm thử timestamp (7 bài), camera (5 bài), model bảng, collector độ
  trễ và cấu hình tiếp tục đạt. Tín hiệu nhận dạng vẫn được xuất trước phần
  dựng preview, dữ liệu JPEG không đi vào gate hoặc giao thức CoAP.
- Ảnh `dashboard_preview_500.png`, `dashboard_preview_900.png` là ảnh UI với
  preview giả lập và dữ liệu kiểm thử, không phải ảnh webcam hay số đo RF.
  Chưa chạy toàn bộ camera/Contiki trong máy ảo i686 cho bản ghép cửa sổ này.

## Bảng trong Cooja — 05/12/2026

- Thêm bảng Swing `JInternalFrame` vào desktop của Cooja, đủ 5 đèn, mốc IN/OUT
  và Total theo ms; tách thời gian thực với mô phỏng. Dữ liệu lấy từ collector
  và log firmware, không thay cơ chế nhận dạng/gửi lệnh.
- `tests/render_camera_dashboard.js` chạy bằng Java 8u162/Nashorn/Swing thật
  trên Windows, với Cooja desktop/lifecycle và dữ liệu lệnh được giả lập.
  Kiểm tra tạo bảng, cập nhật mới nhất, thay phiên, gỡ mô phỏng, đóng thủ công,
  headless và chữ không bị cắt ở 900/1024 px. Kết quả: `DASHBOARD_SWING_PASS`.
- Ảnh `dashboard_preview.png`, `dashboard_preview_900.png` và
  `dashboard_preview_lost_ack.png` là ảnh render UI bằng dữ liệu kiểm thử,
  **không phải số đo webcam/mạng thực tế**.
- Kiểm thử Node: model bảng, vòng lặp camera, collector độ trễ đều đạt; Python:
  camera (5 bài), timestamp/metadata (7 bài), legacy bridge đều đạt.
- Chưa chạy toàn bộ Contiki/Cooja và webcam thật trên VM i686 cho bản này.
  Phần Java/Swing đã kiểm tra riêng, không thay thế kiểm thử mạng bằng
  `python3 tests/smoke_camera_local.py ~/contiki`.

Chạy lại phần UI bằng Java 8: `jjs tests/render_camera_dashboard.js` từ thư mục
dự án. Bài này không mở cửa sổ desktop bên ngoài Cooja; nó render thành PNG.

## Bổ sung đo độ trễ — 04/12/2026

Đã chạy kiểm thử trên Windows với GCC, Python và Node.js cho thay đổi đo thời
gian camera → node. Kết quả đạt:

- C core (600 lượt dữ liệu tổng hợp, 1.024 mask), protocol/ACK và finger gate;
  gate kiểm tra frame bắt đầu khi busy, mất mẫu, đổi target/step hoặc đổi cách
  chia ngón nhưng giữ nguyên tổng. Biên dịch với `-Wall -Wextra -Werror`.
- `test_camera.py` (5 bài), `test_camera_timing.py` (6 bài), legacy bridge và
  AI mailbox (1.024 mask). Timestamp nhận dạng được giữ qua worker/mailbox;
  không dùng timestamp chụp ảnh thay cho kết quả nhận dạng.
- `test_metrics.js`, `test_camera_latency.js`, `test_camera_local.js`: tách hai
  đồng hồ; mốc giữ 600 ms; trùng APPLY; mất ACK; không nhận lệnh; thiếu timestamp;
  phiên mới; frame 0; đồng hồ hệ thống thay đổi; kết quả cũ tới muộn; CSV và nhãn.
  Bài tích hợp chạy vòng lặp script thật với mô hình giả Java/files/Cooja.
- `test_scenarios.py`: cấu hình camera nhúng đủ ba script mới, bật skin thuộc
  tính và giữ đường dẫn/role hợp lệ. Đã sinh lại `demo_camera.csc`.
- Kiểm tra cú pháp Python cho các file camera/script có sửa.

Chưa chạy firmware mới trong Cooja/Java 8 hoặc webcam thật trên VM i686 trong
lượt này; máy Windows hiện tại không có Java/Cooja sẵn dùng. Các kiểm thử trên
không phải số đo độ trễ thực tế và không xác minh hiển thị Java bằng mắt.
Phần cập nhật nhãn sơ đồ dùng API thuộc tính Contiki 3.0, có fallback tiếp tục
đo/xuất CSV nếu bản Cooja khác không hỗ trợ.

Chạy lại kiểm thử host: `bash tools/test_all.sh`. Trong Linux có Contiki, dùng
`python3 tests/smoke_camera_local.py ~/contiki`; bài smoke đã bổ sung đối chiếu
40 dòng CSV, APPLY/ACK và thứ tự các mốc thời gian.

**Các số liệu mạng/AI ở mục 1–5 bên dưới là kết quả lịch sử của phiên bản trước,
không được coi là kết quả chạy cơ chế đo độ trễ mới.**

## 1. Quy tắc đếm và thuật toán

Đã duyệt toàn bộ **1.024 tổ hợp bitmask của 10 ngón**. Trong đó 847 tổ hợp có tổng 1–6 đều trả đúng nhãn tương ứng; tổng 0 hoặc 7–10 không phát lệnh. Không ràng buộc bộ ngón hay cách chia giữa hai tay.

`tests/test_core.c` kiểm tra bộ phân loại cửa sổ, bao gồm chuyển tay khi tổng không đổi. `tests/test_finger_stream.c` kiểm tra gate live: tất cả 1.024 mask, giữ đủ 600 ms, không lặp khi giữ, 3+3/4+2/5+1, tạm mất đầu vào, trạng thái bận và quy tắc cái+út = 2.

`tests/test_camera.py` có 5 nhóm kiểm thử: tất cả mask; góc/rotation; hình học 32 tổ hợp từng ngón ở bốn góc quay; fallback hình chiếu 2D; file cục bộ và trạng thái quá hạn. Các fixture hình học kiểm tra thuật toán trên landmark, không thay thế đánh giá trên ảnh thật.

Đã chạy C với AddressSanitizer/UndefinedBehaviorSanitizer (LeakSanitizer tắt do môi trường thực thi), kiểm thử codec/ACK và bộ đo. Kết quả ở `host_tests.txt`.

## 2. Luồng nhập camera cục bộ → mạng Cooja

Chạy `tests/smoke_camera_local.py` với firmware `edge-camera.c`, file frame/status thực và Cooja Contiki 3.0. Đầu vào kiểm thử là mask do script sinh; Edge, CoAP, RPL và mô hình đèn đều chạy thật trong mô phỏng.

- 16 lượt cử chỉ; **40/40 yêu cầu CoAP có APPLY và ACK hợp lệ**.
- Kiểm tra riêng từng ngón của một tay để cho tổng 1; cái+út cho tổng 2; các tổng phân bố trên hai tay.
- Kiểm tra số 6 với đủ 5+1, 4+2, 3+3, 2+4, 1+5.
- Khi vẫn giữ tổng 6, chuyển 5+1 → 4+2 → 3+3 không tạo thêm lần toggle.
- Tổng 7 và 10 không tạo lệnh; thao tác chọn một đèn và ALL đều được kiểm tra.

Log: `camera_local/COOJA.testlog`, `camera_local/console.log`, `camera_local/verification.txt`. Không có Windows/TCP/Serial Socket trong đường đầu vào này. Đã kiểm tra nguồn Root, Light, codec CoAP và mô hình đèn giữ nguyên byte so với bản tích hợp trước.

## 3. Chạy lại mô phỏng với bộ ngón linh hoạt

| Bố trí | Tải UDP, gói/s | Gesture | ACK/lệnh | RTT trung bình, ms | Hop |
|---|---:|---:|---:|---:|---|
| 1hop | 0 | 30 | 50/50 | 44.114 | 2 |
| 1hop | 20 | 30 | 50/50 | 275.924 | 2 |
| multihop | 0 | 30 | 50/50 | 71.427 | 2–4 |
| multihop | 20 | 30 | 50/50 | 1538.073 | 2–4 |

Nguồn là log chạy mới trong `flexible_synthetic/`, với dấu phiên bản đầu vào `FLEXIBLE_V4`, seed 101, data seed 2026, noise 10 và MOCK_COMMANDS=0. Mỗi ca có state_errors=0. Như vậy bốn ca mô phỏng có 200/200 ACK; cộng luồng nhập camera cục bộ là 240/240 trong phạm vi các ca đã chạy.

Tỷ lệ trên là kết quả các ca kiểm thử này, không phải bảo đảm mọi điều kiện mạng hay camera. Topology có tên 1hop vẫn đo được 2 hop do đường RPL qua root. Ca multihop tải 20 có RTT cực đại khoảng 26,9 giây; ACK đầy đủ không đồng nghĩa mọi lệnh đều phản hồi nhanh.

## 4. Video tham khảo

Đã chạy MediaPipe Tasks `0.10.21`, OpenCV `4.11.0.86`, NumPy `1.26.4` trên Python `3.12.14` với video người dùng gửi. Lấy mỗi 12 frame (5 frame/giây từ video 60 FPS), crop vùng video ở x=705, y=120, w=500, h=880; xử lý **217 frame** và xuất bảng `offline_reference_counts.csv`. Đã xem kết quả vẽ khung tay/số đếm; một khung mở bàn tay tại khoảng 12 giây hiển thị tổng 5 đúng với hình quan sát.

Video chứa nhiều cảnh người nói, chữ và mã nguồn, không có nhãn đúng cho mỗi frame; bảng đếm không được xem là số liệu accuracy. Video offline không gửi lệnh điều khiển. **Chưa kiểm thử webcam USB thật trên máy ảo của người dùng**; điều kiện cuối cùng để chạy live là Linux nhận webcam, đủ thư viện và có desktop cho cửa sổ OpenCV.

## 5. Môi trường và khả năng chạy lại

Contiki classic 3.0, commit `248770b0850495cce651aecc941b3c27e7dd4141`; Cooja native motes; JDK Temurin 8u472; GCC 14.2 trên Linux x86-64. Cây nguồn Contiki không bị sửa. Cờ tương thích nằm trong Makefile dự án.

```bash
bash tools/test_all.sh
bash tools/run_smoke.sh ~/contiki
python3 tests/smoke_camera_local.py ~/contiki
```

Chạy live bằng `tools/run_camera_demo.sh` và `tools/run_camera.sh` theo README. File CSC nằm trong thư mục kết quả lưu đường dẫn môi trường lúc đo; để chạy ở máy khác, dùng script sinh lại. Tài liệu/số liệu cũ đã chuyển vào `archive/integrated_before_flexible_camera`.

## 6. Nhãn và mũi tên trong Network (07/12/2026)

Video `2026-12-07 13-46-50.mkv` cho thấy nhãn Delay/Net bị chồng chữ và không
có mũi tên xanh. Đối chiếu mã nguồn Contiki classic 3.0: `Visualizer.setConfigXML`
tắt `Mote relations` nếu CSC không chứa `<moterelations>`; `Mote2MoteRelations`
đọc `#L` từ log của mote, còn `MoteAttributes` đọc `#A`. Đã bật tùy chọn này
trong CSC camera, cho firmware Edge phát mũi tên xanh đến Root và theo đích CoAP đang gửi,
và cho Root/Edge/Light tự phát nhãn gọn. Script dashboard không ghi nhãn hay
mũi tên của Network; số đo riêng từng Light vẫn ở báo cáo và CSV.

Đã chạy kiểm tra cú pháp ba firmware camera/root/light với header Contiki 3.0,
xác nhận `TCPIP_CONF_ANNOTATE_TRANSMISSIONS=0` qua tiền xử lý, và chạy đạt
`test_scenarios.py`, `test_camera_local.js`, `test_camera_latency.js`,
`test_camera_timing.py`, `test_camera_dashboard_model.js`, `test_camera_view.js`,
`test_camera.py`, `test_window_layout.py`. Chưa chụp/kiểm tra trực quan bản
Cooja đang chạy trong máy ảo sau khi chép các file sửa vào đó.
