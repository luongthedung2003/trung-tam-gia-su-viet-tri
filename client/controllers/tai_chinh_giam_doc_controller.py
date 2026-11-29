# =============================================================================
# CLIENT CONTROLLER: KẾ TOÁN & GIÁM ĐỐC - TAI_CHINH_GIAM_DOC_CONTROLLER.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common import giao_thuc as GT
from client.models.phien_dang_nhap import PhienDangNhap
from client.utils.ket_noi_server import KetNoiServer


class TaiChinhGiamDocController:
    """Controller xử lý các yêu cầu mạng cho phân hệ Kế Toán và Giám Đốc."""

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

    # Học phí & Phiếu thu & Công nợ
    def lay_danh_muc_khoi(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_MUC_KHOI, {"tat_ca": True})

    def cap_nhat_muc_hoc_phi_khoi(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_KHOI, du_lieu)

    def lay_danh_sach_dang_ky(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_DANG_KY)

    def lay_danh_sach_hoa_don(self, chi_con_no: bool = False) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_HOA_DON, {"chi_con_no": chi_con_no})

    def tao_hoa_don(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TAO_HOA_DON, du_lieu)

    def tao_hoa_don_hang_loat(self, thang_nam: str, han_dong_tien: str = "") -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TAO_HOA_DON, {
            "hang_loat": True,
            "thang_nam": thang_nam,
            "han_dong_tien": han_dong_tien,
        })

    def ghi_nhan_thanh_toan(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_GHI_NHAN_THANH_TOAN, du_lieu)

    def lay_lich_su_phieu_thu(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_LICH_SU_PHIEU_THU)

    def gui_nhac_hoc_phi(self, ma_tk_ph: str, tieu_de: str, noi_dung: str) -> dict:
        if not ma_tk_ph:
            return {"thanh_cong": False, "thong_bao": "Phụ huynh chưa có tài khoản đăng nhập để nhận thông báo.", "du_lieu": []}
        return self._gui_yeu_cau(GT.HANH_DONG_GUI_THONG_BAO, {
            "ma_tai_khoan_nhan": ma_tk_ph,
            "tieu_de": tieu_de, "noi_dung": noi_dung, "loai_thong_bao": "hoc_phi"
        })

    # Thù lao gia sư & Bảng lương
    def lay_danh_sach_lop(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_LOP)

    def cap_nhat_don_gia_thu_lao(self, ma_lop: str, don_gia_moi: float) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_DON_GIA_THU_LAO, {"ma_lop": ma_lop, "don_gia_thu_lao_gs": don_gia_moi})

    def tong_hop_buoi_day(self, thang_nam: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TONG_HOP_BUOI_DAY, {"thang_nam": thang_nam})

    def tinh_luu_bang_luong(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TINH_LUU_BANG_LUONG, du_lieu)

    def tinh_luu_bang_luong_hang_loat(self, thang_nam: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TINH_LUU_BANG_LUONG, {
            "hang_loat": True,
            "thang_nam": thang_nam,
        })

    def lay_bang_luong(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_BANG_LUONG)

    def duyet_bang_luong(self, ma_bang_luong: str, chap_nhan: bool = True, ghi_chu: str = "") -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_DUYET_BANG_LUONG, {
            "ma_bang_luong": ma_bang_luong,
            "chap_nhan": chap_nhan,
            "ghi_chu": ghi_chu,
        })

    def xac_nhan_chi_tra_luong(self, ma_bang_luong: str, hinh_thuc: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_XAC_NHAN_CHI_TRA_LUONG, {"ma_bang_luong": ma_bang_luong, "hinh_thuc_thanh_toan": hinh_thuc})

    def lay_bao_cao_thu_chi(self, thang_nam: str = "") -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_BAO_CAO_THU_CHI, {"thang_nam": thang_nam})

    # Giám đốc
    def lay_thong_ke_dieu_hanh(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_THONG_KE_DIEU_HANH)

