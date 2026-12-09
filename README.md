# Điều khiển mạng 6LoWPAN/IPv6 bằng nhận dạng cử chỉ bàn tay

## Tóm tắt

Đề tài nghiên cứu và xây dựng hệ thống điều khiển năm thiết bị chiếu sáng bằng nhận dạng cử chỉ bàn tay trên mạng 6LoWPAN/IPv6. Hệ thống kết hợp xử lý ảnh tại biên với truyền thông vô tuyến công suất thấp, cho phép người dùng lựa chọn thao tác điều khiển thông qua tổng số ngón tay đang duỗi của tối đa hai bàn tay.

Khối Edge AI sử dụng MediaPipe Hand Landmarker để phát hiện bàn tay và xác định 21 landmark trên mỗi tay. Ảnh được tiền xử lý, chuẩn hóa ROI và phân tích quan hệ hình học giữa các khớp để nhận biết trạng thái duỗi hoặc gập của từng ngón. Kết quả theo dõi qua các khung hình được tổng hợp thành sáu chức năng: bật đèn, tắt đèn, tăng độ sáng, giảm độ sáng, chuyển chế độ và đảo trạng thái nhóm đèn. Toàn bộ quá trình nhận dạng được thực hiện cục bộ trên Linux.

Mạng điều khiển được xây dựng trên Contiki 3.0 và mô phỏng bằng Cooja, gồm một Root, một Edge và năm Light Node. CoAP trên UDP/IPv6 đảm nhiệm trao đổi yêu cầu và phản hồi trạng thái. RPL thiết lập tuyến multi-hop, trong khi 6LoWPAN thực hiện thích ứng gói IPv6 với liên kết IEEE 802.15.4.

Kiến trúc tích hợp phân tách khối xử lý ảnh và các node điều khiển thiết bị. Kết quả nhận dạng được chuyển đến Edge để kiểm tra độ ổn định của cử chỉ trước khi truyền yêu cầu. Các Light Node thực hiện thao tác và phản hồi trạng thái, tạo thành vòng điều khiển có xác nhận. Cách tổ chức này giảm lượng dữ liệu cần truyền qua mạng và hỗ trợ tương tác không tiếp xúc với thiết bị chiếu sáng.

## Từ viết tắt

| Viết tắt | Ý nghĩa |
| --- | --- |
| 6LoWPAN | IPv6 trên mạng cá nhân không dây công suất thấp (IPv6 over Low-Power Wireless Personal Area Networks) |
| ACK | Bản tin xác nhận (Acknowledgement) |
| AI | Trí tuệ nhân tạo (Artificial Intelligence) |
| BGR | Thứ tự các thành phần màu xanh lam–xanh lục–đỏ (Blue–Green–Red) |
| CoAP | Giao thức ứng dụng cho thiết bị hạn chế tài nguyên (Constrained Application Protocol) |
| CSMA | Đa truy nhập cảm nhận sóng mang (Carrier Sense Multiple Access) |
| DAG | Đồ thị có hướng không chu trình (Directed Acyclic Graph) |
| DAO | Bản tin quảng bá đích trong RPL (Destination Advertisement Object) |
| DAO-ACK | Bản tin xác nhận quảng bá đích (Destination Advertisement Acknowledgement) |
| DIO | Bản tin thông tin DODAG (DODAG Information Object) |
| DIS | Bản tin yêu cầu thông tin DODAG (DODAG Information Solicitation) |
| DODAG | Đồ thị có hướng không chu trình hướng về một đích (Destination-Oriented Directed Acyclic Graph) |
| FPS | Số khung hình mỗi giây (Frames per Second) |
| ID | Định danh thiết bị hoặc đối tượng (Identifier) |
| IEEE | Viện Kỹ sư Điện và Điện tử (Institute of Electrical and Electronics Engineers) |
| IETF | Nhóm đặc trách kỹ thuật Internet (Internet Engineering Task Force) |
| IID | Định danh giao diện trong địa chỉ IPv6 (Interface Identifier) |
| IoT | Internet vạn vật (Internet of Things) |
| IPHC | Nén header IP (IP Header Compression) |
| IPv6 | Giao thức Internet phiên bản 6 (Internet Protocol version 6) |
| LED | Điốt phát quang (Light-Emitting Diode) |
| LLN | Mạng công suất thấp và có tổn hao (Low-Power and Lossy Network) |
| LOWPAN_IPHC | Định dạng nén header IPv6 trong 6LoWPAN (IPv6 Header Compression) |
| LOWPAN_NHC | Định dạng nén header kế tiếp trong 6LoWPAN (Next Header Compression) |
| MAC | Điều khiển truy nhập môi trường truyền (Medium Access Control) |
| MJPG | Định dạng nén chuỗi ảnh JPEG (Motion JPEG) |
| MQTT | Giao thức truyền thông điệp theo mô hình publish/subscribe (Message Queuing Telemetry Transport) |
| MQTT-SN | Giao thức MQTT dành cho mạng cảm biến (MQTT for Sensor Networks) |
| MTU | Đơn vị truyền tối đa của liên kết (Maximum Transmission Unit) |
| NHC | Nén header kế tiếp (Next Header Compression) |
| PAN | Mạng cá nhân (Personal Area Network) |
| PWM | Điều chế độ rộng xung (Pulse-Width Modulation) |
| RDC | Cơ chế điều tiết chu kỳ hoạt động vô tuyến (Radio Duty Cycling) |
| RFC | Tài liệu kỹ thuật thuộc chuỗi RFC (Request for Comments) |
| RGB | Thứ tự các thành phần màu đỏ–xanh lục–xanh lam (Red–Green–Blue) |
| ROI | Vùng quan tâm trong ảnh (Region of Interest) |
| RPL | Giao thức định tuyến IPv6 cho mạng công suất thấp và có tổn hao (IPv6 Routing Protocol for Low-Power and Lossy Networks) |
| RTT | Thời gian khứ hồi (Round-Trip Time) |
| RX | Số Light Node đã thực thi yêu cầu, theo chỉ tiêu trên Dashboard. |
| UDP | Giao thức dữ liệu người dùng (User Datagram Protocol) |
| UDGM | Mô hình môi trường vô tuyến dạng đĩa đơn vị (Unit Disk Graph Medium) |
| ULA | Địa chỉ cục bộ duy nhất (Unique Local Address) |

## Chương 1. NHẬN DẠNG SỐ NGÓN TAY TỪ CAMERA

### 1.1. Bài toán và mục tiêu của đề tài

Hệ thống được thiết kế để điều khiển không tiếp xúc năm thiết bị đèn. Ảnh đầu vào chứa tối đa hai bàn tay, với tổng số ngón đang duỗi từ 1 đến 6 được ánh xạ thành thao tác điều khiển. Người dùng có thể thay đổi ngón được giơ hoặc cách phân bố giữa hai bàn tay, miễn là tổng số ngón phù hợp với chức năng cần thực hiện. Sáu chức năng gồm bật đèn, tắt đèn, tăng độ sáng, giảm độ sáng, chuyển chế độ và đảo trạng thái nhóm đèn.

**Bảng 1.1. Yêu cầu kỹ thuật và phương án thiết kế hệ thống.**

| Yêu cầu | Phương án thực hiện |
| --- | --- |
| Nhận dạng tối thiểu sáu cử chỉ | Sáu cử chỉ tĩnh theo tổng số ngón duỗi từ 1 đến 6 của tối đa hai bàn tay. |
| Bật, tắt, lựa chọn đèn và điều chỉnh độ sáng | Bật, tắt, tăng hoặc giảm độ sáng, chuyển chế độ và đảo trạng thái cả nhóm. Đích điều khiển là một trong năm đèn hoặc cả nhóm. |
| Sử dụng CoAP hoặc MQTT-SN | CoAP Confirmable |
| Đánh giá nhận dạng, độ trễ và mức độ thành công | Kiểm thử nhận dạng, đối chiếu phản hồi điều khiển, RTT và số hop của từng Light Node. |
| Truyền multi-hop | Mạng gồm bảy node, xác định số hop từ Edge đến từng Light Node trong quá trình kiểm thử. |

Kiến trúc hệ thống gồm khối Edge AI, mạng truyền thông IPv6/6LoWPAN và các Light Node. Các thành phần vận hành trong cùng máy ảo Linux. Khối thị giác xử lý ảnh tại nguồn và chuyển kết quả nhận dạng đến khối điều khiển, nhờ đó mạng vô tuyến chỉ trao đổi yêu cầu điều khiển và trạng thái thiết bị.

![Hình 1.1: Kết quả nhận dạng một ngón tay](docs/figures/report-02.webp)

*Hình 1.1. Kết quả nhận dạng một ngón tay.*

### 1.2. Edge AI và mô hình nhận dạng bàn tay

Khối Edge AI phân tích trực tiếp ảnh camera trên máy ảo Linux. Trạng thái các ngón tay sau nhận dạng được chuyển đến Edge để lựa chọn thao tác điều khiển. Các Light Node tiếp nhận yêu cầu qua mạng vô tuyến và phản hồi kết quả thực hiện. Chức năng xử lý ảnh được tập trung tại biên, phù hợp với khả năng tài nguyên hạn chế của các node điều khiển đèn.

MediaPipe Hand Landmarker sử dụng hai giai đoạn xử lý liên tiếp. Palm Detector phân tích ảnh có kích thước 192 × 192 pixel để xác định vị trí và hướng bàn tay. Từ kết quả này, ROI được tách và chuẩn hóa về 224 × 224 pixel trước khi Landmark Detector ước lượng 21 landmark. Quan hệ hình học giữa các landmark là cơ sở xác định trạng thái duỗi hoặc gập của từng ngón.

![Hình 1.2: Các giai đoạn phát hiện bàn tay, chuẩn hóa ROI và xác định landmark](docs/figures/hand_pipeline.webp)

*Hình 1.2. Các giai đoạn phát hiện bàn tay, chuẩn hóa ROI và xác định landmark.*

Môi trường xử lý sử dụng Ubuntu 16.04 với kiến trúc 32 bit. Bộ inference được lựa chọn theo yêu cầu tương thích của môi trường, đồng thời giữ nguyên mô hình đã huấn luyện. Các khối thu nhận ảnh, tiền xử lý, inference và phân tích hình học phối hợp để xác định trạng thái ngón tay. Kết quả được chuyển đến mạng điều khiển trong Cooja và đối chiếu với phản hồi từ các Light Node.

**Bảng 1.2. Vai trò các khối chức năng trong hệ thống nhận dạng.**

| Khối chức năng | Vai trò |
| --- | --- |
| Thu nhận và hiển thị ảnh | Tiếp nhận ảnh camera và hiển thị kết quả xác định landmark. |
| Tiền xử lý ảnh | Chuẩn hóa kích thước, tỷ lệ, thứ tự thành phần màu và cường độ ảnh. |
| Inference mô hình | Phát hiện vùng bàn tay và dự đoán 21 landmark bằng mô hình đã huấn luyện. |
| Phân tích hình học | Đánh giá góc khớp, mức độ vươn và trạng thái duỗi hoặc gập của từng ngón. |
| Trao đổi kết quả và phản hồi | Chuyển kết quả sang môi trường mô phỏng, tiếp nhận phản hồi của các Light Node. |

### 1.3. Quy trình xử lý ảnh và trích xuất đặc trưng

#### 1.3.1. Thu nhận và tiền xử lý ảnh

Camera được cấu hình ở độ phân giải 640 × 480 pixel, tốc độ thu nhận yêu cầu 15 FPS và dạng nén ảnh MJPG. Ảnh được lật ngang để phù hợp với thao tác quan sát của người dùng, sau đó được kiểm tra chất lượng. Những khung có vùng lỗi màu xanh chiếm trên 14% diện tích hoặc có cường độ gần như đồng nhất được loại trước khi nhận dạng.

Kỹ thuật letterbox thu nhỏ ảnh theo cùng một tỷ lệ ở hai chiều, căn giữa và bổ sung phần đệm để đạt kích thước 192 × 192 pixel. Nội suy song tuyến tính giúp duy trì quan hệ hình học của bàn tay trong quá trình thay đổi kích thước. Thứ tự thành phần màu được chuyển từ BGR sang RGB, còn cường độ được chuẩn hóa về khoảng 0–1.

![Hình 1.3: Ảnh đầu vào và ảnh sau chuẩn hóa letterbox về 192 × 192 pixel](docs/figures/letterbox.webp)

*Hình 1.3. Ảnh đầu vào và ảnh sau chuẩn hóa letterbox về 192 × 192 pixel.*

#### 1.3.2. Palm Detection

Palm Detector tìm vùng lòng bàn tay trên toàn bộ ảnh. Lòng bàn tay có hình dạng ít thay đổi hơn các ngón trong quá trình duỗi hoặc gập, do đó được sử dụng để định vị ban đầu. Mỗi vùng ứng viên được đặc trưng bởi vị trí, kích thước, các điểm định hướng và điểm tin cậy của phép phát hiện.

Các vùng có điểm phát hiện từ 0.60 được giữ lại. Những vùng chồng lấn được xử lý theo độ tin cậy để hạn chế việc phát hiện lặp cùng một bàn tay, sau đó tối đa bốn ứng viên được chuyển sang giai đoạn xác định landmark. Kết quả có điểm lớn hơn 0.35 nhưng chưa đạt 0.60 được xem là chưa chắc chắn.

![Hình 1.4: Kết quả Palm Detection, ROI đã xoay và các landmark dự đoán](docs/figures/report-05.webp)

*Hình 1.4. Kết quả Palm Detection, ROI đã xoay và các landmark dự đoán.*

#### 1.3.3. Chuẩn hóa ROI và trích xuất landmark

Từ vị trí lòng bàn tay và các điểm định hướng, ROI được mở rộng về phía các ngón, xoay theo hướng bàn tay rồi chuẩn hóa về 224 × 224 pixel. ROI tiếp tục được chuyển sang RGB và chuẩn hóa cường độ trước khi đưa vào Landmark Detector. Vùng xử lý được xác định riêng cho từng bàn tay để hỗ trợ thao tác tại các vị trí khác nhau trong ảnh.

Landmark Detector dự đoán 21 landmark trong ảnh, 21 landmark không gian, điểm hiện diện bàn tay và kết quả phân biệt tay trái, tay phải. Các bàn tay có điểm hiện diện từ 0.60 được tiếp tục xử lý. Tọa độ landmark được quy đổi về ảnh camera để hiển thị và phân tích hình học. Sau khi loại các vùng trùng và không hợp lệ, hệ thống giữ tối đa hai bàn tay.

![Hình 1.5: Định danh 21 landmark trên ROI của bàn tay](docs/figures/hand_landmarks.webp)

*Hình 1.5. Định danh 21 landmark trên ROI của bàn tay.*

Tọa độ không gian được ước lượng từ ảnh RGB. Điểm hiện diện và kết quả phân biệt tay hỗ trợ đánh giá chất lượng phát hiện, còn chức năng điều khiển được xác định từ trạng thái các ngón ở bước phân tích hình học.

![Hình 1.6: Biểu diễn các landmark trong ảnh và trong không gian ước lượng](docs/figures/report-07.webp)

*Hình 1.6. Biểu diễn các landmark trong ảnh và trong không gian ước lượng.*

### 1.4. Nhận dạng và ánh xạ số ngón tay

#### 1.4.1. Phân biệt ngón duỗi và ngón gập

Trong 21 landmark của một bàn tay, điểm 0 tương ứng với cổ tay. Các nhóm điểm 1–4, 5–8, 9–12, 13–16 và 17–20 lần lượt mô tả ngón cái, ngón trỏ, ngón giữa, ngón áp út và ngón út. Trạng thái từng ngón được xác định thông qua góc khớp và mức độ vươn của đầu ngón so với các mốc tham chiếu. Khi ngón duỗi, các khớp gần thẳng và đầu ngón vươn ra ngoài lòng bàn tay. Ngón cái có cấu tạo và hướng chuyển động khác với bốn ngón dài nên được đánh giá bằng nhóm ngưỡng riêng. Các ngưỡng xác nhận và duy trì trạng thái được phối hợp để hạn chế dao động khi người dùng thay đổi tư thế.

**Bảng 1.3. Ngưỡng hình học phân biệt ngón duỗi và ngón gập.**

| Điều kiện | Xác nhận ngón duỗi | Duy trì trạng thái đã duỗi |
| --- | --- | --- |
| Ngón cái | Góc khớp trên 145° và mức vươn trên 1.15. | Góc khớp trên 135° và mức vươn trên 1.00. |
| Bốn ngón dài | Góc khớp trên 150° và mức vươn trên 1.12. | Góc khớp trên 140° và mức vươn trên 1.00. |
| Hình chiếu hai chiều: dấu hiệu duỗi | Góc khớp trên 155°, mức vươn trên 1.20 và góc hướng ra ngoài trên 110°. | Góc khớp trên 145°, mức vươn trên 1.08 và góc hướng ra ngoài trên 110°. |
| Hình chiếu hai chiều: dấu hiệu gập | Góc khớp dưới 105° đồng thời mức vươn dưới 1, hoặc góc hướng ra ngoài dưới 95°. | Áp dụng cùng điều kiện nhận biết ngón gập. |

Thông tin hình chiếu hai chiều bổ trợ cho quan hệ hình học không gian, đặc biệt khi các ngón bị gập. Hysteresis sử dụng điều kiện chặt hơn để xác nhận ngón mới duỗi và điều kiện thấp hơn để duy trì trạng thái đã xác nhận. Việc kết hợp góc khớp với tỷ số khoảng cách giúp giảm ảnh hưởng của hướng xoay và kích thước bàn tay trong ảnh.

#### 1.4.2. Theo dõi hai bàn tay và ánh xạ lệnh

Hai bàn tay được theo dõi qua các khung hình dựa trên vị trí tâm. Hệ thống lưu tối đa ba mẫu cho mỗi tay và xác định trạng thái từng ngón bằng biểu quyết đa số. Khi một bàn tay rời khỏi ảnh, lịch sử theo dõi của tay đó được loại bỏ. Cơ chế tổng hợp theo thời gian giúp hạn chế dao động của kết quả trong quá trình người dùng điều chỉnh tư thế.

![Hình 1.7: Kết quả nhận dạng ba ngón tay để tăng độ sáng](docs/figures/report-08.webp)

*Hình 1.7. Kết quả nhận dạng ba ngón tay để tăng độ sáng.*

Thao tác điều khiển được lựa chọn theo tổng số ngón đang duỗi của cả hai tay. Cách ánh xạ này cho phép người dùng thay đổi ngón được giơ hoặc phân bố số ngón giữa hai bàn tay mà vẫn duy trì cùng một chức năng điều khiển.

**Bảng 1.4. Ánh xạ tổng số ngón duỗi sang chức năng điều khiển.**

| Tổng số ngón | Chức năng | Tác động lên đèn |
| --- | --- | --- |
| 1 | Bật đèn | Bật đèn đang được lựa chọn. |
| 2 | Tắt đèn | Tắt đèn đang được lựa chọn. |
| 3 | Tăng độ sáng | Tăng một bước sáng, mặc định 20 và giới hạn trên tại 100. |
| 4 | Giảm độ sáng | Giảm một bước sáng và giới hạn dưới tại 0. |
| 5 | Chuyển chế độ | Chuyển tuần tự qua các chế độ 0, 1, 2 rồi trở về 0. |
| 6 | Đảo trạng thái cả nhóm | Đảo trạng thái bật hoặc tắt của cả năm đèn. |

Các giá trị tổng liền kề chỉ chênh lệch một ngón, vì vậy sai lệch khi xác định một khớp có thể làm thay đổi thao tác được lựa chọn. Lọc theo thời gian và kiểm tra độ ổn định tại Edge được sử dụng để hạn chế ảnh hưởng này. Khi người dùng thay đổi cách phân bố giữa hai tay nhưng vẫn giữ tổng bằng 6, hệ thống duy trì cùng một cử chỉ và ngăn phát lặp yêu cầu.

## Chương 2. GIAO THỨC IPv6/6LoWPAN TRONG IoT

### 2.1. Môi trường mô phỏng và tổ chức mạng

Contiki là hệ điều hành hướng sự kiện dành cho thiết bị nhúng. Hệ thống sử dụng Contiki 3.0 với các chức năng IPv6, RPL và CoAP. Cooja mô phỏng hoạt động của các node, thời gian và môi trường vô tuyến. Mạng gồm một Root, một Edge và năm Light Node, trong đó mỗi node được gán địa chỉ IPv6 riêng để truyền yêu cầu và đối chiếu phản hồi của từng thiết bị.

**Bảng 2.1. Vai trò và địa chỉ IPv6 của các node mạng.**

| Số định danh | Địa chỉ IPv6 | Chức năng |
| --- | --- | --- |
| 1 | fd00::1 | Root RPL, tổ chức và duy trì mạng định tuyến. |
| 2 | fd00::2 | Edge, tiếp nhận cử chỉ và gửi yêu cầu điều khiển. |
| 3–7 | fd00::3–fd00::7 | Năm Light Node, thực hiện điều khiển và hỗ trợ chuyển tiếp. |

Cơ chế truy nhập kênh sử dụng CSMA tại lớp MAC và NullRDC để duy trì bộ thu phát vô tuyến hoạt động liên tục. Kênh vô tuyến được thiết lập là 26, với PAN ID bằng 0xABCD.

![Hình 2.1: Kiến trúc bảy node và trạng thái đèn trong Cooja](docs/figures/cooja_topology.webp)

*Hình 2.1. Kiến trúc bảy node và trạng thái đèn trong Cooja.*

#### 2.1.1. Trạng thái mạng trước khi tiếp nhận cử chỉ

Trước khi tiếp nhận cử chỉ, Edge kiểm tra sự hiện diện của DODAG để xác định trạng thái sẵn sàng của mạng điều khiển. Root đảm nhiệm tổ chức cấu trúc định tuyến, còn năm Light Node duy trì trạng thái khởi tạo cho đến khi có yêu cầu hợp lệ.

![Hình 2.2: Trạng thái mạng trước điều khiển và thông tin Root định kỳ](docs/figures/report-10.webp)

*Hình 2.2. Trạng thái mạng trước điều khiển và thông tin Root định kỳ.*

Root cung cấp thông tin giám sát với chu kỳ 10 giây mô phỏng. Trong trạng thái chờ điều khiển, Root duy trì giá trị rank 256 và bộ đếm gói lưu lượng nền nhận tại Root bằng 0. Do nằm ở gốc DODAG, Root không chọn parent hướng lên. Rank biểu thị vị trí tương đối trong cấu trúc RPL và sử dụng thang đo riêng, vì vậy cần được phân biệt với số hop và thời gian truyền.

Chu kỳ giám sát 10 giây được thiết lập tại tầng ứng dụng, trong khi việc trao đổi thông tin định tuyến RPL được điều tiết riêng, bao gồm cơ chế Trickle. Các đèn giữ trạng thái khởi tạo trong giai đoạn chờ yêu cầu. Sau khi thực hiện một thao tác hợp lệ, trạng thái thiết bị và phản hồi tương ứng được cập nhật để phục vụ đánh giá giao dịch điều khiển.

Các giới hạn cấu hình gồm bộ đệm IPv6 300 byte, tối đa 16 mục trong bảng định tuyến và 16 mục trong bảng láng giềng. Kích thước khối trao đổi tại tầng ứng dụng là 64 byte, với tối đa bốn giao dịch CoAP đang mở. Các thông số này xác định phạm vi tài nguyên sử dụng của mạng mô phỏng.

### 2.2. Ngăn xếp giao thức, IPv6 và 6LoWPAN

Ngăn xếp giao thức được tổ chức theo chức năng của từng lớp. CoAP biểu diễn yêu cầu điều khiển và phản hồi trạng thái, UDP đảm nhiệm giao vận, còn IPv6 cung cấp địa chỉ và chuyển tiếp gói tin. RPL thiết lập tuyến giữa các node, trong khi 6LoWPAN thích ứng gói IPv6 với liên kết IEEE 802.15.4.

![Hình 2.3: Vị trí của 6LoWPAN trong ngăn xếp IPv6 trên IEEE 802.15.4](docs/figures/report-11.webp)

*Hình 2.3. Vị trí của 6LoWPAN trong ngăn xếp IPv6 trên IEEE 802.15.4.*

**Bảng 2.2. Chức năng các thành phần trong ngăn xếp giao thức.**

| Thành phần | Chức năng |
| --- | --- |
| CoAP | Trao đổi yêu cầu điều khiển đèn và phản hồi trạng thái. |
| UDP | Giao vận không kết nối, sử dụng cổng ứng dụng đích 5683. |
| IPv6 | Định danh nguồn, đích và chuyển tiếp gói tin. |
| RPL | Xây dựng và duy trì tuyến multi-hop trong mạng IPv6. |
| 6LoWPAN | Header compression, fragmentation và reassembly cho datagram IPv6. |
| Truy nhập và môi trường vô tuyến | Cảm nhận sóng mang, duy trì bộ thu phát hoạt động và mô phỏng vùng truyền, vùng gây nhiễu. |

IPv6 sử dụng địa chỉ 128 bit, thường được biểu diễn thành tám nhóm số hexa. Mạng điều khiển sử dụng tiền tố ULA fd00::/64. Với cấu hình /64, 64 bit đầu xác định Network ID và 64 bit còn lại là Interface Identifier (IID). Nhóm địa chỉ fe80::/10 có phạm vi link-local, còn nhóm địa chỉ ULA fd00::/64 được sử dụng để truyền yêu cầu điều khiển multi-hop.

![Hình 2.4: Network ID và Interface Identifier trong địa chỉ IPv6 có tiền tố /64](docs/figures/report-12.webp)

*Hình 2.4. Network ID và Interface Identifier trong địa chỉ IPv6 có tiền tố /64.*

Header IPv6 cơ bản có độ dài 40 byte, chứa thông tin phục vụ nhận dạng, xử lý và chuyển tiếp gói tin. Địa chỉ nguồn và địa chỉ đích xác định hai đầu trao đổi dữ liệu. Hop Limit giới hạn số lần gói tin được chuyển tiếp qua bộ định tuyến.

![Hình 2.5: Cấu trúc header IPv6 cơ bản có độ dài 40 byte](docs/figures/report-13.webp)

*Hình 2.5. Cấu trúc header IPv6 cơ bản có độ dài 40 byte.*

**Bảng 2.3. Chức năng các thành phần trong header IPv6.**

| Thành phần | Số bit | Vai trò |
| --- | --- | --- |
| Version | 4 | Xác định phiên bản giao thức, có giá trị 6. |
| Traffic Class | 8 | Hỗ trợ phân biệt lớp lưu lượng. |
| Flow Label | 20 | Hỗ trợ nhận biết và xử lý các gói cùng luồng. |
| Payload Length | 16 | Cho biết độ dài phần nằm sau header cơ bản. |
| Next Header | 8 | Xác định giao thức hoặc header được xử lý tiếp theo. |
| Hop Limit | 8 | Giảm một đơn vị tại mỗi bộ định tuyến để giới hạn chuyển tiếp. |
| Source Address | 128 | Địa chỉ IPv6 của nơi gửi. |
| Destination Address | 128 | Địa chỉ IPv6 của nơi nhận. |

Khung IEEE 802.15.4 có kích thước tối đa 127 byte, trong khi IPv6 yêu cầu MTU tối thiểu 1280 byte. Header IPv6 và UDP chiếm tổng cộng 48 byte. Để thích ứng gói IPv6 với giới hạn của liên kết, 6LoWPAN cung cấp các cơ chế header compression, fragmentation và reassembly.

LOWPAN_IPHC rút gọn những thông tin IPv6 có thể khôi phục từ địa chỉ liên kết hoặc ngữ cảnh mạng. LOWPAN_NHC hỗ trợ nén header kế tiếp, chẳng hạn UDP. Khi datagram IPv6 vượt khả năng chứa của một khung, dữ liệu được chia thành các fragment mang thông tin nhận dạng và vị trí để thực hiện reassembly tại đầu nhận.

![Hình 2.6: Định dạng nén LOWPAN_IPHC trong 6LoWPAN](docs/figures/lowpan_iphc.webp)

*Hình 2.6. Định dạng nén LOWPAN_IPHC trong 6LoWPAN.*

![Hình 2.7: Cơ chế phân mảnh gói IPv6 để truyền trên liên kết IEEE 802.15.4](docs/figures/report-15.webp)

*Hình 2.7. Cơ chế phân mảnh gói IPv6 để truyền trên liên kết IEEE 802.15.4.*

### 2.3. RPL và định tuyến multi-hop

RPL tổ chức mạng thành DODAG hướng về Root, phù hợp với đặc điểm của LLN. Mỗi node có giá trị Rank biểu thị vị trí tương đối trong cấu trúc định tuyến và lựa chọn parent theo hàm mục tiêu. Root quảng bá thông tin mạng bằng DIO, còn node cần tìm hiểu cấu trúc mạng có thể gửi DIS. Thông tin đích được quảng bá bằng DAO để thiết lập tuyến đi xuống. Quá trình trao đổi các bản tin điều khiển giúp hình thành và duy trì đường truyền giữa các node.

![Hình 2.8: DAG, DODAG và cấu trúc định tuyến hướng về Root](docs/figures/report-16.webp)

*Hình 2.8. DAG, DODAG và cấu trúc định tuyến hướng về Root.*

**Bảng 2.4. Vai trò các bản tin điều khiển RPL.**

| Bản tin | Vai trò |
| --- | --- |
| DIS | Yêu cầu thông tin DODAG từ các node láng giềng. |
| DIO | Quảng bá thông tin mạng, Rank và phiên bản DODAG. |
| DAO | Quảng bá thông tin đích để thiết lập và duy trì tuyến đi xuống. |
| DAO-ACK | Xác nhận việc tiếp nhận DAO khi có yêu cầu. |

Khi mạng ổn định, Trickle điều chỉnh chu kỳ quảng bá để giảm tần suất truyền DIO. Trong storing mode, datagram có thể được chuyển lên theo parent đến tổ tiên chung, sau đó chuyển xuống node đích. Năm Light Node đồng thời hỗ trợ chuyển tiếp dữ liệu cho các thiết bị ở xa hơn.

Root mang số định danh 1 công bố tiền tố fd00::/64. Edge kiểm tra DODAG trước khi tiếp nhận yêu cầu điều khiển. Số hop được xác định từ sự thay đổi Hop Limit của gói IPv6 khi đến đích. Trong đợt kiểm thử trước, các Light Node ghi nhận 2–3 hop; đợt đo thời gian đầu cuối tại Chương 3 ghi nhận hai hop ở cả năm Light Node.

### 2.4. UDP, CoAP và cơ chế xác nhận lệnh

UDP là giao thức giao vận không kết nối, có header dài 8 byte. Đối với yêu cầu điều khiển ngắn, CoAP cung cấp cơ chế request–response phù hợp với thiết bị hạn chế tài nguyên. Hệ thống sử dụng CoAP để Edge truy cập trực tiếp từng Light Node và thu nhận trạng thái sau thực thi. Cách giao tiếp này hỗ trợ trao đổi trực tiếp giữa các thiết bị, trong khi mô hình publish/subscribe của MQTT sử dụng broker.

![Hình 2.9: Minh họa mô hình giao tiếp CoAP và MQTT trong IoT](docs/figures/report-17.webp)

*Hình 2.9. Minh họa mô hình giao tiếp CoAP và MQTT trong IoT.*

Edge gửi yêu cầu đến từng Light Node bằng CoAP Confirmable qua UDP. Khi tiếp nhận yêu cầu hợp lệ, Light Node thực hiện thao tác và gửi phản hồi gồm định danh thiết bị, trạng thái bật hoặc tắt, độ sáng, chế độ hoạt động và kết quả xử lý. Edge đối chiếu phản hồi với yêu cầu tương ứng để xác nhận kết quả tại từng đèn.

**Bảng 2.5. Nội dung phản hồi và ý nghĩa trong xác nhận điều khiển.**

| Nội dung | Ý nghĩa |
| --- | --- |
| Thông tin giao dịch | Đối chiếu yêu cầu điều khiển với thiết bị và thao tác tương ứng. |
| Trạng thái đèn | Cho biết trạng thái bật/tắt, độ sáng và chế độ hoạt động. |
| Kết quả xử lý | Xác nhận yêu cầu đã được thực hiện hoặc đã được tiếp nhận trước đó. |

ACK tại tầng liên kết, ACK CoAP và phản hồi trạng thái ứng dụng đảm nhiệm các vai trò khác nhau. Trong quá trình kiểm thử, giao dịch được chấp nhận khi phản hồi có mã 2.04 và thông tin phù hợp với yêu cầu, Light Node và thao tác tương ứng.

![Hình 2.10: Minh họa cơ chế yêu cầu và phản hồi CoAP trong giáo trình](docs/figures/report-18.webp)

*Hình 2.10. Minh họa cơ chế yêu cầu và phản hồi CoAP trong giáo trình.*

Khi thiếu ACK, CoAP Confirmable cho phép truyền lại với back-off để tăng thời gian chờ giữa các lần thử. Giao thức cũng hỗ trợ gửi ACK tiếp nhận trước và separate response sau khi hoàn thành xử lý. Trạng thái thực thi tại Light Node cần được đối chiếu khi phản hồi bị mất, vì thiết bị có thể đã tiếp nhận yêu cầu trước khi đường phản hồi gặp gián đoạn.

![Hình 2.11: ACK và separate response trong CoAP](docs/figures/report-19.webp)

*Hình 2.11. ACK và separate response trong CoAP.*

Các thao tác tăng hoặc giảm độ sáng, chuyển chế độ và đảo trạng thái cần cơ chế chống thực thi lặp. Mỗi Light Node ghi nhớ thứ tự và nội dung của yêu cầu gần nhất. Khi nhận lại yêu cầu trùng hợp lệ, node chỉ gửi trạng thái hiện có. Yêu cầu cũ hoặc có cùng thứ tự nhưng khác nội dung được loại bỏ.

Khi tổng số ngón bằng sáu, Edge gửi yêu cầu riêng đến từng Light Node có số định danh 3–7. Mỗi thiết bị phản hồi độc lập để xác nhận kết quả điều khiển. Cơ chế này cho phép theo dõi từng đèn, đồng thời các trạng thái có thể được cập nhật vào những thời điểm khác nhau do quá trình truyền và xử lý tại từng node.

## Chương 3. TÍCH HỢP HỆ THỐNG VÀ ĐÁNH GIÁ KẾT QUẢ

### 3.1. Kiến trúc tích hợp và luồng dữ liệu

Kiến trúc tích hợp gồm khối thị giác trên Linux và mạng Contiki trong Cooja. Khối thị giác xác định trạng thái các ngón tay, Edge kiểm tra độ ổn định của cử chỉ và tạo yêu cầu điều khiển, còn các Light Node thực hiện thao tác rồi gửi phản hồi. Kết quả được cập nhật tại giao diện giám sát để khép kín vòng điều khiển.

![Hình 3.1: Luồng xử lý từ thu nhận ảnh đến điều khiển và phản hồi trạng thái](docs/figures/control_flow.webp)

*Hình 3.1. Luồng xử lý từ thu nhận ảnh đến điều khiển và phản hồi trạng thái.*

Kết quả nhận dạng được chuyển cục bộ đến Edge thông qua kênh trao đổi của môi trường mô phỏng. Edge (ID 2) gửi yêu cầu riêng đến Light 1–Light 5 (ID 3–7) bằng CoAP/UDP/IPv6. RPL và Root hỗ trợ tổ chức đường truyền, còn 6LoWPAN thích ứng dữ liệu với liên kết vô tuyến. Mỗi phản hồi được đối chiếu theo lượt cử chỉ, định danh Light Node và giao dịch điều khiển tương ứng.

![Hình 3.2: Kết quả tích hợp nhận dạng, điều khiển và phản hồi trạng thái](docs/figures/integrated_view.webp)

*Hình 3.2. Kết quả tích hợp nhận dạng, điều khiển và phản hồi trạng thái.*

Để theo dõi độ trễ, hệ thống sử dụng chung thời điểm nhận dạng cử chỉ cho năm Light Node trong cùng lượt điều khiển. Khi từng node thực thi yêu cầu, giao diện cập nhật thời điểm hoàn tất và thời gian Cam → Light tương ứng. Phản hồi ACK được đối chiếu với yêu cầu và định danh của từng thiết bị, giúp theo dõi độc lập kết quả điều khiển.

### 3.2. Xác nhận cử chỉ và điều khiển đèn

Edge kiểm tra độ ổn định của cử chỉ trước khi phát yêu cầu nhằm hạn chế nhận nhầm các tư thế trung gian. Thiết kế ban đầu sử dụng ít nhất ba mẫu và thời gian giữ tối thiểu 0.6 giây. Sau khi thao tác hoàn tất, cơ chế chống phát lặp ngăn gửi liên tục khi người dùng giữ nguyên tư thế. Thay đổi hoặc thả tay cho phép tiếp nhận cử chỉ tiếp theo.

**Bảng 3.1. Điều kiện xác nhận cử chỉ và phản hồi điều khiển.**

| Điều kiện | Vai trò |
| --- | --- |
| Giữ cử chỉ | Thiết kế ban đầu: ít nhất ba mẫu, thời gian giữ tối thiểu 0.6 giây. |
| Cử chỉ hợp lệ | Tổng số ngón từ 1 đến 6, tương ứng một thao tác. |
| Chống phát lặp | Không liên tục gửi lại yêu cầu khi giữ nguyên tư thế. |
| Phản hồi | RX xác nhận sự kiện thực thi; ACK xác nhận phản hồi về Edge theo giao dịch tương ứng. |

Mỗi Light Node lưu trạng thái bật hoặc tắt, độ sáng 0–100 và chế độ 0–2. Trong đợt kiểm thử thời gian đầu cuối, cả năm đèn bắt đầu ở trạng thái tắt, mức sáng 70% và chế độ 0. Theo thiết kế, LED được cập nhật mỗi 250 ms mô phỏng; chế độ 0 hiển thị màu đỏ, chế độ 1 màu xanh lá và chế độ 2 điều khiển các LED luân phiên sáng và tắt khi đèn bật và mức sáng khác 0.

Quá trình xác nhận cử chỉ được thực hiện tại biên trước khi yêu cầu được truyền qua mạng. Thời gian inference phản ánh thời lượng xử lý ảnh của mô hình nhận dạng; thời gian giữ cử chỉ (Hold) phản ánh giai đoạn kiểm tra tính ổn định. Tổng thời gian trước khi Edge phát lệnh (Pre-Edge) còn phụ thuộc vào quá trình chuyển kết quả nhận dạng và chuẩn bị yêu cầu điều khiển.

Sau khi cử chỉ hợp lệ, Edge gửi yêu cầu đến các Light Node. Mỗi thiết bị thực hiện thao tác và phản hồi trạng thái. Giao diện ghi nhận Net là thời gian từ khi phát yêu cầu đến khi node thực thi, còn RTT là thời gian khứ hồi từ lúc phát yêu cầu đến khi Edge nhận phản hồi. Cam → Light biểu thị thời gian thực tính từ mốc nhận dạng chung đến khi từng node thực thi.

Trên Dashboard, RX thể hiện số thiết bị đã thực thi yêu cầu, trong khi ACK thể hiện số phản hồi hợp lệ được Edge tiếp nhận. Khi cả hai chỉ tiêu đạt 5/5, lượt điều khiển nhóm được xác nhận hoàn tất. Thông tin trạng thái bật/tắt, mức sáng, chế độ và thời gian của từng đèn hỗ trợ đối chiếu kết quả tại từng thiết bị.

![Hình 3.3: Phản hồi chuyển chế độ bằng cử chỉ ngón tay](docs/figures/report-22.webp)

*Hình 3.3. Phản hồi chuyển chế độ bằng cử chỉ ngón tay.*

### 3.3. Thiết lập và phương pháp kiểm thử

Quá trình thực nghiệm được triển khai với webcam tích hợp trên laptop và mạng Contiki trong Cooja. Khối nhận dạng vận hành trên máy ảo Linux 32 bit. Mạng gồm một Root, một Edge và năm Light Node. Cả năm đèn được chọn làm đích điều khiển, với bước điều chỉnh độ sáng 20 điểm phần trăm. Mỗi chức năng được kiểm thử một lượt, tương ứng năm yêu cầu riêng.

**Bảng 3.2. Thiết lập thực nghiệm và các chỉ tiêu kiểm thử.**

| Thành phần | Thiết lập kiểm thử |
| --- | --- |
| Nguồn ảnh đầu vào | Webcam laptop, độ phân giải 640 × 480 pixel, tốc độ thu nhận yêu cầu 15 FPS. |
| Môi trường | Máy ảo Linux 32 bit, Contiki 3.0 và Cooja. |
| Mạng điều khiển | Một Root, một Edge và năm Light Node. |
| Đích và bước sáng | Cả năm đèn; mức sáng đầu lượt kiểm thử là 70%; bước điều chỉnh 20 điểm phần trăm. |
| Chỉ tiêu | Tổng số ngón, cử chỉ tại Edge, RX, ACK, trạng thái đèn, số hop, AI LIVE, Net, RTT và Cam → Light của từng thiết bị. |

Sáu lượt kiểm thử được đối chiếu theo tổng số ngón, yêu cầu gần nhất, RX, ACK và trạng thái từng đèn. Dashboard cung cấp số hop, Net, RTT và Cam → Light khi lượt điều khiển hoàn tất. AI LIVE là thời gian inference của mẫu đang quan sát. Hold, Pre-Edge và thời gian đến ACK theo đồng hồ thực chưa được đo độc lập.

### 3.4. Kết quả kiểm thử sáu chức năng điều khiển

#### 3.4.1. Bật đèn bằng một ngón tay

Với cử chỉ một ngón, cả năm đèn chuyển từ tắt sang bật, giữ mức sáng 70% và chế độ 0. Hệ thống nhận đủ RX 5/5 và ACK 5/5. Thời gian Cam → Light đạt 482.9–610.9 ms.

![Hình 3.4: Kết quả kiểm thử bật năm đèn bằng một ngón tay (ảnh 1)](docs/figures/report-23.webp)

![Hình 3.4: Kết quả kiểm thử bật năm đèn bằng một ngón tay (ảnh 2)](docs/figures/report-24.webp)

*Hình 3.4. Kết quả kiểm thử bật năm đèn bằng một ngón tay.*

#### 3.4.2. Tắt đèn bằng hai ngón tay

Với cử chỉ hai ngón, cả năm đèn chuyển sang tắt, giữ mức sáng 70% và chế độ 0. Kết quả ghi nhận RX 5/5, ACK 5/5 và thời gian Cam → Light 822.7–943.9 ms.

![Hình 3.5: Kết quả kiểm thử tắt năm đèn bằng hai ngón tay (ảnh 1)](docs/figures/report-25.webp)

![Hình 3.5: Kết quả kiểm thử tắt năm đèn bằng hai ngón tay (ảnh 2)](docs/figures/report-26.webp)

*Hình 3.5. Kết quả kiểm thử tắt năm đèn bằng hai ngón tay.*

#### 3.4.3. Tăng độ sáng bằng ba ngón tay

Với cử chỉ ba ngón, mức sáng lưu tại cả năm đèn tăng từ 70% lên 90%. Các đèn vẫn tắt và giữ chế độ 0. Hệ thống nhận đủ RX 5/5, ACK 5/5; thời gian Cam → Light đạt 661.8–824.6 ms.

![Hình 3.6: Kết quả tăng mức sáng lên 90% bằng ba ngón tay (ảnh 1)](docs/figures/integrated_view.webp)

![Hình 3.6: Kết quả tăng mức sáng lên 90% bằng ba ngón tay (ảnh 2)](docs/figures/report-27.webp)

*Hình 3.6. Kết quả tăng mức sáng lên 90% bằng ba ngón tay.*

#### 3.4.4. Giảm độ sáng bằng bốn ngón tay

Với cử chỉ bốn ngón, mức sáng lưu tại cả năm Light Node giảm từ 90% xuống 70%. Các đèn tiếp tục ở trạng thái tắt và giữ chế độ 0. RX 5/5 và ACK 5/5 xác nhận kết quả; thời gian Cam → Light đạt 367.3–560.5 ms.

![Hình 3.7: Kết quả giảm mức sáng xuống 70% bằng bốn ngón tay (ảnh 1)](docs/figures/report-28.webp)

![Hình 3.7: Kết quả giảm mức sáng xuống 70% bằng bốn ngón tay (ảnh 2)](docs/figures/report-29.webp)

*Hình 3.7. Kết quả giảm mức sáng xuống 70% bằng bốn ngón tay.*

#### 3.4.5. Chuyển chế độ bằng năm ngón tay

Cử chỉ năm ngón chuyển cả nhóm sang chế độ 1, giữ trạng thái tắt và mức sáng 70%. RX và ACK đều đạt 5/5; thời gian Cam → Light đạt 373.8–516.6 ms.

![Hình 3.8: Kết quả chuyển sang chế độ 1 bằng năm ngón tay (ảnh 1)](docs/figures/report-30.webp)

![Hình 3.8: Kết quả chuyển sang chế độ 1 bằng năm ngón tay (ảnh 2)](docs/figures/report-31.webp)

*Hình 3.8. Kết quả chuyển sang chế độ 1 bằng năm ngón tay.*

Chế độ GREEN được lưu tại các Light Node trong khi các đèn vẫn ở trạng thái OFF. Ở lượt đảo trạng thái nhóm kế tiếp, các đèn chuyển sang bật và hiển thị màu xanh lá theo chế độ 1 đã lưu.

#### 3.4.6. Đảo trạng thái nhóm bằng sáu ngón tay

Cử chỉ sáu ngón đảo trạng thái cả nhóm từ tắt sang bật, giữ mức sáng 70% và chế độ 1. RX và ACK đều đạt 5/5; thời gian Cam → Light đạt 377.6–573.8 ms.

![Hình 3.9: Kết quả đảo trạng thái nhóm bằng sáu ngón tay (ảnh 1)](docs/figures/six_fingers_toggle.webp)

![Hình 3.9: Kết quả đảo trạng thái nhóm bằng sáu ngón tay (ảnh 2)](docs/figures/report-33.webp)

*Hình 3.9. Kết quả đảo trạng thái nhóm bằng sáu ngón tay.*

**Bảng 3.3. Kết quả kiểm thử sáu chức năng điều khiển.**

| STT | Thao tác đã xác nhận | ACK | Trạng thái năm đèn |
| --- | --- | --- | --- |
| 1 | Bật (1 ngón) | 5/5 | Bật; 70%; chế độ 0 |
| 2 | Tắt (2 ngón) | 5/5 | Tắt; 70%; chế độ 0 |
| 3 | Tăng độ sáng (3 ngón) | 5/5 | Tắt; 70% → 90%; chế độ 0 |
| 4 | Giảm độ sáng (4 ngón) | 5/5 | Tắt; 90% → 70%; chế độ 0 |
| 5 | Chuyển chế độ (5 ngón) | 5/5 | Tắt; 70%; chế độ 1 |
| 6 | Đảo nhóm (6 ngón) | 5/5 | Bật; 70%; chế độ 1 |

Sáu lượt kiểm thử hoàn tất với 30 yêu cầu và 30 ACK hợp lệ, đạt tỷ lệ xác nhận 100%.

### 3.5. Phân tích kết quả và giới hạn thực nghiệm

#### 3.5.1. Số hop và thời gian RTT

Trong đợt kiểm thử này, cả năm Light Node đều ghi nhận hai hop. Bảng 3.4 trình bày Net và RTT theo thời gian mô phỏng Cooja, cùng Cam → Light theo thời gian thực. G1–G6 lần lượt tương ứng với cử chỉ từ một đến sáu ngón; Light 1–Light 5 có định danh từ 3 đến 7.

**Bảng 3.4. Số hop và thời gian của từng Light Node.**

| Cử chỉ | Light / ID | Số hop | Net (ms, mô phỏng) | RTT (ms, mô phỏng) | Cam → Light (ms, thời gian thực) |
| --- | --- | --- | --- | --- | --- |
| G1 | 1 / 3 | 2 | 13.6 | 32.9 | 482.9 |
| G1 | 2 / 4 | 2 | 13.6 | 32.9 | 539.6 |
| G1 | 3 / 5 | 2 | 13.6 | 32.9 | 572.6 |
| G1 | 4 / 6 | 2 | 13.6 | 32.9 | 600.1 |
| G1 | 5 / 7 | 2 | 13.6 | 32.9 | 610.9 |
| G2 | 1 / 3 | 2 | 13.7 | 33.0 | 822.7 |
| G2 | 2 / 4 | 2 | 13.7 | 33.0 | 843.6 |
| G2 | 3 / 5 | 2 | 13.7 | 33.0 | 881.1 |
| G2 | 4 / 6 | 2 | 13.7 | 33.0 | 922.4 |
| G2 | 5 / 7 | 2 | 13.8 | 37.2 | 943.9 |
| G3 | 1 / 3 | 2 | 19.3 | 43.7 | 661.8 |
| G3 | 2 / 4 | 2 | 19.3 | 42.7 | 696.0 |
| G3 | 3 / 5 | 2 | 19.3 | 43.7 | 737.8 |
| G3 | 4 / 6 | 2 | 19.3 | 43.7 | 781.7 |
| G3 | 5 / 7 | 2 | 19.3 | 42.7 | 824.6 |
| G4 | 1 / 3 | 2 | 23.5 | 47.9 | 367.3 |
| G4 | 2 / 4 | 2 | 24.5 | 48.9 | 416.2 |
| G4 | 3 / 5 | 2 | 23.5 | 47.9 | 463.0 |
| G4 | 4 / 6 | 2 | 24.5 | 48.9 | 511.9 |
| G4 | 5 / 7 | 2 | 24.5 | 48.9 | 560.5 |
| G5 | 1 / 3 | 2 | 13.8 | 38.2 | 373.8 |
| G5 | 2 / 4 | 2 | 13.8 | 38.2 | 403.3 |
| G5 | 3 / 5 | 2 | 13.8 | 38.2 | 440.1 |
| G5 | 4 / 6 | 2 | 13.8 | 38.2 | 480.7 |
| G5 | 5 / 7 | 2 | 13.8 | 37.2 | 516.6 |
| G6 | 1 / 3 | 2 | 23.5 | 47.9 | 377.6 |
| G6 | 2 / 4 | 2 | 24.5 | 48.9 | 428.0 |
| G6 | 3 / 5 | 2 | 23.5 | 47.9 | 478.9 |
| G6 | 4 / 6 | 2 | 24.5 | 48.9 | 525.9 |
| G6 | 5 / 7 | 2 | 24.5 | 48.9 | 573.8 |

Net của 30 giao dịch nằm trong khoảng 13.6–24.5 ms, trung bình 18.1 ms; RTT đạt 32.9–48.9 ms, trung bình 40.8 ms. Mặc dù đều có hai hop, RTT thay đổi giữa các lượt kiểm thử. Ở đợt kiểm thử trước, Light 1, Light 2 và Light 4 ghi nhận hai hop với RTT 49 ms; Light 3 và Light 5 ghi nhận ba hop với RTT 73 ms. Kết quả cho thấy xu hướng tăng độ trễ khi có thêm chặng trong giao dịch đó. Tuy nhiên, cần kiểm thử trong cùng điều kiện để đánh giá riêng ảnh hưởng của số hop.

Thời gian Cam → Light tăng theo thứ tự Light 1 đến Light 5 trong cả sáu lượt. Trong lượt đảo trạng thái nhóm, Light 1 thực thi sau 377.6 ms, còn Light 5 thực thi sau 573.8 ms tính từ cùng mốc nhận dạng. Mặc dù các node có cùng hai hop và RTT gần nhau, thời gian hoàn tất khác nhau. Kết quả phù hợp với cơ chế điều phối các yêu cầu riêng đến từng thiết bị; độ trễ của node sau còn chịu ảnh hưởng bởi quá trình phục vụ các giao dịch trước.

#### 3.5.2. Thời gian xử lý và phạm vi đánh giá

Bảng 3.5 tổng hợp thời gian inference quan sát tại Dashboard và khoảng thời gian Cam → Light của năm thiết bị trong mỗi lượt. Thời gian hoàn tất thực thi cả nhóm được biểu thị bằng thời gian Cam → Light lớn nhất, khi thiết bị cuối cùng đã thực hiện yêu cầu. Chỉ tiêu này khác với thời điểm Edge nhận ACK cuối cùng.

**Bảng 3.5. Tổng hợp thời gian theo từng lượt cử chỉ.**

| Cử chỉ | AI LIVE (ms) | Cam → Light nhỏ nhất (ms) | Cam → Light lớn nhất (ms) | RTT (ms, mô phỏng) |
| --- | --- | --- | --- | --- |
| G1 | 162.0 | 482.9 | 610.9 | 32.9 |
| G2 | 349.0 | 822.7 | 943.9 | 33.0–37.2 |
| G3 | 611.0 | 661.8 | 824.6 | 42.7–43.7 |
| G4 | 346.0 | 367.3 | 560.5 | 47.9–48.9 |
| G5 | 328.0 | 373.8 | 516.6 | 37.2–38.2 |
| G6 | 323.0 | 377.6 | 573.8 | 47.9–48.9 |

AI LIVE tại sáu mẫu quan sát nằm trong khoảng 162.0–611.0 ms. So với thời gian truyền và phản hồi qua mạng Cooja, thời gian xử lý ảnh và xác nhận cử chỉ là các giai đoạn cần được quan tâm trong quá trình tối ưu. Tuy nhiên, do khác miền thời gian và chưa có phép đo riêng cho Hold và Pre-Edge, không thể xác định tỷ trọng chính xác của từng giai đoạn trong độ trễ đầu cuối.

Thời gian Cam → Light của 30 giao dịch đạt 367.3–943.9 ms, trung bình 594.6 ms. Giá trị trung bình của Light 1 đến Light 5 lần lượt là 514.4, 554.5, 595.6, 637.1 và 671.7 ms. Cử chỉ tắt đèn ghi nhận thời gian hoàn tất nhóm lớn nhất (943.9 ms). Các kết quả phản ánh sáu lượt kiểm thử cụ thể, chưa đại diện cho độ trễ trung bình của hệ thống dưới các điều kiện tải mạng khác nhau.

Các Light Node được mô phỏng trong Cooja; mức sáng phần trăm biểu thị trạng thái lưu tại thiết bị. Việc đánh giá đầy đủ độ trễ đầu cuối cần bổ sung phép đo riêng cho giai đoạn nhận dạng, giữ cử chỉ, phát yêu cầu và tiếp nhận ACK trên cùng đồng hồ. Cần thực hiện thêm các lượt kiểm thử với điều kiện ánh sáng, số hop và tải mạng khác nhau, đồng thời đánh giá độ chính xác nhận dạng và khả năng vận hành trên phần cứng thực tế.

### 3.6. Kết luận

Đề tài đã xây dựng hệ thống điều khiển năm thiết bị chiếu sáng bằng cử chỉ bàn tay, kết hợp MediaPipe Hand Landmarker với mạng 6LoWPAN/IPv6 trong Cooja. Khối nhận dạng xử lý tối đa hai bàn tay và ánh xạ tổng số ngón thành sáu chức năng. Edge kiểm tra độ ổn định, truyền yêu cầu CoAP Confirmable qua UDP/IPv6 và đối chiếu phản hồi của từng Light Node. RPL hỗ trợ định tuyến multi-hop; 6LoWPAN thích ứng dữ liệu với liên kết IEEE 802.15.4.

Quá trình kiểm thử xác nhận đủ sáu chức năng với 30 yêu cầu và 30 ACK hợp lệ, tương ứng 100% trong phạm vi thực nghiệm. Cả năm Light Node ghi nhận hai hop; Net đạt 13.6–24.5 ms và RTT đạt 32.9–48.9 ms theo đồng hồ mô phỏng. Thời gian thực từ nhận dạng đến khi từng đèn thực thi đạt 367.3–943.9 ms, trung bình 594.6 ms. Cử chỉ sáu ngón điều khiển thành công cả năm đèn chuyển từ tắt sang bật, giữ mức sáng 70% và chế độ 1.
