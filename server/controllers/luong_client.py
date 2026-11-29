# =============================================================================
# LUỒNG XỬ LÝ CLIENT - SERVER/CONTROLLERS/LUONG_CLIENT.PY
# Mô tả: Mỗi khi 1 Client TCP kết nối vào Server, 1 Thread mới được tạo
#        và chạy hàm phuc_vu_client() để xử lý toàn bộ giao tiếp với Client đó.
# =============================================================================

import socket
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common import giao_thuc as GT
from server.controllers.xu_ly_goi_tin import xu_ly_goi_tin

# Danh sách kết nối đang hoạt động (dùng cho Server Dashboard)
_lock_danh_sach = threading.Lock()
_danh_sach_client: list[dict] = []


def phuc_vu_client(ket_noi_client: socket.socket, dia_chi_client: tuple, callback_cap_nhat=None):
    """
    Hàm chạy trong Thread riêng cho mỗi Client kết nối vào.
    Vòng lặp liên tục nhận gói tin → xử lý → gửi phản hồi cho đến khi Client ngắt.
    
    Tham số:
        ket_noi_client: Đối tượng socket của Client
        dia_chi_client: Tuple (IP, port) của Client
        callback_cap_nhat: Hàm callback gọi để cập nhật Server Dashboard (nếu có)
    """
    dia_chi_ip = dia_chi_client[0]
    so_hieu_cong = dia_chi_client[1]
    ten_thread = threading.current_thread().name

    # Đăng ký Client vào danh sách
    thong_tin_client = {
        "ip": dia_chi_ip,
        "cong": so_hieu_cong,
        "ten_thread": ten_thread,
        "trang_thai": "Đã kết nối",
        "tai_khoan": "Chưa đăng nhập"
    }
    with _lock_danh_sach:
        _danh_sach_client.append(thong_tin_client)

    print(f"[SERVER] ✓ Client mới kết nối: {dia_chi_ip}:{so_hieu_cong} (Thread: {ten_thread})")
    if callback_cap_nhat:
        callback_cap_nhat()

    try:
        while True:
            # ── Bước 1: Nhận và giải mã gói tin TCP từ Client ──
            goi_tin_nhan = GT.giai_goi_tin(ket_noi_client)
            if goi_tin_nhan is None:
                print(f"[SERVER] Client {dia_chi_ip}:{so_hieu_cong} ngắt kết nối.")
                break

            hanh_dong = goi_tin_nhan.get("hanh_dong", "KHONG_XAC_DINH")
            print(f"[SERVER] ← Nhận [{hanh_dong}] từ {dia_chi_ip}:{so_hieu_cong}")

            # ── Bước 2: Xử lý nghiệp vụ, gọi Controller ──
            goi_tin_tra_loi = xu_ly_goi_tin(goi_tin_nhan, dia_chi_ip)

            # Cập nhật thông tin tài khoản vào danh sách nếu vừa đăng nhập
            if hanh_dong == GT.HANH_DONG_DANG_NHAP and goi_tin_tra_loi.get("ma") == GT.MA_THANH_CONG:
                du_lieu_tai_khoan = goi_tin_tra_loi.get("du_lieu", {})
                thong_tin_client["tai_khoan"] = du_lieu_tai_khoan.get("ten_dang_nhap", "?")
                thong_tin_client["trang_thai"] = "Đang hoạt động"
                if callback_cap_nhat:
                    callback_cap_nhat()

            # ── Bước 3: Đóng gói và gửi phản hồi về Client ──
            goi_bytes_tra_loi = GT.dong_goi_tin(goi_tin_tra_loi)
            ket_noi_client.sendall(goi_bytes_tra_loi)
            print(f"[SERVER] → Gửi [{goi_tin_tra_loi.get('ma')}] về {dia_chi_ip}:{so_hieu_cong}")

    except (ConnectionResetError, BrokenPipeError, OSError) as loi:
        print(f"[SERVER] ✗ Lỗi kết nối từ {dia_chi_ip}: {loi}")
    finally:
        # Dọn dẹp: xóa khỏi danh sách, đóng socket
        with _lock_danh_sach:
            if thong_tin_client in _danh_sach_client:
                _danh_sach_client.remove(thong_tin_client)
        ket_noi_client.close()
        print(f"[SERVER] Socket {dia_chi_ip}:{so_hieu_cong} đã đóng.")
        if callback_cap_nhat:
            callback_cap_nhat()


def lay_danh_sach_client() -> list[dict]:
    """Trả về bản sao danh sách Client đang kết nối (cho Dashboard)."""
    with _lock_danh_sach:
        return list(_danh_sach_client)

