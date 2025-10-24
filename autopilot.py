# filename: autopilot.py
# =========================================================================
# BỘ NÃO AI AUTOPILOT - PHIÊN BẢN PYTHON
# MỤC ĐÍCH: Tái tạo lại logic điều khiển từ mô hình Simulink
#            để triển khai trên phần cứng (Raspberry Pi).
# =========================================================================
import time
import math

class AutopilotController:
    def __init__(self):
        # --- CÀI ĐẶT PID (PHIÊN BẢN HIỆU SUẤT V-FINAL) ---
        # Trục X (Pitch)
        self.kp_x, self.ki_x, self.kd_x = 1.2, 0.005, 0.7
        # Trục Y (Roll)
        self.kp_y, self.ki_y, self.kd_y = 1.2, 0.005, 0.7
        # Trục Z (Độ cao)
        self.kp_z, self.ki_z, self.kd_z = 2.8, 0.01, 1.5
        
        # --- KHỞI TẠO CÁC BIẾN "TRÍ NHỚ" CHO PID ---
        self.integral_error_z = 0.0
        self.previous_error_z = 0.0
        self.integral_error_x = 0.0
        self.previous_error_x = 0.0
        self.integral_error_y = 0.0
        self.previous_error_y = 0.0
        
        # --- HẰNG SỐ VẬT LÝ ---
        self.mass = 1.5
        self.gravity = 9.81
        
        # --- BIẾN TRẠNG THÁI ---
        self.last_time = time.time()

    def update(self, current_position, desired_position, delta_time: float):
        """
        Hàm này được gọi liên tục để tính toán các lệnh điều khiển mới.
        - current_position: Tọa độ [x, y, z] hiện tại của drone.
        - desired_position: Tọa độ [x, y, z] của điểm đến.
        """
        
        # --- 1. TÍNH TOÁN KHOẢNG THỜI GIAN (delta_time) ---
        # current_time = time.time()
        # delta_time = current_time - self.last_time
        # Van an toàn: Nếu delta_time quá nhỏ, hãy dùng một giá trị mặc định ổn định.
        # if delta_time < 0.001: # Đặt ngưỡng tối thiểu là 1 mili-giây
            # delta_time = 0.01 # Tránh chia cho 0 ở lần chạy đầu tiên
        # self.last_time = current_time

        # --- 2. ĐIỀU KHIỂN TRỤC Z (ĐỘ CAO) ---
        error_z = desired_position[2] - current_position[2]
        self.integral_error_z += error_z * delta_time
        derivative_error_z = (error_z - self.previous_error_z) / delta_time
        self.previous_error_z = error_z
        pid_output_z = (self.kp_z * error_z) + (self.ki_z * self.integral_error_z) + (self.kd_z * derivative_error_z)
        thrust_z_cmd = pid_output_z + (self.mass * self.gravity)

        # --- 3. ĐIỀU KHIỂN TRỤC X (PITCH) ---
        error_x = desired_position[0] - current_position[0]
        self.integral_error_x += error_x * delta_time
        derivative_error_x = (error_x - self.previous_error_x) / delta_time
        self.previous_error_x = error_x
        # Đầu ra là góc pitch mong muốn (theta)
        theta_cmd = (self.kp_x * error_x) + (self.ki_x * self.integral_error_x) + (self.kd_x * derivative_error_x)

        # --- 4. ĐIỀU KHIỂN TRỤC Y (ROLL) ---
        error_y = desired_position[1] - current_position[1]
        self.integral_error_y += error_y * delta_time
        derivative_error_y = (error_y - self.previous_error_y) / delta_time
        self.previous_error_y = error_y
        # Đầu ra là góc roll mong muốn (phi). Không còn Gain(-1)
        phi_cmd = (self.kp_y * error_y) + (self.ki_y * self.integral_error_y) + (self.kd_y * derivative_error_y)
        
        # --- 5. (NÂNG CAO) LOGIC BÙ LỰC ĐẨY ---
        # [PHÉP THỬ GỠ LỖI] Vô hiệu hóa logic bù lực đẩy để kiểm tra sự ổn định.
        total_thrust_cmd = thrust_z_cmd
        # --- 6. TRẢ VỀ CÁC LỆNH ĐIỀU KHIỂN CUỐI CÙNG ---
        return total_thrust_cmd, phi_cmd, theta_cmd
