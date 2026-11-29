# =============================================================================
# HANDLER: CSKH & TUYỂN SINH - SERVER/CONTROLLERS/PHAN_HE/CSKH_HANDLER.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from common import giao_thuc as GT
from server.dao import (
    hoc_vien_dao, nhu_cau_dao, phu_huynh_dao,
    dang_ky_dao, danh_muc_dao
)


def lay_danh_sach_hoc_vien(du_lieu: dict, vai_tro: str) -> dict:
    quyen = ["admin", "giam_doc", "dao_tao", "cskh", "qlgs"]
    if vai_tro not in quyen:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Bạn không có quyền xem danh sách học viên.")

    trang_thai = du_lieu.get("trang_thai")
    danh_sach = hoc_vien_dao.lay_tat_ca(trang_thai)
    return GT.tao_goi_phan_hoi(
        GT.MA_THANH_CONG,
        f"Lấy danh sách học viên thành công. Tổng: {len(danh_sach)} học viên.",
        du_lieu=[hv.thanh_dict() for hv in danh_sach]
    )


def them_hoc_vien(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "cskh", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền thêm học viên.")

    from server.models.hoc_vien import HocVien
    if not du_lieu.get("ma_hoc_vien"):
        du_lieu["ma_hoc_vien"] = danh_muc_dao.sinh_ma_tu_dong("hoc_vien", "ma_hoc_vien", "HV", 3)
    hoc_vien = HocVien.tu_dong_du_lieu(du_lieu)
    thanh_cong = hoc_vien_dao.them_moi(hoc_vien)
    if thanh_cong:
        return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI, f"Thêm học viên {hoc_vien.ho_ten_hoc_vien} ({hoc_vien.ma_hoc_vien}) thành công.")
    return GT.tao_goi_phan_hoi(GT.MA_LOI_MAY_CHU, "Thêm học viên thất bại. Kiểm tra lại dữ liệu đầu vào.")


def cap_nhat_hoc_vien(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "cskh", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền cập nhật học viên.")
    ma_hv = du_lieu.get("ma_hoc_vien")
    if not ma_hv:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu mã học viên.")
    if "trang_thai" in du_lieu and "ho_ten_hoc_vien" not in du_lieu:
        ok = hoc_vien_dao.cap_nhat_trang_thai(ma_hv, du_lieu["trang_thai"])
    else:
        ok = hoc_vien_dao.cap_nhat_ho_so(ma_hv, du_lieu)
    return GT.tao_goi_phan_hoi(
        GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU,
        f"Cập nhật học viên {ma_hv} thành công." if ok else "Không có thay đổi hoặc lỗi cập nhật."
    )


def lay_danh_sach_nhu_cau(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    trang_thai = du_lieu.get("trang_thai") or None
    ma_nv_cskh = None
    if du_lieu.get("chi_cua_toi") and vai_tro == "cskh":
        ma_nv_cskh = danh_muc_dao.lay_ma_nhan_vien_theo_tai_khoan(phien.get("ma_nguoi_dung"))
    elif vai_tro == "phu_huynh":
        danh_sach = nhu_cau_dao.lay_tat_ca(trang_thai, None)
        ds_cua_ph = [nc for nc in danh_sach if nc.ma_phu_huynh == du_lieu.get("ma_phu_huynh")]
        return GT.tao_goi_phan_hoi(
            GT.MA_THANH_CONG, f"Lấy nhu cầu thành công. Tổng: {len(ds_cua_ph)}.",
            du_lieu=[nc.thanh_dict() for nc in ds_cua_ph]
        )

    danh_sach = nhu_cau_dao.lay_tat_ca(trang_thai, ma_nv_cskh)
    return GT.tao_goi_phan_hoi(
        GT.MA_THANH_CONG,
        f"Lấy danh sách nhu cầu thành công. Tổng: {len(danh_sach)}.",
        du_lieu=[nc.thanh_dict() for nc in danh_sach]
    )


def tao_nhu_cau(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    if vai_tro not in ["admin", "cskh", "phu_huynh"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền tạo nhu cầu tuyển sinh.")

    if not du_lieu.get("ma_phu_huynh") or not du_lieu.get("ten_hoc_vien_du_tuyen") or not du_lieu.get("ma_khoi") or not du_lieu.get("ma_mon"):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Vui lòng nhập đầy đủ: Phụ huynh, Tên học viên, Khối và Môn học.")

    from server.models.nhu_cau import NhuCauTuyenSinh
    if not du_lieu.get("ma_nhu_cau"):
        du_lieu["ma_nhu_cau"] = danh_muc_dao.sinh_ma_tu_dong("nhu_cau_tuyen_sinh", "ma_nhu_cau", "NC", 3)
    if not du_lieu.get("ma_nhan_vien_cskh") and vai_tro in ["cskh", "admin"]:
        du_lieu["ma_nhan_vien_cskh"] = danh_muc_dao.lay_ma_nhan_vien_theo_tai_khoan(phien.get("ma_nguoi_dung"))

    nhu_cau = NhuCauTuyenSinh.tu_dong_du_lieu(du_lieu)
    thanh_cong = nhu_cau_dao.them_moi(nhu_cau)
    if thanh_cong:
        return GT.tao_goi_phan_hoi(
            GT.MA_TAO_MOI,
            f"Tiếp nhận nhu cầu {nhu_cau.ma_nhu_cau} cho học viên '{nhu_cau.ten_hoc_vien_du_tuyen}' thành công.",
            du_lieu=nhu_cau.thanh_dict()
        )
    return GT.tao_goi_phan_hoi(GT.MA_LOI_MAY_CHU, "Tiếp nhận nhu cầu thất bại. Kiểm tra lại dữ liệu.")


def cap_nhat_nhu_cau(du_lieu: dict, vai_tro: str, phien: dict = None) -> dict:
    if vai_tro not in ["admin", "cskh", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền cập nhật nhu cầu.")

    ma_nhu_cau = du_lieu.get("ma_nhu_cau")
    if not ma_nhu_cau:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu mã nhu cầu.")

    # Nếu có ten_hoc_vien_du_tuyen -> cập nhật thông tin chi tiết nhu cầu
    if "ten_hoc_vien_du_tuyen" in du_lieu:
        ok = nhu_cau_dao.cap_nhat_thong_tin(ma_nhu_cau, du_lieu)
        if ok:
            return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Cập nhật thông tin nhu cầu {ma_nhu_cau} thành công.")
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, f"Không có thay đổi hoặc không tìm thấy {ma_nhu_cau}.")

    trang_thai_moi = du_lieu.get("trang_thai")
    if not trang_thai_moi:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu trạng thái mới.")

    ma_nv = danh_muc_dao.lay_ma_nhan_vien_theo_tai_khoan(phien.get("ma_nguoi_dung")) if phien else None
    ghi_chu_tu_van = du_lieu.get("ghi_chu_tu_van")
    thanh_cong = nhu_cau_dao.cap_nhat_trang_thai(ma_nhu_cau, trang_thai_moi, ma_nv, ghi_chu_tu_van)
    if thanh_cong:
        return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Cập nhật nhu cầu {ma_nhu_cau} thành công.")
    return GT.tao_goi_phan_hoi(
        GT.MA_LOI_YEU_CAU,
        f"Không thể cập nhật trạng thái cho {ma_nhu_cau} (nhu cầu đã chốt hợp đồng hoặc không tồn tại)."
    )


def lay_danh_sach_phu_huynh(vai_tro: str) -> dict:
    if vai_tro not in ["admin", "cskh", "dao_tao", "giam_doc", "ke_toan"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem hồ sơ phụ huynh.")

    danh_sach = phu_huynh_dao.lay_tat_ca()
    return GT.tao_goi_phan_hoi(
        GT.MA_THANH_CONG,
        f"Lấy danh sách phụ huynh thành công. Tổng: {len(danh_sach)}.",
        du_lieu=[ph.thanh_dict() for ph in danh_sach]
    )


def them_phu_huynh(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "cskh"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ CSKH hoặc Admin mới được thêm phụ huynh.")

    ho_ten = (du_lieu.get("ho_ten_phu_huynh") or "").strip()
    sdt = (du_lieu.get("so_dien_thoai") or "").strip()
    if not ho_ten or not sdt:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Họ tên và số điện thoại phụ huynh không được để trống.")

    ok, thong_bao, ph = phu_huynh_dao.them_moi_kem_tai_khoan(
        ho_ten=ho_ten, so_dien_thoai=sdt,
        email=du_lieu.get("email"), dia_chi=du_lieu.get("dia_chi"),
        nghe_nghiep=du_lieu.get("nghe_nghiep")
    )
    if ok:
        return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI, thong_bao, du_lieu=ph.thanh_dict())
    return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, thong_bao)


def lay_danh_sach_dang_ky(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "cskh", "dao_tao", "ke_toan", "giam_doc"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem hợp đồng đăng ký.")

    trang_thai = du_lieu.get("trang_thai_hop_dong") or None
    danh_sach = dang_ky_dao.lay_tat_ca(trang_thai)
    return GT.tao_goi_phan_hoi(
        GT.MA_THANH_CONG,
        f"Lấy danh sách đăng ký nhập học thành công. Tổng: {len(danh_sach)}.",
        du_lieu=[dk.thanh_dict() for dk in danh_sach]
    )


def tao_dang_ky(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    if vai_tro not in ["admin", "cskh"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ CSKH hoặc Admin mới được lập hợp đồng đăng ký.")

    ma_nv = danh_muc_dao.lay_ma_nhan_vien_theo_tai_khoan(phien.get("ma_nguoi_dung"))
    ok, thong_bao, dk = dang_ky_dao.tao_hop_dong_tu_nhu_cau(du_lieu, ma_nv)
    if ok:
        return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI, thong_bao, du_lieu=dk.thanh_dict())
    return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, thong_bao)


def cap_nhat_dang_ky(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "cskh"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền cập nhật đăng ký.")
    ma_dk = du_lieu.get("ma_dang_ky")
    if not ma_dk:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu mã đăng ký.")
    ok, tb = dang_ky_dao.cap_nhat_dang_ky(
        ma_dk,
        float(du_lieu.get("muc_phi_thoa_thuan") or 160000),
        int(du_lieu.get("so_buoi_tuan") or 2),
        int(du_lieu.get("thoi_luong_moi_buoi") or 90),
        du_lieu.get("hinh_thuc_hoc") or "tai_trung_tam",
        du_lieu.get("dia_diem_hoc") or "",
        du_lieu.get("dieu_khoan_cam_ket") or ""
    )
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def hoan_tat_dang_ky(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "cskh"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền hoàn tất đăng ký.")
    ma_dk = du_lieu.get("ma_dang_ky")
    ok, tb = dang_ky_dao.cap_nhat_trang_thai_dang_ky(ma_dk, "cho_xep_lop")
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def huy_dang_ky(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "cskh"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền hủy đăng ký.")
    ma_dk = du_lieu.get("ma_dang_ky")
    ok, tb = dang_ky_dao.cap_nhat_trang_thai_dang_ky(ma_dk, "da_huy")
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)

