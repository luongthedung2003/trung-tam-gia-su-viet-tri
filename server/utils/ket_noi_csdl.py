# =============================================================================
# KẾT NỐI CƠ SỞ DỮ LIỆU - SERVER/UTILS/KET_NOI_CSDL.PY
# Mô tả: Quản lý kết nối MySQL dùng Connection Pool.
#        Chỉ Server mới được import module này - Client KHÔNG được nối trực tiếp DB.
# =============================================================================

import mysql.connector
from mysql.connector import pooling
import sys
import os

# Thêm đường dẫn gốc để import common
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common.cau_hinh import (
    MYSQL_HOST, MYSQL_PORT, MYSQL_DATABASE,
    MYSQL_USER, MYSQL_PASSWORD, SO_KET_NOI_POOL
)

# ─────────────────────────────────────────────────────
# BIẾN TOÀN CỤC: CONNECTION POOL
# ─────────────────────────────────────────────────────
_pool_ket_noi = None


def khoi_tao_pool():
    """
    Khởi tạo Connection Pool MySQL khi Server bật lên.
    Gọi 1 lần duy nhất trong main_server.py.
    """
    global _pool_ket_noi
    try:
        _pool_ket_noi = pooling.MySQLConnectionPool(
            pool_name="gsvt_pool",
            pool_size=SO_KET_NOI_POOL,
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            database=MYSQL_DATABASE,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            charset="utf8mb4",
            autocommit=False,
            connection_timeout=10
        )
        print(f"[CSDL] ✓ Kết nối pool MySQL thành công: {MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}")
        return True
    except mysql.connector.Error as loi:
        print(f"[CSDL] ✗ Lỗi kết nối MySQL: {loi}")
        return False


def lay_ket_noi():
    """
    Lấy 1 kết nối từ Pool để DAO sử dụng.
    
    Trả về:
        mysql.connector.connection: Đối tượng kết nối, hoặc None nếu lỗi.
    """
    global _pool_ket_noi
    if _pool_ket_noi is None:
        print("[CSDL] ✗ Pool chưa được khởi tạo! Gọi khoi_tao_pool() trước.")
        return None
    try:
        return _pool_ket_noi.get_connection()
    except mysql.connector.Error as loi:
        print(f"[CSDL] ✗ Không lấy được kết nối từ pool: {loi}")
        return None


def ket_noi_truc_tiep():
    """
    Tạo kết nối MySQL trực tiếp (không dùng pool).
    Dùng cho các tác vụ đặc biệt hoặc test.
    """
    try:
        return mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            database=MYSQL_DATABASE,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            charset="utf8mb4",
            autocommit=False
        )
    except mysql.connector.Error as loi:
        print(f"[CSDL] ✗ Lỗi kết nối trực tiếp: {loi}")
        return None

