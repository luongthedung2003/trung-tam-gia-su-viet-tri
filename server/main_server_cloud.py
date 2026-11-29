# =============================================================================
# ĐIỂM KHỞI ĐỘNG SERVER TRÊN CLOUD (KHÔNG GUI) - SERVER/MAIN_SERVER_CLOUD.PY
# Mô tả: Chạy Socket Server TCP đa luồng ở chế độ console (Headless)
#        dành riêng cho Railway Cloud / Linux Container (không có màn hình Tkinter).
# =============================================================================

import socket
import threading
import signal
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.cau_hinh import SERVER_HOST, SERVER_PORT, SO_KET_NOI_TOI_DA
from server.utils.ket_noi_csdl import khoi_tao_pool
from server.controllers.luong_client import phuc_vu_client

_socket_server: socket.socket | None = None
_dang_chay = True


def xu_ly_tat_server(signum, frame):
    """Bắt tín hiệu dừng (SIGINT/SIGTERM) từ Cloud để đóng socket sạch sẽ."""
    global _dang_chay, _socket_server
    print("\n[CLOUD-SERVER] Đang dừng Server...")
    _dang_chay = False
    if _socket_server:
        try:
            _socket_server.close()
        except OSError:
            pass
    sys.exit(0)


def chay_server_cloud():
    """Khởi động Socket Server TCP đa luồng không giao diện."""
    global _socket_server, _dang_chay

    signal.signal(signal.SIGINT, xu_ly_tat_server)
    signal.signal(signal.SIGTERM, xu_ly_tat_server)

    print("============================================================")
    print("  SERVER TCP/IP - TRUNG TÂM GIA SƯ VIỆT TRÌ (CLOUD MODE)")
    print("============================================================")

    # Bước 1: Khởi tạo kết nối MySQL Pool
    if not khoi_tao_pool():
        print("[CLOUD-SERVER] ✗ Dừng khởi động do lỗi kết nối MySQL.")
        sys.exit(1)

    # Bước 2: Mở Socket TCP Server
    try:
        _socket_server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        _socket_server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        _socket_server.bind((SERVER_HOST, SERVER_PORT))
        _socket_server.listen(SO_KET_NOI_TOI_DA)

        print(f"[CLOUD-SERVER] ✓ Đang lắng nghe kết nối TCP tại {SERVER_HOST}:{SERVER_PORT}")

        so_luong_client = 0
        while _dang_chay:
            try:
                ket_noi_client, dia_chi_client = _socket_server.accept()
                so_luong_client += 1
                ten_thread = f"Thread-Client-{so_luong_client}"

                luong = threading.Thread(
                    target=phuc_vu_client,
                    args=(ket_noi_client, dia_chi_client, None),
                    name=ten_thread,
                    daemon=True
                )
                luong.start()
            except OSError:
                if _dang_chay:
                    print("[CLOUD-SERVER] Lỗi khi accept kết nối.")
                break

    except OSError as loi:
        print(f"[CLOUD-SERVER] ✗ Lỗi khởi tạo Socket: {loi}")
        sys.exit(1)


if __name__ == "__main__":
    chay_server_cloud()

