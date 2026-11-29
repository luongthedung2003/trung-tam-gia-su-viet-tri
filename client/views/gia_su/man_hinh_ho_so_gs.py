# =============================================================================
# CLIENT VIEW: HỒ SƠ CỦA TÔI (GIA SƯ) - CLIENT/VIEWS/GIA_SU/MAN_HINH_HO_SO_GS.PY
# Đủ 5 thao tác lá (P2) + tải lên Hình ảnh / Tệp minh chứng & đề xuất Chuyên môn:
#   1. Thông tin cá nhân (Xem hồ sơ & Trạng thái hồ sơ + Trạng thái xác minh bổ sung)
#   2. Cập nhật / Bổ sung hồ sơ + Tải lên ảnh/tệp minh chứng + Đề xuất môn/khối mới
#   3. Lịch khả dụng của tôi (Xem & Cập nhật lịch khả dụng trên lưới tuần)
# =============================================================================

import base64
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.qlgs_gia_su_controller import QlgsGiaSuController
from client.utils import giao_dien as GD
from client.utils.bang_lich_tuan import BangLichTuan
from client.utils.bang_hanh_dong import BangCoHanhDong
from client.utils.bieu_tuong import lay_icon
from client.utils.xem_minh_chung import mo_xem_minh_chung


class ManHinhHoSoCuaToi:
    """Màn hình Hồ sơ của tôi (Gia sư): tách rõ 3 mục con trong Notebook."""

    THU = [
        ("thu_2", "Thứ 2"), ("thu_3", "Thứ 3"), ("thu_4", "Thứ 4"),
        ("thu_5", "Thứ 5"), ("thu_6", "Thứ 6"), ("thu_7", "Thứ 7"), ("chu_nhat", "Chủ Nhật")
    ]
    NHAN_TRINH_DO = {
        "sinh_vien": "Sinh viên",
        "cu_nhan_su_pham": "Cử nhân Sư phạm",
        "thac_si": "Thạc sĩ",
        "giao_vien_truong": "Giáo viên đứng lớp",
    }
    NHAN_BS = {
        "binh_thuong": "Hồ sơ ổn định",
        "da_xac_minh": "Đã QLGS xác minh",
        "cho_xac_minh": "Đang chờ QLGS kiểm tra & duyệt",
        "can_bo_sung": "Cần bổ sung thêm minh chứng",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi, muc: int | None = None, on_chuyen_muc: callable = None):
        self._khung_cha = khung_cha
        self._controller = QlgsGiaSuController(ket_noi)
        self._muc = muc
        self._on_chuyen_muc = on_chuyen_muc
        self._ho_so = None
        self._ds_ca = []
        self._ds_mon = []
        self._ds_khoi = []
        self._ds_mc = []
        self._ds_cm = []
        self._tt_labels: dict[str, tk.Label] = {}
        self._xay_dung_giao_dien()

    def _chuyen_sang_muc(self, idx: int, ten_menu: str):
        if self._on_chuyen_muc:
            self._on_chuyen_muc(ten_menu)
        else:
            self.nb.select(idx)

    def _xay_dung_giao_dien(self):
        kieu_nb = "AnTab.TNotebook" if self._muc is not None else "TNotebook"
        self.nb = ttk.Notebook(self._khung_cha, style=kieu_nb)
        self.nb.pack(fill=tk.BOTH, expand=True)

        pad_y = 0 if self._muc is not None else 10
        tab_info = tk.Frame(self.nb, bg=GD.MAU_NEN, padx=0 if self._muc is not None else 4, pady=pad_y)
        tab_edit = tk.Frame(self.nb, bg=GD.MAU_NEN, padx=0 if self._muc is not None else 4, pady=pad_y)
        tab_lich = tk.Frame(self.nb, bg=GD.MAU_NEN, padx=0 if self._muc is not None else 4, pady=pad_y)

        i1 = lay_icon("user", size=15, mau=GD.MAU_TIM_CHINH)
        i2 = lay_icon("edit", size=15, mau="#0284C7")
        i3 = lay_icon("calendar", size=15, mau="#059669")
        self.nb._tab_icons = [i1, i2, i3]

        self.nb.add(tab_info, text=" Thông tin cá nhân & Trạng thái ", image=i1, compound=tk.LEFT)
        self.nb.add(tab_edit, text=" Cập nhật / Bổ sung hồ sơ ", image=i2, compound=tk.LEFT)
        self.nb.add(tab_lich, text=" Lịch khả dụng của tôi ", image=i3, compound=tk.LEFT)
        if self._muc is not None:
            self.nb.select(self._muc)

        # ═══════════════════════════════════════════════════════
        # TAB 1: XEM THÔNG TIN CÁ NHÂN & TRẠNG THÁI HỒ SƠ
        # ═══════════════════════════════════════════════════════
        cuon_info = GD.tao_khung_cuon(tab_info, bg=GD.MAU_NEN)
        cuon_info.pack(fill=tk.BOTH, expand=True)
        card_top = tk.Frame(cuon_info.noi_dung, bg=GD.MAU_CARD, padx=26, pady=22,
                            highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_top.pack(fill=tk.BOTH, expand=True)

        header1 = tk.Frame(card_top, bg=GD.MAU_CARD)
        header1.pack(fill=tk.X, pady=(0, 14))

        badge_av = tk.Frame(header1, bg=GD.MAU_TIM_NHAT, padx=14, pady=14)
        badge_av.pack(side=tk.LEFT, padx=(0, 16))
        ico_av = lay_icon("user", size=26, mau=GD.MAU_TIM_CHINH)
        lbl_av = tk.Label(badge_av, image=ico_av, bg=GD.MAU_TIM_NHAT)
        lbl_av._icon_ref = ico_av
        lbl_av.pack()

        khung_ten = tk.Frame(header1, bg=GD.MAU_CARD)
        khung_ten.pack(side=tk.LEFT)
        self.lbl_info_ten = tk.Label(khung_ten, text="Đang tải hồ sơ...", font=(GD.FONT_CHINH, 16, "bold"),
                                     fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD)
        self.lbl_info_ten.pack(anchor=tk.W)
        self.lbl_info_ma = tk.Label(khung_ten, text="Mã gia sư: -", font=(GD.FONT_CHINH, 10),
                                    fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD)
        self.lbl_info_ma.pack(anchor=tk.W, pady=(2, 0))

        self.nhan_tt_hs = tk.Label(header1, text="Trạng thái: ...", font=(GD.FONT_CHINH, 10, "bold"),
                                   fg=GD.MAU_TIM_CHINH, bg=GD.MAU_TIM_NHAT, padx=14, pady=6)
        self.nhan_tt_hs.pack(side=tk.RIGHT)

        tk.Frame(card_top, bg=GD.MAU_VIEN, height=1).pack(fill=tk.X, pady=(0, 18))

        luoi_info = tk.Frame(card_top, bg=GD.MAU_CARD)
        luoi_info.pack(fill=tk.X, pady=(0, 16))
        luoi_info.grid_columnconfigure(0, weight=1, uniform="i")
        luoi_info.grid_columnconfigure(1, weight=1, uniform="i")

        c_trai = tk.Frame(luoi_info, bg="#F8FAFC", padx=20, pady=16,
                          highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        c_trai.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(c_trai, text="THÔNG TIN LIÊN HỆ", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg="#F8FAFC").pack(anchor=tk.W, pady=(0, 10))
        for khoa, nhan in [("ho_ten", "Họ tên:"), ("sdt", "Số điện thoại:"), ("email", "Email:"),
                           ("trang_thai", "Trạng thái hồ sơ:"), ("bo_sung", "Xác minh bổ sung:")]:
            self._tt_labels[khoa] = self._tao_dong_info(c_trai, nhan)

        c_phai = tk.Frame(luoi_info, bg="#F8FAFC", padx=20, pady=16,
                          highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        c_phai.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        tk.Label(c_phai, text="TRÌNH ĐỘ & CHUYÊN MÔN", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg="#F8FAFC").pack(anchor=tk.W, pady=(0, 10))
        for khoa, nhan in [("trinh_do", "Trình độ:"), ("truong", "Trường đào tạo:"),
                           ("nganh", "Chuyên ngành:"), ("kinh_nghiem", "Kinh nghiệm:"),
                           ("minh_chung", "Tệp minh chứng:")]:
            self._tt_labels[khoa] = self._tao_dong_info(c_phai, nhan)

        self.lbl_ghi_chu_bs = tk.Label(card_top, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                       fg="#B45309", bg=GD.MAU_CARD, justify=tk.LEFT, wraplength=880)
        self.lbl_ghi_chu_bs.pack(anchor=tk.W, pady=(0, 10))

        hang_nut = tk.Frame(card_top, bg=GD.MAU_CARD)
        hang_nut.pack(fill=tk.X)
        GD.tao_nut(hang_nut, text="Chỉnh sửa / Tải minh chứng", icon="edit",
                   command=lambda: self._chuyen_sang_muc(1, "Cập nhật / Bổ sung hồ sơ"),
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=10, padx=16, pady=9).pack(side=tk.LEFT, padx=(0, 10))
        GD.tao_nut(hang_nut, text="Xem & Cập nhật Lịch khả dụng", icon="calendar",
                   command=lambda: self._chuyen_sang_muc(2, "Lịch khả dụng của tôi"),
                   mau_nen="#ECFDF5", mau_chu="#047857", font_size=10, padx=16, pady=9).pack(side=tk.LEFT, padx=(0, 10))
        GD.tao_nut(hang_nut, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=10, padx=14, pady=9).pack(side=tk.LEFT)

        # ═══════════════════════════════════════════════════════
        # TAB 2: CẬP NHẬT / BỔ SUNG HỒ SƠ + TẢI MINH CHỨNG + CHUYÊN MÔN
        # ═══════════════════════════════════════════════════════
        cuon_edit = GD.tao_khung_cuon(tab_edit, bg=GD.MAU_NEN)
        cuon_edit.pack(fill=tk.BOTH, expand=True)
        nd_edit = cuon_edit.noi_dung
        self.khung_cb_edit = tk.Frame(nd_edit, bg="#FEF2F2", padx=14, pady=10,
                                      highlightbackground="#FCA5A5", highlightthickness=1)
        self.lbl_cb_edit = tk.Label(self.khung_cb_edit, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                    fg="#B91C1C", bg="#FEF2F2", justify=tk.LEFT, wraplength=900)
        self.lbl_cb_edit.pack(anchor=tk.W)

        card_edit = tk.Frame(nd_edit, bg=GD.MAU_CARD, padx=22, pady=14,
                             highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_edit.pack(fill=tk.X, pady=(0, 10))

        hd_edit = tk.Frame(card_edit, bg=GD.MAU_CARD)
        hd_edit.pack(fill=tk.X, pady=(0, 10))
        tk.Label(hd_edit, text="Cập nhật Thông tin Cá nhân & Bằng cấp", font=(GD.FONT_CHINH, 12, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT)
        GD.tao_nut(hd_edit, text="Lưu Cập Nhật Hồ Sơ", icon="check", command=self._luu_ho_so,
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=16, pady=7).pack(side=tk.RIGHT)

        luoi = tk.Frame(card_edit, bg=GD.MAU_CARD)
        luoi.pack(fill=tk.X)
        luoi.grid_columnconfigure(0, weight=1, uniform="c")
        luoi.grid_columnconfigure(1, weight=1, uniform="c")

        c1 = tk.Frame(luoi, bg=GD.MAU_CARD)
        c1.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        c2 = tk.Frame(luoi, bg=GD.MAU_CARD)
        c2.grid(row=0, column=1, sticky="nsew", padx=(14, 0))

        self.o_ten = self._tao_o(c1, "Họ tên gia sư (*)")
        self.o_sdt = self._tao_o(c1, "Số điện thoại (*)")
        self.o_email = self._tao_o(c1, "Email")
        self.o_kn = self._tao_o(c1, "Số năm kinh nghiệm")

        tk.Label(c2, text="Trình độ", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        self.cb_td = ttk.Combobox(c2, values=["sinh_vien", "cu_nhan_su_pham", "thac_si", "giao_vien_truong"], state="readonly")
        self.cb_td.pack(fill=tk.X, pady=(2, 8))
        self.o_truong = self._tao_o(c2, "Trường đào tạo")
        self.o_nganh = self._tao_o(c2, "Chuyên ngành")

        # Khối dưới: Tải lên ảnh/file minh chứng (trái) & Đề xuất bổ sung chuyên môn (phải)
        luoi_duoi = tk.Frame(nd_edit, bg=GD.MAU_NEN)
        luoi_duoi.pack(fill=tk.BOTH, expand=True)
        luoi_duoi.grid_columnconfigure(0, weight=3, uniform="d")
        luoi_duoi.grid_columnconfigure(1, weight=2, uniform="d")
        luoi_duoi.grid_rowconfigure(0, weight=1)

        card_mc = tk.Frame(luoi_duoi, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_mc.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(card_mc, text="Tải lên Hình ảnh / Tệp Minh chứng (Bằng cấp, Chứng chỉ, CCCD...)",
                 font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))

        hang_mc = tk.Frame(card_mc, bg=GD.MAU_CARD)
        hang_mc.pack(fill=tk.X, pady=(0, 8))
        self.cb_loai_mc = ttk.Combobox(
            hang_mc,
            values=[
                "bang_cap - Bằng tốt nghiệp / Thẻ SV",
                "chung_chi_chuyen_mon - Chứng chỉ chuyên môn",
                "cccd - Ảnh CCCD / Định danh",
                "bo_sung_ho_so - Hồ sơ bổ sung khác",
            ],
            state="readonly", width=26,
        )
        self.cb_loai_mc.current(0)
        self.cb_loai_mc.pack(side=tk.LEFT, padx=(0, 6))
        self.o_gc_mc = ttk.Entry(hang_mc, width=22)
        self.o_gc_mc.insert(0, "Minh chứng bằng cấp / hồ sơ")
        self.o_gc_mc.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        GD.tao_nut(hang_mc, text="Chọn Ảnh / Tệp & Tải lên", icon="plus", command=self._chon_va_tai_tep,
                   mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=5).pack(side=tk.LEFT)

        self.bang_mc = BangCoHanhDong(
            card_mc,
            cot_cau_hinh=[
                {"ten": "Tên tệp", "weight": 2, "minsize": 160, "anchor": tk.W},
                {"ten": "Loại", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
                {"ten": "Trạng thái", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            ],
            cac_nut=[
                {"text": "Xem", "icon": "search", "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                 "on_click": lambda _i, mc: mo_xem_minh_chung(self._khung_cha, self._controller, mc)},
            ],
            on_bam_nut=lambda _i, mc: mo_xem_minh_chung(self._khung_cha, self._controller, mc),
            rong_thao_tac=90,
        )
        self.bang_mc._canvas.configure(height=135)
        self.bang_mc.pack(fill=tk.BOTH, expand=True)

        card_cm = tk.Frame(luoi_duoi, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_cm.grid(row=0, column=1, sticky="nsew")
        tk.Label(card_cm, text="Đăng ký Bổ sung Môn / Khối Giảng dạy",
                 font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))

        hang_cm = tk.Frame(card_cm, bg=GD.MAU_CARD)
        hang_cm.pack(fill=tk.X, pady=(0, 8))
        self.cb_mon = ttk.Combobox(hang_cm, state="readonly", width=15)
        self.cb_mon.pack(side=tk.LEFT, padx=(0, 6))
        self.cb_khoi = ttk.Combobox(hang_cm, state="readonly", width=15)
        self.cb_khoi.pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(hang_cm, text="Gửi đề xuất", icon="send", command=self._gui_de_xuat_cm,
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=10, pady=5).pack(side=tk.LEFT)

        self.bang_cm = BangCoHanhDong(
            card_cm,
            cot_cau_hinh=[
                {"ten": "Môn", "weight": 2, "minsize": 100, "anchor": tk.W},
                {"ten": "Khối", "weight": 1, "minsize": 75, "anchor": tk.CENTER},
                {"ten": "Xác minh", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            ],
            cac_nut=[],
            rong_thao_tac=10,
        )
        self.bang_cm._canvas.configure(height=135)
        self.bang_cm.pack(fill=tk.BOTH, expand=True)

        # ═══════════════════════════════════════════════════════
        # TAB 3: LỊCH KHẢ DỤNG CỦA TÔI
        # ═══════════════════════════════════════════════════════
        cc_lich = tk.Frame(tab_lich, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc_lich.pack(fill=tk.X, pady=(0, 12))

        tk.Label(cc_lich, text="Thứ:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_thu = ttk.Combobox(cc_lich, values=[f"{m} - {t}" for m, t in self.THU], state="readonly", width=16)
        self.cb_thu.current(0)
        self.cb_thu.pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(cc_lich, text="Ca học:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_ca = ttk.Combobox(cc_lich, state="readonly", width=26)
        self.cb_ca.pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(cc_lich, text="Trạng thái:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_tt_lich = ttk.Combobox(cc_lich, values=["san_sang", "tam_khoa"], state="readonly", width=12)
        self.cb_tt_lich.set("san_sang")
        self.cb_tt_lich.pack(side=tk.LEFT, padx=(0, 10))

        GD.tao_nut(cc_lich, text="➕ Cập nhật lịch khả dụng", command=self._cap_nhat_lich,
                   mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=14, pady=6).pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(cc_lich, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT)

        self.bang_lich = BangLichTuan(
            tab_lich,
            tieu_de="Lịch khả dụng trong tuần (nhấp vào thẻ ca để chọn nhanh)",
            theo_ngay=False,
            on_chon_the=self._khi_chon_lich_ranh,
        )
        self.bang_lich.pack(fill=tk.BOTH, expand=True)

    def _tao_dong_info(self, cha, nhan: str) -> tk.Label:
        hang = tk.Frame(cha, bg="#F8FAFC", pady=4)
        hang.pack(fill=tk.X)
        tk.Label(hang, text=nhan, width=18, anchor=tk.W, font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg="#F8FAFC").pack(side=tk.LEFT)
        lbl = tk.Label(hang, text="-", anchor=tk.W, font=(GD.FONT_CHINH, 10),
                       fg=GD.MAU_CHU_CHINH, bg="#F8FAFC")
        lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
        return lbl

    def _tao_o(self, cha, nhan):
        tk.Label(cha, text=nhan, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        e = ttk.Entry(cha)
        e.pack(fill=tk.X, pady=(2, 8))
        return e

    def tai_du_lieu(self):
        def _tai():
            kq_hs = self._controller.lay_ho_so_ca_nhan()
            kq_ca = self._controller.lay_danh_sach_ca_hoc()
            ma_gs = kq_hs["du_lieu"]["ma_gia_su"] if kq_hs.get("thanh_cong") and kq_hs.get("du_lieu") else None
            kq_lr = self._controller.lay_lich_ranh(ma_gs) if ma_gs else {"du_lieu": []}
            kq_mc = self._controller.lay_minh_chung_gs(ma_gs) if ma_gs else {"du_lieu": []}
            kq_cm = self._controller.lay_chuyen_mon(ma_gs) if ma_gs else {"du_lieu": []}
            kq_mon = self._controller.lay_danh_muc_mon()
            kq_khoi = self._controller.lay_danh_muc_khoi()
            try:
                if self._khung_cha.winfo_exists():
                    self._khung_cha.after(0, lambda: self._nap(kq_hs, kq_ca, kq_lr, kq_mc, kq_cm, kq_mon, kq_khoi))
            except tk.TclError:
                pass
        threading.Thread(target=_tai, daemon=True).start()

    def _nap(self, kq_hs, kq_ca, kq_lr, kq_mc=None, kq_cm=None, kq_mon=None, kq_khoi=None):
        if not self.nb.winfo_exists():
            return
        self._ds_ca = kq_ca.get("du_lieu") or []
        if self._ds_ca:
            self.cb_ca["values"] = [f"{c['ma_ca']} - {c['ten_ca']}" for c in self._ds_ca]
            self.cb_ca.current(0)

        self._ds_mon = (kq_mon or {}).get("du_lieu") or []
        if self._ds_mon:
            self.cb_mon["values"] = [f"{m['ma_mon']} - {m['ten_mon']}" for m in self._ds_mon]
            self.cb_mon.current(0)
        self._ds_khoi = (kq_khoi or {}).get("du_lieu") or []
        khoi_vals = ["Toàn cấp"] + [f"{k['ma_khoi']} - {k['ten_khoi']}" for k in self._ds_khoi]
        self.cb_khoi["values"] = khoi_vals
        self.cb_khoi.current(0)

        self._ds_mc = (kq_mc or {}).get("du_lieu") or []
        self.bang_mc.nap_du_lieu(
            self._ds_mc,
            row_ids=[str(m["ma_minh_chung"]) for m in self._ds_mc],
            values_fn=lambda m: (m["ten_tep"], m["loai_minh_chung"], m["trang_thai_duyet"]),
        )
        self._ds_cm = (kq_cm or {}).get("du_lieu") or []
        self.bang_cm.nap_du_lieu(
            self._ds_cm,
            row_ids=[str(c["ma_chuyen_mon"]) for c in self._ds_cm],
            values_fn=lambda c: (c["ten_mon"], c.get("ma_khoi") or "Toàn cấp", c["trang_thai_xac_minh"]),
        )

        hs = kq_hs.get("du_lieu")
        if hs:
            self._ho_so = hs
            self.lbl_info_ten.config(text=hs["ho_ten_gia_su"])
            self.lbl_info_ma.config(text=f"Mã gia sư: {hs['ma_gia_su']}")
            self.nhan_tt_hs.config(text=f"Trạng thái: {hs['ten_trang_thai']}")

            tt_bs = self.NHAN_BS.get(hs.get("trang_thai_bo_sung") or "binh_thuong", "Hồ sơ ổn định")
            self._tt_labels["ho_ten"].config(text=hs["ho_ten_gia_su"])
            self._tt_labels["sdt"].config(text=hs["so_dien_thoai"])
            self._tt_labels["email"].config(text=hs.get("email") or "-")
            self._tt_labels["trang_thai"].config(text=hs["ten_trang_thai"])
            self._tt_labels["bo_sung"].config(text=tt_bs)
            self._tt_labels["trinh_do"].config(text=self.NHAN_TRINH_DO.get(hs.get("trinh_do"), hs.get("trinh_do") or "-"))
            self._tt_labels["truong"].config(text=hs.get("truong_dao_tao") or "-")
            self._tt_labels["nganh"].config(text=hs.get("chuyen_nganh") or "-")
            self._tt_labels["kinh_nghiem"].config(text=f"{hs.get('kinh_nghiem_nam') or 0} năm")
            self._tt_labels["minh_chung"].config(text=f"{len(self._ds_mc)} tệp ({hs.get('so_minh_chung_cho', 0)} chờ duyệt)")
            self.lbl_ghi_chu_bs.config(
                text=f"⚠ Ghi chú từ Quản lý Gia sư: {hs['ghi_chu_bo_sung']}" if hs.get("ghi_chu_bo_sung") else ""
            )
            if hs.get("ghi_chu_bo_sung"):
                self.lbl_cb_edit.config(text=f"⚠ Yêu cầu bổ sung từ Quản lý Gia sư: {hs['ghi_chu_bo_sung']}")
                self.khung_cb_edit.pack(fill=tk.X, pady=(0, 8), before=self.o_ten.master.master.master)
            else:
                self.khung_cb_edit.pack_forget()

            for o, val in [(self.o_ten, hs["ho_ten_gia_su"]), (self.o_sdt, hs["so_dien_thoai"]),
                           (self.o_email, hs.get("email") or ""), (self.o_truong, hs.get("truong_dao_tao") or ""),
                           (self.o_nganh, hs.get("chuyen_nganh") or ""), (self.o_kn, str(hs.get("kinh_nghiem_nam") or 1))]:
                o.delete(0, tk.END)
                o.insert(0, val)
            self.cb_td.set(hs.get("trinh_do") or "sinh_vien")

        su_kien = []
        for lr in (kq_lr.get("du_lieu") or []):
            san_sang = lr.get("trang_thai") == "san_sang"
            su_kien.append({
                "tieu_de": f"{lr['ma_ca']} - {lr['ten_ca']}",
                "phu_de": f"Trạng thái: {lr['trang_thai']}",
                "thu_trong_tuan": lr["thu_trong_tuan"],
                "ma_ca": lr["ma_ca"],
                "mau": "xanh_la" if san_sang else "xam",
                "nhom": "chinh" if san_sang else "bu_nghi",
                "du_lieu_goc": lr,
            })
        self.bang_lich.nap_su_kien(su_kien, tu_nhay_den_tuan_co_lich=False)

    def _chon_va_tai_tep(self):
        duong_dan = filedialog.askopenfilename(
            parent=self._khung_cha,
            title="Chọn hình ảnh / tệp minh chứng hồ sơ",
            filetypes=[
                ("Ảnh & Tài liệu", "*.png *.jpg *.jpeg *.webp *.bmp *.pdf *.doc *.docx *.txt"),
                ("Hình ảnh", "*.png *.jpg *.jpeg *.webp *.bmp"),
                ("Tài liệu", "*.pdf *.doc *.docx *.txt"),
            ],
        )
        if not duong_dan:
            return
        kich_thuoc = os.path.getsize(duong_dan)
        if kich_thuoc > 5_200_000:
            messagebox.showwarning("Tệp quá lớn", "Vui lòng chọn tệp có dung lượng nhỏ hơn 5 MB.")
            return

        ten_tep = os.path.basename(duong_dan)
        ext = os.path.splitext(ten_tep)[1].lower()
        with open(duong_dan, "rb") as f:
            raw_bytes = f.read()

        # Tự tối ưu ảnh lớn trên Client để truyền qua TCP Socket nhanh & mượt
        if ext in (".png", ".jpg", ".jpeg", ".webp", ".bmp") and len(raw_bytes) > 450_000:
            try:
                import io
                from PIL import Image
                img = Image.open(io.BytesIO(raw_bytes))
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                img.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
                buf = io.BytesIO()
                img.save(buf, format="JPEG", quality=85, optimize=True)
                raw_bytes = buf.getvalue()
                if ext != ".jpg" and ext != ".jpeg":
                    ten_tep = os.path.splitext(ten_tep)[0] + ".jpg"
            except Exception:
                pass

        b64 = base64.b64encode(raw_bytes).decode("ascii")
        loai = self.cb_loai_mc.get().split(" - ")[0].strip()
        ghi_chu = self.o_gc_mc.get().strip()

        def _gui():
            kq = self._controller.dang_tai_minh_chung({
                "loai_minh_chung": loai,
                "ten_tep": ten_tep,
                "du_lieu_base64": b64,
                "ghi_chu": ghi_chu,
            })
            try:
                if self._khung_cha.winfo_exists():
                    self._khung_cha.after(0, lambda: _xong(kq))
            except tk.TclError:
                pass

        def _xong(kq):
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"])
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"])

        threading.Thread(target=_gui, daemon=True).start()

    def _gui_de_xuat_cm(self):
        if not self.cb_mon.get():
            return
        ma_mon = self.cb_mon.get().split(" - ")[0].strip()
        khoi_str = self.cb_khoi.get()
        ma_khoi = None if khoi_str == "Toàn cấp" else khoi_str.split(" - ")[0].strip()
        kq = self._controller.de_xuat_chuyen_mon(ma_mon, ma_khoi)
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])

    def _khi_chon_lich_ranh(self, lr: dict):
        ten_thu = dict(self.THU).get(lr.get("thu_trong_tuan", ""))
        if ten_thu:
            self.cb_thu.set(f"{lr['thu_trong_tuan']} - {ten_thu}")
        ca_str = f"{lr.get('ma_ca', '')} - {lr.get('ten_ca', '')}"
        if ca_str in list(self.cb_ca["values"]):
            self.cb_ca.set(ca_str)
        if lr.get("trang_thai") in ("san_sang", "tam_khoa"):
            self.cb_tt_lich.set(lr["trang_thai"])

    def _luu_ho_so(self):
        try:
            kn = int(self.o_kn.get().strip() or 1)
        except ValueError:
            messagebox.showwarning("Sai định dạng", "Kinh nghiệm phải là số!")
            return
        kq = self._controller.cap_nhat_ho_so_gs({
            "ho_ten_gia_su": self.o_ten.get().strip(),
            "so_dien_thoai": self.o_sdt.get().strip(),
            "email": self.o_email.get().strip(),
            "trinh_do": self.cb_td.get(),
            "truong_dao_tao": self.o_truong.get().strip(),
            "chuyen_nganh": self.o_nganh.get().strip(),
            "kinh_nghiem_nam": kn
        })
        messagebox.showinfo("Kết quả", kq["thong_bao"])
        self.tai_du_lieu()

    def _cap_nhat_lich(self):
        if not self._ho_so or not self.cb_ca.get():
            return
        kq = self._controller.cap_nhat_lich_ranh({
            "ma_gia_su": self._ho_so["ma_gia_su"],
            "thu_trong_tuan": self.cb_thu.get().split(" - ")[0],
            "ma_ca": self.cb_ca.get().split(" - ")[0],
            "trang_thai": self.cb_tt_lich.get()
        })
        messagebox.showinfo("Kết quả", kq["thong_bao"])
        self.tai_du_lieu()
