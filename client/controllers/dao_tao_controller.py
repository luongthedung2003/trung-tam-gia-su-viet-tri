# =============================================================================
# CLIENT CONTROLLER: PHÒNG ĐÀO TẠO - CLIENT/CONTROLLERS/DAO_TAO_CONTROLLER.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common import giao_thuc as GT
from client.models.phien_dang_nhap import PhienDangNhap
from client.utils.ket_noi_server import KetNoiServer


class DaoTaoController:
    """Controller xử lý các yêu cầu mạng cho phân hệ Phòng Đào Tạo."""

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

    # Danh mục
    def lay_danh_muc_mon(self, tat_ca: bool = False) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_MUC_MON, {"tat_ca": tat_ca})

    def them_mon(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_THEM_MON, du_lieu)

    def cap_nhat_mon(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_MON, du_lieu)

    def lay_danh_muc_khoi(self, tat_ca: bool = False) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_MUC_KHOI, {"tat_ca": tat_ca})

    def them_khoi(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_THEM_KHOI, du_lieu)

    def cap_nhat_khoi(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_KHOI, du_lieu)

    def lay_danh_sach_phong(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_PHONG)

    def lay_danh_sach_ca_hoc(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_CA_HOC)

    # Học viên
    def lay_danh_sach_hoc_vien(self, trang_thai: str = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_HOC_VIEN, {"trang_thai": trang_thai} if trang_thai else {})

    def cap_nhat_hoc_vien(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_HOC_VIEN, du_lieu)

    # Lớp học & Học viên trong lớp
    def lay_danh_sach_lop(self, trang_thai: str = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_LOP, {"trang_thai": trang_thai} if trang_thai else {})

    def tao_lop_hoc(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TAO_LOP, du_lieu)

    def cap_nhat_trang_thai_lop(self, ma_lop: str, trang_thai: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_LOP, {"ma_lop": ma_lop, "trang_thai": trang_thai})

    def cap_nhat_thong_tin_lop(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_THONG_TIN_LOP, du_lieu)

    def lay_hoc_vien_trong_lop(self, ma_lop: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_HOC_VIEN_TRONG_LOP, {"ma_lop": ma_lop})

    def lay_hop_dong_cho_xep_lop(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_DANG_KY, {"trang_thai_hop_dong": "cho_xep_lop"})

    def xep_hoc_vien_vao_lop(self, ma_lop: str, ma_dang_ky: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_XEP_HOC_VIEN_VAO_LOP, {"ma_lop": ma_lop, "ma_dang_ky": ma_dang_ky})

    def rut_hoc_vien_khoi_lop(self, ma_lop: str, ma_hoc_vien: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_RUT_HOC_VIEN_KHOI_LOP, {"ma_lop": ma_lop, "ma_hoc_vien": ma_hoc_vien})

    def khoi_phuc_hoc_vien_lop(self, ma_lop: str, ma_hoc_vien: str) -> dict:
        return self._gui_yeu_cau(
            GT.HANH_DONG_RUT_HOC_VIEN_KHOI_LOP,
            {"ma_lop": ma_lop, "ma_hoc_vien": ma_hoc_vien, "khoi_phuc": True},
        )

    def chuyen_lop_hoc_vien(self, ma_lop_cu: str, ma_lop_moi: str, ma_hoc_vien: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CHUYEN_LOP_HOC_VIEN, {"ma_lop_cu": ma_lop_cu, "ma_lop_moi": ma_lop_moi, "ma_hoc_vien": ma_hoc_vien})

    # Lịch học cố định
    def lay_lich_lop_hoc(self, ma_lop: str = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_LICH_LOP_HOC, {"ma_lop": ma_lop} if ma_lop else {})

    def xep_lich_lop(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_XEP_LICH_LOP, du_lieu)

    def dieu_chinh_lich_lop(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_DIEU_CHINH_LICH_LOP, du_lieu)

    def xoa_lich_lop(self, ma_lich_lop: int) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_XOA_LICH_LOP, {"ma_lich_lop": ma_lich_lop})

    # Phân công gia sư & Lịch khả dụng
    def lay_lich_ranh_gia_su(self, ma_gia_su: str = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_LICH_RANH_GIA_SU, {"ma_gia_su": ma_gia_su} if ma_gia_su else {})

    def tim_gia_su_phu_hop(self, ma_mon: str, ma_khoi: str, ma_lop: str = None) -> dict:
        dl = {"ma_mon": ma_mon, "ma_khoi": ma_khoi}
        if ma_lop:
            dl["ma_lop"] = ma_lop
        return self._gui_yeu_cau(GT.HANH_DONG_PHAN_CONG_GIA_SU, dl)

    def lay_danh_sach_phan_cong(self, ma_lop: str = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_PHAN_CONG_GIA_SU, {"ma_lop": ma_lop} if ma_lop else {})

    def tao_phan_cong_gia_su(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TAO_PHAN_CONG_GIA_SU, du_lieu)

    def xac_nhan_phan_cong(self, ma_phan_cong: int) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_XAC_NHAN_PHAN_CONG, {"ma_phan_cong": ma_phan_cong})

    def ket_thuc_phan_cong(self, ma_phan_cong: int) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_XAC_NHAN_PHAN_CONG, {"ma_phan_cong": ma_phan_cong, "ket_thuc": True})

    # Buổi học, Tiến độ & Thông báo
    def lay_danh_sach_buoi_hoc(self, ma_lop: str = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_BUOI_HOC, {"ma_lop": ma_lop} if ma_lop else {})

    def tao_buoi_hoc(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TAO_BUOI_HOC, du_lieu)

    def sinh_buoi_hoc_tu_lich(
        self,
        ma_lop: str,
        tu_ngay: str | None = None,
        den_ngay: str | None = None,
        so_buoi_can_tao: int | None = None,
    ) -> dict:
        dl = {"ma_lop": ma_lop}
        if tu_ngay:
            dl["tu_ngay"] = tu_ngay
        if den_ngay:
            dl["den_ngay"] = den_ngay
        if so_buoi_can_tao is not None:
            dl["so_buoi_can_tao"] = int(so_buoi_can_tao)
        return self._gui_yeu_cau(GT.HANH_DONG_SINH_BUOI_HOC_TU_LICH, dl)

    def xac_nhan_buoi_hoc(self, ma_buoi_hoc: str, trang_thai: str = "hoan_thanh") -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_XAC_NHAN_BUOI_HOC, {"ma_buoi_hoc": ma_buoi_hoc, "trang_thai": trang_thai})

    def xu_ly_nghi_day_bu(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_XU_LY_NGHI_DAY_BU, du_lieu)

    def lay_de_xuat_nghi_bu(self, trang_thai_duyet: str = "") -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DE_XUAT_NGHI_BU, {"trang_thai_duyet": trang_thai_duyet} if trang_thai_duyet else {})

    def duyet_de_xuat_nghi_bu(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_DUYET_DE_XUAT_NGHI_BU, du_lieu)

    def xem_tien_do_hoc_vien(self, ma_lop: str = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_XEM_TIEN_DO_HOC_VIEN, {"ma_lop": ma_lop} if ma_lop else {})

    def gui_thong_bao(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_GUI_THONG_BAO, du_lieu)

    def lay_thong_bao(self, tat_ca: bool = False) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_THONG_BAO, {"tat_ca": tat_ca})

