# =============================================================================
# CLIENT CONTROLLER: QLGS & GIA SƯ - CLIENT/CONTROLLERS/QLGS_GIA_SU_CONTROLLER.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common import giao_thuc as GT
from client.models.phien_dang_nhap import PhienDangNhap
from client.utils.ket_noi_server import KetNoiServer


class QlgsGiaSuController:
    """Controller xử lý các yêu cầu mạng cho phân hệ QLGS và Gia sư."""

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

    # QLGS
    def lay_danh_sach_gia_su(self, trang_thai: str = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_GIA_SU, {"trang_thai": trang_thai} if trang_thai else {})

    def them_ung_vien(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_THEM_UNG_VIEN_GIA_SU, du_lieu)

    def duyet_ung_vien(self, ma_gia_su: str, trang_thai: str, diem_day_thu: float = None, ghi_chu: str = "") -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_DUYET_UNG_VIEN_GIA_SU, {
            "ma_gia_su": ma_gia_su, "trang_thai": trang_thai,
            "diem_day_thu_15p": diem_day_thu, "ghi_chu": ghi_chu,
        })

    def cap_nhat_ho_so_gs(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_HO_SO_GIA_SU, du_lieu)

    def cap_nhat_trang_thai_gs(self, ma_gia_su: str, trang_thai: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_TRANG_THAI_GS, {"ma_gia_su": ma_gia_su, "trang_thai": trang_thai})

    def lay_chuyen_mon(self, ma_gia_su: str = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_CHUYEN_MON_GIA_SU, {"ma_gia_su": ma_gia_su} if ma_gia_su else {})

    def de_xuat_chuyen_mon(self, ma_mon: str, ma_khoi: str = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_DE_XUAT_CHUYEN_MON, {"ma_mon": ma_mon, "ma_khoi": ma_khoi})

    def xac_nhan_chuyen_mon(self, ma_chuyen_mon: int, trang_thai: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_XAC_NHAN_CHUYEN_MON, {"ma_chuyen_mon": ma_chuyen_mon, "trang_thai_xac_minh": trang_thai})

    def dang_tai_minh_chung(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_DANG_TAI_MINH_CHUNG, du_lieu)

    def lay_minh_chung_gs(self, ma_gia_su: str = None, trang_thai_duyet: str = None) -> dict:
        dl = {}
        if ma_gia_su:
            dl["ma_gia_su"] = ma_gia_su
        if trang_thai_duyet:
            dl["trang_thai_duyet"] = trang_thai_duyet
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_MINH_CHUNG_GS, dl)

    def lay_noi_dung_minh_chung(self, ma_minh_chung: int) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TAI_NOI_DUNG_MINH_CHUNG, {"ma_minh_chung": ma_minh_chung})

    def xac_nhan_bo_sung_gs(self, ma_gia_su: str, chap_nhan: bool = True, ghi_chu: str = "") -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_XAC_NHAN_BO_SUNG_GS, {
            "ma_gia_su": ma_gia_su, "chap_nhan": chap_nhan, "ghi_chu": ghi_chu
        })

    def lay_danh_muc_mon(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_MUC_MON)

    def lay_danh_muc_khoi(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_MUC_KHOI)

    def lay_hieu_suat(self, ma_gia_su: str = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_HIEU_SUAT_GIA_SU, {"ma_gia_su": ma_gia_su} if ma_gia_su else {})

    def gui_thong_bao(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_GUI_THONG_BAO, du_lieu)

    # Gia sư cá nhân
    def lay_ho_so_ca_nhan(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_HO_SO_CA_NHAN_GS)

    def lay_lich_ranh(self, ma_gia_su: str = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_LICH_RANH_GIA_SU, {"ma_gia_su": ma_gia_su} if ma_gia_su else {})

    def cap_nhat_lich_ranh(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_CAP_NHAT_LICH_RANH_GS, du_lieu)

    def lay_danh_sach_ca_hoc(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_CA_HOC)

    def lay_danh_sach_phan_cong(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_PHAN_CONG_GIA_SU)

    def phan_hoi_de_xuat(self, ma_phan_cong: int, chap_nhan: bool, ly_do: str = "") -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_PHAN_HOI_DE_XUAT_LOP, {
            "ma_phan_cong": ma_phan_cong, "chap_nhan": chap_nhan, "ly_do": ly_do
        })

    def lay_danh_sach_lop(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_LOP)

    def lay_hoc_vien_trong_lop(self, ma_lop: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_HOC_VIEN_TRONG_LOP, {"ma_lop": ma_lop})

    def lay_danh_sach_phong(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_PHONG)

    def lay_danh_sach_buoi_hoc(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DANH_SACH_BUOI_HOC)

    def xac_nhan_buoi_day(self, ma_buoi_hoc: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_XAC_NHAN_BUOI_HOC, {"ma_buoi_hoc": ma_buoi_hoc, "trang_thai": "hoan_thanh"})

    def tao_de_xuat_nghi_bu(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_TAO_DE_XUAT_NGHI_BU, du_lieu)

    def lay_de_xuat_nghi_bu(self, trang_thai_duyet: str = "") -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DE_XUAT_NGHI_BU, {"trang_thai_duyet": trang_thai_duyet} if trang_thai_duyet else {})

    def huy_de_xuat_nghi_bu(self, ma_de_xuat: int) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_HUY_DE_XUAT_NGHI_BU, {"ma_de_xuat": ma_de_xuat})

    def lay_diem_danh_buoi(self, ma_buoi_hoc: str) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_DIEM_DANH_BUOI, {"ma_buoi_hoc": ma_buoi_hoc})

    def luu_diem_danh(self, du_lieu: dict) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_DIEM_DANH, du_lieu)

    def lay_thu_lao(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_THU_LAO_CA_NHAN)

    def lay_thong_bao(self) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_LAY_THONG_BAO)

    def danh_dau_da_doc(self, ma_thong_bao: str | None = None) -> dict:
        return self._gui_yeu_cau(GT.HANH_DONG_DANH_DAU_DA_DOC, {"ma_thong_bao": ma_thong_bao} if ma_thong_bao else {})

