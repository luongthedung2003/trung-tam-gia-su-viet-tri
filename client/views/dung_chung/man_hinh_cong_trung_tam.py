# =============================================================================
# CLIENT VIEW: CỔNG THÔNG TIN TRUNG TÂM - MAN_HINH_CONG_TRUNG_TAM.PY
# Mô tả: Giao diện công khai về Trung tâm Gia Sư Việt Trì:
#   - Tab 1: Giới thiệu Trung tâm, Bảng học phí theo Khối & Lớp học đang Tuyển sinh
#            (hỗ trợ lọc + nút "Đăng ký học" trực tiếp trên từng hàng lớp)
#   - Tab 2: Phụ huynh Gửi nhu cầu học trực tuyến (tạo/tái dùng PH + Nhu cầu + TB CSKH)
#   - Tab 3: Tuyển dụng Gia sư & Nộp hồ sơ ứng tuyển (đính kèm CV/Bằng cấp + TB QLGS)
# Hỗ trợ chạy trước đăng nhập (từ ManHinhDangNhap) hoặc nhúng cho Phụ huynh nội bộ.
# =============================================================================

import base64
import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.cong_thong_tin_controller import CongThongTinController
from client.models.phien_dang_nhap import PhienDangNhap
from client.utils import giao_dien as GD
from client.utils.bang_hanh_dong import BangCoHanhDong
from client.utils.bieu_tuong import lay_icon


def _dinh_dang_tien(gia_tri) -> str:
    try:
        return f"{int(round(float(gia_tri or 0))):,}đ"
    except (TypeError, ValueError):
        return "0đ"


class ManHinhCongTrungTam:
    """Cổng thông tin Trung tâm — Tuyển sinh, Gửi nhu cầu học & Ứng tuyển gia sư."""

    HINH_THUC_HOC = [
        ("tai_trung_tam", "Tại Trung Tâm (Lớp nhóm)"),
        ("1_kem_1", "1 Kèm 1 (Tại nhà / Trung tâm)"),
        ("online", "Học Online"),
    ]
    TRINH_DO_GS = [
        ("sinh_vien", "Sinh viên Sư phạm / Top ĐH"),
        ("cu_nhan_su_pham", "Cử nhân Sư phạm / Đại học"),
        ("thac_si", "Thạc sĩ / Nghiên cứu sinh"),
        ("giao_vien_truong", "Giáo viên đứng lớp"),
    ]
    LOAI_MINH_CHUNG = [
        ("bang_cap", "CV / Bằng tốt nghiệp"),
        ("chung_chi_chuyen_mon", "Chứng chỉ chuyên môn / IELTS"),
        ("cccd", "Căn cước công dân"),
        ("bo_sung_ho_so", "Hồ sơ khác"),
    ]

    def __init__(self, khung_cha, ket_noi, ham_quay_lai_dn: callable = None,
                 tab_mac_dinh: int = 0, che_do_noi_bo: bool = False):
        self._khung_cha = khung_cha
        self._ket_noi = ket_noi
        self._controller = CongThongTinController(ket_noi)
        self._ham_quay_lai_dn = ham_quay_lai_dn
        self._tab_mac_dinh = tab_mac_dinh
        self._che_do_noi_bo = che_do_noi_bo

        self._du_lieu_tt = {}
        self._ds_mon = []
        self._ds_khoi = []
        self._ds_lop = []
        self._ds_lop_hien_thi = []
        self._lop_quan_tam = None
        self._tep_cv_duoc_chon = None  # {"ten_tep": str, "b64": str, "size": int}

        self._xay_dung_giao_dien()
        self.tai_du_lieu()

    def _xay_dung_giao_dien(self):
        if isinstance(self._khung_cha, tk.Tk):
            self._khung_cha.title("Cổng Thông Tin Tuyển Sinh & Tuyển Dụng — Trung Tâm Gia Sư Việt Trì")
        else:
            for w in self._khung_cha.winfo_children():
                if getattr(w, "_la_cong_tt", False):
                    w.destroy()

        self._khung_chinh = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        self._khung_chinh._la_cong_tt = True
        self._khung_chinh.pack(fill=tk.BOTH, expand=True)

        # ── 1. HEADER BAR ──
        if not self._che_do_noi_bo:
            header = tk.Frame(self._khung_chinh, bg=GD.MAU_TIM_CHINH, height=62)
            header.pack(fill=tk.X)
            header.pack_propagate(False)

            trai = tk.Frame(header, bg=GD.MAU_TIM_CHINH)
            trai.pack(side=tk.LEFT, padx=22, pady=10)
            tk.Label(
                trai,
                text="TRUNG TÂM GIA SƯ VIỆT TRÌ — CỔNG TUYỂN SINH & TUYỂN DỤNG",
                font=(GD.FONT_CHINH, 13, "bold"),
                fg=GD.MAU_CHU_TRANG, bg=GD.MAU_TIM_CHINH,
            ).pack(anchor=tk.W)
            tk.Label(
                trai,
                text="Xem lớp mở tuyển sinh · Gửi nhu cầu học trực tuyến · Nộp hồ sơ ứng tuyển gia sư",
                font=(GD.FONT_CHINH, 9),
                fg="#DDD6FE", bg=GD.MAU_TIM_CHINH,
            ).pack(anchor=tk.W)

            phai = tk.Frame(header, bg=GD.MAU_TIM_CHINH)
            phai.pack(side=tk.RIGHT, padx=22)
            GD.tao_nut(
                phai, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
                mau_nen="#6D28D9", mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=6,
            ).pack(side=tk.LEFT, padx=(0, 8))
            if self._ham_quay_lai_dn:
                GD.tao_nut(
                    phai, text="Đăng nhập hệ thống", icon="lock",
                    command=lambda: self._quay_lai_dang_nhap(""),
                    mau_nen="#FFFFFF", mau_chu=GD.MAU_TIM_CHINH, font_size=9, padx=14, pady=6,
                ).pack(side=tk.LEFT)

        noi_dung = tk.Frame(self._khung_chinh, bg=GD.MAU_NEN, padx=18 if not self._che_do_noi_bo else 0,
                            pady=14 if not self._che_do_noi_bo else 0)
        noi_dung.pack(fill=tk.BOTH, expand=True)

        # ── 2. HERO + 4 THẺ THỐNG KÊ NHANH ──
        hero = tk.Frame(noi_dung, bg=GD.MAU_CARD, padx=18, pady=12,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        hero.pack(fill=tk.X, pady=(0, 10))

        hero_trai = tk.Frame(hero, bg=GD.MAU_CARD)
        hero_trai.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.lbl_ten_tt = tk.Label(
            hero_trai, text="Trung Tâm Gia Sư Việt Trì",
            font=(GD.FONT_CHINH, 14, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD,
        )
        self.lbl_ten_tt.pack(anchor=tk.W)
        self.lbl_khau_hieu = tk.Label(
            hero_trai, text="Đang tải thông tin trung tâm...",
            font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, wraplength=640, justify=tk.LEFT,
        )
        self.lbl_khau_hieu.pack(anchor=tk.W, pady=(2, 4))
        self.lbl_lien_he = tk.Label(
            hero_trai, text="", font=(GD.FONT_CHINH, 9, "bold"),
            fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD,
        )
        self.lbl_lien_he.pack(anchor=tk.W)

        hero_phai = tk.Frame(hero, bg=GD.MAU_CARD)
        hero_phai.pack(side=tk.RIGHT, padx=(12, 0))
        self._o_thong_ke = {}
        for idx, (k, nhan, bg, fg) in enumerate([
            ("so_lop_tuyen_sinh", "Lớp đang mở", "#EDE9FE", GD.MAU_TIM_CHINH),
            ("so_mon", "Môn học", "#E0F2FE", "#0369A1"),
            ("so_gia_su", "Gia sư", "#DCFCE7", GD.MAU_XANH_LA),
            ("so_hoc_vien", "Học viên", "#FEF3C7", GD.MAU_CAM),
        ]):
            the = tk.Frame(hero_phai, bg=bg, padx=14, pady=8,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
            the.grid(row=0, column=idx, padx=(6 if idx else 0, 0))
            so = tk.Label(the, text="...", font=(GD.FONT_CHINH, 15, "bold"), fg=fg, bg=bg)
            so.pack()
            tk.Label(the, text=nhan, font=(GD.FONT_CHINH, 8, "bold"), fg=GD.MAU_CHU_CHINH, bg=bg).pack()
            self._o_thong_ke[k] = so

        # ── 3. NOTEBOOK 3 TAB CHỨC NĂNG ──
        self.notebook = ttk.Notebook(noi_dung)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.tab_tuyen_sinh = tk.Frame(self.notebook, bg=GD.MAU_NEN, padx=2, pady=8)
        self.tab_gui_nhu_cau = tk.Frame(self.notebook, bg=GD.MAU_NEN, padx=2, pady=8)
        self.tab_ung_tuyen = tk.Frame(self.notebook, bg=GD.MAU_NEN, padx=2, pady=8)
        self.tab_tra_cuu = tk.Frame(self.notebook, bg=GD.MAU_NEN, padx=2, pady=8)

        self.notebook.add(self.tab_tuyen_sinh, text="  Giới thiệu & Lớp Tuyển Sinh  ")
        self.notebook.add(self.tab_gui_nhu_cau, text="  Phụ huynh Gửi Nhu Cầu Học  ")
        if not self._che_do_noi_bo:
            self.notebook.add(self.tab_ung_tuyen, text="  Tuyển Dụng & Ứng Tuyển Gia Sư  ")
        self.notebook.add(self.tab_tra_cuu, text="  Tra cứu Hồ sơ & Lịch Hẹn  ")

        self._xay_dung_tab_tuyen_sinh()
        self._xay_dung_tab_gui_nhu_cau()
        if not self._che_do_noi_bo:
            self._xay_dung_tab_ung_tuyen()
        self._xay_dung_tab_tra_cuu()

        if 0 <= self._tab_mac_dinh < len(self.notebook.tabs()):
            self.notebook.select(self._tab_mac_dinh)

    # =========================================================================
    # TAB 1: GIỚI THIỆU, BẢNG HỌC PHÍ & DANH SÁCH LỚP TUYỂN SINH
    # =========================================================================
    def _xay_dung_tab_tuyen_sinh(self):
        self._cuon_ts = GD.tao_khung_cuon(self.tab_tuyen_sinh, bg=GD.MAU_NEN, padx=2, pady=2)
        self._cuon_ts.pack(fill=tk.BOTH, expand=True)
        nd_ts = self._cuon_ts.noi_dung

        khung_tren = tk.Frame(nd_ts, bg=GD.MAU_NEN)
        khung_tren.pack(fill=tk.X, pady=(0, 8))
        khung_tren.grid_columnconfigure(0, weight=3, uniform="tt_top")
        khung_tren.grid_columnconfigure(1, weight=2, uniform="tt_top")

        # Card trái: Bảng học phí theo khối
        card_hp = tk.Frame(khung_tren, bg=GD.MAU_CARD, padx=14, pady=10,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_hp.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        hang_td = tk.Frame(card_hp, bg=GD.MAU_CARD)
        hang_td.pack(fill=tk.X, pady=(0, 6))
        tk.Label(hang_td, text="Khối lớp & Học phí chuẩn/buổi", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT)
        GD.tao_nut(
            hang_td, text="Gửi nhu cầu học riêng", icon="plus_circle",
            command=lambda: self._chuyen_sang_gui_nhu_cau(None),
            mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=8, padx=10, pady=4,
        ).pack(side=tk.RIGHT)

        self.tree_khoi = ttk.Treeview(
            card_hp, columns=("ma_khoi", "ten_khoi", "cap_hoc", "don_gia"),
            show="headings", height=4,
        )
        for col, text, w, anc in [
            ("ma_khoi", "Mã khối", 85, tk.CENTER),
            ("ten_khoi", "Khối / Cấp độ", 210, tk.W),
            ("cap_hoc", "Bậc học", 90, tk.CENTER),
            ("don_gia", "Học phí / buổi", 115, tk.E),
        ]:
            self.tree_khoi.heading(col, text=text)
            self.tree_khoi.column(col, width=w, anchor=anc)
        self.tree_khoi.pack(fill=tk.BOTH, expand=True)

        # Card phải: Môn đào tạo & thông tin tuyển sinh
        card_mon = tk.Frame(khung_tren, bg=GD.MAU_CARD, padx=14, pady=10,
                            highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_mon.grid(row=0, column=1, sticky="nsew")
        tk.Label(card_mon, text="Môn đào tạo & Phương thức học", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        self.lbl_mo_ta_ts = tk.Label(
            card_mon, text="Đang tải chương trình đào tạo...",
            font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD, wraplength=420, justify=tk.LEFT,
        )
        self.lbl_mo_ta_ts.pack(anchor=tk.W, pady=(0, 6))
        self.lbl_ds_mon = tk.Label(
            card_mon, text="", font=(GD.FONT_CHINH, 9, "bold"),
            fg="#1D4ED8", bg="#EFF6FF", padx=10, pady=8, wraplength=410, justify=tk.LEFT,
        )
        self.lbl_ds_mon.pack(fill=tk.X, expand=True)

        # Card dưới: Danh sách lớp học đang tuyển sinh (có nút Đăng ký học trong từng hàng)
        card_lop = tk.Frame(nd_ts, bg=GD.MAU_CARD, padx=14, pady=10,
                            highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_lop.pack(fill=tk.BOTH, expand=True)

        loc_bar = tk.Frame(card_lop, bg=GD.MAU_CARD)
        loc_bar.pack(fill=tk.X, pady=(0, 8))
        tk.Label(loc_bar, text="Danh sách Lớp đang Tuyển sinh", font=(GD.FONT_CHINH, 11, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 12))
        tk.Label(loc_bar, text="Môn:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
        self.cb_loc_mon = ttk.Combobox(loc_bar, values=["Tất cả"], state="readonly", width=16)
        self.cb_loc_mon.set("Tất cả")
        self.cb_loc_mon.pack(side=tk.LEFT, padx=(4, 10))
        self.cb_loc_mon.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_bo_loc_lop())

        tk.Label(loc_bar, text="Khối:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
        self.cb_loc_khoi = ttk.Combobox(loc_bar, values=["Tất cả"], state="readonly", width=20)
        self.cb_loc_khoi.set("Tất cả")
        self.cb_loc_khoi.pack(side=tk.LEFT, padx=(4, 10))
        self.cb_loc_khoi.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_bo_loc_lop())

        self.o_tim_lop = ttk.Entry(loc_bar, width=20)
        self.o_tim_lop.pack(side=tk.LEFT, padx=(0, 8))
        self.o_tim_lop.bind("<KeyRelease>", lambda _e: self._ap_dung_bo_loc_lop())

        self.lbl_dem_lop = tk.Label(loc_bar, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                    fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.lbl_dem_lop.pack(side=tk.RIGHT)

        self.bang_lop = BangCoHanhDong(
            card_lop,
            cot_cau_hinh=[
                {"ten": "Mã lớp", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
                {"ten": "Tên lớp học", "weight": 2, "minsize": 195, "anchor": tk.W},
                {"ten": "Môn / Khối", "weight": 1, "minsize": 135, "anchor": tk.W},
                {"ten": "Lịch học dự kiến", "weight": 2, "minsize": 190, "anchor": tk.W},
                {"ten": "Gia sư", "weight": 1, "minsize": 120, "anchor": tk.W},
                {"ten": "Sĩ số", "weight": 0, "minsize": 95, "anchor": tk.CENTER},
                {"ten": "Học phí/buổi", "weight": 0, "minsize": 100, "anchor": tk.E},
                {"ten": "Trạng thái", "weight": 1, "minsize": 120, "anchor": tk.CENTER},
            ],
            cac_nut=[
                {
                    "text": "Đăng ký học",
                    "icon": "plus_circle",
                    "mau_nen": "#DCFCE7",
                    "mau_chu": "#047857",
                    "on_click": lambda _i, lop: self._chuyen_sang_gui_nhu_cau(lop),
                },
            ],
            on_bam_nut=lambda _i, lop: self._chuyen_sang_gui_nhu_cau(lop),
            rong_thao_tac=130,
        )
        self.bang_lop.pack(fill=tk.BOTH, expand=True)

    # =========================================================================
    # TAB 2: PHỤ HUYNH GỬI NHU CẦU HỌC TRỰC TUYẾN
    # =========================================================================
    def _xay_dung_tab_gui_nhu_cau(self):
        self._cuon_nc = GD.tao_khung_cuon(self.tab_gui_nhu_cau, bg=GD.MAU_NEN, padx=2, pady=2)
        self._cuon_nc.pack(fill=tk.BOTH, expand=True)
        card = tk.Frame(self._cuon_nc.noi_dung, bg=GD.MAU_CARD, padx=22, pady=16,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)

        dau = tk.Frame(card, bg=GD.MAU_CARD)
        dau.pack(fill=tk.X, pady=(0, 8))
        tk.Label(dau, text="Phiếu Gửi Nhu Cầu Học & Đăng Ký Tư Vấn",
                 font=(GD.FONT_CHINH, 12, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT)
        tk.Label(dau, text="Bộ phận CSKH sẽ liên hệ tư vấn & xếp lớp phù hợp ngay sau khi nhận phiếu",
                 font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.RIGHT)

        # Banner thông báo khi phụ huynh bấm "Đăng ký học" từ 1 lớp tuyển sinh cụ thể
        self.banner_lop_qt = tk.Frame(card, bg="#EDE9FE", padx=12, pady=8,
                                      highlightbackground="#C4B5FD", highlightthickness=1)
        self.lbl_lop_qt = tk.Label(self.banner_lop_qt, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                   fg=GD.MAU_TIM_CHINH, bg="#EDE9FE")
        self.lbl_lop_qt.pack(side=tk.LEFT)
        GD.tao_nut(
            self.banner_lop_qt, text="Bỏ chọn lớp này", icon="close",
            command=lambda: self._dat_lop_quan_tam(None),
            mau_nen="#FFFFFF", mau_chu=GD.MAU_CHU_CHINH, font_size=8, padx=8, pady=3,
        ).pack(side=tk.RIGHT)

        self.khung_luoi_nc = tk.Frame(card, bg=GD.MAU_CARD)
        self.khung_luoi_nc.pack(fill=tk.BOTH, expand=True, pady=(6, 10))
        luoi = self.khung_luoi_nc
        luoi.grid_columnconfigure(0, weight=1, uniform="nc_col")
        luoi.grid_columnconfigure(1, weight=1, uniform="nc_col")

        cot_trai = tk.Frame(luoi, bg="#F8FAFC", padx=16, pady=12,
                            highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cot_trai.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(cot_trai, text="1. Thông tin Phụ huynh liên hệ", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W, pady=(0, 8))

        self.nc_entries = {}
        for nhan, khoa, goi_y in [
            ("Họ và tên phụ huynh (*)", "ho_ten_phu_huynh", ""),
            ("Số điện thoại liên hệ (*)", "so_dien_thoai", "VD: 0912345678"),
            ("Email (không bắt buộc)", "email", "VD: phuhuynh@gmail.com"),
            ("Địa chỉ (Phường/Xã, Việt Trì)", "dia_chi", ""),
        ]:
            tk.Label(cot_trai, text=nhan, font=(GD.FONT_CHINH, 9, "bold"),
                     fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
            e = ttk.Entry(cot_trai)
            e.pack(fill=tk.X, pady=(2, 8))
            if goi_y:
                tk.Label(cot_trai, text=goi_y, font=(GD.FONT_CHINH, 8),
                         fg=GD.MAU_CHU_PHU, bg="#F8FAFC").pack(anchor=tk.W, pady=(0, 4))
            self.nc_entries[khoa] = e

        # Điền sẵn nếu là Phụ huynh đã đăng nhập trong hệ thống
        phien = PhienDangNhap.lay_the_hien()
        if self._che_do_noi_bo and phien.da_dang_nhap and phien.vai_tro == "phu_huynh":
            if phien.ho_ten:
                self.nc_entries["ho_ten_phu_huynh"].insert(0, phien.ho_ten)

        cot_phai = tk.Frame(luoi, bg="#F8FAFC", padx=16, pady=12,
                            highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cot_phai.grid(row=0, column=1, sticky="nsew")
        tk.Label(cot_phai, text="2. Nhu cầu học của Học viên", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W, pady=(0, 8))

        tk.Label(cot_phai, text="Họ và tên Học viên (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        e_hv = ttk.Entry(cot_phai)
        e_hv.pack(fill=tk.X, pady=(2, 8))
        self.nc_entries["ten_hoc_vien_du_tuyen"] = e_hv

        hang_km = tk.Frame(cot_phai, bg="#F8FAFC")
        hang_km.pack(fill=tk.X, pady=(0, 8))
        hang_km.grid_columnconfigure(0, weight=1, uniform="km")
        hang_km.grid_columnconfigure(1, weight=1, uniform="km")

        c_k = tk.Frame(hang_km, bg="#F8FAFC")
        c_k.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        tk.Label(c_k, text="Khối / Cấp độ (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        self.cb_nc_khoi = ttk.Combobox(c_k, state="readonly")
        self.cb_nc_khoi.pack(fill=tk.X, pady=(2, 0))
        self.cb_nc_khoi.bind("<<ComboboxSelected>>", lambda _e: self._cap_nhat_hoc_phi_goi_y())

        c_m = tk.Frame(hang_km, bg="#F8FAFC")
        c_m.grid(row=0, column=1, sticky="ew")
        tk.Label(c_m, text="Môn học (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        self.cb_nc_mon = ttk.Combobox(c_m, state="readonly")
        self.cb_nc_mon.pack(fill=tk.X, pady=(2, 0))

        hang_ht = tk.Frame(cot_phai, bg="#F8FAFC")
        hang_ht.pack(fill=tk.X, pady=(0, 8))
        hang_ht.grid_columnconfigure(0, weight=2, uniform="ht")
        hang_ht.grid_columnconfigure(1, weight=1, uniform="ht")
        hang_ht.grid_columnconfigure(2, weight=2, uniform="ht")

        f_ht = tk.Frame(hang_ht, bg="#F8FAFC")
        f_ht.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        tk.Label(f_ht, text="Hình thức học", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        self.cb_nc_hinh_thuc = ttk.Combobox(
            f_ht, values=[f"{k} - {ten}" for k, ten in self.HINH_THUC_HOC], state="readonly",
        )
        self.cb_nc_hinh_thuc.current(0)
        self.cb_nc_hinh_thuc.pack(fill=tk.X, pady=(2, 0))

        f_sb = tk.Frame(hang_ht, bg="#F8FAFC")
        f_sb.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        tk.Label(f_sb, text="Buổi/tuần", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        self.e_nc_so_buoi = ttk.Entry(f_sb)
        self.e_nc_so_buoi.insert(0, "2")
        self.e_nc_so_buoi.pack(fill=tk.X, pady=(2, 0))

        f_hp = tk.Frame(hang_ht, bg="#F8FAFC")
        f_hp.grid(row=0, column=2, sticky="ew")
        tk.Label(f_hp, text="Học phí dự kiến/buổi", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        self.e_nc_hoc_phi = ttk.Entry(f_hp)
        self.e_nc_hoc_phi.pack(fill=tk.X, pady=(2, 0))

        tk.Label(cot_phai, text="Khung giờ học mong muốn", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        self.e_nc_khung_gio = ttk.Entry(cot_phai)
        self.e_nc_khung_gio.insert(0, "Tối thứ 2, 4, 6 (18:00 - 19:30)")
        self.e_nc_khung_gio.pack(fill=tk.X, pady=(2, 8))

        tk.Label(cot_phai, text="Mục tiêu học tập / Ghi chú thêm", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        self.txt_nc_muc_tieu = tk.Text(cot_phai, height=3, font=(GD.FONT_CHINH, 9),
                                       relief="solid", bd=1, bg="#FFFFFF")
        self.txt_nc_muc_tieu.pack(fill=tk.X, pady=(2, 0))

        duoi = tk.Frame(card, bg=GD.MAU_CARD)
        duoi.pack(fill=tk.X)
        GD.tao_nut(
            duoi, text="Gửi Nhu Cầu Tư Vấn Tuyển Sinh", icon="send",
            command=self._gui_nhu_cau_cong_khai,
            mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=10, padx=20, pady=10,
        ).pack(side=tk.RIGHT)
        GD.tao_nut(
            duoi, text="Làm mới biểu mẫu", icon="refresh",
            command=self._xoa_form_nhu_cau,
            mau_nen="#E2E8F0", mau_chu=GD.MAU_CHU_CHINH, font_size=9, padx=14, pady=9,
        ).pack(side=tk.RIGHT, padx=(0, 8))

    # =========================================================================
    # TAB 3: TUYỂN DỤNG GIA SƯ & NỘP HỒ SƠ ỨNG TUYỂN
    # =========================================================================
    def _xay_dung_tab_ung_tuyen(self):
        self._cuon_ut = GD.tao_khung_cuon(self.tab_ung_tuyen, bg=GD.MAU_NEN, padx=2, pady=2)
        self._cuon_ut.pack(fill=tk.BOTH, expand=True)
        nd_ut = self._cuon_ut.noi_dung

        banner = tk.Frame(nd_ut, bg="#ECFDF5", padx=16, pady=10,
                          highlightbackground="#A7F3D0", highlightthickness=1)
        banner.pack(fill=tk.X, pady=(0, 8))
        tk.Label(banner, text="Cơ hội hợp tác giảng dạy tại Trung Tâm Gia Sư Việt Trì",
                 font=(GD.FONT_CHINH, 11, "bold"), fg="#047857", bg="#ECFDF5").pack(anchor=tk.W)
        self.lbl_mo_ta_td = tk.Label(
            banner,
            text="Nộp hồ sơ ứng tuyển trực tuyến (kèm CV / Bằng tốt nghiệp / Chứng chỉ) để QLGS xét duyệt & hẹn dạy thử.",
            font=(GD.FONT_CHINH, 9), fg="#065F46", bg="#ECFDF5", wraplength=1080, justify=tk.LEFT,
        )
        self.lbl_mo_ta_td.pack(anchor=tk.W, pady=(2, 0))

        card = tk.Frame(nd_ut, bg=GD.MAU_CARD, padx=22, pady=14,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)

        luoi = tk.Frame(card, bg=GD.MAU_CARD)
        luoi.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        luoi.grid_columnconfigure(0, weight=1, uniform="ut_col")
        luoi.grid_columnconfigure(1, weight=1, uniform="ut_col")

        trai = tk.Frame(luoi, bg="#F8FAFC", padx=16, pady=12,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        trai.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(trai, text="1. Thông tin Ứng viên & Học vấn", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg="#F8FAFC").pack(anchor=tk.W, pady=(0, 8))

        self.gs_entries = {}
        for nhan, k in [
            ("Họ và tên ứng viên (*)", "ho_ten_gia_su"),
            ("Số điện thoại (*)", "so_dien_thoai"),
            ("Email liên hệ", "email"),
            ("Số CCCD", "cccd"),
            ("Trường đào tạo", "truong_dao_tao"),
            ("Chuyên ngành", "chuyen_nganh"),
        ]:
            tk.Label(trai, text=nhan, font=(GD.FONT_CHINH, 9, "bold"),
                     fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
            e = ttk.Entry(trai)
            e.pack(fill=tk.X, pady=(2, 7))
            self.gs_entries[k] = e

        phai = tk.Frame(luoi, bg="#F8FAFC", padx=16, pady=12,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        phai.grid(row=0, column=1, sticky="nsew")
        tk.Label(phai, text="2. Năng lực giảng dạy & Hồ sơ đính kèm", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg="#F8FAFC").pack(anchor=tk.W, pady=(0, 8))

        hang_td_kn = tk.Frame(phai, bg="#F8FAFC")
        hang_td_kn.pack(fill=tk.X, pady=(0, 8))
        hang_td_kn.grid_columnconfigure(0, weight=2, uniform="tk")
        hang_td_kn.grid_columnconfigure(1, weight=1, uniform="tk")

        f_td = tk.Frame(hang_td_kn, bg="#F8FAFC")
        f_td.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        tk.Label(f_td, text="Trình độ (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        self.cb_gs_trinh_do = ttk.Combobox(
            f_td, values=[f"{k} - {ten}" for k, ten in self.TRINH_DO_GS], state="readonly",
        )
        self.cb_gs_trinh_do.current(1)
        self.cb_gs_trinh_do.pack(fill=tk.X, pady=(2, 0))

        f_kn = tk.Frame(hang_td_kn, bg="#F8FAFC")
        f_kn.grid(row=0, column=1, sticky="ew")
        tk.Label(f_kn, text="Kinh nghiệm (năm)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        self.e_gs_kinh_nghiem = ttk.Entry(f_kn)
        self.e_gs_kinh_nghiem.insert(0, "1")
        self.e_gs_kinh_nghiem.pack(fill=tk.X, pady=(2, 0))

        hang_cm = tk.Frame(phai, bg="#F8FAFC")
        hang_cm.pack(fill=tk.X, pady=(0, 10))
        hang_cm.grid_columnconfigure(0, weight=1, uniform="cm")
        hang_cm.grid_columnconfigure(1, weight=1, uniform="cm")

        f_mon = tk.Frame(hang_cm, bg="#F8FAFC")
        f_mon.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        tk.Label(f_mon, text="Môn ứng tuyển chính", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        self.cb_gs_mon = ttk.Combobox(f_mon, state="readonly")
        self.cb_gs_mon.pack(fill=tk.X, pady=(2, 0))

        f_khoi = tk.Frame(hang_cm, bg="#F8FAFC")
        f_khoi.grid(row=0, column=1, sticky="ew")
        tk.Label(f_khoi, text="Khối phụ trách", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        self.cb_gs_khoi = ttk.Combobox(f_khoi, state="readonly")
        self.cb_gs_khoi.pack(fill=tk.X, pady=(2, 0))

        # Khu vực đính kèm CV / Bằng cấp / Chứng chỉ
        khung_tep = tk.Frame(phai, bg="#FFFFFF", padx=12, pady=12,
                             highlightbackground=GD.MAU_VIEN_DAM, highlightthickness=1)
        khung_tep.pack(fill=tk.X, pady=(4, 10))
        tk.Label(khung_tep, text="Đính kèm CV / Ảnh bằng tốt nghiệp / Chứng chỉ (tối đa 5MB)",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg="#FFFFFF").pack(anchor=tk.W, pady=(0, 6))

        self.cb_gs_loai_mc = ttk.Combobox(
            khung_tep, values=[f"{k} - {ten}" for k, ten in self.LOAI_MINH_CHUNG], state="readonly",
        )
        self.cb_gs_loai_mc.current(0)
        self.cb_gs_loai_mc.pack(fill=tk.X, pady=(0, 8))

        hang_chon = tk.Frame(khung_tep, bg="#FFFFFF")
        hang_chon.pack(fill=tk.X)
        GD.tao_nut(
            hang_chon, text="Chọn tệp / Ảnh CV", icon="plus_circle",
            command=self._chon_tep_cv,
            mau_nen=GD.MAU_TIM_NHAT, mau_chu=GD.MAU_TIM_CHINH, font_size=9, padx=12, pady=6,
        ).pack(side=tk.LEFT)
        GD.tao_nut(
            hang_chon, text="Bỏ tệp", icon="close",
            command=self._xoa_tep_cv,
            mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_PHU, font_size=9, padx=10, pady=6,
        ).pack(side=tk.LEFT, padx=(6, 0))

        self.lbl_tep_cv = tk.Label(
            khung_tep,
            text="Chưa chọn tệp nào (Hỗ trợ .png, .jpg, .pdf, .doc, .docx)",
            font=(GD.FONT_CHINH, 8), fg=GD.MAU_CHU_PHU, bg="#FFFFFF", wraplength=440, justify=tk.LEFT,
        )
        self.lbl_tep_cv.pack(anchor=tk.W, pady=(6, 0))

        tk.Label(
            phai,
            text="Lưu ý: Khi nộp hồ sơ ứng tuyển, thông tin được gửi trực tiếp tới bộ phận QLGS. Tài khoản giảng dạy chính thức chỉ được cấp sau khi QLGS xét duyệt đạt.",
            font=(GD.FONT_CHINH, 8), fg=GD.MAU_CHU_PHU, bg="#F8FAFC", wraplength=460, justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(4, 0))

        duoi = tk.Frame(card, bg=GD.MAU_CARD)
        duoi.pack(fill=tk.X)
        GD.tao_nut(
            duoi, text="Nộp Hồ Sơ Ứng Tuyển Gia Sư", icon="check",
            command=self._nop_ho_so_ung_tuyen,
            mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=10, padx=20, pady=10,
        ).pack(side=tk.RIGHT)
        GD.tao_nut(
            duoi, text="Làm mới biểu mẫu", icon="refresh",
            command=self._xoa_form_ung_tuyen,
            mau_nen="#E2E8F0", mau_chu=GD.MAU_CHU_CHINH, font_size=9, padx=14, pady=9,
        ).pack(side=tk.RIGHT, padx=(0, 8))

    # =========================================================================
    # TAB 4: TRA CỨU TRẠNG THÁI HỒ SƠ & LỊCH PHỎNG VẤN / TƯ VẤN CÔNG KHAI
    # =========================================================================
    def _xay_dung_tab_tra_cuu(self):
        self._cuon_tc = GD.tao_khung_cuon(self.tab_tra_cuu, bg=GD.MAU_NEN, padx=2, pady=2)
        self._cuon_tc.pack(fill=tk.BOTH, expand=True)
        nd_tc = self._cuon_tc.noi_dung

        card_tk = tk.Frame(nd_tc, bg=GD.MAU_CARD, padx=22, pady=16,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_tk.pack(fill=tk.X, pady=(0, 10))
        tk.Label(card_tk, text="Tra cứu Trạng thái Hồ sơ & Lịch Phỏng vấn / Tư vấn",
                 font=(GD.FONT_CHINH, 12, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        tk.Label(
            card_tk,
            text="Ứng viên Gia sư hoặc Phụ huynh đã gửi nhu cầu trực tuyến nhập Số điện thoại (và Mã hồ sơ nếu có) để xem lịch hẹn mới nhất.",
            font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, wraplength=960, justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(0, 12))

        hang_tim = tk.Frame(card_tk, bg=GD.MAU_CARD)
        hang_tim.pack(fill=tk.X)

        f_sdt = tk.Frame(hang_tim, bg=GD.MAU_CARD)
        f_sdt.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 12))
        tk.Label(f_sdt, text="Số điện thoại đã đăng ký (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        self.e_tc_sdt = ttk.Entry(f_sdt)
        self.e_tc_sdt.pack(fill=tk.X, pady=(3, 0))
        self.e_tc_sdt.bind("<Return>", lambda _e: self._thuc_hien_tra_cuu())

        f_ma = tk.Frame(hang_tim, bg=GD.MAU_CARD)
        f_ma.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 12))
        tk.Label(f_ma, text="Mã hồ sơ (VD: GS003, NC004 — có thể bỏ trống)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        self.e_tc_ma = ttk.Entry(f_ma)
        self.e_tc_ma.pack(fill=tk.X, pady=(3, 0))
        self.e_tc_ma.bind("<Return>", lambda _e: self._thuc_hien_tra_cuu())

        GD.tao_nut(
            hang_tim, text="Tra cứu ngay", icon="search",
            command=self._thuc_hien_tra_cuu,
            mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=10, padx=18, pady=9,
        ).pack(side=tk.RIGHT, anchor=tk.S)

        self.lbl_tc_trang_thai = tk.Label(
            nd_tc, text="Nhập SĐT và bấm 'Tra cứu ngay' để kiểm tra lịch phỏng vấn / trạng thái xử lý.",
            font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_NEN,
        )
        self.lbl_tc_trang_thai.pack(anchor=tk.W, pady=(0, 8))

        self.khung_kq_tra_cuu = tk.Frame(nd_tc, bg=GD.MAU_NEN)
        self.khung_kq_tra_cuu.pack(fill=tk.BOTH, expand=True)

    def _thuc_hien_tra_cuu(self):
        sdt = self.e_tc_sdt.get().strip()
        ma_hs = self.e_tc_ma.get().strip()
        kq = self._controller.tra_cuu_ho_so(sdt, ma_hs)
        self._hien_thi_kq_tra_cuu(kq)

    def _hien_thi_kq_tra_cuu(self, kq: dict):
        for w in self.khung_kq_tra_cuu.winfo_children():
            w.destroy()
        if not kq.get("thanh_cong"):
            self.lbl_tc_trang_thai.config(text=f"⚠ {kq.get('thong_bao')}", fg=GD.MAU_DO)
            return

        ds = kq.get("du_lieu") or []
        self.lbl_tc_trang_thai.config(text=f"✓ {kq.get('thong_bao')}", fg=GD.MAU_XANH_LA)
        mau_tt = {
            "cho_phong_van": ("#FEF3C7", "#B45309"),
            "chinh_thuc": ("#DCFCE7", "#15803D"),
            "da_chot": ("#DCFCE7", "#15803D"),
            "khong_dat": ("#FEE2E2", "#DC2626"),
            "khong_thanh_cong": ("#FEE2E2", "#DC2626"),
        }
        for item in ds:
            bg_b, fg_b = mau_tt.get(item.get("trang_thai"), ("#EFF6FF", "#1D4ED8"))
            card = tk.Frame(self.khung_kq_tra_cuu, bg=GD.MAU_CARD, padx=18, pady=14,
                            highlightbackground=GD.MAU_VIEN, highlightthickness=1)
            card.pack(fill=tk.X, pady=(0, 10))

            top = tk.Frame(card, bg=GD.MAU_CARD)
            top.pack(fill=tk.X, pady=(0, 6))
            tk.Label(top, text=f"{item['ten_loai']} · {item['ma_ho_so']} — {item['ho_ten']}",
                     font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(top, text=item["ten_trang_thai"], font=(GD.FONT_CHINH, 9, "bold"),
                     fg=fg_b, bg=bg_b, padx=10, pady=3).pack(side=tk.RIGHT)

            tk.Label(card, text=item.get("mo_ta_chinh") or "", font=(GD.FONT_CHINH, 9),
                     fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
            if item.get("huong_dan"):
                tk.Label(card, text=item["huong_dan"], font=(GD.FONT_CHINH, 9),
                         fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, wraplength=880, justify=tk.LEFT).pack(anchor=tk.W, pady=(0, 6))

            if item.get("lich_hen_ghi_chu"):
                box_lich = tk.Frame(card, bg="#F8FAFC", padx=12, pady=8,
                                    highlightbackground="#CBD5E1", highlightthickness=1)
                box_lich.pack(fill=tk.X, pady=(0, 4))
                tk.Label(
                    box_lich,
                    text=f"📅 Thông tin Lịch hẹn / Ghi chú: {item['lich_hen_ghi_chu']}",
                    font=(GD.FONT_CHINH, 9, "bold"), fg="#1E293B", bg="#F8FAFC",
                    wraplength=860, justify=tk.LEFT,
                ).pack(anchor=tk.W)

            chi_tiet_them = []
            if item.get("diem_day_thu_15p") is not None:
                chi_tiet_them.append(f"Điểm dạy thử 15p: {item['diem_day_thu_15p']}/10")
            if item.get("ten_dang_nhap"):
                chi_tiet_them.append(f"Tài khoản đăng nhập: {item['ten_dang_nhap']}")
            if chi_tiet_them:
                tk.Label(card, text="  •  ".join(chi_tiet_them), font=(GD.FONT_CHINH, 9, "bold"),
                         fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(2, 0))

    # =========================================================================
    # TẢI DỮ LIỆU TỪ SERVER & HIỂN THỊ
    # =========================================================================
    def tai_du_lieu(self):
        def _tac_vu():
            kq = self._controller.lay_thong_tin_trung_tam()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat_du_lieu(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tac_vu, daemon=True).start()

    def _cap_nhat_du_lieu(self, kq: dict):
        if not getattr(self, "_khung_chinh", None) or not self._khung_chinh.winfo_exists():
            return
        if not kq.get("thanh_cong") or not kq.get("du_lieu"):
            self.lbl_khau_hieu.config(text=f"Không tải được dữ liệu trung tâm: {kq.get('thong_bao') or 'Lỗi mạng'}",
                                      fg=GD.MAU_DO)
            return

        dl = kq["du_lieu"]
        self._du_lieu_tt = dl.get("trung_tam") or {}
        self._ds_mon = dl.get("mon_hoc") or []
        self._ds_khoi = dl.get("khoi_cap_do") or []
        self._ds_lop = dl.get("lop_tuyen_sinh") or []
        tk_stats = dl.get("thong_ke") or {}

        self.lbl_ten_tt.config(text=self._du_lieu_tt.get("ten_trung_tam") or "Trung Tâm Gia Sư Việt Trì")
        self.lbl_khau_hieu.config(text=self._du_lieu_tt.get("khau_hieu") or "", fg=GD.MAU_CHU_PHU)
        self.lbl_lien_he.config(
            text=f"Địa chỉ: {self._du_lieu_tt.get('dia_chi', '-')}   •   Hotline: {self._du_lieu_tt.get('hotline', '-')}"
        )
        for k, lbl in self._o_thong_ke.items():
            lbl.config(text=str(tk_stats.get(k, 0)))

        if hasattr(self, "lbl_mo_ta_ts"):
            self.lbl_mo_ta_ts.config(text=self._du_lieu_tt.get("mo_ta_tuyen_sinh") or "")
        if hasattr(self, "lbl_ds_mon"):
            chuoi_mon = "  •  ".join(f"{m['ten_mon']} ({m['ma_mon']})" for m in self._ds_mon) or "Đang cập nhật"
            self.lbl_ds_mon.config(text=f"Các môn đang giảng dạy:\n{chuoi_mon}")
        if hasattr(self, "lbl_mo_ta_td"):
            self.lbl_mo_ta_td.config(text=self._du_lieu_tt.get("mo_ta_tuyen_gia_su") or "")

        # Bảng học phí theo khối
        for item in self.tree_khoi.get_children():
            self.tree_khoi.delete(item)
        cap_ten = {"tieu_hoc": "Tiểu học", "thcs": "THCS", "thpt": "THPT"}
        for k in self._ds_khoi:
            self.tree_khoi.insert(
                "", tk.END,
                values=(
                    k.get("ma_khoi"),
                    k.get("ten_khoi"),
                    cap_ten.get(k.get("cap_hoc"), k.get("cap_hoc") or "-"),
                    _dinh_dang_tien(k.get("don_gia_chuan_buoi")),
                ),
            )

        # Bộ lọc & Combobox ở cả 3 tab
        ds_mon_chon = [f"{m['ma_mon']} - {m['ten_mon']}" for m in self._ds_mon]
        ds_khoi_chon = [f"{k['ma_khoi']} - {k['ten_khoi']}" for k in self._ds_khoi]

        self.cb_loc_mon["values"] = ["Tất cả"] + ds_mon_chon
        self.cb_loc_khoi["values"] = ["Tất cả"] + ds_khoi_chon

        self.cb_nc_mon["values"] = ds_mon_chon
        if ds_mon_chon and not self.cb_nc_mon.get():
            self.cb_nc_mon.current(0)

        self.cb_nc_khoi["values"] = ds_khoi_chon
        if ds_khoi_chon and not self.cb_nc_khoi.get():
            self.cb_nc_khoi.current(0)
            self._cap_nhat_hoc_phi_goi_y()

        if hasattr(self, "cb_gs_mon"):
            self.cb_gs_mon["values"] = ["(Chọn sau khi phỏng vấn)"] + ds_mon_chon
            if not self.cb_gs_mon.get():
                self.cb_gs_mon.current(1 if ds_mon_chon else 0)
        if hasattr(self, "cb_gs_khoi"):
            self.cb_gs_khoi["values"] = ["Toàn cấp (Linh hoạt)"] + ds_khoi_chon
            if not self.cb_gs_khoi.get():
                self.cb_gs_khoi.current(0)

        self._ap_dung_bo_loc_lop()

    def _ap_dung_bo_loc_lop(self):
        mon_sel = self.cb_loc_mon.get()
        khoi_sel = self.cb_loc_khoi.get()
        ma_mon_loc = mon_sel.split(" - ")[0].strip() if mon_sel and mon_sel != "Tất cả" else None
        ma_khoi_loc = khoi_sel.split(" - ")[0].strip() if khoi_sel and khoi_sel != "Tất cả" else None
        tu_khoa = self.o_tim_lop.get().strip().lower()

        ds = []
        for lop in self._ds_lop:
            if ma_mon_loc and lop.get("ma_mon") != ma_mon_loc:
                continue
            if ma_khoi_loc and lop.get("ma_khoi") != ma_khoi_loc:
                continue
            if tu_khoa:
                chuoi = f"{lop.get('ma_lop','')} {lop.get('ten_lop','')} {lop.get('ten_mon','')} {lop.get('ten_khoi','')} {lop.get('lich_hoc','')}".lower()
                if tu_khoa not in chuoi:
                    continue
            ds.append(lop)

        self._ds_lop_hien_thi = ds
        self.bang_lop.nap_du_lieu(
            self._ds_lop_hien_thi,
            row_ids=[l["ma_lop"] for l in self._ds_lop_hien_thi],
            values_fn=lambda l: (
                l.get("ma_lop", ""),
                l.get("ten_lop", ""),
                f"{l.get('ten_mon', l.get('ma_mon', ''))} • {l.get('ma_khoi', '')} ({l.get('ten_hinh_thuc') or 'Tại TT'})",
                l.get("lich_hoc", "Đang sắp xếp"),
                l.get("ho_ten_gia_su", "Đang phân công"),
                f"{l.get('si_so_hien_tai', 0)}/{l.get('si_so_toi_da', 0)} (còn {l.get('con_cho', 0)})",
                _dinh_dang_tien(l.get("don_gia_buoi")),
                l.get("ten_trang_thai", ""),
            ),
        )
        self.lbl_dem_lop.config(text=f"✓ {len(self._ds_lop_hien_thi)} lớp còn chỗ tuyển sinh")

    # =========================================================================
    # XỬ LÝ TƯƠNG TÁC TAB 2 (GỬI NHU CẦU)
    # =========================================================================
    def _cap_nhat_hoc_phi_goi_y(self):
        sel = self.cb_nc_khoi.get()
        if not sel:
            return
        ma_khoi = sel.split(" - ")[0].strip()
        for k in self._ds_khoi:
            if k.get("ma_khoi") == ma_khoi:
                self.e_nc_hoc_phi.delete(0, tk.END)
                self.e_nc_hoc_phi.insert(0, str(int(round(float(k.get("don_gia_chuan_buoi") or 0)))))
                break

    def _dat_lop_quan_tam(self, lop: dict | None):
        self._lop_quan_tam = lop
        if lop:
            self.lbl_lop_qt.config(
                text=f"Đang đăng ký theo lớp: {lop['ma_lop']} — {lop['ten_lop']} ({lop.get('ten_mon')} • {lop.get('ma_khoi')})"
            )
            self.banner_lop_qt.pack(fill=tk.X, pady=(0, 8), before=self.khung_luoi_nc)
        else:
            self.banner_lop_qt.pack_forget()

    def _chuyen_sang_gui_nhu_cau(self, lop: dict | None):
        self.notebook.select(self.tab_gui_nhu_cau)
        if lop:
            # Điền sẵn Khối, Môn, Lịch học, Học phí từ lớp đang tuyển
            for idx, val in enumerate(self.cb_nc_khoi["values"]):
                if val.startswith(f"{lop.get('ma_khoi')} -"):
                    self.cb_nc_khoi.current(idx)
                    break
            for idx, val in enumerate(self.cb_nc_mon["values"]):
                if val.startswith(f"{lop.get('ma_mon')} -"):
                    self.cb_nc_mon.current(idx)
                    break
            self.e_nc_hoc_phi.delete(0, tk.END)
            self.e_nc_hoc_phi.insert(0, str(int(round(float(lop.get("don_gia_buoi") or 0)))))
            if lop.get("lich_hoc") and lop.get("lich_hoc") != "Linh hoạt theo sắp xếp":
                self.e_nc_khung_gio.delete(0, tk.END)
                self.e_nc_khung_gio.insert(0, lop["lich_hoc"])
            self._dat_lop_quan_tam(lop)
        else:
            self._dat_lop_quan_tam(None)
        self.nc_entries["ho_ten_phu_huynh"].focus_set()

    def _xoa_form_nhu_cau(self):
        for k, e in self.nc_entries.items():
            e.delete(0, tk.END)
        self.e_nc_so_buoi.delete(0, tk.END)
        self.e_nc_so_buoi.insert(0, "2")
        self.txt_nc_muc_tieu.delete("1.0", tk.END)
        self._dat_lop_quan_tam(None)
        self._cap_nhat_hoc_phi_goi_y()

    def _gui_nhu_cau_cong_khai(self):
        khoi_sel = self.cb_nc_khoi.get()
        mon_sel = self.cb_nc_mon.get()
        ht_sel = self.cb_nc_hinh_thuc.get()

        du_lieu = {
            "ho_ten_phu_huynh": self.nc_entries["ho_ten_phu_huynh"].get().strip(),
            "so_dien_thoai": self.nc_entries["so_dien_thoai"].get().strip(),
            "email": self.nc_entries["email"].get().strip(),
            "dia_chi": self.nc_entries["dia_chi"].get().strip(),
            "ten_hoc_vien_du_tuyen": self.nc_entries["ten_hoc_vien_du_tuyen"].get().strip(),
            "ma_khoi": khoi_sel.split(" - ")[0].strip() if khoi_sel else "",
            "ma_mon": mon_sel.split(" - ")[0].strip() if mon_sel else "",
            "hinh_thuc_hoc": ht_sel.split(" - ")[0].strip() if ht_sel else "tai_trung_tam",
            "so_buoi_tuan": self.e_nc_so_buoi.get().strip() or "2",
            "hoc_phi_du_kien": self.e_nc_hoc_phi.get().strip(),
            "khung_gio_mong_muon": self.e_nc_khung_gio.get().strip(),
            "muc_tieu_hoc_tap": self.txt_nc_muc_tieu.get("1.0", tk.END).strip(),
            "ma_lop_quan_tam": self._lop_quan_tam.get("ma_lop") if self._lop_quan_tam else "",
        }
        kq = self._controller.gui_nhu_cau_hoc(du_lieu)
        if not kq.get("thanh_cong"):
            messagebox.showerror("Chưa thể gửi nhu cầu", kq.get("thong_bao") or "Kiểm tra lại thông tin.", parent=self._khung_cha)
            return

        dl = kq.get("du_lieu") or {}
        self._xoa_form_nhu_cau()
        self._hien_ket_qua_thanh_cong(
            tieu_de="Gửi Nhu Cầu Học Thành Công",
            thong_bao=kq.get("thong_bao", ""),
            ma_ho_so=f"Mã nhu cầu: {dl.get('ma_nhu_cau', '-')}  |  Mã phụ huynh: {dl.get('ma_phu_huynh', '-')}",
            ten_dn=dl.get("ten_dang_nhap"),
            ghi_chu_cap_tk="Tài khoản Phụ huynh và Học viên sẽ được CSKH cấp & bàn giao sau khi tư vấn và hoàn tất xác nhận đăng ký nhập học.",
        )

    # =========================================================================
    # XỬ LÝ TƯƠNG TÁC TAB 3 (ỨNG TUYỂN GIA SƯ)
    # =========================================================================
    def _chon_tep_cv(self):
        duong_dan = filedialog.askopenfilename(
            parent=self._khung_cha,
            title="Chọn ảnh bằng cấp / chứng chỉ hoặc CV ứng tuyển",
            filetypes=[
                ("Ảnh & Tài liệu hợp lệ", "*.png *.jpg *.jpeg *.bmp *.webp *.pdf *.doc *.docx *.txt"),
                ("Tất cả tệp", "*.*"),
            ],
        )
        if not duong_dan:
            return
        kich_thuoc = os.path.getsize(duong_dan)
        if kich_thuoc > 5_200_000:
            messagebox.showwarning("Tệp quá lớn", "Vui lòng chọn tệp có dung lượng nhỏ hơn hoặc bằng 5 MB.", parent=self._khung_cha)
            return
        try:
            with open(duong_dan, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
        except OSError as loi:
            messagebox.showerror("Không đọc được tệp", str(loi), parent=self._khung_cha)
            return
        ten_tep = os.path.basename(duong_dan)
        self._tep_cv_duoc_chon = {"ten_tep": ten_tep, "b64": b64, "size": kich_thuoc}
        self.lbl_tep_cv.config(
            text=f"Đã chọn: {ten_tep} ({kich_thuoc / 1024:.1f} KB)",
            fg=GD.MAU_XANH_LA,
        )

    def _xoa_tep_cv(self):
        self._tep_cv_duoc_chon = None
        self.lbl_tep_cv.config(
            text="Chưa chọn tệp nào (Hỗ trợ .png, .jpg, .pdf, .doc, .docx)",
            fg=GD.MAU_CHU_PHU,
        )

    def _xoa_form_ung_tuyen(self):
        for e in self.gs_entries.values():
            e.delete(0, tk.END)
        self.e_gs_kinh_nghiem.delete(0, tk.END)
        self.e_gs_kinh_nghiem.insert(0, "1")
        self._xoa_tep_cv()

    def _nop_ho_so_ung_tuyen(self):
        td_sel = self.cb_gs_trinh_do.get()
        mon_sel = self.cb_gs_mon.get()
        khoi_sel = self.cb_gs_khoi.get()
        loai_mc_sel = self.cb_gs_loai_mc.get()

        ma_mon = ""
        if mon_sel and not mon_sel.startswith("("):
            ma_mon = mon_sel.split(" - ")[0].strip()
        ma_khoi = ""
        if khoi_sel and not khoi_sel.startswith("Toàn cấp"):
            ma_khoi = khoi_sel.split(" - ")[0].strip()

        du_lieu = {
            "ho_ten_gia_su": self.gs_entries["ho_ten_gia_su"].get().strip(),
            "so_dien_thoai": self.gs_entries["so_dien_thoai"].get().strip(),
            "email": self.gs_entries["email"].get().strip(),
            "cccd": self.gs_entries["cccd"].get().strip(),
            "truong_dao_tao": self.gs_entries["truong_dao_tao"].get().strip(),
            "chuyen_nganh": self.gs_entries["chuyen_nganh"].get().strip(),
            "trinh_do": td_sel.split(" - ")[0].strip() if td_sel else "cu_nhan_su_pham",
            "kinh_nghiem_nam": self.e_gs_kinh_nghiem.get().strip() or "1",
            "ma_mon": ma_mon,
            "ma_khoi": ma_khoi,
            "minh_chung_loai": loai_mc_sel.split(" - ")[0].strip() if loai_mc_sel else "bang_cap",
            "minh_chung_ten_tep": self._tep_cv_duoc_chon["ten_tep"] if self._tep_cv_duoc_chon else "",
            "minh_chung_b64": self._tep_cv_duoc_chon["b64"] if self._tep_cv_duoc_chon else "",
        }
        kq = self._controller.ung_tuyen_gia_su(du_lieu)
        if not kq.get("thanh_cong"):
            messagebox.showerror("Chưa thể nộp hồ sơ", kq.get("thong_bao") or "Kiểm tra lại dữ liệu.", parent=self._khung_cha)
            return

        dl = kq.get("du_lieu") or {}
        self._xoa_form_ung_tuyen()
        self.tai_du_lieu()
        self._hien_ket_qua_thanh_cong(
            tieu_de="Nộp Hồ Sơ Ứng Tuyển Thành Công",
            thong_bao=kq.get("thong_bao", ""),
            ma_ho_so=f"Mã hồ sơ ứng viên: {dl.get('ma_gia_su', '-')}",
            ten_dn=dl.get("ten_dang_nhap"),
            ghi_chu_cap_tk="Tài khoản giảng dạy sẽ được bộ phận QLGS cấp sau khi kiểm tra hồ sơ, dạy thử và duyệt chính thức.",
        )

    # =========================================================================
    # POPUP XÁC NHẬN & ĐIỀU HƯỚNG QUAY LẠI ĐĂNG NHẬP
    # =========================================================================
    def _quay_lai_dang_nhap(self, ten_dn: str = ""):
        if callable(self._ham_quay_lai_dn):
            self._ham_quay_lai_dn(ten_dn)

    def _hien_ket_qua_thanh_cong(self, tieu_de: str, thong_bao: str, ma_ho_so: str,
                                 ten_dn: str | None = None, ghi_chu_cap_tk: str = ""):
        cs = tk.Toplevel(self._khung_cha)
        cs.title(tieu_de)
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()

        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=24, pady=20)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"✓ {tieu_de}", font=(GD.FONT_CHINH, 13, "bold"),
                 fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))
        tk.Label(khung, text=thong_bao, font=(GD.FONT_CHINH, 10),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD, wraplength=440, justify=tk.LEFT).pack(anchor=tk.W, pady=(0, 8))
        tk.Label(khung, text=ma_ho_so, font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 10))

        box = tk.Frame(khung, bg="#F8FAFC", padx=14, pady=10,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        box.pack(fill=tk.X, pady=(0, 14))
        if ten_dn:
            tk.Label(box, text="Tài khoản tra cứu đã có từ trước:", font=(GD.FONT_CHINH, 9, "bold"),
                     fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
            tk.Label(box, text=f"• Tên đăng nhập: {ten_dn}", font=(GD.FONT_CHINH, 10, "bold"),
                     fg=GD.MAU_TIM_CHINH, bg="#F8FAFC").pack(anchor=tk.W, pady=(3, 0))
        else:
            tk.Label(box, text="Quy trình cấp tài khoản & Tra cứu lịch hẹn:", font=(GD.FONT_CHINH, 9, "bold"),
                     fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
            tk.Label(
                box, text=(ghi_chu_cap_tk or "Tài khoản sẽ được cấp sau khi hoàn tất xét duyệt.")
                + "\n• Dùng Mã hồ sơ + SĐT ở tab 'Tra cứu Hồ sơ & Lịch Hẹn' để xem lịch phỏng vấn / tiến độ xử lý.",
                font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg="#F8FAFC",
                wraplength=420, justify=tk.LEFT,
            ).pack(anchor=tk.W, pady=(3, 0))

        hang = tk.Frame(khung, bg=GD.MAU_CARD)
        hang.pack(fill=tk.X)
        if not self._che_do_noi_bo and callable(self._ham_quay_lai_dn) and ten_dn:
            GD.tao_nut(
                hang, text="Đăng nhập ngay", icon="lock",
                command=lambda: (cs.destroy(), self._quay_lai_dang_nhap(ten_dn)),
                mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=14, pady=8,
            ).pack(side=tk.RIGHT)
        GD.tao_nut(
            hang, text="Đóng", command=cs.destroy,
            mau_nen="#E2E8F0", mau_chu=GD.MAU_CHU_CHINH, font_size=9, padx=16, pady=8,
        ).pack(side=tk.RIGHT, padx=(0, 8))

        GD.can_giua_cua_so(cs, 500)
