# =============================================================================
# CLIENT CONTROLLER: CSKH - CLIENT/CONTROLLERS/CSKH_CONTROLLER.PY
# Mô tả: Điều phối toàn bộ nghiệp vụ Tuyển sinh & CSKH qua Socket TCP:
#        - Danh mục Môn / Khối
#        - Nhu cầu tuyển sinh (xem, tiếp nhận, cập nhật trạng thái)
#        - Hồ sơ Phụ huynh & Học viên (xem, thêm mới)
#        - Hợp đồng Đăng ký nhập học (xem, chốt nhu cầu lập hợp đồng)
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common import giao_thuc as GT
from client.models.phien_dang_nhap import PhienDangNhap
from client.utils.ket_noi_server import KetNoiServer


class CskhController:
    """Controller xử lý các yêu cầu mạng cho phân hệ Tuyển sinh & CSKH."""

    def __init__(self, ket_noi: KetNoiServer):
        self._ket_noi = ket_noi
        self._phien = PhienDangNhap.lay_the_hien()

    def _gui_yeu_cau(self, hanh_dong: str, du_lieu: dict = None) -> dict:
        """Hàm dùng chung: đóng gói token, gửi qua Socket TCP và chuẩn hóa phản hồi."""
        goi_tin = GT.tao_goi_yeu_cau(
            hanh_dong=hanh_dong,
            du_lieu=du_lieu or {},
            phien_token=self._phien.phien_token
        )
        phan_hoi = self._ket_noi.gui_va_nhan(goi_tin)
        if phan_hoi is None:
            return {
                "thanh_cong": False,
                "thong_bao": "Mất kết nối tới Server. Vui lòng kiểm tra lại mạng.",
                "du_lieu": []
            }
        thanh_cong = phan_hoi.get("ma", 500) < 400
        return {
            "thanh_cong": thanh_cong,
            "thong_bao": phan_hoi.get("thong_bao", ""),
            "du_lieu": phan_hoi.get("du_lieu")
        }

    # ── Danh mục ──────────────────────────────────────────────

    def lay_danh_muc_mon(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_MUC_MON)

    def lay_danh_muc_khoi(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_MUC_KHOI)

    # ── Nhu cầu tuyển sinh ────────────────────────────────────

    def lay_danh_sach_nhu_cau(self, trang_thai: str = None) -> dict:
        du_lieu = {"trang_thai": trang_thai} if trang_thai else {}
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_NHU_CAU, du_lieu)

    def tao_nhu_cau(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TAO_NHU_CAU, du_lieu)

    def cap_nhat_trang_thai_nhu_cau(
        self, ma_nhu_cau: str, trang_thai_moi: str, ghi_chu_tu_van: str = None
    ) -> dict:
        du_lieu = {"ma_nhu_cau": ma_nhu_cau, "trang_thai": trang_thai_moi}
        if ghi_chu_tu_van is not None:
            du_lieu["ghi_chu_tu_van"] = ghi_chu_tu_van
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_NHU_CAU, du_lieu)

    def cap_nhat_thong_tin_nhu_cau(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_NHU_CAU, du_lieu)

    # ── Phụ huynh & Học viên ──────────────────────────────────

    def lay_danh_sach_phu_huynh(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_PHU_HUYNH)

    def them_phu_huynh(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_THEM_PHU_HUYNH, du_lieu)

    def lay_danh_sach_hoc_vien(self, trang_thai: str = None) -> dict:
        du_lieu = {"trang_thai": trang_thai} if trang_thai else {}
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_HOC_VIEN, du_lieu)

    def them_hoc_vien(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_THEM_HOC_VIEN, du_lieu)

    def cap_nhat_hoc_vien(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_HOC_VIEN, du_lieu)

    # ── Đăng ký nhập học (Hợp đồng) ───────────────────────────

    def lay_danh_sach_dang_ky(self, trang_thai_hop_dong: str = None) -> dict:
        du_lieu = {"trang_thai_hop_dong": trang_thai_hop_dong} if trang_thai_hop_dong else {}
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_DANG_KY, du_lieu)

    def chot_va_tao_dang_ky(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TAO_DANG_KY, du_lieu)

    def cap_nhat_dang_ky(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_DANG_KY, du_lieu)

    def hoan_tat_dang_ky(self, ma_dang_ky: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_HOAN_TAT_DANG_KY, {"ma_dang_ky": ma_dang_ky})

    def huy_dang_ky(self, ma_dang_ky: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_HUY_DANG_KY, {"ma_dang_ky": ma_dang_ky})

