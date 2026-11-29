# =============================================================================
# HANDLER: ĐÀO TẠO & QLGS - SERVER/CONTROLLERS/PHAN_HE/DAO_TAO_HANDLER.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from common import giao_thuc as GT
from server.dao import gia_su_dao, lop_hoc_dao, danh_muc_dao


def lay_danh_sach_gia_su(du_lieu: dict, vai_tro: str) -> dict:
    quyen = ["admin", "giam_doc", "dao_tao", "qlgs"]
    if vai_tro not in quyen:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem danh sách gia sư.")

    trang_thai = du_lieu.get("trang_thai")
    danh_sach = gia_su_dao.lay_tat_ca(trang_thai)
    return GT.tao_goi_phan_hoi(
        GT.MA_THANH_CONG,
        f"Lấy danh sách gia sư thành công. Tổng: {len(danh_sach)} gia sư.",
        du_lieu=[gs.thanh_dict() for gs in danh_sach]
    )


def lay_danh_sach_lop(du_lieu: dict) -> dict:
    trang_thai = du_lieu.get("trang_thai") or None
    danh_sach = lop_hoc_dao.lay_tat_ca(trang_thai)
    return GT.tao_goi_phan_hoi(
        GT.MA_THANH_CONG,
        f"Lấy danh sách lớp học thành công. Tổng: {len(danh_sach)} lớp.",
        du_lieu=[lh.thanh_dict() for lh in danh_sach]
    )


def tao_lop_hoc(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    from datetime import date, timedelta
    import math
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phòng Đào Tạo mới có quyền tạo lớp học.")

    ten_lop = (du_lieu.get("ten_lop") or "").strip()
    ma_mon = (du_lieu.get("ma_mon") or "").strip().upper()
    ma_khoi = (du_lieu.get("ma_khoi") or "").strip().upper()
    if not ten_lop or not ma_mon or not ma_khoi:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Vui lòng nhập Tên lớp, Môn học và Khối lớp.")

    ds_mon_list = danh_muc_dao.lay_danh_sach_mon(bao_gom_tam_ngung=False)
    mon_chon = next((m for m in ds_mon_list if m["ma_mon"] == ma_mon), None)
    if not mon_chon:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, f"Môn học {ma_mon} không tồn tại hoặc đang tạm ngừng giảng dạy.")
    ds_khoi = {k["ma_khoi"] for k in danh_muc_dao.lay_danh_sach_khoi(bao_gom_tam_ngung=False)}
    if ma_khoi not in ds_khoi:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, f"Khối/cấp độ {ma_khoi} không tồn tại hoặc đang tạm ngừng áp dụng.")

    try:
        si_so = int(du_lieu.get("si_so_toi_da") if du_lieu.get("si_so_toi_da") is not None else 10)
        tong_buoi = int(du_lieu.get("tong_so_buoi_du_kien") if du_lieu.get("tong_so_buoi_du_kien") is not None else mon_chon.get("so_buoi_chuan", 24))
        hoc_phi = float(du_lieu.get("don_gia_buoi") if du_lieu.get("don_gia_buoi") is not None else 160000)
        thu_lao = float(du_lieu.get("don_gia_thu_lao_gs") if du_lieu.get("don_gia_thu_lao_gs") is not None else 200000)
    except (TypeError, ValueError):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Sĩ số, tổng số buổi, học phí và thù lao gia sư phải là số hợp lệ.")
    if si_so <= 0 or tong_buoi <= 0 or hoc_phi <= 0 or thu_lao <= 0:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Sĩ số tối đa, tổng số buổi, học phí/buổi và thù lao gia sư phải lớn hơn 0.")

    hinh_thuc = (du_lieu.get("hinh_thuc_hoc") or "tai_trung_tam").strip()
    if hinh_thuc == "nhom_nho":
        hinh_thuc = "tai_trung_tam"
    if hinh_thuc not in ("tai_trung_tam", "online", "1_kem_1"):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, f"Hình thức học '{hinh_thuc}' không hợp lệ.")
    if hinh_thuc == "1_kem_1" and si_so > 1:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Lớp 1 kèm 1 chỉ được phép có sĩ số tối đa bằng 1.")

    ds_dk_xep = [str(x).strip() for x in (du_lieu.get("ds_ma_dang_ky") or []) if str(x).strip()]
    if len(ds_dk_xep) > si_so:
        return GT.tao_goi_phan_hoi(
            GT.MA_LOI_YEU_CAU,
            f"Đã chọn {len(ds_dk_xep)} học viên nhưng sĩ số tối đa của lớp chỉ là {si_so}.",
        )

    ngay_kg = (du_lieu.get("ngay_khai_giang") or "").strip()
    ngay_kt = (du_lieu.get("ngay_ket_thuc_du_kien") or "").strip()
    d_kg = None
    d_kt = None
    if ngay_kg:
        try:
            d_kg = date.fromisoformat(ngay_kg)
        except ValueError:
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Ngày khai giảng phải theo định dạng YYYY-MM-DD.")
    if ngay_kt:
        try:
            d_kt = date.fromisoformat(ngay_kt)
        except ValueError:
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Ngày kết thúc dự kiến phải theo định dạng YYYY-MM-DD.")
    elif d_kg is not None:
        sb_tuan = max(1, int(mon_chon.get("so_buoi_tuan_chuan") or 2))
        so_tuan = max(1, math.ceil(tong_buoi / sb_tuan))
        d_kt = d_kg + timedelta(days=max(0, so_tuan * 7 - 2))
        ngay_kt = d_kt.isoformat()
    if d_kg and d_kt and d_kt < d_kg:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Ngày kết thúc dự kiến phải lớn hơn hoặc bằng ngày khai giảng.")

    from server.models.lop_hoc import LopHoc
    du_lieu_sach = dict(du_lieu)
    du_lieu_sach.update({
        "ten_lop": ten_lop,
        "ma_mon": ma_mon,
        "ma_khoi": ma_khoi,
        "si_so_toi_da": si_so,
        "tong_so_buoi_du_kien": tong_buoi,
        "hinh_thuc_hoc": hinh_thuc,
        "dia_diem_hoc": (du_lieu.get("dia_diem_hoc") or "").strip() or None,
        "don_gia_buoi": hoc_phi,
        "don_gia_thu_lao_gs": thu_lao,
        "ngay_khai_giang": ngay_kg or None,
        "ngay_ket_thuc_du_kien": ngay_kt or None,
        "trang_thai": "cho_mo_lop",
    })
    if not du_lieu_sach.get("ma_lop"):
        du_lieu_sach["ma_lop"] = danh_muc_dao.sinh_ma_tu_dong("lop_hoc", "ma_lop", "LH", 3)
    lop = LopHoc.tu_dong_du_lieu(du_lieu_sach)
    lop.ma_nhan_vien_tao = danh_muc_dao.lay_ma_nhan_vien_theo_tai_khoan(phien.get("ma_nguoi_dung"))
    thanh_cong = lop_hoc_dao.them_moi(lop)
    if thanh_cong:
        da_xep = 0
        loi_xep = []
        for ma_dk in ds_dk_xep:
            ok_xep, tb_xep = lop_hoc_dao.xep_hoc_vien_vao_lop(lop.ma_lop, ma_dk)
            if ok_xep:
                da_xep += 1
            else:
                loi_xep.append(f"{ma_dk}: {tb_xep}")
        tb_kq = f"Tạo lớp học '{lop.ten_lop}' ({lop.ma_lop} · {lop.HINH_THUC.get(hinh_thuc, hinh_thuc)}) thành công."
        if ds_dk_xep:
            tb_kq += f"\n• Đã xếp ngay {da_xep}/{len(ds_dk_xep)} học viên vào lớp."
            if loi_xep:
                tb_kq += "\n• Không xếp được: " + "; ".join(loi_xep)
        return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI, tb_kq, du_lieu=lop.thanh_dict())
    return GT.tao_goi_phan_hoi(GT.MA_LOI_MAY_CHU, "Tạo lớp học thất bại.")


def cap_nhat_lop_hoc(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phòng Đào Tạo mới có quyền cập nhật lớp.")
    ma_lop = du_lieu.get("ma_lop")
    trang_thai = du_lieu.get("trang_thai")
    if not ma_lop or not trang_thai:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu mã lớp hoặc trạng thái mới.")
    ok, tb = lop_hoc_dao.cap_nhat_trang_thai(ma_lop, trang_thai)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def lay_hoc_vien_trong_lop(du_lieu: dict) -> dict:
    ma_lop = du_lieu.get("ma_lop")
    if not ma_lop:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu mã lớp.")
    ds = lop_hoc_dao.lay_danh_sach_hoc_vien_trong_lop(ma_lop)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Lớp {ma_lop} có {len(ds)} học viên.", du_lieu=ds)


def xep_hoc_vien_vao_lop(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phòng Đào Tạo mới có quyền xếp học viên vào lớp.")
    ma_lop = du_lieu.get("ma_lop")
    ma_dang_ky = du_lieu.get("ma_dang_ky")
    if not ma_lop or not ma_dang_ky:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu mã lớp hoặc mã hợp đồng đăng ký.")
    ok, thong_bao = lop_hoc_dao.xep_hoc_vien_vao_lop(ma_lop, ma_dang_ky)
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, thong_bao)


def lay_lich_lop_hoc(du_lieu: dict) -> dict:
    ma_lop = du_lieu.get("ma_lop") or None
    ds = lop_hoc_dao.lay_lich_lop_hoc(ma_lop)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} lịch học cố định.", du_lieu=ds)


def xep_lich_lop(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phòng Đào Tạo mới có quyền xếp lịch học.")
    ma_lop = du_lieu.get("ma_lop")
    ds_thu = du_lieu.get("ds_thu")
    thu = du_lieu.get("thu_trong_tuan")
    ma_ca = du_lieu.get("ma_ca")
    ma_phong = du_lieu.get("ma_phong")
    if ds_thu and isinstance(ds_thu, list):
        if not all([ma_lop, ma_ca, ma_phong]) or not ds_thu:
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Vui lòng chọn đủ: Lớp, các Thứ trong tuần, Ca học và Phòng học.")
        ma_nv = danh_muc_dao.lay_ma_nhan_vien_theo_tai_khoan(phien.get("ma_nguoi_dung"))
        ok, thong_bao = lop_hoc_dao.xep_nhieu_lich_lop(ma_lop, ds_thu, ma_ca, ma_phong, ma_nv)
        return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, thong_bao)
    if not all([ma_lop, thu, ma_ca, ma_phong]):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Vui lòng chọn đủ: Lớp, Thứ, Ca học và Phòng học.")
    ma_nv = danh_muc_dao.lay_ma_nhan_vien_theo_tai_khoan(phien.get("ma_nguoi_dung"))
    ok, thong_bao = lop_hoc_dao.xep_lich_lop(ma_lop, thu, ma_ca, ma_phong, ma_nv)
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, thong_bao)


def xoa_lich_lop(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xóa lịch lớp.")
    ma_lich = du_lieu.get("ma_lich_lop")
    if ma_lich and lop_hoc_dao.xoa_lich_lop(int(ma_lich)):
        return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, "Đã xóa lịch học cố định.")
    return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Không xóa được lịch học.")


def phan_cong_gia_su(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "dao_tao", "qlgs"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền phân công gia sư.")

    ma_mon = du_lieu.get("ma_mon")
    ma_khoi = du_lieu.get("ma_khoi")
    if not ma_mon or not ma_khoi:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu mã môn hoặc mã khối.")

    danh_sach = gia_su_dao.lay_phu_hop_voi_lop(ma_mon, ma_khoi, du_lieu.get("ma_lop"))
    return GT.tao_goi_phan_hoi(
        GT.MA_THANH_CONG,
        f"Tìm thấy {len(danh_sach)} gia sư phù hợp.",
        du_lieu=danh_sach
    )


def lay_phan_cong_gia_su(du_lieu: dict, vai_tro: str = "dao_tao") -> dict:
    if vai_tro not in ["admin", "giam_doc", "dao_tao", "qlgs", "gia_su"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem danh sách phân công gia sư.")
    ma_lop = du_lieu.get("ma_lop") or None
    ds = lop_hoc_dao.lay_danh_sach_phan_cong(ma_lop)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} lượt phân công.", du_lieu=ds)


def tao_phan_cong_gia_su(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phòng Đào Tạo mới có quyền phân công gia sư.")
    ma_lop = du_lieu.get("ma_lop")
    ma_gia_su = du_lieu.get("ma_gia_su")
    try:
        muc_thu_lao = float(du_lieu.get("muc_thu_lao_thoa_thuan") if du_lieu.get("muc_thu_lao_thoa_thuan") is not None else 200000)
    except (TypeError, ValueError):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Mức thù lao phải là số hợp lệ.")
    if muc_thu_lao <= 0:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Mức thù lao thỏa thuận phải lớn hơn 0.")
    trang_thai = du_lieu.get("trang_thai") or "de_xuat_cho_xac_nhan"
    if trang_thai != "de_xuat_cho_xac_nhan":
        return GT.tao_goi_phan_hoi(
            GT.MA_LOI_YEU_CAU,
            "Quy trình chuẩn yêu cầu gửi đề xuất nhận lớp để gia sư tự xác nhận, không ép phân công trực tiếp.",
        )
    if not ma_lop or not ma_gia_su:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu mã lớp hoặc mã gia sư.")
    ma_nv = danh_muc_dao.lay_ma_nhan_vien_theo_tai_khoan(phien.get("ma_nguoi_dung"))
    ok, thong_bao = lop_hoc_dao.tao_phan_cong_gia_su(ma_lop, ma_gia_su, ma_nv, muc_thu_lao, trang_thai)
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, thong_bao)


def lay_buoi_hoc(du_lieu: dict, vai_tro: str = "dao_tao") -> dict:
    if vai_tro not in ["admin", "giam_doc", "dao_tao", "qlgs", "gia_su", "ke_toan"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem danh sách buổi học.")
    ma_lop = du_lieu.get("ma_lop") or None
    ds = lop_hoc_dao.lay_buoi_hoc(ma_lop)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} buổi học.", du_lieu=ds)


def sinh_buoi_hoc_tu_lich(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phòng Đào Tạo mới được sinh lịch buổi học.")
    ok, tb = lop_hoc_dao.sinh_buoi_hoc_theo_lich(
        du_lieu.get("ma_lop"),
        du_lieu.get("tu_ngay"),
        du_lieu.get("den_ngay"),
        so_buoi_can_tao=du_lieu.get("so_buoi_can_tao"),
    )
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)


def tao_buoi_hoc(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phòng Đào Tạo mới có quyền tạo buổi học.")
    if not all([du_lieu.get("ma_lop"), du_lieu.get("ma_gia_su_giang_day"), du_lieu.get("ma_ca"), du_lieu.get("ngay_hoc")]):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Thiếu thông tin: Lớp, Gia sư, Ca học hoặc Ngày học.")
    ok, thong_bao = lop_hoc_dao.tao_buoi_hoc(du_lieu)
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, thong_bao)


def cap_nhat_thong_tin_lop(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phòng Đào Tạo mới có quyền sửa thông tin lớp.")
    ma_lop = du_lieu.get("ma_lop")
    ok, tb = lop_hoc_dao.cap_nhat_thong_tin_lop(ma_lop, du_lieu)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def rut_hoc_vien_khoi_lop(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền thao tác học viên trong lớp.")
    if du_lieu.get("khoi_phuc"):
        ok, tb = lop_hoc_dao.khoi_phuc_hoc_vien_lop(
            du_lieu.get("ma_lop"),
            du_lieu.get("ma_hoc_vien"),
            du_lieu.get("ghi_chu", "Khôi phục học lại"),
        )
    else:
        ok, tb = lop_hoc_dao.rut_hoc_vien_khoi_lop(
            du_lieu.get("ma_lop"),
            du_lieu.get("ma_hoc_vien"),
            du_lieu.get("ghi_chu", "Rút khỏi lớp"),
        )
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def chuyen_lop_hoc_vien(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền chuyển lớp học viên.")
    ok, tb = lop_hoc_dao.chuyen_lop_hoc_vien(du_lieu.get("ma_lop_cu"), du_lieu.get("ma_lop_moi"), du_lieu.get("ma_hoc_vien"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def dieu_chinh_lich_lop(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền điều chỉnh lịch.")
    ok, tb = lop_hoc_dao.dieu_chinh_lich_lop(int(du_lieu["ma_lich_lop"]), du_lieu["thu_trong_tuan"], du_lieu["ma_ca"], du_lieu["ma_phong"])
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def xac_nhan_buoi_hoc(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "dao_tao", "gia_su"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xác nhận buổi học.")
    ok, tb = lop_hoc_dao.xac_nhan_buoi_hoc(du_lieu.get("ma_buoi_hoc"), du_lieu.get("trang_thai", "hoan_thanh"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def xu_ly_nghi_day_bu(du_lieu: dict, vai_tro: str, phien: dict = None) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phòng Đào Tạo mới xử lý nghỉ/dạy bù.")
    ma_nv = (phien or {}).get("ma_nguoi_dung")
    ok, tb = lop_hoc_dao.xu_ly_nghi_day_bu(
        du_lieu.get("ma_buoi_goc"), du_lieu.get("ngay_bu"),
        du_lieu.get("ma_ca"), du_lieu.get("ma_phong"),
        ly_do_nghi=du_lieu.get("ly_do_nghi", ""), ma_nguoi_thao_tac=ma_nv
    )
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)


def tao_de_xuat_nghi_bu(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    if vai_tro not in ["admin", "gia_su"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Gia sư mới gửi đề xuất báo bận & dạy bù.")
    from server.dao import gia_su_dao
    ma_gs = du_lieu.get("ma_gia_su")
    if vai_tro == "gia_su":
        gs = gia_su_dao.lay_theo_tai_khoan(phien.get("ma_nguoi_dung"))
        ma_gs = gs.ma_gia_su if gs else None
    if not ma_gs:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Không xác định được gia sư.")
    ok, tb = lop_hoc_dao.tao_de_xuat_nghi_bu(
        ma_gs,
        du_lieu.get("ma_buoi_goc"),
        du_lieu.get("ly_do_nghi", ""),
        du_lieu.get("ngay_bu_de_xuat", ""),
        du_lieu.get("ma_ca_de_xuat", ""),
        du_lieu.get("ma_phong_de_xuat"),
        ma_tk_gui=phien.get("ma_nguoi_dung"),
    )
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)


def lay_de_xuat_nghi_bu(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    from server.dao import gia_su_dao
    ma_gs = du_lieu.get("ma_gia_su")
    if vai_tro == "gia_su":
        gs = gia_su_dao.lay_theo_tai_khoan(phien.get("ma_nguoi_dung"))
        ma_gs = gs.ma_gia_su if gs else None
    ds = lop_hoc_dao.lay_de_xuat_nghi_bu(ma_gs, du_lieu.get("trang_thai_duyet"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} đề xuất nghỉ/dạy bù.", du_lieu=ds)


def duyet_de_xuat_nghi_bu(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Chỉ Phòng Đào Tạo mới duyệt đề xuất nghỉ/dạy bù.")
    ok, tb = lop_hoc_dao.duyet_de_xuat_nghi_bu(
        int(du_lieu["ma_de_xuat"]),
        bool(du_lieu.get("chap_nhan")),
        du_lieu.get("ghi_chu", ""),
        nguoi_duyet=phien.get("ma_nguoi_dung"),
        ngay_bu_sua=du_lieu.get("ngay_bu"),
        ma_ca_sua=du_lieu.get("ma_ca"),
        ma_phong_sua=du_lieu.get("ma_phong"),
    )
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def huy_de_xuat_nghi_bu(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    if vai_tro not in ["admin", "gia_su"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền hủy đề xuất.")
    from server.dao import gia_su_dao
    ma_gs = None
    if vai_tro == "gia_su":
        gs = gia_su_dao.lay_theo_tai_khoan(phien.get("ma_nguoi_dung"))
        ma_gs = gs.ma_gia_su if gs else None
    ok, tb = lop_hoc_dao.huy_de_xuat_nghi_bu(int(du_lieu["ma_de_xuat"]), ma_gs)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)


def xem_tien_do_hoc_vien(du_lieu: dict, vai_tro: str = "dao_tao") -> dict:
    if vai_tro not in ["admin", "giam_doc", "dao_tao", "cskh", "qlgs"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem tổng hợp tiến độ học tập.")
    ds = lop_hoc_dao.lay_tien_do_hoc_vien(du_lieu.get("ma_lop"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} bản ghi tiến độ.", du_lieu=ds)


def lay_lich_ranh_gia_su(du_lieu: dict, vai_tro: str = "dao_tao") -> dict:
    if vai_tro not in ["admin", "dao_tao", "qlgs", "gia_su"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền xem lịch khả dụng gia sư.")
    ds = lop_hoc_dao.lay_lich_ranh_gia_su(du_lieu.get("ma_gia_su"))
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} khung giờ khả dụng.", du_lieu=ds)


def xac_nhan_phan_cong(du_lieu: dict, vai_tro: str) -> dict:
    if vai_tro not in ["admin", "dao_tao"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền thao tác phân công.")
    ma_pc = int(du_lieu.get("ma_phan_cong"))
    if du_lieu.get("ket_thuc"):
        ok, tb = lop_hoc_dao.ket_thuc_phan_cong(ma_pc)
        return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)
    return GT.tao_goi_phan_hoi(
        GT.MA_LOI_YEU_CAU,
        "Gia sư cần tự xác nhận đồng ý nhận lớp trong tài khoản gia sư; Phòng Đào tạo không chốt thay.",
    )


def gui_thong_bao_hoc_tap(du_lieu: dict, vai_tro: str, phien: dict) -> dict:
    if vai_tro not in ["admin", "dao_tao", "qlgs", "ke_toan", "cskh"]:
        return GT.tao_goi_phan_hoi(GT.MA_KHONG_QUYEN, "Không có quyền gửi thông báo.")
    ok, tb = lop_hoc_dao.gui_thong_bao(
        phien.get("ma_nguoi_dung"),
        du_lieu.get("ma_tai_khoan_nhan", "ALL"),
        du_lieu.get("tieu_de", ""),
        du_lieu.get("noi_dung", ""),
        du_lieu.get("loai_thong_bao", "lich_hoc")
    )
    return GT.tao_goi_phan_hoi(GT.MA_TAO_MOI if ok else GT.MA_LOI_YEU_CAU, tb)


def lay_thong_bao(du_lieu: dict, phien: dict) -> dict:
    ma_tk = None if du_lieu.get("tat_ca") else phien.get("ma_nguoi_dung")
    ds = lop_hoc_dao.lay_thong_bao(ma_tk)
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG, f"Tổng {len(ds)} thông báo.", du_lieu=ds)


def danh_dau_da_doc(du_lieu: dict, phien: dict) -> dict:
    ok, tb = lop_hoc_dao.danh_dau_thong_bao_da_doc(
        phien.get("ma_nguoi_dung"),
        du_lieu.get("ma_thong_bao"),
    )
    return GT.tao_goi_phan_hoi(GT.MA_THANH_CONG if ok else GT.MA_LOI_YEU_CAU, tb)
