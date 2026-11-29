# =============================================================================
# CLIENT VIEW: DANH MỤC ĐÀO TẠO (KHỐI / CẤP ĐỘ & MÔN HỌC) - MAN_HINH_DANH_MUC_DT.PY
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


class ManHinhKhoiCapDo:
    """Màn hình Khối / Cấp độ & Học phí chuẩn (thao tác trực tiếp trên từng hàng)."""

    NHAN_TRANG_THAI = {"dang_ap_dung": "Đang áp dụng", "tam_ngung": "Tạm ngừng"}

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._ds_khoi: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        cc.pack(fill=tk.X, pady=(0, 12))

        GD.tao_nut(
            cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6,
        ).pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(
            cc, text="Thêm khối / cấp độ", icon="plus", command=lambda: self._mo_form(None),
            mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=6,
        ).pack(side=tk.LEFT, padx=(0, 12))

        tk.Label(cc, text="Trạng thái:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc = ttk.Combobox(cc, values=["Tất cả", "dang_ap_dung", "tam_ngung"],
                                   state="readonly", width=13)
        self.cb_loc.set("Tất cả")
        self.cb_loc.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_loc.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc())

        tk.Label(cc, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim = ttk.Entry(cc, width=18)
        self.o_tim.pack(side=tk.LEFT)
        self.o_tim.bind("<KeyRelease>", lambda _e: self._ap_dung_loc())

        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        card.pack(fill=tk.BOTH, expand=True)

        cot = [
            {"ten": "Mã khối", "weight": 0, "minsize": 90, "anchor": tk.CENTER},
            {"ten": "Tên khối / cấp độ", "weight": 2, "minsize": 210, "anchor": tk.W},
            {"ten": "Cấp học", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Đơn giá chuẩn/buổi", "weight": 1, "minsize": 150, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 120, "anchor": tk.CENTER},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cot,
            cac_nut=[
                {
                    "text": "Cập nhật", "icon": "edit",
                    "mau_nen": "#E0E7FF", "mau_chu": "#4338CA",
                    "on_click": lambda _i, k: self._mo_form(k),
                },
                {
                    "text": "Ngừng", "icon": "lock",
                    "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
                    "hien_khi": lambda k: k.get("trang_thai") == "dang_ap_dung",
                    "on_click": lambda _i, k: self._doi_trang_thai(k, "tam_ngung"),
                },
                {
                    "text": "Áp dụng", "icon": "check",
                    "mau_nen": "#ECFDF5", "mau_chu": "#047857",
                    "hien_khi": lambda k: k.get("trang_thai") != "dang_ap_dung",
                    "on_click": lambda _i, k: self._doi_trang_thai(k, "dang_ap_dung"),
                },
            ],
            on_bam_nut=lambda _i, k: self._mo_form(k),
            rong_thao_tac=210,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

    def tai_du_lieu(self):
        self.nhan_tt.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_danh_muc_khoi(tat_ca=True)
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        self._ds_khoi = kq.get("du_lieu") or []
        self._ap_dung_loc()

    def _ap_dung_loc(self):
        loc = self.cb_loc.get()
        tu_khoa = self.o_tim.get().strip().lower()
        ds_loc = [
            k for k in self._ds_khoi
            if (loc == "Tất cả" or k.get("trang_thai") == loc)
            and (
                not tu_khoa
                or tu_khoa in str(k.get("ma_khoi", "")).lower()
                or tu_khoa in str(k.get("ten_khoi", "")).lower()
                or tu_khoa in str(k.get("cap_hoc", "")).lower()
            )
        ]
        self.bang.nap_du_lieu(
            ds_loc,
            row_ids=[k["ma_khoi"] for k in ds_loc],
            values_fn=lambda k: (
                k["ma_khoi"],
                k["ten_khoi"],
                k["cap_hoc"],
                f"{k['don_gia_chuan_buoi']:,.0f} đ",
                self.NHAN_TRANG_THAI.get(k.get("trang_thai"), k.get("trang_thai") or "-"),
            ),
        )
        self.nhan_tt.config(text=f"✓ Tổng: {len(ds_loc)}/{len(self._ds_khoi)} khối", fg=GD.MAU_XANH_LA)

    def _doi_trang_thai(self, khoi: dict, tt_moi: str):
        if not khoi:
            return
        hanh_dong = "tạm ngừng" if tt_moi == "tam_ngung" else "kích hoạt áp dụng"
        if not messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn {hanh_dong} khối '{khoi['ten_khoi']}' ({khoi['ma_khoi']})?"):
            return
        kq = self._controller.cap_nhat_khoi({"ma_khoi": khoi["ma_khoi"], "trang_thai": tt_moi})
        if kq["thanh_cong"]:
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])

    def _mo_form(self, k_sua: dict | None):
        cs = tk.Toplevel(self._khung_cha)
        cs.title("Cập nhật khối / cấp độ" if k_sua else "Thêm khối / cấp độ")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Mã khối (*) (VD: LOP_9, LOP_12)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ma = ttk.Entry(khung)
        if k_sua:
            o_ma.insert(0, k_sua["ma_khoi"])
            o_ma.config(state="disabled")
        o_ma.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Tên khối / cấp độ (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ten = ttk.Entry(khung)
        if k_sua:
            o_ten.insert(0, k_sua["ten_khoi"])
        o_ten.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Cấp học (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_cap = ttk.Combobox(khung, values=["tieu_hoc", "thcs", "thpt", "luyen_thi_dai_hoc"], state="readonly")
        cap_mac_dinh = k_sua["cap_hoc"] if k_sua else "thpt"
        if cap_mac_dinh not in ("tieu_hoc", "thcs", "thpt", "luyen_thi_dai_hoc"):
            cap_mac_dinh = "luyen_thi_dai_hoc"
        cb_cap.set(cap_mac_dinh)
        cb_cap.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Đơn giá chuẩn / buổi (VNĐ) (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_gia = ttk.Entry(khung)
        o_gia.insert(0, str(int(k_sua["don_gia_chuan_buoi"])) if k_sua else "180000")
        o_gia.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            ma = o_ma.get().strip().upper()
            ten = o_ten.get().strip()
            if not ma or not ten:
                messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đầy đủ Mã khối và Tên khối.", parent=cs)
                return
            try:
                don_gia = float(o_gia.get().strip())
                if don_gia <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Sai định dạng", "Đơn giá chuẩn phải là số lớn hơn 0!", parent=cs)
                return
            dl = {
                "ma_khoi": ma,
                "ten_khoi": ten,
                "cap_hoc": cb_cap.get(),
                "don_gia_chuan_buoi": don_gia,
                "trang_thai": k_sua.get("trang_thai", "dang_ap_dung") if k_sua else "dang_ap_dung",
            }
            kq = self._controller.cap_nhat_khoi(dl) if k_sua else self._controller.them_khoi(dl)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Lưu Khối / Cấp Độ", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 430)


class ManHinhMonHoc:
    """Màn hình Môn học (thao tác trực tiếp trên từng hàng)."""

    NHAN_TRANG_THAI = {"dang_day": "Đang dạy", "tam_ngung": "Tạm ngừng"}

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._ds_mon: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        cc.pack(fill=tk.X, pady=(0, 12))

        GD.tao_nut(
            cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6,
        ).pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(
            cc, text="Thêm môn học", icon="plus", command=lambda: self._mo_form(None),
            mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=6,
        ).pack(side=tk.LEFT, padx=(0, 12))

        tk.Label(cc, text="Trạng thái:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc = ttk.Combobox(cc, values=["Tất cả", "dang_day", "tam_ngung"],
                                   state="readonly", width=13)
        self.cb_loc.set("Tất cả")
        self.cb_loc.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_loc.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc())

        tk.Label(cc, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim = ttk.Entry(cc, width=18)
        self.o_tim.pack(side=tk.LEFT)
        self.o_tim.bind("<KeyRelease>", lambda _e: self._ap_dung_loc())

        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        card.pack(fill=tk.BOTH, expand=True)

        cot = [
            {"ten": "Mã môn", "weight": 0, "minsize": 85, "anchor": tk.CENTER},
            {"ten": "Tên môn học", "weight": 1, "minsize": 150, "anchor": tk.W},
            {"ten": "Khóa chuẩn", "weight": 0, "minsize": 125, "anchor": tk.CENTER},
            {"ten": "Mô tả khung chương trình", "weight": 3, "minsize": 250, "anchor": tk.W},
            {"ten": "Trạng thái", "weight": 1, "minsize": 110, "anchor": tk.CENTER},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cot,
            cac_nut=[
                {
                    "text": "Cập nhật", "icon": "edit",
                    "mau_nen": "#E0E7FF", "mau_chu": "#4338CA",
                    "on_click": lambda _i, m: self._mo_form(m),
                },
                {
                    "text": "Ngừng dạy", "icon": "lock",
                    "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
                    "hien_khi": lambda m: m.get("trang_thai") == "dang_day",
                    "on_click": lambda _i, m: self._doi_trang_thai(m, "tam_ngung"),
                },
                {
                    "text": "Mở dạy", "icon": "check",
                    "mau_nen": "#ECFDF5", "mau_chu": "#047857",
                    "hien_khi": lambda m: m.get("trang_thai") != "dang_day",
                    "on_click": lambda _i, m: self._doi_trang_thai(m, "dang_day"),
                },
            ],
            on_bam_nut=lambda _i, m: self._mo_form(m),
            rong_thao_tac=220,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

    def tai_du_lieu(self):
        self.nhan_tt.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_danh_muc_mon(tat_ca=True)
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        self._ds_mon = kq.get("du_lieu") or []
        self._ap_dung_loc()

    def _ap_dung_loc(self):
        loc = self.cb_loc.get()
        tu_khoa = self.o_tim.get().strip().lower()
        ds_loc = [
            m for m in self._ds_mon
            if (loc == "Tất cả" or m.get("trang_thai") == loc)
            and (
                not tu_khoa
                or tu_khoa in str(m.get("ma_mon", "")).lower()
                or tu_khoa in str(m.get("ten_mon", "")).lower()
                or tu_khoa in str(m.get("mo_ta", "")).lower()
            )
        ]
        self.bang.nap_du_lieu(
            ds_loc,
            row_ids=[m["ma_mon"] for m in ds_loc],
            values_fn=lambda m: (
                m["ma_mon"],
                m["ten_mon"],
                f"{int(m.get('so_buoi_chuan') or 24)}b · {int(m.get('so_buoi_tuan_chuan') or 2)}b/tuần",
                m.get("mo_ta") or "-",
                self.NHAN_TRANG_THAI.get(m.get("trang_thai"), m.get("trang_thai") or "-"),
            ),
        )
        self.nhan_tt.config(text=f"✓ Tổng: {len(ds_loc)}/{len(self._ds_mon)} môn", fg=GD.MAU_XANH_LA)

    def _doi_trang_thai(self, mon: dict, tt_moi: str):
        if not mon:
            return
        hanh_dong = "tạm ngừng giảng dạy" if tt_moi == "tam_ngung" else "mở dạy lại"
        if not messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn {hanh_dong} môn '{mon['ten_mon']}' ({mon['ma_mon']})?"):
            return
        kq = self._controller.cap_nhat_mon({"ma_mon": mon["ma_mon"], "trang_thai": tt_moi})
        if kq["thanh_cong"]:
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])

    def _mo_form(self, m_sua: dict | None):
        cs = tk.Toplevel(self._khung_cha)
        cs.title("Cập nhật môn học" if m_sua else "Thêm môn học mới")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Mã môn (*) (VD: TOAN, ANH, HOA)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ma = ttk.Entry(khung)
        if m_sua:
            o_ma.insert(0, m_sua["ma_mon"])
            o_ma.config(state="disabled")
        o_ma.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Tên môn học (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ten = ttk.Entry(khung)
        if m_sua:
            o_ten.insert(0, m_sua["ten_mon"])
        o_ten.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Mô tả khung chương trình", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_mt = ttk.Entry(khung)
        if m_sua:
            o_mt.insert(0, m_sua.get("mo_ta") or "")
        o_mt.pack(fill=tk.X, pady=(2, 8))

        hang_buoi = tk.Frame(khung, bg=GD.MAU_CARD)
        hang_buoi.pack(fill=tk.X, pady=(0, 14))
        cot_sb = tk.Frame(hang_buoi, bg=GD.MAU_CARD)
        cot_sb.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        tk.Label(cot_sb, text="Tổng số buổi chuẩn / khóa (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_sb = ttk.Entry(cot_sb)
        o_sb.insert(0, str(int(m_sua.get("so_buoi_chuan") or 24)) if m_sua else "24")
        o_sb.pack(fill=tk.X, pady=(2, 0))

        cot_sbt = tk.Frame(hang_buoi, bg=GD.MAU_CARD)
        cot_sbt.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(cot_sbt, text="Số buổi / tuần mặc định (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_sbt = ttk.Entry(cot_sbt)
        o_sbt.insert(0, str(int(m_sua.get("so_buoi_tuan_chuan") or 2)) if m_sua else "2")
        o_sbt.pack(fill=tk.X, pady=(2, 0))

        def _luu():
            ma = o_ma.get().strip().upper()
            ten = o_ten.get().strip()
            if not ma or not ten:
                messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đầy đủ Mã môn và Tên môn.", parent=cs)
                return
            try:
                so_buoi_chuan = int(o_sb.get().strip())
                so_buoi_tuan = int(o_sbt.get().strip())
                if so_buoi_chuan <= 0 or not (1 <= so_buoi_tuan <= 7):
                    raise ValueError
            except ValueError:
                messagebox.showwarning(
                    "Sai giá trị",
                    "Tổng số buổi chuẩn phải > 0 và Số buổi/tuần phải từ 1 đến 7.",
                    parent=cs,
                )
                return
            dl = {
                "ma_mon": ma,
                "ten_mon": ten,
                "mo_ta": o_mt.get().strip(),
                "so_buoi_chuan": so_buoi_chuan,
                "so_buoi_tuan_chuan": so_buoi_tuan,
                "trang_thai": m_sua.get("trang_thai", "dang_day") if m_sua else "dang_day",
            }
            kq = self._controller.cap_nhat_mon(dl) if m_sua else self._controller.them_mon(dl)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Lưu Môn Học", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 430)
