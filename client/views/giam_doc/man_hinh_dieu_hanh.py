# =============================================================================
# CLIENT VIEW: GIÁM ĐỐC ĐIỀU HÀNH & 8 BIỂU ĐỒ QUẢN TRỊ - MAN_HINH_DIEU_HANH.PY
# Đủ 9 thao tác lá (P8):
#   - Dashboard điều hành: Theo dõi tổng quan hoạt động trung tâm + Duyệt bảng lương
#   - Thống kê & biểu đồ quản trị: Đủ 8 biểu đồ (Học viên, Gia sư, Lớp học,
#     Giảng dạy, Học phí & Công nợ, Thù lao, Hiệu suất GS, Phân công)
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.tai_chinh_giam_doc_controller import TaiChinhGiamDocController
from client.utils import giao_dien as GD
from client.utils.bieu_tuong import lay_icon
from client.utils.bang_hanh_dong import BangCoHanhDong


class ManHinhDashboardDieuHanh:
    """Dashboard điều hành tổng quan & Phê duyệt bảng lương (Giám Đốc P8)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = TaiChinhGiamDocController(ket_noi)
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        hang1 = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        hang1.pack(fill=tk.X, pady=(0, 12))
        self.lbl_hv = self._tao_the(hang1, "graduation", "Học viên đang học", "0", GD.PASTEL_TIM, "#5B21B6", 12)
        self.lbl_gs = self._tao_the(hang1, "user", "Gia sư chính thức", "0", GD.PASTEL_XANH, "#0369A1", 12)
        self.lbl_lop = self._tao_the(hang1, "book", "Lớp đang hoạt động", "0", GD.PASTEL_VANG, "#B45309", 0)

        hang2 = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        hang2.pack(fill=tk.X, pady=(0, 14))
        self.lbl_thu = self._tao_the(hang2, "wallet", "Doanh thu đã thu", "0đ", "#DCFCE7", "#15803D", 12)
        self.lbl_no = self._tao_the(hang2, "clipboard", "Công nợ phải thu", "0đ", GD.PASTEL_HONG, "#BE185D", 12)
        self.lbl_luong = self._tao_the(hang2, "award", "Tổng quỹ thù lao GS", "0đ", GD.PASTEL_TIM, "#5B21B6", 0)

        cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 10))
        khung_td = tk.Frame(cc, bg=GD.MAU_CARD)
        khung_td.pack(side=tk.LEFT)
        ico_bl = lay_icon("clipboard", size=18, mau=GD.MAU_TIM_CHINH)
        lbl_ico_bl = tk.Label(khung_td, image=ico_bl, bg=GD.MAU_CARD)
        lbl_ico_bl._icon_ref = ico_bl
        lbl_ico_bl.pack(side=tk.LEFT, padx=(0, 8))
        tk.Label(khung_td, text="Bảng lương gia sư & Phê duyệt Giám đốc", font=(GD.FONT_CHINH, 11, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT)
        GD.tao_nut(cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=12,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=[
                {"ten": "Mã BL", "weight": 1, "minsize": 90, "anchor": tk.CENTER},
                {"ten": "Gia sư", "weight": 2, "minsize": 150, "anchor": tk.W},
                {"ten": "Tháng", "weight": 1, "minsize": 75, "anchor": tk.CENTER},
                {"ten": "Số buổi", "weight": 1, "minsize": 70, "anchor": tk.CENTER},
                {"ten": "Tổng thù lao", "weight": 1, "minsize": 105, "anchor": tk.CENTER},
                {"ten": "Thực lĩnh", "weight": 1, "minsize": 105, "anchor": tk.CENTER},
                {"ten": "Trạng thái", "weight": 1, "minsize": 125, "anchor": tk.CENTER},
                {"ten": "Ngày duyệt", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            ],
            rong_thao_tac=230,
            cac_nut=[
                {
                    "text": "Duyệt lương",
                    "icon": "check",
                    "mau_nen": "#DCFCE7",
                    "mau_chu": "#15803D",
                    "hien_khi": lambda bl: bl.get("trang_thai") == "cho_giam_doc_duyet",
                    "on_click": lambda _i, bl: self._duyet_luong(bl.get("ma_bang_luong")),
                },
                {
                    "text": "Trả lại KT",
                    "icon": "x",
                    "mau_nen": "#FEF3C7",
                    "mau_chu": "#B45309",
                    "hien_khi": lambda bl: bl.get("trang_thai") == "cho_giam_doc_duyet",
                    "on_click": lambda _i, bl: self._tra_lai_luong(bl),
                },
            ],
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

    def _tao_the(self, cha, icon_name, td, gt, badge_bg, mau, padx_r):
        the = tk.Frame(cha, bg=GD.MAU_CARD, highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        the.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, padx_r))
        tk.Frame(the, bg=mau, width=4).pack(side=tk.LEFT, fill=tk.Y)
        noi_dung = tk.Frame(the, bg=GD.MAU_CARD, padx=16, pady=14)
        noi_dung.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        hang_tren = tk.Frame(noi_dung, bg=GD.MAU_CARD)
        hang_tren.pack(fill=tk.X)
        badge = tk.Frame(hang_tren, bg=badge_bg, padx=7, pady=7)
        badge.pack(side=tk.LEFT, padx=(0, 10))
        ico = lay_icon(icon_name, size=18, mau=mau)
        lbl_i = tk.Label(badge, image=ico, bg=badge_bg)
        lbl_i._icon_ref = ico
        lbl_i.pack()
        tk.Label(hang_tren, text=td, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)

        lbl = tk.Label(noi_dung, text=gt, font=(GD.FONT_CHINH, 18, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD)
        lbl.pack(anchor=tk.W, pady=(8, 0))
        return lbl

    def tai_du_lieu(self):
        def _tai():
            kq_tk = self._controller.lay_thong_ke_dieu_hanh()
            kq_bl = self._controller.lay_bang_luong()
            self._khung_cha.after(0, lambda: self._cap_nhat(kq_tk, kq_bl))
        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq_tk, kq_bl):
        tq = (kq_tk.get("du_lieu") or {}).get("tong_quan", {})
        self.lbl_hv.config(text=str(tq.get("tong_hv", 0)))
        self.lbl_gs.config(text=str(tq.get("tong_gs", 0)))
        self.lbl_lop.config(text=str(tq.get("tong_lop", 0)))
        self.lbl_thu.config(text=f"{tq.get('doanh_thu_da_thu', 0):,.0f}đ")
        self.lbl_no.config(text=f"{tq.get('cong_no_phai_thu', 0):,.0f}đ")
        self.lbl_luong.config(text=f"{tq.get('quy_luong_gs', 0):,.0f}đ")

        ds_bl = kq_bl.get("du_lieu") or []
        nhan_bl = {
            "cho_ke_toan_lap": "KT đang lập lại",
            "cho_giam_doc_duyet": "Chờ GĐ duyệt",
            "da_duyet": "Đã duyệt",
            "da_thanh_toan": "Đã chi trả",
            "da_chi_tra": "Đã chi trả",
        }
        if self.bang.winfo_exists():
            self.bang.nap_du_lieu(
                ds_bl,
                row_ids=[bl["ma_bang_luong"] for bl in ds_bl],
                values_fn=lambda bl: (
                    bl["ma_bang_luong"], bl["ho_ten_gia_su"], bl["thang_nam"], bl["tong_so_buoi_day"],
                    f"{bl['tong_thu_lao']:,.0f}đ", f"{bl['thuc_linh']:,.0f}đ",
                    nhan_bl.get(bl["trang_thai"], bl["trang_thai"]), bl.get("ngay_duyet") or "-"
                ),
            )

    def _duyet_luong(self, ma_bl=None):
        if not ma_bl:
            sel = self.bang.selection()
            ma_bl = sel[0] if sel else None
        if not ma_bl:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn 1 bảng lương để phê duyệt.")
            return
        kq = self._controller.duyet_bang_luong(ma_bl)
        messagebox.showinfo("Kết quả", kq["thong_bao"])
        self.tai_du_lieu()

    def _tra_lai_luong(self, bl: dict):
        if not bl:
            return
        ma_bl = bl.get("ma_bang_luong")
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Trả lại bảng lương — {ma_bl}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Trả lại {ma_bl} ({bl.get('ho_ten_gia_su')}) cho Kế toán tính lại",
                 font=(GD.FONT_CHINH, 11, "bold"), fg="#B45309", bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        tk.Label(khung, text="Lý do cần đối soát / tính lại (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ly_do = ttk.Entry(khung)
        o_ly_do.pack(fill=tk.X, pady=(4, 14))

        def _luu():
            ly_do = o_ly_do.get().strip()
            if not ly_do:
                messagebox.showwarning("Thiếu lý do", "Vui lòng nhập lý do để Kế toán chỉnh sửa chính xác.", parent=cs)
                return
            kq = self._controller.duyet_bang_luong(ma_bl, chap_nhan=False, ghi_chu=ly_do)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Xác nhận Trả lại Kế toán", icon="x", command=_luu,
                   mau_nen="#D97706", mau_chu=GD.MAU_CHU_TRANG, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 440)


class ManHinhBieuDoQuanTri:
    """Thống kê & 8 Biểu đồ quản trị vẽ bằng Canvas Light Theme (Giám Đốc P8)."""

    DANH_SACH_BIEU_DO = [
        ("bieu_do_hoc_vien",     "1. Biểu đồ Học viên theo Khối lớp"),
        ("bieu_do_gia_su",       "2. Biểu đồ Gia sư theo Trình độ"),
        ("bieu_do_lop_hoc",      "3. Biểu đồ Lớp học theo Môn"),
        ("bieu_do_giang_day",    "4. Biểu đồ Hoạt động giảng dạy (Buổi học)"),
        ("bieu_do_hoc_phi",      "5. Biểu đồ Học phí & Công nợ (VNĐ)"),
        ("bieu_do_thu_lao",      "6. Biểu đồ Thù lao gia sư (VNĐ)"),
        ("bieu_do_hieu_suat_gs", "7. Biểu đồ Hiệu suất Gia sư (CSAT)"),
        ("bieu_do_phan_cong",    "8. Biểu đồ Tình hình phân công")
    ]

    MAU_COT = ["#5B21B6", "#7C3AED", "#8B5CF6", "#A78BFA", "#10B981", "#3B82F6", "#F59E0B"]

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = TaiChinhGiamDocController(ket_noi)
        self._du_lieu = {}
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))
        tk.Label(cc, text="Chọn biểu đồ:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 8))
        self.cb_bd = ttk.Combobox(cc, values=[t for _, t in self.DANH_SACH_BIEU_DO], state="readonly", width=42)
        self.cb_bd.current(0)
        self.cb_bd.pack(side=tk.LEFT, padx=(0, 8))
        self.cb_bd.bind("<<ComboboxSelected>>", lambda e: self._ve_bieu_do_chi_tiet())
        GD.tao_nut(cc, text="🔄 Cập nhật số liệu", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT)

        khung_chinh = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        khung_chinh.pack(fill=tk.BOTH, expand=True)

        # Trái: Canvas vẽ biểu đồ cột lớn
        card_cv = tk.Frame(khung_chinh, bg=GD.MAU_CARD, padx=16, pady=16,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_cv.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))
        self.lbl_ten_bd = tk.Label(card_cv, text="", font=(GD.FONT_CHINH, 12, "bold"),
                                   fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD)
        self.lbl_ten_bd.pack(anchor=tk.W, pady=(0, 8))
        self.canvas = tk.Canvas(card_cv, bg=GD.MAU_CARD, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda e: self._ve_bieu_do_chi_tiet())

        # Phải: Bảng số liệu chi tiết của biểu đồ đang chọn
        card_tb = tk.Frame(khung_chinh, bg=GD.MAU_CARD, padx=14, pady=14, width=320,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_tb.pack(side=tk.RIGHT, fill=tk.Y)
        card_tb.pack_propagate(False)
        tk.Label(card_tb, text="Số liệu chi tiết", font=(GD.FONT_CHINH, 11, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        cot = ("Danh mục", "Giá trị")
        self.bang = ttk.Treeview(card_tb, columns=cot, show="headings")
        self.bang.heading("Danh mục", text="Danh mục")
        self.bang.heading("Giá trị", text="Giá trị")
        self.bang.column("Danh mục", width=170, anchor=tk.W)
        self.bang.column("Giá trị", width=110, anchor=tk.CENTER)
        self.bang.pack(fill=tk.BOTH, expand=True)

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_thong_ke_dieu_hanh()
            self._khung_cha.after(0, lambda: self._nap(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _nap(self, kq):
        self._du_lieu = kq.get("du_lieu") or {}
        self._ve_bieu_do_chi_tiet()

    def _ve_bieu_do_chi_tiet(self):
        idx = self.cb_bd.current()
        if idx < 0:
            return
        khoa, tieu_de = self.DANH_SACH_BIEU_DO[idx]
        self.lbl_ten_bd.config(text=tieu_de)
        ds = self._du_lieu.get(khoa, [])

        for i in self.bang.get_children():
            self.bang.delete(i)
        for d in ds:
            gt = f"{d['gia_tri']:,.0f}" if d["gia_tri"] >= 100 else f"{d['gia_tri']:g}"
            self.bang.insert("", tk.END, values=(d["nhan"], gt))

        self.canvas.delete("all")
        w = max(self.canvas.winfo_width(), 450)
        h = max(self.canvas.winfo_height(), 320)
        if not ds:
            self.canvas.create_text(w // 2, h // 2, text="Chưa có dữ liệu thống kê", fill=GD.MAU_CHU_PHU, font=(GD.FONT_CHINH, 12))
            return

        pad_l, pad_r, pad_t, pad_b = 60, 30, 30, 60
        max_val = max(d["gia_tri"] for d in ds) or 1
        chart_w = w - pad_l - pad_r
        chart_h = h - pad_t - pad_b

        # Vẽ trục & lưới ngang
        for i in range(5):
            y = pad_t + chart_h * i / 4
            self.canvas.create_line(pad_l, y, w - pad_r, y, fill=GD.MAU_VIEN, dash=(4, 4))
            val_moc = max_val * (4 - i) / 4
            txt_moc = f"{val_moc/1000000:.1f}M" if val_moc >= 1000000 else (f"{val_moc:,.0f}" if val_moc >= 100 else f"{val_moc:.1f}")
            self.canvas.create_text(pad_l - 8, y, text=txt_moc, anchor=tk.E, fill=GD.MAU_CHU_PHU, font=(GD.FONT_CHINH, 8))

        n = len(ds)
        buoc = chart_w / n
        rong_cot = min(65, buoc * 0.55)
        for idx_c, d in enumerate(ds):
            cx = pad_l + buoc * (idx_c + 0.5)
            cao = (d["gia_tri"] / max_val) * chart_h
            x1, x2 = cx - rong_cot / 2, cx + rong_cot / 2
            y1, y2 = pad_t + chart_h - cao, pad_t + chart_h
            mau = self.MAU_COT[idx_c % len(self.MAU_COT)]
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=mau, outline="")
            gt = f"{d['gia_tri']:,.0f}" if d["gia_tri"] >= 100 else f"{d['gia_tri']:g}"
            self.canvas.create_text(cx, y1 - 10, text=gt, fill=GD.MAU_CHU_CHINH, font=(GD.FONT_CHINH, 9, "bold"))
            nhan = str(d["nhan"])[:16]
            self.canvas.create_text(cx, y2 + 18, text=nhan, fill=GD.MAU_CHU_PHU, font=(GD.FONT_CHINH, 9))

