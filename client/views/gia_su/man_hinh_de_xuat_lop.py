# =============================================================================
# CLIENT VIEW: ĐỀ XUẤT NHẬN LỚP & LỚP CỦA TÔI - MAN_HINH_DE_XUAT_LOP.PY
# Đủ chức năng theo sơ đồ 01/10:
#   - Đề xuất nhận lớp (P5): Xem DS đề xuất, Xem chi tiết, Phản hồi đề xuất
#   - Lớp của tôi (P4/P5): Xem DS lớp, Xem chi tiết lớp
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.qlgs_gia_su_controller import QlgsGiaSuController
from client.utils import giao_dien as GD
from client.utils.bang_hanh_dong import BangCoHanhDong


_NHAN_TRANG_THAI_PC = {
    "de_xuat_cho_xac_nhan": "Chờ xác nhận",
    "dang_phu_trach": "Đang phụ trách",
    "tu_choi": "Đã từ chối",
    "da_ket_thuc": "Đã kết thúc",
    "da_thay_the": "Đã thay thế",
}


class ManHinhDeXuatNhanLop:
    """Màn hình Đề xuất nhận lớp của Gia sư (P5) — nút Xem chi tiết, Đồng ý, Từ chối nằm trong từng hàng."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = QlgsGiaSuController(ket_noi)
        self._ds_pc = []
        self._ma_gs = None
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        for w in self._khung_cha.winfo_children():
            if getattr(w, "_la_khung_noi_dx", False):
                w.destroy()

        self._khung_noi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        self._khung_noi._la_khung_noi_dx = True
        self._khung_noi.pack(fill=tk.BOTH, expand=True)

        cc = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))

        GD.tao_nut(cc, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=14, pady=12,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        cau_hinh_cot = [
            {"ten": "ID", "weight": 0, "minsize": 50, "anchor": tk.CENTER},
            {"ten": "Mã lớp", "weight": 1, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Tên lớp", "weight": 3, "minsize": 200, "anchor": tk.W},
            {"ten": "Thù lao thỏa thuận", "weight": 1, "minsize": 120, "anchor": tk.CENTER},
            {"ten": "Ngày đề xuất", "weight": 1, "minsize": 135, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 125, "anchor": tk.CENTER},
        ]
        cac_nut = [
            {"text": "Xem chi tiết", "icon": "search", "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
             "on_click": lambda _i, pc: self._mo_chi_tiet_de_xuat(pc)},
            {"text": "Đồng ý", "icon": "check", "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
             "hien_khi": lambda pc: pc.get("trang_thai") == "de_xuat_cho_xac_nhan",
             "on_click": lambda _i, pc: self._phan_hoi_dong(pc, True)},
            {"text": "Từ chối", "icon": "close", "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
             "hien_khi": lambda pc: pc.get("trang_thai") == "de_xuat_cho_xac_nhan",
             "on_click": lambda _i, pc: self._phan_hoi_dong(pc, False)},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cau_hinh_cot,
            cac_nut=cac_nut,
            on_chon_dong=lambda _i, pc: self._khi_chon_dong(pc),
            on_bam_nut=lambda _i, pc: self._mo_chi_tiet_de_xuat(pc),
            rong_thao_tac=290,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(
            card_ct, text="Nhấp 'Xem chi tiết', 'Đồng ý' hoặc 'Từ chối' ngay trong cột Thao tác của từng đề xuất.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT
        )
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        def _tai():
            hs = self._controller.lay_ho_so_ca_nhan().get("du_lieu")
            self._ma_gs = hs["ma_gia_su"] if hs else None
            kq = self._controller.lay_danh_sach_phan_cong()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        if not self.bang.winfo_exists():
            return
        tat_ca = kq.get("du_lieu") or []
        self._ds_pc = [x for x in tat_ca if (not self._ma_gs or x["ma_gia_su"] == self._ma_gs)]
        self.bang.nap_du_lieu(
            self._ds_pc,
            row_ids=[str(pc["ma_phan_cong"]) for pc in self._ds_pc],
            values_fn=lambda pc: (
                pc["ma_phan_cong"], pc["ma_lop"], pc["ten_lop"],
                f"{pc['muc_thu_lao_thoa_thuan']:,.0f}đ", pc.get("ngay_de_xuat") or "-",
                _NHAN_TRANG_THAI_PC.get(pc.get("trang_thai"), pc.get("trang_thai") or "-"),
            ),
        )
        if self._ds_pc:
            self.bang.chon_dong(0)
        self.nhan_tt.config(text=f"✓ {len(self._ds_pc)} đề xuất / phân công", fg=GD.MAU_XANH_LA)

    def _khi_chon_dong(self, pc: dict):
        tt_nhan = _NHAN_TRANG_THAI_PC.get(pc.get("trang_thai"), pc.get("trang_thai") or "-")
        self.nhan_ct.config(
            text=f"• Đề xuất #{pc['ma_phan_cong']} — Lớp: {pc['ten_lop']} ({pc['ma_lop']})\n"
                 f"• Thù lao thỏa thuận: {pc['muc_thu_lao_thoa_thuan']:,.0f} VNĐ/ca | Trạng thái: {tt_nhan}",
            fg=GD.MAU_CHU_CHINH
        )

    def _mo_chi_tiet_de_xuat(self, pc: dict):
        ds_lop = self._controller.lay_danh_sach_lop().get("du_lieu") or []
        lop = next((l for l in ds_lop if l.get("ma_lop") == pc.get("ma_lop")), {})

        self._khung_noi.destroy()
        self._khung_noi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        self._khung_noi._la_khung_noi_dx = True
        self._khung_noi.pack(fill=tk.BOTH, expand=True)

        bar = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=12,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        bar.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(bar, text="← Quay lại danh sách đề xuất", command=self._quay_lai,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        tk.Label(bar, text=f"Chi tiết đề xuất nhận lớp #{pc['ma_phan_cong']}", font=(GD.FONT_CHINH, 11, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=14)
        tt_ma = pc.get("trang_thai") or ""
        tt_nhan = _NHAN_TRANG_THAI_PC.get(tt_ma, tt_ma or "-")
        tk.Label(bar, text=tt_nhan, font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_TIM_NHAT, padx=10, pady=4).pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=26, pady=22,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)
        tk.Label(card, text=pc["ten_lop"], font=(GD.FONT_CHINH, 15, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))
        tk.Frame(card, bg=GD.MAU_VIEN, height=1).pack(fill=tk.X, pady=(6, 14))

        for nhan, gt in [
            ("Mã đề xuất / phân công:", f"#{pc['ma_phan_cong']}"),
            ("Mã lớp:", pc.get("ma_lop") or "-"),
            ("Môn / Khối:", f"{lop.get('ma_mon', '-')} — {lop.get('ma_khoi', '-')}" if lop else "-"),
            ("Sĩ số tối đa:", str(lop.get("si_so_toi_da", "-")) if lop else "-"),
            ("Ngày khai giảng:", lop.get("ngay_khai_giang") or "-" if lop else "-"),
            ("Thù lao thỏa thuận:", f"{pc['muc_thu_lao_thoa_thuan']:,.0f} VNĐ / ca"),
            ("Ngày đề xuất:", pc.get("ngay_de_xuat") or "-"),
            ("Ngày chính thức:", pc.get("ngay_phan_cong_chinh_thuc") or "-"),
            ("Trạng thái hiện tại:", tt_nhan),
            ("Lý do từ chối (nếu có):", pc.get("ly_do_tu_choi") or "-"),
        ]:
            hang = tk.Frame(card, bg=GD.MAU_CARD, pady=4)
            hang.pack(fill=tk.X)
            tk.Label(hang, text=nhan, width=24, anchor=tk.W, font=(GD.FONT_CHINH, 9, "bold"),
                     fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(hang, text=gt, anchor=tk.W, font=(GD.FONT_CHINH, 10),
                     fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, fill=tk.X, expand=True)

        hang_btn = tk.Frame(card, bg=GD.MAU_CARD)
        hang_btn.pack(anchor=tk.W, pady=(18, 0))
        if tt_ma == "de_xuat_cho_xac_nhan":
            GD.tao_nut(hang_btn, text="✅ Đồng ý nhận lớp", command=lambda: self._phan_hoi_dong(pc, True),
                       mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=10, padx=16, pady=8).pack(side=tk.LEFT, padx=(0, 10))
            GD.tao_nut(hang_btn, text="❌ Từ chối đề xuất", command=lambda: self._phan_hoi_dong(pc, False),
                       mau_nen="#FEE2E2", mau_chu="#DC2626", font_size=10, padx=16, pady=8).pack(side=tk.LEFT)
        else:
            thong_diep_tt = {
                "dang_phu_trach": "✓ Bạn đã xác nhận nhận lớp và đang phụ trách lớp này.",
                "tu_choi": "✗ Bạn đã từ chối đề xuất nhận lớp này.",
                "da_ket_thuc": "Đề xuất / phân công này đã kết thúc.",
                "da_thay_the": "Lớp đã được điều phối sang gia sư khác.",
            }.get(tt_ma, f"Đề xuất đã được xử lý ({tt_nhan}).")
            mau_bg_tb = "#ECFDF5" if tt_ma == "dang_phu_trach" else ("#FEF2F2" if tt_ma == "tu_choi" else "#F3F4F6")
            mau_fg_tb = "#047857" if tt_ma == "dang_phu_trach" else ("#B91C1C" if tt_ma == "tu_choi" else GD.MAU_CHU_PHU)
            tk.Label(hang_btn, text=thong_diep_tt, font=(GD.FONT_CHINH, 10, "bold"),
                     fg=mau_fg_tb, bg=mau_bg_tb, padx=14, pady=8).pack(side=tk.LEFT)

    def _quay_lai(self):
        self._xay_dung_giao_dien()
        self.tai_du_lieu()

    def _phan_hoi_dong(self, pc: dict, chap_nhan: bool):
        if pc.get("trang_thai") != "de_xuat_cho_xac_nhan":
            messagebox.showwarning("Không thể thao tác", "Đề xuất này đã được xử lý trước đó.")
            return
        ly_do = ""
        if not chap_nhan:
            ly_do = simpledialog.askstring("Lý do từ chối", f"Nhập lý do từ chối lớp {pc['ten_lop']}:", parent=self._khung_cha)
            if ly_do is None:
                return
        kq = self._controller.phan_hoi_de_xuat(int(pc["ma_phan_cong"]), chap_nhan, ly_do or "")
        messagebox.showinfo("Kết quả", kq["thong_bao"])
        self._quay_lai()


class ManHinhLopCuaToi:
    """Màn hình Lớp của tôi (Gia sư P4/P5): Xem danh sách lớp & chi tiết lớp phụ trách."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = QlgsGiaSuController(ket_noi)
        self._ds_lop = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        for w in self._khung_cha.winfo_children():
            if getattr(w, "_la_khung_noi_gs_lop", False):
                w.destroy()

        self._khung_noi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        self._khung_noi._la_khung_noi_gs_lop = True
        self._khung_noi.pack(fill=tk.BOTH, expand=True)

        cc = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=14, pady=12,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 12))
        cau_hinh_cot = [
            {"ten": "Mã lớp", "weight": 1, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "Tên lớp", "weight": 3, "minsize": 200, "anchor": tk.W},
            {"ten": "Môn", "weight": 1, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Khối", "weight": 1, "minsize": 85, "anchor": tk.CENTER},
            {"ten": "Sĩ số tối đa", "weight": 1, "minsize": 85, "anchor": tk.CENTER},
            {"ten": "Thù lao/ca", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Khai giảng", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cau_hinh_cot,
            tieu_de_nut="Xem chi tiết",
            icon_nut="search",
            on_chon_dong=lambda _i, l: self._khi_chon_dong(l),
            on_bam_nut=lambda _i, l: self._mo_chi_tiet_lop(l),
            rong_thao_tac=130,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(card_ct, text="Nhấp 'Xem chi tiết' ở cột Thao tác trong bảng để xem thông tin chi tiết lớp học.",
                                font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT)
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        def _tai():
            hs = self._controller.lay_ho_so_ca_nhan().get("du_lieu")
            ma_gs = hs["ma_gia_su"] if hs else None
            ds_pc = self._controller.lay_danh_sach_phan_cong().get("du_lieu") or []
            lop_cua_gs = {pc["ma_lop"] for pc in ds_pc if (not ma_gs or pc["ma_gia_su"] == ma_gs) and pc["trang_thai"] == "dang_phu_trach"}
            ds_lop = self._controller.lay_danh_sach_lop().get("du_lieu") or []
            ket_qua = [l for l in ds_lop if l["ma_lop"] in lop_cua_gs] if ma_gs else ds_lop
            self._khung_cha.after(0, lambda: self._hien_thi(ket_qua))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, ds):
        if not self.bang.winfo_exists():
            return
        self._ds_lop = ds
        self.bang.nap_du_lieu(
            ds,
            row_ids=[l["ma_lop"] for l in ds],
            values_fn=lambda l: (
                l["ma_lop"], l["ten_lop"], l["ma_mon"], l["ma_khoi"],
                l["si_so_toi_da"], f"{l['don_gia_thu_lao_gs']:,.0f}đ",
                l.get("ngay_khai_giang") or "-", l["ten_trang_thai"]
            ),
        )
        if ds:
            self.bang.chon_dong(0)
        self.nhan_tt.config(text=f"✓ Đang phụ trách {len(ds)} lớp", fg=GD.MAU_XANH_LA)

    def _khi_chon_dong(self, l: dict):
        self.nhan_ct.config(
            text=f"• Lớp: {l['ten_lop']} ({l['ma_lop']}) | Môn {l['ma_mon']} - Khối {l['ma_khoi']}\n"
                 f"• Sĩ số tối đa: {l['si_so_toi_da']} | Thù lao: {l['don_gia_thu_lao_gs']:,.0f}đ/ca | Trạng thái: {l['ten_trang_thai']}",
            fg=GD.MAU_CHU_CHINH
        )

    def _mo_chi_tiet_lop(self, l: dict | None = None):
        if not self._ds_lop:
            messagebox.showinfo("Chưa có dữ liệu", "Bạn chưa phụ trách lớp học nào.")
            return
        if l is None:
            sel = self.bang.selection()
            l = next((x for x in self._ds_lop if x["ma_lop"] == sel[0]), None) if sel else (self._ds_lop[0] if len(self._ds_lop) == 1 else None)
        if not l:
            messagebox.showwarning("Chưa chọn lớp", "Vui lòng chọn 1 lớp trong bảng trước khi xem chi tiết.")
            return

        ds_hv = self._controller.lay_hoc_vien_trong_lop(l["ma_lop"]).get("du_lieu") or []
        self._khung_noi.destroy()
        self._khung_noi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        self._khung_noi._la_khung_noi_gs_lop = True
        self._khung_noi.pack(fill=tk.BOTH, expand=True)

        bar = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=12,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        bar.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(bar, text="← Quay lại danh sách lớp", command=self._quay_lai_danh_sach,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        tk.Label(bar, text=f"Chi tiết lớp học — {l['ma_lop']}", font=(GD.FONT_CHINH, 11, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=14)
        tk.Label(bar, text=l.get("ten_trang_thai") or "-", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_TIM_NHAT, padx=10, pady=4).pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=26, pady=20,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.X, pady=(0, 12))
        tk.Label(card, text=l["ten_lop"], font=(GD.FONT_CHINH, 15, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))
        tk.Label(
            card,
            text=f"• Mã lớp: {l['ma_lop']}   |   Môn: {l['ma_mon']}   |   Khối: {l['ma_khoi']}   |   Sĩ số tối đa: {l['si_so_toi_da']}\n"
                 f"• Thù lao gia sư: {l['don_gia_thu_lao_gs']:,.0f} VNĐ/ca   |   Khai giảng: {l.get('ngay_khai_giang') or '-'}   |   Số học viên hiện tại: {len(ds_hv)}",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT
        ).pack(anchor=tk.W)

        card_hv = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=14,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_hv.pack(fill=tk.BOTH, expand=True)
        tk.Label(card_hv, text=f"Danh sách học viên trong lớp ({len(ds_hv)})",
                 font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        cot_hv = ("Mã HV", "Họ tên học viên", "Trường học", "Ngày tham gia", "Trạng thái học")
        bang_hv = ttk.Treeview(card_hv, columns=cot_hv, show="headings", height=6)
        for c, w in zip(cot_hv, [90, 200, 220, 120, 130]):
            bang_hv.heading(c, text=c)
            bang_hv.column(c, width=w, anchor=tk.W if w > 150 else tk.CENTER)
        for hv in ds_hv:
            bang_hv.insert("", tk.END, values=(
                hv.get("ma_hoc_vien", ""), hv.get("ho_ten_hoc_vien", ""),
                hv.get("truong_hoc") or "-", hv.get("ngay_tham_gia") or "-", hv.get("trang_thai_hoc", "")
            ))
        bang_hv.pack(fill=tk.BOTH, expand=True)

    def _quay_lai_danh_sach(self):
        self._xay_dung_giao_dien()
        self.tai_du_lieu()

