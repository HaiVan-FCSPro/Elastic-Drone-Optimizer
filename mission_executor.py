# filename: mission_executor.py
# =========================================================================
# KỊCH BẢN ĐIỀU HÀNH VÀ MÔ PHỎNG NHIỆM VỤ (PHIÊN BẢN ĐÃ ĐỒNG BỘ HÓA & THÊM GIÓ)
# MỤC ĐÍCH: Kiểm tra bộ não Autopilot trong một môi trường Python thuần túy
#            trước khi triển khai lên phần cứng.
# =========================================================================
import numpy as np
import time
import math
# Nhập "bộ não" AI từ tệp autopilot.py
from autopilot import AutopilotController

class DroneSimulator:
    """
    Lớp giả lập một chiếc drone đơn giản.
    Nó mô phỏng lại các định luật vật lý cơ bản để kiểm tra bộ điều khiển.
    """
    def __init__(self, initial_position=[0, 0, 0]):
        # Trạng thái vật lý của drone
        self.position = np.array(initial_position, dtype=float)
        self.velocity = np.zeros(3)
        self.angles = np.zeros(3)  # [phi, theta, psi] - [roll, pitch, yaw]

        # Các hằng số vật lý
        self.mass = 1.5
        self.gravity = 9.81
        
        # <<< PHẦN THÊM MỚI CHO GIÓ 1/2: Hằng số cản gió >>>
        # Giá trị này càng lớn, gió càng ảnh hưởng mạnh
        self.wind_drag_coefficient = 0.1

    def update(self, total_thrust_cmd, phi_cmd, theta_cmd, delta_time):
        """
        Cập nhật trạng thái của drone dựa trên các lệnh điều khiển.
        Đây là một mô hình vật lý được đơn giản hóa.
        """
        # 1. Tính toán lực đẩy theo các trục
        force_x = total_thrust_cmd * math.sin(theta_cmd)
        force_y = -total_thrust_cmd * math.sin(phi_cmd) 
        force_z = total_thrust_cmd * math.cos(phi_cmd) * math.cos(theta_cmd) - self.mass * self.gravity

        # 2. Tính toán gia tốc (a = F/m)
        acceleration = np.array([force_x, force_y, force_z]) / self.mass
        
        # <<< PHẦN THÊM MỚI CHO GIÓ 2/2: Mô phỏng lực cản của gió >>>
        # Giả lập một vector gió không đổi (thổi theo hướng X dương và Y âm)
        wind_vector = np.array([7.0, -3.0, 0.0])
        # Lực cản gió tỉ lệ với vận tốc tương đối của drone so với gió
        relative_velocity = self.velocity - wind_vector
        wind_force = -self.wind_drag_coefficient * relative_velocity
        wind_acceleration = wind_force / self.mass
        
        # Cộng gia tốc do gió vào gia tốc tổng
        acceleration += wind_acceleration

        # 3. Cập nhật vận tốc và vị trí (động học cơ bản)
        self.velocity += acceleration * delta_time
        self.position += self.velocity * delta_time

        # Cập nhật góc (đơn giản hóa)
        self.angles[0] = phi_cmd
        self.angles[1] = theta_cmd

        # Giả lập drone không thể bay dưới mặt đất
        if self.position[2] < 0:
            self.position[2] = 0
            self.velocity[2] = 0

    def get_state(self):
        """Trả về vị trí hiện tại của drone."""
        return self.position

class MissionExecutor:
    """
    Lớp điều hành toàn bộ nhiệm vụ bay mô phỏng.
    """
    def __init__(self, mission_file):
        # 1. Tải kế hoạch bay
        self.waypoints = np.loadtxt(mission_file, delimiter=',')
        if self.waypoints.ndim == 1: # Xử lý trường hợp chỉ có 1 waypoint
            self.waypoints = np.array([self.waypoints])
        print(f"-> Đã tải thành công {len(self.waypoints)} điểm tham chiếu từ '{mission_file}'.")

        # 2. Khởi tạo "bộ não" và "cơ thể"
        self.autopilot = AutopilotController()
        # Đặt drone ở waypoint đầu tiên nhưng ở độ cao 0
        initial_pos = [self.waypoints[0, 0], self.waypoints[0, 1], 0]
        self.drone = DroneSimulator(initial_position=initial_pos)
        
        # Tham số nhiệm vụ
        self.current_waypoint_index = 0
        self.distance_threshold = 2.0  # Đến gần waypoint trong vòng 2 mét thì coi là đã tới
        self.simulation_step_time = 0.05 

    def run_mission(self):
        """Bắt đầu vòng lặp chính để thực thi nhiệm vụ."""
        print("\n--- BẮT ĐẦU NHIỆM VỤ MÔ PHỎNG ---")
        
        while self.current_waypoint_index < len(self.waypoints):
            # Lấy vị trí hiện tại và mục tiêu
            current_pos = self.drone.get_state()
            target_pos = self.waypoints[self.current_waypoint_index]
            
            # <<< THÊM MÔ PHỎNG NHIỄU EMI >>>
            # Tạo nhiễu ngẫu nhiên theo phân phối chuẩn (Gaussian noise)
            # Anh có thể thay đổi giá trị này để xem nhiễu mạnh/yếu ảnh hưởng thế nào
            emi_strength = 0.5 # Độ mạnh của nhiễu, đơn vị mét
            noisy_pos = current_pos + np.random.normal(0, emi_strength, 3)
            # <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<

            # 1. "Bộ não" tính toán lệnh điều khiển
            thrust, phi, theta = self.autopilot.update(current_pos, target_pos, self.simulation_step_time)

            # 2. "Cơ thể" drone thực thi lệnh và cập nhật trạng thái
            self.drone.update(thrust, phi, theta, self.simulation_step_time)

            # 3. In trạng thái ra màn hình
            print(f"\rĐang đến Waypoint: {self.current_waypoint_index + 1}/{len(self.waypoints)} | "
                  f"Vị trí hiện tại: (X:{current_pos[0]:.1f}, Y:{current_pos[1]:.1f}, Z:{current_pos[2]:.1f}) | "
                  f"Mục tiêu: (X:{target_pos[0]:.1f}, Y:{target_pos[1]:.1f}, Z:{target_pos[2]:.1f})      ", end="")

            # 4. Kiểm tra xem đã đến waypoint chưa
            distance_to_target = np.linalg.norm(current_pos - target_pos)
            if distance_to_target < self.distance_threshold:
                print(f"\n-> Đã đến Waypoint {self.current_waypoint_index + 1}!")
                self.current_waypoint_index += 1

            time.sleep(self.simulation_step_time)

        print("\n\n--- NHIỆM VỤ MÔ PHỎNG HOÀN TẤT ---")

# --- PHẦN THỰC THI CHÍNH ---
if __name__ == '__main__':
    WAYPOINT_FILE = 'optimized_waypoints.csv' 
    
    try:
        executor = MissionExecutor(WAYPOINT_FILE)
        executor.run_mission()
    except FileNotFoundError:
        print(f"[LỖI] Không tìm thấy tệp '{WAYPOINT_FILE}'.")
        print("Vui lòng chạy kịch bản khác để tạo tệp lộ trình.")
    except Exception as e:
        print(f"\nĐã xảy ra lỗi: {e}")
