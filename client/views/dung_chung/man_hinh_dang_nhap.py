# =============================================================================
# CLIENT VIEW: MÀN HÌNH ĐĂNG NHẬP - CLIENT/VIEWS/DUNG_CHUNG/MAN_HINH_DANG_NHAP.PY
# Mô tả: Giao diện Desktop Light Theme 2 cột (Trái: Minh họa hệ thống;
#        Phải: Form đăng nhập tối giản Trắng - Tím).
# =============================================================================

import tkinter as tk
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from common.cau_hinh import TEN_UNG_DUNG, CLIENT_KET_NOI_HOST, CLIENT_KET_NOI_PORT
from client.controllers.dang_nhap_controller import DangNhapController
from client.utils import giao_dien as GD
from client.utils.bieu_tuong import lay_icon


class ManHinhDangNhap:
    """Giao diện Desktop màn hình đăng nhập sáng, hiện đại, chia 2 cột."""

    def __init__(self, cua_so_goc: tk.Tk, controller: DangNhapController,
                 ham_dang_nhap_thanh_cong: callable,
                 ham_mo_cong_tt: callable = None,
                 ten_dn_mac_dinh: str = ""):
        self.cua_so_goc = cua_so_goc
        self._controller = controller
        self._ham_thanh_cong = ham_dang_nhap_thanh_cong
        self._ham_mo_cong_tt = ham_mo_cong_tt
        self._ten_dn_mac_dinh = (ten_dn_mac_dinh or "").strip()

        GD.cau_hinh_style_ttk(self.cua_so_goc)
        self.cua_so_goc.title(f"{TEN_UNG_DUNG} — Đăng Nhập")
        self.cua_so_goc.geometry("1120x680")
        self.cua_so_goc.minsize(920, 580)
        self.cua_so_goc.resizable(True, True)
        self.cua_so_goc.configure(bg=GD.MAU_NEN)
        try:
            self.cua_so_goc.state("zoomed")
        except tk.TclError:
            pass

        self._khung_chinh: tk.Frame | None = None
        self._hien_mk = False
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        """Xây dựng giao diện 2 cột trên nền sáng hiện đại."""
        self._khung_chinh = tk.Frame(self.cua_so_goc, bg=GD.MAU_NEN)
        self._khung_chinh.pack(fill=tk.BOTH, expand=True)

        khung_noi_dung = tk.Frame(
            self._khung_chinh, bg=GD.MAU_CARD,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1
        )
        khung_noi_dung.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=1000, height=580)

        # ═══════════════════════════════════════════════════════
        # CỘT TRÁI: MINH HỌA KIẾN TRÚC CLIENT-SERVER & GIỚI THIỆU
        # ═══════════════════════════════════════════════════════
        cot_trai = tk.Frame(khung_noi_dung, bg="#F8F7FF", width=510)
        cot_trai.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        cot_trai.pack_propagate(False)

        canvas = tk.Canvas(cot_trai, width=460, height=340, bg="#F8F7FF", highlightthickness=0)
        canvas.pack(pady=(35, 10))
        self._ve_minh_hoa(canvas)

        tk.Label(
            cot_trai,
            text="Quản lý Trung tâm Gia sư Việt Trì",
            font=(GD.FONT_CHINH, 16, "bold"),
            fg=GD.MAU_CHU_CHINH, bg="#F8F7FF"
        ).pack(anchor=tk.W, padx=36, pady=(6, 4))

        tk.Label(
            cot_trai,
            text="Ứng dụng Desktop kết nối đa luồng qua Socket TCP/IP\n"
                 "theo kiến trúc Client - Server & mô hình MVC.",
            font=(GD.FONT_CHINH, 10),
            fg=GD.MAU_CHU_PHU, bg="#F8F7FF",
            justify=tk.LEFT
        ).pack(anchor=tk.W, padx=36)

        tk.Label(
            cot_trai,
            text=f"● Máy chủ TCP: {CLIENT_KET_NOI_HOST}:{CLIENT_KET_NOI_PORT}",
            font=("Consolas", 9, "bold"),
            fg=GD.MAU_TIM_NOI, bg="#F8F7FF"
        ).pack(anchor=tk.W, padx=36, pady=(16, 0))

        # ═══════════════════════════════════════════════════════
        # CỘT PHẢI: FORM ĐĂNG NHẬP SẠCH ĐẸP
        # ═══════════════════════════════════════════════════════
        cot_phai = tk.Frame(khung_noi_dung, bg=GD.MAU_CARD, width=490)
        cot_phai.pack(side=tk.RIGHT, fill=tk.BOTH)
        cot_phai.pack_propagate(False)

        khung_form = tk.Frame(cot_phai, bg=GD.MAU_CARD)
        khung_form.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=370)

        tk.Label(
            khung_form,
            text="Xin chào,\nChào mừng trở lại!",
            font=(GD.FONT_CHINH, 22, "bold"),
            fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD,
            justify=tk.LEFT
        ).pack(anchor=tk.W, pady=(0, 6))

        tk.Label(
            khung_form,
            text="Đăng nhập tài khoản để truy cập hệ thống",
            font=(GD.FONT_CHINH, 10),
            fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD
        ).pack(anchor=tk.W, pady=(0, 22))

        tk.Label(
            khung_form, text="Tên đăng nhập",
            font=(GD.FONT_CHINH, 9, "bold"),
            fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD
        ).pack(anchor=tk.W, pady=(0, 4))

        khung_ten = tk.Frame(khung_form, bg="#FFFFFF", padx=10, pady=8,
                             highlightbackground=GD.MAU_VIEN_DAM, highlightthickness=1)
        khung_ten.pack(fill=tk.X, pady=(0, 14))
        ico_u = lay_icon("user", size=16, mau="#64748B")
        lbl_iu = tk.Label(khung_ten, image=ico_u, bg="#FFFFFF")
        lbl_iu._icon_ref = ico_u
        lbl_iu.pack(side=tk.LEFT, padx=(0, 8))
        self.o_nhap_ten_dn = tk.Entry(
            khung_ten, font=(GD.FONT_CHINH, 11),
            bg="#FFFFFF", fg=GD.MAU_CHU_CHINH,
            relief=tk.FLAT, bd=0, insertbackground=GD.MAU_TIM_CHINH
        )
        self.o_nhap_ten_dn.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.o_nhap_ten_dn.bind("<FocusIn>", lambda _e: khung_ten.config(highlightbackground=GD.MAU_TIM_NOI, highlightthickness=2))
        self.o_nhap_ten_dn.bind("<FocusOut>", lambda _e: khung_ten.config(highlightbackground=GD.MAU_VIEN_DAM, highlightthickness=1))
        self.o_nhap_ten_dn.focus()

        tk.Label(
            khung_form, text="Mật khẩu",
            font=(GD.FONT_CHINH, 9, "bold"),
            fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD
        ).pack(anchor=tk.W, pady=(0, 4))

        khung_mk = tk.Frame(khung_form, bg="#FFFFFF", padx=10, pady=8,
                            highlightbackground=GD.MAU_VIEN_DAM, highlightthickness=1)
        khung_mk.pack(fill=tk.X, pady=(0, 20))
        ico_l = lay_icon("lock", size=16, mau="#64748B")
        lbl_il = tk.Label(khung_mk, image=ico_l, bg="#FFFFFF")
        lbl_il._icon_ref = ico_l
        lbl_il.pack(side=tk.LEFT, padx=(0, 8))
        self.o_nhap_mat_khau = tk.Entry(
            khung_mk, font=(GD.FONT_CHINH, 11), show="●",
            bg="#FFFFFF", fg=GD.MAU_CHU_CHINH,
            relief=tk.FLAT, bd=0, insertbackground=GD.MAU_TIM_CHINH
        )
        self.o_nhap_mat_khau.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.o_nhap_mat_khau.bind("<FocusIn>", lambda _e: khung_mk.config(highlightbackground=GD.MAU_TIM_NOI, highlightthickness=2))
        self.o_nhap_mat_khau.bind("<FocusOut>", lambda _e: khung_mk.config(highlightbackground=GD.MAU_VIEN_DAM, highlightthickness=1))

        self.nut_xem_mk = tk.Button(
            khung_mk, text="Hiện", font=(GD.FONT_CHINH, 8, "bold"),
            fg=GD.MAU_CHU_PHU, bg="#FFFFFF", activebackground="#F1F5F9",
            relief=tk.FLAT, bd=0, cursor="hand2", command=self._doi_che_do_mk
        )
        self.nut_xem_mk.pack(side=tk.RIGHT, padx=(6, 0))

        self.nut_dang_nhap = GD.tao_nut(
            khung_form,
            text="Đăng Nhập",
            command=self._nhan_nut_dang_nhap,
            mau_nen=GD.MAU_TIM_CHINH,
            mau_chu=GD.MAU_CHU_TRANG,
            font_size=11, pady=11,
        )
        self.nut_dang_nhap.pack(fill=tk.X)

        self.nhan_loi = tk.Label(
            khung_form,
            text="",
            font=(GD.FONT_CHINH, 10),
            fg=GD.MAU_DO, bg=GD.MAU_CARD,
            wraplength=360, justify=tk.LEFT
        )
        self.nhan_loi.pack(anchor=tk.W, pady=(12, 0))

        if self._ten_dn_mac_dinh:
            self.o_nhap_ten_dn.delete(0, tk.END)
            self.o_nhap_ten_dn.insert(0, self._ten_dn_mac_dinh)
            self.o_nhap_mat_khau.focus_set()

        if callable(self._ham_mo_cong_tt):
            khung_cong = tk.Frame(
                khung_form, bg="#F8FAFC", padx=14, pady=12,
                highlightbackground=GD.MAU_VIEN, highlightthickness=1,
            )
            khung_cong.pack(fill=tk.X, pady=(16, 0))
            tk.Label(
                khung_cong,
                text="CỔNG THÔNG TIN TRUNG TÂM GIA SƯ VIỆT TRÌ",
                font=(GD.FONT_CHINH, 9, "bold"),
                fg=GD.MAU_TIM_CHINH, bg="#F8FAFC",
            ).pack(anchor=tk.W, pady=(0, 6))
            tk.Label(
                khung_cong,
                text="Dành cho Phụ huynh xem lớp tuyển sinh / gửi nhu cầu học & Gia sư nộp hồ sơ ứng tuyển:",
                font=(GD.FONT_CHINH, 8),
                fg=GD.MAU_CHU_PHU, bg="#F8FAFC", wraplength=340, justify=tk.LEFT,
            ).pack(anchor=tk.W, pady=(0, 8))

            hang_nut_cong = tk.Frame(khung_cong, bg="#F8FAFC")
            hang_nut_cong.pack(fill=tk.X)
            GD.tao_nut(
                hang_nut_cong,
                text="Xem Tuyển Sinh & Gửi Nhu Cầu",
                icon="graduation",
                command=lambda: self._ham_mo_cong_tt(0),
                mau_nen="#ECFDF5", mau_chu=GD.MAU_XANH_LA, font_size=9, padx=10, pady=7,
            ).pack(fill=tk.X, pady=(0, 6))
            GD.tao_nut(
                hang_nut_cong,
                text="Tuyển Dụng & Ứng Tuyển Gia Sư",
                icon="user_plus",
                command=lambda: self._ham_mo_cong_tt(2),
                mau_nen="#EDE9FE", mau_chu=GD.MAU_TIM_CHINH, font_size=9, padx=10, pady=7,
            ).pack(fill=tk.X)

        tk.Label(
            khung_form,
            text="Tài khoản mẫu: cskh_mai | daotao_tuan | admin\n(Mật khẩu mặc định trùng tên đăng nhập)",
            font=(GD.FONT_CHINH, 9),
            fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD,
            justify=tk.LEFT
        ).pack(anchor=tk.W, pady=(14, 0))

        self.cua_so_goc.bind("<Return>", lambda event: self._nhan_nut_dang_nhap())

    def _doi_che_do_mk(self):
        self._hien_mk = not self._hien_mk
        self.o_nhap_mat_khau.config(show="" if self._hien_mk else "●")
        self.nut_xem_mk.config(text="Ẩn" if self._hien_mk else "Hiện")

    def _ve_minh_hoa(self, cv: tk.Canvas):
        """Vẽ minh họa vector bảng điều khiển & kết nối mạng tông tím sáng."""
        # Các hình trang trí nền pastel
        cv.create_oval(30, 30, 140, 140, fill="#EDE9FE", outline="")
        cv.create_oval(320, 210, 430, 320, fill="#E0E7FF", outline="")
        cv.create_rectangle(350, 35, 395, 80, fill="#DDD6FE", outline="")

        # Màn hình Dashboard minh họa ở giữa
        cv.create_rectangle(105, 55, 375, 250, fill="#5B21B6", outline="#4C1D95", width=2)
        cv.create_rectangle(115, 65, 365, 240, fill="#FFFFFF", outline="")

        # Thanh bên trái giả lập trên hình minh họa
        cv.create_rectangle(115, 65, 175, 240, fill="#7C3AED", outline="")
        cv.create_rectangle(125, 85, 165, 97, fill="#DDD6FE", outline="")
        cv.create_rectangle(125, 108, 160, 118, fill="#A78BFA", outline="")
        cv.create_rectangle(125, 128, 160, 138, fill="#A78BFA", outline="")

        # Biểu đồ cột trong màn hình minh họa
        cv.create_rectangle(195, 165, 215, 215, fill="#C4B5FD", outline="")
        cv.create_rectangle(225, 135, 245, 215, fill="#8B5CF6", outline="")
        cv.create_rectangle(255, 110, 275, 215, fill="#5B21B6", outline="")
        cv.create_rectangle(285, 145, 305, 215, fill="#A78BFA", outline="")
        cv.create_rectangle(315, 125, 335, 215, fill="#7C3AED", outline="")

        # 2 Khối Server / Client kết nối Socket
        cv.create_rectangle(45, 190, 115, 285, fill="#4C1D95", outline="")
        cv.create_rectangle(55, 205, 105, 222, fill="#8B5CF6", outline="")
        cv.create_rectangle(55, 232, 105, 249, fill="#A78BFA", outline="")
        cv.create_oval(92, 260, 102, 270, fill="#10B981", outline="")

        # Đường truyền gói tin TCP
        cv.create_line(115, 235, 165, 235, fill="#10B981", width=3, dash=(6, 4))
        cv.create_oval(135, 229, 147, 241, fill="#10B981", outline="")

        # Thẻ thông báo nhỏ nổi bên phải
        cv.create_rectangle(305, 195, 425, 275, fill="#FFFFFF", outline="#DDD6FE", width=2)
        cv.create_oval(320, 212, 346, 238, fill="#EDE9FE", outline="")
        cv.create_text(333, 225, text="✓", fill="#5B21B6", font=(GD.FONT_CHINH, 11, "bold"))
        cv.create_rectangle(356, 215, 412, 225, fill="#C4B5FD", outline="")
        cv.create_rectangle(356, 232, 398, 240, fill="#E5E7EB", outline="")
        cv.create_text(365, 258, text="TCP Socket Ready", fill="#10B981", font=(GD.FONT_CHINH, 8, "bold"))

    def _nhan_nut_dang_nhap(self):
        ten_dn = self.o_nhap_ten_dn.get().strip()
        mat_khau = self.o_nhap_mat_khau.get().strip()

        self.nut_dang_nhap.config(text="Đang kết nối...", state=tk.DISABLED, bg="#94A3B8")
        self.nhan_loi.config(text="")
        self.cua_so_goc.update()

        ket_qua = self._controller.thuc_hien_dang_nhap(ten_dn, mat_khau)

        self.nut_dang_nhap.config(text="Đăng Nhập", state=tk.NORMAL, bg=GD.MAU_TIM_CHINH)

        if ket_qua["thanh_cong"]:
            self._khung_chinh.destroy()
            self._ham_thanh_cong(ket_qua["vai_tro"])
        else:
            self.nhan_loi.config(text=f"⚠ {ket_qua['thong_bao']}")
            self.o_nhap_mat_khau.delete(0, tk.END)
