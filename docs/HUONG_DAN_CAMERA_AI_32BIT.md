# BTL AI Full-frame - Contiki 3.0 / Ubuntu 16.04 i686

## 1. Hai backend, cùng model AI

- IoT Demo i686: Python 2.7 hệ thống, OpenCV 2.4, NumPy, OpenBLAS (khuyến nghị).
  `portable_tflite.py` chạy đúng các toán tử cần thiết của hai model TFLite trong
  `camera/models/hand_landmarker.task` bằng số học float32 (trọng số FP16 được mở rộng).
  Đây là bộ suy luận CNN riêng, KHÔNG phải SDK MediaPipe/TensorFlow Lite/JAX chính thức.
- Linux x86-64 tương thích: `camera/app.py` dùng MediaPipe Tasks gốc, và bộ pin
  `camera/requirements.txt` vẫn được giữ nguyên. Không cài bộ pin này vào i686.
- Model gồm Palm Detector (192x192 RGB) và Hand Landmark (224x224 RGB, 21 điểm
  ảnh + 21 điểm thế giới). Tự dò bàn tay trên toàn ảnh, rồi crop nội bộ theo kết
  quả AI. Không có vùng vàng cố định, không cần chụp nền, không đếm contour.
- JAX/JAXLIB không phải model nhận dạng tay. Bản chạy 32-bit không import chúng.
  Không tuyên bố GPU/CUDA hay tăng tốc phần cứng ngoài CPU: OpenBLAS tối ưu phép
  nhân ma trận trên CPU. Không cần mạng để tải model.
- Thuật toán đếm ngón tiếp tục dùng FingerTracker (góc khớp + độ duỗi + hysteresis,
  đa số trên 3 mẫu). Hai bitmask đúng theo từng ngón, không ép 5+1. Mô phỏng chỉ
  nhận lệnh tổng 1..6, giữ 0.25s; nhả 0.20s; không nhân đôi lệnh khi tổng giữ nguyên.

Nguồn: https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker
File model và giấy phép nằm trong project. SHA256 được xác minh trước nạp.
PyPI: https://pypi.org/project/mediapipe/0.10.21/ ; https://pypi.org/project/jaxlib/0.4.35/

## 2. Chuẩn bị một lần (trong máy ảo IoT Demo đang dùng)

Đóng chương trình camera cũ. Khi thay mã firmware hoặc CSC, đóng Cooja trước
để lần chạy sau biên dịch và nạp đúng mã mới. Giữ thư mục
`.venv-camera` Python 3.11 đã cài; không cần pip install MediaPipe nữa.

    cd ~/contiki/examples/BTL_6LoWPAN_Gesture
    sudo apt-get install python-opencv python-numpy libopenblas-base
    /usr/bin/python2.7 -c 'import cv2,numpy; print(cv2.__version__)'
    .venv-camera/bin/python --version
    ls -l /dev/video*

Nếu libopenblas-base không có sẵn, vẫn có thể chạy với NumPy dot, có thể chậm hơn.
Không cần thay Python hệ thống hoặc cài Python 3.11 lại.

Kiểm tra model trên máy thực tế:

    OPENBLAS_NUM_THREADS=2 /usr/bin/python2.7 tests/test_fullframe_ai.py
    .venv-camera/bin/python tests/test_ai_mailbox.py

Kết quả mong đợi: AI_MODEL_PASS, AI_LANDMARK_PASS, AI_CORRUPT_FRAME_PASS,
AI_MAILBOX_PASS. Đây không phải kết quả nhận dạng tay thật hay kết quả Cooja.

## 3. Chạy toàn bộ

Terminal 1:

    cd ~/contiki/examples/BTL_6LoWPAN_Gesture
    bash tools/run_camera_demo.sh ~/contiki

Bấm Start (nếu chưa chạy). Chờ CAM,READY (mote 2) trong Mote output. Không mở
Cooja khác cùng dự án; không chỉnh speed limit sau READY.

Terminal 2 (đóng guvcview/ffplay trước):

    cd ~/contiki/examples/BTL_6LoWPAN_Gesture
    bash tools/run_camera_32bit.sh --camera 0 --width 640 --height 480 --fps 15 --fourcc AUTO

`tools/run_camera.sh` cũng tự chọn backend 32-bit theo `getconf LONG_BIT`.
Nếu camera không mở, kiểm tra `ls /dev/video*`, `sudo fuser -v /dev/video0`, kết nối
Integrated Camera trong VMware. Worker thử mở thiết bị bốn lần để xử lý lúc
VMware vừa chuyển USB; nếu vẫn không được, cần kết nối hoặc nhả webcam trong VM.
OpenCV 2.4/V4L của IoT Demo không hỗ trợ đặt FOURCC (thuộc tính 6) và bộ đệm
(thuộc tính 38), nên worker dùng định dạng thiết bị mặc định và không gọi hai
thuộc tính đó. Có thể xem định dạng mà camera hỗ trợ bằng
`v4l2-ctl -d /dev/video0 --list-formats-ext` nếu công cụ này đã được cài.

- Giao diện báo cáo mới gộp camera lớn ở phía trên và 5 đèn ở phía dưới trong
  một cửa sổ. Kéo thanh chia ngang để điều chỉnh phần camera; phóng to cửa sổ
  khi cần chụp báo cáo. Sơ đồ Cooja vẫn ở phía sau.
- Không cần R. Khi ảnh sạch và TOTAL đúng, nhấn E để gửi; E lần nữa để tạm dừng.
  A chọn tất cả; Z X C V B hay 1..5 chọn đèn; [ ] chỉnh bước sáng; Q/Esc thoát camera.
  Thanh nút ngang đã bỏ; bấm phím trong cửa sổ báo cáo.
- Mặc định `--ui cooja`; nếu muốn cửa sổ camera riêng, thêm `--ui separate`.
- Ctrl+S lưu ảnh tối thiểu 1280×960 vào `runtime/`, có đủ camera
  và 5 đèn để chèn báo cáo ngay cả khi màn hình máy ảo nhỏ. F11 phóng to cửa sổ. Preview
  giữ độ phân giải gốc 640×480 của worker, không thu về 480×360 như bản trước.
- Một tay hay hai tay ở bất kỳ vị trí nào trong tầm camera. Giữ đủ ngón và cổ
  tay nhìn thấy; tránh ngón che khuất, ngược sáng, quá sát mép, hai tay chồng nhau.
- Tổng 6 = 5+1 / 4+2 / 3+3 / 2+4 / 1+5. Tổng 0 hoặc 7..10 không gửi lệnh.
- Mote output: CAM,DETECT -> BTL,SEND -> BTL,APPLY -> BTL,ACK -> CAM,RESULT.
  Candidate là dự đoán; ACK mới xác nhận đèn. Độ trễ mạng và AI khác nhau.
- Nếu TOTAL = ? thì dữ liệu không đủ tin cậy hoặc ảnh lỗi; không có frame gửi
  sang Edge, không bịa số 0 hay gửi lặp frame cũ.
- `AI ...ms | gap ...ms` là thời gian xử lý và khoảng cách mẫu. Worker theo dõi
  ROI của tay giữa các lần quét lòng bàn tay; gate chấp nhận mẫu cách nhau tối đa
  1300ms. Suy luận quá 900ms không gửi mẫu đó. Thử OpenBLAS, điều chỉnh `BTL_AI_THREADS=1`
  hoặc `BTL_AI_THREADS=2`, đóng chương trình thừa; không phát lại dữ liệu cũ để
  ép ACK. Tốc độ cần đo trong VM; chưa có số FPS thực tế trên VM.

Ảnh offline (không phát lệnh):

    bash tools/run_camera_32bit.sh --image /duong/dan/tay.jpg --output /tmp/ai.jpg

## 4. Phạm vi kiểm thử / giới hạn

Mã đã thử trên Linux x86-64, Python 3.13, OpenCV 4.13 và NumPy 2.3.5 trong
môi trường tác giả: hai graph inference, ảnh thật do người dùng cung cấp (1 tay,
5 ngón), ảnh lật ngang và quay 90 độ (5 ngón), ảnh ghép hai bản sao của tay đó
(2 tay, tổng 10). Không đóng gói ảnh cá nhân. Bài kiểm thử 1024 bitmask không
đại diện cho độ chính xác nhận dạng ảnh thật của 1024 tư thế. Chưa chạy bộ suy
luận mới trên Ubuntu 16.04/Python 2.7/OpenCV 2.4 thật, chưa đo FPS/ACK end-to-end
webcam thật. Bản 32-bit tái hiện graph model và hậu xử lý nhưng không cam kết
khớp toàn bộ kết quả SDK MediaPipe (không có graph tracking chính thức). Bản
camera cũ `legacy_capture.py` giữ lại để tham chiếu, không còn là mặc định.
Ghi chú trên mô tả phạm vi bản cập nhật AI. Bản bổ sung đo độ trễ ngày
04/12/2026 cập nhật firmware Edge, mailbox và script Cooja để ghép thời gian;
payload CoAP và mô hình đèn giữ nguyên.

## 5. Đo thời gian từ nhận dạng tới node

Đóng Cooja và camera cũ, chạy lại hai terminal trong mục 3. Launcher sinh lại
CSC và Cooja biên dịch firmware mới. Không chỉ chép riêng file camera: phép
đo cần `CAM,DETECT` chứa `trial,start_frame` từ firmware mới.

**Bản ngày 05/12/2026 có giao diện báo cáo đi cùng Cooja**, tự mở với tên
`BTL | Camera + 5 lights | Input / Output timing`, có camera lớn và 5 ô đèn. Mỗi ô có `IN`,
`OUT` (giờ:phút:giây.mili giây) và **`Cam -> Light N ... ms`** là thời gian nhận dạng đầu
vào → chính node đó nhận lệnh. Không cộng các node. `Net`/`RTT` và
`In sim`/`Out sim` dùng đồng hồ mô phỏng riêng. Chờ `--` nếu chưa có số đo.
Phải chạy lại launcher để sinh `demo_camera.csc` và biên dịch các log quan sát
mới; bản 07/12/2026 giảm thời gian giữ/nhả. Bản sửa theo video 13:26 giữ một
giao dịch CoAP chờ ACK mỗi lần để mote xa không bị kẹt PENDING; không nghỉ thêm
250 ms giữa các đèn. Mốc camera của từng Light vẫn chung, không cộng dồn số đo.

Phía dưới cửa sổ camera có `Camera -> node (wall ms)`, số `RX x/y` và thời gian
cho từng Light. Sơ đồ **Network** của Cooja chỉ hiện nhãn gọn `Role`, `Gesture`,
`ACK`, `Light`, `Level` do firmware từng mote phát ra; số đo vẫn ở cửa sổ báo cáo
và CSV. `demo_camera.csc` bật **View → Mote relations**; Edge phát mũi tên xanh
đến Root và mỗi đèn đã được gửi lệnh CoAP trong cử chỉ hiện tại. Mũi tên đến
đèn là đích lệnh, không phải từng hop vô tuyến, và sơ đồ hoạt động độc lập với
bảng báo cáo.
`Cam` tính từ kết quả nhận dạng đầu tiên của chuỗi cử chỉ hợp lệ, gồm giữ
0,25 giây, tới lúc node nhận và áp dụng lệnh. `Net` chỉ tính SEND → APPLY bằng
đồng hồ mô phỏng. `AI ...ms` vẫn là thời gian xử lý ảnh riêng.

ACK quay về là mốc khác: mất ACK không xóa số đo node đã nhận. Đèn chưa nhận
hiển thị pending/TIMEOUT, không được tính là 0 ms. Cử chỉ mới thay bảng đo;
file `runtime/latency-<session>.csv` lưu lại từng lượt đã kết thúc, từng node.
Chi tiết các cột và giới hạn phép đo ở mục “Đo thời gian camera → từng node”
trong [README](../README.md). Bảng đã được render và kiểm tra bằng Java 8/Swing
thật với dữ liệu kiểm thử; chưa có số đo webcam/Cooja thực tế trong VM i686
cho cơ chế mới. Khi bật `-nogui`, bảng không mở nhưng CSV vẫn được ghi.

Preview và các phím điều khiển đi qua mailbox hiển thị riêng; tín hiệu đo vẫn chỉ dùng
frame đặc trưng hợp lệ. Pause vẫn có ảnh nhưng không gửi frame đặc trưng. IN/OUT/Cam → Light
tiếp tục lấy từ kết quả nhận dạng và APPLY của mạng, không lấy thời điểm vẽ ảnh.
