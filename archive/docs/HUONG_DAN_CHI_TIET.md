# Điều khiển đèn qua 6LoWPAN bằng ký hiệu số 1 đến 6

Phiên bản 3 dùng sáu ký hiệu số 1, 2, 3, 4, 5 và 6 để điều khiển năm đèn trong Contiki classic 3.0 và Cooja. Mỗi số xác định một lệnh; thời gian giữ không phân biệt loại lệnh. Số 1 đến 5 dùng một tay, tay còn lại nắm lại. Số 6 dùng một tay giơ năm ngón và tay kia giơ một ngón. Có thể đổi vai trò hai tay.

Đầu vào gồm mười tín hiệu mức duỗi ngón mô phỏng, chưa phải ảnh camera hoặc bàn tay người thật. Bộ nhận dạng chạy bằng C tại Edge, không cần training. Hướng dẫn trình bày dữ liệu, phép tính, cách gửi lệnh CoAP và debug từng bước. Kết quả của các phiên bản trước được giữ riêng và không đại diện cho bản số 1 đến 6.

## 1 Sáu ký hiệu và lệnh điều khiển

| Số | Cách giơ tay trong demo | Lệnh | Nhãn C |
|---|---|---|---|
| 1 | Một ngón trỏ, tay kia nắm | Bật một đèn | G_ONE = 1 |
| 2 | Trỏ và giữa, tay kia nắm | Tắt một đèn | G_TWO = 2 |
| 3 | Trỏ, giữa, áp út; tay kia nắm | Tăng sáng 20 mức | G_THREE = 3 |
| 4 | Bốn ngón trừ ngón cái; tay kia nắm | Giảm sáng 20 mức | G_FOUR = 4 |
| 5 | Cả năm ngón, tay kia nắm | Chuyển mode 0 → 1 → 2 → 0 | G_FIVE = 5 |
| 6 | Năm ngón một tay và một ngón tay kia | Đảo bật/tắt từng đèn trong nhóm năm đèn | G_SIX = 6 |

Thao tác: nắm cả hai tay, giơ ký hiệu, giữ ổn định rồi nắm cả hai tay lại. Mọi ký hiệu dùng cùng khoảng giữ hợp lệ từ 300 đến 2400 ms. Giữ số 2 trong 600, 1100 hoặc 1800 ms đều là tắt đèn. Không còn vùng từ chối 900 đến 1500 ms và không còn nhãn ngắn/dài.

Quy ước số 6 là 5+1, không phải ký hiệu một tay cái+út. Hai tay giơ 3+3, 4+2 hoặc hai ngón chia 1+1 không thuộc bộ ký hiệu này. Bộ nhận dạng đếm số ngón trên từng tay, không bắt buộc đúng tên các ngón như trong ví dụ demo. Sáu số tạo sáu dáng tay theo quy ước đã định nghĩa.

| Yêu cầu còn lại | Cách thực hiện |
|---|---|
| CoAP và 6LoWPAN | CoAP CON POST /light qua IPv6 và RPL |
| Năm đèn và điều khiển nhóm | Node 3 đến 7, nhóm dùng năm unicast tuần tự |
| Multi hop và tải nền | Topology chuỗi, node 8 phát UDP |
| Accuracy và latency | So nhãn, ghép SEND với APPLY và ACK theo sequence |

## 2 Môi trường và phạm vi mô phỏng

Dùng Contiki classic 3.0 với apps/er-coap, rest-engine và net/rpl. Mặc định là Cooja mote, không yêu cầu compiler MSP430. Sky cần toolchain và kiểm tra bộ nhớ riêng; chưa được kiểm chứng cho phiên bản này. Không dùng nguyên bộ code này với Contiki-NG vì API khác.

Một sample_t chứa extension[10]. Chỉ số 0 đến 4 là tay phải, 5 đến 9 là tay trái; trong mỗi tay theo thứ tự cái, trỏ, giữa, áp út, út. Mỗi giá trị từ 0 đến 100 biểu diễn mức duỗi đã chuẩn hóa: thấp là gập, cao là duỗi. Đây không phải điện áp ADC thô, ảnh camera hoặc phần trăm tin cậy của AI.

Mỗi cửa sổ có 64 mẫu, chu kỳ yêu cầu 50 ms. Với CLOCK_SECOND bằng 1000, thời gian thu mẫu là 3,2 giây. Bộ nhận dạng chạy sau khi thu hết cửa sổ, nên không phản hồi ngay khi giữ đủ 300 ms. Chưa có phân đoạn tự động một luồng bàn tay liên tục; dữ liệu sinh sẵn có đoạn nắm tay ở đầu và cuối.

Hai mảng generated và captured dùng 64 × 10 = 640 byte mỗi mảng. Mười kênh không đồng nghĩa mười mote: Edge đọc cả hai tay, còn mạng vẫn có tám mote. Nếu chuyển sang phần cứng ít RAM cần kiểm tra linker map và có thể xử lý theo luồng.

## 3 Kiến trúc và luồng dữ liệu

| ID | Vai trò | IPv6 |
|---|---|---|
| 1 | RPL Root và đích nhận tải nền | fd00::1 |
| 2 | Edge và CoAP client | fd00::2 |
| 3 đến 7 | Năm Light Node, đồng thời chuyển tiếp RPL | fd00::3 đến fd00::7 |
| 8 | Traffic Generator | fd00::8 |

Luồng xử lý: sinh dữ liệu, lấy mẫu bằng timer, lọc từng kênh, đếm ngón mỗi tay, kiểm tra ký hiệu và nhả tay, đổi số thành lệnh, gửi CoAP, cập nhật đèn rồi kiểm tra phản hồi. Root dựng mạng định tuyến nội bộ; demo này không cần Internet hoặc border router nối ra máy tính.

gesture_generate nhận ground truth để tạo dữ liệu kiểm thử. gesture_classify chỉ nhận mảng mẫu, chu kỳ và con trỏ features; không nhận nhãn đúng. predicted được so với truth sau phân loại. light_op_for_number ánh xạ số đã nhận dạng sang mã lệnh CoAP.

## 4 Có cần training không

Bộ nhận dạng dùng trung vị, ngưỡng có hysteresis, số ngón từng tay và kiểm tra thời gian. Các luật được viết bằng C, không có trọng số học từ dữ liệu nên không cần training. Vẫn phải kiểm thử nhiễu, tín hiệu không hợp lệ, biên thời gian và việc ánh xạ đúng lệnh.

Nếu muốn giơ tay thật trước camera, cần thêm bộ biến ảnh thành đặc trưng cho cả hai tay; bản này chưa có phần đó. Nếu dùng cảm biến gập thật, cần chuẩn hóa và hiệu chuẩn từng kênh. Ngưỡng 30/70 và thời gian 300/2400 ms là quy ước mô phỏng, không được xem là ngưỡng chung cho mọi cảm biến.

## 5 Dữ liệu mô phỏng và lọc nhiễu

gesture-data.c tạo mười kênh. Mức gập nền mỗi kênh nằm trong 8 đến 20, mức duỗi trong 80 đến 92. Cộng nhiễu đều từ âm NOISE_LEVEL đến dương NOISE_LEVEL rồi chặn về 0 đến 100. Bộ sinh chọn tay chính giả ngẫu nhiên, tạo 4 đến 6 mẫu nắm tay đầu và 10 đến 38 mẫu giữ ký hiệu; phần còn lại nắm tay. Thời gian giữ 500 đến 1900 ms được chọn độc lập với số ký hiệu.

Mỗi kênh lọc trung vị của mẫu hiện tại và hai mẫu trước. Ví dụ trung vị của 90, 0, 90 là 90, nên một xung sụt đơn lẻ có thể bị loại. Đầu cửa sổ lặp mẫu đầu để đủ ba giá trị.

```c
filtered = median3(current, previous, previous_previous);
if(filtered >= 70) state = 1;
else if(filtered <= 30) state = 0;
/* 31..69: giu trang thai da biet truoc do */
```

Hysteresis dùng hai ngưỡng để tránh đổi trạng thái liên tục gần một ngưỡng. Trạng thái ban đầu chưa biết; nếu mẫu đầu không đủ để xác định gập hoặc duỗi, bộ nhận dạng trả UNKNOWN. Đây là giới hạn bảo thủ: nhiễu lớn làm nhiều cửa sổ bị từ chối. Tăng số kênh cũng tăng khả năng có ít nhất một kênh khởi tạo mơ hồ.

## 6 Tính số ngón và nhận dạng

Sau lọc, cộng trạng thái ở chỉ số 0 đến 4 để được right_fingers, cộng 5 đến 9 để được left_fingers. Tổng fingers bằng hai số này cộng lại. Ví dụ tay phải có mức lọc 12, 86, 91, 88, 10, tay trái có 10, 12, 11, 16, 14: ba ngón tay phải duỗi, tay trái không có ngón duỗi, nên ký hiệu là số 3.

| Biến | Ý nghĩa | Ví dụ |
|---|---|---|
| right_fingers và left_fingers | Số ngón duỗi từng tay | 3 và 0 |
| fingers | Tổng số ngón trong đoạn giữ | 3 |
| held_samples | Số mẫu liên tiếp giữ nguyên số ngón mỗi tay | 12 |
| hold_ms | held_samples × period_us / 1000 | 12 × 50000 / 1000 = 600 |
| released | Có ít nhất ba mẫu nắm cả hai tay ở cuối | 1 |
| reject_reason | Lý do từ chối; 0 là hợp lệ | 0 |

Giải thuật thực hiện lần lượt: kiểm tra miền dữ liệu; lọc và đếm từng tay; yêu cầu ba mẫu đầu nắm cả hai tay; tìm đoạn ký hiệu; kiểm tra 1 đến 5 trên một tay hoặc 5+1 cho số 6; yêu cầu số ngón từng tay giữ nguyên; kiểm tra trở về nắm tay và không có ký hiệu thứ hai; kiểm tra thời gian từ 300 đến 2400 ms; trả về số đã nhận dạng.

Chu kỳ lấy mẫu được tính từ SAMPLE_TICKS và CLOCK_SECOND, truyền vào hàm dưới dạng microsecond. Bộ lọc có thể làm trễ cạnh một mẫu; ví dụ test lý tưởng cạnh lên và xuống đều trễ một mẫu nên độ dài đoạn giữ không đổi. Với tín hiệu nhiễu hoặc chuyển tay từ từ, phải đọc đặc trưng sau lọc, không đoán từ nhãn sinh dữ liệu.

Độ phức tạp O(N × 10), tương đương O(N) với mười kênh cố định. Không dùng số thực. uint8_t chứa mức duỗi và số ngón; uint16_t chứa hold_ms; uint32_t chứa tích số mẫu với thời gian microsecond. Ký hiệu có số ngón thay đổi lúc đang giữ bị từ chối; chưa có cơ chế chờ ổn định sau chuyển động giơ tay tự nhiên.

## 7 Ánh xạ số thành lệnh

Nhãn nhận dạng nay bằng số 1 đến 6. Mã giao thức cũ vẫn quy định OP_OFF = 1 và OP_ON = 2, vì vậy không được gán op = predicted. Hàm light_op_for_number thực hiện bảng ánh xạ rõ ràng.

| Số nhận dạng | Mã op gửi đi | Hành động |
|---|---|---|
| 1 | OP_ON = 2 | on = 1 |
| 2 | OP_OFF = 1 | on = 0 |
| 3 | OP_UP = 3 | brightness = min(100, brightness + 20) |
| 4 | OP_DOWN = 4 | brightness = max(0, brightness - 20) |
| 5 | OP_MODE = 5 | mode = (mode + 1) % 3 |
| 6 | OP_TOGGLE = 6 | on = 1 - on, gửi riêng từng đèn |

Ví dụ số 3 giữ 12 mẫu ở chu kỳ 50000 microsecond: hold_ms bằng 600, predicted bằng 3 và op bằng 3. Nếu brightness bằng 90 thì kết quả là 100. Cùng số 3 giữ 36 mẫu có hold_ms bằng 1800 vẫn là tăng sáng. Muốn giảm sáng phải đổi sang số 4.

Chỉ phát lệnh sau khi thu xong cửa sổ và thấy nắm tay trở lại. Mỗi cửa sổ hợp lệ tạo một lệnh cho đèn đơn hoặc năm giao dịch cho lệnh nhóm. Giữ quá lâu, không nhả tay, đổi ký hiệu hoặc dữ liệu sai đều không tự phát lệnh.

## 8 Giải thuật điều khiển đèn

Mỗi đèn lưu on thuộc 0 hoặc 1, brightness từ 0 đến 100 và mode thuộc 0, 1, 2. Khởi tạo on bằng 0, brightness bằng 50, mode bằng 0. Tăng sáng tính min(100, brightness + step); giảm sáng tính max(0, brightness − step). Ví dụ 90 tăng 20 thành 100; 10 giảm 20 thành 0. Dùng số không dấu rồi trừ trực tiếp có thể quay về giá trị rất lớn, nên code so sánh trước khi trừ.

Thay brightness hoặc mode không tự bật đèn. Đèn đang OFF có thể thay brightness lưu sẵn và dùng khi ON lại. Brightness bằng 0 làm đầu ra LED tắt dù on vẫn bằng 1. Điều này phải được giải thích khi nhìn LED: trạng thái phần mềm và ánh sáng đầu ra không hoàn toàn giống nhau.

Mode 0 hiển thị LED đỏ, mode 1 hiển thị LED xanh lá, mode 2 nhấp nháy. LED Cooja không có thanh cường độ ánh sáng thật; phần trăm brightness được chứng minh bằng trạng thái APPLY và ACK. Không gọi đây là PWM vật lý hoặc đo độ rọi.

G1 đến G5 điều khiển một đèn; đèn đích luân phiên sau mỗi nhóm sáu lượt: ID 3, 4, 5, 6, 7 rồi quay lại. G6 thực hiện năm unicast CoAP lần lượt. Điều khiển nhóm không phải multicast và không nguyên tử: có thể 4 đèn nhận được còn một đèn timeout. Tỷ lệ thành công nhóm phải yêu cầu cả năm đèn được xác nhận.

## 9 CoAP và chống thực thi lặp

Edge dùng CoAP Confirmable POST tới coap://[fd00::ID]:5683/light. POST phù hợp vì tăng sáng, đổi mode và toggle là các thao tác làm thay đổi trạng thái tương đối. Resource còn hỗ trợ GET để đọc trạng thái; GET không làm thay đổi đèn. Nội dung gói dùng application/octet-stream để giảm kích thước và không phải parse chuỗi JSON trên mote.

| Byte request | Nội dung | Ví dụ |
|---|---|---|
| 0 | Version | 1 |
| 1 | Op theo light_op_for_number | Số 1 gửi op 2 để bật |
| 2 và 3 | Sequence, byte cao trước | 0 và 17 là seq 17 |
| 4 và 5 | Trial, byte cao trước | 0 và 2 là lượt 2 |
| 6 | Step | 20 cho tăng hoặc giảm sáng |
| 7 | Reserved, phải bằng 0 | 0 |

Phản hồi gồm 9 byte: version, hai byte sequence, node ID, on, brightness, mode, status, op. status bằng 0 là vừa thực thi; 1 là lệnh lặp đã xử lý trước đó. Edge chỉ ghi ACK thành công khi nhận code 2.04 và toàn bộ trường quan trọng hợp lệ. Một ACK rỗng ở tầng CoAP không tự chứng minh đèn đã thực thi đúng.

Tình huống cần chống lặp: đèn nhận tăng 20 từ 50 thành 70 nhưng gói phản hồi bị mất. CoAP có thể gửi lại cùng request. Nếu xử lý lại như lệnh mới, đèn lên 90 là sai. light_apply lưu sequence lớn nhất và toàn bộ request cuối. Cùng sequence và cùng nội dung thì trả DUPLICATE, không đổi trạng thái. Cùng sequence nhưng nội dung khác là lỗi. Sequence cũ bị từ chối. Gói mới hợp lệ được áp dụng một lần rồi lưu lại.

Phương án này giả định một Edge, xử lý tuần tự, số sequence không quay vòng trong một lần chạy và không reset riêng Edge giữa chừng. Nếu cần nhiều Edge hoặc reset nóng, phải thêm session ID và lưu trạng thái chống lặp theo từng nguồn. Bộ này giới hạn TEST_TRIALS để tránh quay vòng sequence; khi chạy một thí nghiệm mới, reset toàn bộ simulation.

CoAP tự quản lý retransmission theo Erbium của Contiki 3.0. Không dùng timer một giây tự chế rồi đồng thời để CoAP tiếp tục gửi lại. Khi COAP_BLOCKING_REQUEST kết thúc, code kiểm tra got_reply; ở bản classic 3.0 timeout có thể thoát mà không gọi callback nhận dữ liệu. FAIL nghĩa là chưa nhận phản hồi hợp lệ, không khẳng định đèn chắc chắn chưa đổi trạng thái.

## 10 Topology và chứng minh nhiều hop

Topology multi xếp Root 1, Light 3, Edge 2, Light 4, Light 5, Light 6, Light 7 thành một chuỗi với khoảng cách 40 đơn vị. Bán kính truyền là 45, bán kính nhiễu 70. Traffic 8 nằm cách Light 4 theo phương đứng 30 đơn vị. Các cạnh radio không có đường tắt Edge 2 đến Light 7. Khi tuyến đã ổn định theo chuỗi, Edge tới Light 3 hoặc Light 4 có thể một hop, tới Light 5 hai hop, tới Light 6 ba hop, tới Light 7 bốn hop.

Số hop trên là dự kiến từ topology, phải kiểm chứng bằng log. Mỗi gói xuất phát có IPv6 Hop Limit bằng 64. Mỗi router chuyển tiếp giảm một. Tại đèn, số liên kết đã đi qua bằng 64 trừ Hop Limit nhận được cộng 1. Nhận 64 nghĩa là một hop; nhận 61 nghĩa là bốn hop. Đây là số hop của request được nhận, không bao gồm chiều phản hồi và các lần gửi lại.

Không dùng rank chia cho một hằng số để kết luận hop count. RPL rank phụ thuộc objective function và chất lượng tuyến. Khoảng cách vẽ trên màn hình cũng chưa đủ làm bằng chứng: mở Tools → Radio messages, bật bộ phân tích 6LoWPAN, quan sát một request cùng sequence đi qua các mote. Chụp hình topology và lưu dòng APPLY có hops lớn hơn 1.

Topology compact đặt tất cả mote gần nhau nhưng không được tự gọi mọi giao dịch là một hop. Với RPL, hai node ở gần vẫn có thể gửi qua Root theo bảng route. Hãy so sánh hop count đo được, hoặc so sánh theo từng đèn trong topology multi.

## 11 Cách tổ chức code Contiki

| Hàm hoặc process | Đầu vào và nhiệm vụ | Khi cần debug |
|---|---|---|
| gesture_generate | Nhãn, trial, seed, nhiễu → mảng mẫu | Mẫu đầu vào bất thường |
| gesture_classify | Mảng mẫu → features và predicted | Nhận dạng sai hoặc UNKNOWN |
| light_op_for_number | Số 1 đến 6 → mã lệnh CoAP | Số 1 lại tắt đèn hoặc số 2 lại bật |
| light_apply | Request và trạng thái cũ → trạng thái mới | Tăng sai, toggle hai lần |
| service_process | Địa chỉ IPv6, RPL, resource, thống kê mạng | Node không tham gia DAG |
| edge_process | Lấy mẫu, nhận dạng, tạo và gửi request | Có gesture nhưng không có SEND |
| response_handler | Kiểm tra code và payload phản hồi | Có APPLY nhưng không ACK |
| traffic_process | Phát UDP 64 byte tới Root | Đổi tải nhưng không có khác biệt |
| display_process | Cập nhật LED theo state mỗi 250 ms | Log đúng nhưng LED khó quan sát |
| metrics.js | Ghép sự kiện bằng seq và target | Số liệu thiếu hoặc sai mẫu số |

Contiki dùng tiến trình hợp tác và protothread. PROCESS_WAIT_EVENT_UNTIL nhường CPU cho các tiến trình khác, không giữ CPU trong vòng while chờ. COAP_BLOCKING_REQUEST ở đây là chờ trong protothread, không dừng cả mote, nên mạng và timer khác vẫn được xử lý.

Biến cần tồn tại qua các điểm chờ được khai báo static. Ví dụ trial, sample_index, timer và request không được để thành biến local tự động rồi giả định chúng giữ nguyên sau khi process nhường CPU. Callback phải đọc payload theo độ dài; dữ liệu mạng không phải chuỗi luôn có ký tự kết thúc 0. Các tham số của callback được ép kiểu và kiểm tra trước khi dùng.

uint8_t chứa mức duỗi, số ngón và byte giao thức; uint16_t chứa sequence và hold_ms; uint32_t chứa tích số mẫu với chu kỳ microsecond. Bộ sinh dùng int16_t tạm thời để cộng nhiễu âm trước khi chặn về 0 đến 100. Dấu * trong sample_t *samples là con trỏ tới mẫu đầu tiên của mảng. features_t *features cho phép hàm ghi đặc trưng ra vùng nhớ người gọi cung cấp. const bảo đảm hàm không sửa đầu vào thông qua con trỏ đó.

## 12 Thực hành trên máy ảo

Giải nén thư mục BTL_6LoWPAN_Gesture vào ~/contiki/examples. Kiểm tra đường dẫn thật của máy ảo, không gõ một đường dẫn khác chỉ vì ví dụ dùng tên contiki. Mở Terminal trong Ubuntu của máy ảo, không chạy các lệnh make này ở PowerShell của Windows.

```bash
cd ~/contiki/examples/BTL_6LoWPAN_Gesture
bash tools/check_vm.sh ~/contiki
bash tools/test_core.sh 10
python3 tools/make_scenario.py --topology multi --load 0 --trials 60 --output \
  demo_numbers.csc
cd ~/contiki/tools/cooja
ant run
```

Trong Cooja chọn File → Open simulation → Browse, mở demo_numbers.csc. Cấu hình tự tạo một loại Cooja mote và 8 instance; không phải tạo tám loại firmware. Node ID quyết định vai trò. Nếu Cooja hỏi compile, giữ lệnh trong cấu hình rồi xác nhận. Mở Mote output để xem các dòng BOOT, NET và CFG; mở Simulation Script Editor để xem log thống kê.

Bấm Start. Trước 90 giây chưa có tải nền; từ 90 giây Traffic Generator hoạt động nếu load lớn hơn 0; từ 120 giây Edge bắt đầu lấy mẫu. Đây là thời gian mô phỏng, không phải thời gian đồng hồ trên máy tính. NET có DAG bằng 1 là dấu hiệu đã tham gia mạng, nhưng chưa tự chứng minh mọi tuyến xuống đèn đã sẵn sàng. Nếu lượt đầu liên tục thất bại, kiểm tra route và có thể tăng warmup rồi chạy lại toàn bộ các kịch bản cùng cấu hình.

Khi chạy hết TEST_TRIALS, chương trình in DONE và script in SUMMARY rồi kết thúc test. Lưu log ScriptRunner, không chỉ chụp vài dòng cuối. Khi chạy headless, file COOJA.testlog được tạo trong thư mục chạy Java. Khi chạy GUI, dùng chức năng lưu hoặc chép đầy đủ log của Simulation Script Editor. Nếu log thiếu DONE thì báo lần chạy chưa hoàn chỉnh.

Để đổi mức tải, tạo một cấu hình mới và mở simulation mới từ 0. Lệnh compile trong cấu hình có make clean để tránh dùng object còn giữ BG_PPS của lần trước. Nếu sửa metrics.js, phải tạo lại file csc vì script được nhúng vào file lúc tạo.

```bash
cd ~/contiki/examples/BTL_6LoWPAN_Gesture
python3 tools/make_scenario.py --topology multi --load 5 --seed 101 --output multi_5.csc
python3 tools/make_scenario.py --topology multi --load 20 --seed 101 --output multi_20.csc
python3 tools/make_scenario.py --topology compact --load 0 --seed 101 --output compact_0.csc
```

Nếu cần cách dựng bằng tay để hiểu: tạo simulation dùng UDGM, thêm loại Cooja mote từ firmware/gesture-net.c, dùng make gesture-net.cooja TARGET=cooja và đường dẫn CONTIKI phù hợp, tạo 8 mote ID 1 đến 8, đặt tọa độ theo mục 10, chọn Script Editor và dán tools/metrics.js rồi kích hoạt trước khi Start. Dùng cách tự sinh cấu hình giúp giảm sai lệch giữa các lần chạy.

## 13 Cách tính số liệu

Accuracy bằng số cửa sổ predicted bằng truth chia tổng số cửa sổ, nhân 100 phần trăm. UNKNOWN vẫn nằm trong mẫu số và tính là sai. Confusion matrix có sáu hàng nhãn thật và bảy cột dự đoán, gồm cột 0 cho UNKNOWN. Nếu MOCK_COMMANDS bằng 1, script trả NA_MOCK thay vì báo accuracy giả.

Confirmed success bằng số giao dịch có ACK ứng dụng hợp lệ chia số SEND duy nhất, nhân 100 phần trăm. Retransmission không tạo SEND mới trong log ứng dụng nên không làm phình mẫu số. Applied rate bằng số giao dịch có APPLY hợp lệ chia số SEND. Có thể applied rate lớn hơn confirmed success nếu phản hồi bị mất. Một trừ confirmed success là tỷ lệ chưa xác nhận ở tầng ứng dụng, không phải xác suất mất mỗi gói radio.

End to end success bằng số cửa sổ nhận dạng đúng và tất cả đèn đích được xác nhận chia tổng số cửa sổ. Nhận dạng sai nhưng giao đúng một lệnh khác vẫn là thất bại ở chỉ số này. Group success tính riêng các lượt truth bằng G6, yêu cầu dự đoán đúng G6 và cả năm đèn được xác nhận.

RTT ứng dụng bằng thời điểm ACK trừ thời điểm SEND. Apply delay bằng thời điểm APPLY đầu tiên trừ SEND. E2E latency bằng thời điểm ACK cuối cùng của lượt thành công trừ BEGIN, gồm lấy mẫu, xử lý, truyền và các khoảng chờ giữa lệnh nhóm. Script dùng time toàn cục của Cooja tính bằng microsecond, chia 1000 để ra ms; không lấy đồng hồ hai mote khác nhau trừ trực tiếp.

RTT và latency chỉ thống kê trên các mẫu đã có sự kiện thành công tương ứng. Timeout không được ghi thành 0 ms hoặc âm thầm bỏ khỏi success rate. Khi tải nặng, latency trung bình của các mẫu còn sống có thể giảm vì các mẫu chậm đã timeout, nên luôn đọc latency cùng tỷ lệ thành công.

p95 tính theo nearest rank: sắp xếp latency tăng dần, lấy vị trí làm tròn lên 0,95 nhân số mẫu, với cách đánh số bắt đầu từ 1. Ví dụ 20 mẫu thì lấy mẫu thứ 19. Với quá ít mẫu, p95 không ổn định; không dùng một lượt sáu gesture để kết luận robustness.

## 14 Thiết kế thực nghiệm

Chạy ít nhất hai topology compact và multi, ba mức tải 0, 5 và 20 gói mỗi giây, ba seed mạng 101, 102 và 103. Giữ DATA_SEED, noise, số gesture, payload, radio model, CSMA, RDC và warmup như nhau giữa các mức tải. Có thể thêm 50 gói mỗi giây để tạo stress. UDP payload 64 byte ở 20 gói mỗi giây tương ứng 10,24 kbit mỗi giây tải ứng dụng được yêu cầu, chưa gồm header, các hop và retransmission.

Một lần benchmark nên có 120 gesture, tương ứng 20 mẫu mỗi lớp trước khi có nhãn sai. Với nhận dạng đủ sáu lớp đúng, một chu kỳ có 5 lệnh đơn và 5 lệnh của nhóm, nên 120 gesture tạo 200 giao dịch đích. Nếu có UNKNOWN hoặc nhầm lớp, số SEND thực tế có thể khác; lấy số trong log, không ép bằng 200.

Tốc độ phát nền bị lượng tử bởi clock và lịch tiến trình. Code chia khoảng tick bằng phần dư để xấp xỉ tốc độ yêu cầu. Các dòng NET chứa tổng bg_tx và bg_rx giúp kiểm tra nguồn tải có thật hoạt động; không lấy hai tổng ở các thời điểm khác nhau để gọi là packet loss chính xác. Payload 64 byte cộng header có thể chịu ảnh hưởng nén hoặc phân mảnh; kiểm tra Radio messages trước khi diễn giải.

NullRDC giữ radio sẵn sàng, CSMA vẫn xử lý tranh chấp. Đây là lựa chọn cố định để bài tập trung vào điều khiển và tải mạng. Không suy ra mức tiêu thụ pin của một hệ thống chạy ContikiMAC từ kết quả này. UDGM là mô hình radio lý tưởng hóa; success_ratio bằng 1 không ngăn mọi va chạm hoặc lỗi hàng đợi khi tải lớn.

Script run_batch.sh chạy 18 kịch bản và tạo CSV tổng hợp. Báo cáo theo từng seed rồi trình bày trung bình và độ phân tán giữa các seed. Không lấy trung bình các p95 rồi gọi đó là p95 gộp của toàn bộ dữ liệu; nếu muốn p95 gộp phải ghép các latency gốc. Không kết luận tải tăng luôn làm mọi chỉ số giảm một cách đơn điệu.

## 15 Debug nghĩa là gì và thực hiện thế nào

Debug là xác định chương trình sai ở bước nào, đo trạng thái tại bước đó, thử một giả thuyết và sửa đúng nguyên nhân. Build thành công chỉ chứng minh mã qua biên dịch và liên kết; không chứng minh có route, gói đúng hay thuật toán đúng.

Quy trình nên dùng: mô tả điều mong đợi; ghi điều thực tế; tìm điểm đầu tiên hai điều khác nhau; đặt một giả thuyết; thêm log hoặc breakpoint để kiểm tra; chỉ sửa phần liên quan; chạy lại ca lỗi và một ca trước đây vẫn đúng. Tránh sửa ngưỡng nhận dạng, port, timer và topology cùng lúc vì không biết thay đổi nào có tác dụng.

| Dấu hiệu | Đã xác nhận được | Bước kiểm tra tiếp theo |
|---|---|---|
| Không có BOOT | Chưa thấy firmware chạy đúng | Kiểm tra compile, loại mote và ID |
| BOOT có nhưng DAG 0 | Mote đã chạy, chưa vào DAG tại mốc đo | Root ID 1, khoảng cách, cấu hình IPv6 |
| GESTURE ra 0 | Classifier chủ động từ chối | Xem fingers, hold_ms, released và reject_reason |
| GESTURE đúng nhưng không SEND | Lỗi ở tạo lệnh hoặc nhánh điều khiển | predicted, first_target, last_target |
| Có SEND, không APPLY | Chưa thấy request đến handler | Route, địa chỉ, CoAP URI, thời gian chờ |
| Có APPLY, không ACK | Đèn đã xử lý, Edge chưa xác nhận | Chiều phản hồi, timeout, BAD_ACK |
| Brightness tăng hai lần | Có thể thực thi lặp | So sequence và status DUPLICATE |
| LED tắt nhưng on bằng 1 | Chưa đủ để kết luận lỗi | brightness có bằng 0, mode blink không |
| Đổi load nhưng log vẫn CFG cũ | Có thể dùng object hoặc firmware cũ | Make clean và mở simulation mới |
| Chỉ số đẹp bất thường | Chưa chứng minh hệ thống tốt | MOCK_COMMANDS, nhãn đầu vào, mẫu số, seed |

Muốn xem từng mẫu, sinh cấu hình với --trace 1 và --trials 6. TRACE_SAMPLES tăng lượng log, nên tắt khi benchmark. Muốn cô lập mạng, dùng --mock 1: dữ liệu và thuật toán vẫn có thể chạy nhưng predicted được thay bằng truth để tạo lệnh xác định. Chế độ này chỉ kiểm tra mạng và đèn; không được báo accuracy của nhận dạng.

```bash
python3 tools/make_scenario.py --trials 6 --trace 1 --output debug_gesture.csc
python3 tools/make_scenario.py --trials 6 --mock 1 --output debug_network.csc
```

Breakpoint là điểm tạm dừng tại một dòng code để xem biến. Với Sky và Cooja có plugin Source Code/Debugger của MSPSim, có thể dừng tại gesture_classify, light_apply và response_handler rồi theo dõi features, lamp.state và sequence. Tên menu tùy bản Cooja. Với Cooja mote mặc định, trước hết dùng log và bộ test C; không giả định có giao diện debug nguồn giống Sky.

Nếu dùng GDB với bộ test C trên máy ảo, biên dịch thêm -g -O0, đặt break gesture_classify, chạy và dùng next, step, print để xem từng phép tính. Đó là debug thuật toán độc lập, không phải đo mạng. Một breakpoint trên MCU mô phỏng có thể làm thay đổi tiến độ thời gian; không dùng phiên đang dừng debug làm số liệu latency chính thức.

## 16 Ba ca debug minh họa

Ca 1: GESTURE có predicted bằng 1 nhưng đèn tắt. Số 1 phải gửi OP_ON bằng 2. Xem trường op ở SEND; nếu op bằng 1, lỗi nằm ở ánh xạ số sang lệnh, thường do giữ lại phép gán op = predicted của bản cũ. Chưa có bằng chứng lỗi định tuyến.

Ca 2: mong đợi số 6 nhưng predicted bằng 0, right_fingers bằng 3, left_fingers bằng 3 và reject_reason bằng 7. Bộ luật từ chối đúng vì quy ước số 6 là 5+1. Nếu right/left bằng 5/1 nhưng reject_reason bằng 5 thì kiểm tra thiếu nhả tay hoặc thiếu ba mẫu nắm tay ở cuối.

Ca 3: SEND seq 17 đến ID 7 có APPLY seq 17 nhưng không có ACK. Request đã đến đèn; cần kiểm tra chiều phản hồi, BAD_ACK và timeout. Giữ nguyên sequence khi gửi lại cùng giao dịch để không tăng sáng hoặc toggle thêm lần nữa.

| reject_reason | Ý nghĩa |
|---|---|
| 0 | Đã nhận dạng hợp lệ |
| 1 | Dữ liệu hoặc chu kỳ sai, trạng thái đầu chưa xác định |
| 2 | Thiếu nắm cả hai tay đầu cửa sổ |
| 3 | Tổng số ngón lớn hơn 6 |
| 4 | Đổi số ngón mỗi tay hoặc có nhiều ký hiệu trong một cửa sổ |
| 5 | Thiếu nhả tay hoặc thiếu ba mẫu nắm tay cuối |
| 6 | Giữ dưới 300 ms |
| 7 | Chia số ngón giữa hai tay sai quy ước |
| 8 | Giữ trên 2400 ms |
| 9 | Cả cửa sổ không có ký hiệu |

Bật --trace 1 để xem FINGER_SAMPLE. Sau trial và sample_index có mười giá trị: năm ngón tay phải trước, năm ngón tay trái sau, mỗi tay theo thứ tự cái, trỏ, giữa, áp út, út. Dòng GESTURE gồm trial, truth, predicted, fingers, hold_ms, held_samples, released, reject_reason, sample_period_us, right_fingers, left_fingers.

Ví dụ trích từ log multi_load0_seed101 của bản mới:

```text
BTL,GESTURE,5,6,6,6,1700,34,1,0,50000,1,5
```

Lượt 5 có nhãn đúng 6, dự đoán 6, tổng sáu ngón, giữ 34 mẫu tương đương 1700 ms, đã nhả tay, không bị từ chối; chu kỳ 50000 microsecond, tay phải một ngón và tay trái năm ngón. Lượt này tạo năm SEND đến ID 3 đến 7.

Đặc trưng là kết quả tính toán, không phải bằng chứng cảm biến thật. Khi debug, tìm bước đầu tiên khác dự đoán: mẫu đầu vào, trạng thái sau lọc, số ngón từng tay, đoạn giữ, predicted, op, SEND, APPLY rồi ACK.

## 17 Tổ chức ba người và hoàn thành báo cáo

Người 1 chịu trách nhiệm gesture.h, gesture.c và gesture-data.c, tự chạy test_core và debug_gesture. Người 2 chịu trách nhiệm network trong gesture-net.c, topology và xác minh gói đi nhiều hop, dùng debug_network. Người 3 chịu trách nhiệm light-model, traffic, metrics.js và tổng hợp thực nghiệm. Chốt giao thức 8 byte và phản hồi 9 byte trước khi sửa độc lập. Không để mỗi người tự đổi enum hoặc thứ tự trường.

Báo cáo nên có kiến trúc, định nghĩa dữ liệu mô phỏng, giải thuật và phép tính minh họa, thiết kế CoAP và chống lặp, topology, phương pháp đo, bảng thực nghiệm, đánh giá hạn chế và kết luận theo số liệu. Giữ mã nguồn trong gói kèm, báo cáo chỉ đưa những đoạn cần giải thích. Không viết hệ thống đạt bao nhiêu phần trăm từ một con số đặt trước.

Ảnh bằng chứng cần có: topology đủ tám node; một GESTURE cho mỗi lớp; trạng thái ON và OFF; brightness thay đổi; ba mode; năm đèn cùng trial G6; request đi nhiều hop; CFG và NET của tải nền; SUMMARY và confusion matrix của từng kịch bản đại diện. Ghi seed, noise, load, số trial, phiên bản Contiki và ngày chạy cùng log để tái lập.

Kịch bản demo ngắn: mở simulation đã chuẩn bị, chờ RPL, cho sáu gesture chạy lần lượt, chỉ ra đèn và trạng thái trong log, chọn đèn xa để giải thích số hop, rồi mở một lần chạy có tải đã lưu để so sánh bảng. Không cần chờ toàn bộ 18 benchmark trong buổi demo; có thể trình bày log đã chạy và một lượt ngắn trực tiếp.

## 18 Bài tập đọc code

Tự dự đoán: số 2 giữ 12 mẫu hoặc 36 mẫu ở chu kỳ 50 ms tạo lệnh nào? Tay phải ba ngón, tay trái ba ngón có được số 6 không? Số 1 tương ứng op bằng bao nhiêu? Số 6 gửi đến bao nhiêu đèn? Giữ tay đến hết cửa sổ có phát lệnh không?

Đáp án: cả 600 và 1800 ms đều tạo lệnh tắt, op bằng 1. Hai tay 3+3 bị từ chối với REJECT_HANDS; số 6 cần 5+1 hoặc 1+5. Số 1 gửi op bằng 2. Số 6 gửi năm unicast lần lượt đến ID 3 đến 7. Thiếu nhả tay trả UNKNOWN. Hãy tìm đúng nhánh kiểm tra trong gesture.c và bảng ánh xạ trong light-model.c.

## 19 Kiểm chứng phiên bản số 1 đến 6

Đã build và chạy bốn kịch bản Contiki classic 3.0/Cooja: compact và multi, mỗi topology ở tải 0 và 20 gói/giây, seed mạng 101. Mỗi lượt dùng 30 cửa sổ, DATA_SEED=2026, NOISE_LEVEL=10, MOCK_COMMANDS=0. Cả bốn có DONE và TEST OK; 200/200 giao dịch được áp dụng và xác nhận, không phát hiện chuyển trạng thái sai. Multi ghi nhận 1 đến 4 hop; compact ghi nhận 2 hop.

Cùng 30 cửa sổ được phát lại ở bốn cấu hình và đều được nhận dạng đúng. Đây là kiểm thử hồi quy một seed, chưa phải đánh giá nhiều seed hoặc bàn tay thật. Một lượt debug riêng sáu ký hiệu xác nhận 384 mẫu, mỗi mẫu đủ mười kênh; không gộp lượt debug vào bảng bốn lượt chính.

Bộ test C kiểm tra sáu số trên cả hai tay, biên thời gian, 3+3, 4+2, 1+1, 7/10 ngón, thiếu nhả tay, đổi tay, nhiễu đơn lẻ, dữ liệu sai và ánh xạ lệnh; tất cả assertion đạt. Với 600 cửa sổ seed 6001, noise 0/10/30/60 lần lượt đúng 600/600/9/0, tức 100%/100%/1,5%/0%. Nhiễu mạnh làm bộ luật từ chối nhiều mẫu; không suy ra độ chính xác trên cảm biến thật.

Kiểm tra truy cập bộ nhớ và hành vi không xác định đạt. Bộ thống kê kiểm tra UNKNOWN, mất phản hồi, lệnh lặp và mẫu số. verify_number_log.py xác nhận đúng số ngón, op, đích và ACK. Xem kết quả mới cùng SHA256 nguồn tại results/numbers_v3; bảng RTT và môi trường chạy tại results/VERIFICATION.md. results/fingers_v2 và results/legacy_v1_motion chỉ chứa lịch sử các bản trước.

## 20 Tài liệu kỹ thuật

[1] Đề bài trong ảnh người dùng cung cấp và tài liệu Phân công triển khai BTL 6LoWPAN Gesture Contiki 3 người song song. Các tài liệu này quyết định phạm vi BTL.

[2] Contiki OS, source tag 3.0, examples/er-rest-example, apps/er-coap và examples/ipv6/rpl-udp. https://github.com/contiki-os/contiki/tree/3.0

[3] Contiki OS, mã nguồn Cooja tag 3.0, đặc biệt ScriptRunner và các cấu hình mô phỏng. https://github.com/contiki-os/contiki/tree/3.0/tools/cooja

[4] IETF RFC 7252, The Constrained Application Protocol. https://www.rfc-editor.org/rfc/rfc7252.html

[5] IETF RFC 6550, RPL IPv6 Routing Protocol for Low Power and Lossy Networks. https://www.rfc-editor.org/rfc/rfc6550.html

[6] IETF RFC 4944, Transmission of IPv6 Packets over IEEE 802.15.4 Networks. https://www.rfc-editor.org/rfc/rfc4944.html
