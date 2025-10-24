# Import các thư viện cần thiết
import pandas as pd
import plotly.express as px
import os

# --- BƯỚC 1: ĐỊNH NGHĨA TÊN FILE ---
# Tên file dữ liệu đầu vào.
# Script sẽ tìm file này trong cùng thư mục.
input_csv_file = 'optimized_waypoints.csv'

# Tên file HTML sẽ được xuất ra.
output_html_file = '3d_trajectory_visualization.html'


# --- BƯỚC 2: KIỂM TRA VÀ ĐỌC DỮ LIỆU ---
# Kiểm tra xem file CSV có tồn tại không
if not os.path.exists(input_csv_file):
    print(f"Lỗi: Không tìm thấy file '{input_csv_file}'.")
    print("Đang tạo một file dữ liệu mẫu để bạn có thể chạy thử nghiệm...")
    # Tạo một DataFrame mẫu nếu file không tồn tại
    sample_data = {
        'x': [0, 1.2, 2.5, 3.8, 5.0, 6.2, 7.5, 8.8, 10.0],
        'y': [0, 0.5, 1.5, 2.8, 4.0, 5.2, 6.1, 7.4, 8.5],
        'z': [5, 5.1, 5.3, 5.5, 5.8, 6.0, 6.2, 6.3, 6.5]
    }
    df = pd.DataFrame(sample_data)
    df.to_csv(input_csv_file, index=False)
    print(f"Đã tạo file mẫu '{input_csv_file}'. Vui lòng chạy lại script.")
else:
    # Đọc dữ liệu từ file CSV vào một DataFrame của pandas
    df = pd.read_csv(input_csv_file)
    print(f"Đã đọc thành công file '{input_csv_file}'.")

# Giả định file CSV có các cột 'x', 'y', 'z' cho tọa độ
# Kiểm tra xem các cột cần thiết có tồn tại không
required_columns = ['x', 'y', 'z']
if not all(col in df.columns for col in required_columns):
    print(f"Lỗi: File CSV phải chứa các cột bắt buộc: {required_columns}")
    exit() # Thoát chương trình nếu thiếu cột


# --- BƯỚC 3: VẼ BIỂU ĐỒ 3D ---
# Sử dụng Plotly Express để vẽ một đường 3D từ các điểm dữ liệu
# - df: Dữ liệu để vẽ
# - x, y, z: Tên các cột tương ứng với các trục tọa độ
# - title: Tiêu đề của biểu đồ
# - markers=True: Hiển thị các điểm waypoint một cách rõ ràng trên quỹ đạo
print("Đang tạo biểu đồ 3D...")
fig = px.line_3d(df,
                 x='x',
                 y='y',
                 z='z',
                 title='Visual Hóa Quỹ Đạo Bay 3D Của Drone',
                 markers=True)

# Tùy chỉnh giao diện để biểu đồ trông chuyên nghiệp và dễ đọc hơn
fig.update_layout(
    scene=dict(
        xaxis_title='Trục X (mét)',
        yaxis_title='Trục Y (mét)',
        zaxis_title='Trục Z (độ cao, mét)'
    ),
    margin=dict(l=0, r=0, b=0, t=40) # Giảm lề để tối ưu không gian
)


# --- BƯỚC 4: XUẤT KẾT QUẢ ---
# Lưu biểu đồ thành một file HTML duy nhất.
# File này có thể được mở trên bất kỳ trình duyệt web nào và có tính tương tác cao.
fig.write_html(output_html_file)

print("-" * 50)
print("✨ Hoàn tất! ✨")
print(f"File trực quan hóa đã được lưu tại: {os.path.abspath(output_html_file)}")
print("Hãy mở file này bằng trình duyệt để xem, xoay, và phóng to/thu nhỏ quỹ đạo bay.")

# Tùy chọn: Tự động mở biểu đồ trên trình duyệt
# import webbrowser
# webbrowser.open(output_html_file)
