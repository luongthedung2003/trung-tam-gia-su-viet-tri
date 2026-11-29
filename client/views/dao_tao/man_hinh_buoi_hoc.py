# =============================================================================
# CLIENT VIEW: QUẢN LÝ BUỔI HỌC - CLIENT/VIEWS/DAO_TAO/MAN_HINH_BUOI_HOC.PY
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.dao_tao_controller import DaoTaoController
from client.utils import giao_dien as GD


class ManHinhBuoiHoc:
    """Màn hình quản lý danh sách Buổi học & Tạo buổi học (Light Theme)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._ds_lop = []
        self._ds_ca = []
        self._ds_phong = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        khung_cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                            highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        khung_cc.pack(fill=tk.X, pady=(0, 12))

        GD.tao_nut(
            khung_cc, text="🔄 Làm mới", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6
        ).pack(side=tk.LEFT, padx=4)

        GD.tao_nut(
            khung_cc, text="➕ Tạo buổi học mới", command=self._mo_form_tao_buoi,
            mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=6
        ).pack(side=tk.LEFT, padx=4)

        self.nhan_trang_thai = tk.Label(
            khung_cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
            fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD
        )
        self.nhan_trang_thai.pack(side=tk.RIGHT, padx=8)

        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)

        cot = ("Mã buổi", "Mã lớp", "Tên lớp", "Gia sư", "Phòng", "Ca", "Ngày học", "Buổi thứ", "Nội dung bài dạy", "Trạng thái")
        cuon = ttk.Scrollbar(card, orient=tk.VERTICAL)
        self.bang = ttk.Treeview(card, columns=cot, show="headings", yscrollcommand=cuon.set)
        for c, w in zip(cot, [75, 70, 170, 130, 65, 60, 95, 70, 220, 100]):
            self.bang.heading(c, text=c)
            self.bang.column(c, width=w, anchor=tk.W if w > 120 else tk.CENTER)
        cuon.config(command=self.bang.yview)
        self.bang.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        cuon.pack(side=tk.RIGHT, fill=tk.Y)

    def tai_du_lieu(self):
        self.nhan_trang_thai.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq_bh = self._controller.lay_danh_sach_buoi_hoc()
            kq_lop = self._controller.lay_danh_sach_lop()
            kq_ca = self._controller.lay_danh_sach_ca_hoc()
            kq_phong = self._controller.lay_danh_sach_phong()
            self._khung_cha.after(0, lambda: self._cap_nhat(kq_bh, kq_lop, kq_ca, kq_phong))

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq_bh, kq_lop, kq_ca, kq_phong):
        for item in self.bang.get_children():
            self.bang.delete(item)
        self._ds_lop = kq_lop.get("du_lieu") or []
        self._ds_ca = kq_ca.get("du_lieu") or []
        self._ds_phong = kq_phong.get("du_lieu") or []

        ds = kq_bh.get("du_lieu") or []
        for bh in ds:
            self.bang.insert("", tk.END, values=(
                bh["ma_buoi_hoc"], bh["ma_lop"], bh["ten_lop"],
                bh["ho_ten_gia_su"], bh["ma_phong"] or "-", bh["ma_ca"],
                bh["ngay_hoc"], bh["so_thu_tu_buoi"],
                bh["noi_dung_bai_day"] or "", bh["trang_thai"]
            ))
        self.nhan_trang_thai.config(text=f"✓ Tổng: {len(ds)} buổi học", fg=GD.MAU_XANH_LA)

    def _mo_form_tao_buoi(self):
        if not self._ds_lop or not self._ds_ca:
            messagebox.showwarning("Thiếu dữ liệu", "Cần có Lớp học và Ca học.")
            return
        ds_pc = self._controller.lay_danh_sach_phan_cong().get("du_lieu") or []

        cua_so = tk.Toplevel(self._khung_cha)
        cua_so.title("Tạo Buổi Học Mới")
        cua_so.geometry("460x480")
        cua_so.configure(bg=GD.MAU_CARD)
        cua_so.grab_set()

        khung = tk.Frame(cua_so, bg=GD.MAU_CARD, padx=24, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Tạo buổi học mới", font=(GD.FONT_CHINH, 13, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 12))

        tk.Label(khung, text="Lớp học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_lop = ttk.Combobox(khung, values=[f"{l['ma_lop']} - {l['ten_lop']}" for l in self._ds_lop], state="readonly")
        cb_lop.current(0)
        cb_lop.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Gia sư giảng dạy (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        ds_gs = list({pc["ma_gia_su"]: f"{pc['ma_gia_su']} - {pc['ho_ten_gia_su']}" for pc in ds_pc}.values()) or ["GS001 - Đỗ Nhật Quang"]
        cb_gs = ttk.Combobox(khung, values=ds_gs, state="readonly")
        cb_gs.current(0)
        cb_gs.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Ca học & Phòng học", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        khung_cp = tk.Frame(khung, bg=GD.MAU_CARD)
        khung_cp.pack(fill=tk.X, pady=(2, 8))
        cb_ca = ttk.Combobox(khung_cp, values=[f"{c['ma_ca']} - {c['ten_ca']}" for c in self._ds_ca], state="readonly", width=22)
        cb_ca.current(0)
        cb_ca.pack(side=tk.LEFT, padx=(0, 8))
        cb_phong = ttk.Combobox(khung_cp, values=[f"{p['ma_phong']}" for p in self._ds_phong] or ["P101"], state="readonly", width=12)
        cb_phong.current(0)
        cb_phong.pack(side=tk.LEFT)

        tk.Label(khung, text="Ngày học (YYYY-MM-DD) & Buổi thứ", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        khung_nb = tk.Frame(khung, bg=GD.MAU_CARD)
        khung_nb.pack(fill=tk.X, pady=(2, 8))
        o_ngay = ttk.Entry(khung_nb, width=20)
        o_ngay.insert(0, "2026-12-01")
        o_ngay.pack(side=tk.LEFT, padx=(0, 8))
        o_stt = ttk.Entry(khung_nb, width=10)
        o_stt.insert(0, "1")
        o_stt.pack(side=tk.LEFT)

        tk.Label(khung, text="Nội dung bài dạy dự kiến", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_nd = ttk.Entry(khung)
        o_nd.pack(fill=tk.X, pady=(2, 16))

        def _luu():
            try:
                du_lieu = {
                    "ma_lop": cb_lop.get().split(" - ")[0],
                    "ma_gia_su_giang_day": cb_gs.get().split(" - ")[0],
                    "ma_ca": cb_ca.get().split(" - ")[0],
                    "ma_phong": cb_phong.get(),
                    "ngay_hoc": o_ngay.get().strip(),
                    "so_thu_tu_buoi": int(o_stt.get().strip() or 1),
                    "noi_dung_bai_day": o_nd.get().strip(),
                    "trang_thai": "sap_toi"
                }
            except ValueError:
                messagebox.showwarning("Sai định dạng", "Buổi thứ phải là số!", parent=cua_so)
                return

            kq = self._controller.tao_buoi_hoc(du_lieu)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cua_so)
                cua_so.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cua_so)

        GD.tao_nut(khung, text="💾 Lưu Buổi Học", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cua_so, 480)

