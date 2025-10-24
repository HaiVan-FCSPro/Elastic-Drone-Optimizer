# Dự án "Thợ săn Năng lượng": Tối ưu hóa Lộ trình bay & Tích hợp Dữ liệu Cloud

Đây là hồ sơ dự thi cho **AI Accelerate: Elastic Challenge**. Dự án trình bày một giải pháp AI toàn diện để tự động hóa và tối ưu hóa quy trình khảo sát bằng drone, đồng thời chứng minh khả năng tích hợp liền mạch với nền tảng điện toán đám mây của **Elastic** và **Google Cloud**.

Giải pháp của chúng tôi "tái định nghĩa quy trình kinh doanh" (reimagine business processes) trong lĩnh vực khảo sát công nghiệp, giúp tiết kiệm đáng kể thời gian và năng lượng.



---
## ✨ Các Tính năng Nổi bật

* **Tối ưu hóa Lộ trình Thông minh:** Thuật toán "Thợ săn Năng lượng" tự động tính toán đường bay zig-zag bám sát hình dạng khu vực, đã được chứng minh **tiết kiệm 18.09%** quãng đường bay so với phương pháp thông thường.
* **Tích hợp Dữ liệu Thời gian thực:** Hệ thống tự động lấy dữ liệu gió tại khu vực bay và tích hợp vào môi trường mô phỏng, tăng tính thực tế cho nhiệm vụ.
* **Bộ não AI đã được Xác thực:** Logic điều khiển bay PID được hiệu chỉnh trong Simulink, chuyển thể thành mã Python (`autopilot.py`) và được xác thực trong một môi trường mô phỏng (`mission_executor.py`).
* **Tích hợp Elastic Cloud:** Mọi kết quả nhiệm vụ được tự động ghi lại (log) vào **Elasticsearch** trên Google Cloud, chứng minh một giải pháp hoàn chỉnh, có khả năng phân tích và mở rộng.

---
## ⚙️ Kiến trúc & Quy trình Hoạt động

Hệ thống được thiết kế theo một quy trình tự động, kết hợp sức mạnh của Python và MATLAB, với điểm cuối là nền tảng Elastic Cloud.



1.  **Hoạch định Nhiệm vụ (Python):**
    * `route_optimizer_v2.py`: Tạo ra lộ trình bay tối ưu.
    * `compare_efficiency.py`: Chạy so sánh, tính toán "Con số Chiến thắng" (18.09%).

2.  **Mô phỏng & Xác thực (Python):**
    * `autopilot.py`: Chứa logic điều khiển bay PID đã được hiệu chỉnh.
    * `mission_executor.py`: Tạo một "thao trường ảo" để bay thử nghiệm lộ trình tối ưu với bộ não AI.

3.  **Ghi nhận & Phân tích (Elastic Cloud):**
    * `elastic_logger.py`: Module chịu trách nhiệm gửi kết quả cuối cùng của nhiệm vụ (quãng đường, % tiết kiệm...) lên một index trên Elastic Cloud.

---
## ☁️ Tích hợp Elastic Cloud

Chúng tôi sử dụng Elastic Cloud (triển khai trên Google Cloud) như một trung tâm lưu trữ và phân tích dữ liệu nhiệm vụ. Mỗi lần chạy kịch bản so sánh, một bản ghi (document) mới sẽ được gửi lên index `ai-accelerate-missions`.

Điều này không chỉ lưu trữ kết quả mà còn mở ra khả năng xây dựng các dashboard trực quan (Kibana) để theo dõi hiệu quả hoạt động của đội bay theo thời gian, đáp ứng hoàn hảo tiêu chí về một giải pháp "thông minh và có khả năng tương tác".

**Dưới đây là bằng chứng cho thấy dữ liệu của chúng ta đã được ghi nhận thành công:**

**>>> BẠN HÃY DÁN HÌNH ẢNH `image_54c1f2.png` VÀO ĐÂY <<<**

---
## 🚀 Thư viện Demo

* **So sánh Trực quan 3D:** Kết quả từ `visualize_comparison.py` cho thấy rõ sự lãng phí của lộ trình thông thường (màu đỏ) so với sự hiệu quả của "Thợ săn Năng lượng" (màu xanh).

    **>>> BẠN HÃY DÁN HÌNH ẢNH `IMG_2415.jpeg` VÀO ĐÂY <<<**

* **Mô phỏng Chuyến bay:** Video quay lại màn hình chạy `mission_executor.py` cho thấy bộ não `autopilot.py` điều khiển drone ảo bay qua từng điểm tham chiếu một cách mượt mà.

---
## Hướng dẫn Cài đặt & Sử dụng

### Yêu cầu
* Python (phiên bản 3.8 trở lên)
* Các thư viện Python: `numpy`, `shapely`, `requests`, `elasticsearch`

### Cài đặt
1.  **Tạo và kích hoạt môi trường ảo:**
    ```bash
    python3 -m venv fcs_pro_ai_env
    source fcs_pro_ai_env/bin/activate
    ```
2.  **Cài đặt các thư viện cần thiết:**
    ```bash
    pip install numpy shapely requests elasticsearch
    ```

### Thực thi
Để chạy toàn bộ quy trình và gửi kết quả lên Elastic Cloud, chỉ cần chạy lệnh:
```bash
python compare_efficiency.py
