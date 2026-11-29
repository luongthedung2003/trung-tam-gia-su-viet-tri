# =============================================================================
# WIDGET LỊCH TUẦN TRỰC QUAN - CLIENT/UTILS/BANG_LICH_TUAN.PY
# Mô tả: Component tái sử dụng hiển thị Lịch học / Lịch dạy / Lịch khả dụng
#        dạng lưới Tuần (Sáng / Chiều / Tối × Thứ 2 → Chủ nhật) với thẻ màu
#        hiện đại, thanh viền nhấn trái, lọc pill, cuộn dọc & điều hướng tuần.
# =============================================================================

import tkinter as tk
from tkinter import ttk
from datetime import date, datetime, timedelta
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from client.utils import giao_dien as GD
from client.utils.bieu_tuong import lay_icon


def xac_dinh_buoi(ma_ca: str = "", gio_bat_dau: str = "") -> str:
    """Quy đổi mã ca / giờ bắt đầu sang 3 khung: sang, chieu, toi."""
    ca = str(ma_ca or "").upper()
    if ca in ("CA1", "CA2"):
        return "sang"
    if ca in ("CA3", "CA4"):
        return "chieu"
    if ca in ("CA5", "CA6"):
        return "toi"
    if gio_bat_dau:
        try:
            gio = int(str(gio_bat_dau).split(":")[0])
            if gio < 12:
                return "sang"
            if gio < 18:
                return "chieu"
            return "toi"
        except Exception:
            pass
    return "toi"


class BangLichTuan(tk.Frame):
    """
    Lưới Thời khóa biểu theo tuần (Sáng / Chiều / Tối × Thứ 2 → Chủ nhật).
    Hỗ trợ 2 chế độ:
      - theo_ngay=True: Hiển thị ngày cụ thể và điều hướng tuần.
      - theo_ngay=False: Hiển thị lịch cố định theo Thứ trong tuần (Thứ 2..Chủ nhật).
    """

    THU_LIST = [
        ("thu_2", "Thứ 2"), ("thu_3", "Thứ 3"), ("thu_4", "Thứ 4"),
        ("thu_5", "Thứ 5"), ("thu_6", "Thứ 6"), ("thu_7", "Thứ 7"),
        ("chu_nhat", "Chủ nhật")
    ]
    BUOI_LIST = [("sang", "Sáng"), ("chieu", "Chiều"), ("toi", "Tối")]

    # (nền thẻ dịu, vạch nhấn / viền, chữ chính, chữ phụ)
    MAU_THE = {
        "xanh_duong": ("#EFF6FF", "#0284C7", "#0C4A6E", "#1E40AF"),
        "xanh_la":    ("#ECFDF5", "#10B981", "#064E3B", "#047857"),
        "xam":        ("#F1F5F9", "#64748B", "#0F172A", "#475569"),
        "vang":       ("#FFFBEB", "#D97706", "#78350F", "#B45309"),
        "do":         ("#FEF2F2", "#DC2626", "#7F1D1D", "#B91C1C"),
    }

    def __init__(self, master, tieu_de: str = "Lịch học theo tuần",
                 theo_ngay: bool = True, on_chon_the: callable = None):
        super().__init__(master, bg=GD.MAU_CARD, highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        self._tieu_de = tieu_de
        self._theo_ngay = theo_ngay
        self._on_chon_the = on_chon_the

        hom_nay = date.today()
        self._thu_2_hien_tai = hom_nay - timedelta(days=hom_nay.weekday())
        self._su_kien: list[dict] = []
        self._loc_hien_tai = "tat_ca"
        self._nut_loc: dict[str, tk.Button] = {}
        self._o_luoi: dict[tuple[str, str], tk.Frame] = {}
        self._lbl_thu: dict[str, tk.Label] = {}
        self._the_dang_chon_frame: tk.Frame | None = None
        self._wrap_labels: list[tk.Label] = []

        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        # ── Thanh điều khiển trên cùng ──
        thanh_tren = tk.Frame(self, bg=GD.MAU_CARD, padx=16, pady=10)
        thanh_tren.pack(fill=tk.X)

        khung_td = tk.Frame(thanh_tren, bg=GD.MAU_CARD)
        khung_td.pack(side=tk.LEFT, padx=(0, 16))
        ico_cal = lay_icon("calendar", size=18, mau=GD.MAU_TIM_CHINH)
        lbl_ico = tk.Label(khung_td, image=ico_cal, bg=GD.MAU_CARD)
        lbl_ico._icon_ref = ico_cal
        lbl_ico.pack(side=tk.LEFT, padx=(0, 8))
        tk.Label(
            khung_td, text=self._tieu_de,
            font=(GD.FONT_CHINH, 12, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD
        ).pack(side=tk.LEFT)

        # Bộ lọc dạng pill segment gọn đẹp
        khung_pill = tk.Frame(thanh_tren, bg="#F1F5F9", padx=3, pady=3)
        khung_pill.pack(side=tk.LEFT)
        for gia_tri, nhan in [("tat_ca", "Tất cả"), ("chinh", "Lịch học"), ("bu_nghi", "Nghỉ / Dạy bù")]:
            btn = tk.Button(
                khung_pill, text=nhan, font=(GD.FONT_CHINH, 9, "bold"),
                relief=tk.FLAT, bd=0, padx=10, pady=4, cursor="hand2",
                command=lambda gt=gia_tri: self._doi_bo_loc(gt)
            )
            btn.pack(side=tk.LEFT, padx=1)
            self._nut_loc[gia_tri] = btn
        self._cap_nhat_pill_loc()

        # Điều hướng tuần (nếu là lịch theo ngày)
        if self._theo_ngay:
            khung_nav = tk.Frame(thanh_tren, bg=GD.MAU_CARD)
            khung_nav.pack(side=tk.RIGHT)

            self.lbl_ngay_tuan = tk.Label(
                khung_nav, text="", font=(GD.FONT_CHINH, 9, "bold"),
                fg=GD.MAU_TIM_CHINH, bg=GD.MAU_TIM_NHAT, padx=12, pady=5
            )
            self.lbl_ngay_tuan.pack(side=tk.LEFT, padx=(0, 8))

            GD.tao_nut(khung_nav, text="Hiện tại", icon="calendar", icon_size=13,
                       command=self._ve_hom_nay, mau_nen="#0284C7", mau_chu="#FFFFFF",
                       font_size=9, padx=10, pady=5).pack(side=tk.LEFT, padx=2)
            GD.tao_nut(khung_nav, text="‹ Trở về", command=lambda: self._doi_tuan(-7),
                       mau_nen="#E0F2FE", mau_chu="#0369A1",
                       font_size=9, padx=10, pady=5).pack(side=tk.LEFT, padx=2)
            GD.tao_nut(khung_nav, text="Tiếp ›", command=lambda: self._doi_tuan(7),
                       mau_nen="#E0F2FE", mau_chu="#0369A1",
                       font_size=9, padx=10, pady=5).pack(side=tk.LEFT, padx=2)

        tk.Frame(self, bg=GD.MAU_VIEN, height=1).pack(fill=tk.X)

        # ── Khung cuộn dọc chứa Lưới 8 cột × 4 hàng ──
        khung_ngoai = tk.Frame(self, bg=GD.MAU_CARD)
        khung_ngoai.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self._canvas = tk.Canvas(khung_ngoai, bg=GD.MAU_CARD, highlightthickness=0)
        cuon_doc = ttk.Scrollbar(khung_ngoai, orient=tk.VERTICAL, command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=cuon_doc.set)
        cuon_doc.pack(side=tk.RIGHT, fill=tk.Y)
        self._canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        khung_luoi = tk.Frame(self._canvas, bg="#CBD5E1")
        self._win_id = self._canvas.create_window((0, 0), window=khung_luoi, anchor="nw")

        def _cap_nhat_kich_thuoc(e):
            rong = e.width
            cao_req = max(khung_luoi.winfo_reqheight(), e.height)
            self._canvas.itemconfig(self._win_id, width=rong, height=cao_req)
            self._canvas.configure(scrollregion=self._canvas.bbox("all"))
            wrap_moi = max(110, int((rong - 90) / 7) - 24)
            for lbl in self._wrap_labels:
                if lbl.winfo_exists():
                    lbl.config(wraplength=wrap_moi)

        def _cap_nhat_scroll(_e=None):
            self._canvas.configure(scrollregion=self._canvas.bbox("all"))

        self._canvas.bind("<Configure>", _cap_nhat_kich_thuoc)
        khung_luoi.bind("<Configure>", _cap_nhat_scroll)

        khung_luoi.grid_columnconfigure(0, minsize=78, weight=0)
        for col_idx in range(1, 8):
            khung_luoi.grid_columnconfigure(col_idx, weight=1, uniform="day")

        # Header cột 0: Ca học
        o_ca = tk.Frame(khung_luoi, bg="#F8FAFC", padx=6, pady=9)
        o_ca.grid(row=0, column=0, sticky="nsew", padx=(1, 1), pady=(1, 1))
        tk.Label(o_ca, text="Ca học", font=(GD.FONT_CHINH, 9, "bold"),
                 fg="#475569", bg="#F8FAFC").pack(expand=True)

        # Header 7 thứ
        for col_idx, (ma_thu, ten_thu) in enumerate(self.THU_LIST, start=1):
            o_hd = tk.Frame(khung_luoi, bg="#F8FAFC", padx=4, pady=7)
            o_hd.grid(row=0, column=col_idx, sticky="nsew", padx=(0, 1), pady=(1, 1))
            lbl = tk.Label(o_hd, text=ten_thu, font=(GD.FONT_CHINH, 9, "bold"),
                           fg="#0369A1", bg="#F8FAFC", justify=tk.CENTER)
            lbl.pack(expand=True)
            self._lbl_thu[ma_thu] = lbl

        # 3 hàng Sáng / Chiều / Tối
        for row_idx, (ma_buoi, ten_buoi) in enumerate(self.BUOI_LIST, start=1):
            khung_luoi.grid_rowconfigure(row_idx, weight=1, minsize=108)

            o_ten_buoi = tk.Frame(khung_luoi, bg="#FEFCE8", padx=6, pady=6)
            o_ten_buoi.grid(row=row_idx, column=0, sticky="nsew", padx=(1, 1), pady=(0, 1))
            tk.Label(o_ten_buoi, text=ten_buoi, font=(GD.FONT_CHINH, 10, "bold"),
                     fg="#854D0E", bg="#FEFCE8").pack(expand=True)

            for col_idx, (ma_thu, _) in enumerate(self.THU_LIST, start=1):
                o_cell = tk.Frame(khung_luoi, bg="#FFFFFF", padx=4, pady=4)
                o_cell.grid(row=row_idx, column=col_idx, sticky="nsew", padx=(0, 1), pady=(0, 1))
                self._o_luoi[(ma_buoi, ma_thu)] = o_cell

        self._cap_nhat_tieu_de_ngay()

    def _cap_nhat_pill_loc(self):
        for gt, btn in self._nut_loc.items():
            if gt == self._loc_hien_tai:
                btn.config(bg=GD.MAU_CARD, fg=GD.MAU_TIM_CHINH)
            else:
                btn.config(bg="#F1F5F9", fg=GD.MAU_CHU_PHU)

    def _doi_bo_loc(self, gia_tri: str):
        self._loc_hien_tai = gia_tri
        self._cap_nhat_pill_loc()
        self._ve_lai_cac_the()

    def _cap_nhat_tieu_de_ngay(self):
        if not self._theo_ngay:
            return
        self.lbl_ngay_tuan.config(
            text=f"Tuần {self._thu_2_hien_tai.strftime('%d/%m')} – {(self._thu_2_hien_tai + timedelta(days=6)).strftime('%d/%m/%Y')}"
        )
        for idx, (ma_thu, ten_thu) in enumerate(self.THU_LIST):
            ngay = self._thu_2_hien_tai + timedelta(days=idx)
            la_hom_nay = (ngay == date.today())
            self._lbl_thu[ma_thu].config(
                text=f"{ten_thu}\n{ngay.strftime('%d/%m/%Y')}",
                fg=GD.MAU_TIM_CHINH if la_hom_nay else "#0369A1"
            )

    def _doi_tuan(self, so_ngay: int):
        self._thu_2_hien_tai += timedelta(days=so_ngay)
        self._cap_nhat_tieu_de_ngay()
        self._ve_lai_cac_the()

    def _ve_hom_nay(self):
        hom_nay = date.today()
        self._thu_2_hien_tai = hom_nay - timedelta(days=hom_nay.weekday())
        self._cap_nhat_tieu_de_ngay()
        self._ve_lai_cac_the()

    def nap_su_kien(self, danh_sach: list[dict], tu_nhay_den_tuan_co_lich: bool = True):
        self._su_kien = danh_sach or []

        if self._theo_ngay and tu_nhay_den_tuan_co_lich and self._su_kien:
            tuan_hien_tai_co = False
            cn_hien_tai = self._thu_2_hien_tai + timedelta(days=6)
            ngay_hop_le = []
            for sk in self._su_kien:
                try:
                    d = datetime.strptime(str(sk.get("ngay", ""))[:10], "%Y-%m-%d").date()
                    ngay_hop_le.append(d)
                    if self._thu_2_hien_tai <= d <= cn_hien_tai:
                        tuan_hien_tai_co = True
                except Exception:
                    pass
            if not tuan_hien_tai_co and ngay_hop_le:
                ngay_moi_nhat = max(ngay_hop_le)
                self._thu_2_hien_tai = ngay_moi_nhat - timedelta(days=ngay_moi_nhat.weekday())
                self._cap_nhat_tieu_de_ngay()

        self._ve_lai_cac_the()

    def _ve_lai_cac_the(self):
        for cell in self._o_luoi.values():
            for w in cell.winfo_children():
                w.destroy()
        self._the_dang_chon_frame = None
        self._wrap_labels.clear()

        loc = self._loc_hien_tai
        cn_hien_tai = self._thu_2_hien_tai + timedelta(days=6)
        canvas_w = self._canvas.winfo_width()
        wrap_hien_tai = max(115, int((canvas_w - 90) / 7) - 24) if canvas_w > 300 else 135

        for sk in self._su_kien:
            if loc != "tat_ca" and sk.get("nhom", "chinh") != loc:
                continue

            if self._theo_ngay:
                try:
                    d = datetime.strptime(str(sk.get("ngay", ""))[:10], "%Y-%m-%d").date()
                except Exception:
                    continue
                if not (self._thu_2_hien_tai <= d <= cn_hien_tai):
                    continue
                ma_thu = self.THU_LIST[d.weekday()][0]
            else:
                ma_thu = sk.get("thu_trong_tuan", "thu_2")

            buoi = xac_dinh_buoi(sk.get("ma_ca", ""), sk.get("gio_bat_dau", ""))
            cell = self._o_luoi.get((buoi, ma_thu))
            if cell is None:
                continue

            mau_nen, mau_vien, mau_chu, mau_phu = self.MAU_THE.get(
                sk.get("mau", "xanh_duong"), self.MAU_THE["xanh_duong"]
            )
            the = tk.Frame(cell, bg=mau_nen, highlightbackground=mau_vien, highlightthickness=1, cursor="hand2")
            the.pack(fill=tk.X, pady=3)

            # Vạch nhấn bên trái thẻ
            vach = tk.Frame(the, bg=mau_vien, width=4)
            vach.pack(side=tk.LEFT, fill=tk.Y)

            noi_dung = tk.Frame(the, bg=mau_nen, padx=7, pady=5)
            noi_dung.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            lbl1 = tk.Label(noi_dung, text=sk.get("tieu_de", ""), font=(GD.FONT_CHINH, 9, "bold"),
                            fg=mau_chu, bg=mau_nen, anchor=tk.W, justify=tk.LEFT, wraplength=wrap_hien_tai)
            lbl1.pack(fill=tk.X)

            lbl2 = tk.Label(noi_dung, text=sk.get("phu_de", ""), font=(GD.FONT_CHINH, 8),
                            fg=mau_phu, bg=mau_nen, anchor=tk.W, justify=tk.LEFT, wraplength=wrap_hien_tai)
            lbl2.pack(fill=tk.X, pady=(1, 0))
            self._wrap_labels.extend([lbl1, lbl2])

            def _chon_handler(_e, frame_the=the, item_sk=sk):
                if self._the_dang_chon_frame and self._the_dang_chon_frame.winfo_exists():
                    self._the_dang_chon_frame.config(highlightthickness=1)
                frame_the.config(highlightbackground=GD.MAU_TIM_CHINH, highlightthickness=2)
                self._the_dang_chon_frame = frame_the
                if self._on_chon_the:
                    self._on_chon_the(item_sk.get("du_lieu_goc", item_sk))

            for wg in (the, vach, noi_dung, lbl1, lbl2):
                wg.bind("<Button-1>", _chon_handler)

        self._canvas.update_idletasks()
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))
