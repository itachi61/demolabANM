HƯỚNG DẪN SỬ DỤNG VÀ DEMO LAB: SSL STRIPPING & HSTS
I. Môi trường và Yêu cầu hệ thống
Máy chủ Nạn nhân (Victim Web Server): Chạy bằng Python (Flask), đóng vai trò là hệ thống Core-Banking giả lập.

Máy Tấn công (Attacker): Sử dụng Kali Linux với các công cụ như bettercap hoặc sslstrip (hoặc giả lập hạ cấp giao thức trực tiếp).

Công cụ phân tích: Wireshark (dùng để giám sát mạng và chứng minh dữ liệu bị lộ).

II. Khởi động Máy chủ Victim
Bước 1: Mở Terminal (hoặc Command Prompt) tại thư mục chứa mã nguồn (app.py).
Bước 2: Đảm bảo biến ENABLE_HSTS = False trong file app.py để mô phỏng hệ thống chưa được bảo vệ toàn diện.
Bước 3: Chạy lệnh khởi động web server:

Bash
python app.py
Bước 4: Giao diện Terminal sẽ hiển thị thông báo Server đã khởi chạy ở cổng 4433 (chế độ HTTPS).

III. Các Kịch Bản Thực Nghiệm (Demo)
Kịch bản 1: Truy cập an toàn (HTTPS mặc định)
Mục đích: Chứng minh HTTPS mã hóa dữ liệu thành công.

Khởi động Wireshark: Chọn card mạng tương ứng (Loopback nếu chạy trên máy tính nội bộ, hoặc card Wi-Fi/LAN). Thiết lập bộ lọc (Filter): tcp.port == 4433 (hoặc tls).

Đăng nhập: Mở trình duyệt, truy cập https://<IP_Server>:4433. Nhập thông tin đăng nhập (VD: admin / 123456).

Phân tích gói tin: * Trên Wireshark, tìm gói tin có giao thức TLSv1.2 hoặc TLSv1.3.

Dữ liệu bắt được chỉ hiển thị dưới dạng Application Data (Bản mã - Ciphertext).

Kết luận: Kẻ tấn công đứng giữa không thể đọc được mật khẩu.

Kịch bản 2: Tấn công SSL Stripping (Hạ cấp HTTPS xuống HTTP)
Mục đích: Chứng minh hậu quả khi kết nối bị hạ cấp.

Thực hiện tấn công: Kẻ tấn công sử dụng công cụ (như bettercap) trên Kali Linux để thực hiện Man-in-the-Middle (MITM) và bóc tách SSL. Kẻ tấn công ép trình duyệt của nạn nhân giao tiếp bằng giao thức HTTP (http://<IP_Server>) thay vì HTTPS.

Đăng nhập: Nạn nhân thấy giao diện web bình thường, không cảnh giác và tiếp tục nhập tài khoản admin / 123456.

Phân tích gói tin:

Trên Wireshark, đổi bộ lọc thành: http.request.method == "POST".

Bắt được gói tin POST /login HTTP/1.1.

Kiểm tra phần chi tiết HTML Form URL Encoded, dữ liệu hiển thị rõ mồn một dưới dạng bản rõ (Plaintext): username=admin và password=123456.

Kết luận: Cơ chế mã hóa bị phá vỡ hoàn toàn, kẻ tấn công chiếm đoạt thành công thông tin nhạy cảm.

Kịch bản 3: Phòng thủ với HSTS (HTTP Strict Transport Security)
Mục đích: Chứng minh hiệu quả của HSTS trong việc chặn đứng SSL Stripping.

Kích hoạt HSTS: Tắt server hiện tại. Mở file app.py, tìm và sửa biến cấu hình thành:

Python
ENABLE_HSTS = True
Lưu file và khởi động lại Server (python app.py).

Truy cập lần đầu: Nạn nhân truy cập vào hệ thống bằng HTTPS. Server sẽ gửi về trình duyệt một HTTP Header là Strict-Transport-Security. Trình duyệt lập tức ghi nhớ chỉ thị này.

Tấn công thất bại: Kẻ tấn công tiếp tục giăng bẫy MITM để ép nạn nhân dùng HTTP. Tuy nhiên, khi nạn nhân gõ http://<IP_Server>, trình duyệt sẽ tự động bẻ lái (Internal Redirect) sang https:// ngay bên trong máy tính nạn nhân trước khi gửi gói tin ra ngoài mạng.

Kết luận: Gói tin rời khỏi máy nạn nhân luôn luôn là HTTPS. Chiêu trò SSL Stripping của kẻ tấn công trở nên vô dụng. Hệ thống được bảo vệ an toàn.
