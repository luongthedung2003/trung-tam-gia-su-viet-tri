# =============================================================================
# CLIENT VIEW: LỊCH DẠY & BUỔI DẠY (GIA SƯ) - MAN_HINH_LICH_DAY.PY
# Đủ 6 thao tác lá (P6), hỗ trợ 3 chế độ menu con trong Sidebar:
#   - lich_tuan: Xem lịch dạy theo tuần & Chi tiết buổi dạy
#   - buoi_day:  Danh sách buổi dạy với nút Xem chi tiết, Xác nhận, Điểm danh & Ghi nội dung nằm trong từng hàng
#   - nghi_bu:   Lịch nghỉ / dạy bù
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.controllers.qlgs_gia_su_controller import QlgsGiaSuController
from client.utils import giao_dien as GD
from client.utils.bang_lich_tuan import BangLichTuan
from client.utils.bang_hanh_dong import BangCoHanhDong


class ManHinhLichDay:
    """Màn hình Lịch dạy, Xác nhận buổi dạy, Điểm danh & Lịch nghỉ/dạy bù của Gia sư."""

    NHAN_TRANG_THAI_DX = {
        "cho_duyet": "Chờ Đào tạo duyệt",
        "da_duyet": "Đã duyệt & Xếp bù",
        "tu_choi": "Từ chối",
        "da_huy": "Đã hủy",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi, che_do: str = "lich_tuan"):
        self._khung_cha = khung_cha
        self._controller = QlgsGiaSuController(ket_noi)
        self._che_do = che_do
        self._ds_buoi = []
        self._ds_ca = []
        self._ds_phong = []
        self._ds_de_xuat = []
        self._ma_gs = None
        self._ma_buoi_chon = None
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        for w in self._khung_cha.winfo_children():
            if getattr(w, "_la_khung_noi_ld", False):
                w.destroy()

        self._khung_noi = tk.Frame(self._khung_cha, bg=GD.MAU_NEN)
        self._khung_noi._la_khung_noi_ld = True
        self._khung_noi.pack(fill=tk.BOTH, expand=True)

        if self._che_do == "buoi_day":
            self._xay_dung_che_do_buoi_day()
        elif self._che_do == "nghi_bu":
            self._xay_dung_che_do_nghi_bu()
        else:
            self._xay_dung_che_do_lich_tuan()

    def _xay_dung_che_do_lich_tuan(self):
        cc = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=10,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 10))
        GD.tao_nut(cc, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(cc, text="🔁 Báo bận & Đề xuất dạy bù", icon="repeat", command=lambda: self._mo_form_bao_ban(None),
                   mau_nen="#FEF3C7", mau_chu="#B45309", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        self.bang_lich = BangLichTuan(
            self._khung_noi,
            tieu_de="Lịch dạy theo tuần",
            theo_ngay=True,
            on_chon_the=self._khi_chon_buoi,
        )
        self.bang_lich.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        card_ct = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(card_ct, text="Nhấp chọn 1 buổi dạy trên lịch tuần để xem chi tiết nội dung bài dạy, báo bận hoặc theo dõi lịch nghỉ/dạy bù.",
                                font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT, wraplength=920)
        self.nhan_ct.pack(anchor=tk.W)

    def _xay_dung_che_do_nghi_bu(self):
        cc = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=10,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 10))
        GD.tao_nut(cc, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT, padx=(0, 6))
        GD.tao_nut(cc, text="🔁 Gửi báo bận / Đề xuất dạy bù", icon="repeat", command=lambda: self._mo_form_bao_ban(None),
                   mau_nen="#FEF3C7", mau_chu="#B45309", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card_dx = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=14, pady=10,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_dx.pack(fill=tk.X, pady=(0, 10))
        tk.Label(card_dx, text="Đề xuất báo bận & dạy bù đã gửi", font=(GD.FONT_CHINH, 10, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))

        cot_dx = [
            {"ten": "Mã ĐX", "weight": 0, "minsize": 60, "anchor": tk.CENTER},
            {"ten": "Buổi gốc", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "Lớp học", "weight": 2, "minsize": 150, "anchor": tk.W},
            {"ten": "Ngày gốc", "weight": 0, "minsize": 95, "anchor": tk.CENTER},
            {"ten": "Lý do báo bận", "weight": 2, "minsize": 160, "anchor": tk.W},
            {"ten": "Đề xuất dạy bù", "weight": 1, "minsize": 135, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 115, "anchor": tk.CENTER},
            {"ten": "Phản hồi / Buổi bù", "weight": 2, "minsize": 150, "anchor": tk.W},
        ]
        self.bang_de_xuat = BangCoHanhDong(
            card_dx,
            cot_cau_hinh=cot_dx,
            cac_nut=[
                {"text": "Chi tiết", "icon": "search", "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                 "on_click": lambda _i, dx: self._khi_chon_de_xuat(dx)},
                {"text": "Hủy ĐX", "icon": "x", "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
                 "hien_khi": lambda dx: dx.get("trang_thai_duyet") == "cho_duyet",
                 "on_click": lambda _i, dx: self._huy_de_xuat(dx)},
            ],
            on_chon_dong=lambda _i, dx: self._khi_chon_de_xuat(dx),
            on_bam_nut=lambda _i, dx: self._khi_chon_de_xuat(dx),
            rong_thao_tac=195,
        )
        self.bang_de_xuat._canvas.configure(height=155)
        self.bang_de_xuat.pack(fill=tk.X)

        self.bang_lich = BangLichTuan(
            self._khung_noi,
            tieu_de="Lịch các buổi nghỉ & dạy bù đã xác nhận theo tuần",
            theo_ngay=True,
            on_chon_the=self._khi_chon_buoi,
        )
        self.bang_lich._doi_bo_loc("bu_nghi")
        self.bang_lich.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        card_ct = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=10,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(card_ct, text="Nhấp chọn 1 đề xuất hoặc 1 buổi trên lịch tuần để xem chi tiết.",
                                font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT, wraplength=920)
        self.nhan_ct.pack(anchor=tk.W)

    def _xay_dung_che_do_buoi_day(self):
        cc = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=12,
                      highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(cc, text="Trạng thái:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc_buoi = ttk.Combobox(
            cc, values=["Tất cả", "sap_toi", "hoan_thanh", "nghi_co_phep", "nghi_khong_phep", "da_huy"],
            state="readonly", width=16
        )
        self.cb_loc_buoi.set("Tất cả")
        self.cb_loc_buoi.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_loc_buoi.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_loc_buoi())

        GD.tao_nut(cc, text="🔄 Làm mới", command=self.tai_du_lieu,
                   mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6).pack(side=tk.LEFT)
        self.nhan_tt = tk.Label(cc, text="", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        card = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=14, pady=12,
                        highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        cau_hinh_cot = [
            {"ten": "Mã buổi", "weight": 0, "minsize": 65, "anchor": tk.CENTER},
            {"ten": "Ngày học", "weight": 1, "minsize": 90, "anchor": tk.CENTER},
            {"ten": "Ca", "weight": 0, "minsize": 50, "anchor": tk.CENTER},
            {"ten": "Phòng", "weight": 0, "minsize": 60, "anchor": tk.CENTER},
            {"ten": "Lớp học", "weight": 3, "minsize": 180, "anchor": tk.W},
            {"ten": "Buổi", "weight": 0, "minsize": 50, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 110, "anchor": tk.CENTER},
        ]
        cac_nut = [
            {"text": "Chi tiết", "icon": "search", "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
             "on_click": lambda _i, bh: self._khi_chon_buoi(bh)},
            {"text": "Xác nhận", "icon": "check", "mau_nen": GD.MAU_XANH_LA, "mau_chu": GD.MAU_CHU_TRANG,
             "hien_khi": lambda bh: bh.get("trang_thai") in ("sap_toi", "da_len_lich"),
             "on_click": lambda _i, bh: self._xac_nhan_buoi(bh)},
            {"text": "Điểm danh", "icon": "edit", "mau_nen": GD.MAU_TIM_CHINH, "mau_chu": GD.MAU_CHU_TRANG,
             "hien_khi": lambda bh: bh.get("trang_thai") in ("sap_toi", "da_len_lich", "hoan_thanh"),
             "on_click": lambda _i, bh: self._mo_form_diem_danh(bh)},
            {"text": "Báo bận", "icon": "repeat", "mau_nen": "#FEF3C7", "mau_chu": "#B45309",
             "hien_khi": lambda bh: self._co_the_bao_ban(bh),
             "on_click": lambda _i, bh: self._mo_form_bao_ban(bh)},
        ]
        self.bang_buoi = BangCoHanhDong(
            card,
            cot_cau_hinh=cau_hinh_cot,
            cac_nut=cac_nut,
            on_chon_dong=lambda _i, bh: self._khi_chon_buoi(bh),
            on_bam_nut=lambda _i, bh: self._mo_form_diem_danh(bh),
            rong_thao_tac=365,
        )
        self.bang_buoi.pack(fill=tk.BOTH, expand=True)

        card_ct = tk.Frame(self._khung_noi, bg=GD.MAU_CARD, padx=16, pady=12,
                           highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        card_ct.pack(fill=tk.X)
        self.nhan_ct = tk.Label(card_ct, text="Nhấp 'Chi tiết', 'Xác nhận', 'Điểm danh' hoặc 'Báo bận' ngay trên từng hàng buổi dạy.",
                                font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD, justify=tk.LEFT, wraplength=920)
        self.nhan_ct.pack(anchor=tk.W)

    def tai_du_lieu(self):
        def _tai():
            hs = self._controller.lay_ho_so_ca_nhan().get("du_lieu")
            self._ma_gs = hs["ma_gia_su"] if hs else None
            kq = self._controller.lay_danh_sach_buoi_hoc()
            kq_dx = self._controller.lay_de_xuat_nghi_bu()
            kq_ca = self._controller.lay_danh_sach_ca_hoc()
            kq_ph = self._controller.lay_danh_sach_phong()
            self._khung_cha.after(0, lambda: self._hien_thi(kq, kq_dx, kq_ca, kq_ph))
        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi(self, kq, kq_dx=None, kq_ca=None, kq_ph=None):
        if not self._khung_noi.winfo_exists():
            return
        tat_ca = kq.get("du_lieu") or []
        buoi_cua_gs = [b for b in tat_ca if (not self._ma_gs or b["ma_gia_su_giang_day"] == self._ma_gs)]
        # Lớp đã tạm dừng / kết thúc: ẩn các buổi chưa hoàn thành khỏi lịch dạy đang hoạt động, chỉ giữ lịch sử đã hoàn thành
        self._so_buoi_tam_dung_an = sum(
            1 for b in buoi_cua_gs
            if b.get("trang_thai_lop") in ("tam_dung", "ket_thuc") and b.get("trang_thai") != "hoan_thanh"
        )
        self._ds_buoi = [
            b for b in buoi_cua_gs
            if not (b.get("trang_thai_lop") in ("tam_dung", "ket_thuc") and b.get("trang_thai") != "hoan_thanh")
        ]
        self._ds_ca = (kq_ca or {}).get("du_lieu") or self._ds_ca
        self._ds_phong = (kq_ph or {}).get("du_lieu") or self._ds_phong
        tat_ca_dx = (kq_dx or {}).get("du_lieu") or []
        self._ds_de_xuat = [d for d in tat_ca_dx if (not self._ma_gs or d.get("ma_gia_su") == self._ma_gs)]
        self._ma_buoi_chon = None

        if self._che_do == "buoi_day":
            self._ap_dung_loc_buoi()
            return

        if self._che_do == "nghi_bu" and getattr(self, "bang_de_xuat", None):
            self.bang_de_xuat.nap_du_lieu(
                self._ds_de_xuat,
                row_ids=[d["ma_de_xuat"] for d in self._ds_de_xuat],
                values_fn=lambda d: (
                    f"ĐX#{d['ma_de_xuat']}",
                    d["ma_buoi_goc"],
                    d.get("ten_lop") or d.get("ma_lop") or "-",
                    d.get("ngay_goc") or "-",
                    d.get("ly_do_nghi") or "-",
                    f"{d.get('ngay_bu_de_xuat')} · {d.get('ma_ca_de_xuat')}/{d.get('ma_phong_de_xuat') or '-'}",
                    self.NHAN_TRANG_THAI_DX.get(d.get("trang_thai_duyet"), d.get("trang_thai_duyet")),
                    (f"Buổi bù #{d['ma_buoi_bu_tao']} · " if d.get("ma_buoi_bu_tao") else "") + (d.get("ghi_chu_dao_tao") or "-"),
                ),
            )

        su_kien = []
        so_bu_nghi = 0
        so_cho = sum(1 for d in self._ds_de_xuat if d.get("trang_thai_duyet") == "cho_duyet")
        for bh in self._ds_buoi:
            trang_thai = str(bh.get("trang_thai") or "")
            tt_lop = str(bh.get("trang_thai_lop") or "")
            la_bu = bool(bh.get("la_buoi_day_bu"))
            la_nghi = "nghi" in trang_thai.lower()
            co_dx_cho = bool(bh.get("ma_de_xuat_cho"))
            if la_bu or la_nghi or co_dx_cho:
                so_bu_nghi += 1
            if tt_lop in ("tam_dung", "ket_thuc"):
                mau = "xam"
                nhan_phu = "[LỚP TẠM DỪNG] " if tt_lop == "tam_dung" else "[LỚP KẾT THÚC] "
            else:
                mau = "do" if la_nghi else ("vang" if (la_bu or co_dx_cho) else ("xanh_la" if trang_thai == "hoan_thanh" else "xanh_duong"))
                nhan_phu = "[DẠY BÙ] " if la_bu else ("[NGHỈ] " if la_nghi else ("[CHỜ DUYỆT BÙ] " if co_dx_cho else ""))
            dong_lien_ket = ""
            if bh.get("ma_buoi_bu"):
                dong_lien_ket = f"\nBù: #{bh['ma_buoi_bu']} ({bh.get('ngay_buoi_bu')})"
            elif bh.get("ma_buoi_goc_can_bu"):
                dong_lien_ket = f"\nBù cho: #{bh['ma_buoi_goc_can_bu']}"
            su_kien.append({
                "tieu_de": f"{nhan_phu}{bh['ten_lop']} (#{bh['ma_buoi_hoc']})",
                "phu_de": (
                    f"{bh['ma_lop']} · Buổi {bh['so_thu_tu_buoi']}\n"
                    f"Ca: {bh['ma_ca']} · Phòng: {bh.get('ma_phong') or '-'}\n"
                    f"TT: {trang_thai}{dong_lien_ket}"
                ),
                "ngay": str(bh["ngay_hoc"]),
                "ma_ca": str(bh.get("ma_ca") or ""),
                "gio_bat_dau": "",
                "mau": mau,
                "nhom": "bu_nghi" if (la_bu or la_nghi or co_dx_cho) else "chinh",
                "du_lieu_goc": bh,
            })
        self.bang_lich.nap_su_kien(su_kien, tu_nhay_den_tuan_co_lich=True)
        phu_an = f" · đã ẩn {self._so_buoi_tam_dung_an} buổi của lớp tạm dừng/kết thúc" if self._so_buoi_tam_dung_an else ""
        if self._che_do == "nghi_bu":
            self.nhan_tt.config(text=f"✓ {len(self._ds_de_xuat)} đề xuất ({so_cho} chờ duyệt) | {so_bu_nghi} buổi nghỉ/bù{phu_an}", fg=GD.MAU_TIM_CHINH)
        else:
            self.nhan_tt.config(text=f"✓ {len(self._ds_buoi)} buổi dạy" + (f" · {so_cho} chờ duyệt bù" if so_cho else "") + phu_an, fg=GD.MAU_XANH_LA)

    def _ap_dung_loc_buoi(self):
        if not getattr(self, "bang_buoi", None) or not self.bang_buoi.winfo_exists():
            return
        loc = self.cb_loc_buoi.get()
        ds_loc = [b for b in self._ds_buoi if loc == "Tất cả" or b.get("trang_thai") == loc]

        def _nhan_tt(bh):
            tt = str(bh.get("trang_thai") or "")
            if bh.get("ma_de_xuat_cho"):
                return f"{tt} (chờ duyệt bù)"
            if bh.get("la_buoi_day_bu"):
                return f"{tt} (dạy bù)"
            return tt

        self.bang_buoi.nap_du_lieu(
            ds_loc,
            row_ids=[bh["ma_buoi_hoc"] for bh in ds_loc],
            values_fn=lambda bh: (
                bh["ma_buoi_hoc"], bh["ngay_hoc"], bh["ma_ca"],
                bh.get("ma_phong") or "-", bh["ten_lop"],
                f"Buổi {bh['so_thu_tu_buoi']}", _nhan_tt(bh)
            ),
        )
        if ds_loc:
            self.bang_buoi.chon_dong(0)
        self.nhan_tt.config(text=f"✓ {len(ds_loc)}/{len(self._ds_buoi)} buổi dạy", fg=GD.MAU_XANH_LA)

    def _khi_chon_de_xuat(self, dx: dict):
        if not dx:
            return
        tt = self.NHAN_TRANG_THAI_DX.get(dx.get("trang_thai_duyet"), dx.get("trang_thai_duyet"))
        buoi_bu = f" → Đã tạo buổi bù #{dx['ma_buoi_bu_tao']}" if dx.get("ma_buoi_bu_tao") else ""
        self.nhan_ct.config(
            text=f"• Đề xuất #{dx['ma_de_xuat']} — Buổi gốc {dx['ma_buoi_goc']} ({dx.get('ten_lop')}, ngày {dx.get('ngay_goc')} ca {dx.get('ca_goc')}) | Trạng thái: {tt}{buoi_bu}\n"
                 f"• Lý do nghỉ: {dx.get('ly_do_nghi') or '-'} | Đề xuất dạy bù: {dx.get('ngay_bu_de_xuat')} · Ca {dx.get('ma_ca_de_xuat')} · Phòng {dx.get('ma_phong_de_xuat') or '-'}\n"
                 f"• Phản hồi Đào tạo: {dx.get('ghi_chu_dao_tao') or 'Chưa có'}",
            fg=GD.MAU_CHU_CHINH
        )

    def _huy_de_xuat(self, dx: dict):
        if not dx:
            return
        if dx.get("trang_thai_duyet") != "cho_duyet":
            messagebox.showwarning("Không thể hủy", "Chỉ có thể hủy đề xuất đang ở trạng thái Chờ duyệt.")
            return
        if not messagebox.askyesno("Xác nhận hủy", f"Hủy đề xuất báo bận ĐX#{dx['ma_de_xuat']} cho buổi {dx['ma_buoi_goc']}?"):
            return
        kq = self._controller.huy_de_xuat_nghi_bu(int(dx["ma_de_xuat"]))
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])

    def _khi_chon_buoi(self, item: dict):
        bh = item.get("du_lieu_goc") if isinstance(item, dict) and "du_lieu_goc" in item else (item or {})
        if not bh:
            return
        self._ma_buoi_chon = bh["ma_buoi_hoc"]
        chi_tiet = [
            f"• Buổi {bh['ma_buoi_hoc']} — Lớp {bh['ten_lop']} | Ngày {bh['ngay_hoc']} (Ca {bh['ma_ca']}, Phòng {bh.get('ma_phong') or '-'}) | Trạng thái: {bh['trang_thai']}",
            f"• Nội dung bài dạy: {bh.get('noi_dung_bai_day') or 'Chưa ghi'}",
        ]
        if bh.get("nhan_xet_chung"):
            chi_tiet.append(f"• Ghi chú / Lý do nghỉ: {bh['nhan_xet_chung']}")
        if bh.get("ma_buoi_bu"):
            chi_tiet.append(f"• Lịch dạy bù thay thế: Buổi #{bh['ma_buoi_bu']} — Ngày {bh.get('ngay_buoi_bu')} (Ca {bh.get('ca_buoi_bu')}, Phòng {bh.get('phong_buoi_bu') or '-'})")
        if bh.get("la_buoi_day_bu") and bh.get("ma_buoi_goc_can_bu"):
            chi_tiet.append(f"• Đây là buổi DẠY BÙ cho buổi gốc #{bh['ma_buoi_goc_can_bu']} (ngày {bh.get('ngay_buoi_goc') or '-'}, ca {bh.get('ca_buoi_goc') or '-'})")
        if bh.get("ma_de_xuat_cho"):
            chi_tiet.append(f"• Đang có đề xuất báo bận ĐX#{bh['ma_de_xuat_cho']} chờ Đào tạo duyệt (Lý do: {bh.get('ly_do_cho') or '-'})")
        self.nhan_ct.config(text="\n".join(chi_tiet), fg=GD.MAU_CHU_CHINH)

    def _lay_thoi_diem_buoi(self, ngay_val, ma_ca: str = "", gio_bd=None):
        """Trả về datetime(ngay, gio_bat_dau) từ buổi học/ca học; None nếu ngày không hợp lệ."""
        from datetime import datetime, time
        try:
            ngay_d = datetime.strptime(str(ngay_val or "")[:10], "%Y-%m-%d").date()
        except ValueError:
            return None
        gio_raw = gio_bd
        if not gio_raw and ma_ca:
            ca_info = next((c for c in self._ds_ca if c.get("ma_ca") == ma_ca), None)
            gio_raw = ca_info.get("gio_bat_dau") if ca_info else None
        gio_t = time(0, 0)
        if gio_raw:
            s_gio = str(gio_raw).strip()
            for fmt in ("%H:%M:%S", "%H:%M"):
                try:
                    gio_t = datetime.strptime(s_gio, fmt).time()
                    break
                except ValueError:
                    pass
        return datetime.combine(ngay_d, gio_t)

    def _co_the_bao_ban(self, bh: dict) -> bool:
        """Chỉ cho phép báo bận với buổi sắp tới chưa diễn ra (sau thời điểm hiện tại) và chưa có đề xuất chờ duyệt."""
        from datetime import datetime
        if not bh or str(bh.get("trang_thai") or "") not in ("sap_toi", "da_len_lich"):
            return False
        if bh.get("ma_de_xuat_cho"):
            return False
        thoi_diem = self._lay_thoi_diem_buoi(bh.get("ngay_hoc"), bh.get("ma_ca") or "", bh.get("gio_bat_dau"))
        return bool(thoi_diem and thoi_diem > datetime.now())

    def _mo_form_bao_ban(self, bh: dict | None = None):
        from datetime import datetime, timedelta
        hien_tai = datetime.now()
        ds_hop_le = [b for b in self._ds_buoi if self._co_the_bao_ban(b)]
        if bh:
            if bh.get("ma_de_xuat_cho"):
                messagebox.showwarning("Đang chờ duyệt", f"Buổi {bh['ma_buoi_hoc']} đã có đề xuất nghỉ/dạy bù đang chờ Phòng Đào tạo duyệt.")
                return
            if str(bh.get("trang_thai") or "") not in ("sap_toi", "da_len_lich"):
                messagebox.showwarning("Không thể báo bận", f"Buổi {bh['ma_buoi_hoc']} đang ở trạng thái '{bh['trang_thai']}', không thể báo bận.")
                return
            if not self._co_the_bao_ban(bh):
                messagebox.showwarning("Buổi học đã qua", f"Buổi {bh['ma_buoi_hoc']} ({bh.get('ngay_hoc')} - {bh.get('ma_ca')}) đã qua hoặc đã đến giờ dạy, không thể báo bận.")
                return
        if not ds_hop_le:
            messagebox.showwarning("Không có buổi phù hợp", "Bạn không có buổi dạy sắp tới (chưa qua giờ học) nào có thể báo bận / đề xuất dạy bù.")
            return

        if not bh and self._ma_buoi_chon:
            bh = next((b for b in ds_hop_le if b["ma_buoi_hoc"] == self._ma_buoi_chon), None)

        cs = tk.Toplevel(self._khung_cha)
        cs.title("Báo bận & Gửi đề xuất dạy bù")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text="Gửi yêu cầu Báo bận & Đề xuất lịch dạy bù", font=(GD.FONT_CHINH, 12, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))

        tk.Label(khung, text="Chọn buổi dạy báo bận (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        ds_nhan_buoi = [
            f"{b['ma_buoi_hoc']} — {b['ngay_hoc']} ({b['ma_ca']}) · {b['ten_lop']}"
            for b in ds_hop_le
        ]
        cb_buoi = ttk.Combobox(khung, values=ds_nhan_buoi, state="readonly")
        if bh:
            idx = next((i for i, b in enumerate(ds_hop_le) if b["ma_buoi_hoc"] == bh["ma_buoi_hoc"]), 0)
            cb_buoi.current(idx)
        else:
            cb_buoi.current(0)
        cb_buoi.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Lý do báo bận (*) — bắt buộc ghi rõ để Đào tạo & Phụ huynh nắm thông tin",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ly_do = tk.Text(khung, height=3, font=(GD.FONT_CHINH, 10), relief="solid", bd=1)
        o_ly_do.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Ngày dạy bù đề xuất (YYYY-MM-DD) (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ngay_bu = ttk.Entry(khung)
        buoi_md = ds_hop_le[cb_buoi.current()]
        try:
            ngay_goc_dt = datetime.strptime(str(buoi_md["ngay_hoc"])[:10], "%Y-%m-%d")
            ngay_goi_y = max(hien_tai + timedelta(days=1), ngay_goc_dt + timedelta(days=2)).strftime("%Y-%m-%d")
        except Exception:
            ngay_goi_y = (hien_tai + timedelta(days=2)).strftime("%Y-%m-%d")
        o_ngay_bu.insert(0, ngay_goi_y)
        o_ngay_bu.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Ca dạy bù đề xuất (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        ds_ca_str = [f"{c['ma_ca']} - {c['ten_ca']}" for c in self._ds_ca] or ["CA5 - Ca 5"]
        cb_ca = ttk.Combobox(khung, values=ds_ca_str, state="readonly")
        ca_idx = next((i for i, s in enumerate(ds_ca_str) if s.startswith(str(buoi_md.get("ma_ca") or ""))), 0)
        cb_ca.current(ca_idx)
        cb_ca.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Phòng học đề xuất (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        ds_ph_str = [f"{p['ma_phong']} - {p.get('ten_phong', p['ma_phong'])}" for p in self._ds_phong] or ["P101 - Phòng 101"]
        cb_phong = ttk.Combobox(khung, values=ds_ph_str, state="readonly")
        ph_idx = next((i for i, s in enumerate(ds_ph_str) if s.startswith(str(buoi_md.get("ma_phong") or ""))), 0)
        cb_phong.current(ph_idx)
        cb_phong.pack(fill=tk.X, pady=(2, 14))

        def _gui():
            idx_chon = cb_buoi.current()
            buoi_chon = ds_hop_le[idx_chon if idx_chon >= 0 else 0]
            if not self._co_the_bao_ban(buoi_chon):
                messagebox.showwarning("Buổi học đã qua", "Buổi học đã qua hoặc đã đến giờ dạy, không thể báo bận.", parent=cs)
                return
            ly_do = o_ly_do.get("1.0", tk.END).strip()
            if not ly_do:
                messagebox.showwarning("Thiếu lý do", "Vui lòng nhập lý do báo bận.", parent=cs)
                return
            ngay_bu_str = o_ngay_bu.get().strip()
            ca_bu_ma = cb_ca.get().split(" - ")[0].strip()
            try:
                datetime.strptime(ngay_bu_str, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("Sai định dạng", "Ngày dạy bù đề xuất phải đúng định dạng YYYY-MM-DD.", parent=cs)
                return
            thoi_diem_bu = self._lay_thoi_diem_buoi(ngay_bu_str, ca_bu_ma)
            if not thoi_diem_bu or thoi_diem_bu <= datetime.now():
                messagebox.showwarning(
                    "Thời gian không hợp lệ",
                    "Chỉ được đề xuất dạy bù vào ngày & ca học sau thời điểm hiện tại.",
                    parent=cs,
                )
                return
            kq = self._controller.tao_de_xuat_nghi_bu({
                "ma_buoi_goc": buoi_chon["ma_buoi_hoc"],
                "ly_do_nghi": ly_do,
                "ngay_bu_de_xuat": ngay_bu_str,
                "ma_ca_de_xuat": ca_bu_ma,
                "ma_phong_de_xuat": cb_phong.get().split(" - ")[0].strip(),
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Không hợp lệ / Xung đột", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Gửi Báo bận & Đề xuất Dạy bù", icon="send", command=_gui, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 500)

    def _xac_nhan_buoi(self, bh: dict | None = None):
        ma_buoi = bh["ma_buoi_hoc"] if bh else self._ma_buoi_chon
        if not ma_buoi:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn 1 buổi dạy.")
            return
        kq = self._controller.xac_nhan_buoi_day(ma_buoi)
        if kq["thanh_cong"]:
            messagebox.showinfo("Kết quả", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Không thể xác nhận", kq["thong_bao"])

    def _mo_form_diem_danh(self, bh: dict | None = None):
        ma_buoi = bh["ma_buoi_hoc"] if bh else self._ma_buoi_chon
        if not ma_buoi:
            messagebox.showwarning("Chưa chọn", "Vui lòng chọn 1 buổi dạy để điểm danh và ghi sổ đầu bài.")
            return
        if not bh:
            bh = next((x for x in self._ds_buoi if x["ma_buoi_hoc"] == ma_buoi), {})
        if bh.get("trang_thai") in ("nghi_co_phep", "nghi_khong_phep", "da_huy"):
            messagebox.showwarning("Không thể điểm danh", f"Buổi {ma_buoi} đã {bh.get('trang_thai')}, vui lòng điểm danh ở buổi dạy bù tương ứng.")
            return
        ds_hv = self._controller.lay_diem_danh_buoi(ma_buoi).get("du_lieu") or []

        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Điểm danh & Sổ đầu bài — {ma_buoi}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Sổ đầu bài & Điểm danh buổi {ma_buoi}", font=(GD.FONT_CHINH, 12, "bold"),
                 fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 10))

        tk.Label(khung, text="Nội dung bài dạy (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_nd = ttk.Entry(khung)
        o_nd.insert(0, bh.get("noi_dung_bai_day") or "")
        o_nd.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Bài tập về nhà", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_bt = ttk.Entry(khung)
        o_bt.insert(0, bh.get("bai_tap_ve_nha") or "")
        o_bt.pack(fill=tk.X, pady=(2, 12))

        tk.Label(khung, text="Danh sách điểm danh học viên:", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))

        khung_hv = tk.Frame(khung, bg=GD.MAU_NEN, padx=10, pady=8)
        khung_hv.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        dong_nhap = []
        for hv in ds_hv:
            row = tk.Frame(khung_hv, bg=GD.MAU_NEN, pady=4)
            row.pack(fill=tk.X)
            tk.Label(row, text=f"{hv['ma_hoc_vien']} - {hv['ho_ten_hoc_vien']}", width=26, anchor=tk.W,
                     font=(GD.FONT_CHINH, 9, "bold"), bg=GD.MAU_NEN).pack(side=tk.LEFT)
            cb_cm = ttk.Combobox(row, values=["co_mat", "vang_co_phep", "vang_khong_phep", "den_muon"], state="readonly", width=16)
            cb_cm.set(hv.get("co_mat") or "co_mat")
            cb_cm.pack(side=tk.LEFT, padx=6)
            o_diem = ttk.Entry(row, width=7)
            if hv.get("diem_kiem_tra") not in (None, ""):
                o_diem.insert(0, str(hv["diem_kiem_tra"]))
            o_diem.pack(side=tk.LEFT, padx=4)
            o_td = ttk.Entry(row, width=18)
            o_td.insert(0, hv.get("thai_do_hoc_tap") or "Tích cực")
            o_td.pack(side=tk.LEFT, padx=4)
            dong_nhap.append((hv["ma_hoc_vien"], cb_cm, o_diem, o_td))

        def _luu():
            ds_gui = []
            for ma_hv, cb_cm, o_diem, o_td in dong_nhap:
                ds_gui.append({
                    "ma_hoc_vien": ma_hv,
                    "co_mat": cb_cm.get(),
                    "diem_kiem_tra": o_diem.get().strip(),
                    "thai_do_hoc_tap": o_td.get().strip()
                })
            kq = self._controller.luu_diem_danh({
                "ma_buoi_hoc": ma_buoi,
                "noi_dung_bai_day": o_nd.get().strip(),
                "bai_tap_ve_nha": o_bt.get().strip(),
                "ds_diem_danh": ds_gui
            })
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="💾 Lưu Sổ Đầu Bài & Điểm Danh", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 640)
