# =============================================================================
# CONTROLLER: BỘ ĐIỀU PHỐI GÓI TIN TCP - SERVER/CONTROLLERS/XU_LY_GOI_TIN.PY
# Mô tả: Nhận gói tin từ Client, kiểm tra token phiên, và định tuyến (route)
#        về đúng Handler của từng phân hệ (xac_thuc, cskh, dao_tao, ...).
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common import giao_thuc as GT
from server.utils import quan_ly_phien as QLP
from server.dao import danh_muc_dao, admin_dao
from server.controllers.phan_he import (
    xac_thuc_handler,
    cskh_handler,
    dao_tao_handler,
    qlgs_gia_su_handler,
    tai_chinh_giam_doc_handler,
    admin_ph_hv_handler
)


def xu_ly_goi_tin(goi_tin: dict, dia_chi_ip: str) -> dict:
    """Điều phối gói tin tới Handler của từng phân hệ."""
    hanh_dong = goi_tin.get("hanh_dong", "")
    phien_token = goi_tin.get("phien_token", "")
    du_lieu = goi_tin.get("du_lieu", {})

    phan_hoi = _dieu_phoi_noi_bo(hanh_dong, phien_token, du_lieu, dia_chi_ip)

    # Tự động ghi nhật ký các thao tác quan trọng (trừ hành động xem nhật ký)
    if hanh_dong not in (GT.HANH_DONG_LAY_NHAT_KY_HE_THONG, ""):
        phien = QLP.kiem_tra_phien(phien_token) if phien_token else None
        ma_tk = phien.get("ma_nguoi_dung") if phien else None
        if not hanh_dong.startswith("LAY_") or hanh_dong == GT.HANH_DONG_DANG_NHAP:
            admin_dao.ghi_nhat_ky(
                ma_tk, dia_chi_ip, hanh_dong,
                phan_hoi.get("ma", 200),
                phan_hoi.get("thong_bao", hanh_dong)
            )
    return phan_hoi


def _dieu_phoi_noi_bo(hanh_dong: str, phien_token: str, du_lieu: dict, dia_chi_ip: str) -> dict:

    # ── Hành động KHÔNG cần xác thực ──
    if hanh_dong == GT.HANH_DONG_DANG_NHAP:
        return xac_thuc_handler.xu_ly_dang_nhap(du_lieu, dia_chi_ip)
    if hanh_dong in (
        GT.HANH_DONG_LAY_CONG_THONG_TIN_TT,
        GT.HANH_DONG_CONG_KHAI_GUI_NHU_CAU,
        GT.HANH_DONG_CONG_KHAI_UNG_TUYEN_GS,
        GT.HANH_DONG_CONG_KHAI_TRA_CUU_HO_SO,
    ):
        from server.controllers.phan_he import cong_thong_tin_handler
        if hanh_dong == GT.HANH_DONG_LAY_CONG_THONG_TIN_TT:
            return cong_thong_tin_handler.lay_cong_thong_tin_tt(du_lieu)
        if hanh_dong == GT.HANH_DONG_CONG_KHAI_GUI_NHU_CAU:
            return cong_thong_tin_handler.cong_khai_gui_nhu_cau(du_lieu)
        if hanh_dong == GT.HANH_DONG_CONG_KHAI_TRA_CUU_HO_SO:
            return cong_thong_tin_handler.cong_khai_tra_cuu_ho_so(du_lieu)
        return cong_thong_tin_handler.cong_khai_ung_tuyen_gs(du_lieu)

    # ── Kiểm tra token phiên ──
    phien = QLP.kiem_tra_phien(phien_token)
    if phien is None:
        return GT.tao_goi_phan_hoi(
            GT.MA_CHUA_XAC_THUC,
            "Phiên đăng nhập hết hạn hoặc không hợp lệ. Vui lòng đăng nhập lại."
        )

    vai_tro = phien["vai_tro"]

    # ── Bảng định tuyến theo phân hệ ──
    if hanh_dong == GT.HANH_DONG_DANG_XUAT:
        return xac_thuc_handler.xu_ly_dang_xuat(phien_token)
    elif hanh_dong == GT.HANH_DONG_DOI_MAT_KHAU:
        return xac_thuc_handler.xu_ly_doi_mat_khau(du_lieu, phien)

    # Phân hệ CSKH & Tuyển sinh
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_SACH_HOC_VIEN:
        return cskh_handler.lay_danh_sach_hoc_vien(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_THEM_HOC_VIEN:
        return cskh_handler.them_hoc_vien(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_CAP_NHAT_HOC_VIEN:
        return cskh_handler.cap_nhat_hoc_vien(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_SACH_NHU_CAU:
        return cskh_handler.lay_danh_sach_nhu_cau(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_TAO_NHU_CAU:
        return cskh_handler.tao_nhu_cau(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_CAP_NHAT_NHU_CAU:
        return cskh_handler.cap_nhat_nhu_cau(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_SACH_PHU_HUYNH:
        return cskh_handler.lay_danh_sach_phu_huynh(vai_tro)
    elif hanh_dong == GT.HANH_DONG_THEM_PHU_HUYNH:
        return cskh_handler.them_phu_huynh(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_SACH_DANG_KY:
        return cskh_handler.lay_danh_sach_dang_ky(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_TAO_DANG_KY:
        return cskh_handler.tao_dang_ky(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_CAP_NHAT_DANG_KY:
        return cskh_handler.cap_nhat_dang_ky(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_HOAN_TAT_DANG_KY:
        return cskh_handler.hoan_tat_dang_ky(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_HUY_DANG_KY:
        return cskh_handler.huy_dang_ky(du_lieu, vai_tro)

    # Phân hệ Đào tạo & QLGS
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_SACH_GIA_SU:
        return dao_tao_handler.lay_danh_sach_gia_su(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_SACH_LOP:
        return dao_tao_handler.lay_danh_sach_lop(du_lieu)
    elif hanh_dong == GT.HANH_DONG_TAO_LOP:
        return dao_tao_handler.tao_lop_hoc(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_CAP_NHAT_LOP:
        return dao_tao_handler.cap_nhat_lop_hoc(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_CAP_NHAT_THONG_TIN_LOP:
        return dao_tao_handler.cap_nhat_thong_tin_lop(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_HOC_VIEN_TRONG_LOP:
        return dao_tao_handler.lay_hoc_vien_trong_lop(du_lieu)
    elif hanh_dong == GT.HANH_DONG_XEP_HOC_VIEN_VAO_LOP:
        return dao_tao_handler.xep_hoc_vien_vao_lop(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_RUT_HOC_VIEN_KHOI_LOP:
        return dao_tao_handler.rut_hoc_vien_khoi_lop(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_CHUYEN_LOP_HOC_VIEN:
        return dao_tao_handler.chuyen_lop_hoc_vien(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_LICH_LOP_HOC:
        return dao_tao_handler.lay_lich_lop_hoc(du_lieu)
    elif hanh_dong == GT.HANH_DONG_XEP_LICH_LOP:
        return dao_tao_handler.xep_lich_lop(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_DIEU_CHINH_LICH_LOP:
        return dao_tao_handler.dieu_chinh_lich_lop(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_XOA_LICH_LOP:
        return dao_tao_handler.xoa_lich_lop(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_XEM_TIEN_DO_HOC_VIEN:
        return dao_tao_handler.xem_tien_do_hoc_vien(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_LICH_RANH_GIA_SU:
        return dao_tao_handler.lay_lich_ranh_gia_su(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_PHAN_CONG_GIA_SU:
        return dao_tao_handler.phan_cong_gia_su(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_PHAN_CONG_GIA_SU:
        return dao_tao_handler.lay_phan_cong_gia_su(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_TAO_PHAN_CONG_GIA_SU:
        return dao_tao_handler.tao_phan_cong_gia_su(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_XAC_NHAN_PHAN_CONG:
        return dao_tao_handler.xac_nhan_phan_cong(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_SACH_BUOI_HOC:
        return dao_tao_handler.lay_buoi_hoc(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_TAO_BUOI_HOC:
        return dao_tao_handler.tao_buoi_hoc(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_SINH_BUOI_HOC_TU_LICH:
        return dao_tao_handler.sinh_buoi_hoc_tu_lich(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_XAC_NHAN_BUOI_HOC:
        return dao_tao_handler.xac_nhan_buoi_hoc(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_XU_LY_NGHI_DAY_BU:
        return dao_tao_handler.xu_ly_nghi_day_bu(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_TAO_DE_XUAT_NGHI_BU:
        return dao_tao_handler.tao_de_xuat_nghi_bu(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_LAY_DE_XUAT_NGHI_BU:
        return dao_tao_handler.lay_de_xuat_nghi_bu(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_DUYET_DE_XUAT_NGHI_BU:
        return dao_tao_handler.duyet_de_xuat_nghi_bu(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_HUY_DE_XUAT_NGHI_BU:
        return dao_tao_handler.huy_de_xuat_nghi_bu(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_GUI_THONG_BAO:
        return dao_tao_handler.gui_thong_bao_hoc_tap(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_LAY_THONG_BAO:
        return dao_tao_handler.lay_thong_bao(du_lieu, phien)
    elif hanh_dong == GT.HANH_DONG_DANH_DAU_DA_DOC:
        return dao_tao_handler.danh_dau_da_doc(du_lieu, phien)

    # Phân hệ QLGS & Gia sư
    elif hanh_dong == GT.HANH_DONG_THEM_UNG_VIEN_GIA_SU:
        return qlgs_gia_su_handler.them_ung_vien_gia_su(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_DUYET_UNG_VIEN_GIA_SU:
        return qlgs_gia_su_handler.duyet_ung_vien(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_CAP_NHAT_HO_SO_GIA_SU:
        return qlgs_gia_su_handler.cap_nhat_ho_so_gia_su(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_CAP_NHAT_TRANG_THAI_GS:
        return qlgs_gia_su_handler.cap_nhat_trang_thai_gs(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_CHUYEN_MON_GIA_SU:
        return qlgs_gia_su_handler.lay_chuyen_mon(du_lieu)
    elif hanh_dong == GT.HANH_DONG_DE_XUAT_CHUYEN_MON:
        return qlgs_gia_su_handler.de_xuat_chuyen_mon(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_XAC_NHAN_CHUYEN_MON:
        return qlgs_gia_su_handler.xac_nhan_chuyen_mon(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_DANG_TAI_MINH_CHUNG:
        return qlgs_gia_su_handler.dang_tai_minh_chung(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_LAY_MINH_CHUNG_GS:
        return qlgs_gia_su_handler.lay_minh_chung_gs(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_TAI_NOI_DUNG_MINH_CHUNG:
        return qlgs_gia_su_handler.lay_noi_dung_minh_chung(du_lieu)
    elif hanh_dong == GT.HANH_DONG_XAC_NHAN_BO_SUNG_GS:
        return qlgs_gia_su_handler.xac_nhan_bo_sung_gs(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_LAY_HIEU_SUAT_GIA_SU:
        return qlgs_gia_su_handler.lay_hieu_suat(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_LAY_HO_SO_CA_NHAN_GS:
        return qlgs_gia_su_handler.lay_ho_so_ca_nhan_gs(phien)
    elif hanh_dong == GT.HANH_DONG_CAP_NHAT_LICH_RANH_GS:
        return qlgs_gia_su_handler.cap_nhat_lich_ranh_gs(du_lieu, phien)
    elif hanh_dong == GT.HANH_DONG_PHAN_HOI_DE_XUAT_LOP:
        return qlgs_gia_su_handler.phan_hoi_de_xuat_lop(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_DIEM_DANH_BUOI:
        return qlgs_gia_su_handler.lay_diem_danh_buoi(du_lieu)
    elif hanh_dong == GT.HANH_DONG_DIEM_DANH:
        return qlgs_gia_su_handler.luu_diem_danh_buoi(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_THU_LAO_CA_NHAN:
        return qlgs_gia_su_handler.lay_thu_lao_ca_nhan(du_lieu, vai_tro, phien)

    # Phân hệ Kế toán & Giám đốc
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_SACH_HOA_DON:
        return tai_chinh_giam_doc_handler.lay_danh_sach_hoa_don(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_CONG_NO:
        return tai_chinh_giam_doc_handler.lay_danh_sach_hoa_don({"chi_con_no": True}, vai_tro)
    elif hanh_dong == GT.HANH_DONG_TAO_HOA_DON:
        return tai_chinh_giam_doc_handler.tao_hoa_don(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_GHI_NHAN_THANH_TOAN:
        return tai_chinh_giam_doc_handler.ghi_nhan_thanh_toan(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_LAY_LICH_SU_PHIEU_THU:
        return tai_chinh_giam_doc_handler.lay_lich_su_phieu_thu(vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_BANG_LUONG:
        return qlgs_gia_su_handler.lay_thu_lao_ca_nhan(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_TONG_HOP_BUOI_DAY:
        return tai_chinh_giam_doc_handler.tong_hop_buoi_day(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_TINH_LUU_BANG_LUONG:
        return tai_chinh_giam_doc_handler.tinh_luu_bang_luong(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_DUYET_BANG_LUONG:
        return tai_chinh_giam_doc_handler.duyet_bang_luong(du_lieu, vai_tro, phien)
    elif hanh_dong == GT.HANH_DONG_XAC_NHAN_CHI_TRA_LUONG:
        return tai_chinh_giam_doc_handler.xac_nhan_chi_tra_luong(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_CAP_NHAT_DON_GIA_THU_LAO:
        return tai_chinh_giam_doc_handler.cap_nhat_don_gia_thu_lao(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_THONG_KE_DIEU_HANH:
        return tai_chinh_giam_doc_handler.lay_thong_ke_dieu_hanh(vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_BAO_CAO_THU_CHI:
        return tai_chinh_giam_doc_handler.lay_bao_cao_thu_chi(du_lieu, vai_tro)

    # Phân hệ Quản trị hệ thống (Admin)
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_SACH_TAI_KHOAN:
        return admin_ph_hv_handler.lay_danh_sach_tai_khoan(vai_tro)
    elif hanh_dong == GT.HANH_DONG_TAO_TAI_KHOAN:
        return admin_ph_hv_handler.tao_tai_khoan(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_CAP_NHAT_TAI_KHOAN:
        return admin_ph_hv_handler.cap_nhat_tai_khoan(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_DAT_LAI_MAT_KHAU:
        return admin_ph_hv_handler.dat_lai_mat_khau(du_lieu, vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_THONG_KE_VAI_TRO:
        return admin_ph_hv_handler.lay_thong_ke_vai_tro(vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_NHAT_KY_HE_THONG:
        return admin_ph_hv_handler.lay_nhat_ky(vai_tro)
    elif hanh_dong == GT.HANH_DONG_LAY_CAU_HINH_HE_THONG:
        return admin_ph_hv_handler.lay_cau_hinh(vai_tro)
    elif hanh_dong == GT.HANH_DONG_LUU_CAU_HINH_HE_THONG:
        return admin_ph_hv_handler.luu_cau_hinh(du_lieu, vai_tro)

    # Phân hệ Phụ huynh & Học viên
    elif hanh_dong == GT.HANH_DONG_LAY_LOP_CUA_HV:
        return admin_ph_hv_handler.lay_lop_cua_hv(phien)
    elif hanh_dong == GT.HANH_DONG_LAY_THOI_KHOA_BIEU_HV:
        return admin_ph_hv_handler.lay_thoi_khoa_bieu_hv(phien)
    elif hanh_dong == GT.HANH_DONG_LAY_KET_QUA_HOC_TAP_HV:
        return admin_ph_hv_handler.lay_ket_qua_hoc_tap_hv(phien)
    elif hanh_dong == GT.HANH_DONG_LAY_HOC_PHI_PH:
        return admin_ph_hv_handler.lay_hoc_phi_ph(phien)
    elif hanh_dong == GT.HANH_DONG_LAY_PHAN_HOI:
        return admin_ph_hv_handler.lay_phan_hoi(phien)
    elif hanh_dong == GT.HANH_DONG_GUI_PHAN_HOI:
        return admin_ph_hv_handler.gui_phan_hoi(du_lieu, phien)

    # Danh mục dùng chung
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_MUC_MON:
        return GT.tao_goi_phan_hoi(
            GT.MA_THANH_CONG, "Lấy danh mục môn học thành công.",
            du_lieu=danh_muc_dao.lay_danh_sach_mon(bool(du_lieu.get("tat_ca")))
        )
    elif hanh_dong == GT.HANH_DONG_THEM_MON:
        if vai_tro not in ("admin", "dao_tao"):
            return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phòng Đào tạo hoặc Admin mới được thêm môn học.")
        try:
            sb_chuan = int(du_lieu.get("so_buoi_chuan") if du_lieu.get("so_buoi_chuan") is not None else 24)
            sb_tuan = int(du_lieu.get("so_buoi_tuan_chuan") if du_lieu.get("so_buoi_tuan_chuan") is not None else 2)
        except (TypeError, ValueError):
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Số buổi chuẩn và số buổi/tuần phải là số nguyên.")
        ok, tb = danh_muc_dao.them_mon(
            du_lieu.get("ma_mon", ""), du_lieu.get("ten_mon", ""),
            du_lieu.get("mo_ta", ""), du_lieu.get("trang_thai", "dang_day"),
            so_buoi_chuan=sb_chuan, so_buoi_tuan_chuan=sb_tuan,
        )
        return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)
    elif hanh_dong == GT.HANH_DONG_CAP_NHAT_MON:
        if vai_tro not in ("admin", "dao_tao"):
            return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phòng Đào tạo hoặc Admin mới được sửa môn học.")
        try:
            sb_chuan = int(du_lieu["so_buoi_chuan"]) if du_lieu.get("so_buoi_chuan") is not None else None
            sb_tuan = int(du_lieu["so_buoi_tuan_chuan"]) if du_lieu.get("so_buoi_tuan_chuan") is not None else None
        except (TypeError, ValueError):
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Số buổi chuẩn và số buổi/tuần phải là số nguyên.")
        ok, tb = danh_muc_dao.cap_nhat_mon(
            du_lieu.get("ma_mon"), du_lieu.get("ten_mon"),
            du_lieu.get("mo_ta"), du_lieu.get("trang_thai"),
            so_buoi_chuan=sb_chuan, so_buoi_tuan_chuan=sb_tuan,
        )
        return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_MUC_KHOI:
        return GT.tao_goi_phan_hoi(
            GT.MA_THANH_CONG, "Lấy danh mục khối lớp thành công.",
            du_lieu=danh_muc_dao.lay_danh_sach_khoi(bool(du_lieu.get("tat_ca")))
        )
    elif hanh_dong == GT.HANH_DONG_THEM_KHOI:
        if vai_tro not in ("admin", "dao_tao", "ke_toan"):
            return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền thêm khối / cấp độ.")
        try:
            don_gia_khoi = float(du_lieu.get("don_gia_chuan_buoi") if du_lieu.get("don_gia_chuan_buoi") is not None else 150000)
            dg_ol = float(du_lieu["don_gia_online"]) if du_lieu.get("don_gia_online") is not None else None
            dg_11 = float(du_lieu["don_gia_1_kem_1"]) if du_lieu.get("don_gia_1_kem_1") is not None else None
        except (TypeError, ValueError):
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Đơn giá học phí phải là số hợp lệ.")
        ok, tb = danh_muc_dao.them_khoi(
            du_lieu.get("ma_khoi", ""), du_lieu.get("ten_khoi", ""),
            du_lieu.get("cap_hoc", "thpt"), don_gia_khoi, du_lieu.get("trang_thai", "dang_ap_dung"),
            don_gia_online=dg_ol, don_gia_1_kem_1=dg_11,
        )
        return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)
    elif hanh_dong == GT.HANH_DONG_CAP_NHAT_KHOI:
        if vai_tro not in ("admin", "dao_tao", "ke_toan"):
            return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền cập nhật khối / mức học phí.")
        try:
            don_gia_moi = float(du_lieu["don_gia_chuan_buoi"]) if du_lieu.get("don_gia_chuan_buoi") is not None else None
            dg_ol = float(du_lieu["don_gia_online"]) if du_lieu.get("don_gia_online") is not None else None
            dg_11 = float(du_lieu["don_gia_1_kem_1"]) if du_lieu.get("don_gia_1_kem_1") is not None else None
        except (TypeError, ValueError):
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Đơn giá học phí phải là số hợp lệ.")
        ok, tb = danh_muc_dao.cap_nhat_khoi(
            du_lieu.get("ma_khoi"), du_lieu.get("ten_khoi"),
            du_lieu.get("cap_hoc"), don_gia_moi, du_lieu.get("trang_thai"),
            don_gia_online=dg_ol, don_gia_1_kem_1=dg_11,
        )
        return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_SACH_PHONG:
        return GT.tao_goi_phan_hoi(
            GT.MA_THANH_CONG, "Lấy danh sách phòng học thành công.",
            du_lieu=danh_muc_dao.lay_danh_sach_phong()
        )
    elif hanh_dong == GT.HANH_DONG_LAY_DANH_SACH_CA_HOC:
        return GT.tao_goi_phan_hoi(
            GT.MA_THANH_CONG, "Lấy danh sách ca học thành công.",
            du_lieu=danh_muc_dao.lay_danh_sach_ca_hoc()
        )

    return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, f"Hành động không được nhận dạng: '{hanh_dong}'")
