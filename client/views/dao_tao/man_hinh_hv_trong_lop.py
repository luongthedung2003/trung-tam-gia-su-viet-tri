# =============================================================================
# CLIENT VIEW: HỌC VIÊN TRONG LỚP & THAY ĐỔI LỚP - MAN_HINH_HV_TRONG_LOP.PY
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.dao_tao_controller import DaoTaoController
from client.utils import giao_dien as GD
from client.utils.bang_hanh_dong import BangCoHanhDong


class ManHinhHvTrongLop:
    """Màn hình Học viên trong lớp (thao tác Chuyển lớp / Rút HV ngay trong từng hàng)."""

    NHAN_TRANG_THAI_HV = {
        "dang_hoc": "Đang học",
        "chuyen_lop": "Đã chuyển lớp",
        "tam_dung": "Đã rút khỏi lớp",
        "da_hoan_thanh": "Hoàn thành",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._ds_lop: list[dict] = []
        self._ds_hv: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(cc, text="Chọn lớp:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_lop = ttk.Combobox(cc, state="readonly", width=34)
        self.cb_lop.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_lop.bind("<<ComboboxSelected>>", lambda _e: self._tai_hv_lop())

        GD.tao_nut(
            cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6,
        ).pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(
            cc, text="Tiếp nhận HV giữa khóa", icon="user_plus", command=self._them_hv_giua_khoa,
            mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=6,
        ).pack(side=tk.LEFT)

        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        card.pack(fill=tk.BOTH, expand=True)

        cot = [
            {"ten": "Mã HV", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "Họ và tên", "weight": 2, "minsize": 175, "anchor": tk.W},
            {"ten": "Ngày sinh", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Trường học", "weight": 2, "minsize": 170, "anchor": tk.W},
            {"ten": "Ngày tham gia", "weight": 1, "minsize": 110, "anchor": tk.CENTER},
            {"ten": "Trạng thái học", "weight": 1, "minsize": 120, "anchor": tk.CENTER},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cot,
            cac_nut=[
                {
                    "text": "Chuyển lớp", "icon": "repeat",
                    "mau_nen": "#E0E7FF", "mau_chu": "#4338CA",
                    "hien_khi": lambda h: h.get("trang_thai_hoc") == "dang_hoc",
                    "on_click": lambda _i, h: self._chuyen_lop(h),
                },
                {
                    "text": "Rút HV", "icon": "x",
                    "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
                    "hien_khi": lambda h: h.get("trang_thai_hoc") == "dang_hoc",
                    "on_click": lambda _i, h: self._rut_hv(h),
                },
                {
                    "text": "Học lại", "icon": "check",
                    "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
                    "hien_khi": lambda h: h.get("trang_thai_hoc") == "tam_dung",
                    "on_click": lambda _i, h: self._khoi_phuc_hv(h),
                },
            ],
            rong_thao_tac=220,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

    def tai_du_lieu(self):
        self.nhan_tt.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_danh_sach_lop()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat_lop(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat_lop(self, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        truoc = self._ma_lop_chon()
        self._ds_lop = kq.get("du_lieu") or []
        gia_tri = [f"{l['ma_lop']} - {l['ten_lop']} ({l['trang_thai']})" for l in self._ds_lop]
        self.cb_lop["values"] = gia_tri
        if not self._ds_lop:
            self.cb_lop.set("")
            self.bang.nap_du_lieu([])
            self.nhan_tt.config(text="Chưa có lớp học", fg=GD.MAU_CHU_PHU)
            return
        idx = next((i for i, l in enumerate(self._ds_lop) if l["ma_lop"] == truoc), 0)
        self.cb_lop.current(idx)
        self._tai_hv_lop()

    def _ma_lop_chon(self) -> str | None:
        val = self.cb_lop.get().strip()
        return val.split(" - ")[0] if val else None

    def _lop_hien_tai(self) -> dict | None:
        ma = self._ma_lop_chon()
        return next((l for l in self._ds_lop if l["ma_lop"] == ma), None)

    def _tai_hv_lop(self):
        ma_lop = self._ma_lop_chon()
        if not ma_lop:
            return
        self.nhan_tt.config(text="⏳ Đang tải học viên...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_hoc_vien_trong_lop(ma_lop)
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat_hv(ma_lop, kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat_hv(self, ma_lop: str, kq: dict):
        if not self._khung_cha.winfo_exists() or self._ma_lop_chon() != ma_lop:
            return
        self._ds_hv = kq.get("du_lieu") or []
        self.bang.nap_du_lieu(
            self._ds_hv,
            row_ids=[h["ma_hoc_vien"] for h in self._ds_hv],
            values_fn=lambda hv: (
                hv["ma_hoc_vien"],
                hv["ho_ten_hoc_vien"],
                hv.get("ngay_sinh") or "-",
                hv.get("truong_hoc") or "-",
                hv.get("ngay_tham_gia") or "-",
                self.NHAN_TRANG_THAI_HV.get(hv.get("trang_thai_hoc"), hv.get("trang_thai_hoc") or "-"),
            ),
        )
        dang_hoc = sum(1 for h in self._ds_hv if h.get("trang_thai_hoc") == "dang_hoc")
        self.nhan_tt.config(text=f"✓ {dang_hoc} đang học / {len(self._ds_hv)} HV", fg=GD.MAU_XANH_LA)

    def _them_hv_giua_khoa(self):
        lop = self._lop_hien_tai()
        if not lop:
            messagebox.showwarning("Chưa chọn lớp", "Vui lòng chọn lớp cần tiếp nhận học viên.")
            return
        ma_lop = lop["ma_lop"]
        if lop.get("trang_thai") in ("tam_dung", "ket_thuc"):
            messagebox.showwarning(
                "Không thể tiếp nhận",
                f"Lớp {ma_lop} đang ở trạng thái '{lop.get('trang_thai')}', không thể xếp thêm học viên.",
            )
            return
        ds_dk_all = self._controller.lay_hop_dong_cho_xep_lop().get("du_lieu") or []
        ht_lop = lop.get("hinh_thuc_hoc") or "tai_trung_tam"
        ds_dk = [
            d for d in ds_dk_all
            if d.get("ma_mon") == lop.get("ma_mon")
            and d.get("ma_khoi") == lop.get("ma_khoi")
            and (d.get("hinh_thuc_hoc") or "tai_trung_tam") == ht_lop
        ]
        if not ds_dk:
            messagebox.showinfo(
                "Không có hợp đồng phù hợp",
                f"Không có hợp đồng 'cho_xep_lop' nào khớp môn {lop.get('ma_mon')} · {lop.get('ma_khoi')} "
                f"({lop.get('ten_hinh_thuc') or ht_lop}) với lớp {ma_lop}.",
            )
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Tiếp nhận học viên vào lớp {ma_lop}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Tiếp nhận học viên giữa khóa vào lớp {ma_lop} ({lop.get('ten_hinh_thuc') or ht_lop})",
                 font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        tk.Label(khung, text="Chọn hợp đồng chờ xếp lớp (*):",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb = ttk.Combobox(
            khung,
            values=[
                f"{d['ma_dang_ky']} - {d['ho_ten_hoc_vien']} ({d.get('ten_hinh_thuc') or ht_lop} · {d.get('khung_gio_mong_muon') or 'Linh hoạt'})"
                for d in ds_dk
            ],
            state="readonly",
        )
        cb.current(0)
        cb.pack(fill=tk.X, pady=(4, 14))

        def _luu():
            kq = self._controller.xep_hoc_vien_vao_lop(ma_lop, cb.get().split(" - ")[0])
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self._tai_hv_lop()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Xác nhận Tiếp nhận", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 460)

    def _chuyen_lop(self, hv: dict):
        lop_cu = self._lop_hien_tai()
        if not hv or not lop_cu:
            return
        ma_lop_cu = lop_cu["ma_lop"]
        ma_hv = hv["ma_hoc_vien"]
        ht_cu = lop_cu.get("hinh_thuc_hoc") or "tai_trung_tam"
        ds_dich = [
            l for l in self._ds_lop
            if l["ma_lop"] != ma_lop_cu
            and l.get("trang_thai") in ("cho_mo_lop", "dang_hoc")
            and l.get("ma_mon") == lop_cu.get("ma_mon")
            and l.get("ma_khoi") == lop_cu.get("ma_khoi")
            and (l.get("hinh_thuc_hoc") or "tai_trung_tam") == ht_cu
        ]
        if not ds_dich:
            messagebox.showinfo(
                "Không có lớp đích phù hợp",
                f"Không có lớp học cùng môn {lop_cu.get('ma_mon')} · {lop_cu.get('ma_khoi')} · "
                f"{lop_cu.get('ten_hinh_thuc') or ht_cu} (chờ mở / đang học) để chuyển sang.",
            )
            return

        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chuyển lớp cho {hv['ho_ten_hoc_vien']} ({ma_hv})")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Học viên: {hv['ho_ten_hoc_vien']} ({ma_hv})",
                 font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        tk.Label(khung, text=f"Lớp hiện tại: {ma_lop_cu}",
                 font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 10))
        tk.Label(khung, text="Chuyển sang lớp mới (*):",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_moi = ttk.Combobox(
            khung,
            values=[f"{l['ma_lop']} - {l['ten_lop']} (Tối đa {l['si_so_toi_da']})" for l in ds_dich],
            state="readonly",
        )
        cb_moi.current(0)
        cb_moi.pack(fill=tk.X, pady=(4, 14))

        def _luu():
            ma_moi = cb_moi.get().split(" - ")[0]
            kq = self._controller.chuyen_lop_hoc_vien(ma_lop_cu, ma_moi, ma_hv)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self._tai_hv_lop()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Xác nhận Chuyển lớp", icon="repeat", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 450)

    def _rut_hv(self, hv: dict):
        ma_lop = self._ma_lop_chon()
        if not hv or not ma_lop:
            return
        ma_hv = hv["ma_hoc_vien"]
        if messagebox.askyesno(
            "Xác nhận rút học viên",
            f"Rút học viên {hv['ho_ten_hoc_vien']} ({ma_hv}) khỏi lớp {ma_lop}?\n\n"
            f"(Chỉ chuyển học viên sang 'Đã rút khỏi lớp' để giữ lịch sử học tập; lớp học vẫn giữ nguyên trạng thái và có thể bấm 'Học lại' nếu cần.)",
        ):
            kq = self._controller.rut_hoc_vien_khoi_lop(ma_lop, ma_hv)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"])
                self._tai_hv_lop()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"])

    def _khoi_phuc_hv(self, hv: dict):
        ma_lop = self._ma_lop_chon()
        if not hv or not ma_lop:
            return
        ma_hv = hv["ma_hoc_vien"]
        if messagebox.askyesno("Xác nhận", f"Khôi phục học viên {hv['ho_ten_hoc_vien']} ({ma_hv}) học lại trong lớp {ma_lop}?"):
            kq = self._controller.khoi_phuc_hoc_vien_lop(ma_lop, ma_hv)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"])
                self._tai_hv_lop()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"])


class ManHinhThayDoiLop:
    """Màn hình Xử lý thay đổi lớp học (thao tác nằm trực tiếp trên từng hàng lớp)."""

    NHAN_TRANG_THAI = {
        "cho_mo_lop": "Chờ mở lớp",
        "dang_hoc": "Đang học",
        "tam_dung": "Tạm dừng",
        "ket_thuc": "Kết thúc",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._ds_lop: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(cc, text="Trạng thái:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc = ttk.Combobox(
            cc, values=["Tất cả", "cho_mo_lop", "dang_hoc", "tam_dung", "ket_thuc"],
            state="readonly", width=13,
        )
        self.cb_loc.set("Tất cả")
        self.cb_loc.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_loc.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc())

        tk.Label(cc, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim = ttk.Entry(cc, width=20)
        self.o_tim.pack(side=tk.LEFT, padx=(0, 10))
        self.o_tim.bind("<KeyRelease>", lambda _e: self._ap_dung_loc())

        GD.tao_nut(
            cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6,
        ).pack(side=tk.LEFT)

        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        card.pack(fill=tk.BOTH, expand=True)

        cot = [
            {"ten": "Mã lớp", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Tên lớp học", "weight": 3, "minsize": 210, "anchor": tk.W},
            {"ten": "Môn", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Khối", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "Sĩ số TĐ", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Ngày khai giảng", "weight": 1, "minsize": 110, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 105, "anchor": tk.CENTER},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cot,
            cac_nut=[
                {
                    "text": "Mở lại", "icon": "check",
                    "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
                    "hien_khi": lambda l: l.get("trang_thai") in ("cho_mo_lop", "tam_dung"),
                    "on_click": lambda _i, l: self._doi_tt(l, "dang_hoc"),
                },
                {
                    "text": "Tạm dừng", "icon": "lock",
                    "mau_nen": "#FEF3C7", "mau_chu": "#B45309",
                    "hien_khi": lambda l: l.get("trang_thai") == "dang_hoc",
                    "on_click": lambda _i, l: self._doi_tt(l, "tam_dung"),
                },
                {
                    "text": "Thay GS", "icon": "repeat",
                    "mau_nen": "#E0E7FF", "mau_chu": "#4338CA",
                    "hien_khi": lambda l: l.get("trang_thai") != "ket_thuc",
                    "on_click": lambda _i, l: self._mo_form_thay_gs(l),
                },
                {
                    "text": "Kết thúc", "icon": "x",
                    "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
                    "hien_khi": lambda l: l.get("trang_thai") != "ket_thuc",
                    "on_click": lambda _i, l: self._doi_tt(l, "ket_thuc"),
                },
            ],
            rong_thao_tac=320,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

    def tai_du_lieu(self):
        self.nhan_tt.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_danh_sach_lop()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        self._ds_lop = kq.get("du_lieu") or []
        self._ap_dung_loc()

    def _ap_dung_loc(self):
        loc = self.cb_loc.get()
        tu_khoa = self.o_tim.get().strip().lower()
        ds_loc = [
            l for l in self._ds_lop
            if (loc == "Tất cả" or l.get("trang_thai") == loc)
            and (
                not tu_khoa
                or tu_khoa in str(l.get("ma_lop", "")).lower()
                or tu_khoa in str(l.get("ten_lop", "")).lower()
                or tu_khoa in str(l.get("ma_mon", "")).lower()
            )
        ]
        self.bang.nap_du_lieu(
            ds_loc,
            row_ids=[l["ma_lop"] for l in ds_loc],
            values_fn=lambda l: (
                l["ma_lop"],
                l["ten_lop"],
                l["ma_mon"],
                l["ma_khoi"],
                l["si_so_toi_da"],
                l.get("ngay_khai_giang") or "-",
                self.NHAN_TRANG_THAI.get(l.get("trang_thai"), l.get("trang_thai") or "-"),
            ),
        )
        self.nhan_tt.config(text=f"✓ {len(ds_loc)}/{len(self._ds_lop)} lớp", fg=GD.MAU_XANH_LA)

    def _doi_tt(self, lop: dict, tt: str):
        if not lop:
            return
        nhan = self.NHAN_TRANG_THAI.get(tt, tt)
        if messagebox.askyesno("Xác nhận", f"Chuyển lớp '{lop['ten_lop']}' ({lop['ma_lop']}) sang trạng thái '{nhan}'?"):
            kq = self._controller.cap_nhat_trang_thai_lop(lop["ma_lop"], tt)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"])
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"])

    def _mo_form_thay_gs(self, lop: dict):
        if not lop:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Yêu cầu thay gia sư — {lop['ma_lop']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Lớp: {lop['ten_lop']} ({lop['ma_lop']})",
                 font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        tk.Label(khung, text="Lý do / Yêu cầu chuyên môn gửi Bộ phận QLGS (*):",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ly_do = tk.Text(khung, height=4, font=(GD.FONT_CHINH, 10), relief="solid", bd=1, padx=8, pady=6)
        o_ly_do.insert("1.0", f"Đề nghị Quản lý Gia sư đề xuất gia sư thay thế cho lớp {lop['ten_lop']} ({lop['ma_mon']} - {lop['ma_khoi']}).")
        o_ly_do.pack(fill=tk.X, pady=(4, 14))

        def _gui():
            noi_dung = o_ly_do.get("1.0", tk.END).strip()
            if not noi_dung:
                messagebox.showwarning("Thiếu nội dung", "Vui lòng nhập lý do cần thay gia sư.", parent=cs)
                return
            kq = self._controller.gui_thong_bao({
                "ma_tai_khoan_nhan": "ROLE:qlgs",
                "tieu_de": f"Yêu cầu thay gia sư lớp {lop['ma_lop']}",
                "noi_dung": noi_dung,
                "loai_thong_bao": "canh_bao",
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Đã gửi QLGS", kq["thong_bao"], parent=cs)
                cs.destroy()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Gửi yêu cầu tới QLGS", icon="send", command=_gui, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 450)
