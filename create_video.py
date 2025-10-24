# filename: create_video.py
# =========================================================================
# MŨI NHỌN #2 - KỊCH BẢN HOÀN CHỈNH
# MỤC ĐÍCH: Tự động hóa toàn bộ quy trình: Dựng cảnh -> Đọc dữ liệu
#            -> Vẽ quỹ đạo -> Tạo chuyển động -> Thiết lập camera.
# =========================================================================
import bpy
import csv
import os

# --- CÁC THAM SỐ CÓ THỂ ĐIỀU CHỈNH ---
ANIMATION_TOTAL_FRAMES = 400  # Tổng số khung hình cho video (tăng để drone bay chậm hơn)
OUTPUT_FILENAME = "drone_demo_video.mp4" # Tên file video sẽ xuất ra

# === BƯỚC 1 & 2: DỰNG CẢNH ===
print("--- Bắt đầu kịch bản HOÀN CHỈNH ---")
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
    # Thêm một constraint "Follow Path" cho drone
    constraint = drone_obj.constraints.new(type='FOLLOW_PATH')
    constraint.target = curve_obj
    constraint.use_fixed_location = True # Cho phép drone bay theo đúng tọa độ của đường path
    
    # Kích hoạt animation cho đường path
    bpy.context.view_layer.update()
    curve_obj.select_set(True)
    bpy.context.view_layer.objects.active = curve_obj
    bpy.ops.object.constraint_add(type='FOLLOW_PATH')
    bpy.ops.constraint.followpath_path_animate(constraint='Follow Path', owner='OBJECT')
    
    # Thiết lập thời gian bay
    # Sửa đổi f-curve để animation kéo dài đúng số frame mong muốn
    for fcurve in curve_obj.animation_data.action.fcurves:
        if fcurve.data_path == 'eval_time':
            # Điểm cuối của animation
            last_keyframe = fcurve.keyframe_points[-1]
            last_keyframe.co = (ANIMATION_TOTAL_FRAMES, 100) # (frame, value)
            last_keyframe.interpolation = 'LINEAR'
    
    # Cập nhật tổng số frame của cảnh
    bpy.context.scene.frame_end = ANIMATION_TOTAL_FRAMES
    print(f"   -> Drone sẽ bay trong {ANIMATION_TOTAL_FRAMES} frames.")

# === BƯỚC 5: THIẾT LẬP CAMERA & KẾT XUẤT ===
print("5/5: Thiết lập camera và đầu ra video...")
# Tạo camera
bpy.ops.object.camera_add(location=(100, -100, 120)) # Vị trí ban đầu của camera
camera_obj = bpy.context.active_object
camera_obj.name = "TrackingCamera"

# Thêm constraint "Track To" để camera luôn nhìn vào drone
track_constraint = camera_obj.constraints.new(type='TRACK_TO')
track_constraint.target = drone_obj
track_constraint.track_axis = 'TRACK_NEGATIVE_Z'
track_constraint.up_axis = 'UP_Y'

# Cấu hình các thông số đầu ra cho video
render = bpy.context.scene.render
render.image_settings.file_format = 'FFMPEG'
render.ffmpeg.format = 'MPEG4'
render.ffmpeg.constant_rate_factor = 'MEDIUM'
# Thiết lập đường dẫn file video xuất ra nằm cùng thư mục với file .blend
if bpy.data.filepath:
    output_path = os.path.join(os.path.dirname(bpy.data.filepath), OUTPUT_FILENAME)
    render.filepath = output_path
    print(f"   -> Video sẽ được lưu tại: {output_path}")

# Đặt camera vừa tạo làm camera chính
bpy.context.scene.camera = camera_obj

print("--- Kịch bản hoàn tất! Mọi thứ đã sẵn sàng để tạo video. ---")
