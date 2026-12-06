# =============================================================================
# VIEW: DASHBOARD GIÁM SÁT SERVER - SERVER/VIEWS/DASHBOARD_SERVER.PY
# Mô tả: Giao diện Desktop (Tkinter) Dark Theme hiện đại (NOC Monitor) toàn
#        màn hình gồm 3 Tab chuyên biệt:
#          1. Nhật ký gói tin TCP/IP thời gian thực (Log gọn, thẳng hàng)
#          2. Các lệnh đã xử lý & Soi JSON gửi/trả 2 cột (Commands)
#          3. Cảnh báo & Lỗi (Error)
# =============================================================================

from datetime import datetime
import json
import queue
import re
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common.cau_hinh import TEN_UNG_DUNG, PHIEN_BAN, SERVER_HOST, SERVER_PORT


# Bảng màu Dark NOC Slate – Indigo – Semantic Accents
_BG_NEN = "#0B1120"
_BG_HEADER = "#111827"
_BG_CARD = "#162032"
_BG_CARD_ALT = "#1B263B"
_BG_CONSOLE = "#090E1A"
_BG_ERR_CONSOLE = "#120B12"
_VIEN = "#24324A"
_TEXT_CHINH = "#F1F5F9"
_TEXT_PHU = "#94A3B8"
_TEXT_MO = "#64748B"

_MAU_RECV = "#38BDF8"      # Cyan (Nhận gói)
_MAU_PROC = "#FBBF24"      # Amber (Xử lý MySQL)
_MAU_SEND = "#34D399"      # Emerald (Trả kết quả OK)
_MAU_CMD = "#A78BFA"       # Violet (Tab Lệnh)
_MAU_ERR = "#FB7185"       # Rose/Đỏ (Lỗi hệ thống 5xx / Exception)
_MAU_WARN = "#FACC15"      # Vàng (Cảnh báo nghiệp vụ/client 4xx)
_MAU_JSON = "#94A3B8"
_MAU_ACTION = "#C084FC"


class DashboardServer:
    """
    Giao diện Server Monitor Dashboard (Dark NOC Theme, Fullscreen, 3 Tabs).
    """

    def __init__(self, cua_so_goc: tk.Tk):
        self.cua_so_goc = cua_so_goc
        self.cua_so_goc.title(f"SERVER MONITOR — {TEN_UNG_DUNG} v{PHIEN_BAN}")
        self.cua_so_goc.geometry("1280x760")
        self.cua_so_goc.minsize(980, 640)
        self.cua_so_goc.resizable(True, True)
        self.cua_so_goc.configure(bg=_BG_NEN)

        self._ham_bat_server = None
        self._ham_tat_server = None
        self._hang_doi_ui: queue.SimpleQueue = queue.SimpleQueue()

        # Bộ đếm thống kê & dữ liệu 3 tab
        self._tong_goi_tin = 0
        self._tong_bytes = 0
        self._tong_ms = 0.0
        self._so_goi_co_ms = 0
        self._so_loi = 0
        self._so_canh_bao = 0
        self._dang_tam_dung = False
        self._an_poll_thong_bao = tk.BooleanVar(value=True)
        self._hien_json_tho = tk.BooleanVar(value=False)
        self._bien_loc_text = tk.StringVar(value="")
        self._thread_dang_an: set[str] = set()
        self._thread_an_loc: set[str] = set()
        self._dang_xu_ly_theo_thread: dict[str, dict] = {}
        self._lich_su_lenh: list[dict] = []
        self._lich_su_su_kien: list[tuple[str, str, str]] = []
        self._tab_hien_tai = "log"

        self._cau_hinh_style()
        self._xay_dung_giao_dien()
        self._mo_toan_man_hinh()

        self._an_poll_thong_bao.trace_add("write", lambda *_: (self._lam_moi_bang_lenh(), self._ve_lai_log()))
        self._hien_json_tho.trace_add("write", lambda *_: self._ve_lai_log())
        self._bien_loc_text.trace_add("write", lambda *_: (self._lam_moi_bang_lenh(), self._ve_lai_log()))
        self.cua_so_goc.after(40, self._xu_ly_hang_doi_ui)

    def _mo_toan_man_hinh(self):
        """Mở tối đa toàn màn hình ngay khi khởi chạy Server."""
        self.cua_so_goc.update_idletasks()
        try:
            self.cua_so_goc.state("zoomed")
        except tk.TclError:
            try:
                self.cua_so_goc.attributes("-zoomed", True)
            except tk.TclError:
                sw = self.cua_so_goc.winfo_screenwidth()
                sh = self.cua_so_goc.winfo_screenheight()
                self.cua_so_goc.geometry(f"{sw}x{sh}+0+0")

    def _cau_hinh_style(self):
        style = ttk.Style(self.cua_so_goc)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(
            "Server.Treeview",
            background=_BG_CARD,
            fieldbackground=_BG_CARD,
            foreground=_TEXT_CHINH,
            borderwidth=0,
            relief="flat",
            rowheight=28,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Server.Treeview.Heading",
            background=_BG_CARD_ALT,
            foreground="#CBD5E1",
            borderwidth=0,
            relief="flat",
            padding=(8, 6),
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "Server.Treeview",
            background=[("selected", "#312E81")],
            foreground=[("selected", "#FFFFFF")],
        )
        style.map(
            "Server.Treeview.Heading",
            background=[("active", "#263550")],
        )

    def _xay_dung_giao_dien(self):
        """Xây dựng toàn bộ giao diện Server Monitor 3 Tab."""

        # ── 1. Header Bar ──
        header = tk.Frame(self.cua_so_goc, bg=_BG_HEADER, pady=10, padx=18)
        header.pack(fill=tk.X)
        tk.Frame(self.cua_so_goc, bg=_VIEN, height=1).pack(fill=tk.X)

        trai_hd = tk.Frame(header, bg=_BG_HEADER)
        trai_hd.pack(side=tk.LEFT)

        tk.Label(
            trai_hd, text="TCP/IP SERVER",
            font=("Segoe UI", 8, "bold"),
            fg="#E0E7FF", bg="#4338CA", padx=8, pady=3,
        ).pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(
            trai_hd,
            text=f"SERVER MONITOR  —  {TEN_UNG_DUNG}",
            font=("Segoe UI", 12, "bold"),
            fg=_TEXT_CHINH, bg=_BG_HEADER,
        ).pack(side=tk.LEFT)

        phai_hd = tk.Frame(header, bg=_BG_HEADER)
        phai_hd.pack(side=tk.RIGHT)

        self.nhan_trang_thai_server = tk.Label(
            phai_hd,
            text="●  SERVER: ĐÃ TẮT",
            font=("Segoe UI", 9, "bold"),
            fg="#FDA4AF", bg="#3F1D2B",
            padx=12, pady=4,
        )
        self.nhan_trang_thai_server.pack(side=tk.RIGHT)

        # ── 2. Hàng 4 KPI Cards ──
        khung_kpi = tk.Frame(self.cua_so_goc, bg=_BG_NEN, padx=16, pady=10)
        khung_kpi.pack(fill=tk.X)

        def _tao_the_kpi(parent, tieu_de: str, gia_tri_bd: str, mau_vien_trai: str, mau_gt: str):
            the = tk.Frame(parent, bg=_BG_CARD, highlightbackground=_VIEN, highlightthickness=1)
            the.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
            tk.Frame(the, bg=mau_vien_trai, width=4).pack(side=tk.LEFT, fill=tk.Y)
            noi_dung = tk.Frame(the, bg=_BG_CARD, padx=12, pady=8)
            noi_dung.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            tk.Label(noi_dung, text=tieu_de, font=("Segoe UI", 8, "bold"), fg=_TEXT_PHU, bg=_BG_CARD).pack(anchor=tk.W)
            lbl_gt = tk.Label(noi_dung, text=gia_tri_bd, font=("Consolas", 12, "bold"), fg=mau_gt, bg=_BG_CARD)
            lbl_gt.pack(anchor=tk.W, pady=(2, 0))
            return lbl_gt

        self.lbl_kpi_addr = _tao_the_kpi(khung_kpi, "CỔNG LẮNG NGHE TCP", f"{SERVER_HOST}:{SERVER_PORT}", _MAU_RECV, _TEXT_CHINH)
        self.lbl_kpi_client = _tao_the_kpi(khung_kpi, "CLIENT ĐANG KẾT NỐI", "0 kết nối", _MAU_CMD, "#DDD6FE")
        self.lbl_kpi_goi = _tao_the_kpi(khung_kpi, "GÓI TIN ĐÃ XỬ LÝ", "0 gói", _MAU_SEND, "#A7F3D0")
        self.lbl_kpi_perf = _tao_the_kpi(khung_kpi, "LƯU LƯỢNG · ĐỘ TRỄ · LỖI", "0 B · 0.0 ms · 0 lỗi", _MAU_PROC, "#FDE68A")

        # ── 3. Thanh điều khiển + Bộ lọc ──
        khung_ctrl = tk.Frame(self.cua_so_goc, bg=_BG_NEN, padx=16)
        khung_ctrl.pack(fill=tk.X, pady=(0, 8))

        self.nut_bat_server = tk.Button(
            khung_ctrl, text="▶  BẬT SERVER",
            font=("Segoe UI", 9, "bold"),
            bg="#10B981", fg="#052E16", activebackground="#059669",
            relief=tk.FLAT, cursor="hand2", padx=14, pady=5,
            command=self._nhan_nut_bat_server,
        )
        self.nut_bat_server.pack(side=tk.LEFT, padx=(4, 6))

        self.nut_tat_server = tk.Button(
            khung_ctrl, text="■  TẮT SERVER",
            font=("Segoe UI", 9, "bold"),
            bg="#F43F5E", fg="#FFFFFF", activebackground="#E11D48",
            disabledforeground="#64748B",
            relief=tk.FLAT, cursor="hand2", padx=14, pady=5,
            state=tk.DISABLED,
            command=self._nhan_nut_tat_server,
        )
        self.nut_tat_server.pack(side=tk.LEFT, padx=(0, 6))

        self.nut_tam_dung = tk.Button(
            khung_ctrl, text="⏸  Tạm dừng cuộn",
            font=("Segoe UI", 9),
            bg=_BG_CARD_ALT, fg=_TEXT_CHINH, activebackground="#263550",
            relief=tk.FLAT, cursor="hand2", padx=12, pady=5,
            command=self._doi_tam_dung,
        )
        self.nut_tam_dung.pack(side=tk.LEFT, padx=(0, 6))

        tk.Button(
            khung_ctrl, text="✕  Xóa toàn bộ log",
            font=("Segoe UI", 9),
            bg=_BG_CARD_ALT, fg=_TEXT_PHU, activebackground="#263550",
            relief=tk.FLAT, cursor="hand2", padx=12, pady=5,
            command=self._xoa_log,
        ).pack(side=tk.LEFT)

        tk.Button(
            khung_ctrl, text="💾  Xuất Log (.txt)",
            font=("Segoe UI", 9, "bold"),
            bg="#1E3A5F", fg="#93C5FD", activebackground="#264B7A",
            relief=tk.FLAT, cursor="hand2", padx=12, pady=5,
            command=self._xuat_log_txt,
        ).pack(side=tk.LEFT, padx=(6, 0))

        phai_ctrl = tk.Frame(khung_ctrl, bg=_BG_NEN)
        phai_ctrl.pack(side=tk.RIGHT, padx=4)

        tk.Checkbutton(
            phai_ctrl,
            text="Hiện JSON thô",
            variable=self._hien_json_tho,
            font=("Segoe UI", 9),
            fg=_TEXT_PHU, bg=_BG_NEN,
            selectcolor=_BG_CARD, activebackground=_BG_NEN, activeforeground=_TEXT_CHINH,
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 10))

        tk.Checkbutton(
            phai_ctrl,
            text="Ẩn poll tự động (LAY_THONG_BAO)",
            variable=self._an_poll_thong_bao,
            font=("Segoe UI", 9),
            fg=_TEXT_PHU, bg=_BG_NEN,
            selectcolor=_BG_CARD, activebackground=_BG_NEN, activeforeground=_TEXT_CHINH,
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 12))

        tk.Label(phai_ctrl, text="Lọc Action:", font=("Segoe UI", 9), fg=_TEXT_PHU, bg=_BG_NEN).pack(side=tk.LEFT, padx=(0, 4))
        tk.Entry(
            phai_ctrl, textvariable=self._bien_loc_text, width=18,
            font=("Consolas", 9), bg=_BG_CARD, fg=_TEXT_CHINH,
            insertbackground=_TEXT_CHINH, relief=tk.FLAT,
            highlightbackground=_VIEN, highlightthickness=1,
        ).pack(side=tk.LEFT, ipady=4)

        # ── 4. Bảng Client kết nối (gọn, Dark Theme) ──
        card_client = tk.Frame(self.cua_so_goc, bg=_BG_CARD, highlightbackground=_VIEN, highlightthickness=1)
        card_client.pack(fill=tk.X, padx=20, pady=(0, 10))

        hdr_cl = tk.Frame(card_client, bg=_BG_CARD, padx=12, pady=5)
        hdr_cl.pack(fill=tk.X)
        tk.Label(hdr_cl, text="●  KẾT NỐI CLIENT ĐANG HOẠT ĐỘNG", font=("Segoe UI", 9, "bold"), fg=_MAU_CMD, bg=_BG_CARD).pack(side=tk.LEFT)
        self.nhan_so_client = tk.Label(hdr_cl, text="0 kết nối", font=("Segoe UI", 9), fg=_TEXT_PHU, bg=_BG_CARD)
        self.nhan_so_client.pack(side=tk.RIGHT)

        cot = ("Địa chỉ IP", "Cổng", "Tài khoản", "Trạng thái", "Thread phục vụ")
        self.bang_client = ttk.Treeview(card_client, columns=cot, show="headings", height=2, style="Server.Treeview")
        for ten_cot, do_rong in zip(cot, [150, 90, 200, 180, 200]):
            self.bang_client.heading(ten_cot, text=ten_cot)
            self.bang_client.column(ten_cot, width=do_rong, anchor=tk.CENTER)
        self.bang_client.pack(fill=tk.X, padx=8, pady=(0, 8))

        # ── 5. Khu vực 3 TAB: [1] Nhật ký Log | [2] Các lệnh đã gọi | [3] Error ──
        khung_tabs_wrap = tk.Frame(self.cua_so_goc, bg=_BG_CARD, highlightbackground=_VIEN, highlightthickness=1)
        khung_tabs_wrap.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 14))

        thanh_tab = tk.Frame(khung_tabs_wrap, bg=_BG_HEADER, padx=10, pady=6)
        thanh_tab.pack(fill=tk.X)
        tk.Frame(khung_tabs_wrap, bg=_VIEN, height=1).pack(fill=tk.X)

        self._nut_tabs: dict[str, tk.Button] = {}
        self._mau_tabs = {
            "log": (_MAU_RECV, "#082F49"),
            "commands": (_MAU_CMD, "#2E1065"),
            "error": (_MAU_ERR, "#4C0519"),
        }
        cac_tab = [
            ("log", "NHẬT KÝ GÓI TIN (LOG)"),
            ("commands", "CÁC LỆNH ĐÃ XỬ LÝ (0)"),
            ("error", "CẢNH BÁO (0) & LỖI (0)"),
        ]
        for key, text in cac_tab:
            btn = tk.Button(
                thanh_tab, text=text,
                font=("Segoe UI", 9, "bold"),
                relief=tk.FLAT, cursor="hand2", padx=14, pady=6,
                command=lambda k=key: self.chon_tab(k),
            )
            btn.pack(side=tk.LEFT, padx=(0, 8))
            self._nut_tabs[key] = btn

        chu_thich = tk.Frame(thanh_tab, bg=_BG_HEADER)
        chu_thich.pack(side=tk.RIGHT, padx=4)
        for nhan, mau in [
            ("■ RECV", _MAU_RECV),
            ("■ PROC", _MAU_PROC),
            ("■ SEND", _MAU_SEND),
            ("■ CẢNH BÁO (4xx)", _MAU_WARN),
            ("■ LỖI (5xx)", _MAU_ERR),
        ]:
            tk.Label(chu_thich, text=nhan, font=("Segoe UI", 8, "bold"), fg=mau, bg=_BG_HEADER).pack(side=tk.LEFT, padx=7)

        self._khung_noi_dung_tab = tk.Frame(khung_tabs_wrap, bg=_BG_CARD)
        self._khung_noi_dung_tab.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # --- TAB 1: LOG THỜI GIAN THỰC (Gọn, thẳng hàng, có lmargin2) ---
        self._panel_log = tk.Frame(self._khung_noi_dung_tab, bg=_BG_CARD)
        self.vung_log = scrolledtext.ScrolledText(
            self._panel_log,
            font=("Consolas", 10),
            bg=_BG_CONSOLE, fg=_TEXT_CHINH, insertbackground=_TEXT_CHINH,
            relief=tk.FLAT, borderwidth=0, padx=14, pady=10,
            spacing1=3, spacing2=2, wrap=tk.WORD,
        )
        self.vung_log.pack(fill=tk.BOTH, expand=True)
        self.vung_log.configure(state=tk.DISABLED)
        self._cau_hinh_tag_console(self.vung_log)

        # --- TAB 2: BẢNG CÁC LỆNH / ACTION & SOI JSON 2 CỘT (PanedWindow kéo dãn được) ---
        self._panel_commands = tk.Frame(self._khung_noi_dung_tab, bg=_BG_CARD)
        paned_cmd = tk.PanedWindow(
            self._panel_commands, orient=tk.VERTICAL,
            bg=_BG_CARD, sashwidth=7, sashpad=2, sashrelief=tk.FLAT, bd=0,
        )
        paned_cmd.pack(fill=tk.BOTH, expand=True)

        khung_bang_cmd = tk.Frame(paned_cmd, bg=_BG_CARD)
        cot_cmd = ("Giờ", "Client · Tài khoản", "Thread", "Lệnh (Action)", "Xử lý MySQL", "Kết quả trả về")
        self.bang_lenh = ttk.Treeview(
            khung_bang_cmd, columns=cot_cmd, show="headings", height=5, style="Server.Treeview"
        )
        widths_cmd = [68, 165, 100, 195, 430, 275]
        for idx, (c, w) in enumerate(zip(cot_cmd, widths_cmd)):
            self.bang_lenh.heading(c, text=c)
            self.bang_lenh.column(
                c, width=w, minwidth=min(w, 65),
                stretch=(idx >= 3),
                anchor=tk.W if idx in (1, 3, 4, 5) else tk.CENTER,
            )
        self.bang_lenh.tag_configure("cmd_ok", foreground="#D1FAE5", background=_BG_CARD)
        self.bang_lenh.tag_configure("cmd_proc", foreground="#FDE68A", background="#1F2437")
        self.bang_lenh.tag_configure("cmd_warn", foreground="#FEF08A", background="#2B2412")
        self.bang_lenh.tag_configure("cmd_err", foreground="#FDA4AF", background="#2A1420")

        sb_cmd = ttk.Scrollbar(khung_bang_cmd, orient=tk.VERTICAL, command=self.bang_lenh.yview)
        self.bang_lenh.configure(yscrollcommand=sb_cmd.set)
        self.bang_lenh.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb_cmd.pack(side=tk.RIGHT, fill=tk.Y)

        # Khung soi chi tiết 3 cột kéo dãn được: Request | SQL MySQL | Response
        khung_soi = tk.Frame(paned_cmd, bg=_BG_CARD)
        paned_soi = tk.PanedWindow(
            khung_soi, orient=tk.HORIZONTAL,
            bg=_BG_CARD, sashwidth=6, sashpad=2, sashrelief=tk.FLAT, bd=0,
        )
        paned_soi.pack(fill=tk.BOTH, expand=True)

        cot_trai = tk.Frame(paned_soi, bg=_BG_CONSOLE, highlightbackground=_VIEN, highlightthickness=1)
        tk.Label(
            cot_trai, text="1. GÓI JSON CLIENT GỬI LÊN (REQUEST)",
            font=("Segoe UI", 9, "bold"), fg=_MAU_RECV, bg=_BG_CONSOLE, padx=10, pady=6,
        ).pack(anchor=tk.W)
        tk.Frame(cot_trai, bg=_VIEN, height=1).pack(fill=tk.X)
        self.vung_chi_tiet_req = scrolledtext.ScrolledText(
            cot_trai, height=12, font=("Consolas", 9),
            bg=_BG_CONSOLE, fg="#BAE6FD", relief=tk.FLAT, padx=10, pady=8, wrap=tk.WORD,
        )
        self.vung_chi_tiet_req.pack(fill=tk.BOTH, expand=True)

        cot_giua = tk.Frame(paned_soi, bg=_BG_CONSOLE, highlightbackground=_VIEN, highlightthickness=1)
        tk.Label(
            cot_giua, text="2. CÂU LỆNH SQL ĐÃ CHẠY TRÊN MYSQL",
            font=("Segoe UI", 9, "bold"), fg=_MAU_PROC, bg=_BG_CONSOLE, padx=10, pady=6,
        ).pack(anchor=tk.W)
        tk.Frame(cot_giua, bg=_VIEN, height=1).pack(fill=tk.X)
        self.vung_chi_tiet_sql = scrolledtext.ScrolledText(
            cot_giua, height=12, font=("Consolas", 9),
            bg=_BG_CONSOLE, fg="#FEF3C7", relief=tk.FLAT, padx=10, pady=8, wrap=tk.WORD,
        )
        self.vung_chi_tiet_sql.pack(fill=tk.BOTH, expand=True)
        self.vung_chi_tiet_sql.tag_config("SQL_HDR", foreground="#FBBF24", font=("Consolas", 9, "bold"))
        self.vung_chi_tiet_sql.tag_config("SQL_META", foreground="#7DD3FC", font=("Consolas", 9))
        self.vung_chi_tiet_sql.tag_config("SQL_CODE", foreground="#FEF3C7", font=("Consolas", 9))
        self.vung_chi_tiet_sql.tag_config("SQL_COMMIT", foreground="#34D399", font=("Consolas", 9, "bold"))
        self.vung_chi_tiet_sql.tag_config("SQL_ERR", foreground="#FB7185", font=("Consolas", 9, "bold"))
        self.vung_chi_tiet_sql.tag_config("SQL_EMPTY", foreground=_TEXT_PHU, font=("Consolas", 9, "italic"))

        cot_phai = tk.Frame(paned_soi, bg=_BG_CONSOLE, highlightbackground=_VIEN, highlightthickness=1)
        tk.Label(
            cot_phai, text="3. GÓI JSON SERVER TRẢ VỀ (RESPONSE)",
            font=("Segoe UI", 9, "bold"), fg=_MAU_SEND, bg=_BG_CONSOLE, padx=10, pady=6,
        ).pack(anchor=tk.W)
        tk.Frame(cot_phai, bg=_VIEN, height=1).pack(fill=tk.X)
        self.vung_chi_tiet_res = scrolledtext.ScrolledText(
            cot_phai, height=12, font=("Consolas", 9),
            bg=_BG_CONSOLE, fg="#A7F3D0", relief=tk.FLAT, padx=10, pady=8, wrap=tk.WORD,
        )
        self.vung_chi_tiet_res.pack(fill=tk.BOTH, expand=True)

        paned_soi.add(cot_trai, minsize=260, stretch="always")
        paned_soi.add(cot_giua, minsize=280, stretch="always")
        paned_soi.add(cot_phai, minsize=260, stretch="always")

        paned_cmd.add(khung_bang_cmd, minsize=140, stretch="always")
        paned_cmd.add(khung_soi, minsize=230, stretch="always")
        self._khung_soi_json = khung_soi

        self._dat_noi_dung_soi(
            "Nhấp vào một dòng lệnh ở bảng trên để xem JSON gửi lên.",
            "Kết quả JSON Server trả về sẽ hiển thị tại đây.",
            None,
        )
        self.bang_lenh.bind("<<TreeviewSelect>>", self._khi_chon_lenh)

        # --- TAB 3: CẢNH BÁO & LỖI (ERROR) ---
        self._panel_error = tk.Frame(self._khung_noi_dung_tab, bg=_BG_CARD)
        self.vung_error = scrolledtext.ScrolledText(
            self._panel_error,
            font=("Consolas", 10),
            bg=_BG_ERR_CONSOLE, fg="#FECDD3", insertbackground="#FECDD3",
            relief=tk.FLAT, borderwidth=0, padx=14, pady=10,
            spacing1=3, spacing2=2, wrap=tk.WORD,
        )
        self.vung_error.pack(fill=tk.BOTH, expand=True)
        self.vung_error.configure(state=tk.DISABLED)
        self._cau_hinh_tag_console(self.vung_error)

        self.chon_tab("log")

    def _cau_hinh_tag_console(self, txt_widget: scrolledtext.ScrolledText):
        txt_widget.tag_config("TIME", foreground=_TEXT_MO, font=("Consolas", 9))
        txt_widget.tag_config("RECV_BADGE", foreground="#082F49", background=_MAU_RECV, font=("Consolas", 9, "bold"))
        txt_widget.tag_config("PROC_BADGE", foreground="#422006", background=_MAU_PROC, font=("Consolas", 9, "bold"))
        txt_widget.tag_config("SEND_BADGE", foreground="#022C22", background=_MAU_SEND, font=("Consolas", 9, "bold"))
        txt_widget.tag_config("INFO_BADGE", foreground="#0F172A", background="#60A5FA", font=("Consolas", 9, "bold"))
        txt_widget.tag_config("ERR_BADGE", foreground="#FFFFFF", background=_MAU_ERR, font=("Consolas", 9, "bold"))
        txt_widget.tag_config("WARN_BADGE", foreground="#422006", background=_MAU_WARN, font=("Consolas", 9, "bold"))
        txt_widget.tag_config("OK_BADGE", foreground="#022C22", background=_MAU_SEND, font=("Consolas", 9, "bold"))
        txt_widget.tag_config("RECV_TXT", foreground="#E0F2FE", font=("Consolas", 10), lmargin2=145)
        txt_widget.tag_config("PROC_TXT", foreground="#FEF3C7", font=("Consolas", 10), lmargin2=145)
        txt_widget.tag_config("SEND_TXT", foreground="#D1FAE5", font=("Consolas", 10), lmargin2=145)
        txt_widget.tag_config("DETAIL_LBL", foreground="#64748B", font=("Consolas", 9), lmargin1=136, lmargin2=160)
        txt_widget.tag_config("DETAIL_VAL", foreground="#CBD5E1", font=("Consolas", 9), lmargin1=136, lmargin2=160)
        txt_widget.tag_config("ACTION", foreground=_MAU_ACTION, font=("Consolas", 10, "bold"))
        txt_widget.tag_config("META", foreground=_TEXT_PHU, font=("Consolas", 9))
        txt_widget.tag_config("SEP", foreground="#26344B", font=("Consolas", 8))
        txt_widget.tag_config("INFO", foreground="#93C5FD", font=("Consolas", 10), lmargin2=145)
        txt_widget.tag_config("OK", foreground=_MAU_SEND, font=("Consolas", 10), lmargin2=145)
        txt_widget.tag_config("CANH_BAO", foreground="#FDE047", font=("Consolas", 10), lmargin2=145)
        txt_widget.tag_config("LOI", foreground="#FDA4AF", font=("Consolas", 10), lmargin2=145)

    def chon_tab(self, ten_tab: str):
        """Chuyển qua lại giữa 3 tab Log / Các lệnh / Error."""
        self._tab_hien_tai = ten_tab
        for p in (self._panel_log, self._panel_commands, self._panel_error):
            p.pack_forget()
        if ten_tab == "log":
            self._panel_log.pack(fill=tk.BOTH, expand=True)
        elif ten_tab == "commands":
            self._panel_commands.pack(fill=tk.BOTH, expand=True)
        elif ten_tab == "error":
            self._panel_error.pack(fill=tk.BOTH, expand=True)

        for key, btn in self._nut_tabs.items():
            mau_chinh, _ = self._mau_tabs[key]
            if key == ten_tab:
                btn.config(bg=_BG_CARD_ALT, fg=mau_chinh, highlightbackground=mau_chinh, highlightthickness=1)
            else:
                btn.config(bg=_BG_HEADER, fg=_TEXT_PHU, highlightthickness=0)

    # ─────────────────────────────────────────────────────
    # HÀM ĐỊNH DẠNG GỌN & ĐẸP CHO LOG + JSON 2 CỘT
    # ─────────────────────────────────────────────────────

    @staticmethod
    def _tom_tat_kv_json(json_str: str, la_phan_hoi: bool = False) -> str:
        """Biến chuỗi JSON thành chuỗi key=value ngắn gọn, dễ đọc bằng mắt."""
        if not json_str:
            return ""
        try:
            obj = json.loads(json_str)
        except Exception:
            return json_str

        if not isinstance(obj, dict):
            return json_str

        if la_phan_hoi:
            tb = obj.get("thong_bao") or ""
            dl = obj.get("du_lieu")
            parts = []
            if tb:
                parts.append(f"\"{tb}\"")
            if isinstance(dl, list):
                if dl and isinstance(dl[-1], str) and dl[-1].startswith("... tổng "):
                    parts.append(f"dữ_liệu=[{dl[-1].replace('... ', '')}]")
                else:
                    parts.append(f"dữ_liệu=[{len(dl)} bản ghi]")
            elif isinstance(dl, dict):
                kv = ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" for k, v in list(dl.items())[:4])
                if len(dl) > 4:
                    kv += ", ..."
                parts.append(f"dữ_liệu={{{kv}}}")
            return " · ".join(parts) if parts else json_str

        dl = obj.get("du_lieu")
        if not isinstance(dl, dict) or not dl:
            return "(không có tham số)"
        kv = ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" for k, v in dl.items())
        return kv if len(kv) <= 130 else kv[:127] + "..."

    @staticmethod
    def _lam_dep_json(json_str: str) -> str:
        if not json_str:
            return "(Đang xử lý...)"
        try:
            return json.dumps(json.loads(json_str), ensure_ascii=False, indent=2)
        except Exception:
            return json_str

    def _dat_noi_dung_soi(self, req_txt: str, res_txt: str, sql_items=None):
        for widget, txt in ((self.vung_chi_tiet_req, req_txt), (self.vung_chi_tiet_res, res_txt)):
            widget.configure(state=tk.NORMAL)
            widget.delete("1.0", tk.END)
            widget.insert(tk.END, txt)
            widget.configure(state=tk.DISABLED)

        if not hasattr(self, "vung_chi_tiet_sql"):
            return
        w_sql = self.vung_chi_tiet_sql
        w_sql.configure(state=tk.NORMAL)
        w_sql.delete("1.0", tk.END)

        if sql_items is None:
            w_sql.insert(tk.END, "Câu lệnh SQL Server thực thi trên MySQL sẽ hiển thị tại đây.", "SQL_EMPTY")
        elif len(sql_items) == 0:
            w_sql.insert(tk.END, "(Lệnh này không truy vấn MySQL — xử lý trên bộ nhớ Server)", "SQL_EMPTY")
        else:
            stt = 0
            for item in sql_items:
                loai = item.get("loai", "SQL")
                ms = item.get("ms", 0)
                if loai == "SQL":
                    stt += 1
                    rows = item.get("rows", -1)
                    rows_txt = f" | rowcount: {rows}" if rows is not None and rows >= 0 else ""
                    w_sql.insert(tk.END, f"[SQL #{stt}] ", "SQL_HDR")
                    w_sql.insert(tk.END, f"({ms} ms{rows_txt})\n", "SQL_META")
                    w_sql.insert(tk.END, f"{item.get('sql', '')}\n\n", "SQL_CODE")
                elif loai == "SQL_ERR":
                    stt += 1
                    w_sql.insert(tk.END, f"[SQL LỖI #{stt}] ", "SQL_ERR")
                    w_sql.insert(tk.END, f"({ms} ms)\n", "SQL_META")
                    w_sql.insert(tk.END, f"{item.get('sql', '')}\n", "SQL_CODE")
                    w_sql.insert(tk.END, f"↳ Lỗi MySQL: {item.get('loi', '')}\n\n", "SQL_ERR")
                elif loai == "COMMIT":
                    w_sql.insert(tk.END, f"[COMMIT] Hoàn tất giao dịch MySQL ({ms} ms)\n\n", "SQL_COMMIT")
                elif loai == "ROLLBACK":
                    w_sql.insert(tk.END, f"[ROLLBACK] Hoàn tác giao dịch MySQL ({ms} ms)\n\n", "SQL_ERR")

        w_sql.configure(state=tk.DISABLED)

    # ─────────────────────────────────────────────────────
    # XỬ LÝ HÀNG ĐỢI & CẬP NHẬT 3 TAB AN TOÀN ĐA LUỒNG
    # ─────────────────────────────────────────────────────

    def _xu_ly_hang_doi_ui(self):
        try:
            if not self.cua_so_goc.winfo_exists():
                return
            while not self._hang_doi_ui.empty():
                tac_vu = self._hang_doi_ui.get_nowait()
                tac_vu()
        except Exception:
            pass
        try:
            if self.cua_so_goc.winfo_exists():
                self.cua_so_goc.after(40, self._xu_ly_hang_doi_ui)
        except Exception:
            pass

    @staticmethod
    def _tach_thong_so_goi(thong_diep: str, loai: str):
        m_th = re.search(r"(Thread-Client-\d+)", thong_diep)
        thread_name = m_th.group(1) if m_th else ""
        so_byte = 0
        ms = 0.0
        m_b = re.search(r"(\d+(?:\.\d+)?)\s*(KB|B)\b", thong_diep)
        if m_b:
            val = float(m_b.group(1))
            so_byte = int(val * 1024) if m_b.group(2) == "KB" else int(val)
        if loai in ("SEND", "CANH_BAO", "LOI") and "[SEND]" in thong_diep:
            m_ms = re.search(r"(\d+(?:\.\d+)?)\s*ms", thong_diep)
            if m_ms:
                ms = float(m_ms.group(1))
        return thread_name, so_byte, ms

    def _cap_nhat_kpi_text(self):
        if self._tong_bytes < 1024:
            dl_txt = f"{self._tong_bytes} B"
        elif self._tong_bytes < 1024 * 1024:
            dl_txt = f"{self._tong_bytes / 1024:.1f} KB"
        else:
            dl_txt = f"{self._tong_bytes / (1024 * 1024):.2f} MB"
        tb_ms = (self._tong_ms / self._so_goi_co_ms) if self._so_goi_co_ms else 0.0
        self.lbl_kpi_goi.config(text=f"{self._tong_goi_tin} gói")
        self.lbl_kpi_perf.config(text=f"{dl_txt} · {tb_ms:.1f} ms · {self._so_canh_bao} cảnh báo · {self._so_loi} lỗi")
        self.lbl_kpi_perf.config(fg=_MAU_ERR if self._so_loi > 0 else (_MAU_WARN if self._so_canh_bao > 0 else "#FDE68A"))

    def _cap_nhat_tieu_de_tab(self):
        so_cmd_hien = len(self.bang_lenh.get_children())
        self._nut_tabs["commands"].config(text=f"CÁC LỆNH ĐÃ XỬ LÝ ({so_cmd_hien})")
        self._nut_tabs["error"].config(text=f"CẢNH BÁO ({self._so_canh_bao}) & LỖI ({self._so_loi})")

    def _du_lieu_lenh_hop_le(self, rec: dict) -> bool:
        if self._an_poll_thong_bao.get() and rec.get("is_poll"):
            return False
        tu_khoa = self._bien_loc_text.get().strip().upper()
        if tu_khoa:
            sql_txt = " ".join(s.get("sql", "") for s in (rec.get("sql_list") or []))
            hop = f"{rec.get('action', '')} {rec.get('client', '')} {rec.get('json_in', '')} {rec.get('process', '')} {sql_txt}".upper()
            return tu_khoa in hop
        return True

    def _lam_moi_bang_lenh(self):
        if not hasattr(self, "bang_lenh") or not self.bang_lenh.winfo_exists():
            return
        for item in self.bang_lenh.get_children():
            self.bang_lenh.delete(item)
        for rec in self._lich_su_lenh:
            rec["iid"] = None
            if self._du_lieu_lenh_hop_le(rec):
                tag = (
                    "cmd_err" if rec.get("is_err")
                    else ("cmd_warn" if rec.get("is_warn") else ("cmd_ok" if rec["json_out"] else "cmd_proc"))
                )
                iid = self.bang_lenh.insert("", tk.END, values=(
                    rec["time"], rec["client"], rec["thread"],
                    rec["action"], rec["process"], rec["result"],
                ), tags=(tag,))
                rec["iid"] = iid
        self._cap_nhat_tieu_de_tab()

    def _khi_chon_lenh(self, _event=None):
        sel = self.bang_lenh.selection()
        if not sel:
            return
        iid = sel[0]
        rec = next((r for r in self._lich_su_lenh if r.get("iid") == iid), None)
        if not rec:
            return
        self._dat_noi_dung_soi(
            self._lam_dep_json(rec["json_in"]),
            self._lam_dep_json(rec["json_out"]),
            rec.get("sql_list"),
        )

    def _chen_dong_console(self, txt_widget: scrolledtext.ScrolledText, moc_gio: str, thong_diep: str, loai: str, them_sep: bool = False):
        txt_widget.configure(state=tk.NORMAL)
        dong_dau, *cac_dong_sau = thong_diep.splitlines()
        txt_widget.insert(tk.END, f"[{moc_gio}] ", "TIME")

        if dong_dau.startswith("[RECV]"):
            m_cl = re.search(r"Từ\s+(\S+)\s+\([^·]+·\s*([^)]+)\)", dong_dau)
            m_act = re.search(r"Action:\s*([A-Z0-9_]+)", dong_dau)
            m_sz = re.search(r"Kích thước:\s*(.+)$", dong_dau)
            action = m_act.group(1) if m_act else "?"
            client_info = f"{m_cl.group(1)} · {m_cl.group(2).strip()}" if m_cl else ""
            sz = m_sz.group(1).strip() if m_sz else ""
            txt_widget.insert(tk.END, " RECV ", "RECV_BADGE")
            txt_widget.insert(tk.END, "  ")
            txt_widget.insert(tk.END, f"{action:<24}", "ACTION")
            txt_widget.insert(tk.END, f" {client_info}  ·  {sz}\n", "META")

            js_line = next((d for d in cac_dong_sau if "Gói JSON nhận:" in d), "")
            js_raw = js_line.split("Gói JSON nhận:", 1)[1].strip() if "Gói JSON nhận:" in js_line else ""
            noi_dung_dep = js_raw if self._hien_json_tho.get() else self._tom_tat_kv_json(js_raw, la_phan_hoi=False)
            if noi_dung_dep:
                txt_widget.insert(tk.END, "↳ Tham số : ", "DETAIL_LBL")
                txt_widget.insert(tk.END, noi_dung_dep + "\n", "DETAIL_VAL")

        elif dong_dau.startswith("[PROCESS]"):
            mo_ta = dong_dau.split("->")[-1].strip()
            txt_widget.insert(tk.END, " PROC ", "PROC_BADGE")
            txt_widget.insert(tk.END, "  ")
            txt_widget.insert(tk.END, mo_ta + "\n", "PROC_TXT")

        elif dong_dau.startswith("[SEND]"):
            phan_kq = dong_dau.split("->", 1)[1].strip() if "->" in dong_dau else dong_dau
            if loai == "LOI":
                txt_widget.insert(tk.END, "  LỖI  ", "ERR_BADGE")
                txt_widget.insert(tk.END, "  ")
                txt_widget.insert(tk.END, phan_kq + "\n", "LOI")
            elif loai == "CANH_BAO":
                txt_widget.insert(tk.END, " CẢNH BÁO ", "WARN_BADGE")
                txt_widget.insert(tk.END, "  ")
                txt_widget.insert(tk.END, phan_kq + "\n", "CANH_BAO")
            else:
                txt_widget.insert(tk.END, " SEND ", "SEND_BADGE")
                txt_widget.insert(tk.END, "  ")
                txt_widget.insert(tk.END, phan_kq + "\n", "SEND_TXT")

            js_line = next((d for d in cac_dong_sau if "Gói JSON trả:" in d), "")
            js_raw = js_line.split("Gói JSON trả:", 1)[1].strip() if "Gói JSON trả:" in js_line else ""
            noi_dung_dep = js_raw if self._hien_json_tho.get() else self._tom_tat_kv_json(js_raw, la_phan_hoi=True)
            if noi_dung_dep:
                txt_widget.insert(tk.END, "↳ Trả về  : ", "DETAIL_LBL")
                txt_widget.insert(tk.END, noi_dung_dep + "\n", "DETAIL_VAL")

        else:
            badge_map = {
                "[DISCONNECT]": (" DISC ", "WARN_BADGE", "CANH_BAO"),
                "[OK]": ("  OK  ", "OK_BADGE", "OK"),
                "[INFO]": (" INFO ", "INFO_BADGE", "INFO"),
                "[LOI]": ("  LỖI  ", "ERR_BADGE", "LOI"),
                "[CANH_BAO]": (" CẢNH BÁO ", "WARN_BADGE", "CANH_BAO"),
            }
            da_gan = False
            for prefix, (nhan_badge, tag_badge, tag_body) in badge_map.items():
                if dong_dau.startswith(prefix):
                    phan_sau = dong_dau[len(prefix):].lstrip()
                    txt_widget.insert(tk.END, nhan_badge, tag_badge)
                    txt_widget.insert(tk.END, "  ")
                    txt_widget.insert(tk.END, phan_sau + "\n", tag_body)
                    da_gan = True
                    break
            if not da_gan:
                txt_widget.insert(tk.END, dong_dau + "\n", loai)
            for d_phu in cac_dong_sau:
                txt_widget.insert(tk.END, f"↳ {d_phu.strip()}\n", "DETAIL_VAL")

        if them_sep:
            txt_widget.insert(tk.END, "─" * 105 + "\n", "SEP")

        so_dong = int(txt_widget.index("end-1c").split(".")[0])
        if so_dong > 1200:
            txt_widget.delete("1.0", f"{so_dong - 900}.0")
        if not self._dang_tam_dung:
            txt_widget.see(tk.END)
        txt_widget.configure(state=tk.DISABLED)

    def _loc_cho_phep_hien_log(self, thong_diep: str, loai: str, thread_name: str, state_poll: set, state_loc: set) -> bool:
        if "[RECV]" in thong_diep:
            if "Action: LAY_THONG_BAO" in thong_diep and thread_name:
                state_poll.add(thread_name)
            elif thread_name in state_poll:
                state_poll.discard(thread_name)

        if self._an_poll_thong_bao.get() and thread_name and thread_name in state_poll:
            if any(tag in thong_diep for tag in ("[RECV]", "[PROCESS]", "[SEND]")):
                if "[SEND]" in thong_diep:
                    state_poll.discard(thread_name)
                return False

        tu_khoa = self._bien_loc_text.get().strip().upper()
        if "[RECV]" in thong_diep and thread_name:
            if tu_khoa and tu_khoa not in thong_diep.upper():
                state_loc.add(thread_name)
            else:
                state_loc.discard(thread_name)

        if tu_khoa and thread_name and thread_name in state_loc:
            if any(tag in thong_diep for tag in ("[RECV]", "[PROCESS]", "[SEND]")):
                if "[SEND]" in thong_diep:
                    state_loc.discard(thread_name)
                return False
        return True

    def _ve_lai_log(self):
        if not hasattr(self, "vung_log") or not self.vung_log.winfo_exists():
            return
        self.vung_log.configure(state=tk.NORMAL)
        self.vung_log.delete("1.0", tk.END)
        self.vung_log.configure(state=tk.DISABLED)
        tmp_poll, tmp_loc = set(), set()
        for moc_gio, thong_diep, loai in self._lich_su_su_kien:
            th, _, _ = self._tach_thong_so_goi(thong_diep, loai)
            if self._loc_cho_phep_hien_log(thong_diep, loai, th, tmp_poll, tmp_loc):
                self._chen_dong_console(self.vung_log, moc_gio, thong_diep, loai, them_sep=("[SEND]" in thong_diep))

    def _cap_nhat_bang_lenh(self, moc_gio: str, thong_diep: str, loai: str, thread_name: str):
        if "[RECV]" in thong_diep:
            m_cl = re.search(r"Từ\s+(\S+)\s+\([^·]+·\s*([^)]+)\)", thong_diep)
            client_txt = f"{m_cl.group(1)} · {m_cl.group(2).strip()}" if m_cl else "?"
            m_act = re.search(r"Action:\s*([A-Z0-9_]+)", thong_diep)
            action = m_act.group(1) if m_act else "KHONG_XAC_DINH"
            m_js = re.search(r"Gói JSON nhận:\s*(.+)", thong_diep)
            json_in = m_js.group(1).strip() if m_js else "{}"
            rec = {
                "iid": None,
                "time": moc_gio,
                "client": client_txt,
                "thread": thread_name or "?",
                "action": action,
                "json_in": json_in,
                "process": "Đang định tuyến...",
                "result": "Đang xử lý...",
                "json_out": "",
                "sql_list": None,
                "is_err": False,
                "is_warn": False,
                "is_poll": (action == "LAY_THONG_BAO"),
            }
            self._lich_su_lenh.append(rec)
            if len(self._lich_su_lenh) > 500:
                cu = self._lich_su_lenh.pop(0)
                if cu.get("iid") and self.bang_lenh.exists(cu["iid"]):
                    self.bang_lenh.delete(cu["iid"])
            if thread_name:
                self._dang_xu_ly_theo_thread[thread_name] = rec
            if self._du_lieu_lenh_hop_le(rec):
                rec["iid"] = self.bang_lenh.insert("", tk.END, values=(
                    rec["time"], rec["client"], rec["thread"],
                    rec["action"], rec["process"], rec["result"],
                ), tags=("cmd_proc",))
                if not self._dang_tam_dung:
                    self.bang_lenh.see(rec["iid"])
                self._cap_nhat_tieu_de_tab()

        elif "[PROCESS]" in thong_diep and thread_name in self._dang_xu_ly_theo_thread:
            rec = self._dang_xu_ly_theo_thread[thread_name]
            rec["process"] = thong_diep.split("->")[-1].strip()
            if rec.get("iid") and self.bang_lenh.exists(rec["iid"]):
                self.bang_lenh.item(rec["iid"], values=(
                    rec["time"], rec["client"], rec["thread"],
                    rec["action"], rec["process"], rec["result"],
                ))

        elif "[SQL_TRACE]" in thong_diep and thread_name in self._dang_xu_ly_theo_thread:
            rec = self._dang_xu_ly_theo_thread[thread_name]
            raw_sql = thong_diep.split("->", 1)[1].strip() if "->" in thong_diep else "[]"
            try:
                ds_sql = json.loads(raw_sql)
            except Exception:
                ds_sql = []
            rec["sql_list"] = ds_sql
            so_sql = sum(1 for s in ds_sql if s.get("loai") in ("SQL", "SQL_ERR"))
            tong_ms_sql = sum(float(s.get("ms") or 0.0) for s in ds_sql)
            if so_sql > 0:
                rec["process"] = f"{so_sql} câu SQL ({tong_ms_sql:.1f} ms) · {rec['process']}"
            cac_loi_sql = [s for s in ds_sql if s.get("loai") == "SQL_ERR"]
            if cac_loi_sql:
                self._so_loi += len(cac_loi_sql)
                self._cap_nhat_kpi_text()
                for s_err in cac_loi_sql:
                    self._chen_dong_console(
                        self.vung_error,
                        moc_gio,
                        f"[LOI] Lỗi truy vấn MySQL khi xử lý {rec['action']} ({rec['client']}): {s_err.get('loi', '')}\n"
                        f"SQL: {s_err.get('sql', '')}",
                        "LOI",
                        them_sep=True,
                    )
                self._cap_nhat_tieu_de_tab()
            if rec.get("iid") and self.bang_lenh.exists(rec["iid"]):
                self.bang_lenh.item(rec["iid"], values=(
                    rec["time"], rec["client"], rec["thread"],
                    rec["action"], rec["process"], rec["result"],
                ))
                if self.bang_lenh.selection() == (rec["iid"],):
                    self._dat_noi_dung_soi(
                        self._lam_dep_json(rec["json_in"]),
                        self._lam_dep_json(rec["json_out"]),
                        rec.get("sql_list"),
                    )

        elif "[SEND]" in thong_diep and thread_name in self._dang_xu_ly_theo_thread:
            rec = self._dang_xu_ly_theo_thread.pop(thread_name)
            dong1 = thong_diep.splitlines()[0]
            phan_kq = dong1.split("->", 1)[1].strip() if "->" in dong1 else dong1
            m_js = re.search(r"Gói JSON trả:\s*(.+)", thong_diep)
            rec["result"] = phan_kq
            rec["json_out"] = m_js.group(1).strip() if m_js else ""
            rec["is_err"] = (loai == "LOI")
            rec["is_warn"] = (loai == "CANH_BAO")
            row_tag = "cmd_err" if rec["is_err"] else ("cmd_warn" if rec["is_warn"] else "cmd_ok")
            if rec.get("iid") and self.bang_lenh.exists(rec["iid"]):
                self.bang_lenh.item(
                    rec["iid"],
                    values=(rec["time"], rec["client"], rec["thread"], rec["action"], rec["process"], rec["result"]),
                    tags=(row_tag,),
                )
                if self.bang_lenh.selection() == (rec["iid"],):
                    self._dat_noi_dung_soi(
                        self._lam_dep_json(rec["json_in"]),
                        self._lam_dep_json(rec["json_out"]),
                        rec.get("sql_list"),
                    )
            m_ma = re.search(r"\bMã\s+(\d+)\b", rec["result"])
            ma_so = int(m_ma.group(1)) if m_ma else 0
            canh_bao_bao_mat = rec["is_warn"] and ma_so in (401, 403)
            if rec["is_err"] or canh_bao_bao_mat:
                if rec["is_err"]:
                    self._so_loi += 1
                    loai_tab, prefix_err = "LOI", "[LOI] Lỗi hệ thống (5xx)"
                else:
                    self._so_canh_bao += 1
                    loai_tab, prefix_err = "CANH_BAO", f"[CANH_BAO] Cảnh báo xác thực / phân quyền (Mã {ma_so})"
                self._cap_nhat_kpi_text()
                self._chen_dong_console(
                    self.vung_error,
                    moc_gio,
                    f"{prefix_err} lệnh {rec['action']} ({rec['client']}) — {rec['result']}\n"
                    f"JSON nhận: {self._tom_tat_kv_json(rec['json_in'], False)} | "
                    f"Phản hồi: {self._tom_tat_kv_json(rec['json_out'], True)}",
                    loai_tab,
                    them_sep=True,
                )
                self._cap_nhat_tieu_de_tab()

    def ghi_log(self, thong_diep: str, loai: str = "INFO"):
        """Ghi log gói tin vào cả 3 Tab (Log / Các lệnh / Error) an toàn đa luồng."""
        from datetime import datetime
        moc_gio = datetime.now().strftime("%H:%M:%S")
        thread_name, so_byte, ms = self._tach_thong_so_goi(thong_diep, loai)

        def _cap_nhat():
            if not self.vung_log.winfo_exists():
                return

            if loai == "SQL" or "[SQL_TRACE]" in thong_diep:
                self._cap_nhat_bang_lenh(moc_gio, thong_diep, loai, thread_name)
                return

            self._lich_su_su_kien.append((moc_gio, thong_diep, loai))
            if len(self._lich_su_su_kien) > 800:
                self._lich_su_su_kien.pop(0)

            if loai == "RECV" and "[RECV]" in thong_diep:
                self._tong_goi_tin += 1
                self._tong_bytes += so_byte
                self._cap_nhat_kpi_text()
            elif "[SEND]" in thong_diep:
                self._tong_bytes += so_byte
                if ms > 0:
                    self._tong_ms += ms
                    self._so_goi_co_ms += 1
                self._cap_nhat_kpi_text()

            if any(tag in thong_diep for tag in ("[RECV]", "[PROCESS]", "[SEND]")):
                self._cap_nhat_bang_lenh(moc_gio, thong_diep, loai, thread_name)

            if "[SEND]" not in thong_diep and loai in ("LOI", "CANH_BAO"):
                if loai == "LOI":
                    self._so_loi += 1
                else:
                    self._so_canh_bao += 1
                self._cap_nhat_kpi_text()
                self._chen_dong_console(self.vung_error, moc_gio, thong_diep, loai, them_sep=True)
                self._cap_nhat_tieu_de_tab()

            if self._loc_cho_phep_hien_log(thong_diep, loai, thread_name, self._thread_dang_an, self._thread_an_loc):
                self._chen_dong_console(self.vung_log, moc_gio, thong_diep, loai, them_sep=("[SEND]" in thong_diep))

        self._hang_doi_ui.put(_cap_nhat)

    def cap_nhat_trang_thai_server(self, dang_chay: bool):
        def _cap_nhat():
            if dang_chay:
                self.nhan_trang_thai_server.config(text="●  SERVER: ĐANG CHẠY", fg="#6EE7B7", bg="#064E3B")
                self.nut_bat_server.config(state=tk.DISABLED, bg="#1E293B", fg="#64748B")
                self.nut_tat_server.config(state=tk.NORMAL, bg="#E11D48", fg="#FFFFFF")
            else:
                self.nhan_trang_thai_server.config(text="●  SERVER: ĐÃ TẮT", fg="#FDA4AF", bg="#3F1D2B")
                self.nut_bat_server.config(state=tk.NORMAL, bg="#10B981", fg="#052E16")
                self.nut_tat_server.config(state=tk.DISABLED, bg="#1E293B", fg="#64748B")
        self._hang_doi_ui.put(_cap_nhat)

    def cap_nhat_danh_sach_client(self, danh_sach: list[dict]):
        ban_sao = list(danh_sach)

        def _cap_nhat():
            for item in self.bang_client.get_children():
                self.bang_client.delete(item)
            for client in ban_sao:
                self.bang_client.insert("", tk.END, values=(
                    client.get("ip", "?"),
                    client.get("cong", "?"),
                    client.get("tai_khoan", "Chưa đăng nhập"),
                    client.get("trang_thai", "?"),
                    client.get("ten_thread", "?"),
                ))
            so = len(ban_sao)
            self.nhan_so_client.config(text=f"{so} kết nối")
            self.lbl_kpi_client.config(text=f"{so} kết nối")
        self._hang_doi_ui.put(_cap_nhat)

    # ─────────────────────────────────────────────────────
    # SỰ KIỆN NÚT ĐIỀU KHIỂN
    # ─────────────────────────────────────────────────────

    def _nhan_nut_bat_server(self):
        if self._ham_bat_server:
            self._ham_bat_server()

    def _nhan_nut_tat_server(self):
        xac_nhan = messagebox.askyesno(
            "Xác nhận tắt Server",
            "Tắt Server sẽ ngắt toàn bộ kết nối đang hoạt động.\nBạn có chắc chắn không?",
        )
        if xac_nhan and self._ham_tat_server:
            self._ham_tat_server()

    def _doi_tam_dung(self):
        self._dang_tam_dung = not self._dang_tam_dung
        if self._dang_tam_dung:
            self.nut_tam_dung.config(text="▶  Tiếp tục cuộn", bg="#4338CA", fg="#FFFFFF")
        else:
            self.nut_tam_dung.config(text="⏸  Tạm dừng cuộn", bg=_BG_CARD_ALT, fg=_TEXT_CHINH)

    def _xoa_log(self):
        for w in (self.vung_log, self.vung_error):
            w.configure(state=tk.NORMAL)
            w.delete("1.0", tk.END)
            w.configure(state=tk.DISABLED)
        self._lich_su_lenh.clear()
        self._lich_su_su_kien.clear()
        self._dang_xu_ly_theo_thread.clear()
        for item in self.bang_lenh.get_children():
            self.bang_lenh.delete(item)
        self._dat_noi_dung_soi(
            "Nhấp vào một dòng lệnh ở bảng trên để xem JSON gửi lên.",
            "Kết quả JSON Server trả về sẽ hiển thị tại đây.",
            None,
        )
        self._so_loi = 0
        self._so_canh_bao = 0
        self._cap_nhat_kpi_text()
        self._cap_nhat_tieu_de_tab()

    def _tao_noi_dung_xuat_log(self) -> str:
        """Tổng hợp toàn bộ Log gói tin, Lệnh + SQL MySQL và Lỗi thành văn bản .txt."""
        lines = [
            "=" * 78,
            f"NHẬT KÝ HOẠT ĐỘNG SERVER MONITOR — {TEN_UNG_DUNG} v{PHIEN_BAN}",
            f"Thời điểm xuất : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Cổng TCP Server: {SERVER_HOST}:{SERVER_PORT}",
            f"Thống kê phiên : {self.lbl_kpi_goi.cget('text')} | {self.lbl_kpi_perf.cget('text')}",
            "=" * 78,
            "",
            "[PHẦN 1] NHẬT KÝ GÓI TIN TCP/IP THEO THỜI GIAN THỰC",
            "-" * 78,
        ]
        if not self._lich_su_su_kien:
            lines.append("(Chưa có sự kiện nào)")
        else:
            for moc_gio, thong_diep, loai in self._lich_su_su_kien:
                lines.append(f"[{moc_gio}] [{loai}] {thong_diep}")

        lines.extend([
            "",
            "[PHẦN 2] CHI TIẾT CÁC LỆNH ĐÃ XỬ LÝ & CÂU LỆNH SQL MYSQL",
            "-" * 78,
        ])
        if not self._lich_su_lenh:
            lines.append("(Chưa có lệnh nào)")
        else:
            for idx, rec in enumerate(self._lich_su_lenh, 1):
                lines.append(
                    f"#{idx} [{rec.get('time', '')}] {rec.get('action', '')} | "
                    f"Client: {rec.get('client', '')} | {rec.get('thread', '')}"
                )
                lines.append(f"  - Xử lý MySQL : {rec.get('process', '')}")
                lines.append(f"  - Kết quả     : {rec.get('result', '')}")
                lines.append(f"  - Request JSON: {rec.get('json_in', '')}")
                sql_list = rec.get("sql_list") or []
                if sql_list:
                    lines.append("  - Câu lệnh SQL thực thi:")
                    stt_sql = 0
                    for s in sql_list:
                        loai_s = s.get("loai", "SQL")
                        ms_s = s.get("ms", 0)
                        if loai_s == "SQL":
                            stt_sql += 1
                            rows = s.get("rows", -1)
                            r_txt = f" | rowcount: {rows}" if rows is not None and rows >= 0 else ""
                            lines.append(f"      [SQL #{stt_sql}] ({ms_s} ms{r_txt}) {s.get('sql', '')}")
                        elif loai_s == "SQL_ERR":
                            stt_sql += 1
                            lines.append(f"      [SQL LỖI #{stt_sql}] ({ms_s} ms) {s.get('sql', '')} -> {s.get('loi', '')}")
                        else:
                            lines.append(f"      [{loai_s}] ({ms_s} ms)")
                lines.append(f"  - Response JSON: {rec.get('json_out', '')}")
                lines.append("")

        lines.extend([
            "[PHẦN 3] CẢNH BÁO & LỖI (ERROR)",
            "-" * 78,
        ])
        err_txt = self.vung_error.get("1.0", tk.END).strip()
        lines.append(err_txt if err_txt else "(Không có cảnh báo hoặc lỗi nào)")
        lines.append("")
        return "\n".join(lines)

    def _xuat_log_txt(self):
        if not self._lich_su_su_kien and not self._lich_su_lenh:
            messagebox.showinfo("Chưa có dữ liệu", "Hiện chưa có nhật ký hoặc lệnh nào để xuất.")
            return

        thu_muc_mac_dinh = os.path.normpath(
            os.path.join(os.path.dirname(__file__), "..", "logs")
        )
        try:
            os.makedirs(thu_muc_mac_dinh, exist_ok=True)
        except OSError:
            thu_muc_mac_dinh = os.path.expanduser("~")

        ten_mac_dinh = f"server_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        duong_dan = filedialog.asksaveasfilename(
            parent=self.cua_so_goc,
            title="Lưu nhật ký Server ra tệp .txt",
            initialdir=thu_muc_mac_dinh,
            initialfile=ten_mac_dinh,
            defaultextension=".txt",
            filetypes=[("Text log (*.txt)", "*.txt"), ("Log file (*.log)", "*.log"), ("All files", "*.*")],
        )
        if not duong_dan:
            return
        try:
            noi_dung = self._tao_noi_dung_xuat_log()
            with open(duong_dan, "w", encoding="utf-8") as f:
                f.write(noi_dung)
            messagebox.showinfo("Xuất Log thành công", f"Đã lưu nhật ký Server tại:\n{duong_dan}")
        except OSError as loi:
            messagebox.showerror("Không thể xuất Log", f"Lỗi ghi tệp:\n{loi}")

    def dat_callback_bat(self, ham: callable):
        self._ham_bat_server = ham

    def dat_callback_tat(self, ham: callable):
        self._ham_tat_server = ham
