# =============================================================================
# CLIENT VIEW: CHUYÊN MÔN & HIỆU SUẤT GIA SƯ (QLGS) - MAN_HINH_CHUYEN_MON_HS.PY
# Đủ chức năng theo sơ đồ 01/10 (P2.2 & P2.4), thao tác đặt trực tiếp trên từng hàng:
#   - Chuyên môn gia sư (P2.2): Lọc trạng thái, Xem chi tiết, Xác nhận, Từ chối ngay trên hàng
#   - Hiệu suất gia sư (P2.4): Xem hiệu suất thực tế, Chi tiết & Lịch sử giảng dạy ngay trên hàng
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.qlgs_gia_su_controller import QlgsGiaSuController
from client.utils import giao_dien as GD
from client.utils.bang_hanh_dong import BangCoHanhDong
from client.utils.xem_minh_chung import mo_xem_minh_chung


class ManHinhChuyenMonGS:
    """Xem & Xác nhận chuyên môn giảng dạy của Gia sư (P2.2)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = QlgsGiaSuController(ket_noi)
        self._tat_ca_cm = []
        self._ds_loc = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(cc, text="Xác minh:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc = ttk.Combobox(
            cc, values=["Tất cả", "cho_xac_minh", "da_xac_minh", "tu_choi"],
            state="readonly", width=16,
        )
        self.cb_loc.set("Tất cả")
        self.cb_loc.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_loc.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_bo_loc())

        tk.Label(cc, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim = ttk.Entry(cc, width=22)
        self.o_tim.pack(side=tk.LEFT, padx=(0, 10))
        self.o_tim.bind("<KeyRelease>", lambda _e: self._ap_dung_bo_loc())

        GD.tao_nut(cc, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        cau_hinh_cot = [
            {"ten": "ID", "weight": 0, "minsize": 50, "anchor": tk.CENTER},
            {"ten": "Mã GS", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Họ tên gia sư", "weight": 2, "minsize": 165, "anchor": tk.W},
            {"ten": "Mã môn", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Tên môn", "weight": 1, "minsize": 120, "anchor": tk.W},
            {"ten": "Khối phụ trách", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Trạng thái xác minh", "weight": 1, "minsize": 125, "anchor": tk.CENTER},
        ]
        cac_nut = [
            {"text": "Chi tiết", "icon": "search", "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
             "on_click": lambda _i, cm: self._mo_chi_tiet(cm)},
            {"text": "Xác nhận", "icon": "check", "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
             "hien_khi": lambda cm: cm.get("trang_thai_xac_minh") in ("cho_xac_minh", "tu_choi"),
             "on_click": lambda _i, cm: self._xac_nhan(cm, "da_xac_minh")},
            {"text": "Từ chối", "icon": "close", "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
             "hien_khi": lambda cm: cm.get("trang_thai_xac_minh") == "cho_xac_minh",
             "on_click": lambda _i, cm: self._xac_nhan(cm, "tu_choi")},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cau_hinh_cot,
            cac_nut=cac_nut,
            on_chon_dong=lambda _i, cm: self._khi_chon(cm),
            on_bam_nut=lambda _i, cm: self._mo_chi_tiet(cm),
            rong_thao_tac=275,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=10,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(
            card_ct,
            text="Nút 'Xác nhận' / 'Từ chối' chỉ hiển thị ở chuyên môn mới đề xuất hoặc cần duyệt lại. Nhấp 'Chi tiết' để xem minh chứng của gia sư.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT, wraplength=920
        )
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_chuyen_mon()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        if not getattr(self, "bang", None) or not self.bang.winfo_exists():
            return
        self._tat_ca_cm = kq.get("du_lieu") or []
        self._ap_dung_bo_loc()

    def _ap_dung_bo_loc(self):
        if not getattr(self, "bang", None) or not self.bang.winfo_exists():
            return
        loc = self.cb_loc.get()
        tu_khoa = self.o_tim.get().strip().lower()
        ds = []
        for cm in self._tat_ca_cm:
            if loc != "Tất cả" and cm.get("trang_thai_xac_minh") != loc:
                continue
            if tu_khoa:
                chuoi = f"{cm.get('ma_gia_su','')} {cm.get('ho_ten_gia_su','')} {cm.get('ma_mon','')} {cm.get('ten_mon','')} {cm.get('ma_khoi','')}".lower()
                if tu_khoa not in chuoi:
                    continue
            ds.append(cm)
        self._ds_loc = ds
        self.bang.nap_du_lieu(
            self._ds_loc,
            row_ids=[str(cm["ma_chuyen_mon"]) for cm in self._ds_loc],
            values_fn=lambda cm: (
                cm["ma_chuyen_mon"], cm["ma_gia_su"], cm["ho_ten_gia_su"],
                cm["ma_mon"], cm["ten_mon"], cm.get("ma_khoi") or "Toàn cấp", cm["trang_thai_xac_minh"]
            ),
        )
        if self._ds_loc:
            self.bang.chon_dong(0)
        self.nhan_tt.config(text=f"✓ {len(self._ds_loc)}/{len(self._tat_ca_cm)} chuyên môn", fg=GD.MAU_XANH_LA)

    def _khi_chon(self, cm: dict):
        if not cm:
            return
        self.nhan_ct.config(
            text=f"• Chuyên môn #{cm['ma_chuyen_mon']} — Gia sư {cm['ho_ten_gia_su']} ({cm['ma_gia_su']})\n"
                 f"• Môn giảng dạy: {cm['ten_mon']} ({cm['ma_mon']}) | Khối: {cm.get('ma_khoi') or 'Toàn cấp'} | Trạng thái: {cm['trang_thai_xac_minh']}",
            fg=GD.MAU_CHU_CHINH
        )

    def _mo_chi_tiet(self, cm: dict):
        if not cm:
            return
        self._khi_chon(cm)
        ds_mc = self._controller.lay_minh_chung_gs(cm["ma_gia_su"]).get("du_lieu") or []

        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chi tiết Chuyên môn #{cm['ma_chuyen_mon']} — {cm['ho_ten_gia_su']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"{cm['ten_mon']} ({cm['ma_mon']}) — Khối: {cm.get('ma_khoi') or 'Toàn cấp'}",
                 font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        tk.Label(khung, text=f"Gia sư: {cm['ho_ten_gia_su']} ({cm['ma_gia_su']})  •  Trạng thái: {cm['trang_thai_xac_minh']}",
                 font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(2, 12))

        tk.Label(khung, text=f"Tệp & Hình ảnh minh chứng của gia sư ({len(ds_mc)}):",
                 font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))
        bang_mc = BangCoHanhDong(
            khung,
            cot_cau_hinh=[
                {"ten": "Tên tệp", "weight": 2, "minsize": 190, "anchor": tk.W},
                {"ten": "Loại", "weight": 1, "minsize": 115, "anchor": tk.CENTER},
                {"ten": "Trạng thái", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            ],
            cac_nut=[
                {"text": "Xem tệp / Ảnh", "icon": "search", "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                 "on_click": lambda _i, mc: mo_xem_minh_chung(cs, self._controller, mc)},
            ],
            on_bam_nut=lambda _i, mc: mo_xem_minh_chung(cs, self._controller, mc),
            rong_thao_tac=135,
        )
        bang_mc._canvas.configure(height=150)
        bang_mc.nap_du_lieu(
            ds_mc,
            row_ids=[str(m["ma_minh_chung"]) for m in ds_mc],
            values_fn=lambda m: (m["ten_tep"], m["loai_minh_chung"], m["trang_thai_duyet"]),
        )
        bang_mc.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        hang_nut = tk.Frame(khung, bg=GD.MAU_CARD)
        hang_nut.pack(fill=tk.X)
        if cm.get("trang_thai_xac_minh") in ("cho_xac_minh", "tu_choi"):
            GD.tao_nut(hang_nut, text="Xác nhận chuyên môn", icon="check",
                       command=lambda: (cs.destroy(), self._xac_nhan(cm, "da_xac_minh")),
                       mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=8).pack(side=tk.LEFT, padx=(0, 8))
        if cm.get("trang_thai_xac_minh") == "cho_xac_minh":
            GD.tao_nut(hang_nut, text="Từ chối", icon="close",
                       command=lambda: (cs.destroy(), self._xac_nhan(cm, "tu_choi")),
                       mau_nen="#FEE2E2", mau_chu="#DC2626", font_size=9, padx=12, pady=8).pack(side=tk.LEFT, padx=(0, 8))
        GD.tao_nut(hang_nut, text="Đóng", command=cs.destroy, mau_nen="#E2E8F0", mau_chu=GD.MAU_CHU_CHINH,
                   font_size=9, padx=12, pady=8).pack(side=tk.RIGHT)
        GD.can_giua_cua_so(cs, 650)

    def _xac_nhan(self, cm: dict, tt: str):
        if not cm:
            return
        if cm.get("trang_thai_xac_minh") == tt:
            messagebox.showinfo("Thông báo", f"Chuyên môn #{cm['ma_chuyen_mon']} đã ở trạng thái '{tt}'.")
            return
        kq = self._controller.xac_nhan_chuyen_mon(int(cm["ma_chuyen_mon"]), tt)
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])


class ManHinhHieuSuatGS:
    """Xem Hiệu suất giảng dạy & Lịch sử giảng dạy của Gia sư (P2.4)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = QlgsGiaSuController(ket_noi)
        self._tat_ca_hs = []
        self._ds_loc = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(cc, text="Tìm gia sư:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim = ttk.Entry(cc, width=24)
        self.o_tim.pack(side=tk.LEFT, padx=(0, 10))
        self.o_tim.bind("<KeyRelease>", lambda _e: self._ap_dung_bo_loc())

        GD.tao_nut(cc, text="🔄 Làm mới thống kê hiệu suất", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        cau_hinh_cot = [
            {"ten": "Mã GS", "weight": 0, "minsize": 65, "anchor": tk.CENTER},
            {"ten": "Họ tên gia sư", "weight": 2, "minsize": 165, "anchor": tk.W},
            {"ten": "Điểm dạy thử", "weight": 0, "minsize": 90, "anchor": tk.CENTER},
            {"ten": "CSAT TB", "weight": 0, "minsize": 85, "anchor": tk.CENTER},
            {"ten": "Lớp phụ trách", "weight": 0, "minsize": 95, "anchor": tk.CENTER},
            {"ten": "Buổi hoàn thành", "weight": 0, "minsize": 105, "anchor": tk.CENTER},
            {"ten": "Buổi nghỉ", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "Đánh giá", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
        ]
        cac_nut = [
            {"text": "Lịch sử hiệu suất", "icon": "chart", "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
             "on_click": lambda _i, hs: self._xem_lich_su_hieu_suat(hs)},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cau_hinh_cot,
            cac_nut=cac_nut,
            on_chon_dong=lambda _i, hs: self._khi_chon(hs),
            on_bam_nut=lambda _i, hs: self._xem_lich_su_hieu_suat(hs),
            rong_thao_tac=155,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=10,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(card_ct, text="Nhấp 'Lịch sử hiệu suất' trên từng hàng để xem chi tiết khối lượng giảng dạy và đánh giá thực tế.",
                                font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT, wraplength=920)
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_hieu_suat()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        if not getattr(self, "bang", None) or not self.bang.winfo_exists():
            return
        self._tat_ca_hs = kq.get("du_lieu") or []
        self._ap_dung_bo_loc()

    def _ap_dung_bo_loc(self):
        if not getattr(self, "bang", None) or not self.bang.winfo_exists():
            return
        tu_khoa = self.o_tim.get().strip().lower()
        ds = [
            hs for hs in self._tat_ca_hs
            if not tu_khoa or tu_khoa in f"{hs.get('ma_gia_su','')} {hs.get('ho_ten_gia_su','')}".lower()
        ]
        self._ds_loc = ds
        self.bang.nap_du_lieu(
            self._ds_loc,
            row_ids=[hs["ma_gia_su"] for hs in self._ds_loc],
            values_fn=lambda hs: (
                hs["ma_gia_su"], hs["ho_ten_gia_su"],
                hs["diem_day_thu_15p"] if hs["diem_day_thu_15p"] is not None else "-",
                f"{hs['diem_danh_gia_tb']:.2f}",
                hs["so_lop_phu_trach"], hs["so_buoi_hoan_thanh"],
                hs.get("so_buoi_nghi", 0), hs["so_luot_danh_gia"],
            ),
        )
        if self._ds_loc:
            self.bang.chon_dong(0)
        self.nhan_tt.config(text=f"✓ {len(self._ds_loc)} gia sư", fg=GD.MAU_XANH_LA)

    def _khi_chon(self, hs: dict):
        if not hs:
            return
        self.nhan_ct.config(
            text=f"• Gia sư {hs['ho_ten_gia_su']} ({hs['ma_gia_su']}) | Trạng thái: {hs.get('trang_thai') or '-'}\n"
                 f"• Lớp đang phụ trách: {hs['so_lop_phu_trach']} | Buổi hoàn thành: {hs['so_buoi_hoan_thanh']} | Buổi sắp tới: {hs.get('so_buoi_sap_toi', 0)} | Buổi nghỉ: {hs.get('so_buoi_nghi', 0)} | CSAT: {hs['diem_danh_gia_tb']:.2f}/5",
            fg=GD.MAU_CHU_CHINH
        )

    def _xem_lich_su_hieu_suat(self, hs: dict):
        if not hs:
            return
        ma_gs = hs["ma_gia_su"]
        ds_pc = [p for p in (self._controller.lay_danh_sach_phan_cong().get("du_lieu") or []) if p.get("ma_gia_su") == ma_gs]
        ds_bh = [b for b in (self._controller.lay_danh_sach_buoi_hoc().get("du_lieu") or []) if b.get("ma_gia_su_giang_day") == ma_gs]

        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chi tiết & Lịch sử hiệu suất — {hs['ho_ten_gia_su']} ({ma_gs})")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"{hs['ho_ten_gia_su']} ({ma_gs})", font=(GD.FONT_CHINH, 14, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        tk.Label(
            khung,
            text=f"Điểm dạy thử: {hs.get('diem_day_thu_15p') or '-'}  •  CSAT TB: {hs['diem_danh_gia_tb']:.2f}/5  •  "
                 f"Lớp phụ trách: {hs['so_lop_phu_trach']}  •  Hoàn thành: {hs['so_buoi_hoan_thanh']}  •  Nghỉ: {hs.get('so_buoi_nghi', 0)}",
            font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD
        ).pack(anchor=tk.W, pady=(4, 12))

        tk.Label(khung, text=f"Lịch sử phân công & giảng dạy các lớp ({len(ds_pc)}):",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        cot_pc = ("Mã lớp", "Tên lớp", "Thù lao/ca", "Ngày chính thức", "Trạng thái")
        tv_pc = ttk.Treeview(khung, columns=cot_pc, show="headings", height=3)
        for c, w in zip(cot_pc, [75, 230, 95, 130, 120]):
            tv_pc.heading(c, text=c)
            tv_pc.column(c, width=w, anchor=tk.W if w >= 200 else tk.CENTER)
        for p in ds_pc:
            tv_pc.insert("", tk.END, values=(
                p.get("ma_lop"), p.get("ten_lop"),
                f"{p.get('muc_thu_lao_thoa_thuan', 0):,.0f}đ",
                p.get("ngay_phan_cong_chinh_thuc") or p.get("ngay_de_xuat") or "-",
                p.get("trang_thai"),
            ))
        tv_pc.pack(fill=tk.X, pady=(0, 10))

        tk.Label(khung, text=f"Nhật ký các buổi dạy gần đây ({len(ds_bh)}):",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        cot_bh = ("Mã buổi", "Ngày học", "Ca", "Lớp học", "Trạng thái", "Nội dung / Ghi chú")
        tv_bh = ttk.Treeview(khung, columns=cot_bh, show="headings", height=5)
        for c, w in zip(cot_bh, [70, 90, 55, 175, 105, 200]):
            tv_bh.heading(c, text=c)
            tv_bh.column(c, width=w, anchor=tk.W if w >= 170 else tk.CENTER)
        for b in ds_bh[:25]:
            tv_bh.insert("", tk.END, values=(
                b.get("ma_buoi_hoc"), b.get("ngay_hoc"), b.get("ma_ca"),
                b.get("ten_lop"), b.get("trang_thai"),
                b.get("noi_dung_bai_day") or b.get("nhan_xet_chung") or "-",
            ))
        tv_bh.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        GD.tao_nut(khung, text="Đóng", command=cs.destroy, mau_nen="#E2E8F0", mau_chu=GD.MAU_CHU_CHINH,
                   font_size=9, pady=8).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 760)
