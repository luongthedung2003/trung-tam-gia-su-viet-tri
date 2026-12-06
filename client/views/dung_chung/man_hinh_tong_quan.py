# =============================================================================
# CLIENT VIEW: TRANG TỔNG QUAN THEO VAI TRÒ - MAN_HINH_TONG_QUAN.PY
# Mô tả: Hiển thị Bảng điều khiển Tổng quan cá nhân hóa theo từng vai trò
#        (Admin, Giám đốc, CSKH, Đào tạo, QLGS, Kế toán, Gia sư, Phụ huynh, Học viên)
#        với số liệu thực tế từ Server, lối tắt chức năng và thông báo mới.
# =============================================================================

import queue
import threading
import tkinter as tk
from tkinter import font as tkfont
from PIL import Image, ImageDraw, ImageTk

from common import giao_thuc as GT
from client.models.phien_dang_nhap import PhienDangNhap
from client.utils import giao_dien as GD
from client.utils.bieu_tuong import _ve_icon_pil, lay_icon

_VIEN_NHAT = "#E4E2F5"
_BG_PHU = "#F8F7FF"
_CHU_INDIGO = "#1E1B4B"
_TIM_DAM = "#4C1D95"
_TIM_HOVER = "#3B0764"

_CAU_HINH_VAI_TRO = {
    "admin": {
        "mo_ta": "Quản trị tài khoản người dùng, phân quyền RBAC, theo dõi nhật ký hoạt động và cấu hình hệ thống.",
        "nut_chinh": ("Quản lý tài khoản", "lock", "Tài khoản"),
        "bang_td": "Nhật ký hoạt động hệ thống gần đây",
        "bang_menu": "Nhật ký hệ thống",
        "loi_tat": [
            ("Tài khoản", "lock", "#EDE9FE", "#5B21B6"),
            ("Vai trò & phân quyền", "shield", "#E0F2FE", "#0369A1"),
            ("Nhật ký hệ thống", "clipboard", "#ECFDF5", "#047857"),
            ("Cấu hình hệ thống", "settings", "#FEF3C7", "#B45309"),
        ],
    },
    "giam_doc": {
        "mo_ta": "Theo dõi toàn cảnh tình hình học viên, lớp học, doanh thu học phí và công nợ toàn trung tâm.",
        "nut_chinh": ("Mở Dashboard điều hành", "chart", "Dashboard điều hành"),
        "bang_td": "Tổng hợp chỉ số vận hành trung tâm",
        "bang_menu": "Biểu đồ Học phí & Công nợ",
        "loi_tat": [
            ("Dashboard điều hành", "chart", "#EDE9FE", "#5B21B6"),
            ("Biểu đồ Học phí & Công nợ", "wallet", "#DCFCE7", "#047857"),
            ("Biểu đồ Lớp học theo Môn", "book", "#E0F2FE", "#0369A1"),
            ("Biểu đồ Hiệu suất Gia sư", "award", "#FEF3C7", "#B45309"),
        ],
    },
    "cskh": {
        "mo_ta": "Tiếp nhận nhu cầu tuyển sinh, tư vấn phụ huynh và hoàn tất hồ sơ xác nhận đăng ký nhập học.",
        "nut_chinh": ("Thêm nhu cầu mới", "plus_circle", "Thêm nhu cầu mới"),
        "bang_td": "Nhu cầu tuyển sinh mới nhất",
        "bang_menu": "Danh sách nhu cầu",
        "loi_tat": [
            ("Danh sách nhu cầu", "clipboard", "#EDE9FE", "#5B21B6"),
            ("Thêm nhu cầu mới", "plus", "#ECFDF5", "#047857"),
            ("Xác nhận đăng ký", "check_circle", "#E0F2FE", "#0369A1"),
            ("Hồ sơ phụ huynh & HV", "users", "#FEF3C7", "#B45309"),
        ],
    },
    "dao_tao": {
        "mo_ta": "Điều phối học viên xếp lớp, quản lý lớp học, lịch học – phòng học và phân công gia sư giảng dạy.",
        "nut_chinh": ("Học viên chờ xếp lớp", "user_plus", "Học viên chờ xếp lớp"),
        "bang_td": "Lớp học & hoạt động đào tạo gần đây",
        "bang_menu": "Lớp học",
        "loi_tat": [
            ("Học viên chờ xếp lớp", "user_plus", "#EDE9FE", "#5B21B6"),
            ("Lớp học", "graduation", "#E0F2FE", "#0369A1"),
            ("Lịch học cố định & Phòng học", "calendar", "#ECFDF5", "#047857"),
            ("Phân công gia sư", "users", "#FEF3C7", "#B45309"),
        ],
    },
    "qlgs": {
        "mo_ta": "Thẩm định hồ sơ ứng viên gia sư, phê duyệt chuyên môn và đánh giá hiệu suất giảng dạy.",
        "nut_chinh": ("Duyệt ứng viên gia sư", "users", "Ứng viên gia sư"),
        "bang_td": "Hồ sơ & Ứng viên gia sư mới nhất",
        "bang_menu": "Hồ sơ gia sư",
        "loi_tat": [
            ("Ứng viên gia sư", "users", "#EDE9FE", "#5B21B6"),
            ("Hồ sơ gia sư", "user", "#E0F2FE", "#0369A1"),
            ("Chuyên môn gia sư", "award", "#ECFDF5", "#047857"),
            ("Hiệu suất gia sư", "chart", "#FEF3C7", "#B45309"),
        ],
    },
    "ke_toan": {
        "mo_ta": "Quản lý hóa đơn học phí, ghi nhận phiếu thu, theo dõi công nợ và tổng hợp chi trả thù lao gia sư.",
        "nut_chinh": ("Khoản phải thu & Phiếu thu", "wallet", "Khoản phải thu & Phiếu thu"),
        "bang_td": "Hóa đơn học phí & công nợ gần đây",
        "bang_menu": "Công nợ",
        "loi_tat": [
            ("Khoản phải thu & Phiếu thu", "clipboard", "#EDE9FE", "#5B21B6"),
            ("Công nợ", "wallet", "#FEE2E2", "#DC2626"),
            ("Tổng hợp & Tính thù lao", "chart", "#ECFDF5", "#047857"),
            ("Đối soát Thu - Chi", "activity", "#E0F2FE", "#0369A1"),
        ],
    },
    "gia_su": {
        "mo_ta": "Theo dõi lớp đang phụ trách, đề xuất nhận lớp mới, lịch dạy theo tuần và bảng kê thù lao cá nhân.",
        "nut_chinh": ("Xem lịch dạy theo tuần", "calendar", "Lịch dạy theo tuần"),
        "bang_td": "Lớp phụ trách & Đề xuất nhận lớp",
        "bang_menu": "Lớp của tôi",
        "loi_tat": [
            ("Lịch dạy theo tuần", "calendar", "#EDE9FE", "#5B21B6"),
            ("Buổi dạy & Điểm danh", "book", "#ECFDF5", "#047857"),
            ("Đề xuất nhận lớp", "award", "#E0F2FE", "#0369A1"),
            ("Thù lao", "wallet", "#FEF3C7", "#B45309"),
        ],
    },
    "phu_huynh": {
        "mo_ta": "Theo dõi tiến độ lớp học của học viên, thời khóa biểu hàng tuần, nhận xét buổi học và học phí.",
        "nut_chinh": ("Xem thời khóa biểu", "calendar", "Thời khóa biểu"),
        "bang_td": "Lớp học & Khoản học phí của học viên",
        "bang_menu": "Lớp học của học viên",
        "loi_tat": [
            ("Lớp học của học viên", "book", "#EDE9FE", "#5B21B6"),
            ("Thời khóa biểu", "calendar", "#E0F2FE", "#0369A1"),
            ("Kết quả học tập", "award", "#ECFDF5", "#047857"),
            ("Khoản phải đóng & Công nợ", "wallet", "#FEF3C7", "#B45309"),
        ],
    },
    "hoc_vien": {
        "mo_ta": "Xem danh sách lớp đang theo học, lịch học hàng tuần và kết quả điểm danh, nhận xét từ gia sư.",
        "nut_chinh": ("Xem thời khóa biểu", "calendar", "Thời khóa biểu"),
        "bang_td": "Lịch học & Lớp đang theo học",
        "bang_menu": "Thời khóa biểu",
        "loi_tat": [
            ("Lớp học của tôi", "book", "#EDE9FE", "#5B21B6"),
            ("Thời khóa biểu", "calendar", "#E0F2FE", "#0369A1"),
            ("Kết quả học tập", "award", "#ECFDF5", "#047857"),
            ("Thông báo", "bell", "#FEF3C7", "#B45309"),
        ],
    },
}


def _dinh_dang_tien(gia_tri) -> str:
    try:
        return f"{int(round(float(gia_tri or 0))):,}đ"
    except (TypeError, ValueError):
        return "0đ"


def _hex_sang_rgb(mau_hex: str) -> tuple[int, int, int]:
    h = mau_hex.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _tao_anh_nut_pill(
    rong: int, cao: int, ban_kinh: int,
    mau_nen_ngoai: str, mau_ruot: str,
    icon_pil: Image.Image | None = None, icon_x: int = 12,
) -> ImageTk.PhotoImage:
    scale = 4
    w, h, r = rong * scale, cao * scale, ban_kinh * scale
    anh = Image.new("RGBA", (w, h), _hex_sang_rgb(mau_nen_ngoai) + (255,))
    draw = ImageDraw.Draw(anh)
    draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=_hex_sang_rgb(mau_ruot) + (255,))
    anh = anh.resize((rong, cao), Image.Resampling.LANCZOS)
    if icon_pil is not None:
        anh.paste(icon_pil, (max(8, icon_x), (cao - icon_pil.height) // 2), icon_pil)
    return ImageTk.PhotoImage(anh)


class ManHinhTongQuan:
    """Trang Tổng quan chuyên biệt cho từng vai trò, lấy số liệu thực tế từ Server."""

    def __init__(
        self,
        khung_cha: tk.Frame,
        ket_noi,
        chuyen_menu: callable,
        mo_thong_bao: callable = None,
    ):
        self._khung_cha = khung_cha
        self._ket_noi = ket_noi
        self._phien = PhienDangNhap.lay_the_hien()
        self._chuyen_menu = chuyen_menu
        self._mo_thong_bao = mo_thong_bao
        self._vai_tro = self._phien.vai_tro or "cskh"
        self._cau_hinh = _CAU_HINH_VAI_TRO.get(self._vai_tro, _CAU_HINH_VAI_TRO["cskh"])
        self._anh_refs: list = []
        self._kpi_widgets: list[dict] = []
        self._hang_doi: queue.Queue = queue.Queue()

        self._xay_dung_giao_dien()
        self.tai_du_lieu()

    def _tao_nut_bo_goc(
        self, cha: tk.Widget, text: str, command: callable,
        mau_nen: str, mau_chu: str, mau_hover: str | None = None,
        bg_cha: str = GD.MAU_CARD, icon_name: str = "",
        rong: int | None = None, cao: int = 36, font_size: int = 9,
    ) -> tk.Button:
        fnt = tkfont.Font(family=GD.FONT_CHINH, size=font_size, weight="bold")
        chu_hien = f"     {text}" if icon_name else text
        tw = fnt.measure(chu_hien)
        w = rong or (tw + 30)
        mh = mau_hover or GD._dieu_chinh_mau_hex(mau_nen, 0.92)
        ico = _ve_icon_pil(icon_name, 14, mau_chu) if icon_name else None
        ix = (w - tw) // 2 - 2

        img_n = _tao_anh_nut_pill(w, cao, 9, bg_cha, mau_nen, icon_pil=ico, icon_x=ix)
        img_h = _tao_anh_nut_pill(w, cao, 9, bg_cha, mh, icon_pil=ico, icon_x=ix)
        self._anh_refs.extend([img_n, img_h])

        btn = tk.Button(
            cha, text=chu_hien, image=img_n, compound=tk.CENTER,
            font=(GD.FONT_CHINH, font_size, "bold"),
            fg=mau_chu, activeforeground=mau_chu,
            bg=bg_cha, activebackground=bg_cha,
            relief=tk.FLAT, bd=0, highlightthickness=0, cursor="hand2",
            command=command,
        )
        btn.bind("<Enter>", lambda _e: btn.config(image=img_h))
        btn.bind("<Leave>", lambda _e: btn.config(image=img_n))
        return btn

    def _xay_dung_giao_dien(self):
        # ── 1. BANNER CHÀO MỪNG & HÀNH ĐỘNG CHÍNH ──
        hero_wrap = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        hero_wrap.pack(fill=tk.X, pady=(0, 14))
        tk.Frame(hero_wrap, bg=GD.MAU_TIM_NOI, width=5).pack(side=tk.LEFT, fill=tk.Y)

        hero = tk.Frame(hero_wrap, bg=GD.MAU_CARD, padx=22, pady=16)
        hero.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        trai = tk.Frame(hero, bg=GD.MAU_CARD)
        trai.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        ten_hien_thi = getattr(self._phien, "ho_ten", "") or self._phien.ten_dang_nhap
        hang_chao = tk.Frame(trai, bg=GD.MAU_CARD)
        hang_chao.pack(anchor=tk.W)
        tk.Label(
            hang_chao,
            text=f"Xin chào, {ten_hien_thi}!",
            font=(GD.FONT_CHINH, 18, "bold"),
            fg=_CHU_INDIGO, bg=GD.MAU_CARD,
        ).pack(side=tk.LEFT)
        tk.Label(
            hang_chao,
            text=f"  {self._phien.ten_vai_tro}  ",
            font=(GD.FONT_CHINH, 9, "bold"),
            fg=GD.MAU_TIM_CHINH, bg=GD.MAU_TIM_NHAT,
            pady=3,
        ).pack(side=tk.LEFT, padx=(12, 0))

        tk.Label(
            trai,
            text=self._cau_hinh["mo_ta"],
            font=(GD.FONT_CHINH, 10),
            fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD,
            wraplength=680, justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(5, 0))

        phai = tk.Frame(hero, bg=GD.MAU_CARD)
        phai.pack(side=tk.RIGHT, padx=(14, 0))

        nut_td, nut_ico, nut_menu = self._cau_hinh["nut_chinh"]
        self._tao_nut_bo_goc(
            phai, text=nut_td, icon_name=nut_ico,
            command=lambda m=nut_menu: self._chuyen_menu(m),
            mau_nen=_TIM_DAM, mau_hover=_TIM_HOVER, mau_chu="#FFFFFF",
            bg_cha=GD.MAU_CARD, cao=38, font_size=9,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self._tao_nut_bo_goc(
            phai, text="Làm mới", icon_name="refresh",
            command=self.tai_du_lieu,
            mau_nen="#F1F5F9", mau_hover="#E2E8F0", mau_chu="#334155",
            bg_cha=GD.MAU_CARD, cao=38, font_size=9,
        ).pack(side=tk.LEFT)

        # ── 2. 4 THẺ CHỈ SỐ KPI THEO VAI TRÒ ──
        khung_kpi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        khung_kpi.pack(fill=tk.X, pady=(0, 14))
        for i in range(4):
            khung_kpi.grid_columnconfigure(i, weight=1, uniform="tq_kpi")

        self._kpi_widgets = []
        mac_dinh_kpi = self._mac_dinh_kpi_theo_vai_tro()
        for idx, (ico_k, tieu_de, gia_tri, phu_de, mau_chinh, mau_nhat, menu_dich) in enumerate(mac_dinh_kpi):
            card = tk.Frame(
                khung_kpi, bg=GD.MAU_CARD,
                highlightbackground=_VIEN_NHAT, highlightthickness=1,
                cursor="hand2" if menu_dich else "",
            )
            card.grid(row=0, column=idx, sticky="nsew", padx=(0, 0 if idx == 3 else 12))
            tk.Frame(card, bg=mau_chinh, height=3).pack(fill=tk.X)

            ruot = tk.Frame(card, bg=GD.MAU_CARD, padx=16, pady=13)
            ruot.pack(fill=tk.BOTH, expand=True)

            hang_top = tk.Frame(ruot, bg=GD.MAU_CARD)
            hang_top.pack(fill=tk.X)
            tk.Label(
                hang_top, text=tieu_de, font=(GD.FONT_CHINH, 9, "bold"),
                fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD,
            ).pack(side=tk.LEFT)

            badge = tk.Frame(hang_top, bg=mau_nhat, padx=7, pady=6)
            badge.pack(side=tk.RIGHT)
            ico = lay_icon(ico_k, size=16, mau=mau_chinh)
            lbl_i = tk.Label(badge, image=ico, bg=mau_nhat)
            lbl_i._icon_ref = ico
            lbl_i.pack()

            lbl_val = tk.Label(
                ruot, text=gia_tri, font=(GD.FONT_CHINH, 20, "bold"),
                fg=_CHU_INDIGO, bg=GD.MAU_CARD, anchor=tk.W,
            )
            lbl_val.pack(anchor=tk.W, pady=(6, 2))

            lbl_sub = tk.Label(
                ruot, text=phu_de, font=(GD.FONT_CHINH, 8),
                fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, anchor=tk.W,
            )
            lbl_sub.pack(anchor=tk.W)

            self._kpi_widgets.append({
                "card": card, "ruot": ruot,
                "lbl_title": hang_top.winfo_children()[0],
                "lbl_val": lbl_val, "lbl_sub": lbl_sub,
                "menu": menu_dich,
            })

            if menu_dich:
                for wg in (card, ruot, hang_top, lbl_val, lbl_sub):
                    wg.bind("<Button-1>", lambda _e, m=menu_dich: self._chuyen_menu(m))

        # ── 3. KHU VỰC 2 CỘT: DỮ LIỆU GẦN ĐÂY | LỐI TẮT & THÔNG BÁO ──
        khung_duoi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        khung_duoi.pack(fill=tk.BOTH, expand=True)
        khung_duoi.grid_columnconfigure(0, weight=3, uniform="tq_bot")
        khung_duoi.grid_columnconfigure(1, weight=2, uniform="tq_bot")

        # Cột trái: Danh sách công việc / dữ liệu gần đây của vai trò
        card_trai = tk.Frame(
            khung_duoi, bg=GD.MAU_CARD, padx=18, pady=15,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        card_trai.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        hdr_trai = tk.Frame(card_trai, bg=GD.MAU_CARD)
        hdr_trai.pack(fill=tk.X, pady=(0, 10))
        tk.Label(
            hdr_trai, text=self._cau_hinh["bang_td"],
            font=(GD.FONT_CHINH, 12, "bold"), fg=_CHU_INDIGO, bg=GD.MAU_CARD,
        ).pack(side=tk.LEFT)
        self._tao_nut_bo_goc(
            hdr_trai, text="Xem tất cả", icon_name="search",
            command=lambda m=self._cau_hinh["bang_menu"]: self._chuyen_menu(m),
            mau_nen="#F5F3FF", mau_hover="#EDE9FE", mau_chu=GD.MAU_TIM_CHINH,
            bg_cha=GD.MAU_CARD, cao=30, font_size=8,
        ).pack(side=tk.RIGHT)

        self._khung_ds_gan_day = tk.Frame(card_trai, bg=GD.MAU_CARD)
        self._khung_ds_gan_day.pack(fill=tk.BOTH, expand=True)
        self._hien_thi_dong_cho(self._khung_ds_gan_day, "Đang tải dữ liệu thực tế từ Server...")

        # Cột phải: Lối tắt chức năng + Thông báo mới
        cot_phai = tk.Frame(khung_duoi, bg=GD.MAU_NEN)
        cot_phai.grid(row=0, column=1, sticky="nsew")

        card_lt = tk.Frame(
            cot_phai, bg=GD.MAU_CARD, padx=18, pady=14,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        card_lt.pack(fill=tk.X, pady=(0, 12))
        tk.Label(
            card_lt, text="Truy cập nhanh chức năng",
            font=(GD.FONT_CHINH, 11, "bold"), fg=_CHU_INDIGO, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 10))

        luoi_lt = tk.Frame(card_lt, bg=GD.MAU_CARD)
        luoi_lt.pack(fill=tk.X)
        luoi_lt.grid_columnconfigure(0, weight=1, uniform="lt")
        luoi_lt.grid_columnconfigure(1, weight=1, uniform="lt")

        for i, (ten_m, ico_m, bg_m, fg_m) in enumerate(self._cau_hinh["loi_tat"]):
            r, c = divmod(i, 2)
            o_lt = tk.Frame(luoi_lt, bg=bg_m, padx=12, pady=10, cursor="hand2")
            o_lt.grid(row=r, column=c, sticky="ew", padx=(0, 8 if c == 0 else 0), pady=(0, 8 if r == 0 else 0))

            ico = lay_icon(ico_m, size=15, mau=fg_m)
            lbl_i = tk.Label(o_lt, image=ico, bg=bg_m, cursor="hand2")
            lbl_i._icon_ref = ico
            lbl_i.pack(side=tk.LEFT, padx=(0, 8))

            lbl_t = tk.Label(
                o_lt, text=ten_m, font=(GD.FONT_CHINH, 9, "bold"),
                fg=fg_m, bg=bg_m, anchor=tk.W, cursor="hand2",
            )
            lbl_t.pack(side=tk.LEFT, fill=tk.X, expand=True)

            for wg in (o_lt, lbl_i, lbl_t):
                wg.bind("<Button-1>", lambda _e, m=ten_m: self._chuyen_menu(m))

        card_tb = tk.Frame(
            cot_phai, bg=GD.MAU_CARD, padx=18, pady=14,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        card_tb.pack(fill=tk.BOTH, expand=True)
        hdr_tb = tk.Frame(card_tb, bg=GD.MAU_CARD)
        hdr_tb.pack(fill=tk.X, pady=(0, 8))
        tk.Label(
            hdr_tb, text="Thông báo mới",
            font=(GD.FONT_CHINH, 11, "bold"), fg=_CHU_INDIGO, bg=GD.MAU_CARD,
        ).pack(side=tk.LEFT)
        if callable(self._mo_thong_bao):
            self._tao_nut_bo_goc(
                hdr_tb, text="Mở hộp thư", icon_name="bell",
                command=self._mo_thong_bao,
                mau_nen="#F1F5F9", mau_hover="#E2E8F0", mau_chu="#475569",
                bg_cha=GD.MAU_CARD, cao=28, font_size=8,
            ).pack(side=tk.RIGHT)

        self._khung_tb_gan_day = tk.Frame(card_tb, bg=GD.MAU_CARD)
        self._khung_tb_gan_day.pack(fill=tk.BOTH, expand=True)
        self._hien_thi_dong_cho(self._khung_tb_gan_day, "Đang tải thông báo...")

    def _mac_dinh_kpi_theo_vai_tro(self) -> list[tuple]:
        """Khung KPI mặc định phù hợp từng vai trò trước khi nhận số liệu từ Server."""
        vt = self._vai_tro
        if vt == "admin":
            return [
                ("users", "Tổng tài khoản", "...", "Tài khoản trong hệ thống", "#5B21B6", "#EDE9FE", "Tài khoản"),
                ("check_circle", "Đang hoạt động", "...", "Tài khoản trạng thái mở", "#059669", "#DCFCE7", "Tài khoản"),
                ("shield", "Nhóm vai trò", "...", "Nhóm phân quyền RBAC", "#0284C7", "#E0F2FE", "Vai trò & phân quyền"),
                ("clipboard", "Nhật ký hệ thống", "...", "Sự kiện ghi nhận gần nhất", "#D97706", "#FEF3C7", "Nhật ký hệ thống"),
            ]
        if vt == "giam_doc":
            return [
                ("users", "Học viên đang học", "...", "Tổng học viên hoạt động", "#5B21B6", "#EDE9FE", "Biểu đồ Học viên theo Khối"),
                ("graduation", "Lớp đang hoạt động", "...", "Lớp đang giảng dạy", "#0284C7", "#E0F2FE", "Biểu đồ Lớp học theo Môn"),
                ("wallet", "Doanh thu đã thu", "...", "Tổng học phí đã thu", "#059669", "#DCFCE7", "Biểu đồ Học phí & Công nợ"),
                ("clipboard", "Công nợ phải thu", "...", "Số dư học phí chưa thu", "#DC2626", "#FEE2E2", "Biểu đồ Học phí & Công nợ"),
            ]
        if vt == "cskh":
            return [
                ("plus_circle", "Nhu cầu chờ tư vấn", "...", "Cần liên hệ phụ huynh", "#D97706", "#FEF3C7", "Danh sách nhu cầu"),
                ("clipboard", "Tổng nhu cầu học", "...", "Toàn bộ phiếu đã tiếp nhận", "#5B21B6", "#EDE9FE", "Danh sách nhu cầu"),
                ("check_circle", "Đăng ký chờ hoàn tất", "...", "Hồ sơ đang xử lý nhập học", "#0284C7", "#E0F2FE", "Xác nhận đăng ký"),
                ("users", "Hồ sơ phụ huynh", "...", "Khách hàng đang quản lý", "#059669", "#DCFCE7", "Hồ sơ phụ huynh & HV"),
            ]
        if vt == "dao_tao":
            return [
                ("graduation", "Lớp đang học / mở", "...", "Lớp đang vận hành", "#5B21B6", "#EDE9FE", "Lớp học"),
                ("users", "Tổng học viên", "...", "Học viên toàn trung tâm", "#0284C7", "#E0F2FE", "Học viên"),
                ("repeat", "Đề xuất nghỉ/bù chờ", "...", "Chờ phòng đào tạo duyệt", "#D97706", "#FEF3C7", "Yêu cầu nghỉ / dạy bù"),
                ("award", "Gia sư chính thức", "...", "Sẵn sàng nhận phân công", "#059669", "#DCFCE7", "Phân công gia sư"),
            ]
        if vt == "qlgs":
            return [
                ("user_plus", "Ứng viên chờ duyệt", "...", "Hồ sơ ứng tuyển / phỏng vấn", "#D97706", "#FEF3C7", "Ứng viên gia sư"),
                ("award", "Gia sư chính thức", "...", "Đủ điều kiện giảng dạy", "#059669", "#DCFCE7", "Hồ sơ gia sư"),
                ("users", "Tổng hồ sơ gia sư", "...", "Cơ sở dữ liệu gia sư", "#5B21B6", "#EDE9FE", "Hồ sơ gia sư"),
                ("bell", "Thông báo chưa đọc", "...", "Cập nhật hồ sơ & bổ sung", "#0284C7", "#E0F2FE", None),
            ]
        if vt == "ke_toan":
            return [
                ("clipboard", "Tổng hóa đơn học phí", "...", "Hóa đơn đã phát hành", "#5B21B6", "#EDE9FE", "Khoản phải thu & Phiếu thu"),
                ("activity", "Hóa đơn còn công nợ", "...", "Cần theo dõi & nhắc thu", "#D97706", "#FEF3C7", "Công nợ"),
                ("wallet", "Tổng công nợ phải thu", "...", "Số tiền chưa thu", "#DC2626", "#FEE2E2", "Công nợ"),
                ("chart", "Bảng lương gia sư", "...", "Kỳ tính thù lao ghi nhận", "#059669", "#DCFCE7", "Tổng hợp & Tính thù lao"),
            ]
        if vt == "gia_su":
            return [
                ("book", "Lớp đang phụ trách", "...", "Lớp được phân công", "#5B21B6", "#EDE9FE", "Lớp của tôi"),
                ("award", "Đề xuất chờ nhận lớp", "...", "Phòng đào tạo gửi mời dạy", "#D97706", "#FEF3C7", "Đề xuất nhận lớp"),
                ("wallet", "Tổng thù lao thực lĩnh", "...", "Theo các kỳ đã tổng hợp", "#059669", "#DCFCE7", "Thù lao"),
                ("bell", "Thông báo chưa đọc", "...", "Thông báo lớp & lịch dạy", "#0284C7", "#E0F2FE", "Thông báo"),
            ]
        if vt == "phu_huynh":
            return [
                ("book", "Lớp học của học viên", "...", "Lớp con đang theo học", "#5B21B6", "#EDE9FE", "Lớp học của học viên"),
                ("calendar", "Buổi trong TKB", "...", "Lịch học đã xếp", "#0284C7", "#E0F2FE", "Thời khóa biểu"),
                ("wallet", "Học phí còn phải đóng", "...", "Công nợ cần thanh toán", "#DC2626", "#FEE2E2", "Khoản phải đóng & Công nợ"),
                ("bell", "Thông báo chưa đọc", "...", "Nhận xét & nhắc lịch học", "#059669", "#DCFCE7", "Thông báo"),
            ]
        # hoc_vien
        return [
            ("book", "Lớp đang theo học", "...", "Các lớp bạn tham gia", "#5B21B6", "#EDE9FE", "Lớp học của tôi"),
            ("calendar", "Buổi trong TKB", "...", "Lịch học hàng tuần", "#0284C7", "#E0F2FE", "Thời khóa biểu"),
            ("award", "Bản ghi kết quả học", "...", "Điểm danh & đánh giá", "#059669", "#DCFCE7", "Kết quả học tập"),
            ("bell", "Thông báo chưa đọc", "...", "Thông báo từ trung tâm", "#D97706", "#FEF3C7", "Thông báo"),
        ]

    # =========================================================================
    # TẢI DỮ LIỆU THỰC TẾ QUA SOCKET THEO ĐÚNG PHÂN QUYỀN
    # =========================================================================
    def _goi_server(self, hanh_dong: str, du_lieu: dict | None = None):
        ph = self._ket_noi.gui_va_nhan(
            GT.tao_goi_yeu_cau(hanh_dong, du_lieu or {}, self._phien.phien_token)
        )
        if ph and ph.get("ma", 500) < 400:
            return ph.get("du_lieu")
        return None

    def tai_du_lieu(self):
        def _tac_vu():
            try:
                ket_qua = self._thu_thap_du_lieu_theo_vai_tro()
            except Exception as loi:
                ket_qua = {
                    "kpis": [("0", f"Lỗi tải: {loi}"), ("0", "-"), ("0", "-"), ("0", "-")],
                    "dong": [],
                    "thong_bao": [],
                }
            self._hang_doi.put(ket_qua)

        threading.Thread(target=_tac_vu, daemon=True).start()
        self._khung_cha.after(50, self._kiem_tra_du_lieu_tu_luong)

    def _kiem_tra_du_lieu_tu_luong(self):
        try:
            if not self._khung_cha.winfo_exists():
                return
            if not self._kpi_widgets or not self._kpi_widgets[0]["lbl_val"].winfo_exists():
                return
        except tk.TclError:
            return
        try:
            ket_qua = self._hang_doi.get_nowait()
        except queue.Empty:
            self._khung_cha.after(60, self._kiem_tra_du_lieu_tu_luong)
            return
        self._cap_nhat_giao_dien(ket_qua)

    def _thu_thap_du_lieu_theo_vai_tro(self) -> dict:
        vt = self._vai_tro
        ds_tb = self._goi_server(GT.HANH_DONG_LAY_THONG_BAO) or []
        so_chua_doc = sum(1 for tb in ds_tb if not tb.get("da_doc"))
        kpis = []
        dong_gan_day = []

        if vt == "admin":
            tks = self._goi_server(GT.HANH_DONG_LAY_DANH_SACH_TAI_KHOAN) or []
            vts = self._goi_server(GT.HANH_DONG_LAY_THONG_KE_VAI_TRO) or []
            logs = self._goi_server(GT.HANH_DONG_LAY_NHAT_KY_HE_THONG) or []
            hoat_dong = sum(1 for t in tks if t.get("trang_thai") == "hoat_dong")
            kpis = [
                (str(len(tks)), f"{hoat_dong} tài khoản đang hoạt động"),
                (str(hoat_dong), f"{max(0, len(tks) - hoat_dong)} tài khoản tạm khóa"),
                (str(len(vts)), "Nhóm quyền đang kích hoạt"),
                (str(len(logs)), "Bản ghi kiểm toán gần nhất"),
            ]
            for lg in logs[:5]:
                dong_gan_day.append((
                    f"#{lg.get('ma_log', '')} · {lg.get('hanh_dong') or 'SOCKET'}",
                    f"{lg.get('ma_tai_khoan') or 'Khách'} ({lg.get('dia_chi_ip', '')}) — {lg.get('noi_dung_thao_tac', '')}",
                    str(lg.get("ma_phan_hoi") or 200),
                    "#DCFCE7" if int(lg.get("ma_phan_hoi") or 200) < 400 else "#FEE2E2",
                    "#047857" if int(lg.get("ma_phan_hoi") or 200) < 400 else "#DC2626",
                ))

        elif vt == "giam_doc":
            dl = self._goi_server(GT.HANH_DONG_LAY_THONG_KE_DIEU_HANH) or {}
            tq = dl.get("tong_quan") or {}
            kpis = [
                (str(tq.get("tong_hv", 0)), "Học viên đang theo học"),
                (str(tq.get("tong_lop", 0)), f"{tq.get('tong_gs', 0)} gia sư chính thức"),
                (_dinh_dang_tien(tq.get("doanh_thu_da_thu", 0)), "Tổng học phí đã thu"),
                (_dinh_dang_tien(tq.get("cong_no_phai_thu", 0)), f"Quỹ lương GS: {_dinh_dang_tien(tq.get('quy_luong_gs', 0))}"),
            ]
            dong_gan_day = [
                ("Học viên đang học", f"Tổng số học viên đang theo học tại trung tâm", f"{tq.get('tong_hv', 0)} HV", "#EDE9FE", "#5B21B6"),
                ("Đội ngũ gia sư", "Gia sư chính thức sẵn sàng giảng dạy", f"{tq.get('tong_gs', 0)} GS", "#DCFCE7", "#047857"),
                ("Lớp học vận hành", "Các lớp đang học và đang mở", f"{tq.get('tong_lop', 0)} lớp", "#E0F2FE", "#0369A1"),
                ("Doanh thu đã thu", "Tổng số tiền học phí đã ghi nhận", _dinh_dang_tien(tq.get("doanh_thu_da_thu", 0)), "#DCFCE7", "#047857"),
                ("Công nợ cần thu", "Học phí chưa thanh toán hết", _dinh_dang_tien(tq.get("cong_no_phai_thu", 0)), "#FEF3C7", "#B45309"),
            ]

        elif vt == "cskh":
            ds_nc = self._goi_server(GT.HANH_DONG_LAY_DANH_SACH_NHU_CAU) or []
            ds_dk = self._goi_server(GT.HANH_DONG_LAY_DANH_SACH_DANG_KY) or []
            ds_ph = self._goi_server(GT.HANH_DONG_LAY_DANH_SACH_PHU_HUYNH) or []
            cho_tv = sum(1 for n in ds_nc if n.get("trang_thai") in ("moi_tiep_nhan", "dang_tu_van", "cho_phan_hoi"))
            dk_cho = sum(1 for d in ds_dk if d.get("trang_thai") not in ("hoan_tat", "da_huy"))
            kpis = [
                (str(cho_tv), "Phiếu mới hoặc đang tư vấn"),
                (str(len(ds_nc)), "Tổng nhu cầu đã tiếp nhận"),
                (str(dk_cho), f"Trong tổng {len(ds_dk)} hồ sơ đăng ký"),
                (str(len(ds_ph)), "Phụ huynh trong danh bạ"),
            ]
            ten_tt_nc = {
                "moi_tiep_nhan": ("Mới tiếp nhận", "#FEF3C7", "#B45309"),
                "dang_tu_van": ("Đang tư vấn", "#DBEAFE", "#1D4ED8"),
                "da_chot": ("Đã chốt", "#DCFCE7", "#047857"),
                "khong_thanh_cong": ("Không thành công", "#FEE2E2", "#DC2626"),
            }
            for nc in ds_nc[:5]:
                nhan_tt, bg_b, fg_b = ten_tt_nc.get(
                    nc.get("trang_thai"), (nc.get("ten_trang_thai") or nc.get("trang_thai") or "-", "#F1F5F9", "#475569")
                )
                dong_gan_day.append((
                    f"{nc.get('ma_nhu_cau', '')} · {nc.get('ten_hoc_vien_du_tuyen') or nc.get('ho_ten_phu_huynh', 'Khách')}",
                    f"PH: {nc.get('ho_ten_phu_huynh', '-')} ({nc.get('so_dien_thoai', '-')}) · {nc.get('ten_mon') or nc.get('ma_mon', '')} {nc.get('ma_khoi', '')}",
                    nhan_tt, bg_b, fg_b,
                ))

        elif vt == "dao_tao":
            ds_lop = self._goi_server(GT.HANH_DONG_LAY_DANH_SACH_LOP) or []
            ds_hv = self._goi_server(GT.HANH_DONG_LAY_DANH_SACH_HOC_VIEN) or []
            ds_nb = self._goi_server(GT.HANH_DONG_LAY_DE_XUAT_NGHI_BU) or []
            ds_gs = self._goi_server(GT.HANH_DONG_LAY_DANH_SACH_GIA_SU) or []
            lop_hd = sum(1 for l in ds_lop if l.get("trang_thai") in ("dang_hoc", "tuyen_sinh", "sap_khai_giang"))
            nb_cho = sum(1 for x in ds_nb if x.get("trang_thai_duyet") == "cho_duyet")
            gs_ok = sum(1 for g in ds_gs if g.get("trang_thai") == "chinh_thuc")
            kpis = [
                (str(lop_hd), f"Trên tổng {len(ds_lop)} lớp học"),
                (str(len(ds_hv)), "Học viên trong hệ thống"),
                (str(nb_cho), f"Trên tổng {len(ds_nb)} yêu cầu nghỉ/bù"),
                (str(gs_ok), "Gia sư đủ điều kiện nhận lớp"),
            ]
            for l in ds_lop[:5]:
                tt = l.get("ten_trang_thai") or l.get("trang_thai") or "-"
                dong_gan_day.append((
                    f"{l.get('ma_lop', '')} · {l.get('ten_lop', '')}",
                    f"{l.get('ten_mon', l.get('ma_mon', ''))} · {l.get('ma_khoi', '')} · GS: {l.get('ho_ten_gia_su') or 'Chưa phân công'}",
                    tt, "#EDE9FE", "#5B21B6",
                ))

        elif vt == "qlgs":
            ds_gs = self._goi_server(GT.HANH_DONG_LAY_DANH_SACH_GIA_SU) or []
            cho_duyet = sum(1 for g in ds_gs if g.get("trang_thai") in ("cho_duyet", "cho_phong_van", "ung_tuyen"))
            chinh_thuc = sum(1 for g in ds_gs if g.get("trang_thai") == "chinh_thuc")
            kpis = [
                (str(cho_duyet), "Ứng viên chờ xét duyệt / PV"),
                (str(chinh_thuc), "Gia sư chính thức đang hợp tác"),
                (str(len(ds_gs)), "Tổng hồ sơ gia sư"),
                (str(so_chua_doc), "Thông báo hồ sơ cần xem"),
            ]
            for g in ds_gs[:5]:
                tt = g.get("trang_thai") or "-"
                la_cho = tt in ("cho_duyet", "cho_phong_van", "ung_tuyen")
                dong_gan_day.append((
                    f"{g.get('ma_gia_su', '')} · {g.get('ho_ten_gia_su', '')}",
                    f"{g.get('trinh_do', '')} · {g.get('chuyen_nganh') or '-'} · SĐT: {g.get('so_dien_thoai', '-')}",
                    g.get("ten_trang_thai") or tt,
                    "#FEF3C7" if la_cho else "#DCFCE7",
                    "#B45309" if la_cho else "#047857",
                ))

        elif vt == "ke_toan":
            ds_hd = self._goi_server(GT.HANH_DONG_LAY_DANH_SACH_HOA_DON) or []
            ds_bl = self._goi_server(GT.HANH_DONG_LAY_BANG_LUONG) or []
            hd_no = [h for h in ds_hd if float(h.get("so_tien_con_no") or 0) > 0]
            tong_no = sum(float(h.get("so_tien_con_no") or 0) for h in ds_hd)
            kpis = [
                (str(len(ds_hd)), "Hóa đơn học phí đã tạo"),
                (str(len(hd_no)), "Hóa đơn còn dư nợ"),
                (_dinh_dang_tien(tong_no), "Tổng học phí cần thu"),
                (str(len(ds_bl)), "Bảng lương gia sư ghi nhận"),
            ]
            for h in (hd_no or ds_hd)[:5]:
                con_no = float(h.get("so_tien_con_no") or 0)
                dong_gan_day.append((
                    f"{h.get('ma_hoa_don', '')} · {h.get('ho_ten_hoc_vien') or h.get('ho_ten_phu_huynh') or 'Học viên'}",
                    f"Tổng: {_dinh_dang_tien(h.get('tong_tien_hoc_phi'))} · Đã đóng: {_dinh_dang_tien(h.get('so_tien_da_dong'))}",
                    f"Nợ {_dinh_dang_tien(con_no)}" if con_no > 0 else "Đã thu đủ",
                    "#FEE2E2" if con_no > 0 else "#DCFCE7",
                    "#DC2626" if con_no > 0 else "#047857",
                ))

        elif vt == "gia_su":
            ho_so = self._goi_server(GT.HANH_DONG_LAY_HO_SO_CA_NHAN_GS) or {}
            ma_gs = ho_so.get("ma_gia_su")
            ds_pc = self._goi_server(GT.HANH_DONG_LAY_PHAN_CONG_GIA_SU) or []
            ds_tl = self._goi_server(GT.HANH_DONG_LAY_THU_LAO_CA_NHAN) or []
            cua_toi = [p for p in ds_pc if not ma_gs or p.get("ma_gia_su") == ma_gs]
            dang_day = [p for p in cua_toi if p.get("trang_thai") in ("da_nhan", "dang_day", "chap_nhan")]
            cho_xn = [p for p in cua_toi if p.get("trang_thai") in ("cho_xac_nhan", "de_xuat")]
            tong_tl = sum(float(t.get("thuc_linh") or 0) for t in ds_tl)
            kpis = [
                (str(len(dang_day)), f"Trên tổng {len(cua_toi)} lượt phân công"),
                (str(len(cho_xn)), "Lớp mời dạy chờ bạn phản hồi"),
                (_dinh_dang_tien(tong_tl), f"Qua {len(ds_tl)} kỳ thù lao"),
                (str(so_chua_doc), "Thông báo chưa đọc"),
            ]
            for p in cua_toi[:5]:
                tt = p.get("trang_thai") or ""
                dong_gan_day.append((
                    f"{p.get('ma_lop', '')} · {p.get('ten_lop', 'Lớp phân công')}",
                    f"Mức thù lao: {_dinh_dang_tien(p.get('muc_thu_lao_thoa_thuan'))}/buổi · Ngày giao: {p.get('ngay_phan_cong') or '-'}",
                    p.get("ten_trang_thai") or tt or "Đã phân công",
                    "#FEF3C7" if tt in ("cho_xac_nhan", "de_xuat") else "#DCFCE7",
                    "#B45309" if tt in ("cho_xac_nhan", "de_xuat") else "#047857",
                ))

        elif vt == "phu_huynh":
            ds_lop = self._goi_server(GT.HANH_DONG_LAY_LOP_CUA_HV) or []
            ds_tkb = self._goi_server(GT.HANH_DONG_LAY_THOI_KHOA_BIEU_HV) or []
            hp = self._goi_server(GT.HANH_DONG_LAY_HOC_PHI_PH) or {}
            ds_hd = hp.get("hoa_don") or []
            tong_no = sum(float(h.get("so_tien_con_no") or 0) for h in ds_hd)
            kpis = [
                (str(len(ds_lop)), "Lớp học viên đang tham gia"),
                (str(len(ds_tkb)), "Buổi học trong thời khóa biểu"),
                (_dinh_dang_tien(tong_no), f"{sum(1 for h in ds_hd if float(h.get('so_tien_con_no') or 0) > 0)} hóa đơn chưa hoàn tất"),
                (str(so_chua_doc), "Thông báo từ trung tâm"),
            ]
            for l in ds_lop[:3]:
                dong_gan_day.append((
                    f"{l.get('ma_lop', '')} · {l.get('ten_lop', '')}",
                    f"Học viên: {l.get('ho_ten_hoc_vien', '-')} · Gia sư: {l.get('ho_ten_gia_su') or 'Đang sắp xếp'}",
                    l.get("ten_trang_thai") or "Đang học",
                    "#EDE9FE", "#5B21B6",
                ))
            for h in ds_hd[:2]:
                no = float(h.get("so_tien_con_no") or 0)
                dong_gan_day.append((
                    f"Hóa đơn {h.get('ma_hoa_don', '')} · {h.get('ho_ten_hoc_vien', '')}",
                    f"Tổng: {_dinh_dang_tien(h.get('tong_tien_hoc_phi'))} · Hạn đóng: {h.get('han_dong_tien') or '-'}",
                    f"Còn {_dinh_dang_tien(no)}" if no > 0 else "Đã đóng đủ",
                    "#FEE2E2" if no > 0 else "#DCFCE7",
                    "#DC2626" if no > 0 else "#047857",
                ))

        else:  # hoc_vien
            ds_lop = self._goi_server(GT.HANH_DONG_LAY_LOP_CUA_HV) or []
            ds_tkb = self._goi_server(GT.HANH_DONG_LAY_THOI_KHOA_BIEU_HV) or []
            ds_kq = self._goi_server(GT.HANH_DONG_LAY_KET_QUA_HOC_TAP_HV) or []
            kpis = [
                (str(len(ds_lop)), "Lớp bạn đang tham gia"),
                (str(len(ds_tkb)), "Buổi học trong thời khóa biểu"),
                (str(len(ds_kq)), "Lượt điểm danh & nhận xét"),
                (str(so_chua_doc), "Thông báo mới"),
            ]
            for l in ds_lop[:5]:
                dong_gan_day.append((
                    f"{l.get('ma_lop', '')} · {l.get('ten_lop', '')}",
                    f"Môn: {l.get('ten_mon', l.get('ma_mon', ''))} · Gia sư: {l.get('ho_ten_gia_su') or 'Đang sắp xếp'}",
                    l.get("ten_trang_thai") or "Đang học",
                    "#EDE9FE", "#5B21B6",
                ))

        return {"kpis": kpis, "dong": dong_gan_day, "thong_bao": ds_tb[:3]}

    def _cap_nhat_giao_dien(self, du_lieu: dict):
        try:
            if not self._khung_cha.winfo_exists():
                return
            if not self._kpi_widgets or not self._kpi_widgets[0]["lbl_val"].winfo_exists():
                return
        except tk.TclError:
            return

        for wg, kpi in zip(self._kpi_widgets, du_lieu.get("kpis") or []):
            val, sub = kpi
            wg["lbl_val"].config(text=val)
            wg["lbl_sub"].config(text=sub)

        self._ve_danh_sach(self._khung_ds_gan_day, du_lieu.get("dong") or [], "Chưa có dữ liệu phát sinh.")
        self._ve_thong_bao_gan_day(du_lieu.get("thong_bao") or [])

    def _hien_thi_dong_cho(self, cha: tk.Frame, thong_diep: str):
        for w in cha.winfo_children():
            w.destroy()
        tk.Label(
            cha, text=thong_diep, font=(GD.FONT_CHINH, 9),
            fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, pady=18,
        ).pack(anchor=tk.W)

    def _ve_danh_sach(self, cha: tk.Frame, ds_dong: list[tuple], thong_bao_trong: str):
        for w in cha.winfo_children():
            w.destroy()
        if not ds_dong:
            self._hien_thi_dong_cho(cha, thong_bao_trong)
            return

        for idx, (tieu_de, mo_ta, nhan_tt, bg_b, fg_b) in enumerate(ds_dong):
            hang = tk.Frame(cha, bg=_BG_PHU if idx % 2 == 0 else "#FFFFFF", padx=12, pady=9)
            hang.pack(fill=tk.X, pady=(0, 6))

            ben_trai = tk.Frame(hang, bg=hang.cget("bg"))
            ben_trai.pack(side=tk.LEFT, fill=tk.X, expand=True)
            tk.Label(
                ben_trai, text=tieu_de, font=(GD.FONT_CHINH, 9, "bold"),
                fg=_CHU_INDIGO, bg=hang.cget("bg"), anchor=tk.W,
            ).pack(anchor=tk.W)
            tk.Label(
                ben_trai, text=mo_ta, font=(GD.FONT_CHINH, 8),
                fg=GD.MAU_CHU_PHU, bg=hang.cget("bg"), anchor=tk.W,
                wraplength=470, justify=tk.LEFT,
            ).pack(anchor=tk.W, pady=(2, 0))

            tk.Label(
                hang, text=f"  {nhan_tt}  ", font=(GD.FONT_CHINH, 8, "bold"),
                fg=fg_b, bg=bg_b, pady=3,
            ).pack(side=tk.RIGHT, padx=(10, 0))

    def _ve_thong_bao_gan_day(self, ds_tb: list[dict]):
        cha = self._khung_tb_gan_day
        for w in cha.winfo_children():
            w.destroy()
        if not ds_tb:
            self._hien_thi_dong_cho(cha, "Không có thông báo mới.")
            return

        for tb in ds_tb:
            chua_doc = not tb.get("da_doc")
            bg_o = "#FEF2F2" if chua_doc else _BG_PHU
            o = tk.Frame(cha, bg=bg_o, padx=10, pady=8, cursor="hand2" if self._mo_thong_bao else "")
            o.pack(fill=tk.X, pady=(0, 6))

            top = tk.Frame(o, bg=bg_o)
            top.pack(fill=tk.X)
            tk.Label(
                top,
                text=("● MỚI  " if chua_doc else "") + (tb.get("tieu_de") or "Thông báo"),
                font=(GD.FONT_CHINH, 9, "bold"),
                fg="#DC2626" if chua_doc else _CHU_INDIGO,
                bg=bg_o, anchor=tk.W,
            ).pack(side=tk.LEFT, fill=tk.X, expand=True)

            noi_dung = str(tb.get("noi_dung") or "")
            if len(noi_dung) > 95:
                noi_dung = noi_dung[:92] + "..."
            lbl_nd = tk.Label(
                o, text=noi_dung, font=(GD.FONT_CHINH, 8),
                fg=GD.MAU_CHU_PHU, bg=bg_o, anchor=tk.W, wraplength=340, justify=tk.LEFT,
            )
            lbl_nd.pack(anchor=tk.W, pady=(2, 0))

            if callable(self._mo_thong_bao):
                for wg in (o, top, lbl_nd):
                    wg.bind("<Button-1>", lambda _e: self._mo_thong_bao())
