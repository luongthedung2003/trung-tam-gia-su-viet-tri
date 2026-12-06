# =============================================================================
# CLIENT VIEW: MÀN HÌNH CHÍNH - CLIENT/VIEWS/DUNG_CHUNG/MAN_HINH_CHINH.PY
# Mô tả: Giao diện Dashboard Light Theme (Sidebar trắng + Topbar trắng + Cards).
# =============================================================================

import tkinter as tk
from tkinter import messagebox
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from common import giao_thuc as GT
from common.cau_hinh import (
    MA_TRAN_PHAN_QUYEN_MAC_DINH,
    TEN_UNG_DUNG,
    THU_TU_MUC_QUYEN,
    VAI_TRO_NOI_BO,
    du_quyen_ma_tran,
    trich_xuat_quyen_vai_tro,
)
from client.models.phien_dang_nhap import PhienDangNhap
from client.utils import giao_dien as GD
from client.utils.bieu_tuong import lay_icon
from client.utils.bang_hanh_dong import BangCoHanhDong
from client.utils.dieu_huong_thong_bao import xac_dinh_menu_tu_thong_bao


class ManHinhChinh:
    """
    Màn hình Dashboard chính phân quyền theo vai trò — Giao diện Sáng hiện đại.
    """

    CAU_TRUC_MENU_THEO_VAI_TRO = {
        "admin": [
            "Tổng quan",
            ("Quản trị hệ thống", ["Tài khoản", "Vai trò & phân quyền", "Nhật ký hệ thống", "Cấu hình hệ thống"]),
            ("Điều hành & Thống kê", [
                "Dashboard điều hành",
                "Biểu đồ Học viên theo Khối",
                "Biểu đồ Gia sư theo Trình độ",
                "Biểu đồ Lớp học theo Môn",
                "Biểu đồ Hoạt động giảng dạy",
                "Biểu đồ Học phí & Công nợ",
                "Biểu đồ Thù lao gia sư",
                "Biểu đồ Hiệu suất Gia sư",
                "Biểu đồ Tình hình phân công",
            ]),
            ("Tuyển sinh & CSKH", ["Danh sách nhu cầu", "Thêm nhu cầu mới", "Xác nhận đăng ký", "Hồ sơ phụ huynh & HV"]),
            ("Đào tạo & Lớp học", [
                "Học viên", "Khối / Cấp độ", "Môn học",
                "Học viên chờ xếp lớp", "Lớp học", "Học viên trong lớp", "Thay đổi lớp",
                "Lịch học cố định & Phòng học", "Buổi học & Nghỉ / Dạy bù", "Yêu cầu nghỉ / dạy bù",
                "Theo dõi học tập", "Thông báo học tập", "Lịch khả dụng", "Phân công gia sư",
            ]),
            ("Quản lý Gia sư", ["Ứng viên gia sư", "Hồ sơ gia sư", "Chuyên môn gia sư", "Hiệu suất gia sư"]),
            ("Tài chính & Kế toán", [
                "Khoản phải thu & Phiếu thu", "Lịch sử thanh toán", "Quản lý mức học phí", "Công nợ",
                "Tổng hợp & Tính thù lao", "Lịch sử chi trả & Thanh toán", "Đơn giá thù lao theo lớp", "Đối soát Thu - Chi",
            ]),
        ],
        "giam_doc": [
            "Tổng quan",
            "Dashboard điều hành",
            ("Thống kê & biểu đồ quản trị", [
                "Biểu đồ Học viên theo Khối",
                "Biểu đồ Gia sư theo Trình độ",
                "Biểu đồ Lớp học theo Môn",
                "Biểu đồ Hoạt động giảng dạy",
                "Biểu đồ Học phí & Công nợ",
                "Biểu đồ Thù lao gia sư",
                "Biểu đồ Hiệu suất Gia sư",
                "Biểu đồ Tình hình phân công",
            ]),
        ],
        "cskh": [
            "Tổng quan",
            ("Tiếp nhận nhu cầu học", ["Danh sách nhu cầu", "Thêm nhu cầu mới"]),
            "Xác nhận đăng ký",
            "Hồ sơ phụ huynh & HV",
        ],
        "dao_tao": [
            "Tổng quan",
            "Học viên",
            ("Danh mục đào tạo", ["Khối / Cấp độ", "Môn học"]),
            ("Quản lý lớp học", ["Học viên chờ xếp lớp", "Lớp học", "Học viên trong lớp", "Thay đổi lớp"]),
            ("Lịch học & buổi học", ["Lịch học cố định & Phòng học", "Buổi học & Nghỉ / Dạy bù", "Yêu cầu nghỉ / dạy bù"]),
            "Theo dõi học tập",
            "Thông báo học tập",
            "Lịch khả dụng",
            "Phân công gia sư",
        ],
        "qlgs": [
            "Tổng quan",
            "Ứng viên gia sư",
            "Hồ sơ gia sư",
            "Chuyên môn gia sư",
            "Hiệu suất gia sư",
        ],
        "ke_toan": [
            "Tổng quan",
            ("Học phí", ["Khoản phải thu & Phiếu thu", "Lịch sử thanh toán", "Quản lý mức học phí"]),
            "Công nợ",
            ("Thù lao gia sư", ["Tổng hợp & Tính thù lao", "Lịch sử chi trả & Thanh toán", "Đơn giá thù lao theo lớp"]),
            "Đối soát Thu - Chi",
        ],
        "gia_su": [
            "Tổng quan",
            ("Hồ sơ của tôi", ["Thông tin cá nhân", "Cập nhật / Bổ sung hồ sơ", "Lịch khả dụng của tôi"]),
            "Đề xuất nhận lớp",
            "Lớp của tôi",
            ("Lịch dạy & buổi dạy", ["Lịch dạy theo tuần", "Buổi dạy & Điểm danh", "Lịch nghỉ / Dạy bù"]),
            "Thù lao",
            "Hiệu suất của tôi",
            "Thông báo",
        ],
        "phu_huynh": [
            "Tổng quan",
            "Tuyển sinh & Gửi nhu cầu",
            "Lớp học của học viên",
            "Thời khóa biểu",
            "Kết quả học tập",
            ("Học phí", ["Khoản phải đóng & Công nợ", "Lịch sử thanh toán"]),
            "Thông báo",
        ],
        "hoc_vien": [
            "Tổng quan",
            "Lớp học của tôi",
            "Thời khóa biểu",
            "Kết quả học tập",
            "Thông báo",
        ],
    }

    MENU_THEO_VAI_TRO = {
        vt: [con for muc in ds for con in (muc[1] if isinstance(muc, tuple) else [muc])]
        for vt, ds in CAU_TRUC_MENU_THEO_VAI_TRO.items()
    }

    MENU_TO_CHUC_NANG = {
        "Tài khoản": ("quan_tri_he_thong", "VIEW"),
        "Vai trò & phân quyền": ("quan_tri_he_thong", "VIEW"),
        "Nhật ký hệ thống": ("quan_tri_he_thong", "VIEW"),
        "Cấu hình hệ thống": ("quan_tri_he_thong", "VIEW"),
        "Dashboard điều hành": ("dieu_hanh_bieu_do", "VIEW"),
        "Biểu đồ Học viên theo Khối": ("dieu_hanh_bieu_do", "VIEW"),
        "Biểu đồ Gia sư theo Trình độ": ("dieu_hanh_bieu_do", "VIEW"),
        "Biểu đồ Lớp học theo Môn": ("dieu_hanh_bieu_do", "VIEW"),
        "Biểu đồ Hoạt động giảng dạy": ("dieu_hanh_bieu_do", "VIEW"),
        "Biểu đồ Học phí & Công nợ": ("dieu_hanh_bieu_do", "VIEW"),
        "Biểu đồ Thù lao gia sư": ("dieu_hanh_bieu_do", "VIEW"),
        "Biểu đồ Hiệu suất Gia sư": ("dieu_hanh_bieu_do", "VIEW"),
        "Biểu đồ Tình hình phân công": ("dieu_hanh_bieu_do", "VIEW"),
        "Danh sách nhu cầu": ("tuyen_sinh_dang_ky", "VIEW"),
        "Thêm nhu cầu mới": ("tuyen_sinh_dang_ky", "EDIT"),
        "Xác nhận đăng ký": ("tuyen_sinh_dang_ky", "VIEW"),
        "Tuyển sinh & Gửi nhu cầu": ("tuyen_sinh_dang_ky", "VIEW"),
        "Hồ sơ phụ huynh & HV": ("ho_so_ph_hv", "VIEW"),
        "Học viên": ("ho_so_ph_hv", "VIEW"),
        "Ứng viên gia sư": ("tuyen_dung_qlgs", "VIEW"),
        "Hồ sơ gia sư": ("tuyen_dung_qlgs", "VIEW"),
        "Chuyên môn gia sư": ("tuyen_dung_qlgs", "VIEW"),
        "Hiệu suất gia sư": ("tuyen_dung_qlgs", "VIEW"),
        "Lịch khả dụng": ("tuyen_dung_qlgs", "VIEW"),
        "Thông tin cá nhân": ("tuyen_dung_qlgs", "VIEW"),
        "Cập nhật / Bổ sung hồ sơ": ("tuyen_dung_qlgs", "VIEW"),
        "Lịch khả dụng của tôi": ("tuyen_dung_qlgs", "VIEW"),
        "Hiệu suất của tôi": ("tuyen_dung_qlgs", "VIEW"),
        "Khối / Cấp độ": ("quan_ly_lop_xep_lop", "VIEW"),
        "Môn học": ("quan_ly_lop_xep_lop", "VIEW"),
        "Học viên chờ xếp lớp": ("quan_ly_lop_xep_lop", "VIEW"),
        "Lớp học": ("quan_ly_lop_xep_lop", "VIEW"),
        "Học viên trong lớp": ("quan_ly_lop_xep_lop", "VIEW"),
        "Thay đổi lớp": ("quan_ly_lop_xep_lop", "VIEW"),
        "Lớp của tôi": ("quan_ly_lop_xep_lop", "VIEW"),
        "Lớp học của học viên": ("quan_ly_lop_xep_lop", "VIEW"),
        "Lớp học của tôi": ("quan_ly_lop_xep_lop", "VIEW"),
        "Lịch học cố định & Phòng học": ("lich_buoi_nghi_bu", "VIEW"),
        "Buổi học & Nghỉ / Dạy bù": ("lich_buoi_nghi_bu", "VIEW"),
        "Yêu cầu nghỉ / dạy bù": ("lich_buoi_nghi_bu", "VIEW"),
        "Lịch dạy theo tuần": ("lich_buoi_nghi_bu", "VIEW"),
        "Lịch nghỉ / Dạy bù": ("lich_buoi_nghi_bu", "VIEW"),
        "Thời khóa biểu": ("lich_buoi_nghi_bu", "VIEW"),
        "Phân công gia sư": ("phan_cong_gia_su", "VIEW"),
        "Đề xuất nhận lớp": ("phan_cong_gia_su", "VIEW"),
        "Buổi dạy & Điểm danh": ("diem_danh_so_dau_bai", "VIEW"),
        "Khoản phải thu & Phiếu thu": ("hoc_phi_cong_no", "VIEW"),
        "Lịch sử thanh toán": ("hoc_phi_cong_no", "VIEW"),
        "Quản lý mức học phí": ("hoc_phi_cong_no", "VIEW"),
        "Công nợ": ("hoc_phi_cong_no", "VIEW"),
        "Khoản phải đóng & Công nợ": ("hoc_phi_cong_no", "VIEW"),
        "Tổng hợp & Tính thù lao": ("thu_lao_gia_su", "VIEW"),
        "Lịch sử chi trả & Thanh toán": ("thu_lao_gia_su", "VIEW"),
        "Đơn giá thù lao theo lớp": ("thu_lao_gia_su", "VIEW"),
        "Thù lao": ("thu_lao_gia_su", "VIEW"),
        "Đối soát Thu - Chi": ("hoc_phi_cong_no", "VIEW"),
        "Theo dõi học tập": ("theo_doi_ket_qua_csat", "VIEW"),
        "Thông báo học tập": ("theo_doi_ket_qua_csat", "VIEW"),
        "Kết quả học tập": ("theo_doi_ket_qua_csat", "VIEW"),
    }

    ICON_MENU = {
        "Tổng quan":                            "home",
        "Quản trị hệ thống":                    "settings",
        "Điều hành & Thống kê":                 "chart",
        "Tuyển sinh & CSKH":                    "plus_circle",
        "Đào tạo & Lớp học":                    "graduation",
        "Quản lý Gia sư":                       "award",
        "Tài chính & Kế toán":                  "wallet",
        "Tài khoản":                            "lock",
        "Vai trò & phân quyền":                 "shield",
        "Nhật ký hệ thống":                     "clipboard",
        "Cấu hình hệ thống":                    "settings",
        "Dashboard điều hành":                  "chart",
        "Thống kê & biểu đồ quản trị":          "activity",
        "Biểu đồ Học viên theo Khối":           "users",
        "Biểu đồ Gia sư theo Trình độ":         "user",
        "Biểu đồ Lớp học theo Môn":             "book",
        "Biểu đồ Hoạt động giảng dạy":          "calendar",
        "Biểu đồ Học phí & Công nợ":            "wallet",
        "Biểu đồ Thù lao gia sư":               "award",
        "Biểu đồ Hiệu suất Gia sư":             "activity",
        "Biểu đồ Tình hình phân công":          "user_plus",
        "Tiếp nhận nhu cầu học":                "plus_circle",
        "Danh sách nhu cầu":                    "clipboard",
        "Thêm nhu cầu mới":                     "plus",
        "Xác nhận đăng ký":                     "check_circle",
        "Hồ sơ phụ huynh & HV":                 "users",
        "Học viên":                             "users",
        "Danh mục đào tạo":                     "layers",
        "Khối / Cấp độ":                        "layers",
        "Môn học":                              "book",
        "Quản lý lớp học":                      "graduation",
        "Học viên chờ xếp lớp":                 "user_plus",
        "Lớp học":                              "graduation",
        "Học viên trong lớp":                   "user_plus",
        "Thay đổi lớp":                         "repeat",
        "Lịch học & buổi học":                  "calendar",
        "Lịch học cố định & Phòng học":         "calendar",
        "Buổi học & Nghỉ / Dạy bù":             "book",
        "Yêu cầu nghỉ / dạy bù":                "repeat",
        "Theo dõi học tập":                     "activity",
        "Thông báo học tập":                    "bell",
        "Lịch khả dụng":                        "calendar",
        "Phân công gia sư":                     "user_plus",
        "Ứng viên gia sư":                      "users",
        "Hồ sơ gia sư":                         "user",
        "Chuyên môn gia sư":                    "award",
        "Hiệu suất gia sư":                     "chart",
        "Học phí":                              "wallet",
        "Khoản phải thu & Phiếu thu":           "clipboard",
        "Lịch sử thanh toán":                   "wallet",
        "Quản lý mức học phí":                  "settings",
        "Khoản phải đóng & Công nợ":            "clipboard",
        "Công nợ":                              "clipboard",
        "Thù lao gia sư":                       "wallet",
        "Tổng hợp & Tính thù lao":              "chart",
        "Lịch sử chi trả & Thanh toán":         "wallet",
        "Đơn giá thù lao theo lớp":             "settings",
        "Đối soát Thu - Chi":                   "chart",
        "Hồ sơ của tôi":                        "user",
        "Thông tin cá nhân":                    "user",
        "Cập nhật / Bổ sung hồ sơ":             "edit",
        "Lịch khả dụng của tôi":                "calendar",
        "Đề xuất nhận lớp":                     "award",
        "Lớp của tôi":                          "book",
        "Lịch dạy & buổi dạy":                  "calendar",
        "Lịch dạy theo tuần":                   "calendar",
        "Buổi dạy & Điểm danh":                 "book",
        "Lịch nghỉ / Dạy bù":                   "repeat",
        "Thù lao":                              "wallet",
        "Hiệu suất của tôi":                    "chart",
        "Thông báo":                            "bell",
        "Lớp học của học viên":                 "book",
        "Tuyển sinh & Gửi nhu cầu":             "graduation",
        "Lớp học của tôi":                      "book",
        "Thời khóa biểu":                       "calendar",
        "Kết quả học tập":                      "award",
    }

    def __init__(self, cua_so_goc: tk.Tk, ket_noi, ham_dang_xuat: callable):
        self.cua_so_goc = cua_so_goc
        self._ket_noi = ket_noi
        self._ham_dang_xuat = ham_dang_xuat
        self._phien = PhienDangNhap.lay_the_hien()

        GD.cau_hinh_style_ttk(self.cua_so_goc)
        self.cua_so_goc.title(f"{TEN_UNG_DUNG} — {self._phien.ten_vai_tro}")
        self.cua_so_goc.geometry("1260x760")
        self.cua_so_goc.minsize(1024, 640)
        self.cua_so_goc.resizable(True, True)
        self.cua_so_goc.configure(bg=GD.MAU_NEN)
        try:
            self.cua_so_goc.state("zoomed")
        except tk.TclError:
            pass

        self._vung_noi_dung: tk.Frame | None = None
        self._nut_menu_map: dict[str, tk.Button] = {}
        self._nhom_cha_map: dict[str, str] = {}
        self._nhom_widgets: dict[str, dict] = {}
        self._menu_dang_chon: str = ""
        self._ds_thong_bao: list[dict] = []
        self._dem_menu_tb: dict[str, int] = {}
        self._tong_chua_doc: int = 0
        self._dang_tai_tb: bool = False
        self._after_tb_id: str | None = None
        self._xay_dung_giao_dien()
        self._bat_dau_theo_doi_thong_bao()

    def _xay_dung_giao_dien(self):
        """Layout sáng: Sidebar trái trắng | Topbar trắng | Vùng nội dung chính."""

        # ── Thanh trên (Topbar) ──
        khung_tren = tk.Frame(self.cua_so_goc, bg=GD.MAU_CARD, height=62)
        khung_tren.pack(fill=tk.X)
        khung_tren.pack_propagate(False)

        tk.Frame(self.cua_so_goc, bg=GD.MAU_VIEN, height=1).pack(fill=tk.X)

        khung_logo = tk.Frame(khung_tren, bg=GD.MAU_CARD)
        khung_logo.pack(side=tk.LEFT, padx=22)

        badge_logo = tk.Frame(khung_logo, bg=GD.MAU_TIM_NHAT, padx=8, pady=7)
        badge_logo.pack(side=tk.LEFT, padx=(0, 10))
        ico_logo = lay_icon("graduation", size=20, mau=GD.MAU_TIM_CHINH)
        lbl_logo_ico = tk.Label(badge_logo, image=ico_logo, bg=GD.MAU_TIM_NHAT)
        lbl_logo_ico._icon_ref = ico_logo
        lbl_logo_ico.pack()

        tk.Label(
            khung_logo,
            text=TEN_UNG_DUNG,
            font=(GD.FONT_CHINH, 13, "bold"),
            fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD
        ).pack(side=tk.LEFT)

        khung_tai_khoan = tk.Frame(khung_tren, bg=GD.MAU_CARD)
        khung_tai_khoan.pack(side=tk.RIGHT, padx=22)

        self.nut_chuong_tb = GD.tao_nut(
            khung_tai_khoan, text="Thông báo", icon="bell", icon_size=14,
            command=self._mo_trung_tam_thong_bao,
            mau_nen="#F1F5F9", mau_chu="#475569",
            font_size=9, padx=12, pady=5
        )
        self.nut_chuong_tb.pack(side=tk.LEFT, padx=(0, 12))

        tk.Label(
            khung_tai_khoan,
            text=self._phien.ten_vai_tro,
            font=(GD.FONT_CHINH, 9, "bold"),
            fg=GD.MAU_TIM_CHINH, bg=GD.MAU_TIM_NHAT,
            padx=12, pady=5
        ).pack(side=tk.LEFT, padx=(0, 12))

        ico_user = lay_icon("user", size=16, mau="#475569")
        lbl_user = tk.Label(
            khung_tai_khoan,
            text=f" {self._phien.ten_dang_nhap}",
            image=ico_user, compound=tk.LEFT,
            font=(GD.FONT_CHINH, 10, "bold"),
            fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD
        )
        lbl_user._icon_ref = ico_user
        lbl_user.pack(side=tk.LEFT, padx=(0, 12))

        GD.tao_nut(
            khung_tai_khoan, text="Đổi mật khẩu", icon="lock", icon_size=14,
            command=self._mo_form_doi_mat_khau,
            mau_nen="#F1F5F9", mau_chu=GD.MAU_CHU_CHINH,
            font_size=9, padx=10, pady=6
        ).pack(side=tk.LEFT, padx=(0, 8))

        GD.tao_nut(
            khung_tai_khoan, text="Đăng xuất", icon="logout", icon_size=14,
            command=self._nhan_dang_xuat,
            mau_nen="#FEE2E2", mau_chu="#DC2626",
            font_size=9, padx=12, pady=6
        ).pack(side=tk.LEFT)

        # ── Khung chính (Sidebar trái + Nội dung phải) ──
        khung_chinh = tk.Frame(self.cua_so_goc, bg=GD.MAU_NEN)
        khung_chinh.pack(fill=tk.BOTH, expand=True)

        # Sidebar trái trắng (có vùng cuộn nội bộ để không bao giờ bị cắt menu)
        khung_menu_trai = tk.Frame(khung_chinh, bg=GD.MAU_SIDEBAR, width=252)
        khung_menu_trai.pack(side=tk.LEFT, fill=tk.Y)
        khung_menu_trai.pack_propagate(False)

        tk.Frame(khung_chinh, bg=GD.MAU_VIEN, width=1).pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(
            khung_menu_trai,
            text="CHỨC NĂNG HỆ THỐNG",
            font=(GD.FONT_CHINH, 8, "bold"),
            fg=GD.MAU_CHU_PHU, bg=GD.MAU_SIDEBAR
        ).pack(pady=(16, 8), padx=20, anchor=tk.W)

        # Thẻ thông tin nhỏ cuối Sidebar (pack BOTTOM trước để luôn cố định ở đáy)
        khung_chan_menu = tk.Frame(khung_menu_trai, bg="#F8FAFC", padx=14, pady=10,
                                   highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        khung_chan_menu.pack(side=tk.BOTTOM, fill=tk.X, padx=12, pady=12)
        tk.Label(
            khung_chan_menu,
            text="Kết nối TCP Socket",
            font=(GD.FONT_CHINH, 9, "bold"),
            fg=GD.MAU_CHU_CHINH, bg="#F8FAFC"
        ).pack(anchor=tk.W)
        self.nhan_ket_noi_sidebar = tk.Label(
            khung_chan_menu,
            text="● Đã kết nối an toàn",
            font=(GD.FONT_CHINH, 9),
            fg=GD.MAU_XANH_LA, bg="#F8FAFC"
        )
        self.nhan_ket_noi_sidebar.pack(anchor=tk.W, pady=(2, 0))

        # Canvas cuộn cho danh sách menu (hỗ trợ menu phân cấp 2 cấp & cuộn mượt mọi độ phân giải)
        cv_menu = tk.Canvas(khung_menu_trai, bg=GD.MAU_SIDEBAR, highlightthickness=0)
        cv_menu.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        khung_ds_menu = tk.Frame(cv_menu, bg=GD.MAU_SIDEBAR)
        win_menu = cv_menu.create_window((0, 0), window=khung_ds_menu, anchor="nw")

        cv_menu.bind("<Configure>", lambda e: cv_menu.itemconfig(win_menu, width=e.width))
        khung_ds_menu.bind("<Configure>", lambda _e: cv_menu.configure(scrollregion=cv_menu.bbox("all")))

        def _cuon_menu(e):
            if cv_menu.winfo_exists():
                cv_menu.yview_scroll(int(-1 * (e.delta / 120)), "units")

        def _gan_cuon_cho(wg):
            wg.bind("<MouseWheel>", _cuon_menu)

        _gan_cuon_cho(cv_menu)
        _gan_cuon_cho(khung_ds_menu)

        cau_truc = self._xay_dung_cau_truc_menu_hien_thi()
        for muc in cau_truc:
            if isinstance(muc, tuple):
                ten_nhom, ds_con_hop_le = muc
                icon_nhom = self.ICON_MENU.get(ten_nhom.replace(" (Cấp thêm)", ""), "grid")
                ico_nhom = lay_icon(icon_nhom, size=16, mau="#334155")
                ico_nhom_active = lay_icon(icon_nhom, size=16, mau=GD.MAU_TIM_CHINH)

                khung_nhom = tk.Frame(khung_ds_menu, bg=GD.MAU_SIDEBAR)
                khung_nhom.pack(fill=tk.X, padx=10, pady=(4, 1))
                _gan_cuon_cho(khung_nhom)

                nut_nhom = tk.Button(
                    khung_nhom,
                    text=f"  {ten_nhom}",
                    image=ico_nhom,
                    compound=tk.LEFT,
                    font=(GD.FONT_CHINH, 10, "bold"),
                    fg="#334155", bg=GD.MAU_SIDEBAR,
                    activebackground="#F5F3FF", activeforeground=GD.MAU_TIM_CHINH,
                    relief=tk.FLAT, bd=0, anchor=tk.W,
                    padx=12, pady=8, cursor="hand2",
                    command=lambda n=ten_nhom: self._bat_tat_nhom(n)
                )
                nut_nhom._ico_thuong = ico_nhom
                nut_nhom._ico_active = ico_nhom_active
                nut_nhom.pack(side=tk.LEFT, fill=tk.X, expand=True)
                _gan_cuon_cho(nut_nhom)

                mac_dinh_mo = (self._phien.vai_tro != "admin") or (ten_nhom == "Quản trị hệ thống")

                lbl_mui_ten = tk.Label(
                    khung_nhom, text="▾" if mac_dinh_mo else "▸", font=(GD.FONT_CHINH, 9, "bold"),
                    fg=GD.MAU_CHU_PHU, bg=GD.MAU_SIDEBAR, padx=8, cursor="hand2"
                )
                lbl_mui_ten.pack(side=tk.RIGHT, fill=tk.Y)
                lbl_mui_ten.bind("<Button-1>", lambda _e, n=ten_nhom: self._bat_tat_nhom(n))
                _gan_cuon_cho(lbl_mui_ten)

                # Khung chứa các menu con lùi vào 1 cấp với vạch dọc dẫn hướng
                khung_con_ngoai = tk.Frame(khung_ds_menu, bg=GD.MAU_SIDEBAR)
                if mac_dinh_mo:
                    khung_con_ngoai.pack(fill=tk.X, padx=(22, 10), pady=(0, 4))
                _gan_cuon_cho(khung_con_ngoai)

                vach_doc = tk.Frame(khung_con_ngoai, bg="#CBD5E1", width=2)
                vach_doc.pack(side=tk.LEFT, fill=tk.Y, pady=3)
                _gan_cuon_cho(vach_doc)

                khung_ds_con = tk.Frame(khung_con_ngoai, bg=GD.MAU_SIDEBAR)
                khung_ds_con.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(8, 0))
                _gan_cuon_cho(khung_ds_con)

                self._nhom_widgets[ten_nhom] = {
                    "nut": nut_nhom,
                    "mui_ten": lbl_mui_ten,
                    "khung_con": khung_con_ngoai,
                    "mo": mac_dinh_mo,
                }

                for ten_con in ds_con_hop_le:
                    self._nhom_cha_map[ten_con] = ten_nhom
                    self._tao_nut_menu_item(khung_ds_con, ten_con, cap_con=True, cuon_fn=_gan_cuon_cho)
            else:
                self._tao_nut_menu_item(khung_ds_menu, muc, cap_con=False, cuon_fn=_gan_cuon_cho)

        # Vùng nội dung bên phải (có tự động cuộn dọc thông minh khi nội dung cao hơn cửa sổ)
        self._khung_cuon_nd = GD.tao_khung_cuon(khung_chinh, bg=GD.MAU_NEN, padx=22, pady=18)
        self._khung_cuon_nd.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._vung_noi_dung = self._khung_cuon_nd.noi_dung

        self._hien_thi_noi_dung("Tổng quan")

    def _co_quyen_cap_cheo_menu(self, ten_menu: str, quyen_mac_dinh: dict[str, str]) -> bool:
        """Chỉ hiện thêm menu cấp chéo cho nhân sự nội bộ khi Admin cấp quyền cao hơn mặc định."""
        yeu_cau = self.MENU_TO_CHUC_NANG.get(ten_menu)
        if not yeu_cau or not self._phien.co_quyen_chuc_nang(yeu_cau):
            return False
        cac_lua_chon = yeu_cau if isinstance(yeu_cau, list) else [yeu_cau]
        for ma_cn, _muc in cac_lua_chon:
            cap_co = THU_TU_MUC_QUYEN.get((self._phien.quyen_ma_tran or {}).get(ma_cn, "NONE"), 0)
            cap_md = THU_TU_MUC_QUYEN.get(quyen_mac_dinh.get(ma_cn, "NONE"), 0)
            if cap_co > cap_md:
                return True
        return False

    def _xay_dung_cau_truc_menu_hien_thi(self) -> list:
        """Lọc menu gốc theo ma trận và tự động bổ sung nhóm menu được Admin cấp chéo."""
        vai_tro = self._phien.vai_tro
        cau_truc_goc = self.CAU_TRUC_MENU_THEO_VAI_TRO.get(vai_tro, ["Tổng quan"])
        ket_qua = []
        da_co: set[str] = set()

        for muc in cau_truc_goc:
            if isinstance(muc, tuple):
                ten_nhom, ds_con = muc
                ds_con_hop_le = [
                    ten_con for ten_con in ds_con
                    if self._phien.co_quyen_chuc_nang(self.MENU_TO_CHUC_NANG.get(ten_con))
                ]
                if ds_con_hop_le:
                    ket_qua.append((ten_nhom, ds_con_hop_le))
                    da_co.update(ds_con_hop_le)
            else:
                if self._phien.co_quyen_chuc_nang(self.MENU_TO_CHUC_NANG.get(muc)):
                    ket_qua.append(muc)
                    da_co.add(muc)

        if vai_tro in VAI_TRO_NOI_BO and vai_tro != "admin" and self._phien.quyen_ma_tran:
            quyen_md = trich_xuat_quyen_vai_tro(MA_TRAN_PHAN_QUYEN_MAC_DINH, vai_tro)
            for muc in self.CAU_TRUC_MENU_THEO_VAI_TRO.get("admin", []):
                if not isinstance(muc, tuple):
                    continue
                ten_nhom, ds_con = muc
                ds_bo_sung = [
                    ten_con for ten_con in ds_con
                    if ten_con not in da_co and self._co_quyen_cap_cheo_menu(ten_con, quyen_md)
                ]
                if ds_bo_sung:
                    ket_qua.append((f"{ten_nhom} (Cấp thêm)", ds_bo_sung))
                    da_co.update(ds_bo_sung)

        return ket_qua

    def _tao_nut_menu_item(self, cha: tk.Frame, ten_menu: str, cap_con: bool, cuon_fn: callable):
        """Tạo nút menu cấp 1 hoặc cấp 2 (lùi vào 1 cấp rõ ràng)."""
        icon_key = self.ICON_MENU.get(ten_menu, "grid")
        k_ico = 14 if cap_con else 16
        ico_thuong = lay_icon(icon_key, size=k_ico, mau="#475569")
        nut_menu = tk.Button(
            cha,
            text=f"  {ten_menu}",
            image=ico_thuong,
            compound=tk.LEFT,
            font=(GD.FONT_CHINH, 9 if cap_con else 10),
            fg=GD.MAU_CHU_CHINH, bg=GD.MAU_SIDEBAR,
            activebackground=GD.MAU_TIM_NHAT,
            activeforeground=GD.MAU_TIM_CHINH,
            relief=tk.FLAT, bd=0,
            anchor=tk.W,
            padx=10 if cap_con else 12,
            pady=7 if cap_con else 9,
            cursor="hand2",
            command=lambda m=ten_menu: self._hien_thi_noi_dung(m)
        )
        nut_menu._cap_con = cap_con
        nut_menu._icon_key = icon_key
        nut_menu._ico_thuong = ico_thuong
        nut_menu._ico_chon = lay_icon(icon_key, size=k_ico, mau=GD.MAU_CHU_TRANG)
        if cap_con:
            nut_menu.pack(fill=tk.X, pady=1)
        else:
            nut_menu.pack(fill=tk.X, padx=10, pady=2)
        nut_menu.bind("<Enter>", lambda _e, b=nut_menu, m=ten_menu: b.config(bg="#F5F3FF") if self._menu_dang_chon != m else None)
        nut_menu.bind("<Leave>", lambda _e, b=nut_menu, m=ten_menu: b.config(bg=GD.MAU_SIDEBAR) if self._menu_dang_chon != m else None)
        cuon_fn(nut_menu)
        self._nut_menu_map[ten_menu] = nut_menu

    def _bat_tat_nhom(self, ten_nhom: str):
        info = self._nhom_widgets.get(ten_nhom)
        if not info:
            return
        if info["mo"]:
            info["khung_con"].pack_forget()
            info["mui_ten"].config(text="▸")
            info["mo"] = False
        else:
            info["khung_con"].pack(fill=tk.X, padx=(22, 10), pady=(0, 4), after=info["nut"].master)
            info["mui_ten"].config(text="▾")
            info["mo"] = True

    def _cap_nhat_menu_active(self, ten_menu: str):
        """Đổi màu nổi bật cho mục đang chọn & nhóm cha tương ứng (giữ huy hiệu thông báo đỏ)."""
        self._menu_dang_chon = ten_menu
        nhom_active = self._nhom_cha_map.get(ten_menu)

        if nhom_active and nhom_active in self._nhom_widgets and not self._nhom_widgets[nhom_active]["mo"]:
            self._bat_tat_nhom(nhom_active)

        for nhom, info in self._nhom_widgets.items():
            dem_nhom = sum(
                self._so_thong_bao_cua_menu(con)
                for con, cha in self._nhom_cha_map.items() if cha == nhom
            )
            nhan_g = f"  {nhom}  ({dem_nhom})" if dem_nhom > 0 else f"  {nhom}"
            if nhom == nhom_active:
                info["nut"].config(text=nhan_g, fg=GD.MAU_TIM_CHINH, image=info["nut"]._ico_active)
            elif dem_nhom > 0:
                info["nut"].config(text=nhan_g, fg="#DC2626", image=info["nut"]._ico_thuong)
            else:
                info["nut"].config(text=nhan_g, fg="#334155", image=info["nut"]._ico_thuong)

        for ten, nut in self._nut_menu_map.items():
            co_chu = 9 if getattr(nut, "_cap_con", False) else 10
            so_tb = self._so_thong_bao_cua_menu(ten)
            nhan = f"  {ten}  ({so_tb})" if so_tb > 0 else f"  {ten}"
            if ten == ten_menu:
                nut.config(
                    text=nhan,
                    bg=GD.MAU_TIM_NOI, fg=GD.MAU_CHU_TRANG,
                    image=nut._ico_chon,
                    font=(GD.FONT_CHINH, co_chu, "bold")
                )
            elif so_tb > 0:
                if not hasattr(nut, "_ico_do"):
                    k_ico = 14 if getattr(nut, "_cap_con", False) else 16
                    nut._ico_do = lay_icon(nut._icon_key, size=k_ico, mau="#DC2626")
                nut.config(
                    text=nhan,
                    bg=GD.MAU_SIDEBAR, fg="#DC2626",
                    image=nut._ico_do,
                    font=(GD.FONT_CHINH, co_chu, "bold")
                )
            else:
                nut.config(
                    text=nhan,
                    bg=GD.MAU_SIDEBAR, fg=GD.MAU_CHU_CHINH,
                    image=nut._ico_thuong,
                    font=(GD.FONT_CHINH, co_chu)
                )

    def _hien_thi_chao_mung(self):
        """Trang Tổng quan chuyên biệt theo vai trò với số liệu thực tế & lối tắt nhanh."""
        from client.views.dung_chung.man_hinh_tong_quan import ManHinhTongQuan
        ManHinhTongQuan(
            self._vung_noi_dung,
            self._ket_noi,
            chuyen_menu=self._hien_thi_noi_dung,
            mo_thong_bao=self._mo_trung_tam_thong_bao,
        )

    def _hien_thi_noi_dung(self, ten_menu: str):
        """Điều hướng đến màn hình chức năng tương ứng."""
        try:
            self.cua_so_goc.state("zoomed")
        except tk.TclError:
            pass

        self._cap_nhat_menu_active(ten_menu)

        for widget in self._vung_noi_dung.winfo_children():
            widget.destroy()
        if hasattr(self, "_khung_cuon_nd"):
            self._khung_cuon_nd.cuon_ve_dau()

        if ten_menu == "Tổng quan":
            self._hien_thi_chao_mung()
            return

        khung_header = tk.Frame(self._vung_noi_dung, bg=GD.MAU_NEN)
        khung_header.pack(anchor=tk.W, pady=(0, 12))
        icon_key = self.ICON_MENU.get(ten_menu, "grid")
        ico_hd = lay_icon(icon_key, size=22, mau=GD.MAU_TIM_CHINH)
        lbl_ico_hd = tk.Label(khung_header, image=ico_hd, bg=GD.MAU_NEN)
        lbl_ico_hd._icon_ref = ico_hd
        lbl_ico_hd.pack(side=tk.LEFT, padx=(0, 10))
        nhom_cha = self._nhom_cha_map.get(ten_menu)
        tieu_de_hien_thi = f"{nhom_cha}  ›  {ten_menu}" if nhom_cha else ten_menu
        tk.Label(
            khung_header,
            text=tieu_de_hien_thi,
            font=(GD.FONT_CHINH, 17, "bold"),
            fg=GD.MAU_CHU_CHINH, bg=GD.MAU_NEN
        ).pack(side=tk.LEFT)

        self._hien_thi_banner_thong_bao_tai_menu(ten_menu)

        if ten_menu in ("Tiếp nhận nhu cầu học", "Danh sách nhu cầu"):
            self._tai_man_hinh_nhu_cau()
        elif ten_menu == "Thêm nhu cầu mới":
            self._tai_man_hinh_tiep_nhan()
        elif ten_menu == "Hồ sơ phụ huynh & HV":
            self._tai_man_hinh_phu_huynh()
        elif ten_menu == "Xác nhận đăng ký":
            self._tai_man_hinh_dang_ky()
        elif ten_menu == "Ứng viên gia sư":
            self._tai_man_hinh_ung_vien()
        elif ten_menu == "Hồ sơ gia sư":
            self._tai_man_hinh_gia_su()
        elif ten_menu == "Chuyên môn gia sư":
            self._tai_man_hinh_chuyen_mon_gs()
        elif ten_menu == "Hiệu suất gia sư":
            self._tai_man_hinh_hieu_suat_gs()
        elif ten_menu in ("Hồ sơ của tôi", "Thông tin cá nhân"):
            self._tai_man_hinh_ho_so_gs(muc=0)
        elif ten_menu == "Cập nhật / Bổ sung hồ sơ":
            self._tai_man_hinh_ho_so_gs(muc=1)
        elif ten_menu == "Lịch khả dụng của tôi":
            self._tai_man_hinh_ho_so_gs(muc=2)
        elif ten_menu == "Đề xuất nhận lớp":
            self._tai_man_hinh_de_xuat_lop()
        elif ten_menu == "Lớp của tôi":
            self._tai_man_hinh_lop_cua_toi()
        elif ten_menu in ("Lịch dạy & buổi dạy", "Lịch dạy theo tuần"):
            self._tai_man_hinh_lich_day(che_do="lich_tuan")
        elif ten_menu == "Buổi dạy & Điểm danh":
            self._tai_man_hinh_lich_day(che_do="buoi_day")
        elif ten_menu == "Lịch nghỉ / Dạy bù":
            self._tai_man_hinh_lich_day(che_do="nghi_bu")
        elif ten_menu == "Thù lao":
            self._tai_man_hinh_thu_lao_gs()
        elif ten_menu == "Hiệu suất của tôi":
            self._tai_man_hinh_hieu_suat_cua_toi()
        elif ten_menu == "Thông báo":
            self._tai_man_hinh_thong_bao_chung()
        elif ten_menu == "Khoản phải thu & Phiếu thu":
            self._tai_man_hinh_hoc_phi_kt(muc=0)
        elif ten_menu == "Quản lý mức học phí":
            self._tai_man_hinh_hoc_phi_kt(muc=2)
        elif ten_menu == "Khoản phải đóng & Công nợ":
            self._tai_man_hinh_hoc_phi_ph(muc=0)
        elif ten_menu == "Lịch sử thanh toán":
            if self._phien.vai_tro == "phu_huynh":
                self._tai_man_hinh_hoc_phi_ph(muc=1)
            else:
                self._tai_man_hinh_hoc_phi_kt(muc=1)
        elif ten_menu == "Học phí":
            if self._phien.vai_tro == "phu_huynh":
                self._tai_man_hinh_hoc_phi_ph()
            else:
                self._tai_man_hinh_hoc_phi_kt()
        elif ten_menu == "Công nợ":
            self._tai_man_hinh_cong_no_kt()
        elif ten_menu == "Tổng hợp & Tính thù lao":
            self._tai_man_hinh_thu_lao_kt(muc=0)
        elif ten_menu == "Lịch sử chi trả & Thanh toán":
            self._tai_man_hinh_thu_lao_kt(muc=1)
        elif ten_menu == "Đơn giá thù lao theo lớp":
            self._tai_man_hinh_thu_lao_kt(muc=2)
        elif ten_menu == "Thù lao gia sư":
            self._tai_man_hinh_thu_lao_kt()
        elif ten_menu == "Đối soát Thu - Chi":
            self._tai_man_hinh_doi_soat_thu_chi_kt()
        elif ten_menu == "Dashboard điều hành":
            self._tai_man_hinh_dashboard_gd()
        elif ten_menu == "Thống kê & biểu đồ quản trị":
            self._tai_man_hinh_bieu_do_gd(0)
        elif ten_menu in (
            "Biểu đồ Học viên theo Khối",
            "Biểu đồ Gia sư theo Trình độ",
            "Biểu đồ Lớp học theo Môn",
            "Biểu đồ Hoạt động giảng dạy",
            "Biểu đồ Học phí & Công nợ",
            "Biểu đồ Thù lao gia sư",
            "Biểu đồ Hiệu suất Gia sư",
            "Biểu đồ Tình hình phân công",
        ):
            ds_bd = [
                "Biểu đồ Học viên theo Khối",
                "Biểu đồ Gia sư theo Trình độ",
                "Biểu đồ Lớp học theo Môn",
                "Biểu đồ Hoạt động giảng dạy",
                "Biểu đồ Học phí & Công nợ",
                "Biểu đồ Thù lao gia sư",
                "Biểu đồ Hiệu suất Gia sư",
                "Biểu đồ Tình hình phân công",
            ]
            self._tai_man_hinh_bieu_do_gd(ds_bd.index(ten_menu))
        elif ten_menu == "Tài khoản":
            self._tai_man_hinh_tai_khoan_admin()
        elif ten_menu == "Vai trò & phân quyền":
            self._tai_man_hinh_vai_tro_admin()
        elif ten_menu == "Nhật ký hệ thống":
            self._tai_man_hinh_nhat_ky_admin()
        elif ten_menu == "Cấu hình hệ thống":
            self._tai_man_hinh_cau_hinh_admin()
        elif ten_menu in ("Lớp học của học viên", "Lớp học của tôi"):
            self._tai_man_hinh_lop_cua_hv()
        elif ten_menu == "Tuyển sinh & Gửi nhu cầu":
            from client.views.dung_chung.man_hinh_cong_trung_tam import ManHinhCongTrungTam
            ManHinhCongTrungTam(self._vung_noi_dung, self._ket_noi, che_do_noi_bo=True)
        elif ten_menu == "Thời khóa biểu":
            self._tai_man_hinh_tkb_hv()
        elif ten_menu == "Kết quả học tập":
            self._tai_man_hinh_kq_hoc_tap()
        elif ten_menu == "Học viên":
            self._tai_man_hinh_hoc_vien()
        elif ten_menu == "Khối / Cấp độ":
            self._tai_man_hinh_khoi()
        elif ten_menu == "Môn học":
            self._tai_man_hinh_mon()
        elif ten_menu in ("Quản lý lớp học", "Lớp học"):
            self._tai_man_hinh_lop_hoc()
        elif ten_menu == "Học viên chờ xếp lớp":
            self._tai_man_hinh_cho_xep_lop()
        elif ten_menu == "Học viên trong lớp":
            self._tai_man_hinh_hv_trong_lop()
        elif ten_menu == "Thay đổi lớp":
            self._tai_man_hinh_thay_doi_lop()
        elif ten_menu == "Lịch học cố định & Phòng học":
            self._tai_man_hinh_lich_hoc(muc=0)
        elif ten_menu == "Buổi học & Nghỉ / Dạy bù":
            self._tai_man_hinh_lich_hoc(muc=1)
        elif ten_menu == "Yêu cầu nghỉ / dạy bù":
            self._tai_man_hinh_lich_hoc(muc=2)
        elif ten_menu in ("Lịch học & Phòng học", "Lịch học & buổi học"):
            self._tai_man_hinh_lich_hoc()
        elif ten_menu == "Theo dõi học tập":
            self._tai_man_hinh_theo_doi_hoc_tap()
        elif ten_menu == "Thông báo học tập":
            self._tai_man_hinh_thong_bao_hoc_tap()
        elif ten_menu == "Lịch khả dụng":
            self._tai_man_hinh_lich_kha_dung()
        elif ten_menu == "Phân công gia sư":
            self._tai_man_hinh_phan_cong()
        elif ten_menu == "Buổi học":
            self._tai_man_hinh_buoi_hoc()
        else:
            self._tai_man_hinh_mac_dinh(ten_menu)

    def _tai_man_hinh_mac_dinh(self, ten_menu: str):
        khung_cho = tk.Frame(self._vung_noi_dung, bg=GD.MAU_CARD, padx=30, pady=40,
                             highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        khung_cho.pack(fill=tk.BOTH, expand=True)
        tk.Label(
            khung_cho,
            text=f"Chức năng '{ten_menu}' đang được phát triển...",
            font=(GD.FONT_CHINH, 12),
            fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD
        ).pack(pady=40)

    def _tai_man_hinh_tiep_nhan(self):
        from client.views.cskh.man_hinh_tiep_nhan import ManHinhTiepNhanNhuCau
        man_hinh = ManHinhTiepNhanNhuCau(
            self._vung_noi_dung,
            self._ket_noi,
            ham_chuyen_danh_sach=lambda: self._hien_thi_noi_dung("Danh sách nhu cầu")
        )
        man_hinh.tai_du_lieu()

    def _tai_man_hinh_nhu_cau(self):
        from client.views.cskh.man_hinh_nhu_cau import ManHinhNhuCau
        man_hinh = ManHinhNhuCau(self._vung_noi_dung, self._ket_noi)
        man_hinh.tai_du_lieu()

    def _tai_man_hinh_phu_huynh(self):
        from client.views.cskh.man_hinh_phu_huynh import ManHinhPhuHuynh
        man_hinh = ManHinhPhuHuynh(self._vung_noi_dung, self._ket_noi)
        man_hinh.tai_du_lieu()

    def _tai_man_hinh_dang_ky(self):
        from client.views.cskh.man_hinh_dang_ky import ManHinhDangKy
        man_hinh = ManHinhDangKy(self._vung_noi_dung, self._ket_noi)
        man_hinh.tai_du_lieu()

    def _tai_man_hinh_gia_su(self):
        from client.views.qlgs.man_hinh_gia_su import ManHinhGiaSu
        man_hinh = ManHinhGiaSu(self._vung_noi_dung, self._ket_noi)
        man_hinh.tai_du_lieu()

    def _tai_man_hinh_cho_xep_lop(self):
        from client.views.dao_tao.man_hinh_lop_hoc import ManHinhChoXepLop
        ManHinhChoXepLop(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_lop_hoc(self):
        from client.views.dao_tao.man_hinh_lop_hoc import ManHinhLopHoc
        man_hinh = ManHinhLopHoc(
            self._vung_noi_dung,
            self._ket_noi,
            on_xem_cho_xep_lop=lambda: self._hien_thi_noi_dung("Học viên chờ xếp lớp"),
        )
        man_hinh.tai_du_lieu()

    def _tai_man_hinh_lich_hoc(self, muc: int | None = None):
        from client.views.dao_tao.man_hinh_lich_hoc import ManHinhLichHoc
        man_hinh = ManHinhLichHoc(self._vung_noi_dung, self._ket_noi, muc=muc)
        man_hinh.tai_du_lieu()

    def _tai_man_hinh_phan_cong(self):
        from client.views.dao_tao.man_hinh_phan_cong import ManHinhPhanCong
        man_hinh = ManHinhPhanCong(self._vung_noi_dung, self._ket_noi)
        man_hinh.tai_du_lieu()

    def _tai_man_hinh_buoi_hoc(self):
        from client.views.dao_tao.man_hinh_buoi_hoc import ManHinhBuoiHoc
        man_hinh = ManHinhBuoiHoc(self._vung_noi_dung, self._ket_noi)
        man_hinh.tai_du_lieu()

    def _tai_man_hinh_hoc_vien(self):
        from client.views.dao_tao.man_hinh_hoc_vien import ManHinhHocVien
        ManHinhHocVien(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_khoi(self):
        from client.views.dao_tao.man_hinh_danh_muc_dt import ManHinhKhoiCapDo
        ManHinhKhoiCapDo(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_mon(self):
        from client.views.dao_tao.man_hinh_danh_muc_dt import ManHinhMonHoc
        ManHinhMonHoc(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_hv_trong_lop(self):
        from client.views.dao_tao.man_hinh_hv_trong_lop import ManHinhHvTrongLop
        ManHinhHvTrongLop(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_thay_doi_lop(self):
        from client.views.dao_tao.man_hinh_hv_trong_lop import ManHinhThayDoiLop
        ManHinhThayDoiLop(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_theo_doi_hoc_tap(self):
        from client.views.dao_tao.man_hinh_tien_do_tb import ManHinhTheoDoiHocTap
        ManHinhTheoDoiHocTap(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_thong_bao_hoc_tap(self):
        from client.views.dao_tao.man_hinh_tien_do_tb import ManHinhThongBaoHocTap
        ManHinhThongBaoHocTap(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_lich_kha_dung(self):
        from client.views.dao_tao.man_hinh_tien_do_tb import ManHinhLichKhaDung
        ManHinhLichKhaDung(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_ung_vien(self):
        from client.views.qlgs.man_hinh_ung_vien import ManHinhUngVien
        ManHinhUngVien(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_chuyen_mon_gs(self):
        from client.views.qlgs.man_hinh_chuyen_mon_hs import ManHinhChuyenMonGS
        ManHinhChuyenMonGS(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_hieu_suat_gs(self):
        from client.views.qlgs.man_hinh_chuyen_mon_hs import ManHinhHieuSuatGS
        ManHinhHieuSuatGS(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_ho_so_gs(self, muc: int | None = None):
        from client.views.gia_su.man_hinh_ho_so_gs import ManHinhHoSoCuaToi
        ManHinhHoSoCuaToi(
            self._vung_noi_dung, self._ket_noi,
            muc=muc, on_chuyen_muc=self._hien_thi_noi_dung
        ).tai_du_lieu()

    def _tai_man_hinh_de_xuat_lop(self):
        from client.views.gia_su.man_hinh_de_xuat_lop import ManHinhDeXuatNhanLop
        ManHinhDeXuatNhanLop(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_lop_cua_toi(self):
        from client.views.gia_su.man_hinh_de_xuat_lop import ManHinhLopCuaToi
        ManHinhLopCuaToi(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_lich_day(self, che_do: str = "lich_tuan"):
        from client.views.gia_su.man_hinh_lich_day import ManHinhLichDay
        ManHinhLichDay(self._vung_noi_dung, self._ket_noi, che_do=che_do).tai_du_lieu()

    def _tai_man_hinh_thu_lao_gs(self):
        from client.views.gia_su.man_hinh_thu_lao_hs import ManHinhThuLaoGS
        ManHinhThuLaoGS(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_hieu_suat_cua_toi(self):
        from client.views.gia_su.man_hinh_thu_lao_hs import ManHinhHieuSuatCuaToi
        ManHinhHieuSuatCuaToi(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_thong_bao_chung(self):
        from client.views.gia_su.man_hinh_thu_lao_hs import ManHinhThongBaoChung
        ManHinhThongBaoChung(
            self._vung_noi_dung,
            self._ket_noi,
            on_mo_chuc_nang=self._hien_thi_noi_dung,
            on_cap_nhat_tb=self._ap_dung_du_lieu_thong_bao,
        ).tai_du_lieu()

    def _tai_man_hinh_hoc_phi_kt(self, muc: int | None = None):
        from client.views.ke_toan.man_hinh_hoc_phi import ManHinhHocPhi
        ManHinhHocPhi(self._vung_noi_dung, self._ket_noi, muc=muc).tai_du_lieu()

    def _tai_man_hinh_cong_no_kt(self):
        from client.views.ke_toan.man_hinh_cong_no_thu_lao import ManHinhCongNo
        ManHinhCongNo(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_thu_lao_kt(self, muc: int | None = None):
        from client.views.ke_toan.man_hinh_cong_no_thu_lao import ManHinhThuLaoKeToan
        ManHinhThuLaoKeToan(self._vung_noi_dung, self._ket_noi, muc=muc).tai_du_lieu()

    def _tai_man_hinh_doi_soat_thu_chi_kt(self):
        from client.views.ke_toan.man_hinh_cong_no_thu_lao import ManHinhDoiSoatThuChi
        ManHinhDoiSoatThuChi(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_dashboard_gd(self):
        from client.views.giam_doc.man_hinh_dieu_hanh import ManHinhDashboardDieuHanh
        ManHinhDashboardDieuHanh(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_bieu_do_gd(self, chi_muc: int = 0):
        from client.views.giam_doc.man_hinh_dieu_hanh import ManHinhBieuDoQuanTri
        ManHinhBieuDoQuanTri(self._vung_noi_dung, self._ket_noi, chi_muc_bieu_do=chi_muc).tai_du_lieu()

    def _tai_man_hinh_tai_khoan_admin(self):
        from client.views.admin.man_hinh_admin import ManHinhTaiKhoan
        ManHinhTaiKhoan(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_vai_tro_admin(self):
        from client.views.admin.man_hinh_admin import ManHinhVaiTroPhanQuyen
        ManHinhVaiTroPhanQuyen(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_nhat_ky_admin(self):
        from client.views.admin.man_hinh_admin import ManHinhNhatKyHeThong
        ManHinhNhatKyHeThong(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_cau_hinh_admin(self):
        from client.views.admin.man_hinh_admin import ManHinhCauHinhHeThong
        ManHinhCauHinhHeThong(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_lop_cua_hv(self):
        from client.views.phu_huynh.man_hinh_phu_huynh_hv import ManHinhLopCuaHocVien
        ManHinhLopCuaHocVien(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_tkb_hv(self):
        from client.views.phu_huynh.man_hinh_phu_huynh_hv import ManHinhThoiKhoaBieu
        ManHinhThoiKhoaBieu(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_kq_hoc_tap(self):
        from client.views.phu_huynh.man_hinh_phu_huynh_hv import ManHinhKetQuaHocTap
        ManHinhKetQuaHocTap(self._vung_noi_dung, self._ket_noi).tai_du_lieu()

    def _tai_man_hinh_hoc_phi_ph(self, muc: int | None = None):
        from client.views.phu_huynh.man_hinh_phu_huynh_hv import ManHinhHocPhiPhuHuynh
        ManHinhHocPhiPhuHuynh(self._vung_noi_dung, self._ket_noi, muc=muc).tai_du_lieu()

    def _so_thong_bao_cua_menu(self, ten_menu: str) -> int:
        if ten_menu == "Thông báo":
            return self._tong_chua_doc
        return self._dem_menu_tb.get(ten_menu, 0)

    def _bat_dau_theo_doi_thong_bao(self):
        self._tai_thong_bao_nen()

    def _tai_thong_bao_nen(self):
        try:
            if not self.cua_so_goc.winfo_exists():
                return
        except tk.TclError:
            return
        if self._dang_tai_tb:
            self._after_tb_id = self.cua_so_goc.after(15000, self._tai_thong_bao_nen)
            return
        self._dang_tai_tb = True

        def _worker():
            ds = None
            ket_noi_ok = False
            try:
                goi = GT.tao_goi_yeu_cau(GT.HANH_DONG_LAY_THONG_BAO, {}, self._phien.phien_token)
                ph = self._ket_noi.gui_va_nhan(goi)
                ket_noi_ok = ph is not None
                if ph and ph.get("ma", 500) < 400:
                    ds = ph.get("du_lieu") or []
            finally:
                self._dang_tai_tb = False
            try:
                self.cua_so_goc.after(0, lambda: self._xu_ly_kq_thong_bao_nen(ds, ket_noi_ok))
            except (tk.TclError, RuntimeError):
                pass

        threading.Thread(target=_worker, daemon=True).start()
        self._after_tb_id = self.cua_so_goc.after(15000, self._tai_thong_bao_nen)

    def _xu_ly_kq_thong_bao_nen(self, ds: list | None, ket_noi_ok: bool):
        if getattr(self, "nhan_ket_noi_sidebar", None) and self.nhan_ket_noi_sidebar.winfo_exists():
            if ket_noi_ok:
                self.nhan_ket_noi_sidebar.config(text="● Đã kết nối an toàn", fg=GD.MAU_XANH_LA)
            else:
                self.nhan_ket_noi_sidebar.config(text="● Đang chờ kết nối lại...", fg="#DC2626")
        if ds is not None:
            self._ap_dung_du_lieu_thong_bao(ds)

    def _ap_dung_du_lieu_thong_bao(self, ds: list[dict]):
        self._ds_thong_bao = ds or []
        vai_tro = self._phien.vai_tro
        dem_menu: dict[str, int] = {}
        tong_chua_doc = 0
        for tb in self._ds_thong_bao:
            if not tb.get("da_doc"):
                tong_chua_doc += 1
                muc_dich = xac_dinh_menu_tu_thong_bao(tb, vai_tro)
                dem_menu[muc_dich] = dem_menu.get(muc_dich, 0) + 1
        self._dem_menu_tb = dem_menu
        self._tong_chua_doc = tong_chua_doc

        if getattr(self, "nut_chuong_tb", None) and self.nut_chuong_tb.winfo_exists():
            if tong_chua_doc > 0:
                ico_do = lay_icon("bell", size=14, mau="#DC2626")
                self.nut_chuong_tb._ico_chuong = ico_do
                self.nut_chuong_tb._gd_mau_nen = "#FEE2E2"
                self.nut_chuong_tb._gd_mau_hover = "#FECACA"
                self.nut_chuong_tb.config(
                    text=f"  ● {tong_chua_doc} thông báo mới",
                    image=ico_do,
                    bg="#FEE2E2", fg="#DC2626",
                    activebackground="#FECACA", activeforeground="#B91C1C",
                    font=(GD.FONT_CHINH, 9, "bold"),
                )
            else:
                ico_xam = lay_icon("bell", size=14, mau="#475569")
                self.nut_chuong_tb._ico_chuong = ico_xam
                self.nut_chuong_tb._gd_mau_nen = "#F1F5F9"
                self.nut_chuong_tb._gd_mau_hover = "#E2E8F0"
                self.nut_chuong_tb.config(
                    text="  Thông báo",
                    image=ico_xam,
                    bg="#F1F5F9", fg="#475569",
                    activebackground="#E2E8F0", activeforeground="#1E293B",
                    font=(GD.FONT_CHINH, 9),
                )
        if self._menu_dang_chon:
            self._cap_nhat_menu_active(self._menu_dang_chon)

    def _hien_thi_banner_thong_bao_tai_menu(self, ten_menu: str):
        """Khi vào một menu chức năng có thông báo chưa đọc liên quan, hiển thị cảnh báo đỏ ngay đầu trang."""
        if ten_menu in ("Tổng quan", "Thông báo"):
            return
        vai_tro = self._phien.vai_tro
        lien_quan = [
            tb for tb in self._ds_thong_bao
            if not tb.get("da_doc") and xac_dinh_menu_tu_thong_bao(tb, vai_tro) == ten_menu
        ]
        if not lien_quan:
            return
        banner = tk.Frame(self._vung_noi_dung, bg="#FEF2F2", padx=14, pady=10,
                          highlightbackground="#EF4444", highlightthickness=1)
        banner.pack(fill=tk.X, pady=(0, 12))

        trai = tk.Frame(banner, bg="#FEF2F2")
        trai.pack(side=tk.LEFT, fill=tk.X, expand=True)
        moi_nhat = lien_quan[0]
        them = f" (+{len(lien_quan) - 1} thông báo khác)" if len(lien_quan) > 1 else ""
        tk.Label(
            trai,
            text=f"🔔 THÔNG BÁO MỚI{them}: {moi_nhat['tieu_de']}",
            font=(GD.FONT_CHINH, 10, "bold"), fg="#DC2626", bg="#FEF2F2", anchor=tk.W
        ).pack(anchor=tk.W)
        tk.Label(
            trai,
            text=moi_nhat.get("noi_dung") or "",
            font=(GD.FONT_CHINH, 9), fg="#7F1D1D", bg="#FEF2F2", justify=tk.LEFT, wraplength=780, anchor=tk.W
        ).pack(anchor=tk.W, pady=(2, 0))

        def _an_va_doc():
            for tb in lien_quan:
                self._ket_noi.gui_va_nhan(GT.tao_goi_yeu_cau(
                    GT.HANH_DONG_DANH_DAU_DA_DOC,
                    {"ma_thong_bao": tb["ma_thong_bao"]},
                    self._phien.phien_token,
                ))
            banner.destroy()
            self._tai_thong_bao_nen()

        GD.tao_nut(banner, text="Đã hiểu (Ẩn)", icon="check", command=_an_va_doc,
                   mau_nen="#DC2626", mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=6).pack(side=tk.RIGHT, padx=(10, 0))

    def _mo_trung_tam_thong_bao(self):
        """Mở danh sách thông báo nhanh cho mọi vai trò — bấm vào là tới thẳng chức năng tương ứng."""
        ph = self._ket_noi.gui_va_nhan(GT.tao_goi_yeu_cau(GT.HANH_DONG_LAY_THONG_BAO, {}, self._phien.phien_token))
        if ph and ph.get("ma", 500) < 400:
            self._ap_dung_du_lieu_thong_bao(ph.get("du_lieu") or [])

        cs = tk.Toplevel(self.cua_so_goc)
        cs.title("Trung tâm Thông báo")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()
        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=20, pady=16)
        khung.pack(fill=tk.BOTH, expand=True)

        hd = tk.Frame(khung, bg=GD.MAU_CARD)
        hd.pack(fill=tk.X, pady=(0, 10))
        tk.Label(hd, text=f"Thông báo của {self._phien.ten_dang_nhap} ({self._tong_chua_doc} chưa đọc)",
                 font=(GD.FONT_CHINH, 12, "bold"), fg="#DC2626" if self._tong_chua_doc else GD.MAU_TIM_CHINH,
                 bg=GD.MAU_CARD).pack(side=tk.LEFT)

        def _doc_het():
            self._ket_noi.gui_va_nhan(GT.tao_goi_yeu_cau(GT.HANH_DONG_DANH_DAU_DA_DOC, {}, self._phien.phien_token))
            cs.destroy()
            self._tai_thong_bao_nen()

        GD.tao_nut(hd, text="Đánh dấu tất cả đã đọc", icon="check", command=_doc_het,
                   mau_nen="#ECFDF5", mau_chu="#047857", font_size=9, padx=10, pady=5).pack(side=tk.RIGHT)

        def _di_toi(tb: dict):
            if not tb.get("da_doc"):
                self._ket_noi.gui_va_nhan(GT.tao_goi_yeu_cau(
                    GT.HANH_DONG_DANH_DAU_DA_DOC,
                    {"ma_thong_bao": tb["ma_thong_bao"]},
                    self._phien.phien_token,
                ))
                tb["da_doc"] = 1
                self._ap_dung_du_lieu_thong_bao(self._ds_thong_bao)
            cs.destroy()
            muc = xac_dinh_menu_tu_thong_bao(tb, self._phien.vai_tro)
            self._hien_thi_noi_dung(muc)
            self._tai_thong_bao_nen()

        bang = BangCoHanhDong(
            khung,
            cot_cau_hinh=[
                {"ten": "TT", "weight": 0, "minsize": 65, "anchor": tk.CENTER},
                {"ten": "Tiêu đề", "weight": 2, "minsize": 190, "anchor": tk.W},
                {"ten": "Nội dung", "weight": 3, "minsize": 290, "anchor": tk.W},
                {"ten": "Ngày gửi", "weight": 1, "minsize": 120, "anchor": tk.CENTER},
            ],
            cac_nut=[
                {"text": "Mở chức năng", "icon": "search", "mau_nen": GD.MAU_TIM_CHINH, "mau_chu": GD.MAU_CHU_TRANG,
                 "on_click": lambda _i, tb: _di_toi(tb)},
            ],
            on_bam_nut=lambda _i, tb: _di_toi(tb),
            rong_thao_tac=130,
        )
        bang._canvas.configure(height=280)
        bang.nap_du_lieu(
            self._ds_thong_bao,
            row_ids=[str(tb["ma_thong_bao"]) for tb in self._ds_thong_bao],
            values_fn=lambda tb: (
                "Đã đọc" if tb.get("da_doc") else "● MỚI",
                tb["tieu_de"],
                tb["noi_dung"],
                tb.get("ngay_gui") or "",
            ),
        )
        bang.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        GD.tao_nut(khung, text="Đóng", command=cs.destroy, mau_nen="#E2E8F0", mau_chu=GD.MAU_CHU_CHINH,
                   font_size=9, pady=7).pack(fill=tk.X)
        GD.can_giua_cua_so(cs, 860)

    def _mo_form_doi_mat_khau(self):
        """Mở cửa sổ Đổi mật khẩu cho người dùng đang đăng nhập (PH, HV, Gia sư, Nhân viên)."""
        from tkinter import ttk
        from client.controllers.dang_nhap_controller import DangNhapController

        cs = tk.Toplevel(self.cua_so_goc)
        cs.title(f"Đổi mật khẩu — {self._phien.ten_dang_nhap}")
        cs.configure(bg=GD.MAU_CARD)
        cs.grab_set()

        khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=24, pady=20)
        khung.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            khung, text="Đổi mật khẩu tài khoản",
            font=(GD.FONT_CHINH, 13, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 4))
        tk.Label(
            khung,
            text=f"Tài khoản: {self._phien.ten_dang_nhap}  •  Vai trò: {self._phien.ten_vai_tro}",
            font=(GD.FONT_CHINH, 9), fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD,
        ).pack(anchor=tk.W, pady=(0, 14))

        hien_mk = tk.BooleanVar(value=False)
        cac_entry = []
        truong = {}
        for nhan, k in [
            ("Mật khẩu hiện tại (*)", "mk_cu"),
            ("Mật khẩu mới (tối thiểu 6 ký tự) (*)", "mk_moi"),
            ("Xác nhận mật khẩu mới (*)", "xac_nhan"),
        ]:
            tk.Label(khung, text=nhan, font=(GD.FONT_CHINH, 9, "bold"),
                     fg=GD.MAU_CHU_CHINH, bg=GD.MAU_CARD).pack(anchor=tk.W)
            e = ttk.Entry(khung, show="•")
            e.pack(fill=tk.X, pady=(3, 10))
            truong[k] = e
            cac_entry.append(e)

        def _doi_che_do_hien():
            ky_tu = "" if hien_mk.get() else "•"
            for e in cac_entry:
                e.config(show=ky_tu)

        tk.Checkbutton(
            khung, text="Hiển thị mật khẩu", variable=hien_mk, command=_doi_che_do_hien,
            bg=GD.MAU_CARD, fg=GD.MAU_CHU_PHU, activebackground=GD.MAU_CARD,
            font=(GD.FONT_CHINH, 9),
        ).pack(anchor=tk.W, pady=(0, 12))

        ctrl = DangNhapController(self._ket_noi)

        def _luu():
            kq = ctrl.thuc_hien_doi_mat_khau(
                truong["mk_cu"].get(),
                truong["mk_moi"].get(),
                truong["xac_nhan"].get(),
            )
            if kq["thanh_cong"]:
                messagebox.showinfo("Thành công", kq["thong_bao"], parent=cs)
                cs.destroy()
            else:
                messagebox.showerror("Không thể đổi mật khẩu", kq["thong_bao"], parent=cs)

        truong["xac_nhan"].bind("<Return>", lambda _e: _luu())
        truong["mk_cu"].focus_set()

        hang_nut = tk.Frame(khung, bg=GD.MAU_CARD)
        hang_nut.pack(fill=tk.X)
        GD.tao_nut(
            hang_nut, text="Lưu mật khẩu mới", icon="check", command=_luu,
            mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=14, pady=9,
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        GD.tao_nut(
            hang_nut, text="Hủy", icon="x", command=cs.destroy,
            mau_nen="#E2E8F0", mau_chu=GD.MAU_CHU_CHINH, font_size=9, padx=14, pady=9,
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        GD.can_giua_cua_so(cs, 440)

    def _nhan_dang_xuat(self):
        xac_nhan = messagebox.askyesno("Xác nhận", "Bạn có muốn đăng xuất không?")
        if xac_nhan:
            if self._after_tb_id:
                try:
                    self.cua_so_goc.after_cancel(self._after_tb_id)
                except tk.TclError:
                    pass
                self._after_tb_id = None
            self._ham_dang_xuat()
