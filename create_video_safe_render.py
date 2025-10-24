# filename: create_video_safe_render.py
# =========================================================================
# MŨI NHỌN #2 - KỊCH BẢN HOÀN CHỈNH (PHIÊN BẢN RENDER AN TOÀN)
# MỤC ĐÍCH: Tự động hóa toàn bộ quy trình từ dựng cảnh đến thiết lập
#            để render ra một chuỗi ảnh PNG, giảm thiểu rủi ro khi treo máy.
# =========================================================================
import bpy
import csv
import os

# --- CÁC THAM SỐ CÓ THỂ ĐIỀU CHỈNH ---
ANIMATION_TOTAL_FRAMES = 400  # Tổng số khung hình cho video
OUTPUT_FOLDER = "drone_frames" # Tên thư mục con để chứa các khung hình
OUTPUT_FILENAME_PREFIX = "frame_" # Tiền tố của file ảnh (sẽ thành frame_0001.png, ...)

# === BƯỚC 1 & 2: DỰNG CẢNH ===
print("--- Bắt đầu kịch bản HOÀN CHỈNH (Render an toàn) ---")
print("1/5: Dọn dẹp cảnh...")
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

print("2/5: Tạo các đối tượng cơ bản...")
bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, 0))
bpy.context.active_object.name = "Ground"
bpy.ops.mesh.primitive_cone_add(radius1=1, depth=2, location=(0, 0, 0)) # Bắt đầu từ gốc
drone_obj = bpy.context.active_object
drone_obj.name = "Drone"
drone_obj.rotation_euler[0] = 3.14159

# === BƯỚC 3: ĐỌC VÀ VẼ QUỸ ĐẠO ===
print("3/5: Đọc file CSV và vẽ quỹ đạo...")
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
        print(f"   -> Đã vẽ quỹ đạo với {len(waypoints)} điểm.")

except Exception as e:
    print(f"!!! LỖI ở Bước 3: {e}")

# === BƯỚC 4: TẠO CHUYỂN ĐỘNG CHO DRONE ===
if drone_obj and curve_obj:
    print("4/5: Gán chuyển động cho drone...")
    constraint = drone_obj.constraints.new(type='FOLLOW_PATH')
    constraint.target = curve_obj
    constraint.use_fixed_location = True
    
    # Kích hoạt animation cho đường path
    bpy.context.view_layer.update()
    curve_obj.select_set(True)
    bpy.context.view_layer.objects.active = curve_obj
    
    # Thiết lập thời gian bay cho đường cong
    curve_obj.data.path_duration = ANIMATION_TOTAL_FRAMES
    
    # Cập nhật tổng số frame của cảnh
    bpy.context.scene.frame_end = ANIMATION_TOTAL_FRAMES
    print(f"   -> Drone sẽ bay trong {ANIMATION_TOTAL_FRAMES} frames.")

# === BƯỚC 5: THIẾT LẬP CAMERA & KẾT XUẤT RA CHUỖI ẢNH ===
print("5/5: Thiết lập camera và đầu ra chuỗi ảnh...")
# Tạo camera
bpy.ops.object.camera_add(location=(100, -100, 120))
camera_obj = bpy.context.active_object
camera_obj.name = "TrackingCamera"

# Thêm constraint "Track To" để camera luôn nhìn vào drone
track_constraint = camera_obj.constraints.new(type='TRACK_TO')
track_constraint.target = drone_obj
track_constraint.track_axis = 'TRACK_NEGATIVE_Z'
track_constraint.up_axis = 'UP_Y'

# Cấu hình các thông số đầu ra cho chuỗi ảnh
render = bpy.context.scene.render
# *** THAY ĐỔI QUAN TRỌNG ***
render.image_settings.file_format = 'PNG' # Đổi sang định dạng ảnh PNG

# Thiết lập đường dẫn file ảnh xuất ra, nằm trong một thư mục con
if bpy.data.filepath:
    blend_file_dir = os.path.dirname(bpy.data.filepath)
    output_dir = os.path.join(blend_file_dir, OUTPUT_FOLDER)
    # Tạo thư mục nếu nó chưa tồn tại
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    render.filepath = os.path.join(output_dir, OUTPUT_FILENAME_PREFIX)
    print(f"   -> Các khung hình sẽ được lưu tại thư mục: {output_dir}")

# Đặt camera vừa tạo làm camera chính
bpy.context.scene.camera = camera_obj

print("--- Kịch bản hoàn tất! Mọi thứ đã sẵn sàng để render ra chuỗi ảnh. ---")
