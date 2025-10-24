# filename: route_optimizer_v2.py
# =========================================================================
# THUẬT TOÁN TỐI ƯU HÓA LỘ TRÌNH BAY "THỢ SĂN NĂNG LƯỢNG" (v2)
# MỤC ĐÍCH: Tự động tạo ra một lộ trình bay zig-zag hiệu quả để
#            bao phủ một khu vực đa giác cho trước.
# CẢI TIẾN: Bổ sung Docstrings, Type Hinting, và tách biệt cấu hình.
# =========================================================================
import numpy as np
from shapely.geometry import Polygon, LineString, MultiLineString
from typing import List, Tuple

def calculate_swath_width(
    sensor_width_mm: float, 
    focal_length_mm: float, 
    flight_altitude_m: float, 
    image_width_px: int, 
    side_overlap_percent: float
) -> float:
    """
    Tính khoảng cách giữa hai đường bay song song (swath width).

    Args:
        sensor_width_mm (float): Chiều rộng cảm biến camera (mm).
        focal_length_mm (float): Tiêu cự ống kính (mm).
        flight_altitude_m (float): Độ cao bay so với mặt đất (m).
        image_width_px (int): Chiều rộng của ảnh (pixels).
        side_overlap_percent (float): Tỷ lệ chồng lấn ngang mong muốn (%).

    Returns:
        float: Khoảng cách swath width tính bằng mét.
    """
    gsd_m_per_px = (sensor_width_mm / 1000) * flight_altitude_m / (focal_length_mm / 1000) / image_width_px
    swath_width_m = image_width_px * gsd_m_per_px * (1 - side_overlap_percent / 100.0)
    return swath_width_m

def generate_coverage_path(
    polygon_coords: List[Tuple[float, float]], 
    swath_width_m: float, 
    flight_altitude_m: float
) -> np.ndarray:
    """
    Tạo ra danh sách các điểm tham chiếu (waypoints) cho lộ trình bay zig-zag.

    Args:
        polygon_coords (List[Tuple[float, float]]): Danh sách các tọa độ (x, y) của các đỉnh đa giác.
        swath_width_m (float): Khoảng cách giữa các đường bay.
        flight_altitude_m (float): Độ cao bay mong muốn.

    Returns:
        np.ndarray: Một mảng NumPy có kích thước (N, 3) chứa các waypoints [x, y, z].
    """
    farm_polygon = Polygon(polygon_coords)
    min_x, min_y, max_x, max_y = farm_polygon.bounds
    
    waypoints = []
    direction = 1
    current_x = min_x
    while current_x <= max_x:
        scan_line = LineString([(current_x, min_y - 10), (current_x, max_y + 10)])
        intersection = farm_polygon.intersection(scan_line)
        
        if not intersection.is_empty:
            if isinstance(intersection, MultiLineString):
                boundary_points = []
                for line in intersection.geoms:
                    boundary_points.extend(list(line.coords))
            else:
                boundary_points = list(intersection.coords)

            boundary_points.sort(key=lambda p: p[1])
            
            if direction == 1:
                waypoints.append(boundary_points[0])
                waypoints.append(boundary_points[-1])
            else:
                waypoints.append(boundary_points[-1])
                waypoints.append(boundary_points[0])
        
        current_x += swath_width_m
        direction *= -1

    if not waypoints:
        return np.array([])
        
    waypoints_2d = np.array(waypoints)
    altitude_column = np.full((waypoints_2d.shape[0], 1), flight_altitude_m)
    waypoints_3d = np.hstack((waypoints_2d, altitude_column))
    
    return waypoints_3d

# --- LỚP CẤU HÌNH TRUNG TÂM ---
class MissionConfig:
    """Lưu trữ tất cả các tham số đầu vào cho bài toán."""
    FARM_BOUNDARY = [
        (0, 0), 
        (200, 10), 
        (210, 150), 
        (50, 140)
    ] 

    CAMERA_SENSOR_WIDTH_MM = 23.5
    FOCAL_LENGTH_MM = 35
    FLIGHT_ALTITUDE_M = 50
    IMAGE_WIDTH_PX = 6000
    SIDE_OVERLAP_PERCENT = 70

if __name__ == '__main__':
    config = MissionConfig()
    
    print("--- Chạy thử Thuật toán 'Thợ săn Năng lượng' v2 ---")

    swath = calculate_swath_width(
        config.CAMERA_SENSOR_WIDTH_MM, 
        config.FOCAL_LENGTH_MM, 
        config.FLIGHT_ALTITUDE_M, 
        config.IMAGE_WIDTH_PX, 
        config.SIDE_OVERLAP_PERCENT
    )
    print(f"-> Khoảng cách giữa các đường bay (Swath Width): {swath:.2f} mét")

    optimized_waypoints = generate_coverage_path(
        config.FARM_BOUNDARY, 
        swath, 
        config.FLIGHT_ALTITUDE_M
    )
    print(f"-> Đã tạo thành công {len(optimized_waypoints)} điểm tham chiếu.")
    
    output_filename = 'optimized_waypoints.csv'
    np.savetxt(output_filename, optimized_waypoints, delimiter=",", fmt='%.6f')
    print(f"-> Đã lưu thành công lộ trình vào tệp: {output_filename}")
