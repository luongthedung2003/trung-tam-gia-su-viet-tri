# =============================================================================
# CLIENT VIEW: QUẢN TRỊ HỆ THỐNG (ADMIN) - CLIENT/VIEWS/ADMIN/MAN_HINH_ADMIN.PY
# Đủ 4 Menu · 12 thao tác lá theo sơ đồ 01/10 (P9.1 - P9.4):
#   1. Tài khoản: Xem DS, Tạo, Cập nhật, Khóa/mở khóa, Đặt lại mật khẩu
#   2. Vai trò & phân quyền: Xem DS vai trò, Quản lý & Thiết lập quyền
#   3. Nhật ký hệ thống: Xem nhật ký, Xem chi tiết nhật ký
#   4. Cấu hình hệ thống: Cấu hình tham số chung & Hỗ trợ phân công
# =============================================================================

import copy
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from common.cau_hinh import (
    DS_CHUC_NANG_MA_TRAN,
    DS_VAI_TRO_MA_TRAN,
    MA_TRAN_PHAN_QUYEN_MAC_DINH,
    VAI_TRO_KHACH_NGOAI,
)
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
    """Vai trò & Ma trận Phân quyền (Admin P9.2)."""

    THU_TU_MUC = ["NONE", "VIEW", "EDIT", "APPROVE", "FULL"]
    KIEU_MUC = {
        "FULL":    ("✓ Toàn quyền", "#DCFCE7", "#15803D"),
        "APPROVE": ("✔ Phê duyệt",  "#EDE9FE", "#6D28D9"),
        "EDIT":    ("✎ Thao tác",   "#DBEAFE", "#1D4ED8"),
        "VIEW":    ("👁 Chỉ xem",   "#F1F5F9", "#334155"),
        "NONE":    ("—",            "#F8FAFC", "#94A3B8"),
    }
    MO_TA_MUC = {
        "FULL":    "Toàn quyền: Được xem, tạo mới, chỉnh sửa, xóa và phê duyệt toàn bộ nghiệp vụ thuộc nhóm chức năng này.",
        "APPROVE": "Phê duyệt: Được xem và xác nhận duyệt hoặc từ chối/trả lại đề xuất (ví dụ: duyệt bảng lương, nhận lớp).",
        "EDIT":    "Thao tác: Được xem, tạo mới hoặc cập nhật dữ liệu trong phạm vi phụ trách (không gồm quyền duyệt cấp cao).",
        "VIEW":    "Chỉ xem: Chỉ được xem danh sách, chi tiết và biểu đồ; mọi nút thêm, sửa, xóa hoặc duyệt sẽ bị chặn (403).",
        "NONE":    "Không có quyền: Ẩn chức năng khỏi thanh menu sidebar và chặn mọi yêu cầu truy cập với mã 403.",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = AdminPhHvController(ket_noi)
        self._ds = []
        self._ma_tran = copy.deepcopy(MA_TRAN_PHAN_QUYEN_MAC_DINH)
        self._o_widgets: dict[tuple[str, str], tk.Label] = {}
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        self._nb = ttk.Notebook(self._khung_cha)
        self._nb.pack(fill=tk.BOTH, expand=True)

        tab_mt = tk.Frame(self._nb, bg=GD.MAU_NEN, padx=4, pady=6)
        tab_ds = tk.Frame(self._nb, bg=GD.MAU_NEN, padx=4, pady=6)
        self._nb.add(tab_mt, text="  📊 Ma trận phân quyền (9 Vai trò × 12 Chức năng)  ")
        self._nb.add(tab_ds, text="  👥 Danh sách Vai trò & Phạm vi  ")

        # ── TAB 1: MA TRẬN PHÂN QUYỀN ──
        cc_mt = tk.Frame(tab_mt, bg=GD.MAU_CARD, padx=14, pady=10,
                         highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc_mt.pack(fill=tk.X, pady=(0, 10))

        hang_nut = tk.Frame(cc_mt, bg=GD.MAU_CARD)
        hang_nut.pack(fill=tk.X)
        GD.tao_nut(hang_nut, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(hang_nut, text="💾 Lưu ma trận", command=self._luu_ma_tran,
                   mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(hang_nut, text="↺ Khôi phục mặc định", command=self._khoi_phuc_mac_dinh,
                   mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)

        self.nhan_tt_mt = tk.Label(hang_nut, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                   fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt_mt.pack(side=tk.RIGHT, padx=4)

        chu_thich = tk.Frame(cc_mt, bg=GD.MAU_CARD)
        chu_thich.pack(fill=tk.X, pady=(8, 0))
        tk.Label(chu_thich, text="Ký hiệu (rê chuột để xem ý nghĩa · nhấp từng ô để đổi quyền):",
                 font=(GD.FONT_CHINH, 8, "italic"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 8))
        self._tooltip_muc: dict[str, dict] = {}
        for muc in ("FULL", "APPROVE", "EDIT", "VIEW", "NONE"):
            nhan, nen, chu = self.KIEU_MUC[muc]
            lbl_muc = tk.Label(
                chu_thich, text=f" {nhan} ", font=(GD.FONT_CHINH, 8, "bold"),
                bg=nen, fg=chu, padx=6, pady=2, cursor="question_arrow",
                highlightbackground=GD.MAU_VIEN, highlightthickness=1,
            )
            lbl_muc.pack(side=tk.LEFT, padx=3)
            self._tooltip_muc[muc] = GD.gan_tooltip(lbl_muc, self.MO_TA_MUC[muc])

        khung_luoi_wrap = tk.Frame(tab_mt, bg=GD.MAU_CARD, padx=10, pady=10,
                                   highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        khung_luoi_wrap.pack(fill=tk.BOTH, expand=True)

        self._cv_mt = tk.Canvas(khung_luoi_wrap, bg=GD.MAU_CARD, highlightthickness=0)
        sb_y = ttk.Scrollbar(khung_luoi_wrap, orient=tk.VERTICAL, command=self._cv_mt.yview)
        sb_x = ttk.Scrollbar(khung_luoi_wrap, orient=tk.HORIZONTAL, command=self._cv_mt.xview)
        self._cv_mt.configure(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)

        sb_y.pack(side=tk.RIGHT, fill=tk.Y)
        sb_x.pack(side=tk.BOTTOM, fill=tk.X)
        self._cv_mt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._khung_bang_mt = tk.Frame(self._cv_mt, bg=GD.MAU_VIEN)
        self._cv_win_id = self._cv_mt.create_window((0, 0), window=self._khung_bang_mt, anchor=tk.NW)
        self._khung_bang_mt.bind("<Configure>", lambda _e: self._cv_mt.configure(scrollregion=self._cv_mt.bbox("all")))
        self._cv_mt.bind("<Configure>", self._khi_resize_canvas_mt)

        self._dung_luoi_ma_tran()

        # ── TAB 2: DANH SÁCH VAI TRÒ & MÔ TẢ PHẠM VI ──
        cc = tk.Frame(tab_ds, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(cc, text="📊 Chỉnh quyền trên Ma trận", command=lambda: self._nb.select(0),
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=6).pack(side=tk.LEFT, padx=3)

        card = tk.Frame(tab_ds, bg=GD.MAU_CARD, padx=14, pady=14,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)
        cot = ("Mã vai trò", "Số tài khoản", "Phạm vi quyền chức năng được cấp")
        self.bang = ttk.Treeview(card, columns=cot, show="headings")
        for c, w in zip(cot, [120, 100, 680]):
            self.bang.heading(c, text=c)
            self.bang.column(c, width=w, stretch=(w > 200), anchor=tk.W if w > 200 else tk.CENTER)
        self.bang.pack(fill=tk.BOTH, expand=True)

    def _khi_resize_canvas_mt(self, event):
        req_w = self._khung_bang_mt.winfo_reqwidth()
        self._cv_mt.itemconfigure(self._cv_win_id, width=max(event.width, req_w))

    def _dung_luoi_ma_tran(self):
        for w in self._khung_bang_mt.winfo_children():
            w.destroy()
        self._o_widgets.clear()

        self._khung_bang_mt.grid_columnconfigure(0, weight=3, minsize=270)
        for col_idx in range(1, len(DS_VAI_TRO_MA_TRAN) + 1):
            self._khung_bang_mt.grid_columnconfigure(col_idx, weight=1, minsize=82)

        tk.Label(
            self._khung_bang_mt, text="Nhóm chức năng / Nghiệp vụ",
            font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_TIM_CHINH, bg="#F1F5F9",
            anchor=tk.W, padx=10, pady=9,
        ).grid(row=0, column=0, sticky="nsew", padx=(0, 1), pady=(0, 1))

        for c_idx, (_ma_vt, ten_vt) in enumerate(DS_VAI_TRO_MA_TRAN, start=1):
            tk.Label(
                self._khung_bang_mt, text=ten_vt,
                font=(GD.FONT_CHINH, 9, "bold"), fg="#1E293B", bg="#F1F5F9",
                anchor=tk.CENTER, padx=4, pady=9,
            ).grid(row=0, column=c_idx, sticky="nsew", padx=(0, 1), pady=(0, 1))

        for r_idx, (ma_cn, ten_cn) in enumerate(DS_CHUC_NANG_MA_TRAN, start=1):
            nen_hang = "#FFFFFF" if r_idx % 2 == 1 else "#FAFBFD"
            tk.Label(
                self._khung_bang_mt, text=ten_cn,
                font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_CHINH, bg=nen_hang,
                anchor=tk.W, padx=10, pady=7, wraplength=275, justify=tk.LEFT,
            ).grid(row=r_idx, column=0, sticky="nsew", padx=(0, 1), pady=(0, 1))

            for c_idx, (ma_vt, _ten_vt) in enumerate(DS_VAI_TRO_MA_TRAN, start=1):
                muc = self._ma_tran.get(ma_cn, {}).get(ma_vt, "NONE")
                nhan, nen_o, mau_o = self.KIEU_MUC.get(muc, self.KIEU_MUC["NONE"])
                o_bg = tk.Frame(self._khung_bang_mt, bg=nen_hang, padx=4, pady=5)
                o_bg.grid(row=r_idx, column=c_idx, sticky="nsew", padx=(0, 1), pady=(0, 1))
                lbl = tk.Label(
                    o_bg, text=nhan, font=(GD.FONT_CHINH, 8, "bold"),
                    bg=nen_o, fg=mau_o, padx=6, pady=3, cursor="hand2",
                )
                lbl.pack(expand=True, fill=tk.X)
                lbl.bind("<Button-1>", lambda _e, cn=ma_cn, vt=ma_vt: self._doi_o_quyen(cn, vt))
                self._o_widgets[(ma_cn, ma_vt)] = lbl

    def _cap_nhat_o_giao_dien(self, ma_cn: str, ma_vt: str):
        lbl = self._o_widgets.get((ma_cn, ma_vt))
        if not lbl or not lbl.winfo_exists():
            return
        muc = self._ma_tran.get(ma_cn, {}).get(ma_vt, "NONE")
        nhan, nen_o, mau_o = self.KIEU_MUC.get(muc, self.KIEU_MUC["NONE"])
        lbl.config(text=nhan, bg=nen_o, fg=mau_o)

    def _doi_o_quyen(self, ma_cn: str, ma_vt: str):
        if ma_cn == "quan_tri_he_thong" and ma_vt == "admin":
            messagebox.showinfo("Quyền mặc định", "Vai trò Admin luôn giữ Toàn quyền quản trị hệ thống.", parent=self._khung_cha)
            return
        if ma_vt in VAI_TRO_KHACH_NGOAI and MA_TRAN_PHAN_QUYEN_MAC_DINH.get(ma_cn, {}).get(ma_vt, "NONE") == "NONE":
            messagebox.showinfo(
                "Giới hạn bảo mật",
                "Vai trò ngoài trung tâm (Gia sư / Phụ huynh / Học viên) không hỗ trợ cấp chéo nghiệp vụ quản trị nội bộ.\n"
                "Chỉ 5 vai trò nhân sự nội bộ (Giám đốc, Kế toán, CSKH, QLGS, Đào tạo) mới hỗ trợ cấp chéo toàn hệ thống.",
                parent=self._khung_cha,
            )
            return
        hien_tai = self._ma_tran.get(ma_cn, {}).get(ma_vt, "NONE")
        idx = (self.THU_TU_MUC.index(hien_tai) + 1) % len(self.THU_TU_MUC) if hien_tai in self.THU_TU_MUC else 0
        moi = self.THU_TU_MUC[idx]
        self._ma_tran.setdefault(ma_cn, {})[ma_vt] = moi
        self._cap_nhat_o_giao_dien(ma_cn, ma_vt)
        self.nhan_tt_mt.config(text="● Có thay đổi chưa lưu", fg=GD.MAU_CAM)

    def _luu_ma_tran(self):
        kq = self._controller.luu_cau_hinh({"ma_tran_phan_quyen": self._ma_tran})
        if kq.get("thanh_cong"):
            self.nhan_tt_mt.config(text="✓ Đã lưu ma trận phân quyền", fg=GD.MAU_XANH_LA)
            self.tai_du_lieu()
            messagebox.showinfo("Thành công", "Đã lưu Ma trận phân quyền hệ thống.", parent=self._khung_cha)
        else:
            messagebox.showerror("Lỗi", kq.get("thong_bao") or "Không thể lưu ma trận phân quyền.", parent=self._khung_cha)

    def _khoi_phuc_mac_dinh(self):
        if not messagebox.askyesno("Khôi phục mặc định", "Đặt lại toàn bộ Ma trận phân quyền về cấu hình chuẩn ban đầu?", parent=self._khung_cha):
            return
        self._ma_tran = copy.deepcopy(MA_TRAN_PHAN_QUYEN_MAC_DINH)
        for ma_cn, _ in DS_CHUC_NANG_MA_TRAN:
            for ma_vt, _ in DS_VAI_TRO_MA_TRAN:
                self._cap_nhat_o_giao_dien(ma_cn, ma_vt)
        self._luu_ma_tran()

    def tai_du_lieu(self):
        self.nhan_tt_mt.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq_vt = self._controller.lay_thong_ke_vai_tro()
            kq_ch = self._controller.lay_cau_hinh()
            self._khung_cha.after(0, lambda: self._hien_thi(kq_vt, kq_ch))

        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq_vt, kq_ch=None):
        for i in self.bang.get_children():
            self.bang.delete(i)
        self._ds = kq_vt.get("du_lieu") or []
        for vt in self._ds:
            self.bang.insert("", tk.END, iid=vt["vai_tro"], values=(vt["vai_tro"], vt["so_tai_khoan"], vt["quyen_han"]))

        ch = (kq_ch or {}).get("du_lieu") or {}
        mt_luu = ch.get("ma_tran_phan_quyen") or {}
        self._ma_tran = copy.deepcopy(MA_TRAN_PHAN_QUYEN_MAC_DINH)
        for ma_cn, hang in mt_luu.items():
            if ma_cn in self._ma_tran and isinstance(hang, dict):
                self._ma_tran[ma_cn].update(hang)
        for ma_cn, _ in DS_CHUC_NANG_MA_TRAN:
            for ma_vt, _ in DS_VAI_TRO_MA_TRAN:
                self._cap_nhat_o_giao_dien(ma_cn, ma_vt)
        self.nhan_tt_mt.config(
            text=f"✓ {len(DS_CHUC_NANG_MA_TRAN)} chức năng · {len(DS_VAI_TRO_MA_TRAN)} vai trò",
            fg=GD.MAU_XANH_LA,
        )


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
        cot = ("ID", "Tài khoản", "Địa chỉ IP", "Giao thức", "Hành động", "Mã PH", "Nội dung thao tác", "Thời gian")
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
                lg.get("giao_thuc") or "", lg.get("hanh_dong") or "", lg.get("ma_phan_hoi") or "",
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
                     f"• Client: {lg.get('ung_dung_client') or ''} | Nội dung: {lg['noi_dung_thao_tac']}",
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

