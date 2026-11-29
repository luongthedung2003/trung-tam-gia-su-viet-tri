# =============================================================================
# CLIENT VIEW: PHỤ HUYNH & HỌC VIÊN - MAN_HINH_PHU_HUYNH_HV.PY
# Đủ chức năng theo sơ đồ 01/10:
#   - Phụ huynh (5 Menu · 9 thao tác): Lớp học của HV, Thời khóa biểu, Kết quả học tập, Học phí, Thông báo
#   - Học viên (4 Menu · 5 thao tác): Lớp học của tôi, Thời khóa biểu, Kết quả học tập, Thông báo
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.admin_ph_hv_controller import AdminPhHvController
from client.models.phien_dang_nhap import PhienDangNhap
from client.utils import giao_dien as GD
from client.utils.bang_lich_tuan import BangLichTuan
from client.utils.bang_hanh_dong import BangCoHanhDong
from client.utils.bieu_tuong import lay_icon


class ManHinhLopCuaHocVien:
    """Xem danh sách lớp & Chi tiết lớp (dùng cho cả Phụ huynh & Học viên)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = AdminPhHvController(ket_noi)
        self._ds = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        for w in self._khung_cha.winfo_children():
            if getattr(w, "_la_khung_noi_lop", False):
                w.destroy()

        self._khung_noi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        self._khung_noi._la_khung_noi_lop = True
        self._khung_noi.pack(fill=tk.BOTH, expand=True)

        cc = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(cc, text="🔄 Làm mới danh sách lớp", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=14, pady=12,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        cau_hinh_cot = [
            {"ten": "Học viên", "weight": 2, "minsize": 130, "anchor": tk.W},
            {"ten": "Mã lớp", "weight": 1, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Tên lớp", "weight": 3, "minsize": 190, "anchor": tk.W},
            {"ten": "Môn", "weight": 1, "minsize": 65, "anchor": tk.CENTER},
            {"ten": "Khối", "weight": 1, "minsize": 80, "anchor": tk.CENTER},
            {"ten": "Gia sư phụ trách", "weight": 2, "minsize": 135, "anchor": tk.W},
            {"ten": "Khai giảng", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
        ]
        self.bang = BangCoHanhDong(
            card,
            cot_cau_hinh=cau_hinh_cot,
            on_chon_dong=lambda idx, item: self._khi_chon_dong(idx, item),
            on_bam_nut=lambda idx, _item: self._mo_chi_tiet_lop(idx),
            rong_thao_tac=225,
            cac_nut=[
                {
                    "text": "Chi tiết",
                    "icon": "search",
                    "mau_nen": "#EDE9FE",
                    "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda idx, _item: self._mo_chi_tiet_lop(idx),
                },
                {
                    "text": "Đánh giá GS",
                    "icon": "award",
                    "mau_nen": "#FEF3C7",
                    "mau_chu": "#B45309",
                    "hien_khi": lambda l: bool(l.get("ma_gia_su")),
                    "on_click": lambda _idx, item: self._mo_form_danh_gia(item),
                },
            ],
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(card_ct, text="Nhấp 'Xem chi tiết' ở cột Thao tác trong bảng để xem đầy đủ thông tin lớp học & gia sư.",
                                font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT)
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_lop_cua_hv()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        if not self.bang.winfo_exists():
            return
        self._ds = kq.get("du_lieu") or []
        self.bang.nap_du_lieu(
            self._ds,
            row_ids=[str(i) for i in range(len(self._ds))],
            values_fn=lambda l: (
                l["ho_ten_hoc_vien"], l["ma_lop"], l["ten_lop"], l["ma_mon"], l["ma_khoi"],
                l.get("ho_ten_gia_su") or "Đang xếp GS", l.get("ngay_khai_giang") or "-", l["trang_thai"]
            ),
        )
        if self._ds:
            self.bang.chon_dong(0)
        self.nhan_tt.config(text=f"✓ {len(self._ds)} lớp học", fg=GD.MAU_XANH_LA)

    def _khi_chon_dong(self, _idx: int, l: dict):
        self.nhan_ct.config(
            text=f"Lớp: {l['ten_lop']} ({l['ma_lop']}) | Học viên: {l['ho_ten_hoc_vien']}\n"
                 f"• Môn {l.get('ten_mon') or l['ma_mon']} - Khối {l.get('ten_khoi') or l['ma_khoi']} | "
                 f"Gia sư: {l.get('ho_ten_gia_su') or 'Chưa phân công'} | Ngày tham gia: {l.get('ngay_tham_gia') or '-'}",
            fg=GD.MAU_CHU_CHINH
        )

    def _mo_chi_tiet_lop(self, idx: int | None = None):
        if not self._ds:
            messagebox.showinfo("Chưa có dữ liệu", "Hiện chưa có lớp học nào để xem chi tiết.")
            return
        if idx is None:
            sel = self.bang.selection()
            idx = int(sel[0]) if sel else (0 if len(self._ds) == 1 else -1)
        if idx < 0 or idx >= len(self._ds):
            messagebox.showwarning("Chưa chọn lớp", "Vui lòng chọn 1 lớp học trong bảng trước khi xem chi tiết.")
            return
        l = self._ds[idx]

        self._khung_noi.destroy()
        self._khung_noi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        self._khung_noi._la_khung_noi_lop = True
        self._khung_noi.pack(fill=tk.BOTH, expand=True)

        # Thanh trên cùng ngay trong trang
        bar = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=12,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        bar.pack(fill=tk.X, pady=(0, 12))
        GD.tao_nut(bar, text="← Quay lại danh sách lớp", command=self._quay_lai_danh_sach,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        tk.Label(bar, text=f"Chi tiết lớp học — {l['ma_lop']}", font=(GD.FONT_CHINH, 11, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=14)
        tk.Label(bar, text=f"Trạng thái: {l.get('trang_thai') or '-'}", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_TIM_NHAT, padx=10, pady=4).pack(side=tk.RIGHT)
        if l.get("ma_gia_su"):
            GD.tao_nut(bar, text="⭐ Đánh giá Gia sư / Phản hồi", icon="award",
                       command=lambda: self._mo_form_danh_gia(l),
                       mau_nen="#FEF3C7", mau_chu="#B45309", font_size=9, padx=12, pady=6).pack(side=tk.RIGHT, padx=(0, 8))

        # Thẻ chi tiết 2 cột ngay trong trang
        card = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=28, pady=22,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)

        tk.Label(card, text=l["ten_lop"], font=(GD.FONT_CHINH, 16, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 4))
        tk.Label(card, text=f"Mã lớp: {l['ma_lop']}  •  Môn: {l.get('ten_mon') or l['ma_mon']}  •  Khối: {l.get('ten_khoi') or l['ma_khoi']}",
                 font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 16))
        tk.Frame(card, bg=GD.MAU_VIEN, height=1).pack(fill=tk.X, pady=(0, 16))

        luoi = tk.Frame(card, bg=GD.MAU_CARD)
        luoi.pack(fill=tk.X)
        luoi.grid_columnconfigure(0, weight=1, uniform="ct")
        luoi.grid_columnconfigure(1, weight=1, uniform="ct")

        c1 = tk.Frame(luoi, bg="#F8FAFC", padx=18, pady=16, highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        c1.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(c1, text="THÔNG TIN HỌC VIÊN & LỚP HỌC", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg="#F8FAFC").pack(anchor=tk.W, pady=(0, 10))
        si_so = f"{l.get('si_so_hien_tai', '-')} / {l.get('si_so_toi_da', '-')}"
        hoc_phi = f"{l['don_gia_buoi']:,.0f} VNĐ / buổi" if l.get("don_gia_buoi") else "-"
        for nhan, gt in [
            ("Học viên:", l.get("ho_ten_hoc_vien") or "-"),
            ("Mã học viên:", l.get("ma_hoc_vien") or "-"),
            ("Ngày tham gia:", l.get("ngay_tham_gia") or "-"),
            ("Trạng thái học:", l.get("trang_thai_hoc") or "-"),
            ("Sĩ số hiện tại:", si_so),
            ("Học phí niêm yết:", hoc_phi),
            ("Ngày khai giảng:", l.get("ngay_khai_giang") or "-"),
            ("Dự kiến kết thúc:", l.get("ngay_ket_thuc_du_kien") or "Chưa xác định"),
        ]:
            hang = tk.Frame(c1, bg="#F8FAFC", pady=3)
            hang.pack(fill=tk.X)
            tk.Label(hang, text=nhan, width=18, anchor=tk.W, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg="#F8FAFC").pack(side=tk.LEFT)
            tk.Label(hang, text=gt, anchor=tk.W, font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(side=tk.LEFT, fill=tk.X, expand=True)

        c2 = tk.Frame(luoi, bg="#F8FAFC", padx=18, pady=16, highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        c2.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        tk.Label(c2, text="GIA SƯ PHỤ TRÁCH & LỊCH HỌC CỐ ĐỊNH", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg="#F8FAFC").pack(anchor=tk.W, pady=(0, 10))
        for nhan, gt in [
            ("Gia sư phụ trách:", l.get("ho_ten_gia_su") or "Chưa phân công"),
            ("Trình độ:", l.get("trinh_do") or "-"),
            ("Số điện thoại GS:", l.get("sdt_gia_su") or "-"),
            ("Email GS:", l.get("email_gia_su") or "-"),
            ("Lịch học cố định:", l.get("lich_hoc_co_dinh") or "Xem chi tiết tại mục Thời khóa biểu"),
        ]:
            hang = tk.Frame(c2, bg="#F8FAFC", pady=4)
            hang.pack(fill=tk.X)
            tk.Label(hang, text=nhan, width=18, anchor=tk.NW, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg="#F8FAFC").pack(side=tk.LEFT)
            tk.Label(hang, text=gt, anchor=tk.W, justify=tk.LEFT, wraplength=340,
                     font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg="#F8FAFC").pack(side=tk.LEFT, fill=tk.X, expand=True)

    def _mo_form_danh_gia(self, lop: dict):
        if not lop or not lop.get("ma_gia_su"):
            messagebox.showinfo("Chưa có gia sư", "Lớp học này chưa được phân công gia sư để đánh giá.")
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Đánh giá Gia sư — {lop.get('ho_ten_gia_su') or lop['ma_gia_su']}")
        cs.geometry("460x440")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Lớp: {lop['ten_lop']} ({lop['ma_lop']})",
                 font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        tk.Label(khung, text=f"Gia sư phụ trách: {lop.get('ho_ten_gia_su')} ({lop['ma_gia_su']})",
                 font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(2, 12))

        tk.Label(khung, text="Loại phản hồi (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        ds_loai = [
            "danh_gia_sao - Đánh giá chất lượng giảng dạy",
            "gop_y_dich_vu - Góp ý dịch vụ trung tâm",
            "khieu_nai_chat_luong - Khiếu nại chất lượng",
        ]
        cb_loai = ttk.Combobox(khung, values=ds_loai, state="readonly")
        cb_loai.current(0)
        cb_loai.pack(fill=tk.X, pady=(4, 10))

        tk.Label(khung, text="Số sao đánh giá (1 - 5 sao) (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_sao = ttk.Combobox(khung, values=["5 - Rất hài lòng", "4 - Hài lòng", "3 - Bình thường", "2 - Chưa hài lòng", "1 - Không hài lòng"], state="readonly")
        cb_sao.current(0)
        cb_sao.pack(fill=tk.X, pady=(4, 10))

        tk.Label(khung, text="Nội dung nhận xét / góp ý (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        txt_nd = tk.Text(khung, height=5, font=(GD.FONT_CHINH, 10), relief=tk.SOLID, bd=1, padx=8, pady=6)
        txt_nd.pack(fill=tk.X, pady=(4, 12))

        def _gui():
            noi_dung = txt_nd.get("1.0", tk.END).strip()
            if not noi_dung:
                messagebox.showwarning("Thiếu nội dung", "Vui lòng nhập nội dung nhận xét hoặc góp ý.", parent=cs)
                return
            kq = self._controller.gui_phan_hoi({
                "ma_lop": lop["ma_lop"],
                "ma_gia_su": lop["ma_gia_su"],
                "loai_phan_hoi": cb_loai.get().split(" - ")[0],
                "so_sao": int(cb_sao.get().split(" - ")[0]),
                "noi_dung": noi_dung,
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Cảm ơn Quý phụ huynh / học viên", kq["thong_bao"], parent=cs)
                cs.destroy()
            else:
                messagebox.showerror("Không thể gửi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Gửi Đánh Giá", icon="send", command=_gui, pady=9).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 460)

    def _quay_lai_danh_sach(self):
        self._xay_dung_giao_dien()
        self.tai_du_lieu()


class ManHinhThoiKhoaBieu:
    """Xem Thời khóa biểu theo ngày/tuần & Chi tiết buổi học (Phụ huynh & Học viên P6)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = AdminPhHvController(ket_noi)
        self._ds = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=10,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 10))
        GD.tao_nut(cc, text="🔄 Làm mới Thời khóa biểu", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        self.bang_lich = BangLichTuan(
            self._khung_cha,
            tieu_de="Lịch học theo tuần",
            theo_ngay=True,
            on_chon_the=self._khi_chon_buoi,
        )
        self.bang_lich.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        card_ct = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(card_ct, text="Nhấp chọn 1 buổi học trên lịch tuần để xem nội dung bài dạy, lý do nghỉ/dạy bù & bài tập về nhà.",
                                font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT, wraplength=920)
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_thoi_khoa_bieu_hv()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        self._ds = kq.get("du_lieu") or []
        su_kien = []
        so_nghi = 0
        so_bu = 0
        so_cho = 0
        for b in self._ds:
            trang_thai = str(b.get("trang_thai") or "")
            la_bu = bool(b.get("la_buoi_day_bu"))
            la_nghi = "nghi" in trang_thai.lower() or trang_thai == "da_huy"
            cho_dx = bool(b.get("ly_do_de_xuat"))
            if la_bu:
                so_bu += 1
            if la_nghi:
                so_nghi += 1
            if cho_dx:
                so_cho += 1
            if str(b.get("trang_thai_lop") or "") in ("tam_dung", "ket_thuc"):
                mau = "xam"
                nhan = "[LỚP TẠM DỪNG] " if b.get("trang_thai_lop") == "tam_dung" else "[LỚP KẾT THÚC] "
            else:
                mau = "do" if la_nghi else ("vang" if (la_bu or cho_dx) else ("xanh_la" if trang_thai == "hoan_thanh" else "xanh_duong"))
                nhan = "[DẠY BÙ] " if la_bu else ("[NGHỈ] " if la_nghi else ("[GS XIN ĐỔI LỊCH] " if cho_dx else ""))
            gio = f"{b.get('gio_bat_dau') or ''} - {b.get('gio_ket_thuc') or ''}".strip(" -")
            dong_bo_sung = ""
            if b.get("ma_buoi_bu"):
                dong_bo_sung = f"\nBù: {b.get('ngay_buoi_bu')} ({b.get('ca_buoi_bu')})"
            elif la_bu and b.get("ma_buoi_goc_can_bu"):
                dong_bo_sung = f"\nBù buổi: {b.get('ngay_buoi_goc') or b.get('ma_buoi_goc_can_bu')}"
            elif cho_dx:
                dong_bo_sung = f"\nĐX bù: {b.get('ngay_bu_de_xuat')} ({b.get('ma_ca_de_xuat')})"
            su_kien.append({
                "tieu_de": f"{nhan}{b['ten_lop']} ({b['ma_mon']})",
                "phu_de": (
                    f"HV: {b['ho_ten_hoc_vien']}\n"
                    f"{b['ten_ca']} ({gio})\n"
                    f"Phòng: {b.get('ma_phong') or '-'} · TT: {trang_thai}\n"
                    f"GS: {b['ho_ten_gia_su']}{dong_bo_sung}"
                ),
                "ngay": str(b["ngay_hoc"]),
                "ma_ca": str(b.get("ma_ca") or ""),
                "gio_bat_dau": str(b.get("gio_bat_dau") or ""),
                "mau": mau,
                "nhom": "bu_nghi" if (la_bu or la_nghi or cho_dx) else "chinh",
                "du_lieu_goc": b,
            })
        self.bang_lich.nap_su_kien(su_kien, tu_nhay_den_tuan_co_lich=True)
        phu_tt = []
        if so_nghi:
            phu_tt.append(f"{so_nghi} buổi nghỉ")
        if so_bu:
            phu_tt.append(f"{so_bu} buổi bù")
        if so_cho:
            phu_tt.append(f"{so_cho} chờ duyệt bù")
        thong_tin_them = f" ({', '.join(phu_tt)})" if phu_tt else ""
        self.nhan_tt.config(text=f"✓ {len(self._ds)} buổi học{thong_tin_them}", fg=GD.MAU_XANH_LA)

    def _khi_chon_buoi(self, item: dict):
        b = item.get("du_lieu_goc") if isinstance(item, dict) and "du_lieu_goc" in item else (item or {})
        if not b:
            return
        dong = [
            f"📅 Buổi {b.get('ma_buoi_hoc')} · Ngày {b['ngay_hoc']} ({b['ten_ca']}, Phòng {b.get('ma_phong') or '-'}) — Lớp {b['ten_lop']} | Gia sư: {b['ho_ten_gia_su']} | Trạng thái: {b.get('trang_thai')}",
            f"• Nội dung bài dạy: {b.get('noi_dung_bai_day') or 'Chưa cập nhật'} | BTVN: {b.get('bai_tap_ve_nha') or '-'}",
            f"• Điểm danh: {b.get('co_mat') or 'Chưa điểm danh'} | Điểm KT: {b.get('diem_kiem_tra')}",
        ]
        if b.get("nhan_xet_chung"):
            dong.append(f"• Lý do / Ghi chú buổi học: {b['nhan_xet_chung']}")
        if b.get("ma_buoi_bu"):
            dong.append(f"• Lịch dạy bù thay thế: Buổi {b['ma_buoi_bu']} — Ngày {b.get('ngay_buoi_bu')} (Ca {b.get('ca_buoi_bu')}, Phòng {b.get('phong_buoi_bu') or '-'})")
        if b.get("la_buoi_day_bu") and b.get("ma_buoi_goc_can_bu"):
            dong.append(f"• Đây là buổi DẠY BÙ cho buổi gốc {b['ma_buoi_goc_can_bu']} (ngày {b.get('ngay_buoi_goc') or '-'}, ca {b.get('ca_buoi_goc') or '-'})")
        if b.get("ly_do_de_xuat"):
            dong.append(f"• Gia sư đang xin đổi lịch (chờ Đào tạo duyệt): {b['ly_do_de_xuat']} | Đề xuất bù: {b.get('ngay_bu_de_xuat')} ({b.get('ma_ca_de_xuat')})")
        self.nhan_ct.config(text="\n".join(dong), fg=GD.MAU_CHU_CHINH)


class ManHinhKetQuaHocTap:
    """Xem Kết quả học tập & Điểm danh có lọc theo Môn, Lớp, Học viên, Chuyên cần (P6.2)."""

    NHAN_CHUYEN_CAN = {
        "co_mat": "Có mặt",
        "den_muon": "Đến muộn",
        "vang_co_phep": "Vắng có phép",
        "vang_khong_phep": "Vắng không phép",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = AdminPhHvController(ket_noi)
        self._ds_goc: list[dict] = []
        self._la_hoc_vien = (PhienDangNhap.lay_the_hien().vai_tro == "hoc_vien")
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        # ── Hàng thẻ tổng hợp theo kết quả đang lọc ──
        hang_kpi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        hang_kpi.pack(fill=tk.X, pady=(0, 12))
        self.lbl_tong_buoi = self._tao_the_kpi(hang_kpi, "calendar", "Số buổi đã điểm danh", "0", GD.PASTEL_TIM, "#5B21B6", 12)
        self.lbl_chuyen_can = self._tao_the_kpi(hang_kpi, "check_circle", "Tỷ lệ chuyên cần", "0%", "#DCFCE7", "#15803D", 12)
        self.lbl_diem_tb = self._tao_the_kpi(hang_kpi, "award", "Điểm KT trung bình", "-", GD.PASTEL_XANH, "#0369A1", 0)

        # ── Thanh bộ lọc ──
        cc = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=10,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(cc, text="Môn:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 4))
        self.cb_mon = ttk.Combobox(cc, values=["Tất cả"], state="readonly", width=18)
        self.cb_mon.set("Tất cả")
        self.cb_mon.pack(side=tk.LEFT, padx=(0, 12))
        self.cb_mon.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_bo_loc())

        tk.Label(cc, text="Lớp:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 4))
        self.cb_lop = ttk.Combobox(cc, values=["Tất cả"], state="readonly", width=28 if self._la_hoc_vien else 22)
        self.cb_lop.set("Tất cả")
        self.cb_lop.pack(side=tk.LEFT, padx=(0, 12))
        self.cb_lop.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_bo_loc())

        self.cb_hv = None
        if not self._la_hoc_vien:
            tk.Label(cc, text="Học viên:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 4))
            self.cb_hv = ttk.Combobox(cc, values=["Tất cả"], state="readonly", width=17)
            self.cb_hv.set("Tất cả")
            self.cb_hv.pack(side=tk.LEFT, padx=(0, 12))
            self.cb_hv.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_bo_loc())

        tk.Label(cc, text="Chuyên cần:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 4))
        self.cb_cc = ttk.Combobox(cc, values=["Tất cả", "Có mặt", "Đến muộn", "Vắng có phép", "Vắng không phép"], state="readonly", width=15)
        self.cb_cc.set("Tất cả")
        self.cb_cc.pack(side=tk.LEFT, padx=(0, 12))
        self.cb_cc.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_bo_loc())

        GD.tao_nut(cc, text="Đặt lại", icon="close", command=self._dat_lai_bo_loc,
                   mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, font_size=9, padx=10, pady=5).pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(cc, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=5).pack(side=tk.LEFT)

        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        # ── Bảng kết quả ──
        card = tk.Frame(self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=14,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)
        if self._la_hoc_vien:
            cot = ("Ngày học", "Buổi", "Môn học", "Lớp học", "Chuyên cần", "Điểm KT", "Thái độ học tập", "Nhận xét")
            rong_cot = [95, 65, 125, 225, 110, 75, 200, 210]
        else:
            cot = ("Ngày học", "Buổi", "Môn học", "Lớp học", "Học viên", "Chuyên cần", "Điểm KT", "Thái độ học tập", "Nhận xét")
            rong_cot = [90, 55, 115, 185, 140, 110, 70, 175, 185]

        cuon = ttk.Scrollbar(card, orient=tk.VERTICAL)
        self.bang = ttk.Treeview(card, columns=cot, show="headings", yscrollcommand=cuon.set)
        GD.trang_tri_bang(self.bang)
        for c, w in zip(cot, rong_cot):
            self.bang.heading(c, text=c)
            self.bang.column(c, width=w, anchor=tk.W if w >= 170 else tk.CENTER)
        cuon.config(command=self.bang.yview)
        self.bang.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        cuon.pack(side=tk.RIGHT, fill=tk.Y)

    def _tao_the_kpi(self, cha, icon_name, td, gt, badge_bg, mau, padx_r):
        the = tk.Frame(cha, bg=GD.MAU_CARD, highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        the.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, padx_r))
        tk.Frame(the, bg=mau, width=4).pack(side=tk.LEFT, fill=tk.Y)
        noi_dung = tk.Frame(the, bg=GD.MAU_CARD, padx=16, pady=11)
        noi_dung.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        hang_tren = tk.Frame(noi_dung, bg=GD.MAU_CARD)
        hang_tren.pack(fill=tk.X)
        badge = tk.Frame(hang_tren, bg=badge_bg, padx=6, pady=6)
        badge.pack(side=tk.LEFT, padx=(0, 8))
        ico = lay_icon(icon_name, size=15, mau=mau)
        lbl_i = tk.Label(badge, image=ico, bg=badge_bg)
        lbl_i._icon_ref = ico
        lbl_i.pack()
        tk.Label(hang_tren, text=td, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
        lbl = tk.Label(noi_dung, text=gt, font=(GD.FONT_CHINH, 16, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD)
        lbl.pack(anchor=tk.W, pady=(4, 0))
        return lbl

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_ket_qua_hoc_tap_hv()
            self._khung_cha.after(0, lambda: self._hien_thi(kq))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq):
        if not self.bang.winfo_exists():
            return
        self._ds_goc = kq.get("du_lieu") or []

        mon_vals = ["Tất cả"] + sorted({
            f"{k.get('ma_mon') or ''} - {k.get('ten_mon') or k.get('ma_mon') or ''}".strip(" -")
            for k in self._ds_goc if k.get("ma_mon") or k.get("ten_mon")
        })
        lop_vals = ["Tất cả"] + sorted({f"{k.get('ma_lop', '')} - {k.get('ten_lop', '')}" for k in self._ds_goc if k.get("ten_lop")})
        hv_vals = ["Tất cả"] + sorted({k.get("ho_ten_hoc_vien", "") for k in self._ds_goc if k.get("ho_ten_hoc_vien")})

        cap_nhat_list = [(self.cb_mon, mon_vals), (self.cb_lop, lop_vals)]
        if self.cb_hv is not None:
            cap_nhat_list.append((self.cb_hv, hv_vals))

        for cb, vals in cap_nhat_list:
            cur = cb.get()
            cb["values"] = vals
            cb.set(cur if cur in vals else "Tất cả")

        self._ap_dung_bo_loc()

    def _dat_lai_bo_loc(self):
        self.cb_mon.set("Tất cả")
        self.cb_lop.set("Tất cả")
        if self.cb_hv is not None:
            self.cb_hv.set("Tất cả")
        self.cb_cc.set("Tất cả")
        self._ap_dung_bo_loc()

    def _ap_dung_bo_loc(self):
        loc_mon = self.cb_mon.get()
        loc_lop = self.cb_lop.get()
        loc_hv = self.cb_hv.get() if self.cb_hv is not None else "Tất cả"
        loc_cc = self.cb_cc.get()

        ds_loc = []
        for k in self._ds_goc:
            mon_str = f"{k.get('ma_mon') or ''} - {k.get('ten_mon') or k.get('ma_mon') or ''}".strip(" -")
            lop_str = f"{k.get('ma_lop', '')} - {k.get('ten_lop', '')}"
            cc_nhan = self.NHAN_CHUYEN_CAN.get(k.get("co_mat"), k.get("co_mat") or "-")

            if loc_mon != "Tất cả" and mon_str != loc_mon:
                continue
            if loc_lop != "Tất cả" and lop_str != loc_lop:
                continue
            if loc_hv != "Tất cả" and k.get("ho_ten_hoc_vien") != loc_hv:
                continue
            if loc_cc != "Tất cả" and cc_nhan != loc_cc:
                continue
            ds_loc.append(k)

        for i in self.bang.get_children():
            self.bang.delete(i)

        diem_list = []
        so_di_hoc = 0
        for idx, k in enumerate(ds_loc):
            cc_raw = k.get("co_mat") or ""
            cc_nhan = self.NHAN_CHUYEN_CAN.get(cc_raw, cc_raw or "-")
            if cc_raw in ("co_mat", "den_muon"):
                so_di_hoc += 1
            diem = k.get("diem_kiem_tra")
            if isinstance(diem, (int, float)):
                diem_list.append(float(diem))

            mon_hien_thi = k.get("ten_mon") or k.get("ma_mon") or "-"
            buoi_str = f"Buổi {k['so_thu_tu_buoi']}" if k.get("so_thu_tu_buoi") else "-"
            tag = "chan" if idx % 2 == 0 else "le"
            if self._la_hoc_vien:
                gia_tri = (
                    k["ngay_hoc"], buoi_str, mon_hien_thi, k["ten_lop"],
                    cc_nhan, diem, k.get("thai_do_hoc_tap") or "-", k.get("ghi_chu") or "-"
                )
            else:
                gia_tri = (
                    k["ngay_hoc"], buoi_str, mon_hien_thi, k["ten_lop"], k["ho_ten_hoc_vien"],
                    cc_nhan, diem, k.get("thai_do_hoc_tap") or "-", k.get("ghi_chu") or "-"
                )
            self.bang.insert("", tk.END, tags=(tag,), values=gia_tri)

        tong = len(ds_loc)
        ty_le = f"{(so_di_hoc / tong * 100):.0f}%" if tong else "0%"
        diem_tb = f"{(sum(diem_list) / len(diem_list)):.2f}" if diem_list else "-"
        self.lbl_tong_buoi.config(text=f"{tong} buổi")
        self.lbl_chuyen_can.config(text=ty_le)
        self.lbl_diem_tb.config(text=diem_tb)
        self.nhan_tt.config(text=f"✓ {tong}/{len(self._ds_goc)} buổi", fg=GD.MAU_XANH_LA)


class ManHinhHocPhiPhuHuynh:
    """Xem Khoản phải đóng, Công nợ & Lịch sử thanh toán (Phụ huynh P7)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi, muc: int | None = None):
        self._khung_cha = khung_cha
        self._controller = AdminPhHvController(ket_noi)
        self._muc = muc
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        hang_kpi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        hang_kpi.pack(fill=tk.X, pady=(0, 12))
        self.lbl_phai_dong = self._the(hang_kpi, "wallet", "Tổng học phí", "0đ", GD.PASTEL_TIM, "#5B21B6", 12)
        self.lbl_da_dong = self._the(hang_kpi, "check_circle", "Đã thanh toán", "0đ", "#DCFCE7", "#15803D", 12)
        self.lbl_con_no = self._the(hang_kpi, "bell", "Công nợ còn lại", "0đ", GD.PASTEL_HONG, "#BE185D", 0)

        nb = ttk.Notebook(self._khung_cha, style="AnTab.TNotebook" if self._muc is not None else "TNotebook")
        nb.pack(fill=tk.BOTH, expand=True)
        pad_x = 0 if self._muc is not None else 4
        pad_y = 0 if self._muc is not None else 8
        tab_hd = tk.Frame(nb, bg=GD.MAU_NEN, padx=pad_x, pady=pad_y)
        tab_pt = tk.Frame(nb, bg=GD.MAU_NEN, padx=pad_x, pady=pad_y)
        ico_hd = lay_icon("clipboard", size=15, mau=GD.MAU_TIM_CHINH)
        ico_pt = lay_icon("wallet", size=15, mau="#059669")
        nb._tab_icons = [ico_hd, ico_pt]
        nb.add(tab_hd, text=" Khoản phải đóng & Công nợ ", image=ico_hd, compound=tk.LEFT)
        nb.add(tab_pt, text=" Lịch sử thanh toán ", image=ico_pt, compound=tk.LEFT)
        if self._muc is not None:
            nb.select(self._muc)

        card1 = tk.Frame(tab_hd, bg=GD.MAU_CARD, padx=14, pady=12,
                         highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card1.pack(fill=tk.BOTH, expand=True)
        self.bang_hd = BangCoHanhDong(
            card1,
            cot_cau_hinh=[
                {"ten": "Mã HĐ", "weight": 1, "minsize": 85, "anchor": tk.CENTER},
                {"ten": "Học viên", "weight": 2, "minsize": 140, "anchor": tk.W},
                {"ten": "Tháng", "weight": 1, "minsize": 70, "anchor": tk.CENTER},
                {"ten": "Buổi", "weight": 1, "minsize": 55, "anchor": tk.CENTER},
                {"ten": "Tổng tiền", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
                {"ten": "Đã đóng", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
                {"ten": "Còn nợ", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
                {"ten": "Hạn đóng", "weight": 1, "minsize": 90, "anchor": tk.CENTER},
                {"ten": "Trạng thái", "weight": 1, "minsize": 110, "anchor": tk.CENTER},
            ],
            rong_thao_tac=135,
            cac_nut=[
                {
                    "text": "Xem / VietQR",
                    "icon": "wallet",
                    "mau_nen": "#EDE9FE",
                    "mau_chu": GD.MAU_TIM_CHINH,
                    "on_click": lambda _i, hd: self._mo_chi_tiet_vietqr(hd),
                },
            ],
        )
        self.bang_hd.pack(fill=tk.BOTH, expand=True)

        card2 = tk.Frame(tab_pt, bg=GD.MAU_CARD, padx=14, pady=12,
                         highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card2.pack(fill=tk.BOTH, expand=True)
        cot2 = ("Mã PT", "Mã HĐ", "Học viên", "Số tiền nộp", "Hình thức", "Mã GD Ngân hàng", "Ngày nộp")
        self.bang_pt = ttk.Treeview(card2, columns=cot2, show="headings")
        for c, w in zip(cot2, [95, 100, 160, 115, 135, 175, 130]):
            self.bang_pt.heading(c, text=c)
            self.bang_pt.column(c, width=w, anchor=tk.CENTER)
        self.bang_pt.pack(fill=tk.BOTH, expand=True)

    def _the(self, cha, icon_name, td, gt, badge_bg, mau, padx_r):
        the = tk.Frame(cha, bg=GD.MAU_CARD, highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        the.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, padx_r))
        tk.Frame(the, bg=mau, width=4).pack(side=tk.LEFT, fill=tk.Y)
        noi_dung = tk.Frame(the, bg=GD.MAU_CARD, padx=16, pady=12)
        noi_dung.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        hang_tren = tk.Frame(noi_dung, bg=GD.MAU_CARD)
        hang_tren.pack(fill=tk.X)
        badge = tk.Frame(hang_tren, bg=badge_bg, padx=6, pady=6)
        badge.pack(side=tk.LEFT, padx=(0, 8))
        ico = lay_icon(icon_name, size=16, mau=mau)
        lbl_i = tk.Label(badge, image=ico, bg=badge_bg)
        lbl_i._icon_ref = ico
        lbl_i.pack()
        tk.Label(hang_tren, text=td, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
        lbl = tk.Label(noi_dung, text=gt, font=(GD.FONT_CHINH, 17, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD)
        lbl.pack(anchor=tk.W, pady=(6, 0))
        return lbl

    def tai_du_lieu(self):
        def _tai():
            kq = self._controller.lay_hoc_phi_ph()
            self._khung_cha.after(0, lambda: self._hien_thi(kq.get("du_lieu") or {}))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, dl):
        ds_hd = dl.get("hoa_don", [])
        ds_pt = dl.get("phieu_thu", [])
        self.lbl_phai_dong.config(text=f"{sum(x['tong_tien_hoc_phi'] for x in ds_hd):,.0f}đ")
        self.lbl_da_dong.config(text=f"{sum(x['so_tien_da_dong'] for x in ds_hd):,.0f}đ")
        self.lbl_con_no.config(text=f"{sum(x['so_tien_con_no'] for x in ds_hd):,.0f}đ")

        nhan_hd = {
            "chua_dong": "Chưa đóng",
            "con_no": "Còn nợ",
            "da_thanh_toan": "Đã thanh toán",
            "da_dong_mot_phan": "Đóng một phần",
            "da_hoan_tat": "Đã hoàn tất",
        }
        nhan_ht = {
            "chuyen_khoan_vietqr": "Chuyển khoản VietQR",
            "tien_mat_tai_quay": "Tiền mặt tại quầy",
            "chuyen_khoan": "Chuyển khoản",
            "tien_mat": "Tiền mặt",
            "vietqr": "VietQR",
        }
        if self.bang_hd.winfo_exists():
            self.bang_hd.nap_du_lieu(
                ds_hd,
                row_ids=[hd["ma_hoa_don"] for hd in ds_hd],
                values_fn=lambda hd: (
                    hd["ma_hoa_don"], hd["ho_ten_hoc_vien"], hd["thang_nam"], hd["tong_so_buoi_hoc"],
                    f"{hd['tong_tien_hoc_phi']:,.0f}đ", f"{hd['so_tien_da_dong']:,.0f}đ",
                    f"{hd['so_tien_con_no']:,.0f}đ", hd.get("han_dong_tien") or "-",
                    nhan_hd.get(hd["trang_thai"], hd["trang_thai"]),
                ),
            )
        for i in self.bang_pt.get_children():
            self.bang_pt.delete(i)
        for pt in ds_pt:
            self.bang_pt.insert("", tk.END, values=(
                pt["ma_phieu_thu"], pt["ma_hoa_don"], pt["ho_ten_hoc_vien"],
                f"{pt['so_tien_thu']:,.0f}đ", nhan_ht.get(pt["hinh_thuc_nop"], pt["hinh_thuc_nop"]),
                pt.get("ma_giao_dich_ngan_hang") or "-", pt.get("ngay_thu") or ""
            ))

    def _mo_chi_tiet_vietqr(self, hd: dict):
        if not hd:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chi tiết Hóa đơn & Mã VietQR — {hd['ma_hoa_don']}")
        cs.geometry("460x420")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        nhan_hd = {
            "chua_dong": "Chưa đóng",
            "con_no": "Còn nợ",
            "da_thanh_toan": "Đã thanh toán",
            "da_dong_mot_phan": "Đóng một phần",
            "da_hoan_tat": "Đã hoàn tất",
        }
        tk.Label(khung, text=f"Hóa đơn học phí {hd['ma_hoa_don']}", font=(GD.FONT_CHINH, 13, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        for k, v in [
            ("Học viên:", hd.get("ho_ten_hoc_vien") or "-"),
            ("Kỳ học phí:", str(hd.get("thang_nam") or "-")),
            ("Số buổi tính phí:", f"{hd.get('tong_so_buoi_hoc', 0)} buổi"),
            ("Tổng tiền học phí:", f"{hd.get('tong_tien_hoc_phi', 0):,.0f} VNĐ"),
            ("Đã thanh toán:", f"{hd.get('so_tien_da_dong', 0):,.0f} VNĐ"),
            ("Còn phải đóng:", f"{hd.get('so_tien_con_no', 0):,.0f} VNĐ"),
            ("Hạn đóng tiền:", hd.get("han_dong_tien") or "-"),
            ("Trạng thái:", nhan_hd.get(hd.get("trang_thai"), hd.get("trang_thai") or "-")),
        ]:
            hang = tk.Frame(khung, bg=GD.MAU_CARD, pady=2)
            hang.pack(fill=tk.X)
            tk.Label(hang, text=k, width=18, anchor=tk.W, font=(GD.FONT_CHINH, 9, "bold"),
                     fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(hang, text=v, anchor=tk.W, font=(GD.FONT_CHINH, 10, "bold" if "Còn phải" in k else "normal"),
                     fg="#DC2626" if "Còn phải" in k and hd.get("so_tien_con_no", 0) > 0 else GD.MAU_CHU_CHINH,
                     bg=GD.MAU_CARD).pack(side=tk.LEFT, fill=tk.X, expand=True)

        hop_qr = tk.Frame(khung, bg="#F8FAFC", padx=12, pady=10, highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        hop_qr.pack(fill=tk.X, pady=(12, 12))
        tk.Label(hop_qr, text="Mã tham chiếu VietQR / Nội dung chuyển khoản:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg="#F8FAFC").pack(anchor=tk.W)
        o_qr = ttk.Entry(hop_qr)
        o_qr.insert(0, hd.get("ma_vietqr") or f"GSVT-{hd['ma_hoa_don']}")
        o_qr.configure(state="readonly")
        o_qr.pack(fill=tk.X, pady=(4, 2))
        tk.Label(hop_qr, text="Quý phụ huynh vui lòng ghi đúng mã này khi chuyển khoản để Kế toán đối soát nhanh.",
                 font=(GD.FONT_CHINH, 8), fg=GD.MAU_CHU_PHU, bg="#F8FAFC", wraplength=390, justify=tk.LEFT).pack(anchor=tk.W)

        GD.tao_nut(khung, text="Đóng", icon="close", command=cs.destroy, pady=8).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 460)

