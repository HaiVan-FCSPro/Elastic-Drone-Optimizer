# filename: setup_scene.py
# =========================================================================
# MŨI NHỌN #2 - BƯỚC 2: DỰNG CẢNH TỰ ĐỘNG
# MỤC ĐÍCH: Tự động dọn dẹp và thiết lập các đối tượng cơ bản
#            cho cảnh quay demo: mặt đất và mô hình drone đơn giản.
# =========================================================================
import bpy

# --- 1. DỌN DẸP CẢNH MẶC ĐỊNH ---
# Blender thường bắt đầu với một khối lập phương, một camera, và một nguồn sáng.
# Chúng ta sẽ xóa tất cả để bắt đầu từ một không gian trống.
print("--- Bắt đầu dựng cảnh tự động ---")
print("1/3: Dọn dẹp các đối tượng mặc định...")

# Chọn tất cả các đối tượng trong cảnh
bpy.ops.object.select_all(action='SELECT')
# Xóa các đối tượng đã chọn
bpy.ops.object.delete(use_global=False)

print("   -> Đã dọn dẹp xong.")


# --- 2. TẠO MẶT ĐẤT (GROUND PLANE) ---
# Tạo một mặt phẳng lớn để làm mặt đất cho trang trại.
print("2/3: Tạo mặt đất...")
bpy.ops.mesh.primitive_plane_add(
    size=500,  # Kích thước mặt phẳng (500m x 500m)
    enter_editmode=False,
    align='WORLD',
    location=(0, 0, 0) # Vị trí tại gốc tọa độ
)
# Đặt tên cho đối tượng để dễ quản lý
ground_plane = bpy.context.active_object
ground_plane.name = "Ground"
print(f"   -> Đã tạo đối tượng '{ground_plane.name}'.")


# --- 3. TẠO MÔ HÌNH DRONE ĐƠN GIẢN ---
# Ở bước này, chúng ta dùng một hình nón (cone) đơn giản để đại diện
# cho drone. Sau này có thể thay thế bằng mô hình 3D chi tiết hơn.
print("3/3: Tạo drone placeholder...")
bpy.ops.mesh.primitive_cone_add(
    vertices=8,      # Số đỉnh của đáy (8 là đủ cho hình dáng cơ bản)
    radius1=1,       # Bán kính đáy
    radius2=0,       # Bán kính đỉnh (0 để tạo hình nón)
    depth=2,         # Chiều cao của nón
    location=(0, 0, 50) # Đặt drone ở độ cao ban đầu là 50m
)
drone_placeholder = bpy.context.active_object
drone_placeholder.name = "Drone"
# Xoay ngược nón để đỉnh chĩa xuống dưới, giống mũi drone
drone_placeholder.rotation_euler[0] = 3.14159 # Xoay 180 độ quanh trục X
print(f"   -> Đã tạo đối tượng '{drone_placeholder.name}'.")

print("--- Dựng cảnh hoàn tất! ---")
