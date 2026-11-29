# =============================================================================
# CLIENT VIEW: CÔNG NỢ & THÙ LAO GIA SƯ (KẾ TOÁN) - MAN_HINH_CONG_NO_THU_LAO.PY
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.tai_chinh_giam_doc_controller import TaiChinhGiamDocController
from client.utils import giao_dien as GD
from client.utils.bieu_tuong import lay_icon
from client.utils.bang_hanh_dong import BangCoHanhDong


class ManHinhCongNo:
    """Màn hình Công nợ (Kế Toán — nút Chi tiết, Thu tiền, Nhắc học phí nằm trong từng hàng)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = TaiChinhGiamDocController(ket_noi)
        self._ds_no: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=8, pady=5).pack(side=tk.LEFT, padx=(0, 8))

        tk.Label(cc, text="Lọc:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 4))
        self.cb_loc = ttk.Combobox(cc, values=["Tất cả còn nợ", "Chỉ quá hạn"], state="readonly", width=15)
        self.cb_loc.current(0)
        self.cb_loc.pack(side=tk.LEFT, padx=(0, 8))
        self.cb_loc.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc())

        tk.Label(cc, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 4))
        self.o_tim = ttk.Entry(cc, width=18)
        self.o_tim.pack(side=tk.LEFT, padx=(0, 8))
        self.o_tim.bind("<KeyRelease>", lambda _e: self._ap_dung_loc())

        GD.tao_nut(cc, text="Nhắc nợ quá hạn", icon="send", command=self._nhac_qua_han_hang_loat,
                   mau_nen="#FEF3C7", mau_chu="#B45309", font_size=9, padx=8, pady=5).pack(side=tk.LEFT)

        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_DO, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=12,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 12))
        cot = [
            {"ten": "Mã HĐ", "weight": 0, "minsize": 90, "anchor": tk.CENTER},
            {"ten": "Học viên", "weight": 2, "minsize": 120, "anchor": tk.W},
            {"ten": "Phụ huynh", "weight": 2, "minsize": 120, "anchor": tk.W},
            {"ten": "SĐT", "weight": 0, "minsize": 88, "anchor": tk.CENTER},
            {"ten": "Tháng", "weight": 0, "minsize": 65, "anchor": tk.CENTER},
            {"ten": "Tổng tiền", "weight": 1, "minsize": 84, "anchor": tk.CENTER},
            {"ten": "Còn nợ", "weight": 1, "minsize": 84, "anchor": tk.CENTER},
            {"ten": "Hạn đóng", "weight": 0, "minsize": 100, "anchor": tk.CENTER},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cot,
            cac_nut=[
                {
                    "text": "Xem", "icon": "search", "padx": 5,
                    "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, hd: self._khi_chon(hd),
                },
                {
                    "text": "Thu tiền", "icon": "wallet", "padx": 5,
                    "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
                    "on_click": lambda _i, hd: self._mo_form_thu_tien(hd),
                },
                {
                    "text": "Nhắc nợ", "icon": "send", "padx": 5,
                    "mau_nen": "#FEF3C7", "mau_chu": "#B45309",
                    "on_click": lambda _i, hd: self._gui_nhac(hd),
                },
            ],
            on_chon_dong=lambda _i, hd: self._khi_chon(hd),
            on_bam_nut=lambda _i, hd: self._gui_nhac(hd),
            rong_thao_tac=245,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(
            card_ct,
            text="Chọn 'Chi tiết', 'Thu tiền' hoặc 'Nhắc nợ' trực tiếp trên từng hàng công nợ.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT,
        )
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        self.nhan_tt.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_danh_sach_hoa_don(chi_con_no=True)
            try:
                self._khung_cha.after(0, lambda: self._hien_thi(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        self._ds_no = kq.get("du_lieu") or []
        self._ap_dung_loc()

    def _ap_dung_loc(self):
        tu_khoa = self.o_tim.get().strip().lower()
        chi_qh = hasattr(self, "cb_loc") and self.cb_loc.get() == "Chỉ quá hạn"
        ds_loc = [
            hd for hd in self._ds_no
            if (not chi_qh or hd.get("qua_han"))
            and (
                not tu_khoa
                or tu_khoa in str(hd.get("ma_hoa_don", "")).lower()
                or tu_khoa in str(hd.get("ho_ten_hoc_vien", "")).lower()
                or tu_khoa in str(hd.get("ho_ten_phu_huynh", "")).lower()
                or tu_khoa in str(hd.get("so_dien_thoai", "")).lower()
            )
        ]
        tong_no = sum(float(x.get("so_tien_con_no") or 0) for x in ds_loc)
        so_qh = sum(1 for x in ds_loc if x.get("qua_han"))
        self.bang.nap_du_lieu(
            ds_loc,
            row_ids=[hd["ma_hoa_don"] for hd in ds_loc],
            values_fn=lambda hd: (
                hd["ma_hoa_don"],
                hd["ho_ten_hoc_vien"],
                hd["ho_ten_phu_huynh"],
                hd["so_dien_thoai"],
                hd["thang_nam"],
                f"{hd['tong_tien_hoc_phi']:,.0f} đ",
                f"{hd['so_tien_con_no']:,.0f} đ",
                (hd.get("han_dong_tien") + (" · Quá hạn" if hd.get("qua_han") else ""))
                if hd.get("han_dong_tien") else ("Quá hạn" if hd.get("qua_han") else "-"),
            ),
        )
        self.nhan_tt.config(
            text=f"Còn nợ: {tong_no:,.0f} đ ({len(ds_loc)} HĐ · {so_qh} quá hạn)",
            fg=GD.MAU_DO if tong_no > 0 else GD.MAU_XANH_LA,
        )

    def _nhac_qua_han_hang_loat(self):
        ds_qh = [hd for hd in self._ds_no if hd.get("qua_han")]
        if not ds_qh:
            messagebox.showinfo("Không có nợ quá hạn", "Hiện chưa có hóa đơn nào quá hạn thanh toán.")
            return
        if not messagebox.askyesno(
            "Nhắc nợ quá hạn hàng loạt",
            f"Gửi thông báo nhắc đóng học phí tới {len(ds_qh)} phụ huynh có hóa đơn quá hạn?",
        ):
            return
        da_gui, bo_qua = 0, 0
        for hd in ds_qh:
            tk_ph = hd.get("ma_tk_phu_huynh")
            if not tk_ph:
                bo_qua += 1
                continue
            kq = self._controller.gui_nhac_hoc_phi(
                tk_ph,
                f"[Quá hạn] Nhắc học phí tháng {hd['thang_nam']} ({hd['ma_hoa_don']})",
                f"Kính gửi phụ huynh {hd['ho_ten_phu_huynh']}, hóa đơn {hd['ma_hoa_don']} của học viên "
                f"{hd['ho_ten_hoc_vien']} đã quá hạn ({hd.get('han_dong_tien')}), số tiền còn nợ: {hd['so_tien_con_no']:,.0f}đ.",
            )
            if kq.get("thanh_cong"):
                da_gui += 1
            else:
                bo_qua += 1
        messagebox.showinfo(
            "Kết quả nhắc nợ",
            f"Đã gửi thông báo nhắc nợ thành công tới {da_gui} phụ huynh"
            + (f" ({bo_qua} hồ sơ chưa có tài khoản)." if bo_qua else "."),
        )

    def _khi_chon(self, hd: dict):
        if not hd:
            return
        self.nhan_ct.config(
            text=(
                f"• Hóa đơn {hd['ma_hoa_don']} | Học viên: {hd['ho_ten_hoc_vien']} | "
                f"Phụ huynh: {hd['ho_ten_phu_huynh']} ({hd['so_dien_thoai']})\n"
                f"• Còn nợ: {hd['so_tien_con_no']:,.0f} đ | Hạn đóng: {hd.get('han_dong_tien') or '-'} | "
                f"Mã VietQR: {hd.get('ma_vietqr') or '-'}"
            ),
            fg=GD.MAU_CHU_CHINH,
        )

    def _gui_nhac(self, hd: dict):
        if not hd:
            return
        if not hd.get("ma_tk_phu_huynh"):
            messagebox.showwarning(
                "Chưa có tài khoản",
                f"Phụ huynh {hd.get('ho_ten_phu_huynh') or '-'} (SĐT: {hd.get('so_dien_thoai') or '-'}) "
                "chưa có tài khoản hệ thống nên không thể gửi thông báo trực tuyến. Vui lòng liên hệ qua điện thoại.",
            )
            return
        if not messagebox.askyesno(
            "Xác nhận gửi nhắc học phí",
            f"Gửi thông báo nhắc thanh toán {hd['so_tien_con_no']:,.0f}đ ({hd['ma_hoa_don']}) "
            f"tới phụ huynh {hd['ho_ten_phu_huynh']}?",
        ):
            return
        kq = self._controller.gui_nhac_hoc_phi(
            hd.get("ma_tk_phu_huynh"),
            f"Nhắc thanh toán học phí tháng {hd['thang_nam']} ({hd['ma_hoa_don']})",
            f"Kính gửi phụ huynh {hd['ho_ten_phu_huynh']}, học phí của học viên {hd['ho_ten_hoc_vien']} "
            f"còn nợ {hd['so_tien_con_no']:,.0f}đ (hạn {hd.get('han_dong_tien') or '-'}).",
        )
        if kq["thanh_cong"]:
            messagebox.showinfo("Thông báo", kq["thong_bao"])
        else:
            messagebox.showerror("Không gửi được", kq["thong_bao"])

    def _mo_form_thu_tien(self, hd: dict):
        if not hd or float(hd.get("so_tien_con_no") or 0) <= 0:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Thu tiền công nợ — {hd['ma_hoa_don']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"HĐ {hd['ma_hoa_don']} — {hd['ho_ten_hoc_vien']}",
                 font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        tk.Label(khung, text=f"Còn nợ: {hd['so_tien_con_no']:,.0f} VNĐ",
                 font=(GD.FONT_CHINH, 10, "bold"), fg="#DC2626", bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 10))

        tk.Label(khung, text="Số tiền thu (VNĐ) (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_tien = ttk.Entry(khung)
        o_tien.insert(0, str(int(hd["so_tien_con_no"])))
        o_tien.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Hình thức nộp", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_ht = ttk.Combobox(khung, values=["chuyen_khoan_vietqr", "tien_mat_tai_quay"], state="readonly")
        cb_ht.current(0)
        cb_ht.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Mã giao dịch ngân hàng", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_gd = ttk.Entry(khung)
        o_gd.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            try:
                so_tien = float(o_tien.get().strip())
                if so_tien <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Sai định dạng", "Số tiền thu phải là số dương!", parent=cs)
                return
            kq = self._controller.ghi_nhan_thanh_toan({
                "ma_hoa_don": hd["ma_hoa_don"],
                "so_tien_thu": so_tien,
                "hinh_thuc_nop": cb_ht.get(),
                "ma_giao_dich_ngan_hang": o_gd.get().strip(),
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Xác nhận Thu tiền & Lập Phiếu thu", icon="wallet", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 440)


class ManHinhThuLaoKeToan:
    """Màn hình Thù lao gia sư (Kế Toán — nút thao tác nằm trong từng hàng)."""

    NHAN_TRANG_THAI_BL = {
        "cho_ke_toan_lap": "Chờ KT lập",
        "cho_giam_doc_duyet": "Chờ GĐ duyệt",
        "da_duyet": "GĐ đã duyệt",
        "da_thanh_toan": "Đã chi trả",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi, muc: int | None = None):
        self._khung_cha = khung_cha
        self._controller = TaiChinhGiamDocController(ket_noi)
        self._muc = muc
        self._ds_th: list[dict] = []
        self._ds_bl: list[dict] = []
        self._ds_lop: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        nb = ttk.Notebook(self._khung_cha, style="AnTab.TNotebook" if self._muc is not None else "TNotebook")
        nb.pack(fill=tk.BOTH, expand=True)

        pad_x = 0 if self._muc is not None else 4
        pad_y = 0 if self._muc is not None else 8
        tab_th = tk.Frame(nb, bg=GD.MAU_NEN, padx=pad_x, pady=pad_y)
        tab_bl = tk.Frame(nb, bg=GD.MAU_NEN, padx=pad_x, pady=pad_y)
        tab_dg = tk.Frame(nb, bg=GD.MAU_NEN, padx=pad_x, pady=pad_y)
        i1 = lay_icon("chart", size=15, mau=GD.MAU_TIM_CHINH)
        i2 = lay_icon("wallet", size=15, mau="#059669")
        i3 = lay_icon("settings", size=15, mau="#475569")
        nb._tab_icons = [i1, i2, i3]
        nb.add(tab_th, text=" Tổng hợp buổi dạy & Tính thù lao ", image=i1, compound=tk.LEFT)
        nb.add(tab_bl, text=" Lịch sử chi trả & Xác nhận thanh toán ", image=i2, compound=tk.LEFT)
        nb.add(tab_dg, text=" Đơn giá thù lao theo lớp ", image=i3, compound=tk.LEFT)
        if self._muc is not None:
            nb.select(self._muc)

        # ── TAB 1: TỔNG HỢP BUỔI DẠY ──
        cc1 = tk.Frame(tab_th, bg=GD.MAU_CARD, padx=16, pady=12,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc1.pack(fill=tk.X, pady=(0, 12))
        from datetime import date
        tk.Label(cc1, text="Tháng (MM-YYYY):", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_thang = ttk.Entry(cc1, width=10)
        self.o_thang.insert(0, date.today().strftime("%m-%Y"))
        self.o_thang.pack(side=tk.LEFT, padx=(0, 8))
        GD.tao_nut(cc1, text="Tổng hợp buổi dạy", icon="search", command=self._tong_hop,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=5).pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(cc1, text="Lập BL hàng loạt", icon="check", command=self._lap_bl_hang_loat,
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=10, pady=5).pack(side=tk.LEFT)
        self.nhan_tt1 = tk.Label(cc1, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt1.pack(side=tk.RIGHT)

        card1 = tk.Frame(tab_th, bg=GD.MAU_CARD, padx=14, pady=12,
                         highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card1.pack(fill=tk.BOTH, expand=True)
        cot1 = [
            {"ten": "Mã GS", "weight": 0, "minsize": 85, "anchor": tk.CENTER},
            {"ten": "Họ tên gia sư", "weight": 2, "minsize": 210, "anchor": tk.W},
            {"ten": "Buổi hoàn thành", "weight": 1, "minsize": 120, "anchor": tk.CENTER},
            {"ten": "Tổng thù lao tạm tính", "weight": 1, "minsize": 160, "anchor": tk.CENTER},
            {"ten": "Trạng thái bảng lương", "weight": 1, "minsize": 140, "anchor": tk.CENTER},
        ]
        self.bang_th = BangCoHanhDong(
            card1,
            cot_cau_hinh=cot1,
            cac_nut=[
                {
                    "text": "Tính & Lưu BL", "icon": "check",
                    "mau_nen": GD.MAU_TIM_CHINH, "mau_chu": GD.MAU_CHU_TRANG,
                    "hien_khi": lambda x: x.get("trang_thai_bang_luong") not in ("da_duyet", "da_thanh_toan"),
                    "on_click": lambda _i, x: self._mo_form_tinh_luong(x),
                }
            ],
            on_bam_nut=lambda _i, x: self._mo_form_tinh_luong(x),
            rong_thao_tac=165,
        )
        self.bang_th.pack(fill=tk.BOTH, expand=True)

        # ── TAB 2: LỊCH SỬ CHI TRẢ & XÁC NHẬN THANH TOÁN ──
        cc2 = tk.Frame(tab_bl, bg=GD.MAU_CARD, padx=16, pady=12,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc2.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc2, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=(0, 12))
        tk.Label(cc2, text="Trạng thái:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc_bl = ttk.Combobox(
            cc2, values=["Tất cả", "cho_ke_toan_lap", "cho_giam_doc_duyet", "da_duyet", "da_thanh_toan"], state="readonly", width=18
        )
        self.cb_loc_bl.set("Tất cả")
        self.cb_loc_bl.pack(side=tk.LEFT)
        self.cb_loc_bl.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc_bl())
        self.nhan_tt2 = tk.Label(cc2, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt2.pack(side=tk.RIGHT)

        card2 = tk.Frame(tab_bl, bg=GD.MAU_CARD, padx=14, pady=12,
                         highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card2.pack(fill=tk.BOTH, expand=True)
        cot2 = [
            {"ten": "Mã BL", "weight": 0, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Gia sư", "weight": 2, "minsize": 150, "anchor": tk.W},
            {"ten": "Tháng", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Buổi", "weight": 0, "minsize": 55, "anchor": tk.CENTER},
            {"ten": "Thù lao", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            {"ten": "Thưởng", "weight": 0, "minsize": 80, "anchor": tk.CENTER},
            {"ten": "Phạt", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Thực lĩnh", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 115, "anchor": tk.CENTER},
            {"ten": "Ngày chi", "weight": 0, "minsize": 90, "anchor": tk.CENTER},
        ]
        self.bang_bl = BangCoHanhDong(
            card2,
            cot_cau_hinh=cot2,
            cac_nut=[
                {
                    "text": "Chi tiết", "icon": "search",
                    "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, bl: self._xem_chi_tiet_bl(bl),
                },
                {
                    "text": "Chi trả", "icon": "wallet",
                    "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
                    "hien_khi": lambda bl: bl.get("trang_thai") == "da_duyet",
                    "on_click": lambda _i, bl: self._mo_form_chi_tra(bl),
                },
            ],
            on_bam_nut=lambda _i, bl: self._xem_chi_tiet_bl(bl),
            rong_thao_tac=210,
        )
        self.bang_bl.pack(fill=tk.BOTH, expand=True)

        # ── TAB 3: ĐƠN GIÁ THÙ LAO THEO LỚP ──
        cc3 = tk.Frame(tab_dg, bg=GD.MAU_CARD, padx=16, pady=12,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc3.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc3, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=8, pady=5).pack(side=tk.LEFT, padx=(0, 10))
        tk.Label(cc3, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim_dg = ttk.Entry(cc3, width=20)
        self.o_tim_dg.pack(side=tk.LEFT)
        self.o_tim_dg.bind("<KeyRelease>", lambda _e: self._ap_dung_loc_dg())
        tk.Label(cc3, text="(Giá mới chỉ áp dụng cho buổi chưa hoàn thành về sau)",
                 font=(GD.FONT_CHINH, 8), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(10, 0))
        self.nhan_tt3 = tk.Label(cc3, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt3.pack(side=tk.RIGHT)

        card3 = tk.Frame(tab_dg, bg=GD.MAU_CARD, padx=14, pady=12,
                         highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card3.pack(fill=tk.BOTH, expand=True)
        cot3 = [
            {"ten": "Mã lớp", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "Tên lớp học", "weight": 2, "minsize": 220, "anchor": tk.W},
            {"ten": "Môn · Khối", "weight": 0, "minsize": 115, "anchor": tk.CENTER},
            {"ten": "Đơn giá thù lao GS / ca", "weight": 1, "minsize": 165, "anchor": tk.CENTER},
        ]
        self.bang_dg = BangCoHanhDong(
            card3,
            cot_cau_hinh=cot3,
            cac_nut=[
                {
                    "text": "Sửa đơn giá", "icon": "edit",
                    "mau_nen": GD.MAU_TIM_CHINH, "mau_chu": GD.MAU_CHU_TRANG,
                    "on_click": lambda _i, l: self._sua_don_gia(l),
                }
            ],
            on_bam_nut=lambda _i, l: self._sua_don_gia(l),
            rong_thao_tac=155,
        )
        self.bang_dg.pack(fill=tk.BOTH, expand=True)

    def tai_du_lieu(self):
        thang = self.o_thang.get().strip() or "11-2026"

        def _tai():
            kq_th = self._controller.tong_hop_buoi_day(thang)
            kq_bl = self._controller.lay_bang_luong()
            kq_lop = self._controller.lay_danh_sach_lop()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat_tat_ca(kq_th, kq_bl, kq_lop))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _tong_hop(self):
        thang = self.o_thang.get().strip() or "11-2026"
        self.nhan_tt1.config(text="⏳ Đang tổng hợp...", fg=GD.MAU_CAM)

        def _tai():
            kq_th = self._controller.tong_hop_buoi_day(thang)
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat_tab1(kq_th))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat_tat_ca(self, kq_th: dict, kq_bl: dict, kq_lop: dict):
        if not self._khung_cha.winfo_exists():
            return
        self._cap_nhat_tab1(kq_th)
        self._ds_bl = kq_bl.get("du_lieu") or []
        self._ds_lop = kq_lop.get("du_lieu") or []
        self._ap_dung_loc_bl()
        self._ap_dung_loc_dg()

    def _cap_nhat_tab1(self, kq_th: dict):
        if not self._khung_cha.winfo_exists():
            return
        self._ds_th = kq_th.get("du_lieu") or []
        self.bang_th.nap_du_lieu(
            self._ds_th,
            row_ids=[x["ma_gia_su"] for x in self._ds_th],
            values_fn=lambda x: (
                x["ma_gia_su"],
                x["ho_ten_gia_su"],
                x["tong_so_buoi_day"],
                f"{x['tong_thu_lao']:,.0f} đ",
                self.NHAN_TRANG_THAI_BL.get(x.get("trang_thai_bang_luong"), "Chưa lập bảng lương"),
            ),
        )
        self.nhan_tt1.config(text=f"✓ {len(self._ds_th)} gia sư có buổi hoàn thành", fg=GD.MAU_XANH_LA)

    def _ap_dung_loc_bl(self):
        loc = self.cb_loc_bl.get()
        ds_loc = [bl for bl in self._ds_bl if loc == "Tất cả" or bl.get("trang_thai") == loc]
        self.bang_bl.nap_du_lieu(
            ds_loc,
            row_ids=[bl["ma_bang_luong"] for bl in ds_loc],
            values_fn=lambda bl: (
                bl["ma_bang_luong"],
                bl["ho_ten_gia_su"],
                bl["thang_nam"],
                bl["tong_so_buoi_day"],
                f"{bl['tong_thu_lao']:,.0f} đ",
                f"{bl['tien_thuong']:,.0f} đ",
                f"{bl['tien_phat']:,.0f} đ",
                f"{bl['thuc_linh']:,.0f} đ",
                self.NHAN_TRANG_THAI_BL.get(bl.get("trang_thai"), bl.get("trang_thai") or "-"),
                bl.get("ngay_thanh_toan") or "-",
            ),
        )
        tong_chi = sum(float(x.get("thuc_linh") or 0) for x in ds_loc)
        self.nhan_tt2.config(text=f"✓ {len(ds_loc)}/{len(self._ds_bl)} bảng lương | Tổng: {tong_chi:,.0f} đ", fg=GD.MAU_XANH_LA)

    def _ap_dung_loc_dg(self):
        tu_khoa = self.o_tim_dg.get().strip().lower()
        ds_loc = [
            l for l in self._ds_lop
            if not tu_khoa
            or tu_khoa in str(l.get("ma_lop", "")).lower()
            or tu_khoa in str(l.get("ten_lop", "")).lower()
            or tu_khoa in str(l.get("ma_mon", "")).lower()
        ]
        self.bang_dg.nap_du_lieu(
            ds_loc,
            row_ids=[l["ma_lop"] for l in ds_loc],
            values_fn=lambda l: (
                l["ma_lop"],
                l["ten_lop"],
                f"{l['ma_mon']} · {l['ma_khoi']}",
                f"{l['don_gia_thu_lao_gs']:,.0f} đ",
            ),
        )
        self.nhan_tt3.config(text=f"✓ {len(ds_loc)}/{len(self._ds_lop)} lớp", fg=GD.MAU_XANH_LA)

    def _lap_bl_hang_loat(self):
        thang = self.o_thang.get().strip()
        if not thang:
            messagebox.showwarning("Thiếu tháng", "Vui lòng nhập tháng/năm (MM-YYYY)!")
            return
        ds_cho = [
            x for x in self._ds_th
            if int(x.get("tong_so_buoi_day") or 0) > 0
            and x.get("trang_thai_bang_luong") not in ("da_duyet", "da_thanh_toan")
        ]
        if not ds_cho:
            messagebox.showinfo("Đã lập đủ", f"Không còn gia sư nào chưa duyệt/chưa trả bảng lương trong tháng {thang}.")
            return
        if not messagebox.askyesno(
            "Xác nhận lập bảng lương hàng loạt",
            f"Hệ thống sẽ tính & gửi Giám đốc duyệt {len(ds_cho)} bảng lương tháng {thang}.\nTiếp tục?",
        ):
            return
        kq = self._controller.tinh_luu_bang_luong_hang_loat(thang)
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Thông báo / Lỗi", kq["thong_bao"])

    def _mo_form_tinh_luong(self, gs: dict):
        if not gs:
            return
        thang = self.o_thang.get().strip() or "11-2026"
        if gs.get("trang_thai_bang_luong") in ("da_duyet", "da_thanh_toan"):
            messagebox.showinfo("Không thể lập lại", "Bảng lương tháng này đã được duyệt hoặc chi trả.")
            return

        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Đối soát & Lưu bảng lương — {gs['ma_gia_su']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"{gs['ho_ten_gia_su']} ({gs['ma_gia_su']}) — Tháng {thang}",
                 font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))
        tk.Label(khung, text=f"Số buổi hoàn thành: {gs['tong_so_buoi_day']} | Tổng thù lao: {gs['tong_thu_lao']:,.0f} VNĐ",
                 font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        if gs.get("ghi_chu_duyet"):
            tk.Label(
                khung,
                text=f"⚠ Ghi chú từ Giám đốc: {gs['ghi_chu_duyet']}",
                font=(GD.FONT_CHINH, 9, "bold"), fg="#B45309", bg="#FEF3C7",
                padx=8, pady=6, wraplength=390, justify=tk.LEFT,
            ).pack(fill=tk.X, pady=(0, 10))

        thuong_cu = float(gs.get("tien_thuong") or 0)
        phat_cu = float(gs.get("tien_phat") or 0)
        tk.Label(khung, text="Tiền thưởng (VNĐ):", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_thuong = ttk.Entry(khung)
        o_thuong.insert(0, str(int(thuong_cu)) if thuong_cu == int(thuong_cu) else str(thuong_cu))
        o_thuong.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Tiền phạt / khấu trừ (VNĐ):", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_phat = ttk.Entry(khung)
        o_phat.insert(0, str(int(phat_cu)) if phat_cu == int(phat_cu) else str(phat_cu))
        o_phat.pack(fill=tk.X, pady=(2, 8))

        thuc_bandau = max(0.0, float(gs["tong_thu_lao"]) + thuong_cu - phat_cu)
        lbl_thuc = tk.Label(khung, text=f"Thực lĩnh dự kiến: {thuc_bandau:,.0f} VNĐ",
                            font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        lbl_thuc.pack(anchor=tk.W, pady=(4, 12))

        def _cap_nhat_du_kien(_e=None):
            try:
                th = float(o_thuong.get().strip() or 0)
                ph = float(o_phat.get().strip() or 0)
                thuc = max(0.0, float(gs["tong_thu_lao"]) + th - ph)
                lbl_thuc.config(text=f"Thực lĩnh dự kiến: {thuc:,.0f} VNĐ")
            except ValueError:
                lbl_thuc.config(text="Thực lĩnh dự kiến: (nhập số hợp lệ)")

        o_thuong.bind("<KeyRelease>", _cap_nhat_du_kien)
        o_phat.bind("<KeyRelease>", _cap_nhat_du_kien)

        def _luu():
            try:
                thuong = float(o_thuong.get().strip() or 0)
                phat = float(o_phat.get().strip() or 0)
                if thuong < 0 or phat < 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Sai định dạng", "Tiền thưởng và phạt phải là số ≥ 0!", parent=cs)
                return
            kq = self._controller.tinh_luu_bang_luong({
                "ma_gia_su": gs["ma_gia_su"],
                "thang_nam": thang,
                "tong_so_buoi_day": gs["tong_so_buoi_day"],
                "tong_thu_lao": gs["tong_thu_lao"],
                "tien_thuong": thuong,
                "tien_phat": phat,
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Lưu & Gửi Giám đốc duyệt", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 440)

    def _xem_chi_tiet_bl(self, bl: dict):
        if not bl:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chi tiết bảng lương — {bl['ma_bang_luong']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Bảng lương {bl['ma_bang_luong']}",
                 font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))

        for nhan, gt in [
            ("Gia sư", f"{bl.get('ho_ten_gia_su') or '-'} ({bl.get('ma_gia_su')})"),
            ("Tháng / Năm", bl.get("thang_nam") or "-"),
            ("Số buổi hoàn thành", f"{bl['tong_so_buoi_day']} buổi"),
            ("Tổng thù lao", f"{bl['tong_thu_lao']:,.0f} đ"),
            ("Tiền thưởng", f"{bl['tien_thuong']:,.0f} đ"),
            ("Tiền phạt", f"{bl['tien_phat']:,.0f} đ"),
            ("Thực lĩnh", f"{bl['thuc_linh']:,.0f} đ"),
            ("Trạng thái", self.NHAN_TRANG_THAI_BL.get(bl.get("trang_thai"), bl.get("trang_thai"))),
            ("Ghi chú duyệt GĐ", bl.get("ghi_chu_duyet") or "-"),
            ("Ngày chi trả", bl.get("ngay_thanh_toan") or "Chưa chi trả"),
            ("Hình thức", bl.get("hinh_thuc_thanh_toan") or "-"),
        ]:
            dong = tk.Frame(khung, bg=GD.MAU_CARD)
            dong.pack(fill=tk.X, pady=3)
            tk.Label(dong, text=f"{nhan}:", width=18, anchor=tk.W,
                     font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(dong, text=str(gt), anchor=tk.W,
                     font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT)

        hang = tk.Frame(khung, bg=GD.MAU_CARD)
        hang.pack(fill=tk.X, pady=(14, 0))
        if bl.get("trang_thai") == "da_duyet":
            GD.tao_nut(hang, text="Xác nhận chi trả", icon="wallet",
                       command=lambda: (cs.destroy(), self._mo_form_chi_tra(bl)),
                       mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, pady=8).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6))
        GD.tao_nut(hang, text="Đóng", icon="x", command=cs.destroy,
                   mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, pady=8).pack(side=tk.LEFT, expand=True, fill=tk.X)
        GD.can_giua_cua_so(cs, 450)

    def _mo_form_chi_tra(self, bl: dict):
        if not bl or bl.get("trang_thai") != "da_duyet":
            messagebox.showwarning("Chưa thể chi trả", "Chỉ chi trả được bảng lương đã được Giám đốc duyệt.")
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Xác nhận chi trả lương — {bl['ma_bang_luong']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Chi trả bảng lương {bl['ma_bang_luong']}",
                 font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        tk.Label(khung, text=f"Gia sư: {bl['ho_ten_gia_su']} | Thực lĩnh: {bl['thuc_linh']:,.0f} VNĐ",
                 font=(GD.FONT_CHINH, 10), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 10))
        tk.Label(khung, text="Hình thức chi trả (*):", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_ht = ttk.Combobox(khung, values=["chuyen_khoan_ngan_hang", "tien_mat"], state="readonly")
        cb_ht.current(0)
        cb_ht.pack(fill=tk.X, pady=(4, 14))

        def _luu():
            kq = self._controller.xac_nhan_chi_tra_luong(bl["ma_bang_luong"], cb_ht.get())
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Xác nhận đã chi trả", icon="wallet", command=_luu,
                   mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 420)

    def _sua_don_gia(self, l: dict):
        if not l:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Sửa đơn giá thù lao — {l['ma_lop']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=20, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)
        tk.Label(khung, text=f"Lớp: {l['ten_lop']} ({l['ma_lop']})",
                 font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))
        tk.Label(khung, text="Đơn giá thù lao / ca (VNĐ) (*):", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o = ttk.Entry(khung)
        o.insert(0, str(int(l["don_gia_thu_lao_gs"])))
        o.pack(fill=tk.X, pady=(4, 14))

        def _luu():
            try:
                gia = float(o.get().strip())
                if gia <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Sai định dạng", "Đơn giá thù lao phải là số dương!", parent=cs)
                return
            kq = self._controller.cap_nhat_don_gia_thu_lao(l["ma_lop"], gia)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Lưu Đơn Giá", icon="check", command=_luu, pady=9).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 400)


class ManHinhDoiSoatThuChi:
    """Màn hình Đối soát Thu – Chi tháng của Phòng Kế Toán."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = TaiChinhGiamDocController(ket_noi)
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        from datetime import date
        cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(cc, text="Tháng đối soát (MM-YYYY):", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_thang = ttk.Entry(cc, width=10)
        self.o_thang.insert(0, date.today().strftime("%m-%Y"))
        self.o_thang.pack(side=tk.LEFT, padx=(0, 8))
        GD.tao_nut(
            cc, text="Xem đối soát", icon="search", command=self.tai_du_lieu,
            mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=10, pady=5,
        ).pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(
            cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=5,
        ).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        # Hàng 4 thẻ KPI tổng quan Thu - Chi
        hang_kpi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        hang_kpi.pack(fill=tk.X, pady=(0, 12))
        for col in range(4):
            hang_kpi.grid_columnconfigure(col, weight=1, uniform="kpi")

        self._kpi_labels: dict[str, tk.Label] = {}
        cau_hinh_kpi = [
            ("thuc_thu", "THỰC THU TRONG THÁNG", "0 đ", GD.MAU_XANH_LA, "#ECFDF5"),
            ("da_chi", "ĐÃ CHI LƯƠNG GIA SƯ", "0 đ", GD.MAU_TIM_CHINH, GD.PASTEL_TIM),
            ("chenh_lech", "CHÊNH LỆCH THU – CHI", "0 đ", GD.MAU_XANH_DUONG, GD.PASTEL_XANH),
            ("qua_han", "NỢ QUÁ HẠN TOÀN KỲ", "0 đ", GD.MAU_DO, GD.PASTEL_HONG),
        ]
        for idx, (ma, td, gt, mau, nen_badge) in enumerate(cau_hinh_kpi):
            card = tk.Frame(
                hang_kpi, bg=GD.MAU_CARD, padx=16, pady=14,
                highlightbackground=GD.MAU_VIEN, highlightthickness=1,
            )
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 10, 0))
            tk.Label(card, text=td, font=(GD.FONT_CHINH, 8, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(anchor=tk.W)
            lbl = tk.Label(card, text=gt, font=(GD.FONT_CHINH, 16, "bold"), fg=mau, bg=GD.MAU_CARD)
            lbl.pack(anchor=tk.W, pady=(6, 0))
            self._kpi_labels[ma] = lbl

        # 2 khung chi tiết song song Thu Học Phí & Chi Thù Lao
        luoi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        luoi.pack(fill=tk.BOTH, expand=True)
        luoi.grid_columnconfigure(0, weight=1, uniform="chi_tiet")
        luoi.grid_columnconfigure(1, weight=1, uniform="chi_tiet")

        khung_thu = tk.Frame(luoi, bg=GD.MAU_CARD, padx=18, pady=16,
                             highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        khung_thu.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        tk.Label(khung_thu, text="CHI TIẾT THU HỌC PHÍ & CÔNG NỢ", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 10))
        self._dong_thu: dict[str, tk.Label] = {}
        for k, nhan in [
            ("so_hoa_don", "Số hóa đơn phát hành trong tháng"),
            ("tong_phai_thu_thang", "Tổng tiền học phí phải thu tháng"),
            ("con_no_thang", "Còn nợ của riêng hóa đơn tháng"),
            ("so_phieu_thu", "Số phiếu thu tiền thực tế trong tháng"),
            ("thuc_thu_thang", "Tổng tiền đã thực thu trong tháng"),
            ("so_hd_qua_han", "Số hóa đơn đang quá hạn toàn hệ thống"),
            ("tong_no_qua_han", "Tổng dư nợ quá hạn cần đôn đốc"),
        ]:
            h = tk.Frame(khung_thu, bg=GD.MAU_CARD)
            h.pack(fill=tk.X, pady=5)
            tk.Label(h, text=nhan, font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            v = tk.Label(h, text="-", font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD)
            v.pack(side=tk.RIGHT)
            self._dong_thu[k] = v

        khung_chi = tk.Frame(luoi, bg=GD.MAU_CARD, padx=18, pady=16,
                             highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        khung_chi.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        tk.Label(khung_chi, text="CHI TIẾT QUỸ LƯƠNG & THÙ LAO GIA SƯ", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 10))
        self._dong_chi: dict[str, tk.Label] = {}
        for k, nhan in [
            ("so_bang_luong", "Số bảng lương đã lập trong tháng"),
            ("tong_quy_luong_thang", "Tổng thực lĩnh quỹ lương tháng"),
            ("luong_da_chi_tra_thang", "Đã chi trả cho gia sư"),
            ("luong_cho_chi_tra_thang", "Đang chờ GĐ duyệt / chờ chi trả"),
            ("chenh_lech_thuc_thu_chi", "Dòng tiền ròng (Thực thu − Đã chi)"),
        ]:
            h = tk.Frame(khung_chi, bg=GD.MAU_CARD)
            h.pack(fill=tk.X, pady=5)
            tk.Label(h, text=nhan, font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            v = tk.Label(h, text="-", font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD)
            v.pack(side=tk.RIGHT)
            self._dong_chi[k] = v

    def tai_du_lieu(self):
        thang = self.o_thang.get().strip()
        self.nhan_tt.config(text="⏳ Đang đối soát...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_bao_cao_thu_chi(thang)
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        if not kq.get("thanh_cong") or not isinstance(kq.get("du_lieu"), dict):
            self.nhan_tt.config(text=kq.get("thong_bao") or "Không tải được báo cáo.", fg=GD.MAU_DO)
            return
        dl = kq["du_lieu"]
        self.nhan_tt.config(text=f"✓ Đã đối soát tháng {dl.get('thang_nam')}", fg=GD.MAU_XANH_LA)

        self._kpi_labels["thuc_thu"].config(text=f"{float(dl.get('thuc_thu_thang') or 0):,.0f} đ")
        self._kpi_labels["da_chi"].config(text=f"{float(dl.get('luong_da_chi_tra_thang') or 0):,.0f} đ")
        cl = float(dl.get("chenh_lech_thuc_thu_chi") or 0)
        self._kpi_labels["chenh_lech"].config(
            text=f"{cl:+,.0f} đ",
            fg=GD.MAU_XANH_DUONG if cl >= 0 else GD.MAU_DO,
        )
        self._kpi_labels["qua_han"].config(text=f"{float(dl.get('tong_no_qua_han') or 0):,.0f} đ")

        for k, lbl in self._dong_thu.items():
            gt = dl.get(k, 0)
            lbl.config(text=f"{int(gt)}" if k.startswith("so_") else f"{float(gt):,.0f} đ")
        for k, lbl in self._dong_chi.items():
            gt = dl.get(k, 0)
            lbl.config(text=f"{int(gt)}" if k.startswith("so_") else f"{float(gt):,.0f} đ")
