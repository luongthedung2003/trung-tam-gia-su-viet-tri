# =============================================================================
# CLIENT CONTROLLER: ĐĂNG NHẬP - CLIENT/CONTROLLERS/DANG_NHAP_CONTROLLER.PY
# Mô tả: Lắng nghe sự kiện bấm nút Đăng Nhập từ View, gửi gói tin TCP lên Server,
#        xử lý phản hồi, cập nhật PhienDangNhap và điều hướng màn hình.
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common import giao_thuc as GT
from client.models.phien_dang_nhap import PhienDangNhap
from client.utils.ket_noi_server import KetNoiServer


class DangNhapController:
    """
    Controller xử lý toàn bộ luồng đăng nhập:
    View (nhập liệu) → Controller (gói tin TCP) → Server → phản hồi → View (cập nhật).
    """

    def __init__(self, ket_noi: KetNoiServer):
        """
        Tham số:
            ket_noi (KetNoiServer): Đối tượng kết nối TCP đã được thiết lập
        """
        self._ket_noi = ket_noi
        self._phien = PhienDangNhap.lay_the_hien()

    def thuc_hien_dang_nhap(self, ten_dang_nhap: str, mat_khau: str) -> dict:
        """
        Xử lý yêu cầu đăng nhập từ View.
        
        Tham số:
            ten_dang_nhap (str): Tên đăng nhập người dùng nhập
            mat_khau (str): Mật khẩu người dùng nhập (chưa băm)
        Trả về:
            dict: Kết quả {"thanh_cong": bool, "thong_bao": str, "vai_tro": str}
        """
        # ── Kiểm tra dữ liệu đầu vào ──
        ten_dang_nhap = ten_dang_nhap.strip()
        mat_khau = mat_khau.strip()

        if not ten_dang_nhap or not mat_khau:
            return {"thanh_cong": False, "thong_bao": "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu."}

        # ── Kiểm tra kết nối TCP ──
        if not self._ket_noi.da_ket_noi:
            return {"thanh_cong": False, "thong_bao": "Không kết nối được Server. Kiểm tra mạng và thử lại."}

        # ── Đóng gói gói tin yêu cầu và gửi lên Server qua TCP ──
        goi_tin_yeu_cau = GT.tao_goi_yeu_cau(
            hanh_dong=GT.HANH_DONG_DANG_NHAP,
            du_lieu={"ten_dang_nhap": ten_dang_nhap, "mat_khau": mat_khau}
        )
        phan_hoi = self._ket_noi.gui_va_nhan(goi_tin_yeu_cau)

        # ── Xử lý phản hồi từ Server ──
        if phan_hoi is None:
            return {"thanh_cong": False, "thong_bao": "Mất kết nối với Server. Vui lòng thử lại."}

        ma_phan_hoi = phan_hoi.get("ma", GT.MA_LOI_MAY_CHU)
        thong_bao = phan_hoi.get("thong_bao", "Có lỗi xảy ra.")

        if ma_phan_hoi == GT.MA_THANH_CONG:
            # Lưu thông tin phiên vào Client Model
            du_lieu_tai_khoan = phan_hoi.get("du_lieu", {})
            self._phien.cap_nhat_tu_phan_hoi(du_lieu_tai_khoan)
            return {
                "thanh_cong": True,
                "thong_bao": thong_bao,
                "vai_tro": self._phien.vai_tro
            }

        return {"thanh_cong": False, "thong_bao": thong_bao}

    def thuc_hien_dang_xuat(self) -> bool:
        """Gửi yêu cầu đăng xuất lên Server và xóa phiên Client."""
        if not self._phien.da_dang_nhap:
            return True

        goi_tin = GT.tao_goi_yeu_cau(
            hanh_dong=GT.HANH_DONG_DANG_XUAT,
            phien_token=self._phien.phien_token
        )
        self._ket_noi.gui_va_nhan(goi_tin)  # Gửi đi, không cần chờ phản hồi đặc biệt
        self._phien.xoa_phien()
        return True

    def thuc_hien_doi_mat_khau(self, mat_khau_cu: str, mat_khau_moi: str, xac_nhan: str) -> dict:
        """Gửi yêu cầu đổi mật khẩu lên Server cho tài khoản đang đăng nhập."""
        if not self._phien.da_dang_nhap:
            return {"thanh_cong": False, "thong_bao": "Phiên đăng nhập không hợp lệ."}
        mk_cu = (mat_khau_cu or "").strip()
        mk_moi = (mat_khau_moi or "").strip()
        xn = (xac_nhan or "").strip()
        if not mk_cu or not mk_moi or not xn:
            return {"thanh_cong": False, "thong_bao": "Vui lòng nhập đầy đủ các trường mật khẩu."}
        if len(mk_moi) < 6:
            return {"thanh_cong": False, "thong_bao": "Mật khẩu mới phải có ít nhất 6 ký tự."}
        if mk_moi != xn:
            return {"thanh_cong": False, "thong_bao": "Mật khẩu mới và xác nhận mật khẩu không khớp."}
        if not self._ket_noi.da_ket_noi:
            return {"thanh_cong": False, "thong_bao": "Mất kết nối tới Server."}

        phan_hoi = self._ket_noi.gui_va_nhan(
            GT.tao_goi_yeu_cau(
                hanh_dong=GT.HANH_DONG_DOI_MAT_KHAU,
                du_lieu={
                    "mat_khau_cu": mk_cu,
                    "mat_khau_moi": mk_moi,
                    "xac_nhan_mat_khau": xn,
                },
                phien_token=self._phien.phien_token,
            )
        )
        if phan_hoi is None:
            return {"thanh_cong": False, "thong_bao": "Mất kết nối tới Server."}
        return {
            "thanh_cong": phan_hoi.get("ma", 500) < 400,
            "thong_bao": phan_hoi.get("thong_bao", "Có lỗi xảy ra."),
        }

