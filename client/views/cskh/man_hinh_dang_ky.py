# =============================================================================
# CLIENT VIEW: XÁC NHẬN ĐĂNG KÝ - CLIENT/VIEWS/CSKH/MAN_HINH_DANG_KY.PY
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


class ManHinhDangKy:
    """Màn hình Xác nhận đăng ký (CSKH — nút thao tác nằm trực tiếp trên từng hàng)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = CskhController(ket_noi)
        self._ds_dang_ky: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        khung_cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        khung_cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            khung_cc, text="Trạng thái:", font=(GD.FONT_CHINH, 9, "bold"),
            fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD,
        ).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc = ttk.Combobox(
            khung_cc, values=["Tất cả", "cho_xep_lop", "da_vao_lop", "da_huy"],
            state="readonly", width=15,
        )
        self.cb_loc.set("Tất cả")
        self.cb_loc.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_loc.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc())

        tk.Label(khung_cc, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim = ttk.Entry(khung_cc, width=20)
        self.o_tim.pack(side=tk.LEFT, padx=(0, 10))
        self.o_tim.bind("<KeyRelease>", lambda _e: self._ap_dung_loc())

        GD.tao_nut(
            khung_cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6,
        ).pack(side=tk.LEFT)

        self.nhan_trang_thai = tk.Label(
            khung_cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
            fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD,
        )
        self.nhan_trang_thai.pack(side=tk.RIGHT, padx=8)

        khung_bang = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        khung_bang.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        cot = [
            {"ten": "Mã ĐK", "weight": 0, "minsize": 65, "anchor": tk.CENTER},
            {"ten": "Mã NC", "weight": 0, "minsize": 65, "anchor": tk.CENTER},
            {"ten": "Học viên", "weight": 2, "minsize": 165, "anchor": tk.W},
            {"ten": "Khối", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "Môn", "weight": 0, "minsize": 65, "anchor": tk.CENTER},
            {"ten": "Học phí/buổi", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Buổi/tuần", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "Hình thức", "weight": 1, "minsize": 105, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 115, "anchor": tk.CENTER},
        ]
        self.bang = BangCoHanhDong(
            khung_bang,
            cot_cau_hinh=cot,
            cac_nut=[
                {
                    "text": "Chi tiết", "icon": "search",
                    "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, dk: self._xem_chi_tiet_modal(dk),
                },
                {
                    "text": "Cập nhật", "icon": "edit",
                    "mau_nen": "#E0E7FF", "mau_chu": "#4338CA",
                    "hien_khi": lambda dk: dk.get("trang_thai_hop_dong") != "da_huy",
                    "on_click": lambda _i, dk: self._mo_form_cap_nhat(dk),
                },
                {
                    "text": "Mở lại ĐK", "icon": "check",
                    "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
                    "hien_khi": lambda dk: dk.get("trang_thai_hop_dong") == "da_huy",
                    "on_click": lambda _i, dk: self._hoan_tat_dang_ky(dk),
                },
                {
                    "text": "Hủy ĐK", "icon": "x",
                    "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
                    "hien_khi": lambda dk: dk.get("trang_thai_hop_dong") == "cho_xep_lop",
                    "on_click": lambda _i, dk: self._huy_dang_ky(dk),
                },
            ],
            on_chon_dong=lambda _i, dk: self._khi_chon_dong(dk),
            on_bam_nut=lambda _i, dk: self._xem_chi_tiet_modal(dk),
            rong_thao_tac=290,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=18, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        card_ct.pack(fill=tk.X)

        tk.Label(
            card_ct, text="Chi tiết Hợp đồng Đăng ký",
            font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 4))

        self.nhan_chi_tiet = tk.Label(
            card_ct,
            text="Chọn 'Chi tiết', 'Cập nhật' hoặc 'Hủy ĐK' trực tiếp trên từng hàng hợp đồng đăng ký.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT,
        )
        self.nhan_chi_tiet.pack(anchor=tk.W)

    def tai_du_lieu(self):
        self.nhan_trang_thai.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_danh_sach_dang_ky()
            try:
                self._khung_cha.after(0, lambda: self._hien_thi(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        if not kq["thanh_cong"]:
            self.nhan_trang_thai.config(text=f"⚠ {kq['thong_bao']}", fg=GD.MAU_DO)
            return
        self._ds_dang_ky = kq["du_lieu"] or []
        self._ap_dung_loc()

    def _ap_dung_loc(self):
        loc = self.cb_loc.get()
        tu_khoa = self.o_tim.get().strip().lower()
        ds_loc = [
            dk for dk in self._ds_dang_ky
            if (loc == "Tất cả" or dk.get("trang_thai_hop_dong") == loc)
            and (
                not tu_khoa
                or tu_khoa in str(dk.get("ma_dang_ky", "")).lower()
                or tu_khoa in str(dk.get("ma_nhu_cau", "")).lower()
                or tu_khoa in str(dk.get("ho_ten_hoc_vien", "")).lower()
                or tu_khoa in str(dk.get("ma_mon", "")).lower()
            )
        ]
        self.bang.nap_du_lieu(
            ds_loc,
            row_ids=[dk.get("ma_dang_ky") for dk in ds_loc],
            values_fn=lambda dk: (
                dk.get("ma_dang_ky", ""),
                dk.get("ma_nhu_cau", ""),
                dk.get("ho_ten_hoc_vien", ""),
                dk.get("ma_khoi", ""),
                dk.get("ma_mon", ""),
                f"{dk.get('muc_phi_thoa_thuan', 0):,.0f} đ",
                dk.get("so_buoi_tuan", 2),
                dk.get("ten_hinh_thuc", ""),
                dk.get("ten_trang_thai", ""),
            ),
        )
        if ds_loc:
            self.bang.chon_dong(0)
        self.nhan_trang_thai.config(text=f"✓ Tổng: {len(ds_loc)}/{len(self._ds_dang_ky)} hợp đồng", fg=GD.MAU_XANH_LA)

    def _khi_chon_dong(self, dk: dict):
        if not dk:
            return
        tk_ph = dk.get("ten_dang_nhap_ph") or "Chưa cấp"
        tk_hv = dk.get("ten_dang_nhap_hv") or "Chưa cấp"
        sdt_ph = dk.get("so_dien_thoai_ph") or "-"
        chi_tiet = (
            f"• Mã hợp đồng: {dk.get('ma_dang_ky')}   |   Mã nhu cầu: {dk.get('ma_nhu_cau')}   |   "
            f"Học viên: {dk.get('ho_ten_hoc_vien')} ({dk.get('ma_hoc_vien')})\n"
            f"• Môn / Khối: {dk.get('ma_mon')} - {dk.get('ma_khoi')}   |   "
            f"Ngày đăng ký: {dk.get('ngay_dang_ky') or '-'}   |   Dự kiến bắt đầu: {dk.get('ngay_du_kien_bat_dau') or '-'}\n"
            f"• Học phí thỏa thuận: {dk.get('muc_phi_thoa_thuan', 0):,.0f} VNĐ/buổi   |   "
            f"Thời lượng: {dk.get('thoi_luong_moi_buoi', 90)} phút/buổi   |   "
            f"Địa điểm: {dk.get('dia_diem_hoc') or 'Tại trung tâm'}\n"
            f"• Tài khoản Phụ huynh: {tk_ph}   |   Tài khoản Học viên: {tk_hv}   |   Mật khẩu mặc định ban đầu: {sdt_ph}\n"
            f"• Điều khoản cam kết: {dk.get('dieu_khoan_cam_ket') or 'Không có'}"
        )
        self.nhan_chi_tiet.config(text=chi_tiet, fg=GD.MAU_CHU_CHINH)

    def _xem_chi_tiet_modal(self, dk: dict):
        if not dk:
            return
        self._khi_chon_dong(dk)
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chi tiết hợp đồng — {dk['ma_dang_ky']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Hợp đồng {dk['ma_dang_ky']} — {dk.get('ho_ten_hoc_vien')}",
                 font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        for nhan, gt in [
            ("Mã nhu cầu gốc", dk.get("ma_nhu_cau") or "-"),
            ("Mã học viên", dk.get("ma_hoc_vien") or "-"),
            ("Phụ huynh", f"{dk.get('ho_ten_phu_huynh') or '-'} ({dk.get('so_dien_thoai_ph') or '-'})"),
            ("Môn / Khối", f"{dk.get('ma_mon')} · {dk.get('ma_khoi')}"),
            ("Ngày ĐK / Bắt đầu", f"{dk.get('ngay_dang_ky') or '-'} / {dk.get('ngay_du_kien_bat_dau') or '-'}"),
            ("Học phí thỏa thuận", f"{dk.get('muc_phi_thoa_thuan', 0):,.0f} đ/buổi"),
            ("Thời lượng & Tần suất", f"{dk.get('so_buoi_tuan', 2)} buổi/tuần · {dk.get('thoi_luong_moi_buoi', 90)} phút/buổi"),
            ("Hình thức / Địa điểm", f"{dk.get('ten_hinh_thuc')} · {dk.get('dia_diem_hoc') or 'Tại trung tâm'}"),
            ("Trạng thái hợp đồng", dk.get("ten_trang_thai") or dk.get("trang_thai_hop_dong")),
            ("Điều khoản cam kết", dk.get("dieu_khoan_cam_ket") or "Không có"),
        ]:
            dong = tk.Frame(khung, bg=GD.MAU_CARD)
            dong.pack(fill=tk.X, pady=3)
            tk.Label(dong, text=f"{nhan}:", width=20, anchor=tk.W,
                     font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(dong, text=str(gt), anchor=tk.W, wraplength=290, justify=tk.LEFT,
                     font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk_ph = dk.get("ten_dang_nhap_ph")
        tk_hv = dk.get("ten_dang_nhap_hv")
        sdt_ph = dk.get("so_dien_thoai_ph") or ""
        box_tk = tk.Frame(khung, bg="#F8FAFC", padx=14, pady=10,
                          highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        box_tk.pack(fill=tk.X, pady=(10, 0))
        tk.Label(box_tk, text="Tài khoản Cổng Phụ huynh & Học viên",
                 font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_TIM_CHINH, bg="#F8FAFC").pack(anchor=tk.W, pady=(0, 4))
        tk.Label(
            box_tk,
            text=f"• Tài khoản Phụ huynh: {tk_ph or 'Chưa cấp'}",
            font=(GD.FONT_CHINH, 10, "bold" if tk_ph else "normal"),
            fg=GD.MAU_XANH_LA if tk_ph else GD.MAU_CAM, bg="#F8FAFC",
        ).pack(anchor=tk.W)
        tk.Label(
            box_tk,
            text=f"• Tài khoản Học viên: {tk_hv or 'Chưa cấp'}",
            font=(GD.FONT_CHINH, 10, "bold" if tk_hv else "normal"),
            fg=GD.MAU_XANH_LA if tk_hv else GD.MAU_CAM, bg="#F8FAFC",
        ).pack(anchor=tk.W, pady=(2, 0))
        tk.Label(
            box_tk,
            text=f"• Mật khẩu mặc định ban đầu: {sdt_ph or '(theo SĐT phụ huynh)'}",
            font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_CHINH, bg="#F8FAFC",
        ).pack(anchor=tk.W, pady=(2, 0))

        hang_nut = tk.Frame(khung, bg=GD.MAU_CARD)
        hang_nut.pack(fill=tk.X, pady=(14, 0))
        if (not tk_ph or not tk_hv) and dk.get("trang_thai_hop_dong") != "da_huy":
            def _cap_bo_sung():
                kq = self._controller.hoan_tat_dang_ky(dk["ma_dang_ky"])
                if kq["thanh_cong"]:
                    messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                    cs.destroy()
                    self.tai_du_lieu()
                else:
                    messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

            GD.tao_nut(hang_nut, text="Cấp TK ngay", icon="check", command=_cap_bo_sung,
                       mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, pady=8).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        elif tk_ph or tk_hv:
            def _sao_chep():
                noi_dung = (
                    f"Thông tin đăng nhập Gia Sư Việt Trì ({dk.get('ho_ten_hoc_vien')}):\n"
                    f"- Phụ huynh: {tk_ph or '-'}\n"
                    f"- Học viên: {tk_hv or '-'}\n"
                    f"- Mật khẩu mặc định ban đầu: {sdt_ph}"
                )
                cs.clipboard_clear()
                cs.clipboard_append(noi_dung)
                messagebox.showinfo("Đã sao chép", "Đã sao chép tài khoản & mật khẩu mặc định vào bộ nhớ tạm.", parent=cs)

            GD.tao_nut(hang_nut, text="Sao chép TK & MK", icon="clipboard", command=_sao_chep,
                       mau_nen="#EDE9FE", mau_chu=GD.MAU_TIM_CHINH, pady=8).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        GD.tao_nut(hang_nut, text="Đóng", icon="x", command=cs.destroy,
                   mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, pady=8).pack(side=tk.LEFT, fill=tk.X, expand=True)
        GD.can_giua_cua_so(cs, 520)

    def _mo_form_cap_nhat(self, dk: dict):
        if not dk:
            return
        cua_so = tk.Toplevel(self._khung_cha)
        cua_so.title(f"Cập nhật Đăng ký — {dk['ma_dang_ky']}")
        cua_so.configure(bg=GD.MAU_CARD)
        cua_so.grab_set()

        khung = tk.Frame(cua_so, bg=GD.MAU_CARD, padx=24, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Cập nhật hợp đồng {dk['ma_dang_ky']}",
                 font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 12))

        tk.Label(khung, text="Mức học phí thỏa thuận (VNĐ/buổi)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_phi = ttk.Entry(khung)
        o_phi.insert(0, str(int(dk.get("muc_phi_thoa_thuan") or 160000)))
        o_phi.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Số buổi/tuần & Thời lượng (phút)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        khung_2 = tk.Frame(khung, bg=GD.MAU_CARD)
        khung_2.pack(fill=tk.X, pady=(2, 8))
        o_buoi = ttk.Entry(khung_2, width=14)
        o_buoi.insert(0, str(dk.get("so_buoi_tuan") or 2))
        o_buoi.pack(side=tk.LEFT, padx=(0, 8))
        o_tl = ttk.Entry(khung_2, width=14)
        o_tl.insert(0, str(dk.get("thoi_luong_moi_buoi") or 90))
        o_tl.pack(side=tk.LEFT)

        tk.Label(khung, text="Hình thức học", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_ht = ttk.Combobox(khung, values=["tai_trung_tam", "online", "1_kem_1"], state="readonly")
        ht_dk = dk.get("hinh_thuc_hoc") or "tai_trung_tam"
        cb_ht.set("tai_trung_tam" if ht_dk == "nhom_nho" else ht_dk)
        cb_ht.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Địa điểm học", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_dd = ttk.Entry(khung)
        o_dd.insert(0, dk.get("dia_diem_hoc") or "")
        o_dd.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Điều khoản cam kết", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ck = ttk.Entry(khung)
        o_ck.insert(0, dk.get("dieu_khoan_cam_ket") or "")
        o_ck.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            try:
                phi = float(o_phi.get().strip())
                sb = int(o_buoi.get().strip())
                tl = int(o_tl.get().strip())
                if phi <= 0 or sb <= 0 or tl <= 0:
                    raise ValueError
                du_lieu = {
                    "ma_dang_ky": dk["ma_dang_ky"],
                    "muc_phi_thoa_thuan": phi,
                    "so_buoi_tuan": sb,
                    "thoi_luong_moi_buoi": tl,
                    "hinh_thuc_hoc": cb_ht.get(),
                    "dia_diem_hoc": o_dd.get().strip(),
                    "dieu_khoan_cam_ket": o_ck.get().strip(),
                }
            except ValueError:
                messagebox.showwarning("Sai định dạng", "Học phí, số buổi và thời lượng phải là số dương!", parent=cua_so)
                return
            kq = self._controller.cap_nhat_dang_ky(du_lieu)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cua_so)
                cua_so.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cua_so)

        GD.tao_nut(khung, text="Lưu Cập Nhật", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cua_so, 460)

    def _hoan_tat_dang_ky(self, dk: dict):
        if not dk:
            return
        if messagebox.askyesno("Xác nhận", f"Mở lại hợp đồng {dk['ma_dang_ky']} về trạng thái Chờ xếp lớp?"):
            kq = self._controller.hoan_tat_dang_ky(dk["ma_dang_ky"])
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"])
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"])

    def _huy_dang_ky(self, dk: dict):
        if not dk:
            return
        if messagebox.askyesno("Xác nhận hủy", f"Bạn có chắc muốn hủy đăng ký {dk['ma_dang_ky']}?"):
            kq = self._controller.huy_dang_ky(dk["ma_dang_ky"])
            if kq["thanh_cong"]:
                messagebox.showinfo("Đã hủy", kq["thong_bao"])
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"])
