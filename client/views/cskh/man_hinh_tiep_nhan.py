# =============================================================================
# CLIENT VIEW: TIẾP NHẬN NHU CẦU (NHÚNG TRỰC TIẾP) - MAN_HINH_TIEP_NHAN.PY
# Mô tả: Form tiếp nhận nhu cầu học mới hiển thị trực tiếp trong vùng nội dung,
#        không bật cửa sổ popup rời.
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.cskh_controller import CskhController
from client.utils import giao_dien as GD


class ManHinhTiepNhanNhuCau:
    """Form tiếp nhận nhu cầu tuyển sinh nhúng trực tiếp trong trang."""

    def __init__(self, khung_cha: tk.Frame, ket_noi, ham_chuyen_danh_sach: callable = None):
        self._khung_cha = khung_cha
        self._controller = CskhController(ket_noi)
        self._ham_chuyen_danh_sach = ham_chuyen_danh_sach
        self._ds_ph = []
        self._ds_mon = []
        self._ds_khoi = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        # Card trắng chứa toàn bộ form
        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=32, pady=24,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            card, text="Thông tin tiếp nhận nhu cầu học mới",
            font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD
        ).pack(anchor=tk.W, pady=(0, 4))

        tk.Label(
            card, text="Điền đầy đủ thông tin học viên cần tìm gia sư / đăng ký lớp tại trung tâm",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD
        ).pack(anchor=tk.W, pady=(0, 20))

        # Chia form thành 2 cột cân đối cho đẹp trên màn hình rộng
        luoi = tk.Frame(card, bg=GD.MAU_CARD)
        luoi.pack(fill=tk.X)
        luoi.grid_columnconfigure(0, weight=1, uniform="col")
        luoi.grid_columnconfigure(1, weight=1, uniform="col")

        # ── CỘT TRÁI ──
        cot_trai = tk.Frame(luoi, bg=GD.MAU_CARD)
        cot_trai.grid(row=0, column=0, sticky="nsew", padx=(0, 18))

        tk.Label(cot_trai, text="Phụ huynh liên hệ (*)", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        khung_ph_row = tk.Frame(cot_trai, bg=GD.MAU_CARD)
        khung_ph_row.pack(fill=tk.X, pady=(4, 14))
        self.cb_ph = ttk.Combobox(khung_ph_row, state="readonly")
        self.cb_ph.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        GD.tao_nut(
            khung_ph_row, text="+ PH mới", command=self._them_phu_huynh_nhanh,
            mau_nen="#EDE9FE", mau_chu=GD.MAU_TIM_CHINH, font_size=9, padx=10, pady=5
        ).pack(side=tk.LEFT)

        tk.Label(cot_trai, text="Tên học viên dự tuyển (*)", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        self.o_ten_hv = ttk.Entry(cot_trai)
        self.o_ten_hv.pack(fill=tk.X, pady=(4, 14))

        tk.Label(cot_trai, text="Khối lớp (*)", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        self.cb_khoi = ttk.Combobox(cot_trai, state="readonly")
        self.cb_khoi.pack(fill=tk.X, pady=(4, 14))

        tk.Label(cot_trai, text="Môn học (*)", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        self.cb_mon = ttk.Combobox(cot_trai, state="readonly")
        self.cb_mon.pack(fill=tk.X, pady=(4, 14))

        # ── CỘT PHẢI ──
        cot_phai = tk.Frame(luoi, bg=GD.MAU_CARD)
        cot_phai.grid(row=0, column=1, sticky="nsew", padx=(18, 0))

        khung_ht_sb = tk.Frame(cot_phai, bg=GD.MAU_CARD)
        khung_ht_sb.pack(fill=tk.X, pady=(0, 14))
        khung_ht = tk.Frame(khung_ht_sb, bg=GD.MAU_CARD)
        khung_ht.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        tk.Label(khung_ht, text="Hình thức học", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        self.cb_ht = ttk.Combobox(khung_ht, values=["tai_trung_tam", "1_kem_1", "online"], state="readonly")
        self.cb_ht.set("tai_trung_tam")
        self.cb_ht.pack(fill=tk.X, pady=(4, 0))

        khung_sb = tk.Frame(khung_ht_sb, bg=GD.MAU_CARD, width=130)
        khung_sb.pack(side=tk.LEFT)
        tk.Label(khung_sb, text="Số buổi / tuần", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        self.o_so_buoi = ttk.Entry(khung_sb, width=12)
        self.o_so_buoi.insert(0, "2")
        self.o_so_buoi.pack(fill=tk.X, pady=(4, 0))

        tk.Label(cot_phai, text="Khung giờ mong muốn", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        self.o_khung_gio = ttk.Entry(cot_phai)
        self.o_khung_gio.insert(0, "Tối Thứ 2, Thứ 5 (Ca 5)")
        self.o_khung_gio.pack(fill=tk.X, pady=(4, 14))

        tk.Label(cot_phai, text="Học phí dự kiến (VNĐ/buổi)", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        self.o_hoc_phi = ttk.Entry(cot_phai)
        self.o_hoc_phi.insert(0, "160000")
        self.o_hoc_phi.pack(fill=tk.X, pady=(4, 14))

        tk.Label(cot_phai, text="Kênh tiếp nhận", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        self.cb_kenh = ttk.Combobox(cot_phai, values=["truc_tiep_tai_quay", "cong_online"], state="readonly")
        self.cb_kenh.set("truc_tiep_tai_quay")
        self.cb_kenh.pack(fill=tk.X, pady=(4, 14))

        # Mục tiêu học tập (full chiều ngang)
        tk.Label(card, text="Mục tiêu học tập & Ghi chú tư vấn", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(4, 0))
        self.o_muc_tieu = ttk.Entry(card)
        self.o_muc_tieu.pack(fill=tk.X, pady=(4, 22))

        # Thanh nút bấm dưới cùng
        khung_nut = tk.Frame(card, bg=GD.MAU_CARD)
        khung_nut.pack(fill=tk.X)

        GD.tao_nut(
            khung_nut, text="💾 Lưu Nhu Cầu Tuyển Sinh", command=self._luu_nhu_cau,
            mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=10, padx=22, pady=10
        ).pack(side=tk.LEFT)

        GD.tao_nut(
            khung_nut, text="🧹 Xóa trắng form", command=self._xoa_trang,
            mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, font_size=10, padx=16, pady=10
        ).pack(side=tk.LEFT, padx=(10, 0))

        if self._ham_chuyen_danh_sach:
            GD.tao_nut(
                khung_nut, text="← Quay lại danh sách", command=self._ham_chuyen_danh_sach,
                mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=10, padx=16, pady=10
            ).pack(side=tk.LEFT, padx=(10, 0))

        self.nhan_trang_thai = tk.Label(
            khung_nut, text="⏳ Đang tải danh mục...", font=(GD.FONT_CHINH, 10, "bold"),
            fg=GD.MAU_CAM, bg=GD.MAU_CARD
        )
        self.nhan_trang_thai.pack(side=tk.RIGHT)

    def tai_du_lieu(self):
        """Tải danh sách Phụ huynh, Khối, Môn từ Server qua TCP."""
        def _tai():
            kq_ph = self._controller.lay_danh_sach_phu_huynh()
            kq_khoi = self._controller.lay_danh_muc_khoi()
            kq_mon = self._controller.lay_danh_muc_mon()
            try:
                self._khung_cha.after(0, lambda: self._nap_combobox(kq_ph, kq_khoi, kq_mon))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _nap_combobox(self, kq_ph: dict, kq_khoi: dict, kq_mon: dict):
        if not self._khung_cha.winfo_exists():
            return
        self._ds_ph = kq_ph.get("du_lieu") or []
        self._ds_khoi = kq_khoi.get("du_lieu") or []
        self._ds_mon = kq_mon.get("du_lieu") or []

        if self._ds_ph:
            self.cb_ph["values"] = [f"{p['ma_phu_huynh']} - {p['ho_ten_phu_huynh']} ({p['so_dien_thoai']})" for p in self._ds_ph]
            self.cb_ph.current(0)
        if self._ds_khoi:
            self.cb_khoi["values"] = [f"{k['ma_khoi']} - {k['ten_khoi']}" for k in self._ds_khoi]
            self.cb_khoi.current(0)
        if self._ds_mon:
            self.cb_mon["values"] = [f"{m['ma_mon']} - {m['ten_mon']}" for m in self._ds_mon]
            self.cb_mon.current(0)

        self.nhan_trang_thai.config(text="✓ Sẵn sàng nhập liệu", fg=GD.MAU_XANH_LA)

    def _xoa_trang(self):
        self.o_ten_hv.delete(0, tk.END)
        self.o_muc_tieu.delete(0, tk.END)
        self.o_ten_hv.focus()

    def _them_phu_huynh_nhanh(self):
        """Thêm nhanh hồ sơ phụ huynh mới ngay từ form tiếp nhận nhu cầu."""
        cua_so = tk.Toplevel(self._khung_cha)
        cua_so.title("Thêm Phụ Huynh Mới")
        cua_so.geometry("420x350")
        cua_so.configure(bg=GD.MAU_CARD)
        cua_so.grab_set()
        khung = tk.Frame(cua_so, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        truong = {}
        for nhan, k in [("Họ tên phụ huynh (*)", "ho_ten_phu_huynh"), ("Số điện thoại (*)", "so_dien_thoai"), ("Email", "email"), ("Địa chỉ", "dia_chi")]:
            tk.Label(khung, text=nhan, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
            e = ttk.Entry(khung)
            e.pack(fill=tk.X, pady=(2, 8))
            truong[k] = e

        def _luu_ph():
            dl = {k: v.get().strip() for k, v in truong.items()}
            if not dl["ho_ten_phu_huynh"] or not dl["so_dien_thoai"]:
                messagebox.showwarning("Thiếu thông tin", "Nhập Họ tên và Số điện thoại!", parent=cua_so)
                return
            kq = self._controller.them_phu_huynh(dl)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cua_so)
                cua_so.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cua_so)

        GD.tao_nut(khung, text="💾 Lưu Phụ Huynh", command=_luu_ph, pady=9).pack(fill=tk.X, pady=(6, 0))
        GD.can_giua_cua_so(cua_so, 440)

    def _luu_nhu_cau(self):
        if not self._ds_ph:
            messagebox.showwarning("Thiếu dữ liệu", "Chưa có Phụ huynh nào. Hãy thêm ở mục Hồ sơ phụ huynh trước!")
            return
        ten_hv = self.o_ten_hv.get().strip()
        if not ten_hv:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Tên học viên dự tuyển!")
            self.o_ten_hv.focus()
            return
        try:
            so_buoi = int(self.o_so_buoi.get().strip() or 2)
            hoc_phi = float(self.o_hoc_phi.get().strip() or 150000)
            if so_buoi <= 0 or hoc_phi <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Sai định dạng", "Số buổi và học phí phải là số dương!")
            return

        du_lieu = {
            "ma_phu_huynh": self.cb_ph.get().split(" - ")[0],
            "ten_hoc_vien_du_tuyen": ten_hv,
            "ma_khoi": self.cb_khoi.get().split(" - ")[0],
            "ma_mon": self.cb_mon.get().split(" - ")[0],
            "hinh_thuc_hoc": self.cb_ht.get(),
            "so_buoi_tuan": so_buoi,
            "khung_gio_mong_muon": self.o_khung_gio.get().strip(),
            "hoc_phi_du_kien": hoc_phi,
            "muc_tieu_hoc_tap": self.o_muc_tieu.get().strip(),
            "kenh_tiep_nhan": self.cb_kenh.get(),
            "trang_thai": "moi_tiep_nhan"
        }
        kq = self._controller.tao_nhu_cau(du_lieu)
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self._xoa_trang()
            if self._ham_chuyen_danh_sach:
                self._ham_chuyen_danh_sach()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])

