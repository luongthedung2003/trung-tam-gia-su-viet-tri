# =============================================================================
# CLIENT VIEW: THEO DÕI HỌC TẬP, THÔNG BÁO & LỊCH KHẢ DỤNG - MAN_HINH_TIEN_DO_TB.PY
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.dao_tao_controller import DaoTaoController
from client.utils import giao_dien as GD
from client.utils.bang_lich_tuan import BangLichTuan
from client.utils.bang_hanh_dong import BangCoHanhDong


class ManHinhTheoDoiHocTap:
    """Màn hình Theo dõi học tập / Tiến độ & Điểm danh học viên."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._ds_td: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(cc, text="Lọc lớp:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_lop = ttk.Combobox(cc, values=["Tất cả"], state="readonly", width=26)
        self.cb_lop.set("Tất cả")
        self.cb_lop.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_lop.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc())

        tk.Label(cc, text="Tìm:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.o_tim = ttk.Entry(cc, width=18)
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
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        cot = [
            {"ten": "Mã HV", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "Họ tên học viên", "weight": 2, "minsize": 180, "anchor": tk.W},
            {"ten": "Mã lớp", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "Tên lớp", "weight": 2, "minsize": 210, "anchor": tk.W},
            {"ten": "Số buổi có mặt", "weight": 1, "minsize": 120, "anchor": tk.CENTER},
            {"ten": "Điểm KT TB", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cot,
            cac_nut=[
                {
                    "text": "Chi tiết", "icon": "search",
                    "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, r: self._xem_chi_tiet(r),
                }
            ],
            on_chon_dong=lambda _i, r: self._khi_chon(r),
            on_bam_nut=lambda _i, r: self._xem_chi_tiet(r),
            rong_thao_tac=120,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=10,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(
            card_ct, text="Chọn một học viên để xem chi tiết chuyên cần và điểm trung bình.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT,
        )
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        self.nhan_tt.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.xem_tien_do_hoc_vien()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        self._ds_td = kq.get("du_lieu") or []
        ds_lop = sorted({f"{r['ma_lop']} - {r['ten_lop']}" for r in self._ds_td if r.get("ma_lop")})
        cur = self.cb_lop.get()
        self.cb_lop["values"] = ["Tất cả"] + ds_lop
        self.cb_lop.set(cur if cur in (["Tất cả"] + ds_lop) else "Tất cả")
        self._ap_dung_loc()

    def _ap_dung_loc(self):
        loc_lop = self.cb_lop.get()
        ma_lop_loc = loc_lop.split(" - ")[0] if loc_lop and loc_lop != "Tất cả" else None
        tu_khoa = self.o_tim.get().strip().lower()
        ds_loc = [
            r for r in self._ds_td
            if (not ma_lop_loc or r.get("ma_lop") == ma_lop_loc)
            and (
                not tu_khoa
                or tu_khoa in str(r.get("ma_hoc_vien", "")).lower()
                or tu_khoa in str(r.get("ho_ten_hoc_vien", "")).lower()
                or tu_khoa in str(r.get("ten_lop", "")).lower()
            )
        ]
        self.bang.nap_du_lieu(
            ds_loc,
            row_ids=[f"{r['ma_hoc_vien']}_{r['ma_lop']}" for r in ds_loc],
            values_fn=lambda r: (
                r["ma_hoc_vien"],
                r["ho_ten_hoc_vien"],
                r["ma_lop"],
                r["ten_lop"],
                f"{r['so_buoi_co_mat']}/{r['so_buoi_diem_danh']}",
                r["diem_tb"] if r.get("diem_tb") is not None else "-",
            ),
        )
        self.nhan_tt.config(text=f"✓ {len(ds_loc)}/{len(self._ds_td)} bản ghi tiến độ", fg=GD.MAU_XANH_LA)

    def _khi_chon(self, r: dict):
        if not r:
            return
        tong = int(r.get("so_buoi_diem_danh") or 0)
        co_mat = int(r.get("so_buoi_co_mat") or 0)
        ty_le = f"{(co_mat * 100 / tong):.0f}%" if tong > 0 else "Chưa điểm danh"
        self.nhan_ct.config(
            text=(
                f"• Học viên: {r['ho_ten_hoc_vien']} ({r['ma_hoc_vien']}) — Lớp: {r['ten_lop']} ({r['ma_lop']})\n"
                f"• Chuyên cần: {co_mat}/{tong} buổi ({ty_le}) | Điểm kiểm tra trung bình: {r.get('diem_tb') or '-'}"
            ),
            fg=GD.MAU_CHU_CHINH,
        )

    def _xem_chi_tiet(self, r: dict):
        if not r:
            return
        tong = int(r.get("so_buoi_diem_danh") or 0)
        co_mat = int(r.get("so_buoi_co_mat") or 0)
        ty_le = f"{(co_mat * 100 / tong):.1f}%" if tong > 0 else "Chưa có dữ liệu"
        messagebox.showinfo(
            f"Tiến độ — {r['ho_ten_hoc_vien']}",
            f"Học viên: {r['ho_ten_hoc_vien']} ({r['ma_hoc_vien']})\n"
            f"Lớp học: {r['ten_lop']} ({r['ma_lop']})\n"
            f"Số buổi có mặt / Tổng điểm danh: {co_mat}/{tong} ({ty_le})\n"
            f"Điểm kiểm tra TB: {r.get('diem_tb') or 'Chưa chấm'}",
        )


class ManHinhThongBaoHocTap:
    """Màn hình Gửi & Quản lý thông báo học tập."""

    GOI_Y_NGUOI_NHAN = [
        "ALL (Toàn hệ thống)",
        "ROLE:gia_su (Tất cả Gia sư)",
        "ROLE:phu_huynh (Tất cả Phụ huynh)",
        "ROLE:hoc_vien (Tất cả Học viên)",
        "ROLE:qlgs (Bộ phận Quản lý Gia sư)",
    ]

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._ds_tb: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        form = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        form.pack(fill=tk.X, pady=(0, 12))
        tk.Label(form, text="📢 Soạn & Gửi thông báo học tập", font=(GD.FONT_CHINH, 11, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).grid(row=0, column=0, columnspan=4, sticky=tk.W, pady=(0, 8))

        tk.Label(form, text="Đối tượng nhận:", font=(GD.FONT_CHINH, 9, "bold"), bg=GD.MAU_CARD).grid(row=1, column=0, sticky=tk.W, pady=3)
        self.cb_nhan = ttk.Combobox(form, values=self.GOI_Y_NGUOI_NHAN, width=32)
        self.cb_nhan.set(self.GOI_Y_NGUOI_NHAN[0])
        self.cb_nhan.grid(row=1, column=1, sticky=tk.W, padx=8, pady=3)

        tk.Label(form, text="Tiêu đề (*):", font=(GD.FONT_CHINH, 9, "bold"), bg=GD.MAU_CARD).grid(row=1, column=2, sticky=tk.W, pady=3)
        self.o_tieu_de = ttk.Entry(form, width=36)
        self.o_tieu_de.grid(row=1, column=3, sticky=tk.EW, padx=8, pady=3)

        tk.Label(form, text="Nội dung (*):", font=(GD.FONT_CHINH, 9, "bold"), bg=GD.MAU_CARD).grid(row=2, column=0, sticky=tk.NW, pady=4)
        self.o_noi_dung = tk.Text(form, height=3, font=(GD.FONT_CHINH, 10), relief="solid", bd=1)
        self.o_noi_dung.grid(row=2, column=1, columnspan=3, sticky=tk.EW, padx=8, pady=4)
        form.grid_columnconfigure(3, weight=1)

        hang_nut = tk.Frame(form, bg=GD.MAU_CARD)
        hang_nut.grid(row=3, column=0, columnspan=4, sticky=tk.W, pady=(6, 0))
        GD.tao_nut(hang_nut, text="Gửi Thông Báo", icon="send", command=self._gui,
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=14, pady=6).pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(hang_nut, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(form, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.grid(row=3, column=3, sticky=tk.E)

        card = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        card.pack(fill=tk.BOTH, expand=True)

        cot = [
            {"ten": "Mã TB", "weight": 0, "minsize": 65, "anchor": tk.CENTER},
            {"ten": "Người nhận", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Tiêu đề", "weight": 2, "minsize": 210, "anchor": tk.W},
            {"ten": "Loại", "weight": 0, "minsize": 85, "anchor": tk.CENTER},
            {"ten": "Ngày gửi", "weight": 1, "minsize": 145, "anchor": tk.CENTER},
            {"ten": "Nội dung", "weight": 3, "minsize": 260, "anchor": tk.W},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cot,
            cac_nut=[
                {
                    "text": "Chi tiết", "icon": "search",
                    "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, tb: self._xem_chi_tiet(tb),
                }
            ],
            on_bam_nut=lambda _i, tb: self._xem_chi_tiet(tb),
            rong_thao_tac=115,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

    def tai_du_lieu(self):
        self.nhan_tt.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_thong_bao(tat_ca=True)
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        self._ds_tb = kq.get("du_lieu") or []
        self.bang.nap_du_lieu(
            self._ds_tb,
            row_ids=[tb["ma_thong_bao"] for tb in self._ds_tb],
            values_fn=lambda tb: (
                tb["ma_thong_bao"],
                tb.get("ma_tai_khoan_nhan") or "ALL",
                tb["tieu_de"],
                tb["loai_thong_bao"],
                tb["ngay_gui"],
                tb["noi_dung"],
            ),
        )
        self.nhan_tt.config(text=f"✓ {len(self._ds_tb)} thông báo", fg=GD.MAU_XANH_LA)

    def _xem_chi_tiet(self, tb: dict):
        if not tb:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Thông báo {tb['ma_thong_bao']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=tb["tieu_de"], font=(GD.FONT_CHINH, 12, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD, wraplength=410, justify=tk.LEFT).pack(anchor=tk.W, pady=(0, 6))
        tk.Label(
            khung,
            text=f"Mã TB: {tb['ma_thong_bao']} | Người nhận: {tb.get('ma_tai_khoan_nhan') or 'ALL'} | Ngày: {tb.get('ngay_gui')}",
            font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 10))
        tk.Label(khung, text=tb.get("noi_dung") or "", font=(GD.FONT_CHINH, 10),
                 fg=GD.MAU_CHU_CHINH, bg="#F8FAFC", padx=12, pady=10,
                 wraplength=410, justify=tk.LEFT).pack(fill=tk.BOTH, expand=True, pady=(0, 12))
        GD.tao_nut(khung, text="Đóng", icon="x", command=cs.destroy,
                   mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, pady=8).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 470)

    def _gui(self):
        td = self.o_tieu_de.get().strip()
        nd = self.o_noi_dung.get("1.0", tk.END).strip()
        if not td or not nd:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập tiêu đề và nội dung thông báo.")
            return
        dich_raw = self.cb_nhan.get().strip()
        dich = dich_raw.split(" (")[0].strip() if " (" in dich_raw else dich_raw
        kq = self._controller.gui_thong_bao({
            "ma_tai_khoan_nhan": dich or "ALL",
            "tieu_de": td,
            "noi_dung": nd,
            "loai_thong_bao": "lich_hoc",
        })
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self.o_tieu_de.delete(0, tk.END)
            self.o_noi_dung.delete("1.0", tk.END)
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])


class ManHinhLichKhaDung:
    """Màn hình Lịch khả dụng của toàn bộ gia sư (để Đào tạo sắp xếp lịch dạy)."""

    NHAN_THU = {
        "thu_2": "Thứ 2", "thu_3": "Thứ 3", "thu_4": "Thứ 4",
        "thu_5": "Thứ 5", "thu_6": "Thứ 6", "thu_7": "Thứ 7", "chu_nhat": "Chủ nhật",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._ds_lr: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(cc, text="Gia sư:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_gs = ttk.Combobox(cc, values=["Tất cả"], state="readonly", width=28)
        self.cb_gs.set("Tất cả")
        self.cb_gs.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_gs.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc())

        GD.tao_nut(
            cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6,
        ).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        self.luoi = BangLichTuan(
            self._khung_cha,
            tieu_de="Tổng hợp khung giờ khả dụng của Gia sư theo tuần",
            theo_ngay=False,
            on_chon_the=self._khi_chon_o,
        )
        self.luoi.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        card_ct = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=10,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(
            card_ct, text="Nhấp chọn 1 thẻ gia sư trên lưới lịch tuần để xem chi tiết khung giờ rảnh.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT,
        )
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        self.nhan_tt.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_lich_ranh_gia_su()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        self._ds_lr = kq.get("du_lieu") or []
        ds_gs = sorted({f"{r['ma_gia_su']} - {r['ho_ten_gia_su']}" for r in self._ds_lr if r.get("ma_gia_su")})
        cur = self.cb_gs.get()
        self.cb_gs["values"] = ["Tất cả"] + ds_gs
        self.cb_gs.set(cur if cur in (["Tất cả"] + ds_gs) else "Tất cả")
        self._ap_dung_loc()

    def _ap_dung_loc(self):
        gs_chon = self.cb_gs.get()
        ma_gs_loc = gs_chon.split(" - ")[0] if gs_chon and gs_chon != "Tất cả" else None
        ds_loc = [r for r in self._ds_lr if not ma_gs_loc or r.get("ma_gia_su") == ma_gs_loc]

        su_kien = []
        for lr in ds_loc:
            su_kien.append({
                "tieu_de": f"{lr['ho_ten_gia_su']} ({lr['ma_gia_su']})",
                "phu_de": f"#{lr['ma_lich_ranh']} · {lr['ma_ca']} - {lr['ten_ca']} ({lr.get('trang_thai') or 'san_sang'})",
                "thu_trong_tuan": lr["thu_trong_tuan"],
                "ma_ca": lr["ma_ca"],
                "mau": "xanh_la",
                "nhom": "chinh",
                "du_lieu_goc": lr,
            })
        self.luoi.nap_su_kien(su_kien, tu_nhay_den_tuan_co_lich=False)
        self.nhan_tt.config(text=f"✓ {len(ds_loc)}/{len(self._ds_lr)} khung giờ khả dụng", fg=GD.MAU_XANH_LA)

    def _khi_chon_o(self, item: dict):
        lr = item.get("du_lieu_goc") if isinstance(item, dict) and "du_lieu_goc" in item else (item or {})
        if not lr:
            return
        thu = self.NHAN_THU.get(lr.get("thu_trong_tuan"), lr.get("thu_trong_tuan"))
        self.nhan_ct.config(
            text=f"🗓 Gia sư {lr['ho_ten_gia_su']} ({lr['ma_gia_su']}) sẵn sàng nhận lớp vào {thu} · {lr['ma_ca']} ({lr['ten_ca']}) | Trạng thái: {lr.get('trang_thai') or 'san_sang'}",
            fg=GD.MAU_CHU_CHINH,
        )
