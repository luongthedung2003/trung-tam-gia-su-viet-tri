# =============================================================================
# CLIENT VIEW: HỒ SƠ PHỤ HUYNH & HỌC VIÊN - CLIENT/VIEWS/CSKH/MAN_HINH_PHU_HUYNH.PY
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.cskh_controller import CskhController
from client.utils import giao_dien as GD
from client.utils.bang_hanh_dong import BangCoHanhDong


class ManHinhPhuHuynh:
    """Màn hình quản lý Hồ sơ Phụ huynh và Học viên (CSKH — thao tác trực tiếp trong hàng)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = CskhController(ket_noi)
        self._ds_phu_huynh: list[dict] = []
        self._ds_hoc_vien: list[dict] = []
        self._ds_khoi: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        khung_cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        khung_cc.pack(fill=tk.X, pady=(0, 12))

        GD.tao_nut(
            khung_cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6,
        ).pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(
            khung_cc, text="Thêm Phụ huynh", icon="plus", command=self._mo_form_them_phu_huynh,
            mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=10, pady=6,
        ).pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(
            khung_cc, text="Thêm Học viên", icon="user_plus", command=lambda: self._mo_form_them_hoc_vien(None),
            mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=10, pady=6,
        ).pack(side=tk.LEFT, padx=(0, 12))

        tk.Label(khung_cc, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim = ttk.Entry(khung_cc, width=22)
        self.o_tim.pack(side=tk.LEFT)
        self.o_tim.bind("<KeyRelease>", lambda _e: self._ap_dung_loc())

        self.nhan_trang_thai = tk.Label(
            khung_cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
            fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD,
        )
        self.nhan_trang_thai.pack(side=tk.RIGHT, padx=6)

        pan = tk.PanedWindow(self._khung_cha, orient=tk.VERTICAL, bg=GD.MAU_NEN,
                             sashwidth=6, sashrelief=tk.FLAT)
        pan.pack(fill=tk.BOTH, expand=True)

        # ── Card 1: Danh sách Phụ huynh ──
        card1 = tk.Frame(pan, bg=GD.MAU_CARD, padx=14, pady=12,
                         highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        tk.Label(
            card1, text="👨‍👩‍👧  Danh sách Phụ huynh",
            font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 6))

        cot_ph = [
            {"ten": "Mã PH", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Họ tên phụ huynh", "weight": 2, "minsize": 165, "anchor": tk.W},
            {"ten": "Số điện thoại", "weight": 1, "minsize": 105, "anchor": tk.CENTER},
            {"ten": "Email", "weight": 2, "minsize": 160, "anchor": tk.W},
            {"ten": "Địa chỉ", "weight": 2, "minsize": 190, "anchor": tk.W},
            {"ten": "Nghề nghiệp", "weight": 1, "minsize": 120, "anchor": tk.W},
        ]
        self.bang_ph = BangCoHanhDong(
            card1,
            cot_cau_hinh=cot_ph,
            cac_nut=[
                {
                    "text": "Chi tiết", "icon": "search",
                    "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, ph: self._xem_chi_tiet_ph(ph),
                },
                {
                    "text": "+ Thêm HV", "icon": "user_plus",
                    "mau_nen": "#ECFDF5", "mau_chu": "#047857",
                    "on_click": lambda _i, ph: self._mo_form_them_hoc_vien(ph),
                },
            ],
            on_bam_nut=lambda _i, ph: self._xem_chi_tiet_ph(ph),
            rong_thao_tac=215,
        )
        self.bang_ph.pack(fill=tk.BOTH, expand=True)
        pan.add(card1, minsize=210)

        # ── Card 2: Danh sách Học viên ──
        card2 = tk.Frame(pan, bg=GD.MAU_CARD, padx=14, pady=12,
                         highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        tk.Label(
            card2, text="🎓  Danh sách Học viên",
            font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 6))

        cot_hv = [
            {"ten": "Mã HV", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Mã PH", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Họ tên học viên", "weight": 2, "minsize": 170, "anchor": tk.W},
            {"ten": "Khối", "weight": 0, "minsize": 80, "anchor": tk.CENTER},
            {"ten": "Trường học", "weight": 2, "minsize": 185, "anchor": tk.W},
            {"ten": "Học lực", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 105, "anchor": tk.CENTER},
        ]
        self.bang_hv = BangCoHanhDong(
            card2,
            cot_cau_hinh=cot_hv,
            cac_nut=[
                {
                    "text": "Chi tiết", "icon": "search",
                    "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, hv: self._xem_chi_tiet_hv(hv),
                },
                {
                    "text": "Cập nhật", "icon": "edit",
                    "mau_nen": "#E0E7FF", "mau_chu": "#4338CA",
                    "on_click": lambda _i, hv: self._mo_form_sua_hv(hv),
                },
            ],
            on_bam_nut=lambda _i, hv: self._xem_chi_tiet_hv(hv),
            rong_thao_tac=205,
        )
        self.bang_hv.pack(fill=tk.BOTH, expand=True)
        pan.add(card2, minsize=210)

    def tai_du_lieu(self):
        self.nhan_trang_thai.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq_ph = self._controller.lay_danh_sach_phu_huynh()
            kq_hv = self._controller.lay_danh_sach_hoc_vien()
            kq_khoi = self._controller.lay_danh_muc_khoi()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat_bang(kq_ph, kq_hv, kq_khoi))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat_bang(self, kq_ph: dict, kq_hv: dict, kq_khoi: dict):
        if not self._khung_cha.winfo_exists():
            return
        if not kq_ph["thanh_cong"]:
            self.nhan_trang_thai.config(text=f"⚠ {kq_ph['thong_bao']}", fg=GD.MAU_DO)
            return

        self._ds_phu_huynh = kq_ph["du_lieu"] or []
        self._ds_hoc_vien = kq_hv.get("du_lieu") or []
        self._ds_khoi = kq_khoi.get("du_lieu") or []
        self._ap_dung_loc()

    def _ap_dung_loc(self):
        tu_khoa = self.o_tim.get().strip().lower()
        ds_ph_loc = [
            ph for ph in self._ds_phu_huynh
            if not tu_khoa
            or tu_khoa in str(ph.get("ma_phu_huynh", "")).lower()
            or tu_khoa in str(ph.get("ho_ten_phu_huynh", "")).lower()
            or tu_khoa in str(ph.get("so_dien_thoai", "")).lower()
            or tu_khoa in str(ph.get("email", "")).lower()
        ]
        ds_hv_loc = [
            hv for hv in self._ds_hoc_vien
            if not tu_khoa
            or tu_khoa in str(hv.get("ma_hoc_vien", "")).lower()
            or tu_khoa in str(hv.get("ma_phu_huynh", "")).lower()
            or tu_khoa in str(hv.get("ho_ten_hoc_vien", "")).lower()
            or tu_khoa in str(hv.get("truong_hoc", "")).lower()
        ]
        self.bang_ph.nap_du_lieu(
            ds_ph_loc,
            row_ids=[ph.get("ma_phu_huynh") for ph in ds_ph_loc],
            values_fn=lambda ph: (
                ph.get("ma_phu_huynh", ""),
                ph.get("ho_ten_phu_huynh", ""),
                ph.get("so_dien_thoai", ""),
                ph.get("email") or "-",
                ph.get("dia_chi") or "-",
                ph.get("nghe_nghiep") or "-",
            ),
        )
        self.bang_hv.nap_du_lieu(
            ds_hv_loc,
            row_ids=[hv.get("ma_hoc_vien") for hv in ds_hv_loc],
            values_fn=lambda hv: (
                hv.get("ma_hoc_vien", ""),
                hv.get("ma_phu_huynh", ""),
                hv.get("ho_ten_hoc_vien", ""),
                hv.get("ma_khoi", ""),
                hv.get("truong_hoc") or "-",
                hv.get("ten_hoc_luc", ""),
                hv.get("ten_trang_thai", ""),
            ),
        )
        self.nhan_trang_thai.config(
            text=f"✓ {len(ds_ph_loc)}/{len(self._ds_phu_huynh)} phụ huynh | {len(ds_hv_loc)}/{len(self._ds_hoc_vien)} học viên",
            fg=GD.MAU_XANH_LA,
        )

    def _xem_chi_tiet_ph(self, ph: dict):
        if not ph:
            return
        con_em = [h for h in self._ds_hoc_vien if h.get("ma_phu_huynh") == ph.get("ma_phu_huynh")]
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Hồ sơ Phụ huynh — {ph['ma_phu_huynh']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"{ph['ho_ten_phu_huynh']} ({ph['ma_phu_huynh']})",
                 font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        tk_ph = ph.get("ten_dang_nhap")
        sdt_ph = ph.get("so_dien_thoai") or "-"
        tk_hien_thi = f"{tk_ph} (MK mặc định: {sdt_ph})" if tk_ph else "Chưa cấp (cấp khi hoàn tất đăng ký)"
        for nhan, gt in [
            ("Tài khoản đăng nhập", tk_hien_thi),
            ("Mã tài khoản", ph.get("ma_nguoi_dung") or "-"),
            ("Số điện thoại", sdt_ph),
            ("Email", ph.get("email") or "-"),
            ("Địa chỉ", ph.get("dia_chi") or "-"),
            ("Nghề nghiệp", ph.get("nghe_nghiep") or "-"),
            ("Học viên liên kết", ", ".join(f"{h['ho_ten_hoc_vien']} ({h['ma_hoc_vien']})" for h in con_em) or "Chưa có"),
        ]:
            dong = tk.Frame(khung, bg=GD.MAU_CARD)
            dong.pack(fill=tk.X, pady=3)
            tk.Label(dong, text=f"{nhan}:", width=18, anchor=tk.W,
                     font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(dong, text=str(gt), anchor=tk.W, wraplength=275, justify=tk.LEFT,
                     font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, fill=tk.X, expand=True)

        hang = tk.Frame(khung, bg=GD.MAU_CARD)
        hang.pack(fill=tk.X, pady=(14, 0))
        GD.tao_nut(hang, text="+ Thêm Học viên cho PH này", icon="user_plus",
                   command=lambda: (cs.destroy(), self._mo_form_them_hoc_vien(ph)),
                   mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, pady=8).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6))
        GD.tao_nut(hang, text="Đóng", icon="x", command=cs.destroy,
                   mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, pady=8).pack(side=tk.LEFT, expand=True, fill=tk.X)
        GD.can_giua_cua_so(cs, 480)

    def _xem_chi_tiet_hv(self, hv: dict):
        if not hv:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Hồ sơ Học viên — {hv['ma_hoc_vien']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"{hv['ho_ten_hoc_vien']} ({hv['ma_hoc_vien']})",
                 font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        tk_hv = hv.get("ten_dang_nhap")
        sdt_ph = hv.get("sdt_phu_huynh") or "-"
        tk_hv_hien_thi = f"{tk_hv} (MK mặc định: {sdt_ph})" if tk_hv else "Chưa cấp (cấp khi hoàn tất đăng ký)"
        for nhan, gt in [
            ("Mã phụ huynh", hv.get("ma_phu_huynh") or "-"),
            ("Tài khoản học viên", tk_hv_hien_thi),
            ("Mã tài khoản", hv.get("ma_tai_khoan") or "-"),
            ("Khối lớp", hv.get("ma_khoi") or "-"),
            ("Trường đang học", hv.get("truong_hoc") or "-"),
            ("Học lực", hv.get("ten_hoc_luc") or hv.get("hoc_luc_hien_tai") or "-"),
            ("Ngày nhập học", hv.get("ngay_nhap_hoc") or "-"),
            ("Trạng thái", hv.get("ten_trang_thai") or hv.get("trang_thai") or "-"),
            ("Ghi chú tính cách", hv.get("ghi_chu_tinh_cach") or "Không có"),
        ]:
            dong = tk.Frame(khung, bg=GD.MAU_CARD)
            dong.pack(fill=tk.X, pady=3)
            tk.Label(dong, text=f"{nhan}:", width=18, anchor=tk.W,
                     font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(dong, text=str(gt), anchor=tk.W, wraplength=275, justify=tk.LEFT,
                     font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, fill=tk.X, expand=True)

        hang = tk.Frame(khung, bg=GD.MAU_CARD)
        hang.pack(fill=tk.X, pady=(14, 0))
        GD.tao_nut(hang, text="Cập nhật Học viên", icon="edit",
                   command=lambda: (cs.destroy(), self._mo_form_sua_hv(hv)),
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, pady=8).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6))
        GD.tao_nut(hang, text="Đóng", icon="x", command=cs.destroy,
                   mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, pady=8).pack(side=tk.LEFT, expand=True, fill=tk.X)
        GD.can_giua_cua_so(cs, 470)

    def _mo_form_them_phu_huynh(self):
        cua_so = tk.Toplevel(self._khung_cha)
        cua_so.title("Thêm Hồ Sơ Phụ Huynh")
        cua_so.configure(bg=GD.MAU_CARD)
        cua_so.grab_set()

        khung = tk.Frame(cua_so, bg=GD.MAU_CARD, padx=24, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Thêm hồ sơ phụ huynh", font=(GD.FONT_CHINH, 13, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 12))

        truong = {}
        for nhan, khoa in [
            ("Họ tên phụ huynh (*)", "ho_ten_phu_huynh"),
            ("Số điện thoại (*)", "so_dien_thoai"),
            ("Email", "email"),
            ("Địa chỉ", "dia_chi"),
            ("Nghề nghiệp", "nghe_nghiep"),
        ]:
            tk.Label(khung, text=nhan, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
            o_nhap = ttk.Entry(khung)
            o_nhap.pack(fill=tk.X, pady=(2, 8))
            truong[khoa] = o_nhap

        def _luu():
            du_lieu = {k: v.get().strip() for k, v in truong.items()}
            if not du_lieu["ho_ten_phu_huynh"] or not du_lieu["so_dien_thoai"]:
                messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Họ tên và Số điện thoại!", parent=cua_so)
                return
            kq = self._controller.them_phu_huynh(du_lieu)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cua_so)
                cua_so.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cua_so)

        GD.tao_nut(
            khung, text="Lưu Phụ Huynh", icon="check", command=_luu,
            mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, pady=10,
        ).pack(fill=tk.X, pady=(8, 0))
        GD.can_giua_cua_so(cua_so, 460)

    def _mo_form_them_hoc_vien(self, ph_mac_dinh: dict | None = None):
        if not self._ds_phu_huynh:
            messagebox.showwarning("Chưa có phụ huynh", "Vui lòng thêm Phụ huynh trước khi thêm Học viên.")
            return

        cua_so = tk.Toplevel(self._khung_cha)
        cua_so.title("Thêm Hồ Sơ Học Viên")
        cua_so.configure(bg=GD.MAU_CARD)
        cua_so.grab_set()

        khung = tk.Frame(cua_so, bg=GD.MAU_CARD, padx=24, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Thêm hồ sơ học viên", font=(GD.FONT_CHINH, 13, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 12))

        tk.Label(khung, text="Phụ huynh (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        ds_ph_hien_thi = [f"{p['ma_phu_huynh']} - {p['ho_ten_phu_huynh']}" for p in self._ds_phu_huynh]
        cb_ph = ttk.Combobox(khung, values=ds_ph_hien_thi, state="readonly")
        if ph_mac_dinh:
            idx = next((i for i, p in enumerate(self._ds_phu_huynh) if p["ma_phu_huynh"] == ph_mac_dinh["ma_phu_huynh"]), 0)
            cb_ph.current(idx)
        else:
            cb_ph.current(0)
        cb_ph.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Họ tên học viên (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ten = ttk.Entry(khung)
        o_ten.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Khối lớp (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        ds_khoi_hien_thi = [f"{k['ma_khoi']} - {k['ten_khoi']}" for k in self._ds_khoi] or ["THCS_9 - Khối 9"]
        cb_khoi = ttk.Combobox(khung, values=ds_khoi_hien_thi, state="readonly")
        cb_khoi.current(0)
        cb_khoi.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Trường đang học", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_truong = ttk.Entry(khung)
        o_truong.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Học lực hiện tại", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_hoc_luc = ttk.Combobox(khung, values=["gioi", "kha", "trung_binh", "yeu_kem"], state="readonly")
        cb_hoc_luc.set("trung_binh")
        cb_hoc_luc.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            ten = o_ten.get().strip()
            if not ten:
                messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập họ tên học viên!", parent=cua_so)
                return
            du_lieu = {
                "ma_phu_huynh": cb_ph.get().split(" - ")[0],
                "ho_ten_hoc_vien": ten,
                "ma_khoi": cb_khoi.get().split(" - ")[0],
                "truong_hoc": o_truong.get().strip(),
                "hoc_luc_hien_tai": cb_hoc_luc.get(),
                "trang_thai": "dang_hoc",
            }
            kq = self._controller.them_hoc_vien(du_lieu)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cua_so)
                cua_so.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cua_so)

        GD.tao_nut(
            khung, text="Lưu Học Viên", icon="check", command=_luu,
            mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, pady=10,
        ).pack(fill=tk.X)
        GD.can_giua_cua_so(cua_so, 470)

    def _mo_form_sua_hv(self, hv: dict):
        if not hv:
            return
        ds_khoi = [k["ma_khoi"] for k in self._ds_khoi] or ["THCS_9"]
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Cập nhật học viên — {hv['ma_hoc_vien']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Họ tên học viên (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ten = ttk.Entry(khung)
        o_ten.insert(0, hv["ho_ten_hoc_vien"])
        o_ten.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Trường học", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_truong = ttk.Entry(khung)
        o_truong.insert(0, hv.get("truong_hoc") or "")
        o_truong.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Khối lớp (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_khoi = ttk.Combobox(khung, values=ds_khoi, state="readonly")
        cb_khoi.set(hv.get("ma_khoi") or ds_khoi[0])
        cb_khoi.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Học lực hiện tại", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_hl = ttk.Combobox(khung, values=["gioi", "kha", "trung_binh", "yeu_kem"], state="readonly")
        hl_cur = hv.get("hoc_luc_hien_tai") or "trung_binh"
        cb_hl.set("yeu_kem" if hl_cur == "yeu" else hl_cur)
        cb_hl.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Ghi chú tính cách", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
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
