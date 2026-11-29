# =============================================================================
# CLIENT VIEW: THÙ LAO, HIỆU SUẤT & THÔNG BÁO - MAN_HINH_THU_LAO_HS.PY
# Gồm:
#   - Thù lao (Gia sư P7.3): Xem khoản thù lao & lịch sử chi trả
#   - Hiệu suất của tôi (Gia sư P2.4): Xem hiệu suất & khối lượng giảng dạy
#   - Thông báo (dùng chung cho Gia sư, Phụ huynh, Học viên)
# =============================================================================

import tkinter as tk
from tkinter import ttk
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.qlgs_gia_su_controller import QlgsGiaSuController
from client.models.phien_dang_nhap import PhienDangNhap
from client.utils import giao_dien as GD
from client.utils.bieu_tuong import lay_icon
from client.utils.bang_hanh_dong import BangCoHanhDong
from client.utils.dieu_huong_thong_bao import xac_dinh_menu_tu_thong_bao


class ManHinhThuLaoGS:
    """Xem khoản thù lao & lịch sử chi trả của Gia sư (P7.3)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = QlgsGiaSuController(ket_noi)
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc, text="🔄 Làm mới bảng lương", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)
        cot = ("Mã BL", "Tháng/Năm", "Số buổi dạy", "Tổng thù lao", "Thưởng", "Phạt", "Thực lĩnh", "Trạng thái", "Ngày chi trả")
        cuon = ttk.Scrollbar(card, orient=tk.VERTICAL)
        self.bang = ttk.Treeview(card, columns=cot, show="headings", yscrollcommand=cuon.set)
        for c, w in zip(cot, [95, 85, 85, 115, 95, 85, 115, 130, 105]):
            self.bang.heading(c, text=c)
            self.bang.column(c, width=w, anchor=tk.CENTER)
        cuon.config(command=self.bang.yview)
        self.bang.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        cuon.pack(side=tk.RIGHT, fill=tk.Y)

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_thu_lao()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        for i in self.bang.get_children():
            self.bang.delete(i)
        ds = kq.get("du_lieu") or []
        for bl in ds:
            self.bang.insert("", tk.END, values=(
                bl["ma_bang_luong"], bl["thang_nam"], bl["tong_so_buoi_day"],
                f"{bl['tong_thu_lao']:,.0f}đ", f"{bl['tien_thuong']:,.0f}đ",
                f"{bl['tien_phat']:,.0f}đ", f"{bl['thuc_linh']:,.0f}đ",
                bl["trang_thai"], bl.get("ngay_thanh_toan") or "-"
            ))
        self.nhan_tt.config(text=f"✓ {len(ds)} kỳ lương", fg=GD.MAU_XANH_LA)


class ManHinhHieuSuatCuaToi:
    """Xem hiệu suất & khối lượng giảng dạy của Gia sư (P2.4)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = QlgsGiaSuController(ket_noi)
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        self.khung_the = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        self.khung_the.pack(fill=tk.X, pady=(0, 14))
        self.lbl_lop = self._tao_the(self.khung_the, "book", "Số lớp đang dạy", "0", GD.PASTEL_TIM, "#5B21B6", 12)
        self.lbl_buoi = self._tao_the(self.khung_the, "calendar", "Số buổi hoàn thành", "0", GD.PASTEL_XANH, "#0369A1", 12)
        self.lbl_sao = self._tao_the(self.khung_the, "award", "Điểm CSAT TB", "5.00", GD.PASTEL_VANG, "#B45309", 12)
        self.lbl_dg = self._tao_the(self.khung_the, "users", "Lượt đánh giá", "0", GD.PASTEL_HONG, "#BE185D", 0)

    def _tao_the(self, cha, icon_name, td, gt, badge_bg, mau_chu, padx_r):
        the = tk.Frame(cha, bg=GD.MAU_CARD, highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        the.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, padx_r))
        tk.Frame(the, bg=mau_chu, width=4).pack(side=tk.LEFT, fill=tk.Y)
        nd = tk.Frame(the, bg=GD.MAU_CARD, padx=16, pady=14)
        nd.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        badge = tk.Frame(nd, bg=badge_bg, padx=7, pady=7)
        badge.pack(anchor=tk.W)
        ico = lay_icon(icon_name, size=18, mau=mau_chu)
        lbl_i = tk.Label(badge, image=ico, bg=badge_bg)
        lbl_i._icon_ref = ico
        lbl_i.pack()
        tk.Label(nd, text=td, font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(8, 2))
        lbl = tk.Label(nd, text=gt, font=(GD.FONT_CHINH, 18, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD)
        lbl.pack(anchor=tk.W)
        return lbl

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_hieu_suat()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        ds = kq.get("du_lieu") or []
        if ds:
            hs = ds[0]
            self.lbl_lop.config(text=str(hs["so_lop_phu_trach"]))
            self.lbl_buoi.config(text=str(hs["so_buoi_hoan_thanh"]))
            self.lbl_sao.config(text=f"{hs['diem_danh_gia_tb']:.2f} / 5")
            self.lbl_dg.config(text=str(hs["so_luot_danh_gia"]))


class ManHinhThongBaoChung:
    """Xem thông báo gửi tới tài khoản hiện tại, đánh dấu đã đọc & chuyển thẳng tới chức năng."""

    def __init__(self, khung_cha: tk.Frame, ket_noi, on_mo_chuc_nang: callable = None, on_cap_nhat_tb: callable = None):
        self._khung_cha = khung_cha
        self._controller = QlgsGiaSuController(ket_noi)
        self._on_mo_chuc_nang = on_mo_chuc_nang
        self._on_cap_nhat_tb = on_cap_nhat_tb
        self._ds_tb = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc, text="🔄 Làm mới thông báo", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT, padx=(0, 8))
        GD.tao_nut(cc, text="Đánh dấu tất cả đã đọc", icon="check", command=self._doc_tat_ca,
                   mau_nen="#ECFDF5", mau_chu="#047857", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        cau_hinh_cot = [
            {"ten": "Trạng thái", "weight": 0, "minsize": 85, "anchor": tk.CENTER},
            {"ten": "Tiêu đề", "weight": 2, "minsize": 190, "anchor": tk.W},
            {"ten": "Loại", "weight": 0, "minsize": 90, "anchor": tk.CENTER},
            {"ten": "Nội dung", "weight": 3, "minsize": 280, "anchor": tk.W},
            {"ten": "Ngày gửi", "weight": 1, "minsize": 125, "anchor": tk.CENTER},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cau_hinh_cot,
            cac_nut=[
                {"text": "Mở chức năng", "icon": "search", "mau_nen": GD.MAU_TIM_CHINH, "mau_chu": GD.MAU_CHU_TRANG,
                 "on_click": lambda _i, tb: self._mo_chuc_nang_tu_tb(tb)},
                {"text": "Đã đọc", "icon": "check", "mau_nen": "#ECFDF5", "mau_chu": "#047857",
                 "hien_khi": lambda tb: not bool(tb.get("da_doc")),
                 "on_click": lambda _i, tb: self._danh_dau_da_doc(tb)},
            ],
            on_chon_dong=lambda _i, tb: self._khi_chon_tb(tb),
            on_bam_nut=lambda _i, tb: self._mo_chuc_nang_tu_tb(tb),
            rong_thao_tac=215,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=10,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(
            card_ct,
            text="Nhấp 'Mở chức năng' (hoặc nhấp đúp vào dòng) để đánh dấu đã đọc và chuyển thẳng tới màn hình xử lý tương ứng.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT, wraplength=920
        )
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_thong_bao()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        if not getattr(self, "bang", None) or not self.bang.winfo_exists():
            return
        ds = kq.get("du_lieu") or []
        self._ds_tb = ds
        self.bang.nap_du_lieu(
            ds,
            row_ids=[str(tb["ma_thong_bao"]) for tb in ds],
            values_fn=lambda tb: (
                "Đã đọc" if tb.get("da_doc") else "● MỚI",
                tb["tieu_de"],
                tb["loai_thong_bao"],
                tb["noi_dung"],
                tb.get("ngay_gui") or "",
            ),
        )
        if ds:
            self.bang.chon_dong(0)
        so_moi = sum(1 for tb in ds if not tb.get("da_doc"))
        if so_moi > 0:
            self.nhan_tt.config(text=f"● {so_moi} thông báo mới / {len(ds)} tổng", fg="#DC2626")
        else:
            self.nhan_tt.config(text=f"✓ {len(ds)} thông báo (đã đọc hết)", fg=GD.MAU_XANH_LA)
        if self._on_cap_nhat_tb:
            self._on_cap_nhat_tb(ds)

    def _khi_chon_tb(self, tb: dict):
        if not tb:
            return
        muc_dich = xac_dinh_menu_tu_thong_bao(tb, PhienDangNhap.lay_the_hien().vai_tro)
        trang_thai = "Đã đọc" if tb.get("da_doc") else "CHƯA ĐỌC"
        self.nhan_ct.config(
            text=f"🔔 [{trang_thai}] {tb['tieu_de']} ({tb['loai_thong_bao']} · {tb.get('ngay_gui') or ''})  →  Mục liên quan: {muc_dich}\n{tb['noi_dung']}",
            fg="#DC2626" if not tb.get("da_doc") else GD.MAU_CHU_CHINH,
        )

    def _danh_dau_da_doc(self, tb: dict):
        if not tb:
            return
        self._controller.danh_dau_da_doc(tb["ma_thong_bao"])
        self.tai_du_lieu()

    def _doc_tat_ca(self):
        self._controller.danh_dau_da_doc(None)
        self.tai_du_lieu()

    def _mo_chuc_nang_tu_tb(self, tb: dict):
        if not tb:
            return
        if not tb.get("da_doc"):
            self._controller.danh_dau_da_doc(tb["ma_thong_bao"])
            tb["da_doc"] = 1
            if self._on_cap_nhat_tb and self._ds_tb:
                self._on_cap_nhat_tb(self._ds_tb)
        muc_dich = xac_dinh_menu_tu_thong_bao(tb, PhienDangNhap.lay_the_hien().vai_tro)
        if self._on_mo_chuc_nang:
            self._on_mo_chuc_nang(muc_dich)
        else:
            self.tai_du_lieu()

