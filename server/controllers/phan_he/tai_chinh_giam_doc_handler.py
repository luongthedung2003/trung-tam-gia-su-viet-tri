# =============================================================================
# HANDLER: KẾ TOÁN & GIÁM ĐỐC - SERVER/CONTROLLERS/PHAN_HE/TAI_CHINH_GIAM_DOC_HANDLER.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from common import giao_thuc as GT
from server.dao import tai_chinh_dao, danh_muc_dao


def lay_danh_sach_hoa_don(du_lieu: dict, vai_tro: str = "ke_toan") -> dict:
    if vai_tro not in ["admin", "ke_toan", "giam_doc"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem danh sách hóa đơn.")
    ds = tai_chinh_dao.lay_danh_sach_hoa_don(bool(du_lieu.get("chi_con_no")))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} hóa đơn.", du_lieu=ds)


def tao_hoa_don(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "ke_toan"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Kế toán mới có quyền phát hành hóa đơn.")
    thang_nam = du_lieu.get("thang_nam", "")
    han_dong = du_lieu.get("han_dong_tien", "")
    if du_lieu.get("hang_loat"):
        ok, tb = tai_chinh_dao.tao_hoa_don_hang_loat(thang_nam, han_dong)
        return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)
    ma_dk = du_lieu.get("ma_dang_ky")
    if not ma_dk:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu mã hợp đồng đăng ký.")
    sb_raw = du_lieu.get("tong_so_buoi_hoc")
    try:
        so_buoi = int(sb_raw) if sb_raw is not None and str(sb_raw).strip() != "" else None
    except (TypeError, ValueError):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Số buổi học tính phí phải là số nguyên.")
    ok, tb = tai_chinh_dao.tao_hoa_don_hoc_phi(ma_dk, thang_nam, so_buoi, han_dong)
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)


def ghi_nhan_thanh_toan(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    if vai_tro not in ["admin", "ke_toan"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Kế toán mới được lập phiếu thu.")
    try:
        so_tien = float(du_lieu.get("so_tien_thu") or 0)
    except (TypeError, ValueError):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Số tiền thu phải là số hợp lệ.")
    ma_nv = danh_muc_dao.lay_ma_nhan_vien_theo_tai_khoan(phien.get("ma_nguoi_dung"))
    ok, tb = tai_chinh_dao.ghi_nhan_thanh_toan(
        du_lieu.get("ma_hoa_don"),
        so_tien,
        du_lieu.get("hinh_thuc_nop", "chuyen_khoan_vietqr"),
        du_lieu.get("ma_giao_dich_ngan_hang", ""),
        ma_nv,
        du_lieu.get("ghi_chu", "")
    )
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)


def lay_lich_su_phieu_thu(vai_tro: str = "ke_toan") -> dict:
    if vai_tro not in ["admin", "ke_toan", "giam_doc"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem lịch sử phiếu thu.")
    ds = tai_chinh_dao.lay_lich_su_phieu_thu()
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} phiếu thu.", du_lieu=ds)


def tong_hop_buoi_day(du_lieu: dict, vai_tro: str = "ke_toan") -> dict:
    if vai_tro not in ["admin", "ke_toan", "giam_doc"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền tổng hợp buổi dạy tính lương.")
    ds = tai_chinh_dao.tong_hop_buoi_day_thang(du_lieu.get("thang_nam", ""))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng hợp {len(ds)} gia sư.", du_lieu=ds)


def tinh_luu_bang_luong(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "ke_toan"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Kế toán mới lập bảng lương.")
    thang_nam = du_lieu.get("thang_nam")
    if du_lieu.get("hang_loat"):
        if not thang_nam:
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu tháng/năm (MM-YYYY).")
        ok, tb = tai_chinh_dao.tinh_bang_luong_hang_loat(thang_nam)
        return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)
    ma_gs = du_lieu.get("ma_gia_su")
    if not ma_gs or not thang_nam:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu mã gia sư hoặc tháng/năm.")
    try:
        thuong = float(du_lieu.get("tien_thuong") or 0)
        phat = float(du_lieu.get("tien_phat") or 0)
    except (TypeError, ValueError):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Tiền thưởng và tiền phạt phải là số hợp lệ.")
    ok, tb = tai_chinh_dao.tinh_va_luu_bang_luong(ma_gs, thang_nam, thuong=thuong, phat=phat)
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)


def duyet_bang_luong(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    if vai_tro not in ["admin", "giam_doc"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Giám đốc mới có quyền duyệt bảng lương.")
    ma_gd = danh_muc_dao.lay_ma_nhan_vien_theo_tai_khoan(phien.get("ma_nguoi_dung"))
    chap_nhan = bool(du_lieu.get("chap_nhan", True))
    ok, tb = tai_chinh_dao.duyet_bang_luong(
        du_lieu.get("ma_bang_luong"),
        ma_gd,
        chap_nhan=chap_nhan,
        ghi_chu=du_lieu.get("ghi_chu", ""),
    )
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def xac_nhan_chi_tra_luong(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "ke_toan"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Kế toán mới xác nhận chi trả.")
    ok, tb = tai_chinh_dao.xac_nhan_chi_tra_luong(du_lieu.get("ma_bang_luong"), du_lieu.get("hinh_thuc_thanh_toan", "chuyen_khoan_ngan_hang"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def cap_nhat_don_gia_thu_lao(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "ke_toan", "giam_doc"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền sửa đơn giá thù lao.")
    try:
        don_gia = float(du_lieu.get("don_gia_thu_lao_gs") or 0)
    except (TypeError, ValueError):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Đơn giá thù lao phải là số hợp lệ.")
    ok, tb = tai_chinh_dao.cap_nhat_don_gia_thu_lao(du_lieu.get("ma_lop"), don_gia)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def lay_thong_ke_dieu_hanh(vai_tro: str) -> dict:
    if vai_tro not in ["admin", "giam_doc", "ke_toan"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem thống kê điều hành.")
    dl = tai_chinh_dao.lay_thong_ke_dieu_hanh()
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, "Lấy thống kê điều hành thành công.", du_lieu=dl)


def lay_bao_cao_thu_chi(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "ke_toan", "giam_doc"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem báo cáo Thu - Chi.")
    from datetime import date
    thang_nam = (du_lieu.get("thang_nam") or "").strip() or date.today().strftime("%m-%Y")
    dl = tai_chinh_dao.lay_bao_cao_thu_chi_thang(thang_nam)
    if not dl:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Tháng/năm phải đúng định dạng MM-YYYY.")
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Đối soát Thu - Chi tháng {thang_nam}.", du_lieu=dl)

