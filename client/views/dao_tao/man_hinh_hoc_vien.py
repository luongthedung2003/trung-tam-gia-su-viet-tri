# =============================================================================
# CLIENT VIEW: QUẢN LÝ HỌC VIÊN (ĐÀO TẠO) - MAN_HINH_HOC_VIEN.PY
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.dao_tao_controller import DaoTaoController
from client.utils import giao_dien as GD
from client.utils.bang_hanh_dong import BangCoHanhDong


class ManHinhHocVien:
    """Màn hình Học viên cho Phòng Đào Tạo (thao tác trực tiếp trên từng hàng)."""

    NHAN_TRANG_THAI = {
        "dang_hoc": "Đang học",
        "tam_dung": "Tạm dừng",
        "da_thoi_hoc": "Đã thôi học",
    }
    NHAN_HOC_LUC = {
        "gioi": "Giỏi",
        "kha": "Khá",
        "trung_binh": "Trung bình",
        "yeu_kem": "Yếu / Kém",
        "yeu": "Yếu / Kém",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._ds_hv: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(cc, text="Trạng thái:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc = ttk.Combobox(
            cc, values=["Tất cả", "dang_hoc", "tam_dung", "da_thoi_hoc"],
            state="readonly", width=14,
        )
        self.cb_loc.set("Tất cả")
        self.cb_loc.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_loc.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc())

        tk.Label(cc, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim = ttk.Entry(cc, width=22)
        self.o_tim.pack(side=tk.LEFT, padx=(0, 10))
        self.o_tim.bind("<KeyRelease>", lambda _e: self._ap_dung_loc())

        GD.tao_nut(
            cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6,
        ).pack(side=tk.LEFT)

        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        cot = [
            {"ten": "Mã HV", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Họ và tên", "weight": 2, "minsize": 160, "anchor": tk.W},
            {"ten": "Ngày sinh", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            {"ten": "Giới tính", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "Trường học", "weight": 2, "minsize": 150, "anchor": tk.W},
            {"ten": "Khối", "weight": 0, "minsize": 80, "anchor": tk.CENTER},
            {"ten": "Học lực", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cot,
            cac_nut=[
                {
                    "text": "Chi tiết", "icon": "search",
                    "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, hv: self._xem_chi_tiet(hv),
                },
                {
                    "text": "Cập nhật", "icon": "edit",
                    "mau_nen": "#E0E7FF", "mau_chu": "#4338CA",
                    "on_click": lambda _i, hv: self._mo_form_cap_nhat(hv),
                },
                {
                    "text": "Đổi TT", "icon": "repeat",
                    "mau_nen": "#FEF3C7", "mau_chu": "#B45309",
                    "on_click": lambda _i, hv: self._mo_form_doi_trang_thai(hv),
                },
            ],
            on_chon_dong=lambda _i, hv: self._khi_chon_dong(hv),
            on_bam_nut=lambda _i, hv: self._xem_chi_tiet(hv),
            rong_thao_tac=270,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=10,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(
            card_ct,
            text="Chọn 'Chi tiết', 'Cập nhật' hoặc 'Đổi TT' trực tiếp trên từng hàng học viên.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT,
        )
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        self.nhan_tt.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_danh_sach_hoc_vien()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        self._ds_hv = kq.get("du_lieu") or []
        self._ap_dung_loc()

    def _ap_dung_loc(self):
        loc = self.cb_loc.get()
        tu_khoa = self.o_tim.get().strip().lower()
        ds_loc = [
            hv for hv in self._ds_hv
            if (loc == "Tất cả" or hv.get("trang_thai") == loc)
            and (
                not tu_khoa
                or tu_khoa in str(hv.get("ma_hoc_vien", "")).lower()
                or tu_khoa in str(hv.get("ho_ten_hoc_vien", "")).lower()
                or tu_khoa in str(hv.get("truong_hoc", "")).lower()
                or tu_khoa in str(hv.get("ma_khoi", "")).lower()
            )
        ]
        self.bang.nap_du_lieu(
            ds_loc,
            row_ids=[hv["ma_hoc_vien"] for hv in ds_loc],
            values_fn=lambda hv: (
                hv["ma_hoc_vien"],
                hv["ho_ten_hoc_vien"],
                hv.get("ngay_sinh") or "-",
                "Nam" if hv.get("gioi_tinh") == "nam" else ("Nữ" if hv.get("gioi_tinh") == "nu" else "Khác"),
                hv.get("truong_hoc") or "-",
                hv.get("ma_khoi") or "-",
                self.NHAN_HOC_LUC.get(hv.get("hoc_luc_hien_tai"), hv.get("hoc_luc_hien_tai") or "-"),
                self.NHAN_TRANG_THAI.get(hv.get("trang_thai"), hv.get("trang_thai") or "-"),
            ),
        )
        if ds_loc:
            self.bang.chon_dong(0)
        self.nhan_tt.config(text=f"✓ {len(ds_loc)}/{len(self._ds_hv)} học viên", fg=GD.MAU_XANH_LA)

    def _khi_chon_dong(self, hv: dict):
        if not hv:
            return
        tt = self.NHAN_TRANG_THAI.get(hv.get("trang_thai"), hv.get("trang_thai"))
        self.nhan_ct.config(
            text=(
                f"• Học viên: {hv['ho_ten_hoc_vien']} ({hv['ma_hoc_vien']}) | "
                f"Phụ huynh: {hv.get('ma_phu_huynh') or '-'} | Khối: {hv.get('ma_khoi') or '-'} | "
                f"Trạng thái: {tt}\n"
                f"• Trường: {hv.get('truong_hoc') or '-'} | Ngày nhập học: {hv.get('ngay_nhap_hoc') or '-'} | "
                f"Ghi chú: {hv.get('ghi_chu_tinh_cach') or '-'}"
            ),
            fg=GD.MAU_CHU_CHINH,
        )

    def _xem_chi_tiet(self, hv: dict):
        if not hv:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chi tiết học viên — {hv['ma_hoc_vien']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"{hv['ho_ten_hoc_vien']} ({hv['ma_hoc_vien']})",
                 font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 10))

        thong_tin = [
            ("Mã phụ huynh", hv.get("ma_phu_huynh") or "-"),
            ("Mã tài khoản", hv.get("ma_tai_khoan") or "-"),
            ("Ngày sinh", hv.get("ngay_sinh") or "-"),
            ("Giới tính", "Nam" if hv.get("gioi_tinh") == "nam" else ("Nữ" if hv.get("gioi_tinh") == "nu" else "Khác")),
            ("Trường học", hv.get("truong_hoc") or "-"),
            ("Khối lớp", hv.get("ma_khoi") or "-"),
            ("Học lực hiện tại", self.NHAN_HOC_LUC.get(hv.get("hoc_luc_hien_tai"), hv.get("hoc_luc_hien_tai") or "-")),
            ("Ngày nhập học", hv.get("ngay_nhap_hoc") or "-"),
            ("Trạng thái", self.NHAN_TRANG_THAI.get(hv.get("trang_thai"), hv.get("trang_thai") or "-")),
            ("Ghi chú tính cách", hv.get("ghi_chu_tinh_cach") or "Không có"),
        ]
        for nhan, gia_tri in thong_tin:
            dong = tk.Frame(khung, bg=GD.MAU_CARD)
            dong.pack(fill=tk.X, pady=3)
            tk.Label(dong, text=f"{nhan}:", width=18, anchor=tk.W,
                     font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(dong, text=str(gia_tri), anchor=tk.W, wraplength=270, justify=tk.LEFT,
                     font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, fill=tk.X, expand=True)

        hang_nut = tk.Frame(khung, bg=GD.MAU_CARD)
        hang_nut.pack(fill=tk.X, pady=(14, 0))
        GD.tao_nut(hang_nut, text="Cập nhật hồ sơ", icon="edit",
                   command=lambda: (cs.destroy(), self._mo_form_cap_nhat(hv)),
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, pady=8).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6))
        GD.tao_nut(hang_nut, text="Đóng", icon="x", command=cs.destroy,
                   mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, pady=8).pack(side=tk.LEFT, expand=True, fill=tk.X)
        GD.can_giua_cua_so(cs, 470)

    def _mo_form_cap_nhat(self, hv: dict):
        if not hv:
            return
        ds_khoi = [k["ma_khoi"] for k in (self._controller.lay_danh_muc_khoi().get("du_lieu") or [])]

        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Cập nhật học viên — {hv['ma_hoc_vien']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Họ tên học viên (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ten = ttk.Entry(khung)
        o_ten.insert(0, hv["ho_ten_hoc_vien"])
        o_ten.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Trường học", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_truong = ttk.Entry(khung)
        o_truong.insert(0, hv.get("truong_hoc") or "")
        o_truong.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Khối lớp (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_khoi = ttk.Combobox(khung, values=ds_khoi or [hv.get("ma_khoi") or "THCS_9"], state="readonly")
        cb_khoi.set(hv.get("ma_khoi") or "")
        cb_khoi.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Học lực hiện tại", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_hl = ttk.Combobox(khung, values=["gioi", "kha", "trung_binh", "yeu_kem"], state="readonly")
        hl_cur = hv.get("hoc_luc_hien_tai") or "trung_binh"
        cb_hl.set("yeu_kem" if hl_cur == "yeu" else hl_cur)
        cb_hl.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Ghi chú tính cách", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_gc = ttk.Entry(khung)
        o_gc.insert(0, hv.get("ghi_chu_tinh_cach") or "")
        o_gc.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            ten = o_ten.get().strip()
            if not ten:
                messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập họ tên học viên.", parent=cs)
                return
            kq = self._controller.cap_nhat_hoc_vien({
                "ma_hoc_vien": hv["ma_hoc_vien"],
                "ho_ten_hoc_vien": ten,
                "truong_hoc": o_truong.get().strip(),
                "ma_khoi": cb_khoi.get(),
                "hoc_luc_hien_tai": cb_hl.get(),
                "ghi_chu_tinh_cach": o_gc.get().strip(),
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Lưu Hồ Sơ", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 440)

    def _mo_form_doi_trang_thai(self, hv: dict):
        if not hv:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Đổi trạng thái — {hv['ma_hoc_vien']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Học viên: {hv['ho_ten_hoc_vien']} ({hv['ma_hoc_vien']})",
                 font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        tk.Label(khung, text="Trạng thái mới (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_tt = ttk.Combobox(khung, values=["dang_hoc", "tam_dung", "da_thoi_hoc"], state="readonly")
        cb_tt.set(hv.get("trang_thai") or "dang_hoc")
        cb_tt.pack(fill=tk.X, pady=(4, 14))

        def _luu():
            tt_moi = cb_tt.get()
            kq = self._controller.cap_nhat_hoc_vien({"ma_hoc_vien": hv["ma_hoc_vien"], "trang_thai": tt_moi})
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Xác nhận Đổi Trạng Thái", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 380)
