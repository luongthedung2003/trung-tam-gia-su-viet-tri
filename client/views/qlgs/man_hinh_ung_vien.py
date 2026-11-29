# =============================================================================
# CLIENT VIEW: ỨNG VIÊN GIA SƯ (QLGS) - CLIENT/VIEWS/QLGS/MAN_HINH_UNG_VIEN.PY
# Đủ 5 thao tác lá (P2.1), chỉ hiển thị hồ sơ Ứng viên (không lẫn Gia sư chính thức),
# toàn bộ thao tác đặt trực tiếp trên từng hàng của bảng:
#   1. Tiếp nhận hồ sơ ứng viên
#   2. Xem danh sách ứng viên (lọc trạng thái + tìm kiếm)
#   3. Xem chi tiết hồ sơ ứng viên
#   4. Kiểm tra hồ sơ / chấm điểm dạy thử 15p (cho_phong_van)
#   5. Duyệt chính thức (chinh_thuc) hoặc Từ chối (khong_dat)
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.qlgs_gia_su_controller import QlgsGiaSuController
from client.utils import giao_dien as GD
from client.utils.bang_hanh_dong import BangCoHanhDong
from client.utils.xem_minh_chung import mo_xem_minh_chung


class ManHinhUngVien:
    """Màn hình quản lý Ứng viên Gia sư (QLGS) — thao tác đặt trong từng hàng."""

    TRANG_THAI_UNG_VIEN = ("ung_vien_moi", "cho_phong_van", "khong_dat")

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = QlgsGiaSuController(ket_noi)
        self._tat_ca_gs = []
        self._ds_uv = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        khung_cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                            highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        khung_cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(khung_cc, text="Lọc ứng viên:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc = ttk.Combobox(
            khung_cc,
            values=["Đang tuyển (Mới & Chờ PV)", "ung_vien_moi", "cho_phong_van", "khong_dat", "Tất cả ứng viên"],
            state="readonly", width=24,
        )
        self.cb_loc.set("Đang tuyển (Mới & Chờ PV)")
        self.cb_loc.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_loc.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_bo_loc())

        tk.Label(khung_cc, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim = ttk.Entry(khung_cc, width=20)
        self.o_tim.pack(side=tk.LEFT, padx=(0, 10))
        self.o_tim.bind("<KeyRelease>", lambda _e: self._ap_dung_bo_loc())

        GD.tao_nut(khung_cc, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(khung_cc, text="➕ Tiếp nhận ứng viên", command=self._mo_form_them,
                   mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=6).pack(side=tk.LEFT, padx=3)

        self.nhan_tt = tk.Label(khung_cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=12,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        cau_hinh_cot = [
            {"ten": "Mã", "weight": 0, "minsize": 55, "anchor": tk.CENTER},
            {"ten": "Họ tên ứng viên", "weight": 2, "minsize": 130, "anchor": tk.W},
            {"ten": "SĐT", "weight": 1, "minsize": 90, "anchor": tk.CENTER},
            {"ten": "Trình độ", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Chuyên ngành", "weight": 1, "minsize": 105, "anchor": tk.W},
            {"ten": "KN", "weight": 0, "minsize": 48, "anchor": tk.CENTER},
            {"ten": "Điểm 15p", "weight": 0, "minsize": 62, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 98, "anchor": tk.CENTER},
        ]
        cac_nut = [
            {"text": "Xem", "icon": "search", "padx": 4, "khoang_cach": 2, "rong": 50, "cao": 22,
             "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
             "on_click": lambda _i, uv: self._mo_chi_tiet(uv)},
            {"text": "Mời PV", "icon": "phone", "padx": 4, "khoang_cach": 2, "rong": 68, "cao": 22,
             "mau_nen": "#DBEAFE", "mau_chu": "#1D4ED8",
             "hien_khi": lambda uv: uv.get("trang_thai") == "ung_vien_moi",
             "on_click": lambda _i, uv: self._mo_form_sang_loc_pv(uv)},
            {"text": "Duyệt CT", "icon": "check", "padx": 4, "khoang_cach": 2, "rong": 72, "cao": 22,
             "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
             "hien_khi": lambda uv: uv.get("trang_thai") == "cho_phong_van",
             "on_click": lambda _i, uv: self._mo_form_kiem_tra_duyet(uv)},
            {"text": "Từ chối", "icon": "close", "padx": 4, "khoang_cach": 2, "rong": 66, "cao": 22,
             "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
             "hien_khi": lambda uv: uv.get("trang_thai") in ("ung_vien_moi", "cho_phong_van"),
             "on_click": lambda _i, uv: self._tu_choi_uv(uv)},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cau_hinh_cot,
            cac_nut=cac_nut,
            on_chon_dong=lambda _i, uv: self._khi_chon(uv),
            on_bam_nut=lambda _i, uv: self._mo_chi_tiet(uv),
            rong_thao_tac=225,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(
            card_ct,
            text="Chỉ hiển thị hồ sơ Ứng viên (Mới / Chờ PV / Không đạt). Gia sư đã duyệt chính thức được chuyển sang mục 'Hồ sơ gia sư'.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT, wraplength=920
        )
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_danh_sach_gia_su()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        if not getattr(self, "bang", None) or not self.bang.winfo_exists():
            return
        self._tat_ca_gs = kq.get("du_lieu") or []
        self._ap_dung_bo_loc()

    def _ap_dung_bo_loc(self):
        if not getattr(self, "bang", None) or not self.bang.winfo_exists():
            return
        loc = self.cb_loc.get()
        tu_khoa = self.o_tim.get().strip().lower()
        chi_uv = [gs for gs in self._tat_ca_gs if gs.get("trang_thai") in self.TRANG_THAI_UNG_VIEN]

        ds = []
        for gs in chi_uv:
            tt = gs.get("trang_thai")
            if loc == "Đang tuyển (Mới & Chờ PV)" and tt not in ("ung_vien_moi", "cho_phong_van"):
                continue
            elif loc in self.TRANG_THAI_UNG_VIEN and tt != loc:
                continue
            if tu_khoa:
                chuoi = f"{gs.get('ma_gia_su','')} {gs.get('ho_ten_gia_su','')} {gs.get('so_dien_thoai','')} {gs.get('chuyen_nganh','')}".lower()
                if tu_khoa not in chuoi:
                    continue
            ds.append(gs)

        self._ds_uv = ds
        self.bang.nap_du_lieu(
            self._ds_uv,
            row_ids=[uv["ma_gia_su"] for uv in self._ds_uv],
            values_fn=lambda uv: (
                uv["ma_gia_su"], uv["ho_ten_gia_su"], uv.get("so_dien_thoai") or "-",
                uv.get("ten_trinh_do") or uv.get("trinh_do"), uv.get("chuyen_nganh") or "-",
                f"{uv.get('kinh_nghiem_nam', 0)} năm",
                uv.get("diem_day_thu_15p") if uv.get("diem_day_thu_15p") is not None else "-",
                uv.get("ten_trang_thai") or uv.get("trang_thai"),
            ),
        )
        if self._ds_uv:
            self.bang.chon_dong(0)
        so_chinh_thuc = sum(1 for g in self._tat_ca_gs if g.get("trang_thai") in ("chinh_thuc", "tam_khoa"))
        self.nhan_tt.config(
            text=f"✓ {len(self._ds_uv)} ứng viên (ẩn {so_chinh_thuc} GS chính thức)",
            fg=GD.MAU_XANH_LA if self._ds_uv else GD.MAU_TIM_CHINH,
        )

    def _khi_chon(self, gs: dict):
        if not gs:
            return
        lich = f"\n• Lịch hẹn / Ghi chú: {gs['ghi_chu_bo_sung']}" if gs.get("ghi_chu_bo_sung") else ""
        self.nhan_ct.config(
            text=f"• Ứng viên: {gs['ho_ten_gia_su']} ({gs['ma_gia_su']}) | SĐT: {gs.get('so_dien_thoai') or '-'} | Email: {gs.get('email') or '-'}\n"
                 f"• Trường: {gs.get('truong_dao_tao') or '-'} | Chuyên ngành: {gs.get('chuyen_nganh') or '-'} | Điểm dạy thử 15p: {gs.get('diem_day_thu_15p') or 'Chưa chấm'} | TT: {gs['ten_trang_thai']}{lich}",
            fg=GD.MAU_CHU_CHINH
        )

    def _mo_chi_tiet(self, uv: dict):
        if not uv:
            return
        ds_cm = self._controller.lay_chuyen_mon(uv["ma_gia_su"]).get("du_lieu") or []
        ds_mc = self._controller.lay_minh_chung_gs(uv["ma_gia_su"]).get("du_lieu") or []

        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chi tiết Hồ sơ Ứng viên — {uv['ma_gia_su']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=24, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=uv["ho_ten_gia_su"], font=(GD.FONT_CHINH, 14, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        tk.Label(khung, text=f"Mã ứng viên: {uv['ma_gia_su']}  •  Trạng thái: {uv.get('ten_trang_thai')}",
                 font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 12))

        luoi = tk.Frame(khung, bg=GD.MAU_CARD)
        luoi.pack(fill=tk.X)
        luoi.grid_columnconfigure(0, weight=1, uniform="uvct")
        luoi.grid_columnconfigure(1, weight=1, uniform="uvct")
        cap_tt = [
            ("Tài khoản gia sư:", uv.get("ten_dang_nhap") or "Chưa cấp (cấp khi duyệt chính thức)"),
            ("Số điện thoại:", uv.get("so_dien_thoai") or "-"),
            ("Email:", uv.get("email") or "-"),
            ("Số CCCD:", uv.get("cccd") or "-"),
            ("Trình độ:", uv.get("ten_trinh_do") or uv.get("trinh_do") or "-"),
            ("Trường đào tạo:", uv.get("truong_dao_tao") or "-"),
            ("Chuyên ngành:", uv.get("chuyen_nganh") or "-"),
            ("Kinh nghiệm:", f"{uv.get('kinh_nghiem_nam', 0)} năm"),
            ("Điểm dạy thử 15p:", str(uv.get("diem_day_thu_15p") if uv.get("diem_day_thu_15p") is not None else "Chưa chấm")),
        ]
        for idx, (nhan, gt) in enumerate(cap_tt):
            hang = tk.Frame(luoi, bg=GD.MAU_CARD, pady=2)
            hang.grid(row=idx // 2, column=idx % 2, sticky="ew", padx=(0, 10))
            tk.Label(hang, text=nhan, width=16, anchor=tk.W, font=(GD.FONT_CHINH, 9, "bold"),
                     fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(hang, text=gt, anchor=tk.W, font=(GD.FONT_CHINH, 10),
                     fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Frame(khung, bg=GD.MAU_VIEN, height=1).pack(fill=tk.X, pady=10)
        tk.Label(khung, text=f"Chuyên môn đăng ký ({len(ds_cm)}):", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        if ds_cm:
            chuoi_cm = "   |   ".join(
                f"{cm.get('ten_mon')} ({cm.get('ma_khoi') or 'Toàn cấp'} - {cm.get('trang_thai_xac_minh')})"
                for cm in ds_cm
            )
            tk.Label(khung, text=chuoi_cm, font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_CHINH,
                     bg=GD.MAU_CARD, wraplength=660, justify=tk.LEFT).pack(anchor=tk.W)
        else:
            tk.Label(khung, text="Chưa đăng ký chuyên môn cụ thể.", font=(GD.FONT_CHINH, 9),
                     fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(anchor=tk.W)

        tk.Frame(khung, bg=GD.MAU_VIEN, height=1).pack(fill=tk.X, pady=10)
        tk.Label(khung, text=f"CV / Bằng cấp / Tệp minh chứng ({len(ds_mc)}):", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))

        khung_mc = tk.Frame(khung, bg=GD.MAU_CARD)
        khung_mc.pack(fill=tk.BOTH, expand=True, pady=(0, 12))
        bang_mc = BangCoHanhDong(
            khung_mc,
            cot_cau_hinh=[
                {"ten": "ID", "weight": 0, "minsize": 45, "anchor": tk.CENTER},
                {"ten": "Tên tệp", "weight": 2, "minsize": 180, "anchor": tk.W},
                {"ten": "Loại", "weight": 1, "minsize": 110, "anchor": tk.CENTER},
                {"ten": "Trạng thái", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
                {"ten": "Ngày tải", "weight": 1, "minsize": 120, "anchor": tk.CENTER},
            ],
            cac_nut=[
                {"text": "Xem tệp / Ảnh", "icon": "search", "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                 "on_click": lambda _i, mc: mo_xem_minh_chung(cs, self._controller, mc)},
            ],
            on_bam_nut=lambda _i, mc: mo_xem_minh_chung(cs, self._controller, mc),
            rong_thao_tac=135,
        )
        bang_mc._canvas.configure(height=140)
        bang_mc.nap_du_lieu(
            ds_mc,
            row_ids=[str(m["ma_minh_chung"]) for m in ds_mc],
            values_fn=lambda m: (
                m["ma_minh_chung"], m["ten_tep"], m["loai_minh_chung"],
                m["trang_thai_duyet"], m.get("ngay_tai") or "-"
            ),
        )
        bang_mc.pack(fill=tk.BOTH, expand=True)

        GD.tao_nut(khung, text="Đóng", command=cs.destroy, mau_nen="#E2E8F0", mau_chu=GD.MAU_CHU_CHINH,
                   font_size=9, pady=8).pack(fill=tk.X, pady=(6, 0))
        GD.can_giua_cua_so(cs, 700)

    def _mo_form_them(self):
        cs = tk.Toplevel(self._khung_cha)
        cs.title("Tiếp Nhận Hồ Sơ Ứng Viên Gia Sư")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        truong = {}
        for nhan, k in [
            ("Họ tên ứng viên (*)", "ho_ten_gia_su"),
            ("Số điện thoại (*)", "so_dien_thoai"),
            ("Email", "email"),
            ("CCCD", "cccd"),
            ("Trường đào tạo", "truong_dao_tao"),
            ("Chuyên ngành", "chuyen_nganh"),
        ]:
            tk.Label(khung, text=nhan, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
            e = ttk.Entry(khung)
            e.pack(fill=tk.X, pady=(2, 7))
            truong[k] = e

        hang = tk.Frame(khung, bg=GD.MAU_CARD)
        hang.pack(fill=tk.X, pady=(2, 14))
        c1 = tk.Frame(hang, bg=GD.MAU_CARD)
        c1.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        tk.Label(c1, text="Trình độ", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_td = ttk.Combobox(c1, values=["sinh_vien", "cu_nhan_su_pham", "thac_si", "giao_vien_truong"], state="readonly")
        cb_td.set("cu_nhan_su_pham")
        cb_td.pack(fill=tk.X, pady=(2, 0))

        c2 = tk.Frame(hang, bg=GD.MAU_CARD)
        c2.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(c2, text="Số năm kinh nghiệm", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_kn = ttk.Entry(c2)
        o_kn.insert(0, "1")
        o_kn.pack(fill=tk.X, pady=(2, 0))

        def _luu():
            dl = {k: v.get().strip() for k, v in truong.items()}
            dl["trinh_do"] = cb_td.get()
            dl["kinh_nghiem_nam"] = o_kn.get().strip() or "1"
            kq = self._controller.them_ung_vien(dl)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Lưu Ứng Viên", icon="plus", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 480)

    def _mo_form_sang_loc_pv(self, uv: dict):
        """Bước 1: Sàng lọc CV/Hồ sơ -> Đặt Ngày/Giờ/Địa điểm PV cụ thể -> Tạo tin nhắn mời PV."""
        if not uv:
            return
        from datetime import date, datetime, timedelta
        ds_mc = self._controller.lay_minh_chung_gs(uv["ma_gia_su"]).get("du_lieu") or []
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Bước 1: Sàng lọc hồ sơ & Đặt lịch Phỏng vấn — {uv['ma_gia_su']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"{uv['ho_ten_gia_su']} ({uv['ma_gia_su']})",
                 font=(GD.FONT_CHINH, 12, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))

        hop = tk.Frame(khung, bg="#F8FAFC", padx=12, pady=8, highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        hop.pack(fill=tk.X, pady=(0, 10))
        tep_str = ", ".join(m.get("ten_tep", "") for m in ds_mc) if ds_mc else "Chưa đính kèm tệp CV/Bằng cấp"
        for nhan, gt in [
            ("SĐT / Email:", f"{uv.get('so_dien_thoai') or '-'}  |  {uv.get('email') or '-'}"),
            ("Trường / Ngành:", f"{uv.get('truong_dao_tao') or '-'} · {uv.get('chuyen_nganh') or '-'}"),
            ("Trình độ / KN:", f"{uv.get('ten_trinh_do') or uv.get('trinh_do')} ({uv.get('kinh_nghiem_nam', 0)} năm)"),
            ("CV / Minh chứng:", tep_str),
        ]:
            h = tk.Frame(hop, bg="#F8FAFC", pady=1)
            h.pack(fill=tk.X)
            tk.Label(h, text=nhan, width=16, anchor=tk.W, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg="#F8FAFC").pack(side=tk.LEFT)
            tk.Label(h, text=gt, anchor=tk.W, wraplength=310, justify=tk.LEFT,
                     font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(side=tk.LEFT, fill=tk.X, expand=True)

        if ds_mc:
            GD.tao_nut(
                khung, text=f"Xem tệp đính kèm ({ds_mc[0]['ten_tep']})", icon="search",
                command=lambda: mo_xem_minh_chung(cs, self._controller, ds_mc[0]),
                mau_nen="#EDE9FE", mau_chu=GD.MAU_TIM_CHINH, font_size=9, pady=6,
            ).pack(fill=tk.X, pady=(0, 10))

        hang_tg = tk.Frame(khung, bg=GD.MAU_CARD)
        hang_tg.pack(fill=tk.X, pady=(0, 8))
        hang_tg.grid_columnconfigure(0, weight=1, uniform="pv_tg")
        hang_tg.grid_columnconfigure(1, weight=1, uniform="pv_tg")

        f_ngay = tk.Frame(hang_tg, bg=GD.MAU_CARD)
        f_ngay.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        tk.Label(f_ngay, text="Ngày phỏng vấn (YYYY-MM-DD) (*):",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ngay = ttk.Entry(f_ngay)
        o_ngay.insert(0, (date.today() + timedelta(days=1)).isoformat())
        o_ngay.pack(fill=tk.X, pady=(2, 0))

        f_gio = tk.Frame(hang_tg, bg=GD.MAU_CARD)
        f_gio.grid(row=0, column=1, sticky="ew")
        tk.Label(f_gio, text="Giờ phỏng vấn (*):",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_gio = ttk.Combobox(f_gio, values=["08:30", "09:30", "14:00", "14:30", "15:30", "17:30", "19:00"])
        cb_gio.set("14:30")
        cb_gio.pack(fill=tk.X, pady=(2, 0))

        tk.Label(khung, text="Địa điểm / Hình thức phỏng vấn (*):",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_dd = ttk.Combobox(khung, values=[
            "Tại Trung tâm — Số 188 Đại lộ Hùng Vương, TP. Việt Trì (Phòng P101)",
            "Online qua Google Meet / Zalo Video (Gửi link trước 15 phút)",
        ])
        cb_dd.current(0)
        cb_dd.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Nội dung dạy thử 15 phút / Lưu ý thêm:",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_gc = ttk.Entry(khung)
        o_gc.insert(0, "Chuẩn bị 1 giáo án dạy thử 15 phút & mang bản gốc CCCD/Bằng cấp để đối chiếu")
        o_gc.pack(fill=tk.X, pady=(2, 14))

        def _luu_pv():
            ngay = o_ngay.get().strip()
            gio = cb_gio.get().strip()
            dia_diem = cb_dd.get().strip()
            gc = o_gc.get().strip()
            try:
                datetime.strptime(ngay, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("Sai ngày", "Ngày phỏng vấn phải đúng định dạng YYYY-MM-DD (VD: 2026-11-30).", parent=cs)
                return
            if not gio or not dia_diem:
                messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đầy đủ Ngày, Giờ và Địa điểm phỏng vấn.", parent=cs)
                return

            lich_hen = f"Lịch PV: {gio} ngày {ngay} | Địa điểm: {dia_diem}"
            if gc:
                lich_hen += f" | Lưu ý: {gc}"

            kq = self._controller.duyet_ung_vien(uv["ma_gia_su"], "cho_phong_van", None, lich_hen)
            if kq["thanh_cong"]:
                cs.destroy()
                self.tai_du_lieu()
                self._mo_popup_loi_moi_pv(uv, ngay, gio, dia_diem, gc)
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Lưu Lịch Phỏng Vấn & Tạo Lời Mời Gửi Ứng Viên", icon="phone",
                   command=_luu_pv, mau_nen="#1D4ED8", mau_chu=GD.MAU_CHU_TRANG, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 530)

    def _mo_popup_loi_moi_pv(self, uv: dict, ngay: str, gio: str, dia_diem: str, gc: str):
        """Hiển thị tin nhắn mẫu mời Phỏng vấn để QLGS copy gửi Zalo/SMS & nhắc ứng viên tra cứu trên Cổng."""
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Đã đặt lịch Phỏng vấn — {uv['ma_gia_su']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"✓ Đã xếp lịch phỏng vấn cho {uv['ho_ten_gia_su']} ({uv['ma_gia_su']})",
                 font=(GD.FONT_CHINH, 12, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))
        tk.Label(
            khung,
            text=f"Lịch hẹn đã được cập nhật lên Cổng Tra Cứu Hồ Sơ. "
                 f"Hãy gọi điện hoặc copy mẫu tin nhắn dưới đây gửi qua Zalo/SMS tới SĐT {uv.get('so_dien_thoai') or '-'}:",
            font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, wraplength=480, justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(0, 8))

        mau_tin = (
            f"Trung Tâm Gia Sư Việt Trì thông báo: Hồ sơ ứng viên {uv['ho_ten_gia_su']} (Mã: {uv['ma_gia_su']}) đã đạt vòng sàng lọc.\n"
            f"Trân trọng mời bạn tham gia Phỏng vấn & Dạy thử 15 phút:\n"
            f"- Thời gian: {gio} ngày {ngay}\n"
            f"- Địa điểm: {dia_diem}\n"
            + (f"- Lưu ý: {gc}\n" if gc else "")
            + f"Bạn có thể tra cứu lại lịch hẹn tại Cổng Thông Tin Trung Tâm (mục 'Tra cứu Hồ sơ & Lịch Hẹn', dùng Mã {uv['ma_gia_su']} + SĐT {uv.get('so_dien_thoai') or '-'})."
        )
        txt = tk.Text(khung, height=8, font=(GD.FONT_CHINH, 9), bg="#F8FAFC", relief=tk.SOLID, bd=1, padx=10, pady=8)
        txt.insert("1.0", mau_tin)
        txt.pack(fill=tk.X, pady=(0, 8))

        lbl_cp = tk.Label(khung, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        lbl_cp.pack(anchor=tk.W, pady=(0, 8))

        def _copy():
            nd = txt.get("1.0", tk.END).strip()
            cs.clipboard_clear()
            cs.clipboard_append(nd)
            cs.update()
            lbl_cp.config(text=f"✓ Đã copy mẫu tin nhắn — dán gửi Zalo/SMS cho SĐT {uv.get('so_dien_thoai') or '-'}!")

        hang = tk.Frame(khung, bg=GD.MAU_CARD)
        hang.pack(fill=tk.X)
        GD.tao_nut(hang, text="Copy Lời Mời Gửi Zalo / SMS", icon="clipboard", command=_copy,
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, padx=14, pady=8).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        GD.tao_nut(hang, text="Đóng", icon="close", command=cs.destroy,
                   mau_nen="#E2E8F0", mau_chu=GD.MAU_CHU_CHINH, padx=14, pady=8).pack(side=tk.LEFT)
        GD.can_giua_cua_so(cs, 530)

    def _mo_form_kiem_tra_duyet(self, uv: dict):
        """Bước 2: Chấm điểm dạy thử 15 phút (đạt >= 7.0) -> Duyệt chính thức & cấp tài khoản."""
        if not uv:
            return
        if uv.get("trang_thai") == "ung_vien_moi":
            messagebox.showinfo(
                "Chưa qua vòng Phỏng vấn",
                "Ứng viên mới phải qua Bước 1 ('Mời PV') để hẹn phỏng vấn & dạy thử 15 phút trước khi duyệt Chính thức."
            )
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Bước 2: Chấm dạy thử & Duyệt chính thức — {uv['ma_gia_su']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"{uv['ho_ten_gia_su']} ({uv['ma_gia_su']})", font=(GD.FONT_CHINH, 11, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        if uv.get("ghi_chu_bo_sung"):
            tk.Label(khung, text=uv["ghi_chu_bo_sung"], font=(GD.FONT_CHINH, 9, "bold"),
                     fg="#1D4ED8", bg="#EFF6FF", padx=10, pady=6, wraplength=440, justify=tk.LEFT).pack(fill=tk.X, pady=(0, 8))
        tk.Label(khung, text="Điều kiện duyệt Chính thức: Điểm dạy thử 15 phút >= 7.0 / 10 (Tự động duyệt chuyên môn & CV ban đầu).",
                 font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, wraplength=440, justify=tk.LEFT).pack(anchor=tk.W, pady=(0, 10))

        tk.Label(khung, text="Điểm dạy thử 15 phút (thang 10) (*):", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_diem = ttk.Entry(khung)
        if uv.get("diem_day_thu_15p") is not None:
            o_diem.insert(0, str(uv.get("diem_day_thu_15p")))
        o_diem.pack(fill=tk.X, pady=(4, 10))

        tk.Label(khung, text="Kết quả đánh giá (*):", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_kq = ttk.Combobox(
            khung,
            values=[
                "chinh_thuc - Đạt dạy thử -> Duyệt Chính thức & Cấp tài khoản",
                "khong_dat - Không đạt dạy thử -> Từ chối hồ sơ",
            ],
            state="readonly",
        )
        cb_kq.current(0)
        cb_kq.pack(fill=tk.X, pady=(4, 10))

        tk.Label(khung, text="Nhận xét buổi dạy thử (nếu có):", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_gc = ttk.Entry(khung)
        o_gc.pack(fill=tk.X, pady=(4, 14))

        def _luu():
            diem_str = o_diem.get().strip()
            if not diem_str:
                messagebox.showwarning("Thiếu điểm dạy thử", "Vui lòng nhập điểm chấm dạy thử 15 phút (0 - 10)!", parent=cs)
                return
            try:
                diem = float(diem_str)
            except ValueError:
                messagebox.showwarning("Sai định dạng", "Điểm dạy thử phải là số!", parent=cs)
                return
            tt_moi = cb_kq.get().split(" - ")[0].strip()
            if tt_moi == "chinh_thuc" and diem < 7.0:
                messagebox.showwarning(
                    "Điểm chưa đạt chuẩn",
                    f"Điểm dạy thử {diem:.1f} < 7.0 nên không thể duyệt Chính thức.\nVui lòng chọn 'khong_dat' nếu ứng viên không đạt.",
                    parent=cs,
                )
                return
            kq = self._controller.duyet_ung_vien(uv["ma_gia_su"], tt_moi, diem, o_gc.get().strip())
            if kq["thanh_cong"]:
                gc = o_gc.get().strip()
                ma_nd_gs = (kq.get("du_lieu") or {}).get("ma_nguoi_dung") or uv.get("ma_nguoi_dung")
                if gc and ma_nd_gs:
                    self._controller.gui_thong_bao({
                        "ma_tai_khoan_nhan": ma_nd_gs,
                        "tieu_de": f"Kết quả kiểm tra hồ sơ ứng viên {uv['ma_gia_su']}",
                        "noi_dung": f"Trạng thái: {tt_moi} | Điểm dạy thử 15p: {diem}. Nhận xét QLGS: {gc}",
                        "loai_thong_bao": "chung",
                    })
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Lưu Kết Quả Dạy Thử & Xác Nhận", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 490)

    def _tu_choi_uv(self, uv: dict):
        if not uv:
            return
        if uv.get("trang_thai") == "khong_dat":
            messagebox.showinfo("Đã từ chối", f"Ứng viên {uv['ma_gia_su']} đã ở trạng thái Không đạt.")
            return
        if not messagebox.askyesno("Xác nhận từ chối", f"Chuyển ứng viên {uv['ho_ten_gia_su']} ({uv['ma_gia_su']}) sang trạng thái Không đạt?"):
            return
        kq = self._controller.duyet_ung_vien(uv["ma_gia_su"], "khong_dat")
        if kq["thanh_cong"]:
            messagebox.showinfo("Kết quả", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])
