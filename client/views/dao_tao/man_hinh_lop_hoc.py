# =============================================================================
# CLIENT VIEW: QUẢN LÝ LỚP HỌC & XẾP HỌC VIÊN - MAN_HINH_LOP_HOC.PY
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


NHAN_HINH_THUC = {
    "tai_trung_tam": "Tại trung tâm",
    "online": "Học Online",
    "1_kem_1": "1 kèm 1",
}
DS_HINH_THUC_KEYS = ["tai_trung_tam", "online", "1_kem_1"]


def _chuan_hoa_ht(ma: str | None) -> str:
    if not ma or ma == "nhom_nho":
        return "tai_trung_tam"
    return ma if ma in NHAN_HINH_THUC else "tai_trung_tam"


def _mo_ta_hinh_thuc(ma: str | None) -> str:
    k = _chuan_hoa_ht(ma)
    return NHAN_HINH_THUC.get(k, k)


def mo_form_tao_lop_ho_tro(khung_cha, controller: DaoTaoController, on_xong, mac_dinh: dict | None = None):
    """Form dùng chung để tạo lớp học mới (tạo trống hoặc tạo từ học viên/nhóm chờ xếp lớp)."""
    ds_mon = controller.lay_danh_muc_mon().get("du_lieu") or []
    ds_khoi = controller.lay_danh_muc_khoi().get("du_lieu") or []
    if not ds_mon or not ds_khoi:
        messagebox.showwarning(
            "Thiếu danh mục",
            "Cần có ít nhất 1 Môn học (Đang dạy) và 1 Khối lớp (Đang áp dụng) trước khi tạo lớp mới.",
            parent=khung_cha,
        )
        return

    md = mac_dinh or {}
    ds_ma_dk = list(md.get("ds_ma_dang_ky") or [])

    cua_so = tk.Toplevel(khung_cha)
    cua_so.title("Tạo Lớp Học & Xếp Học Viên" if ds_ma_dk else "Tạo Lớp Học Mới")
    cua_so.configure(bg=GD.MAU_CARD)
    cua_so.grab_set()

    khung = tk.Frame(cua_so, bg=GD.MAU_CARD, padx=24, pady=18)
    khung.pack(fill=tk.BOTH, expand=True)

    tieu_de = "Tạo lớp mới & xếp học viên chờ" if ds_ma_dk else "Tạo lớp học mới"
    tk.Label(khung, text=tieu_de, font=(GD.FONT_CHINH, 13, "bold"),
             fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))

    if ds_ma_dk:
        nhan_gom = md.get("mo_ta_nhom") or f"Sẽ tự động xếp {len(ds_ma_dk)} hợp đồng ({', '.join(ds_ma_dk)}) ngay sau khi tạo lớp."
        tk.Label(
            khung,
            text=nhan_gom,
            font=(GD.FONT_CHINH, 8, "italic"),
            fg=GD.MAU_TIM_CHINH,
            bg="#F3EEFA",
            padx=8,
            pady=5,
            wraplength=420,
            justify=tk.LEFT,
        ).pack(fill=tk.X, pady=(0, 10))

    tk.Label(khung, text="Tên lớp học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
    o_ten = ttk.Entry(khung)
    if md.get("ten_lop"):
        o_ten.insert(0, md["ten_lop"])
    o_ten.pack(fill=tk.X, pady=(2, 8))

    hang_mk = tk.Frame(khung, bg=GD.MAU_CARD)
    hang_mk.pack(fill=tk.X, pady=(0, 8))
    cot_m = tk.Frame(hang_mk, bg=GD.MAU_CARD)
    cot_m.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
    tk.Label(cot_m, text="Môn học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
    cb_mon = ttk.Combobox(cot_m, values=[f"{m['ma_mon']} - {m['ten_mon']}" for m in ds_mon], state="readonly")
    idx_mon = next((i for i, m in enumerate(ds_mon) if m["ma_mon"] == md.get("ma_mon")), 0)
    if ds_mon:
        cb_mon.current(idx_mon)
    cb_mon.pack(fill=tk.X, pady=(2, 0))

    cot_k = tk.Frame(hang_mk, bg=GD.MAU_CARD)
    cot_k.pack(side=tk.LEFT, fill=tk.X, expand=True)
    tk.Label(cot_k, text="Khối lớp (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
    cb_khoi = ttk.Combobox(cot_k, values=[f"{k['ma_khoi']} - {k['ten_khoi']}" for k in ds_khoi], state="readonly")
    idx_khoi = next((i for i, k in enumerate(ds_khoi) if k["ma_khoi"] == md.get("ma_khoi")), 0)
    if ds_khoi:
        cb_khoi.current(idx_khoi)
    cb_khoi.pack(fill=tk.X, pady=(2, 0))

    hang_ht = tk.Frame(khung, bg=GD.MAU_CARD)
    hang_ht.pack(fill=tk.X, pady=(0, 8))
    cot_ht = tk.Frame(hang_ht, bg=GD.MAU_CARD)
    cot_ht.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
    tk.Label(cot_ht, text="Hình thức học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
    cb_ht = ttk.Combobox(
        cot_ht,
        values=[f"{k} - {NHAN_HINH_THUC[k]}" for k in DS_HINH_THUC_KEYS],
        state="readonly",
    )
    ht_md = _chuan_hoa_ht(md.get("hinh_thuc_hoc"))
    idx_ht = DS_HINH_THUC_KEYS.index(ht_md) if ht_md in DS_HINH_THUC_KEYS else 0
    cb_ht.current(idx_ht)
    cb_ht.pack(fill=tk.X, pady=(2, 0))

    cot_dd = tk.Frame(hang_ht, bg=GD.MAU_CARD)
    cot_dd.pack(side=tk.LEFT, fill=tk.X, expand=True)
    tk.Label(cot_dd, text="Địa điểm / Link học", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
    o_dia_diem = ttk.Entry(cot_dd)
    if md.get("dia_diem_hoc"):
        o_dia_diem.insert(0, md["dia_diem_hoc"])
    o_dia_diem.pack(fill=tk.X, pady=(2, 0))

    from datetime import date, timedelta
    import math

    hang_sl = tk.Frame(khung, bg=GD.MAU_CARD)
    hang_sl.pack(fill=tk.X, pady=(0, 8))
    cot_ss = tk.Frame(hang_sl, bg=GD.MAU_CARD)
    cot_ss.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
    tk.Label(cot_ss, text="Sĩ số tối đa (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
    o_si_so = ttk.Entry(cot_ss)
    ss_mac_dinh = md.get("si_so_toi_da")
    if not ss_mac_dinh:
        ss_mac_dinh = 1 if ht_md == "1_kem_1" else 10
    o_si_so.insert(0, str(ss_mac_dinh))
    o_si_so.pack(fill=tk.X, pady=(2, 0))

    cot_sb = tk.Frame(hang_sl, bg=GD.MAU_CARD)
    cot_sb.pack(side=tk.LEFT, fill=tk.X, expand=True)
    tk.Label(cot_sb, text="Tổng số buổi khóa (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
    o_so_buoi = ttk.Entry(cot_sb)
    o_so_buoi.pack(fill=tk.X, pady=(2, 0))

    hang_gia = tk.Frame(khung, bg=GD.MAU_CARD)
    hang_gia.pack(fill=tk.X, pady=(0, 8))
    cot_hp = tk.Frame(hang_gia, bg=GD.MAU_CARD)
    cot_hp.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
    tk.Label(cot_hp, text="Học phí / buổi (VNĐ) (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
    o_hoc_phi = ttk.Entry(cot_hp)
    o_hoc_phi.insert(0, str(int(md.get("don_gia_buoi") or 160000)))
    o_hoc_phi.pack(fill=tk.X, pady=(2, 0))

    cot_tl = tk.Frame(hang_gia, bg=GD.MAU_CARD)
    cot_tl.pack(side=tk.LEFT, fill=tk.X, expand=True)
    tk.Label(cot_tl, text="Thù lao gia sư / buổi (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
    o_thu_lao = ttk.Entry(cot_tl)
    o_thu_lao.insert(0, str(int(md.get("don_gia_thu_lao_gs") or 250000)))
    o_thu_lao.pack(fill=tk.X, pady=(2, 0))

    hang_ngay = tk.Frame(khung, bg=GD.MAU_CARD)
    hang_ngay.pack(fill=tk.X, pady=(0, 14))
    cot_kg = tk.Frame(hang_ngay, bg=GD.MAU_CARD)
    cot_kg.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
    tk.Label(cot_kg, text="Ngày khai giảng (YYYY-MM-DD)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
    o_ngay = ttk.Entry(cot_kg)
    o_ngay.insert(0, md.get("ngay_khai_giang") or date.today().isoformat())
    o_ngay.pack(fill=tk.X, pady=(2, 0))

    cot_kt = tk.Frame(hang_ngay, bg=GD.MAU_CARD)
    cot_kt.pack(side=tk.LEFT, fill=tk.X, expand=True)
    tk.Label(cot_kt, text="Kết thúc dự kiến (tự ước tính)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
    o_ngay_kt = ttk.Entry(cot_kt)
    o_ngay_kt.pack(fill=tk.X, pady=(2, 0))

    def _mon_chon() -> dict | None:
        idx = cb_mon.current()
        return ds_mon[idx] if 0 <= idx < len(ds_mon) else None

    def _cap_nhat_ngay_kt_du_kien(_e=None):
        try:
            d_kg = date.fromisoformat(o_ngay.get().strip())
            sb = max(1, int(o_so_buoi.get().strip() or 24))
        except ValueError:
            return
        m = _mon_chon()
        sb_tuan = max(1, int((m or {}).get("so_buoi_tuan_chuan") or 2))
        so_tuan = max(1, math.ceil(sb / sb_tuan))
        d_kt = d_kg + timedelta(days=max(0, so_tuan * 7 - 2))
        o_ngay_kt.delete(0, tk.END)
        o_ngay_kt.insert(0, d_kt.isoformat())

    def _khi_doi_mon(_e=None):
        m = _mon_chon()
        sb = int(md.get("tong_so_buoi_du_kien") or (m or {}).get("so_buoi_chuan") or 24)
        o_so_buoi.delete(0, tk.END)
        o_so_buoi.insert(0, str(sb))
        _cap_nhat_ngay_kt_du_kien()

    def _goi_y_hoc_phi():
        if md.get("don_gia_buoi"):
            return
        idx_k = cb_khoi.current()
        if not (0 <= idx_k < len(ds_khoi)):
            return
        k_obj = ds_khoi[idx_k]
        ht = cb_ht.get().split(" - ")[0]
        if ht == "1_kem_1":
            gia = k_obj.get("don_gia_1_kem_1") or round(float(k_obj.get("don_gia_chuan_buoi") or 150000) * 1.5, -3)
        elif ht == "online":
            gia = k_obj.get("don_gia_online") or k_obj.get("don_gia_chuan_buoi") or 150000
        else:
            gia = k_obj.get("don_gia_chuan_buoi") or 160000
        o_hoc_phi.delete(0, tk.END)
        o_hoc_phi.insert(0, str(int(float(gia))))

    def _khi_doi_ht(_e=None):
        ht = cb_ht.get().split(" - ")[0]
        if ht == "1_kem_1":
            o_si_so.delete(0, tk.END)
            o_si_so.insert(0, "1")
        elif ht in ("tai_trung_tam", "online") and (o_si_so.get().strip() in ("", "1")):
            o_si_so.delete(0, tk.END)
            o_si_so.insert(0, "10")
        _goi_y_hoc_phi()

    cb_mon.bind("<<ComboboxSelected>>", _khi_doi_mon)
    cb_khoi.bind("<<ComboboxSelected>>", lambda _e: _goi_y_hoc_phi())
    cb_ht.bind("<<ComboboxSelected>>", _khi_doi_ht)
    o_so_buoi.bind("<FocusOut>", _cap_nhat_ngay_kt_du_kien)
    o_ngay.bind("<FocusOut>", _cap_nhat_ngay_kt_du_kien)
    _khi_doi_mon()
    _goi_y_hoc_phi()

    def _luu():
        ten = o_ten.get().strip()
        if not ten:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Tên lớp học!", parent=cua_so)
            return
        if not cb_mon.get() or not cb_khoi.get():
            messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn Môn học và Khối lớp!", parent=cua_so)
            return
        ht_chon = cb_ht.get().split(" - ")[0]
        try:
            si_so = int(o_si_so.get().strip())
            tong_buoi = int(o_so_buoi.get().strip())
            hoc_phi = float(o_hoc_phi.get().strip())
            thu_lao = float(o_thu_lao.get().strip())
            if si_so <= 0 or tong_buoi <= 0 or hoc_phi <= 0 or thu_lao <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Sai giá trị", "Sĩ số, tổng số buổi, học phí và thù lao phải là số lớn hơn 0!", parent=cua_so)
            return
        if ht_chon == "1_kem_1" and si_so > 1:
            messagebox.showwarning("Sai sĩ số", "Lớp 1 kèm 1 chỉ được phép có sĩ số tối đa bằng 1!", parent=cua_so)
            return
        if ds_ma_dk and len(ds_ma_dk) > si_so:
            messagebox.showwarning(
                "Vượt sĩ số",
                f"Đang chọn xếp {len(ds_ma_dk)} học viên nhưng sĩ số tối đa chỉ là {si_so}.",
                parent=cua_so,
            )
            return
        ngay_kg = o_ngay.get().strip()
        ngay_kt = o_ngay_kt.get().strip()
        d_kg = None
        d_kt = None
        if ngay_kg:
            try:
                d_kg = date.fromisoformat(ngay_kg)
            except ValueError:
                messagebox.showwarning("Sai định dạng ngày", "Ngày khai giảng phải theo định dạng YYYY-MM-DD!", parent=cua_so)
                return
        if ngay_kt:
            try:
                d_kt = date.fromisoformat(ngay_kt)
            except ValueError:
                messagebox.showwarning("Sai định dạng ngày", "Ngày kết thúc dự kiến phải theo định dạng YYYY-MM-DD!", parent=cua_so)
                return
        if d_kg and d_kt and d_kt < d_kg:
            messagebox.showwarning("Ngày chưa hợp lệ", "Ngày kết thúc dự kiến phải lớn hơn hoặc bằng ngày khai giảng!", parent=cua_so)
            return
        du_lieu = {
            "ten_lop": ten,
            "ma_mon": cb_mon.get().split(" - ")[0],
            "ma_khoi": cb_khoi.get().split(" - ")[0],
            "hinh_thuc_hoc": ht_chon,
            "dia_diem_hoc": o_dia_diem.get().strip() or None,
            "si_so_toi_da": si_so,
            "tong_so_buoi_du_kien": tong_buoi,
            "don_gia_buoi": hoc_phi,
            "don_gia_thu_lao_gs": thu_lao,
            "ngay_khai_giang": ngay_kg or None,
            "ngay_ket_thuc_du_kien": ngay_kt or None,
            "trang_thai": "cho_mo_lop",
        }
        if ds_ma_dk:
            du_lieu["ds_ma_dang_ky"] = ds_ma_dk

        kq = controller.tao_lop_hoc(du_lieu)
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"], parent=cua_so)
            cua_so.destroy()
            if on_xong:
                on_xong()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"], parent=cua_so)

    GD.tao_nut(khung, text="Tạo Lớp & Xếp Học Viên" if ds_ma_dk else "Lưu Lớp Học", icon="check", command=_luu, pady=10).pack(fill=tk.X)
    GD.can_giua_cua_so(cua_so, 520)


class ManHinhLopHoc:
    """Màn hình Quản lý lớp học của Phòng Đào Tạo (nút thao tác nằm ngay trong từng hàng)."""

    NHAN_HINH_THUC = NHAN_HINH_THUC
    NHAN_TRANG_THAI = {
        "cho_mo_lop": "Chờ mở lớp",
        "dang_hoc": "Đang học",
        "tam_dung": "Tạm dừng",
        "ket_thuc": "Kết thúc",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi, on_xem_cho_xep_lop: callable = None):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._on_xem_cho_xep_lop = on_xem_cho_xep_lop
        self._danh_sach_lop: list[dict] = []
        self._lop_dang_chon: dict | None = None
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        khung_cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        khung_cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(khung_cc, text="Trạng thái:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc = ttk.Combobox(
            khung_cc, values=["Tất cả", "cho_mo_lop", "dang_hoc", "tam_dung", "ket_thuc"],
            state="readonly", width=13,
        )
        self.cb_loc.set("Tất cả")
        self.cb_loc.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_loc.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc())

        tk.Label(khung_cc, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim = ttk.Entry(khung_cc, width=18)
        self.o_tim.pack(side=tk.LEFT, padx=(0, 10))
        self.o_tim.bind("<KeyRelease>", lambda _e: self._ap_dung_loc())

        GD.tao_nut(
            khung_cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6,
        ).pack(side=tk.LEFT, padx=(0, 6))

        GD.tao_nut(
            khung_cc, text="Tạo lớp mới", icon="plus", command=self._mo_form_tao_lop,
            mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=6,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.nut_cho_xep = tk.Button(
            khung_cc,
            text="",
            font=(GD.FONT_CHINH, 9, "bold"),
            bg="#FEF3C7",
            fg="#B45309",
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=lambda: self._on_xem_cho_xep_lop() if self._on_xem_cho_xep_lop else None,
        )

        self.nhan_trang_thai = tk.Label(
            khung_cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
            fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD,
        )
        self.nhan_trang_thai.pack(side=tk.RIGHT, padx=6)

        pan = tk.PanedWindow(
            self._khung_cha, orient=tk.VERTICAL, bg=GD.MAU_NEN,
            sashwidth=6, sashrelief=tk.FLAT,
        )
        pan.pack(fill=tk.BOTH, expand=True)

        card_lop = tk.Frame(
            pan, bg=GD.MAU_CARD, padx=14, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        cot_lop = [
            {"ten": "Mã", "weight": 0, "minsize": 52, "anchor": tk.CENTER},
            {"ten": "Tên lớp học", "weight": 3, "minsize": 110, "anchor": tk.W},
            {"ten": "Môn · Khối", "weight": 0, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Hình thức", "weight": 0, "minsize": 84, "anchor": tk.CENTER},
            {"ten": "Sĩ số", "weight": 0, "minsize": 40, "anchor": tk.CENTER},
            {"ten": "Buổi", "weight": 0, "minsize": 42, "anchor": tk.CENTER},
            {"ten": "Học phí", "weight": 0, "minsize": 74, "anchor": tk.CENTER},
            {"ten": "Khai giảng", "weight": 0, "minsize": 78, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 0, "minsize": 78, "anchor": tk.CENTER},
        ]
        self.bang_lop = BangCoHanhDong(
            card_lop,
            cot_cau_hinh=cot_lop,
            cac_nut=[
                {
                    "text": "Xem", "icon": "search", "padx": 4,
                    "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, lop: self._xem_chi_tiet_lop(lop),
                },
                {
                    "text": "Sửa", "icon": "edit", "padx": 4,
                    "mau_nen": "#E0E7FF", "mau_chu": "#4338CA",
                    "on_click": lambda _i, lop: self._mo_form_sua_lop(lop),
                },
                {
                    "text": "Xếp HV", "icon": "user_plus", "padx": 4,
                    "mau_nen": "#ECFDF5", "mau_chu": "#047857",
                    "hien_khi": lambda l: l.get("trang_thai") in ("cho_mo_lop", "dang_hoc"),
                    "on_click": lambda _i, lop: self._mo_form_xep_hoc_vien(lop),
                },
                {
                    "text": "Mở lớp", "icon": "check", "padx": 4,
                    "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
                    "hien_khi": lambda l: l.get("trang_thai") in ("cho_mo_lop", "tam_dung"),
                    "on_click": lambda _i, lop: self._doi_trang_thai(lop, "dang_hoc"),
                },
                {
                    "text": "Dừng", "icon": "lock", "padx": 4,
                    "mau_nen": "#FEF3C7", "mau_chu": "#B45309",
                    "hien_khi": lambda l: l.get("trang_thai") == "dang_hoc",
                    "on_click": lambda _i, lop: self._doi_trang_thai(lop, "tam_dung"),
                },
                {
                    "text": "Đóng", "icon": "x", "padx": 4,
                    "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
                    "hien_khi": lambda l: l.get("trang_thai") != "ket_thuc",
                    "on_click": lambda _i, lop: self._doi_trang_thai(lop, "ket_thuc"),
                },
            ],
            on_chon_dong=lambda _i, lop: self._khi_chon_lop(lop),
            on_bam_nut=lambda _i, lop: self._xem_chi_tiet_lop(lop),
            rong_thao_tac=295,
        )
        self.bang_lop.pack(fill=tk.BOTH, expand=True)
        pan.add(card_lop, minsize=240)

        card_hv = tk.Frame(
            pan, bg=GD.MAU_CARD, padx=14, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        self.nhan_hv_tieu_de = tk.Label(
            card_hv, text="👥 Học viên trong lớp (chọn một lớp ở trên để xem danh sách)",
            font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD,
        )
        self.nhan_hv_tieu_de.pack(anchor=tk.W, pady=(0, 6))

        cot_hv = ("Mã HV", "Họ và tên", "Ngày sinh", "Trường học", "Ngày tham gia", "Trạng thái học")
        cuon_hv = ttk.Scrollbar(card_hv, orient=tk.VERTICAL)
        self.bang_hv = ttk.Treeview(card_hv, columns=cot_hv, show="headings", height=6, yscrollcommand=cuon_hv.set)
        for c, w in zip(cot_hv, [80, 190, 100, 190, 110, 120]):
            self.bang_hv.heading(c, text=c)
            self.bang_hv.column(c, width=w, anchor=tk.W if w > 120 else tk.CENTER)
        cuon_hv.config(command=self.bang_hv.yview)
        self.bang_hv.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        cuon_hv.pack(side=tk.RIGHT, fill=tk.Y)
        pan.add(card_hv, minsize=175)

    def tai_du_lieu(self):
        self.nhan_trang_thai.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_danh_sach_lop()
            kq_cho = self._controller.lay_hop_dong_cho_xep_lop()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat(kq, kq_cho))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq: dict, kq_cho: dict | None = None):
        if not self._khung_cha.winfo_exists():
            return
        self._danh_sach_lop = kq.get("du_lieu") or []
        ds_cho = (kq_cho or {}).get("du_lieu") or []
        if ds_cho and self._on_xem_cho_xep_lop:
            self.nut_cho_xep.config(text=f"Có {len(ds_cho)} HV chờ xếp lớp →")
            if not self.nut_cho_xep.winfo_ismapped():
                self.nut_cho_xep.pack(side=tk.LEFT, padx=(0, 8))
        elif self.nut_cho_xep.winfo_ismapped():
            self.nut_cho_xep.pack_forget()
        self._ap_dung_loc()

    def _ap_dung_loc(self):
        loc = self.cb_loc.get()
        tu_khoa = self.o_tim.get().strip().lower()
        ds_loc = [
            lh for lh in self._danh_sach_lop
            if (loc == "Tất cả" or lh.get("trang_thai") == loc)
            and (
                not tu_khoa
                or tu_khoa in str(lh.get("ma_lop", "")).lower()
                or tu_khoa in str(lh.get("ten_lop", "")).lower()
                or tu_khoa in str(lh.get("ma_mon", "")).lower()
                or tu_khoa in str(lh.get("ma_khoi", "")).lower()
            )
        ]
        self.bang_lop.nap_du_lieu(
            ds_loc,
            row_ids=[lh["ma_lop"] for lh in ds_loc],
            values_fn=lambda lh: (
                lh["ma_lop"],
                lh["ten_lop"],
                f"{lh['ma_mon']} · {lh['ma_khoi']}",
                lh.get("ten_hinh_thuc") or _mo_ta_hinh_thuc(lh.get("hinh_thuc_hoc")),
                lh["si_so_toi_da"],
                f"{int(lh.get('tong_so_buoi_du_kien') or 24)}b",
                f"{lh['don_gia_buoi']:,.0f} đ",
                lh.get("ngay_khai_giang") or "-",
                self.NHAN_TRANG_THAI.get(lh.get("trang_thai"), lh.get("trang_thai") or "-"),
            ),
        )
        self.nhan_trang_thai.config(
            text=f"✓ Tổng: {len(ds_loc)}/{len(self._danh_sach_lop)} lớp",
            fg=GD.MAU_XANH_LA,
        )
        if ds_loc:
            self.bang_lop.chon_dong(0)
            self._khi_chon_lop(ds_loc[0])
        else:
            self._lop_dang_chon = None
            for i in self.bang_hv.get_children():
                self.bang_hv.delete(i)
            self.nhan_hv_tieu_de.config(text="👥 Không có lớp học phù hợp bộ lọc")

    def _khi_chon_lop(self, lop: dict):
        if not lop:
            return
        self._lop_dang_chon = lop
        ma_lop = lop["ma_lop"]
        self.nhan_hv_tieu_de.config(text=f"⏳ Đang tải học viên lớp {lop['ten_lop']} ({ma_lop})...")

        def _tai_hv():
            kq = self._controller.lay_hoc_vien_trong_lop(ma_lop)
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat_hv_lop(lop, kq.get("du_lieu") or []))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai_hv, daemon=True).start()

    def _cap_nhat_hv_lop(self, lop: dict, ds_hv: list[dict]):
        if not self._khung_cha.winfo_exists():
            return
        if not self._lop_dang_chon or self._lop_dang_chon.get("ma_lop") != lop.get("ma_lop"):
            return
        for i in self.bang_hv.get_children():
            self.bang_hv.delete(i)
        self.nhan_hv_tieu_de.config(
            text=f"👥 Học viên lớp {lop['ten_lop']} ({lop['ma_lop']}) — Hiện tại: {len(ds_hv)}/{lop['si_so_toi_da']} HV"
        )
        nhan_tt_hv = {
            "dang_hoc": "Đang học",
            "chuyen_lop": "Đã chuyển lớp",
            "tam_dung": "Đã rút khỏi lớp",
            "da_hoan_thanh": "Hoàn thành",
        }
        for hv in ds_hv:
            tt_hv = nhan_tt_hv.get(hv.get("trang_thai_hoc"), hv.get("trang_thai_hoc") or "-")
            self.bang_hv.insert("", tk.END, values=(
                hv["ma_hoc_vien"],
                hv["ho_ten_hoc_vien"],
                hv.get("ngay_sinh") or "-",
                hv.get("truong_hoc") or "-",
                hv.get("ngay_tham_gia") or "-",
                tt_hv,
            ))

    def _xem_chi_tiet_lop(self, lop: dict):
        if not lop:
            return
        self._khi_chon_lop(lop)
        ds_hv = self._controller.lay_hoc_vien_trong_lop(lop["ma_lop"]).get("du_lieu") or []
        tt = self.NHAN_TRANG_THAI.get(lop.get("trang_thai"), lop.get("trang_thai"))

        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chi tiết lớp học — {lop['ma_lop']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"{lop['ten_lop']} ({lop['ma_lop']})",
                 font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))

        for nhan, gia_tri in [
            ("Môn / Khối", f"{lop['ma_mon']} · {lop['ma_khoi']}"),
            ("Hình thức học", lop.get("ten_hinh_thuc") or _mo_ta_hinh_thuc(lop.get("hinh_thuc_hoc"))),
            ("Địa điểm / Link học", lop.get("dia_diem_hoc") or "Chưa cập nhật"),
            ("Sĩ số hiện tại / Tối đa", f"{len(ds_hv)} / {lop['si_so_toi_da']} học viên"),
            ("Tổng số buổi dự kiến", f"{int(lop.get('tong_so_buoi_du_kien') or 24)} buổi"),
            ("Học phí / buổi", f"{lop['don_gia_buoi']:,.0f} đ"),
            ("Thù lao gia sư / ca", f"{lop['don_gia_thu_lao_gs']:,.0f} đ"),
            ("Ngày khai giảng", lop.get("ngay_khai_giang") or "Chưa ấn định"),
            ("Kết thúc dự kiến", lop.get("ngay_ket_thuc_du_kien") or "Chưa ấn định (tự tính khi sinh buổi)"),
            ("Trạng thái", tt),
        ]:
            dong = tk.Frame(khung, bg=GD.MAU_CARD)
            dong.pack(fill=tk.X, pady=3)
            tk.Label(dong, text=f"{nhan}:", width=22, anchor=tk.W,
                     font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(dong, text=str(gia_tri), anchor=tk.W,
                     font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT)

        tk.Label(khung, text=f"Danh sách học viên ({len(ds_hv)}):", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(10, 4))
        ds_ten = [f"• {h['ho_ten_hoc_vien']} ({h['ma_hoc_vien']}) — {h.get('trang_thai_hoc')}" for h in ds_hv]
        tk.Label(khung, text="\n".join(ds_ten) if ds_ten else "Chưa có học viên nào được xếp vào lớp.",
                 font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD, justify=tk.LEFT).pack(anchor=tk.W)

        GD.tao_nut(khung, text="Đóng", icon="x", command=cs.destroy,
                   mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, pady=8).pack(fill=tk.X, pady=(14, 0))
        GD.can_giua_cua_so(cs, 480)

    def _doi_trang_thai(self, lop: dict, trang_thai_moi: str):
        if not lop:
            return
        nhan = self.NHAN_TRANG_THAI.get(trang_thai_moi, trang_thai_moi)
        luu_y = (
            "\n\n(Lưu ý: Lớp kết thúc sẽ tự động đóng phân công gia sư, hủy các buổi chưa dạy và không thể mở lại.)"
            if trang_thai_moi == "ket_thuc"
            else ""
        )
        if not messagebox.askyesno("Xác nhận", f"Chuyển lớp '{lop['ten_lop']}' ({lop['ma_lop']}) sang trạng thái '{nhan}'?{luu_y}"):
            return
        kq = self._controller.cap_nhat_trang_thai_lop(lop["ma_lop"], trang_thai_moi)
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])

    def _mo_form_tao_lop(self, mac_dinh: dict | None = None):
        mo_form_tao_lop_ho_tro(self._khung_cha, self._controller, self.tai_du_lieu, mac_dinh=mac_dinh)

    def _mo_form_xep_hoc_vien(self, lop: dict):
        if not lop:
            return
        ht_lop = _chuan_hoa_ht(lop.get("hinh_thuc_hoc"))
        ds_dk_all = self._controller.lay_hop_dong_cho_xep_lop().get("du_lieu") or []
        ds_dk = [
            d for d in ds_dk_all
            if d.get("ma_mon") == lop.get("ma_mon")
            and d.get("ma_khoi") == lop.get("ma_khoi")
            and _chuan_hoa_ht(d.get("hinh_thuc_hoc")) == ht_lop
        ]
        if not ds_dk:
            messagebox.showinfo(
                "Không có hợp đồng phù hợp",
                f"Hiện không có hợp đồng 'Chờ Xếp Lớp' nào khớp môn {lop.get('ma_mon')} - khối {lop.get('ma_khoi')} - hình thức {_mo_ta_hinh_thuc(ht_lop)} với lớp {lop.get('ten_lop')}."
            )
            return

        cua_so = tk.Toplevel(self._khung_cha)
        cua_so.title(f"Xếp Học Viên Vào Lớp {lop['ma_lop']}")
        cua_so.configure(bg=GD.MAU_CARD)
        cua_so.grab_set()

        khung = tk.Frame(cua_so, bg=GD.MAU_CARD, padx=24, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            khung,
            text=f"Lớp: {lop['ten_lop']} ({lop['ma_mon']} · {lop['ma_khoi']} · {_mo_ta_hinh_thuc(ht_lop)})",
            font=(GD.FONT_CHINH, 11, "bold"),
            fg=GD.MAU_TIM_CHINH,
            bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 12))

        tk.Label(khung, text="Chọn Hợp đồng đang chờ xếp lớp (*)",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_dk = ttk.Combobox(
            khung,
            values=[
                f"{d['ma_dang_ky']} - {d['ho_ten_hoc_vien']} ({_mo_ta_hinh_thuc(d.get('hinh_thuc_hoc'))}"
                f"{', ' + d['khung_gio_mong_muon'] if d.get('khung_gio_mong_muon') else ''})"
                for d in ds_dk
            ],
            state="readonly",
        )
        cb_dk.current(0)
        cb_dk.pack(fill=tk.X, pady=(4, 18))

        def _xep():
            ma_dk = cb_dk.get().split(" - ")[0]
            kq = self._controller.xep_hoc_vien_vao_lop(lop["ma_lop"], ma_dk)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cua_so)
                cua_so.destroy()
                self._khi_chon_lop(lop)
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cua_so)

        GD.tao_nut(khung, text="Xác Nhận Xếp Vào Lớp", icon="check", command=_xep, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cua_so, 520)

    def _mo_form_sua_lop(self, lop: dict):
        if not lop:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Cập nhật lớp {lop['ma_lop']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Tên lớp học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ten = ttk.Entry(khung)
        o_ten.insert(0, lop["ten_lop"])
        o_ten.pack(fill=tk.X, pady=(2, 8))

        hang_ht = tk.Frame(khung, bg=GD.MAU_CARD)
        hang_ht.pack(fill=tk.X, pady=(0, 8))
        cot_ht = tk.Frame(hang_ht, bg=GD.MAU_CARD)
        cot_ht.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        tk.Label(cot_ht, text="Hình thức học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_ht = ttk.Combobox(
            cot_ht,
            values=[f"{k} - {NHAN_HINH_THUC[k]}" for k in DS_HINH_THUC_KEYS],
            state="readonly",
        )
        ht_cu = _chuan_hoa_ht(lop.get("hinh_thuc_hoc"))
        cb_ht.current(DS_HINH_THUC_KEYS.index(ht_cu) if ht_cu in DS_HINH_THUC_KEYS else 0)
        cb_ht.pack(fill=tk.X, pady=(2, 0))

        cot_dd = tk.Frame(hang_ht, bg=GD.MAU_CARD)
        cot_dd.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(cot_dd, text="Địa điểm / Link học", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_dd = ttk.Entry(cot_dd)
        if lop.get("dia_diem_hoc"):
            o_dd.insert(0, lop["dia_diem_hoc"])
        o_dd.pack(fill=tk.X, pady=(2, 0))

        hang_sl = tk.Frame(khung, bg=GD.MAU_CARD)
        hang_sl.pack(fill=tk.X, pady=(0, 8))
        cot_ss = tk.Frame(hang_sl, bg=GD.MAU_CARD)
        cot_ss.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        tk.Label(cot_ss, text="Sĩ số tối đa (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ss = ttk.Entry(cot_ss)
        o_ss.insert(0, str(lop["si_so_toi_da"]))
        o_ss.pack(fill=tk.X, pady=(2, 0))

        cot_sb = tk.Frame(hang_sl, bg=GD.MAU_CARD)
        cot_sb.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(cot_sb, text="Tổng số buổi khóa (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_sb = ttk.Entry(cot_sb)
        o_sb.insert(0, str(int(lop.get("tong_so_buoi_du_kien") or 24)))
        o_sb.pack(fill=tk.X, pady=(2, 0))

        hang_gia = tk.Frame(khung, bg=GD.MAU_CARD)
        hang_gia.pack(fill=tk.X, pady=(0, 8))
        cot_hp = tk.Frame(hang_gia, bg=GD.MAU_CARD)
        cot_hp.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        tk.Label(cot_hp, text="Học phí / buổi (VNĐ) (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_hp = ttk.Entry(cot_hp)
        o_hp.insert(0, str(int(lop["don_gia_buoi"])))
        o_hp.pack(fill=tk.X, pady=(2, 0))

        cot_tl = tk.Frame(hang_gia, bg=GD.MAU_CARD)
        cot_tl.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(cot_tl, text="Thù lao gia sư / buổi (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_tl = ttk.Entry(cot_tl)
        o_tl.insert(0, str(int(lop["don_gia_thu_lao_gs"])))
        o_tl.pack(fill=tk.X, pady=(2, 0))

        hang_ngay = tk.Frame(khung, bg=GD.MAU_CARD)
        hang_ngay.pack(fill=tk.X, pady=(0, 14))
        cot_kg = tk.Frame(hang_ngay, bg=GD.MAU_CARD)
        cot_kg.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        tk.Label(cot_kg, text="Ngày khai giảng (YYYY-MM-DD)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ng = ttk.Entry(cot_kg)
        o_ng.insert(0, lop.get("ngay_khai_giang") or "")
        o_ng.pack(fill=tk.X, pady=(2, 0))

        cot_kt = tk.Frame(hang_ngay, bg=GD.MAU_CARD)
        cot_kt.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(cot_kt, text="Kết thúc dự kiến (YYYY-MM-DD)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ng_kt = ttk.Entry(cot_kt)
        o_ng_kt.insert(0, lop.get("ngay_ket_thuc_du_kien") or "")
        o_ng_kt.pack(fill=tk.X, pady=(2, 0))

        def _luu():
            ten = o_ten.get().strip()
            if not ten:
                messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Tên lớp học!", parent=cs)
                return
            from datetime import date
            ht_moi = cb_ht.get().split(" - ")[0]
            try:
                si_so = int(o_ss.get().strip())
                tong_buoi = int(o_sb.get().strip())
                hoc_phi = float(o_hp.get().strip())
                thu_lao = float(o_tl.get().strip())
                if si_so <= 0 or tong_buoi <= 0 or hoc_phi <= 0 or thu_lao <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Sai giá trị", "Sĩ số, tổng số buổi, học phí, thù lao phải là số lớn hơn 0!", parent=cs)
                return
            if ht_moi == "1_kem_1" and si_so > 1:
                messagebox.showwarning("Sai sĩ số", "Lớp 1 kèm 1 chỉ được phép có sĩ số tối đa bằng 1!", parent=cs)
                return
            ngay_kg = o_ng.get().strip()
            ngay_kt = o_ng_kt.get().strip()
            d_kg = None
            d_kt = None
            if ngay_kg:
                try:
                    d_kg = date.fromisoformat(ngay_kg)
                except ValueError:
                    messagebox.showwarning("Sai định dạng ngày", "Ngày khai giảng phải theo định dạng YYYY-MM-DD!", parent=cs)
                    return
            if ngay_kt:
                try:
                    d_kt = date.fromisoformat(ngay_kt)
                except ValueError:
                    messagebox.showwarning("Sai định dạng ngày", "Ngày kết thúc dự kiến phải theo định dạng YYYY-MM-DD!", parent=cs)
                    return
            if d_kg and d_kt and d_kt < d_kg:
                messagebox.showwarning("Ngày chưa hợp lệ", "Ngày kết thúc dự kiến phải lớn hơn hoặc bằng ngày khai giảng!", parent=cs)
                return
            dl = {
                "ma_lop": lop["ma_lop"],
                "ten_lop": ten,
                "hinh_thuc_hoc": ht_moi,
                "dia_diem_hoc": o_dd.get().strip() or None,
                "si_so_toi_da": si_so,
                "tong_so_buoi_du_kien": tong_buoi,
                "don_gia_buoi": hoc_phi,
                "don_gia_thu_lao_gs": thu_lao,
                "ngay_khai_giang": ngay_kg or None,
                "ngay_ket_thuc_du_kien": ngay_kt or None,
            }
            kq = self._controller.cap_nhat_thong_tin_lop(dl)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Lưu Thay Đổi", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 490)


class ManHinhChoXepLop:
    """Màn hình tiếp nhận học viên Chờ Xếp Lớp & Đề xuất mở lớp của Phòng Đào Tạo."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._ds_cho: list[dict] = []
        self._ds_lop: list[dict] = []
        self._loi_tai: str | None = None
        self._nhom_dang_loc: tuple[str, str, str] | None = None
        self._dung_giao_dien()

    def _dung_giao_dien(self):
        hop = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        hop.pack(fill=tk.BOTH, expand=True, padx=24, pady=18)

        thanh_td = tk.Frame(hop, bg=GD.MAU_NEN)
        thanh_td.pack(fill=tk.X, pady=(0, 10))
        trai = tk.Frame(thanh_td, bg=GD.MAU_NEN)
        trai.pack(side=tk.LEFT)
        tk.Label(
            trai,
            text="HỌC VIÊN CHỜ XẾP LỚP · ĐỀ XUẤT MỞ LỚP",
            font=(GD.FONT_CHINH, 14, "bold"),
            fg=GD.MAU_TIM_CHINH,
            bg=GD.MAU_NEN,
        ).pack(anchor=tk.W)
        tk.Label(
            trai,
            text="Danh sách học viên đã chốt đăng ký từ CSKH — Hệ thống tự gom theo (Môn · Khối · Hình thức) để Đào tạo biết cần mở lớp nào",
            font=(GD.FONT_CHINH, 9),
            fg=GD.MAU_CHU_PHU,
            bg=GD.MAU_NEN,
        ).pack(anchor=tk.W)

        phai = tk.Frame(thanh_td, bg=GD.MAU_NEN)
        phai.pack(side=tk.RIGHT)
        GD.tao_nut(
            phai,
            text="Mở lớp từ DS chờ",
            icon="plus",
            command=self._mo_form_gom_nhom,
            mau_nen=GD.MAU_TIM_CHINH,
            mau_chu=GD.MAU_CHU_TRANG,
            font_size=9,
            padx=12,
            pady=6,
        ).pack(side=tk.RIGHT, padx=(8, 0))
        GD.tao_nut(
            phai,
            text="Làm mới",
            icon="refresh",
            command=self.tai_du_lieu,
            mau_nen="#EFF6FF",
            mau_chu="#1D4ED8",
            font_size=9,
            padx=12,
            pady=6,
        ).pack(side=tk.RIGHT)

        # Thanh lọc hình thức + tìm kiếm
        khung_loc = tk.Frame(hop, bg=GD.MAU_CARD, padx=12, pady=8, highlightthickness=1, highlightbackground=GD.MAU_VIEN)
        khung_loc.pack(fill=tk.X, pady=(0, 8))
        tk.Label(khung_loc, text="Hình thức:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT)
        self._cb_ht = ttk.Combobox(
            khung_loc,
            values=["Tất cả hình thức"] + [f"{k} - {NHAN_HINH_THUC[k]}" for k in DS_HINH_THUC_KEYS],
            state="readonly",
            width=24,
        )
        self._cb_ht.current(0)
        self._cb_ht.pack(side=tk.LEFT, padx=(6, 14))
        self._cb_ht.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc())

        tk.Label(khung_loc, text="Tìm kiếm:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT)
        self._bien_tu_khoa = tk.StringVar()
        self._bien_tu_khoa.trace_add("write", lambda *_: self._ap_dung_loc())
        o_tim = ttk.Entry(khung_loc, textvariable=self._bien_tu_khoa, width=28)
        o_tim.pack(side=tk.LEFT, padx=(6, 12))

        self._nhan_dem = tk.Label(khung_loc, text="Đang tải dữ liệu...", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD)
        self._nhan_dem.pack(side=tk.RIGHT)

        # Thanh tóm tắt nhóm nhu cầu (Môn - Khối - Hình thức)
        card_nhom = tk.Frame(hop, bg=GD.MAU_CARD, padx=12, pady=8, highlightthickness=1, highlightbackground=GD.MAU_VIEN)
        card_nhom.pack(fill=tk.X, pady=(0, 10))
        tk.Label(
            card_nhom,
            text="Đề xuất lớp cần mở theo (Môn · Khối · Hình thức) — bấm vào thẻ để lọc học viên cùng nhóm:",
            font=(GD.FONT_CHINH, 8, "bold"),
            fg=GD.MAU_CHU_PHU,
            bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 6))
        self._khung_chip_nhom = tk.Frame(card_nhom, bg=GD.MAU_CARD)
        self._khung_chip_nhom.pack(fill=tk.X)

        # Bảng học viên chờ xếp lớp
        card_bang = tk.Frame(hop, bg=GD.MAU_CARD, padx=10, pady=10, highlightthickness=1, highlightbackground=GD.MAU_VIEN)
        card_bang.pack(fill=tk.BOTH, expand=True)

        cot = [
            {"ten": "Mã", "weight": 0, "minsize": 58, "anchor": tk.CENTER},
            {"ten": "Học viên", "weight": 2, "minsize": 115, "anchor": tk.W},
            {"ten": "Môn · Khối", "weight": 0, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Hình thức", "weight": 0, "minsize": 84, "anchor": tk.CENTER},
            {"ten": "B/t", "weight": 0, "minsize": 44, "anchor": tk.CENTER},
            {"ten": "Khung giờ mong muốn", "weight": 2, "minsize": 125, "anchor": tk.W},
            {"ten": "Bắt đầu", "weight": 0, "minsize": 80, "anchor": tk.CENTER},
            {"ten": "Học phí", "weight": 0, "minsize": 78, "anchor": tk.CENTER},
        ]
        self._bang = BangCoHanhDong(
            card_bang,
            cot_cau_hinh=cot,
            cac_nut=[
                {
                    "text": "Xem",
                    "icon": "search",
                    "padx": 5,
                    "mau_nen": "#EDE9FE",
                    "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, d: self._xem_chi_tiet(d),
                },
                {
                    "text": "Xếp sẵn",
                    "icon": "user_plus",
                    "padx": 5,
                    "mau_nen": "#ECFDF5",
                    "mau_chu": "#047857",
                    "on_click": lambda _i, d: self._xep_vao_lop_san(d),
                },
                {
                    "text": "Tạo lớp",
                    "icon": "plus",
                    "padx": 5,
                    "mau_nen": GD.MAU_TIM_CHINH,
                    "mau_chu": GD.MAU_CHU_TRANG,
                    "on_click": lambda _i, d: self._tao_lop_va_xep(d),
                },
            ],
            on_bam_nut=lambda _i, d: self._xem_chi_tiet(d),
            rong_thao_tac=240,
        )
        self._bang.pack(fill=tk.BOTH, expand=True)

    def tai_du_lieu(self):
        self._nhan_dem.config(text="Đang tải dữ liệu...", fg=GD.MAU_CAM)

        def _run():
            kq_dk = self._controller.lay_hop_dong_cho_xep_lop()
            kq_lop = self._controller.lay_danh_sach_lop()

            def _up():
                if not self._khung_cha.winfo_exists():
                    return
                if kq_dk.get("thanh_cong"):
                    self._loi_tai = None
                    self._ds_cho = kq_dk.get("du_lieu") or []
                else:
                    self._loi_tai = kq_dk.get("thong_bao") or "Không tải được danh sách chờ xếp lớp."
                    self._ds_cho = []
                self._ds_lop = kq_lop.get("du_lieu") or []
                self._ve_chip_nhom()
                self._ap_dung_loc()

            self._khung_cha.after(0, _up)

        threading.Thread(target=_run, daemon=True).start()

    def _ve_chip_nhom(self):
        for w in self._khung_chip_nhom.winfo_children():
            w.destroy()

        if self._loi_tai:
            tk.Label(
                self._khung_chip_nhom,
                text=f"Lỗi tải dữ liệu: {self._loi_tai}",
                font=(GD.FONT_CHINH, 9, "bold"),
                fg=GD.MAU_DO,
                bg=GD.MAU_CARD,
            ).pack(anchor=tk.W)
            return

        if not self._ds_cho:
            tk.Label(
                self._khung_chip_nhom,
                text="Hiện chưa có hồ sơ hợp đồng nào ở trạng thái Chờ xếp lớp (cho_xep_lop).",
                font=(GD.FONT_CHINH, 9, "italic"),
                fg=GD.MAU_CHU_PHU,
                bg=GD.MAU_CARD,
            ).pack(anchor=tk.W)
            return

        nhom: dict[tuple[str, str, str], int] = {}
        for d in self._ds_cho:
            khoa = (d.get("ma_mon") or "", d.get("ma_khoi") or "", _chuan_hoa_ht(d.get("hinh_thuc_hoc")))
            nhom[khoa] = nhom.get(khoa, 0) + 1

        def _chon_nhom(k: tuple[str, str, str] | None):
            self._nhom_dang_loc = None if self._nhom_dang_loc == k else k
            self._ve_chip_nhom()
            self._ap_dung_loc()

        tat_ca_btn = tk.Button(
            self._khung_chip_nhom,
            text=f"Tất cả ({len(self._ds_cho)} HV)",
            font=(GD.FONT_CHINH, 8, "bold"),
            bg=GD.MAU_TIM_CHINH if self._nhom_dang_loc is None else "#F0ECFA",
            fg=GD.MAU_CHU_TRANG if self._nhom_dang_loc is None else GD.MAU_TIM_CHINH,
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=lambda: _chon_nhom(None),
        )
        tat_ca_btn.pack(side=tk.LEFT, padx=(0, 6), pady=2)

        for khoa, so_luong in sorted(nhom.items(), key=lambda x: (-x[1], x[0])):
            mm, mk, ht = khoa
            dang_chon = self._nhom_dang_loc == khoa
            nut = tk.Button(
                self._khung_chip_nhom,
                text=f"{mm} · {mk} · {_mo_ta_hinh_thuc(ht)} ({so_luong} HV chờ)",
                font=(GD.FONT_CHINH, 8, "bold" if dang_chon else "normal"),
                bg=GD.MAU_TIM_CHINH if dang_chon else "#F4F6FB",
                fg=GD.MAU_CHU_TRANG if dang_chon else GD.MAU_CHU_CHINH,
                bd=1,
                relief=tk.SOLID,
                padx=9,
                pady=3,
                cursor="hand2",
                command=lambda k=khoa: _chon_nhom(k),
            )
            nut.pack(side=tk.LEFT, padx=(0, 6), pady=2)

    def _ap_dung_loc(self):
        ht_chon = self._cb_ht.get()
        ma_ht = ht_chon.split(" - ")[0] if " - " in ht_chon else None
        tu_khoa = self._bien_tu_khoa.get().strip().lower()

        ket_qua = []
        for d in self._ds_cho:
            ht = _chuan_hoa_ht(d.get("hinh_thuc_hoc"))
            if ma_ht and ht != ma_ht:
                continue
            if self._nhom_dang_loc:
                khoa = (d.get("ma_mon") or "", d.get("ma_khoi") or "", ht)
                if khoa != self._nhom_dang_loc:
                    continue
            if tu_khoa:
                chuoi = " ".join([
                    str(d.get("ma_dang_ky") or ""),
                    str(d.get("ho_ten_hoc_vien") or ""),
                    str(d.get("ma_mon") or ""),
                    str(d.get("ma_khoi") or ""),
                    str(d.get("khung_gio_mong_muon") or ""),
                    str(d.get("muc_tieu_hoc_tap") or ""),
                ]).lower()
                if tu_khoa not in chuoi:
                    continue
            ket_qua.append(d)

        if self._loi_tai:
            self._nhan_dem.config(text=f"Lỗi: {self._loi_tai}", fg=GD.MAU_DO)
        else:
            self._nhan_dem.config(text=f"Hiển thị {len(ket_qua)} / {len(self._ds_cho)} hồ sơ chờ xếp lớp", fg=GD.MAU_TIM_CHINH)

        self._bang.nap_du_lieu(
            ket_qua,
            row_ids=[str(d.get("ma_dang_ky") or i) for i, d in enumerate(ket_qua)],
            values_fn=lambda d: (
                d.get("ma_dang_ky") or "",
                d.get("ho_ten_hoc_vien") or "",
                f"{d.get('ma_mon') or ''} · {d.get('ma_khoi') or ''}",
                _mo_ta_hinh_thuc(d.get("hinh_thuc_hoc")),
                f"{int(d.get('so_buoi_tuan') or 2)}b/t",
                d.get("khung_gio_mong_muon") or "-",
                d.get("ngay_du_kien_bat_dau") or "-",
                f"{float(d.get('muc_phi_thoa_thuan') or 0):,.0f} đ/b",
            ),
        )

    def _xem_chi_tiet(self, dk: dict):
        if not dk:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Hồ sơ chờ xếp lớp · {dk['ma_dang_ky']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()

        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)
        tk.Label(
            khung,
            text=f"{dk.get('ho_ten_hoc_vien', '')} ({dk['ma_dang_ky']})",
            font=(GD.FONT_CHINH, 13, "bold"),
            fg=GD.MAU_TIM_CHINH,
            bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 10))

        for nhan, gia_tri in [
            ("Môn / Khối", f"{dk.get('ma_mon')} · {dk.get('ma_khoi')}"),
            ("Hình thức đăng ký", _mo_ta_hinh_thuc(dk.get("hinh_thuc_hoc"))),
            ("Số buổi / tuần", f"{int(dk.get('so_buoi_tuan') or 2)} buổi/tuần"),
            ("Khung giờ mong muốn", dk.get("khung_gio_mong_muon") or "Chưa ghi rõ"),
            ("Mục tiêu học tập", dk.get("muc_tieu_hoc_tap") or "Chưa ghi rõ"),
            ("Địa điểm đề xuất", dk.get("dia_diem_hoc") or "Theo trung tâm / thỏa thuận"),
            ("Học phí thỏa thuận", f"{float(dk.get('muc_phi_thoa_thuan') or 0):,.0f} đ/buổi"),
            ("Bắt đầu dự kiến", dk.get("ngay_du_kien_bat_dau") or "Chưa ấn định"),
            ("Cam kết / Ghi chú", dk.get("dieu_khoan_cam_ket") or "Không có"),
        ]:
            hang = tk.Frame(khung, bg=GD.MAU_CARD)
            hang.pack(fill=tk.X, pady=3)
            tk.Label(hang, text=f"{nhan}:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, width=20, anchor=tk.W).pack(side=tk.LEFT)
            tk.Label(hang, text=gia_tri, font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD, wraplength=320, justify=tk.LEFT).pack(side=tk.LEFT, fill=tk.X, expand=True)

        GD.tao_nut(khung, text="Đóng", command=cs.destroy, mau_nen=GD.MAU_VIEN, mau_chu=GD.MAU_CHU_CHINH, pady=8).pack(fill=tk.X, pady=(14, 0))
        GD.can_giua_cua_so(cs, 520)

    def _xep_vao_lop_san(self, dk: dict):
        if not dk:
            return
        ht_dk = _chuan_hoa_ht(dk.get("hinh_thuc_hoc"))
        lop_phu_hop = [
            lh for lh in self._ds_lop
            if lh.get("ma_mon") == dk.get("ma_mon")
            and lh.get("ma_khoi") == dk.get("ma_khoi")
            and _chuan_hoa_ht(lh.get("hinh_thuc_hoc")) == ht_dk
            and lh.get("trang_thai") in ("cho_mo_lop", "dang_hoc")
        ]
        if not lop_phu_hop:
            hoi = messagebox.askyesno(
                "Chưa có lớp phù hợp",
                f"Chưa có lớp đang mở nào khớp {dk.get('ma_mon')} · {dk.get('ma_khoi')} · {_mo_ta_hinh_thuc(ht_dk)}.\n"
                "Bạn có muốn mở ngay form Tạo lớp mới và xếp học viên này vào không?",
                parent=self._khung_cha,
            )
            if hoi:
                self._tao_lop_va_xep(dk)
            return

        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Xếp {dk['ho_ten_hoc_vien']} vào lớp có sẵn")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()

        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)
        tk.Label(
            khung,
            text=f"{dk['ho_ten_hoc_vien']} ({dk['ma_dang_ky']})",
            font=(GD.FONT_CHINH, 12, "bold"),
            fg=GD.MAU_TIM_CHINH,
            bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 4))
        tk.Label(
            khung,
            text=f"Nhu cầu: {dk.get('ma_mon')} · {dk.get('ma_khoi')} · {_mo_ta_hinh_thuc(ht_dk)}"
            + (f" · {dk['khung_gio_mong_muon']}" if dk.get("khung_gio_mong_muon") else ""),
            font=(GD.FONT_CHINH, 9),
            fg=GD.MAU_CHU_PHU,
            bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 12))

        tk.Label(khung, text="Chọn lớp phù hợp (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_lop = ttk.Combobox(
            khung,
            values=[
                f"{lh['ma_lop']} - {lh['ten_lop']} ({_mo_ta_hinh_thuc(lh.get('hinh_thuc_hoc'))}, tối đa {lh['si_so_toi_da']})"
                for lh in lop_phu_hop
            ],
            state="readonly",
        )
        cb_lop.current(0)
        cb_lop.pack(fill=tk.X, pady=(4, 16))

        def _xac_nhan():
            ma_lop = cb_lop.get().split(" - ")[0]
            kq = self._controller.xep_hoc_vien_vao_lop(ma_lop, dk["ma_dang_ky"])
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Xác Nhận Xếp Vào Lớp", icon="check", command=_xac_nhan, pady=9).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 500)

    def _tao_lop_va_xep(self, dk: dict):
        if not dk:
            return
        ht = _chuan_hoa_ht(dk.get("hinh_thuc_hoc"))
        ten_goi_y = f"Lớp {dk.get('ma_mon')} {dk.get('ma_khoi')} - {_mo_ta_hinh_thuc(ht)}"
        if ht == "1_kem_1":
            ten_goi_y = f"1 kèm 1 {dk.get('ma_mon')} {dk.get('ma_khoi')} - {dk.get('ho_ten_hoc_vien', '')}"
        mac_dinh = {
            "ten_lop": ten_goi_y,
            "ma_mon": dk.get("ma_mon"),
            "ma_khoi": dk.get("ma_khoi"),
            "hinh_thuc_hoc": ht,
            "dia_diem_hoc": dk.get("dia_diem_hoc"),
            "si_so_toi_da": 1 if ht == "1_kem_1" else 10,
            "don_gia_buoi": dk.get("muc_phi_thoa_thuan") or 160000,
            "ngay_khai_giang": dk.get("ngay_du_kien_bat_dau"),
            "ds_ma_dang_ky": [dk["ma_dang_ky"]],
            "mo_ta_nhom": (
                f"Tạo lớp & xếp ngay HV {dk.get('ho_ten_hoc_vien')} ({dk['ma_dang_ky']})"
                + (f" · Giờ mong muốn: {dk['khung_gio_mong_muon']}" if dk.get("khung_gio_mong_muon") else "")
            ),
        }
        mo_form_tao_lop_ho_tro(self._khung_cha, self._controller, self.tai_du_lieu, mac_dinh=mac_dinh)

    def _mo_form_gom_nhom(self):
        if not self._ds_cho:
            messagebox.showinfo("Chưa có hồ sơ", "Hiện chưa có học viên nào ở trạng thái Chờ xếp lớp.", parent=self._khung_cha)
            return

        nhom: dict[tuple[str, str, str], list[dict]] = {}
        for d in self._ds_cho:
            khoa = (d.get("ma_mon") or "", d.get("ma_khoi") or "", _chuan_hoa_ht(d.get("hinh_thuc_hoc")))
            nhom.setdefault(khoa, []).append(d)

        ds_khoa = sorted(nhom.keys(), key=lambda k: (-len(nhom[k]), k))
        if self._nhom_dang_loc and self._nhom_dang_loc in nhom:
            idx_md = ds_khoa.index(self._nhom_dang_loc)
        else:
            idx_md = 0

        cs = tk.Toplevel(self._khung_cha)
        cs.title("Mở Lớp Mới Từ Danh Sách Chờ")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()

        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)
        tk.Label(
            khung,
            text="Chọn nhóm (Môn · Khối · Hình thức) và tick học viên để mở lớp & xếp ngay",
            font=(GD.FONT_CHINH, 11, "bold"),
            fg=GD.MAU_TIM_CHINH,
            bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 10))

        cb_nhom = ttk.Combobox(
            khung,
            values=[f"{mm} · {mk} · {_mo_ta_hinh_thuc(ht)} ({len(nhom[(mm, mk, ht)])} HV chờ)" for (mm, mk, ht) in ds_khoa],
            state="readonly",
        )
        cb_nhom.current(idx_md)
        cb_nhom.pack(fill=tk.X, pady=(0, 10))

        khung_ds = tk.Frame(khung, bg="#F8FAFC", padx=10, pady=8, highlightthickness=1, highlightbackground=GD.MAU_VIEN)
        khung_ds.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        bien_tick: list[tuple[dict, tk.BooleanVar]] = []

        def _nap_danh_sach(_e=None):
            for w in khung_ds.winfo_children():
                w.destroy()
            bien_tick.clear()
            khoa = ds_khoa[cb_nhom.current()]
            ds_hv = nhom[khoa]
            _, _, ht = khoa
            for i, d in enumerate(ds_hv):
                mac_dinh_tick = (i == 0) if ht == "1_kem_1" else True
                var = tk.BooleanVar(value=mac_dinh_tick)
                bien_tick.append((d, var))
                mo_ta = (
                    f"{d['ma_dang_ky']} - {d.get('ho_ten_hoc_vien')} · "
                    f"{int(d.get('so_buoi_tuan') or 2)}b/t · "
                    f"Giờ: {d.get('khung_gio_mong_muon') or 'Chưa rõ'} · "
                    f"HP: {float(d.get('muc_phi_thoa_thuan') or 0):,.0f}đ"
                )
                ttk.Checkbutton(khung_ds, text=mo_ta, variable=var).pack(anchor=tk.W, pady=2)

        cb_nhom.bind("<<ComboboxSelected>>", _nap_danh_sach)
        _nap_danh_sach()

        def _tiep_tuc():
            khoa = ds_khoa[cb_nhom.current()]
            mm, mk, ht = khoa
            duoc_chon = [d for d, var in bien_tick if var.get()]
            if not duoc_chon:
                messagebox.showwarning("Chưa chọn học viên", "Vui lòng chọn ít nhất 1 học viên để xếp vào lớp!", parent=cs)
                return
            if ht == "1_kem_1" and len(duoc_chon) > 1:
                messagebox.showwarning("Không hợp lệ", "Hình thức 1 kèm 1 chỉ chọn được tối đa 1 học viên cho 1 lớp!", parent=cs)
                return

            ds_ma = [d["ma_dang_ky"] for d in duoc_chon]
            hp_tb = round(sum(float(d.get("muc_phi_thoa_thuan") or 160000) for d in duoc_chon) / len(duoc_chon))
            ngay_som = next((d.get("ngay_du_kien_bat_dau") for d in duoc_chon if d.get("ngay_du_kien_bat_dau")), None)
            dia_diem = next((d.get("dia_diem_hoc") for d in duoc_chon if d.get("dia_diem_hoc")), None)
            khung_gio = ", ".join(sorted({d["khung_gio_mong_muon"] for d in duoc_chon if d.get("khung_gio_mong_muon")}))
            ten_lop = (
                f"1 kèm 1 {mm} {mk} - {duoc_chon[0].get('ho_ten_hoc_vien')}"
                if ht == "1_kem_1"
                else f"Lớp {mm} {mk} - {_mo_ta_hinh_thuc(ht)}"
            )
            cs.destroy()
            mo_form_tao_lop_ho_tro(
                self._khung_cha,
                self._controller,
                self.tai_du_lieu,
                mac_dinh={
                    "ten_lop": ten_lop,
                    "ma_mon": mm,
                    "ma_khoi": mk,
                    "hinh_thuc_hoc": ht,
                    "dia_diem_hoc": dia_diem,
                    "si_so_toi_da": 1 if ht == "1_kem_1" else max(10, len(duoc_chon)),
                    "don_gia_buoi": hp_tb,
                    "ngay_khai_giang": ngay_som,
                    "ds_ma_dang_ky": ds_ma,
                    "mo_ta_nhom": f"Mở lớp & xếp {len(duoc_chon)} HV ({', '.join(ds_ma)})" + (f" · Giờ: {khung_gio}" if khung_gio else ""),
                },
            )

        GD.tao_nut(khung, text="Mở Form Tạo Lớp Với Nhóm Đã Chọn", icon="check", command=_tiep_tuc, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 580)
