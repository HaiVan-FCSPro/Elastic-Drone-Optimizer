# filename: drone_model.py
# =========================================================================
# "CƠ THỂ" DRONE - MÔ HÌNH VẬT LÝ 6-DOF
# MỤC ĐÍCH: Tái tạo lại logic vật lý từ mô hình Simulink Drone_6DOF_Model
#            để sử dụng trong FC Simulator.
# =========================================================================
import numpy as np
import math

class Drone6DOFModel:
    def __init__(self, initial_position=None, initial_attitude=None):
        # --- 1. THAM SỐ VẬT LÝ (Tương đương biến 'params') ---
        self.mass = 1.5  # kg
        self.gravity = 9.81  # m/s^2
        # Mô-men quán tính [Ixx, Iyy, Izz]
        self.inertia = np.array([0.02, 0.02, 0.04])
        # Hằng số điều khiển mô-men xoắn (tạm thời)
        self.torque_gain = 10.0

        # --- 2. BIẾN TRẠNG THÁI (State Variables) ---
        # Các biến này sẽ được cập nhật liên tục sau mỗi bước mô phỏng
        
        # Trạng thái chuyển động thẳng (Translational)
        self.position = np.array(initial_position) if initial_position else np.array([0.0, 0.0, 0.0])  # [x, y, z] in meters
        self.velocity = np.array([0.0, 0.0, 0.0])  # [vx, vy, vz] in m/s
        self.acceleration = np.array([0.0, 0.0, 0.0]) # [ax, ay, az] in m/s^2

        # Trạng thái chuyển động quay (Rotational)
        self.attitude = np.array(initial_attitude) if initial_attitude else np.array([0.0, 0.0, 0.0])  # [phi, theta, psi] in radians
        self.angular_velocity = np.array([0.0, 0.0, 0.0])  # [p, q, r] in rad/s
        self.angular_acceleration = np.array([0.0, 0.0, 0.0]) # [p_dot, q_dot, r_dot] in rad/s^2
        
    def update(self, thrust_cmd: float, phi_cmd: float, theta_cmd: float, delta_time: float):
        """
        Cập nhật trạng thái của drone sau một khoảng thời gian delta_time.
        - thrust_cmd: Lệnh tổng lực đẩy (N).
        - phi_cmd: Lệnh góc nghiêng roll (rad).
        - theta_cmd: Lệnh góc nghiêng pitch (rad).
        - delta_time: Khoảng thời gian mô phỏng (s).
        """
        
        # --- 3. TÍNH TOÁN CÁC LỰC VÀ MÔ-MEN XOẮN ---
        
        # A. Phép biến đổi lực 3D (từ hệ tọa độ thân sang mặt đất)
        phi, theta, _ = self.attitude
        c_phi, s_phi = math.cos(phi), math.sin(phi)
        c_theta, s_theta = math.cos(theta), math.sin(theta)
        
        force_x = -thrust_cmd * s_theta
        force_y = thrust_cmd * s_phi * c_theta
        force_z = thrust_cmd * c_phi * c_theta
        
        # B. Tính toán mô-men xoắn (đã sửa lỗi vật lý)
        # Mô-men xoắn phải tỉ lệ với SAI SỐ góc, chứ không phải góc tuyệt đối.
        # Đồng thời thêm một chút "phanh" (damping) dựa trên vận tốc góc hiện tại.
        error_phi = phi_cmd - self.attitude[0]
        error_theta = theta_cmd - self.attitude[1]
        
        # P-D Controller cho thái độ (PD Attitude Controller)
        torque_x = (self.torque_gain * error_phi) - (1.5 * self.angular_velocity[0])
        torque_y = (self.torque_gain * error_theta) - (1.5 * self.angular_velocity[1])
        torque_z = 0.0 # Chưa có điều khiển Yaw
        
        torques = np.array([torque_x, torque_y, torque_z])

        # --- 4. MÔ PHỎNG ĐỘNG LỰC HỌC QUAY (ROTATIONAL DYNAMICS) ---
        # Gia tốc góc = Mô-men xoắn / Mô-men quán tính
        self.angular_acceleration = torques / self.inertia

        # Tích phân lần 1: Gia tốc góc -> Vận tốc góc
        self.angular_velocity += self.angular_acceleration * delta_time
        
        # Tích phân lần 2: Vận tốc góc -> Góc quay (Thái độ)
        self.attitude += self.angular_velocity * delta_time

        # --- 5. MÔ PHỎNG ĐỘNG LỰC HỌC TỊNH TIẾN (TRANSLATIONAL DYNAMICS) ---
        # Tổng hợp các lực tác động
        total_forces = np.array([force_x, force_y, force_z])
        # Thêm trọng lực
        total_forces[2] -= self.mass * self.gravity
        
        # Gia tốc = Lực / Khối lượng
        self.acceleration = total_forces / self.mass
        
        # Tích phân lần 1: Gia tốc -> Vận tốc
        self.velocity += self.acceleration * delta_time

        # Tích phân lần 2: Vận tốc -> Vị trí
        self.position += self.velocity * delta_time
        
    def get_state_6dof(self) -> tuple:
        """Trả về trạng thái 6-DOF hiện tại của drone."""
        return self.position, self.attitude

# =========================================================================
# --- VÍ DỤ SỬ DỤNG ---
# =========================================================================
if __name__ == '__main__':
    # Tạo một "cơ thể" drone mới
    drone_body = Drone6DOFModel()
    
    # Giả lập một lệnh điều khiển: bay lơ lửng và nghiêng về phía trước
    thrust_command = 1.5 * 9.81 # Lực đẩy bằng trọng lực
    phi_command = 0.0            # Không nghiêng ngang
    theta_command = 0.1          # Nghiêng về phía trước 0.1 rad (~5.7 độ)
    
    print("--- Bắt đầu mô phỏng 'Cơ thể' Drone ---")
    
    # Chạy mô phỏng trong 5 giây
    for i in range(50):
        # Cập nhật trạng thái drone sau mỗi 0.1 giây
        drone_body.update(thrust_command, phi_command, theta_command, 0.1)
        
        # Lấy và in ra trạng thái
        current_pos, current_att = drone_body.get_state_6dof()
        
        print(f"Time: {(i+1)*0.1:.1f}s | "
              f"Position: [X={current_pos[0]:.2f}, Y={current_pos[1]:.2f}, Z={current_pos[2]:.2f}] | "
              f"Attitude: [Phi={current_att[0]:.2f}, Theta={current_att[1]:.2f}]")
              
    print("--- Mô phỏng hoàn tất ---")
