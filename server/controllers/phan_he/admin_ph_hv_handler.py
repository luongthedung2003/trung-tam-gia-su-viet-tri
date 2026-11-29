# =============================================================================
# HANDLER: ADMIN, PHỤ HUYNH & HỌC VIÊN - ADMIN_PH_HV_HANDLER.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from common import giao_thuc as GT
from server.dao import admin_dao, ph_hv_dao


# ─────────────────────────────────────────────────────
# ADMIN HANDLERS
# ─────────────────────────────────────────────────────

def lay_danh_sach_tai_khoan(vai_tro: str) -> dict:
    if vai_tro != "admin":
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Quản trị hệ thống mới được xem danh sách tài khoản.")
    ds = admin_dao.lay_danh_sach_tai_khoan()
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} tài khoản.", du_lieu=ds)


def tao_tai_khoan(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro != "admin":
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Quản trị hệ thống mới được tạo tài khoản.")
    ten_dn = (du_lieu.get("ten_dang_nhap") or "").strip()
    mk = (du_lieu.get("mat_khau") or "").strip()
    vt = du_lieu.get("vai_tro", "cskh")
    if not ten_dn or not mk:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Tên đăng nhập và mật khẩu không được để trống.")
    ok, tb = admin_dao.tao_tai_khoan(
        ten_dn, mk, vt, du_lieu.get("trang_thai", "hoat_dong"),
        ho_ten=du_lieu.get("ho_ten", ""),
        so_dien_thoai=du_lieu.get("so_dien_thoai", ""),
    )
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)


def cap_nhat_tai_khoan(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro != "admin":
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Admin mới được sửa tài khoản.")
    ok, tb = admin_dao.cap_nhat_tai_khoan(du_lieu.get("ma_nguoi_dung"), du_lieu.get("vai_tro"), du_lieu.get("trang_thai"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def dat_lai_mat_khau(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro != "admin":
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Admin mới được đặt lại mật khẩu.")
    mk = (du_lieu.get("mat_khau_moi") or "").strip()
    if not mk:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Mật khẩu mới không được trống.")
    ok, tb = admin_dao.dat_lai_mat_khau(du_lieu.get("ma_nguoi_dung"), mk)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def lay_thong_ke_vai_tro(vai_tro: str) -> dict:
    if vai_tro != "admin":
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem vai trò phân quyền.")
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, "Lấy vai trò thành công.", du_lieu=admin_dao.lay_thong_ke_vai_tro())


def lay_nhat_ky(vai_tro: str) -> dict:
    if vai_tro != "admin":
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Admin mới được xem nhật ký hệ thống.")
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, "Lấy nhật ký thành công.", du_lieu=admin_dao.lay_nhat_ky_he_thong())


def lay_cau_hinh(vai_tro: str) -> dict:
    if vai_tro != "admin":
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Admin mới xem cấu hình hệ thống.")
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, "Lấy cấu hình thành công.", du_lieu=admin_dao.lay_cau_hinh_he_thong())


def luu_cau_hinh(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro != "admin":
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Admin mới sửa cấu hình hệ thống.")
    ok, tb = admin_dao.luu_cau_hinh_he_thong(du_lieu)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


# ─────────────────────────────────────────────────────
# PHỤ HUYNH & HỌC VIÊN HANDLERS
# ─────────────────────────────────────────────────────

def lay_lop_cua_hv(phien: dict) -> dict:
    ds = ph_hv_dao.lay_lop_cua_hv(phien.get("ma_nguoi_dung"), phien.get("vai_tro"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} lớp học.", du_lieu=ds)


def lay_thoi_khoa_bieu_hv(phien: dict) -> dict:
    ds = ph_hv_dao.lay_thoi_khoa_bieu_hv(phien.get("ma_nguoi_dung"), phien.get("vai_tro"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} buổi trong TKB.", du_lieu=ds)


def lay_ket_qua_hoc_tap_hv(phien: dict) -> dict:
    ds = ph_hv_dao.lay_ket_qua_hoc_tap_hv(phien.get("ma_nguoi_dung"), phien.get("vai_tro"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} lượt điểm danh.", du_lieu=ds)


def lay_hoc_phi_ph(phien: dict) -> dict:
    dl = ph_hv_dao.lay_hoc_phi_phu_huynh(phien.get("ma_nguoi_dung"), phien.get("vai_tro"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, "Lấy thông tin học phí thành công.", du_lieu=dl)


def lay_phan_hoi(phien: dict) -> dict:
    ds = ph_hv_dao.lay_phan_hoi_danh_gia(phien.get("ma_nguoi_dung"), phien.get("vai_tro"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} đánh giá / phản hồi.", du_lieu=ds)


def gui_phan_hoi(du_lieu: dict, phien: dict) -> dict:
    if phien.get("vai_tro") not in ("phu_huynh", "hoc_vien", "admin"):
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phụ huynh hoặc Học viên mới gửi đánh giá chất lượng.")
    ok, tb = ph_hv_dao.gui_phan_hoi_danh_gia(phien.get("ma_nguoi_dung"), phien.get("vai_tro"), du_lieu)
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)

