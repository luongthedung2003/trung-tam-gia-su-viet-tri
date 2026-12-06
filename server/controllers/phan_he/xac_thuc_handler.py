# =============================================================================
# HANDLER: XÁC THỰC - SERVER/CONTROLLERS/PHAN_HE/XAC_THUC_HANDLER.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from common import giao_thuc as GT
from common.cau_hinh import trich_xuat_quyen_vai_tro
from server.utils import quan_ly_phien as QLP
from server.dao import tai_khoan_dao, admin_dao


def xu_ly_dang_nhap(du_lieu: dict, dia_chi_ip: str) -> dict:
    """Xử lý yêu cầu đăng nhập từ Client."""
    ten_dang_nhap = du_lieu.get("ten_dang_nhap", "").strip()
    mat_khau = du_lieu.get("mat_khau", "").strip()

    if not ten_dang_nhap or not mat_khau:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Tên đăng nhập và mật khẩu không được để trống.")

    tai_khoan = tai_khoan_dao.xac_thuc_dang_nhap(ten_dang_nhap, mat_khau)
    if not tai_khoan:
        return GT.tao_goi_phan_hoi(GT.MA_CHUA_XAC_THUC, "Sai tên đăng nhập hoặc mật khẩu.")

    if not tai_khoan.la_hoat_dong():
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Tài khoản đang bị tạm khóa hoặc chưa kích hoạt.")

    token = QLP.tao_phien(tai_khoan.ma_nguoi_dung, tai_khoan.vai_tro, dia_chi_ip)
    cau_hinh = admin_dao.lay_cau_hinh_he_thong()
    quyen_mt = trich_xuat_quyen_vai_tro(cau_hinh.get("ma_tran_phan_quyen") or {}, tai_khoan.vai_tro)
    return GT.tao_goi_phan_hoi(
        GT.MA_THANH_CONG,
        f"Đăng nhập thành công. Chào mừng {tai_khoan.ten_dang_nhap}!",
        du_lieu={
            **tai_khoan.thanh_dict(),
            "phien_token": token,
            "quyen_ma_tran": quyen_mt,
        }
    )


def xu_ly_dang_xuat(phien_token: str) -> dict:
    """Xử lý yêu cầu đăng xuất."""
    QLP.huy_phien(phien_token)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, "Đăng xuất thành công.")


def xu_ly_doi_mat_khau(du_lieu: dict, phien: dict) -> dict:
    """Xử lý yêu cầu tự đổi mật khẩu của người dùng đang đăng nhập."""
    mk_cu = (du_lieu.get("mat_khau_cu") or "").strip()
    mk_moi = (du_lieu.get("mat_khau_moi") or "").strip()
    xac_nhan = (du_lieu.get("xac_nhan_mat_khau") or "").strip()
    if xac_nhan and xac_nhan != mk_moi:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Xác nhận mật khẩu mới không khớp.")
    ok, tb = tai_khoan_dao.doi_mat_khau(phien.get("ma_nguoi_dung"), mk_cu, mk_moi)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)

