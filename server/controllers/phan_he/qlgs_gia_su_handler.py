# =============================================================================
# HANDLER: QLGS & GIA SƯ - SERVER/CONTROLLERS/PHAN_HE/QLGS_GIA_SU_HANDLER.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from common import giao_thuc as GT
from server.dao import gia_su_dao


def _ma_gs_tu_phien(phien: dict) -> str | None:
    gs = gia_su_dao.lay_theo_tai_khoan(phien.get("ma_nguoi_dung"))
    return gs.ma_gia_su if gs else None


def them_ung_vien_gia_su(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "qlgs"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ QLGS hoặc Admin mới được tiếp nhận ứng viên.")
    if not du_lieu.get("ho_ten_gia_su") or not du_lieu.get("so_dien_thoai"):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Họ tên và SĐT không được để trống.")
    ok, tb = gia_su_dao.them_ung_vien_gia_su(du_lieu)
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)


def duyet_ung_vien(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "qlgs"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền duyệt ứng viên.")
    ma_gs = du_lieu.get("ma_gia_su")
    tt = du_lieu.get("trang_thai")
    if tt not in ("ung_vien_moi", "cho_phong_van", "chinh_thuc", "khong_dat"):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, f"Trạng thái duyệt '{tt}' không hợp lệ.")
    diem = float(du_lieu["diem_day_thu_15p"]) if du_lieu.get("diem_day_thu_15p") not in (None, "") else None
    if diem is not None and (diem < 0 or diem > 10):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Điểm dạy thử 15 phút phải từ 0 đến 10.")
    ghi_chu = (du_lieu.get("ghi_chu") or du_lieu.get("ly_do") or "").strip()
    ok, tb, dl = gia_su_dao.duyet_ung_vien(ma_gs, tt, diem, tra_du_lieu=True, ghi_chu=ghi_chu)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb, du_lieu=dl)


def cap_nhat_ho_so_gia_su(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    ma_gs = du_lieu.get("ma_gia_su")
    tu_cap_nhat = (vai_tro == "gia_su")
    if tu_cap_nhat:
        ma_gs = _ma_gs_tu_phien(phien)
    elif vai_tro not in ["admin", "qlgs"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền cập nhật hồ sơ gia sư.")
    if not ma_gs:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Không xác định được mã gia sư.")
    ok, tb = gia_su_dao.cap_nhat_ho_so(ma_gs, du_lieu, danh_dau_cho_xac_minh=tu_cap_nhat, ma_tk_gui=phien.get("ma_nguoi_dung"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def cap_nhat_trang_thai_gs(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "qlgs"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền đổi trạng thái gia sư.")
    ok, tb = gia_su_dao.cap_nhat_trang_thai(du_lieu.get("ma_gia_su"), du_lieu.get("trang_thai"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def lay_chuyen_mon(du_lieu: dict) -> dict:
    ds = gia_su_dao.lay_chuyen_mon(du_lieu.get("ma_gia_su"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} chuyên môn.", du_lieu=ds)


def de_xuat_chuyen_mon(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    ma_gs = _ma_gs_tu_phien(phien) if vai_tro == "gia_su" else du_lieu.get("ma_gia_su")
    if not ma_gs:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Không xác định được gia sư.")
    ok, tb = gia_su_dao.de_xuat_chuyen_mon(
        ma_gs,
        du_lieu.get("ma_mon", ""),
        du_lieu.get("ma_khoi") or None,
        ma_tk_gui=phien.get("ma_nguoi_dung"),
    )
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)


def xac_nhan_chuyen_mon(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "qlgs"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xác nhận chuyên môn.")
    ok, tb = gia_su_dao.xac_nhan_chuyen_mon(int(du_lieu["ma_chuyen_mon"]), du_lieu["trang_thai_xac_minh"])
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def dang_tai_minh_chung(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    ma_gs = _ma_gs_tu_phien(phien) if vai_tro == "gia_su" else du_lieu.get("ma_gia_su")
    if vai_tro not in ["admin", "qlgs", "gia_su"] or not ma_gs:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không xác định được gia sư tải minh chứng.")
    ok, tb = gia_su_dao.dang_tai_minh_chung(
        ma_gs,
        du_lieu.get("loai_minh_chung", "bo_sung_ho_so"),
        du_lieu.get("ten_tep", ""),
        du_lieu.get("du_lieu_base64", ""),
        du_lieu.get("ghi_chu", ""),
        ma_tk_gui=phien.get("ma_nguoi_dung"),
    )
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)


def lay_minh_chung_gs(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    ma_gs = _ma_gs_tu_phien(phien) if vai_tro == "gia_su" else du_lieu.get("ma_gia_su")
    ds = gia_su_dao.lay_minh_chung_gs(ma_gs, du_lieu.get("trang_thai_duyet"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} tệp minh chứng.", du_lieu=ds)


def lay_noi_dung_minh_chung(du_lieu: dict) -> dict:
    mc = gia_su_dao.lay_noi_dung_minh_chung(int(du_lieu["ma_minh_chung"]))
    if not mc:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_TIM_THAY, "Không tìm thấy tệp minh chứng.")
    if mc.get("tep_bi_thieu"):
        return GT.tao_goi_phan_hoi(
            GT.MA_KHONG_TIM_THAY,
            mc.get("loi_tep") or "Tệp minh chứng không còn tồn tại trên máy chủ.",
        )
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, "Tải nội dung tệp thành công.", du_lieu=mc)


def xac_nhan_bo_sung_gs(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    if vai_tro not in ["admin", "qlgs"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ QLGS hoặc Admin mới xác nhận hồ sơ bổ sung.")
    ok, tb = gia_su_dao.xac_nhan_bo_sung_gs(
        du_lieu.get("ma_gia_su", ""),
        bool(du_lieu.get("chap_nhan", True)),
        du_lieu.get("ghi_chu", ""),
        ma_tk_gui=phien.get("ma_nguoi_dung"),
    )
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def lay_hieu_suat(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    ma_gs = _ma_gs_tu_phien(phien) if vai_tro == "gia_su" else du_lieu.get("ma_gia_su")
    ds = gia_su_dao.lay_hieu_suat_gia_su(ma_gs)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} gia sư.", du_lieu=ds)


def lay_ho_so_ca_nhan_gs(phien: dict) -> dict:
    gs = gia_su_dao.lay_theo_tai_khoan(phien.get("ma_nguoi_dung"))
    if not gs:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_TIM_THAY, "Không tìm thấy hồ sơ gia sư.")
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, "Lấy hồ sơ thành công.", du_lieu=gs.thanh_dict())


def cap_nhat_lich_ranh_gs(du_lieu: dict, phien: dict) -> dict:
    ma_gs = du_lieu.get("ma_gia_su") or _ma_gs_tu_phien(phien)
    if not ma_gs:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Không xác định được gia sư.")
    ok, tb = gia_su_dao.cap_nhat_lich_ranh(ma_gs, du_lieu["thu_trong_tuan"], du_lieu["ma_ca"], du_lieu.get("trang_thai", "san_sang"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def phan_hoi_de_xuat_lop(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "gia_su"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền phản hồi đề xuất.")
    ok, tb = gia_su_dao.phan_hoi_de_xuat_lop(int(du_lieu["ma_phan_cong"]), bool(du_lieu.get("chap_nhan")), du_lieu.get("ly_do", ""))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def lay_diem_danh_buoi(du_lieu: dict) -> dict:
    ds = gia_su_dao.lay_diem_danh_buoi(du_lieu.get("ma_buoi_hoc"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Lớp có {len(ds)} học viên.", du_lieu=ds)


def luu_diem_danh_buoi(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "gia_su", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền điểm danh buổi học.")
    ok, tb = gia_su_dao.luu_diem_danh_va_noi_dung(
        du_lieu["ma_buoi_hoc"], du_lieu.get("noi_dung_bai_day", ""),
        du_lieu.get("bai_tap_ve_nha", ""), du_lieu.get("ds_diem_danh", [])
    )
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def lay_thu_lao_ca_nhan(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    if vai_tro not in ["admin", "ke_toan", "giam_doc", "gia_su"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem bảng lương / thù lao gia sư.")
    ma_gs = _ma_gs_tu_phien(phien) if vai_tro == "gia_su" else du_lieu.get("ma_gia_su")
    ds = gia_su_dao.lay_thu_lao_gia_su(ma_gs)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} kỳ lương.", du_lieu=ds)

