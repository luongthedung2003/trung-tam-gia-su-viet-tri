# =============================================================================
# CLIENT VIEW: CỔNG THÔNG TIN TRUNG TÂM - MAN_HINH_CONG_TRUNG_TAM.PY
# Mô tả: Giao diện công khai về Trung tâm Gia Sư Việt Trì:
#   - Tab 1: Giới thiệu Trung tâm, Bảng học phí theo Khối & Lớp học đang Tuyển sinh
#            (hỗ trợ lọc + nút "Đăng ký học" trực tiếp trên từng hàng lớp)
#   - Tab 2: Phụ huynh Gửi nhu cầu học trực tuyến (tạo/tái dùng PH + Nhu cầu + TB CSKH)
#   - Tab 3: Tuyển dụng Gia sư & Nộp hồ sơ ứng tuyển (đính kèm CV/Bằng cấp + TB QLGS)
#   - Tab 4: Tra cứu Hồ sơ & Lịch Hẹn
# Hỗ trợ chạy trước đăng nhập (từ ManHinhDangNhap) hoặc nhúng cho Phụ huynh nội bộ.
# =============================================================================

import base64
import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog, font as tkfont, messagebox, ttk
from PIL import Image, ImageDraw, ImageTk

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.cong_thong_tin_controller import CongThongTinController
from client.models.phien_dang_nhap import PhienDangNhap
from client.utils import giao_dien as GD
from client.utils.bang_hanh_dong import BangCoHanhDong
from client.utils.bieu_tuong import _ve_icon_pil, lay_icon

_BG_NEN = "#EEF0FA"
_BG_CARD = "#FFFFFF"
_BG_PHU = "#F8F7FF"
_VIEN_NHAT = "#E4E2F5"
_TIM_DAM = "#4C1D95"
_TIM_HOVER = "#3B0764"
_CHU_INDIGO = "#1E1B4B"
_TIM_CHON = "#5B21B6"
_PLACEHOLDER_TIM = "Tìm mã lớp, tên lớp..."


def _dinh_dang_tien(gia_tri) -> str:
    try:
        return f"{int(round(float(gia_tri or 0))):,}đ"
    except (TypeError, ValueError):
        return "0đ"


def _hex_sang_rgb(mau_hex: str) -> tuple[int, int, int]:
    h = mau_hex.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _tao_anh_nut_pill(
    rong: int,
    cao: int,
    ban_kinh: int,
    mau_nen_ngoai: str,
    mau_ruot: str,
    icon_pil: Image.Image | None = None,
    icon_x: int = 12,
    mau_vien: str | None = None,
) -> ImageTk.PhotoImage:
    """Tạo nền nút bo góc khử răng cưa 4x (hỗ trợ gắn icon sắc nét)."""
    scale = 4
    w, h, r = rong * scale, cao * scale, ban_kinh * scale
    anh = Image.new("RGBA", (w, h), _hex_sang_rgb(mau_nen_ngoai) + (255,))
    draw = ImageDraw.Draw(anh)
    if mau_vien:
        draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=_hex_sang_rgb(mau_vien) + (255,))
        pad = scale
        draw.rounded_rectangle(
            (pad, pad, w - 1 - pad, h - 1 - pad),
            radius=max(2, r - pad),
            fill=_hex_sang_rgb(mau_ruot) + (255,),
        )
    else:
        draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=_hex_sang_rgb(mau_ruot) + (255,))

    anh = anh.resize((rong, cao), Image.Resampling.LANCZOS)
    if icon_pil is not None:
        anh.paste(icon_pil, (max(8, icon_x), (cao - icon_pil.height) // 2), icon_pil)
    return ImageTk.PhotoImage(anh)


class _BoChuyenTab:
    """Thanh Tab Pill hiện đại thay thế ttk.Notebook xám cũ, giữ nguyên API select()/tabs()."""

    def __init__(self, khung_thanh: tk.Frame, khung_noi_dung: tk.Frame, bg_thanh: str = _BG_CARD):
        self._khung_thanh = khung_thanh
        self._khung_noi_dung = khung_noi_dung
        self._bg_thanh = bg_thanh
        self._frames: list[tk.Frame] = []
        self._buttons: list[tk.Button] = []
        self._tab_styles: list[dict] = []
        self._anh_refs: list = []
        self._idx_hien_tai = -1

    def add(self, frame: tk.Frame, text: str, icon_name: str = ""):
        idx = len(self._frames)
        nhan = text.strip()
        fnt = tkfont.Font(family=GD.FONT_CHINH, size=9, weight="bold")
        chu_hien = f"     {nhan}" if icon_name else nhan
        tw = fnt.measure(chu_hien)
        rong = max(185, tw + 34)
        cao = 36

        ico_active = _ve_icon_pil(icon_name, 14, "#FFFFFF") if icon_name else None
        ico_norm = _ve_icon_pil(icon_name, 14, _TIM_CHON) if icon_name else None
        icon_x = (rong - tw) // 2 - 2

        img_active = _tao_anh_nut_pill(rong, cao, 10, self._bg_thanh, _TIM_DAM, icon_pil=ico_active, icon_x=icon_x)
        img_norm = _tao_anh_nut_pill(rong, cao, 10, self._bg_thanh, _BG_CARD, icon_pil=ico_norm, icon_x=icon_x)
        img_hover = _tao_anh_nut_pill(rong, cao, 10, self._bg_thanh, "#F5F3FF", icon_pil=ico_norm, icon_x=icon_x)
        self._anh_refs.extend([img_active, img_norm, img_hover])

        btn = tk.Button(
            self._khung_thanh,
            text=chu_hien,
            image=img_norm,
            compound=tk.CENTER,
            font=(GD.FONT_CHINH, 9, "bold"),
            fg="#475569",
            activeforeground=_TIM_DAM,
            bg=self._bg_thanh,
            activebackground=self._bg_thanh,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0,
            cursor="hand2",
            command=lambda i=idx: self.select(i),
        )
        btn.pack(side=tk.LEFT, padx=(0, 6))
        btn.bind("<Enter>", lambda _e, i=idx: self._on_hover(i, True))
        btn.bind("<Leave>", lambda _e, i=idx: self._on_hover(i, False))

        self._frames.append(frame)
        self._buttons.append(btn)
        self._tab_styles.append({"active": img_active, "norm": img_norm, "hover": img_hover})

        if self._idx_hien_tai == -1:
            self.select(0)

    def _on_hover(self, idx: int, vao: bool):
        if idx == self._idx_hien_tai:
            return
        st = self._tab_styles[idx]
        self._buttons[idx].config(
            image=st["hover"] if vao else st["norm"],
            fg=_TIM_DAM if vao else "#475569",
        )

    def tabs(self) -> list[tk.Frame]:
        return list(self._frames)

    def select(self, tab_or_index):
        if isinstance(tab_or_index, int):
            idx = tab_or_index
        elif tab_or_index in self._frames:
            idx = self._frames.index(tab_or_index)
        else:
            return
        if not (0 <= idx < len(self._frames)):
            return

        for f in self._frames:
            f.pack_forget()
        khung_moi = self._frames[idx]
        khung_moi.pack(fill=tk.BOTH, expand=True)
        self._idx_hien_tai = idx
        khung_moi.update_idletasks()
        for con in khung_moi.winfo_children():
            if hasattr(con, "cuon_ve_dau"):
                con._trang_thai_cu = None
                con._cap_nhat_khung()
                con.cuon_ve_dau()

        for i, btn in enumerate(self._buttons):
            st = self._tab_styles[i]
            if i == idx:
                btn.config(image=st["active"], fg="#FFFFFF", activeforeground="#FFFFFF")
            else:
                btn.config(image=st["norm"], fg="#475569", activeforeground=_TIM_DAM)


class ManHinhCongTrungTam:
    """Cổng thông tin Trung tâm — Tuyển sinh, Gửi nhu cầu học & Ứng tuyển gia sư."""

    HINH_THUC_HOC = [
        ("tai_trung_tam", "Tại Trung Tâm (Lớp nhóm)"),
        ("1_kem_1", "1 Kèm 1 (Tại nhà / Trung tâm)"),
        ("online", "Học Online"),
    ]
    TRINH_DO_GS = [
        ("sinh_vien", "Sinh viên Sư phạm / Top ĐH"),
        ("cu_nhan_su_pham", "Cử nhân Sư phạm / Đại học"),
        ("thac_si", "Thạc sĩ / Nghiên cứu sinh"),
        ("giao_vien_truong", "Giáo viên đứng lớp"),
    ]
    LOAI_MINH_CHUNG = [
        ("bang_cap", "CV / Bằng tốt nghiệp"),
        ("chung_chi_chuyen_mon", "Chứng chỉ chuyên môn / IELTS"),
        ("cccd", "Căn cước công dân"),
        ("bo_sung_ho_so", "Hồ sơ khác"),
    ]

    def __init__(
        self,
        khung_cha,
        ket_noi,
        ham_quay_lai_dn: callable = None,
        tab_mac_dinh: int = 0,
        che_do_noi_bo: bool = False,
    ):
        self._khung_cha = khung_cha
        self._ket_noi = ket_noi
        self._controller = CongThongTinController(ket_noi)
        self._ham_quay_lai_dn = ham_quay_lai_dn
        self._tab_mac_dinh = tab_mac_dinh
        self._che_do_noi_bo = che_do_noi_bo

        self._du_lieu_tt = {}
        self._ds_mon = []
        self._ds_khoi = []
        self._ds_lop = []
        self._ds_lop_hien_thi = []
        self._lop_quan_tam = None
        self._tep_cv_duoc_chon = None  # {"ten_tep": str, "b64": str, "size": int}
        self._anh_refs: list = []
        self._tim_dang_placeholder = True

        self._xay_dung_giao_dien()
        self.tai_du_lieu()

    def _tao_nut_bo_goc(
        self,
        cha: tk.Widget,
        text: str,
        command: callable,
        mau_nen: str,
        mau_chu: str,
        mau_hover: str | None = None,
        bg_cha: str = _BG_CARD,
        icon_name: str = "",
        rong: int | None = None,
        cao: int = 36,
        font_size: int = 9,
        mau_vien: str | None = None,
    ) -> tk.Button:
        """Tạo nút bo góc mượt (có icon căn giữa) đồng bộ giao diện đăng nhập."""
        fnt = tkfont.Font(family=GD.FONT_CHINH, size=font_size, weight="bold")
        chu_hien = f"     {text}" if icon_name else text
        tw = fnt.measure(chu_hien)
        w = rong or (tw + 34)
        mh = mau_hover or GD._dieu_chinh_mau_hex(mau_nen, 0.92)
        ico = _ve_icon_pil(icon_name, 14, mau_chu) if icon_name else None
        ix = (w - tw) // 2 - 2

        img_n = _tao_anh_nut_pill(w, cao, 9, bg_cha, mau_nen, icon_pil=ico, icon_x=ix, mau_vien=mau_vien)
        img_h = _tao_anh_nut_pill(w, cao, 9, bg_cha, mh, icon_pil=ico, icon_x=ix, mau_vien=mau_vien)
        self._anh_refs.extend([img_n, img_h])

        btn = tk.Button(
            cha,
            text=chu_hien,
            image=img_n,
            compound=tk.CENTER,
            font=(GD.FONT_CHINH, font_size, "bold"),
            fg=mau_chu,
            activeforeground=mau_chu,
            bg=bg_cha,
            activebackground=bg_cha,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0,
            cursor="hand2",
            command=command,
        )
        btn.bind("<Enter>", lambda _e: btn.config(image=img_h))
        btn.bind("<Leave>", lambda _e: btn.config(image=img_n))
        return btn

    def _xay_dung_giao_dien(self):
        if isinstance(self._khung_cha, tk.Tk):
            self._khung_cha.title("Cổng Thông Tin Tuyển Sinh & Tuyển Dụng — Trung Tâm Gia Sư Việt Trì")
            self._khung_cha.configure(bg=_BG_NEN)
        else:
            for w in self._khung_cha.winfo_children():
                if getattr(w, "_la_cong_tt", False):
                    w.destroy()

        self._khung_chinh = tk.Frame(self._khung_cha, bg=_BG_NEN)
        self._khung_chinh._la_cong_tt = True
        self._khung_chinh.pack(fill=tk.BOTH, expand=True)

        # ── 1. HEADER BAR HIỆN ĐẠI ──
        if not self._che_do_noi_bo:
            header = tk.Frame(self._khung_chinh, bg=_TIM_DAM, height=68)
            header.pack(fill=tk.X)
            header.pack_propagate(False)

            trai = tk.Frame(header, bg=_TIM_DAM)
            trai.pack(side=tk.LEFT, padx=24, pady=10)

            ico_brand = lay_icon("graduation", size=20, mau="#FFFFFF")
            self._anh_refs.append(ico_brand)
            khung_logo = tk.Frame(trai, bg="#6D28D9", padx=10, pady=8)
            khung_logo.pack(side=tk.LEFT, padx=(0, 12))
            tk.Label(khung_logo, image=ico_brand, bg="#6D28D9").pack()

            chu_hdr = tk.Frame(trai, bg=_TIM_DAM)
            chu_hdr.pack(side=tk.LEFT)
            tk.Label(
                chu_hdr,
                text="TRUNG TÂM GIA SƯ VIỆT TRÌ — CỔNG TUYỂN SINH & TUYỂN DỤNG",
                font=(GD.FONT_CHINH, 13, "bold"),
                fg="#FFFFFF",
                bg=_TIM_DAM,
            ).pack(anchor=tk.W)
            tk.Label(
                chu_hdr,
                text="Xem lớp mở tuyển sinh · Gửi nhu cầu học trực tuyến · Nộp hồ sơ ứng tuyển gia sư",
                font=(GD.FONT_CHINH, 9),
                fg="#DDD6FE",
                bg=_TIM_DAM,
            ).pack(anchor=tk.W)

            phai = tk.Frame(header, bg=_TIM_DAM)
            phai.pack(side=tk.RIGHT, padx=24)
            self._tao_nut_bo_goc(
                phai,
                text="Làm mới",
                icon_name="refresh",
                command=self.tai_du_lieu,
                mau_nen="#6D28D9",
                mau_hover="#7C3AED",
                mau_chu="#FFFFFF",
                bg_cha=_TIM_DAM,
                cao=36,
            ).pack(side=tk.LEFT, padx=(0, 10))

            if self._ham_quay_lai_dn:
                self._tao_nut_bo_goc(
                    phai,
                    text="Đăng nhập hệ thống",
                    icon_name="lock",
                    command=lambda: self._quay_lai_dang_nhap(""),
                    mau_nen="#FFFFFF",
                    mau_hover="#F5F3FF",
                    mau_chu=_TIM_DAM,
                    bg_cha=_TIM_DAM,
                    cao=36,
                ).pack(side=tk.LEFT)

        noi_dung = tk.Frame(
            self._khung_chinh,
            bg=_BG_NEN,
            padx=22 if not self._che_do_noi_bo else 0,
            pady=14 if not self._che_do_noi_bo else 0,
        )
        noi_dung.pack(fill=tk.BOTH, expand=True)

        # ── 2. HERO CARD + 4 THẺ CHỈ SỐ SẠCH SẼ ──
        hero_wrap = tk.Frame(
            noi_dung, bg=_BG_CARD, highlightbackground=_VIEN_NHAT, highlightthickness=1
        )
        hero_wrap.pack(fill=tk.X, pady=(0, 12))
        tk.Frame(hero_wrap, bg=_TIM_CHON, width=5).pack(side=tk.LEFT, fill=tk.Y)

        hero = tk.Frame(hero_wrap, bg=_BG_CARD, padx=20, pady=13)
        hero.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        hero_trai = tk.Frame(hero, bg=_BG_CARD)
        hero_trai.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        hang_ten = tk.Frame(hero_trai, bg=_BG_CARD)
        hang_ten.pack(anchor=tk.W)
        self.lbl_ten_tt = tk.Label(
            hang_ten,
            text="Trung Tâm Gia Sư Việt Trì",
            font=(GD.FONT_CHINH, 15, "bold"),
            fg=_CHU_INDIGO,
            bg=_BG_CARD,
        )
        self.lbl_ten_tt.pack(side=tk.LEFT)
        tk.Label(
            hang_ten,
            text="  CỔNG THÔNG TIN TRỰC TUYẾN  ",
            font=(GD.FONT_CHINH, 8, "bold"),
            fg=_TIM_CHON,
            bg="#F3E8FF",
            pady=2,
        ).pack(side=tk.LEFT, padx=(10, 0))

        self.lbl_khau_hieu = tk.Label(
            hero_trai,
            text="Đang tải thông tin trung tâm...",
            font=(GD.FONT_CHINH, 9),
            fg=GD.MAU_CHU_PHU,
            bg=_BG_CARD,
            wraplength=650,
            justify=tk.LEFT,
        )
        self.lbl_khau_hieu.pack(anchor=tk.W, pady=(3, 5))

        self.lbl_lien_he = tk.Label(
            hero_trai,
            text="",
            font=(GD.FONT_CHINH, 9, "bold"),
            fg="#334155",
            bg=_BG_CARD,
        )
        self.lbl_lien_he.pack(anchor=tk.W)

        hero_phai = tk.Frame(hero, bg=_BG_CARD)
        hero_phai.pack(side=tk.RIGHT, padx=(16, 0))
        self._o_thong_ke = {}
        for idx, (k, nhan, bg_stat, vien_stat, fg_stat) in enumerate([
            ("so_lop_tuyen_sinh", "Lớp đang mở", "#F5F3FF", "#7C3AED", _TIM_DAM),
            ("so_mon", "Môn học", "#EFF6FF", "#0284C7", "#0369A1"),
            ("so_gia_su", "Gia sư", "#ECFDF5", "#059669", "#047857"),
            ("so_hoc_vien", "Học viên", "#FFFBEB", "#D97706", "#B45309"),
        ]):
            the = tk.Frame(hero_phai, bg=bg_stat, width=102, height=66)
            the.grid(row=0, column=idx, padx=(8 if idx else 0, 0))
            the.pack_propagate(False)
            tk.Frame(the, bg=vien_stat, height=3).pack(fill=tk.X)
            so = tk.Label(the, text="...", font=(GD.FONT_CHINH, 16, "bold"), fg=fg_stat, bg=bg_stat)
            so.pack(pady=(5, 0))
            tk.Label(the, text=nhan, font=(GD.FONT_CHINH, 8, "bold"), fg="#475569", bg=bg_stat).pack()
            self._o_thong_ke[k] = so

        # ── 3. THANH PILL TAB HIỆN ĐẠI ──
        thanh_tab_wrap = tk.Frame(
            noi_dung, bg=_BG_CARD, padx=10, pady=7,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        thanh_tab_wrap.pack(fill=tk.X, pady=(0, 10))

        khung_noi_dung_tab = tk.Frame(noi_dung, bg=_BG_NEN)
        khung_noi_dung_tab.pack(fill=tk.BOTH, expand=True)

        self.notebook = _BoChuyenTab(thanh_tab_wrap, khung_noi_dung_tab, bg_thanh=_BG_CARD)

        self.tab_tuyen_sinh = tk.Frame(khung_noi_dung_tab, bg=_BG_NEN)
        self.tab_gui_nhu_cau = tk.Frame(khung_noi_dung_tab, bg=_BG_NEN)
        self.tab_ung_tuyen = tk.Frame(khung_noi_dung_tab, bg=_BG_NEN)
        self.tab_tra_cuu = tk.Frame(khung_noi_dung_tab, bg=_BG_NEN)

        self.notebook.add(self.tab_tuyen_sinh, text="Giới thiệu & Lớp Tuyển Sinh", icon_name="graduation")
        self.notebook.add(self.tab_gui_nhu_cau, text="Phụ huynh Gửi Nhu Cầu Học", icon_name="send")
        if not self._che_do_noi_bo:
            self.notebook.add(self.tab_ung_tuyen, text="Tuyển Dụng & Ứng Tuyển Gia Sư", icon_name="user_plus")
        self.notebook.add(self.tab_tra_cuu, text="Tra cứu Hồ sơ & Lịch Hẹn", icon_name="search")

        self._xay_dung_tab_tuyen_sinh()
        self._xay_dung_tab_gui_nhu_cau()
        if not self._che_do_noi_bo:
            self._xay_dung_tab_ung_tuyen()
        self._xay_dung_tab_tra_cuu()

        if 0 <= self._tab_mac_dinh < len(self.notebook.tabs()):
            self.notebook.select(self._tab_mac_dinh)

    # =========================================================================
    # TAB 1: GIỚI THIỆU, BẢNG HỌC PHÍ & DANH SÁCH LỚP TUYỂN SINH
    # =========================================================================
    def _xay_dung_tab_tuyen_sinh(self):
        self._cuon_ts = GD.tao_khung_cuon(self.tab_tuyen_sinh, bg=_BG_NEN, padx=2, pady=2)
        self._cuon_ts.pack(fill=tk.BOTH, expand=True)
        nd_ts = self._cuon_ts.noi_dung

        khung_tren = tk.Frame(nd_ts, bg=_BG_NEN)
        khung_tren.pack(fill=tk.X, pady=(0, 10))
        khung_tren.grid_columnconfigure(0, weight=11, uniform="tt_top")
        khung_tren.grid_columnconfigure(1, weight=9, uniform="tt_top")

        # Card trái: Bảng học phí theo khối
        card_hp = tk.Frame(
            khung_tren, bg=_BG_CARD, padx=16, pady=12,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        card_hp.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        hang_td = tk.Frame(card_hp, bg=_BG_CARD)
        hang_td.pack(fill=tk.X, pady=(0, 8))
        tk.Label(
            hang_td,
            text="Khối lớp & Học phí chuẩn/buổi",
            font=(GD.FONT_CHINH, 11, "bold"),
            fg=_CHU_INDIGO,
            bg=_BG_CARD,
        ).pack(side=tk.LEFT)
        self._tao_nut_bo_goc(
            hang_td,
            text="Gửi nhu cầu học riêng",
            icon_name="plus_circle",
            command=lambda: self._chuyen_sang_gui_nhu_cau(None),
            mau_nen=GD.MAU_XANH_LA,
            mau_hover="#047857",
            mau_chu="#FFFFFF",
            bg_cha=_BG_CARD,
            cao=32,
            font_size=8,
        ).pack(side=tk.RIGHT)

        self.tree_khoi = ttk.Treeview(
            card_hp, columns=("ma_khoi", "ten_khoi", "cap_hoc", "don_gia"),
            show="headings", height=4,
        )
        for col, text, w, anc in [
            ("ma_khoi", "Mã khối", 85, tk.CENTER),
            ("ten_khoi", "Khối / Cấp độ", 215, tk.W),
            ("cap_hoc", "Bậc học", 95, tk.CENTER),
            ("don_gia", "Học phí / buổi", 120, tk.E),
        ]:
            self.tree_khoi.heading(col, text=text)
            self.tree_khoi.column(col, width=w, anchor=anc)
        self.tree_khoi.pack(fill=tk.BOTH, expand=True)

        # Card phải: Môn đào tạo & Phương thức học (Chip môn học hiện đại)
        card_mon = tk.Frame(
            khung_tren, bg=_BG_CARD, padx=16, pady=12,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        card_mon.grid(row=0, column=1, sticky="nsew")

        tk.Label(
            card_mon,
            text="Môn đào tạo & Phương thức học",
            font=(GD.FONT_CHINH, 11, "bold"),
            fg=_CHU_INDIGO,
            bg=_BG_CARD,
        ).pack(anchor=tk.W, pady=(0, 6))

        self.lbl_mo_ta_ts = tk.Label(
            card_mon,
            text="Đang tải chương trình đào tạo...",
            font=(GD.FONT_CHINH, 9),
            fg="#475569",
            bg=_BG_CARD,
            wraplength=470,
            justify=tk.LEFT,
        )
        self.lbl_mo_ta_ts.pack(anchor=tk.W, pady=(0, 10))

        khung_chip_wrap = tk.Frame(
            card_mon, bg=_BG_PHU, padx=12, pady=10,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        khung_chip_wrap.pack(fill=tk.BOTH, expand=True)
        tk.Label(
            khung_chip_wrap,
            text="CÁC MÔN ĐANG GIẢNG DẠY",
            font=(GD.FONT_CHINH, 8, "bold"),
            fg=_TIM_CHON,
            bg=_BG_PHU,
        ).pack(anchor=tk.W, pady=(0, 6))

        self._khung_chips_mon = tk.Frame(khung_chip_wrap, bg=_BG_PHU)
        self._khung_chips_mon.pack(fill=tk.X, anchor=tk.W)
        self.lbl_ds_mon = tk.Label(
            khung_chip_wrap, text="", font=(GD.FONT_CHINH, 8),
            fg=GD.MAU_CHU_PHU, bg=_BG_PHU, anchor=tk.W,
        )
        self.lbl_ds_mon.pack(anchor=tk.W, pady=(6, 0))

        # Card dưới: Danh sách lớp học đang tuyển sinh
        card_lop = tk.Frame(
            nd_ts, bg=_BG_CARD, padx=16, pady=12,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        card_lop.pack(fill=tk.BOTH, expand=True)

        loc_bar = tk.Frame(card_lop, bg=_BG_CARD)
        loc_bar.pack(fill=tk.X, pady=(0, 10))
        tk.Label(
            loc_bar,
            text="Danh sách Lớp đang Tuyển sinh",
            font=(GD.FONT_CHINH, 11, "bold"),
            fg=_CHU_INDIGO,
            bg=_BG_CARD,
        ).pack(side=tk.LEFT, padx=(0, 14))

        tk.Label(loc_bar, text="Môn:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=_BG_CARD).pack(side=tk.LEFT)
        self.cb_loc_mon = ttk.Combobox(loc_bar, values=["Tất cả"], state="readonly", width=16)
        self.cb_loc_mon.set("Tất cả")
        self.cb_loc_mon.pack(side=tk.LEFT, padx=(5, 12))
        self.cb_loc_mon.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_bo_loc_lop())

        tk.Label(loc_bar, text="Khối:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=_BG_CARD).pack(side=tk.LEFT)
        self.cb_loc_khoi = ttk.Combobox(loc_bar, values=["Tất cả"], state="readonly", width=20)
        self.cb_loc_khoi.set("Tất cả")
        self.cb_loc_khoi.pack(side=tk.LEFT, padx=(5, 12))
        self.cb_loc_khoi.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_bo_loc_lop())

        # Ô tìm kiếm có icon & placeholder rõ ràng
        khung_tim = tk.Frame(
            loc_bar, bg="#F8FAFC", padx=8, pady=4,
            highlightbackground=GD.MAU_VIEN_DAM, highlightthickness=1,
        )
        khung_tim.pack(side=tk.LEFT, padx=(0, 8))
        ico_tim = lay_icon("search", size=14, mau="#64748B")
        self._anh_refs.append(ico_tim)
        tk.Label(khung_tim, image=ico_tim, bg="#F8FAFC").pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim_lop = tk.Entry(
            khung_tim, width=26, font=(GD.FONT_CHINH, 9),
            bg="#F8FAFC", fg="#94A3B8", relief=tk.FLAT, bd=0,
        )
        self.o_tim_lop.insert(0, _PLACEHOLDER_TIM)
        self.o_tim_lop.pack(side=tk.LEFT)
        self.o_tim_lop.bind("<FocusIn>", self._khi_focus_tim)
        self.o_tim_lop.bind("<FocusOut>", self._khi_roi_tim)
        self.o_tim_lop.bind("<KeyRelease>", lambda _e: self._ap_dung_bo_loc_lop())

        self.lbl_dem_lop = tk.Label(
            loc_bar, text="", font=(GD.FONT_CHINH, 9, "bold"),
            fg="#047857", bg="#ECFDF5", padx=10, pady=4,
        )
        self.lbl_dem_lop.pack(side=tk.RIGHT)

        self.bang_lop = BangCoHanhDong(
            card_lop,
            cot_cau_hinh=[
                {"ten": "Mã lớp", "weight": 0, "minsize": 72, "anchor": tk.CENTER},
                {"ten": "Tên lớp học", "weight": 2, "minsize": 185, "anchor": tk.W},
                {"ten": "Môn / Khối", "weight": 2, "minsize": 175, "anchor": tk.W},
                {"ten": "Lịch học dự kiến", "weight": 3, "minsize": 250, "anchor": tk.W},
                {"ten": "Gia sư", "weight": 1, "minsize": 120, "anchor": tk.W},
                {"ten": "Sĩ số", "weight": 0, "minsize": 95, "anchor": tk.CENTER},
                {"ten": "Học phí/buổi", "weight": 0, "minsize": 100, "anchor": tk.E},
                {"ten": "Trạng thái", "weight": 1, "minsize": 125, "anchor": tk.CENTER},
            ],
            cac_nut=[
                {
                    "text": "Đăng ký học",
                    "icon": "plus_circle",
                    "mau_nen": "#DCFCE7",
                    "mau_chu": "#047857",
                    "on_click": lambda _i, lop: self._chuyen_sang_gui_nhu_cau(lop),
                },
            ],
            on_bam_nut=lambda _i, lop: self._chuyen_sang_gui_nhu_cau(lop),
            rong_thao_tac=130,
        )
        self.bang_lop.pack(fill=tk.BOTH, expand=True)

    def _khi_focus_tim(self, _e):
        if self._tim_dang_placeholder:
            self.o_tim_lop.delete(0, tk.END)
            self.o_tim_lop.config(fg=GD.MAU_CHU_CHINH)
            self._tim_dang_placeholder = False

    def _khi_roi_tim(self, _e):
        if not self.o_tim_lop.get().strip():
            self._tim_dang_placeholder = True
            self.o_tim_lop.insert(0, _PLACEHOLDER_TIM)
            self.o_tim_lop.config(fg="#94A3B8")

    # =========================================================================
    # TAB 2: PHỤ HUYNH GỬI NHU CẦU HỌC TRỰC TUYẾN
    # =========================================================================
    def _xay_dung_tab_gui_nhu_cau(self):
        self._cuon_nc = GD.tao_khung_cuon(self.tab_gui_nhu_cau, bg=_BG_NEN, padx=2, pady=2)
        self._cuon_nc.pack(fill=tk.BOTH, expand=True)
        card = tk.Frame(
            self._cuon_nc.noi_dung, bg=_BG_CARD, padx=22, pady=14,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        card.pack(fill=tk.BOTH, expand=True)

        dau = tk.Frame(card, bg=_BG_CARD)
        dau.pack(fill=tk.X, pady=(0, 8))
        tk.Label(
            dau, text="Phiếu Gửi Nhu Cầu Học & Đăng Ký Tư Vấn",
            font=(GD.FONT_CHINH, 12, "bold"), fg=_TIM_DAM, bg=_BG_CARD,
        ).pack(anchor=tk.W)
        tk.Label(
            dau, text="Bộ phận CSKH sẽ liên hệ tư vấn & xếp lớp phù hợp ngay sau khi nhận phiếu",
            font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=_BG_CARD,
        ).pack(anchor=tk.W, pady=(2, 0))

        # Banner thông báo khi phụ huynh bấm "Đăng ký học" từ 1 lớp tuyển sinh cụ thể
        self.banner_lop_qt = tk.Frame(
            card, bg="#EDE9FE", padx=12, pady=7,
            highlightbackground="#C4B5FD", highlightthickness=1,
        )
        self.lbl_lop_qt = tk.Label(
            self.banner_lop_qt, text="", font=(GD.FONT_CHINH, 9, "bold"),
            fg=_TIM_DAM, bg="#EDE9FE", wraplength=760, justify=tk.LEFT,
        )
        self.lbl_lop_qt.pack(side=tk.LEFT)
        self._tao_nut_bo_goc(
            self.banner_lop_qt, text="Bỏ chọn lớp này", icon_name="close",
            command=lambda: self._dat_lop_quan_tam(None),
            mau_nen="#FFFFFF", mau_hover="#F5F3FF", mau_chu=GD.MAU_CHU_CHINH,
            bg_cha="#EDE9FE", cao=28, font_size=8,
        ).pack(side=tk.RIGHT)

        self.khung_luoi_nc = tk.Frame(card, bg=_BG_CARD)
        self.khung_luoi_nc.pack(fill=tk.BOTH, expand=True, pady=(4, 10))
        luoi = self.khung_luoi_nc
        luoi.grid_columnconfigure(0, weight=1, uniform="nc_col")
        luoi.grid_columnconfigure(1, weight=1, uniform="nc_col")

        cot_trai = tk.Frame(
            luoi, bg=_BG_PHU, padx=16, pady=10,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        cot_trai.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(
            cot_trai, text="1. Thông tin Phụ huynh liên hệ",
            font=(GD.FONT_CHINH, 10, "bold"), fg=_TIM_DAM, bg=_BG_PHU,
        ).pack(anchor=tk.W, pady=(0, 6))

        self.nc_entries = {}
        for nhan, khoa, goi_y in [
            ("Họ và tên phụ huynh (*)", "ho_ten_phu_huynh", ""),
            ("Số điện thoại liên hệ (*)", "so_dien_thoai", "VD: 0912345678"),
            ("Email (không bắt buộc)", "email", "VD: phuhuynh@gmail.com"),
            ("Địa chỉ (Phường/Xã, Việt Trì)", "dia_chi", ""),
        ]:
            tk.Label(
                cot_trai, text=nhan, font=(GD.FONT_CHINH, 9, "bold"),
                fg=GD.MAU_CHU_CHINH, bg=_BG_PHU,
            ).pack(anchor=tk.W)
            e = ttk.Entry(cot_trai)
            e.pack(fill=tk.X, pady=(2, 6))
            if goi_y:
                tk.Label(
                    cot_trai, text=goi_y, font=(GD.FONT_CHINH, 8),
                    fg=GD.MAU_CHU_PHU, bg=_BG_PHU,
                ).pack(anchor=tk.W, pady=(0, 2))
            self.nc_entries[khoa] = e

        phien = PhienDangNhap.lay_the_hien()
        if self._che_do_noi_bo and phien.da_dang_nhap and phien.vai_tro == "phu_huynh":
            if phien.ho_ten:
                self.nc_entries["ho_ten_phu_huynh"].insert(0, phien.ho_ten)

        cot_phai = tk.Frame(
            luoi, bg=_BG_PHU, padx=16, pady=10,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        cot_phai.grid(row=0, column=1, sticky="nsew")
        tk.Label(
            cot_phai, text="2. Nhu cầu học của Học viên",
            font=(GD.FONT_CHINH, 10, "bold"), fg=_TIM_DAM, bg=_BG_PHU,
        ).pack(anchor=tk.W, pady=(0, 6))

        tk.Label(
            cot_phai, text="Họ và tên Học viên (*)",
            font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU,
        ).pack(anchor=tk.W)
        e_hv = ttk.Entry(cot_phai)
        e_hv.pack(fill=tk.X, pady=(3, 8))
        self.nc_entries["ten_hoc_vien_du_tuyen"] = e_hv

        hang_km = tk.Frame(cot_phai, bg=_BG_PHU)
        hang_km.pack(fill=tk.X, pady=(0, 8))
        hang_km.grid_columnconfigure(0, weight=1, uniform="km")
        hang_km.grid_columnconfigure(1, weight=1, uniform="km")

        c_k = tk.Frame(hang_km, bg=_BG_PHU)
        c_k.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        tk.Label(c_k, text="Khối / Cấp độ (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU).pack(anchor=tk.W)
        self.cb_nc_khoi = ttk.Combobox(c_k, state="readonly")
        self.cb_nc_khoi.pack(fill=tk.X, pady=(3, 0))
        self.cb_nc_khoi.bind("<<ComboboxSelected>>", lambda _e: self._cap_nhat_hoc_phi_goi_y())

        c_m = tk.Frame(hang_km, bg=_BG_PHU)
        c_m.grid(row=0, column=1, sticky="ew")
        tk.Label(c_m, text="Môn học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU).pack(anchor=tk.W)
        self.cb_nc_mon = ttk.Combobox(c_m, state="readonly")
        self.cb_nc_mon.pack(fill=tk.X, pady=(3, 0))

        hang_ht = tk.Frame(cot_phai, bg=_BG_PHU)
        hang_ht.pack(fill=tk.X, pady=(0, 8))
        hang_ht.grid_columnconfigure(0, weight=2, uniform="ht")
        hang_ht.grid_columnconfigure(1, weight=1, uniform="ht")
        hang_ht.grid_columnconfigure(2, weight=2, uniform="ht")

        f_ht = tk.Frame(hang_ht, bg=_BG_PHU)
        f_ht.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        tk.Label(f_ht, text="Hình thức học", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU).pack(anchor=tk.W)
        self.cb_nc_hinh_thuc = ttk.Combobox(
            f_ht, values=[f"{k} - {ten}" for k, ten in self.HINH_THUC_HOC], state="readonly",
        )
        self.cb_nc_hinh_thuc.current(0)
        self.cb_nc_hinh_thuc.pack(fill=tk.X, pady=(3, 0))

        f_sb = tk.Frame(hang_ht, bg=_BG_PHU)
        f_sb.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        tk.Label(f_sb, text="Buổi/tuần", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU).pack(anchor=tk.W)
        self.e_nc_so_buoi = ttk.Entry(f_sb)
        self.e_nc_so_buoi.insert(0, "2")
        self.e_nc_so_buoi.pack(fill=tk.X, pady=(3, 0))

        f_hp = tk.Frame(hang_ht, bg=_BG_PHU)
        f_hp.grid(row=0, column=2, sticky="ew")
        tk.Label(f_hp, text="Học phí dự kiến/buổi", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU).pack(anchor=tk.W)
        self.e_nc_hoc_phi = ttk.Entry(f_hp)
        self.e_nc_hoc_phi.pack(fill=tk.X, pady=(3, 0))

        tk.Label(
            cot_phai, text="Khung giờ học mong muốn",
            font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU,
        ).pack(anchor=tk.W)
        self.e_nc_khung_gio = ttk.Entry(cot_phai)
        self.e_nc_khung_gio.insert(0, "Tối thứ 2, 4, 6 (18:00 - 19:30)")
        self.e_nc_khung_gio.pack(fill=tk.X, pady=(3, 8))

        tk.Label(
            cot_phai, text="Mục tiêu học tập / Ghi chú thêm",
            font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU,
        ).pack(anchor=tk.W)
        self.txt_nc_muc_tieu = tk.Text(
            cot_phai, height=3, font=(GD.FONT_CHINH, 9),
            relief="flat", bd=1, bg="#FFFFFF",
            highlightbackground=GD.MAU_VIEN_DAM, highlightthickness=1, padx=8, pady=6,
        )
        self.txt_nc_muc_tieu.pack(fill=tk.X, pady=(3, 0))

        duoi = tk.Frame(card, bg=_BG_CARD)
        duoi.pack(fill=tk.X)
        self._tao_nut_bo_goc(
            duoi, text="Gửi Nhu Cầu Tư Vấn Tuyển Sinh", icon_name="send",
            command=self._gui_nhu_cau_cong_khai,
            mau_nen=GD.MAU_XANH_LA, mau_hover="#047857", mau_chu="#FFFFFF",
            bg_cha=_BG_CARD, cao=40, font_size=10,
        ).pack(side=tk.RIGHT)
        self._tao_nut_bo_goc(
            duoi, text="Làm mới biểu mẫu", icon_name="refresh",
            command=self._xoa_form_nhu_cau,
            mau_nen="#E2E8F0", mau_hover="#CBD5E1", mau_chu=GD.MAU_CHU_CHINH,
            bg_cha=_BG_CARD, cao=38, font_size=9,
        ).pack(side=tk.RIGHT, padx=(0, 10))

    # =========================================================================
    # TAB 3: TUYỂN DỤNG GIA SƯ & NỘP HỒ SƠ ỨNG TUYỂN
    # =========================================================================
    def _xay_dung_tab_ung_tuyen(self):
        self._cuon_ut = GD.tao_khung_cuon(self.tab_ung_tuyen, bg=_BG_NEN, padx=2, pady=2)
        self._cuon_ut.pack(fill=tk.BOTH, expand=True)
        nd_ut = self._cuon_ut.noi_dung

        banner = tk.Frame(
            nd_ut, bg="#ECFDF5", padx=16, pady=9,
            highlightbackground="#A7F3D0", highlightthickness=1,
        )
        banner.pack(fill=tk.X, pady=(0, 8))
        tk.Label(
            banner, text="Cơ hội hợp tác giảng dạy tại Trung Tâm Gia Sư Việt Trì",
            font=(GD.FONT_CHINH, 11, "bold"), fg="#047857", bg="#ECFDF5",
        ).pack(anchor=tk.W)
        self.lbl_mo_ta_td = tk.Label(
            banner,
            text="Nộp hồ sơ ứng tuyển trực tuyến (kèm CV / Bằng tốt nghiệp / Chứng chỉ) để QLGS xét duyệt & hẹn dạy thử.",
            font=(GD.FONT_CHINH, 9), fg="#065F46", bg="#ECFDF5", wraplength=880, justify=tk.LEFT,
        )
        self.lbl_mo_ta_td.pack(anchor=tk.W, pady=(2, 0))

        card = tk.Frame(
            nd_ut, bg=_BG_CARD, padx=22, pady=12,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        card.pack(fill=tk.BOTH, expand=True)

        luoi = tk.Frame(card, bg=_BG_CARD)
        luoi.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
        luoi.grid_columnconfigure(0, weight=1, uniform="ut_col")
        luoi.grid_columnconfigure(1, weight=1, uniform="ut_col")

        trai = tk.Frame(
            luoi, bg=_BG_PHU, padx=16, pady=10,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        trai.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(
            trai, text="1. Thông tin Ứng viên & Học vấn",
            font=(GD.FONT_CHINH, 10, "bold"), fg=_TIM_DAM, bg=_BG_PHU,
        ).pack(anchor=tk.W, pady=(0, 6))

        self.gs_entries = {}
        for nhan, k in [
            ("Họ và tên ứng viên (*)", "ho_ten_gia_su"),
            ("Số điện thoại (*)", "so_dien_thoai"),
            ("Email liên hệ", "email"),
            ("Số CCCD", "cccd"),
            ("Trường đào tạo", "truong_dao_tao"),
            ("Chuyên ngành", "chuyen_nganh"),
        ]:
            tk.Label(trai, text=nhan, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU).pack(anchor=tk.W)
            e = ttk.Entry(trai)
            e.pack(fill=tk.X, pady=(2, 5))
            self.gs_entries[k] = e

        phai = tk.Frame(
            luoi, bg=_BG_PHU, padx=16, pady=10,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        phai.grid(row=0, column=1, sticky="nsew")
        tk.Label(
            phai, text="2. Năng lực giảng dạy & Hồ sơ đính kèm",
            font=(GD.FONT_CHINH, 10, "bold"), fg=_TIM_DAM, bg=_BG_PHU,
        ).pack(anchor=tk.W, pady=(0, 6))

        hang_td_kn = tk.Frame(phai, bg=_BG_PHU)
        hang_td_kn.pack(fill=tk.X, pady=(0, 8))
        hang_td_kn.grid_columnconfigure(0, weight=2, uniform="tk")
        hang_td_kn.grid_columnconfigure(1, weight=1, uniform="tk")

        f_td = tk.Frame(hang_td_kn, bg=_BG_PHU)
        f_td.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        tk.Label(f_td, text="Trình độ (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU).pack(anchor=tk.W)
        self.cb_gs_trinh_do = ttk.Combobox(
            f_td, values=[f"{k} - {ten}" for k, ten in self.TRINH_DO_GS], state="readonly",
        )
        self.cb_gs_trinh_do.current(1)
        self.cb_gs_trinh_do.pack(fill=tk.X, pady=(3, 0))

        f_kn = tk.Frame(hang_td_kn, bg=_BG_PHU)
        f_kn.grid(row=0, column=1, sticky="ew")
        tk.Label(f_kn, text="Kinh nghiệm (năm)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU).pack(anchor=tk.W)
        self.e_gs_kinh_nghiem = ttk.Entry(f_kn)
        self.e_gs_kinh_nghiem.insert(0, "1")
        self.e_gs_kinh_nghiem.pack(fill=tk.X, pady=(3, 0))

        hang_cm = tk.Frame(phai, bg=_BG_PHU)
        hang_cm.pack(fill=tk.X, pady=(0, 10))
        hang_cm.grid_columnconfigure(0, weight=1, uniform="cm")
        hang_cm.grid_columnconfigure(1, weight=1, uniform="cm")

        f_mon = tk.Frame(hang_cm, bg=_BG_PHU)
        f_mon.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        tk.Label(f_mon, text="Môn ứng tuyển chính", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU).pack(anchor=tk.W)
        self.cb_gs_mon = ttk.Combobox(f_mon, state="readonly")
        self.cb_gs_mon.pack(fill=tk.X, pady=(3, 0))

        f_khoi = tk.Frame(hang_cm, bg=_BG_PHU)
        f_khoi.grid(row=0, column=1, sticky="ew")
        tk.Label(f_khoi, text="Khối phụ trách", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU).pack(anchor=tk.W)
        self.cb_gs_khoi = ttk.Combobox(f_khoi, state="readonly")
        self.cb_gs_khoi.pack(fill=tk.X, pady=(3, 0))

        # Khu vực đính kèm CV / Bằng cấp / Chứng chỉ
        khung_tep = tk.Frame(
            phai, bg=_BG_CARD, padx=14, pady=12,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        khung_tep.pack(fill=tk.X, pady=(4, 10))
        tk.Label(
            khung_tep, text="Đính kèm CV / Ảnh bằng tốt nghiệp / Chứng chỉ (tối đa 5MB)",
            font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_CARD,
        ).pack(anchor=tk.W, pady=(0, 6))

        self.cb_gs_loai_mc = ttk.Combobox(
            khung_tep, values=[f"{k} - {ten}" for k, ten in self.LOAI_MINH_CHUNG], state="readonly",
        )
        self.cb_gs_loai_mc.current(0)
        self.cb_gs_loai_mc.pack(fill=tk.X, pady=(0, 8))

        hang_chon = tk.Frame(khung_tep, bg=_BG_CARD)
        hang_chon.pack(fill=tk.X)
        self._tao_nut_bo_goc(
            hang_chon, text="Chọn tệp / Ảnh CV", icon_name="plus_circle",
            command=self._chon_tep_cv,
            mau_nen=GD.MAU_TIM_NHAT, mau_hover="#DDD6FE", mau_chu=_TIM_DAM,
            bg_cha=_BG_CARD, cao=32, font_size=9,
        ).pack(side=tk.LEFT)
        self._tao_nut_bo_goc(
            hang_chon, text="Bỏ tệp", icon_name="close",
            command=self._xoa_tep_cv,
            mau_nen="#F1F5F9", mau_hover="#E2E8F0", mau_chu=GD.MAU_CHU_PHU,
            bg_cha=_BG_CARD, cao=32, font_size=9,
        ).pack(side=tk.LEFT, padx=(8, 0))

        self.lbl_tep_cv = tk.Label(
            khung_tep,
            text="Chưa chọn tệp nào (Hỗ trợ .png, .jpg, .pdf, .doc, .docx)",
            font=(GD.FONT_CHINH, 8), fg=GD.MAU_CHU_PHU, bg=_BG_CARD, wraplength=380, justify=tk.LEFT,
        )
        self.lbl_tep_cv.pack(anchor=tk.W, pady=(6, 0))

        tk.Label(
            phai,
            text="Lưu ý: Khi nộp hồ sơ ứng tuyển, thông tin được gửi trực tiếp tới bộ phận QLGS. Tài khoản giảng dạy chính thức chỉ được cấp sau khi QLGS xét duyệt đạt.",
            font=(GD.FONT_CHINH, 8), fg=GD.MAU_CHU_PHU, bg=_BG_PHU, wraplength=400, justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(4, 0))

        duoi = tk.Frame(card, bg=_BG_CARD)
        duoi.pack(fill=tk.X)
        self._tao_nut_bo_goc(
            duoi, text="Nộp Hồ Sơ Ứng Tuyển Gia Sư", icon_name="check",
            command=self._nop_ho_so_ung_tuyen,
            mau_nen=_TIM_DAM, mau_hover=_TIM_HOVER, mau_chu="#FFFFFF",
            bg_cha=_BG_CARD, cao=40, font_size=10,
        ).pack(side=tk.RIGHT)
        self._tao_nut_bo_goc(
            duoi, text="Làm mới biểu mẫu", icon_name="refresh",
            command=self._xoa_form_ung_tuyen,
            mau_nen="#E2E8F0", mau_hover="#CBD5E1", mau_chu=GD.MAU_CHU_CHINH,
            bg_cha=_BG_CARD, cao=38, font_size=9,
        ).pack(side=tk.RIGHT, padx=(0, 10))

    # =========================================================================
    # TAB 4: TRA CỨU TRẠNG THÁI HỒ SƠ & LỊCH PHỎNG VẤN / TƯ VẤN CÔNG KHAI
    # =========================================================================
    def _xay_dung_tab_tra_cuu(self):
        self._cuon_tc = GD.tao_khung_cuon(self.tab_tra_cuu, bg=_BG_NEN, padx=2, pady=2)
        self._cuon_tc.pack(fill=tk.BOTH, expand=True)
        nd_tc = self._cuon_tc.noi_dung

        card_tk = tk.Frame(
            nd_tc, bg=_BG_CARD, padx=24, pady=18,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        card_tk.pack(fill=tk.X, pady=(0, 12))
        tk.Label(
            card_tk, text="Tra cứu Trạng thái Hồ sơ & Lịch Phỏng vấn / Tư vấn",
            font=(GD.FONT_CHINH, 13, "bold"), fg=_TIM_DAM, bg=_BG_CARD,
        ).pack(anchor=tk.W, pady=(0, 4))
        tk.Label(
            card_tk,
            text="Ứng viên Gia sư hoặc Phụ huynh đã gửi nhu cầu trực tuyến nhập Số điện thoại (và Mã hồ sơ nếu có) để xem lịch hẹn mới nhất.",
            font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=_BG_CARD, wraplength=960, justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(0, 14))

        hang_tim = tk.Frame(card_tk, bg=_BG_CARD)
        hang_tim.pack(fill=tk.X)

        f_sdt = tk.Frame(hang_tim, bg=_BG_CARD)
        f_sdt.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 14))
        tk.Label(f_sdt, text="Số điện thoại đã đăng ký (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_CARD).pack(anchor=tk.W)
        self.e_tc_sdt = ttk.Entry(f_sdt)
        self.e_tc_sdt.pack(fill=tk.X, pady=(4, 0))
        self.e_tc_sdt.bind("<Return>", lambda _e: self._thuc_hien_tra_cuu())

        f_ma = tk.Frame(hang_tim, bg=_BG_CARD)
        f_ma.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 14))
        tk.Label(f_ma, text="Mã hồ sơ (VD: GS003, NC004 — có thể bỏ trống)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_CARD).pack(anchor=tk.W)
        self.e_tc_ma = ttk.Entry(f_ma)
        self.e_tc_ma.pack(fill=tk.X, pady=(4, 0))
        self.e_tc_ma.bind("<Return>", lambda _e: self._thuc_hien_tra_cuu())

        self._tao_nut_bo_goc(
            hang_tim, text="Tra cứu ngay", icon_name="search",
            command=self._thuc_hien_tra_cuu,
            mau_nen=_TIM_DAM, mau_hover=_TIM_HOVER, mau_chu="#FFFFFF",
            bg_cha=_BG_CARD, cao=38, font_size=10,
        ).pack(side=tk.RIGHT, anchor=tk.S)

        self.lbl_tc_trang_thai = tk.Label(
            nd_tc,
            text="Nhập SĐT và bấm 'Tra cứu ngay' để kiểm tra lịch phỏng vấn / trạng thái xử lý.",
            font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=_BG_NEN,
        )
        self.lbl_tc_trang_thai.pack(anchor=tk.W, pady=(0, 10))

        self.khung_kq_tra_cuu = tk.Frame(nd_tc, bg=_BG_NEN)
        self.khung_kq_tra_cuu.pack(fill=tk.BOTH, expand=True)

    def _thuc_hien_tra_cuu(self):
        sdt = self.e_tc_sdt.get().strip()
        ma_hs = self.e_tc_ma.get().strip()
        kq = self._controller.tra_cuu_ho_so(sdt, ma_hs)
        self._hien_thi_kq_tra_cuu(kq)

    def _hien_thi_kq_tra_cuu(self, kq: dict):
        for w in self.khung_kq_tra_cuu.winfo_children():
            w.destroy()
        if not kq.get("thanh_cong"):
            self.lbl_tc_trang_thai.config(text=f"⚠ {kq.get('thong_bao')}", fg=GD.MAU_DO)
            return

        ds = kq.get("du_lieu") or []
        self.lbl_tc_trang_thai.config(text=f"✓ {kq.get('thong_bao')}", fg=GD.MAU_XANH_LA)
        mau_tt = {
            "cho_phong_van": ("#FEF3C7", "#B45309"),
            "chinh_thuc": ("#DCFCE7", "#15803D"),
            "da_chot": ("#DCFCE7", "#15803D"),
            "khong_dat": ("#FEE2E2", "#DC2626"),
            "khong_thanh_cong": ("#FEE2E2", "#DC2626"),
        }
        for item in ds:
            bg_b, fg_b = mau_tt.get(item.get("trang_thai"), ("#EFF6FF", "#1D4ED8"))
            card = tk.Frame(
                self.khung_kq_tra_cuu, bg=_BG_CARD, padx=20, pady=14,
                highlightbackground=_VIEN_NHAT, highlightthickness=1,
            )
            card.pack(fill=tk.X, pady=(0, 10))

            top = tk.Frame(card, bg=_BG_CARD)
            top.pack(fill=tk.X, pady=(0, 6))
            tk.Label(
                top, text=f"{item['ten_loai']} · {item['ma_ho_so']} — {item['ho_ten']}",
                font=(GD.FONT_CHINH, 11, "bold"), fg=_TIM_DAM, bg=_BG_CARD,
            ).pack(side=tk.LEFT)
            tk.Label(
                top, text=item["ten_trang_thai"], font=(GD.FONT_CHINH, 9, "bold"),
                fg=fg_b, bg=bg_b, padx=10, pady=3,
            ).pack(side=tk.RIGHT)

            tk.Label(
                card, text=item.get("mo_ta_chinh") or "", font=(GD.FONT_CHINH, 9),
                fg=GD.MAU_CHU_CHINH, bg=_BG_CARD,
            ).pack(anchor=tk.W, pady=(0, 4))
            if item.get("huong_dan"):
                tk.Label(
                    card, text=item["huong_dan"], font=(GD.FONT_CHINH, 9),
                    fg=GD.MAU_CHU_PHU, bg=_BG_CARD, wraplength=880, justify=tk.LEFT,
                ).pack(anchor=tk.W, pady=(0, 6))

            if item.get("lich_hen_ghi_chu"):
                box_lich = tk.Frame(
                    card, bg=_BG_PHU, padx=12, pady=8,
                    highlightbackground=_VIEN_NHAT, highlightthickness=1,
                )
                box_lich.pack(fill=tk.X, pady=(0, 4))
                tk.Label(
                    box_lich,
                    text=f"📅 Thông tin Lịch hẹn / Ghi chú: {item['lich_hen_ghi_chu']}",
                    font=(GD.FONT_CHINH, 9, "bold"), fg=_CHU_INDIGO, bg=_BG_PHU,
                    wraplength=860, justify=tk.LEFT,
                ).pack(anchor=tk.W)

            chi_tiet_them = []
            if item.get("diem_day_thu_15p") is not None:
                chi_tiet_them.append(f"Điểm dạy thử 15p: {item['diem_day_thu_15p']}/10")
            if item.get("ten_dang_nhap"):
                chi_tiet_them.append(f"Tài khoản đăng nhập: {item['ten_dang_nhap']}")
            if chi_tiet_them:
                tk.Label(
                    card, text="  •  ".join(chi_tiet_them), font=(GD.FONT_CHINH, 9, "bold"),
                    fg=GD.MAU_XANH_LA, bg=_BG_CARD,
                ).pack(anchor=tk.W, pady=(2, 0))

    # =========================================================================
    # TẢI DỮ LIỆU TỪ SERVER & HIỂN THỊ
    # =========================================================================
    def _ve_chips_mon_hoc(self):
        """Hiển thị các môn học thành thẻ badge gọn gàng thay vì đoạn chữ đơn điệu."""
        if not hasattr(self, "_khung_chips_mon"):
            return
        for w in self._khung_chips_mon.winfo_children():
            w.destroy()

        mau_chips = [
            ("#EDE9FE", "#5B21B6"),
            ("#DBEAFE", "#1D4ED8"),
            ("#DCFCE7", "#047857"),
            ("#FEF3C7", "#B45309"),
            ("#FCE7F3", "#BE185D"),
        ]
        if not self._ds_mon:
            tk.Label(
                self._khung_chips_mon, text="Đang cập nhật môn học...",
                font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=_BG_PHU,
            ).pack(anchor=tk.W)
            return

        hang = tk.Frame(self._khung_chips_mon, bg=_BG_PHU)
        hang.pack(fill=tk.X, pady=(0, 6))
        so_tren_hang = 0
        for idx, m in enumerate(self._ds_mon):
            if so_tren_hang >= 3:
                hang = tk.Frame(self._khung_chips_mon, bg=_BG_PHU)
                hang.pack(fill=tk.X, pady=(0, 6))
                so_tren_hang = 0
            bg_c, fg_c = mau_chips[idx % len(mau_chips)]
            tk.Label(
                hang,
                text=f"  {m['ten_mon']} ({m['ma_mon']})  ",
                font=(GD.FONT_CHINH, 9, "bold"),
                fg=fg_c,
                bg=bg_c,
                pady=4,
            ).pack(side=tk.LEFT, padx=(0, 8))
            so_tren_hang += 1

    def tai_du_lieu(self):
        def _tac_vu():
            kq = self._controller.lay_thong_tin_trung_tam()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat_du_lieu(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tac_vu, daemon=True).start()

    def _cap_nhat_du_lieu(self, kq: dict):
        if not getattr(self, "_khung_chinh", None) or not self._khung_chinh.winfo_exists():
            return
        if not kq.get("thanh_cong") or not kq.get("du_lieu"):
            self.lbl_khau_hieu.config(
                text=f"Không tải được dữ liệu trung tâm: {kq.get('thong_bao') or 'Lỗi mạng'}",
                fg=GD.MAU_DO,
            )
            return

        dl = kq["du_lieu"]
        self._du_lieu_tt = dl.get("trung_tam") or {}
        self._ds_mon = dl.get("mon_hoc") or []
        self._ds_khoi = dl.get("khoi_cap_do") or []
        self._ds_lop = dl.get("lop_tuyen_sinh") or []
        tk_stats = dl.get("thong_ke") or {}

        self.lbl_ten_tt.config(text=self._du_lieu_tt.get("ten_trung_tam") or "Trung Tâm Gia Sư Việt Trì")
        self.lbl_khau_hieu.config(text=self._du_lieu_tt.get("khau_hieu") or "", fg=GD.MAU_CHU_PHU)
        self.lbl_lien_he.config(
            text=f"Địa chỉ: {self._du_lieu_tt.get('dia_chi', '-')}   •   Hotline: {self._du_lieu_tt.get('hotline', '-')}"
        )
        for k, lbl in self._o_thong_ke.items():
            lbl.config(text=str(tk_stats.get(k, 0)))

        if hasattr(self, "lbl_mo_ta_ts"):
            self.lbl_mo_ta_ts.config(text=self._du_lieu_tt.get("mo_ta_tuyen_sinh") or "")
        self._ve_chips_mon_hoc()
        if hasattr(self, "lbl_ds_mon"):
            self.lbl_ds_mon.config(text="Hình thức linh hoạt: Tại trung tâm (nhóm nhỏ) · 1 Kèm 1 · Học Online")
        if hasattr(self, "lbl_mo_ta_td"):
            self.lbl_mo_ta_td.config(text=self._du_lieu_tt.get("mo_ta_tuyen_gia_su") or "")

        # Bảng học phí theo khối
        for item in self.tree_khoi.get_children():
            self.tree_khoi.delete(item)
        cap_ten = {"tieu_hoc": "Tiểu học", "thcs": "THCS", "thpt": "THPT"}
        for k in self._ds_khoi:
            self.tree_khoi.insert(
                "", tk.END,
                values=(
                    k.get("ma_khoi"),
                    k.get("ten_khoi"),
                    cap_ten.get(k.get("cap_hoc"), k.get("cap_hoc") or "-"),
                    _dinh_dang_tien(k.get("don_gia_chuan_buoi")),
                ),
            )

        ds_mon_chon = [f"{m['ma_mon']} - {m['ten_mon']}" for m in self._ds_mon]
        ds_khoi_chon = [f"{k['ma_khoi']} - {k['ten_khoi']}" for k in self._ds_khoi]

        self.cb_loc_mon["values"] = ["Tất cả"] + ds_mon_chon
        self.cb_loc_khoi["values"] = ["Tất cả"] + ds_khoi_chon

        self.cb_nc_mon["values"] = ds_mon_chon
        if ds_mon_chon and not self.cb_nc_mon.get():
            self.cb_nc_mon.current(0)

        self.cb_nc_khoi["values"] = ds_khoi_chon
        if ds_khoi_chon and not self.cb_nc_khoi.get():
            self.cb_nc_khoi.current(0)
            self._cap_nhat_hoc_phi_goi_y()

        if hasattr(self, "cb_gs_mon"):
            self.cb_gs_mon["values"] = ["(Chọn sau khi phỏng vấn)"] + ds_mon_chon
            if not self.cb_gs_mon.get():
                self.cb_gs_mon.current(1 if ds_mon_chon else 0)
        if hasattr(self, "cb_gs_khoi"):
            self.cb_gs_khoi["values"] = ["Toàn cấp (Linh hoạt)"] + ds_khoi_chon
            if not self.cb_gs_khoi.get():
                self.cb_gs_khoi.current(0)

        self._ap_dung_bo_loc_lop()

    def _ap_dung_bo_loc_lop(self):
        mon_sel = self.cb_loc_mon.get()
        khoi_sel = self.cb_loc_khoi.get()
        ma_mon_loc = mon_sel.split(" - ")[0].strip() if mon_sel and mon_sel != "Tất cả" else None
        ma_khoi_loc = khoi_sel.split(" - ")[0].strip() if khoi_sel and khoi_sel != "Tất cả" else None
        tu_khoa = "" if self._tim_dang_placeholder else self.o_tim_lop.get().strip().lower()

        ds = []
        for lop in self._ds_lop:
            if ma_mon_loc and lop.get("ma_mon") != ma_mon_loc:
                continue
            if ma_khoi_loc and lop.get("ma_khoi") != ma_khoi_loc:
                continue
            if tu_khoa:
                chuoi = (
                    f"{lop.get('ma_lop','')} {lop.get('ten_lop','')} {lop.get('ten_mon','')} "
                    f"{lop.get('ten_khoi','')} {lop.get('lich_hoc','')} {lop.get('ho_ten_gia_su','')}"
                ).lower()
                if tu_khoa not in chuoi:
                    continue
            ds.append(lop)

        self._ds_lop_hien_thi = ds
        self.bang_lop.nap_du_lieu(
            self._ds_lop_hien_thi,
            row_ids=[l["ma_lop"] for l in self._ds_lop_hien_thi],
            values_fn=lambda l: (
                l.get("ma_lop", ""),
                l.get("ten_lop", ""),
                f"{l.get('ten_mon', l.get('ma_mon', ''))} · {l.get('ma_khoi', '')}",
                l.get("lich_hoc", "Đang sắp xếp"),
                l.get("ho_ten_gia_su", "Đang phân công"),
                f"{l.get('si_so_hien_tai', 0)}/{l.get('si_so_toi_da', 0)} (còn {l.get('con_cho', 0)})",
                _dinh_dang_tien(l.get("don_gia_buoi")),
                l.get("ten_trang_thai", ""),
            ),
        )
        self.lbl_dem_lop.config(text=f"✓  {len(self._ds_lop_hien_thi)} lớp còn chỗ tuyển sinh")

    # =========================================================================
    # XỬ LÝ TƯƠNG TÁC TAB 2 (GỬI NHU CẦU)
    # =========================================================================
    def _cap_nhat_hoc_phi_goi_y(self):
        sel = self.cb_nc_khoi.get()
        if not sel:
            return
        ma_khoi = sel.split(" - ")[0].strip()
        for k in self._ds_khoi:
            if k.get("ma_khoi") == ma_khoi:
                self.e_nc_hoc_phi.delete(0, tk.END)
                self.e_nc_hoc_phi.insert(0, str(int(round(float(k.get("don_gia_chuan_buoi") or 0)))))
                break

    def _dat_lop_quan_tam(self, lop: dict | None):
        self._lop_quan_tam = lop
        if lop:
            self.lbl_lop_qt.config(
                text=f"Đang đăng ký theo lớp: {lop['ma_lop']} — {lop['ten_lop']} ({lop.get('ten_mon')} • {lop.get('ma_khoi')})"
            )
            self.banner_lop_qt.pack(fill=tk.X, pady=(0, 8), before=self.khung_luoi_nc)
        else:
            self.banner_lop_qt.pack_forget()

    def _chuyen_sang_gui_nhu_cau(self, lop: dict | None):
        self.notebook.select(self.tab_gui_nhu_cau)
        if lop:
            for idx, val in enumerate(self.cb_nc_khoi["values"]):
                if val.startswith(f"{lop.get('ma_khoi')} -"):
                    self.cb_nc_khoi.current(idx)
                    break
            for idx, val in enumerate(self.cb_nc_mon["values"]):
                if val.startswith(f"{lop.get('ma_mon')} -"):
                    self.cb_nc_mon.current(idx)
                    break
            self.e_nc_hoc_phi.delete(0, tk.END)
            self.e_nc_hoc_phi.insert(0, str(int(round(float(lop.get("don_gia_buoi") or 0)))))
            if lop.get("lich_hoc") and lop.get("lich_hoc") != "Linh hoạt theo sắp xếp":
                self.e_nc_khung_gio.delete(0, tk.END)
                self.e_nc_khung_gio.insert(0, lop["lich_hoc"])
            self._dat_lop_quan_tam(lop)
        else:
            self._dat_lop_quan_tam(None)
        self.nc_entries["ho_ten_phu_huynh"].focus_set()

    def _xoa_form_nhu_cau(self):
        for e in self.nc_entries.values():
            e.delete(0, tk.END)
        self.e_nc_so_buoi.delete(0, tk.END)
        self.e_nc_so_buoi.insert(0, "2")
        self.txt_nc_muc_tieu.delete("1.0", tk.END)
        self._dat_lop_quan_tam(None)
        self._cap_nhat_hoc_phi_goi_y()

    def _gui_nhu_cau_cong_khai(self):
        khoi_sel = self.cb_nc_khoi.get()
        mon_sel = self.cb_nc_mon.get()
        ht_sel = self.cb_nc_hinh_thuc.get()

        du_lieu = {
            "ho_ten_phu_huynh": self.nc_entries["ho_ten_phu_huynh"].get().strip(),
            "so_dien_thoai": self.nc_entries["so_dien_thoai"].get().strip(),
            "email": self.nc_entries["email"].get().strip(),
            "dia_chi": self.nc_entries["dia_chi"].get().strip(),
            "ten_hoc_vien_du_tuyen": self.nc_entries["ten_hoc_vien_du_tuyen"].get().strip(),
            "ma_khoi": khoi_sel.split(" - ")[0].strip() if khoi_sel else "",
            "ma_mon": mon_sel.split(" - ")[0].strip() if mon_sel else "",
            "hinh_thuc_hoc": ht_sel.split(" - ")[0].strip() if ht_sel else "tai_trung_tam",
            "so_buoi_tuan": self.e_nc_so_buoi.get().strip() or "2",
            "hoc_phi_du_kien": self.e_nc_hoc_phi.get().strip(),
            "khung_gio_mong_muon": self.e_nc_khung_gio.get().strip(),
            "muc_tieu_hoc_tap": self.txt_nc_muc_tieu.get("1.0", tk.END).strip(),
            "ma_lop_quan_tam": self._lop_quan_tam.get("ma_lop") if self._lop_quan_tam else "",
        }
        kq = self._controller.gui_nhu_cau_hoc(du_lieu)
        if not kq.get("thanh_cong"):
            messagebox.showerror("Chưa thể gửi nhu cầu", kq.get("thong_bao") or "Kiểm tra lại thông tin.", parent=self._khung_cha)
            return

        dl = kq.get("du_lieu") or {}
        self._xoa_form_nhu_cau()
        self._hien_ket_qua_thanh_cong(
            tieu_de="Gửi Nhu Cầu Học Thành Công",
            thong_bao=kq.get("thong_bao", ""),
            ma_ho_so=f"Mã nhu cầu: {dl.get('ma_nhu_cau', '-')}  |  Mã phụ huynh: {dl.get('ma_phu_huynh', '-')}",
            ten_dn=dl.get("ten_dang_nhap"),
            ghi_chu_cap_tk="Tài khoản Phụ huynh và Học viên sẽ được CSKH cấp & bàn giao sau khi tư vấn và hoàn tất xác nhận đăng ký nhập học.",
        )

    # =========================================================================
    # XỬ LÝ TƯƠNG TÁC TAB 3 (ỨNG TUYỂN GIA SƯ)
    # =========================================================================
    def _chon_tep_cv(self):
        duong_dan = filedialog.askopenfilename(
            parent=self._khung_cha,
            title="Chọn ảnh bằng cấp / chứng chỉ hoặc CV ứng tuyển",
            filetypes=[
                ("Ảnh & Tài liệu hợp lệ", "*.png *.jpg *.jpeg *.bmp *.webp *.pdf *.doc *.docx *.txt"),
                ("Tất cả tệp", "*.*"),
            ],
        )
        if not duong_dan:
            return
        kich_thuoc = os.path.getsize(duong_dan)
        if kich_thuoc > 5_200_000:
            messagebox.showwarning("Tệp quá lớn", "Vui lòng chọn tệp có dung lượng nhỏ hơn hoặc bằng 5 MB.", parent=self._khung_cha)
            return
        try:
            with open(duong_dan, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
        except OSError as loi:
            messagebox.showerror("Không đọc được tệp", str(loi), parent=self._khung_cha)
            return
        ten_tep = os.path.basename(duong_dan)
        self._tep_cv_duoc_chon = {"ten_tep": ten_tep, "b64": b64, "size": kich_thuoc}
        self.lbl_tep_cv.config(
            text=f"Đã chọn: {ten_tep} ({kich_thuoc / 1024:.1f} KB)",
            fg=GD.MAU_XANH_LA,
        )

    def _xoa_tep_cv(self):
        self._tep_cv_duoc_chon = None
        self.lbl_tep_cv.config(
            text="Chưa chọn tệp nào (Hỗ trợ .png, .jpg, .pdf, .doc, .docx)",
            fg=GD.MAU_CHU_PHU,
        )

    def _xoa_form_ung_tuyen(self):
        for e in self.gs_entries.values():
            e.delete(0, tk.END)
        self.e_gs_kinh_nghiem.delete(0, tk.END)
        self.e_gs_kinh_nghiem.insert(0, "1")
        self._xoa_tep_cv()

    def _nop_ho_so_ung_tuyen(self):
        td_sel = self.cb_gs_trinh_do.get()
        mon_sel = self.cb_gs_mon.get()
        khoi_sel = self.cb_gs_khoi.get()
        loai_mc_sel = self.cb_gs_loai_mc.get()

        ma_mon = ""
        if mon_sel and not mon_sel.startswith("("):
            ma_mon = mon_sel.split(" - ")[0].strip()
        ma_khoi = ""
        if khoi_sel and not khoi_sel.startswith("Toàn cấp"):
            ma_khoi = khoi_sel.split(" - ")[0].strip()

        du_lieu = {
            "ho_ten_gia_su": self.gs_entries["ho_ten_gia_su"].get().strip(),
            "so_dien_thoai": self.gs_entries["so_dien_thoai"].get().strip(),
            "email": self.gs_entries["email"].get().strip(),
            "cccd": self.gs_entries["cccd"].get().strip(),
            "truong_dao_tao": self.gs_entries["truong_dao_tao"].get().strip(),
            "chuyen_nganh": self.gs_entries["chuyen_nganh"].get().strip(),
            "trinh_do": td_sel.split(" - ")[0].strip() if td_sel else "cu_nhan_su_pham",
            "kinh_nghiem_nam": self.e_gs_kinh_nghiem.get().strip() or "1",
            "ma_mon": ma_mon,
            "ma_khoi": ma_khoi,
            "minh_chung_loai": loai_mc_sel.split(" - ")[0].strip() if loai_mc_sel else "bang_cap",
            "minh_chung_ten_tep": self._tep_cv_duoc_chon["ten_tep"] if self._tep_cv_duoc_chon else "",
            "minh_chung_b64": self._tep_cv_duoc_chon["b64"] if self._tep_cv_duoc_chon else "",
        }
        kq = self._controller.ung_tuyen_gia_su(du_lieu)
        if not kq.get("thanh_cong"):
            messagebox.showerror("Chưa thể nộp hồ sơ", kq.get("thong_bao") or "Kiểm tra lại dữ liệu.", parent=self._khung_cha)
            return

        dl = kq.get("du_lieu") or {}
        self._xoa_form_ung_tuyen()
        self.tai_du_lieu()
        self._hien_ket_qua_thanh_cong(
            tieu_de="Nộp Hồ Sơ Ứng Tuyển Thành Công",
            thong_bao=kq.get("thong_bao", ""),
            ma_ho_so=f"Mã hồ sơ ứng viên: {dl.get('ma_gia_su', '-')}",
            ten_dn=dl.get("ten_dang_nhap"),
            ghi_chu_cap_tk="Tài khoản giảng dạy sẽ được bộ phận QLGS cấp sau khi kiểm tra hồ sơ, dạy thử và duyệt chính thức.",
        )

    # =========================================================================
    # POPUP XÁC NHẬN & ĐIỀU HƯỚNG QUAY LẠI ĐĂNG NHẬP
    # =========================================================================
    def _quay_lai_dang_nhap(self, ten_dn: str = ""):
        if callable(self._ham_quay_lai_dn):
            self._ham_quay_lai_dn(ten_dn)

    def _hien_ket_qua_thanh_cong(
        self, tieu_de: str, thong_bao: str, ma_ho_so: str,
        ten_dn: str | None = None, ghi_chu_cap_tk: str = "",
    ):
        cs = tk.Toplevel(self._khung_cha)
        cs.title(tieu_de)
        cs.configure(bg=_BG_CARD)
        cs.grab_set()

        khung = tk.Frame(cs, bg=_BG_CARD, padx=24, pady=20)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            khung, text=f"✓ {tieu_de}", font=(GD.FONT_CHINH, 13, "bold"),
            fg=GD.MAU_XANH_LA, bg=_BG_CARD,
        ).pack(anchor=tk.W, pady=(0, 6))
        tk.Label(
            khung, text=thong_bao, font=(GD.FONT_CHINH, 10),
            fg=GD.MAU_CHU_CHINH, bg=_BG_CARD, wraplength=440, justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(0, 8))
        tk.Label(
            khung, text=ma_ho_so, font=(GD.FONT_CHINH, 10, "bold"),
            fg=_TIM_DAM, bg=_BG_CARD,
        ).pack(anchor=tk.W, pady=(0, 10))

        box = tk.Frame(
            khung, bg=_BG_PHU, padx=14, pady=10,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        box.pack(fill=tk.X, pady=(0, 14))
        if ten_dn:
            tk.Label(
                box, text="Tài khoản tra cứu đã có từ trước:",
                font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU,
            ).pack(anchor=tk.W)
            tk.Label(
                box, text=f"• Tên đăng nhập: {ten_dn}",
                font=(GD.FONT_CHINH, 10, "bold"), fg=_TIM_DAM, bg=_BG_PHU,
            ).pack(anchor=tk.W, pady=(3, 0))
        else:
            tk.Label(
                box, text="Quy trình cấp tài khoản & Tra cứu lịch hẹn:",
                font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=_BG_PHU,
            ).pack(anchor=tk.W)
            tk.Label(
                box,
                text=(ghi_chu_cap_tk or "Tài khoản sẽ được cấp sau khi hoàn tất xét duyệt.")
                + "\n• Dùng Mã hồ sơ + SĐT ở tab 'Tra cứu Hồ sơ & Lịch Hẹn' để xem lịch phỏng vấn / tiến độ xử lý.",
                font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=_BG_PHU,
                wraplength=420, justify=tk.LEFT,
            ).pack(anchor=tk.W, pady=(3, 0))

        hang = tk.Frame(khung, bg=_BG_CARD)
        hang.pack(fill=tk.X)
        if not self._che_do_noi_bo and callable(self._ham_quay_lai_dn) and ten_dn:
            self._tao_nut_bo_goc(
                hang, text="Đăng nhập ngay", icon_name="lock",
                command=lambda: (cs.destroy(), self._quay_lai_dang_nhap(ten_dn)),
                mau_nen=_TIM_DAM, mau_hover=_TIM_HOVER, mau_chu="#FFFFFF",
                bg_cha=_BG_CARD, cao=34, font_size=9,
            ).pack(side=tk.RIGHT)
        self._tao_nut_bo_goc(
            hang, text="Đóng", command=cs.destroy,
            mau_nen="#E2E8F0", mau_hover="#CBD5E1", mau_chu=GD.MAU_CHU_CHINH,
            bg_cha=_BG_CARD, cao=34, font_size=9,
        ).pack(side=tk.RIGHT, padx=(0, 8))

        GD.can_giua_cua_so(cs, 500)
