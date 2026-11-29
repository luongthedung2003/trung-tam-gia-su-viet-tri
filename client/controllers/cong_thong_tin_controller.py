# =============================================================================
# CLIENT CONTROLLER: CỔNG THÔNG TIN TRUNG TÂM - CLIENT/CONTROLLERS/CONG_THONG_TIN_CONTROLLER.PY
# Mô tả: Giao tiếp với Server qua TCP Socket cho Cổng thông tin công khai
#        (xem tuyển sinh/lớp mở, gửi nhu cầu học, nộp hồ sơ ứng tuyển gia sư).
# =============================================================================

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common import giao_thuc as GT
from client.utils.ket_noi_server import KetNoiServer


class CongThongTinController:
    """Controller điều phối Cổng Thông Tin Trung Tâm (không yêu cầu đăng nhập)."""

    def __init__(self, ket_noi: KetNoiServer):
        self._ket_noi = ket_noi

    def _gui(self, hanh_dong: str, du_lieu: dict = None) -> dict:
        if not self._ket_noi.da_ket_noi:
            if not self._ket_noi.ket_noi():
                return {"thanh_cong": False, "thong_bao": "Không kết nối được tới Server.", "du_lieu": None}

        phan_hoi = self._ket_noi.gui_va_nhan(
            GT.tao_goi_yeu_cau(hanh_dong=hanh_dong, du_lieu=du_lieu or {}, phien_token="")
        )
        if phan_hoi is None:
            return {"thanh_cong": False, "thong_bao": "Mất kết nối tới Server.", "du_lieu": None}
        return {
            "thanh_cong": phan_hoi.get("ma", 500) < 400,
            "thong_bao": phan_hoi.get("thong_bao", ""),
            "du_lieu": phan_hoi.get("du_lieu"),
        }

    def lay_thong_tin_trung_tam(self) -> dict:
        return self._gui(GT.HANH_DONG_LAY_CONG_THONG_TIN_TT)

    def gui_nhu_cau_hoc(self, du_lieu: dict) -> dict:
        return self._gui(GT.HANH_DONG_CONG_KHAI_GUI_NHU_CAU, du_lieu)

    def ung_tuyen_gia_su(self, du_lieu: dict) -> dict:
        return self._gui(GT.HANH_DONG_CONG_KHAI_UNG_TUYEN_GS, du_lieu)

    def tra_cuu_ho_so(self, so_dien_thoai: str, ma_ho_so: str = "") -> dict:
        return self._gui(
            GT.HANH_DONG_CONG_KHAI_TRA_CUU_HO_SO,
            {"so_dien_thoai": so_dien_thoai, "ma_ho_so": ma_ho_so},
        )

