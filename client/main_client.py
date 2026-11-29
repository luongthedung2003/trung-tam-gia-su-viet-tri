# =============================================================================
# ĐIỂM KHỞI ĐỘNG CLIENT - CLIENT/MAIN_CLIENT.PY
# Mô tả: Khởi chạy ứng dụng Desktop GUI cho người dùng cuối.
#        Kết nối TCP Socket tới Server → Hiển thị màn hình Đăng nhập →
#        Điều hướng vào Màn hình chính phân quyền theo vai trò.
# =============================================================================

import tkinter as tk
from tkinter import messagebox
import sys
import os

# Đảm bảo Python tìm được thư mục gốc dự án
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.cau_hinh import CLIENT_KET_NOI_HOST, CLIENT_KET_NOI_PORT
from client.utils.ket_noi_server import KetNoiServer
from client.controllers.dang_nhap_controller import DangNhapController
from client.views.dung_chung.man_hinh_dang_nhap import ManHinhDangNhap
from client.views.dung_chung.man_hinh_chinh import ManHinhChinh
from client.views.dung_chung.man_hinh_cong_trung_tam import ManHinhCongTrungTam


class UngDungClient:
    """Lớp điều phối vòng đời ứng dụng Desktop Client (MVC)."""

    def __init__(self):
        self.cua_so_goc = tk.Tk()
        self.ket_noi = KetNoiServer()
        self.dang_nhap_controller = DangNhapController(self.ket_noi)

        # Kết nối TCP tới Server ngay khi mở ứng dụng
        self._ket_noi_ban_dau()

        # Hiển thị màn hình đăng nhập
        self._hien_man_hinh_dang_nhap()

        # Đóng socket an toàn khi tắt cửa sổ
        self.cua_so_goc.protocol("WM_DELETE_WINDOW", self._khi_thoat)

    def _ket_noi_ban_dau(self):
        """Thử kết nối TCP tới Server."""
        thanh_cong = self.ket_noi.ket_noi()
        if not thanh_cong:
            messagebox.showwarning(
                "Cảnh báo kết nối mạng",
                f"Không thể kết nối tới Server tại {CLIENT_KET_NOI_HOST}:{CLIENT_KET_NOI_PORT}.\n\n"
                "Hãy đảm bảo Server đã được bật hoặc kiểm tra lại cấu hình trong common/cau_hinh.py."
            )

    def _hien_man_hinh_dang_nhap(self, ten_dn_mac_dinh: str = ""):
        """Khởi tạo và hiển thị màn hình đăng nhập."""
        # Xóa các widget cũ nếu quay lại từ đăng xuất hoặc từ Cổng Trung tâm
        self.cua_so_goc.unbind("<Return>")
        for widget in self.cua_so_goc.winfo_children():
            widget.destroy()

        # Nếu socket bị ngắt trước đó thì thử kết nối lại
        if not self.ket_noi.da_ket_noi:
            self.ket_noi.ket_noi()

        ManHinhDangNhap(
            cua_so_goc=self.cua_so_goc,
            controller=self.dang_nhap_controller,
            ham_dang_nhap_thanh_cong=self._khi_dang_nhap_thanh_cong,
            ham_mo_cong_tt=self._hien_cong_trung_tam,
            ten_dn_mac_dinh=ten_dn_mac_dinh,
        )

    def _hien_cong_trung_tam(self, tab_mac_dinh: int = 0):
        """Mở Cổng Thông Tin Trung Tâm (Tuyển sinh, Gửi nhu cầu & Ứng tuyển gia sư)."""
        self.cua_so_goc.unbind("<Return>")
        for widget in self.cua_so_goc.winfo_children():
            widget.destroy()

        if not self.ket_noi.da_ket_noi:
            self.ket_noi.ket_noi()

        ManHinhCongTrungTam(
            khung_cha=self.cua_so_goc,
            ket_noi=self.ket_noi,
            ham_quay_lai_dn=self._hien_man_hinh_dang_nhap,
            tab_mac_dinh=tab_mac_dinh,
        )

    def _khi_dang_nhap_thanh_cong(self, vai_tro: str):
        """Chuyển sang màn hình chính sau khi đăng nhập thành công."""
        # Bỏ binding phím Return của màn hình đăng nhập
        self.cua_so_goc.unbind("<Return>")
        ManHinhChinh(
            cua_so_goc=self.cua_so_goc,
            ket_noi=self.ket_noi,
            ham_dang_xuat=self._khi_dang_xuat
        )

    def _khi_dang_xuat(self):
        """Xử lý đăng xuất và quay lại màn hình đăng nhập."""
        self.dang_nhap_controller.thuc_hien_dang_xuat()
        self._hien_man_hinh_dang_nhap()

    def _khi_thoat(self):
        """Đóng kết nối mạng và thoát ứng dụng."""
        self.dang_nhap_controller.thuc_hien_dang_xuat()
        self.ket_noi.ngat_ket_noi()
        self.cua_so_goc.destroy()

    def chay(self):
        """Bắt đầu vòng lặp giao diện Tkinter."""
        self.cua_so_goc.mainloop()


if __name__ == "__main__":
    ung_dung = UngDungClient()
    ung_dung.chay()

