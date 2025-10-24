# filename: fc_simulator.py
# =========================================================================
# BỘ MÔ PHỎNG BỘ ĐIỀU KHIỂN BAY (FLIGHT CONTROLLER SIMULATOR)
# MỤC ĐÍCH: Thực hiện một chuyến bay mô phỏng hoàn chỉnh bằng Python,
#            kết hợp "bộ não" (Autopilot) và "cơ thể" (Drone Model).
# =========================================================================

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# Nhập các lớp (class) từ hai tệp "tài sản" của chúng ta
from autopilot import AutopilotController
from drone_model import Drone6DOFModel

# --- PHẦN THỰC THI CHÍNH ---
if __name__ == '__main__':
    
    # --- 1. CHUẨN BỊ CHO CHUYẾN BAY ---
    print("--- Khởi tạo FC Simulator ---")
    
    # Nạp lộ trình bay đã được tối ưu hóa
    try:
        waypoints = np.loadtxt('optimized_waypoints.csv', delimiter=',')
        print(f"-> Đã nạp thành công {len(waypoints)} điểm tham chiếu.")
    except IOError:
        print("Lỗi: Không tìm thấy tệp 'optimized_waypoints.csv'.")
        exit()

    # Tạo ra "bộ não" và "cơ thể" cho drone
    autopilot = AutopilotController()
    drone_body = Drone6DOFModel(initial_position=[0.0, 0.0, 0.0])
    
    # Thiết lập các tham số mô phỏng
    SIMULATION_TIME_STEP = 0.01  # Thời gian mỗi bước mô phỏng (s)
    WAYPOINT_ARRIVAL_RADIUS = 2.0 # Bán kính "đến nơi" (m)
    
    # Chuẩn bị để ghi lại dữ liệu chuyến bay
    log_time = []
    log_position = []
    log_attitude = []

    # --- 2. BẮT ĐẦU CHUYẾN BAY MÔ PHỎNG ---
    print("\n--- Bắt đầu Chuyến bay Mô phỏng ---")
    
    current_waypoint_index = 0
    simulation_time = 0.0
    
    # Vòng lặp mô phỏng chính
    while current_waypoint_index < len(waypoints):
        
        # Lấy tọa độ mục tiêu hiện tại
        target_position = waypoints[current_waypoint_index]
        
        # "Bộ não" ra quyết định: tính toán các lệnh điều khiển
        thrust, phi, theta = autopilot.update(drone_body.position, target_position, SIMULATION_TIME_STEP)
        
        # "Cơ thể" thực thi: cập nhật trạng thái vật lý
        drone_body.update(thrust, phi, theta, SIMULATION_TIME_STEP)
        
        # Ghi lại dữ liệu
        log_time.append(simulation_time)
        pos, att = drone_body.get_state_6dof()
        log_position.append(pos.copy())
        log_attitude.append(att.copy())
        
        # Cập nhật thời gian
        simulation_time += SIMULATION_TIME_STEP
        
        # Logic chuyển waypoint: Kiểm tra xem drone đã "đến nơi" chưa
        distance_to_target = np.linalg.norm(drone_body.position - target_position)
        if distance_to_target < WAYPOINT_ARRIVAL_RADIUS:
            print(f"-> Đã đến Waypoint {current_waypoint_index + 1} tại thời gian {simulation_time:.2f}s.")
            current_waypoint_index += 1
            
    print("\n--- Chuyến bay Mô phỏng Hoàn tất ---")

    # --- 3. PHÂN TÍCH VÀ VẼ ĐỒ THỊ KẾT QUẢ ---
    
    # Chuyển đổi danh sách log thành mảng NumPy để dễ xử lý
    log_position = np.array(log_position)
    x_pos = log_position[:, 0]
    y_pos = log_position[:, 1]
    z_pos = log_position[:, 2]

    # Vẽ đồ thị 3D
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')
    ax.plot(x_pos, y_pos, z_pos, label='Đường bay của Drone')
    ax.scatter(waypoints[:, 0], waypoints[:, 1], waypoints[:, 2], c='r', marker='o', s=50, label='Waypoints')
    ax.set_title('Mô phỏng Đường bay 3D (Python)')
    ax.set_xlabel('Vị trí X (m)')
    ax.set_ylabel('Vị trí Y (m)')
    ax.set_zlabel('Độ cao Z (m)')
    ax.legend()
    ax.axis('equal')
    plt.show()
