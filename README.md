# Điều khiển đèn bằng cử chỉ qua mạng 6LoWPAN/IPv6

Hệ thống dùng webcam để đếm số ngón đang duỗi của tối đa hai bàn tay và điều khiển năm đèn mô phỏng trong Cooja. Khối nhận dạng chạy tại biên trên Linux; mạng Contiki 3.0 truyền lệnh và phản hồi bằng CoAP/UDP/IPv6 qua RPL và 6LoWPAN. Người dùng có thể chọn một đèn hoặc cả nhóm năm đèn làm đích điều khiển.

![Luồng từ webcam đến năm nút đèn](docs/figures/control_flow.webp)

*Luồng xử lý từ ảnh camera đến phản hồi trạng thái của các nút đèn.*

## Nhận dạng bàn tay và số ngón

Camera cung cấp khung hình 640 × 480 pixel. Ảnh được lật ngang, kiểm tra chất lượng, rồi chuẩn hóa theo tỷ lệ bằng **letterbox** trước khi đưa vào bộ phát hiện lòng bàn tay ở kích thước 192 × 192 pixel.

![Ảnh đầu vào và ảnh letterbox](docs/figures/letterbox.webp)

*Ảnh camera và ảnh sau khi chuẩn hóa về 192 × 192 pixel.*

Từ vùng lòng bàn tay, hệ thống tạo ROI theo hướng bàn tay và chuẩn hóa về 224 × 224 pixel. Mô hình Hand Landmarker dự đoán 21 điểm mốc; quan hệ giữa các khớp và độ vươn của đầu ngón cho biết từng ngón đang duỗi hay gập. Kết quả của tối đa hai bàn tay được theo dõi qua các khung hình để hạn chế dao động.

![Các bước phát hiện bàn tay và dự đoán landmark](docs/figures/hand_pipeline.webp)

*Từ khung hình, phát hiện lòng bàn tay, chuẩn hóa ROI đến 21 điểm mốc.*

![Vị trí 21 landmark của bàn tay](docs/figures/hand_landmarks.webp)

*Điểm 0 là cổ tay; năm nhóm điểm còn lại tương ứng với năm ngón tay.*

## Cử chỉ điều khiển

Lệnh phụ thuộc vào **tổng số ngón duỗi**, không phụ thuộc ngón nào được giơ hay cách chia giữa hai tay. Các lệnh từ 1 đến 5 tác động lên đèn hoặc nhóm đang chọn. Edge chỉ phát lệnh khi cử chỉ ổn định và tránh gửi lặp khi người dùng giữ nguyên tư thế.

| Tổng số ngón | Lệnh | Tác động |
| --- | --- | --- |
| 1 | Bật | Bật đèn hoặc nhóm đang chọn. |
| 2 | Tắt | Tắt đèn hoặc nhóm đang chọn. |
| 3 | Tăng sáng | Tăng một bước sáng, mặc định 20 điểm phần trăm; tối đa 100%. |
| 4 | Giảm sáng | Giảm một bước sáng; tối thiểu 0%. |
| 5 | Chuyển chế độ | Chuyển tuần tự giữa các chế độ 0, 1 và 2. |
| 6 | Đảo trạng thái nhóm | Bật hoặc tắt cả năm đèn. |

Tổng bằng 0 hoặc từ 7 đến 10 vẫn được hiển thị nhưng không tạo lệnh. Chẳng hạn, cử chỉ **3 + 3** của hai tay tạo lệnh đảo trạng thái cả nhóm.

![Hai tay giơ ba ngón và sơ đồ năm đèn](docs/figures/six_fingers_toggle.webp)

*Minh họa tổng sáu ngón từ hai tay và trạng thái của năm nút đèn trong Cooja.*

## Mạng IPv6/6LoWPAN

Mạng mô phỏng có bảy node, mỗi node có một địa chỉ trong tiền tố `fd00::/64`:

| Node | Địa chỉ IPv6 | Vai trò |
| --- | --- | --- |
| Root, ID 1 | `fd00::1` | Tạo và duy trì mạng định tuyến RPL. |
| Edge, ID 2 | `fd00::2` | Nhận cử chỉ và gửi yêu cầu điều khiển. |
| Light 1–5, ID 3–7 | `fd00::3` – `fd00::7` | Thực hiện lệnh, phản hồi trạng thái và có thể chuyển tiếp gói. |

![Bảy node Root Edge và năm đèn trong Cooja](docs/figures/cooja_topology.webp)

*Cấu trúc Root, Edge và năm Light Node trong mô phỏng.*

**RPL** tổ chức các node thành DODAG hướng về Root và cung cấp tuyến nhiều hop. **6LoWPAN** thích ứng gói IPv6 với liên kết IEEE 802.15.4 bằng nén header; khi cần, gói được phân mảnh và lắp lại. Sơ đồ dưới đây minh họa header nén `LOWPAN_IPHC` được trình bày trong báo cáo.

![Định dạng nén LOWPAN IPHC](docs/figures/lowpan_iphc.webp)

*Phần đầu nén LOWPAN_IPHC và các trường IPv6 còn truyền trực tiếp.*

## Truyền lệnh và phản hồi

Kết quả nhận dạng được chuyển cục bộ từ khối camera đến Edge trong cùng môi trường Linux/Cooja. Edge gửi yêu cầu **CoAP Confirmable** tới tài nguyên `/light/cmd` của từng Light Node qua UDP cổng 5683. Mỗi nút áp dụng lệnh rồi trả về trạng thái bật/tắt, độ sáng và chế độ. Edge đối chiếu phản hồi với giao dịch và đèn đích; khi điều khiển cả nhóm, năm đèn nhận năm yêu cầu riêng.

Giao diện hiển thị số ngón của từng tay, lệnh được chọn, trạng thái từng đèn và các xác nhận **RX** (nút đã thực hiện) và **ACK** (Edge đã nhận phản hồi). Các lớp xác nhận vô tuyến, CoAP và trạng thái ứng dụng có vai trò khác nhau; cơ chế nhận diện yêu cầu trùng giúp các lệnh thay đổi độ sáng, chế độ hoặc đảo trạng thái không bị thực hiện hai lần khi truyền lại.

![Camera nhận dạng cử chỉ cùng mạng Cooja](docs/figures/integrated_view.webp)

*Minh họa camera nhận dạng cử chỉ và mạng điều khiển trong Cooja.*
