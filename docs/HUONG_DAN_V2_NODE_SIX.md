# V2 — hiển thị node và nhận tổng 6

## Nguyên nhân quan sát trong video ngày 29/11
- 100–104 giây: có hai bàn tay trong ảnh nhưng bộ nhận dạng có lúc chỉ thấy một tay (hiện tổng 3).
- 112, 116, 122 giây: hiện 3+3=6, AI khoảng 580–600 ms, cảnh báo LIVE - SLOW INFERENCE. 120 giây: hiện 3+4=7. ACK 5/5 trên ảnh là kết quả cử chỉ trước, không chứng minh lệnh 6 đã đến đèn.
- V1 loại ảnh khi inference >450 ms, bridge loại mẫu >500 ms, Edge reset khi gap >500 ms. Do đó camera có thể đếm 6 đúng nhưng Edge không nhận đủ mẫu.

## Thay đổi
- AI vẫn dùng Palm Detection và Hand Landmark model gốc, NumPy/OpenBLAS trên CPU, không cần cài MediaPipe/JAX i686. Nhận diện toàn ảnh, không ROI cố định.
- Ngưỡng palm .50, presence .55, bổ sung veto ngón cái gập bằng hình chiếu và không phát lệnh ngay khi mất tạm thời một trong hai bàn tay. Không ép 7 thành 6, không tự thêm ngón.
- Độ tuổi mẫu tối đa 1500 ms tính từ lúc đọc frame; khoảng cách mẫu tối đa 1800 ms; đủ 3 mẫu đo thật và >=600 ms. Ảnh không hợp lệ/preview gửi dấu ngắt X, không được tính là thả tay. Không lặp lại mẫu cũ, không tự tăng ACK.
- Giữ nguyên giao thức CoAP/UDP/IPv6/RPL/6LoWPAN, địa chỉ và topology; chỉ thay gate cử chỉ và log/hiển thị. Firmware sẽ được Cooja build lại.
- Dashboard 5 node từ `runtime/status.json`: trạng thái BOOT hoặc ACK, độ sáng, mode, QUEUED/SENT/APPLIED/ACK/NO ACK, hop đo từ APPLY, RTT tính bằng thời gian mô phỏng. Màu cảnh báo khi chưa xác nhận. Cooja Network có thêm thuộc tính node và traffic nếu phiên bản jar hỗ trợ skin đó.

## Cập nhật trên máy đang hoạt động
Đóng camera và Cooja trước. Chép ZIP V2 vào Home; tại Terminal:

```bash
cd "$HOME"
unzip -o BTL_6LoWPAN_Gesture_AI_NODE_V2.zip -d "$HOME/contiki/examples" -x '*/results/*' '*/archive/*'
cd "$HOME/contiki/examples/BTL_6LoWPAN_Gesture"
```
Không xóa `.venv-camera`, không cài lại Python. Nếu dự án đã mất, giải nén toàn bộ ZIP và tạo lại venv theo README. Nếu cần rollback, sao lưu thư mục dự án trước khi unzip.

## Kiểm thử (trước khi mở Cooja)

```bash
bash tools/test_all.sh
.venv-camera/bin/python tests/test_ai_mailbox.py
OPENBLAS_NUM_THREADS=2 /usr/bin/python2.7 tests/test_fullframe_ai.py
/usr/bin/python2.7 tests/test_node_dashboard.py
```
Dòng quan trọng: `SLOW_SIX_PASS`, `CAMERA_STATUS_PASS`, `AI_MAILBOX_PASS`, `NODE_DASHBOARD_PASS`.

Để kiểm thử thực sự mạng Cooja với dữ liệu hai tay giả lập chậm 650 ms/mẫu, tuổi ảnh 600 ms, khi Cooja đã đóng:

```bash
.venv-camera/bin/python tests/smoke_camera_local.py "$HOME/contiki" --slow-six
```
Kết quả dự kiến `SLOW_SIX_COOJA_PASS` (5 tổ hợp, 25 CoAP, 25 ACK). Log ở `results/slow_six/console.log`. Bài test không dùng webcam nên không phải độ chính xác AI.

## Demo thật
Terminal 1:

```bash
cd ~/contiki/examples/BTL_6LoWPAN_Gesture
bash tools/run_camera_demo.sh ~/contiki
```
Chờ `CAM,READY`. Terminal 2:

```bash
cd ~/contiki/examples/BTL_6LoWPAN_Gesture
bash tools/run_camera_32bit.sh --camera 0 --width 640 --height 480 --fps 15 --fourcc MJPG
```
Mở cửa sổ camera và bảng 5 node, nhấn E trong cửa sổ camera để LIVE, A để chọn tất cả. Giơ 3+3 hoặc bất kỳ tổng 6 (5+1/4+2/3+3/2+4/1+5). Giữ 2–3 giây với hai tay cùng nhìn thấy rõ; sau đó chờ ACK. Nếu muốn lặp 6, nắm tay 1–2 giây rồi giơ lại. Đổi cách chia nhưng vẫn giữ tổng 6 không được phát lệnh thứ hai. 7–10 không gửi lệnh. Số 6 đảo trạng thái từng đèn, không phải bật cả 5 nếu trạng thái trước khác nhau.

Dashboard phải hiện `LAST G6 GROUP TOGGLE | ACK 5/5`, cùng 5 trạng thái mới. Log Cooja phải có `CAM,DETECT,...,6,...`, 5 `BTL,SEND`, `BTL,APPLY`, `BTL,ACK`, `CAM,RESULT,...,6,5,5`. Lọc Mote output bằng `CAM,DETECT|CAM,RESULT|BTL,SEND|BTL,APPLY|BTL,ACK|BTL,FAIL` nếu log nền làm khó đọc.

## Giới hạn
Đã chạy các test logic C, mailbox, JS, model và render dashboard trên môi trường kiểm thử khác. Chưa chạy lại Cooja/Java 8 hoặc webcam thật trên Ubuntu 16.04 i686. Các bộ dữ liệu kiểm thử không chứng minh chính xác AI trên mọi điều kiện ánh sáng/cử chỉ. Video là bản ghi màn hình có landmark vẽ đè, không phải raw webcam; không suy ra độ chính xác (%) từ đó. Ngưỡng thời gian mở rộng nhằm xử lý cadence video, có đánh đổi độ trễ; giữ dữ liệu mới và không giả lệnh. Nếu suy luận vẫn >1400ms, kiểm tra AI ms và CPU trước khi tăng ngưỡng thêm.
