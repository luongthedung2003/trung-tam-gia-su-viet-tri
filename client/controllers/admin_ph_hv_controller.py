# =============================================================================
# CLIENT CONTROLLER: ADMIN, PHỤ HUYNH & HỌC VIÊN - ADMIN_PH_HV_CONTROLLER.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common import giao_thuc as GT
from client.models.phien_dang_nhap import PhienDangNhap
from client.utils.ket_noi_server import KetNoiServer


class AdminPhHvController:
    """Controller xử lý các yêu cầu mạng cho Admin, Phụ huynh và Học viên."""

    def __init__(self, ket_noi: KetNoiServer):
        self._ket_noi = ket_noi
        self._phien = PhienDangNhap.lay_the_hien()

    def _gui_yeu_cau(self, hanh_dong: str, du_lieu: dict = None) -> dict:
        goi_tin = GT.tao_goi_yeu_cau(
            hanh_dong=hanh_dong,
            du_lieu=du_lieu or {},
            phien_token=self._phien.phien_token
        )
        phan_hoi = self._ket_noi.gui_va_nhan(goi_tin)
        if phan_hoi is None:
            return {"thanh_cong": False, "thong_bao": "Mất kết nối tới Server.", "du_lieu": []}
        return {
            "thanh_cong": phan_hoi.get("ma", 500) < 400,
            "thong_bao": phan_hoi.get("thong_bao", ""),
            "du_lieu": phan_hoi.get("du_lieu")
        }

    # Admin
    def lay_danh_sach_tai_khoan(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_TAI_KHOAN)

    def tao_tai_khoan(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TAO_TAI_KHOAN, du_lieu)

    def cap_nhat_tai_khoan(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_TAI_KHOAN, du_lieu)

    def dat_lai_mat_khau(self, ma_nguoi_dung: str, mat_khau_moi: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_DAT_LAI_MAT_KHAU, {"ma_nguoi_dung": ma_nguoi_dung, "mat_khau_moi": mat_khau_moi})

    def lay_thong_ke_vai_tro(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_THONG_KE_VAI_TRO)

    def lay_nhat_ky(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_NHAT_KY_HE_THONG)

    def lay_cau_hinh(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_CAU_HINH_HE_THONG)

    def luu_cau_hinh(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LUU_CAU_HINH_HE_THONG, du_lieu)

    # Phụ huynh & Học viên
    def lay_lop_cua_hv(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_LOP_CUA_HV)

    def lay_thoi_khoa_bieu_hv(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_THOI_KHOA_BIEU_HV)

    def lay_ket_qua_hoc_tap_hv(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_KET_QUA_HOC_TAP_HV)

    def lay_hoc_phi_ph(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_HOC_PHI_PH)

    def lay_phan_hoi(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_PHAN_HOI)

    def gui_phan_hoi(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_GUI_PHAN_HOI, du_lieu)

