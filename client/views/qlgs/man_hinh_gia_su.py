# =============================================================================
# CLIENT VIEW: HỒ SƠ GIA SƯ (QLGS) - CLIENT/VIEWS/QLGS/MAN_HINH_GIA_SU.PY
# Đủ 6 thao tác lá (P2.2), toàn bộ nút hành động nằm trong từng hàng và hiển thị theo trạng thái:
#   - Chỉ hiện nút "Xác nhận" khi gia sư có hồ sơ/minh chứng bổ sung chờ xác minh hoặc đang tạm khóa
#   - Trong "Chi tiết" xem đầy đủ chuyên môn, xem trước ảnh / mở tệp minh chứng gia sư tải lên
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.qlgs_gia_su_controller import QlgsGiaSuController
from client.utils import giao_dien as GD
from client.utils.bang_hanh_dong import BangCoHanhDong
from client.utils.xem_minh_chung import mo_xem_minh_chung


class ManHinhGiaSu:
    """Màn hình quản lý Hồ sơ Gia sư chính thức & tạm khóa (Light Theme)."""

    TRANG_THAI_GIA_SU = ("chinh_thuc", "tam_khoa")
    NHAN_BO_SUNG = {
        "binh_thuong": "Đã duyệt",
        "da_xac_minh": "Đã xác minh",
        "cho_xac_minh": "Chờ xác minh BS",
        "can_bo_sung": "Yêu cầu bổ sung",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = QlgsGiaSuController(ket_noi)
        self._tat_ca_gs = []
        self._ds_gs = []
        self._xay_dung_giao_dien()

    @staticmethod
    def _can_xac_nhan(gs: dict) -> bool:
        return (
            gs.get("trang_thai_bo_sung") == "cho_xac_minh"
            or int(gs.get("so_minh_chung_cho") or 0) > 0
            or gs.get("trang_thai") == "tam_khoa"
        )

    def _xay_dung_giao_dien(self):
        khung_cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                            highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        khung_cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(khung_cc, text="Trạng thái:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc = ttk.Combobox(
            khung_cc,
            values=["Chính thức & Tạm khóa", "Chờ xác minh bổ sung", "chinh_thuc", "tam_khoa"],
            state="readonly", width=22,
        )
        self.cb_loc.set("Chính thức & Tạm khóa")
        self.cb_loc.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_loc.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_bo_loc())

        tk.Label(khung_cc, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim = ttk.Entry(khung_cc, width=22)
        self.o_tim.pack(side=tk.LEFT, padx=(0, 10))
        self.o_tim.bind("<KeyRelease>", lambda _e: self._ap_dung_bo_loc())

        GD.tao_nut(khung_cc, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)

        self.nhan_trang_thai = tk.Label(khung_cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                        fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_trang_thai.pack(side=tk.RIGHT, padx=8)

        khung_bang = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=12,
                              highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        khung_bang.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        cau_hinh_cot = [
            {"ten": "Mã GS", "weight": 0, "minsize": 60, "anchor": tk.CENTER},
            {"ten": "Họ tên gia sư", "weight": 2, "minsize": 125, "anchor": tk.W},
            {"ten": "SĐT", "weight": 1, "minsize": 86, "anchor": tk.CENTER},
            {"ten": "Trình độ", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            {"ten": "Chuyên ngành", "weight": 2, "minsize": 110, "anchor": tk.W},
            {"ten": "CSAT", "weight": 0, "minsize": 52, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 82, "anchor": tk.CENTER},
            {"ten": "Minh chứng", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
        ]
        cac_nut = [
            {"text": "Xem", "icon": "search", "padx": 4, "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
             "on_click": lambda _i, gs: self._mo_chi_tiet(gs)},
            {"text": "Yêu cầu BS", "icon": "edit", "padx": 4, "mau_nen": "#FEF3C7", "mau_chu": "#B45309",
             "on_click": lambda _i, gs: self._yeu_cau_bo_sung(gs)},
            {"text": "Xác nhận", "icon": "check", "padx": 4, "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
             "hien_khi": self._can_xac_nhan,
             "on_click": lambda _i, gs: self._xac_nhan_gs(gs)},
            {"text": "Tạm khóa", "icon": "lock", "padx": 4, "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
             "hien_khi": lambda gs: gs.get("trang_thai") == "chinh_thuc",
             "on_click": lambda _i, gs: self._tam_khoa(gs)},
        ]
        self.bang = BangCoHanhDong(
            khung_bang,
            cot_cau_hinh=cau_hinh_cot,
            cac_nut=cac_nut,
            on_chon_dong=lambda _i, gs: self._khi_chon(gs),
            on_bam_nut=lambda _i, gs: self._mo_chi_tiet(gs),
            rong_thao_tac=285,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(
            card_ct,
            text="Nút 'Xác nhận' chỉ hiển thị với hồ sơ có cập nhật/minh chứng mới chờ kiểm tra hoặc đang tạm khóa. Nhấp 'Chi tiết' để xem ảnh/tệp minh chứng gia sư đã tải lên.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT, wraplength=920
        )
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        self.nhan_trang_thai.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_danh_sach_gia_su()
            self._khung_cha.after(0, lambda: self._hien_thi_du_lieu(kq))

        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi_du_lieu(self, kq: dict):
        if not getattr(self, "bang", None) or not self.bang.winfo_exists():
            return
        if not kq["thanh_cong"]:
            self.nhan_trang_thai.config(text=f"⚠ {kq['thong_bao']}", fg=GD.MAU_DO)
            return
        self._tat_ca_gs = kq.get("du_lieu") or []
        self._ap_dung_bo_loc()

    def _ap_dung_bo_loc(self):
        if not getattr(self, "bang", None) or not self.bang.winfo_exists():
            return
        loc = self.cb_loc.get()
        tu_khoa = self.o_tim.get().strip().lower()
        chi_gs = [gs for gs in self._tat_ca_gs if gs.get("trang_thai") in self.TRANG_THAI_GIA_SU]

        ds = []
        for gs in chi_gs:
            tt = gs.get("trang_thai")
            if loc == "Chờ xác minh bổ sung" and not self._can_xac_nhan(gs):
                continue
            elif loc in self.TRANG_THAI_GIA_SU and tt != loc:
                continue
            if tu_khoa:
                chuoi = f"{gs.get('ma_gia_su','')} {gs.get('ho_ten_gia_su','')} {gs.get('so_dien_thoai','')} {gs.get('chuyen_nganh','')}".lower()
                if tu_khoa not in chuoi:
                    continue
            ds.append(gs)

        self._ds_gs = ds

        def _mo_ta_bs(gs: dict) -> str:
            nhan = self.NHAN_BO_SUNG.get(gs.get("trang_thai_bo_sung") or "binh_thuong", "Đã duyệt")
            tong_mc = int(gs.get("so_minh_chung") or 0)
            cho_mc = int(gs.get("so_minh_chung_cho") or 0)
            if cho_mc > 0:
                return f"Chờ duyệt ({cho_mc}/{tong_mc} tệp)"
            if tong_mc > 0:
                return f"{nhan} ({tong_mc} tệp)"
            return nhan

        self.bang.nap_du_lieu(
            self._ds_gs,
            row_ids=[gs["ma_gia_su"] for gs in self._ds_gs],
            values_fn=lambda gs: (
                gs.get("ma_gia_su", ""), gs.get("ho_ten_gia_su", ""), gs.get("so_dien_thoai", ""),
                gs.get("ten_trinh_do", ""), gs.get("chuyen_nganh") or "-",
                f"{gs.get('diem_danh_gia_tb', 5.0):.2f}",
                gs.get("ten_trang_thai", ""),
                _mo_ta_bs(gs),
            ),
        )
        if self._ds_gs:
            self.bang.chon_dong(0)
        so_cho = sum(1 for g in chi_gs if self._can_xac_nhan(g))
        self.nhan_trang_thai.config(
            text=f"✓ {len(self._ds_gs)} gia sư" + (f" · {so_cho} chờ xác nhận" if so_cho else ""),
            fg=GD.MAU_XANH_LA
        )

    def _khi_chon(self, gs: dict):
        if not gs:
            return
        bs = self.NHAN_BO_SUNG.get(gs.get("trang_thai_bo_sung") or "binh_thuong", "Đã duyệt")
        tk_gs = gs.get("ten_dang_nhap") or "Chưa cấp"
        self.nhan_ct.config(
            text=f"• Gia sư: {gs['ho_ten_gia_su']} ({gs['ma_gia_su']}) | TK: {tk_gs} (MK mặc định: {gs.get('so_dien_thoai') or '-'}) | Email: {gs.get('email') or '-'}\n"
                 f"• Trường: {gs.get('truong_dao_tao') or '-'} | Ngày ký HĐ: {gs.get('ngay_ky_hop_dong') or 'Chưa ký'} | Bổ sung: {bs} ({gs.get('so_minh_chung', 0)} tệp minh chứng)",
            fg=GD.MAU_CHU_CHINH
        )

    def _mo_chi_tiet(self, gs: dict):
        if not gs:
            return
        ds_cm = self._controller.lay_chuyen_mon(gs["ma_gia_su"]).get("du_lieu") or []
        ds_mc = self._controller.lay_minh_chung_gs(gs["ma_gia_su"]).get("du_lieu") or []

        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chi tiết Hồ sơ & Minh chứng — {gs['ma_gia_su']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=24, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=gs["ho_ten_gia_su"], font=(GD.FONT_CHINH, 14, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        tt_bs = self.NHAN_BO_SUNG.get(gs.get("trang_thai_bo_sung") or "binh_thuong", "Đã duyệt")
        tk.Label(khung, text=f"Mã GS: {gs['ma_gia_su']}  •  Trạng thái: {gs.get('ten_trang_thai')}  •  Hồ sơ bổ sung: {tt_bs}",
                 font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 10))

        luoi_info = tk.Frame(khung, bg=GD.MAU_CARD)
        luoi_info.pack(fill=tk.X)
        luoi_info.grid_columnconfigure(0, weight=1, uniform="gsct")
        luoi_info.grid_columnconfigure(1, weight=1, uniform="gsct")
        cap_tt = [
            ("Tài khoản đăng nhập:", f"{gs.get('ten_dang_nhap') or 'Chưa cấp'} (MK mặc định: {gs.get('so_dien_thoai') or '-'})"),
            ("Số điện thoại:", gs.get("so_dien_thoai") or "-"),
            ("Email:", gs.get("email") or "-"),
            ("CCCD:", gs.get("cccd") or "-"),
            ("Trình độ:", gs.get("ten_trinh_do") or gs.get("trinh_do") or "-"),
            ("Trường đào tạo:", gs.get("truong_dao_tao") or "-"),
            ("Chuyên ngành:", gs.get("chuyen_nganh") or "-"),
            ("Kinh nghiệm:", f"{gs.get('kinh_nghiem_nam', 0)} năm"),
            ("Ngày ký HĐ:", gs.get("ngay_ky_hop_dong") or "Chưa ký"),
        ]
        for idx, (nhan, gt) in enumerate(cap_tt):
            o = tk.Frame(luoi_info, bg=GD.MAU_CARD, pady=2)
            o.grid(row=idx // 2, column=idx % 2, sticky="ew", padx=(0, 10))
            tk.Label(o, text=nhan, width=15, anchor=tk.W, font=(GD.FONT_CHINH, 9, "bold"),
                     fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(o, text=gt, anchor=tk.W, font=(GD.FONT_CHINH, 10),
                     fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Frame(khung, bg=GD.MAU_VIEN, height=1).pack(fill=tk.X, pady=10)
        tk.Label(khung, text=f"Chuyên môn ({len(ds_cm)}):", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        if ds_cm:
            chuoi_cm = "   |   ".join(
                f"{cm.get('ten_mon')} ({cm.get('ma_khoi') or 'Toàn cấp'} - {cm.get('trang_thai_xac_minh')})"
                for cm in ds_cm
            )
            tk.Label(khung, text=chuoi_cm, font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_CHINH,
                     bg=GD.MAU_CARD, wraplength=680, justify=tk.LEFT).pack(anchor=tk.W)
        else:
            tk.Label(khung, text="Chưa đăng ký chuyên môn.", font=(GD.FONT_CHINH, 9),
                     fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(anchor=tk.W)

        tk.Frame(khung, bg=GD.MAU_VIEN, height=1).pack(fill=tk.X, pady=10)
        tk.Label(khung, text=f"Hình ảnh & Tệp minh chứng đính kèm ({len(ds_mc)}):", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))

        khung_mc = tk.Frame(khung, bg=GD.MAU_CARD)
        khung_mc.pack(fill=tk.BOTH, expand=True, pady=(0, 12))
        bang_mc = BangCoHanhDong(
            khung_mc,
            cot_cau_hinh=[
                {"ten": "ID", "weight": 0, "minsize": 45, "anchor": tk.CENTER},
                {"ten": "Tên tệp minh chứng", "weight": 2, "minsize": 190, "anchor": tk.W},
                {"ten": "Loại", "weight": 1, "minsize": 115, "anchor": tk.CENTER},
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
        bang_mc._canvas.configure(height=150)
        bang_mc.nap_du_lieu(
            ds_mc,
            row_ids=[str(m["ma_minh_chung"]) for m in ds_mc],
            values_fn=lambda m: (
                m["ma_minh_chung"], m["ten_tep"], m["loai_minh_chung"],
                m["trang_thai_duyet"], m.get("ngay_tai") or "-"
            ),
        )
        bang_mc.pack(fill=tk.BOTH, expand=True)

        hang_nut = tk.Frame(khung, bg=GD.MAU_CARD)
        hang_nut.pack(fill=tk.X)
        if self._can_xac_nhan(gs):
            def _duyet_bs(chap_nhan: bool):
                gc = ""
                if not chap_nhan:
                    gc = simpledialog.askstring(
                        "Yêu cầu bổ sung lại",
                        f"Nhập lý do từ chối / yêu cầu {gs['ho_ten_gia_su']} bổ sung lại:",
                        parent=cs,
                    )
                    if gc is None:
                        return
                kq = self._controller.xac_nhan_bo_sung_gs(gs["ma_gia_su"], chap_nhan, gc)
                if kq["thanh_cong"]:
                    messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                    cs.destroy()
                    self.tai_du_lieu()
                else:
                    messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

            GD.tao_nut(hang_nut, text="Xác nhận Hồ sơ & Minh chứng", icon="check",
                       command=lambda: _duyet_bs(True), mau_nen=GD.MAU_XANH_LA,
                       mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=14, pady=8).pack(side=tk.LEFT, padx=(0, 8))
            GD.tao_nut(hang_nut, text="Từ chối / Yêu cầu BS lại", icon="close",
                       command=lambda: _duyet_bs(False), mau_nen="#FEE2E2",
                       mau_chu="#DC2626", font_size=9, padx=14, pady=8).pack(side=tk.LEFT, padx=(0, 8))

        GD.tao_nut(hang_nut, text="Đóng", command=cs.destroy, mau_nen="#E2E8F0", mau_chu=GD.MAU_CHU_CHINH,
                   font_size=9, padx=14, pady=8).pack(side=tk.RIGHT)
        GD.can_giua_cua_so(cs, 760)

    def _xac_nhan_gs(self, gs: dict):
        if not gs:
            return
        if not self._can_xac_nhan(gs):
            messagebox.showinfo("Đã xác nhận", f"Hồ sơ {gs['ma_gia_su']} đã được xác nhận và không có cập nhật mới.")
            return
        if not messagebox.askyesno(
            "Xác nhận hồ sơ & minh chứng",
            f"Xác nhận hồ sơ bổ sung / mở khóa hoạt động cho gia sư {gs['ho_ten_gia_su']} ({gs['ma_gia_su']})?",
        ):
            return
        kq = self._controller.xac_nhan_bo_sung_gs(gs["ma_gia_su"], True, "")
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])

    def _tam_khoa(self, gs: dict):
        if not gs:
            return
        ly_do = simpledialog.askstring(
            "Tạm khóa gia sư",
            f"Nhập lý do tạm khóa gia sư {gs['ho_ten_gia_su']} ({gs['ma_gia_su']}):",
            parent=self._khung_cha,
        )
        if ly_do is None:
            return
        if not ly_do.strip():
            messagebox.showwarning("Thiếu lý do", "Vui lòng nhập lý do khi tạm khóa gia sư.")
            return
        kq = self._controller.cap_nhat_trang_thai_gs(gs["ma_gia_su"], "tam_khoa")
        if kq["thanh_cong"]:
            if gs.get("ma_nguoi_dung"):
                self._controller.gui_thong_bao({
                    "ma_tai_khoan_nhan": gs["ma_nguoi_dung"],
                    "tieu_de": f"Tạm khóa hồ sơ gia sư {gs['ma_gia_su']}",
                    "noi_dung": f"Hồ sơ gia sư {gs['ma_gia_su']} đã chuyển sang Tạm khóa. Lý do: {ly_do.strip()}",
                    "loai_thong_bao": "canh_bao",
                })
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])

    def _yeu_cau_bo_sung(self, gs: dict):
        if not gs:
            return
        ma_tk = gs.get("ma_nguoi_dung")
        if not ma_tk:
            messagebox.showerror("Thiếu tài khoản", f"Gia sư {gs['ma_gia_su']} chưa liên kết mã tài khoản để gửi yêu cầu trực tiếp.")
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Yêu cầu bổ sung hồ sơ — {gs['ma_gia_su']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Gửi yêu cầu tới: {gs['ho_ten_gia_su']} ({gs['ma_gia_su']})",
                 font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        tk.Label(khung, text="Nội dung hồ sơ / chứng chỉ cần cập nhật bổ sung (*)",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_nd = tk.Text(khung, height=4, font=(GD.FONT_CHINH, 10), relief="solid", bd=1)
        o_nd.insert("1.0", "Đề nghị bổ sung ảnh bằng cấp / chứng chỉ sư phạm và cập nhật thông tin trong mục Hồ sơ của tôi.")
        o_nd.pack(fill=tk.X, pady=(4, 14))

        def _gui():
            nd = o_nd.get("1.0", tk.END).strip()
            if not nd:
                messagebox.showwarning("Thiếu nội dung", "Vui lòng nhập nội dung yêu cầu bổ sung.", parent=cs)
                return
            kq = self._controller.xac_nhan_bo_sung_gs(gs["ma_gia_su"], False, nd)
            if kq["thanh_cong"]:
                messagebox.showinfo("Đã gửi", f"Đã gửi yêu cầu bổ sung trực tiếp tới {gs['ho_ten_gia_su']}.", parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Gửi Yêu Cầu Bổ Sung", icon="send", command=_gui, pady=9).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 470)
