# =============================================================================
# CLIENT VIEW: HỌC PHÍ (KẾ TOÁN) - CLIENT/VIEWS/KE_TOAN/MAN_HINH_HOC_PHI.PY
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


class ManHinhHocPhi:
    """Màn hình Học phí (Kế Toán — thao tác trực tiếp trong từng hàng)."""

    NHAN_TRANG_THAI_HD = {
        "chua_dong": "Chưa đóng",
        "con_no": "Còn nợ",
        "da_thanh_toan": "Đã thanh toán",
        "qua_han": "Quá hạn",
    }
    NHAN_TRANG_THAI_KHOI = {"dang_ap_dung": "Đang áp dụng", "tam_ngung": "Tạm ngừng"}

    def __init__(self, khung_cha: tk.Frame, ket_noi, muc: int | None = None):
        self._khung_cha = khung_cha
        self._controller = TaiChinhGiamDocController(ket_noi)
        self._muc = muc
        self._ds_hd: list[dict] = []
        self._ds_pt: list[dict] = []
        self._ds_khoi: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        nb = ttk.Notebook(self._khung_cha, style="AnTab.TNotebook" if self._muc is not None else "TNotebook")
        nb.pack(fill=tk.BOTH, expand=True)

        pad_x = 0 if self._muc is not None else 4
        pad_y = 0 if self._muc is not None else 8
        tab_hd = tk.Frame(nb, bg=GD.MAU_NEN, padx=pad_x, pady=pad_y)
        tab_pt = tk.Frame(nb, bg=GD.MAU_NEN, padx=pad_x, pady=pad_y)
        tab_muc = tk.Frame(nb, bg=GD.MAU_NEN, padx=pad_x, pady=pad_y)
        i1 = lay_icon("clipboard", size=15, mau=GD.MAU_TIM_CHINH)
        i2 = lay_icon("wallet", size=15, mau="#059669")
        i3 = lay_icon("settings", size=15, mau="#475569")
        nb._tab_icons = [i1, i2, i3]
        nb.add(tab_hd, text=" Khoản phải thu & Phiếu thu ", image=i1, compound=tk.LEFT)
        nb.add(tab_pt, text=" Lịch sử thanh toán (Phiếu thu) ", image=i2, compound=tk.LEFT)
        nb.add(tab_muc, text=" Quản lý mức học phí ", image=i3, compound=tk.LEFT)
        if self._muc is not None:
            nb.select(self._muc)

        # ── TAB 1: KHOẢN PHẢI THU & THU TIỀN TRONG HÀNG ──
        cc1 = tk.Frame(tab_hd, bg=GD.MAU_CARD, padx=16, pady=12,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc1.pack(fill=tk.X, pady=(0, 12))

        GD.tao_nut(cc1, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=8, pady=5).pack(side=tk.LEFT, padx=(0, 5))
        GD.tao_nut(cc1, text="Tạo hóa đơn", icon="plus", command=self._mo_form_tao_hd,
                   mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=8, pady=5).pack(side=tk.LEFT, padx=(0, 5))
        GD.tao_nut(cc1, text="Phát hành hàng loạt", icon="clipboard", command=self._mo_form_hang_loat,
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=8, pady=5).pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(cc1, text="Trạng thái:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 4))
        self.cb_loc_hd = ttk.Combobox(
            cc1, values=["Tất cả", "chua_dong", "con_no", "da_thanh_toan", "qua_han"], state="readonly", width=13
        )
        self.cb_loc_hd.set("Tất cả")
        self.cb_loc_hd.pack(side=tk.LEFT, padx=(0, 8))
        self.cb_loc_hd.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc_hd())

        tk.Label(cc1, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 4))
        self.o_tim_hd = ttk.Entry(cc1, width=15)
        self.o_tim_hd.pack(side=tk.LEFT)
        self.o_tim_hd.bind("<KeyRelease>", lambda _e: self._ap_dung_loc_hd())

        self.nhan_tt1 = tk.Label(cc1, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt1.pack(side=tk.RIGHT)

        card1 = tk.Frame(tab_hd, bg=GD.MAU_CARD, padx=14, pady=12,
                         highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card1.pack(fill=tk.BOTH, expand=True)
        cot1 = [
            {"ten": "Mã HĐ", "weight": 0, "minsize": 92, "anchor": tk.CENTER},
            {"ten": "Mã ĐK", "weight": 0, "minsize": 60, "anchor": tk.CENTER},
            {"ten": "Học viên", "weight": 2, "minsize": 140, "anchor": tk.W},
            {"ten": "Tháng", "weight": 0, "minsize": 68, "anchor": tk.CENTER},
            {"ten": "Buổi", "weight": 0, "minsize": 46, "anchor": tk.CENTER},
            {"ten": "Tổng tiền", "weight": 1, "minsize": 88, "anchor": tk.CENTER},
            {"ten": "Đã đóng", "weight": 1, "minsize": 86, "anchor": tk.CENTER},
            {"ten": "Còn nợ", "weight": 1, "minsize": 86, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
        ]
        self.bang_hd = BangCoHanhDong(
            card1,
            cot_cau_hinh=cot1,
            cac_nut=[
                {
                    "text": "Xem", "icon": "search", "padx": 5,
                    "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, hd: self._xem_chi_tiet_hd(hd),
                },
                {
                    "text": "Thu tiền", "icon": "wallet", "padx": 5,
                    "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
                    "hien_khi": lambda hd: float(hd.get("so_tien_con_no") or 0) > 0,
                    "on_click": lambda _i, hd: self._mo_form_thu_tien(hd),
                },
            ],
            on_bam_nut=lambda _i, hd: self._xem_chi_tiet_hd(hd),
            rong_thao_tac=175,
        )
        self.bang_hd.pack(fill=tk.BOTH, expand=True)

        # ── TAB 2: LỊCH SỬ THANH TOÁN (PHIẾU THU) ──
        cc2 = tk.Frame(tab_pt, bg=GD.MAU_CARD, padx=16, pady=12,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc2.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc2, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=(0, 12))
        tk.Label(cc2, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim_pt = ttk.Entry(cc2, width=22)
        self.o_tim_pt.pack(side=tk.LEFT)
        self.o_tim_pt.bind("<KeyRelease>", lambda _e: self._ap_dung_loc_pt())
        self.nhan_tt2 = tk.Label(cc2, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt2.pack(side=tk.RIGHT)

        card2 = tk.Frame(tab_pt, bg=GD.MAU_CARD, padx=14, pady=12,
                         highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card2.pack(fill=tk.BOTH, expand=True)
        cot2 = [
            {"ten": "Mã PT", "weight": 0, "minsize": 85, "anchor": tk.CENTER},
            {"ten": "Mã HĐ", "weight": 0, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Học viên", "weight": 2, "minsize": 170, "anchor": tk.W},
            {"ten": "Số tiền thu", "weight": 1, "minsize": 110, "anchor": tk.CENTER},
            {"ten": "Hình thức nộp", "weight": 1, "minsize": 135, "anchor": tk.CENTER},
            {"ten": "Mã GD Ngân hàng", "weight": 1, "minsize": 150, "anchor": tk.CENTER},
            {"ten": "Ngày thu", "weight": 1, "minsize": 135, "anchor": tk.CENTER},
        ]
        self.bang_pt = BangCoHanhDong(
            card2,
            cot_cau_hinh=cot2,
            cac_nut=[
                {
                    "text": "Chi tiết", "icon": "search",
                    "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, pt: self._xem_chi_tiet_pt(pt),
                }
            ],
            on_bam_nut=lambda _i, pt: self._xem_chi_tiet_pt(pt),
            rong_thao_tac=120,
        )
        self.bang_pt.pack(fill=tk.BOTH, expand=True)

        # ── TAB 3: QUẢN LÝ MỨC HỌC PHÍ ──
        cc3 = tk.Frame(tab_muc, bg=GD.MAU_CARD, padx=16, pady=12,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc3.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc3, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=(0, 12))
        tk.Label(cc3, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim_muc = ttk.Entry(cc3, width=22)
        self.o_tim_muc.pack(side=tk.LEFT)
        self.o_tim_muc.bind("<KeyRelease>", lambda _e: self._ap_dung_loc_muc())
        tk.Label(cc3, text="(Mức tham chiếu cho nhu cầu/lớp mới, không ảnh hưởng hợp đồng đã ký)",
                 font=(GD.FONT_CHINH, 8), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(10, 0))
        self.nhan_tt3 = tk.Label(cc3, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt3.pack(side=tk.RIGHT)

        card3 = tk.Frame(tab_muc, bg=GD.MAU_CARD, padx=14, pady=12,
                         highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card3.pack(fill=tk.BOTH, expand=True)
        cot3 = [
            {"ten": "Mã khối", "weight": 0, "minsize": 76, "anchor": tk.CENTER},
            {"ten": "Tên khối / cấp độ", "weight": 2, "minsize": 150, "anchor": tk.W},
            {"ten": "Cấp học", "weight": 0, "minsize": 90, "anchor": tk.CENTER},
            {"ten": "Tại TT / b", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            {"ten": "Online / b", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            {"ten": "1 kèm 1 / b", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 0, "minsize": 95, "anchor": tk.CENTER},
        ]
        self.bang_muc = BangCoHanhDong(
            card3,
            cot_cau_hinh=cot3,
            cac_nut=[
                {
                    "text": "Sửa mức phí", "icon": "edit", "padx": 5,
                    "mau_nen": GD.MAU_TIM_CHINH, "mau_chu": GD.MAU_CHU_TRANG,
                    "on_click": lambda _i, k: self._mo_form_sua_muc_phi(k),
                }
            ],
            on_bam_nut=lambda _i, k: self._mo_form_sua_muc_phi(k),
            rong_thao_tac=130,
        )
        self.bang_muc.pack(fill=tk.BOTH, expand=True)

    def tai_du_lieu(self):
        self.nhan_tt1.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq_hd = self._controller.lay_danh_sach_hoa_don()
            kq_pt = self._controller.lay_lich_su_phieu_thu()
            kq_k = self._controller.lay_danh_muc_khoi()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat(kq_hd, kq_pt, kq_k))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq_hd: dict, kq_pt: dict, kq_k: dict):
        if not self._khung_cha.winfo_exists():
            return
        self._ds_hd = kq_hd.get("du_lieu") or []
        self._ds_pt = kq_pt.get("du_lieu") or []
        self._ds_khoi = kq_k.get("du_lieu") or []
        self._ap_dung_loc_hd()
        self._ap_dung_loc_pt()
        self._ap_dung_loc_muc()

    def _ap_dung_loc_hd(self):
        loc = self.cb_loc_hd.get()
        tu_khoa = self.o_tim_hd.get().strip().lower()
        ds_loc = [
            hd for hd in self._ds_hd
            if (
                loc == "Tất cả"
                or (loc == "qua_han" and hd.get("qua_han"))
                or hd.get("trang_thai") == loc
            )
            and (
                not tu_khoa
                or tu_khoa in str(hd.get("ma_hoa_don", "")).lower()
                or tu_khoa in str(hd.get("ma_dang_ky", "")).lower()
                or tu_khoa in str(hd.get("ho_ten_hoc_vien", "")).lower()
                or tu_khoa in str(hd.get("thang_nam", "")).lower()
            )
        ]
        self.bang_hd.nap_du_lieu(
            ds_loc,
            row_ids=[hd["ma_hoa_don"] for hd in ds_loc],
            values_fn=lambda hd: (
                hd["ma_hoa_don"],
                hd["ma_dang_ky"],
                hd["ho_ten_hoc_vien"],
                hd["thang_nam"],
                hd["tong_so_buoi_hoc"],
                f"{hd['tong_tien_hoc_phi']:,.0f} đ",
                f"{hd['so_tien_da_dong']:,.0f} đ",
                f"{hd['so_tien_con_no']:,.0f} đ",
                self.NHAN_TRANG_THAI_HD.get(hd.get("trang_thai"), hd.get("trang_thai") or "-")
                + (" · Quá hạn" if hd.get("qua_han") else ""),
            ),
        )
        tong_no = sum(float(x.get("so_tien_con_no") or 0) for x in ds_loc)
        self.nhan_tt1.config(
            text=f"✓ {len(ds_loc)}/{len(self._ds_hd)} hóa đơn | Còn nợ: {tong_no:,.0f} đ",
            fg=GD.MAU_XANH_LA if tong_no <= 0 else GD.MAU_TIM_CHINH,
        )

    def _ap_dung_loc_pt(self):
        tu_khoa = self.o_tim_pt.get().strip().lower()
        ds_loc = [
            pt for pt in self._ds_pt
            if not tu_khoa
            or tu_khoa in str(pt.get("ma_phieu_thu", "")).lower()
            or tu_khoa in str(pt.get("ma_hoa_don", "")).lower()
            or tu_khoa in str(pt.get("ho_ten_hoc_vien", "")).lower()
            or tu_khoa in str(pt.get("ma_giao_dich_ngan_hang", "")).lower()
        ]
        self.bang_pt.nap_du_lieu(
            ds_loc,
            row_ids=[pt["ma_phieu_thu"] for pt in ds_loc],
            values_fn=lambda pt: (
                pt["ma_phieu_thu"],
                pt["ma_hoa_don"],
                pt["ho_ten_hoc_vien"],
                f"{pt['so_tien_thu']:,.0f} đ",
                pt["hinh_thuc_nop"],
                pt.get("ma_giao_dich_ngan_hang") or "-",
                pt.get("ngay_thu") or "-",
            ),
        )
        tong_thu = sum(float(x.get("so_tien_thu") or 0) for x in ds_loc)
        self.nhan_tt2.config(text=f"✓ {len(ds_loc)} phiếu thu | Tổng thu: {tong_thu:,.0f} đ", fg=GD.MAU_XANH_LA)

    def _ap_dung_loc_muc(self):
        tu_khoa = self.o_tim_muc.get().strip().lower()
        ds_loc = [
            k for k in self._ds_khoi
            if not tu_khoa
            or tu_khoa in str(k.get("ma_khoi", "")).lower()
            or tu_khoa in str(k.get("ten_khoi", "")).lower()
            or tu_khoa in str(k.get("cap_hoc", "")).lower()
        ]
        self.bang_muc.nap_du_lieu(
            ds_loc,
            row_ids=[k["ma_khoi"] for k in ds_loc],
            values_fn=lambda k: (
                k["ma_khoi"],
                k["ten_khoi"],
                k["cap_hoc"],
                f"{float(k['don_gia_chuan_buoi']):,.0f} đ",
                f"{float(k.get('don_gia_online') or k['don_gia_chuan_buoi']):,.0f} đ",
                f"{float(k.get('don_gia_1_kem_1') or round(float(k['don_gia_chuan_buoi']) * 1.5, -3)):,.0f} đ",
                self.NHAN_TRANG_THAI_KHOI.get(k.get("trang_thai"), k.get("trang_thai") or "-"),
            ),
        )
        self.nhan_tt3.config(text=f"✓ {len(ds_loc)}/{len(self._ds_khoi)} khối", fg=GD.MAU_XANH_LA)

    def _xem_chi_tiet_hd(self, hd: dict):
        if not hd:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chi tiết hóa đơn — {hd['ma_hoa_don']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Hóa đơn {hd['ma_hoa_don']} ({hd['thang_nam']})",
                 font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))

        for nhan, gt in [
            ("Mã hợp đồng ĐK", hd["ma_dang_ky"]),
            ("Học viên", hd.get("ho_ten_hoc_vien") or "-"),
            ("Phụ huynh", f"{hd.get('ho_ten_phu_huynh') or '-'} ({hd.get('so_dien_thoai') or '-'})"),
            ("Số buổi tính phí", f"{hd['tong_so_buoi_hoc']} buổi"),
            ("Tổng tiền học phí", f"{hd['tong_tien_hoc_phi']:,.0f} đ"),
            ("Số tiền đã đóng", f"{hd['so_tien_da_dong']:,.0f} đ"),
            ("Số tiền còn nợ", f"{hd['so_tien_con_no']:,.0f} đ"),
            ("Hạn đóng tiền", hd.get("han_dong_tien") or "-"),
            ("Trạng thái", self.NHAN_TRANG_THAI_HD.get(hd.get("trang_thai"), hd.get("trang_thai"))),
            ("Payload VietQR", hd.get("ma_vietqr") or "-"),
        ]:
            dong = tk.Frame(khung, bg=GD.MAU_CARD)
            dong.pack(fill=tk.X, pady=3)
            tk.Label(dong, text=f"{nhan}:", width=18, anchor=tk.W,
                     font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(dong, text=str(gt), anchor=tk.W, wraplength=275, justify=tk.LEFT,
                     font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, fill=tk.X, expand=True)

        hang = tk.Frame(khung, bg=GD.MAU_CARD)
        hang.pack(fill=tk.X, pady=(14, 0))
        if float(hd.get("so_tien_con_no") or 0) > 0:
            GD.tao_nut(hang, text="Thu tiền & Lập PT", icon="wallet",
                       command=lambda: (cs.destroy(), self._mo_form_thu_tien(hd)),
                       mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, pady=8).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6))
        GD.tao_nut(hang, text="Đóng", icon="x", command=cs.destroy,
                   mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, pady=8).pack(side=tk.LEFT, expand=True, fill=tk.X)
        GD.can_giua_cua_so(cs, 470)

    def _xem_chi_tiet_pt(self, pt: dict):
        if not pt:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chi tiết phiếu thu — {pt['ma_phieu_thu']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Phiếu thu {pt['ma_phieu_thu']}",
                 font=(GD.FONT_CHINH, 13, "bold"), fg="#059669", bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))

        for nhan, gt in [
            ("Mã hóa đơn", f"{pt['ma_hoa_don']} (Tháng {pt.get('thang_nam') or '-'})"),
            ("Học viên", pt.get("ho_ten_hoc_vien") or "-"),
            ("Phụ huynh", pt.get("ho_ten_phu_huynh") or "-"),
            ("Số tiền thu", f"{pt['so_tien_thu']:,.0f} đ"),
            ("Hình thức nộp", pt.get("hinh_thuc_nop") or "-"),
            ("Mã GD ngân hàng", pt.get("ma_giao_dich_ngan_hang") or "-"),
            ("Ngày thu", pt.get("ngay_thu") or "-"),
            ("Nhân viên thu", pt.get("ten_nhan_vien_thu") or pt.get("ma_nhan_vien_thu") or "-"),
            ("Ghi chú", pt.get("ghi_chu") or "Không có"),
        ]:
            dong = tk.Frame(khung, bg=GD.MAU_CARD)
            dong.pack(fill=tk.X, pady=3)
            tk.Label(dong, text=f"{nhan}:", width=18, anchor=tk.W,
                     font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(dong, text=str(gt), anchor=tk.W, wraplength=275, justify=tk.LEFT,
                     font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, fill=tk.X, expand=True)

        GD.tao_nut(khung, text="Đóng", icon="x", command=cs.destroy,
                   mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, pady=8).pack(fill=tk.X, pady=(14, 0))
        GD.can_giua_cua_so(cs, 460)

    def _mo_form_tao_hd(self):
        ds_dk = self._controller.lay_danh_sach_dang_ky().get("du_lieu") or []
        ds_dk_hop_le = [d for d in ds_dk if d.get("trang_thai_hop_dong") == "da_vao_lop"]
        if not ds_dk_hop_le:
            messagebox.showwarning(
                "Chưa có hợp đồng vào lớp",
                "Chỉ xuất hóa đơn học phí cho hợp đồng đã ở trạng thái 'Đã vào lớp' (da_vao_lop)."
            )
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title("Xác định khoản phải thu & Phát hành Hóa đơn")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Hợp đồng đăng ký (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_dk = ttk.Combobox(
            khung,
            values=[f"{d['ma_dang_ky']} - {d['ho_ten_hoc_vien']} ({d['muc_phi_thoa_thuan']:,.0f}đ/buổi)" for d in ds_dk_hop_le],
            state="readonly",
        )
        cb_dk.current(0)
        cb_dk.pack(fill=tk.X, pady=(2, 8))

        from datetime import date
        hom_nay = date.today()
        tk.Label(khung, text="Tháng / Năm (MM-YYYY) (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_thang = ttk.Entry(khung)
        o_thang.insert(0, hom_nay.strftime("%m-%Y"))
        o_thang.pack(fill=tk.X, pady=(2, 8))

        tu_dem = tk.BooleanVar(value=True)
        tk.Checkbutton(
            khung, text="Tự đếm số buổi thực tế từ lịch học của lớp trong tháng",
            variable=tu_dem, bg=GD.MAU_CARD, activebackground=GD.MAU_CARD,
            font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_TIM_CHINH,
        ).pack(anchor=tk.W, pady=(2, 4))

        tk.Label(khung, text="Hoặc nhập thủ công số buổi tính phí:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_buoi = ttk.Entry(khung)

        def _goi_y_so_buoi(_evt=None):
            idx = cb_dk.current()
            so_buoi_tuan = int(ds_dk_hop_le[idx].get("so_buoi_tuan") or 2) if 0 <= idx < len(ds_dk_hop_le) else 2
            trang_thai_cu = str(o_buoi.cget("state"))
            o_buoi.config(state="normal")
            o_buoi.delete(0, tk.END)
            o_buoi.insert(0, str(so_buoi_tuan * 4))
            o_buoi.config(state=trang_thai_cu)

        def _doi_che_do_buoi(*_a):
            o_buoi.config(state="disabled" if tu_dem.get() else "normal")

        tu_dem.trace_add("write", _doi_che_do_buoi)
        cb_dk.bind("<<ComboboxSelected>>", _goi_y_so_buoi)
        _goi_y_so_buoi()
        _doi_che_do_buoi()
        o_buoi.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Hạn đóng tiền (YYYY-MM-DD)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_han = ttk.Entry(khung)
        o_han.insert(0, hom_nay.replace(day=15).isoformat() if hom_nay.day <= 15 else hom_nay.isoformat())
        o_han.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            so_buoi = None
            if not tu_dem.get():
                try:
                    so_buoi = int(o_buoi.get().strip())
                    if so_buoi <= 0:
                        raise ValueError
                except ValueError:
                    messagebox.showwarning("Sai định dạng", "Số buổi phải là số nguyên dương!", parent=cs)
                    return
            han = o_han.get().strip()
            if han:
                try:
                    date.fromisoformat(han)
                except ValueError:
                    messagebox.showwarning("Sai định dạng ngày", "Hạn đóng tiền phải theo định dạng YYYY-MM-DD!", parent=cs)
                    return
            dl = {
                "ma_dang_ky": cb_dk.get().split(" - ")[0],
                "thang_nam": o_thang.get().strip(),
                "han_dong_tien": han,
            }
            if so_buoi is not None:
                dl["tong_so_buoi_hoc"] = so_buoi
            kq = self._controller.tao_hoa_don(dl)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Phát hành Hóa đơn", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 480)

    def _mo_form_hang_loat(self):
        from datetime import date
        hom_nay = date.today()
        cs = tk.Toplevel(self._khung_cha)
        cs.title("Phát hành Hóa đơn Học phí Hàng loạt theo Tháng")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Phát hành hóa đơn hàng loạt", font=(GD.FONT_CHINH, 12, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))
        tk.Label(
            khung,
            text="Hệ thống sẽ tự động lấy toàn bộ hợp đồng đang học (da_vao_lop) chưa có hóa đơn trong tháng, "
                 "tự đếm số buổi thực tế từ lịch buổi học (hoặc theo số buổi/tuần nếu chưa sinh lịch) và gửi thông báo tới phụ huynh.",
            font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg="#F8FAFC", padx=10, pady=8, wraplength=420, justify=tk.LEFT,
        ).pack(fill=tk.X, pady=(0, 12))

        tk.Label(khung, text="Tháng / Năm (MM-YYYY) (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_thang = ttk.Entry(khung)
        o_thang.insert(0, hom_nay.strftime("%m-%Y"))
        o_thang.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Hạn đóng tiền (YYYY-MM-DD)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_han = ttk.Entry(khung)
        o_han.insert(0, hom_nay.replace(day=15).isoformat() if hom_nay.day <= 15 else hom_nay.isoformat())
        o_han.pack(fill=tk.X, pady=(2, 14))

        def _chay():
            han = o_han.get().strip()
            if han:
                try:
                    date.fromisoformat(han)
                except ValueError:
                    messagebox.showwarning("Sai định dạng ngày", "Hạn đóng tiền phải theo định dạng YYYY-MM-DD!", parent=cs)
                    return
            kq = self._controller.tao_hoa_don_hang_loat(o_thang.get().strip(), han)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Thông báo / Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Phát Hành Hóa Đơn Hàng Loạt", icon="check", command=_chay,
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 470)

    def _mo_form_thu_tien(self, hd: dict):
        if not hd or float(hd.get("so_tien_con_no") or 0) <= 0:
            messagebox.showinfo("Đã thanh toán", "Hóa đơn này không còn dư nợ.")
            return

        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Ghi nhận thanh toán & Lập phiếu thu — {hd['ma_hoa_don']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"HĐ {hd['ma_hoa_don']} — {hd.get('ho_ten_hoc_vien') or ''}",
                 font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        tk.Label(khung, text=f"Số tiền còn nợ: {hd['so_tien_con_no']:,.0f} VNĐ",
                 font=(GD.FONT_CHINH, 10, "bold"), fg="#DC2626", bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 10))

        tk.Label(khung, text="Số tiền thu (VNĐ) (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_tien = ttk.Entry(khung)
        o_tien.insert(0, str(int(hd["so_tien_con_no"])))
        o_tien.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Hình thức nộp", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_ht = ttk.Combobox(khung, values=["chuyen_khoan_vietqr", "tien_mat_tai_quay"], state="readonly")
        cb_ht.current(0)
        cb_ht.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Mã giao dịch ngân hàng (nếu chuyển khoản)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_gd = ttk.Entry(khung)
        o_gd.pack(fill=tk.X, pady=(2, 14))

        def _doi_ht(_e=None):
            if cb_ht.get() == "tien_mat_tai_quay":
                o_gd.delete(0, tk.END)
                o_gd.config(state="disabled")
            else:
                o_gd.config(state="normal")

        cb_ht.bind("<<ComboboxSelected>>", _doi_ht)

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
        GD.can_giua_cua_so(cs, 450)

    def _mo_form_sua_muc_phi(self, k: dict):
        if not k:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Sửa mức học phí — {k['ma_khoi']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)
        tk.Label(khung, text=f"{k['ten_khoi']} ({k['ma_khoi']}) — Đơn giá tham chiếu / buổi (VNĐ)",
                 font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 10))

        chuan = float(k["don_gia_chuan_buoi"] or 150000)
        ol = float(k.get("don_gia_online") or chuan)
        m11 = float(k.get("don_gia_1_kem_1") or round(chuan * 1.5, -3))

        tk.Label(khung, text="Tại trung tâm / buổi (*):", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_gia = ttk.Entry(khung)
        o_gia.insert(0, str(int(chuan)))
        o_gia.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Học Online / buổi (*):", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ol = ttk.Entry(khung)
        o_ol.insert(0, str(int(ol)))
        o_ol.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="1 kèm 1 / buổi (*):", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_11 = ttk.Entry(khung)
        o_11.insert(0, str(int(m11)))
        o_11.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            try:
                gia = float(o_gia.get().strip())
                gia_ol = float(o_ol.get().strip())
                gia_11 = float(o_11.get().strip())
                if gia <= 0 or gia_ol <= 0 or gia_11 <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Sai định dạng", "Các mức học phí phải là số dương!", parent=cs)
                return
            kq = self._controller.cap_nhat_muc_hoc_phi_khoi({
                "ma_khoi": k["ma_khoi"],
                "ten_khoi": k["ten_khoi"],
                "cap_hoc": k["cap_hoc"],
                "don_gia_chuan_buoi": gia,
                "don_gia_online": gia_ol,
                "don_gia_1_kem_1": gia_11,
                "trang_thai": k["trang_thai"],
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Lưu 3 mức học phí", icon="check", command=_luu, pady=9).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 430)
