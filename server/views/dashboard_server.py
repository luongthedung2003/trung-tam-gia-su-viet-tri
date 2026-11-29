# =============================================================================
# VIEW: DASHBOARD GIÁM SÁT SERVER - SERVER/VIEWS/DASHBOARD_SERVER.PY
# Mô tả: Giao diện Desktop (Tkinter) cho quản trị viên theo dõi trạng thái
#        Server TCP đang chạy: số client kết nối, log gói tin, nút điều khiển.
# =============================================================================

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common.cau_hinh import TEN_UNG_DUNG, PHIEN_BAN, SERVER_HOST, SERVER_PORT


class DashboardServer:
    """
    Giao diện Server Monitor Dashboard.
    Hiển thị trực tiếp trên Desktop: danh sách kết nối, log TCP, nút bật/tắt server.
    """

    def __init__(self, cua_so_goc: tk.Tk):
        self.cua_so_goc = cua_so_goc
        self.cua_so_goc.title(f"🖥 SERVER MONITOR — {TEN_UNG_DUNG} v{PHIEN_BAN}")
        self.cua_so_goc.geometry("900x620")
        self.cua_so_goc.resizable(True, True)
        self.cua_so_goc.configure(bg="#1e1e2e")

        # Callback gọi từ bên ngoài để bật/tắt Server
        self._ham_bat_server = None
        self._ham_tat_server = None

        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        """Xây dựng toàn bộ giao diện Dashboard."""

        # ── Thanh tiêu đề ──
        khung_tieu_de = tk.Frame(self.cua_so_goc, bg="#313244", pady=8)
        khung_tieu_de.pack(fill=tk.X)

        tk.Label(
            khung_tieu_de,
            text=f"🛡  SERVER MONITOR  —  {TEN_UNG_DUNG}",
            font=("Consolas", 13, "bold"),
            fg="#cdd6f4", bg="#313244"
        ).pack(side=tk.LEFT, padx=16)

        self.nhan_trang_thai_server = tk.Label(
            khung_tieu_de,
            text="● SERVER: TẮT",
            font=("Consolas", 11, "bold"),
            fg="#f38ba8", bg="#313244"
        )
        self.nhan_trang_thai_server.pack(side=tk.RIGHT, padx=16)

        # ── Khung thông tin nhanh ──
        khung_thong_tin = tk.Frame(self.cua_so_goc, bg="#1e1e2e", pady=4)
        khung_thong_tin.pack(fill=tk.X, padx=12)

        self.nhan_host_port = tk.Label(
            khung_thong_tin,
            text=f"Địa chỉ lắng nghe: {SERVER_HOST}:{SERVER_PORT}",
            font=("Consolas", 10), fg="#a6e3a1", bg="#1e1e2e"
        )
        self.nhan_host_port.pack(side=tk.LEFT, padx=4)

        self.nhan_so_client = tk.Label(
            khung_thong_tin,
            text="Số kết nối đang hoạt động: 0",
            font=("Consolas", 10), fg="#89b4fa", bg="#1e1e2e"
        )
        self.nhan_so_client.pack(side=tk.LEFT, padx=24)

        # ── Thanh nút điều khiển ──
        khung_nut = tk.Frame(self.cua_so_goc, bg="#1e1e2e", pady=6)
        khung_nut.pack(fill=tk.X, padx=12)

        self.nut_bat_server = tk.Button(
            khung_nut, text="▶  BẬT SERVER",
            font=("Consolas", 10, "bold"),
            bg="#a6e3a1", fg="#1e1e2e", relief=tk.FLAT,
            padx=14, pady=5,
            command=self._nhan_nut_bat_server
        )
        self.nut_bat_server.pack(side=tk.LEFT, padx=4)

        self.nut_tat_server = tk.Button(
            khung_nut, text="■  TẮT SERVER",
            font=("Consolas", 10, "bold"),
            bg="#f38ba8", fg="#1e1e2e", relief=tk.FLAT,
            padx=14, pady=5,
            state=tk.DISABLED,
            command=self._nhan_nut_tat_server
        )
        self.nut_tat_server.pack(side=tk.LEFT, padx=4)

        nut_xoa_log = tk.Button(
            khung_nut, text="🗑  Xóa Log",
            font=("Consolas", 10),
            bg="#585b70", fg="#cdd6f4", relief=tk.FLAT,
            padx=10, pady=5,
            command=self._xoa_log
        )
        nut_xoa_log.pack(side=tk.LEFT, padx=4)

        # ── Bảng danh sách kết nối Client ──
        tk.Label(
            self.cua_so_goc, text="📡  Kết nối đang hoạt động:",
            font=("Consolas", 10, "bold"), fg="#cba6f7", bg="#1e1e2e"
        ).pack(anchor=tk.W, padx=12, pady=(8, 2))

        khung_bang = tk.Frame(self.cua_so_goc, bg="#1e1e2e")
        khung_bang.pack(fill=tk.X, padx=12)

        cot = ("Địa chỉ IP", "Cổng", "Tài khoản", "Trạng thái", "Thread")
        self.bang_client = ttk.Treeview(
            khung_bang, columns=cot, show="headings", height=5
        )
        do_rong_cot = [120, 70, 150, 130, 160]
        for ten_cot, do_rong in zip(cot, do_rong_cot):
            self.bang_client.heading(ten_cot, text=ten_cot)
            self.bang_client.column(ten_cot, width=do_rong, anchor=tk.CENTER)
        self.bang_client.pack(fill=tk.X)

        # ── Vùng log TCP ──
        tk.Label(
            self.cua_so_goc, text="📋  Nhật ký gói tin TCP:",
            font=("Consolas", 10, "bold"), fg="#cba6f7", bg="#1e1e2e"
        ).pack(anchor=tk.W, padx=12, pady=(10, 2))

        self.vung_log = scrolledtext.ScrolledText(
            self.cua_so_goc,
            font=("Consolas", 9),
            bg="#11111b", fg="#cdd6f4",
            insertbackground="#cdd6f4",
            height=15, wrap=tk.WORD
        )
        self.vung_log.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 10))
        self.vung_log.configure(state=tk.DISABLED)

    # ─────────────────────────────────────────────────────
    # CÁC HÀM CẬP NHẬT GIAO DIỆN (Gọi từ luồng khác an toàn)
    # ─────────────────────────────────────────────────────

    def ghi_log(self, thong_diep: str, loai: str = "INFO"):
        """Ghi 1 dòng vào vùng log TCP. An toàn khi gọi từ Thread khác."""
        mau_loai = {
            "INFO":  "#89b4fa",
            "OK":    "#a6e3a1",
            "CANH_BAO": "#fab387",
            "LOI":   "#f38ba8"
        }
        mau = mau_loai.get(loai, "#cdd6f4")

        def _cap_nhat():
            self.vung_log.configure(state=tk.NORMAL)
            self.vung_log.insert(tk.END, f"{thong_diep}\n", loai)
            self.vung_log.tag_config(loai, foreground=mau)
            self.vung_log.see(tk.END)
            self.vung_log.configure(state=tk.DISABLED)

        self.cua_so_goc.after(0, _cap_nhat)

    def cap_nhat_trang_thai_server(self, dang_chay: bool):
        """Cập nhật hiển thị trạng thái Server (BẬT/TẮT)."""
        def _cap_nhat():
            if dang_chay:
                self.nhan_trang_thai_server.config(text="● SERVER: ĐANG CHẠY", fg="#a6e3a1")
                self.nut_bat_server.config(state=tk.DISABLED)
                self.nut_tat_server.config(state=tk.NORMAL)
            else:
                self.nhan_trang_thai_server.config(text="● SERVER: TẮT", fg="#f38ba8")
                self.nut_bat_server.config(state=tk.NORMAL)
                self.nut_tat_server.config(state=tk.DISABLED)
        self.cua_so_goc.after(0, _cap_nhat)

    def cap_nhat_danh_sach_client(self, danh_sach: list[dict]):
        """Làm mới bảng danh sách Client kết nối."""
        def _cap_nhat():
            # Xóa toàn bộ dòng cũ
            for item in self.bang_client.get_children():
                self.bang_client.delete(item)
            # Thêm dòng mới
            for client in danh_sach:
                self.bang_client.insert("", tk.END, values=(
                    client.get("ip", "?"),
                    client.get("cong", "?"),
                    client.get("tai_khoan", "Chưa đăng nhập"),
                    client.get("trang_thai", "?"),
                    client.get("ten_thread", "?")
                ))
            self.nhan_so_client.config(
                text=f"Số kết nối đang hoạt động: {len(danh_sach)}"
            )
        self.cua_so_goc.after(0, _cap_nhat)

    # ─────────────────────────────────────────────────────
    # SỰ KIỆN NÚT ĐIỀU KHIỂN
    # ─────────────────────────────────────────────────────

    def _nhan_nut_bat_server(self):
        if self._ham_bat_server:
            self._ham_bat_server()

    def _nhan_nut_tat_server(self):
        xac_nhan = messagebox.askyesno(
            "Xác nhận tắt Server",
            "Tắt Server sẽ ngắt toàn bộ kết nối đang hoạt động.\nBạn có chắc chắn không?"
        )
        if xac_nhan and self._ham_tat_server:
            self._ham_tat_server()

    def _xoa_log(self):
        self.vung_log.configure(state=tk.NORMAL)
        self.vung_log.delete(1.0, tk.END)
        self.vung_log.configure(state=tk.DISABLED)

    def dat_callback_bat(self, ham: callable):
        """Đặt hàm callback khi bấm nút BẬT SERVER."""
        self._ham_bat_server = ham

    def dat_callback_tat(self, ham: callable):
        """Đặt hàm callback khi bấm nút TẮT SERVER."""
        self._ham_tat_server = ham

