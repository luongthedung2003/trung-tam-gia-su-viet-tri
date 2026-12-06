# =============================================================================
# CLIENT VIEW: GIÁM ĐỐC ĐIỀU HÀNH & 8 BIỂU ĐỒ QUẢN TRỊ - MAN_HINH_DIEU_HANH.PY
# Đủ 9 thao tác lá (P8):
#   - Dashboard điều hành: Theo dõi tổng quan hoạt động trung tâm + Duyệt bảng lương
#   - 8 Biểu đồ quản trị (menu con riêng biệt): Học viên, Gia sư, Lớp học,
#     Giảng dạy, Học phí & Công nợ, Thù lao, Hiệu suất GS, Phân công
# =============================================================================

import math
import os
import queue
import sys
import threading
import tkinter as tk
from tkinter import font as tkfont, messagebox, ttk
from PIL import Image, ImageDraw, ImageFont, ImageTk

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.tai_chinh_giam_doc_controller import TaiChinhGiamDocController
from client.utils import giao_dien as GD
from client.utils.bang_hanh_dong import BangCoHanhDong
from client.utils.bieu_tuong import _ve_icon_pil, lay_icon

_VIEN_NHAT = "#E4E2F5"
_BG_PHU = "#F8F7FF"
_CHU_INDIGO = "#1E1B4B"
_TIM_DAM = "#4C1D95"
_TIM_HOVER = "#3B0764"

_NHAN_DEP = {
    # Môn học
    "TOAN": "Toán Học",
    "VAN": "Ngữ Văn",
    "ANH": "Tiếng Anh",
    "LY": "Vật Lý",
    "HOA": "Hóa Học",
    "SINH": "Sinh Học",
    # Khối lớp
    "CAP_1": "Tiểu học (L1–5)",
    "THCS_6": "Khối 6 THCS",
    "THCS_7": "Khối 7 THCS",
    "THCS_8": "Khối 8 THCS",
    "THCS_9": "Khối 9 (Ôn 10)",
    "LOP_10": "Khối 10 THPT",
    "LOP_11": "Khối 11 THPT",
    "LOP_12": "Khối 12 & Luyện Thi",
    # Trình độ gia sư
    "sinh_vien": "Sinh viên ĐH",
    "cu_nhan_su_pham": "Cử nhân Sư phạm",
    "thac_si": "Thạc sĩ / NCS",
    "giao_vien_truong": "Giáo viên trường",
    # Trạng thái buổi dạy / hóa đơn / lương / phân công
    "da_hoan_thanh": "Đã hoàn thành",
    "sap_dien_ra": "Sắp diễn ra",
    "da_huy": "Đã hủy",
    "nghi_day_bu": "Nghỉ / Dạy bù",
    "chua_thanh_toan": "Chưa thanh toán",
    "thanh_toan_mot_phan": "Đóng một phần",
    "da_thanh_toan": "Đã thanh toán",
    "qua_han": "Quá hạn",
    "cho_ke_toan_lap": "KT đang lập",
    "cho_giam_doc_duyet": "Chờ GĐ duyệt",
    "da_duyet": "Đã duyệt",
    "da_chi_tra": "Đã chi trả",
    "cho_xac_nhan": "Chờ GS xác nhận",
    "da_nhan": "Đã nhận lớp",
    "dang_day": "Đang giảng dạy",
    "tu_choi": "Từ chối",
    "ket_thuc": "Đã kết thúc",
}


def _hex_rgb(mau_hex: str) -> tuple[int, int, int]:
    h = mau_hex.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _tai_font_pil(size: int, bold: bool = False):
    candidates = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold
        else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _tao_anh_nut_pill(
    rong: int, cao: int, ban_kinh: int,
    mau_nen_ngoai: str, mau_ruot: str,
    icon_pil: Image.Image | None = None, icon_x: int = 12,
) -> ImageTk.PhotoImage:
    s = 4
    anh = Image.new("RGBA", (rong * s, cao * s), _hex_rgb(mau_nen_ngoai) + (255,))
    draw = ImageDraw.Draw(anh)
    draw.rounded_rectangle(
        (0, 0, rong * s - 1, cao * s - 1),
        radius=ban_kinh * s,
        fill=_hex_rgb(mau_ruot) + (255,),
    )
    anh = anh.resize((rong, cao), Image.Resampling.LANCZOS)
    if icon_pil is not None:
        anh.paste(icon_pil, (max(8, icon_x), (cao - icon_pil.height) // 2), icon_pil)
    return ImageTk.PhotoImage(anh)


class ManHinhDashboardDieuHanh:
    """Dashboard điều hành tổng quan & Phê duyệt bảng lương (Giám Đốc P8)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = TaiChinhGiamDocController(ket_noi)
        self._hang_doi: queue.Queue = queue.Queue()
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        hang1 = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        hang1.pack(fill=tk.X, pady=(0, 12))
        self.lbl_hv = self._tao_the(hang1, "graduation", "Học viên đang học", "0", GD.PASTEL_TIM, "#5B21B6", 12)
        self.lbl_gs = self._tao_the(hang1, "user", "Gia sư chính thức", "0", GD.PASTEL_XANH, "#0369A1", 12)
        self.lbl_lop = self._tao_the(hang1, "book", "Lớp đang hoạt động", "0", GD.PASTEL_VANG, "#B45309", 0)

        hang2 = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        hang2.pack(fill=tk.X, pady=(0, 14))
        self.lbl_thu = self._tao_the(hang2, "wallet", "Doanh thu đã thu", "0đ", "#DCFCE7", "#15803D", 12)
        self.lbl_no = self._tao_the(hang2, "clipboard", "Công nợ phải thu", "0đ", GD.PASTEL_HONG, "#BE185D", 12)
        self.lbl_luong = self._tao_the(hang2, "award", "Tổng quỹ thù lao GS", "0đ", GD.PASTEL_TIM, "#5B21B6", 0)

        cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        cc.pack(fill=tk.X, pady=(0, 10))
        khung_td = tk.Frame(cc, bg=GD.MAU_CARD)
        khung_td.pack(side=tk.LEFT)
        ico_bl = lay_icon("clipboard", size=18, mau=GD.MAU_TIM_CHINH)
        lbl_ico_bl = tk.Label(khung_td, image=ico_bl, bg=GD.MAU_CARD)
        lbl_ico_bl._icon_ref = ico_bl
        lbl_ico_bl.pack(side=tk.LEFT, padx=(0, 8))
        tk.Label(
            khung_td, text="Bảng lương gia sư & Phê duyệt Giám đốc",
            font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD,
        ).pack(side=tk.LEFT)
        GD.tao_nut(
            cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6,
        ).pack(side=tk.RIGHT)

        card = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=12,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        card.pack(fill=tk.BOTH, expand=True)
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=[
                {"ten": "Mã BL", "weight": 1, "minsize": 90, "anchor": tk.CENTER},
                {"ten": "Gia sư", "weight": 2, "minsize": 150, "anchor": tk.W},
                {"ten": "Tháng", "weight": 1, "minsize": 75, "anchor": tk.CENTER},
                {"ten": "Số buổi", "weight": 1, "minsize": 70, "anchor": tk.CENTER},
                {"ten": "Tổng thù lao", "weight": 1, "minsize": 105, "anchor": tk.CENTER},
                {"ten": "Thực lĩnh", "weight": 1, "minsize": 105, "anchor": tk.CENTER},
                {"ten": "Trạng thái", "weight": 1, "minsize": 125, "anchor": tk.CENTER},
                {"ten": "Ngày duyệt", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            ],
            rong_thao_tac=230,
            cac_nut=[
                {
                    "text": "Duyệt lương",
                    "icon": "check",
                    "mau_nen": "#DCFCE7",
                    "mau_chu": "#15803D",
                    "hien_khi": lambda bl: bl.get("trang_thai") == "cho_giam_doc_duyet",
                    "on_click": lambda _i, bl: self._duyet_luong(bl.get("ma_bang_luong")),
                },
                {
                    "text": "Trả lại KT",
                    "icon": "x",
                    "mau_nen": "#FEF3C7",
                    "mau_chu": "#B45309",
                    "hien_khi": lambda bl: bl.get("trang_thai") == "cho_giam_doc_duyet",
                    "on_click": lambda _i, bl: self._tra_lai_luong(bl),
                },
            ],
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

    def _tao_the(self, cha, icon_name, td, gt, badge_bg, mau, padx_r):
        the = tk.Frame(cha, bg=GD.MAU_CARD, highlightbackground=_VIEN_NHAT, highlightthickness=1)
        the.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, padx_r))
        tk.Frame(the, bg=mau, width=4).pack(side=tk.LEFT, fill=tk.Y)
        noi_dung = tk.Frame(the, bg=GD.MAU_CARD, padx=16, pady=14)
        noi_dung.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        hang_tren = tk.Frame(noi_dung, bg=GD.MAU_CARD)
        hang_tren.pack(fill=tk.X)
        badge = tk.Frame(hang_tren, bg=badge_bg, padx=7, pady=7)
        badge.pack(side=tk.LEFT, padx=(0, 10))
        ico = lay_icon(icon_name, size=18, mau=mau)
        lbl_i = tk.Label(badge, image=ico, bg=badge_bg)
        lbl_i._icon_ref = ico
        lbl_i.pack()
        tk.Label(hang_tren, text=td, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)

        lbl = tk.Label(noi_dung, text=gt, font=(GD.FONT_CHINH, 18, "bold"), fg=_CHU_INDIGO, bg=GD.MAU_CARD)
        lbl.pack(anchor=tk.W, pady=(8, 0))
        return lbl

    def tai_du_lieu(self):
        def _tai():
            kq_tk = self._controller.lay_thong_ke_dieu_hanh()
            kq_bl = self._controller.lay_bang_luong()
            self._hang_doi.put((kq_tk, kq_bl))

        threading.Thread(target=_tai, daemon=True).start()
        self._khung_cha.after(50, self._poll)

    def _poll(self):
        try:
            if not self._khung_cha.winfo_exists() or not self.bang.winfo_exists():
                return
        except tk.TclError:
            return
        try:
            kq_tk, kq_bl = self._hang_doi.get_nowait()
        except queue.Empty:
            self._khung_cha.after(60, self._poll)
            return
        self._cap_nhat(kq_tk, kq_bl)

    def _cap_nhat(self, kq_tk, kq_bl):
        try:
            if not self.lbl_hv.winfo_exists():
                return
        except tk.TclError:
            return
        tq = (kq_tk.get("du_lieu") or {}).get("tong_quan", {})
        self.lbl_hv.config(text=str(tq.get("tong_hv", 0)))
        self.lbl_gs.config(text=str(tq.get("tong_gs", 0)))
        self.lbl_lop.config(text=str(tq.get("tong_lop", 0)))
        self.lbl_thu.config(text=f"{tq.get('doanh_thu_da_thu', 0):,.0f}đ")
        self.lbl_no.config(text=f"{tq.get('cong_no_phai_thu', 0):,.0f}đ")
        self.lbl_luong.config(text=f"{tq.get('quy_luong_gs', 0):,.0f}đ")

        ds_bl = kq_bl.get("du_lieu") or []
        nhan_bl = {
            "cho_ke_toan_lap": "KT đang lập lại",
            "cho_giam_doc_duyet": "Chờ GĐ duyệt",
            "da_duyet": "Đã duyệt",
            "da_thanh_toan": "Đã chi trả",
            "da_chi_tra": "Đã chi trả",
        }
        if self.bang.winfo_exists():
            self.bang.nap_du_lieu(
                ds_bl,
                row_ids=[bl["ma_bang_luong"] for bl in ds_bl],
                values_fn=lambda bl: (
                    bl["ma_bang_luong"], bl["ho_ten_gia_su"], bl["thang_nam"], bl["tong_so_buoi_day"],
                    f"{bl['tong_thu_lao']:,.0f}đ", f"{bl['thuc_linh']:,.0f}đ",
                    nhan_bl.get(bl["trang_thai"], bl["trang_thai"]), bl.get("ngay_duyet") or "-",
                ),
            )

    def _duyet_luong(self, ma_bl=None):
        if not ma_bl:
            sel = self.bang.selection()
            ma_bl = sel[0] if sel else None
        if not ma_bl:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn 1 bảng lương để phê duyệt.")
            return
        kq = self._controller.duyet_bang_luong(ma_bl)
        messagebox.showinfo("Kết quả", kq["thong_bao"])
        self.tai_du_lieu()

    def _tra_lai_luong(self, bl: dict):
        if not bl:
            return
        ma_bl = bl.get("ma_bang_luong")
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Trả lại bảng lương — {ma_bl}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            khung, text=f"Trả lại {ma_bl} ({bl.get('ho_ten_gia_su')}) cho Kế toán tính lại",
            font=(GD.FONT_CHINH, 11, "bold"), fg="#B45309", bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 8))
        tk.Label(
            khung, text="Lý do cần đối soát / tính lại (*)",
            font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W)
        o_ly_do = ttk.Entry(khung)
        o_ly_do.pack(fill=tk.X, pady=(4, 14))

        def _luu():
            ly_do = o_ly_do.get().strip()
            if not ly_do:
                messagebox.showwarning("Thiếu lý do", "Vui lòng nhập lý do để Kế toán chỉnh sửa chính xác.", parent=cs)
                return
            kq = self._controller.duyet_bang_luong(ma_bl, chap_nhan=False, ghi_chu=ly_do)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(
            khung, text="Xác nhận Trả lại Kế toán", icon="x", command=_luu,
            mau_nen="#D97706", mau_chu=GD.MAU_CHU_TRANG, pady=10,
        ).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 440)


class ManHinhBieuDoQuanTri:
    """Thống kê & 8 Biểu đồ quản trị hiện đại (render khử răng cưa + Donut tỷ trọng + Chi tiết)."""

    DANH_SACH_BIEU_DO = [
        ("bieu_do_hoc_vien",     "Biểu đồ Học viên theo Khối",     "Phân bổ số lượng học viên đang học theo từng khối / cấp lớp",       "Học viên"),
        ("bieu_do_gia_su",       "Biểu đồ Gia sư theo Trình độ",   "Cơ cấu đội ngũ gia sư theo bằng cấp và trình độ chuyên môn",      "Gia sư"),
        ("bieu_do_lop_hoc",      "Biểu đồ Lớp học theo Môn",       "Số lượng lớp học đang vận hành theo từng bộ môn giảng dạy",       "Lớp"),
        ("bieu_do_giang_day",    "Biểu đồ Hoạt động giảng dạy",    "Tình trạng thực tế của các buổi học trong hệ thống",              "Buổi học"),
        ("bieu_do_hoc_phi",      "Biểu đồ Học phí & Công nợ",      "Tổng hợp giá trị hóa đơn học phí theo trạng thái thanh toán",     "VNĐ"),
        ("bieu_do_thu_lao",      "Biểu đồ Thù lao gia sư",         "Tổng hợp quỹ lương & thù lao thực lĩnh theo trạng thái duyệt",    "VNĐ"),
        ("bieu_do_hieu_suat_gs", "Biểu đồ Hiệu suất Gia sư",       "Điểm đánh giá chất lượng giảng dạy trung bình (CSAT) của gia sư", "Điểm"),
        ("bieu_do_phan_cong",    "Biểu đồ Tình hình phân công",    "Tỷ lệ phản hồi và trạng thái các lượt phân công gia sư",         "Lượt"),
    ]

    MAU_COT = ["#5B21B6", "#7C3AED", "#0284C7", "#059669", "#D97706", "#DB2777", "#6366F1"]
    MAU_NHAT = ["#EDE9FE", "#F3E8FF", "#E0F2FE", "#DCFCE7", "#FEF3C7", "#FCE7F3", "#E0E7FF"]

    def __init__(self, khung_cha: tk.Frame, ket_noi, chi_muc_bieu_do: int = 0):
        self._khung_cha = khung_cha
        self._controller = TaiChinhGiamDocController(ket_noi)
        self._du_lieu = {}
        self._chi_muc = max(0, min(chi_muc_bieu_do, len(self.DANH_SACH_BIEU_DO) - 1))
        self._anh_refs: list = []
        self._hang_doi: queue.Queue = queue.Queue()
        self._xay_dung_giao_dien()

    def _tao_nut_bo_goc(
        self, cha: tk.Widget, text: str, command: callable,
        mau_nen: str, mau_chu: str, mau_hover: str | None = None,
        bg_cha: str = GD.MAU_CARD, icon_name: str = "", cao: int = 34, font_size: int = 9,
    ) -> tk.Button:
        fnt = tkfont.Font(family=GD.FONT_CHINH, size=font_size, weight="bold")
        chu_hien = f"     {text}" if icon_name else text
        tw = fnt.measure(chu_hien)
        w = tw + 30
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
        khoa, tieu_de, mo_ta, _don_vi = self.DANH_SACH_BIEU_DO[self._chi_muc]

        # ── 1. BANNER TIÊU ĐỀ & NÚT CẬP NHẬT ──
        hdr_wrap = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        hdr_wrap.pack(fill=tk.X, pady=(0, 12))
        tk.Frame(hdr_wrap, bg=GD.MAU_TIM_NOI, width=5).pack(side=tk.LEFT, fill=tk.Y)

        hdr = tk.Frame(hdr_wrap, bg=GD.MAU_CARD, padx=18, pady=13)
        hdr.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        trai = tk.Frame(hdr, bg=GD.MAU_CARD)
        trai.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.lbl_ten_bd = tk.Label(
            trai, text=tieu_de, font=(GD.FONT_CHINH, 14, "bold"),
            fg=_CHU_INDIGO, bg=GD.MAU_CARD,
        )
        self.lbl_ten_bd.pack(anchor=tk.W)
        self.lbl_mo_ta_bd = tk.Label(
            trai, text=mo_ta, font=(GD.FONT_CHINH, 9),
            fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD,
        )
        self.lbl_mo_ta_bd.pack(anchor=tk.W, pady=(2, 0))

        self._tao_nut_bo_goc(
            hdr, text="Cập nhật số liệu", icon_name="refresh",
            command=self.tai_du_lieu,
            mau_nen="#EEF2FF", mau_hover="#E0E7FF", mau_chu=_TIM_DAM,
            bg_cha=GD.MAU_CARD, cao=34, font_size=9,
        ).pack(side=tk.RIGHT)

        # ── 2. 3 THẺ TÓM TẮT NHANH CỦA BIỂU ĐỒ ──
        khung_kpi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        khung_kpi.pack(fill=tk.X, pady=(0, 12))
        for c in range(3):
            khung_kpi.grid_columnconfigure(c, weight=1, uniform="bd_kpi")

        self._kpi_labels = []
        for idx, (td_k, mau_k, nen_k, ico_k) in enumerate([
            ("Tổng giá trị / số lượng", "#5B21B6", "#EDE9FE", "chart"),
            ("Nhóm dẫn đầu cao nhất", "#059669", "#DCFCE7", "award"),
            ("Số danh mục phân tích", "#0284C7", "#E0F2FE", "layers"),
        ]):
            card = tk.Frame(
                khung_kpi, bg=GD.MAU_CARD,
                highlightbackground=_VIEN_NHAT, highlightthickness=1,
            )
            card.grid(row=0, column=idx, sticky="nsew", padx=(0, 0 if idx == 2 else 12))
            tk.Frame(card, bg=mau_k, height=3).pack(fill=tk.X)
            ruot = tk.Frame(card, bg=GD.MAU_CARD, padx=16, pady=12)
            ruot.pack(fill=tk.BOTH, expand=True)

            top_k = tk.Frame(ruot, bg=GD.MAU_CARD)
            top_k.pack(fill=tk.X)
            tk.Label(top_k, text=td_k, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            bg_ico = tk.Frame(top_k, bg=nen_k, padx=6, pady=5)
            bg_ico.pack(side=tk.RIGHT)
            ic = lay_icon(ico_k, size=15, mau=mau_k)
            li = tk.Label(bg_ico, image=ic, bg=nen_k)
            li._icon_ref = ic
            li.pack()

            lbl_v = tk.Label(ruot, text="...", font=(GD.FONT_CHINH, 16, "bold"), fg=_CHU_INDIGO, bg=GD.MAU_CARD)
            lbl_v.pack(anchor=tk.W, pady=(4, 0))
            lbl_s = tk.Label(ruot, text="", font=(GD.FONT_CHINH, 8), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD)
            lbl_s.pack(anchor=tk.W)
            self._kpi_labels.append((lbl_v, lbl_s))

        # ── 3. KHU VỰC BIỂU ĐỒ CỘT (TRÁI) & DONUT + CHI TIẾT (PHẢI) ──
        khung_chinh = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        khung_chinh.pack(fill=tk.BOTH, expand=True)
        khung_chinh.grid_columnconfigure(0, weight=7, uniform="bd_main")
        khung_chinh.grid_columnconfigure(1, weight=4, uniform="bd_main")

        # Trái: Biểu đồ cột mượt
        card_cv = tk.Frame(
            khung_chinh, bg=GD.MAU_CARD, padx=18, pady=14,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        card_cv.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(
            card_cv, text="Biểu đồ phân bố trực quan",
            font=(GD.FONT_CHINH, 11, "bold"), fg=_CHU_INDIGO, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 6))

        self.lbl_bieu_do_cot = tk.Label(card_cv, bg=GD.MAU_CARD, bd=0, highlightthickness=0)
        self.lbl_bieu_do_cot.pack(fill=tk.BOTH, expand=True)
        self.lbl_bieu_do_cot.bind("<Configure>", lambda _e: self._ve_bieu_do_chi_tiet())

        # Phải: Donut tỷ trọng + danh sách progress từng danh mục
        card_tb = tk.Frame(
            khung_chinh, bg=GD.MAU_CARD, padx=16, pady=14,
            highlightbackground=_VIEN_NHAT, highlightthickness=1,
        )
        card_tb.grid(row=0, column=1, sticky="nsew")
        tk.Label(
            card_tb, text="Tỷ trọng & Chi tiết số liệu",
            font=(GD.FONT_CHINH, 11, "bold"), fg=_CHU_INDIGO, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 6))

        self.lbl_donut = tk.Label(card_tb, bg=GD.MAU_CARD, bd=0, highlightthickness=0)
        self.lbl_donut.pack(pady=(2, 8))

        self._khung_chi_tiet = tk.Frame(card_tb, bg=GD.MAU_CARD)
        self._khung_chi_tiet.pack(fill=tk.BOTH, expand=True)

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_thong_ke_dieu_hanh()
            self._hang_doi.put(kq)

        threading.Thread(target=_tai, daemon=True).start()
        self._khung_cha.after(50, self._poll)

    def _poll(self):
        try:
            if not self._khung_cha.winfo_exists() or not self.lbl_bieu_do_cot.winfo_exists():
                return
        except tk.TclError:
            return
        try:
            kq = self._hang_doi.get_nowait()
        except queue.Empty:
            self._khung_cha.after(60, self._poll)
            return
        self._nap(kq)

    def _nap(self, kq):
        self._du_lieu = kq.get("du_lieu") or {}
        self._ve_bieu_do_chi_tiet()

    @staticmethod
    def _dinh_dang_so(val: float, don_vi: str) -> str:
        if don_vi == "VNĐ":
            return f"{val:,.0f}đ"
        if don_vi == "Điểm":
            return f"{val:.1f}/10"
        return f"{int(round(val)):,}" if abs(val - round(val)) < 1e-6 else f"{val:.1f}"

    @staticmethod
    def _nhan_dep(raw) -> str:
        s = str(raw or "").strip()
        if s in _NHAN_DEP:
            return f"{_NHAN_DEP[s]} ({s})" if s.isupper() and len(s) <= 6 else _NHAN_DEP[s]
        return s or "Khác"

    def _ve_bieu_do_chi_tiet(self):
        try:
            if not self.lbl_bieu_do_cot.winfo_exists():
                return
        except tk.TclError:
            return

        khoa, tieu_de, mo_ta, don_vi = self.DANH_SACH_BIEU_DO[self._chi_muc]
        self.lbl_ten_bd.config(text=tieu_de)
        self.lbl_mo_ta_bd.config(text=mo_ta)
        ds_tho = self._du_lieu.get(khoa, [])

        ds = []
        for d in ds_tho:
            ds.append({
                "nhan": self._nhan_dep(d.get("nhan")),
                "gia_tri": float(d.get("gia_tri") or 0),
            })

        tong = sum(d["gia_tri"] for d in ds)
        if don_vi == "Điểm" and ds:
            tb_diem = tong / len(ds)
            self._kpi_labels[0][0].config(text=f"{tb_diem:.1f} / 10")
            self._kpi_labels[0][1].config(text=f"Điểm trung bình {len(ds)} gia sư")
        else:
            self._kpi_labels[0][0].config(text=self._dinh_dang_so(tong, don_vi) if ds else "0")
            self._kpi_labels[0][1].config(text=f"Đơn vị tính: {don_vi}")

        if ds:
            top_item = max(ds, key=lambda x: x["gia_tri"])
            ty_le_top = (top_item["gia_tri"] / tong * 100) if tong > 0 and don_vi != "Điểm" else 0
            self._kpi_labels[1][0].config(text=top_item["nhan"][:22])
            self._kpi_labels[1][1].config(
                text=f"{self._dinh_dang_so(top_item['gia_tri'], don_vi)}"
                + (f" ({ty_le_top:.1f}%)" if don_vi != "Điểm" and tong > 0 else "")
            )
        else:
            self._kpi_labels[1][0].config(text="-")
            self._kpi_labels[1][1].config(text="Chưa có dữ liệu")

        self._kpi_labels[2][0].config(text=f"{len(ds)} nhóm")
        self._kpi_labels[2][1].config(text="Dữ liệu tổng hợp trực tiếp từ Server")

        # Vẽ biểu đồ cột + Donut bằng Pillow (2x supersampling chống răng cưa)
        self._anh_bd_cot = self._render_bieu_do_cot(ds, don_vi)
        self.lbl_bieu_do_cot.config(image=self._anh_bd_cot)

        self._anh_donut = self._render_donut(ds, tong, don_vi)
        self.lbl_donut.config(image=self._anh_donut)

        self._ve_danh_sach_chi_tiet(ds, tong, don_vi)

    def _render_bieu_do_cot(self, ds: list[dict], don_vi: str) -> ImageTk.PhotoImage:
        w = max(self.lbl_bieu_do_cot.winfo_width(), 540)
        h = max(self.lbl_bieu_do_cot.winfo_height(), 320)
        if w < 100:
            w, h = 580, 340
        s = 2
        W, H = w * s, h * s
        im = Image.new("RGBA", (W, H), (255, 255, 255, 255))
        d = ImageDraw.Draw(im)

        f_axis = _tai_font_pil(11 * s, bold=False)
        f_val = _tai_font_pil(11 * s, bold=True)
        f_lbl = _tai_font_pil(11 * s, bold=False)

        if not ds:
            d.text((W // 2, H // 2), "Chưa có dữ liệu thống kê", fill=(100, 116, 139, 255), font=f_val, anchor="mm")
            return ImageTk.PhotoImage(im.resize((w, h), Image.Resampling.LANCZOS))

        max_raw = max(x["gia_tri"] for x in ds) or 1.0
        # Tạo mốc trục Y đẹp (nguyên cho đếm số lượng, 10 cho Điểm, bội số tròn cho tiền)
        if don_vi == "Điểm":
            y_max = 10.0
            so_buoc = 5
        elif max_raw <= 10 and don_vi != "VNĐ":
            y_max = float(max(4, math.ceil(max_raw)))
            so_buoc = int(min(5, y_max))
            if so_buoc < 2:
                so_buoc = 2
        else:
            y_max = max_raw * 1.15
            so_buoc = 4

        pad_l, pad_r, pad_t, pad_b = 76 * s, 28 * s, 32 * s, 56 * s
        chart_w = max(80, W - pad_l - pad_r)
        chart_h = max(80, H - pad_t - pad_b)

        # Vẽ đường lưới ngang mờ thanh lịch
        for i in range(so_buoc + 1):
            y = pad_t + chart_h * i / so_buoc
            val_moc = y_max * (so_buoc - i) / so_buoc
            if don_vi == "VNĐ":
                txt_moc = f"{val_moc / 1_000_000:.1f}M" if val_moc >= 1_000_000 else f"{val_moc / 1_000:.0f}k" if val_moc >= 1000 else f"{val_moc:.0f}"
            elif don_vi == "Điểm":
                txt_moc = f"{val_moc:.0f}"
            else:
                txt_moc = f"{val_moc:,.0f}" if abs(val_moc - round(val_moc)) < 1e-6 else f"{val_moc:.1f}"

            mau_line = (203, 213, 225, 255) if i == so_buoc else (235, 238, 248, 255)
            d.line([(pad_l, y), (W - pad_r, y)], fill=mau_line, width=1 * s)
            d.text((pad_l - 10 * s, y), txt_moc, fill=(100, 116, 139, 255), font=f_axis, anchor="rm")

        n = len(ds)
        buoc = chart_w / n
        rong_cot = min(84 * s, buoc * 0.48)
        y_day = pad_t + chart_h

        for idx_c, item in enumerate(ds):
            cx = pad_l + buoc * (idx_c + 0.5)
            ti_le = min(1.0, item["gia_tri"] / y_max) if y_max > 0 else 0
            cao = max(6 * s, ti_le * chart_h) if item["gia_tri"] > 0 else 0
            x1, x2 = cx - rong_cot / 2, cx + rong_cot / 2
            y1 = y_day - cao

            # Thanh nền track pastel mờ phía sau
            mau_nen_cot = _hex_rgb(self.MAU_NHAT[idx_c % len(self.MAU_NHAT)]) + (120,)
            d.rounded_rectangle((x1, pad_t, x2, y_day), radius=10 * s, fill=mau_nen_cot)

            # Cột chính bo góc đầu tròn mượt
            if cao > 0:
                mau_cot = _hex_rgb(self.MAU_COT[idx_c % len(self.MAU_COT)]) + (255,)
                d.rounded_rectangle((x1, y1, x2, y_day), radius=min(10 * s, int(cao / 2)), fill=mau_cot)
                # Vuông hóa nhẹ 2 góc chân cột để bám sát trục đáy
                if cao > 10 * s:
                    d.rectangle((x1, y_day - 8 * s, x2, y_day), fill=mau_cot)

            gt_txt = self._dinh_dang_so(item["gia_tri"], don_vi)
            d.text((cx, max(12 * s, y1 - 12 * s)), gt_txt, fill=_hex_rgb(_CHU_INDIGO) + (255,), font=f_val, anchor="mb")

            nhan = item["nhan"]
            if len(nhan) > 18:
                nhan = nhan[:16] + "…"
            d.text((cx, y_day + 16 * s), nhan, fill=(71, 85, 105, 255), font=f_lbl, anchor="mt")

        return ImageTk.PhotoImage(im.resize((w, h), Image.Resampling.LANCZOS))

    def _render_donut(self, ds: list[dict], tong: float, don_vi: str) -> ImageTk.PhotoImage:
        size = 186
        s = 2
        S = size * s
        im = Image.new("RGBA", (S, S), (255, 255, 255, 255))
        d = ImageDraw.Draw(im)

        pad = 10 * s
        bbox = (pad, pad, S - pad, S - pad)
        if not ds or tong <= 0:
            d.ellipse(bbox, fill=(241, 245, 249, 255))
        else:
            goc_bd = -90.0
            for idx, item in enumerate(ds):
                goc_quet = (item["gia_tri"] / tong) * 360.0
                if goc_quet <= 0:
                    continue
                mau = _hex_rgb(self.MAU_COT[idx % len(self.MAU_COT)]) + (255,)
                d.pieslice(bbox, start=goc_bd, end=goc_bd + goc_quet, fill=mau, outline=(255, 255, 255, 255), width=2 * s)
                goc_bd += goc_quet

        # Khoét lỗ giữa tạo biểu đồ Donut hiện đại
        r_trong = int(S * 0.29)
        cx = cy = S // 2
        d.ellipse((cx - r_trong, cy - r_trong, cx + r_trong, cy + r_trong), fill=(255, 255, 255, 255))

        f_big = _tai_font_pil(14 * s, bold=True)
        f_sub = _tai_font_pil(9 * s, bold=False)
        if don_vi == "Điểm" and ds:
            center_val = f"{tong / len(ds):.1f}"
            center_sub = "Điểm TB"
        elif don_vi == "VNĐ" and tong >= 1_000_000:
            center_val = f"{tong / 1_000_000:.1f}M"
            center_sub = "Tổng VNĐ"
        else:
            center_val = self._dinh_dang_so(tong, don_vi) if ds else "0"
            center_sub = don_vi

        d.text((cx, cy - 6 * s), center_val, fill=_hex_rgb(_CHU_INDIGO) + (255,), font=f_big, anchor="mm")
        d.text((cx, cy + 12 * s), center_sub, fill=(100, 116, 139, 255), font=f_sub, anchor="mm")

        return ImageTk.PhotoImage(im.resize((size, size), Image.Resampling.LANCZOS))

    def _ve_danh_sach_chi_tiet(self, ds: list[dict], tong: float, don_vi: str):
        for w in self._khung_chi_tiet.winfo_children():
            w.destroy()
        if not ds:
            tk.Label(
                self._khung_chi_tiet, text="Chưa có dữ liệu chi tiết.",
                font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD,
            ).pack(pady=16)
            return

        for idx, item in enumerate(ds):
            mau = self.MAU_COT[idx % len(self.MAU_COT)]
            nen_badge = self.MAU_NHAT[idx % len(self.MAU_NHAT)]
            ty_le = (item["gia_tri"] / tong * 100) if tong > 0 else 0

            row = tk.Frame(self._khung_chi_tiet, bg=_BG_PHU if idx % 2 == 0 else "#FFFFFF", padx=10, pady=7)
            row.pack(fill=tk.X, pady=(0, 5))

            top_r = tk.Frame(row, bg=row.cget("bg"))
            top_r.pack(fill=tk.X)

            dot = tk.Frame(top_r, bg=mau, width=10, height=10)
            dot.pack(side=tk.LEFT, padx=(0, 8))
            dot.pack_propagate(False)

            tk.Label(
                top_r, text=item["nhan"], font=(GD.FONT_CHINH, 9, "bold"),
                fg=_CHU_INDIGO, bg=row.cget("bg"),
            ).pack(side=tk.LEFT)

            gt_txt = self._dinh_dang_so(item["gia_tri"], don_vi)
            if don_vi != "Điểm" and tong > 0:
                gt_txt = f"{gt_txt}  ({ty_le:.1f}%)"
            tk.Label(
                top_r, text=f" {gt_txt} ", font=(GD.FONT_CHINH, 8, "bold"),
                fg=mau, bg=nen_badge, pady=2,
            ).pack(side=tk.RIGHT)

            # Thanh progress nhỏ trực quan
            track = tk.Frame(row, bg="#E2E8F0", height=4)
            track.pack(fill=tk.X, pady=(5, 0))
            track.pack_propagate(False)
            ratio = min(1.0, (item["gia_tri"] / 10.0) if don_vi == "Điểm" else (ty_le / 100.0))
            if ratio > 0:
                tk.Frame(track, bg=mau, height=4).place(relx=0, rely=0, relwidth=max(0.03, ratio), relheight=1.0)
