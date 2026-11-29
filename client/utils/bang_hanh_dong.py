# =============================================================================
# WIDGET BẢNG CÓ NÚT HÀNH ĐỘNG TRONG TỪNG DÒNG - CLIENT/UTILS/BANG_HANH_DONG.PY
# Mô tả: Bảng dữ liệu Light Theme đặt nút bấm trực tiếp trong cột "Thao tác"
#        của mỗi dòng, hỗ trợ chọn dòng, hover, sọc ngựa vằn và cuộn dọc.
# =============================================================================

import tkinter as tk
from tkinter import ttk
import tkinter.font as tkfont
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from client.utils import giao_dien as GD


def _cat_chuoi_theo_pixel(van_ban: str, font_obj: tkfont.Font, rong_toi_da: int) -> str:
    """Cắt ngắn chuỗi và thêm '...' nếu chiều rộng pixel vượt quá rong_toi_da."""
    s = str(van_ban or "").replace("\r", " ").replace("\n", " ")
    if not s or rong_toi_da <= 18 or font_obj.measure(s) <= rong_toi_da:
        return s
    duoi = "..."
    rong_duoi = font_obj.measure(duoi)
    if rong_toi_da <= rong_duoi:
        return duoi
    trai, phai = 0, len(s)
    tot_nhat = 0
    while trai <= phai:
        giua = (trai + phai) // 2
        if font_obj.measure(s[:giua]) + rong_duoi <= rong_toi_da:
            tot_nhat = giua
            trai = giua + 1
        else:
            phai = giua - 1
    return s[:tot_nhat].rstrip() + duoi


class BangCoHanhDong(tk.Frame):
    """Bảng dữ liệu có nút bấm thao tác nằm trực tiếp ở từng hàng."""

    def __init__(
        self,
        master,
        cot_cau_hinh: list[dict],
        tieu_de_nut: str = "Xem chi tiết",
        icon_nut: str = "search",
        on_chon_dong: callable = None,
        on_bam_nut: callable = None,
        rong_thao_tac: int = 128,
        cac_nut: list[dict] | None = None,
        can_le_thao_tac: str | None = None,
    ):
        """
        cot_cau_hinh: [{"ten": str, "weight": int, "minsize": int, "anchor": str}]
        cac_nut: [{"text": str, "icon": str, "mau_nen": str, "mau_chu": str, "on_click": fn(idx, item)}]
        """
        super().__init__(master, bg=GD.MAU_CARD)
        self._cot_cau_hinh = cot_cau_hinh
        self._tieu_de_nut = tieu_de_nut
        self._icon_nut = icon_nut
        self._on_chon_dong = on_chon_dong
        self._on_bam_nut = on_bam_nut
        self._rong_thao_tac = rong_thao_tac
        self._cac_nut = cac_nut or [{
            "text": tieu_de_nut,
            "icon": icon_nut,
            "mau_nen": "#EDE9FE",
            "mau_chu": GD.MAU_TIM_CHINH,
            "on_click": on_bam_nut,
        }]
        self._can_le_thao_tac = can_le_thao_tac or (tk.W if len(self._cac_nut) > 1 else tk.CENTER)

        self._rows_data: list[dict] = []
        self._row_ids: list[str] = []
        self._row_frames: list[list[tk.Widget]] = []
        self._cell_labels: list[tuple[tk.Label, int, str]] = []
        self._btn_boxes: list[tk.Frame] = []
        self._header_lbls: list[tk.Label] = []
        self._col_widths: list[int] = [int(c.get("minsize", 70)) for c in self._cot_cau_hinh]
        self._selected_id: str | None = None
        self._selected_idx: int | None = None
        self._font_cell = tkfont.Font(family=GD.FONT_CHINH, size=9)

        self._xay_dung_khung()

    def _rong_thao_tac_thuc(self) -> int:
        rong = int(self._rong_thao_tac)
        if hasattr(self, "_tt_header_lbl") and self._tt_header_lbl.winfo_exists():
            rong = max(rong, self._tt_header_lbl.winfo_reqwidth() + 10)
        for hb in self._btn_boxes:
            if hb.winfo_exists():
                rong = max(rong, hb.winfo_reqwidth() + 12)
        return rong

    def _tong_rong_toi_thieu(self) -> int:
        return sum(int(c.get("minsize", 70)) for c in self._cot_cau_hinh) + self._rong_thao_tac_thuc()

    def _cap_nhat_chieu_rong_bang(self, vp_w: int):
        if vp_w <= 20:
            return
        grid_gaps = len(self._cot_cau_hinh) + 2
        vp_eff = max(100, vp_w - grid_gaps)
        real_tt = self._rong_thao_tac_thuc()
        min_cols = []
        for idx, c in enumerate(self._cot_cau_hinh):
            ms = int(c.get("minsize", 70))
            if idx < len(self._header_lbls) and self._header_lbls[idx].winfo_exists():
                ms = max(ms, self._header_lbls[idx].winfo_reqwidth() + 10)
            min_cols.append(ms)

        tong_toi_thieu = sum(min_cols) + real_tt
        tong_weight = sum(max(0, int(c.get("weight", 1))) for c in self._cot_cau_hinh)

        if tong_toi_thieu <= vp_eff:
            rong_du = vp_eff - tong_toi_thieu
            self._col_widths = [
                min_cols[i]
                + (int(rong_du * max(0, int(c.get("weight", 1))) / tong_weight) if tong_weight else 0)
                for i, c in enumerate(self._cot_cau_hinh)
            ]
            target_w = vp_w
        else:
            # Co cột dữ liệu (ưu tiên cột chữ dài weight > 0, sau đó cột rộng > 52px) để giữ nguyên nút Thao tác không bị che
            budget_cols = max(0, vp_eff - real_tt)
            self._col_widths = list(min_cols)
            thieu = sum(self._col_widths) - budget_cols

            if thieu > 0:
                flex_co = sum(
                    max(0, self._col_widths[i] - 58)
                    for i, c in enumerate(self._cot_cau_hinh)
                    if max(0, int(c.get("weight", 1))) > 0
                )
                if flex_co > 0:
                    tl = min(1.0, thieu / flex_co)
                    for i, c in enumerate(self._cot_cau_hinh):
                        if max(0, int(c.get("weight", 1))) > 0 and self._col_widths[i] > 58:
                            self._col_widths[i] -= int((self._col_widths[i] - 58) * tl)
                    thieu = sum(self._col_widths) - budget_cols

            if thieu > 0:
                fix_co = []
                for i in range(len(self._col_widths)):
                    hdr_min = 40
                    if i < len(self._header_lbls) and self._header_lbls[i].winfo_exists():
                        hdr_min = max(40, self._header_lbls[i].winfo_reqwidth() + 10)
                    fix_co.append(max(0, self._col_widths[i] - hdr_min))
                tong_fix = sum(fix_co)
                if tong_fix > 0:
                    tl2 = min(1.0, thieu / tong_fix)
                    for i in range(len(self._col_widths)):
                        self._col_widths[i] -= int(fix_co[i] * tl2)

            # Khử sai số làm tròn int(...) để vừa khít vp_eff nếu còn dư khả năng co
            du_thieu = sum(self._col_widths) - budget_cols
            if du_thieu > 0:
                for i in sorted(range(len(self._col_widths)), key=lambda idx: -self._col_widths[idx]):
                    if du_thieu <= 0:
                        break
                    hdr_min = 40
                    if i < len(self._header_lbls) and self._header_lbls[i].winfo_exists():
                        hdr_min = max(40, self._header_lbls[i].winfo_reqwidth() + 10)
                    co_du = max(0, self._col_widths[i] - hdr_min)
                    cat_bot = min(co_du, du_thieu)
                    self._col_widths[i] -= cat_bot
                    du_thieu -= cat_bot

            target_w = max(vp_w, sum(self._col_widths) + real_tt + grid_gaps)

        for col_idx, w in enumerate(self._col_widths):
            self._luoi.grid_columnconfigure(col_idx, minsize=w, weight=0)
        self._luoi.grid_columnconfigure(len(self._cot_cau_hinh), weight=0, minsize=real_tt)

        self._canvas.itemconfig(self._win_id, width=target_w)
        if hasattr(self, "_cuon_ngang"):
            if target_w > vp_w + 2:
                if not self._cuon_ngang.winfo_ismapped():
                    self._cuon_ngang.grid(row=1, column=0, sticky="ew")
            elif self._cuon_ngang.winfo_ismapped():
                self._cuon_ngang.grid_forget()

        for lbl, col_idx, full_text in self._cell_labels:
            if not lbl.winfo_exists():
                continue
            max_chars = self._cot_cau_hinh[col_idx].get("max_chars")
            hien_thi = full_text
            if max_chars and len(hien_thi) > int(max_chars):
                hien_thi = hien_thi[: max(1, int(max_chars) - 3)].rstrip() + "..."
            max_px = max(24, self._col_widths[col_idx] - 12)
            cat = _cat_chuoi_theo_pixel(hien_thi, self._font_cell, max_px)
            if lbl.cget("text") != cat:
                lbl.config(text=cat)

        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _xay_dung_khung(self):
        khung_vien = tk.Frame(self, bg=GD.MAU_CARD, highlightbackground=GD.MAU_VIEN_DAM, highlightthickness=1)
        khung_vien.pack(fill=tk.BOTH, expand=True)
        khung_vien.grid_rowconfigure(0, weight=1)
        khung_vien.grid_columnconfigure(0, weight=1)

        self._cuon_ngang = ttk.Scrollbar(khung_vien, orient=tk.HORIZONTAL)
        self._canvas = tk.Canvas(khung_vien, bg=GD.MAU_CARD, highlightthickness=0, xscrollcommand=self._cuon_ngang.set)
        self._cuon_ngang.config(command=self._canvas.xview)
        cuon = ttk.Scrollbar(khung_vien, orient=tk.VERTICAL, command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=cuon.set)
        self._canvas.grid(row=0, column=0, sticky="nsew")
        cuon.grid(row=0, column=1, sticky="ns")

        self._luoi = tk.Frame(self._canvas, bg=GD.MAU_VIEN)
        self._win_id = self._canvas.create_window((0, 0), window=self._luoi, anchor="nw")

        self._canvas.bind("<Configure>", lambda e: self._cap_nhat_chieu_rong_bang(e.width))
        self._luoi.bind("<Configure>", lambda _e: self._canvas.configure(scrollregion=self._canvas.bbox("all")))
        self._canvas.bind("<MouseWheel>", lambda e: self._canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        for col_idx, col in enumerate(self._cot_cau_hinh):
            self._luoi.grid_columnconfigure(
                col_idx,
                weight=0,
                minsize=col.get("minsize", 70),
            )
        self._luoi.grid_columnconfigure(len(self._cot_cau_hinh), weight=0, minsize=self._rong_thao_tac)

        self._ve_header()

    def _ve_header(self):
        self._header_lbls = []
        for col_idx, col in enumerate(self._cot_cau_hinh):
            o = tk.Frame(self._luoi, bg="#F8FAFC", padx=5, pady=8)
            o.grid(row=0, column=col_idx, sticky="nsew", padx=(0, 1), pady=(0, 1))
            anchor = col.get("anchor", tk.CENTER)
            lbl_hd = tk.Label(
                o, text=col["ten"], font=(GD.FONT_CHINH, 9, "bold"),
                fg="#334155", bg="#F8FAFC", anchor=anchor
            )
            lbl_hd.pack(fill=tk.X, expand=True)
            self._header_lbls.append(lbl_hd)

        o_tt = tk.Frame(self._luoi, bg="#F8FAFC", padx=5, pady=8)
        o_tt.grid(row=0, column=len(self._cot_cau_hinh), sticky="nsew", pady=(0, 1))
        self._tt_header_lbl = tk.Label(
            o_tt, text="Thao tác", font=(GD.FONT_CHINH, 9, "bold"),
            fg="#334155", bg="#F8FAFC", anchor=self._can_le_thao_tac
        )
        self._tt_header_lbl.pack(fill=tk.X, expand=True)

    def selection(self) -> tuple[str, ...]:
        return (self._selected_id,) if self._selected_id is not None else ()

    def chon_dong(self, idx: int):
        if 0 <= idx < len(self._row_ids):
            self._selected_idx = idx
            self._selected_id = self._row_ids[idx]
            self._cap_nhat_mau_chon()
            if self._on_chon_dong:
                self._on_chon_dong(idx, self._rows_data[idx])

    def nap_du_lieu(self, rows: list[dict], row_ids: list[str] | None = None,
                    values_fn: callable = None):
        for w in self._luoi.winfo_children():
            info = w.grid_info()
            if info and int(info.get("row", 0)) > 0:
                w.destroy()

        self._rows_data = list(rows or [])
        self._row_ids = list(row_ids) if row_ids is not None else [str(i) for i in range(len(self._rows_data))]
        self._row_frames = []
        self._cell_labels = []
        self._btn_boxes = []
        self._selected_id = None
        self._selected_idx = None

        so_cot = len(self._cot_cau_hinh) + 1
        if not self._rows_data:
            o_trong = tk.Frame(self._luoi, bg="#FFFFFF", pady=28)
            o_trong.grid(row=1, column=0, columnspan=so_cot, sticky="nsew")
            tk.Label(
                o_trong, text="Chưa có dữ liệu hiển thị.",
                font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg="#FFFFFF"
            ).pack()
            self._cap_nhat_chieu_rong_bang(self._canvas.winfo_width() or self._tong_rong_toi_thieu())
            return

        for idx, item in enumerate(self._rows_data):
            r_id = self._row_ids[idx]
            gia_tri = values_fn(item) if values_fn else list(item.values())
            nen_mac_dinh = "#FFFFFF" if idx % 2 == 0 else "#F8FAFC"
            row_widgets = []

            for col_idx, col in enumerate(self._cot_cau_hinh):
                val = str(gia_tri[col_idx] if col_idx < len(gia_tri) else "")
                anchor = col.get("anchor", tk.CENTER)
                cell = tk.Frame(self._luoi, bg=nen_mac_dinh, padx=5, pady=6)
                cell.grid(row=idx + 1, column=col_idx, sticky="nsew", padx=(0, 1), pady=(0, 1))
                max_px = max(24, (self._col_widths[col_idx] if col_idx < len(self._col_widths) else int(col.get("minsize", 70))) - 12)
                max_chars = col.get("max_chars")
                ban_dau = val[: max(1, int(max_chars) - 3)].rstrip() + "..." if (max_chars and len(val) > int(max_chars)) else val
                ban_dau = _cat_chuoi_theo_pixel(ban_dau, self._font_cell, max_px)
                lbl = tk.Label(
                    cell, text=ban_dau, font=self._font_cell,
                    fg=GD.MAU_CHU_CHINH, bg=nen_mac_dinh, anchor=anchor
                )
                lbl.pack(fill=tk.X, expand=True)
                self._cell_labels.append((lbl, col_idx, val))
                for wg in (cell, lbl):
                    wg.bind("<Button-1>", lambda _e, i=idx: self.chon_dong(i))
                    wg.bind("<Double-1>", lambda _e, i=idx, d=item: self._bam_nut(i, d))
                row_widgets.extend([cell, lbl])

            # Ô Thao tác chứa 1 hoặc nhiều nút bấm thật ngay trong dòng
            cell_btn = tk.Frame(self._luoi, bg=nen_mac_dinh, padx=5, pady=5)
            cell_btn.grid(row=idx + 1, column=len(self._cot_cau_hinh), sticky="nsew", pady=(0, 1))
            hop_nut = tk.Frame(cell_btn, bg=nen_mac_dinh)
            hop_nut.pack(anchor=self._can_le_thao_tac)
            self._btn_boxes.append(hop_nut)
            for cfg in self._cac_nut:
                hien_khi = cfg.get("hien_khi")
                if callable(hien_khi) and not hien_khi(item):
                    continue
                cb = cfg.get("on_click") or self._on_bam_nut
                btn = GD.tao_nut(
                    hop_nut,
                    text=cfg.get("text", ""),
                    icon=cfg.get("icon"),
                    icon_size=cfg.get("icon_size", 11),
                    command=lambda i=idx, d=item, fn=cb: self._bam_nut_tuy_chon(i, d, fn),
                    mau_nen=cfg.get("mau_nen", "#EDE9FE"),
                    mau_chu=cfg.get("mau_chu", GD.MAU_TIM_CHINH),
                    font_size=cfg.get("font_size", 8),
                    padx=cfg.get("padx", 5),
                    pady=cfg.get("pady", 3),
                    rong=cfg.get("rong"),
                    cao=cfg.get("cao"),
                )
                btn.pack(side=tk.LEFT, padx=cfg.get("khoang_cach", 2))
            cell_btn.bind("<Button-1>", lambda _e, i=idx: self.chon_dong(i))
            hop_nut.bind("<Button-1>", lambda _e, i=idx: self.chon_dong(i))
            row_widgets.extend([cell_btn, hop_nut])

            self._row_frames.append(row_widgets)

        self._canvas.update_idletasks()
        self._cap_nhat_chieu_rong_bang(self._canvas.winfo_width() or self._tong_rong_toi_thieu())

    def _bam_nut(self, idx: int, item: dict):
        self.chon_dong(idx)
        if self._on_bam_nut:
            self._on_bam_nut(idx, item)

    def _bam_nut_tuy_chon(self, idx: int, item: dict, callback: callable = None):
        self.chon_dong(idx)
        if callback:
            callback(idx, item)

    def _cap_nhat_mau_chon(self):
        for idx, widgets in enumerate(self._row_frames):
            dang_chon = (idx == self._selected_idx)
            nen = GD.MAU_TIM_NHAT if dang_chon else ("#FFFFFF" if idx % 2 == 0 else "#F8FAFC")
            chu = GD.MAU_TIM_CHINH if dang_chon else GD.MAU_CHU_CHINH
            for wg in widgets:
                if wg.winfo_exists():
                    wg.config(bg=nen)
                    if isinstance(wg, tk.Label):
                        wg.config(fg=chu)

