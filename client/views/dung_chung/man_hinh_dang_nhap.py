# =============================================================================
# CLIENT VIEW: MÀN HÌNH ĐĂNG NHẬP - CLIENT/VIEWS/DUNG_CHUNG/MAN_HINH_DANG_NHAP.PY
# Mô tả: Giao diện Desktop Light Theme 2 cột với thẻ bo góc đổ bóng mềm
#        trên nền tím pastel (Trái: Minh họa 3D isometric; Phải: Form đăng nhập).
# =============================================================================

import os
import sys
import tkinter as tk
from tkinter import font as tkfont
from PIL import Image, ImageDraw, ImageFilter, ImageTk

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from common.cau_hinh import TEN_UNG_DUNG, CLIENT_KET_NOI_HOST, CLIENT_KET_NOI_PORT
from client.controllers.dang_nhap_controller import DangNhapController
from client.utils import giao_dien as GD
from client.utils.bieu_tuong import lay_icon, _ve_icon_pil

_MAU_NEN_NGOAI = "#D8D5FB"
_MAU_CARD = "#FFFFFF"
_MAU_INPUT_NEN = "#F4F5F8"
_MAU_TIM_NUT = "#4C1D95"
_MAU_TIM_NUT_HOVER = "#3B0764"
_DUONG_DAN_HERO = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "..", "assets", "login_hero.png")
)


def _hex_sang_rgb(mau_hex: str) -> tuple[int, int, int]:
    h = mau_hex.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _tao_anh_hinh_bo_goc(
    rong: int,
    cao: int,
    ban_kinh: int,
    mau_nen_ngoai: str,
    mau_ruot: str,
    mau_vien: str | None = None,
    do_day_vien: int = 1,
    icon_pil: Image.Image | None = None,
    icon_x: int = 0,
) -> ImageTk.PhotoImage:
    """Render hình chữ nhật bo góc khử răng cưa 4x dùng làm nền Input / Nút."""
    scale = 4
    w, h, r = rong * scale, cao * scale, ban_kinh * scale
    nen_rgb = _hex_sang_rgb(mau_nen_ngoai) + (255,)
    ruot_rgb = _hex_sang_rgb(mau_ruot) + (255,)

    anh = Image.new("RGBA", (w, h), nen_rgb)
    draw = ImageDraw.Draw(anh)
    if mau_vien:
        vien_rgb = _hex_sang_rgb(mau_vien) + (255,)
        draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=vien_rgb)
        pad = do_day_vien * scale
        draw.rounded_rectangle(
            (pad, pad, w - 1 - pad, h - 1 - pad),
            radius=max(2, r - pad),
            fill=ruot_rgb,
        )
    else:
        draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=ruot_rgb)

    anh = anh.resize((rong, cao), Image.Resampling.LANCZOS)
    if icon_pil is not None:
        ix = max(8, icon_x)
        iy = (cao - icon_pil.height) // 2
        anh.paste(icon_pil, (ix, iy), icon_pil)
    return ImageTk.PhotoImage(anh)


def _tao_anh_3_cham() -> ImageTk.PhotoImage:
    """Vẽ 3 chấm tròn dọc khử răng cưa 4x bên cạnh phần giới thiệu."""
    w, h, s = 18, 48, 4
    im = Image.new("RGBA", (w * s, h * s), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    for cy, mau in ((10, "#1E1B4B"), (24, "#CBD5E1"), (38, "#CBD5E1")):
        r = 3.2 * s
        cx = 9 * s
        d.ellipse((cx - r, cy * s - r, cx + r, cy * s + r), fill=_hex_sang_rgb(mau) + (255,))
    return ImageTk.PhotoImage(im.resize((w, h), Image.Resampling.LANCZOS))


def _tao_anh_the_do_bong(
    rong_the: int = 1030,
    cao_the: int = 648,
    le_bong: int = 28,
    ban_kinh: int = 20,
) -> tuple[ImageTk.PhotoImage, int, int]:
    """Tạo ảnh nền gồm backdrop tím nhạt, bóng đổ mềm và thẻ trắng bo góc."""
    tong_w = rong_the + le_bong * 2
    tong_h = cao_the + le_bong * 2
    anh = Image.new("RGBA", (tong_w, tong_h), _hex_sang_rgb(_MAU_NEN_NGOAI) + (255,))

    # Lớp bóng đổ Gaussian mờ phía dưới và lệch nhẹ xuống dưới giống UI mẫu
    lop_bong = Image.new("RGBA", (tong_w, tong_h), (0, 0, 0, 0))
    d_bong = ImageDraw.Draw(lop_bong)
    d_bong.rounded_rectangle(
        (le_bong + 2, le_bong + 10, le_bong + rong_the - 2, le_bong + cao_the + 12),
        radius=ban_kinh,
        fill=(76, 29, 149, 46),
    )
    lop_bong = lop_bong.filter(ImageFilter.GaussianBlur(radius=16))
    anh = Image.alpha_composite(anh, lop_bong)

    # Thẻ trắng bo góc (vẽ ở 2x trên vùng card rồi dán để viền mượt tuyệt đối)
    scale = 2
    the_2x = Image.new("RGBA", (rong_the * scale, cao_the * scale), (0, 0, 0, 0))
    d_the = ImageDraw.Draw(the_2x)
    d_the.rounded_rectangle(
        (0, 0, rong_the * scale - 1, cao_the * scale - 1),
        radius=ban_kinh * scale,
        fill=(255, 255, 255, 255),
    )
    # Điểm nhấn vầng tím rất nhạt chỉ ở mép ngoài góc dưới trái (không đè khung nội dung)
    d_the.ellipse(
        (-60 * scale, (cao_the - 175) * scale, 14 * scale, (cao_the - 101) * scale),
        fill=(241, 237, 255, 255),
    )
    # Che phần tràn ra ngoài góc bo bằng mask
    mat_na = Image.new("L", (rong_the * scale, cao_the * scale), 0)
    ImageDraw.Draw(mat_na).rounded_rectangle(
        (0, 0, rong_the * scale - 1, cao_the * scale - 1),
        radius=ban_kinh * scale,
        fill=255,
    )
    the_muot = the_2x.resize((rong_the, cao_the), Image.Resampling.LANCZOS)
    mat_na_1x = mat_na.resize((rong_the, cao_the), Image.Resampling.LANCZOS)

    # Dải sương tím pastel cực nhẹ ở đáy thẻ
    lop_day = Image.new("RGBA", (rong_the, cao_the), (0, 0, 0, 0))
    px_day = lop_day.load()
    chieu_cao_suong = 72
    for y in range(cao_the - chieu_cao_suong, cao_the):
        ti_le = (y - (cao_the - chieu_cao_suong)) / chieu_cao_suong
        alpha = int(28 * (ti_le ** 1.4))
        for x in range(rong_the):
            px_day[x, y] = (237, 233, 254, alpha)
    the_muot = Image.alpha_composite(the_muot, lop_day)

    anh.paste(the_muot, (le_bong, le_bong), mat_na_1x)
    return ImageTk.PhotoImage(anh), tong_w, tong_h


class ManHinhDangNhap:
    """Giao diện Desktop màn hình đăng nhập sáng, hiện đại, bo góc đổ bóng."""

    _TAI_KHOAN_NHANH = [
        ("Admin",     "admin",        "#EDE9FE", "#DDD6FE", "#5B21B6"),
        ("Giám đốc",  "giamdoc",      "#F3E8FF", "#E9D5FF", "#6D28D9"),
        ("CSKH",      "cskh_mai",     "#ECFDF5", "#D1FAE5", "#047857"),
        ("Đào tạo",   "daotao_tuan",  "#EFF6FF", "#DBEAFE", "#1D4ED8"),
        ("QLGS",      "qlgs_linh",    "#FEF3C7", "#FDE68A", "#B45309"),
        ("Kế toán",   "ketoan_lan",   "#FCE7F3", "#FBCFE8", "#BE185D"),
        ("Gia sư",    "giasu_quang",  "#E0F2FE", "#BAE6FD", "#0369A1"),
        ("Phụ huynh", "phuhuynh_an",  "#F0FDF4", "#DCFCE7", "#15803D"),
        ("Học viên",  "hocvien_minh", "#F1F5F9", "#E2E8F0", "#334155"),
    ]

    def __init__(
        self,
        cua_so_goc: tk.Tk,
        controller: DangNhapController,
        ham_dang_nhap_thanh_cong: callable,
        ham_mo_cong_tt: callable = None,
        ten_dn_mac_dinh: str = "",
    ):
        self.cua_so_goc = cua_so_goc
        self._controller = controller
        self._ham_thanh_cong = ham_dang_nhap_thanh_cong
        self._ham_mo_cong_tt = ham_mo_cong_tt
        self._ten_dn_mac_dinh = (ten_dn_mac_dinh or "").strip()

        GD.cau_hinh_style_ttk(self.cua_so_goc)
        self.cua_so_goc.title(f"{TEN_UNG_DUNG} — Đăng Nhập")
        self.cua_so_goc.geometry("1180x730")
        self.cua_so_goc.minsize(1060, 680)
        self.cua_so_goc.resizable(True, True)
        self.cua_so_goc.configure(bg=_MAU_NEN_NGOAI)
        try:
            self.cua_so_goc.state("zoomed")
        except tk.TclError:
            pass

        self._khung_chinh: tk.Frame | None = None
        self._hien_mk = False
        self._anh_refs: list = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        """Xây dựng thẻ đăng nhập bo góc đổ bóng mềm theo bố cục 2 cột."""
        self._khung_chinh = tk.Frame(self.cua_so_goc, bg=_MAU_NEN_NGOAI)
        self._khung_chinh.pack(fill=tk.BOTH, expand=True)

        rong_the, cao_the, le_bong = 1030, 648, 28
        anh_the, tong_w, tong_h = _tao_anh_the_do_bong(rong_the, cao_the, le_bong, ban_kinh=20)
        self._anh_refs.append(anh_the)

        san_khau = tk.Canvas(
            self._khung_chinh,
            width=tong_w,
            height=tong_h,
            bg=_MAU_NEN_NGOAI,
            highlightthickness=0,
            bd=0,
        )
        san_khau.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        san_khau.create_image(0, 0, anchor=tk.NW, image=anh_the)

        # Khung nội dung trắng đặt gọn bên trong phần ruột thẻ (tránh đè lên góc bo)
        khung_noi_dung = tk.Frame(san_khau, bg=_MAU_CARD, bd=0, highlightthickness=0)
        san_khau.create_window(
            le_bong + 18,
            le_bong + 12,
            anchor=tk.NW,
            width=rong_the - 36,
            height=cao_the - 24,
            window=khung_noi_dung,
        )

        # ═══════════════════════════════════════════════════════
        # CỘT TRÁI: MINH HỌA 3D ISOMETRIC & ĐĂNG NHẬP NHANH 9 VAI TRÒ
        # ═══════════════════════════════════════════════════════
        cot_trai = tk.Frame(khung_noi_dung, bg=_MAU_CARD, width=525)
        cot_trai.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        cot_trai.pack_propagate(False)

        self._dat_hinh_minh_hoa(cot_trai)

        khung_gioi_thieu = tk.Frame(cot_trai, bg=_MAU_CARD)
        khung_gioi_thieu.pack(fill=tk.X, padx=32, pady=(2, 0))

        khung_chu_trai = tk.Frame(khung_gioi_thieu, bg=_MAU_CARD)
        khung_chu_trai.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Label(
            khung_chu_trai,
            text="Quản lý Trung tâm Gia sư Việt Trì",
            font=(GD.FONT_CHINH, 14, "bold"),
            fg="#1E1B4B",
            bg=_MAU_CARD,
            anchor=tk.W,
        ).pack(anchor=tk.W, pady=(0, 3))

        tk.Label(
            khung_chu_trai,
            text="Ứng dụng Desktop kết nối đa luồng qua Socket TCP/IP\n"
                 "theo kiến trúc Client - Server & mô hình MVC.",
            font=(GD.FONT_CHINH, 9),
            fg=GD.MAU_CHU_PHU,
            bg=_MAU_CARD,
            justify=tk.LEFT,
        ).pack(anchor=tk.W)

        # 3 chấm tròn nhỏ mượt bên phải phần giới thiệu giống điểm nhấn ảnh mẫu
        img_dots = _tao_anh_3_cham()
        self._anh_refs.append(img_dots)
        tk.Label(
            khung_gioi_thieu, image=img_dots, bg=_MAU_CARD, bd=0, highlightthickness=0
        ).pack(side=tk.RIGHT, anchor=tk.S, padx=(8, 4), pady=(4, 2))

        # Nhãn máy chủ TCP
        hang_tcp = tk.Frame(cot_trai, bg=_MAU_CARD)
        hang_tcp.pack(fill=tk.X, padx=32, pady=(7, 0))
        tk.Label(
            hang_tcp,
            text=f"●  Máy chủ TCP: {CLIENT_KET_NOI_HOST}:{CLIENT_KET_NOI_PORT}",
            font=("Consolas", 8, "bold"),
            fg=GD.MAU_TIM_NOI,
            bg="#F5F3FF",
            padx=9,
            pady=3,
        ).pack(anchor=tk.W)

        # Dãy 9 nút Đăng nhập nhanh theo từng vai trò (bấm 1 lần tự động điền & gửi gói DANG_NHAP)
        khung_nhanh = tk.Frame(
            cot_trai, bg="#FAF9FF", padx=12, pady=8,
            highlightbackground="#E9E5FF", highlightthickness=1,
        )
        khung_nhanh.pack(fill=tk.X, padx=32, pady=(10, 0))

        tk.Label(
            khung_nhanh,
            text="ĐĂNG NHẬP NHANH THEO VAI TRÒ (1 CLICK)",
            font=(GD.FONT_CHINH, 8, "bold"),
            fg=_MAU_TIM_NUT,
            bg="#FAF9FF",
        ).pack(anchor=tk.W, pady=(0, 6))

        luoi_nhanh = tk.Frame(khung_nhanh, bg="#FAF9FF")
        luoi_nhanh.pack(fill=tk.X)
        for c in range(3):
            luoi_nhanh.grid_columnconfigure(c, weight=1, uniform="ql")

        self._cac_nut_nhanh: list[tk.Button] = []
        for idx, (nhan_vt, ten_tk, bg_n, bg_h, fg_n) in enumerate(self._TAI_KHOAN_NHANH):
            r, c = divmod(idx, 3)
            img_n = _tao_anh_hinh_bo_goc(136, 30, 7, "#FAF9FF", bg_n)
            img_h = _tao_anh_hinh_bo_goc(136, 30, 7, "#FAF9FF", bg_h)
            self._anh_refs.extend([img_n, img_h])
            btn = tk.Button(
                luoi_nhanh,
                text=nhan_vt,
                image=img_n,
                compound=tk.CENTER,
                font=(GD.FONT_CHINH, 8, "bold"),
                fg=fg_n,
                activeforeground=fg_n,
                bg="#FAF9FF",
                activebackground="#FAF9FF",
                relief=tk.FLAT,
                bd=0,
                highlightthickness=0,
                cursor="hand2",
                command=lambda u=ten_tk: self._dang_nhap_nhanh(u),
            )
            btn.grid(row=r, column=c, sticky="ew", padx=(0 if c == 0 else 5, 0), pady=(0 if r == 0 else 5, 0))
            btn.bind("<Enter>", lambda _e, b=btn, ih=img_h: b.config(image=ih))
            btn.bind("<Leave>", lambda _e, b=btn, inr=img_n: b.config(image=inr))
            self._cac_nut_nhanh.append(btn)

        # ═══════════════════════════════════════════════════════
        # CỘT PHẢI: FORM ĐĂNG NHẬP TỐI GIẢN SẠCH ĐẸP
        # ═══════════════════════════════════════════════════════
        cot_phai = tk.Frame(khung_noi_dung, bg=_MAU_CARD, width=468)
        cot_phai.pack(side=tk.RIGHT, fill=tk.BOTH)
        cot_phai.pack_propagate(False)

        khung_form = tk.Frame(cot_phai, bg=_MAU_CARD)
        khung_form.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=376)

        tk.Label(
            khung_form,
            text="Xin chào,\nChào mừng trở lại!",
            font=(GD.FONT_CHINH, 20, "bold"),
            fg=_MAU_TIM_NUT,
            bg=_MAU_CARD,
            justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(0, 3))

        tk.Label(
            khung_form,
            text="Đăng nhập tài khoản để truy cập hệ thống",
            font=(GD.FONT_CHINH, 9),
            fg=GD.MAU_CHU_PHU,
            bg=_MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 12))

        # Ô nhập Tên đăng nhập (bo góc nền xám mịn không viền thô)
        tk.Label(
            khung_form,
            text="Tên đăng nhập",
            font=(GD.FONT_CHINH, 9, "bold"),
            fg="#334155",
            bg=_MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 4))

        self.o_nhap_ten_dn, _ = self._tao_o_nhap_bo_goc(
            khung_form, icon_name="user", an_ky_tu=False
        )
        self.o_nhap_ten_dn.focus()

        # Ô nhập Mật khẩu
        tk.Label(
            khung_form,
            text="Mật khẩu",
            font=(GD.FONT_CHINH, 9, "bold"),
            fg="#334155",
            bg=_MAU_CARD,
        ).pack(anchor=tk.W, pady=(10, 4))

        self.o_nhap_mat_khau, khung_mk_trong = self._tao_o_nhap_bo_goc(
            khung_form, icon_name="lock", an_ky_tu=True
        )
        self.nut_xem_mk = tk.Button(
            khung_mk_trong,
            text="Hiện",
            font=(GD.FONT_CHINH, 8, "bold"),
            fg=GD.MAU_CHU_PHU,
            bg=_MAU_INPUT_NEN,
            activebackground=_MAU_INPUT_NEN,
            activeforeground=_MAU_TIM_NUT,
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            command=self._doi_che_do_mk,
        )
        self.nut_xem_mk.pack(side=tk.RIGHT, padx=(6, 4))

        # Nút Đăng Nhập bo góc màu tím đậm
        self._img_btn_login = _tao_anh_hinh_bo_goc(376, 42, 8, _MAU_CARD, _MAU_TIM_NUT)
        self._img_btn_login_hover = _tao_anh_hinh_bo_goc(376, 42, 8, _MAU_CARD, _MAU_TIM_NUT_HOVER)
        self._img_btn_login_dis = _tao_anh_hinh_bo_goc(376, 42, 8, _MAU_CARD, "#94A3B8")
        self._anh_refs.extend([self._img_btn_login, self._img_btn_login_hover, self._img_btn_login_dis])

        self.nut_dang_nhap = tk.Button(
            khung_form,
            text="Đăng Nhập",
            image=self._img_btn_login,
            compound=tk.CENTER,
            font=(GD.FONT_CHINH, 11, "bold"),
            fg="#FFFFFF",
            activeforeground="#FFFFFF",
            disabledforeground="#F8FAFC",
            bg=_MAU_CARD,
            activebackground=_MAU_CARD,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0,
            cursor="hand2",
            command=self._nhan_nut_dang_nhap,
        )
        self.nut_dang_nhap.pack(fill=tk.X, pady=(14, 0))
        self.nut_dang_nhap.bind(
            "<Enter>",
            lambda _e: self.nut_dang_nhap.config(image=self._img_btn_login_hover)
            if str(self.nut_dang_nhap.cget("state")) == "normal"
            else None,
        )
        self.nut_dang_nhap.bind(
            "<Leave>",
            lambda _e: self.nut_dang_nhap.config(image=self._img_btn_login)
            if str(self.nut_dang_nhap.cget("state")) == "normal"
            else None,
        )

        # Nhãn thông báo lỗi gọn gàng (chỉ chiếm chỗ tối thiểu khi trống)
        self.nhan_loi = tk.Label(
            khung_form,
            text="",
            font=(GD.FONT_CHINH, 9),
            fg=GD.MAU_DO,
            bg=_MAU_CARD,
            wraplength=370,
            justify=tk.LEFT,
        )
        self.nhan_loi.pack(anchor=tk.W, pady=(6, 0))

        if self._ten_dn_mac_dinh:
            self.o_nhap_ten_dn.delete(0, tk.END)
            self.o_nhap_ten_dn.insert(0, self._ten_dn_mac_dinh)
            self.o_nhap_mat_khau.focus_set()

        # Cổng thông tin dành cho Phụ huynh & Gia sư
        if callable(self._ham_mo_cong_tt):
            khung_cong = tk.Frame(
                khung_form,
                bg="#FAF9FF",
                padx=12,
                pady=10,
                highlightbackground="#E9E5FF",
                highlightthickness=1,
            )
            khung_cong.pack(fill=tk.X, pady=(6, 0))

            tk.Label(
                khung_cong,
                text="CỔNG THÔNG TIN TRUNG TÂM GIA SƯ VIỆT TRÌ",
                font=(GD.FONT_CHINH, 8, "bold"),
                fg=_MAU_TIM_NUT,
                bg="#FAF9FF",
            ).pack(anchor=tk.W, pady=(0, 2))

            tk.Label(
                khung_cong,
                text="Dành cho Phụ huynh xem lớp tuyển sinh / gửi nhu cầu & Gia sư ứng tuyển:",
                font=(GD.FONT_CHINH, 8),
                fg=GD.MAU_CHU_PHU,
                bg="#FAF9FF",
                wraplength=348,
                justify=tk.LEFT,
            ).pack(anchor=tk.W, pady=(0, 8))

            self._tao_nut_cong_bo_goc(
                khung_cong,
                text="Xem Tuyển Sinh & Gửi Nhu Cầu",
                icon_name="graduation",
                command=lambda: self._ham_mo_cong_tt(0),
                mau_nen="#ECFDF5",
                mau_hover="#D1FAE5",
                mau_chu=GD.MAU_XANH_LA,
            ).pack(fill=tk.X, pady=(0, 6))

            self._tao_nut_cong_bo_goc(
                khung_cong,
                text="Tuyển Dụng & Ứng Tuyển Gia Sư",
                icon_name="user_plus",
                command=lambda: self._ham_mo_cong_tt(2),
                mau_nen="#EDE9FE",
                mau_hover="#DDD6FE",
                mau_chu=_MAU_TIM_NUT,
            ).pack(fill=tk.X)

        tk.Label(
            khung_form,
            text="Mật khẩu mẫu mặc định trùng tên đăng nhập",
            font=(GD.FONT_CHINH, 8),
            fg=GD.MAU_CHU_PHU,
            bg=_MAU_CARD,
            justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(6, 0))

        self.cua_so_goc.bind("<Return>", lambda event: self._nhan_nut_dang_nhap())

    def _dat_hinh_minh_hoa(self, cot_trai: tk.Frame):
        """Hiển thị ảnh minh họa 3D isometric từ assets (fallback sang canvas nếu thiếu file)."""
        if os.path.exists(_DUONG_DAN_HERO):
            try:
                im = Image.open(_DUONG_DAN_HERO).convert("RGB")
                im = im.resize((412, 309), Image.Resampling.LANCZOS)
                tk_im = ImageTk.PhotoImage(im)
                self._anh_refs.append(tk_im)
                lbl = tk.Label(cot_trai, image=tk_im, bg=_MAU_CARD, bd=0, highlightthickness=0)
                lbl.pack(pady=(12, 2))
                return
            except Exception:
                pass

        canvas = tk.Canvas(cot_trai, width=412, height=300, bg=_MAU_CARD, highlightthickness=0)
        canvas.pack(pady=(12, 2))
        self._ve_minh_hoa_du_phong(canvas)

    def _tao_o_nhap_bo_goc(self, cha: tk.Frame, icon_name: str, an_ky_tu: bool = False):
        """Tạo ô nhập bo góc dùng Canvas để giữ nguyên icon và chữ khi đổi trạng thái focus."""
        w, h = 376, 42
        img_thuong = _tao_anh_hinh_bo_goc(w, h, 8, _MAU_CARD, _MAU_INPUT_NEN)
        img_focus = _tao_anh_hinh_bo_goc(w, h, 8, _MAU_CARD, "#FFFFFF", mau_vien=GD.MAU_TIM_NOI, do_day_vien=2)
        self._anh_refs.extend([img_thuong, img_focus])

        hop = tk.Canvas(cha, width=w, height=h, bg=_MAU_CARD, bd=0, highlightthickness=0)
        hop.pack(fill=tk.X)
        bg_id = hop.create_image(0, 0, anchor=tk.NW, image=img_thuong)

        ruot = tk.Frame(hop, bg=_MAU_INPUT_NEN, bd=0, highlightthickness=0)
        hop.create_window(w // 2, h // 2, anchor=tk.CENTER, width=w - 20, height=h - 10, window=ruot)

        ico_thuong = lay_icon(icon_name, size=15, mau="#64748B")
        ico_focus = lay_icon(icon_name, size=15, mau=_MAU_TIM_NUT)
        self._anh_refs.extend([ico_thuong, ico_focus])

        lbl_ico = tk.Label(ruot, image=ico_thuong, bg=_MAU_INPUT_NEN, bd=0)
        lbl_ico.pack(side=tk.LEFT, padx=(2, 8))

        entry = tk.Entry(
            ruot,
            font=(GD.FONT_CHINH, 10),
            bg=_MAU_INPUT_NEN,
            fg=GD.MAU_CHU_CHINH,
            relief=tk.FLAT,
            bd=0,
            insertbackground=_MAU_TIM_NUT,
            show="●" if an_ky_tu else "",
        )
        entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        def _cap_nhat_nen(dang_focus: bool):
            nen_ruot = "#FFFFFF" if dang_focus else _MAU_INPUT_NEN
            hop.itemconfig(bg_id, image=img_focus if dang_focus else img_thuong)
            ruot.config(bg=nen_ruot)
            lbl_ico.config(bg=nen_ruot, image=ico_focus if dang_focus else ico_thuong)
            entry.config(bg=nen_ruot)
            if hasattr(self, "nut_xem_mk") and self.nut_xem_mk.master is ruot:
                self.nut_xem_mk.config(bg=nen_ruot, activebackground=nen_ruot)

        entry.bind("<FocusIn>", lambda _e: _cap_nhat_nen(True))
        entry.bind("<FocusOut>", lambda _e: _cap_nhat_nen(False))
        for w_click in (hop, ruot, lbl_ico):
            w_click.bind("<Button-1>", lambda _e: entry.focus_set())
        return entry, ruot

    def _tao_nut_cong_bo_goc(
        self,
        cha: tk.Frame,
        text: str,
        icon_name: str,
        command: callable,
        mau_nen: str,
        mau_hover: str,
        mau_chu: str,
    ) -> tk.Button:
        """Tạo nút Cổng thông tin bo góc mềm mịn giữ nguyên icon và chức năng."""
        w, h = 350, 34
        chu_hien = f"     {text}"
        fnt = tkfont.Font(family=GD.FONT_CHINH, size=9, weight="bold")
        tw = fnt.measure(chu_hien)
        icon_x = (w - tw) // 2 - 2
        ico_pil = _ve_icon_pil(icon_name, 15, mau_chu)
        img_thuong = _tao_anh_hinh_bo_goc(w, h, 8, "#FAF9FF", mau_nen, icon_pil=ico_pil, icon_x=icon_x)
        img_hover = _tao_anh_hinh_bo_goc(w, h, 8, "#FAF9FF", mau_hover, icon_pil=ico_pil, icon_x=icon_x)
        self._anh_refs.extend([img_thuong, img_hover])

        nut = tk.Button(
            cha,
            text=chu_hien,
            image=img_thuong,
            compound=tk.CENTER,
            font=(GD.FONT_CHINH, 9, "bold"),
            fg=mau_chu,
            activeforeground=mau_chu,
            bg="#FAF9FF",
            activebackground="#FAF9FF",
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0,
            cursor="hand2",
            command=command,
        )
        nut.bind("<Enter>", lambda _e: nut.config(image=img_hover))
        nut.bind("<Leave>", lambda _e: nut.config(image=img_thuong))
        return nut

    def _doi_che_do_mk(self):
        self._hien_mk = not self._hien_mk
        self.o_nhap_mat_khau.config(show="" if self._hien_mk else "●")
        self.nut_xem_mk.config(text="Ẩn" if self._hien_mk else "Hiện")

    def _ve_minh_hoa_du_phong(self, cv: tk.Canvas):
        """Minh họa vector dự phòng nếu thiếu tệp ảnh login_hero.png."""
        cv.create_oval(30, 30, 140, 140, fill="#EDE9FE", outline="")
        cv.create_oval(320, 210, 430, 320, fill="#E0E7FF", outline="")
        cv.create_rectangle(105, 55, 375, 250, fill="#5B21B6", outline="#4C1D95", width=2)
        cv.create_rectangle(115, 65, 365, 240, fill="#FFFFFF", outline="")
        cv.create_rectangle(115, 65, 175, 240, fill="#7C3AED", outline="")
        cv.create_rectangle(195, 165, 215, 215, fill="#C4B5FD", outline="")
        cv.create_rectangle(225, 135, 245, 215, fill="#8B5CF6", outline="")
        cv.create_rectangle(255, 110, 275, 215, fill="#5B21B6", outline="")

    def _dang_nhap_nhanh(self, ten_dang_nhap: str):
        """Điền sẵn tài khoản & mật khẩu mặc định theo vai trò rồi đăng nhập ngay qua Socket."""
        self.o_nhap_ten_dn.delete(0, tk.END)
        self.o_nhap_ten_dn.insert(0, ten_dang_nhap)
        self.o_nhap_mat_khau.delete(0, tk.END)
        self.o_nhap_mat_khau.insert(0, ten_dang_nhap)
        self._nhan_nut_dang_nhap()

    def _nhan_nut_dang_nhap(self):
        ten_dn = self.o_nhap_ten_dn.get().strip()
        mat_khau = self.o_nhap_mat_khau.get().strip()

        self.nut_dang_nhap.config(text="Đang kết nối...", state=tk.DISABLED, image=self._img_btn_login_dis)
        self.nhan_loi.config(text="")
        self.cua_so_goc.update()

        ket_qua = self._controller.thuc_hien_dang_nhap(ten_dn, mat_khau)

        self.nut_dang_nhap.config(text="Đăng Nhập", state=tk.NORMAL, image=self._img_btn_login)

        if ket_qua["thanh_cong"]:
            self._khung_chinh.destroy()
            self._ham_thanh_cong(ket_qua["vai_tro"])
        else:
            self.nhan_loi.config(text=f"⚠ {ket_qua['thong_bao']}")
            self.o_nhap_mat_khau.delete(0, tk.END)
