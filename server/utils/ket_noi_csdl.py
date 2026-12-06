# =============================================================================
# KẾT NỐI CƠ SỞ DỮ LIỆU - SERVER/UTILS/KET_NOI_CSDL.PY
# Mô tả: Quản lý kết nối MySQL dùng Connection Pool.
#        Chỉ Server mới được import module này - Client KHÔNG được nối trực tiếp DB.
# =============================================================================

import mysql.connector
from mysql.connector import pooling
import threading
import time
import textwrap
import re
import sys
import os

# Thêm đường dẫn gốc để import common
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common.cau_hinh import (
    MYSQL_HOST, MYSQL_PORT, MYSQL_DATABASE,
    MYSQL_USER, MYSQL_PASSWORD, SO_KET_NOI_POOL
)

# ─────────────────────────────────────────────────────
# BIẾN TOÀN CỤC: CONNECTION POOL & BỘ GHI SQL THEO LUỒNG
# ─────────────────────────────────────────────────────
_pool_ket_noi = None
_nhat_ky_sql = threading.local()
_RE_HEX_64 = re.compile(r"^[0-9a-fA-F]{64}$")
_TU_KHOA_NHAY_CAM = ("mat_khau", "password", "token", "base64", "minh_chung", "secret")


def bat_dau_ghi_sql():
    """Bắt đầu gom các câu lệnh SQL MySQL phát sinh trên thread hiện tại."""
    _nhat_ky_sql.ds = []


def lay_va_xoa_sql_da_ghi() -> list[dict]:
    """Lấy toàn bộ danh sách SQL đã chạy trên thread hiện tại và tắt phiên ghi."""
    ds = getattr(_nhat_ky_sql, "ds", None)
    _nhat_ky_sql.ds = None
    return list(ds) if ds else []


def _lay_bo_dem_sql():
    return getattr(_nhat_ky_sql, "ds", None)


def _la_nhay_cam(ten_goi_y: str, gia_tri) -> bool:
    ten_thap = (ten_goi_y or "").lower()
    if any(tk in ten_thap for tk in _TU_KHOA_NHAY_CAM):
        return True
    if isinstance(gia_tri, str):
        if gia_tri.startswith(("$2a$", "$2b$", "$2y$", "pbkdf2:", "scrypt:", "data:image")):
            return True
        if _RE_HEX_64.match(gia_tri):
            return True
    return False


def _dinh_dang_gia_tri_sql(gia_tri, ten_goi_y: str = "") -> str:
    """Chuyển tham số Python sang dạng dễ đọc cho log SQL và tự động che dữ liệu nhạy cảm."""
    if _la_nhay_cam(ten_goi_y, gia_tri):
        return "'***'"
    if gia_tri is None:
        return "NULL"
    if isinstance(gia_tri, bool):
        return "1" if gia_tri else "0"
    if isinstance(gia_tri, (int, float)):
        return str(gia_tri)
    if isinstance(gia_tri, (bytes, bytearray)):
        return f"<bytes:{len(gia_tri)}B>"
    chuoi = str(gia_tri)
    if len(chuoi) > 90:
        chuoi = chuoi[:60] + f"... (+{len(chuoi) - 60} ký tự)"
    chuoi = chuoi.replace("'", "''")
    return f"'{chuoi}'"


def _dinh_dang_sql(sql: str, params=None) -> str:
    """Làm sạch câu SQL và chèn tham số đã che dữ liệu nhạy cảm để hiển thị trên Dashboard."""
    sql_sach = textwrap.dedent(sql or "").strip()
    if not params:
        return sql_sach

    try:
        if isinstance(params, dict):
            def _thay_ten(m):
                ten = m.group(1)
                return _dinh_dang_gia_tri_sql(params.get(ten), ten) if ten in params else m.group(0)

            return re.sub(r"%\(([A-Za-z0-9_]+)\)s", _thay_ten, sql_sach)

        if isinstance(params, (list, tuple)):
            # Tìm danh sách tên cột trong INSERT INTO ... (c1, c2, ...) nếu có để nhận diện cột nhạy cảm
            cot_insert = []
            m_ins = re.search(r"INSERT\s+INTO\s+\S+\s*\(([^)]+)\)\s*VALUES", sql_sach, re.IGNORECASE | re.DOTALL)
            if m_ins:
                cot_insert = [c.strip().strip("`") for c in m_ins.group(1).split(",")]

            idx = 0

            def _thay_pos(m):
                nonlocal idx
                if idx >= len(params):
                    return m.group(0)
                val = params[idx]
                goi_y = ""
                if idx < len(cot_insert):
                    goi_y = cot_insert[idx]
                else:
                    # Lấy đoạn trước %s để dò tên cột như "WHERE mat_khau_hash = %s"
                    doan_truoc = sql_sach[max(0, m.start() - 40):m.start()]
                    goi_y = doan_truoc
                idx += 1
                return _dinh_dang_gia_tri_sql(val, goi_y)

            return re.sub(r"%s", _thay_pos, sql_sach)
    except Exception:
        pass
    return sql_sach


class _ConTroGhiLog:
    """Wrapper mỏng quanh MySQL Cursor để ghi lại thời gian, số dòng và câu SQL đã chạy."""

    def __init__(self, cursor_goc):
        self._cur = cursor_goc
        self._last_entry = None

    def _cap_nhat_rows(self):
        if self._last_entry is not None and self._last_entry.get("loai") == "SQL":
            try:
                self._last_entry["rows"] = self._cur.rowcount
            except Exception:
                pass

    def execute(self, operation, params=None, multi=False):
        bo_dem = _lay_bo_dem_sql()
        if bo_dem is None:
            if multi:
                return self._cur.execute(operation, params, multi=True)
            return self._cur.execute(operation) if params is None else self._cur.execute(operation, params)

        t0 = time.perf_counter()
        sql_hien = _dinh_dang_sql(operation, params)
        try:
            if multi:
                kq = self._cur.execute(operation, params, multi=True)
            elif params is None:
                kq = self._cur.execute(operation)
            else:
                kq = self._cur.execute(operation, params)
            ms = (time.perf_counter() - t0) * 1000
            entry = {
                "loai": "SQL",
                "sql": sql_hien,
                "ms": round(ms, 2),
                "rows": self._cur.rowcount,
            }
            self._last_entry = entry
            bo_dem.append(entry)
            return kq
        except Exception as loi:
            ms = (time.perf_counter() - t0) * 1000
            self._last_entry = None
            bo_dem.append({
                "loai": "SQL_ERR",
                "sql": sql_hien,
                "ms": round(ms, 2),
                "loi": str(loi),
            })
            raise

    def fetchone(self):
        kq = self._cur.fetchone()
        self._cap_nhat_rows()
        return kq

    def fetchmany(self, size=None):
        kq = self._cur.fetchmany(size) if size is not None else self._cur.fetchmany()
        self._cap_nhat_rows()
        return kq

    def fetchall(self):
        kq = self._cur.fetchall()
        self._cap_nhat_rows()
        return kq

    def close(self):
        self._cap_nhat_rows()
        return self._cur.close()

    def executemany(self, operation, seq_params):
        bo_dem = _lay_bo_dem_sql()
        if bo_dem is None:
            return self._cur.executemany(operation, seq_params)

        t0 = time.perf_counter()
        ds_params = list(seq_params) if seq_params is not None else []
        mau_dau = ds_params[0] if ds_params else None
        sql_hien = _dinh_dang_sql(operation, mau_dau)
        if len(ds_params) > 1:
            sql_hien = f"{sql_hien}  /* chạy hàng loạt {len(ds_params)} dòng */"
        try:
            kq = self._cur.executemany(operation, ds_params)
            ms = (time.perf_counter() - t0) * 1000
            bo_dem.append({
                "loai": "SQL",
                "sql": sql_hien,
                "ms": round(ms, 2),
                "rows": self._cur.rowcount,
            })
            return kq
        except Exception as loi:
            ms = (time.perf_counter() - t0) * 1000
            bo_dem.append({
                "loai": "SQL_ERR",
                "sql": sql_hien,
                "ms": round(ms, 2),
                "loi": str(loi),
            })
            raise

    def __iter__(self):
        return iter(self._cur)

    def __enter__(self):
        if hasattr(self._cur, "__enter__"):
            self._cur.__enter__()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if hasattr(self._cur, "__exit__"):
            return self._cur.__exit__(exc_type, exc_val, exc_tb)
        self._cur.close()
        return False

    def __getattr__(self, name):
        return getattr(self._cur, name)


class _KetNoiGhiLog:
    """Wrapper mỏng quanh MySQL Connection để bắt cursor(), commit() và rollback()."""

    def __init__(self, conn_goc):
        self._conn = conn_goc

    def cursor(self, *args, **kwargs):
        return _ConTroGhiLog(self._conn.cursor(*args, **kwargs))

    def commit(self):
        bo_dem = _lay_bo_dem_sql()
        t0 = time.perf_counter()
        kq = self._conn.commit()
        if bo_dem is not None:
            bo_dem.append({"loai": "COMMIT", "ms": round((time.perf_counter() - t0) * 1000, 2)})
        return kq

    def rollback(self):
        bo_dem = _lay_bo_dem_sql()
        t0 = time.perf_counter()
        kq = self._conn.rollback()
        if bo_dem is not None:
            bo_dem.append({"loai": "ROLLBACK", "ms": round((time.perf_counter() - t0) * 1000, 2)})
        return kq

    def __enter__(self):
        if hasattr(self._conn, "__enter__"):
            self._conn.__enter__()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if hasattr(self._conn, "__exit__"):
            return self._conn.__exit__(exc_type, exc_val, exc_tb)
        self._conn.close()
        return False

    def __getattr__(self, name):
        return getattr(self._conn, name)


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
        ket_noi = _pool_ket_noi.get_connection()
        if ket_noi is not None and _lay_bo_dem_sql() is not None:
            return _KetNoiGhiLog(ket_noi)
        return ket_noi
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

