# filename: create_video_final.py
# =========================================================================
# MŨI NHỌN #2 - KỊCH BẢN HOÀN CHỈNH (PHIÊN BẢN CUỐI CÙNG)
# MỤC ĐÍCH: Tự động hóa toàn bộ quy trình, bao gồm cả việc thêm ánh sáng
#            để render ra chuỗi ảnh PNG hoàn chỉnh.
# =========================================================================
import bpy
import csv
import os

# --- CÁC THAM SỐ CÓ THỂ ĐIỀU CHỈNH ---
ANIMATION_TOTAL_FRAMES = 400
OUTPUT_FOLDER = "drone_frames"
OUTPUT_FILENAME_PREFIX = "frame_"

# === BƯỚC 1 & 2: DỰNG CẢNH ===
print("--- Bắt đầu kịch bản CUỐI CÙNG ---")
print("1/6: Dọn dẹp cảnh...")
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

print("2/6: Tạo các đối tượng cơ bản...")
bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, 0))
bpy.context.active_object.name = "Ground"
bpy.ops.mesh.primitive_cone_add(radius1=1, depth=2, location=(0, 0, 0))
drone_obj = bpy.context.active_object
drone_obj.name = "Drone"
drone_obj.rotation_euler[0] = 3.14159

# === BƯỚC 2.5: THÊM NGUỒN SÁNG (PHẦN MỚI) ===
print("3/6: Thêm ánh sáng Mặt trời...")
bpy.ops.object.light_add(
    type='SUN', 
    align='WORLD', 
    location=(0, 0, 100) # Vị trí của đèn
)
sun_light = bpy.context.active_object
# Hướng chiếu của mặt trời để tạo bóng đẹp
sun_light.rotation_euler = (0.785, 0.1, -0.785) # (45 độ, ~5 độ, -45 độ)
sun_light.data.energy = 5 # Cường độ ánh sáng

# === BƯỚC 3: ĐỌC VÀ VẼ QUỸ ĐẠO ===
print("4/6: Đọc file CSV và vẽ quỹ đạo...")
waypoints = []
csv_filename = 'optimized_waypoints.csv'
curve_obj = None
try:
    blend_file_dir = os.path.dirname(bpy.data.filepath)
    if not blend_file_dir:
        raise FileNotFoundError("Vui lòng LƯU file .blend trước khi chạy.")
    
    csv_filepath = os.path.join(blend_file_dir, csv_filename)
    with open(csv_filepath, 'r', newline='') as f:
        reader = csv.reader(f)
        waypoints = [[float(c) for c in row] for row in reader]
    
    if waypoints:
        curve_data = bpy.data.curves.new('FlightPathCurve', type='CURVE')
        curve_data.dimensions = '3D'
        spline = curve_data.splines.new(type='POLY')
        spline.points.add(len(waypoints) - 1)
        for i, coords in enumerate(waypoints):
            spline.points[i].co = (coords[0], coords[1], coords[2], 1)
            
        curve_obj = bpy.data.objects.new('FlightPathObject', curve_data)
        bpy.context.collection.objects.link(curve_obj)

except Exception as e:
    print(f"!!! LỖI ở Bước 3: {e}")

# === BƯỚC 4: TẠO CHUYỂN ĐỘNG CHO DRONE ===
if drone_obj and curve_obj:
    print("5/6: Gán chuyển động cho drone...")
    constraint = drone_obj.constraints.new(type='FOLLOW_PATH')
    constraint.target = curve_obj
    constraint.use_fixed_location = True
    curve_obj.data.path_duration = ANIMATION_TOTAL_FRAMES
    bpy.context.scene.frame_end = ANIMATION_TOTAL_FRAMES

# === BƯỚC 5: THIẾT LẬP CAMERA & KẾT XUẤT RA CHUỖI ẢNH ===
print("6/6: Thiết lập camera và đầu ra chuỗi ảnh...")
bpy.ops.object.camera_add(location=(100, -100, 120))
camera_obj = bpy.context.active_object
camera_obj.name = "TrackingCamera"
track_constraint = camera_obj.constraints.new(type='TRACK_TO')
track_constraint.target = drone_obj
track_constraint.track_axis = 'TRACK_NEGATIVE_Z'
track_constraint.up_axis = 'UP_Y'

render = bpy.context.scene.render
render.image_settings.file_format = 'PNG'
if bpy.data.filepath:
    blend_file_dir = os.path.dirname(bpy.data.filepath)
    output_dir = os.path.join(blend_file_dir, OUTPUT_FOLDER)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    render.filepath = os.path.join(output_dir, OUTPUT_FILENAME_PREFIX)
    print(f"   -> Các khung hình sẽ được lưu tại thư mục: {output_dir}")

bpy.context.scene.camera = camera_obj
print("--- Kịch bản hoàn tất! Mọi thứ đã sẵn sàng. ---")
