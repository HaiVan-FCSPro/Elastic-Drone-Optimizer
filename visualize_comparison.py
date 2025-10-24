# filename: visualize_comparison.py
# =========================================================================
# KỊCH BẢN TRỰC QUAN HÓA SO SÁNH LỘ TRÌNH
# MỤC ĐÍCH: Vẽ cả hai lộ trình "Tối ưu" và "Ngây thơ" trên cùng
#            một biểu đồ 3D tương tác để so sánh trực quan.
# =========================================================================
import pandas as pd
import plotly.graph_objects as go
import os

# --- BƯỚC 1: ĐỊNH NGHĨA CÁC FILE ĐẦU VÀO VÀ ĐẦU RA ---
OPTIMIZED_CSV = 'optimized_waypoints.csv'
NAIVE_CSV = 'naive_waypoints.csv'
OUTPUT_HTML = 'comparison_visualization.html'

# Nhập ranh giới khu vực từ thuật toán để vẽ cho có bối cảnh
# (Trong thực tế, bạn có thể tách config ra một file riêng)
from route_optimizer_v2 import MissionConfig
farm_boundary = MissionConfig.FARM_BOUNDARY


# --- BƯỚC 2: HÀM ĐỂ ĐỌC DỮ LIỆU ---
def load_waypoints(filename: str):
    """Hàm phụ trợ để đọc file CSV và kiểm tra lỗi."""
    if not os.path.exists(filename):
        print(f"Lỗi: Không tìm thấy file '{filename}'. Vui lòng chạy 'compare_efficiency.py' trước.")
        return None
    # Giả định file không có header, các cột lần lượt là x, y, z
    df = pd.read_csv(filename, header=None, names=['x', 'y', 'z'])
    print(f"-> Đã đọc thành công {len(df)} điểm từ '{filename}'.")
    return df

# --- BƯỚC 3: TẢI DỮ LIỆU CỦA CẢ HAI LỘ TRÌNH ---
print("Đang tải dữ liệu của các lộ trình...")
df_optimized = load_waypoints(OPTIMIZED_CSV)
df_naive = load_waypoints(NAIVE_CSV)

if df_optimized is None or df_naive is None:
    exit() # Kết thúc nếu không đọc được file

# --- BƯỚC 4: KHỞI TẠO BIỂU ĐỒ VÀ VẼ CÁC LỘ TRÌNH ---
print("Đang tạo biểu đồ so sánh 3D...")
fig = go.Figure()

# 4.1. Vẽ lộ trình TỐI ƯU (màu xanh dương, biểu tượng của hiệu quả)
fig.add_trace(go.Scatter3d(
    x=df_optimized['x'], y=df_optimized['y'], z=df_optimized['z'],
    mode='lines+markers',
    name='Tối ưu ("Thợ săn Năng lượng")',
    line=dict(color='blue', width=4),
    marker=dict(size=3)
))

# 4.2. Vẽ lộ trình NGÂY THƠ (màu đỏ, biểu tượng của sự lãng phí)
fig.add_trace(go.Scatter3d(
    x=df_naive['x'], y=df_naive['y'], z=df_naive['z'],
    mode='lines',
    name='Ngây thơ ("Hình chữ nhật bao phủ")',
    line=dict(color='red', width=2, dash='dash')
))

# 4.3. Vẽ ranh giới của khu vực khảo sát (màu xanh lá) để cung cấp bối cảnh
boundary_x = [p[0] for p in farm_boundary] + [farm_boundary[0][0]]
boundary_y = [p[1] for p in farm_boundary] + [farm_boundary[0][1]]
boundary_z = [df_optimized['z'].iloc[0]] * len(boundary_x) # Vẽ ở cùng độ cao bay
fig.add_trace(go.Scatter3d(
    x=boundary_x, y=boundary_y, z=boundary_z,
    mode='lines',
    name='Ranh giới Farm',
    line=dict(color='green', width=5)
))


# --- BƯỚC 5: TÙY CHỈNH GIAO DIỆN VÀ XUẤT FILE ---
fig.update_layout(
    title='So sánh Trực quan: Lộ trình Tối ưu vs. Ngây thơ',
    scene=dict(
        xaxis_title='Trục X (m)',
        yaxis_title='Trục Y (m)',
        zaxis_title='Độ cao Z (m)',
        aspectratio=dict(x=1, y=1, z=0.3) # Điều chỉnh tỷ lệ để dễ nhìn hơn
    ),
    legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
    margin=dict(l=0, r=0, b=0, t=40)
)

fig.write_html(OUTPUT_HTML)

print("-" * 50)
print("✨ Hoàn tất! ✨")
print(f"File trực quan hóa so sánh đã được lưu tại: {os.path.abspath(OUTPUT_HTML)}")
print("Mở file này trên trình duyệt để thấy sự khác biệt rõ rệt giữa hai lộ trình!")
