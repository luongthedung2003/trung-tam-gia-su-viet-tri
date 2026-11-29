# =============================================================================
# CLIENT VIEW: TIẾP NHẬN NHU CẦU HỌC - CLIENT/VIEWS/CSKH/MAN_HINH_NHU_CAU.PY
# =============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from client.models.phien_dang_nhap import PhienDangNhap
from client.controllers.cskh_controller import CskhController
from client.utils import giao_dien as GD
from client.utils.bang_hanh_dong import BangCoHanhDong


class ManHinhNhuCau:
    """Màn hình Tiếp nhận nhu cầu học (CSKH — nút thao tác nằm trực tiếp trên từng hàng)."""

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._ket_noi = ket_noi
        self._controller = CskhController(ket_noi)
        self._phien = PhienDangNhap.lay_the_hien()
        self._ds_nhu_cau: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        # ── Thanh công cụ trên (chỉ giữ Lọc, Tìm, Làm mới & Tiếp nhận nhu cầu mới) ──
        khung_cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        khung_cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(khung_cc, text="Lọc:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_loc = ttk.Combobox(
            khung_cc,
            values=["Tất cả", "moi_tiep_nhan", "dang_tu_van", "da_chot", "khong_thanh_cong"],
            state="readonly", width=16,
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
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=10, pady=6,
        ).pack(side=tk.LEFT, padx=(0, 6))

        if self._phien.co_quyen("admin", "cskh", "phu_huynh"):
            GD.tao_nut(
                khung_cc, text="Tiếp nhận nhu cầu", icon="plus", command=self._mo_form_tiep_nhan_inline,
                mau_nen=GD.MAU_XANH_LA, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=10, pady=6,
            ).pack(side=tk.LEFT)

        self.nhan_trang_thai = tk.Label(
            khung_cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
            fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD,
        )
        self.nhan_trang_thai.pack(side=tk.RIGHT, padx=6)

        # ── Bảng danh sách nhu cầu có nút thao tác ngay trong hàng ──
        khung_bang = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=14, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        khung_bang.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        cot = [
            {"ten": "Mã", "weight": 0, "minsize": 48, "anchor": tk.CENTER},
            {"ten": "Phụ huynh · SĐT", "weight": 2, "minsize": 152, "anchor": tk.W},
            {"ten": "Học viên", "weight": 1, "minsize": 88, "anchor": tk.W},
            {"ten": "Môn · Khối", "weight": 1, "minsize": 78, "anchor": tk.CENTER},
            {"ten": "Phí · Buổi", "weight": 0, "minsize": 76, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 84, "anchor": tk.CENTER},
        ]
        cac_nut = [
            {
                "text": "Xem", "icon": "search", "padx": 3, "khoang_cach": 1, "rong": 48, "cao": 22,
                "mau_nen": "#EDE9FE", "mau_chu": GD.MAU_TIM_CHINH,
                "on_click": lambda _i, nc: self._xem_chi_tiet_modal(nc),
            },
        ]
        if self._phien.co_quyen("admin", "cskh"):
            cac_nut.extend([
                {
                    "text": "Sửa", "icon": "edit", "padx": 3, "khoang_cach": 1, "rong": 46, "cao": 22,
                    "mau_nen": "#E0E7FF", "mau_chu": "#4338CA",
                    "hien_khi": lambda nc: nc.get("trang_thai") != "khong_thanh_cong",
                    "on_click": lambda _i, nc: self._mo_form_cap_nhat(nc),
                },
                {
                    "text": "Nhận TV", "icon": "phone", "padx": 3, "khoang_cach": 1, "rong": 66, "cao": 22,
                    "mau_nen": "#FEF3C7", "mau_chu": "#B45309",
                    "hien_khi": lambda nc: nc.get("trang_thai") == "moi_tiep_nhan",
                    "on_click": lambda _i, nc: self._mo_form_tu_van(nc, nhan_moi=True),
                },
                {
                    "text": "Ghi chú", "icon": "clipboard", "padx": 3, "khoang_cach": 1, "rong": 66, "cao": 22,
                    "mau_nen": "#DBEAFE", "mau_chu": "#1D4ED8",
                    "hien_khi": lambda nc: nc.get("trang_thai") == "dang_tu_van",
                    "on_click": lambda _i, nc: self._mo_form_tu_van(nc, nhan_moi=False),
                },
                {
                    "text": "Chốt ĐK", "icon": "check", "padx": 3, "khoang_cach": 1, "rong": 64, "cao": 22,
                    "mau_nen": GD.MAU_TIM_CHINH, "mau_chu": GD.MAU_CHU_TRANG,
                    "hien_khi": lambda nc: nc.get("trang_thai") == "dang_tu_van",
                    "on_click": lambda _i, nc: self._mo_form_chot_dang_ky(nc),
                },
                {
                    "text": "Hủy", "icon": "x", "padx": 3, "khoang_cach": 1, "rong": 44, "cao": 22,
                    "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
                    "hien_khi": lambda nc: nc.get("trang_thai") in ("moi_tiep_nhan", "dang_tu_van"),
                    "on_click": lambda _i, nc: self._mo_form_huy_nhu_cau(nc),
                },
            ])
        rong = 240 if self._phien.co_quyen("admin", "cskh") else 85
        self.bang = BangCoHanhDong(
            khung_bang,
            cot_cau_hinh=cot,
            cac_nut=cac_nut,
            on_chon_dong=lambda _i, nc: self._khi_chon_dong(nc),
            on_bam_nut=lambda _i, nc: self._xem_chi_tiet_modal(nc),
            rong_thao_tac=rong,
        )
        self.bang.pack(fill=tk.BOTH, expand=True)

        # ── Card Xem chi tiết nhu cầu ──
        card_ct = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=18, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        card_ct.pack(fill=tk.X)

        tk.Label(
            card_ct, text="Chi tiết Nhu cầu Tuyển sinh",
            font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 4))

        self.nhan_chi_tiet = tk.Label(
            card_ct,
            text="Chọn 1 nhu cầu để xem thông tin liên hệ Phụ huynh, SĐT, ghi chú tư vấn và bấm 'Nhận tư vấn'.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD,
            justify=tk.LEFT,
        )
        self.nhan_chi_tiet.pack(anchor=tk.W)

    def tai_du_lieu(self):
        self.nhan_trang_thai.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq = self._controller.lay_danh_sach_nhu_cau()
            try:
                self._khung_cha.after(0, lambda: self._hien_thi_du_lieu(kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _hien_thi_du_lieu(self, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        if not kq["thanh_cong"]:
            self.nhan_trang_thai.config(text=f"⚠ {kq['thong_bao']}", fg=GD.MAU_DO)
            return
        self._ds_nhu_cau = kq.get("du_lieu") or []
        self._ap_dung_loc()

    def _ap_dung_loc(self):
        loc = self.cb_loc.get()
        tu_khoa = self.o_tim.get().strip().lower()
        ds_loc = [
            nc for nc in self._ds_nhu_cau
            if (loc == "Tất cả" or nc.get("trang_thai") == loc)
            and (
                not tu_khoa
                or tu_khoa in str(nc.get("ma_nhu_cau", "")).lower()
                or tu_khoa in str(nc.get("ma_phu_huynh", "")).lower()
                or tu_khoa in str(nc.get("ho_ten_phu_huynh", "")).lower()
                or tu_khoa in str(nc.get("sdt_phu_huynh", "")).lower()
                or tu_khoa in str(nc.get("ten_hoc_vien_du_tuyen", "")).lower()
                or tu_khoa in str(nc.get("ma_mon", "")).lower()
                or tu_khoa in str(nc.get("ma_khoi", "")).lower()
            )
        ]

        def _rut_gon(chuoi: str, toi_da: int) -> str:
            s = (chuoi or "").strip()
            return s if len(s) <= toi_da else s[:max(toi_da - 1, 1)].rstrip() + "…"

        def _fmt_hp_buoi(nc):
            hp = nc.get("hoc_phi_du_kien")
            sb = nc.get("so_buoi_tuan", 2)
            if hp and hp >= 1000:
                return f"{hp / 1000:,.0f}k · {sb}b"
            return f"- · {sb}b"

        def _fmt_ph(nc):
            ten_ph = nc.get("ho_ten_phu_huynh") or nc.get("ma_phu_huynh") or "-"
            sdt = nc.get("sdt_phu_huynh") or ""
            return f"{_rut_gon(ten_ph, 10)} · {sdt}" if sdt else _rut_gon(ten_ph, 18)

        tt_map = {
            "moi_tiep_nhan": "Mới tiếp nhận",
            "dang_tu_van": "Đang tư vấn",
            "da_chot": "Đã chốt",
            "khong_thanh_cong": "Đã hủy",
        }

        self.bang.nap_du_lieu(
            ds_loc,
            row_ids=[nc.get("ma_nhu_cau") for nc in ds_loc],
            values_fn=lambda nc: (
                nc.get("ma_nhu_cau", ""),
                _fmt_ph(nc),
                _rut_gon(nc.get("ten_hoc_vien_du_tuyen") or "", 11),
                _rut_gon(f"{nc.get('ma_mon', '')}·{nc.get('ma_khoi', '')}", 11),
                _fmt_hp_buoi(nc),
                tt_map.get(nc.get("trang_thai"), nc.get("ten_trang_thai") or ""),
            ),
        )
        if ds_loc:
            self.bang.chon_dong(0)
        self.nhan_trang_thai.config(text=f"✓ Tổng: {len(ds_loc)}/{len(self._ds_nhu_cau)} nhu cầu", fg=GD.MAU_XANH_LA)

    def _khi_chon_dong(self, nc: dict):
        if not nc:
            return
        hp = nc.get("hoc_phi_du_kien")
        hp_str = f"{hp:,.0f} VNĐ/buổi" if hp else "Chưa xác định"
        cskh = (
            f"{nc['ten_nhan_vien_cskh']} ({nc['ma_nhan_vien_cskh']})"
            if nc.get("ten_nhan_vien_cskh")
            else (nc.get("ma_nhan_vien_cskh") or "Chưa phân công")
        )
        ghi_chu = (nc.get("ghi_chu_tu_van") or "").strip().replace("\n", " | ")
        ct = (
            f"• Phụ huynh: {nc.get('ho_ten_phu_huynh') or '-'} ({nc.get('ma_phu_huynh')})   |   "
            f"SĐT: {nc.get('sdt_phu_huynh') or '-'}   |   Email: {nc.get('email_phu_huynh') or '-'}   |   "
            f"Địa chỉ: {nc.get('dia_chi_phu_huynh') or '-'}\n"
            f"• Mã NC: {nc.get('ma_nhu_cau')}   |   Học viên: {nc.get('ten_hoc_vien_du_tuyen')}   |   "
            f"Môn / Khối: {nc.get('ma_mon')} - {nc.get('ma_khoi')}   |   "
            f"Hình thức: {nc.get('ten_hinh_thuc')} ({nc.get('so_buoi_tuan')} buổi/tuần)   |   Học phí DK: {hp_str}\n"
            f"• Khung giờ mong muốn: {nc.get('khung_gio_mong_muon') or 'Linh hoạt'}   |   "
            f"Kênh: {nc.get('kenh_tiep_nhan')}   |   CSKH phụ trách: {cskh}   |   Trạng thái: {nc.get('ten_trang_thai')}\n"
            f"• Mục tiêu: {nc.get('muc_tieu_hoc_tap') or 'Chưa ghi chú'}"
            + (f"   |   Ghi chú tư vấn: {ghi_chu}" if ghi_chu else "")
        )
        self.nhan_chi_tiet.config(text=ct, fg=GD.MAU_CHU_CHINH)

    def _xem_chi_tiet_modal(self, nc: dict):
        if not nc:
            return
        self._khi_chon_dong(nc)
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Chi tiết nhu cầu — {nc['ma_nhu_cau']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Nhu cầu {nc['ma_nhu_cau']} — {nc.get('ten_hoc_vien_du_tuyen')}",
                 font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))
        hp = nc.get("hoc_phi_du_kien")
        cskh = (
            f"{nc['ten_nhan_vien_cskh']} ({nc['ma_nhan_vien_cskh']})"
            if nc.get("ten_nhan_vien_cskh")
            else (nc.get("ma_nhan_vien_cskh") or "Chưa phân công")
        )
        for nhan, gt in [
            ("Phụ huynh", f"{nc.get('ho_ten_phu_huynh') or '-'} ({nc.get('ma_phu_huynh') or '-'})"),
            ("Số điện thoại PH", nc.get("sdt_phu_huynh") or "-"),
            ("Email PH", nc.get("email_phu_huynh") or "-"),
            ("Địa chỉ", nc.get("dia_chi_phu_huynh") or "-"),
            ("Môn / Khối", f"{nc.get('ma_mon')} · {nc.get('ma_khoi')}"),
            ("Hình thức & Số buổi", f"{nc.get('ten_hinh_thuc')} ({nc.get('so_buoi_tuan')} buổi/tuần)"),
            ("Học phí dự kiến", f"{hp:,.0f} đ/buổi" if hp else "Chưa xác định"),
            ("Khung giờ mong muốn", nc.get("khung_gio_mong_muon") or "Linh hoạt"),
            ("Kênh tiếp nhận", nc.get("kenh_tiep_nhan") or "-"),
            ("CSKH phụ trách", cskh),
            ("Mục tiêu học tập", nc.get("muc_tieu_hoc_tap") or "Chưa ghi chú"),
            ("Lịch sử tư vấn", nc.get("ghi_chu_tu_van") or "Chưa có ghi chú"),
            ("Trạng thái", nc.get("ten_trang_thai") or nc.get("trang_thai")),
        ]:
            dong = tk.Frame(khung, bg=GD.MAU_CARD)
            dong.pack(fill=tk.X, pady=3)
            tk.Label(dong, text=f"{nhan}:", width=20, anchor=tk.W,
                     font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT)
            tk.Label(dong, text=str(gt), anchor=tk.W, wraplength=290, justify=tk.LEFT,
                     font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, fill=tk.X, expand=True)

        GD.tao_nut(khung, text="Đóng", icon="x", command=cs.destroy,
                   mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH, pady=8).pack(fill=tk.X, pady=(14, 0))
        GD.can_giua_cua_so(cs, 510)

    def _mo_form_tu_van(self, nc: dict, nhan_moi: bool = True):
        """Hiển thị đầy đủ SĐT & thông tin Phụ huynh để CSKH gọi tư vấn và ghi chú chăm sóc."""
        if not nc:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"{'Nhận tư vấn' if nhan_moi else 'Cập nhật ghi chú tư vấn'} — {nc['ma_nhu_cau']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            khung,
            text=f"{'Nhận phụ trách & Tư vấn' if nhan_moi else 'Cập nhật chăm sóc'} — {nc['ma_nhu_cau']}",
            font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 8))

        # Hộp thông tin liên hệ Phụ huynh nổi bật để CSKH xem & gọi trực tiếp
        hop_ph = tk.Frame(khung, bg="#F8FAFC", padx=14, pady=10, highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        hop_ph.pack(fill=tk.X, pady=(0, 10))
        tk.Label(hop_ph, text="THÔNG TIN LIÊN HỆ PHỤ HUYNH", font=(GD.FONT_CHINH, 9, "bold"),
                 fg="#1D4ED8", bg="#F8FAFC").pack(anchor=tk.W, pady=(0, 4))
        for k, v in [
            ("Phụ huynh:", f"{nc.get('ho_ten_phu_huynh') or '-'} ({nc.get('ma_phu_huynh') or '-'})"),
            ("Số điện thoại:", nc.get("sdt_phu_huynh") or "Chưa có SĐT"),
            ("Email / Địa chỉ:", f"{nc.get('email_phu_huynh') or '-'}  |  {nc.get('dia_chi_phu_huynh') or '-'}"),
            ("Học viên / Môn:", f"{nc.get('ten_hoc_vien_du_tuyen')} — {nc.get('ma_mon')} ({nc.get('ma_khoi')}), {nc.get('so_buoi_tuan')} buổi/tuần"),
            ("Khung giờ / Mục tiêu:", f"{nc.get('khung_gio_mong_muon') or 'Linh hoạt'} | {nc.get('muc_tieu_hoc_tap') or '-'}"),
        ]:
            h = tk.Frame(hop_ph, bg="#F8FAFC", pady=1)
            h.pack(fill=tk.X)
            tk.Label(h, text=k, width=18, anchor=tk.W, font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_PHU, bg="#F8FAFC").pack(side=tk.LEFT)
            tk.Label(
                h, text=v, anchor=tk.W, wraplength=320, justify=tk.LEFT,
                font=(GD.FONT_CHINH, 10, "bold" if "điện thoại" in k else "normal"),
                fg="#0F766E" if "điện thoại" in k else GD.MAU_CHU_CHINH, bg="#F8FAFC",
            ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        if nc.get("ghi_chu_tu_van"):
            tk.Label(khung, text="Lịch sử ghi chú trước đó:", font=(GD.FONT_CHINH, 9, "bold"),
                     fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(4, 2))
            hop_cu = tk.Text(khung, height=3, font=(GD.FONT_CHINH, 9), bg="#F8FAFC", fg=GD.MAU_CHU_PHU, relief=tk.SOLID, bd=1, padx=8, pady=4)
            hop_cu.insert("1.0", nc["ghi_chu_tu_van"])
            hop_cu.configure(state="disabled")
            hop_cu.pack(fill=tk.X, pady=(0, 8))

        tk.Label(
            khung,
            text="Ghi chú nội dung gọi / trao đổi với Phụ huynh (tùy chọn khi mới nhận):",
            font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W)
        o_ghi_chu = tk.Text(khung, height=4, font=(GD.FONT_CHINH, 10), relief=tk.SOLID, bd=1, padx=8, pady=6)
        o_ghi_chu.pack(fill=tk.X, pady=(4, 12))

        def _luu():
            ghi_chu = o_ghi_chu.get("1.0", tk.END).strip()
            if not nhan_moi and not ghi_chu:
                messagebox.showwarning("Thiếu nội dung", "Vui lòng nhập nội dung ghi chú tư vấn mới.", parent=cs)
                return
            kq = self._controller.cap_nhat_trang_thai_nhu_cau(nc["ma_nhu_cau"], "dang_tu_van", ghi_chu)
            if kq["thanh_cong"]:
                messagebox.showinfo(
                    "Thành công",
                    f"Đã chuyển {nc['ma_nhu_cau']} sang Đang Tư Vấn và ghi nhận CSKH phụ trách." if nhan_moi else kq["thong_bao"],
                    parent=cs,
                )
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(
            khung,
            text="Xác Nhận Nhận Tư Vấn" if nhan_moi else "Lưu Ghi Chú Tư Vấn",
            icon="phone" if nhan_moi else "check",
            command=_luu,
            mau_nen="#B45309" if nhan_moi else GD.MAU_TIM_CHINH,
            mau_chu=GD.MAU_CHU_TRANG,
            pady=10,
        ).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 520)

    def _mo_form_huy_nhu_cau(self, nc: dict):
        if not nc:
            return
        cs = tk.Toplevel(self._khung_cha)
        cs.title(f"Hủy nhu cầu — {nc['ma_nhu_cau']}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=22, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            khung,
            text=f"Đánh dấu Không thành công — {nc['ma_nhu_cau']} ({nc.get('ho_ten_phu_huynh') or '-'})",
            font=(GD.FONT_CHINH, 11, "bold"), fg="#DC2626", bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 8))
        tk.Label(khung, text="Lý do hủy / Phụ huynh từ chối (tùy chọn):",
                 font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ly_do = ttk.Entry(khung)
        o_ly_do.pack(fill=tk.X, pady=(4, 14))

        def _xac_nhan():
            ly_do = o_ly_do.get().strip()
            ghi_chu = f"Hủy nhu cầu: {ly_do}" if ly_do else None
            kq = self._controller.cap_nhat_trang_thai_nhu_cau(nc["ma_nhu_cau"], "khong_thanh_cong", ghi_chu)
            if kq["thanh_cong"]:
                messagebox.showinfo("Đã hủy", kq["thong_bao"], parent=cs)
                cs.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cs)

        GD.tao_nut(khung, text="Xác Nhận Hủy Nhu Cầu", icon="x", command=_xac_nhan,
                   mau_nen="#DC2626", mau_chu=GD.MAU_CHU_TRANG, pady=9).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 450)

    def _cap_nhat_trang_thai(self, nc: dict, trang_thai_moi: str):
        if not nc:
            return
        if trang_thai_moi == "khong_thanh_cong":
            if not messagebox.askyesno("Xác nhận hủy", f"Bạn có chắc muốn hủy nhu cầu {nc['ma_nhu_cau']} ({nc.get('ten_hoc_vien_du_tuyen')})?"):
                return
        kq = self._controller.cap_nhat_trang_thai_nhu_cau(nc["ma_nhu_cau"], trang_thai_moi)
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])

    def _mo_form_tiep_nhan_inline(self):
        """Mở form tiếp nhận nhu cầu nhúng trực tiếp trong vùng nội dung."""
        for widget in self._khung_cha.winfo_children():
            widget.destroy()
        tk.Label(
            self._khung_cha,
            text="➕  Tiếp nhận nhu cầu học mới",
            font=(GD.FONT_CHINH, 17, "bold"),
            fg=GD.MAU_CHU_CHINH, bg=GD.MAU_NEN,
        ).pack(anchor=tk.W, pady=(0, 14))

        from client.views.cskh.man_hinh_tiep_nhan import ManHinhTiepNhanNhuCau

        def _quay_lai_ds():
            for w in self._khung_cha.winfo_children():
                w.destroy()
            tk.Label(
                self._khung_cha, text="📋  Tiếp nhận nhu cầu học",
                font=(GD.FONT_CHINH, 17, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_NEN,
            ).pack(anchor=tk.W, pady=(0, 14))
            self._xay_dung_giao_dien()
            self.tai_du_lieu()

        form = ManHinhTiepNhanNhuCau(self._khung_cha, self._ket_noi, ham_chuyen_danh_sach=_quay_lai_ds)
        form.tai_du_lieu()

    def _mo_form_cap_nhat(self, nc: dict):
        if not nc:
            return
        ds_mon = self._controller.lay_danh_muc_mon().get("du_lieu") or []
        ds_khoi = self._controller.lay_danh_muc_khoi().get("du_lieu") or []

        cua_so = tk.Toplevel(self._khung_cha)
        cua_so.title(f"Cập nhật Nhu cầu — {nc['ma_nhu_cau']}")
        cua_so.configure(bg=GD.MAU_CARD)
        cua_so.grab_set()

        khung = tk.Frame(cua_so, bg=GD.MAU_CARD, padx=24, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(khung, text=f"Cập nhật nhu cầu {nc['ma_nhu_cau']}",
                 font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 12))

        tk.Label(khung, text="Tên học viên dự tuyển (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_ten = ttk.Entry(khung)
        o_ten.insert(0, nc.get("ten_hoc_vien_du_tuyen") or "")
        o_ten.pack(fill=tk.X, pady=(2, 8))

        khung_2 = tk.Frame(khung, bg=GD.MAU_CARD)
        khung_2.pack(fill=tk.X, pady=(0, 8))
        cb_khoi = ttk.Combobox(khung_2, values=[k["ma_khoi"] for k in ds_khoi], state="readonly", width=18)
        cb_khoi.set(nc.get("ma_khoi") or "")
        cb_khoi.pack(side=tk.LEFT, padx=(0, 8))
        cb_mon = ttk.Combobox(khung_2, values=[m["ma_mon"] for m in ds_mon], state="readonly", width=18)
        cb_mon.set(nc.get("ma_mon") or "")
        cb_mon.pack(side=tk.LEFT)

        tk.Label(khung, text="Hình thức học & Số buổi/tuần", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        khung_3 = tk.Frame(khung, bg=GD.MAU_CARD)
        khung_3.pack(fill=tk.X, pady=(2, 8))
        cb_ht = ttk.Combobox(khung_3, values=["tai_trung_tam", "1_kem_1", "online"], state="readonly", width=20)
        ht_nc = nc.get("hinh_thuc_hoc") or "tai_trung_tam"
        cb_ht.set("tai_trung_tam" if ht_nc == "nhom_nho" else ht_nc)
        cb_ht.pack(side=tk.LEFT, padx=(0, 8))
        o_sb = ttk.Entry(khung_3, width=10)
        o_sb.insert(0, str(nc.get("so_buoi_tuan") or 2))
        o_sb.pack(side=tk.LEFT)

        tk.Label(khung, text="Khung giờ mong muốn", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_kg = ttk.Entry(khung)
        o_kg.insert(0, nc.get("khung_gio_mong_muon") or "")
        o_kg.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Học phí dự kiến (VNĐ/buổi)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_hp = ttk.Entry(khung)
        o_hp.insert(0, str(int(nc.get("hoc_phi_du_kien") or 160000)))
        o_hp.pack(fill=tk.X, pady=(2, 8))

        tk.Label(khung, text="Mục tiêu học tập", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_mt = ttk.Entry(khung)
        o_mt.insert(0, nc.get("muc_tieu_hoc_tap") or "")
        o_mt.pack(fill=tk.X, pady=(2, 14))

        def _luu():
            ten = o_ten.get().strip()
            if not ten:
                messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Tên học viên dự tuyển!", parent=cua_so)
                return
            try:
                sb = int(o_sb.get().strip())
                hp = float(o_hp.get().strip())
                if sb <= 0 or hp <= 0:
                    raise ValueError
                du_lieu = {
                    "ma_nhu_cau": nc["ma_nhu_cau"],
                    "ten_hoc_vien_du_tuyen": ten,
                    "ma_khoi": cb_khoi.get(),
                    "ma_mon": cb_mon.get(),
                    "hinh_thuc_hoc": cb_ht.get(),
                    "so_buoi_tuan": sb,
                    "khung_gio_mong_muon": o_kg.get().strip(),
                    "hoc_phi_du_kien": hp,
                    "muc_tieu_hoc_tap": o_mt.get().strip(),
                }
            except ValueError:
                messagebox.showwarning("Sai định dạng", "Số buổi và học phí phải là số dương!", parent=cua_so)
                return
            kq = self._controller.cap_nhat_thong_tin_nhu_cau(du_lieu)
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cua_so)
                cua_so.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cua_so)

        GD.tao_nut(khung, text="Lưu Cập Nhật", icon="check", command=_luu, pady=10).pack(fill=tk.X)
        GD.can_giua_cua_so(cua_so, 480)

    def _mo_form_chot_dang_ky(self, nc: dict):
        """Xử lý kết quả tư vấn -> Chốt hợp đồng đăng ký nhập học."""
        if not nc:
            return
        if nc.get("trang_thai") == "da_chot":
            messagebox.showinfo("Đã chốt", f"Nhu cầu {nc['ma_nhu_cau']} đã được chốt hợp đồng trước đó.")
            return

        cua_so = tk.Toplevel(self._khung_cha)
        cua_so.title(f"Xử lý kết quả tư vấn & Chốt ĐK — {nc['ma_nhu_cau']}")
        cua_so.configure(bg=GD.MAU_CARD)
        cua_so.grab_set()

        khung = tk.Frame(cua_so, bg=GD.MAU_CARD, padx=24, pady=18)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            khung,
            text=f"Học viên: {nc['ten_hoc_vien_du_tuyen']} ({nc['ma_mon']} - {nc['ma_khoi']})",
            font=(GD.FONT_CHINH, 11, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 2))
        tk.Label(
            khung,
            text=f"Phụ huynh: {nc.get('ho_ten_phu_huynh') or nc.get('ma_phu_huynh')} · SĐT: {nc.get('sdt_phu_huynh') or '-'}",
            font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 12))

        tk.Label(khung, text="Mức học phí thỏa thuận (VNĐ/buổi) (*)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_phi = ttk.Entry(khung)
        o_phi.insert(0, str(int(nc.get("hoc_phi_du_kien") or 160000)))
        o_phi.pack(fill=tk.X, pady=(2, 10))

        tk.Label(khung, text="Số buổi/tuần", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_buoi = ttk.Entry(khung)
        o_buoi.insert(0, str(nc.get("so_buoi_tuan") or 2))
        o_buoi.pack(fill=tk.X, pady=(2, 10))

        tk.Label(khung, text="Trường học hiện tại (nếu tạo HV mới)", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_truong = ttk.Entry(khung)
        o_truong.pack(fill=tk.X, pady=(2, 10))

        tk.Label(khung, text="Điều khoản cam kết", font=(GD.FONT_CHINH, 9, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
        o_cam_ket = ttk.Entry(khung)
        o_cam_ket.insert(0, "Cam kết theo đúng lộ trình đào tạo trung tâm")
        o_cam_ket.pack(fill=tk.X, pady=(2, 16))

        def _xac_nhan_chot():
            try:
                muc_phi = float(o_phi.get().strip())
                so_buoi = int(o_buoi.get().strip())
                if muc_phi <= 0 or so_buoi <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Sai định dạng", "Mức phí và số buổi phải là số dương!", parent=cua_so)
                return

            du_lieu = {
                "ma_nhu_cau": nc["ma_nhu_cau"],
                "muc_phi_thoa_thuan": muc_phi,
                "so_buoi_tuan": so_buoi,
                "truong_hoc": o_truong.get().strip(),
                "dieu_khoan_cam_ket": o_cam_ket.get().strip(),
            }
            kq = self._controller.chot_va_tao_dang_ky(du_lieu)
            if kq["thanh_cong"]:
                messagebox.showinfo("Chốt thành công", kq["thong_bao"], parent=cua_so)
                cua_so.destroy()
                self.tai_du_lieu()
            else:
                messagebox.showerror("Lỗi", kq["thong_bao"], parent=cua_so)

        GD.tao_nut(
            khung, text="Xác Nhận Chốt & Tạo Hợp Đồng", icon="check", command=_xac_nhan_chot,
            mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, pady=10,
        ).pack(fill=tk.X)
        GD.can_giua_cua_so(cua_so, 470)
