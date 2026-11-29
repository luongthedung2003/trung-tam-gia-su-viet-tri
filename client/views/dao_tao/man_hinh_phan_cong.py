# =============================================================================
# CLIENT VIEW: PHÂN CÔNG GIA SƯ - MAN_HINH_PHAN_CONG.PY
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


class ManHinhPhanCong:
    """Màn hình Phân công gia sư của Phòng Đào Tạo (lọc lớp chưa có gia sư & nút thao tác trong hàng)."""

    NHAN_TRANG_THAI_PC = {
        "de_xuat_cho_xac_nhan": "Chờ GS xác nhận",
        "gia_su_tu_choi": "Gia sư từ chối",
        "dang_phu_trach": "Đang phụ trách",
        "da_ket_thuc": "Đã kết thúc",
    }

    def __init__(self, khung_cha: tk.Frame, ket_noi):
        self._khung_cha = khung_cha
        self._controller = DaoTaoController(ket_noi)
        self._ds_lop: list[dict] = []
        self._ds_lop_can_pc: list[dict] = []
        self._ds_phan_cong: list[dict] = []
        self._ds_gs_phu_hop: list[dict] = []
        self._xay_dung_giao_dien()

    def _xay_dung_giao_dien(self):
        khung_cc = tk.Frame(
            self._khung_cha, bg=GD.MAU_CARD, padx=16, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        khung_cc.pack(fill=tk.X, pady=(0, 12))

        tk.Label(khung_cc, text="Lớp cần phân công:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(0, 6))
        self.cb_lop = ttk.Combobox(khung_cc, state="readonly", width=34)
        self.cb_lop.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_lop.bind("<<ComboboxSelected>>", lambda _e: self._tim_gia_su())

        tk.Label(khung_cc, text="Trạng thái PC:", font=(GD.FONT_CHINH, 9, "bold"),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(side=tk.LEFT, padx=(4, 6))
        self.cb_loc_pc = ttk.Combobox(
            khung_cc,
            values=["Tất cả", "de_xuat_cho_xac_nhan", "dang_phu_trach", "gia_su_tu_choi", "da_ket_thuc"],
            state="readonly", width=20,
        )
        self.cb_loc_pc.set("Tất cả")
        self.cb_loc_pc.pack(side=tk.LEFT, padx=(0, 10))
        self.cb_loc_pc.bind("<<ComboboxSelected>>", lambda _e: self._ap_dung_bang_pc())

        GD.tao_nut(
            khung_cc, text="Làm mới", icon="refresh", command=self.tai_du_lieu,
            mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=6,
        ).pack(side=tk.LEFT)

        self.nhan_tt = tk.Label(khung_cc, text="", font=(GD.FONT_CHINH, 9, "bold"),
                                fg=GD.MAU_XANH_LA, bg=GD.MAU_CARD)
        self.nhan_tt.pack(side=tk.RIGHT)

        pan = tk.PanedWindow(self._khung_cha, orient=tk.VERTICAL, bg=GD.MAU_NEN,
                             sashwidth=6, sashrelief=tk.FLAT)
        pan.pack(fill=tk.BOTH, expand=True)

        # Khối 1: Gia sư phù hợp theo môn & khối
        card_gs = tk.Frame(
            pan, bg=GD.MAU_CARD, padx=14, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        self.nhan_gs_td = tk.Label(
            card_gs, text="🎓 Gia sư phù hợp cho lớp chưa có giáo viên phụ trách",
            font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD,
        )
        self.nhan_gs_td.pack(anchor=tk.W, pady=(0, 6))

        cot_gs = [
            {"ten": "Mã GS", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Họ và tên Gia sư", "weight": 2, "minsize": 170, "anchor": tk.W},
            {"ten": "Trình độ", "weight": 1, "minsize": 120, "anchor": tk.W},
            {"ten": "KN (năm)", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "CSAT TB", "weight": 0, "minsize": 75, "anchor": tk.CENTER},
            {"ten": "Số điện thoại", "weight": 1, "minsize": 110, "anchor": tk.CENTER},
        ]
        self.bang_gs = BangCoHanhDong(
            card_gs,
            cot_cau_hinh=cot_gs,
            cac_nut=[
                {
                    "text": "Gửi ĐX", "icon": "send",
                    "mau_nen": "#FEF3C7", "mau_chu": "#B45309",
                    "hien_khi": lambda gs: not self._gs_da_co_cho_lop(gs["ma_gia_su"]),
                    "on_click": lambda _i, gs: self._thuc_hien_phan_cong(gs, "de_xuat_cho_xac_nhan"),
                },
            ],
            on_bam_nut=lambda _i, gs: self._thuc_hien_phan_cong(gs, "de_xuat_cho_xac_nhan"),
            rong_thao_tac=130,
        )
        self.bang_gs.pack(fill=tk.BOTH, expand=True)
        pan.add(card_gs, minsize=210)

        # Khối 2: Lịch sử & Trạng thái Phân công
        card_pc = tk.Frame(
            pan, bg=GD.MAU_CARD, padx=14, pady=12,
            highlightbackground=GD.MAU_VIEN, highlightthickness=1,
        )
        tk.Label(card_pc, text="📋 Danh sách Phân công & Đề xuất nhận lớp",
                 font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 6))

        cot_pc = [
            {"ten": "ID", "weight": 0, "minsize": 45, "anchor": tk.CENTER},
            {"ten": "Mã lớp", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Tên lớp học", "weight": 2, "minsize": 190, "anchor": tk.W},
            {"ten": "Mã GS", "weight": 0, "minsize": 70, "anchor": tk.CENTER},
            {"ten": "Gia sư phụ trách", "weight": 2, "minsize": 150, "anchor": tk.W},
            {"ten": "Thù lao", "weight": 1, "minsize": 95, "anchor": tk.CENTER},
            {"ten": "Ngày chính thức", "weight": 1, "minsize": 105, "anchor": tk.CENTER},
            {"ten": "Trạng thái", "weight": 1, "minsize": 125, "anchor": tk.CENTER},
        ]
        self.bang_pc = BangCoHanhDong(
            card_pc,
            cot_cau_hinh=cot_pc,
            cac_nut=[
                {
                    "text": "Hủy ĐX", "icon": "x",
                    "mau_nen": "#FEE2E2", "mau_chu": "#DC2626",
                    "hien_khi": lambda pc: pc.get("trang_thai") == "de_xuat_cho_xac_nhan",
                    "on_click": lambda _i, pc: self._ket_thuc_pc(pc, la_huy_dx=True),
                },
                {
                    "text": "Kết thúc PC", "icon": "lock",
                    "mau_nen": "#FEF3C7", "mau_chu": "#B45309",
                    "hien_khi": lambda pc: pc.get("trang_thai") == "dang_phu_trach",
                    "on_click": lambda _i, pc: self._ket_thuc_pc(pc, la_huy_dx=False),
                },
            ],
            rong_thao_tac=155,
        )
        self.bang_pc.pack(fill=tk.BOTH, expand=True)
        pan.add(card_pc, minsize=210)

    def _gs_da_co_cho_lop(self, ma_gia_su: str) -> bool:
        lop = self._lay_lop_chon()
        if not lop:
            return True
        return any(
            pc.get("ma_lop") == lop["ma_lop"]
            and pc.get("ma_gia_su") == ma_gia_su
            and pc.get("trang_thai") in ("de_xuat_cho_xac_nhan", "dang_phu_trach")
            for pc in self._ds_phan_cong
        )

    def tai_du_lieu(self):
        self.nhan_tt.config(text="⏳ Đang tải...", fg=GD.MAU_CAM)

        def _tai():
            kq_lop = self._controller.lay_danh_sach_lop()
            kq_pc = self._controller.lay_danh_sach_phan_cong()
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat(kq_lop, kq_pc))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat(self, kq_lop: dict, kq_pc: dict):
        if not self._khung_cha.winfo_exists():
            return
        truoc = self.cb_lop.get().split(" - ")[0] if self.cb_lop.get() else None
        self._ds_lop = kq_lop.get("du_lieu") or []
        self._ds_phan_cong = kq_pc.get("du_lieu") or []

        lop_da_co_gs = {
            pc["ma_lop"] for pc in self._ds_phan_cong if pc.get("trang_thai") == "dang_phu_trach"
        }
        self._ds_lop_can_pc = [
            l for l in self._ds_lop
            if l.get("trang_thai") in ("cho_mo_lop", "dang_hoc") and l["ma_lop"] not in lop_da_co_gs
        ]

        self.cb_lop["values"] = [
            f"{l['ma_lop']} - {l['ten_lop']} ({l['ma_mon']} · {l['ma_khoi']} · {l.get('ten_hinh_thuc') or l.get('hinh_thuc_hoc') or 'Tại TT'})"
            for l in self._ds_lop_can_pc
        ]
        if self._ds_lop_can_pc:
            idx = next((i for i, l in enumerate(self._ds_lop_can_pc) if l["ma_lop"] == truoc), 0)
            self.cb_lop.current(idx)
            self._tim_gia_su()
        else:
            self.cb_lop.set("")
            self.bang_gs.nap_du_lieu([])
            self.nhan_gs_td.config(
                text="✓ Các lớp đang hoạt động đều đã có gia sư phụ trách (nếu đổi gia sư, kết thúc PC ở bảng dưới).",
                fg=GD.MAU_XANH_LA,
            )

        self._ap_dung_bang_pc()

    def _ap_dung_bang_pc(self):
        loc = self.cb_loc_pc.get()
        ds_loc = [pc for pc in self._ds_phan_cong if loc == "Tất cả" or pc.get("trang_thai") == loc]
        self.bang_pc.nap_du_lieu(
            ds_loc,
            row_ids=[pc["ma_phan_cong"] for pc in ds_loc],
            values_fn=lambda pc: (
                pc["ma_phan_cong"],
                pc["ma_lop"],
                pc["ten_lop"],
                pc["ma_gia_su"],
                pc["ho_ten_gia_su"],
                f"{pc['muc_thu_lao_thoa_thuan']:,.0f} đ",
                pc.get("ngay_phan_cong_chinh_thuc") or "-",
                self.NHAN_TRANG_THAI_PC.get(pc.get("trang_thai"), pc.get("trang_thai") or "-"),
            ),
        )
        self.nhan_tt.config(
            text=f"✓ {len(self._ds_lop_can_pc)} lớp chờ phân công | {len(ds_loc)}/{len(self._ds_phan_cong)} phân công",
            fg=GD.MAU_XANH_LA,
        )

    def _lay_lop_chon(self) -> dict | None:
        idx = self.cb_lop.current()
        if idx < 0 or idx >= len(self._ds_lop_can_pc):
            return None
        return self._ds_lop_can_pc[idx]

    def _tim_gia_su(self):
        lop = self._lay_lop_chon()
        if not lop:
            return
        self.nhan_gs_td.config(
            text=f"⏳ Đang tìm gia sư cho {lop['ten_lop']} ({lop['ma_mon']} · {lop['ma_khoi']})...",
            fg=GD.MAU_CAM,
        )

        def _tai():
            kq = self._controller.tim_gia_su_phu_hop(lop["ma_mon"], lop["ma_khoi"], lop["ma_lop"])
            try:
                self._khung_cha.after(0, lambda: self._cap_nhat_gs(lop, kq))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_tai, daemon=True).start()

    def _cap_nhat_gs(self, lop: dict, kq: dict):
        if not self._khung_cha.winfo_exists():
            return
        lop_hien_tai = self._lay_lop_chon()
        if not lop_hien_tai or lop_hien_tai["ma_lop"] != lop["ma_lop"]:
            return
        self._ds_gs_phu_hop = kq.get("du_lieu") or []
        self.nhan_gs_td.config(
            text=f"🎓 Gia sư phù hợp với lớp {lop['ten_lop']} ({lop['ma_mon']} · {lop['ma_khoi']}) — Tìm thấy: {len(self._ds_gs_phu_hop)} GS",
            fg=GD.MAU_TIM_CHINH,
        )
        self.bang_gs.nap_du_lieu(
            self._ds_gs_phu_hop,
            row_ids=[gs["ma_gia_su"] for gs in self._ds_gs_phu_hop],
            values_fn=lambda gs: (
                gs["ma_gia_su"],
                gs["ho_ten_gia_su"],
                gs.get("trinh_do") or "-",
                gs.get("kinh_nghiem_nam") or 0,
                gs.get("diem_danh_gia_tb") or 0,
                gs.get("so_dien_thoai") or "-",
            ),
        )

    def _thuc_hien_phan_cong(self, gs: dict, trang_thai: str):
        lop = self._lay_lop_chon()
        if not lop or not gs:
            return
        ten_td = "gửi đề xuất nhận lớp tới" if trang_thai == "de_xuat_cho_xac_nhan" else "phân công chính thức"
        if not messagebox.askyesno(
            "Xác nhận",
            f"Bạn muốn {ten_td} gia sư {gs['ho_ten_gia_su']} ({gs['ma_gia_su']}) "
            f"cho lớp {lop['ten_lop']} ({lop['ma_lop']}) với thù lao {lop['don_gia_thu_lao_gs']:,.0f} đ/ca?",
        ):
            return
        kq = self._controller.tao_phan_cong_gia_su({
            "ma_lop": lop["ma_lop"],
            "ma_gia_su": gs["ma_gia_su"],
            "muc_thu_lao_thoa_thuan": lop["don_gia_thu_lao_gs"],
            "trang_thai": trang_thai,
        })
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Không thể thực hiện", kq["thong_bao"])

    def _ket_thuc_pc(self, pc: dict, la_huy_dx: bool = False):
        if not pc:
            return
        dong_hoi = (
            f"Hủy đề xuất nhận lớp #{pc['ma_phan_cong']} gửi gia sư {pc['ho_ten_gia_su']}?"
            if la_huy_dx
            else f"Kết thúc phân công #{pc['ma_phan_cong']} của gia sư {pc['ho_ten_gia_su']} tại lớp {pc['ten_lop']}?\n\n(Sau khi kết thúc, lớp sẽ xuất hiện lại ở mục 'Lớp cần phân công' để gán gia sư mới.)"
        )
        if not messagebox.askyesno("Xác nhận", dong_hoi):
            return
        kq = self._controller.ket_thuc_phan_cong(int(pc["ma_phan_cong"]))
        if kq["thanh_cong"]:
            messagebox.showinfo("Thành công", kq["thong_bao"])
            self.tai_du_lieu()
        else:
            messagebox.showerror("Lỗi", kq["thong_bao"])
