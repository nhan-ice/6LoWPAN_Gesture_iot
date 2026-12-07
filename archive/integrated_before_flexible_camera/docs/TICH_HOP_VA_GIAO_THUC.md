# Giải thích bản tích hợp và hướng dẫn đối chiếu

## 1. Gộp những phần nào?

| Thành phần | Nguồn | Điều chỉnh |
|---|---|---|
| `gesture.c`, `gesture-data.c`, `gesture.h` | BTL tổng thể | Giữ nguyên thuật toán, tín hiệu mô phỏng và ánh xạ ký hiệu |
| `light-model.c/.h` | BTL tổng thể | Giữ nguyên quy tắc on/brightness/mode và chống lặp |
| Root–Edge–Light | Gói btl-6lowpan-contiki3 | Thay hoàn toàn firmware mạng đơn cũ; tách các mote type |
| `/light/cmd`, payload chữ, CoAP CON POST | Gói mạng | Thêm trial/arg, kiểm tra đầu vào và phản hồi trạng thái |
| `light-stub.c` | Gói mạng | Điền chức năng xử lý đèn, LED, chống lặp và trả 2.04 |
| `edge-mock.c` | Gói mạng + BTL | Đầu ra bộ phân loại làm đầu vào client; nhóm gửi tới đủ 5 đèn |
| Topology và radio | Gói mạng | Giữ tọa độ của cả hai topology, sửa đường dẫn tương đối |
| Đo, tải nền, kiểm thử | BTL + bổ sung | Giữ bộ đo thời gian mô phỏng; thêm codec/test tích hợp |

Mã nguồn mạng được tích hợp và chỉnh để hoạt động cùng hệ thống, không chỉ đặt hai thư mục cạnh nhau. Gói mạng gốc chỉ phát lệnh mẫu, Light chưa thực thi, và mọi phản hồi đều bị coi là thành công. Nếu chép nguyên trạng, kết quả chưa chứng minh được chức năng đèn.

## 2. Tách hẳn Windows khỏi đường dữ liệu

Hai ZIP được chỉ định không chứa mã webcam của CAMERA V7. Bản này không nhập lại CAMERA V7: mẫu ngón tay sinh ở Edge Cooja, phân loại cũng ở đó. Không có client Windows, địa chỉ host, TCP listener, Serial Socket plugin, bridge, tunslip hoặc cấu hình chuyển cổng. `UIP_CONF_TCP=0`. Thư viện Contiki mô phỏng có giao diện `ContikiRS232` để Cooja đọc Mote output; giao diện ghi log nội bộ này không phải một kết nối mạng Windows–VM.

Windows có thể chỉ là máy chủ chạy phần mềm máy ảo. Khi Linux/Cooja đã mở, mô phỏng hoạt động độc lập. Muốn dùng camera thật sau này cần một yêu cầu triển khai khác; bản này không cung cấp đầu vào camera.

## 3. Hiểu thuật toán nhận dạng

Mỗi mẫu có 10 mức duỗi ngón 0–100, năm ngón mỗi tay. Một cửa sổ gồm 64 mẫu, chu kỳ yêu cầu 50 ms. Bộ sinh tạo tín hiệu có nhiễu; `gesture_classify()` chỉ nhận mẫu và chu kỳ, không nhận nhãn đúng.

Thuật toán dùng trung vị ba mẫu để giảm xung nhiễu đơn lẻ; hysteresis giữ trạng thái ngón ở vùng giữa ngưỡng 30 và 70. Nó đếm ngón từng tay, kiểm tra ký hiệu ổn định, có trạng thái nắm trước và sau, và thời gian giữ 0,3–2,4 giây. Số 1–5 phải nằm trên một tay; số 6 là cấu hình 5+1, không chấp nhận 3+3 hay 4+2. Nếu điều kiện sai thì trả UNKNOWN và không gửi lệnh.

`light_op_for_number()` chuyển số thành thao tác. Số 1 tương ứng ON, nhưng opcode nội bộ của ON là 2; số 2 tương ứng OFF, opcode là 1. Không được dùng trực tiếp nhãn số làm opcode. `command_name()` chuyển opcode thành chữ đúng với giao thức mới.

## 4. Từng lớp truyền làm gì?

**CoAP** biểu diễn yêu cầu điều khiển dạng POST tới tài nguyên `light/cmd`. Client dùng bản tin CON để Erbium thực hiện cơ chế xác nhận/gửi lại. Token và Message ID của CoAP phục vụ khớp giao dịch; `seq` là số thứ tự ở tầng ứng dụng, được server và client kiểm tra thêm.

**UDP** mang CoAP trên cổng 5683. UDP tự nó không đảm bảo giao hàng; cơ chế gửi lại ở đây thuộc CoAP. Gói UDP tải nền gửi đến root dùng cổng riêng 8765, không chứa lệnh đèn.

**IPv6** cung cấp địa chỉ `fd00::1`…`fd00::8`. **RPL** xây DAG về root và các tuyến cho mạng nhiều chặng. **6LoWPAN** thích ứng IPv6 với liên kết IEEE 802.15.4, bao gồm nén header và phân mảnh khi cần. Trong Cooja, môi trường UDGM quyết định các liên kết có thể liên lạc; dữ liệu đi qua ngăn xếp Contiki, không được JavaScript chuyển hộ giữa các nút.

MAC CSMA và RDC nullrdc được giữ từ BTL tổng thể để phù hợp mô phỏng; không dùng kết quả này để suy ra năng lượng tiêu thụ của một hệ thống duty cycling thật. PAN/kênh và các buffer thống nhất theo gói mạng mới. Không gán mỗi nút một PAN khác nhau.

## 5. Hợp đồng lệnh và ACK

Request đầy đủ: `seq=N&cmd=NAME&trial=T&arg=A`, tối đa 63 ký tự ASCII. `seq` trong 1…65535 và tăng trong một lần chạy; `trial` 0…65535; arg 0…100 cho tăng/giảm, 0 cho các thao tác khác. Thứ tự trường có thể khác nhưng không chấp nhận trường lặp, số tràn, tên lệnh lạ, ký tự NUL, trường thừa hoặc chuỗi bị cắt.

Định dạng gốc chỉ có seq/cmd vẫn được server nhận để hỗ trợ đối chiếu: trial = 0, arg = 20 khi tăng/giảm. Phiên bản tích hợp luôn gửi đủ trường. ACK có seq, node, op, on, bri, mode, status. `status=0` là thực thi mới, `status=1` là yêu cầu lặp đã thực thi trước đó. Server chỉ xử lý nguồn IPv6 của Edge 2; đây là ràng buộc mô phỏng, không phải xác thực mật mã.

Một phản hồi chỉ được ghi `BTL,ACK` khi code là 2.04 và các trường hợp lệ, khớp seq/node/op đang chờ. Phản hồi rỗng, `ACK,OK`, sai nút hoặc sai seq không xác nhận thành công. Bộ đo trong Cooja đối chiếu ACK với trạng thái `BTL,APPLY` và quy tắc thay đổi đèn.

Khi một yêu cầu bị gửi lại, server so seq và nội dung với lệnh gần nhất. Trùng hoàn toàn trả duplicate, không tăng sáng hay toggle lần nữa; cùng seq nhưng nội dung khác bị từ chối; seq cũ hơn cũng bị từ chối. Hợp đồng này dành cho một Edge, yêu cầu tuần tự và không reset một nút riêng lẻ giữa ca. Khi chạy lại hãy mở simulation mới từ thời điểm 0 để reset đồng bộ các nút.

## 6. Kết hợp lại cho kết quả gì?

Ví dụ ký hiệu 3 được phân loại đúng ở trial 2: bộ ánh xạ chọn BRIGHT_UP/20; Edge gửi request tới đèn mục tiêu; RPL đưa gói qua các router cần thiết; Light cập nhật brightness từ 50 lên 70; trả ACK chứa bri=70; Edge xác nhận và bộ đo tính trễ. Nếu trạng thái đèn trước đó OFF thì vẫn OFF vì mô hình gốc tách on và brightness.

Với ký hiệu 6, một thao tác người dùng trong mô phỏng sinh năm giao dịch unicast tới nodes 3–7. Mỗi đèn đảo trạng thái riêng. Chỉ khi cả năm phản hồi hợp lệ mới đánh dấu nhóm thành công. Đây không phải multicast, cũng không phải một thao tác đồng thời/atomic: có thể xuất hiện nhóm được thực hiện một phần khi mất liên lạc.

Mất ACK không đồng nghĩa đèn chưa thực thi. Nếu log có APPLY nhưng không có ACK, đèn có thể đã đổi trạng thái mà phía Edge chưa xác nhận. Báo cáo phân biệt `applied` và `confirmed`, thay vì gộp cả hai thành một tỷ lệ.

## 7. Đo đúng các đại lượng

- RTT = thời điểm Edge nhận ACK − thời điểm Edge SEND.
- Apply delay = thời điểm Light APPLY lần đầu − thời điểm SEND.
- E2E success = thời điểm ACK cuối cùng − BEGIN của lượt có nhận dạng đúng và mọi đèn được xác nhận; bao gồm thu mẫu.
- Hop request = 64 − Hop Limit tại Light + 1, do mọi nút được đặt Hop Limit ban đầu 64. Không dùng công thức này với một nguồn có Hop Limit khác.
- Accuracy = số nhãn dự đoán bằng nhãn dữ liệu mô phỏng / tổng lượt. Chỉ áp dụng MOCK_COMMANDS=0; không phải accuracy camera.

Tất cả mốc thời gian lấy từ đồng hồ mô phỏng chung của ScriptRunner để tránh tràn `clock_time()*1000` và lệch đồng hồ nút. Không dùng thời gian máy tính để tính độ trễ radio.

## 8. Chạy và xử lý lỗi

Nếu lỗi thiếu `er-coap-engine.h`, kiểm tra đúng Contiki classic 3.0 và đường dẫn `--contiki`. Nếu đổi vị trí thư mục, sinh lại CSC với `--contiki /duong/dan/tuyet/doi/contiki`.

Makefile tự bật tương thích GCC mới; có thể sinh lại với `--modern-gcc` để bật tường minh. Các cảnh báo của upstream vẫn hiển thị. Trên x86-64, build căn chỉnh lại stack và tránh dùng r12–r15 trong mã mote vì bộ chuyển ngữ cảnh của Contiki 3.0 không lưu các thanh ghi này. Đây là điều chỉnh build mô phỏng, không thay thuật toán hay giao thức và không sửa file trong cây Contiki. Mã codec/thuật toán của dự án được kiểm tra riêng với `-Wall -Wextra -Werror`. Nếu ScriptRunner không có JavaScript engine, dùng JDK 8.

Nếu có BOOT nhưng chưa thấy SEND, kiểm tra đã qua 120 giây mô phỏng, số mote đúng và RPL đã lập DAG. Nếu có FAIL, đọc cả APPLY/ACK, thử topology gần với load 0 rồi đối chiếu multihop. Đừng kết luận lỗi nhận dạng chỉ từ mất gói mạng.

Không nạp đồng thời cấu hình cũ và mới trong cùng simulation. Các file trong `results/integrated_contiki3/` là bằng chứng chạy kèm cấu hình môi trường lúc đo; để chạy trên máy khác, sinh lại bằng `run_smoke.sh`. Các cấu hình demo ở thư mục gốc được chuẩn bị với đường dẫn tương đối.
