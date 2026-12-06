# =============================================================================
# ĐIỂM KHỞI ĐỘNG SERVER - SERVER/MAIN_SERVER.PY
# Mô tả: Khởi tạo và điều phối toàn bộ Server TCP/IP đa luồng.
#        Mở Socket, lắng nghe kết nối, tạo Thread mới cho mỗi Client,
#        hiển thị Dashboard giám sát trên giao diện Desktop Tkinter.
# =============================================================================

import socket
import threading
import tkinter as tk
import sys
import os

# Đảm bảo Python tìm được thư mục gốc dự án
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.cau_hinh import SERVER_HOST, SERVER_PORT, SO_KET_NOI_TOI_DA
from server.utils.ket_noi_csdl import khoi_tao_pool
from server.controllers.luong_client import phuc_vu_client, lay_danh_sach_client
from server.views.dashboard_server import DashboardServer

# ─────────────────────────────────────────────────────
# BIẾN TOÀN CỤC ĐIỀU KHIỂN SERVER
# ─────────────────────────────────────────────────────
_socket_server: socket.socket | None = None
_dang_chay = False
_dashboard: DashboardServer | None = None


def bat_server():
    """Khởi động Socket Server TCP đa luồng và bắt đầu lắng nghe kết nối."""
    global _socket_server, _dang_chay

    if _dang_chay:
        _dashboard.ghi_log("[CANH_BAO] Server đang chạy rồi!", "CANH_BAO")
        return

    # ── Bước 1: Khởi tạo Connection Pool MySQL ──
    _dashboard.ghi_log("[INFO] Đang kết nối MySQL CSDL...", "INFO")
    if not khoi_tao_pool():
        _dashboard.ghi_log("[LOI] Không kết nối được MySQL! Kiểm tra XAMPP đã bật chưa.", "LOI")
        return

    # ── Bước 2: Tạo TCP Server Socket ──
    try:
        _socket_server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        _socket_server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        _socket_server.bind((SERVER_HOST, SERVER_PORT))
        _socket_server.listen(SO_KET_NOI_TOI_DA)
        _dang_chay = True

        _dashboard.ghi_log(
            f"[OK] Server TCP khởi động thành công! Lắng nghe tại {SERVER_HOST}:{SERVER_PORT}", "OK"
        )
        _dashboard.cap_nhat_trang_thai_server(True)

        # ── Bước 3: Vòng lặp accept kết nối mới (chạy trong Thread riêng) ──
        thread_accept = threading.Thread(
            target=_vong_lap_chap_nhan_ket_noi,
            daemon=True,
            name="Thread-Accept"
        )
        thread_accept.start()

    except OSError as loi:
        _dashboard.ghi_log(f"[LOI] Không thể khởi động Server: {loi}", "LOI")


def _vong_lap_chap_nhan_ket_noi():
    """
    Vòng lặp liên tục chấp nhận kết nối Client mới.
    Mỗi Client mới → tạo 1 Thread Worker riêng.
    """
    global _dang_chay
    so_luong_client = 0

    while _dang_chay:
        try:
            ket_noi_client, dia_chi_client = _socket_server.accept()
            so_luong_client += 1

            # Tạo Thread mới phục vụ Client này
            ten_thread = f"Thread-Client-{so_luong_client}"
            thread_client = threading.Thread(
                target=phuc_vu_client,
                args=(ket_noi_client, dia_chi_client, _cap_nhat_dashboard, _ghi_log_dashboard),
                name=ten_thread,
                daemon=True
            )
            thread_client.start()

            _dashboard.ghi_log(
                f"[OK] Client kết nối: {dia_chi_client[0]}:{dia_chi_client[1]} → {ten_thread}", "OK"
            )

        except OSError:
            # Socket bị đóng khi tắt Server → thoát vòng lặp bình thường
            if _dang_chay:
                _dashboard.ghi_log("[LOI] Lỗi socket trong vòng lặp accept.", "LOI")
            break


def tat_server():
    """Dừng Server TCP, đóng Socket lắng nghe."""
    global _socket_server, _dang_chay

    if not _dang_chay:
        return

    _dang_chay = False
    if _socket_server:
        try:
            _socket_server.close()
        except OSError:
            pass
        _socket_server = None

    _dashboard.ghi_log("[INFO] Server đã tắt. Tất cả kết nối sẽ bị ngắt.", "CANH_BAO")
    _dashboard.cap_nhat_trang_thai_server(False)
    _dashboard.cap_nhat_danh_sach_client([])


def _cap_nhat_dashboard():
    """Callback: cập nhật bảng danh sách Client trên Dashboard."""
    if _dashboard:
        _dashboard.cap_nhat_danh_sach_client(lay_danh_sach_client())


def _ghi_log_dashboard(thong_diep: str, loai: str = "INFO"):
    """Callback: đổ chi tiết nhật ký gói tin TCP lên Dashboard Server Monitor."""
    if _dashboard:
        _dashboard.ghi_log(thong_diep, loai)


def chay_ung_dung():
    """Điểm khởi động chính: tạo cửa sổ Dashboard và bắt đầu vòng lặp sự kiện Tkinter."""
    global _dashboard

    cua_so_goc = tk.Tk()
    _dashboard = DashboardServer(cua_so_goc)

    # Liên kết nút Dashboard với hàm điều khiển Server
    _dashboard.dat_callback_bat(bat_server)
    _dashboard.dat_callback_tat(tat_server)

    _dashboard.ghi_log(f"[INFO] Dashboard Server khởi động. Nhấn 'BẬT SERVER' để bắt đầu.", "INFO")

    # Tự động bật Server khi khởi động (tùy chọn)
    cua_so_goc.after(500, bat_server)

    # Dọn dẹp khi đóng cửa sổ
    cua_so_goc.protocol("WM_DELETE_WINDOW", lambda: (tat_server(), cua_so_goc.destroy()))
    cua_so_goc.mainloop()


if __name__ == "__main__":
    chay_ung_dung()

