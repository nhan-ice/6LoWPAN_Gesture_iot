# Khắc phục mở webcam trên OpenCV 2.4 — 07/12/2026

- Khi VMware vừa kết nối camera, worker thử mở `/dev/videoN` bốn lần thay vì
  thoát ngay sau một lần thất bại. Nếu vẫn không mở, thông báo rõ thiết bị
  hoặc ứng dụng khác đang giữ webcam cần được xử lý trong VM.
- Backend V4L/OpenCV 2.4 không hỗ trợ thuộc tính FOURCC (6) và buffer size (38)
  như ảnh người dùng gửi. Worker bỏ hai lệnh đặt này và mặc định `--fourcc AUTO`;
  độ rộng, cao và FPS tiếp tục được cấu hình. Luồng JSON nhận dạng giữ nguyên.
- Thêm kiểm thử thiết bị giả: mở thất bại rồi thành công và danh sách thuộc tính
  của OpenCV 2.4 so với bản mới.

# Khắc phục mote mất tín hiệu — 07/12/2026

- Video `2026-12-07 13-26-02.mkv`: Light 3 / mote 5 giữ `OFF / PENDING` khi
  bốn đèn khác nhận ACK; bảng kẹt `BUSY` và cử chỉ mới không được phát.
- Giới hạn Edge còn một giao dịch CoAP CON đang chờ; sau khi ACK hoặc timeout
  mới gửi node tiếp theo. Bỏ khoảng nghỉ 250 ms cũ. Đây là cách gửi đã đạt
  40/40 APPLY/ACK trong bài smoke Cooja trước khi mở 5 giao dịch đồng thời.
- Mỗi đèn tiếp tục tính `Cam -> Light N` từ cùng kết quả nhận dạng camera tới
  APPLY của chính nó; không cộng số đo trước. Nếu mote không nhận, ghi FAIL và
  kết thúc lượt để Edge tiếp tục nhận cử chỉ mới.

# Phản hồi nhanh và thời gian riêng từng light — 07/12/2026 (bản trước)

- Bỏ thanh nút ngang để camera lớn hơn; giữ phím E, A, 1–5/Z X C V B, [ ], Q/Esc,
  F11 và Ctrl+S lưu PNG. Bảng 5 đèn vẫn ở dưới camera.
- Mỗi Light hiển thị `Cam -> Light N` từ cùng mốc nhận dạng tới `BTL,APPLY` riêng.
  Edge khởi chạy năm giao dịch CoAP mà không chờ ACK từng node; không còn nghỉ
  250 ms sau mỗi đèn. CSV, IN/OUT, Net, RTT và kiểm tra ACK vẫn giữ riêng từng node.
- Gate camera giữ 250 ms, nhả 200 ms; worker i686 theo dõi ROI bàn tay giữa các
  lần quét Palm, giảm kiểm tra ảnh lặp. Giữ ngưỡng tuổi mẫu và hiển thị AI ms.
- Node Cooja hiện OFF / Level 70% / Mode 0 ngay từ log khởi tạo; khi `APPLY`
  tới, nhãn và LED đổi theo trạng thái thật. Edge hiện số ngón từng tay.
- Đối chiếu [repo tham khảo](https://github.com/nhan-ice/6LoWPAN_Gesture_iot)
  tại commit `0b991a9`; các quy tắc bitmask 1–6 và payload `/light/cmd` được giữ.
- Kiểm tra C với header Contiki 3.0, unit C/Python/JS, Java 8/Swing ảnh báo cáo;
  chưa đo webcam và mạng Cooja thật trong VM của người dùng.

# Giao diện báo cáo: camera lớn trên, 5 đèn dưới — 05/12/2026 (lịch sử)

- Ghép camera và bảng đèn trong một cửa sổ theo bố cục mới của người dùng;
  camera chiếm phần trên, không bị thu nhỏ vào góc. Có thanh chia kéo được.
- Giữ preview gốc 640×480, tối đa 960×720; nút điều khiển/phím và lưu ảnh PNG
  cho báo cáo. Giữ chế độ cửa sổ riêng bằng `--ui separate`.
- Giữ nguyên recognition timestamp, gate, CoAP, ACK và IN/OUT/Total/Net/RTT;
  ảnh preview không tạo tín hiệu đầu vào và không thay thế mốc nhận của node.

# Tách camera và bảng đèn theo video tham chiếu — 05/12/2026 (đã thay thế)

- Camera OpenCV và bảng Swing là hai cửa sổ riêng, bố cục nền tối 5 đèn theo
  video `2026-11-29 14-05-00.mkv`. Bỏ mặc định ghép webcam vào bảng.
- Tự chia vị trí camera bên trái, bảng bên phải theo màn hình; cho phép kéo
  và đổi kích thước. Phím điều khiển nằm trong cửa sổ camera.
- Giữ dữ liệu camera/Edge/ACK và IN/OUT/Total, Net/RTT cùng CSV. Metadata
  hiển thị không gửi thêm frame cảm biến hay đổi quy tắc giữ/nhả/gửi lệnh.

# Camera và bảng thời gian trong cùng cửa sổ — 05/12/2026 (đã thay thế)

- Nhúng webcam đã vẽ landmark vào bảng Cooja; bố trí phía trên 5 ô đèn, vừa
  màn hình máy ảo. Mặc định không mở thêm cửa sổ camera OpenCV.
- Thêm Enable/Pause, chọn All/L1–L5, bước sáng và Stop camera ngay trong bảng;
  điều khiển có phiên và xác nhận từng lần bấm, hỗ trợ phím tắt.
- Tách preview/controls khỏi frame cảm biến. Giữ mốc nhận dạng, phép đo
  IN/OUT/Total, gate và CoAP. Preview paused/stale/closed được ghi rõ.
- Giữ chế độ `--ui separate` cho cửa sổ camera riêng và video offline.

# Bảng tổng hợp bên trong Cooja — 05/12/2026

- Thêm bảng Swing nền tối, 5 ô Light như hình tham chiếu; tự mở trong Cooja
  với kịch bản camera, có thể di chuyển/đổi kích thước.
- Hiện IN/OUT, Total theo ms cho từng node, tổng thời gian tới các đèn đích,
  Net/RTT theo thời gian mô phỏng, camera/Edge, trạng thái đèn và thống kê ACK.
- Bổ sung log quan sát đầu vào/khởi tạo đèn và metadata AI, giữ phép đo, gate,
  payload CoAP và cách gửi lệnh hiện có. APPLY cập nhật đèn ngay cả khi mất ACK.
- Kiểm tra Java 8/Nashorn/Swing thật, bố cục 900/1024 px, thay phiên và đóng bảng;
  cập nhật kiểm thử tích hợp và sinh lại demo_camera.csc.

# Đo độ trễ camera tới từng node — 04/12/2026

- Ghi thời điểm nhận dạng ở hai backend camera và giữ qua bridge/mailbox.
- Edge trả frame đầu chuỗi ổn định và trial để ghép đúng từng lệnh/node.
- Tách thời gian thực camera → node, thời gian mô phỏng SEND → APPLY và RTT;
  nhận lần đầu, không cộng trùng khi truyền lại, không nhầm ACK với nhận lệnh.
- Hiển thị từng đèn trên camera/sơ đồ Cooja; lưu CSV riêng từng phiên, gồm cả
  node không nhận hoặc mất ACK. Sinh lại demo_camera.csc và bổ sung kiểm thử.
- Giữ payload CoAP và cách gửi nhóm tuần tự hiện có.

# AI toàn ảnh - bản tương thích i686

- Chạy hai graph model MediaPipe Hand Landmarker gốc bằng evaluator TFLite tương thích NumPy/OpenBLAS, không nhận dạng bằng contour.
- Bỏ ROI cố định và chụp nền, vẽ 21 landmark; giữ 2 bitmask thực và kiểm tra tuổi mẫu.
- Giữ SDK 64-bit, Cooja launcher đã sửa, sửa Bash 4.3 và fixture Node.js về ES5.
- Giữ nguyên firmware, local_io.py, camera_local.js và model; không thêm Windows bridge.
- Xem docs/HUONG_DAN_CAMERA_AI_32BIT.md và results/AI_32BIT_VERIFICATION.txt để biết kiểm thử/giới hạn.

# Camera và nhận dạng ngón linh hoạt

- Đếm tổng số ngón của cả hai tay cho mọi lệnh 1–6; số 6 nhận 5+1, 4+2, 3+3 và cách đổi tay.
- Loại bỏ quy tắc mask cái+út là 6. Bất kỳ một ngón nào duỗi đều tính là 1.
- Bộ mô phỏng chọn ngẫu nhiên bộ ngón trong cả 10 ngón; bộ phân loại không còn yêu cầu tay còn lại nắm hoặc cách chia tay cố định.
- Thêm camera Linux với landmark, skeleton, tổng số, lệnh dự kiến, chọn đèn và ACK.
- Gate live 600 ms, chống lặp khi giữ tay, thả 350 ms để lặp lại; bỏ cử chỉ đi qua trong lúc bận.
- Camera dùng file cục bộ cùng máy với Cooja; không nhập lại mã TCP/Serial Socket/Windows bridge từ CAMERA V7.
- Giữ nguyên gói mạng CoAP `/light/cmd`, Root–Edge–Light, chống lặp và phản hồi trạng thái đèn.
- Thêm kiểm thử toàn bộ 1.024 mask, hình học từng ngón, gate và luồng file cục bộ → CoAP → ACK.
- Tài liệu và số liệu tích hợp cũ chuyển vào `archive/integrated_before_flexible_camera`.
