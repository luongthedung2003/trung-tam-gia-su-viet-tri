# =============================================================================
# CLIENT VIEW: LỊCH HỌC & BUỔI HỌC - CLIENT/VIEWS/DAO_TAO/MAN_HINH_LICH_HOC.PY
# Đủ 8 thao tác lá (P6):
#   - Tab Lịch học cố định: Xem, Lập lịch, Kiểm tra xung đột, Điều chỉnh lịch
#   - Tab Buổi học: Xem DS, Xem chi tiết, Tạo buổi, Xác nhận buổi, Xử lý nghỉ/dạy bù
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
from client.utils.bieu_tuong import lay_icon


class ManHinhLichHoc:
    """Màn hình Lịch học & Buổi học của Phòng Đào Tạo (Light Theme)."""

    THU_TRONG_TUAN = [
        ("thu_2", "Thứ 2"), ("thu_3", "Thứ 3"), ("thu_4", "Thứ 4"),
        ("thu_5", "Thứ 5"), ("thu_6", "Thứ 6"), ("thu_7", "Thứ 7"),
        ("chu_nhat", "Chủ Nhật")
    ]
    NHAN_TRANG_THAI_DX = {
        "cho_duyet": "Chờ duyệt",
        "da_duyet": "Đã duyệt & Bù",
        "tu_choi": "Từ chối",
        "da_huy": "GS đã hủy",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi, muc: int | None = None):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._muc = muc
        self._ds_lop = []
        self._ds_ca = []
        self._ds_phong = []
        self._ds_lich = []
        self._ds_buoi = []
        self._ds_de_xuat = []
        self._ma_lich_chon = None
        self._ma_buoi_chon = None
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        nb = ttk.Notebook(self._khung_cha, style="AnTab.TNotebook" if self._muc is not None else "TNotebook")
        nb.pack(fill=tk.BOTH, expand=True)

        pad_x = 0 if self._muc is not None else 4
        pad_y = 0 if self._muc is not None else 8
        tab_lich = tk.Frame(nb, bg=GD.MAU_NEN, padx=pad_x, pady=pad_y)
        tab_buoi = tk.Frame(nb, bg=GD.MAU_NEN, padx=pad_x, pady=pad_y)
        tab_dx = tk.Frame(nb, bg=GD.MAU_NEN, padx=pad_x, pady=pad_y)
        ico_t1 = lay_icon("calendar", size=15, mau=GD.MAU_TIM_CHINH)
        ico_t2 = lay_icon("book", size=15, mau="#0284C7")
        ico_t3 = lay_icon("repeat", size=15, mau="#B45309")
        nb._tab_icons = [ico_t1, ico_t2, ico_t3]
        nb.add(tab_lich, text=" Lịch học cố định & Phòng học ", image=ico_t1, compound=tk.LEFT)
        nb.add(tab_buoi, text=" Danh sách Buổi học & Nghỉ / Dạy bù ", image=ico_t2, compound=tk.LEFT)
        nb.add(tab_dx, text=" Yêu cầu báo bận & Đề xuất dạy bù ", image=ico_t3, compound=tk.LEFT)
        if self._muc is not None:
            nb.select(self._muc)
        self._tab_de_xuat = tab_dx

        # ═══════════════════════════════════════════════════════
        # TAB 1: LỊCH HỌC CỐ ĐỊNH
        # ═══════════════════════════════════════════════════════
        cc1 = tk.Frame(tab_lich, bg=GD.MAU_CARD, padx=16, pady=12,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc1.pack(fill=tk.X, pady=(0, 12))

        GD.tao_nut(cc1, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(cc1, text="➕ Lập lịch học", command=lambda: self._mo_form_lich(None),
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(cc1, text="✏️ Điều chỉnh lịch", command=self._sua_lich,
                   mau_nen="#E0E7FF", mau_chu="#4338CA", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(cc1, text="🗑 Xóa lịch", command=self._xoa_lich,
                   mau_nen="#FEE2E2", mau_chu="#DC2626", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)

        self.nhan_tt1 = tk.Label(cc1, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt1.pack(side=tk.RIGHT)

        self.luoi_lich = BangLichTuan(
            tab_lich,
            tieu_de="Lịch học cố định theo tuần",
            theo_ngay=False,
            on_chon_the=self._khi_chon_lich,
        )
        self.luoi_lich.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        card_ct1 = tk.Frame(tab_lich, bg=GD.MAU_CARD, padx=16, pady=10,
                            highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct1.pack(fill=tk.X)
        self.nhan_ct_lich = tk.Label(
            card_ct1, text="Nhấp chọn 1 ô lịch cố định trên bảng để điều chỉnh hoặc xóa.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT
        )
        self.nhan_ct_lich.pack(anchor=tk.W)

        # ═══════════════════════════════════════════════════════
        # TAB 2: BUỔI HỌC & NGHỈ / DẠY BÙ
        # ═══════════════════════════════════════════════════════
        cc2 = tk.Frame(tab_buoi, bg=GD.MAU_CARD, padx=16, pady=12,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc2.pack(fill=tk.X, pady=(0, 12))

        GD.tao_nut(cc2, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(cc2, text="➕ Tạo buổi học", command=self._mo_form_tao_buoi,
                   mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(cc2, text="✨ Sinh buổi từ lịch", command=self._mo_form_sinh_buoi,
                   mau_nen="#DBEAFE", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(cc2, text="✅ Xác nhận buổi học", command=self._xac_nhan_buoi,
                   mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)
        GD.tao_nut(cc2, text="🔁 Xử lý nghỉ / dạy bù", command=self._mo_form_nghi_bu,
                   mau_nen="#FEF3C7", mau_chu="#B45309", font_size=9, padx=10, pady=6).pack(side=tk.LEFT, padx=3)

        self.nhan_tt2 = tk.Label(cc2, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt2.pack(side=tk.RIGHT)

        self.luoi_buoi = BangLichTuan(
            tab_buoi,
            tieu_de="Lịch buổi học & Nghỉ / Dạy bù theo tuần",
            theo_ngay=True,
            on_chon_the=self._khi_chon_buoi,
        )
        self.luoi_buoi.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        card_ct = tk.Frame(tab_buoi, bg=GD.MAU_CARD, padx=16, pady=10,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct_buoi = tk.Label(
            card_ct, text="Nhấp chọn 1 buổi học trên lịch tuần để xem chi tiết, xác nhận hoặc xử lý nghỉ / dạy bù.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT, wraplength=920
        )
        self.nhan_ct_buoi.pack(anchor=tk.W)

        # ═══════════════════════════════════════════════════════
        # TAB 3: DUYỆT BÁO BẬN & ĐỀ XUẤT DẠY BÙ CỦA GIA SƯ
        # ═══════════════════════════════════════════════════════
        cc3 = tk.Frame(self._tab_de_xuat, bg=GD.MAU_CARD, padx=16, pady=12,
                       highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc3.pack(fill=tk.X, pady=(0, 10))
        tk.Label(cc3, text="Trạng thái duyệt:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc_dx = ttk.Combobox(
            cc3, values=["Tất cả", "cho_duyet", "da_duyet", "tu_choi", "da_huy"],
            state="readonly", width=15
        )
        self.cb_loc_dx.set("Tất cả")
        self.cb_loc_dx.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_loc_dx.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc_dx())
        GD.tao_nut(cc3, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt3 = tk.Label(cc3, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD)
        self.nhan_tt3.pack(side=tk.RIGHT)

        card_dx = tk.Frame(self._tab_de_xuat, bg=GD.MAU_CARD, padx=14, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_dx.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        cot_dx = [
            {"ten": "Mã ĐX", "weight": 0, "minsize": 52, "anchor": tk.CENTER},
            {"ten": "Gia sư", "weight": 2, "minsize": 95, "anchor": tk.W},
            {"ten": "Buổi", "weight": 0, "minsize": 54, "anchor": tk.CENTER},
            {"ten": "Lớp học", "weight": 2, "minsize": 105, "anchor": tk.W},
            {"ten": "Ngày / Ca gốc", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            {"ten": "Lý do báo bận", "weight": 2, "minsize": 110, "anchor": tk.W},
            {"ten": "Đề xuất bù", "weight": 1, "minsize": 100, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 0, "minsize": 80, "anchor": tk.CENTER},
        ]
        self.bang_de_xuat = BangCoHanhDong(
            card_dx,
            cot_cau_hinh=cot_dx,
            cac_nut=[
                {"text": "Xem", "icon": "search", "padx": 5, "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                 "on_click": lambda _i, dx: self._khi_chon_dx(dx)},
                {"text": "Duyệt & Bù", "icon": "check", "padx": 5, "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
                 "hien_khi": lambda dx: dx.get("trang_thai_duyet") == "cho_duyet",
                 "on_click": lambda _i, dx: self._mo_form_duyet_dx(dx)},
                {"text": "Từ chối", "icon": "x", "padx": 5, "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
                 "hien_khi": lambda dx: dx.get("trang_thai_duyet") == "cho_duyet",
                 "on_click": lambda _i, dx: self._mo_form_tu_choi_dx(dx)},
            ],
            on_chon_dong=lambda _i, dx: self._khi_chon_dx(dx),
            on_bam_nut=lambda _i, dx: self._mo_form_duyet_dx(dx),
            rong_thao_tac=245,
        )
        self.bang_de_xuat.pack(fill=tk.BOTH, expand=True)

        card_ct3 = tk.Frame(self._tab_de_xuat, bg=GD.MAU_CARD, padx=16, pady=10,
                            highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct3.pack(fill=tk.X)
        self.nhan_ct_dx = tk.Label(
            card_ct3, text="Chọn 'Chi tiết', 'Duyệt & Bù' hoặc 'Từ chối' trực tiếp trên từng hàng yêu cầu của Gia sư.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT, wraplength=920
        )
        self.nhan_ct_dx.pack(anchor=tk.W)

    def tai_du_lieu(self):
        def _tai():
            kq_lich = self._controller.lay_lich_lop_hoc()
            kq_bh = self._controller.lay_danh_sach_buoi_hoc()
            kq_lop = self._controller.lay_danh_sach_lop()
            kq_ca = self._controller.lay_danh_sach_ca_hoc()
            kq_phong = self._controller.lay_danh_sach_phong()
            kq_dx = self._controller.lay_de_xuat_nghi_bu()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat(kq_lich, kq_bh, kq_lop, kq_ca, kq_phong, kq_dx))
            except (tk.TclError, RuntimeError):
                pass
        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq_lich, kq_bh, kq_lop, kq_ca, kq_phong, kq_dx=None):
        if not self._khung_cha.winfo_exists():
            return
        self._ds_lop = kq_lop.get("du_lieu") or []
        self._ds_ca = kq_ca.get("du_lieu") or []
        self._ds_phong = kq_phong.get("du_lieu") or []
        self._ds_lich = kq_lich.get("du_lieu") or []
        self._ds_buoi = kq_bh.get("du_lieu") or []
        self._ds_de_xuat = (kq_dx or {}).get("du_lieu") or []
        self._ma_lich_chon = None
        self._ma_buoi_chon = None

        su_kien_lich = []
        for l in self._ds_lich:
            tt_lop = str(l.get("trang_thai_lop") or "")
            nhan_l = "[TẠM DỪNG] " if tt_lop == "tam_dung" else ("[KẾT THÚC] " if tt_lop == "ket_thuc" else "")
            su_kien_lich.append({
                "tieu_de": f"{nhan_l}{l['ten_lop']} ({l['ma_lop']})",
                "phu_de": f"#{l['ma_lich_lop']} · {l['ma_ca']} - {l['ten_ca']}\nPhòng: {l['ma_phong']} - {l['ten_phong']}",
                "thu_trong_tuan": l["thu_trong_tuan"],
                "ma_ca": l["ma_ca"],
                "mau": "xam" if tt_lop in ("tam_dung", "ket_thuc") else "xanh_duong",
                "nhom": "chinh",
                "du_lieu_goc": l,
            })
        self.luoi_lich.nap_su_kien(su_kien_lich, tu_nhay_den_tuan_co_lich=False)

        su_kien_buoi = []
        for bh in self._ds_buoi:
            trang_thai = str(bh.get("trang_thai") or "")
            tt_lop = str(bh.get("trang_thai_lop") or "")
            la_bu = bool(bh.get("la_buoi_day_bu"))
            la_nghi = "nghi" in trang_thai.lower()
            co_dx = bool(bh.get("ma_de_xuat_cho"))
            if tt_lop in ("tam_dung", "ket_thuc") and trang_thai != "hoan_thanh":
                mau = "xam"
                nhan = "[LỚP TẠM DỪNG] " if tt_lop == "tam_dung" else "[LỚP KẾT THÚC] "
            else:
                mau = "do" if la_nghi else ("vang" if (la_bu or co_dx) else ("xanh_la" if trang_thai == "hoan_thanh" else "xanh_duong"))
                nhan = "[DẠY BÙ] " if la_bu else ("[NGHỈ] " if la_nghi else ("[CHỜ BÙ] " if co_dx else ""))
            su_kien_buoi.append({
                "tieu_de": f"{nhan}{bh['ten_lop']} (#{bh['ma_buoi_hoc']})",
                "phu_de": (
                    f"{bh['ma_lop']} · Buổi {bh['so_thu_tu_buoi']}\n"
                    f"GS: {bh['ho_ten_gia_su']}\n"
                    f"Ca: {bh['ma_ca']} · Phòng: {bh.get('ma_phong') or '-'}\n"
                    f"TT: {trang_thai}"
                ),
                "ngay": str(bh["ngay_hoc"]),
                "ma_ca": str(bh.get("ma_ca") or ""),
                "gio_bat_dau": "",
                "mau": mau,
                "nhom": "bu_nghi" if (la_bu or la_nghi or co_dx) else "chinh",
                "du_lieu_goc": bh,
            })
        self.luoi_buoi.nap_su_kien(su_kien_buoi, tu_nhay_den_tuan_co_lich=True)

        self.nhan_tt1.config(text=f"✓ {len(self._ds_lich)} lịch cố định", fg=GD.MAU_XANH_LA)
        self.nhan_tt2.config(text=f"✓ {len(self._ds_buoi)} buổi học", fg=GD.MAU_XANH_LA)
        self._ap_dung_loc_dx()

    def _khi_chon_lich(self, item: dict):
        l = item.get("du_lieu_goc") if isinstance(item, dict) and "du_lieu_goc" in item else (item or {})
        if not l:
            return
        self._ma_lich_chon = l["ma_lich_lop"]
        ten_thu = dict(self.THU_TRONG_TUAN).get(l["thu_trong_tuan"], l["thu_trong_tuan"])
        self.nhan_ct_lich.config(
            text=f"📅 Lịch cố định #{l['ma_lich_lop']} — Lớp {l['ten_lop']} ({l['ma_lop']}) | {ten_thu} · {l['ma_ca']} ({l['ten_ca']}) · Phòng {l['ma_phong']}",
            fg=GD.MAU_CHU_CHINH
        )

    def _khi_chon_buoi(self, item: dict):
        bh = item.get("du_lieu_goc") if isinstance(item, dict) and "du_lieu_goc" in item else (item or {})
        if not bh:
            return
        self._ma_buoi_chon = bh["ma_buoi_hoc"]
        dong = [
            f"📖 Buổi {bh['ma_buoi_hoc']} ({bh['ten_lop']}) | Ngày {bh['ngay_hoc']} - Ca {bh['ma_ca']} - Phòng {bh.get('ma_phong') or '-'} | TT: {bh['trang_thai']}",
            f"• Nội dung bài dạy: {bh.get('noi_dung_bai_day') or 'Chưa ghi'}",
        ]
        if bh.get("nhan_xet_chung"):
            dong.append(f"• Lý do / Ghi chú: {bh['nhan_xet_chung']}")
        if bh.get("ma_buoi_bu"):
            dong.append(f"• Đã xếp buổi dạy bù: #{bh['ma_buoi_bu']} ({bh.get('ngay_buoi_bu')}, ca {bh.get('ca_buoi_bu')}, phòng {bh.get('phong_buoi_bu') or '-'})")
        if bh.get("la_buoi_day_bu") and bh.get("ma_buoi_goc_can_bu"):
            dong.append(f"• Buổi DẠY BÙ cho buổi gốc #{bh['ma_buoi_goc_can_bu']} ({bh.get('ngay_buoi_goc') or '-'})")
        if bh.get("ma_de_xuat_cho"):
            dong.append(f"• Có đề xuất ĐX#{bh['ma_de_xuat_cho']} đang chờ duyệt (Lý do: {bh.get('ly_do_cho') or '-'})")
        self.nhan_ct_buoi.config(text="\n".join(dong), fg=GD.MAU_CHU_CHINH)

    def _sua_lich(self):
        if self._ma_lich_chon is None:
            messagebox.showwarning("Chưa chọn", "Vui lòng nhấp chọn 1 ô lịch cố định trên bảng.")
            return
        lich = next((x for x in self._ds_lich if x["ma_lich_lop"] == self._ma_lich_chon), None)
        if lich:
            self._mo_form_lich(lich)

    def _xoa_lich(self):
        if self._ma_lich_chon is None:
            messagebox.showwarning("Chưa chọn", "Vui lòng nhấp chọn 1 ô lịch cần xóa.")
            return
        if messagebox.askyesno("Xác nhận", f"Xóa lịch học cố định #{self._ma_lich_chon}?"):
            kq = self._controller.xoa_lich_lop(int(self._ma_lich_chon))
            if kq["thanh_cong"]:
                self.tai_du_lieu()

    def _mo_form_lich(self, lich_sua: dict | None):
        ds_lop_hd = [l for l in self._ds_lop if l.get("trang_thai") != "ket_thuc"]
        if not lich_sua and not ds_lop_hd:
            messagebox.showwarning("Chưa có lớp", "Không có lớp nào đang chờ mở / đang học để lập lịch cố định.")
            return

        cs = tk.Toplevel(self._khung_cha)
        cs.title("Điều chỉnh lịch học" if lich_sua else "Lập lịch học cố định (Chọn nhiều thứ/tuần)")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Lớp học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_lop = ttk.Combobox(
            khung,
            values=[f"{l['ma_lop']} - {l['ten_lop']}" for l in (self._ds_lop if lich_sua else ds_lop_hd)],
            state="readonly",
        )
        if lich_sua:
            cb_lop.set(f"{lich_sua['ma_lop']} - {lich_sua['ten_lop']}")
            cb_lop.config(state="disabled")
        elif ds_lop_hd:
            cb_lop.current(0)
        cb_lop.pack(fill=tk.X, pady=(2, 4))

        nhan_lop_info = tk.Label(khung, text="", font=(GD.FONT_CHINH, 8), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD)
        nhan_lop_info.pack(anchor=tk.W, pady=(0, 8))

        def _cap_nhat_info_lop(_e=None):
            if not cb_lop.get():
                return
            ma_l = cb_lop.get().split(" - ")[0]
            lop = next((x for x in self._ds_lop if x["ma_lop"] == ma_l), None)
            if lop:
                kg = lop.get("ngay_khai_giang") or "Chưa đặt"
                kt = lop.get("ngay_ket_thuc_du_kien") or "Tự tính khi sinh buổi"
                sb = int(lop.get("tong_so_buoi_du_kien") or 24)
                nhan_lop_info.config(text=f"Kế hoạch lớp: {sb} buổi · Khai giảng: {kg} · Kết thúc DK: {kt}")

        cb_lop.bind("<<ComboboxSelected>>", _cap_nhat_info_lop)
        _cap_nhat_info_lop()

        cb_thu = None
        bien_thu: dict[str, tk.BooleanVar] = {}
        if lich_sua:
            tk.Label(khung, text="Thứ trong tuần (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
            ds_thu_vals = [f"{ma} - {ten}" for ma, ten in self.THU_TRONG_TUAN]
            cb_thu = ttk.Combobox(khung, values=ds_thu_vals, state="readonly")
            idx_t = next((i for i, (ma, _) in enumerate(self.THU_TRONG_TUAN) if ma == lich_sua.get("thu_trong_tuan")), 0)
            cb_thu.current(idx_t)
            cb_thu.pack(fill=tk.X, pady=(2, 8))
        else:
            tk.Label(khung, text="Chọn các thứ học trong tuần (*) — Có thể tick nhiều buổi cùng lúc",
                     font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
            khung_thu = tk.Frame(khung, bg="#F8FAFC", padx=8, pady=6, highlightbackground=GD.MAU_VIEN, highlightthickness=1)
            khung_thu.pack(fill=tk.X, pady=(4, 10))
            for idx, (ma_t, ten_t) in enumerate(self.THU_TRONG_TUAN):
                v = tk.BooleanVar(value=False)
                bien_thu[ma_t] = v
                chk = tk.Checkbutton(
                    khung_thu, text=ten_t, variable=v, bg="#F8FAFC",
                    activebackground="#F8FAFC", font=(GD.FONT_CHINH, 9), anchor=tk.W,
                )
                chk.grid(row=idx // 4, column=idx % 4, sticky=tk.W, padx=(4, 10), pady=2)

        tk.Label(khung, text="Ca học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_ca = ttk.Combobox(khung, values=[f"{c['ma_ca']} - {c['ten_ca']}" for c in self._ds_ca], state="readonly")
        if self._ds_ca:
            idx_c = next((i for i, c in enumerate(self._ds_ca) if lich_sua and c["ma_ca"] == lich_sua.get("ma_ca")), 0)
            cb_ca.current(idx_c)
        cb_ca.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Phòng học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_phong = ttk.Combobox(khung, values=[f"{p['ma_phong']} - {p['ten_phong']}" for p in self._ds_phong], state="readonly")
        if self._ds_phong:
            idx_p = next((i for i, p in enumerate(self._ds_phong) if lich_sua and p["ma_phong"] == lich_sua.get("ma_phong")), 0)
            cb_phong.current(idx_p)
        cb_phong.pack(fill=tk.X, pady=(2, 16))

        def _luu():
            if not cb_ca.get() or not cb_phong.get() or (not lich_sua and not cb_lop.get()):
                messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn đầy đủ Lớp, Ca học và Phòng học.", parent=cs)
                return
            if lich_sua:
                if not cb_thu.get():
                    messagebox.showwarning("Thiếu thông tin", "Vui lòng chọn Thứ trong tuần.", parent=cs)
                    return
                dl = {
                    "ma_lich_lop": lich_sua["ma_lich_lop"],
                    "thu_trong_tuan": cb_thu.get().split(" - ")[0],
                    "ma_ca": cb_ca.get().split(" - ")[0],
                    "ma_phong": cb_phong.get().split(" - ")[0],
                }
                kq = self._controller.dieu_chinh_lich_lop(dl)
            else:
                ds_thu_chon = [ma_t for ma_t, _ in self.THU_TRONG_TUAN if bien_thu[ma_t].get()]
                if not ds_thu_chon:
                    messagebox.showwarning("Chưa chọn thứ", "Vui lòng tick ít nhất 1 thứ trong tuần!", parent=cs)
                    return
                dl = {
                    "ma_lop": cb_lop.get().split(" - ")[0],
                    "ds_thu": ds_thu_chon,
                    "ma_ca": cb_ca.get().split(" - ")[0],
                    "ma_phong": cb_phong.get().split(" - ")[0],
                }
                kq = self._controller.xep_lich_lop(dl)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Xung đột lịch / Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Lưu & Kiểm Tra Xung Đột", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 500)

    def _mo_form_sinh_buoi(self):
        from datetime import date, timedelta
        ds_lop = [l for l in (self._controller.lay_danh_sach_lop().get("du_lieu") or []) if l.get("trang_thai") in ("cho_mo_lop", "dang_hoc")]
        if not ds_lop:
            messagebox.showwarning("Chưa có lớp hoạt động", "Không có lớp học nào ở trạng thái Chờ mở / Đang học để sinh buổi.")
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title("Sinh buổi học tự động cho cả khóa từ Lịch cố định")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Chọn lớp học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_lop = ttk.Combobox(khung, values=[f"{l['ma_lop']} - {l['ten_lop']}" for l in ds_lop], state="readonly")
        cb_lop.current(0)
        cb_lop.pack(fill=tk.X, pady=(4, 6))

        nhan_ke_hoach = tk.Label(khung, text="", font=(GD.FONT_CHINH, 8), fg=GD.MAU_TIM_CHINH, bg="#F5F3FF",
                                 padx=8, pady=6, justify=tk.LEFT, wraplength=440)
        nhan_ke_hoach.pack(fill=tk.X, pady=(0, 10))

        che_do = tk.StringVar(value="theo_buoi")
        khung_cd = tk.Frame(khung, bg=GD.MAU_CARD)
        khung_cd.pack(fill=tk.X, pady=(0, 8))
        tk.Radiobutton(
            khung_cd, text="Tự rải đủ số buổi khóa học (tự tính ngày kết thúc)",
            variable=che_do, value="theo_buoi", bg=GD.MAU_CARD, activebackground=GD.MAU_CARD,
            font=(GD.FONT_CHINH, 9, "bold"),
        ).pack(anchor=tk.W)
        tk.Radiobutton(
            khung_cd, text="Sinh theo khoảng Từ ngày → Đến ngày (tối đa 365 ngày)",
            variable=che_do, value="theo_ngay", bg=GD.MAU_CARD, activebackground=GD.MAU_CARD,
            font=(GD.FONT_CHINH, 9),
        ).pack(anchor=tk.W)

        tk.Label(khung, text="Từ ngày / Ngày bắt đầu (YYYY-MM-DD) (*)", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_tu = ttk.Entry(khung)
        o_tu.pack(fill=tk.X, pady=(4, 8))

        nhan_sb = tk.Label(khung, text="Số buổi cần sinh thêm (*)", font=(GD.FONT_CHINH, 9, "bold"),
                           fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD)
        o_sb = ttk.Entry(khung)

        nhan_den = tk.Label(khung, text="Đến ngày (YYYY-MM-DD) (*)", font=(GD.FONT_CHINH, 9, "bold"),
                            fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD)
        o_den = ttk.Entry(khung)

        nut_sinh = GD.tao_nut(khung, text="Sinh Hàng Loạt Buổi Học", icon="calendar", command=lambda: _sinh(), pady=10)

        def _cap_nhat_che_do(*_a):
            nhan_sb.pack_forget()
            o_sb.pack_forget()
            nhan_den.pack_forget()
            o_den.pack_forget()
            nut_sinh.pack_forget()
            if che_do.get() == "theo_buoi":
                nhan_sb.pack(anchor=tk.W)
                o_sb.pack(fill=tk.X, pady=(4, 14))
            else:
                nhan_den.pack(anchor=tk.W)
                o_den.pack(fill=tk.X, pady=(4, 14))
            nut_sinh.pack(fill=tk.X)

        che_do.trace_add("write", _cap_nhat_che_do)

        def _dien_theo_lop(_e=None):
            idx = cb_lop.current()
            if idx < 0 or idx >= len(ds_lop):
                return
            lop = ds_lop[idx]
            ma_l = lop["ma_lop"]
            tong_b = int(lop.get("tong_so_buoi_du_kien") or 24)
            da_co = sum(1 for b in self._ds_buoi if b.get("ma_lop") == ma_l and b.get("trang_thai") != "da_huy")
            can_them = max(1, tong_b - da_co)
            kg = lop.get("ngay_khai_giang") or date.today().isoformat()
            kt = lop.get("ngay_ket_thuc_du_kien") or (date.fromisoformat(kg) + timedelta(days=84)).isoformat()
            so_lich = sum(1 for x in self._ds_lich if x.get("ma_lop") == ma_l)

            nhan_ke_hoach.config(
                text=f"Khai giảng: {kg}  |  Kết thúc DK: {lop.get('ngay_ket_thuc_du_kien') or 'Tự tính'}\n"
                     f"Định mức khóa: {tong_b} buổi · Đã có trên lịch: {da_co} buổi · Lịch cố định: {so_lich} ca/tuần"
            )
            o_tu.delete(0, tk.END)
            o_tu.insert(0, kg)
            o_sb.delete(0, tk.END)
            o_sb.insert(0, str(can_them))
            o_den.delete(0, tk.END)
            o_den.insert(0, kt)

        cb_lop.bind("<<ComboboxSelected>>", _dien_theo_lop)
        _dien_theo_lop()
        _cap_nhat_che_do()

        def _sinh():
            ma_lop = cb_lop.get().split(" - ")[0]
            tu_ngay = o_tu.get().strip()
            if che_do.get() == "theo_buoi":
                try:
                    so_buoi = int(o_sb.get().strip())
                    if so_buoi <= 0:
                        raise ValueError
                except ValueError:
                    messagebox.showwarning("Sai số buổi", "Số buổi cần sinh phải là số nguyên lớn hơn 0!", parent=cs)
                    return
                kq = self._controller.sinh_buoi_hoc_tu_lich(ma_lop, tu_ngay=tu_ngay, so_buoi_can_tao=so_buoi)
            else:
                den_ngay = o_den.get().strip()
                kq = self._controller.sinh_buoi_hoc_tu_lich(ma_lop, tu_ngay=tu_ngay, den_ngay=den_ngay)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Không thể sinh buổi", kq["thong_bao"], parent=cs)

        GD.can_giua_cua_so(cs, 500)

    def _xac_nhan_buoi(self):
        if not self._ma_buoi_chon:
            messagebox.showwarning("Chưa chọn", "Vui lòng nhấp chọn 1 buổi học trên lịch tuần cần xác nhận.")
            return
        kq = self._controller.xac_nhan_buoi_hoc(self._ma_buoi_chon, "hoan_thanh")
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])

    def _mo_form_nghi_bu(self):
        if not self._ma_buoi_chon:
            messagebox.showwarning("Chưa chọn", "Vui lòng nhấp chọn 1 buổi học gốc trên lịch tuần cần báo nghỉ & xếp dạy bù.")
            return
        ma_buoi = self._ma_buoi_chon
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Xử lý Nghỉ & Dạy bù — {ma_buoi}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Buổi gốc: {ma_buoi} (sẽ chuyển sang nghỉ có phép)", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        tk.Label(khung, text="Lý do nghỉ (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ly_do = ttk.Entry(khung)
        o_ly_do.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Ngày dạy bù (YYYY-MM-DD) (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ngay = ttk.Entry(khung)
        o_ngay.insert(0, "2026-12-07")
        o_ngay.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Ca dạy bù (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_ca = ttk.Combobox(khung, values=[c["ma_ca"] for c in self._ds_ca] or ["CA5"], state="readonly")
        cb_ca.current(0)
        cb_ca.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Phòng dạy bù (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_phong = ttk.Combobox(khung, values=[p["ma_phong"] for p in self._ds_phong] or ["P101"], state="readonly")
        cb_phong.current(0)
        cb_phong.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            ly_do = o_ly_do.get().strip()
            if not ly_do:
                messagebox.showwarning("Thiếu lý do", "Vui lòng nhập lý do nghỉ để lưu hồ sơ và thông báo cho phụ huynh/học viên.", parent=cs)
                return
            kq = self._controller.xu_ly_nghi_day_bu({
                "ma_buoi_goc": ma_buoi, "ngay_bu": o_ngay.get().strip(),
                "ma_ca": cb_ca.get(), "ma_phong": cb_phong.get(),
                "ly_do_nghi": ly_do,
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi / Xung đột", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Xác nhận Nghỉ & Tạo Buổi Bù", icon="repeat", command=_luu, pady=9).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 440)

    def _ap_dung_loc_dx(self):
        if not getattr(self, "bang_de_xuat", None) or not self.bang_de_xuat.winfo_exists():
            return
        loc = self.cb_loc_dx.get()
        ds_loc = [d for d in self._ds_de_xuat if loc == "Tất cả" or d.get("trang_thai_duyet") == loc]
        so_cho = sum(1 for d in self._ds_de_xuat if d.get("trang_thai_duyet") == "cho_duyet")
        self.bang_de_xuat.nap_du_lieu(
            ds_loc,
            row_ids=[d["ma_de_xuat"] for d in ds_loc],
            values_fn=lambda d: (
                f"ĐX#{d['ma_de_xuat']}",
                f"{d.get('ho_ten_gia_su') or '-'} ({d.get('ma_gia_su')})",
                d["ma_buoi_goc"],
                d.get("ten_lop") or d.get("ma_lop") or "-",
                f"{d.get('ngay_goc')} · {d.get('ca_goc')}",
                d.get("ly_do_nghi") or "-",
                f"{d.get('ngay_bu_de_xuat')} · {d.get('ma_ca_de_xuat')}/{d.get('ma_phong_de_xuat') or '-'}",
                self.NHAN_TRANG_THAI_DX.get(d.get("trang_thai_duyet"), d.get("trang_thai_duyet")),
            ),
        )
        if ds_loc:
            self.bang_de_xuat.chon_dong(0)
        self.nhan_tt3.config(text=f"✓ {len(ds_loc)}/{len(self._ds_de_xuat)} yêu cầu ({so_cho} chờ duyệt)", fg=GD.MAU_TIM_CHINH)

    def _khi_chon_dx(self, dx: dict):
        if not dx:
            return
        tt = self.NHAN_TRANG_THAI_DX.get(dx.get("trang_thai_duyet"), dx.get("trang_thai_duyet"))
        bu = f" → Đã tạo buổi bù #{dx['ma_buoi_bu_tao']}" if dx.get("ma_buoi_bu_tao") else ""
        self.nhan_ct_dx.config(
            text=f"• ĐX#{dx['ma_de_xuat']} | Gia sư: {dx.get('ho_ten_gia_su')} ({dx.get('ma_gia_su')}) | Lớp {dx.get('ten_lop')} | Buổi gốc {dx['ma_buoi_goc']} ({dx.get('ngay_goc')} · {dx.get('ca_goc')})\n"
                 f"• Lý do báo bận: {dx.get('ly_do_nghi')} | Đề xuất dạy bù: {dx.get('ngay_bu_de_xuat')} ({dx.get('ma_ca_de_xuat')}, Phòng {dx.get('ma_phong_de_xuat') or '-'})\n"
                 f"• Trạng thái: {tt}{bu} | Ghi chú Đào tạo: {dx.get('ghi_chu_dao_tao') or '-'}",
            fg=GD.MAU_CHU_CHINH
        )

    def _mo_form_duyet_dx(self, dx: dict):
        if not dx:
            return
        if dx.get("trang_thai_duyet") != "cho_duyet":
            messagebox.showwarning("Đã xử lý", f"Yêu cầu ĐX#{dx['ma_de_xuat']} đã ở trạng thái '{dx.get('trang_thai_duyet')}'.")
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Duyệt & Xếp Dạy bù — ĐX#{dx['ma_de_xuat']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Duyệt báo bận ĐX#{dx['ma_de_xuat']} — Buổi gốc {dx['ma_buoi_goc']}",
                 font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))
        tk.Label(khung, text=f"Gia sư: {dx.get('ho_ten_gia_su')} | Lý do: {dx.get('ly_do_nghi')}",
                 font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, wraplength=410, justify=tk.LEFT).pack(anchor=tk.W, pady=(0, 10))

        tk.Label(khung, text="Ngày dạy bù chốt (YYYY-MM-DD) (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ngay = ttk.Entry(khung)
        o_ngay.insert(0, str(dx.get("ngay_bu_de_xuat") or ""))
        o_ngay.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Ca dạy bù chốt (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        ds_ca = [c["ma_ca"] for c in self._ds_ca] or ["CA1", "CA2", "CA3", "CA4", "CA5"]
        cb_ca = ttk.Combobox(khung, values=ds_ca, state="readonly")
        ca_dx = str(dx.get("ma_ca_de_xuat") or "")
        cb_ca.set(ca_dx if ca_dx in ds_ca else ds_ca[0])
        cb_ca.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Phòng học chốt (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        ds_ph = [p["ma_phong"] for p in self._ds_phong] or ["P101"]
        cb_phong = ttk.Combobox(khung, values=ds_ph, state="readonly")
        ph_dx = str(dx.get("ma_phong_de_xuat") or "")
        cb_phong.set(ph_dx if ph_dx in ds_ph else ds_ph[0])
        cb_phong.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Ghi chú duyệt của Đào tạo", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_gc = ttk.Entry(khung)
        o_gc.insert(0, "Đồng ý lịch dạy bù theo đề xuất")
        o_gc.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            kq = self._controller.duyet_de_xuat_nghi_bu({
                "ma_de_xuat": dx["ma_de_xuat"],
                "chap_nhan": True,
                "ngay_bu": o_ngay.get().strip(),
                "ma_ca": cb_ca.get(),
                "ma_phong": cb_phong.get(),
                "ghi_chu": o_gc.get().strip(),
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Không hợp lệ / Xung đột", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Duyệt & Tạo Buổi Bù", icon="check", command=_luu,
                   mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 460)

    def _mo_form_tu_choi_dx(self, dx: dict):
        if not dx:
            return
        if dx.get("trang_thai_duyet") != "cho_duyet":
            messagebox.showwarning("Đã xử lý", f"Yêu cầu ĐX#{dx['ma_de_xuat']} đã ở trạng thái '{dx.get('trang_thai_duyet')}'.")
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Từ chối đề xuất — ĐX#{dx['ma_de_xuat']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Từ chối đề xuất ĐX#{dx['ma_de_xuat']} ({dx.get('ho_ten_gia_su')})",
                 font=(GD.FONT_CHINH, 11, "bold"), fg="#DC2626", bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        tk.Label(khung, text="Lý do từ chối (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_gc = ttk.Entry(khung)
        o_gc.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            gc = o_gc.get().strip()
            if not gc:
                messagebox.showwarning("Thiếu lý do", "Vui lòng nhập lý do từ chối để gia sư điều chỉnh lại đề xuất.", parent=cs)
                return
            kq = self._controller.duyet_de_xuat_nghi_bu({
                "ma_de_xuat": dx["ma_de_xuat"],
                "chap_nhan": False,
                "ghi_chu": gc,
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Đã từ chối", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Xác nhận Từ chối", icon="x", command=_luu,
                   mau_nen="#DC2626", mau_chu=GD.MAU_CHU_TRANG, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 430)

    def _mo_form_tao_buoi(self):
        if not self._ds_lop or not self._ds_ca:
            messagebox.showwarning("Thiếu dữ liệu", "Cần có Lớp học và Ca học để tạo buổi học.")
            return
        ds_pc = self._controller.lay_danh_sach_phan_cong().get("du_lieu") or []
        cs = tk.Toplevel(self._khung_cha)
        cs.title("Tạo Buổi Học Mới")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Lớp học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_lop = ttk.Combobox(khung, values=[f"{l['ma_lop']} - {l['ten_lop']}" for l in self._ds_lop], state="readonly")
        cb_lop.current(0)
        cb_lop.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Gia sư giảng dạy (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        ds_gs = list({pc["ma_gia_su"]: f"{pc['ma_gia_su']} - {pc['ho_ten_gia_su']}" for pc in ds_pc}.values()) or ["GS001 - Đỗ Nhật Quang"]
        cb_gs = ttk.Combobox(khung, values=ds_gs, state="readonly")
        cb_gs.current(0)
        cb_gs.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Ca học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_ca = ttk.Combobox(khung, values=[f"{c['ma_ca']} - {c['ten_ca']}" for c in self._ds_ca], state="readonly")
        cb_ca.current(0)
        cb_ca.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Phòng học (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        cb_phong = ttk.Combobox(khung, values=[p["ma_phong"] for p in self._ds_phong] or ["P101"], state="readonly")
        cb_phong.current(0)
        cb_phong.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Ngày học (YYYY-MM-DD) (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ngay = ttk.Entry(khung)
        o_ngay.insert(0, "2026-12-01")
        o_ngay.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Nội dung bài dạy dự kiến", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_nd = ttk.Entry(khung)
        o_nd.insert(0, "Nội dung buổi học")
        o_nd.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            ngay = o_ngay.get().strip()
            if not ngay:
                messagebox.showwarning("Thiếu ngày học", "Vui lòng nhập ngày học (YYYY-MM-DD).", parent=cs)
                return
            kq = self._controller.tao_buoi_hoc({
                "ma_lop": cb_lop.get().split(" - ")[0],
                "ma_gia_su_giang_day": cb_gs.get().split(" - ")[0],
                "ma_ca": cb_ca.get().split(" - ")[0],
                "ma_phong": cb_phong.get(),
                "ngay_hoc": ngay,
                "noi_dung_bai_day": o_nd.get().strip()
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Lưu Buổi Học", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 460)
