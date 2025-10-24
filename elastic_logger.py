# filename: elastic_logger.py
# =========================================================================
# MODULE GHI LOG NHIỆM VỤ LÊN ELASTIC CLOUD (V-FINAL)
# =========================================================================
from elasticsearch import Elasticsearch
import datetime

def get_elastic_client(endpoint_url: str, api_key: tuple):
    """
    Khởi tạo và trả về một đối tượng client của Elasticsearch.
    Hàm này sẽ không kiểm tra kết nối, việc đó sẽ được thực hiện khi gửi dữ liệu.
    """
    try:
        client = Elasticsearch(
            hosts=[endpoint_url],
            api_key=api_key,
            request_timeout=15
        )
        return client
    except Exception as e:
        print(f"[LỖI] Lỗi khi khởi tạo Elastic client: {e}")
        return None


def log_mission_result(client: Elasticsearch, mission_data: dict):
    """Gửi dữ liệu của một nhiệm vụ bay lên Elasticsearch."""
    if not client:
        print("[LỖI] Elastic client không hợp lệ. Bỏ qua việc ghi log.")
        return False
        
    index_name = "ai-accelerate-missions"
    try:
        # Thêm timestamp vào dữ liệu
        mission_data["timestamp"] = datetime.datetime.utcnow().isoformat() + "Z"
        
        response = client.index(index=index_name, document=mission_data)
        # Chỉ cần lệnh trên không báo lỗi là đã thành công
        print(f"-> Đã ghi log nhiệm vụ thành công. Document ID: {response['_id']}")
        return True
    except Exception as e:
        print(f"[LỖI] Lỗi khi ghi log lên Elastic: {e}")
        import traceback
        traceback.print_exc() # In ra lỗi chi tiết để chẩn đoán
        return False
