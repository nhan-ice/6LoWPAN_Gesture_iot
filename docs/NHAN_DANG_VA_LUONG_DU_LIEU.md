# Nhận dạng tổng ngón tay và cách nối với BTL

## Từ ảnh đến số ngón

MediaPipe Hand Landmarker xác định các điểm khớp của tối đa hai bàn tay. Chương trình dùng tọa độ 3D, góc các khớp và độ vươn của đầu ngón để quyết định từng ngón đang duỗi hay gập. Khi hình học 3D không rõ, có kiểm tra bổ sung từ hình chiếu 2D. Cách tính này không chỉ so đầu ngón nằm trên hay dưới một điểm ảnh cố định nên có thể thích ứng tốt hơn khi xoay tay trong mặt phẳng ảnh.

Mỗi ngón có một trạng thái riêng; năm trạng thái tạo bitmask 0–31 cho mỗi tay. Bit 0…4 lần lượt ghi ngón cái, trỏ, giữa, áp út, út. Đây là cách biểu diễn, không phải yêu cầu người dùng phải giơ đúng một bộ ngón. Bản i686 tái sử dụng vùng tay đã nhận dạng ở các frame tiếp theo; khi mất dấu hoặc cần tìm tay thứ hai, nó chạy lại Palm Detector toàn ảnh. Cách này giảm số lần chạy model Palm mà vẫn giữ kiểm tra 21 landmark và bitmask hiện có.

Ví dụ mask 17 có hai bit bật (ngón cái và út), nên đếm là 2. Mask 21 có ba bit bật (cái, giữa, út), nên đếm là 3. Tổng là số bit bật trên cả hai mask. Không còn nhánh đặc biệt biến mask 17 thành ký hiệu 6; cũng không còn kiểm tra số 6 bắt buộc 5+1.

Ngưỡng mở/gập khác nhau tạo hysteresis; ba frame gần nhất bỏ phiếu cho từng ngón để giảm nhiễu. Hai bàn tay được ghép theo vị trí theo dõi, không dựa cứng vào nhãn trái/phải mà mô hình có thể đảo. Hai phát hiện gần trùng nhau được lọc để tránh đếm một tay hai lần.

Đây là hệ thống kết hợp: MediaPipe là mô hình thị giác đã huấn luyện; phần đếm tổng và chọn lệnh là thuật toán theo luật. Không có bước huấn luyện thêm một mô hình phân loại cố định các cử chỉ ON/OFF.

## Vì sao cần giữ ổn định?

Trong lúc chuyển từ nắm tay sang sáu ngón, vài frame có thể tạm thời cho tổng 1, 2 hoặc 3. Gate ở Edge chỉ chấp nhận khi tổng, đèn mục tiêu và tham số liên quan giữ nguyên ít nhất 250 ms và có thêm một mẫu xác nhận. Gate không so danh tính ngón hoặc cách chia ngón giữa hai tay. Do đó 5+1 → 4+2 → 3+3 vẫn là một ứng viên số 6.

Sau khi phát một lệnh, giữ cùng tổng không phát lặp. Thả/nắm tay 200 ms cho phép lặp lại; giữ ổn định một tổng khác cho phép chuyển lệnh. Frame đứt quãng quá 1300 ms làm hủy thời gian đang đếm ổn định, nhưng riêng sự mất dữ liệu không được coi là đã chủ động thả tay. Khi bận chờ CoAP, không giữ một hàng đợi cử chỉ cũ để chạy dồn sau đó.

## Từ camera tới Edge mà không có Windows–VM

1. Python đọc webcam do **Linux** quản lý và tính hai mask.
2. Python ghi `runtime/frame.json` bằng thay file nguyên tử, gồm phiên Cooja, frame tăng dần, thời gian, hai mask, đèn chọn và bước sáng.
3. ScriptRunner trong **cùng Linux** chỉ nhận frame đúng phiên, còn mới, có các trường hợp lệ. Nó đưa một dòng đặc trưng vào giao diện ContikiRS232 nội bộ của mote Edge. Không mở Serial Socket và không có TCP listener.
4. Edge tính tổng và thực hiện gate. Chỉ tổng hợp lệ 1–6 mới được đổi thành lệnh điều khiển.
5. Edge gửi CoAP CON POST `/light/cmd`, UDP 5683 qua IPv6/RPL/6LoWPAN tới các đèn.
6. Light thực thi, chống lặp và trả 2.04 cùng trạng thái. Edge kiểm tra ACK; ScriptRunner ghi `runtime/status.json`, Python đọc để hiển thị `ACK x/y`.

File cục bộ là phần nhập/xuất trong cùng máy, không phải giao thức truyền giữa Windows và máy ảo. File không chứa ảnh camera. Các gói radio vẫn đi qua ngăn xếp mạng Contiki thật; script không tự đổi trạng thái đèn hoặc tự tạo ACK thành công.

Đặc trưng đi vào Edge có dạng `F,frame,present,maskA,maskB,target,step`. Đây không phải payload CoAP. Payload trên mạng giữ dạng `seq=N&cmd=NAME&trial=T&arg=A` của bản tích hợp. Như vậy thay đổi cách nhận cử chỉ không buộc thay giao thức radio hay mô hình đèn.

## Khi kết hợp lại

Ví dụ ba ngón bất kỳ được giữ ổn định: camera sinh mask có tổng 3, Edge chọn BRIGHT_UP, gửi CoAP, Light cập nhật brightness và ACK chứa giá trị mới. Nếu chọn ALL, phải nhận đủ năm ACK để xác nhận toàn nhóm; nếu chọn một đèn thì chỉ cần ACK của đèn đó. Ký hiệu 6 luôn gửi năm unicast cho toàn nhóm, không phải multicast hay một thao tác đồng thời nguyên tử.

Một ví dụ khác: tay A giơ cái và út, tay B nắm → tổng 2 → OFF. Hai tay giơ ba ngón mỗi bên → tổng 6 → GROUP_TOGGLE. Trong cả hai trường hợp, thuật toán không quan tâm đó là bộ ngón trỏ/giữa/áp út hay một bộ khác miễn trạng thái được nhìn thấy và tổng được giữ ổn định.

## Giới hạn cần phân biệt khi thuyết trình

Kiểm thử toàn bộ mask chứng minh quy tắc đếm và ánh xạ linh hoạt, không chứng minh camera luôn nhìn đúng mọi ngón. Ngón bị che, hai tay chồng nhau, thiếu sáng, bàn tay quá nhỏ hoặc quay cạnh mạnh vẫn có thể làm landmark và số đếm sai. Hãy xem số đếm trước khi giữ đủ lâu để phát lệnh.

Chế độ video offline không gửi lệnh. Video tham khảo có người nói, mã nguồn, khung hình bàn tay và nhiều cảnh chuyển; không có nhãn thật cho mỗi frame. Vì vậy không dùng tỷ lệ phát hiện tay trong video làm độ chính xác nhận dạng số 1–6.

Chế độ mô phỏng giữ bộ phân loại theo cửa sổ 64 mẫu và điều kiện giữ/thả riêng của nó; chế độ camera dùng gate luồng 250 ms. Cả hai dùng cùng quy tắc tổng 1–6 và cùng bảng thao tác. Không nhầm thời gian thu cửa sổ mô phỏng với thời gian giữ cử chỉ live.

## Nguồn và model

- Tài liệu chính thức: [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/python).
- Model đi kèm: [Hand Landmarker float16, version 1](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task), tái sử dụng đúng model đã có trong gói CAMERA V7 của dự án; SHA-256 `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1`.
- Giấy phép MediaPipe được giữ ở `camera/models/MEDIAPIPE_LICENSE.txt`.
- Video tham khảo: file người dùng gửi `2026-11-28 21-55-44.mkv`; chỉ dùng để tham khảo và kiểm tra offline, không đưa toàn bộ video vào mã nguồn project.
