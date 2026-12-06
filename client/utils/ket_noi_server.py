# =============================================================================
# CLIENT NETWORK: KẾT NỐI TCP - CLIENT/UTILS/KET_NOI_SERVER.PY
# Mô tả: Quản lý kết nối TCP tới Server. Gửi gói tin và nhận phản hồi an toàn đa luồng.
#        Có mutex lock tránh đan xen gói tin và tự động kết nối lại khi mất kết nối.
# =============================================================================

import json
import socket
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common import giao_thuc as GT
from common.cau_hinh import CLIENT_KET_NOI_HOST, CLIENT_KET_NOI_PORT, THOI_GIAN_TIMEOUT_GIAY


class KetNoiServer:
    """
    Quản lý kết nối TCP đến Server.
    - Đồng bộ truy cập bằng RLock để nhiều thread nền gọi tuần tự an toàn.
    - Tự động kết nối lại nếu kết nối bị ngắt hoặc Server vừa khởi động lại.
    """

    def __init__(self):
        self._socket: socket.socket | None = None
        self._da_ket_noi: bool = False
        self._lock = threading.RLock()
        self._host: str = CLIENT_KET_NOI_HOST
        self._port: int = CLIENT_KET_NOI_PORT

    def ket_noi(self, host: str = None, port: int = None) -> bool:
        """Thiết lập (hoặc thiết lập lại) kết nối TCP tới Server."""
        with self._lock:
            self._host = host or self._host or CLIENT_KET_NOI_HOST
            self._port = port or self._port or CLIENT_KET_NOI_PORT
            self._dong_socket_noi_bo()
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(THOI_GIAN_TIMEOUT_GIAY)
                sock.connect((self._host, self._port))
                self._socket = sock
                self._da_ket_noi = True
                print(f"[CLIENT] ✓ Kết nối TCP thành công tới Server {self._host}:{self._port}")
                return True
            except (socket.timeout, ConnectionRefusedError, OSError) as loi:
                self._da_ket_noi = False
                self._socket = None
                print(f"[CLIENT] ✗ Không kết nối được Server {self._host}:{self._port} — Lỗi: {loi}")
                return False

    def _dong_socket_noi_bo(self):
        self._da_ket_noi = False
        if self._socket is not None:
            try:
                self._socket.close()
            except OSError:
                pass
            self._socket = None

    def gui_va_nhan(self, goi_tin: dict) -> dict | None:
        """Gửi gói tin lên Server và nhận phản hồi (an toàn luồng + tự kết nối lại 1 lần)."""
        with self._lock:
            if not self._da_ket_noi or self._socket is None:
                if not self.ket_noi():
                    return None

            goi_bytes = GT.dong_goi_tin(goi_tin)
            hd = goi_tin.get("hanh_dong", "?")
            dl_gui = goi_tin.get("du_lieu") or {}
            dl_an = {k: ("***" if "mat_khau" in k else v) for k, v in dl_gui.items()} if isinstance(dl_gui, dict) else dl_gui
            print(f"[CLIENT -> SEND] Gói TCP ({len(goi_bytes)} B) -> {hd} | du_lieu={json.dumps(dl_an, ensure_ascii=False)[:160]}")
            for lan in range(2):
                try:
                    self._socket.sendall(goi_bytes)
                    phan_hoi = GT.giai_goi_tin(self._socket)
                    if phan_hoi is not None:
                        print(f"[CLIENT <- RECV] Mã {phan_hoi.get('ma')} | {phan_hoi.get('thong_bao', '')}")
                        return phan_hoi
                    print("[CLIENT] ✗ Server đóng kết nối, đang thử kết nối lại...")
                except (socket.timeout, OSError) as loi:
                    print(f"[CLIENT] ✗ Lỗi truyền nhận dữ liệu: {loi}")

                self._dong_socket_noi_bo()
                if lan == 0 and self.ket_noi():
                    continue
                return None
            return None

    def ngat_ket_noi(self):
        """Đóng kết nối TCP tới Server."""
        with self._lock:
            self._dong_socket_noi_bo()
        print("[CLIENT] Đã ngắt kết nối TCP.")

    @property
    def da_ket_noi(self) -> bool:
        return self._da_ket_noi
