# filename: debug_elastic_connection.py
# =========================================================================
# KỊCH BẢN CHẨN ĐOÁN KẾT NỐI ELASTIC
# MỤC ĐÍCH: Bật logging chi tiết để tìm ra lỗi kết nối gốc rễ.
# =========================================================================
from elasticsearch import Elasticsearch
import logging

# --- BẬT LOGGING CHI TIẾT ---
# Dòng này sẽ in ra mọi hoạt động của thư viện elasticsearch
logging.basicConfig(level=logging.DEBUG)

# --- THÔNG TIN XÁC THỰC CỦA BẠN ---
ENDPOINT = "https://my-elasticsearch-project-b3638e.es.asia-south1.gcp.elastic.cloud:443"
API_KEY = ("m1fpaZkAvw2rf0oAk5Ge", "FFLesHzCr6T1TOSqVOD0Bg")

print("--- Bắt đầu kiểm tra kết nối với logging chi tiết ---")
try:
    client = Elasticsearch(
        hosts=[ENDPOINT],
        api_key=API_KEY,
        # Thêm timeout để tránh chờ đợi lâu
        request_timeout=15 
    )

    # Chạy lại lệnh ping để tái tạo lỗi
    is_connected = client.ping()

    if is_connected:
        print("\n✅✅✅ KIỂM TRA THÀNH CÔNG! Kết nối hoạt động tốt.")
    else:
        print("\n❌❌❌ KIỂM TRA THẤT BẠI! Lệnh ping trả về False.")

except Exception as e:
    print("\n❌❌❌ ĐÃ XẢY RA LỖI NGOẠI LỆ KHI KHỞI TẠO CLIENT ---")
    import traceback
    traceback.print_exc()
