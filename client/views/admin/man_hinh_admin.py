# =============================================================================
# CLIENT VIEW: QUẢN TRỊ HỆ THỐNG (ADMIN) - CLIENT/VIEWS/ADMIN/MAN_HINH_ADMIN.PY
# Đủ 4 Menu · 12 thao tác lá theo sơ đồ 01/10 (P9.1 - P9.4):
#   1. Tài khoản: Xem DS, Tạo, Cập nhật, Khóa/mở khóa, Đặt lại mật khẩu
#   2. Vai trò & phân quyền: Xem DS vai trò, Quản lý & Thiết lập quyền
#   3. Nhật ký hệ thống: Xem nhật ký, Xem chi tiết nhật ký
#   4. Cấu hình hệ thống: Cấu hình tham số chung & Hỗ trợ phân công
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.admin_ph_hv_controller import AdminPhHvController
from client.utils import giao_dien as GD
from client.utils.bang_hanh_dong import BangCoHanhDong


class ManHinhTaiKhoan:
    """Quản lý Tài khoản (Admin P9.1)."""

    VAI_TRO = ["admin", "giam_doc", "cskh", "dao_tao", "qlgs", "ke_toan", "gia_su", "phu_huynh", "hoc_vien"]

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = AdminPhHvController(ket_noi)
        self._ds = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(cc, text="➕ Tạo tài khoản", command=self._mo_form_tao,
                   mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=[
                {"ten": "Mã TK", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
                {"ten": "Tên đăng nhập", "weight": 2, "minsize": 150, "anchor": tk.W},
                {"ten": "Vai trò", "weight": 1, "minsize": 115, "anchor": tk.CENTER},
                {"ten": "Trạng thái", "weight": 1, "minsize": 120, "anchor": tk.CENTER},
                {"ten": "Ngày tạo", "weight": 1, "minsize": 145, "anchor": tk.CENTER},
            ],
            rong_thao_tac=245,
            cac_nut=[
                {
                    "text": "Sửa",
                    "icon": "edit",
                    "mau_nen": "#E0E7FF",
                    "mau_chu": "#4338CA",
                    "on_click": lambda _i, item: self._mo_form_sua(item),
                },
                {
                    "text": "Khóa",
                    "icon": "lock",
                    "mau_nen": "#FEF3C7",
                    "mau_chu": "#B45309",
                    "hien_khi": lambda item: item.get("trang_thai") == "hoat_dong",
                    "on_click": lambda _i, item: self._khoa_mo(item),
                },
                {
                    "text": "Mở",
                    "icon": "check",
                    "mau_nen": "#DCFCE7",
                    "mau_chu": "#15803D",
                    "hien_khi": lambda item: item.get("trang_thai") != "hoat_dong",
                    "on_click": lambda _i, item: self._khoa_mo(item),
                },
                {
                    "text": "Đổi MK",
                    "icon": "shield",
                    "mau_nen": "#EDE9FE",
                    "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, item: self._dat_lai_mk(item),
                },
            ],
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_danh_sach_tai_khoan()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        if not self.bang.winfo_exists():
            return
        self._ds = kq.get("du_lieu") or []
        nhan_tt = {"hoat_dong": "Hoạt động", "tam_khoa": "Tạm khóa", "cho_kich_hoat": "Chờ kích hoạt"}
        self.bang.nap_du_lieu(
            self._ds,
            row_ids=[t["ma_nguoi_dung"] for t in self._ds],
            values_fn=lambda t: (
                t["ma_nguoi_dung"],
                t["ten_dang_nhap"],
                t["vai_tro"],
                nhan_tt.get(t["trang_thai"], t["trang_thai"]),
                t.get("ngay_tao") or "",
            ),
        )
        self.nhan_tt.config(text=f"✓ {len(self._ds)} tài khoản", fg=GD.MAU_XANH_LA)

    def _chon(self):
        sel = self.bang.selection()
        if not sel:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn 1 tài khoản.")
            return None
        return next((x for x in self._ds if x["ma_nguoi_dung"] == sel[0]), None)

    def _mo_form_tao(self):
        cs = tk.Toplevel(self._khung_cha)
        cs.title("Tạo Tài Khoản Mới")
        cs.geometry("420x420")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Tên đăng nhập (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ten = ttk.Entry(khung)
        o_ten.pack(fill=tk.X, pady=(2, 8))
        tk.Label(khung, text="Mật khẩu (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_mk = ttk.Entry(khung, show="●")
        o_mk.pack(fill=tk.X, pady=(2, 8))
        tk.Label(khung, text="Vai trò", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_vt = ttk.Combobox(khung, values=self.VAI_TRO, state="readonly")
        cb_vt.set("cskh")
        cb_vt.pack(fill=tk.X, pady=(2, 8))
        tk.Label(khung, text="Họ và tên nhân viên (tùy chọn cho vai trò nội bộ)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_hoten = ttk.Entry(khung)
        o_hoten.pack(fill=tk.X, pady=(2, 8))
        tk.Label(khung, text="Số điện thoại (tùy chọn)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_sdt = ttk.Entry(khung)
        o_sdt.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            kq = self._controller.tao_tai_khoan({
                "ten_dang_nhap": o_ten.get().strip(),
                "mat_khau": o_mk.get().strip(),
                "vai_tro": cb_vt.get(),
                "ho_ten": o_hoten.get().strip(),
                "so_dien_thoai": o_sdt.get().strip(),
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)
        GD.tao_nut(khung, text="💾 Tạo Tài Khoản", command=_luu, pady=10).pack(fill=tk.X)

    def _mo_form_sua(self, tk_chon=None):
        tk_chon = tk_chon or self._chon()
        if not tk_chon:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Cập nhật {tk_chon['ten_dang_nhap']}")
        cs.geometry("360x240")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)
        cb_vt = ttk.Combobox(khung, values=self.VAI_TRO, state="readonly")
        cb_vt.set(tk_chon["vai_tro"])
        cb_vt.pack(fill=tk.X, pady=(6, 10))
        cb_tt = ttk.Combobox(khung, values=["hoat_dong", "tam_khoa", "cho_kich_hoat"], state="readonly")
        cb_tt.set(tk_chon["trang_thai"])
        cb_tt.pack(fill=tk.X, pady=(0, 14))

        def _luu():
            kq = self._controller.cap_nhat_tai_khoan({
                "ma_nguoi_dung": tk_chon["ma_nguoi_dung"], "vai_tro": cb_vt.get(), "trang_thai": cb_tt.get()
            })
            if kq["thanh_cong"]:
                cs.destroy()
                self.tai_du_lieu()
        GD.tao_nut(khung, text="💾 Lưu Thay Đổi", command=_luu, pady=9).pack(fill=tk.X)

    def _khoa_mo(self, tk_chon=None):
        tk_chon = tk_chon or self._chon()
        if not tk_chon:
            return
        tt_moi = "tam_khoa" if tk_chon["trang_thai"] == "hoat_dong" else "hoat_dong"
        kq = self._controller.cap_nhat_tai_khoan({"ma_nguoi_dung": tk_chon["ma_nguoi_dung"], "trang_thai": tt_moi})
        messagebox.showinfo("Kết quả", kq["thong_bao"])
        self.tai_du_lieu()

    def _dat_lai_mk(self, tk_chon=None):
        tk_chon = tk_chon or self._chon()
        if not tk_chon:
            return
        mk = simpledialog.askstring("Đặt lại mật khẩu", f"Nhập mật khẩu mới cho {tk_chon['ten_dang_nhap']}:", parent=self._khung_cha)
        if mk:
            kq = self._controller.dat_lai_mat_khau(tk_chon["ma_nguoi_dung"], mk)
            messagebox.showinfo("Kết quả", kq["thong_bao"])


class ManHinhVaiTroPhanQuyen:
    """Vai trò & Phân quyền (Admin P9.2)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = AdminPhHvController(ket_noi)
        self._ds = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(cc, text="⚙️ Thiết lập quyền chức năng", command=self._sua_quyen,
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=6).pack(side=tk.LEFT, padx=3)

        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)
        cot = ("Mã vai trò", "Số tài khoản", "Phạm vi quyền chức năng được cấp")
        self.bang = ttk.Treeview(card, columns=cot, show="headings")
        for c, w in zip(cot, [130, 110, 560]):
            self.bang.heading(c, text=c)
            self.bang.column(c, width=w, anchor=tk.W if w > 200 else tk.CENTER)
        self.bang.pack(fill=tk.BOTH, expand=True)

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_thong_ke_vai_tro()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        for i in self.bang.get_children():
            self.bang.delete(i)
        self._ds = kq.get("du_lieu") or []
        for vt in self._ds:
            self.bang.insert("", tk.END, iid=vt["vai_tro"], values=(vt["vai_tro"], vt["so_tai_khoan"], vt["quyen_han"]))

    def _sua_quyen(self):
        sel = self.bang.selection()
        if not sel:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn 1 vai trò để sửa mô tả quyền chức năng.")
            return
        vt = next((x for x in self._ds if x["vai_tro"] == sel[0]), None)
        moi = simpledialog.askstring("Thiết lập quyền", f"Mô tả quyền chức năng của vai trò '{vt['vai_tro']}':",
                                     initialvalue=vt["quyen_han"], parent=self._khung_cha)
        if moi:
            ch = self._controller.lay_cau_hinh().get("du_lieu") or {}
            quyen = ch.get("phan_quyen_vai_tro", {})
            quyen[vt["vai_tro"]] = moi
            kq = self._controller.luu_cau_hinh({"phan_quyen_vai_tro": quyen})
            messagebox.showinfo("Kết quả", kq["thong_bao"])
            self.tai_du_lieu()


class ManHinhNhatKyHeThong:
    """Nhật ký hệ thống (Admin P9.3)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = AdminPhHvController(ket_noi)
        self._ds = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc, text="🔄 Làm mới nhật ký", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=12,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        cot = ("ID", "Tài khoản", "Địa chỉ IP", "Phương thức", "Lệnh / API", "Mã TT", "Nội dung thao tác", "Thời gian")
        cuon = ttk.Scrollbar(card, orient=tk.VERTICAL)
        self.bang = ttk.Treeview(card, columns=cot, show="headings", height=8, yscrollcommand=cuon.set)
        for c, w in zip(cot, [50, 90, 100, 75, 160, 60, 260, 135]):
            self.bang.heading(c, text=c)
            self.bang.column(c, width=w, anchor=tk.W if w >= 160 else tk.CENTER)
        cuon.config(command=self.bang.yview)
        self.bang.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        cuon.pack(side=tk.RIGHT, fill=tk.Y)
        self.bang.bind("<<TreeviewSelect>>", self._khi_chon)

        card_ct = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(card_ct, text="Chọn 1 dòng nhật ký để xem chi tiết gói tin & thiết bị.",
                                font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT)
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_nhat_ky()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        for i in self.bang.get_children():
            self.bang.delete(i)
        self._ds = kq.get("du_lieu") or []
        for lg in self._ds:
            self.bang.insert("", tk.END, iid=str(lg["ma_log"]), values=(
                lg["ma_log"], lg.get("ma_tai_khoan") or "Khách", lg["dia_chi_ip"],
                lg["phuong_thuc"], lg["duong_dan_api"], lg["ma_trang_thai_http"],
                lg["noi_dung_thao_tac"], lg.get("thoi_gian") or ""
            ))
        self.nhan_tt.config(text=f"✓ {len(self._ds)} bản ghi nhật ký", fg=GD.MAU_XANH_LA)

    def _khi_chon(self, _e):
        sel = self.bang.selection()
        if not sel:
            return
        lg = next((x for x in self._ds if str(x["ma_log"]) == sel[0]), None)
        if lg:
            self.nhan_ct.config(
                text=f"🛡️ Log #{lg['ma_log']} | Tài khoản: {lg.get('ma_tai_khoan') or 'Khách'} | IP: {lg['dia_chi_ip']} | Thời gian: {lg.get('thoi_gian')}\n"
                     f"• Thiết bị: {lg.get('thiet_bi_user_agent')} | Nội dung: {lg['noi_dung_thao_tac']}",
                fg=GD.MAU_CHU_CHINH
            )


class ManHinhCauHinhHeThong:
    """Cấu hình hệ thống (Admin P9.4): Tham số chung & Hỗ trợ phân công."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = AdminPhHvController(ket_noi)
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=28, pady=22,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)

        tk.Label(card, text="⚙️  Cấu hình Tham số Chung & Hỗ trợ Phân công", font=(GD.FONT_CHINH, 13, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 16))

        self.o_ten_tt = self._tao_o(card, "Tên trung tâm hiển thị")
        self.o_thoi_luong = self._tao_o(card, "Thời lượng buổi học chuẩn (phút)")
        self.o_han_dong = self._tao_o(card, "Ngày hạn đóng học phí hàng tháng")
        self.o_max_lop = self._tao_o(card, "Số lớp tối đa mỗi gia sư (Ngưỡng cảnh báo quá tải)")
        self.o_ts_diem = self._tao_o(card, "Trọng số điểm đánh giá CSAT khi xếp hạng phân công (%)")
        self.o_ts_kn = self._tao_o(card, "Trọng số kinh nghiệm khi xếp hạng phân công (%)")

        GD.tao_nut(card, text="💾 Lưu Cấu Hình Hệ Thống", command=self._luu, pady=10).pack(anchor=tk.W, pady=(10, 0))

    def _tao_o(self, cha, nhan):
        tk.Label(cha, text=nhan, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        e = ttk.Entry(cha, width=55)
        e.pack(anchor=tk.W, pady=(2, 10))
        return e

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_cau_hinh()
            self._khung_cha.after(0, lambda: self._nap(kq.get("du_lieu") or {}))
        threading.Thread(target=_tai, daemon=True).start()

    def _nap(self, ch):
        for o, k, df in [
            (self.o_ten_tt, "ten_trung_tam", "Trung Tâm Gia Sư Việt Trì"),
            (self.o_thoi_luong, "thoi_luong_buoi_chuan_phut", 90),
            (self.o_han_dong, "han_dong_hoc_phi_ngay", 10),
            (self.o_max_lop, "so_lop_toi_da_moi_gia_su", 5),
            (self.o_ts_diem, "trong_so_diem_danh_gia", 60),
            (self.o_ts_kn, "trong_so_kinh_nghiem", 40)
        ]:
            o.delete(0, tk.END)
            o.insert(0, str(ch.get(k, df)))

    def _luu(self):
        try:
            dl = {
                "ten_trung_tam": self.o_ten_tt.get().strip(),
                "thoi_luong_buoi_chuan_phut": int(self.o_thoi_luong.get().strip()),
                "han_dong_hoc_phi_ngay": int(self.o_han_dong.get().strip()),
                "so_lop_toi_da_moi_gia_su": int(self.o_max_lop.get().strip()),
                "trong_so_diem_danh_gia": int(self.o_ts_diem.get().strip()),
                "trong_so_kinh_nghiem": int(self.o_ts_kn.get().strip())
            }
        except ValueError:
            messagebox.showwarning("Sai định dạng", "Các tham số cấu hình phải là số nguyên!")
            return
        kq = self._controller.luu_cau_hinh(dl)
        messagebox.showinfo("Kết quả", kq["thong_bao"])

